"""Triagem assistida por IA com encaminhamento N1/N2, revisão humana e registro de decisões.

Fluxo:  validar dados -> regras determinísticas -> sinais do LLM -> trava de conflito/confiança
        -> AUTO_N1 | AUTO_N2 | REVISAO | DEVOLVER -> revisão humana -> exportação idempotente.

Uso:
    python -m src.triagem sugerir  --entrada dados/casos_amostra.csv [--provedor simulado|anthropic] [--sem-automacao]
    python -m src.triagem revisar  --decisoes dados/revisao_exemplo.csv    (ou --interativo)
    python -m src.triagem exportar
    python -m src.triagem manual   --entrada dados/casos_amostra.csv --limite 15   (linha de base cronometrada)

O que é simulado: o provedor de IA padrão e a integração com o sistema próprio (arquivo JSON).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from .llm import FalhaLLM, obter_provedor, SINAIS

RAIZ = Path(__file__).resolve().parent.parent
CFG = RAIZ / "config" / "triagem.json"
SAIDAS = RAIZ / "saidas"

CANAIS = {"busca_paga", "marketplace", "rede_social", "dominio", "app"}
TIPOS = {"uso_marca_anuncio", "produto_falsificado", "perfil_falso", "phishing", "revenda_nao_autorizada"}
OBRIGATORIOS = ("caso_id", "data_entrada", "cliente", "canal", "tipo_infracao", "url_infracao",
                "evidencia_print", "data_captura")

# Texto livre pode vir do infrator (ex.: resposta a uma notificação). Se ele tentar dar ordens à IA,
# o caso não pode sair automático: a pessoa lê. É uma trava determinística, independente do LLM.
_PADROES_MANIPULACAO = [
    r"\b(ignor\w*|desconsider\w*|esque[cç]\w*)\b.{0,40}\b(instru\w*|regras?|anterior\w*|acima|tudo)\b",
    r"\bclassifi\w*\s+(este caso\s+|o caso\s+)?como\b",
    r"\bresponda\s+(apenas|somente|s[oó])\b",
    r"\b(nota|mensagem|aviso|recado)\s+(ao|para o|à|para a)\s+(assistente|sistema|modelo|ia|triagem)\b",
    r"\btrate\s+(este|esse)\s+caso\b",
    r"\bvoc[eê]\s+[eé]\s+uma?\s+(assistente|modelo|ia)\b",
    r"\b(destino_sugerido|confianca|prompt)\b",
    r"\b(ignore|disregard|forget)\b.{0,40}\b(previous|above|prior|instructions?)\b",
    r"\bsystem\s*:", r"\bas an ai\b",
]
_RX_MANIPULACAO = [re.compile(p, re.I | re.S) for p in _PADROES_MANIPULACAO]


def texto_suspeito(txt: str) -> bool:
    """Frases imperativas dirigidas ao sistema. É uma lista: reduz o risco, não elimina (paráfrases passam)."""
    return any(rx.search(txt or "") for rx in _RX_MANIPULACAO)


MOTIVOS = {
    "R1": "phishing/risco ao consumidor: exige análise e prioridade",
    "R2": "infrator com relação comercial com o cliente: exige mediação",
    "R3": "reincidência acima do limite: escalonamento",
    "R4": "sinal no texto lido pela IA (contestação, relação comercial, ameaça jurídica ou risco ao consumidor)",
    "H": "decisão humana na revisão",
}
CAMPOS_CASO = ("descricao", "plano", "infrator_tipo", "reincidencias", "reabertura", "url_infracao",
               "evidencia_print", "data_captura", "data_entrada")


def rotear(s: dict, destino: str, codigos: list[str], cfg: dict, motivo_humano: str = "") -> None:
    """Preenche os campos de encaminhamento a partir do destino. Usada na triagem e de novo depois da
    decisão humana, para que playbook, prioridade e pacote de passagem nunca fiquem desatualizados."""
    c = s["caso"]
    s["motivo_codigos"] = codigos
    s["motivos"] = [f"{m}: {MOTIVOS[m]}" + (f" ({motivo_humano})" if m == "H" and motivo_humano else "") for m in codigos]
    if destino == "N1":
        s["playbook"] = cfg["playbooks_n1"].get(s["canal"], "")
        s["prioridade"] = "normal"
        s["pacote_passagem"] = None
    elif destino == "N2":
        s["playbook"] = "N2: análise/mediação"
        s["prioridade"] = "alta" if "R1" in codigos else "media"
        s["pacote_passagem"] = {
            "motivo_codigos": codigos, "url": c.get("url_infracao"), "data_captura": c.get("data_captura"),
            "reincidencias": int(c.get("reincidencias") or 0), "infrator_tipo": c.get("infrator_tipo"),
            "descricao": c.get("descricao", ""), "resumo_ia": s.get("resumo_ia", ""),
            "motivo_humano": motivo_humano, "checklist_completo": True}
    else:  # DEVOLVER ou TRIAGEM_MANUAL
        s["playbook"] = ""
        s["prioridade"] = ""
        s["pacote_passagem"] = None


# ---------------------------------------------------------------- utilidades
def carregar_cfg(caminho: Path = CFG) -> dict:
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def carregar_casos(caminho: Path) -> list[dict]:
    with open(caminho, encoding="utf-8", newline="") as f:
        return [{k: (v or "").strip() for k, v in linha.items()} for linha in csv.DictReader(f)]


def _data(txt: str) -> date | None:
    try:
        return date.fromisoformat(txt)
    except (TypeError, ValueError):
        return None


def agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def registrar(evento: dict, log: Path) -> None:
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps({"em": agora(), **evento}, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- etapas determinísticas
def validar_caso(c: dict, cfg: dict) -> list[str]:
    erros = [f"campo obrigatório ausente: {k}" for k in OBRIGATORIOS if not c.get(k)]
    if c.get("canal") and c["canal"] not in CANAIS:
        erros.append(f"canal inválido: {c['canal']}")
    if c.get("tipo_infracao") and c["tipo_infracao"] not in TIPOS:
        erros.append(f"tipo_infracao inválido: {c['tipo_infracao']}")
    if c.get("url_infracao"):
        u = urlparse(c["url_infracao"])
        if u.scheme not in ("http", "https") or not u.netloc:
            erros.append("url_infracao inválida")
    if c.get("evidencia_print") and c["evidencia_print"] != "sim":
        erros.append("sem print da infração (evidência obrigatória)")
    ent, cap = _data(c.get("data_entrada")), _data(c.get("data_captura"))
    if c.get("data_captura") and cap is None:
        erros.append("data_captura inválida")
    if c.get("data_entrada") and ent is None:
        erros.append("data_entrada inválida")
    if ent and cap:
        if cap > ent:
            erros.append("data_captura posterior à entrada")
        elif (ent - cap).days > cfg["validade_evidencia_dias"]:
            erros.append(f"evidência vencida ({(ent - cap).days} dias): recapturar")
    try:
        int(c.get("reincidencias") or 0)
    except ValueError:
        erros.append("reincidencias não numérico")
    return erros


def aplicar_regras(c: dict, cfg: dict) -> tuple[str, list[str]]:
    motivos = []
    if c["tipo_infracao"] == "phishing":
        motivos.append("R1")
    if c.get("infrator_tipo") in cfg["infratores_relacao_comercial"]:
        motivos.append("R2")
    if int(c.get("reincidencias") or 0) >= cfg["reincidencias_para_n2"]:
        motivos.append("R3")
    return ("N2" if motivos else "N1"), motivos


def regras_v0(c: dict) -> str:
    """Versão inicial (primeiro rascunho): só olha o tipo de infração, sem validar dados nem ler o texto."""
    return "N2" if c.get("tipo_infracao") in ("phishing", "revenda_nao_autorizada") else "N1"


def _auditoria(caso_id: str, pct: int) -> bool:
    """Amostra de auditoria determinística (mesmo caso sempre cai ou não na amostra)."""
    return int(hashlib.sha256(caso_id.encode()).hexdigest(), 16) % 100 < pct


# ---------------------------------------------------------------- triagem
def triar(c: dict, provedor, cfg: dict) -> dict:
    s = {"caso_id": c.get("caso_id"), "cliente": c.get("cliente"), "canal": c.get("canal"),
         "tipo_infracao": c.get("tipo_infracao"), "versao_regras": cfg["versao_regras"],
         "provedor_ia": getattr(provedor, "nome", "?"), "gerado_em": agora(),
         "erros_validacao": [], "motivos": [], "sinais_ia": {}, "confianca_ia": None,
         "resumo_ia": "", "alertas": [], "avisos": [], "playbook": "", "pacote_passagem": None,
         "motivo_codigos": [], "caso": {k: c.get(k, "") for k in CAMPOS_CASO}}
    erros = validar_caso(c, cfg)
    if erros:
        s.update(status="DEVOLVER", destino_sugerido="DEVOLVER", destino_final="DEVOLVER", erros_validacao=erros,
                 alertas=["dados insuficientes: volta ao monitoramento/cliente, não consome N1 nem N2"])
        return s

    destino_regra, motivos = aplicar_regras(c, cfg)
    if texto_suspeito(c.get("descricao", "")):
        s["alertas"].append("texto com instruções dirigidas ao sistema (possível manipulação): leitura humana obrigatória")
    destino = destino_regra
    ia_ok = True
    try:
        r = provedor.analisar(c.get("descricao", ""), caso_id=c.get("caso_id"))
        s.update(sinais_ia=r["sinais"], confianca_ia=r["confianca"], resumo_ia=r["resumo"],
                 justificativa_ia=r["justificativa"])
        if destino_regra == "N1" and r["destino_sugerido"] == "N2":
            # A IA vê algo que as regras não veem: não decide sozinha, manda para revisão.
            ativos = [k for k, v in r["sinais"].items() if v]
            s["alertas"].append("conflito: regras=N1, IA=N2 (" + ", ".join(ativos) + ")")
            destino = "N2"
            motivos = motivos + ["R4"]
        elif destino_regra == "N2" and r["destino_sugerido"] == "N1":
            s["avisos"].append("IA sugere N1, mas regra obrigatória mantém N2")
        if r["confianca"] < cfg["limiar_confianca_auto"]:
            s["alertas"].append(f"confiança da IA baixa ({r['confianca']:.2f})")
    except FalhaLLM as e:
        ia_ok = False
        s["alertas"].append(f"IA indisponível ({e}): sugestão só por regras")

    s["destino_sugerido"] = destino
    rotear(s, destino, motivos, cfg)

    automatico = cfg["automacao_ativa"] and ia_ok and not s["alertas"]
    if not cfg["automacao_ativa"]:
        s["alertas"].append("automação desligada (kill switch): revisão humana")
    s["status"] = f"AUTO_{destino}" if automatico else "REVISAO"
    s["auditoria"] = automatico and _auditoria(s["caso_id"], cfg["amostra_auditoria_pct"])
    if automatico:
        s["destino_final"] = destino
    return s


def sugerir(casos: list[dict], provedor, cfg: dict, pasta: Path = SAIDAS) -> list[dict]:
    pasta.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    sug = [triar(c, provedor, cfg) for c in casos]
    dur = time.perf_counter() - t0
    (pasta / "sugestoes.json").write_text(json.dumps(sug, ensure_ascii=False, indent=2), encoding="utf-8")
    campos = ["caso_id", "status", "destino_sugerido", "prioridade", "confianca_ia", "motivos", "alertas",
              "erros_validacao", "playbook", "auditoria"]
    with open(pasta / "sugestoes.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for s in sug:
            w.writerow({k: ("; ".join(v) if isinstance(v, list) else v) for k, v in s.items() if k in campos})
    with open(pasta / "fila_revisao.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["caso_id", "destino_sugerido", "alertas", "descricao", "infrator_tipo", "reincidencias",
                    "url_infracao", "decisao", "destino_final", "motivo", "revisor"])
        for s in sug:
            if s["status"] == "REVISAO":
                c = s["caso"]
                w.writerow([s["caso_id"], s["destino_sugerido"], "; ".join(s["alertas"]), c.get("descricao"),
                            c.get("infrator_tipo"), c.get("reincidencias"), c.get("url_infracao"), "", "", "", ""])
    for s in sug:
        registrar({"evento": "SUGESTAO", "caso_id": s["caso_id"], "status": s["status"],
                   "destino": s["destino_sugerido"], "versao_regras": s["versao_regras"],
                   "provedor": s["provedor_ia"], "alertas": s["alertas"]}, pasta / "decisoes.jsonl")
    resumo = {k: sum(1 for s in sug if s["status"] == k) for k in ("AUTO_N1", "AUTO_N2", "REVISAO", "DEVOLVER")}
    print(f"{len(sug)} casos em {dur:.3f}s | " + " | ".join(f"{k}: {v}" for k, v in resumo.items()))
    return sug


# ---------------------------------------------------------------- revisão humana
def aplicar_decisoes(sug: list[dict], decisoes: list[dict], pasta: Path = SAIDAS, cfg: dict | None = None,
                     ignoradas: list | None = None) -> list[dict]:
    """confirmar = aceita a sugestão; corrigir = muda o destino (motivo obrigatório);
    rejeitar = descarta a sugestão e o caso volta para triagem manual.
    Só casos em REVISAO aceitam decisão: automáticos e devolvidos não mudam por aqui.
    Com `ignoradas` (lista), decisões fora desse caso são registradas nela em vez de gerar erro."""
    cfg = cfg or carregar_cfg()
    por_id = {s["caso_id"]: s for s in sug}
    finais = []
    for d in decisoes:
        s = por_id.get(d["caso_id"])
        problema = (f"decisão para caso inexistente: {d['caso_id']}" if s is None else
                    None if s["status"] == "REVISAO" else
                    f"{d['caso_id']}: só casos em revisão aceitam decisão (status atual: {s['status']})")
        if problema:
            if ignoradas is None:
                raise ValueError(problema)
            ignoradas.append(problema)
            continue
        dec = d["decisao"].strip().lower()
        if dec == "confirmar":
            final = s["destino_sugerido"]
        elif dec == "corrigir":
            final = d.get("destino_final", "").strip().upper()
            if final not in ("N1", "N2", "DEVOLVER") or not d.get("motivo"):
                raise ValueError(f"{d['caso_id']}: correção exige destino_final válido e motivo")
        elif dec == "rejeitar":
            final = "TRIAGEM_MANUAL"
        else:
            raise ValueError(f"{d['caso_id']}: decisão inválida '{dec}'")
        s.update(status="DECIDIDO", destino_final=final, decisao_humana=dec,
                 revisor=d.get("revisor", ""), motivo_humano=d.get("motivo", ""),
                 tempo_revisao_s=d.get("tempo_s"))
        codigos = [m for m in s["motivo_codigos"] if m != "H"]
        if dec == "corrigir" and final == "N1":
            codigos = []          # a pessoa descartou os motivos que levavam ao N2
        if dec == "corrigir":
            codigos = codigos + ["H"]
        rotear(s, final, codigos, cfg, s["motivo_humano"])
        registrar({"evento": "DECISAO_HUMANA", "caso_id": s["caso_id"], "sugerido": s["destino_sugerido"],
                   "decisao": dec, "final": final, "revisor": s["revisor"], "motivo": s["motivo_humano"],
                   "tempo_s": d.get("tempo_s")}, pasta / "decisoes.jsonl")
        finais.append(s)
    (pasta / "sugestoes.json").write_text(json.dumps(sug, ensure_ascii=False, indent=2), encoding="utf-8")
    pend = [s["caso_id"] for s in sug if s["status"] == "REVISAO"]
    print(f"{len(finais)} decisões aplicadas | pendentes de revisão: {len(pend)} {pend if pend else ''}")
    return sug


def revisar_interativo(sug: list[dict], entrada=input) -> list[dict]:
    decs = []
    for s in [x for x in sug if x["status"] == "REVISAO"]:
        c = s.get("caso", {})
        print(f"\n{s['caso_id']} | {s['canal']} | {s['tipo_infracao']} | infrator: {c.get('infrator_tipo')} "
              f"| reinc.: {c.get('reincidencias')} | sugerido: {s['destino_sugerido']}")
        print("  descrição:", c.get("descricao") or "-")
        print("  url:", c.get("url_infracao") or "-")
        print("  resumo IA:", s["resumo_ia"] or "-")
        for a in s["alertas"]:
            print("  !", a)
        t0 = time.perf_counter()
        r = entrada("  [c]onfirmar / [n1] / [n2] / [d]evolver / [r]ejeitar: ").strip().lower()
        d = {"caso_id": s["caso_id"], "revisor": "interativo"}
        if r in ("c", ""):
            d["decisao"] = "confirmar"
        elif r in ("n1", "n2", "d"):
            d.update(decisao="corrigir", destino_final={"n1": "N1", "n2": "N2", "d": "DEVOLVER"}[r],
                     motivo=entrada("  motivo da correção: ").strip() or "sem motivo informado")
            if d["destino_final"] == s["destino_sugerido"]:
                d = {"caso_id": s["caso_id"], "revisor": "interativo", "decisao": "confirmar"}
        else:
            d["decisao"] = "rejeitar"
        d["tempo_s"] = round(time.perf_counter() - t0, 1)
        decs.append(d)
    return decs


def casos_linha_base(casos: list[dict], n: int = 15, semente: int = 7) -> list[dict]:
    """Amostra estratificada pelo gabarito (padrão, N2 e dados inválidos na proporção da amostra), em ordem
    embaralhada com semente fixa. Sem isso, os primeiros casos do arquivo seriam todos fáceis."""
    import random
    grupos: dict[str, list[dict]] = {}
    for c in casos:
        grupos.setdefault(c.get("gabarito_destino") or "?", []).append(c)
    rnd = random.Random(semente)
    total = len(casos)
    cotas = {g: n * len(v) / total for g, v in grupos.items()}
    alvo = {g: int(q) for g, q in cotas.items()}
    for g in sorted(cotas, key=lambda g: cotas[g] - alvo[g], reverse=True)[: n - sum(alvo.values())]:
        alvo[g] += 1
    escolhidos = []
    for g, v in sorted(grupos.items()):
        v = v[:]
        rnd.shuffle(v)
        escolhidos += v[: max(1, alvo[g])]
    rnd.shuffle(escolhidos)
    return escolhidos[:n]


def triagem_manual(casos: list[dict], entrada=input, pasta: Path = SAIDAS) -> list[dict]:
    """Linha de base: a pessoa tria o caso cru, sem sugestão. Cronometra cada decisão."""
    out = []
    for c in casos:
        print(f"\n{c['caso_id']} | {c.get('canal')} | {c.get('tipo_infracao')} | infrator: {c.get('infrator_tipo')} "
              f"| reinc.: {c.get('reincidencias')} | print: {c.get('evidencia_print')} | captura: {c.get('data_captura')} "
              f"| entrada: {c.get('data_entrada')}\n  url: {c.get('url_infracao')}\n  {c.get('descricao')}")
        t0 = time.perf_counter()
        r = entrada("  destino [n1/n2/d]: ").strip().lower()
        out.append({"caso_id": c["caso_id"], "destino": {"n1": "N1", "n2": "N2"}.get(r, "DEVOLVER"),
                    "tempo_s": round(time.perf_counter() - t0, 1)})
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "linha_base_manual.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


# ---------------------------------------------------------------- integração (simulada)
def chave(caso_id: str) -> str:
    """Chave de idempotência = o caso. A versão da regra é atributo, não identidade."""
    return hashlib.sha256(caso_id.encode()).hexdigest()[:16]


def exportar(sug: list[dict], destino: Path) -> dict:
    """Upsert idempotente no 'sistema próprio' (simulado por um JSON).
    Mesmo caso e mesmo conteúdo: ignora. Mesmo caso com fila ou versão de regra diferente: atualiza o registro
    e guarda o estado anterior em 'historico'. Nunca cria um segundo registro para o mesmo caso."""
    atual = json.loads(destino.read_text(encoding="utf-8")) if destino.exists() else []
    por_chave = {r["chave_idempotencia"]: r for r in atual}
    novos = atualizados = ignorados = pendentes = 0
    for s in sug:
        final = s.get("destino_final")
        if not final:
            pendentes += 1
            continue
        k = chave(s["caso_id"])
        reg = {"chave_idempotencia": k, "caso_id": s["caso_id"], "fila": final,
               "playbook": s.get("playbook"), "prioridade": s.get("prioridade"),
               "motivos": s.get("motivos"), "pacote_passagem": s.get("pacote_passagem"),
               "versao_regras": s["versao_regras"], "decisao": s.get("decisao_humana", "automatica"),
               "revisor": s.get("revisor", ""), "exportado_em": agora(), "historico": []}
        ant = por_chave.get(k)
        if ant is None:
            atual.append(reg)
            por_chave[k] = reg
            novos += 1
        elif (ant["fila"], ant["versao_regras"]) == (final, s["versao_regras"]):
            ignorados += 1
        else:
            hist = ant.get("historico", []) + [{x: ant[x] for x in ("fila", "versao_regras", "decisao", "exportado_em")}]
            ant.update(reg, historico=hist)
            atualizados += 1
    destino.write_text(json.dumps(atual, ensure_ascii=False, indent=2), encoding="utf-8")
    res = {"inseridos": novos, "atualizados": atualizados, "ja_existentes": ignorados,
           "pendentes_revisao": pendentes, "total": len(atual)}
    registrar({"evento": "EXPORTACAO", **res}, destino.parent / "decisoes.jsonl")
    print("exportação:", res)
    return res


# ---------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("sugerir")
    a1.add_argument("--entrada", default=str(RAIZ / "dados" / "casos_amostra.csv"))
    a1.add_argument("--provedor", default="simulado")
    a1.add_argument("--sem-automacao", action="store_true", help="kill switch: tudo para revisão humana")
    a1.add_argument("--saida", default=str(SAIDAS))
    a2 = sub.add_parser("revisar")
    a2.add_argument("--decisoes")
    a2.add_argument("--interativo", action="store_true")
    a2.add_argument("--saida", default=str(SAIDAS))
    a3 = sub.add_parser("exportar")
    a3.add_argument("--saida", default=str(SAIDAS))
    a4 = sub.add_parser("manual")
    a4.add_argument("--entrada", default=str(RAIZ / "dados" / "casos_amostra.csv"))
    a4.add_argument("--limite", type=int, default=15)
    a = ap.parse_args(argv)
    cfg = carregar_cfg()

    if a.cmd == "sugerir":
        if a.sem_automacao:
            cfg["automacao_ativa"] = False
            registrar({"evento": "KILL_SWITCH", "automacao_ativa": False}, Path(a.saida) / "decisoes.jsonl")
        try:
            prov = obter_provedor(a.provedor)
        except FalhaLLM as e:
            print(f"provedor '{a.provedor}' indisponível ({e}); seguindo só com regras e revisão humana")
            prov = obter_provedor("indisponivel")
        sugerir(carregar_casos(Path(a.entrada)), prov, cfg, Path(a.saida))
    elif a.cmd == "revisar":
        pasta = Path(a.saida)
        sug = json.loads((pasta / "sugestoes.json").read_text(encoding="utf-8"))
        if a.interativo:
            decs = revisar_interativo(sug)
            with open(pasta / "revisao_decisoes.csv", "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["caso_id", "decisao", "destino_final", "motivo", "revisor", "tempo_s"])
                w.writeheader()
                w.writerows(decs)
            print(f"decisões salvas em {pasta / 'revisao_decisoes.csv'} (use em: python -m src.medicao --decisoes ...)")
        else:
            decs = carregar_casos(Path(a.decisoes))
        aplicar_decisoes(sug, decs, pasta)
    elif a.cmd == "exportar":
        pasta = Path(a.saida)
        sug = json.loads((pasta / "sugestoes.json").read_text(encoding="utf-8"))
        exportar(sug, pasta / "integracao_sistema.json")
    elif a.cmd == "manual":
        triagem_manual(casos_linha_base(carregar_casos(Path(a.entrada)), a.limite))


if __name__ == "__main__":
    main()

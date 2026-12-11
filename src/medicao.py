"""Comparação antes/depois com os MESMOS casos (dados/casos_amostra.csv) e critérios definidos antes do teste.

    python -m src.medicao

Antes (v0): versão inicial das regras, só pelo tipo de infração, sem validar dados e sem ler o texto;
            toda triagem é feita por uma pessoa (1 toque humano por caso).
Depois (v1): validação + regras + sinais do LLM + trava de conflito + revisão humana só quando necessário.

Tempo: se existirem saidas/linha_base_manual.json (python -m src.triagem manual) e tempos de revisão
(python -m src.triagem revisar --interativo), o relatório usa os tempos MEDIDOS. Sem eles, mostra só
toques humanos e deixa o tempo como hipótese não medida. Nada aqui é extrapolado para a operação inteira.
"""
from __future__ import annotations

import json
from pathlib import Path

from .llm import obter_provedor
from .triagem import (RAIZ, SAIDAS, aplicar_decisoes, carregar_casos, carregar_cfg, regras_v0, triar)

# Critérios fixados ANTES de rodar (também em TESTES.md)
CRITERIOS = {
    "n2_perdidos_auto_max": 0,          # nenhum caso de N2 pode ir sozinho para N1
    "erro_auto_max_pct": 3.0,           # coerente com a meta de 97% de conformidade
    "acuracia_final_min_pct": 97.0,
    "toques_humanos_max_pct": 40.0,     # em relação à linha de base (100% triagem manual)
    "invalidos_devolvidos_min_pct": 100.0,
}


def _pct(a: float, b: float) -> float:
    return round(100 * a / b, 1) if b else 0.0


def medir(casos_csv: Path = RAIZ / "dados" / "casos_amostra.csv",
          decisoes_csv: Path = RAIZ / "dados" / "revisao_exemplo.csv",
          provedor: str = "simulado", pasta: Path = SAIDAS / "medicao", tempos_dir: Path = SAIDAS,
          automacao_ativa: bool | None = None) -> dict:
    casos = carregar_casos(casos_csv)
    gab = {c["caso_id"]: c["gabarito_destino"] for c in casos}
    n = len(casos)
    cfg = carregar_cfg()
    if automacao_ativa is not None:          # a aplicação passa o estado do kill switch da tela
        cfg["automacao_ativa"] = automacao_ativa

    # ---- antes
    v0 = {c["caso_id"]: regras_v0(c) for c in casos}
    antes = {
        "acuracia_pct": _pct(sum(v0[k] == gab[k] for k in gab), n),
        "transferencias_indevidas_n2": sum(v0[k] == "N2" and gab[k] == "N1" for k in gab),
        "n2_perdidos": sum(v0[k] != "N2" and gab[k] == "N2" for k in gab),
        "invalidos_que_chegam_ao_analista": sum(gab[k] == "DEVOLVER" for k in gab),
        "toques_humanos_triagem": n,
    }

    # ---- depois
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "decisoes.jsonl").unlink(missing_ok=True)
    prov = obter_provedor(provedor)
    sug = [triar(c, prov, cfg) for c in casos]
    auto = [s for s in sug if s["status"].startswith("AUTO_")]
    revis = [s for s in sug if s["status"] == "REVISAO"]
    ignoradas: list[str] = []
    aplicar_decisoes(sug, carregar_casos(decisoes_csv), pasta, cfg, ignoradas=ignoradas)
    final = {s["caso_id"]: s.get("destino_final") for s in sug}
    erros_auto = [s["caso_id"] for s in auto if s["destino_final"] != gab[s["caso_id"]]]
    invalidos = [k for k in gab if gab[k] == "DEVOLVER"]
    depois = {
        "auto_pct": _pct(len(auto), n),
        "revisao_pct": _pct(len(revis), n),
        "devolvidos": sum(s["status"] == "DEVOLVER" for s in sug),
        "erros_em_automatico": erros_auto,
        "erro_auto_pct": _pct(len(erros_auto), len(auto)),
        "n2_perdidos_em_automatico": sum(s["destino_final"] == "N1" and gab[s["caso_id"]] == "N2" for s in auto),
        "sugestoes_corrigidas_pelo_humano": [s["caso_id"] for s in revis if s.get("decisao_humana") == "corrigir"],
        "acuracia_sugestao_pct": _pct(sum(s["destino_sugerido"] == gab[s["caso_id"]] for s in sug), n),
        "acuracia_final_pct": _pct(sum(final[k] == gab[k] for k in gab), n),
        "pendentes_sem_decisao": [k for k in gab if not final[k]],
        "decisoes_ignoradas": ignoradas,
        "transferencias_indevidas_n2": sum(final[k] == "N2" and gab[k] == "N1" for k in gab),
        "invalidos_devolvidos_pct": _pct(sum(final[k] == "DEVOLVER" for k in invalidos), len(invalidos)),
        "auditoria_amostral": sum(1 for s in sug if s.get("auditoria")),
        "toques_humanos_triagem": len(revis) + sum(1 for s in sug if s.get("auditoria")),
    }
    depois["toques_humanos_pct_da_base"] = _pct(depois["toques_humanos_triagem"], antes["toques_humanos_triagem"])

    # ---- tempos medidos (se a pessoa rodou os modos interativos)
    tempos = {"status": "não medido: rode 'python -m src.triagem manual' e 'revisar --interativo'"}
    base = tempos_dir / "linha_base_manual.json"
    rev = [float(d["tempo_s"]) for d in carregar_casos(decisoes_csv) if d.get("tempo_s")]
    if base.exists() and rev:
        b = json.loads(base.read_text(encoding="utf-8"))
        med_b = sum(x["tempo_s"] for x in b) / len(b)
        med_r = sum(rev) / len(rev)
        acerto_b = sum(x["destino"] == gab.get(x["caso_id"]) for x in b)
        revisados = [s for s in sug if s.get("decisao_humana")]
        acerto_r = sum(s["destino_final"] == gab[s["caso_id"]] for s in revisados)
        tempos = {"status": "medido (1 pessoa, amostra pequena: não extrapolar)",
                  "casos_cronometrados_manual": len(b), "media_triagem_manual_s": round(med_b, 1),
                  "acerto_linha_base": f"{acerto_b} de {len(b)}",
                  "categorias_linha_base": {g: sum(gab.get(x["caso_id"]) == g for x in b) for g in ("N1", "N2", "DEVOLVER")},
                  "decisoes_manuais_abaixo_de_2s": sum(x["tempo_s"] < 2 for x in b),
                  "revisoes_cronometradas": len(rev), "media_revisao_s": round(med_r, 1),
                  "acerto_revisao": f"{acerto_r} de {len(revisados)}",
                  "revisoes_abaixo_de_2s": sum(t < 2 for t in rev),
                  "segundos_humanos_amostra_antes": round(med_b * n, 0),
                  "segundos_humanos_amostra_depois": round(med_r * depois["toques_humanos_triagem"], 0)}
        # Checagem de validade da MEDIÇÃO (não é critério de sucesso da solução): uma linha de base que erra
        # a maioria dos casos, ou que só tem uma categoria, não serve para comparar tempo.
        cats = [g for g, q in tempos["categorias_linha_base"].items() if q]
        problemas = []
        if acerto_b < 0.7 * len(b):
            problemas.append(f"linha de base acertou só {acerto_b} de {len(b)}")
        if len(cats) < 2:
            problemas.append("linha de base com uma só categoria de caso")
        tempos["comparacao_valida"] = not problemas
        if problemas:
            tempos["status"] = "medição INVÁLIDA para comparar tempo: " + "; ".join(problemas)
            tempos.pop("segundos_humanos_amostra_antes")
            tempos.pop("segundos_humanos_amostra_depois")

    c = CRITERIOS
    checks = {
        "n2_perdidos_auto": depois["n2_perdidos_em_automatico"] <= c["n2_perdidos_auto_max"],
        "erro_auto": depois["erro_auto_pct"] <= c["erro_auto_max_pct"],
        "acuracia_final": depois["acuracia_final_pct"] >= c["acuracia_final_min_pct"],
        "toques_humanos": depois["toques_humanos_pct_da_base"] <= c["toques_humanos_max_pct"],
        "invalidos": depois["invalidos_devolvidos_pct"] >= c["invalidos_devolvidos_min_pct"],
    }
    if not checks["n2_perdidos_auto"] or not checks["erro_auto"]:
        veredito = "FALHA: interromper a automação e revisar regras/prompt"
    elif all(checks.values()):
        veredito = "SUCESSO NA AMOSTRA: seguir para piloto controlado (não autoriza reduzir equipe)"
    else:
        veredito = "REVISAR: ajustar antes do piloto"
    res = {"amostra": n, "provedor_ia": getattr(prov, "nome", provedor), "criterios": c, "antes_v0": antes, "depois_v1": depois,
           "tempos": tempos, "checks": checks, "veredito": veredito}
    (pasta / "resultado.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return res


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--provedor", default="simulado")
    ap.add_argument("--decisoes", default=None,
                    help="CSV de decisões humanas; padrão: o exemplo para a amostra, nenhuma para outros conjuntos")
    ap.add_argument("--casos", default=str(RAIZ / "dados" / "casos_amostra.csv"))
    ap.add_argument("--tempos", default=str(SAIDAS), help="pasta com linha_base_manual.json")
    args = ap.parse_args()
    from .llm import FalhaLLM
    try:
        dec = args.decisoes
        if dec is None:
            dec = (RAIZ / "dados" / "revisao_exemplo.csv") if Path(args.casos).name == "casos_amostra.csv" else None
        if dec is None:
            vazio = SAIDAS / "sem_decisoes.csv"
            vazio.parent.mkdir(parents=True, exist_ok=True)
            vazio.write_text("caso_id,decisao,destino_final,motivo,revisor,tempo_s\n", encoding="utf-8")
            dec = vazio
        r = medir(casos_csv=Path(args.casos), provedor=args.provedor, decisoes_csv=Path(dec),
                  tempos_dir=Path(args.tempos))
    except FalhaLLM as e:
        raise SystemExit(f"provedor de IA indisponível: {e}")
    a, d = r["antes_v0"], r["depois_v1"]
    print(f"\nAmostra: {r['amostra']} casos fictícios | IA: {r['provedor_ia']}\n")
    print(f"ANTES DA REVISÃO HUMANA: automático {d['auto_pct']}% | revisão {d['revisao_pct']}% | erros no automático "
          f"{len(d['erros_em_automatico'])} | N2 em automático para N1 {d['n2_perdidos_em_automatico']} | "
          f"acerto da sugestão {d['acuracia_sugestao_pct']}%\n")
    print(f"{'indicador':42} {'antes (v0)':>12} {'depois (v1)':>12}")
    for rot, x, y in [("acurácia do destino final (%)", a["acuracia_pct"], d["acuracia_final_pct"]),
                      ("transferências indevidas ao N2", a["transferencias_indevidas_n2"], d["transferencias_indevidas_n2"]),
                      ("casos de N2 que iriam para N1", a["n2_perdidos"], d["n2_perdidos_em_automatico"]),
                      ("inválidos que chegam ao analista", a["invalidos_que_chegam_ao_analista"], 0),
                      ("toques humanos na triagem", a["toques_humanos_triagem"], d["toques_humanos_triagem"])]:
        print(f"{rot:42} {x:>12} {y:>12}")
    print(f"\nautomático: {d['auto_pct']}% | revisão: {d['revisao_pct']}% | erros no automático: {d['erros_em_automatico']}")
    print(f"acurácia da sugestão antes da revisão: {d['acuracia_sugestao_pct']}% | corrigidos pelo humano: {d['sugestoes_corrigidas_pelo_humano']}")
    if d["pendentes_sem_decisao"]:
        print("ATENÇÃO: casos em revisão sem decisão humana (contam como erro):", d["pendentes_sem_decisao"],
              "-> rode 'revisar --interativo' e use --decisoes saidas/revisao_decisoes.csv")
    print("tempos:", r["tempos"])
    print("checks:", r["checks"])
    print("VEREDITO:", r["veredito"])


if __name__ == "__main__":
    main()

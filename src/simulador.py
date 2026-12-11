"""Simulador de capacidade N1/N2 (determinístico e verificável).

Todas as contas vêm de config/parametros.json. Nenhum LLM participa do cálculo.

Uso:
    python -m src.simulador                       # todos os cenários do case
    python -m src.simulador --equipe N1=10,N2=11  # testa um dimensionamento
    python -m src.simulador --desvio-n2 0.10      # hipótese: triagem evita 10% das transferências ao N2
    python -m src.simulador --pico 0.15           # estresse: semanas de pico com +15% de entradas
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, asdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PARAMS = RAIZ / "config" / "parametros.json"
SAIDAS = RAIZ / "saidas"
SEMANAS_PICO = (3, 7, 11)  # semanas em que o teste de estresse aplica o pico


def carregar_parametros(caminho: Path = PARAMS) -> dict:
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def minutos_disponiveis(p: dict) -> float:
    """Minutos de execução por analista por semana (40 h x 60 x 65% = 1.560)."""
    return p["jornada_horas_semana"] * 60 * p["disponibilidade_execucao"]


def capacidade_casos(pessoas: float, acoes_por_caso: float, min_por_acao: float, min_disp: float) -> float:
    """Casos/semana = pessoas x min disponíveis / (ações por caso x min por ação)."""
    if pessoas <= 0 or acoes_por_caso <= 0 or min_por_acao <= 0:
        raise ValueError("pessoas, ações por caso e minutos por ação precisam ser maiores que zero")
    return pessoas * min_disp / (acoes_por_caso * min_por_acao)


def fila_alvo_casos(p: dict, nivel: str) -> float:
    """Estoque de fila aceitável = entradas diárias atuais x dias úteis de espera tolerados."""
    n = p["niveis"][nivel]
    return n["entradas_semana"] / 5 * n["fila_alvo_dias_uteis"]


def excesso_fila(p: dict, nivel: str) -> float:
    """Parte da fila inicial acima do estoque aceitável: é o que precisa ser reduzido na janela."""
    return max(0.0, p["niveis"][nivel]["fila_inicial"] - fila_alvo_casos(p, nivel))


def fte_necessario(casos_semana: float, acoes_por_caso: float, min_por_acao: float,
                   min_disp: float, utilizacao: float = 1.0) -> float:
    """Analistas necessários para executar `casos_semana` com a utilização-alvo."""
    return casos_semana * acoes_por_caso * min_por_acao / (min_disp * utilizacao)


def simular_fila(capacidade: float, entradas: list[float], fila_inicial: float) -> list[dict]:
    """Fila semana a semana: fila_fim = max(0, fila_ini + entradas - capacidade)."""
    fila = fila_inicial
    out = []
    for i, e in enumerate(entradas, start=1):
        concluidos = min(capacidade, fila + e)
        fim = fila + e - concluidos
        espera = fim / capacidade * 5 if capacidade else math.inf  # dias úteis (FIFO, aproximação)
        out.append({"semana": i, "fila_inicio": round(fila, 1), "entradas": round(e, 1),
                    "concluidos": round(concluidos, 1), "fila_fim": round(fim, 1),
                    "espera_estimada_dias_uteis": round(espera, 2)})
        fila = fim
    return out


@dataclass
class Resultado:
    nivel: str
    cenario: str
    pessoas: float
    min_por_acao: float
    acoes_por_caso: float
    entradas: float
    capacidade: float
    saldo: float
    utilizacao: float
    fila_semana_final: float
    semanas_para_zerar_fila: float | None
    espera_final_dias_uteis: float
    espera_max_dias_uteis: float
    utilizacao_semana_pico: float
    cabe_no_sla: bool
    folga_variabilidade: bool


def avaliar(p: dict, nivel: str, pessoas: float, min_por_acao: float, crescimento: bool,
            cenario: str, acoes_por_caso: float | None = None, entradas_base: float | None = None,
            pico: float = 0.0) -> tuple[Resultado, list[dict]]:
    n = p["niveis"][nivel]
    md = minutos_disponiveis(p)
    acoes = acoes_por_caso if acoes_por_caso is not None else n["acoes_por_caso"]
    base = entradas_base if entradas_base is not None else n["entradas_semana"]
    entradas = base * (1 + p["crescimento_entradas"]) if crescimento else base
    cap = capacidade_casos(pessoas, acoes, min_por_acao, md)
    serie = [entradas * (1 + pico) if (pico and s in SEMANAS_PICO) else entradas
             for s in range(1, p["semanas_simuladas"] + 1)]
    fila = simular_fila(cap, serie, n["fila_inicial"])
    saldo = cap - entradas
    zerar = (n["fila_inicial"] / saldo) if saldo > 0 else None
    espera = fila[-1]["espera_estimada_dias_uteis"]
    espera_max = max(s["espera_estimada_dias_uteis"] for s in fila)   # pior semana, não só a última
    util_pico = max(serie) / cap
    r = Resultado(nivel, cenario, pessoas, min_por_acao, acoes, round(entradas, 1), round(cap, 1),
                  round(saldo, 1), round(entradas / cap, 3), fila[-1]["fila_fim"],
                  round(zerar, 1) if zerar is not None else None, espera, round(espera_max, 2), round(util_pico, 3),
                  espera_max <= n["sla_dias_uteis"] and saldo >= 0,
                  util_pico <= p["utilizacao_alvo"])
    return r, fila


def cenarios_do_case(p: dict, pico: float = 0.0) -> list[Resultado]:
    """Matriz exigida pelo case: equipe atual/proposta x tempo atual/projetado x demanda atual/+20%."""
    out = []
    for nivel, n in p["niveis"].items():
        for rot_eq, pessoas in (("atual", n["analistas_atuais"]), ("proposta", n["equipe_proposta"])):
            for rot_t, t in (("tempo atual", n["min_por_acao_atual"]), ("tempo projetado", n["min_por_acao_projetado"])):
                for cresc in (False, True):
                    nome = f"equipe {rot_eq} ({pessoas}) · {rot_t} ({t} min) · demanda {'+20%' if cresc else 'atual'}"
                    out.append(avaliar(p, nivel, pessoas, t, cresc, nome, pico=pico)[0])
    return out


def dimensionamento(p: dict, desvio_n2: float = 0.0, acao_extra_n1: float = 1.0) -> list[dict]:
    """FTE necessários com +20%, redução da fila na janela e utilização-alvo.

    desvio_n2: fração das entradas de N2 que a triagem deixaria de transferir (HIPÓTESE).
    Esses casos não somem: continuam em N1 com `acao_extra_n1` ação a mais cada.
    Assim o ganho não é contado duas vezes (sai de N2, entra como esforço em N1).
    """
    md = minutos_disponiveis(p)
    jan = p["janela_reducao_fila_semanas"]
    out = []
    n2_base = p["niveis"]["N2"]["entradas_semana"]
    desviados = n2_base * desvio_n2
    for nivel, n in p["niveis"].items():
        ent = n["entradas_semana"]
        acoes = n["acoes_por_caso"]
        if nivel == "N2":
            ent = ent - desviados
        if nivel == "N1" and desvio_n2:
            acoes = (n["entradas_semana"] * acoes + desviados * acao_extra_n1) / n["entradas_semana"]
        ent_fut = ent * (1 + p["crescimento_entradas"])
        extra_fila = excesso_fila(p, nivel) / jan
        for rot_t, t in (("atual", n["min_por_acao_atual"]), ("projetado", n["min_por_acao_projetado"])):
            for util in (1.0, p["utilizacao_alvo"]):
                fte = fte_necessario(ent_fut + extra_fila, acoes, t, md, util)
                out.append({"nivel": nivel, "tempo": f"{rot_t} ({t} min)", "utilizacao": util,
                            "acoes_por_caso": round(acoes, 3),
                            "casos_semana": round(ent_fut + extra_fila, 1),
                            "fte": round(fte, 2), "pessoas": math.ceil(round(fte, 6))})
    return out


def _tabela(linhas: list[dict]) -> str:
    if not linhas:
        return ""
    cab = list(linhas[0].keys())
    s = "| " + " | ".join(cab) + " |\n|" + "---|" * len(cab) + "\n"
    for l in linhas:
        s += "| " + " | ".join("" if v is None else str(v) for v in l.values()) + " |\n"
    return s


def relatorio(p: dict, equipe: dict[str, float] | None, desvio_n2: float, pico: float) -> str:
    md = minutos_disponiveis(p)
    r = [f"# Relatório de capacidade (gerado por src/simulador.py)\n",
         f"Minutos de execução por analista/semana: {p['jornada_horas_semana']} h x 60 x "
         f"{p['disponibilidade_execucao']:.0%} = **{md:.0f} min**\n",
         "Capacidade (casos/semana) = pessoas x min disponíveis / (ações por caso x min por ação). "
         "Saldo = capacidade - entradas. Saldo negativo aumenta a fila.\n"]
    if pico:
        r.append(f"\n**Teste de estresse:** semanas {SEMANAS_PICO} com +{pico:.0%} de entradas.\n")
    for nivel in p["niveis"]:
        linhas = [ {k: v for k, v in asdict(x).items() if k not in ("nivel",)}
                   for x in cenarios_do_case(p, pico) if x.nivel == nivel]
        r.append(f"\n## {nivel}: cenários do case\n\n" + _tabela(linhas))
    r.append(f"\n## Dimensionamento necessário (+{p['crescimento_entradas']:.0%} e excesso de fila eliminado em "
             f"{p['janela_reducao_fila_semanas']} semanas)\n\n")
    for nivel in p["niveis"]:
        r.append(f"- {nivel}: fila-alvo = {fila_alvo_casos(p, nivel):.0f} casos "
                 f"({p['niveis'][nivel]['fila_alvo_dias_uteis']} dia útil de entradas); excesso a reduzir = "
                 f"{excesso_fila(p, nivel):.0f} casos -> {excesso_fila(p, nivel) / p['janela_reducao_fila_semanas']:.0f} casos/semana extras\n")
    r.append("\n")
    if desvio_n2:
        r.append(f"Hipótese aplicada: triagem evita {desvio_n2:.0%} das entradas de N2 "
                 f"(casos continuam em N1 com +1 ação cada). **Não é ganho comprovado.**\n\n")
    r.append(_tabela(dimensionamento(p, desvio_n2)))
    if equipe:
        r.append("\n## Dimensionamento testado\n")
        for nivel, pessoas in equipe.items():
            n = p["niveis"][nivel]
            for rot_t, t in (("tempo atual", n["min_por_acao_atual"]), ("tempo projetado", n["min_por_acao_projetado"])):
                for cresc in (False, True):
                    res, fila = avaliar(p, nivel, pessoas, t, cresc,
                                        f"{pessoas:g} pessoas · {rot_t} · demanda {'+20%' if cresc else 'atual'}", pico=pico)
                    r.append(f"\n### {nivel}: {res.cenario}\n\ncapacidade {res.capacidade} | saldo {res.saldo} | "
                             f"utilização {res.utilizacao:.0%} (alvo ≤ {p['utilizacao_alvo']:.0%}: {'ok' if res.folga_variabilidade else 'SEM FOLGA'}) | cabe no SLA ({n['sla_dias_uteis']} d.u.): "
                             f"{'sim' if res.cabe_no_sla else 'NÃO'} (pior semana: {res.espera_max_dias_uteis} d.u.; "
                             f"utilização na semana de maior entrada: {res.utilizacao_semana_pico:.0%})\n\n" + _tabela(fila))
    return "".join(r)


def _parse_equipe(txt: str | None) -> dict[str, float] | None:
    if not txt:
        return None
    return {k.strip(): float(v) for k, v in (x.split("=") for x in txt.split(","))}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--equipe", help="Ex.: N1=10,N2=11")
    ap.add_argument("--desvio-n2", type=float, default=0.0)
    ap.add_argument("--pico", type=float, default=0.0)
    ap.add_argument("--params", default=str(PARAMS))
    ap.add_argument("--saida", default=str(SAIDAS / "capacidade.md"))
    a = ap.parse_args(argv)
    p = carregar_parametros(Path(a.params))
    for nivel, n in (_parse_equipe(a.equipe) or {}).items():
        if n <= 0:
            ap.error(f"equipe do {nivel} precisa ser maior que zero")
    texto = relatorio(p, _parse_equipe(a.equipe), a.desvio_n2, a.pico)
    Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    Path(a.saida).write_text(texto, encoding="utf-8")
    print(texto)
    print(f"\n[salvo em {a.saida}]")


if __name__ == "__main__":
    main()

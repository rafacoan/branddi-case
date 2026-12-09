"""Contas de capacidade conferidas à mão (ver PROJETO.md, seção 1)."""
import pytest
from src.simulador import (avaliar, capacidade_casos, carregar_parametros, dimensionamento,
                           excesso_fila, minutos_disponiveis, simular_fila)

P = carregar_parametros()
MD = minutos_disponiveis(P)


def test_minutos_por_analista():
    assert MD == pytest.approx(1560)  # 40 h x 60 x 0,65


@pytest.mark.parametrize("nivel,pessoas,tempo,esperado", [
    ("N1", 12, 9, 1155.6), ("N1", 7, 5, 1213.3), ("N1", 7, 9, 674.1),
    ("N2", 9, 12, 390.0), ("N2", 7, 9, 404.4), ("N2", 7, 12, 303.3),
])
def test_capacidade_base_e_proposta(nivel, pessoas, tempo, esperado):
    n = P["niveis"][nivel]
    assert capacidade_casos(pessoas, n["acoes_por_caso"], tempo, MD) == pytest.approx(esperado, abs=0.05)


def test_n2_hoje_ja_acumula_fila():
    r, fila = avaliar(P, "N2", 9, 12, False, "base")
    assert r.saldo == pytest.approx(-30)
    assert fila[0]["fila_fim"] == pytest.approx(210)       # 180 + 420 - 390
    assert fila[-1]["fila_fim"] == pytest.approx(180 + 12 * 30)


def test_proposta_com_crescimento():
    n1, _ = avaliar(P, "N1", 7, 5, True, "x")
    n2, _ = avaliar(P, "N2", 7, 9, True, "x")
    assert n1.entradas == pytest.approx(960) and n1.saldo == pytest.approx(253.3, abs=0.05)
    assert n2.entradas == pytest.approx(504) and n2.saldo == pytest.approx(-99.6, abs=0.05)
    assert n1.cabe_no_sla and not n2.cabe_no_sla


def test_fila_nunca_negativa():
    assert all(s["fila_fim"] >= 0 for s in simular_fila(2000, [800] * 5, 140))


def test_excesso_de_fila():
    assert excesso_fila(P, "N1") == pytest.approx(60)   # 140 - 800/5*0,5
    assert excesso_fila(P, "N2") == pytest.approx(96)   # 180 - 420/5*1


def test_fte_necessario():
    d = {(x["nivel"], x["tempo"][:5], x["utilizacao"]): x for x in dimensionamento(P)}
    assert d[("N1", "proje", 0.85)]["pessoas"] == 7
    assert d[("N2", "proje", 0.85)]["pessoas"] == 11
    assert d[("N2", "atual", 1.0)]["fte"] == pytest.approx(12.18, abs=0.01)


def test_desvio_n2_nao_conta_ganho_duas_vezes():
    """Casos que deixam de ir ao N2 continuam em N1 com 1 ação a mais: o esforço muda de lugar, não some."""
    sem = {(x["nivel"], x["tempo"], x["utilizacao"]): x for x in dimensionamento(P)}
    com = {(x["nivel"], x["tempo"], x["utilizacao"]): x for x in dimensionamento(P, desvio_n2=0.10)}
    k1 = ("N1", "atual (9 min)", 1.0)
    k2 = ("N2", "atual (12 min)", 1.0)
    assert com[k1]["acoes_por_caso"] > sem[k1]["acoes_por_caso"]
    assert com[k2]["casos_semana"] < sem[k2]["casos_semana"]


def test_rampa_dos_remanejados_para_o_n2():
    """2 analistas vindos do N1 rendem 50% nas 4 primeiras semanas (9 + 1 efetivo), depois 100% (11)."""
    n = P["niveis"]["N2"]
    cap_rampa = capacidade_casos(10, n["acoes_por_caso"], n["min_por_acao_atual"], MD)
    cap_cheia = capacidade_casos(11, n["acoes_por_caso"], n["min_por_acao_atual"], MD)
    f1 = simular_fila(cap_rampa, [420] * 4, n["fila_inicial"])
    f2 = simular_fila(cap_cheia, [420] * 4, f1[-1]["fila_fim"])
    assert cap_rampa == pytest.approx(433.3, abs=0.05)
    assert f1[-1]["fila_fim"] == pytest.approx(126.7, abs=0.1)          # fila para de crescer e cai
    assert f2[0]["fila_fim"] <= 84                                       # na 5ª semana abaixo da fila-alvo

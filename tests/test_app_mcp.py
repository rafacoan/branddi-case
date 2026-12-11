"""Aplicação web (API) e servidor MCP, sem tocar nas saídas do repositório."""
import asyncio
import json
import os
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from src import app as m
    monkeypatch.setattr(m, "SAIDAS", tmp_path)
    monkeypatch.setattr(m, "DECISOES_UI", tmp_path / "revisao_decisoes.csv")
    monkeypatch.setattr(m, "BASE", tmp_path / "linha_base_manual.json")
    return TestClient(m.app)


def test_app_triagem_revisao_e_exportacao(cliente):
    r = cliente.post("/api/triagem", json={"provedor": "simulado"}).json()
    assert len(r) == 34
    rev = [s for s in r if s["status"] == "REVISAO"]
    assert len(rev) == 7
    ruim = cliente.post("/api/revisao", json={"caso_id": "C032", "decisao": "corrigir", "destino_final": "N1", "motivo": ""})
    assert ruim.status_code == 400                                       # correção sem motivo é recusada
    ok = cliente.post("/api/revisao", json={"caso_id": "C032", "decisao": "corrigir", "destino_final": "N1",
                                            "motivo": "negação", "tempo_s": 4.2}).json()
    assert ok["destino_final"] == "N1" and ok["tempo_revisao_s"] == 4.2
    e1 = cliente.post("/api/exportar").json()
    e2 = cliente.post("/api/exportar").json()
    assert e1["pendentes_revisao"] == 6 and e2["inseridos"] == 0


def test_app_kill_switch_e_linha_base(cliente):
    cliente.post("/api/automacao", json={"ativa": False})
    r = cliente.post("/api/triagem", json={"provedor": "simulado"}).json()
    assert not any(s["status"].startswith("AUTO_") for s in r)
    cliente.post("/api/automacao", json={"ativa": True})
    casos = cliente.get("/api/linha-base/casos?limite=3").json()
    assert len(casos) == 3 and "gabarito_destino" not in casos[0]       # sem gabarito na tela
    assert cliente.post("/api/linha-base", json={"caso_id": "C001", "destino": "N1", "tempo_s": 9}).json()["registrados"] == 1


def test_app_capacidade_confere_com_simulador(cliente):
    r = cliente.post("/api/capacidade", json={"equipe": {"N1": 7, "N2": 7}}).json()
    res = {k.split(" · ")[0] + k.split(" · ")[2]: v["resultado"] for k, v in r["filas"].items()}
    assert res["N2tempo projetado"]["saldo"] == pytest.approx(-99.6, abs=0.05)
    assert res["N1tempo projetado"]["saldo"] == pytest.approx(253.3, abs=0.05)
    alt = cliente.post("/api/capacidade", json={"equipe": {"N1": 7, "N2": 7},
                                                 "parametros": {"niveis": {"N1": {"min_por_acao_projetado": 6}}}}).json()
    n1 = next(v for k, v in alt["filas"].items() if k.startswith("N1") and "projetado" in k)["resultado"]
    assert n1["capacidade"] == pytest.approx(1011.1, abs=0.05)


def test_mcp_lista_registra_e_recusa(tmp_path):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    arq = tmp_path / "respostas.json"

    async def rodar():
        p = StdioServerParameters(command=sys.executable, args=["-m", "src.mcp_server"], cwd=str(RAIZ),
                                  env={**os.environ, "BRANDDI_RESPOSTAS": str(arq)})
        async with stdio_client(p) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                nomes = {t.name for t in (await s.list_tools()).tools}
                res = await s.call_tool("casos_pendentes", {"limite": 100})
                pend = json.loads(res.content[0].text)["casos"]
                base = dict(contestacao=False, relacao_comercial=False, ameaca_juridica=False, risco_consumidor=False,
                            confianca=0.9, resumo="r", justificativa="j", modelo="teste")
                ok = json.loads((await s.call_tool("registrar_analise", {**base, "caso_id": "C001", "destino_sugerido": "N1"})).content[0].text)
                ruim = json.loads((await s.call_tool("registrar_analise", {**base, "caso_id": "C002", "destino_sugerido": "N3"})).content[0].text)
                val = json.loads((await s.call_tool("casos_pendentes", {"conjunto": "validacao", "limite": 100})).content[0].text)
                assert val["pendentes_total"] == 20 and val["casos"][0]["caso_id"] == "H001"
                return nomes, pend, ok, ruim

    nomes, pend, ok, ruim = asyncio.run(rodar())
    assert {"instrucoes_analise", "casos_pendentes", "registrar_analise", "progresso"} <= nomes
    assert len(pend) == 34 and set(pend[0]) == {"caso_id", "descricao"}  # sem gabarito
    assert ok["ok"] and not ruim["ok"]
    d = json.loads(arq.read_text(encoding="utf-8"))
    assert list(d["respostas"]) == ["C001"] and d["coleta"] == "agente via MCP"


def test_app_resultado_medido_nao_depende_da_triagem(cliente):
    cliente.post("/api/triagem", json={"provedor": "simulado", "conjunto": "validacao"})
    r = cliente.get("/api/medicao?fonte=evidencia").json()
    assert r["veredito"].startswith("SUCESSO") and r["tempos"]["acerto_linha_base"] == "9 de 15"

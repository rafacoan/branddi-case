"""Aplicação web: triagem, fila de revisão humana, linha de base cronometrada, resultado e capacidade.

    python -m src.app            # abre em http://127.0.0.1:8000

Reaproveita os mesmos módulos da linha de comando (regras, IA, log, exportação, simulador).
Integração com o sistema próprio continua simulada (saidas/integracao_sistema.json).
"""
from __future__ import annotations

import copy
import csv
import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from . import simulador
from .llm import FalhaLLM, arquivos_respostas, obter_provedor
from .medicao import medir
from .triagem import (RAIZ, SAIDAS, aplicar_decisoes, carregar_casos, carregar_cfg, casos_linha_base, exportar,
                      registrar, sugerir)

WEB = RAIZ / "web"
CASOS = RAIZ / "dados" / "casos_amostra.csv"
DECISOES_UI = SAIDAS / "revisao_decisoes.csv"
BASE = SAIDAS / "linha_base_manual.json"
CAMPOS_DEC = ["caso_id", "decisao", "destino_final", "motivo", "revisor", "tempo_s"]

app = FastAPI(title="Triagem Branddi (case)")
ESTADO_ARQ = SAIDAS / "estado_app.json"
ESTADO = {"automacao_ativa": carregar_cfg()["automacao_ativa"], "provedor": "simulado", "conjunto": "amostra"}
if ESTADO_ARQ.exists():   # kill switch, fonte de IA e conjunto sobrevivem a reinício da aplicação
    ESTADO.update(json.loads(ESTADO_ARQ.read_text(encoding="utf-8")))


def _salvar_estado() -> None:
    SAIDAS.mkdir(parents=True, exist_ok=True)
    ESTADO_ARQ.write_text(json.dumps(ESTADO), encoding="utf-8")


# ------------------------------------------------------------------ util
def _sug() -> list[dict]:
    p = SAIDAS / "sugestoes.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def _provedores() -> dict:
    disp = {"simulado": "IA simulada (palavras-chave, sem rede)"}
    for r in arquivos_respostas():
        d = json.loads(r.read_text(encoding="utf-8"))
        chave = "gravado:" + r.stem.removeprefix("respostas_llm_")
        disp[chave] = (f"LLM real: {d.get('modelo')}, prompt {d.get('versao_prompt')} "
                       f"({d.get('coleta')}, {d.get('data')}), {len(d.get('respostas', {}))} respostas")
    if os.environ.get("ANTHROPIC_API_KEY"):
        disp["anthropic"] = "LLM real via API Anthropic"
    disp["indisponivel"] = "Teste de falha: IA fora do ar"
    return disp


# ------------------------------------------------------------------ páginas
@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


@app.get("/api/estado")
def estado():
    s = _sug()
    return {**ESTADO, "provedores": _provedores(), "versao_regras": carregar_cfg()["versao_regras"],
            "resumo": {k: sum(1 for x in s if x["status"] == k)
                       for k in ("AUTO_N1", "AUTO_N2", "REVISAO", "DECIDIDO", "DEVOLVER")}}


class Automacao(BaseModel):
    ativa: bool


@app.post("/api/automacao")
def automacao(a: Automacao):
    ESTADO["automacao_ativa"] = a.ativa
    SAIDAS.mkdir(parents=True, exist_ok=True)
    _salvar_estado()
    registrar({"evento": "KILL_SWITCH", "automacao_ativa": a.ativa, "origem": "app"}, SAIDAS / "decisoes.jsonl")
    return ESTADO


# ------------------------------------------------------------------ triagem
class Triagem(BaseModel):
    provedor: str = "simulado"
    conjunto: str = "amostra"


@app.post("/api/triagem")
def triagem(t: Triagem):
    cfg = carregar_cfg()
    cfg["automacao_ativa"] = ESTADO["automacao_ativa"]
    try:
        prov = obter_provedor(t.provedor)
    except (FalhaLLM, KeyError) as e:
        raise HTTPException(400, f"provedor indisponível: {e}")
    ESTADO["provedor"] = t.provedor
    (SAIDAS / "sugestoes.json").unlink(missing_ok=True)
    DECISOES_UI.unlink(missing_ok=True)
    ESTADO["conjunto"] = t.conjunto
    _salvar_estado()
    return sugerir(carregar_casos(_conj(t.conjunto)), prov, cfg, SAIDAS)


def _conj(nome: str) -> Path:
    p = {"amostra": CASOS, "validacao": RAIZ / "dados" / "casos_validacao.csv"}.get(nome)
    if p is None:
        raise HTTPException(400, f"conjunto inválido: {nome}")
    return p


@app.get("/api/sugestoes")
def sugestoes():
    return _sug()


class Decisao(BaseModel):
    caso_id: str
    decisao: str
    destino_final: str = ""
    motivo: str = ""
    revisor: str = "analista.app"
    tempo_s: float | None = None


@app.post("/api/revisao")
def revisao(d: Decisao):
    sug = _sug()
    try:
        aplicar_decisoes(sug, [d.model_dump()], SAIDAS)
    except ValueError as e:
        raise HTTPException(400, str(e))
    linhas = [l for l in (carregar_casos(DECISOES_UI) if DECISOES_UI.exists() else []) if l["caso_id"] != d.caso_id]
    linhas.append({k: ("" if v is None else v) for k, v in d.model_dump().items()})
    with open(DECISOES_UI, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_DEC)
        w.writeheader()
        w.writerows(linhas)
    return next(s for s in sug if s["caso_id"] == d.caso_id)


@app.post("/api/exportar")
def exportar_api():
    return exportar(_sug(), SAIDAS / "integracao_sistema.json")


# ------------------------------------------------------------------ linha de base (triagem manual cronometrada)
@app.get("/api/linha-base/casos")
def base_casos(limite: int = 15):
    ocultar = {"gabarito_destino", "gabarito_motivo"}
    return [{k: v for k, v in c.items() if k not in ocultar} for c in casos_linha_base(carregar_casos(CASOS), limite)]


class Base(BaseModel):
    caso_id: str
    destino: str
    tempo_s: float


@app.post("/api/linha-base")
def base_registrar(b: Base):
    atual = json.loads(BASE.read_text(encoding="utf-8")) if BASE.exists() else []
    atual = [x for x in atual if x["caso_id"] != b.caso_id] + [b.model_dump()]
    SAIDAS.mkdir(parents=True, exist_ok=True)
    BASE.write_text(json.dumps(atual, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"registrados": len(atual)}


@app.delete("/api/linha-base")
def base_limpar():
    BASE.unlink(missing_ok=True)
    return {"registrados": 0}


# ------------------------------------------------------------------ resultado
EVIDENCIA_MEDIDA = RAIZ / "evidencias" / "2026-12-11_medicao_humana_prompt_v3"


@app.get("/api/medicao")
def medicao(provedor: str | None = None, fonte: str = "rodada"):
    if fonte == "evidencia":
        # Resultado medido e congelado: não depende da última triagem feita na tela.
        r = medir(casos_csv=CASOS, provedor="gravado:prompt_v3",
                  decisoes_csv=EVIDENCIA_MEDIDA / "revisao_decisoes.csv", tempos_dir=EVIDENCIA_MEDIDA,
                  pasta=SAIDAS / "medicao_evidencia", automacao_ativa=True)
        r["fonte_decisoes"] = "evidencias/" + EVIDENCIA_MEDIDA.name
        r["conjunto"] = "amostra"
        return r
    prov = provedor or ESTADO["provedor"]
    exemplo = RAIZ / "dados" / "revisao_exemplo.csv"
    dec = DECISOES_UI if DECISOES_UI.exists() else exemplo
    if ESTADO["conjunto"] != "amostra" and dec == exemplo:
        dec = SAIDAS / "sem_decisoes.csv"
        dec.write_text(",".join(CAMPOS_DEC) + "\n", encoding="utf-8")
    try:
        r = medir(casos_csv=_conj(ESTADO["conjunto"]), provedor=prov, decisoes_csv=dec, tempos_dir=SAIDAS,
                  automacao_ativa=ESTADO["automacao_ativa"])
    except (FalhaLLM, KeyError) as e:
        raise HTTPException(400, f"provedor indisponível: {e}")
    except ValueError as e:
        raise HTTPException(400, f"não foi possível medir: {e}. Rode a triagem de novo.")
    r["fonte_decisoes"] = dec.name
    r["conjunto"] = ESTADO["conjunto"]
    return r


# ------------------------------------------------------------------ capacidade
class Capacidade(BaseModel):
    parametros: dict | None = None
    equipe: dict[str, float] = {"N1": 10, "N2": 11}
    pico: float = 0.0


@app.post("/api/capacidade")
def capacidade(c: Capacidade):
    p = copy.deepcopy(simulador.carregar_parametros())
    for k, v in (c.parametros or {}).items():
        if k == "niveis":
            for n, campos in v.items():
                p["niveis"][n].update(campos)
        else:
            p[k] = v
    try:
        cen = [r.__dict__ for r in simulador.cenarios_do_case(p, c.pico)]
        if any(v <= 0 for v in c.equipe.values()):
            raise ValueError("equipe precisa ser maior que zero")
    except ValueError as e:
        raise HTTPException(400, str(e))
    filas = {}
    for n, pessoas in c.equipe.items():
        cfg = p["niveis"][n]
        for rot, t in (("atual", cfg["min_por_acao_atual"]), ("projetado", cfg["min_por_acao_projetado"])):
            res, fila = simulador.avaliar(p, n, pessoas, t, True, f"{n} {rot}", pico=c.pico)
            filas[f"{n} · {pessoas:g} pessoas · tempo {rot} · +{p['crescimento_entradas']:.0%}"] = {
                "resultado": res.__dict__, "fila": fila}
    return {"min_disponiveis": simulador.minutos_disponiveis(p), "cenarios": cen,
            "dimensionamento": simulador.dimensionamento(p), "filas": filas, "parametros": p}


# ------------------------------------------------------------------ log
@app.get("/api/log")
def log(n: int = 60):
    p = SAIDAS / "decisoes.jsonl"
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()[-n:]][::-1]


def main() -> None:
    import uvicorn
    print("Abra http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("PORTA", 8000)), log_level="warning")


if __name__ == "__main__":
    main()

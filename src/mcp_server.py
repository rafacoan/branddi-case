"""Servidor MCP da triagem: um agente de IA (ex.: Muse) analisa os casos e devolve os sinais.

Quem chama é o agente: ele lista os casos pendentes, lê as instruções, analisa com o próprio modelo e registra a
análise. O servidor valida cada resposta com o mesmo contrato JSON da triagem (src/llm.py) e grava em
dados/respostas_llm_prompt_vN.json (N = versão do prompt), que a aplicação usa pelo provedor 'gravado'. O agente nunca decide o destino final:
as regras, a trava de conflito e a revisão humana continuam valendo.

    python -m src.mcp_server                       # stdio (o agente sobe o processo na própria máquina)
    python -m src.mcp_server --http --porta 8765   # Streamable HTTP (para expor via túnel/HTTPS)

O gabarito nunca é exposto pelas ferramentas.
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import date
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from .llm import SINAIS, FalhaLLM, arquivo_respostas, validar_resposta, versao_prompt
from .triagem import RAIZ, carregar_casos

CONJUNTOS = {"amostra": RAIZ / "dados" / "casos_amostra.csv", "validacao": RAIZ / "dados" / "casos_validacao.csv"}
RESPOSTAS = Path(os.environ.get("BRANDDI_RESPOSTAS", arquivo_respostas()))
PROMPT = RAIZ / "prompts" / "triagem_llm.md"

mcp = MCPServer(
    name="branddi-triagem",
    instructions=(
        "Servidor de triagem de casos de proteção de marca. Use 'instrucoes_analise' uma vez, depois "
        "'casos_pendentes' (conjunto 'amostra' e depois 'validacao') e, para cada caso, 'registrar_analise'. Analise SOMENTE a descrição recebida pela "
        "ferramenta: não leia arquivos do repositório (o gabarito está lá e invalidaria o teste)."),
)


def _ler() -> dict:
    if RESPOSTAS.exists():
        return json.loads(RESPOSTAS.read_text(encoding="utf-8"))
    return {"modelo": None, "data": None, "coleta": "agente via MCP", "versao_prompt": versao_prompt(),
            "respostas": {}, "invalidas": []}


def _todos() -> list[dict]:
    return [c for p in CONJUNTOS.values() if p.exists() for c in carregar_casos(p)]


def _gravar(d: dict) -> None:
    RESPOSTAS.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")


@mcp.tool()
def instrucoes_analise() -> str:
    """Retorna o prompt com o contrato de saída (sinais, resumo, destino sugerido, confiança, justificativa)."""
    texto = PROMPT.read_text(encoding="utf-8").split("---", 1)[1]
    return texto.split("Descrição do caso:")[0].strip()


@mcp.tool()
def casos_pendentes(conjunto: str = "amostra", limite: int = 50) -> dict:
    """Casos ainda sem análise registrada: apenas caso_id e descrição livre (sem gabarito).
    conjunto: "amostra" (34 casos) ou "validacao" (20 casos novos, para checar generalização)."""
    if conjunto not in CONJUNTOS:
        return {"erro": f"conjunto inválido: {conjunto}", "opcoes": list(CONJUNTOS)}
    feitos = set(_ler()["respostas"])
    out = [{"caso_id": c["caso_id"], "descricao": c.get("descricao", "")}
           for c in carregar_casos(CONJUNTOS[conjunto]) if c["caso_id"] not in feitos]
    lote = out[: max(1, min(limite, 200))]
    return {"casos": lote, "neste_lote": len(lote), "pendentes_total": len(out)}


@mcp.tool()
def registrar_analise(caso_id: str, contestacao: bool, relacao_comercial: bool, ameaca_juridica: bool,
                      risco_consumidor: bool, destino_sugerido: str, confianca: float, resumo: str,
                      justificativa: str, modelo: str) -> dict:
    """Registra a análise de um caso. É validada pelo contrato; resposta inválida é recusada e não é gravada.
    destino_sugerido: "N1" ou "N2". confianca: 0 a 1. modelo: nome do modelo que fez a análise."""
    ids = {c["caso_id"] for c in _todos()}
    if caso_id not in ids:
        return {"ok": False, "erro": f"caso inexistente: {caso_id}"}
    r = {"sinais": dict(zip(SINAIS, (contestacao, relacao_comercial, ameaca_juridica, risco_consumidor))),
         "destino_sugerido": destino_sugerido, "confianca": confianca, "resumo": resumo,
         "justificativa": justificativa}
    d = _ler()
    try:
        d["respostas"][caso_id] = validar_resposta(r)
    except FalhaLLM as e:
        d["invalidas"].append(f"{caso_id}: {e}")
        _gravar(d)
        return {"ok": False, "erro": str(e)}
    d["modelo"], d["data"], d["coleta"], d["versao_prompt"] = modelo, date.today().isoformat(), "agente via MCP", versao_prompt()
    _gravar(d)
    return {"ok": True, "registradas": len(d["respostas"]), "faltam": len(ids) - len(d["respostas"])}


@mcp.tool()
def progresso() -> dict:
    """Quantos casos já têm análise, quantos faltam e quantas respostas foram recusadas."""
    d = _ler()
    falta = {k: sum(1 for c in carregar_casos(p) if c["caso_id"] not in d["respostas"])
             for k, p in CONJUNTOS.items() if p.exists()}
    return {"registradas": len(d["respostas"]), "faltam_por_conjunto": falta, "recusadas": len(d["invalidas"]),
            "modelo": d["modelo"], "versao_prompt": versao_prompt(), "arquivo": RESPOSTAS.name}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--http", action="store_true")
    ap.add_argument("--porta", type=int, default=8765)
    a = ap.parse_args()
    if a.http:
        mcp.run("streamable-http", port=a.porta)
    else:
        mcp.run("stdio")


if __name__ == "__main__":
    main()

"""LLM real SEM API: monta um prompt único para colar num chat de LLM e importa a resposta.

    python -m src.llm_lote exportar                 # gera saidas/llm_lote_prompt.md
    (cole o conteúdo num chat NOVO de LLM, sem contexto deste projeto; salve a resposta inteira em dados/resposta_chat.txt)
    python -m src.llm_lote importar --modelo "nome do modelo" --data 2026-12-10
    python -m src.triagem sugerir --provedor gravado
    python -m src.medicao --provedor gravado

O provedor 'gravado' (src/llm.py) reaproduz as respostas salvas, validadas pelo mesmo contrato do provedor real.
A coluna de gabarito NÃO vai para o prompt.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from .llm import FalhaLLM, arquivo_respostas, validar_resposta, versao_prompt
from .triagem import RAIZ, SAIDAS, carregar_casos

RESPOSTAS = arquivo_respostas()


def exportar(entrada: Path, saida: Path) -> Path:
    base = (RAIZ / "prompts" / "triagem_llm.md").read_text(encoding="utf-8").split("---", 1)[1]
    instr = base.split('Descrição do caso:')[0].strip()
    casos = [{"caso_id": c["caso_id"], "descricao": c.get("descricao", "")} for c in carregar_casos(entrada)]
    texto = (instr + "\n\nVocê vai analisar VÁRIOS casos. Responda só com uma lista JSON, um objeto por caso, "
             "na mesma ordem, cada um com o campo \"caso_id\" mais os campos do formato acima.\n\nCasos:\n"
             + json.dumps(casos, ensure_ascii=False, indent=1))
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(texto, encoding="utf-8")
    return saida


def importar(bruto: str, modelo: str, data: str) -> dict:
    try:
        inteiro = json.loads(bruto)
    except json.JSONDecodeError:
        inteiro = None
    if isinstance(inteiro, dict) and "respostas" in inteiro:
        raise FalhaLLM("este arquivo já é um arquivo de respostas importado, não a resposta do chat")
    itens = inteiro if isinstance(inteiro, list) else None
    if itens is None:   # resposta com texto em volta: pega a primeira lista JSON que decodifica de verdade
        dec = json.JSONDecoder()
        for i, ch in enumerate(bruto):
            if ch != "[":
                continue
            try:
                cand, _ = dec.raw_decode(bruto[i:])
            except json.JSONDecodeError:
                continue
            if isinstance(cand, list) and cand and isinstance(cand[0], dict):
                itens = cand
                break
    if not itens:
        raise FalhaLLM("não encontrei uma lista JSON de análises na resposta")
    out, erros = {}, []
    for it in itens:
        cid = it.pop("caso_id", None)
        try:
            out[cid] = validar_resposta(it)
        except FalhaLLM as e:
            erros.append(f"{cid}: {e}")
    return {"modelo": modelo, "data": data, "coleta": "manual, via chat (sem API)", "versao_prompt": versao_prompt(),
            "respostas": out, "invalidas": erros}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("exportar")
    e.add_argument("--entrada", default=str(RAIZ / "dados" / "casos_amostra.csv"))
    i = sub.add_parser("importar")
    i.add_argument("--arquivo", default=str(RAIZ / "dados" / "resposta_chat.txt"),
                   help="resposta colada do chat (texto com a lista JSON)")
    i.add_argument("--forcar", action="store_true", help="sobrescrever respostas já gravadas para esta versão do prompt")
    i.add_argument("--modelo", required=True)
    i.add_argument("--data", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "exportar":
        p = exportar(Path(a.entrada), SAIDAS / "llm_lote_prompt.md")
        print(f"prompt gerado em {p}: cole num chat novo e salve a resposta em dados/resposta_chat.txt")
    else:
        r = importar(Path(a.arquivo).read_text(encoding="utf-8"), a.modelo, a.data)
        if RESPOSTAS.exists() and not a.forcar:
            raise SystemExit(f"{RESPOSTAS.name} já existe (respostas desta versão do prompt). Nada foi gravado. "
                             "Use --forcar para substituir.")
        if not r["respostas"]:
            raise SystemExit("nenhuma resposta válida na entrada. Nada foi gravado.")
        RESPOSTAS.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{len(r['respostas'])} respostas válidas | inválidas: {r['invalidas'] or 'nenhuma'}")


if __name__ == "__main__":
    main()

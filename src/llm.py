"""Provedores da etapa de IA da triagem.

- ProvedorSimulado (padrão): SIMULA a resposta de um LLM com palavras-chave. Roda sem rede e sem custo.
  Tem uma limitação proposital, igual à de um modelo mal instruído: não entende negação
  ("não há acordo" vira relação comercial). Isso permite demonstrar que a trava de conflito
  e a revisão humana seguram o erro.
- ProvedorAnthropic: chama um LLM real (Claude) com prompts/triagem_llm.md.
  Só é usado com --provedor anthropic e ANTHROPIC_API_KEY no ambiente. Custo estimado: centavos por execução da amostra.
- ProvedorGravado: respostas de um LLM real coletadas via chat, sem API (src/llm_lote.py).
- ProvedorIndisponivel / ProvedorQuebrado: usados nos testes de falha.

Todo provedor devolve um dict validado por `validar_resposta`. Se a resposta for inválida,
a triagem cai para "somente regras" e exige revisão humana.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SINAIS = ("contestacao", "relacao_comercial", "ameaca_juridica", "risco_consumidor")


class FalhaLLM(Exception):
    """Indisponibilidade ou resposta inválida do componente de IA."""


def validar_resposta(r: dict) -> dict:
    if not isinstance(r, dict):
        raise FalhaLLM("resposta não é objeto JSON")
    s = r.get("sinais")
    if not isinstance(s, dict) or any(not isinstance(s.get(k), bool) for k in SINAIS):
        raise FalhaLLM("campo 'sinais' ausente ou incompleto")
    if r.get("destino_sugerido") not in ("N1", "N2"):
        raise FalhaLLM("destino_sugerido inválido")
    c = r.get("confianca")
    if not isinstance(c, (int, float)) or not 0 <= c <= 1:
        raise FalhaLLM("confianca fora de 0..1")
    r.setdefault("resumo", "")
    r.setdefault("justificativa", "")
    return r


class ProvedorSimulado:
    nome = "simulado"
    PALAVRAS = {
        "contestacao": ["contest", "discord", "recurso", "pediu revisão", "reverter", "nega a infração", "alega que"],
        "relacao_comercial": ["parceir", "acordo", "contrato", "afiliad", "revendedor autorizado", "distribuidor"],
        "ameaca_juridica": ["advogad", "processo", "judicial", "extrajudicial", "jurídic", "liminar"],
        "risco_consumidor": ["golpe", "pix", "boleto falso", "dados de cartão", "senha", "phishing", "fraude"],
    }

    def analisar(self, descricao: str, caso_id: str | None = None) -> dict:
        t = (descricao or "").lower()
        sinais = {k: any(p in t for p in ps) for k, ps in self.PALAVRAS.items()}
        destino = "N2" if any(sinais.values()) else "N1"
        conf = 0.9
        if len(t) < 40:
            conf = 0.6  # texto curto demais para concluir
        ativos = [k for k, v in sinais.items() if v]
        just = "sinais: " + ", ".join(ativos) if ativos else "sem sinais de exceção no texto"
        return validar_resposta({"sinais": sinais, "resumo": descricao[:140], "destino_sugerido": destino,
                                 "confianca": conf, "justificativa": just})


class ProvedorAnthropic:
    nome = "anthropic"

    def __init__(self, modelo: str | None = None):
        self.modelo = modelo or os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5")
        self.prompt = (RAIZ / "prompts" / "triagem_llm.md").read_text(encoding="utf-8").split("---", 1)[1]
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise FalhaLLM("ANTHROPIC_API_KEY não definida")
        try:
            import anthropic  # dependência opcional
        except ImportError as e:
            raise FalhaLLM("pacote 'anthropic' não instalado (pip install anthropic)") from e
        self.cliente = anthropic.Anthropic()

    def analisar(self, descricao: str, caso_id: str | None = None) -> dict:
        try:
            msg = self.cliente.messages.create(
                model=self.modelo, max_tokens=400, temperature=0,
                messages=[{"role": "user", "content": self.prompt.replace("{descricao}", descricao or "")}])
            texto = msg.content[0].text
            m = re.search(r"\{.*\}", texto, re.S)
            return validar_resposta(json.loads(m.group(0) if m else texto))
        except FalhaLLM:
            raise
        except Exception as e:  # rede, timeout, JSON inválido
            raise FalhaLLM(f"{type(e).__name__}: {e}") from e


class ProvedorIndisponivel:
    nome = "indisponivel"

    def analisar(self, descricao: str, caso_id: str | None = None) -> dict:
        raise FalhaLLM("timeout simulado do serviço de IA")


class ProvedorQuebrado:
    """Devolve JSON fora do contrato, como um modelo que ignorou o formato."""
    nome = "quebrado"

    def analisar(self, descricao: str, caso_id: str | None = None) -> dict:
        return validar_resposta({"destino": "N2", "confianca": "alta"})


def versao_prompt() -> str:
    """Lê 'versão N' do cabeçalho de prompts/triagem_llm.md."""
    m = re.search(r"vers[aã]o\s+(\d+)", (RAIZ / "prompts" / "triagem_llm.md").read_text(encoding="utf-8").splitlines()[0])
    return f"v{m.group(1)}" if m else "v?"


def arquivo_respostas(versao: str | None = None) -> Path:
    return RAIZ / "dados" / f"respostas_llm_prompt_{versao or versao_prompt()}.json"


def arquivos_respostas() -> list[Path]:
    return sorted((RAIZ / "dados").glob("respostas_llm_prompt_v*.json"))


class ProvedorGravado:
    """Respostas de um LLM real coletadas via chat (src/llm_lote.py), reproduzidas sem rede.
    Casos sem resposta gravada contam como IA indisponível (vão para regras + revisão)."""
    nome = "gravado"

    def __init__(self, arquivo: Path | None = None):
        import csv
        arq = arquivo or (arquivos_respostas() or [arquivo_respostas()])[-1]
        if not arq.exists():
            raise FalhaLLM(f"{arq.name} não existe: rode o agente via MCP ou 'python -m src.llm_lote'")
        d = json.loads(arq.read_text(encoding="utf-8"))
        self.nome = f"gravado ({d.get('modelo', '?')}, prompt {d.get('versao_prompt', '?')}, {d.get('data', '?')})"
        desc_para_id = {}
        for nome in ("casos_amostra.csv", "casos_validacao.csv"):
            p = RAIZ / "dados" / nome
            if p.exists():
                with open(p, encoding="utf-8", newline="") as f:
                    desc_para_id.update({l["descricao"].strip(): l["caso_id"] for l in csv.DictReader(f)})
        self.por_desc = {desc: d["respostas"][cid] for desc, cid in desc_para_id.items() if cid in d["respostas"]}
        self.por_id = dict(d["respostas"])

    def analisar(self, descricao: str, caso_id: str | None = None) -> dict:
        # Pelo caso_id quando a triagem informa (sem colisão entre descrições iguais); pelo texto só como reserva.
        r = self.por_id.get(caso_id) if caso_id else None
        if r is None:   # ex.: teste de volume, com ids novos e descrições da amostra
            r = self.por_desc.get((descricao or "").strip())
        if r is None:
            raise FalhaLLM("sem resposta gravada para este caso")
        return validar_resposta(dict(r))


def obter_provedor(nome: str):
    if nome.startswith("gravado:"):           # ex.: gravado:prompt_v2
        return ProvedorGravado(RAIZ / "dados" / f"respostas_llm_{nome.split(':', 1)[1]}.json")
    return {"simulado": ProvedorSimulado, "anthropic": ProvedorAnthropic, "gravado": ProvedorGravado,
            "indisponivel": ProvedorIndisponivel, "quebrado": ProvedorQuebrado}[nome]()

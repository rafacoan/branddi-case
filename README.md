# Triagem assistida por IA + simulador de capacidade (case Branddi)

## Problema

A direção quer operar com um time menor (proposta: de 12 + 9 para 7 + 7 analistas). As contas mostram que o
**N2 já é gargalo hoje** (capacidade de 390 casos/semana para 420 entradas) e que o ganho de tempo prometido ainda
não foi comprovado. Detalhes em [PROJETO.md](PROJETO.md).

## Solução

1. **Simulador de capacidade** (`src/simulador.py`): calcula capacidade, saldo, fila semana a semana, espera e
   pessoas necessárias por nível, para qualquer combinação de equipe, tempo por ação, crescimento e picos.
   Determinístico, sem IA.
2. **Triagem assistida por IA** (`src/triagem.py`): valida o caso, aplica regras obrigatórias, lê o texto livre
   com um LLM, trava conflitos para revisão humana e entrega `AUTO_N1`, `AUTO_N2`, `REVISAO` ou `DEVOLVER`,
   com playbook, pacote de passagem para o N2, log de decisões e exportação idempotente.

Por que este recorte: o gargalo é o N2, e a triagem decide o que chega lá. Na amostra, ela não deixou nenhum caso de N2
sair sozinho para o N1, barrou dado inválido antes da fila e deixou visível o esforço humano que sobra, que é o dado que
falta para decidir equipe. Redução de transferências indevidas ao N2 não foi demonstrada: na amostra não havia nenhuma.

## Aplicação web (recomendado para a demonstração)

```bash
python -m src.app            # abra http://127.0.0.1:8000
```

| Tela | Para quê |
|---|---|
| Triagem | Roda a triagem dos 34 casos com a fonte de IA escolhida e envia ao sistema (simulado, sem duplicar) |
| Fila de revisão | Um caso por vez: confirmar, corrigir (motivo obrigatório), devolver ou rejeitar. Atalhos C, 1, 2, D, R. Mede o tempo de cada decisão |
| Linha de base | Triagem dos mesmos casos **sem** sugestão, cronometrada (fazer antes da revisão) |
| Antes e depois | Qualidade, esforço humano, tempo medido e critérios definidos antes do teste |
| Capacidade N1/N2 | Mesmas contas do simulador; mude qualquer parâmetro e veja saldo, fila em 12 semanas e pessoas necessárias |
| Registro de decisões | Trilha de auditoria (sugestões, decisões humanas, exportações, kill switch) |

O interruptor "Automação ligada" é o kill switch.

## Integração com um agente de IA via MCP

`src/mcp_server.py` expõe a triagem como servidor MCP. Quem chama é o agente (ex.: Muse): ele lê os casos, analisa com o próprio
modelo e registra a análise. O servidor valida cada resposta com o mesmo contrato JSON e grava em `dados/respostas_llm_prompt_vN.json` (N = versão do prompt);
a aplicação usa essas respostas como fonte "LLM real" (provedor `gravado`). O agente nunca decide o destino final.

| Ferramenta | O que faz |
|---|---|
| `instrucoes_analise()` | Devolve o prompt e o contrato de saída |
| `casos_pendentes(limite)` | Casos ainda sem análise: só `caso_id` e descrição (sem gabarito) |
| `registrar_analise(caso_id, contestacao, relacao_comercial, ameaca_juridica, risco_consumidor, destino_sugerido, confianca, resumo, justificativa, modelo)` | Valida e grava; resposta fora do contrato é recusada |
| `progresso()` | Registradas, faltando e recusadas |

```bash
python -m src.mcp_server                      # stdio: o agente sobe o processo na mesma máquina
python -m src.mcp_server --http --porta 8765  # Streamable HTTP, para expor por túnel/HTTPS
```

Fluxo usado com um agente em nuvem: o agente clona o repositório, sobe o servidor por stdio na própria máquina, analisa os
casos, faz commit de `dados/respostas_llm_prompt_vN.json` e envia por push. Localmente: `git pull` e, na aplicação, escolher a fonte
"LLM real". Integração com o sistema próprio continua simulada.

## Estrutura

```
config/parametros.json     parâmetros do case (equipes, tempos, entradas, SLA, fila-alvo)
config/triagem.json        regras, limiares, playbooks e o kill switch (automacao_ativa)
prompts/triagem_llm.md     prompt da etapa de IA
src/simulador.py           contas de capacidade e fila
src/triagem.py             triagem, revisão humana, triagem manual cronometrada, exportação
src/llm.py                 provedores de IA: simulado (padrão), gravado (LLM via chat), anthropic (API), falhas para teste
src/app.py                 aplicação web (FastAPI) + web/index.html
src/mcp_server.py          servidor MCP para um agente de IA analisar os casos
src/llm_lote.py            exporta prompt em lote e importa a resposta de um chat de LLM (sem API)
src/medicao.py             comparação antes/depois com critérios fixados antes do teste
src/dados_ficticios.py     gera dados/casos_amostra.csv (34) e dados/casos_volume.csv (960)
dados/revisao_exemplo.csv  decisões humanas de exemplo (confirmar/corrigir)
tests/                     35 testes automatizados
saidas/                    evidências de execução (relatórios, sugestões, log, exportação, medição)
```

## Pré-requisitos, custos e dependências externas

- Python 3.10 ou superior. Dependências em `requirements.txt` (FastAPI e Uvicorn para a aplicação, `mcp` para o servidor MCP, `pytest` e `httpx` para os testes).
- **Custo zero** no modo padrão: sem rede, sem serviço pago, sem credencial. O agente via MCP usa a assinatura do próprio agente; não há chave no repositório.
- Opcional: LLM real via API da Anthropic (`pip install anthropic` e `ANTHROPIC_API_KEY`). Custo estimado:
  centavos de dólar para os 34 casos. **Integração com o sistema próprio é simulada** (arquivo JSON).

## Instalação

```bash
git clone <url-do-repositorio> && cd branddi-case
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

## Passos exatos para executar

```bash
# Tudo de uma vez (gera de novo as saídas em saidas/; não toca em evidencias/):
python -m src.demo

# 1. Contas de capacidade (cenários do case) e um dimensionamento a testar
python -m src.simulador
python -m src.simulador --equipe N1=10,N2=11
python -m src.simulador --equipe N1=10,N2=11 --pico 0.15     # estresse: +15% nas semanas 3, 7 e 11

# 2. Triagem da amostra -> revisão humana -> exportação para o sistema (simulado)
python -m src.triagem sugerir
python -m src.triagem revisar --decisoes dados/revisao_exemplo.csv    # ou: --interativo
python -m src.triagem exportar                                        # rode 2x: não duplica (1 registro por caso)

# 3. Comparação antes/depois e testes
python -m src.medicao
python -m pytest -q

# Variações
python -m src.triagem sugerir --sem-automacao                 # kill switch
python -m src.triagem sugerir --provedor indisponivel         # IA fora do ar
python -m src.triagem sugerir --entrada dados/casos_volume.csv --saida saidas/volume
python -m src.triagem manual --limite 15                      # linha de base cronometrada
python -m src.triagem sugerir --provedor anthropic            # LLM real (opcional)
python -m src.triagem sugerir --provedor gravado:prompt_v3    # respostas reais gravadas (Muse via MCP); v2 = rodada anterior
python -m src.medicao --provedor gravado:prompt_v3            # medição com o LLM real
python -m src.medicao --casos dados/casos_validacao.csv        # conjunto de validação (20 casos novos)
```

### LLM real sem API (via chat)

```bash
python -m src.llm_lote exportar          # gera saidas/llm_lote_prompt.md (sem o gabarito)
# cole o conteúdo num chat NOVO de LLM, sem contexto deste projeto,
# e salve a resposta inteira em dados/resposta_chat.txt
# (o importar grava em dados/respostas_llm_prompt_vN.json e não sobrescreve um arquivo existente sem --forcar)
python -m src.llm_lote importar --modelo "nome do modelo" --data AAAA-MM-DD
python -m src.triagem sugerir --provedor gravado
python -m src.triagem revisar --interativo        # salva saidas/revisao_decisoes.csv
python -m src.medicao --provedor gravado --decisoes saidas/revisao_decisoes.csv
```

Respostas fora do contrato JSON são recusadas na importação; casos sem resposta válida caem para regras + revisão humana.

Para mudar um parâmetro ao vivo, edite `config/parametros.json` (ex.: `min_por_acao_projetado` do N1) ou
`config/triagem.json` (ex.: `limiar_confianca_auto`) e rode o comando de novo.

## Entrada de exemplo

`dados/casos_amostra.csv`:

```
caso_id,data_entrada,cliente,plano,canal,tipo_infracao,infrator_tipo,url_infracao,evidencia_print,data_captura,reincidencias,reabertura,descricao,...
C025,2026-12-04,Alfa Calçados,padrao,busca_paga,uso_marca_anuncio,concorrente,https://ads.busca.test/a/1008,sim,2026-12-01,1,sim,"O anunciante contestou a remoção e alega que tem direito de uso do termo...",...
```

Campos obrigatórios: `caso_id, data_entrada, cliente, canal, tipo_infracao, url_infracao, evidencia_print, data_captura`.

Vocabulário: `uso_marca_anuncio` em `busca_paga` corresponde a *brand bidding*; `revenda_nao_autorizada` a *seller não
autorizado*; `phishing` e o sinal `risco_consumidor` a *golpes*; a "notificação/denúncia" dos playbooks é o pedido de
*takedown* à plataforma. O canal `app` é hipotético, incluído só para testar regras por canal.
Validações: URL com http(s) e domínio; print = `sim`; captura até 30 dias antes da entrada e não posterior a ela;
canal e tipo dentro das listas; reincidência numérica. A coluna `gabarito_destino` só é usada pela medição.

## Saída esperada

```
$ python -m src.triagem sugerir
34 casos em 0.001s | AUTO_N1: 15 | AUTO_N2: 8 | REVISAO: 7 | DEVOLVER: 4
```

`saidas/sugestoes.json` (trecho do C025):

```json
{"caso_id": "C025", "status": "REVISAO", "destino_sugerido": "N2",
 "motivos": ["R4: sinal no texto lido pela IA (...)"],
 "alertas": ["conflito: regras=N1, IA=N2 (contestacao)"],
 "pacote_passagem": {"motivo_codigos": ["R4"], "url": "https://ads.busca.test/a/1008", "...": "..."}}
```

Arquivos gerados: `sugestoes.json/.csv`, `fila_revisao.csv` (o que a pessoa precisa decidir),
`decisoes.jsonl` (log de tudo), `integracao_sistema.json` (registros com chave de idempotência),
`capacidade*.md`, `medicao/resultado.json`.

**Evidências congeladas** (`evidencias/`): a rodada com o LLM real e a medição de tempo feita por uma pessoa. Nenhum
comando as sobrescreve; `evidencias/README.md` diz como reproduzir cada resultado.

## Onde a pessoa decide

- `REVISAO`: confirma, corrige (destino + motivo obrigatório) ou rejeita (volta para triagem manual).
- `AUTO_*`: 10% entram em auditoria amostral.
- `DEVOLVER`: volta ao monitoramento/cliente para completar dados; não consome N1 nem N2.

## Limitações

- A IA padrão é **simulada** por palavras-chave (erra negações de propósito, para demonstrar a trava).
  Há uma rodada com LLM real (Muse Spark via MCP, prompt v2), documentada em TESTES.md 4b; ela reprovou no critério de esforço
  e originou o prompt v3; o reteste do v3, inclusive em 20 casos novos, está em TESTES.md 4c.
- Dados, gabarito e decisões humanas de exemplo são fictícios e escritos pelo autor: há viés; a validação real é o piloto.
- Tempo humano medido por uma pessoa, numa tela simplificada (TESTES.md, seção Tempo); a primeira medição foi invalidada.
  Nenhum número da amostra é extrapolado para a operação.
- Integração com o sistema próprio simulada por arquivo; sem autenticação, filas reais ou concorrência.
- A espera em fila é estimada por FIFO (fila ÷ capacidade); no piloto, medir a idade real dos casos.

Documentos: [GUIA_TRIAGEM.md](GUIA_TRIAGEM.md) · [PROJETO.md](PROJETO.md) · [TESTES.md](TESTES.md) · [USO_DE_IA.md](USO_DE_IA.md)

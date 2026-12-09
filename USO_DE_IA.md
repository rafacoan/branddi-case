# USO DE IA

## Ferramentas

| Uso | Ferramenta / modelo | Data |
|---|---|---|
| Análise do case, cálculos, código, dados fictícios, testes e documentação | Claude (Anthropic), modelo Claude Opus 5.5, no app Claude, com execução de código em ambiente isolado | 08/12/2026 |
| Etapa de IA dentro do protótipo (opcional) | API da Anthropic, modelo configurável em `ANTHROPIC_MODEL` (padrão `claude-haiku-5-5`), prompt em `prompts/triagem_llm.md` | – |
| Etapa de IA via agente (opcional) | Muse, conectado ao servidor MCP do projeto (`src/mcp_server.py`); modelo registrado em `dados/respostas_llm.json` | – |
| Etapa de IA na demonstração padrão | **Provedor simulado** (`src/llm.py`), sem LLM, para rodar sem custo e sem rede | – |

O LLM ajudou a construir; ele não está presente em toda execução. Os cálculos de capacidade são determinísticos e
não passam por LLM.

## Etapas e prompts principais (resumidos)

| Etapa | Pedido ao LLM (resumo) | O que voltou |
|---|---|---|
| 1. Leitura | Ler o PDF do case e preparar a entrega e a entrevista | Extração do texto e primeira conta de capacidade de N1/N2 |
| 2. Decisões de escopo | Opções de protótipo e de linguagem | Escolhi **triagem com IA + simulador** e **Python** |
| 3. Simulador | Calcular capacidade, saldo, fila e pessoas necessárias a partir de um JSON de parâmetros | `src/simulador.py` + relatórios |
| 4. Triagem | Validação, regras, sinais do LLM, trava de conflito, revisão humana, log e exportação idempotente | `src/triagem.py`, `src/llm.py` |
| 5. Dados | 34 casos fictícios cobrindo padrão, exceções, inválidos e casos difíceis, com gabarito | `src/dados_ficticios.py` |
| 6. Testes | Os 5 cenários mínimos do case + kill switch + contas de capacidade | `tests/` (32 testes) |
| 7. Documentação | README, PROJETO, TESTES e este arquivo | Arquivos `.md` |

Trecho do prompt usado na etapa de IA do protótipo (completo em `prompts/triagem_llm.md`):

> Você NÃO decide o destino final: as regras determinísticas e a revisão humana decidem.
> [...] Atenção a negações: "não há acordo" é false.

## Versão inicial × revisada: o que foi aceito, corrigido ou rejeitado

| # | Versão inicial | Decisão | Versão revisada | Como verifiquei |
|---|---|---|---|---|
| 1 | Regras v0: destino só pelo tipo de infração | **Corrigido** | v1: valida dados, aplica 3 regras obrigatórias e usa sinais do texto com trava de conflito | `python -m src.medicao`: acurácia 64,7% → 94,1% antes da revisão; 8 → 0 casos de N2 indo ao N1 |
| 2 | Janela de fila: zerar a fila inteira em 4 semanas | **Rejeitado** | Reduzir só o excesso acima de uma fila-alvo derivada do SLA | Conta manual: 180 − 84 = 96 no N2; `test_excesso_de_fila` |
| 3 | Ganho da triagem aplicado a todas as ações do caso | **Corrigido** (contagem dupla) | Ganho só na ação 1; com M1 sozinha, N1 fica em ~7,1 min/ação, não 5 | Conta na seção 2 do PROJETO.md |
| 4 | Divergência "IA diz N1, regra diz N2" ia para revisão | **Corrigido** | Aviso não bloqueante; regra obrigatória vence | Revisões na amostra: 7; `test_4c` |
| 5 | Casos devolvidos sem destino final na exportação | **Corrigido** | Destino gravado na triagem | Exportação antes/depois da revisão: 27 + 7 = 34, sem duplicar |
| 5b | Chave de idempotência com caso + versão da regra (reprocessar com regra nova duplicaria) | **Corrigido** (achado no teste de estresse) | Chave só pelo caso; versão como atributo, com histórico | `test_7_*` |
| 5c | Remanejamento com produtividade plena na 1ª semana | **Corrigido** | Rampa de 50% por 4 semanas: excesso zera em ~5 semanas | `test_rampa_dos_remanejados_para_o_n2` |
| 6 | Falso positivo da IA simulada em C012 ("link de afiliado" de outra loja) | **Aceito como está** | Mantido de propósito: mostra a trava e a correção humana funcionando | `saidas/decisoes.jsonl`: C012 corrigido para N1 com motivo |
| 6b | Prompt v2 rodado num LLM real (Muse Spark via MCP): 50% dos casos foram para revisão | **Corrigido** | Prompt v3: fronteira explícita de `risco_consumidor` e âncoras de confiança | TESTES.md 4b: diagnóstico por motivo de revisão |
| 6c | Baixar o limiar de confiança para 0,75 para reduzir revisões | **Rejeitado** | Limiar mantido em 0,85; calibração no piloto com ≥ 100 casos | Seria ajustar o limiar aos mesmos 34 casos (sobreajuste) |
| 6d | Validar a melhoria só na amostra | **Corrigido** | Conjunto de validação com 20 casos novos | `dados/casos_validacao.csv` |
| 6e | Prompt v3 | **Aceito** | Revisão na amostra 50% → 26%; acerto 100% nos 20 casos novos; 0 erro automático | TESTES.md 4c |
| 6f | Mudar o critério de esforço depois de ver a validação a 50% | **Rejeitado** | Critério mantido; proposta de separar revisão evitável e necessária só para o piloto | TESTES.md 4c, item 5 |
| 7 | Proposta preliminar de 7 + 7 | **Rejeitado** como recomendação | 10/11 agora; N1 até 7 só após piloto; N2 sem redução | `saidas/capacidade_proposta_7x7.md` |

## Revisão do autor

*(em elaboração)*

## O que não foi incluído

Conversas completas com o LLM não estão no repositório. Nenhuma credencial está no código; a chave da API, se
usada, vem só da variável de ambiente `ANTHROPIC_API_KEY`.

# USO DE IA

## Ferramentas

| Uso | Ferramenta / modelo | Data |
|---|---|---|
| Análise do case, cálculos, código, dados fictícios, testes e documentação | Claude (Anthropic), modelo Claude Opus 5.5, no app Claude, com execução de código em ambiente isolado | 08/12/2026 |
| Etapa de IA dentro do protótipo (opcional) | API da Anthropic, modelo configurável em `ANTHROPIC_MODEL` (padrão `claude-haiku-5-5`), prompt em `prompts/triagem_llm.md` | – |
| Etapa de IA via agente (opcional) | Muse, conectado ao servidor MCP do projeto (`src/mcp_server.py`); modelo registrado em `dados/respostas_llm_prompt_v2.json` e `_v3.json` | 09/12/2026 |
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
| 6. Testes | Os 5 cenários mínimos do case + kill switch + contas de capacidade | `tests/` (34 testes) |
| 7. Documentação | README, PROJETO, TESTES e este arquivo | Arquivos `.md` |

Trechos literais de pedidos de construção (meus) e das respostas do assistente:

| Momento | Meu pedido (literal) | Trecho da resposta do assistente |
|---|---|---|
| Início | "Vamos seguir a mesma lógica do iFood e nos preparar pra esse case" | "O N2 já é gargalo hoje: a fila de 180 cresce cerca de 30 casos por semana." |
| Teste de estresse | "antes de subir, quero estressar todas alternativas" | "Achei um bug. Se a versão da regra mudar, o mesmo caso é exportado de novo e fica duplicado no sistema." |
| LLM real | "Não conseguimos fazer algo mais 'profissional' como uma aplicação, com frontend e no backend chamando o muse por mcp?" | "Pelo MCP, quem chama é o agente. O Muse se conectaria a um servidor MCP da aplicação e chamaria as ferramentas dela." |
| Resultado do v2 | "retorno do muse" | "Com o LLM real, a solução reprovou num dos critérios. [...] 5 casos eram produto falsificado à venda que o modelo leu como risco ao consumidor." |
| Revisão externa | "Tivemos esse retorno após rodada feita e testada pelo Fred" | "Ele está certo: a sua linha de base acertou 1 de 15 casos. A comparação de tempo do jeito que está não se sustenta." |

Trecho do prompt usado na etapa de IA do protótipo (completo em `prompts/triagem_llm.md`):

> Você NÃO decide o destino final: as regras determinísticas e a revisão humana decidem.
> [...] Atenção a negações: "não há acordo" é false.

## Trechos das respostas do LLM real (Muse Spark via MCP)

Mesma descrição, prompt v2 × prompt v3 (completas em `dados/respostas_llm_prompt_v2.json` e `_v3.json`):

| Caso | Prompt | Sinais | Destino | Justificativa do LLM (trecho) |
|---|---|---|---|---|
| C002 (tênis falsificado a 30% do preço) | v2 | risco ao consumidor | N2 (0,8) | "Risco ao consumidor: 'por 30% do preço oficial, com fotos copiadas do site da marca' indica possível falsificação." |
| C002 | v3 | nenhum | N1 (0,9) | "Preço baixo e fotos copiadas são tratativa padrão de propriedade intelectual e não indicam indução a pagamento ou entrega de dados." |
| C032 ("Não há acordo nem parceria") | v2 e v3 | nenhum | N1 (0,9 e 0,95) | "Relação comercial ausente: 'Não há acordo nem parceria entre as empresas' confirma que não há acordo ativo." |

O primeiro par mostra o efeito da definição corrigida. O segundo mostra a negação que a IA simulada (palavras-chave) errava
e o LLM real acertou nas duas versões.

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
| 6g | Medição de tempo de 09/12 (linha de base só com casos padrão; tela de revisão mostrando o resumo do LLM) | **Invalidada** após revisão externa | Linha de base estratificada e pontuada, tela com a descrição original, checagem de validade da medição | TESTES.md, seção Tempo; `test_10` |
| 6h | Correção humana mantinha playbook e pacote de passagem antigos | **Corrigido** (revisão externa) | Encaminhamento recalculado após a decisão; só casos em revisão aceitam decisão | `test_10` |
| 7 | Proposta preliminar de 7 + 7 | **Rejeitado** como recomendação | 10/11 agora; N1 até 7 só após piloto; N2 sem redução | `saidas/capacidade_proposta_7x7.md` |

## Revisão do autor

Usei o Claude como parceiro de construção e o Muse Spark como LLM da triagem. As decisões abaixo foram minhas.

**O que eu decidi**
- Recorte do protótipo: triagem com IA + simulador de capacidade, porque o gargalo é o N2 e a triagem protege o N2 de
  entradas indevidas e gera os dados que faltam para decidir equipe.
- Python, para conseguir explicar e alterar parâmetros ao vivo; aplicação web para a revisão humana ficar visível.
- Não aceitar o 7 + 7: a conta mostra o N2 negativo em todos os cenários com 7 pessoas.

**O que eu questionei e mudou**
- Pedi um teste de estresse antes de publicar. Ele encontrou: chave de idempotência que duplicaria casos ao mudar a
  versão da regra; remanejamento sem curva de aprendizado (o excesso de fila some em ~5 semanas, não 2); e que 0 erro
  em 23 casos não prova 97% de qualidade (regra de três).
- Troquei a IA simulada por um LLM real (Muse Spark via MCP). O prompt v2 reprovou no critério de esforço (50% em
  revisão). Corrigimos a definição de risco ao consumidor e a escala de confiança (prompt v3) e criamos 20 casos novos
  para checar se a correção generalizava: revisão na amostra caiu para 26% e o acerto nos casos novos foi de 100%.
- Rejeitei baixar o limiar de confiança e rejeitei mudar o critério de esforço depois de ver o resultado da validação
  (50%), para não ajustar o teste aos dados.

**O que foi conferido**
- Capacidade do N2 hoje, conferível à mão: 40 h × 60 × 65% = 1.560 min; 9 × 1.560 ÷ (3 × 12) = 390 casos/semana,
  contra 420 entradas (saldo −30).
- 34 testes automatizados aprovados (`python -m pytest -q`).
- Linha de base e revisão feitas por mim na aplicação, seguindo `GUIA_TRIAGEM.md`, como um analista recém-treinado:
  a primeira medição (15 casos sem sugestão a 12,3 s e 9 revisões a 7,3 s) foi invalidada por uma revisão externa:
  a linha de base só tinha casos padrão e acertou 1 de 15, e a tela de revisão mostrava o resumo do LLM em vez da
  descrição original. Corrigimos o código e refizemos a medição em 11/12: sem sugestão acertei 9 de 15 nos casos em que a sugestão
  acertou 15 de 15; com 60% de acerto na linha de base, a comparação de tempo continua inválida pela regra que eu
  mesmo fixei (TESTES.md, seção Tempo). Uma pessoa e amostra
  pequena: serve para comparar, não para projetar.
- Pedi uma revisão independente do repositório a um amigo arquiteto (Fred), que encontrou esses e outros defeitos;
  as correções estão no histórico de 11/12.

**O que ainda não está validado**
- Tempo por ação na operação real, gabarito feito por outra pessoa e proporção real de casos com sinal só no texto.
  Tudo isso fica para o shadow do piloto.

## O que não foi incluído

Conversas completas com o LLM não estão no repositório. Nenhuma credencial está no código; a chave da API, se
usada, vem só da variável de ambiente `ANTHROPIC_API_KEY`.

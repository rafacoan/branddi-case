# Evidências congeladas

Esta pasta guarda execuções que **não são regeneradas** por nenhum comando do projeto (`python -m src.demo` e a
aplicação só escrevem em `saidas/`). Assim, reproduzir a demonstração não apaga o que foi medido.

| Pasta | O que é | Como reproduzir |
|---|---|---|
| `2026-12-09_llm_real_muse/` | Triagem e medição com o LLM real (Muse Spark via MCP), prompts v2 e v3, na amostra (34) e na validação (20). Base de TESTES.md 4b e 4c | `python -m src.medicao --provedor gravado:prompt_v3` (e `gravado:prompt_v2`; para a validação, `--casos dados/casos_validacao.csv`) |
| `2026-12-09_medicao_humana_prompt_v3/` | **Inválida para comparar tempo** (ver `INVALIDADA.md`). Medição feita por uma pessoa na aplicação: 15 triagens sem sugestão (`linha_base_manual.json`), 9 revisões da sugestão do prompt v3 (`revisao_decisoes.csv`, com o tempo de cada decisão), o log (`decisoes.jsonl`) e o resultado (`resultado.json`) | `python -m src.medicao --provedor gravado:prompt_v3 --decisoes evidencias/2026-12-09_medicao_humana_prompt_v3/revisao_decisoes.csv --tempos evidencias/2026-12-09_medicao_humana_prompt_v3` |

| `2026-12-11_medicao_humana_prompt_v3/` | Segunda medição, com o código corrigido: 15 casos estratificados sem sugestão (9 de 15 de acerto, 13,7 s) e 9 revisões (9 de 9, 9,0 s). Comparação de tempo inválida pela regra de validade (linha de base < 70%); comparação de qualidade nos mesmos casos: 9 de 15 sem sugestão × 15 de 15 da sugestão | `python -m src.medicao --provedor gravado:prompt_v3 --decisoes evidencias/2026-12-11_medicao_humana_prompt_v3/revisao_decisoes.csv --tempos evidencias/2026-12-11_medicao_humana_prompt_v3` |

As respostas do LLM em si estão em `dados/respostas_llm_prompt_v2.json` e `dados/respostas_llm_prompt_v3.json`.

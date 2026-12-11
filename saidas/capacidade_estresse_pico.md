# Relatório de capacidade (gerado por src/simulador.py)
Minutos de execução por analista/semana: 40 h x 60 x 65% = **1560 min**
Capacidade (casos/semana) = pessoas x min disponíveis / (ações por caso x min por ação). Saldo = capacidade - entradas. Saldo negativo aumenta a fila.

**Teste de estresse:** semanas (3, 7, 11) com +15% de entradas.

## N1: cenários do case

| cenario | pessoas | min_por_acao | acoes_por_caso | entradas | capacidade | saldo | utilizacao | fila_semana_final | semanas_para_zerar_fila | espera_final_dias_uteis | espera_max_dias_uteis | utilizacao_semana_pico | cabe_no_sla | folga_variabilidade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| equipe atual (12) · tempo atual (9 min) · demanda atual | 12 | 9 | 1.8 | 800 | 1155.6 | 355.6 | 0.692 | 0.0 | 0.4 | 0.0 | 0.0 | 0.796 | True | True |
| equipe atual (12) · tempo atual (9 min) · demanda +20% | 12 | 9 | 1.8 | 960.0 | 1155.6 | 195.6 | 0.831 | 0.0 | 0.7 | 0.0 | 0.0 | 0.955 | True | False |
| equipe atual (12) · tempo projetado (5 min) · demanda atual | 12 | 5 | 1.8 | 800 | 2080.0 | 1280.0 | 0.385 | 0.0 | 0.1 | 0.0 | 0.0 | 0.442 | True | True |
| equipe atual (12) · tempo projetado (5 min) · demanda +20% | 12 | 5 | 1.8 | 960.0 | 2080.0 | 1120.0 | 0.462 | 0.0 | 0.1 | 0.0 | 0.0 | 0.531 | True | True |
| equipe proposta (7) · tempo atual (9 min) · demanda atual | 7 | 9 | 1.8 | 800 | 674.1 | -125.9 | 1.187 | 2011.1 |  | 14.92 | 14.92 | 1.365 | False | False |
| equipe proposta (7) · tempo atual (9 min) · demanda +20% | 7 | 9 | 1.8 | 960.0 | 674.1 | -285.9 | 1.424 | 4003.1 |  | 29.69 | 29.69 | 1.638 | False | False |
| equipe proposta (7) · tempo projetado (5 min) · demanda atual | 7 | 5 | 1.8 | 800 | 1213.3 | 413.3 | 0.659 | 0.0 | 0.3 | 0.0 | 0.0 | 0.758 | True | True |
| equipe proposta (7) · tempo projetado (5 min) · demanda +20% | 7 | 5 | 1.8 | 960.0 | 1213.3 | 253.3 | 0.791 | 0.0 | 0.6 | 0.0 | 0.0 | 0.91 | True | False |

## N2: cenários do case

| cenario | pessoas | min_por_acao | acoes_por_caso | entradas | capacidade | saldo | utilizacao | fila_semana_final | semanas_para_zerar_fila | espera_final_dias_uteis | espera_max_dias_uteis | utilizacao_semana_pico | cabe_no_sla | folga_variabilidade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| equipe atual (9) · tempo atual (12 min) · demanda atual | 9 | 12 | 3.0 | 420 | 390.0 | -30.0 | 1.077 | 729.0 |  | 9.35 | 9.35 | 1.238 | False | False |
| equipe atual (9) · tempo atual (12 min) · demanda +20% | 9 | 12 | 3.0 | 504.0 | 390.0 | -114.0 | 1.292 | 1774.8 |  | 22.75 | 22.75 | 1.486 | False | False |
| equipe atual (9) · tempo projetado (9 min) · demanda atual | 9 | 9 | 3.0 | 420 | 520.0 | 100.0 | 0.808 | 0.0 | 1.8 | 0.0 | 0.77 | 0.929 | True | False |
| equipe atual (9) · tempo projetado (9 min) · demanda +20% | 9 | 9 | 3.0 | 504.0 | 520.0 | 16.0 | 0.969 | 214.8 | 11.2 | 2.07 | 2.22 | 1.115 | True | False |
| equipe proposta (7) · tempo atual (12 min) · demanda atual | 7 | 12 | 3.0 | 420 | 303.3 | -116.7 | 1.385 | 1769.0 |  | 29.16 | 29.16 | 1.592 | False | False |
| equipe proposta (7) · tempo atual (12 min) · demanda +20% | 7 | 12 | 3.0 | 504.0 | 303.3 | -200.7 | 1.662 | 2814.8 |  | 46.4 | 46.4 | 1.911 | False | False |
| equipe proposta (7) · tempo projetado (9 min) · demanda atual | 7 | 9 | 3.0 | 420 | 404.4 | -15.6 | 1.038 | 555.7 |  | 6.87 | 6.87 | 1.194 | False | False |
| equipe proposta (7) · tempo projetado (9 min) · demanda +20% | 7 | 9 | 3.0 | 504.0 | 404.4 | -99.6 | 1.246 | 1601.5 |  | 19.8 | 19.8 | 1.433 | False | False |

## Dimensionamento necessário (+20% e excesso de fila eliminado em 4 semanas)

- N1: fila-alvo = 80 casos (0.5 dia útil de entradas); excesso a reduzir = 60 casos -> 15 casos/semana extras
- N2: fila-alvo = 84 casos (1 dia útil de entradas); excesso a reduzir = 96 casos -> 24 casos/semana extras

| nivel | tempo | utilizacao | acoes_por_caso | casos_semana | fte | pessoas |
|---|---|---|---|---|---|---|
| N1 | atual (9 min) | 1.0 | 1.8 | 975.0 | 10.12 | 11 |
| N1 | atual (9 min) | 0.85 | 1.8 | 975.0 | 11.91 | 12 |
| N1 | projetado (5 min) | 1.0 | 1.8 | 975.0 | 5.62 | 6 |
| N1 | projetado (5 min) | 0.85 | 1.8 | 975.0 | 6.62 | 7 |
| N2 | atual (12 min) | 1.0 | 3.0 | 528.0 | 12.18 | 13 |
| N2 | atual (12 min) | 0.85 | 3.0 | 528.0 | 14.33 | 15 |
| N2 | projetado (9 min) | 1.0 | 3.0 | 528.0 | 9.14 | 10 |
| N2 | projetado (9 min) | 0.85 | 3.0 | 528.0 | 10.75 | 11 |

## Dimensionamento testado

### N1: 10 pessoas · tempo atual · demanda atual

capacidade 963.0 | saldo 163.0 | utilização 83% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (2 d.u.): sim (pior semana: 0.0 d.u.; utilização na semana de maior entrada: 96%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 800 | 940 | 0 | 0.0 |
| 2 | 0 | 800 | 800 | 0 | 0.0 |
| 3 | 0 | 920.0 | 920.0 | 0.0 | 0.0 |
| 4 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 5 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 6 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 7 | 0.0 | 920.0 | 920.0 | 0.0 | 0.0 |
| 8 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 9 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 10 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 11 | 0.0 | 920.0 | 920.0 | 0.0 | 0.0 |
| 12 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |

### N1: 10 pessoas · tempo atual · demanda +20%

capacidade 963.0 | saldo 3.0 | utilização 100% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (2 d.u.): NÃO (pior semana: 2.8 d.u.; utilização na semana de maior entrada: 115%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 960.0 | 963.0 | 137.0 | 0.71 |
| 2 | 137.0 | 960.0 | 963.0 | 134.1 | 0.7 |
| 3 | 134.1 | 1104.0 | 963.0 | 275.1 | 1.43 |
| 4 | 275.1 | 960.0 | 963.0 | 272.1 | 1.41 |
| 5 | 272.1 | 960.0 | 963.0 | 269.2 | 1.4 |
| 6 | 269.2 | 960.0 | 963.0 | 266.2 | 1.38 |
| 7 | 266.2 | 1104.0 | 963.0 | 407.3 | 2.11 |
| 8 | 407.3 | 960.0 | 963.0 | 404.3 | 2.1 |
| 9 | 404.3 | 960.0 | 963.0 | 401.3 | 2.08 |
| 10 | 401.3 | 960.0 | 963.0 | 398.4 | 2.07 |
| 11 | 398.4 | 1104.0 | 963.0 | 539.4 | 2.8 |
| 12 | 539.4 | 960.0 | 963.0 | 536.4 | 2.79 |

### N1: 10 pessoas · tempo projetado · demanda atual

capacidade 1733.3 | saldo 933.3 | utilização 46% (alvo ≤ 85%: ok) | cabe no SLA (2 d.u.): sim (pior semana: 0.0 d.u.; utilização na semana de maior entrada: 53%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 800 | 940 | 0 | 0.0 |
| 2 | 0 | 800 | 800 | 0 | 0.0 |
| 3 | 0 | 920.0 | 920.0 | 0.0 | 0.0 |
| 4 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 5 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 6 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 7 | 0.0 | 920.0 | 920.0 | 0.0 | 0.0 |
| 8 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 9 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 10 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |
| 11 | 0.0 | 920.0 | 920.0 | 0.0 | 0.0 |
| 12 | 0.0 | 800 | 800.0 | 0.0 | 0.0 |

### N1: 10 pessoas · tempo projetado · demanda +20%

capacidade 1733.3 | saldo 773.3 | utilização 55% (alvo ≤ 85%: ok) | cabe no SLA (2 d.u.): sim (pior semana: 0.0 d.u.; utilização na semana de maior entrada: 64%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 960.0 | 1100.0 | 0.0 | 0.0 |
| 2 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 3 | 0.0 | 1104.0 | 1104.0 | 0.0 | 0.0 |
| 4 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 5 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 6 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 7 | 0.0 | 1104.0 | 1104.0 | 0.0 | 0.0 |
| 8 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 9 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 10 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 11 | 0.0 | 1104.0 | 1104.0 | 0.0 | 0.0 |
| 12 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |

### N2: 11 pessoas · tempo atual · demanda atual

capacidade 476.7 | saldo 56.7 | utilização 88% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): sim (pior semana: 1.29 d.u.; utilização na semana de maior entrada: 101%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 420 | 476.7 | 123.3 | 1.29 |
| 2 | 123.3 | 420 | 476.7 | 66.7 | 0.7 |
| 3 | 66.7 | 483.0 | 476.7 | 73.0 | 0.77 |
| 4 | 73.0 | 420 | 476.7 | 16.3 | 0.17 |
| 5 | 16.3 | 420 | 436.3 | 0.0 | 0.0 |
| 6 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 7 | 0.0 | 483.0 | 476.7 | 6.3 | 0.07 |
| 8 | 6.3 | 420 | 426.3 | 0.0 | 0.0 |
| 9 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 10 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 11 | 0.0 | 483.0 | 476.7 | 6.3 | 0.07 |
| 12 | 6.3 | 420 | 426.3 | 0.0 | 0.0 |

### N2: 11 pessoas · tempo atual · demanda +20%

capacidade 476.7 | saldo -27.3 | utilização 106% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): NÃO (pior semana: 7.71 d.u.; utilização na semana de maior entrada: 122%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 504.0 | 476.7 | 207.3 | 2.17 |
| 2 | 207.3 | 504.0 | 476.7 | 234.7 | 2.46 |
| 3 | 234.7 | 579.6 | 476.7 | 337.6 | 3.54 |
| 4 | 337.6 | 504.0 | 476.7 | 364.9 | 3.83 |
| 5 | 364.9 | 504.0 | 476.7 | 392.3 | 4.11 |
| 6 | 392.3 | 504.0 | 476.7 | 419.6 | 4.4 |
| 7 | 419.6 | 579.6 | 476.7 | 522.5 | 5.48 |
| 8 | 522.5 | 504.0 | 476.7 | 549.9 | 5.77 |
| 9 | 549.9 | 504.0 | 476.7 | 577.2 | 6.05 |
| 10 | 577.2 | 504.0 | 476.7 | 604.5 | 6.34 |
| 11 | 604.5 | 579.6 | 476.7 | 707.5 | 7.42 |
| 12 | 707.5 | 504.0 | 476.7 | 734.8 | 7.71 |

### N2: 11 pessoas · tempo projetado · demanda atual

capacidade 635.6 | saldo 215.6 | utilização 66% (alvo ≤ 85%: ok) | cabe no SLA (5 d.u.): sim (pior semana: 0.0 d.u.; utilização na semana de maior entrada: 76%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 420 | 600 | 0 | 0.0 |
| 2 | 0 | 420 | 420 | 0 | 0.0 |
| 3 | 0 | 483.0 | 483.0 | 0.0 | 0.0 |
| 4 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 5 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 6 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 7 | 0.0 | 483.0 | 483.0 | 0.0 | 0.0 |
| 8 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 9 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 10 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 11 | 0.0 | 483.0 | 483.0 | 0.0 | 0.0 |
| 12 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |

### N2: 11 pessoas · tempo projetado · demanda +20%

capacidade 635.6 | saldo 131.6 | utilização 79% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): sim (pior semana: 0.38 d.u.; utilização na semana de maior entrada: 91%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 504.0 | 635.6 | 48.4 | 0.38 |
| 2 | 48.4 | 504.0 | 552.4 | 0.0 | 0.0 |
| 3 | 0.0 | 579.6 | 579.6 | 0.0 | 0.0 |
| 4 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 5 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 6 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 7 | 0.0 | 579.6 | 579.6 | 0.0 | 0.0 |
| 8 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 9 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 10 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 11 | 0.0 | 579.6 | 579.6 | 0.0 | 0.0 |
| 12 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |

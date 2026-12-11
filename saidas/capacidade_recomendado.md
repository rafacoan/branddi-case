# Relatório de capacidade (gerado por src/simulador.py)
Minutos de execução por analista/semana: 40 h x 60 x 65% = **1560 min**
Capacidade (casos/semana) = pessoas x min disponíveis / (ações por caso x min por ação). Saldo = capacidade - entradas. Saldo negativo aumenta a fila.

## N1: cenários do case

| cenario | pessoas | min_por_acao | acoes_por_caso | entradas | capacidade | saldo | utilizacao | fila_semana_final | semanas_para_zerar_fila | espera_final_dias_uteis | espera_max_dias_uteis | utilizacao_semana_pico | cabe_no_sla | folga_variabilidade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| equipe atual (12) · tempo atual (9 min) · demanda atual | 12 | 9 | 1.8 | 800 | 1155.6 | 355.6 | 0.692 | 0 | 0.4 | 0.0 | 0.0 | 0.692 | True | True |
| equipe atual (12) · tempo atual (9 min) · demanda +20% | 12 | 9 | 1.8 | 960.0 | 1155.6 | 195.6 | 0.831 | 0.0 | 0.7 | 0.0 | 0.0 | 0.831 | True | True |
| equipe atual (12) · tempo projetado (5 min) · demanda atual | 12 | 5 | 1.8 | 800 | 2080.0 | 1280.0 | 0.385 | 0 | 0.1 | 0.0 | 0.0 | 0.385 | True | True |
| equipe atual (12) · tempo projetado (5 min) · demanda +20% | 12 | 5 | 1.8 | 960.0 | 2080.0 | 1120.0 | 0.462 | 0.0 | 0.1 | 0.0 | 0.0 | 0.462 | True | True |
| equipe proposta (7) · tempo atual (9 min) · demanda atual | 7 | 9 | 1.8 | 800 | 674.1 | -125.9 | 1.187 | 1651.1 |  | 12.25 | 12.25 | 1.187 | False | False |
| equipe proposta (7) · tempo atual (9 min) · demanda +20% | 7 | 9 | 1.8 | 960.0 | 674.1 | -285.9 | 1.424 | 3571.1 |  | 26.49 | 26.49 | 1.424 | False | False |
| equipe proposta (7) · tempo projetado (5 min) · demanda atual | 7 | 5 | 1.8 | 800 | 1213.3 | 413.3 | 0.659 | 0 | 0.3 | 0.0 | 0.0 | 0.659 | True | True |
| equipe proposta (7) · tempo projetado (5 min) · demanda +20% | 7 | 5 | 1.8 | 960.0 | 1213.3 | 253.3 | 0.791 | 0.0 | 0.6 | 0.0 | 0.0 | 0.791 | True | True |

## N2: cenários do case

| cenario | pessoas | min_por_acao | acoes_por_caso | entradas | capacidade | saldo | utilizacao | fila_semana_final | semanas_para_zerar_fila | espera_final_dias_uteis | espera_max_dias_uteis | utilizacao_semana_pico | cabe_no_sla | folga_variabilidade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| equipe atual (9) · tempo atual (12 min) · demanda atual | 9 | 12 | 3.0 | 420 | 390.0 | -30.0 | 1.077 | 540.0 |  | 6.92 | 6.92 | 1.077 | False | False |
| equipe atual (9) · tempo atual (12 min) · demanda +20% | 9 | 12 | 3.0 | 504.0 | 390.0 | -114.0 | 1.292 | 1548.0 |  | 19.85 | 19.85 | 1.292 | False | False |
| equipe atual (9) · tempo projetado (9 min) · demanda atual | 9 | 9 | 3.0 | 420 | 520.0 | 100.0 | 0.808 | 0.0 | 1.8 | 0.0 | 0.77 | 0.808 | True | True |
| equipe atual (9) · tempo projetado (9 min) · demanda +20% | 9 | 9 | 3.0 | 504.0 | 520.0 | 16.0 | 0.969 | 0.0 | 11.2 | 0.0 | 1.58 | 0.969 | True | False |
| equipe proposta (7) · tempo atual (12 min) · demanda atual | 7 | 12 | 3.0 | 420 | 303.3 | -116.7 | 1.385 | 1580.0 |  | 26.04 | 26.04 | 1.385 | False | False |
| equipe proposta (7) · tempo atual (12 min) · demanda +20% | 7 | 12 | 3.0 | 504.0 | 303.3 | -200.7 | 1.662 | 2588.0 |  | 42.66 | 42.66 | 1.662 | False | False |
| equipe proposta (7) · tempo projetado (9 min) · demanda atual | 7 | 9 | 3.0 | 420 | 404.4 | -15.6 | 1.038 | 366.7 |  | 4.53 | 4.53 | 1.038 | False | False |
| equipe proposta (7) · tempo projetado (9 min) · demanda +20% | 7 | 9 | 3.0 | 504.0 | 404.4 | -99.6 | 1.246 | 1374.7 |  | 16.99 | 16.99 | 1.246 | False | False |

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

capacidade 963.0 | saldo 163.0 | utilização 83% (alvo ≤ 85%: ok) | cabe no SLA (2 d.u.): sim (pior semana: 0.0 d.u.; utilização na semana de maior entrada: 83%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 800 | 940 | 0 | 0.0 |
| 2 | 0 | 800 | 800 | 0 | 0.0 |
| 3 | 0 | 800 | 800 | 0 | 0.0 |
| 4 | 0 | 800 | 800 | 0 | 0.0 |
| 5 | 0 | 800 | 800 | 0 | 0.0 |
| 6 | 0 | 800 | 800 | 0 | 0.0 |
| 7 | 0 | 800 | 800 | 0 | 0.0 |
| 8 | 0 | 800 | 800 | 0 | 0.0 |
| 9 | 0 | 800 | 800 | 0 | 0.0 |
| 10 | 0 | 800 | 800 | 0 | 0.0 |
| 11 | 0 | 800 | 800 | 0 | 0.0 |
| 12 | 0 | 800 | 800 | 0 | 0.0 |

### N1: 10 pessoas · tempo atual · demanda +20%

capacidade 963.0 | saldo 3.0 | utilização 100% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (2 d.u.): sim (pior semana: 0.71 d.u.; utilização na semana de maior entrada: 100%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 960.0 | 963.0 | 137.0 | 0.71 |
| 2 | 137.0 | 960.0 | 963.0 | 134.1 | 0.7 |
| 3 | 134.1 | 960.0 | 963.0 | 131.1 | 0.68 |
| 4 | 131.1 | 960.0 | 963.0 | 128.1 | 0.67 |
| 5 | 128.1 | 960.0 | 963.0 | 125.2 | 0.65 |
| 6 | 125.2 | 960.0 | 963.0 | 122.2 | 0.63 |
| 7 | 122.2 | 960.0 | 963.0 | 119.3 | 0.62 |
| 8 | 119.3 | 960.0 | 963.0 | 116.3 | 0.6 |
| 9 | 116.3 | 960.0 | 963.0 | 113.3 | 0.59 |
| 10 | 113.3 | 960.0 | 963.0 | 110.4 | 0.57 |
| 11 | 110.4 | 960.0 | 963.0 | 107.4 | 0.56 |
| 12 | 107.4 | 960.0 | 963.0 | 104.4 | 0.54 |

### N1: 10 pessoas · tempo projetado · demanda atual

capacidade 1733.3 | saldo 933.3 | utilização 46% (alvo ≤ 85%: ok) | cabe no SLA (2 d.u.): sim (pior semana: 0.0 d.u.; utilização na semana de maior entrada: 46%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 800 | 940 | 0 | 0.0 |
| 2 | 0 | 800 | 800 | 0 | 0.0 |
| 3 | 0 | 800 | 800 | 0 | 0.0 |
| 4 | 0 | 800 | 800 | 0 | 0.0 |
| 5 | 0 | 800 | 800 | 0 | 0.0 |
| 6 | 0 | 800 | 800 | 0 | 0.0 |
| 7 | 0 | 800 | 800 | 0 | 0.0 |
| 8 | 0 | 800 | 800 | 0 | 0.0 |
| 9 | 0 | 800 | 800 | 0 | 0.0 |
| 10 | 0 | 800 | 800 | 0 | 0.0 |
| 11 | 0 | 800 | 800 | 0 | 0.0 |
| 12 | 0 | 800 | 800 | 0 | 0.0 |

### N1: 10 pessoas · tempo projetado · demanda +20%

capacidade 1733.3 | saldo 773.3 | utilização 55% (alvo ≤ 85%: ok) | cabe no SLA (2 d.u.): sim (pior semana: 0.0 d.u.; utilização na semana de maior entrada: 55%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 960.0 | 1100.0 | 0.0 | 0.0 |
| 2 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 3 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 4 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 5 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 6 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 7 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 8 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 9 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 10 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 11 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 12 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |

### N2: 11 pessoas · tempo atual · demanda atual

capacidade 476.7 | saldo 56.7 | utilização 88% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): sim (pior semana: 1.29 d.u.; utilização na semana de maior entrada: 88%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 420 | 476.7 | 123.3 | 1.29 |
| 2 | 123.3 | 420 | 476.7 | 66.7 | 0.7 |
| 3 | 66.7 | 420 | 476.7 | 10.0 | 0.1 |
| 4 | 10.0 | 420 | 430.0 | 0.0 | 0.0 |
| 5 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 6 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 7 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 8 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 9 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 10 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 11 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |
| 12 | 0.0 | 420 | 420.0 | 0.0 | 0.0 |

### N2: 11 pessoas · tempo atual · demanda +20%

capacidade 476.7 | saldo -27.3 | utilização 106% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): NÃO (pior semana: 5.33 d.u.; utilização na semana de maior entrada: 106%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 504.0 | 476.7 | 207.3 | 2.17 |
| 2 | 207.3 | 504.0 | 476.7 | 234.7 | 2.46 |
| 3 | 234.7 | 504.0 | 476.7 | 262.0 | 2.75 |
| 4 | 262.0 | 504.0 | 476.7 | 289.3 | 3.03 |
| 5 | 289.3 | 504.0 | 476.7 | 316.7 | 3.32 |
| 6 | 316.7 | 504.0 | 476.7 | 344.0 | 3.61 |
| 7 | 344.0 | 504.0 | 476.7 | 371.3 | 3.9 |
| 8 | 371.3 | 504.0 | 476.7 | 398.7 | 4.18 |
| 9 | 398.7 | 504.0 | 476.7 | 426.0 | 4.47 |
| 10 | 426.0 | 504.0 | 476.7 | 453.3 | 4.76 |
| 11 | 453.3 | 504.0 | 476.7 | 480.7 | 5.04 |
| 12 | 480.7 | 504.0 | 476.7 | 508.0 | 5.33 |

### N2: 11 pessoas · tempo projetado · demanda atual

capacidade 635.6 | saldo 215.6 | utilização 66% (alvo ≤ 85%: ok) | cabe no SLA (5 d.u.): sim (pior semana: 0.0 d.u.; utilização na semana de maior entrada: 66%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 420 | 600 | 0 | 0.0 |
| 2 | 0 | 420 | 420 | 0 | 0.0 |
| 3 | 0 | 420 | 420 | 0 | 0.0 |
| 4 | 0 | 420 | 420 | 0 | 0.0 |
| 5 | 0 | 420 | 420 | 0 | 0.0 |
| 6 | 0 | 420 | 420 | 0 | 0.0 |
| 7 | 0 | 420 | 420 | 0 | 0.0 |
| 8 | 0 | 420 | 420 | 0 | 0.0 |
| 9 | 0 | 420 | 420 | 0 | 0.0 |
| 10 | 0 | 420 | 420 | 0 | 0.0 |
| 11 | 0 | 420 | 420 | 0 | 0.0 |
| 12 | 0 | 420 | 420 | 0 | 0.0 |

### N2: 11 pessoas · tempo projetado · demanda +20%

capacidade 635.6 | saldo 131.6 | utilização 79% (alvo ≤ 85%: ok) | cabe no SLA (5 d.u.): sim (pior semana: 0.38 d.u.; utilização na semana de maior entrada: 79%)

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 504.0 | 635.6 | 48.4 | 0.38 |
| 2 | 48.4 | 504.0 | 552.4 | 0.0 | 0.0 |
| 3 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 4 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 5 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 6 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 7 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 8 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 9 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 10 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 11 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |
| 12 | 0.0 | 504.0 | 504.0 | 0.0 | 0.0 |

# Relatório de capacidade (gerado por src/simulador.py)
Minutos de execução por analista/semana: 40 h x 60 x 65% = **1560 min**
Capacidade (casos/semana) = pessoas x min disponíveis / (ações por caso x min por ação). Saldo = capacidade - entradas. Saldo negativo aumenta a fila.

## N1: cenários do case

| cenario | pessoas | min_por_acao | acoes_por_caso | entradas | capacidade | saldo | utilizacao | fila_semana_final | semanas_para_zerar_fila | espera_final_dias_uteis | cabe_no_sla | folga_variabilidade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| equipe atual (12) · tempo atual (9 min) · demanda atual | 12 | 9 | 1.8 | 800 | 1155.6 | 355.6 | 0.692 | 0 | 0.4 | 0.0 | True | True |
| equipe atual (12) · tempo atual (9 min) · demanda +20% | 12 | 9 | 1.8 | 960.0 | 1155.6 | 195.6 | 0.831 | 0.0 | 0.7 | 0.0 | True | True |
| equipe atual (12) · tempo projetado (5 min) · demanda atual | 12 | 5 | 1.8 | 800 | 2080.0 | 1280.0 | 0.385 | 0 | 0.1 | 0.0 | True | True |
| equipe atual (12) · tempo projetado (5 min) · demanda +20% | 12 | 5 | 1.8 | 960.0 | 2080.0 | 1120.0 | 0.462 | 0.0 | 0.1 | 0.0 | True | True |
| equipe proposta (7) · tempo atual (9 min) · demanda atual | 7 | 9 | 1.8 | 800 | 674.1 | -125.9 | 1.187 | 1651.1 |  | 12.25 | False | False |
| equipe proposta (7) · tempo atual (9 min) · demanda +20% | 7 | 9 | 1.8 | 960.0 | 674.1 | -285.9 | 1.424 | 3571.1 |  | 26.49 | False | False |
| equipe proposta (7) · tempo projetado (5 min) · demanda atual | 7 | 5 | 1.8 | 800 | 1213.3 | 413.3 | 0.659 | 0 | 0.3 | 0.0 | True | True |
| equipe proposta (7) · tempo projetado (5 min) · demanda +20% | 7 | 5 | 1.8 | 960.0 | 1213.3 | 253.3 | 0.791 | 0.0 | 0.6 | 0.0 | True | True |

## N2: cenários do case

| cenario | pessoas | min_por_acao | acoes_por_caso | entradas | capacidade | saldo | utilizacao | fila_semana_final | semanas_para_zerar_fila | espera_final_dias_uteis | cabe_no_sla | folga_variabilidade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| equipe atual (9) · tempo atual (12 min) · demanda atual | 9 | 12 | 3.0 | 420 | 390.0 | -30.0 | 1.077 | 540.0 |  | 6.92 | False | False |
| equipe atual (9) · tempo atual (12 min) · demanda +20% | 9 | 12 | 3.0 | 504.0 | 390.0 | -114.0 | 1.292 | 1548.0 |  | 19.85 | False | False |
| equipe atual (9) · tempo projetado (9 min) · demanda atual | 9 | 9 | 3.0 | 420 | 520.0 | 100.0 | 0.808 | 0.0 | 1.8 | 0.0 | True | True |
| equipe atual (9) · tempo projetado (9 min) · demanda +20% | 9 | 9 | 3.0 | 504.0 | 520.0 | 16.0 | 0.969 | 0.0 | 11.2 | 0.0 | True | False |
| equipe proposta (7) · tempo atual (12 min) · demanda atual | 7 | 12 | 3.0 | 420 | 303.3 | -116.7 | 1.385 | 1580.0 |  | 26.04 | False | False |
| equipe proposta (7) · tempo atual (12 min) · demanda +20% | 7 | 12 | 3.0 | 504.0 | 303.3 | -200.7 | 1.662 | 2588.0 |  | 42.66 | False | False |
| equipe proposta (7) · tempo projetado (9 min) · demanda atual | 7 | 9 | 3.0 | 420 | 404.4 | -15.6 | 1.038 | 366.7 |  | 4.53 | False | False |
| equipe proposta (7) · tempo projetado (9 min) · demanda +20% | 7 | 9 | 3.0 | 504.0 | 404.4 | -99.6 | 1.246 | 1374.7 |  | 16.99 | False | False |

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

### N1: 7 pessoas · tempo atual · demanda atual

capacidade 674.1 | saldo -125.9 | utilização 119% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (2 d.u.): NÃO

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 800 | 674.1 | 265.9 | 1.97 |
| 2 | 265.9 | 800 | 674.1 | 391.9 | 2.91 |
| 3 | 391.9 | 800 | 674.1 | 517.8 | 3.84 |
| 4 | 517.8 | 800 | 674.1 | 643.7 | 4.77 |
| 5 | 643.7 | 800 | 674.1 | 769.6 | 5.71 |
| 6 | 769.6 | 800 | 674.1 | 895.6 | 6.64 |

### N1: 7 pessoas · tempo atual · demanda +20%

capacidade 674.1 | saldo -285.9 | utilização 142% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (2 d.u.): NÃO

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 960.0 | 674.1 | 425.9 | 3.16 |
| 2 | 425.9 | 960.0 | 674.1 | 711.9 | 5.28 |
| 3 | 711.9 | 960.0 | 674.1 | 997.8 | 7.4 |
| 4 | 997.8 | 960.0 | 674.1 | 1283.7 | 9.52 |
| 5 | 1283.7 | 960.0 | 674.1 | 1569.6 | 11.64 |
| 6 | 1569.6 | 960.0 | 674.1 | 1855.6 | 13.76 |

### N1: 7 pessoas · tempo projetado · demanda atual

capacidade 1213.3 | saldo 413.3 | utilização 66% (alvo ≤ 85%: ok) | cabe no SLA (2 d.u.): sim

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 800 | 940 | 0 | 0.0 |
| 2 | 0 | 800 | 800 | 0 | 0.0 |
| 3 | 0 | 800 | 800 | 0 | 0.0 |
| 4 | 0 | 800 | 800 | 0 | 0.0 |
| 5 | 0 | 800 | 800 | 0 | 0.0 |
| 6 | 0 | 800 | 800 | 0 | 0.0 |

### N1: 7 pessoas · tempo projetado · demanda +20%

capacidade 1213.3 | saldo 253.3 | utilização 79% (alvo ≤ 85%: ok) | cabe no SLA (2 d.u.): sim

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 140 | 960.0 | 1100.0 | 0.0 | 0.0 |
| 2 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 3 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 4 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 5 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |
| 6 | 0.0 | 960.0 | 960.0 | 0.0 | 0.0 |

### N2: 7 pessoas · tempo atual · demanda atual

capacidade 303.3 | saldo -116.7 | utilização 138% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): NÃO

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 420 | 303.3 | 296.7 | 4.89 |
| 2 | 296.7 | 420 | 303.3 | 413.3 | 6.81 |
| 3 | 413.3 | 420 | 303.3 | 530.0 | 8.74 |
| 4 | 530.0 | 420 | 303.3 | 646.7 | 10.66 |
| 5 | 646.7 | 420 | 303.3 | 763.3 | 12.58 |
| 6 | 763.3 | 420 | 303.3 | 880.0 | 14.51 |

### N2: 7 pessoas · tempo atual · demanda +20%

capacidade 303.3 | saldo -200.7 | utilização 166% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): NÃO

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 504.0 | 303.3 | 380.7 | 6.27 |
| 2 | 380.7 | 504.0 | 303.3 | 581.3 | 9.58 |
| 3 | 581.3 | 504.0 | 303.3 | 782.0 | 12.89 |
| 4 | 782.0 | 504.0 | 303.3 | 982.7 | 16.2 |
| 5 | 982.7 | 504.0 | 303.3 | 1183.3 | 19.51 |
| 6 | 1183.3 | 504.0 | 303.3 | 1384.0 | 22.81 |

### N2: 7 pessoas · tempo projetado · demanda atual

capacidade 404.4 | saldo -15.6 | utilização 104% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): NÃO

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 420 | 404.4 | 195.6 | 2.42 |
| 2 | 195.6 | 420 | 404.4 | 211.1 | 2.61 |
| 3 | 211.1 | 420 | 404.4 | 226.7 | 2.8 |
| 4 | 226.7 | 420 | 404.4 | 242.2 | 2.99 |
| 5 | 242.2 | 420 | 404.4 | 257.8 | 3.19 |
| 6 | 257.8 | 420 | 404.4 | 273.3 | 3.38 |

### N2: 7 pessoas · tempo projetado · demanda +20%

capacidade 404.4 | saldo -99.6 | utilização 125% (alvo ≤ 85%: SEM FOLGA) | cabe no SLA (5 d.u.): NÃO

| semana | fila_inicio | entradas | concluidos | fila_fim | espera_estimada_dias_uteis |
|---|---|---|---|---|---|
| 1 | 180 | 504.0 | 404.4 | 279.6 | 3.46 |
| 2 | 279.6 | 504.0 | 404.4 | 379.1 | 4.69 |
| 3 | 379.1 | 504.0 | 404.4 | 478.7 | 5.92 |
| 4 | 478.7 | 504.0 | 404.4 | 578.2 | 7.15 |
| 5 | 578.2 | 504.0 | 404.4 | 677.8 | 8.38 |
| 6 | 677.8 | 504.0 | 404.4 | 777.3 | 9.61 |

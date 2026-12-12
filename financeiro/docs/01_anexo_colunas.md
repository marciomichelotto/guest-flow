# Anexo — colunas, tipos e nulos

Gerado por `financeiro/scripts/01_inventario_colunas.py`. Tipos inferidos pelo DuckDB.
Nenhum valor de dado é reproduzido.

## guest-flow-v2 — `data/raw/` (dado real)

### anotacoes_mapa.csv

114 linhas. 14 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| aba | VARCHAR | 0.0 | 10 |  |
| ano | BIGINT | 0.0 | 9 |  |
| mes | BIGINT | 0.0 | 11 |  |
| quarto | VARCHAR | 0.0 | 15 |  |
| rotulo | VARCHAR | 14.9 | 31 |  |
| col_ini | BIGINT | 0.0 | 41 |  |
| col_fim | BIGINT | 0.0 | 40 |  |
| dia_checkin | DOUBLE | 32.5 | 25 |  |
| dia_checkout | DOUBLE | 36.8 | 20 |  |
| dias_no_mes | BIGINT | 0.0 | 4 |  |
| arquivo | VARCHAR | 0.0 | 6 |  |
| ano_arquivo | BIGINT | 0.0 | 3 |  |
| score | BIGINT | 0.0 | 5 |  |

**1 colunas 100% nulas:** reserva

### catalogo_fontes.csv

24 linhas. 10 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| arquivo | VARCHAR | 0.0 | 24 |  |
| caminho | VARCHAR | 0.0 | 24 |  |
| modificado_em | DATE | 0.0 | 16 | 2011-07-25 a 2026-07-30 |
| origem_data | VARCHAR | 0.0 | 2 |  |
| kb | BIGINT | 0.0 | 24 |  |
| derivado_por_nome | BOOLEAN | 0.0 | 2 |  |
| pos_operacao | BOOLEAN | 0.0 | 2 |  |
| tipo | VARCHAR | 0.0 | 3 |  |
| abas_mapa | VARCHAR | 33.3 | 8 |  |
| tem_cadastro | BOOLEAN | 25.0 | 2 |  |

### cobertura_por_arquivo.csv

16 linhas. 5 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| arquivo | VARCHAR | 0.0 | 16 |  |
| noites | BIGINT | 0.0 | 11 |  |
| primeiro | DATE | 0.0 | 4 | 2008-12-05 a 2015-12-05 |
| ultimo | DATE | 0.0 | 11 | 2011-12-30 a 2018-02-12 |
| noites_exclusivas | BIGINT | 0.0 | 9 |  |

### conflitos_entre_arquivos.csv

143 linhas. 8 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| arquivo | VARCHAR | 0.0 | 16 |  |
| reserva | BIGINT | 0.0 | 20 |  |
| quarto | VARCHAR | 0.0 | 11 |  |
| score | BIGINT | 0.0 | 3 |  |
| n_noites | BIGINT | 0.0 | 11 |  |
| primeira_noite | DATE | 0.0 | 24 | 2011-08-14 a 2017-01-20 |
| ultima_noite | DATE | 0.0 | 25 | 2011-08-14 a 2017-01-21 |
| venceu | BOOLEAN | 0.0 | 2 |  |

### conflitos_inventario.csv

17 linhas. 5 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| ano | BIGINT | 0.0 | 2 |  |
| mes | BIGINT | 0.0 | 6 |  |
| arquivo | VARCHAR | 0.0 | 7 |  |
| quartos | VARCHAR | 0.0 | 3 |  |
| score | BIGINT | 0.0 | 4 |  |

### conflitos_inventario_seed.csv

14 linhas. 6 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| ano | BIGINT | 0.0 | 7 |  |
| mes | BIGINT | 0.0 | 9 |  |
| quartos_mapa | VARCHAR | 0.0 | 4 |  |
| quartos_seed | VARCHAR | 0.0 | 3 |  |
| n_mapa | BIGINT | 0.0 | 4 |  |
| n_seed | BIGINT | 0.0 | 3 |  |

### descartados_fora_janela.csv

65 linhas. 8 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 5 |  |
| quarto | BIGINT | 0.0 | 11 |  |
| data_noite | DATE | 0.0 | 16 | 2017-08-01 a 2018-02-12 |
| aba | VARCHAR | 0.0 | 2 |  |
| temporada | VARCHAR | 0.0 | 2 |  |
| fase_temporada | VARCHAR | 0.0 | 3 |  |
| arquivo | VARCHAR | 0.0 | 1 |  |
| score | BIGINT | 0.0 | 1 |  |

### dim_hospede.csv

5.072 linhas. 12 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| hospede_id | BIGINT | 0.0 | 5072 |  |
| reserva | BIGINT | 0.0 | 5072 |  |
| nome | VARCHAR | 0.0 | 4419 |  |
| tel_1 | VARCHAR | 8.0 | 4200 |  |
| tel_2 | VARCHAR | 74.6 | 1161 |  |
| email | VARCHAR | 40.5 | 2922 |  |
| cidade | VARCHAR | 11.6 | 722 |  |
| estado | VARCHAR | 27.1 | 38 |  |
| aniversario | DATE | 24.0 | 1813 |  |
| acompanhantes | VARCHAR | 40.7 | 2364 |  |
| sem_cadastro | BOOLEAN | 0.0 | 2 |  |

**1 colunas 100% nulas:** motivo_viagem

### divergencias.csv

701 linhas. 107 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 701 |  |
| quartos_mapa | VARCHAR | 0.0 | 112 |  |
| check_in_mapa | DATE | 0.0 | 512 | 2008-12-05 a 2017-07-29 |
| check_out_mapa | DATE | 0.0 | 509 | 2008-12-07 a 2017-07-30 |
| diarias_total_mapa | BIGINT | 0.0 | 27 |  |
| arquivo | VARCHAR | 0.3 | 1 |  |
| pos_operacao | BOOLEAN | 0.3 | 1 |  |
| kb | DOUBLE | 0.3 | 1 |  |
| n° | DOUBLE | 0.3 | 699 |  |
| Hóspede | VARCHAR | 0.3 | 664 |  |
| Tel 1 | VARCHAR | 9.4 | 620 |  |
| Tel 2 | VARCHAR | 68.5 | 215 |  |
| E-mail | VARCHAR | 38.2 | 431 |  |
| Cidade | VARCHAR | 7.7 | 202 |  |
| Estado | VARCHAR | 23.1 | 18 |  |
| Aniversário | TIMESTAMP | 26.2 | 450 |  |
| Acompanhantes | VARCHAR | 44.2 | 372 |  |
| Quarto | VARCHAR | 3.0 | 93 |  |
| Pax | VARCHAR | 6.7 | 113 |  |
| A | BIGINT | 35.4 | 19 |  |
| C | VARCHAR | 79.3 | 65 |  |
| c2 | VARCHAR | 80.2 | 62 |  |
| T | VARCHAR | 47.8 | 19 |  |
| data/reserva | VARCHAR | 31.1 | 419 |  |
| check-in | DATE | 0.6 | 513 | 1900-01-01 a 2017-07-29 |
| DIA2 | DOUBLE | 0.3 | 32 |  |
| MÊS2 | DOUBLE | 0.3 | 12 |  |
| ANO2 | DOUBLE | 0.3 | 11 |  |
| check-out | DATE | 0.6 | 498 | 1900-01-02 a 2017-07-30 |
| nº diárias | DOUBLE | 0.4 | 18 |  |
| Valor diária | DOUBLE | 2.1 | 272 |  |
| Valor total | DOUBLE | 0.3 | 284 |  |
| quartos_cadastro | VARCHAR | 3.4 | 68 |  |
| check_in_cad | DATE | 0.6 | 513 | 1900-01-01 a 2017-07-29 |
| check_out_cad | DATE | 0.6 | 498 | 1900-01-02 a 2017-07-30 |
| sem_cadastro | BOOLEAN | 0.0 | 2 |  |
| conflito_quarto | BOOLEAN | 0.0 | 2 |  |
| conflito_checkin | BOOLEAN | 0.0 | 2 |  |
| tipo_divergencia | VARCHAR | 0.0 | 4 |  |
| flag_divergencia | BOOLEAN | 0.0 | 1 |  |

**67 colunas 100% nulas:** Unnamed: 0, DADOS DO HÓSPEDE, Unnamed: 2, Unnamed: 3, Unnamed: 4, Unnamed: 5, Unnamed: 6, Unnamed: 7, Unnamed: 8, Unnamed: 9, Unnamed: 10, Unnamed: 11, Unnamed: 12, DADOS DA HOSPEDAGEM, Unnamed: 14, Unnamed: 15, Unnamed: 16, Unnamed: 17, Unnamed: 18, Unnamed: 19, Unnamed: 20, Unnamed: 21, Unnamed: 22, Unnamed: 23, Unnamed: 24, Unnamed: 25, Unnamed: 26, Unnamed: 27, Unnamed: 28, Unnamed: 29, Unnamed: 30, Unnamed: 31, Unnamed: 32, Unnamed: 33, Unnamed: 34, Dia, Mês, Ano, Motivo da viagem, Serviços, Estação, Unnamed: 13, Saída, Unnamed: 36, COM RESERVA, Unnamed: 38, Unnamed: 39, Unnamed: 40, Unnamed: 41, Unnamed: 42, Unnamed: 43, CHECK IN, Unnamed: 45, Unnamed: 46, Unnamed: 47, Unnamed: 48, Unnamed: 49, Unnamed: 50, WALK IN (SEM RESERVA), Unnamed: 52, Unnamed: 53, Unnamed: 54, Unnamed: 55, Unnamed: 56, Unnamed: 35, Unnamed: 37, Unnamed: 44

### estadias.csv

5.487 linhas. 12 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 4801 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| diarias | BIGINT | 0.0 | 28 |  |
| check_in | DATE | 0.0 | 1962 | 2006-12-15 a 2017-07-31 |
| check_out | DATE | 0.0 | 1930 | 2006-12-18 a 2017-08-04 |
| temporada | VARCHAR | 0.0 | 11 |  |
| suspeita_num_reaproveitado | BOOLEAN | 0.0 | 2 |  |
| origem_dado | VARCHAR | 0.0 | 2 |  |
| estadia_id | BIGINT | 0.0 | 5487 |  |
| hospede_id | BIGINT | 0.0 | 4801 |  |
| valor_alocado | DOUBLE | 0.0 | 823 |  |
| metodo_alocacao | VARCHAR | 0.0 | 1 |  |

### fato_reserva.csv

5.072 linhas. 20 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 5072 |  |
| hospede_id | BIGINT | 0.0 | 5072 |  |
| check_in | DATE | 0.0 | 2064 | 2006-12-02 a 2017-07-31 |
| check_out | DATE | 0.0 | 2030 | 2006-12-03 a 2017-08-04 |
| quartos | VARCHAR | 5.3 | 151 |  |
| n_quartos | DOUBLE | 5.3 | 12 |  |
| diarias_total | BIGINT | 0.0 | 35 |  |
| data_reserva | VARCHAR | 30.2 | 1850 |  |
| valor_total | DOUBLE | 0.0 | 668 |  |
| valor_diaria_cadastro | DOUBLE | 1.3 | 679 |  |
| n_diarias_cadastro | DOUBLE | 0.1 | 29 |  |
| pax_adulto | DOUBLE | 2.8 | 33 |  |
| pax_crianca_pag | DOUBLE | 2.8 | 11 |  |
| pax_crianca_free | DOUBLE | 2.8 | 5 |  |
| pax_total | DOUBLE | 2.8 | 34 |  |
| pax_pagante | DOUBLE | 2.8 | 32 |  |
| config_cama | VARCHAR | 46.6 | 3 |  |
| flag_divergencia | BOOLEAN | 0.0 | 2 |  |
| tipo_divergencia | VARCHAR | 86.2 | 4 |  |
| origem_dado | VARCHAR | 0.0 | 2 |  |

### hospede_resolvido.csv

5.072 linhas. 4 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 5072 |  |
| hospede_unico_id | BIGINT | 0.0 | 4385 |  |
| metodo_match | VARCHAR | 0.0 | 5 |  |
| n_reservas_do_hospede | BIGINT | 0.0 | 13 |  |

### inventario_mensal.csv

1.378 linhas. 5 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| ano | BIGINT | 0.0 | 12 |  |
| mes | BIGINT | 0.0 | 12 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| temporada | VARCHAR | 0.0 | 11 |  |
| origem | VARCHAR | 0.0 | 2 |  |

### quartos_orfaos.csv

0 linhas. 10 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | VARCHAR | 0.0 | 0 |  |
| quarto | VARCHAR | 0.0 | 0 |  |
| data_noite | VARCHAR | 0.0 | 0 |  |
| aba | VARCHAR | 0.0 | 0 |  |
| temporada | VARCHAR | 0.0 | 0 |  |
| fase_temporada | VARCHAR | 0.0 | 0 |  |
| arquivo | VARCHAR | 0.0 | 0 |  |
| score | VARCHAR | 0.0 | 0 |  |
| ano | VARCHAR | 0.0 | 0 |  |
| mes | VARCHAR | 0.0 | 0 |  |
| (tabela vazia) | | | | |

### resumo_mensal.csv

95 linhas. 8 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| ano | BIGINT | 0.0 | 10 |  |
| mes | BIGINT | 0.0 | 12 |  |
| room_nights | BIGINT | 0.0 | 78 |  |
| quartos | BIGINT | 0.0 | 4 |  |
| dias | BIGINT | 0.0 | 4 |  |
| disponiveis | BIGINT | 0.0 | 13 |  |
| ocupacao_pct | DOUBLE | 0.0 | 86 |  |
| temporada | VARCHAR | 0.0 | 9 |  |

### room_nights.csv

9.949 linhas. 8 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 3857 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| data_noite | DATE | 0.0 | 2134 | 2008-12-05 a 2017-07-30 |
| aba | VARCHAR | 0.0 | 12 |  |
| temporada | VARCHAR | 0.0 | 9 |  |
| fase_temporada | VARCHAR | 0.0 | 3 |  |
| arquivo | VARCHAR | 0.0 | 9 |  |
| score | BIGINT | 0.0 | 2 |  |

### so_cadastro_sem_quarto.csv

271 linhas. 5 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 271 |  |
| hospede | VARCHAR | 0.0 | 263 |  |
| check_in | DATE | 0.0 | 158 | 2006-12-02 a 2015-10-17 |
| check_out | DATE | 0.0 | 148 | 2006-12-03 a 2015-10-19 |

**1 colunas 100% nulas:** Quarto

## Testes de chave (guest-flow-v2)

| teste | linhas que violam |
|---|---:|
| fato_reserva.reserva duplicada | 0 |
| estadias.estadia_id duplicada | 0 |
| estadias.reserva sem fato_reserva | 0 |
| room_nights.reserva sem fato_reserva | 0 |
| room_nights: mesma (quarto, noite) repetida | 97 |
| inventario_mensal: (ano, mes, quarto) repetido | 9 |

## guest-flow-v2 — `dbt/guest_flow.duckdb` (staging, intermediate, marts)

### main.int_noites_completo

12.160 linhas. 6 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 4800 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| data_noite | DATE | 0.0 | 2700 | 2006-12-15 a 2017-07-31 |
| ano | BIGINT | 0.0 | 12 |  |
| mes | BIGINT | 0.0 | 12 |  |
| valor_noite | DOUBLE | 0.0 | 785 |  |

### main.int_noites_mapa

9.949 linhas. 4 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 3857 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| data_noite | DATE | 0.0 | 2134 | 2008-12-05 a 2017-07-30 |
| valor_noite | DOUBLE | 0.1 | 705 |  |

### main.int_noites_so_cadastro

2.218 linhas. 4 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 944 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| data_noite | DATE | 0.0 | 867 | 2006-12-15 a 2017-08-03 |
| valor_noite | DOUBLE | 0.0 | 211 |  |

### main_marts.mart_coorte_hospede

66 linhas. 7 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| coorte_ano | BIGINT | 0.0 | 12 |  |
| anos_depois | BIGINT | 0.0 | 11 |  |
| ano_calendario | BIGINT | 0.0 | 12 |  |
| hospedes_ativos | BIGINT | 0.0 | 31 |  |
| tamanho_coorte | BIGINT | 0.0 | 12 |  |
| pct_da_coorte | DOUBLE | 0.0 | 38 |  |
| ano_parcial | BOOLEAN | 0.0 | 2 |  |

### main_marts.mart_hospede_retorno

4.385 linhas. 9 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| hospede_unico_id | BIGINT | 0.0 | 4385 |  |
| n_reservas | BIGINT | 0.0 | 13 |  |
| retornou | BOOLEAN | 0.0 | 2 |  |
| nome_mais_recente | VARCHAR | 0.0 | 4327 |  |
| estado_mais_recente | VARCHAR | 26.2 | 38 |  |
| primeira_reserva | DATE | 0.0 | 1918 | 2006-12-02 a 2017-07-31 |
| ultima_reserva | DATE | 0.0 | 1922 | 2006-12-02 a 2017-07-31 |
| dias_entre_primeira_ultima | BIGINT | 0.0 | 298 |  |
| receita_total_hospede | DOUBLE | 0.0 | 760 |  |

### main_marts.mart_hospede_rfm

4.385 linhas. 10 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| hospede_unico_id | BIGINT | 0.0 | 4385 |  |
| frequencia | BIGINT | 0.0 | 13 |  |
| monetario | DOUBLE | 0.0 | 760 |  |
| ultima_estadia | DATE | 0.0 | 1922 | 2006-12-02 a 2017-07-31 |
| recencia_dias | BIGINT | 0.0 | 1922 |  |
| nota_r | BIGINT | 0.0 | 5 |  |
| nota_f | INTEGER | 0.0 | 5 |  |
| nota_m | BIGINT | 0.0 | 5 |  |
| rfm | VARCHAR | 0.0 | 76 |  |
| segmento | VARCHAR | 0.0 | 4 |  |

### main_marts.mart_kpis_reserva

5.072 linhas. 21 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 5072 |  |
| hospede_id | BIGINT | 0.0 | 5072 |  |
| check_in | DATE | 0.0 | 2064 | 2006-12-02 a 2017-07-31 |
| check_out | DATE | 0.0 | 2030 | 2006-12-03 a 2017-08-04 |
| ano_civil | BIGINT | 0.0 | 12 |  |
| mes_civil | BIGINT | 0.0 | 12 |  |
| temporada | VARCHAR | 0.0 | 11 |  |
| fase_temporada | VARCHAR | 0.0 | 3 |  |
| diarias_total | BIGINT | 0.0 | 35 |  |
| valor_total | DOUBLE | 0.0 | 668 |  |
| valor_diaria_medio | DOUBLE | 0.0 | 699 |  |
| is_grupo | BOOLEAN | 0.0 | 2 |  |
| n_quartos | DOUBLE | 0.0 | 12 |  |
| pax_total | DOUBLE | 2.8 | 34 |  |
| pax_pagante | DOUBLE | 2.8 | 32 |  |
| estado | VARCHAR | 27.1 | 38 |  |
| cidade | VARCHAR | 11.6 | 722 |  |
| data_reserva | DATE | 30.2 | 1850 | 0009-09-10 a 2017-11-14 |
| lead_dias | BIGINT | 31.5 | 163 |  |
| lead_faixa | VARCHAR | 31.5 | 4 |  |
| origem_dado | VARCHAR | 0.0 | 2 |  |

### main_marts.mart_ocupacao_mensal

128 linhas. 12 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| ano | BIGINT | 0.0 | 12 |  |
| mes | BIGINT | 0.0 | 12 |  |
| temporada | VARCHAR | 0.0 | 11 |  |
| fase_temporada | VARCHAR | 0.0 | 3 |  |
| quartos | BIGINT | 0.0 | 6 |  |
| dias_no_mes | BIGINT | 0.0 | 4 |  |
| disponiveis | BIGINT | 0.0 | 19 |  |
| room_nights_vendidos | BIGINT | 0.0 | 91 |  |
| receita | DOUBLE | 0.0 | 124 |  |
| ocupacao_pct | DOUBLE | 0.0 | 112 |  |
| revpar | DOUBLE | 0.0 | 122 |  |
| adr | DOUBLE | 3.9 | 122 |  |

### main_staging.stg_dim_hospede

5.072 linhas. 6 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| hospede_id | BIGINT | 0.0 | 5072 |  |
| reserva | BIGINT | 0.0 | 5072 |  |
| nome | VARCHAR | 0.0 | 4419 |  |
| cidade | VARCHAR | 11.6 | 722 |  |
| estado | VARCHAR | 27.1 | 38 |  |
| sem_cadastro | BOOLEAN | 0.0 | 2 |  |

### main_staging.stg_estadias

5.487 linhas. 12 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| estadia_id | BIGINT | 0.0 | 5487 |  |
| reserva | BIGINT | 0.0 | 4801 |  |
| hospede_id | BIGINT | 0.0 | 4801 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| check_in | DATE | 0.0 | 1962 | 2006-12-15 a 2017-07-31 |
| check_out | DATE | 0.0 | 1930 | 2006-12-18 a 2017-08-04 |
| diarias | BIGINT | 0.0 | 28 |  |
| temporada | VARCHAR | 0.0 | 11 |  |
| valor_alocado | DOUBLE | 0.0 | 823 |  |
| metodo_alocacao | VARCHAR | 0.0 | 1 |  |
| origem_dado | VARCHAR | 0.0 | 2 |  |
| suspeita_num_reaproveitado | BOOLEAN | 0.0 | 2 |  |

### main_staging.stg_fato_reserva

5.072 linhas. 17 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 5072 |  |
| hospede_id | BIGINT | 0.0 | 5072 |  |
| check_in | DATE | 0.0 | 2064 | 2006-12-02 a 2017-07-31 |
| check_out | DATE | 0.0 | 2030 | 2006-12-03 a 2017-08-04 |
| quartos | VARCHAR | 5.3 | 151 |  |
| n_quartos | DOUBLE | 5.3 | 12 |  |
| diarias_total | BIGINT | 0.0 | 35 |  |
| data_reserva | DATE | 30.2 | 1850 | 0009-09-10 a 2017-11-14 |
| valor_total | DOUBLE | 0.0 | 668 |  |
| pax_adulto | DOUBLE | 2.8 | 33 |  |
| pax_crianca_pag | DOUBLE | 2.8 | 11 |  |
| pax_crianca_free | DOUBLE | 2.8 | 5 |  |
| pax_total | DOUBLE | 2.8 | 34 |  |
| pax_pagante | DOUBLE | 2.8 | 32 |  |
| flag_divergencia | BOOLEAN | 0.0 | 2 |  |
| tipo_divergencia | VARCHAR | 86.2 | 4 |  |
| origem_dado | VARCHAR | 0.0 | 2 |  |

### main_staging.stg_hospede_resolvido

5.072 linhas. 4 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 5072 |  |
| hospede_unico_id | BIGINT | 0.0 | 4385 |  |
| metodo_match | VARCHAR | 0.0 | 5 |  |
| n_reservas_do_hospede | BIGINT | 0.0 | 13 |  |

### main_staging.stg_inventario_mensal

1.369 linhas. 5 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| ano | BIGINT | 0.0 | 12 |  |
| mes | BIGINT | 0.0 | 12 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| temporada | VARCHAR | 0.0 | 11 |  |
| origem | VARCHAR | 0.0 | 2 |  |

### main_staging.stg_room_nights

9.949 linhas. 5 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva | BIGINT | 0.0 | 3857 |  |
| quarto | VARCHAR | 0.0 | 17 |  |
| data_noite | DATE | 0.0 | 2134 | 2008-12-05 a 2017-07-30 |
| temporada | VARCHAR | 0.0 | 9 |  |
| fase_temporada | VARCHAR | 0.0 | 3 |  |

## guest-flow — `warehouse-powerbi/Warehouse/CSVs/` (sandbox, majoritariamente simulado)

### dim_canal_venda.csv

21 linhas. 8 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| canal_id | BIGINT | 0.0 | 21 |  |
| nome_canal | VARCHAR | 0.0 | 21 |  |
| tipo_canal | VARCHAR | 0.0 | 9 |  |
| percentual_comissao | BIGINT | 0.0 | 7 |  |
| contato_responsavel | VARCHAR | 0.0 | 20 |  |
| telefone_canal | VARCHAR | 0.0 | 20 |  |
| ativo | VARCHAR | 0.0 | 2 |  |
| data_cadastro | DATE | 0.0 | 10 | 2006-06-01 a 2020-06-01 |

### dim_forma_pagamento.csv

22 linhas. 7 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| forma_pagamento_id | BIGINT | 0.0 | 22 |  |
| nome_forma_pagamento | VARCHAR | 0.0 | 22 |  |
| tipo | VARCHAR | 0.0 | 7 |  |
| permite_parcelamento | VARCHAR | 0.0 | 2 |  |
| parcelas_maximas | BIGINT | 0.0 | 5 |  |
| taxa_percentual | DOUBLE | 0.0 | 9 |  |
| ativo | VARCHAR | 0.0 | 2 |  |

### dim_funcionario.csv

10 linhas. 11 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| funcionario_id | BIGINT | 0.0 | 10 |  |
| nome_completo | VARCHAR | 0.0 | 10 |  |
| cpf | BIGINT | 0.0 | 10 |  |
| cargo | VARCHAR | 0.0 | 8 |  |
| departamento | VARCHAR | 0.0 | 6 |  |
| email | VARCHAR | 0.0 | 10 |  |
| telefone | BIGINT | 0.0 | 10 |  |
| data_admissao | DATE | 0.0 | 9 | 2000-01-01 a 2021-02-08 |
| ativo | VARCHAR | 0.0 | 1 |  |
| data_cadastro | DATE | 0.0 | 9 | 2000-01-01 a 2021-02-08 |

**1 colunas 100% nulas:** data_demissao

### dim_hospede.csv

4.483 linhas. 19 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| hospede_id | BIGINT | 0.0 | 4483 |  |
| cpf_passaporte | VARCHAR | 0.0 | 4483 |  |
| nome_completo | VARCHAR | 0.0 | 4467 |  |
| email | VARCHAR | 0.0 | 4483 |  |
| telefone | VARCHAR | 0.0 | 4483 |  |
| data_nascimento | DATE | 0.0 | 3526 |  |
| nacionalidade | VARCHAR | 0.0 | 17 |  |
| tipo_documento | VARCHAR | 0.0 | 2 |  |
| numero_documento | VARCHAR | 0.0 | 4483 |  |
| endereco_completo | VARCHAR | 0.0 | 446 |  |
| cidade | VARCHAR | 0.0 | 445 |  |
| estado | VARCHAR | 0.0 | 39 |  |
| pais | VARCHAR | 0.0 | 17 |  |
| cep | VARCHAR | 98.4 | 72 |  |
| categoria_cliente | VARCHAR | 0.0 | 3 |  |
| total_hospedagens | BIGINT | 0.0 | 18 |  |
| data_cadastro | DATE | 0.0 | 2326 | 2006-06-01 a 2017-11-14 |
| data_atualizacao | DATE | 0.0 | 2335 | 2006-10-01 a 2017-12-20 |
| ativo | BOOLEAN | 0.0 | 1 |  |

### dim_produtos.csv

144 linhas. 24 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| produto_sk | BIGINT | 0.0 | 144 |  |
| produto_id | VARCHAR | 0.0 | 144 |  |
| nome_produto | VARCHAR | 0.0 | 12 |  |
| descricao | VARCHAR | 0.0 | 12 |  |
| marca | VARCHAR | 0.0 | 11 |  |
| categoria | VARCHAR | 0.0 | 6 |  |
| subcategoria | VARCHAR | 0.0 | 10 |  |
| unidade_medida | VARCHAR | 0.0 | 4 |  |
| volume_quantidade | BIGINT | 0.0 | 8 |  |
| codigo_barras | BIGINT | 0.0 | 144 |  |
| tipo_venda | VARCHAR | 0.0 | 3 |  |
| fornecedor | VARCHAR | 0.0 | 8 |  |
| valor_custo | DOUBLE | 0.0 | 128 |  |
| valor_venda | DOUBLE | 0.0 | 139 |  |
| margem_percentual | DOUBLE | 0.0 | 119 |  |
| estoque_minimo | BIGINT | 0.0 | 8 |  |
| estoque_atual | BIGINT | 0.0 | 12 |  |
| data_vigencia_inicio | DATE | 0.0 | 12 | 2006-01-01 a 2017-01-01 |
| data_vigencia_fim | DATE | 0.0 | 12 | 2006-12-31 a 9999-12-31 |
| e_versao_atual | VARCHAR | 0.0 | 2 |  |
| versao | BIGINT | 0.0 | 12 |  |
| data_cadastro | TIMESTAMP | 0.0 | 1 | 2026-05-03 a 2026-05-03 |
| data_atualizacao | TIMESTAMP | 0.0 | 1 | 2026-05-03 a 2026-05-03 |
| ativo | VARCHAR | 0.0 | 1 |  |

### dim_servico_adicional.csv

8 linhas. 9 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| servico_id | BIGINT | 0.0 | 8 |  |
| nome_servico | VARCHAR | 0.0 | 8 |  |
| categoria_servico | VARCHAR | 0.0 | 6 |  |
| tipo_cobranca | VARCHAR | 0.0 | 5 |  |
| valor_unitario | BIGINT | 0.0 | 8 |  |
| tempo_estimado_minutos | BIGINT | 25.0 | 5 |  |
| ativo | VARCHAR | 0.0 | 1 |  |
| data_cadastro | DATE | 0.0 | 1 | 2006-05-02 a 2006-05-02 |

**1 colunas 100% nulas:** descricao

### dim_tempo.csv

4.748 linhas. 19 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| data_id | BIGINT | 0.0 | 4748 |  |
| data_completa | DATE | 0.0 | 4748 | 2006-01-01 a 2018-12-31 |
| ano | BIGINT | 0.0 | 13 |  |
| trimestre | BIGINT | 0.0 | 4 |  |
| mes | BIGINT | 0.0 | 12 |  |
| mes_nome | VARCHAR | 0.0 | 12 |  |
| mes_abrev | VARCHAR | 0.0 | 12 |  |
| semana_ano | BIGINT | 0.0 | 54 |  |
| dia_mes | BIGINT | 0.0 | 31 |  |
| dia_semana | BIGINT | 0.0 | 7 |  |
| dia_semana_nome | VARCHAR | 0.0 | 12 |  |
| dia_semana_abrev | VARCHAR | 0.0 | 7 |  |
| e_final_semana | VARCHAR | 0.0 | 2 |  |
| e_feriado | VARCHAR | 0.0 | 2 |  |
| nome_feriado | VARCHAR | 96.4 | 15 |  |
| e_alta_temporada | VARCHAR | 0.0 | 2 |  |
| e_dia_util | VARCHAR | 0.0 | 2 |  |
| temporada | VARCHAR | 0.0 | 4 |  |
| tipo_periodo | VARCHAR | 0.0 | 6 |  |

### dim_unidade_habitacional.csv

18 linhas. 28 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| unidade_id | BIGINT | 0.0 | 18 |  |
| numero_unidade | BIGINT | 0.0 | 18 |  |
| nome_unidade | VARCHAR | 0.0 | 2 |  |
| tipo_unidade | VARCHAR | 0.0 | 4 |  |
| categoria | VARCHAR | 0.0 | 3 |  |
| capacidade_adultos | BIGINT | 0.0 | 2 |  |
| capacidade_criancas | BIGINT | 0.0 | 3 |  |
| capacidade_total | BIGINT | 0.0 | 4 |  |
| metragem_m2 | BIGINT | 0.0 | 5 |  |
| numero_camas_casal | BIGINT | 0.0 | 1 |  |
| numero_camas_solteiro | BIGINT | 0.0 | 5 |  |
| tem_varanda | VARCHAR | 0.0 | 1 |  |
| tem_vista_mar | VARCHAR | 0.0 | 1 |  |
| tem_banheira | VARCHAR | 0.0 | 2 |  |
| tem_frigobar | VARCHAR | 0.0 | 1 |  |
| tem_ar_condicionado | VARCHAR | 0.0 | 2 |  |
| tem_tv | VARCHAR | 0.0 | 1 |  |
| tem_cofre | VARCHAR | 0.0 | 1 |  |
| tem_acessibilidade | VARCHAR | 0.0 | 2 |  |
| permite_pet | VARCHAR | 0.0 | 1 |  |
| permite_fumante | VARCHAR | 0.0 | 1 |  |
| andar | VARCHAR | 0.0 | 3 |  |
| bloco | BIGINT | 0.0 | 4 |  |
| valor_diaria_base | BIGINT | 0.0 | 3 |  |
| status_unidade | VARCHAR | 0.0 | 2 |  |
| data_ultima_reforma | DATE | 94.4 | 1 | 2012-06-15 a 2012-06-15 |
| data_cadastro | DATE | 0.0 | 5 | 2000-01-01 a 2015-01-20 |
| ativo | VARCHAR | 0.0 | 1 |  |

### fato_consumo_produto.csv

3.702 linhas. 23 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| consumo_produto_id | BIGINT | 0.0 | 3702 |  |
| reserva_id | BIGINT | 0.0 | 1372 |  |
| produto_sk | BIGINT | 0.0 | 108 |  |
| data_consumo_id | BIGINT | 0.0 | 1280 |  |
| unidade_id | BIGINT | 0.0 | 18 |  |
| funcionario_lancamento_id | BIGINT | 0.0 | 8 |  |
| numero_comanda | VARCHAR | 0.0 | 3702 |  |
| local_consumo | VARCHAR | 0.0 | 3 |  |
| quantidade | BIGINT | 0.0 | 3 |  |
| valor_unitario_custo | DOUBLE | 0.0 | 92 |  |
| valor_unitario_venda | DOUBLE | 0.0 | 103 |  |
| valor_total_custo | DOUBLE | 0.0 | 221 |  |
| valor_total_venda | DOUBLE | 0.0 | 281 |  |
| percentual_desconto | DOUBLE | 0.0 | 67 |  |
| valor_desconto | DOUBLE | 0.0 | 48 |  |
| valor_final | DOUBLE | 0.0 | 340 |  |
| margem_bruta | DOUBLE | 0.0 | 312 |  |
| data_hora_consumo | TIMESTAMP | 0.0 | 3493 | 2006-11-03 a 2017-11-03 |
| foi_estornado | BOOLEAN | 0.0 | 2 |  |
| data_estorno | VARCHAR | 0.0 | 83 |  |
| motivo_estorno | VARCHAR | 0.0 | 2 |  |
| observacoes | VARCHAR | 0.0 | 1 |  |
| data_lancamento | TIMESTAMP | 0.0 | 3493 | 2006-11-03 a 2017-11-03 |

### fato_ocupacao_diaria.csv

74.511 linhas. 8 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| ocupacao_id | BIGINT | 0.0 | 74511 |  |
| data_id | BIGINT | 0.0 | 4383 |  |
| unidade_id | BIGINT | 0.0 | 17 |  |
| status_dia | VARCHAR | 0.0 | 4 |  |
| valor_diaria_praticada | DOUBLE | 0.0 | 608 |  |
| reserva_id | VARCHAR | 0.0 | 3629 |  |
| e_ocupacao_real | BOOLEAN | 0.0 | 2 |  |
| data_snapshot | TIMESTAMP | 0.0 | 17 | 2026-06-01 a 2026-06-01 |

### fato_pagamento.csv

6.183 linhas. 15 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| pagamento_id | BIGINT | 0.0 | 6183 |  |
| reserva_id | BIGINT | 0.0 | 5758 |  |
| forma_pagamento_id | BIGINT | 0.0 | 20 |  |
| data_pagamento_id | BIGINT | 0.0 | 2182 |  |
| funcionario_id | BIGINT | 0.0 | 10 |  |
| valor_pagamento | DOUBLE | 0.0 | 4011 |  |
| numero_parcelas | BIGINT | 0.0 | 5 |  |
| numero_parcela_atual | BIGINT | 0.0 | 1 |  |
| valor_taxa | DOUBLE | 0.0 | 1347 |  |
| valor_liquido | DOUBLE | 0.0 | 4650 |  |
| data_hora_pagamento | TIMESTAMP | 0.0 | 5323 | 2006-11-04 a 2017-11-05 |
| comprovante | VARCHAR | 0.0 | 6183 |  |
| numero_autorizacao | VARCHAR | 0.0 | 760 |  |
| status_pagamento | VARCHAR | 0.0 | 4 |  |
| observacoes | VARCHAR | 0.0 | 3 |  |

### fato_reserva.csv

5.767 linhas. 35 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| reserva_id | BIGINT | 0.0 | 5767 |  |
| hospede_id | BIGINT | 0.0 | 4481 |  |
| unidade_id | BIGINT | 0.0 | 18 |  |
| data_checkin_id | BIGINT | 0.0 | 2117 |  |
| data_checkout_id | BIGINT | 0.0 | 2064 |  |
| data_reserva_id | BIGINT | 0.0 | 2503 |  |
| canal_venda_id | BIGINT | 0.0 | 20 |  |
| funcionario_checkin_id | BIGINT | 0.0 | 10 |  |
| funcionario_checkout_id | BIGINT | 0.0 | 10 |  |
| numero_reserva | VARCHAR | 0.0 | 5759 |  |
| codigo_confirmacao | VARCHAR | 0.0 | 5765 |  |
| numero_adultos | BIGINT | 0.0 | 6 |  |
| numero_criancas | BIGINT | 0.0 | 2 |  |
| numero_noites | BIGINT | 0.0 | 27 |  |
| status_reserva | VARCHAR | 0.0 | 1 |  |
| tipo_reserva | VARCHAR | 0.0 | 4 |  |
| valor_diaria_cobrada | DOUBLE | 0.0 | 722 |  |
| valor_total_diarias | DOUBLE | 0.0 | 913 |  |
| valor_servicos_adicionais | DOUBLE | 0.0 | 312 |  |
| valor_descontos | DOUBLE | 0.0 | 847 |  |
| valor_taxas | DOUBLE | 0.0 | 1455 |  |
| valor_total_reserva | DOUBLE | 0.0 | 3272 |  |
| valor_pago | DOUBLE | 0.0 | 3272 |  |
| valor_pendente | BIGINT | 0.0 | 1 |  |
| taxa_ocupacao_gerada | DOUBLE | 0.0 | 12 |  |
| data_hora_checkin | VARCHAR | 0.0 | 5188 |  |
| data_hora_checkout | VARCHAR | 0.0 | 4912 |  |
| data_hora_reserva | VARCHAR | 0.0 | 5378 |  |
| data_cancelamento | VARCHAR | 0.0 | 1 |  |
| observacoes | VARCHAR | 0.0 | 1 |  |
| motivo_cancelamento | VARCHAR | 0.0 | 1 |  |
| data_criacao | VARCHAR | 0.0 | 5378 |  |
| data_atualizacao | VARCHAR | 0.0 | 4912 |  |
| antecedencia_reserva | BIGINT | 0.0 | 167 |  |
| segmento_estadia | VARCHAR | 0.0 | 4 |  |

### fato_servico_consumido.csv

4.850 linhas. 13 colunas

| coluna | tipo | % nulos | distintos | intervalo (datas) |
|---|---|---:|---:|---|
| consumo_id | BIGINT | 0.0 | 4850 |  |
| reserva_id | BIGINT | 0.0 | 3363 |  |
| servico_id | BIGINT | 0.0 | 6 |  |
| data_consumo_id | BIGINT | 0.0 | 1654 |  |
| funcionario_lancamento_id | BIGINT | 0.0 | 10 |  |
| quantidade | BIGINT | 0.0 | 40 |  |
| valor_unitario | DOUBLE | 0.0 | 6 |  |
| valor_total | DOUBLE | 0.0 | 48 |  |
| valor_desconto | DOUBLE | 0.0 | 232 |  |
| valor_final | DOUBLE | 0.0 | 285 |  |
| data_hora_consumo | TIMESTAMP | 0.0 | 4595 | 2006-11-03 a 2017-11-02 |
| observacoes | VARCHAR | 0.0 | 1 |  |
| data_lancamento | TIMESTAMP | 0.0 | 4595 | 2006-11-03 a 2017-11-02 |

-- Células reais das abas individuais. Séries físicas (kWh, m3, kWh/dia) e em R$.
select
    serie,
    conta_codigo,
    centro_custo,
    coalesce(nullif(fornecedor, ''), 'desconhecido') as fornecedor,
    unidade,
    cast(mes_conta as date) as mes_conta,
    cast(valor as decimal(14, 2)) as valor,
    fonte_celula,
    origem_dado,
    nullif(flag_qualidade, '') as flag_qualidade
from {{ source('raw', 'despesa_celula') }}

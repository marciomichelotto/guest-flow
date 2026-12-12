-- Índices mensais em formato longo: IPCA e salário mínimo (externos, reais) e
-- tarifas implícitas (R$ ÷ quantidade das contas, derivadas).
select indice, mes, valor, fonte, origem_dado from {{ ref('stg_indice') }}
union all
select 'tarifa_energia_pousada_rs_kwh', mes, tarifa_energia_pousada,
       'derivado: R$/kWh da conta do mês seguinte (' || tarifa_energia_pousada_origem || ')', 'derivado'
from {{ ref('int_mes') }} where tarifa_energia_pousada is not null
union all
select 'tarifa_agua_rs_m3', mes, tarifa_agua,
       'derivado: R$/m3 da conta do mês seguinte (' || tarifa_agua_origem || ')', 'derivado'
from {{ ref('int_mes') }} where tarifa_agua is not null

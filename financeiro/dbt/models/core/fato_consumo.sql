-- Grão: centro de custo x medida x mês da conta. Só séries físicas reais (kWh, m3).
-- dias_ciclo = kWh ÷ consumo médio/dia informado na conta (único indício do ciclo de leitura).
with q as (
    select * from {{ ref('stg_despesa_celula') }} where unidade in ('kWh', 'm3')
),
dia as (
    select centro_custo, mes_conta, valor as kwh_dia
    from {{ ref('stg_despesa_celula') }} where unidade = 'kWh/dia'
),
rs as (
    select centro_custo, conta_codigo, mes_conta, valor as valor_rs
    from {{ ref('stg_despesa_celula') }} where unidade = 'R$'
)
select
    cc.centro_custo_sk,
    q.centro_custo,
    lower(q.unidade) as medida,
    q.mes_conta,
    cast(q.mes_conta - interval 1 month as date) as mes_competencia,
    q.valor as quantidade,
    round(q.valor / nullif(d.kwh_dia, 0), 2) as dias_ciclo,
    r.valor_rs,
    q.origem_dado,
    q.flag_qualidade,
    q.fonte_celula
from q
join {{ ref('dim_centro_custo') }} cc on cc.centro_custo = q.centro_custo
left join dia d on d.centro_custo = q.centro_custo and d.mes_conta = q.mes_conta and q.unidade = 'kWh'
left join rs r on r.centro_custo = q.centro_custo and r.conta_codigo = q.conta_codigo and r.mes_conta = q.mes_conta
where q.origem_dado = 'real'

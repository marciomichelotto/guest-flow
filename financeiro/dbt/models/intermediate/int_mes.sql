-- Calendário mensal da camada financeira com índices e tarifas implícitas.
-- tarifa_* = R$ ÷ quantidade da MESMA conta real. Para a competência m usa-se a
-- conta de m+1 (a conta mede o mês anterior — achado da Fase 2). Sem conta real:
-- mediana do ano da conta; sem nenhuma no ano: mediana do ano real mais próximo.
with recursive meses as (
    select cast('{{ var("janela_inicio") }}' as date) as mes
    union all
    select cast(mes + interval 1 month as date) from meses
    where mes < cast('{{ var("janela_fim") }}' as date)
),
idx as (
    select mes,
           max(valor) filter (where indice = 'ipca') as ipca,
           max(valor) filter (where indice = 'salario_minimo') as salario_minimo
    from {{ ref('stg_indice') }} group by mes
),
base_ipca as (
    select ipca as ipca_base from idx where mes = cast('{{ var("mes_base_deflacao") }}' as date)
),
tarifa_conta as (   -- R$/unidade nas contas reais, por série física
    select q.centro_custo, q.unidade as medida, q.mes_conta,
           r.valor / nullif(q.valor, 0) as tarifa
    from {{ ref('stg_despesa_celula') }} q
    join {{ ref('stg_despesa_celula') }} r
      on r.mes_conta = q.mes_conta and r.centro_custo = q.centro_custo
     and r.conta_codigo = q.conta_codigo and r.unidade = 'R$'
    where q.unidade in ('kWh', 'm3') and q.flag_qualidade is distinct from 'fora_da_operacao'
),
mediana_ano as (
    select centro_custo, medida, year(mes_conta) as ano, median(tarifa) as tarifa_mediana
    from tarifa_conta group by 1, 2, 3
),
series as (
    select * from (values ('pousada', 'kWh'), ('kitinetes', 'kWh'), ('pousada', 'm3')) as s(centro_custo, medida)
),
grade as (
    select m.mes, s.centro_custo, s.medida, cast(m.mes + interval 1 month as date) as mes_conta_ref
    from meses m cross join series s
),
tarifa_mes as (
    select g.mes, g.centro_custo, g.medida,
           coalesce(t.tarifa, ma.tarifa_mediana,
                    (select a.tarifa_mediana from mediana_ano a
                     where a.centro_custo = g.centro_custo and a.medida = g.medida
                     order by abs(a.ano - year(g.mes_conta_ref)), a.ano desc limit 1)) as tarifa,
           case when t.tarifa is not null then 'real_conta_seguinte'
                when ma.tarifa_mediana is not null then 'mediana_do_ano'
                else 'ano_mais_proximo' end as tarifa_origem
    from grade g
    left join tarifa_conta t
      on t.mes_conta = g.mes_conta_ref and t.centro_custo = g.centro_custo and t.medida = g.medida
    left join mediana_ano ma
      on ma.ano = year(g.mes_conta_ref) and ma.centro_custo = g.centro_custo and ma.medida = g.medida
)
select
    m.mes,
    year(m.mes) as ano,
    month(m.mes) as mes_num,
    case when month(m.mes) in (12, 1, 2) then 'alta'
         when month(m.mes) in (3, 7, 11) then 'media' else 'baixa' end as fase_temporada,
    month(m.mes) in (12, 1, 2, 3) as mes_verao,
    i.ipca,
    i.salario_minimo,
    b.ipca_base / i.ipca as fator_correcao_base,      -- multiplica R$ do mês → R$ do mês-base
    max(t.tarifa) filter (where t.centro_custo = 'pousada' and t.medida = 'kWh') as tarifa_energia_pousada,
    max(t.tarifa_origem) filter (where t.centro_custo = 'pousada' and t.medida = 'kWh') as tarifa_energia_pousada_origem,
    max(t.tarifa) filter (where t.centro_custo = 'kitinetes' and t.medida = 'kWh') as tarifa_energia_kit,
    max(t.tarifa) filter (where t.centro_custo = 'pousada' and t.medida = 'm3') as tarifa_agua,
    max(t.tarifa_origem) filter (where t.centro_custo = 'pousada' and t.medida = 'm3') as tarifa_agua_origem
from meses m
left join idx i on i.mes = m.mes
cross join base_ipca b
left join tarifa_mes t on t.mes = m.mes
group by all

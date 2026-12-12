-- Grão: mês de competência x cenário. CENÁRIO, não achado: combina conta real,
-- preenchimento da planilha, parâmetros e a divisão fixo/variável da Fase 2.
--
-- Energia e água: o custo total é o da conta (real ou preenchida). A parte variável
-- é parâmetro (kWh/diária, m3/pax-noite) x direcionador real x tarifa implícita;
-- a parte fixa é o resto da conta. No mês isolado o resto pode ficar negativo
-- (a conta mede ~1,5 mês); use o mart anual para conclusões.
with custo as (
    select v.mes_competencia as mes, v.cenario, v.conta_codigo, v.origem_dado, v.valor_rs,
           case
               when v.conta_codigo in ('5.1.01', '5.1.02') then 'semivariavel_conta'
               when v.direcionador in ('mes', 'ano', 'mes_verao', 'quarto_disponivel_ano', 'folha') then 'fixo'
               when v.direcionador is not null then 'variavel'
               else c.comportamento
           end as comportamento
    from {{ ref('vw_custo_total') }} v
    join {{ ref('dim_conta') }} c using (conta_codigo)
),
agg as (
    select mes, cenario,
           sum(valor_rs) filter (where comportamento = 'variavel') as variavel_contas,
           sum(valor_rs) filter (where comportamento = 'fixo') as fixo_contas,
           sum(valor_rs) filter (where comportamento = 'semivariavel_conta') as energia_agua_contas,
           sum(valor_rs) as custo_total,
           sum(valor_rs) filter (where origem_dado = 'real') as custo_real,
           sum(valor_rs) filter (where origem_dado = 'derivado') as custo_derivado,
           sum(valor_rs) filter (where origem_dado = 'estimado') as custo_estimado
    from custo group by 1, 2
),
divisao as (
    select o.mes, p.cenario,
           sum(case
               when p.parametro = 'energia_kwh_por_diaria' and p.centro_custo = 'pousada'
                    then p.valor * o.diarias_pousada * o.tarifa_energia_pousada
               when p.parametro = 'energia_kwh_por_diaria' and p.centro_custo = 'kitinetes'
                    then p.valor * o.diarias_kit * o.tarifa_energia_kit
               when p.parametro = 'agua_m3_por_pax_noite'
                    then p.valor * o.pax_noite * o.tarifa_agua
           end) as energia_agua_variavel
    from {{ ref('int_operacao_mensal') }} o
    join {{ ref('dim_parametro_custo') }} p
      on p.tipo = 'divisao' and o.mes >= p.vigente_de and (p.vigente_ate is null or o.mes <= p.vigente_ate)
    group by 1, 2
)
select
    o.mes, o.ano, o.mes_num, o.fase_temporada, c.cenario,
    o.disponiveis, o.diarias_total, o.pax_noite, o.pct_noites_mapa,
    o.receita_hospedagem,
    coalesce(a.variavel_contas, 0) + coalesce(dv.energia_agua_variavel, 0) as custo_variavel,
    coalesce(a.fixo_contas, 0) + coalesce(a.energia_agua_contas, 0)
        - coalesce(dv.energia_agua_variavel, 0) as custo_fixo,
    o.receita_hospedagem - coalesce(a.variavel_contas, 0) - coalesce(dv.energia_agua_variavel, 0)
        as margem_contribuicao,
    coalesce(a.custo_total, 0) as custo_total,
    coalesce(a.custo_real, 0) as custo_real,
    coalesce(a.custo_derivado, 0) as custo_derivado,
    coalesce(a.custo_estimado, 0) as custo_estimado,
    o.fator_correcao_base
from {{ ref('int_operacao_mensal') }} o
cross join (select unnest(['baixo', 'base', 'alto']) as cenario) c
left join agg a on a.mes = o.mes and a.cenario = c.cenario
left join divisao dv on dv.mes = o.mes and dv.cenario = c.cenario
where o.mes <= cast('2017-07-01' as date)

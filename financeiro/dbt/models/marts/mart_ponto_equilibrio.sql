-- Grão: ano civil x cenário. Ponto de equilíbrio em diárias e em ocupação, com faixa
-- (três cenários). Valores em R$ de dez/2016 (var mes_base_deflacao).
-- ano_comparavel = 2009-2015: anos com despesa real na maior parte dos meses e
-- ocupação majoritariamente de mapa. Os demais saem para completar a série, marcados.
with m as (select * from {{ ref('mart_margem_contribuicao_mensal') }}),
pendentes as (
    select count(distinct parametro) as n, string_agg(distinct parametro, ', ') as lista
    from {{ ref('dim_parametro_custo') }} where status = 'pendente'
),
a as (
    select ano, cenario,
           count(*) as meses,
           sum(disponiveis) as disponiveis,
           sum(diarias_total) as diarias,
           sum(receita_hospedagem * fator_correcao_base) as receita,
           sum(custo_variavel * fator_correcao_base) as custo_variavel,
           sum(custo_fixo * fator_correcao_base) as custo_fixo,
           sum(custo_real * fator_correcao_base) as custo_real,
           sum(custo_total * fator_correcao_base) as custo_total
    from m group by 1, 2
)
select
    a.ano, a.cenario, a.meses,
    a.ano between 2009 and 2015 as ano_comparavel,
    a.disponiveis, a.diarias,
    round(100.0 * a.diarias / nullif(a.disponiveis, 0), 1) as ocupacao_real_pct,
    round(a.receita, 2) as receita,
    round(a.custo_variavel, 2) as custo_variavel,
    round(a.custo_fixo, 2) as custo_fixo,
    round(a.receita - a.custo_variavel, 2) as margem_contribuicao,
    round(100 * (a.receita - a.custo_variavel) / nullif(a.receita, 0), 1) as margem_contribuicao_pct,
    round((a.receita - a.custo_variavel) / nullif(a.diarias, 0), 2) as mc_por_diaria,
    round(a.custo_fixo / nullif((a.receita - a.custo_variavel) / nullif(a.diarias, 0), 0), 0)
        as diarias_equilibrio,
    round(100.0 * a.custo_fixo / nullif((a.receita - a.custo_variavel) / nullif(a.diarias, 0), 0)
          / nullif(a.disponiveis, 0), 1) as ocupacao_equilibrio_pct,
    round(a.receita - a.custo_variavel - a.custo_fixo, 2) as resultado_antes_impostos_renda,
    round(100.0 * a.custo_real / nullif(a.custo_total, 0), 1) as pct_custo_real,
    p.n as n_parametros_pendentes,
    p.lista as parametros_pendentes
from a cross join pendentes p
order by a.ano, case a.cenario when 'baixo' then 1 when 'base' then 2 else 3 end

-- Grão: conta x centro x mês de competência x cenário x método.
-- Três origens, nunca misturadas com conta real:
--   planilha_*               valores da aba Despesas que não são conta (cópia/média/extrapolação)
--   parametro_x_direcionador parâmetro (SCD2, cenário) x direcionador real do v2
--   regra_legal              Simples pela tabela do Anexo III, menos o já registrado
{% set fim_operacao = "cast('2017-07-01' as date)" %}

with planilha as (
    select
        p.conta_codigo, p.centro_custo,
        case when p.conta_codigo like '5.1.%' or p.conta_codigo in ('4.9.01', '5.2.04')
             then cast(p.mes_conta - interval 1 month as date) else p.mes_conta end as mes_competencia,
        c.cenario,
        cast(null as bigint) as parametro_sk,
        cast(null as varchar) as direcionador,
        cast(null as double) as qtd_direcionador,
        cast(null as double) as valor_unitario,
        p.valor as valor_rs,
        p.metodo,
        p.origem_dado,
        p.flag_qualidade,
        p.fonte_celula as fonte
    from {{ ref('stg_despesa_preenchida') }} p
    cross join (select unnest(['baixo', 'base', 'alto']) as cenario) c
    where p.unidade = 'R$'
      -- preenchimento só vale para mês SEM conta real da mesma série
      -- (jan-fev/2016: a planilha copiou 2015 por cima de linhas telefônicas com conta real)
      and not exists (
          select 1 from {{ ref('stg_despesa_celula') }} r
          where r.mes_conta = p.mes_conta and r.unidade = 'R$'
            and (case when r.serie like 'telefone_%' then 'telefone_rs' else r.serie end) = p.serie)
),
parametro as (
    select
        pr.conta_codigo, pr.centro_custo, d.mes as mes_competencia, pr.cenario,
        pr.parametro_sk, pr.direcionador, d.qtd as qtd_direcionador,
        -- '%' = fração do direcionador; R$ corrigido pelo IPCA do mês de preço até o mês de competência
        case when left(pr.unidade, 1) = '%' then pr.valor / 100
             else pr.valor * coalesce(m.ipca / mp.ipca, 1) end as valor_unitario,
        null as valor_rs,
        'parametro_x_direcionador' as metodo,
        pr.origem_dado,
        cast(null as varchar) as flag_qualidade,
        pr.parametro || ' (' || pr.fonte || ')' as fonte
    from {{ ref('dim_parametro_custo') }} pr
    join {{ ref('int_direcionador_mensal') }} d
      on d.direcionador = pr.direcionador and d.centro_custo = pr.centro_custo
     and d.mes >= pr.vigente_de and (pr.vigente_ate is null or d.mes <= pr.vigente_ate)
    join {{ ref('int_mes') }} m on m.mes = d.mes
    left join {{ ref('int_mes') }} mp on mp.mes = pr.preco_de
    where pr.tipo = 'custo' and pr.status = 'informado' and d.mes <= {{ fim_operacao }}
),
receita as (
    select mes, receita_hospedagem,
           sum(receita_hospedagem) over (order by mes rows between 12 preceding and 1 preceding) as rbt12_bruta,
           count(*) over (order by mes rows between 12 preceding and 1 preceding) as meses_hist
    from {{ ref('int_operacao_mensal') }}
),
simples_registrado as (   -- real + preenchido, por competência
    select mes_competencia, sum(valor_rs) as valor
    from {{ ref('fato_despesa_real') }} where conta_codigo = '4.9.01' group by 1
    union all
    select mes_competencia, sum(valor_rs) from planilha
    where conta_codigo = '4.9.01' and cenario = 'base' group by 1
),
simples as (
    select
        '4.9.02' as conta_codigo, 'pousada' as centro_custo, r.mes as mes_competencia, c.cenario,
        cast(null as bigint) as parametro_sk, 'receita' as direcionador,
        r.receita_hospedagem as qtd_direcionador,
        f.aliquota_pct / 100 as valor_unitario,
        round(r.receita_hospedagem * f.aliquota_pct / 100 - coalesce(sr.valor, 0), 2) as valor_rs,
        'regra_legal' as metodo,
        'derivado' as origem_dado,
        case when not f.conferido then 'tabela_nao_conferida' end as flag_qualidade,
        'Anexo III: ' || f.aliquota_pct || '% sobre RBT12 de ' ||
            round(r.rbt12_bruta * 12.0 / nullif(r.meses_hist, 0), 0) || ' menos o registrado' as fonte
    from receita r
    join {{ ref('simples_faixas') }} f
      on r.mes between cast(f.vigente_de as date) and cast(f.vigente_ate as date)
     and coalesce(r.rbt12_bruta * 12.0 / nullif(r.meses_hist, 0), r.receita_hospedagem * 12)
         between f.rbt12_de and f.rbt12_ate
    left join (select mes_competencia, sum(valor) as valor from simples_registrado group by 1) sr
      on sr.mes_competencia = r.mes
    cross join (select unnest(['base', 'alto']) as cenario) c   -- cenário baixo = só o registrado
    where r.mes <= {{ fim_operacao }}
)
select conta_codigo, centro_custo, mes_competencia, cenario, parametro_sk, direcionador,
       qtd_direcionador, valor_unitario,
       coalesce(valor_rs, round(qtd_direcionador * valor_unitario, 2)) as valor_rs,
       metodo, origem_dado, flag_qualidade, fonte
from (
    select * from planilha
    union all select * from parametro
    union all select * from simples
)

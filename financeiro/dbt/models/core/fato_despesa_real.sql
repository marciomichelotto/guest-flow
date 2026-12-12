-- Grão: conta x centro de custo x fornecedor x mês da conta. SÓ origem_dado = 'real'.
-- Competência: utilidades medem o mês anterior (achado da Fase 2, defasagem_1m);
-- Simples e INSS são recolhidos no mês seguinte ao fato gerador (vencimento legal).
select
    row_number() over (order by d.conta_codigo, d.centro_custo, d.fornecedor, d.mes_conta) as despesa_sk,
    c.conta_sk,
    d.conta_codigo,
    cc.centro_custo_sk,
    d.centro_custo,
    f.fornecedor_sk,
    d.serie,
    d.mes_conta,
    case when d.conta_codigo like '5.1.%' or d.conta_codigo in ('4.9.01', '5.2.04')
         then cast(d.mes_conta - interval 1 month as date) else d.mes_conta end as mes_competencia,
    case when d.conta_codigo like '5.1.%' then 'defasagem_1m'
         when d.conta_codigo in ('4.9.01', '5.2.04') then 'recolhimento_mes_seguinte'
         else 'mesmo_mes' end as regra_competencia,
    d.valor as valor_rs,
    d.origem_dado,
    d.flag_qualidade,
    d.fonte_celula,
    current_timestamp as carregado_em
from {{ ref('stg_despesa_celula') }} d
join {{ ref('dim_conta') }} c on c.conta_codigo = d.conta_codigo
join {{ ref('dim_centro_custo') }} cc on cc.centro_custo = d.centro_custo
join {{ ref('dim_fornecedor') }} f on f.fornecedor = d.fornecedor
where d.unidade = 'R$' and d.origem_dado = 'real'

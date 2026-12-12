-- Utilidades: competência = mês da conta - 1 (achado da Fase 2).
select conta_codigo, mes_conta, mes_competencia from {{ ref('fato_despesa_real') }}
where conta_codigo like '5.1.%' and mes_competencia <> cast(mes_conta - interval 1 month as date)
union all
select medida, mes_conta, mes_competencia from {{ ref('fato_consumo') }}
where mes_competencia <> cast(mes_conta - interval 1 month as date)

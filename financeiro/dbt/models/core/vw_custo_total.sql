{{ config(materialized='view') }}
-- Custo total por cenário, SEMPRE com a origem visível. Conta real entra igual nos três cenários.
select d.conta_codigo, d.centro_custo, d.mes_competencia, c.cenario,
       d.valor_rs, d.origem_dado, d.flag_qualidade, 'conta_real' as metodo,
       cast(null as varchar) as direcionador, d.fonte_celula as fonte
from {{ ref('fato_despesa_real') }} d
cross join (select unnest(['baixo', 'base', 'alto']) as cenario) c
union all
select conta_codigo, centro_custo, mes_competencia, cenario,
       valor_rs, origem_dado, flag_qualidade, metodo, direcionador, fonte
from {{ ref('fato_custo_estimado') }}

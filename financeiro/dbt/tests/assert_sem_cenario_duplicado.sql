-- A view de custo não duplica: chave conta x centro x competência x cenário x método x fonte única.
select conta_codigo, centro_custo, mes_competencia, cenario, metodo, fonte, count(*) n
from {{ ref('vw_custo_total') }}
group by all having count(*) > 1

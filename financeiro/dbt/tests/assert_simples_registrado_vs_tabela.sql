{{ config(severity='warn') }}
-- Documenta a lacuna da Fase 3 §4: anos em que o Simples registrado é < 50% da tabela.
select year(mes_competencia) as ano, sum(qtd_direcionador * valor_unitario) as teorico,
       sum(qtd_direcionador * valor_unitario) - sum(valor_rs) as registrado
from {{ ref('fato_custo_estimado') }}
where conta_codigo = '4.9.02' and cenario = 'base' and year(mes_competencia) between 2009 and 2015
group by 1
having sum(qtd_direcionador * valor_unitario) - sum(valor_rs) < 0.5 * sum(qtd_direcionador * valor_unitario)

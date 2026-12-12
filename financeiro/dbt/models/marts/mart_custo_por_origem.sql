-- Painel de honestidade: quanto do custo de cada ano é conta real, derivado ou estimado
-- (cenário base, R$ de dez/2016).
select year(v.mes_competencia) as ano, v.conta_codigo, c.nome as conta, v.origem_dado, v.metodo,
       round(sum(v.valor_rs * m.fator_correcao_base), 2) as valor_rs_base,
       count(*) as linhas
from {{ ref('vw_custo_total') }} v
join {{ ref('dim_conta') }} c using (conta_codigo)
join {{ ref('int_mes') }} m on m.mes = v.mes_competencia
where v.cenario = 'base'
group by all

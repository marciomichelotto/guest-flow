-- Custo por parâmetro sempre tem direcionador real do v2.
select * from {{ ref('fato_custo_estimado') }}
where metodo = 'parametro_x_direcionador' and (direcionador is null or qtd_direcionador is null)

-- Todo parâmetro informado tem os três cenários e baixo <= base <= alto;
-- valor em R$ exige o mês de preço (para a correção pelo IPCA).
with p as (
    select parametro, centro_custo, vigente_de,
           count(*) filter (where status = 'informado') as n_inf,
           max(valor) filter (where cenario = 'baixo') as b,
           max(valor) filter (where cenario = 'base') as m,
           max(valor) filter (where cenario = 'alto') as a,
           bool_or(status = 'informado' and left(unidade, 2) = 'R$' and preco_de is null) as sem_preco
    from {{ ref('dim_parametro_custo') }} group by 1, 2, 3
)
select * from p
where (n_inf > 0 and n_inf <> 3) or b > m or m > a or sem_preco

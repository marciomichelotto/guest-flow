-- Toda célula real em R$ do extrato chega ao fato (mesma contagem e soma por série).
select s.serie, s.n, f.n as n_fato, s.v, f.v as v_fato
from (select serie, count(*) n, sum(valor) v from {{ ref('stg_despesa_celula') }}
      where unidade = 'R$' group by 1) s
left join (select serie, count(*) n, sum(valor_rs) v from {{ ref('fato_despesa_real') }} group by 1) f
  using (serie)
where f.n is distinct from s.n or abs(s.v - f.v) > 0.01

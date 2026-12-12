-- Cada célula da aba Despesas = soma das células reais da mesma série/mês
-- (telefone = soma das linhas) + o valor preenchido. Nada se perde nem se inventa.
with real as (
    select case when serie like 'telefone_%' then 'telefone_rs' else serie end as serie,
           mes_conta, sum(valor) as v
    from {{ ref('stg_despesa_celula') }} group by 1, 2
),
pre as (select serie, mes_conta, sum(valor) as v from {{ ref('stg_despesa_preenchida') }} group by 1, 2)
select c.serie, c.mes_conta, c.valor, r.v as real, p.v as preenchido
from {{ ref('stg_despesas_consolidado') }} c
left join real r using (serie, mes_conta)
left join pre p using (serie, mes_conta)
where abs(c.valor - coalesce(r.v, 0) - coalesce(p.v, 0)) > 0.01
  -- exceções documentadas (erros da própria planilha), ver seeds/excecoes_reconciliacao.csv
  and not exists (select 1 from {{ ref('excecoes_reconciliacao') }} e
                  where e.serie = c.serie and cast(e.mes_conta as date) = c.mes_conta)

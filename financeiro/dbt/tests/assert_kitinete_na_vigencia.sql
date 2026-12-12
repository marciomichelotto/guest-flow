{{ config(severity='warn') }}
-- Custo de kitinete fora de abr/2010-mar/2013 só com flag explicando.
select * from {{ ref('fato_despesa_real') }}
where centro_custo = 'kitinetes'
  and (mes_competencia < date '2010-04-01' or mes_competencia > date '2013-03-31')
  and flag_qualidade is distinct from 'fora_da_operacao'

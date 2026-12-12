select a.parametro, a.centro_custo, a.cenario, a.vigente_de, b.vigente_de as sobreposto
from {{ ref('dim_parametro_custo') }} a
join {{ ref('dim_parametro_custo') }} b
  on a.parametro = b.parametro and a.centro_custo = b.centro_custo and a.cenario = b.cenario
 and a.parametro_sk < b.parametro_sk
 and b.vigente_de <= coalesce(a.vigente_ate, date '9999-12-31')
 and a.vigente_de <= coalesce(b.vigente_ate, date '9999-12-31')

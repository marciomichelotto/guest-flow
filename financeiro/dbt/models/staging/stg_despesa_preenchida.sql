-- Valores da aba Despesas que NÃO vieram de conta: cópia de outro ano, média ou
-- extrapolação. Nunca entram como real; vão para fato_custo_estimado.
select
    serie,
    conta_codigo,
    centro_custo,
    unidade,
    cast(mes_conta as date) as mes_conta,
    cast(valor as decimal(14, 2)) as valor,
    fonte_celula,
    origem_dado,
    nullif(flag_qualidade, '') as flag_qualidade,
    metodo,
    regra
from {{ source('raw', 'despesa_preenchida') }}

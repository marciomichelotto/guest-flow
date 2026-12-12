select serie, cast(mes_conta as date) as mes_conta, cast(valor as decimal(14, 2)) as valor, fonte_celula
from {{ source('raw', 'despesas_consolidado') }}

select indice, cast(mes as date) as mes, cast(valor as double) as valor, fonte, origem_dado
from {{ source('raw', 'indice') }}

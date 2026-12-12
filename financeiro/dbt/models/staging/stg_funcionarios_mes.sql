select cast(mes_conta as date) as mes, cast(n_pessoas_citadas as integer) as n_pessoas_citadas, cast(tem_rescisao as boolean) as tem_rescisao, fonte_celula
from {{ source('raw', 'funcionarios_mes') }}

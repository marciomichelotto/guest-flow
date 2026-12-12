-- Parâmetros de custo em SCD2 (vigente_de / vigente_ate) e três cenários.
-- valor NULL = parâmetro ainda não informado pelo proprietário (status 'pendente').
select
    row_number() over (order by parametro, centro_custo, vigente_de, cenario) as parametro_sk,
    parametro, conta_codigo, centro_custo, tipo, cenario,
    cast(valor as double) as valor,
    unidade, direcionador,
    cast(preco_de as date) as preco_de,
    cast(vigente_de as date) as vigente_de,
    cast(vigente_ate as date) as vigente_ate,
    origem_dado, fonte, observacao,
    case when valor is null then 'pendente' else 'informado' end as status
from {{ ref('parametros_custo') }}

-- Grão: reserva (todas as do v2). Meio e canal vêm da coluna Banco (real);
-- a divisão de caixa segue a política informada pelo proprietário (derivado):
-- com reserva antecipada, 50% de sinal na data da reserva e o saldo no check-in;
-- walk-in ou pagamento na chegada, 100% no check-in.
with r as (select * from {{ source('v2', 'stg_fato_reserva') }}),
p as (select * from {{ ref('stg_reserva_pagamento') }})
select
    r.reserva,
    p.codigo_bruto,
    p.meio_pagamento,
    p.canal,
    r.valor_total,
    r.check_in,
    coalesce(p.data_reserva_planilha, r.data_reserva) as data_reserva,
    case
        when coalesce(p.pago_na_chegada, false) and p.valor_sinal_planilha is null then 'tudo_na_chegada'
        when coalesce(p.data_reserva_planilha, r.data_reserva) is null then 'tudo_na_chegada'
        when coalesce(p.data_reserva_planilha, r.data_reserva) >= r.check_in then 'tudo_na_chegada'
        else 'sinal_e_saldo'
    end as regra_caixa,
    p.valor_sinal_planilha
from r left join p using (reserva)

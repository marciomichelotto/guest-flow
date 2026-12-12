-- Grão: reserva x parcela (sinal / saldo). Base de caixa x competência.
with f as (select * from {{ ref('fato_reserva_pagamento') }})
select reserva, 'sinal' as parcela, data_reserva as data_caixa,
       coalesce(valor_sinal_planilha, round(valor_total * 0.5, 2)) as valor_rs,
       case when valor_sinal_planilha is not null then 'real' else 'derivado' end as origem_dado,
       case when valor_sinal_planilha is not null then 'valor/reserva da planilha'
            else 'política: 50% na reserva' end as regra
from f where regra_caixa = 'sinal_e_saldo' and valor_total is not null
union all
select reserva, 'saldo', check_in,
       valor_total - case when regra_caixa = 'sinal_e_saldo'
                          then coalesce(valor_sinal_planilha, round(valor_total * 0.5, 2)) else 0 end,
       'derivado', case when regra_caixa = 'sinal_e_saldo' then 'restante no check-in' else 'tudo no check-in' end
from f where valor_total is not null

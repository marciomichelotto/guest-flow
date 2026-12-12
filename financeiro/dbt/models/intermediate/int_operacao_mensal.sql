-- Direcionadores reais por mês de competência, todos do guest-flow-v2 (só leitura).
-- pax_noite = pax_total da reserva em cada noite em que ela estava na casa (como na Fase 2).
with noites as (
    select n.reserva, n.quarto, n.data_noite, n.valor_noite,
           cast(date_trunc('month', n.data_noite) as date) as mes,
           n.quarto like 'K%' as kit
    from {{ source('v2_int', 'int_noites_completo') }} n
),
pag as (select reserva, meio_pagamento, canal from {{ ref('stg_reserva_pagamento') }}),
por_mes as (
    select n.mes,
           count(*) filter (where not n.kit) as diarias_pousada,
           count(*) filter (where n.kit) as diarias_kit,
           count(*) as diarias_total,
           sum(n.valor_noite) as receita_hospedagem,
           sum(n.valor_noite) filter (where p.meio_pagamento = 'cartao_credito') as receita_cartao_credito,
           sum(n.valor_noite) filter (where p.meio_pagamento = 'cartao_debito') as receita_cartao_debito,
           sum(n.valor_noite) filter (where p.canal = 'booking') as receita_canal_booking,
           sum(n.valor_noite) filter (where p.canal = 'decolar') as receita_canal_decolar,
           sum(n.valor_noite) filter (where p.canal = 'hotel_urbano') as receita_canal_hotel_urbano,
           sum(n.valor_noite) filter (where p.canal = 'trend') as receita_canal_trend,
           count(*) filter (where p.meio_pagamento is null) as diarias_sem_codigo_pagamento
    from noites n left join pag p using (reserva)
    group by 1
),
pax as (
    select r.mes, sum(f.pax_total) as pax_noite,
           count(*) filter (where f.pax_total is null) as reserva_noites_sem_pax
    from (select distinct reserva, data_noite, mes from noites) r
    join {{ source('v2', 'stg_fato_reserva') }} f using (reserva)
    group by 1
),
inv as (
    select cast(ano || '-' || lpad(cast(mes as varchar), 2, '0') || '-01' as date) as mes,
           count(distinct quarto) as quartos,
           count(distinct quarto) filter (where quarto like 'K%') as quartos_kit
    from {{ source('v2', 'stg_inventario_mensal') }} group by 1
),
mapa as (
    select ano, mes as mes_num, room_nights_vendidos, disponiveis
    from {{ source('v2_marts', 'mart_ocupacao_mensal') }}
),
origem as (   -- % das noites que vieram do mapa (fonte de alta confiabilidade)
    select cast(date_trunc('month', data_noite) as date) as mes, count(*) as noites_mapa
    from {{ source('v2_int', 'int_noites_mapa') }} group by 1
)
select
    m.mes, m.ano, m.mes_num, m.fase_temporada, m.mes_verao,
    coalesce(i.quartos, 0) as quartos,
    coalesce(i.quartos_kit, 0) as quartos_kit,
    mp.disponiveis,
    coalesce(p.diarias_pousada, 0) as diarias_pousada,
    coalesce(p.diarias_kit, 0) as diarias_kit,
    coalesce(p.diarias_total, 0) as diarias_total,
    coalesce(x.pax_noite, 0) as pax_noite,
    x.reserva_noites_sem_pax,
    coalesce(p.receita_hospedagem, 0) as receita_hospedagem,
    coalesce(p.receita_cartao_credito, 0) as receita_cartao_credito,
    coalesce(p.receita_cartao_debito, 0) as receita_cartao_debito,
    coalesce(p.receita_canal_booking, 0) as receita_canal_booking,
    coalesce(p.receita_canal_decolar, 0) as receita_canal_decolar,
    coalesce(p.receita_canal_hotel_urbano, 0) as receita_canal_hotel_urbano,
    coalesce(p.receita_canal_trend, 0) as receita_canal_trend,
    p.diarias_sem_codigo_pagamento,
    o.noites_mapa / nullif(mp.room_nights_vendidos, 0) as pct_noites_mapa,
    m.ipca, m.fator_correcao_base, m.tarifa_energia_pousada, m.tarifa_energia_kit, m.tarifa_agua,
    m.tarifa_energia_pousada_origem, m.tarifa_agua_origem
from {{ ref('int_mes') }} m
left join por_mes p on p.mes = m.mes
left join pax x on x.mes = m.mes
left join inv i on i.mes = m.mes
left join mapa mp on mp.ano = m.ano and mp.mes_num = m.mes_num
left join origem o on o.mes = m.mes

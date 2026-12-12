-- Tradução do código livre da coluna `Banco` (confirmada pelo proprietário, decisão F1.6):
--   banco (bb, itau, caixa, hsbc) = depósito do sinal; cc/cd = cartão crédito/débito;
--   $$ = dinheiro; check-in/balcão/walk-in = pago na chegada; hu/trend/decolar/booking = canal.
-- Combinações (ex.: 'bb+cc') viram meio 'misto' — não se reparte o valor entre meios.
with base as (
    select
        cast(reserva as integer) as reserva,
        nullif(codigo_bruto, '') as codigo_bruto,
        cast(nullif(valor_sinal_planilha, '') as decimal(12, 2)) as valor_sinal_planilha,
        cast(nullif(data_reserva_planilha, '') as date) as data_reserva_planilha,
        regexp_replace(coalesce(codigo_bruto, ''), '[|]', '', 'g') as c
    from {{ source('raw', 'reserva_pagamento') }}
),
marcas as (
    select *,
        regexp_matches(c, '(^|[^a-z])(bb|itau|ita|caixa|hsbc|wu)([^a-z]|$)') as m_deposito,
        regexp_matches(c, '\$\$') as m_dinheiro,
        regexp_matches(c, '(^|[^a-z])cc([^a-z]|x|$)') as m_credito,
        regexp_matches(c, '(^|[^a-z])cd([^a-z]|$)') as m_debito,
        regexp_matches(c, 'cartao') as m_cartao,
        regexp_matches(c, 'cheque') as m_cheque,
        regexp_matches(c, 'ch?e?c?k|balcao|recepcao|walk') as m_chegada,
        case
            when regexp_matches(c, '(^|[^a-z])h\.?u([^a-z]|$)|hotel urbano') then 'hotel_urbano'
            when regexp_matches(c, 'trend') then 'trend'
            when regexp_matches(c, 'decolar') then 'decolar'
            when regexp_matches(c, 'booking') then 'booking'
        end as canal
    from base
)
select
    reserva,
    codigo_bruto,
    canal,
    case
        when codigo_bruto is null then null
        when (m_deposito::int + m_dinheiro::int + m_credito::int + m_debito::int
              + m_cartao::int + m_cheque::int) > 1 then 'misto'
        when m_credito then 'cartao_credito'
        when m_debito then 'cartao_debito'
        when m_cartao then 'cartao_tipo_desconhecido'
        when m_dinheiro then 'dinheiro'
        when m_cheque then 'cheque'
        when m_deposito then 'deposito'
        when m_chegada then 'na_chegada_meio_desconhecido'
        when codigo_bruto = 'permuta' then 'permuta'
        when canal is not null then 'via_canal'
        else 'nao_identificado'
    end as meio_pagamento,
    m_chegada as pago_na_chegada,
    valor_sinal_planilha,
    data_reserva_planilha
from marcas

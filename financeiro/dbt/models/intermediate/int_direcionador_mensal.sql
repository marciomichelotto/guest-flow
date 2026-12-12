-- Formato longo: (mês de competência, centro de custo, direcionador, quantidade).
-- É aqui que parâmetro encontra direcionador. Periodicidade embutida: 'ano' = 1/12 por mês.
with o as (select * from {{ ref('int_operacao_mensal') }}),
folha as (   -- base do FGTS: salários e 13º reais do mês
    select mes_conta as mes, sum(valor) as folha
    from {{ ref('stg_despesa_celula') }}
    where conta_codigo in ('5.2.01', '5.2.02') and unidade = 'R$'
    group by 1
),
d as (
    select mes, 'pousada' as centro_custo, 'pax_noite' as direcionador, cast(pax_noite as double) as qtd from o
    union all select mes, 'pousada', 'diaria_ocupada_total', diarias_total from o
    union all select mes, 'pousada', 'diaria_ocupada_pousada', diarias_pousada from o
    union all select mes, 'kitinetes', 'diaria_ocupada_kit', diarias_kit from o
    union all select mes, 'pousada', 'diaria_ocupada_alta',
                     case when fase_temporada = 'alta' then diarias_total else 0 end from o
    union all select mes, 'pousada', 'mes', 1 from o
    union all select mes, 'pousada', 'ano', 1.0 / 12 from o
    union all select mes, 'pousada', 'mes_verao', case when mes_verao then 1 else 0 end from o
    union all select mes, 'pousada', 'quarto_disponivel_ano', quartos / 12.0 from o
    union all select mes, 'pousada', 'receita_cartao_credito', receita_cartao_credito from o
    union all select mes, 'pousada', 'receita_cartao_debito', receita_cartao_debito from o
    union all select mes, 'pousada', 'receita_canal_booking', receita_canal_booking from o
    union all select mes, 'pousada', 'receita_canal_decolar', receita_canal_decolar from o
    union all select mes, 'pousada', 'receita_canal_hotel_urbano', receita_canal_hotel_urbano from o
    union all select mes, 'pousada', 'receita_canal_trend', receita_canal_trend from o
    union all select o.mes, 'pousada', 'folha', coalesce(f.folha, 0) from o left join folha f using (mes)
)
select * from d

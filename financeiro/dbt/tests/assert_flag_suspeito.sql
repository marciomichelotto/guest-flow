{{ config(severity='warn') }}
select conta_codigo, mes_conta, valor_rs, fonte_celula from {{ ref('fato_despesa_real') }}
where flag_qualidade = 'suspeito'

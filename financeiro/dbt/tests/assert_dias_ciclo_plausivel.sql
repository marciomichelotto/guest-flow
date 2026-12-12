{{ config(severity='warn') }}
select * from {{ ref('fato_consumo') }} where dias_ciclo not between 25 and 35

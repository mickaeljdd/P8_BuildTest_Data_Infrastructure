{{ config(materialized='table') }}

select * from {{ ref('stg_weather_underground') }}
union all
select * from {{ ref('stg_infoclimat') }}

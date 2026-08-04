{{ config(materialized='table', indexes=[{'columns': ['date_sk'], 'unique': True}]) }}

select distinct
    cast(strftime('%Y%m%d', observed_at_local) as integer) as date_sk,
    date(observed_at_local) as date_day,
    cast(strftime('%Y', observed_at_local) as integer) as year,
    cast(strftime('%m', observed_at_local) as integer) as month,
    cast(strftime('%d', observed_at_local) as integer) as day,
    cast(strftime('%w', observed_at_local) as integer) as weekday_num
from {{ ref('int_weather_observations_unified') }}

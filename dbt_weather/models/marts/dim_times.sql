{{ config(materialized='table', indexes=[{'columns': ['time_sk'], 'unique': True}]) }}

select distinct
    cast(strftime('%H%M%S', observed_at_local) as integer) as time_sk,
    time(observed_at_local) as time_value,
    cast(strftime('%H', observed_at_local) as integer) as hour,
    cast(strftime('%M', observed_at_local) as integer) as minute
from {{ ref('int_weather_observations_unified') }}

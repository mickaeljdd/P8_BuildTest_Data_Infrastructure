{{ config(materialized='view') }}

with raw as (
    select * from {{ source('raw', 'raw_weather_underground_observations') }}
)
select
    raw_id,
    station_id,
    cast(null as text) as observed_at_utc,
    datetime(observed_at_local) as observed_at_local,
    date(observed_at_local) as observed_date,
    time(observed_at_local) as observed_time,
    round((cast(replace(substr(temperature, 1, instr(temperature, ' ') - 1), ',', '.') as real) - 32) * 5.0 / 9.0, 3) as temperature_c,
    round((cast(replace(substr(dew_point, 1, instr(dew_point, ' ') - 1), ',', '.') as real) - 32) * 5.0 / 9.0, 3) as dew_point_c,
    cast(replace(replace(humidity, '%', ''), char(160), '') as real) as relative_humidity_pct,
    wind as wind_direction,
    cast(null as real) as wind_direction_deg,
    round(cast(replace(substr(speed, 1, instr(speed, ' ') - 1), ',', '.') as real) * 0.44704, 3) as wind_speed_ms,
    round(cast(replace(substr(gust, 1, instr(gust, ' ') - 1), ',', '.') as real) * 0.44704, 3) as wind_gust_ms,
    round(cast(replace(substr(pressure, 1, instr(pressure, ' ') - 1), ',', '.') as real) * 33.8638866667, 3) as pressure_hpa,
    round(cast(replace(substr(precip_rate, 1, instr(precip_rate, ' ') - 1), ',', '.') as real) * 25.4, 3) as precip_rate_mm,
    round(cast(replace(substr(precip_accum, 1, instr(precip_accum, ' ') - 1), ',', '.') as real) * 25.4, 3) as precip_accum_mm,
    cast(uv as real) as uv_index,
    cast(replace(substr(solar, 1, instr(solar, ' ') - 1), ',', '.') as real) as solar_wm2,
    cast(null as real) as visibility_m,
    cast(null as real) as snow_depth_cm,
    cast(null as real) as cloud_cover_oktas,
    cast(null as real) as present_weather_code,
    'Weather Underground' as source_system,
    loaded_at_utc
from raw

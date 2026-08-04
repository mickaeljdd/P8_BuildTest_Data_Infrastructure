{{ config(
    materialized='table',
    indexes=[
      {'columns': ['observation_id'], 'unique': True},
      {'columns': ['station_sk', 'date_sk']},
      {'columns': ['date_sk', 'time_sk']}
    ]
) }}

with obs as (
    select * from {{ ref('int_weather_observations_unified') }}
),
stations as (
    select station_sk, station_id from {{ ref('dim_weather_stations') }}
)
select
    obs.station_id || '_' || replace(obs.observed_at_local, ' ', 'T') as observation_id,
    stations.station_sk,
    cast(strftime('%Y%m%d', obs.observed_at_local) as integer) as date_sk,
    cast(strftime('%H%M%S', obs.observed_at_local) as integer) as time_sk,
    obs.observed_at_utc,
    obs.observed_at_local,
    obs.temperature_c,
    obs.dew_point_c,
    obs.relative_humidity_pct,
    obs.wind_direction,
    obs.wind_direction_deg,
    obs.wind_speed_ms,
    obs.wind_gust_ms,
    obs.pressure_hpa,
    obs.precip_rate_mm,
    obs.precip_accum_mm,
    obs.uv_index,
    obs.solar_wm2,
    obs.visibility_m,
    obs.snow_depth_cm,
    obs.cloud_cover_oktas,
    obs.present_weather_code,
    obs.source_system,
    obs.loaded_at_utc
from obs
left join stations on stations.station_id = obs.station_id

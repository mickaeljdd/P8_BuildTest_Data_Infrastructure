{{ config(materialized='view') }}

with raw as (
    select *
    from {{ source('raw', 'raw_infoclimat_observations') }}
),
parsed as (
    select
        raw_id,
        station_id,
        datetime(observed_at_utc) as observed_at_utc,
        datetime(observed_at_local) as observed_at_local,
        cast(json_extract(payload_json, '$.temperature') as real) as temperature_c,
        cast(json_extract(payload_json, '$.point_de_rosee') as real) as dew_point_c,
        cast(json_extract(payload_json, '$.humidite') as real) as relative_humidity_pct,
        cast(null as text) as wind_direction,
        cast(json_extract(payload_json, '$.vent_direction') as real) as wind_direction_deg,
        round(cast(json_extract(payload_json, '$.vent_moyen') as real) / 3.6, 3) as wind_speed_ms,
        round(cast(json_extract(payload_json, '$.vent_rafales') as real) / 3.6, 3) as wind_gust_ms,
        cast(json_extract(payload_json, '$.pression') as real) as pressure_hpa,
        cast(json_extract(payload_json, '$.pluie_1h') as real) as precip_rate_mm,
        cast(json_extract(payload_json, '$.pluie_3h') as real) as precip_accum_mm,
        cast(null as real) as uv_index,
        cast(null as real) as solar_wm2,
        cast(json_extract(payload_json, '$.visibilite') as real) as visibility_m,
        cast(json_extract(payload_json, '$.neige_au_sol') as real) as snow_depth_cm,
        cast(nullif(json_extract(payload_json, '$.nebulosite'), '') as real) as cloud_cover_oktas,
        cast(json_extract(payload_json, '$.temps_omm') as real) as present_weather_code,
        'InfoClimat' as source_system,
        loaded_at_utc
    from raw
)
select
    raw_id,
    station_id,
    observed_at_utc,
    observed_at_local,
    date(observed_at_local) as observed_date,
    time(observed_at_local) as observed_time,
    temperature_c,
    dew_point_c,
    relative_humidity_pct,
    wind_direction,
    wind_direction_deg,
    wind_speed_ms,
    wind_gust_ms,
    pressure_hpa,
    precip_rate_mm,
    precip_accum_mm,
    uv_index,
    solar_wm2,
    visibility_m,
    snow_depth_cm,
    cloud_cover_oktas,
    present_weather_code,
    source_system,
    loaded_at_utc
from parsed

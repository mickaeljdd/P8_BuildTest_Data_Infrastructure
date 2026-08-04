select *
from {{ ref('fact_weather_observations') }}
where wind_speed_ms < 0 or wind_gust_ms < 0

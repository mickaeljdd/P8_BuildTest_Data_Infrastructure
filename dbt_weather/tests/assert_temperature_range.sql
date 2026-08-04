select *
from {{ ref('fact_weather_observations') }}
where temperature_c < -50 or temperature_c > 60

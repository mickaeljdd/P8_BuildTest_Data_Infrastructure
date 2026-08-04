select *
from {{ ref('fact_weather_observations') }}
where relative_humidity_pct < 0 or relative_humidity_pct > 100

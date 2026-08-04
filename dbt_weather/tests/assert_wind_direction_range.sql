select *
from {{ ref('fact_weather_observations') }}
where wind_direction_deg is not null
  and (wind_direction_deg < 0 or wind_direction_deg > 360)

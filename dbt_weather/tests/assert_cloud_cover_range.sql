select *
from {{ ref('fact_weather_observations') }}
where cloud_cover_oktas is not null
  and (cloud_cover_oktas < 0 or cloud_cover_oktas > 8)

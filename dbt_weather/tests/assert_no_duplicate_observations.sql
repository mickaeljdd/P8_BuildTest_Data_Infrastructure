select observation_id, count(*) as duplicate_count
from {{ ref('fact_weather_observations') }}
group by observation_id
having count(*) > 1

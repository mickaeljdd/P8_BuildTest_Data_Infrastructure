select 1 as error
where not exists (
    select 1
    from {{ ref('fact_weather_observations') }}
    where source_system = 'InfoClimat'
)

# GreenAndCoop — Forecast 2.0 ELT météo

Projet Data Engineering pour ingérer, transformer, tester et documenter des données météorologiques semi-professionnelles et amateurs à destination des Data Scientists.

## Livrables inclus

- pipeline local SQLite + scripts d'ingestion RAW ;
- configuration Meltano indicative et conteneurisée ;
- projet dbt Core / dbt-sqlite organisé en couches `staging`, `intermediate`, `marts` ;
- schéma dimensionnel en étoile : `dim_weather_stations`, `dim_dates`, `dim_times`, `fact_weather_observations` ;
- tests dbt standards et tests métier ;
- assets AWS : architecture ECS/CloudWatch/Secrets Manager/EFS/S3 et note de décision sur RDS ;
- base SQLite de démonstration générée dans `data/greencoop_weather.db` ;
- support de présentation `GreenAndCoop_Forecast_2_0_presentation.pptx`.

## Point d'architecture important

Amazon RDS ne supporte pas SQLite comme moteur managé. Le projet conserve donc SQLite pour respecter le besoin d'exploitation locale/fichier par SageMaker, mais propose une architecture AWS réaliste : fichier SQLite sur EFS ou S3, jobs Meltano/dbt sur ECS Fargate, secrets dans AWS Secrets Manager, logs CloudWatch. Une variante industrielle recommandée est PostgreSQL/Aurora sur RDS si GreenAndCoop veut un vrai service relationnel managé multi-utilisateur.

## Exécution locale rapide

```bash
cd greencoop_forecast_2_0
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_elt.py
sqlite3 data/greencoop_weather.db "select count(*) from fact_weather_observations;"
```

## Requêtes analytiques exemples

```sql
-- Observations par station
select s.station_name, count(*) as observations
from fact_weather_observations f
join dim_weather_stations s on s.station_sk = f.station_sk
group by s.station_name;

-- Moyenne horaire de température pour la modélisation
select s.station_id, d.date_day, t.hour, round(avg(f.temperature_c), 2) as avg_temperature_c
from fact_weather_observations f
join dim_weather_stations s on s.station_sk = f.station_sk
join dim_dates d on d.date_sk = f.date_sk
join dim_times t on t.time_sk = f.time_sk
group by s.station_id, d.date_day, t.hour;
```

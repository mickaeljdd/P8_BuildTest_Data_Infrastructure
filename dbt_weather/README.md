# Projet dbt GreenCoop Weather

Ce projet transforme les tables RAW SQLite en trois couches :

- `staging` : standardisation séparée de Weather Underground et InfoClimat ;
- `intermediate` : union des deux réseaux dans un modèle commun ;
- `marts` : dimensions et table de faits météo.

## Exécution

Depuis la racine du dépôt :

```powershell
dbt debug --project-dir dbt_weather --profiles-dir dbt_weather
dbt build --project-dir dbt_weather --profiles-dir dbt_weather
dbt docs generate --project-dir dbt_weather --profiles-dir dbt_weather
dbt docs serve --project-dir dbt_weather --profiles-dir dbt_weather
```

La base attendue est `data/greencoop_weather.db` et doit déjà contenir les tables RAW produites par l'ingestion.

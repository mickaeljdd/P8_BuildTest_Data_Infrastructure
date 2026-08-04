# Architecture AWS cible

## Architecture retenue pour SQLite

Amazon RDS ne propose pas SQLite comme moteur de base de données managé. L'architecture cible conserve donc le fichier SQLite sur un stockage partagé AWS et exécute l'ELT dans des conteneurs :

1. **Amazon ECS Fargate** : tâches conteneurisées Meltano et dbt.
2. **Amazon EFS** : volume POSIX partagé contenant `greencoop_weather.db`, monté dans les tâches ECS.
3. **Amazon S3** : stockage durable des fichiers sources, exports dbt docs et sauvegardes horodatées du fichier SQLite.
4. **AWS Secrets Manager** : secrets et paramètres sensibles.
5. **Amazon EventBridge Scheduler** : déclenchement toutes les 15 minutes.
6. **Amazon CloudWatch Logs** : logs Meltano/dbt et métriques de qualité.
7. **Amazon SageMaker** : notebooks/processing jobs lisant le fichier SQLite depuis EFS/S3.

## Variante RDS industrielle

Si la contrainte RDS devient prioritaire sur la contrainte SQLite, migrer la destination vers PostgreSQL/Aurora PostgreSQL. dbt et Meltano restent compatibles avec une architecture ELT standard, avec meilleures garanties de concurrence et de haute disponibilité.

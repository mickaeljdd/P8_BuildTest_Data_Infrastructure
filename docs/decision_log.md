# Journal de bord et décisions

## Compréhension du besoin

GreenAndCoop veut fiabiliser la prévision de demande électrique en ajoutant des observations météo plus fines dans les zones où les stations officielles sont insuffisantes. Les données proviennent d'InfoClimat et Weather Underground, avec des fréquences hétérogènes.

## Décisions techniques

1. **ELT** : conservation intégrale des données brutes en RAW, puis transformation en SQL via dbt.
2. **Schéma analytique** : schéma en étoile pour faciliter les jointures simples dans SageMaker et les notebooks Data Science.
3. **Standardisation SI** : conversion des unités Weather Underground impériales vers métriques : °F→°C, mph→m/s, inHg→hPa, inch→mm.
4. **Qualité** : tests dbt sur clés, non-nullité, relations, plages physiques et doublons par station/timestamp.
5. **Cadence** : synchronisation toutes les 15 minutes, compatible avec les sources 10/15/30 minutes. dbt démarre après ingestion.
6. **AWS** : RDS ne supporte pas SQLite. Deux options sont documentées : conserver SQLite sur EFS/S3 avec ECS, ou migrer vers PostgreSQL/Aurora RDS pour un entrepôt relationnel managé.

## Risques et parades

- Formats sources changeants : staging par source et tests de schéma.
- Doublons à l'ingestion : clé métier `station_id + observed_at_local`.
- Données manquantes : métriques de nullité et reporting qualité.
- Secrets AWS : aucune chaîne de connexion codée en dur, usage de Secrets Manager ou variables d'environnement protégées.

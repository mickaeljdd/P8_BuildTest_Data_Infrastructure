# 🌦️ GreenAndCoop – Forecast 2.0

> Projet réalisé dans le cadre de la formation **Data Engineer – OpenClassrooms**

## 📌 Contexte

GreenAndCoop est un fournisseur coopératif français d'électricité d'origine renouvelable.

Dans le cadre du projet **Forecast 2.0**, l'objectif est d'améliorer les modèles de prévision de consommation électrique en intégrant de nouvelles données météorologiques provenant de stations semi-professionnelles et amateurs.

Ce projet consiste à concevoir une plateforme **ELT** permettant de :

- collecter les données météorologiques ;
- les stocker dans une base SQLite ;
- les transformer avec DBT ;
- contrôler automatiquement leur qualité ;
- industrialiser l'ensemble sur AWS.

---

# 🎯 Objectifs

- Construire un pipeline ELT automatisé
- Intégrer plusieurs sources météo
- Produire un schéma analytique en étoile
- Garantir la qualité des données
- Déployer la solution sur AWS
- Générer une documentation DBT

---

# 🏗️ Architecture

```
                    +----------------+
                    | Amazon S3      |
                    | Sources météo  |
                    +-------+--------+
                            |
                            |
                     download_from_s3.py
                            |
                            ▼
                  +--------------------+
                  | ECS Fargate        |
                  | run_elt.py         |
                  +---------+----------+
                            |
                            ▼
                 SQLite (Amazon EFS)
                            |
                            ▼
                 DBT Core (SQLite)
                            |
        +-------------------+-------------------+
        |                   |                   |
        ▼                   ▼                   ▼
   Staging            Intermediate           Marts
        |                   |                   |
        +-------------------+-------------------+
                            |
                            ▼
                 Data Scientists
                            |
                            ▼
                     Amazon CloudWatch
```

Le pipeline est exécuté automatiquement toutes les **15 minutes** grâce à **Amazon EventBridge**.

---

# ⚙️ Stack technique

| Technologie | Utilisation |
|-------------|-------------|
| Python | Pipeline ELT |
| SQLite | Base de données analytique |
| DBT Core | Transformations SQL |
| Docker | Conteneurisation |
| Amazon ECS Fargate | Exécution des traitements |
| Amazon S3 | Stockage des fichiers sources |
| Amazon EFS | Persistance de la base SQLite |
| Amazon CloudWatch | Journaux et supervision |
| Amazon EventBridge | Planification automatique |
| Git / GitHub | Versionnement |

---

# 📂 Structure du projet

```text
.
├── assets/
├── aws/
├── data/
│   └── raw/
├── dbt_weather/
│   ├── models/
│   └── tests/
├── docs/
├── scripts/
│   ├── download_from_s3.py
│   ├── run_elt.py
│   └── validate.py
├── Dockerfile
├── docker-compose.yml
├── meltano.yml
├── requirements.txt
└── README.md
```

---

# 📊 Sources de données

Le projet exploite deux réseaux météorologiques :

- **InfoClimat**
- **Weather Underground**

Les données sont récupérées automatiquement depuis un bucket **Amazon S3**.

---

# 🔄 Pipeline ELT

## 1. Extraction

- téléchargement des fichiers depuis Amazon S3
- stockage temporaire dans `data/raw`

## 2. Chargement

- ingestion dans SQLite

## 3. Transformation

Les transformations sont réalisées avec **DBT** selon une architecture en couches :

- staging
- intermediate
- marts

Le modèle final est un **schéma en étoile** composé de :

### Dimensions

- dim_weather_stations
- dim_dates
- dim_times

### Table de faits

- fact_weather_observations

---

# ✅ Contrôle qualité

Le projet combine :

## Contrôles Python

- nombre de lignes
- doublons
- plages de température
- humidité
- vitesse du vent
- intégrité des stations

## Tests DBT

- not null
- unique
- relationships
- accepted_values
- tests métier personnalisés

### Résultat

- **46 tests exécutés**
- **46 PASS**
- **0 erreur**

---

# ☁️ Déploiement AWS

La plateforme est déployée sur AWS.

## Amazon S3

Stockage des fichiers météo.

## Amazon ECR

Stockage de l'image Docker.

## Amazon ECS Fargate

Exécution automatique du pipeline.

## Amazon EFS

Persistance de la base SQLite.

## Amazon CloudWatch

Centralisation des journaux.

## Amazon EventBridge

Déclenchement automatique toutes les 15 minutes.

---

# 🚀 Installation locale

Créer un environnement Python :

```bash
python -m venv .venv
```

Activation :

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

---

# ▶️ Exécution du pipeline

```bash
python scripts/run_elt.py
```

Validation :

```bash
python scripts/validate.py
```

---

# 🧱 DBT

Vérification :

```bash
dbt debug --project-dir dbt_weather --profiles-dir dbt_weather
```

Construction :

```bash
dbt build --project-dir dbt_weather --profiles-dir dbt_weather
```

Documentation :

```bash
dbt docs generate --project-dir dbt_weather --profiles-dir dbt_weather

dbt docs serve --project-dir dbt_weather --profiles-dir dbt_weather
```

---

# 📈 Résultats obtenus

Le pipeline produit :

- 4 950 observations météorologiques
- 3 807 observations Weather Underground
- 1 143 observations InfoClimat

Tous les contrôles qualité sont validés.

Le pipeline est exécuté automatiquement toutes les 15 minutes sur AWS.

---

# 📸 Captures à ajouter

Ajouter dans le dossier `assets/` :

- architecture AWS
- ECS
- EventBridge
- CloudWatch
- DBT Lineage
- Schéma en étoile

---

# 🔮 Perspectives

Les améliorations possibles sont :

- remplacer SQLite par PostgreSQL/Amazon Aurora
- industrialiser complètement l'ingestion avec Meltano
- mettre en place une CI/CD GitHub Actions
- déployer l'infrastructure avec Terraform
- ajouter un monitoring CloudWatch avancé

---

# 👨‍💻 Auteur

Projet réalisé dans le cadre de la formation **Data Engineer – OpenClassrooms**.
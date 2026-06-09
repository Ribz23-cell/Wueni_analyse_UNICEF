# WUENIC 2024 — Analyse de la couverture vaccinale mondiale

Analyse exploratoire des données officielles OMS/UNICEF sur la couverture vaccinale mondiale (révision 2024), avec focus sur Madagascar et l'impact de la COVID-19.

## Sources de données

| Fichier | Description |
|---|---|
| `wuenic2024rev_web-update.xlsx` | Estimations officielles par pays, 16 vaccins, 1980–2024 |
| `survey-data_wuenic2024rev.xlsx` | Données brutes des enquêtes ménages (EDS, MICS, ECV) |

> Données disponibles sur : https://www.who.int/teams/immunization-vaccines-and-biologicals/immunization-analysis-and-insights/global-monitoring/immunization-coverage/who-unicef-estimates-of-national-immunization-coverage

## Structure du projet

```
wuenic-analysis/
├── data/                  # Fichiers Excel sources (non versionnés)
├── outputs/               # Graphiques et exports CSV générés
├── 01_exploration.py      # Chargement et exploration des données
├── 02_global_analysis.py  # Analyse globale et tendances
├── 03_covid_impact.py     # Impact de la COVID-19 par région
├── 04_madagascar.py       # Focus Madagascar
├── 05_survey_quality.py   # Qualité des données enquêtes
└── README.md
```

## Prérequis

```bash
pip install pandas openpyxl matplotlib seaborn
```

## Exécution

```bash
python 01_exploration.py
python 02_global_analysis.py
python 03_covid_impact.py
python 04_madagascar.py
python 05_survey_quality.py
```

## Résultats clés

- **85%** de couverture DTP3 mondiale en 2024 (contre 86% en 2019)
- **19,9 millions** d'enfants non-vaccinés DTP3 dans le monde en 2024
- **WCAR** est la région la plus en retard (77,2% DTP3)
- **Madagascar** : 60% DTP3 en 2024, rang 20/21 en région ESAR
- La COVID-19 a causé une baisse de **−5,8 pts** en LACR et **−5,4 pts** en EAPR

## Auteur

Rigeot Bonaventure — Analyse de données en santé publique
Toliara, Madagascar

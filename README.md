# Fouille de données – collisions routières à New York

Projet de fouille de données : règles d'association, classification et clustering spatial sur les collisions NYPD (NYC Open Data, 2012-2026) enrichies de météo.

- Consignes du cours : [transcription.md](transcription.md)
- Rapport : [reports/rapport.md](reports/rapport.md) ; plan de présentation : [reports/slides/slides.md](reports/slides/slides.md)

## Installation

```
pip install -r requirements.txt
```

## Données (non versionnées)

Placer `export.csv` (NYC Open Data, *Motor Vehicle Collisions – Crashes*) dans `data/raw/`. La météo est téléchargée par le notebook 01 (API Open-Meteo).

## Exécution (dans l'ordre, depuis la racine)

Chaque notebook est écrit en `.py` (format « percent ») puis converti et exécuté :

```
python tools/nb.py notebooks/01_ingestion.py
python tools/nb.py notebooks/02_cleaning.py
python tools/nb.py notebooks/03_eda.py
python tools/nb.py notebooks/04_association_rules.py
python tools/nb.py notebooks/05_classification.py
python tools/nb.py notebooks/06_clustering.py
```

Sorties : `data/interim`, `data/processed`, `reports/figures`, `reports/tables`.

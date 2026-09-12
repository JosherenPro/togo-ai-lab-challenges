# Défi N — <Titre> au Togo

Dashboard Streamlit + rapport PPTX pour le Data Challenge <thème> du Togo AI
Lab (datalab.gouv.tg).

## Problème

<2-3 phrases : enjeu, écart territorial, objectif de politique publique.>

## Contenu

| Fichier / Dossier | Rôle |
|-------------------|------|
| `app.py` | Lanceur Streamlit Cloud (redirige vers `dashboard/`) |
| `dashboard/app.py` | Application Streamlit <n> onglets, français / anglais / eʋegbe |
| `src/analyze.py` | Pipeline d'analyse (`data/raw/` → `data/processed/`) |
| `src/build_pptx.py` | Génération du rapport PowerPoint (10 slides) |
| `data/processed/indicators.json` | KPI consolidés consommés par le dashboard |
| `dashboard/assets/` | GeoJSON, logo, favicon |
| `DEFI.md` | Problème, objectifs officiels et axes complémentaires |

## Jeux de données utilisés

1. <Dataset 1 — producteur>
2. <Dataset 2 — producteur>
3. …

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

Le dashboard est accessible sur http://localhost:8501.

## Régénération des données

```bash
python3 src/analyze.py    # consomme data/raw/ → produit data/processed/
python3 src/build_pptx.py # régénère reports/rapport.pptx et .pdf
```

## Charte graphique

- Teal `#0B4F4A` (primaire) · Gold `#F4B400` · Turquoise `#14877D` ·
  Orange `#D9622B` · Violet `#7A4FA0`
- Polices : Poppins (corps) · Space Grotesk (titres)

## Axes d'analyse

- **<n> objectifs officiels** (<liste courte>)
- **<k> axes complémentaires** (<liste courte>) ; ils ne remplacent pas les
  objectifs officiels.

## Limites méthodologiques

<Lister les principales limites (fraîcheur des données, non-ventilation,
estimation indicative…).>

## Licence

Code : MIT · Données : CC-BY 4.0 (sources open data)

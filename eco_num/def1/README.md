# Défi 1 — Économie numérique au Togo

Réalisé par **AMAH-TCHOUTCHOUI Elikplim Josué**.

Dashboard Streamlit + rapport PPTX pour le Data Challenge Économie numérique du
Togo AI Lab (datalab.gouv.tg).

## Problème

Le Togo veut faire du numérique un levier d'inclusion, mais l'accès aux
infrastructures reste très inégal : les agences des opérateurs sont concentrées
dans la Maritime, 350 cantons sur 396 n'ont aucune agence, et **694 000
habitants vivent dans un canton sous 50 % de couverture mobile**. Le mobile
money (19 788 points) est le service numérique le mieux réparti, mais son
articulation avec la population et le réseau mérite d'être pilotée finement.

## Contenu

| Fichier / Dossier | Rôle |
|-------------------|------|
| `app.py` | Lanceur Streamlit Cloud (redirige vers `dashboard/`) |
| `dashboard/app.py` | Application Streamlit 10 onglets, français / anglais / eʋegbe |
| `src/analyze.py` | Pipeline d'analyse (`data/raw/` → `data/processed/`) |
| `src/build_pptx.py` | Génération du rapport PowerPoint (10 slides) |
| `data/download_geodata.py` | Téléchargement des 6 couches officielles du défi |
| `data/download_complementary.py` | WorldPop 2020, indicateurs cantonaux, Banque mondiale, couches d'appui |
| `data/processed/indicators.json` | KPI consolidés consommés par le dashboard |
| `dashboard/assets/` | GeoJSON (cantons, agences, mobile money, services) + logo |
| `DEFI.md` | Problème, objectifs officiels et objectifs élargis |

## Jeux de données utilisés

1. Agences - Télécom (90 points) — géoportail, PRISE 2021/2022
2. Agences - Moov (28) — géoportail, PRISE 2021/2022
3. Agences - Togocom (62) — géoportail, PRISE 2021/2022
4. Agences - CANAL+ (0, couche vide documentée) — géoportail
5. Datacenter - Établissements (3) — géoportail
6. Agents mobile money (19 788) — géoportail
7. WorldPop 2020 (100 m, UNadj) — population maillée
8. Indicateurs cantonaux du géoportail — couverture mobile 20 km, mobile money 1 km
9. Banque mondiale (WDI) — benchmark régional et séries 2000-2024
10. Global Findex 2024 — comptes, mobile money, genre, raisons de non-détention
11. Couches d'appui : routes, banques, micro-finance, poste, marchés (1 078),
    distributeurs (184), écoles primaires (8 165), enseignement supérieur (154)

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

Le dashboard est accessible sur http://localhost:8501.

## Régénération des données

```bash
python3 data/download_geodata.py       # couches officielles du défi
python3 data/download_complementary.py # population, indicateurs, Banque mondiale
python3 src/analyze.py                 # data/raw → data/processed/indicators.json
python3 src/build_pptx.py              # reports/rapport.pptx (+ PDF)
```

## Charte graphique

- Teal `#0B4F4A` (primaire) · Gold `#F4B400` · Turquoise `#14877D` ·
  Orange `#D9622B` · Violet `#7A4FA0`
- Polices : Poppins (corps) · Space Grotesk (titres)

## Axes d'analyse

- **5 objectifs officiels** : cartographie des agences et datacenters,
  mobile money vs population, infrastructures vs densité, couverture mobile
  et zones blanches, recommandations.
- **18 axes élargis** : indice composite par canton, économie du dernier
  kilomètre, substitution bancaire, souveraineté des datacenters, enclavement
  routier, benchmark CEDEAO, scénarios 2030, ODD, genre, reproductibilité,
  Global Findex (comptes, mobile money, écart de genre), optimisation du
  déploiement (300 agents sur les marchés), inégalités spatiales (Gini 0,77),
  éducation (1 180 écoles en zone blanche), GAB/postes/marchés.

## Limites méthodologiques

- Campagne PRISE 2021/2022 : les effectifs peuvent avoir évolué depuis.
- Couche CANAL+ vide en open data ; champs d'enquête détaillés (personnel,
  genre, électricité) majoritairement non renseignés.
- L'indicateur de couverture à 20 km autour des pylônes surestime la couverture
  réelle : les zones blanches identifiées sont un minorant prudent.
- Population WorldPop 2020 estimée (peut différer des projections INSEED/RGPH-5).

## Licence

Code : MIT · Données : CC-BY 4.0 (géoportail togolais, WorldPop, Banque mondiale)

## Déploiement sur Streamlit Community Cloud

1. Pousser le dépôt sur GitHub (déjà fait : `JosherenPro/togo-ai-lab-challenges`).
2. Aller sur [share.streamlit.io](https://share.streamlit.io) → **Create app** →
   *Yup, I have an app*.
3. Renseigner :
   - **Repository** : `JosherenPro/togo-ai-lab-challenges`
   - **Branch** : `main`
   - **Main file path** : `eco_num/def1/app.py`
4. (Optionnel) **Advanced settings** : Python `3.12`, aucun secret requis.
5. Cliquer **Deploy** ; choisir éventuellement un sous-domaine, ex. `togo-eco-num`
   → `https://togo-eco-num.streamlit.app`.

Notes :

- Streamlit Cloud cherche les dépendances dans le dossier de l'entrypoint
  d'abord, puis à la racine du dépôt : ici il utilisera
  `eco_num/def1/requirements.txt` (streamlit, pandas, plotly, folium,
  streamlit-folium, geopandas…).
- Le thème de `eco_num/def1/.streamlit/config.toml` s'applique en local ; en
  ligne, l'essentiel du style est déjà injecté via le CSS du dashboard.
- Aucune donnée brute n'est nécessaire : `dashboard/assets/` et
  `data/processed/indicators.json` sont versionnés.

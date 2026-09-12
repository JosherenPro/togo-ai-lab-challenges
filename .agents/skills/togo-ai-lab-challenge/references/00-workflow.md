# Workflow complet — Data Challenge Togo AI Lab

## Phase 0 — Cadrage du défi

1. Récupérer la fiche du défi via l'API du Togo AI Lab :

   ```bash
   curl -s -H "Accept: application/json" \
     "https://admin.datalab.gouv.tg/api/challenges/<slug>" | python3 -m json.tool
   ```

   Champs utiles : `problem_statement`, `objectives`, `deliverables`, `rules`,
   `criteria` (barème), `max_file_size_mb`, `accepted_formats`, `closes_at`,
   `resources` (datasets officiels avec URL géoportail).

2. Vérifier le barème pour prioriser l'effort. Exemple Défi 2 / Défi 1
   Économie numérique :
   - Ergonomie, clarté visuelle, navigation : 4 pts
   - Pertinence des analyses, compréhension des données, conclusions : 8 pts
   - Richesse des interactions, filtres, fluidité : 4 pts
   - Structure, clarté, méthodologie, qualité rédactionnelle du rapport : 4 pts

3. Créer `DEFI.md` : problème reformulé, objectifs officiels (recopiés
   fidèlement), **objectifs élargis** numérotés (aller au-delà du cahier des
   charges), livrables, calendrier. Voir `templates/DEFI.md`.

## Phase 1 — Sourcing des données

- `data/raw/` : un fichier = une source, nom explicite (`wb_*.json`,
  `power_<ville>.csv`, `agences_moov.geojson`, `observationdata-*.csv`…).
- Un script de téléchargement par famille de sources dans `data/`
  (`download_*.py`), exécutable et idempotent.
- Documenter pour chaque source : URL exacte, licence, date d'accès,
  producteur. Les recettes sont dans `references/01-donnees-ouvertes-togo.md`.
- Ne pas committer les gros fichiers bruts : les ignorer dans `.gitignore`
  et les rendre régénérables par le script (voir `.gitignore` du Défi 2).

## Phase 2 — Pipeline d'analyse (`src/analyze.py`)

- Une fonction par dataset : `load_<source>() -> pd.DataFrame`.
- Une fonction `compute_derived(...) -> dict` pour les KPI et séries.
- Une fonction `main()` qui charge tout, calcule, puis exporte :
  - `data/processed/indicators.json` (payload unique consommé par le
    dashboard et le rapport) ;
  - `dashboard/assets/*.geojson` (couches cartographiques légères) ;
  - les fichiers annexes (`cities.json`, etc.).
- Le JSON contient : `kpis`, séries temporelles, enregistrements tabulaires,
  benchmarks, potentiels. Convention : clés en français, valeurs arrondies.
- Toujours copier `src/analyze.py` dans `dashboard/` si Streamlit Cloud doit
  régénérer (facultatif : le JSON suffit).

## Phase 3 — Dashboard Streamlit (`dashboard/app.py`)

- `st.set_page_config(layout="wide", initial_sidebar_state="expanded")`.
- Hero banner HTML + CSS injecté (`<style>`) aux couleurs officielles.
- Sélecteur de langue, filtres `multiselect`/`slider` dans la sidebar, bouton
  de réinitialisation.
- 8 à 10 onglets `st.tabs` : Vue d'ensemble, chaque axe objectif officiel,
  Cartographie, Scénarios, Recommandations, Méthodologie.
- Composants maison : `section_h`, `chart_insight`, `interpretation`,
  `note`, `alert_box`, `bar`, `line_multi`, `pie`, `render_folium`.
- Carte : Folium + `streamlit-folium` (`render_folium`), ou `plotly` scattergeo.
- Détails et code : `references/03-dashboard-streamlit.md`.

## Phase 4 — Rapport (`src/build_pptx.py`)

- 10 slides 16:9 (13,333 × 7,5 pouces), palette officielle.
- Figures Matplotlib `dpi=200` enregistrées dans `reports/report_imgs/`.
- Helpers : `add_slide`, `add_rect`, `add_card`, `add_text`, `add_bullets`,
  `add_image_with_frame`, `section_header`, `footer`, `kpi_card`.
- Export PDF via `libreoffice --headless --convert-to pdf`.
- Détails : `references/04-rapport-pptx.md`.

## Phase 5 — Vérification

- `python3 src/analyze.py` : vérifier les compteurs imprimés.
- `streamlit run app.py` : parcourir chaque onglet, tester filtres, langue,
  exports CSV, affichage carte.
- Vérifier la cohérence chiffres dashboard ↔ rapport ↔ DEFI.md.
- Contrôler les limites méthodologiques affichées.

## Phase 6 — Soumission

- Construire le ZIP selon `references/05-soumission.md` (≤ 20 Mo).
- Vérifier la présence de `data/processed/indicators.json` dans le ZIP
  (le dashboard ne doit pas dépendre de `data/raw/`).
- Formats acceptés typiques : ZIP (dashboard) + PPTX (rapport).
- 3 soumissions maximum : ne soumettre qu'une version relue.

## Pièges vécus sur le Défi 2

- **Données non ventilées** : ne pas inventer de répartition (ex. bois vs
  charbon) ; écrire une note méthodologique.
- **Séries trop courtes** : ne pas conclure à une tendance climatique sur
  2013-2019 ; l'indiquer explicitement.
- **Fichiers lourds** : `data/raw/` non versionné ; ne garder dans le ZIP que
  le nécessaire.
- **i18n** : les textes injectés en HTML doivent passer par `localize()` sinon
  les onglets anglais/eʋegbe restent en français.
- **Cohérence** : un chiffre saisi en dur dans le rapport qui diverge du
  dashboard est immédiatement visible par le jury.

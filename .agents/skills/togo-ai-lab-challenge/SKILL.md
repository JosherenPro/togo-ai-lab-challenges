---
name: togo-ai-lab-challenge
description: >
  Playbook complet pour participer aux Data Challenges du Togo AI Lab
  (datalab.gouv.tg) : sourcing des données ouvertes togolaises (datalab.gouv.tg,
  geodata.gouv.tg), pipeline d'analyse Python, dashboard Streamlit trilingue
  (français / anglais / eʋegbe), rapport PowerPoint 16:9 de 10 slides et ZIP de
  soumission. Utiliser ce skill dès qu'une tâche mentionne « Togo AI Lab »,
  « datalab.gouv.tg », « data challenge Togo », « Défi économie numérique /
  environnement / éducation / agriculture », « geodata.gouv.tg », un dashboard
  Streamlit aux couleurs Togo AI Lab, ou un rapport PPTX de restitution
  d'un défi data togolais.
---

# Togo AI Lab — Data Challenge Playbook

Méthode éprouvée sur le **Défi 2 Environnement** (énergie & transition
écologique, août 2026) et le **Défi 1 Économie numérique** (connectivité &
inclusion numérique, septembre 2026), réutilisable pour tout défi du Togo AI Lab.
Le livrable type est un **dashboard Streamlit** (`.zip`) + un **rapport PPTX**
(10 slides max), notés sur 20 points : ergonomie/navigation, pertinence
analytique, richesse des interactions et qualité du rapport (barème détaillé
dans `references/06-evaluation-criteres.md`).

## Règle d'or

Toujours partir des **jeux de données officiels du défi** (ressources listées
dans l'API du challenge), puis les **enrichir** avec des sources ouvertes
complémentaires clairement documentées. Ne jamais inventer de donnée :
signaler les limites méthodologiques dans le dashboard et le rapport.

## Workflow en 7 phases

1. **Cadrer le défi** — récupérer problème, objectifs, critères, ressources
   via l'API `https://admin.datalab.gouv.tg/api/challenges/<slug>` (voir
   `references/01-donnees-ouvertes-togo.md`). Rédiger `DEFI.md`
   (objectifs officiels + objectifs élargis) — modèle dans
   `templates/DEFI.md`, exemple complet dans `examples/defi2/DEFI.md`.
2. **Télécharger les données** — `data/raw/` alimenté par un script
   reproductible (`templates/download_geodata.py` pour le géoportail ;
   `examples/defi2/download_temperatures.py` pour une API REST classique).
   Ne jamais charger une donnée à la main sans tracer l'URL et la date.
3. **Construire le pipeline** — `src/analyze.py` : charge `data/raw/`,
   nettoie, calcule les KPI dérivés, exporte **un seul**
   `data/processed/indicators.json` + les GeoJSON d'`dashboard/assets/`.
   Détails : `references/02-pipeline-analyse.md`.
4. **Construire le dashboard** — `dashboard/app.py`, Streamlit, charte Togo
   AI Lab, 8–12 vues, **navigation paresseuse** (`st.segmented_control` stylé
   en onglets : seule la vue active est calculée → chargement ~1–2 s), filtres
   en sidebar, cartes Folium (OpenStreetMap par défaut, sélecteur de calques),
   exports CSV et notes méthodologiques. Détails :
   `references/03-dashboard-streamlit.md`.
5. **Générer le rapport** — `src/build_pptx.py` : 10 slides 16:9, palette
   officielle, figures Matplotlib DPI 200, export PDF via LibreOffice.
   Détails : `references/04-rapport-pptx.md`.
6. **Vérifier et documenter** — lancer `streamlit run app.py`, vérifier
   chaque onglet, mettre à jour `README.md` (installation, structure,
   limites méthodologiques) et `DEFI.md`.
7. **Packager la soumission** — ZIP ≤ 20 Mo conforme à
   `references/05-soumission.md` (structure validée sur le Défi 2 :
   `app.py` + `dashboard/` + `data/processed/` + `README.md` + `DEFI.md`).

## Structure de projet attendue

```text
mon_defi/
├── app.py                      # Lanceur Streamlit Cloud → dashboard/app.py
├── requirements.txt            # deps de la racine
├── README.md                   # installation, structure, limites
├── DEFI.md                     # problème, objectifs officiels + élargis
├── src/
│   ├── analyze.py              # pipeline data/raw → data/processed/indicators.json
│   ├── build_pptx.py           # rapport 10 slides
│   └── build_rapport.py        # wrapper runpy vers build_pptx.py
├── data/
│   ├── raw/                    # sources brutes (non versionnées si volumineuses)
│   └── processed/indicators.json
├── dashboard/
│   ├── app.py                  # application Streamlit
│   ├── requirements.txt
│   └── assets/                 # logo, favicon, geojson, csv légers
├── reports/rapport.pptx        # + rapport.pdf généré
└── .streamlit/config.toml      # thème Teal
```

## Charte officielle (à respecter partout)

| Rôle | Couleur | Hex |
|------|---------|-----|
| Primaire (teal) | fond hero, titres | `#0B4F4A` |
| Teal foncé | fonds sombres | `#073834` |
| Or (gold) | accents, filets, cibles | `#F4B400` |
| Turquoise | séries secondaires | `#14877D` |
| Orange | alertes, rural | `#D9622B` |
| Violet | 4e série | `#7A4FA0` |
| Encre | texte | `#16302C` |
| Gris | texte secondaire | `#5D726E` |
| Fond | page dashboard | `#F3F6F5` |

Polices : **Poppins** (corps), **Space Grotesk** (titres), fallback
`DejaVu Sans` pour Matplotlib/PPTX. Logo : `dashboard/assets/logo-datalab.png`
(copiable depuis `examples/defi2/dashboard/assets/`).

## Règles de contenu qui font gagner des points

- **Interprétation sous chaque graphique** : composant `chart_insight()`
  (badge + constat chiffré + 3–5 puces) et `interpretation()`/`note()`/
  `alert_box()` pour les constats, limites et vigilances.
- **Triple langue** fr / en / ee : dictionnaires `TRANSLATIONS` + `PHRASES`,
  fonction `tx()` ; ne jamais coder un libellé en dur dans un graphique.
- **Filtres sidebar** avec clés `st.session_state` préfixées `filter_*` et
  bouton de réinitialisation qui `pop()` les clés puis `st.rerun()`.
- **Traçabilité** : chaque onglet cite ses sources (`source_caption`), la
  diapositive 10 contient un plan d'action en 5 piliers chiffrés.
- **Honnêteté méthodologique** : un onglet « Méthodologie » liste datasets,
  formules, limites et reproductibilité (voir `examples/defi2`).

## Pièges vécus à éviter (checklist)

1. **Folium — `LayerControl` en dernier** : ajouté avant les couches, il casse
   le JS (`Cannot read properties of undefined (reading 'setZIndex')`) et
   *aucune* couche ne s'affiche. Toujours `add_layer_control(m)` après tous les
   `FeatureGroup`/`Choropleth`. Vérifier au navigateur headless (Playwright) :
   `pageerror` doit être vide.
2. **Tuiles** : CartoDB exige une clé API → utiliser Esri Light Gray Canvas
   (`.../Canvas/World_Light_Gray_Base/...`) + OpenStreetMap, sans clé.
3. **CRS des rasters** : `zonal_stats` et `rasterize` exigent des géométries
   dans le CRS du raster (EPSG:4326), pas en UTM. Convertir les unions de
   buffers AVANT rasterisation (sinon résultat 0).
4. **`Resampling.sum` impossible en lecture** : lire en plein puis
   `reshape(h//s, s, w//s, s).sum()`, ou `average × s²`.
5. **Findex / World Bank** : pour les codes questionnaire (`mobileaccount.t.d`,
   `fin14a`…), `countryiso3code` est vide → repli sur `row["country"]["id"]`.
6. **Géométries cantonales** : `subdivisions.json` a `geometrie: null` ; les
   polygones viennent de l'indicateur cantonal ou d'une couche dédiée.
7. **Indicateurs cantonaux** : `get_indicateur_calcules_sur_couche` renvoie un
   GeoJSON de ~396 cantons avec `valeur` — mines d'or pour zones blanches,
   mobile money, postes, marchés, etc.
8. **Séries très asymétriques** (densité) : choroplèthe illisible en échelle
   linéaire → classes par quantiles (`bins=`).
9. **Perf** : 20 000 marqueurs Folium = page morte → `HeatMap` ; et ne pas
   rendre 11 onglets d'un coup (navigation paresseuse).
10. **Overlay de chargement** : ne l'afficher qu'au premier chargement
    (`st.session_state["_app_booted"]`), sinon il clignote à chaque interaction.
11. **Cohérence des chiffres** dashboard ↔ rapport : recalculer dans
    `build_pptx.py` depuis `indicators.json` (jamais de valeur recopiée) et
    relire les cartes KPI (erreurs vécues : 18 788 vs 19 129, scénarios).
12. **Barème** : ajouter au moins un export CSV (critère interactions) et un
    bloc méthodologie/limites **dans le rapport** (critère rapport).

## Ressources du skill

- `references/00-workflow.md` — checklist détaillée des 7 phases.
- `references/01-donnees-ouvertes-togo.md` — portails, API et recettes
  d'extraction (datalab, geodata, indicateurs cantonaux, WorldPop, World Bank
  + Findex, OWID, NASA POWER…).
- `references/02-pipeline-analyse.md` — conventions `analyze.py`, analyses
  raster, Gini, optimisation gloutonne.
- `references/03-dashboard-streamlit.md` — architecture du dashboard,
  navigation paresseuse, Folium, CSS métriques, exports.
- `references/04-rapport-pptx.md` — construction du rapport 10 slides,
  cohérence des chiffres et bloc méthodologie.
- `references/05-soumission.md` — packaging et pièges à éviter.
- `references/06-evaluation-criteres.md` — barème officiel, grille
  d'auto-évaluation et quick wins.
- `templates/` — fichiers de départ prêts à adapter
  (`geo_helpers.py` : population raster, buffers, optimisation, bins).
- `examples/defi2/` — implémentation de référence (énergie) : dashboard
  2 803 lignes, pipeline, rapport, DEFI.md, README.md, ZIP de soumission.
- `examples/eco_num/` — implémentation de référence récente (économie
  numérique) : dashboard 11 vues avec navigation paresseuse, pipeline
  WorldPop/indicateurs cantonaux/Findex, rapport 10 slides.

## Démarrage express (nouveau défi)

```bash
SK=.agents/skills/togo-ai-lab-challenge
mkdir -p mon_defi/{src,data/raw,data/processed,dashboard/assets,reports,.streamlit}
cp $SK/templates/app_launcher.py mon_defi/app.py
cp $SK/templates/config.toml mon_defi/.streamlit/config.toml
cp $SK/templates/requirements.txt mon_defi/requirements.txt
cp $SK/templates/analyze_template.py mon_defi/src/analyze.py
cp $SK/templates/build_pptx_template.py mon_defi/src/build_pptx.py
cp $SK/templates/geo_helpers.py mon_defi/src/geo_helpers.py
cp $SK/templates/download_geodata.py mon_defi/data/download_geodata.py
cp $SK/templates/{DEFI.md,README.md} mon_defi/
python3 mon_defi/src/analyze.py && python3 mon_defi/src/build_pptx.py
streamlit run mon_defi/app.py
```

Adapter ensuite : `DATASETS` dans `download_geodata.py`, les fonctions
`load_*` d'`analyze.py`, puis repartir d'`examples/eco_num/dashboard/app.py`
(navigation paresseuse + cartes + exports) ou d'`examples/defi2/dashboard/app.py`.

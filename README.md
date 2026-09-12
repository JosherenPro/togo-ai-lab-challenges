# Togo AI Lab — Data Challenges (monorepo)

Dépôt général regroupant les participations aux **Data Challenges du Togo AI Lab**
(datalab.gouv.tg) et l'outillage réutilisable pour les prochains défis.

## Défis réalisés

| Thème | Défi | Dossier | Livrables |
|-------|------|---------|-----------|
| Environnement | Défi 1 — Accès à l'eau potable au Togo | racine (`/`) | Dashboard Streamlit · `reports/rapport.pptx` + PDF |
| Environnement | Défi 2 — Énergie & transition écologique | `defi2/` | Dashboard Streamlit · rapport PPTX + PDF |
| Économie numérique | Défi 1 — Connectivité & inclusion numérique | `eco_num/def1/` | Dashboard Streamlit 11 vues (fr/en/ee) · rapport 10 slides |

Chaque projet suit la même architecture : `app.py` (lanceur), `dashboard/app.py`
(application), `src/analyze.py` (pipeline `data/raw → data/processed`),
`src/build_pptx.py` (rapport), `data/download_*.py` (sources), `DEFI.md`
(problème + objectifs officiels et élargis), `README.md` (installation, limites).

---

## 1. Économie numérique — Défi 1 (dossier `eco_num/def1/`)

Diagnostic territorial de la connectivité et de l'inclusion numérique : 90 agences
télécom, 19 788 points mobile money, 396 cantons croisés à WorldPop 2020.

Points clés : 34 cantons et 694 317 habitants en zone blanche ; **+214 319
personnes couvertes** par l'optimisation du placement de 300 agents ; écart de
genre mobile money de 26 points (Global Findex 2024).

```bash
cd eco_num/def1
pip install -r requirements.txt
python3 data/download_geodata.py        # couches officielles du défi
python3 data/download_complementary.py  # WorldPop, indicateurs cantonaux, World Bank/Findex
python3 src/analyze.py                  # data/raw → data/processed/indicators.json
python3 src/build_pptx.py               # reports/rapport.pptx + PDF
streamlit run app.py
```

Sources : géoportail national (PRISE 2021/2022, licence CC-BY 4.0), WorldPop 2020,
Banque mondiale (WDI + Global Findex).

## 2. Énergie & Transition Écologique — Défi 2 (dossier `defi2/`)

Diagnostic data-driven de l'accès à l'électricité, de la cuisson propre et des
53 forêts classées, avec scénarios 2030.

```bash
cd defi2
pip install -r requirements.txt
python3 src/analyze.py
python3 src/build_pptx.py
streamlit run app.py
```

## 3. Accès à l'eau potable — Défi 1 Environnement (racine)

Projet analytique construit à partir des données ouvertes TdE, COSO, INSEED et
ISRI-TG.

```bash
pip install -r requirements.txt
python3 src/analyze.py     # régénère les indicateurs
streamlit run app.py
```

**Limite méthodologique** : les données TdE et COSO ne publient pas les états
« fonctionnel », « en panne » et « abandonné ». Le score COSO sert uniquement à
cibler les premières visites terrain et devra être remplacé par des observations
répétées pour produire un taux régional fiable.

---

## Outillage réutilisable pour les prochains défis

- `.agents/skills/togo-ai-lab-challenge/` — **playbook complet** : API des
  challenges Togo AI Lab et du géoportail, pipeline d'analyse type, dashboard
  Streamlit (fr/en/ee, cartes Folium, interprétations), rapport PPTX 10 slides,
  packaging de soumission, templates et exemple complet du Défi 2.
- `.agents/skills/bklit-ui/`, `data/skills/` — skills de data-visualisation/UI.

## Conventions du monorepo

- Un dossier par thème puis par défi (`<theme>/<defi>/`).
- Ne jamais committer les données brutes volumineuses (`data/raw/`) : elles sont
  régénérables via `data/download_*.py` (règles dans les `.gitignore`).
- Toujours documenter sources, licences et limites méthodologiques dans
  `DEFI.md` / `README.md` et dans l'onglet « Méthodologie » du dashboard.
- Rapports finaux conservés dans `reports/` (`.pptx` + `.pdf`).

## Données ouvertes utilisées

Géoportail national (geodata.gouv.tg) · Togo AI Lab (datalab.gouv.tg) ·
WorldPop · Banque mondiale (WDI, Global Findex) · OWID · NASA POWER ·
CCNUCC / Climate Watch · EDGAR · ODEF.

## Licence

Code : MIT · Données : CC-BY 4.0 (sources open data)

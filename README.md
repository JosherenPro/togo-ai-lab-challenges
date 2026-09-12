# Togo AI Lab — Data Challenges (monorepo)

Dépôt général regroupant les participations aux **Data Challenges du Togo AI Lab**
(datalab.gouv.tg) et l'outillage réutilisable pour les prochains défis.

## Structure du dépôt

```text
.
├── dashboards/
│   ├── defi1/                 # Environnement — Accès à l'eau potable (Streamlit)
│   │   ├── app.py             # lanceur Streamlit
│   │   ├── dashboard/         # application + assets (carte, KPI)
│   │   ├── src/analyze.py     # pipeline d'analyse
│   │   ├── data/              # données sources (TdE, COSO, INSEED, ISRI-TG)
│   │   └── reports/           # rapport final (.pptx + .pdf)
│   └── defi2/                 # Environnement — Énergie & transition écologique
│       ├── app.py
│       ├── dashboard/         # dashboard 9 onglets (fr/en/ee)
│       ├── src/               # analyze.py + build_pptx.py
│       ├── data/              # sources (World Bank, ANAMET, CCNUCC, EDGAR, ODEF…)
│       ├── reports/           # rapport 10 slides
│       └── DEFI.md            # problème + objectifs officiels et élargis
├── eco_num/
│   └── def1/                  # Économie numérique — Connectivité & inclusion
│       ├── dashboard/         # dashboard 11 vues (fr/en/ee)
│       ├── src/               # pipeline WorldPop/Findex + rapport 10 slides
│       ├── data/              # géoportail, WorldPop, World Bank
│       └── reports/
├── .agents/skills/            # skills réutilisables (playbook, UI)
├── data/skills/               # skills complémentaires
└── README.md
```

## Défis réalisés

| Thème | Défi | Dossier | Livrables |
|-------|------|---------|-----------|
| Environnement | Défi 1 — Accès à l'eau potable au Togo | `dashboards/defi1/` | Dashboard Streamlit · rapport PPTX + PDF |
| Environnement | Défi 2 — Énergie & transition écologique | `dashboards/defi2/` | Dashboard Streamlit · rapport PPTX + PDF |
| Économie numérique | Défi 1 — Connectivité & inclusion numérique | `eco_num/def1/` | Dashboard Streamlit 11 vues (fr/en/ee) · rapport 10 slides |

Chaque projet suit la même architecture : `app.py` (lanceur), `dashboard/app.py`
(application), `src/analyze.py` (pipeline `data/raw → data/processed`),
`src/build_pptx.py` (rapport), `data/download_*.py` (sources), `DEFI.md`
(problème + objectifs officiels et élargis), `README.md` (installation, limites).

---

## 1. Environnement — Défi 1 : Accès à l'eau potable (`dashboards/defi1/`)

Projet analytique construit à partir des données ouvertes TdE, COSO, INSEED et
ISRI-TG.

```bash
cd dashboards/defi1
pip install -r requirements.txt
python3 src/analyze.py     # régénère les indicateurs
streamlit run app.py
```

**Limite méthodologique** : les données TdE et COSO ne publient pas les états
« fonctionnel », « en panne » et « abandonné ». Le score COSO sert uniquement à
cibler les premières visites terrain et devra être remplacé par des observations
répétées pour produire un taux régional fiable.

## 2. Environnement — Défi 2 : Énergie & Transition Écologique (`dashboards/defi2/`)

Diagnostic data-driven de l'accès à l'électricité, de la cuisson propre et des
53 forêts classées, avec scénarios 2030.

```bash
cd dashboards/defi2
pip install -r requirements.txt
python3 src/analyze.py
python3 src/build_pptx.py
streamlit run app.py
```

## 3. Économie numérique — Défi 1 (`eco_num/def1/`)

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

---

## Outillage réutilisable pour les prochains défis

- `.agents/skills/togo-ai-lab-challenge/` — **playbook complet** : API des
  challenges Togo AI Lab et du géoportail, pipeline d'analyse type, dashboard
  Streamlit (fr/en/ee, cartes Folium, navigation paresseuse), rapport PPTX
  10 slides, packaging de soumission, templates (`geo_helpers.py`) et exemples
  complets des Défis 2 (énergie) et Économie numérique.
- `.agents/skills/bklit-ui/`, `data/skills/` — skills de data-visualisation/UI.

## Conventions du monorepo

- Les dashboards Environnement sont rangés dans `dashboards/defiN/` ; les autres
  thèmes suivent `<theme>/<defi>/` (ex. `eco_num/def1/`).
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

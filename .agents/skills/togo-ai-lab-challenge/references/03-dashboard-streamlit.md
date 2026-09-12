# Dashboard Streamlit — architecture de référence

Fichier complet : `examples/defi2/dashboard/app.py` (2 803 lignes).
Adapter, ne pas repartir de zéro. Version de Streamlit : **1.57.0**.

## 1. En-tête et chargement

```python
import base64, json
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium   # si cartes Folium
import folium

BASE = Path(__file__).resolve().parent
AST  = BASE / "assets"
DATA = BASE.parent / "data" / "processed" / "indicators.json"

st.set_page_config(
    page_title="<Titre> — Togo AI Lab",
    page_icon=str(AST / "opendata-favicon.png"),
    layout="wide",
    initial_sidebar_state="expanded",
)

LOGO_B64 = base64.b64encode((AST / "logo-datalab.png").read_bytes()).decode()
```

Palette (constantes réutilisées dans le CSS via f-strings) :

```python
C_TEAL="#0B4F4A"; C_GOLD="#F4B400"; C_TURQ="#14877D"; C_ORG="#D9622B"
C_PURP="#7A4FA0"; C_INK="#16302C"; C_MUTED="#5D726E"; C_BG="#F3F6F5"
COLORWAY = [C_TEAL, C_GOLD, C_TURQ, C_ORG, C_PURP]
```

## 2. Multilingue fr / en / ee

- `LANGUAGE_OPTIONS = {"Français":"fr","English":"en","Eʋegbe":"ee"}`.
- `TRANSLATIONS` : dictionnaire `clé -> {fr, en, ee}` pour les libellés
  structurants (hero, onglets, filtres, captions).
- `PHRASES[lang][texte_fr] = texte_traduit` pour les titres de graphiques et
  fragments injectés en HTML.
- `localize(value)` : traduit une chaîne via `PHRASES` si `LANG != "fr"`.
- `tx(key, **kwargs)` : renvoie la traduction d'une clé avec `.format()`.
- `RECOMMENDATIONS_I18N` + `recommendation_text(code, fr)` pour les cartes de
  recommandations.
- Sélecteur :

```python
selected = st.sidebar.selectbox(
    "Langue / Language / Gbegbɔgblɔ", list(LANGUAGE_OPTIONS),
    index=list(LANGUAGE_OPTIONS.values()).index(st.session_state.get("language_code","fr")),
    key="language_choice",
)
LANG = LANGUAGE_OPTIONS[selected]
st.session_state["language_code"] = LANG
```

> Toute chaîne visible passée dans `st.markdown(..., unsafe_allow_html=True)`
> doit passer par `localize()`/`tx()`, sinon elle restera en français.

## 3. CSS injecté (`<style>`)

Bloc `st.markdown(f"""<style>…</style>""", unsafe_allow_html=True)` avec :

- import Google Fonts **Poppins** + **Space Grotesk** puis
  `font-family: 'Poppins'` sur tout `div[data-testid="stMarkdownContainer"]` ;
- fond `.stApp` = `C_BG`, header Streamlit masqué (hauteur 0) mais boutons
  d'ouverture/fermeture de sidebar conservés et rendus visibles ;
- `.block-container` : padding `1.25rem 2.25rem 3rem`, `max-width: 100%` ;
- composants maison : `.hero-banner`, `.hero-eyebrow`, `.hero-logo-box`,
  `.sidebar-brand`, `.sidebar-kicker`, `.sidebar-label`, `.section-head`,
  `.insight-card`, `.interpretation`, `.note-limite`, `.alert-box`,
  `.rec-card` (+ `.badge`, `.body`), `.source-caption`, `.app-footer`,
  onglets `.stTabs` ;
- les couleurs CSS sont injectées par f-string avec les constantes Python
  (attention : doubler les accolades `{{ }}` dans le f-string).

## 4. Données et helpers

```python
@st.cache_data
def load_data(data_version=None):
    return json.loads(DATA.read_text())

data = load_data(DATA.stat().st_mtime_ns)  # invalidation auto au changement du JSON
kpis = data["kpis"]; series = kpis["series"]
```

Helpers graphiques (tous retournent une figure stylée) :

| Helper | Rôle |
|--------|------|
| `style_figure(fig, height)` | fond blanc, grilles douces, police Inter, `colorway` officiel |
| `section_h(t, icon=SVG_*)` | titre de section HTML avec icône SVG |
| `chart_insight(titre, puces, key_stat, badge)` | carte d'interprétation sous graphique |
| `interpretation(t)` / `note(t)` / `alert_box(t)` | encarts constat / limite / alerte |
| `bar(x, y, color, ...)` / `line_multi(...)` / `pie(...)` | graphiques Plotly standardisés |
| `render_folium(fmap, height)` | carte Folium embarquée avec hauteur forcée |

Exemple de composant clé :

```python
def chart_insight(title, bullets, key_stat=None, badge="ANALYSE DATA"):
    title = localize(title); bullets = [localize(b) for b in bullets]
    stat_html = f'<div class="insight-stat-pill">{key_stat}</div>' if key_stat else ""
    st.markdown(f"""
    <div class="insight-card">
      <div class="insight-header"><span class="insight-badge">{badge}</span>
      <span class="insight-title">{title}</span>{stat_html}</div>
      <div class="insight-body"><ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul></div>
    </div>""", unsafe_allow_html=True)
```

## 5. Sidebar et filtres

- Slider d'année, `multiselect` régions / stations / gaz / secteurs, avec
  `key="filter_*"`, valeurs par défaut = tout, et garde-fou
  `if not selected: selected = options`.
- Bouton de réinitialisation :

```python
if st.sidebar.button(tx("reset"), icon=":material/refresh:", width="stretch"):
    for key in ("filter_year","filter_regions","filter_stations", ...):
        st.session_state.pop(key, None)
    st.rerun()
```

- Captions : nombre de forêts, villes, datasets + lien
  `<a href="https://datalab.gouv.tg">datalab.gouv.tg</a>`.

## 6. Onglets (structure type 10 onglets)

```python
tabs = st.tabs(TRANSLATIONS["tabs"][LANG])  # liste par langue
```

| # | Onglet | Contenu attendu |
|---|--------|-----------------|
| 1 | Vue d'ensemble | 5 métriques + trajectoire comparée + 2 graphiques + insights |
| 2 | Axe objectif 1 | série historique + gap territorial + KPI cards |
| 3 | Axe objectif 2 | répartition, croisement sectoriel, comparatif |
| 4 | Axe objectif 3 | inventaire, décomposition, benchmark régional |
| 5 | Axe objectif 4 | profils, cartes, corrélations |
| 6 | Cartographie | Folium, choroplèthe, points, filtres régionaux, export CSV |
| 7 | Axe objectif 5 | potentiel/benchmark, matrice |
| 8 | Scénarios 20XX | 3 trajectoires + matrice coût-bénéfice (`st.dataframe`) |
| 9 | Recommandations | 5 piliers, cartes `.rec-card` avec badges A1/B1…, chiffrées et portées |
| 10 | Méthodologie | tableaux datasets/formules (markdown), limites (`note`), reproductibilité |

Chaque onglet se termine par le `source_caption("<producteur> · <période>")`.

## 7. Cartographie Folium

```python
fmap = folium.Map(location=[8.6, 0.9], zoom_start=7, tiles="CartoDB positron")
folium.GeoJson(geojson, style_function=..., tooltip=...).add_to(fmap)
for _, r in points.iterrows():
    folium.CircleMarker([r.lat, r.lon], radius=4, color=C_ORG,
                        fill=True, popup=...).add_to(fmap)
render_folium(fmap, height=520)
```

`render_folium` force la hauteur du HTML Folium pour éviter les cartes
écrasées, et `st.components.v1.html(html, height=height+6)` l'intègre.

## 8. Pied de page

Bloc `.app-footer` avec titre du défi et phrase localisée en 3 langues.

## 9. Vérifications avant packaging

- `streamlit run app.py` : zéro exception dans la console, chaque onglet
  s'affiche en fr/en/ee.
- Filtres : changement de région/année repercute cartes et graphiques.
- `data/processed/indicators.json` présent dans le ZIP ; le dashboard ne lit
  jamais `data/raw/`.
- Poids du ZIP ≤ 20 Mo (le JSON et les GeoJSON légers suffisent).
- `width="stretch"` pour `st.button`/`st.dataframe` (API Streamlit ≥ 1.49).

## Navigation paresseuse (chargement ~1–2 s)

Remplacer `st.tabs` (qui calcule les 11 vues à chaque rerun) par un
`st.segmented_control` : seule la vue active s'exécute.

```python
_views = TRANSLATIONS["tabs"][LANG]
_selected = st.segmented_control(
    "Vue", options=list(range(len(_views))), format_func=lambda i: _views[i],
    default=0, key="active_view", label_visibility="collapsed",
)
active = _selected if isinstance(_selected, int) else 0
...
if active == 0: ...   # remplacer les blocs "with tabs[0]:"
```

- Options = **indices** + `format_func` → le choix survit au changement de langue.
- Flèches ◀ ▶ : boutons avec `on_click` qui modifient `st.session_state["active_view"]`
  (modifier l'état d'un widget n'est autorisé que dans un callback).
- Compteur « vue X / N » + libellé « N vues thématiques — la barre défile ».
- Style « onglets » via CSS ciblant `div[data-testid="stButtonGroup"]` et
  `button[data-testid="stBaseButton-segmented_controlActive"]` (barre blanche
  arrondie, actif en dégradé teal, `flex: 0 0 auto` pour les libellés complets).

**Overlay de chargement** (une seule fois, avec logo base64) :

```python
_first_load = not st.session_state.get("_app_booted", False)
_loading = st.empty() if _first_load else None
if _first_load:
    _loading.markdown("<div class='loading-overlay'>…</div>", unsafe_allow_html=True)
...
if _loading is not None:
    _loading.empty()
    st.session_state["_app_booted"] = True
```

## Folium — pièges et bonnes pratiques

1. **Toujours** `folium.LayerControl(...)` **après** toutes les couches :
   sinon JS error `setZIndex` et aucun calque ne s'affiche.
2. Fonds sans clé API : Esri Light Gray Canvas + OpenStreetMap
   (`overlay=False`, `show=` selon préférence). CartoDB exige une clé.
3. Pour les milliers de points : `folium.plugins.HeatMap` (pas 4 000
   `CircleMarker`).
4. Choroplèthes : `folium.Choropleth(geo_data=…, data=…, columns=…,
   key_on="feature.properties.canton_id", bins=…)` + `GeoJsonTooltip`.
   Pour les séries asymétriques (densité), `bins` par quantiles :
   `dens.quantile([.2,.4,.6,.8,.95])`.
5. Tester au navigateur headless (Playwright) :
   `page.on("pageerror", …)` doit rester vide, et vérifier qu'une capture
   montre bien polygones + points.

## CSS utile

- **Cartes métriques de même hauteur** (avec ou sans sous-texte) :

```css
div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"]:has(div[data-testid="stMetric"]) {
    height: 100% !important;
}
div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"]:has(div[data-testid="stMetric"]) > div[data-testid="stElementContainer"] {
    height: 100% !important;
}
div[data-testid="stMetric"] {
    height: 100% !important; min-height: 116px !important;
    display: flex !important; flex-direction: column !important; justify-content: center !important;
}
```

- Légende sous carte : `.map-legend` (fond blanc, bordure, pastilles ● colorées).
- Repères de navigation : `.nav-hint`, `.nav-position`.

## Exports (critère interactions)

```python
st.download_button(
    tx("export_cantons"),
    data=cantons.drop(columns=["geometry"], errors="ignore")
             .to_csv(index=False).encode("utf-8-sig"),   # BOM pour Excel
    file_name="cantons_filtres.csv", mime="text/csv", key="dl_cantons",
)
```

Placer au moins 3 exports : données filtrées, zones prioritaires, résultats
d'optimisation. Vérifier le téléchargement réel avec Playwright
(`expect_download`).

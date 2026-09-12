# Pipeline d'analyse — conventions `src/analyze.py`

## Rôle

Transformer `data/raw/*` en **un seul artefact consommable** :
`data/processed/indicators.json` (+ `dashboard/assets/*.geojson`).
Le dashboard et le rapport PPTX ne lisent **que** ce JSON.

## Squelette

```python
"""Pipeline d'analyse — Défi N : <thème> au Togo."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT  = Path(__file__).resolve().parents[1]
RAW   = ROOT / "data" / "raw"
OUT   = ROOT / "data" / "processed"
ASSETS = ROOT / "dashboard" / "assets"
OUT.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

def load_<source>() -> pd.DataFrame:
    """Charge et nettoie une source. Documenter producteur + URL."""
    ...

def compute_derived(df) -> dict:
    """Calcule les KPI, séries et estimations dérivées."""
    ...

def main() -> None:
    print("→ Chargement des données…")
    ...
    payload = {"kpis": kpis, "<table>": df.to_dict(orient="records"), ...}
    (OUT / "indicators.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

if __name__ == "__main__":
    main()
```

Modèle exécutable : `templates/analyze_template.py`.
Implémentation complète : `examples/defi2/src/analyze.py` (8 sources,
KPI, séries, export GeoJSON/GPKG, GeoDataFrame via `geopandas`).

## Conventions éprouvées

1. **Une fonction par source**, nommée `load_*`, retournant un `DataFrame`
   propre aux colonnes normalisées (`year`, `value`, `region`, …).
2. **`compute_derived`** centralise :
   - KPI instantanés (`*_total`, `*_urbain`, `*_rural`, gaps) ;
   - séries temporelles `[{year, value}]` triées et dédupliquées ;
   - estimations explicitement indicatives (facteurs cités en commentaire).
3. **Fonction utilitaire `get(code, year=None)`** pour extraire la dernière
   valeur disponible d'un indicateur, et `get_series(code)` pour les
   trajectoires — voir `examples/defi2/src/analyze.py:197`.
4. **Ne jamais saisir en dur un chiffre qui existe dans les données** :
   toujours dériver (le jury compare dashboard et rapport).
5. **Géospatial** :
   - points : exporter les colonnes utiles en GeoJSON via `to_json()`
     (`orient="records"`) ou un `GeoDataFrame.to_file(..., driver="GPKG")` ;
   - polygones : simplifier si nécessaire, CRS `EPSG:4326` ;
   - centroïdes : `gdf.geometry.centroid` pour les étiquettes.
6. **Arrondis** : `round(x, 1)` pour les taux, `2` pour les prix, entiers
   pour les dénombrements.
7. **Robustesse** : `try/except` autour des exports géospatiaux optionnels
   avec message `! Warning`, pour que le pipeline ne casse jamais.
8. **Traçabilité console** : imprimer le nombre de lignes/entités chargées
   pour chaque source (preuve d'exécution dans les rapports).

## Schéma JSON type (Défi 2)

```json
{
  "kpis": {
    "last_year": 2022,
    "elec_total": 57.2, "elec_urbain": 96.0, "elec_rural": 25.0,
    "elec_gap": 71.0,
    "pop_total": 8849000,
    "series": {"elec_total": [{"year": 1998, "value": 17.0}, ...]}
  },
  "temperatures": [{"year": 2013, "month": 1, "ville": "Lomé", "value": 27.1}],
  "emissions": [],
  "protected_areas": [],
  "regional_benchmark": [],
  "solar_potential": {}
}
```

Le dashboard fait `data["kpis"]["series"]`, `pd.DataFrame(data["emissions"])`, etc.

## Checklist avant de passer au dashboard

- [ ] `python3 src/analyze.py` s'exécute sans erreur et sans warning bloquant.
- [ ] `indicators.json` pèse < 1 Mo (sinon alléger : arrondis, colonnes utiles).
- [ ] Chaque graphique prévu a sa série dans le JSON.
- [ ] Les GeoJSON d'assets sont valides (`python3 -m json.tool`).
- [ ] Aucune valeur codée en dur ne subsiste dans les commentaires/TODO.

## Analyses géospatiales avancées (éprouvées)

Helpers prêts à l'emploi : `templates/geo_helpers.py`.

### Population par polygone (WorldPop + GeoPandas)

```python
from rasterstats import zonal_stats
# Les géométries DOIVENT être dans le CRS du raster (EPSG:4326), pas en UTM.
stats = zonal_stats(cantons.geometry, str(POP_TIF), stats=["sum"])
cantons["population"] = [int(round(s["sum"] or 0)) for s in stats]
```

### Population dans un rayon autour de points (buffers)

```python
import rasterio
from rasterio.features import rasterize
from shapely.ops import unary_union

union = unary_union(points.to_crs(32631).geometry.buffer(rayon_km * 1000).tolist())
union = gpd.GeoSeries([union], crs=32631).to_crs(4326).iloc[0]  # CRS du raster !
with rasterio.open(POP_TIF) as src:
    mask = rasterize([(union, 1)], out_shape=(src.height, src.width),
                     transform=src.transform, fill=0).astype(bool)
    arr = src.read(1).astype("float64")
    arr[arr < 0] = 0.0
    part = arr[mask].sum() / arr.sum() * 100
```

**Piège vécu** : oublier `.to_crs(4326)` donne 0 % (masque hors raster).

Agrégation raster → grille grossière (~400 m) sans `Resampling.sum`
(indisponible en lecture) :

```python
arr = src.read(1); arr[arr < 0] = 0
pop = arr[:h2*s, :w2*s].reshape(h2, s, w2, s).sum(axis=(1, 3))
```

### Optimisation du déploiement (max-couverture gloutonne)

Objectif type : « où placer 300 nouveaux agents mobile money ? ».

1. Grille de population (~400 m) + masque de couverture existante
   (`rasterize` des buffers 1 km), `uncovered = pop hors masque`.
2. Bénéfice = convolution de `uncovered` avec un noyau disque
   (`scipy.signal.fftconvolve`) pour chaque candidat (ex. les marchés publics).
3. Sélection itérative du meilleur candidat ; après chaque choix, retirer la
   population couverte et mettre à jour le bénéfice **localement** (± 2 rayons).
4. Exporter les sites + courbe de rendement décroissant
   (`25/50/100/200/300 sites → population nouvellement couverte`).

Résultat vécu (Togo) : 300 agents = **+214 319 personnes**, couverture 1 km de
68,6 % → 71,2 % ; les 25 premiers sites ≈ 45 % du gain.

### Inégalités spatiales (Gini / Lorenz)

```python
vals = np.sort(cantons["n_mobile_money"].to_numpy(float))
gini = 2 * np.sum(np.arange(1, n+1) * vals) / (n * vals.sum()) - (n + 1) / n
```
Utile aussi : part du top 10 % de cantons, cantons en monopole opérateur.

### Marchés sans point mobile money (jointure buffer)

```python
mk = marches.to_crs(32631)
mm_buf = unary_union(mm.to_crs(32631).geometry.buffer(1000).tolist())
joints = gpd.sjoin(mk, gpd.GeoDataFrame(geometry=[mm_buf], crs=32631),
                   how="left", predicate="intersects")
covered = joints[~joints["index_right"].isna()].index.unique()  # index, pas colonne
```

### Findex (parseur robuste)

```python
iso = row.get("countryiso3code") or (row.get("country") or {}).get("id", "")
if not iso: continue
```

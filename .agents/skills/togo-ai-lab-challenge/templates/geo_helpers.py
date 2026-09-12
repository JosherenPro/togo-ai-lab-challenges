"""Helpers géospatiaux réutilisables pour les défis Togo AI Lab.

Fonctions éprouvées sur le Défi 1 Économie numérique :
population WorldPop par polygone, couverture de population par buffers,
optimisation gloutonne du déploiement, inégalités (Gini/Lorenz), bins de
choroplèthe.

Dépendances : geopandas, shapely, rasterio, rasterstats, scipy, numpy, pandas.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.ops import unary_union

# Adapter ces chemins au projet
POP_TIF = Path("data/raw/population/tgo_ppp_2020_UNadj_constrained.tif")
CRS_METRIC = 32631  # UTM 31N (Togo)


# ---------------------------------------------------------------------------
# Population
# ---------------------------------------------------------------------------
def add_population_by_polygon(polygons: gpd.GeoDataFrame,
                              raster: Path | None = None) -> gpd.GeoDataFrame:
    """Population WorldPop sommée par polygone (cantons, communes…).

    Les géométries doivent être en EPSG:4326 (CRS du raster), pas en UTM.
    """
    from rasterstats import zonal_stats

    raster = Path(raster) if raster else POP_TIF
    if polygons.crs is None or polygons.crs.to_epsg() != 4326:
        polygons = polygons.to_crs(4326)
    stats = zonal_stats(polygons.geometry, str(raster), stats=["sum"])
    out = polygons.copy()
    out["population"] = [int(round(s["sum"] or 0)) for s in stats]
    return out


def population_in_buffers(points: gpd.GeoDataFrame, radius_km: float,
                          raster: Path | None = None) -> dict:
    """Part de la population du raster située à moins de `radius_km` des points.

    Renvoie {"rayon_km", "population_couverte", "part_pct"}.
    """
    import rasterio
    from rasterio.features import rasterize

    raster = Path(raster) if raster else POP_TIF
    result = {"rayon_km": radius_km, "population_couverte": 0, "part_pct": 0.0}
    if points.empty:
        return result

    union = unary_union(points.to_crs(CRS_METRIC).geometry.buffer(radius_km * 1000).tolist())
    if union.is_empty:
        return result
    # IMPORTANT : reprojeter dans le CRS du raster avant rasterisation
    union = gpd.GeoSeries([union], crs=CRS_METRIC).to_crs(4326).iloc[0]

    with rasterio.open(raster) as src:
        mask = rasterize([(union, 1)], out_shape=(src.height, src.width),
                         transform=src.transform, fill=0).astype(bool)
        arr = src.read(1).astype("float64")
        arr[arr < 0] = 0.0
        covered = float(arr[mask].sum())
        total = float(arr.sum())

    result["population_couverte"] = int(round(covered))
    result["part_pct"] = round(covered / total * 100, 1) if total else 0.0
    return result


# ---------------------------------------------------------------------------
# Optimisation gloutonne max-couverture
# ---------------------------------------------------------------------------
def greedy_max_coverage(points_existants: gpd.GeoDataFrame,
                        candidats: gpd.GeoDataFrame,
                        k: int = 300, radius_km: float = 1.0,
                        raster: Path | None = None, scale: int = 4) -> dict:
    """Sélectionne k candidats maximisant la population nouvellement couverte.

    - points_existants : couverture déjà en place (buffers `radius_km`)
    - candidats : emplacements possibles (ex. marchés), géométries ponctuelles
    - renvoie {"k", "couverture_actuelle_pct", "couverture_finale_pct",
      "population_supplementaire", "sites", "curve"}
    """
    import rasterio
    from rasterio.features import rasterize
    from rasterio.transform import rowcol
    from scipy.signal import fftconvolve

    raster = Path(raster) if raster else POP_TIF
    if points_existants.empty or candidats.empty or not Path(raster).exists():
        return {}

    with rasterio.open(raster) as src:
        arr = src.read(1).astype("float64")
        arr[arr < 0] = 0.0
        h, w = arr.shape
        h2, w2 = h // scale, w // scale
        pop = arr[:h2 * scale, :w2 * scale].reshape(h2, scale, w2, scale).sum(axis=(1, 3))
        tr = src.transform * src.transform.scale(scale, scale)

    base = unary_union(points_existants.to_crs(CRS_METRIC).geometry
                       .buffer(radius_km * 1000).tolist())
    base = gpd.GeoSeries([base], crs=CRS_METRIC).to_crs(4326).iloc[0]
    covered = rasterize([(base, 1)], out_shape=(h2, w2), transform=tr,
                        fill=0).astype(bool)
    uncovered = np.where(covered, 0.0, pop)
    baseline_pct = round((1 - uncovered.sum() / pop.sum()) * 100, 1)

    px_m = abs(tr.a) * 111320
    r_cells = radius_km * 1000 / px_m
    kr = int(np.ceil(r_cells))
    yy, xx = np.mgrid[-kr:kr + 1, -kr:kr + 1]
    kernel = ((xx ** 2 + yy ** 2) <= r_cells ** 2).astype("float64")
    benefit = fftconvolve(uncovered, kernel, mode="same")

    cand = candidats.to_crs(4326).copy()
    cand["geometry"] = cand.geometry.representative_point()
    liste = []
    for idx, row in cand.iterrows():
        rr, cc = rowcol(tr, row.geometry.x, row.geometry.y)
        if 0 <= rr < h2 and 0 <= cc < w2:
            liste.append((idx, rr, cc))
    if not liste:
        return {}
    ben = np.array([benefit[rr, cc] for _, rr, cc in liste])

    selected = []
    gain = 0.0
    for _ in range(k):
        best = int(np.argmax(ben))
        if ben[best] <= 0:
            break
        idx, rr, cc = liste[best]
        rs = slice(max(0, rr - kr), min(h2, rr + kr + 1))
        cs = slice(max(0, cc - kr), min(w2, cc + kr + 1))
        ky = rs.start - (rr - kr); kx = cs.start - (cc - kr)
        kpatch = kernel[ky:ky + (rs.stop - rs.start), kx:kx + (cs.stop - cs.start)]
        patch = uncovered[rs, cs] * kpatch
        uncovered[rs, cs] -= patch
        gain += float(patch.sum())
        row = cand.loc[idx]
        selected.append({
            "rang": len(selected) + 1,
            "lat": round(row.geometry.y, 5), "lon": round(row.geometry.x, 5),
            "gain_hab": int(round(float(patch.sum()))),
            **{c: row.get(c, "—") for c in
               ("nom_localite", "canton_nom_bdd", "prefecture_nom_bdd", "region_nom_bdd")},
        })
        # mise à jour locale du bénéfice (± 2 rayons)
        rs2 = slice(max(0, rr - 2 * kr), min(h2, rr + 2 * kr + 1))
        cs2 = slice(max(0, cc - 2 * kr), min(w2, cc + 2 * kr + 1))
        delta = np.zeros((rs2.stop - rs2.start, cs2.stop - cs2.start))
        delta[rs.start - rs2.start:rs.start - rs2.start + patch.shape[0],
              cs.start - cs2.start:cs.start - cs2.start + patch.shape[1]] = patch
        benefit[rs2, cs2] -= fftconvolve(delta, kernel, mode="same")
        ben = np.array([benefit[a, b] for _, a, b in liste])

    final_pct = round((1 - uncovered.sum() / pop.sum()) * 100, 1)
    curve = []
    for step in (25, 50, 100, 200, 300):
        sub = selected[:step]
        if sub:
            g = sum(s["gain_hab"] for s in sub)
            curve.append({"sites": step, "population_supplementaire": g,
                          "couverture_pct": round(baseline_pct + g / pop.sum() * 100, 1)})
    return {
        "k": len(selected), "rayon_km": radius_km,
        "couverture_actuelle_pct": baseline_pct,
        "couverture_finale_pct": final_pct,
        "population_supplementaire": int(round(gain)),
        "sites": selected, "curve": curve,
    }


# ---------------------------------------------------------------------------
# Inégalités et choroplèthes
# ---------------------------------------------------------------------------
def gini(values) -> float:
    """Indice de Gini d'une distribution (0 = égal, 1 = concentré)."""
    vals = np.sort(np.asarray(values, dtype=float))
    n = len(vals)
    total = vals.sum()
    if n == 0 or total <= 0:
        return 0.0
    return float(2 * np.sum(np.arange(1, n + 1) * vals) / (n * total) - (n + 1) / n)


def lorenz(values, max_points: int = 60) -> list[dict]:
    """Courbe de Lorenz : [{"part_cantons": %, "part_points": %}, …]."""
    vals = np.sort(np.asarray(values, dtype=float))
    n = len(vals)
    total = vals.sum()
    if n == 0 or total <= 0:
        return []
    cum = np.cumsum(vals)
    step = max(1, n // max_points)
    pts = [{"part_cantons": round(i / n * 100, 1),
            "part_points": round(cum[i - 1] / total * 100, 1)}
           for i in range(1, n + 1, step)]
    pts.append({"part_cantons": 100.0, "part_points": 100.0})
    return pts


def quantile_bins(series: pd.Series, n: int = 5) -> list[float]:
    """Bornes de classes par quantiles pour un choroplèthe lisible (séries asymétriques)."""
    vals = pd.to_numeric(series, errors="coerce").dropna()
    if vals.empty:
        return []
    qs = [i / n for i in range(1, n)]
    bins = sorted(set([0.0] + vals.quantile(qs).round(1).tolist() + [float(vals.max()) + 1]))
    return bins

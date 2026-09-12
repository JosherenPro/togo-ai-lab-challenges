"""Pipeline d'analyse — Défi 1 : Économie numérique au Togo (Togo AI Lab).

Charge les 6 jeux de données officiels du géoportail + les sources
complémentaires (WorldPop 2020, indicateurs cantonaux du géoportail,
Banque mondiale), calcule les indicateurs dérivés et exporte :

  - data/processed/indicators.json    (consommé par le dashboard et le rapport)
  - dashboard/assets/cantons.geojson  (choroplèthes, géométries simplifiées)
  - dashboard/assets/agences.geojson  (agences Togocom / Moov)
  - dashboard/assets/mobile_money.geojson
  - dashboard/assets/datacenters.geojson
  - dashboard/assets/services.geojson (banques, micro-finance, poste, marchés)

Sources :
  1. Agences - Télécom                — campagne PRISE 2021/2022 (géoportail)
  2. Agences - Moov                   — campagne PRISE 2021/2022 (géoportail)
  3. Agences - Togocom                — campagne PRISE 2021/2022 (géoportail)
  4. Agences - CANAL+                 — campagne PRISE 2021/2022 (couche vide)
  5. Datacenter - Établissements      — campagne PRISE 2021/2022 (géoportail)
  6. Agents mobile money              — campagne PRISE 2021/2022 (géoportail)
  7. WorldPop 2020 (100 m, UNadj)     — population maillée
  8. Indicateurs cantonaux géoportail — couverture mobile, mobile money 1 km
  9. Banque mondiale                  — pénétration numérique régionale
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
GEO = RAW / "geodata"
WB = RAW / "worldbank"
POP_TIF = RAW / "population" / "tgo_ppp_2020_UNadj_constrained.tif"
OUT = ROOT / "data" / "processed"
ASSETS = ROOT / "dashboard" / "assets"
OUT.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

REGION_ORDER = ["Maritime", "Plateaux", "Centrale", "Kara", "Savanes"]
REGION_CODES = {"A": "Maritime", "B": "Plateaux", "C": "Centrale", "D": "Kara", "E": "Savanes"}
OPERATOR_COLORS = {"Togocom": "#0B4F4A", "Moov": "#F4B400"}


# ---------------------------------------------------------------------------
# 1. Cantons : géométries (indicateur géoportail) + noms (subdivisions) + valeurs
# ---------------------------------------------------------------------------
def load_cantons() -> gpd.GeoDataFrame:
    """Construit la couche canton avec noms administratifs et valeurs calculées."""
    with open(GEO / "indicateur_couverture_mobile.json", encoding="utf-8") as f:
        base = json.load(f)
    fc = json.loads(base["geojson"])

    rows = []
    for feat in fc["features"]:
        props = feat["properties"]
        cid = props["canton_id"]
        rows.append({
            "canton_id": cid,
            "region_code": cid[0],
            "prefecture_code": cid[:3],
            "commune_code": cid[:6],
            "couverture_mobile_pct": props.get("valeur"),
            "geometry": shape(feat["geometry"]),
        })
    gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs="EPSG:4326")
    gdf["region"] = gdf["region_code"].map(REGION_CODES)

    # Valeurs de référence complémentaires (mêmes cantons)
    for col, fname in [
        ("mm_1km_pct", "indicateur_mobile_money_1km.json"),
        ("togocom_5km_pct", "indicateur_togocom_5km.json"),
    ]:
        try:
            with open(GEO / fname, encoding="utf-8") as f:
                data = json.load(f)
            values = {
                ft["properties"]["canton_id"]: ft["properties"].get("valeur")
                for ft in json.loads(data["geojson"])["features"]
            }
            gdf[col] = gdf["canton_id"].map(values)
        except Exception as e:  # noqa: BLE001
            print(f"  ! Indicateur {fname} indisponible : {e}")
            gdf[col] = np.nan

    # Noms hiérarchiques depuis subdivisions.json (cantons sans géométrie)
    with open(GEO / "subdivisions.json", encoding="utf-8") as f:
        sub = json.load(f)
    names = {}
    for region in sub:
        for pref in region["prefectures"]:
            for commune in pref["communes"]:
                for canton in commune["cantons"]:
                    names[canton["id"]] = {
                        "canton": canton["nom"],
                        "commune": commune["nom"],
                        "prefecture": pref["nom"],
                        "region_nom": region["nom"],
                    }
    ndf = pd.DataFrame.from_dict(names, orient="index")
    ndf.index.name = "canton_id"
    gdf = gdf.merge(ndf, left_on="canton_id", right_index=True, how="left")
    # Repli : le canton indicateur peut ne pas figurer dans subdivisions.json
    for col in ("canton", "commune", "prefecture"):
        gdf[col] = gdf[col].fillna(gdf["canton_id"])
    gdf["region"] = gdf["region_nom"].fillna(gdf["region"])
    gdf = gdf.drop(columns=["region_nom"])

    invalid = ~gdf.geometry.is_valid
    if invalid.any():
        gdf.loc[invalid, "geometry"] = gdf.loc[invalid, "geometry"].buffer(0)

    gdf = gdf.to_crs(32631)  # UTM 31N pour les surfaces
    gdf["area_km2"] = gdf.geometry.area / 1e6
    return gdf.to_crs(4326)


# ---------------------------------------------------------------------------
# 2. Population WorldPop par canton
# ---------------------------------------------------------------------------
def add_population(cantons: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    from rasterstats import zonal_stats

    stats = zonal_stats(cantons.geometry, str(POP_TIF), stats=["sum"])
    cantons = cantons.copy()
    cantons["population"] = [int(round(s["sum"] or 0)) for s in stats]
    cantons["densite_hab_km2"] = (cantons["population"] / cantons["area_km2"]).round(1)
    return cantons


# ---------------------------------------------------------------------------
# 3. Points : agences, mobile money, datacenters, services d'appui
# ---------------------------------------------------------------------------
def _points_from_geojson(path: Path, extra: dict | None = None) -> gpd.GeoDataFrame:
    with open(path, encoding="utf-8") as f:
        fc = json.load(f)
    rows = []
    for feat in fc.get("features", []):
        if not feat.get("geometry"):
            continue
        props = dict(feat["properties"])
        if extra:
            props.update(extra)
        props["geometry"] = shape(feat["geometry"])
        rows.append(props)
    if not rows:
        return gpd.GeoDataFrame(columns=["geometry"], geometry="geometry", crs="EPSG:4326")
    return gpd.GeoDataFrame(rows, geometry="geometry", crs="EPSG:4326")


def load_points() -> dict[str, gpd.GeoDataFrame]:
    agences = _points_from_geojson(GEO / "agences_telecom.geojson")
    agences["operateur"] = agences["activite_categorie"].str.replace("Agence ", "", regex=False)
    agences["statut"] = agences["activite_statut"].str.strip("{} ").replace({"Nsp": "Non précisé"})
    agences["annee_creation"] = pd.to_numeric(
        agences["etab_creation_date"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce"
    )
    agences["jours_ouverture"] = agences["etab_jour"].str.count(",") + 1
    agences.loc[agences["etab_jour"].isin(["Néant", "Nsp"]), "jours_ouverture"] = 0

    mm = _points_from_geojson(GEO / "agents_mobile_money.geojson")
    mm["operateur"] = mm["operateur"].replace({"Nsp": "Non précisé"})
    mm["operateur_moov"] = mm["operateur"].isin(["Moov", "Moov, Togocom"])
    mm["operateur_togocom"] = mm["operateur"].isin(["Togocom", "Moov, Togocom"])
    mm["multi_operateur"] = mm["operateur"] == "Moov, Togocom"

    datacenters = _points_from_geojson(GEO / "datacenters.geojson")
    datacenters["annee_creation"] = pd.to_numeric(
        datacenters["etab_creation_date"], errors="coerce"
    )

    def support(name: str, label: str) -> gpd.GeoDataFrame:
        gdf = _points_from_geojson(GEO / f"{name}.geojson")
        gdf["type_service"] = label
        # Les marchés sont des polygones : on les ramène à un point représentatif.
        gdf["geometry"] = gdf.geometry.apply(
            lambda g: g.representative_point() if g.geom_type != "Point" else g
        )
        return gdf

    marches = support("marches", "Marché")
    services = pd.concat(
        [
            support("banques", "Banque"),
            support("microfinance", "Micro-finance"),
            support("poste", "Poste"),
            marches,
            support("distributeurs", "Distributeur"),
        ],
        ignore_index=True,
    )
    services = gpd.GeoDataFrame(services, geometry="geometry", crs="EPSG:4326")

    ecoles = support("ecoles_primaires", "École primaire")
    superieur = support("enseignement_superieur", "Enseignement supérieur")

    return {
        "agences": agences,
        "mobile_money": mm,
        "datacenters": datacenters,
        "services": services,
        "marches": marches,
        "ecoles": ecoles,
        "superieur": superieur,
    }


# ---------------------------------------------------------------------------
# 4. Agrégations territoriales
# ---------------------------------------------------------------------------
def spatial_counts(points: gpd.GeoDataFrame, cantons: gpd.GeoDataFrame) -> pd.DataFrame:
    """Compte les points par canton (jointure spatiale)."""
    if points.empty:
        return pd.DataFrame(columns=["canton_id", "n"])
    joined = gpd.sjoin(
        points[["geometry"]], cantons[["canton_id", "geometry"]],
        how="left", predicate="intersects",
    )
    return joined.groupby("canton_id").size().rename("n").reset_index()


def build_canton_table(
    cantons: gpd.GeoDataFrame,
    agences: gpd.GeoDataFrame,
    mm: gpd.GeoDataFrame,
    services: gpd.GeoDataFrame,
) -> gpd.GeoDataFrame:
    df = cantons.copy()
    df = df.merge(spatial_counts(agences, cantons).rename(columns={"n": "n_agences"}), on="canton_id", how="left")
    df = df.merge(spatial_counts(mm, cantons).rename(columns={"n": "n_mobile_money"}), on="canton_id", how="left")

    mm_ops = gpd.sjoin(
        mm[["operateur_moov", "operateur_togocom", "multi_operateur", "geometry"]],
        cantons[["canton_id", "geometry"]], how="left", predicate="intersects",
    )
    for col, name in [
        ("operateur_togocom", "n_mm_togocom"),
        ("operateur_moov", "n_mm_moov"),
        ("multi_operateur", "n_mm_multi"),
    ]:
        df = df.merge(
            mm_ops.groupby("canton_id")[col].sum().rename(name).reset_index(),
            on="canton_id", how="left",
        )

    svc = gpd.sjoin(services[["type_service", "geometry"]], cantons[["canton_id", "geometry"]],
                    how="left", predicate="intersects")
    for label, col in [("Banque", "n_banques"), ("Micro-finance", "n_microfinance"),
                       ("Poste", "n_postes"), ("Distributeur", "n_distributeurs"),
                       ("Marché", "n_marches")]:
        df = df.merge(
            svc[svc["type_service"] == label].groupby("canton_id").size().rename(col).reset_index(),
            on="canton_id", how="left",
        )

    for col in ["n_agences", "n_mobile_money", "n_mm_togocom", "n_mm_moov",
                "n_mm_multi", "n_banques", "n_microfinance", "n_postes",
                "n_distributeurs", "n_marches"]:
        df[col] = df[col].fillna(0).astype(int)

    pop = df["population"].replace(0, np.nan)
    df["mm_pour_10k"] = (df["n_mobile_money"] / pop * 10000).round(1).fillna(0)
    df["agences_pour_100k"] = (df["n_agences"] / pop * 100000).round(2).fillna(0)
    df["habitants_par_mm"] = (pop / df["n_mobile_money"].replace(0, np.nan)).round(0)
    df["habitants_par_agence"] = (pop / df["n_agences"].replace(0, np.nan)).round(0)

    # Indice composite d'accès numérique (percentiles moyens)
    def pct_rank(s: pd.Series) -> pd.Series:
        return s.rank(pct=True)

    components = (
        pct_rank(df["couverture_mobile_pct"].fillna(0))
        + pct_rank(df["mm_pour_10k"])
        + pct_rank(df["agences_pour_100k"])
    )
    df["indice_acces"] = (components / 3 * 100).round(1)
    return df


# ---------------------------------------------------------------------------
# 4bis. Indicateurs complémentaires (géoportail) et éducation
# ---------------------------------------------------------------------------
PLATFORM_INDICATORS = {
    "n_marches_indic": "indicateur_marches.json",
    "habitants_par_mm_indic": "indicateur_habitants_par_mm.json",
    "habitants_pres_marche": "indicateur_habitants_marche_5km.json",
    "habitants_pres_ecole": "indicateur_habitants_ecole_15km.json",
    "postes_indic": "indicateur_postes.json",
}


def add_platform_indicators(cantons: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    df = cantons.copy()
    for col, fname in PLATFORM_INDICATORS.items():
        path = GEO / fname
        if not path.exists():
            df[col] = np.nan
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        values = {
            ft["properties"]["canton_id"]: ft["properties"].get("valeur")
            for ft in json.loads(data["geojson"])["features"]
        }
        df[col] = df["canton_id"].map(values)
    return df


def add_education(cantons: gpd.GeoDataFrame, ecoles: gpd.GeoDataFrame,
                  superieur: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    df = cantons.copy()
    df = df.merge(spatial_counts(ecoles, cantons).rename(columns={"n": "n_ecoles"}),
                  on="canton_id", how="left")
    df = df.merge(spatial_counts(superieur, cantons).rename(columns={"n": "n_superieur"}),
                  on="canton_id", how="left")
    df["n_ecoles"] = df["n_ecoles"].fillna(0).astype(int)
    df["n_superieur"] = df["n_superieur"].fillna(0).astype(int)
    return df


# ---------------------------------------------------------------------------
# 4ter. Inégalités spatiales et monopoles locaux
# ---------------------------------------------------------------------------
def compute_inequality(cantons: gpd.GeoDataFrame) -> dict:
    """Gini, courbe de Lorenz et concentration des points mobile money."""
    values = cantons["n_mobile_money"].to_numpy(dtype=float)
    values = np.sort(values)
    n = len(values)
    total = values.sum()
    if total <= 0 or n == 0:
        return {}
    cum = np.cumsum(values)
    gini = float((2 * np.sum((np.arange(1, n + 1)) * values) / (n * total)) - (n + 1) / n)
    lorenz = [
        {"part_cantons": round(i / n * 100, 1), "part_points": round(cum[i - 1] / total * 100, 1)}
        for i in range(1, n + 1, max(1, n // 60))
    ]
    lorenz.append({"part_cantons": 100.0, "part_points": 100.0})
    top = cantons.nlargest(max(1, n // 10), "n_mobile_money")["n_mobile_money"].sum()
    mono = cantons[
        (cantons["n_mobile_money"] > 0)
        & ((cantons["n_mm_togocom"] > 0) ^ (cantons["n_mm_moov"] > 0))
    ]
    return {
        "gini_mm": round(gini, 3),
        "lorenz": lorenz,
        "top10_part_pct": round(top / total * 100, 1),
        "n_cantons_mono_operateur": int(len(mono)),
        "mono_operateur_exemples": mono.nlargest(5, "population")[
            ["canton", "prefecture", "region", "population", "n_mobile_money"]
        ].to_dict(orient="records"),
    }


# ---------------------------------------------------------------------------
# 4quater. Marchés sans point mobile money
# ---------------------------------------------------------------------------
def markets_without_mm(marches: gpd.GeoDataFrame, mm: gpd.GeoDataFrame,
                       radius_km: float = 1.0) -> tuple[int, int, list[dict]]:
    """Compte les marchés sans point mobile money dans un rayon donné."""
    if marches.empty or mm.empty:
        return 0, 0, []
    mk = marches.to_crs(32631)
    mm_buf = unary_union(mm.to_crs(32631).geometry.buffer(radius_km * 1000).tolist())
    joints = gpd.sjoin(mk, gpd.GeoDataFrame(geometry=[mm_buf], crs=32631),
                       how="left", predicate="intersects")
    covered = joints[~joints["index_right"].isna()].index.unique()
    sans = mk.loc[~mk.index.isin(covered)]
    rows = [
        {
            "localite": r.get("nom_localite", "—"),
            "canton": r.get("canton_nom_bdd", "—"),
            "prefecture": r.get("prefecture_nom_bdd", "—"),
            "region": r.get("region_nom_bdd", "—"),
        }
        for _, r in sans.head(10).iterrows()
    ]
    return int(len(sans)), int(len(mk)), rows


# ---------------------------------------------------------------------------
# 4quinquies. Optimisation du déploiement (algorithme glouton max-couverture)
# ---------------------------------------------------------------------------
def optimize_mm_sites(mm: gpd.GeoDataFrame, marches: gpd.GeoDataFrame,
                      k: int = 300, radius_km: float = 1.0) -> dict:
    """Sélectionne k marchés maximisant la population nouvellement couverte.

    Grille de population WorldPop agrégée (≈400 m), couverture existante au
    rayon `radius_km` autour des points mobile money, candidats = marchés.
    """
    import rasterio
    from rasterio.features import rasterize
    from rasterio.transform import rowcol, xy as rowcol_to_xy
    from scipy.signal import fftconvolve

    if mm.empty or marches.empty or not POP_TIF.exists():
        return {}

    with rasterio.open(POP_TIF) as src:
        arr = src.read(1).astype("float64")
        arr[arr < 0] = 0.0
        h, w = arr.shape
        scale = 4
        h2, w2 = h // scale, w // scale
        pop = arr[:h2 * scale, :w2 * scale].reshape(h2, scale, w2, scale).sum(axis=(1, 3))
        tr = src.transform * src.transform.scale(scale, scale)

    base_buf = unary_union(mm.to_crs(32631).geometry.buffer(radius_km * 1000).tolist())
    base_buf = gpd.GeoSeries([base_buf], crs=32631).to_crs(4326).iloc[0]
    covered = rasterize([(base_buf, 1)], out_shape=(h2, w2), transform=tr,
                        fill=0).astype(bool)
    uncovered = np.where(covered, 0.0, pop)
    baseline_pct = round((1 - uncovered.sum() / pop.sum()) * 100, 1)

    px_m = abs(tr.a) * 111320
    kr = int(np.ceil(radius_km * 1000 / px_m))
    yy, xx = np.mgrid[-kr:kr + 1, -kr:kr + 1]
    kernel = ((xx ** 2 + yy ** 2) <= (radius_km * 1000 / px_m) ** 2).astype("float64")
    benefit = fftconvolve(uncovered, kernel, mode="same")

    mk = marches.to_crs(4326).copy()
    mk["geometry"] = mk.geometry.representative_point()
    candidates = []
    for idx, row in mk.iterrows():
        rr, cc = rowcol(tr, row.geometry.x, row.geometry.y)
        if 0 <= rr < h2 and 0 <= cc < w2:
            candidates.append((idx, rr, cc))
    if not candidates:
        return {}

    ben = np.array([benefit[rr, cc] for _, rr, cc in candidates])
    selected, gain = [], 0.0
    for _ in range(k):
        best = int(np.argmax(ben))
        if ben[best] <= 0:
            break
        idx, rr, cc = candidates[best]
        rs = slice(max(0, rr - kr), min(h2, rr + kr + 1))
        cs = slice(max(0, cc - kr), min(w2, cc + kr + 1))
        ky = rs.start - (rr - kr); kx = cs.start - (cc - kr)
        kpatch = kernel[ky:ky + (rs.stop - rs.start), kx:kx + (cs.stop - cs.start)]
        patch = uncovered[rs, cs] * kpatch
        uncovered[rs, cs] -= patch
        gain += float(patch.sum())
        row = mk.loc[idx]
        selected.append({
            "rang": len(selected) + 1,
            "lat": round(row.geometry.y, 5), "lon": round(row.geometry.x, 5),
            "localite": row.get("nom_localite", "—"),
            "canton": row.get("canton_nom_bdd", "—"),
            "prefecture": row.get("prefecture_nom_bdd", "—"),
            "region": row.get("region_nom_bdd", "—"),
            "gain_hab": int(round(float(patch.sum()))),
        })
        rs2 = slice(max(0, rr - 2 * kr), min(h2, rr + 2 * kr + 1))
        cs2 = slice(max(0, cc - 2 * kr), min(w2, cc + 2 * kr + 1))
        delta = np.zeros((rs2.stop - rs2.start, cs2.stop - cs2.start))
        delta[rs.start - rs2.start:rs.start - rs2.start + patch.shape[0],
              cs.start - cs2.start:cs.start - cs2.start + patch.shape[1]] = patch
        benefit[rs2, cs2] -= fftconvolve(delta, kernel, mode="same")
        ben = np.array([benefit[a, b] for _, a, b in candidates])

    final_pct = round((1 - uncovered.sum() / pop.sum()) * 100, 1)
    curve = []
    for step in (25, 50, 100, 200, 300):
        sub = selected[:step]
        if not sub:
            continue
        covered_gain = sum(s["gain_hab"] for s in sub)
        curve.append({
            "sites": step,
            "population_supplementaire": covered_gain,
            "couverture_pct": round(baseline_pct + covered_gain / pop.sum() * 100, 1),
        })
    return {
        "k": len(selected),
        "rayon_km": radius_km,
        "couverture_actuelle_pct": baseline_pct,
        "couverture_finale_pct": final_pct,
        "population_supplementaire": int(round(gain)),
        "sites": selected,
        "curve": curve,
    }


def add_road_access(cantons: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Distance du centre du canton au réseau routier classé (km)."""
    path = GEO / "routes.geojson"
    if not path.exists():
        cantons = cantons.copy()
        cantons["distance_route_km"] = np.nan
        return cantons
    with open(path, encoding="utf-8") as f:
        fc = json.load(f)
    roads = gpd.GeoDataFrame(
        [{"geometry": shape(ft["geometry"])} for ft in fc.get("features", []) if ft.get("geometry")],
        geometry="geometry", crs="EPSG:4326",
    ).to_crs(32631)
    centroids = cantons.to_crs(32631).copy()
    centroids["geometry"] = centroids.geometry.representative_point()
    joined = gpd.sjoin_nearest(centroids, roads, how="left", distance_col="distance_route_m")
    joined = joined[~joined.index.duplicated(keep="first")]
    cantons = cantons.copy()
    cantons["distance_route_km"] = (joined["distance_route_m"] / 1000).round(2).values
    return cantons


def aggregate_admin(cantons: gpd.GeoDataFrame, level: str) -> list[dict]:
    """Agrège la table cantonale par région ou préfecture."""
    group_cols = ["region"] if level == "region" else ["region", "prefecture"]
    grouped = cantons.groupby(group_cols).agg(
        population=("population", "sum"),
        area_km2=("area_km2", "sum"),
        n_agences=("n_agences", "sum"),
        n_mobile_money=("n_mobile_money", "sum"),
        n_banques=("n_banques", "sum"),
        n_microfinance=("n_microfinance", "sum"),
        n_postes=("n_postes", "sum"),
        couverture_mobile_pct=("couverture_mobile_pct", "mean"),
        mm_1km_pct=("mm_1km_pct", "mean"),
        n_cantons=("canton_id", "count"),
    ).reset_index()
    grouped["densite_hab_km2"] = (grouped["population"] / grouped["area_km2"]).round(1)
    grouped["mm_pour_10k"] = (grouped["n_mobile_money"] / grouped["population"] * 10000).round(1)
    grouped["agences_pour_100k"] = (grouped["n_agences"] / grouped["population"] * 100000).round(2)
    grouped["couverture_mobile_pct"] = grouped["couverture_mobile_pct"].round(1)
    grouped["mm_1km_pct"] = grouped["mm_1km_pct"].round(1)
    for col in ["population", "area_km2", "densite_hab_km2"]:
        grouped[col] = grouped[col].round(1)
    return grouped.to_dict(orient="records")


# ---------------------------------------------------------------------------
# 5. Couverture de population par buffers (WorldPop + rasterisation)
# ---------------------------------------------------------------------------
def population_in_buffers(points: gpd.GeoDataFrame, radius_km: float) -> dict:
    """Part de la population WorldPop située à moins de `radius_km` des points."""
    import rasterio
    from rasterio.features import geometry_mask

    result = {"rayon_km": radius_km, "population_couverte": 0, "part_pct": 0.0}
    if points.empty:
        return result
    pts_utm = points.to_crs(32631)
    buffers = pts_utm.geometry.buffer(radius_km * 1000)
    union = unary_union(buffers.tolist())
    if union.is_empty:
        return result
    union = gpd.GeoSeries([union], crs=32631).to_crs(4326).iloc[0]

    with rasterio.open(POP_TIF) as src:
        mask = geometry_mask(
            [union], out_shape=(src.height, src.width), transform=src.transform,
            invert=True,
        )
        arr = src.read(1).astype("float64")
        if src.nodata is not None:
            arr[arr == src.nodata] = 0.0
        arr[arr < 0] = 0.0
        covered = float(arr[mask].sum())
        total = float(arr.sum())
    result["population_couverte"] = int(round(covered))
    result["part_pct"] = round(covered / total * 100, 1) if total else 0.0
    return result


# ---------------------------------------------------------------------------
# 6. Zones blanches
# ---------------------------------------------------------------------------
def zones_blanches(cantons: gpd.GeoDataFrame, coverage_max: float = 50.0,
                   pop_min: int = 10000) -> list[dict]:
    sub = cantons[
        (cantons["couverture_mobile_pct"].fillna(0) < coverage_max)
        & (cantons["population"] >= pop_min)
    ].copy()
    sub = sub.sort_values("population", ascending=False)
    return [
        {
            "canton_id": r["canton_id"], "canton": r["canton"],
            "prefecture": r["prefecture"], "region": r["region"],
            "population": int(r["population"]),
            "couverture_mobile_pct": r["couverture_mobile_pct"],
            "n_mobile_money": int(r["n_mobile_money"]),
            "n_agences": int(r["n_agences"]),
            "n_ecoles": int(r["n_ecoles"]),
            "n_postes": int(r["n_postes"]),
            "n_distributeurs": int(r["n_distributeurs"]),
            "distance_route_km": float(r["distance_route_km"]) if pd.notna(r["distance_route_km"]) else None,
            "densite_hab_km2": float(r["densite_hab_km2"]),
        }
        for _, r in sub.iterrows()
    ]


# ---------------------------------------------------------------------------
# 7. Banque mondiale
# ---------------------------------------------------------------------------
WB_LABELS = {
    "IT.NET.USER.ZS": "Utilisateurs d'Internet (% pop.)",
    "IT.CEL.SETS.P2": "Abonnements mobiles (pour 100 hab.)",
    "IT.NET.BBND.P2": "Haut débit fixe (pour 100 hab.)",
    "IT.MLT.MAIN.P2": "Téléphone fixe (pour 100 hab.)",
    "SP.POP.TOTL": "Population totale",
    "NY.GDP.PCAP.CD": "PIB par habitant (USD)",
}
ISO_FR = {"TGO": "Togo", "BEN": "Bénin", "BFA": "Burkina Faso",
          "CIV": "Côte d'Ivoire", "GHA": "Ghana", "SEN": "Sénégal"}


def load_worldbank() -> dict:
    series: dict[str, dict[str, list[dict]]] = {}
    for path in sorted(WB.glob("wb_*.json")):
        code = path.stem[3:]
        with open(path, encoding="utf-8") as f:
            payload = json.load(f)
        if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
            continue
        by_country: dict[str, list[dict]] = {}
        for row in payload[1]:
            if row.get("value") is None:
                continue
            iso = row.get("countryiso3code") or (row.get("country") or {}).get("id", "")
            if not iso:
                continue
            by_country.setdefault(iso, []).append({
                "year": int(row["date"]),
                "value": round(float(row["value"]), 2),
            })
        for iso in by_country:
            by_country[iso].sort(key=lambda p: p["year"])
        series[code] = by_country

    def latest(code: str, iso: str) -> float | None:
        pts = series.get(code, {}).get(iso, [])
        return pts[-1]["value"] if pts else None

    comparison = []
    for iso, name in ISO_FR.items():
        comparison.append({
            "iso": iso, "pays": name,
            "internet_users_pct": latest("IT.NET.USER.ZS", iso),
            "mobile_subs_p100": latest("IT.CEL.SETS.P2", iso),
            "broadband_p100": latest("IT.NET.BBND.P2", iso),
            "population": latest("SP.POP.TOTL", iso),
            "gdp_pc": latest("NY.GDP.PCAP.CD", iso),
        })

    # ---- Global Findex : inclusion financière numérique ----
    findex_codes = {
        "compte_total": "FX.OWN.TOTL.ZS",
        "compte_femmes": "FX.OWN.TOTL.FE.ZS",
        "compte_hommes": "FX.OWN.TOTL.MA.ZS",
        "compte_mobile": "mobileaccount.t.d",
        "compte_mobile_femmes": "mobileaccount.t.d.1",
        "compte_mobile_hommes": "mobileaccount.t.d.2",
        "compte_mobile_jeunes": "mobileaccount.t.d.3",
        "compte_mobile_rural": "mobileaccount.t.d.9",
        "agents_trop_loin": "fin14a",
        "paiement_numerique": "g20.any",
        "epargne_mobile": "fin17b",
    }
    findex_comparison = []
    for iso in ["TGO", "BEN", "BFA", "CIV", "GHA", "SEN"]:
        findex_comparison.append({
            "iso": iso, "pays": ISO_FR[iso],
            **{label: latest(code, iso) for label, code in findex_codes.items()},
        })
    tgo_account = series.get("FX.OWN.TOTL.ZS", {}).get("TGO", [])
    tgo_mobile = series.get("mobileaccount.t.d", {}).get("TGO", [])
    by_year = {}
    for point in tgo_account:
        by_year.setdefault(point["year"], {})["compte_total"] = point["value"]
    for point in tgo_mobile:
        by_year.setdefault(point["year"], {})["compte_mobile"] = point["value"]
    findex_togo = [
        {"year": year, **values} for year, values in sorted(by_year.items())
    ]
    compte_f = latest("FX.OWN.TOTL.FE.ZS", "TGO")
    compte_h = latest("FX.OWN.TOTL.MA.ZS", "TGO")
    mobile_f = latest("mobileaccount.t.d.1", "TGO")
    mobile_h = latest("mobileaccount.t.d.2", "TGO")
    findex = {
        "comparison": findex_comparison,
        "togo_series": findex_togo,
        "genre": {
            "compte_femmes": compte_f, "compte_hommes": compte_h,
            "ecart_compte": round(compte_h - compte_f, 1) if compte_h and compte_f else None,
            "compte_mobile_femmes": mobile_f, "compte_mobile_hommes": mobile_h,
            "ecart_mobile": round(mobile_h - mobile_f, 1) if mobile_h and mobile_f else None,
        },
        "agents_trop_loin_pct": latest("fin14a", "TGO"),
        "paiement_numerique_pct": latest("g20.any", "TGO"),
        "epargne_mobile_pct": latest("fin17b", "TGO"),
        "compte_mobile_rural_pct": latest("mobileaccount.t.d.9", "TGO"),
    }

    latest_year = max(
        (p["year"] for d in series.values() for pts in d.values() for p in pts),
        default=2024,
    )
    return {
        "comparison": comparison,
        "series_internet": series.get("IT.NET.USER.ZS", {}),
        "series_mobile": series.get("IT.CEL.SETS.P2", {}),
        "findex": findex,
        "source": "Banque mondiale (WDI + Global Findex)",
        "last_year": latest_year,
    }


# ---------------------------------------------------------------------------
# 8. Export
# ---------------------------------------------------------------------------
def export_geo_assets(cantons: gpd.GeoDataFrame, points: dict[str, gpd.GeoDataFrame],
                      optimisation: dict | None = None) -> None:
    keep = [
        "canton_id", "canton", "commune", "prefecture", "region", "population",
        "densite_hab_km2", "n_agences", "n_mobile_money", "n_mm_togocom",
        "n_mm_moov", "n_mm_multi", "mm_pour_10k", "agences_pour_100k",
        "habitants_par_mm", "couverture_mobile_pct", "mm_1km_pct",
        "togocom_5km_pct", "n_banques", "n_microfinance", "n_postes",
        "n_distributeurs", "n_marches", "n_ecoles", "n_superieur",
        "habitants_pres_marche", "habitants_pres_ecole",
        "indice_acces", "distance_route_km", "geometry",
    ]
    cantons_out = cantons[keep].copy()
    cantons_out["geometry"] = cantons_out.geometry.simplify(0.004, preserve_topology=True)
    cantons_out = cantons_out.to_crs(4326)
    if (ASSETS / "cantons.geojson").exists():
        (ASSETS / "cantons.geojson").unlink()
    cantons_out.to_file(ASSETS / "cantons.geojson", driver="GeoJSON")
    print(f"  → cantons.geojson          {(ASSETS / 'cantons.geojson').stat().st_size / 1e6:.2f} Mo")

    ag = points["agences"][
        ["etab_nom", "operateur", "statut", "annee_creation", "jours_ouverture",
         "canton_nom_bdd", "commune_nom_bdd", "prefecture_nom_bdd", "region_nom_bdd",
         "geometry"]
    ].rename(columns={
        "canton_nom_bdd": "canton", "commune_nom_bdd": "commune",
        "prefecture_nom_bdd": "prefecture", "region_nom_bdd": "region",
    }).copy()
    if (ASSETS / "agences.geojson").exists():
        (ASSETS / "agences.geojson").unlink()
    ag.to_file(ASSETS / "agences.geojson", driver="GeoJSON")

    mm = points["mobile_money"][
        ["operateur", "multi_operateur", "prefecture_nom_bdd", "region_nom_bdd", "geometry"]
    ].rename(columns={
        "prefecture_nom_bdd": "prefecture", "region_nom_bdd": "region",
    }).copy()
    if (ASSETS / "mobile_money.geojson").exists():
        (ASSETS / "mobile_money.geojson").unlink()
    mm.to_file(ASSETS / "mobile_money.geojson", driver="GeoJSON")
    print(f"  → mobile_money.geojson     {(ASSETS / 'mobile_money.geojson').stat().st_size / 1e6:.2f} Mo")

    dc = points["datacenters"][
        ["etab_nom", "etab_adresse", "annee_creation", "activite_statut",
         "region_nom_bdd", "prefecture_nom_bdd", "commune_nom_bdd", "geometry"]
    ].rename(columns={
        "region_nom_bdd": "region", "prefecture_nom_bdd": "prefecture",
        "commune_nom_bdd": "commune",
    }).copy()
    if (ASSETS / "datacenters.geojson").exists():
        (ASSETS / "datacenters.geojson").unlink()
    dc.to_file(ASSETS / "datacenters.geojson", driver="GeoJSON")

    svc = points["services"][
        ["type_service", "etab_nom", "region_nom_bdd", "prefecture_nom_bdd", "geometry"]
    ].rename(columns={
        "region_nom_bdd": "region", "prefecture_nom_bdd": "prefecture",
    }).copy()
    if (ASSETS / "services.geojson").exists():
        (ASSETS / "services.geojson").unlink()
    svc.to_file(ASSETS / "services.geojson", driver="GeoJSON")

    # Sites recommandés par l'optimisation (top 150)
    sites = (optimisation or {}).get("sites", [])[:150]
    if sites:
        sdf = pd.DataFrame(sites)
        sgeo = gpd.GeoDataFrame(
            sdf,
            geometry=gpd.points_from_xy(sdf["lon"], sdf["lat"]),
            crs="EPSG:4326",
        )
        path = ASSETS / "sites_optimisation.geojson"
        if path.exists():
            path.unlink()
        sgeo.to_file(path, driver="GeoJSON")
        print(f"  → sites_optimisation.geojson ({len(sgeo)} sites)")


def main() -> None:
    print("→ Chargement des cantons et de la population WorldPop…")
    cantons = load_cantons()
    cantons = add_population(cantons)
    print(f"  - Cantons              : {len(cantons)}")
    print(f"  - Population WorldPop  : {cantons['population'].sum():,.0f}")

    print("→ Chargement des points (agences, mobile money, services)…")
    points = load_points()
    for name, gdf in points.items():
        print(f"  - {name:14s} : {len(gdf)} points")

    print("→ Agrégations territoriales…")
    cantons = build_canton_table(cantons, points["agences"], points["mobile_money"], points["services"])
    cantons = add_platform_indicators(cantons)
    cantons = add_education(cantons, points["ecoles"], points["superieur"])
    cantons = add_road_access(cantons)
    by_region = aggregate_admin(cantons, "region")
    by_prefecture = aggregate_admin(cantons, "prefecture")

    print("→ Couverture de population par buffers…")
    agences_5km = population_in_buffers(points["agences"], 5)
    mm_1km = population_in_buffers(points["mobile_money"], 1)
    mm_5km = population_in_buffers(points["mobile_money"], 5)
    print(f"  - Agences 5 km        : {agences_5km['part_pct']}%")
    print(f"  - Mobile money 1 km   : {mm_1km['part_pct']}%")
    print(f"  - Mobile money 5 km   : {mm_5km['part_pct']}%")

    print("→ Zones blanches…")
    zb = zones_blanches(cantons)
    pop_zb = sum(z["population"] for z in zb)
    coverage = (cantons["couverture_mobile_pct"].fillna(0) * cantons["population"]).sum() / cantons["population"].sum()
    print(f"  - {len(zb)} cantons, {pop_zb:,} habitants")

    print("→ Inégalités spatiales et marchés…")
    inequality = compute_inequality(cantons)
    n_marches_sans, n_marches_total, exemples_marches = markets_without_mm(
        points["marches"], points["mobile_money"]
    )
    print(f"  - Gini mobile money   : {inequality.get('gini_mm')}")
    print(f"  - Marchés sans point  : {n_marches_sans}/{n_marches_total}")

    print("→ Optimisation du déploiement (300 sites)…")
    optimisation = optimize_mm_sites(points["mobile_money"], points["marches"], k=300, radius_km=1.0)
    print(f"  - Couverture 1 km     : {optimisation.get('couverture_actuelle_pct')}% → "
          f"{optimisation.get('couverture_finale_pct')}% (+{optimisation.get('population_supplementaire', 0):,})")

    print("→ Écoles en zone blanche…")
    eco_join = gpd.sjoin(points["ecoles"][["geometry"]],
                         cantons[["canton_id", "region", "couverture_mobile_pct", "geometry"]],
                         how="left", predicate="intersects")
    ecoles_zone_blanche = int((eco_join["couverture_mobile_pct"].fillna(0) < 50).sum())
    sup_join = gpd.sjoin(points["superieur"][["geometry"]], cantons[["canton_id", "region", "geometry"]],
                         how="left", predicate="intersects")
    superieur_par_region = sup_join.groupby("region").size().to_dict()
    print(f"  - Écoles en zone blanche : {ecoles_zone_blanche}/{len(points['ecoles'])}")

    print("→ Banque mondiale…")
    worldbank = load_worldbank()

    # ---- KPI nationaux ----
    n_agences = int(len(points["agences"]))
    n_mm = int(len(points["mobile_money"]))
    pop_total = int(cantons["population"].sum())
    cantons_sans_mm = int((cantons["n_mobile_money"] == 0).sum())
    cantons_sans_agence = int((cantons["n_agences"] == 0).sum())
    mm_ops = points["mobile_money"]["operateur"].value_counts().to_dict()
    ag_ops = points["agences"]["operateur"].value_counts().to_dict()
    findex = worldbank.get("findex", {})

    kpis = {
        "pop_total": pop_total,
        "n_agences": n_agences,
        "n_agences_togocom": int(ag_ops.get("Togocom", 0)),
        "n_agences_moov": int(ag_ops.get("Moov", 0)),
        "n_datacenters": int(len(points["datacenters"])),
        "n_mobile_money": n_mm,
        "n_mm_togocom": int(mm_ops.get("Togocom", 0)),
        "n_mm_moov": int(mm_ops.get("Moov", 0)),
        "n_mm_multi": int(mm_ops.get("Moov, Togocom", 0)),
        "n_mm_nsp": int(mm_ops.get("Non précisé", 0)),
        "n_cantons": int(len(cantons)),
        "cantons_sans_mm": cantons_sans_mm,
        "cantons_sans_agence": cantons_sans_agence,
        "habitants_par_mm": round(pop_total / n_mm, 0) if n_mm else None,
        "habitants_par_agence": round(pop_total / n_agences, 0) if n_agences else None,
        "couverture_mobile_ponderee_pct": round(float(coverage), 1),
        "agences_5km": agences_5km,
        "mobile_money_1km": mm_1km,
        "mobile_money_5km": mm_5km,
        "zones_blanches_n": len(zb),
        "zones_blanches_pop": int(pop_zb),
        # nouveaux indicateurs élargis
        "n_ecoles": int(len(points["ecoles"])),
        "n_superieur": int(len(points["superieur"])),
        "ecoles_zone_blanche": ecoles_zone_blanche,
        "n_distributeurs": int((points["services"]["type_service"] == "Distributeur").sum()),
        "n_postes": int((points["services"]["type_service"] == "Poste").sum()),
        "n_marches": int((points["services"]["type_service"] == "Marché").sum()),
        "cantons_sans_distributeur": int((cantons["n_distributeurs"] == 0).sum()),
        "marches_sans_mm": n_marches_sans,
        "marches_total": n_marches_total,
        "part_marches_couverts_pct": round((n_marches_total - n_marches_sans) / n_marches_total * 100, 1) if n_marches_total else None,
        "gini_mm": inequality.get("gini_mm"),
        "top10_part_pct": inequality.get("top10_part_pct"),
        "n_cantons_mono_operateur": inequality.get("n_cantons_mono_operateur"),
        "optimisation": {
            "sites": optimisation.get("k"),
            "couverture_actuelle_pct": optimisation.get("couverture_actuelle_pct"),
            "couverture_finale_pct": optimisation.get("couverture_finale_pct"),
            "population_supplementaire": optimisation.get("population_supplementaire"),
        },
        "findex_resume": {
            "compte_total_pct": findex.get("comparison", [{}])[0].get("compte_total") if findex.get("comparison") else None,
            "compte_mobile_pct": findex.get("comparison", [{}])[0].get("compte_mobile") if findex.get("comparison") else None,
            "paiement_numerique_pct": findex.get("paiement_numerique_pct"),
            "agents_trop_loin_pct": findex.get("agents_trop_loin_pct"),
        },
    }

    tables = {
        "cantons": cantons.drop(columns="geometry").to_dict(orient="records"),
        "regions": by_region,
        "prefectures": by_prefecture,
        "zones_blanches": zb,
        "worldbank": worldbank,
        "agences": points["agences"].drop(columns="geometry").to_dict(orient="records"),
        "datacenters": points["datacenters"].drop(columns="geometry").to_dict(orient="records"),
        "inequality": inequality,
        "optimisation": optimisation,
        "marches_sans_mm": {
            "total": n_marches_total, "sans_point": n_marches_sans,
            "exemples": exemples_marches,
        },
        "education": {
            "total_ecoles": int(len(points["ecoles"])),
            "ecoles_zone_blanche": ecoles_zone_blanche,
            "superieur_par_region": {k: int(v) for k, v in superieur_par_region.items()},
        },
    }
    payload = {"kpis": kpis, **tables}
    with open(OUT / "indicators.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, default=str)
    print(f"  → indicators.json : {(OUT / 'indicators.json').stat().st_size / 1e6:.2f} Mo")

    print("→ Export des couches cartographiques…")
    export_geo_assets(cantons, points, optimisation)
    print("✓ Pipeline terminé.")


if __name__ == "__main__":
    main()

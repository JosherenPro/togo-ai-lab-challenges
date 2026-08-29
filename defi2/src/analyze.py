"""Pipeline d'analyse — Défi 2 : Énergie & Transition Écologique au Togo.

Ce module charge les 6 jeux de données officiels, les nettoie, calcule les
indicateurs dérivés et exporte un fichier JSON consolidé consommé par le
dashboard Streamlit.

Datasets sources (data/raw/) :
  1. indicators-tgo.csv                              — Banque Mondiale (Togo)
  2. observationdata-yvlucze.csv                     — Températures 10 villes
  3. observationdata-xorttne.csv                     — Émissions GES par secteur
  4. energies-renouvelables-combustibles-et-dechets-…csv — Renouvelables + biomasse
  5. emissions-de-dioxyde-de-carbone-co2-…csv        — CO2 énergie (Mt CO2e)
  6. file-zones-protegees-forets-classees-…csv       — 53 aires protégées
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
ASSETS = ROOT / "dashboard" / "assets"
OUT.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Indicateurs Banque Mondiale
# ---------------------------------------------------------------------------
def load_world_bank() -> pd.DataFrame:
    """Charge et filtre le dump World Bank pour les indicateurs utiles au défi."""
    src = RAW / "indicators-tgo.csv"
    df = pd.read_csv(src, skiprows=[1])
    df = df[df["Country ISO3"] == "TGO"].copy()
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce").astype("Int64")
    keep = [
        "EG.ELC.ACCS.ZS",        # Accès électricité (%)
        "EG.ELC.ACCS.UR.ZS",     # Accès électricité urbain (%)
        "EG.ELC.ACCS.RU.ZS",     # Accès électricité rural (%)
        "EG.CFT.ACCS.ZS",        # Accès combustibles propres cuisson (%)
        "EG.CFT.ACCS.UR.ZS",     # Accès combustibles propres cuisson urbain (%)
        "EG.CFT.ACCS.RU.ZS",     # Accès combustibles propres cuisson rural (%)
        "EG.FEC.RNEW.ZS",        # Renouvelables conso finale (%)
        "AG.LND.FRST.K2",        # Surface forêt (km2)
        "AG.LND.FRST.ZS",        # Surface forêt (% du territoire)
        "AG.LND.TOTL.K2",        # Surface totale (km2)
        "SP.POP.TOTL",           # Population totale
        "SP.RUR.TOTL.ZS",        # Population rurale (%)
        "SP.URB.TOTL.IN.ZS",     # Population urbaine (%)
        "NY.GDP.MKTP.KD.ZG",     # Croissance PIB (%)
        "NY.GDP.PCAP.CD",        # PIB/hab USD courant
        "NY.GDP.FRST.RT.ZS",     # Rentes forêt (% PIB)
        "EG.ELC.RNEW.ZS",        # Renouvelables prod électricité (%)
    ]
    df = df[df["Indicator Code"].isin(keep)].copy()
    df = df.dropna(subset=["Value"])
    return df[["Year", "Indicator Code", "Indicator Name", "Value"]]


# ---------------------------------------------------------------------------
# 2. Températures 10 villes
# ---------------------------------------------------------------------------
def load_temperatures() -> pd.DataFrame:
    src = RAW / "observationdata-yvlucze.csv"
    df = pd.read_csv(src)
    df.columns = [c.strip().lower() for c in df.columns]
    # Format date YYYY-Mxx (ex 2013M1)
    df["year"] = df["date"].str[:4].astype(int)
    df["month"] = df["date"].str.extract(r"M(\d+)").astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.rename(columns={"libellés": "type_temp", "villes": "ville"})
    return df[["year", "month", "ville", "type_temp", "value"]]


# ---------------------------------------------------------------------------
# 3. Émissions GES par secteur / gaz
# ---------------------------------------------------------------------------
def load_emissions() -> pd.DataFrame:
    src = RAW / "observationdata-xorttne.csv"
    df = pd.read_csv(src)
    df.columns = [c.strip().lower() for c in df.columns]
    df["year"] = df["date"].astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.rename(columns={"secteur": "secteur", "type": "type_gaz"})
    return df[["year", "secteur", "type_gaz", "unit", "value"]]


# ---------------------------------------------------------------------------
# 4. Renouvelables + biomasse (% énergie totale)
# ---------------------------------------------------------------------------
def load_renewables() -> pd.DataFrame:
    src = RAW / "energies-renouvelables-combustibles-et-dechets-de-lenergie-totale-.csv"
    df = pd.read_csv(src)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["year"] = df["date"].astype(int)
    return df[["year", "indicator", "value"]]


# ---------------------------------------------------------------------------
# 5. CO2 secteur énergie (Mt CO2e)
# ---------------------------------------------------------------------------
def load_co2_energy() -> pd.DataFrame:
    src = RAW / "emissions-de-dioxyde-de-carbone-co2-du-secteur-de-lenergie-mt-co2e-.csv"
    df = pd.read_csv(src)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["year"] = df["date"].astype(int)
    return df[["year", "indicator", "value"]]


# ---------------------------------------------------------------------------
# 6. Aires protégées (53 forêts classées)
# ---------------------------------------------------------------------------
def load_protected_areas() -> pd.DataFrame:
    src = RAW / "file-zones-protegees-forets-classees-23-12-2024-09-53-17.csv"
    df = pd.read_csv(src)
    df = df.rename(columns={
        "region_nom_bdd": "region",
        "prefecture_nom_bdd": "prefecture",
        "commune_nom_bdd": "commune",
        "canton_nom_bdd": "canton",
        "nom_localite": "localite",
        "etab_nom": "nom",
        "etab_creation_date": "annee_creation",
    })
    return df[["region", "prefecture", "commune", "canton", "localite",
               "nom", "annee_creation", "geometry"]]


# ---------------------------------------------------------------------------
# Indicateurs dérivés
# ---------------------------------------------------------------------------
def compute_derived(df_wb: pd.DataFrame) -> dict:
    """Calcule des KPI synthétiques pour le tableau de bord."""
    out = {}

    def get(code: str, year: int | None = None) -> float | None:
        sub = df_wb[df_wb["Indicator Code"] == code]
        if year is not None:
            sub = sub[sub["Year"] == year]
        sub = sub.dropna(subset=["Value"]).sort_values("Year")
        if sub.empty:
            return None
        return float(sub["Value"].iloc[-1])

    # Dernière année disponible
    last = int(df_wb["Year"].max())
    out["last_year"] = last

    # Accès électricité
    out["elec_total"] = get("EG.ELC.ACCS.ZS")
    out["elec_urbain"] = get("EG.ELC.ACCS.UR.ZS")
    out["elec_rural"] = get("EG.ELC.ACCS.RU.ZS")
    out["elec_gap"] = (
        (out["elec_urbain"] or 0) - (out["elec_rural"] or 0)
    )

    # Cuisson propre
    out["cook_total"] = get("EG.CFT.ACCS.ZS")
    out["cook_urbain"] = get("EG.CFT.ACCS.UR.ZS")
    out["cook_rural"] = get("EG.CFT.ACCS.RU.ZS")

    # Renouvelables
    out["ren_final"] = get("EG.FEC.RNEW.ZS")
    out["ren_elec"] = get("EG.ELC.RNEW.ZS")

    # Population
    out["pop_total"] = get("SP.POP.TOTL")
    out["pop_urbain_pct"] = get("SP.URB.TOTL.IN.ZS")
    out["pop_rural_pct"] = get("SP.RUR.TOTL.ZS")

    # Forêt
    out["forest_km2"] = get("AG.LND.FRST.K2")
    out["forest_pct"] = get("AG.LND.FRST.ZS")
    out["land_km2"] = get("AG.LND.TOTL.K2")

    # Économie
    out["gdp_pc"] = get("NY.GDP.PCAP.CD")
    out["gdp_growth"] = get("NY.GDP.MKTP.KD.ZG")

    # Trajectoire 1998-2022 (accès électricité)
    series_elec_total = (
        df_wb[df_wb["Indicator Code"] == "EG.ELC.ACCS.ZS"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )
    series_elec_urbain = (
        df_wb[df_wb["Indicator Code"] == "EG.ELC.ACCS.UR.ZS"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )
    series_elec_rural = (
        df_wb[df_wb["Indicator Code"] == "EG.ELC.ACCS.RU.ZS"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )
    series_cook_total = (
        df_wb[df_wb["Indicator Code"] == "EG.CFT.ACCS.ZS"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )
    series_cook_rural = (
        df_wb[df_wb["Indicator Code"] == "EG.CFT.ACCS.RU.ZS"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )
    series_forest = (
        df_wb[df_wb["Indicator Code"] == "AG.LND.FRST.K2"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )
    series_ren = (
        df_wb[df_wb["Indicator Code"] == "EG.FEC.RNEW.ZS"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )
    series_pop = (
        df_wb[df_wb["Indicator Code"] == "SP.POP.TOTL"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )
    series_pct_urb = (
        df_wb[df_wb["Indicator Code"] == "SP.URB.TOTL.IN.ZS"]
        .dropna(subset=["Value"])
        .sort_values("Year")
    )

    def to_pairs(s: pd.DataFrame) -> list[dict]:
        return [{"year": int(r["Year"]), "value": float(r["Value"])}
                for _, r in s.iterrows()]

    out["series"] = {
        "elec_total": to_pairs(series_elec_total),
        "elec_urbain": to_pairs(series_elec_urbain),
        "elec_rural": to_pairs(series_elec_rural),
        "cook_total": to_pairs(series_cook_total),
        "cook_rural": to_pairs(series_cook_rural),
        "forest_km2": to_pairs(series_forest),
        "ren_final": to_pairs(series_ren),
        "pop_total": to_pairs(series_pop),
        "pop_urbain_pct": to_pairs(series_pct_urb),
    }

    # Estimation CO2 évité si la cuisson propre passait à 100 %
    if out["pop_total"] and out["cook_total"] is not None:
        non_clean = 1.0 - (out["cook_total"] / 100.0)
        # Hypothèse : 1.5 tCO2e / personne / an pour biomasse non-améliorée
        out["co2_avoidable_mt"] = round(out["pop_total"] * non_clean * 1.5 / 1e6, 2)
    return out


# ---------------------------------------------------------------------------
# Pipeline principal
# ---------------------------------------------------------------------------
def main() -> None:
    print("→ Chargement des données…")
    wb = load_world_bank()
    temp = load_temperatures()
    emi = load_emissions()
    ren = load_renewables()
    co2e = load_co2_energy()
    pa = load_protected_areas()

    print(f"  - Indicateurs WB      : {wb['Indicator Code'].nunique()} séries, "
          f"{len(wb)} lignes")
    print(f"  - Températures        : {len(temp)} lignes, "
          f"{temp['ville'].nunique()} villes")
    print(f"  - Émissions GES       : {len(emi)} lignes, "
          f"{emi['secteur'].nunique()} secteurs, "
          f"{emi['type_gaz'].nunique()} gaz")
    print(f"  - Renouvelables        : {len(ren)} lignes")
    print(f"  - CO2 énergie         : {len(co2e)} lignes")
    print(f"  - Aires protégées     : {len(pa)} forêts classées")

    # Indicateurs dérivés
    kpis = compute_derived(wb)

    # ---- Export JSON ----
    # ---- Aires protégées : on garde la géométrie si présente et on calcule
    #      les centroïdes à la volée pour la cartographie.
    pa_for_json = pa.copy()
    if "centroid_lat" not in pa_for_json.columns and "geometry" in pa_for_json.columns:
        try:
            from shapely import wkt
            geoms = pa_for_json["geometry"].apply(wkt.loads)
            pa_for_json["centroid_lat"] = [g.centroid.y for g in geoms]
            pa_for_json["centroid_lon"] = [g.centroid.x for g in geoms]
        except Exception:
            pass
    keep_cols = [c for c in pa_for_json.columns
                 if c not in ("geometry",)]
    payload = {
        "kpis": kpis,
        "temperatures": temp.to_dict(orient="records"),
        "emissions": emi.to_dict(orient="records"),
        "renewables": ren.to_dict(orient="records"),
        "co2_energy": co2e.to_dict(orient="records"),
        "protected_areas": pa_for_json[keep_cols].to_dict(orient="records"),
    }
    out_json = OUT / "indicators.json"
    with out_json.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"  → Indicateurs exportés : {out_json}")

    # ---- Aires protégées : GeoJSON (pour Folium) ----
    try:
        import geopandas as gpd
        from shapely import wkt
        # Le CSV contient la géométrie en WKT, on la parse manuellement
        df_raw = pd.read_csv(RAW / "file-zones-protegees-forets-classees-23-12-2024-09-53-17.csv")
        df_raw = df_raw.rename(columns={
            "region_nom_bdd": "region",
            "prefecture_nom_bdd": "prefecture",
            "commune_nom_bdd": "commune",
            "canton_nom_bdd": "canton",
            "nom_localite": "localite",
            "etab_nom": "nom",
            "etab_creation_date": "annee_creation",
        })
        df_raw["geometry"] = df_raw["geometry"].apply(wkt.loads)
        gdf = gpd.GeoDataFrame(df_raw, geometry="geometry", crs="EPSG:4326")
        gdf["centroid_lat"] = gdf.geometry.centroid.y
        gdf["centroid_lon"] = gdf.geometry.centroid.x
        # Export des centroïdes (pour carte bulles)
        gdf[["region", "prefecture", "commune", "nom", "annee_creation",
             "centroid_lat", "centroid_lon"]].to_json(
            ASSETS / "protected_areas.geojson", orient="records"
        )
        # Export GeoPackage complet (polygones)
        gdf.to_file(ASSETS / "protected_areas_full.gpkg", driver="GPKG")
        print(f"  → Aires protégées     : {ASSETS / 'protected_areas.geojson'}")
    except Exception as e:
        print(f"  ! Erreur géospatial : {e}")

    # ---- Centres des villes pour la carte des températures ----
    villes = {
        "Lomé": (6.137, 1.225),
        "Aného": (6.228, 1.591),
        "Kpalimé": (6.900, 0.633),
        "Atakpamé": (7.527, 1.125),
        "Sokodé": (8.983, 1.150),
        "Bassar": (9.250, 0.783),
        "Kara": (9.551, 1.186),
        "Niamtougou": (9.768, 1.094),
        "Dapaong": (10.862, 0.207),
        "Mango": (10.359, 0.474),
    }
    (ASSETS / "cities.json").write_text(
        json.dumps(villes, ensure_ascii=False, indent=2)
    )
    print(f"  → Villes              : {ASSETS / 'cities.json'}")


if __name__ == "__main__":
    main()

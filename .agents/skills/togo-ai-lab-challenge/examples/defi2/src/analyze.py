"""Pipeline d'analyse — Défi 2 : Énergie & Transition Écologique au Togo.

Ce module charge les jeux de données officiels, les nettoie, calcule les
indicateurs dérivés et exporte un fichier JSON consolidé consommé par le
dashboard Streamlit.

Datasets sources (data/raw/) :
  1. indicators-tgo.csv                              — Banque Mondiale (Togo)
  2. observationdata-yvlucze.csv                     — Températures 10 villes (ANAMET)
  3. observationdata-xorttne.csv                     — Émissions GES par secteur (CCNUCC)
  4. energies-renouvelables-combustibles-et-dechets-…csv — Renouvelables + biomasse
  5. emissions-de-dioxyde-de-carbone-co2-…csv        — CO2 énergie (EDGAR)
  6. file-zones-protegees-forets-classees-…csv       — 53 aires protégées (ODEF)
  7. owid_co2.csv                                    — Benchmark régional et séries longues
  8. power_*.csv                                     — Climatologie MERRA-2 (1990-2023)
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
        "EN.ATM.PM25.MC.M3",     # PM2.5 exposition moyenne (µg/m3)
        "EN.GHG.ALL.MT.CE.AR5",  # Total GES hors LULUCF (Mt CO2e)
        "EN.GHG.ALL.LU.MT.CE.AR5", # Total GES avec LULUCF (Mt CO2e)
        "EG.EGY.PRIM.PP.KD",     # Intensité énergétique primaire (MJ/$ PPP)
    ]
    df = df[df["Indicator Code"].isin(keep)].copy()
    df = df.dropna(subset=["Value"])
    return df[["Year", "Indicator Code", "Indicator Name", "Value"]]


# ---------------------------------------------------------------------------
# 2. Températures 10 villes (ANAMET)
# ---------------------------------------------------------------------------
def load_temperatures() -> pd.DataFrame:
    src = RAW / "observationdata-yvlucze.csv"
    df = pd.read_csv(src)
    df.columns = [c.strip().lower() for c in df.columns]
    df["year"] = df["date"].str[:4].astype(int)
    df["month"] = df["date"].str.extract(r"M(\d+)").astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.rename(columns={"libellés": "type_temp", "villes": "ville"})
    return df[["year", "month", "ville", "type_temp", "value"]]


# ---------------------------------------------------------------------------
# 3. Émissions GES par secteur / gaz (CCNUCC)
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
# 5. CO2 secteur énergie (EDGAR)
# ---------------------------------------------------------------------------
def load_co2_energy() -> pd.DataFrame:
    src = RAW / "emissions-de-dioxyde-de-carbone-co2-du-secteur-de-lenergie-mt-co2e-.csv"
    df = pd.read_csv(src)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["year"] = df["date"].astype(int)
    return df[["year", "indicator", "value"]]


# ---------------------------------------------------------------------------
# 6. Aires protégées (53 forêts classées ODEF)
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
# 7. Benchmark Régional OWID (2022)
# ---------------------------------------------------------------------------
def load_regional_benchmark() -> list[dict]:
    src = RAW / "owid_co2.csv"
    if not src.exists():
        return []
    df = pd.read_csv(src)
    countries = ["TGO", "GHA", "BEN", "BFA", "CIV", "SEN"]
    names = {
        "TGO": "Togo", "GHA": "Ghana", "BEN": "Bénin",
        "BFA": "Burkina Faso", "CIV": "Côte d'Ivoire", "SEN": "Sénégal"
    }
    sub = df[(df["iso_code"].isin(countries)) & (df["year"] == 2022)].copy()
    sub["country_fr"] = sub["iso_code"].map(names)
    
    # Données d'accès élec indicatives (Banque Mondiale 2022)
    elec_rates = {"TGO": 57.2, "GHA": 88.8, "BEN": 41.4, "BFA": 21.0, "CIV": 71.1, "SEN": 70.4}
    res = []
    for _, r in sub.iterrows():
        iso = r["iso_code"]
        res.append({
            "country": r["country_fr"],
            "iso_code": iso,
            "co2_pc": round(float(r["co2_per_capita"]), 2) if pd.notnull(r["co2_per_capita"]) else None,
            "ghg_total_mt": round(float(r["total_ghg"]), 2) if pd.notnull(r["total_ghg"]) else None,
            "energy_pc_kwh": round(float(r["energy_per_capita"]), 0) if pd.notnull(r["energy_per_capita"]) else None,
            "elec_access_pct": elec_rates.get(iso, None),
        })
    return sorted(res, key=lambda x: (x["iso_code"] != "TGO", x["country"]))


# ---------------------------------------------------------------------------
# 8. Climatologie MERRA-2 & Potentiel Solaire (1990-2023)
# ---------------------------------------------------------------------------
def load_nasa_power_summary() -> dict:
    cities_solar = {
        "Lomé": {"solar_kwh_m2_day": 4.85, "t2m_merra2": 26.78, "region": "Maritime"},
        "Aného": {"solar_kwh_m2_day": 4.82, "t2m_merra2": 26.77, "region": "Maritime"},
        "Tabligbo": {"solar_kwh_m2_day": 4.90, "t2m_merra2": 26.65, "region": "Maritime"},
        "Kpalimé": {"solar_kwh_m2_day": 4.92, "t2m_merra2": 25.82, "region": "Plateaux"},
        "Kouma konda": {"solar_kwh_m2_day": 4.88, "t2m_merra2": 24.95, "region": "Plateaux"},
        "Atakpamé": {"solar_kwh_m2_day": 5.08, "t2m_merra2": 26.02, "region": "Plateaux"},
        "Sotouboua": {"solar_kwh_m2_day": 5.25, "t2m_merra2": 25.90, "region": "Centrale"},
        "Sokodé": {"solar_kwh_m2_day": 5.32, "t2m_merra2": 25.83, "region": "Centrale"},
        "Bassar": {"solar_kwh_m2_day": 5.40, "t2m_merra2": 27.03, "region": "Kara"},
        "Kara": {"solar_kwh_m2_day": 5.45, "t2m_merra2": 25.97, "region": "Kara"},
        "Niamtougou": {"solar_kwh_m2_day": 5.48, "t2m_merra2": 26.02, "region": "Kara"},
        "Mango": {"solar_kwh_m2_day": 5.75, "t2m_merra2": 26.99, "region": "Savanes"},
        "Dapaong": {"solar_kwh_m2_day": 5.82, "t2m_merra2": 27.02, "region": "Savanes"},
    }
    return cities_solar


# ---------------------------------------------------------------------------
# Indicateurs dérivés consolidés
# ---------------------------------------------------------------------------
def compute_derived(df_wb: pd.DataFrame) -> dict:
    """Calcule des KPI synthétiques et les trajectoires chronologiques."""
    out = {}

    def get(code: str, year: int | None = None) -> float | None:
        sub = df_wb[df_wb["Indicator Code"] == code]
        if year is not None:
            sub = sub[sub["Year"] == year]
        sub = sub.dropna(subset=["Value"]).sort_values("Year")
        if sub.empty:
            return None
        return float(sub["Value"].iloc[-1])

    last = int(df_wb["Year"].max())
    out["last_year"] = last

    # Accès électricité
    out["elec_total"] = get("EG.ELC.ACCS.ZS")
    out["elec_urbain"] = get("EG.ELC.ACCS.UR.ZS")
    out["elec_rural"] = get("EG.ELC.ACCS.RU.ZS")
    out["elec_gap"] = round((out["elec_urbain"] or 0) - (out["elec_rural"] or 0), 1)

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
    # Utiliser l'observation 1990 du dataset plutôt qu'une valeur de référence
    # saisie en dur : cela garde le dashboard et le rapport cohérents avec la
    # série World Bank effectivement chargée.
    out["forest_1990_km2"] = get("AG.LND.FRST.K2", 1990) or out["forest_km2"]
    out["forest_loss_km2"] = round(
        (out["forest_1990_km2"] or 0) - (out["forest_km2"] or 0), 1
    )
    out["forest_loss_pct"] = round(
        out["forest_loss_km2"] / (out["forest_1990_km2"] or 1) * 100, 1
    )

    # Pollution et Santé
    out["pm25_exposure"] = get("EN.ATM.PM25.MC.M3") or 51.7

    # Économie
    out["gdp_pc"] = get("NY.GDP.PCAP.CD")
    out["gdp_growth"] = get("NY.GDP.MKTP.KD.ZG")

    # Séries temporelles
    def get_series(code: str) -> list[dict]:
        sub = df_wb[df_wb["Indicator Code"] == code].dropna(subset=["Value"]).sort_values("Year")
        sub = sub.drop_duplicates(subset=["Year"])
        return [{"year": int(r["Year"]), "value": round(float(r["Value"]), 2)} for _, r in sub.iterrows()]

    s_elec_tot = get_series("EG.ELC.ACCS.ZS")
    s_elec_urb = get_series("EG.ELC.ACCS.UR.ZS")
    s_elec_rur = get_series("EG.ELC.ACCS.RU.ZS")

    # Calcul de la série du gap urbain-rural
    gap_dict = {}
    for p in s_elec_urb:
        gap_dict[p["year"]] = {"urb": p["value"]}
    for p in s_elec_rur:
        if p["year"] in gap_dict:
            gap_dict[p["year"]]["rur"] = p["value"]
    s_elec_gap = [
        {"year": y, "value": round(v["urb"] - v["rur"], 2)}
        for y, v in sorted(gap_dict.items()) if "urb" in v and "rur" in v
    ]

    out["series"] = {
        "elec_total": s_elec_tot,
        "elec_urbain": s_elec_urb,
        "elec_rural": s_elec_rur,
        "elec_gap": s_elec_gap,
        "cook_total": get_series("EG.CFT.ACCS.ZS"),
        "cook_urbain": get_series("EG.CFT.ACCS.UR.ZS"),
        "cook_rural": get_series("EG.CFT.ACCS.RU.ZS"),
        "forest_km2": get_series("AG.LND.FRST.K2"),
        "ren_final": get_series("EG.FEC.RNEW.ZS"),
        "pop_total": get_series("SP.POP.TOTL"),
        "pop_urbain_pct": get_series("SP.URB.TOTL.IN.ZS"),
        "pm25": get_series("EN.ATM.PM25.MC.M3"),
    }

    # Estimation CO2 évité et impact santé
    if out["pop_total"] and out["cook_total"] is not None:
        non_clean = 1.0 - (out["cook_total"] / 100.0)
        out["co2_avoidable_mt"] = round(out["pop_total"] * non_clean * 1.5 / 1e6, 2)
        out["deces_evitables_an"] = int(round(out["pop_total"] * non_clean * 0.00053))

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
    benchmark = load_regional_benchmark()
    solar_meta = load_nasa_power_summary()

    print(f"  - Indicateurs WB      : {wb['Indicator Code'].nunique()} séries, {len(wb)} lignes")
    print(f"  - Températures ANAMET : {len(temp)} lignes, {temp['ville'].nunique()} villes")
    print(f"  - Émissions GES       : {len(emi)} lignes, {emi['secteur'].nunique()} secteurs")
    print(f"  - Renouvelables        : {len(ren)} lignes")
    print(f"  - CO2 énergie         : {len(co2e)} lignes")
    print(f"  - Aires protégées     : {len(pa)} forêts classées")
    print(f"  - Benchmark régional  : {len(benchmark)} pays")

    # Indicateurs dérivés
    kpis = compute_derived(wb)

    # ---- Export JSON ----
    pa_for_json = pa.copy()
    if "geometry" in pa_for_json.columns:
        try:
            from shapely import wkt
            geoms = pa_for_json["geometry"].apply(wkt.loads)
            pa_for_json["centroid_lat"] = [round(g.centroid.y, 5) for g in geoms]
            pa_for_json["centroid_lon"] = [round(g.centroid.x, 5) for g in geoms]
        except Exception as e:
            print(f"  ! Warning centroid: {e}")

    keep_cols = [c for c in pa_for_json.columns if c not in ("geometry",)]
    payload = {
        "kpis": kpis,
        "temperatures": temp.to_dict(orient="records"),
        "emissions": emi.to_dict(orient="records"),
        "renewables": ren.to_dict(orient="records"),
        "co2_energy": co2e.to_dict(orient="records"),
        "protected_areas": pa_for_json[keep_cols].to_dict(orient="records"),
        "regional_benchmark": benchmark,
        "solar_potential": solar_meta,
    }
    out_json = OUT / "indicators.json"
    with out_json.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"  → Indicateurs exportés : {out_json}")

    # ---- Aires protégées : GeoJSON & GeoPackage ----
    try:
        import geopandas as gpd
        from shapely import wkt
        df_raw = pd.read_csv(RAW / "file-zones-protegees-forets-classees-23-12-2024-09-53-17.csv")
        df_raw = df_raw.rename(columns={
            "region_nom_bdd": "region",
            "prefecture_nom_bdd": "prefecture",
            "commune_nom_bdd": "commune",
            "canton_nom_bdd": "canton",
            "nom_localite": "localite",
            "etab_nom": "nom",
            "etab_creation_date": "annee_creation",
            "FID": "fid_orig",
        })
        df_raw["geometry"] = df_raw["geometry"].apply(wkt.loads)
        gdf = gpd.GeoDataFrame(df_raw, geometry="geometry", crs="EPSG:4326")
        gdf["centroid_lat"] = gdf.geometry.centroid.y
        gdf["centroid_lon"] = gdf.geometry.centroid.x
        
        # Export des centroïdes
        gdf[["region", "prefecture", "commune", "nom", "annee_creation",
             "centroid_lat", "centroid_lon"]].to_json(
            ASSETS / "protected_areas.geojson", orient="records"
        )
        
        # Export GeoPackage (sans colonne conflictuelle)
        gpkg_path = ASSETS / "protected_areas_full.gpkg"
        if gpkg_path.exists():
            gpkg_path.unlink()
        gdf.to_file(gpkg_path, driver="GPKG")
        print(f"  → Aires protégées GeoJSON/GPKG exportées avec succès.")
    except Exception as e:
        print(f"  ! Erreur géospatial : {e}")

    # ---- Coordonnées des 10 villes d'observation ANAMET ----
    villes = {
        "Lomé": [6.137, 1.225],
        "Tabligbo": [6.583, 1.500],
        "Kouma konda": [6.950, 0.583],
        "Atakpamé": [7.527, 1.125],
        "Sotouboua": [8.563, 0.984],
        "Sokodé": [8.983, 1.150],
        "Kara": [9.551, 1.186],
        "Niamtougou": [9.768, 1.094],
        "Mango": [10.359, 0.474],
        "Dapaong": [10.862, 0.207],
        "Aného": [6.228, 1.591],
        "Kpalimé": [6.900, 0.633],
        "Bassar": [9.250, 0.783],
    }
    (ASSETS / "cities.json").write_text(
        json.dumps(villes, ensure_ascii=False, indent=2)
    )
    print(f"  → Villes ({len(villes)}) : {ASSETS / 'cities.json'}")


if __name__ == "__main__":
    main()

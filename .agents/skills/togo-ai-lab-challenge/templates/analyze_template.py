"""Pipeline d'analyse — modèle pour un défi Togo AI Lab.

Charge les sources de `data/raw/`, calcule les indicateurs dérivés et exporte :
  - `data/processed/indicators.json`   (consommé par le dashboard et le rapport)
  - `dashboard/assets/*.geojson`       (couches cartographiques légères)

Adapter les fonctions `load_*` aux jeux de données du défi.
Implémentation complète de référence : `examples/defi2/src/analyze.py`.
"""
from __future__ import annotations

import json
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
# 1. Sources
# ---------------------------------------------------------------------------
def load_points() -> pd.DataFrame:
    """Exemple : couches GeoJSON du géoportail (data/raw/geodata/*.geojson)."""
    frames = []
    for path in sorted((RAW / "geodata").glob("*.geojson")):
        with path.open(encoding="utf-8") as f:
            fc = json.load(f)
        rows = []
        for feat in fc.get("features", []):
            props = feat.get("properties", {})
            geom = feat.get("geometry") or {}
            coords = geom.get("coordinates") or [None, None]
            rows.append({
                "source": path.stem,
                "lon": coords[0] if len(coords) == 2 else None,
                "lat": coords[1] if len(coords) == 2 else None,
                **props,
            })
        if rows:
            frames.append(pd.DataFrame(rows))
    if not frames:
        print("  ! Aucun GeoJSON trouvé dans data/raw/geodata/")
        return pd.DataFrame(columns=["source", "lon", "lat"])
    return pd.concat(frames, ignore_index=True)


def load_reference_table() -> pd.DataFrame:
    """Exemple : table de référence CSV (population, indicateurs…)."""
    path = RAW / "reference.csv"
    if not path.exists():
        print(f"  ! {path} absent — table de référence vide")
        return pd.DataFrame(columns=["region", "population"])
    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    for col in ("population", "value"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


# ---------------------------------------------------------------------------
# 2. Indicateurs dérivés
# ---------------------------------------------------------------------------
def compute_derived(points: pd.DataFrame, reference: pd.DataFrame) -> dict:
    out: dict = {"n_points": int(len(points))}
    if not points.empty and "source" in points.columns:
        counts = points["source"].value_counts()
        out["points_par_source"] = {str(k): int(v) for k, v in counts.items()}
        out["top_sources"] = [
            {"source": str(k), "n": int(v)} for k, v in counts.head(10).items()
        ]
    if not reference.empty and "population" in reference.columns:
        total = float(reference["population"].sum())
        out["population_totale"] = total
        out["ratio_habitants_par_point"] = (
            round(total / out["n_points"], 1) if out["n_points"] else None
        )
        out["reference"] = reference.to_dict(orient="records")
    return out


# ---------------------------------------------------------------------------
# 3. Export
# ---------------------------------------------------------------------------
def export_assets(points: pd.DataFrame) -> None:
    if points.empty:
        return
    cols = [c for c in ("source", "lat", "lon", "region", "prefecture", "commune")
            if c in points.columns]
    pts = points[cols].dropna(subset=["lat", "lon"])
    fc = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [row["lon"], row["lat"]]},
                "properties": {k: row[k] for k in cols if k not in ("lat", "lon")},
            }
            for _, row in pts.iterrows()
        ],
    }
    (ASSETS / "points.geojson").write_text(
        json.dumps(fc, ensure_ascii=False), encoding="utf-8"
    )
    print(f"  → {len(fc['features'])} points exportés vers dashboard/assets/points.geojson")


def main() -> None:
    print("→ Chargement des données…")
    points = load_points()
    reference = load_reference_table()
    print(f"  - Points              : {len(points)}")
    print(f"  - Table de référence  : {len(reference)} lignes")

    kpis = compute_derived(points, reference)

    payload = {
        "kpis": kpis,
        "points": points.drop(columns=["lat", "lon"], errors="ignore")
                        .head(5000).to_dict(orient="records"),
    }
    (OUT / "indicators.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    print(f"  → Indicateurs exportés : {OUT / 'indicators.json'}")

    export_assets(points)


if __name__ == "__main__":
    main()

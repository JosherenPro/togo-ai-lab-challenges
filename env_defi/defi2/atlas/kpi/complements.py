"""Lecture des compléments externes (X2 NASA POWER, X3 Banque mondiale, X4 OWID)."""

from __future__ import annotations

import functools

import pandas as pd

from donnees import source

DOSSIER = source.PROJECT_DIR / "complements"


@functools.lru_cache(maxsize=1)
def _banque_mondiale() -> pd.DataFrame:
    return pd.read_csv(DOSSIER / "banque_mondiale.csv")


def recent(code: str, iso3: str = "TGO") -> dict[int, float]:
    """Série à jour de la Banque mondiale : {année: valeur}, triée."""
    d = _banque_mondiale()
    d = d[(d["code"] == code) & (d["iso3"] == iso3)].sort_values("annee")
    return {int(a): float(v) for a, v in zip(d["annee"], d["valeur"])}


def solaire() -> dict[str, float]:
    """Ensoleillement annuel moyen par station, kWh/m²/jour."""
    d = pd.read_csv(DOSSIER / "nasa_power_solaire.csv")
    return {s: float(v) for s, v in zip(d["station"], d["kwh_m2_jour"])}


def co2_voisins(annee: int) -> dict[str, float]:
    """CO₂ fossile par habitant (t), par code ISO3."""
    d = pd.read_csv(DOSSIER / "owid_co2_voisins.csv")
    d = d[d["annee"] == annee]
    return {i: float(v) for i, v in zip(d["iso3"], d["co2_par_habitant"])}

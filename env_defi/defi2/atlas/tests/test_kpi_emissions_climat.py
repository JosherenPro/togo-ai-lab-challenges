"""KPI G1-G6 et T1-T6 contre les valeurs de `fusion/KPI_DICTIONNAIRE.md`."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import plotly.graph_objects as go
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kpi import climat, emissions  # noqa: E402
from axes.carbone import visuels as vis_co2  # noqa: E402
from axes.climat import visuels as vis_climat  # noqa: E402


@pytest.fixture(scope="module")
def k():
    return {**emissions.calculer(), **climat.calculer()}


def test_forme_et_json(k):
    assert set(k) == {f"{a}{i}" for a in "GT" for i in range(1, 7)}
    json.dumps(k, allow_nan=False)


def test_g1(k):
    assert k["G1"]["valeur"] == pytest.approx(40843, abs=1)
    parts = {s["cle"]: s["part"] for s in k["G1"]["detail"]["secteurs"]}
    assert parts == pytest.approx({"afat": 87.7, "energie": 6.2, "piup": 6.1, "dechets": 0.03},
                                  abs=0.05)


def test_g2(k):
    d = k["G2"]["detail"]
    assert d["part_par_gaz"] == pytest.approx({"co2": 95.0, "ch4": 4.7, "n2o": 0.3}, abs=0.05)
    premiers = d["premier_secteur_par_gaz"]
    assert {g: p["secteur"] for g, p in premiers.items()} == {
        "co2": "afat", "ch4": "piup", "n2o": "energie"}
    assert premiers["ch4"]["valeur_gg"] == pytest.approx(1385, abs=1)
    assert premiers["ch4"]["total_gaz_gg"] == pytest.approx(1927, abs=1)
    assert premiers["n2o"]["valeur_gg"] == pytest.approx(76, abs=1)
    assert premiers["n2o"]["total_gaz_gg"] == pytest.approx(133, abs=1)
    assert set(d["premier_gaz_par_secteur"]) == set(d["matrice_gg"])


def test_g3(k):
    g = k["G3"]
    assert g["annee"] == 2022 and g["valeur"] == pytest.approx(0.241, abs=0.0005)
    assert g["detail"]["multiplication"] == pytest.approx(3.6, abs=0.05)
    assert g["detail"]["annee_pic"] == 2016
    assert g["detail"]["valeur_pic"] == pytest.approx(0.509, abs=0.0006)  # 0,5085 exactement


def test_g4(k):
    assert k["G4"]["valeur"] == pytest.approx(0.52, abs=0.005)
    assert k["G4"]["detail"]["part_banque_mondiale_hors_terres"] == pytest.approx(2.3, abs=0.05)


def test_g5(k):
    valeurs = {p["iso3"]: p["valeur"] for p in k["G5"]["detail"]["pays"]}
    assert valeurs == pytest.approx({"TGO": 0.34, "BFA": 0.29, "BEN": 0.44, "CIV": 0.48,
                                     "GHA": 0.63, "SEN": 0.80}, abs=0.005)
    assert k["G5"]["valeur"] == valeurs["TGO"]


def test_g6(k):
    d = k["G6"]["detail"]
    assert d["inventaire_mt"] == pytest.approx(40.8, abs=0.05)
    assert d["banque_mondiale_avec_terres_mt"] == pytest.approx(10.2, abs=0.05)
    assert d["inventaire_afat_mt"] == pytest.approx(35.8, abs=0.05)
    assert abs(d["banque_mondiale_co2_terres_mt"]) < 1


def test_t1(k):
    d = k["T1"]["detail"]
    assert d["chaude"]["station"] == "Mango" and d["fraiche"]["station"] == "Kouma konda"
    assert d["chaude"]["tmax"] == pytest.approx(35.5, abs=0.05)
    assert d["fraiche"]["tmin"] == pytest.approx(20.7, abs=0.05)


def test_t2(k):
    d = k["T2"]["detail"]
    assert k["T2"]["valeur"] == pytest.approx(2.0, abs=0.05)
    assert d["ecart_dapaong_lome"]["moyenne"] == pytest.approx(0.2, abs=0.05)
    assert d["regression"]["pente"] == pytest.approx(0.63, abs=0.005)
    assert d["regression"]["r"] == pytest.approx(0.60, abs=0.005)


def test_t3(k):
    d = k["T3"]["detail"]
    for mesure in ("max", "min"):
        assert d[mesure]["annees"] == list(range(2013, 2020))
        assert len(d[mesure]["valeurs"]) == 10
        # l'écart est pris à la moyenne des stations de l'année : somme nulle
        for colonne in zip(*d[mesure]["ecarts"].values()):
            assert sum(colonne) == pytest.approx(0, abs=1e-9)


def test_t4(k):
    d = k["T4"]["detail"]
    assert len(d["stations"]) == 10
    assert all(len(p["max"]) == 12 for p in d["stations"].values())
    assert k["T4"]["valeur"] == d["mois"][d["tmax_toutes_stations"].index(d["tmax_du_mois"])]


def test_t5(k):
    s = k["T5"]["detail"]["stations"]
    for station, mois in {"Mango": 7.9, "Kara": 6.0, "Dapaong": 5.9, "Lomé": 0.1}.items():
        assert s[station]["mois"] == pytest.approx(mois, abs=0.05)
    # jours réels au lieu de 30,4 : écart < 1 % (Kouma konda, dont les excès tombent
    # surtout en février-mars, à février court)
    for station, dj in {"Mango": 1996, "Dapaong": 1713, "Lomé": 1657, "Kouma konda": 419}.items():
        assert s[station]["degres_jours"] == pytest.approx(dj, rel=0.01)


def test_t5_cas_limites():
    froid = climat.besoin_fraicheur(seuil_chaud=15, base=45)
    assert all(v["mois"] == 12 and v["degres_jours"] == 0 for v in froid.values())
    chaud = climat.besoin_fraicheur(seuil_chaud=45, base=15)
    assert all(v["mois"] == 0 and v["degres_jours"] > 0 for v in chaud.values())
    for args in ({"seuil_chaud": 14.9}, {"seuil_chaud": 45.1}, {"base": 14.9},
                 {"base": 45.1}, {"base": float("nan")}):
        with pytest.raises(ValueError):
            climat.besoin_fraicheur(**args)


def test_t6(k):
    v = {p["station"]: p["valeur"] for p in k["T6"]["detail"]["stations"]}
    attendu = {"Lomé": 4.85, "Atakpamé": 4.96, "Sokodé": 5.12, "Kara": 5.23,
               "Mango": 5.51, "Dapaong": 5.51}
    assert {s: v[s] for s in attendu} == pytest.approx(attendu, abs=0.005)
    assert len(v) == 10


def test_figures(k):
    figures = [
        vis_co2.fig_voisins_co2(k["G5"]["detail"]["pays"], k["G5"]["annee"], hauteur=400),
        vis_co2.fig_ecart_inventaires(k["G6"]["detail"], k["G6"]["annee"], hauteur=320),
        vis_climat.fig_gradient(k["T2"]["detail"], hauteur=420),
        vis_climat.fig_besoin_fraicheur(k["T5"]["detail"]["stations"], hauteur=420),
        vis_climat.fig_solaire(k["T6"]["detail"]["stations"], hauteur=420),
    ]
    for fig in figures:
        assert isinstance(fig, go.Figure) and fig.data and fig.layout.title.text
        fig.to_json()

"""KPI F1-F4 et Z1-Z8 : valeurs du dictionnaire, couleurs fixes, chronologie."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kpi import forets, zones  # noqa: E402

from axes.cartographie import indicateurs as ind, visuels as vis  # noqa: E402


@pytest.fixture(scope="module")
def k():
    blocs = {**forets.calculer(), **zones.calculer()}
    json.dumps(blocs, allow_nan=False)  # types natifs, pas de NaN
    return blocs


def proche(valeur, attendu, tol=0.5):
    assert valeur == pytest.approx(attendu, abs=tol)


def test_f1(k):
    proche(k["F1"]["valeur"], 12063)
    proche(k["F1"]["detail"]["part_terres_pct"], 22.2, 0.05)
    assert k["F1"]["annee"] == 2021 and k["F1"]["mise_a_jour"]["source"] == "X3"


def test_f2(k):
    proche(k["F2"]["valeur"], -1554)
    proche(k["F2"]["detail"]["perte_pct"], -11.4, 0.05)


def test_f3(k):
    avant, apres = k["F3"]["detail"]["periodes"]
    proche(avant["km2_par_an"], 93)
    proche(apres["km2_par_an"], 30)
    proche(k["F3"]["detail"]["moyenne_km2_par_an"], 50)


def test_f4(k):
    d = k["F4"]["detail"]
    assert set(d) == {"foret_km2", "cuisson_propre_pct", "biomasse_pct"}
    assert len({tuple(s["y"]) for s in d.values()}) == 1
    assert all(len(s["v"]) == len(s["y"]) for s in d.values())


def test_z1(k):
    assert k["Z1"]["valeur"] == 53
    assert k["Z1"]["detail"]["regions"] == {
        "Plateaux": 20, "Kara": 12, "Maritime": 10, "Centrale": 7, "Savanes": 4}


def test_z2(k):
    proche(k["Z2"]["valeur"], 914)
    regions = {r["region"]: r["km2"] for r in k["Z2"]["detail"]["regions"]}
    for nom, attendu in {"Plateaux": 320, "Centrale": 255, "Kara": 246, "Savanes": 92}.items():
        proche(regions[nom], attendu)
    proche(regions["Maritime"], 0.6, 0.05)
    proche(k["Z2"]["detail"]["part_terres_pct"], 1.7, 0.05)
    proche(k["Z2"]["detail"]["banque_mondiale_pct"], 28)


def test_z3(k):
    assert [c["sites"] for c in k["Z3"]["detail"]["classes"]] == [21, 14, 12, 6]
    assert k["Z3"]["valeur"] == 21
    assert "Sadjibou" in k["Z3"]["detail"]["plus_grand"]["nom"]
    proche(k["Z3"]["detail"]["plus_grand"]["km2"], 183)


def test_z4(k):
    assert k["Z4"]["valeur"] == 16 == len(k["Z4"]["detail"]["sites"])
    proche(k["Z4"]["detail"]["part_pct"], 30)


def test_z5(k):
    assert k["Z5"]["detail"]["periodes"] == {
        "avant 1960": 29, "1960-1989": 1, "depuis 1990": 7, "inconnue": 16}
    assert [s["date"] for s in k["Z5"]["detail"]["douteux"]] == ["1700"]


def test_z6(k):
    assert k["Z6"]["valeur"] == 53
    assert len(k["Z6"]["detail"]["stations"]) == 10


def test_z7(k):
    tete = k["Z7"]["detail"]["sites"][:5]
    attendu = [("Assoukoko", 100), ("Galaganshi", 95.6), ("Sadjibou", 90.8),
               ("Mont Balam", 90.4), ("Deux Bena", 88.6)]
    for site, (nom, score) in zip(tete, attendu):
        assert nom in site["nom"]
        proche(site["score"], score, 0.05)
    assert all(s["km2"] >= 1 for s in k["Z7"]["detail"]["sites"])


def test_z8(k):
    cibles = k["Z8"]["detail"]["cibles"]
    assert [c["prefecture"] for c in cibles] == ["Haho", "Dankpen", "Blitta"]
    for c, attendu in zip(cibles, (187, 183, 152)):
        proche(c["km2"], attendu)
    proche(k["Z8"]["valeur"], 522)
    proche(k["Z8"]["detail"]["part_pct"], 57)


def _couleurs(fig):
    return {t.name: t.fillcolor for t in fig.data
            if t.fill == "toself" and t.hoveron == "fills"}


def test_couleur_independante_du_filtre():
    sites = ind.table_sites()
    tout = _couleurs(vis.fig_carte(sites))
    for vue in (sites[sites.region == "Savanes"], sites[sites.superficie_km2 < 1]):
        filtre = _couleurs(vis.fig_carte(vue))
        assert filtre and all(tout[nom] == c for nom, c in filtre.items())


def test_fig_chronologie():
    fig = vis.fig_chronologie(ind.table_sites(), 300)
    assert list(fig.data[0].y) == [29, 1, 7, 16]
    assert fig.layout.height == 300 and fig.layout.title.text

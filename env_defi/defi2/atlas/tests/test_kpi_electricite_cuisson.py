"""KPI E1 à E9 et C1 à C7 : valeurs du dictionnaire, simulateur, figures."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from axes.biomasse import visuels as vis_bio  # noqa: E402
from axes.electricite import visuels as vis_elec  # noqa: E402
from kpi import cuisson, electricite  # noqa: E402
from kpi.electricite import rythme, simuler  # noqa: E402

K = {**electricite.calculer(), **cuisson.calculer()}


def p(v, tol=0.05):
    return pytest.approx(v, abs=tol)


def test_contrat_json():
    assert list(K) == [f"E{i}" for i in range(1, 10)] + [f"C{i}" for i in range(1, 8)]
    json.dumps(K, allow_nan=False)
    for cle in ("E1", "E2", "E3", "E5", "C1", "C2"):
        assert K[cle]["mise_a_jour"]["source"] == "X3"


def test_e1():
    d = K["E1"]["detail"]["annee_choisie"]
    assert (K["E1"]["valeur"], d["urbain"], d["rural"]) == (p(57.2), p(96.5), p(25.0))
    assert K["E1"]["mise_a_jour"]["rural"] == p(33.9)


def test_e2():
    assert K["E2"]["valeur"] == p(71.5)
    assert K["E2"]["detail"]["valeur_depart"] == p(38.1)


def test_e3():
    assert K["E3"]["valeur"] == p(3.79e6, 5e3)
    assert K["E3"]["mise_a_jour"]["valeur_2022_revisee"] == p(3.45e6, 5e3)


def test_e4():
    d = K["E4"]["detail"]
    assert K["E4"]["valeur"] == p(96.5)
    assert d["ruraux_sans_acces"] == p(3.72e6, 5e3)
    assert d["total_sans_acces"] == p(3.86e6, 5e3)
    assert d["national_recompose"] == p(56.4)


def test_e5():
    rural = K["E5"]["detail"]["milieux"]["rural"]
    assert (rural["rythme"], rural["requis"]) == (p(0.37, .005), p(9.4))
    assert K["E5"]["valeur"] == p(26, .5)
    table = K["E5"]["detail"]["sensibilite"]
    assert [r["rythme"] for r in table] == p([1.31, 0.74, 1.10, 0.37], .005)
    assert [round(r["facteur"]) for r in table] == [7, 13, 9, 26]
    maj = K["E5"]["mise_a_jour"]
    assert (maj["rythme"], maj["valeur"]) == (p(3.07, .005), p(3.6))


@pytest.mark.parametrize("fin", [10.0, 8.0])
def test_e5_rythme_nul_ou_negatif(fin):
    assert rythme({2019: 10.0, 2022: fin}, 2019, 2022)["facteur"] is None


def test_e6():
    assert K["E6"]["valeur"] == p(62.6, .1)
    assert K["E6"]["detail"]["part_urbaine"] == p(48.2)


def test_e7():
    assert K["E7"]["valeur"] == p(74.1)
    u = K["E7"]["detail"]["universel"]
    assert u["personnes"] == p(5.7e6, 5e4)
    assert u["croissance_annuelle"] == p(2.5)
    assert u["par_an"] == pytest.approx(u["personnes"] / 8)


@pytest.mark.parametrize("args", [(24.9, 100, 2030), (50, 96.4, 2030), (101, 100, 2030),
                                  (50, 100.1, 2030), (float("nan"), 100, 2030),
                                  (50, 100, 2024), (50, 100, 2051), (50, 100, 2030.5)])
def test_simuler_refuse(args):
    with pytest.raises(ValueError):
        simuler(*args)


@pytest.mark.parametrize("horizon", [2025, 2050])
def test_simuler_bornes(horizon):
    r = simuler(25.0, 96.5, horizon)
    assert r["personnes"] > 0 and 0 <= r["national"] <= 100
    json.dumps(r, allow_nan=False)


def test_e8():
    d = K["E8"]["detail"]
    assert d["coupures_par_mois"]["v"] == p([7.2, 5.5])
    assert d["entreprises_touchees"]["v"] == p([80.4, 93.8])
    assert d["ventes_perdues"]["v"] == p([10.5, 3.7])
    assert K["E8"]["mise_a_jour"]["valeur"] == p(86.1)


def test_e9():
    pays = K["E9"]["detail"]["pays"]
    assert [x["iso3"] for x in pays] == ["GHA", "CIV", "SEN", "TGO", "BEN", "BFA"]
    assert [x["valeur"] for x in pays] == p([85.1, 70.4, 67.9, 57.2, 56.5, 19.5])


def test_c1():
    assert K["C1"]["valeur"] == p(88.1)
    assert K["C1"]["detail"]["personnes"] == p(7.8e6, 5e4)


def test_c2():
    d = K["C2"]["detail"]
    assert (d["urbain"], d["rural"]) == (p(24.15, .005), p(0.9))


def test_c3():
    s = K["C3"]["detail"]["combustibles"]
    assert [s[n]["v"][0] for n in ("Bois", "Charbon de bois", "Gaz")] == p([48.2, 42.1, 6.6])
    assert [s[n]["v"][1] for n in ("Bois", "Charbon de bois", "Gaz", "Électricité")] \
        == p([51.8, 37.6, 8.8, 0.3])
    assert K["C3"]["detail"]["bois_et_charbon"] == p(89.4)


def test_c4():
    d = K["C4"]["detail"]
    assert K["C4"]["valeur"] == p(0.77, .005)
    assert (d["niveau_cible"], d["annees_pour_100"]) == (p(18, .5), p(115, .5))


def test_c5():
    assert (K["C5"]["valeur"], K["C5"]["annee"]) == (p(75.1), 2021)
    d = K["C5"]["detail"]
    assert (d["biomasse_valeur"], d["biomasse_annee"]) == (p(44.1), 2014)


def test_c6():
    d = K["C6"]["detail"]
    assert (K["C6"]["valeur"], d["maximum"]) == (p(74.1), p(75.0))
    assert d["personnes"] == p(3.7e6, 5e4)


def test_c7():
    assert (K["C7"]["valeur"], K["C7"]["annee"]) == (p(51.7), 2020)
    d = K["C7"]["detail"]
    assert (d["deces_pour_100000"], d["deces_annee"]) == (p(223, .5), 2019)


@pytest.mark.parametrize("figure, cle", [
    (vis_elec.fig_coupures, "E8"), (vis_elec.fig_voisins, "E9"),
    (vis_elec.fig_sensibilite_rythme, "E5"), (vis_bio.fig_combustibles, "C3"),
    (vis_bio.fig_cuisson_milieu, "C2")])
def test_figure(figure, cle):
    fig = figure(K[cle]["detail"], hauteur=300)
    assert fig.data and fig.layout.height == 300 and fig.layout.title.text
    assert fig.layout.annotations


def test_figure_sensibilite_mise_a_jour_et_facteur_absent():
    detail = {"sensibilite": [{"depart": 2019, "rythme": 0, "requis": 9, "facteur": None}]}
    fig = vis_elec.fig_sensibilite_rythme(detail, K["E5"]["mise_a_jour"])
    assert len(fig.data[0].x) == 2 and fig.data[0].text[0] == "recul ou stagnation"

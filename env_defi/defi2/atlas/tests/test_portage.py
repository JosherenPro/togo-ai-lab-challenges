"""Contrôles du portage FastAPI : toutes les routes répondent, figures non vides.

Lancement : python -m pytest tests -q   (nécessite pytest et httpx)
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

import figures  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)


def test_nombre_de_figures():
    assert len(figures.REGISTRE) == 31      # 20 reprises du projet B + 11 de la fusion


@pytest.mark.parametrize("theme", ["", "dark"])
@pytest.mark.parametrize("cle", list(figures.REGISTRE))
def test_figure(cle, theme):
    r = client.get(f"/api/figure/{cle}", params={"theme": theme})
    assert r.status_code == 200
    assert r.json()["data"], "figure sans trace"


def test_cle_inconnue():
    r = client.get("/api/figure/inconnue")
    assert r.status_code == 404
    assert r.json()["disponibles"] == figures.cles()


def test_erreur_sans_detail(monkeypatch):
    def casse(_p):
        raise RuntimeError("/chemin/secret")
    monkeypatch.setitem(figures.REGISTRE, "ch-elec", casse)
    r = client.get("/api/figure/ch-elec")
    assert r.status_code == 500
    assert "erreur" in r.json() and "secret" not in r.text


def test_donnees_page_sante():
    assert client.get("/api/donnees").json()["elecNat"]["v"]
    page = client.get("/")
    assert page.status_code == 200 and "{{" not in page.text
    sante = client.get("/api/sante").json()
    assert sante["statut"] == "ok" and "racine" not in sante


@pytest.mark.parametrize("chemin", ["favicon.svg", "css/atlas.css",
                                    "js/socle.js", "js/pages/apercu.js", "js/pages/electricite.js", "js/pages/biomasse.js", "js/pages/carbone.js", "js/pages/climat.js", "js/pages/carto.js", "js/pages/reco.js", "js/app.js",
                                    "js/plotly.min.js"])
def test_statique(chemin):
    assert client.get(f"/static/{chemin}").status_code == 200


def test_adresse_inconnue():
    r = client.get("/a/b")
    assert r.status_code == 404 and '<base href="/">' in r.text


def test_annees_des_coupures():
    """Les enquêtes datent de 2009 et 2016 : l'axe ne doit pas graduer autre chose."""
    axes = client.get("/api/figure/ch-coupures").json()["layout"]
    assert [axes[a]["type"] for a in ("xaxis", "xaxis2", "xaxis3")] == ["category"] * 3


def test_parametres_demesures():
    for q in ("horizon=1000000", "horizon=-5", "h=inf", "h=-5", "horizon=nan"):
        assert client.get(f"/api/figure/ch-reco?{q}").status_code == 200, q


def test_plotly_sous_la_limite_de_vercel():
    r = client.get("/static/js/plotly.min.js", headers={"Accept-Encoding": "gzip"})
    assert int(r.headers["content-length"] if "content-length" in r.headers else r.num_bytes_downloaded) < 4_500_000

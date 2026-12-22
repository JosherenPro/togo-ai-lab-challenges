"""Contrôles de l'API des KPI : les 40 fiches sont là, propres et servies."""

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402

client = TestClient(app)
ATTENDUS = {f"{t}{i}" for t, n in dict(E=9, C=7, F=4, G=6, T=6, Z=8).items()
            for i in range(1, n + 1)}


def test_quarante_fiches():
    r = client.get("/api/kpi")
    assert r.status_code == 200 and len(r.content) < 4_500_000   # limite Vercel
    fiches = r.json()
    assert set(fiches) == ATTENDUS
    json.dumps(fiches, allow_nan=False)
    for cle, f in fiches.items():
        # F4 met deux courbes côte à côte : pas de chiffre unique, par choix
        assert (f["valeur"] is not None or cle == "F4") and f["nom"] and f["annee"], cle
        assert f["sources"] and all(re.fullmatch(r"[DX]\d", s) for s in f["sources"]), cle


def test_simulation():
    r = client.get("/api/simulation", params={"rural": 50, "horizon": 2030})
    assert r.status_code == 200
    for mauvais in ({"rural": 150}, {"rural": 5}, {"rural": 50, "horizon": 1990},
                    {"rural": "nan"}, {"rural": "abc"}, {}):
        assert client.get("/api/simulation", params=mauvais).status_code == 422, mauvais


def test_fraicheur():
    assert client.get("/api/fraicheur").status_code == 200
    assert client.get("/api/fraicheur", params={"seuil": 99}).status_code == 422
    assert client.get("/api/fraicheur", params={"base": "nan"}).status_code == 422


def test_export_liste_blanche():
    r = client.get("/api/export/kpi.csv")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    assert len(r.text.strip().splitlines()) >= 41
    from main import EXPORTS
    for jeu in EXPORTS:
        assert client.get(f"/api/export/{jeu}.csv").status_code == 200, jeu
    for mauvais in ("inconnu", "..%2Fmain", "kpi.py"):
        assert client.get(f"/api/export/{mauvais}.csv").status_code == 404, mauvais


def test_station_inconnue():
    for cle in ("ch-month", "ch-delta"):
        assert client.get(f"/api/figure/{cle}", params={"station": "x"}).status_code == 404
    assert client.get("/api/figure/ch-month", params={"station": "Mango"}).status_code == 200


def test_sous_titres_suivent_le_filtre():
    from figures import _sites
    from axes.cartographie import indicateurs, visuels
    vue = _sites()[_sites().region == "Kara"]
    assert "Kara en tête" in visuels.fig_regions(indicateurs.par_region(vue)).layout.title.text
    assert f"{len(vue)} sites affichés" in visuels.fig_tailles(indicateurs.par_taille(vue)).layout.title.text


def test_filtre_mal_forme_retombe_sur_le_defaut():
    for cle, params in (("ch-delta", {"mesure": "zz"}), ("ch-sect", {"gaz": "zz"}),
                        ("ch-sect", {"unite": "zz"}), ("ch-elec", {"annee": "9e99"}),
                        ("ch-forest", {"annee": "9e99"}), ("ch-fraicheur", {"seuil": 99}),
                        ("ch-fraicheur", {"base": 99})):
        assert client.get(f"/api/figure/{cle}", params=params).status_code == 200, (cle, params)


def test_export_kpi_dit_ce_que_mesure_la_mise_a_jour():
    import csv
    lignes = {l["id"]: l for l in csv.DictReader(client.get("/api/export/kpi.csv").text.splitlines())}
    assert "entreprises" in lignes["E8"]["mise_a_jour_mesure"]
    assert "regagnée" in lignes["F3"]["mise_a_jour_mesure"]

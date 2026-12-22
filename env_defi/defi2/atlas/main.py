"""Atlas Énergie-Forêt Togo — serveur du tableau de bord (FastAPI).

Routes : `/`, `/api/donnees`, `/api/kpi`, `/api/simulation`, `/api/fraicheur`,
`/api/figure/{cle}`, `/api/export/{jeu}.csv`,
`/api/sante`, `/static`.
Lancement local : `uvicorn main:app` (depuis ce dossier).
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, Request, Response
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

import donnees
import figures
import kpi
from kpi import climat as kpi_climat, complements, electricite as kpi_electricite

STATIQUE = Path(__file__).resolve().parent / "static"
journal = logging.getLogger("atlas")

app = FastAPI()
# Plotly pèse 4,8 Mo : compressé, il passe sous la limite de réponse de Vercel (4,5 Mo)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.mount("/static", StaticFiles(directory=STATIQUE), name="static")


def _page() -> str:
    return (STATIQUE / "index.html").read_text(encoding="utf-8")


# Fonctions `def` : pandas et Plotly sont bloquants, FastAPI les exécute en pool
# de threads. L'ordre des clés JSON est conservé (il porte du sens).
@app.get("/", response_class=HTMLResponse)
def tableau_de_bord():
    return _page()


@app.get("/api/donnees")
def api_donnees():
    """Le bloc complet, pour qui veut refaire ses propres figures."""
    return JSONResponse(donnees.construire())


@app.get("/api/kpi")
def api_kpi():
    """Les 40 KPI du dictionnaire, par identifiant."""
    return JSONResponse(kpi.construire())


@app.get("/api/simulation")
def api_simulation(rural: float, urbain: float = 100, horizon: int = 2030):
    """Simulateur E7 : effort nécessaire pour atteindre une cible d'accès."""
    try:
        return JSONResponse(kpi_electricite.simuler(rural, urbain, horizon))
    except ValueError as erreur:                 # message rédigé pour l'utilisateur
        return JSONResponse({"erreur": str(erreur)}, status_code=422)


@app.get("/api/fraicheur")
def api_fraicheur(seuil: float = 35, base: float = 24):
    """Besoin de fraîcheur T5, avec des seuils réglables."""
    try:
        return JSONResponse(kpi_climat.besoin_fraicheur(seuil, base))
    except ValueError as erreur:
        return JSONResponse({"erreur": str(erreur)}, status_code=422)


def _kpi_tableau() -> pd.DataFrame:
    lignes = []
    for cle, f in kpi.construire().items():
        maj = f["mise_a_jour"] or {}
        lignes.append({"id": cle, "nom": f["nom"], "valeur": f["valeur"], "unite": f["unite"],
                       "annee": f["annee"], "sources": " ".join(f["sources"]),
                       "mise_a_jour_valeur": maj.get("valeur"),
                       "mise_a_jour_annee": maj.get("annee"),
                       "mise_a_jour_mesure": maj.get("mesure"), "limite": f["limite"]})
    return pd.DataFrame(lignes)


#: liste blanche des exports : tout autre nom est refusé
EXPORTS = {
    "kpi": _kpi_tableau,
    "electricite": figures._electricite,
    "biomasse": figures._biomasse,
    "emissions_2018": lambda: figures._carbone()[0],
    "co2_electricite": lambda: figures._carbone()[1].reset_index(),
    "temperatures": figures._temperatures,
    "zones_protegees": figures._sites,
    "banque_mondiale": complements._banque_mondiale,
}


@app.get("/api/export/{jeu}.csv")
def api_export(jeu: str):
    """Un jeu de données en CSV, construit en mémoire."""
    if jeu not in EXPORTS:
        return JSONResponse({"erreur": "jeu inconnu", "disponibles": sorted(EXPORTS)},
                            status_code=404)
    table = EXPORTS[jeu]()
    if table.index.name or isinstance(table.index, pd.MultiIndex):
        table = table.reset_index()
    return Response(table.to_csv(index=False), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{jeu}.csv"'})


@app.get("/api/figure/{cle}")
def api_figure(cle: str, request: Request):
    """Une figure Plotly, pour l'état de filtres passé en paramètres."""
    if cle not in figures.REGISTRE:
        return JSONResponse({"erreur": f"figure inconnue : {cle}",
                             "disponibles": figures.cles()}, status_code=404)
    # paramètre répété : la première valeur l'emporte, comme sous Flask
    params = dict(reversed(request.query_params.multi_items()))
    station = params.get("station")
    if station is not None and station not in kpi.construire()["T1"]["detail"]["stations"]:
        return JSONResponse({"erreur": "station inconnue"}, status_code=404)
    try:
        figure = figures.construire(cle, params)
        charge = json.loads(figure.to_json())
        if params.get("theme") == "dark":
            charge = figures.en_sombre(charge)
    except Exception:                            # noqa: BLE001 — la page doit savoir
        journal.exception("échec de construction de %s", cle)
        return JSONResponse({"erreur": f"échec de construction de {cle}"},
                            status_code=500)
    return Response(json.dumps(charge, ensure_ascii=False),
                    media_type="application/json")


@app.get("/api/sante")
def api_sante():
    """Compte-rendu de chargement : longueur des séries, bornes, volumes."""
    try:
        resume = donnees.resume()
        resume.pop("racine", None)               # chemin serveur : non exposé
        return JSONResponse({"statut": "ok", **resume})
    except Exception:                            # noqa: BLE001 — diagnostic
        journal.exception("échec du chargement")
        return JSONResponse({"statut": "erreur", "message": "échec du chargement"},
                            status_code=500)


@app.exception_handler(404)
def page_absente(request: Request, _erreur):
    """Toute adresse inconnue ramène au tableau de bord, qui est la seule page."""
    # <base> : les chemins relatifs de la page restent justes sur /a/b
    racine = request.scope.get("root_path", "").rstrip("/") + "/"
    return HTMLResponse(_page().replace("<head>", f'<head>\n<base href="{racine}">', 1),
                        status_code=404)

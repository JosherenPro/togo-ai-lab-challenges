"""KPI des forêts (F1 à F4) — série du défi (D1, D4), mise à jour X3 à part."""

from __future__ import annotations

from donnees import source  # amorce l'environnement avant pandas

from . import complements, fiche

SURFACE = "AG.LND.FRST.K2"


def _mise_a_jour_f1() -> dict:
    s = complements.recent(SURFACE)
    annee = max(s)
    return {"valeur": s[annee], "annee": annee, "source": "X3",
            "serie": {"y": list(s), "v": list(s.values())}}


def _mise_a_jour_f3(depuis: int) -> dict:
    """Rythme récent, calculé uniquement sur la série X3 (négatif = hausse)."""
    s = complements.recent(SURFACE)
    fin = max(s)
    return {"valeur": (s[depuis] - s[fin]) / (fin - depuis),
            "annee": f"{depuis}-{fin}", "source": "X3",
            "mesure": "négatif = forêt regagnée"}


def calculer() -> dict[str, dict]:
    km2 = source.serie(SURFACE)
    pct = source.serie("AG.LND.FRST.ZS")
    v = dict(zip(km2["y"], km2["v"]))
    debut, fin = km2["y"][0], km2["y"][-1]
    perte = v[fin] - v[debut]

    periodes = [{"debut": a, "fin": b, "km2_par_an": (v[a] - v[b]) / (b - a)}
                for a, b in ((1990, 2000), (2000, fin))]

    autres = {"foret_km2": km2,
              "cuisson_propre_pct": source.serie("EG.CFT.ACCS.ZS"),
              "biomasse_pct": source.serie_fichier(source.FICHIERS["biomasse"])}
    annees = list(range(min(s["y"][0] for s in autres.values()),
                        max(s["y"][-1] for s in autres.values()) + 1))
    alignees = {}
    for nom, s in autres.items():
        valeurs = dict(zip(s["y"], s["v"]))
        alignees[nom] = {"y": annees, "v": [valeurs.get(a) for a in annees]}

    return {
        "F1": fiche("Surface forestière", v[fin], "km²", fin, ["D1"],
                    {"part_terres_pct": pct["v"][-1], "serie_km2": km2,
                     "serie_pct": pct},
                    _mise_a_jour_f1()),
        "F2": fiche("Perte cumulée depuis 1990", perte, "km²",
                    f"{debut}-{fin}", ["D1"],
                    {"perte_pct": perte / v[debut] * 100,
                     "surface_debut_km2": v[debut], "surface_fin_km2": v[fin],
                     "serie_km2": km2}),
        "F3": fiche("Rythme de perte par période", periodes[-1]["km2_par_an"],
                    "km²/an", f"2000-{fin}", ["D1"],
                    {"periodes": periodes,
                     "moyenne_km2_par_an": -perte / (fin - debut)},
                    _mise_a_jour_f3(fin),
                    "Série en ligne droite entre quelques points : les "
                    "variations annuelles ne sont pas visibles."),
        "F4": fiche("Énergie-bois et forêt, côte à côte", None, "",
                    f"{annees[0]}-{annees[-1]}", ["D1", "D4"], alignees,
                    limite="Les données ne prouvent pas que le bois de feu "
                           "cause le recul de la forêt."),
    }

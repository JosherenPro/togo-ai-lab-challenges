"""KPI C1 à C7 : cuisson et énergie des ménages (dictionnaire, section 3)."""

from __future__ import annotations

from donnees import source

from . import complements, fiche
from .electricite import ANNEE, CIBLE, DEPART, en_yv, recente, serie

COMBUSTIBLES = {"Bois": "SG.COK.WOOD.ZS", "Charbon de bois": "SG.COK.CHCO.ZS",
                "Gaz": "SG.COK.LPGN.ZS", "Électricité": "SG.COK.ELEC.ZS",
                "Paille et résidus": "SG.COK.STRW.ZS"}
CUISSON = "EG.CFT.ACCS.ZS"
CUISSON_URBAINE = "EG.CFT.ACCS.UR.ZS"
CUISSON_RURALE = "EG.CFT.ACCS.RU.ZS"


def calculer() -> dict[str, dict]:
    nat, urb, rur = (serie(c) for c in (CUISSON, CUISSON_URBAINE, CUISSON_RURALE))
    pop = serie("SP.POP.TOTL")
    maj = {"source": "X3"}

    sans = {a: 100 - v for a, v in nat.items()}
    annee_x, cuisson_x, pop_x = recente(CUISSON, "SP.POP.TOTL")
    annee_m, urb_x, rur_x = recente(CUISSON_URBAINE, CUISSON_RURALE)

    combustibles = {nom: serie(code) for nom, code in COMBUSTIBLES.items()}
    enquete = max(combustibles["Bois"])

    pas = (nat[ANNEE] - nat[DEPART]) / (ANNEE - DEPART)

    renouvelables = serie("EG.FEC.RNEW.ZS")
    biomasse = source.serie_fichier(source.FICHIERS["biomasse"])

    # C6 : bornes de la part des ruraux cumulant les deux privations
    sans_elec = 100 - serie("EG.ELC.ACCS.RU.ZS")[ANNEE]
    sans_cuisson = 100 - rur[ANNEE]
    mini = max(0.0, sans_elec + sans_cuisson - 100)
    pop_r = serie("SP.RUR.TOTL")[ANNEE]

    pm25, deces = serie("EN.ATM.PM25.MC.M3"), serie("SH.STA.AIRP.P5")

    return {
        "C1": fiche(
            "Population sans cuisson propre", sans[ANNEE], "%", ANNEE, ["D1"],
            {"personnes": pop[ANNEE] * sans[ANNEE] / 100, "serie": en_yv(sans)},
            {"valeur": 100 - cuisson_x, "annee": annee_x,
             "personnes": pop_x * (100 - cuisson_x) / 100, **maj},
            "Pas seulement le bois : le charbon en fait partie."),
        "C2": fiche(
            "Cuisson propre en ville et à la campagne", urb[ANNEE], "%", ANNEE, ["D1"],
            {"urbain": urb[ANNEE], "rural": rur[ANNEE],
             "series": {"urbain": en_yv(urb), "rural": en_yv(rur)}},
            {"valeur": urb_x, "urbain": urb_x, "rural": rur_x, "annee": annee_m, **maj}),
        "C3": fiche(
            "Combustible principal de cuisson : bois", combustibles["Bois"][enquete],
            "% des ménages", enquete, ["D1"],
            {"combustibles": {n: en_yv(s) for n, s in combustibles.items()},
             "bois_et_charbon": (combustibles["Bois"][enquete]
                                 + combustibles["Charbon de bois"][enquete])},
            limite="Deux enquêtes seulement, 2014 et 2017."),
        "C4": fiche(
            "Rythme de progression de la cuisson propre", pas, "points par an", ANNEE, ["D1"],
            {"fenetre": [DEPART, ANNEE], "niveau": nat[ANNEE], "cible": CIBLE,
             "niveau_cible": min(100.0, max(0.0, nat[ANNEE] + pas * (CIBLE - ANNEE))),
             "annees_pour_100": sans[ANNEE] / pas if pas > 0 else None}),
        "C5": fiche(
            "Renouvelables dans la consommation finale", renouvelables[max(renouvelables)],
            "%", max(renouvelables), ["D1", "D4"],
            {"renouvelables": en_yv(renouvelables), "biomasse": biomasse,
             "biomasse_valeur": biomasse["v"][-1], "biomasse_annee": biomasse["y"][-1]},
            limite="Un taux élevé de renouvelables peut refléter le bois de feu plutôt que le solaire. "
                   "La chute de 1989-1990 ressemble à un changement de méthode."),
        "C6": fiche(
            "Ruraux sans électricité ni cuisson propre (au moins)", mini, "%", ANNEE, ["D1"],
            {"maximum": min(sans_elec, sans_cuisson), "sans_electricite": sans_elec,
             "sans_cuisson_propre": sans_cuisson, "personnes": pop_r * mini / 100},
            limite="Borne minimale : la part réelle est comprise entre ce chiffre et le maximum."),
        "C7": fiche(
            "Exposition moyenne aux particules fines", pm25[max(pm25)], "µg/m³",
            max(pm25), ["D1"],
            {"pm25": en_yv(pm25), "deces_pour_100000": deces[max(deces)],
             "deces_annee": max(deces)},
            limite="Pollution extérieure et domestique confondues ; taux de décès "
                   "standardisé, à ne pas multiplier par la population."),
    }

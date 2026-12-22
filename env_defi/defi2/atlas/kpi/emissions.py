"""KPI G1 à G6 : émissions de gaz à effet de serre (`fusion/KPI_DICTIONNAIRE.md`, § 5)."""

from __future__ import annotations

from axes.carbone import indicateurs as ind  # amorce l'environnement
from donnees import source

from . import complements, fiche

#: Année de la comparaison régionale (G5).
ANNEE_VOISINS = 2022


def _wdi(code: str, annee: int) -> float:
    s = source.serie(code)
    return dict(zip(s["y"], s["v"]))[annee]


def calculer() -> dict:
    an = ind.ANNEE_INVENTAIRE
    inv = ind.charger_inventaire()
    # sans ce contrôle, additionner les trois gaz n'aurait aucun sens
    if (ind.controle_additivite(inv)["verdict"] != "Cohérent").any():
        raise ValueError("Inventaire GES non additif : unité de la source ambiguë.")

    par_secteur = {s: float(v) for s, v in inv["total"].items()}
    total = sum(par_secteur.values())
    noms = ind.SECTEURS_LIBELLE

    matrice = {s: {g: float(inv.loc[s, g]) for g in ind.GAZ_COMPOSANTS} for s in inv.index}
    par_gaz = {g: sum(matrice[s][g] for s in matrice) for g in ind.GAZ_COMPOSANTS}
    secteur_par_gaz = {}
    for g, t in par_gaz.items():
        s = max(matrice, key=lambda s: matrice[s][g])
        secteur_par_gaz[g] = {"secteur": s, "libelle": noms[s], "valeur_gg": matrice[s][g],
                              "total_gaz_gg": t, "part": 100 * matrice[s][g] / t}
    gaz_par_secteur = {}
    for s, ligne in matrice.items():
        g = max(ligne, key=ligne.get)
        gaz_par_secteur[s] = {"gaz": g, "libelle": ind.GAZ[g]["libelle"], "valeur_gg": ligne[g],
                              "part": 100 * ligne[g] / par_secteur[s]}

    co2 = source.serie_fichier(source.FICHIERS["co2"])
    elec = dict(zip(co2["y"], co2["v"]))
    depuis_1990 = {a: v for a, v in elec.items() if a >= 1990}
    dernier, pic = max(elec), max(elec, key=elec.get)

    bm_avec_terres = _wdi("EN.GHG.ALL.LU.MT.CE.AR5", an)
    bm_hors_terres = _wdi("EN.GHG.ALL.MT.CE.AR5", an)
    bm_terres = _wdi("EN.GHG.CO2.LU.MT.CE.AR5", an)
    bm_elec = _wdi("EN.GHG.CO2.PI.MT.CE.AR5", an)
    inventaire_mt = total / 1000

    voisins = complements.co2_voisins(ANNEE_VOISINS)

    return {
        "G1": fiche(
            "Total national et part par secteur", total, "Gg éq. CO₂", an, ["D2"],
            {"secteurs": [{"cle": s, "nom": noms[s], "valeur_gg": v, "part": 100 * v / total}
                          for s, v in sorted(par_secteur.items(), key=lambda x: -x[1])]},
            limite="Une seule année d'inventaire ; unité « Gg » lue comme des Gg éq. CO₂."),
        "G2": fiche(
            "Croisement secteur × gaz", 100 * par_gaz["co2"] / total, "% de CO₂", an, ["D2"],
            {"matrice_gg": matrice, "total_par_gaz_gg": par_gaz,
             "part_par_gaz": {g: 100 * v / total for g, v in par_gaz.items()},
             "premier_secteur_par_gaz": secteur_par_gaz,
             "premier_gaz_par_secteur": gaz_par_secteur}),
        "G3": fiche(
            "CO₂ de la production d'électricité", elec[dernier], "Mt CO₂e", dernier, ["D5"],
            {"serie": {"y": list(depuis_1990), "v": list(depuis_1990.values())},
             "valeur_1990": elec[1990], "multiplication": elec[dernier] / elec[1990],
             "annee_pic": pic, "valeur_pic": elec[pic]}),
        "G4": fiche(
            "Poids de l'électricité dans le bilan", 100 * elec[an] / inventaire_mt, "%", an,
            ["D5", "D2", "D1"],
            {"electricite_mt": elec[an], "inventaire_mt": inventaire_mt,
             "part_banque_mondiale_hors_terres": 100 * bm_elec / bm_hors_terres,
             "electricite_banque_mondiale_mt": bm_elec,
             "total_banque_mondiale_hors_terres_mt": bm_hors_terres},
            limite="Deux sources différentes. La base Banque mondiale, hors usage des "
                   "terres, donne une part plus élevée."),
        "G5": fiche(
            "CO₂ par habitant et comparaison régionale", voisins["TGO"], "t CO₂ / hab.",
            ANNEE_VOISINS, ["X4"],
            {"pays": [{"iso3": i, "nom": ind.PAYS[i], "valeur": v}
                      for i, v in sorted(voisins.items(), key=lambda x: x[1])]},
            limite="CO₂ des énergies fossiles et du ciment seulement : ni usage des terres, "
                   "ni méthane, ni N₂O. Non comparable au total de l'inventaire national."),
        "G6": fiche(
            "Écart entre les inventaires", inventaire_mt - bm_avec_terres, "Mt CO₂e", an,
            ["D2", "D1"],
            {"inventaire_mt": inventaire_mt,
             "banque_mondiale_avec_terres_mt": bm_avec_terres,
             "banque_mondiale_hors_terres_mt": bm_hors_terres,
             "inventaire_afat_mt": par_secteur["afat"] / 1000,
             "banque_mondiale_co2_terres_mt": bm_terres},
            limite="Les données ne disent pas laquelle des deux estimations est la bonne. "
                   "La part de l'usage des terres dans l'inventaire national en dépend."),
    }

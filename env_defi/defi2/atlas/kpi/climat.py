"""KPI T1 à T6 : climat et besoins en énergie (`fusion/KPI_DICTIONNAIRE.md`, § 6)."""

from __future__ import annotations

import calendar
import statistics

from axes.climat import indicateurs as ind  # amorce l'environnement
from axes.cartographie.indicateurs import STATIONS  # {station: (longitude, latitude)}

from . import complements, fiche

PERIODE = "2013-2019"
BORNES_SEUILS = (15, 45)


def _du_sud_au_nord() -> list[str]:
    return sorted(STATIONS, key=lambda s: STATIONS[s][1])


def besoin_fraicheur(seuil_chaud: float = 35, base: float = 24) -> dict:
    """Besoin de fraîcheur par station, du sud au nord.

    `mois` : mois par an dont la Tmax moyenne atteint `seuil_chaud`.
    `degres_jours` : somme de max(0, (Tmax+Tmin)/2 − base) × jours du mois, par an.
    """
    bas, haut = BORNES_SEUILS
    for nom, v in (("Seuil de chaleur", seuil_chaud), ("Base", base)):
        if not bas <= v <= haut:
            raise ValueError(f"{nom} {v:g} °C : attendu entre {bas} et {haut} °C.")

    releves = ind.charger_temperatures().pivot_table(
        index=["station", "annee", "mois"], columns="mesure", values="valeur")
    out = {}
    for station in _du_sud_au_nord():
        d = releves.loc[station]                      # index (année, mois)
        annees = d.index.get_level_values("annee").nunique()
        jours = [calendar.monthrange(a, m)[1] for a, m in d.index]
        exces = ((d["max"] + d["min"]) / 2 - base).clip(lower=0)
        out[station] = {"latitude": STATIONS[station][1],
                        "mois": int((d["max"] >= seuil_chaud).sum()) / annees,
                        "degres_jours": float((exces * jours).sum()) / annees}
    return out


def calculer() -> dict:
    temps = ind.charger_temperatures()
    annuelles = {m: ind.moyennes_annuelles(temps, m) for m in ("max", "min")}
    moy = {m: {s: float(v) for s, v in t.mean(axis=1).items()} for m, t in annuelles.items()}
    stations = _du_sud_au_nord()

    # T1
    chaude = max(moy["max"], key=moy["max"].get)
    fraiche = min(moy["min"], key=moy["min"].get)

    # T2
    moyenne = {s: (moy["max"][s] + moy["min"][s]) / 2 for s in stations}
    latitudes = [STATIONS[s][1] for s in stations]
    maximales = [moy["max"][s] for s in stations]
    droite = statistics.linear_regression(latitudes, maximales)
    ecart = {nom: v["Dapaong"] - v["Lomé"]
             for nom, v in (("max", moy["max"]), ("min", moy["min"]), ("moyenne", moyenne))}

    # T3
    matrice = {
        m: {"annees": [int(a) for a in t.columns],
            "valeurs": {s: [float(v) for v in t.loc[s]] for s in stations},
            "ecarts": {s: [float(v) for v in ind.anomalies(t, "annee").loc[s]]
                       for s in stations}}
        for m, t in annuelles.items()}

    # T4
    profils = {}
    for s in stations:
        p = ind.profil_mensuel(temps, s)
        profils[s] = {cle: [float(v) for v in p[cle]] for cle in ("max", "min", "amplitude")}
    national = [statistics.fmean(profils[s]["max"][i] for s in stations) for i in range(12)]
    mois_chaud = national.index(max(national))

    # T5
    besoin = besoin_fraicheur()
    fort = max(besoin, key=lambda s: besoin[s]["degres_jours"])

    # T6
    soleil = complements.solaire()
    ensoleillees = [{"station": s, "latitude": STATIONS[s][1], "valeur": soleil[s]}
                    for s in stations]
    meilleure = max(stations, key=soleil.get)

    return {
        "T1": fiche(
            "Station la plus chaude et la plus fraîche", chaude, "", PERIODE, ["D3"],
            {"chaude": {"station": chaude, "tmax": moy["max"][chaude]},
             "fraiche": {"station": fraiche, "tmin": moy["min"][fraiche]},
             "stations": {s: {"max": moy["max"][s], "min": moy["min"][s]} for s in stations}}),
        "T2": fiche(
            "Gradient sud-nord", ecart["max"], "°C", PERIODE, ["D3"],
            {"ecart_dapaong_lome": ecart,
             "regression": {"pente": droite.slope, "ordonnee": droite.intercept,
                            "r": statistics.correlation(latitudes, maximales)},
             "stations": [{"station": s, "latitude": STATIONS[s][1], "tmax": moy["max"][s]}
                          for s in stations]},
            limite="L'altitude joue aussi : une station de montagne au sud peut être "
                   "la plus fraîche."),
        "T3": fiche(
            "Matrice stations × années", len(stations), "stations", PERIODE, ["D3"], matrice,
            limite="Sept ans ne suffisent pas pour parler de changement climatique."),
        "T4": fiche(
            "Profil mensuel", ind.MOIS_LONGS[mois_chaud], "", PERIODE, ["D3"],
            {"mois": list(ind.MOIS_LONGS), "stations": profils, "tmax_toutes_stations": national,
             "tmax_du_mois": national[mois_chaud]}),
        "T5": fiche(
            "Besoin de fraîcheur", besoin[fort]["degres_jours"], "degrés-jours / an", PERIODE,
            ["D3"], {"station": fort, "seuil_chaud": 35, "base": 24, "stations": besoin},
            limite="Calcul sur des moyennes mensuelles. Les seuils sont des conventions. "
                   "Aucune donnée de consommation ne permet de vérifier la demande réelle."),
        "T6": fiche(
            "Potentiel solaire", soleil[meilleure], "kWh/m²/jour", "2001-2025", ["X2"],
            {"station": meilleure, "stations": ensoleillees},
            limite="Grille large : deux villes voisines peuvent avoir la même valeur."),
    }

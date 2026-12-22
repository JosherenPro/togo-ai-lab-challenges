"""KPI E1 à E9 : électrification (fiches du dictionnaire, section 2)."""

from __future__ import annotations

from statistics import linear_regression

from donnees import source

from . import complements, fiche

ANNEE, CIBLE, DEPART = 2022, 2030, 2019
DEPARTS_SENSIBILITE = (2010, 2015, 2017, 2019)
CODES = {"national": "EG.ELC.ACCS.ZS", "urbain": "EG.ELC.ACCS.UR.ZS",
         "rural": "EG.ELC.ACCS.RU.ZS"}
PAYS = {"GHA": "Ghana", "CIV": "Côte d'Ivoire", "SEN": "Sénégal", "TGO": "Togo",
        "BEN": "Bénin", "BFA": "Burkina Faso"}


def serie(code: str) -> dict[int, float]:
    """Série D1 sous la forme {année: valeur}."""
    s = source.serie(code)
    return dict(zip(s["y"], s["v"]))


def en_yv(d: dict) -> dict:
    """{année: valeur} vers {y: [], v: []}."""
    return {"y": list(d), "v": list(d.values())}


def recente(*codes: str) -> tuple:
    """Dernière année X3 commune à tous les codes, et les valeurs de cette année."""
    series = [complements.recent(c) for c in codes]
    annee = max(set.intersection(*(set(s) for s in series)))
    return (annee, *(s[annee] for s in series))


def rythme(valeurs: dict, depart: int, fin: int) -> dict:
    """Rythme observé, rythme requis pour la cible et facteur d'accélération.

    Le facteur vaut None si le rythme est nul ou négatif.
    """
    observe = (valeurs[fin] - valeurs[depart]) / (fin - depart)
    requis = (100 - valeurs[fin]) / (CIBLE - fin)
    return {"depart": depart, "fin": fin, "rythme": observe, "requis": requis,
            "facteur": requis / observe if observe > 0 else None}


def _prolonge(valeurs: dict, horizon: int) -> float:
    """Droite du rythme 2019-2022, plafonnée entre 0 et 100."""
    pente = (valeurs[ANNEE] - valeurs[DEPART]) / (ANNEE - DEPART)
    return min(100.0, max(0.0, valeurs[ANNEE] + pente * (horizon - ANNEE)))


def _part_urbaine(horizon: int) -> float:
    """Part urbaine (%) à l'horizon, régression linéaire 2012-2022."""
    part = serie("SP.URB.TOTL.IN.ZS")
    annees = range(2012, ANNEE + 1)
    pente, origine = linear_regression(annees, [part[a] for a in annees])
    return min(100.0, max(0.0, origine + pente * horizon))


def _national(part_urbaine: float, urbain: float, rural: float) -> float:
    return (part_urbaine * urbain + (100 - part_urbaine) * rural) / 100


def projeter(horizon: int) -> dict:
    """Accès à l'horizon si le rythme 2019-2022 continue (E6), national recomposé."""
    part = _part_urbaine(horizon)
    urbain = _prolonge(serie(CODES["urbain"]), horizon)
    rural = _prolonge(serie(CODES["rural"]), horizon)
    return {"part_urbaine": part, "urbain": urbain, "rural": rural,
            "national": _national(part, urbain, rural)}


def simuler(rural: float, urbain: float, horizon: int) -> dict:
    """Simulateur 2030 (E7) : effet de taux d'accès visés à un horizon donné."""
    if horizon not in range(2025, 2051):
        raise ValueError("L'horizon doit être une année entre 2025 et 2050.")
    urb, rur = serie(CODES["urbain"]), serie(CODES["rural"])
    for nom, vise, actuel in (("rural", rural, rur[ANNEE]), ("urbain", urbain, urb[ANNEE])):
        if not actuel <= vise <= 100:
            raise ValueError(f"Taux {nom} : entre {actuel} (niveau {ANNEE}) et 100 %.")

    pop = serie("SP.POP.TOTL")
    croissance = (pop[ANNEE] / pop[2012]) ** (1 / (ANNEE - 2012)) - 1
    population = pop[ANNEE] * (1 + croissance) ** (horizon - ANNEE)
    raccordes = pop[ANNEE] * serie(CODES["national"])[ANNEE] / 100
    part = _part_urbaine(horizon)

    def effort(taux_urbain: float, taux_rural: float) -> dict:
        national = _national(part, taux_urbain, taux_rural)
        personnes = population * national / 100 - raccordes
        return {"urbain": taux_urbain, "rural": taux_rural, "national": national,
                "personnes": personnes, "par_an": personnes / (horizon - ANNEE)}

    vise = effort(urbain, rural)
    tendance = projeter(horizon)
    constant = effort(tendance["urbain"], tendance["rural"])
    return {
        "horizon": int(horizon), "rural": rural, "urbain": urbain,
        "part_urbaine": part, "population": population,
        "croissance_annuelle": croissance * 100,
        "national": vise["national"], "personnes": vise["personnes"],
        "par_an": vise["par_an"], "rythme_constant": constant,
        "facteur": (vise["par_an"] / constant["par_an"]
                    if constant["par_an"] > 0 else None),
    }


def calculer() -> dict[str, dict]:
    nat, urb, rur = (serie(c) for c in CODES.values())
    pop, pop_u, pop_r = (serie(c) for c in ("SP.POP.TOTL", "SP.URB.TOTL", "SP.RUR.TOTL"))

    annee_x, nat_x, urb_x, rur_x = recente(*CODES.values())
    maj = {"annee": annee_x, "source": "X3"}

    ecart = {a: urb[a] - rur[a] for a in urb if a in rur}
    sans = {a: pop[a] * (1 - nat[a] / 100) for a in nat if a in pop}
    annee_p, pop_x, nat_p = recente("SP.POP.TOTL", CODES["national"])
    pop_revisee = complements.recent("SP.POP.TOTL")[ANNEE]

    sans_r = pop_r[ANNEE] * (1 - rur[ANNEE] / 100)
    sans_u = pop_u[ANNEE] * (1 - urb[ANNEE] / 100)

    milieux = {n: rythme(s, DEPART, ANNEE) for n, s in
               (("national", nat), ("urbain", urb), ("rural", rur))}
    rur_maj = rythme(complements.recent(CODES["rural"]), 2021, 2024)

    tendance = projeter(CIBLE)

    exemple = simuler(50, 100, CIBLE)

    coupures = {nom: en_yv(serie(code)) for nom, code in
                (("coupures_par_mois", "IC.ELC.OUTG"),
                 ("entreprises_touchees", "IC.ELC.OUTG.ZS"),
                 ("ventes_perdues", "IC.FRM.OUTG.ZS"))}
    frequence = coupures["coupures_par_mois"]
    touchees_x = complements.recent("IC.ELC.OUTG.ZS")
    annee_c = max(touchees_x)

    voisins = sorted(
        ({"iso3": i, "pays": n, "valeur": complements.recent(CODES["national"], i)[ANNEE]}
         for i, n in PAYS.items()), key=lambda p: -p["valeur"])

    return {
        "E1": fiche(
            "Accès à l'électricité", nat[ANNEE], "%", ANNEE, ["D1"],
            {"national": en_yv(nat), "urbain": en_yv(urb), "rural": en_yv(rur),
             "annee_choisie": {"national": nat[ANNEE], "urbain": urb[ANNEE],
                               "rural": rur[ANNEE]}},
            {"valeur": nat_x, "urbain": urb_x, "rural": rur_x, **maj},
            "Moyenne nationale : aucune donnée par région ou préfecture."),
        "E2": fiche(
            "Écart ville-campagne", ecart[ANNEE], "points", ANNEE, ["D1"],
            {"serie": en_yv(ecart), "annee_depart": min(ecart),
             "valeur_depart": ecart[min(ecart)]},
            {"valeur": urb_x - rur_x, **maj}),
        "E3": fiche(
            "Population sans électricité", sans[ANNEE], "personnes", ANNEE, ["D1"],
            {"serie": en_yv(sans), "population": pop[ANNEE], "acces_national": nat[ANNEE]},
            {"valeur": pop_x * (1 - nat_p / 100), "annee": annee_p, "source": "X3",
             "population": pop_x, "acces_national": nat_p,
             "population_revisee_2022": pop_revisee,
             "valeur_2022_revisee": pop_revisee * (1 - nat[ANNEE] / 100)},
            "La Banque mondiale a depuis révisé à la baisse la population 2022."),
        "E4": fiche(
            "Part rurale du déficit", 100 * sans_r / (sans_r + sans_u), "%", ANNEE, ["D1"],
            {"ruraux_sans_acces": sans_r, "urbains_sans_acces": sans_u,
             "total_sans_acces": sans_r + sans_u,
             "national_recompose": 100 * (1 - (sans_r + sans_u) / (pop_r[ANNEE] + pop_u[ANNEE])),
             "national_publie": nat[ANNEE]},
            limite="Les taux par milieu ne recomposent pas exactement le taux national publié."),
        "E5": fiche(
            "Accélération rurale requise pour 2030", milieux["rural"]["facteur"], "×",
            ANNEE, ["D1"],
            {"cible": CIBLE, "milieux": milieux,
             "sensibilite": [rythme(rur, d, ANNEE) for d in DEPARTS_SENSIBILITE]},
            {"valeur": rur_maj["facteur"], "annee": rur_maj["fin"], "source": "X3", **rur_maj},
            "Le facteur dépend fortement de l'année de départ."),
        "E6": fiche(
            "Accès national projeté à rythme constant", tendance["national"], "%",
            CIBLE, ["D1"],
            {**{c: tendance[c] for c in ("part_urbaine", "urbain", "rural")},
             "fenetre": [DEPART, ANNEE]},
            limite="Prolongement linéaire, pas une prévision."),
        "E7": fiche(
            "Simulateur 2030 : accès national visé", exemple["national"], "%", CIBLE, ["D1"],
            {"exemple": exemple, "universel": simuler(100, 100, CIBLE),
             "niveaux_2022": {"rural": rur[ANNEE], "urbain": urb[ANNEE]}}),
        "E8": fiche(
            "Coupures d'électricité subies par les entreprises", frequence["v"][-1],
            "par mois", frequence["y"][-1], ["D1"], coupures,
            {"valeur": touchees_x[annee_c], "annee": annee_c, "source": "X3",
             "mesure": "entreprises touchées (%)"},
            "Enquêtes auprès d'entreprises, deux années seulement ; rien sur les ménages."),
        "E9": fiche(
            "Accès à l'électricité : Togo et voisins",
            next(p["valeur"] for p in voisins if p["iso3"] == "TGO"), "%", ANNEE, ["X3"],
            {"pays": voisins}),
    }

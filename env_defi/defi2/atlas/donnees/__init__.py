"""Assemblage du bloc de données servi au tableau de bord.

Une seule fonction publique, `construire()`, qui renvoie exactement la structure
que le script de la page attend. Rien n'y est saisi à la main : chaque série est
lue dans `opendata_togo/`, et les codes WDI sont déclarés ci-dessous.

Le résultat est mis en cache — les fichiers ne changent pas pendant la vie du
serveur, et le recalcul complet coûte environ une seconde.
"""

from __future__ import annotations

from . import source          # en premier : il amorce l'environnement
from . import climat, ges, zones  # noqa: E402

#: Séries WDI de la page. Le nombre de décimales suit la précision réellement
#: publiée : arrondir plus fin donnerait une fausse impression d'exactitude.
CODES_WDI = {
    "elecNat": ("EG.ELC.ACCS.ZS", 2),         # accès à l'électricité, national
    "elecUrb": ("EG.ELC.ACCS.UR.ZS", 2),      # …urbain
    "elecRur": ("EG.ELC.ACCS.RU.ZS", 2),      # …rural
    "cook": ("EG.CFT.ACCS.ZS", 2),            # accès à la cuisson propre
    "forest": ("AG.LND.FRST.K2", 2),          # surface forestière, km²
    "ghg": ("EN.GHG.ALL.MT.CE.AR5", 2),       # GES hors UTCATF, Mt CO₂e
    "pop": ("SP.POP.TOTL", 0),                # population totale
    "rurPct": ("SP.RUR.TOTL.ZS", 2),          # part rurale, %
    "waterNat": ("SH.H2O.BASW.ZS", 2),        # eau potable de base, national
    "waterRur": ("SH.H2O.BASW.RU.ZS", 2),     # …rural
    "waterUrb": ("SH.H2O.BASW.UR.ZS", 2),     # …urbain
    "pm25": ("EN.ATM.PM25.MC.M3", 2),         # particules fines, µg/m³
    "renew": ("EG.FEC.RNEW.ZS", 2),           # renouvelables, % énergie finale
}

#: Fenêtres de lecture, quand la source remonte plus loin que ce que la page
#: montre. Ce ne sont pas des troncatures de confort : chaque borne est celle
#: retenue à la conception des figures, pour que les séries d'un même graphique
#: soient comparables entre elles.
#:
#: * `pop` et `rurPct` commencent en 1998, avec la série d'électrification
#:   qu'elles servent à convertir en nombre de personnes ;
#: * `ghg` et `co2elec` commencent en 1990, année de référence des inventaires ;
#: * `pm25` et `renew` commencent en 2000, avec les séries d'accès de la même
#:   page.
#:
#: Élargir une fenêtre ici élargit l'axe de la figure correspondante : c'est un
#: choix de lecture, pas un réglage technique.
FENETRES = {
    "pop": (1998, None), "rurPct": (1998, None),
    "ghg": (1990, None), "co2elec": (1990, None),
    "pm25": (2000, None), "renew": (2000, None),
}

_CACHE: dict | None = None


def construire(forcer: bool = False) -> dict:
    """Le bloc complet, prêt à être injecté dans la page."""
    global _CACHE
    if _CACHE is not None and not forcer:
        return _CACHE

    manquants = source.verifier_fichiers()
    if manquants:
        raise FileNotFoundError("Fichiers source absents :\n  " + "\n  ".join(manquants))

    bloc = {}
    for cle, (code, decimales) in CODES_WDI.items():
        debut, fin = FENETRES.get(cle, (None, None))
        bloc[cle] = source.serie(code, decimales, debut=debut, fin=fin)

    # Ces deux séries ne sont pas dans le fichier WDI large : elles ont leur
    # propre export, au format de l'API Banque mondiale.
    bloc["co2elec"] = source.serie_fichier(source.FICHIERS["co2"], 4,
                                           *FENETRES.get("co2elec", (None, None)))
    bloc["biomass"] = source.serie_fichier(source.FICHIERS["biomasse"], 2)

    bloc["temps"] = climat.construire()
    bloc["zones"] = zones.construire()
    bloc["ges"] = ges.construire()

    _CACHE = bloc
    return bloc


def resume() -> dict:
    """Compte-rendu court du chargement, pour la route de diagnostic."""
    bloc = construire()
    series = {cle: len(valeur["y"]) for cle, valeur in bloc.items()
              if isinstance(valeur, dict) and "y" in valeur}
    return {
        "racine": str(source.PROJECT_DIR),
        "series": series,
        "annees_series": {cle: [bloc[cle]["y"][0], bloc[cle]["y"][-1]]
                          for cle in series if bloc[cle]["y"]},
        "stations": len(bloc["temps"]["cities"]),
        "mois_releves": len(bloc["temps"]["mois"]),
        "zones": len(bloc["zones"]),
        "surface_protegee_km2": round(sum(z["km2"] for z in bloc["zones"]), 1),
        "ges_total_gg": bloc["ges"]["total"],
    }

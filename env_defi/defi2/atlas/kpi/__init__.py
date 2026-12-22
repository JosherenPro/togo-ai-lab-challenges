"""Les 40 KPI du tableau de bord : un seul endroit où chaque chiffre est calculé.

Chaque module expose `calculer() -> dict[str, dict]`, une fiche par identifiant
du dictionnaire (`fusion/KPI_DICTIONNAIRE.md`). Les valeurs ne sont pas
arrondies ici : l'arrondi appartient à l'affichage.
"""

from __future__ import annotations

import functools


def fiche(nom: str, valeur, unite: str, annee, sources: list[str],
          detail: dict | None = None, mise_a_jour: dict | None = None,
          limite: str = "") -> dict:
    """Forme commune d'un KPI.

    valeur       chiffre principal (nombre, ou texte pour un nom de site)
    annee        année de la valeur, ou période « 2013-2019 »
    sources      références du dictionnaire : D1…D6, X1…X4
    detail       tout le reste : séries, ventilations, valeurs secondaires
    mise_a_jour  valeur plus récente (source X3), jamais mélangée à `valeur`
    """
    return {"nom": nom, "valeur": valeur, "unite": unite, "annee": annee,
            "sources": sources, "detail": detail or {},
            "mise_a_jour": mise_a_jour, "limite": limite}


@functools.lru_cache(maxsize=1)
def construire() -> dict[str, dict]:
    from . import climat, cuisson, electricite, emissions, forets, zones
    blocs: dict[str, dict] = {}
    for module in (electricite, cuisson, forets, emissions, climat, zones):
        nouveau = module.calculer()
        doublons = blocs.keys() & nouveau.keys()
        if doublons:
            raise ValueError(f"KPI calculés deux fois : {sorted(doublons)}")
        blocs.update(nouveau)
    return blocs

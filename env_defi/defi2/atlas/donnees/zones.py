"""Les 53 forêts classées et zones protégées — géométrie et grandeurs dérivées.

La source ne donne qu'un `MULTIPOLYGON` WGS84 par site. Ni superficie, ni
centroïde, ni statut normalisé : **tout est calculé ici**.

* **superficie** — formule de Gauss sur les sommets, après passage des degrés en
  kilomètres avec la correction `cos(latitude)`. Aux latitudes du Togo, sur des
  sites de quelques kilomètres, l'approximation plane coûte moins de 1 % ;
* **centroïde** — moyenne des sommets, c'est le point porté sur la carte ;
* **statut** — `etab_creation_date` mélange des années et des marqueurs
  d'ignorance (`Nsp`, `Nps`, `Jadis`, vide). Tout ce qui n'est pas une année est
  compté comme non documenté.

`auditer_geometries()` vérifie d'abord qu'aucun contour n'a de partie multiple :
la formule de Gauss appliquée à plat ne saurait pas les additionner. Les anneaux
intérieurs, eux, sont retranchés — le jeu en compte un, sur Asrama.

La **géométrie** est empruntée au module d'axe, comme l'indice. Elle a d'abord
été réécrite ici, et les deux copies ont divergé : celle-ci agrégeait l'anneau
intérieur d'Asrama à son contour extérieur. Deux implémentations d'un même calcul
finissent toujours par se contredire.

L'**indice de priorité**, lui, est emprunté au module d'axe et non recopié : une
seconde implémentation dériverait de la première dès la première retouche de
méthode — c'est exactement ce qui est arrivé à la version précédente, où la page
classait encore selon l'ancien calcul quand les figures suivaient le nouveau.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from . import source

KM_PAR_DEGRE_LAT = 110.57
KM_PAR_DEGRE_LON = 111.32

#: Valeurs de `etab_creation_date` qui signifient « on ne sait pas ».
NON_DOCUMENTE = re.compile(r"^(nsp|nps|jadis|)$", re.IGNORECASE)

def _geometrie():
    """La géométrie, empruntée au module d'axe — comme l'indice.

    Elle était réécrite ici. Les deux copies ont divergé : celle-ci agrégeait
    l'anneau intérieur d'Asrama au contour extérieur, ce qui déplaçait son
    centroïde de 30 mètres et faisait échouer le contrôle de parité. Une seule
    implémentation, une seule vérité.
    """
    return _indice()


def _indice():
    """L'indice de priorité, emprunté au module d'axe.

    Il n'est pas réécrit ici : une seconde implémentation dériverait de la
    première à la première retouche de méthode. Le module d'axe est la
    référence, y compris pour ce que sert le tableau de bord.
    """
    import sys
    racine = Path(__file__).resolve().parents[1]
    if str(racine) not in sys.path:
        sys.path.insert(0, str(racine))
    from axes.cartographie import indicateurs as carto
    return carto


def construire() -> list[dict]:
    """Le bloc `zones` du tableau de bord, un dictionnaire par site."""
    brut = pd.read_csv(source.FICHIERS["zones"])

    geo = _geometrie()
    audit = geo.auditer_geometries(brut)
    if audit["parties"].max() > 1:
        raise ValueError(
            "Géométries à parties multiples détectées : la formule de Gauss à "
            "plat ne les couvre pas. Passer par une bibliothèque géométrique.")

    sites = []
    for _, ligne in brut.iterrows():
        pts = geo.sommets(ligne["geometry"])
        lon, lat = geo.centroide(pts)
        sites.append({
            "nom": ligne["etab_nom"],
            "reg": ligne["region_nom_bdd"],
            "pref": ligne["prefecture_nom_bdd"],
            "com": ligne["commune_nom_bdd"],
            "loc": ligne["nom_localite"],
            "date": str(ligne["etab_creation_date"]).strip(),
            "km2": round(geo.aire_km2_nette(ligne["geometry"]), 2),
            "lon": round(lon, 4),
            "lat": round(lat, 4),
        })

    # --- l'indice de priorité, calculé par le module d'axe et joint ici
    carto = _indice()
    notes = carto.scorer(carto.table_sites(brut)).set_index("site")
    for site in sites:
        ligne = notes.loc[site["nom"]]
        ligne = ligne.iloc[0] if getattr(ligne, "ndim", 1) > 1 else ligne
        site["score"] = round(float(ligne["score"]), 1)
        site["enjeu"] = round(float(ligne["enjeu"]), 1)
        site["fragilite"] = round(float(ligne["fragilite"]), 1)
        site["stress"] = round(float(ligne["stress"]), 2)
        site["tmax"] = round(float(ligne["temperature_max_c"]), 1)
        site["station"] = str(ligne["station"])
        site["doc"] = 0 if bool(ligne["documente"]) else 1
        site["faible"] = 1 if bool(ligne["contour_faible"]) else 0
    return sites

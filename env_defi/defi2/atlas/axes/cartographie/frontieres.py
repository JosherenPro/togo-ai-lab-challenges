"""Limites administratives du Togo — national, régions, préfectures.

Aucun des six fichiers du défi ne contient de frontière : ils donnent le contour
des sites protégés, pas celui du pays qui les entoure. Ces limites viennent donc
d'une source externe, **geoBoundaries** (William & Mary geoLab, licence CC-BY
4.0), livrée avec l'application dans `donnees/geo/`.

Deux niveaux, deux usages :

* **régions** (5) — le découpage que porte déjà le fichier des sites, dans la
  colonne `region_nom_bdd`. Il sert de repère de lecture sur la carte ;
* **préfectures** (37) — le niveau auquel se décide l'action, et celui que
  désigne le classement de priorité.

Les tracés sont les versions simplifiées : à l'échelle du pays, la version
complète pèse dix fois plus pour un rendu identique.
"""

from __future__ import annotations

import functools
import json
import unicodedata
from pathlib import Path

#: Les fichiers sont livrés avec l'application, pas téléchargés à l'exécution :
#: le tableau de bord doit s'afficher sans accès réseau.
DOSSIER_GEO = Path(__file__).resolve().parents[2] / "donnees" / "geo"
FICHIERS = {
    "regions": DOSSIER_GEO / "togo-regions.geojson",
    "prefectures": DOSSIER_GEO / "togo-prefectures.geojson",
}

#: geoBoundaries suffixe les régions (« Kara Region ») là où le fichier des
#: sites ne le fait pas. La normalisation rapproche les deux vocabulaires.
_SUFFIXES = (" region", " prefecture", " préfecture")


#: Deux écarts réels entre le fond de carte et le fichier des sites, laissés
#: visibles plutôt que masqués :
#:
#: * `Tandjouare` / `Tandjoaré` — simple variante de transcription ;
#: * `Kpendjal` / `Kpendjal-Ouest` — le fond précède la scission de la
#:   préfecture. Les sites de Kpendjal-Ouest se rattachent donc au contour de
#:   l'ancienne Kpendjal, qui les contient.
ALIAS = {"tandjoare": "tandjouare", "kpendjal-ouest": "kpendjal",
         "kpendjal-est": "kpendjal"}


def _clef(nom: str) -> str:
    """Nom comparable : sans accent, sans suffixe, sans casse."""
    sans_accent = "".join(c for c in unicodedata.normalize("NFD", str(nom))
                          if unicodedata.category(c) != "Mn").lower().strip()
    for suffixe in _SUFFIXES:
        if sans_accent.endswith(suffixe):
            sans_accent = sans_accent[: -len(suffixe)].strip()
    return ALIAS.get(sans_accent, sans_accent)


def _anneaux(geometrie: dict) -> list[list[tuple[float, float]]]:
    """Anneaux extérieurs d'une géométrie GeoJSON, quel que soit son type."""
    if geometrie["type"] == "Polygon":
        parties = [geometrie["coordinates"]]
    elif geometrie["type"] == "MultiPolygon":
        parties = geometrie["coordinates"]
    else:
        return []
    return [[(float(x), float(y)) for x, y in partie[0]] for partie in parties]


@functools.lru_cache(maxsize=4)
def charger(niveau: str = "regions") -> tuple:
    """Entités d'un niveau : `(nom, clef, [anneaux])`, en tuple pour le cache."""
    chemin = FICHIERS[niveau]
    if not chemin.is_file():
        return ()
    brut = json.loads(chemin.read_text(encoding="utf-8"))
    entites = []
    for entite in brut["features"]:
        nom = entite["properties"].get("shapeName", "")
        anneaux = _anneaux(entite["geometry"])
        if anneaux:
            entites.append((nom, _clef(nom), tuple(tuple(a) for a in anneaux)))
    return tuple(entites)


def noms(niveau: str = "regions") -> list[str]:
    return [nom for nom, _clef, _anneaux in charger(niveau)]


def centroides(niveau: str = "regions") -> dict[str, tuple[float, float]]:
    """Centre de l'anneau le plus étendu de chaque entité — pour poser une étiquette.

    C'est le centre de l'emprise, pas le centre de masse : sur une entité
    allongée, il tombe plus près du milieu visuel.
    """
    sortie = {}
    for nom, _clef, anneaux in charger(niveau):
        principal = max(anneaux, key=len)
        xs = [p[0] for p in principal]
        ys = [p[1] for p in principal]
        sortie[nom] = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    return sortie


def emprise(niveau: str = "regions") -> tuple[float, float, float, float]:
    """Rectangle englobant du pays : `(lon_min, lon_max, lat_min, lat_max)`."""
    xs, ys = [], []
    for _nom, _clef, anneaux in charger(niveau):
        for anneau in anneaux:
            xs.extend(p[0] for p in anneau)
            ys.extend(p[1] for p in anneau)
    if not xs:
        return (-0.15, 1.85, 6.10, 11.15)
    return (min(xs), max(xs), min(ys), max(ys))


def emprise_entite(nom: str, niveau: str = "regions") -> tuple[float, float, float, float]:
    """Rectangle englobant d'une seule entité, pour cadrer la carte dessus.

    Le nom est comparé sur sa forme normalisée : le fichier des sites écrit
    « Kara » là où le fond de carte écrit « Kara Region ».
    """
    recherche = _clef(nom)
    xs, ys = [], []
    for _nom, clef, anneaux in charger(niveau):
        if clef != recherche:
            continue
        for anneau in anneaux:
            xs.extend(p[0] for p in anneau)
            ys.extend(p[1] for p in anneau)
    if not xs:
        return emprise(niveau)
    return (min(xs), max(xs), min(ys), max(ys))


def contient(lon: float, lat: float, niveau: str = "regions") -> str | None:
    """Entité qui contient le point, ou `None` s'il tombe hors du pays.

    Sert à vérifier que les sites protégés se placent bien dans les limites
    officielles — un site dehors signalerait un problème de projection, pas une
    curiosité géographique.
    """
    for nom, _clef, anneaux in charger(niveau):
        for anneau in anneaux:
            dedans, n = False, len(anneau)
            j = n - 1
            for i in range(n):
                xi, yi = anneau[i]
                xj, yj = anneau[j]
                if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                    dedans = not dedans
                j = i
            if dedans:
                return nom
    return None

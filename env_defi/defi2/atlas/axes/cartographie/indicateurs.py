"""Axe 05 — Cartographie & action · **1/2 · Indicateurs**

Lecture des 53 forêts classées et zones protégées, et calcul de tout ce que la
source ne fournit pas.

Le fichier `01_zones_protegees_forets_classees.csv` donne un `MULTIPOLYGON` en
WGS84 par site — et **rien d'autre de quantitatif** : ni superficie, ni
centroïde, ni statut normalisé. Trois calculs les produisent :

* **superficie** — formule de Gauss (« lacet ») sur les sommets, après passage
  des degrés en kilomètres avec la correction `cos(latitude)`. Aux latitudes du
  Togo (6°–11°) cette approximation plane coûte moins de 1 % sur des sites de
  quelques kilomètres ;
* **centroïde** — moyenne des sommets, c'est le point porté sur la carte ;
* **statut** — `etab_creation_date` mélange des années (`1954`), des mentions
  vides et des marqueurs d'ignorance (`Nsp`, `Nps`, `Jadis`). Tout ce qui n'est
  pas une année est compté comme non documenté.

Deux réserves à porter avec les résultats :

1. la région **Maritime** aligne dix sites pour moins d'un kilomètre carré au
   total — ce sont des contours dégénérés dans la source, pas des forêts
   inexistantes ;
2. le **score de priorité** est une mécanique de démonstration. Aucune donnée
   d'électrification infranationale n'existe dans les six jeux : l'éloignement
   de Lomé y remplace provisoirement le taux d'accès par préfecture.

Le chargement WDI et l'amorçage de l'environnement sont mutualisés avec
l'axe 01 (`../electricite/donnees.py`).
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

# le socle de données est un module frère dans ce paquet

from .. import socle as dn  # amorce l'environnement avant pandas

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


# =============================================================================
# 1. Fichiers, constantes et paramètres
# =============================================================================
ZONES_FILE = dn.DATA_DIR / "01_zones_protegees_forets_classees.csv"
TEMPS_FILE = dn.DATA_DIR / "04_temperatures_togo.csv"

#: Un degré de latitude, en kilomètres. Constante à l'échelle du pays.
KM_PAR_DEGRE_LAT = 110.57
#: Un degré de longitude à l'équateur ; il faut le multiplier par cos(latitude).
KM_PAR_DEGRE_LON = 111.32

#: Superficie du territoire national, pour rapporter la surface protégée.
SUPERFICIE_TOGO_KM2 = 56_785

#: Repère de l'éloignement : la capitale, où se concentrent réseau et contrôle.
LOME = (1.2228, 6.1319)

#: Valeurs de `etab_creation_date` qui signifient « on ne sait pas ».
NON_DOCUMENTE = re.compile(r"^(nsp|nps|jadis|)$", re.IGNORECASE)

#: Pondérations de l'indice de priorité. Elles somment à 100 et sont écrites ici
#: pour que la note affichée soit un calcul lisible, pas une boîte noire.
#:
#: Le choix 70 / 30 est arbitraire — comme toute pondération. Il est testé avec
#: `sensibilite_poids()` : entre 60/40 et 80/20, neuf des dix premiers restent
#: les mêmes, mais leur ordre change, y compris la tête (Assoukoko à 60/40 et
#: 70/30, Galaganshi à 80/20). L'indice désigne un groupe, pas un ordre exact.
POIDS_ENJEU = 70
POIDS_FRAGILITE = 30

#: Amplitude du multiplicateur de stress thermique : le site le plus frais est
#: pondéré 0,75, le plus chaud 1,25.
#:
#: Pourquoi borner. Le rapport brut entre la station la plus chaude (35,5 °C) et
#: la plus fraîche (29,1 °C) ne vaut que 1,22 — et 1,06 en logarithme. Multiplier
#: par la température telle quelle, ou par son log, ne déplacerait presque rien :
#: la variable serait décorative. Normalisée sur l'étendue observée, elle pèse
#: pour de bon, sans jamais annuler un site : une forêt fraîche reste une forêt.
STRESS_PLANCHER = 0.75
STRESS_ETENDUE = 0.50

#: Sous ce nombre de sommets, un contour ne décrit plus une forme : c'est un
#: quadrilatère de saisie, souvent dégénéré. Le seuil sépare les tracés
#: exploitables des marqueurs de position déguisés en polygones.
SOMMETS_MINIMUM = 10
#: Et sous cette surface, le périmètre n'est pas localisable sur le terrain.
SURFACE_DEGENEREE_KM2 = 0.05

#: Classes de taille. Elles séparent le bosquet péri-urbain du massif.
CLASSES_TAILLE = [
    ("moins de 1", 0.0, 1.0),
    ("1 à 10", 1.0, 10.0),
    ("10 à 50", 10.0, 50.0),
    ("50 et plus", 50.0, math.inf),
]

#: Surface minimale pour entrer au classement : sous le kilomètre carré, le
#: contour de la source n'est plus fiable et le site n'est pas actionnable.
SEUIL_CLASSEMENT_KM2 = 1.0

#: Position des dix stations météo. Le fichier de températures ne donne que des
#: noms de villes ; ces coordonnées viennent du répertoire officiel des
#: localités. Deux se recoupent avec les polygones fournis — la forêt classée de
#: Sotouboua tombe à 6 km de la station de Sotouboua, Missahohe à côté de
#: Kouma Konda — ce qui valide le jeu.
STATIONS = {
    "Lomé": (1.2228, 6.1319),
    "Tabligbo": (1.5000, 6.5833),
    "Atakpamé": (1.1333, 7.5333),
    "Kouma konda": (0.5833, 6.9500),
    "Sotouboua": (0.9850, 8.5633),
    "Sokodé": (1.1333, 8.9833),
    "Kara": (1.1861, 9.5511),
    "Niamtougou": (1.1039, 9.7681),
    "Mango": (0.4708, 10.3592),
    "Dapaong": (0.2075, 10.8625),
}


# =============================================================================
# 2. Géométrie
# =============================================================================
_COORD = re.compile(r"(-?\d+\.?\d*)\s+(-?\d+\.?\d*)")


def anneaux(geometrie: str) -> list[list[tuple[float, float]]]:
    """Découpe un `MULTIPOLYGON` WGS84 en anneaux, extérieurs et intérieurs.

    Les parenthèses sont comptées au lieu d'être découpées sur un séparateur
    fixe : le fichier écrit « ), ( » avec une espace, et un découpage littéral
    laissait passer l'unique anneau intérieur du jeu (Asrama).
    """
    liste, profondeur, debut = [], 0, None
    for i, c in enumerate(geometrie):
        if c == "(":
            profondeur += 1
            if profondeur == 3:
                debut = i + 1
        elif c == ")":
            if profondeur == 3:
                liste.append([(float(x), float(y))
                              for x, y in _COORD.findall(geometrie[debut:i])])
            profondeur -= 1
    return liste or [[(float(x), float(y)) for x, y in _COORD.findall(geometrie)]]


def sommets(geometrie: str) -> list[tuple[float, float]]:
    """Le contour extérieur : ce qu'on dessine et ce qui porte le centroïde.

    Un anneau intérieur délimite un trou ; l'agréger au tracé fabriquerait un
    contour qui se replie sur lui-même. `aire_km2_nette` le retranche.
    """
    return anneaux(geometrie)[0]


def aire_km2_nette(geometrie: str) -> float:
    """Aire du contour extérieur, moins celle des trous qu'il enferme."""
    parties = anneaux(geometrie)
    return aire_km2(parties[0]) - sum(aire_km2(t) for t in parties[1:])


def contours(brut: pd.DataFrame | None = None) -> dict[str, list[tuple[float, float]]]:
    """Le tracé réel de chaque site, nom → liste de sommets.

    C'est la donnée la plus riche du fichier et la seule vraiment géographique.
    La carte s'en sert pour dessiner les périmètres tels qu'ils sont délimités,
    au lieu de les résumer à un rond posé sur leur centre.
    """
    brut = charger_zones() if brut is None else brut
    return {ligne["etab_nom"]: sommets(ligne["geometry"])
            for _, ligne in brut.iterrows()}


def auditer_geometries(brut: pd.DataFrame) -> pd.DataFrame:
    """Compte parties et anneaux intérieurs, site par site.

    Si une seule ligne affichait plus d'une partie ou un anneau intérieur, la
    formule de Gauss appliquée à plat surestimerait sa surface : la surface des
    trous serait comptée comme pleine.
    """
    lignes = []
    for _, ligne in brut.iterrows():
        g = ligne["geometry"]
        tous = anneaux(g)
        # une partie nouvelle s'ouvre sur « )), (( » — espaces tolérées
        parties = len(re.findall(r"\)\s*\)\s*,\s*\(\s*\(", g)) + 1
        lignes.append({
            "site": ligne["etab_nom"],
            "parties": parties,
            "anneaux_interieurs": len(tous) - parties,
            "sommets": len(tous[0]),
        })
    return pd.DataFrame(lignes)


def aire_km2(points: list[tuple[float, float]]) -> float:
    """Aire d'un contour fermé, par la formule de Gauss, en kilomètres carrés.

    Les degrés sont convertis en kilomètres autour de la latitude moyenne du
    contour : à l'échelle d'un site, l'erreur de cette projection locale reste
    sous le pour-cent.
    """
    if len(points) < 3:
        return 0.0
    lat_moyenne = sum(p[1] for p in points) / len(points)
    kx = KM_PAR_DEGRE_LON * math.cos(math.radians(lat_moyenne))
    somme = 0.0
    for i, (x1, y1) in enumerate(points):
        x2, y2 = points[(i + 1) % len(points)]
        somme += (x1 * kx) * (y2 * KM_PAR_DEGRE_LAT) - (x2 * kx) * (y1 * KM_PAR_DEGRE_LAT)
    return abs(somme) / 2


def centroide(points: list[tuple[float, float]]) -> tuple[float, float]:
    """Moyenne des sommets — le point posé sur la carte."""
    return (sum(p[0] for p in points) / len(points),
            sum(p[1] for p in points) / len(points))


def distance_km(lon_a: float, lat_a: float, lon_b: float, lat_b: float) -> float:
    """Distance à vol d'oiseau, projection plane locale."""
    dx = (lon_b - lon_a) * KM_PAR_DEGRE_LON * math.cos(math.radians((lat_a + lat_b) / 2))
    dy = (lat_b - lat_a) * KM_PAR_DEGRE_LAT
    return math.hypot(dx, dy)


# =============================================================================
# 3. Chargement et table de travail
# =============================================================================
def charger_zones() -> pd.DataFrame:
    """Lit le fichier brut, sans transformation."""
    return pd.read_csv(ZONES_FILE)


def table_sites(brut: pd.DataFrame | None = None) -> pd.DataFrame:
    """Table de travail de l'axe : un site par ligne, tout est calculé.

    Colonnes produites : `site`, `region`, `prefecture`, `localite`, `date`,
    `documente`, `superficie_km2`, `lon`, `lat`, `eloignement_km`.
    """
    brut = charger_zones() if brut is None else brut
    lignes = []
    for _, ligne in brut.iterrows():
        pts = sommets(ligne["geometry"])
        lon, lat = centroide(pts)
        date = str(ligne["etab_creation_date"]).strip()
        lignes.append({
            "site": ligne["etab_nom"],
            "region": ligne["region_nom_bdd"],
            "prefecture": ligne["prefecture_nom_bdd"],
            "localite": ligne["nom_localite"],
            "date": date,
            "documente": not bool(NON_DOCUMENTE.match(date)),
            "superficie_km2": round(aire_km2_nette(ligne["geometry"]), 2),
            "lon": round(lon, 4),
            "lat": round(lat, 4),
            "eloignement_km": round(distance_km(*LOME, lon, lat), 1),
        })
    return pd.DataFrame(lignes).sort_values("superficie_km2", ascending=False,
                                            ignore_index=True)


# =============================================================================
# 4. Indicateurs-clés
# =============================================================================
def kpi(sites: pd.DataFrame) -> pd.DataFrame:
    """Les quatre chiffres d'en-tête de l'onglet."""
    surface = sites["superficie_km2"].sum()
    non_dates = int((~sites["documente"]).sum())
    plus_grand = sites.iloc[0]
    return pd.DataFrame([
        {"cle": "sites", "libelle": "Forêts classées et zones protégées",
         "valeur": len(sites), "unite": "sites",
         "mention": f"{sites['region'].nunique()} régions · "
                    f"{sites['prefecture'].nunique()} préfectures"},
        {"cle": "surface", "libelle": "Superficie cartographiée",
         "valeur": round(surface, 1), "unite": "km²",
         "mention": f"{surface / SUPERFICIE_TOGO_KM2 * 100:.1f} % du territoire"},
        {"cle": "plus_grand", "libelle": "Site le plus étendu",
         "valeur": plus_grand["site"], "unite": "",
         "mention": f"{plus_grand['superficie_km2']:.1f} km² · "
                    f"{plus_grand['region']} / {plus_grand['prefecture']}"},
        {"cle": "non_dates", "libelle": "Sites sans date de classement",
         "valeur": non_dates, "unite": f"/ {len(sites)}",
         "mention": f"{non_dates / len(sites) * 100:.0f} % du patrimoine non documenté"},
    ])


# =============================================================================
# 5. Score de priorité
# =============================================================================
def stress_thermique(sites: pd.DataFrame, mesure: str = "max") -> pd.Series:
    """Multiplicateur de chaleur, entre 0,75 et 1,25, par site.

    La température vient de la station la plus proche — c'est une valeur de
    voisinage, jamais un relevé pris dans la forêt.

    **Ce n'est pas la latitude déguisée**, et c'est ce qui la rend admissible là
    où l'éloignement de Lomé ne l'était pas : la corrélation entre température et
    latitude ne vaut que **r = 0,31**. L'altitude casse le gradient nord-sud —
    Kouma Konda plafonne à 29,1 °C alors qu'elle est au sud, sur les hauteurs des
    Plateaux, quand Tabligbo atteint 33,9 °C plus bas encore. La variable apporte
    donc une information que la géographie ne donne pas.

    **Ce qu'elle vaut malgré tout.** Dix stations pour cinquante-trois sites : la
    médiane des sites est à 29 km de sa station, quatorze sont à plus de 40 km.
    C'est un gradient régional de chaleur, pas une mesure locale.
    """
    colonne = f"temperature_{mesure}_c"
    if colonne not in sites.columns:
        sites = rattacher_stations(sites, mesure)
    temperatures = sites[colonne]
    etendue = temperatures.max() - temperatures.min()
    if not etendue:
        return pd.Series(1.0, index=sites.index)
    part = (temperatures - temperatures.min()) / etendue
    return STRESS_PLANCHER + STRESS_ETENDUE * part


def scorer(sites: pd.DataFrame, poids_enjeu: float = POIDS_ENJEU,
           poids_fragilite: float = POIDS_FRAGILITE,
           thermique: bool = True, mesure: str = "max") -> pd.DataFrame:
    """Indice de priorité sur 100, en deux composantes explicites.

    **Enjeu** — la surface, en échelle logarithmique, normalisée sur l'étendue
    observée. C'est ce qui est en jeu : un grand massif perdu ne se remplace
    pas. Le logarithme n'est pas un ornement : les superficies s'étalent de
    0,00 à 182,9 km², la médiane ne vaut que 2,1 % du maximum. En échelle
    linéaire, l'indice répondait surtout à la question « est-ce Sadjibou ? » et
    plaçait cinquante-deux sites au ras du sol.

    **Fragilité de statut** — moitié pour l'absence de date de classement,
    moitié pour un contour inexploitable. Un périmètre sans statut daté ne se
    défend pas administrativement ; un périmètre sans tracé fiable ne se
    localise pas sur le terrain. Les deux faiblesses sont mesurables dans la
    source, et toutes deux se corrigent à faible coût — contrairement à la
    superficie, qui est un état de fait.

    **Ce que l'indice ne contient pas, et pourquoi.** Aucune mesure de pression
    n'y figure : ni population riveraine, ni rythme de déboisement local, ni
    demande en bois de feu. Aucune de ces séries n'existe sous le niveau
    national dans les six jeux fournis. La version précédente y suppléait par
    l'éloignement de Lomé ; le diagnostic a montré que cette composante, la
    seule sans justification, était devenue le premier moteur du classement
    (corrélation 0,70 avec la note finale) et hissait un site de 0,00 km² au
    niveau d'un massif de 92 km². Mieux vaut un indice qui dit ce qu'il mesure
    qu'un indice complet en apparence.

    **Stress thermique** — la note est ensuite *multipliée* par la chaleur de la
    station la plus proche, ramenée entre 0,75 et 1,25. Un produit et non une
    troisième addition : une somme dirait « chaud **ou** grand », un produit dit
    « chaud **et** grand », ce qui est la définition d'une priorité — un enjeu
    soumis à une pression. Voir `stress_thermique()` pour ce que cette variable
    vaut, et ce qu'elle ne vaut pas.

    `eloignement_km` reste dans la table, comme donnée descriptive : il informe
    sur le coût d'accès d'une équipe, il ne classe plus rien.
    """
    out = sites.copy()

    # --- enjeu : surface, en log
    surfaces = np.log1p(out["superficie_km2"])
    etendue = surfaces.max() - surfaces.min()
    out["enjeu"] = (100 * (surfaces - surfaces.min()) / etendue if etendue else 0.0)

    # --- fragilité : statut non daté, contour inexploitable
    out["contour_faible"] = contours_faibles(out)
    out["fragilite"] = 100 * (((~out["documente"]).astype(int)
                               + out["contour_faible"].astype(int)) / 2)

    total = poids_enjeu + poids_fragilite
    base = (poids_enjeu * out["enjeu"] + poids_fragilite * out["fragilite"]) / total

    # --- stress thermique, en multiplicateur et non en troisième addition
    #     Une somme dirait « chaud OU grand » ; un produit dit « chaud ET grand »,
    #     ce qui est la définition d'une priorité : un enjeu soumis à une
    #     pression. Le score reste borné à 100 par renormalisation.
    if thermique:
        # le rattachement est fait ici plutôt que dans `stress_thermique`, qui
        # travaillait sur une copie : la station et sa température doivent
        # rester dans la table, sinon la note n'est plus vérifiable
        if f"temperature_{mesure}_c" not in out.columns:
            out = rattacher_stations(out, mesure)
        out["stress"] = stress_thermique(out, mesure).round(3)
        brut = base * out["stress"]
        maximum = brut.max() or 1.0
        out["score"] = (100 * brut / maximum).round(1)
    else:
        out["stress"] = 1.0
        out["score"] = base.round(1)
    return out


def contours_faibles(sites: pd.DataFrame, brut: pd.DataFrame | None = None) -> pd.Series:
    """Périmètres dont le tracé ne décrit pas une forme exploitable.

    Deux signes, l'un ou l'autre suffit : trop peu de sommets pour dessiner un
    contour, ou une surface si petite que le périmètre n'est pas localisable.
    C'est le cas des dix sites du Maritime, qui totalisent moins d'un kilomètre
    carré à eux tous.
    """
    brut = charger_zones() if brut is None else brut
    nb_sommets = {ligne["etab_nom"]: len(sommets(ligne["geometry"]))
                  for _, ligne in brut.iterrows()}
    return pd.Series(
        [(nb_sommets.get(nom, 0) < SOMMETS_MINIMUM)
         or (surface < SURFACE_DEGENEREE_KM2)
         for nom, surface in zip(sites["site"], sites["superficie_km2"])],
        index=sites.index)


def sensibilite_poids(sites: pd.DataFrame, limite: int = 10) -> pd.DataFrame:
    """Le classement tient-il si l'on change la pondération ?

    C'est la seule validation possible d'un poids arbitraire : montrer que le
    résultat n'en dépend pas. On compare les `limite` premiers pour plusieurs
    répartitions enjeu / fragilité.
    """
    reference = None
    lignes = []
    for enjeu in (50, 60, 70, 80, 90):
        classement = (scorer(sites, enjeu, 100 - enjeu)
                      .query("superficie_km2 >= @SEUIL_CLASSEMENT_KM2")
                      .nlargest(limite, "score")["site"].tolist())
        if reference is None:
            reference = classement
        lignes.append({
            "poids_enjeu": enjeu,
            "poids_fragilite": 100 - enjeu,
            "sites_communs": len(set(classement) & set(reference)),
            "tete_de_classement": classement[0],
        })
    return pd.DataFrame(lignes)


def comparer_a_ancien(sites: pd.DataFrame, limite: int = 10) -> pd.DataFrame:
    """Ce que change le nouvel indice, site par site.

    Sert à documenter la décision : sans cette table, remplacer un score revient
    à demander qu'on croie sur parole que le nouveau est meilleur.
    """
    ancien = sites.copy()
    surface_max = ancien["superficie_km2"].max()
    eloignement_max = ancien["eloignement_km"].max()
    ancien["ancien_score"] = (
        45 * ancien["superficie_km2"] / surface_max
        + 35 * ancien["eloignement_km"] / eloignement_max
        + 20 * (~ancien["documente"]).astype(int)
    ).round(1)
    nouveau = scorer(sites)
    fusion = nouveau[["site", "region", "superficie_km2", "score"]].merge(
        ancien[["site", "ancien_score"]], on="site")
    fusion["rang_nouveau"] = fusion["score"].rank(ascending=False, method="min").astype(int)
    fusion["rang_ancien"] = fusion["ancien_score"].rank(ascending=False, method="min").astype(int)
    fusion["deplacement"] = fusion["rang_ancien"] - fusion["rang_nouveau"]
    return fusion.nsmallest(limite, "rang_nouveau").reset_index(drop=True)


def classement(sites: pd.DataFrame, seuil_km2: float = SEUIL_CLASSEMENT_KM2,
               limite: int | None = None) -> pd.DataFrame:
    """Sites actionnables, du plus urgent au moins urgent.

    Sous `seuil_km2`, le contour de la source n'est plus exploitable : ces
    sites sortent du classement plutôt que de le polluer.
    """
    out = (scorer(sites)
           .query("superficie_km2 >= @seuil_km2")
           .sort_values("score", ascending=False, ignore_index=True))
    return out if limite is None else out.head(limite)


def cibles_prefectures(rang: pd.DataFrame, combien: int = 3) -> pd.DataFrame:
    """Préfectures qui concentrent le classement — la cible géographique.

    C'est le résultat le plus actionnable de l'axe : il désigne où poster les
    équipes, pas seulement quels sites surveiller.
    """
    groupe = (rang.groupby("prefecture")
              .agg(sites=("site", "count"),
                   superficie_km2=("superficie_km2", "sum"),
                   region=("region", "first"))
              .sort_values("superficie_km2", ascending=False)
              .head(combien)
              .reset_index())
    groupe["superficie_km2"] = groupe["superficie_km2"].round(1)
    return groupe


# =============================================================================
# 6. Répartitions
# =============================================================================
def par_region(sites: pd.DataFrame) -> pd.DataFrame:
    """Surface protégée et nombre de sites, région par région."""
    out = (sites.groupby("region")
           .agg(sites=("site", "count"), superficie_km2=("superficie_km2", "sum"))
           .sort_values("superficie_km2", ascending=False)
           .reset_index())
    out["superficie_km2"] = out["superficie_km2"].round(1)
    out["part_pct"] = (out["superficie_km2"] / out["superficie_km2"].sum() * 100).round(1)
    return out


def par_taille(sites: pd.DataFrame) -> pd.DataFrame:
    """Nombre de sites par classe de superficie.

    C'est la figure qui contredit l'intuition : le patrimoine protégé n'est pas
    fait de grands massifs mais d'une majorité de petits sites, deux réalités
    qui n'appellent pas les mêmes moyens.
    """
    lignes = []
    for libelle, bas, haut in CLASSES_TAILLE:
        tranche = sites[(sites["superficie_km2"] >= bas) & (sites["superficie_km2"] < haut)]
        lignes.append({
            "classe": libelle,
            "sites": len(tranche),
            "superficie_km2": round(tranche["superficie_km2"].sum(), 1),
        })
    total = sum(l["superficie_km2"] for l in lignes)
    for l in lignes:
        l["part_surface_pct"] = round(l["superficie_km2"] / total * 100, 1) if total else 0.0
    return pd.DataFrame(lignes)


def par_periode(sites: pd.DataFrame) -> dict[str, int]:
    """Nombre de sites par période de classement."""
    annees = sites.loc[sites["documente"], "date"].astype(int)
    return {"avant 1960": int((annees < 1960).sum()),
            "1960-1989": int(annees.between(1960, 1989).sum()),
            "depuis 1990": int((annees >= 1990).sum()),
            "inconnue": int((~sites["documente"]).sum())}


# =============================================================================
# 7. Rattachement climatique
# =============================================================================
def moyennes_stations(mesure: str = "max") -> pd.Series:
    """Température moyenne de chaque station sur la période des relevés.

    `mesure` vaut `"max"` (maximales) ou `"min"` (minimales).
    """
    brut = pd.read_csv(TEMPS_FILE)
    motif = "maximales" if mesure == "max" else "minimales"
    serie = brut[brut["libellés"].str.contains(motif, case=False, na=False)]
    return serie.groupby("villes")["Value"].mean().round(2)


def rattacher_stations(sites: pd.DataFrame, mesure: str = "max") -> pd.DataFrame:
    """Associe à chaque site la station la plus proche et sa température moyenne.

    C'est une valeur de **voisinage**, pas une mesure prise dans la forêt :
    aucun relevé n'existe sur les sites eux-mêmes. Le nom de la station est
    conservé pour que le lecteur puisse juger de la pertinence du rattachement.
    """
    moyennes = moyennes_stations(mesure)
    stations, distances, temperatures = [], [], []
    for _, ligne in sites.iterrows():
        proche, meilleure = None, math.inf
        for nom, (lon, lat) in STATIONS.items():
            d = distance_km(ligne["lon"], ligne["lat"], lon, lat)
            if d < meilleure:
                proche, meilleure = nom, d
        stations.append(proche)
        distances.append(round(meilleure, 1))
        temperatures.append(moyennes.get(proche, float("nan")))
    out = sites.copy()
    out["station"] = stations
    out["station_distance_km"] = distances
    out[f"temperature_{mesure}_c"] = temperatures
    return out

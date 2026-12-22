"""Registre des figures Plotly du tableau de bord.

Une entrée par conteneur de la page. Chaque entrée est une fonction qui reçoit
l'état des filtres et renvoie une figure Plotly, construite par les modules
d'axe de `axes/` — les mêmes que ceux des notebooks, pas une seconde
implémentation.

Le client demande une figure par son identifiant de conteneur :

    GET /api/figure/ch-elec?annee=2022

Les tables de travail de chaque axe sont chargées une fois et gardées en
mémoire : elles ne dépendent d'aucun filtre, seules les figures en dépendent.
"""

from __future__ import annotations

import math

import plotly.graph_objects as go

from axes import socle as dn
from axes.biomasse import visuels as bio_vis
from axes.carbone import indicateurs as car_ind, visuels as car_vis
from axes.cartographie import indicateurs as geo_ind, visuels as geo_vis
from axes.climat import indicateurs as cli_ind, visuels as cli_vis
from axes.electricite import indicateurs as ele_ind, visuels as ele_vis
import kpi
from kpi import climat as kpi_climat

from .finitions import depouiller, en_sombre
from .graphiques import (_fig_vide, fig_biomasse_mini, fig_evolution_mensuelle,
                         fig_foret_mini, fig_non_electrifies, fig_trajectoire, marquer_annee,
                         surligner_barre)
from .tables import (_biomasse, _carbone, _contours, _electricite, _sites, _temperatures,
                     design, sites_filtres)


#: La page nomme les indicateurs de biomasse par leur clé de filtre, le module
#: d'axe par leur nom complet. La correspondance vit ici, à la frontière.
BIO_API = {"biomass": "biomasse", "cook": "cuisson_propre", "renew": "renouvelables",
           "biomasse": "biomasse", "cuisson_propre": "cuisson_propre",
           "renouvelables": "renouvelables"}


def _elec_fracture(p):
    annee = p.get_int("annee", dn.ANNEE_REFERENCE)
    figure = ele_vis.fig_fracture(_electricite(), cible=False, annee_reference=annee,
                                  hauteur=p.get_int("h", 340))
    return marquer_annee(figure, annee)


def _elec_ecart(p):
    # vingt-cinq barres : sous 240 px, les graduations se chevauchent et les
    # barres deviennent un trait
    figure = ele_vis.fig_ecart(ele_ind.gap_series(_electricite()),
                               hauteur=max(240, p.get_int("h", 300)))
    return surligner_barre(figure, p.get_int("annee", dn.ANNEE_REFERENCE))


def _remontee(figure, etiquette=True):
    """Ajoute en pointillés la source plus récente, depuis son point le plus bas."""
    serie = kpi.construire()["F1"]["mise_a_jour"]["serie"]
    valeurs = dict(zip(serie["y"], serie["v"]))
    annees = [a for a in serie["y"] if a >= min(valeurs, key=valeurs.get)]
    fin = annees[-1]
    figure.add_scatter(
        x=annees, y=[valeurs[a] for a in annees], mode="lines", showlegend=False,
        name="Source plus récente",
        line=dict(color=bio_vis.COULEUR_FORET, width=2, dash="3px,3px"),
        hovertemplate="%{x}<br>%{y:,.0f} km²<extra>Source plus récente</extra>")
    figure.update_xaxes(range=[figure.layout.xaxis.range[0], fin + 0.5])
    if etiquette:
        figure.add_annotation(x=fin, y=valeurs[fin], yshift=30, xanchor="right", showarrow=False,
                              text=f"{design.fr(valeurs[fin], 0)} km² en {fin}",
                              font=dict(size=11, color=design.INK_2))
    return figure


def _carbone_secteurs(p):
    inv, _co2, pop = _carbone()
    secteurs = car_ind.emissions_par_secteur(inv, gaz=p.get("gaz", "total"),
                                             unite=p.get("unite", "Gg"), pop=pop)
    return car_vis.fig_secteurs(secteurs, gaz=p.get("gaz", "total"),
                                unite=p.get("unite", "Gg"), hauteur=p.get_int("h", 300))


def _carte(p):
    vue = sites_filtres(p.get("region", "Toutes"), p.get_float("min", 0.0),
                        p.get_bool("undoc"))
    if vue.empty:
        return _fig_vide("Aucun site ne répond à ce filtre.", p.get_int("h", 470))
    hauteur = p.get_int("h", 760)
    # sous 520 px, la carte fait moins de 200 px de large : les 37 préfectures
    # s'y empilent en un moiré illisible. Seules les régions restent.
    # le découpage en préfectures saute sur la version compacte, où 37 contours
    # formeraient un moiré. Les stations, elles, suivent la bascule du lecteur.
    detaillee = hauteur >= 520
    return geo_vis.fig_carte(vue, hauteur=hauteur, perimetres=_contours(),
                             prefectures=detaillee,
                             stations=p.get_bool("stations", True),
                             mesure=p.get("mesure", "max"))


def _regions(p):
    vue = sites_filtres(p.get("region", "Toutes"), p.get_float("min", 0.0),
                        p.get_bool("undoc"))
    if vue.empty:
        return _fig_vide("Aucune surface à répartir.", p.get_int("h", 300))
    return geo_vis.fig_regions(geo_ind.par_region(vue), hauteur=p.get_int("h", 300))


def _fraicheur(p):
    base = p.get_float("base", 24)
    return cli_vis.fig_besoin_fraicheur(
        kpi_climat.besoin_fraicheur(p.get_float("seuil", 35), base), base,
        hauteur=p.get_int("h", 340))


def _detail(cle):
    return kpi.construire()[cle]["detail"]


def _tailles(p):
    vue = sites_filtres(p.get("region", "Toutes"), p.get_float("min", 0.0),
                        p.get_bool("undoc"))
    if vue.empty:
        return _fig_vide("Aucun site ne répond à ce filtre.", p.get_int("h", 250))
    return geo_vis.fig_tailles(geo_ind.par_taille(vue), hauteur=p.get_int("h", 250))


REGISTRE = {
    # --- vue d'ensemble
    "ch-hero": lambda p: fig_non_electrifies(p.get_int("h", 150)),
    # cadrage resserré : quatre graduations à deux chiffres n'ont pas besoin
    # de 56 px, et la légende occupe déjà le haut du cadre
    "ch-traj": lambda p: ele_vis.fig_fracture(
        _electricite(), cible=False, hauteur=p.get_int("h", 240)
    ).update_layout(margin=dict(l=34, r=24, t=4, b=30)),
    "ch-forest-mini": lambda p: _remontee(fig_foret_mini(p.get_int("h", 235)), etiquette=False),
    "ch-bio-mini": lambda p: fig_biomasse_mini(p.get_int("h", 235)),
    "ch-map-ov": lambda p: _carte(p),
    "ch-gradient-ov": lambda p: cli_vis.fig_gradient(_detail("T2"), hauteur=p.get_int("h", 250)),
    "ch-gaz-ov": lambda p: car_vis.fig_composition(
        car_ind.composition_par_gaz(_carbone()[0]), hauteur=p.get_int("h", 250)),

    # --- 01 électrification
    "ch-elec": _elec_fracture,
    "ch-gap": _elec_ecart,

    # --- 02 biomasse & forêts
    "ch-bio": lambda p: bio_vis.fig_indicateur(
        _biomasse(), BIO_API.get(p.get("ind", "biomasse"), "biomasse"),
        hauteur=p.get_int("h", 300)),
    "ch-forest": lambda p: _remontee(marquer_annee(
        bio_vis.fig_foret(_biomasse(), hauteur=p.get_int("h", 300)),
        p.get_int("annee", 0) or None, lambda v: design.fr(v, 0) + " km²")),

    # --- 03 bilan carbone
    "ch-gaz": lambda p: car_vis.fig_composition(
        car_ind.composition_par_gaz(_carbone()[0]), hauteur=p.get_int("h", 300)),
    "ch-sect": _carbone_secteurs,
    "ch-co2": lambda p: car_vis.fig_co2_electricite(_carbone()[1],
                                                    hauteur=p.get_int("h", 260)),

    # --- 04 climatologie
    "ch-month": lambda p: cli_vis.fig_profil_mensuel(
        cli_ind.profil_mensuel(_temperatures(), p.get("station", "Lomé")),
        p.get("station", "Lomé"), hauteur=p.get_int("h", 200)),
    "ch-delta": lambda p: fig_evolution_mensuelle(p.get("station", "Lomé"),
                                                  p.get("mesure", "max"),
                                                  p.get_int("h", 170)),
    # --- 05 cartographie
    "ch-map": _carte,
    "ch-region": _regions,
    "ch-taille": _tailles,

    # --- KPI de la fusion : les données viennent de `kpi/`
    "ch-coupures": lambda p: ele_vis.fig_coupures(_detail("E8"), hauteur=p.get_int("h", 300)),
    "ch-voisins": lambda p: ele_vis.fig_voisins(_detail("E9"), hauteur=p.get_int("h", 300)),
    "ch-combustibles": lambda p: bio_vis.fig_combustibles(_detail("C3"), hauteur=p.get_int("h", 300)),
    "ch-cuisson-milieu": lambda p: bio_vis.fig_cuisson_milieu(_detail("C2"), hauteur=p.get_int("h", 300)),
    "ch-voisins-co2": lambda p: car_vis.fig_voisins_co2(
        _detail("G5")["pays"], kpi.construire()["G5"]["annee"], hauteur=p.get_int("h", 300)),
    "ch-gradient": lambda p: cli_vis.fig_gradient(_detail("T2"), hauteur=p.get_int("h", 340)),
    "ch-fraicheur": _fraicheur,
    "ch-solaire": lambda p: cli_vis.fig_solaire(_detail("T6")["stations"], hauteur=p.get_int("h", 340)),

    # --- décision
    "ch-reco": lambda p: fig_trajectoire(p.get_int("horizon", 2030), p.get_int("h", 268)),
}


#: un horizon ou une hauteur démesurés bloqueraient le serveur
BORNES = {"horizon": (2025, 2050), "h": (60, 1200), "annee": (0, 2100),
          "seuil": kpi_climat.BORNES_SEUILS, "base": kpi_climat.BORNES_SEUILS}
#: filtres à choix fermé : toute autre valeur est ignorée, le défaut s'applique
CHOIX = {"mesure": ("max", "min"), "gaz": car_ind.GAZ, "unite": car_ind.UNITES}


class Params(dict):
    """Paramètres de requête, avec des lectures typées et tolérantes.

    Une valeur absente ou illisible retombe sur le défaut : une figure ne doit
    jamais échouer parce qu'un filtre est mal formé.
    """

    def get_int(self, cle: str, defaut: int) -> int:
        try:
            v = int(float(self.get(cle, defaut)))
            bas, haut = BORNES.get(cle, (v, v))
            return min(haut, max(bas, v))
        except (TypeError, ValueError, OverflowError):
            return defaut

    def get_float(self, cle: str, defaut: float) -> float:
        try:
            v = float(self.get(cle, defaut))
        except (TypeError, ValueError):
            return defaut
        bas, haut = BORNES.get(cle, (v, v))
        return min(haut, max(bas, v)) if math.isfinite(v) else defaut

    def get_bool(self, cle: str, defaut: bool = False) -> bool:
        valeur = self.get(cle)
        if valeur is None:
            return defaut
        return str(valeur).lower() in ("1", "true", "vrai", "oui", "on")


def construire(cle: str, params: dict | None = None) -> go.Figure:
    """La figure d'un conteneur, pour l'état de filtres donné."""
    if cle not in REGISTRE:
        raise KeyError(cle)
    valides = {k: v for k, v in (params or {}).items() if k not in CHOIX or v in CHOIX[k]}
    return depouiller(REGISTRE[cle](Params(valides)))


def cles() -> list[str]:
    return sorted(REGISTRE)

"""Axe 05 — Cartographie & action · **2/2 · Visuels**

Les trois figures et le tableau de l'onglet *Cartographie & action*.

Le système de design (jetons, gabarit Plotly, helpers de titre et de source) est
défini **une seule fois**, dans `../electricite/visuels.py`, et importé ici sous
le nom `design`.

Une note sur la carte : aucun des six jeux ne contient la frontière nationale.
Le contour tracé ici est **indicatif**, saisi à la main, et vérifié par
`verifier_contour()` — les 53 sites et les 10 stations tombent tous à
l'intérieur. Il sert de support de lecture, il ne vaut pas une couche
administrative.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

from . import frontieres, indicateurs as ind  # amorce l'environnement, avant pandas

import pandas as pd
import plotly.graph_objects as go


# =============================================================================
# 1. Système de design partagé
# =============================================================================
from ..electricite import visuels as design

apply_theme = design.apply_theme
fr = design.fr
titre = design.titre
source = design.source


# =============================================================================
# 2. Fond de carte administratif
# =============================================================================
def verifier_contour(sites: pd.DataFrame) -> pd.DataFrame:
    """Liste ce qui tombe hors des limites officielles — doit revenir vide.

    Un site placé hors du pays signalerait une erreur de projection ou de
    lecture de géométrie, pas une curiosité géographique. La vérification est
    faite dans le notebook avant de dessiner.
    """
    dehors = [
        {"objet": ligne["site"], "type": "site", "lon": ligne["lon"], "lat": ligne["lat"]}
        for _, ligne in sites.iterrows()
        if frontieres.contient(ligne["lon"], ligne["lat"]) is None
    ] + [
        {"objet": nom, "type": "station", "lon": lon, "lat": lat}
        for nom, (lon, lat) in ind.STATIONS.items()
        if frontieres.contient(lon, lat) is None
    ]
    return pd.DataFrame(dehors, columns=["objet", "type", "lon", "lat"])


#: Les limites administratives portaient les jetons de grille (#DFE6E1 et
#: #C6D0C9) : sur un fond déjà clair, le tracé se dissolvait. Elles ont leurs
#: propres teintes, assez soutenues pour se lire sans concurrencer les
#: périmètres protégés — le seul contenu de la carte.
TRAIT_PREFECTURE = "#A3B1A9"
TRAIT_REGION = "#59675F"


def _tracer_limites(fig: go.Figure, niveau: str, couleur: str, epaisseur: float,
                    remplissage: str | None = None) -> None:
    """Pose les contours d'un niveau administratif, une trace par entité.

    Une trace par entité et non une seule trace trouée : Plotly relierait sinon
    les polygones disjoints par un trait qui n'existe pas sur le terrain.
    """
    for nom, _clef, anneaux in frontieres.charger(niveau):
        for anneau in anneaux:
            fig.add_trace(go.Scatter(
                x=[p[0] for p in anneau], y=[p[1] for p in anneau],
                mode="lines", fill="toself" if remplissage else None,
                fillcolor=remplissage, line=dict(color=couleur, width=epaisseur),
                hoverinfo="skip", showlegend=False, name=nom,
            ))


# =============================================================================
# 3. Carte des périmètres protégés
# =============================================================================
#: Cinq classes de priorité, de la plus urgente à la moins urgente. Les bornes
#: sont des seuils fixes sur la note nationale (100 = premier site du pays) :
#: un site garde sa couleur quel que soit le filtre.
#:
#: La rampe va du rouge au vert. C'est une exception assumée à la règle qui
#: réserve les couleurs de statut : ici le classement **est** un statut — il dit
#: où intervenir en premier — et l'usage rouge/vert est celui que tout lecteur
#: de carte de priorité attend.
CLASSES_PRIORITE = [
    ("Très prioritaire", 0.80, "#d03b3b"),
    ("Prioritaire",      0.60, "#ec7a3a"),
    ("À surveiller",     0.40, "#f0b429"),
    ("Modéré",           0.20, "#7cb342"),
    ("Satisfaisant",     0.00, "#2f9e44"),
]


#: Rampe de température, du froid au chaud. C'est la convention que tout lecteur
#: attend d'une carte thermique, et elle prime ici sur le risque de confusion
#: avec le rouge des sites très prioritaires : les deux échelles portent des
#: formes différentes — losange pour une station, surface pour un périmètre —
#: et chacune a sa légende.
#: Cinq crans, sans palier proche du blanc : sur un fond de carte gris clair,
#: une teinte pâle disparaît et la station avec elle.
RAMPE_TEMPERATURE = ["#2166ac", "#67a9cf", "#f4a582", "#d6604d", "#b2182b"]


#: Cinq bandes de température, du plus frais au plus chaud, sur la rampe
#: ci-dessus. Des classes plutôt qu'un dégradé continu : elles se rangent dans
#: la même légende que les niveaux de priorité, donc alignées avec eux, là où
#: une barre de couleur flotterait à côté sans repère commun.
BANDES_TEMPERATURE = 5


def bandes_temperature(valeurs) -> list[tuple[str, str, float, float]]:
    """Découpe l'étendue observée en bandes égales : `(libellé, couleur, bas, haut)`.

    Les bornes suivent les valeurs mesurées et non une échelle absolue : dix
    stations d'un même pays tiennent dans quelques degrés, une échelle fixe les
    écraserait toutes dans la même teinte.
    """
    bas, haut = float(min(valeurs)), float(max(valeurs))
    etendue = (haut - bas) or 1.0
    pas = etendue / BANDES_TEMPERATURE
    sortie = []
    for i in range(BANDES_TEMPERATURE):
        debut = bas + pas * i
        fin = bas + pas * (i + 1)
        position = i / (BANDES_TEMPERATURE - 1) * (len(RAMPE_TEMPERATURE) - 1)
        couleur = RAMPE_TEMPERATURE[round(position)]
        sortie.append((f"{fr(debut, 1)} – {fr(fin, 1)} °C", couleur, debut, fin))
    return sortie


def classe_priorite(part: float) -> tuple[str, str]:
    """Classe et couleur d'une note ramenée sur [0, 1]."""
    part = min(max(part, 0.0), 1.0)
    for libelle, seuil, couleur in CLASSES_PRIORITE:
        if part >= seuil:
            return libelle, couleur
    return CLASSES_PRIORITE[-1][0], CLASSES_PRIORITE[-1][2]



def fig_carte(sites: pd.DataFrame, hauteur: int = 760,
              perimetres: dict | None = None, prefectures: bool = True,
              stations: bool = True, mesure: str = "max",
              cadrer_region: bool = True) -> go.Figure:
    """Les périmètres protégés, sur la carte administrative du pays.

    Trois couches, de l'arrière vers l'avant :

    1. les **préfectures** — le niveau où se décide l'action, et celui que
       désigne le classement de priorité ;
    2. les **régions**, d'un trait plus ferme, avec leur nom ;
    3. les **sites protégés**, tracés par leur contour réel et non résumés à un
       rond : c'est la seule donnée vraiment géographique du fichier, et elle
       montre ce qu'un centroïde efface — la forme allongée des forêts de
       rivière, la fragmentation des petits périmètres du sud ;
    4. les **dix stations météo**, en losanges, teintées par leur température
       moyenne. Ce sont elles qui alimentent la colonne « Température max » du
       classement : les montrer permet de juger si le rattachement d'un site à
       sa station la plus proche a du sens, au lieu de l'accepter sur parole.

    Les sites minuscules resteraient invisibles à l'échelle du pays : un
    marqueur de centroïde double le tracé, dimensionné à la superficie, pour
    qu'ils restent repérables et survolables.

    Le rapport d'axes est verrouillé avec la correction `cos(latitude)`. Sans
    elle, un degré de longitude paraîtrait aussi long qu'un degré de latitude et
    le pays serait deux fois trop large.
    """
    perimetres = ind.contours() if perimetres is None else perimetres
    # note manquante : on la prend dans le classement national, jamais sur la
    # vue reçue, qui peut être filtrée
    if "score" not in sites.columns:
        notes = ind.scorer(ind.table_sites()).set_index("site")["score"]
        sites = sites.assign(score=sites["site"].map(notes))
    fig = go.Figure()

    if prefectures:
        _tracer_limites(fig, "prefectures", TRAIT_PREFECTURE, 0.9, design.GRID)
    _tracer_limites(fig, "regions", TRAIT_REGION, 2.0,
                    None if prefectures else design.GRID)

    for nom, (lon, lat) in frontieres.centroides("regions").items():
        fig.add_annotation(x=lon, y=lat, text=nom.replace(" Region", ""),
                           showarrow=False, font=dict(size=10.5, color=design.INK_3),
                           bgcolor="rgba(255,255,255,0.55)", borderpad=2)

    # --- les périmètres protégés, un tracé par site
    for _, ligne in sites.iterrows():
        points = perimetres.get(ligne["site"])
        if not points or len(points) < 3:
            continue
        classe, couleur = classe_priorite(ligne["score"] / 100)
        fig.add_trace(go.Scatter(
            x=[p[0] for p in points] + [points[0][0]],
            y=[p[1] for p in points] + [points[0][1]],
            mode="lines", fill="toself", fillcolor=couleur,
            line=dict(color=couleur, width=1.1), hoveron="fills",
            name=ligne["site"], showlegend=False,
            hovertemplate=(f"<b>{ligne['site']}</b><br>"
                           f"{ligne['region']} · {ligne['prefecture']}<br>"
                           f"<b>{classe}</b> · note {fr(ligne['score'], 1)} / 100<br>"
                           f"Superficie : {fr(ligne['superficie_km2'], 1)} km²<br>"
                           f"Classement : {ligne['date']}<extra></extra>"),
        ))

    # --- centroïdes : ils rendent repérables les périmètres trop petits pour
    #     couvrir un pixel, et portent l'infobulle quand le tracé est minuscule
    # --- centroïdes : ils rendent repérables les périmètres trop petits pour
    #     couvrir un pixel. Une trace par classe, ce qui donne la légende sans
    #     barre de couleur : cinq classes nommées se lisent mieux qu'un dégradé.
    aire_max = max(sites["superficie_km2"].max(), 1) if len(sites) else 1
    rangs = sites["score"].map(lambda s: classe_priorite(s / 100)[0])
    for libelle, _seuil, couleur in CLASSES_PRIORITE:
        tranche = sites[rangs == libelle]
        if tranche.empty:
            continue
        fig.add_trace(go.Scatter(
            x=tranche["lon"], y=tranche["lat"], mode="markers", name=libelle,
            legendgroup="priorite",
            legendgrouptitle=dict(text="Niveau de priorité · sites",
                                  font=dict(size=10.5, color=design.INK_3)),
            marker=dict(size=(tranche["superficie_km2"] / aire_max) ** 0.5 * 11 + 4,
                        color=couleur, line=dict(color="#FFFFFF", width=0.7)),
            customdata=tranche[["site", "region", "prefecture", "superficie_km2", "score"]],
            hovertemplate=("<b>%{customdata[0]}</b><br>%{customdata[1]} · %{customdata[2]}"
                           f"<br><b>{libelle}</b> · note %{{customdata[4]:.1f}} / 100"
                           "<br>Superficie : %{customdata[3]:.1f} km²<extra></extra>"),
            showlegend=True,
        ))

    # --- les stations météo, sur une échelle continue de température
    #     Losanges et non ronds : ce sont des points de mesure, pas des
    #     périmètres. Une rampe séquentielle bleue plutôt qu'un dégradé chaud —
    #     le rouge est déjà pris par le niveau de priorité, et deux échelles qui
    #     se ressemblent sur une même carte se confondent.
    if stations:
        moyennes = ind.moyennes_stations(mesure)
        noms = [v for v in ind.STATIONS if v in moyennes.index]
        if noms:
            libelle = "Maximale" if mesure == "max" else "Minimale"
            releves = [float(moyennes[v]) for v in noms]
            for rang, (nom_bande, couleur, bas, haut) in enumerate(bandes_temperature(releves)):
                dernier = rang == BANDES_TEMPERATURE - 1
                tranche = [(v, t) for v, t in zip(noms, releves)
                           if bas <= t < haut or (dernier and t == haut)]
                if not tranche:
                    continue
                fig.add_trace(go.Scatter(
                    x=[ind.STATIONS[v][0] for v, _t in tranche],
                    y=[ind.STATIONS[v][1] for v, _t in tranche],
                    mode="markers+text", name=f"Station · {nom_bande}",
                    text=[v for v, _t in tranche],
                    textposition="middle right",
                    textfont=dict(family=design.F_TEXTE, size=9.5, color=design.INK_2),
                    legendgroup="temperature",
                    legendgrouptitle=(dict(text=f"Stations météo · {libelle.lower()} moyenne",
                                           font=dict(size=10.5, color=design.INK_3))
                                      if not fig.data or not any(
                                          t.legendgroup == "temperature" for t in fig.data)
                                      else None),
                    marker=dict(symbol="diamond", size=20 if prefectures else 14,
                                color=couleur,
                                line=dict(color=design.INK, width=1.1)),
                    cliponaxis=False,
                    customdata=[[v, t] for v, t in tranche],
                    hovertemplate=("<b>%{customdata[0]}</b><br>Station météo"
                                   f"<br>{libelle} moyenne : %{{customdata[1]:.1f}} °C"
                                   "<extra></extra>"),
                    showlegend=True,
                ))

    # cadrage : le pays entier, ou la region choisie si le filtre en isole une.
    # Zoomer evite de lire quatre sites dans un timbre-poste au milieu du vide.
    regions_vues = set(sites["region"]) if len(sites) else set()
    if cadrer_region and len(regions_vues) == 1:
        lon_min, lon_max, lat_min, lat_max = frontieres.emprise_entite(
            next(iter(regions_vues)), "regions")
        marge_lon = (lon_max - lon_min) * 0.12
        marge_lat = (lat_max - lat_min) * 0.06
    else:
        lon_min, lon_max, lat_min, lat_max = frontieres.emprise("regions")
        marge_lon = (lon_max - lon_min) * 0.06
        marge_lat = (lat_max - lat_min) * 0.02
    fig.update_yaxes(scaleanchor="x", scaleratio=1 / math.cos(math.radians(8.6)),
                     showgrid=False, zeroline=False, showticklabels=False,
                     range=[lat_min - marge_lat, lat_max + marge_lat])
    fig.update_xaxes(showgrid=False, zeroline=False, showticklabels=False,
                     range=[lon_min - marge_lon, lon_max + marge_lon])
    fig.update_layout(height=hauteur, plot_bgcolor="rgba(0,0,0,0)",
                      hovermode="closest", margin=dict(l=8, r=8, t=14, b=16),
                      showlegend=True,
                      legend=dict(
                                  # sous la carte : à droite, elle couvrait le
                                  # pays dès que la carte est étroite
                                  orientation="h", x=0.5, xanchor="center",
                                  y=-0.01, yanchor="top",
                                  bgcolor="rgba(255,255,255,0.85)", borderwidth=0,
                                  font=dict(size=11), itemsizing="constant",
                                  traceorder="normal"))
    titre(fig, "Périmètres protégés",
          f"{len(sites)} sites classés par priorité · "
          f"{len(ind.STATIONS) if stations else 0} stations météo")
    return source(fig, "geodata.gouv.tg · MULTIPOLYGON WGS84 · "
                       "limites administratives : geoBoundaries (CC-BY 4.0)")


# =============================================================================
# 4. Répartitions
# =============================================================================
def fig_regions(regions: pd.DataFrame, hauteur: int = 420) -> go.Figure:
    """Surface protégée par région, barres horizontales.

    Une seule teinte : les régions sont des catégories d'un même indicateur,
    leur donner cinq couleurs suggérerait cinq mesures différentes.
    """
    ordre = regions.sort_values("superficie_km2")
    fig = go.Figure(go.Bar(
        x=ordre["superficie_km2"], y=ordre["region"], orientation="h",
        marker_color=design.S1,
        text=[f"{fr(v, 1)} km²  ·  {n} sites"
              for v, n in zip(ordre["superficie_km2"], ordre["sites"])],
        textposition="outside", cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>%{x:.1f} km²<extra></extra>",
    ))
    fig.update_xaxes(range=[0, ordre["superficie_km2"].max() * 1.7],
                     showticklabels=False, showgrid=False)
    fig.update_layout(height=hauteur, bargap=0.42)
    tete = ordre.iloc[-1]
    titre(fig, "Superficie protégée par région",
          f"{tete['region']} en tête : {fr(tete['superficie_km2'], 1)} km²")
    return source(fig, "Aires calculées par formule de Gauss, correction cos(latitude)")


def fig_tailles(tailles: pd.DataFrame, hauteur: int = 380) -> go.Figure:
    """Nombre de sites par classe de superficie.

    La figure qui corrige l'intuition : le patrimoine est fait de bosquets, et
    une poignée de massifs porte presque toute la surface.
    """
    fig = go.Figure(go.Bar(
        x=tailles["classe"], y=tailles["sites"], marker_color=design.S1,
        text=tailles["sites"], textposition="outside", cliponaxis=False,
        customdata=tailles[["superficie_km2", "part_surface_pct"]],
        hovertemplate=("<b>%{x} km²</b><br>%{y} sites"
                       "<br>%{customdata[0]:.1f} km² · %{customdata[1]:.1f} %"
                       " de la surface<extra></extra>"),
    ))
    fig.update_yaxes(title_text="sites", rangemode="tozero")
    fig.update_xaxes(title_text="superficie, km²")
    fig.update_layout(height=hauteur, bargap=0.5)
    titre(fig, "Répartition des sites par taille",
          f"{int(tailles['sites'].sum())} sites affichés")
    return source(fig, "Même source · classes de superficie recalculée")


def fig_chronologie(sites: pd.DataFrame, hauteur: int) -> go.Figure:
    """Nombre de sites par période de classement, les non datés en gris."""
    periodes = ind.par_periode(sites)
    fig = go.Figure(go.Bar(
        x=[p.replace(" ", "<br>") for p in periodes], y=list(periodes.values()),
        marker_color=[design.S1] * (len(periodes) - 1) + [design.INK_3],
        text=list(periodes.values()), textposition="outside", cliponaxis=False,
        hovertemplate="<b>%{x}</b><br>%{y} sites<extra></extra>",
    ))
    fig.update_yaxes(title_text="sites", rangemode="tozero")
    fig.update_xaxes(title_text="date de classement")
    fig.update_layout(height=hauteur, bargap=0.5)
    titre(fig, "Chronologie des classements",
          f"{periodes['inconnue']} sites sur {len(sites)} sans date connue")
    return source(fig, "geodata.gouv.tg · colonne etab_creation_date")


# =============================================================================
# 5. Tableau de priorisation
# =============================================================================
def table_priorite(rang: pd.DataFrame, limite: int = 10):
    """Classement des sites, la note en barre dans la dernière colonne.

    La barre n'est pas un ornement : sur dix lignes dont les notes se tiennent
    en vingt points, elle donne l'écart d'un coup d'œil là où la colonne
    chiffrée demande une lecture ligne à ligne.
    """
    vue = rang.head(limite).copy()
    colonnes = ["site", "region", "prefecture", "superficie_km2",
                "eloignement_km", "date", "score"]
    entetes = ["Site", "Région", "Préfecture", "Superficie", "Éloignement",
               "Classement", "Priorité"]
    if "station" in vue.columns:
        colonnes.insert(4, "temperature_max_c")
        entetes.insert(4, "Température max")

    def barre(note: float, largeur: int = 22) -> str:
        pleines = round(note / 100 * largeur)
        return "█" * pleines + "·" * (largeur - pleines)

    affiche = vue[colonnes].copy()
    affiche["superficie_km2"] = affiche["superficie_km2"].map(lambda v: f"{fr(v, 1)} km²")
    affiche["eloignement_km"] = affiche["eloignement_km"].map(lambda v: f"{fr(v, 0)} km")
    if "temperature_max_c" in affiche.columns:
        affiche["temperature_max_c"] = [
            f"{fr(t, 1)} °C ({s})" for t, s in zip(vue["temperature_max_c"], vue["station"])
        ]
    affiche["date"] = affiche["date"].map(
        lambda d: "non documenté" if ind.NON_DOCUMENTE.match(str(d).strip()) else d)
    affiche["score"] = [f"{barre(s)}  {fr(s, 1)}" for s in vue["score"]]
    affiche.columns = entetes
    affiche.index = range(1, len(affiche) + 1)

    style = (affiche.style
             .set_caption("Zones prioritaires — score de démonstration, à recalculer "
                          "avec des données d'accès infranationales")
             .set_properties(subset=["Priorité"], **{"font-family": "monospace",
                                                     "white-space": "pre"})
             .set_properties(subset=["Site"], **{"font-weight": "600"}))
    return style

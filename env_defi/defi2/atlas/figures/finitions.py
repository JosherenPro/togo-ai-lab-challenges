"""Retouches après construction : thème sombre et dépouillement."""

from __future__ import annotations

import plotly.graph_objects as go

from axes.cartographie import visuels as geo_vis

from .tables import design

#: Correspondance jeton clair → jeton sombre, reprise telle quelle de la feuille
#: de style. Les teintes de série changent aussi : sur fond sombre, le bleu et
#: l'orange clairs vibrent et perdent en lisibilité.
SOMBRE = {
    design.PAPER: "#0D1012", design.SURFACE: "#12161A", design.SURFACE_2: "#181D21",
    design.LINE: "#242B30", design.LINE_2: "#394248", design.GRID: "#1D2328",
    design.INK: "#F1F4F2", design.INK_2: "#AFB9B4", design.INK_3: "#7E8A85",
    design.ACCENT: "#3FBE9E",
    design.S1: "#3987e5", design.S2: "#d95926", design.S3: "#199e70", design.S4: "#c98500",
    # limites administratives : le rapport clair/fond s'inverse en sombre
    geo_vis.TRAIT_PREFECTURE: "#3F4A50", geo_vis.TRAIT_REGION: "#8B978F",
}
#: Les remplissages sont écrits en rgba dans les figures : la substitution par
#: jeton ne les atteint pas, il faut les traiter à part.
SOMBRE_RGBA = {
    "rgba(42,120,214,0.42)": "rgba(57,135,229,0.40)",
    "rgba(235,104,52,0.10)": "rgba(217,89,38,0.16)",
    # la carte pose un voile blanc sous sa légende et sous les noms de région :
    # non traduit, il restait une plaque claire au milieu du fond sombre
    "rgba(255,255,255,0.85)": "rgba(18,22,26,0.88)",
    "rgba(255,255,255,0.55)": "rgba(18,22,26,0.62)",
}


def _teindre(valeur):
    """Remplace récursivement les couleurs claires par leurs équivalents sombres."""
    if isinstance(valeur, str):
        return SOMBRE.get(valeur, SOMBRE_RGBA.get(valeur, valeur))
    if isinstance(valeur, (list, tuple)):
        return [_teindre(v) for v in valeur]
    if isinstance(valeur, dict):
        return {k: _teindre(v) for k, v in valeur.items()}
    return valeur


def en_sombre(figure: dict) -> dict:
    """Bascule une figure sérialisée dans la palette sombre.

    Le traitement se fait après coup plutôt que par un second gabarit : les
    figures viennent des modules d'axe, qui n'ont qu'un thème. Substituer les
    jetons garantit que les deux thèmes restent exactement alignés sur la
    feuille de style — un jeton modifié d'un côté l'est des deux.
    """
    figure = _teindre(figure)
    # les fonds et la couleur de texte viennent du gabarit, pas de la figure :
    # la substitution par jeton ne les atteint pas, il faut les poser
    mise_en_page = figure.setdefault("layout", {})
    mise_en_page["paper_bgcolor"] = "#12161A"
    if mise_en_page.get("plot_bgcolor") not in ("rgba(0,0,0,0)",):
        mise_en_page["plot_bgcolor"] = "#12161A"
    mise_en_page.setdefault("font", {})["color"] = "#AFB9B4"
    for axe in ("xaxis", "yaxis", "xaxis2", "yaxis2"):
        if axe in mise_en_page or axe.startswith(("xaxis", "yaxis")):
            reglage = mise_en_page.setdefault(axe, {})
            reglage["gridcolor"] = "#1D2328"
            reglage["linecolor"] = "#242B30"
            reglage["zerolinecolor"] = "#242B30"
            reglage.setdefault("tickfont", {})["color"] = "#7E8A85"
    return figure


#: Marqueurs des annotations de source, écrites par `design.source()`. Elles
#: doublonnent dans le tableau de bord : la ligne de source vit dans la bulle
#: « ? » du panneau, et son pied porte ce qu'il faut retenir de la figure.
_MARQUEURS_SOURCE = ("WDI", "Our World", "NASA", "Banque mondiale", "opendata", "geodata", "INSEED", "Calcul", "Inventaire",
                     "Aires calculées", "Même source", "Sources", "Source")


def depouiller(figure: go.Figure) -> go.Figure:
    """Retire ce que le panneau porte déjà : titre, sous-titre, ligne de source.

    Les modules d'axe produisent des figures autonomes, faites pour être lues
    seules dans un notebook. Dans le tableau de bord, le panneau fournit déjà le
    titre, la bulle d'explication et la ligne de lecture : les répéter dans la
    figure vole de la hauteur au dessin et donne une page bégayante.
    """
    # Une largeur figée laisse la figure centree dans un conteneur plus large :
    # c'est l'origine des grandes bandes vides a gauche et a droite. En la
    # liberant, Plotly redimensionne la figure a la largeur de sa carte.
    # Ni largeur ni hauteur figees : la figure epouse son conteneur. La hauteur
    # demandee reste dans le layout comme plancher, le client la pose en
    # `min-height` sur la carte.
    figure.update_layout(title=None, width=None, autosize=True)
    gardees = [a for a in (figure.layout.annotations or [])
               if not (a.text or "").strip().startswith(_MARQUEURS_SOURCE)]
    figure.layout.annotations = gardees
    figure.update_xaxes(tickangle=0)
    marges = figure.layout.margin
    # 14 px suffisent au-dessus du dessin une fois le titre retiré — mais une
    # figure qui a demandé moins l'a fait exprès, on ne la repousse pas vers le bas
    haut = marges.t if marges.t is not None and marges.t < 14 else 14
    # l'étiquette du dernier point s'écrit dans la marge droite : la marge suit
    # sa longueur (6,7 px par signe en corps 11), sinon la carte la coupe
    droite = marges.r if marges.r is not None else 24
    for trace in figure.data:
        if (trace.type == "scatter" and trace.textposition == "middle right"
                and trace.text and len(trace.text) == 1):      # pas les noms de la carte
            droite = max(droite, 16 + 6.7 * max(len(t.strip()) for t in trace.text))
    figure.update_layout(margin=dict(l=marges.l if marges.l is not None else 56,
                                     r=droite,
                                     t=haut,
                                     b=marges.b if marges.b is not None else 34))
    return figure

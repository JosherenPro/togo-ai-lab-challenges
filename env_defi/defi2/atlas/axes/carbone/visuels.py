"""Axe 03 — Bilan carbone · **2/2 · Visuels**

Les trois figures de l'onglet.

Le système de design (jetons, gabarit Plotly, helpers de titre et de source) est
défini **une seule fois**, dans `../electricite/visuels.py`, et chargé ici sous le
nom `design`. Les modules s'appelant tous `visuels`, un `import` classique
renverrait le module courant : le chargement explicite par chemin lève l'ambiguïté.
"""

from __future__ import annotations


from . import indicateurs as ind  # amorce l'environnement, avant pandas

import pandas as pd
import plotly.graph_objects as go


# =============================================================================
# 1. Système de design partagé
# =============================================================================
from ..electricite import visuels as design

apply_theme = design.apply_theme
fr = design.fr
kpi_html = design.kpi_html

#: Un classement sectoriel mesure **une seule** grandeur : une seule teinte,
#: le premier rang plus soutenu, les autres en retrait. Jamais une couleur par
#: secteur — ce serait faire porter à la teinte une information que la
#: longueur de barre donne déjà.
TEINTE_PREMIER = design.SEQ          # #3987e5
TEINTE_AUTRES = "#86b6ef"
TEINTE_PISTE = design.SURFACE_2

#: La couleur suit le gaz, jamais son rang dans l'empilement.
COULEUR_GAZ = {"co2": design.S1, "ch4": design.S2, "n2o": design.S3}


# =============================================================================
# 2. « Émissions par secteur · <gaz> »
# =============================================================================
def fig_secteurs(secteurs: pd.DataFrame, gaz: str = "total", unite: str = "Gg",
                 hauteur: int | None = None) -> go.Figure:
    """Barres horizontales classées, valeur en bout de barre et part à droite.

    Une piste grise court sur toute la largeur derrière chaque barre : elle
    matérialise le maximum et évite d'avoir à lire l'axe pour situer une barre.
    """
    d = design
    n = len(secteurs)
    # marges hautes et basses comprises, sinon le titre est rogné
    hauteur = hauteur or (168 + 52 * n)
    maxi = float(secteurs["valeur"].max())

    fig = go.Figure()
    # piste de fond — repère de longueur, pas une donnée
    fig.add_trace(go.Bar(
        y=secteurs["secteur"], x=[maxi] * n, orientation="h",
        marker=dict(color=TEINTE_PISTE), hoverinfo="skip", showlegend=False,
        width=0.44,
    ))
    fig.add_trace(go.Bar(
        y=secteurs["secteur"], x=secteurs["valeur"], orientation="h",
        marker=dict(color=[TEINTE_PREMIER] + [TEINTE_AUTRES] * (n - 1)),
        width=0.44,
        customdata=secteurs[["secteur_long", "affichage", "part_affichage"]],
        hovertemplate="<b>%{customdata[0]}</b><br>Émissions : %{customdata[1]}"
                      "<br>Part : %{customdata[2]}<extra></extra>",
        showlegend=False,
    ))
    # étiquetage sélectif : la valeur au bout de la barre, la part au bord droit
    # les deux colonnes de texte vivent dans la marge droite, pas dans le tracé
    for _, r in secteurs.iterrows():
        fig.add_annotation(x=1.0, xref="paper", y=r["secteur"], text=r["affichage"],
                           showarrow=False, xanchor="left", xshift=16,
                           font=dict(family=d.F_MONO, size=11.5, color=d.INK))
        fig.add_annotation(x=1.0, xref="paper", y=r["secteur"], text=r["part_affichage"],
                           showarrow=False, xanchor="left", xshift=124,
                           font=dict(family=d.F_MONO, size=11, color=d.INK_3))

    fig.update_layout(
        height=hauteur, barmode="overlay", bargap=0.35,
        xaxis=dict(visible=False, range=[0, maxi * 1.02]),
        yaxis=dict(autorange="reversed", showgrid=False,
                   tickfont=dict(family=d.F_TEXTE, size=12.5, color=d.INK_2)),
        margin=dict(l=8, r=204, t=116, b=52),
    )
    d.titre(fig, f"Émissions par secteur · {ind.GAZ[gaz]['titre']}",
            "Une mesure, un ordre de grandeur : classement décroissant, "
            "valeur en bout de barre.")
    d.source(fig, f"Inventaire GES {ind.ANNEE_INVENTAIRE} · secteur × type de gaz · "
                  f"{ind.UNITES[unite]['libelle']}")
    return fig


# =============================================================================
# 3. « Composition par gaz »
# =============================================================================
def _couper(libelle: str, limite: int = 16) -> str:
    """Coupe un libellé en deux lignes, au blanc le plus proche du milieu.

    Un axe de catégories ne renvoie pas à la ligne tout seul : la coupure doit
    être posée dans le texte.
    """
    if len(libelle) <= limite:
        return libelle
    milieu, meilleure = len(libelle) // 2, None
    for i, caractere in enumerate(libelle):
        if caractere == " " and (meilleure is None or abs(i - milieu) < abs(meilleure - milieu)):
            meilleure = i
    if meilleure is None:
        return libelle
    return libelle[:meilleure] + "<br>" + libelle[meilleure + 1:]


def fig_composition(compo: pd.DataFrame, hauteur: int | None = None) -> go.Figure:
    """Barres empilées à 100 %, un liseré de 2 px en couleur de fond entre segments.

    Le liseré est l'équivalent Plotly de l'intervalle du dashboard : c'est le
    fond qui sépare, jamais un contour contrasté. Le total en Gg est rappelé
    sous chaque barre, puisque l'échelle à 100 % l'efface.
    """
    d = design
    secteurs = list(dict.fromkeys(compo["secteur"]))
    hauteur = hauteur or (116 + 66 * len(secteurs))
    # « Agriculture & usage des terres » sur une ligne repousse les barres au
    # tiers du cadre. Coupé en deux, le libellé rend sa place au dessin.
    etiquette = {s: _couper(s) for s in secteurs}

    fig = go.Figure()
    for gaz in ind.GAZ_COMPOSANTS:
        sub = compo[compo["gaz_cle"] == gaz].set_index("secteur").loc[secteurs]
        etiquettes = [f"{p:.0f} %".replace(".", ",") if p >= 22 else ""
                      for p in sub["part_pct"]]
        fig.add_trace(go.Bar(
            y=[etiquette[s] for s in secteurs], x=sub["part_pct"], orientation="h",
            name=ind.GAZ[gaz]["libelle"],
            marker=dict(color=COULEUR_GAZ[gaz], line=dict(color=d.SURFACE, width=2)),
            text=etiquettes, textposition="inside", insidetextanchor="middle",
            textfont=dict(family=d.F_MONO, size=11, color="#FFFFFF"),
            customdata=sub[["valeur_gg", "part_pct"]],
            hovertemplate="%{y} · " + ind.GAZ[gaz]["libelle"] +
                          "<br>%{customdata[0]:,.2f} Gg · %{customdata[1]:.1f} %<extra></extra>",
            width=0.42,
        ))

    # total rappelé sous chaque barre : l'échelle à 100 % efface les ordres de grandeur
    totaux = compo.drop_duplicates("secteur").set_index("secteur")["total_secteur_gg"]
    # l'épaisseur d'une barre suit la hauteur de la figure : un décalage fixe la
    # chevauchait dès qu'on l'agrandissait. On le recalcule.
    tracable = max(60, hauteur - 132 - 56)
    demi_barre = tracable / max(1, len(secteurs)) * 0.42 / 2
    decalage = -(demi_barre + 11)
    for s in secteurs:
        # posé à droite, à l'aplomb de la fin de barre : à gauche il tombait sous
        # le premier segment et s'y perdait
        fig.add_annotation(x=100, y=etiquette[s], yshift=decalage,
                           text=f"{fr(totaux[s], 0)} Gg au total",
                           showarrow=False, xanchor="right",
                           font=dict(family=d.F_MONO, size=10.5, color=d.INK_2))

    fig.update_layout(
        height=hauteur, barmode="stack", bargap=0.45,
        xaxis=dict(visible=False, range=[0, 100]),
        yaxis=dict(autorange="reversed", showgrid=False,
                   tickfont=dict(family=d.F_TEXTE, size=12.5, color=d.INK_2)),
        margin=dict(l=8, r=32, t=132, b=56),
        legend=dict(y=1.06, traceorder="normal"),
    )
    d.titre(fig, "Composition par gaz",
            "Barres empilées à 100 % — un intervalle de 2 px en couleur de fond "
            "sépare les segments, jamais un contour.")
    d.source(fig, f"Inventaire GES {ind.ANNEE_INVENTAIRE} · CO₂ / CH₄ / N₂O")
    return fig


# =============================================================================
# 4. « Le carbone de la production d'électricité »
# =============================================================================
def fig_co2_electricite(co2: pd.Series, hauteur: int = 420) -> go.Figure:
    """Série longue en Mt CO₂e, aire à 10 %, pic et extrémité seuls étiquetés."""
    d = design
    resume = ind.resume_co2_electricite(co2)
    couleur = d.S1

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=co2.index, y=co2.values, mode="lines", name="CO₂ production électrique",
        line=dict(color=couleur, width=2),
        fill="tozeroy", fillcolor=_opacite(couleur, 0.10),
        hovertemplate="%{x}<br>%{y:.3f} Mt<extra>CO₂ production électrique</extra>",
        showlegend=False,
    ))
    design._marqueur_final(fig, co2.index[-1], co2.iloc[-1], couleur,
                           f"{fr(co2.iloc[-1], 3)} Mt")

    # le pic est le seul autre point remarquable : encre neutre, pas la teinte de série
    pic_an, pic_v = resume["annee_pic"], resume["valeur_pic"]
    fig.add_trace(go.Scatter(
        x=[pic_an], y=[pic_v], mode="markers",
        marker=dict(size=9, color=d.INK, line=dict(color=d.SURFACE, width=2)),
        hoverinfo="skip", showlegend=False, cliponaxis=False,
    ))
    fig.add_annotation(x=pic_an, y=pic_v, yshift=18,
                       text=f"Pic {pic_an} · {fr(pic_v, 3)} Mt", showarrow=False,
                       xanchor="center",
                       font=dict(family=d.F_MONO, size=11, color=d.INK))

    fig.update_layout(
        height=hauteur,
        xaxis=dict(dtick=4, range=[int(co2.index[0]) - 0.5, int(co2.index[-1]) + 0.5]),
        yaxis=dict(rangemode="tozero", tickformat=".2f"),
    )
    d.titre(fig, f"Le carbone de la production d'électricité, "
                 f"{resume['premiere_annee']} – {resume['derniere_annee']}",
            f"Le pic de {pic_an} correspond à la montée en charge des centrales "
            "thermiques ; seuls les points remarquables sont étiquetés.")
    d.source(fig, "opendata.gouv.tg (WDI) · CO₂ Power Industry (Energy), Mt CO₂e")
    return fig


# =============================================================================
# 5. « CO₂ par habitant » et « deux inventaires »
# =============================================================================
def _barres(noms: list, valeurs: list, couleurs: list, decimales: int,
            unite: str, hauteur: int) -> go.Figure:
    """Barres horizontales depuis zéro, valeur en bout de barre."""
    d = design
    textes = [f"{fr(v, decimales)} {unite}" for v in valeurs]
    fig = go.Figure(go.Bar(
        y=noms, x=valeurs, orientation="h", width=0.5, marker=dict(color=couleurs),
        text=textes, textposition="outside", cliponaxis=False,
        textfont=dict(family=d.F_MONO, size=11.5, color=d.INK),
        hovertemplate="<b>%{y}</b> · %{text}<extra></extra>", showlegend=False,
    ))
    fig.update_layout(
        height=hauteur,
        xaxis=dict(visible=False, range=[0, max(valeurs) * 1.18]),
        yaxis=dict(autorange="reversed", showgrid=False,
                   tickfont=dict(family=d.F_TEXTE, size=12.5, color=d.INK_2)),
        margin=dict(l=8, r=32, t=116, b=52),
    )
    return fig


def fig_voisins_co2(pays: list[dict], annee: int, hauteur: int = 420) -> go.Figure:
    """`pays` : `detail["pays"]` du KPI G5. Le Togo seul est soutenu."""
    fig = _barres([p["nom"] for p in pays], [p["valeur"] for p in pays],
                  [TEINTE_PREMIER if p["iso3"] == "TGO" else TEINTE_AUTRES for p in pays],
                  2, "t", hauteur)
    design.titre(fig, f"CO₂ par habitant · {annee}",
                 "Énergies fossiles et ciment seulement ; le Togo est mis en avant.")
    design.source(fig, "Our World in Data · owid_co2, co2_per_capita")
    return fig


def fig_ecart_inventaires(detail: dict, annee: int, hauteur: int = 340) -> go.Figure:
    """`detail` : celui du KPI G6."""
    fig = _barres(
        ["Inventaire national", "Banque mondiale,<br>usage des terres compris",
         "Banque mondiale,<br>hors usage des terres"],
        [detail["inventaire_mt"], detail["banque_mondiale_avec_terres_mt"],
         detail["banque_mondiale_hors_terres_mt"]],
        [TEINTE_PREMIER, TEINTE_AUTRES, TEINTE_AUTRES], 1, "Mt", hauteur)
    design.titre(fig, f"Deux inventaires pour la même année · {annee}",
                 f"Usage des terres : {fr(detail['inventaire_afat_mt'], 1)} Mt (AFAT, inventaire) "
                 f"contre {fr(detail['banque_mondiale_co2_terres_mt'], 1)} Mt de CO₂ net "
                 "(Banque mondiale).")
    design.source(fig, "Inventaire GES national · Banque mondiale EN.GHG.ALL(.LU).MT.CE.AR5")
    return fig


# =============================================================================
# 6. Utilitaire
# =============================================================================
def _opacite(hexa: str, alpha: float) -> str:
    """Convertit `#rrggbb` en `rgba(...)` — l'aire est un lavis, jamais un aplat."""
    r, v, b = (int(hexa[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{v},{b},{alpha})"

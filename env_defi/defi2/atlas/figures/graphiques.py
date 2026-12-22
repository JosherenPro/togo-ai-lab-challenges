"""Figures que les modules d'axe ne portent pas, et repères d'année."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from axes import socle as dn
from axes.biomasse import visuels as bio_vis
from axes.climat import indicateurs as cli_ind
from axes.electricite import indicateurs as ele_ind, visuels as ele_vis
from kpi import electricite as kpi_electricite

from .tables import _biomasse, _electricite, _temperatures, _wdi, design

def _fig_vide(message: str, hauteur: int = 260) -> go.Figure:
    """Cadre explicite plutôt qu'une zone blanche, quand un filtre ne rend rien."""
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, xref="paper", yref="paper",
                       x=0.5, y=0.5, font=dict(size=13, color=design.INK_3))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_layout(height=hauteur)
    return fig


def fig_non_electrifies(hauteur: int = 150) -> go.Figure:
    """Population sans accès, en personnes — pas en pourcentage.

    Le taux monte pendant que le nombre de personnes stagne : le pays raccorde
    des foyers, mais il naît presque autant d'habitants qu'il n'en raccorde.
    C'est le chiffre d'ouverture de la page, et il dit l'inverse du taux.
    """
    tbl = _electricite()
    d = tbl[tbl.index >= 2010]
    personnes = d["pop_totale"] * (1 - d["acces_national"] / 100) / 1e6
    fig = go.Figure(go.Scatter(
        x=personnes.index, y=personnes.values, mode="lines",
        line=dict(color=design.S2, width=2), fill="tozeroy",
        fillcolor="rgba(235,104,52,0.10)",
        hovertemplate="<b>%{x}</b><br>%{y:.2f} millions sans accès<extra></extra>",
    ))
    ele_vis._marqueur_final(fig, personnes.index[-1], personnes.iloc[-1],
                            design.S2, f"{design.fr(personnes.iloc[-1], 2)} M")
    fig.update_yaxes(visible=False)
    fig.update_xaxes(showgrid=False, tickvals=[personnes.index[0], personnes.index[-1]])
    fig.update_layout(height=hauteur, margin=dict(l=6, r=70, t=10, b=24),
                      plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    return fig


def fig_trajectoire(horizon: int = 2030, hauteur: int = 300) -> go.Figure:
    """Où arrivent la ville et la campagne si le rythme récent se prolonge.

    La zone grisée marque la projection : sans elle, la ligne se lirait comme
    une mesure jusqu'à l'horizon.
    """
    tbl = _electricite()
    debut, base = 2010, dn.ANNEE_REFERENCE
    annees = list(range(debut, horizon + 1))
    fig = go.Figure()
    fig.add_vrect(x0=base, x1=horizon, fillcolor=design.GRID, opacity=0.55,
                  line_width=0, layer="below",
                  annotation_text="projection", annotation_position="top left",
                  annotation_font=dict(size=10, color=design.INK_3))
    for colonne, couleur, libelle in (("acces_national", design.S1, "National"),
                                      ("acces_rural", design.S2, "Rural")):
        observe = tbl.loc[tbl.index >= debut, colonne].dropna()
        rythme = ele_ind.pace_points(tbl, colonne, *dn.FENETRE_RYTHME)
        valeurs = [float(observe.get(a, float("nan"))) for a in annees]
        for i, a in enumerate(annees):
            if a > base:
                # le national est recomposé (KPI E6) : prolongé seul, il
                # contredirait les taux urbain et rural affichés à côté
                valeurs[i] = (kpi_electricite.projeter(a)["national"]
                              if colonne == "acces_national"
                              else min(100.0, float(observe.iloc[-1]) + rythme * (a - base)))
        fig.add_trace(go.Scatter(
            x=annees, y=valeurs, mode="lines", name=libelle,
            line=dict(color=couleur, width=2.2),
            hovertemplate="<b>%{x}</b><br>" + libelle + " : %{y:.1f} %<extra></extra>"))
        ele_vis._marqueur_final(fig, annees[-1], valeurs[-1], couleur,
                                f"{design.fr(valeurs[-1], 1)} %")
    fig.update_yaxes(range=[0, 100], ticksuffix=" %")
    fig.update_layout(height=hauteur, showlegend=True,
                      legend=dict(orientation="h", y=1.12, x=0, traceorder="normal"))
    design.titre(fig, f"Trajectoire vers l'accès universel, {debut} – {horizon}")
    return design.source(fig, "WDI · prolongement linéaire du rythme "
                              f"{dn.FENETRE_RYTHME[0]}-{dn.FENETRE_RYTHME[1]}, "
                              "hors effet de programme")


def fig_evolution_mensuelle(station: str = "Lomé", mesure: str = "max",
                            hauteur: int = 170) -> go.Figure:
    """La série au pas mensuel, station choisie en couleur, les autres en gris.

    Une seule série porte une teinte : les neuf autres sont du contexte, pas des
    catégories. Dix couleurs distinctes seraient illisibles et invalides pour un
    daltonien.
    """
    series = cli_ind.series_mensuelles(_temperatures(), mesure)
    temps = _temperatures()
    calendrier = (temps[["annee", "mois"]].drop_duplicates()
                  .sort_values(["annee", "mois"]))
    x = list(range(len(calendrier)))
    etiquettes = [str(a) if m == 1 else "" for a, m in calendrier.itertuples(index=False)]
    fig = go.Figure()
    for ville, valeurs in series.items():
        if ville == station:
            continue
        fig.add_trace(go.Scatter(x=x, y=valeurs, mode="lines", name=ville,
                                 line=dict(color=design.LINE_2, width=1),
                                 hoverinfo="skip", showlegend=False))
    valeurs = series.get(station, [])
    fig.add_trace(go.Scatter(
        x=x, y=valeurs, mode="lines", name=station,
        line=dict(color=design.S2, width=2), showlegend=False,
        hovertemplate="<b>" + station + "</b><br>%{y:.0f} °C<extra></extra>"))
    if valeurs:
        ele_vis._marqueur_final(fig, x[-1], valeurs[-1], design.S2,
                                f"{design.fr(valeurs[-1], 0)} °C")
    fig.update_xaxes(tickvals=[i for i, e in enumerate(etiquettes) if e][::2],
                     ticktext=[e for e in etiquettes if e][::2])
    fig.update_layout(height=hauteur, margin=dict(l=44, r=64, t=10, b=26))
    return fig


def fig_foret_mini(hauteur: int = 235) -> go.Figure:
    """Le couvert forestier, en cadre réduit pour la vue d'ensemble."""
    fig = bio_vis.fig_foret(_biomasse(), hauteur=hauteur)
    fig.update_xaxes(dtick=None, nticks=5, tickangle=0)
    fig.update_layout(title=None, margin=dict(l=52, r=18, t=10, b=30))
    for annotation in list(fig.layout.annotations or []):
        annotation.visible = False
    return fig


def fig_biomasse_mini(hauteur: int = 235) -> go.Figure:
    """La part du bois dans l'énergie, en cadre réduit."""
    fig = bio_vis.fig_indicateur(_biomasse(), "biomasse", hauteur=hauteur)
    fig.update_xaxes(dtick=None, nticks=5, tickangle=0)
    fig.update_layout(title=None, margin=dict(l=44, r=18, t=10, b=30))
    for annotation in list(fig.layout.annotations or []):
        annotation.visible = False
    return fig


def marquer_annee(figure: go.Figure, annee: int | None,
                  format_valeur=lambda v: design.fr(v, 1) + " %") -> go.Figure:
    """Pose un repère vertical sur l'année choisie et chiffre chaque courbe.

    Le sélecteur d'année ne doit pas agir que sur les cartes d'indicateurs : sans
    repère sur la figure, rien ne relie le chiffre affiché au point de la courbe
    dont il sort.

    Le trait reste en couleur de filet — c'est un repère de lecture, pas une
    série. Ce sont les points, dans la teinte de leur courbe, qui portent
    l'information.
    """
    if annee is None:
        return figure
    figure.add_vline(x=annee, line=dict(color=design.LINE_2, width=1, dash="dot"),
                     layer="below")
    for trace in figure.data:
        # les traces d'un seul point sont les marqueurs de fin posés par le
        # module d'axe : les repérer une seconde fois n'apporterait rien
        if trace.type != "scatter" or trace.x is None or len(trace.x) < 2:
            continue
        valeurs = {int(x): y for x, y in zip(trace.x, trace.y) if y is not None}
        if annee not in valeurs:
            continue
        couleur = (trace.line.color if trace.line and trace.line.color
                   else design.S1)
        figure.add_trace(go.Scatter(
            x=[annee], y=[valeurs[annee]], mode="markers",
            marker=dict(size=10, color=couleur,
                        line=dict(color=design.SURFACE, width=2.5)),
            showlegend=False, hoverinfo="skip", name=f"{trace.name} · {annee}",
        ))
    return figure


def surligner_barre(figure: go.Figure, annee: int | None,
                    couleur: str | None = None) -> go.Figure:
    """Détache la barre de l'année choisie, les autres passant en retrait.

    Sur vingt-cinq barres de même teinte, un simple changement de couleur ne se
    voit pas : les autres perdent aussi en opacité.
    """
    if annee is None or not figure.data:
        return figure
    barre = figure.data[0]
    if barre.type != "bar" or barre.x is None:
        return figure
    accent = couleur or design.ACCENT
    base = barre.marker.color if isinstance(barre.marker.color, str) else design.S1
    figure.data[0].marker.color = [accent if int(x) == annee else base for x in barre.x]
    figure.data[0].marker.opacity = [1 if int(x) == annee else 0.45 for x in barre.x]
    return figure

"""Axe 02 — Biomasse & forêts · **2/2 · Visuels**

Les deux figures et le tableau de l'onglet.

Le système de design (jetons, gabarit Plotly, helpers de titre et de source) est
défini **une seule fois**, dans `../electricite/visuels.py`, et importé ici sous le
nom `design`.
"""

from __future__ import annotations

from pathlib import Path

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

#: La couleur suit l'indicateur, jamais son rang dans le filtre.
COULEUR_INDICATEUR = {
    "biomasse": design.S2,          # orange — la pression bois-énergie
    "cuisson_propre": design.S1,    # bleu   — le levier d'action
    "renouvelables": design.S3,     # aqua   — le chiffre à désamorcer
}
COULEUR_FORET = design.S3


# =============================================================================
# 2. « Part des combustibles… » / « Accès à la cuisson propre » / « Renouvelables »
# =============================================================================
def fig_indicateur(tbl: pd.DataFrame, indicateur: str = "biomasse",
                   signaler_rupture: bool = True, hauteur: int = 420) -> go.Figure:
    """Série du filtre **Indicateur**, aire à 10 % d'opacité, extrémité étiquetée.

    Une seule série : pas de légende, le titre la nomme. Quand l'indicateur porte
    une rupture de méthode et que l'option est active, l'année de rupture est
    grisée et annotée — jamais lissée.
    """
    meta = ind.INDICATEURS[indicateur]
    s = ind.serie(tbl, indicateur)
    couleur = COULEUR_INDICATEUR[indicateur]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=s.index, y=s.values, mode="lines", name=meta["libelle"],
        line=dict(color=couleur, width=2),
        fill="tozeroy", fillcolor=_opacite(couleur, 0.10),
        hovertemplate="%{x}<br>%{y:.1f} " + meta["unite"] + "<extra></extra>",
        showlegend=False,
    ))
    design._marqueur_final(fig, s.index[-1], s.iloc[-1], couleur,
                           f"{fr(s.iloc[-1])} {meta['unite']}")

    rupture = meta["rupture"]
    if signaler_rupture and rupture and rupture in s.index:
        fig.add_vrect(x0=rupture - 1, x1=rupture, fillcolor=design.SURFACE_2,
                      opacity=1, layer="below", line_width=0)
        fig.add_annotation(x=rupture - 0.5, y=1, yref="paper", yanchor="top",
                           text="Rupture de méthode", showarrow=False,
                           xanchor="left", xshift=6,
                           font=dict(family=design.F_MONO, size=10, color=design.INK_3))

    fig.update_layout(
        height=hauteur,
        xaxis=dict(dtick=3, range=[int(s.index.min()) - 0.5, int(s.index.max()) + 0.5]),
        yaxis=dict(range=[0, 104], tickvals=[0, 25, 50, 75, 100]),
    )
    design.titre(fig, meta["libelle"], meta["note"])
    design.source(fig, meta["source"])
    return fig


# =============================================================================
# 3. « Érosion continue du couvert forestier »
# =============================================================================
def fig_foret(tbl: pd.DataFrame, hauteur: int = 420) -> go.Figure:
    """Superficie forestière nationale, aire à 10 %, les deux extrémités étiquetées.

    Étiqueter les deux bornes plutôt que chaque point : la perte se lit d'un coup,
    sans encombrer la courbe.
    """
    s = tbl["foret_km2"].dropna()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=s.index, y=s.values, mode="lines", name="Superficie forestière",
        line=dict(color=COULEUR_FORET, width=2),
        fill="tozeroy", fillcolor=_opacite(COULEUR_FORET, 0.10),
        hovertemplate="%{x}<br>%{y:,.0f} km²<extra>Superficie forestière</extra>",
        showlegend=False,
    ))
    # borne de départ : point cerclé et valeur, posés à droite pour ne pas sortir
    design._marqueur_final(fig, s.index[0], s.iloc[0], COULEUR_FORET,
                           f"{fr(s.iloc[0], 0)} km²", position="top right")
    design._marqueur_final(fig, s.index[-1], s.iloc[-1], COULEUR_FORET,
                           f"{fr(s.iloc[-1], 0)} km²")

    bas = float(s.min()) * 0.985
    fig.update_layout(
        height=hauteur,
        xaxis=dict(dtick=6, range=[int(s.index.min()) - 0.5, int(s.index.max()) + 0.5]),
        yaxis=dict(range=[bas, float(s.max()) * 1.01], tickformat=",.0f", ticksuffix=""),
    )
    design.titre(fig, "Érosion continue du couvert forestier",
                 "Superficie forestière nationale, aire remplie à 10 % d'opacité, "
                 "extrémités marquées.")
    design.source(fig, "WDI · AG.LND.FRST.K2, 1990-2021")
    return fig


# =============================================================================
# 4. « Perte forestière par période » — tableau à barres
# =============================================================================
def table_perte_html(perte: pd.DataFrame, avertissement: str | None = None) -> str:
    """Rend la perte par période en tableau, la barre occupant la dernière colonne.

    La barre n'est pas une décoration : elle porte la comparaison, la colonne
    chiffrée porte la valeur exacte. Les deux ensemble évitent au lecteur de
    convertir mentalement des nombres en longueurs.
    """
    d, t = design, design  # raccourcis de lecture
    entetes = ["Période", "Perte", "Rythme", "Part de la perte", "Poids relatif"]
    aligns = ["left", "right", "right", "right", "left"]

    th = "".join(
        f'<th style="text-align:{a};font:400 9.5px {d.F_MONO};letter-spacing:.1em;'
        f'text-transform:uppercase;color:{d.INK_3};padding:0 12px 8px 0;'
        f'border-bottom:1px solid {d.LINE};white-space:nowrap">{h}</th>'
        for h, a in zip(entetes, aligns))

    lignes = []
    for i, r in perte.iterrows():
        # accent sur la ou les périodes les plus lourdes, égalités comprises
        accent = d.SEQ if r["part_barre"] >= 0.999 else "#6da7ec"
        cellule = (f'padding:9px 12px 9px 0;border-bottom:1px solid {d.LINE};'
                   f'color:{d.INK_2};vertical-align:middle')
        num = (f'{cellule};text-align:right;font-family:{d.F_MONO};font-size:12.5px;'
               f'color:{d.INK};font-variant-numeric:tabular-nums')
        barre = (
            f'<div style="display:flex;align-items:center;gap:10px">'
            f'<span style="flex:1;min-width:90px;height:8px;border-radius:1px;'
            f'background:{d.SURFACE_2};display:block">'
            f'<span style="display:block;height:8px;border-radius:1px;'
            f'background:{accent};width:{r["part_barre"] * 100:.1f}%"></span></span>'
            f'<span style="font-family:{d.F_MONO};font-size:11px;color:{d.INK_3};'
            f'min-width:38px;text-align:right">{fr(r["part_barre"] * 100, 0)} %</span></div>')
        lignes.append(
            f'<tr><td style="{cellule};color:{d.INK};font-weight:600">{r["periode"]}</td>'
            f'<td style="{num}">{fr(r["perte_km2"], 0)} km²</td>'
            f'<td style="{num}">{fr(r["rythme_km2_an"])} km²/an</td>'
            f'<td style="{num}">{fr(r["part_perte_totale"])} %</td>'
            f'<td style="{cellule};min-width:190px">{barre}</td></tr>')

    note = ""
    if avertissement:
        note = (f'<div style="margin-top:14px;border-left:2px solid {d.ACCENT};'
                f'background:{d.SURFACE_2};padding:10px 14px;border-radius:0 3px 3px 0;'
                f'font:13px {d.F_TEXTE};color:{d.INK_2}">{avertissement}</div>')

    return (
        f'<div style="background:{d.SURFACE};border:1px solid {d.LINE};'
        f'border-radius:3px;padding:18px">'
        f'<div style="font:600 14.5px {d.F_TITRE};color:{d.INK}">'
        f'Perte forestière par période</div>'
        f'<div style="font:12px {d.F_TEXTE};color:{d.INK_3};margin:3px 0 16px;max-width:72ch">'
        f'Une seule mesure, une seule teinte : la période la plus lourde porte '
        f'l\'accent, les autres reculent. La barre porte la comparaison, '
        f'la colonne chiffrée porte la valeur.</div>'
        f'<table style="width:100%;border-collapse:collapse;font:13px {d.F_TEXTE}">'
        f'<thead><tr>{th}</tr></thead><tbody>{"".join(lignes)}</tbody></table>'
        f'{note}'
        f'<div style="font:9.5px {d.F_MONO};color:{d.INK_3};margin-top:14px;'
        f'padding-top:10px;border-top:1px solid {d.LINE}">'
        f'Calcul : différence de superficie entre bornes de période · WDI</div></div>')


# =============================================================================
# 4 bis. Combustibles et cuisson par milieu : `detail` vient de `kpi.cuisson`
# =============================================================================
def fig_combustibles(detail: dict, hauteur: int = 420) -> go.Figure:
    """C3 : part des ménages par combustible principal, enquêtes 2014 et 2017."""
    series = detail["combustibles"]
    noms = list(series)
    fig = go.Figure()
    for annee, couleur in ((2014, design.SEQUENTIEL[1]), (2017, design.SEQUENTIEL[5])):
        valeurs = [dict(zip(series[n]["y"], series[n]["v"])).get(annee) for n in noms]
        fig.add_trace(go.Bar(
            x=[n.replace(" ", "<br>", 1) for n in noms], y=valeurs, name=str(annee),
            marker=dict(color=couleur),
            text=["" if v is None else fr(v) for v in valeurs], textposition="outside",
            textfont=dict(family=design.F_MONO, size=10, color=design.INK),
            cliponaxis=False,
            hovertemplate="%{x} : %{y:.1f} %<extra>" + str(annee) + "</extra>"))
    fig.update_layout(height=hauteur, barmode="group", bargap=0.3, barcornerradius=4,
                      margin=dict(r=16, b=48), yaxis=dict(ticksuffix=" %", rangemode="tozero"))
    design.titre(fig, "Le bois et le charbon dominent les cuisines",
                 "Combustible principal de cuisson, en % des ménages.")
    design.source(fig, "WDI · SG.COK.WOOD.ZS · CHCO · LPGN · ELEC · STRW")
    return fig


def fig_cuisson_milieu(detail: dict, hauteur: int = 420) -> go.Figure:
    """C2 : accès à la cuisson propre en ville et à la campagne."""
    fig = go.Figure()
    for milieu, nom in (("urbain", "Urbain"), ("rural", "Rural")):
        s = detail["series"][milieu]
        couleur = design.COULEUR_MILIEU[nom]
        fig.add_trace(go.Scatter(
            x=s["y"], y=s["v"], name=nom, mode="lines", line=dict(color=couleur, width=2),
            hovertemplate="%{y:.1f} %<extra>" + nom + "</extra>"))
        design._marqueur_final(fig, s["y"][-1], s["v"][-1], couleur, f"{fr(s['v'][-1])} %")
    fig.update_layout(height=hauteur, hovermode="x unified",
                      yaxis=dict(ticksuffix=" %", rangemode="tozero"))
    design.titre(fig, "La campagne reste presque sans cuisson propre",
                 "Accès à la cuisson propre par milieu de résidence.")
    design.source(fig, "WDI · EG.CFT.ACCS.UR.ZS · .RU.ZS")
    return fig


# =============================================================================
# 5. Utilitaire
# =============================================================================
def _opacite(hexa: str, alpha: float) -> str:
    """Convertit `#rrggbb` en `rgba(...)` — l'aire est un lavis, jamais un aplat."""
    r, v, b = (int(hexa[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{v},{b},{alpha})"

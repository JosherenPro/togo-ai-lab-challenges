"""Axe 01 — Électrification · **3/3 · Visuels**

Jetons du système de design, gabarit Plotly et les trois figures de l'onglet.
Les couleurs sont celles du dashboard HTML : un seul endroit à modifier pour
que le notebook et le tableau de bord restent alignés.

Règles appliquées, identiques à celles du dashboard :

* un seul axe de valeurs, jamais deux échelles verticales ;
* lignes de 2 px, marqueur d'extrémité de 9 px cerclé de fond, étiquetage sélectif ;
* légende dès deux séries, absente à une seule (le titre la nomme) ;
* la couleur suit l'entité, jamais son rang ;
* grille en gris d'un cran, trait plein de 1 px, jamais pointillé.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from .. import socle as dn  # amorce l'environnement avant pandas

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots


# =============================================================================
# 1. Jetons
# =============================================================================
# neutres — biais vert-cyan léger, jamais un gris pur
PAPER, SURFACE, SURFACE_2 = "#F6F8F7", "#FFFFFF", "#F0F4F2"
LINE, LINE_2, GRID = "#DFE6E1", "#C6D0C9", "#EBF0ED"
INK, INK_2, INK_3 = "#0F1A16", "#4A554F", "#66716B"
ACCENT = "#0B4A3F"

# séries catégorielles — ordre fixe ; les trois premiers créneaux passent le
# test de séparation daltonienne sur toutes les paires
S1, S2, S3, S4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
SEQ = "#3987e5"          # teinte séquentielle (magnitude, série unique)

#: Rampe **divergente** — deux teintes opposées, un gris neutre au centre.
#: Sert aux anomalies (écart signé à une référence). Jamais d'arc-en-ciel,
#: jamais de teinte vive au point neutre.
DIVERGENT = ["#1c5cab", "#6da7ec", "#cde2fb", "#EFF1EF", "#F9D8D2", "#E58C82", "#C6362F"]
DIVERGENT_FROID, DIVERGENT_CHAUD = DIVERGENT[1], DIVERGENT[5]

#: Rampe **séquentielle** — une seule teinte, du clair au sombre (magnitude).
SEQUENTIEL = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

# statut — réservé, jamais réaffecté à une série
GOOD, WARN, SERIOUS, CRIT = "#0ca30c", "#fab219", "#ec835a", "#d03b3b"
GRAVITE_COULEUR = {"Acquis": GOOD, "Atteignable": GOOD, "Vigilance": WARN,
                   "Sérieux": SERIOUS, "Critique": CRIT}

# la couleur suit l'entité
COULEUR_MILIEU = {"National": S1, "Urbain": S3, "Rural": S2}

# typographie — mêmes familles que le dashboard, pile de repli lisible
F_TITRE = "Archivo, IBM Plex Sans, Segoe UI, sans-serif"
F_TEXTE = "IBM Plex Sans, Segoe UI, system-ui, sans-serif"
F_MONO = "IBM Plex Mono, Consolas, monospace"

TEMPLATE_NAME = "togo"
AXE_TAUX = dict(range=[0, 104], tickvals=[0, 25, 50, 75, 100], ticksuffix=" %")


# =============================================================================
# 2. Gabarit et utilitaires de mise en page
# =============================================================================
def build_template() -> go.layout.Template:
    """Construit le gabarit Plotly à partir des jetons ci-dessus."""
    axe = dict(
        showgrid=True, gridcolor=GRID, gridwidth=1, griddash="solid",
        zeroline=False, showline=False, ticks="",
        tickfont=dict(family=F_MONO, size=11, color=INK_3),
        title=dict(font=dict(family=F_TEXTE, size=12, color=INK_3)),
        automargin=True,
    )
    return go.layout.Template(layout=dict(
        colorway=[S1, S2, S3, S4],
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=F_TEXTE, size=13, color=INK_2),
        title=dict(font=dict(family=F_TITRE, size=16, color=INK), x=0, xanchor="left",
                   pad=dict(b=14)),
        xaxis=axe, yaxis=axe,
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0,
                    font=dict(family=F_TEXTE, size=12, color=INK_2),
                    bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=SURFACE, bordercolor=INK_3,
                        font=dict(family=F_TEXTE, size=12, color=INK)),
        margin=dict(l=56, r=104, t=116, b=64),
        separators=", ",           # 1 234,5 — convention française
    ))


def apply_theme(default: bool = True) -> str:
    """Enregistre le gabarit et le rend actif. À appeler une fois par notebook."""
    pio.templates[TEMPLATE_NAME] = build_template()
    if default:
        pio.templates.default = TEMPLATE_NAME
    return TEMPLATE_NAME


def pas_divergent(valeur: float, seuil: float) -> int:
    """Indice 0-6 dans `DIVERGENT` pour une valeur signée.

    `seuil` est l'écart à partir duquel une anomalie cesse d'être du bruit :
    en deçà de seuil/3 la case reste neutre, au-delà de 2×seuil elle est pleine.
    """
    if valeur <= -seuil * 2:
        return 0
    if valeur <= -seuil:
        return 1
    if valeur < -seuil / 3:
        return 2
    if valeur <= seuil / 3:
        return 3
    if valeur < seuil:
        return 4
    if valeur < seuil * 2:
        return 5
    return 6


def encre_sur(indice: int) -> str:
    """Blanc sur les deux extrêmes de la rampe, encre ailleurs — jamais à l'œil."""
    return "#FFFFFF" if indice in (0, 6) else INK


def fr(valeur: float, decimales: int = 1) -> str:
    """Formate à la française : espace de milliers, virgule décimale.

    Arrondi **au plus proche, moitié vers le haut** — la convention de lecture
    française. Le format natif de Python arrondit à la moitié paire (0,5085 →
    0,508), ce qui surprend le lecteur et désaligne le notebook du dashboard.
    """
    quantum = Decimal(1).scaleb(-decimales)
    arrondi = Decimal(repr(float(valeur))).quantize(quantum, rounding=ROUND_HALF_UP)
    return f"{arrondi:,.{decimales}f}".replace(",", " ").replace(".", ",")


def titre(fig: go.Figure, titre: str, note: str | None = None) -> go.Figure:
    """Compose titre et note de lecture en un seul bloc.

    La note vit dans `layout.title` plutôt qu'en annotation flottante : elle suit
    ainsi la mise en page à l'export PNG comme à l'affichage.
    """
    texte = titre
    if note:
        texte += (f"<br><span style='font-family:{F_TEXTE};font-size:12.5px;"
                  f"color:{INK_3}'>{note}</span>")
    # position en pixels depuis le haut du conteneur : une figure courte ne doit
    # pas rogner son titre, une figure haute ne doit pas le laisser flotter.
    hauteur = fig.layout.height or 460
    fig.update_layout(title=dict(text=texte, yref="container", yanchor="top",
                                 y=1 - 22 / hauteur))
    return fig


def source(fig: go.Figure, texte: str, y: float = -0.16) -> go.Figure:
    """Pose la ligne de source en pied de figure."""
    fig.add_annotation(text=texte, xref="paper", yref="paper", x=0, y=y,
                       xanchor="left", yanchor="top", showarrow=False,
                       font=dict(family=F_MONO, size=10, color=INK_3), align="left")
    return fig


def _marqueur_final(fig, x, y, couleur, libelle, row=None, col=None,
                    position: str = "middle right"):
    """Point d'extrémité (9 px, anneau en couleur de fond) et son étiquette.

    `position` bascule à « top left » dans les petits multiples, où il n'y a pas
    de marge à droite pour poser le texte.
    """
    opts = dict(row=row, col=col) if row else {}
    texte = f"  {libelle}" if "right" in position else f"{libelle}  "
    fig.add_trace(go.Scatter(
        x=[x], y=[y], mode="markers+text",
        marker=dict(size=9, color=couleur, line=dict(color=SURFACE, width=2)),
        text=[texte], textposition=position,
        textfont=dict(family=F_MONO, size=11, color=INK),
        cliponaxis=False,          # l'étiquette peut déborder dans la marge
        hoverinfo="skip", showlegend=False,
    ), **opts)
    return fig


# =============================================================================
# 3. « La fracture ville – campagne ne se referme pas »
# =============================================================================
def fig_fracture(tbl: pd.DataFrame, milieux=("national", "urbain", "rural"),
                 cible: bool = True, annee_reference: int | None = None,
                 cible_annee: int | None = None, cible_niveau: float | None = None,
                 hauteur: int = 460) -> go.Figure:
    """Taux d'accès par milieu de résidence, avec trajectoire cible optionnelle.

    Le survol est unifié sur l'année : les trois valeurs se lisent d'un coup.
    """
    annee_reference = annee_reference or dn.ANNEE_REFERENCE
    cible_annee = cible_annee or dn.ANNEE_CIBLE
    cible_niveau = dn.NIVEAU_CIBLE if cible_niveau is None else cible_niveau

    fig = go.Figure()
    for milieu in milieux:
        nom = milieu.capitalize()
        couleur = COULEUR_MILIEU[nom]
        s = tbl[f"acces_{milieu}"].dropna()
        fig.add_trace(go.Scatter(
            x=s.index, y=s.values, name=nom, mode="lines",
            line=dict(color=couleur, width=2),
            hovertemplate="%{y:.1f} %<extra>" + nom + "</extra>",
        ))
        _marqueur_final(fig, s.index[-1], s.iloc[-1], couleur, f"{fr(s.iloc[-1])} %")

    if cible:
        niveau = tbl.loc[annee_reference, f"acces_{milieux[0]}"]
        fig.add_trace(go.Scatter(
            x=[annee_reference, cible_annee], y=[niveau, cible_niveau], mode="lines",
            name=f"Cible {cible_annee}", line=dict(color=INK_3, width=1.5, dash="dot"),
            hoverinfo="skip", showlegend=False,
        ))
        fig.add_annotation(x=cible_annee, y=cible_niveau, text=f"  Cible {cible_annee}",
                           showarrow=False, xanchor="left", yanchor="middle",
                           font=dict(family=F_MONO, size=11, color=INK_3))

    borne_droite = cible_annee if cible else int(tbl.index.max())
    fig.update_layout(
        height=hauteur, hovermode="x unified",
        xaxis=dict(dtick=4, range=[int(tbl.index.min()) - 0.5, borne_droite + 0.5]),
        yaxis=AXE_TAUX,
    )
    titre(fig, "La fracture ville – campagne ne se referme pas",
          "Taux d'accès à l'électricité par milieu de résidence. "
          "Survolez pour lire les trois valeurs d'une année.")
    source(fig, "WDI · EG.ELC.ACCS.ZS · .UR.ZS · .RU.ZS")
    return fig


# =============================================================================
# 4. « Écart urbain – rural »
# =============================================================================
def fig_ecart(ecart: pd.Series, hauteur: int = 420) -> go.Figure:
    """Écart urbain − rural en points. Une seule série : pas de légende."""
    fig = go.Figure(go.Bar(
        x=ecart.index, y=ecart.values,
        marker=dict(color=SEQ, line=dict(width=0)),
        hovertemplate="%{x}<br>Écart : %{y:.1f} pts<extra></extra>",
        showlegend=False,
    ))
    # étiquetage sélectif : seule la dernière valeur porte un nombre
    fig.add_annotation(x=ecart.index[-1], y=ecart.iloc[-1], text=f"{fr(ecart.iloc[-1])} pts",
                       showarrow=False, yshift=14, xanchor="center",
                       font=dict(family=F_MONO, size=11, color=INK))
    fig.update_layout(
        height=hauteur, bargap=0.42,
        barcornerradius=4,          # extrémité arrondie côté valeur, carrée à la base
        xaxis=dict(dtick=4),
        yaxis=dict(ticksuffix=" pts", rangemode="tozero"),
        margin=dict(r=56),
    )
    titre(fig, "Écart urbain – rural",
          "Points de pourcentage. Une seule série : pas de légende, le titre la nomme.")
    source(fig, "Calcul : accès urbain − accès rural")
    return fig


# =============================================================================
# 5. « Rythme observé contre rythme requis pour 2030 »
# =============================================================================
def fig_rythme(traj: pd.DataFrame, cible_annee: int | None = None,
               hauteur: int = 470) -> go.Figure:
    """Petits multiples : un cadre par milieu, deux trajectoires par cadre.

    Trois milieux d'échelles proches mais de dynamiques opposées : des cadres
    séparés évitent de faire porter la comparaison à une seule zone encombrée.
    """
    cible_annee = cible_annee or dn.ANNEE_CIBLE
    milieux = list(dict.fromkeys(traj["milieu"]))

    fig = make_subplots(rows=1, cols=len(milieux), shared_yaxes=True,
                        subplot_titles=milieux, horizontal_spacing=0.05)

    for i, milieu in enumerate(milieux, start=1):
        sub = traj[traj["milieu"] == milieu]
        requis = sub[sub["trajectoire"] == "Trajectoire requise"]
        observe = sub[sub["trajectoire"] == "Rythme observé prolongé"]
        couleur = COULEUR_MILIEU[milieu]

        fig.add_trace(go.Scatter(
            x=requis["annee"], y=requis["valeur"], name="Trajectoire requise",
            showlegend=False, mode="lines", line=dict(color=INK_3, width=1.5, dash="dot"),
            hovertemplate="%{x} · requis %{y:.1f} %<extra></extra>"), row=1, col=i)
        fig.add_trace(go.Scatter(
            x=observe["annee"], y=observe["valeur"], name="Rythme observé prolongé",
            showlegend=False, mode="lines", line=dict(color=couleur, width=2),
            hovertemplate="%{x} · projeté %{y:.1f} %<extra></extra>"), row=1, col=i)

        fin = observe.iloc[-1]
        # près du plafond, l'étiquette passe sous le point pour ne pas être rognée
        position = "bottom left" if fin["valeur"] > 90 else "top left"
        _marqueur_final(fig, fin["annee"], fin["valeur"], couleur,
                        f"{fr(fin['valeur'])} %", row=1, col=i, position=position)

    # La légende encode le STYLE de trait, pas l'entité : chaque cadre porte déjà
    # sa couleur et son titre. Des clés neutres évitent de laisser croire que le
    # bleu du National vaut pour les trois cadres.
    for nom, tiret in (("Trajectoire requise", "dot"), ("Rythme observé prolongé", "solid")):
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode="lines", name=nom,
            line=dict(color=INK_3, width=2, dash=tiret),
            hoverinfo="skip", showlegend=True), row=1, col=1)

    fig.update_layout(height=hauteur, hovermode="x unified",
                      margin=dict(r=48, t=132, b=104),
                      legend=dict(y=-0.14, yanchor="top"))
    fig.update_xaxes(dtick=2)
    fig.update_yaxes(range=AXE_TAUX["range"], tickvals=AXE_TAUX["tickvals"],
                     showticklabels=False)
    fig.update_yaxes(showticklabels=True, ticksuffix=" %", col=1)
    for a in fig.layout.annotations[:len(milieux)]:      # titres des cadres
        a.font = dict(family=F_TITRE, size=13, color=INK)
        a.xanchor = "left"
        a.x = a.x - 0.14

    titre(fig, f"Rythme observé contre rythme requis pour {cible_annee}",
          f"Extrapolation linéaire du rythme {dn.FENETRE_RYTHME[0]}-{dn.FENETRE_RYTHME[1]} "
          f"jusqu'en {cible_annee}, comparée à la trajectoire nécessaire "
          f"pour l'accès universel.")
    source(fig, "Calcul sur WDI · projection linéaire, hors effet de programme "
                "(CIZO, PRAVOST, mini-réseaux)", y=-0.32)
    return fig


# =============================================================================
# 5 bis. Fiabilité, voisins, sensibilité : `detail` vient de `kpi.electricite`
# =============================================================================
def fig_coupures(detail: dict, hauteur: int = 420) -> go.Figure:
    """E8 : trois mesures d'unités différentes, donc trois cadres séparés."""
    cadres = (("coupures_par_mois", "Coupures<br>par mois", ""),
              ("entreprises_touchees", "Entreprises<br>touchées", " %"),
              ("ventes_perdues", "Ventes<br>perdues", " %"))
    fig = make_subplots(rows=1, cols=3, horizontal_spacing=0.08)
    for i, (cle, nom, unite) in enumerate(cadres, start=1):
        s = detail[cle]
        fig.add_trace(go.Bar(
            x=[str(a) for a in s["y"]], y=s["v"], marker=dict(color=SEQ),
            text=[fr(v) + unite for v in s["v"]], textposition="outside",
            textfont=dict(family=F_MONO, size=11, color=INK), cliponaxis=False,
            hovertemplate="%{x} · %{y:.1f}" + unite + "<extra>" + nom + "</extra>",
            showlegend=False), row=1, col=i)
        # « category » : sinon Plotly lit un axe continu et gradue 2010, 2015
        fig.update_xaxes(type="category", title_text=nom, row=1, col=i)
    fig.update_layout(height=hauteur, bargap=0.42, barcornerradius=4,
                      margin=dict(l=24, r=24, b=72))
    fig.update_yaxes(showticklabels=False, showgrid=False, rangemode="tozero")
    titre(fig, "Être raccordé ne suffit pas",
          "Coupures déclarées par les entreprises, deux enquêtes.")
    source(fig, "WDI · IC.ELC.OUTG · IC.ELC.OUTG.ZS · IC.FRM.OUTG.ZS")
    return fig


def fig_voisins(detail: dict, hauteur: int = 420) -> go.Figure:
    """E9 : barres horizontales classées, le Togo en évidence."""
    pays = detail["pays"]
    fig = go.Figure(go.Bar(
        x=[p["valeur"] for p in pays], y=[p["pays"] for p in pays], orientation="h",
        marker=dict(color=[S2 if p["iso3"] == "TGO" else LINE_2 for p in pays]),
        text=[f"{fr(p['valeur'])} %" for p in pays], textposition="outside",
        textfont=dict(family=F_MONO, size=11, color=INK), cliponaxis=False,
        hovertemplate="%{y} : %{x:.1f} %<extra></extra>", showlegend=False))
    fig.update_layout(height=hauteur, bargap=0.35, barcornerradius=4,
                      margin=dict(l=104, r=56),
                      xaxis=dict(range=[0, 100], ticksuffix=" %"),
                      yaxis=dict(autorange="reversed", showgrid=False))
    titre(fig, "Le Togo face à ses voisins",
          "Accès à l'électricité en 2022, même année pour les six pays.")
    source(fig, "Banque mondiale (API) · EG.ELC.ACCS.ZS")
    return fig


def fig_sensibilite_rythme(detail: dict, mise_a_jour: dict | None = None,
                           hauteur: int = 420) -> go.Figure:
    """E5 : le facteur d'accélération rural selon l'année de départ.

    Un rythme nul ou négatif n'a pas de facteur : barre vide et mention écrite.
    """
    lignes = [(f"depuis<br>{r['depart']}", r, SEQ) for r in detail["sensibilite"]]
    if mise_a_jour:
        lignes.append((f"à jour<br>{mise_a_jour['depart']}-{mise_a_jour['fin']}",
                       mise_a_jour, S2))
    fig = go.Figure(go.Bar(
        x=[nom for nom, _, _ in lignes],
        y=[r["facteur"] or 0 for _, r, _ in lignes],
        marker=dict(color=[c for _, _, c in lignes]),
        text=[f"×{fr(r['facteur'])}" if r["facteur"] else "recul ou stagnation"
              for _, r, _ in lignes],
        textposition="outside", textfont=dict(family=F_MONO, size=11, color=INK),
        cliponaxis=False, customdata=[[r["rythme"], r["requis"]] for _, r, _ in lignes],
        hovertemplate="%{x}<br>Observé : %{customdata[0]:.2f} pt/an<br>"
                      "Requis : %{customdata[1]:.1f} pt/an<extra></extra>",
        showlegend=False))
    fig.update_layout(height=hauteur, bargap=0.42, barcornerradius=4,
                      margin=dict(r=24, b=48), yaxis=dict(rangemode="tozero", tickprefix="×"))
    titre(fig, "L'effort à fournir dépend de l'année de départ",
          "Accélération rurale nécessaire pour l'accès universel en 2030.")
    source(fig, "Calcul sur WDI · EG.ELC.ACCS.RU.ZS"
                + (" · mise à jour : API Banque mondiale" if mise_a_jour else ""))
    return fig


# =============================================================================
# 6. Rendu des indicateurs-clés et du tableau de rythme
# =============================================================================
def kpi_html(cartes: pd.DataFrame) -> str:
    """Rend les quatre indicateurs-clés en HTML, au format du dashboard."""
    cases = []
    for _, r in cartes.iterrows():
        couleur = GRAVITE_COULEUR.get(r["gravite"], INK_3)
        cases.append(f"""<div style="flex:1;min-width:190px;background:{SURFACE};
             border:1px solid {LINE};border-radius:3px;padding:16px">
          <div style="font:13px {F_TEXTE};color:{INK_2}">{r['libelle']}</div>
          <div style="font:600 30px {F_TITRE};color:{INK};letter-spacing:-.02em;
               margin:8px 0 6px">{r['affichage']}</div>
          <div style="font:11px {F_MONO};color:{INK_3}">
            <span style="display:inline-block;width:6px;height:6px;border-radius:50%;
                  background:{couleur};margin-right:6px"></span>{r['mention']}</div>
        </div>""")
    return (f'<div style="display:flex;gap:16px;flex-wrap:wrap;background:{PAPER};'
            f'padding:16px;border-radius:3px">' + "".join(cases) + "</div>")


def style_rythme(rythme: pd.DataFrame):
    """Met en forme le tableau de rythme : verdict coloré, colonnes lisibles."""
    def couleur_verdict(v):
        return f"color:{GRAVITE_COULEUR.get(v, INK_3)};font-weight:600"

    return (rythme.style
            .map(couleur_verdict, subset=["verdict"])
            .format(precision=2)
            .set_properties(**{"font-family": F_TEXTE, "font-size": "13px"})
            .hide(axis="index"))

"""Axe 04 — Climatologie · **2/2 · Visuels**

Le tableau-carte de chaleur des anomalies, le profil mensuel min/max et les
écarts par station.

Le système de design (jetons, rampe divergente, gabarit Plotly) est défini
**une seule fois**, dans `../electricite/visuels.py`, et chargé ici sous le nom
`design`. Les modules s'appelant tous `visuels`, un `import` classique
renverrait le module courant : le chargement explicite par chemin lève
l'ambiguïté.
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

#: Le froid au bleu, le chaud à l'orange : la teinte suit le sens physique de la
#: mesure, pas son rang dans la légende.
COULEUR_MESURE = {"max": design.S2, "min": design.S1}


# =============================================================================
# 2. Le tableau-carte de chaleur des anomalies
# =============================================================================
def table_anomalies_html(tbl: pd.DataFrame, mesure: str | None = None,
                         valeur: str = "temperature", couleur: str = "anomalie",
                         normalisation: str = "annee", evolution: str = "annuelle",
                         seuil: float | None = None) -> str:
    """Matrice annuelle par station : cases colorées, évolution, variation.

    `valeur` — ce que la case **écrit** : ``"temperature"`` (défaut, la moyenne
    annuelle réelle en °C) ou ``"anomalie"``.

    `couleur` — ce que la case **peint** : ``"anomalie"`` (défaut, échelle
    divergente) ou ``"temperature"`` (échelle séquentielle).

    `normalisation` — la référence de l'anomalie, donc la question posée :

    * ``"annee"`` (défaut) — écart à la moyenne des stations **de cette
      année-là**. Une colonne devient le **profil spatial de l'année** : d'un
      coup d'œil, qui était chaud et qui était frais ;
    * ``"station"`` — écart à la moyenne de la station sur la période. Une ligne
      devient la dynamique propre de la station ;
    * ``"globale"`` — écart à la moyenne générale.

    Le seuil de saturation s'adapte à la référence : entre stations une même
    année la dispersion dépasse 1,8 °C, d'une année à l'autre pour une station
    elle tombe sous 0,3 °C. Un seuil unique écraserait l'une ou saturerait
    l'autre — `ind.seuils_couleur()` le calcule pour chaque mode.

    `evolution` — la courbe de la colonne dédiée : ``"annuelle"`` (défaut, les
    7 moyennes, l'évolution d'une année à l'autre) ou ``"mensuelle"`` (les 84
    relevés bruts). La colonne affiche aussi la **variation moyenne entre
    années**, en °C/an.
    """
    d = design
    annees = tbl.attrs.get("annees", [])
    mesure = mesure or tbl.attrs.get("mesure", "max")
    v_debut, v_fin = tbl.attrs.get("variation_bornes", (annees[0], annees[-1]))
    libelle_mesure = ind.MESURES[mesure]["libelle"].lower()
    cle_serie = "serie_annuelle" if evolution == "annuelle" else "serie_mensuelle"
    if cle_serie not in tbl.columns:
        raise KeyError("Colonne " + cle_serie + " absente : regénérez la table "
                       "avec ind.table_anomalies().")

    seuils = tbl.attrs.get("seuils", {}).get(normalisation, {})
    if seuil is not None:
        seuils = {a: seuil for a in annees}
    if not seuils:
        raise KeyError("Seuils absents : regénérez la table avec ind.table_anomalies().")

    # bornes de la rampe séquentielle, si c'est elle qui peint
    temperatures = [float(r["temp_" + str(a)]) for _, r in tbl.iterrows() for a in annees]
    t_bas, t_haut = min(temperatures), max(temperatures)

    cell = (f'padding:0 10px 0 0;border-bottom:1px solid {d.LINE};'
            f'color:{d.INK_2};vertical-align:middle;height:46px')
    mono = f'font-family:{d.F_MONO};font-size:11px'

    # --- en-tetes
    entetes = ['<th style="text-align:left;padding:0 10px 8px 0;'
               f'border-bottom:1px solid {d.LINE_2};font:400 9.5px {d.F_MONO};'
               f'letter-spacing:.1em;text-transform:uppercase;color:{d.INK_3}">Station</th>']
    entetes += [f'<th style="text-align:center;padding:0 3px 8px;'
                f'border-bottom:1px solid {d.LINE_2};font:400 10px {d.F_MONO};'
                f'color:{d.INK_3}">{a}</th>' for a in annees]
    for titre in ("Évolution · moyenne/an", f"Variation {v_debut} → {v_fin}"):
        entetes.append(f'<th style="text-align:center;padding:0 10px 8px;'
                       f'border-bottom:1px solid {d.LINE_2};font:400 9.5px {d.F_MONO};'
                       f'letter-spacing:.1em;text-transform:uppercase;color:{d.INK_3};'
                       f'white-space:nowrap">{titre}</th>')

    # --- lignes
    lignes = []
    for _, r in tbl.iterrows():
        cases = []
        for a in annees:
            temp = float(r["temp_" + str(a)])
            ano = float(r[f"ano_{normalisation}_{a}"])
            if couleur == "temperature":
                rang = (temp - t_bas) / ((t_haut - t_bas) or 1)
                pas = min(6, max(0, int(rang * 6.999)))
                fond = d.SEQUENTIEL[pas]
                encre = "#FFFFFF" if pas >= 4 else d.INK
                neutre = False
            else:
                pas = d.pas_divergent(ano, seuils[a])
                fond, encre, neutre = d.DIVERGENT[pas], d.encre_sur(pas), pas == 3
            texte = (fr(temp, 1) if valeur == "temperature"
                     else _signe(ano, 1) + fr(abs(ano), 1))
            infobulle = (f'{r["station"]} · {a} : {fr(temp, 2)} °C '
                         f'({_signe(ano, 2)}{fr(abs(ano), 2)} °C vs {_ref_courte(normalisation)})')
            cases.append(
                f'<td style="{cell};padding:3px 2px;text-align:center" title="{infobulle}">'
                f'<div style="background:{fond};border-radius:2px;padding:9px 0;'
                f'{mono};color:{encre};{"opacity:.75" if neutre else ""}">'
                f'{texte}</div></td>')

        pente = float(r["evolution_moyenne"])
        var = float(r["variation"])
        teinte_pente = (d.DIVERGENT_CHAUD if pente > 0.005 else
                        d.DIVERGENT_FROID if pente < -0.005 else d.INK_3)
        teinte_var = (d.DIVERGENT_CHAUD if var > 0.005 else
                      d.DIVERGENT_FROID if var < -0.005 else d.INK_3)
        fleche = "▲" if var > 0.005 else "▼" if var < -0.005 else "■"

        lignes.append(
            '<tr>'
            f'<td style="{cell};white-space:nowrap">'
            f'<span style="color:{d.INK};font-weight:600">{r["station"]}</span>'
            f'<span style="{mono};color:{d.INK_3};margin-left:8px">{r["region"]}</span></td>'
            + "".join(cases) +
            f'<td style="{cell};text-align:center;padding:3px 10px">'
            f'<div style="display:flex;flex-direction:column;align-items:center;gap:1px">'
            f'{_sparkline(r[cle_serie], teinte_pente)}'
            f'<span style="{mono};color:{teinte_pente};font-variant-numeric:tabular-nums">'
            f'{_signe(pente, 2)}{fr(abs(pente), 2)} °C/an</span></div></td>'
            f'<td style="{cell};text-align:right;padding-right:0;white-space:nowrap">'
            f'<span style="color:{teinte_var};font-size:10px;margin-right:6px">{fleche}</span>'
            f'<span style="{mono};font-size:12.5px;color:{d.INK};'
            f'font-variant-numeric:tabular-nums">'
            f'{_signe(var, 2)}{fr(abs(var), 2)} °C</span></td>'
            '</tr>')

    # --- legende, selon ce qui peint
    if couleur == "temperature":
        paliers = "".join(f'<span style="width:30px;height:11px;border-radius:1px;'
                          f'background:{c}"></span>' for c in d.SEQUENTIEL)
        bornes = (f'<span style="{mono};color:{d.INK_3}">{fr(t_bas, 1)} °C</span>{paliers}'
                  f'<span style="{mono};color:{d.INK_3}">{fr(t_haut, 1)} °C</span>')
        explication = ("température moyenne annuelle · une seule teinte, du clair au "
                       "sombre : les lignes ne sont plus comparables entre elles")
    else:
        paliers = "".join(f'<span style="width:30px;height:11px;border-radius:1px;'
                          f'background:{c}"></span>' for c in d.DIVERGENT)
        s_moyen = sum(seuils.values()) / len(seuils)
        bornes = (f'<span style="{mono};color:{d.INK_3}">−{fr(s_moyen * 2, 1)} °C</span>{paliers}'
                  f'<span style="{mono};color:{d.INK_3}">+{fr(s_moyen * 2, 1)} °C</span>')
        explication = _explication(normalisation, annees)

    legende = (f'<div style="display:flex;align-items:center;gap:8px;margin-top:18px;'
               f'flex-wrap:wrap">{bornes}'
               f'<span style="font:12px {d.F_TEXTE};color:{d.INK_3};margin-left:14px">'
               f'{explication}</span></div>')

    quoi = ("Températures moyennes annuelles" if valeur == "temperature"
            else "Anomalies annuelles")
    ecrit = ("la température moyenne de l'année" if valeur == "temperature"
             else "l'anomalie")
    peint = (_peint(normalisation) if couleur == "anomalie"
             else "la température absolue, sur une échelle séquentielle")
    pas_serie = ("les 7 moyennes annuelles" if evolution == "annuelle"
                 else "les 84 relevés mensuels")

    return (
        f'<div style="background:{d.SURFACE};border:1px solid {d.LINE};'
        f'border-radius:3px;padding:18px;overflow-x:auto">'
        f'<div style="font:600 14.5px {d.F_TITRE};color:{d.INK}">'
        f'{quoi} par station · températures {libelle_mesure}</div>'
        f'<div style="font:12px {d.F_TEXTE};color:{d.INK_3};margin:3px 0 18px;max-width:92ch">'
        f'La case écrit {ecrit}, la couleur porte {peint}. '
        f'La colonne Évolution trace {pas_serie} et chiffre la variation moyenne '
        f'entre années ; la colonne Variation donne l&rsquo;écart net entre '
        f'{v_debut} et {v_fin}.</div>'
        f'<table style="width:100%;border-collapse:collapse;font:13px {d.F_TEXTE}">'
        f'<thead><tr>{"".join(entetes)}</tr></thead>'
        f'<tbody>{"".join(lignes)}</tbody></table>'
        f'{legende}'
        f'<div style="font:9.5px {d.F_MONO};color:{d.INK_3};margin-top:16px;'
        f'padding-top:10px;border-top:1px solid {d.LINE}">'
        f'INSEED via opendata.gouv.tg · relevés mensuels {annees[0]}-{annees[-1]}</div></div>')


def _ref_courte(normalisation: str) -> str:
    """Nom court de la référence, pour les infobulles."""
    return {"annee": "la moyenne des stations de l'année",
            "station": "sa propre moyenne",
            "globale": "la moyenne générale"}[normalisation]


def _peint(normalisation: str) -> str:
    """Phrase qui dit ce que la couleur encode, dans le sous-titre."""
    return {
        "annee": ("l'écart à la moyenne des stations de l'année — chaque colonne "
                  "se lit comme le profil spatial de cette année-là"),
        "station": ("l'écart à la moyenne de la station — chaque ligne se lit "
                    "comme la dynamique propre de la station"),
        "globale": "l'écart à la moyenne générale de la matrice",
    }[normalisation]


def _explication(normalisation: str, annees) -> str:
    """Phrase de légende sous l'échelle divergente."""
    return {
        "annee": ("écart à la moyenne des stations de la même année · saturation "
                  "à ±1 écart-type de la colonne"),
        "station": (f"écart à la moyenne {annees[0]}-{annees[-1]} de la station · "
                    "le gris central est l'incertitude d'arrondi de la source"),
        "globale": ("écart à la moyenne générale · saturation à ±1 écart-type "
                    "de l'ensemble"),
    }[normalisation]


def _signe(valeur: float, decimales: int) -> str:
    """« + », « − » ou rien — une valeur qui s'affiche zéro ne porte pas de signe."""
    if round(abs(valeur), decimales) == 0:
        return ""
    return "+" if valeur > 0 else "−"


def _sparkline(valeurs, couleur: str, largeur: int = 118, hauteur: int = 28) -> str:
    """Courbe d'évolution en SVG inline : trait de 1,5 px et point d'arrivée.

    Chaque courbe est cadrée sur **sa propre amplitude** : on lit une forme de
    parcours, jamais un niveau comparable d'une ligne à l'autre. C'est le rôle
    des cases colorées, qui partagent une échelle commune.
    """
    d = design
    n = len(valeurs)
    bas, haut = min(valeurs), max(valeurs)
    etendue = (haut - bas) or 1.0
    marge = 4
    pas = (largeur - 2 * marge) / (n - 1)
    pts = [(marge + i * pas,
            hauteur - marge - (v - bas) / etendue * (hauteur - 2 * marge))
           for i, v in enumerate(valeurs)]
    trace = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    fx, fy = pts[-1]
    return (
        f'<svg width="{largeur}" height="{hauteur}" viewBox="0 0 {largeur} {hauteur}" '
        f'style="display:block;margin:0 auto" role="img" '
        f'aria-label="évolution de la moyenne annuelle">'
        f'<polyline points="{trace}" fill="none" stroke="{couleur}" '
        f'stroke-width="{1.5 if n <= 12 else 1}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="2.6" fill="{couleur}" '
        f'stroke="{d.SURFACE}" stroke-width="1.5"/></svg>')


# =============================================================================
# 3. Profil mensuel — minimales et maximales sur un seul axe
# =============================================================================
def fig_profil_mensuel(profil: pd.DataFrame, station: str, resume: dict | None = None,
                       hauteur: int = 440) -> go.Figure:
    """Profil moyen des 12 mois : maximales, minimales et amplitude entre les deux.

    Les deux mesures partagent l'unité (°C) : elles vivent sur **un seul axe**.
    La bande qui les sépare n'est pas une décoration — c'est l'amplitude
    thermique diurne, la troisième information du graphique, celle qui explique
    pourquoi une station chaude peut être plus vivable qu'une station tempérée.
    """
    d = design
    mois = list(profil.index)          # 1..12 — jamais les initiales : « J », « M »
    fig = go.Figure()                  # et « A » sont ambigus et fusionneraient

    # minimales d'abord : la bande se remplit ensuite jusqu'à cette trace
    fig.add_trace(go.Scatter(
        x=mois, y=profil["min"], name="Minimales", mode="lines",
        line=dict(color=COULEUR_MESURE["min"], width=2),
        customdata=profil[["mois_long"]],
        hovertemplate="%{customdata[0]}<br>Minimale : %{y:.1f} °C<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=mois, y=profil["max"], name="Maximales", mode="lines",
        line=dict(color=COULEUR_MESURE["max"], width=2),
        fill="tonexty", fillcolor=_opacite(d.INK_3, 0.09),
        customdata=profil[["mois_long", "amplitude"]],
        hovertemplate="%{customdata[0]}<br>Maximale : %{y:.1f} °C"
                      "<br>Amplitude : %{customdata[1]:.1f} °C<extra></extra>",
    ))

    for cle, colonne in (("max", "max"), ("min", "min")):
        serie = profil[colonne]
        design._marqueur_final(fig, mois[-1], serie.iloc[-1],
                               COULEUR_MESURE[cle], f"{fr(serie.iloc[-1])} °C")

    # l'amplitude la plus large est annotée : c'est le mois qui porte l'histoire
    imax = int(profil["amplitude"].idxmax())
    ligne = profil.loc[imax]
    fig.add_annotation(
        x=imax, y=(ligne["max"] + ligne["min"]) / 2,
        text=f"amplitude {fr(ligne['amplitude'])} °C", showarrow=False,
        xanchor="left", xshift=8,
        font=dict(family=d.F_MONO, size=10.5, color=d.INK_3), bgcolor=d.SURFACE,
    )

    note = (f"Moyenne mensuelle sur les 7 années disponibles. La bande grise est "
            f"l'amplitude thermique diurne.")
    if resume:
        note = (f"Moyenne mensuelle sur les 7 années disponibles · amplitude moyenne "
                f"{fr(resume['amplitude_moyenne'])} °C, maximale en "
                f"{resume['amplitude_maximale_mois']} ({fr(resume['amplitude_maximale'])} °C).")

    fig.update_layout(
        height=hauteur, hovermode="x unified",
        xaxis=dict(showgrid=False, ticks="", tickmode="array",
                   tickvals=mois, ticktext=list(profil["mois_court"]),
                   range=[0.6, 12.4]),
        yaxis=dict(ticksuffix=" °C"),
        margin=dict(r=110),
    )
    d.titre(fig, f"Profil mensuel · {station}", note)
    d.source(fig, "INSEED · moyenne des 7 années disponibles")
    return fig


# =============================================================================
# 4. Écart entre la dernière et la première année
# =============================================================================
def fig_ecarts(ecarts: pd.DataFrame, mesure: str = "max", hauteur: int | None = None) -> go.Figure:
    """Barres divergentes autour de zéro, triées de la hausse à la baisse.

    Le signe est porté par la teinte **et** par le côté de l'axe : la couleur
    seule ne décide jamais.
    """
    d = design
    n = len(ecarts)
    hauteur = hauteur or (150 + 34 * n)
    ordre = ecarts.sort_values("ecart")           # Plotly empile du bas vers le haut
    couleurs = [d.DIVERGENT_CHAUD if v > 0 else d.DIVERGENT_FROID if v < 0 else d.INK_3
                for v in ordre["ecart"]]
    etendue = max(abs(ordre["ecart"].min()), abs(ordre["ecart"].max())) * 1.35 or 1

    fig = go.Figure(go.Bar(
        y=ordre["station"], x=ordre["ecart"], orientation="h",
        marker=dict(color=couleurs), width=0.5,
        customdata=ordre[["region"]],
        hovertemplate="<b>%{y}</b> · %{customdata[0]}<br>Écart : %{x:+.2f} °C<extra></extra>",
        showlegend=False,
    ))
    for _, r in ordre.iterrows():
        positif = r["ecart"] >= 0
        fig.add_annotation(
            x=r["ecart"], y=r["station"],
            text=f"{_signe(r['ecart'], 2)}{fr(abs(r['ecart']), 2)} °C",
            showarrow=False, xanchor="left" if positif else "right",
            xshift=10 if positif else -10,
            font=dict(family=d.F_MONO, size=11, color=d.INK))

    fig.add_vline(x=0, line=dict(color=d.LINE_2, width=1))
    fig.update_layout(
        height=hauteur, bargap=0.3,
        xaxis=dict(visible=False, range=[-etendue, etendue]),
        yaxis=dict(showgrid=False,
                   tickfont=dict(family=d.F_TEXTE, size=12.5, color=d.INK_2)),
        margin=dict(l=8, r=32, t=116, b=52),
    )
    debut, fin = _bornes(ecarts)
    d.titre(fig, f"Écart {fin} – {debut} par station · températures "
                 f"{ind.MESURES[mesure]['libelle'].lower()}",
            "Barres divergentes autour de zéro : le signe est porté par la teinte "
            "et par le côté de l'axe.")
    d.source(fig, "INSEED · différence des moyennes annuelles")
    return fig


# =============================================================================
# 5. Du sud au nord : gradient, besoin de fraîcheur, soleil
# =============================================================================
def fig_gradient(detail: dict, hauteur: int = 440) -> go.Figure:
    """`detail` : celui du KPI T2. Un point par station, droite de régression."""
    d = design
    pts, reg = detail["stations"], detail["regression"]
    x = [p["latitude"] for p in pts]
    bornes = [min(x), max(x)]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=bornes, y=[reg["ordonnee"] + reg["pente"] * v for v in bornes], mode="lines",
        line=dict(color=d.INK_3, width=1.5, dash="dash"), hoverinfo="skip", showlegend=False,
    ))
    fig.add_trace(go.Scatter(
        x=x, y=[p["tmax"] for p in pts], mode="markers+text",
        text=[p["station"] for p in pts],
        # Sotouboua passe dessous : son étiquette couvrirait celle de Sokodé
        textposition=["bottom center" if p["station"] == "Sotouboua" else "top center"
                      for p in pts],
        textfont=dict(family=d.F_TEXTE, size=11, color=d.INK_2),
        marker=dict(size=10, color=COULEUR_MESURE["max"], line=dict(color=d.SURFACE, width=2)),
        hovertemplate="<b>%{text}</b><br>Latitude : %{x:.2f}°<br>"
                      "Maximale moyenne : %{y:.1f} °C<extra></extra>",
        cliponaxis=False, showlegend=False,
    ))
    fig.update_layout(height=hauteur, xaxis=dict(ticksuffix="° N"),
                      yaxis=dict(ticksuffix=" °C"), margin=dict(r=48, t=116, b=64))
    d.titre(fig, "Du sud au nord · maximales moyennes",
            f"{_signe(reg['pente'], 2)}{fr(abs(reg['pente']), 2)} °C par degré de latitude "
            f"(r = {fr(reg['r'], 2)}). L'altitude joue aussi.")
    d.source(fig, "INSEED · relevés mensuels 2013-2019")
    return fig


def _barres_stations(noms: list, valeurs: list, couleur: str, decimales: int,
                     hauteur: int) -> go.Figure:
    """Une barre par station ; liste donnée du sud au nord, le nord s'affiche en haut."""
    d = design
    fig = go.Figure(go.Bar(
        y=noms, x=valeurs, orientation="h", width=0.6, marker=dict(color=couleur),
        text=[fr(v, decimales) for v in valeurs], textposition="outside", cliponaxis=False,
        textfont=dict(family=d.F_MONO, size=11, color=d.INK),
        hovertemplate="<b>%{y}</b> · %{text}<extra></extra>", showlegend=False,
    ))
    fig.update_layout(
        height=hauteur,
        xaxis=dict(visible=False, range=[0, (max(valeurs) or 1) * 1.15]),
        yaxis=dict(showgrid=False,
                   tickfont=dict(family=d.F_TEXTE, size=12.5, color=d.INK_2)),
        margin=dict(l=8, r=32, t=116, b=52),
    )
    return fig


def fig_besoin_fraicheur(besoin: dict, base: float = 24, hauteur: int = 460) -> go.Figure:
    """`besoin` : résultat de `kpi.climat.besoin_fraicheur()`."""
    noms = sorted(besoin, key=lambda s: besoin[s]["latitude"])
    fig = _barres_stations(noms, [besoin[s]["degres_jours"] for s in noms],
                           COULEUR_MESURE["max"], 0, hauteur)
    design.titre(fig, "Degrés-jours de climatisation par an",
                 f"Base {fr(base, 0)} °C · stations du sud (en bas) au nord (en haut).")
    design.source(fig, "INSEED · relevés mensuels 2013-2019")
    return fig


def fig_solaire(stations: list[dict], hauteur: int = 460) -> go.Figure:
    """`stations` : `detail["stations"]` du KPI T6."""
    ordre = sorted(stations, key=lambda p: p["latitude"])
    fig = _barres_stations([p["station"] for p in ordre], [p["valeur"] for p in ordre],
                           design.S4, 2, hauteur)
    design.titre(fig, "Ensoleillement moyen · kWh/m²/jour",
                 "Stations du sud (en bas) au nord (en haut) ; maille large.")
    design.source(fig, "NASA POWER · ALLSKY_SFC_SW_DWN, climatologie 2001-2025")
    return fig


# =============================================================================
# 6. Utilitaires
# =============================================================================
def _bornes(ecarts: pd.DataFrame) -> tuple[int, int]:
    """Retrouve les années de début et de fin dans les noms de colonnes."""
    annees = sorted(int(c.split("_")[1]) for c in ecarts.columns if c.startswith("moyenne_"))
    return annees[0], annees[-1]


def _opacite(hexa: str, alpha: float) -> str:
    """Convertit `#rrggbb` en `rgba(...)` — la bande est un lavis, jamais un aplat."""
    r, v, b = (int(hexa[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{v},{b},{alpha})"

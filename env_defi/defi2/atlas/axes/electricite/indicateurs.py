"""Axe 01 — Électrification · **2/3 · Indicateurs**

Chaque valeur affichée dans l'onglet sort d'une fonction de ce module.
Aucune constante n'est saisie à la main dans les graphiques ni dans le notebook :
changer `donnees.ANNEE_REFERENCE` ou `donnees.FENETRE_RYTHME` recalcule tout,
y compris les mentions des cartes et les verdicts.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .. import socle as dn  # amorce l'environnement avant pandas

import pandas as pd


# =============================================================================
# 1. Table de travail
# =============================================================================
def build_access_table(df: pd.DataFrame) -> pd.DataFrame:
    """Joint accès et population, puis dérive écart et effectifs par milieu.

    Une ligne par année, uniquement les années où l'accès est disponible.

    `non_raccordes_total` est la **somme des milieux**, pas le taux national
    multiplié par la population totale : les deux diffèrent d'environ
    70 000 personnes, et seule la somme est cohérente avec le reste du tableau.
    """
    acces = dn.wide(df, dn.ACCESS_CODES)
    pop = dn.wide(df, dn.POP_CODES)
    tbl = acces.join(pop, how="left").dropna(subset=list(dn.ACCESS_CODES))

    tbl["ecart_urbain_rural"] = tbl["acces_urbain"] - tbl["acces_rural"]

    for milieu, pop_col in (("urbain", "pop_urbaine"), ("rural", "pop_rurale")):
        tbl[f"raccordes_{milieu}"] = tbl[pop_col] * tbl[f"acces_{milieu}"] / 100
        tbl[f"non_raccordes_{milieu}"] = tbl[pop_col] - tbl[f"raccordes_{milieu}"]

    tbl["raccordes_total"] = tbl["raccordes_urbain"] + tbl["raccordes_rural"]
    tbl["non_raccordes_total"] = tbl["non_raccordes_urbain"] + tbl["non_raccordes_rural"]
    tbl["part_rurale_du_deficit"] = 100 * tbl["non_raccordes_rural"] / tbl["non_raccordes_total"]

    tbl.index.name = "annee"
    return tbl


# =============================================================================
# 2. Briques de calcul
# =============================================================================
def pace_points(tbl: pd.DataFrame, colonne: str, debut: int, fin: int) -> float:
    """Rythme observé, en points de pourcentage par an."""
    return (tbl.loc[fin, colonne] - tbl.loc[debut, colonne]) / (fin - debut)


def pace_people(tbl: pd.DataFrame, milieu: str, debut: int, fin: int) -> float:
    """Rythme observé, en personnes raccordées par an."""
    col = "raccordes_total" if milieu == "national" else f"raccordes_{milieu}"
    return (tbl.loc[fin, col] - tbl.loc[debut, col]) / (fin - debut)


def required_pace_points(niveau: float, annee: int, cible_annee: int,
                         cible_niveau: float) -> float:
    """Rythme requis, en points par an, pour atteindre la cible à l'échéance."""
    return (cible_niveau - niveau) / (cible_annee - annee)


def project_linear(niveau: float, rythme: float, annees: int, plafond: float = 100.0) -> float:
    """Extrapolation linéaire d'un taux, bornée au plafond."""
    return min(niveau + rythme * annees, plafond)


def project_population(tbl: pd.DataFrame, colonne: str, croissance: float,
                       depuis: int, jusqua: int) -> float:
    """Projette une population à taux de croissance annuel constant."""
    return tbl.loc[depuis, colonne] * (1 + croissance / 100) ** (jusqua - depuis)


def verdict(facteur: float) -> str:
    """Traduit le facteur d'accélération en gravité, selon les seuils déclarés."""
    if facteur > dn.SEUIL_CRITIQUE:
        return "Critique"
    if facteur > dn.SEUIL_SERIEUX:
        return "Sérieux"
    return "Atteignable"


# =============================================================================
# 3. Les quatre indicateurs-clés
# =============================================================================
@dataclass(frozen=True)
class Kpi:
    """Contrat d'un indicateur-clé : libellé, valeur, unité, mention, gravité."""

    libelle: str
    valeur: float
    unite: str
    mention: str
    gravite: str

    def format_valeur(self, decimales: int = 1) -> str:
        txt = f"{self.valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")
        return f"{txt} {self.unite}".strip()

    def as_dict(self) -> dict:
        return asdict(self)


def kpi_acces_national(tbl: pd.DataFrame, annee: int | None = None, depuis: int = 2010) -> Kpi:
    annee = annee or dn.ANNEE_REFERENCE
    v = tbl.loc[annee, "acces_national"]
    delta = v - tbl.loc[depuis, "acces_national"]
    return Kpi("Accès national", v, "%",
               f"{delta:+.1f} pts depuis {depuis}".replace(".", ","),
               "Acquis" if delta > 0 else "Vigilance")


def kpi_acces_rural(tbl: pd.DataFrame, annee: int | None = None, fenetre=None) -> Kpi:
    annee = annee or dn.ANNEE_REFERENCE
    debut, fin = fenetre or dn.FENETRE_RYTHME
    rythme = pace_points(tbl, "acces_rural", debut, fin)
    return Kpi("Accès rural", tbl.loc[annee, "acces_rural"], "%",
               f"{rythme:+.1f} pt/an depuis {debut}".replace(".", ","),
               "Critique")


def kpi_acces_urbain(tbl: pd.DataFrame, annee: int | None = None) -> Kpi:
    annee = annee or dn.ANNEE_REFERENCE
    v = tbl.loc[annee, "acces_urbain"]
    return Kpi("Accès urbain", v, "%",
               "saturation atteinte" if v >= dn.SEUIL_SATURATION else "progression en cours",
               "Acquis")


def kpi_ruraux_non_electrifies(tbl: pd.DataFrame, annee: int | None = None) -> Kpi:
    annee = annee or dn.ANNEE_REFERENCE
    part = tbl.loc[annee, "part_rurale_du_deficit"]
    return Kpi("Ruraux non électrifiés", tbl.loc[annee, "non_raccordes_rural"] / 1e6, "M",
               f"{part:.1f} % du déficit national".replace(".", ","),
               "Critique")


def kpi_cards(tbl: pd.DataFrame, annee: int | None = None) -> pd.DataFrame:
    """Les quatre indicateurs-clés de l'onglet, dans l'ordre d'affichage."""
    annee = annee or dn.ANNEE_REFERENCE
    cartes = [
        kpi_acces_national(tbl, annee),
        kpi_acces_rural(tbl, annee),
        kpi_acces_urbain(tbl, annee),
        kpi_ruraux_non_electrifies(tbl, annee),
    ]
    out = pd.DataFrame([k.as_dict() for k in cartes])
    out["affichage"] = [k.format_valeur(2 if k.unite == "M" else 1) for k in cartes]
    return out[["libelle", "affichage", "mention", "gravite", "valeur", "unite"]]


# =============================================================================
# 4. Écart ville – campagne
# =============================================================================
def gap_series(tbl: pd.DataFrame, debut: int | None = None, fin: int | None = None) -> pd.Series:
    """Écart urbain − rural, en points de pourcentage."""
    s = tbl["ecart_urbain_rural"].dropna()
    if debut is not None:
        s = s[s.index >= debut]
    if fin is not None:
        s = s[s.index <= fin]
    return s


def gap_summary(tbl: pd.DataFrame) -> dict:
    """Bornes et maximum de l'écart : de quoi rédiger la phrase de lecture."""
    s = gap_series(tbl)
    return {
        "premiere_annee": int(s.index.min()),
        "ecart_initial": round(float(s.iloc[0]), 1),
        "derniere_annee": int(s.index.max()),
        "ecart_final": round(float(s.iloc[-1]), 1),
        "annee_maximum": int(s.idxmax()),
        "ecart_maximum": round(float(s.max()), 1),
        "multiplication": round(float(s.iloc[-1] / s.iloc[0]), 2),
    }


# =============================================================================
# 5. Rythme observé contre rythme requis pour 2030
# =============================================================================
def rhythm_table(tbl: pd.DataFrame, annee: int | None = None, cible_annee: int | None = None,
                 cible_niveau: float | None = None, fenetre=None) -> pd.DataFrame:
    """Compare, milieu par milieu, le rythme observé au rythme requis.

    Extrapolation linéaire de la fenêtre récente jusqu'à l'échéance, **hors effet
    de programme** (CIZO, PRAVOST, mini-réseaux) — à déclarer avec le tableau.
    """
    annee = annee or dn.ANNEE_REFERENCE
    cible_annee = cible_annee or dn.ANNEE_CIBLE
    cible_niveau = dn.NIVEAU_CIBLE if cible_niveau is None else cible_niveau
    debut, fin = fenetre or dn.FENETRE_RYTHME
    horizon = cible_annee - annee

    lignes = []
    for milieu in dn.MILIEUX:
        col = f"acces_{milieu}"
        niveau = tbl.loc[annee, col]
        observe = pace_points(tbl, col, debut, fin)
        requis = required_pace_points(niveau, annee, cible_annee, cible_niveau)
        facteur = requis / observe if observe > 0 else float("inf")
        lignes.append({
            "milieu": milieu.capitalize(),
            f"acces_{annee}": round(niveau, 1),
            f"rythme_observe_{debut}_{fin}": round(observe, 2),
            f"rythme_requis_{annee}_{cible_annee}": round(requis, 2),
            "facteur_acceleration": round(facteur, 1),
            f"projection_{cible_annee}": round(project_linear(niveau, observe, horizon), 1),
            "verdict": verdict(facteur),
        })
    return pd.DataFrame(lignes)


def rhythm_table_people(df: pd.DataFrame, tbl: pd.DataFrame, annee: int | None = None,
                        cible_annee: int | None = None, fenetre=None) -> pd.DataFrame:
    """Même comparaison, exprimée en personnes à raccorder par an.

    Complément au tableau en points : celui-ci intègre la croissance
    démographique, donc il dimensionne réellement la commande publique.
    """
    annee = annee or dn.ANNEE_REFERENCE
    cible_annee = cible_annee or dn.ANNEE_CIBLE
    debut, fin = fenetre or dn.FENETRE_RYTHME
    horizon = cible_annee - annee
    croissance = dn.wide(df, dn.GROWTH_CODES)
    derniere = int(croissance.dropna(how="all").index.max())

    cibles = {
        "national": ("pop_totale", "croissance_totale", "raccordes_total"),
        "urbain": ("pop_urbaine", "croissance_urbaine", "raccordes_urbain"),
        "rural": ("pop_rurale", "croissance_rurale", "raccordes_rural"),
    }

    lignes = []
    for milieu, (pop_col, taux_col, racc_col) in cibles.items():
        taux = croissance.loc[derniere, taux_col]
        base = int(tbl[pop_col].dropna().index.max())
        pop_cible = project_population(tbl, pop_col, taux, base, cible_annee)
        observe = pace_people(tbl, milieu, debut, fin)
        requis = (pop_cible - tbl.loc[annee, racc_col]) / horizon
        lignes.append({
            "milieu": milieu.capitalize(),
            f"population_{cible_annee}_projetee": round(pop_cible),
            f"rythme_observe_{debut}_{fin}": round(observe),
            f"rythme_requis_{annee}_{cible_annee}": round(requis),
            "facteur_acceleration": round(requis / observe, 1) if observe > 0 else float("inf"),
            "taux_croissance_applique": round(taux, 2),
        })
    return pd.DataFrame(lignes)


def trajectories(tbl: pd.DataFrame, annee: int | None = None, cible_annee: int | None = None,
                 cible_niveau: float | None = None, fenetre=None) -> pd.DataFrame:
    """Trajectoires observée et requise, année par année jusqu'à l'échéance.

    Format long `(annee, milieu, trajectoire, valeur)` : source du graphique 3.
    """
    annee = annee or dn.ANNEE_REFERENCE
    cible_annee = cible_annee or dn.ANNEE_CIBLE
    cible_niveau = dn.NIVEAU_CIBLE if cible_niveau is None else cible_niveau
    debut, fin = fenetre or dn.FENETRE_RYTHME

    lignes = []
    for milieu in dn.MILIEUX:
        col = f"acces_{milieu}"
        niveau = tbl.loc[annee, col]
        observe = pace_points(tbl, col, debut, fin)
        requis = required_pace_points(niveau, annee, cible_annee, cible_niveau)
        for an in range(annee, cible_annee + 1):
            k = an - annee
            lignes.append({"annee": an, "milieu": milieu.capitalize(),
                           "trajectoire": "Rythme observé prolongé",
                           "valeur": project_linear(niveau, observe, k)})
            lignes.append({"annee": an, "milieu": milieu.capitalize(),
                           "trajectoire": "Trajectoire requise",
                           "valeur": min(niveau + requis * k, cible_niveau)})
    return pd.DataFrame(lignes)

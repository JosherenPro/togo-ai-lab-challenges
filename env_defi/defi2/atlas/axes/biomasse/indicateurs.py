"""Axe 02 — Biomasse & forêts · **1/2 · Indicateurs**

Calculs de l'onglet *Biomasse & forêts* : les quatre indicateurs-clés, les trois
séries du filtre **Indicateur**, et la perte forestière par période.

Le chargement et les contrôles de source sont mutualisés avec l'axe 01
(`../electricite/donnees.py`) : un seul lecteur WDI pour tout le projet.
Seuls les codes, les calculs et les figures changent d'un axe à l'autre.

Pourquoi trois indicateurs et pas un seul :

* **Biomasse** (1971-2014) est la mesure directe de la pression bois-énergie,
  la seule à donner la profondeur historique — mais elle s'arrête en 2014 et
  porte une rupture de méthode en 1990 ;
* **Cuisson propre** (2000-2022) est la seule à jour et la seule actionnable —
  son complément à 100 donne les ménages restés à la biomasse solide ;
* **Renouvelables** (1990-2021) est le contresens à désamorcer : 75 % « d'énergie
  renouvelable » se lit comme une avance sur la transition alors que c'est du bois.

Sur les 25 années de chevauchement 1990-2014, biomasse et renouvelables
corrèlent à r = 0,87 avec un rapport constant de 1,67 ± 0,06 : ce sont deux
dénominateurs de la même grandeur physique. `verifier_equivalence()` le recalcule.
"""

from __future__ import annotations

import sys
from pathlib import Path

# le socle de données est un module frère dans ce paquet

from .. import socle as dn  # amorce l'environnement avant pandas

import pandas as pd  # noqa: E402


# =============================================================================
# 1. Codes, fichiers et paramètres
# =============================================================================
BIOMASSE_FILE = dn.DATA_DIR / "03_energies_renouvelables_biomasse.csv"

CODES = {
    "cuisson_propre": "EG.CFT.ACCS.ZS",
    "renouvelables": "EG.FEC.RNEW.ZS",
    "foret_km2": "AG.LND.FRST.K2",
    "foret_pct": "AG.LND.FRST.ZS",
}

#: Découpage du filtre **Indicateur**. Chaque entrée porte sa propre source :
#: la ligne de source suit l'indicateur affiché, elle n'est jamais figée.
INDICATEURS = {
    "biomasse": {
        "libelle": "Part des combustibles renouvelables et déchets",
        "note": "Rupture de série en 1990 : le changement de méthode WDI interdit "
                "de lire 1989 → 1990 comme une baisse réelle.",
        "source": "WDI · combustibles renouvelables et déchets (% énergie totale), 1971-2014",
        "unite": "%",
        "rupture": 1990,
    },
    "cuisson_propre": {
        "libelle": "Accès à la cuisson propre",
        "note": "11,9 % en 2022 : le complément, 88,1 %, cuisine à la biomasse solide.",
        "source": "WDI · EG.CFT.ACCS.ZS, 2000-2022",
        "unite": "%",
        "rupture": None,
    },
    "renouvelables": {
        "libelle": "Part des renouvelables dans l'énergie finale",
        "note": "Un taux élevé qui traduit la dépendance au bois, pas une avance "
                "sur la transition.",
        "source": "WDI · EG.FEC.RNEW.ZS, 1990-2021",
        "unite": "%",
        "rupture": None,
    },
}

#: Filtre **Région** : aucune donnée infranationale n'existe sur ces indicateurs.
#: La valeur est unique et le message est affiché sous la barre de filtres.
REGIONS = ("Toutes",)
MESSAGE_REGION = "Aucune donnée infranationale disponible sur ces indicateurs"

ANNEE_REFERENCE = 2022
FENETRE_RYTHME = dn.FENETRE_RYTHME      # (2019, 2022), la même qu'à l'axe 01
BORNES_PERIODES = (1990, 1995, 2000, 2005, 2010, 2015, 2021)


def verifier_region(region: str = "Toutes") -> str:
    """Valide la valeur du filtre Région et explique pourquoi elle est unique."""
    if region not in REGIONS:
        raise ValueError(
            f"Région « {region} » indisponible. {MESSAGE_REGION} : les jeux 03 et 06 "
            "sont nationaux, seul le jeu 01 (zones protégées) est géolocalisé.")
    return region


# =============================================================================
# 2. Chargement
# =============================================================================
def charger_biomasse(path: Path | None = None) -> pd.Series:
    """Lit `03_energies_renouvelables_biomasse.csv` → série annuelle (% énergie).

    Fichier au format API Banque mondiale : une ligne par année, `value` vide
    pour les années non renseignées (rien après 2014).
    """
    path = path or BIOMASSE_FILE
    df = pd.read_csv(path, encoding="utf-8")
    df["date"] = pd.to_numeric(df["date"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    s = (df.dropna(subset=["date", "value"])
           .set_index(df.dropna(subset=["date", "value"])["date"].astype(int))["value"]
           .sort_index())
    s.index.name = "annee"
    s.name = "biomasse"
    return s


def build_table(df: pd.DataFrame, biomasse: pd.Series | None = None) -> pd.DataFrame:
    """Assemble les quatre séries WDI et la série biomasse en un tableau annuel.

    Index = année, colonnes = `biomasse`, `cuisson_propre`, `renouvelables`,
    `foret_km2`, `foret_pct`, plus `menages_biomasse` (complément à 100).
    """
    tbl = dn.wide(df, CODES)
    tbl = tbl.join(charger_biomasse() if biomasse is None else biomasse, how="outer")
    tbl["menages_biomasse"] = 100 - tbl["cuisson_propre"]
    tbl.index.name = "annee"
    return tbl.sort_index()


def serie(tbl: pd.DataFrame, indicateur: str) -> pd.Series:
    """Série du filtre **Indicateur**, valeurs manquantes retirées."""
    if indicateur not in INDICATEURS:
        raise KeyError(f"Indicateur inconnu : {indicateur}. "
                       f"Choix : {', '.join(INDICATEURS)}")
    return tbl[indicateur].dropna()


# =============================================================================
# 3. Les quatre indicateurs-clés
# =============================================================================
def kpi_menages_biomasse(tbl: pd.DataFrame, annee: int | None = None, fenetre=None) -> dict:
    """Part des ménages cuisinant à la biomasse solide = 100 − cuisson propre."""
    annee = annee or ANNEE_REFERENCE
    debut, fin = fenetre or FENETRE_RYTHME
    rythme = (tbl.loc[fin, "menages_biomasse"] - tbl.loc[debut, "menages_biomasse"]) / (fin - debut)
    return {
        "libelle": "Ménages à la cuisson biomasse",
        "valeur": tbl.loc[annee, "menages_biomasse"],
        "unite": "%",
        "mention": f"{rythme:+.1f} pt/an seulement".replace(".", ",").replace("-", "2212"),
        "gravite": "Critique",
    }


def kpi_renouvelables(tbl: pd.DataFrame) -> dict:
    """Part des renouvelables dans la consommation finale — dernière année connue."""
    s = tbl["renouvelables"].dropna()
    return {
        "libelle": "Part des renouvelables dans l'énergie finale",
        "valeur": s.iloc[-1],
        "unite": "%",
        "mention": f"{int(s.index[-1])} — surtout du bois, pas du solaire",
        "gravite": "Vigilance",
    }


def kpi_foret_restante(tbl: pd.DataFrame) -> dict:
    """Superficie forestière restante et sa part du territoire."""
    s = tbl["foret_km2"].dropna()
    an = int(s.index[-1])
    return {
        "libelle": "Forêt restante",
        "valeur": s.iloc[-1],
        "unite": "km²",
        "mention": f"{tbl.loc[an, 'foret_pct']:.1f} % du territoire en {an}".replace(".", ","),
        "gravite": "Critique",
    }


def kpi_perte_annuelle(tbl: pd.DataFrame) -> dict:
    """Perte forestière annuelle moyenne, et depuis quand la pente ne bouge plus."""
    s = tbl["foret_km2"].dropna()
    moyenne = (s.iloc[0] - s.iloc[-1]) / (s.index[-1] - s.index[0])
    depuis, pente = pente_stable(s)
    return {
        "libelle": "Perte annuelle moyenne",
        "valeur": moyenne,
        "unite": "km²/an",
        "mention": f"{pente:.1f} km²/an constants depuis {depuis}".replace(".", ","),
        "gravite": "Critique",
    }


def kpi_cards(tbl: pd.DataFrame, annee: int | None = None) -> pd.DataFrame:
    """Les quatre indicateurs-clés de l'onglet, dans l'ordre d'affichage."""
    cartes = [kpi_menages_biomasse(tbl, annee), kpi_renouvelables(tbl),
              kpi_foret_restante(tbl), kpi_perte_annuelle(tbl)]
    out = pd.DataFrame(cartes)
    out["affichage"] = [
        f"{c['valeur']:,.1f}".replace(",", " ").replace(".", ",") + " " + c["unite"]
        if c["unite"] == "%" else
        f"{c['valeur']:,.0f}".replace(",", " ") + " " + c["unite"]
        for c in cartes
    ]
    return out[["libelle", "affichage", "mention", "gravite", "valeur", "unite"]]


# =============================================================================
# 4. Forêt : pentes et perte par période
# =============================================================================
def pente_stable(foret: pd.Series) -> tuple[int, float]:
    """Première année à partir de laquelle la perte annuelle ne change plus.

    La série WDI est **interpolée entre les inventaires FAO** : elle ne contient
    que deux pentes distinctes. Le savoir change la lecture de tout le reste.
    """
    pertes = (-foret.diff().dropna()).round(1)
    derniere = pertes.iloc[-1]
    depuis = int(pertes.index[-1])
    for an in reversed(pertes.index):
        if pertes[an] != derniere:
            break
        depuis = int(an)
    return depuis, float(derniere)


def pentes_distinctes(foret: pd.Series) -> pd.DataFrame:
    """Segments de pente constante : bornes, durée, perte annuelle."""
    pertes = (-foret.diff().dropna()).round(1)
    segments, debut, courante = [], int(pertes.index[0]) - 1, pertes.iloc[0]
    for an, v in pertes.items():
        if v != courante:
            segments.append({"debut": debut, "fin": int(an) - 1,
                             "perte_annuelle": float(courante)})
            debut, courante = int(an) - 1, v
    segments.append({"debut": debut, "fin": int(pertes.index[-1]),
                     "perte_annuelle": float(courante)})
    seg = pd.DataFrame(segments)
    seg["duree_ans"] = seg["fin"] - seg["debut"]
    seg["perte_totale"] = (seg["perte_annuelle"] * seg["duree_ans"]).round(1)
    return seg


def perte_par_periode(tbl: pd.DataFrame, bornes=BORNES_PERIODES) -> pd.DataFrame:
    """Perte forestière par période, triée de la plus lourde à la plus légère.

    Colonnes : `periode`, `perte_km2`, `duree_ans`, `rythme_km2_an`,
    `part_perte_totale`, `part_barre` (0-1, pour la colonne de barres).
    """
    foret = tbl["foret_km2"].dropna()
    lignes = []
    for debut, fin in zip(bornes[:-1], bornes[1:]):
        perte = float(foret[debut] - foret[fin])
        duree = fin - debut
        lignes.append({
            "periode": f"{debut} – {fin}",
            "perte_km2": round(perte, 1),
            "duree_ans": duree,
            "rythme_km2_an": round(perte / duree, 1),
        })
    out = pd.DataFrame(lignes)
    total = out["perte_km2"].sum()
    out["part_perte_totale"] = (100 * out["perte_km2"] / total).round(1)
    out["part_barre"] = out["perte_km2"] / out["perte_km2"].max()
    return out.sort_values("perte_km2", ascending=False).reset_index(drop=True)


def resume_foret(tbl: pd.DataFrame) -> dict:
    """Bornes, perte cumulée et rythme : de quoi rédiger la phrase de lecture."""
    s = tbl["foret_km2"].dropna()
    depuis, pente = pente_stable(s)
    return {
        "premiere_annee": int(s.index[0]),
        "superficie_initiale": round(float(s.iloc[0]), 1),
        "derniere_annee": int(s.index[-1]),
        "superficie_finale": round(float(s.iloc[-1]), 1),
        "perte_cumulee": round(float(s.iloc[0] - s.iloc[-1]), 1),
        "perte_relative_pct": round(100 * float(1 - s.iloc[-1] / s.iloc[0]), 1),
        "perte_annuelle_moyenne": round(float(s.iloc[0] - s.iloc[-1]) / (s.index[-1] - s.index[0]), 1),
        "pente_actuelle": pente,
        "pente_stable_depuis": depuis,
    }


# =============================================================================
# 5. Contrôle : biomasse et renouvelables mesurent-elles la même chose ?
# =============================================================================
def verifier_equivalence(tbl: pd.DataFrame) -> dict:
    """Corrélation et rapport entre biomasse et renouvelables sur le chevauchement.

    Un rapport quasi constant prouve que le « renouvelable » togolais est du bois,
    et interdit de lire les 75 % comme une avance sur la transition.
    """
    paire = tbl[["biomasse", "renouvelables"]].dropna()
    rapport = paire["renouvelables"] / paire["biomasse"]
    return {
        "debut": int(paire.index.min()),
        "fin": int(paire.index.max()),
        "points": len(paire),
        "correlation": round(float(paire["biomasse"].corr(paire["renouvelables"])), 3),
        "rapport_moyen": round(float(rapport.mean()), 2),
        "rapport_ecart_type": round(float(rapport.std(ddof=0)), 3),
    }

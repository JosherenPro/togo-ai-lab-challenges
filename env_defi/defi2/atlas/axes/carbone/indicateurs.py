"""Axe 03 — Bilan carbone · **1/2 · Indicateurs**

Calculs de l'onglet *Bilan carbone* : les quatre indicateurs-clés, le classement
sectoriel selon le gaz et l'unité choisis, la composition par gaz, et la
trajectoire carbone de la production d'électricité.

Deux sources, deux natures :

* `05_emissions_GES_secteur_gaz_2018.csv` — **inventaire national**, une seule
  année (2018), 4 secteurs × 3 gaz. C'est une photographie de structure.
* `02_CO2_secteur_energie.csv` — **série longue** WDI, 1960-2023, CO₂ de la
  seule production d'électricité, en Mt CO₂e. C'est une dynamique.

Les deux ne se superposent jamais sur un même graphique : périmètres, unités et
profondeurs temporelles différents.

Le chargement WDI et les contrôles de source sont mutualisés avec l'axe 01
(`../electricite/donnees.py`).
"""

from __future__ import annotations

import sys
from pathlib import Path

# le socle de données est un module frère dans ce paquet

from .. import socle as dn  # amorce l'environnement avant pandas

import pandas as pd  # noqa: E402


# =============================================================================
# 1. Fichiers, libellés et paramètres
# =============================================================================
GES_FILE = dn.DATA_DIR / "05_emissions_GES_secteur_gaz_2018.csv"
CO2_FILE = dn.DATA_DIR / "02_CO2_secteur_energie.csv"

ANNEE_INVENTAIRE = 2018
ANNEE_CO2 = 2022

#: Libellés bruts de la source → clés courtes. Le libellé du fichier contient
#: une coquille (« mnooxydes d'azote ») : on la corrige ici, une fois pour toutes.
SECTEURS_SOURCE = {
    "Energie": "energie",
    "Procédés Industriels et Utilisation des Produits (PIUP)": "piup",
    "Agriculture, Foresterie et autres Affectations des Terres (AFAT)": "afat",
    "Déchets": "dechets",
}
GAZ_SOURCE = {
    "Total": "total",
    "Dioxyde de carbone (CO2)": "co2",
    "Méthane(CH4)": "ch4",
    "mnooxydes d’azote (N2O)": "n2o",     # coquille de la source : « protoxyde »
}

SECTEURS_LIBELLE = {
    "afat": "Agriculture & usage des terres",
    "energie": "Énergie",
    "piup": "Procédés industriels (PIUP)",
    "dechets": "Déchets",
}
SECTEURS_LIBELLE_LONG = {
    "afat": "Agriculture, foresterie et autres affectations des terres (AFAT)",
    "energie": "Énergie",
    "piup": "Procédés industriels et utilisation des produits (PIUP)",
    "dechets": "Déchets",
}

#: Filtre **Type de gaz**.
GAZ = {
    "total": {"libelle": "Tous gaz", "titre": "tous gaz"},
    "co2": {"libelle": "CO₂", "titre": "CO₂ seul"},
    "ch4": {"libelle": "CH₄", "titre": "CH₄ seul"},
    "n2o": {"libelle": "N₂O", "titre": "N₂O seul"},
}
GAZ_COMPOSANTS = ("co2", "ch4", "n2o")

#: Filtre **Unité**. `facteur` s'applique à une valeur en Gg CO₂e.
UNITES = {
    "Gg": {"libelle": "Gg", "suffixe": " Gg", "decimales": 0, "facteur": 1.0},
    "Mt": {"libelle": "Mt CO₂e", "suffixe": " Mt", "decimales": 2, "facteur": 1e-3},
    "hab": {"libelle": "kg / hab.", "suffixe": " kg", "decimales": 1, "facteur": None},
}

MESSAGE_ANNEE = "Inventaire national · une seule année disponible dans le jeu fourni"


#: Pays de la comparaison régionale du CO₂ par habitant.
PAYS = {"TGO": "Togo", "BEN": "Bénin", "BFA": "Burkina Faso",
        "CIV": "Côte d'Ivoire", "GHA": "Ghana", "SEN": "Sénégal"}


# =============================================================================
# 2. Chargement
# =============================================================================
def charger_inventaire(path: Path | None = None) -> pd.DataFrame:
    """Lit l'inventaire 2018 → tableau `secteur × gaz` en Gg CO₂e.

    Index : `afat`, `energie`, `piup`, `dechets` (la ligne « Total » de la source
    est retirée : elle est recalculée, jamais recopiée).
    Colonnes : `co2`, `ch4`, `n2o`, `total`.
    """
    path = path or GES_FILE
    brut = pd.read_csv(path, encoding="utf-8")
    brut["Value"] = pd.to_numeric(brut["Value"], errors="coerce")
    brut["secteur_cle"] = brut["secteur"].map(SECTEURS_SOURCE)
    brut["gaz_cle"] = brut["type"].map(GAZ_SOURCE)

    inconnus = brut[brut["secteur_cle"].isna() & (brut["secteur"] != "Total")]
    if len(inconnus):
        raise ValueError("Secteurs non reconnus : " + ", ".join(inconnus["secteur"].unique()))

    inv = (brut.dropna(subset=["secteur_cle", "gaz_cle"])
               .pivot_table(index="secteur_cle", columns="gaz_cle", values="Value"))
    inv = inv.reindex(index=["afat", "energie", "piup", "dechets"],
                      columns=["co2", "ch4", "n2o", "total"])
    inv.index.name = "secteur"
    inv.columns.name = None
    return inv


def charger_co2_electricite(path: Path | None = None, depuis: int = 1990) -> pd.Series:
    """Lit `02_CO2_secteur_energie.csv` → série annuelle en Mt CO₂e."""
    path = path or CO2_FILE
    brut = pd.read_csv(path, encoding="utf-8")
    brut["date"] = pd.to_numeric(brut["date"], errors="coerce")
    brut["value"] = pd.to_numeric(brut["value"], errors="coerce")
    ok = brut.dropna(subset=["date", "value"])
    s = ok.set_index(ok["date"].astype(int))["value"].sort_index()
    s = s[s.index >= depuis]
    s.index.name = "annee"
    s.name = "co2_electricite"
    return s


def population(df: pd.DataFrame, annee: int = ANNEE_INVENTAIRE) -> float:
    """Population totale de l'année, pour l'unité « kg / hab. »."""
    return float(dn.series(df, dn.POP_CODES["pop_totale"])[annee])


# =============================================================================
# 3. Contrôles de la source
# =============================================================================
def controle_additivite(inv: pd.DataFrame, path: Path | None = None) -> pd.DataFrame:
    """Vérifie que gaz et secteurs somment bien, et retrouve le total publié.

    Le fichier étiquette les trois gaz en « Gg » sans préciser CO₂-équivalent.
    Le contrôle tranche : s'ils somment exactement au total du secteur, c'est
    qu'ils sont **déjà en Gg CO₂e** — sinon l'addition n'aurait aucun sens.
    """
    brut = pd.read_csv(path or GES_FILE, encoding="utf-8")
    brut["Value"] = pd.to_numeric(brut["Value"], errors="coerce")
    total_publie = float(
        brut[(brut["secteur"] == "Total") & (brut["type"] == "Total")]["Value"].iloc[0])

    lignes = [{
        "controle": "Σ des 3 gaz = total du secteur",
        "attendu": round(float(inv["total"].sum()), 2),
        "obtenu": round(float(inv[list(GAZ_COMPOSANTS)].sum().sum()), 2),
    }, {
        "controle": "Σ des 4 secteurs = total publié",
        "attendu": round(total_publie, 2),
        "obtenu": round(float(inv["total"].sum()), 2),
    }]
    out = pd.DataFrame(lignes)
    out["ecart"] = (out["obtenu"] - out["attendu"]).round(4)
    out["verdict"] = out["ecart"].abs().le(0.01).map({True: "Cohérent", False: "Écart"})
    return out


def total_national(inv: pd.DataFrame, gaz: str = "total") -> float:
    """Total national pour un gaz donné, en Gg CO₂e."""
    return float(inv[gaz].sum())


# =============================================================================
# 4. Conversion d'unité
# =============================================================================
def convertir(valeur_gg, unite: str = "Gg", pop: float | None = None):
    """Convertit une valeur en Gg CO₂e vers l'unité du filtre.

    1 Gg = 1 000 t = 10⁶ kg ; 1 Mt = 1 000 Gg.
    """
    if unite not in UNITES:
        raise KeyError(f"Unité inconnue : {unite}. Choix : {', '.join(UNITES)}")
    if unite == "hab":
        if not pop:
            raise ValueError("L'unité « kg / hab. » exige la population de l'année.")
        return valeur_gg * 1e6 / pop
    return valeur_gg * UNITES[unite]["facteur"]


def formater(valeur_gg, unite: str = "Gg", pop: float | None = None) -> str:
    """Valeur convertie et mise en forme française, suffixe d'unité compris.

    Une valeur non nulle ne s'affiche jamais « 0 » : on ajoute des décimales
    jusqu'à ce qu'un chiffre significatif apparaisse (0,27 Gg de N₂O pour les
    déchets, pas « 0 Gg »).
    """
    meta = UNITES[unite]
    v = convertir(valeur_gg, unite, pop)
    decimales = meta["decimales"]
    while v > 0 and round(v, decimales) == 0 and decimales < 4:
        decimales += 1
    txt = f"{v:,.{decimales}f}".replace(",", " ").replace(".", ",")
    return txt + meta["suffixe"]


# =============================================================================
# 5. Les quatre indicateurs-clés
# =============================================================================
def kpi_total(inv: pd.DataFrame, unite: str = "Gg", pop: float | None = None) -> dict:
    return {
        "libelle": f"Émissions directes totales · {ANNEE_INVENTAIRE}",
        "affichage": formater(total_national(inv), unite, pop),
        "mention": "inventaire national BUR2",
        "gravite": "Sérieux",
    }


def kpi_part_afat(inv: pd.DataFrame) -> dict:
    part = 100 * inv.loc["afat", "total"] / total_national(inv)
    return {
        "libelle": "Part du secteur AFAT",
        "affichage": f"{part:.1f} %".replace(".", ","),
        "mention": "agriculture, forêts, usage des terres",
        "gravite": "Critique",
    }


def kpi_energie(inv: pd.DataFrame, unite: str = "Gg", pop: float | None = None) -> dict:
    part = 100 * inv.loc["energie", "total"] / total_national(inv)
    return {
        "libelle": "Secteur énergie",
        "affichage": formater(inv.loc["energie", "total"], unite, pop),
        "mention": f"{part:.1f} % du total national".replace(".", ","),
        "gravite": "Vigilance",
    }


def kpi_co2_electricite(co2: pd.Series) -> dict:
    ratio = co2.iloc[-1] / co2.iloc[0]
    return {
        "libelle": f"CO₂ production d'électricité · {int(co2.index[-1])}",
        "affichage": f"{co2.iloc[-1]:.3f} Mt".replace(".", ","),
        "mention": f"×{ratio:.1f} depuis {int(co2.index[0])}".replace(".", ","),
        "gravite": "Sérieux",
    }


def kpi_cards(inv: pd.DataFrame, co2: pd.Series, unite: str = "Gg",
              pop: float | None = None) -> pd.DataFrame:
    """Les quatre indicateurs-clés de l'onglet, dans l'ordre d'affichage.

    Les deux premiers suivent le filtre **Unité** ; le dernier n'en dépend pas,
    il vient d'une autre source et reste en Mt CO₂e.
    """
    return pd.DataFrame([
        kpi_total(inv, unite, pop),
        kpi_part_afat(inv),
        kpi_energie(inv, unite, pop),
        kpi_co2_electricite(co2),
    ])[["libelle", "affichage", "mention", "gravite"]]


# =============================================================================
# 6. Classement sectoriel et composition
# =============================================================================
def emissions_par_secteur(inv: pd.DataFrame, gaz: str = "total", unite: str = "Gg",
                          pop: float | None = None) -> pd.DataFrame:
    """Classement décroissant des secteurs pour le gaz choisi.

    Les secteurs à zéro sont retirés : afficher une barre vide n'apprend rien
    (PIUP n'émet aucun N₂O dans l'inventaire).
    """
    if gaz not in GAZ:
        raise KeyError(f"Gaz inconnu : {gaz}. Choix : {', '.join(GAZ)}")
    total = total_national(inv, gaz)
    out = (pd.DataFrame({
        "secteur": [SECTEURS_LIBELLE[k] for k in inv.index],
        "secteur_long": [SECTEURS_LIBELLE_LONG[k] for k in inv.index],
        "valeur_gg": inv[gaz].to_numpy(),
    })
        .query("valeur_gg > 0")
        .sort_values("valeur_gg", ascending=False)
        .reset_index(drop=True))
    out["valeur"] = [convertir(v, unite, pop) for v in out["valeur_gg"]]
    out["affichage"] = [formater(v, unite, pop) for v in out["valeur_gg"]]
    out["part_pct"] = (100 * out["valeur_gg"] / total).round(2)
    out["part_affichage"] = [
        ("< 0,1" if p < 0.1 else f"{p:.1f}".replace(".", ",")) + " %" for p in out["part_pct"]]
    return out


def composition_par_gaz(inv: pd.DataFrame) -> pd.DataFrame:
    """Part de chaque gaz dans chaque secteur, en % et en Gg, ordre du total."""
    ordre = inv["total"].sort_values(ascending=False).index
    lignes = []
    for cle in ordre:
        total = inv.loc[cle, "total"]
        for gaz in GAZ_COMPOSANTS:
            valeur = inv.loc[cle, gaz]
            lignes.append({
                "secteur": SECTEURS_LIBELLE[cle],
                "secteur_cle": cle,
                "gaz": GAZ[gaz]["libelle"],
                "gaz_cle": gaz,
                "valeur_gg": float(valeur),
                "part_pct": round(100 * float(valeur) / total, 2),
                "total_secteur_gg": float(total),
            })
    return pd.DataFrame(lignes)


# =============================================================================
# 7. Trajectoire carbone de la production d'électricité
# =============================================================================
def resume_co2_electricite(co2: pd.Series) -> dict:
    """Bornes, pic et multiplication : de quoi rédiger la phrase de lecture."""
    return {
        "premiere_annee": int(co2.index[0]),
        "valeur_initiale": round(float(co2.iloc[0]), 4),
        "derniere_annee": int(co2.index[-1]),
        "valeur_finale": round(float(co2.iloc[-1]), 4),
        "multiplication": round(float(co2.iloc[-1] / co2.iloc[0]), 1),
        "annee_pic": int(co2.idxmax()),
        "valeur_pic": round(float(co2.max()), 4),
        "annees_manquantes": [a for a in range(int(co2.index[0]), int(co2.index[-1]) + 1)
                              if a not in co2.index],
    }

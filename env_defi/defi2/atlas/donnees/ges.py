"""Inventaire national des gaz à effet de serre, 2018 — secteur × type de gaz.

Le fichier étiquette les trois gaz en « Gg », sans préciser s'il s'agit de
tonnes de gaz ou de tonnes d'équivalent CO₂. La différence est décisive : le
méthane pèse 28 fois plus que le CO₂ à masse égale.

`controle_additivite()` tranche l'ambiguïté sans documentation extérieure. Si
les trois gaz somment exactement au total de leur secteur, c'est que les trois
sont déjà dans la même unité — donc en **Gg CO₂-équivalent**. Le contrôle est
exécuté au chargement : un jeu qui ne le passerait pas ne doit pas être servi.

Une coquille de la source est corrigée ici, une fois : « mnooxydes d'azote »
pour « protoxyde d'azote ».
"""

from __future__ import annotations

import pandas as pd

from . import source

ANNEE = 2018

#: Libellés bruts de la source → clés courtes du tableau de bord.
SECTEURS = {
    "Agriculture, Foresterie et autres Affectations des Terres (AFAT)": "AFAT",
    "Energie": "Énergie",
    "Procédés Industriels et Utilisation des Produits (PIUP)": "PIUP",
    "Déchets": "Déchets",
}
GAZ = {
    "Total": "Total",
    "Dioxyde de carbone (CO2)": "CO2",
    "Méthane(CH4)": "CH4",
    "mnooxydes d’azote (N2O)": "N2O",     # coquille de la source
}

#: Noms longs, pour les axes et les infobulles.
SECTEURS_LONGS = {
    "AFAT": "Agriculture & usage des terres",
    "Énergie": "Énergie",
    "PIUP": "Procédés industriels (PIUP)",
    "Déchets": "Déchets",
}

#: Tolérance du contrôle d'additivité, en Gg. La source publie deux décimales :
#: un écart d'arrondi de cet ordre est normal, au-delà l'unité est en cause.
TOLERANCE_GG = 0.05


def charger() -> pd.DataFrame:
    """Inventaire pivoté en `secteur × gaz`, secteur « Total » exclu."""
    df = pd.read_csv(source.FICHIERS["ges"])
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
    df = df[df["secteur"] != "Total"].copy()
    df["secteur"] = df["secteur"].map(SECTEURS)
    df["gaz"] = df["type"].map(GAZ)
    return (df.pivot_table(index="secteur", columns="gaz", values="Value", aggfunc="sum")
            .reindex(index=list(SECTEURS.values()), columns=["Total", "CO2", "CH4", "N2O"]))


def controle_additivite(inventaire: pd.DataFrame) -> pd.Series:
    """Écart entre la somme des trois gaz et le total déclaré, par secteur.

    Proche de zéro partout ⇒ les valeurs sont déjà en Gg CO₂-équivalent.
    """
    return (inventaire[["CO2", "CH4", "N2O"]].sum(axis=1) - inventaire["Total"]).round(3)


def construire() -> dict:
    """Le bloc `ges` du tableau de bord."""
    inventaire = charger()
    ecarts = controle_additivite(inventaire)
    if ecarts.abs().max() > TOLERANCE_GG:
        raise ValueError(
            "Les gaz ne somment pas au total de leur secteur "
            f"(écart max {ecarts.abs().max():.3f} Gg) : l'unité du fichier est "
            "ambiguë, les valeurs ne peuvent pas être additionnées telles quelles.")
    return {
        "annee": ANNEE,
        "unite": "Gg CO₂e",
        "secteurs": {
            secteur: {gaz: round(float(inventaire.loc[secteur, gaz]), 2)
                      for gaz in ("Total", "CO2", "CH4", "N2O")}
            for secteur in inventaire.index
        },
        "longs": SECTEURS_LONGS,
        "total": round(float(inventaire["Total"].sum()), 2),
    }

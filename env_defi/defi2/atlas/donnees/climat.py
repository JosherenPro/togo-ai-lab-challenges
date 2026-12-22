"""Températures des dix stations — annuel, profil mensuel, série mensuelle.

Le fichier `04_temperatures_togo.csv` donne un relevé par (ville, mois, année),
en degrés **entiers** : la source arrondit. Trois structures en sont tirées, et
elles répondent à trois questions différentes :

* `max` / `min` — moyenne annuelle par station, pour comparer les stations
  entre elles une année donnée ;
* `monthly` — profil d'une année type, moyenne des sept années par mois, pour
  lire la saisonnalité ;
* `mensuel` — la série brute mois par mois, 84 points, pour montrer l'évolution
  saisonnalité comprise.

Aucune n'est dérivable des autres : moyenner des moyennes ne redonne pas la
série, et la série ne donne pas le profil type.
"""

from __future__ import annotations

import re

import pandas as pd

from . import source

#: Ce qui distingue une maximale d'une minimale dans la colonne `libellés`.
MOTIFS = {"max": "maximales", "min": "minimales"}


#: La colonne `Date` n'est pas une date mais un code de période : « 2013M1 »
#: pour janvier 2013. `pd.to_datetime` le refuse, il faut le décomposer.
_PERIODE = re.compile(r"^\s*(\d{4})M(\d{1,2})\s*$")


def charger() -> pd.DataFrame:
    """Relevés bruts, période décomposée en année et mois."""
    df = pd.read_csv(source.FICHIERS["temperatures"])
    periode = df["Date"].astype(str).str.extract(_PERIODE)
    df["annee"] = pd.to_numeric(periode[0], errors="coerce")
    df["mois"] = pd.to_numeric(periode[1], errors="coerce")
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
    df = df.dropna(subset=["annee", "mois", "Value"]).copy()
    df["annee"] = df["annee"].astype(int)
    df["mois"] = df["mois"].astype(int)
    if df.empty:
        raise ValueError("Aucun relevé de température lisible : le format de la "
                         "colonne `Date` a changé (attendu : « 2013M1 »).")
    return df


def _mesure(df: pd.DataFrame, cle: str) -> pd.DataFrame:
    return df[df["libellés"].str.contains(MOTIFS[cle], case=False, na=False)]


def construire() -> dict:
    """Le bloc `temps` du tableau de bord."""
    df = charger()
    villes = sorted(df["villes"].unique())
    annees = sorted(df["annee"].unique())

    annuel, profil, brut = {}, {}, {}
    for cle in MOTIFS:
        d = _mesure(df, cle)

        # moyenne annuelle, station par station
        pivot = (d.pivot_table(index="villes", columns="annee",
                               values="Value", aggfunc="mean")
                 .round(2).reindex(index=villes, columns=annees))
        annuel[cle] = {v: [float(x) for x in pivot.loc[v]] for v in villes}

        # profil d'une année type : moyenne des sept années, mois par mois
        mois = (d.pivot_table(index="villes", columns="mois",
                              values="Value", aggfunc="mean")
                .round(2).reindex(index=villes, columns=range(1, 13)))
        profil[cle] = {v: [float(x) for x in mois.loc[v]] for v in villes}

        # série brute, dans l'ordre chronologique
        serie = (d.pivot_table(index=["annee", "mois"], columns="villes",
                               values="Value", aggfunc="mean")
                 .sort_index().reindex(columns=villes))
        brut[cle] = {v: [float(x) for x in serie[v]] for v in villes}

    calendrier = (df[["annee", "mois"]].drop_duplicates()
                  .sort_values(["annee", "mois"]))
    return {
        "cities": villes,
        "years": [str(a) for a in annees],
        "max": annuel["max"],
        "min": annuel["min"],
        "monthly": {"max": profil["max"], "min": profil["min"]},
        "mensuel": {"max": brut["max"], "min": brut["min"]},
        "mois": [[int(a), int(m)] for a, m in calendrier.itertuples(index=False)],
    }

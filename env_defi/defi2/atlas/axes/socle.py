"""Socle de données des axes — amorçage, constantes, chargement WDI.

Repris tel quel de `notebooks/electricite/donnees.py`, renommé pour ne pas
entrer en collision avec le paquet `donnees` de l'application, qui sert le
tableau de bord et n'a pas le même rôle.

Origine : Axe 01 — Électrification · **1/3 · Données**

Amorçage de l'environnement, constantes du projet, chargement et contrôle
de la source WDI.

Le fichier `06_indicateurs_multi_sectoriels.csv` a deux pièges :

1. une ligne HXL (`#country+name`, `#date+year`, …) juste après l'en-tête ;
2. des lignes dupliquées **pour certains codes seulement** — `EG.ELC.ACCS.ZS`
   apparaît trois fois par année, `SP.POP.TOTL` et `SP.URB.TOTL` deux fois,
   `SP.RUR.TOTL` une seule. Agréger sans dédoublonner double la population
   urbaine et pas la rurale : tout ratio ville/campagne devient faux.
"""

from __future__ import annotations

# =============================================================================
# 0. Amorçage — doit précéder l'import de pandas
# =============================================================================
# Cette machine mélange numpy 2.5.1 et des modules compilés pour numpy 1.x
# (`numexpr`, `bottleneck`, `matplotlib`). Ce sont des dépendances optionnelles :
# les rendre introuvables évite une trace `_ARRAY_API not found` dans chaque
# cellule, sans rien changer à l'exactitude des calculs. Tous les graphiques
# passent par Plotly.
#
# Correctif durable, à passer une fois dans le terminal :
#     pip install --upgrade --force-reinstall numexpr bottleneck matplotlib
import sys
import warnings

MODULES_NEUTRALISES = ("numexpr", "bottleneck", "matplotlib")


def amorcer(modules=MODULES_NEUTRALISES, verbeux: bool = False) -> list[str]:
    """Rend `modules` introuvables s'ils ne sont pas déjà chargés, et filtre le bruit."""
    touches = [nom for nom in modules if nom not in sys.modules]
    for nom in touches:
        sys.modules[nom] = None  # `import nom` lèvera un ImportError propre
    for motif in (".*numexpr.*", ".*bottleneck.*"):
        warnings.filterwarnings("ignore", message=motif)
    warnings.filterwarnings("ignore", category=UserWarning, module="pandas")
    warnings.filterwarnings("ignore", category=DeprecationWarning, module="plotly")
    if verbeux and touches:
        print("Accélérateurs optionnels neutralisés :", ", ".join(touches),
              "· calculs inchangés, graphiques en Plotly")
    return touches


amorcer()

from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402


# =============================================================================
# 1. Chemins
# =============================================================================
MODULE_DIR = Path(__file__).resolve().parent          # notebooks/electricite


def _trouver_racine(depart: Path = MODULE_DIR) -> Path:
    """Remonte jusqu'au dossier contenant les données.

    Dans l'application, elles sont dans `app/donnees/opendata_togo/`. Le
    parcours reste en place pour que le module tourne aussi hors de
    l'application, sans configuration.
    """
    for candidat in (depart, *depart.parents):
        for relatif in ("donnees/opendata_togo", "opendata_togo"):
            if (candidat / relatif).is_dir():
                return candidat / relatif
    raise FileNotFoundError(
        "Dossier de données introuvable en remontant depuis " + str(depart))


DATA_DIR = _trouver_racine()
PROJECT_DIR = DATA_DIR.parent

WDI_FILE = DATA_DIR / "06_indicateurs_multi_sectoriels.csv"


# =============================================================================
# 2. Codes WDI de l'axe 01
# =============================================================================
# Ce sont les SEULES séries d'électrification exploitables du jeu : tous les
# autres indicateurs (`IC.ELC.*`, `IC.ELEC.*`) comptent 2 à 4 points, issus
# d'enquêtes ponctuelles, et ne permettent aucune tendance.
ACCESS_CODES = {
    "acces_national": "EG.ELC.ACCS.ZS",
    "acces_urbain": "EG.ELC.ACCS.UR.ZS",
    "acces_rural": "EG.ELC.ACCS.RU.ZS",
}

POP_CODES = {
    "pop_totale": "SP.POP.TOTL",
    "pop_urbaine": "SP.URB.TOTL",
    "pop_rurale": "SP.RUR.TOTL",
}

GROWTH_CODES = {
    "croissance_totale": "SP.POP.GROW",
    "croissance_rurale": "SP.RUR.TOTL.ZG",
    "croissance_urbaine": "SP.URB.GROW",
}

TOUS_CODES = {**ACCESS_CODES, **POP_CODES}


# =============================================================================
# 3. Paramètres d'analyse
# =============================================================================
ANNEE_REFERENCE = 2022         # dernière année d'accès disponible
ANNEE_CIBLE = 2030             # cible du défi : accès universel (ODD 7.1)
NIVEAU_CIBLE = 100.0           # %
FENETRE_RYTHME = (2019, 2022)  # fenêtre de mesure du rythme récent
SEUIL_SATURATION = 95.0        # au-delà, on parle de saturation, pas de progrès

# Seuils de verdict sur le facteur d'accélération requis. Documentés ici pour
# que la sévérité affichée soit un calcul, pas une opinion.
SEUIL_CRITIQUE = 5.0
SEUIL_SERIEUX = 2.0

MILIEUX = ("national", "urbain", "rural")


# =============================================================================
# 4. Chargement
# =============================================================================
def load_wdi_raw(path: Path | None = None) -> pd.DataFrame:
    """Lit le CSV WDI brut, **sans** dédoublonner. Sert à auditer la source."""
    path = path or WDI_FILE
    df = pd.read_csv(path, dtype=str, encoding="utf-8")
    df = df[df["Country ISO3"] == "TGO"]        # retire la ligne HXL et tout hors-Togo
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce").astype("Int64")
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
    return df.dropna(subset=["Year"]).reset_index(drop=True)


def load_wdi(path: Path | None = None) -> pd.DataFrame:
    """Lit le CSV WDI et dédoublonne sur la clé `(Indicator Code, Year)`."""
    raw = load_wdi_raw(path)
    return (raw.drop_duplicates(subset=["Indicator Code", "Year"], keep="first")
               .reset_index(drop=True))


# =============================================================================
# 5. Contrôles de la source
# =============================================================================
def audit_duplicates(raw: pd.DataFrame, codes: dict[str, str] | None = None) -> pd.DataFrame:
    """Compte lignes brutes contre années uniques, code par code.

    C'est le tableau de preuve qui justifie l'étape de dédoublonnage.
    """
    codes = codes or TOUS_CODES
    lignes = []
    for nom, code in codes.items():
        sub = raw[raw["Indicator Code"] == code].dropna(subset=["Value"])
        annees = sub["Year"].nunique()
        lignes.append({
            "indicateur": nom,
            "code": code,
            "lignes_brutes": len(sub),
            "annees_uniques": annees,
            "doublons": len(sub) - annees,
            "facteur": round(len(sub) / annees, 2) if annees else float("nan"),
        })
    return pd.DataFrame(lignes)


def coverage(df: pd.DataFrame, codes: dict[str, str] | None = None) -> pd.DataFrame:
    """Couverture temporelle de chaque code : bornes, points, années manquantes."""
    codes = codes or TOUS_CODES
    lignes = []
    for nom, code in codes.items():
        s = series(df, code)
        attendu = set(range(int(s.index.min()), int(s.index.max()) + 1))
        manquantes = sorted(attendu - set(s.index))
        lignes.append({
            "indicateur": nom,
            "code": code,
            "debut": int(s.index.min()),
            "fin": int(s.index.max()),
            "points": len(s),
            "annees_manquantes": len(manquantes),
            "detail": ", ".join(map(str, manquantes)) if manquantes else "—",
        })
    return pd.DataFrame(lignes)


# =============================================================================
# 6. Extraction
# =============================================================================
def series(df: pd.DataFrame, code: str, name: str | None = None) -> pd.Series:
    """Extrait une série annuelle indexée par année, valeurs manquantes retirées."""
    sub = df.loc[df["Indicator Code"] == code, ["Year", "Value"]].dropna(subset=["Value"])
    if sub.empty:
        raise KeyError(f"Indicateur absent ou entièrement vide : {code}")
    s = sub.set_index("Year")["Value"].sort_index()
    s.index = s.index.astype(int)
    s.name = name or code
    return s


def wide(df: pd.DataFrame, codes: dict[str, str]) -> pd.DataFrame:
    """Assemble plusieurs codes en un tableau année × indicateurs."""
    return pd.concat([series(df, code, nom) for nom, code in codes.items()], axis=1)

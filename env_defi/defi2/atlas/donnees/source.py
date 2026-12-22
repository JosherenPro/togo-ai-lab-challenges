"""Lecture des fichiers de `opendata_togo/` — amorçage, chemins, WDI.

Le fichier `06_indicateurs_multi_sectoriels.csv` a deux pièges, et les deux
faussent silencieusement les résultats si on les ignore :

1. une **ligne HXL** (`#country+name`, `#date+year`, …) juste après l'en-tête,
   qui transforme toute la colonne `Year` en texte ;
2. des lignes **dupliquées pour certains codes seulement** — `EG.ELC.ACCS.ZS`
   apparaît trois fois par année, `SP.POP.TOTL` deux fois, `SP.RUR.TOTL` une
   seule. Agréger sans dédoublonner double la population urbaine et pas la
   rurale : tout ratio ville / campagne devient faux.

`serie()` dédoublonne systématiquement sur (année, code) avant de renvoyer quoi
que ce soit.
"""

from __future__ import annotations

# =============================================================================
# 0. Amorçage — doit précéder l'import de pandas
# =============================================================================
# Cette machine mélange numpy 2.x et des modules compilés pour numpy 1.x
# (`numexpr`, `bottleneck`). Ce sont des dépendances optionnelles de pandas :
# les rendre introuvables évite une trace `_ARRAY_API not found` à chaque
# démarrage du serveur, sans rien changer aux calculs.
#
# Correctif durable, à passer une fois dans le terminal :
#     pip install --upgrade --force-reinstall numexpr bottleneck
import sys
import warnings

for _optionnel in ("numexpr", "bottleneck"):
    if _optionnel not in sys.modules:
        sys.modules[_optionnel] = None  # `import` lèvera un ImportError propre
warnings.filterwarnings("ignore", message=".*numexpr.*")
warnings.filterwarnings("ignore", message=".*bottleneck.*")

from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402


# =============================================================================
# 1. Chemins
# =============================================================================
def _trouver_donnees(depart: Path) -> Path:
    """Localise le dossier des CSV.

    Il est livré avec l'application, dans `app/donnees/opendata_togo/` : elle est
    autonome, rien à chercher ailleurs. Le parcours vers le haut reste en place
    pour qu'un dépôt qui garderait les données à la racine fonctionne aussi.
    """
    for candidat in (depart, *depart.parents):
        for relatif in ("opendata_togo", "donnees/opendata_togo"):
            if (candidat / relatif).is_dir():
                return candidat / relatif
    raise FileNotFoundError(
        "Dossier de données introuvable en remontant depuis " + str(depart))


DATA_DIR = _trouver_donnees(Path(__file__).resolve().parent)
PROJECT_DIR = DATA_DIR.parent

FICHIERS = {
    "zones": DATA_DIR / "01_zones_protegees_forets_classees.csv",
    "co2": DATA_DIR / "02_CO2_secteur_energie.csv",
    "biomasse": DATA_DIR / "03_energies_renouvelables_biomasse.csv",
    "temperatures": DATA_DIR / "04_temperatures_togo.csv",
    "ges": DATA_DIR / "05_emissions_GES_secteur_gaz_2018.csv",
    "wdi": DATA_DIR / "06_indicateurs_multi_sectoriels.csv",
}


def verifier_fichiers() -> list[str]:
    """Liste les fichiers attendus mais absents. Vide = tout est là."""
    return [str(c) for c in FICHIERS.values() if not c.is_file()]


# =============================================================================
# 2. WDI
# =============================================================================
_WDI_CACHE: pd.DataFrame | None = None


def charger_wdi() -> pd.DataFrame:
    """Table WDI nettoyée : ligne HXL retirée, année et valeur typées.

    Le résultat est mis en cache : le fichier fait plusieurs dizaines de
    milliers de lignes et ne change pas pendant la vie du serveur.
    """
    global _WDI_CACHE
    if _WDI_CACHE is None:
        df = pd.read_csv(FICHIERS["wdi"], low_memory=False)
        df = df[df["Country ISO3"] != "#country+code"]        # ligne HXL
        df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
        df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
        _WDI_CACHE = df.dropna(subset=["Year", "Value"])
    return _WDI_CACHE


def serie(code: str, decimales: int | None = None,
          debut: int | None = None, fin: int | None = None) -> dict:
    """Une série WDI, au format attendu par le tableau de bord : `{y: [], v: []}`.

    Le dédoublonnage sur (année, code) est fait ici et pas ailleurs : c'est le
    seul point de passage vers la source, donc le seul endroit où l'oubli est
    impossible.
    """
    df = charger_wdi()
    d = (df[df["Indicator Code"] == code]
         .drop_duplicates(subset=["Year"])
         .sort_values("Year"))
    if debut is not None:
        d = d[d["Year"] >= debut]
    if fin is not None:
        d = d[d["Year"] <= fin]
    valeurs = d["Value"] if decimales is None else d["Value"].round(decimales)
    return {"y": [int(a) for a in d["Year"]], "v": [float(v) for v in valeurs]}


def serie_fichier(chemin: Path, decimales: int | None = None,
                  debut: int | None = None, fin: int | None = None) -> dict:
    """Une série au format « API Banque mondiale » : colonnes `date` et `value`.

    C'est la forme des fichiers 02 et 03, qui ne passent pas par le WDI large.
    """
    d = pd.read_csv(chemin)
    d["date"] = pd.to_numeric(d["date"], errors="coerce")
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    d = d.dropna(subset=["date", "value"]).sort_values("date")
    if debut is not None:
        d = d[d["date"] >= debut]
    if fin is not None:
        d = d[d["date"] <= fin]
    valeurs = d["value"] if decimales is None else d["value"].round(decimales)
    return {"y": [int(a) for a in d["date"]], "v": [float(v) for v in valeurs]}

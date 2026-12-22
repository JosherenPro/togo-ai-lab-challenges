"""Axe 04 — Climatologie · **1/2 · Indicateurs**

Calculs de l'onglet *Sept ans, dix stations* : les quatre indicateurs-clés, la
table d'anomalies annuelles, les profils mensuels et les écarts par station.

Source unique : `04_temperatures_togo.csv` — 1 680 relevés mensuels,
10 stations × 84 mois × 2 mesures, sans aucune valeur manquante.

**Deux limites structurent toute la page.**

1. *Sept ans*, c'est trop court pour une tendance climatique : l'OMM demande
   trente ans. On lit ici des **écarts entre stations**, pas un réchauffement.
2. Les relevés sont **arrondis au degré entier** (`resolution_source()` le
   vérifie). Une moyenne annuelle sur 12 valeurs entières porte donc une
   incertitude d'environ ±0,08 °C : toute anomalie sous ~0,15 °C est du bruit
   d'arrondi. C'est ce qui fixe le seuil de la table d'anomalies.

Le chargement WDI et les jetons de design sont mutualisés avec l'axe 01
(`../electricite/`), même si cet axe n'utilise pas le WDI.
"""

from __future__ import annotations

import sys
from pathlib import Path

# le socle de données est un module frère dans ce paquet
from .. import socle as dn  # amorce l'environnement avant pandas

import pandas as pd  # noqa: E402


# =============================================================================
# 1. Fichier, libellés et paramètres
# =============================================================================
TEMPERATURES_FILE = dn.DATA_DIR / "04_temperatures_togo.csv"

#: Filtre **Indicateur**.
MESURES = {
    "max": {
        "source": "Températures maximales",
        "libelle": "Maximales",
        "adjectif": "maximale",
        "court": "Tmax",
    },
    "min": {
        "source": "Températures minimales",
        "libelle": "Minimales",
        "adjectif": "minimale",
        "court": "Tmin",
    },
}

MOIS_COURTS = ("J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D")
MOIS_LONGS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet",
              "août", "septembre", "octobre", "novembre", "décembre")

#: Rattachement des stations aux régions — utile pour lire la carte de chaleur
#: du nord au sud. Il n'est pas dans la source : il vient du découpage
#: administratif, et c'est à ce titre qu'il est déclaré ici.
REGION_STATION = {
    "Dapaong": "Savanes", "Mango": "Savanes",
    "Kara": "Kara", "Niamtougou": "Kara",
    "Sokodé": "Centrale", "Sotouboua": "Centrale",
    "Atakpamé": "Plateaux", "Kouma konda": "Plateaux",
    "Lomé": "Maritime", "Tabligbo": "Maritime",
}
ORDRE_REGIONS = ("Savanes", "Kara", "Centrale", "Plateaux", "Maritime")

#: Seuil d'anomalie signifiante, en °C. Sous ce seuil, la case reste neutre :
#: c'est l'incertitude d'arrondi de la source, pas un signal climatique.
SEUIL_ANOMALIE = 0.20

MESSAGE_PERIODE = "10 stations · 84 relevés mensuels par station"


# =============================================================================
# 2. Chargement et contrôle
# =============================================================================
def charger_temperatures(path: Path | None = None) -> pd.DataFrame:
    """Lit le fichier INSEED → format long `(station, mesure, annee, mois, valeur)`.

    La colonne `Date` est au format `2013M1` : elle est éclatée en année et mois.
    """
    path = path or TEMPERATURES_FILE
    brut = pd.read_csv(path, encoding="utf-8")
    brut = brut.rename(columns={"villes": "station", "libellés": "mesure_source"})
    inverse = {v["source"]: cle for cle, v in MESURES.items()}
    brut["mesure"] = brut["mesure_source"].map(inverse)
    if brut["mesure"].isna().any():
        inconnues = brut.loc[brut["mesure"].isna(), "mesure_source"].unique()
        raise ValueError("Mesures non reconnues : " + ", ".join(inconnues))

    decoupe = brut["Date"].str.split("M", expand=True)
    brut["annee"] = pd.to_numeric(decoupe[0], errors="coerce").astype("Int64")
    brut["mois"] = pd.to_numeric(decoupe[1], errors="coerce").astype("Int64")
    brut["valeur"] = pd.to_numeric(brut["Value"], errors="coerce")

    out = brut[["station", "mesure", "annee", "mois", "valeur"]].dropna()
    out["annee"] = out["annee"].astype(int)
    out["mois"] = out["mois"].astype(int)
    out["region"] = out["station"].map(REGION_STATION)
    return out.reset_index(drop=True)


def resolution_source(temps: pd.DataFrame) -> dict:
    """Vérifie la finesse réelle des relevés et en déduit l'incertitude.

    Si toutes les valeurs sont entières, la source est arrondie au degré :
    l'erreur d'arrondi vaut ±0,5 °C par relevé, donc ±0,5/√12 ≈ 0,14 °C sur une
    moyenne de 12 mois. Toute anomalie inférieure à ce seuil est du bruit.
    """
    entieres = bool((temps["valeur"] % 1 == 0).all())
    incertitude = 0.5 / (12 ** 0.5) if entieres else float("nan")
    return {
        "releves": len(temps),
        "valeurs_manquantes": int(temps["valeur"].isna().sum()),
        "pas_de_mesure_degre_entier": entieres,
        "incertitude_moyenne_annuelle_c": round(incertitude, 3),
        "seuil_retenu_c": SEUIL_ANOMALIE,
    }


def couverture(temps: pd.DataFrame) -> pd.DataFrame:
    """Complétude par station : relevés attendus contre relevés présents."""
    annees = temps["annee"].nunique()
    attendu = annees * 12 * len(MESURES)
    obtenu = temps.groupby("station").size().rename("releves")
    out = obtenu.reset_index()
    out["attendus"] = attendu
    out["complet"] = out["releves"] == attendu
    out["region"] = out["station"].map(REGION_STATION)
    return out[["station", "region", "releves", "attendus", "complet"]]


# =============================================================================
# 3. Agrégations
# =============================================================================
def moyennes_annuelles(temps: pd.DataFrame, mesure: str = "max") -> pd.DataFrame:
    """Moyenne annuelle par station : lignes = stations, colonnes = années."""
    _valider_mesure(mesure)
    sous = temps[temps["mesure"] == mesure]
    return sous.pivot_table(index="station", columns="annee", values="valeur", aggfunc="mean")


def anomalies(moyennes: pd.DataFrame, reference: str = "station") -> pd.DataFrame:
    """Écart de chaque case à une référence, selon ce qu'on cherche à lire.

    `reference` décide de la question à laquelle la matrice répond :

    * ``"annee"`` — écart à la moyenne **des stations de cette année-là**. Une
      colonne se lit alors comme le **profil spatial de l'année** : qui était
      chaud, qui était frais, cette année-là. C'est le mode qui fait ressortir
      la géographie ;
    * ``"station"`` — écart à la moyenne **de la station sur la période**. Une
      ligne se lit comme la dynamique propre de la station, indépendamment de
      son niveau absolu. C'est le mode qui fait ressortir le temps ;
    * ``"globale"`` — écart à la moyenne de toutes les cases. Les deux effets se
      mélangent ; utile seulement pour situer l'ensemble.

    Aucun n'est « le bon » : ils répondent à deux questions différentes, et le
    même chiffre de température peut être chaud dans un sens et frais dans l'autre.
    """
    if reference == "annee":
        return moyennes.sub(moyennes.mean(axis=0), axis=1)
    if reference == "station":
        return moyennes.sub(moyennes.mean(axis=1), axis=0)
    if reference == "globale":
        return moyennes - float(moyennes.to_numpy().mean())
    raise KeyError(f"Référence inconnue : {reference}. "
                   "Choix : annee, station, globale")


def seuils_couleur(moyennes: pd.DataFrame, reference: str = "station") -> dict:
    """Seuil de saturation de l'échelle divergente, adapté à la référence.

    Les dispersions n'ont rien de comparable : entre stations une même année,
    l'écart-type dépasse 1,8 °C ; d'une année à l'autre pour une station, il
    tombe sous 0,3 °C. Un seuil unique écraserait l'une ou saturerait l'autre.

    * référence station → le seuil vient de l'**incertitude de la source**
      (`SEUIL_ANOMALIE`) : sous ce niveau, l'anomalie est du bruit d'arrondi ;
    * références annee et globale → le seuil vaut la **moitié de l'écart-type**
      correspondant, donc la couleur sature à ±1 σ.
    """
    if reference == "station":
        return {int(a): SEUIL_ANOMALIE for a in moyennes.columns}
    if reference == "annee":
        return {int(a): max(SEUIL_ANOMALIE, float(moyennes[a].std(ddof=0)) / 2)
                for a in moyennes.columns}
    if reference == "globale":
        commun = max(SEUIL_ANOMALIE, float(moyennes.to_numpy().std()) / 2)
        return {int(a): commun for a in moyennes.columns}
    raise KeyError(f"Référence inconnue : {reference}")


def profil_mensuel(temps: pd.DataFrame, station: str) -> pd.DataFrame:
    """Profil moyen des 12 mois pour une station : `min`, `max`, `amplitude`.

    Les deux mesures partagent l'unité (°C) : elles vivent sur **un seul axe**,
    jamais sur deux échelles.
    """
    _valider_station(temps, station)
    sous = temps[temps["station"] == station]
    prof = sous.pivot_table(index="mois", columns="mesure", values="valeur", aggfunc="mean")
    prof = prof.reindex(range(1, 13))
    prof["amplitude"] = prof["max"] - prof["min"]
    prof["mois_court"] = list(MOIS_COURTS)
    prof["mois_long"] = list(MOIS_LONGS)
    prof.index.name = "mois"
    return prof


def series_mensuelles(temps: pd.DataFrame, mesure: str = "max") -> dict[str, list[float]]:
    """Relevés mensuels de chaque station, dans l'ordre chronologique.

    84 points par station (7 ans × 12 mois) : c'est **la période entière au pas
    de la source**, sans moyennage. Utile pour montrer une évolution telle
    qu'elle a été mesurée, saisonnalité comprise.
    """
    _valider_mesure(mesure)
    sous = temps[temps["mesure"] == mesure].sort_values(["station", "annee", "mois"])
    return {station: [float(v) for v in groupe["valeur"]]
            for station, groupe in sous.groupby("station", sort=False)}


def ecarts_par_station(moyennes: pd.DataFrame, bornes=None) -> pd.DataFrame:
    """Écart entre deux années, trié du plus fort au plus faible.

    `bornes` : couple `(debut, fin)`. Par défaut la période entière —
    passer `(2017, 2019)` compare les deux dernières années.
    """
    debut, fin = bornes or (int(moyennes.columns.min()), int(moyennes.columns.max()))
    _valider_bornes(moyennes, debut, fin)
    out = pd.DataFrame({
        "station": moyennes.index,
        "region": [REGION_STATION.get(s) for s in moyennes.index],
        f"moyenne_{debut}": moyennes[debut].to_numpy(),
        f"moyenne_{fin}": moyennes[fin].to_numpy(),
        "ecart": (moyennes[fin] - moyennes[debut]).to_numpy(),
    })
    out["sens"] = out["ecart"].apply(
        lambda v: "hausse" if v > 0 else ("baisse" if v < 0 else "stable"))
    return out.sort_values("ecart", ascending=False).reset_index(drop=True).round(3)


# =============================================================================
# 4. La table d'anomalies — cœur de l'onglet
# =============================================================================
def table_anomalies(temps: pd.DataFrame, mesure: str = "max",
                    trier_par: str = "variation", variation_bornes=None) -> pd.DataFrame:
    """Assemble la matrice annuelle enrichie de ses colonnes de synthèse.

    Une ligne par station. Pour chaque année, **quatre valeurs jumelles** :

    * ``temp_<annee>`` — la moyenne annuelle réelle, en °C. C'est ce qui
      s'affiche dans les cases ;
    * ``ano_annee_<annee>`` — écart à la moyenne des stations de cette année ;
    * ``ano_station_<annee>`` — écart à la moyenne de la station sur la période ;
    * ``ano_globale_<annee>`` — écart à la moyenne générale.

    Le rendu choisit laquelle des trois colore les cases (`normalisation`), sans
    recalcul : les trois lectures cohabitent dans la même table.

    Puis les colonnes de synthèse :

    * ``serie_annuelle`` — les 7 moyennes, l'évolution d'une année à l'autre ;
    * ``serie_mensuelle`` — les 84 relevés, la période au pas de la source ;
    * ``evolution_moyenne`` — la variation **moyenne entre années**, en °C/an :
      la pente moyenne du parcours, insensible au choix des bornes ;
    * ``variation`` — l'écart net entre les deux bornes choisies ;
    * ``amplitude_anomalie`` — l'étendue des anomalies de la station.
    """
    moy = moyennes_annuelles(temps, mesure)
    mensuelles = series_mensuelles(temps, mesure)
    annees = [int(a) for a in moy.columns]
    debut, fin = variation_bornes or (annees[0], annees[-1])
    _valider_bornes(moy, debut, fin)

    ano = {ref: anomalies(moy, ref) for ref in ("annee", "station", "globale")}

    lignes = []
    for station in moy.index:
        serie = [float(v) for v in moy.loc[station].to_numpy()]
        ligne = {"station": station, "region": REGION_STATION.get(station)}
        for a in annees:
            ligne[f"temp_{a}"] = round(float(moy.loc[station, a]), 2)
            for ref in ("annee", "station", "globale"):
                ligne[f"ano_{ref}_{a}"] = round(float(ano[ref].loc[station, a]), 3)
        ligne["serie_annuelle"] = [round(v, 2) for v in serie]
        ligne["serie_mensuelle"] = mensuelles[station]
        ligne["moyenne_periode"] = round(float(moy.loc[station].mean()), 2)
        # variation moyenne entre années = pente moyenne du parcours
        ligne["evolution_moyenne"] = round((serie[-1] - serie[0]) / (len(serie) - 1), 3)
        ligne["variation"] = round(float(moy.loc[station, fin] - moy.loc[station, debut]), 2)
        ligne["amplitude_anomalie"] = round(float(ano["station"].loc[station].max()
                                                  - ano["station"].loc[station].min()), 2)
        lignes.append(ligne)

    out = pd.DataFrame(lignes)
    if trier_par == "variation":
        out = out.sort_values("variation", ascending=False)
    elif trier_par == "evolution":
        out = out.sort_values("evolution_moyenne", ascending=False)
    elif trier_par == "region":
        rang = {r: i for i, r in enumerate(ORDRE_REGIONS)}
        out = out.assign(_r=out["region"].map(rang)).sort_values(["_r", "station"]).drop(columns="_r")
    elif trier_par == "temperature":
        out = out.sort_values("moyenne_periode", ascending=False)
    else:
        out = out.sort_values("station")

    out.attrs["annees"] = annees
    out.attrs["mesure"] = mesure
    out.attrs["variation_bornes"] = (debut, fin)
    out.attrs["seuils"] = {ref: seuils_couleur(moy, ref)
                           for ref in ("annee", "station", "globale")}
    return out.reset_index(drop=True)


# =============================================================================
# 5. Les quatre indicateurs-clés
# =============================================================================
def kpi_ecart_moyen(moyennes: pd.DataFrame) -> dict:
    debut, fin = int(moyennes.columns.min()), int(moyennes.columns.max())
    ecart = float((moyennes[fin] - moyennes[debut]).mean())
    n = len(moyennes)
    return {
        "libelle": f"Écart moyen {fin} vs {debut} · {n} stations",
        "affichage": f"{ecart:+.2f} °C".replace(".", ","),
        "mention": f"série courte : {fin - debut + 1} ans seulement",
        "gravite": "Vigilance",
    }


def kpi_station_extreme(moyennes: pd.DataFrame, mesure: str = "max") -> dict:
    """Station la plus chaude sur les maximales, la plus froide sur les minimales."""
    _valider_mesure(mesure)
    moy = moyennes.mean(axis=1)
    station = moy.idxmax() if mesure == "max" else moy.idxmin()
    adjectif = MESURES[mesure]["adjectif"]
    return {
        "libelle": "Station la plus chaude" if mesure == "max" else "Station la plus fraîche",
        "affichage": station,
        "mention": f"{moy[station]:.1f} °C de {adjectif} moyenne".replace(".", ","),
        "gravite": "Critique" if mesure == "max" else "Vigilance",
    }


def kpi_rechauffement_max(ecarts: pd.DataFrame) -> dict:
    tete = ecarts.iloc[0]
    return {
        "libelle": "Réchauffement le plus fort",
        "affichage": f"{tete['ecart']:+.2f} °C".replace(".", ","),
        "mention": f"{tete['station']} · {tete['region']}",
        "gravite": "Critique",
    }


def kpi_stations_en_hausse(ecarts: pd.DataFrame) -> dict:
    hausse = int((ecarts["ecart"] > 0).sum())
    baisse = int((ecarts["ecart"] < 0).sum())
    total = len(ecarts)
    return {
        "libelle": "Stations en hausse",
        "affichage": f"{hausse} / {total}",
        "mention": f"{baisse} station{'s' if baisse > 1 else ''} en baisse apparente",
        "gravite": "Vigilance",
    }


def kpi_cards(temps: pd.DataFrame, mesure: str = "max") -> pd.DataFrame:
    """Les quatre indicateurs-clés, recalculés pour la mesure choisie."""
    moy = moyennes_annuelles(temps, mesure)
    ecarts = ecarts_par_station(moy)
    return pd.DataFrame([
        kpi_ecart_moyen(moy),
        kpi_station_extreme(moy, mesure),
        kpi_rechauffement_max(ecarts),
        kpi_stations_en_hausse(ecarts),
    ])[["libelle", "affichage", "mention", "gravite"]]


# =============================================================================
# 6. Résumés de lecture
# =============================================================================
def resume_station(temps: pd.DataFrame, station: str) -> dict:
    """Chiffres de lecture du profil mensuel d'une station."""
    prof = profil_mensuel(temps, station)
    return {
        "station": station,
        "region": REGION_STATION.get(station),
        "tmax_moyenne": round(float(prof["max"].mean()), 2),
        "tmin_moyenne": round(float(prof["min"].mean()), 2),
        "amplitude_moyenne": round(float(prof["amplitude"].mean()), 2),
        "mois_plus_chaud": MOIS_LONGS[int(prof["max"].idxmax()) - 1],
        "tmax_maximale": round(float(prof["max"].max()), 2),
        "mois_plus_frais": MOIS_LONGS[int(prof["min"].idxmin()) - 1],
        "tmin_minimale": round(float(prof["min"].min()), 2),
        "amplitude_maximale_mois": MOIS_LONGS[int(prof["amplitude"].idxmax()) - 1],
        "amplitude_maximale": round(float(prof["amplitude"].max()), 2),
    }


# =============================================================================
# 7. Garde-fous
# =============================================================================
def _valider_mesure(mesure: str) -> None:
    if mesure not in MESURES:
        raise KeyError(f"Mesure inconnue : {mesure}. Choix : {', '.join(MESURES)}")


def _valider_bornes(moyennes: pd.DataFrame, debut: int, fin: int) -> None:
    disponibles = [int(a) for a in moyennes.columns]
    manquantes = [a for a in (debut, fin) if a not in disponibles]
    if manquantes:
        raise KeyError(f"Année(s) hors période : {manquantes}. "
                       f"Disponibles : {disponibles[0]}-{disponibles[-1]}")
    if fin <= debut:
        raise ValueError(f"Bornes incohérentes : {debut} → {fin}")


def _valider_station(temps: pd.DataFrame, station: str) -> None:
    stations = set(temps["station"])
    if station not in stations:
        raise KeyError(f"Station inconnue : {station}. "
                       f"Choix : {', '.join(sorted(stations))}")

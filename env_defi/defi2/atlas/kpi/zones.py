"""KPI des aires protégées (Z1 à Z8) — géométrie et indice de l'axe cartographie."""

from __future__ import annotations

from donnees import source  # amorce l'environnement avant pandas

from axes.cartographie import indicateurs as ind

from . import fiche

#: Une date de classement antérieure est signalée comme douteuse.
DATE_DOUTEUSE_AVANT = 1850


def _site(l) -> dict:
    """Une ligne de la table des sites, en types JSON natifs."""
    return {"nom": str(l["site"]), "region": str(l["region"]),
            "prefecture": str(l["prefecture"]), "date": str(l["date"]),
            "documente": bool(l["documente"]),
            "km2": float(l["superficie_km2"]),
            "lon": float(l["lon"]), "lat": float(l["lat"])}


def calculer() -> dict[str, dict]:
    sites = ind.table_sites()
    notes = ind.scorer(sites)
    total = float(sites["superficie_km2"].sum())
    n = len(sites)

    par_region = {str(k): int(v) for k, v in sites["region"].value_counts().items()}
    par_prefecture = {str(k): int(v)
                      for k, v in sites["prefecture"].value_counts().items()}

    regions = [{"region": str(l.region), "km2": float(l.superficie_km2),
                "sites": int(l.sites), "part_pct": float(l.part_pct)}
               for l in ind.par_region(sites).itertuples()]
    terres = source.serie("AG.LND.TOTL.K2")
    bm = source.serie("ER.LND.PTLD.ZS")

    tailles = [{"classe": str(l.classe), "sites": int(l.sites),
                "km2": float(l.superficie_km2),
                "part_surface_pct": float(l.part_surface_pct)}
               for l in ind.par_taille(sites).itertuples()]
    plus_grand = _site(sites.iloc[0])  # table triée par surface décroissante

    sans_date = [_site(l) for _, l in sites[~sites["documente"]].iterrows()]

    periodes = ind.par_periode(sites)
    dates = sites.loc[sites["documente"], "date"].astype(int)
    par_annee = dates.value_counts().sort_index()
    douteux = [_site(l) for _, l in
               sites.loc[dates[dates < DATE_DOUTEUSE_AVANT].index].iterrows()]

    carte = [{**_site(l), "score": float(l["score"])}
             for _, l in notes.iterrows()]
    moyennes = ind.moyennes_stations("max")
    stations = [{"nom": s, "lon": lon, "lat": lat, "tmax": float(moyennes[s])}
                for s, (lon, lat) in ind.STATIONS.items() if s in moyennes.index]

    classes = [{**_site(l), "score": float(l["score"]),
                "enjeu": float(l["enjeu"]), "fragilite": float(l["fragilite"]),
                "chaleur": float(l["stress"]), "station": str(l["station"]),
                "station_distance_km": float(l["station_distance_km"]),
                "tmax": float(l["temperature_max_c"]),
                "contour_faible": bool(l["contour_faible"])}
               for _, l in ind.classement(sites).iterrows()]

    prefs = [{"prefecture": str(l.prefecture), "region": str(l.region),
              "sites": int(l.sites), "km2": float(l.superficie_km2)}
             for l in ind.cibles_prefectures(sites, len(par_prefecture)).itertuples()]
    cible = sum(p["km2"] for p in prefs[:3])

    def z(nom, valeur, unite, detail, sources=("D6",), limite=""):
        return fiche(nom, valeur, unite, "sans date", list(sources), detail,
                     limite=limite)

    return {
        "Z1": z("Nombre de sites et répartition", n, "sites",
                {"regions": par_region, "prefectures": par_prefecture}),
        "Z2": z("Surface protégée", total, "km²",
                {"regions": regions,
                 "part_terres_pct": total / terres["v"][-1] * 100,
                 "terres_km2": terres["v"][-1], "annee_terres": terres["y"][-1],
                 "banque_mondiale_pct": bm["v"][-1],
                 "annee_banque_mondiale": bm["y"][-1]},
                ("D6", "D1"),
                "Ce fichier ne couvre pas tout le réseau protégé compté par "
                "la Banque mondiale."),
        "Z3": z("Taille des sites", tailles[0]["sites"], "sites de moins de 1 km²",
                {"classes": tailles, "plus_grand": plus_grand}),
        "Z4": z("Sites sans date de classement", len(sans_date), "sites",
                {"total": n, "part_pct": len(sans_date) / n * 100,
                 "sites": sans_date}),
        "Z5": z("Chronologie des classements", periodes["avant 1960"], "sites avant 1960",
                {"periodes": periodes,
                 "serie": {"y": [int(a) for a in par_annee.index],
                           "v": [int(v) for v in par_annee]},
                 "douteux": douteux},
                limite="Les dates antérieures à 1850 sont douteuses."),
        "Z6": z("Carte des sites", len(carte), "sites",
                {"sites": carte, "stations": stations}, ("D6", "D3", "X1")),
        "Z7": z("Indice de priorité", classes[0]["nom"], "",
                {"sites": classes, "seuil_km2": ind.SEUIL_CLASSEMENT_KM2,
                 "poids": {"enjeu": ind.POIDS_ENJEU,
                           "fragilite": ind.POIDS_FRAGILITE}},
                ("D6", "D3"),
                "Sans mesure de la pression humaine : l'indice désigne un "
                "groupe de sites, pas un ordre exact."),
        "Z8": z("Préfectures cibles", cible, "km²",
                {"cibles": prefs[:3], "total_km2": cible,
                 "part_pct": cible / total * 100, "prefectures": prefs}),
    }

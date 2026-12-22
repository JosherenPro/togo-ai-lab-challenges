# Sources des fichiers complémentaires

Date de consultation : 21/12/2026

## 1. banque_mondiale.csv

- **Producteur** : Banque mondiale (World Development Indicators, API v2).
- **URL de requête** : `https://api.worldbank.org/v2/country/{ISO3}/indicator/{CODE}?date=1990:2025&format=json&per_page=100`
  (TGO : 12 indicateurs ; GHA, BEN, BFA, CIV, SEN : `EG.ELC.ACCS.ZS`).
- **Mise à jour annoncée par l'API** : `lastupdated` = 2026-12-16.
- **Licence** : CC BY 4.0 (page officielle « public-licenses » de la Banque mondiale).
- **Unité** : selon l'indicateur (% de la population, nombre de personnes, km² pour `AG.LND.FRST.K2`, % des entreprises pour `IC.ELC.OUTG.ZS`). Valeurs brutes, non arrondies. Valeurs nulles ignorées.

## 2. nasa_power_solaire.csv

- **Producteur** : NASA POWER (Prediction Of Worldwide Energy Resources), API Climatology v2.10.2.
- **URL de requête** : `https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=ALLSKY_SFC_SW_DWN&community=RE&longitude={lon}&latitude={lat}&format=JSON`, valeur `properties.parameter.ALLSKY_SFC_SW_DWN.ANN`.
- **Période de référence (en-tête de l'API)** : climatologie sur 25 ans, janvier 2001 à décembre 2025 (source SYN1DEG).
- **Mise à jour annoncée par l'API** : aucune date de mise à jour dans l'en-tête.
- **Licence** : licence à vérifier.
- **Unité** : kWh/m²/jour (rayonnement global moyen annuel, all-sky).
- Stations et coordonnées repris de `atlas/axes/cartographie/indicateurs.py`. Plusieurs stations voisines reçoivent la même valeur (maille de 1°) : Lomé et Tabligbo, Kara et Niamtougou, Mango et Dapaong.

## 3. owid_co2_voisins.csv

- **Producteur** : Our World in Data (jeu `owid_co2`, données compilées par OWID ; sources d'origine à vérifier dans le fichier local).
- **Origine** : fichier local `data/raw/owid_co2.csv` du projet (colonnes `iso_code`, `country`, `year`, `co2_per_capita`). Filtré sur TGO, GHA, BEN, BFA, CIV, SEN et années >= 1990 ; lignes sans valeur ignorées.
- **Mise à jour annoncée** : non annoncée dans le fichier local.
- **Licence** : CC BY indiquée sur ourworldindata.org (« unless stated otherwise ») ; version 4.0 à vérifier.
- **Unité** : tonnes de CO2 par habitant (co2_per_capita).

## 4. SOURCES.md

Le présent document.

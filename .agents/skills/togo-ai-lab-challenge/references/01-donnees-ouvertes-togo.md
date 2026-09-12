# Données ouvertes togolaises — portails, API et recettes

## 1. Togo AI Lab — API des défis (datalab.gouv.tg)

Le site est une SPA React ; les données viennent d'une API Flask publique :

| Endpoint | Description |
|----------|-------------|
| `GET https://admin.datalab.gouv.tg/api/challenges/themes` | Liste des thématiques |
| `GET https://admin.datalab.gouv.tg/api/challenges/<slug>` | Fiche complète d'un défi (objectifs, critères, ressources) |
| `GET https://admin.datalab.gouv.tg/api/challenges/<slug>/submissions` | Soumissions (si exposé) |

Exemple :

```bash
curl -s -H "Accept: application/json" \
  "https://admin.datalab.gouv.tg/api/challenges/economie-numerique-defi-1"
```

Champs `resources[]` : `label`, `type: dataset`, `url` (lien géoportail).

### Méthode générale pour trouver l'API d'un site institutionnel togolais

1. `curl -sL <page>` → repérer le bundle JS (`/assets/index-*.js`).
2. Télécharger le bundle et chercher la base API :
   `grep -oE 'https?://[^"]*api[^"]*' bundle.js | sort -u`
3. Chercher les routes : `grep -oE '"/[a-z_/]*get_[a-z_]+' bundle.js`
4. Tester les endpoints avec `curl -H "Accept: application/json"`.

## 2. Géoportail national (geodata.gouv.tg)

SPA React, API : `https://api.geodata.gouv.tg`.

### 2.1 Catalogue public

```bash
# Catalogue complet (couches publiques + sur demande, indicateurs, thèmes)
curl -s https://api.geodata.gouv.tg/app/get_open_data_config -o config.json
```

Chaque couche publique contient : `id` (UUID), `nom`, `description`,
`source_collecte`, `themes`. Les indicateurs contiennent
`fonction_de_calcul` (`count`, `popRatio`,
`percentagePopulationTargetBuffer`, `countPopulationTargetBuffer`, …).

### 2.2 Limites administratives complètes (régions → cantons, avec géométries)

```bash
curl -s https://api.geodata.gouv.tg/app/regions/geos/ -o subdivisions.json
```

Structure : `[{id:"A", nom:"Maritime", prefectures:[{...,communes:[{...,cantons:[{geometrie:"{...GeoJSON...}"}]}]}]}]`.
**Très utile** pour les choroplèthes par préfecture/commune/canton.

### 2.3 Télécharger une couche en GeoJSON / Shapefile

```bash
curl -s -X POST https://api.geodata.gouv.tg/app/1/get_couche_file \
  -H "Content-Type: application/json" \
  -d '{"couche":"<UUID>","niveau_hierarchic":"PAYS","niveau_hierarchic_id":"A","sortie":"JSON"}'
```

- `sortie` : `"JSON"` (GeoJSON complet) ou `"SHAPEFILE"` (ZIP binaire).
- **Les paramètres `niveau_hierarchic` + `niveau_hierarchic_id` sont
  obligatoires**, sinon l'API renvoie
  `403 {"detail":"Vous n'êtes pas autorisé à avoir accès à la fonctionnalité demandée"}`.
- Niveaux : `"PAYS"` + `"A"` pour tout le Togo.

Autres endpoints utiles :

```bash
# Métadonnées / schéma des attributs
curl -s -X POST https://api.geodata.gouv.tg/app/1/get_couche_metadata \
  -H "Content-Type: application/json" -d '{"couche":"<UUID>"}'

# Aperçu (10 entités) — utile pour valider une couche avant téléchargement
curl -s -X POST https://api.geodata.gouv.tg/app/1/get_couche_glimpse \
  -H "Content-Type: application/json" -d '{"couche":"<UUID>"}'
```

> Ne pas confondre avec `/app/<id>/get_couche_data` (nécessite une
> authentification) : pour un téléchargement public complet, utiliser
> `get_couche_file` avec le corps ci-dessus.

### 2.4 Exemples du Défi 1 Économie numérique (campagne PRISE 2021/2022)

| Couche | UUID |
|--------|------|
| Agences - Télécom | `6623b2aa-2874-462c-8e18-4f8a62d6da94` |
| Agences - Moov | `1be809a4-63c4-4aa9-bf05-b8248352facc` |
| Agences - Togocom | `95780ce6-5cb3-4ce6-9595-684c97715efc` |
| Agences - CANAL+ | `ab3579f9-ed68-4142-8436-54c2ab7ddc95` |
| Datacenter - Établissements | `7fe2e639-b4ba-45dc-92aa-edf127e16b6b` |
| Agents mobile money | `725f5fc0-4a66-49ff-9ef4-a04d004471b9` |

`templates/download_geodata.py` contient le téléchargeur générique
(idempotent, écrit `data/raw/geodata/*.geojson` + métadonnées).

Indicateurs calculés disponibles côté géoportail (exemples utiles) :
- « Proportion d'habitants couverts par le réseau mobile cellulaire (20 km) »
- « Nombre d'habitants par point mobile money »
- « Proportion d'habitants à moins de 1 km d'un point mobile money »
- « Proportion d'habitants à moins de 5 km d'une agence Togocom »

Ils permettent de recouper les analyses, mais le jury attend des calculs
reproductibles dans **notre** pipeline : ne pas se contenter de les citer.

## 3. Autres sources utilisées dans les défis Togo AI Lab

| Source | Usage | Accès |
|--------|-------|-------|
| Banque mondiale (indicateurs) | séries longues pays | `https://api.worldbank.org/v2/country/TGO/indicator/<CODE>?format=json` ou dump CSV multi-indicateurs |
| OWID | benchmark régional CO₂/énergie | `https://ourworldindata.org/grapher/<slug>.csv` |
| NASA POWER | climat, irradiation solaire | `https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=...&lat=..&lon=..&format=CSV` |
| CCNUCC / Climate Watch | inventaire GES par secteur/gaz | portails data ; séries pays |
| EDGAR | CO₂ secteur électrique | JRC EDGAR |
| UNEP-WCMC / WDPA | aires protégées | shapefile/geojson |
| ODEF Togo | forêts classées | open data Togo |
| WorldPop / HDX | densité de population, raster | `https://hub.worldpop.org/` ou HDX |
| OpenStreetMap / Overpass | POI (agences, points mobile money) | `https://overpass-api.de/api/interpreter` |
| ARCEP Togo / GSMA / Ookla | couverture mobile, débits | publications et cartes régulateur |

### Recette Overpass (exemple agences télécom)

```python
import requests
query = """
[out:json][timeout:120];
area["ISO3166-1"="TG"][admin_level=2]->.a;
nwr["shop"="mobile_phone"](area.a);
out center tags;
"""
r = requests.post("https://overpass-api.de/api/interpreter", data={"data": query})
```

## 4. Bonnes pratiques de sourcing

- Vérifier la **licence** (CC-BY 4.0 pour le géoportail togolais) et citer
  producteur + date dans `DEFI.md`, `README.md` et l'onglet Méthodologie.
- Croiser au moins deux sources pour les chiffres clés (population, couverture).
- Les données PRISE 2021/2022 sont datées : le signaler et discuter leur
  actualisation.
- Les datasets démographiques officiels (RGPH-5 INSEED) ne sont pas toujours
  téléchargeables : les saisir en table de référence **avec citation**, ou
  utiliser WorldPop.

## 5. Indicateurs cantonaux calculés par le géoportail (très utiles)

En plus des couches, le géoportail expose des **indicateurs calculés par
canton** (396 polygones avec géométrie + `valeur`) :

```bash
curl -s "https://api.geodata.gouv.tg/app/1/get_indicateur_calcules_sur_couche?indicateur_id=<UUID>" \
  -o indicateur.json
```

Réponse : `{"min_value":…, "max_value":…, "geojson": "<FeatureCollection cantons>"}`.
Chaque feature a `properties.canton_id` (ex. `A01001001`) et `properties.valeur`.
C'est la source la plus rapide pour les choroplèthes cantonaux et les zones
blanches, sans refaire les calculs de population du géoportail.

Indicateurs repérés (Défi 1 Économie numérique) :

| Indicateur | UUID |
|---|---|
| Proportion d'habitants couverts par le réseau mobile cellulaire (20 km) | `96778cb8-ab62-49ba-89fc-0523b28e3940` |
| Proportion d'habitants à moins de 1 km d'un point mobile money | `97c18765-9718-4442-bd6f-afd6fc55b8d9` |
| Nombre d'habitants par point mobile money | `23956a46-c877-465a-a99d-3407d4a68534` |
| Proportion d'habitants à moins de 5 km d'une agence Togocom | `5d114893-80d9-4def-812b-922ce06ea5ea` |
| Nombre d'agences de la Poste et franchises postales | `29d275ae-644c-46d8-9d76-7b31abc40b5d` |
| Nombre de marchés | `6594dab3-31e6-4d3e-b88c-aede2c02c6a8` |
| Nombre d'habitants à moins de 5 km d'un marché | `aaf7912a-2933-43ec-9dbb-30dbdba086f5` |
| Nombre d'habitants à moins d'1,5 km d'une école primaire | `bedf3a05-7143-4ae9-9513-d2cfd572383d` |

> Les **géométries cantonales ne sont pas dans `subdivisions.json`**
> (`geometrie: null`) : les récupérer depuis l'un de ces indicateurs, qui
> contient les polygones MultiPolygon officiels.

`GET app/1/get_indicators_values?indicateur_id=<UUID>` renvoie la valeur
nationale agrégée (`[{"valeur": "88.37"}]`).

Limites : les couches marquées « sur demande » (`couches_non_open_data`,
ex. pylônes télécom, réseau téléphonique) renvoient **403** au téléchargement.
L'indicateur de couverture à **20 km autour des pylônes surestime** la
couverture réelle : le signaler dans le dashboard et le rapport.

## 6. Population WorldPop et indicateurs Findex

- **WorldPop 2020** (100 m, UNadj) Togo :
  `https://data.worldpop.org/GIS/Population/Global_2000_2020_Constrained/2020/maxar_v1/TGO/tgo_ppp_2020_UNadj_constrained.tif`
  (~4,4 Mo) → statistiques zonales par canton (`rasterstats`).
- **Findex / World Bank** : codes utiles —
  `FX.OWN.TOTL.ZS` (compte), `FX.OWN.TOTL.FE.ZS` / `.MA.ZS` (femmes/hommes),
  `mobileaccount.t.d` (compte mobile money) et déclinaisons `.1` (femmes),
  `.2` (hommes), `.3` (15-24), `.9` (rural), `fin14a` (raison « agents trop
  loin »), `g20.any` (paiement numérique), `fin17b` (épargne mobile).
  **Piège** : pour ces codes questionnaire, `countryiso3code` est vide ; le
  code pays se trouve dans `row["country"]["id"]`.

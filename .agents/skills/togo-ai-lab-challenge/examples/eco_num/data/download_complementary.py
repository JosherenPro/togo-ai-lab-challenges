#!/usr/bin/env python3
"""Télécharge les sources complémentaires du Défi 1 Économie numérique.

- Population maillée WorldPop 2020 (Togo, 100 m, contrainte)
- Indicateurs géoportail calculés par canton (couverture mobile, mobile money)
- Indicateurs de référence Banque mondiale (Togo + voisins UEMOA/CEDEAO)
- Couches ouvertes d'appui (routes, marchés, banques, micro-finance, poste, écoles)
"""
from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
GEO = RAW / "geodata"
POP = RAW / "population"
WB = RAW / "worldbank"
for d in (GEO, POP, WB):
    d.mkdir(parents=True, exist_ok=True)

API = "https://api.geodata.gouv.tg"

# Couches ouvertes d'appui (UUID -> nom de fichier)
EXTRA_LAYERS = {
    "routes": "3a3e53d2-87fa-4d77-8817-509829da2ac4",
    "marches": "84f82419-704b-42e0-9e51-9df615993774",
    "banques": "0c0c6836-5b72-4fa8-b51a-9c50747f653d",
    "microfinance": "2832ec59-6d59-4e9e-a97c-b9dde949855e",
    "poste": "7ed2a138-f01a-48c4-98a8-70722afc1c28",
    "ecoles_primaires": "0867ed24-5f1f-4ceb-b176-cb4880516185",
    "distributeurs": "a09759ff-82cb-4088-b007-19bda9831db5",
    "enseignement_superieur": "d4e2af36-665d-423c-af10-3e64afaeca10",
}

# Indicateurs cantonaux calculés par le géoportail (couche d'appui, valeurs de référence)
CANTON_INDICATORS = {
    "indicateur_couverture_mobile": "96778cb8-ab62-49ba-89fc-0523b28e3940",
    "indicateur_mobile_money_1km": "97c18765-9718-4442-bd6f-afd6fc55b8d9",
    "indicateur_togocom_5km": "5d114893-80d9-4def-812b-922ce06ea5ea",
    "indicateur_habitants_par_mm": "23956a46-c877-465a-a99d-3407d4a68534",
    "indicateur_postes": "29d275ae-644c-46d8-9d76-7b31abc40b5d",
    "indicateur_marches": "6594dab3-31e6-4d3e-b88c-aede2c02c6a8",
    "indicateur_habitants_marche_5km": "aaf7912a-2933-43ec-9dbb-30dbdba086f5",
    "indicateur_habitants_ecole_15km": "bedf3a05-7143-4ae9-9513-d2cfd572383d",
}

# Indicateurs Banque mondiale (comparaison régionale + inclusion financière Findex)
WB_INDICATORS = [
    "IT.NET.USER.ZS",   # utilisateurs d'Internet (% population)
    "IT.CEL.SETS.P2",   # abonnements mobiles pour 100 habitants
    "IT.NET.BBND.P2",   # abonnements haut débit fixe pour 100 habitants
    "IT.MLT.MAIN.P2",   # lignes téléphoniques fixes pour 100 habitants
    "SP.POP.TOTL",      # population totale
    "NY.GDP.PCAP.CD",   # PIB par habitant
    # Global Findex — inclusion financière numérique
    "FX.OWN.TOTL.ZS",   # détention d'un compte (banque ou mobile money)
    "FX.OWN.TOTL.FE.ZS",  # détention d'un compte, femmes
    "FX.OWN.TOTL.MA.ZS",  # détention d'un compte, hommes
    "mobileaccount.t.d",     # compte mobile money (% 15+)
    "mobileaccount.t.d.1",   # compte mobile money, femmes
    "mobileaccount.t.d.2",   # compte mobile money, hommes
    "mobileaccount.t.d.3",   # compte mobile money, jeunes 15-24
    "mobileaccount.t.d.9",   # compte mobile money, rural
    "fin14a",                # raison : agents mobile money trop éloignés
    "g20.any",               # a effectué/reçu un paiement numérique
    "fin17b",                # a épargné via un compte mobile money
]
WB_COUNTRIES = "TGO;BEN;BFA;CIV;GHA;SEN"

WORLDPOP_URL = (
    "https://data.worldpop.org/GIS/Population/Global_2000_2020_Constrained/"
    "2020/maxar_v1/TGO/tgo_ppp_2020_UNadj_constrained.tif"
)


def get_json(url: str, timeout: int = 120):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def download_layer(name: str, uuid: str) -> None:
    payload = json.dumps({
        "couche": uuid,
        "niveau_hierarchic": "PAYS",
        "niveau_hierarchic_id": "A",
        "sortie": "JSON",
    }).encode()
    req = urllib.request.Request(
        f"{API}/app/1/get_couche_file", data=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        fc = json.loads(r.read())
    (GEO / f"{name}.geojson").write_text(
        json.dumps(fc, ensure_ascii=False), encoding="utf-8"
    )
    print(f"OK  couche {name:20s} {len(fc.get('features', [])):6d} entités")


def main() -> None:
    # 1. Population WorldPop
    out_tif = POP / "tgo_ppp_2020_UNadj_constrained.tif"
    if not out_tif.exists():
        req = urllib.request.Request(WORLDPOP_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=300) as r:
            out_tif.write_bytes(r.read())
    print(f"OK  WorldPop {out_tif.name} ({out_tif.stat().st_size / 1e6:.1f} Mo)")

    # 2. Indicateurs cantonaux du géoportail
    for name, ind_id in CANTON_INDICATORS.items():
        try:
            data = get_json(
                f"{API}/app/1/get_indicateur_calcules_sur_couche?indicateur_id={ind_id}"
            )
            (GEO / f"{name}.json").write_text(
                json.dumps(data, ensure_ascii=False), encoding="utf-8"
            )
            print(f"OK  indicateur {name:28s} min={data.get('min_value')} max={data.get('max_value')}")
        except Exception as e:  # noqa: BLE001
            print(f"ERR {name}: {e}")
        time.sleep(0.4)

    # 3. Couches d'appui
    for name, uuid in EXTRA_LAYERS.items():
        try:
            download_layer(name, uuid)
        except Exception as e:  # noqa: BLE001
            print(f"ERR {name}: {e}")
        time.sleep(0.4)

    # 4. Banque mondiale
    for code in WB_INDICATORS:
        try:
            url = (
                f"https://api.worldbank.org/v2/country/{WB_COUNTRIES}/indicator/{code}"
                f"?format=json&per_page=3000&date=2000:2024"
            )
            data = get_json(url)
            (WB / f"wb_{code}.json").write_text(
                json.dumps(data, ensure_ascii=False), encoding="utf-8"
            )
            print(f"OK  Banque mondiale {code}")
        except Exception as e:  # noqa: BLE001
            print(f"ERR {code}: {e}")
        time.sleep(0.3)


if __name__ == "__main__":
    main()

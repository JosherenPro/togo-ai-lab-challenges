#!/usr/bin/env python3
"""Télécharge les couches du géoportail togolais (geodata.gouv.tg).

Générique : renseigner DATASETS avec les UUIDs des ressources du défi.
Écrit data/raw/geodata/<nom>.geojson + métadonnées + référentiel admin.

Recette API : POST app/1/get_couche_file avec
{couche, niveau_hierarchic:"PAYS", niveau_hierarchic_id:"A", sortie:"JSON"}.
Sans ces deux derniers champs, l'API renvoie 403.
"""
from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

API = "https://api.geodata.gouv.tg"
OUT = Path(__file__).resolve().parent / "raw" / "geodata"
OUT.mkdir(parents=True, exist_ok=True)

# Adapter : nom_fichier -> UUID de la couche (voir fiche du défi / config)
DATASETS = {
    # "agences_telecom": "6623b2aa-2874-462c-8e18-4f8a62d6da94",
}


def post(path: str, payload: dict, timeout: int = 120) -> bytes:
    req = urllib.request.Request(
        f"{API}/{path}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get(path: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(f"{API}/{path}", headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def download_layer(name: str, uuid: str) -> None:
    payload = {
        "couche": uuid,
        "niveau_hierarchic": "PAYS",
        "niveau_hierarchic_id": "A",
        "sortie": "JSON",
    }
    fc = json.loads(post("app/1/get_couche_file", payload))
    (OUT / f"{name}.geojson").write_text(
        json.dumps(fc, ensure_ascii=False), encoding="utf-8"
    )
    meta = post("app/1/get_couche_metadata", {"couche": uuid})
    (OUT / f"{name}_metadata.json").write_bytes(meta)
    print(f"OK  {name:24s} {len(fc.get('features', [])):6d} entités")


def main() -> None:
    for name, uuid in DATASETS.items():
        try:
            download_layer(name, uuid)
        except Exception as e:  # noqa: BLE001
            print(f"ERR {name}: {e}")
        time.sleep(0.5)

    try:
        (OUT / "subdivisions.json").write_bytes(get("app/regions/geos/"))
        print("OK  subdivisions.json (régions → cantons)")
    except Exception as e:  # noqa: BLE001
        print(f"ERR subdivisions: {e}")

    try:
        (OUT / "open_data_config.json").write_bytes(get("app/get_open_data_config"))
        print("OK  open_data_config.json (catalogue complet)")
    except Exception as e:  # noqa: BLE001
        print(f"ERR config: {e}")


if __name__ == "__main__":
    main()

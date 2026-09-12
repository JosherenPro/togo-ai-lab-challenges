#!/usr/bin/env python3
"""Télécharge les jeux de données du Défi 1 Économie numérique (Togo AI Lab).

Source : Géoportail institutionnel de la République Togolaise
         https://geodata.gouv.tg — API https://api.geodata.gouv.tg

Les 6 jeux de données officiels du défi sont exposés par l'API publique
`app/1/get_couche_file` (GeoJSON). Les paramètres `niveau_hierarchic` et
`niveau_hierarchic_id` sont obligatoires pour obtenir le fichier complet.
"""
from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

API = "https://api.geodata.gouv.tg"
OUT = Path(__file__).resolve().parent / "raw" / "geodata"
OUT.mkdir(parents=True, exist_ok=True)

DATASETS = {
    "agences_telecom": "6623b2aa-2874-462c-8e18-4f8a62d6da94",
    "agences_moov": "1be809a4-63c4-4aa9-bf05-b8248352facc",
    "agences_togocom": "95780ce6-5cb3-4ce6-9595-684c97715efc",
    "agences_canalplus": "ab3579f9-ed68-4142-8436-54c2ab7ddc95",
    "datacenters": "7fe2e639-b4ba-45dc-92aa-edf127e16b6b",
    "agents_mobile_money": "725f5fc0-4a66-49ff-9ef4-a04d004471b9",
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
    data = post("app/1/get_couche_file", payload)
    fc = json.loads(data)
    out = OUT / f"{name}.geojson"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(fc, f, ensure_ascii=False, indent=1)
    print(f"OK  {name:22s} {len(fc.get('features', [])):5d} entités  {out.stat().st_size:>9d} octets")

    meta = post("app/1/get_couche_metadata", {"couche": uuid})
    with open(OUT / f"{name}_metadata.json", "wb") as f:
        f.write(meta)


def main() -> None:
    for name, uuid in DATASETS.items():
        try:
            download_layer(name, uuid)
        except Exception as e:  # noqa: BLE001
            print(f"ERR {name}: {e}")
        time.sleep(0.5)

    # Référentiel administratif complet (régions > préfectures > communes > cantons)
    try:
        geos = get("app/regions/geos/")
        (OUT / "subdivisions.json").write_bytes(geos)
        print(f"OK  subdivisions.json      {len(geos):>9d} octets")
    except Exception as e:  # noqa: BLE001
        print(f"ERR subdivisions: {e}")

    # Catalogue complet des couches et indicateurs publics
    try:
        cfg = get("app/get_open_data_config")
        (OUT / "open_data_config.json").write_bytes(cfg)
        print(f"OK  open_data_config.json  {len(cfg):>9d} octets")
    except Exception as e:  # noqa: BLE001
        print(f"ERR config: {e}")


if __name__ == "__main__":
    main()

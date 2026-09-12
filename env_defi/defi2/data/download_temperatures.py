#!/usr/bin/env python3
"""Télécharge les températures mensuelles NASA POWER pour 10 villes togolaises."""
import os
import urllib.request
import time

CITIES = {
    "Lome":      (6.137,  1.225),
    "Aneho":     (6.228,  1.591),
    "Kpalime":   (6.900,  0.633),
    "Atakpame":  (7.527,  1.125),
    "Sokode":    (8.983,  1.150),
    "Bassar":    (9.250,  0.783),
    "Kara":      (9.551,  1.186),
    "Niamtougou":(9.768,  1.094),
    "Dapaong":   (10.862, 0.207),
    "Mango":     (10.359, 0.474),
}

OUT_DIR = os.path.join(os.path.dirname(__file__), "raw")
os.makedirs(OUT_DIR, exist_ok=True)

PARAMS = "T2M,T2M_MAX,T2M_MIN"
URL_TMPL = (
    "https://power.larc.nasa.gov/api/temporal/monthly/point"
    "?parameters={p}&community=RE&longitude={lon}&latitude={lat}"
    "&start=1990&end=2023&format=CSV"
)

for name, (lat, lon) in CITIES.items():
    url = URL_TMPL.format(p=PARAMS, lat=lat, lon=lon)
    out = os.path.join(OUT_DIR, f"power_{name.lower()}.csv")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read().decode()
        with open(out, "w") as f:
            f.write(data)
        size = os.path.getsize(out)
        print(f"OK {name:15s} {size:>8d} bytes")
    except Exception as e:
        print(f"ERR {name}: {e}")
    time.sleep(0.5)

"""Rapport exécutif et restitution analytique — Défi 2 Énergie & Transition Écologique.

Génère la présentation PowerPoint et le rapport de restitution sous le style officiel Togo AI Lab.
Inspiré de /home/eren/Documents/data_mlops/projet_filnal/build_rapport.py.
"""
from __future__ import annotations

import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD_PPTX = ROOT / "src" / "build_pptx.py"

if __name__ == "__main__":
    print("→ Exécution de la génération du rapport officiel...")
    runpy.run_path(str(BUILD_PPTX), run_name="__main__")

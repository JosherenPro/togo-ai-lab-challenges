"""Point d'entrée Streamlit Cloud vers l'application principale.

Copier ce fichier à la racine du projet. Il permet à `streamlit run app.py`
(racine) de charger `dashboard/app.py` tout en gardant les chemins relatifs
du dossier `dashboard/` (assets, data/processed).
"""
import os
import runpy
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.join(ROOT, "dashboard")
if DASH not in sys.path:
    sys.path.insert(0, DASH)
runpy.run_path(os.path.join(DASH, "app.py"), run_name="__main__")

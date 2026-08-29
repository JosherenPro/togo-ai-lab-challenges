"""Point d'entrée Streamlit Cloud vers l'application principale."""
import os
import runpy
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.join(ROOT, "dashboard")
if DASH not in sys.path:
    sys.path.insert(0, DASH)
runpy.run_path(os.path.join(DASH, "app.py"), run_name="__main__")

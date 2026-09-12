# Soumission — packaging, contrôles et pièges

## Livrables attendus (exemple Défi 2 / Défi 1 Économie numérique)

D'après le champ `deliverables` de l'API du challenge :

1. **Tableau de bord interactif** `.zip` ≤ 20 Mo — Power BI `.pbix` **ou** Python.
2. **Rapport PowerPoint** `.pptx` ≤ 10 diapositives expliquant analyses,
   résultats et recommandations.
3. (Optionnel) Code source public (GitHub) + PDF du rapport.
4. Contraintes : `max_file_size_mb` (souvent 20), `accepted_formats`
   (PPTX/DOCX), `3 soumissions maximum`, date de clôture `closes_at`.

## Structure du ZIP de dashboard (validée sur le Défi 2)

```text
dashboard/
├── requirements.txt          # deps du dashboard
├── app.py                    # application Streamlit
└── assets/                   # logo, favicon, geojson, csv légers
app.py                        # lanceur racine (runpy → dashboard/app.py)
requirements.txt              # deps racine (copie ou sur-ensemble)
README.md                     # installation, structure, limites
DEFI.md                       # problème, objectifs, livrables
.streamlit/config.toml        # thème teal
data/processed/indicators.json  # données consolidées (indispensable)
```

Vérification : `unzip -l dashboard_soumission.zip` doit montrer exactement
ces fichiers, sans `data/raw/`, sans `node_modules`, sans caches.

## Lanceur racine (`app.py`)

```python
"""Point d'entrée Streamlit Cloud vers l'application principale."""
import os, runpy, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.join(ROOT, "dashboard")
if DASH not in sys.path:
    sys.path.insert(0, DASH)
runpy.run_path(os.path.join(DASH, "app.py"), run_name="__main__")
```

Ce fichier permet à Streamlit Cloud (ou `streamlit run app.py`) de démarrer
depuis la racine tout en gardant `assets/` relatifs au dossier `dashboard/`.

## Commandes de packaging

```bash
# Contrôle du poids du JSON et des assets
du -h data/processed/indicators.json dashboard/assets/*
# Compter les fichiers et vérifier la taille totale < 20 Mo
du -sh dashboard data/processed README.md DEFI.md app.py requirements.txt .streamlit

# Construire le ZIP dans l'ordre canonique
zip -r dashboard_soumission.zip \
  dashboard app.py data/processed requirements.txt README.md DEFI.md .streamlit \
  -x "*/__pycache__/*" "*.pyc" "*/report_imgs/*"

unzip -l dashboard_soumission.zip   # vérification finale
```

## Checklist de soumission

- [ ] `data/processed/indicators.json` inclus et à jour.
- [ ] `dashboard/assets/` contient tous les fichiers lus par `app.py`
      (aucun chemin absolu local).
- [ ] Le ZIP fait ≤ 20 Mo (`max_file_size_mb` de l'API).
- [ ] `streamlit run app.py` fonctionne après extraction dans un dossier neuf.
- [ ] `rapport.pptx` ≤ 10 slides, police Poppins/DejaVu, export PDF joint si
      accepté.
- [ ] `README.md` : installation en 2 commandes, structure, sources, limites.
- [ ] `DEFI.md` : objectifs officiels recopiés + objectifs élargis.
- [ ] Dates et heure limites (`closes_at`, fuseau UTC) vérifiées sur l'API.
- [ ] Pas de secret, token ou chemin personnel dans le code.
- [ ] Cohérence des chiffres dashboard ↔ rapport ↔ DEFI.md.

## Pièges rencontrés

- **Assets hors ZIP** : un GeoJSON dans `reports/` ou un chemin `C:\...`
  casse le dashboard une fois extrait.
- **`requirements.txt` incomplet** : `streamlit-folium` manquant = carte vide
  (le Défi 2 liste `streamlit-folium` dans `dashboard/requirements.txt`).
- **JSON régénéré après packaging** : refaire le ZIP si `src/analyze.py` a
  tourné après.
- **`.streamlit/config.toml` absent** : le thème teal retombe sur le défaut.
- **Soumission multiple** : limiter à 3 ; préparer, tester, puis soumettre.
- **Fins de délai** : les heures sont en UTC (ex. `14 Sept 23:00 UTC` =
  14 Sept 23h00 à Lomé, UTC+0).

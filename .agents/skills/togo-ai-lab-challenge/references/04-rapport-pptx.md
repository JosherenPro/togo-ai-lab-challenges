# Rapport PPTX — 10 slides 16:9 Togo AI Lab

Fichier complet : `examples/defi2/src/build_pptx.py` (991 lignes).
Wrapper d'exécution : `src/build_rapport.py` (`runpy.run_path(build_pptx)`).
Sortie : `reports/rapport.pptx` + `reports/rapport.pdf` (LibreOffice).

## Contraintes du jury

- **Maximum 10 diapositives**, format 16:9, export PDF apprécié.
- Barème rapport : structure, clarté, méthodologie, qualité rédactionnelle.
- Chaque affirmation chiffrée doit être cohérente avec le dashboard.

## Initialisation

```python
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]

TEAL=RGBColor(0x0B,0x4F,0x4A); TEAL_DARK=RGBColor(0x07,0x38,0x34)
GOLD=RGBColor(0xF4,0xB4,0x00); TURQ=RGBColor(0x14,0x87,0x7D)
ORANGE=RGBColor(0xD9,0x62,0x2B); PURP=RGBColor(0x7A,0x4F,0xA0)
INK=RGBColor(0x16,0x30,0x2C); MUTED=RGBColor(0x5D,0x72,0x6E)
WHITE=RGBColor(0xFF,0xFF,0xFF); BORDER=RGBColor(0xD8,0xE3,0xE1)
LIGHT=RGBColor(0xF4,0xF7,0xF6); SOFT_TEAL=RGBColor(0xE0,0xEF,0xEA)
FONT = "Poppins"
```

Les données sont lues **depuis `data/processed/indicators.json`** — jamais de
valeurs recopiées du dashboard.

## Helpers indispensables (à copier tels quels)

| Helper | Rôle |
|--------|------|
| `add_slide(bg=WHITE)` | slide vierge + rectangle de fond |
| `add_rect(s,x,y,w,h,fill,border,rounded)` | rectangle/rounded sans ombre (`shadow.inherit=False`, `remove_shadow`) |
| `add_card(...)` | carte blanche bordée arrondie |
| `add_text(...)` | textbox multi-lignes, `word_wrap`, police Poppins |
| `add_bullets(...)` | puces `▸` avec segment titre teal + segment corps |
| `add_image_fit` / `add_image_with_frame` | image centrée dans un cadre carte |
| `section_header(s, section, titre, sous-titre)` | bande teal + filet or + badge section + mentions « TOGO AI LAB / Défi N » |
| `footer(s, num, total=10, source=...)` | filet + mention défi + source + pagination `NN / 10` |
| `kpi_card(s,x,y,w,h,val,label,sublabel,color)` | carte KPI 3 lignes |

## Figures Matplotlib

- `matplotlib.use("Agg")`, `dpi=200`, `figsize` ≈ `(6.2, 3.8)` pour un cadre
  de 6,2 × 4,15 pouces ; `(7.2, 3.6)` pour les doubles panneaux.
- Style : `spines[["top","right"]].set_visible(False)`, grille `--` alpha 0.4,
  titres à gauche (`loc="left"`), couleur teal, annotations de valeurs
  (`ax.annotate`) en gras.
- Sauvegarde dans `reports/report_imgs/*.png`, puis
  `add_image_with_frame(s, path, x, y, w, h)` (la fonction recadre sans
  déformer).
- Palette matplotlib en constantes hex (`C_HEX_TEAL`, etc.).

## Structure narrative (10 slides, Défi 2)

1. **Couverture** — fond teal, titre 38 pt, sous-titre, 4 cartes KPI clés.
2. **Axe 1** — graphique trajectoire + carte « Constats majeurs » (5 puces) + 3 KPI.
3. **Axe 2** — benchmark régional + analyse comparative + 2 KPI.
4. **Axe 3** — double panneau cuisson/forêt + impact sanitaire + 3 KPI.
5. **Axe 4** — diagnostic du patrimoine (forêts) + vulnérabilité + 3 KPI.
6. **Axe 5** — inventaire GES + opportunité finance carbone + 2 KPI.
7. **Axe 6** — climatologie + nexus climat-énergie + 3 KPI.
8. **Axe 7** — mix et potentiel + paradoxe + 2 KPI.
9. **Axe 8** — 3 scénarios 2030 + matrice coût-bénéfice + 3 KPI.
10. **Feuille de route** — 5 piliers opérationnels (badge, titre, pilote,
    description, budget, couleur) + footer « Recommandations à valider ».

Chaque slide de contenu : `section_header` (Axe · Titre · phrase de synthèse),
zone graphique à gauche (`add_image_with_frame`), carte d'analyse à droite
(titre + 5 puces), puis 2–3 `kpi_card` en bas, et `footer` avec la source.

Exemple de puce structurée :

```python
add_bullets(s2, Inches(7.1), Inches(2.45), Inches(5.5), Inches(4.2), [
    ("Progression globale soutenue :", f"Le taux national est passé de {elec_1998:.1f}% "
     f"à {k['elec_total']:.1f}% en 2022 (+{k['elec_total']-elec_1998:.1f} points)."),
    ("Saturation urbaine :", "..."),
])
```

## Export PDF et fin de script

```python
prs.save(str(OUT))
subprocess.run(["libreoffice","--headless","--convert-to","pdf",
                str(OUT),"--outdir",str(OUT.parent)], check=True)
```

## Règles rédactionnelles qui font la différence

- Phrase de synthèse sous chaque titre de section (ce que le jury doit retenir).
- Chiffres systématiquement contextualisés (année, source, comparaison).
- Distinguer explicitement « estimation indicative » et « donnée observée ».
- Slide 10 : recommandations portées (qui pilote ?), chiffrées (budget,
  cible) et priorisées (5 piliers max).
- Ne jamais dépasser 10 slides : fusionner les axes secondaires.

## Cohérence des chiffres (erreurs vécues)

Le jury compare dashboard et rapport : **recalculer toutes les valeurs depuis
`indicators.json`** dans `build_pptx.py`, jamais de nombre recopié.

- Écart banques/mobile money : `k["n_mobile_money"] - (n_banques + n_microfinance)`
  → 19 788 − 659 = **19 129** (une valeur 18 788 saisie à la main était fausse).
- Scénarios : `base_zb * facteur ** 4` (produit bien 455 541 / 208 202 / 50 766,
  et non 455 000 / 220 000 / 43 000).
- Vérifier après génération :
  `python3 -c "from pptx import Presentation; …"` pour relire les textes des
  slides et comparer aux KPI du dashboard.

## Méthodologie et limites dans le rapport (critère 4)

Le rapport doit contenir les mots-clés méthodologie/méthode :

- **Slide 5 (couverture)** : préciser la limite d'indicateur —
  « rayon 20 km, surestime la couverture réelle ».
- **Slide 10** : petite ligne en bas —
  « Méthodologie : sources (géoportail PRISE 2021/2022, WorldPop 2020,
  Banque mondiale WDI + Findex), jointures spatiales, optimisation gloutonne.
  Limites : couverture 20 km surestimée, couche CANAL+ absente, enquête 2021/22
  — détails dans l'onglet Méthodologie du dashboard. »
- Auteur : « Réalisé par <Nom> » sur la couverture + pied de page.

## Figures cartographiques Matplotlib (si pas de capture de carte)

```python
cg = gpd.read_file(.../cantons.geojson)
cg.plot(ax=ax, facecolor="#FBFCFC", edgecolor="#C9D6D3", linewidth=0.3)
cg.dissolve().boundary.plot(ax=ax, color="#0B4F4A", linewidth=1.5)  # frontière nette
ax.set_xlim(cg.total_bounds[0]-0.05, cg.total_bounds[2]+0.05)
ax.set_ylim(cg.total_bounds[1]-0.05, cg.total_bounds[3]+0.05)
```

Le contour national épais + fond blanc/clair rend la carte lisible ; les
points de taille proportionnelle au gain ressortent avec
`edgecolors` foncés + `zorder=5`.

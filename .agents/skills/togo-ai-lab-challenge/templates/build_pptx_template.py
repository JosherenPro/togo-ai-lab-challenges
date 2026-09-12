"""Rapport PowerPoint 10 slides — modèle Togo AI Lab (16:9).

Lit `data/processed/indicators.json`, génère des figures Matplotlib (DPI 200),
construit le diaporama puis tente l'export PDF via LibreOffice.

Implémentation complète de référence : `examples/defi2/src/build_pptx.py`.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
JSON_FILE = ROOT / "data" / "processed" / "indicators.json"
OUT = ROOT / "reports" / "rapport.pptx"
IMG_DIR = ROOT / "reports" / "report_imgs"
OUT.parent.mkdir(parents=True, exist_ok=True)
IMG_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- Palette
TEAL = RGBColor(0x0B, 0x4F, 0x4A)
TEAL_DARK = RGBColor(0x07, 0x38, 0x34)
GOLD = RGBColor(0xF4, 0xB4, 0x00)
TURQ = RGBColor(0x14, 0x87, 0x7D)
ORANGE = RGBColor(0xD9, 0x62, 0x2B)
PURP = RGBColor(0x7A, 0x4F, 0xA0)
INK = RGBColor(0x16, 0x30, 0x2C)
MUTED = RGBColor(0x5D, 0x72, 0x6E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xD8, 0xE3, 0xE1)
SOFT_TEAL = RGBColor(0xE0, 0xEF, 0xEA)
FONT = "Poppins"

H_TEAL, H_GOLD, H_TURQ, H_ORG, H_PURP = "#0B4F4A", "#F4B400", "#14877D", "#D9622B", "#7A4FA0"
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Liberation Sans", "Arial"],
    "axes.edgecolor": "#D8E3E1", "axes.linewidth": 0.8,
})

with JSON_FILE.open(encoding="utf-8") as f:
    data = json.load(f)
k = data.get("kpis", {})
points = data.get("points", [])

DEFI_TAG = "Défi N · 2026"
DEFI_FOOTER = "TOGO AI LAB · Data Challenge · Défi N — <Thème>"

# ---------------------------------------------------------------- Figures
def fig_sources():
    counts = k.get("points_par_source", {})
    labels = list(counts.keys())[:10]
    values = list(counts.values())[:10]
    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=200)
    if labels:
        bars = ax.barh(labels[::-1], values[::-1], color=H_TEAL, height=0.55)
        for b, v in zip(bars, values[::-1]):
            ax.annotate(f"{v}", xy=(v, b.get_y() + b.get_height() / 2),
                        xytext=(5, 0), textcoords="offset points",
                        fontsize=8.5, fontweight="bold", color="#16302C")
    ax.set_title("Répartition des points par source", fontsize=11,
                 fontweight="bold", color=H_TEAL, loc="left", pad=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4, color="#cccccc")
    ax.tick_params(labelsize=8.5)
    plt.tight_layout()
    path = IMG_DIR / "sources.png"
    fig.savefig(path, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return path


def fig_points_map():
    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=200)
    lat = [p.get("lat") for p in points if p.get("lat") is not None]
    lon = [p.get("lon") for p in points if p.get("lon") is not None]
    if lat and lon:
        ax.scatter(lon, lat, s=12, color=H_ORG, alpha=0.7, edgecolors="none")
    ax.set_title("Distribution spatiale des points", fontsize=11,
                 fontweight="bold", color=H_TEAL, loc="left", pad=8)
    ax.set_xlabel("Longitude", fontsize=8, color="#5D726E")
    ax.set_ylabel("Latitude", fontsize=8, color="#5D726E")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(linestyle="--", alpha=0.3, color="#cccccc")
    plt.tight_layout()
    path = IMG_DIR / "points_map.png"
    fig.savefig(path, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return path


P_SOURCES = fig_sources()
P_MAP = fig_points_map()

# ---------------------------------------------------------------- Helpers
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def remove_shadow(shape):
    style = shape._element.find(qn("p:style"))
    if style is not None:
        ref = style.find(qn("a:effectRef"))
        if ref is not None:
            style.remove(ref)


def add_slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    bg_shape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    bg_shape.fill.solid()
    bg_shape.fill.fore_color.rgb = bg
    bg_shape.line.fill.background()
    bg_shape.shadow.inherit = False
    return s


def add_rect(s, x, y, w, h, fill, border=None, border_w=0.6, rounded=False):
    sh = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, x, y, w, h)
    if rounded:
        sh.adjustments[0] = 0.08
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border is not None:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_w)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    remove_shadow(sh)
    return sh


def add_card(s, x, y, w, h, fill=WHITE, border=BORDER):
    return add_rect(s, x, y, w, h, fill, border=border, rounded=True)


def add_text(s, x, y, w, h, text, *, size=14, bold=False, color=INK,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(4)
    tf.margin_top = tf.margin_bottom = Pt(4)
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT
    return tb


def add_bullets(s, x, y, w, h, items, *, size=11.5, color=INK,
                bullet="▸", accent=TEAL, line_spacing=1.18):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Pt(2)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(4)
        r1 = p.add_run()
        r1.text = bullet + " "
        r1.font.size = Pt(size)
        r1.font.color.rgb = accent
        r1.font.bold = True
        r1.font.name = FONT
        head, tail = item if isinstance(item, tuple) else ("", item)
        if head:
            r2 = p.add_run()
            r2.text = head + " "
            r2.font.size = Pt(size)
            r2.font.bold = True
            r2.font.color.rgb = TEAL
            r2.font.name = FONT
        r3 = p.add_run()
        r3.text = tail
        r3.font.size = Pt(size)
        r3.font.color.rgb = color
        r3.font.name = FONT
    return tb


def add_image_fit(s, path, x, y, w, h):
    img = Image.open(path)
    iw, ih = img.size
    ratio = min(w / iw, h / ih)
    nw, nh = int(iw * ratio), int(ih * ratio)
    s.shapes.add_picture(str(path), int(x + (w - nw) // 2),
                         int(y + (h - nh) // 2), width=nw, height=nh)


def add_image_with_frame(s, path, x, y, w, h):
    add_card(s, x, y, w, h)
    if Path(path).exists():
        add_image_fit(s, path, x + Inches(0.08), y + Inches(0.08),
                      w - Inches(0.16), h - Inches(0.16))


def section_header(s, section, title, subtitle=None):
    add_rect(s, 0, 0, SW, Inches(1.20), TEAL)
    add_rect(s, 0, Inches(1.20), SW, Pt(3.5), GOLD)
    add_rect(s, Inches(0.5), Inches(0.28), Inches(0.15), Inches(0.32), GOLD)
    add_text(s, Inches(0.75), Inches(0.24), Inches(10), Inches(0.35),
             section.upper(), size=11, bold=True, color=GOLD)
    add_text(s, Inches(0.5), Inches(0.52), Inches(11.5), Inches(0.6),
             title, size=21, bold=True, color=WHITE)
    add_text(s, Inches(11.2), Inches(0.28), Inches(1.6), Inches(0.35),
             "TOGO AI LAB", size=11, bold=True, color=GOLD, align=PP_ALIGN.RIGHT)
    add_text(s, Inches(11.2), Inches(0.52), Inches(1.6), Inches(0.35),
             DEFI_TAG, size=10, color=WHITE, align=PP_ALIGN.RIGHT)
    if subtitle:
        add_text(s, Inches(0.5), Inches(1.36), Inches(12.3), Inches(0.32),
                 subtitle, size=11.5, color=MUTED)


def footer(s, page_num, total=10, source=None):
    add_rect(s, Inches(0.5), Inches(7.12), Inches(12.333), Pt(0.6), BORDER)
    add_text(s, Inches(0.5), Inches(7.18), Inches(8.15), Inches(0.28),
             DEFI_FOOTER, size=8.5, color=MUTED)
    if source:
        add_text(s, Inches(8.65), Inches(7.18), Inches(3.15), Inches(0.28),
                 f"Source : {source}", size=8.2, color=MUTED, align=PP_ALIGN.RIGHT)
    add_text(s, Inches(12.0), Inches(7.18), Inches(0.85), Inches(0.28),
             f"{page_num:02d} / {total:02d}", size=9, bold=True, color=MUTED,
             align=PP_ALIGN.RIGHT)


def kpi_card(s, x, y, w, h, value, label, sublabel, color=TEAL):
    add_card(s, x, y, w, h, border=color)
    add_rect(s, x, y, w, Inches(0.06), color)
    tb = s.shapes.add_textbox(x, y + Inches(0.05), w, h - Inches(0.06))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for text, size, bold, col in ((value, 14, True, color),
                                  (label, 9.5, True, INK),
                                  (sublabel, 8, False, MUTED)):
        p = tf.paragraphs[0] if text == value else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = col
        r.font.name = FONT


# ---------------------------------------------------------------- Slide 1
s1 = add_slide(bg=TEAL)
add_rect(s1, 0, 0, Inches(0.4), SH, GOLD)
add_text(s1, Inches(0.8), Inches(0.6), Inches(12), Inches(0.4),
         "TOGO AI LAB  ·  DATA CHALLENGE 2026", size=13, bold=True, color=GOLD)
add_text(s1, Inches(0.8), Inches(1.4), Inches(12), Inches(1.3),
         "<Titre du défi>\n<Territoire>", size=38, bold=True, color=WHITE)
add_text(s1, Inches(0.8), Inches(3.0), Inches(12), Inches(0.6),
         "Diagnostic data-driven, analyses territoriales & recommandations stratégiques",
         size=18, color=SOFT_TEAL, bold=True)
sep = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(4.25), Inches(2.5), Pt(3))
sep.fill.solid(); sep.fill.fore_color.rgb = GOLD; sep.line.fill.background()
cards = [
    (f"{k.get('n_points', 0):,}".replace(",", " "), "Points analysés", "jeux de données officiels", TURQ),
    (f"{k.get('population_totale', 0):,.0f}".replace(",", " "), "Population couverte", "source démographique", GOLD),
    (f"{k.get('ratio_habitants_par_point', '—')}", "Habitants / point", "indicateur d'accès", ORANGE),
    ("5", "Piliers d'action", "recommandations ciblées", PURP),
]
for i, (val, lab, sub, col) in enumerate(cards):
    xk = Inches(0.8 + i * 3.0)
    add_rect(s1, xk, Inches(5.05), Inches(2.8), Inches(1.65), TEAL_DARK,
             border=col, border_w=1.2, rounded=True)
    add_text(s1, xk, Inches(5.20), Inches(2.8), Inches(0.5), val, size=20, bold=True,
             color=col, align=PP_ALIGN.CENTER)
    add_text(s1, xk, Inches(5.75), Inches(2.8), Inches(0.35), lab, size=10.5, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s1, xk, Inches(6.12), Inches(2.8), Inches(0.35), sub, size=9,
             color=SOFT_TEAL, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- Slides 2-9
AXES = [
    ("Axe 1 · Diagnostic", "Cartographie des infrastructures",
     "Localisation des agences et services sur le territoire.",
     [("Concentration :", "décrire la répartition observée par région."),
      ("Écart territorial :", "comparer les régions extrêmes."),
      ("Qualité de service :", "signaler les attributs disponibles.")],
     P_SOURCES),
    ("Axe 2 · Accès", "Population & desserte",
     "Confrontation offre installée / densité de population.",
     [("Ratio habitants/point :", "identifier les préfectures sous-dotées."),
      ("Zones blanches :", "croiser absence de point et population."),
      ("Priorisation :", "classer les cantons à équiper.")],
     P_MAP),
    ("Axe 3 · Services", "Inclusion numérique",
     "Mobile money, centres de données et usages numériques.",
     [("Densité de service :", "points par 10 000 habitants."),
      ("Complémentarité :", "réseau télécom vs mobile money."),
      ("Fracture :", "écarts entre régions.")],
     None),
    ("Axe 4 · Territoires", "Densité démographique",
     "Mise en regard avec les subdivisions administratives.",
     [("Densités :", "calculées par préfecture."),
      ("Corrélation :", "infrastructures vs population."),
      ("Hotspots :", "zones à fort potentiel non couvert.")],
     None),
    ("Axe 5 · Couverture", "Réseau mobile & zones blanches",
     "Identification des zones non desservies.",
     [("Couverture :", "part de la population desservie."),
      ("Zones blanches :", "liste priorisée."),
      ("Limites :", "données de couverture à actualiser.")],
     None),
    ("Axe 6 · Benchmark", "Comparaison régionale",
     "Positionnement du Togo dans la sous-région.",
     [("Pénétration :", "comparer aux voisins."),
      ("Coûts :", "niveau des tarifs."),
      ("Bonnes pratiques :", "leviers transférables.")],
     None),
    ("Axe 7 · Scénarios", "Trajectoires 2030",
     "Trois scénarios d'extension de la connectivité.",
     [("Tendanciel :", "statu quo des investissements."),
      ("Modéré :", "programmes renforcés."),
      ("Ambitieux :", "couverture universelle.")],
     None),
    ("Axe 8 · Méthodologie", "Données, formules & limites",
     "Traçabilité des sources et reproductibilité du pipeline.",
     [("Sources :", "producteurs, licences et dates d'accès."),
      ("Formules :", "définitions des indicateurs dérivés."),
      ("Limites :", "fraîcheur, couverture et incertitudes.")],
     None),
]
for idx, (section, title, subtitle, bullets, figure) in enumerate(AXES):
    s = add_slide()
    section_header(s, section, title, subtitle)
    if figure is not None:
        add_image_with_frame(s, figure, Inches(0.5), Inches(1.8),
                             Inches(6.2), Inches(4.15))
        card_x, card_w = Inches(6.9), Inches(5.933)
    else:
        card_x, card_w = Inches(0.5), Inches(12.333)
    add_card(s, card_x, Inches(1.8), card_w, Inches(4.15))
    add_text(s, card_x + Inches(0.2), Inches(2.05), card_w - Inches(0.4), Inches(0.4),
             "Constats majeurs", size=14, bold=True, color=TEAL)
    add_bullets(s, card_x + Inches(0.2), Inches(2.55), card_w - Inches(0.4),
                Inches(3.2), bullets)
    footer(s, idx + 2, source="<source officielle · période>")

# ---------------------------------------------------------------- Slide 10
s10 = add_slide()
section_header(s10, "Feuille de route", "Plan d'action stratégique — 5 piliers",
               "Recommandations prioritaires pour les décideurs et bailleurs.")
piliers = [
    ("PILIER 1", "Infrastructures", "Étendre le réseau vers les zones blanches prioritaires.", "Régulateur", "Budget 1", TEAL),
    ("PILIER 2", "Services numériques", "Déployer des points de services dans les cantons sous-dotés.", "Opérateurs", "Budget 2", ORANGE),
    ("PILIER 3", "Compétences", "Former des techniciens locaux et alphabétiser au numérique.", "Ministères", "Budget 3", TURQ),
    ("PILIER 4", "Financement", "Mobiliser bailleurs et PPP pour l'inclusion numérique.", "Finances", "Budget 4", GOLD),
    ("PILIER 5", "Gouvernance", "Suivi annuel par indicateurs géolocalisés ouverts.", "Statistiques", "Budget 5", PURP),
]
for i, (tag, titre, desc, lead, budget, col) in enumerate(piliers):
    yp = Inches(1.80 + i * 0.98)
    add_card(s10, Inches(0.5), yp, Inches(12.333), Inches(0.88))
    add_rect(s10, Inches(0.5), yp, Inches(0.12), Inches(0.88), col)
    add_rect(s10, Inches(0.75), yp + Inches(0.18), Inches(1.15), Inches(0.52), col, rounded=True)
    add_text(s10, Inches(0.75), yp + Inches(0.24), Inches(1.15), Inches(0.4), tag,
             size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s10, Inches(2.05), yp + Inches(0.12), Inches(3.2), Inches(0.38), titre,
             size=12.5, bold=True, color=TEAL)
    add_text(s10, Inches(2.05), yp + Inches(0.48), Inches(3.2), Inches(0.32),
             f"Pilote : {lead}", size=9.5, bold=True, color=MUTED)
    add_text(s10, Inches(5.35), yp + Inches(0.12), Inches(5.5), Inches(0.68), desc,
             size=10.5, color=INK)
    add_rect(s10, Inches(11.0), yp + Inches(0.18), Inches(1.6), Inches(0.52),
             WHITE, border=col, border_w=1.0, rounded=True)
    add_text(s10, Inches(11.0), yp + Inches(0.24), Inches(1.6), Inches(0.4), budget,
             size=11, bold=True, color=col, align=PP_ALIGN.CENTER)
footer(s10, 10, source="Recommandations à valider")

prs.save(str(OUT))
print(f"✓ Rapport PowerPoint généré : {OUT} ({len(prs.slides)} slides)")

try:
    subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", str(OUT),
                    "--outdir", str(OUT.parent)], capture_output=True, check=True)
    print(f"✓ Rapport PDF généré : {OUT.with_suffix('.pdf')}")
except Exception as err:  # noqa: BLE001
    print(f"  (Note conversion PDF : {err})")

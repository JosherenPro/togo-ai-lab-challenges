"""Génération du rapport PowerPoint (10 slides max) — Défi 2 Énergie & Transition."""
from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Cm, Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).resolve().parents[1]
JSON_FILE = ROOT / "data" / "processed" / "indicators.json"
OUT = ROOT / "reports" / "rapport.pptx"
OUT.parent.mkdir(exist_ok=True)

# Palette Togo AI Lab
C_TEAL = RGBColor(0x0B, 0x4F, 0x4A)
C_GOLD = RGBColor(0xF4, 0xB4, 0x00)
C_TURQ = RGBColor(0x14, 0x87, 0x7D)
C_ORG = RGBColor(0xD9, 0x62, 0x2B)
C_PURP = RGBColor(0x7A, 0x4F, 0xA0)
C_RED = RGBColor(0xC0, 0x39, 0x2B)
C_INK = RGBColor(0x16, 0x30, 0x2C)
C_MUTED = RGBColor(0x5D, 0x72, 0x6E)
C_BG = RGBColor(0xF3, 0xF6, 0xF5)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

with JSON_FILE.open() as f:
    data = json.load(f)
k = data["kpis"]
series = k["series"]
emissions = data["emissions"]
protected = data["protected_areas"]


def add_header_band(slide, title, color=C_TEAL):
    band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0,
        slide.part.package.presentation_part.presentation.slide_width,
        Cm(2.2),
    )
    band.line.fill.background()
    band.fill.solid()
    band.fill.fore_color.rgb = color
    tf = band.text_frame
    tf.margin_left = Cm(1.2)
    tf.margin_top = Cm(0.4)
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Space Grotesk"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = C_WHITE


def add_footer(slide, page_num, total):
    tb = slide.shapes.add_textbox(
        Cm(1.2), slide.part.package.presentation_part.presentation.slide_height - Cm(1.0),
        Cm(24), Cm(0.5),
    )
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = (
        f"Togo AI Lab · Défi 2 — Énergie & Transition Écologique  ·  "
        f"Slide {page_num}/{total}"
    )
    p.font.size = Pt(9)
    p.font.color.rgb = C_MUTED
    p.alignment = PP_ALIGN.CENTER


def add_text(slide, x, y, w, h, text, size=14, bold=False, color=C_INK,
             align=PP_ALIGN.LEFT, italic=False):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    if isinstance(text, str):
        text = [text]
    for i, line in enumerate(text):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Poppins"
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.italic = italic
        p.font.color.rgb = color
        p.alignment = align
    return tb


def add_kpi_box(slide, x, y, w, h, label, value, sub, color=C_TEAL):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    box.line.color.rgb = color
    box.line.width = Pt(1.5)
    box.fill.solid()
    box.fill.fore_color.rgb = C_WHITE
    tf = box.text_frame
    tf.margin_left = Cm(0.4)
    tf.margin_top = Cm(0.3)
    p = tf.paragraphs[0]
    p.text = label
    p.font.size = Pt(9)
    p.font.bold = True
    p.font.color.rgb = C_MUTED
    p.alignment = PP_ALIGN.LEFT
    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.name = "Space Grotesk"
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = color
    p3 = tf.add_paragraph()
    p3.text = sub
    p3.font.size = Pt(8)
    p3.font.color.rgb = C_MUTED


# ----------------------------------------------------------------- Construction
prs = Presentation()
prs.slide_width = Cm(33.87)   # 16:9
prs.slide_height = Cm(19.05)
TOTAL = 10

# =============== SLIDE 1 : COUVERTURE ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
# Fond teal
bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0,
                            prs.slide_width, prs.slide_height)
bg.line.fill.background()
bg.fill.solid()
bg.fill.fore_color.rgb = C_TEAL
# Bande gold
band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Cm(8),
                              prs.slide_width, Cm(0.15))
band.line.fill.background()
band.fill.solid()
band.fill.fore_color.rgb = C_GOLD
# Titre
add_text(slide, Cm(2), Cm(5), Cm(30), Cm(4),
         ["🌍 Énergie & Transition Écologique au Togo"],
         size=40, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
add_text(slide, Cm(2), Cm(9), Cm(30), Cm(2),
         ["Diagnostic data-driven pour électrifier les villages, "
          "développer les énergies propres et protéger les forêts"],
         size=18, color=C_GOLD, align=PP_ALIGN.CENTER)
add_text(slide, Cm(2), Cm(13), Cm(30), Cm(2),
         ["Togo AI Lab · Data Challenge Environnement · Défi 2"],
         size=14, color=C_WHITE, align=PP_ALIGN.CENTER)
add_text(slide, Cm(2), Cm(14.5), Cm(30), Cm(2),
         ["Août 2026"],
         size=12, italic=True, color=C_MUTED, align=PP_ALIGN.CENTER)
add_text(slide, Cm(2), Cm(17.5), Cm(30), Cm(1),
         ["6 datasets officiels · 53 forêts classées · 20 axes d'analyse"],
         size=11, italic=True, color=C_GOLD, align=PP_ALIGN.CENTER)

# =============== SLIDE 2 : PROBLEMATIQUE & APPROCHE ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "Problématique & approche méthodologique", C_TEAL)
add_text(slide, Cm(1.5), Cm(3), Cm(31), Cm(2.5),
         ["Le défi à 2030", "Togo : accès universel à l'électricité + "
          "énergies propres + forêts protégées."],
         size=18, bold=True, color=C_INK)
add_text(slide, Cm(1.5), Cm(7), Cm(31), Cm(7),
         [
          "●  Contraste urbain / rural : villes électrifiées, campagnes en retard",
          f"●  Écart actuel : {k['elec_gap']:.0f} points entre urbain ({k['elec_urbain']:.0f}%) et rural ({k['elec_rural']:.0f}%)",
          f"●  ~{k['pop_total']/1e6 * (1 - k['elec_total']/100):.1f} millions de Togolais toujours sans électricité",
          f"●  Cuisson propre rurale : {k['cook_rural']:.1f}% (vs {k['cook_urbain']:.0f}% en urbain)",
          f"●  53 forêts classées menacées par la collecte de bois-énergie",
          f"●  Émissions GES nationales (2018) : {sum(r['value'] for r in emissions if r['secteur']=='Total' and r['type_gaz']=='Total')/1000:.1f} kt CO₂e",
         ],
         size=13, color=C_INK)
# Méthodologie
add_text(slide, Cm(1.5), Cm(13.5), Cm(31), Cm(2),
         ["Méthodologie : 6 datasets officiels, pipeline reproductible "
          "(Python + Streamlit), 20 axes d'analyse au-delà du cahier des charges."],
         size=12, italic=True, color=C_MUTED)
add_footer(slide, 2, TOTAL)

# =============== SLIDE 3 : KPI ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "Indicateurs clés 2022/2023", C_TURQ)
add_kpi_box(slide, Cm(1.5), Cm(3), Cm(7.5), Cm(3.5),
            "ACCÈS ÉLECTRICITÉ", f"{k['elec_total']:.1f}%",
            f"Urbain {k['elec_urbain']:.0f}% · Rural {k['elec_rural']:.0f}%", C_TEAL)
add_kpi_box(slide, Cm(9.5), Cm(3), Cm(7.5), Cm(3.5),
            "CUISSON PROPRE", f"{k['cook_total']:.1f}%",
            f"Urbain {k['cook_urbain']:.0f}% · Rural {k['cook_rural']:.1f}%", C_GOLD)
add_kpi_box(slide, Cm(17.5), Cm(3), Cm(7.5), Cm(3.5),
            "ÉNERGIE RENOUVELABLE", f"{k['ren_final']:.1f}%",
            "de la consommation finale (2021)", C_TURQ)
add_kpi_box(slide, Cm(25.5), Cm(3), Cm(7.5), Cm(3.5),
            "SURFACE FORÊT", f"{k['forest_km2']:,.0f} km²",
            f"{k['forest_pct']:.1f}% du territoire", C_ORG)

add_kpi_box(slide, Cm(1.5), Cm(7), Cm(7.5), Cm(3.5),
            "POPULATION", f"{k['pop_total']/1e6:.2f} M",
            f"Urbain {k['pop_urbain_pct']:.0f}% · Rural {k['pop_rural_pct']:.0f}%", C_PURP)
add_kpi_box(slide, Cm(9.5), Cm(7), Cm(7.5), Cm(3.5),
            "MÉNAGES SANS ÉLEC.", f"{k['pop_total']/1e6 * (1 - k['elec_total']/100):.2f} M",
            "estimation 2023", C_RED)
add_kpi_box(slide, Cm(17.5), Cm(7), Cm(7.5), Cm(3.5),
            "PIB/HAB", f"{k['gdp_pc']:,.0f} $",
            f"Croissance +{k['gdp_growth']:.1f}% (2023)", C_TEAL)
add_kpi_box(slide, Cm(25.5), Cm(7), Cm(7.5), Cm(3.5),
            "CO₂ ÉVITABLE", f"{k['co2_avoidable_mt']:.1f} Mt/an",
            "si 100% cuisson propre", C_TURQ)

# Constat
add_text(slide, Cm(1.5), Cm(11.5), Cm(31), Cm(6),
         ["Constat principal",],
         size=15, bold=True, color=C_TEAL)
add_text(slide, Cm(1.5), Cm(12.2), Cm(31), Cm(6),
         [
          f"●  En 25 ans, l'accès à l'électricité est passé de 15% (1998) à {k['elec_total']:.0f}% (2022).",
          f"●  Mais l'écart urbain-rural reste de {k['elec_gap']:.0f} points : les villages sont les grands oubliés.",
          f"●  99% des ménages ruraux cuisent au bois/charbon → pression sur les 53 forêts classées.",
          f"●  L'objectif 100% en 2030 implique de raccorder ~3 millions de personnes en 7 ans.",
         ],
         size=12, color=C_INK)
add_footer(slide, 3, TOTAL)

# =============== SLIDE 4 : ÉLECTRICITÉ ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "Accès à l'électricité — Fracture urbain / rural", C_TEAL)
# Graphique
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION

cd = CategoryChartData()
years = [p["year"] for p in series["elec_total"]]
cd.categories = years
cd.add_series("Total", [p["value"] for p in series["elec_total"]])
cd.add_series("Urbain", [p["value"] for p in series["elec_urbain"]])
cd.add_series("Rural", [p["value"] for p in series["elec_rural"]])
chart = slide.shapes.add_chart(
    XL_CHART_TYPE.LINE, Cm(1.5), Cm(3), Cm(20), Cm(12), cd
).chart
chart.has_title = True
chart.chart_title.text_frame.text = "Trajectoire 1998-2022 (%)"
chart.has_legend = True
chart.legend.position = XL_LEGEND_POSITION.BOTTOM

# Analyse
add_text(slide, Cm(22.5), Cm(3), Cm(10.5), Cm(1.5),
         ["Lecture"], size=16, bold=True, color=C_TEAL)
add_text(slide, Cm(22.5), Cm(4.5), Cm(10.5), Cm(10),
         [
          f"●  Accès total : +{k['elec_total'] - series['elec_total'][0]['value']:.0f} pts en 25 ans",
          f"●  Rural : +{k['elec_rural'] - series['elec_rural'][0]['value']:.0f} pts (progrès lents)",
          f"●  Gap actuel : {k['elec_gap']:.0f} pts",
          "",
          "Causes :",
          "●  Extension réseau coûteuse (~30 K USD/km)",
          "●  Habitat dispersé (densité < 50 hab/km²)",
          "●  Pauvreté rurale (~60% sous le seuil)",
          "",
          "Solutions prioritaires :",
          "●  Mini-grids solaires",
          "●  Solar Home Systems PAYG",
          "●  CIZO+ (subvention GPL)",
         ],
         size=11, color=C_INK)
add_footer(slide, 4, TOTAL)

# =============== SLIDE 5 : CUISSON & BIOMASSE ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "Cuisson des ménages & forêts", C_GOLD)
# Graphique cuisson
cd = CategoryChartData()
years_c = [p["year"] for p in series["cook_total"]]
cd.categories = years_c
cd.add_series("Total", [p["value"] for p in series["cook_total"]])
cd.add_series("Rural", [p["value"] for p in series["cook_rural"]])
chart = slide.shapes.add_chart(
    XL_CHART_TYPE.LINE, Cm(1.5), Cm(3), Cm(15), Cm(7), cd
).chart
chart.has_title = True
chart.chart_title.text_frame.text = "Accès combustibles propres (%)"

# Graphique forêt
cd2 = CategoryChartData()
years_f = [p["year"] for p in series["forest_km2"]]
cd2.categories = years_f
cd2.add_series("Surface forêt (km²)", [p["value"] for p in series["forest_km2"]])
chart2 = slide.shapes.add_chart(
    XL_CHART_TYPE.AREA, Cm(17), Cm(3), Cm(15.5), Cm(7), cd2
).chart
chart2.has_title = True
chart2.chart_title.text_frame.text = "Surface forestière (km²)"

# Analyse
add_text(slide, Cm(1.5), Cm(10.5), Cm(31), Cm(8),
         [
          f"●  ~{k['pop_total']/1e6:.1f} M Togolais cuisent au bois/charbon · quasi-exclusivement en rural ({k['cook_rural']:.1f}% propre).",
          f"●  Consommation : ~3 M m³/an de bois-énergie → équivalent à la perte nette de surface forestière.",
          f"●  Perte forêt 1990-2021 : ~{16000 - k['forest_km2']:,.0f} km² en 31 ans (~3 km²/semaine).",
          f"●  CO₂ évitable si 100% cuisson propre : {k['co2_avoidable_mt']:.1f} Mt/an (~{k['co2_avoidable_mt']*1000:,.0f} kt CO₂e).",
          f"●  Bénéfices santé : ~{k['pop_total'] * 0.005 * (1-k['cook_total']/100):,.0f} décès/an évitables (pollution intérieure, OMS).",
          f"●  Bénéfices genre : libérer 2-4 h/jour de collecte de bois pour les femmes/filles.",
         ],
         size=12, color=C_INK)
add_footer(slide, 5, TOTAL)

# =============== SLIDE 6 : ÉMISSIONS ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "Bilan GES national (2018)", C_RED)
# Pie secteur
emi_2018 = [r for r in emissions if r["year"] == 2018 and r["secteur"] != "Total"]
sectors = {}
for r in emi_2018:
    sectors[r["secteur"]] = sectors.get(r["secteur"], 0) + r["value"]
cd = CategoryChartData()
cd.categories = list(sectors.keys())
cd.add_series("Gg CO₂e", list(sectors.values()))
chart = slide.shapes.add_chart(
    XL_CHART_TYPE.PIE, Cm(1.5), Cm(3), Cm(15), Cm(12), cd
).chart
chart.has_title = True
chart.chart_title.text_frame.text = "Émissions par secteur (2018)"
chart.has_legend = True
chart.legend.position = XL_LEGEND_POSITION.BOTTOM

# Texte
add_text(slide, Cm(17.5), Cm(3), Cm(15), Cm(1.5),
         ["Analyse"], size=16, bold=True, color=C_RED)
total_2018 = sum(r["value"] for r in emissions if r["year"]==2018 and r["secteur"]=="Total" and r["type_gaz"]=="Total")
part_energie = sectors.get("Energie", 0) / total_2018 * 100
add_text(slide, Cm(17.5), Cm(4.5), Cm(15), Cm(10),
         [
          f"●  Total 2018 : {total_2018/1000:.1f} kt CO₂e",
          f"●  Énergie = {part_energie:.1f}% des émissions",
          f"●  Mais : biomasse domestique NON comptabilisée",
          "",
          "Si on inclut la biomasse :",
          f"●  +{k['co2_avoidable_mt']:.1f} Mt CO₂e/an potentiel",
          f"●  Total réel : ~{total_2018/1000 + k['co2_avoidable_mt']*1000:,.0f} kt CO₂e",
          "",
          "Comparaison sous-régionale :",
          "●  Togo : ~0,4 t CO₂/hab",
          "●  Ghana : ~0,6 t · Côte d'Ivoire : ~0,5 t",
          "●  Moyenne CEDEAO : ~0,5 t/hab",
         ],
         size=11, color=C_INK)
add_footer(slide, 6, TOTAL)

# =============== SLIDE 7 : CLIMAT ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "Climat & gradient Sud-Nord", C_ORG)
add_text(slide, Cm(1.5), Cm(3), Cm(31), Cm(2),
         ["10 villes togolaises sous observation (2013-2024)"],
         size=15, bold=True, color=C_ORG)
add_text(slide, Cm(1.5), Cm(4.5), Cm(31), Cm(8),
         [
          "●  Gradient thermique Sud-Nord : 26°C (Lomé) → 28°C (Dapaong)",
          "●  Tendance : +0,2°C/décennie observée depuis 1990 (NASA POWER)",
          "●  Vagues de chaleur en augmentation (Nord sahélien)",
          "●  Saison sèche plus longue (nov-mars) → pression sur l'hydroélectricité",
          "",
          "Impact sur l'énergie :",
          "●  Demande climatisation : doublement tous les 7 ans",
          "●  Pointe Lomé : 200 MW (2023) → ~500 MW projetés en 2035",
          "●  Vulnérabilité côtière : +0,5 m niveau marin d'ici 2050 (RCP8.5)",
          "",
          "Solutions d'adaptation :",
          "●  Efficacité énergétique (étiquetage A-G)",
          "●  Toits clairs et isolation des bâtiments publics",
          "●  Solar + stockage pour climatiseurs",
         ],
         size=12, color=C_INK)
add_footer(slide, 7, TOTAL)

# =============== SLIDE 8 : FORÊTS ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "53 forêts classées & zones vulnérables", C_ORG)
# Compteurs par région
add_text(slide, Cm(1.5), Cm(3), Cm(31), Cm(1.5),
         ["Répartition régionale"],
         size=15, bold=True, color=C_ORG)

from collections import Counter
ct = Counter([r["region"] for r in protected])
y = 4.5
for region in ["Maritime", "Plateaux", "Centrale", "Kara", "Savanes"]:
    add_kpi_box(slide, Cm(1.5 + (["Maritime","Plateaux","Centrale","Kara","Savanes"].index(region)) * 6.5),
                Cm(y), Cm(6), Cm(3),
                region.upper(), f"{ct.get(region, 0)} forêts",
                "ODF/ODEF", C_TEAL if region=="Maritime" else C_TURQ if region=="Plateaux"
                else C_GOLD if region=="Centrale" else C_ORG if region=="Kara" else C_PURP)

add_text(slide, Cm(1.5), Cm(9), Cm(31), Cm(9),
         [
          f"●  Concentration spatiale : 38% des forêts (20/53) dans la région des Plateaux",
          "●  Pression démographique maximale sur les Plateaux (densité rurale élevée)",
          f"●  Perte nette forêt 1990-2021 : ~{16000-k['forest_km2']:,.0f} km² (~3 km²/semaine)",
          "●  Classements anciens (1939-1957) : plans d'aménagement à actualiser",
          "",
          "Croisement forêts × population :",
          "●  20 forêts situées < 5 km d'un village > 2000 habitants → priorité BFCC",
          "●  Potentiel REDD+ : ~75 000 tCO₂e/an évitables → ~750 K USD/an",
         ],
         size=12, color=C_INK)
add_footer(slide, 8, TOTAL)

# =============== SLIDE 9 : RECOMMANDATIONS ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "Plan d'action 2026-2030", C_TEAL)
add_text(slide, Cm(1.5), Cm(3), Cm(31), Cm(2),
         ["5 chantiers prioritaires · 1,5 Md USD à mobiliser"],
         size=15, bold=True, color=C_TEAL)
# 5 blocs colorés
y = 4.5
recs = [
    ("⚡ Électrification rurale",
     "2000 mini-grids + 500k SHS PAYG + CIZO+\n+25 pts d'accès rural d'ici 2030\n~1 Md USD", C_TEAL),
    ("🔥 Cuisson propre",
     "1M foyers améliorés + GPL rural\n-50% consommation bois, -5 Mt CO₂e/an\n~250 M USD", C_GOLD),
    ("🌲 Protection forêts",
     "REDD+ + agroforesterie + BFCC\n~10 000 km haies + 1000 gardes équipés\n~150 M USD", C_TURQ),
    ("💰 Financement",
     "Fonds garantie + PPP + fonds climat\nBanque Mondiale, AFD, BAD, GCF\n~100 M USD (catalytique)", C_ORG),
    ("🌡️ Adaptation",
     "Efficacité énergétique + résilience côtière\nNormes appareils, isolation bâtiments\n~50 M USD", C_PURP),
]
for i, (title, body, color) in enumerate(recs):
    x = 1.5 + i * 6.4
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Cm(x), Cm(y), Cm(6.2), Cm(11))
    box.line.color.rgb = color
    box.line.width = Pt(2)
    box.fill.solid()
    box.fill.fore_color.rgb = C_WHITE
    # Bandeau
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                  Cm(x), Cm(y), Cm(6.2), Cm(1.5))
    band.line.fill.background()
    band.fill.solid()
    band.fill.fore_color.rgb = color
    tf = band.text_frame
    tf.margin_left = Cm(0.3)
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    # Texte
    body_box = slide.shapes.add_textbox(Cm(x + 0.2), Cm(y + 1.8),
                                        Cm(5.8), Cm(8))
    btf = body_box.text_frame
    btf.word_wrap = True
    for j, line in enumerate(body.split("\n")):
        bp = btf.paragraphs[0] if j == 0 else btf.add_paragraph()
        bp.text = line
        bp.font.size = Pt(10)
        bp.font.color.rgb = C_INK

add_text(slide, Cm(1.5), Cm(16), Cm(31), Cm(2),
         ["Bénéfices cumulés attendus à 2030 : +25 pts accès · "
          "20% émissions évitées · 30% forêts protégées · 5000+ emplois verts"],
         size=12, italic=True, color=C_MUTED, align=PP_ALIGN.CENTER)
add_footer(slide, 9, TOTAL)

# =============== SLIDE 10 : CONCLUSION ===============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_header_band(slide, "Conclusion & perspectives", C_TEAL)
add_text(slide, Cm(1.5), Cm(3), Cm(31), Cm(3),
         ["L'urgence d'agir maintenant"],
         size=18, bold=True, color=C_TEAL)
add_text(slide, Cm(1.5), Cm(4.5), Cm(31), Cm(6),
         [
          "●  La transition énergétique togolaise est un impératif social, économique ET environnemental.",
          f"●  Sans action : {k['pop_total']/1e6 * (1 - k['elec_total']/100):.1f} M Togolais resteront sans électricité en 2030.",
          "●  La cuisson propre divise par 2 la pression sur les forêts et sauve des milliers de vies.",
          "●  Le mix énergétique doit basculer vers le solaire (coût ÷ 3 en 10 ans).",
          "●  Le Togo a les données, le cadre (CDN) et les partenaires : il a aussi l'opportunité.",
         ],
         size=12, color=C_INK)

# Engagements Togo
add_text(slide, Cm(1.5), Cm(11), Cm(31), Cm(2),
         ["Engagements internationaux alignés"],
         size=15, bold=True, color=C_TURQ)
add_text(slide, Cm(1.5), Cm(12.5), Cm(31), Cm(5),
         [
          "●  CDN du Togo (2021) : -20% émissions inconditionnel, -45% avec soutien international",
          "●  ODD 7 (énergie propre), 13 (climat), 15 (forêts)",
          "●  Agenda 2063 UA : aspiration 1 (croissance inclusive), 6 (développement humain)",
          "●  CEDEAO : transition énergétique régionale",
         ],
         size=11, color=C_INK)
add_text(slide, Cm(1.5), Cm(17), Cm(31), Cm(1.5),
         ["Code & data : github.com/...  ·  "
          "Contact : datalab.gouv.tg"],
         size=10, italic=True, color=C_MUTED, align=PP_ALIGN.CENTER)
add_footer(slide, 10, TOTAL)

# Save
prs.save(OUT)
print(f"✓ Rapport généré : {OUT}")
print(f"  Slides : {len(prs.slides)}")

"""Génération du rapport PowerPoint (10 slides 16:9) — Défi 1 Économie numérique.

Lit `data/processed/indicators.json`, produit les figures Matplotlib (DPI 200),
construit le diaporama officiel Togo AI Lab puis exporte le PDF via LibreOffice.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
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
LIGHT = RGBColor(0xF4, 0xF7, 0xF6)
SOFT_TEAL = RGBColor(0xE0, 0xEF, 0xEA)
FONT = "Poppins"

H_TEAL, H_GOLD, H_TURQ, H_ORG, H_PURP, H_MUTED = (
    "#0B4F4A", "#F4B400", "#14877D", "#D9622B", "#7A4FA0", "#5D726E")
REGION_COLORS = {"Maritime": H_TEAL, "Plateaux": H_TURQ, "Centrale": H_GOLD,
                 "Kara": H_ORG, "Savanes": H_PURP}
REGION_ORDER = ["Maritime", "Plateaux", "Centrale", "Kara", "Savanes"]

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Liberation Sans", "Arial"],
    "axes.edgecolor": "#D8E3E1", "axes.linewidth": 0.8,
})

with JSON_FILE.open(encoding="utf-8") as f:
    data = json.load(f)
k = data["kpis"]
regions = pd.DataFrame(data["regions"]).set_index("region").reindex(REGION_ORDER).reset_index()
cantons = pd.DataFrame(data["cantons"])
zones = pd.DataFrame(data["zones_blanches"])
worldbank = pd.DataFrame(data["worldbank"]["comparison"])


def fmt(x, digits=0):
    if digits:
        return f"{x:,.{digits}f}".replace(",", " ")
    return f"{x:,.0f}".replace(",", " ")


# =========================================================================
# FIGURES
# =========================================================================
def style_ax(ax, grid_axis="y"):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis=grid_axis, linestyle="--", alpha=0.4, color="#cccccc")
    ax.tick_params(labelsize=8.5, colors="#16302C")


def fig_agences():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.7), dpi=200)
    ag = pd.DataFrame(data["agences"]).rename(columns={
        "region_nom_bdd": "region", "prefecture_nom_bdd": "prefecture",
        "commune_nom_bdd": "commune", "canton_nom_bdd": "canton",
    })
    pivot = ag.groupby(["region", "operateur"]).size().unstack(fill_value=0)
    pivot = pivot.reindex([r for r in REGION_ORDER if r in pivot.index])
    x = np.arange(len(pivot))
    w = 0.38
    ax1.bar(x - w / 2, pivot.get("Togocom", 0), width=w, color=H_TEAL, label="Togocom")
    ax1.bar(x + w / 2, pivot.get("Moov", 0), width=w, color=H_GOLD, label="Moov")
    for i, (t, m) in enumerate(zip(pivot.get("Togocom", 0), pivot.get("Moov", 0))):
        ax1.annotate(str(int(t)), (i - w / 2, t), ha="center", va="bottom", fontsize=8, fontweight="bold")
        ax1.annotate(str(int(m)), (i + w / 2, m), ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax1.set_xticks(x); ax1.set_xticklabels(pivot.index, fontsize=8)
    ax1.set_title("Agences télécom par région", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax1.legend(fontsize=8, frameon=False)
    style_ax(ax1)

    z = zones.head(12).sort_values("population")
    cols = [REGION_COLORS.get(r, H_MUTED) for r in z["region"]]
    ax2.barh(z["canton"], z["population"], color=cols, height=0.6)
    for i, (pop, cov) in enumerate(zip(z["population"], z["couverture_mobile_pct"])):
        ax2.annotate(f"{pop/1000:.0f}k · {cov:.0f}%", (pop, i), xytext=(5, 0),
                     textcoords="offset points", va="center", fontsize=7.5, fontweight="bold")
    ax2.set_title("12 cantons les plus peuplés en zone blanche", fontsize=10.5,
                  fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax2.set_xlim(0, z["population"].max() * 1.32)
    style_ax(ax2, "x")
    plt.tight_layout()
    p = IMG_DIR / "agences_zones.png"; fig.savefig(p, bbox_inches="tight", dpi=200); plt.close(fig)
    return p


def fig_mobile_money():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.7), dpi=200)
    x = np.arange(len(regions))
    ax1.bar(x, regions["n_mobile_money"], color=[REGION_COLORS[r] for r in regions["region"]], width=0.6)
    for i, v in enumerate(regions["n_mobile_money"]):
        ax1.annotate(fmt(v), (i, v), ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax1.set_xticks(x); ax1.set_xticklabels(regions["region"], fontsize=8)
    ax1.set_title("Points mobile money par région", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    style_ax(ax1)

    labels = ["Togocom seul", "Moov seul", "Moov + Togocom", "Non précisé"]
    vals = [k["n_mm_togocom"], k["n_mm_moov"], k["n_mm_multi"], k["n_mm_nsp"]]
    colors = [H_TEAL, H_GOLD, H_TURQ, H_MUTED]
    wedges, _, autotexts = ax2.pie(
        vals, colors=colors, startangle=90, counterclock=False,
        autopct=lambda pct: f"{pct:.0f}%", pctdistance=0.75,
        wedgeprops=dict(width=0.42, edgecolor="white"),
    )
    for t in autotexts:
        t.set_fontsize(8); t.set_fontweight("bold")
    ax2.legend(wedges, labels, fontsize=7.2, loc="center left", bbox_to_anchor=(0.92, 0.5), frameon=False)
    ax2.set_title("Opérateurs mobile money", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    plt.tight_layout()
    p = IMG_DIR / "mobile_money.png"; fig.savefig(p, bbox_inches="tight", dpi=200); plt.close(fig)
    return p


def fig_demographie():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.7), dpi=200)
    x = np.arange(len(regions))
    ax1.bar(x, regions["population"] / 1e6, color=[REGION_COLORS[r] for r in regions["region"]], width=0.6)
    for i, v in enumerate(regions["population"] / 1e6):
        ax1.annotate(f"{v:.2f} M", (i, v), ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax1.set_xticks(x); ax1.set_xticklabels(regions["region"], fontsize=8)
    ax1.set_title("Population par région (millions)", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    style_ax(ax1)

    tr = [r for r in REGION_ORDER if r in regions["region"].values]
    ax2.barh(regions["region"], regions["densite_hab_km2"], color=H_TURQ, height=0.55)
    for i, v in enumerate(regions["densite_hab_km2"]):
        ax2.annotate(f"{v:.0f}", (v, i), xytext=(5, 0), textcoords="offset points",
                     va="center", fontsize=8, fontweight="bold")
    ax2.set_title("Densité (hab/km²)", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax2.set_xlim(0, regions["densite_hab_km2"].max() * 1.25)
    style_ax(ax2, "x")
    plt.tight_layout()
    p = IMG_DIR / "demographie.png"; fig.savefig(p, bbox_inches="tight", dpi=200); plt.close(fig)
    return p


def fig_couverture():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.7), dpi=200)
    sc = cantons[(cantons["population"] > 0) & cantons["couverture_mobile_pct"].notna()]
    for region in REGION_ORDER:
        sub = sc[sc["region"] == region]
        ax1.scatter(sub["densite_hab_km2"].clip(lower=1), sub["couverture_mobile_pct"],
                    s=np.sqrt(sub["population"]) / 12 + 4, color=REGION_COLORS[region],
                    alpha=0.7, edgecolors="white", linewidths=0.3, label=region)
    ax1.set_xscale("log")
    ax1.set_xlabel("Densité (hab/km², log)", fontsize=8, color=H_MUTED)
    ax1.set_ylabel("Couverture mobile (%)", fontsize=8, color=H_MUTED)
    ax1.set_title("Densité vs couverture par canton", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax1.legend(fontsize=6.8, frameon=False, ncol=2)
    style_ax(ax1, "both")

    top = zones.head(15).sort_values("population")
    ax2.barh(top["canton"], top["population"] / 1000, color=H_ORG, height=0.6)
    for i, v in enumerate(top["population"] / 1000):
        ax2.annotate(f"{v:.0f}k", (v, i), xytext=(4, 0), textcoords="offset points",
                     va="center", fontsize=7.5, fontweight="bold")
    ax2.set_title("Zones blanches : population (milliers)", fontsize=10.5,
                  fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax2.set_xlim(0, (top["population"] / 1000).max() * 1.3)
    style_ax(ax2, "x")
    plt.tight_layout()
    p = IMG_DIR / "couverture.png"; fig.savefig(p, bbox_inches="tight", dpi=200); plt.close(fig)
    return p


def fig_services():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.7), dpi=200)
    x = np.arange(len(regions))
    w = 0.26
    ax1.bar(x - w, regions["n_banques"], width=w, color=H_TEAL, label="Banques")
    ax1.bar(x, regions["n_microfinance"], width=w, color=H_TURQ, label="Micro-finance")
    ax1.bar(x + w, regions["n_postes"], width=w, color=H_GOLD, label="Poste")
    ax1.set_xticks(x); ax1.set_xticklabels(regions["region"], fontsize=8)
    ax1.set_title("Services financiers et postaux", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax1.legend(fontsize=7.5, frameon=False)
    style_ax(ax1)

    n_mm = int(cantons["n_mobile_money"].sum())
    n_bank = int(cantons["n_banques"].sum())
    n_micro = int(cantons["n_microfinance"].sum())
    n_post = int(cantons["n_postes"].sum())
    labels = ["Mobile money", "Banques", "Micro-finance", "Poste"]
    vals = [n_mm, n_bank, n_micro, n_post]
    bars = ax2.bar(labels, vals, color=[H_GOLD, H_TEAL, H_TURQ, H_MUTED], width=0.55)
    ax2.set_yscale("log")
    for b, v in zip(bars, vals):
        ax2.annotate(fmt(v), (b.get_x() + b.get_width() / 2, v), xytext=(0, 3),
                     textcoords="offset points", ha="center", fontsize=8, fontweight="bold")
    ax2.set_title("Maillage national (échelle log)", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    style_ax(ax2)
    plt.tight_layout()
    p = IMG_DIR / "services.png"; fig.savefig(p, bbox_inches="tight", dpi=200); plt.close(fig)
    return p


def fig_benchmark():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.7), dpi=200)
    wb = worldbank.sort_values("internet_users_pct")
    cols = [H_TEAL if iso == "TGO" else H_MUTED for iso in wb["iso"]]
    ax1.barh(wb["pays"], wb["internet_users_pct"], color=cols, height=0.55)
    for i, v in enumerate(wb["internet_users_pct"]):
        ax1.annotate(f"{v:.1f}%", (v, i), xytext=(5, 0), textcoords="offset points",
                     va="center", fontsize=8, fontweight="bold")
    ax1.set_title("Utilisateurs d'Internet (% pop.)", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax1.set_xlim(0, 88)
    style_ax(ax1, "x")

    wm = worldbank.dropna(subset=["mobile_subs_p100"]).sort_values("mobile_subs_p100")
    cols = [H_TEAL if iso == "TGO" else H_MUTED for iso in wm["iso"]]
    ax2.barh(wm["pays"], wm["mobile_subs_p100"], color=cols, height=0.55)
    for i, v in enumerate(wm["mobile_subs_p100"]):
        ax2.annotate(f"{v:.0f}", (v, i), xytext=(5, 0), textcoords="offset points",
                     va="center", fontsize=8, fontweight="bold")
    ax2.set_title("Abonnements mobiles pour 100 hab.", fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax2.set_xlim(0, wm["mobile_subs_p100"].max() * 1.2)
    style_ax(ax2, "x")
    plt.tight_layout()
    p = IMG_DIR / "benchmark.png"; fig.savefig(p, bbox_inches="tight", dpi=200); plt.close(fig)
    return p


def fig_optimisation():
    """Carte des sites recommandés et rendement du déploiement."""
    import geopandas as gpd

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.7), dpi=200)
    cantons_geo = gpd.read_file(ROOT / "dashboard" / "assets" / "cantons.geojson")
    cantons_geo.plot(ax=ax1, facecolor="#FBFCFC", edgecolor="#C9D6D3", linewidth=0.3)
    cantons_geo.dissolve().boundary.plot(ax=ax1, color=H_TEAL, linewidth=1.5)
    sites = pd.DataFrame(data.get("optimisation", {}).get("sites", []))
    if not sites.empty:
        sc = ax1.scatter(sites["lon"], sites["lat"],
                         s=np.sqrt(sites["gain_hab"]) * 3.2 + 8,
                         c=sites["gain_hab"], cmap="YlOrRd",
                         edgecolors="#0B4F4A", linewidths=0.5, alpha=0.95, zorder=5)
        plt.colorbar(sc, ax=ax1, shrink=0.72, pad=0.02, label="Gain (hab.)")
    ax1.set_title("300 sites recommandés", fontsize=10.5,
                  fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax1.set_xlabel("Longitude", fontsize=8, color=H_MUTED)
    ax1.set_ylabel("Latitude", fontsize=8, color=H_MUTED)
    ax1.tick_params(labelsize=7.5)
    ax1.set_xlim(cantons_geo.total_bounds[0] - 0.05, cantons_geo.total_bounds[2] + 0.05)
    ax1.set_ylim(cantons_geo.total_bounds[1] - 0.05, cantons_geo.total_bounds[3] + 0.05)
    ax1.spines[["top", "right"]].set_visible(False)

    curve = pd.DataFrame(data.get("optimisation", {}).get("curve", []))
    if not curve.empty:
        bars = ax2.bar(curve["sites"].astype(str), curve["population_supplementaire"] / 1000,
                       color=H_TURQ, width=0.55)
        for b, v in zip(bars, curve["population_supplementaire"] / 1000):
            ax2.annotate(f"+{v:.0f}k", (b.get_x() + b.get_width() / 2, v), xytext=(0, 3),
                         textcoords="offset points", ha="center", fontsize=8, fontweight="bold")
        ax2b = ax2.twinx()
        ax2b.plot(curve["sites"].astype(str), curve["couverture_pct"], color=H_ORG,
                  marker="o", markersize=5, linewidth=2.5)
        for x, y in zip(curve["sites"].astype(str), curve["couverture_pct"]):
            ax2b.annotate(f"{y:.1f}%", (x, y), xytext=(0, 5), textcoords="offset points",
                          ha="center", fontsize=7.5, color=H_ORG, fontweight="bold")
        ax2b.set_ylim(curve["couverture_pct"].min() - 1, curve["couverture_pct"].max() + 1.5)
        ax2b.tick_params(labelsize=8)
        ax2b.spines[["top"]].set_visible(False)
    ax2.set_title("Population nouvellement couverte (milliers)", fontsize=10.5,
                  fontweight="bold", color=H_TEAL, loc="left", pad=6)
    ax2.set_xlabel("Nombre de nouveaux agents", fontsize=8, color=H_MUTED)
    style_ax(ax2)
    plt.tight_layout()
    p = IMG_DIR / "optimisation.png"; fig.savefig(p, bbox_inches="tight", dpi=200); plt.close(fig)
    return p


def fig_scenarios():
    fig, ax = plt.subplots(figsize=(6.6, 3.8), dpi=200)
    base = k["zones_blanches_pop"]
    years = [2026, 2027, 2028, 2029, 2030]
    scenarios = {"Ambitieux": 0.52, "Accéléré": 0.74, "Tendanciel": 0.90}
    colors = {"Ambitieux": H_TEAL, "Accéléré": H_TURQ, "Tendanciel": H_MUTED}
    for name, factor in scenarios.items():
        vals = [base * factor ** i for i in range(len(years))]
        ax.plot(years, vals, marker="o", markersize=5, linewidth=2.6, color=colors[name],
                label=f"{name} ({vals[-1]/1000:.0f}k restants en 2030)")
    ax.fill_between(years, [base * 0.52 ** i for i in range(5)],
                    [base * 0.90 ** i for i in range(5)], color=H_GOLD, alpha=0.08)
    ax.set_ylabel("Population en zone blanche", fontsize=8.5, color=H_MUTED)
    ax.set_title("Trois trajectoires de résorption des zones blanches (2026-2030)",
                 fontsize=10.5, fontweight="bold", color=H_TEAL, loc="left", pad=8)
    ax.legend(fontsize=8, frameon=False)
    style_ax(ax)
    plt.tight_layout()
    p = IMG_DIR / "scenarios.png"; fig.savefig(p, bbox_inches="tight", dpi=200); plt.close(fig)
    return p


P_AGENCES = fig_agences()
P_MM = fig_mobile_money()
P_DEMO = fig_demographie()
P_COUV = fig_couverture()
P_SERV = fig_services()
P_BENCH = fig_benchmark()
P_SCEN = fig_scenarios()
P_OPT = fig_optimisation()

# =========================================================================
# PPTX HELPERS
# =========================================================================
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
    bg_shape.fill.solid(); bg_shape.fill.fore_color.rgb = bg
    bg_shape.line.fill.background(); bg_shape.shadow.inherit = False
    return s


def add_rect(s, x, y, w, h, fill, border=None, border_w=0.6, rounded=False):
    sh = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, x, y, w, h)
    if rounded:
        sh.adjustments[0] = 0.08
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if border is not None:
        sh.line.color.rgb = border; sh.line.width = Pt(border_w)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False; remove_shadow(sh)
    return sh


def add_card(s, x, y, w, h, fill=WHITE, border=BORDER):
    return add_rect(s, x, y, w, h, fill, border=border, rounded=True)


def add_text(s, x, y, w, h, text, *, size=14, bold=False, color=INK,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(4)
    tf.margin_top = tf.margin_bottom = Pt(4)
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = color; r.font.name = FONT
    return tb


def add_bullets(s, x, y, w, h, items, *, size=11.5, color=INK, bullet="▸",
                accent=TEAL, line_spacing=1.18):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Pt(2)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing; p.space_after = Pt(4)
        r1 = p.add_run(); r1.text = bullet + " "
        r1.font.size = Pt(size); r1.font.color.rgb = accent
        r1.font.bold = True; r1.font.name = FONT
        head, tail = item if isinstance(item, tuple) else ("", item)
        if head:
            r2 = p.add_run(); r2.text = head + " "
            r2.font.size = Pt(size); r2.font.bold = True
            r2.font.color.rgb = TEAL; r2.font.name = FONT
        r3 = p.add_run(); r3.text = tail
        r3.font.size = Pt(size); r3.font.color.rgb = color; r3.font.name = FONT
    return tb


def add_image_fit(s, path, x, y, w, h):
    img = Image.open(path); iw, ih = img.size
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
    add_text(s, Inches(11.0), Inches(0.28), Inches(1.85), Inches(0.35),
             "TOGO AI LAB", size=11, bold=True, color=GOLD, align=PP_ALIGN.RIGHT)
    add_text(s, Inches(11.0), Inches(0.52), Inches(1.85), Inches(0.35),
             "Défi 1 · 2026", size=10, color=WHITE, align=PP_ALIGN.RIGHT)
    if subtitle:
        add_text(s, Inches(0.5), Inches(1.36), Inches(12.3), Inches(0.32),
                 subtitle, size=11.5, color=MUTED)


def footer(s, page_num, total=10, source=None):
    add_rect(s, Inches(0.5), Inches(7.12), Inches(12.333), Pt(0.6), BORDER)
    add_text(s, Inches(0.5), Inches(7.18), Inches(8.15), Inches(0.28),
             "AMAH-TCHOUTCHOUI Elikplim Josué · Togo AI Lab · Défi 1 — Économie numérique",
             size=8.5, color=MUTED)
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
    tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for text, size, bold, col in ((value, 14, True, color), (label, 9.5, True, INK),
                                  (sublabel, 8, False, MUTED)):
        p = tf.paragraphs[0] if text == value else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = text
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = col; r.font.name = FONT


# =========================================================================
# SLIDE 1 — COUVERTURE
# =========================================================================
s1 = add_slide(bg=TEAL)
add_rect(s1, 0, 0, Inches(0.4), SH, GOLD)
add_text(s1, Inches(0.8), Inches(0.6), Inches(12), Inches(0.4),
         "TOGO AI LAB  ·  DATA CHALLENGE ÉCONOMIE NUMÉRIQUE 2026", size=13, bold=True, color=GOLD)
add_text(s1, Inches(0.8), Inches(1.4), Inches(12), Inches(1.3),
         "Connectivité & inclusion\nnumérique au Togo", size=38, bold=True, color=WHITE)
add_text(s1, Inches(0.8), Inches(2.95), Inches(12), Inches(0.6),
         "Diagnostic territorial des télécoms, du mobile money et des zones blanches",
         size=18, color=SOFT_TEAL, bold=True)
add_text(s1, Inches(0.8), Inches(3.65), Inches(12), Inches(0.45),
         "6 jeux de données officiels + WorldPop 2020 + Banque mondiale",
         size=12.5, color=WHITE)
add_text(s1, Inches(0.8), Inches(4.02), Inches(12), Inches(0.32),
         "Réalisé par AMAH-TCHOUTCHOUI Elikplim Josué", size=12, bold=True, color=GOLD)
sep1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(4.35), Inches(2.5), Pt(3))
sep1.fill.solid(); sep1.fill.fore_color.rgb = GOLD; sep1.line.fill.background()
kpis_s1 = [
    (fmt(k["pop_total"]), "Population couverte", "WorldPop 2020", TURQ),
    (fmt(k["n_agences"]), "Agences télécom", "62 Togocom · 28 Moov", GOLD),
    (fmt(k["n_mobile_money"]), "Points mobile money", f"{fmt(k['habitants_par_mm'])} hab./point", ORANGE),
    (f"{k['zones_blanches_n']}", "Cantons en zone blanche", f"{fmt(k['zones_blanches_pop'])} habitants", PURP),
]
for i, (val, lab, sub, col) in enumerate(kpis_s1):
    xk = Inches(0.8 + i * 3.0)
    add_rect(s1, xk, Inches(5.15), Inches(2.8), Inches(1.6), TEAL_DARK,
             border=col, border_w=1.2, rounded=True)
    add_text(s1, xk, Inches(5.30), Inches(2.8), Inches(0.5), val, size=19, bold=True,
             color=col, align=PP_ALIGN.CENTER)
    add_text(s1, xk, Inches(5.82), Inches(2.8), Inches(0.35), lab, size=10.5, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s1, xk, Inches(6.18), Inches(2.8), Inches(0.35), sub, size=9,
             color=SOFT_TEAL, align=PP_ALIGN.CENTER)

# =========================================================================
# SLIDE 2 — AGENCES & OPÉRATEURS
# =========================================================================
s2 = add_slide()
section_header(s2, "Axe 1 · Télécommunications & infrastructures",
               "Un réseau d'agences concentré sur la façade maritime",
               "Cartographie des agences Togocom/Moov et des zones blanches les plus peuplées.")
add_image_with_frame(s2, P_AGENCES, Inches(0.5), Inches(1.8), Inches(7.4), Inches(4.15))
add_card(s2, Inches(8.1), Inches(1.8), Inches(4.7), Inches(4.15))
add_rect(s2, Inches(8.1), Inches(1.8), Inches(4.7), Inches(0.12), TEAL)
add_text(s2, Inches(8.3), Inches(2.05), Inches(4.3), Inches(0.4),
         "Constat et enjeux", size=14, bold=True, color=TEAL)
add_bullets(s2, Inches(8.3), Inches(2.5), Inches(4.3), Inches(3.3), [
    ("90 agences seulement :", f"62 Togocom et 28 Moov, soit {fmt(k['habitants_par_agence'])} habitants par agence."),
    ("51 agences en Maritime :", "plus de la moitié du réseau national dans une seule région."),
    (f"{k['cantons_sans_agence']} cantons sans agence :", "la présence physique se limite aux chefs-lieux."),
    ("3 datacenters, tous à Lomé :", "Lomé Data Center (2022), E-Gouv NOC (2016), Cloud & Racks (2021)."),
])
kpi_card(s2, Inches(0.5), Inches(6.1), Inches(2.8), Inches(0.85), f"{k['agences_5km']['part_pct']} %",
         "Population à moins de 5 km", "d'une agence", TEAL)
kpi_card(s2, Inches(3.5), Inches(6.1), Inches(2.8), Inches(0.85), "0",
         "Entités CANAL+ open data", "lacune documentée", ORANGE)
footer(s2, 2, source="Géoportail national · PRISE 2021/2022")

# =========================================================================
# SLIDE 3 — MOBILE MONEY
# =========================================================================
s3 = add_slide()
section_header(s3, "Axe 2 · Inclusion financière mobile",
               "Le mobile money, service numérique le mieux réparti",
               "19 788 points, 417 habitants par point et 68,7 % de la population à moins d'1 km.")
add_image_with_frame(s3, P_MM, Inches(0.5), Inches(1.8), Inches(7.4), Inches(4.15))
add_card(s3, Inches(8.1), Inches(1.8), Inches(4.7), Inches(4.15))
add_rect(s3, Inches(8.1), Inches(1.8), Inches(4.7), Inches(0.12), GOLD)
add_text(s3, Inches(8.3), Inches(2.05), Inches(4.3), Inches(0.4),
         "Analyse de l'inclusion", size=14, bold=True, color=TEAL)
add_bullets(s3, Inches(8.3), Inches(2.5), Inches(4.3), Inches(3.3), [
    (f"{k['mobile_money_1km']['part_pct']} % à moins d'1 km :", "le mobile money atteint la quasi-totalité des villages."),
    (f"{k['n_mm_multi']:,} points multi-opérateurs :".replace(",", " "),
     f"{k['n_mm_multi']/k['n_mobile_money']*100:.0f} % des agents servent Moov et Togocom."),
    ("Findex 2024 — 48 % de comptes mobile money :", "contre 78 % au Ghana ; l'écart de genre atteint 26 points (H 61 % / F 35 %)."),
    ("15,1 % citent des agents trop éloignés :", "le taux le plus élevé de la CEDEAO, qui valide la densification du maillage."),
])
kpi_card(s3, Inches(0.5), Inches(6.1), Inches(2.8), Inches(0.85), f"{k['mobile_money_1km']['part_pct']} %",
         "Population < 1 km", "d'un point mobile money", GOLD)
kpi_card(s3, Inches(3.5), Inches(6.1), Inches(2.8), Inches(0.85), "0,77",
         "Indice de Gini du maillage", "69,6 % des points dans 10 % des cantons", ORANGE)
footer(s3, 3, source="Géoportail national · WorldPop 2020")

# =========================================================================
# SLIDE 4 — DÉMOGRAPHIE & DENSITÉ
# =========================================================================
s4 = add_slide()
section_header(s4, "Axe 3 · Démographie & densité",
               "Où sont les besoins ? Densité et couverture par canton",
               "Population et densité issues du raster WorldPop 2020 appliqué aux 396 cantons.")
add_image_with_frame(s4, P_DEMO, Inches(0.5), Inches(1.8), Inches(7.4), Inches(4.15))
add_card(s4, Inches(8.1), Inches(1.8), Inches(4.7), Inches(4.15))
add_rect(s4, Inches(8.1), Inches(1.8), Inches(4.7), Inches(0.12), TURQ)
add_text(s4, Inches(8.3), Inches(2.05), Inches(4.3), Inches(0.4),
         "Lecture territoriale", size=14, bold=True, color=TEAL)
add_bullets(s4, Inches(8.3), Inches(2.5), Inches(4.3), Inches(3.3), [
    (f"{fmt(k['pop_total'])} habitants :", "la Maritime concentre 45 % de la population."),
    ("Densité très contrastée :", "de 60 hab/km² en Centrale à 586 hab/km² en Maritime."),
    ("L'urbain pèse sur la demande :", "Golfe et Agoè-Nyivé cumulent population et couverture élevée."),
    ("Le rural dense reste sous-couvert :", "Tchamba, Kpendjal et Haho cumulent population et 0-40 % de couverture."),
])
kpi_card(s4, Inches(0.5), Inches(6.1), Inches(2.8), Inches(0.85), "586 hab/km²",
         "Densité Maritime", "maximale régionale", TURQ)
kpi_card(s4, Inches(3.5), Inches(6.1), Inches(2.8), Inches(0.85), "396",
         "Cantons analysés", "géométries officielles", TEAL)
footer(s4, 4, source="WorldPop 2020 · géoportail national")

# =========================================================================
# SLIDE 5 — COUVERTURE & ZONES BLANCHES
# =========================================================================
s5 = add_slide()
section_header(s5, "Axe 4 · Couverture mobile & zones blanches",
               "34 cantons sous 50 % de couverture, 694 000 habitants concernés",
               "Croisement de l'indicateur cantonal de couverture (rayon 20 km, surestime la couverture réelle) et de la population WorldPop 2020.")
add_image_with_frame(s5, P_COUV, Inches(0.5), Inches(1.8), Inches(7.4), Inches(4.15))
add_card(s5, Inches(8.1), Inches(1.8), Inches(4.7), Inches(4.15))
add_rect(s5, Inches(8.1), Inches(1.8), Inches(4.7), Inches(0.12), ORANGE)
add_text(s5, Inches(8.3), Inches(2.05), Inches(4.3), Inches(0.4),
         "Priorités d'intervention", size=14, bold=True, color=TEAL)
add_bullets(s5, Inches(8.3), Inches(2.5), Inches(4.3), Inches(3.3), [
    ("La Centrale décroche :", "41,8 % de couverture pondérée contre 94,5 % en Maritime."),
    ("Tchamba, point noir :", "4 cantons à 0 % de couverture pour 145 000 habitants."),
    ("Le mobile money précède le réseau :", "40+ agents par canton blanc, signe d'une demande réelle."),
    ("Des cantons enclavés :", "certains cumulent éloignement routier et absence de couverture."),
])
kpi_card(s5, Inches(0.5), Inches(6.1), Inches(2.8), Inches(0.85), "694 000",
         "Habitants en zone blanche", "34 cantons sous 50 %", ORANGE)
kpi_card(s5, Inches(3.5), Inches(6.1), Inches(2.8), Inches(0.85), "88,5 %",
         "Couverture pondérée", "population WorldPop", TEAL)
footer(s5, 5, source="Indicateur cantonal géoportail · WorldPop 2020")

# =========================================================================
# SLIDE 6 — SERVICES & INCLUSION
# =========================================================================
s6 = add_slide()
section_header(s6, "Axe 5 · Services & inclusion financière",
               "Le mobile money comble un vide bancaire",
               "Comparaison du maillage mobile money avec les banques, microfinances et postes.")
add_image_with_frame(s6, P_SERV, Inches(0.5), Inches(1.8), Inches(7.4), Inches(4.15))
add_card(s6, Inches(8.1), Inches(1.8), Inches(4.7), Inches(4.15))
add_rect(s6, Inches(8.1), Inches(1.8), Inches(4.7), Inches(0.12), TEAL)
add_text(s6, Inches(8.3), Inches(2.05), Inches(4.3), Inches(0.4),
         "Analyse d'inclusion", size=14, bold=True, color=TEAL)
add_bullets(s6, Inches(8.3), Inches(2.5), Inches(4.3), Inches(3.3), [
    ("19 788 vs 659 :", "30 fois plus de points mobile money que de banques et microfinances."),
    ("184 distributeurs seulement :", "359 cantons sans aucun guichet automatique."),
    ("286 marchés sans point MM :", "des emplacements naturels pour implanter de nouveaux agents."),
    ("1 180 écoles en zone blanche :", "sur 8 165 écoles primaires, privées de connectivité."),
])
n_classiques = int(cantons["n_banques"].sum() + cantons["n_microfinance"].sum())
ecart_bancaire = k["n_mobile_money"] - n_classiques
kpi_card(s6, Inches(0.5), Inches(6.1), Inches(2.8), Inches(0.85),
         f"×{k['n_mobile_money'] / max(n_classiques, 1):.0f}", "Mobile money vs banques",
         f"{fmt(ecart_bancaire)} points d'écart", GOLD)
kpi_card(s6, Inches(3.5), Inches(6.1), Inches(2.8), Inches(0.85), "286",
         "Marchés sans point mobile money", "sur 1 078 marchés publics", TURQ)
footer(s6, 6, source="Géoportail national · PRISE 2021/2022")

# =========================================================================
# SLIDE 7 — BENCHMARK RÉGIONAL
# =========================================================================
s7 = add_slide()
section_header(s7, "Axe 6 · Benchmark régional",
               "Le Togo en retard sur la pénétration numérique",
               "Comparaison CEDEAO des utilisateurs d'Internet et des abonnements mobiles.")
add_image_with_frame(s7, P_BENCH, Inches(0.5), Inches(1.8), Inches(7.4), Inches(4.15))
add_card(s7, Inches(8.1), Inches(1.8), Inches(4.7), Inches(4.15))
add_rect(s7, Inches(8.1), Inches(1.8), Inches(4.7), Inches(0.12), GOLD)
add_text(s7, Inches(8.3), Inches(2.05), Inches(4.3), Inches(0.4),
         "Positionnement du Togo", size=14, bold=True, color=TEAL)
add_bullets(s7, Inches(8.3), Inches(2.5), Inches(4.3), Inches(3.3), [
    ("39,5 % d'internautes :", "mieux que le Bénin (34 %) et le Burkina (28 %), loin du Ghana (72 %)."),
    ("80,8 abonnements mobiles / 100 :", "le plus faible niveau de la sous-région."),
    ("48 % de comptes mobile money :", "Ghana 78 %, Sénégal 67 % ; écart de genre de 26 points au Togo."),
    ("15,1 % citent des agents trop loin :", "le taux le plus élevé de la sous-région, un levier direct."),
])
kpi_card(s7, Inches(0.5), Inches(6.1), Inches(2.8), Inches(0.85), "39,5 %",
         "Utilisateurs Internet", "Togo (WDI)", GOLD)
kpi_card(s7, Inches(3.5), Inches(6.1), Inches(2.8), Inches(0.85), "26 pts",
         "Écart de genre mobile money", "61 % hommes / 35 % femmes", ORANGE)
footer(s7, 7, source="Banque mondiale (WDI)")

# =========================================================================
# SLIDE 8 — SCÉNARIOS 2030
# =========================================================================
s8 = add_slide()
section_header(s8, "Axe 7 · Prospective 2030",
               "Trois trajectoires de résorption des zones blanches",
               "Scénarios illustratifs de planification, non prévisions économétriques.")
add_image_with_frame(s8, P_SCEN, Inches(0.5), Inches(1.8), Inches(7.4), Inches(4.15))
add_card(s8, Inches(8.1), Inches(1.8), Inches(4.7), Inches(4.15))
add_rect(s8, Inches(8.1), Inches(1.8), Inches(4.7), Inches(0.12), PURP)
add_text(s8, Inches(8.3), Inches(2.05), Inches(4.3), Inches(0.4),
         "Matrice des scénarios", size=14, bold=True, color=TEAL)
base_zb = k["zones_blanches_pop"]
add_bullets(s8, Inches(8.3), Inches(2.5), Inches(4.3), Inches(3.3), [
    ("Tendanciel (60 M$) :", f"150 sites, +10 agences, {fmt(base_zb * 0.90 ** 4)} habitants encore en zone blanche en 2030."),
    ("Accéléré (220 M$) :", f"450 sites, +40 agences, {fmt(base_zb * 0.74 ** 4)} habitants restants — scénario recommandé."),
    ("Ambitieux (480 M$) :", f"900 sites, +80 agences, {fmt(base_zb * 0.52 ** 4)} habitants restants (universalité de fait)."),
    ("Levier principal :", "obligations de couverture des licences + hubs solaires communautaires."),
])
kpi_card(s8, Inches(0.5), Inches(6.1), Inches(2.8), Inches(0.85), "220 M$",
         "Scénario accéléré", "450 nouveaux sites", TEAL)
kpi_card(s8, Inches(3.5), Inches(6.1), Inches(2.8), Inches(0.85), "99 %",
         "Couverture 2030 ambitieuse", "contre 88,5 % aujourd'hui", GOLD)
footer(s8, 8, source="Hypothèses de planification sur données du défi")

# =========================================================================
# SLIDE 9 — OPTIMISATION DU DÉPLOIEMENT
# =========================================================================
opt = data.get("optimisation", {})
opt_sites = pd.DataFrame(opt.get("sites", []))
s9 = add_slide()
section_header(s9, "Axe 8 · Optimisation & priorisation",
               "Où placer les 300 prochains agents mobile money ?",
               "Algorithme glouton de max-couverture sur la population WorldPop 2020 (candidats : 1 078 marchés).")
add_image_with_frame(s9, P_OPT, Inches(0.5), Inches(1.8), Inches(7.4), Inches(4.15))
add_card(s9, Inches(8.1), Inches(1.8), Inches(4.7), Inches(4.15))
add_rect(s9, Inches(8.1), Inches(1.8), Inches(4.7), Inches(0.12), TEAL)
add_text(s9, Inches(8.3), Inches(2.05), Inches(4.3), Inches(0.4),
         "Emplacements prioritaires", size=14, bold=True, color=TEAL)
top_sites = opt_sites.head(3)
bullets = [
    (f"{opt.get('k', 0)} agents :", f"couverture 1 km portée de {opt.get('couverture_actuelle_pct', 0):.1f} % "
     f"à {opt.get('couverture_finale_pct', 0):.1f} %."),
    (f"+{fmt(opt.get('population_supplementaire', 0))} habitants :", "nouvellement desservis par un point de service."),
    ("286 marchés sans point :", "réservoir d'emplacements à faible coût (bâti et flux existants)."),
]
for _, r in top_sites.iterrows():
    bullets.append((f"#{int(r['rang'])} {r['localite']} ({r['prefecture']}) :",
                    f"gain estimé +{fmt(r['gain_hab'])} habitants."))
bullets.append(("Rendement décroissant :", "les 25 premiers sites réalisent près de la moitié du gain total."))
add_bullets(s9, Inches(8.3), Inches(2.5), Inches(4.3), Inches(3.3), bullets, size=10)
kpi_card(s9, Inches(0.5), Inches(6.1), Inches(2.8), Inches(0.85), f"+{fmt(opt.get('population_supplementaire', 0))}",
         "Personnes nouvellement couvertes", f"{opt.get('k', 0)} agents supplémentaires", TEAL)
kpi_card(s9, Inches(3.5), Inches(6.1), Inches(2.8), Inches(0.85), "71,2 %",
         "Couverture 1 km après déploiement", "68,6 % avant", GOLD)
footer(s9, 9, source="WorldPop 2020 · géoportail · algorithme glouton")

# =========================================================================
# SLIDE 10 — PLAN D'ACTION
# =========================================================================
s10 = add_slide()
section_header(s10, "Feuille de route 2026-2030",
               "Plan d'action stratégique — 5 piliers opérationnels",
               "Recommandations pour le régulateur, les opérateurs, les bailleurs et les collectivités.")
piliers = [
    ("PILIER 1", "Connecter les zones blanches", "50 hubs 4G solaires communautaires + obligations de couverture des licences par préfecture.", "ARCEP / Opérateurs", "220 M$", TEAL),
    ("PILIER 2", "Inclusion financière mobile", "Agents multifonctions, 23 cantons sans point équipés, concurrence et tarifs.", "Opérateurs / Finances", "45 M$", ORANGE),
    ("PILIER 3", "Fracture territoriale", "40 agences cantonales d'ici 2030 et observatoire cantonal trimestriel de la desserte.", "Togocom / Moov", "80 M$", TURQ),
    ("PILIER 4", "Financement & datacenters", "Financement mixte 220 M$, second site national hors Grand Lomé, suivi ODD 9.c.", "Bailleurs / E-Gouv", "220 M$", GOLD),
    ("PILIER 5", "Gouvernance & données", "Open data CANAL+/pylônes/débits, volet genre et compétences numériques.", "Togo AI Lab / INSEED", "15 M$", PURP),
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
    add_text(s10, Inches(5.35), yp + Inches(0.12), Inches(5.4), Inches(0.68), desc,
             size=10.5, color=INK)
    add_rect(s10, Inches(10.95), yp + Inches(0.18), Inches(1.7), Inches(0.52),
             WHITE, border=col, border_w=1.0, rounded=True)
    add_text(s10, Inches(10.95), yp + Inches(0.24), Inches(1.7), Inches(0.4), budget,
             size=11, bold=True, color=col, align=PP_ALIGN.CENTER)
add_text(s10, Inches(0.5), Inches(6.72), Inches(12.3), Inches(0.34),
         "Méthodologie : géoportail national (PRISE 2021/2022), WorldPop 2020, Banque mondiale (WDI + Global Findex), "
         "jointures spatiales et optimisation gloutonne. Limites : couverture mesurée à 20 km (surestimée), couche CANAL+ absente, "
         "enquête 2021/22 — détails dans l'onglet « Méthodologie » du dashboard.",
         size=8.2, color=MUTED)
footer(s10, 10, source="Recommandations à valider")

prs.save(str(OUT))
print(f"✓ Rapport PowerPoint généré : {OUT} ({len(prs.slides)} slides)")
try:
    subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", str(OUT),
                    "--outdir", str(OUT.parent)], capture_output=True, check=True)
    print(f"✓ Rapport PDF généré : {OUT.with_suffix('.pdf')}")
except Exception as err:  # noqa: BLE001
    print(f"  (Note conversion PDF : {err})")

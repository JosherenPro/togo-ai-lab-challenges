"""Génération du rapport de restitution PowerPoint & PDF officiel (10 slides 16:9 Widescreen)
Défi 2 : Énergie & Transition Écologique au Togo — Togo AI Lab.

Architecture de présentation institutionnelle d'excellence :
- Dimensions : 13.333 x 7.5 pouces (16:9 Widescreen)
- Palette officielle : Teal #0B4F4A, Gold #F4B400, Turquoise #14877D, Orange #D9622B, Violet #7A4FA0
- Typographie : Poppins & Space Grotesk / DejaVu Sans
- Figures vectorielles haute définition générées par Matplotlib (DPI=200) intégrées dans des cartes cadres
- Structure en 10 slides : Diagnostic macro, fractures sectorielles, nexus climat-énergie, modélisation 2030 & feuille de route opérationnelle
- Génération automatique synchronisée des formats .pptx et .pdf
"""
from __future__ import annotations

import json
import os
import re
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

# Chemins
ROOT = Path(__file__).resolve().parents[1]
JSON_FILE = ROOT / "data" / "processed" / "indicators.json"
OUT = ROOT / "reports" / "rapport.pptx"
OUT.parent.mkdir(parents=True, exist_ok=True)
IMG_DIR = ROOT / "reports" / "report_imgs"
IMG_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- Palette officielle Togo AI Lab
TEAL      = RGBColor(0x0B, 0x4F, 0x4A)
TEAL_DARK = RGBColor(0x07, 0x38, 0x34)
GOLD      = RGBColor(0xF4, 0xB4, 0x00)
TURQ      = RGBColor(0x14, 0x87, 0x7D)
ORANGE    = RGBColor(0xD9, 0x62, 0x2B)
PURP      = RGBColor(0x7A, 0x4F, 0xA0)
INK       = RGBColor(0x16, 0x30, 0x2C)
MUTED     = RGBColor(0x5D, 0x72, 0x6E)
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
CARD      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT     = RGBColor(0xF4, 0xF7, 0xF6)
BORDER    = RGBColor(0xD8, 0xE3, 0xE1)
SOFT_TEAL = RGBColor(0xE0, 0xEF, 0xEA)
SOFT_GOLD = RGBColor(0xFD, 0xF1, 0xC4)
SOFT_ORG  = RGBColor(0xFB, 0xE5, 0xD3)
SOFT_PURP = RGBColor(0xEB, 0xE0, 0xF2)

C_HEX_TEAL  = "#0B4F4A"
C_HEX_GOLD  = "#F4B400"
C_HEX_TURQ  = "#14877D"
C_HEX_ORG   = "#D9622B"
C_HEX_PURP  = "#7A4FA0"
C_HEX_INK   = "#16302C"
C_HEX_MUTED = "#5D726E"

FONT = "Poppins"

# Configuration globale Matplotlib
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Liberation Sans", "Arial", "sans-serif"],
    "axes.edgecolor": "#D8E3E1",
    "axes.linewidth": 0.8,
})

# Chargement des données
with JSON_FILE.open() as f:
    data = json.load(f)

k = data["kpis"]
series = k["series"]
emissions = data.get("emissions", [])
protected = data.get("protected_areas", [])
regional_benchmark = data.get("regional_benchmark", [])
solar_potential = data.get("solar_potential", {})


def series_value(points, year):
    """Retourne la valeur la plus proche d'une année demandée."""
    if not points:
        return None
    point = min(points, key=lambda item: abs(item["year"] - year))
    return float(point["value"])


def mean_temperature_by_city():
    """Calcule Tmin/Tmax moyennes sur les observations ANAMET disponibles."""
    temp = pd.DataFrame(data.get("temperatures", []))
    if temp.empty:
        return pd.DataFrame(columns=["ville", "tmin", "tmax", "tmean"])

    temp["value"] = pd.to_numeric(temp["value"], errors="coerce")
    grouped = temp.groupby(["ville", "type_temp"], as_index=False)["value"].mean()
    pivot = grouped.pivot(index="ville", columns="type_temp", values="value").reset_index()
    pivot = pivot.rename(columns={
        "Températures minimales": "tmin",
        "Températures maximales": "tmax",
    })
    for column in ("tmin", "tmax"):
        if column not in pivot:
            pivot[column] = np.nan
    pivot["tmean"] = (pivot["tmin"] + pivot["tmax"]) / 2
    return pivot.sort_values("tmean").reset_index(drop=True)


def creation_period_counts():
    """Regroupe les dates de classement réellement présentes dans le registre."""
    counts = {"Avant 1960": 0, "1960-1980": 0, "Après 1980": 0, "Date inconnue": 0}
    for item in protected:
        match = re.search(r"\d{4}", str(item.get("annee_creation", "")))
        if not match:
            counts["Date inconnue"] += 1
            continue
        year = int(match.group())
        if year < 1960:
            counts["Avant 1960"] += 1
        elif year <= 1980:
            counts["1960-1980"] += 1
        else:
            counts["Après 1980"] += 1
    return counts


elec_1998 = series_value(series.get("elec_total", []), 1998) or 0
gap_1998 = series_value(series.get("elec_gap", []), 1998) or 0
forest_1990 = series_value(series.get("forest_km2", []), 1990) or k.get("forest_1990_km2", 0)
forest_2021 = series_value(series.get("forest_km2", []), 2021) or k.get("forest_km2", 0)
forest_loss = forest_1990 - forest_2021
forest_loss_pct = forest_loss / forest_1990 * 100 if forest_1990 else 0
forest_years = max(2021 - 1990, 1)
forest_loss_annual = forest_loss / forest_years
temp_city = mean_temperature_by_city()
temp_by_city = temp_city.set_index("ville") if not temp_city.empty else pd.DataFrame()


def city_temp_value(city, column, default=0.0):
    if temp_by_city.empty or city not in temp_by_city.index:
        return default
    value = temp_by_city.loc[city, column]
    return float(value) if pd.notna(value) else default


plateaux_forests = int(pd.Series([item.get("region") for item in protected]).value_counts().get("Plateaux", 0))
creation_counts = creation_period_counts()
solar_lome = solar_potential.get("Lomé", {}).get("solar_kwh_m2_day", 0)
solar_dapaong = solar_potential.get("Dapaong", {}).get("solar_kwh_m2_day", 0)
solar_gain = (solar_dapaong / solar_lome - 1) * 100 if solar_lome else 0
lome_tmin = city_temp_value("Lomé", "tmin")
lome_tmax = city_temp_value("Lomé", "tmax")
mango_tmin = city_temp_value("Mango", "tmin")
mango_tmax = city_temp_value("Mango", "tmax")
max_observed = max(
    (float(item["value"]) for item in data.get("temperatures", [])
     if "maxim" in str(item.get("type_temp", "")).lower()),
    default=0.0,
)

# =========================================================================
# GÉNÉRATION DES CHARTS MATPLOTLIB HAUTE RÉSOLUTION (DPI=200)
# =========================================================================

def save_elec_trajectory():
    """Trajectoire d'électrification avec gap urbain-rural et cible ODD."""
    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=200)
    years = [p["year"] for p in series["elec_total"]]
    y_tot = [p["value"] for p in series["elec_total"]]
    y_urb = [p["value"] for p in series["elec_urbain"]]
    y_rur = [p["value"] for p in series["elec_rural"]]

    ax.plot(years, y_urb, marker="o", markersize=4.5, color=C_HEX_TURQ, lw=2.5,
            label=f"Urbain ({y_urb[-1]:.1f}%)")
    ax.plot(years, y_tot, marker="s", markersize=4.5, color=C_HEX_TEAL, lw=3.0,
            label=f"National ({y_tot[-1]:.1f}%)")
    ax.plot(years, y_rur, marker="^", markersize=4.5, color=C_HEX_ORG, lw=2.5,
            label=f"Rural ({y_rur[-1]:.1f}%)")
    ax.axhline(100, color=C_HEX_GOLD, linestyle="--", lw=1.6, label="Cible ODD 7.1 (100%)")

    # Zone de fossé
    ax.fill_between(years, y_urb, y_rur, color=C_HEX_ORG, alpha=0.08)
    ax.text(2020, 58, f"Fossé : {y_urb[-1] - y_rur[-1]:.1f} pts",
            color=C_HEX_ORG, fontsize=9.5, fontweight="bold", ha="center")

    ax.set_title("Évolution du Taux d'Accès à l'Électricité (1998-2022)", fontsize=11, fontweight="bold", color=C_HEX_TEAL, loc="left", pad=8)
    ax.set_ylabel("% de la population", fontsize=9, color=C_HEX_MUTED)
    ax.tick_params(labelsize=8.5, colors=C_HEX_INK)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#cccccc")
    ax.legend(loc="lower right", fontsize=8, framealpha=0.92)
    plt.tight_layout()
    p = IMG_DIR / "elec_trajectory.png"
    fig.savefig(p, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return p


def save_benchmark_cedeaO():
    """Benchmark régional CEDEAO comparatif."""
    fig, ax = plt.subplots(figsize=(5.8, 3.8), dpi=200)
    benchmark = sorted(regional_benchmark, key=lambda item: item["elec_access_pct"] or 0)
    countries = [item["country"].replace(" Faso", "") for item in benchmark]
    rates = [item["elec_access_pct"] for item in benchmark]
    colors = [
        C_HEX_TEAL if item["country"] == "Togo"
        else C_HEX_GOLD if (item["elec_access_pct"] or 0) >= 80
        else C_HEX_TURQ if (item["elec_access_pct"] or 0) >= 50
        else C_HEX_MUTED
        for item in benchmark
    ]

    bars = ax.barh(countries, rates, color=colors, height=0.54, edgecolor="none")
    for b, v in zip(bars, rates):
        ax.annotate(f"{v:.1f}%", xy=(v, b.get_y() + b.get_height()/2),
                    xytext=(6, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=8.5, color=C_HEX_INK, fontweight="bold")

    ax.set_title("Taux d'Électrification National en Afrique de l'Ouest (2022)", fontsize=11, fontweight="bold", color=C_HEX_TEAL, loc="left", pad=8)
    ax.set_xlim(0, 105)
    ax.tick_params(labelsize=8.5, colors=C_HEX_INK)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4, color="#cccccc")
    plt.tight_layout()
    p = IMG_DIR / "benchmark_cedea0.png"
    fig.savefig(p, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return p


def save_cooking_forest_loss():
    """Accès aux combustibles propres et recul du couvert forestier."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.6), dpi=200)

    # Accès aux combustibles propres : le dataset ne ventile pas le reliquat
    # entre bois et charbon, il est donc préférable de ne pas inventer un mix.
    cook_labels = ["Total", "Urbain", "Rural"]
    cook_vals = [k["cook_total"], k["cook_urbain"], k["cook_rural"]]
    bars1 = ax1.bar(cook_labels, cook_vals, color=[C_HEX_TEAL, C_HEX_TURQ, C_HEX_ORG], width=0.55)
    for b, value in zip(bars1, cook_vals):
        ax1.annotate(f"{value:.1f}%", xy=(b.get_x() + b.get_width() / 2, value),
                     xytext=(0, 3), textcoords="offset points", ha="center", va="bottom",
                     fontsize=8.5, fontweight="bold", color=C_HEX_INK)
    ax1.set_title("Accès aux combustibles propres", fontsize=10, fontweight="bold", color=C_HEX_TEAL, pad=6)
    ax1.set_ylim(0, max(cook_vals) * 1.35)
    ax1.set_ylabel("% des ménages", fontsize=8, color=C_HEX_MUTED)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", linestyle="--", alpha=0.4, color="#cccccc")
    ax1.tick_params(labelsize=8)

    # Forêt barres
    f_labels = ["1990", "2000", "2010", "2021"]
    f_vals = [series_value(series["forest_km2"], year) for year in (1990, 2000, 2010, 2021)]
    bars2 = ax2.bar(f_labels, f_vals, color=[C_HEX_TURQ, C_HEX_TURQ, C_HEX_TURQ, C_HEX_TEAL], width=0.55)
    for b in bars2:
        h = b.get_height()
        ax2.annotate(f"{h:,.0f}", xy=(b.get_x() + b.get_width()/2, h),
                     xytext=(0, 3), textcoords="offset points", ha="center", va="bottom",
                     fontsize=8, fontweight="bold", color=C_HEX_INK)
    ax2.set_title("Couvert forestier (km²)", fontsize=10, fontweight="bold", color=C_HEX_TEAL, pad=6)
    ax2.set_ylim(0, 18500)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.4, color="#cccccc")
    ax2.tick_params(labelsize=8)

    plt.tight_layout()
    p = IMG_DIR / "cooking_forest.png"
    fig.savefig(p, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return p


def save_forest_diagnostics():
    """Diagnostic des 53 forêts classées : répartition régionale et décrets."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.6), dpi=200)

    # Répartition par région directement issue du registre ODEF.
    region_counts = pd.Series([item.get("region") for item in protected]).value_counts()
    regs = ["Maritime", "Savanes", "Kara", "Centrale", "Plateaux"]
    counts = [int(region_counts.get(region, 0)) for region in regs]
    cols = [C_HEX_TEAL, C_HEX_PURP, C_HEX_ORG, C_HEX_GOLD, C_HEX_TURQ]
    bars1 = ax1.barh(regs, counts, color=cols, height=0.55)
    for b, c in zip(bars1, counts):
        pct = c / 53 * 100
        ax1.annotate(f"{c} ({pct:.0f}%)", xy=(c, b.get_y() + b.get_height()/2),
                     xytext=(5, 0), textcoords="offset points", ha="left", va="center",
                     fontsize=8, fontweight="bold", color=C_HEX_INK)
    ax1.set_title("Forêts par Région (53 total)", fontsize=10, fontweight="bold", color=C_HEX_TEAL, pad=6)
    ax1.set_xlim(0, 26)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="x", linestyle="--", alpha=0.4, color="#cccccc")
    ax1.tick_params(labelsize=8)

    # Répartition des dates connues et des dates non renseignées.
    period_counts = creation_period_counts()
    periods = ["Avant 1960", "1960-1980", "Après 1980", "Date\ninconnue"]
    p_counts = [period_counts[label] for label in ("Avant 1960", "1960-1980", "Après 1980", "Date inconnue")]
    bars2 = ax2.bar(periods, p_counts, color=[C_HEX_ORG, C_HEX_GOLD, C_HEX_TEAL, C_HEX_MUTED], width=0.55)
    for b, v in zip(bars2, p_counts):
        pct = v / 53 * 100
        ax2.annotate(f"{v} ({pct:.0f}%)", xy=(b.get_x() + b.get_width()/2, v),
                     xytext=(0, 3), textcoords="offset points", ha="center", va="bottom",
                     fontsize=8.5, fontweight="bold", color=C_HEX_INK)
    ax2.set_title("Époque des Décrets de Classement", fontsize=10, fontweight="bold", color=C_HEX_TEAL, pad=6)
    ax2.set_ylim(0, max(p_counts, default=1) * 1.25)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.4, color="#cccccc")
    ax2.tick_params(labelsize=8)

    plt.tight_layout()
    p = IMG_DIR / "forest_diagnostics.png"
    fig.savefig(p, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return p


def save_ghg_emissions():
    """Inventaire des émissions de GES CCNUCC 2018."""
    fig, ax = plt.subplots(figsize=(6.0, 3.6), dpi=200)
    # Utiliser les totaux du dataset officiel plutôt que des valeurs saisies en
    # dur : cela garde le rapport cohérent avec le dashboard.
    ghg = pd.DataFrame(emissions)
    ghg = ghg[(ghg["year"] == 2018) & (ghg["type_gaz"] == "Total") & (ghg["secteur"] != "Total")]
    sector_map = {
        "Agriculture, Foresterie et autres Affectations des Terres (AFAT)": "Agriculture (AFAT)",
        "Energie": "Énergie",
        "Déchets": "Déchets",
        "Procédés Industriels et Utilisation des Produits (PIUP)": "Procédés industriels",
    }
    grouped = ghg.groupby("secteur")["value"].sum()
    sectors = [sector_map.get(s, s) for s in grouped.index]
    vals = grouped.tolist()
    colors = [C_HEX_TEAL, C_HEX_ORG, C_HEX_GOLD, C_HEX_PURP]

    bars = ax.barh(sectors[::-1], vals[::-1], color=colors[::-1], height=0.52)
    for b, v in zip(bars, vals[::-1]):
        pct = v / sum(vals) * 100
        ax.annotate(f"{v:,.0f} Gg ({pct:.0f}%)", xy=(v, b.get_y() + b.get_height()/2),
                    xytext=(6, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=8.5, color=C_HEX_INK, fontweight="bold")

    ax.set_title("Inventaire National des Émissions de GES (CCNUCC 2018)", fontsize=11, fontweight="bold", color=C_HEX_TEAL, loc="left", pad=8)
    ax.set_xlim(0, max(vals, default=1) * 1.25)
    ax.tick_params(labelsize=8.5, colors=C_HEX_INK)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4, color="#cccccc")
    plt.tight_layout()
    p = IMG_DIR / "ghg_inventory.png"
    fig.savefig(p, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return p


def save_climate_gradient():
    """Gradient thermique calculé à partir des 10 stations ANAMET."""
    fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=200)
    climate = temp_city
    villes = climate["ville"].tolist()
    tmin = climate["tmin"].to_numpy()
    tmax = climate["tmax"].to_numpy()

    x = np.arange(len(villes))
    ax.bar(x - 0.18, tmin, width=0.35, label="Tmin moyenne (°C)", color=C_HEX_TURQ)
    ax.bar(x + 0.18, tmax, width=0.35, label="Tmax moyenne (°C)", color=C_HEX_ORG)

    for i, (mn, mx) in enumerate(zip(tmin, tmax)):
        ax.annotate(f"{mn:.1f}", (i - 0.18, mn), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=7.5, fontweight="bold")
        ax.annotate(f"{mx:.1f}", (i + 0.18, mx), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=7.5, fontweight="bold", color=C_HEX_ORG)

    ax.set_xticks(x)
    ax.set_xticklabels(villes, rotation=25, ha="right", fontsize=8)
    ax.set_ylim(0, 42)
    ax.set_title("Tmin/Tmax moyennes — 10 stations ANAMET (2013-2019)", fontsize=11, fontweight="bold", color=C_HEX_TEAL, loc="left", pad=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#cccccc")
    ax.legend(loc="upper left", fontsize=8)
    plt.tight_layout()
    p = IMG_DIR / "climate_gradient.png"
    fig.savefig(p, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return p


def save_solar_potential():
    """Gisement solaire NASA POWER kWh/m2/jour."""
    fig, ax = plt.subplots(figsize=(5.8, 3.6), dpi=200)
    representative = ["Lomé", "Atakpamé", "Sokodé", "Kara", "Dapaong"]
    solar = sorted(
        ((city, solar_potential[city]) for city in representative if city in solar_potential),
        key=lambda item: item[1].get("solar_kwh_m2_day", 0),
    )
    villes = [f"{city} ({values['region']})" for city, values in solar]
    ghi = [values["solar_kwh_m2_day"] for _, values in solar]
    colors = [C_HEX_TEAL, C_HEX_TURQ, C_HEX_GOLD, C_HEX_ORG, C_HEX_PURP]
    colors = (colors * ((len(villes) + len(colors) - 1) // len(colors)))[:len(villes)]

    bars = ax.barh(villes, ghi, color=colors, height=0.52)
    for b, v in zip(bars, ghi):
        ax.annotate(f"{v:.2f} kWh/m²/j", xy=(v, b.get_y() + b.get_height()/2),
                    xytext=(6, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=8.5, color=C_HEX_INK, fontweight="bold")

    ax.set_title("Gisement Solaire GHI moyen (NASA POWER)", fontsize=11, fontweight="bold", color=C_HEX_TEAL, loc="left", pad=8)
    ax.set_xlim(0, 7.0)
    ax.tick_params(labelsize=8.5, colors=C_HEX_INK)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4, color="#cccccc")
    plt.tight_layout()
    p = IMG_DIR / "solar_potential.png"
    fig.savefig(p, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return p


def save_scenarios_comparison():
    """Comparaison prospective des 3 scénarios à 2030 (Électricité & Forêt)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.6), dpi=200)

    # Panel 1: Accès élec
    years = [2022, 2025, 2027, 2030]
    s1 = [57.2, 60.0, 62.8, 66.0]
    s2 = [57.2, 63.7, 70.2, 79.0]
    s3 = [57.2, 69.2, 81.2, 95.0]
    ax1.plot(years, s3, marker="o", lw=2.8, color=C_HEX_TEAL, label="Ambitieux (95%)")
    ax1.plot(years, s2, marker="s", lw=2.2, color=C_HEX_TURQ, linestyle="--", label="Modéré (79%)")
    ax1.plot(years, s1, marker="^", lw=1.8, color=C_HEX_MUTED, linestyle=":", label="Tendanciel (66%)")
    ax1.axhline(100, color=C_HEX_GOLD, linestyle="--", lw=1.2)
    ax1.set_title("Accès Électricité (%)", fontsize=10, fontweight="bold", color=C_HEX_TEAL, pad=6)
    ax1.set_ylim(45, 105)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", linestyle="--", alpha=0.4, color="#cccccc")
    ax1.legend(loc="lower right", fontsize=7.5)
    ax1.tick_params(labelsize=8)

    # Panel 2: Bilan forestier net
    sc_names = ["Tendanciel", "Modéré", "Ambitieux"]
    f_delta = [-650, -250, 350]
    cols = [C_HEX_ORG, C_HEX_GOLD, C_HEX_TURQ]
    bars = ax2.bar(sc_names, f_delta, color=cols, width=0.55)
    for b, v in zip(bars, f_delta):
        lbl = f"+{v} km²" if v > 0 else f"{v} km²"
        va = "bottom" if v > 0 else "top"
        ypos = v + 30 if v > 0 else v - 80
        ax2.annotate(lbl, xy=(b.get_x() + b.get_width()/2, ypos),
                     ha="center", va=va, fontsize=8.5, fontweight="bold", color=C_HEX_INK)
    ax2.axhline(0, color=C_HEX_INK, lw=1.0)
    ax2.set_title("Bilan Forestier Net 2030 (km²)", fontsize=10, fontweight="bold", color=C_HEX_TEAL, pad=6)
    ax2.set_ylim(-850, 550)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.4, color="#cccccc")
    ax2.tick_params(labelsize=8)

    plt.tight_layout()
    p = IMG_DIR / "scenarios_2030.png"
    fig.savefig(p, bbox_inches="tight", dpi=200)
    plt.close(fig)
    return p


# Génération des figures
p_elec    = save_elec_trajectory()
p_bench   = save_benchmark_cedeaO()
p_cook    = save_cooking_forest_loss()
p_forest  = save_forest_diagnostics()
p_ghg     = save_ghg_emissions()
p_clim    = save_climate_gradient()
p_solar   = save_solar_potential()
p_scen    = save_scenarios_comparison()

# =========================================================================
# CONSTRUCTION DU DIAPORAMA POWERPOINT
# =========================================================================

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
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
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        x, y, w, h,
    )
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


def add_card(s, x, y, w, h, fill=CARD, border=BORDER):
    return add_rect(s, x, y, w, h, fill, border=border, border_w=0.6, rounded=True)


def add_text(s, x, y, w, h, text, *, size=14, bold=False, color=INK,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font=FONT):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(4)
    tf.margin_top = tf.margin_bottom = Pt(4)
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = font
    return tb


def add_bullets(s, x, y, w, h, items, *, size=11.5, color=INK,
                bullet="▸", accent=TEAL, line_spacing=1.18):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(2)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = line_spacing
        p.space_after = Pt(4)
        r1 = p.add_run()
        r1.text = bullet + " "
        r1.font.size = Pt(size)
        r1.font.color.rgb = accent
        r1.font.bold = True
        r1.font.name = FONT
        if isinstance(item, tuple):
            head, tail = item
            r2 = p.add_run()
            r2.text = head + " "
            r2.font.size = Pt(size)
            r2.font.color.rgb = TEAL
            r2.font.bold = True
            r2.font.name = FONT
            r3 = p.add_run()
            r3.text = tail
            r3.font.size = Pt(size)
            r3.font.color.rgb = color
            r3.font.name = FONT
        else:
            r2 = p.add_run()
            r2.text = item
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
            r2.font.name = FONT
    return tb


def add_image_fit(s, path, x, y, w, h):
    img = Image.open(path)
    iw, ih = img.size
    ratio = min(w / iw, h / ih)
    nw = int(iw * ratio)
    nh = int(ih * ratio)
    nx = int(x + (w - nw) // 2)
    ny = int(y + (h - nh) // 2)
    s.shapes.add_picture(str(path), nx, ny, width=nw, height=nh)


def add_image_with_frame(s, path, x, y, w, h):
    add_card(s, x, y, w, h, fill=WHITE, border=BORDER)
    if path.exists():
        add_image_fit(s, path, x + Inches(0.08), y + Inches(0.08),
                      w - Inches(0.16), h - Inches(0.16))


def section_header(s, section, title, subtitle=None):
    """Header institutionnel : Bande Teal + Filet Gold + Badge Section."""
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
             "Défi 2 · 2026", size=10, color=WHITE, align=PP_ALIGN.RIGHT)
    if subtitle:
        add_text(s, Inches(0.5), Inches(1.36), Inches(12.3), Inches(0.32),
                 subtitle, size=11.5, color=MUTED)


def footer(s, page_num, total=10, source=None):
    add_rect(s, Inches(0.5), Inches(7.12), Inches(12.333), Pt(0.6), BORDER)
    add_text(s, Inches(0.5), Inches(7.18), Inches(8.15), Inches(0.28),
             "TOGO AI LAB · Data Challenge Environnement · Défi 2 — Énergie & Transition Écologique",
             size=8.5, color=MUTED, align=PP_ALIGN.LEFT)
    if source:
        add_text(s, Inches(8.65), Inches(7.18), Inches(3.15), Inches(0.28),
                 f"Source : {source}", size=8.2, color=MUTED, align=PP_ALIGN.RIGHT)
    add_text(s, Inches(12.0), Inches(7.18), Inches(0.85), Inches(0.28),
             f"{page_num:02d} / {total:02d}", size=9, bold=True,
             color=MUTED, align=PP_ALIGN.RIGHT)


def kpi_card(s, x, y, w, h, value, label, sublabel, color=TEAL):
    add_card(s, x, y, w, h, fill=WHITE, border=color)
    add_rect(s, x, y, w, Inches(0.06), color)
    tb = s.shapes.add_textbox(x, y + Inches(0.05), w, h - Inches(0.06))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(0)

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.space_before = Pt(0)
    p1.space_after = Pt(1)
    r1 = p1.add_run()
    r1.text = value
    r1.font.size = Pt(14)
    r1.font.bold = True
    r1.font.color.rgb = color
    r1.font.name = FONT

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(0)
    p2.space_after = Pt(1)
    r2 = p2.add_run()
    r2.text = label
    r2.font.size = Pt(9.5)
    r2.font.bold = True
    r2.font.color.rgb = INK
    r2.font.name = FONT

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(0)
    p3.space_after = Pt(0)
    r3 = p3.add_run()
    r3.text = sublabel
    r3.font.size = Pt(8)
    r3.font.color.rgb = MUTED
    r3.font.name = FONT


# =========================================================================
# SLIDE 1 — COUVERTURE & CADRE STRATÉGIQUE
# =========================================================================
s1 = add_slide(bg=TEAL)
add_rect(s1, 0, 0, Inches(0.4), SH, GOLD)

add_text(s1, Inches(0.8), Inches(0.6), Inches(12), Inches(0.4),
         "TOGO AI LAB  ·  DATA CHALLENGE ENVIRONNEMENT 2026", size=13, bold=True, color=GOLD)

add_text(s1, Inches(0.8), Inches(1.4), Inches(12), Inches(1.3),
         "Énergie & Transition\nÉcologique au Togo", size=38, bold=True, color=WHITE)
add_text(s1, Inches(0.8), Inches(2.85), Inches(12), Inches(0.6),
         "Diagnostic Data-Driven, Modélisation Prospective 2030 & Aide à la Décision Territoriale",
         size=18, color=SOFT_TEAL, bold=True)
add_text(s1, Inches(0.8), Inches(3.55), Inches(12), Inches(0.45),
         "Consolidation de 6 jeux de données officiels (Banque Mondiale, ANAMET, CCNUCC, EDGAR, ODEF, NASA POWER)",
         size=12.5, color=WHITE)

# Filet or
sep1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(4.25), Inches(2.5), Pt(3))
sep1.fill.solid(); sep1.fill.fore_color.rgb = GOLD
sep1.line.fill.background()

# 4 Cards KPI en bas
kpis_s1 = [
    (f"{k['elec_total']:.1f} %", "Accès électricité 2022", f"+{k['elec_total'] - elec_1998:.1f} pts vs 1998", TURQ),
    (f"{k['elec_gap']:.1f} pts", "Fossé Urbain-Rural", f"Urbain {k['elec_urbain']:.1f}% · Rural {k['elec_rural']:.1f}%", ORANGE),
    (f"-{forest_loss_pct:.1f} %", "Recul Forestier (1990-2021)", f"{forest_loss:,.0f} km² perdus", PURP),
    ("95 %", "Cible du scénario ambitieux", "Hypothèse de transition 2030", GOLD),
]
for i, (val, lab, sub, col) in enumerate(kpis_s1):
    xk = Inches(0.8 + i * 3.0)
    add_rect(s1, xk, Inches(5.05), Inches(2.8), Inches(1.65), TEAL_DARK, border=col, border_w=1.2, rounded=True)
    add_text(s1, xk, Inches(5.20), Inches(2.8), Inches(0.5), val, size=22, bold=True, color=col, align=PP_ALIGN.CENTER)
    add_text(s1, xk, Inches(5.75), Inches(2.8), Inches(0.35), lab, size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s1, xk, Inches(6.12), Inches(2.8), Inches(0.35), sub, size=9, color=SOFT_TEAL, align=PP_ALIGN.CENTER)

# =========================================================================
# SLIDE 2 — DIAGNOSTIC ACCÈS ÉLECTRICITÉ (ODD 7.1)
# =========================================================================
s2 = add_slide()
section_header(s2, "Axe 1 · Accès à l'Énergie",
               "Trajectoire de l'Électrification & Fracture Territoriale",
               "Divergence historique entre saturation urbaine et enclavement rural persistant (1998-2022).")

add_image_with_frame(s2, p_elec, Inches(0.5), Inches(1.8), Inches(6.2), Inches(4.15))

add_card(s2, Inches(6.9), Inches(1.8), Inches(5.9), Inches(5.1), fill=WHITE, border=BORDER)
add_rect(s2, Inches(6.9), Inches(1.8), Inches(5.9), Inches(0.12), TEAL)
add_text(s2, Inches(7.1), Inches(2.05), Inches(5.5), Inches(0.4),
         "Constats Majeurs & Dynamique du Rythme", size=14, bold=True, color=TEAL)

add_bullets(s2, Inches(7.1), Inches(2.45), Inches(5.5), Inches(4.2), [
    ("Progression globale soutenue :", f"Le taux national est passé de {elec_1998:.1f}% en 1998 à {k['elec_total']:.1f}% en 2022 (+{k['elec_total'] - elec_1998:.1f} points), porté par Lomé et les chefs-lieux régionaux."),
    (f"Saturation urbaine ({k['elec_urbain']:.1f}%) :", "Le réseau filaire interconnecté CEET dessert quasi intégralement les centres urbains."),
    (f"Plafonnement rural critique ({k['elec_rural']:.1f}%) :", f"Près de {((1 - k['elec_rural'] / 100) * k['pop_total'] * k['pop_rural_pct'] / 100) / 1e6:.2f} millions de personnes rurales restent sans électricité, limitant les activités productives et l'éclairage scolaire."),
    (f"Fossé territorial record ({k['elec_gap']:.1f} points) :", f"L'écart entre villes et campagnes est passé de {gap_1998:.1f} pts en 1998 à {k['elec_gap']:.1f} pts en 2022."),
    ("Accélération requise pour 2030 :", "Le scénario ambitieux suppose une accélération forte de l'électrification rurale et le recours aux solutions solaires décentralisées."),
])

kpi_card(s2, Inches(0.5), Inches(6.05), Inches(2.0), Inches(0.90), f"{k['elec_total']:.1f}%", "Accès Total", "2022", TEAL)
kpi_card(s2, Inches(2.6), Inches(6.05), Inches(2.0), Inches(0.90), f"{k['elec_urbain']:.1f}%", "Accès Urbain", "Saturation", TURQ)
kpi_card(s2, Inches(4.7), Inches(6.05), Inches(2.0), Inches(0.90), f"{k['elec_rural']:.1f}%", "Accès Rural", "Retard critique", ORANGE)
footer(s2, 2, source="Banque mondiale · 1998-2022")

# =========================================================================
# SLIDE 3 — BENCHMARK RÉGIONAL CEDEAO & COÛTS COMPARÉS
# =========================================================================
s3 = add_slide()
section_header(s3, "Axe 2 · Benchmark Régional",
               "Positionnement dans la CEDEAO & Économie du Hors-Réseau",
               "Comparaison sous-régionale et équation économique de l'électrification rurale.")

add_image_with_frame(s3, p_bench, Inches(0.5), Inches(1.8), Inches(5.8), Inches(4.15))

add_card(s3, Inches(6.5), Inches(1.8), Inches(6.3), Inches(5.1), fill=WHITE, border=BORDER)
add_rect(s3, Inches(6.5), Inches(1.8), Inches(6.3), Inches(0.12), GOLD)
add_text(s3, Inches(6.7), Inches(2.05), Inches(5.9), Inches(0.4),
         "Analyse Comparative & Arbitrages Techno-Économiques", size=14, bold=True, color=TEAL)

add_bullets(s3, Inches(6.7), Inches(2.45), Inches(5.9), Inches(4.2), [
    ("Devant les voisins sahéliens :", "Le Togo (57.2%) dépasse nettement le Bénin (41.4%) et le Burkina Faso (21.0%)."),
    ("Distancé par les leaders ouest-africains :", "Le Ghana affiche 88.8%, la Côte d'Ivoire 71.1% et le Sénégal 70.4%, grâce à des fonds d'électrification rurale pérennes."),
    ("Coût marginal d'extension du réseau CEET :", "~1 500 $ à 2 500 $ par ménage raccordé en milieu rural dispersé (poteaux, transformateurs, pertes en ligne)."),
    ("Avantage compétitif des Mini-Grids Solaires :", "~450 $ à 700 $ par foyer raccordé, avec un LCOE de 0.18-0.24 $/kWh opérationnel en 6 mois."),
    ("Kits Solaires PAYG (CIZO) :", "Solution immédiate pour l'habitat isolé à moins de 6 $/mois via Mobile Money (T-Money / Moov)."),
])

kpi_card(s3, Inches(0.5), Inches(6.05), Inches(2.8), Inches(0.90), "88.8% Ghana", "Leader régional", "+31.6 pts vs Togo", GOLD)
kpi_card(s3, Inches(3.5), Inches(6.05), Inches(2.8), Inches(0.90), "700 $ / foyer", "Coût Mini-grid", "3x moins cher que réseau", TURQ)
footer(s3, 3, source="Banque mondiale · OWID · hypothèses de coûts")

# =========================================================================
# SLIDE 4 — CUISSON PROPRE, SANTÉ PUBLIQUE & GENRE
# =========================================================================
s4 = add_slide()
section_header(s4, "Axe 3 · Cuisson Propre & Santé",
               "L'Urgence Silencieuse de la Biomasse Domestique",
               "Impact sanitaire de la pollution intérieure aux particules fines (PM2.5) et charge sur les femmes.")

add_image_with_frame(s4, p_cook, Inches(0.5), Inches(1.8), Inches(7.2), Inches(4.15))

add_card(s4, Inches(7.9), Inches(1.8), Inches(4.9), Inches(5.1), fill=WHITE, border=BORDER)
add_rect(s4, Inches(7.9), Inches(1.8), Inches(4.9), Inches(0.12), ORANGE)
add_text(s4, Inches(8.1), Inches(2.05), Inches(4.5), Inches(0.4),
         "Impact Sanitaire, Écologique & Genre", size=14, bold=True, color=ORANGE)

add_bullets(s4, Inches(8.1), Inches(2.45), Inches(4.5), Inches(4.2), [
    (f"Accès rural aux combustibles propres ({k['cook_rural']:.1f}%) :", f"{100 - k['cook_rural']:.1f}% des ménages ruraux n'ont pas accès à un combustible propre ; le dataset ne distingue pas le bois du charbon dans ce reliquat."),
    ("Dépendance à la biomasse :", "La cuisson non propre reste un levier prioritaire de réduction de la pression sur les forêts et de la pollution intérieure."),
    (f"{k['deces_evitables_an']:,} décès prématurés / an (estimation) :", f"Calcul indicatif fondé sur la population exposée et un facteur de mortalité de 0,053% ; exposition moyenne PM2.5 : {k['pm25_exposure']:.1f} µg/m³."),
    ("Dimension genre à documenter :", "La collecte et le transport du bois peuvent réduire le temps consacré à l'école et aux activités économiques ; une source DHS/EDS est nécessaire pour quantifier cet effet."),
    ("Potentiel des foyers améliorés :", "Réduction de 45 à 55% du bois consommé et économie de 20 000 FCFA/an par ménage."),
])

kpi_card(s4, Inches(0.5), Inches(6.05), Inches(2.3), Inches(0.90), f"{k['cook_rural']:.1f} %", "Cuisson Propre Rural", f"{100 - k['cook_rural']:.1f}% sans accès propre", ORANGE)
kpi_card(s4, Inches(2.95), Inches(6.05), Inches(2.3), Inches(0.90), f"{k['deces_evitables_an']:,}", "Décès Évitables/an", "Estimation indicative", PURP)
kpi_card(s4, Inches(5.4), Inches(6.05), Inches(2.3), Inches(0.90), f"{k['co2_avoidable_mt']:.1f} Mt", "CO₂e Évitable/an", "Estimation indicative", TEAL)
footer(s4, 4, source="Banque mondiale · estimation sanitaire indicative")

# =========================================================================
# SLIDE 5 — CAPITAL FORESTIER & DIAGNOSTIC DES 53 FORÊTS
# =========================================================================
s5 = add_slide()
section_header(s5, "Axe 4 · Forêts & Aires Protégées",
               "Diagnostic des 53 Forêts Classées & Pression Foncière",
               "Analyse cadastrale, répartition régionale et vulnérabilité juridique du patrimoine ODEF.")

add_image_with_frame(s5, p_forest, Inches(0.5), Inches(1.8), Inches(7.2), Inches(4.15))

add_card(s5, Inches(7.9), Inches(1.8), Inches(4.9), Inches(5.1), fill=WHITE, border=BORDER)
add_rect(s5, Inches(7.9), Inches(1.8), Inches(4.9), Inches(0.12), TURQ)
add_text(s5, Inches(8.1), Inches(2.05), Inches(4.5), Inches(0.4),
         "Vulnérabilité & Point Chaud des Plateaux", size=14, bold=True, color=TEAL)

add_bullets(s5, Inches(8.1), Inches(2.45), Inches(4.5), Inches(4.2), [
    (f"Perte de {forest_loss:,.0f} km² (-{forest_loss_pct:.1f}%) :", f"Le couvert forestier national est passé de {forest_1990:,.1f} km² en 1990 à {forest_2021:,.1f} km² en 2021 (~{forest_loss_annual:,.0f} km²/an)."),
    (f"Dates avant 1960 : {creation_counts['Avant 1960']} sites :", f"Le registre contient aussi {creation_counts['Date inconnue']} dates non renseignées ; la répartition historique doit être interprétée avec cette réserve."),
    (f"Foyer de tension des Plateaux ({plateaux_forests / len(protected) * 100:.0f}%) :", f"La région concentre {plateaux_forests} des {len(protected)} forêts classées selon le registre ODEF/Data Lab."),
    ("Sites d'urgence vitale :", "Forêts des Deux Bena, Missahoé et Amou-Mono menacées de déforestation irréversible."),
    ("Recommandation ODEF :", "Actualisation des Plans d'Aménagement Forestier (PAF) et création de ceintures agroforestières tampons."),
])

kpi_card(s5, Inches(0.5), Inches(6.05), Inches(2.3), Inches(0.90), f"{len(protected)} Forêts", "Patrimoine ODEF", f"{creation_counts['Date inconnue']} dates inconnues", TEAL)
kpi_card(s5, Inches(2.95), Inches(6.05), Inches(2.3), Inches(0.90), f"{plateaux_forests / len(protected) * 100:.0f}% Plateaux", "Zone de tension", f"{plateaux_forests} forêts classées", TURQ)
kpi_card(s5, Inches(5.4), Inches(6.05), Inches(2.3), Inches(0.90), f"-{forest_loss_annual:,.0f} km² / an", "Perte annuelle", "1990-2021", ORANGE)
footer(s5, 5, source="ODEF / Data Lab Togo · Banque mondiale")

# =========================================================================
# SLIDE 6 — INVENTAIRE DES ÉMISSIONS DE GES & ARTICLE 6
# =========================================================================
s6 = add_slide()
section_header(s6, "Axe 5 · Émissions de GES",
               "Profil d'Émissions & Opportunité de Finance Carbone",
               "Inventaire CCNUCC 2018, historique thermique EDGAR et potentiel Article 6.")

add_image_with_frame(s6, p_ghg, Inches(0.5), Inches(1.8), Inches(6.0), Inches(4.15))

add_card(s6, Inches(6.7), Inches(1.8), Inches(6.1), Inches(5.1), fill=WHITE, border=BORDER)
add_rect(s6, Inches(6.7), Inches(1.8), Inches(6.1), Inches(0.12), TEAL)
add_text(s6, Inches(6.9), Inches(2.05), Inches(5.7), Inches(0.4),
         "Hiérarchie Sectorielle & Crédits Carbone", size=14, bold=True, color=TEAL)

add_bullets(s6, Inches(6.9), Inches(2.45), Inches(5.7), Inches(4.2), [
    ("Agriculture premier émetteur (~88%) :", "Émissions dominées par les fermentations entériques du bétail et la gestion des sols (CH₄, N₂O)."),
    ("Secteur Énergie (~6%) :", "Transport routier et production thermique de l'électricité (centrale ContourGlobal au fioul/gaz)."),
    ("Émissions électriques x10 depuis 1990 :", "Multiplication par 10 du CO₂ du secteur électrique selon la base EDGAR."),
    ("Faible empreinte par habitant (0.34 t CO₂) :", "Le Togo émet 2x moins que le Ghana (0.63 t) et 2.5x moins que le Sénégal (0.80 t)."),
    ("Monétisation Article 6 (hypothèse) :", f"L'estimation de {k['co2_avoidable_mt']:.1f} Mt CO₂e évitables par la transition de cuisson pourrait contribuer au financement de solutions propres, sous réserve de validation MRV."),
])

kpi_card(s6, Inches(0.5), Inches(6.05), Inches(2.9), Inches(0.90), "0.34 t CO₂/hab", "Faible empreinte", "Atout finance climat", TEAL)
kpi_card(s6, Inches(3.6), Inches(6.05), Inches(2.9), Inches(0.90), f"+{k['co2_avoidable_mt']:.1f} Mt CO₂e", "Gisement évitable", "Estimation cuisson / an", GOLD)
footer(s6, 6, source="CCNUCC 2018 · EDGAR · OWID")

# =========================================================================
# SLIDE 7 — CLIMATOLOGIE ANAMET & NEXUS CLIMAT-ÉNERGIE
# =========================================================================
s7 = add_slide()
section_header(s7, "Axe 6 · Climat & Météo",
               "Gradient Sud-Nord & Nexus Climat-Demande Énergétique",
               "Moyennes Tmin/Tmax de 10 stations ANAMET (2013-2019) et implications pour la demande énergétique.")

add_image_with_frame(s7, p_clim, Inches(0.5), Inches(1.8), Inches(6.2), Inches(4.15))

add_card(s7, Inches(6.9), Inches(1.8), Inches(5.9), Inches(5.1), fill=WHITE, border=BORDER)
add_rect(s7, Inches(6.9), Inches(1.8), Inches(5.9), Inches(0.12), ORANGE)
add_text(s7, Inches(7.1), Inches(2.05), Inches(5.5), Inches(0.4),
         "Impacts Thermiques & Pointe Électrique", size=14, bold=True, color=ORANGE)

add_bullets(s7, Inches(7.1), Inches(2.45), Inches(5.5), Inches(4.2), [
    (f"Gradient des Tmax moyennes : +{mango_tmax - lome_tmax:.1f} °C :", f"La Tmax moyenne passe de {lome_tmax:.1f}°C à Lomé à {mango_tmax:.1f}°C à Mango dans les observations ANAMET."),
    (f"Pic observé à {max_observed:.0f} °C au Nord :", "Les mesures montrent des épisodes de chaleur extrême, notamment à Mango ; leur fréquence nécessite une série plus longue pour être estimée."),
    ("Limite de tendance :", "La période 2013-2019 permet de comparer les stations, mais elle est trop courte pour conclure à une hausse climatique décennale robuste."),
    ("Implication pour le réseau :", "Les températures élevées peuvent accroître la demande de refroidissement ; une étude de charge CEET est nécessaire pour quantifier cet effet."),
    ("Adaptation recommandée :", "Prioriser l'efficacité thermique des bâtiments et le pompage solaire dans les zones septentrionales exposées."),
])

kpi_card(s7, Inches(0.5), Inches(6.05), Inches(2.0), Inches(0.90), f"+{mango_tmax - lome_tmax:.1f} °C", "Gradient Tmax", "Lomé → Mango", TURQ)
kpi_card(s7, Inches(2.6), Inches(6.05), Inches(2.0), Inches(0.90), f"{max_observed:.0f} °C", "Pic observé", "ANAMET 2013-2019", ORANGE)
kpi_card(s7, Inches(4.7), Inches(6.05), Inches(2.0), Inches(0.90), f"{len(temp_city)} stations", "Climatologie", "ANAMET 2013-2019", PURP)
footer(s7, 7, source="ANAMET · 2013-2019")

# =========================================================================
# SLIDE 8 — MIX ÉNERGÉTIQUE & POTENTIEL SOLAIRE (NASA POWER)
# =========================================================================
s8 = add_slide()
section_header(s8, "Axe 7 · Mix & Potentiel Solaire",
               "Démystification du Mix & Gisement Solaire du Nord",
               "Analyse du bilan énergétique réel et cartographie du gisement photovoltaïque.")

add_image_with_frame(s8, p_solar, Inches(0.5), Inches(1.8), Inches(5.8), Inches(4.15))

add_card(s8, Inches(6.5), Inches(1.8), Inches(6.3), Inches(5.1), fill=WHITE, border=BORDER)
add_rect(s8, Inches(6.5), Inches(1.8), Inches(6.3), Inches(0.12), GOLD)
add_text(s8, Inches(6.7), Inches(2.05), Inches(5.9), Inches(0.4),
         "Le Paradoxe Renouvelable & Gisement Solaire", size=14, bold=True, color=TEAL)

add_bullets(s8, Inches(6.7), Inches(2.45), Inches(5.9), Inches(4.2), [
    ("Le 'Paradoxe Renouvelable' :", f"Le Togo affiche {k['ren_final']:.1f}% d'énergie renouvelable dans la consommation finale ; la source ne permet pas ici d'isoler précisément la part du bois non durable et des renouvelables modernes."),
    ("Gisement solaire favorable au Nord :", f"L'irradiation GHI culmine à {solar_dapaong:.2f} kWh/m²/j à Dapaong, soit environ +{solar_gain:.0f}% par rapport à Lomé ({solar_lome:.2f} kWh/m²/j)."),
    ("Centrale solaire de Blitta (50 MWc) :", "Prouve l'excellence de l'axe central pour injecter sur le réseau national."),
    ("Pompage solaire agricole :", "Indispensable pour sécuriser 2 à 3 récoltes par an face aux sécheresses dans les Savanes et la Kara."),
    ("Hydroélectricité (Nangbéto 65 MW) :", "Vulnérable aux variations pluviométriques, nécessitant une hybridation solaire flottante."),
])

kpi_card(s8, Inches(0.5), Inches(6.05), Inches(2.8), Inches(0.90), f"{solar_dapaong:.2f} kWh/m²/j", "GHI Dapaong", f"+{solar_gain:.0f}% vs Lomé", GOLD)
kpi_card(s8, Inches(3.5), Inches(6.05), Inches(2.8), Inches(0.90), "50 MWc Blitta", "Centrale Solaire", "Plus grand parc Togo", TEAL)
footer(s8, 8, source="NASA POWER · Banque mondiale")

# =========================================================================
# SLIDE 9 — MODÉLISATION PROSPECTIVE 2030 (3 SCÉNARIOS)
# =========================================================================
s9 = add_slide()
section_header(s9, "Axe 8 · Scénarios 2030",
               "Trois Trajectoires Prospectives & Matrice Coût-Bénéfice",
               "Scénarios illustratifs 2022-2030 : hypothèses de planification, et non prévisions économétriques.")

add_image_with_frame(s9, p_scen, Inches(0.5), Inches(1.8), Inches(7.2), Inches(4.15))

add_card(s9, Inches(7.9), Inches(1.8), Inches(4.9), Inches(5.1), fill=WHITE, border=BORDER)
add_rect(s9, Inches(7.9), Inches(1.8), Inches(4.9), Inches(0.12), TEAL)
add_text(s9, Inches(8.1), Inches(2.05), Inches(4.5), Inches(0.4),
         "Matrice Comparative des 3 Scénarios", size=14, bold=True, color=TEAL)

add_bullets(s9, Inches(8.1), Inches(2.45), Inches(4.5), Inches(4.2), [
    ("Scénario 1 : Tendanciel (Status Quo)", "• Accès élec : 66% (rural 29.5%)\n• Forêts : −650 km² perdus\n• Investissement : 200 M$\n• Bilan : Échec des ODD 7 et 15."),
    ("Scénario 2 : Modéré (Programmes renforcés)", "• Accès élec : 79% (rural 40.0%)\n• Forêts : −250 km²\n• Investissement : 750 M$\n• Bilan : Progrès partiel, rural sous-équipé."),
    ("Scénario 3 : Ambitieux (Transition Verte 1.5 Md$)", "• Accès élec : 95% (rural 60.0%)\n• Forêts : +350 km² (gain net reboisement)\n• CO₂ évité : 8.5 Mt cumulées\n• Raccordés : +3.8 M personnes\n• Bilan : Réussite ODD 7-13-15."),
])

kpi_card(s9, Inches(0.5), Inches(6.05), Inches(2.3), Inches(0.90), "66% S1", "Tendanciel", "3.4M sans élec", MUTED)
kpi_card(s9, Inches(2.95), Inches(6.05), Inches(2.3), Inches(0.90), "79% S2", "Modéré", "2.1M sans élec", TURQ)
kpi_card(s9, Inches(5.4), Inches(6.05), Inches(2.3), Inches(0.90), "95% S3", "Ambitieux", "1.5 Md$ investis", GOLD)
footer(s9, 9, source="Hypothèses de planification · non prévisions")

# =========================================================================
# SLIDE 10 — PLAN D'ACTION STRATÉGIQUE (5 PILIERS OPÉRATIONNELS)
# =========================================================================
s10 = add_slide()
section_header(s10, "Feuille de Route 2026-2030",
               "Plan d'Action Stratégique — 5 Piliers Opérationnels",
               "Recommandations prioritaires pour les politiques publiques, l'AT2ER, l'ODEF et les bailleurs.")

piliers = [
    ("PILIER 1", "Mini-Grids Solaires Décentralisés", "Déployer 2 000 mini-réseaux (50-200 kWc) dans les villages >250 hab. Partenariats Public-Privé (PPP) et subventions au raccordement.", "AT2ER / Bailleurs", "450 M$", TEAL),
    ("PILIER 2", "Transition Cuisson Propre & GPL", "Diffuser 1 million de foyers améliorés certifiés et subventionner la consigne de gaz GPL pour les ménages vulnérables.", "MERF / Ministère Énergie", "120 M$", ORANGE),
    ("PILIER 3", "Sauvegarde & Restauration des 53 Forêts", "Actualiser les Plans d'Aménagement Forestier (PAF) des Plateaux, installer des bornes GPS et planter 10 000 km de haies vives.", "ODEF / Communes", "80 M$", TURQ),
    ("PILIER 4", "Facilité Climat & Monétisation Article 6", "Structurer un fonds de transition de 1.5 Md$ en monétisant 12 Mt CO₂e/an de biomasse évitée sur les marchés carbone internationaux.", "Ministère Finances / FVC", "1.5 Md$", GOLD),
    ("PILIER 5", "Efficacité Énergétique & Pompage Solaire", "Imposer des normes thermiques d'isolation sur les bâtiments de Lomé et déployer 10 000 pompes solaires agricoles au Nord.", "CEET / Min. Agriculture", "150 M$", PURP),
]

for i, (tag, titre, desc, lead, budget, col) in enumerate(piliers):
    yp = Inches(1.80 + i * 0.98)
    add_card(s10, Inches(0.5), yp, Inches(12.333), Inches(0.88), fill=WHITE, border=BORDER)
    add_rect(s10, Inches(0.5), yp, Inches(0.12), Inches(0.88), col)

    # Badge Pilier
    add_rect(s10, Inches(0.75), yp + Inches(0.18), Inches(1.15), Inches(0.52), col, rounded=True)
    add_text(s10, Inches(0.75), yp + Inches(0.24), Inches(1.15), Inches(0.4), tag, size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    # Titre & Lead
    add_text(s10, Inches(2.05), yp + Inches(0.12), Inches(3.2), Inches(0.38), titre, size=12.5, bold=True, color=TEAL)
    add_text(s10, Inches(2.05), yp + Inches(0.48), Inches(3.2), Inches(0.32), f"Pilote : {lead}", size=9.5, bold=True, color=MUTED)

    # Description
    add_text(s10, Inches(5.35), yp + Inches(0.12), Inches(5.5), Inches(0.68), desc, size=10.5, color=INK)

    # Badge Budget
    add_rect(s10, Inches(11.0), yp + Inches(0.18), Inches(1.6), Inches(0.52), LIGHT, border=col, border_w=1.0, rounded=True)
    add_text(s10, Inches(11.0), yp + Inches(0.24), Inches(1.6), Inches(0.4), budget, size=11, bold=True, color=col, align=PP_ALIGN.CENTER)

footer(s10, 10, source="Recommandations à valider")

# Sauvegarde PPTX
prs.save(str(OUT))
print(f"✓ Rapport PowerPoint généré avec succès : {OUT}")
print(f"  Format : 16:9 Widescreen (13.333 x 7.5 pouces)")
print(f"  Nombre de slides : {len(prs.slides)}")

# Export automatique au format PDF via LibreOffice
try:
    cmd = ["libreoffice", "--headless", "--convert-to", "pdf", str(OUT), "--outdir", str(OUT.parent)]
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    pdf_path = OUT.with_suffix(".pdf")
    if pdf_path.exists():
        print(f"✓ Rapport PDF généré avec succès : {pdf_path}")
except Exception as err:
    print(f"  (Note conversion PDF : {err})")

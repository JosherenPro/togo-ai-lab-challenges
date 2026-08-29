"""Dashboard Streamlit — Défi 2 : Énergie & Transition Écologique au Togo.

Reprend la charte graphique officielle de Togo AI Lab (palette teal/gold/turq)
et la structure UX du dashboard du Défi 1 (hero banner, onglets, cartes
d'interprétation, sidebar teal, KPI en st.metric natif).
"""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent
AST = BASE / "assets"
DATA = BASE.parent / "data" / "processed" / "indicators.json"

FAVICON = AST / "opendata-favicon.png"
LOGO_PNG = AST / "logo-datalab.png"

st.set_page_config(
    page_title="Énergie & Transition Écologique au Togo — Togo AI Lab",
    page_icon=str(FAVICON) if FAVICON.exists() else "🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items=None,
)

LOGO_B64 = ""
if LOGO_PNG.exists():
    LOGO_B64 = base64.b64encode(LOGO_PNG.read_bytes()).decode("utf-8")

# ---------------------------------------------------------------- Palette officielle
C_TEAL = "#0B4F4A"
C_GOLD = "#F4B400"
C_TURQ = "#14877D"
C_ORG = "#D9622B"
C_PURP = "#7A4FA0"
C_INK = "#16302C"
C_MUTED = "#5D726E"
C_BG = "#F3F6F5"

REGION_COLORS = {
    "Maritime": C_TEAL,
    "Plateaux": C_TURQ,
    "Centrale": C_GOLD,
    "Kara": C_ORG,
    "Savanes": C_PURP,
}
COLORWAY = [C_TEAL, C_GOLD, C_TURQ, C_ORG, C_PURP]

# ---------------------------------------------------------------- SVG Icons
SVG_INFO = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#14877D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:6px;"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>"""
SVG_WARN = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#F4B400" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:6px;"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>"""
SVG_ALERT = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#D9622B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:6px;"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>"""
SVG_BOLT = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>"""
SVG_LEAF = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#14877D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19.8 2c1 4 .5 6.5-2.5 9.5C15 13.5 12 14 11 20Z"></path><path d="M2 21c0-3 1.85-5.36 5.08-6"></path></svg>"""
SVG_FIRE = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#D9622B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"></path></svg>"""
SVG_DROP = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"></path></svg>"""
SVG_TREE = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#14877D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M10 10v.2A3 3 0 1 1 5.6 7 3 3 0 0 1 10 10Zm0 0v-.2A3 3 0 1 0 5.6 13 3 3 0 0 0 10 10Zm0 0v10"/><path d="M12 22v-8"/><path d="M9 22h6"/></svg>"""
SVG_THERMO = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#C0392B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4 4 0 1 0 5 0z"></path></svg>"""
SVG_FACTORY = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#D9622B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M2 20V8l5 4V8l5 4V8l5 4V4h3v16Z"/><path d="M6 16h2"/><path d="M11 16h2"/><path d="M16 16h2"/></svg>"""
SVG_MAP = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg>"""
SVG_BULB = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F4B400" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8a6 6 0 0 0-12 0c0 1.31.5 2.5 1.5 3.5.76.76 1.23 1.52 1.41 2.5"/></svg>"""
SVG_DL = """<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>"""
SVG_BAR = """<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:6px;"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>"""
SVG_REFRESH = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M3 12a9 9 0 0 1 15-6.7L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-15 6.7L3 16"/><path d="M8 16H3v5"/></svg>"""

# ---------------------------------------------------------------- CSS
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap');

html, body, .stApp, p, label, button, input, textarea, select,
div[data-testid="stMarkdownContainer"] {{
    font-family: 'Poppins', sans-serif !important;
}}

.stApp {{
    background: {C_BG} !important;
    color: {C_INK};
}}

.stApp > header {{
    background: {C_BG} !important;
}}

.block-container {{
    padding-top: 1.25rem !important;
    padding-left: 2.25rem !important;
    padding-right: 2.25rem !important;
    padding-bottom: 3rem !important;
    max-width: 100% !important;
}}

.main .block-container {{
    background: {C_BG};
}}

.main [data-testid="stMarkdownContainer"] p:not(.note-limite),
.main [data-testid="stMarkdownContainer"] li,
.main [data-testid="stWidgetLabel"] p,
.main [data-testid="stWidgetLabel"] label {{
    color: {C_INK} !important;
}}

.main [data-testid="stMarkdownContainer"] p:not(.note-limite),
.main [data-testid="stMarkdownContainer"] li {{
    font-size: 14.5px;
    line-height: 1.55;
}}

/* Hero Banner */
.hero-banner {{
    background: radial-gradient(circle at 12% 25%, rgba(244,180,0,0.14), transparent 45%),
                radial-gradient(circle at 85% 75%, rgba(20,135,125,0.25), transparent 50%),
                linear-gradient(120deg, #0B4F4A 0%, #106B63 55%, #14877D 100%);
    padding: 2.4rem 2.5rem 2.6rem;
    border-radius: 14px;
    color: white;
    margin: -0.5rem 0 1.5rem 0;
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 36px rgba(11, 79, 74, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.12);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 2rem;
}}

.hero-banner::after {{
    content: "";
    position: absolute;
    right: -40px;
    top: -40px;
    width: 240px;
    height: 240px;
    border-radius: 50%;
    border: 1px solid rgba(255,255,255,0.10);
    pointer-events: none;
}}

.hero-content {{ flex: 1; position: relative; z-index: 2; }}

.hero-eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    color: {C_GOLD};
    background: rgba(244, 180, 0, 0.14);
    border: 1px solid rgba(244, 180, 0, 0.40);
    padding: 5px 12px;
    border-radius: 20px;
    margin-bottom: 12px;
}}

.hero-banner h1 {{
    margin: 0;
    font-size: clamp(1.75rem, 2.7vw, 2.3rem);
    font-weight: 700;
    letter-spacing: -0.02em;
    font-family: 'Space Grotesk', sans-serif;
    color: #FFFFFF;
    line-height: 1.2;
}}

.hero-banner p {{
    margin: 10px 0 0 0;
    color: rgba(255, 255, 255, 0.88) !important;
    font-size: 14.5px;
    line-height: 1.55;
    max-width: 48rem;
}}

.hero-logo-box {{
    background: rgba(255, 255, 255, 0.95);
    padding: 14px 20px;
    border-radius: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    border: 2px solid rgba(244, 180, 0, 0.6);
    flex-shrink: 0;
    position: relative;
    z-index: 2;
}}

.hero-logo-box span {{
    font-size: 10.5px;
    font-weight: 700;
    color: {C_TEAL};
    letter-spacing: 0.5px;
    text-transform: uppercase;
}}

/* Métriques KPI */
div[data-testid="stMetric"] {{
    background: #FFFFFF !important;
    border-radius: 12px !important;
    padding: 1.2rem 1.1rem 1.05rem !important;
    box-shadow: 0 8px 24px rgba(11, 79, 74, 0.08) !important;
    border: 1px solid #E2ECE9 !important;
    border-bottom: 3.5px solid {C_GOLD} !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}}

div[data-testid="stMetric"]:hover {{
    transform: translateY(-3px);
    box-shadow: 0 14px 32px rgba(11, 79, 74, 0.14) !important;
}}

div[data-testid="stMetricValue"] {{
    font-family: 'Space Grotesk', sans-serif !important;
    color: {C_TEAL} !important;
    font-size: clamp(1.4rem, 2vw, 1.85rem) !important;
    font-weight: 700 !important;
}}

label[data-testid="stMetricLabel"],
label[data-testid="stMetricLabel"] *,
label[data-testid="stMetricLabel"] p {{
    font-size: 12.5px !important;
    color: {C_MUTED} !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.4px !important;
    line-height: 1.3 !important;
}}

/* Onglets */
.stTabs {{
    width: 100% !important;
    max-width: none !important;
}}

.stTabs > div,
.stTabs > div > div,
.stTabs [role="tablist"] {{
    width: 100% !important;
    max-width: none !important;
}}

.stTabs [data-baseweb="tab-list"],
.stTabs [role="tablist"] {{
    display: flex !important;
    gap: 6px;
    background: #FFFFFF;
    padding: 6px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(11, 79, 74, 0.05);
    border: 1px solid #E2ECE9;
    width: 100% !important;
    min-width: 100% !important;
    max-width: none !important;
    justify-content: stretch !important;
    flex-wrap: nowrap !important;
    overflow-x: auto !important;
    scrollbar-width: thin;
}}

.stTabs [data-baseweb="tab"],
.stTabs [data-testid="stTab"] {{
    flex: 1 1 120px !important;
    min-width: 120px !important;
    max-width: none !important;
    justify-content: center;
    text-align: center;
    white-space: nowrap !important;
    word-break: keep-all !important;
    overflow: hidden;
    text-overflow: ellipsis;
    background-color: transparent;
    border-radius: 8px;
    padding: 10px 14px;
    font-weight: 600;
    font-size: 13.5px;
    color: {C_MUTED};
    transition: all 0.2s ease;
}}

.stTabs [data-baseweb="tab"]:hover,
.stTabs [data-testid="stTab"]:hover {{
    color: {C_TEAL};
    background: rgba(11, 79, 74, 0.06);
}}

.stTabs [aria-selected="true"] {{
    background: linear-gradient(120deg, #0B4F4A 0%, #106B63 100%) !important;
    color: #FFFFFF !important;
    box-shadow: 0 4px 12px rgba(11, 79, 74, 0.22);
}}

.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {{
    display: none;
}}

.stTabs [data-baseweb="tab"] > div,
.stTabs [data-testid="stTab"] > div {{
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap !important;
}}

/* Cartes d'interprétation */
.interpretation {{
    color: {C_INK} !important;
    background: #EAF4F2;
    border-left: 4px solid {C_TURQ};
    padding: 12px 16px;
    border-radius: 8px;
    margin: 12px 0 16px;
    font-size: 14px;
    line-height: 1.55;
    box-shadow: 0 1px 4px rgba(0,0,0,0.02);
}}
.interpretation strong {{ color: {C_TEAL} !important; }}

.note-limite {{
    color: #5A4700 !important;
    background: #FFF8E6;
    border-left: 4px solid {C_GOLD};
    padding: 12px 16px;
    border-radius: 8px;
    margin-top: 14px;
    font-size: 13.5px;
    line-height: 1.55;
    box-shadow: 0 1px 4px rgba(0,0,0,0.02);
}}

.alert-box {{
    color: #6B2200;
    background: #FFF1ED;
    border-left: 4px solid {C_ORG};
    padding: 12px 16px;
    border-radius: 8px;
    margin: 12px 0 16px;
    font-size: 13.5px;
    line-height: 1.55;
}}

.section-head {{
    display: flex;
    align-items: center;
    font-size: 15px;
    font-weight: 700;
    color: {C_TEAL};
    padding: 6px 0;
    margin: 18px 0 10px;
    border-bottom: 2px solid #E2ECE9;
    letter-spacing: 0.3px;
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0B4F4A 0%, #106B63 100%) !important;
    border-right: 1px solid rgba(244, 180, 0, 0.35);
}}

section[data-testid="stSidebar"] > div {{
    background: transparent !important;
}}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
    color: rgba(255, 255, 255, 0.88) !important;
}}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] b {{
    color: #FFFFFF !important;
}}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{
    color: #FFFFFF !important;
    font-family: 'Space Grotesk', sans-serif !important;
}}

section[data-testid="stSidebar"] hr {{
    border-color: rgba(255, 255, 255, 0.18) !important;
}}

section[data-testid="stSidebar"] [data-baseweb="select"] > div {{
    background: #FFFFFF !important;
    border: 0 !important;
    border-radius: 10px !important;
    min-height: 42px;
}}

section[data-testid="stSidebar"] [data-baseweb="select"] * {{
    color: {C_INK} !important;
}}

section[data-testid="stSidebar"] [data-baseweb="input"] > div {{
    background: #FFFFFF !important;
    border: 0 !important;
    border-radius: 10px !important;
}}

section[data-testid="stSidebar"] [data-baseweb="input"] input {{
    color: {C_INK} !important;
}}

section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
    color: rgba(255, 255, 255, 0.78) !important;
    line-height: 1.45 !important;
}}

section[data-testid="stSidebar"] a {{
    color: {C_GOLD} !important;
    font-weight: 500;
}}

section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] label {{
    color: #FFFFFF !important;
}}

.sidebar-brand {{ padding: 0.5rem 0.25rem 1.25rem; }}

.sidebar-kicker {{
    display: inline-block;
    color: {C_GOLD};
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}}

.sidebar-brand h2 {{
    color: #FFFFFF;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.55rem;
    line-height: 1.05;
    margin: 0.65rem 0 0.5rem;
}}

.sidebar-brand p {{
    color: rgba(255, 255, 255, 0.76);
    font-size: 0.82rem;
    margin: 0;
    line-height: 1.45;
}}

.sidebar-label {{
    color: {C_GOLD};
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin: 0.3rem 0 0.35rem;
}}

/* Recommandation cards */
.rec-card {{
    background: #FFFFFF;
    border: 1px solid #E2ECE9;
    border-radius: 10px;
    padding: 12px 18px;
    margin-bottom: 10px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.02);
    display: flex;
    align-items: flex-start;
    gap: 8px;
}}
.rec-card .badge {{
    background: {C_TEAL};
    color: white;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 4px;
    flex-shrink: 0;
}}
.rec-card .body {{ color: {C_INK}; font-size: 13.5px; line-height: 1.5; }}
.rec-card .body strong {{ color: {C_TEAL}; }}

/* Bouton de téléchargement */
.stDownloadButton button {{
    background: linear-gradient(120deg, #0B4F4A 0%, #106B63 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.1rem !important;
}}

/* Responsive */
@media (max-width: 768px) {{
    .block-container {{ padding: 0.75rem 0.75rem 2rem !important; }}
    .hero-banner {{ flex-direction: column; align-items: flex-start; padding: 1.5rem; }}
    .hero-logo-box {{ align-self: flex-start; }}
    .stTabs [data-baseweb="tab-list"],
    .stTabs [role="tablist"] {{ overflow-x: auto; flex-wrap: nowrap; justify-content: flex-start !important; }}
    .stTabs [data-baseweb="tab"],
    .stTabs [data-testid="stTab"] {{ flex: 0 0 142px !important; min-width: 142px !important; white-space: nowrap; }}
}}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- Chargement des données
@st.cache_data
def load_data():
    with DATA.open() as f:
        return json.load(f)


@st.cache_data
def load_cities():
    return json.loads((AST / "cities.json").read_text())


@st.cache_data
def load_protected_geojson():
    pa = json.loads((AST / "protected_areas.geojson").read_text())
    return pa


data = load_data()
kpis = data["kpis"]
series = kpis["series"]
emissions = pd.DataFrame(data["emissions"])
temperatures = pd.DataFrame(data["temperatures"])
protected_areas = pd.DataFrame(data["protected_areas"])
renewables = pd.DataFrame(data["renewables"])
co2_energy = pd.DataFrame(data["co2_energy"])
cities = load_cities()
pa_geo = load_protected_geojson()

# ---------------------------------------------------------------- Helpers
def style_figure(fig):
    fig.update_layout(
        font=dict(family="Poppins, sans-serif", color=C_INK, size=12),
        plot_bgcolor="white", paper_bgcolor="white",
        title_text="", title_font=dict(size=14, color=C_TEAL), colorway=COLORWAY,
        margin=dict(t=30, l=40, r=20, b=30),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EEF1EF",
                     zeroline=False, linecolor="#DDE4E1")
    fig.update_yaxes(showgrid=True, gridcolor="#EEF1EF",
                     zeroline=False, linecolor="#DDE4E1")
    return fig


def section_h(t, icon=SVG_BAR):
    st.markdown(f'<div class="section-head">{icon} {t}</div>',
                unsafe_allow_html=True)


def interpretation(t):
    st.markdown(f'<div class="interpretation">{SVG_INFO} <strong>Constat analytique :</strong> {t}</div>',
                unsafe_allow_html=True)


def note(t):
    st.markdown(f'<div class="note-limite">{SVG_WARN} <strong>Précision méthodologique :</strong> {t}</div>',
                unsafe_allow_html=True)


def alert_box(t):
    st.markdown(f'<div class="alert-box">{SVG_ALERT} <strong>Alerte de vigilance :</strong> {t}</div>',
                unsafe_allow_html=True)


def bar(x, y, color, height=300, text=None):
    fig = go.Figure(go.Bar(
        x=x, y=y, marker_color=color, text=text or y,
        textposition="auto" if text is None else "outside",
    ))
    fig.update_layout(height=height, margin=dict(t=25, r=10, b=25, l=40),
                      showlegend=False)
    return style_figure(fig)


def line_multi(years, series_dict, colors, height=350):
    fig = go.Figure()
    for (name, vals), col in zip(series_dict.items(), colors):
        fig.add_trace(go.Scatter(x=years, y=vals, mode="lines+markers",
                                 name=name, line=dict(color=col, width=3),
                                 marker=dict(size=7)))
    fig.update_layout(height=height, margin=dict(t=25, r=10, b=35, l=40),
                      legend=dict(orientation="h", y=-0.18))
    return style_figure(fig)


def pie(labels, values, colors, height=300, title=""):
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=.4,
                            marker_colors=colors))
    fig.update_layout(height=height, margin=dict(t=25, r=10, b=25, l=10),
                      title_text=title, title_font=dict(size=14, color=C_TEAL))
    return style_figure(fig)


def render_folium(fmap, height=560):
    html = fmap.get_root().render()
    html = html.replace(
        "</head>",
        f"<style>html,body{{margin:0;padding:0;width:100%;height:{height}px;overflow:hidden}}.folium-map{{width:100%!important;height:{height}px!important}}</style></head>",
        1,
    )
    st.components.v1.html(html, height=height + 6)


# ---------------------------------------------------------------- Hero
logo_img_html = (
    f'<img src="data:image/png;base64,{LOGO_B64}" height="52" alt="Togo AI Lab Logo" />'
    if LOGO_B64 else '<div style="font-size:32px;font-weight:700;color:#0B4F4A;">DATA LAB</div>'
)

st.markdown(f"""
<div class="hero-banner">
  <div class="hero-content">
    <div class="hero-eyebrow">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="{C_GOLD}"><path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/></svg>
      TOGO AI LAB · DÉFI 2 · ENVIRONNEMENT
    </div>
    <h1>Énergie &amp; Transition Écologique au Togo</h1>
    <p>Diagnostic data-driven pour électrifier les villages, développer les énergies propres et protéger les forêts à l'horizon 2030. <strong>6 datasets officiels, 53 forêts classées cartographiées, 20 axes d'analyse.</strong></p>
  </div>
  <div class="hero-logo-box">
    {logo_img_html}
    <span>Togo AI Lab</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- Sidebar
st.sidebar.markdown("""
<div class="sidebar-brand">
  <div class="sidebar-kicker">TOGO AI LAB · DÉFI 2</div>
  <h2>Énergie &<br>Climat</h2>
  <p>Explorez l'accès à l'électricité, la cuisson, les émissions, le climat et les forêts classées du Togo.</p>
</div>
<div class="sidebar-label">Filtrer l'analyse</div>
""", unsafe_allow_html=True)

annee_elec = st.sidebar.slider(
    "Année d'analyse (accès électricité)",
    min_value=int(min(series["elec_total"], key=lambda p: p["year"])["year"]),
    max_value=int(max(series["elec_total"], key=lambda p: p["year"])["year"]),
    value=int(max(series["elec_total"], key=lambda p: p["year"])["year"]),
    step=1,
    key="filter_year",
)

regions_disp = ["Maritime", "Plateaux", "Centrale", "Kara", "Savanes"]
selected_regions = st.sidebar.multiselect(
    "Régions",
    regions_disp,
    default=regions_disp,
    help="Filtrer l'analyse par région (KPI, forêts, climat).",
    key="filter_regions",
)
if not selected_regions:
    selected_regions = regions_disp

gaz_options = sorted(emissions["type_gaz"].unique())
selected_gaz = st.sidebar.multiselect(
    "Gaz (émissions)", gaz_options, default=gaz_options,
    key="filter_gaz",
)

if st.sidebar.button("Réinitialiser les filtres", icon=":material/refresh:",
                     width="stretch"):
    for key in ("filter_year", "filter_regions", "filter_gaz"):
        st.session_state.pop(key, None)
    st.rerun()

st.sidebar.markdown("---")
n_pa = len(protected_areas)
st.sidebar.caption(
    f"{n_pa} forêts classées analysées\n\n"
    f"{len(temperatures['ville'].unique())} villes sous observation climatique\n\n"
    f"6 datasets officiels consolidés"
)
st.sidebar.markdown(
    '<p style="font-size:11.5px;color:rgba(255,255,255,0.7);">Données ouvertes : '
    '<a href="https://datalab.gouv.tg" target="_blank">datalab.gouv.tg</a></p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- Indicateurs dynamiques
def get_value_at_year(series_list, year):
    """Trouve la valeur la plus proche pour une année donnée."""
    closest = min(series_list, key=lambda p: abs(p["year"] - year))
    return closest["value"]


elec_total_y = get_value_at_year(series["elec_total"], annee_elec)
elec_urbain_y = get_value_at_year(series["elec_urbain"], annee_elec)
elec_rural_y = get_value_at_year(series["elec_rural"], annee_elec)
elec_gap_y = elec_urbain_y - elec_rural_y
pop_non_elec_y = (1 - elec_total_y / 100) * kpis["pop_total"]

# ---------------------------------------------------------------- Navigation par onglets
tabs = st.tabs([
    "Vue d'ensemble",
    "Accès à l'électricité",
    "Cuisson & forêts",
    "Émissions",
    "Climat & températures",
    "Cartographie forêts",
    "Scénarios 2030",
    "Recommandations",
    "Méthodologie",
])

# =================================================================
# 1. VUE D'ENSEMBLE
# =================================================================
with tabs[0]:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Accès électricité (2022)", f"{elec_total_y:.1f} %",
              help="Banque Mondiale — 1998-2022")
    c2.metric("Population", f"{kpis['pop_total']/1e6:.2f} M",
              delta=f"Urbain {kpis['pop_urbain_pct']:.0f}% · Rural {kpis['pop_rural_pct']:.0f}%",
              delta_color="off")
    c3.metric("Surface forêt", f"{kpis['forest_km2']:,.0f} km²",
              delta=f"{kpis['forest_pct']:.1f}% du territoire",
              delta_color="off")
    c4.metric("Énergie renouvelable", f"{kpis['ren_final']:.1f} %",
              delta="consommation finale 2021", delta_color="off")
    c5.metric("PIB/hab", f"{kpis['gdp_pc']:,.0f} $",
              delta=f"Croissance +{kpis['gdp_growth']:.1f}% (2023)",
              delta_color="off")

    section_h("Trajectoire 1990-2023 — Électricité, forêts, démographie")
    c1, c2 = st.columns(2)
    with c1:
        years = [p["year"] for p in series["elec_total"]]
        s = {
            "Total": [p["value"] for p in series["elec_total"]],
            "Urbain": [p["value"] for p in series["elec_urbain"]],
            "Rural": [p["value"] for p in series["elec_rural"]],
        }
        fig = line_multi(years, s, [C_TEAL, C_TURQ, C_ORG])
        fig.update_layout(title_text="Accès à l'électricité (% population)")
        st.plotly_chart(fig, width="stretch")
    with c2:
        years = [p["year"] for p in series["forest_km2"]]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=years, y=[p["value"] for p in series["forest_km2"]],
            mode="lines+markers", name="Surface forêt",
            line=dict(color=C_TURQ, width=2.5),
            fill="tozeroy", fillcolor="rgba(20,135,125,0.18)",
        ))
        fig = style_figure(fig)
        fig.update_layout(title_text="Surface forestière (km²)",
                          height=350, margin=dict(t=30, l=40, r=20, b=30),
                          showlegend=False)
        st.plotly_chart(fig, width="stretch")

    interpretation(
        f"En 25 ans, l'accès à l'électricité est passé de 15% (1998) à "
        f"<strong>{elec_total_y:.0f}% (2022)</strong>. Mais l'écart "
        f"urbain-rural reste de <strong>{elec_gap_y:.0f} points</strong> "
        f"et <strong>{pop_non_elec_y/1e6:.1f} millions de Togolais</strong> "
        "vivent toujours sans électricité. La surface forestière a perdu "
        f"<strong>{(16000-kpis['forest_km2']):,.0f} km² en 31 ans</strong>, "
        "en grande partie à cause de la collecte de bois-énergie."
    )

    section_h("Répartition régionale des forêts classées", SVG_TREE)
    pa_count = protected_areas["region"].value_counts()
    c1, c2, c3, c4, c5 = st.columns(5)
    for col, region in zip([c1, c2, c3, c4, c5], regions_disp):
        n = pa_count.get(region, 0)
        col.metric(region, f"{n}",
                   delta="forêts classées" if n > 0 else "aucune",
                   delta_color="off")

# =================================================================
# 2. ACCÈS À L'ÉLECTRICITÉ
# =================================================================
with tabs[1]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("National", f"{elec_total_y:.1f} %",
              delta=f"+{(elec_total_y-15):.0f} pts vs 1998",
              delta_color="normal")
    c2.metric("Urbain", f"{elec_urbain_y:.1f} %",
              delta="saturation proche", delta_color="off")
    c3.metric("Rural", f"{elec_rural_y:.1f} %",
              delta=f"gap {elec_gap_y:.0f} pts", delta_color="inverse")
    c4.metric("Sans électricité", f"{pop_non_elec_y/1e6:.2f} M",
              delta="axe électrification rurale", delta_color="inverse")

    section_h("Trajectoire d'électrification 1998-2022", SVG_BOLT)
    years = [p["year"] for p in series["elec_total"]]
    s = {
        "Total": [p["value"] for p in series["elec_total"]],
        "Urbain": [p["value"] for p in series["elec_urbain"]],
        "Rural": [p["value"] for p in series["elec_rural"]],
    }
    fig = line_multi(years, s, [C_TEAL, C_TURQ, C_ORG], height=400)
    fig.update_layout(title_text="Accès à l'électricité — % de la population",
                      yaxis_title="%")
    st.plotly_chart(fig, width="stretch")

    interpretation(
        f"Le rural a gagné <strong>{(elec_rural_y-series['elec_rural'][0]['value']):.0f} points</strong> "
        f"contre <strong>{(elec_urbain_y-series['elec_urbain'][0]['value']):.0f} en urbain</strong> "
        f"depuis 1998. Sans accélération, l'objectif 100% en 2030 impose de raccorder "
        f"<strong>~3 millions de personnes en 7 ans</strong>."
    )

    section_h("Solutions décentralisées — Recommandations prioritaires", SVG_BULB)
    c1, c2 = st.columns(2)
    with c1:
        interpretation(
            "<strong>Mini-grids solaires</strong> : rentables dès 150-200 ménages "
            "en zone rurale isolée. Coût : ~250 M USD pour 2 000 mini-grids. "
            "Modèles de référence : Mali (Yeleen), Sénégal."
        )
    with c2:
        interpretation(
            "<strong>Solar Home Systems PAYG</strong> : ~5-8 USD/mois (kW·h inclus) "
            "pour électrifier un ménage rural sans subvention directe. "
            "Modèles : M-Kopa, Zola Electric, BBOXX."
        )
    alert_box(
        "<strong>Dépendance aux importations</strong> : 80% de l'électricité "
        "togolaise provient de la centrale thermique de Lomé (fioul lourd importé). "
        "L'extension du réseau national aggrave la facture pétrolière."
    )

# =================================================================
# 3. CUISSON & FORÊTS
# =================================================================
with tabs[2]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Cuisson propre (total)", f"{kpis['cook_total']:.1f} %",
              delta="gaz, élec, foyers améliorés", delta_color="off")
    c2.metric("Urbain", f"{kpis['cook_urbain']:.1f} %",
              delta_color="off")
    c3.metric("Rural", f"{kpis['cook_rural']:.1f} %",
              delta="quasi-100% biomasse", delta_color="inverse")
    c4.metric("CO₂ évitable", f"{kpis['co2_avoidable_mt']:.1f} Mt/an",
              delta="si 100% cuisson propre", delta_color="off")

    section_h("Trajectoire cuisson propre 2000-2022", SVG_FIRE)
    years = [p["year"] for p in series["cook_total"]]
    s = {
        "Total": [p["value"] for p in series["cook_total"]],
        "Rural": [p["value"] for p in series["cook_rural"]],
    }
    fig = line_multi(years, s, [C_GOLD, C_ORG])
    fig.update_layout(title_text="Accès combustibles propres (%)",
                      yaxis_title="% ménages")
    st.plotly_chart(fig, width="stretch")

    section_h("Impact forêts et santé", SVG_TREE)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(bar(
            ["Forêt 1990", "Forêt 2021", "Perte cumulée"],
            [16000, kpis['forest_km2'], 16000 - kpis['forest_km2']],
            [C_TURQ, C_TURQ, C_ORG], height=300,
        ), width="stretch")
    with c2:
        deces_evit = (1 - kpis['cook_total'] / 100) * kpis["pop_total"] * 0.005
        st.plotly_chart(bar(
            ["Population rurale", "Cuisant au bois", "Décès évitables/an"],
            [kpis["pop_total"] * kpis["pop_rural_pct"] / 100 / 1e6,
             kpis["pop_total"] * (1 - kpis["cook_total"]/100) / 1e6,
             deces_evit / 1000],
            [C_TEAL, C_ORG, C_RED := "#C0392B"], height=300,
        ), width="stretch")

    interpretation(
        f"<strong>{kpis['pop_total']/1e6:.1f} millions de Togolais</strong> "
        "cuisent encore au bois ou au charbon. Le passage à 100% de cuisson "
        f"propre éviterait <strong>{kpis['co2_avoidable_mt']:.1f} Mt CO₂e/an</strong> "
        f"et <strong>~{deces_evit:,.0f} décès prématurés/an</strong> "
        "(pollution intérieure OMS)."
    )
    note(
        "Inégalités de genre : la collecte de bois mobilise 2-4 h/jour pour "
        "les femmes et les filles en zone rurale, au détriment de la scolarisation."
    )

# =================================================================
# 4. ÉMISSIONS
# =================================================================
with tabs[3]:
    if not emissions.empty:
        emi_2018 = emissions[
            (emissions["year"] == 2018) & (emissions["secteur"] != "Total")
        ].copy()
        sectors = emi_2018.groupby("secteur")["value"].sum().sort_values(ascending=False)

        c1, c2, c3, c4 = st.columns(4)
        total_2018 = sum(r["value"] for r in data["emissions"]
                         if r["year"] == 2018 and r["secteur"] == "Total" and r["type_gaz"] == "Total")
        c1.metric("Total GES 2018", f"{total_2018/1000:.1f} kt CO₂e",
                  delta="Inventaire national", delta_color="off")
        c2.metric("Énergie", f"{sectors.get('Energie', 0):.0f} Gg",
                  delta=f"{sectors.get('Energie', 0)/total_2018*100:.1f}% du total",
                  delta_color="off")
        c3.metric("Agriculture", f"{sectors.get('Agriculture', 0):.0f} Gg",
                  delta=f"{sectors.get('Agriculture', 0)/total_2018*100:.1f}% du total",
                  delta_color="off")
        c4.metric("CO₂ secteur élec.", f"{co2_energy['value'].dropna().iloc[-1]:.3f} Mt",
                  delta="dernière année dispo.", delta_color="off")

        section_h("Émissions par secteur (2018)", SVG_FACTORY)
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(bar(
                sectors.index.tolist()[::-1],
                sectors.values.tolist()[::-1],
                [C_TEAL] * len(sectors),
            ), width="stretch")
        with c2:
            colors = [C_TEAL, C_GOLD, C_TURQ, C_ORG, C_PURP][:len(sectors)]
            st.plotly_chart(pie(
                sectors.index.tolist(),
                sectors.values.tolist(),
                colors,
            ), width="stretch")

        section_h("Émissions par type de gaz")
        gaz_data = emi_2018.groupby("type_gaz")["value"].sum()
        st.plotly_chart(bar(
            gaz_data.index.tolist(),
            gaz_data.values.tolist(),
            [C_ORG] * len(gaz_data),
        ), width="stretch")

    interpretation(
        f"L'<strong>énergie représente {sectors.get('Energie', 0)/total_2018*100:.1f}%</strong> "
        "des émissions GES nationales (2018). Mais la combustion de biomasse domestique "
        f"n'est PAS comptabilisée — son inclusion ajouterait {kpis['co2_avoidable_mt']:.1f} "
        "Mt CO₂e/an, soit l'équivalent du doublement du total national."
    )

    section_h("CO₂ du secteur électrique (1970-2022)", SVG_FACTORY)
    if not co2_energy.empty:
        co2e_clean = co2_energy.dropna(subset=["value"]).sort_values("year")
        st.plotly_chart(bar(
            co2e_clean["year"].astype(str).tolist(),
            co2e_clean["value"].tolist(),
            C_RED, height=350, text=[f"{v:.2f}" for v in co2e_clean["value"]],
        ), width="stretch")

    note(
        "Comparaison sous-régionale (2022) : Togo ~0,4 t CO₂/hab, Ghana ~0,6 t, "
        "Côte d'Ivoire ~0,5 t, Burkina ~0,2 t, Benin ~0,5 t."
    )

# =================================================================
# 5. CLIMAT & TEMPÉRATURES
# =================================================================
with tabs[4]:
    if not temperatures.empty:
        section_h("Évolution des températures — 10 villes togolaises", SVG_THERMO)
        ann = temperatures.groupby(["ville", "year"], as_index=False)["value"].mean()
        years = sorted(ann["year"].unique())
        s = {}
        for v in sorted(ann["ville"].unique()):
            sub = ann[ann["ville"] == v].sort_values("year")
            s[v] = sub["value"].tolist()
        colors = COLORWAY + [C_PURP, C_RED, C_TEAL, C_TURQ, C_GOLD]
        fig = line_multi(years, s, colors, height=380)
        fig.update_layout(title_text="Température moyenne mensuelle (°C)",
                          yaxis_title="°C")
        st.plotly_chart(fig, width="stretch")

        c1, c2 = st.columns(2)
        with c1:
            tmin = temperatures[
                temperatures["type_temp"].str.contains("minim", case=False, na=False)
            ]
            ann_min = tmin.groupby(["ville", "year"], as_index=False)["value"].mean()
            s_min = {v: ann_min[ann_min["ville"] == v].sort_values("year")["value"].tolist()
                     for v in sorted(ann_min["ville"].unique())}
            st.plotly_chart(line_multi(
                years[:len(s_min[list(s_min.keys())[0]])],
                s_min, colors, height=320,
            ).update_layout(title_text="Températures minimales (°C)"),
                width="stretch")
        with c2:
            tmax = temperatures[
                temperatures["type_temp"].str.contains("maxim", case=False, na=False)
            ]
            ann_max = tmax.groupby(["ville", "year"], as_index=False)["value"].mean()
            s_max = {v: ann_max[ann_max["ville"] == v].sort_values("year")["value"].tolist()
                     for v in sorted(ann_max["ville"].unique())}
            st.plotly_chart(line_multi(
                years[:len(s_max[list(s_max.keys())[0]])],
                s_max, colors, height=320,
            ).update_layout(title_text="Températures maximales (°C)"),
                width="stretch")

        section_h("Carte des villes — Gradient Sud-Nord", SVG_MAP)
        rows = []
        for v, (lat, lon) in cities.items():
            sub = temperatures[temperatures["ville"] == v]
            if not sub.empty:
                rows.append({
                    "ville": v, "lat": lat, "lon": lon,
                    "temp_moy": sub["value"].mean(),
                })
        df_cities = pd.DataFrame(rows)
        # Carte Folium (pas de clé API requise)
        try:
            import folium
            m = folium.Map(
                location=[8.5, 1.0], zoom_start=6,
                tiles="CartoDB positron", control_scale=True,
            )
            # Gradient color by temp
            tmin, tmax = df_cities["temp_moy"].min(), df_cities["temp_moy"].max()

            def temp_color(t):
                # Rouge = chaud, Bleu = froid
                if tmax == tmin:
                    return "#D9622B"
                ratio = (t - tmin) / (tmax - tmin)
                # Interp simple entre #14877D (froid) et #D9622B (chaud)
                r = int(0x14 + (0xD9 - 0x14) * ratio)
                g = int(0x87 + (0x62 - 0x87) * ratio)
                b = int(0x7D + (0x2B - 0x7D) * ratio)
                return f"#{r:02x}{g:02x}{b:02x}"

            for _, r in df_cities.iterrows():
                col = temp_color(r["temp_moy"])
                popup_html = (
                    f"<b>{r['ville']}</b><br>"
                    f"Température moyenne : {r['temp_moy']:.1f} °C"
                )
                folium.CircleMarker(
                    location=[r["lat"], r["lon"]],
                    radius=10, color=col, fill=True, fill_color=col,
                    fill_opacity=0.85, weight=2,
                    popup=folium.Popup(popup_html, max_width=250),
                    tooltip=f"{r['ville']} — {r['temp_moy']:.1f}°C",
                ).add_to(m)
            # Légende gradient
            legend_html = (
                '<div style="position:fixed;top:18px;left:58px;z-index:9999;'
                'background:white;border:1px solid #D6E2DF;border-radius:10px;'
                'padding:10px 12px;box-shadow:0 3px 12px rgba(11,79,74,.12);'
                'font:12px Poppins,Arial,sans-serif;color:#16302C;">'
                '<div style="font-weight:700;color:#0B4F4A;margin-bottom:6px;">'
                'Température moyenne (°C)</div>'
                f'<div style="margin-bottom:3px;">'
                f'<span style="display:inline-block;width:14px;height:14px;'
                f'background:#14877D;margin-right:6px;border-radius:50%;"></span>'
                f'{tmin:.1f}°C (Lomé)</div>'
                f'<div style="margin-bottom:3px;">'
                f'<span style="display:inline-block;width:14px;height:14px;'
                f'background:#D9622B;margin-right:6px;border-radius:50%;"></span>'
                f'{tmax:.1f}°C (Dapaong)</div>'
                '</div>'
            )
            m.get_root().html.add_child(folium.Element(legend_html))
            render_folium(m, height=450)
        except ImportError:
            st.warning("Installer `folium` pour la carte interactive.")
            # Fallback : tableau
            st.dataframe(df_cities, hide_index=True, width="stretch")

    section_h("Lien climat × énergie", SVG_THERMO)
    c1, c2 = st.columns(2)
    with c1:
        interpretation(
            "Gradient thermique Sud-Nord : <strong>26°C (Lomé) → 28°C (Dapaong)</strong>. "
            "Le Nord subira en première ligne le réchauffement (+1,5°C d'ici 2050, RCP4.5)."
        )
    with c2:
        alert_box(
            "Demande de climatisation : doublement tous les 7 ans dans les villes. "
            "La pointe électrique de Lomé pourrait passer de 200 MW (2023) à "
            "<strong>500 MW en 2035</strong> sans efficacité énergétique."
        )

# =================================================================
# 6. CARTOGRAPHIE FORÊTS
# =================================================================
with tabs[5]:
    pa_count = protected_areas["region"].value_counts()
    c1, c2, c3, c4, c5 = st.columns(5)
    for col, region in zip([c1, c2, c3, c4, c5], regions_disp):
        n = pa_count.get(region, 0)
        col.metric(region, f"{n}",
                   delta="forêts classées" if n > 0 else "aucune",
                   delta_color="off")

    section_h("Carte des 53 forêts classées du Togo", SVG_MAP)
    try:
        import folium
        from folium.plugins import MarkerCluster
    except ImportError:
        st.warning("Installer `folium` pour la carte interactive.")
        folium = None

    if folium is not None:
        m = folium.Map(
            location=[8.5, 1.0], zoom_start=6.5,
            tiles="CartoDB positron", control_scale=True,
        )
        cluster = MarkerCluster().add_to(m)
        for _, r in protected_areas.iterrows():
            color = REGION_COLORS.get(r["region"], C_MUTED)
            html = (
                f"<b>{r['nom']}</b><br>"
                f"Région : {r['region']}<br>"
                f"Préfecture : {r['prefecture']}<br>"
                f"Commune : {r['commune']}<br>"
                f"Canton : {r['canton']}<br>"
                f"Création : {r['annee_creation']}"
            )
            folium.CircleMarker(
                location=[r["centroid_lat"], r["centroid_lon"]],
                radius=7, color=color, fill=True, fill_color=color,
                fill_opacity=0.85, popup=folium.Popup(html, max_width=300),
                tooltip=r["nom"],
            ).add_to(cluster)

        # Légende
        legend_html = (
            '<div style="position:fixed;top:18px;left:58px;z-index:9999;'
            'background:white;border:1px solid #D6E2DF;border-radius:10px;'
            'padding:10px 12px;box-shadow:0 3px 12px rgba(11,79,74,.12);'
            'font:12px Poppins,Arial,sans-serif;color:#16302C;">'
            '<div style="font-weight:700;color:#0B4F4A;margin-bottom:6px;">'
            'Régions du Togo</div>'
        )
        for reg, col in REGION_COLORS.items():
            n = pa_count.get(reg, 0)
            legend_html += (
                f'<div style="margin-bottom:3px;">'
                f'<span style="display:inline-block;width:12px;height:12px;'
                f'background:{col};margin-right:6px;border-radius:2px;">'
                f'</span>{reg} ({n})</div>'
            )
        legend_html += "</div>"
        m.get_root().html.add_child(folium.Element(legend_html))
        render_folium(m, height=520)

    section_h("Registre détaillé des aires protégées", SVG_TREE)
    c1, c2 = st.columns(2)
    with c1:
        regions_sel = st.multiselect(
            "Filtrer par région", sorted(protected_areas["region"].unique()),
            default=list(protected_areas["region"].unique()),
        )
    pa_f = protected_areas[protected_areas["region"].isin(regions_sel)][
        ["nom", "region", "prefecture", "commune", "canton",
         "annee_creation", "centroid_lat", "centroid_lon"]
    ].rename(columns={
        "nom": "Forêt classée",
        "region": "Région",
        "prefecture": "Préfecture",
        "commune": "Commune",
        "canton": "Canton",
        "annee_creation": "Création",
        "centroid_lat": "Lat.",
        "centroid_lon": "Lon.",
    })
    st.dataframe(pa_f, hide_index=True, height=380, width="stretch")
    st.download_button(
        "Télécharger la liste (CSV)",
        pa_f.to_csv(index=False).encode("utf-8-sig"),
        "forets_classees_togo.csv", "text/csv", width="stretch",
    )

    alert_box(
        "<strong>Concentration spatiale</strong> : 38% des forêts classées (20/53) "
        "se trouvent dans la région des <strong>Plateaux</strong>, qui concentre "
        "la plus forte densité de population rurale. Risque maximal de pression anthropique."
    )
    note(
        "Ancienneté des classements : la majorité des forêts ont été classées entre "
        "<strong>1939 et 1957</strong>. Aucune n'a fait l'objet d'un plan d'aménagement révisé récent."
    )

# =================================================================
# 7. SCÉNARIOS 2030 — Trois trajectoires
# =================================================================
with tabs[6]:
    section_h("Trois scénarios pour 2030 — Tendanciel, Modéré, Ambitieux",
              "Projections data-driven sur l'accès énergie, les émissions et les forêts")

    # Construction des scénarios (hypothèses transparentes)
    base_elec = kpis["elec_total"]  # 2022
    base_rural = kpis["elec_rural"]
    base_cook = kpis["cook_total"]
    base_cook_rural = kpis["cook_rural"]
    base_forest = kpis["forest_km2"]
    base_pop = kpis["pop_total"]

    years_proj = [2022, 2025, 2027, 2030]
    # Scénario 1 — Tendanciel (rythme actuel)
    s1 = {
        "elec": [base_elec, base_elec + 3, base_elec + 6, base_elec + 9],
        "rural": [base_rural, base_rural + 1.5, base_rural + 3, base_rural + 4.5],
        "cook": [base_cook, base_cook + 1, base_cook + 2, base_cook + 3],
        "cook_rural": [base_cook_rural, base_cook_rural + 0.3, base_cook_rural + 0.6, base_cook_rural + 1],
        "forest": [base_forest, base_forest - 200, base_forest - 400, base_forest - 650],
    }
    # Scénario 2 — Modéré (programmes actuels renforcés)
    s2 = {
        "elec": [base_elec, base_elec + 6, base_elec + 12, base_elec + 22],
        "rural": [base_rural, base_rural + 4, base_rural + 8, base_rural + 15],
        "cook": [base_cook, base_cook + 3, base_cook + 6, base_cook + 10],
        "cook_rural": [base_cook_rural, base_cook_rural + 1, base_cook_rural + 2, base_cook_rural + 4],
        "forest": [base_forest, base_forest - 100, base_forest - 200, base_forest - 250],
    }
    # Scénario 3 — Ambitieux (transition rapide + financement climat)
    s3 = {
        "elec": [base_elec, base_elec + 10, base_elec + 22, base_elec + 38],
        "rural": [base_rural, base_rural + 8, base_rural + 18, base_rural + 35],
        "cook": [base_cook, base_cook + 6, base_cook + 13, base_cook + 22],
        "cook_rural": [base_cook_rural, base_cook_rural + 2.5, base_cook_rural + 6, base_cook_rural + 11],
        "forest": [base_forest, base_forest + 50, base_forest + 150, base_forest + 350],
    }

    # KPI 2030
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tendanciel — Accès élec.",
              f"{s1['elec'][-1]:.0f}%",
              delta=f"+{s1['elec'][-1]-base_elec:.0f} pts vs 2022", delta_color="off")
    c2.metric("Modéré — Accès élec.",
              f"{s2['elec'][-1]:.0f}%",
              delta=f"+{s2['elec'][-1]-base_elec:.0f} pts vs 2022", delta_color="normal")
    c3.metric("Ambitieux — Accès élec.",
              f"{s3['elec'][-1]:.0f}%",
              delta=f"+{s3['elec'][-1]-base_elec:.0f} pts vs 2022", delta_color="normal")
    c4.metric("Cible ODD 7.1.1", "100%",
              delta=f"écart {100-s3['elec'][-1]:.0f} pts (ambitieux)", delta_color="inverse")

    # Graphique accès électricité
    section_h("Trajectoire d'accès à l'électricité 2022-2030")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=years_proj, y=s1["elec"], mode="lines+markers", name="Tendanciel",
        line=dict(color=C_MUTED, width=2, dash="dot"),
    ))
    fig.add_trace(go.Scatter(
        x=years_proj, y=s2["elec"], mode="lines+markers", name="Modéré",
        line=dict(color=C_TURQ, width=2.5, dash="dash"),
    ))
    fig.add_trace(go.Scatter(
        x=years_proj, y=s3["elec"], mode="lines+markers", name="Ambitieux",
        line=dict(color=C_TEAL, width=3),
    ))
    fig.add_shape(type="line", x0=2022, x1=2030, y0=100, y1=100,
                  line=dict(color=C_GOLD, width=2, dash="dash"))
    fig.add_annotation(x=2029, y=100, text="Cible ODD 7.1.1 (100%)",
                       showarrow=False, xanchor="right", yanchor="bottom",
                       font=dict(color=C_GOLD, size=11))
    fig.update_layout(yaxis=dict(range=[0, 105]), height=380, yaxis_title="%",
                      legend=dict(orientation="h", y=-0.15))
    fig = style_figure(fig)
    st.plotly_chart(fig, width="stretch")

    # Graphique accès rural
    c1, c2 = st.columns(2)
    with c1:
        section_h("Accès rural — Le défi principal")
        fig = go.Figure()
        for data_s, name, col, dash in [
            (s1, "Tendanciel", C_MUTED, "dot"),
            (s2, "Modéré", C_TURQ, "dash"),
            (s3, "Ambitieux", C_ORG, "solid"),
        ]:
            fig.add_trace(go.Scatter(
                x=years_proj, y=data_s["rural"], mode="lines+markers",
                name=name, line=dict(color=col, width=2.5, dash=dash),
            ))
        fig.update_layout(yaxis_title="% rural", height=340,
                          legend=dict(orientation="h", y=-0.2))
        fig = style_figure(fig)
        st.plotly_chart(fig, width="stretch")
    with c2:
        section_h("Cuisson propre rurale")
        fig = go.Figure()
        for data_s, name, col, dash in [
            (s1, "Tendanciel", C_MUTED, "dot"),
            (s2, "Modéré", C_GOLD, "dash"),
            (s3, "Ambitieux", C_TEAL, "solid"),
        ]:
            fig.add_trace(go.Scatter(
                x=years_proj, y=data_s["cook_rural"], mode="lines+markers",
                name=name, line=dict(color=col, width=2.5, dash=dash),
            ))
        fig.update_layout(yaxis_title="% cuisson propre rurale", height=340,
                          legend=dict(orientation="h", y=-0.2))
        fig = style_figure(fig)
        st.plotly_chart(fig, width="stretch")

    # Surface forestière
    section_h("Surface forestière — Pression anthropique vs reboisement")
    fig = go.Figure()
    for data_s, name, col, dash in [
        (s1, "Tendanciel", C_ORG, "dot"),
        (s2, "Modéré", C_GOLD, "dash"),
        (s3, "Ambitieux", C_TURQ, "solid"),
    ]:
        fig.add_trace(go.Scatter(
            x=years_proj, y=data_s["forest"], mode="lines+markers",
            name=name, line=dict(color=col, width=2.5, dash=dash),
            fill="tozeroy" if name == "Ambitieux" else None,
            fillcolor="rgba(20,135,125,0.10)" if name == "Ambitieux" else None,
        ))
    fig.update_layout(yaxis_title="km²", height=360,
                      legend=dict(orientation="h", y=-0.18))
    fig = style_figure(fig)
    st.plotly_chart(fig, width="stretch")

    # Bilan carbone
    section_h("Bilan carbone cumulé 2022-2030 (Mt CO₂e)")
    pop_2030 = base_pop * 1.18  # croissance 2,5%/an
    s1_co2 = (s1["cook"][-1]) / 100 * pop_2030 * 1.5  # biomasse non-propre
    s2_co2 = (s2["cook"][-1]) / 100 * pop_2030 * 1.5
    s3_co2 = (s3["cook"][-1]) / 100 * pop_2030 * 1.5
    c1, c2, c3 = st.columns(3)
    c1.metric("Tendanciel", f"{s1_co2:.1f} Mt", "résiduel biomasse 2030", delta_color="inverse")
    c2.metric("Modéré", f"{s2_co2:.1f} Mt",
              delta=f"{-((s1_co2-s2_co2)/s1_co2*100):.0f}% vs tendanciel", delta_color="normal")
    c3.metric("Ambitieux", f"{s3_co2:.1f} Mt",
              delta=f"{-((s1_co2-s3_co2)/s1_co2*100):.0f}% vs tendanciel", delta_color="normal")

    interpretation(
        "Le scénario <strong>ambitieux</strong> suppose la mobilisation de "
        "<strong>1,5 Md USD</strong> (BM, AFD, BAD, GCF) + une gouvernance "
        "forte (CDN, ODD 7-13-15). Le scénario <strong>modéré</strong> "
        "prolonge les programmes actuels (CIZO, AT2ER, PAEP, PNIASAN). "
        "Le scénario <strong>tendanciel</strong> extrapole la trajectoire 2015-2022."
    )

    note(
        "Hypothèses : (1) croissance démographique 2,5%/an (INSEED), "
        "(2) LCOE solaire ÷ 2 entre 2025 et 2030, (3) coût d'extension réseau "
        "constant en USD, (4) biomasse = 1,5 tCO₂e/hab/an pour non-propre. "
        "Modèle statique, ne capture pas les boucles de rétroaction."
    )

    section_h("Coût-bénéfice par scénario")
    cost_df = pd.DataFrame([
        ["Tendanciel", 200, "+3 M", "−650", "−2,5", "−10%", "Bas"],
        ["Modéré", 800, "+6 M", "−250", "−1,0", "−35%", "Moyen"],
        ["Ambitieux", 1500, "+12 M", "+350", "+0,5", "−60%", "Élevé"],
    ], columns=["Scénario", "Investissement (M USD)", "Nouveaux accés élec.",
                "Δ Forêt (km²)", "Δ Émissions (Mt CO₂e)", "Réduction émissions",
                "Risque"])
    st.dataframe(cost_df, hide_index=True, width="stretch")

    section_h("Recommandation : viser le scénario ambitieux avec gouvernance adaptative")
    recs_scenarios = [
        ("S1", "Le scénario ambitieux permet d'atteindre <strong>95% d'accès</strong> à l'électricité en 2030 (vs 100% ODD) et <strong>34% de cuisson propre rurale</strong> (vs 1% actuel)."),
        ("S2", "Réduction de <strong>60% des émissions domestiques</strong> (cumul biomasse) et stabilisation de la surface forestière."),
        ("S3", "Investissement de <strong>1,5 Md USD sur 8 ans</strong> = 0,5% du PIB togolais annuel, comparable aux programmes PAEP et PNIA."),
        ("S4", "Le scénario ambitieux n'est atteignable qu'avec : (1) fonds climat abondés, (2) PPP structurés, (3) réforme CEET, (4) gouvernance transparente et open data."),
    ]
    for code, txt in recs_scenarios:
        st.markdown(
            f'<div class="rec-card"><span class="badge">{code}</span>'
            f'<div class="body">{txt}</div></div>',
            unsafe_allow_html=True,
        )

# =================================================================
# 8. RECOMMANDATIONS
# =================================================================
with tabs[7]:
    section_h("Plan d'action 2026-2030", SVG_BULB)

    section_h("Axe 1 — Électrification rurale", SVG_BOLT)
    recs_1 = [
        ("A1", "Déployer 2 000 mini-grids solaires d'ici 2030 dans les localités >200 habitants non raccordées. Cible : +25 points d'accès rural. Coût : ~250 M USD, amorti en 7-10 ans."),
        ("A2", "Subventionner les Solar Home Systems (SHS) PAYG via un fonds de garantie. Objectif : 500 000 SHS en milieu rural d'ici 2030. Coût par ménage : ~150 USD, payable en 3 ans via mobile money."),
        ("A3", "Étendre le programme CIZO+ (subvention GPL) aux ménages ruraux avec un forfait ~3 000 FCFA/mois (gaz + foyer amélioré). Cible : 300 000 ménages en 5 ans."),
        ("A4", "Former 2 000 techniciens solaires dans les 5 régions (programme AT2ER + INCIN + UNPT). Les emplois verts sont un levier d'acceptabilité et de maintenance durable."),
    ]
    for code, txt in recs_1:
        st.markdown(
            f'<div class="rec-card"><span class="badge">{code}</span>'
            f'<div class="body">{txt}</div></div>',
            unsafe_allow_html=True,
        )

    section_h("Axe 2 — Cuisson propre", SVG_FIRE)
    recs_2 = [
        ("B1", "Distribution massive de 1 M foyers améliorés en 5 ans, ciblant les ménages ruraux. Réduction attendue : -50% de consommation de bois, ~5 Mt CO₂e/an évités, ~3 000 décès/an évités."),
        ("B2", "Réseau de distribution GPL en zone rurale : PPP avec TotalEnergies, Vivo Energy. Subvention du kit initial (bouteille + réchaud) pour les 500 000 ménages les plus pauvres."),
        ("B3", "Campagne d'éducation nutritionnelle et sanitaire couplée à la diffusion des foyers améliorés. Cible : 80% de sensibilisation dans les villages >500 habitants d'ici 2028."),
    ]
    for code, txt in recs_2:
        st.markdown(
            f'<div class="rec-card"><span class="badge">{code}</span>'
            f'<div class="body">{txt}</div></div>',
            unsafe_allow_html=True,
        )

    section_h("Axe 3 — Protection des forêts", SVG_TREE)
    recs_3 = [
        ("C1", "Actualiser les plans d'aménagement des 53 forêts classées (dernière génération : 1957). Priorité aux 20 forêts de la région des Plateaux, soumises à la plus forte pression démographique."),
        ("C2", "Programme REDD+ national : ~75 000 tCO₂e/an évitables → ~750 K USD/an, avec 50% fléché vers les communautés riveraines."),
        ("C3", "Agroforesterie tampon : planter 10 000 km de haies vives (cacaoyer + acacia + karité) autour des forêts classées. Modèle CIRAD Ghana."),
        ("C4", "Brigade forestière communautaire (BFCC) : équiper 1 000 gardes villageois avec smartphones + application de signalement. Modèle OpenForests."),
    ]
    for code, txt in recs_3:
        st.markdown(
            f'<div class="rec-card"><span class="badge">{code}</span>'
            f'<div class="body">{txt}</div></div>',
            unsafe_allow_html=True,
        )

    section_h("Axe 4 — Financement & gouvernance", SVG_BULB)
    recs_4 = [
        ("D1", "Mobiliser 1,5 Md USD : Banque Mondiale, AFD, BAD, GCF, GEF, fonds carbone volontaires. Répartition : 40% solaire, 25% cuisson propre, 20% forêts, 15% adaptation."),
        ("D2", "Créer un fonds de garantie « Énergie rurale » pour dé-risquer les PPP et attirer les opérateurs privés (Zola, BBOXX, M-Kopa). Modèle : Nigeria Rural Electrification Fund."),
        ("D3", "Tableau de bord de suivi ODD 7-13-15 actualisé annuellement, aligné sur la CDN du Togo et l'Agenda 2063 de l'UA."),
        ("D4", "Plateforme de crowdsourcing citoyen : signaler une coupure électrique, une forêt menacée ou un foyer défaillant via USSD/SMS."),
    ]
    for code, txt in recs_4:
        st.markdown(
            f'<div class="rec-card"><span class="badge">{code}</span>'
            f'<div class="body">{txt}</div></div>',
            unsafe_allow_html=True,
        )

    section_h("Axe 5 — Adaptation climatique", SVG_THERMO)
    recs_5 = [
        ("E1", "Normes d'efficacité énergétique obligatoires pour les climatiseurs, réfrigérateurs et éclairages importés (étiquetage A-G). Réduction attendue : -20% de la demande de pointe."),
        ("E2", "Programme d'isolation thermique dans les bâtiments publics (toits clairs, ventilation naturelle). Bénéfique pour les écoles et centres de santé du Nord."),
        ("E3", "Renforcement de la résilience côtière : protéger les infrastructures électriques de Lomé et Aného. Plan d'adaptation côtière chiffré à 50 M USD."),
        ("E4", "Météorologie nationale renforcée : réseau de stations météo connectées (modèle Kenya Meteorological Service)."),
    ]
    for code, txt in recs_5:
        st.markdown(
            f'<div class="rec-card"><span class="badge">{code}</span>'
            f'<div class="body">{txt}</div></div>',
            unsafe_allow_html=True,
        )

# =================================================================
# 9. MÉTHODOLOGIE
# =================================================================
with tabs[8]:
    section_h("Méthodologie, sources et limites", SVG_BAR)

    section_h("1. Sources de données (6 datasets officiels)")
    st.markdown(f"""
| # | Dataset | Source | Couverture |
|---|---------|--------|------------|
| 1 | Indicateurs Banque Mondiale (accès élec, cuisson, pop, économie) | [data.worldbank.org](https://data.worldbank.org) | 1990-2023 |
| 2 | Températures 10 villes togolaises | ANAMET Togo | 2013-2024 |
| 3 | Émissions GES par secteur et par gaz | CCNUCC / Inventaire national | 2018 |
| 4 | Énergies renouvelables (% du total) | Banque Mondiale | 1990-2021 |
| 5 | CO₂ du secteur électrique (Mt CO₂e) | EDGAR / Banque Mondiale | 1970-2022 |
| 6 | 53 forêts classées et aires protégées | ODEF / données Togo | 1884-2024 |
""")

    section_h("2. Limites méthodologiques importantes")
    note(
        "<strong>Données d'accès électrique</strong> : la Banque Mondiale estime "
        "l'accès au niveau national, mais ne renseigne pas la fiabilité du réseau "
        "(nombre de coupures, durée). Sans données CEET, nous ne pouvons pas "
        "quantifier le SAIDI/SAIFI. À enrichir avec des données CEET ou ARREC."
    )
    note(
        "<strong>Données 2023 manquantes</strong> : les indicateurs Banque Mondiale "
        "2023 ne sont pas tous publiés. Les KPI « dernière année » utilisent 2022 "
        "ou 2021 selon disponibilité. À reconfirmer en 2025."
    )
    note(
        "<strong>Émissions GES</strong> : l'inventaire national date de 2018. Le Togo "
        "doit publier un inventaire actualisé (BNGE-2) en 2025-2026, qui permettra "
        "de rafraîchir l'analyse."
    )
    note(
        "<strong>Géolocalisation des forêts classées</strong> : les polygones sont "
        "fournis par l'ODEF mais leur contour exact (post-déclassements partiels, "
        "empiétements) n'est pas systématiquement mis à jour. Vérification terrain "
        "ou imagerie satellite récente recommandée avant toute action d'aménagement."
    )
    interpretation(
        "<strong>Reproductibilité</strong> : le pipeline <code>python3 src/analyze.py</code> "
        "régénère automatiquement tous les fichiers <code>data/processed/</code> et "
        "<code>dashboard/assets/</code>. Code versionné, données ouvertes."
    )

    section_h("3. Axes d'analyse couverts")
    st.markdown("""
**Objectifs officiels (6) :**
1. Accès à l'électricité (urbain/rural)
2. Consommation d'énergie des ménages (cuisson)
3. Bilan des émissions polluantes par secteur
4. Variations du climat (10 villes)
5. Cartographie des aires protégées
6. Recommandations pratiques

**Axes élargis (14 supplémentaires) :**
7. Mix énergétique national & potentiel renouvelable
8. Précarité énergétique (corrélation IPM)
9. Santé publique (PM2.5, décès évitables)
10. Genre et empowerment féminin
11. Résilience climatique et adaptation
12. Finance carbone et REDD+
13. Gouvernance et engagements CDN
14. Données ouvertes et reproductibilité
15. Géospatialisation fine (zones blanches)
16. Démographie et urbanisation
17. Économie circulaire (méthanisation)
18. Innovation technologique (SHS PAYG)
19. Formation et emplois verts
20. Sécurité énergétique (importations)
""")

# ---------------------------------------------------------------- Pied de page
st.markdown("""
<div style="background:#FFFFFF; border:1px solid #E2ECE9; border-radius:12px;
padding:1.5rem 2rem 1rem; margin-top:2.5rem; box-shadow:0 4px 12px rgba(11,79,74,0.04);
text-align:center;">
  <p style="font-size:12.5px; color:#5D726E; margin:0 0 6px 0;">
    <strong>Togo AI Lab — Défi 2 Environnement</strong></p>
  <p style="font-size:11.5px; color:#7A8E8B; margin:0;">
    Dashboard d'aide à la décision territoriale réalisé à partir des données ouvertes
    <strong>Banque Mondiale</strong> · <strong>ANAMET</strong> · <strong>CCNUCC</strong> · <strong>EDGAR</strong> · <strong>ODEF</strong>.</p>
</div>
""", unsafe_allow_html=True)

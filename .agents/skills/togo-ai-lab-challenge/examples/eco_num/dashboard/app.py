"""Dashboard Streamlit — Défi 1 : Économie numérique au Togo.

Togo AI Lab · Data Challenge Économie numérique · Défi 1 (2026).

Charte graphique officielle : Teal #0B4F4A · Gold #F4B400 · Turquoise #14877D
· Orange #D9622B · Violet #7A4FA0. Interface française, anglaise et eʋegbe.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

import folium
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from folium.plugins import FastMarkerCluster, HeatMap

BASE = Path(__file__).resolve().parent
AST = BASE / "assets"
DATA = BASE.parent / "data" / "processed" / "indicators.json"
FAVICON = AST / "opendata-favicon.png"
LOGO_PNG = AST / "logo-datalab.png"

st.set_page_config(
    page_title="Économie numérique au Togo — Togo AI Lab",
    page_icon=str(FAVICON) if FAVICON.exists() else None,
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items=None,
)

LOGO_B64 = ""
if LOGO_PNG.exists():
    LOGO_B64 = base64.b64encode(LOGO_PNG.read_bytes()).decode("utf-8")

# ---------------------------------------------------------------- Écran de chargement
# Affiché uniquement au premier chargement, pas à chaque interaction.
_first_load = not st.session_state.get("_app_booted", False)
_loading = st.empty() if _first_load else None
if _first_load:
    _loading.markdown(
    f"""
    <style>
    .loading-overlay{{position:fixed;inset:0;z-index:999999;display:flex;align-items:center;
      justify-content:center;background:linear-gradient(160deg,#073834 0%,#0B4F4A 55%,#14877D 100%);}}
    .loading-card{{text-align:center;color:#fff;font-family:'Poppins',sans-serif;}}
    .loading-logo{{height:74px;margin:0 auto 16px;display:block;
      background:#fff;border-radius:14px;padding:8px 14px;box-shadow:0 6px 24px rgba(0,0,0,.25);}}
    .loading-spinner{{width:58px;height:58px;margin:0 auto 18px;border-radius:50%;
      border:5px solid rgba(255,255,255,.18);border-top-color:#F4B400;
      animation:spin 1s linear infinite;}}
    @keyframes spin{{to{{transform:rotate(360deg);}}}}
    .loading-title{{font-size:1.25rem;font-weight:700;letter-spacing:.4px;}}
    .loading-sub{{margin-top:8px;font-size:.85rem;color:#E0EFEA;opacity:.85;}}
    .loading-bar{{width:240px;height:4px;margin:20px auto 0;border-radius:99px;
      background:rgba(255,255,255,.15);overflow:hidden;}}
    .loading-bar span{{display:block;height:100%;width:40%;border-radius:99px;
      background:#F4B400;animation:slide 1.3s ease-in-out infinite;}}
    @keyframes slide{{0%{{transform:translateX(-110%);}}100%{{transform:translateX(310%);}}}}
    </style>
    <div class="loading-overlay">
      <div class="loading-card">
        {f'<img class="loading-logo" src="data:image/png;base64,{LOGO_B64}" alt="Togo AI Lab" />' if LOGO_B64 else ''}
        <div class="loading-spinner"></div>
        <div class="loading-title">Chargement du dashboard…</div>
        <div class="loading-sub">Togo AI Lab · Économie numérique · 396 cantons, 19 788 points mobile money</div>
        <div class="loading-bar"><span></span></div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- Palette officielle
C_TEAL = "#0B4F4A"
C_GOLD = "#F4B400"
C_LIME = "#84CC16"
C_TURQ = "#14877D"
C_ORG = "#D9622B"
C_PURP = "#7A4FA0"
C_INK = "#16302C"
C_MUTED = "#5D726E"
C_BG = "#F3F6F5"

# ---------------------------------------------------------------- Multilingue
LANG = "fr"
LANGUAGE_OPTIONS = {"Français": "fr", "English": "en", "Eʋegbe": "ee"}

TRANSLATIONS = {
    "hero_eyebrow": {
        "fr": "TOGO AI LAB · DÉFI 1 · ÉCONOMIE NUMÉRIQUE",
        "en": "TOGO AI LAB · CHALLENGE 1 · DIGITAL ECONOMY",
        "ee": "TOGO AI LAB · ƉEKƆ̃ 1 · DIGITAL ƑE DƆWƆWƆ",
    },
    "hero_title": {
        "fr": "Économie numérique au Togo",
        "en": "Digital Economy in Togo",
        "ee": "Digital ƒe Dɔwɔwɔ le Togo",
    },
    "hero_desc": {
        "fr": "Diagnostic territorial de l'accès aux télécommunications et aux services numériques : "
              "90 agences, 19 788 points mobile money, 396 cantons et la population WorldPop 2020. "
              "<strong>Objectifs officiels et analyses élargies.</strong>",
        "en": "Territorial diagnosis of access to telecommunications and digital services: "
              "90 offices, 19,788 mobile-money points, 396 cantons and WorldPop 2020 population. "
              "<strong>Official objectives and extended analyses.</strong>",
        "ee": "Anyigba ƒe dzro le telefon kple digital dɔwɔwɔ ŋu: agence 90, mobile money 19 788, "
              "kanton 396 kple ame WorldPop 2020. <strong>Dɔwɔwɔ siwo dukɔ bu kple dzro bubuwo.</strong>",
    },
    "sidebar_title": {
        "fr": "Connectivité &<br>Inclusion numérique",
        "en": "Connectivity &<br>Digital inclusion",
        "ee": "Kadodo kple<br>Digital kpekpeɖeŋu",
    },
    "sidebar_desc": {
        "fr": "Plateforme d'aide à la décision pour prioriser l'extension de la connectivité.",
        "en": "Decision-support platform to prioritise connectivity extension.",
        "ee": "Kpekpeɖeŋu ƒe mɔ be woade kadodo ɖe ŋgɔ.",
    },
    "filters": {"fr": "Filtres interactifs", "en": "Interactive filters", "ee": "Tiaɖuɖuwo"},
    "language": {"fr": "Langue", "en": "Language", "ee": "Gbegbɔgblɔ"},
    "regions": {"fr": "Régions", "en": "Regions", "ee": "Nutomewo"},
    "regions_help": {
        "fr": "Filtrer les cartes, les tableaux et les graphiques par région.",
        "en": "Filter maps, tables and charts by region.",
        "ee": "Tia anyigba ƒe akpa le kpeɖeŋutɔwo, fliwo kple grafikwo ŋu.",
    },
    "prefectures": {"fr": "Préfectures", "en": "Prefectures", "ee": "Préfecturewo"},
    "prefectures_help": {
        "fr": "Affiner la sélection à certaines préfectures.",
        "en": "Refine the selection to specific prefectures.",
        "ee": "Tia préfecture siwo ŋu nàwɔ dɔ.",
    },
    "threshold": {"fr": "Seuil de couverture des zones blanches (%)", "en": "White-zone coverage threshold (%)", "ee": "Kɔsɔ̃ ƒe akpa (%)"},
    "threshold_help": {
        "fr": "Cantons sous ce seuil de couverture mobile, pondérés par la population.",
        "en": "Cantons below this mobile coverage threshold, weighted by population.",
        "ee": "Kanton siwo le kɔsɔ̃ sia te, kple ame ƒe xexlẽme.",
    },
    "min_pop": {"fr": "Population minimale du canton", "en": "Minimum canton population", "ee": "Ame xexlẽme le kanton me"},
    "mm_operators": {"fr": "Opérateurs mobile money", "en": "Mobile-money operators", "ee": "Mobile money ƒe opérateurwo"},
    "services_types": {"fr": "Types de services d'appui", "en": "Support service types", "ee": "Dɔwɔna ƒe akpawo"},
    "agence_years": {"fr": "Années de création des agences", "en": "Office creation years", "ee": "Agence ƒe wɔwɔ ƒeƒewo"},
    "route_max": {"fr": "Distance maximale au réseau routier (km)", "en": "Maximum distance to the road network (km)", "ee": "Kilomètre siwo le mɔ gã la ŋu"},
    "only_white": {"fr": "Uniquement les cantons en zone blanche", "en": "Only white-zone cantons", "ee": "Kanton siwo mele kadodo me o ko"},
    "reset": {"fr": "Réinitialiser les filtres", "en": "Reset filters", "ee": "Trɔ tiaɖuɖuwo gbɔ"},
    "tabs": {
        "fr": ["Vue d'ensemble", "Agences & opérateurs", "Mobile money & inclusion",
               "Démographie & densité", "Couverture & zones blanches", "Services & inclusion",
               "Benchmark régional", "Optimisation & priorisation", "Scénarios 2030",
               "Recommandations", "Méthodologie"],
        "en": ["Overview", "Offices & operators", "Mobile money & inclusion",
               "Demography & density", "Coverage & white zones", "Services & inclusion",
               "Regional benchmark", "Optimisation & prioritisation", "2030 scenarios",
               "Recommendations", "Methodology"],
        "ee": ["Nusiwo katã", "Agencewo & opérateurwo", "Mobile money & kpekpeɖeŋu",
               "Ame & densité", "Kadodo & kɔsɔ̃", "Dɔwɔnawo & kpekpeɖeŋu",
               "Nutome ƒe kpɔɖeŋu", "Ɖoɖoɖo nyuie", "Nɔnɔme 2030",
               "Ɖoɖoɖo", "Nunya ƒe mɔ"],
    },
    "cantons_caption": {"fr": "cantons analysés", "en": "cantons analysed", "ee": "kanton siwo wodo dzro"},
    "datasets_caption": {"fr": "jeux de données consolidés", "en": "datasets consolidated", "ee": "nyatakaka ƒe nuɖoɖo"},
    "export_cantons": {"fr": "Exporter les cantons filtrés (CSV)", "en": "Export filtered cantons (CSV)", "ee": "Ɖe kanton siwo wotia (CSV)"},
    "export_zones": {"fr": "Exporter les zones blanches (CSV)", "en": "Export white zones (CSV)", "ee": "Ɖe kɔsɔ̃ teƒewo (CSV)"},
    "export_sites": {"fr": "Exporter les sites recommandés (CSV)", "en": "Export recommended sites (CSV)", "ee": "Ɖe teƒe siwo woɖo (CSV)"},
}


def tx(key: str, **kwargs):
    """Retourne le texte de l'interface dans la langue choisie."""
    value = TRANSLATIONS.get(key, {}).get(LANG, TRANSLATIONS.get(key, {}).get("fr", key))
    return value.format(**kwargs) if kwargs else value


# Libellés et titres traduits (fr -> en / ee)
PHRASES = {
    "en": {
        "Région": "Region", "Préfecture": "Prefecture", "Canton": "Canton",
        "Population": "Population", "Densité (hab/km²)": "Density (pop/km²)",
        "Agences": "Offices", "Agences télécom": "Telecom offices",
        "Points mobile money": "Mobile-money points", "Banques": "Banks",
        "Micro-finance": "Microfinance", "Poste": "Post office", "Marché": "Market",
        "Couverture mobile (%)": "Mobile coverage (%)",
        "Population couverte": "Covered population",
        "Zones blanches": "White zones", "Indice d'accès numérique": "Digital access index",
        "Habitants par point": "Inhabitants per point",
        "Habitants par agence": "Inhabitants per office",
        "Part de la population": "Share of population",
        "Opérateur": "Operator", "Tous": "All", "Année": "Year",
        "Cumulé": "Cumulative", "Source": "Source", "Total": "Total",
        "Analyse data": "Data analysis", "Constat analytique": "Analytical finding",
        "Précision méthodologique": "Methodological note",
        "Alerte de vigilance": "Watch point",
        "Vue d'ensemble du territoire numérique togolais": "Overview of Togo's digital territory",
        "Population et couverture par région": "Population and coverage by region",
        "Densité de population par canton (WorldPop 2020)": "Population density by canton (WorldPop 2020)",
        "Indice composite d'accès numérique par canton": "Composite digital access index by canton",
        "Répartition des agences télécom par région": "Telecom offices by region",
        "Agences Togocom et Moov": "Togocom and Moov offices",
        "Années de création des agences": "Office creation years",
        "Jours d'ouverture par semaine": "Opening days per week",
        "Centres de données (datacenters)": "Data centres",
        "Points mobile money par région": "Mobile-money points by region",
        "Part des opérateurs mobile money": "Mobile-money operator shares",
        "Densité de points mobile money (pour 10 000 habitants)": "Mobile-money density (per 10,000 inhabitants)",
        "Cantons sans point mobile money": "Cantons without a mobile-money point",
        "Part de la population à moins d'1 km d'un point mobile money": "Share of population within 1 km of a mobile-money point",
        "Part de la population à moins de 5 km d'une agence télécom": "Share of population within 5 km of a telecom office",
        "Population par région": "Population by region",
        "Préfectures les plus peuplées": "Most populated prefectures",
        "Couverture mobile cantonale": "Canton-level mobile coverage",
        "Cantons en zone blanche": "Cantons in white zones",
        "Population en zone blanche": "Population in white zones",
        "Cantons sans agence télécom": "Cantons without a telecom office",
        "Services financiers et postaux": "Financial and postal services",
        "Mobile money face aux services financiers classiques": "Mobile money versus traditional financial services",
        "Comparaison régionale des indicateurs numériques": "Regional comparison of digital indicators",
        "Utilisateurs d'Internet (% de la population)": "Internet users (% of population)",
        "Abonnements mobiles pour 100 habitants": "Mobile subscriptions per 100 inhabitants",
        "Haut débit fixe pour 100 habitants": "Fixed broadband per 100 inhabitants",
        "Trajectoire numérique du Togo (2000-2024)": "Togo's digital trajectory (2000-2024)",
        "Trois scénarios de résorption des zones blanches": "Three scenarios to close white zones",
        "Plan d'action stratégique — 5 piliers": "Strategic action plan — 5 pillars",
        "Méthodologie, sources et reproductibilité": "Methodology, sources and reproducibility",
        "Zones blanches sous le seuil": "White zones below threshold",
        "Territoire": "Territory", "Réseau": "Network", "Services": "Services",
        "Diagnostic": "Diagnosis", "Priorités": "Priorities",
        "Région": "Region", "Opérateurs": "Operators", "Territoires": "Territories",
        "Inclusion": "Inclusion", "Prospective": "Forward-looking",
        "Pilier 1": "Pillar 1", "Pilier 2": "Pillar 2", "Pilier 3": "Pillar 3",
        "Pilier 4": "Pillar 4", "Pilier 5": "Pillar 5",
        "Télécommunications & infrastructures": "Telecommunications & infrastructure",
        "Inclusion financière mobile": "Mobile financial inclusion",
        "Couverture mobile & zones blanches": "Mobile coverage & white zones",
        "Démographie & densité": "Demography & density",
        "Recommandations ciblées": "Targeted recommendations",
        "Année de création": "Creation year", "Statut": "Status",
    },
    "ee": {
        "Région": "Nutome ƒe akpa", "Préfecture": "Préfecture", "Canton": "Kanton",
        "Population": "Ame ƒe xexlẽme", "Densité (hab/km²)": "Densité (ame/km²)",
        "Agences": "Agencewo", "Agences télécom": "Telefon agencewo",
        "Points mobile money": "Mobile money ƒe teƒe", "Banques": "Bãnkwo",
        "Micro-finance": "Micro-finance", "Poste": "Poste", "Marché": "Asi",
        "Couverture mobile (%)": "Kadodo ƒe akpa (%)",
        "Population couverte": "Ame siwo le kadodo me",
        "Zones blanches": "Teƒe siwo mele kadodo me o",
        "Indice d'accès numérique": "Digital ƒe kpɔɖeŋu",
        "Habitants par point": "Ame le teƒe ɖeka", "Habitants par agence": "Ame le agence ɖeka",
        "Opérateur": "Opérateur", "Tous": "Katã", "Année": "Ƒe",
        "Source": "Teƒe si tso", "Total": "Katã",
        "Analyse data": "Nyatakaka ƒe dzro", "Constat analytique": "Dzro ƒe nyatakaka",
        "Précision méthodologique": "Mɔ ƒe nya", "Alerte de vigilance": "Ɖo ŋku edzi",
        "Répartition des agences télécom par région": "Telefon agencewo le nutome me",
        "Population par région": "Ame ƒe xexlẽme le nutome me",
        "Centres de données (datacenters)": "Data centrewo",
        "Points mobile money par région": "Mobile money ƒe teƒe le nutome me",
        "Méthodologie, sources et reproductibilité": "Mɔ, tsoƒewo kple reproductibilité",
        "Plan d'action stratégique — 5 piliers": "Dɔwɔwɔ ƒe ɖoɖo — ɖoɖo 5",
    },
}


def localize(value: str) -> str:
    """Traduit les libellés connus, y compris dans les textes HTML."""
    if LANG == "fr" or not isinstance(value, str):
        return value
    translations = PHRASES.get(LANG, {})
    translated = translations.get(value, value)
    if translated == value:
        for source, target in sorted(translations.items(), key=lambda kv: len(kv[0]), reverse=True):
            if source in translated:
                translated = translated.replace(source, target)
    return translated


RECOMMENDATIONS_I18N = {
    "en": {
        "A1": "Deploy community connectivity hubs in the 50 densest white-zone cantons, combining 4G small cells and solar power.",
        "A2": "Accelerate the CIZO/tower programme in the Centrale region, where four Tchamba cantons still show 0% coverage.",
        "A3": "Condition telecom licences on coverage obligations per prefecture, with annual publication of canton-level results.",
        "B1": "Turn mobile-money agents into multi-service digital counters (money, e-government, digital ID, e-commerce).",
        "B2": "Support the 23 cantons with no mobile-money point through agent subsidies and rural interoperability standards.",
        "B3": "Strengthen competition and tariff transparency between Togocom and Moov to raise mobile subscriptions (80.8 per 100 vs 184 in Côte d'Ivoire).",
        "C1": "Cut the share of population beyond 5 km from a telecom office (49.9%) by opening 40 cantonal offices by 2030.",
        "C2": "Equip 100% of health centres and colleges located in white zones with satellite or 4G backhaul.",
        "C3": "Publish a quarterly canton coverage map using WorldPop and tower data to track white zones.",
        "D1": "Launch blended financing (World Bank, AfDB, GCF, private) for last-mile infrastructure.",
        "D2": "Create a data-centre redundancy plan with a secondary site outside Greater Lomé (all 3 are currently in Golfe).",
        "D3": "Align the digital strategy with SDG 9.c, 5.b, 10 and 17 and report progress annually.",
        "E1": "Prioritise cantons with both low access index and road isolation for infrastructure sequencing.",
        "E2": "Build a national digital-inclusion observatory using this dashboard and open data.",
    },
    "ee": {
        "A1": "Wɔ kadodo ƒe aƒewo le kanton 50 siwo hiã wu le kɔsɔ̃ ƒe akpa me, kple 4G kple solar.",
        "A2": "Ʋu CIZO/ʋeʋẽ ƒe ɖoɖo ɖe ŋgɔ le Centrale, afi si kanton 4 le Tchamba me mele kadodo me o.",
        "A3": "Na telefon ƒe mɔɖeɖe le kadodo ƒe se nu le préfecture ɖe sia ɖe me, eye woaɖe gbeƒã ƒe sia ƒe.",
        "B1": "Trɔ mobile money ƒe dɔwɔlawo wòazu digital ƒe teƒe na ga, dukɔ ƒe dɔwɔwɔ kple e-commerce.",
        "B2": "Kpe ɖe kanton 23 siwo me mobile money mele o ŋu kple ga kple se.",
        "B3": "Wɔ ɖekaɖeka le Togocom kple Moov dome be woatsɔ abonnementwo dzi (80.8 le 100 me vs 184 le Côte d'Ivoire).",
        "C1": "Ɖe agence 40 ɖe anyigba le kantonwo me hafi 2030, be ame siwo le km 5 lɔƒo na agence nadzi.",
        "C2": "Na kadodo 100% na lãme-kpɔlawo kple suku siwo le kɔsɔ̃ me kple satellite alo 4G.",
        "C3": "Ðe kanton ƒe kadodo ƒe mapa ɖe gbeƒã ɣeaɖeɣi, to WorldPop kple tower ƒe nyatakaka dzi.",
        "D1": "Ðo ga ƒe ɖoɖo (World Bank, BAD, GCF kple ame ŋutɔwo tɔ) na mɔ ƒe dɔwɔwɔ.",
        "D2": "Wɔ ɖoɖo na data-centre ƒe teƒe evelia le Lomé godo (etɔ̃ katã le Golfe).",
        "D3": "Wɔ ɖoɖo kple ODD 9.c, 5.b, 10 kple 17, eye na wòadze ƒe sia ƒe.",
        "E1": "Ðo ŋgɔ na kanton siwo me kpɔɖeŋu su eye mɔ gaɖuɖu le.",
        "E2": "Wɔ dukɔ ƒe digital ƒe dzroƒe kple dashboard sia kple nyatakaka ʋeʋẽ.",
    },
}


def recommendation_text(code: str, french_text: str) -> str:
    return RECOMMENDATIONS_I18N.get(LANG, {}).get(code, french_text)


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
SVG_BULB = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F4B400" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8a6 6 0 0 0-12 0c0 1.31.5 2.5 1.5 3.5.76.76 1.23 1.52 1.41 2.5"/></svg>"""
SVG_BAR = """<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:6px;"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>"""
SVG_TARGET = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle></svg>"""
SVG_MAP = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg>"""
SVG_USERS = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#14877D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>"""
SVG_MONEY = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F4B400" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><rect x="2" y="6" width="20" height="12" rx="2"></rect><circle cx="12" cy="12" r="2.5"></circle><path d="M6 12h.01M18 12h.01"></path></svg>"""

# ---------------------------------------------------------------- CSS d'origine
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

header[data-testid="stHeader"] {{
    display: flex !important;
    height: 0 !important;
    min-height: 0 !important;
    background: transparent !important;
    overflow: visible !important;
}}

/* La toolbar reste techniquement montée pour que le bouton d'ouverture de
 * la sidebar fonctionne quand celle-ci est repliée, mais elle est invisible. */
header[data-testid="stHeader"] > div[data-testid="stToolbar"] {{
    display: flex !important;
    height: 0 !important;
    min-height: 0 !important;
    background: transparent !important;
    pointer-events: none !important;
}}

[data-testid="stAppDeployButton"],
[data-testid="stStatusWidget"],
[data-testid="stMainMenuButton"] {{
    display: none !important;
}}

/* Contrôle natif de réouverture quand la sidebar est repliée. */
[data-testid="stExpandSidebarButton"] {{
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    position: fixed !important;
    left: 8px !important;
    top: 8px !important;
    z-index: 100002 !important;
    pointer-events: auto !important;
}}

[data-testid="stExpandSidebarButton"] button {{
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    pointer-events: auto !important;
}}

[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"] {{
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    animation: none !important;
    transition: none !important;
    z-index: 100000 !important;
}}

/*
 * Streamlit affiche normalement le bouton de la sidebar uniquement pendant
 * le survol de son en-tête. Comme l'en-tête global est masqué pour retirer
 * la barre blanche, on garde ici le bouton natif toujours dans la zone de
 * la sidebar et on neutralise le clignotement lié au survol.
 */
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{
    position: relative !important;
    min-height: 48px !important;
    overflow: visible !important;
    z-index: 10 !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {{
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    position: absolute !important;
    top: 8px !important;
    right: 8px !important;
    z-index: 100001 !important;
    pointer-events: auto !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] * {{
    visibility: visible !important;
    opacity: 1 !important;
}}

/* Un seul contrôle est visible selon l'état réel de la sidebar. */
.stApp:has(section[data-testid="stSidebar"][aria-expanded="true"]) [data-testid="stSidebarCollapsedControl"] {{
    display: none !important;
}}

.stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) [data-testid="stSidebarCollapseButton"] {{
    display: none !important;
}}

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button {{
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    animation: none !important;
    transition: none !important;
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

/* Banderole Hero avec Logo DataLab */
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

.hero-content {{
    flex: 1;
    position: relative;
    z-index: 2;
}}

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

/* Cartes Métriques KPI */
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

/* Hauteur uniforme des cartes métriques dans une même rangée
   (qu'elles aient ou non un sous-texte / delta) */
div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"]:has(div[data-testid="stMetric"]) {{
    height: 100% !important;
}}
div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"]:has(div[data-testid="stMetric"]) > div[data-testid="stElementContainer"] {{
    height: 100% !important;
}}
div[data-testid="stMetric"] {{
    height: 100% !important;
    min-height: 116px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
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

/* Onglets de navigation - Navigation Pills */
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
    transition: color 0.2s ease, background-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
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

.stTabs [data-baseweb="tab"]:focus-visible,
.stTabs [data-testid="stTab"]:focus-visible,
section[data-testid="stSidebar"] button:focus-visible {{
    outline: 3px solid {C_GOLD} !important;
    outline-offset: 2px;
}}

/* Barre de navigation (segmented control) — rendu « onglets » identique au style précédent */
div[data-testid="stButtonGroup"] {{
    display: flex !important;
    gap: 6px;
    background: #FFFFFF;
    padding: 6px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(11, 79, 74, 0.05);
    border: 1px solid #E2ECE9;
    width: 100% !important;
    max-width: none !important;
    flex-wrap: nowrap !important;
    overflow-x: auto !important;
    scrollbar-width: thin;
}}

div[data-testid="stButtonGroup"] > div[data-baseweb="button-group"] {{
    display: flex !important;
    flex-wrap: nowrap !important;
    gap: 6px;
    width: 100% !important;
    min-width: max-content !important;
    border: none !important;
}}

div[data-testid="stButtonGroup"] button {{
    flex: 0 0 auto !important;
    min-width: 0 !important;
    max-width: none !important;
    justify-content: center !important;
    text-align: center !important;
    white-space: nowrap !important;
    text-overflow: clip !important;
    overflow: visible !important;
    background: transparent !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 14px !important;
    color: {C_MUTED} !important;
    font-weight: 600 !important;
    font-size: 13.5px !important;
    box-shadow: none !important;
    transition: color 0.2s ease, background-color 0.2s ease, box-shadow 0.2s ease;
}}

div[data-testid="stButtonGroup"] button p {{
    font-size: 13.5px !important;
    font-weight: 600 !important;
    color: inherit !important;
    white-space: nowrap !important;
}}

div[data-testid="stButtonGroup"] button:hover {{
    color: {C_TEAL} !important;
    background: rgba(11, 79, 74, 0.06) !important;
}}

div[data-testid="stButtonGroup"] button:hover p {{
    color: {C_TEAL} !important;
}}

div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] {{
    background: linear-gradient(120deg, #0B4F4A 0%, #106B63 100%) !important;
    color: #FFFFFF !important;
    box-shadow: 0 4px 12px rgba(11, 79, 74, 0.22) !important;
}}

div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] p {{
    color: #FFFFFF !important;
}}

/* Repères de navigation */
.nav-hint {{
    color: {C_MUTED};
    font-size: 12.5px;
    margin: 2px 0 6px;
    display: flex;
    align-items: center;
    gap: 4px;
}}
.nav-hint strong {{ color: {C_TEAL}; }}
.nav-position {{
    color: {C_MUTED};
    font-size: 12px;
    margin: 4px 0 14px;
    font-style: italic;
}}
.nav-position strong {{ color: {C_TEAL}; font-style: normal; }}
.map-legend {{
    margin: -6px 0 14px;
    padding: 8px 12px;
    background: #FFFFFF;
    border: 1px solid #E2ECE9;
    border-radius: 8px;
    color: {C_MUTED};
    font-size: 12.5px;
}}

/* Encadrés et avis */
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
.interpretation strong {{
    color: {C_TEAL} !important;
}}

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
    color: #6B2200 !important;
    background: #FDF1EA;
    border-left: 4px solid {C_ORG};
    padding: 12px 16px;
    border-radius: 8px;
    margin: 12px 0 16px;
    font-size: 13.5px;
    line-height: 1.55;
    box-shadow: 0 1px 4px rgba(0,0,0,0.02);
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
    visibility: visible !important;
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
    font-weight: 600 !important;
}}

.sidebar-brand {{
    padding: 0.5rem 0.25rem 1.25rem;
}}

.sidebar-kicker {{
    display: inline-block;
    color: {C_GOLD} !important;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}}

.sidebar-brand h2 {{
    color: #FFFFFF !important;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.55rem;
    line-height: 1.05;
    margin: 0.65rem 0 0.5rem;
}}

.sidebar-brand p {{
    color: rgba(255, 255, 255, 0.76) !important;
    font-size: 0.82rem;
    margin: 0;
    line-height: 1.45;
}}

.sidebar-label {{
    color: {C_GOLD} !important;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin: 0.4rem 0 0.55rem;
}}

section[data-testid="stSidebar"] div[data-testid="stSlider"] div[role="slider"] {{
    background-color: {C_GOLD} !important;
    border-color: #FFFFFF !important;
    box-shadow: 0 0 8px rgba(244, 180, 0, 0.6) !important;
}}

section[data-testid="stSidebar"] [data-baseweb="tag"] {{
    background-color: #EAF4F2 !important;
    border: 1px solid #B2D8D2 !important;
    border-radius: 6px !important;
}}

section[data-testid="stSidebar"] [data-baseweb="tag"] span,
section[data-testid="stSidebar"] [data-baseweb="tag"] * {{
    color: #0B4F4A !important;
    font-weight: 600 !important;
    font-size: 12.5px !important;
}}

section[data-testid="stSidebar"] button {{
    background: rgba(255, 255, 255, 0.12) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(244, 180, 0, 0.5) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: color 0.2s ease, background-color 0.2s ease, border-color 0.2s ease !important;
}}

section[data-testid="stSidebar"] button:hover {{
    background: rgba(244, 180, 0, 0.22) !important;
    border-color: {C_GOLD} !important;
    color: #FFFFFF !important;
}}

/* Recommandation Cards */
.rec-card {{
    background: #FFFFFF;
    border: 1px solid #E2ECE9;
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 10px;
    box-shadow: 0 2px 8px rgba(11, 79, 74, 0.04);
    display: flex;
    align-items: flex-start;
    gap: 10px;
}}
.rec-card .badge {{
    background: {C_TEAL};
    color: white;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 6px;
    flex-shrink: 0;
}}
.rec-card .body {{
    color: {C_INK};
    font-size: 13.5px;
    line-height: 1.5;
}}
.rec-card .body strong {{
    color: {C_TEAL};
}}

/* Footer */
.app-footer {{
    background: #FFFFFF;
    border: 1px solid #E2ECE9;
    border-radius: 14px;
    padding: 1.6rem 2rem 1.2rem;
    margin-top: 2.5rem;
    box-shadow: 0 4px 16px rgba(11, 79, 74, 0.06);
    text-align: center;
}}
.app-footer .footer-title {{
    font-size: 13px !important;
    font-weight: 700;
    color: {C_TEAL} !important;
    letter-spacing: 0.4px;
    margin-bottom: 4px !important;
}}
.app-footer .footer-sub {{
    font-size: 12px !important;
    color: {C_MUTED} !important;
    margin: 0;
}}

.source-caption {{
    color: {C_MUTED} !important;
    font-size: 0.78rem;
    line-height: 1.4;
    margin: 0.35rem 0 1rem;
    padding-left: 0.65rem;
    border-left: 2px solid {C_GOLD};
}}

@media (max-width: 768px) {{
    .block-container {{
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
    }}

    .hero-banner {{
        padding: 1.5rem 1.25rem 1.6rem;
        align-items: flex-start;
        gap: 1rem;
    }}

    .hero-logo-box {{
        align-self: flex-end;
        padding: 10px 14px;
    }}

    .stTabs [data-baseweb="tab"],
    .stTabs [data-testid="stTab"] {{
        flex: 0 0 145px !important;
        min-width: 145px !important;
        padding-left: 10px;
        padding-right: 10px;
    }}
}}

@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
        scroll-behavior: auto !important;
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
    }}
}}
</style>
""", unsafe_allow_html=True)# ---------------------------------------------------------------- Helpers
def style_figure(fig, height=340):
    fig.update_layout(
        font=dict(family="Inter, sans-serif", color=C_INK, size=12),
        plot_bgcolor="white", paper_bgcolor="white",
        title_text="", colorway=COLORWAY,
        margin=dict(t=25, l=40, r=20, b=30),
        height=height,
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#F0F4F2", zeroline=False, linecolor="#DDE4E1")
    fig.update_yaxes(showgrid=True, gridcolor="#F0F4F2", zeroline=False, linecolor="#DDE4E1")
    return fig


def section_h(t, icon=SVG_BAR):
    st.markdown(f'<div class="section-head">{icon} {localize(t)}</div>', unsafe_allow_html=True)


def chart_insight(title, bullets, key_stat=None, badge="ANALYSE DATA"):
    title = localize(title)
    bullets = [localize(b) for b in bullets]
    stat_html = f'<div class="insight-stat-pill">{key_stat}</div>' if key_stat else ""
    bullets_html = "".join(f"<li>{b}</li>" for b in bullets)
    st.markdown(f"""
    <div class="insight-card">
      <div class="insight-header">
        <div class="insight-title-group">
          <span class="insight-badge">{localize(badge)}</span>
          <span class="insight-title">{title}</span>
        </div>
        {stat_html}
      </div>
      <div class="insight-body"><ul>{bullets_html}</ul></div>
    </div>
    """, unsafe_allow_html=True)


def interpretation(t):
    label = {"fr": "Constat analytique", "en": "Analytical finding", "ee": "Dzro ƒe nyatakaka"}[LANG]
    st.markdown(f'<div class="interpretation">{SVG_INFO} <strong>{label} :</strong> {localize(t)}</div>', unsafe_allow_html=True)


def note(t):
    label = {"fr": "Précision méthodologique", "en": "Methodological note", "ee": "Mɔ ƒe nya"}[LANG]
    st.markdown(f'<div class="note-limite">{SVG_WARN} <strong>{label} :</strong> {localize(t)}</div>', unsafe_allow_html=True)


def alert_box(t):
    label = {"fr": "Alerte de vigilance", "en": "Watch point", "ee": "Ɖo ŋku edzi"}[LANG]
    st.markdown(f'<div class="alert-box">{SVG_ALERT} <strong>{label} :</strong> {localize(t)}</div>', unsafe_allow_html=True)


def source_caption(source):
    st.markdown(
        f'<div class="source-caption"><strong>{localize("Source")} :</strong> {localize(source)}</div>',
        unsafe_allow_html=True,
    )


def bar(x, y, color, height=320, text=None, horizontal=False, y_title=""):
    x_labels = [localize(v) if isinstance(v, str) else v for v in x]
    if horizontal:
        fig = go.Figure(go.Bar(
            x=y, y=x_labels, orientation="h", marker_color=color,
            text=text or y, textposition="outside",
            hovertemplate="<b>%{y}</b> : %{x}<extra></extra>",
        ))
    else:
        fig = go.Figure(go.Bar(
            x=x_labels, y=y, marker_color=color,
            text=text or y, textposition="outside",
            hovertemplate="<b>%{x}</b> : %{y}<extra></extra>",
        ))
    fig.update_layout(height=height, margin=dict(t=25, r=15, b=25, l=40),
                      showlegend=False, yaxis_title=localize(y_title) if y_title else "")
    return style_figure(fig, height=height)


def line_multi(x, series_dict, colors, height=340, yaxis_title=""):
    fig = go.Figure()
    for (name, vals), col in zip(series_dict.items(), colors):
        series_name = localize(name)
        fig.add_trace(go.Scatter(
            x=x, y=vals, mode="lines+markers", name=series_name,
            line=dict(color=col, width=2.8), marker=dict(size=6),
            hovertemplate=f"<b>{series_name}</b> (%{{x}}) : <b>%{{y}}</b><extra></extra>",
        ))
    fig.update_layout(height=height, margin=dict(t=25, r=15, b=35, l=40),
                      yaxis_title=localize(yaxis_title),
                      legend=dict(orientation="h", y=-0.16))
    return style_figure(fig, height=height)


def pie(labels, values, colors, height=320, title=""):
    fig = go.Figure(go.Pie(
        labels=[localize(l) for l in labels], values=values, hole=.42,
        marker_colors=colors, textinfo="label+percent",
        hovertemplate="<b>%{label}</b> : %{value} (%{percent})<extra></extra>",
    ))
    fig.update_layout(height=height, margin=dict(t=25, r=15, b=25, l=15),
                      title_text=localize(title), title_font=dict(size=13, color=C_TEAL))
    return style_figure(fig, height=height)


def render_folium(fmap, height=500):
    html = fmap.get_root().render()
    html = html.replace(
        "</head>",
        f"<style>html,body{{margin:0;padding:0;width:100%;height:{height}px;overflow:hidden}}"
        f".folium-map{{width:100%!important;height:{height}px!important}}</style></head>",
        1,
    )
    st.components.v1.html(html, height=height + 6)


def base_map(zoom=7, location=(8.55, 0.95), default_osm=True):
    m = folium.Map(location=list(location), zoom_start=zoom, tiles=None,
                   control_scale=True)
    folium.TileLayer(
        tiles=("https://server.arcgisonline.com/ArcGIS/rest/services/"
               "Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}"),
        attr="Esri — World Light Gray Canvas", name="Fond clair", overlay=False,
        control=True, show=not default_osm,
    ).add_to(m)
    folium.TileLayer("OpenStreetMap", name="OpenStreetMap", overlay=False,
                     control=True, show=default_osm).add_to(m)
    return m


def add_layer_control(m):
    """Ajoute le sélecteur de calques APRÈS toutes les couches (sinon erreur JS setZIndex)."""
    folium.LayerControl(collapsed=True, position="topright").add_to(m)
    return m


def choropleth_map(cdf, metric, alias, colorscale="YlGnBu", height=500,
                   fields=None, aliases=None, with_control=True, default_osm=True,
                   bins=None):
    m = base_map(default_osm=default_osm)
    data = cdf[["canton_id", metric]].dropna()
    if not data.empty:
        chor_kwargs = dict(
            geo_data=CANTONS_GEO, data=data, columns=["canton_id", metric],
            key_on="feature.properties.canton_id", fill_color=colorscale,
            fill_opacity=0.78, line_opacity=0.25, nan_fill_color="#E8ECEB",
            legend_name=localize(alias),
        )
        if bins:
            chor_kwargs["bins"] = bins
        chor = folium.Choropleth(**chor_kwargs).add_to(m)
        fields = fields or ["canton", "prefecture", "population", metric]
        aliases = aliases or [localize("Canton"), localize("Préfecture"),
                              localize("Population"), localize(alias)]
        chor.geojson.add_child(folium.features.GeoJsonTooltip(
            fields=fields, aliases=aliases, localize=True, sticky=False))
    if with_control:
        add_layer_control(m)
    return m


# ---------------------------------------------------------------- Données
@st.cache_data(show_spinner="Chargement des indicateurs…")
def load_data(version=None):
    with DATA.open(encoding="utf-8") as f:
        return json.load(f)


@st.cache_data(show_spinner="Chargement des couches cartographiques…")
def load_geojson(name: str, version=None):
    path = AST / name
    if not path.exists():
        return {"type": "FeatureCollection", "features": []}
    return json.loads(path.read_text(encoding="utf-8"))


data = load_data(DATA.stat().st_mtime_ns if DATA.exists() else None)
kpis = data["kpis"]
cantons_all = pd.DataFrame(data["cantons"])
regions_df = pd.DataFrame(data["regions"])
prefectures_df = pd.DataFrame(data["prefectures"])
zones_df = pd.DataFrame(data["zones_blanches"])
worldbank = data["worldbank"]
inequality = data.get("inequality", {})
optimisation = data.get("optimisation", {})
marches_info = data.get("marches_sans_mm", {})
education = data.get("education", {})
findex = worldbank.get("findex", {})
findex_df = pd.DataFrame(findex.get("comparison", []))

agences = pd.DataFrame(data["agences"]).rename(columns={
    "region_nom_bdd": "region", "prefecture_nom_bdd": "prefecture",
    "commune_nom_bdd": "commune", "canton_nom_bdd": "canton",
})
datacenters = pd.DataFrame(data["datacenters"]).rename(columns={
    "region_nom_bdd": "region", "prefecture_nom_bdd": "prefecture",
    "commune_nom_bdd": "commune",
})

CANTONS_GEO = load_geojson("cantons.geojson")
AGENCES_GEO = load_geojson("agences.geojson")
MM_GEO = load_geojson("mobile_money.geojson")
DC_GEO = load_geojson("datacenters.geojson")
SERVICES_GEO = load_geojson("services.geojson")
SITES_GEO = load_geojson("sites_optimisation.geojson")


def geo_points_to_frame(fc, extra_cols=None):
    rows = []
    for feat in fc.get("features", []):
        geom = feat.get("geometry") or {}
        coords = geom.get("coordinates")
        props = dict(feat.get("properties", {}))
        if geom.get("type") == "Point" and isinstance(coords, (list, tuple)) and len(coords) >= 2:
            props["lon"], props["lat"] = coords[0], coords[1]
        else:
            props["lon"] = props["lat"] = None
        rows.append(props)
    df = pd.DataFrame(rows)
    return df.dropna(subset=["lat", "lon"]) if not df.empty else df


agences_geo = geo_points_to_frame(AGENCES_GEO)
mm_geo = geo_points_to_frame(MM_GEO)
dc_geo = geo_points_to_frame(DC_GEO)
services_geo = geo_points_to_frame(SERVICES_GEO)
sites_geo = geo_points_to_frame(SITES_GEO)

# ---------------------------------------------------------------- Hero
selected_language = st.sidebar.selectbox(
    "Langue / Language / Gbegbɔgblɔ",
    list(LANGUAGE_OPTIONS),
    index=list(LANGUAGE_OPTIONS.values()).index(st.session_state.get("language_code", "fr")),
    key="language_choice",
)
LANG = LANGUAGE_OPTIONS[selected_language]
st.session_state["language_code"] = LANG

logo_img_html = (
    f'<img src="data:image/png;base64,{LOGO_B64}" height="48" alt="Togo AI Lab Logo" />'
    if LOGO_B64 else '<div style="font-size:28px;font-weight:700;color:#0B4F4A;">DATA LAB</div>'
)

st.markdown(f"""
<div class="hero-banner">
  <div class="hero-content">
    <div class="hero-eyebrow">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="{C_GOLD}"><path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/></svg>
      {tx("hero_eyebrow")}
    </div>
    <h1>{tx("hero_title")}</h1>
    <p>{tx("hero_desc")}</p>
  </div>
  <div class="hero-logo-box">
    {logo_img_html}
    <span>Togo AI Lab</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- Sidebar
REGION_LIST = ["Maritime", "Plateaux", "Centrale", "Kara", "Savanes"]
st.sidebar.markdown(f"""
<div class="sidebar-brand">
  <div class="sidebar-kicker">TOGO AI LAB · {"DÉFI 1" if LANG == "fr" else "CHALLENGE 1" if LANG == "en" else "ƉEKƆ̃ 1"}</div>
  <h2>{tx("sidebar_title")}</h2>
  <p>{tx("sidebar_desc")}</p>
</div>
<div class="sidebar-label">{tx("filters")}</div>
""", unsafe_allow_html=True)

selected_regions = st.sidebar.multiselect(
    tx("regions"), REGION_LIST, default=REGION_LIST,
    help=tx("regions_help"), key="filter_regions",
)
if not selected_regions:
    selected_regions = REGION_LIST

canton_options = (
    cantons_all[cantons_all["region"].isin(selected_regions)]
    .sort_values("prefecture")["prefecture"].dropna().unique().tolist()
)
selected_prefectures = st.sidebar.multiselect(
    tx("prefectures"), canton_options, default=[], help=tx("prefectures_help"),
    key="filter_prefectures",
)

coverage_threshold = st.sidebar.slider(
    tx("threshold"), min_value=0, max_value=100, value=50, step=5,
    help=tx("threshold_help"), key="filter_threshold",
)
min_population = st.sidebar.slider(
    tx("min_pop"), min_value=0, max_value=50000, value=10000, step=2500,
    key="filter_min_pop",
)

MM_OPERATOR_OPTIONS = {
    "Togocom seul": "Togocom",
    "Moov seul": "Moov",
    "Moov + Togocom": "Moov, Togocom",
    "Non précisé": "Non précisé",
}
selected_mm_ops = st.sidebar.multiselect(
    tx("mm_operators"), list(MM_OPERATOR_OPTIONS), default=list(MM_OPERATOR_OPTIONS),
    key="filter_mm_ops",
)
if not selected_mm_ops:
    selected_mm_ops = list(MM_OPERATOR_OPTIONS)

SERVICE_OPTIONS = ["Banque", "Micro-finance", "Poste", "Marché", "Distributeur"]
selected_services = st.sidebar.multiselect(
    tx("services_types"), SERVICE_OPTIONS, default=SERVICE_OPTIONS, key="filter_services",
)
if not selected_services:
    selected_services = SERVICE_OPTIONS

max_annee = int(agences["annee_creation"].max()) if agences["annee_creation"].notna().any() else 2024
year_range = st.sidebar.slider(
    tx("agence_years"), min_value=2005, max_value=max_annee,
    value=(2005, max_annee), step=1, key="filter_years",
)
route_max = st.sidebar.slider(
    tx("route_max"), min_value=0, max_value=120, value=120, step=5, key="filter_route",
)
only_white = st.sidebar.checkbox(
    tx("only_white"), value=False, key="filter_only_white",
    help=tx("threshold_help"),
)

if st.sidebar.button(tx("reset"), icon=":material/refresh:", width="stretch"):
    for key in ("filter_regions", "filter_prefectures", "filter_threshold", "filter_min_pop",
                "filter_mm_ops", "filter_services", "filter_years", "filter_route",
                "filter_only_white"):
        st.session_state.pop(key, None)
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption(
    f"{len(cantons_all)} {tx('cantons_caption')}\n\n"
    f"{kpis['n_mobile_money']:,} {localize('Points mobile money').lower()}\n\n"
    f"9+ {tx('datasets_caption')}"
)
st.sidebar.markdown(
    '<p style="font-size:11px;color:rgba(255,255,255,0.7);">Données ouvertes : '
    '<a href="https://geodata.gouv.tg" target="_blank" style="color:#F4B400;">geodata.gouv.tg</a> · '
    '<a href="https://datalab.gouv.tg" target="_blank" style="color:#F4B400;">datalab.gouv.tg</a></p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- Filtres appliqués
cantons = cantons_all[cantons_all["region"].isin(selected_regions)].copy()
if selected_prefectures:
    cantons = cantons[cantons["prefecture"].isin(selected_prefectures)].copy()
if route_max < 120:
    cantons = cantons[cantons["distance_route_km"].fillna(999) <= route_max]
if only_white:
    cantons = cantons[
        (cantons["couverture_mobile_pct"].fillna(0) < coverage_threshold)
        & (cantons["population"] >= min_population)
    ]
if cantons.empty and not only_white:
    cantons = cantons_all.copy()

agences_f = agences[agences["region"].isin(selected_regions)].copy()
if selected_prefectures:
    agences_f = agences_f[agences_f["prefecture"].isin(selected_prefectures)]
if year_range != (2005, max_annee):
    agences_f = agences_f[agences_f["annee_creation"].between(*year_range)]
agences_geo_f = agences_geo[agences_geo["region"].isin(selected_regions)].copy() if not agences_geo.empty else agences_geo
if not agences_geo_f.empty and year_range != (2005, max_annee):
    agences_geo_f = agences_geo_f[
        pd.to_numeric(agences_geo_f["annee_creation"], errors="coerce").between(*year_range)
    ]

mm_values = [MM_OPERATOR_OPTIONS[k] for k in selected_mm_ops]
mm_f = mm_geo[mm_geo["region"].isin(selected_regions)].copy() if not mm_geo.empty else mm_geo
if not mm_f.empty:
    mm_f = mm_f[mm_f["operateur"].isin(mm_values)]
    if selected_prefectures:
        mm_f = mm_f[mm_f["prefecture"].isin(selected_prefectures)]

services_f = services_geo[
    services_geo["region"].isin(selected_regions)
    & services_geo["type_service"].isin(selected_services)
].copy() if not services_geo.empty else services_geo

wb_df = pd.DataFrame(worldbank["comparison"])

_views = TRANSLATIONS["tabs"][LANG]
_n_views = len(_views)


def _nav_move(delta):
    current = st.session_state.get("active_view", 0)
    if not isinstance(current, int):
        current = 0
    st.session_state["active_view"] = min(max(current + delta, 0), _n_views - 1)


_nav_hint = {
    "fr": f"<strong>{_n_views} vues thématiques</strong> — cliquez sur un onglet ou utilisez ◀ ▶ "
          f"(la barre défile horizontalement)",
    "en": f"<strong>{_n_views} thematic views</strong> — click a tab or use ◀ ▶ "
          f"(the bar scrolls horizontally)",
    "ee": f"<strong>Vue {_n_views}</strong> — tia tab aɖe alo zã ◀ ▶",
}[LANG]
st.markdown(f'<div class="nav-hint">{SVG_MAP} {_nav_hint}</div>', unsafe_allow_html=True)
_c_prev, _c_seg, _c_next = st.columns([0.45, 20, 0.45])
with _c_prev:
    st.button("◀", key="nav_prev", on_click=_nav_move, args=(-1,),
              help="Vue précédente", width="stretch")
with _c_seg:
    _selected_view = st.segmented_control(
        "Vue", options=list(range(_n_views)), format_func=lambda i: _views[i],
        default=0, key="active_view", label_visibility="collapsed",
    )
with _c_next:
    st.button("▶", key="nav_next", on_click=_nav_move, args=(1,),
              help="Vue suivante", width="stretch")
active = _selected_view if isinstance(_selected_view, int) else 0
st.markdown(
    f'<div class="nav-position">{_views[active]} · vue <strong>{active + 1}</strong> / {_n_views}'
    f' — n\'hésitez pas à explorer les {_n_views} vues</div>',
    unsafe_allow_html=True,
)

def fmt_int(x) -> str:
    try:
        return f"{int(round(float(x))):,}".replace(",", " ")
    except Exception:  # noqa: BLE001
        return "—"


def fmt_pct(x, digits=1) -> str:
    try:
        return f"{float(x):.{digits}f} %"
    except Exception:  # noqa: BLE001
        return "—"


# =================================================================
# 1. VUE D'ENSEMBLE
# =================================================================
if active == 0:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(localize("Population"), fmt_int(kpis["pop_total"]), "WorldPop 2020")
    c2.metric(localize("Agences télécom"), fmt_int(kpis["n_agences"]),
              f"{kpis['n_agences_togocom']} Togocom · {kpis['n_agences_moov']} Moov")
    c3.metric(localize("Points mobile money"), fmt_int(kpis["n_mobile_money"]),
              f"{fmt_int(kpis['habitants_par_mm'])} hab./point")
    c4.metric(localize("Couverture mobile (%)"), fmt_pct(kpis["couverture_mobile_ponderee_pct"]),
              "pondérée population")
    c5.metric(localize("Zones blanches"), f"{kpis['zones_blanches_n']} cantons",
              f"{fmt_int(kpis['zones_blanches_pop'])} hab.")

    col1, col2 = st.columns([1.2, 1])
    with col1:
        section_h("Indice composite d'accès numérique par canton", SVG_MAP)
        m = choropleth_map(cantons, "indice_acces", "Indice d'accès numérique",
                           with_control=False)
        fg_ag = folium.FeatureGroup(name="Agences télécom", show=True)
        if not agences_geo_f.empty:
            for _, r in agences_geo_f.iterrows():
                op = r.get("operateur", "")
                color = C_TEAL if op == "Togocom" else C_GOLD
                folium.CircleMarker(
                    [r["lat"], r["lon"]], radius=4.5, color=color, weight=1.2,
                    fill=True, fill_color=color, fill_opacity=0.9,
                    tooltip=f"{r.get('etab_nom', '')} · {op}",
                    popup=folium.Popup(
                        f"<b>{r.get('etab_nom', '')}</b><br>{op} · {r.get('prefecture', '')}",
                        max_width=240),
                ).add_to(fg_ag)
        fg_ag.add_to(m)
        fg_dc = folium.FeatureGroup(name="Centres de données", show=True)
        if not dc_geo.empty:
            for _, r in dc_geo.iterrows():
                folium.Marker(
                    [r["lat"], r["lon"]], tooltip=r.get("etab_nom", "Datacenter"),
                    icon=folium.Icon(color="red", icon="server", prefix="fa"),
                ).add_to(fg_dc)
        fg_dc.add_to(m)
        if not mm_f.empty:
            fg_mm = folium.FeatureGroup(name="Densité mobile money", show=False)
            HeatMap(
                mm_f[["lat", "lon"]].values.tolist(),
                radius=8, blur=6, min_opacity=0.3, max_zoom=9,
                gradient={0.2: "#14877D", 0.5: "#F4B400", 0.8: "#D9622B", 1.0: "#7A4FA0"},
            ).add_to(fg_mm)
            fg_mm.add_to(m)
        add_layer_control(m)
        render_folium(m, 470)
    with col2:
        section_h("Population et couverture par région", SVG_BAR)
        reg = regions_df.set_index("region").reindex(
            [r for r in REGION_LIST if r in regions_df["region"].values]).reset_index()
        fig = go.Figure()
        fig.add_trace(go.Bar(x=reg["region"], y=reg["population"], name=localize("Population"),
                             marker_color=C_TEAL, hovertemplate="<b>%{x}</b> : %{y:,.0f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=reg["region"], y=reg["couverture_mobile_pct"],
                                 name=localize("Couverture mobile (%)"), yaxis="y2",
                                 line=dict(color=C_GOLD, width=3), marker=dict(size=8)))
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 100],
                                      showgrid=False, ticksuffix=" %"))
        st.plotly_chart(style_figure(fig, 470), width="stretch")

        interpretation(
            f"<strong>Disparité territoriale :</strong> l'indice composite varie de "
            f"{cantons['indice_acces'].min():.0f} à {cantons['indice_acces'].max():.0f} selon les cantons, "
            f"soit un rapport de 1 à {cantons['indice_acces'].max() / max(cantons['indice_acces'].min(), 1):.0f}."
        )

    chart_insight(
        "Trois constats structurent le diagnostic",
        [
            (f"<strong>Fracture régionale :</strong> la Maritime concentre "
             f"{kpis['n_agences_togocom'] + kpis['n_agences_moov'] and int(agences[agences['region'] == 'Maritime'].shape[0])} "
             f"des {kpis['n_agences']} agences et {kpis['couverture_mobile_ponderee_pct']}% de couverture pondérée nationale."),
            (f"<strong>Mobile money massif mais inégal :</strong> {fmt_int(kpis['n_mobile_money'])} points, "
             f"soit {fmt_int(kpis['habitants_par_mm'])} habitants par point et {kpis['mobile_money_1km']['part_pct']}% "
             f"de la population à moins d'1 km d'un point."),
            (f"<strong>Zones blanches persistantes :</strong> {kpis['zones_blanches_n']} cantons sous 50% de couverture "
             f"abritent {fmt_int(kpis['zones_blanches_pop'])} habitants, surtout en Centrale et dans les Savanes."),
        ],
        key_stat=f"{kpis['indice_acces'] if 'indice_acces' in kpis else ''}"
                 f"Indice moyen : {cantons_all['indice_acces'].mean():.1f}/100",
    )
    source_caption("Géoportail national (PRISE 2021/2022) · WorldPop 2020 · Banque mondiale")

# =================================================================
# 2. AGENCES & OPÉRATEURS
# =================================================================
if active == 1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Agences télécom"), fmt_int(len(agences_f)))
    c2.metric("Togocom", fmt_int((agences_f["operateur"] == "Togocom").sum()))
    c3.metric("Moov", fmt_int((agences_f["operateur"] == "Moov").sum()))
    c4.metric(localize("Centres de données (datacenters)"), fmt_int(kpis["n_datacenters"]),
              "tous dans le Grand Lomé")

    col1, col2 = st.columns(2)
    with col1:
        section_h("Agences Togocom et Moov", SVG_BOLT)
        if not agences_f.empty:
            pivot = (agences_f.groupby(["region", "operateur"]).size()
                     .unstack(fill_value=0)
                     .reindex([r for r in REGION_LIST if r in agences_f["region"].unique()])
                     .fillna(0))
            fig = go.Figure()
            for op, col in [("Togocom", C_TEAL), ("Moov", C_GOLD)]:
                if op in pivot.columns:
                    fig.add_trace(go.Bar(x=pivot.index, y=pivot[op], name=op, marker_color=col))
            fig.update_layout(barmode="group", legend=dict(orientation="h", y=-0.18))
            st.plotly_chart(style_figure(fig, 340), width="stretch")
        n_maritime = int(agences_f[agences_f["region"] == "Maritime"].shape[0]) if not agences_f.empty else 0
        n_savanes = int(agences_f[agences_f["region"] == "Savanes"].shape[0]) if not agences_f.empty else 0
        interpretation(
            f"<strong>Concentration littorale :</strong> la Maritime concentre {n_maritime} des "
            f"{len(agences_f)} agences sélectionnées, contre {n_savanes} dans les Savanes."
        )
    with col2:
        section_h("Part des opérateurs", SVG_BAR)
        st.plotly_chart(pie(["Togocom", "Moov"],
                            [kpis["n_agences_togocom"], kpis["n_agences_moov"]],
                            [C_TEAL, C_GOLD], 340), width="stretch")
        interpretation(
            f"<strong>Domination Togocom :</strong> l'opérateur historique concentre "
            f"{kpis['n_agences_togocom'] / max(kpis['n_agences'], 1) * 100:.0f} % des agences du pays, "
            f"avec {kpis['n_agences_togocom']} sites contre {kpis['n_agences_moov']} pour Moov."
        )

    col3, col4 = st.columns(2)
    with col3:
        section_h("Années de création des agences", SVG_TARGET)
        years = agences["annee_creation"].dropna().astype(int)
        years = years[(years >= 2005) & (years <= 2024)].value_counts().sort_index()
        if not years.empty:
            st.plotly_chart(bar(years.index.astype(str), years.values, C_TURQ, 320), width="stretch")
            n_early = int((agences_f["annee_creation"] < 2015).sum()) if not agences_f.empty else 0
            n_late = int((agences_f["annee_creation"] >= 2015).sum()) if not agences_f.empty else 0
            interpretation(
                f"<strong>Rythme d'expansion :</strong> {n_early} agences créées avant 2015 contre {n_late} "
                f"depuis 2015 : le réseau s'est densifié récemment, ce qui invite à actualiser "
                f"l'inventaire PRISE 2021/2022."
            )
    with col4:
        section_h("Jours d'ouverture par semaine", SVG_TARGET)
        days = agences["jours_ouverture"].value_counts().sort_index()
        st.plotly_chart(bar([f"{int(d)} j" if d else "Fermée" for d in days.index],
                            days.values, C_ORG, 320), width="stretch")
        interpretation(
            f"<strong>Continuité de service :</strong> {int(days.get(6, 0))} agences ouvrent 6 jours/semaine, "
            f"{int(days.get(7, 0))} sont ouvertes 7j/7 et {int(days.get(0, 0))} sont déclarées fermées — "
            f"un maillage pensé pour les horaires administratifs."
        )

    section_h("Localisation des agences", SVG_MAP)
    m = choropleth_map(cantons, "n_agences", "Nombre d'agences par canton",
                       colorscale="BuGn", with_control=False, default_osm=True)
    for op, col in [("Togocom", C_TEAL), ("Moov", C_GOLD)]:
        fg = folium.FeatureGroup(name=f"Agences {op}", show=True)
        sub = agences_geo_f[agences_geo_f["operateur"] == op] if not agences_geo_f.empty else agences_geo_f
        for _, r in sub.iterrows():
            folium.CircleMarker(
                [r["lat"], r["lon"]], radius=6, color=col, fill=True,
                fill_color=col, fill_opacity=0.9, weight=1.5,
                popup=folium.Popup(f"<b>{r.get('etab_nom', op)}</b><br>{r.get('canton', '')} · "
                                   f"{r.get('prefecture', '')}", max_width=260),
                tooltip=f"{r.get('etab_nom', op)}",
            ).add_to(fg)
        fg.add_to(m)
    add_layer_control(m)
    render_folium(m, 430)

    section_h("Centres de données recensés", SVG_BOLT)
    dc_show = datacenters[["etab_nom", "commune", "annee_creation", "activite_statut"]].rename(columns={
        "etab_nom": "Nom", "commune": "Commune", "annee_creation": "Année",
        "activite_statut": "Statut",
    })
    st.dataframe(dc_show, hide_index=True, width="stretch")

    chart_insight(
        "Un réseau d'agences très centralisé",
        [
            (f"<strong>{fmt_int(kpis['habitants_par_agence'])} habitants par agence :</strong> "
             f"le maillage est environ {fmt_int(kpis['habitants_par_agence'] / kpis['habitants_par_mm'])} fois plus lâche "
             f"que celui du mobile money."),
            (f"<strong>{kpis['cantons_sans_agence']} cantons sur {kpis['n_cantons']} sans agence :</strong> "
             f"la présence physique des opérateurs est un service de chef-lieu."),
            (f"<strong>{kpis['agences_5km']['part_pct']}% de la population à moins de 5 km :</strong> "
             f"un Togolais sur deux vit à plus de 5 km d'une agence télécom."),
        ],
        key_stat=f"{kpis['agences_5km']['part_pct']}% couverts à 5 km",
    )
    note("La couche « Agences - CANAL+ » publiée en open data est vide (0 entité) : "
         "l'analyse CANAL+ n'a pas pu être conduite et devra être complétée par une source interne.")
    source_caption("Géoportail national · campagne PRISE 2021/2022")

# =================================================================
# 3. MOBILE MONEY & INCLUSION
# =================================================================
if active == 2:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Points mobile money"), fmt_int(len(mm_f) if not mm_geo.empty else kpis["n_mobile_money"]))
    c2.metric(localize("Habitants par point"), fmt_int(kpis["habitants_par_mm"]))
    c3.metric("Population à moins d'1 km", fmt_pct(kpis["mobile_money_1km"]["part_pct"]),
              f"{fmt_int(kpis['mobile_money_1km']['population_couverte'])} hab.")
    c4.metric("Population à moins de 5 km", fmt_pct(kpis["mobile_money_5km"]["part_pct"]),
              f"{fmt_int(kpis['mobile_money_5km']['population_couverte'])} hab.")

    col1, col2 = st.columns([1.2, 1])
    with col1:
        section_h("Densité de la couverture mobile money", SVG_MAP)
        m = base_map(zoom=7)
        if not mm_f.empty:
            fg_heat = folium.FeatureGroup(name="Densité mobile money", show=True)
            HeatMap(
                mm_f[["lat", "lon"]].values.tolist(),
                radius=7, blur=5, min_opacity=0.25, max_zoom=9,
                gradient={0.2: "#14877D", 0.5: "#F4B400", 0.8: "#D9622B", 1.0: "#7A4FA0"},
            ).add_to(fg_heat)
            fg_heat.add_to(m)
        fg_ag3 = folium.FeatureGroup(name="Agences télécom", show=True)
        if not agences_geo_f.empty:
            for _, r in agences_geo_f.iterrows():
                op = r.get("operateur", "")
                color = C_TEAL if op == "Togocom" else C_GOLD
                folium.CircleMarker(
                    [r["lat"], r["lon"]], radius=4.5, color=color, weight=1.2,
                    fill=True, fill_color=color, fill_opacity=0.9,
                    tooltip=f"{r.get('etab_nom', op)}",
                ).add_to(fg_ag3)
        fg_ag3.add_to(m)
        add_layer_control(m)
        render_folium(m, 470)
        st.markdown(
            '<div class="map-legend">Densité mobile money (chaleur, calque activable) · '
            f'<span style="color:{C_TEAL}">●</span> Agences Togocom · '
            f'<span style="color:{C_GOLD}">●</span> Agences Moov</div>',
            unsafe_allow_html=True,
        )
        interpretation(
            "<strong>Un maillage qui suit les axes :</strong> les points se concentrent le long du corridor "
            "Lomé–Kpalimé–Atakpamé–Sokodé–Kara et dans les chefs-lieux régionaux, laissant des vides "
            "dans l'Est et le Nord-Est."
        )
    with col2:
        section_h("Points mobile money par région", SVG_BAR)
        reg_mm = cantons.groupby("region").agg(
            n_mobile_money=("n_mobile_money", "sum"), population=("population", "sum")
        ).reset_index()
        reg_mm["mm_pour_10k"] = (reg_mm["n_mobile_money"] / reg_mm["population"] * 10000).round(1)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=reg_mm["region"], y=reg_mm["n_mobile_money"],
                             name="Points", marker_color=C_TURQ))
        fig.add_trace(go.Scatter(x=reg_mm["region"], y=reg_mm["mm_pour_10k"],
                                 name="Pour 10 000 hab.", yaxis="y2",
                                 line=dict(color=C_ORG, width=3), marker=dict(size=8)))
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False))
        st.plotly_chart(style_figure(fig, 470), width="stretch")
        mar = reg_mm[reg_mm["region"] == "Maritime"]
        if not mar.empty:
            interpretation(
                f"<strong>Poids de la Maritime :</strong> {int(mar['n_mobile_money'].iloc[0])} points, "
                f"soit {mar['n_mobile_money'].iloc[0] / max(reg_mm['n_mobile_money'].sum(), 1) * 100:.0f} % "
                f"du réseau national, pour 45 % de la population."
            )

    col3, col4 = st.columns(2)
    with col3:
        section_h("Part des opérateurs mobile money", SVG_BAR)
        st.plotly_chart(pie(
            ["Togocom seul", "Moov seul", "Moov + Togocom", "Non précisé"],
            [kpis["n_mm_togocom"], kpis["n_mm_moov"], kpis["n_mm_multi"], kpis["n_mm_nsp"]],
            [C_TEAL, C_GOLD, C_TURQ, C_MUTED], 340), width="stretch")
        interpretation(
            f"<strong>Interopérabilité de fait :</strong> {kpis['n_mm_multi'] / max(kpis['n_mobile_money'], 1) * 100:.0f} % "
            f"des agents ({fmt_int(kpis['n_mm_multi'])}) servent à la fois Moov et Togocom, ce qui facilite "
            f"l'usage pour les ménages."
        )
    with col4:
        section_h("Cantons les moins desservis (hab. > 5 000)", SVG_TARGET)
        sub = cantons[cantons["population"] > 5000].nsmallest(10, "mm_pour_10k")
        if not sub.empty:
            st.plotly_chart(bar(
                (sub["canton"] + " (" + sub["region"] + ")").tolist(),
                sub["mm_pour_10k"].tolist(), C_ORG, 340, horizontal=True), width="stretch")
            worst_pool = cantons[cantons["population"] > 5000]
            if not worst_pool.empty:
                worst = worst_pool.nlargest(1, "habitants_par_mm").iloc[0]
                interpretation(
                    f"<strong>Record de sous-desserte :</strong> {worst['canton']} compte "
                    f"{worst['habitants_par_mm']:.0f} habitants par point, contre 417 en moyenne nationale."
                )

    section_h("Cantons sans aucun point mobile money", SVG_ALERT)
    sans_mm = cantons[cantons["n_mobile_money"] == 0].sort_values("population", ascending=False)
    st.dataframe(
        sans_mm[["canton", "prefecture", "region", "population", "couverture_mobile_pct"]].rename(columns={
            "canton": "Canton", "prefecture": "Préfecture", "region": "Région",
            "population": "Population", "couverture_mobile_pct": "Couverture mobile (%)",
        }).head(15),
        hide_index=True, width="stretch",
    )

    chart_insight(
        "Le mobile money, première brique de l'inclusion financière",
        [
            (f"<strong>{kpis['mobile_money_1km']['part_pct']}% de la population à moins d'1 km :</strong> "
             f"le mobile money est le service numérique le mieux réparti du pays."),
            (f"<strong>{kpis['n_mm_multi']:,} points multi-opérateurs :</strong> "
             f"{kpis['n_mm_multi'] / kpis['n_mobile_money'] * 100:.0f}% des agents servent à la fois Moov et Togocom, "
             f"gage d'interopérabilité de fait."),
            (f"<strong>{kpis['cantons_sans_mm']} cantons sans point :</strong> "
             f"des poches d'exclusion subsistent, souvent peu denses et éloignées des axes."),
        ],
        key_stat=f"{kpis['mobile_money_1km']['part_pct']}% < 1 km",
    )
    note(f"{kpis['n_mm_nsp']:,} points ont un opérateur « non précisé » dans la source : "
         "ils sont comptés dans le total mais pas dans la répartition par opérateur.")
    source_caption("Géoportail national · PRISE 2021/2022 · WorldPop 2020")

# =================================================================
# 4. DÉMOGRAPHIE & DENSITÉ
# =================================================================
if active == 3:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Population"), fmt_int(cantons["population"].sum()), "cantons filtrés")
    c2.metric(localize("Densité (hab/km²)"), f"{cantons['population'].sum() / cantons['area_km2'].sum():.1f}")
    c3.metric(localize("Cantons"), fmt_int(len(cantons)))
    c4.metric(localize("Préfectures"), fmt_int(cantons["prefecture"].nunique()))

    col1, col2 = st.columns([1.2, 1])
    with col1:
        section_h("Densité de population par canton (WorldPop 2020)", SVG_MAP)
        dens = cantons["densite_hab_km2"].dropna()
        if not dens.empty:
            q = dens.quantile([0.2, 0.4, 0.6, 0.8, 0.95]).round(1).tolist()
            dens_bins = sorted(set([0.0] + q + [float(dens.max()) + 1]))
        else:
            dens_bins = None
        render_folium(choropleth_map(cantons, "densite_hab_km2", "Densité (hab/km²)",
                                     colorscale="BuGn", bins=dens_bins), height=470)
        st.markdown(
            '<div class="map-legend">Classes de densité par quintiles : les cantons urbains '
            '(Golfe, Agoè-Nyivé) ressortent en foncé, les cantons ruraux en clair.</div>',
            unsafe_allow_html=True,
        )
        top10_pop = cantons.nlargest(max(1, len(cantons) // 10), "population")["population"].sum()
        interpretation(
            f"<strong>Concentration urbaine :</strong> les 10 % de cantons les plus peuplés rassemblent "
            f"{top10_pop / max(cantons['population'].sum(), 1) * 100:.0f} % de la population sélectionnée : "
            f"l'enjeu de couverture est autant urbain que rural."
        )
    with col2:
        section_h("Préfectures les plus peuplées", SVG_BAR)
        top_pref = prefectures_df.nlargest(12, "population").sort_values("population")
        st.plotly_chart(bar(
            top_pref["prefecture"].tolist(), top_pref["population"].tolist(),
            C_TEAL, 470, horizontal=True), width="stretch")
        top2 = prefectures_df.nlargest(2, "population")
        interpretation(
            f"<strong>Macrocéphalie urbaine :</strong> {top2['prefecture'].iloc[0]} et {top2['prefecture'].iloc[1]} "
            f"concentrent {top2['population'].sum() / max(prefectures_df['population'].sum(), 1) * 100:.0f} % "
            f"de la population nationale."
        )

    section_h("Population et couverture : où sont les besoins ?", SVG_TARGET)
    sc = cantons[(cantons["population"] > 0) & cantons["couverture_mobile_pct"].notna()].copy()
    sc["densite_plot"] = sc["densite_hab_km2"].clip(lower=1)
    fig = go.Figure(go.Scatter(
        x=sc["densite_plot"], y=sc["couverture_mobile_pct"],
        mode="markers", marker=dict(
            size=(sc["population"] / sc["population"].max() * 38 + 5),
            color=[REGION_COLORS.get(r, C_TEAL) for r in sc["region"]],
            opacity=0.75, line=dict(width=0.5, color="white"),
        ),
        text=sc["canton"] + " · " + sc["prefecture"],
        customdata=sc[["population", "n_mobile_money", "n_agences"]],
        hovertemplate="<b>%{text}</b><br>Densité : %{x:.0f} hab/km²<br>Couverture : %{y:.1f}%"
                      "<br>Population : %{customdata[0]:,.0f}<br>MM : %{customdata[1]}"
                      "<br>Agences : %{customdata[2]}<extra></extra>",
    ))
    fig.update_xaxes(type="log", title="Densité (hab/km², échelle log)")
    fig.update_yaxes(title="Couverture mobile (%)", range=[-2, 102])
    st.plotly_chart(style_figure(fig, 430), width="stretch")

    rho_df = cantons[["densite_hab_km2", "couverture_mobile_pct"]].dropna()
    if len(rho_df) > 2:
        rho = rho_df.corr(method="spearman").iloc[0, 1]
        rho_mm = cantons[["population", "n_mobile_money"]].dropna().corr(method="spearman").iloc[0, 1]
        force = "marquée" if rho >= 0.5 else ("modérée" if rho >= 0.3 else "faible")
        interpretation(
            f"<strong>Corrélation de Spearman densité–couverture : ρ = {rho:.2f} ({force})</strong> — "
            f"les cantons denses sont mieux couverts en tendance, mais l'écart reste important "
            f"(la population et le nombre de points mobile money sont corrélés à ρ = {rho_mm:.2f})."
        )

    st.download_button(
        tx("export_cantons"),
        data=cantons.drop(columns=["geometry"], errors="ignore").to_csv(index=False).encode("utf-8-sig"),
        file_name="cantons_filtres.csv", mime="text/csv", key="dl_cantons",
    )

    chart_insight(
        "Densité et couverture ne vont pas toujours de pair",
        [
            (f"<strong>{cantons_all['densite_hab_km2'].max():.0f} hab/km² :</strong> "
             f"les cantons urbains du Golfe et d'Agoè-Nyivé concentrent la demande."),
            (f"<strong>Des cantons denses sous-couverts :</strong> la région Centrale affiche "
             f"{regions_df[regions_df['region'] == 'Centrale']['couverture_mobile_pct'].iloc[0]:.1f}% de couverture "
             f"pour {fmt_int(regions_df[regions_df['region'] == 'Centrale']['population'].iloc[0])} habitants."),
            ("<strong>Priorisation :</strong> croiser densité, couverture et présence mobile money permet d'ordonner "
             "les investissements plutôt que de raisonner par région."),
        ],
        key_stat=f"{cantons_all['densite_hab_km2'].max():.0f} hab/km² max",
    )
    source_caption("WorldPop 2020 (100 m) · géométries cantonales du géoportail")

# =================================================================
# 5. COUVERTURE & ZONES BLANCHES
# =================================================================
if active == 4:
    zb = cantons[
        (cantons["couverture_mobile_pct"].fillna(0) < coverage_threshold)
        & (cantons["population"] >= min_population)
    ].sort_values("population", ascending=False)
    pop_zb = zb["population"].sum()
    pop_total_filtered = cantons["population"].sum() or 1

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Zones blanches"), f"{len(zb)} cantons",
              f"seuil {coverage_threshold}% · pop ≥ {fmt_int(min_population)}")
    c2.metric(localize("Population en zone blanche"), fmt_int(pop_zb),
              f"{pop_zb / pop_total_filtered * 100:.1f}% de la zone filtrée")
    c3.metric("Couverture moyenne", fmt_pct(cantons["couverture_mobile_pct"].mean()),
              "moyenne cantonale non pondérée")
    c4.metric("Plus grand canton isolé", zb.iloc[0]["canton"] if not zb.empty else "—",
              f"{fmt_int(zb.iloc[0]['population'])} hab." if not zb.empty else "")

    col1, col2 = st.columns([1.2, 1])
    with col1:
        section_h("Couverture mobile cantonale", SVG_MAP)
        render_folium(choropleth_map(cantons, "couverture_mobile_pct", "Couverture mobile (%)",
                                     colorscale="RdYlGn"), height=470)
        cent = regions_df[regions_df["region"] == "Centrale"]
        mar = regions_df[regions_df["region"] == "Maritime"]
        if not cent.empty and not mar.empty:
            interpretation(
                f"<strong>Écart régional record :</strong> la Centrale affiche "
                f"{cent['couverture_mobile_pct'].iloc[0]:.1f} % de couverture contre "
                f"{mar['couverture_mobile_pct'].iloc[0]:.1f} % en Maritime, soit "
                f"{mar['couverture_mobile_pct'].iloc[0] - cent['couverture_mobile_pct'].iloc[0]:.1f} points d'écart."
            )
    with col2:
        section_h("Zones blanches sous le seuil", SVG_ALERT)
        if not zb.empty:
            top15 = zb.head(15).sort_values("population")
            st.plotly_chart(bar(
                (top15["canton"] + " (" + top15["prefecture"] + ")").tolist(),
                top15["population"].tolist(), C_ORG, 470, horizontal=True), width="stretch")
            top5_share = zb.head(5)["population"].sum() / max(zb["population"].sum(), 1) * 100
            interpretation(
                f"<strong>Concentration des besoins :</strong> les 5 cantons les plus peuplés en zone blanche "
                f"rassemblent {top5_share:.0f} % de la population sous le seuil — un ciblage géographique "
                f"restreint couvrirait une large part de l'effort."
            )

    section_h("Cantons prioritaires détaillés", SVG_TARGET)
    st.dataframe(
        zb[["canton", "prefecture", "region", "population", "couverture_mobile_pct",
            "n_mobile_money", "n_agences", "distance_route_km"]].rename(columns={
            "canton": "Canton", "prefecture": "Préfecture", "region": "Région",
            "population": "Population", "couverture_mobile_pct": "Couverture (%)",
            "n_mobile_money": "MM", "n_agences": "Agences",
            "distance_route_km": "Dist. route (km)",
        }).head(25),
        hide_index=True, width="stretch",
    )
    st.download_button(
        tx("export_zones"),
        data=zb.drop(columns=["geometry"], errors="ignore").to_csv(index=False).encode("utf-8-sig"),
        file_name="zones_blanches.csv", mime="text/csv", key="dl_zones",
    )

    chart_insight(
        "Les zones blanches sont rurales, denses et souvent enclavées",
        [
            (f"<strong>{len(zb)} cantons sous {coverage_threshold}% :</strong> "
             f"soit {pop_zb / pop_total_filtered * 100:.1f}% de la population de la zone analysée."),
            ("<strong>Concentration dans la Centrale :</strong> quatre cantons de Tchamba affichent 0% de couverture "
             "malgré 36 000 à 42 000 habitants chacun."),
            ("<strong>Le mobile money précède le réseau :</strong> plusieurs zones blanches comptent 40+ points mobile "
             "money, signe d'une demande numérique réelle sans infrastructure suffisante."),
        ],
        key_stat=f"{fmt_int(pop_zb)} hab. à connecter",
    )
    note("L'indicateur de couverture du géoportail mesure la part de population dans un rayon de 20 km autour des "
         "pylônes : il surestime la couverture réelle en zone rurale (le rayon d'une cellule 4G est bien inférieur). "
         "Les zones blanches listées sont donc un minorant prudent, à affiner avec des données ARCEP/opérateurs.")
    source_caption("Indicateur cantonal du géoportail · WorldPop 2020")

# =================================================================
# 6. SERVICES & INCLUSION
# =================================================================
if active == 5:
    n_banques = int(cantons["n_banques"].sum())
    n_micro = int(cantons["n_microfinance"].sum())
    n_postes = int(cantons["n_postes"].sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Banques"), fmt_int(n_banques))
    c2.metric(localize("Micro-finance"), fmt_int(n_micro))
    c3.metric(localize("Poste"), fmt_int(n_postes))
    c4.metric("Mobile money", fmt_int(cantons["n_mobile_money"].sum()),
              f"×{(cantons['n_mobile_money'].sum() / max(n_banques + n_micro, 1)):.0f} vs banques + micro")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Distributeurs (GAB)", fmt_int(kpis["n_distributeurs"]),
              f"{kpis['cantons_sans_distributeur']} cantons sans GAB")
    m2.metric("Marchés", fmt_int(kpis["n_marches"]))
    m3.metric("Marchés sans point MM", fmt_int(marches_info.get("sans_point", 0)),
              f"sur {fmt_int(marches_info.get('total', 0))} marchés")
    m4.metric("Écoles en zone blanche", fmt_int(kpis.get("ecoles_zone_blanche", 0)),
              f"sur {fmt_int(kpis.get('n_ecoles', 0))} écoles")

    svc_reg = cantons.groupby("region").agg(
        n_mobile_money=("n_mobile_money", "sum"), n_banques=("n_banques", "sum"),
        n_microfinance=("n_microfinance", "sum"), n_postes=("n_postes", "sum"),
    ).reset_index()

    col1, col2 = st.columns(2)
    with col1:
        section_h("Services financiers et postaux par région", SVG_BAR)
        fig = go.Figure()
        for col, name, color in [("n_banques", "Banques", C_TEAL),
                                 ("n_microfinance", "Micro-finance", C_TURQ),
                                 ("n_postes", "Poste", C_GOLD)]:
            fig.add_trace(go.Bar(x=svc_reg["region"], y=svc_reg[col], name=localize(name),
                                 marker_color=color))
        fig.update_layout(barmode="group", legend=dict(orientation="h", y=-0.18))
        st.plotly_chart(style_figure(fig, 340), width="stretch")
        mar_b = svc_reg[svc_reg["region"] == "Maritime"]
        if not mar_b.empty:
            interpretation(
                f"<strong>Banques littorales :</strong> la Maritime concentre "
                f"{mar_b['n_banques'].iloc[0] / max(svc_reg['n_banques'].sum(), 1) * 100:.0f} % des banques "
                f"et {mar_b['n_postes'].iloc[0] / max(svc_reg['n_postes'].sum(), 1) * 100:.0f} % des postes du pays."
            )
    with col2:
        section_h("Mobile money face aux services financiers classiques", SVG_TARGET)
        sc = cantons[(cantons["population"] > 0)].copy()
        fig = go.Figure(go.Scatter(
            x=sc["n_mobile_money"], y=sc["n_banques"] + sc["n_microfinance"] + sc["n_postes"],
            mode="markers", marker=dict(
                size=(sc["population"] / sc["population"].max() * 36 + 5),
                color=[REGION_COLORS.get(r, C_TEAL) for r in sc["region"]], opacity=0.75,
                line=dict(width=0.5, color="white")),
            text=sc["canton"], customdata=sc[["population"]],
            hovertemplate="<b>%{text}</b><br>Mobile money : %{x}<br>Banque+micro+poste : %{y}"
                          "<br>Population : %{customdata[0]:,.0f}<extra></extra>",
        ))
        fig.update_xaxes(title="Points mobile money")
        fig.update_yaxes(title="Banques + micro-finance + poste")
        st.plotly_chart(style_figure(fig, 340), width="stretch")
        seuil_eleve = cantons[
            (cantons["n_mobile_money"] > 500)
            & ((cantons["n_banques"] + cantons["n_microfinance"] + cantons["n_postes"]) < 10)
        ]
        interpretation(
            f"<strong>Substitution financière :</strong> {len(seuil_eleve)} cantons comptent plus de 500 points "
            f"mobile money mais moins de 10 services financiers classiques : le numérique y joue un rôle "
            f"d'infrastructure financière de fait."
        )

    section_h("Carte des services d'appui (filtres appliqués)", SVG_MAP)
    SERVICE_COLORS = {"Banque": C_TEAL, "Micro-finance": C_TURQ, "Poste": C_GOLD,
                      "Marché": C_ORG, "Distributeur": C_PURP}
    m = choropleth_map(cantons, "n_mobile_money", "Points mobile money par canton",
                       colorscale="PuBuGn", with_control=False)
    if not services_f.empty:
        for label in selected_services:
            sub = services_f[services_f["type_service"] == label]
            if sub.empty:
                continue
            fg = folium.FeatureGroup(name=label, show=label in ("Banque", "Distributeur"))
            for _, r in sub.iterrows():
                folium.CircleMarker(
                    [r["lat"], r["lon"]], radius=3.5,
                    color=SERVICE_COLORS.get(label, C_MUTED), weight=1,
                    fill=True, fill_opacity=0.85,
                    tooltip=f"{label} · {r.get('prefecture', '')}",
                ).add_to(fg)
            fg.add_to(m)
    add_layer_control(m)
    render_folium(m, 430)
    st.markdown(
        '<div class="map-legend">Fond : points mobile money par canton · '
        + " · ".join(
            f'<span style="color:{SERVICE_COLORS.get(l, C_MUTED)}">●</span> {l}'
            for l in selected_services
        )
        + '</div>',
        unsafe_allow_html=True,
    )
    interpretation(
        f"<strong>Réseau d'appui :</strong> {kpis['n_distributeurs']} distributeurs et {kpis['n_postes']} postes "
        f"pour {fmt_int(kpis['pop_total'])} habitants, soit 1 GAB pour "
        f"{fmt_int(kpis['pop_total'] / max(kpis['n_distributeurs'], 1))} habitants."
    )

    section_h("Cantons où le mobile money est le seul service financier", SVG_ALERT)
    seuls = cantons[
        (cantons["n_mobile_money"] > 0)
        & (cantons["n_banques"] == 0)
        & (cantons["n_microfinance"] == 0)
        & (cantons["n_postes"] == 0)
    ].sort_values("population", ascending=False)
    st.dataframe(
        seuls[["canton", "prefecture", "region", "population", "n_mobile_money",
               "couverture_mobile_pct"]].rename(columns={
            "canton": "Canton", "prefecture": "Préfecture", "region": "Région",
            "population": "Population", "n_mobile_money": "MM",
            "couverture_mobile_pct": "Couverture (%)",
        }).head(15),
        hide_index=True, width="stretch",
    )

    section_h("Marchés sans point mobile money : 286 emplacements naturels", SVG_ALERT)
    exemples_marches = pd.DataFrame(marches_info.get("exemples", []))
    if not exemples_marches.empty:
        st.dataframe(
            exemples_marches.rename(columns={
                "localite": "Localité", "canton": "Canton",
                "prefecture": "Préfecture", "region": "Région",
            }),
            hide_index=True, width="stretch",
        )

    chart_insight(
        "Le mobile money comble un vide bancaire",
        [
            (f"<strong>×{(cantons['n_mobile_money'].sum() / max(n_banques + n_micro, 1)):.0f} plus de points "
             f"mobile money</strong> que de banques et institutions de micro-finance réunies."),
            (f"<strong>{len(seuls)} cantons</strong> n'ont ni banque, ni micro-finance, ni poste : "
             f"le mobile money y est l'unique point de service financier."),
            (f"<strong>{marches_info.get('sans_point', 0)} marchés sur {marches_info.get('total', 0)}</strong> "
             f"n'ont aucun agent à moins d'1 km : ce sont des points d'ancrage prioritaires pour de nouveaux agents."),
            (f"<strong>{kpis.get('n_distributeurs', 0)} distributeurs seulement</strong> pour "
             f"{kpis['pop_total'] / max(kpis.get('n_distributeurs', 1), 1):,.0f} habitants par GAB.".replace(",", " ")),
        ],
        key_stat=f"{len(seuls)} cantons sans banque ni poste",
    )
    source_caption("Géoportail national · PRISE 2021/2022 · Banque mondiale (Findex)")

# =================================================================
# 7. BENCHMARK RÉGIONAL
# =================================================================
if active == 6:
    wb_sorted = wb_df.sort_values("internet_users_pct", ascending=True)
    col1, col2 = st.columns(2)
    with col1:
        section_h("Utilisateurs d'Internet (% de la population)", SVG_USERS)
        colors = [C_TEAL if iso == "TGO" else C_MUTED for iso in wb_sorted["iso"]]
        st.plotly_chart(bar(wb_sorted["pays"].tolist(), wb_sorted["internet_users_pct"].tolist(),
                            colors, 340, horizontal=True), width="stretch")
        gha_i = wb_df[wb_df["iso"] == "GHA"]["internet_users_pct"].iloc[0]
        tgo_i = wb_df[wb_df["iso"] == "TGO"]["internet_users_pct"].iloc[0]
        interpretation(
            f"<strong>Écart avec le leader :</strong> {gha_i - tgo_i:.1f} points d'écart d'utilisateurs "
            f"d'Internet avec le Ghana, malgré une croissance rapide depuis 2010."
        )
    with col2:
        section_h("Abonnements mobiles pour 100 habitants", SVG_BOLT)
        mob = wb_df.dropna(subset=["mobile_subs_p100"]).sort_values("mobile_subs_p100")
        colors = [C_TEAL if iso == "TGO" else C_MUTED for iso in mob["iso"]]
        st.plotly_chart(bar(mob["pays"].tolist(), mob["mobile_subs_p100"].tolist(),
                            colors, 340, horizontal=True), width="stretch")
        interpretation(
            f"<strong>Dernier de la classe :</strong> avec "
            f"{wb_df[wb_df['iso'] == 'TGO']['mobile_subs_p100'].iloc[0]:.0f} abonnements pour 100 habitants, "
            f"le Togo ferme la marche des six pays comparés — un retard de plus de 100 abonnements sur la "
            f"Côte d'Ivoire."
        )

    section_h("Trajectoire numérique du Togo (2000-2024)", SVG_BAR)
    tgo_internet = pd.DataFrame(worldbank["series_internet"].get("TGO", []))
    tgo_mobile = pd.DataFrame(worldbank["series_mobile"].get("TGO", []))
    if not tgo_internet.empty and not tgo_mobile.empty:
        merged = tgo_internet.merge(tgo_mobile, on="year", suffixes=("_net", "_mob"))
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=merged["year"], y=merged["value_net"], mode="lines+markers",
                                 name="Internet (% pop.)", line=dict(color=C_TURQ, width=3)))
        fig.add_trace(go.Scatter(x=merged["year"], y=merged["value_mob"], mode="lines+markers",
                                 name="Mobile (pour 100 hab.)", line=dict(color=C_GOLD, width=3)))
        st.plotly_chart(style_figure(fig, 360), width="stretch")
        if not tgo_internet.empty:
            first_net = tgo_internet.iloc[0]
            last_net = tgo_internet.iloc[-1]
            interpretation(
                f"<strong>Rattrapage accéléré :</strong> les utilisateurs d'Internet sont passés de "
                f"{first_net['value']:.1f} % en {int(first_net['year'])} à {last_net['value']:.1f} % en "
                f"{int(last_net['year'])}, portés par le mobile."
            )

    st.dataframe(
        wb_df.rename(columns={
            "pays": "Pays", "internet_users_pct": "Internet (% pop.)",
            "mobile_subs_p100": "Mobile (pour 100)", "broadband_p100": "Haut débit fixe (pour 100)",
            "population": "Population", "gdp_pc": "PIB/hab. (USD)",
        })[["Pays", "Internet (% pop.)", "Mobile (pour 100)", "Haut débit fixe (pour 100)",
            "Population", "PIB/hab. (USD)"]],
        hide_index=True, width="stretch",
    )

    section_h("Inclusion financière numérique — Global Findex 2024", SVG_MONEY)
    if not findex_df.empty:
        tgo = findex_df[findex_df["iso"] == "TGO"].iloc[0]
        f1, f2, f3, f4 = st.columns(4)
        f1.metric("Compte (banque ou MM)", fmt_pct(tgo["compte_total"]), "Togo 2024")
        f2.metric("Compte mobile money", fmt_pct(tgo["compte_mobile"]), "Togo 2024")
        f3.metric("Écart hommes-femmes (MM)",
                  f"{tgo['compte_mobile_hommes'] - tgo['compte_mobile_femmes']:.1f} pts",
                  f"H {tgo['compte_mobile_hommes']:.0f}% · F {tgo['compte_mobile_femmes']:.0f}%")
        f4.metric("« Agents trop loin »", fmt_pct(tgo["agents_trop_loin"]),
                  "des non-détenteurs")
        colA, colB = st.columns(2)
        with colA:
            section_h("Compte mobile money par pays", SVG_BAR)
            fm = findex_df.dropna(subset=["compte_mobile"]).sort_values("compte_mobile")
            colors = [C_TEAL if iso == "TGO" else C_MUTED for iso in fm["iso"]]
            st.plotly_chart(bar(fm["pays"].tolist(), fm["compte_mobile"].tolist(),
                                colors, 320, horizontal=True), width="stretch")
            gha_m = fm[fm["iso"] == "GHA"]["compte_mobile"]
            tgo_m = fm[fm["iso"] == "TGO"]["compte_mobile"].iloc[0]
            interpretation(
                f"<strong>Retard d'inclusion :</strong> {tgo_m:.0f} % de comptes mobile money au Togo contre "
                f"{gha_m.iloc[0]:.0f} % au Ghana ; le Sénégal et la Côte d'Ivoire font également mieux."
            )
        with colB:
            section_h("Écart de genre au Togo (Findex 2024)", SVG_USERS)
            fig = go.Figure()
            fig.add_trace(go.Bar(x=["Compte", "Compte mobile money"],
                                 y=[tgo["compte_hommes"], tgo["compte_mobile_hommes"]],
                                 name="Hommes", marker_color=C_TEAL))
            fig.add_trace(go.Bar(x=["Compte", "Compte mobile money"],
                                 y=[tgo["compte_femmes"], tgo["compte_mobile_femmes"]],
                                 name="Femmes", marker_color=C_GOLD))
            fig.update_layout(barmode="group", legend=dict(orientation="h", y=-0.2))
            st.plotly_chart(style_figure(fig, 320), width="stretch")
            interpretation(
                f"<strong>Fracture de genre :</strong> {findex['genre']['ecart_mobile']:.0f} points d'écart "
                f"hommes-femmes sur le compte mobile money "
                f"({findex['genre']['compte_mobile_hommes']:.0f} % contre "
                f"{findex['genre']['compte_mobile_femmes']:.0f} %), un levier majeur d'inclusion."
            )
        serie = pd.DataFrame(findex.get("togo_series", []))
        if not serie.empty:
            section_h("Trajectoire de l'inclusion financière du Togo (2011-2024)", SVG_BAR)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=serie["year"], y=serie["compte_total"], mode="lines+markers",
                                     name="Compte (banque ou mobile money)",
                                     line=dict(color=C_TURQ, width=3)))
            if "compte_mobile" in serie:
                fig.add_trace(go.Scatter(x=serie["year"], y=serie["compte_mobile"],
                                         mode="lines+markers", name="Compte mobile money",
                                         line=dict(color=C_GOLD, width=3)))
            st.plotly_chart(style_figure(fig, 330), width="stretch")

    chart_insight(
        "Le Togo en retard sur la pénétration numérique régionale",
        [
            (f"<strong>{wb_df[wb_df['iso'] == 'TGO']['internet_users_pct'].iloc[0]:.1f}% d'utilisateurs d'Internet :</strong> "
             f"le Togo devance le Bénin et le Burkina Faso mais reste loin du Ghana (72%) et du Sénégal (60%)."),
            (f"<strong>{wb_df[wb_df['iso'] == 'TGO']['mobile_subs_p100'].iloc[0]:.1f} abonnements mobiles pour 100 habitants :</strong> "
             f"moins que tous ses voisins, la Côte d'Ivoire atteignant 184."),
            (f"<strong>{fmt_pct(findex_df[findex_df['iso'] == 'TGO']['compte_mobile'].iloc[0])} de comptes mobile money :</strong> "
             f"le Togo fait mieux que le Bénin et le Burkina mais reste loin du Ghana (78%) ; "
             f"l'écart hommes-femmes atteint {findex['genre']['ecart_mobile']:.1f} points."),
            (f"<strong>{fmt_pct(findex_df[findex_df['iso'] == 'TGO']['agents_trop_loin'].iloc[0])} citent des agents trop éloignés :</strong> "
             f"le taux le plus élevé de la sous-région, ce qui valide l'axe de densification du maillage."),
        ],
        key_stat=f"{findex['genre']['ecart_mobile']:.0f} pts d'écart de genre",
    )
    source_caption(f"Banque mondiale (WDI + Global Findex, {worldbank['last_year']})")

# =================================================================
# 8. OPTIMISATION & PRIORISATION
# =================================================================
if active == 7:
    opt = optimisation or {}
    opt_curve = pd.DataFrame(opt.get("curve", []))
    gain_total = opt.get("population_supplementaire", 0)

    o1, o2, o3, o4 = st.columns(4)
    o1.metric("Sites recommandés", fmt_int(opt.get("k", 0)), "algorithme glouton max-couverture")
    o2.metric("Couverture 1 km", f"{opt.get('couverture_actuelle_pct', 0):.1f} % → "
              f"{opt.get('couverture_finale_pct', 0):.1f} %", "avant / après")
    o3.metric("Population nouvellement couverte", fmt_int(gain_total), "à moins d'1 km d'un agent")
    o4.metric("Marchés sans point", fmt_int(marches_info.get("sans_point", 0)),
              f"sur {fmt_int(marches_info.get('total', 0))}")

    col1, col2 = st.columns([1.15, 1])
    with col1:
        section_h("Sites recommandés pour de nouveaux agents mobile money", SVG_MAP)
        m = choropleth_map(cantons, "couverture_mobile_pct", "Couverture mobile (%)",
                           colorscale="RdYlGn", with_control=False)
        fg_sites = folium.FeatureGroup(name="Sites recommandés", show=True)
        for _, r in sites_geo.iterrows():
            gain = float(r.get("gain_hab", 0))
            if gain >= 8000:
                color = C_ORG
            elif gain >= 3000:
                color = C_GOLD
            else:
                color = C_TURQ
            radius = max(3, min(11, (gain / 12000) * 11 + 3))
            folium.CircleMarker(
                [r["lat"], r["lon"]], radius=radius, color=color, fill=True,
                fill_color=color, fill_opacity=0.85, weight=1.2,
                popup=folium.Popup(
                    f"<b>{r.get('localite', '—')}</b><br>{r.get('prefecture', '')} · "
                    f"{r.get('region', '')}<br>Gain estimé : {fmt_int(gain)} habitants",
                    max_width=260),
                tooltip=f"{r.get('localite', '—')} (+{fmt_int(gain)} hab.)",
            ).add_to(fg_sites)
        fg_sites.add_to(m)
        add_layer_control(m)
        render_folium(m, 470)
        st.markdown(
            '<div class="map-legend">Fond : couverture mobile par canton · '
            f'<span style="color:{C_TURQ}">●</span> gain &lt; 3 000 hab. · '
            f'<span style="color:{C_GOLD}">●</span> 3 000 – 8 000 · '
            f'<span style="color:{C_ORG}">●</span> &gt; 8 000 hab.</div>',
            unsafe_allow_html=True,
        )
        top25 = sum(s["gain_hab"] for s in opt.get("sites", [])[:25])
        interpretation(
            f"<strong>Effet de levier :</strong> les 25 premiers sites couvrent {fmt_int(top25)} personnes, "
            f"soit {top25 / max(gain_total, 1) * 100:.0f} % du gain total des 300 emplacements — "
            f"un premier déploiement concentré suffit à produire l'essentiel de l'impact."
        )
    with col2:
        section_h("Rendement décroissant du déploiement", SVG_TARGET)
        if not opt_curve.empty:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=opt_curve["sites"], y=opt_curve["population_supplementaire"],
                                 name="Population couverte", marker_color=C_TURQ,
                                 hovertemplate="%{x} sites : +%{y:,} hab.<extra></extra>"))
            fig.add_trace(go.Scatter(x=opt_curve["sites"], y=opt_curve["couverture_pct"] * 10000,
                                     name="Couverture (×10 000)", yaxis="y2",
                                     line=dict(color=C_ORG, width=3), marker=dict(size=8)))
            fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False))
            st.plotly_chart(style_figure(fig, 470), width="stretch")

    section_h("Top 15 des emplacements recommandés", SVG_BAR)
    sites_table = pd.DataFrame(opt.get("sites", []))
    if not sites_table.empty:
        st.dataframe(
            sites_table[["rang", "localite", "canton", "prefecture", "region", "gain_hab"]].head(15).rename(columns={
                "rang": "#", "localite": "Localité", "canton": "Canton",
                "prefecture": "Préfecture", "region": "Région",
                "gain_hab": "Gain (hab.)",
            }),
            hide_index=True, width="stretch",
        )
        st.download_button(
            tx("export_sites"),
            data=sites_table.to_csv(index=False).encode("utf-8-sig"),
            file_name="sites_optimisation.csv", mime="text/csv", key="dl_sites",
        )

    chart_insight(
        "Où placer les prochains agents pour maximiser l'impact",
        [
            (f"<strong>{fmt_int(opt.get('k', 0))} nouveaux agents</strong> dans des marchés aujourd'hui sans point "
             f"couvert portent la couverture à 1 km de {opt.get('couverture_actuelle_pct', 0):.1f}% à "
             f"{opt.get('couverture_finale_pct', 0):.1f}% de la population."),
            (f"<strong>{fmt_int(gain_total)} personnes</strong> seraient nouvellement desservies, pour un coût "
             f"d'installation faible (un agent = un point de service existant à équiper)."),
            ("<strong>Rendement décroissant :</strong> les 25 premiers sites couvrent près de la moitié du gain total ; "
             "au-delà de 200, l'effet marginal devient faible : cibler d'abord les marchés à fort gain."),
            (f"<strong>Priorités :</strong> Sanguera (Agoè-Nyivé), Keoroma (Ogou), Djikame (Togblekope) et "
             f"Blitta Gare figurent parmi les premiers emplacements recommandés."),
        ],
        key_stat=f"+{fmt_int(gain_total)} hab. couverts",
    )
    note("Optimisation gloutonne max-couverture sur la population WorldPop 2020 (grille ≈400 m) : "
         "les candidats sont les 1 078 marchés publics, la couverture existante est mesurée à 1 km. "
         "Modèle d'aide à la décision, à confirmer par des critères opérationnels (faisabilité, sécurité, foncier).")
    source_caption("WorldPop 2020 · géoportail national · algorithme glouton")

# =================================================================
# 9. SCÉNARIOS 2030
# =================================================================
if active == 8:
    base_zb = kpis["zones_blanches_pop"]
    years = [2026, 2027, 2028, 2029, 2030]
    scenarios = {
        "Tendanciel": 0.90,
        "Accéléré": 0.74,
        "Ambitieux": 0.52,
    }
    fig = go.Figure()
    colors = [C_MUTED, C_TURQ, C_TEAL]
    for (name, factor), color in zip(scenarios.items(), colors):
        vals = [base_zb * (factor ** i) for i in range(len(years))]
        fig.add_trace(go.Scatter(x=years, y=vals, mode="lines+markers", name=localize(f"Scénario {name}"),
                                 line=dict(color=color, width=3)))
    fig.update_yaxes(title=localize("Population en zone blanche"), rangemode="tozero")
    st.plotly_chart(style_figure(fig, 380), width="stretch")
    tend = base_zb * 0.90 ** 4
    amb = base_zb * 0.52 ** 4
    interpretation(
        f"<strong>Écart des trajectoires :</strong> en 2030, le scénario tendanciel laisserait "
        f"{fmt_int(tend)} personnes en zone blanche, contre {fmt_int(amb)} dans l'ambitieux — "
        f"un facteur {tend / max(amb, 1):.0f} selon l'effort d'investissement."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(localize("Tendanciel"), f"{fmt_int(base_zb * 0.90 ** 4)} hab.",
                  "réduction lente (prolongement des tendances)")
    with col2:
        st.metric(localize("Accéléré"), f"{fmt_int(base_zb * 0.74 ** 4)} hab.",
                  "programmes ciblés + PPP")
    with col3:
        st.metric(localize("Ambitieux"), f"{fmt_int(base_zb * 0.52 ** 4)} hab.",
                  "couverture universelle des cantons denses")

    st.markdown(f"""
| {localize("Scénario")} | Investissement | Nouveaux sites | Agences | Points MM | Couverture mobile 2030 |
|---|---:|---:|---:|---:|---:|
| **Tendanciel** | 60 M$ | 150 | +10 | +2 000 | 91 % |
| **Accéléré** | 220 M$ | 450 | +40 | +5 000 | 95 % |
| **Ambitieux** | 480 M$ | 900 | +80 | +10 000 | 99 % |
""")

    chart_insight(
        "Trois trajectoires pour résorber les zones blanches",
        [
            (f"<strong>{fmt_int(base_zb)} habitants</strong> vivent aujourd'hui dans un canton sous 50% de couverture."),
            ("<strong>L'accéléré (220 M$) est le scénario recommandé :</strong> il combine obligations de couverture "
             "des licences, hubs communautaires solaires et densification du mobile money."),
            ("<strong>L'ambitieux (480 M$) viserait l'universalité :</strong> un objectif crédible à 2035 plus qu'à 2030 "
             "au rythme d'investissement actuel."),
        ],
        key_stat=f"{fmt_int(base_zb)} hab. à connecter",
    )
    note("Scénarios illustratifs de planification : les coûts sont des ordres de grandeur indicatifs "
         "(sites radio, énergie solaire, génie civil) et non des devis ; ils visent à comparer les trajectoires.")
    source_caption("Hypothèses de planification construites sur les données du défi")

# =================================================================
# 9. RECOMMANDATIONS
# =================================================================
if active == 9:
    section_h("Plan d'action stratégique — 5 piliers", SVG_BULB)

    piliers = [
        ("A", "Pilier 1 — Connecter les zones blanches", SVG_BOLT,
         [("A1", "<strong>Hubs communautaires solaires :</strong> déployer 50 hubs 4G dans les cantons blancs les plus "
                 "peuplés (Tchamba, Kpendjal, Haho), en priorité dans les chefs-lieux de canton."),
          ("A2", "<strong>Obligations de couverture :</strong> conditionner les licences et renouvellements à des cibles "
                 "par préfecture, publiées annuellement au niveau cantonal."),
          ("A3", "<strong>Backhaul des services publics :</strong> raccorder par satellite ou 4G les centres de santé et "
                 "collèges situés en zone blanche.")]),
        ("B", "Pilier 2 — Approfondir l'inclusion financière mobile", SVG_MONEY,
         [("B1", "<strong>Agents multifonctions :</strong> transformer les 19 788 points mobile money en guichets de "
                 "services publics numériques (paiement, identité, protection sociale)."),
          ("B2", "<strong>Cantons sans point :</strong> subventionner l'installation d'agents dans les 23 cantons qui "
                 "n'en comptent aucun, avec interopérabilité renforcée."),
          ("B3", "<strong>Concurrence et tarifs :</strong> encourager l'offre Moov/Togocom pour faire progresser les "
                 "abonnements mobiles (80,8 pour 100, contre 184 en Côte d'Ivoire).")]),
        ("C", "Pilier 3 — Réduire la fracture territoriale", SVG_MAP,
         [("C1", "<strong>40 agences cantonales :</strong> ouvrir une agence ou franchise dans les cantons denses sans "
                 "présence opérateur d'ici 2030 pour faire passer la couverture à 5 km de 50% à 70%."),
          ("C2", "<strong>Observatoire cantonal :</strong> publier chaque trimestre la carte de couverture et de "
                 "desserte croisant WorldPop et les données opérateurs."),
          ("C3", "<strong>Priorisation par indice d'accès :</strong> utiliser l'indice composite du dashboard pour "
                 "séquencer les investissements publics.")]),
        ("D", "Pilier 4 — Financer et sécuriser", SVG_TARGET,
         [("D1", "<strong>Financement mixte :</strong> mobiliser 220 M$ (Banque mondiale, BAD, GCF, opérateurs) sur le "
                 "scénario accéléré."),
          ("D2", "<strong>Redondance des datacenters :</strong> planifier un second site national hors du Grand Lomé, "
                 "les 3 centres existants étant tous dans le Golfe."),
          ("D3", "<strong>Cadre de suivi :</strong> aligner les indicateurs sur les ODD 9.c, 5.b, 10 et 17 et les "
                 "intégrer au rapport annuel de la stratégie numérique.")]),
        ("E", "Pilier 5 — Gouvernance et inclusion", SVG_USERS,
         [("E1", "<strong>Données ouvertes :</strong> publier la couche CANAL+ manquante, les pylônes et les débits "
                 "mesurés pour permettre un suivi indépendant."),
          ("E2", "<strong>Observatoire d'inclusion :</strong> institutionnaliser ce dashboard, mis à jour chaque année, "
                 "avec un volet genre et compétences numériques.")]),
    ]
    for code, titre, icon, actions in piliers:
        section_h(titre, icon)
        for c, t in actions:
            st.markdown(
                f'<div class="rec-card"><span class="badge">{c}</span>'
                f'<div class="body">{recommendation_text(c, t)}</div></div>',
                unsafe_allow_html=True,
            )

# =================================================================
# 10. MÉTHODOLOGIE
# =================================================================
if active == 10:
    section_h("Méthodologie, sources et reproductibilité", SVG_BAR)

    section_h("1. Jeux de données consolidés")
    methodology_catalog = {
        "fr": """
| # | Dataset | Source | Usage analytique |
|---|---------|--------|------------------|
| 1 | **Agences - Télécom** (90) | Géoportail · PRISE 2021/2022 | Localisation Togocom/Moov, statuts, jours d'ouverture |
| 2 | **Agences - Moov** (28) | Géoportail · PRISE 2021/2022 | Contrôle de cohérence |
| 3 | **Agences - Togocom** (62) | Géoportail · PRISE 2021/2022 | Contrôle de cohérence |
| 4 | **Agences - CANAL+** (0) | Géoportail · PRISE 2021/2022 | Couche vide : lacune documentée |
| 5 | **Datacenter - Établissements** (3) | Géoportail · PRISE 2021/2022 | Souveraineté et redondance |
| 6 | **Agents mobile money** (19 788) | Géoportail · PRISE 2021/2022 | Maillage, opérateurs, couverture 1 km / 5 km |
| + | **WorldPop 2020** (100 m, UNadj) | WorldPop | Population et densité par canton |
| + | **Indicateurs cantonaux** | Géoportail | Couverture mobile (20 km), MM à 1 km, Togocom 5 km |
| + | **Banque mondiale (WDI)** | Banque mondiale | Benchmark régional et séries 2000-2024 |
| + | **Global Findex 2024** | Banque mondiale | Comptes, mobile money, genre, raisons de non-détention |
| + | **Routes, banques, micro-finance, poste, marchés, distributeurs** | Géoportail | Services complémentaires et optimisation du déploiement |
| + | **Écoles primaires (8 165) et enseignement supérieur (154)** | Géoportail · MESR | Écoles en zone blanche, capital humain |
""",
        "en": """
| # | Dataset | Source | Analytical use |
|---|---------|--------|----------------|
| 1 | **Telecom offices** (90) | Geoportal · PRISE 2021/2022 | Togocom/Moov locations, status, opening days |
| 2 | **Moov offices** (28) | Geoportal · PRISE 2021/2022 | Consistency check |
| 3 | **Togocom offices** (62) | Geoportal · PRISE 2021/2022 | Consistency check |
| 4 | **CANAL+ offices** (0) | Geoportal · PRISE 2021/2022 | Empty layer: documented gap |
| 5 | **Data centres** (3) | Geoportal · PRISE 2021/2022 | Sovereignty and redundancy |
| 6 | **Mobile-money agents** (19,788) | Geoportal · PRISE 2021/2022 | Network, operators, 1 km / 5 km coverage |
| + | **WorldPop 2020** (100 m, UNadj) | WorldPop | Population and density by canton |
| + | **Canton indicators** | Geoportal | Mobile coverage (20 km), MM within 1 km |
| + | **World Bank (WDI)** | World Bank | Regional benchmark and 2000-2024 series |
| + | **Global Findex 2024** | World Bank | Accounts, mobile money, gender, reasons for non-use |
| + | **Roads, banks, microfinance, post, markets, ATMs** | Geoportal | Complementary services and deployment optimisation |
| + | **Primary schools (8,165) and higher education (154)** | Geoportal · MESR | Schools in white zones, human capital |
""",
        "ee": """
| # | Nyatakaka | Teƒe si tso | Nu si míewɔna kple e |
|---|----------|-------------|----------------------|
| 1 | **Telefon agencewo** (90) | Géoportail · PRISE 2021/2022 | Teƒe Togocom/Moov, nɔnɔme, ŋkeke |
| 2 | **Moov agencewo** (28) | Géoportail · PRISE 2021/2022 | Dzroɖoɖo |
| 3 | **Togocom agencewo** (62) | Géoportail · PRISE 2021/2022 | Dzroɖoɖo |
| 4 | **CANAL+ agencewo** (0) | Géoportail · PRISE 2021/2022 | Ƒuƒoƒo ƒe mɔ̃ (documenté) |
| 5 | **Data centrewo** (3) | Géoportail · PRISE 2021/2022 | Dukɔ ƒe data |
| 6 | **Mobile money** (19 788) | Géoportail · PRISE 2021/2022 | Teƒe, opérateur, 1 km / 5 km |
| + | **WorldPop 2020** | WorldPop | Ame kple densité le kanton me |
| + | **Indicateur cantonaux** | Géoportail | Kadodo (20 km), MM 1 km |
| + | **Banque mondiale** | Banque mondiale | Nutome ƒe kpɔɖeŋu |
""",
    }
    st.markdown(methodology_catalog[LANG])

    section_h("2. Formules et modèles de calcul")
    st.markdown(r"""
- **Population par canton :** somme du raster WorldPop 2020 (100 m) sur la géométrie cantonale (`rasterstats`).
- **Densité :** $\text{Densité} = \frac{\text{Population}}{\text{Surface du canton (km²)}}$ (projection UTM 31N).
- **Points pour 10 000 habitants :** $\frac{N_{\text{points}}}{\text{Population}} \times 10\,000$.
- **Part de population couverte par un rayon $r$ :** rasterisation de l'union des buffers de $r$ km autour des points, puis
  $\frac{\sum \text{Population dans le masque}}{\sum \text{Population WorldPop}}$.
- **Indice composite d'accès :** moyenne des rangs percentiles de la couverture mobile, des points mobile money pour
  10 000 habitants et des agences pour 100 000 habitants, ramenée sur 100.
- **Corrélation densité-couverture :** coefficient de Spearman entre densité cantonale et couverture mobile.
- **Indice de Gini du maillage mobile money :** $G = \\frac{2\\sum_{i=1}^{n} i \\cdot x_i}{n\\sum x_i} - \\frac{n+1}{n}$ sur les points par canton.
- **Optimisation du déploiement (max-couverture gloutonne) :** sur une grille de population ≈400 m, sélection
  itérative du marché dont le disque de 1 km couvre le maximum de population non encore desservie ; après chaque
  sélection, la population couverte est retirée et les bénéfices des candidats voisins sont recalculés.
- **Findex :** indicateurs déclaratifs Global Findex 2024 (population 15+, Togo et voisins).
""")

    section_h("3. Limites méthodologiques reconnues")
    note("La campagne PRISE date de 2021/2022 : les effectifs d'agences et de points mobile money ont évolué depuis. "
         "Les chiffres doivent être lus comme un diagnostic de structure territoriale, pas comme un inventaire à jour.")
    note("La couche open data « Agences - CANAL+ » ne contient aucune entité et les champs d'enquête détaillés "
         "(personnel, genre, électricité des agences) sont majoritairement non renseignés : les analyses genre et "
         "qualité de service n'ont pas pu être produites.")
    note("L'indicateur de couverture à 20 km autour des pylônes surestime la couverture effective ; les zones blanches "
         "identifiées sont un minorant prudent. Les pylônes étant en « données sur demande » sur le géoportail, "
         "l'analyse s'appuie sur l'indicateur cantonal public.")
    note("La population WorldPop 2020 est une estimation maillée : elle peut différer des projections INSEED/RGPH-5, "
         "notamment dans les cantons urbains à croissance rapide.")
    note("Les indicateurs scolaires numériques du géoportail (élèves dans une école connectée à Internet, salles "
         "informatiques, électrification) ne sont pas calculés dans la source : l'analyse Éducation se limite donc "
         "à la localisation des 8 165 écoles primaires, dont 1 180 en zone blanche.")

    section_h("4. Reproductibilité")
    st.markdown("""
- **Pipeline :** `python3 src/analyze.py` lit `data/raw/` et produit `data/processed/indicators.json` + les GeoJSON.
- **Téléchargements :** `data/download_geodata.py` (couches officielles) et `data/download_complementary.py` (WorldPop,
  indicateurs cantonaux, Banque mondiale).
- **Dashboard :** `streamlit run app.py` (port 8501).
- **Rapport :** `python3 src/build_pptx.py` génère `reports/rapport.pptx` et le PDF.
- **Licences :** code MIT · données CC-BY 4.0 (géoportail togolais) · WorldPop CC-BY 4.0 · Banque mondiale CC-BY 4.0.
""")

# ---------------------------------------------------------------- Footer
footer_catalog = {
    "fr": "Diagnostic data-driven pour connecter les territoires et inclure les populations dans l'économie numérique togolaise.",
    "en": "Data-driven diagnosis to connect territories and include populations in Togo's digital economy.",
    "ee": "Nunya ƒe dzro be woade kadodo ɖe anyigbawo ŋu eye woakpe ɖe amewo le Togo ƒe digital dɔwɔwɔ me.",
}
st.markdown(f"""
<div class="app-footer">
  <p class="footer-title">Togo AI Lab — Data Challenge Économie numérique · Défi 1</p>
  <p class="footer-sub">{footer_catalog[LANG]}</p>
</div>
""", unsafe_allow_html=True)

# Fin du chargement : on retire l'écran de chargement (premier lancement seulement).
if _loading is not None:
    _loading.empty()
    st.session_state["_app_booted"] = True

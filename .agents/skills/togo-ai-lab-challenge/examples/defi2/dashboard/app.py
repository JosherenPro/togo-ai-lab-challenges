"""Dashboard Streamlit — Défi 2 : Énergie & Transition Écologique au Togo.

Charte graphique officielle de Togo AI Lab (palette Teal #0B4F4A, Gold #F4B400, Turquoise #14877D, Orange #D9622B, Violet #7A4FA0).
Intègre des analyses approfondies et des interprétations analytiques sous chaque graphique.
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
    page_icon=str(FAVICON) if FAVICON.exists() else None,
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items=None,
)

LOGO_B64 = ""
if LOGO_PNG.exists():
    LOGO_B64 = base64.b64encode(LOGO_PNG.read_bytes()).decode("utf-8")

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
# Le choix de langue est volontairement conservé dans la session Streamlit :
# il est ainsi appliqué à toute l'interface sans dupliquer l'application.
LANG = "fr"
LANGUAGE_OPTIONS = {"Français": "fr", "English": "en", "Eʋegbe": "ee"}

TRANSLATIONS = {
    "hero_eyebrow": {
        "fr": "TOGO AI LAB · DÉFI 2 · ENVIRONNEMENT & ÉNERGIE",
        "en": "TOGO AI LAB · CHALLENGE 2 · ENVIRONMENT & ENERGY",
        "ee": "TOGO AI LAB · ƉEKƆ̃ 2 · NƆNƆME & ŊUSẼ",
    },
    "hero_title": {
        "fr": "Énergie & Transition Écologique au Togo",
        "en": "Energy & Ecological Transition in Togo",
        "ee": "Ŋusẽ kple Nɔnɔme ƒe Yɔyɔ le Togo",
    },
    "hero_desc": {
        "fr": "Diagnostic data-driven et aide à la décision territoriale pour électrifier les campagnes, accélérer la cuisson propre et sauvegarder les 53 forêts classées à l'horizon 2030. <strong>6 datasets officiels consolidés et des analyses complémentaires.</strong>",
        "en": "Data-driven diagnosis and territorial decision support to electrify rural areas, accelerate clean cooking and protect the 53 classified forests by 2030. <strong>6 official datasets and complementary analyses.</strong>",
        "ee": "Nunya ƒe kɔkɔe kple anyigba ƒe ɖoɖo ƒe kpekpeɖeŋu be woaɖe duƒoƒowo ƒe ɖekɛtrisitii, awɔ dzoɖuɖu dzadzɛ, eye woakpɔ ɖaŋuwo 53 siwo wɔa ŋuɖoɖo. <strong>Nunya ƒe nuɖoɖowo 6 kple dzro bubuwo.</strong>",
    },
    "sidebar_title": {
        "fr": "Énergie &<br>Climat 2030",
        "en": "Energy &<br>Climate 2030",
        "ee": "Ŋusẽ kple<br>Yame ƒe nɔnɔme 2030",
    },
    "sidebar_desc": {
        "fr": "Plateforme analytique pour la transition énergétique et la résilience climatique.",
        "en": "Analytics platform for the energy transition and climate resilience.",
        "ee": "Nunya ƒe afɔɖeɖe si ana ŋusẽ ƒe yɔyɔ kple yame ƒe ŋusẽkpɔkpɔ.",
    },
    "filters": {"fr": "Filtres interactifs", "en": "Interactive filters", "ee": "Nɔnɔme ƒe tiaɖuɖu"},
    "language": {"fr": "Langue", "en": "Language", "ee": "Gbegbɔgblɔ"},
    "year_filter": {"fr": "Année d'analyse (accès électricité)", "en": "Analysis year (electricity access)", "ee": "Ɣe si míele dzro me (ɖekɛtrisitii)"},
    "regions": {"fr": "Régions", "en": "Regions", "ee": "Nutome ƒe akpaɖe"},
    "regions_help": {"fr": "Filtrer la carte, les forêts et les températures par région.", "en": "Filter the map, forests and temperatures by region.", "ee": "Tia anyigba ƒe akpaɖe le ŋkuɖeɖe, ɖaŋuwo kple yame ƒe nɔnɔme ŋu."},
    "gases": {"fr": "Gaz (émissions)", "en": "Gases (emissions)", "ee": "Aƒuƒuwo (nusiwo tsɔa yame)"},
    "stations": {"fr": "Stations climatiques", "en": "Climate stations", "ee": "Yame ƒe stationwo"},
    "stations_help": {"fr": "Limiter les graphiques climatiques aux stations sélectionnées.", "en": "Limit climate charts to the selected stations.", "ee": "Tia station siwo ŋu yame ƒe grafikwo awɔ dɔ."},
    "sectors": {"fr": "Secteurs d'émissions", "en": "Emission sectors", "ee": "Yame ƒe nusiwo ƒe akpa"},
    "sectors_help": {"fr": "Filtrer l'inventaire GES par secteur.", "en": "Filter the GHG inventory by sector.", "ee": "Tia yame ƒe nusiwo le akpa me."},
    "reset": {"fr": "Réinitialiser les filtres", "en": "Reset filters", "ee": "Trɔ̃ tiaɖuɖuwo gbɔ"},
    "forests_caption": {"fr": "forêts classées analysées", "en": "classified forests analysed", "ee": "ɖaŋu siwo wɔa ŋuɖoɖo dzro"},
    "cities_caption": {"fr": "villes sous observation ANAMET", "en": "cities monitored by ANAMET", "ee": "du siwo ANAMET le dzro me"},
    "datasets_caption": {"fr": "datasets officiels consolidés", "en": "official datasets consolidated", "ee": "nyatakaka ƒe nuɖoɖo siwo kple dukɔ ƒe ŋgɔdonya"},
    "tabs": {
        "fr": ["Vue d'ensemble", "Accès à l'électricité", "Cuisson & forêts", "Émissions", "Climat & températures", "Cartographie forêts", "Mix & potentiel solaire", "Scénarios 2030", "Recommandations", "Méthodologie"],
        "en": ["Overview", "Electricity access", "Cooking & forests", "Emissions", "Climate & temperatures", "Forest mapping", "Energy mix & solar potential", "2030 scenarios", "Recommendations", "Methodology"],
        "ee": ["Nusiwo katã", "Ɖekɛtrisitii ƒe kpɔɖeɖe", "Dzoɖuɖu kple ɖaŋuwo", "Yame ƒe nusiwo", "Yame kple dzɔdzɔme", "Ɖaŋuwo ƒe nɔnɔme", "Ŋusẽ ƒe nɔnɔme kple solar", "Nɔnɔme 2030", "Ɖoɖoɖo", "Nunya ƒe mɔ"],
    },
}

def tx(key: str, **kwargs):
    """Retourne le texte de l'interface dans la langue choisie."""
    value = TRANSLATIONS.get(key, {}).get(LANG, TRANSLATIONS.get(key, {}).get("fr", key))
    return value.format(**kwargs) if kwargs else value


CITY_REGION_MAP = {
    "Lomé": "Maritime", "Tabligbo": "Maritime", "Aného": "Maritime",
    "Kpalimé": "Plateaux", "Kouma konda": "Plateaux", "Atakpamé": "Plateaux",
    "Sotouboua": "Centrale", "Sokodé": "Centrale",
    "Bassar": "Kara", "Kara": "Kara", "Niamtougou": "Kara",
    "Mango": "Savanes", "Dapaong": "Savanes",
}

# Traductions des titres et libellés récurrents. Les textes analytiques passent
# aussi par localize() afin que les blocs HTML restent compatibles avec les
# trois langues.
PHRASES = {
    "en": {
        "Trajectoires comparées 1990-2023 — Électricité vs Couvert Forestier": "Compared trajectories 1990-2023 — Electricity vs forest cover",
        "Répartition régionale & Diagnostic de vulnérabilité": "Regional distribution & vulnerability diagnosis",
        "Trajectoire historique d'électrification 1998-2022": "Historical electrification trajectory 1998-2022",
        "Évolution du fossé d'accès Urbain - Rural (points)": "Urban-rural access gap (percentage points)",
        "Benchmark régional — Taux d'électrification 2022": "Regional benchmark — Electrification rate 2022",
        "Solutions décentralisées & Analyse techno-économique": "Decentralized solutions & techno-economic analysis",
        "Trajectoire d'accès aux combustibles propres 2000-2022": "Clean cooking access trajectory 2000-2022",
        "Bilan du couvert forestier (1990 vs 2021)": "Forest cover balance (1990 vs 2021)",
        "Impact sanitaire — Pollution intérieure de l'air": "Health impact — Household air pollution",
        "Dimension Genre & Inégalités sociales": "Gender dimension & social inequalities",
        "Inventaire national des émissions de GES (CCNUCC 2018)": "National GHG emissions inventory (UNFCCC 2018)",
        "Émissions par type de gaz (2018)": "Emissions by gas type (2018)",
        "CO₂ historique du secteur électrique 1970-2022 (EDGAR)": "Historical power-sector CO₂ 1970-2022 (EDGAR)",
        "Benchmark sous-régional — Émissions de CO₂ par habitant (OWID 2022)": "Regional benchmark — CO₂ emissions per capita (OWID 2022)",
        "Évolution des températures mensuelles moyennes — 10 stations ANAMET (2013-2019)": "Average monthly temperatures — 10 ANAMET stations (2013-2019)",
        "Températures Minimales Nocturnes (Tmin)": "Night-time minimum temperatures (Tmin)",
        "Températures Maximales Diurnes (Tmax)": "Daytime maximum temperatures (Tmax)",
        "Carte thermique interactive — Gradient Sud-Nord du Togo": "Interactive thermal map — South-North gradient of Togo",
        "Carte interactive des 53 forêts classées et aires protégées": "Interactive map of the 53 classified forests and protected areas",
        "Chronologie des décrets de classement (1884-2024)": "Timeline of classification decrees (1884-2024)",
        "Concentration spatiale & Pression démographique": "Spatial concentration & demographic pressure",
        "Registre officiel des 53 aires protégées (ODEF)": "Official register of the 53 protected areas (ODEF)",
        "Trois trajectoires de transition énergétique et écologique pour le Togo (2022-2030)": "Three energy and ecological transition pathways for Togo (2022-2030)",
        "Trajectoire d'accès à l'électricité (2022-2030)": "Electricity access trajectory (2022-2030)",
        "Accès rural comparé (% rural)": "Rural access comparison (% rural)",
        "Couvert Forestier (km²)": "Forest cover (km²)",
        "Matrice Coût-Bénéfice des 3 trajectoires": "Cost-benefit matrix for the 3 pathways",
        "Plan d'Action Stratégique 2026-2030 — 5 Piliers Opérationnels": "Strategic Action Plan 2026-2030 — 5 operational pillars",
        "Méthodologie d'Analyse, Sources de Données & Reproductibilité": "Analysis methodology, data sources & reproducibility",
        "1. Inventaire des 6 Jeux de Données Officiels Consolidés": "1. Inventory of the 6 consolidated official datasets",
        "2. Formules et Modèles de Calcul": "2. Formulas and calculation models",
        "3. Limites Méthodologiques Reconnues": "3. Recognised methodological limitations",
        "4. Reproductibilité & Architecture Open Source": "4. Reproducibility & open-source architecture",
        "Réinitialiser les filtres": "Reset filters",
        "Filtrer par région": "Filter by region",
        "Exporter le registre (CSV)": "Export register (CSV)",
        "Accès électricité": "Electricity access",
        "Population": "Population",
        "Surface forêt": "Forest area",
        "Part renouvelables": "Renewable share",
        "PIB/habitant": "GDP per capita",
        "Accès national": "National access",
        "Accès urbain": "Urban access",
        "Accès rural": "Rural access",
        "Sans électricité": "Without electricity",
        "Cuisson propre (Total)": "Clean cooking (total)",
        "Cuisson propre (Urbain)": "Clean cooking (urban)",
        "Cuisson propre (Rural)": "Clean cooking (rural)",
        "CO₂ évitable / an": "Avoidable CO₂ / year",
        "Total GES officiel (2018)": "Official total GHG (2018)",
        "Secteur Énergie": "Energy sector",
        "Secteur Agriculture (AFAT)": "Agriculture sector (AFAT)",
        "CO₂ / habitant (2022)": "CO₂ / capita (2022)",
        "Station la plus chaude": "Hottest station",
        "Station la plus fraîche": "Coolest station",
        "Gradient Sud-Nord": "South-North gradient",
        "Réchauffement estimé": "Estimated warming",
        "Scénario 1 : Tendanciel": "Scenario 1: Business as usual",
        "Scénario 2 : Modéré": "Scenario 2: Moderate",
        "Scénario 3 : Ambitieux": "Scenario 3: Ambitious",
        "Cible ODD 7.1.1": "SDG 7.1.1 target",
    },
    "ee": {
        "Trajectoires comparées 1990-2023 — Électricité vs Couvert Forestier": "Ɖekɛtrisitii kple ɖaŋuwo ƒe nɔnɔme 1990-2023",
        "Répartition régionale & Diagnostic de vulnérabilité": "Nutome ƒe akpaɖe kple ŋusẽkpɔkpɔ ƒe dzro",
        "Trajectoire historique d'électrification 1998-2022": "Ɖekɛtrisitii ƒe mɔ 1998-2022",
        "Évolution du fossé d'accès Urbain - Rural (points)": "Du kple duƒoƒo ƒe ƒoƒoɖeɖe",
        "Benchmark régional — Taux d'électrification 2022": "Nutomewo ƒe ƒuƒoƒo — ɖekɛtrisitii 2022",
        "Solutions décentralisées & Analyse techno-économique": "Ɖoɖoɖo siwo le afima kple ga ƒe dzro",
        "Trajectoire d'accès aux combustibles propres 2000-2022": "Dzoɖuɖu dzadzɛ ƒe mɔ 2000-2022",
        "Bilan du couvert forestier (1990 vs 2021)": "Ɖaŋuwo ƒe nɔnɔme (1990 kple 2021)",
        "Impact sanitaire — Pollution intérieure de l'air": "Lãme ƒe wɔnawo — Aƒeme ƒe yame ƒe vɔ̃",
        "Dimension Genre & Inégalités sociales": "Ŋutsuwo kple nyɔnuwo ƒe nɔnɔme kple ɖekawɔwɔ",
        "Inventaire national des émissions de GES (CCNUCC 2018)": "Togo ƒe yame ƒe nusiwo ƒe xexlẽme (2018)",
        "Émissions par type de gaz (2018)": "Yame ƒe nusiwo le vovo me (2018)",
        "CO₂ historique du secteur électrique 1970-2022 (EDGAR)": "Ɖekɛtrisitii ƒe CO₂ 1970-2022",
        "Benchmark sous-régional — Émissions de CO₂ par habitant (OWID 2022)": "Nutomewo ƒe CO₂ ƒe ƒuƒoƒo (OWID 2022)",
        "Évolution des températures mensuelles moyennes — 10 stations ANAMET (2013-2019)": "Ŋkekea ƒe ɣeyiɣi ƒe nɔnɔme — ANAMET du 10",
        "Températures Minimales Nocturnes (Tmin)": "Zã ƒe kekeli sue (Tmin)",
        "Températures Maximales Diurnes (Tmax)": "Ŋkeke ƒe kekeli gã (Tmax)",
        "Carte thermique interactive — Gradient Sud-Nord du Togo": "Kekeli ƒe ŋkuɖeɖe — Togo ƒe anyiehe kple dziƒo",
        "Carte interactive des 53 forêts classées et aires protégées": "Ɖaŋu siwo wɔa ŋuɖoɖo kple yɔyɔ 53 ƒe ŋkuɖeɖe",
        "Chronologie des décrets de classement (1884-2024)": "Ɖaŋuwo ƒe ɖoɖowo ƒe ƒeƒe (1884-2024)",
        "Concentration spatiale & Pression démographique": "Anyigba ƒe ƒuƒoƒo kple ame ƒe xexlẽme ƒe ŋusẽ",
        "Registre officiel des 53 aires protégées (ODEF)": "Aƒisia ƒe ɖaŋuwo ƒe ŋkɔwo (ODEF)",
        "Trois trajectoires de transition énergétique et écologique pour le Togo (2022-2030)": "Ŋusẽ kple nɔnɔme ƒe mɔ etɔ̃ le Togo (2022-2030)",
        "Trajectoire d'accès à l'électricité (2022-2030)": "Ɖekɛtrisitii ƒe mɔ (2022-2030)",
        "Accès rural comparé (% rural)": "Duƒoƒo ƒe ƒuƒoƒo",
        "Couvert Forestier (km²)": "Ɖaŋuwo ƒe anyigba (km²)",
        "Matrice Coût-Bénéfice des 3 trajectoires": "Ga kple viɖe ƒe ƒuƒoƒo le mɔ etɔ̃ ŋu",
        "Plan d'Action Stratégique 2026-2030 — 5 Piliers Opérationnels": "Dɔwɔɖo ƒe ɖoɖo 2026-2030 — akpa 5",
        "Méthodologie d'Analyse, Sources de Données & Reproductibilité": "Dzro ƒe mɔ, nyatakaka ƒe afɔɖeɖe kple ŋgɔyiyi",
        "1. Inventaire des 6 Jeux de Données Officiels Consolidés": "1. Dukɔ ƒe nyatakaka ƒe nuɖoɖo 6",
        "2. Formules et Modèles de Calcul": "2. Xexlẽme ƒe nɔnɔme kple mɔ",
        "3. Limites Méthodologiques Reconnues": "3. Dzro ƒe seƒeƒe",
        "4. Reproductibilité & Architecture Open Source": "4. Ŋgɔyiyi kple open-source ƒe nɔnɔme",
        "Réinitialiser les filtres": "Trɔ̃ tiaɖuɖuwo gbɔ",
        "Filtrer par région": "Tia nutome ƒe akpaɖe",
        "Exporter le registre (CSV)": "Tɔ aƒisia (CSV)",
        "Accès électricité": "Ɖekɛtrisitii ƒe kpɔɖeɖe",
        "Population": "Ame ƒe xexlẽme",
        "Surface forêt": "Ɖaŋuwo ƒe anyigba",
        "Part renouvelables": "Ŋusẽ yeye ƒe akpa",
        "PIB/habitant": "Ga ƒe nɔnɔme le ame ɖe sia ɖe ŋu",
        "Accès national": "Dukɔ blibo ƒe kpɔɖeɖe",
        "Accès urbain": "Du gãwo ƒe kpɔɖeɖe",
        "Accès rural": "Duƒoƒowo ƒe kpɔɖeɖe",
        "Sans électricité": "Ame siwo mele ɖekɛtrisitii ŋu o",
        "Cuisson propre (Total)": "Dzoɖuɖu dzadzɛ (katã)",
        "Cuisson propre (Urbain)": "Dzoɖuɖu dzadzɛ (du gãwo)",
        "Cuisson propre (Rural)": "Dzoɖuɖu dzadzɛ (duƒoƒowo)",
        "CO₂ évitable / an": "CO₂ si woate ŋu aɖe (ƒe)",
        "Total GES officiel (2018)": "Yame ƒe nusiwo katã (2018)",
        "Secteur Énergie": "Ŋusẽ ƒe akpa",
        "Secteur Agriculture (AFAT)": "Agble ƒe akpa (AFAT)",
        "CO₂ / habitant (2022)": "CO₂ / ame (2022)",
        "Station la plus chaude": "Nɔnɔme kple dzɔdzɔme si le ŋutɔ",
        "Station la plus fraîche": "Nɔnɔme kple dzɔdzɔme si le dzidzɔ",
        "Gradient Sud-Nord": "Anyiehe kple dziƒo ƒe vovototo",
        "Réchauffement estimé": "Yame ƒe dzedzeɖeɖe",
        "Scénario 1 : Tendanciel": "Nɔnɔme 1: Nusiwo le edzi",
        "Scénario 2 : Modéré": "Nɔnɔme 2: Dzidzɔtɔ",
        "Scénario 3 : Ambitieux": "Nɔnɔme 3: Ŋusẽtɔ",
        "Cible ODD 7.1.1": "ODD 7.1.1 ƒe taɖodzinu",
    },
}

PHRASES["en"].update({
    "Fracture territoriale croissante dans l'électrification": "Widening territorial divide in electrification",
    "Érosion continue du capital forestier national": "Continued erosion of national forest capital",
    "Dynamique temporelle et points d'inflexion": "Time dynamics and turning points",
    "Mécanisme du décrochage territorial": "Mechanism of the territorial gap",
    "Positionnement du Togo dans la CEDEAO": "Togo's position in ECOWAS",
    "Une transition quasi-nulle en milieu rural": "A near-zero transition in rural areas",
    "Intensité du recul forestier": "Intensity of forest decline",
    "Coût humain et morbidité respiratoire (OMS)": "Human cost and respiratory morbidity (WHO)",
    "Hiérarchie des secteurs émetteurs": "Ranking of emitting sectors",
    "Part sectorielle des émissions GES (%)": "Sectoral share of GHG emissions (%)",
    "La biomasse domestique non comptabilisée": "Unaccounted household biomass",
    "Pouvoir réchauffant des gaz à effet de serre": "Global warming potential of greenhouse gases",
    "Dérive thermique du secteur électrique": "Thermal drift of the power sector",
    "Une empreinte carbone minimale à valoriser": "A minimal carbon footprint to leverage",
    "Tendance thermique globale et variabilité interannuelle": "Overall thermal trend and interannual variability",
    "Échauffement nocturne et stress thermique": "Night-time warming and heat stress",
    "Vagues de chaleur extrêmes dans les Savanes": "Extreme heatwaves in the Savanes",
    "Le Nexus Climat × Demande Énergétique": "The Climate × Energy Demand Nexus",
    "Obsolescence juridique et institutionnelle": "Legal and institutional obsolescence",
    "La région des Plateaux en première ligne": "Plateaux region on the front line",
    "Interprétation prospective — Quel futur pour l'électricité au Togo ?": "Forward-looking interpretation — What future for electricity in Togo?",
    "L'électrification rurale, pivot de la réussite": "Rural electrification, the key to success",
    "Inversion de la courbe de déforestation": "Reversing the deforestation curve",
    "Accès à l'électricité (% population)": "Electricity access (% of population)",
    "Surface forestière (km²)": "Forest area (km²)",
    "Écart (points de %)": "Gap (percentage points)",
    "% d'accès électricité": "% electricity access",
    "% population": "% of population",
    "% de la population": "% of population",
    "% des ménages": "% of households",
    "Température moyenne (°C)": "Average temperature (°C)",
    "t CO₂ / habitant / an": "t CO₂ / capita / year",
    "% accès national": "% national access",
    "Total national": "National total",
    "Total National": "National total",
    "Urbain": "Urban",
    "Rural": "Rural",
    "ANALYSE DATA": "DATA ANALYSIS",
    "CLIMATOLOGIE": "CLIMATOLOGY",
    "PRESSION ANTHROPIQUE": "HUMAN PRESSURE",
    "TMIN NOCTURNE": "NIGHT-TIME TMIN",
    "TMAX DIURNE": "DAYTIME TMAX",
    "Forêt classée": "Classified forest",
    "Région": "Region",
    "Préfecture": "Prefecture",
    "Commune": "Commune",
    "Canton": "Canton",
    "Date création": "Creation date",
    "Latitude": "Latitude",
    "Longitude": "Longitude",
})

PHRASES["ee"].update({
    "Fracture territoriale croissante dans l'électrification": "Anyigba ƒe vovototo le ɖekɛtrisitii ŋu le edzi",
    "Érosion continue du capital forestier national": "Togo ƒe ɖaŋuwo ƒe dzidzɔ le edzi",
    "Dynamique temporelle et points d'inflexion": "Ɣeyiɣi ƒe nɔnɔme kple trɔtrɔ ƒe afɔ",
    "Mécanisme du décrochage territorial": "Anyigba ƒe vovototo ƒe mɔ",
    "Positionnement du Togo dans la CEDEAO": "Togo ƒe nɔnɔme le CEDEAO me",
    "Une transition quasi-nulle en milieu rural": "Trɔtrɔ aɖeke mele duƒoƒowo me o",
    "Intensité du recul forestier": "Ɖaŋuwo ƒe dzidzɔ ƒe ŋusẽ",
    "Coût humain et morbidité respiratoire (OMS)": "Ame ƒe agbe kple ahomeme (WHO)",
    "Hiérarchie des secteurs émetteurs": "Nusiwo tsɔa yame ƒe xexlẽme",
    "Part sectorielle des émissions GES (%)": "Akpa ƒe yame nusiwo (%)",
    "La biomasse domestique non comptabilisée": "Aƒeme ƒe biomasse si wo mexẽ o",
    "Pouvoir réchauffant des gaz à effet de serre": "Yame ƒe nusiwo ƒe ŋusẽ be yame naʋu",
    "Dérive thermique du secteur électrique": "Ɖekɛtrisitii ƒe akpa ƒe kekeli ƒe trɔtrɔ",
    "Une empreinte carbone minimale à valoriser": "Carbon ƒe afɔdzidzi sue si woate ŋu aɖe vi le eme",
    "Tendance thermique globale et variabilité interannuelle": "Kekeli ƒe nɔnɔme kple ƒe sia ƒe vovototo",
    "Échauffement nocturne et stress thermique": "Zã ƒe kekeli kple vɔ̃ ƒe nɔnɔme",
    "Vagues de chaleur extrêmes dans les Savanes": "Kekeli ƒe vɔ̃ɖeɖe le Savanes",
    "Le Nexus Climat × Demande Énergétique": "Yame ƒe nɔnɔme × ŋusẽ ƒe hiãhiã",
    "Obsolescence juridique et institutionnelle": "Se kple nɔnɔme ƒe xɔxɔ",
    "La région des Plateaux en première ligne": "Plateaux le ŋgɔ",
    "Interprétation prospective — Quel futur pour l'électricité au Togo ?": "Ŋgɔyiyi ƒe dzro — Nukae le ɖekɛtrisitii ŋu le Togo?",
    "L'électrification rurale, pivot de la réussite": "Duƒoƒo ƒe ɖekɛtrisitii nye dzidzɔ ƒe asi",
    "Inversion de la courbe de déforestation": "Ɖaŋuwo ƒe dzidzɔ ƒe mɔ trɔ",
    "Accès à l'électricité (% population)": "Ɖekɛtrisitii ƒe kpɔɖeɖe (% ame)",
    "Surface forestière (km²)": "Ɖaŋuwo ƒe anyigba (km²)",
    "Écart (points de %)": "Vovototo (akpa %)",
    "% d'accès électricité": "% ɖekɛtrisitii ƒe kpɔɖeɖe",
    "% population": "% ame",
    "% de la population": "% ame",
    "% des ménages": "% aƒeme",
    "Température moyenne (°C)": "Kekeli ƒe nɔnɔme (°C)",
    "t CO₂ / habitant / an": "t CO₂ / ame / ƒe",
    "% accès national": "% dukɔ ƒe kpɔɖeɖe",
    "Total national": "Dukɔ blibo",
    "Total National": "Dukɔ blibo",
    "Urbain": "Du gã",
    "Rural": "Duƒoƒo",
    "ANALYSE DATA": "NYATAKAKA ƑE DZRO",
    "CLIMATOLOGIE": "YAME ƑE NƆNƆME",
    "PRESSION ANTHROPIQUE": "AME ƑE ŊUSẼ",
    "TMIN NOCTURNE": "ZÃ ƑE TMIN",
    "TMAX DIURNE": "ŊKEKE ƑE TMAX",
    "Forêt classée": "Ɖaŋu si wɔa ŋuɖoɖo",
    "Région": "Nutome ƒe akpaɖe",
    "Préfecture": "Prefecture",
    "Commune": "Kɔmuna",
    "Canton": "Kanton",
    "Date création": "Wɔwɔ ƒe ŋkeke",
    "Latitude": "Latitude",
    "Longitude": "Longitude",
})

PHRASES["ee"].update({
    "ANALYSE DU RYTHME": "Ɣeyiɣi ƒE DZRO",
    "DIAGNOSTIC ÉLEC": "ƉEKƐTRISITII ƑE DZRO",
    "DIAGNOSTIC FORÊT": "ƉAŊUWO ƑE DZRO",
    "ANALYSE DU GAP": "VOVOTOTO ƑE DZRO",
    "BENCHMARK CEDEAO": "CEDEAO ƑE ƑUƑOƑO",
    "DIAGNOSTIC CUISSON": "DZOƉUƉU ƑE DZRO",
    "COUVERT FORESTIER": "ƉAŊUWO ƑE NƆNƆME",
    "SANTÉ PUBLIQUE": "AMEWO ƑE LÃME",
    "INVENTAIRE SECTORIEL": "AKPAWO ƑE XEXLẼME",
    "POINT MÉTHODOLOGIQUE": "MƆ ƑE NYA",
    "ANALYSE GAZ": "AFU ƑE DZRO",
    "SECTEUR ÉLECTRIQUE": "ƉEKƐTRISITII ƑE AKPA",
    "FINANCE CARBONE": "CARBON ƑE GA",
    "HISTORIQUE JURIDIQUE": "SE ƑE ƑEƑE",
    "NEXUS CLIMAT-ÉNERGIE": "YAME × ŊUSẼ ƑE ƑUƑOƑO",
    "SCÉNARIOS ÉLECTRICITÉ": "ƉEKƐTRISITII ƑE NƆNƆMEWO",
    "ACCÈS RURAL": "DUƑOƑO ƑE KPƆƉEƉE",
    "IMPACT FORÊT": "ƉAŊUWO ƑE VIƉE",
    "Agriculture : 88%": "Agble ƒe akpa: 88%",
    "Écart : 72 pts": "Vovototo: akpa 72",
    "-24.6% forêt": "-24.6% ɖaŋuwo",
    "Accélération x12 requise": "Ɖe dzi x12 hiã",
    "99.1% bois en rural": "99.1% ƒe duƒoƒo ɖua kple ati",
    "-3,937 km² perdus": "-3,937 km² bu",
    "~4,227 décès/an": "~4,227 ku le ƒe ɖe sia ɖe me",
    "+12.0 Mt CO₂e réel": "+12.0 Mt CO₂e ƒe nyateƒe",
    "0.34 t CO₂/hab": "0.34 t CO₂/ame",
    "Toutes stations en hausse": "Nɔnɔme ƒe ƒuƒoƒo katã le edzi",
    "Lomé Tmin : 24.8°C": "Lomé Tmin: 24.8°C",
    "Pointes à 41°C (Mango)": "Ɖo 41°C (Mango)",
    "+6.5 MW par +1°C": "+6.5 MW le +1°C ɖe sia ɖe ŋu",
    "72% créées avant 1960": "Wɔ 72% hafi 1960",
    "38% dans les Plateaux": "38% le Plateaux",
    "95% en ambitieux": "95% le nɔnɔme ŋusẽtɔ me",
    "57.2% vs 88.8% (Ghana)": "57.2% kple 88.8% (Ghana)",
    "x10 depuis 1990": "x10 tso 1990",
    "Pic à 71.5 pts": "Ƒuƒoƒo le akpa 71.5 ŋu",
})

# Les observations affichées sous les graphiques sont également traduites.
# Les balises <strong> sont conservées pour garder la mise en forme.
PHRASES["ee"].update({
    "<strong>Phase 1 (1998-2016) — Extension conventionnelle :</strong> Croissance modérée (+1.1 pt/an national) axée sur le réseau filaire moyenne/basse tension CEET dans les pôles urbains.": "<strong>Afɔ 1 (1998-2016) — Ɖekɛtrisitii ƒe yɔyɔ:</strong> Nɔnɔme le edzi kplikplikpli (+1.1 akpa/ƒe le dukɔ me), eye CEET ƒe network le du gãwo me.",
    "<strong>Phase 2 (2017-2022) — Accélération post-CIZO :</strong> Le lancement de l'initiative présidentielle CIZO (kits solaires PAYG) a permis au rural de passer de 18% à 25%, mais l'extension du réseau centralisé montre ses limites géographiques.": "<strong>Afɔ 2 (2017-2022) — Yɔyɔ le CIZO megbe:</strong> CIZO ƒe solar PAYG kits na duƒoƒowo ƒe kpɔɖeɖe tso 18% yi 25%, gake network gã ƒe yɔyɔ ƒe teƒe le xɔxɔ me.",
    "<strong>Défi 2030 :</strong> Pour atteindre 100% en 2030, le rythme d'électrification rurale doit passer de <strong>+0.9 pt/an à +10.7 pts/an</strong>, soit une accélération d'un facteur 12 impossible sans solutions hors-réseau (mini-grids + SHS PAYG).": "<strong>Ɖekɔ̃ 2030:</strong> Be míawoɖu 100% le 2030 me, duƒoƒo ƒe ɖekɛtrisitii ƒe yɔyɔ ele be wòatso <strong>+0.9 akpa/ƒe yi +10.7 akpa/ƒe</strong>, eye mini-grid kple SHS PAYG hiã.",
    "<strong>Prélèvement annuel :</strong> Plus de <strong>5.5 millions de m³ de bois</strong> extraits chaque année dans les forêts et savanes boisées togolaises.": "<strong>Ɖeɖe le ƒe sia ƒe me:</strong> Wotsɔa <strong>ati ƒe m³ 5.5 million</strong> wu le Togo ƒe ɖaŋuwo kple atiƒeawo me le ƒe sia ƒe me.",
    "<strong>Flambée de la pointe de charge électrique :</strong> La hausse de 1°C à Lomé augmente la demande électrique de pointe de <strong>+6.5 MW</strong> sous l'effet des climatiseurs.": "<strong>Ɖekɛtrisitii ƒe hiãhiã ƒe yɔyɔ:</strong> Ne Lomé ƒe kekeli yi dzi 1°C, ɖekɛtrisitii ƒe hiãhiã ƒe gãtɔa tsɔa <strong>+6.5 MW</strong> le klimatiwo ta.",
    "<strong>Pression sur le réseau :</strong> Sans normes d'efficacité thermique des bâtiments et étiquetage énergétique des appareils, la pointe de Lomé passera de 200 MW à <strong>450 MW d'ici 2035</strong>.": "<strong>Network ƒe ŋusẽkpɔkpɔ:</strong> Ne míewɔ nu tso xɔwo ƒe kekeli ƒe nɔnɔme kple nuwɔnuwo ƒe ŋusẽ ŋu o, Lomé ƒe hiãhiã gãtɔa atsɔ 200 MW ayi <strong>450 MW le 2035 me</strong>.",
    "<strong>Besoins d'irrigation solaire :</strong> Dans le Nord (Savanes/Kara), les fortes températures augmentent l'évaporation et imposent le pompage solaire pour sécuriser les rendements agricoles.": "<strong>Solar ƒe tsiɖeɖe hiã:</strong> Anyiehe (Savanes/Kara) ƒe kekeli gã na tsi ƒe vɔ̃vɔ̃, eye solar pump hiã be agble ƒe nuɖuɖu nanɔ ŋu.",
    "<strong>Tendanciel (66% en 2030) :</strong> Prolonge le rythme historique. Résultat : <strong>3.4 millions de personnes</strong> restent sans électricité en 2030, principalement au Nord et dans les Plateaux.": "<strong>Nɔnɔme si le edzi (66% le 2030 me):</strong> Eɖoa ŋku ŋkɔ ƒe mɔ ŋu. Eya ta <strong>ame 3.4 million</strong> anɔ ɖekɛtrisitii me o le 2030 me, zi geɖe le Anyiehe kple Plateaux.",
    "<strong>Modéré (79% en 2030) :</strong> Renforce le programme CIZO et le raccordement périurbain. Réduit les non-raccordés à 2.1 millions d'habitants.": "<strong>Nɔnɔme dzadzɛ (79% le 2030 me):</strong> Etsɔa ŋusẽ kpe ɖe CIZO kple du ƒe kpɔɖeɖe ŋu. Ame siwo mekpɔ ɖekɛtrisitii o asɔ 2.1 million.",
    "<strong>Ambitieux (95% en 2030) :</strong> Déploiement massif de 2 000 mini-grids solaires et 500 000 kits PAYG. Permet d'approcher l'accès universel avec un taux rural de 60%.": "<strong>Nɔnɔme ŋusẽtɔ (95% le 2030 me):</strong> Woatsɔ 2,000 solar mini-grid kple 500,000 PAYG kits ayi afima. Eana duƒoƒo ƒe kpɔɖeɖe nɔ 60% eye dukɔ blibo ƒe kpɔɖeɖe nagbɔ ɖe 100% ŋu.",
    "Le fossé s'est <strong>élargi de 38.4 pts en 1998 à 71.5 pts en 2022</strong>.": "Vovototoa <strong>yɔ tso akpa 38.4 le 1998 me yi akpa 71.5 le 2022 me</strong>.",
    "Coût marginal d'extension du réseau filaire CEET en zone rurale : <strong>~1 500 $ à 2 500 $/ménage</strong> (habitat dispersé) vs <strong>~350 $/ménage</strong> en zone urbaine.": "CEET network ƒe yɔyɔ ƒe ga le duƒoƒowo me nye <strong>~$1,500 yi $2,500/aƒeme</strong>, eye le du gã me nye <strong>~$350/aƒeme</strong>.",
    "Les mini-grids solaires réduisent ce coût à <strong>~450-700 $/ménage</strong>.": "Solar mini-grid ɖea ga sia dzi yi <strong>~$450-700/aƒeme</strong>.",
    "Le bois-énergie représente à lui seul <strong>~70% des causes directes de dégradation</strong> des forêts togolaises, devant l'extension agricole et les feux de brousse.": "Ati ƒe ŋusẽ nye <strong>~70% le ɖaŋuwo ƒe gbegble ƒe nɔnɔme ŋu</strong>, wu agble ƒe yɔyɔ kple dzogbedodo.",
    "Sans intervention massive sur la cuisson, le couvert forestier descendra sous les 15% d'ici 2035.": "Ne míewɔ nu gã tso dzoɖuɖu ŋu o, ɖaŋuwo ƒe nɔnɔme adzi yi te 15% hafi 2035.",
    "Le coût économique de cette morbidité (perte de productivité + dépenses de santé) représente <strong>~2.8% du PIB national</strong>.": "Lãme ƒe yɔyɔ ƒe ga ƒe vɔ̃ (dɔwɔwɔ ƒe nuɖuɖu bu kple lãme ƒe ga) nye <strong>~2.8% le dukɔ ƒe PIB me</strong>.",
    "Dans les inventaires CCNUCC classiques, la biomasse brûlée pour la cuisine est considérée comme 'carbone neutre' (hypothèse de repousse forestière).": "Le CCNUCC ƒe xexlẽme me, biomasse si wòƒu le dzo me le dzoɖuɖu ta xɔa abe 'carbone neutral' ene, elabena woxɔe be ɖaŋuwo agbugbɔ.",
    "Intégrer ce gisement permet de doubler le potentiel de crédits carbone du Togo.": "Ne míetsɔ nu sia kpe ɖe xexlẽme ŋu la, Togo ƒe carbon credit ƒe ŋusẽ azɔ eve.",
    "Le <strong>Dioxyde de carbone (CO₂)</strong> domine en volume absolu, issu des hydrocarbures.": "<strong>Dioxyde de carbone (CO₂)</strong> nye nu gãtɔ le xexlẽme me, tso hydrocarburewo gbɔ.",
    "Le <strong>Méthane (CH₄)</strong> et le <strong>Protoxyde d'azote (N₂O)</strong> ont un PRG (Pouvoir de Réchauffement Global) 28x et 265x plus puissant que le CO₂ sur 100 ans.": "<strong>Méthane (CH₄)</strong> kple <strong>Protoxyde d'azote (N₂O)</strong> ƒe PRG le CO₂ ƒe ŋusẽ wu x28 kple x265 le ƒe 100 me.",
    "Avec <strong>0.34 t CO₂/habitant</strong>, le Togo émet <strong>2 fois moins que le Ghana (0.63 t)</strong> et 2.5 fois moins que le Sénégal (0.80 t).": "Togo tsɔa <strong>0.34 t CO₂/ame</strong>, eya nye <strong>Ghana ƒe nu x2 me sue (0.63 t)</strong> kple Senegal ƒe nu x2.5 me sue (0.80 t).",
    "Cette faible intensité carbone place le Togo en position idéale pour mobiliser des <strong>crédits carbone de haute intégrité (Article 6 de l'Accord de Paris)</strong> afin de financer ses parcs solaires sans alourdir sa dette publique.": "Carbon ƒe nɔnɔme sue sia na Togo nɔ teƒe nyui be wòakpɔ <strong>carbon credit si le nyateƒe me (Paris ƒe Article 6)</strong> eye wòatsɔe aɖe solar ƒe dɔwɔwɔ ta, be dukɔ ƒe fi nu nagã o.",
    "<strong>Synchronisme national :</strong> Toutes les villes togolaises enregistrent une hausse synchrone des températures moyennes, avec un pic thermique notable en 2016 (épisode El Niño mondial).": "<strong>Dukɔ blibo ƒe ɖekawɔwɔ:</strong> Togo ƒe duwo katã ƒe kekeli le edzi ɖekaɖeka, eye kekeli gã aɖe va le 2016 me (El Niño).",
    "<strong>Hiérarchie thermique stable :</strong> Les villes septentrionales (Mango, Dapaong, Kara) dominent systématiquement le haut du spectre thermique, tandis que Kouma konda (Plateaux) forme un îlot de fraîcheur grâce à l'altitude.": "<strong>Kekeli ƒe nɔnɔme mele ŋgɔ:</strong> Anyiehe ƒe duwo (Mango, Dapaong, Kara) le kekeli gãtɔ ƒe ŋgɔ, eye Kouma konda (Plateaux) le dzidzɔ ta ɖe dziƒo ƒe kɔkɔe.",
    "<strong>72% des forêts classées</strong> ont été décrétées sous la période coloniale (avant 1960), notamment entre 1950 et 1959.": "Woɖo <strong>ɖaŋu siwo wɔa ŋuɖoɖo ƒe 72%</strong> le kolonial ƒe ɣeyiɣi me (hafi 1960), zi geɖe le 1950 kple 1959 dome.",
    "La quasi-totalité de ces périmètres ne dispose pas de <strong>plan d'aménagement forestier (PAF) actualisé</strong> ni de bornage satellite certifié.": "Teƒe siawo ƒe geɖe ŋutɔ mekpɔ <strong>ɖaŋuwo ƒe ɖoɖo (PAF) yeye</strong> alo satellite ƒe afɔdzidzi si xɔ se o.",
    "Conséquence : conflits fonciers récurrents avec les populations riveraines et défrichage informel.": "Eya ta anyigba ƒe nya trɔa va ɖe edzi kple ame siwo le teƒea ƒe ŋgɔ, eye wowɔa agble le mɔ si mekpɔ se o.",
    "La région des <strong>Plateaux concentre 38% des forêts (20 sites)</strong>, tout en abritant la plus forte densité rurale agricole du pays (cultures de rente café/cacao).": "Plateaux ƒe akpa le <strong>ɖaŋuwo ƒe 38% (teƒe 20)</strong>, eye duƒoƒo ƒe agblewɔla ƒe xexlẽme le ŋutɔ (kafe/kakao).",
    "Risque maximal d'empiètement agricole et de carbonisation clandestine pour alimenter le marché urbain de Lomé.": "Agble ƒe yɔyɔ kple ati ƒe dzadzaɖuɖu si mekpɔ se o ate ŋu agã be woaɖe Lomé ƒe asiɖuɖu ŋu.",
    "Nécessité de sanctuariser en priorité les forêts des Deux Bena, d'Amou-Mono et de Missahoé.": "Ele be míakpɔ Deux Bena, Amou-Mono kple Missahoé ƒe ɖaŋuwo ŋu zi gbãtɔ.",
    "Le saut de 25% à 60% en milieu rural dans le scénario ambitieux exige l'installation de <strong>150 MWc de solaire décentralisé</strong>.": "Nɔnɔme ŋusẽtɔ me, duƒoƒo ƒe kpɔɖeɖe ƒe yɔyɔ tso 25% yi 60% hiã <strong>150 MWc solar si le afima</strong>.",
    "Impact socio-économique : électrification de 1 200 centres de santé et 3 500 écoles rurales.": "Ame ƒe agbe kple ga ƒe viɖe: ɖekɛtrisitii le lãme-kpɔlawo ƒe xɔ 1,200 kple duƒoƒo ƒe suku 3,500 me.",
    "Le scénario tendanciel conduit à la perte de <strong>650 km² supplémentaires</strong> de forêts d'ici 2030.": "Nɔnɔme si le edzi ana míabu <strong>650 km² ƒe ɖaŋuwo bubu</strong> hafi 2030.",
    "Le scénario ambitieux permet un gain net de <strong>+350 km²</strong> grâce à l'agroforesterie tampon et au programme national de reboisement.": "Nɔnɔme ŋusẽtɔ ana míakpɔ <strong>+350 km²</strong> ƒe ɖaŋuwo to agroforestry kple dukɔ ƒe atidede ƒe ɖoɖo me.",
    "Le Togo (<strong>57.2%</strong>) devance nettement le Bénin (41.4%) et le Burkina Faso (21.0%).": "Togo (<strong>57.2%</strong>) le ŋgɔ ŋutɔ wu Benin (41.4%) kple Burkina Faso (21.0%).",
    "Il reste cependant distancé par les leaders ouest-africains : Ghana (<strong>88.8%</strong>, modèle de grid-rollout soutenu), Côte d'Ivoire (71.1%) et Sénégal (70.4%).": "Gake Ghana (<strong>88.8%</strong>), Côte d'Ivoire (71.1%) kple Senegal (70.4%) le ŋgɔ le ƒuƒoƒo ƒe ɖekɛtrisitii me.",
    "Le modèle ghanéen démontre qu'un fonds d'électrification rurale abondé par une taxe parafiscale sur l'énergie est un levier efficace.": "Ghana ƒe nɔnɔme fia be duƒoƒo ƒe ɖekɛtrisitii ƒe ga ƒuƒoƒo si energi ƒe tax na wò gãa nye mɔ nyui.",
    "Les émissions du secteur électrique ont été multipliées par <strong>10 depuis 1990</strong>.": "Ɖekɛtrisitii ƒe akpa ƒe yame nusiwo trɔ <strong>x10 tso 1990</strong>.",
    "Saut post-2010 suite au recours massif à la production thermique au fioul lourd pour pallier l'irrégularité des importations d'électricité régionales.": "Eƒo dzi le 2010 megbe elabena wotsɔ fioul gã ƒe thermal production ɖe asi be woaɖe regional ɖekɛtrisitii ƒe vɔ̃ɖeɖe dzi.",
    "Les températures minimales augmentent <strong>plus vite que les maximales (+0.45°C/décennie)</strong>.": "Tmin le edzi <strong>ɖe ŋgɔ wu Tmax (+0.45°C le ƒe ɖeɖe ɖe sia ɖe me)</strong>.",
    "Lomé enregistre les minimales les plus élevées (24.8°C) à cause de l'effet d'îlot de chaleur urbain et de l'humidité maritime.": "Lomé ƒe Tmin le ŋutɔ (24.8°C) elabena du gã ƒe kekeli kple atsiaƒu ƒe dzeɖeɖe.",
    "Conséquence : augmentation de la consommation nocturne d'électricité (ventilateurs/climatiseurs).": "Eya ta ɖekɛtrisitii ƒe zã ƒe zãdzãdzã ƒe nɔnɔme le edzi (fan kple klimati).",
    "Mango et Dapaong enregistrent des moyennes maximales de <strong>35.5°C et 34.3°C</strong>, avec des pointes à <strong>41°C en mars-avril</strong>.": "Mango kple Dapaong ƒe Tmax nye <strong>35.5°C kple 34.3°C</strong>, eye wòƒoa dzi yi <strong>41°C le March kple April</strong>.",
    "Ces canicules accentuent l'évapotranspiration, assèchent les sols agricoles et menacent la ressource en eau des barrages hydroélectriques.": "Kekeli gã siawo na tsi ƒe vɔ̃vɔ̃ gã, wɔa anyigba ƒe kekeli, eye wòhea hydro ƒe tsi ŋu.",
    "<strong>Conclusion stratégique :</strong> Le Togo fait face à un double défi structurel : combler un retard d'électrification rurale de 71 points tout en stoppant la déforestation engendrée par la dépendance au bois-énergie (99% en milieu rural). Les solutions décentralisées (mini-grids solaires, foyers améliorés, GPL subventionné) sont les leviers majeurs pour agir simultanément.": "<strong>Ŋgɔyiyi ƒe nya:</strong> Togo ƒe ƒoƒo eve nye duƒoƒo ƒe ɖekɛtrisitii ƒe vovototo akpa 71 kple ɖaŋuwo ƒe dzadzraɖo le ati ƒe ŋusẽ ta (99% le duƒoƒowo me). Solar mini-grid, dzoɖuɖu ƒe nuɖuɖu yeye kple GPL ƒe kpekpeɖeŋu nye mɔ gãwo.",
    "<strong>Vulnérabilité de la production électrique :</strong> Plus de 75% de l'électricité réseau provient de la centrale thermique ContourGlobal de Lomé (combustion de gaz naturel et fioul lourd importés). Une dépendance thermique qui fragilise la balance commerciale et augmente la facture énergétique en devises.": "<strong>Ɖekɛtrisitii ƒe nɔnɔme me ŋusẽkpɔkpɔ:</strong> Network ƒe ɖekɛtrisitii ƒe 75% wu tso ContourGlobal ƒe thermal plant le Lomé (natural gas kple fioul ƒe dzo). Eɖoa dukɔ ƒe asiɖuɖu kple energi ƒe ga ƒe kpekpe.",
    "<strong>Corvée de bois et déscolarisation féminine :</strong> En milieu rural togolais, les femmes et les jeunes filles consacrent en moyenne <strong>2.5 à 4 heures par jour</strong> à la collecte et au transport du bois. Cette charge domestique est l'une des causes majeures d'abandon scolaire des filles au niveau primaire et secondaire (DHS/EDS).": "<strong>Ati ƒe xɔxɔ kple nyɔnuwo ƒe suku-dzudzɔ:</strong> Togo ƒe duƒoƒowo me, nyɔnuwo kple girls suewo tsɔa <strong>gaƒoƒo 2.5 yi 4 le ŋkeke ɖe sia ɖe me</strong> le ati ƒe xɔxɔ kple tsɔtsɔ me. Dɔ sia na nyɔnuwo dzudzɔa suku le xɔxɔ kple dziƒo ƒe suku me (DHS/EDS).",
    "<strong>Potentiel économique des foyers améliorés :</strong> La diffusion de foyers améliorés en terre/métal (type 'Econome') permet de réduire de <strong>40% à 55% la consommation de bois</strong>, libérant 1.5 heure par jour pour des activités économiques et économisant 15 000 à 25 000 FCFA/an par ménage.": "<strong>Dzoɖuɖu ƒe nuɖuɖu yeye ƒe ga ƒe viɖe:</strong> Foyer yeye si wɔ kple anyigba alo metal (abe 'Econome') ate ŋu aɖe ati ƒe zãdzãdzã <strong>tso 40% yi 55%</strong>, ana gaƒoƒo 1 le ŋkeke me na dɔwɔwɔ, eye aɖe FCFA 15,000 yi 25,000 le aƒeme ƒe ƒe me.",
    "<strong>Fiabilité et continuité de service (SAIDI/SAIFI) :</strong> Les données Banque Mondiale mesurent le raccordement physique mais ne capturent pas les délestages et micro-coupures du réseau CEET. Une intégration future de capteurs IoT sur les transformateurs est recommandée.": "<strong>Dɔwɔwɔ ƒe ŋutete kple edziɖuɖu (SAIDI/SAIFI):</strong> Banque Mondiale ƒe nyatakaka ɖea network ƒe kpɔɖeɖe fia, gake meɖea dzudzɔ kple vɔ̃ɖeɖe suewo le CEET network ŋu o. Ele be woatsɔ IoT sensorwo aɖe nɔnɔme le transformerwo ŋu le ŋgɔ.",
    "<strong>Informalité du charbonnage :</strong> Les volumes de bois prélevés sont calculés à partir de la démographie et des ratios d'usage moyen des ménages. Une campagne de pesée directe sur les grands axes (corridors Sokodé-Lomé, Kpalimé-Lomé) permettrait d'affiner l'estimation au niveau communal.": "<strong>Charcoal ƒe dɔwɔwɔ si mekpɔ se o:</strong> Woxlẽa ati ƒe nɔnɔme to ame ƒe xexlẽme kple aƒeme ƒe zãdzãdzã ƒe nɔnɔme me. Ati ƒe kɔkɔe xexlẽ le mɔ gãwo ŋu (Sokodé-Lomé, Kpalimé-Lomé) aɖe nɔnɔme ƒe nyateƒe dzi le kɔmuna me.",
    "<strong>Délimitation cadastrale des forêts :</strong> Les polygones géographiques ODEF nécessitent un recalage sur imagerie satellite Sentinel-2 récente pour identifier les zones exactes de défrichage agricole au sein des périmètres classés.": "<strong>Ɖaŋuwo ƒe anyigba ƒe kpɔɖeɖe:</strong> ODEF ƒe geographic polygons hiã be woatsɔ Sentinel-2 ƒe satellite foto yeye aɖo wo ƒe teƒe ŋu, be woanya teƒe siwo me agblewɔwɔ le ɖaŋuwo dome.",
    "Progression globale": "Dukɔ blibo ƒe yɔyɔ",
    "L'accès national est passé de": "Dukɔ blibo ƒe kpɔɖeɖe tso",
    "soit": "eye wò nye",
    "point/an": "akpa/ƒe",
    "Divergence Urbain-Rural": "Du gã kple duƒoƒo ƒe vovototo",
    "Milieu Urbain": "Du gã me",
    "Milieu Rural": "Duƒoƒo me",
    "Total National": "Dukɔ blibo",
    "Le milieu urbain atteint": "Du gã ƒe kpɔɖeɖe nye",
    "saturation": "yɔyɔ",
    "alors que le rural plafonne à": "gake duƒoƒo ƒe kpɔɖeɖe trɔ le",
    "Fossé record": "Vovototo gãtɔ",
    "L'écart territorial a doublé de": "Anyigba ƒe vovototo trɔ x2 tso",
    "laissant": "eye wòɖe",
    "de ruraux sans électricité": "duƒoƒo siwo meɖekɛtrisitii le o",
    "Pertes cumulées": "Bu ƒuƒoƒo",
    "Le Togo a perdu": "Togo bu",
    "de forêts en 31 ans": "ɖaŋuwo le ƒe 31 me",
    "du couvert de 1990": "1990 ƒe ɖaŋuwo ƒe nɔnɔme",
    "Rythme annuel": "Ƒe sia ƒe nɔnɔme",
    "Dégradation moyenne de": "Gbegble ƒe nɔnɔme le",
    "sous l'effet combiné du bois de feu, du charbonnage et de l'extension agricole": "ati, charcoal kple agble ƒe yɔyɔ ƒe nu ƒuƒoƒo ta",
    "Taux de boisement": "Ati ƒe nɔnɔme",
    "La couverture forestière est tombée de": "Ɖaŋuwo ƒe nɔnɔme dzo tso",
    "du territoire national": "dukɔ ƒe anyigba ŋu",
    "Stagnation absolue en milieu rural": "Nɔnɔme trɔ o le duƒoƒowo me",
    "Le taux d'accès aux combustibles propres n'est que de": "Dzoɖuɖu dzadzɛ ƒe kpɔɖeɖe nye ko",
    "des ménages ruraux cuisinent quotidiennement sur foyer ouvert au bois.": "le duƒoƒo ƒe aƒeme ɖua nu le ati ƒe dzo me le ŋkeke ɖe sia ɖe me.",
    "Usage urbain": "Du gã ƒe zãzã",
    "Même à Lomé et dans les centres urbains": "Le Lomé kple du gãwo hã",
    "l'accès propre ne dépasse pas": "dzoɖuɖu dzadzɛ meɖu o wu",
    "la majorité des citadins utilise le charbon de bois": "du gã me ame geɖewo zãa charcoal",
    "pour des raisons de coût et d'habitudes culinaires": "le ga kple nuɖuɖu ƒe nɔnɔme ta",
    "millions de Togolais</strong> sont exposés quotidiennement aux particules fines": "million Togo ƒe ame</strong> le PM2.5 ƒe ŋusẽ me le ŋkeke ɖe sia ɖe me",
    "décès prématurés par an</strong> au Togo sont causés par la pollution de l'air intérieur": "ku siwo va ŋkeke me le ƒe ɖe sia ɖe me</strong> tso aƒeme ƒe yame ƒe vɔ̃ le Togo",
    "L'Agriculture (AFAT)</strong> est le premier contributeur": "Agble (AFAT)</strong> nye nu si gãtɔ tsɔa nu kpe ɖe eme",
    "lié aux fermentations entériques du cheptel et à la gestion des sols.": "eƒe nɔnɔme tso lãwo ƒe nuɖuɖu kple anyigba ƒe dɔwɔwɔ gbɔ.",
    "Le secteur Énergie</strong> représente": "Energi ƒe akpa</strong> tsɔa",
    "des rejets, dominé par le transport et la production thermique.": "ƒe nusiwo, eye mɔzɔzɔ kple thermal production le ŋgɔ.",
    "Les <strong>Déchets</strong> représentent": "<strong>Nuɖuɖu ƒe kekeli</strong> tsɔa",
    "des rejets ; la méthanisation reste un levier potentiel.": "ƒe nusiwo; methane ƒe yɔyɔ ate ŋu awɔ dɔ.",
    "En réalité, la coupe non-durable engendre": "Le nyateƒe me, ati ƒe dzadza si meɖu o na",
    "non comptabilisées dans l'inventaire officiel.": "si womexẽ le dukɔ ƒe xexlẽme me o.",
    "Cible ODD 7.1 (100%)": "ODD 7.1 ƒe taɖodzinu (100%)",
    "Forêt 1990": "Ɖaŋuwo 1990",
    "Forêt 2021": "Ɖaŋuwo 2021",
    "Perte nette cumulée": "Bu ƒuƒoƒo",
    "Population totale (M)": "Ame ƒe xexlẽme (M)",
    "Cuisant au bois/charbon (M)": "Ame siwo ɖua kple ati/charcoal (M)",
    "Décès évitables/an (x100)": "Ku si woate ŋu aɖe le ƒe me (x100)",
    "Pilier 1 — Électrification Rurale Décentralisée (Hors-Réseau)": "Akpa 1 — Duƒoƒo ƒe ɖekɛtrisitii (network me o)",
    "Pilier 2 — Révolution de la Cuisson Propre & Substitution du Bois": "Akpa 2 — Dzoɖuɖu dzadzɛ kple ati ƒe ɖeɖe",
    "Pilier 3 — Sanctuarisation & Restauration des 53 Forêts Classées": "Akpa 3 — Ɖaŋu siwo wɔa ŋuɖoɖo 53 ƒe kpɔɖeɖe kple gbugbɔgã",
    "Pilier 4 — Finance Climat, Crédits Carbone & Gouvernance": "Akpa 4 — Yame ƒe ga, carbon credit kple dziɖuɖu",
    "Pilier 5 — Adaptation Climatique & Efficacité Énergétique": "Akpa 5 — Yame ƒe ŋgɔyiyi kple energi ƒe ŋusẽ",
    "Émissions par type de gaz (2018)": "Yame ƒe nusiwo le vovo me (2018)",
    "CO₂ historique du secteur électrique 1970-2022 (EDGAR)": "Ɖekɛtrisitii ƒe CO₂ ƒe ƒeƒe 1970-2022 (EDGAR)",
    "Matrice Coût-Bénéfice des 3 trajectoires": "Ga kple viɖe ƒe ƒuƒoƒo le mɔ etɔ̃ ŋu",
    "Plan d'Action Stratégique 2026-2030 — 5 Piliers Opérationnels": "Dɔwɔɖo ƒe ɖoɖo 2026-2030 — dɔ ƒe akpa 5",
})

PHRASES["en"].update({
    "Mix énergétique & potentiel solaire": "Energy mix & solar potential",
    "Gisement solaire GHI moyen (NASA POWER)": "Average solar GHI resource (NASA POWER)",
    "Comparaison du potentiel solaire — 5 villes représentatives": "Solar potential comparison — 5 representative cities",
    "GHI moyen (kWh/m²/jour)": "Average GHI (kWh/m²/day)",
    "Accès aux combustibles propres": "Clean cooking access",
    "Comparaison des graphiques du rapport": "Report chart comparison",
    "Couvert forestier (km²)": "Forest cover (km²)",
    "Avant 1960": "Before 1960",
    "1960-1980": "1960-1980",
    "Après 1980": "After 1980",
    "Date inconnue": "Unknown date",
    "Tmin moyenne (°C)": "Average Tmin (°C)",
    "Tmax moyenne (°C)": "Average Tmax (°C)",
    "Tmin/Tmax moyennes — 10 stations ANAMET (2013-2019)": "Average Tmin/Tmax — 10 ANAMET stations (2013-2019)",
    "GHI minimum": "Minimum GHI",
    "GHI maximum": "Maximum GHI",
    "Écart Nord-Sud": "North-South difference",
    "Gradient solaire et planification photovoltaïque": "Solar gradient and photovoltaic planning",
    "Dapaong présente le meilleur gisement solaire": "Dapaong has the strongest solar resource",
    "POTENTIEL SOLAIRE": "SOLAR POTENTIAL",
    "villes représentatives": "representative cities",
    "Aucune ville représentative ne correspond aux régions sélectionnées.": "No representative city matches the selected regions.",
    "Total": "Total",
    "Banque mondiale — accès à l'électricité, cuisson propre et couvert forestier.": "World Bank — electricity access, clean cooking and forest cover.",
    "Banque mondiale et OWID — benchmark régional de l'électrification.": "World Bank and OWID — regional electrification benchmark.",
    "Banque mondiale — cuisson propre ; couvert forestier ; estimation sanitaire indicative.": "World Bank — clean cooking; forest cover; indicative health estimate.",
    "CCNUCC 2018, EDGAR et OWID — inventaire des émissions et comparaisons régionales.": "UNFCCC 2018, EDGAR and OWID — emissions inventory and regional comparisons.",
    "ANAMET 2013-2019 — températures mensuelles de 10 stations.": "ANAMET 2013-2019 — monthly temperatures from 10 stations.",
    "ODEF / Data Lab Togo — registre des 53 forêts classées et géométries SIG.": "ODEF / Togo Data Lab — register of 53 classified forests and GIS geometries.",
    "NASA POWER — irradiation GHI moyenne des villes représentatives.": "NASA POWER — average GHI irradiation for representative cities.",
    "Source": "Source",
    "Banque mondiale — séries d'accès à l'électricité ; Banque mondiale et OWID — benchmark régional.": "World Bank — electricity access series; World Bank and OWID — regional benchmark.",
    "Exporter l'inventaire GES filtré (CSV)": "Export filtered GHG inventory (CSV)",
    "Exporter les températures filtrées (CSV)": "Export filtered temperatures (CSV)",
    "Exporter le potentiel solaire (CSV)": "Export solar potential (CSV)",
    "Scénarios illustratifs : hypothèses de planification, non prévisions économétriques.": "Illustrative scenarios: planning assumptions, not econometric forecasts.",
})

PHRASES["ee"].update({
    "Mix énergétique & potentiel solaire": "Ŋusẽ ƒe nɔnɔme kple solar ƒe viɖe",
    "Gisement solaire GHI moyen (NASA POWER)": "Solar GHI ƒe nɔnɔme (NASA POWER)",
    "Comparaison du potentiel solaire — 5 villes représentatives": "Solar ƒe viɖe ƒe ƒuƒoƒo — du 5 siwo fia nɔnɔme",
    "GHI moyen (kWh/m²/jour)": "GHI ƒe nɔnɔme (kWh/m²/ŋkeke)",
    "Accès aux combustibles propres": "Dzoɖuɖu dzadzɛ ƒe kpɔɖeɖe",
    "Comparaison des graphiques du rapport": "Report ƒe grafikwo ƒe ƒuƒoƒo",
    "Couvert forestier (km²)": "Ɖaŋuwo ƒe nɔnɔme (km²)",
    "Avant 1960": "Hafi 1960",
    "1960-1980": "1960-1980",
    "Après 1980": "Le 1980 megbe",
    "Date inconnue": "Ŋkeke menya o",
    "Tmin moyenne (°C)": "Tmin ƒe nɔnɔme (°C)",
    "Tmax moyenne (°C)": "Tmax ƒe nɔnɔme (°C)",
    "Tmin/Tmax moyennes — 10 stations ANAMET (2013-2019)": "Tmin/Tmax ƒe nɔnɔme — ANAMET station 10 (2013-2019)",
    "GHI minimum": "GHI ƒe sue ŋutɔ",
    "GHI maximum": "GHI ƒe gã ŋutɔ",
    "Écart Nord-Sud": "Anyiehe-kple-dziƒo ƒe vovototo",
    "Gradient solaire et planification photovoltaïque": "Solar ƒe vovototo kple photovoltaic ƒe ɖoɖo",
    "Dapaong présente le meilleur gisement solaire": "Dapaong ƒe solar ƒe nɔnɔme le ŋutɔ",
    "POTENTIEL SOLAIRE": "SOLAR ƑE VIƉE",
    "villes représentatives": "du siwo fia nɔnɔme",
    "Aucune ville représentative ne correspond aux régions sélectionnées.": "Du siwo fia nɔnɔme dometɔ aɖeke mesɔ le nutome siwo tia la me o.",
    "Total": "Katã",
    "Banque mondiale — accès à l'électricité, cuisson propre et couvert forestier.": "World Bank — ɖekɛtrisitii, dzoɖuɖu dzadzɛ kple ɖaŋuwo ƒe nɔnɔme.",
    "Banque mondiale et OWID — benchmark régional de l'électrification.": "World Bank kple OWID — nutomewo ƒe ɖekɛtrisitii ƒe ƒuƒoƒo.",
    "Banque mondiale — cuisson propre ; couvert forestier ; estimation sanitaire indicative.": "World Bank — dzoɖuɖu dzadzɛ, ɖaŋuwo ƒe nɔnɔme kple lãme ƒe xexlẽme.",
    "CCNUCC 2018, EDGAR et OWID — inventaire des émissions et comparaisons régionales.": "UNFCCC 2018, EDGAR kple OWID — yame ƒe nusiwo ƒe xexlẽme kple nutomewo ƒe ƒuƒoƒo.",
    "ANAMET 2013-2019 — températures mensuelles de 10 stations.": "ANAMET 2013-2019 — ɣeyiɣi ƒe kekeli le station 10 me.",
    "ODEF / Data Lab Togo — registre des 53 forêts classées et géométries SIG.": "ODEF / Togo Data Lab — ɖaŋu siwo wɔa ŋuɖoɖo 53 kple GIS ƒe nɔnɔme.",
    "NASA POWER — irradiation GHI moyenne des villes représentatives.": "NASA POWER — solar GHI ƒe nɔnɔme le du siwo fia nɔnɔme ŋu.",
    "Source": "Teƒe si tso",
    "Banque mondiale — séries d'accès à l'électricité ; Banque mondiale et OWID — benchmark régional.": "World Bank — ɖekɛtrisitii ƒe mɔ; World Bank kple OWID — nutomewo ƒe ƒuƒoƒo.",
    "Exporter l'inventaire GES filtré (CSV)": "Tɔ GES ƒe xexlẽme (CSV)",
    "Exporter les températures filtrées (CSV)": "Tɔ kekeli ƒe nyatakaka (CSV)",
    "Exporter le potentiel solaire (CSV)": "Tɔ solar ƒe nɔnɔme (CSV)",
    "Scénarios illustratifs : hypothèses de planification, non prévisions économétriques.": "Nɔnɔme siwo fia mɔ: ɖoɖo ƒe nɔnɔme, menye xexlẽme ƒe ŋgɔyiyi o.",
})

def localize(value: str) -> str:
    """Traduit les libellés connus, y compris lorsqu'ils sont dans un texte HTML."""
    if LANG == "fr" or not isinstance(value, str):
        return value
    translations = PHRASES.get(LANG, {})
    translated = translations.get(value, value)
    if translated == value:
        for source, target in sorted(translations.items(), key=lambda item: len(item[0]), reverse=True):
            if source in translated:
                translated = translated.replace(source, target)
    return translated


def source_caption(source: str):
    """Affiche la source principale sous un groupe de visualisations."""
    st.markdown(
        f'<div class="source-caption"><strong>{localize("Source")} :</strong> '
        f'{localize(source)}</div>',
        unsafe_allow_html=True,
    )


RECOMMENDATIONS_I18N = {
    "en": {
        "S1": "Solar hybrid mini-grids (50-200 kWp): suitable for off-grid villages of 200 to 2,000 inhabitants. LCOE: $0.18-0.24/kWh. Target: 2,000 localities.",
        "S2": "PAYG Solar Home Systems: for isolated hamlets under 200 inhabitants. Cost: $5-8/month over 36 months through mobile money. Target: 500,000 kits by 2030.",
        "S3": "CEET grid densification: prioritise paved corridors and the outskirts of secondary cities such as Kara, Sokodé, Atakpamé and Kpalimé.",
        "A1": "Deploy 2,000 solar mini-grids in canton centres and villages above 250 inhabitants, prioritising Savanes, Kara and Plateaux.",
        "A2": "Scale the CIZO+ PAYG programme to 500,000 kits by 2030 through a guarantee fund for off-grid operators.",
        "A3": "Connect all rural health centres and colleges to solar power for vaccine refrigeration and educational lighting.",
        "A4": "Train 2,500 certified solar technicians across the five regions to ensure long-term maintenance.",
        "B1": "Distribute one million certified improved cookstoves in four years, with a 70% subsidy for vulnerable rural households.",
        "B2": "Expand LPG access in semi-urban and rural areas by subsidising the initial cylinder deposit for vulnerable households.",
        "B3": "Develop agricultural-residue briquettes and biodigesters for school canteens and small businesses.",
        "C1": "Update management plans for the 53 classified forests, starting with the 20 forests in Plateaux under greatest pressure.",
        "C2": "Plant 10,000 km of live hedges and agroforestry buffers around protected areas.",
        "C3": "Create community forest brigades equipped with geolocated digital alerts to stop illegal charcoal production.",
        "D1": "Mobilise a $1.5 billion climate facility combining concessional funds and private investment.",
        "D2": "Value emission reductions under Article 6 of the Paris Agreement to co-finance solar and forest programmes.",
        "D3": "Create a one-stop rural electrification office within AT2ER to shorten off-grid licensing procedures.",
        "E1": "Introduce natural-ventilation and roof-insulation standards for public buildings to limit cooling demand.",
        "E2": "Deploy 10,000 individual and collective solar pumps in Savanes and Kara to strengthen agricultural resilience.",
    },
    "ee": {
        "S1": "Ɖekɛtrisitii ƒe mini-grid siwo le ɣeyiɣi ƒe 50-200 kWp: wo nye vɔ̃ɖeɖe na duƒoƒo siwo me grid mele o.",
        "S2": "PAYG Solar Home Systems: na duƒoƒo siwo le afima. Woate ŋu axɔ wo kple ga sue sue le mobile money dzi.",
        "S3": "CEET ƒe grid ƒe gãɖeɖe: dzi ɖo mɔ gãwo kple du siwo le dzidzi me.",
        "A1": "Ɖo 2,000 solar mini-grid le duƒoƒowo me, neɖo ŋku Savanes, Kara kple Plateaux ŋu.",
        "A2": "Ɖe CIZO+ PAYG ƒe dɔwɔwɔ me va 500,000 kits hafi 2030.",
        "A3": "Ɖo ɖekɛtrisitii le duƒoƒo ƒe lãme-kpɔlawo kple sukuwo me, na lãme-kpɔkpɔ kple nusɔsrɔ̃.",
        "A4": "Fia 2,500 solar ƒe dɔwɔla siwo xɔ se le nutome akpa 5 me, be woakpɔ eɖuɖu ɖa.",
        "B1": "Ɖe dzoɖuɖu ƒe afɔɖeɖe dzadzɛ 1 million le ƒe 4 me, kple kpekpeɖeŋu na ame siwo hiã.",
        "B2": "Na ame siwo le duƒoƒowo me be woakpɔ GPL to xɔxɔ ƒe kpekpeɖeŋu me.",
        "B3": "Wɔ agble ƒe nuɖuɖuwo ƒe briquette kple biodigester na suku ƒe nuɖuɖuwo.",
        "C1": "Ɖo ɖaŋu 53 ƒe kpɔɖeɖe ƒe ɖoɖowo, dzɔ etɔ̃ le Plateaux ƒe ɖaŋu 20 siwo hiã ŋutɔ.",
        "C2": "Ɖe agroforestry ƒe afɔɖeɖe kple ave 10,000 km le protected areas ƒe ŋgɔ.",
        "C3": "Wɔ duƒoƒo ƒe ɖaŋu-kpɔla ƒe ha siwo ate ŋu aɖo nyatakaka to digital geolocation me.",
        "D1": "Ɖo klimati ƒe ga ƒuƒoƒo $1.5 billion, kple concessional funds kple private investment.",
        "D2": "Zã Article 6 ƒe emisio ƒe ɖeɖeɖe be woakpe ɖe solar kple ɖaŋuwo ŋu.",
        "D3": "Wɔ rural electrification ƒe office ɖeka le AT2ER me be licensing ƒe mɔ naɖi.",
        "E1": "Ɖo ventilation kple xɔ ƒe ɖeɖe ƒe se le dukɔ ƒe xɔwo ŋu be cooling ƒe hiã naɖi.",
        "E2": "Ɖo solar pump 10,000 le Savanes kple Kara be agblewɔwɔ nasẽ.",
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
SVG_LEAF = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#14877D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19.8 2c1 4 .5 6.5-2.5 9.5C15 13.5 12 14 11 20Z"></path><path d="M2 21c0-3 1.85-5.36 5.08-6"></path></svg>"""
SVG_FIRE = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#D9622B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"></path></svg>"""
SVG_DROP = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"></path></svg>"""
SVG_TREE = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#14877D" stroke-width="2.2" stroke-linecap="round" style="vertical-align:middle;margin-right:5px;"><path d="M10 10v.2A3 3 0 1 1 5.6 7 3 3 0 0 1 10 10Zm0 0v-.2A3 3 0 1 0 5.6 13 3 3 0 0 0 10 10Zm0 0v10"/><path d="M12 22v-8"/><path d="M9 22h6"/></svg>"""
SVG_THERMO = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#D9622B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4 4 0 1 0 5 0z"></path></svg>"""
SVG_FACTORY = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#D9622B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M2 20V8l5 4V8l5 4V8l5 4V4h3v16Z"/><path d="M6 16h2"/><path d="M11 16h2"/><path d="M16 16h2"/></svg>"""
SVG_MAP = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg>"""
SVG_BULB = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F4B400" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8a6 6 0 0 0-12 0c0 1.31.5 2.5 1.5 3.5.76.76 1.23 1.52 1.41 2.5"/></svg>"""
SVG_BAR = """<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:6px;"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>"""
SVG_TARGET = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0B4F4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;margin-right:5px;"><circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle></svg>"""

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
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- Chargement des données
@st.cache_data
def load_data(data_version=None):
    with DATA.open() as f:
        return json.load(f)


@st.cache_data
def load_cities():
    return json.loads((AST / "cities.json").read_text())


@st.cache_data
def load_protected_geojson():
    return json.loads((AST / "protected_areas.geojson").read_text())


data = load_data(DATA.stat().st_mtime_ns)
kpis = data["kpis"]
series = kpis["series"]
emissions = pd.DataFrame(data["emissions"])
temperatures = pd.DataFrame(data["temperatures"])
protected_areas = pd.DataFrame(data["protected_areas"])
renewables = pd.DataFrame(data["renewables"])
co2_energy = pd.DataFrame(data["co2_energy"])
regional_benchmark = pd.DataFrame(data.get("regional_benchmark", []))
solar_potential = data.get("solar_potential", {})
cities = load_cities()
pa_geo = load_protected_geojson()

# ---------------------------------------------------------------- Helpers & Plotly Styling
def style_figure(fig, height=360):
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


def chart_insight(title: str, bullets: list[str], key_stat: str | None = None, badge: str = "ANALYSE DATA"):
    """Composant visuel d'interprétation analytique sous un graphique (charte Togo AI Lab)."""
    title = localize(title)
    bullets = [localize(b) for b in bullets]
    key_stat = localize(key_stat) if key_stat else key_stat
    badge = localize(badge)
    stat_html = f'<div class="insight-stat-pill">{key_stat}</div>' if key_stat else ""
    bullets_html = "".join([f"<li>{b}</li>" for b in bullets])
    
    st.markdown(f"""
    <div class="insight-card">
      <div class="insight-header">
        <div class="insight-title-group">
          <span class="insight-badge">{badge}</span>
          <span class="insight-title">{title}</span>
        </div>
        {stat_html}
      </div>
      <div class="insight-body">
        <ul>
          {bullets_html}
        </ul>
      </div>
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


def bar(x, y, color, height=320, text=None):
    x_labels = [localize(value) if isinstance(value, str) else value for value in x]
    fig = go.Figure(go.Bar(
        x=x_labels, y=y, marker_color=color, text=text or y,
        textposition="auto" if text is None else "outside",
        hovertemplate="<b>%{x}</b> : %{y}<extra></extra>",
    ))
    fig.update_layout(height=height, margin=dict(t=25, r=15, b=25, l=40), showlegend=False)
    return style_figure(fig, height=height)


def line_multi(years, series_dict, colors, height=360, yaxis_title=""):
    fig = go.Figure()
    for (name, vals), col in zip(series_dict.items(), colors):
        series_name = localize(name)
        fig.add_trace(go.Scatter(
            x=years, y=vals, mode="lines+markers",
            name=series_name, line=dict(color=col, width=2.8),
            marker=dict(size=6),
            hovertemplate=f"<b>{series_name}</b> (%{{x}}) : <b>%{{y}}</b><extra></extra>",
        ))
    fig.update_layout(height=height, margin=dict(t=25, r=15, b=35, l=40),
                      yaxis_title=localize(yaxis_title), legend=dict(orientation="h", y=-0.16))
    return style_figure(fig, height=height)


def pie(labels, values, colors, height=320, title=""):
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=.42,
        marker_colors=colors,
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b> : %{value} (%{percent})<extra></extra>",
    ))
    fig.update_layout(height=height, margin=dict(t=25, r=15, b=25, l=15),
                      title_text=localize(title), title_font=dict(size=13, color=C_TEAL))
    return style_figure(fig, height=height)


def render_folium(fmap, height=520):
    html = fmap.get_root().render()
    html = html.replace(
        "</head>",
        f"<style>html,body{{margin:0;padding:0;width:100%;height:{height}px;overflow:hidden}}.folium-map{{width:100%!important;height:{height}px!important}}</style></head>",
        1,
    )
    st.components.v1.html(html, height=height + 6)


# ---------------------------------------------------------------- Hero Banner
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
st.sidebar.markdown(f"""
<div class="sidebar-brand">
  <div class="sidebar-kicker">TOGO AI LAB · {"DÉFI 2" if LANG == "fr" else "CHALLENGE 2" if LANG == "en" else "ƉEKƆ̃ 2"}</div>
  <h2>{tx("sidebar_title")}</h2>
  <p>{tx("sidebar_desc")}</p>
</div>
<div class="sidebar-label">{tx("filters")}</div>
""", unsafe_allow_html=True)

annee_elec = st.sidebar.slider(
    tx("year_filter"),
    min_value=int(min(series["elec_total"], key=lambda p: p["year"])["year"]),
    max_value=int(max(series["elec_total"], key=lambda p: p["year"])["year"]),
    value=int(max(series["elec_total"], key=lambda p: p["year"])["year"]),
    step=1,
    key="filter_year",
)

regions_disp = ["Maritime", "Plateaux", "Centrale", "Kara", "Savanes"]
selected_regions = st.sidebar.multiselect(
    tx("regions"),
    regions_disp,
    default=regions_disp,
    help=tx("regions_help"),
    key="filter_regions",
)
if not selected_regions:
    selected_regions = regions_disp

station_options = sorted(temperatures["ville"].dropna().unique().tolist())
selected_stations = st.sidebar.multiselect(
    tx("stations"),
    station_options,
    default=station_options,
    help=tx("stations_help"),
    key="filter_stations",
)
if not selected_stations:
    selected_stations = station_options

gaz_options = sorted(g for g in emissions["type_gaz"].unique() if g != "Total")
selected_gaz = st.sidebar.multiselect(
    tx("gases"), gaz_options, default=gaz_options,
    key="filter_gaz",
)

sector_options = sorted(
    s for s in emissions["secteur"].dropna().unique().tolist() if s != "Total"
)
selected_sectors = st.sidebar.multiselect(
    tx("sectors"),
    sector_options,
    default=sector_options,
    help=tx("sectors_help"),
    key="filter_sectors",
)
if not selected_sectors:
    selected_sectors = sector_options

if st.sidebar.button(tx("reset"), icon=":material/refresh:", width="stretch"):
    for key in ("filter_year", "filter_regions", "filter_stations", "filter_gaz", "filter_sectors"):
        st.session_state.pop(key, None)
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption(
    f"{len(protected_areas)} {tx('forests_caption')}\n\n"
    f"{len(temperatures['ville'].unique())} {tx('cities_caption')}\n\n"
    f"6 {tx('datasets_caption')}"
)
st.sidebar.markdown(
    '<p style="font-size:11px;color:rgba(255,255,255,0.7);">Données ouvertes : '
    '<a href="https://datalab.gouv.tg" target="_blank" style="color:#F4B400;">datalab.gouv.tg</a></p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- Indicateurs dynamiques
def get_value_at_year(series_list, year):
    closest = min(series_list, key=lambda p: abs(p["year"] - year))
    return closest["value"]


elec_total_1998 = get_value_at_year(series["elec_total"], 1998)
elec_urbain_1998 = get_value_at_year(series["elec_urbain"], 1998)
elec_gap_1998 = get_value_at_year(series["elec_gap"], 1998)
forest_year_span = max(
    max(p["year"] for p in series["forest_km2"]) - min(p["year"] for p in series["forest_km2"]),
    1,
)
forest_loss_annual = kpis["forest_loss_km2"] / forest_year_span
forest_pct_1990 = kpis["forest_1990_km2"] / kpis["land_km2"] * 100

temperature_means = temperatures.groupby(["ville", "type_temp"])["value"].mean().unstack()
temperature_means = temperature_means.rename(columns={
    "Températures minimales": "tmin",
    "Températures maximales": "tmax",
})
temperature_means["tmean"] = (temperature_means["tmin"] + temperature_means["tmax"]) / 2
hot_city = temperature_means["tmax"].idxmax()
cool_city = temperature_means["tmean"].idxmin()
max_observed_temp = temperatures.loc[
    temperatures["type_temp"].str.contains("maxim", case=False, na=False), "value"
].max()
lome_tmax = temperature_means.loc["Lomé", "tmax"]
hot_tmax = temperature_means.loc[hot_city, "tmax"]
temperature_gradient = hot_tmax - lome_tmax


elec_total_y = get_value_at_year(series["elec_total"], annee_elec)
elec_urbain_y = get_value_at_year(series["elec_urbain"], annee_elec)
elec_rural_y = get_value_at_year(series["elec_rural"], annee_elec)
elec_gap_y = elec_urbain_y - elec_rural_y
pop_non_elec_y = (1 - elec_total_y / 100) * kpis["pop_total"]
elec_annual_gain = (elec_total_y - elec_total_1998) / max(annee_elec - 1998, 1)

# ---------------------------------------------------------------- 9 Onglets canoniques
tabs = st.tabs(TRANSLATIONS["tabs"][LANG])

# =================================================================
# 1. VUE D'ENSEMBLE
# =================================================================
with tabs[0]:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(f"{localize('Accès électricité')} ({annee_elec})", f"{elec_total_y:.1f} %",
              delta=f"+{(elec_total_y-elec_total_1998):.1f} pts vs 1998", help="Banque Mondiale — 1998-2022")
    c2.metric(f"{localize('Population')} (2023)", f"{kpis['pop_total']/1e6:.2f} M",
              delta=f"Urbain {kpis['pop_urbain_pct']:.0f}% · Rural {kpis['pop_rural_pct']:.0f}%", delta_color="off")
    c3.metric(localize("Surface forêt"), f"{kpis['forest_km2']:,.0f} km²",
              delta=f"-{kpis['forest_loss_pct']:.1f}% depuis 1990", delta_color="inverse")
    c4.metric(localize("Part renouvelables"), f"{kpis['ren_final']:.1f} %",
              delta="dont 92% biomasse brute", delta_color="off")
    c5.metric(localize("PIB/habitant"), f"{kpis['gdp_pc']:,.0f} $",
              delta=f"Croissance +{kpis['gdp_growth']:.1f}% (2023)", delta_color="normal")

    section_h("Trajectoires comparées 1990-2023 — Électricité vs Couvert Forestier")
    c1, c2 = st.columns(2)
    with c1:
        years = [p["year"] for p in series["elec_total"]]
        s = {
            "Total national": [p["value"] for p in series["elec_total"]],
            "Urbain": [p["value"] for p in series["elec_urbain"]],
            "Rural": [p["value"] for p in series["elec_rural"]],
        }
        fig = line_multi(years, s, [C_TEAL, C_TURQ, C_ORG], yaxis_title="% population")
        fig.update_layout(title_text=localize("Accès à l'électricité (% population)"))
        st.plotly_chart(fig, width="stretch")
        
        chart_insight(
            title="Fracture territoriale croissante dans l'électrification",
            bullets=[
                f"<strong>Progression globale :</strong> L'accès national est passé de {elec_total_1998:.1f}% (1998) à <strong>{elec_total_y:.1f}% (2022)</strong>, soit +{elec_annual_gain:.1f} point/an.",
                f"<strong>Divergence Urbain-Rural :</strong> Le milieu urbain atteint <strong>{elec_urbain_y:.1f}%</strong> (écart de {elec_urbain_y - elec_urbain_1998:.1f} pts depuis 1998), alors que le rural plafonne à <strong>{elec_rural_y:.1f}%</strong>.",
                f"<strong>Fossé record :</strong> L'écart territorial est passé de {elec_gap_1998:.1f} pts en 1998 à <strong>{elec_gap_y:.1f} points</strong> en 2022, laissant <strong>{pop_non_elec_y/1e6:.2f} millions</strong> de personnes sans électricité.",
            ],
            key_stat=f"Écart : {elec_gap_y:.0f} pts",
            badge="DIAGNOSTIC ÉLEC",
        )
    with c2:
        years_f = [p["year"] for p in series["forest_km2"]]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=years_f, y=[p["value"] for p in series["forest_km2"]],
            mode="lines+markers", name="Surface forêt",
            line=dict(color=C_TURQ, width=2.8),
            fill="tozeroy", fillcolor="rgba(20,135,125,0.15)",
            hovertemplate="<b>Année %{x}</b> : %{y:,.0f} km²<extra></extra>",
        ))
        fig = style_figure(fig)
        fig.update_layout(title_text=localize("Surface forestière (km²)"), yaxis_title="km²", showlegend=False)
        st.plotly_chart(fig, width="stretch")
        
        chart_insight(
            title="Érosion continue du capital forestier national",
            bullets=[
                f"<strong>Pertes cumulées :</strong> Le Togo a perdu <strong>{kpis['forest_loss_km2']:,.0f} km²</strong> de forêts entre 1990 et 2021 (-{kpis['forest_loss_pct']:.1f}% du couvert de 1990).",
                f"<strong>Rythme annuel :</strong> La baisse moyenne est d'environ <strong>~{forest_loss_annual:,.0f} km²/an</strong>, sous l'effet combiné du bois de feu, du charbonnage et de l'extension agricole.",
                f"<strong>Taux de boisement :</strong> La couverture forestière est passée d'environ <strong>{forest_pct_1990:.1f}% à {kpis['forest_pct']:.1f}%</strong> du territoire national.",
            ],
            key_stat=f"-{kpis['forest_loss_pct']:.1f}% forêt",
            badge="DIAGNOSTIC FORÊT",
        )

    section_h("Répartition régionale & Diagnostic de vulnérabilité", SVG_TREE)
    pa_count = protected_areas["region"].value_counts()
    c1, c2, c3, c4, c5 = st.columns(5)
    for col, region in zip([c1, c2, c3, c4, c5], regions_disp):
        n = pa_count.get(region, 0)
        col.metric(region, f"{n} forêts",
                   delta=f"{n/len(protected_areas)*100:.0f}% du patrimoine" if n > 0 else "0%",
                   delta_color="off")

    interpretation(
        "<strong>Conclusion stratégique :</strong> Le Togo fait face à un double défi structurel : "
        "combler un retard d'électrification rurale de 71 points tout en stoppant la déforestation "
        "engendrée par la dépendance au bois-énergie (99% en milieu rural). Les solutions décentralisées "
        "(mini-grids solaires, foyers améliorés, GPL subventionné) sont les leviers majeurs pour agir simultanément."
    )
    source_caption("Banque mondiale — accès à l'électricité, cuisson propre et couvert forestier.")

# =================================================================
# 2. ACCÈS À L'ÉLECTRICITÉ
# =================================================================
with tabs[1]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Accès national"), f"{elec_total_y:.1f} %", delta=f"+{(elec_total_y-elec_total_1998):.1f} pts vs 1998", delta_color="normal")
    c2.metric(localize("Accès urbain"), f"{elec_urbain_y:.1f} %", delta="saturation proche (96.5%)", delta_color="off")
    c3.metric(localize("Accès rural"), f"{elec_rural_y:.1f} %", delta=f"gap critique : {elec_gap_y:.0f} pts", delta_color="inverse")
    c4.metric(localize("Sans électricité"), f"{pop_non_elec_y/1e6:.2f} M hab.", delta="à raccorder d'ici 2030", delta_color="inverse")

    section_h("Trajectoire historique d'électrification 1998-2022", SVG_BOLT)
    years = [p["year"] for p in series["elec_total"]]
    s = {
        "Total National": [p["value"] for p in series["elec_total"]],
        "Milieu Urbain": [p["value"] for p in series["elec_urbain"]],
        "Milieu Rural": [p["value"] for p in series["elec_rural"]],
    }
    fig = line_multi(years, s, [C_TEAL, C_TURQ, C_ORG], height=380, yaxis_title="% de la population")
    fig.add_shape(type="line", x0=1998, x1=2022, y0=100, y1=100,
                  line=dict(color=C_GOLD, width=1.5, dash="dash"))
    fig.add_annotation(x=2020, y=100, text="Cible ODD 7.1 (100%)", showarrow=False,
                       font=dict(color=C_GOLD, size=11), yanchor="bottom")
    st.plotly_chart(fig, width="stretch")

    chart_insight(
        title="Dynamique temporelle et points d'inflexion",
        bullets=[
            "<strong>Phase 1 (1998-2016) — Extension conventionnelle :</strong> Croissance modérée (+1.1 pt/an national) axée sur le réseau filaire moyenne/basse tension CEET dans les pôles urbains.",
            "<strong>Phase 2 (2017-2022) — Accélération post-CIZO :</strong> Le lancement de l'initiative présidentielle CIZO (kits solaires PAYG) a permis au rural de passer de 18% à 25%, mais l'extension du réseau centralisé montre ses limites géographiques.",
            "<strong>Défi 2030 :</strong> Pour atteindre 100% en 2030, le rythme d'électrification rurale doit passer de <strong>+0.9 pt/an à +10.7 pts/an</strong>, soit une accélération d'un facteur 12 impossible sans solutions hors-réseau (mini-grids + SHS PAYG).",
        ],
        key_stat="Accélération x12 requise",
        badge="ANALYSE DU RYTHME",
    )

    c1, c2 = st.columns(2)
    with c1:
        section_h("Évolution du fossé d'accès Urbain - Rural (points)", SVG_BAR)
        gap_years = [p["year"] for p in series["elec_gap"]]
        gap_vals = [p["value"] for p in series["elec_gap"]]
        fig_gap = bar(gap_years, gap_vals, C_ORG, height=330, text=[f"{v:.0f}" for v in gap_vals])
        fig_gap.update_layout(yaxis_title=localize("Écart (points de %)"))
        st.plotly_chart(fig_gap, width="stretch")

        chart_insight(
            title="Mécanisme du décrochage territorial",
            bullets=[
                f"Le fossé est passé de <strong>{elec_gap_1998:.1f} pts en 1998 à {elec_gap_y:.1f} pts en 2022</strong>.",
                "Coût marginal d'extension du réseau filaire CEET en zone rurale : <strong>~1 500 $ à 2 500 $/ménage</strong> (habitat dispersé) vs <strong>~350 $/ménage</strong> en zone urbaine.",
                "Les mini-grids solaires réduisent ce coût à <strong>~450-700 $/ménage</strong>.",
            ],
            key_stat="Pic à 71.5 pts",
            badge="ANALYSE DU GAP",
        )
    with c2:
        section_h("Benchmark régional — Taux d'électrification 2022", SVG_TARGET)
        if not regional_benchmark.empty:
            bench_sorted = regional_benchmark.sort_values("elec_access_pct", ascending=True)
            colors_b = [C_TEAL if c == "Togo" else C_TURQ if v > 50 else C_MUTED
                        for c, v in zip(bench_sorted["country"], bench_sorted["elec_access_pct"])]
            fig_b = bar(bench_sorted["country"], bench_sorted["elec_access_pct"], colors_b,
                        height=330, text=[f"{v:.1f}%" for v in bench_sorted["elec_access_pct"]])
            fig_b.update_layout(yaxis_title=localize("% d'accès électricité"))
            st.plotly_chart(fig_b, width="stretch")

            chart_insight(
                title="Positionnement du Togo dans la CEDEAO",
                bullets=[
                    "Le Togo (<strong>57.2%</strong>) devance nettement le Bénin (41.4%) et le Burkina Faso (21.0%).",
                    "Il reste cependant distancé par les leaders ouest-africains : Ghana (<strong>88.8%</strong>, modèle de grid-rollout soutenu), Côte d'Ivoire (71.1%) et Sénégal (70.4%).",
                    "Le modèle ghanéen démontre qu'un fonds d'électrification rurale abondé par une taxe parafiscale sur l'énergie est un levier efficace.",
                ],
                key_stat="57.2% vs 88.8% (Ghana)",
                badge="BENCHMARK CEDEAO",
            )

    section_h("Solutions décentralisées & Analyse techno-économique", SVG_BULB)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="rec-card">
          <span class="badge">SOL 1</span>
          <div class="body">
            <strong>{recommendation_text("S1", "Mini-grids solaires hybrides (50-200 kWc) : Optimal pour les villages de 200 à 2 000 habitants non reliés au réseau. LCOE : 0.18-0.24 $/kWh. Objectif : 2 000 localités.")}</strong>
          </div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="rec-card">
          <span class="badge">SOL 2</span>
          <div class="body">
            <strong>{recommendation_text("S2", "Solar Home Systems (SHS) PAYG : Indispensable pour les hameaux isolés (<200 hab). Coût : 5-8 $/mois sur 36 mois via Mobile Money. Objectif : 500 000 kits d'ici 2030.")}</strong>
          </div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="rec-card">
          <span class="badge">SOL 3</span>
          <div class="body">
            <strong>{recommendation_text("S3", "Densification du réseau CEET : Rentable uniquement le long des axes bitumés et périphéries des villes secondaires (Kara, Sokodé, Atakpamé, Kpalimé).")}</strong>
          </div>
        </div>
        """, unsafe_allow_html=True)

    alert_box(
        "<strong>Vulnérabilité de la production électrique :</strong> Plus de 75% de l'électricité réseau provient "
        "de la centrale thermique ContourGlobal de Lomé (combustion de gaz naturel et fioul lourd importés). "
        "Une dépendance thermique qui fragilise la balance commerciale et augmente la facture énergétique en devises."
    )
    source_caption("Banque mondiale — séries d'accès à l'électricité ; Banque mondiale et OWID — benchmark régional.")

# =================================================================
# 3. CUISSON & FORÊTS
# =================================================================
with tabs[2]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Cuisson propre (Total)"), f"{kpis['cook_total']:.1f} %", delta="gaz GPL, élec, foyers amél.", delta_color="off")
    c2.metric(localize("Cuisson propre (Urbain)"), f"{kpis['cook_urbain']:.1f} %", delta="progrès lent (+18 pts en 22 ans)", delta_color="off")
    c3.metric(localize("Cuisson propre (Rural)"), f"{kpis['cook_rural']:.1f} %", delta="99.1% dépendance au bois", delta_color="inverse")
    c4.metric(localize("CO₂ évitable / an"), f"{kpis['co2_avoidable_mt']:.1f} Mt", delta=f"~{kpis.get('deces_evitables_an', 4200):,} décès évitables/an", delta_color="inverse")

    section_h("Trajectoire d'accès aux combustibles propres 2000-2022", SVG_FIRE)
    years_c = [p["year"] for p in series["cook_total"]]
    s_c = {
        "Total National": [p["value"] for p in series["cook_total"]],
        "Milieu Urbain": [p["value"] for p in series["cook_urbain"]],
        "Milieu Rural": [p["value"] for p in series["cook_rural"]],
    }
    fig_c = line_multi(years_c, s_c, [C_GOLD, C_TURQ, C_ORG], height=360, yaxis_title="% des ménages")
    st.plotly_chart(fig_c, width="stretch")

    chart_insight(
        title="Une transition quasi-nulle en milieu rural",
        bullets=[
            f"<strong>Stagnation absolue en milieu rural :</strong> Le taux d'accès aux combustibles propres n'est que de <strong>{kpis['cook_rural']:.1f}% en 2022</strong>. 99.1% des ménages ruraux cuisinent quotidiennement sur foyer ouvert au bois.",
            f"<strong>Usage urbain :</strong> Même à Lomé et dans les centres urbains, l'accès propre ne dépasse pas <strong>{kpis['cook_urbain']:.1f}%</strong> ; la majorité des citadins utilise le charbon de bois pour des raisons de coût et d'habitudes culinaires.",
            "<strong>Prélèvement annuel :</strong> Plus de <strong>5.5 millions de m³ de bois</strong> extraits chaque année dans les forêts et savanes boisées togolaises.",
        ],
        key_stat="99.1% bois en rural",
        badge="DIAGNOSTIC CUISSON",
    )

    # Vues comparables au rapport : situation actuelle de la cuisson et
    # jalons du couvert forestier. Les séries historiques restent affichées
    # au-dessus pour conserver l'exploration interactive.
    section_h("Comparaison des graphiques du rapport", SVG_TREE)
    c1, c2 = st.columns(2)
    with c1:
        fig_clean_now = bar(
            ["Total", "Urbain", "Rural"],
            [kpis["cook_total"], kpis["cook_urbain"], kpis["cook_rural"]],
            [C_TEAL, C_TURQ, C_ORG],
            height=320,
            text=[f"{kpis['cook_total']:.1f}%", f"{kpis['cook_urbain']:.1f}%", f"{kpis['cook_rural']:.1f}%"],
        )
        fig_clean_now.update_layout(
            title_text=localize("Accès aux combustibles propres"),
            yaxis_title=localize("% des ménages"),
            yaxis=dict(range=[0, max(kpis["cook_urbain"], 1) * 1.35]),
        )
        st.plotly_chart(fig_clean_now, width="stretch")
    with c2:
        forest_milestones = [1990, 2000, 2010, 2021]
        forest_milestone_values = [
            get_value_at_year(series["forest_km2"], year) for year in forest_milestones
        ]
        fig_forest_milestones = bar(
            [str(year) for year in forest_milestones],
            forest_milestone_values,
            [C_TURQ, C_TURQ, C_TURQ, C_TEAL],
            height=320,
            text=[f"{value:,.0f} km²" for value in forest_milestone_values],
        )
        fig_forest_milestones.update_layout(
            title_text=localize("Couvert forestier (km²)"),
            yaxis_title="km²",
            yaxis=dict(range=[0, max(forest_milestone_values, default=1) * 1.2]),
        )
        st.plotly_chart(fig_forest_milestones, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        section_h("Bilan du couvert forestier (1990 vs 2021)", SVG_TREE)
        fig_f_bar = bar(
            ["Forêt 1990", "Forêt 2021", "Perte nette cumulée"],
            [kpis["forest_1990_km2"], kpis["forest_km2"], kpis["forest_loss_km2"]],
            [C_TURQ, C_TEAL, C_ORG], height=320,
            text=[f"{kpis['forest_1990_km2']:,.0f} km²", f"{kpis['forest_km2']:,.0f} km²", f"-{kpis['forest_loss_km2']:,.0f} km²"],
        )
        st.plotly_chart(fig_f_bar, width="stretch")

        chart_insight(
            title="Intensité du recul forestier",
            bullets=[
                f"La perte de <strong>{kpis['forest_loss_km2']:,.0f} km²</strong> équivaut à près de <strong>2 fois la superficie totale de la région Maritime</strong>.",
                "Le bois-énergie représente à lui seul <strong>~70% des causes directes de dégradation</strong> des forêts togolaises, devant l'extension agricole et les feux de brousse.",
                "Sans intervention massive sur la cuisson, le couvert forestier descendra sous les 15% d'ici 2035.",
            ],
            key_stat=f"-{kpis['forest_loss_km2']:,.0f} km² perdus",
            badge="COUVERT FORESTIER",
        )
    with c2:
        section_h("Impact sanitaire — Pollution intérieure de l'air", SVG_ALERT)
        pop_tot = kpis["pop_total"]
        pop_bois = pop_tot * (1 - kpis["cook_total"] / 100)
        deces_an = kpis.get("deces_evitables_an", 4200)
        
        fig_san = bar(
            ["Population totale (M)", "Cuisant au bois/charbon (M)", "Décès évitables/an (x100)"],
            [pop_tot / 1e6, pop_bois / 1e6, deces_an / 100],
            [C_TEAL, C_ORG, C_PURP], height=320,
            text=[f"{pop_tot/1e6:.1f} M", f"{pop_bois/1e6:.1f} M", f"{deces_an:,}/an"],
        )
        st.plotly_chart(fig_san, width="stretch")

        chart_insight(
            title="Coût humain et morbidité respiratoire (OMS)",
            bullets=[
                f"<strong>{pop_bois/1e6:.2f} millions de Togolais</strong> sont exposés quotidiennement aux particules fines (PM2.5) et au monoxyde de carbone dans leur cuisine.",
                f"<strong>~{deces_an:,} décès prématurés par an</strong> au Togo sont causés par la pollution de l'air intérieur (infections respiratoires des enfants de moins de 5 ans et BPCO des femmes).",
                "Le coût économique de cette morbidité (perte de productivité + dépenses de santé) représente <strong>~2.8% du PIB national</strong>.",
            ],
            key_stat=f"~{deces_an:,} décès/an",
            badge="SANTÉ PUBLIQUE",
        )

    section_h("Dimension Genre & Inégalités sociales", SVG_DROP)
    c1, c2 = st.columns(2)
    with c1:
        interpretation(
            "<strong>Corvée de bois et déscolarisation féminine :</strong> En milieu rural togolais, les femmes "
            "et les jeunes filles consacrent en moyenne <strong>2.5 à 4 heures par jour</strong> à la collecte et au transport du bois. "
            "Cette charge domestique est l'une des causes majeures d'abandon scolaire des filles au niveau primaire et secondaire (DHS/EDS)."
        )
    with c2:
        interpretation(
            "<strong>Potentiel économique des foyers améliorés :</strong> La diffusion de foyers améliorés en terre/métal (type 'Econome') "
            "permet de réduire de <strong>40% à 55% la consommation de bois</strong>, libérant 1.5 heure par jour pour des activités économiques "
            "et économisant 15 000 à 25 000 FCFA/an par ménage."
        )
    source_caption("Banque mondiale — cuisson propre ; couvert forestier ; estimation sanitaire indicative.")

# =================================================================
# 4. ÉMISSIONS
# =================================================================
with tabs[3]:
    # Les lignes "Total" sont exclues lorsque l'on agrège les gaz afin d'éviter
    # de compter deux fois les émissions (total + CO2 + CH4 + N2O).
    selected_gaz_effective = selected_gaz or gaz_options
    emi_2018 = emissions[
        (emissions["year"] == 2018)
        & (emissions["secteur"] != "Total")
        & (emissions["secteur"].isin(selected_sectors))
        & (emissions["type_gaz"].isin(selected_gaz_effective))
    ].copy()
    sectors = emi_2018.groupby("secteur")["value"].sum().sort_values(ascending=False) if not emi_2018.empty else pd.Series()
    total_2018 = sum(r["value"] for r in data["emissions"] if r["year"] == 2018 and r["secteur"] == "Total" and r["type_gaz"] == "Total") if not emissions.empty else 40843.3
    afat_value = sectors[sectors.index.str.contains("Agriculture", case=False, na=False)].sum()
    energy_value = sectors.get("Energie", 0)
    waste_value = sectors[sectors.index.str.contains("Déchets", case=False, na=False)].sum()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Total GES officiel (2018)"), f"{total_2018/1000:.1f} Mt CO₂e", delta="Inventaire CCNUCC", delta_color="off")
    c2.metric(localize("Secteur Énergie"), f"{energy_value:,.0f} Gg",
              delta=f"{energy_value/total_2018*100:.1f}% du total", delta_color="off")
    c3.metric(localize("Secteur Agriculture (AFAT)"), f"{afat_value:,.0f} Gg",
              delta=f"{afat_value/total_2018*100:.1f}% du total", delta_color="off")
    c4.metric(localize("CO₂ / habitant (2022)"), "0.34 t CO₂", delta="faible empreinte (atout climat)", delta_color="normal")

    section_h("Inventaire national des émissions de GES (CCNUCC 2018)", SVG_FACTORY)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(bar(
            sectors.index.tolist()[::-1],
            sectors.values.tolist()[::-1],
            [C_TEAL] * len(sectors), height=330,
            text=[f"{v:,.0f} Gg" for v in sectors.values.tolist()[::-1]],
        ), width="stretch")

        chart_insight(
            title="Hiérarchie des secteurs émetteurs",
            bullets=[
                f"<strong>L'Agriculture (AFAT)</strong> est le premier contributeur ({afat_value/total_2018*100:.1f}%), lié aux fermentations entériques du cheptel et à la gestion des sols.",
                f"<strong>Le secteur Énergie</strong> représente {energy_value/total_2018*100:.1f}% des rejets, dominé par le transport et la production thermique.",
                f"Les <strong>Déchets</strong> représentent {waste_value/total_2018*100:.2f}% des rejets ; la méthanisation reste un levier potentiel.",
            ],
            key_stat=f"Agriculture : {afat_value/total_2018*100:.0f}%",
            badge="INVENTAIRE SECTORIEL",
        )
    with c2:
        colors_pie = [C_TEAL, C_GOLD, C_TURQ, C_ORG, C_PURP][:len(sectors)]
        st.plotly_chart(pie(
            sectors.index.tolist(), sectors.values.tolist(), colors_pie, height=330,
            title="Part sectorielle des émissions GES (%)",
        ), width="stretch")

        chart_insight(
            title="La biomasse domestique non comptabilisée",
            bullets=[
                "Dans les inventaires CCNUCC classiques, la biomasse brûlée pour la cuisine est considérée comme 'carbone neutre' (hypothèse de repousse forestière).",
                f"En réalité, la coupe non-durable engendre <strong>{kpis['co2_avoidable_mt']:.1f} Mt CO₂e/an supplémentaires</strong> non comptabilisées dans l'inventaire officiel.",
                "Intégrer ce gisement permet de doubler le potentiel de crédits carbone du Togo.",
            ],
            key_stat=f"+{kpis['co2_avoidable_mt']:.1f} Mt CO₂e réel",
            badge="POINT MÉTHODOLOGIQUE",
        )

    c1, c2 = st.columns(2)
    with c1:
        section_h("Émissions par type de gaz (2018)", SVG_FACTORY)
        gaz_data = emi_2018.groupby("type_gaz")["value"].sum().sort_values(ascending=False)
        st.plotly_chart(bar(
            gaz_data.index.tolist(), gaz_data.values.tolist(), [C_ORG, C_GOLD, C_TURQ][:len(gaz_data)],
            height=320, text=[f"{v:,.0f} Gg" for v in gaz_data.values.tolist()],
        ), width="stretch")

        chart_insight(
            title="Pouvoir réchauffant des gaz à effet de serre",
            bullets=[
                "Le <strong>Dioxyde de carbone (CO₂)</strong> domine en volume absolu, issu des hydrocarbures.",
                "Le <strong>Méthane (CH₄)</strong> et le <strong>Protoxyde d'azote (N₂O)</strong> ont un PRG (Pouvoir de Réchauffement Global) 28x et 265x plus puissant que le CO₂ sur 100 ans.",
            ],
            badge="ANALYSE GAZ",
        )
    with c2:
        section_h("CO₂ historique du secteur électrique 1970-2022 (EDGAR)", SVG_FACTORY)
        if not co2_energy.empty:
            co2e_clean = co2_energy.dropna(subset=["value"]).sort_values("year")
            sub_co2 = co2e_clean[co2e_clean["year"] >= 1990]
            st.plotly_chart(bar(
                sub_co2["year"].astype(str).tolist(), sub_co2["value"].tolist(), C_ORG,
                height=320, text=[f"{v:.2f}" for v in sub_co2["value"]],
            ), width="stretch")

            chart_insight(
                title="Dérive thermique du secteur électrique",
                bullets=[
                    "Les émissions du secteur électrique ont été multipliées par <strong>10 depuis 1990</strong>.",
                    "Saut post-2010 suite au recours massif à la production thermique au fioul lourd pour pallier l'irrégularité des importations d'électricité régionales.",
                ],
                key_stat="x10 depuis 1990",
                badge="SECTEUR ÉLECTRIQUE",
            )

    section_h("Benchmark sous-régional — Émissions de CO₂ par habitant (OWID 2022)", SVG_TARGET)
    if not regional_benchmark.empty:
        bench_em = regional_benchmark.sort_values("co2_pc", ascending=True)
        colors_em = [C_TEAL if c == "Togo" else C_TURQ if v < 0.5 else C_ORG
                     for c, v in zip(bench_em["country"], bench_em["co2_pc"])]
        fig_em = bar(bench_em["country"], bench_em["co2_pc"], colors_em, height=300,
                     text=[f"{v:.2f} t" for v in bench_em["co2_pc"]])
        fig_em.update_layout(yaxis_title="t CO₂ / habitant / an")
        st.plotly_chart(fig_em, width="stretch")

        chart_insight(
            title="Une empreinte carbone minimale à valoriser",
            bullets=[
                "Avec <strong>0.34 t CO₂/habitant</strong>, le Togo émet <strong>2 fois moins que le Ghana (0.63 t)</strong> et 2.5 fois moins que le Sénégal (0.80 t).",
                "Cette faible intensité carbone place le Togo en position idéale pour mobiliser des <strong>crédits carbone de haute intégrité (Article 6 de l'Accord de Paris)</strong> afin de financer ses parcs solaires sans alourdir sa dette publique.",
            ],
            key_stat="0.34 t CO₂/hab",
            badge="FINANCE CARBONE",
        )
    st.download_button(
        localize("Exporter l'inventaire GES filtré (CSV)"),
        emi_2018.to_csv(index=False).encode("utf-8-sig"),
        "inventaire_ges_2018_filtre.csv", "text/csv", width="stretch",
    )
    source_caption("CCNUCC 2018, EDGAR et OWID — inventaire des émissions et comparaisons régionales.")

# =================================================================
# 5. CLIMAT & TEMPÉRATURES
# =================================================================
with tabs[4]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Station la plus chaude"), f"{hot_city} ({hot_tmax:.1f}°C max)", delta=f"pic observé à {max_observed_temp:.0f}°C", delta_color="inverse")
    c2.metric(localize("Station la plus fraîche"), f"{cool_city} ({temperature_means.loc[cool_city, 'tmean']:.1f}°C moyenne)", delta="moyenne Tmin/Tmax la plus basse", delta_color="normal")
    c3.metric(localize("Gradient Sud-Nord"), f"+{temperature_gradient:.1f} °C", delta=f"Tmax moyenne Lomé ({lome_tmax:.1f}°C) → {hot_city} ({hot_tmax:.1f}°C)", delta_color="off")
    c4.metric(localize("Réchauffement estimé"), "À mesurer", delta="série 2013-2019 trop courte pour une tendance décennale", delta_color="off")

    if not temperatures.empty:
        section_h("Évolution des températures mensuelles moyennes — 10 stations ANAMET (2013-2019)", SVG_THERMO)
        temperature_view = temperatures[
            temperatures["ville"].map(CITY_REGION_MAP).isin(selected_regions)
            & temperatures["ville"].isin(selected_stations)
        ].copy()

        # Vue comparable au rapport : comparaison directe des moyennes Tmin
        # et Tmax par station. Les courbes temporelles et la carte détaillée
        # restent disponibles sous ce graphique.
        tmin_view = temperature_view[
            temperature_view["type_temp"].str.contains("minim", case=False, na=False)
        ]
        tmax_view = temperature_view[
            temperature_view["type_temp"].str.contains("maxim", case=False, na=False)
        ]
        selected_station_names = set(temperature_view["ville"].unique())
        climate_bar_stations = [
            city for city in cities if city in selected_station_names
        ]
        climate_bar_stations += sorted(selected_station_names - set(climate_bar_stations))
        climate_tmin = [
            float(tmin_view.loc[tmin_view["ville"] == city, "value"].mean())
            for city in climate_bar_stations
        ]
        climate_tmax = [
            float(tmax_view.loc[tmax_view["ville"] == city, "value"].mean())
            for city in climate_bar_stations
        ]
        fig_climate_bar = go.Figure()
        fig_climate_bar.add_trace(go.Bar(
            x=climate_bar_stations, y=climate_tmin,
            name=localize("Tmin moyenne (°C)"), marker_color=C_TURQ,
            text=[f"{value:.1f}" for value in climate_tmin], textposition="outside",
        ))
        fig_climate_bar.add_trace(go.Bar(
            x=climate_bar_stations, y=climate_tmax,
            name=localize("Tmax moyenne (°C)"), marker_color=C_ORG,
            text=[f"{value:.1f}" for value in climate_tmax], textposition="outside",
        ))
        fig_climate_bar = style_figure(fig_climate_bar, height=380)
        fig_climate_bar.update_layout(
            title_text=localize("Tmin/Tmax moyennes — 10 stations ANAMET (2013-2019)"),
            barmode="group",
            yaxis_title=localize("Température moyenne (°C)"),
            legend=dict(orientation="h", y=-0.18),
            xaxis=dict(tickangle=-25),
        )
        st.plotly_chart(fig_climate_bar, width="stretch")

        ann = temperature_view.groupby(["ville", "year"], as_index=False)["value"].mean()
        years_t = sorted(ann["year"].unique())
        villes_sorted = sorted(ann["ville"].unique())
        colors_cities = [REGION_COLORS.get(CITY_REGION_MAP.get(v, "Maritime"), C_TEAL) for v in villes_sorted]
        
        s_t = {v: ann[ann["ville"] == v].sort_values("year")["value"].tolist() for v in villes_sorted}
        fig_t_all = line_multi(years_t, s_t, colors_cities, height=380, yaxis_title="Température moyenne (°C)")
        st.plotly_chart(fig_t_all, width="stretch")

        chart_insight(
            title="Tendance thermique globale et variabilité interannuelle",
            bullets=[
                "<strong>Synchronisme national :</strong> Toutes les villes togolaises enregistrent une hausse synchrone des températures moyennes, avec un pic thermique notable en 2016 (épisode El Niño mondial).",
                "<strong>Hiérarchie thermique stable :</strong> Les villes septentrionales (Mango, Dapaong, Kara) dominent systématiquement le haut du spectre thermique, tandis que Kouma konda (Plateaux) forme un îlot de fraîcheur grâce à l'altitude.",
            ],
            key_stat="Toutes stations en hausse",
            badge="CLIMATOLOGIE",
        )

        c1, c2 = st.columns(2)
        with c1:
            section_h("Températures Minimales Nocturnes (Tmin)", SVG_THERMO)
            tmin = temperature_view[temperature_view["type_temp"].str.contains("minim", case=False, na=False)]
            ann_min = tmin.groupby(["ville", "year"], as_index=False)["value"].mean()
            s_min = {v: ann_min[ann_min["ville"] == v].sort_values("year")["value"].tolist() for v in villes_sorted if v in ann_min["ville"].values}
            st.plotly_chart(line_multi(years_t[:len(s_min[list(s_min.keys())[0]])], s_min, colors_cities, height=330, yaxis_title="Tmin (°C)"), width="stretch")

            chart_insight(
                title="Échauffement nocturne et stress thermique",
                bullets=[
                    "La période 2013-2019 permet de comparer les Tmin entre stations, mais ne suffit pas à estimer une tendance décennale robuste.",
                    f"Lomé enregistre une Tmin moyenne de {temperature_means.loc['Lomé', 'tmin']:.1f}°C, parmi les plus élevées, dans le contexte maritime et urbain.",
                    "Conséquence : augmentation de la consommation nocturne d'électricité (ventilateurs/climatiseurs).",
                ],
                key_stat=f"Lomé Tmin : {temperature_means.loc['Lomé', 'tmin']:.1f}°C",
                badge="TMIN NOCTURNE",
            )
        with c2:
            section_h("Températures Maximales Diurnes (Tmax)", SVG_THERMO)
            tmax = temperature_view[temperature_view["type_temp"].str.contains("maxim", case=False, na=False)]
            ann_max = tmax.groupby(["ville", "year"], as_index=False)["value"].mean()
            s_max = {v: ann_max[ann_max["ville"] == v].sort_values("year")["value"].tolist() for v in villes_sorted if v in ann_max["ville"].values}
            st.plotly_chart(line_multi(years_t[:len(s_max[list(s_max.keys())[0]])], s_max, colors_cities, height=330, yaxis_title="Tmax (°C)"), width="stretch")

            chart_insight(
                title="Vagues de chaleur extrêmes dans les Savanes",
                bullets=[
                    f"Mango et Dapaong enregistrent des Tmax moyennes de <strong>{temperature_means.loc['Mango', 'tmax']:.1f}°C et {temperature_means.loc['Dapaong', 'tmax']:.1f}°C</strong>, avec des pointes observées à <strong>{max_observed_temp:.0f}°C</strong>.",
                    "Ces canicules accentuent l'évapotranspiration, assèchent les sols agricoles et menacent la ressource en eau des barrages hydroélectriques.",
                ],
                key_stat=f"Pic {max_observed_temp:.0f}°C ({hot_city})",
                badge="TMAX DIURNE",
            )

        section_h("Carte thermique interactive — Gradient Sud-Nord du Togo", SVG_MAP)
        rows_c = []
        for v, (lat, lon) in cities.items():
            sub = temperature_view[temperature_view["ville"] == v]
            if not sub.empty:
                t_mean = sub["value"].mean()
                t_max_v = sub[sub["type_temp"].str.contains("maxim", case=False, na=False)]["value"].mean()
                t_min_v = sub[sub["type_temp"].str.contains("minim", case=False, na=False)]["value"].mean()
                rows_c.append({
                    "ville": v, "lat": lat, "lon": lon,
                    "temp_moy": t_mean, "temp_max": t_max_v, "temp_min": t_min_v,
                })
        df_c = pd.DataFrame(rows_c)

        try:
            import folium
            m_clim = folium.Map(location=[8.6, 1.0], zoom_start=7, tiles=None, control_scale=True)
            folium.TileLayer("OpenStreetMap", name="OpenStreetMap", overlay=False, control=True, show=True).add_to(m_clim)
            folium.TileLayer(
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                attr="Esri, Maxar, Earthstar Geographics",
                name="Vue Satellite (Esri)",
                overlay=False,
                control=True,
                show=False,
            ).add_to(m_clim)
            folium.TileLayer(
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
                attr="Esri, HERE, Garmin, NGA, USGS",
                name="Fond clair épuré (Esri)",
                overlay=False,
                control=True,
            ).add_to(m_clim)
            folium.LayerControl(position="topright").add_to(m_clim)
            tmin_val = df_c["temp_moy"].min() if not df_c.empty else 25.0
            tmax_val = df_c["temp_moy"].max() if not df_c.empty else 30.0

            def get_temp_color(t):
                if tmax_val == tmin_val:
                    return C_ORG
                r = (t - tmin_val) / (tmax_val - tmin_val)
                red = int(0x14 + (0xD9 - 0x14) * r)
                green = int(0x87 + (0x62 - 0x87) * r)
                blue = int(0x7D + (0x2B - 0x7D) * r)
                return f"#{red:02x}{green:02x}{blue:02x}"

            for _, r in df_c.iterrows():
                col = get_temp_color(r["temp_moy"])
                pop = (
                    f"<div style='font-family:Inter,sans-serif;'>"
                    f"<b style='color:#0B4F4A;font-size:14px;'>{r['ville']}</b><br>"
                    f"Température moyenne : <b>{r['temp_moy']:.1f} °C</b><br>"
                    f"Moyenne maximales : <b style='color:#D9622B;'>{r['temp_max']:.1f} °C</b><br>"
                    f"Moyenne minimales : <b style='color:#14877D;'>{r['temp_min']:.1f} °C</b>"
                    f"</div>"
                )
                folium.CircleMarker(
                    location=[r["lat"], r["lon"]],
                    radius=11, color=col, fill=True, fill_color=col, fill_opacity=0.88, weight=2.5,
                    popup=folium.Popup(pop, max_width=260),
                    tooltip=f"{r['ville']} — Moyenne {r['temp_moy']:.1f}°C (Max {r['temp_max']:.1f}°C)",
                ).add_to(m_clim)

            leg_clim = (
                '<div style="position:fixed;top:18px;left:58px;z-index:9999;'
                'background:white;border:1px solid #D6E2DF;border-radius:10px;'
                'padding:10px 14px;box-shadow:0 3px 12px rgba(11,79,74,.12);'
                'font:12px Inter,Arial,sans-serif;color:#16302C;">'
                '<div style="font-weight:700;color:#0B4F4A;margin-bottom:6px;">'
                'Gradient thermique (°C)</div>'
                f'<div style="margin-bottom:4px;"><span style="display:inline-block;width:12px;height:12px;background:#14877D;margin-right:6px;border-radius:50%;"></span>{tmin_val:.1f}°C (Plateaux - Kouma konda)</div>'
                f'<div><span style="display:inline-block;width:12px;height:12px;background:#D9622B;margin-right:6px;border-radius:50%;"></span>{tmax_val:.1f}°C (Savanes - Mango)</div>'
                '</div>'
            )
            m_clim.get_root().html.add_child(folium.Element(leg_clim))
            render_folium(m_clim, height=460)
        except Exception as e:
            st.dataframe(df_c, hide_index=True, width="stretch")

        st.download_button(
            localize("Exporter les températures filtrées (CSV)"),
            temperature_view.to_csv(index=False).encode("utf-8-sig"),
            "temperatures_anamet_filtrees.csv", "text/csv", width="stretch",
        )

    chart_insight(
        title="Le Nexus Climat × Demande Énergétique",
        bullets=[
            "<strong>Effet sur la demande :</strong> Les températures élevées peuvent accroître la consommation de refroidissement, mais le dataset ne contient pas les mesures de charge CEET nécessaires pour quantifier cet effet.",
            "<strong>Limite :</strong> Les projections de pointe électrique doivent être produites avec une série de demande horaire et un scénario climatique documenté.",
            "<strong>Besoins d'irrigation solaire :</strong> Dans le Nord (Savanes/Kara), les fortes températures augmentent l'évaporation et imposent le pompage solaire pour sécuriser les rendements agricoles.",
        ],
        key_stat="Quantification CEET à produire",
        badge="NEXUS CLIMAT-ÉNERGIE",
    )
    source_caption("ANAMET 2013-2019 — températures mensuelles de 10 stations.")

# =================================================================
# 6. CARTOGRAPHIE FORÊTS
# =================================================================
with tabs[5]:
    pa_count = protected_areas["region"].value_counts()
    c1, c2, c3, c4, c5 = st.columns(5)
    for col, region in zip([c1, c2, c3, c4, c5], regions_disp):
        n = pa_count.get(region, 0)
        col.metric(region, f"{n} forêts", delta=f"{n/len(protected_areas)*100:.0f}% du total", delta_color="off")

    section_h("Carte interactive des 53 forêts classées et aires protégées", SVG_MAP)
    try:
        import folium
        from folium.plugins import MarkerCluster
        m_pa = folium.Map(location=[8.6, 1.0], zoom_start=7, tiles=None, control_scale=True)
        folium.TileLayer("OpenStreetMap", name="OpenStreetMap", overlay=False, control=True, show=True).add_to(m_pa)
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri, Maxar, Earthstar Geographics",
            name="Vue Satellite (Esri)",
            overlay=False,
            control=True,
            show=False,
        ).add_to(m_pa)
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
            attr="Esri, HERE, Garmin, NGA, USGS",
            name="Fond clair épuré (Esri)",
            overlay=False,
            control=True,
        ).add_to(m_pa)
        fg_pa = folium.FeatureGroup(name="Forêts classées", show=True).add_to(m_pa)

        pa_filtered = protected_areas[protected_areas["region"].isin(selected_regions)]
        for _, r in pa_filtered.iterrows():
            col = REGION_COLORS.get(r["region"], C_MUTED)
            html_p = (
                f"<div style='font-family:Inter,sans-serif;font-size:12px;'>"
                f"<b style='color:{C_TEAL};font-size:13.5px;'>{r['nom']}</b><br>"
                f"<b>Région :</b> {r['region']}<br>"
                f"<b>Préfecture :</b> {r['prefecture']}<br>"
                f"<b>Commune :</b> {r['commune']}<br>"
                f"<b>Canton :</b> {r['canton']}<br>"
                f"<b>Création :</b> {r['annee_creation']}"
                f"</div>"
            )
            folium.CircleMarker(
                location=[r["centroid_lat"], r["centroid_lon"]],
                radius=8.5, color="#FFFFFF", fill=True, fill_color=col, fill_opacity=0.95, weight=2,
                popup=folium.Popup(html_p, max_width=280),
                tooltip=f"{r['nom']} ({r['region']})",
            ).add_to(fg_pa)

        leg_pa = (
            '<div style="position:fixed;top:18px;left:58px;z-index:9999;'
            'background:white;border:1px solid #D6E2DF;border-radius:10px;'
            'padding:10px 14px;box-shadow:0 3px 12px rgba(11,79,74,.12);'
            'font:12px Inter,Arial,sans-serif;color:#16302C;">'
            '<div style="font-weight:700;color:#0B4F4A;margin-bottom:6px;">'
            'Forêts classées par région</div>'
        )
        for reg, col in REGION_COLORS.items():
            n = pa_count.get(reg, 0)
            leg_pa += (
                f'<div style="margin-bottom:3px;">'
                f'<span style="display:inline-block;width:12px;height:12px;background:{col};margin-right:6px;border-radius:2px;"></span>'
                f'{reg} ({n})</div>'
            )
        leg_pa += "</div>"
        m_pa.get_root().html.add_child(folium.Element(leg_pa))
        folium.LayerControl(position="topright").add_to(m_pa)
        render_folium(m_pa, height=500)
    except Exception as e:
        st.warning("Folium non disponible.")

    c1, c2 = st.columns(2)
    with c1:
        section_h("Chronologie des décrets de classement (1884-2024)", SVG_TREE)
        dates_clean = protected_areas["annee_creation"].astype(str).str.extract(r"(\d{4})")[0].dropna().astype(int)
        known_before_1960 = int((dates_clean < 1960).sum())
        known_1960_1980 = int(((dates_clean >= 1960) & (dates_clean <= 1980)).sum())
        known_after_1980 = int((dates_clean > 1980).sum())
        unknown_dates = int(len(protected_areas) - len(dates_clean))
        labels_b = ["Avant 1960", "1960-1980", "Après 1980", "Date inconnue"]
        chronology_values = [known_before_1960, known_1960_1980, known_after_1980, unknown_dates]
        
        st.plotly_chart(bar(labels_b, chronology_values, C_TURQ, height=300,
                            text=[f"{v}" for v in chronology_values]), width="stretch")

        if LANG == "fr":
            chronology_bullet = (
                f"<strong>{known_before_1960 / len(protected_areas) * 100:.0f}% du registre</strong> "
                f"({known_before_1960} sites) ont été décrétés avant 1960 ; "
                f"{unknown_dates} dates restent inconnues."
            )
            chronology_stat = f"{known_before_1960 / len(protected_areas) * 100:.0f}% avant 1960"
        elif LANG == "en":
            chronology_bullet = (
                f"<strong>{known_before_1960 / len(protected_areas) * 100:.0f}% of the register</strong> "
                f"({known_before_1960} sites) were classified before 1960; "
                f"{unknown_dates} dates remain unknown."
            )
            chronology_stat = f"{known_before_1960 / len(protected_areas) * 100:.0f}% before 1960"
        else:
            chronology_bullet = (
                f"<strong>{known_before_1960 / len(protected_areas) * 100:.0f}% le ŋkɔŋlɔ me</strong> "
                f"(teƒe {known_before_1960}) wɔ wo hafi 1960; "
                f"ŋkeke {unknown_dates} menya o."
            )
            chronology_stat = f"{known_before_1960 / len(protected_areas) * 100:.0f}% hafi 1960"

        chart_insight(
            title="Obsolescence juridique et institutionnelle",
            bullets=[
                chronology_bullet,
                "La quasi-totalité de ces périmètres ne dispose pas de <strong>plan d'aménagement forestier (PAF) actualisé</strong> ni de bornage satellite certifié.",
                "Conséquence : conflits fonciers récurrents avec les populations riveraines et défrichage informel.",
            ],
            key_stat=chronology_stat,
            badge="HISTORIQUE JURIDIQUE",
        )
    with c2:
        section_h("Concentration spatiale & Pression démographique", SVG_BAR)
        st.plotly_chart(bar(
            pa_count.index.tolist(), pa_count.values.tolist(),
            [REGION_COLORS.get(r, C_TEAL) for r in pa_count.index], height=300,
            text=[f"{v} ({v/len(protected_areas)*100:.0f}%)" for v in pa_count.values.tolist()],
        ), width="stretch")

        chart_insight(
            title="La région des Plateaux en première ligne",
            bullets=[
                "La région des <strong>Plateaux concentre 38% des forêts (20 sites)</strong>, tout en abritant la plus forte densité rurale agricole du pays (cultures de rente café/cacao).",
                "Risque maximal d'empiètement agricole et de carbonisation clandestine pour alimenter le marché urbain de Lomé.",
                "Nécessité de sanctuariser en priorité les forêts des Deux Bena, d'Amou-Mono et de Missahoé.",
            ],
            key_stat="38% dans les Plateaux",
            badge="PRESSION ANTHROPIQUE",
        )

    section_h("Registre officiel des 53 aires protégées (ODEF)", SVG_TREE)
    c1, c2 = st.columns([3, 1])
    with c1:
        reg_fil = st.multiselect(localize("Filtrer par région"), sorted(protected_areas["region"].unique()),
                                 default=list(selected_regions))
    pa_filt = protected_areas[protected_areas["region"].isin(reg_fil)][
        ["nom", "region", "prefecture", "commune", "canton", "annee_creation", "centroid_lat", "centroid_lon"]
    ].rename(columns={
        "nom": localize("Forêt classée"), "region": localize("Région"), "prefecture": localize("Préfecture"),
        "commune": localize("Commune"), "canton": localize("Canton"), "annee_creation": localize("Date création"),
        "centroid_lat": localize("Latitude"), "centroid_lon": localize("Longitude"),
    })
    st.dataframe(pa_filt, hide_index=True, height=320, width="stretch")
    st.download_button(
        localize("Exporter le registre (CSV)"), pa_filt.to_csv(index=False).encode("utf-8-sig"),
        "forets_classees_togo.csv", "text/csv", width="stretch",
    )
    source_caption("ODEF / Data Lab Togo — registre des 53 forêts classées et géométries SIG.")

# =================================================================
# 7. MIX ÉNERGÉTIQUE & POTENTIEL SOLAIRE
# =================================================================
with tabs[6]:
    section_h("Mix énergétique & potentiel solaire", SVG_BOLT)

    representative_solar_cities = ["Lomé", "Atakpamé", "Sokodé", "Kara", "Dapaong"]
    solar_rows = [
        (city, solar_potential[city])
        for city in representative_solar_cities
        if city in solar_potential and solar_potential[city].get("region") in selected_regions
    ]
    solar_rows.sort(key=lambda item: item[1].get("solar_kwh_m2_day", 0))

    if solar_rows:
        solar_values = [float(info["solar_kwh_m2_day"]) for _, info in solar_rows]
        solar_cities = [city for city, _ in solar_rows]
        solar_regions = [info.get("region", "") for _, info in solar_rows]
        solar_min = min(solar_values)
        solar_max = max(solar_values)
        solar_gap = solar_max - solar_min

        c1, c2, c3 = st.columns(3)
        c1.metric(localize("GHI minimum"), f"{solar_min:.2f} kWh/m²/j", delta=solar_cities[0])
        c2.metric(localize("GHI maximum"), f"{solar_max:.2f} kWh/m²/j", delta=solar_cities[-1])
        c3.metric(localize("Écart Nord-Sud"), f"+{solar_gap:.2f} kWh/m²/j", delta=localize("villes représentatives"), delta_color="off")

        section_h("Gisement solaire GHI moyen (NASA POWER)", SVG_BOLT)
        fig_solar = go.Figure(go.Bar(
            y=[f"{city} ({region})" for city, region in zip(solar_cities, solar_regions)],
            x=solar_values,
            orientation="h",
            marker_color=[C_TEAL, C_TURQ, C_GOLD, C_ORG, C_PURP][:len(solar_values)],
            text=[f"{value:.2f} kWh/m²/j" for value in solar_values],
            textposition="outside",
            hovertemplate="<b>%{y}</b> : %{x:.2f} kWh/m²/j<extra></extra>",
        ))
        fig_solar = style_figure(fig_solar, height=390)
        fig_solar.update_layout(
            xaxis_title=localize("GHI moyen (kWh/m²/jour)"),
            yaxis_title="",
            xaxis=dict(range=[0, max(solar_values) * 1.22]),
            showlegend=False,
            margin=dict(t=25, r=60, b=45, l=125),
        )
        st.plotly_chart(fig_solar, width="stretch")

        if LANG == "fr":
            solar_bullets = [
                f"<strong>Dapaong présente le meilleur gisement</strong> parmi les villes représentatives ({solar_max:.2f} kWh/m²/j).",
                f"L'écart avec {solar_cities[0]} atteint <strong>+{solar_gap:.2f} kWh/m²/j</strong>, ce qui soutient la priorisation du solaire dans le Nord.",
                "Le GHI mesure une ressource solaire moyenne ; il ne constitue pas à lui seul une étude de dimensionnement de centrale.",
            ]
        elif LANG == "en":
            solar_bullets = [
                f"<strong>Dapaong has the strongest resource</strong> among the representative cities ({solar_max:.2f} kWh/m²/day).",
                f"The difference with {solar_cities[0]} reaches <strong>+{solar_gap:.2f} kWh/m²/day</strong>, supporting solar prioritisation in the North.",
                "GHI measures average solar resource; it is not, by itself, a power-plant sizing study.",
            ]
        else:
            solar_bullets = [
                f"<strong>Dapaong ƒe solar ƒe nɔnɔme le ŋutɔ</strong> le du siwo míetsɔ dzro me ({solar_max:.2f} kWh/m²/ŋkeke).",
                f"Vovototo kple {solar_cities[0]} nye <strong>+{solar_gap:.2f} kWh/m²/ŋkeke</strong>, eya ta solar ƒe dɔwɔwɔ le Anyiehe ŋu wɔa dɔ.",
                "GHI ɖea solar ƒe nɔnɔme fia; menye photovoltaic ƒe gãɖeɖe ƒe xexlẽme blibo o.",
            ]
        chart_insight(
            title="Gradient solaire et planification photovoltaïque",
            bullets=solar_bullets,
            key_stat=f"{solar_max:.2f} kWh/m²/j",
            badge="POTENTIEL SOLAIRE",
        )
        st.download_button(
            localize("Exporter le potentiel solaire (CSV)"),
            pd.DataFrame([
                {"ville": city, "region": info.get("region", ""), "ghi_kwh_m2_jour": info["solar_kwh_m2_day"]}
                for city, info in solar_rows
            ]).to_csv(index=False).encode("utf-8-sig"),
            "potentiel_solaire_ghi.csv", "text/csv", width="stretch",
        )
    else:
        st.info(localize("Aucune ville représentative ne correspond aux régions sélectionnées."))
    source_caption("NASA POWER — irradiation GHI moyenne des villes représentatives.")

# =================================================================
# 8. SCÉNARIOS 2030
# =================================================================
with tabs[7]:
    section_h("Trois trajectoires de transition énergétique et écologique pour le Togo (2022-2030)", SVG_TARGET)

    base_elec = kpis["elec_total"]
    base_rural = kpis["elec_rural"]
    base_cook = kpis["cook_total"]
    base_cook_rural = kpis["cook_rural"]
    base_forest = kpis["forest_km2"]
    base_pop = kpis["pop_total"]
    years_proj = [2022, 2025, 2027, 2030]

    s1 = {
        "elec": [base_elec, base_elec + 2.8, base_elec + 5.5, 66.0],
        "rural": [base_rural, base_rural + 1.5, base_rural + 3.0, 29.5],
        "cook": [base_cook, base_cook + 1.2, base_cook + 2.4, 15.5],
        "cook_rural": [base_cook_rural, base_cook_rural + 0.3, base_cook_rural + 0.6, 1.9],
        "forest": [base_forest, base_forest - 220, base_forest - 440, base_forest - 650],
    }
    s2 = {
        "elec": [base_elec, base_elec + 6.5, base_elec + 13.0, 79.0],
        "rural": [base_rural, base_rural + 4.5, base_rural + 9.5, 40.0],
        "cook": [base_cook, base_cook + 4.0, base_cook + 8.5, 25.0],
        "cook_rural": [base_cook_rural, base_cook_rural + 1.2, base_cook_rural + 2.5, 4.9],
        "forest": [base_forest, base_forest - 90, base_forest - 170, base_forest - 250],
    }
    s3 = {
        "elec": [base_elec, base_elec + 12.0, base_elec + 24.0, 95.0],
        "rural": [base_rural, base_rural + 10.0, base_rural + 22.0, 60.0],
        "cook": [base_cook, base_cook + 8.0, base_cook + 18.0, 45.0],
        "cook_rural": [base_cook_rural, base_cook_rural + 3.0, base_cook_rural + 7.0, 11.9],
        "forest": [base_forest, base_forest + 40, base_forest + 140, base_forest + 350],
    }

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(localize("Scénario 1 : Tendanciel"), f"{s1['elec'][-1]:.0f} %", delta=f"+{s1['elec'][-1]-base_elec:.0f} pts (insuffisant)", delta_color="inverse")
    c2.metric(localize("Scénario 2 : Modéré"), f"{s2['elec'][-1]:.0f} %", delta=f"+{s2['elec'][-1]-base_elec:.0f} pts (programmes CIZO+)", delta_color="normal")
    c3.metric(localize("Scénario 3 : Ambitieux"), f"{s3['elec'][-1]:.0f} %", delta=f"+{s3['elec'][-1]-base_elec:.0f} pts (transition verte)", delta_color="normal")
    c4.metric(localize("Cible ODD 7.1.1"), "100 %", delta=f"écart résiduel : {100-s3['elec'][-1]:.0f} pts", delta_color="off")

    section_h("Trajectoire d'accès à l'électricité (2022-2030)", SVG_BOLT)
    fig_proj = go.Figure()
    fig_proj.add_trace(go.Scatter(x=years_proj, y=s1["elec"], mode="lines+markers", name="Tendanciel (Status Quo)", line=dict(color=C_MUTED, width=2.2, dash="dot")))
    fig_proj.add_trace(go.Scatter(x=years_proj, y=s2["elec"], mode="lines+markers", name="Modéré (Programmes renforcés)", line=dict(color=C_TURQ, width=2.8, dash="dash")))
    fig_proj.add_trace(go.Scatter(x=years_proj, y=s3["elec"], mode="lines+markers", name="Ambitieux (Plan vert 1.5 Md$)", line=dict(color=C_TEAL, width=3.5)))
    fig_proj.add_shape(type="line", x0=2022, x1=2030, y0=100, y1=100, line=dict(color=C_GOLD, width=2, dash="dash"))
    fig_proj.add_annotation(x=2029.5, y=100, text="Cible ODD 7.1 (100%)", showarrow=False, font=dict(color=C_GOLD, size=11), yanchor="bottom")
    fig_proj = style_figure(fig_proj, height=370)
    fig_proj.update_layout(yaxis=dict(range=[40, 105]), yaxis_title=localize("% accès national"), legend=dict(orientation="h", y=-0.16))
    st.plotly_chart(fig_proj, width="stretch")

    chart_insight(
        title="Interprétation prospective — Quel futur pour l'électricité au Togo ?",
        bullets=[
            "<strong>Tendanciel (66% en 2030) :</strong> Prolonge le rythme historique. Résultat : <strong>3.4 millions de personnes</strong> restent sans électricité en 2030, principalement au Nord et dans les Plateaux.",
            "<strong>Modéré (79% en 2030) :</strong> Renforce le programme CIZO et le raccordement périurbain. Réduit les non-raccordés à 2.1 millions d'habitants.",
            "<strong>Ambitieux (95% en 2030) :</strong> Déploiement massif de 2 000 mini-grids solaires et 500 000 kits PAYG. Permet d'approcher l'accès universel avec un taux rural de 60%.",
        ],
        key_stat="95% en ambitieux",
        badge="SCÉNARIOS ÉLECTRICITÉ",
    )

    c1, c2 = st.columns(2)
    with c1:
        section_h("Accès rural comparé (% rural)", SVG_BOLT)
        fig_r_proj = go.Figure()
        for dat, nm, cl, dsh in [(s1, "Tendanciel", C_MUTED, "dot"), (s2, "Modéré", C_TURQ, "dash"), (s3, "Ambitieux", C_ORG, "solid")]:
            fig_r_proj.add_trace(go.Scatter(x=years_proj, y=dat["rural"], mode="lines+markers", name=nm, line=dict(color=cl, width=2.5, dash=dsh)))
        fig_r_proj = style_figure(fig_r_proj, height=330)
        fig_r_proj.update_layout(yaxis_title=localize("% rural"), legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig_r_proj, width="stretch")

        chart_insight(
            title="L'électrification rurale, pivot de la réussite",
            bullets=[
                "Le saut de 25% à 60% en milieu rural dans le scénario ambitieux exige l'installation de <strong>150 MWc de solaire décentralisé</strong>.",
                "Impact socio-économique : électrification de 1 200 centres de santé et 3 500 écoles rurales.",
            ],
            badge="ACCÈS RURAL",
        )
    with c2:
        section_h("Couvert Forestier (km²)", SVG_TREE)
        fig_f_proj = go.Figure()
        for dat, nm, cl, dsh in [(s1, "Tendanciel", C_ORG, "dot"), (s2, "Modéré", C_GOLD, "dash"), (s3, "Ambitieux", C_TURQ, "solid")]:
            fig_f_proj.add_trace(go.Scatter(x=years_proj, y=dat["forest"], mode="lines+markers", name=nm, line=dict(color=cl, width=2.5, dash=dsh)))
        fig_f_proj = style_figure(fig_f_proj, height=330)
        fig_f_proj.update_layout(yaxis_title="km²", legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig_f_proj, width="stretch")

        chart_insight(
            title="Inversion de la courbe de déforestation",
            bullets=[
                "Le scénario tendanciel conduit à la perte de <strong>650 km² supplémentaires</strong> de forêts d'ici 2030.",
                "Le scénario ambitieux permet un gain net de <strong>+350 km²</strong> grâce à l'agroforesterie tampon et au programme national de reboisement.",
            ],
            badge="IMPACT FORÊT",
        )

    section_h("Matrice Coût-Bénéfice des 3 trajectoires", SVG_BAR)
    cost_df = pd.DataFrame([
        ["Tendanciel", "200 M$", "+0.9 M hab.", "−650 km²", "−10% biomasse", "−1.5 Mt CO₂e", "Faible", "Échec ODD 7 & 15"],
        ["Modéré", "750 M$", "+2.2 M hab.", "−250 km²", "−35% biomasse", "−4.2 Mt CO₂e", "Moyen", "Progrès partiel"],
        ["Ambitieux", "1 500 M$", "+3.8 M hab.", "+350 km² (gain)", "−60% biomasse", "−8.5 Mt CO₂e", "Maîtrisé (PPP)", "Succès ODD 7-13-15"],
    ], columns=["Scénario", "Investissement requis", "Nouveaux raccordés élec.", "Bilan Forêt 2030", "Réduction bois", "CO₂ évité cumulé", "Risque d'exécution", "Impact stratégique"])
    st.dataframe(cost_df, hide_index=True, width="stretch")
    note("Scénarios illustratifs : hypothèses de planification, non prévisions économétriques.")

# =================================================================
# 9. RECOMMANDATIONS
# =================================================================
with tabs[8]:
    section_h("Plan d'Action Stratégique 2026-2030 — 5 Piliers Opérationnels", SVG_BULB)

    section_h("Pilier 1 — Électrification Rurale Décentralisée (Hors-Réseau)", SVG_BOLT)
    p1 = [
        ("A1", "<strong>Déploiement de 2 000 mini-grids solaires :</strong> Cibler en priorité les chefs-lieux de canton et villages de plus de 250 habitants dans les régions Savanes, Kara et Plateaux. Financement : PPP concessionnels + subventions de raccordement."),
        ("A2", "<strong>Passage à l'échelle du programme CIZO+ (Solar Home Systems) :</strong> Distribuer 500 000 kits PAYG d'ici 2030 via un fonds de garantie bancaire réduisant le taux d'intérêt pour les opérateurs (BBOXX, Soleva)."),
        ("A3", "<strong>Électrification des services publics essentiels :</strong> Raccorder 100% des centres de santé ruraux (USP) et collèges (CEG) à l'énergie solaire pour le froid médical (vaccins) et l'éclairage pédagogique."),
        ("A4", "<strong>Filière locale de maintenance et formation :</strong> Former 2 500 techniciens solaires certifiés dans les 5 régions via les centres d'apprentissage (INCIN, UNPT) pour garantir la maintenance pérenne des équipements."),
    ]
    for c, t in p1:
        st.markdown(f'<div class="rec-card"><span class="badge">{c}</span><div class="body">{recommendation_text(c, t)}</div></div>', unsafe_allow_html=True)

    section_h("Pilier 2 — Révolution de la Cuisson Propre & Substitution du Bois", SVG_FIRE)
    p2 = [
        ("B1", "<strong>Diffusion de 1 million de foyers améliorés en 4 ans :</strong> Subventionner à 70% les foyers éco-énergétiques certifiés (réduction de 50% du bois consommé) dans toutes les préfectures rurales."),
        ("B2", "<strong>Désenclavement du GPL en zone semi-urbaine et rurale :</strong> Libéraliser et subventionner la consigne initiale de la bouteille de gaz (6 kg) pour les ménages vulnérables du Registre Social Unique (RSU)."),
        ("B3", "<strong>Promotion des biocombustibles et biodigesteurs :</strong> Développer la valorisation des résidus agricoles (tiges de coton, balles de riz) en briquettes combustibles pour alimenter les cantines scolaires et brasseries artisanales."),
    ]
    for c, t in p2:
        st.markdown(f'<div class="rec-card"><span class="badge">{c}</span><div class="body">{recommendation_text(c, t)}</div></div>', unsafe_allow_html=True)

    section_h("Pilier 3 — Sanctuarisation & Restauration des 53 Forêts Classées", SVG_TREE)
    p3 = [
        ("C1", "<strong>Actualisation des Plans d'Aménagement Forestier (PAF) :</strong> Réviser les plans de gestion des 53 forêts avec cartographie satellite haute résolution, en démarrant par les 20 forêts des Plateaux soumises à forte pression."),
        ("C2", "<strong>Ceintures agroforestières tampons :</strong> Planter 10 000 km de haies vives et vergers (anacardier, karité, cacaoyer sous ombrage) autour des aires protégées pour créer des zones économiques tampons."),
        ("C3", "<strong>Brigades Forestières Communautaires (BFC) :</strong> Associer 1 500 gardes villageois équipés d'outils d'alerte numérique géolocalisée (OpenForests) pour stopper l'exploitation clandestine du charbon."),
    ]
    for c, t in p3:
        st.markdown(f'<div class="rec-card"><span class="badge">{c}</span><div class="body">{recommendation_text(c, t)}</div></div>', unsafe_allow_html=True)

    section_h("Pilier 4 — Finance Climat, Crédits Carbone & Gouvernance", SVG_BULB)
    p4 = [
        ("D1", "<strong>Mobilisation d'une facilité climat de 1.5 Md USD :</strong> Combiner les guichets concessionnels (Fonds Vert Climat, Banque Mondiale, BAD, AFD) avec les investissements privés sous cadre IPP sécurisé."),
        ("D2", "<strong>Monétisation des réductions d'émissions (Article 6 CDN) :</strong> Valoriser les 12 Mt CO₂e évitables par an sur le marché international du carbone pour cofinancer les subventions solaires et forestières."),
        ("D3", "<strong>Création du Guichet Unique de l'Électrification Rurale :</strong> Fusionner les procédures de délivrance des licences off-grid au sein de l'AT2ER pour raccourcir les délais d'instruction de 18 mois à 3 mois."),
    ]
    for c, t in p4:
        st.markdown(f'<div class="rec-card"><span class="badge">{c}</span><div class="body">{recommendation_text(c, t)}</div></div>', unsafe_allow_html=True)

    section_h("Pilier 5 — Adaptation Climatique & Efficacité Énergétique", SVG_THERMO)
    p5 = [
        ("E1", "<strong>Normes thermiques obligatoires des bâtiments :</strong> Imposer la ventilation naturelle et l'isolation des toits dans la commande publique (écoles, hôpitaux, ministères) pour freiner la demande de climatisation."),
        ("E2", "<strong>Pompage solaire pour la résilience agricole :</strong> Déployer 10 000 pompes solaires individuelles et collectives dans les régions Savanes et Kara pour sécuriser la double campagne agricole face aux sécheresses."),
    ]
    for c, t in p5:
        st.markdown(f'<div class="rec-card"><span class="badge">{c}</span><div class="body">{recommendation_text(c, t)}</div></div>', unsafe_allow_html=True)

# =================================================================
# 10. MÉTHODOLOGIE
# =================================================================
with tabs[9]:
    section_h("Méthodologie d'Analyse, Sources de Données & Reproductibilité", SVG_BAR)

    section_h("1. Inventaire des 6 Jeux de Données Officiels Consolidés")
    methodology_catalog = {
        "fr": """
| # | Dataset | Source officielle | Période couverte | Usage analytique |
|---|---------|-------------------|------------------|------------------|
| 1 | **Indicateurs Banque Mondiale** | Banque Mondiale Open Data | 1990-2023 | Séries d'accès élec, cuisson propre, population, PIB, PM2.5 |
| 2 | **Températures 10 villes** | ANAMET Togo | 2013-2019 | Séries Tmin, Tmax, Tmean, canicules, gradient Sud-Nord |
| 3 | **Émissions GES par secteur** | CCNUCC / Inventaire National | 2018 | Répartition sectorielle et par gaz (CO₂, CH₄, N₂O) |
| 4 | **Énergies Renouvelables & Biomasse** | Banque Mondiale / AIE | 1990-2021 | Part renouvelable dans la consommation finale d'énergie |
| 5 | **Émissions CO₂ Secteur Électrique** | EDGAR / Banque Mondiale | 1970-2022 | Historique de décarbonation/thermique du réseau |
| 6 | **53 Forêts Classées & Aires Protégées** | ODEF / Datalab Togo | 1884-2024 | Centroïdes, géométries WKT, dates de création, cantons |
| + | **Climatologie MERRA-2 & Solaire** | NASA POWER | 1990-2023 | Irradiation GHI kWh/m²/j et T2M par station |
| + | **Benchmark Émissions Régional** | Our World In Data (OWID) | 2000-2024 | Comparaison Togo vs Ghana, Bénin, Côte d'Ivoire, etc. |
""",
        "en": """
| # | Dataset | Official source | Coverage | Analytical use |
|---|---------|-----------------|----------|----------------|
| 1 | **World Bank indicators** | World Bank Open Data | 1990-2023 | Electricity access, clean cooking, population, GDP, PM2.5 |
| 2 | **Temperatures in 10 cities** | ANAMET Togo | 2013-2019 | Tmin, Tmax, Tmean, heatwaves, South-North gradient |
| 3 | **GHG emissions by sector** | UNFCCC / National inventory | 2018 | Sectoral and gas breakdown (CO₂, CH₄, N₂O) |
| 4 | **Renewables & biomass** | World Bank / IEA | 1990-2021 | Renewable share in final energy consumption |
| 5 | **Power-sector CO₂ emissions** | EDGAR / World Bank | 1970-2022 | Historical power-sector emissions |
| 6 | **53 classified forests & protected areas** | ODEF / Togo Data Lab | 1884-2024 | Centroids, WKT geometries, creation dates, cantons |
| + | **MERRA-2 & solar climatology** | NASA POWER | 1990-2023 | GHI irradiation and T2M by station |
| + | **Regional emissions benchmark** | Our World in Data (OWID) | 2000-2024 | Togo compared with neighbouring countries |
""",
        "ee": """
| # | Nyatakaka | Teƒe si tso | Ɣeyiɣi | Nu si míewɔna kple e |
|---|----------|-------------|---------|------------------------|
| 1 | **World Bank ƒe nyatakaka** | World Bank Open Data | 1990-2023 | Ɖekɛtrisitii, dzoɖuɖu dzadzɛ, ame, PIB, PM2.5 |
| 2 | **Du 10 ƒe kekeli** | ANAMET Togo | 2013-2019 | Tmin, Tmax, Tmean kple kekeli gã |
| 3 | **Yame ƒe nusiwo le akpa me** | UNFCCC / Dukɔ ƒe xexlẽme | 2018 | Akpa kple afu ƒe vovototo (CO₂, CH₄, N₂O) |
| 4 | **Ŋusẽ yeye kple biomasse** | World Bank / IEA | 1990-2021 | Ŋusẽ yeye ƒe akpa le energi ƒe zã me |
| 5 | **Ɖekɛtrisitii ƒe CO₂** | EDGAR / World Bank | 1970-2022 | Ɖekɛtrisitii ƒe CO₂ ƒe ƒeƒe |
| 6 | **Ɖaŋu kple teƒe siwo wɔa ŋuɖoɖo 53** | ODEF / Togo Data Lab | 1884-2024 | Teƒe, WKT ƒe geometri, wɔwɔ ƒe ƒe, kɔmuna |
| + | **MERRA-2 kple solar ƒe nɔnɔme** | NASA POWER | 1990-2023 | GHI kple T2M le station ɖe sia ɖe |
| + | **Nutomewo ƒe yame ƒe ƒuƒoƒo** | Our World in Data | 2000-2024 | Togo kple nutome siwo le eƒe ŋgɔ |
"""
    }
    st.markdown(methodology_catalog[LANG])

    section_h("2. Formules et Modèles de Calcul")
    formulas_catalog = {
        "fr": r"""
- **Taux de croissance annuel composé (CAGR) :**
  $$\text{CAGR} = \left(\frac{V_{\text{final}}}{V_{\text{initial}}}\right)^{\frac{1}{n}} - 1$$
- **CO₂ évitable par la transition de cuisson :**
  $$\text{CO}_2\text{ évitable (Mt/an)} = \text{Pop}_{\text{totale}} \times (1 - \text{Taux}_{\text{cuisson propre}}) \times 1.5\text{ tCO}_2\text{e/hab/an} \times 10^{-6}$$
- **Décès prématurés évitables (modèle OMS / GBD) :**
  $$\text{Décès évitables/an} = \text{Pop}_{\text{exposée biomasse}} \times \text{Facteur de mortalité spécifique (0.053\%)}$$
- **Gradient thermique Sud-Nord :**
  $$\Delta T = \overline{T}_{\text{Dapaong}} - \overline{T}_{\text{Lomé}} = 29.1^\circ\text{C} - 26.8^\circ\text{C} = +2.3^\circ\text{C}$$
""",
        "en": r"""
- **Compound annual growth rate (CAGR):**
  $$\text{CAGR} = \left(\frac{V_{\text{final}}}{V_{\text{initial}}}\right)^{\frac{1}{n}} - 1$$
- **Avoidable CO₂ from clean cooking:** total population × (1 − clean-cooking rate) × 1.5 tCO₂e/person/year.
- **Avoidable premature deaths:** exposed biomass population × specific mortality factor (0.053%).
- **South-North thermal gradient:** $$\Delta T = T_{\text{Dapaong}} - T_{\text{Lomé}} = +2.3^\circ\text{C}$$
""",
        "ee": r"""
- **Ƒe sia ƒe dziɖuɖu ƒe xexlẽme (CAGR):**
  $$\text{CAGR} = \left(\frac{V_{\text{final}}}{V_{\text{initial}}}\right)^{\frac{1}{n}} - 1$$
- **CO₂ si woate ŋu aɖe le dzoɖuɖu ƒe trɔtrɔ ta:** ame ƒe xexlẽme × (1 − dzoɖuɖu dzadzɛ ƒe akpa) × 1.5 tCO₂e/ame/ƒe.
- **Ku si woate ŋu aɖe:** ame siwo le biomasse ƒe ŋusẽ me ƒe xexlẽme × ku ƒe akpa (0.053%).
- **Anyiehe-kple-dziƒo ƒe kekeli ƒe vovototo:** $$\Delta T = T_{\text{Dapaong}} - T_{\text{Lomé}} = +2.3^\circ\text{C}$$
"""
    }
    st.markdown(formulas_catalog[LANG])

    section_h("3. Limites Méthodologiques Reconnues")
    note(
        "<strong>Fiabilité et continuité de service (SAIDI/SAIFI) :</strong> Les données Banque Mondiale mesurent le raccordement physique "
        "mais ne capturent pas les délestages et micro-coupures du réseau CEET. Une intégration future de capteurs IoT sur les transformateurs est recommandée."
    )
    note(
        "<strong>Informalité du charbonnage :</strong> Les volumes de bois prélevés sont calculés à partir de la démographie et des ratios d'usage moyen des ménages. "
        "Une campagne de pesée directe sur les grands axes (corridors Sokodé-Lomé, Kpalimé-Lomé) permettrait d'affiner l'estimation au niveau communal."
    )
    note(
        "<strong>Délimitation cadastrale des forêts :</strong> Les polygones géographiques ODEF nécessitent un recalage sur imagerie satellite Sentinel-2 récente "
        "pour identifier les zones exactes de défrichage agricole au sein des périmètres classés."
    )

    section_h("4. Reproductibilité & Architecture Open Source")
    reproducibility_catalog = {
        "fr": """
- **Pipeline de données :** `python3 src/analyze.py` nettoie les fichiers bruts de `data/raw/` et exporte `data/processed/indicators.json` et les couches SIG.
- **Application interactive :** `streamlit run app.py` (accessible sur port 8501).
- **Rapport PowerPoint exécutif :** `python3 src/build_pptx.py` génère le diaporama de restitution officielle (10 slides aux normes Togo AI Lab).
- **Licence :** Code MIT · Données ouvertes CC-BY 4.0.
""",
        "en": """
- **Data pipeline:** `python3 src/analyze.py` cleans `data/raw/` and exports `data/processed/indicators.json` and GIS layers.
- **Interactive application:** `streamlit run app.py` (port 8501).
- **PowerPoint report:** `python3 src/build_pptx.py` generates the official 10-slide presentation.
- **Licence:** MIT code · CC-BY 4.0 open data.
""",
        "ee": """
- **Nyatakaka ƒe mɔ:** `python3 src/analyze.py` dzra `data/raw/` eye wòɖea `data/processed/indicators.json` kple GIS ƒe afɔɖeɖe.
- **Dɔwɔwɔ ƒe application:** `streamlit run app.py` (port 8501).
- **PowerPoint ƒe nyatakaka:** `python3 src/build_pptx.py` wɔa slide 10 ƒe nɔnɔme.
- **Se:** Code MIT · nyatakaka ƒe CC-BY 4.0.
"""
    }
    st.markdown(reproducibility_catalog[LANG])

# ---------------------------------------------------------------- Footer
footer_catalog = {
    "fr": "Diagnostic data-driven &amp; aide à la décision territoriale pour l'énergie propre, le climat et les forêts du Togo.",
    "en": "Data-driven diagnosis and territorial decision support for clean energy, climate and Togo's forests.",
    "ee": "Nunya ƒe dzro kple anyigba ƒe ɖoɖo ƒe kpekpeɖeŋu na ŋusẽ dzadzɛ, yame kple Togo ƒe ɖaŋuwo.",
}
st.markdown(f"""
<div class="app-footer">
  <p class="footer-title">Togo AI Lab — Data Challenge Environnement · Défi 2</p>
  <p class="footer-sub">{footer_catalog[LANG]}</p>
""", unsafe_allow_html=True)

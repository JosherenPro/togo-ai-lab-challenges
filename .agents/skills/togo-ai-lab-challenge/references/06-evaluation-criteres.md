# Barème officiel et auto-évaluation

Barème type des Data Challenges Togo AI Lab (20 points). À utiliser comme
checklist finale avant soumission.

| # | Critère | Points | Ce que le jury regarde |
|---|---------|-------:|------------------------|
| 1 | Ergonomie, clarté visuelle, facilité de navigation | 4 | charte cohérente, hiérarchie, lisibilité, navigation évidente |
| 2 | Pertinence des analyses, compréhension des données, qualité des conclusions | 8 | objectifs officiels couverts, croisements, chiffres exacts, limites |
| 3 | Richesse des interactions, filtres, fluidité | 4 | filtres utiles, cartes interactives, exports, rapidité |
| 4 | Structure, clarté, méthodologie, qualité rédactionnelle du rapport | 4 | 10 slides max, narration, sources, méthodologie/limites, cohérence |

## Grille d'auto-évaluation (exemple vécu — Défi 1 Économie numérique)

| Critère | Estimé | Preuves | Écarts comblés |
|---------|-------:|---------|----------------|
| 1 | 3,5/4 | 11 vues, flèches ◀ ▶, compteur « vue X/N », écran de chargement logo, cartes KPI uniformisées, navigation style onglets | défiler horizontalement sur petits écrans |
| 2 | 7/8 | 5 objectifs officiels + 18 axes, buffers WorldPop, zones blanches, Gini, optimisation (+214 319 hab), Findex, benchmark, scénarios | données 2021/22, CANAL+ absent (documentés) |
| 3 | 3,5/4 | 10 filtres + reset, 8 cartes Folium avec calques, 3 exports CSV, navigation paresseuse ~1–2 s | pas de recherche canton, pas de cross-filtering |
| 4 | 3,75/4 | 10 slides, sources en pied, chiffres recalculés, note méthodologie/limites slide 10, auteur | pas de slide dédiée (limite de 10) |
| **Total** | **≈ 17,75/20** | | |

## Quick wins qui rapportent vite

1. **Exports CSV** (`st.download_button`, UTF-8-BOM) : données filtrées,
   priorités, résultats d'optimisation → sécurise le critère 3.
2. **Bloc méthodologie/limites dans le rapport** (slide 10 + note inline) →
   sécurise le critère 4 sans slide supplémentaire.
3. **Chiffres recalculés depuis `indicators.json`** dans `build_pptx.py` :
   aucune divergence dashboard ↔ rapport.
4. **Interprétation sous chaque graphique** : 20+ encarts chiffrés
   (`interpretation`, `chart_insight`, `note`) → critère 2.
5. **Cartes lisibles** : choroplèthe + points + calques + légende, testées
   par capture d'écran headless.
6. **Performance** : navigation paresseuse + cache + HeatMap → fluidité.

## Checklist avant soumission

- [ ] Les objectifs officiels (API du challenge) sont tous traités et visibles.
- [ ] Chaque graphique a une interprétation chiffrée.
- [ ] Les filtres fonctionnent et se réinitialisent.
- [ ] Au moins 3 exports CSV téléchargeables.
- [ ] Toutes les cartes s'affichent (test Playwright, 0 pageerror).
- [ ] 0 exception dans toutes les vues et les 3 langues.
- [ ] Rapport ≤ 10 slides, cohérent avec le dashboard, avec méthodologie/limites.
- [ ] ZIP ≤ 20 Mo, testé en extraction standalone.
- [ ] Date/heure limite et nombre de soumissions vérifiés dans l'API du défi.

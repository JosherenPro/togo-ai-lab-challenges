# Défi 2 — Énergie & Transition Écologique au Togo

## 1. Problème

Le Togo a pour ambition de garantir l'accès à l'électricité pour tous d'ici 2030, tout en développant les énergies propres et en protégeant son environnement. Aujourd'hui, la situation présente un contraste important : si les villes sont bien électrifiées, les campagnes restent en retard. De plus, une très grande majorité des ménages utilise encore le bois de chauffe et le charbon de bois pour cuisiner, ce qui fragilise nos forêts face à des températures en hausse.

**À l'aide des 6 jeux de données fournis (accès à l'électricité, météo, pollution, sources d'énergie et forêts), créez un tableau de bord interactif et proposez des solutions concrètes pour apporter l'électricité dans les villages, développer les énergies propres et protéger nos forêts.**

---

## 2. Objectifs officiels

1. **Analyser l'accès à l'électricité** : Comparer l'évolution de l'accès à l'électricité entre les villes et les villages et mesurer la fiabilité du réseau (coupures).
2. **Évaluer la consommation d'énergie des ménages** : Mesurer la dépendance au bois et au charbon de bois pour la cuisson et son impact sur le recul des forêts.
3. **Dresser le bilan des émissions polluantes** : Analyser les rejets de gaz (CO₂, méthane, etc.) du secteur de l'énergie par rapport aux autres secteurs (industrie, agriculture, déchets).
4. **Observer les variations du climat** : Analyser l'évolution des températures du Sud au Nord du Togo (10 villes) et comprendre le lien avec les besoins en énergie.
5. **Cartographier les aires protégées** : Situer les 53 forêts classées et zones protégées pour repérer les zones naturelles les plus vulnérables.
6. **Formuler des recommandations pratiques** : Proposer des actions concrètes pour installer des panneaux solaires dans les villages, encourager les modes de cuisson propres (gaz/foyers améliorés).

---

## 3. Objectifs élargis (aller au-delà du cahier des charges)

Pour transformer ce diagnostic en outil d'aide à la décision stratégique, le tableau de bord et l'analyse doivent également couvrir les axes suivants :

### 3.1. Dimensionnement du mix énergétique national
- Quantifier la **part actuelle des renouvelables** (solaire, hydro, biomasse moderne) dans le bouquet énergétique togolais et son évolution historique.
- Identifier le **potentiel solaire et hydroélectrique inexploité** par région, en croisant l'irradiation (NASA POWER) et l'hydrographie.
- Estimer le **coût marginal de l'électrification rurale** par mini-grid PV vs extension réseau, en fonction de la densité de population.

### 3.2. Analyse socio-économique de la précarité énergétique
- Mesurer la **corrélation entre taux d'électrification rural et Indicateurs de Pauvreté Multidimensionnelle (IPM)** par préfecture.
- Identifier les **ménages doublement vulnérables** : non-accès à l'électricité + dépendance à la biomasse pour la cuisson.
- Estimer le **poids du poste énergie dans le budget des ménages ruraux** (% des dépenses totales).

### 3.3. Santé publique liée à la pollution domestique
- Quantifier les **émissions de particules fines (PM2.5)** et de CO₂ dues à la combustion du bois/charbon en milieu domestique.
- Estimer le **nombre de décès prématurés évitables** par l'adoption de foyers améliorés ou du gaz (méthode WHO/IHME).
- Cartographier les **zones à forte exposition domestique** (intersection : ménages ruraux + forêts classées proches = pression sur la ressource).

### 3.4. Impact genre et inclusion
- Mesurer le **temps de collecte du bois** par les femmes et les filles (données DHS/EDS) et son impact sur la scolarisation féminine.
- Identifier les **programmes de cookstove** ayant un effet mesurable sur l'empowerment féminin.

### 3.5. Résilience climatique et adaptation
- Analyser la **fréquence des vagues de chaleur** par ville (nombre de jours > 35°C / > 40°C) et son impact sur la demande en climatisation.
- Projeter l'**évolution de la demande de refroidissement** d'ici 2030/2050 (scénarios RCP4.5 et RCP8.5).
- Évaluer la **vulnérabilité du réseau électrique** aux événements climatiques extrêmes (inondations, tempêtes).

### 3.6. Finance carbone et mécanismes de financement
- Estimer le **potentiel de crédits carbone** lié à la réduction de la déforestation (REDD+) et à la diffusion de foyers améliorés.
- Identifier les **bailleurs et fonds climat** actifs au Togo (Banque Mondiale, AFD, GCF, BAD) et les montants mobilisables.
- Modéliser un **scénario de transition** : année de référence → 2030 (accès universel, 50% renouvelable, -30% biomasse).

### 3.7. Gouvernance et cadre institutionnel
- Faire un **état des lieux des politiques publiques** : Plan Directeur d'Électrification, CIZO, AT2ER, PNIA, CDN.
- Mesurer l'**écart entre engagements (CDN) et réalisations** sur les 5 dernières années.
- Proposer un **tableau de bord de suivi des ODD** (7, 13, 15) lié au défi.

### 3.8. Données ouvertes et reproductibilité
- Documenter chaque source de données (World Bank, Climate Watch, IEA, NASA POWER, UNEP-WCMC, ODEF) avec licence et date d'accès.
- Produire un **dictionnaire de variables** et un **pipeline data → dashboard** reproductible (script Python versionné).
- Publier le tableau de bord en **open source** (GitHub) pour permettre la mise à jour par la société civile.

### 3.9. Géospatialisation fine des inégalités énergétiques
- Cartographier l'**accès à l'électricité à l'échelle des 30+ préfectures** (pas seulement national) en croisant les données Togo Data Lab avec les densités de population (WorldPop/High Resolution Settlement Layer).
- Identifier les **« zones blanches énergétiques »** : préfectures où l'électrification rurale est < 20% ET la densité de population est significative.
- Modéliser le **rayon optimal de desserte** des mini-grids solaires en fonction du relief (SRTM) et de la dispersion de l'habitat.

### 3.10. Dynamiques démographiques et urbanisation
- Projeter la **population urbaine vs rurale** à 2030 et 2050 (perspectives UN World Population Prospects) et l'impact sur la demande électrique.
- Quantifier la **pression démographique sur les forêts classées** : ratio population_buffer_5km / surface_forêt, par aire protégée.
- Analyser les **migrations climatiques internes** (exode rural → Lomé, Kara) et leur impact sur la demande énergétique urbaine.

### 3.11. Économie circulaire et déchets
- Évaluer le **potentiel de valorisation énergétique des déchets** urbains (Lomé, Sokodé, Kara) : méthanisation, incinération avec récupération d'énergie.
- Quantifier les **émissions de méthane (CH₄)** des décharges togolaises (GIEC Tier 1) et leur équivalent CO₂.
- Identifier les **gisements de biomasse résiduelle** (résidus agricoles, bagasse, déchets de bois) pour bioénergie.

### 3.12. Innovation technologique et solutions décentralisées
- Benchmarker les **technologies de mini-grids solaires** déployées en Afrique de l'Ouest (Mali, Sénégal, Ghana) et leur coût actualisé (LCOE).
- Évaluer le **potentiel du solar home system (SHS)** pay-as-you-go (PAYG) pour les ménages ruraux : modèles M-Kopa, Zola Electric, BBOXX.
- Analyser la **baisse historique du coût du PV** (courbe de Swanson) et son impact sur la rentabilité des projets ruraux togolais.

### 3.13. Éducation, formation et emplois verts
- Estimer les **besoins en techniciens solaires** d'ici 2030 si le Togo vise 50% d'électrification rurale par PV décentralisé.
- Cartographier les **centres de formation existants** (UNPT, LMI, INCIN) et leur capacité d'absorption.
- Quantifier les **emplois verts créés** par scénario de transition (méthode IRENA).

### 3.14. Sécurité énergétique et importations
- Analyser la **dépendance aux importations de produits pétroliers** (fioul, gazole) et son poids dans la balance commerciale.
- Quantifier le **risque de volatilité** des prix mondiaux sur la facture énergétique nationale.
- Modéliser l'**indépendance énergétique** permise par un scénario 100% renouvelable à 2035.

### 3.15. Eau-énergie-alimentation (Nexus WEF)
- Évaluer les **interactions entre électrification rurale et productivité agricole** (irrigation, froid, transformation).
- Quantifier la **consommation énergétique du secteur eau** (pompage, traitement) et son évolution avec le changement climatique.
- Identifier les **synergies positives** entre électrification, sécurité alimentaire et santé.

### 3.16. Comparaison régionale et benchmarking
- Comparer le Togo à ses voisins (**Ghana, Bénin, Burkina Faso, Côte d'Ivoire**) sur tous les indicateurs clés (électrification, renouvelable, émission/capita).
- Positionner le Togo dans les **classements internationaux** (Energy Transition Index WEF, Climate Change Performance Index).
- Identifier les **bonnes pratiques transférables** depuis les pays leaders de la transition en Afrique de l'Ouest.

### 3.17. Scénarios prospectifs et storytelling
- Construire **3 scénarios à 2030/2050** : tendanciel, transition modérée, transition ambitieuse.
- Visualiser les **points de bascule** (tipping points) : année où le PV devient moins cher que le diesel, année où les forêts classées perdent X% de surface.
- Produire un **narration data-driven** pour les décideurs : « Si nous agissons maintenant, en 2030... ».

### 3.18. Engagement citoyen et participation
- Intégrer un module de **crowdsourcing** pour signaler les coupures ou pannes (modèle Lightbulb Crowdsource / EBE).
- Proposer un **indicateur de satisfaction** des usagers du service électrique (enquête rapide via SMS/USSD).
- Documenter les **initiatives communautaires** de gestion forestière (GEM, plans d'aménagement participatif).

### 3.19. Risques et limites de l'analyse
- Documenter explicitement les **limites des données** : données manquantes, qualité variable, fréquence de mise à jour.
- Identifier les **biais potentiels** : sous-estimation de la biomasse informelle, déclaration d'accès surestimée.
- Proposer un **plan d'amélioration continue** : enrichissement avec données mobiles, satellite, IoT.

### 3.20. Articulation avec l'agenda international
- Relier chaque recommandation aux **ODD** (1, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 15, 17) et à l'**Accord de Paris** (CDN du Togo).
- Quantifier la **contribution du Togo** aux engagements régionaux (CEDEAO, African Renewable Energy Initiative).
- Positionner le défi dans le cadre de **l'Agenda 2063 de l'Union Africaine** (Aspiration 1, 6, 7).

---

## 4. Livrables attendus

| Livrable | Format | Contraintes |
|----------|--------|-------------|
| Tableau de bord interactif | `.zip` (Power BI `.pbix` ou Python) | ≤ 20 Mo |
| Rapport de restitution | PowerPoint `.pptx` | ≤ 10 slides |
| (Bonus) Code source | GitHub public | Reproductible |

**Règles** : 3 soumissions maximum par challenger · Formats acceptés : ZIP + PPTX.

---

## 5. Calendrier

- **Ouverture** : 24 août 2026
- **Clôture** : 31 août 2026 (8h00 UTC)
- **Publication des résultats** : 4 septembre 2026

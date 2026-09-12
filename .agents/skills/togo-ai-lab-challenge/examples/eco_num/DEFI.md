# Défi 1 — Économie numérique au Togo

## 1. Problème

Le Togo veut faire du numérique un levier d'inclusion et de croissance, mais
l'accès aux infrastructures et aux services numériques reste très inégal selon
les territoires. Les agences des opérateurs (Togocom, Moov, CANAL+) et les
centres de données sont concentrés dans la région Maritime, tandis que de
nombreux cantons du Centre, des Savanes et de la Kara cumulent faible
couverture mobile et éloignement des points de service. Le mobile money est
devenu le premier point de contact numérique des ménages, mais sa densité varie
fortement et son articulation avec la population, la couverture réseau et les
services financiers classiques reste mal documentée.

**À partir des données ouvertes sur les infrastructures de télécommunications,
les services numériques et la démographie, construisez un tableau de bord qui
dresse un diagnostic clair de l'accès aux télécommunications et services
numériques au Togo, et proposez des recommandations stratégiques pour
prioriser l'extension de la connectivité et de l'inclusion numérique.**

---

## 2. Objectifs officiels

1. **Cartographier la répartition spatiale** des agences des opérateurs télécoms
   (Moov, Togocom, Télécom, CANAL+) et des centres de données.
2. **Analyser la couverture des services numériques** (points mobile money) et
   son adéquation avec la population.
3. **Mettre en regard la localisation des infrastructures** avec la densité
   démographique par subdivision.
4. **Évaluer la couverture du réseau mobile cellulaire** et identifier les
   zones blanches (non desservies).
5. **Proposer des recommandations ciblées** pour étendre la connectivité et
   les services numériques.

---

## 3. Objectifs élargis (aller au-delà du cahier des charges)

### 3.1. Indice composite d'accès numérique par canton
- Construire un indice combinant couverture mobile, densité de points mobile
  money et présence d'agences (percentiles moyens) pour classer les 396 cantons.
- Identifier les cantons à la fois peuplés et sous-desservis (priorisation).

### 3.2. Zones blanches mobiles et population concernée
- Croiser l'indicateur cantonal de couverture mobile (rayon 20 km autour des
  pylônes) avec la population WorldPop 2020 pour estimer la population en zone
  blanche (34 cantons, ~694 000 habitants sous 50 % de couverture).
- Distinguer les zones blanches à forte densité (Tchamba, Haho, Kpendjal…).

### 3.3. Économie du dernier kilomètre
- Mesurer la part de la population située à moins d'1 km d'un point mobile
  money (68,7 %), à moins de 5 km d'une agence télécom (50,1 %) et à moins de
  5 km d'un point mobile money (92,8 %) à partir du raster WorldPop.
- Comparer ces ratios aux valeurs de référence calculées par le géoportail.

### 3.4. Inclusion financière et substitution bancaire
- Comparer le maillage mobile money (19 788 points, 417 habitants/point) à
  celui des banques (247), microfinances (412) et postes (95).
- Identifier les cantons où le mobile money est le seul service financier.

### 3.5. Démographie, densité et urbanisation
- Calculer la population et la densité par canton, préfecture et région avec le
  raster WorldPop 2020 (100 m) et les géométries cantonales officielles.
- Repérer les cantons denses sans agence (350 cantons sans agence télécom).

### 3.6. Souveraineté et résilience des centres de données
- Localiser les 3 centres de données (Lomé Data Center, E-Gouv NOC,
  Cloud & Racks) et analyser leur concentration dans le Grand Lomé.
- Discuter la redondance, les risques et les besoins d'un second site national.

### 3.7. Qualité de service et continuité d'exploitation
- Analyser les jours d'ouverture déclarés des agences, les statuts (utilisée,
  fermée) et les années de création pour évaluer la dynamique du réseau.

### 3.8. Genre et capital humain
- Exploiter les champs de genre des responsables quand ils sont renseignés ;
  documenter explicitement les valeurs manquantes (limite de la campagne PRISE).

### 3.9. Enclavement et coût d'extension
- Calculer la distance de chaque canton au réseau routier classé pour estimer
  le coût logistique d'extension des infrastructures.
- Croiser enclavement, couverture et densité pour hiérarchiser les chantiers.

### 3.10. Benchmark régional
- Comparer le Togo au Ghana, Bénin, Burkina Faso, Côte d'Ivoire et Sénégal sur
  les utilisateurs d'Internet, les abonnements mobiles, le haut débit fixe et
  le PIB/habitant (Banque mondiale).

### 3.11. Scénarios 2030 et trajectoire d'investissement
- Construire trois scénarios (tendanciel, accéléré, ambitieux) de réduction des
  zones blanches et d'extension du mobile money, chiffrés en cantons et en
  population couverte.

### 3.12. Gouvernance, suivi et ODD
- Relier les recommandations aux ODD 9.c, 5.b, 10 et 17 et au cadre national
  (stratégie Togo Numérique, CIZO, E-Gouv).
- Proposer un tableau de bord de suivi annuel des cantons prioritaires.

### 3.13. Limites et reproductibilité
- Documenter les limites : campagne PRISE 2021/2022 (fraîcheur), couche CANAL+
  vide dans l'open data, indicateur de couverture à 20 km, champs d'enquête
  non renseignés.
- Publier le pipeline `data/raw → data/processed → dashboard` et les sources
  exactes (licence CC-BY 4.0 du géoportail, WorldPop, Banque mondiale).

### 3.14. Inclusion financière numérique et genre (Global Findex 2024)
- Analyser la détention de comptes (57,4 %), de comptes mobile money (48,0 %)
  et de paiements numériques (53,1 %) au Togo et dans la sous-région.
- Quantifier l'écart de genre : 26,3 points sur le compte mobile money
  (61,4 % hommes / 35,1 % femmes) et 24,6 points sur la détention de compte.
- Exploiter la raison déclarée « agents mobile money trop éloignés »
  (15,1 %, le taux le plus élevé de la CEDEAO) pour étayer la densification.

### 3.15. Optimisation du déploiement du mobile money
- Sélectionner les 300 meilleurs emplacements de nouveaux agents parmi les
  1 078 marchés publics, via un algorithme glouton de max-couverture sur la
  population WorldPop (grille ≈400 m, rayon 1 km).
- Résultat : couverture de 68,6 % à 71,2 % de la population, soit
  +214 319 personnes nouvellement desservies, avec une courbe de rendement
  décroissant pour arbitrer l'effort.
- Produire la carte des sites prioritaires (Sanguera, Keoroma, Djikame,
  Blitta Gare…) exploitable par les opérateurs.

### 3.16. Inégalités spatiales du maillage
- Calculer l'indice de Gini du maillage mobile money (0,77) et la courbe de
  Lorenz : 10 % des cantons concentrent 69,6 % des points.
- Identifier les 11 cantons en situation de monopole local (un seul opérateur).

### 3.17. Éducation et inclusion numérique
- Cartographier les 8 165 écoles primaires et 154 établissements
  d'enseignement supérieur ; 1 180 écoles se situent en zone blanche mobile.
- Documenter l'absence d'indicateurs scolaires numériques exploitables dans
  l'open data (Internet, salles informatiques) comme limite et priorité
  d'enrichissement.

### 3.18. Réseaux d'appui : GAB, postes et marchés
- Comparer le maillage des 184 distributeurs automatiques et des 95 agences de
  la Poste au maillage mobile money ; 359 cantons n'ont aucun GAB.
- Identifier les 286 marchés sans agent mobile money à moins d'1 km comme
  emplacements naturels à faible coût pour l'extension.

---

## 4. Livrables attendus

| Livrable | Format | Contraintes |
|----------|--------|-------------|
| Tableau de bord interactif | `.zip` (Power BI `.pbix` ou Python) | ≤ 20 Mo |
| Rapport de restitution | PowerPoint `.pptx` | ≤ 10 slides |
| (Bonus) Code source | GitHub public | Reproductible |

**Règles** : 3 soumissions maximum par challenger · formats acceptés : PPTX, DOCX.

## 5. Critères d'évaluation

1. Ergonomie, clarté visuelle et facilité de navigation (4 pts).
2. Pertinence des analyses, compréhension des données et qualité des
   conclusions (8 pts).
3. Richesse des interactions, filtres et fluidité d'utilisation (4 pts).
4. Structure, clarté, méthodologie et qualité rédactionnelle du rapport (4 pts).

## 6. Calendrier

- **Lancement** : 07 septembre 2026
- **Clôture des soumissions** : 14 septembre 2026 à 23h00 UTC
- **Annonce des résultats** : 18 septembre 2026

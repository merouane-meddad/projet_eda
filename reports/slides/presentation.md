---
marp: true
paginate: true
theme: default
size: 16:9
title: Qu'est-ce qui rend une collision blessante à New York ?
style: |
  section { font-size: 28px; padding: 50px 64px; }
  h1 { font-size: 1.5em; color: #1f4e79; border-bottom: 3px solid #e07b00; padding-bottom: 6px; }
  h2 { color: #555; font-weight: normal; }
  strong { color: #b34700; }
  table { font-size: 0.78em; margin: 0 auto; }
  th { background: #1f4e79; color: #fff; }
  section.lead { text-align: center; justify-content: center; }
  section.lead h1 { border: none; font-size: 1.9em; }
  .small { font-size: 0.7em; color: #666; }
  .big { font-size: 1.6em; font-weight: bold; color: #1f4e79; }
---

<!-- _class: lead -->
<!-- _paginate: false -->

# Qu'est-ce qui rend une collision blessante à New York ?

## Règles d'association, classification et clustering spatial

Données NYPD / NYC Open Data, 2012-2026

<span class="small">Prénom NOM · Cours de fouille de données · date de soutenance</span>

<!--
(0:30) Se présenter, annoncer le fil : une question, trois méthodes, une conclusion qui converge.
-->

---

# Une question de sécurité publique

- **Vision Zero** : New York veut zéro mort et zéro blessé grave sur ses routes.
- **Question** : quels facteurs sont associés à une blessure, et **où** piétons et cyclistes sont-ils le plus exposés ?
- **Trois méthodes complémentaires** :
  1. règles d'association → *quelles combinaisons ?*
  2. classification → *peut-on prédire ?*
  3. clustering spatial → *où ?*

<!--
(1:00) Vision Zero motive le domaine. Les résultats sont descriptifs : ils ne prouvent pas la causalité.
-->

---

# 2,3 millions de collisions réelles, enrichies par la météo

- **Source officielle** : NYC Open Data, *Motor Vehicle Collisions – Crashes* (rapports NYPD), pas de plateforme tierce
- **2 307 192 collisions**, juillet 2012 → novembre 2026, 29 variables
- **Enrichissements ajoutés par nous** :
  - météo quotidienne (API Open-Meteo) : pluie, neige, température, vent ;
  - jours fériés, saison, week-end, période post-COVID ;
  - indicateurs de véhicules et d'usagers.
- **Base finale : 2 307 155 lignes × 75 colonnes**

<!--
(1:00) Insister sur la source officielle et sur le travail de construction de la base (critère « pertinence de la base »).
Limites à annoncer d'emblée : sous-déclaration des cas légers, causes parfois inconnues.
-->

---

# Un prétraitement lourd pour rendre les données exploitables

| Problème | Traitement | Résultat |
|---|---|---|
| Coordonnées absentes / hors NYC | correction | 8 693 corrigées |
| Arrondissement manquant | plus proches voisins | **471 251** imputés, exactitude 99,9 % |
| ~70 libellés de causes | regroupement | **10 familles** |
| ~2 000 libellés de véhicules | regroupement | **12 classes** |
| Doublons, lignes invalides | suppression | 0 doublon, 37 lignes |

- Cause encore inconnue pour **35,7 %** des collisions.
- Aucune variable issue du **bilan humain** n'est utilisée comme prédicteur (pas de fuite de cible).

<!--
(1:30) Critère « pertinence du traitement » : expliquer pourquoi chaque étape est nécessaire. 
Heures par défaut : 2,1 % repérées.
-->

---

# Le COVID casse la série : le taux de blessure double

![bg right:58% fit](figs/monthly.png)

- Chute du volume en **mars 2020**.
- Part de collisions avec blessés : **20 % (2013) → 44 % (2025)**.
- Probable **sous-déclaration des cas légers**, pas seulement plus de gravité.
- Conséquence : variable *post-COVID* et validation **temporelle**.

<!--
(1:00) Distinguer la vraie baisse de trafic de la dérive de la saisie. Cette rupture revient dans la classification.
-->

---

# Le type d'usager compte plus que l'heure

![bg right:55% fit](figs/vehicles.png)

- Part de collisions blessantes : **vélo 85 %** · **moto 70 %** · **voiture 27 %**
- Pic de collisions à 16 h, mais le taux de blessure est maximal à **21 h** (33,8 %).

<!--
(1:00) Usagers vulnérables = risque élevé. L'heure joue un rôle secondaire. Figure alternative : 03_hour_weekday.png.
-->

---

# Brooklyn compte le plus, Manhattan expose le plus les piétons et cyclistes

![bg right:45% fit](../figures/03_density_map.png)

- **Brooklyn** : plus grand nombre de collisions.
- **Manhattan** : plus forte part de piétons / cyclistes touchés (**12,6 %**).
- Volume ≠ exposition des usagers vulnérables.

<!--
(0:45) DIAPOSITIVE OPTIONNELLE : à couper en premier si le temps manque.
-->

---

# Trois méthodes, trois questions

| Méthode | Question | Sortie |
|---|---|---|
| **A. Règles d'association** | Quelles combinaisons accompagnent une blessure ? | règles interprétables |
| **B. Classification** | Peut-on prédire une collision blessante ? | score sur données futures |
| **C. Clustering spatial** | Où sont les zones dangereuses ? | hotspots |

**Fil conducteur : les trois conclusions convergent-elles ?**

<!--
(0:45) Annoncer que l'on vérifiera à la fin si les trois méthodes disent la même chose.
-->

---

# A. Vélo et moto : les blessures sont 2,4 à 2,9 fois plus probables

![bg right:52% fit](figs/rules.png)

FP-Growth sur **500 000 collisions** (2016-2026), support ≥ 1 %.

Taux de base de blessure : **28 %**

| Si… | Confiance | Lift |
|---|---:|---:|
| vélo | 82 % | 2,94 |
| 1 véhicule + priorité | 79 % | 2,83 |
| moto | 68 % | 2,43 |

<span class="small">Lift = confiance ÷ taux de base.</span>

<!--
(1:00) Définir le lift avant de citer les chiffres.
-->

---

# A. « Un seul véhicule » cache souvent un piéton ou un cycliste

- La règle « 1 véhicule + non-respect de priorité » décrit en fait une collision où **l'autre partie n'est pas dans la liste des véhicules**.
- Lift **≈ 11** pour piéton touché, **> 23** pour cycliste touché.
- **Stabilité** : après 2020 les lifts baissent (vélo 4,0 → 2,1) car le taux de base double, mais **l'ordre des règles est conservé**.
- Association, **pas causalité**.

<!--
(0:30) Apport le plus intéressant de la méthode A : une règle apparemment banale révèle les usagers vulnérables.
-->

---

# B. Gradient boosting : AUC 0,74 sur des données futures

**Cible** : au moins un blessé ou un tué · **Test = 2024** (entraînement 2016-2022, validation 2023)

| Modèle | AUC ROC | AUC PR | F1 |
|---|---:|---:|---:|
| Bayes naïf | 0,689 | 0,672 | 0,625 |
| Régression logistique | 0,706 | 0,683 | 0,626 |
| Arbre de décision | 0,720 | 0,683 | 0,642 |
| Forêt aléatoire | 0,735 | 0,709 | 0,647 |
| **Gradient boosting** | **0,743** | **0,720** | **0,654** |

<span class="small">Test volontairement difficile : le taux de blessure passe de 23,7 % (train) à 44,1 % (test).</span>

<!--
(1:30) Expliquer le choix du découpage temporel (pas aléatoire) et la dérive. Un découpage aléatoire donnerait un AUC plus flatteur (~0,78) mais trompeur.
-->

---

# B. Ce que le modèle utilise : d'abord les véhicules

![bg right:52% fit](figs/ablation.png)

**Ablations (AUC)** :

- tout : **0,743**
- sans causes : 0,687
- sans véhicules : **0,662**
- contexte seul : 0,563

Véhicules > causes > lieu et heure.

**Limite** : vitesse, âge, ceinture absents.

<!--
(1:00) Figure de secours : 05_decision_tree.png (arbre lisible), 05_roc_pr.png (courbes).
-->

---

# C. 768 hotspots piéton/cycliste, concentrés à Manhattan

![bg right:50% fit](../figures/06_hotspots_map.png)

DBSCAN sur **143 476** collisions (75 m, ≥ 30 points) :
silhouette **0,60** contre 0,36 pour k-means.

**Top 5**
1. 7th Ave / W 42nd St
2. Delancey St / Grand St
3. Av. of the Americas / W 23rd St
4. Canal St / Broadway
5. E Fordham Rd

**11 des 15 premiers** à Manhattan · pic **14 h-20 h** · **73 %** stables 2016-2019 → 2022+

<!--
(1:30) DBSCAN isole des zones denses de forme irrégulière et laisse 69,6 % de bruit (collisions diffuses) ; k-means force tous les points dans un cluster (distance médiane 249 m contre 49 m).
-->

---

# Synthèse : trois méthodes, un même message

- **Usagers vulnérables** (vélo, moto, piétons) : le facteur n° 1, vu par les règles *et* par le modèle.
- **Collisions à un seul véhicule** : souvent des piétons/cyclistes.
- **Concentration spatiale** : quelques grands carrefours de Manhattan.
- Heure et météo : effets secondaires.

## Recommandations
- aménager en priorité les **~15 principaux carrefours** ;
- renforcer la priorité aux piétons / cyclistes ;
- mieux saisir les causes (35,7 % inconnues) ;
- mesurer l'effet avant/après aménagement.

<!--
(1:00) Fermer la boucle : oui, les trois méthodes convergent.
-->

---

# Limites et perspectives

| Limites | Perspectives |
|---|---|
| sous-déclaration des cas légers | tables Personnes / Véhicules |
| dérive temporelle post-2020 | trafic comme dénominateur d'exposition |
| causes manquantes ou peu fiables | modèles spatio-temporels |
| vitesse, âge, trafic absents | évaluation avant/après aménagement |
| résultat sensible au rayon DBSCAN | |

<!--
(0:30) Rester bref ; enchaîner sur les questions.
-->

---

<!-- _class: lead -->
<!-- _paginate: false -->

# Merci — questions ?

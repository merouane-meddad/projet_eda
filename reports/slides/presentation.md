---
marp: true
paginate: true
theme: default
title: Fouille de données sur les collisions routières de New York
---

# Fouille de données sur les collisions routières de New York

## Qu'est-ce qui rend une collision blessante ?

Projet de fouille de données — NYPD / NYC Open Data

**Durée : 15 minutes**

---

# 1. Introduction et problème

- New York poursuit l'objectif **Vision Zero** : réduire les décès et blessures routières.
- Nous étudions les collisions enregistrées par la police new-yorkaise.
- **Question centrale :** quels facteurs sont associés à une blessure, et où les piétons et cyclistes sont-ils les plus exposés ?
- Trois méthodes complémentaires :
  - règles d'association ;
  - classification supervisée ;
  - clustering spatial.

<!--
Présentation orale : expliquer que Vision Zero motive le choix du domaine, mais que les résultats sont descriptifs et ne prouvent pas la causalité.
-->

---

# 2. Les données

- Source : **NYC Open Data – Motor Vehicle Collisions – Crashes**
- **2 307 192 collisions** initialement, du 01/07/2012 au 18/11/2026
- 29 variables issues des rapports NYPD
- Enrichissement :
  - météo quotidienne : pluie, neige, températures, vent ;
  - jours fériés ;
  - variables temporelles et indicateurs de véhicules/usagers.
- Nettoyage final : **2 307 155 lignes** et **75 colonnes**

![Monthly collisions](../figures/03_monthly.png)

<!--
Présentation orale : insister sur la taille du jeu de données et sur sa source officielle. Mentionner brièvement que les lignes ont été enrichies avec Open-Meteo.
-->

---

# 3. Prétraitement

| Étape | Résultat |
|---|---|
| Doublons et lignes invalides | 0 doublon ; 37 lignes supprimées |
| Coordonnées | 8 693 coordonnées hors New York ou nulles corrigées |
| Arrondissements | 471 251 valeurs imputées par les plus proches voisins ; précision 99,9 % |
| Causes | environ 70 libellés regroupés en 10 familles |
| Véhicules | environ 2 000 libellés regroupés en 12 classes |
| Heures | 2,1 % marquées comme heures potentiellement par défaut |
| Variables dérivées | heure, saison, week-end, post-COVID, météo, causes et véhicules |

- **Cause inconnue : 35,7 %** pour le premier facteur.
- Les données de bilan humain ne sont jamais utilisées comme variables explicatives.

<!--
Présentation orale : expliquer que la normalisation des causes et des véhicules était indispensable, mais qu'une part importante de causes reste inconnue.
-->

---

# 4. Exploration des données : évolution

- La forte baisse du volume intervient en mars 2020.
- Le taux de collisions avec blessés passe de **20 % en 2013** à **44 % en 2025**.
- Cette augmentation peut refléter une sous-déclaration des accidents légers.
- Nous conservons donc la période **post-COVID** comme variable explicative.

![Monthly trends](../figures/03_monthly.png)

<!--
Présentation orale : distinguer la baisse réelle du trafic de la dérive des données. Cette rupture sera reprise dans la validation temporelle.
-->

---

# 5. Exploration des données : horaires et usagers

- L'heure la plus fréquente : **16 h**
- Taux de blessure le plus élevé : **21 h — 33,8 %**
- Taux de blessure par classe de véhicule :
  - vélo : **85 %**
  - moto/mobylette : **70 %**
  - voiture : **27 %**

![Usagers et véhicules](../figures/03_vehicles.png)

![Heures et jours](../figures/03_hour_weekday.png)

<!--
Présentation orale : le risque augmente pour les usagers vulnérables, notamment les cyclistes et les motocyclistes. L'heure joue un rôle secondaire.
-->

---

# 6. Exploration des données : lieux

- Arrondissement avec le plus grand nombre de collisions : **Brooklyn**
- Plus forte part de piétons/cyclistes touchés : **Manhattan — 12,6 %**
- Manhattan compte une forte densité de collisions piétons/cyclistes.
- Brooklyn reste très important en volume global.

![Carte de densité](../figures/03_density_map.png)

<!--
Présentation orale : distinguer volume global et gravité/exposition des usagers vulnérables. Manhattan concentre une proportion élevée de piétons et cyclistes touchés.
-->

---

# 7. Les trois méthodes

| Méthode | Question | Résultat attendu |
|---|---|---|
| **Règles d'association** | quelles combinaisons accompagnent une blessure ? | associations interprétables |
| **Classification** | peut-on prédire une collision blessante ? | performance sur données futures |
| **Clustering spatial** | où sont les zones dangereuses ? | détection de hotspots |

Les méthodes répondent à des questions différentes et permettent de vérifier si les conclusions convergent.

---

# 8. Méthode A – Règles d'association

- Échantillon : **500 000 collisions de 2016 à 2026**
- Méthode : FP-Growth, comparée à Apriori
- Items : arrondissement, heure, saison, météo, véhicules, causes, blessures
- Support minimal : 1 %
- Règles retenues : lift supérieur à 1,15–1,3

Résultats principaux :

| Antécédent | Confiance | Lift |
|---|---:|---:|
| Vélo impliqué | 82 % | 2,94 |
| 1 seul véhicule + non-respect de priorité | 79 % | 2,83 |
| Moto/mobylette impliquée | 68 % | 2,43 |

Taux de base de blessure : **28 %**

---

# 9. Interprétation des règles

![Top rules](../figures/04_rules_top_injury.png)

- « Un seul véhicule + non-respect de priorité » correspond souvent à un **piéton ou cycliste absent de la liste des véhicules**.
- Pour les piétons : lift proche de **11**
- Pour les cyclistes : lift proche de **23**
- Après 2020, les lifts diminuent, mais l'ordre des règles reste globalement stable.

<!--
Présentation orale : ne pas interpréter le lift comme une causalité. Expliquer que les deux-roues et les collisions à un seul véhicule sont les associations les plus fortes.
-->

---

# 10. Méthode B – Classification

**Cible :** présence d'au moins un blessé ou une personne tuée

**Validation temporelle :**

- entraînement : 2016–2022
- validation : 2023
- test : 2024

| Modèle | AUC ROC | AUC PR | F1 |
|---|---:|---:|---:|
| Bayes naïf | 0,689 | 0,672 | 0,625 |
| Régression logistique | 0,706 | 0,683 | 0,626 |
| Arbre de décision | 0,720 | 0,683 | 0,642 |
| Forêt aléatoire | 0,735 | 0,709 | 0,647 |
| **Gradient boosting** | **0,743** | **0,720** | **0,654** |

Le meilleur modèle est donc le **gradient boosting**.

---

# 11. Classification : interprétation et limites

![ROC and PR curves](../figures/05_roc_pr.png)

**Ablations du modèle :**

- sans causes : AUC 0,687
- sans véhicules : AUC 0,662
- contexte seul : AUC 0,563

Les **véhicules** apportent donc plus d'information que les causes, puis viennent le lieu et l'heure.

**Limite :** AUC de 0,74 modeste ; la vitesse, l'âge et le port de la ceinture ne sont pas disponibles.

<!--
Présentation orale : mentionner que les performances diminuent avec le découpage temporel à cause de la dérive du taux de blessure.
-->

---

# 12. Méthode C – Hotspots spatiaux

- Sous-ensemble : **143 476 collisions** piéton/cycliste localisées
- Algorithme : DBSCAN
- Paramètres : rayon **75 m**, minimum **30 points**
- Résultat : **768 hotspots**, **69,6 % de bruit**
- Silhouette : **0,60**

| Méthode | Points affectés | Distance médiane | Silhouette |
|---|---:|---:|---:|
| **DBSCAN** | 30 % | 49 m | 0,60 |
| K-means | 100 % | 249 m | 0,36 |

DBSCAN est mieux adapté aux points noirs irréguliers.

---

# 13. Résultats spatiaux

![Hotspots](../figures/06_hotspots_map.png)

Top 5 :

1. 7th Avenue / W 42nd Street
2. Delancey Street / Grand Street
3. Avenue of the Americas / W 23rd Street
4. Canal Street / Broadway
5. East Fordham Road

- 11 des 15 premiers hotspots sont à Manhattan.
- Les pics horaires se situent surtout entre **14 h et 20 h**.
- 73 % des 15 premiers hotspots de 2016–2019 restent actifs près d'un lieu en 2022–2026.

---

# 14. Conclusion

Les trois méthodes racontent une histoire convergente :

- les **véhicules vulnérables** sont fortement associés aux blessures ;
- les **collisions à un seul véhicule** sont souvent des collisions piéton/cycliste ;
- les risques se concentrent sur certains **grands carrefours** ;
- l'heure et la météo ont une importance secondaire.

## Recommandations

- aménager les 15 principaux carrefours ;
- renforcer la priorité piétons/cyclistes ;
- améliorer la saisie des causes, avec 35,7 % encore inconnues ;
- suivre les changements après la mise en place des aménagements.

---

# 15. Limites et perspectives

## Limites

- sous-déclaration probable des collisions légères ;
- dérive temporelle après 2020 ;
- causes manquantes ou peu fiables ;
- vitesse, âge, trafic et exposition non disponibles ;
- clustering sensible au rayon choisi.

## Perspectives

- joindre les tables Personnes/Véhicules si possible ;
- intégrer le trafic comme dénominateur d'exposition ;
- tester des modèles spatio-temporels ;
- comparer les périodes avant/après aménagement.

---

# Questions

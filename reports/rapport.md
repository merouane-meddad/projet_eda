# Fouille de données sur les collisions routières de New York : qu'est-ce qui rend une collision blessante, et où les piétons et cyclistes sont-ils les plus exposés ?

## 1. Introduction et choix du domaine

La sécurité routière est un enjeu majeur des grandes villes. New York a lancé le programme *Vision Zero* en 2014 pour réduire les décès. Nous nous demandons : **quels facteurs font qu'une collision blesse quelqu'un, et où les usagers vulnérables (piétons, cyclistes) sont-ils le plus touchés ?** Trois méthodes complémentaires y répondent : règles d'association, classification supervisée, clustering spatial.

## 2. Collecte des données

- **Source** : NYC Open Data, jeu *Motor Vehicle Collisions – Crashes* (rapports de police NYPD), source officielle, hors Kaggle. Fichier `export.csv` : **2 307 192 collisions**, du 01/07/2012 au 18/11/2026, 29 colonnes (date/heure, arrondissement, coordonnées, rues, blessés/tués par type de victime, jusqu'à 5 facteurs contributifs et 5 types de véhicules).
- **Enrichissement** : météo quotidienne de New York (API Open-Meteo, archive : précipitations, neige, températures, vent, consultée le 22/11/2026) et jours fériés américains.
- **Limites** : sous-déclaration des collisions légères ; cause « Unspecified » dans 32 % des cas ; `COLLISION_ID` haché (pas de jointure avec les tables Personnes/Véhicules) ; changement de nomenclature des véhicules vers 2016 ; années 2012 et 2026 partielles.
- **Rupture de période** : le volume chute de moitié en 2020 (COVID) et ne remonte pas ; la part de collisions avec blessé passe de ~20 % (2013-2019) à ~44 % (2024). Les collisions légères sont probablement moins enregistrées : nous traitons cette dérive explicitement (variable `post_covid`, découpage temporel, §5).

![Collisions par mois](figures/03_monthly.png)
*Figure 1 – Collisions et décès par mois. Chute nette en mars 2020.*

## 3. Prétraitement

Détail chiffré dans `reports/tables/data_quality.md`.

| Étape | Traitement | Résultat |
|---|---|---|
| Doublons / valeurs absentes critiques | recherche de doublons sur `collision_id` ; suppression des lignes sans nombre de blessés/tués | 0 doublon ; 37 lignes supprimées |
| Coordonnées | hors boîte englobante de NYC ou nulles → manquantes | 8 693 corrigées |
| Arrondissement | 29,3 % manquants → imputés par plus proches voisins (k=5) sur latitude/longitude | 471 251 lignes imputées ; exactitude 99,9 % sur échantillon de test ; manquants restants 8,8 % (sans coordonnées) |
| Rues | majuscules, espaces normalisés | — |
| Facteurs contributifs | ~70 libellés normalisés (casse, « Illnes »/« Illness », doublons), « Unspecified »/« Does Not Apply » → *Unknown*, regroupement en 10 familles | cause inconnue : ~36 % (1er facteur) |
| Types de véhicules | ~2 000 libellés bruts → 12 classes par expressions régulières | « Other » 1,2 %, « Unknown » 1,6 % |
| Heure | repérage des heures rondes 00:00/12:00 (valeurs par défaut probables) | 2,1 % marquées `time_placeholder` |
| Variables dérivées | heure, jour, saison, tranche horaire, week-end, férié, `post_covid`, nombre de véhicules, indicateurs (camion, bus, moto, vélo, e-bike/trottinette), indicateurs par famille de causes, météo | 75 colonnes |
| Cibles | `injury` (≥1 blessé ou tué), `severe` (≥1 tué), `vulnerable_victim` (piéton ou cycliste touché) | jamais utilisées comme variables explicatives |

## 4. Choix des méthodes

| Méthode | Question | Justification |
|---|---|---|
| **A. Règles d'association** (FP-Growth, Apriori) | quelles combinaisons cause × véhicule × heure × lieu accompagnent une blessure ? | interprétable, cours |
| **B. Classification** (arbre de décision, forêt aléatoire, boosting, régression logistique, Bayes naïf) | peut-on prédire la blessure à partir de ce qui est connu avant le bilan humain ? | l'arbre est la méthode du cours ; les autres servent de comparaison |
| **C. Clustering spatial** (DBSCAN, comparé à k-means) | où se situent les points noirs piétons/cyclistes ? | les points noirs sont des zones denses de forme irrégulière |

## 5. Application et évaluation

### 5.1 Règles d'association (méthode A)

2016-2026, échantillon de 500 000 collisions (graine 42). Paniers d'items : arrondissement, tranche horaire, saison, météo, intersection, nombre de véhicules, famille de causes, types de véhicules ; résultats : blessure, piéton touché, cycliste touché, décès. Support minimal 1 % (0,5 % pour piéton, 0,2 % pour cycliste), règles de longueur ≤ 4, lift > 1,15 à 1,3. Les règles redondantes sont élaguées (une règle plus longue est supprimée si elle n'améliore pas le lift de plus de 10 % par rapport à une règle plus simple). Les décès (0,16 % des collisions) sont minés séparément sur les collisions avec blessés (support 0,08 %). Sur 100 000 transactions, Apriori et FP-Growth trouvent les mêmes 485 itemsets (voir `rules_notes.md`).

| Règle → blessure | Support | Confiance | Lift |
|---|---:|---:|---:|
| vélo impliqué | 3,3 % | 82 % | 2,94 |
| 1 seul véhicule & non-respect de priorité | 1,7 % | 79 % | 2,83 |
| moto/mobylette impliquée | 1,5 % | 68 % | 2,43 |
| non-respect de priorité & après COVID | 2,6 % | 66 % | 2,35 |
| 3 véhicules ou plus & après COVID | 1,7 % | 48 % | 1,70 |

Taux de base de blessure : 28 %.

![Meilleures règles](figures/04_rules_top_injury.png)
*Figure 2 – Règles ayant la plus forte association avec une blessure.*

**Interprétation.** Les règles évidentes : un deux-roues est presque toujours blessé. Une règle plus informative : « un seul véhicule + non-respect de priorité » (confiance 79 %) décrit en réalité une collision où l'autre partie est un piéton ou un cycliste, absent de la liste des véhicules. Pour le piéton, cette règle atteint un lift de 11 ; pour le cycliste, la présence d'un vélo donne un lift supérieur à 23. Pour les décès (parmi les blessés), les antécédents les plus associés sont « un seul véhicule la nuit » (lift 3,9), la vitesse excessive (3,4) et la moto (3,3) ; le taux de décès parmi les blessés est de 0,6 %. **Stabilité** : les lifts diminuent après 2020 (ex. vélo 4,0 → 2,1) parce que le taux de base de blessure double, mais l'ordre des règles se conserve.

### 5.2 Classification (méthode B)

Cible : `injury`. Variables : uniquement des informations d'avant bilan (heure, jour, arrondissement, nombre de véhicules, classes de véhicules, familles de causes, météo, intersection), avec une vérification (assertion) qu'aucune colonne dérivée du bilan humain n'est utilisée. Découpage **temporel** : entraînement 2016-2022 (1,3 M lignes), validation 2023 (choix du seuil et des hyperparamètres), test 2024. Les années 2025-2026 sont exclues car la cause y est inconnue dans plus de 50 % des lignes (saisie encore incomplète). Le taux de blessure passe de 23,7 % (entraînement) à 44,1 % (test) : le test est donc volontairement difficile.

| Modèle (test 2024) | AUC ROC | AUC PR | F1 | Précision | Rappel |
|---|---:|---:|---:|---:|---:|
| Référence (classe majoritaire) | 0,500 | 0,441 | 0,612 | 0,441 | 1,00 |
| Bayes naïf | 0,689 | 0,672 | 0,625 | 0,488 | 0,87 |
| Régression logistique | 0,706 | 0,683 | 0,626 | 0,510 | 0,81 |
| Arbre de décision (prof. 12) | 0,720 | 0,683 | 0,642 | 0,523 | 0,83 |
| Forêt aléatoire | 0,735 | 0,709 | 0,647 | 0,560 | 0,77 |
| **Gradient boosting (HGB)** | **0,743** | **0,720** | **0,654** | 0,566 | 0,78 |

Le seuil de décision est choisi sur 2023 (maximum du F1). Un découpage aléatoire donnerait une AUC de 0,777 : une partie de l'écart tient à la dérive temporelle, que le découpage aléatoire masque.

![Courbes ROC](figures/05_roc_pr.png)
*Figure 3 – Courbes ROC et précision-rappel sur le test 2024.*

![Arbre de décision](figures/05_decision_tree.png)
*Figure 4 – Arbre de profondeur 3. La première coupure porte sur la présence d'un vélo, puis sur la période (après COVID) et le nombre de véhicules.*

**Ablations** (HGB, AUC test) : sans les causes 0,687 ; sans les véhicules 0,662 ; contexte seul (heure/lieu/météo) 0,563 ; avec latitude/longitude 0,748. Les types de véhicules apportent donc le plus d'information, puis les causes ; l'heure et le lieu seuls prédisent peu. L'importance par permutation classe `factor1_group` (cause), `veh2_class`, `involves_bike` et `veh1_class` en tête (figure 5).

![Importance](figures/05_feature_importance.png)
*Figure 5 – Importance des variables par permutation.*

**Limites.** Une AUC de 0,74 est modeste : la gravité dépend de variables non observées (vitesse, ceinture, âge de la victime). Pour la cible secondaire « piéton/cycliste touché », l'AUC atteint 0,94, mais elle s'explique en partie par une structure des données (l'absence de deuxième véhicule signale souvent un piéton), pas par un pouvoir prédictif « causal ».

### 5.3 Clustering spatial (méthode C)

Sous-ensemble : 143 476 collisions localisées (2016-2026) avec piéton ou cycliste touché, projetées en mètres (EPSG:2263). DBSCAN avec `min_samples` = 30 ; le graphe des k-distances (`06_kdistance.png`) et un test de sensibilité guident le choix de `eps` : à 100 m un cluster géant de 16 422 points se forme par chaînage le long des avenues, à 75 m non. Retenu : **eps = 75 m, 768 hotspots, 69,6 % de bruit**, silhouette 0,60 (hors bruit).

| Méthode (k = 768) | Points affectés | Distance médiane au centre | Silhouette |
|---|---:|---:|---:|
| DBSCAN | 30 % | 49 m | 0,60 |
| K-means | 100 % | 249 m | 0,36 |

K-means affecte tous les points, y compris ceux des rues sans problème particulier, et produit des clusters 5 fois plus étendus : DBSCAN est mieux adapté à la détection de points noirs.

![Hotspots](figures/06_hotspots_map.png)
*Figure 6 – Carte des hotspots piétons/cyclistes (top 15 en rouge). Carte interactive : `figures/06_hotspots_map.html`.*

Top 5 des hotspots (collisions, piétons, cyclistes) : (1) 7th Avenue / W 42nd St, Manhattan (715, 468, 260) ; (2) Delancey St / Grand St, Manhattan (612, 319, 296) ; (3) Avenue of the Americas / W 23rd St (524, 291, 240) ; (4) Canal St / Broadway (368, 238, 131) ; (5) E Fordham Rd, Bronx (366, 285, 83). Sur les 15 premiers, 11 sont à Manhattan, 3 à Brooklyn, 2 dans le Bronx ; le pic horaire se situe entre 14 h et 20 h. **Stabilité** : 73 % des 15 premiers hotspots de 2016-2019 ont un hotspot à moins de 150 m en 2022-2026.

## 6. Analyse des résultats

- **Les trois méthodes convergent** : les usagers de deux-roues (vélo, moto, e-bike) et les collisions à un seul véhicule (en pratique, un piéton ou un cycliste en face) sont à la fois les plus associés à la blessure (A), les variables les plus importantes du modèle (B) et la signature des hotspots (C).
- **Les points noirs sont concentrés** à Manhattan (Midtown, Lower East Side, Canal St), sur des grands carrefours très fréquentés en fin d'après-midi : des aménagements ciblés (priorité piétons, pistes cyclables protégées, phases de feux dédiées) auraient un effet mesurable.
- **Le contexte (heure, météo) pèse peu** comparé au type d'usager et à la cause déclarée.
- **Recommandations** : cibler les ~15 carrefours du top ; surveiller les non-respects de priorité ; compléter la saisie des causes (36 % inconnues).

## 7. Conclusion, limites et perspectives

Nous avons construit une base de 2,3 M de collisions enrichie de météo, nettoyée et normalisée, puis appliqué trois méthodes qui racontent la même histoire : le risque blessant dépend d'abord de **qui** est impliqué et **de quel type de collision** il s'agit, bien plus que de la météo ou de l'heure.

Limites : sous-déclaration des collisions légères et dérive après 2020 (le taux de blessure double, ce qui complique l'extrapolation) ; absence de la vitesse, de l'âge et du trafic (dénominateur d'exposition) ; causes inconnues ; DBSCAN sensible à `eps`. Perspectives : jointure avec les tables Personnes/Véhicules (si l'identifiant officiel est disponible), normalisation par le trafic ou la population, modèles spatio-temporels.

## Références

- NYC Open Data – Motor Vehicle Collisions – Crashes : https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95
- Open-Meteo Historical Weather API : https://open-meteo.com/en/docs/historical-weather-api
- Bibliothèques : pandas, scikit-learn, mlxtend, pyproj, folium, matplotlib, seaborn.

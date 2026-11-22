# Présentation (15 min, 13 diapositives) – plan et notes orales

Chaque diapositive : un titre-message + une figure. Temps total ≈ 15 min.

1. **Titre** (0:30) – « Qu'est-ce qui rend une collision blessante à New York ? »
2. **Question et enjeu** (1:00) – Vision Zero ; piétons et cyclistes ; trois méthodes pour répondre.
3. **Les données** (1:00) – NYPD / NYC Open Data, 2,3 M collisions, 2012-2026, + météo. Limites : sous-déclaration, causes inconnues.
4. **Prétraitement** (1:30) – chiffres clés : 471 k arrondissements imputés (99,9 % d'exactitude), 70 causes → 10 familles, 2 000 libellés de véhicules → 12 classes.
5. **EDA 1 : la chute du COVID** (1:00) – `03_monthly.png` ; taux de blessure 20 % → 44 %.
6. **EDA 2 : heure et usagers** (1:00) – `03_hour_weekday.png` ou `03_vehicles.png` ; vélo 85 % / moto 70 % / voiture 27 % de blessés.
7. **EDA 3 : où ?** (0:45) – `03_density_map.png`.
8. **Méthodes** (0:45) – tableau A / B / C et la question de chacune.
9. **A – Règles d'association** (1:30) – `04_rules_top_injury.png` ; « un seul véhicule + priorité » = piéton/cycliste ; stabilité avant/après COVID.
10. **B – Classification** (2:00) – tableau des modèles (HGB AUC 0,74 ; arbre 0,72) ; découpage temporel ; ablations : véhicules > causes > contexte.
11. **B – Arbre et importance** (1:00) – `05_decision_tree.png`, `05_feature_importance.png`.
12. **C – Hotspots** (1:30) – `06_hotspots_map.png` ; DBSCAN vs k-means (silhouette 0,60 vs 0,36) ; top 5 carrefours.
13. **Synthèse, limites, recommandations** (1:00) – les trois méthodes convergent ; dérive temporelle ; actions ciblées sur ~15 carrefours. Puis questions.

Conseil : répéter avec un chronomètre ; couper la diapositive 7 si le temps manque.

# Présentation (15 min, 15 diapositives) – plan et notes orales

Source du diaporama : `presentation.md` (Marp). Export : `npx @marp-team/marp-cli presentation.md --pdf --allow-local-files`.
Chaque diapositive porte un titre-message et au plus une figure. Les notes orales sont dans les commentaires de `presentation.md`.

| # | Diapositive | Temps | Figure |
|---|---|---|---|
| 1 | Titre | 0:30 | – |
| 2 | Question et enjeu (Vision Zero, 3 méthodes) | 1:00 | – |
| 3 | Les données (source officielle + météo) | 1:00 | – |
| 4 | Prétraitement (tableau problème / traitement / résultat) | 1:30 | – |
| 5 | EDA : rupture COVID | 1:00 | `03_monthly.png` |
| 6 | EDA : usagers et heure | 1:00 | `03_vehicles.png` |
| 7 | EDA : lieux (**optionnelle**) | 0:45 | `03_density_map.png` |
| 8 | Trois méthodes, trois questions | 0:45 | – |
| 9 | A – règles : vélo / moto | 1:00 | `04_rules_top_injury.png` |
| 10 | A – « un seul véhicule » = piéton/cycliste | 0:30 | – |
| 11 | B – modèles (AUC 0,743) | 1:30 | – |
| 12 | B – ablations et importance | 1:00 | `05_feature_importance.png` |
| 13 | C – hotspots DBSCAN | 1:30 | `06_hotspots_map.png` |
| 14 | Synthèse et recommandations | 1:00 | – |
| 15 | Limites et perspectives | 0:30 | – |

Total ≈ 15:00 (≈ 14:15 sans la diapositive 7). Questions après la diapositive 15.

Conseil : répéter avec un chronomètre ; couper la diapositive 7 si le temps manque. Figures de secours : `05_decision_tree.png`, `05_roc_pr.png`, `03_hour_weekday.png`.

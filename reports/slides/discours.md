# Discours de soutenance (≈ 15 min, ≈ 1 900 mots)

Un bloc par diapositive de `presentation.md`. Les temps sont cumulés. Dites les chiffres lentement ; ne lisez pas le texte des diapositives, commentez-le.
Diapositive 7 optionnelle : sautez-la (et son bloc) si vous avez plus de 30 s de retard.

---

## 1. Titre (0:00 – 0:30)

Bonjour à tous. Je vais vous présenter mon projet de fouille de données, qui porte sur une question simple : **qu'est-ce qui rend une collision blessante à New York ?** J'y réponds avec trois méthodes différentes : des règles d'association, de la classification et du clustering spatial, et à la fin nous verrons si elles racontent la même histoire.

## 2. Une question de sécurité publique (0:30 – 1:30)

New York a adopté en 2014 le programme **Vision Zero** : l'objectif est de ne plus avoir de morts ni de blessés graves sur ses routes. Pour agir, la ville a besoin de savoir *quels facteurs* sont associés aux blessures, et *où* les piétons et les cyclistes sont les plus exposés.

Pour répondre, j'utilise trois méthodes complémentaires. Les règles d'association disent *quelles combinaisons* de facteurs accompagnent une blessure. La classification demande si l'on peut *prédire* qu'une collision sera blessante. Et le clustering spatial indique *où* se situent les zones dangereuses. Une précision dès maintenant : ces résultats sont descriptifs ; ils montrent des associations, pas des causes.

## 3. Les données (1:30 – 2:30)

Les données viennent de **NYC Open Data**, la table *Motor Vehicle Collisions – Crashes*, alimentée par les rapports de police du NYPD. C'est une source officielle, pas une plateforme tierce. Elle contient **2,3 millions de collisions**, de juillet 2012 à novembre 2026, avec 29 variables.

Je ne me suis pas arrêté là : j'ai enrichi chaque collision avec la **météo quotidienne** – pluie, neige, température, vent – via l'API Open-Meteo, puis avec les jours fériés, la saison, le week-end, et une variable qui indique si la collision a eu lieu après le COVID. J'ai aussi construit des indicateurs de véhicules et d'usagers. Au final, la base compte 2,3 millions de lignes et 75 colonnes.

## 4. Prétraitement (2:30 – 4:00)

Ces données brutes étaient loin d'être exploitables, et ce tableau résume le travail.

Premier problème : les **coordonnées**. Plus de 8 000 étaient absentes ou situées hors de New York ; je les ai corrigées. Deuxième problème : l'**arrondissement** manquait pour 471 000 collisions. Je l'ai imputé avec les plus proches voisins géographiques, et un test de contrôle donne une exactitude de 99,9 %.

Ensuite, la **normalisation des libellés**. Les causes étaient saisies sous environ 70 formulations, que j'ai regroupées en 10 familles. Les véhicules étaient décrits par environ 2 000 libellés différents – « sedan », « SUV », « bike », avec toutes les variantes d'orthographe – que j'ai ramenés à 12 classes.

Deux points de vigilance. D'abord, la cause reste **inconnue pour 35,7 %** des collisions : c'est une limite des données, pas du traitement. Ensuite, et c'est essentiel pour la suite, **aucune variable issue du bilan humain** – nombre de blessés, de tués – n'est utilisée pour prédire : sinon le modèle tricherait.

## 5. Exploration : la rupture du COVID (4:00 – 5:00)

Premier constat de l'exploration, visible sur ce graphique mensuel : en **mars 2020**, le nombre de collisions s'effondre, ce qui est logique avec le confinement.

Mais regardez ce qui se passe ensuite : la **part de collisions avec blessés passe de 20 % en 2013 à 44 % en 2025**. Les routes sont-elles devenues deux fois plus dangereuses ? Probablement pas : l'explication la plus plausible est une **sous-déclaration des cas légers**, que la police enregistre moins. Cette dérive des données aura une conséquence directe : j'ajoute une variable post-COVID, et je validerai mes modèles **dans le temps**, pas au hasard.

## 6. Exploration : usagers et heure (5:00 – 6:00)

Deuxième constat : le **type d'usager** pèse bien plus que l'heure. Quand un vélo est impliqué, **85 %** des collisions font au moins un blessé. Pour une moto, 70 %. Pour une voiture seule, 27 %.

L'heure, elle, joue un rôle secondaire : le pic de collisions est à 16 heures, mais c'est à 21 heures que la probabilité de blessure est la plus forte, à 33,8 %. Les usagers vulnérables sont donc le signal principal.

## 7. Exploration : les lieux — *optionnelle* (6:00 – 6:45)

Sur la carte de densité : **Brooklyn** a le plus grand nombre de collisions, mais c'est **Manhattan** qui a la plus forte part de piétons et de cyclistes touchés, 12,6 %. Autrement dit, le volume total n'est pas la même chose que l'exposition des usagers vulnérables. Nous y reviendrons avec les hotspots.

## 8. Trois méthodes, trois questions (6:45 – 7:30)

Je passe aux méthodes. Chacune répond à une question différente : la méthode A, les règles d'association, cherche les combinaisons associées aux blessures ; la B, la classification, teste si l'on peut prédire une collision blessante sur des données futures ; la C, le clustering, localise les zones dangereuses. Le fil conducteur, c'est de vérifier si ces trois angles convergent.

## 9. A – Vélo et moto (7:30 – 8:30)

Pour les règles d'association, j'utilise l'algorithme FP-Growth sur un échantillon de 500 000 collisions, avec un support minimal de 1 %. J'ai vérifié sur un sous-échantillon qu'Apriori retrouve exactement les mêmes itemsets.

Une notion à retenir : le **lift**. C'est la confiance de la règle divisée par le taux de base. Ici, le taux de base de blessure est de 28 %. Un lift de 2,9 signifie que la blessure est presque trois fois plus probable que d'habitude.

Résultats : si un vélo est impliqué, 82 % des collisions font un blessé, soit un lift de 2,94. Pour une moto, 68 %, lift de 2,43. Ces règles sont attendues, mais elles confirment l'analyse exploratoire.

## 10. A – « Un seul véhicule » (8:30 – 9:00)

La règle la plus intéressante est moins évidente : « **un seul véhicule et non-respect de la priorité** », avec 79 % de confiance. Pourquoi un seul véhicule suffirait-il à blesser ? Parce que l'autre partie est un **piéton ou un cycliste**, qui n'apparaît pas dans la liste des véhicules. Pour un piéton touché, cette règle atteint un lift d'environ 11 ; pour un cycliste, plus de 23.

Et ces règles sont **stables** : après 2020, les lifts baissent parce que le taux de base double, mais l'ordre des règles ne change pas.

## 11. B – Les modèles (9:00 – 10:30)

Passons à la classification. La cible : la collision a-t-elle fait au moins un blessé ou un tué ? J'utilise un découpage **temporel** : entraînement de 2016 à 2022, validation en 2023, test en 2024. C'est plus exigeant qu'un découpage aléatoire, qui donnerait un résultat plus flatteur mais trompeur, puisqu'on ne prédit jamais le passé dans la réalité.

J'ai comparé cinq modèles, du plus simple au plus puissant. Le Bayes naïf obtient une AUC de 0,689, la régression logistique 0,706, l'arbre de décision 0,720, la forêt aléatoire 0,735 et le **gradient boosting 0,743**, meilleur sur toutes les métriques.

Attention à ne pas surinterpréter : un AUC de 0,74 est **modeste**. C'est en partie la conséquence de la dérive : le taux de blessure passe de 24 % à l'entraînement à 44 % au test. J'ai délibérément gardé ce test difficile.

## 12. B – Ce que le modèle utilise (10:30 – 11:30)

Qu'est-ce qui rend le modèle utile ? J'ai retiré des groupes de variables pour le mesurer. **Sans les causes**, l'AUC tombe à 0,687. **Sans les véhicules**, elle tombe à 0,662, soit la plus forte baisse. Avec seulement le contexte – lieu, heure, météo – on est à 0,563, à peine mieux que le hasard.

Le classement est clair : **les véhicules comptent plus que les causes, qui comptent plus que le lieu et l'heure.** C'est cohérent avec les règles d'association. Et la limite est claire aussi : la vitesse, l'âge, la ceinture ne sont pas dans les données ; elles expliqueraient sans doute une grande part de la gravité.

## 13. C – Hotspots (11:30 – 13:00)

Dernière méthode : où se concentrent les piétons et cyclistes touchés ? Je prends les **143 476 collisions** concernées et j'applique **DBSCAN**, qui regroupe les points denses. J'ai choisi un rayon de **75 mètres** et un minimum de 30 points. Avec 100 mètres, un seul cluster géant se forme le long des avenues, ce qui n'a pas de sens.

Résultat : **768 hotspots**. 69,6 % des points sont du bruit : ce sont des collisions diffuses, qui n'appartiennent à aucune zone dense – et c'est une information utile en soi. Comparé à k-means, DBSCAN est nettement meilleur : silhouette de 0,60 contre 0,36, et des clusters beaucoup plus compacts – 49 mètres de distance médiane au centre, contre 249 mètres.

Le top 5 : 7th Avenue et 42nd Street, Delancey et Grand Street, Avenue of the Americas et 23rd Street, Canal Street et Broadway, et East Fordham Road dans le Bronx. **Onze des quinze premiers hotspots sont à Manhattan**, avec un pic entre 14 h et 20 h. Et ils sont **stables** : 73 % des hotspots de 2016-2019 sont toujours actifs à proximité après 2022.

## 14. Synthèse et recommandations (13:00 – 14:00)

Que retenir ? Les trois méthodes convergent. Les **usagers vulnérables** – vélo, moto, piétons – sont le facteur numéro un, que l'on regarde les règles ou le modèle. Les collisions à **un seul véhicule** cachent souvent un piéton ou un cycliste. Et le risque est **concentré** : quelques grands carrefours, surtout à Manhattan. L'heure et la météo ont des effets secondaires.

Côté recommandations : aménager en priorité les quinze principaux carrefours, renforcer la priorité accordée aux piétons et aux cyclistes, améliorer la saisie des causes – 35,7 % inconnues, c'est trop – et mesurer l'effet des aménagements avant et après.

## 15. Limites et perspectives (14:00 – 14:40)

Les limites, honnêtement : la sous-déclaration des cas légers, la dérive après 2020, des causes manquantes ou peu fiables, l'absence de vitesse, d'âge et de trafic, et une sensibilité au rayon choisi pour DBSCAN. Pour aller plus loin : joindre les tables Personnes et Véhicules, utiliser le trafic comme mesure d'exposition, tester des modèles spatio-temporels, et évaluer les aménagements avant/après.

Je vous remercie de votre attention, et je suis prêt à répondre à vos questions. *(14:40 – 15:00)*

---

## Questions probables (réponses courtes)

- **Pourquoi AUC et pas la précision ?** Les classes ne sont pas équilibrées et le taux de base dérive ; l'AUC ne dépend pas du seuil, l'AUC PR et le F1 complètent.
- **Pourquoi un découpage temporel ?** Pour simuler un usage réel (prédire le futur) et ne pas surestimer la performance. Un découpage aléatoire donne environ 0,78 d'AUC, mais n'est pas honnête.
- **Pourquoi exclure 2025-2026 de la classification ?** La cause y est inconnue dans plus de la moitié des lignes : la saisie est encore incomplète.
- **Le lift prouve-t-il une cause ?** Non, c'est une association ; il ne contrôle ni l'exposition ni les variables absentes.
- **Pourquoi 69,6 % de bruit ?** Beaucoup de collisions sont isolées ; c'est un choix de paramètres (75 m, 30 points) qui privilégie des hotspots nets plutôt que des clusters géants.
- **Qu'avez-vous fait contre la fuite de cible ?** Une assertion vérifie qu'aucune colonne dérivée du bilan humain n'entre dans les variables explicatives.

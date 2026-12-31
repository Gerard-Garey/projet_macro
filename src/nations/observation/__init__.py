"""Observation : séries et exports.

Les séries sont tenues hors de l'état et n'ont **aucun effet sur la
trajectoire** : activer, désactiver ou modifier l'observation ne change aucun
résultat du moteur.

Modules (ADR 0012, Conséquences) :
- `observateur` : protocole `Observateur`, `ObservateurNul`, événement `FinDePas` ;
- `residus` : `ReleveDesResidus`, relevé des résidus / S des identités du noyau ;
- `cout` : `ReleveDuCout`, relevé du coût de calcul par pas ;
- `serie_test_zero` : `SerieDuTestZero`, grandeurs B1 à B26 de `tab:criteres-j3` et r̂*,
  moyennes par bloc de 60 pas et écarts d'A2 ; ratio au PIB annuel (#176) ;
- `releve_des_tours` : `ReleveDesTours`, états, variables du pas et flux exécutés de chaque tour ;
- `comparaison_appariee` : écarts d'une trajectoire à son témoin sans décision, définitions
  comprises (`GRANDEURS`) ; ADR 0022, annotation du 31/12/2026, point 2 (#155) ;
- `evenements_du_taux` : événements à dire au joueur : écart de taux et plein emploi (#242), taux
  directeur ou taux des dépôts négatif (#223).

`observation` n'importe de `nations` que `etat` et `noyau`, pour les types, le catalogue et les
identités. Le moteur n'en importe que le protocole (`observateur`) ; l'interface, les séries et la
comparaison.
"""

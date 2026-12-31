"""Assemblage du modèle livré : seule couche qui importe les blocs (ADR 0022, section A).

Le module `socle` réunit les huit blocs réels, la déclaration des entrées du tour,
la lecture de la prescription de taux avant le pas et la boucle des pas. Règles de la couche :

- elle n'importe que `blocs`, `moteur` et `leviers` ;
  ni `scenarios` ni `observation` : l'appelant apporte l'état initial
  (`nations.scenarios.initial.etat_initial`) et l'observateur ;
- aucune couche ne l'importe, sinon l'interface ;
- **aucun drapeau de mode** : aucun argument n'y choisit une variante de bloc ou
  d'équation. Une variante se compose hors de `src/`, sur le n-uplet de
  `socle.blocs_du_socle_complet`, et passe par `nations.moteur.ordonnanceur.assembler`.
"""

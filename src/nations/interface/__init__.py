"""Interface en ligne de commande : saisie, appel du moteur, restitution. **Aucun calcul économique.**

Contrat : ADR 0022, point 7 et annotation du 31/12/2026, points 2 à 5 ; `docs/exigences.md`.

Commande, depuis le dépôt : `uv run python -m nations.interface [journal]`.

Modules :
- `journal` : lecture d'un fichier d'ordres ;
- `partie` : saisie des ordres par `nations.leviers`, puis les deux trajectoires, avec et sans la
  décision, par `nations.assemblage` ;
- `rapport` : mise en page de la comparaison rendue par `nations.observation` ;
- `messages` : phrases des événements, des alertes, des refus et des arrêts ;
- `nombres` : écriture des nombres ;
- `version` : commit du moteur exécuté ;
- `journaux/` : les deux journaux d'exemple.

La couche importe `assemblage`, `scenarios`, `leviers`, `observation`, `etat.sauvegarde`,
`moteur.parametres.ensemble` et `moteur.diagnostics`, jamais `blocs`, `noyau` ni
`moteur.ordonnanceur` ; aucune couche ne l'importe. Tout nombre affiché vient d'`observation`, de
`leviers` ou des tables ; l'interface l'arrondit, l'aligne, et choisit une phrase sur un fait reçu. Un
test l'éprouve : aucune opération arithmétique, hors deux conversions de date (`journal`).
"""

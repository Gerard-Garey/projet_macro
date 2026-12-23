## Objet

<!-- Ce que change cette PR. Un « Closes #N » par ligne, un par issue du périmètre. -->

Closes #

## Résultats modifiés

<!-- « Aucun », ou un tableau avant / après par commit qui change un résultat : grandeur / avant / après / écart / explication, avec le visa. -->

## Escalades, relances et arrêts

<!-- « Aucune », ou une ligne par escalade, relance ciblée ou arrêt (docs/agents/routage.md, § 7) : fiche / modèle / critère déclenché / statut obtenu / suite. En revue de version : la réponse du mainteneur sur Fable (docs/agents/revue-de-version.md, étape 3). -->

## Contrôles

- [ ] Batteries de `CLAUDE.md`, « Commandes », vertes
- [ ] Invariants de `CLAUDE.md`, « Architecture », respectés
- [ ] Circuit d'agents suivi (`CLAUDE.md`, « Sous-agents ») ; vérificateurs concernés conformes
- [ ] Revue finale complète (règle 10) faite sur l'état final, corrections postérieures revues
- [ ] Spécification mise à jour (passage unique de `docwriter`, un commit `docs:` par issue) et validée par l'expert pilote (`macro` ou `monnaie`)
- [ ] Choix d'approche d'un bloc : fiche comparative et décision du mainteneur (M-n) citées
- [ ] Changement d'un résultat final ou d'un verdict : visé par le mainteneur
- [ ] Handoff à jour (branche de travail ; sans objet pour un correctif rapide) : `bash .claude/outils/controle_handoff.sh origin/<branche>` au statut 0 sur le dernier commit poussé, sortie citée ici
- [ ] Revue de version (branche de revue de version ; sans objet ailleurs) : chaque constat de version porte la décision du mainteneur, `docs/revue-de-version.md` retiré avant le handoff
- [ ] Aucun secret ni donnée confidentielle (le dépôt peut être public)

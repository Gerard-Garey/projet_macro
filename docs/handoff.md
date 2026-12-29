# Handoff — claude/fermeture-budgetaire (29 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `40fc113` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries : unitaires sur l'arbre de `40fc113`, 3 529 passés, 2 sautés, 7 échecs attendus ; concordance et matrices sans écart ; invariants sur `509993a`, 1 111 passés, 3 sautés, 6 échecs attendus (seule la documentation change ensuite). CI de `40fc113` : les cinq travaux verts, empreintes comprises ; annotations lues, aucune autre que la dépréciation de Node.js 20 (#332). Fable : 0 sur 3.

## 1. Suite prévue

**La branche est terminée ; le mainteneur fusionne la PR #336** (commit de fusion). Ensuite :

1. Vérifier que #317 est fermée, et elle seule ; que `docs/handoff.md` est dans `main`.
2. `architect` : point d'étape, ligne 21 rangée parmi les branches fusionnées, issues ouvertes recomptées.
3. Cadrage de la version 2 avec le mainteneur (M40, M51), qui n'est plus bloqué. Ordre retenu : P689, feuille de route, § 2. Premier travail : **#337** (« Taux »), dont les critères sont à valider avant tout essai.

## 2. En cours, et pourquoi

Rien d'engagé. À savoir :

- **Dette-2 est décidée, non codée** (M53, #338). Le moteur exécute toujours la règle de M33 ; `src/` est inchangé.
- **Les sondes marquées [S] dans la fiche ne sont pas dans le dépôt** : leurs scripts disparaissent avec le conteneur. `audit` en a recalculé la plupart. Une valeur [S] qui fonderait une décision est à verser d'abord dans `outils/` (P566), en premier la plage de rigueur sans taux négatif « en chemin » (fiche, § 9.1).
- **Les cas 8 et 9 sur 9 « sans titres négatifs » ne sont pas des cas tenus** : ils dépendent de #148 (fiche, § 5.5).
- **Avant le code de #338**, un point de forme revient à `architect` : où calculer b̄(π\*), dont la forme fermée est dans `src/nations/scenarios/stationnaire.py`, qu'un bloc n'importe pas (fiche, § 9.2).
- **`CONTEXT.md`** ne définit ni « rappel de dette » ni « dette visée » : à faire au plus tard avec #338.
- **Empreintes des deux nouveaux outils** : brutes, comparables sur une même machine seulement ; aucune règle de normalisation adoptée.

## 3. En attente du mainteneur

- **Fusion de la PR #336.**
- **Au cadrage de la version 2** (feuille de route, § 4, points ouverts du 29/12) : place de #318 avant ou après la première tranche du J4 ; ouverture du levier de cible pendant le J4 (M32 et P689) ; bornes provisoires de la hausse de taux saisie, à proposer par `monnaie` ; #263 avant ou avec #337.
- **P689 amende M41, M44 et P398** pour le seul levier de taux : dit en séance après la réponse, sans retour du mainteneur.
- **Critères de #337 et de #338** : à valider avant tout essai et avant tout code.
- **Source à lire** : Rachel et Summers (2019) et Bohn (1998), inaccessibles depuis la session cloud (fiche, § 3.0).
- **Hérités de la PR #334, sans réponse** : valeur 0,625 de la condition C52 (`c61fdf1`) ; lecture « P668, seule exception à P667 » ; suppression de la branche distante `claude/bold-maxwell-ptoa7q` (P663) ; liste de contournement du ruleset (#14) ; textes de Ball (#264).

Décisions non consignées : aucune (M53, P686 à P691 sont dans la feuille de route, § 4). Issues proposées non créées : aucune.

## 4. Renvois

- **PR #336** : résultats des deux lots, escalades, contrôles ; commentaires : brief du lot 2, bilans du journal des agents.
- **Fiche** : `docs/blocs/fermeture_budgetaire.md` ; comparaison § 4, avis § 5 à § 7, décision § 8, conséquences § 9.
- **Commits du 29/12** : lot 2 `b3159f3` et `46bc6ae` ; fiche `1ae8b37` ; décisions `7d560e0` ; spécification `51ee0a0` ; README `509993a` ; retouches de la revue finale `40fc113`.
- **Issues** : créées #337 et #338 ; commentées #89, #148, #223, #321 et #322.

## 5. Skills, agents et workflows suggérés

- `architect-approfondi` pour le point d'étape et le cadrage de la version 2.
- `macro-approfondi` (pilote), `monnaie-approfondi` et `jeu-approfondi` pour #337.

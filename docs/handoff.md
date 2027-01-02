# Handoff — claude/dette-2 (2 janvier 2027, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `1d4cd13` (dernier commit avant celui-ci) ; CI à cinq travaux verts sur cette tête, batteries comprises. Annotations : dépréciation de Node.js 20 (#332) et coût du noyau seul, 0,5209 ms par pas pour un repère de 0,5, non bloquant (rubrique 2). Aucun agent ni commande en arrière-plan. Fable : 0 sur 3.

## 1. Suite prévue

1. **Fusion de la PR #346 par le mainteneur** (commit de fusion). Vérifier ensuite que #338 et #348 sont fermées, et elles seules.
2. **Point à mi-budget** (P704) avec le mainteneur : `architect-approfondi` prépare le point d'étape, clôt la ligne 26 dans la feuille de route et cadre la branche 5 (calibration : #318, #322, #347 proposée ; feuille de route, § 2). La feuille est à 23 octets de son plafond de 60 000 : l'alléger d'abord.
3. Ouvrir la branche 5 sur commande du mainteneur.

## 2. En cours, et pourquoi

Rien d'engagé. À savoir :

- **Coût du noyau seul au-dessus du repère** : 0,3461 et 0,5225 ms en CI le 01/01/2027, 0,5209 ms le 02/01/2027. Aucun fichier de `src/nations/noyau/` ne change sur la branche ; l'écart est attribué à la machine de la CI (supposé, non démontré). À surveiller au point d'étape.
- **Arrêt du moteur à barème d'impôt très bas** : trouvé en revue finale, antérieur à la branche, hors de tout levier ouvert. Déclaré dans la spécification (`sec:finances_publiques-transferts`, « Intérêts impayables »), non corrigé : toute correction change une équation (M33, M36).
- **Laissé en l'état** : une ligne de docstring de plus de 140 caractères (`src/nations/moteur/formes_stationnaires.py:49`).
- **Ligne 18 du tableau des instabilités** : le seuil en λ_H sous la règle de taux y est dit sans chiffre ; l'écrire demande deux entrées d'`EXCLUS` dans `outils/maquette_conjointe.py`.
- **Non relu à la source** : la définition de la durée d'un épisode chez Ball, « du pic au creux » (#264).

## 3. En attente du mainteneur

- **Fusion de la PR #346.**
- **Accord pour créer une issue et deux commentaires** (#194, #322), textes prêts : [commentaire de la PR #346](https://github.com/Gerard-Garey/projet_macro/pull/346#issuecomment-8305620155). L'issue est à traiter avant d'ouvrir le barème, la dépense ou la cible. Une fois créée, ajouter son numéro à la spécification, « Intérêts impayables ».
- **Avec #82**, avant d'ouvrir le levier de couverture des intérêts : rejuger P563 et le libellé « dominance budgétaire » (feuille de route, § 2).
- Branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663) ; autres points : feuille de route, § 4.

Les décisions prises en séance sont consignées, P769 comprise.

## 4. Renvois

- **PR #346** : rangs, escalades, constats de la revue finale, tableaux V1, V2 et complément visé (commentaire 8304464224).
- **Fiche T2**, `docs/blocs/fermeture_budgetaire.md`, § 11 : critères, et § 11.7, résultats.
- **Commits** : rappel de dette `e25dd76` ; #348 `fcbcede` ; republication `a0dbcbe` ; référence `54f86c6` ; spécification `078b8c2`, `20113d0` et `1d4cd13`.
- **Décisions** : P755 à P769, feuille de route, § 4 (le texte sorti se lit aux SHA qu'elle cite).
- **Non tenus et publiés** : critère 8, coût de désinflation (à reprendre avec λ_e, #322) ; #80 ; CT-9.

## 5. Skills, agents et workflows suggérés

- `architect-approfondi` : point à mi-budget et plan de la branche 5.
- `macro-approfondi` et `monnaie-approfondi` : sources de ζ (#347), réglages de la règle de taux (#322).

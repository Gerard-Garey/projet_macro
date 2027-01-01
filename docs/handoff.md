# Handoff — claude/titres-et-taux-negatifs (1er janvier 2027, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `6fcd085` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries complètes sur `fef9331` : unitaires 4 173 passés, 2 sautés, 9 échecs attendus ; invariants 1 250 passés, 3 sautés, 1 échec attendu ; empreintes des bancs identiques à la référence `91c70ed`. `6fcd085` ne change que du texte : concordance et matrices sans écart, 235 tests liés au texte passés. CI de `6fcd085` : cinq travaux verts ; seule annotation, la dépréciation connue de Node.js 20 (#332). Fable : 0 sur 3.

## 1. Suite prévue

La branche est terminée : rangs 0 à 11 de la ligne 25 faits, revue finale favorable. Dans l'ordre :

1. **Fusion de la PR #345 par le mainteneur** (commit de fusion). Vérifier ensuite que #148, #223 et #248 sont fermées, et elles seules.
2. Point d'étape d'`architect`, puis ouverture de la **ligne 26, Dette-2** (#338). Le rappel lit la dette consolidée, non la dette brute ; conditions : feuille de route, § 2 et 3. À sa fusion, point à mi-budget (P704).

## 2. En cours, et pourquoi

Rien d'engagé. Trois choses utiles à Dette-2 :

- **Les comptes du critère 1 (a) de la fiche T2 ont bougé** : 8 cas tenus sur 9 (Dette-2), 9 avec « Taux ». Ils sont prospectifs, mesurés à η_D = 0, et ne révisent pas M53. Dette-2 + Taux manque toujours 3 (a), et son 9 sur 9 bascule sous ζ × 0,5 ou δ × 0,5.
- **La borne de rigueur des leviers budgétaires** est désormais le domaine déclaré C51, non plus l'extinction de la dette.
- **`outils/rigueur_et_taux_negatif.py` se rejoue après #338** (P751) : environ trois minutes, sortie de référence SHA-256 `d43416ca…`.

Piège relevé à la revue : les écarts de production du visa V1 (+2,57 % puis −1,72 %) comparent deux moteurs au même tour. Ils disent un décalage de calendrier, non une amplification : l'épargne **avance** la reprise, puis le repli.

## 3. En attente du mainteneur

- **Fusion de la PR #345.**
- **Issue proposée, non créée** : « Libellés du script d'état stationnaire valables sans dette » (`needs-triage`). Les libellés de `marge_E1`, `hausse_admissible`, `marge_J_nu` et `caisse_MG7` d'`outils/etat_stationnaire.py` citent PB ou M^G\*, exacts seulement si B > 0 ; les valeurs sont justes. Les récrire change `tests/references/etat_stationnaire.txt`, donc à faire avec sa prochaine régénération visée.
- #89 : décider, avant l'essai, si une épargne au-delà d'une dette nulle compte dans un score (avis de `jeu` : non).
- Branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663).
- Autres points ouverts : feuille de route, § 4.

Toutes les décisions prises en séance sont consignées : P752 (visa V1), P753 (publication dans #89), P754 (visa V2).

## 4. Renvois

- **PR #345** : rangs, choix techniques, relances, bilans des agents.
- **Fiche T5**, `docs/blocs/titres_et_taux_negatifs.md` : verdicts des critères au § 9.1, points transmis au § 9.
- **Tableaux avant / après** : `91c70ed` (V1) et `71f71dd` (V2).
- **Commentaire dans #89**, point 3 corrigé le 01/01/2027 (« avancée » au lieu d'« amplifiée »).
- **Transmis au J6, à la branche 7 et à la saisie tour par tour** : feuille de route, § 2, « Autres rattachements ».
- **ADR** 0005, 0011, 0014, 0015, 0016 et 0022, annotations du 01/01/2027.

## 5. Skills, agents et workflows suggérés

- `architect` : point d'étape après la fusion ; `architect-approfondi` : plan de la ligne 26.
- `macro-approfondi` (bloc 9) et `monnaie-approfondi` : critères de Dette-2, écrits avant l'essai.

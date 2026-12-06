# Handoff — claude/j3-f1c-attraction (6 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `8f9d9bb`, égale à `origin/claude/j3-f1c-attraction` ; batteries sur l'état de #180 avant la reprise des mineurs : unitaires 2 460 passed, 2 skipped, 2 xfailed ; invariants 1 004 passed, 3 skipped, 6 xfailed ; concordance et matrices « Aucun écart » ; après la reprise, `tests/invariants/test_zero.py` 30 passed, empreinte des mesures publiées `f8ea7955…36fe` (inchangée) ; CI de `8f9d9bb` en cours à la rédaction (« Contrôles du dépôt » `success`), CI de `77f2bd3` verte (quatre contrôles) ; Fable 1 sur 3.

## 1. Suite prévue

Ligne 15 ter, plan approuvé (feuille de route § 1 ; décisions dans la PR #249). Faits : rang 0, rang 0 a, rang 2 (#180 : `4e4152e`, `7f6cf6e`, `8f9d9bb`), rang 3 (précisions de F2 approuvées), rang 3 bis (ADR 0019 accepté). Restent, dans l'ordre :

1. **Rang 4 (#235)** : commiter la perturbation. Première action : appliquer les patchs audités du commentaire 7466164791 de la PR (`code:` puis `tests:`, relatifs à `77f2bd3`, rebasés sans conflit attendu sur `8f9d9bb` : supposé, à vérifier par `git apply --check`), relancer les quatre batteries, commiter, pousser.
2. **Rang 1 (#233)** : refaire le travail de `coder` (voir rubrique 2), puis **soumettre le tableau avant / après au visa du mainteneur avant tout commit** (P453).
3. **Rang 6 (#237)** : visa de `monnaie` sur les valeurs de C62 et BC2, puis `coder` (point A, Q7), commit `docs:` des fiches (exception P242 accordée), `code:` des motifs ; tout est dans le commentaire 7466174714.
4. **Rang 5** : essai F2 (graines 1 à 10, 720 pas, π\* = 2 %), dans `tests/invariants`, après les rangs 1 et 4 ; verdict soumis au visa du mainteneur.
5. Rangs 7 à 10 : mesures « après », `docwriter` (un passage, un `docs:` par issue, avec la correction prospective de F2, la règle de #180 dans `tab:criteres-j3`, la phrase l. 3646 renvoyant à #248), revue finale complète et `/code-review`, consignation d'`architect` (P489 et suivantes, annotations de l'ADR 0015, de l'ADR 0016 et de `CONTEXT.md` selon W9), handoff de fin de branche.

## 2. En cours, et pourquoi

- **#233, travail perdu avec le conteneur** (mesuré : rien n'est commité ; le second passage de `coder` tournait encore à la rédaction, ses résultats ne seront pas relus par cette session). Pour le refaire : brief de `macro` (lecture de P88 : `facteurs` compose G_r = f(g_pr)·f(g_N) et Γ̄ = G_r·f(π̄), f = (1 + x)^{1/n_a}, ordre de `moteur/ouverture.py:107-113` et `:133-137`, égal au bit au moteur à n_a = 12) ; alignement aussi de la seconde route `un_pas` et du contrôle de domaine d'`outils/etat_stationnaire.py` (Q1) ; **`rho_K` et `rho_IN` alignés aussi** (décision révisée, rubrique 3), avec leurs appelants (`outils/etat_stationnaire.py:542-549`, `outils/maquette_conjointe.py:487` et `:2739`, `tests/unitaires/test_etat_stationnaire.py:1428`). Mesures du premier passage, sans l'alignement de `rho_K` (mesuré, à refaire) : référence (π̄ = 2 %, g_N = 0) identique au bit ; Γ̄ +1 ulp à π̄ = 10 % et à g_N = 0,001 ; état résolu changé d'au plus 1,3e−13 relatif hors référence ; SHA-256 de la sortie du script `c6ab4dc2…` → `57a6e24d…` (13 lignes) ; empreintes des bancs changées à π\* = 10 % seulement ; verdicts et 8 échecs attendus inchangés ; plus grand résidu de la grille 6,65e−15 → 1,8e−14 à cause de `rho_K`, que l'alignement doit ramener (mesuré par substitution).
- **Mineurs reportés à la revue finale** (mesuré, audits légers) : A-1, docstring du champ `graine` (`etat/schema.py`, dans le patch du rang 4) dit « lue par `scenarios.perturbation` seule », alors que l'ordonnanceur la reporte (`ordonnanceur.py:981`) ; B-1, `tests/invariants/test_zero.py` (`complement`) : une non-tenue due à une valeur manquante publie `0.0` dans le tuple, sans cause. Le circuit n'autorisait qu'une reprise par issue.
- **Constats de `macro` sur #237** (mesuré) : la valeur en vigueur de ζ_c est 7,74, et non 8,48 comme le dit l'issue ; les l. 1998-1999 de la fiche 9 sont devenues 2000-2001 ; la note du point d'étape « ne citent plus 8,76 » est une lecture erronée.
- **Coût** (supposé) : trois batteries d'invariants en parallèle sur quatre cœurs prennent environ 8 min 30 chacune ; en lancer moins à la fois.

## 3. En attente du mainteneur

Décisions de séance du 06/12/2026, **non encore consignées dans la feuille de route** (à numéroter P489 et suivantes par `architect`) ; toutes sont publiées dans la PR #249, sauf la dernière :

- Q1 à Q9 du plan (commentaire 7465119933), issue #250 créée ;
- règle de #180, Q-a à Q-d (commentaire 7465275181), issue #251 créée ; #233 Q1 = oui (commentaire 7465275181) ;
- critère F2 (J3) : option (a), clause « 𝒩_12 < 𝒩_11 » retirée par correction prospective, précisions (i) à (iii), comparateur Q-F2-5, amendements A1 à A5 ; ADR 0019 accepté avec W1 à W9 ; issue #252 créée (commentaire 7465471117) ;
- #237 : liste de l'issue seule, Q3 et Q4 « republier », exception P242 accordée (commentaire 7466156770) ;
- **#233, Q2 révisée** (texte exact de la question tranchée : « Revenir sur Q2 ? » → « Aligner rho_K et rho_IN : ils reçoivent g_pr et g_N au lieu de g, leurs appelants dans outils/ et tests/ sont adaptés ; le résolveur redevient cohérent au bit ; nouvelle mesure du tableau »), 06/12/2026, en séance, publiée nulle part ailleurs.

Attentes : visa du tableau avant / après de #233 ; visa du verdict de F2 ; visa de `monnaie` sur les valeurs de #237.

## 4. Renvois

- PR #249 : corps (périmètre, escalades), commentaires cités ci-dessus, patchs du rang 4 (7466164791), compte rendu de `macro` sur #237 (7466174714), règle de #180 (7465255660), précisions de F2 et avis de `monnaie` (7465383866).
- Feuille de route § 1 (plan, critères d'acceptation, conditions d'arrêt) : `eb47854`. ADR 0018 (handoff) et ADR 0019 (perturbation) : `docs/adr/`.
- Commits de la branche : `git log --oneline origin/main..HEAD`.
- Issues créées pendant la session : #250, #251, #252.

## 5. Skills, agents et workflows suggérés

- `coder` puis `audit` (léger) pour le rang 4 si les patchs ne s'appliquent plus, et pour #233 (circuit 2, `macro` en conformité).
- `monnaie` (routine) : visa des valeurs de C62 et BC2 de #237.
- `macro` puis `monnaie` consulté : conformité de l'essai F2 aux précisions (rang 5).
- `docwriter` une fois, en fin de branche ; `audit` (revue finale) et `/code-review` ; `architect` pour la consignation.

# Handoff — claude/j3-f1c-attraction (6 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `8f35bcc`, égale à `origin/claude/j3-f1c-attraction`, arbre propre, aucune tâche en arrière-plan ; batteries mesurées à `8f9d9bb` (dernier commit de code ; les commits suivants ne touchent que `CLAUDE.md` et `docs/agents/handoff.md`) : unitaires 2 460 passed, 2 skipped, 2 xfailed et invariants 1 004 passed, 3 skipped, 6 xfailed, sur l'état de #180 avant la reprise des mineurs ; après la reprise, `tests/invariants/test_zero.py` 30 passed, empreinte des mesures publiées `f8ea7955…36fe` (inchangée) ; concordance et matrices « Aucun écart » ; CI de `8f35bcc` en cours à la rédaction (« Contrôles du dépôt » et « Concordance » `success`) ; CI de `8f9d9bb` annulée par les poussées suivantes ; Fable 1 sur 3.

## 1. Suite prévue

Ligne 15 ter, plan approuvé (feuille de route § 1 ; décisions dans la PR #249). Faits : rangs 0, 0 a, 2 (#180 : `4e4152e`, `7f6cf6e`, `8f9d9bb`), 3 (précisions de F2 approuvées), 3 bis (ADR 0019 accepté). Restent, dans l'ordre :

1. **Rang 1 (#233)** : première action, soumettre au mainteneur le tableau avant / après du commentaire 7466279886 (visa, P453), après un audit léger des patchs de ce commentaire. Après visa : appliquer `code:` et `tests:` sur la tête (relatifs à `eb47854` ; application sur `8f35bcc` supposée sans conflit, à vérifier), batteries, deux commits poussés ensemble (le commit `code:` seul fait échouer un test unitaire, mesuré).
2. **Rang 4 (#235)** : appliquer les patchs audités du commentaire 7466164791 (relatifs à `77f2bd3`), relancer les batteries, commiter, pousser.
3. **Rang 6 (#237)** : visa de `monnaie` sur les valeurs de C62 et BC2, puis `coder` (point A, Q7), commit `docs:` des fiches (exception P242 accordée), `code:` des motifs (commentaire 7466174714).
4. **Rang 5** : essai F2 dans `tests/invariants`, après les rangs 1 et 4 ; verdict au visa du mainteneur.
5. Rangs 7 à 10 : mesures « après », `docwriter` (un passage, un `docs:` par issue ; correction prospective de F2 et règle de #180 dans `tab:criteres-j3` ; phrase l. 3646 renvoyant à #248), revue finale complète et `/code-review`, consignation d'`architect`, handoff de fin de branche.

## 2. En cours, et pourquoi

- **Rien n'est commité pour #233 ni pour le rang 4** : #233 attend un visa (P453), le rang 4 a été arrêté par la demande de handoff. Leurs patchs complets sont dans les commentaires 7466279886 et 7466164791 de la PR #249 : le conteneur et ses worktrees disparaîtront avec la session.
- **Mineurs reportés à la revue finale** (mesuré, audits légers) : A-1, docstring du champ `graine` (`etat/schema.py`, dans le patch du rang 4) : « lue par `scenarios.perturbation` seule », alors que l'ordonnanceur la reporte (`ordonnanceur.py:981`) ; B-1, `tests/invariants/test_zero.py` (`complement`) : une non-tenue due à une valeur manquante publie `0.0` dans le tuple, sans cause. Le circuit n'autorisait qu'une reprise par issue.
- **#233, points hors périmètre signalés par `coder`** (mesuré) : `_cadre` de `outils/maquette_conjointe.py` (l. 311, identique au bit tant que `BASE.g_N = 0`) et `hausse_W` d'`outils/etat_stationnaire.py` (l. 1064) gardent l'ancienne forme ; la nouvelle signature de `rho_IN` et `rho_K` contredit l'ADR 0015, point 13, sous-point 2.
- **Erreur de la session corrigée dans les règles** : le handoff précédent (`9d1283b`) a été écrit alors qu'un `coder` tournait encore en arrière-plan. `CLAUDE.md` (`06e84ce`, `3fe5a13`) et `docs/agents/handoff.md` (`3e20896`, `8f35bcc`) disent désormais : aucune tâche en arrière-plan pendant la rédaction ; aucune question ni visa au mainteneur entre « rédige le handoff » et son commit ; le handoff clôt la session.
- **Coût** (mesuré) : trois batteries d'invariants en parallèle sur quatre cœurs prennent environ 8 min 30 chacune.

## 3. En attente du mainteneur

Décisions de séance du 06/12/2026, **non encore consignées dans la feuille de route** (à numéroter P489 et suivantes par `architect`) ; publiées dans la PR #249, sauf les deux dernières :

- Q1 à Q9 du plan (commentaire 7465119933), issue #250 créée ;
- règle de #180, Q-a à Q-d, et #233 Q1 = oui (commentaire 7465275181), issue #251 créée ;
- critère F2 (J3) : option (a) (clause « 𝒩_12 < 𝒩_11 » retirée par correction prospective), précisions (i) à (iii), comparateur Q-F2-5, amendements A1 à A5 ; ADR 0019 accepté avec W1 à W9 ; issue #252 créée (commentaire 7465471117) ;
- #237 : liste de l'issue seule, Q3 et Q4 « republier », exception P242 accordée (commentaire 7466156770) ;
- **#233, Q2 révisée** : question « Revenir sur Q2 ? », réponse « Aligner rho_K et rho_IN : ils reçoivent g_pr et g_N au lieu de g, leurs appelants dans outils/ et tests/ sont adaptés ; le résolveur redevient cohérent au bit ; nouvelle mesure du tableau » ;
- **règles du handoff** : « lorsque le handoff est rédigé, il faut arrêter les travaux, la session s'arrête là » ; « de “rédige le handoff” à la rédaction, le mainteneur n'intervient pas, aucun visa : tout visa est reporté à la session suivante, dans le handoff » (appliquées par `06e84ce`, `3e20896`, `3fe5a13`, `8f35bcc` ; annotation de l'ADR 0018 par `architect` à décider).

Attentes : **visa du tableau avant / après de #233** (commentaire 7466279886) ; questions de `coder` sur #233 (annotation de l'ADR 0015 ; issue pour `_cadre` et `hausse_W`) ; visa de `monnaie` sur les valeurs de #237 ; plus tard, visa du verdict de F2.

## 4. Renvois

- PR #249 : corps (périmètre, lignes d'escalade), commentaires cités ci-dessus ; règle de #180 (7465255660) ; précisions de F2 et avis de `monnaie` (7465383866).
- Feuille de route § 1 (plan, critères d'acceptation, conditions d'arrêt) : `eb47854`. ADR 0018 (handoff), ADR 0019 (perturbation) : `docs/adr/`. Étapes du handoff : `docs/agents/handoff.md`.
- Commits de la branche : `git log --oneline origin/main..HEAD`. Issues créées : #250, #251, #252.

## 5. Skills, agents et workflows suggérés

- `audit` (léger) sur les patchs de #233, puis visa du mainteneur ; `macro` en conformité.
- `monnaie` (routine) : visa des valeurs de C62 et BC2 de #237 ; `coder` puis `audit` pour Q7 et les motifs.
- `coder`, puis `audit`, puis `macro` avec `monnaie` consulté : essai F2 (rang 5).
- `architect` : consignation (P489 et suivantes), annotations des ADR 0015, 0016 et 0018 et de `CONTEXT.md`.
- En fin de branche : `docwriter` une fois, `audit` (revue finale), `/code-review`.

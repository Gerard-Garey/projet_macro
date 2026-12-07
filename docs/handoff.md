# Handoff — claude/j3-f1c-attraction (7 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `7cfbd54`, égale à `origin/claude/j3-f1c-attraction`, arbre propre, aucune tâche en arrière-plan.
>
> Batteries, mesurées à `7cfbd54` :
> - **unitaires** : 2 565 passed, 2 skipped, 2 xfailed ;
> - **invariants** : 1 042 passed, 3 skipped, 6 xfailed, en 642,66 s ;
> - **concordance** : « Aucun écart » ;
> - **matrices** : « Aucun écart ».
>
> CI : `661f632` verte (quatre jobs). À `7cfbd54`, à la rédaction : compilation, concordance et contrôles verts, job « Tests » en cours. Fable : 1 sur 3.

## 1. Suite prévue

La ligne 15 ter est terminée : rangs 0 à 10 faits (feuille de route § 1, à `7cfbd54`). Après ce commit, la session procède à la sortie du brouillon (`docs/agents/handoff.md`, « Sortir du brouillon », étapes 3 à 5) :

1. `bash .claude/outils/controle_handoff.sh origin/claude/j3-f1c-attraction` au statut 0 ;
2. case « Handoff à jour » cochée dans la PR #249, avec la sortie du script ;
3. CI verte sur le commit du handoff ;
4. sortie du brouillon.

Ensuite :

- **Mainteneur** : fusion de la PR #249, en commit de fusion.
- **Session suivante** : vérifier que #233, #180, #235 et #237 sont fermées, et elles seules. Puis demander à `architect` le point d'étape d'après fusion et la branche suivante (feuille de route § 2).

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Rang 9, revue finale complète (règle 10) :

- **`audit`, revue finale sur `7810d22`** : conforme avec réserves. Les six mineurs connus sont confirmés, et un constat s'y ajoute (docstring de la perturbation, zéro négatif).
- **Corrections** :
  - `e4cee5e` : docstrings de la graine et de la perturbation (#235) ;
  - `761dfc3` : maquette, l. 1758, selon P512 (#237) ;
  - `661f632` : tests, valeur manquante publiée dans la non-tenue et libellés de F2 (#180, #235).
- **Audit léger du diff de ces corrections** : conforme. Son mineur 1 (assertion du marqueur dans `test_trajectoire_arretee_jugee_sans_lever`) est corrigé dans `661f632` ; l'assertion échoue quand le marqueur est retiré (mesuré par mutation). Son mineur 2, un test unitaire de `commit_publie` par doublure de `subprocess.run`, est **écarté** comme facultatif.
- **`/code-review`** (effort medium, `main...HEAD`) : quatre constats de niveau nit, aucun ne demande de correction sur la branche :
  - composition de `_cadre` et de `gam_lu` dans `outils/maquette_conjointe.py` : objet de #253 ;
  - handoff qui n'était plus le dernier commit : réglé par le présent commit ;
  - commit `0e5f1ff`, `code:` qui touche `tests/` : l'exception est déclarée dans son message, l. 9 ;
  - annotation de l'ADR 0015 : faite par `7cfbd54`.

Écarts d'agents à leur consigne, constatés sans effet sur le dépôt :

- `coder` a fait un aller-retour `git stash` / `git stash pop`, que sa consigne interdisait. Contrôle : liste de stash vide, tête inchangée (`7810d22`).
- `architect` a écrit une partie de la feuille de route par un script lancé depuis `Bash`, alors que sa fiche réserve `Bash` à l'observation.

## 3. En attente du mainteneur

- **Commentaire à porter sur #194** : rattachement d'`AmplitudeHorsDomaine` et de `PerturbationRefusee` à `RefusDuScenario`. Il est prescrit par l'ADR 0019 (W9) et figure en point ouvert de la feuille de route § 4. Il n'est pas posté : il attend l'accord du mainteneur.
- **Placement de #252, #253 et #254** dans le relevé du § 3 de la feuille de route : proposition d'`architect`, à confirmer.

Les décisions de séance du 07/12/2026 sont consignées (P512, P513) : aucune n'est hors de la feuille de route.

## 4. Renvois

- **PR #249** : corps (périmètre, escalades) et commentaires 7474117065, 7476251122 et 7477614550.
- **Commits de cette session** : `git log --oneline 7810d22..7cfbd54`.
- **Consignation** (`7cfbd54`) :
  - P489 à P513, feuille de route § 4 ;
  - annotations des ADR 0015 (point 14.2), 0016 et 0018 ;
  - trois entrées de `CONTEXT.md`.
- **Issue #253** : complément sur le libellé de Γ̄ (P513), commentaire 7479026597.
- **Avis de `macro` sur #237, partie C** : choix 1 conforme ; choix 2 corrigé par `761dfc3`. L'avis est résumé dans le message de `761dfc3` et dans la feuille de route § 4.

## 5. Skills, agents et workflows suggérés

- Après la fusion : `architect`, pour le point d'étape et la fiche de la branche suivante.
- `coder` puis `audit` pour #253 quand elle sera planifiée ; `macro` en est l'expert pilote.

# Handoff — claude/j3-g2a3-suites-du-script-et-empreintes (21 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `7bc99c2` (dernier commit avant celui-ci), égale à `origin/claude/j3-g2a3-suites-du-script-et-empreintes`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », lancées par la session à `7bc99c2` :
> - unitaires : 2 778 passed, 2 skipped, 3 xfailed ;
> - invariants : 1 064 passed, 3 skipped, 5 xfailed ;
> - concordance et matrices : « Aucun écart. ».
>
> CI : quatre contrôles verts à `66a41cc` ; à `7bc99c2`, trois verts et « Tests » en cours au moment de la rédaction. Celle du commit du présent handoff fait foi.
>
> Fable : 0 sur 3.

## 1. Suite prévue

Les rangs 0 à 7 de la ligne 16 quinquies sont faits, et le rang 8 l'est jusqu'au présent handoff (plan : `docs/feuille-de-route.md` § 1 ; détail : corps de la PR #282). Restent, dans l'ordre (`docs/agents/handoff.md`, « Sortir du brouillon ») :
1. `git fetch origin claude/j3-g2a3-suites-du-script-et-empreintes`, puis `bash .claude/outils/controle_handoff.sh origin/claude/j3-g2a3-suites-du-script-et-empreintes` au statut 0. Cocher la case « Handoff à jour » de la PR et y citer la sortie du script ;
2. CI verte sur le commit du handoff ;
3. sortie du brouillon de la PR #282, puis fusion par le mainteneur (commit de fusion) ;
4. après la fusion : vérifier que #204, #205, #206, #253 et #277 sont fermées, et elles seules. Au point d'étape suivant (`architect`) : consigner la fusion et rattacher #283, #284 et #285.

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Faits qui ne sont écrits nulle part ailleurs :
- **Empreinte brute de `outils/mesures_longues.py`** : `3f854ec3…` est reproduite dans le conteneur de cette session, avant comme après le rang 5 (`coder`, `docwriter`). Le handoff précédent signalait `09dbf346…` dans un autre conteneur. Supposé, non vérifié : la normalisée `781f5b0b…` absorbe cet écart entre conteneurs.
- **Copies `git archive` hors dépôt** : `tests/unitaires/test_empreintes_des_bancs.py` y donne 4 failed et 17 errors, ce fichier exigeant un dépôt git et un venv propre à chaque copie (`coder`, `audit`). Dans le dépôt, tout passe. C'est un artefact de montage, pas un défaut.
- **Agents de fond à 40 tours** : `monnaie` et `macro` ont atteint leur limite au rang 6, en validant le diff de la spécification. Une relance par message a suffi pour obtenir leur rapport.

## 3. En attente du mainteneur

- Fusion de la PR #282 une fois sortie du brouillon (rubrique 1).
- Rien d'autre : toutes les décisions de la session sont consignées (P619 à P623).

## 4. Renvois

- **PR #282** : corps, sections des rangs 1 à 7, tableaux avant / après, visas, lignes d'escalade, contrôles.
- **Feuille de route** : § 1 (fiche de la ligne 16 quinquies) ; § 4 (P619 à P623, points ouverts après P623) ; historique, partie N (compléments des rangs 7 et 8).
- **Commits de la session** (`git log --oneline a5d9a24..7bc99c2`) :
  - P619 : `d668a05` ;
  - rang 5 (#277) : `00a60a0`, `12b1f3a` ;
  - rang 6 : `fe3ea8a` (#204), `8ca249a` (#205), `7a25e4d` (#206), `79ed35c` (#253), `71b4b4e` (#277) ;
  - P620 à P622, ADR 0008 : `9998c38` ;
  - rang 7 : `45d42b4`, `e3ae33d` (#206), `fa1d77d` (#253), `66a41cc` (#277) ;
  - rang 8 et P623 : `7bc99c2`.
- **Issues créées** : #284, #285 (P623).
- **Réserves laissées en l'état sur avis de `macro`** : `docs/feuille-de-route.md`, points ouverts après P623.
- **Handoff précédent** : `a5d9a24`.

## 5. Skills, agents et workflows suggérés

- Après la fusion : `architect`, pour le point d'étape et la ligne suivante (J3-g1 ou J3-g2b, selon P609), et pour rattacher #283, #284 et #285.
- `macro` : décider s'il faut une issue de notation (G_r au lieu de (1 + g)^{1/n_a}, spécification l. 1110), comme il l'a proposé au rang 6.

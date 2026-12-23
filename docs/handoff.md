# Handoff — claude/j3-g2b1-maquette-oracles (23 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `66292fc` (dernier commit avant celui-ci), arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes » :
> - unitaires, sur `66292fc` : 2 941 passed, 2 skipped, 3 xfailed ;
> - concordance et matrices, sur `66292fc` : « Aucun écart. » ;
> - invariants : non relancés localement sur `66292fc` ; 1 074 passed, 3 skipped, 5 xfailed par `audit` à `ee2240d`, verts en CI sur `66292fc`.
>
> CI de `66292fc` : quatre contrôles verts. Fable : 1 sur 3.

## 1. Suite prévue

La ligne 18 est terminée, rangs 0 à 9 (`docs/feuille-de-route.md` § 1). La PR #290 attend la fusion par le mainteneur (commit de fusion).

**Première action après la fusion** : contrôler que #189, #280, #284, #285 et #287 sont fermées, et aucune autre. Puis point d'étape d'`architect`, qui établit le plan de la ligne 18 bis, J3-g2b2 « budget et références » (feuille de route § 2). La revue de version 1 vient après elle, sur commande du mainteneur.

## 2. En cours, et pourquoi

Rien n'est engagé.

Faits utiles à la suite :
- **Durée de la maquette** : 11 à 18 s sur la machine de session chargée, pour `DUREE_MAX` = 10 s, jugée en CI seulement, où « Tests » est vert. La marge en CI n'a pas été relevée.
- **CI, « Compilation de la spécification »** : une exécution sur `ee2240d` a été annulée à la limite de 20 min, passée tout entière à installer TeX Live ; les suivantes sont vertes. Si le cas se reproduit, relancer le travail : le texte n'est pas en cause.
- **Commits intermédiaires du rang 7** : la batterie unitaire échoue à `9d0705a` et à `18e2596`, comme prévu par le plan ; à savoir pour un `git bisect`.
- **Constat d'`audit` non repris, facultatif** (n1) : `test_instabilite_18_seuil_disparu_sans_objet` ne contrôle pas l'intervalle cité dans la cause d'un seuil disparu.
- **Question d'`audit` à `macro`, sans réponse et non bloquante** : prévoir une catégorie « faux positif » dans la liste `ORACLES_INDEPENDANTS`, ou attendre le premier cas.

## 3. En attente du mainteneur

- **Fusion de la PR #290.**
- **Pour information** : trois précisions touchent des mots de P617, sans changer ni valeur, ni verdict, ni motif de M28 (corps de la PR ; feuille de route § 4, sous P638).
- **Avant la ligne 18 bis** : marge m_CT = 0,60, à confirmer ou à réviser avant l'essai de G1.
- **Avant la revue de version 1** : textes de Laurence Ball (#264), à transmettre hors du dépôt public ; effort d'`app-review`, à l'appel ou dans sa fiche ; seuils et portée des revues de version.
- **Branche `claude/bold-maxwell-ptoa7q`** à supprimer sur GitHub (HTTP 403 pour la session) ; son seul commit propre, `8404907`, est sur la branche de travail.

Détail de ces points : feuille de route § 4, « Points ouverts ». Aucune issue proposée, aucune décision non consignée.

## 4. Renvois

- **PR #290** : résultats modifiés, revue finale, escalades.
- **Commits de la session** : `git log --oneline 44867a0..66292fc`.
- **Décisions** : P633 à P638, M39 (feuille de route § 4 et § 9) ; ADR 0020.
- **Handoff précédent** : `44867a0`.

## 5. Skills, agents et workflows suggérés

- `architect-approfondi` : point d'étape après fusion et plan de la ligne 18 bis (passage proche de la fin de J3).
- `macro` : critères de G1 et H1, dont l'articulation avec #179.

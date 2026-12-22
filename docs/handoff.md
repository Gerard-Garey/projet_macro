# Handoff — claude/j3-g1a-chemin-chaud (22 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `c8495cf` (dernier commit avant celui-ci), égale à `origin/claude/j3-g1a-chemin-chaud`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes » :
> - unitaires et invariants, lancés par la session à `6160fa7` : 2 846 passed, 2 skipped, 3 xfailed ; 1 072 passed, 3 skipped, 5 xfailed. Non relancés en entier depuis : les commits suivants (`9dec607`, `c4139af`, `c8495cf`) ne changent que des coupures de ligne d'une docstring et la documentation ;
> - concordance et matrices, à `c8495cf` : « Aucun écart. ».
>
> CI : quatre contrôles verts à `6160fa7` ; en cours à `c4139af` et `c8495cf` au moment de la rédaction. Celle du commit du présent handoff fait foi.
>
> Fable : 0 sur 3.

## 1. Suite prévue

Les rangs 0 à 7 de la ligne 17 sont faits, et le rang 8 l'est jusqu'au présent handoff (`docs/feuille-de-route.md` § 1). Restent, dans l'ordre (`docs/agents/handoff.md`, « Sortir du brouillon ») :
1. `bash .claude/outils/controle_handoff.sh origin/claude/j3-g1a-chemin-chaud` au statut 0, case de la PR cochée avec la sortie. Le script refuse un clone superficiel : `git fetch --unshallow origin` d'abord ;
2. CI verte sur le commit du handoff ;
3. sortie du brouillon de la PR #286, puis fusion par le mainteneur (commit de fusion) ;
4. après la fusion : vérifier que #156, #159, #160 et #161 sont fermées, et elles seules. Puis point d'étape d'`architect` : consigner la fusion, rattacher #287, et établir le plan de la ligne 17 bis, J3-g1b (#110, #228, #220, #250, #229 ; P624).

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Faits utiles à la suite :
- **Marge de la CI sur AMD EPYC 7763** (tableau : PR #286 et feuille de route § 1). Le noyau seul y est à moins de 0,021 ms de son seuil de 0,5 ms par pas, avant comme après la branche, et le job « Tests » a duré 15 min 00 s à `6160fa7`, pour une condition d'arrêt « au-delà de 15 min à deux mesures ». Si la CI échoue sur `test_cout_du_noyau_seul`, lire d'abord « Model name » dans le journal du job. Le relevé de la session ne porte que sur des exécutions réussies.
- **Une seule mesure de durée après le code sur ce processeur** : l'allongement éventuel dû aux 76 tests ajoutés n'est pas établi.
- **Durée des batteries** : un processus `pytest` par fichier, quatre à la fois, sur un `git worktree` séparé avec son propre environnement `uv` : 7 min 46 s mesurées, contre environ 17 min 30 s en série dans le même conteneur (5 min 11 s et 12 min 25 s). Les totaux par fichier couvrent toute la collecte. La méthode est sans fichier dans le dépôt.
- **Comparer la linéarisation** sur sa SHA-256 normalisée (`c85a8097…`) : la sortie brute contient des durées.

## 3. En attente du mainteneur

- Fusion de la PR #286 une fois sortie du brouillon (rubrique 1).
- Aucune autre décision en attente : celles de la session sont consignées (P624 à P629).

## 4. Renvois

- **PR #286** : corps (mesures, refus avancés, coûts, escalades, contrôles) ; bilan des agents en commentaire.
- **Feuille de route** : § 1 (fiche de la ligne 17) ; § 2 (ligne 17 bis) ; § 4 (P624 à P629, points ouverts) ; historique, partie O.
- **ADR 0014**, annotation du 22/12/2026. L'annotation de l'ADR 0017 (#229, P615) est à écrire au rang 0 de J3-g1b.
- **Commits** : `git log --oneline 6a04047..c8495cf`.
- **Issues** : #287 créée ; #284 commentée (effet sur le banc « essai pur ») ; corps de #229 corrigé (P615).
- **Handoff précédent** : `1c8e835`.

## 5. Skills, agents et workflows suggérés

- Après la fusion : `architect-approfondi`, pour le point d'étape et le plan de J3-g1b, avec les mesures de CI ci-dessus pour #110 et #228.
- `macro`, pilote de #229 ; `coder`, puis `audit`, pour #220 et #250.

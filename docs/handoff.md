# Handoff — claude/j3-g2b2-budget-references (23 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `08817b6` (dernier commit avant celui-ci), arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », sur `08817b6` : non relancées localement ; en CI, dix exécutions identiques, unitaires 3 072 passed, 1 skipped, 3 xfailed ; invariants 1 074 passed, 5 xfailed ; concordance et matrices vertes.
>
> CI de `08817b6` (PR) : quatre contrôles verts, « Compilation de la spécification » après une relance (rubrique 2). Fable : 0 sur 3.

## 1. Suite prévue

Ligne 18 bis, PR brouillon #294 : rangs 0 à 5 faits, **rang 6 à ouvrir** (`docs/feuille-de-route.md`, § 1).

**Première action** : soumettre au mainteneur les visas de la rubrique 3, avec le tableau de la PR (« Campagne de dix exécutions »). Le plan demande avant cela à `macro-approfondi` de rédiger les verdicts : l'outil n'en rend pas pour G1 et ne tranche pas pour le mainteneur.

**Après visa**, dans cet ordre :
1. la session écrit la référence depuis le journal de la première exécution, seule source admise :

   ```bash
   gh api repos/Gerard-Garey/projet_macro/actions/jobs/158887490735/logs > <dossier>/run_51420477167.txt
   uv run python outils/regenerer_references.py --ecrire-reference <dossier>/run_51420477167.txt
   ```

   Empreintes attendues : document `959aca89…`, script `966a6e45…`. Les journaux ne sont que sur GitHub, qui les efface après un délai (non vérifié) : ne pas tarder ;
2. `coder` → `audit` : test d'invariants qui compare le moteur aux références, contrôle bloquant de #179 en CI contre le texte versionné (`--extraire` le tire du journal), empreintes des bancs remises à jour (#293, « À faire », point 5) ;
3. rang 7, `docwriter` ; surfaces réunies au § 1 de la feuille de route.

## 2. En cours, et pourquoi

Rien n'est engagé, aucun travail non commité. Faits qui ne sont écrits nulle part ailleurs :

- **La campagne n'est pas consignée dans la feuille de route**, qui la dit « à lancer » : à faire par `architect` avec les verdicts. La tête fait 58 377 octets pour 60 ko ; il faudra d'abord sortir du texte vers l'historique.
- **À dire dans les verdicts** :
  - le rapport maximum / minimum du socle complet, 1,65, dépasse 1,60 : le critère G1 demande un constat ;
  - aucun AMD EPYC 7763, le processeur le plus lent connu, n'a été tiré. Hors campagne, sur la CI de la PR au même commit, il a donné CT = 0,5660 ms, noyau seul 0,4919 ms, job « Tests » 14 min 20 s ;
  - l'identité de la sortie du script (#179) n'est établie que pour les processeurs et l'image tirés.
- **Installation de TeX Live figée** jusqu'à la limite de 20 min, trois fois le 23/12 au soir : CI de la PR sur `08817b6` (relancée une fois, verte) et exécutions 51422889895 et 51434137081. La compilation n'avait pas commencé ; le texte n'est pas en cause.
- **Retouches facultatives signalées par `audit`, non reprises** :
  - `outils/regenerer_references.py` : `metadonnees_du_calcul()` est hors du bloc protégé de `publier`, et une sortie de script vide avec le code 0 serait jugée favorable ;
  - le nombre de 5 répétitions est écrit à deux endroits, `NB_REPETITIONS` (`outils/releve_cout_ci.py`) et `REPETITIONS_DU_COUT` (`tests/invariants/test_budget.py`), sans test qui les lie.
- **`CLAUDE.md`** ne dit pas encore que la CI contrôle les mots-clés de fermeture (#216). Phrase proposée, à la fin de la règle, en commit `claude:` : « La CI le contrôle sur les PR, titre compris (`outils/mots_cles_de_fermeture.py`). »

## 3. En attente du mainteneur

**Visas du rang 6** (mesures dans la PR) :
- **G1, budget** : 0,4695 ms au plus lent, soit 0,7512 ms avec la marge, pour 4,3333 ms permis. Critère respecté d'après les mesures ;
- **H1, références** : les 4 665 valeurs sont identiques dans les dix exécutions. L'outil rend « tenu » ;
- **#179** : une seule empreinte, code 0. L'outil rend « favorable », ce qui ouvre le contrôle bloquant prévu ;
- **enregistrement des premières références** dans `tests/references/`.

**Avant le rang 7** : statut de l'encadré des critères de J3 (#254). `architect` recommande de le déclarer en vigueur en fin de branche, en nommant les lignes non tenues (#80, #272) et sans dire que J3 est passé ; l'autre option est d'attendre la clôture de la revue de version 1.

**Issue proposée, non créée** — « CI : l'installation de TeX Live se fige jusqu'à la limite de 20 min », libellés `enhancement`, `needs-triage`. Objet : les trois cas ci-dessus et celui du handoff précédent. À étudier : délai propre à l'étape avec une nouvelle tentative, ou cache des paquets. La cause du blocage n'est pas établie.

**Avant la revue de version 1** : textes de Laurence Ball (#264), hors du dépôt public ; effort d'`app-review` ; seuils des revues de version ; branche `claude/bold-maxwell-ptoa7q` à supprimer sur GitHub.

Toutes les décisions prises en séance sont consignées (P639 à P646).

## 4. Renvois

- **PR #294** : décisions, campagne, escalades. Critères écrits avant l'essai : commentaires 8003384654 (`macro`), 8003385235 (`monnaie`), 8004243129 (précisions).
- **Commits de la session** : `git log --oneline 8941bd3..08817b6`.
- **Issues** : #292 (G1) et #293 (H1), créées le 23/12 ; #179, #216, #254.
- **Feuille de route** : § 1 (plan, règle de la campagne, surface du rang 7), § 4 (P639 à P646) ; ADR 0019, points 28.2 et 30 annotés.
- **Handoff précédent** : `2b8535a`.

## 5. Skills, agents et workflows suggérés

- `macro-approfondi` : verdicts de G1, H1 et #179, avant le visa.
- `coder` → `audit` : test de comparaison et contrôle de #179, après le visa.
- `architect` : consignation de la campagne et des verdicts ; au rang 9, ADR 0003 et `CONTEXT.md` (« Pays-semaine »).
- `docwriter`, puis `macro` et `monnaie` : rang 7 ; skill `compiler-doc` pour le PDF.

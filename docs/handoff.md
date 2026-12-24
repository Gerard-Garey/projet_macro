# Handoff — claude/revue-version-1 (24 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `ec6a587` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries vertes sur l'arbre du lot CI, avant les dernières retouches de `test_batteries.py`, du README et de `ci.yml` ; ces retouches sont couvertes par la CI, verte sur `642ebc8` (quatre contrôles requis et le travail d'empreintes). `ec6a587` ne modifie ensuite que `docs/revue-de-version.md` ; sa CI est à relever. Fable : 0 sur 3 hors relecture de fond ; douze consultations de relecture de fond sur Fable, hors plafond (P658).

## 1. Suite prévue

Revue de version 1, **étape 7 : audit de tout le code** (`docs/agents/revue-de-version.md`). La première séance est close, et les corrections de l'étape 6 sont poussées.

**Première action** : noter la tête auditée dans la rubrique 5 de `docs/revue-de-version.md`, refaire l'export de l'étape 1 (perdu avec le conteneur), puis lancer `audit` en effort `xhigh`, sur Opus, jamais Fable, découpé par module, avec une consultation sur les interfaces entre modules.

Ensuite :
- étape 8 : seconde séance ; le seuil part de cinq défauts nouveaux ;
- étape 9 : corrections, `docwriter`, experts, `architect`, revue finale, retrait de `docs/revue-de-version.md`, handoff, sortie du brouillon.

## 2. En cours, et pourquoi

**Points à confier à `audit`**
- Les décisions qui relèvent de lui et le volet code de celles notées « `audit` : étape 7 » (rubrique 2 du fichier de revue).
- #301 : balayer toutes les valeurs de la spécification tirées de sorties de tests.
- Le test de cohérence du chômage avec l'emploi recommandé par l'ADR 0013, H1.7 (non trouvé, sans preuve d'absence).
- Les corrections de règles (`CLAUDE.md`, `.claude`), et les reprises de #299 et #310, dont le diff final n'a été relu que par la session.
- Demander d'écrire les fichiers de sortie tôt : deux relecteurs ont déjà atteint 80 tours sans rapport.

**Ce qui attend l'étape 9**
- Spécification : #300 à #303, #305 à #308, #296, la partie texte de #297, #299, #310 et #316. Partir des surfaces d'impact des commits et de la rubrique 6 du fichier de revue (phrases de `macro`, mise à jour de #310). **Recopier ce qui en sert encore avant de retirer le fichier.**
- PDF : un seul commit, avec le dernier commit du `.tex` (#314).
- ADR à annoter : 0003 (image épinglée, tests répartis, empreintes), 0004 (points 2 et 4), 0012 et 0014 (condition de réouverture rencontrée par les trois dépassements du noyau : rendre le test non bloquant ne la lève pas), 0017 (sondes), 0020 (#315). Aussi m-9 et m-10.
- Fiche `finances_publiques` : motif d'écart de l'option D (#299).
- #315 : relever le coût réel de la revue, puis filtrer l'inventaire suivant.

**Restes de #316, non faits**
- m-2 et m-59 : docstring de `test_budget.py` (0,5 + 8 × 0,48 = 4,34 ms, au-dessus de 4,333).
- m-27 : `CONTEXT.md`, norme de part salariale.
- m-39 : pages de Ball (1994), 155-182 ou 155-193 ; à vérifier à la source, sinon à joindre à #325.
- m-37 et les libellés « paiements bruts » sont passés dans #325 : ils changent une référence, donc demandent un visa.

**À savoir**
- Blocage de `git stash` : non vérifié. Dans une session neuve, contrôler qu'il vaut pour les sous-agents et laisse passer `git stash create`.
- « Outils longs » ne pourra être lancé sur GitHub qu'une fois son fichier dans `main`.
- Les tests se lancent plus vite en deux temps : `-n auto --dist loadfile -m "not budget"` (`worksteal` pour les unitaires), puis `-m budget`.

## 3. En attente du mainteneur

- **Aucune décision ne bloque l'étape 7.** La prochaine sera la seconde séance.
- **#14** : la liste de contournement du ruleset est à vérifier sur GitHub ; l'API ne la montre pas.
- **#264** : textes de L. Ball inaccessibles (HTTP 403 du serveur de NBER) ; à joindre à une session, hors du dépôt, pour lever la réserve.
- **Surveillance de la PR #298** : question posée dans une session antérieure, sans réponse.
- **Branches** `claude/bold-maxwell-ptoa7q` et `claude/peaceful-goodall-w7l75q` : à supprimer sur GitHub (contenu non vérifié).

**Décisions de séance non consignées dans la feuille de route** (24/12/2026, outil de questions). `architect` leur donne un numéro M-n à l'étape 9 :
- réponses à CV-1 à CV-42 et aux défauts mineurs : libellé choisi et suite dans les rubriques 3 et 4 de `docs/revue-de-version.md` ; texte complet de CV-1 à CV-4 dans le handoff `f0b46ee` ;
- une seule réponse s'écarte de la recommandation : CV-13, « Reporter au J4 » ;
- alerte des corrections retenues : « Continuer ici, deux à part (Recommandé) », soit #319 et #320 dans une branche séparée, avant le cadrage de la version 2.

Issues proposées non créées : aucune.

## 4. Renvois

- **PR #298** : périmètre, escalades et reprises.
- **Revue** : `docs/revue-de-version.md`.
- **Issues créées** : #299 à #316 sur cette branche, #317 à #325 pour plus tard.
- **Commits de la session** : `git log --oneline f0b46ee..ec6a587`.
- **Outils nouveaux** : `outils/plage_des_leviers.py`, `outils/sondes_publiees.py`, `outils/empreintes_publiees.py`.
- `docs/feuille-de-route.md`, § 1, s'arrête à l'étape 4 : à mettre à jour par `architect`, au plus tard à l'étape 9.

## 5. Skills, agents et workflows suggérés

- Étape 7 : `audit`, effort `xhigh`, Opus. Pas d'`app-review` (aucune interface).
- Étape 8 : session principale seule, outil de questions.
- Étape 9 : `coder` et `audit` par correction ; `docwriter` avec la skill `compiler-doc`, puis `macro`, `monnaie` et `jeu` ; `architect` ; `/code-review`.

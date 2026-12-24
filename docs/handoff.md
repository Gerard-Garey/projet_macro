# Handoff — claude/revue-version-1 (24 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `8a7282b` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan. `src/`, `tests/` et `outils/` sont inchangés depuis la tête auditée `a170cbe`.
>
> Batteries complètes vertes (résultats en rubrique 5 de `docs/revue-de-version.md`) ; tests de coût passés, leurs seuils n'étant contrôlés que par la CI. CI de `8a7282b` verte : quatre contrôles requis et travail des empreintes. Fable : 0 sur 3 hors relecture de fond.

## 1. Suite prévue

Revue de version 1, **étape 8 : seconde séance** (`docs/agents/revue-de-version.md`). L'étape 7 est faite : neuf consultations d'`audit`, toutes `complet`, et un avis de `macro` et de `monnaie`.

**Première action** : ouvrir la séance avec l'outil de questions, une question par constat, dans cet ordre :
1. CV-45, seul (importance haute : verdict publié) ;
2. CV-43, CV-44, CV-46 et CV-47 ;
3. CV-48, CV-49 et CV-50 ;
4. les défauts mineurs de l'étape 7, en une seule question.

Les fiches, avec preuves, solutions et avis, sont dans la rubrique 3 du fichier de revue ; les avis complets des experts, dans la rubrique 8.

Ensuite, étape 9 : corrections, `docwriter`, experts, `architect`, revue finale depuis `a170cbe`, retrait du fichier de revue, handoff, sortie du brouillon.

## 2. En cours, et pourquoi

**Recommandations de la session pour la séance** (non présentées au mainteneur)

| Constat | Recommandation |
|---|---|
| CV-43, état de départ | Corriger sur cette branche, avec les cinq conditions de `macro` (l'audit et `monnaie` n'en ont vu que trois) ; remplacer l'énoncé de #226 |
| CV-44, essais à vide | Corriger (solution 1) ; y joindre le défaut mineur 1 du lot 3 : quatre fautes posées ensemble dans les blocs laissent passer 4 063 tests |
| CV-45, critère 16 | « Tenu, non probant pour le délai de désactivation », ancien verdict gardé |
| CV-46, banc désaccordé | Corriger (solution 1), avant #318 |
| CV-47, ligne 17 | Solution 1 ; les deux experts s'accordent, mais elle amende M35 et l'ADR 0017 |
| CV-48, alertes de la CI | Solution 1 : travail des empreintes rouge, non requis, et lecture des annotations dans `docs/agents/handoff.md` |
| CV-49, liaison au texte | Solution (a), complétée par (b) |
| CV-50, désinflation | Corriger la phrase à l'étape 9, verser la mesure à #325 |

**À savoir pour la suite**
- Seuil : 8 défauts, les deux séances cumulées ; un plan de correction se propose au-delà de dix. Un reclassement en séance peut changer ce décompte.
- CV-43 : la sortie d'`outils/etat_stationnaire.py` ne reste identique à l'octet que si le script écarte à n_a = 4 la condition sur les dépôts des entreprises en phase 4, dite q1 (`macro`, question 1).
- CV-47 : deux tests du noyau fixent l'ancienne forme et sont à réécrire (`monnaie`, question 1).
- #301 : les 64 lignes à republier sont en rubrique 7. Cinq phrases y sont fausses, pas seulement périmées (l. 2235, 2591, 3712, 3716, et 3720 avec 4723).
- Phrases prêtes pour `docwriter` : rubriques 6 et 8. **Recopier ce qui en sert encore avant de retirer le fichier.**
- `mesures_longues.py --strict` et `ratio_de_sacrifice.py --grille --strict` n'ont pas été relancés en entier à l'étape 7.
- Blocage de `git stash` : d'après la lecture des motifs, `git stash create` passe et des formes comme `git -C . stash` échappent au refus ; les refus sont chargés dans un sous-agent. Aucune de ces commandes n'a été exécutée. Un appel Bash dont le texte cite la commande, sans la lancer, a été refusé, vraisemblablement par cette règle : écrire un tel texte avec l'outil d'édition.
- Test de cohérence du chômage (ADR 0013, H1.7) : il existe, `tests/invariants/test_travail.py:210`, mais il est faible (lot 4).
- « Outils longs » ne pourra être lancé sur GitHub qu'une fois son fichier dans `main`.

**Ce qui attend l'étape 9, inchangé**
- Spécification : #300 à #303, #305 à #308, #296, partie texte de #297, #299, #310 et #316.
- PDF : un seul commit, avec le dernier commit du `.tex` (#314).
- ADR à annoter : 0003 (image épinglée, tests répartis, empreintes), 0004 (points 2 et 4), 0012 et 0014 (condition de réouverture rencontrée par les trois dépassements du noyau : rendre le test non bloquant ne la lève pas), 0017 (sondes, et CV-47 s'il est retenu), 0020 (#315). Aussi m-9 et m-10.
- Fiche `finances_publiques` : motif d'écart de l'option D (#299).
- #315 : relever le coût réel de la revue (bilan du journal en commentaire de la PR), puis filtrer l'inventaire suivant.

**Restes de #316, non faits**
- m-2 et m-59 : docstring de `test_budget.py` (0,5 + 8 × 0,48 = 4,34 ms, au-dessus de 4,333).
- m-27 : `CONTEXT.md`, norme de part salariale.
- m-39 : pages de Ball (1994), 155-182 ou 155-193 ; à vérifier à la source, sinon à joindre à #325.
- m-37 et les libellés « paiements bruts » sont passés dans #325 : ils changent une référence, donc demandent un visa.

## 3. En attente du mainteneur

- **Seconde séance** : CV-43 à CV-50 et les défauts mineurs de l'étape 7. Rien n'est décidé.
- **Issues existantes à modifier, avec son accord** :
  - #226 : énoncé à remplacer ; deux textes proposés, celui de `macro` avec cinq conditions, celui de `monnaie` avec trois ;
  - #148 : l'étendre à L et L^CB négatifs dans un état chargé ;
  - #223 : y verser les mesures du taux directeur négatif, avec un simple renvoi dans #248 ;
  - #325 : y joindre la mesure du ratio de sacrifice selon la taille du choc.
- **#14** : la liste de contournement du ruleset est à vérifier sur GitHub ; l'API ne la montre pas.
- **#264** : textes de L. Ball inaccessibles (HTTP 403 du serveur de NBER) ; à joindre à une session, hors du dépôt, pour lever la réserve.
- **Surveillance de la PR #298** : question posée dans une session antérieure, sans réponse.
- **Branches** `claude/bold-maxwell-ptoa7q` et `claude/peaceful-goodall-w7l75q` : à supprimer sur GitHub (contenu et existence non vérifiés).

**Décisions de la première séance non consignées dans la feuille de route** (24/12/2026, outil de questions). `architect` leur donne un numéro M-n à l'étape 9 :
- réponses à CV-1 à CV-42 et aux défauts mineurs : libellé choisi et suite dans les rubriques 3 et 4 du fichier de revue ; texte complet de CV-1 à CV-4 dans le handoff `f0b46ee` ;
- une seule réponse s'écarte de la recommandation : CV-13, « Reporter au J4 » ;
- alerte des corrections retenues : « Continuer ici, deux à part (Recommandé) », soit #319 et #320 dans une branche séparée, avant le cadrage de la version 2.

Issues proposées non créées : aucune.

## 4. Renvois

- **PR #298** : périmètre, escalades et reprises. Son [commentaire du 24/12/2026](https://github.com/Gerard-Garey/projet_macro/pull/298#issuecomment-8047542077) porte le bilan du journal et six scripts d'essai (CV-43, CV-44, CV-47), non audités.
- **Revue** : `docs/revue-de-version.md`. Verdicts des 89 décisions en rubrique 2, défauts mineurs par lot en rubrique 4.
- **Commits de la session** : `git log --oneline a170cbe..8a7282b`.
- **Issues de la revue** : #299 à #316 sur cette branche, #317 à #325 pour plus tard.
- `docs/feuille-de-route.md`, § 1, s'arrête à l'étape 4 : à mettre à jour par `architect`, au plus tard à l'étape 9.

## 5. Skills, agents et workflows suggérés

- Étape 8 : session principale seule, outil de questions.
- Étape 9 : `coder` et `audit` par correction ; `docwriter` avec la skill `compiler-doc`, puis `macro`, `monnaie` et `jeu` ; `architect` ; `/code-review`.

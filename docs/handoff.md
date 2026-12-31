# Handoff — claude/premiere-tranche (31 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `6b00262` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries, passées sur le code des commits `10cbf23` à `126d3e2` juste avant leur commit : unitaires, 3 962 passés, 1 sauté, 9 échecs attendus ; invariants, 1 207 passés, 2 échecs attendus ; budget, 3 passés, 4 sautés (plateforme hors référence) ; concordance et matrices sans écart ; empreintes identiques à `4573c23`. CI de `6b00262` : cinq travaux verts, empreintes des bancs comprises ; seule annotation, la dépréciation connue de Node.js 20 (#332). Fable : 0 sur 3.

## 1. Suite prévue

Les rangs 0 à 5 du plan sont faits (feuille de route, § 1). Première action : **rang 6, démonstration au mainteneur**.

1. Lui montrer les deux rapports, puis poser les questions de la rubrique 3 :

   ```bash
   uv run python -m nations.interface
   uv run python -m nations.interface src/nations/interface/journaux/hausse_maintenue.txt
   ```

2. Consigner ses réponses (`architect`, à partir de P741) et noter les rangs 5 et 6 « fait » dans la feuille de route, qui ne le dit pas encore ; 884 octets de marge sous le plafond.
3. Rang 7, spécification (`docwriter`, une seule fois, un commit par issue, PDF avec le dernier). Rang 8, revue finale du diff entier. Rang 9, handoff et sortie du brouillon.

## 2. En cours, et pourquoi

Rien d'engagé. À savoir :

- **Dernières corrections du rapport non relues** : les quatre mineurs d'`audit` (sortie impossible à écrire, trois tests, extrait tronqué, lignes repliées) ont été corrigés et testés par `coder` après l'audit. La revue finale doit les couvrir. `jeu` n'a pas relu la phrase « Le rapport n'a pas pu être écrit : la sortie refuse l'écriture. »
- **Phrase du retrait, point soulevé par `audit`, pas encore jugé par `jeu`** : « rend, en un an, un tiers ou plus de l'effet obtenu sur les prix » est vrai rapporté au plus grand écart de prix, faux rapporté à l'effet au moment d'un retrait très précoce (au mois 4, l'écart de prix est plus grand un an après). Le message s'affiche pourtant dans ce cas.
- **Matière pour `docwriter`** :
  - surfaces d'impact dans les messages de commit de la branche ; BC1, `tab:leviers`, `tab:phases` et l'encadré du bloc 8 décrivent encore i_CB = i^règle « au socle » ;
  - deux passages du critère 15 déjà rédigés, et sept autres lignes à mettre à jour : commentaire 8259949852 de la PR ;
  - énoncé sur le taux neutre (`sec:banque_centrale-restitution`), deux retouches proposées par `jeu`, à relire par `monnaie` : commentaire 8260113548 de la PR, § 6 ;
  - grandeurs du rapport : sous-section et tableau reprenant `GRANDEURS` (`src/nations/observation/comparaison_appariee.py`), décomposition de la règle et effet à terme sur les prix en équations sans label, avec la réserve φ = 1 (avis de `monnaie`) ;
  - effacement d'un écart maintenu sous φ = 1 seulement (P719).
- **`CLAUDE.md`, « Architecture », ligne « Interface »** : `src/nations/interface/` existe désormais ; mise à jour non faite (domaine `claude:`).
- **Contenu du rapport** : la spécification de `jeu` (commentaire 8260113548) a été corrigée ensuite sur douze points ; le code et ses tests font foi.
- **Message de `2b91f7d` inexact** : il attribue au portage le passage de 924 à 931 séries, qui vient de la variable `ecart_taux` (`4573c23`). Corrigé dans l'ADR 0022.

## 3. En attente du mainteneur

**À la démonstration**

1. **Le rapport convient-il** : poursuivre, l'ajuster, ou revoir le levier (rang 6) ?
2. **Hausse retirée peu avant la fin** : aux mois 103 à 114, elle laisse au mois 120 une production à +0,95 % (écart au même pays sans décision), et le rebond se lit comme un gain. P724 n'avertit que si l'écart est encore en place. Traiter ce cas en branche 9 avec l'effet après la fin (avis de `jeu`), ou avertir dès cette tranche ?
3. **Grandeurs du rapport sans label `eq:observation-…`** : `monnaie` les admet ainsi, mais `CONVENTIONS.md`, § 2.1, a deux lectures. Avec des labels, #177 se traite avant, avec sa question ouverte.
4. **À lui dire devant le second rapport** : tenir le taux un point plus haut pendant 120 mois finit par relever la consommation cumulée de 0,20 %, alors que l'investissement cumulé perd 1,22 %. C'est la question ouverte de #89, non une erreur.
5. **Lecture de l'alerte des 3 points** (P728, P736), déjà signalée sans réponse : elle vise le niveau de l'écart, non la taille du saut.

**Plus tard** : branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663) ; autres points ouverts : feuille de route, § 2 et § 4.

Toutes les décisions de la séance sont consignées (P723 à P740).

## 4. Renvois

- **PR #344** (brouillon) : tableaux avant / après, visas, choix techniques, escalades.
- **Commits par rang** : 0 et 1, `dc330be` à `f5f7846` ; 2, `196645b` à `4e2f4d5` ; 3, `d2116ad` à `9ae0f7b` ; 4, `6adf17a` à `cf38727` ; 5, `10cbf23` à `6b00262`.
- **Décisions** : P723 à P740, feuille de route, § 4 ; `docs/regles.md`. Application au levier : ADR 0022, annotation d'ouverture du 31/12/2026.
- **Critère 15, tenu** : `docs/blocs/banque_centrale.md`, § 9.6 ; `uv run python outils/critere_15.py`. À rejouer après tout réglage qui change l'effet du taux (P740).
- **Critère D2 du portage** : « manqué » sur la seule variante écartée EM-R (P739).
- **Issues** : #155, #135 et #242 à fermer par la PR ; #56 avance et reste ouverte (P733) ; commentaires sur #155, #89 et #54.

## 5. Skills, agents et workflows suggérés

- `jeu` : phrase du retrait précoce et phrase de sortie impossible (rubrique 2), avant ou juste après la démonstration.
- `architect` : réponses de la démonstration, feuille de route.
- `docwriter`, puis `monnaie` et `jeu` : rang 7 ; skill `compiler-doc` pour le PDF.
- `audit`, `app-review`, `macro`, `monnaie`, `jeu` et `/code-review` : revue finale (règle 10).

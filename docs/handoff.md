# Handoff — claude/j3-g2b1-maquette-oracles (23 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `21294bc` (dernier commit avant celui-ci), arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », sur cette tête :
> - unitaires : 2 936 passed, 2 skipped, 3 xfailed ;
> - invariants : 1 074 passed, 3 skipped, 5 xfailed (`test_budget.py` lancé à part, critère de budget non contrôlé hors plateforme de référence) ;
> - concordance et matrices : « Aucun écart. »
>
> Banc d'empreintes : globale `11481a9f…`, comme attendu. CI de `21294bc` : quatre contrôles verts.
>
> Fable : 1 sur 3 (découpage du projet en versions, sur indication du mainteneur).

## 1. Suite prévue

Ligne 18, PR brouillon #290. Les rangs 0 à 6 sont faits ; restent les rangs 7 à 9 (`docs/feuille-de-route.md` § 1).

**Première action, rang 7** : passage unique de `docwriter`, puis raccordement des chiffres de l'instabilité 18. Le `docs:`, le `code:` et le `tests:` se poussent ensemble.
- **Texte de #280** : P617 amendée par P636 ; rédaction de `macro` dans la PR, commentaire 7982348515, partie 1, « Texte ». Précision ajoutée ensuite par `macro`, à verser telle quelle : « F a un rayon de 0,997904 dans la boucle de la fiche, à taux exogène et λ_ti de base, sur la branche où le dividende de la banque est versé, et de 0,997961 au socle. » « Deux fuites dont chacune suffit » reste, sans précision de branche (commentaire 7983971175).
- **Annotation d'`investissement.md` § 3.N** : dire pourquoi le seuil en ν_H est écarté (dette publique brute négative sous 0,754 an ; levier stable au-dessus, rayon ≤ 0,99887 sur [0,754 ; 1,1]).
- **Raccordement par `coder`** : liste dans la PR, commentaire 7984358824.
- **Surface d'impact des autres issues** :
  - #285 : `sec:banque_centrale-conditions`, motif « débordement » à ajouter ; « sans objet » vaut pour toute la section ;
  - #189 : `README.md`, option `--lignes` de la maquette ;
  - #280 : `README.md`, contre-épreuve (« publié, remesuré et écart pour chaque chiffre » ne vaut plus pour les lignes « socle »).
- **Contrôles** : visa de `macro`, relecture de `monnaie`.

**Ensuite** : rang 8, revue finale complète de `git diff main...HEAD`, `8404907` compris, et `/code-review` ; rang 9, consignation par `architect`, handoff de fin de branche, sortie du brouillon.

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Faits utiles à la suite :
- **Durée de la maquette** : 8,5 à 10,9 s sur la machine de session chargée, pour `DUREE_MAX` = 10 s, jugée en CI seulement. Le rang 7 ajoute environ 0,3 s de processeur (estimation de `coder`).
- **Repères de la maquette** : le rang 7 en fera changer une quinzaine, sans changement de valeur. À annoncer dans le tableau avant / après.
- **#284 compte trois commits au lieu de deux** : le contrôle permanent n'est vert qu'après l'alignement de `socle_partiel.py`.
- **Référence versée devenue ancienne** : `outils/empreintes_des_bancs_0ce870e.json` garde l'ancienne empreinte d'« essai pur » ; `--comparer` y rend le code 1 (rapporté par `coder`, non remesuré par la session). Ni test ni étape de CI trouvés qui le lisent. À traiter avec les premières références (ligne 18 bis), ou avant si `architect` le juge utile.
- **Question d'`audit` à `macro`, sans réponse et non bloquante** : prévoir une catégorie « faux positif » dans la liste `ORACLES_INDEPENDANTS`, ou attendre le premier cas.
- **Sortie du brouillon** : elle relance désormais la CI ; attendre ce second passage vert avant de rendre la main (`docs/agents/handoff.md`, étape 5).

## 3. En attente du mainteneur

- **Décision prise, à consigner par `architect`** (questionnaire de séance du 23/12/2026, #284) : « Contrôle permanent ». Un test échoue si l'ancienne écriture des facteurs revient dans `tests/`, hors d'une liste fermée de cas motivés. Elle remplace le « contrôle joué une seule fois » du plan approuvé ; la fiche de la ligne 18 écarte encore « une garde permanente du détecteur », à corriger. La même mise à jour consigne les rangs 2 à 6.
- **Lecture de la session, non contredite par le mainteneur** : son accord sur le plan couvre la correction des critères de #284, #285 et #287, et le changement d'empreinte d'« essai pur » (P634, P635).
- **Textes de Laurence Ball** (#264 : NBER, document de travail 4306, 1993 ; *Monetary Policy*, chapitre 5, 1994), à transmettre hors du dépôt public. Leur relecture précède la revue de version 1. nber.org répond 403 depuis les sessions.
- **Branche `claude/bold-maxwell-ptoa7q`** à supprimer sur GitHub : refusé à la session (HTTP 403). Son seul commit, `8404907`, est sur la branche de travail.
- **Plus tard** : marge m_CT = 0,60, avec le plan de la ligne 18 bis ; seuil de défauts et portée des revues de version (feuille de route § 4, points ouverts).

## 4. Renvois

- **PR #290** : corps (résultats modifiés, escalades) ; critères de `monnaie` (7982159641) et de `macro` (7982348515) ; corrections de critères de #285 (7983752413) et de #280 (7983971175) ; bilan des agents (7984359215).
- **Commits** : `git log --oneline 1ec782e..21294bc`.
- **Versions du projet** : M39, feuille de route § 9 ; ADR 0020 ; `docs/agents/revue-de-version.md`.
- **Décisions** : P633 à P637, feuille de route § 4.
- **Issues** : #291 créée ; corps de #280, #284, #285 et #287 corrigés.
- **Handoff précédent** : `e12d3b7`.

## 5. Skills, agents et workflows suggérés

- `docwriter`, puis la skill `compiler-doc` : rang 7.
- `coder`, puis `audit` : raccordement de #280, même rang.
- `audit` en revue finale complète et `/code-review` : rang 8.
- `architect` : consignation des rangs 2 à 8 et de la décision sur #284.

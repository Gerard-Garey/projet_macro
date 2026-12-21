# Handoff — claude/j3-g2a2-instabilites-et-maquette (21 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `6dc8085` (dernier commit avant celui-ci), égale à `origin/claude/j3-g2a2-instabilites-et-maquette`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes » :
> - unitaires : 2 700 passed, 2 skipped, 3 xfailed (session, à `6dc8085`) ;
> - invariants : 1 064 passed, 3 skipped, 5 xfailed (`audit`, revue finale à `17f473f` ; `git diff --stat 17f473f 6dc8085 -- tests/invariants src` est vide) ;
> - concordance et matrices : « Aucun écart. » (session, à `6dc8085`).
>
> CI : quatre contrôles verts à `17f473f` (job « Tests » 14 min 22 s) ; à `db48abf`, « Tests » annulé par le push suivant ; à `6dc8085`, « Tests » en cours au moment de la rédaction. Celle du commit du présent handoff fait foi (sortie du brouillon, étape 4).
>
> Fable : 0 sur 3.

## 1. Suite prévue

La branche est terminée : rangs 0 à 8 du plan de la ligne 16 quater faits (`docs/feuille-de-route.md`, § 1 ; corps de la PR #279).

Première action : vérifier la CI du commit du handoff et `bash .claude/outils/controle_handoff.sh origin/claude/j3-g2a2-instabilites-et-maquette` au statut 0 ; si la session qui a écrit ce handoff n'a pas sorti la PR #279 du brouillon, le faire (voir la PR). Ensuite :
- fusion par le mainteneur (commit de fusion) ;
- après la fusion, vérifier que #275, #192, #262, #278 et #207 sont fermées, et elles seules ;
- `architect` : point d'étape après fusion (y ajouter la ligne #280 au § 3 de la feuille de route, laissée faute de place, tête à 59 997 octets : condenser) et plan de la ligne suivante (J3-g2a3 indicative : #253, #204 option A de P602, #205, #206, #277 avec la règle R271 étendue de P603 ; ordre par rapport à J3-g1 à fixer).

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Faits qui ne sont écrits nulle part ailleurs :
- **Split de commits liés par un texte figé** : aux rangs 2 et 3, les assertions qui figent un décompte ou un texte de la maquette ont été mises dans le commit `code:` (précédent `f19fc9c`), l'état intermédiaire étant testé sur une copie de l'index (`git checkout-index -a --prefix=…`), pour que chaque commit soit vert.
- **Insertions dans une fiche citée par la maquette** : `outils/maquette_conjointe.py` publie des numéros de ligne de `docs/blocs/calibration.md` ; toute ligne ajoutée à cette fiche décale sa sortie (#189). Cela a valu le constat M1 de la revue finale (P607). La correction m4 a été faite sur la même ligne pour l'éviter : à reproduire.
- **Deux redémarrages du conteneur** pendant la session (rang 1 et revue finale) : les résultats d'agents ont été récupérés dans leurs transcriptions (`/root/.claude/projects/…/subagents/agent-<id>.jsonl`, dernière ligne). TeX Live est installé dans ce conteneur (`bash .claude/hooks/preparer_latex.sh --installer`) ; une nouvelle session devra le réinstaller pour compiler.
- **Correctif rapide de #216, point 1** (P598) : non fait ; c'est un correctif rapide `claude:` sur une branche temporaire depuis `main`, à faire hors de cette branche.

## 3. En attente du mainteneur

- **Fusion de la PR #279** (après sortie du brouillon).
- **#280** (créée le 21/12/2026, P605) : à trier ; elle porte aussi la question « la stabilité du levier sur p K^vol au socle (0,9971) est-elle un fait nouveau au regard de M28 ? », qui est au mainteneur.
- Toujours ouverts (feuille de route § 4, points ouverts) : #270 D1 et creux ex æquo de #261 ; ordre de J3-g2a3 par rapport à J3-g1 ; P419 et redécoupage de J3-g1.
- Toutes les décisions de la séance du 21/12/2026 sont consignées (P597 à P608) : aucune décision en séance non consignée.

## 4. Renvois

- **PR #279** : corps (tableau des sorties d'outils, décisions, escalades, reprises et contrôles).
- **Feuille de route** : § 1 (fiche et état de la ligne 16 quater) ; § 4 (P597 à P608, points ouverts au rang 8) ; § 8.
- **Commits de la session** : `git log --oneline 09c6913..6dc8085`.
- **Commentaires postés** : #272 (7907173332), #274 (7907173724), #277 (7907330053 proposition R271 ; 7908072950 règle visée ; 7911289078 fragilité d'arrondi).
- **Issue créée** : #280.
- **Handoff précédent** : `b763bf4` (fin de la ligne 16 ter).

## 5. Skills, agents et workflows suggérés

- `architect` : point d'étape après fusion, puis plan de J3-g2a3.
- `macro` et `monnaie` : #280 (republication de la ligne 18 à T1).
- Compilation de la spécification : skill `compiler-doc` (installer TeX Live d'abord en session cloud).
- Toute mutation d'agent : copie `mktemp -d` sous le scratchpad ; jamais `git stash`, jamais `uv run` hors du dépôt.

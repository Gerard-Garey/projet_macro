# Handoff — claude/j3-g1b-cout-ci-bancs-epsilon (22 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `3817450` (dernier commit avant celui-ci), arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes » :
> - unitaires et invariants, lancés par `audit` à `083e28a` : 2 876 passed, 2 skipped, 3 xfailed ; 1 074 passed, 3 skipped, 5 xfailed. Unitaires relancés par `audit` à `34d7825` : même décompte. Invariants non relancés en entier depuis `083e28a` : les commits suivants ne changent que la spécification, la feuille de route, le `README.md` et deux docstrings ;
> - concordance et matrices : « Aucun écart. » (matrices à `34d7825`, concordance à `3817450`).
>
> CI : quatre contrôles verts à `34d7825` (« Tests » 9 min 22 s, AMD EPYC 9V74, noyau seul 0,3146 ms par pas) ; non lancée sur les deux commits suivants, poussés avec le présent handoff. Celle du commit du présent handoff fait foi.
>
> Fable : 0 sur 3.

## 1. Suite prévue

Les rangs 0 à 8 de la ligne 17 bis sont faits, et le rang 9 l'est jusqu'au présent handoff (`docs/feuille-de-route.md` § 1). Restent, dans l'ordre (`docs/agents/handoff.md`, « Sortir du brouillon ») :
1. `bash .claude/outils/controle_handoff.sh origin/claude/j3-g1b-cout-ci-bancs-epsilon` au statut 0, case de la PR cochée avec la sortie. Le script refuse un clone superficiel : `git fetch --unshallow origin` d'abord ;
2. CI verte sur le commit du handoff ;
3. sortie du brouillon de la PR #289, puis fusion par le mainteneur (commit de fusion) ;
4. après la fusion : vérifier que #110, #228, #288, #229, #220 et #250 sont fermées, et elles seules. Puis point d'étape d'`architect` : consigner la fusion et redécouper la ligne 18 (proposition en deux moitiés, § 2 ; d'abord #189, #280, #284, #285 et #287).

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Faits utiles à la suite :
- **Un échec de la CI sur AMD EPYC 7763 reste possible sans défaut du code** : plus haute valeur connue du noyau seul, 0,4980 ms par pas pour un seuil de 0,5 ; la branche n'a aucune mesure sur ce modèle. Un dépassement arrête et se publie, sans relance qui l'efface (P631). Lire d'abord « Model name » dans le journal du job « Tests ».
- **Tête de la feuille de route presque pleine** : 59 423 octets pour un plafond de 60 ko. Le prochain point d'étape condense avant d'écrire.
- **Le relevé du coût** (`outils/releve_cout_ci.py`) ne télécharge rien et ne donne que le noyau seul. Les journaux s'obtiennent par `gh api repos/<dépôt>/actions/jobs/<id>/logs` ; le socle complet s'y lit sur la ligne « ms par pas mensuel (répétitions : …) ». Une série de `workflow_dispatch` sur `main` se lance une exécution à la fois (`cancel-in-progress`), et une fusion dans `main` l'interrompt.
- **Travail en parallèle** : un `git worktree` par issue, chacun avec son propre environnement `uv`, a permis de coder #288, #229 et #220 en même temps. `git stash` est à proscrire dans ce cas : la pile est commune à tous les arbres.

## 3. En attente du mainteneur

- Fusion de la PR #289 une fois sortie du brouillon (rubrique 1).
- **Marge de budget m_CT = 0,60**, à confirmer ou à réviser, de façon prospective, avant l'essai de G1 (ligne 18) : les rapports entre processeurs du noyau seul (1,92) et du socle complet (1,93) dépassent 1,60. Avis de `macro` : la garder (feuille de route § 4, points ouverts).
- **Issue proposée, non créée** : « Tests et outils : appels en valeur par défaut d'argument (B008), sept cas » (feuille de route § 4, points ouverts). Priorité faible, aucun défaut constaté.
- **P632** (cache écarté) : une précision a été donnée au mainteneur après sa réponse (feuille de route § 4) ; aucune révision de sa part à ce jour.

## 4. Renvois

- **PR #289** : corps (mesures, écart au critère de #229, escalades, contrôles) ; bilan des agents en commentaire.
- **Feuille de route** : § 1 (fiche de la ligne 17 bis) ; § 2 (ligne 18) ; § 4 (P630 à P632, points ouverts) ; historique, partie P.
- **ADR 0017**, deux annotations du 22/12/2026 (domaine de ε, avec sa correction ; coût du second temps).
- **Spécification** : révisions 138 à 140 ; `tab:cout-noyau-processeur`.
- **Commits** : `git log --oneline 5899168..3817450`.
- **Issues** : #288 créée ; corps de #229 corrigé avec l'accord du mainteneur.
- **Handoff précédent** : `00b7060`.

## 5. Skills, agents et workflows suggérés

- Après la fusion : `architect-approfondi`, pour le point d'étape et le plan de la ligne 18.
- Avant la seconde moitié de la ligne 18 : revues de fond de `macro` et de `monnaie`, prévues avant chaque jalon.

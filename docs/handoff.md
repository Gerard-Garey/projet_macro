# Handoff — claude/j3-g2a1-outils-des-mesures (21 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `1c7bfa2` (dernier commit avant celui-ci), égale à `origin/claude/j3-g2a1-outils-des-mesures`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », non relancées par la session elle-même ; mesures citées des agents, sur un code identique à la tête (seuls `README.md`, la spécification et son PDF ont changé depuis) :
> - unitaires : 2 695 passed, 2 skipped, 3 xfailed (`audit`, à `dfb1111`) ;
> - invariants : 1 063 passed, 3 skipped, 5 xfailed (`coder`, code de `a7e3c7e`) ;
> - concordance et matrices : « Aucun écart » (`audit`, à `dfb1111`).
>
> Les deux échecs attendus stricts de #270 sont levés (unitaires : 5 → 3 xfailed) ; les 5 xfailed des invariants sont antérieurs à la branche (#163, #247, #80).
>
> CI : verte à `91620ae` (quatre contrôles) ; à `1c7bfa2`, en file au moment de la rédaction. Celle du commit du présent handoff fait foi (sortie du brouillon, étape 4).
>
> Fable : 0 sur 3.

## 1. Suite prévue

La branche est terminée : rangs 0 à 7 du plan de la ligne 16 ter faits (`docs/feuille-de-route.md`, § 1 ; corps de la PR #276).

Première action : vérifier la CI du commit du handoff, puis `bash .claude/outils/controle_handoff.sh origin/claude/j3-g2a1-outils-des-mesures` au statut 0. Si les deux passent, sortir la PR #276 du brouillon (si la session qui a écrit ce handoff ne l'a pas déjà fait : voir la PR). Ensuite :
- fusion par le mainteneur (commit de fusion) ;
- après la fusion, vérifier que #274, #271, #270 et #261 sont fermées, et elles seules ;
- `architect` : point d'étape après fusion et plan de la ligne suivante (J3-g2a2 : #275, #262, #207, P585).

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Faits qui ne sont écrits nulle part ailleurs :
- **Constat de `/code-review` écarté** (noté aussi dans la PR) : un échec du contrôle du plateau lève `MesureRefusee` dans `mesurer` et interrompt toute la commande (`--grille` compris), au lieu de marquer la seule branche. Gardé tel quel : c'est le refus typé du plan de `monnaie` (critère 3), sur le modèle des refus d'horizon existants. À rouvrir seulement si un cas réel le déclenche.
- **Marge étroite** : la valeur liée de la lecture D à λ_e = 2,4 mesure 2,882359 pour 2,8824 publié (écart −4,1·10⁻⁵ pour un seuil d'arrondi de 5·10⁻⁵, mesure d'`audit`). Première valeur qui basculerait sur une autre plateforme (ADR 0003).
- **Incident évité** : un agent `coder` a lancé `git stash` puis `git stash pop` dans le dépôt (pile vide ensuite, arbre restauré, vérifié). Les briefs d'agents interdisent désormais `git stash` en plus de `uv run` hors du dépôt.
- **Branche assignée de la session** : `claude/upbeat-goldberg-4bfwon` existe encore sur `origin` ; sa suppression (`git push origin --delete`) a été refusée par le classifieur de permissions. À supprimer par le mainteneur, ou par une session qui y est autorisée.

## 3. En attente du mainteneur

- **Fusion de la PR #276** (après sortie du brouillon).
- **Corps des issues #272 et #274** : ils citent encore l'empreinte `d024a746…` de `mesures_de_linearisation.py --strict`, devenue `73081702…` (spécification, ADR 0008 et feuille de route sont à jour). Mise à jour ou commentaire à faire sur accord (non fait : écriture dans le suivi des issues).
- Questions instruites, sans décision (consignées dans `docs/feuille-de-route.md`, § 4, « Points ouverts au 21/12/2026 ») : #270 D1, « écart au plus 1e−3 » plutôt que « identiques à deux décimales sauf » ; #261, creux ex æquo.
- **Question d'`audit`, non soumise à `monnaie`** : la règle R271 (P587) laisse t½, κ et P tels quels dans l'empreinte normalisée de `mesures_longues.py`, alors qu'ils sont lus sur des valeurs propres LAPACK. L'étendre serait une issue hors périmètre, à proposer si le mainteneur le souhaite (proche de #277).
- **Remarque cosmétique d'`audit`** : la ligne de refus d'une valeur de la lecture D écrit « λ_e = 2.3 » (point) à côté d'un libellé en « 2,3 ». Aucune action recommandée.

## 4. Renvois

- **PR #276** : corps (décisions, résultats modifiés, escalades et reprises des rangs 0 à 7).
- **Feuille de route** : § 1 (fiche de la ligne 16 ter) ; § 4 (P583 à P596 ; Q1 à Q3 de #261 ; points ouverts au 21/12/2026).
- **ADR 0008** : annotation du 21/12/2026 (empreinte `73081702…`).
- **Commits de la session** : `git log --oneline 5076f89..1c7bfa2`.
- **Handoff précédent** : `5076f89` (cours de branche).
- **Issues hors périmètre créées le 20/12/2026** : #277, #278.

## 5. Skills, agents et workflows suggérés

- `architect` : point d'étape après fusion, puis plan de J3-g2a2.
- `monnaie` : la question R271 (t½, κ, P), si le mainteneur la retient.
- Toute mutation d'agent : copie `mktemp -d` sous le scratchpad, `.venv/bin/python -m pytest` ; jamais `uv run` hors du dépôt ni `git stash`.

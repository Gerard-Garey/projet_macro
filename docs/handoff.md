# Handoff — claude/j3-f1d-recalibration-lambda-e (12 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `1961dc8`, égale à `origin/claude/j3-f1d-recalibration-lambda-e`, arbre propre, aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », mesurées par `coder` sur l'arbre de `4981780` (avant son commit, revu par l'audit léger) :
> - unitaires : 2 572 passed, 2 skipped, 2 xfailed (#80) ;
> - invariants : 1 051 passed, 3 skipped, 5 xfailed (#80, #163 T2, trois de #247), aucun XPASS ;
> - concordance et matrices : « Aucun écart ».
>
> `1961dc8` ne change que `docs/feuille-de-route.md`. Sur ce commit, la concordance a été relancée par la session (« Aucun écart ») et les tests unitaires qui lisent la feuille de route par `architect` (228 passed).
>
> CI :
> - `e1e25d7` : verte (quatre jobs) ;
> - `4981780` : job « Tests » en cours à la rédaction, les trois autres verts ;
> - `1961dc8` : pas encore lancée.
>
> Fable : 0 sur 3.

## 1. Suite prévue

La branche est finie : rangs 0 à 8 faits, fiche à jour dans `docs/feuille-de-route.md` § 1, « État au 12/12/2026 ». Il ne reste que la sortie du brouillon (`docs/agents/handoff.md`, « Sortir du brouillon », étapes 3 à 5).

**Première action** :
1. `git fetch origin claude/j3-f1d-recalibration-lambda-e`, puis `bash .claude/outils/controle_handoff.sh origin/claude/j3-f1d-recalibration-lambda-e` : le statut doit être 0 ;
2. cocher la case « Handoff à jour » de la PR #260 et y citer la sortie du script ;
3. vérifier que la CI est verte sur le commit du handoff ; contrôler aussi `4981780`, dont le job « Tests » n'était pas fini ;
4. sortir la PR du brouillon (`gh api -X POST repos/Gerard-Garey/projet_macro/pulls/260/ccr/ready_for_review`) et rendre la main au mainteneur pour la fusion, en commit de fusion.

Une CI rouge est un commit postérieur au handoff : correction revue sur son diff, puis handoff réécrit.

**Après la fusion** :
- vérifier que #244, #257, #258 et #259 sont fermées, et elles seules ;
- soumettre au mainteneur les issues proposées N-a à N-d (rubrique 3) ;
- ligne suivante : 16 (S2, #256), à λ_e = 2,5 ; plan de la ligne 16 par `architect`.

## 2. En cours, et pourquoi

Rien n'est engagé sans commit. Ce qu'aucun autre document n'écrit :

- **Constat du pic au rang 6** (P533, P534) : le texte de la spécification, la docstring de l'outil (`1969b1f`) et la fiche (`e1e25d7`) portent la raison corrigée de M38.
  - **Point de fond pour la suite** : la lecture C est sur le fil. Au point 2,4, SR_Y^Ball vaut 2,9232 contre la borne de 2,92 ; sous la lettre de Ball (lecture D), 2,8824, et la règle C3 retiendrait 2,4.
  - Toute modification qui toucherait la réponse d'impact à un changement de cible (issue proposée N-c) peut déplacer λ_e retenu.
- **Écarts au brief laissés en l'état, par choix de la session** :
  - réserve R-a de `macro` : son application demande un nouveau chiffre relevé, hors P529 (issue N-b) ;
  - `docs/blocs/calibration.md` l. 2315 (`1,000969^720`) : elle figure dans le tuple figé de `FICHES_HORS_RELEVE`, et reste une trace datée du 06/12. La valeur en vigueur, ×2,01, est inchangée.
- **Propriété de #241** : non intégrée par `docwriter`. Aucun texte de `macro` n'existe sur #241, et la feuille de route la renvoie au passage de `docwriter` de la ligne 16.
- **Question de `coder` laissée ouverte** (handoff précédent) : le témoin de #248 contient un cas à λ_e = 2,7 qui reproduit l'ancien défaut. Il est gardé, à juger par `monnaie`.

## 3. En attente du mainteneur

- **Création des issues N-a à N-d**, texte complet dans le commentaire 7651834656 de la PR #260 :
  - N-a : outil du ratio de sacrifice (lecture D outillée, tests limites de `creux`, contrôle du plateau, paramétrisation du test des valeurs liées) ;
  - N-b : réserve R-a de `macro` ;
  - N-c : asymétrie des sources d'anticipation (H4 et S1 lisent π\*, T3 et BC3 lisent π^e), à instruire avec #247 et #245 ;
  - N-d : relecture des citations de Ball (1993 ; 1994).
- **Placement de N-a** : J3-g2a, ou ligne 16.
- **Documentation de S2 après un changement de cible** : au passage de `docwriter` de la ligne 16, sans issue distincte (recommandation).

Aucune décision de séance non consignée : P522 à P534 et l'annotation de M38 sont au § 4 de la feuille de route (`1961dc8`).

## 4. Renvois

- **PR #260** :
  - corps : résultats, escalades et contrôles, mis à jour le 12/12 ;
  - décisions : commentaires 7631169570, 7649125426 et 7650231310 ;
  - rangs 3 à 5 : 7648843782 à 7648861778 ;
  - rang 6 et validations : 7651167370 ;
  - issues proposées : 7651834656.
- **Feuille de route** : § 1, « État au 12/12/2026 » (SHA par rang) ; § 4, P522 à P534, M38 annotée, points ouverts.
- **Commits de la branche** : `git log --oneline 27be186..1961dc8` (21 commits avant ce handoff).
- **Tableaux avant / après** : messages de `a677ec9` (rang 1) et de `0ce870e` (rang 2) ; lignes ajoutées dans le commentaire 7651167370.

## 5. Skills, agents et workflows suggérés

- **Sortie du brouillon** : aucun agent ; `controle_handoff.sh` et `gh api`.
- **Après la fusion** : `architect` pour le point d'étape et le plan de la ligne 16. Création des issues N-a à N-d par la session, après accord du mainteneur.
- **N-c** : `macro-approfondi` (pilote), `monnaie` consulté, `jeu` (#54).
- **N-d** : `monnaie`, puis `docwriter`.

# Handoff — claude/assemblage-et-epargne (31 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `d4596a4` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries sur `d4596a4` : unitaires, 3 647 passés, 2 sautés, 9 échecs attendus ; invariants, 1 139 passés, 3 sautés, 2 échecs attendus ; concordance et matrices sans écart. CI de `d4596a4` : cinq travaux verts, empreintes des bancs comprises ; seule annotation, la dépréciation connue de Node.js 20 (#332). Fable : 1 sur 3.

## 1. Suite prévue

**La branche est terminée** : la PR #341 attend la fusion du mainteneur (commit de fusion). Ensuite :

1. vérifier que #323, #340 et #247 sont fermées, et qu'aucune autre issue ne l'a été ;
2. point d'étape d'`architect`, puis plan de la **branche 2, première tranche** (feuille de route, § 2, ligne 24 et « À reprendre en branche 2 ») : #155 tranchée d'abord par le mainteneur, puis #56 (en partie), #135, #242, et portage des trois lieux de P721.

## 2. En cours, et pourquoi

Rien d'engagé. Points mineurs laissés ouverts, sans effet sur un résultat :

- fiche 9 (`docs/blocs/finances_publiques.md`), l. 633 et 824 : valeurs de r̄ en gras à ζ = 4, d'avant #340, non annotées (rapport de `macro`, point 1) ;
- `docs/blocs/fermeture_budgetaire.md`, F5 : l'outil de cette fiche garde sa règle d'arrivée unique, antérieure à P712 et P715 (annoté). L'aligner ou non est une question pour `macro` ;
- message de `d4596a4` : « #88 reste ouverte » est inexact, #88 étant déjà fermée (noté dans la PR) ;
- feuille de route : 217 octets de marge sous son plafond ; tout ajout demande un allègement.

## 3. En attente du mainteneur

**Maintenant** : fusionner la PR #341.

**Au cadrage de la branche 2**
1. **Part « cible » de `_a_la_main`** (`tests/unitaires/test_poids_du_taux.py`) : ce test modifie aussi π\* en cours de trajectoire, or le levier de cible ne s'ouvre pas en branche 2. Réécrire cette part, ou prolonger la dérogation de P721 ? La mesure de 9,3e−14, faite à π\* constante, ne la couvre pas.
2. #155 (durée d'une partie, fenêtre et score), avant la première tranche.
3. Borne de saisie de 4 points (P702) : elle ne garantit pas un taux positif à 0 % d'inflation visée ; et l'alerte à 3 points exactement.

**Plus tard**
- Placement proposé de #342 et #343 en branche 5.
- Règle du creux de M37, avant le recalage de λ_e.
- Branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663).
- Autres points ouverts : feuille de route, § 4.

Les décisions de la séance sont consignées (P721, P722) ; aucune n'attend de l'être.

## 4. Renvois

- **PR #341** : corps à jour (verdicts, choix techniques, escalades, bilan des agents) ; rapports de la revue finale en commentaires du 31/12/2026.
- **Commits de la session** : `9b83f9e` (P721, P722, ADR 0022), puis la relecture d'`audit` (docstring, README, fiches), la spécification de #340, et `d4596a4` (spécification de #88 et PDF).
- **Décisions** : P703 à P722, feuille de route, § 4 ; `docs/regles.md`.
- **Issues** : #342 et #343 créées ; #323, #340 et #247 à fermer par la fusion.

## 5. Skills, agents et workflows suggérés

- `architect` : point d'étape après la fusion ; `architect-approfondi` : plan de la branche 2.
- `jeu` et `monnaie` : textes et conditions de la première tranche ; `jeu` : avis sur #155.
- `coder`, puis `audit` : portage des trois lieux de P721.

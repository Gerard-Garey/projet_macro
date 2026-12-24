# Handoff — claude/j3-g2b2-budget-references (24 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `7bfa18f` (dernier commit avant celui-ci), arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », en CI sur `7bfa18f` : unitaires 3 082 passed, 1 skipped, 3 xfailed ; invariants 1 084 passed, 5 xfailed ; concordance et matrices vertes. Batteries complètes lancées localement par `audit` sur `70089e0`, vertes.
>
> CI de `7bfa18f` : quatre contrôles verts, sur AMD EPYC 7763, job « Tests » en 14 min 15 s pour un seuil de 15 min. Fable : 0 sur 3.

## 1. Suite prévue

La ligne 18 bis est terminée, rangs 0 à 9 (`docs/feuille-de-route.md`, § 1). La PR #294 attend la fusion par le mainteneur (commit de fusion). C'est la dernière branche de la version 1 (M39).

**Première action après la fusion** : contrôler que #292, #293, #179, #216 et #254 sont fermées, et aucune autre. Puis point d'étape d'`architect`, dont la liste est écrite au § 1 de la feuille de route, « Après la fusion ». La revue de version 1 vient ensuite, sur commande du mainteneur ; elle prononce J3.

## 2. En cours, et pourquoi

Rien n'est engagé. Faits utiles à la suite, qui ne sont écrits nulle part ailleurs :

- **Durée des tests ajoutés par la branche** : 13,9 à 17,8 s hors charge, mesurées par `audit` sur `70089e0`, pour 20 s permises ; les corrections suivantes ajoutent environ 0,3 s. La marge est faible.
- **EPYC 7763** : trois passages du job « Tests » les 23 et 24/12, de 14 min 15 s à 14 min 22 s. Tout test ajouté rapproche du seuil de 15 min (P360, P391).
- **Processeurs où H1 et le contrôle de #179 tiennent** : les quatre de la campagne, l'EPYC 7763 et le Xeon Platinum 8573C (CI de `70089e0`, relevé par `audit`). Ce dernier n'est pas cité dans la spécification.
- **Retouches facultatives d'`audit`, non reprises** :
  - `outils/mots_cles_de_fermeture.py`, « Limites » : la liste des formes non signalées n'est pas complète (guillemets, crochets, balises, mot-clé entre accents graves) ; écrire « notamment » ;
  - `outils/regenerer_references.py` : le réglage UTF-8 de stderr n'a pas de test.
- **Sous Windows**, `--controler-script` serait sans doute « non tenu » par ses fins de ligne CRLF (supposé, non essayé). Le contrôle ne vaut que sur la plateforme de référence. `outils/etat_stationnaire.py`, lancé directement sous cp1252, échoue encore sur l'encodage.

## 3. En attente du mainteneur

- **Fusion de la PR #294.**
- **Issue #297, pour information** : approuvée pour deux dépassements du noyau seul, elle a été complétée d'un troisième (0,5009 ms, 27/11/2026, masqué par une relance), trouvé à la revue finale. `macro` devra y dire ce que ces échecs changent au verdict du critère du J2.
- **Avant la revue de version 1** (feuille de route, § 4, « Points ouverts ») : textes de Laurence Ball (#264), à transmettre hors du dépôt public ; effort d'`app-review` ; seuil de dix défauts ; branche `claude/bold-maxwell-ptoa7q` à supprimer sur GitHub.

Aucune issue proposée. Toutes les décisions prises en séance sont consignées (P647 à P652).

## 4. Renvois

- **PR #294** : décisions, campagne, tableau avant / après, escalades.
- **Commits de la session** : `git log --oneline e1f1ba9..7bfa18f`.
- **Issues créées** : #295 (TeX Live en CI), #296 (titre et résumé de la spécification périmés), #297 (noyau seul) ; hors plan.
- **Références** : `tests/references/`, écrites depuis l'exécution 51420477167.
- **Spécification** : `tab:verdict-g1`, `tab:classes-h1`, encadré du statut de `tab:criteres-j3`, journal n° 143 à 146.
- **ADR 0003**, point 4, annotation du 24/12/2026.
- **Handoff précédent** : `e1f1ba9`.

## 5. Skills, agents et workflows suggérés

- `architect` : point d'étape après la fusion.
- Revue de version 1, sur commande : `docs/agents/revue-de-version.md`.
- `macro` : #297, si le mainteneur la retient.

# Handoff — claude/fermeture-budgetaire (28 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `2fc56fb` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries : unitaires sur `2fc56fb`, 3 454 passés, 2 sautés, 7 échecs attendus ; concordance et matrices sans écart ; invariants passés par `coder` pendant le lot 1, 1 111 passés, 3 sautés, 6 échecs attendus (`src/` et `tests/invariants/` inchangés sur la branche). CI de `2fc56fb` : les cinq travaux verts, empreintes comprises ; annotations lues, aucune autre que la dépréciation de Node.js 20 (#332). Fable : 0 sur 3.

## 1. Suite prévue

**Poser au mainteneur la question du § 3, puis écrire le lot 2** (rang 2c : stabilité et trajectoires). Sans sa réponse, aucun code.

1. Question du § 3 sur l'ampleur du lot 2.
2. `architect` : décision consignée (P686), rangs 2a et 2b notés faits dans la feuille de route, § 1.
3. `coder`, puis `audit`, sur le brief du lot 2 (PR #336, premier commentaire), avec les trois mineurs du lot 1.
4. Rang 2d : fiche, § 3 à § 7 ; puis décision du mainteneur (M-n), revue finale, handoff.

## 2. En cours, et pourquoi

Le lot 1 est terminé et commité. Il mesure l'état d'arrivée de 16 configurations (`uv run python outils/fermeture_budgetaire.py`, environ 2 min). Verdicts : corps de la PR.

- **Aucune configuration ne tient toutes les exigences.** La plus proche est Dette-2 : l'impôt suit la dette, la dette visée dépendant de la cible d'inflation. Elle tient six cas sur neuf du critère 1 (a), dont les trois à π\* = 2 %. Elle manque à π\* = 0 côté rigueur (dette brute négative vers E = −2,3 points de PIB, dépense et barème) et à π\* = 10 % pour une baisse d'impôt, de très peu (E = +2,987 pour 3 exigés).
- **À φ_b = 0,10**, extrémité de la grille, Dette-2 tient toutes les exigences de l'étape 1, et Dette-2 + Taux aussi. C'est un fait à montrer au mainteneur, **pas** un motif pour déplacer le coefficient : le verdict se rend à 0,05, arrêté avant la mesure.
- **À π\* = 2 %, Dette-2 ne supporte la rigueur qu'avec un taux directeur négatif** (dès E = −1,87 pour la dépense, −2,09 pour le barème) : ce résultat dépend de #223.
- **« Capital »** ne change ni le taux ni la plage, mais donne un coût réel à la relance (critère 7). Son effet s'inverse si la dépense est indexée sur la tendance (point F4 de la fiche).
- **« Taux »** manque le critère 3 (a) : à λ_H × 2, l'arrivée peut disparaître. Deux lectures existaient, avec des verdicts différents ; `macro` applique la lettre du critère (P262). Le mainteneur en a été informé en séance, sans réponse.
- **Critères fermés (P683), coefficients définitifs** (fiche, § 3.0.2) : rien ne se déplace au vu des résultats.
- **Écart de procédure, corrigé** : au premier passage, des mutants de `coder` réécrivaient l'outil dans le dépôt, dont deux avec un coefficient hors grille ; aucune valeur d'option n'en a été publiée. À rappeler dans le brief du lot 2 : mutants en mémoire seulement.
- **Feuille de route en retard** : son § 1 montre encore les rangs 2a et 2b à faire.

## 3. En attente du mainteneur

- **Avant le lot 2** : le mener en entier, sachant qu'aucune solution ne passe toutes les épreuves ?
  - (a) oui, les huit configurations, dont quatre sous deux formes de salaire (recommandé par `macro` : c'est la règle fixée avant la mesure, et le chemin de l'inflation pendant une partie n'est pas connu) ;
  - (b) réduit au statu quo, à Dette-2 et à Dette-2 + Taux : moins de code, mais « Capital » serait jugé sans mesure ;
  - (c) décider maintenant, sans rien savoir de la stabilité ni du chemin.
- **Si « Capital » est retenue** à la fin : la décision devra citer M24, M25 et M28.
- **Sources à lire** : Bohn (1998) et Rachel et Summers (2019). Les hôtes `typeset.io` et `www.brookings.edu` ne sont pas autorisés par le réseau de l'environnement ; NBER répond 403.
- **Hérités de la PR #334, sans réponse** : valeur 0,625 de la condition C52 (`c61fdf1`) ; lecture « P668, seule exception à P667 » ; suppression de la branche distante `claude/bold-maxwell-ptoa7q` (P663) ; liste de contournement du ruleset (#14) ; textes de Ball (#264).

Décisions non consignées : aucune (P682 à P685 sont dans la feuille de route, § 4). Issues proposées non créées : aucune.

## 4. Renvois

- **PR #336** : tableau du lot 1, escalades ; commentaires : brief du lot 2 et mineurs d'`audit`, bilan du journal des agents.
- **Fiche** : `docs/blocs/fermeture_budgetaire.md` ; critères § 2, équations et règles arrêtées § 3.0 à 3.0.4, historique § 10.
- **Commits** : critères `5d06f38`, validation `538212e`, étape 0 `80c08d2` et `e8de8d4` (avant toute mesure), lot 1 `6bdc2f6` et `06cb0e6`, constats `2fc56fb`.
- **Décisions** : M40, P682 à P685.

## 5. Skills, agents et workflows suggérés

- `architect` pour consigner la réponse et mettre la feuille de route à jour.
- `coder`, puis `audit`, pour le lot 2 ; `macro-approfondi` contrôle la sortie avant qu'une valeur soit liée par un test.
- Au rang 2d : `macro-approfondi`, puis `monnaie-approfondi` et `jeu-approfondi`.

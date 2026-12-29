# Handoff — claude/taux-et-anticipations (29 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `9709ad3` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries : unitaires sur `9709ad3`, 3 565 passés, 1 sauté, 7 échecs attendus (hors marque `budget`) ; concordance et matrices sans écart ; invariants sur les mêmes programmes, avant leur commit, 1 108 passés, 6 échecs attendus (seules une docstring et la fiche changent ensuite) ; tests `budget`, 3 passés, 4 sautés. CI de `9709ad3` : cinq travaux verts, empreintes comprises ; annotations lues, aucune autre que la dépréciation de Node.js 20 (#332). Fable : 0 sur 3.

## 1. Suite prévue

**Rang 5 de la ligne 22 : avis des experts, puis deux décisions du mainteneur** (#263 : quelle inflation lisent ménages et entreprises ; #337 : quelle pièce renforce le taux directeur, ou aucune). Les mesures sont finies.

1. **`monnaie-approfondi`** : trancher les trois points de lecture de la rubrique 2, avant la rédaction.
2. **`macro-approfondi`** : fiche T3, `docs/blocs/taux_et_anticipations.md`, § 3.1 à § 5 ; puis `monnaie-approfondi` (§ 6) et `jeu-approfondi` (§ 7). La session commite.
3. **Questions au mainteneur** : #263, #337, place du code (cette branche ou la suivante, P692), cadrage de la version 2 (feuille de route, § 2).
4. `architect` consigne, puis rang 6 : `docwriter`, revue finale, handoff.

## 2. En cours, et pourquoi

**Rien d'engagé.** Résultats et réserves d'`audit` : corps de la PR #339. Sorties complètes, à relancer : `uv run python outils/lecture_inflation.py` (environ 3 min) et `uv run python outils/poids_du_taux.py` (environ 16 min sur 4 cœurs, à lancer en arrière-plan).

**Finaliste du tri : S0 × V3**, lecture actuelle de la cible et épargne des ménages sensible au taux ; seul couple sans exigence manquée. Le rang organise les mesures, il ne vaut pas recommandation (§ 2.7).

**Points de lecture ouverts, sans effet sur la finaliste**
- **A7 sous EM-R × V3 et × V5** : « tenu » à la lettre, non probant. Le registre demande de publier « non probant » à part ; l'outil ne le fait pas. À dire dans la fiche, ou un libellé à ajouter dans `a7()`, sans ligne de plus.
- **A2 et B2 sous V5** : une branche hors du centre est refusée alors que le rayon est sous 1 quelle que soit l'attribution. « Non mesurable » suit la convention de la fiche T2 ; P701 ne vise à la lettre que le refus au centre. Lue « tenue », les rangs 2 et 3 s'inversent.
- **B5 sous EM-R × V3** : R est lu sur le rebond, non sur l'effet attendu ; verdict inchangé.

**À instruire dans les avis**
- `macro` : pourquoi la consommation baisse de 0,32 % au tour 2 sous EM après une baisse de cible d'un point, alors que π^e n'a pas bougé ; c'est ce qui dément la prédiction « EM manque A3 ». Cause non isolée.
- `macro`, `monnaie` : la borne de saisie de 5 points laisse le taux directeur à 0,034 % sous S0 × V3 ; 0,017 % avec Dette-2 (mesure d'`audit`, hors dépôt). Est-elle utilisable telle quelle ?
- `jeu` : sous S0 × V3, retrait en une fois d'une hausse d'un point, le rebond dépasse le pic sur l'inflation mensuelle annualisée (1,41 contre 1,38 point) et sur C^vol (1,34 contre 1,32 %) ; B7 ne juge que le glissement. P696 demande un avertissement au joueur.
- Tous : la sensibilité à ε = 5 (PR), hors verdict, à porter à la décision.
- #247 : l'arrêt disparaît sous S0 × V3 sur 120 pas ; `audit` a prolongé à 360 pas sans arrêt (sonde hors dépôt).

**Limites des programmes**
- **Plafonds presque atteints** (P700) : 1 099 lignes d'outil sur 1 100, 550 de tests sur 550. V4 (réserve) ou une correction de fond demande l'accord du mainteneur.
- Fautes volontaires non vues par les tests du lot B : plafond de H5 omis sous V3, A4 de l'étape d lu avec Dette-2, marge de 20 % des prédictions, borne publiée d'un autre couple. `audit` a relu ce code et mesuré les deux premières.
- Non vérifié : règle de M37 rejouée sous EM-R aux creux tardifs ; coût d'A9 du lot B mesuré avec quatre processus en parallèle.
- Les sondes des agents disparaissent avec le conteneur ; un chiffre qui fonderait une décision est à verser d'abord dans `outils/` (P566).

## 3. En attente du mainteneur

- **Les deux décisions**, #263 et #337, après les avis ; puis la place du code et le **cadrage de la version 2**, proposé par `architect` (nombre de branches, tri des critères, calendrier de #155, #251, #164 et #46) ; Fable est à lui proposer pour ce cadrage (`docs/agents/routage.md`, § 4.3).
- **Si S0 × V3 est retenue** : #263 se fermerait en gardant la lecture actuelle ; décisions rouvertes : M27 (d), M34, C14.
- **Hérités, sans réponse** : valeur 0,625 de la condition C52 (`c61fdf1`) ; lecture « P668, seule exception à P667 » ; suppression de la branche distante `claude/bold-maxwell-ptoa7q` (P663) ; liste de contournement du ruleset (#14) ; textes de Ball (#264).

Décisions non consignées : aucune (P692 à P701 sont dans la feuille de route, § 4). **À mettre à jour par `architect`** : feuille de route, § 1, rangs 3 et 4 (faits), et § 2.

Commentaires d'issues proposés, non publiés : #263 (signe de S1 erroné et liste d'équations incomplète, fiche § 1.2) ; #54 (critère 16 amendé, P697 et P699 ; cas « non classé par la lettre »).

## 4. Renvois

- **PR #339** : tableaux des deux lots, réserves d'`audit`, escalades.
- **Fiche T3** : critères § 2, lectures précisées § 2.6, tri § 2.7, options § 3.0.
- **Commits** : lot A `a845b07`, `e6bc1ca` ; lot B `9e3ebc8`, `7179251` ; fiche `eea7166`, `ec1e174`, `9709ad3`.
- **Feuille de route** : § 1 (ligne 22), § 2 (ordre du J4, cadrage), § 4 (P692 à P701).

## 5. Skills, agents et workflows suggérés

- `monnaie-approfondi`, `macro-approfondi`, `jeu-approfondi` : rubrique 1, dans cet ordre.
- `architect-approfondi` : consignation et cadrage de la version 2.
- `docwriter`, `audit` et `/code-review` : rang 6.

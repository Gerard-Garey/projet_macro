# Handoff — claude/calibration-sur-sources (2 janvier 2027, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `394ee15` (dernier commit avant celui-ci) ; CI à cinq travaux verts sur cette tête, batteries comprises ; seule annotation, la dépréciation de Node.js 20 (#332). Aucun agent ni commande en arrière-plan. Fable : 0 sur 3.

## 1. Suite prévue

Ligne 27, calibration sur sources (PR #350, brouillon). Rangs 0 à 3 faits ; **la branche est à l'arrêt prévu du rang 3**. Aucune valeur du modèle n'a changé.

1. **Première action : poser au mainteneur les quatre décisions de la rubrique 3**, puis les faire consigner par `architect` (P782 et suivants).
2. **Rang 4**, après visa seulement : un commit par lot (niveaux, puis ζ, puis vitesses), prédiction retrouvée à 10⁻⁹ près. Avant de toucher une valeur, **régénérer `prediction.json`** par les scripts du commentaire de la PR (rubrique 4) et vérifier son SHA-256 : il n'est pas versé au dépôt.
3. Rangs 5 à 7 : feuille de route, § 1.

## 2. En cours, et pourquoi

- **La table ne passe pas entièrement** (fiche T1, § 9) : état stationnaire, contraintes et stabilité tenus, mais trois des six « choix budgétaires d'usage » exigés par M53 sont manqués, à cause de ζ = 3 seul. Les valeurs viennent de règles écrites avant lecture : ne pas les retoucher pour sauver un critère. La valeur de ζ qui le sauverait n'a volontairement pas été cherchée.
- **Faux succès à ne pas compter** : le coût de désinflation tomberait à 0,95, « tenu » en apparence, parce que la règle du creux s'arrête à un autre creux (§ 9.6, point 3). L'échec attendu strict du test réussira au rang 4.
- **Les calendriers du § 9.5 s'arrêtent à 12 mois de hausse tenue.** `jeu` trouve plus bas au-delà : −0,79 % à +4 (§ 9.11). À intégrer à l'outil si la borne de 4 points est gardée.
- **Au rang 4, cinq outils s'arrêtent sous la table** et sont à adapter avec le code (§ 9.8), dont `ENTREES_D_ORIGINE` d'`outils/etat_stationnaire.py`.
- **#343** : code et tests faits (`b84f563`, `7f1236a`, audit conforme). L'issue ne se solde qu'à la republication : aucune commande ne rend le minimum publié (7,5·10⁻⁴), et le texte annonce 59 chiffres comparés au lieu de 57. Si la liste figée des dix cas est gardée, décider avec `monnaie` quelle commande rend ce minimum. Mineur laissé : trois lignes redondantes dans le décompte, antérieures à la branche.
- **#272** (rang 6) : critère d'écho à écrire avant l'essai, avec `jeu`, et à soumettre au mainteneur.
- **Textes de ζ non obtenus** : liste au § 8.11. Le relevé étant fait, ils ne peuvent plus entrer dans la règle.
- **Coût du noyau seul** : hausse de 7 à 15 % à processeur égal depuis Dette-2, probablement le calcul de la dette visée (ADR 0014, annotation du 02/01/2027).

## 3. En attente du mainteneur

Exposé et avis complets : fiche T1, § 9.10 à 9.12.

1. **Visa du tableau prédit** (§ 9.2 à 9.5). `monnaie` favorable ; `jeu` l'accepte si les plages sont expliquées, la hausse ramenée à 3 points et les messages corrigés.
2. **Critère 6 (a) manqué**, condition de M53. Avis concordants : poser la table, publier « non tenu », instruire la fermeture budgétaire à part avant les leviers budgétaires. Autres voies : § 9.7.
3. **Borne de hausse du taux** (P702), experts en désaccord : 3 points (`jeu`) ou 4 points avec un taux légèrement négatif (`monnaie`).
4. **Coût de désinflation** : le publier « non tenu jusqu'au recalage de λ_e ; 0,95 à la lettre, non probant » (avis de `monnaie`).

Peuvent attendre :
- **Issue proposée, non créée** (`monnaie`, `needs-triage`) : « Rigueur durable : le taux d'arrivée sort du domaine quand ζ = 3 ». Corps : trois cas exigés sur six manqués (dépense à 2 et 10 %, barème à 2 %) ; l'arrivée existe, à un taux réel sous −5 % (C51) ; à instruire avant les leviers budgétaires : forme de la fermeture (M53, M54), et lecture de C51 en taux réel, le même −5 % donnant un taux nominal de −5,0, −3,1 et +4,5 % à 0, 2 et 10 % de cible ; critères écrits avant l'essai.
- **Commentaire proposé sur #89, non publié** (`jeu`) : mesures du § 9.11, point 3.
- **P770, lecture à confirmer** : le coût de désinflation « non tenu » n'arrête pas les travaux jusqu'au recalage de λ_e.
- **Amendements du protocole de lecture** (§ 8.9.6), pour une lecture ultérieure.
- Branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663) ; autres points : feuille de route, § 4.

Les décisions prises en séance sont toutes consignées (P770 à P781).

## 4. Renvois

- **PR #350** : rangs, escalades ; [scripts de la prédiction P668](https://github.com/Gerard-Garey/projet_macro/pull/350#issuecomment-8309574852) ; bilan du journal, commentaire 8309666966.
- **Fiche T1**, `docs/blocs/calibration.md` : § 8, protocole et lectures ; § 9, table, tableau prédit, avis.
- **Commits** : protocole avant lecture `af66716` ; liste de ζ figée avant relevé `9198ff4` ; vitesses `5d5b6cf` ; ζ et η_r `b27655d` ; table `394ee15`.
- **Issue créée** : #349 (arrêt du Trésor à barème très bas), branche des leviers budgétaires. Son numéro reste à porter dans la spécification, « Intérêts impayables » (rang 7).
- **Réseau de l'environnement « Macro »** : quatorze hôtes de sources publiques ajoutés avec l'accord du mainteneur.

## 5. Skills, agents et workflows suggérés

- `architect` : consigner les décisions ; la feuille de route est à 56 144 octets pour un plafond de 60 000.
- `coder` puis `audit` : rang 4, lot par lot ; `coder` pose aussi les messages du § 9.11, point 4.
- `macro-approfondi` et `jeu-approfondi` : critère d'écho de #272.
- `docwriter` : une seule fois, au rang 7 (libellé de σ, réserve (c) du critère S1, numéro de #349).

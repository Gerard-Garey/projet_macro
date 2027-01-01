# Handoff — claude/titres-et-taux-negatifs (1er janvier 2027, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `ed2fb9c` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries : sur `7f02896`, unitaires 4 114 passés, 2 sautés, 9 échecs attendus ; invariants 1 210 passés, 3 sautés, 2 échecs attendus ; concordance et matrices sans écart (seule une phrase de l'ADR 0011 change ensuite). CI de `ed2fb9c` : quatre travaux verts, tests et empreintes des bancs compris ; « Compilation de la spécification » encore en cours après neuf minutes, à relire (lenteur connue de TeX Live, #295 ; verte sur `7f02896`, et la spécification n'a pas changé). Seule annotation, la dépréciation connue de Node.js 20 (#332). Fable : 0 sur 3.

## 1. Suite prévue

Ligne 25, rangs 0 à 4 et 8 faits et poussés ; rang 5 codé et relu, **non commité**. Dans l'ordre :

1. **Soumettre le visa V1 au mainteneur**, avec les volets A, B et C du [commentaire de la PR #345](https://github.com/Gerard-Garey/projet_macro/pull/345#issuecomment-8268848279). « Termine rang 5 » n'a pas été pris pour un visa.
2. Visa donné : appliquer le correctif de ce commentaire (commandes et empreinte y sont), batteries, deux commits `code:` et `tests:` poussés ensemble, puis consigner le visa (`architect`). Lire ensuite les références dans la CI : elles n'ont pas été jugées sur la plateforme de l'ADR 0003.
3. Nouvelle référence d'empreintes des bancs, écrite par la session (banc BF seul changé ; écart validé par `macro` et `monnaie`), puis `.github/workflows/ci.yml` (l. 225) et `README.md` (l. 239 à 245). D'ici là, le travail « Empreintes des bancs » sera rouge, pour cette raison connue.
4. Rangs 7, puis 6, puis 9 à 11 : feuille de route, § 1.

Visa refusé : ne rien appliquer, revenir au mainteneur ; le rang 6 dépend du rang 5.

## 2. En cours, et pourquoi

**Rang 5.** Tout est dans le commentaire cité : correctif, tableau, messages de commit, surface documentaire. Le conteneur de cette session disparaît, le commentaire est la seule copie.

**À ajouter au rang 6** (absent du plan, trouvé à la relecture du rang 5) :
- `outils/fermeture_trajectoires.py`, l. 640 : la colonne « B < 0 » devient « aucun jusqu'au tour 720 » partout, cet état n'étant plus possible. Lire plutôt le premier tour où la dette est éteinte (B = 0) ; qu'on y retrouve le tour 350 est supposé, non mesuré ;
- `docs/blocs/fermeture_budgetaire.md`, l. 721 à 725 et 837 : à annoter, sans toucher au verdict de M53 ;
- `outils/fermeture_complements.py` : la phrase « leur sort dépend de #148 » est périmée ;
- le visa V2 couvre aussi quatre plages de `tab:plage-leviers` et la fin des arrivées à 10 %.

**Pour les rangs 9 et 10** :
- au rang 9, retirer le relevé `.json` seulement, pas `outils/releve_titres.py`, que `outils/rigueur_et_taux_negatif.py` charge ;
- surface documentaire : corps des commits `code:` de la branche. S'y ajoute la spécification, l. 3737 (« Aucun contrôle ne les tient »), fausse après le rang 5 ;
- source de la phrase du rapport sur les banques et les ménages, relue par `monnaie` : Heider, Saidi et Schepens, BCE, WP 2549, **p. 9, 11 et 12**, zone euro, données jusqu'en avril 2020. La fiche T5, § 3.5, ne cite que le § 3.1.

**À transmettre au J6** (`monnaie`, non écrit ailleurs) : sous une épargne de l'État, la banque se refinance sans garantie ni limite. La neutralité du mécanisme en dépend aussi, en plus de l'égalité des taux.

**À transmettre à #89 et à la branche 7** (`macro`, `coder`, non écrit ailleurs) : à remontée de dépense égale, un État qui a une épargne est servi en entier, un État encore endetté ne l'est pas (92,5 % de la dépense visée payés le premier mois ; dépense × 0,8 pendant 120 tours à π\* = 2 %, sonde hors dépôt). L'épargne amplifie la reprise, puis le repli.

## 3. En attente du mainteneur

- **Visa V1** (rang 5).
- Accord pour publier dans #89 la remarque de `jeu` : sous le nouveau mécanisme, lire « dette moins épargne de l'État » dans la règle de dominance, et décider si une épargne au-delà d'une dette nulle compte dans un score. Demandé, sans réponse.
- Surveillance de la CI et des commentaires de la PR #345 : proposée, sans réponse ; la session n'est pas abonnée.
- Au cadrage de la saisie tour par tour : un ordre futur saisi sans alerte reste muet si la règle baisse ensuite (corps de la PR).
- Branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663).
- Plus tard : visa V2 (rang 6). Autres points ouverts : feuille de route, § 4.

Toutes les décisions prises en séance sont consignées : M57, M58, P745 à P751.

## 4. Renvois

- **PR #345** (brouillon) : rangs, choix techniques, relances, bilan des agents.
- **Fiche T5**, `docs/blocs/titres_et_taux_negatifs.md` : forme exacte au § 3.1, critères **fermés** au § 2, décisions au § 8.
- **Commits** : `8d0b546` à `ed2fb9c` ; code : `ca06ee8` à `7f02896`.
- **ADR** 0005, 0011, 0014, 0015, 0016 et 0022, annotations du 31/12/2026.
- **Outils de la branche** : `uv run python outils/releve_titres.py --comparer outils/releve_titres_1464010.json` (CT-2, CT-9, J1 ; lire la ligne de CT-9, qui ne change pas le code de sortie) ; `uv run python outils/rigueur_et_taux_negatif.py` (CS-1, CS-3).

## 5. Skills, agents et workflows suggérés

- `architect` : consigner V1, compléter la surface du rang 6.
- `coder` (effort `medium`) et `audit` : rang 7 ; `monnaie` valide.
- `coder` et `audit` (effort `high`), `macro-approfondi`, puis `docwriter` pour la republication : rang 6.

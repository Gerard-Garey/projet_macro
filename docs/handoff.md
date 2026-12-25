# Handoff — claude/revue-version-1 (25 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `c278ba6` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries, tests de coût exceptés, sur `3145d73` (`c278ba6` ne change ensuite qu'une ligne de la feuille de route) : unitaires 3 332 passés, 1 sauté, 7 échecs attendus ; invariants 1 108 passés, 6 échecs attendus ; concordance et matrices sans écart. Tests de coût : jugés par la CI. CI de `c278ba6` : les cinq travaux verts, empreintes comprises ; annotations lues, aucune autre que la dépréciation de Node.js 20 (#332). Fable : 0 sur 3 hors relecture de fond.

## 1. Suite prévue

La revue de version 1 est terminée ; la fusion de la PR #298 clôt la version 1 et prononce le jalon J3 (M39).

**Avant la fusion** : la session sort la PR du brouillon après ce commit, contrôle du handoff et CI faits ; le mainteneur fusionne, par commit de fusion.

**Première action de la session suivante**, une fois la PR fusionnée :
1. vérifier que les 29 issues annoncées (`Closes` de la PR) sont fermées, et aucune autre ;
2. lancer « Outils longs » (`.github/workflows/outils-longs.yml`), que GitHub n'accepte qu'une fois le fichier dans `main` : première exécution, jamais essayée sur GitHub ;
3. ouvrir la ligne 20 de la feuille de route (§ 2) : #320, registre des règles permanentes (`architect`), puis #319, spécification réduite à l'état en vigueur. Le point d'étape d'`architect` y ajoute le SHA de fusion à la section « Versions ».

Rien de la version 2 ne se cadre avant la ligne 20 et la décision sur la fermeture budgétaire (#317, hors branche).

## 2. En cours, et pourquoi

Rien d'engagé et non terminé. À savoir :

- **Feuille de route à 59 991 octets, pour un plafond de 60 ko** : tout ajout demande une coupe. #320 traite la cause.
- **Dernières retouches de la spécification** (`61261be`, six lignes) : textes écrits par `macro`, appliqués par `docwriter`, diff relu par la session ; pas de nouvelle consultation d'`audit` sur ce commit. Les corrections précédentes, de `94602c9` à `b7d4f44`, ont été revues et jugées conformes.
- **Republier une valeur mesurée** : le registre `tests/invariants/valeurs_liees.py` lie au texte les valeurs qui portent un verdict ou une phrase ; les autres se comparent par `outils/releve_des_mesures.py` (README). Limite : une valeur répétée dans sa section n'y est cherchée qu'une fois. Les liens « 1,04 » et « 0,0173 » sont tout près d'un bord d'arrondi : une petite recalibration les fera basculer en premier (mesure d'`audit`).
- **Banc d'essai** : une table désaccordée de l'état de départ est maintenant refusée partout ; un essai qui la veut nomme sa dérogation (`desaccord=(…)`). Avec un état initial fourni, l'accord reste à la charge de l'appelant.
- **Mesures dites « hors du dépôt »** dans la spécification (sondes de jouabilité du J4, ratio de sacrifice selon la taille du choc, tirages d'états de l'ADR 0015) : leurs scripts disparaissent avec le conteneur ; seul le ratio de sacrifice est suivi (#325).
- **Windows** : les tests qui exécutent une étape de la CI y sont sautés ; essayé par simulation seulement, pas sur le poste.

## 3. En attente du mainteneur

- **Fusion de la PR #298.**
- **Branche distante `claude/bold-maxwell-ptoa7q`** : suppression décidée le 25/12/2026 (« La supprimer (Recommandé) »), mais refusée à la session (HTTP 403, deux essais). À supprimer sur GitHub ; elle n'a aucun commit absent de `main`. `claude/peaceful-goodall-w7l75q` n'existe plus.
- **#14** : la liste de contournement du ruleset est à vérifier sur GitHub ; l'API ne la montre pas.
- **#264** : textes de L. Ball inaccessibles (HTTP 403 du serveur de NBER) ; à joindre à une session, hors du dépôt, pour lever la réserve « citations non relues ».
- **Deux points à trancher au cadrage du J4** :
  - fenêtre de jugement du critère « sans réactivation » après une dépense doublée : il n'en a pas, alors que la réactivation observée survient au tour 124 (`jeu`) ;
  - joindre ou non la ligne 17 de I1 (boucle investissement–demande) aux mesures sur le moteur de #272 (`macro`).

**Décisions du 25/12/2026 non consignées dans la feuille de route** (outil de questions) :
- « Créer une issue J4 (Recommandé) » : #333 créée, #272 complétée ;
- « La supprimer (Recommandé) » : branche `claude/bold-maxwell-ptoa7q`, ci-dessus.

Issues proposées non créées : aucune.

## 4. Renvois

- **PR #298** : périmètre, verdicts nouveaux ou précisés avec leurs accords, escalades et reprises. La session y est abonnée, à la demande du mainteneur (« Oui »), jusqu'à la fusion.
- **Décisions de la revue** : M40 à M52, `docs/feuille-de-route.md`, § 4 ; ADR 0003, 0004, 0005, 0014, 0015, 0017 et 0020 annotés.
- **Fichier de la revue, retiré** : `git show 5bf7538:docs/revue-de-version.md` (703 décisions, fiches des 50 constats, avis des experts).
- **Revue finale** : `a170cbe..94602c9`, par `audit` et `/code-review` ; outils longs tous relancés, conformes.
- **Issues pour plus tard** : #317 à #325, #332 et #333.

## 5. Skills, agents et workflows suggérés

- Après la fusion : `architect` pour le point d'étape, puis `architect-approfondi` pour #320.
- #319 : `docwriter` avec la skill `compiler-doc`, `coder` pour les tests liés au texte, puis `macro` et `monnaie`.
- #317 : `macro-approfondi`, avec `monnaie` et `jeu`, sur fiche comparative.

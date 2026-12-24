---
status: accepted
date: 2026-12-06
---

# La perturbation de l'état initial est une fonction pure de `scenarios/`, hors du moteur et hors label : sept tirages à clé (SHA-256 de la graine du pays et de la grandeur), sans générateur ni ordre de tirage, sur une table fermée de variables d'anticipation et de retard

> **Statut « accepté » le 06/12/2026, par décision du mainteneur**, avec les recommandations W1 à W9 (PR #249, commentaire 7465471117). W6 vaut lecture du critère F2 (J3), approuvée avec les précisions (i) à (iv). Texte d'origine du statut : « proposé ».

> Texte d'origine : **Statut « proposé », à accepter par le mainteneur avant le rang 4** (plan de la ligne 15 ter, `docs/feuille-de-route.md`, § 1). Rédigé par `architect` sur Fable (consultation 1 sur 3 de la branche ; décision du mainteneur du 06/12/2026, Q3 (a), PR #249, commentaire 7465119933 ; `docs/agents/routage.md`, § 4.1, point 3), au rang 3 bis de J3-f1c (`claude/j3-f1c-attraction`, tête `eb47854`). Tous les points de la Décision sont une **forme proposée** ; ceux que le mainteneur doit accepter ou trancher sont repris sous « Points soumis au mainteneur » (W1 à W9). Aucun pas du moteur n'a été exécuté depuis un état perturbé pour écrire cet ADR : le critère F2 (J3) n'est pas jugé ici.

## Contexte

Le critère F2 (J3) de `tab:criteres-j3` (attraction ; issue #235) demande dix trajectoires parties d'un **état initial perturbé hors du moteur**, dans `src/nations/scenarios/`, « tiré sur la graine », graines 1 à 10. L'ADR 0015 a renvoyé cette perturbation à J3-f1 (« Ce que l'ADR ne règle pas »). Mesures à la tête `eb47854`, le 06/12/2026, sur le conteneur de la session (Python 3.12.3, Linux x86-64) :

- **Aucun générateur pseudo-aléatoire dans `src/` ni dans `outils/`.** `grep -rn "random" src outils` ne rend rien (code 1). `src/` n'importe ni `numpy` ni `hashlib` (`grep -rn "numpy\|import random\|hashlib" src --include=*.py`, code 1). NumPy est une dépendance déclarée (`numpy>=2.3` dans `pyproject.toml`, 2.5.3 dans `uv.lock`), employée par cinq scripts d'`outils/` et par les tests.
- **La graine existe déjà, une par pays, et personne ne la lit.** `graine` est un champ d'identité d'`EtatPays`, entier de [0 ; 2^64[ (`etat/schema.py:138`, bornes l. 148). `etat_initial(parametres, normalisation, *, identifiant, graine)` la reçoit et la pose dans l'état sans rien tirer (`scenarios/initial.py:41-42` et `:262`). L'ordonnanceur la recopie d'un pas au suivant (`moteur/ordonnanceur.py:981`). Le critère F1 (graines {0 ; 1 ; 2^63}, trajectoires identiques au bit) est tenu par `tests/invariants/test_zero.py:729`.
- **L'ADR 0012, D1, prévoyait un autre besoin** : « l'état d'un générateur, s'il en faut un au J3, sera une variable d'état déclarée de son bloc ». Cette disposition vise un générateur tiré pendant les pas.
- **Les bancs du J2 tirent déjà par clé**, hors de `src/` : `tests/invariants/generateur_j2.py:173-175` définit ses tirages comme « fonction pure de (graine, t) », sans rien conserver d'un pas à l'autre.
- **Noms et nature des grandeurs de F2 dans le schéma** (relevé sur `schema.VARIABLES_DES_BLOCS`, 20 variables des blocs ; `EtatPays` a 40 champs) : tableau du point 20. Aucune des sept n'est une position du bilan ni un V^flux.
- **Valeurs de l'état résolu à π\* = 2 %** (appel direct d'`etat_initial`, normalisation de référence) : π^e = 0,02 et r̂\* = 0,01, en « par an, taux de croissance ». Un écart de 0,05 point vaut donc 0,0005 dans l'unité de l'état. T_{F,t−1} = 0,0 sous τ_F = 0 (M33) ; à τ_F = 0,1, `etat_initial` rend un état où T_{F,t−1} = 0,0255.
- **Script de concordance** : 92 labels et 92 balises, aucun écart (`uv run python outils/concordance_spec_moteur.py --strict`). Il n'admet que les radicaux `noyau`, `moteur`, `observation` et les noms de modules de `blocs/` (`outils/concordance_spec_moteur.py:100` et `:959-966`) : un label `eq:scenarios-…` serait refusé aujourd'hui.
- **Familles de refus** : l'ADR 0016 (point 14) range les refus de `scenarios/` sous une racine `RefusDuScenario`, que l'issue #194 doit créer au J4. Elle n'existe pas dans le code (`grep -rn "RefusDuScenario" src --include=*.py`, code 1) ; `EtatStationnaireInexistant` dérive d'`Exception`, les deux autres classes de `ValueError`.
- **Prototype hors dépôt** (`scratchpad/proto_perturbation.py` de la session, non versionné), par appel direct, sans aucun pas : résultats cités aux points 6, 23, 24 et 32.
- **Sources non vérifiées.** La documentation en ligne de Python et de NumPy n'était pas accessible depuis la session (`docs.python.org` et `numpy.org` hors des domaines autorisés). Ce qui est vérifié l'est sur les sources installées : `random.Random.seed` (version 2 par défaut), `random.Random.uniform` (`a + (b - a) * self.random()`), et la docstring de `numpy.random.RandomState` (NumPy 2.5.3), qui réserve à `Generator` « les changements substantiels, améliorations algorithmiques comprises ».

## Décision

### I. Le générateur : un tirage à clé, sans objet générateur

1. **Définition.** Un **tirage à clé** est une fonction pure u(graine, clé), à valeur dans [0 ; 1[ :
   - le message est le texte `nations/scenarios/perturbation/1/<graine>/<clé>`, encodé en UTF-8, où `<graine>` est l'écriture décimale de l'entier et `<clé>` la clé de tirage de la grandeur (point 18) ;
   - h est le SHA-256 du message (`hashlib.sha256`, bibliothèque standard) ;
   - k est l'entier formé par les 53 bits de tête de h (les huit premiers octets lus en gros-boutiste, décalés de 11 bits à droite) ;
   - u = k × 2^−53, par mise à l'échelle exacte (`math.ldexp`), jamais par `**`.
2. **Aucun objet générateur n'existe.** Ni flux séquentiel, ni état de générateur, ni variable de module : la règle « aucun état caché » est tenue par construction. La disposition de l'ADR 0012, D1 (état d'un générateur dans le schéma) n'est pas déclenchée, et cet ADR ne la modifie pas.
3. **Domaine de tirage.** Le préfixe `nations/scenarios/perturbation/1` est une constante nommée du module. Son dernier segment est la version de la dérivation. Tout autre usage futur de la graine d'un pays prend un autre domaine : deux usages ne partagent jamais leurs tirages.
4. **Dépendances.** Le module de perturbation n'importe ni `numpy` ni `random`. Il emploie `hashlib.sha256` (présent dans `hashlib.algorithms_guaranteed`, vérifié), des entiers et des flottants de Python.
5. **Portabilité.** SHA-256 est une arithmétique entière normalisée ; la conversion de k en flottant et sa mise à l'échelle sont exactes (k < 2^53) ; les formes du point 21 n'emploient que +, − et ×, correctement arrondies en double précision. La perturbation ne dépend donc ni de la bibliothèque mathématique du système, ni de NumPy, ni de la version de Python : à état résolu identique, l'état perturbé est identique au bit sur toute plateforme. L'état résolu lui-même (`**`, `math.exp`, `math.log` ; ADR 0015) et les trajectoires restent sous la plateforme de référence de l'ADR 0003.
6. **Vecteur de référence.** u(1, « v_e ») = `0x1.e474c9894f183p-1` (0,946203516017292 ; k = 8 522 643 604 304 259 ; mesuré par deux écritures, `math.ldexp` et `k * 2.0 ** -53`, identiques). Changer la dérivation, le domaine de tirage ou une clé change les états perturbés, donc le verdict de F2 : c'est un changement de résultat final, soumis au mainteneur.

### II. La source de la graine

7. **Une seule source : le champ `graine` de l'`EtatPays` reçu.** La fonction n'a aucun argument de graine. Pour F2, la graine (1 à 10) se donne à `etat_initial(…, graine=k)`, qui la pose dans l'état ; la perturbation l'y lit. Une graine n'a ainsi qu'une maison par pays (invariant 2 de `CLAUDE.md`).
8. **La graine ne change pas.** L'état perturbé porte la graine qui l'a produit, et sa sauvegarde aussi.
9. **L'identifiant n'entre pas dans la clé.** Deux pays de même graine et de même état résolu reçoivent la même perturbation ; renommer un pays ne change pas sa trajectoire (mesuré sur le prototype, identifiants « A » et « B »). La façon de donner des graines distinctes aux pays d'une partie relève du J5.
10. **Le moteur ne lit toujours pas la graine.** Aucun module de `noyau/`, `blocs/`, `moteur/`, `etat/` ni `observation/` ne change. F1 est inchangé.

### III. L'ordre canonique des tirages

11. **Aucun ordre de tirage n'est un contrat.** Chaque tirage ne dépend que de (graine, clé) : ni du rang de la grandeur, ni des autres grandeurs perturbées. Le critère « ordre canonique des tirages » de #235 est tenu sous une forme plus forte. La table du point 18 reste ordonnée pour la lecture et la publication, dans l'ordre du schéma d'état : v^e, W, YD_{t−1}, ti, y_{t−1}, π^e, r̂\*.
12. **Pays.** La perturbation porte sur un pays. Elle ne dépend ni des autres pays, ni de leur nombre, ni de leur ordre. Au J5, un monde se perturbera pays par pays, parcouru dans l'ordre canonique (identifiant, par point de code Unicode) ; le résultat n'en dépendra pas.
13. **Évolution de la liste.** Rétablir T_{F,t−1} quand τ_F > 0 ajoutera une ligne et une clé, sans changer les sept autres tirages. Avec un flux séquentiel, l'insertion décalerait les tirages suivants (mesuré sur `random.Random(1)` : les tirages de π^e et de r̂\* changent).

### IV. Module, signature et refus

14. **Module `nations.scenarios.perturbation`.**
    1. Il importe la bibliothèque standard (`hashlib`, `math`, `dataclasses`, `types`), `nations.etat.schema` et `nations.scenarios.initial` (type `EtatInitial`) ; au besoin `nations.moteur.parametres` pour une annotation. Ni `blocs`, ni l'ordonnanceur, ni `observation` : `IMPORTS_ADMIS` (`tests/unitaires/test_observation.py:314`) ne change pas.
    2. `scenarios/__init__.py`, `stationnaire.py` et `initial.py` ne l'importent pas. `etat_initial` ne change ni de signature ni de corps : elle ne reçoit aucun argument de perturbation.
15. **Signature : `perturber(initial, amplitudes)`**, deux arguments obligatoires, sans valeur par défaut, sans booléen, sans `None` qui choisisse une branche.
    1. `initial` est l'`EtatInitial` rendu par `etat_initial` : la fonction y lit l'état (graine comprise) et τ_F sur la table alignée `initial.parametres.finances_publiques`.
    2. Elle rend un **`EtatPays`**, et non un `EtatInitial` : ce type reste réservé à l'état résolu. L'appelant déroule l'état perturbé avec `initial.parametres`.
    3. L'état rendu est construit par `dataclasses.replace(initial.etat, …)` sur les sept champs : le contrôle complet d'`EtatPays` s'applique (types, domaines, conditions jointes).
    4. Les noms de la fonction, des types et des constantes sont laissés à `coder` dans ces contraintes ; un nom fixé ici peut changer s'il est signalé (ADR 0014, Décision 5).
16. **Fonction pure.** Ni mutation de l'argument, ni variable de module modifiée, ni cache, ni horloge, ni variable d'environnement, ni `hash()` (dont le résultat dépend de `PYTHONHASHSEED` pour les chaînes).
17. **`Amplitudes`** : valeur immuable à trois champs `float` obligatoires.
    - `relative`, en fraction : demi-largeur du facteur multiplicatif. Domaine : fini, 0 ≤ `relative` < 1, de sorte que le facteur reste strictement positif.
    - `pi_e` et `r_hat_etoile`, en « par an, taux de croissance », l'unité de l'état : demi-largeur de l'écart additif. Domaine : fini, ≥ 0.
    - Les amplitudes du critère F2 sont une **constante nommée** du module : (0,001 ; 0,0005 ; 0,0005), soit 0,1 % et 0,05 point. Le type ne porte aucun défaut.
18. **Table fermée des grandeurs perturbées.** Une ligne par grandeur : champ du schéma, clé de tirage, forme (facteur ou écart), champ d'`Amplitudes`. Trois contraintes, tenues par des tests :
    - chaque champ est une variable de `schema.VARIABLES_DES_BLOCS` ; aucune position de `catalogue.NOMS_POSTES`, aucun V^flux, ni `t`, ni `registre_prix`, ni champ d'identité : « aucun stock de bilan perturbé » devient une propriété de la table ;
    - la clé de tirage est une constante propre, égale aujourd'hui au nom du champ ; renommer un champ du schéma ne change pas les tirages ;
    - l'appelant ne peut ni étendre ni restreindre la table.
19. **Refus.**
    1. **τ_F > 0** : refus typé, levé avant tout tirage, tant que T_{F,t−1} n'est pas rétabli dans la table (critère F2 : « à rétablir si τ_F > 0 »). Champs : la condition, la valeur de τ_F, le renvoi à `tab:criteres-j3`.
    2. **Amplitude hors domaine** : refus typé à la construction d'`Amplitudes`, avec le nom du champ et la valeur.
    3. Ces deux classes relèvent de la famille « refus du scénario » (ADR 0016, points 8 et 14). Elles dérivent d'`Exception`, jamais de `ValueError` ni d'`ArretMoteur`, jusqu'à ce que #194 les rattache à `RefusDuScenario` avec les trois classes existantes.
    4. **Valeur perturbée hors du domaine de l'état** (par exemple 1 + π^e ≤ 0) : refusée par la construction d'`EtatPays` (`ValueError`, famille « refus de chargement d'un état », ADR 0016, point 13), sans traduction et sans écrêtage (mesuré sur le prototype).
    5. **Limites déclarées.** La fonction ne vérifie ni t = 0, ni que l'état reçu est bien l'état résolu, ni que l'appelant déroule ensuite avec les tables reçues. Le type de l'argument porte la première intention ; le reste revient à l'appelant.

### V. Grandeurs et lois

20. **Les sept grandeurs** (noms et déclarations relevés dans `src/nations/etat/`) :

    | Grandeur | Champ | Bloc, phase d'écriture | Unité | Nature | Loi | Domaine de l'état |
    |---|---|---|---|---|---|---|
    | v^e | `v_e` | production, 5 | u.v. par pas | anticipation (ventes attendues) | facteur | v^e > 0 |
    | W | `W` | travail, 1 | u.m. par personne et par pas | retard (W_{t−1}) | facteur | W > 0 |
    | YD_{t−1} | `YD_m1` | ménages, 9 | u.m. par pas | retard | facteur | finitude |
    | ti | `ti` | investissement, 5 | fraction | cible ajustée par inertie | facteur | ti > 0 |
    | y_{t−1} | `y_m1` | investissement, 5 | u.v. par pas | retard | facteur | y_{t−1} ≥ 0 |
    | π^e | `pi_e` | banque centrale, 1 | par an | anticipation | écart | 1 + π^e > 0 |
    | r̂\* | `r_hat_etoile` | banque centrale, 1 | par an | estimation de la règle | écart | finitude |

    T_{F,t−1} (`T_F_m1`, investissement, phase 9, retard) est **hors de la table**.
21. **Formes exécutées**, dans cet ordre d'opérations, avec u le tirage de la grandeur et a son amplitude :
    - c = 2u − 1, exact en double précision (vérifié en arithmétique rationnelle sur 91 tirages) ;
    - facteur : x′ = x × (1 + a × c) ;
    - écart : x′ = x + a × c.
22. **Lecture de « U[−ε ; ε] ».** c parcourt une grille de pas 2^−52 sur [−1 ; 1[ : la borne basse est atteinte (k = 0), la borne haute ne l'est pas. Pour une loi continue, l'écart est de probabilité nulle ; il est déclaré, et la spécification l'écrira (point 27).
23. **Ce qui ne change pas** : les 33 autres champs, dont les onze positions, les cinq V^flux, le registre des prix, `t`, l'identifiant, la graine, et les treize autres variables des blocs (IN^vol, pr, K^vol, U, N, N^pa, μ̃, T_{F,t−1}, ϱ̄_L, i_L, i_D, π\*, Y^HS_{t−1}). Mesuré sur le prototype, graine 1 : seuls les sept champs diffèrent, et V^flux = V^stock au bit sur l'état perturbé (`identites.valeur_nette_stock`).
24. **Amplitudes nulles** : l'état rendu est identique au bit à l'état reçu (mesuré). Ce n'est pas une branche du code : le facteur vaut exactement 1,0 et l'écart ±0,0.
25. **T_{F,t−1}** est nul sous τ_F = 0 (M33) ; le refus du point 19.1 garantit que la table n'est jamais appliquée à un état où il compte.

### VI. Concordance et « aucune préparation cachée »

26. **Aucun label `eq:`.** La perturbation n'est pas une règle d'un pas : aucune trajectoire du programme ne l'exécute, seul un essai la compose. Elle suit la règle de P252 pour `scenarios/` (ADR 0015, point 11). Le module renvoie au critère par un commentaire `# tab:criteres-j3, F2`, que le script de concordance ne lit pas. La concordance reste à 92 / 92.
27. **La spécification la décrit en clair**, dans `sec:calibration`, à la suite de `tab:criteres-j3` : dérivation du tirage (point 1), formes (point 21), table des sept grandeurs, amplitudes dans l'unité de l'état, lecture de l'intervalle (point 22), refus à τ_F > 0. `docwriter` l'écrit au rang 8, `macro` valide. Le lien entre ce texte et le code n'est pas mécanique : c'est une limite déclarée (W4).
28. **« Aucune préparation cachée » (ADR 0002, point 6 ; ADR 0015) se lit ainsi :**
    1. `etat_initial` ne perturbe jamais. L'état résolu reste le seul état appelé « état initial résolu » ou « état stationnaire résolu ».
    2. Un état perturbé n'est pas une référence. A1, A2, B1 à B26, F1, le critère S1 (J3) et les références de non-régression partent de l'état résolu. Les bandes de F2 restent centrées sur les valeurs résolues.

       *Annotation du 23/12/2026 (P641, décision du mainteneur ; issue #293 ; ADR 0019 précisé, non remplacé).* Ce point contredisait la ligne H1 de `tab:criteres-j3`, écrite le 15/10/2026 (#107, D11), qui met les moyennes de B1 à B26 des graines de F2 dans les références de non-régression. Le mainteneur a retenu de les inclure, à part. La phrase « les références de non-régression partent de l'état résolu » se lit désormais ainsi :
       - **inchangé** : A1, A2, B1 à B26, F1, le critère S1 (J3), les états de référence (état initial, pas 120 et 720) et les moyennes de la graine 0 partent de l'état résolu ; les bandes de F2 restent centrées sur les valeurs résolues ; un état perturbé n'est ni un état initial de référence, ni le centre d'une bande ;
       - **ajouté** : les moyennes de B1 à B26 des trajectoires des graines 1 à 10 de F2 (J3) sont aussi des valeurs de non-régression, dans une partie distincte des références, étiquetée « état perturbé », qui porte la graine, les amplitudes, le domaine de tirage et le commit (point 28.4). Elles servent à repérer un changement de résultat, jamais à juger une bande ;
       - **conséquence** : changer la dérivation du tirage ou une clé (point 6), ou une amplitude, change aussi cette partie des références, sous le même visa du mainteneur.

       Option écartée : la graine 0 seule. Une trajectoire sans choc partie de l'état résolu y reste (A2) et exerce peu les mécanismes d'ajustement.
    3. La perturbation est recalculable par un tiers à partir de quatre éléments publiés : l'état résolu, la graine, les amplitudes et la dérivation. C'est une transformation déclarée, non une préparation.
    4. Toute publication issue d'un état perturbé cite la graine, les amplitudes, le domaine de tirage et le commit (`docs/exigences.md`, « Un rapport de scénario indique… »).
    5. Le vocabulaire : **état initial perturbé**, jamais « état initial » seul ni « état préparé ».

### VII. Déterminisme et reprise

29. **Deux appels identiques rendent deux états identiques au bit**, quels que soient le processus, `PYTHONHASHSEED`, l'ordre des appels et les autres pays (mesuré dans un même processus ; le test du point 33 l'étend à deux processus).
30. **Aucun résultat existant ne change.** La fonction n'est appelée par aucun chemin existant : empreintes des bancs, sortie d'`outils/etat_stationnaire.py`, verdicts du test zéro et de F1 identiques.

    *Annotation du 23/12/2026 (P641 ; issue #293 ; ADR 0019 précisé, non remplacé).* `outils/regenerer_references.py`, créé par `6c53870`, est le seul script d'`outils/` admis à importer `scenarios.perturbation` : il calcule la partie « état perturbé » des références de non-régression (annotation du point 28.2). L'exemption est nommée dans `test_aucun_module_existant_n_appelle_la_perturbation` (`3b43379`) ; tout autre module de `src/` ou d'`outils/` qui l'importerait fait encore échouer ce test. Aucun résultat existant ne change.
31. **Reprise.** Un état perturbé est un `EtatPays` ordinaire : `VERSION_SCHEMA` reste à 5, aucune marque ne s'ajoute au schéma, et la sauvegarde puis la reprise le rendent à l'identique. Aucun état de générateur n'est à sauvegarder.
32. **Budget.** La perturbation a lieu une fois par scénario, hors d'`executer_pas`. Coût du prototype : 26,8 µs par appel, dont 0,65 µs par tirage (20 000 appels, conteneur de la session ; mesure indicative, hors plateforme de référence).

### VIII. Tests requis au rang 4

33. Tous par **appel direct** de la fonction ; **aucun pas du moteur n'est exécuté depuis un état perturbé avant le rang 5**.
    1. **Déterminisme** : deux appels à même graine identiques au bit sur les 40 champs ; même sortie dans deux sous-processus lancés avec deux valeurs de `PYTHONHASHSEED`.
    2. **Tirage recalculé** : pour les graines {0 ; 1 ; 10 ; 2^63 ; 2^64 − 1} et les sept clés, u égal à sa valeur recalculée en arithmétique exacte par une écriture indépendante (condensé hexadécimal, entier, fraction) ; u dans [0 ; 1[ ; un seul littéral, le vecteur du point 6.
    3. **Table fermée** : les champs perturbés sont exactement les sept du point 20 ; aucun n'est une position, un V^flux, `t`, le registre ni un champ d'identité ; `T_F_m1` n'y figure pas.
    4. **Rien d'autre ne bouge** : les 33 autres champs identiques au bit ; V^flux = `valeur_nette_stock` au bit sur l'état perturbé ; la graine et l'identifiant recopiés.
    5. **Lois, en propriétés** : sur les graines 1 à 10 puis sur un lot plus large, |x′/x − 1| ≤ `relative` et |x′ − x| ≤ amplitude, à quelques ulp déclarés ; moyenne de c proche de 0 à une tolérance écrite avant l'essai.
    6. **Indépendances** : le tirage d'une clé ne dépend pas des autres clés ; dix graines donnent dix états distincts ; l'identifiant est sans effet.
    7. **Amplitudes nulles** : état identique au bit.
    8. **Refus** : τ_F > 0 (table variée, état résolu rendu par `etat_initial`), levé avant tout tirage, d'un type qui n'est pas une `ValueError` ; amplitudes négative, non finie, `relative` ≥ 1, type faux ; valeur perturbée hors du domaine de l'état refusée par `EtatPays`, jamais écrêtée.
    9. **Structure** : le module n'importe ni `random`, ni `numpy`, ni `time`, ni `os`, et n'appelle pas `hash()` ; `initial.py`, `stationnaire.py` et `scenarios/__init__.py` ne l'importent pas ; la signature d'`etat_initial` est inchangée (test existant, `tests/unitaires/test_scenarios_initial.py:109`).
    10. **Liste fermée des modules de `src/` qui tirent** : dans tout `src/nations`, `random`, `secrets`, `numpy.random` et `hashlib` ne sont importés que par les modules d'une liste fermée, réduite à `scenarios.perturbation` (`hashlib`). Ce test étend à tout `src/` ce que deux tests de blocs vérifient déjà (`tests/unitaires/test_finances_publiques.py:605`, `test_menages.py:518`).
    11. **Reprise** : un état perturbé sauvegardé puis rechargé est identique.
    12. **Non-régression** : empreintes des bancs et sortie du script identiques ; F1 vert sans modification.

## Options écartées

- **`numpy.random.Generator` sur PCG64.** `src/` n'importe pas NumPy aujourd'hui : sept tirages par scénario n'en justifient pas l'entrée. Le schéma refuse les scalaires NumPy (`etat/variables.py:88`), ce qui impose des conversions. La docstring de `RandomState` (NumPy 2.5.3) réserve à `Generator` les changements d'algorithme : la suite des valeurs d'une méthode de `Generator` n'est pas un contrat entre versions, et `pyproject.toml` admet toute version à partir de 2.3. Le texte de la politique de compatibilité en ligne n'a pas été vérifié.
- **`numpy.random.RandomState`**, figé par sa garantie de compatibilité : même coût d'entrée de NumPy dans `src/`, pour une interface que NumPy déclare héritée.
- **`random.Random(graine)` en flux séquentiel.** C'est l'option de repli, et la seule autre sérieuse. Trois défauts : l'ordre des tirages devient un contrat, et une insertion décale la suite (point 13) ; un second usage de la même graine rejouerait les mêmes nombres, sauf à dériver une sous-graine, ce qui ramène à une clé ; la stabilité repose sur une garantie de la documentation de Python pour `random()` sous un amorçage compatible, non vérifiée dans cette session.
- **`random.Random` amorcé par une chaîne, un générateur par tirage.** L'amorçage de version 2 passe déjà par SHA-512 (`random.py`, lu) : on empilerait un Mersenne Twister sur un condensé pour en tirer un seul nombre.
- **Générateur séquentiel écrit à la main** (SplitMix64, PCG). Plus de code à éprouver, et les défauts d'un flux séquentiel.
- **`random.uniform` ou `Generator.uniform`.** La transformation affine serait celle de la bibliothèque, hors contrat ; le point 21 l'écrit en clair.
- **État du générateur dans `EtatPays`** (ADR 0012, D1). Sans objet : aucun tirage n'a lieu pendant un pas, et le tirage à clé n'a pas d'état.
- **Graine en argument de la fonction.** Deux maisons pour la graine d'un pays, et un état perturbé qui pourrait porter une autre graine que celle qui l'a produit.
- **Identifiant mêlé à la clé.** Le verdict de F2 dépendrait du nom donné au pays dans l'essai.
- **Argument de perturbation dans `etat_initial`.** C'est un drapeau de mode, et la fonction rendrait sous le type de l'état résolu un état qui ne l'est pas.
- **Rendre un `EtatInitial`**, ou **une fonction enveloppe** (`etat_initial` puis perturbation en un appel). Le premier brouille le type de l'état résolu ; la seconde n'ajoute rien, et les tests ont besoin des deux états.
- **Perturbation dans `tests/`**, comme `echelle` et `choc_pi_e0` (ADR 0015, point 9.8). Le critère écrit avant l'essai la place dans `src/nations/scenarios/` ; l'objectif O1 (« plusieurs graines ») et le simulateur du J4 la réemploieront.
- **Liste des grandeurs en argument.** Un appelant pourrait perturber un stock ; la table fermée l'exclut par construction.
- **Perturber un stock et recalculer V^flux.** Contraire au critère ; l'état ne serait plus sur la variété des identités de l'état résolu.
- **Écrêter une valeur perturbée hors domaine.** Toute borne est déclarée ; un refus dit ce qui se passe.
- **Refus sur T_{F,t−1} ≠ 0 plutôt que sur τ_F > 0.** Le critère porte sur la règle active (τ_F), pas sur une valeur de l'état.
- **Label `eq:scenarios-perturbation`.** Il ouvrirait un radical que le script de concordance n'admet pas, pour une transformation qu'aucun pas n'exécute. Voir W4.
- **Créer `RefusDuScenario` dès cette branche.** C'est le travail de #194 (J4), hors du périmètre fermé de la ligne 15 ter. Voir W5.

## Conséquences

- **Fichiers** (#235, rang 4) : `src/nations/scenarios/perturbation.py` (nouveau) ; ses tests dans `tests/unitaires/` ; docstring de `scenarios/__init__.py` ; docstring du champ `graine` dans `etat/schema.py` (« lue par `scenarios.perturbation` seule », sans changement de schéma). Rien d'autre dans `src/` : le critère commun 1 du plan est tenu.
- **Effet sur les résultats : aucun** au rang 4. Le verdict de F2 (rang 5) est un résultat final nouveau, soumis au mainteneur.
- **Spécification** (rang 8, `docwriter`) : point 27 ; la phrase de la ligne F2 « tirée sur la graine » renvoie au paragraphe nouveau.
- **Annotations à verser à la consignation** (rang 10), datées :
  - ADR 0015, « Ce que l'ADR ne règle pas » : la perturbation de l'état initial est réglée par l'ADR 0019 ;
  - ADR 0016, points 8 et 14 : deux classes s'ajoutent à la famille « refus du scénario » ; #194 les rattache à `RefusDuScenario` (commentaire à porter sur l'issue).
- **`CONTEXT.md`**, à verser à la consignation : « état initial perturbé » (point 28.5), « tirage à clé » (point 1), « domaine de tirage » (point 3).
- **Ce que l'ADR ne règle pas** :
  - d'éventuels tirages pendant les pas (chocs en cours de partie). La forme retenue ne ferme aucune voie : une clé étendue à `t` resterait une fonction de champs déjà dans l'état, comme dans les bancs du J2. La décision reste à prendre, avec son domaine de tirage ;
  - les graines des pays d'une partie (J5) ;
  - le rétablissement de T_{F,t−1} à τ_F > 0, qui modifie le critère F2 et se décide avant tout essai ;
  - les précisions (i) à (iv) de F2 (rang 3) et l'essai lui-même (rang 5) ;
  - les amplitudes d'autres scénarios (J4).

### Points soumis au mainteneur

- **W1** (points 1 à 6) : tirage à clé par SHA-256, sans objet générateur. Option de repli : `random.Random(graine)` séquentiel, dans l'ordre du point 11, toute grandeur nouvelle étant ajoutée en fin de liste. Recommandation : tirage à clé.
- **W2** (points 7 à 9) : graine lue sur l'état, aucun argument de graine ; identifiant hors de la clé. Recommandation : oui.
- **W3** (points 15 et 17) : `perturber(initial, amplitudes)` rend un `EtatPays` ; amplitudes obligatoires, celles de F2 en constante nommée de `scenarios/`. Autre lieu possible de la constante : `tests/`. Recommandation : `scenarios/`, où le critère place la perturbation.
- **W4** (points 26 et 27) : aucun label `eq:`, description en clair dans `sec:calibration`, lien non mécanique déclaré. Autre option : un label `eq:scenarios-perturbation`, avec un radical nouveau dans le script de concordance et dans `CONVENTIONS.md`, § 9. Recommandation : aucun label.
- **W5** (point 19.3) : deux classes de refus dérivées d'`Exception`, rattachées à `RefusDuScenario` par #194. Autre option : créer la racine dès le rang 4, ce qui étend le périmètre de la branche. Recommandation : #194.
- **W6** (point 22) : « U[−ε ; ε] » lu sur la grille de [−ε ; ε[ ; « 0,05 point » lu 0,0005 dans l'unité de l'état. Ce sont des lectures du critère, écrites avant l'essai. Recommandation : les approuver avec les précisions (i) à (iv) du rang 3.
- **W7** (point 6) : vecteur de référence en littéral dans un test ; tout changement de la dérivation relève du visa du mainteneur. Recommandation : oui.
- **W8** (point 33.10) : liste fermée des modules de `src/` qui tirent, tenue par un test sur tout `src/`. Recommandation : oui.
- **W9** : annotations des ADR 0015 et 0016 et entrées de `CONTEXT.md`, à la consignation. Recommandation : oui.

Issues : #235 ; liées : #194, #107 (D2), #176 (F1), #233, #180.

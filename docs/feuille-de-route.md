# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Plafond : 60 000 octets** (P76). Elle porte le périmètre courant, les jalons, les versions, les points ouverts et les décisions récentes. Les règles qui valent encore sont dans `docs/regles.md`, le registre.

**Dernière mise à jour** : 31/12/2026 (`architect`), décisions du rang 2 de la ligne 25 (M57, M58, P747 à P751) et plan détaillé. `main` = `dbda59b` ; branche de travail `claude/titres-et-taux-negatifs`, tête `34a39cf` avant ce commit (§ 1).

**Lignes sorties de la tête** : elles se lisent dans git (`git log -S'<texte>' -- docs/feuille-de-route.md` ; état à la clôture de la version 1 : `git show 60cd01d:docs/feuille-de-route.md` ; même commande à la fusion des lignes 20 (`b653f88`), 21 (`3c68108`), 22 (`70c6b36`), 23 (`ea2c5d9`) et 24 (`dbda59b`), et avant les allègements des 29, 30 et 31/12/2026 (`6f5bd1f`, `d085997`, `4fa9d17` ; `f5f7846` : M39 à M42, M46 à M48, M50 à M52 ; `9c33504` : P727 à P737 ; `34a39cf` : M53 à M56, P702 à P746, dépendances du § 3)). `docs/feuille-de-route-historique.md` (parties A à T) est **figé** depuis le 28/12/2026 (P665, ADR 0021) : il garde le texte de P1 à P659 et de M1 à M38, avec un index par numéro en tête, et sa « Lecture des renvois ».

## 1. Branche de travail en cours

**Ligne 25, titres et taux négatifs** : `claude/titres-et-taux-negatifs`, créée le 31/12/2026 depuis `main` = `dbda59b` (P745) ; **PR #345** (brouillon). Branche 3 du cadrage de la version 2 (§ 2).

**Périmètre fermé** (P745) : **#148**, **#223** et **#248**, élargi par P747 à deux messages au joueur. Fiche T5, `docs/blocs/titres_et_taux_negatifs.md` : décisions au § 8, critères fermés au § 2 (P751). Rangs 0 à 2 **faits** : point d'étape, instruction et avis, décisions (M57, M58, P747 à P751).

| Rang | Tâche et commits | Agent (effort) | Terminé quand |
|---|---|---|---|
| 3 | **Relevé « avant »** (#148) : `outils/releve_titres.py` et son relevé `.json`. **Outil de CS-1 et CS-3** (#223). Un `code:` par issue, puis `tests:` | `coder` (`medium`) ; `audit` | témoins nul et fautif tenus ; seuils du § 1.2 de la fiche retrouvés à 0,01 point près ; `src/` inchangé |
| 4 | **Refus de L et L^CB à l'ouverture** (#148, P749), dans le noyau ; `code:`, `tests:` | `coder` (`medium`) ; `audit` | CT-6 pour ces deux postes ; aucun arrêt nouveau ; empreintes au bit |
| 5 | **Mécanisme** E9 à E11 et **refus des trois titres** (#148, M57, P749) ; `code:`, puis `tests:` : marque d'échec attendu de #148 retirée, `test_bornes_sous_rachat` amendé | `coder` (`high`) ; `audit` (`high`) ; `macro-approfondi` (bloc 9), `monnaie-approfondi` | CT-1 à CT-6, CT-8 à CT-10, J1 ; **visa V1** |
| 6 | **Résolveur** sans dette (#148, P748) : `code:` (résolveur, seconde écriture d'E9 à E11 d'`etat_stationnaire.py`, motifs des outils) ; `tests:` ; `docs:` **republication** ; les trois poussés ensemble | `coder` (`high`) ; `audit` (`high`) ; `macro-approfondi` ; `docwriter` pour la republication | CT-7 ; sortie d'`etat_stationnaire.py` identique à sa référence ; **visa V2** |
| 7 | **Identité de E8 restreinte** (#248, P750) ; `tests:` seul, C219 (v) et son témoin | `coder` (`medium`) ; `audit` ; `monnaie` | CS-2 ; ancien verdict gardé |
| 8 | **Messages** (#223, P747) : dépôts négatifs, baisse programmée ; `code:`, `tests:` | `coder` (`medium`) ; `audit`, `app-review` ; `jeu` relit les phrases | J2 ; aucun refus nouveau ; série et rapport par ailleurs identiques |
| 9 | Outil de CS-1 rejoué, CS-3 publié ; relevé des mesures et empreintes comparés ; relevé `.json` retiré après V1 (`code:`) ; fiches 7, 8, 9 et T2 annotées (`docs:`) | session, `coder` ; `monnaie`, `macro` pour les annotations | chaque écart expliqué |
| 10 | Spécification, un commit par issue, puis PDF ; ADR relus au code | `docwriter` ; `monnaie` et `macro` (bloc 9, état stationnaire) valident ; `architect` | concordance stricte ; diff validé |
| 11 | Revue finale du diff entier, `/code-review`, puis handoff | `audit`, `app-review`, `monnaie`, `macro`, `jeu` ; session | aucun constat bloquant ni majeur ; `controle_handoff.sh` au statut 0, CI verte |

**Ordre imposé**
- **3 avant tout code de `src/`** : le moteur d'avant ne pourra plus tourner (fiche, § 2.5).
- **Le refus des titres jamais avant le mécanisme** : seul, il serait l'option « Arrêt », écartée. Il nomme le poste, donc le test de #148 passerait, et sa marque stricte ferait échouer la batterie.
- **6 après 5** : à B = 0, le pas d'E9 à E11 en vigueur rendrait B négatif, et CT-7 échouerait.

**Préparables en parallèle**, dès le relevé commité : le rang 8 (`leviers/`, `observation/`, `interface/`) avec 4, 5 ou 6 ; le rang 7 (`test_bornes_sous_chocs.py`) avec 5. Jamais 4 avec 5 (`grand_livre.py`) ni 5 avec 6. Une mesure ou une batterie ne vaut que sur un arbre qui ne porte qu'un rang : le plus simple est 3, 4, 8, 5, 7, 6.

**Visas du mainteneur**, au vu du tableau mesuré, avant tout commit du rang (P667)
- **V1** (rang 5) : tableau de CT-9, production et prix quand une dépense coupée est rétablie. Les autres écarts sont validés par `monnaie` et `macro`.
- **V2** (rang 6) : comptes du critère 1 (a) de la fiche T2 (prédits : 6 → 8 et 7 → 9 sur 9), **bornes « B » de `tab:plage-leviers`**, qui bougent aussi, et tout refus levé. Le verdict « non tenue » de M53 reste publié. V2 refusé : rang 6 abandonné, rang 5 gardé.

**Arrêt et retour au mainteneur** : CT-1, CT-4 ou CT-9 manqué (ils remettent l'avis en cause ; fiche, § 5) ; écart à CT-2 ou CT-3 inexpliqué ; état de référence, test zéro ou référence déplacés ; arrêt nouveau du moteur ; valeur du § 1.2 de la fiche non retrouvée à 0,01 point près au rang 3 ; critère à changer (liste fermée) ; seconde reprise `coder` → `audit`.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau : lignes 24 à 19, `git show <SHA>:docs/feuille-de-route.md` à `dbda59b`, `ea2c5d9`, `70c6b36`, `3c68108`, `b653f88` et `60cd01d` ; avant : historique, partie S, § 2.

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 25, en cours | **Titres et taux négatifs**, `claude/titres-et-taux-negatifs` (§ 1) | #148, #223, #248 | branche 3 du cadrage ; avant Dette-2 et tout second levier (P689 ; M54, condition 3) ; décidée (M57, M58), code en cours |
| 26, suivante | **Dette-2** : branche 4 du cadrage | #338 | après la ligne 25 ; **le rappel lit la dette consolidée, non la dette brute** (avis de `macro`, fiche T5, § 6) ; conditions : rang 4 ci-dessous et § 3 ; **point à mi-budget** à sa fusion (P704) |

### Ordre des travaux du J4

Décidé le 29/12/2026 (P689, complété par P693 et P694) ; motifs : `docs/blocs/fermeture_budgetaire.md`, § 5.8 et § 9.1. Il amende, pour le seul levier de taux, « avant les leviers » de M41 (CV-19, #322) et de M44 (CV-15, #148), et « avant le J4 » de P398 (#223). Rang 1, « Taux », fait (M54, #340) ; rang 2, fait (ligne 24, PR #344).

| Rang | Travail | Conditions |
|---|---|---|
| 2, **fait** | Première tranche, étroite (M51, CV-5) : taux directeur, un scénario apparié, rapport en ligne de commande | restent en vigueur : hausse saisie d'au plus **4 points** à π\* = 2 %, alerte dès 3 (P702, P727, P728, P736, P744) ; taux décidé ≥ 0 pour une baisse, contrôlé au moment de l'ordre, au tour en cours seulement (P729, P734, P735). Réglages **provisoires** : aucun verdict de ce critère ni calage n'en est tiré, scénarios rejoués après le rang 6. **À rejouer à chaque réglage du taux, donc aux rangs 4 à 6** (P740) : `outils/critere_15.py` ; avec lui `outils/ecart_de_taux_maintenu.py`, et la phrase « un tiers ou plus » du message de retrait, vraie de peu (part du plus grand écart de prix effacée douze mois après le retrait : 33,5 % au plus bas pour une baisse retirée tard, handoff `0a5ae02` ; suivie par `test_comparaison_appariee.py`) |
| 3, **en cours** | #148, #223, #248 | ligne 25 (§ 1), décidée (M57, M58). **L'outil de CS-1 se rejoue après les rangs 4, 5 et 6** (P751) |
| 4 | Coder Dette-2 (#338) | source de ζ relue (M34) ; #55 étant fermée, #338 porte seule cette condition |
| entre 2 et 5 | Calibration restante (#318) | après la tranche, avant #322 (P693) ; visa |
| 5 | #322 (a_π et a_I) | toutes les pièces retenues dans le moteur ; **critère de marge de stabilité écrit avant l'essai** (P709), 1,90 et 1,38 déclarés déjà connus ; **a_π ≤ 1,38** aux autres réglages en vigueur (critère S1 (J3)), alors que la table admet jusqu'à 1,5 : domaine à revoir ici ; marge rejouée après Dette-2 (non mesurée) ; deux faits contraires sur a_π (fiche T3, § 3.3 et § 6.2) ; A3, A5 et B7 rejugés à chaque réglage |
| 6 | λ_e recalé, une seule fois (P688) | **règle du creux de M37 corrigée avant, par une décision à part du mainteneur, non prise** (M54, condition 10) ; règle de M37 rejouée en entier ; visa |
| 7 | Leviers budgétaires | **d'abord, équilibre 1/2 ≤ R ≤ 2 jugé** (P733) ; #321 (M40, CV-17), avec #89 et #269 ; plage d'usage = domaine garanti, \|Δϱ_L\| ≤ 10 points (P712) ; arrêt ou alerte en jeu à trancher ici ; épargne de l'État affichée ; alerte de rigueur, critère J3 (P751 ; fiche T5, § 2.4 et § 7) |
| 7, en dernier | Levier de cible, **seulement si** les conditions de M32 sont tenues ; sinon reporté sans bloquer le jalon (P694) | #54, #80 et la mesure par taille de choc de #325 ; fin de l'exception P726, au plus tard à la clôture de la version 2 |

### Cadrage de la version 2, simulateur (J4) : validé le 30/12/2026 (P704)

**Nombre de branches : neuf après la ligne 22, une dixième pour le levier de cible s'il s'ouvre, puis la revue de version 2.** Correctifs rapides hors compte ; **toute branche de plus demande une décision du mainteneur**. Repère : 30 fusions au J3 une fois les équations posées (CV-5).

| N° | Branche | Issues |
|---|---|---|
| 1 | ~~Assemblage dans `src/`, durée de vie des leviers ; épargne sensible au taux~~ | #323, #340, #247 : **fusionnée**, PR #341 |
| 2 | ~~Première tranche, montrée au mainteneur~~ | #155, #135, #242 ; #56 (en partie, ouverte) : **fusionnée**, PR #344 |
| 3 | Titres et taux négatifs | #148, #223, #248 : **en cours**, ligne 25 |
| 4 | Dette-2 | #338 |
| 5 | Calibration, règle de taux, puis λ_e | #318, #164, #322, #272 ; règle du creux tranchée avant λ_e ; #342 et #343 (proposé) |
| 6 | Participation ou heures de travail (fiche, puis code) | #46, #246 |
| 7 | Leviers budgétaires | #321, #143, #89, #269 |
| 8 | Refus typés, un seul objet | #194, #197, #199, #201, #202, #227, #120, #283, #251 |
| 9 | Restitutions et scénarios O2 et O3 ; démonstration O5 ; effet après la fin de la partie (P724), hausse retirée peu avant la fin comprise (P742, P746) ; production visée non réalisée au plein emploi (« Autres rattachements ») | #52, #53, #63, #70, #79, #81, #82, #141, #335 |

Les branches 8 et 9 dépassent les trois à cinq issues de `CLAUDE.md` : **dérogation accordée** (P704).

**Calendrier** (P704) : #251, #164 et #46 après la première tranche, condition levée par la PR #344, amendant sur ce point P498 (#251), M41 (CV-18, #164) et M43 (CV-16, #46).

**Point à mi-budget** : à la fusion de la quatrième branche (Dette-2), avant la calibration : la tranche aura été montrée, et c'est par les calages et les verdicts rejugés que le J3 s'était allongé.

**Tri des critères**

| Bloque le jalon | Suivi plus tard, par son issue |
|---|---|
| critères du J4 (§ 6) pour chaque levier **ouvert** : signe attendu, délai, distribution ; démonstration ; avis de `jeu` ; revue d'`app-review` | #80, qui ne bloque que le levier de cible ; relance « gratuite » (fiche T2, critère 7 ; #37) |
| acquis du J3 après chaque changement : test zéro, identités, stabilité, retour à l'équilibre, concordance, coût | #272 : rejugé (M43), sans bloquer s'il reste « non tenu » ; #273 |
| équilibre entre leviers (#56), avant les leviers budgétaires | #165, #333, #47, #48, #266, #245 |
| arrêt nommé de #321 ; #148 et #223 tranchées ; coût de désinflation sous 2,92 après le rang 6 (M37) | #264, #238, #177, #291, #324, #332, reste de #325 |

### Autres rattachements

- **Reste des avis du 30/12/2026** (ADR 0022 ; `jeu`, `monnaie`) : tableau des événements imposés, dès qu'un scénario en comporte ; cible en vigueur et cible à venir, avec le levier de cible.
- **Avant d'ouvrir le levier de couverture des intérêts** (#82 ; branche 7 au plus tôt) : écrire l'énoncé au joueur sur le taux neutre sans couverture (`monnaie`, `jeu`, `docwriter`) ; celui de `sec:banque_centrale-restitution` ne vaut que sous φ = 1 (P719). Passer aussi un essai propre du critère 15 (fiche 8, § 9.6). Sans couverture et à 10 % d'inflation visée, le moteur s'arrête même sans aucun écart de taux, au pas 5 650 (instabilité connue ; `sec:banque_centrale-conditions`).
- **Plein emploi, en branche 9** (#52) : le rapport en donne les mois, pas la production visée non réalisée que demande `tab:travail-restitution` ; l'observation ne lit pas encore `N_etoile`.
- **Après la fin de la partie** (suites de #155, fermée par la PR #344) :
  - avec la branche qui construira le prolongement (la 9, P724), à trancher : le taux revient-il à la règle (avis de `jeu`) ou suit-il le même journal, sans ordre nouveau (ADR 0022, pt 17) ? Mesures de `jeu` : commentaire du 31/12/2026 sur #155 ;
  - avec elle aussi (P742) : hausse retirée peu avant la fin, dont le rebond se lit comme un gain au dernier mois, et même au cumul de production pour une hausse d'un point retirée au tour 112 (+0,03 % au tour 120) ; mesures : § 4, P742, et #89, commentaire du 31/12/2026 (P746) ;
  - avec #143 : point (c) de #155, refus de domaine dans une partie plus longue que 120 tours ;
  - au J7 : assise du score ; avis de `jeu`, **non décidé** : jamais le seul dernier mois, ni la seule consommation (#89).
- **Au cadrage du J5, archétypes de pays** (P712 ; `macro`) : contrôler, pour chaque configuration, que la croissance réelle dépasse le rendement réel après impôt des ménages. Sinon une seconde racine, instable, apparaît (sous 0,8 % de croissance par an environ à π\* = 2 %, 1,15 % à 10 %) et la relance soutenable se réduit.
- **À trancher par le mainteneur, non compris dans P704** : fenêtre de jugement du critère « sans réactivation » après une dépense doublée, qui n'en a pas alors que la réactivation observée survient au tour 124 (`jeu`) ; joindre ou non la ligne 17 de I1, boucle investissement–demande, aux mesures sur le moteur de #272 (`macro`).
- **Ligne « refus typés hors du sentier »** (P316) : #194, #197, #199, #201, #202 et Q-a ; #227, option (i) ; #120 avec #283 (M46).
- **Au plus tard avec les restitutions du J4** (#70, #79, #81, #82) : #335.
- **Au passage** : #177 (P633), #291 (P637), #324 (paquet de partie), #332. **Scénarios appariés** : #269 (P564) avec #56 et #89 ; #273 (P575, P580).

Issues à rédiger plus tard : aucune au 30/12/2026. Créations antérieures : historique, parties S, R, Q, P, O, N et M.

## 3. Issues hors plan

*Relevé du 31/12/2026, après la fusion de la PR #344* : **63 issues ouvertes**, hors PR ; chacune a sa ligne ci-dessous. Lignes des issues fermées : `git show dbda59b:docs/feuille-de-route.md`, § 3 ; même commande à `ea2c5d9` et `70c6b36` ; avant : historique, partie S, § 3, puis parties R, Q, P et O.

| Issue | Objet | Branche prévue | Remarque |
|---|---|---|---|
| #10 | Registre d'exemptions de la concordance | hors plan | aucune exemption prévue |
| #37 | Aucun levier d'offre au socle | J4, au plus tard J7 | M26, M28 ; doit fournir le coût d'une relance, « gratuite » après la partie (M53, D6) ; « Capital » lui est laissée |
| #46, #47, #48 | Okun ; prix administrés ; levier de répartition | J4 (#47 puis J7) | #46 avec #246 ; **#46**, branche 6 (P704, amendant M43) ; #48 : levier envisagé sur la marge normale plutôt que sur la norme salariale (fiche « prix », § 9) |
| #52, #53, #63, #70, #79 | Restitutions et scénarios O2, O3 | J4 | #63 : décomposition du taux d'épargne à quatre termes et un cinquième, l'épargne sensible au taux (#340) ; #70 et #79 complétées par `jeu` le 28/12/2026 (m-34, P679) ; #335 au plus tard avec elles ; #52 : production visée non réalisée au plein emploi (§ 2) |
| #54, #56 | Aller-retour de π\* ; signe net d'une hausse de taux | J4, sans `Closes` | conditions d'ouverture tenues dans les deux issues, relues au cadrage du J4 (P672) ; **#54 : levier de cible en fin de J4, sous conditions (P694)** ; #54 reçoit le point 4 de #242, ratio de sacrifice sous une cible changée (P725) ; **commentaire de `jeu` du 19/12/2026** (critères d'ouverture (a) à (c), P567), à instruire avant le levier de cible ; critère 16 amendé (P697, P699) ; sous M54, hausse brève de la cible « non classée par la lettre » (fiche T3, § 5.5, condition 8) ; #56 ↔ #267 (l. 2147) ; #56 avec #269 ; #56 : critère 15 tenu à π\* = 2 %, φ = 1 (P730 à P732) ; équilibre entre leviers à juger avant la branche 7 (P733) |
| #57 | Crises de crédit sous la règle F | J6 | inchangé |
| #64 | S-ζ hors cible durable | J5 | ≠ #88 (point 4) |
| #78, #89 | Coût de la dette ; stratégie dominante | J4 (#78 puis J6) | #89 dépend de #269 (partie J4 de #88, P564) ; #89 : combinaison de `jeu` ajoutée, baisse d'impôt et de dépense (P691) ; baisse du taux en fin de partie (fiche T3, § 7.7 ; P724) ; taux tenu haut toute la partie, consommation cumulée en hausse (`jeu`, commentaire du 31/12/2026 ; signalé au mainteneur, P741) ; hausse retirée au tour 112, production cumulée positive au tour 120 (P746) ; lire la dette moins l'épargne de l'État (M57 ; `jeu`, `macro`) |
| #80 | Superneutralité (critère 13 de la fiche 8) | hors branche, échec attendu | clause sur la richesse des ménages « non tenue » depuis #340, texte corrigé (P711) ; voie (c) de M32 maintenue ; #241 rattachée (P515) ; #266 ↔ #80 ; **chaque cause mesurée seule et ensemble avant le cadrage du J5 et le levier de cible** (M42) |
| #81, #82 | Restitutions des blocs 8 et 9 | J4 | republication de #81 sous RD et (L) faite (P457) ; #82 restitue la priorité de caisse (#224) ; #81 : taux réel rapporté à la cible à côté du taux réel constaté (M42) ; un seul des deux indicateurs qui font double emploi (M48) ; #82 : ordre effectif des paiements (M44), et texte sans couverture avant son levier (§ 2) |
| #108 | Identifiants Cn et Co | J5 | P46 (a) |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295), avec #283 | option (a) de P82 maintenue ; **maintenue au J4** (M46), test en échec attendu |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4 ; crise au J6 | reçoit l'arrêt de #247, repoussé, non supprimé, par M54 ; #321 ; point (c) de #155 (§ 2) |
| #148 | Titres publics négatifs sous rachat net ; L et L^CB négatifs à l'ouverture | **ligne 25**, rangs 3 à 6 | décidée : M57, P748, P749 ; test en échec attendu jusqu'au rang 5 |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #164 | δ et consommation de capital fixe ; ce que recouvre le « dividende » des entreprises | branche 5, avec #318 (P704, amendant M41) | née de #92 ; `macro` |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de #130 ; plancher du taux des dépôts : laissé ici par avis concordant des experts (fiche T5, § 3.3), non demandé au mainteneur ; montré au joueur dès la ligne 25 (P747) |
| #177 | Concordance : balise d'un label dans le module de son radical | J4, première branche qui ajoute des équations `eq:observation-…` (P633) | non déclenchée par la ligne 24, dont le rapport n'a pas de label (P743) ; le risque décrit y devient réel ; question du mainteneur avant (balises de `moteur/` qui calculeraient des identités `noyau`) |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #227 (P418) |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017) | J5 ou J7 (P394) | `etat/` |
| #223 | Bloc 8 : taux directeur négatif durable ; plancher (P181) | **ligne 25**, rangs 3, 8 et 9 | décidée : M58, aucun plancher ; messages : P747 ; ↔ #88 (point 2), #81 |
| #224 | Bloc 9 : priorité de caisse effective | avant J6 (P399) | `macro` pilote ; restitution par #82 ; ordre effectif écrit dans la spécification par #305 (M44) |
| #227 | Identité cumulée jugée sur son incrément : valeur nette « par les flux » fausse à l'état initial | J4, « refus typés », option (i) (M46) | `macro` ; refus nommé à la construction par les scénarios |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer | hors plan : relecture intégrale avant le J4 (P452) | créée contre la recommandation d'`architect` |
| #245 | BC3 : ancrage des anticipations distinct du gain d'apprentissage | hors plan ; fiche comparative sur décision du mainteneur (rouvrirait M32) | #263 tranchée (M54) ; se reprend avec λ_e, rang 6 (fiche T3, § 1.4) ; mesures versées (M41) |
| #246 | Coefficient d'Okun du modèle | J4, avec #46 | `macro` ; branche 6 (P704) |
| #248 | C219 (v) : identité au bit de M36 rompue à π\* = 0 sous −5 % | **ligne 25**, rang 7 | décidée : P750 ; défaut masqué à λ_e = 2,5 (P525) |
| #251 | Test zéro, B19 : égalités à 10⁻¹² rompues à échelle effondrée | branche 8 (P704, amendant P498) | ADR 0017 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que le mainteneur joint les textes à une session, hors du dépôt | P532, P654 ; serveur de NBER inaccessible (HTTP 403 le 24/12/2026) ; réserve « citations non relues » maintenue ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne** ; #263 étant tranchée, peut s'instruire (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) ; **au J4 après le calage de λ_v et λ_IN (#318)** (M43) ; y joindre les trois critères de stabilité non mesurés sur le moteur (M48) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #283 | Table du cadre : domaines non vérifiés à la construction d'un `Cadre` varié | **J4, « refus typés », avec #120** | née de P616 ; même objet que #120 ; aucune valeur du dépôt ne l'atteint ; deux lectures de la spécification, à trancher alors par le mainteneur |
| #291 | Tests et outils : appels en valeur par défaut d'argument (B008), sept cas | J4, au passage (P637) | priorité faible ; aucun défaut constaté |
| #295 | CI : l'installation de TeX Live se fige jusqu'à la limite de 20 min | **hors plan** (P650) | `enhancement`, `needs-triage` ; cause non établie ; résultats inchangés ; candidate au correctif rapide si elle ne touche que `repo:` |
| #342 | Rattrapage du niveau des prix : « non concluant », creux hors des 720 pas | branche 5 (proposé), rejouée après λ_e | horizon à trancher par le mainteneur (P720) |
| #343 | `mesures_publiees_241_252.py` : ligne de contrôle toujours nulle depuis #340 | branche 5 (proposé) : les racines et les cas du critère S1 (J3) y sont rejugés | née de la revue finale (P722) ; `coder`, `audit` ; avis de `macro` ou de `monnaie` si la liste des cas change |
| #338 | Coder Dette-2 (rappel de dette dans l'impôt des ménages) | **ligne 26**, rang 4 du J4 (M53, P689) | `coder`, `audit`, `docwriter`, `macro` ; critères à valider avant le code ; visa ; forme de b̄(π\*) à fixer d'abord par `architect` ; critères 2 et 8 à réécrire, Dette-2 s'ajoutant désormais à l'épargne sensible au taux (coût attendu 3,18, non 3,08 ; M54) ; assiette du rappel et exigence 3 (a) à relire (fiche T5, § 6) |
| #318 | Calibration restante : dix-sept paramètres sans source | branche 5, **avant #322** (P693, amendant M41) | change des résultats : visa ; → #272, #322 et λ_e |
| #321 | Arrêt nommé à la sortie du domaine garanti de l'investissement | avant les leviers budgétaires du J4 (M40), branche 7 | avis de `jeu` d'abord ; avec #143, #247 ; plage d'usage déjà fixée au domaine garanti, l'arrêt en jeu reste à trancher (P712) |
| #322 | Instruire ensemble a_π et a_I | **rang 5 du J4**, après #338 (M41, amendée par P689) | `monnaie` pilote, `jeu` ; critères écrits avant l'essai, **dont un critère de marge** (P709) ; a_π ≤ 1,38 ; conditions : § 2, rang 5 ; λ_e recalé ensuite, une seule fois (P688), règle du creux corrigée d'abord |
| #324 | Paquet de partie | J4 (M49) | portera le journal des entrées (ADR 0022, pt 15) ; ↔ #222 |
| #333 | Marge de caisse sous choc ; propension totale | J4 (P662) | `macro` |
| #325, #332 | Défauts mineurs différés, première et seconde séance | neuf points de #325 **faits** (PR #334), sans fermeture (P661) ; le reste au fil de l'eau (M52) | #325 porte la mesure du coût d'une désinflation selon sa taille, avant #54 ; certains points demandent un visa |
| #335 | Lier au script d'état stationnaire les niveaux normaux publiés dans les restitutions (ménages, investissement) | au plus tard avec les restitutions du J4 | née de #319 (P681) ; `coder`, `audit` ; aucun résultat changé ; ↔ #70, #79, #81, #82 |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 31/12/2026** (levées, retirées ou transformées : `git show 34a39cf:docs/feuille-de-route.md`, § 3, qui donne les états antérieurs) :
- **tranchée** (M58) : #223 → second levier ; reste à écrire la spécification (rang 10) ;
- **ajoutées** : épargne de l'État (M57) → affichage en branche 7 et règle de #89 ; énoncé sans couverture → levier de couverture des intérêts ; lecture de `N_etoile` par l'observation → restitution du plein emploi (#52) ;
- **maintenue** (M54) : règle du creux de M37 → λ_e ;
- **maintenues** (P689) : #148, #223 et source de ζ → #338 → #322 → λ_e → leviers budgétaires → levier de cible ;
- **maintenue** (P693) : #318 → #322 (a_I est dans les deux) et λ_e ;
- **maintenues** : #318 → #272 ; #335 → restitutions du J4 (#70, #79, #81, #82), au plus tard en même temps ; #325 (taille du choc) et #80 → levier de cible (#54) ; accès aux textes de Ball → #264 ; #283 ↔ #120 ; #88 → #269 → #89 ; #88 (point 2) ↔ #223 ; #267 ↔ #56 ; #266 ↔ #80 ; #264 → M37, M38 ; les listes antérieures (historique, parties R à K) qui ne sont ni levées ni transformées.

## 4. Décisions du mainteneur

M1 à M38, arrêtées du 29/09/2026 au 11/12/2026 : **texte intégral, qui fait foi** : M1 à M34, avec le paragraphe d'introduction (forme canonique `Mn`, décisions de mise en œuvre sans numéro) : historique, partie J, complément du point d'étape après la fusion de la PR #218, § 4 (copié sans modification, P388) ; M35 et M36 : partie J, complément des rangs 0 bis à 3 de la ligne 15 (copié sans modification, P438) ; M37 et M38 : partie Q, complément du rang 1 de la ligne 18 (copié sans modification). Le tableau ci-dessous en est l'index ; ses lignes portent les numéros lus par `outils/concordance_spec_moteur.py` (règle 4). M39 à M56 y sont abrégées ou citées (texte plus long : `git show 34a39cf:docs/feuille-de-route.md`, § 4, pour M53 à M56 ; à `f5f7846` pour M39 à M52) ; réponses mot pour mot de M39 à M52 : `git show 4fa9d17:docs/feuille-de-route.md`, § 4. Une décision postérieure garde ici son texte intégral tant qu'elle n'en est pas sortie.

| N° | Date | Objet | Où elle est consignée |
|---|---|---|---|
| M1 | 29/09/2026 | Nouveau moteur modulaire « v3 », écrit bloc par bloc | ADR 0001, pt 1 |
| M2 | 29/09/2026 | Origine de chaque approche tranchée par le mainteneur, sur fiche | ADR 0001, pt 2 ; ADR 0004, pt 7 |
| M3 | 29/09/2026 | Autres approches bienvenues, appuyées sur des références vérifiées | ADR 0001, pt 3 |
| M4 | 29/09/2026 | Simulateur d'abord ; jeu tour par tour mensuel ensuite | ADR 0001, pt 4 |
| M5 | 29/09/2026 | Interface web, moteur Python serveur ; ligne de commande d'abord | ADR 0001, pt 5 |
| M6 | 29/09/2026 | Dossier `archive/`, strict nécessaire, supprimé au plus tard fin J6 | ADR 0001, pt 6 ; `CONTEXT.md` |
| M7 | 29/09/2026 | Premier jalon économique : économie fermée, un pays | ADR 0001, pt 7 |
| M8 | 29/09/2026 | Spécification en LaTeX (XeLaTeX), forme de la v1.5 | ADR 0001, pt 8 ; ADR 0004 |
| M9 | 29/09/2026 | Trois experts de fond : `macro`, `monnaie`, `jeu` | ADR 0001, pt 9 |
| M10 | 29/09/2026 | On se passe de la v1.7 | ADR 0001, pt 10 |
| M11 | 29/09/2026 | Claude seul sur le dépôt | ADR 0001, pt 11 |
| M12 | 29/09/2026 | Six objectifs du 17/09/2026, fondement de `docs/exigences.md` | ADR 0001, pt 12 |
| M13 | 29/09/2026 | Budget de calcul : au plus 1 ms par pays-semaine | ADR 0001, pt 13 ; ADR 0002 |
| M14 | 29/09/2026 | Code en français, identifiants ASCII | ADR 0001, pt 14 |
| M15 | 29/09/2026 | Cours magistral reporté au jalon J8 | ADR 0001, pt 15 |
| M16 | 29/09/2026 | Plateforme de référence : CI Linux, Python 3.12, `uv.lock` (image courante remplacée par une image épinglée : **M47**) | ADR 0003, pt 4, annoté |
| M17 | 29/09/2026 | Archive intacte ; aucun pays réel associé aux configurations | ADR 0001, pt 6 ; `docs/exigences.md` § 2.9 |
| M18 | 29/09/2026 | Gabarit de fiche comparative validé par le mainteneur (précisée par M20) | `docs/blocs/0000-gabarit.md` |
| M19 | 29/09/2026 | Critères de passage des jalons J1 à J8 | § 6 |
| M20 | 30/09/2026 | Gabarit de fiche validé à l'usage, sur la première fiche | ADR 0004, pt 7 ; `docs/blocs/README.md` |
| M21 | 30/09/2026 | Jalon J1 : fiche « temps et comptabilité » seule d'abord | historique, partie A |
| M22 | 30/09/2026 | Temps et comptabilité : option C, pas mensuel unique, tolérances (point « tolérances » révisé par M35) | `docs/blocs/temps_comptabilite.md` § 8 ; ADR 0005 |
| M23 | 30/09/2026 | Routage du modèle et de l'effort des agents | ADR 0006 ; `docs/agents/routage.md` |
| M24 | 02/10/2026 | Production et stocks : option C, bien unique (lecture (f) révisée par M25) | `docs/blocs/production.md` § 8 ; ADR 0007 |
| M25 | 03/10/2026 | Travail et salaires : option C ; conversion géométrique (G) | `docs/blocs/travail.md` § 8 ; ADR 0008, I |
| M26 | 03/10/2026 | Prix : option M, coût unitaire majoré ; P_t lecture (c) | `docs/blocs/prix.md` § 8 ; ADR 0008, II |
| M27 | 03/10/2026 | Ménages : option C, cible de richesse (clause C26 (ii) **amendée par P697** ; (d), canal rentier seul, **révisée par M54**, codée par #340) | `docs/blocs/menages.md` § 8 |
| M28 | 03/10/2026 | Investissement : option S-ζ, règle de financement F | `docs/blocs/investissement.md` § 8 ; motif précisé de façon prospective par P617 (21/12/2026) |
| M29 | 03/10/2026 | Contrat des phases : écritures d'état en phase 9 | ADR 0009 |
| M30 | 03/10/2026 | Cible π\*_t variable d'état ; facteur Γ^e | ADR 0010 |
| M31 | 04/10/2026 | Banque commerciale : option C (lecture (d), aucun plancher du taux des dépôts : non rouverte, #167) | `docs/blocs/banque.md` § 8 |
| M32 | 04/10/2026 | Banque centrale et anticipations : option C ; C15 défaut connu (cible fixe au J4 **amendée par P694** ; critère 16 **par P697 et P699** ; levier de taux décrit en niveau **par M56** ; absence de plancher **confirmée par M58** ; part θ_CB sous rachat **amendée par M57**) | `docs/blocs/banque_centrale.md` § 8 |
| M33 | 04/10/2026 | État et dette : option C-HS ; A8 ; M^G\* = m × paiements bruts (règle sans cible de dette **révisée par M53**, code à venir ; E9 à E11 sous rachat **amendées par M57**, code à venir) | `docs/blocs/finances_publiques.md` § 8 |
| M34 | 17/11/2026 | Calibration du socle, table T1 ; #163 avant la démonstration J4 (**complétée par M54** : ε = 2,5, codé par #340) | `docs/blocs/calibration.md` § 7 ; PR #162 |
| M35 | 30/11/2026 | Tolérances du noyau, \|r\| ≤ ε × (S + F), révisant M22 sur son point « tolérances » (F d'une contrepartie de règlement **amendée par M45**) | ADR 0017 ; ADR 0005, 0014 et 0016 annotés ; #195, #200 |
| M36 | 30/11/2026 | Encaisse visée du Trésor (E8), forme RD, révisant M33 sur « M^G\* = m × paiements bruts » | ADR 0005, point 13, annoté ; #219, #154 ; fiche 9 § 8 |
| M37 | 02/12/2026 | Réouverture de #163 : source de λ_e = L. Ball (1994), tableau 5.3, borne 2,92 % d'une année ; critères C1 à C6 ; l'ancien verdict reste publié ; M34 inchangée | texte intégral : historique, partie Q, complément du rang 1 de la ligne 18 ; P469 à P475 ; `tab:calibration` |
| M38 | 11/12/2026 | Pic de SR_Y^Ball lu au dernier pas du plateau (lecture C) ; **λ_e porté de 2,7 à 2,5 par an** ; confirmée le 12/12/2026 sous raison corrigée (P533, P534) | texte intégral, avec son annotation : historique, partie Q, complément du rang 1 de la ligne 18 ; #244, #257 à #259 |
| M39 | 23/12/2026 | **Le projet procède par versions** (ADR 0020). Version 1, close : § 9 ; suite indicative, une version par jalon, à confirmer à chaque clôture. **Règle.** | § 9, § 6 ; ADR 0020 |
| M40 | 24/12/2026 | **Leviers budgétaires.** CV-1 : close (M53, M54). CV-17 : refus typé à la sortie du domaine garanti de l'investissement, choix budgétaires compris, avant d'ouvrir ces leviers. CV-20 : poids du taux directeur face au budget jugé sur un critère écrit avant l'essai. *Cas.* | #299, #317 ; #321 ; #56 ; fiche 9 § 8 annotée |
| M41 | 24 et 25/12/2026 | **Calibration.** CV-2 : dix-sept paramètres sans source, à caler au J4 (P693). CV-18 : dividende des entreprises, calibration maintenue. CV-19 : a_π et a_I maintenus, instruits ensemble avant les leviers. CV-21 : λ_e = 2,5 maintenu (M38). CV-50 (25/12) : le coût d'une désinflation dépend un peu de sa taille ; λ_e confirmé. *Cas.* | #300, #318 ; #164 ; #307, #322 ; #245 ; #330, #325 ; CV-19 amendée par P689, CV-18 (échéance) par P704 |
| M42 | 24/12/2026 | **Inflation et cible.** CV-3 : close (M54). CV-22 : effet réel durable de la cible toujours accepté (M32), causes dites non établies, à instruire avant le J5. CV-23 : règle d'endettement (M28) maintenue, son coût écrit, à instruire avant le J5. CV-24 : glissement sur douze mois gardé, effet de base déclaré ; variation mensuelle annualisée affichée au J4. CV-32 : taux réel constaté et taux réel rapporté à la cible, au J4. *Cas.* | #263 ; #307, #80 ; #81, #242 |
| M43 | 24/12/2026 | **Emploi.** CV-16 : texte corrigé ; fiche sur la participation ou les heures de travail en tête du J4. CV-26 : M25 maintenue dans la version 1 ; bande remesurée, sens du critère et option symétrique réexaminés après le calage de λ_v et λ_IN. *Cas.* | #306, #46, #246 ; #272 ; CV-16 (échéance) amendée par P704 |
| M44 | 24/12/2026 | **Caisse et titres de l'État.** CV-29 : M22 maintenue, l'État paie son mois sur sa caisse d'ouverture ; à rouvrir seulement si ce plafond gêne les scénarios du J4, découvert infra-mensuel en première piste. CV-14 : ordre effectif des paiements écrit ; fond à #224. CV-15 : titres négatifs, arrêt ou mécanisme avant les leviers. *Cas.* | #224, #248 ; #305 ; #148 ; CV-15 amendée par P689 |
| M45 | 25/12/2026 | **Tolérance d'une contrepartie de règlement**, CV-47, **amendant M35** sur S1 (a) : pour les lignes 17, 20 et 22, F comprend aussi les stocks d'ouverture des moyens de paiement. ε, S et les autres identités sont inchangés ; aucun résultat ne change. **Règle.** | ADR 0017, annotation du 25/12/2026 ; ADR 0005 et 0014 annotés ; #328 |
| M46 | 24 et 25/12/2026 | **État initial et tables hors domaine.** CV-43, amendée le 25/12 : seize conditions d'existence, la marge de E6 n'étant exigée que si des transferts sont visés. **Règle.** CV-30 : valeur nette « par les flux » fausse, refus au J4. CV-13 : table du cadre à un autre nombre de pas par an, reportée au J4 ; P295 maintenue. *Cas.* | ADR 0015, annotation du 25/12/2026 ; #226 ; #227 ; #120, #283 |
| M47 | 24 et 25/12/2026 | **CI et plateforme de référence.** CV-37, **révisant M16** : image épinglée, changée par une PR dédiée avec tableau avant / après. CV-38, CV-25, CV-48, CV-4 : tests en parallèle ; empreintes des bancs comparées à chaque PR, un écart met au rouge sans bloquer ; alertes lues avant tout handoff ; seul le budget du modèle complet bloque. **Règles.** | ADR 0003 et 0014 annotés ; `docs/agents/handoff.md`, « Lire la CI » ; #311, #312, #309, #329, #297 |
| M48 | 24 et 25/12/2026 | **Critères et essais.** *Cas* : CV-27, trois lignes de I1 à mesurer au J4 ; CV-31, seuil de dette gardé à 0,5 point ; CV-33, deux indicateurs en double, à régler au J4 ; CV-45, critère 16 « tenu, non probant » sous placement raté. **Règles** : CV-44 et CV-46, un essai dont le choc n'a pas lieu échoue ; un banc désaccordé de son état de départ est refusé. | #308, #272 ; #81 ; #330 ; #326, #327 |
| M49 | 24/12/2026 | **Forme du moteur au J4.** CV-34 : le modèle complet, assemblé jusqu'ici dans les tests, le sera dans `src/` ; déplacement contrôlé par les références et les empreintes. CV-35 : les leviers passent par les **entrées du tour** ; durée de vie d'un levier : M55. CV-36 : paquet de partie. **Règles**, mises en forme par l'ADR 0022 (M55, M56, P708). | #323, #324 ; ADR 0014, annotation du 25/12/2026 |
| M50 | 24 et 25/12/2026 | **Spécification.** **Règles** : CV-40, PDF recommité une fois par branche ; CV-49, valeurs qui portent un verdict liées au texte par un test, les autres dans un relevé versionné ; CV-28, portée de P566. *Cas*, corrections de texte : CV-6, CV-8, CV-9, CV-10, CV-12. | ADR 0004 annoté ; #314 ; #301 ; #310 ; #319 ; #302 ; #303 ; #296 |
| M51 | 24/12/2026 | **Organisation.** CV-5 : budget de branches et première tranche étroite (§ 2). CV-7 : registre des règles ; **chaque décision dit si elle crée une règle ou règle un cas**. CV-11, CV-39, CV-41, CV-42 : `git stash` refusé, commit de republication, inventaire de revue filtré, dépendances Python à la main. **Règles.** | `CLAUDE.md` ; ADR 0020 annoté ; #320 ; #304 ; #313 ; #315 ; #11, #14 |
| M52 | 24 et 25/12/2026 | **Conduite de la revue de version 1**, close. *Cas.* | #316, #325 ; #331, #332 ; PR #298 |
| M53 | 29/12/2026 | **Fermeture budgétaire** (#317), **révisant M33** et citant M37 et M38 : « **Dette-2 (Recommended)** ». L'impôt des ménages reçoit un rappel, 5 % par an de l'écart entre la dette publique et une dette visée, fonction de la cible d'inflation ; couverture des intérêts entière. **Dérogation** : exigence 1 (a) manquée, 6 cas tenus sur 9 ; le verdict « non tenue » reste publié et aucun critère ne bouge (P683). Pas encore dans le moteur : M33 le décrit jusqu'au code. **Règle** (contrat technique). | `docs/blocs/fermeture_budgetaire.md`, § 8 et § 9 ; #338 |
| M54 | 30/12/2026 | **Lecture de l'inflation et poids du taux directeur** (#263, #337), **révisant M27** sur (d), **complétant M34** et la condition C14 : « **Cible + épargne (Recommended)** ». Ménages et entreprises lisent toujours la cible ; l'épargne des ménages réagit au taux réel des dépôts (V3, H4), ε = 2,5. Onze conditions (fiche, § 5.5), dont la correction, **par une décision à part**, de la règle du creux de M37 avant le recalage de λ_e. Dans le moteur depuis `24ac60e`. **Règle** (contrat technique). | `docs/blocs/taux_et_anticipations.md`, § 8 et § 9 ; `menages.md`, § 6.3 (C14) et § 8 ; #340 |
| M55 | 30/12/2026 | **Durée de vie d'un levier** (#323), **complétant M49** : « **Maintenue, dans un journal (Recommended)** ». Le journal est hors de l'état ; une entrée de scénario ne vaut qu'un tour. **Règle** (contrat technique). | ADR 0022, pts 11 à 13 |
| M56 | 30/12/2026 | **Levier de taux** (#323), **amendant les textes d'application de M32**, qui décrivaient un niveau : « **Écart, effacement déclaré (Recommended)** ». Effacement précisé par P719. **Règle** (contrat technique). | ADR 0022, pt 14 ; fiche 8, § 9.1, annotée |
| M57 | 31/12/2026 | **Excédent de l'État sans dette** (#148), **amendant M33** (E9 à E11) et, sous rachat, **M32** (part θ_CB). « Que devient l'excédent de l'État quand il n'a plus de dette ? » : « **Garder au Trésor (Recommended)** ». La dette s'arrête à zéro ; le reste devient une **épargne de l'État**, dépensée avant tout nouvel emprunt. Mainteneur prévenu : la production change quand une dépense coupée est rétablie, l'État devant alors tout payer, contre 72 % dans un cas mesuré. Écartées : arrêt ; laisser la dette négative. Code : rang 5. **Règle** (contrat technique). | fiche T5, § 3.1 et § 8 ; ADR 0011, 0014 et 0015 annotés |
| M58 | 31/12/2026 | **Taux directeur sous zéro** (#223), **confirmant M32**, lecture (b). « Le taux directeur peut-il descendre sous zéro sans limite ? » : « **Aucun plancher (Recommended)** ». Limite déclarée du modèle, **à rouvrir quand les billets existeront**. Mainteneur prévenu : l'inflation revient vers la cible, mais avec des taux et un capital irréalistes sous forte rigueur. **Règle** (contrat technique). | fiche T5, § 3.3 et § 8 ; ADR 0022, annoté |

**M40 à M52, revue de version 1** : réponses à l'outil de questions de la session ; sauf mention, l'option recommandée. « CV-n », numéro du constat ; « Règle » : oblige encore après la branche ; « Cas » : règle un point. Fiches et preuves : `git show 5bf7538:docs/revue-de-version.md`, rubrique 3.

**Décisions sans numéro M et points D1 à D13, G1, F2, S1, S2** : historique, partie A, § 4 ; leur état est au registre.

### Décisions P1 à P659

Texte : `docs/feuille-de-route-historique.md`, index par numéro en tête. Ce que chacune vaut aujourd'hui (règle, contrat, cas ou remplacée) : `docs/regles.md`.

### Décisions P660 à P687 (lignes 20 et 21), du 25 au 29/12/2026

Texte et citations : `git show 3c68108:docs/feuille-de-route.md`, § 4 ; ce que chacune vaut : `docs/regles.md`. Celles qui servent encore ici : P661 (#325 reste ouverte), P663 (branche à supprimer), P672 (conditions d'ouverture tenues dans #54 et #56), P683 (critères fermés avant mesure).

### Décisions P688 à P691 (ligne 21, suites de la mesure), 29/12/2026

Texte et citations : `git show 307e24c:docs/feuille-de-route.md`, § 4. Quatre **cas** (#317) : P688, λ_e recalé une seule fois, après #322, la borne de 2,92 étant publiée « non tenue » d'ici là ; P689, ordre des travaux du J4 (§ 2) ; P690, règle de #243 inchangée ; P691, création de #337 et #338.

### Décisions P692 à P701 (ligne 22), 29/12/2026

Texte : `git show 70c6b36:docs/feuille-de-route.md`, § 4 ; questions, réponses citées et options écartées : même commande à `6f5bd1f` (P692 à P699) et `d085997` (P700, P701). Closes avec la ligne 22 : P692, P695, P698, P700 (plafonds de lignes, pour cette seule branche) et P701. Servent encore ici :
- P693 (#318), *cas*, **amendant M41** (CV-2) : les dix-sept paramètres sans source se calent après la première tranche et avant #322.
- P694 (#54), *cas*, **amendant M32** : levier de cible ouvert en dernier au J4, seulement si les conditions de M32 sont tenues (essai d'aller-retour, #54, et les deux critères de `jeu`), sinon reporté sans bloquer le jalon. Les autres conditions portées par #54 (condition (c) du 14/11/2026 ; domaine monotone) ne sont pas levées (P672).
- P696 (#337), *cas* : à l'annulation d'une hausse de taux, rebond d'au plus la moitié de l'effet par étapes, inférieur à l'effet d'un coup, avec un avertissement au joueur (fiche T3, B7).
- P697 (#54), *règle*, **amendant le critère 16 de la fiche 8 (M32) et la clause C26 (ii) (M27)**, et P699, *règle*, **la précisant** : critères fermés, aucun seuil ne bouge après les mesures ; le texte de la fiche T3, § 2.6, fait foi ; le verdict strict du critère 16 reste publié à côté.

### Décisions P702 à P746 (lignes 22 à 24, ouverture de la ligne 25), du 30 au 31/12/2026

Texte, questions, réponses citées et mesures : `git show 34a39cf:docs/feuille-de-route.md`, § 4, qui renvoie aux états antérieurs. Celles qui ne sont pas nommées ici sont closes ou passées dans un ADR, une fiche ou la spécification (`docs/regles.md`). Servent encore ici :
- **P702**, **P727** à **P729**, **P734** à **P737** et **P744** (#56, #242), *règles* (contrats techniques) : levier de taux, cible de 2 % seulement, hausse d'au plus 4 points, alerte dès 3 de niveau d'écart, taux négatif signalé sans arrêter la partie, critère D2 (ADR 0022, annotation du 31/12/2026).
- **P704** (M51, CV-5), *règle* : cadrage de la version 2 (§ 2) ; toute branche de plus demande sa décision.
- **P709** (#340, #322), *règle* pour le critère de marge : #322 l'écrit avant l'essai ; marge conjointe de 1,90 et a_π ≤ 1,38 déjà connus ; un seul recalage de λ_e, plus tard (P688).
- **P712** et **P715** (#340, #321), *règles* (contrats techniques) : |Δϱ_L| ≤ 10 points borne la plage d'usage des leviers budgétaires et choisit la racine (C51 ; fiche T3, § 8) ; arrêt en jeu laissé à la branche 7.
- **P719** (#323), *règle* (contrat technique) : un écart maintenu ne s'efface que sous φ = 1.
- **P723** et **P724** (#155), *règles* : rapport sur 120 tours, lu aux tours 12, 24, 60 et 120 ; avertir d'un écart de taux en place au dernier tour, l'effet après la fin étant calculé en branche 9.
- **P726** (#54), *cas*, **amendant P721** : exception prolongée pour la seule part « cible » de `_a_la_main` (terme : § 2, dernier rang 7).
- **P733** (#56, M40, P672), *règle* : équilibre 1/2 ≤ R ≤ 2 (fiche T3, § 9.5), jugé une fois, à l'ouverture de la branche 7. Manqué ou non lu, rien ne s'ouvre sans accord du mainteneur.
- **P740** (#56), *règle* : critère 15 rejoué après tout réglage qui touche l'effet du taux, au plus tard après le recalage de λ_e ; un échec revient au mainteneur.
- **P741** (#155, #242, #89), *cas* : rapport et levier de taux acceptés ; hausse d'un point tenue 120 mois, consommation cumulée +0,20 %, investissement cumulé −1,22 %, question ouverte de #89.
- **P742** et **P746** (#155, #89), *cas* : hausse retirée peu avant la fin, traitée en branche 9 ; mesures versées à #89 le 31/12/2026.
- **P743** (#242, #177), *règle* : grandeurs du rapport définies par un tableau de la spécification, sans label ni balise.
- **P745** (#148, #223, #248), *cas* : ligne 25 ouverte.

### Décisions P747 à P751 (ligne 25, rang 2), 31/12/2026

Source : outil de questions de la session, rapporté par elle, avec M57 et M58 ; chaque fois l'option recommandée. Portée exacte et suites : fiche T5, § 8.
- **P747** (#223), *règle* (contrat technique), **complétant P728 et P735**, qui est maintenue : montrer dès maintenant le taux des dépôts négatif et alerter sur une baisse programmée trop forte ? « **Oui, dans cette branche (Recommended)** ». Deux messages de plus, sans refus nouveau ; revue d'`app-review` en plus (ADR 0022, annoté).
- **P748** (#148), *règle* (contrat technique) : l'état d'équilibre accepte un État sans dette, avec une épargne ; « **Oui, dans cette branche (Recommended)** ». Commit à part, visa au vu du tableau mesuré ; le verdict « non tenue » de M53 reste publié (ADR 0015, annoté).
- **P749** (#148), *règle* (contrat technique) : refuser, au chargement d'un état, crédit, refinancement et titres des ménages, de la banque et de la banque centrale négatifs ; « **Refuser les cinq (Recommended)** » (ADR 0014, annoté).
- **P750** (#248), *règle* (contrat technique), précisant le critère C219 (v) de M36 : égalité exacte de l'encaisse visée ; « **La restreindre (Recommended)** », aux pas où elle doit tenir (CS-2).
- **P751** (#148, #223, #248), *règle* : critères de la fiche T5, § 2 (CT-1 à CT-10, CS-1 à CS-3, J1 à J3) ; « **Valider la liste (Recommended)** ». Liste fermée. J3 se juge en branche 7 ; l'outil de CS-1 se rejoue après #338, #322 et λ_e. Avec cette liste a été présenté l'avis commun des experts : alerte de rigueur déclenchée à un taux de zéro, sans interdiction.

**Points ouverts au 31/12/2026**, à trancher par le mainteneur sauf mention :
- **visas V1 et V2** de la ligne 25 (§ 1), au vu des tableaux mesurés ;
- **règle du creux de M37** : à corriger avant le recalage de λ_e, rang 6 du J4 (M54, condition 10), citant M37 et M38 ; texte de `monnaie`, écrit avant toute mesure de λ_e aux réglages de #322 (fiche T3, § 6.3) ; avec elle, **reporté de la revue finale de la PR #339** : faire publier « non probant » par l'outil sur A7 (`outils/lecture_inflation.py` ; fiche T3, § 4, note (c)) ;
- **sort du taux après la fin de la partie**, avec la branche 9 (§ 2 ; P742, P746) ;
- **#342** : horizon de l'outil, 720 pas ou 20 demi-vies ;
- **deux points du § 2**, « Autres rattachements », non compris dans P704 : critère « sans réactivation », ligne 17 de I1 ;
- **à confirmer** : dans `c61fdf1`, valeur jointe après la réponse P680, rapport de la masse salariale à la production marginale (condition C52), 0,8 → 0,625 (marge de 0,25, puis de 0,60, M34) ; et lecture du registre, « P668, seule exception à P667 » (handoff `96dace6`, § 3) ;
- **actions du mainteneur** : supprimer la branche distante `claude/bold-maxwell-ptoa7q`, toujours présente le 31/12/2026 (P663) ; vérifier la liste de contournement du ruleset (#14), que l'API ne montre pas ;
- #283 : deux lectures de la spécification, à trancher au J4 ;
- versions (M39) : avant la fin de J6, source des volumes 1 et 2 du cours (J8), rangés dans `archive/`, que M6 supprime. Points pour mémoire, sans décision attendue : `git show f5f7846:docs/feuille-de-route.md`, § 4.

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).

## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). Un jalon qui termine une version (§ 9) est prononcé à la clôture de sa revue de version (M39). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2 : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Texte : `git show 4fa9d17:docs/feuille-de-route.md`, § 6 ; critères : `tab:criteres-j3` | **Prononcé le 25/12/2026**, à la fusion de la revue de version 1 (PR #298, `60cd01d` ; M39), avec ce qui reste ouvert et déclaré : dix-sept paramètres sans source (M41, #318) ; trois verdicts non tenus, E1 et I1-e5 (#80), ligne 4 de I1 (#272) (P649) ; trois lignes de I1 non mesurées sur le moteur (M48, #272) ; citations de Ball non relues (#264). Contrôles de calibration hors de leur bande et déroulé : `git show 34a39cf:docs/feuille-de-route.md`, § 6. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau : `git show 34a39cf:docs/feuille-de-route.md`, § 7, qui donne le commit où lire chacune des PR #294 à #341 ; PR #232 à #290 : historique, partie S, § 7, puis parties R à J.

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/premiere-tranche` | #344 | aucun (ligne 24) | **31/12/2026, 20:13:08 UTC, commit de fusion `dbda59b`** (parents `ea2c5d9`, `0a5ae02`) | Fermées : #155, #135 et #242, et elles seules ; #56 reste ouverte. P723 à P744 ; ADR 0022 annoté. Handoff de fin : `0a5ae02`. Détail : `git show dbda59b:docs/feuille-de-route.md`, § 1, et corps de la PR. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). **Aucune escalade depuis la fusion de la PR #344** ; consultations des lignes 19 à 24 : corps des PR #298, #334, #336, #339, #341 et #344. Lignes antérieures : historique, partie S, § 8, puis parties R à K.

Compteur Fable à la fusion : lignes 19 (hors relecture de fond, P658), 20, 21 et 22, **0 sur 3** chacune ; ligne 23, **1 sur 3** (ADR 0022) ; ligne 24, **0 sur 3**.

## 9. Versions

Le projet procède par versions (M39, 23/12/2026 ; ADR 0020). **Version en cours : la 2**, simulateur (J4), cadrée le 30/12/2026 (P704, § 2) ; la version 1 est close. Suite indicative, à confirmer à chaque clôture : une version par jalon. Un jalon qui termine une version est prononcé à la clôture de sa revue de version, qui tient lieu de sa revue de fond.

| Version | Contenu exploitable | Branches (PR) | SHA de départ | État |
|---|---|---|---|---|
| 1, « socle » (spécification 3.0-socle) | Économie fermée à un pays, pour le mainteneur, les experts et les lecteurs de la spécification : cadre et huit blocs spécifiés et exécutés, état initial résolu, test zéro et critères de J3 jugés, outils de mesure, premières références. Sans levier ni restitution au joueur. | J0 à J3 : PR #7 à #294, soit 51 fusions dans `fdb3fd4..eec04fd` ; revue : ligne 19, PR #298 | `fdb3fd4` | `close (PR #298, 60cd01d)`, le 25/12/2026 |
| 2, « simulateur » (J4) | Leviers ouverts un à un, scénarios appariés, rapports en ligne de commande ; critères du J4 (§ 6). | Lignes 20 à 22 (PR #334, #336, #339), puis neuf branches, dont les lignes 23 et 24 (PR #341 et #344, fusionnées) et la ligne 25, en cours, dix si le levier de cible s'ouvre, et la revue de version (P704, § 2) | `60cd01d` | `en cours` |

**Borne basse de la version 1** (PR #1) et état `achevée, revue à faire` non écrit (P653) : `git show 6f5bd1f:docs/feuille-de-route.md`, § 9. **Coût de sa revue** : ADR 0020, annotation du 25/12/2026.

- **SHA de départ** : commit de fusion qui clôt la version précédente ; pour la première version, premier commit du projet, inclus. Il reste le même pour une nouvelle revue de la version.
- **État**, dans l'ordre (`en correction` seulement s'il y a un plan de correction) :
  - `en cours` ;
  - `achevée, revue à faire` : dernière branche de la version fusionnée ; la revue de version est la branche suivante (§ 2) ;
  - `en revue (PR #n)` ;
  - `en correction (revue : PR #n)` : plan de correction approuvé, ses branches au § 2, une nouvelle revue de version en dernier ; l'état revient ensuite à `achevée, revue à faire` ;
  - `revue faite (PR #n), close à la fusion` : écrit sur la branche de revue, avant sa fusion ;
  - `close (PR #n, <SHA de fusion>)` : SHA ajouté au point d'étape qui suit la fusion ; la version suivante peut être cadrée.

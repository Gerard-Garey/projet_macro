# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Plafond : 60 000 octets** (P76). Elle porte le périmètre courant, les jalons, les versions, les points ouverts et les décisions récentes. Les règles qui valent encore sont dans `docs/regles.md`, le registre.

**Dernière mise à jour** : 02/01/2027 (`architect`), point à mi-budget de la version 2 et ouverture de la ligne 27. `main` = `b0fafec` (fusion de la PR #346, cinq travaux de CI verts) ; branche de travail `claude/calibration-sur-sources`, créée sur ce commit (§ 1).

**Lignes sorties** : elles se lisent dans git (`git log -S'<texte>' -- docs/feuille-de-route.md`). Dernier état avant l'allègement du 02/01/2027 : `git show b0fafec:docs/feuille-de-route.md`, dont la tête donne les SHA des allègements antérieurs. `docs/feuille-de-route-historique.md` (parties A à T) est **figé** depuis le 28/12/2026 (P665, ADR 0021) : il garde le texte de P1 à P659 et de M1 à M38, avec un index par numéro en tête, et sa « Lecture des renvois ».

## 1. Branche de travail en cours

**Ligne 27, calibration sur sources** : `claude/calibration-sur-sources`, créée le 02/01/2027 depuis `main` = `b0fafec` ; **PR #350, en brouillon**. Branche 5 du cadrage de la version 2 (§ 2 ; P770, P772).

**Périmètre fermé** : **#347**, **#318**, **#164**, **#272**, **#343**. Fiche T1, `docs/blocs/calibration.md`.

**Douze paramètres de #318** (P771) : λ_v, λ_IN, σ (stock visé), λ_μ, ψ_ξ, λ_ti, η_r, lv\*, ν_F, t̄u, κ, δ. Hors de la branche : a_π et a_I (#322), U^eq et β (branche 6), τ_H (archétypes du J5).

| Rang | Contenu | Agents | Critère écrit avant l'essai ; visa |
|---|---|---|---|
| 0, **fait** | Point à mi-budget, plan, annotations du coût du noyau seul | `architect` | — |
| 1, **code fait, en audit** | #343, avant tout rejeu : la ligne de contrôle doit pouvoir échouer | `coder`, `audit` ; `macro` si la liste des cas change | un code fautif la fait échouer (D-611) ; visa si une valeur publiée change |
| 2, **en cours** | Protocole écrit avant lecture (fiche T1, § 8 ; P774 à P777). Lecture des sources, dans cet ordre : **δ et κ** (#164), **puis ζ** (#347), car ζ = σ/(ϱ̄_L + δ), σ étant ici l'élasticité de substitution ; puis les dix autres. Ce que recouvre le « dividende » (#164) | `macro-approfondi` ; `monnaie` pour ζ, η_r et lv\* ; `jeu` | définition, zone et fenêtre admises pour chaque paramètre ; règle de P771 pour les douze ; **pour ζ, règle propre (P774), sans lire les résultats de Dette-2** (#347) ; part du coût du capital qui suit le taux du crédit |
| 3 | Table proposée et tableau avant / après prédit, dans la fiche | `macro-approfondi` | **arrêt : décision et visa du mainteneur avant tout changement de valeur** (P772, P668) |
| 4 | Code, un commit par issue et par lot : niveaux (δ, κ, σ, t̄u, lv\*, ν_F), puis ζ, puis vitesses et sensibilités | `coder`, `audit` | prédiction retrouvée à 10⁻⁹ près (P668) ; test zéro, identités, critères S1, S2 et F2 (J3) ; distribution dans [0,2 ; 0,9] (#55) |
| 5 | Rejeu sur la table finale (liste au § 2, « À rejouer ») | `coder`, `audit`, experts | seuils de la fiche T2, § 11, inchangés ; **visa du tableau mesuré** ; références régénérées |
| 6 | #272 : bande à prix figé ; écho sur le moteur complet ; lignes 5, 7 et 11 de I1, la 11 impôts compris | `macro`, `jeu`, `coder` | critère d'écho écrit avant, soumis au mainteneur ; n'arrête rien (M43) |
| 7 | Republication, spécification (dont le libellé de σ, « produits finis », à préciser : P777), fiches, PDF ; revue finale ; handoff | `docwriter` ; `audit`, `app-review`, `/code-review` | fusion |

**Arrêt et retour au mainteneur** : valeur à changer, avant son visa ; critère S1 (J3) manqué ou « non mesurable » ; A3, A5, B4, B5, B7, critère 15 ou exigence du § 11 de la fiche T2 manqué, hors le coût de désinflation ; prédiction non retrouvée ; ligne inexpliquée ; équation ou critère à changer ; seconde reprise `coder` → `audit`. Le coût de désinflation reste publié « non tenu » jusqu'au recalage de λ_e et n'arrête rien (P770).

**Accès aux sources, essai du 02/01/2027 depuis la session cloud.** Téléchargeables : NBER (document de travail 13174, Gilchrist et Zakrajšek ; chapitre de Ball, 1994), BCE (WP 1294), Réserve fédérale (FEDS 2007-25) ; le refus HTTP 403 du NBER, constaté le 24/12/2026 et le 01/01/2027, ne s'est pas reproduit. Refusés par le réseau de la session : Eurostat (δ et κ), CESifo et IMK. Si une source reste inaccessible : valeur gardée, « choix de conception » (P208, P771), et l'issue le dit.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau : ligne 26, `git show b0fafec:docs/feuille-de-route.md` ; lignes 25 à 19, même commande à `1f2c810`, `dbda59b`, `ea2c5d9`, `70c6b36`, `3c68108`, `b653f88` et `60cd01d` ; avant : historique, partie S, § 2.

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 27, en cours | **Calibration sur sources**, `claude/calibration-sur-sources` (§ 1) : branche 5 | #347, #318, #164, #272, #343 | lecture des sources, une seule table, un seul rejeu |
| 28, suivante | Participation ou heures de travail : branche 6 | #46, #246 | fiche comparative, décision du mainteneur (M-n), puis code ; U^eq et β y sont calés ; **avant λ_e** (P770) |
| 29 | Règle de taux, puis λ_e : branche 7 | #322, #342, #264 | rangs 5 et 6 ci-dessous |

### Ordre des travaux du J4

Décidé le 29/12/2026 (P689, complété par P693 et P694, amendé par P770 et P771) ; motifs : `docs/blocs/fermeture_budgetaire.md`, § 5.8 et § 9.1. Il amende, pour le seul levier de taux, « avant les leviers » de M41 (CV-19, #322) et de M44 (CV-15, #148), et « avant le J4 » de P398 (#223). Rang 1, « Taux », fait (M54, #340) ; rang 2, fait (ligne 24, PR #344) ; rang 3, fait (ligne 25, PR #345).

| Rang | Travail | Conditions |
|---|---|---|
| 2, **fait** | Première tranche, étroite (M51, CV-5) : taux directeur, un scénario apparié, rapport en ligne de commande | restent en vigueur : hausse saisie d'au plus **4 points** à π\* = 2 %, alerte dès 3 (P702, P727, P728, P736, P744) ; **marge de 0,10 point avec Dette-2, au lieu de 0,21** (plus bas taux du pire calendrier essayé ; `outils/rappel_de_dette.py`, B3), **à relire à chaque réglage du taux** (P768) ; taux décidé ≥ 0 pour une baisse, contrôlé au moment de l'ordre, au tour en cours seulement (P729, P734, P735). Réglages **provisoires** : aucun verdict de ce critère ni calage n'en est tiré, scénarios rejoués après le rang 6. Message de retrait : « **un quart ou plus** » (plus petite part effacée : 0,313) |
| 3, **fait** | #148, #223, #248 | M57, M58 |
| 4, **fait** | Dette-2 (#338, #348) | ligne 26, PR #346 ; fiche T2, § 11.7 |
| 4 bis, **en cours** | Calibration restante (#318), **ζ rejugé sur ses sources (#347)** | ligne 27 (§ 1) ; visa ; mesures de Dette-2 republiées si une valeur change |
| 4 ter | Participation ou heures (#46, #246) | avant λ_e : elle change le lien entre production et chômage, donc sans doute le coût de désinflation qui cale λ_e (déduit, non mesuré ; P770). Critère sur la fréquence d'un chômage proche de zéro, écrit avant l'essai (#46) |
| 5 | #322 (a_π et a_I), branche 7 | **d'abord, relire Ball (#264)** ; grille et critères écrits avant l'essai : effet à l'impact d'une baisse de cible, écart d'inflation aux tours 60 et 120, profondeur du taux négatif, **marge de stabilité** (P709), 1,90 et 1,38 déclarés déjà connus ; **a_π ≤ 1,38** aux réglages d'avant Dette-2 (critère S1 (J3)), alors que la table admet jusqu'à 1,5 : domaine à revoir ; marge à remesurer ; deux faits contraires sur a_π (fiche T3, § 3.3 et § 6.2) ; A3, A5 et B7 rejugés à chaque réglage ; aucun coefficient choisi d'après R ; visa |
| 6 | λ_e recalé, une seule fois (P688), **en dernier** de la branche 7 | **règle du creux de M37 corrigée avant, par une décision à part du mainteneur, non prise** (M54, condition 10), texte écrit avant toute mesure de λ_e aux réglages de #322 ; code de sortie de `outils/ratio_de_sacrifice.py` (#322, commentaire du 02/01/2027) ; règle de M37 rejouée en entier ; visa. Si elle ne conclut pas : « non tenu », le mainteneur tranche (fiche T3, § 5.5). #342 rejouée ensuite |
| 7 | Leviers budgétaires | **d'abord, équilibre 1/2 ≤ R ≤ 2 jugé** (P733) ; #321 (M40, CV-17), avec #89, #269 et **#349** (arrêt du Trésor quand l'impôt, à barème très bas, ne couvre plus les intérêts : à traiter avant d'ouvrir le barème, la dépense ou la cible) ; plage d'usage = domaine garanti, \|Δϱ_L\| ≤ 10 points (P712) ; arrêt ou alerte en jeu à trancher ici ; épargne de l'État affichée ; **elle avance la reprise, puis le repli**, quand une dépense coupée est rétablie (ci-dessous) ; alerte de rigueur, critère J3 (P751 ; fiche T5, § 2.4 et § 7) |
| 7, en dernier | Levier de cible, **seulement si** les conditions de M32 sont tenues ; sinon reporté sans bloquer le jalon (P694) | #54, #80 et la mesure par taille de choc de #325 ; **avant de l'ouvrir** (`jeu` ; fiche T2, § 11.4) : annoncer au joueur le changement d'impôt **et** le creux de production ; rejuger avec Dette-2 l'aller-retour de la cible (critère 16 amendé, P697, P699) ; fin de l'exception P726, au plus tard à la clôture de la version 2 |

**À rejouer** après la table du rang 4 bis, après le rang 4 ter s'il change le moteur, après #322 et après λ_e (P740, P751, P762, P768) : `outils/critere_15.py`, `outils/ecart_de_taux_maintenu.py`, `outils/rappel_de_dette.py` (A3 à B7, marge de 0,10 point, part effacée, **que suit le texte du message de retrait**), `outils/rigueur_et_taux_negatif.py` (CS-1), `outils/plage_des_leviers.py`, `outils/ratio_de_sacrifice.py` sans puis avec `--grille`, `tests/unitaires/test_comparaison_appariee.py`.

### Cadrage de la version 2, simulateur (J4) : validé le 30/12/2026 (P704), amendé le 02/01/2027 (P770)

**Nombre de branches : dix après la ligne 22, une onzième pour le levier de cible s'il s'ouvre, puis la revue de version 2.** Correctifs rapides hors compte ; **toute branche de plus demande une décision du mainteneur**. Repère : 30 fusions au J3 une fois les équations posées (CV-5). Consommées au 02/01/2027 : **quatre**, sans aucun correctif rapide.

| N° | Branche | Issues |
|---|---|---|
| 1 à 4 | ~~Assemblage et épargne sensible au taux ; première tranche ; titres et taux négatifs ; Dette-2~~ | **fusionnées**, PR #341, #344, #345 et #346 ; #56 reste ouverte |
| 5, en cours | Calibration sur sources | #347, #318, #164, #272, #343 |
| 6 | Participation ou heures de travail (fiche, puis code) | #46, #246 |
| 7 | Règle de taux, puis λ_e ; règle du creux tranchée avant λ_e | #322, #342, #264 |
| 8 | Leviers budgétaires | #321, #349, #143, #89, #269 |
| 9 | Refus typés, un seul objet | #194, #197, #199, #201, #202, #227, #120, #283, #251 |
| 10 | Restitutions et scénarios O2 et O3 ; démonstration O5 ; effet après la fin de la partie (P724), hausse retirée peu avant la fin comprise (P742, P746) ; production visée non réalisée au plein emploi (« Autres rattachements ») | #52, #53, #63, #70, #79, #81, #82, #141, #335 |

**Numéros changés le 02/01/2027.** Un texte antérieur (fiche, ADR, issue) qui dit « branche 7 » désigne les leviers budgétaires, aujourd'hui la 8 ; « branche 8 », les refus typés, aujourd'hui la 9 ; « branche 9 », les restitutions, aujourd'hui la 10.

Les branches 9 et 10 dépassent les trois à cinq issues de `CLAUDE.md` : **dérogation accordée** (P704).

**Calendrier** (P704) : #251, #164 et #46 après la première tranche, condition levée par la PR #344, amendant sur ce point P498 (#251), M41 (CV-18, #164) et M43 (CV-16, #46).

**Point à mi-budget, fait le 02/01/2027** : le contenu tient, non le nombre de branches. Motif de la scission : la branche 5 réunissait sept issues et quatre changements de résultats, et calait λ_e avant la branche 6.

**Tri des critères**

| Bloque le jalon | Suivi plus tard, par son issue |
|---|---|
| critères du J4 (§ 6) pour chaque levier **ouvert** : signe attendu, délai, distribution ; démonstration ; avis de `jeu` ; revue d'`app-review` | #80, qui ne bloque que le levier de cible ; relance « gratuite » (fiche T2, critère 7 ; #37) |
| acquis du J3 après chaque changement : test zéro, identités, stabilité, retour à l'équilibre, concordance, coût | #272 : rejugé (M43), sans bloquer s'il reste « non tenu » ; #273 |
| équilibre entre leviers (#56), avant les leviers budgétaires | #165, #333, #47, #48, #266, #245 |
| arrêt nommé de #321 ; coût de désinflation sous 2,92 après le rang 6 (M37) | #264, #238, #177, #291, #324, #332, reste de #325 |

### Autres rattachements

- **Reste des avis du 30/12/2026** (ADR 0022 ; `jeu`, `monnaie`) : tableau des événements imposés, dès qu'un scénario en comporte ; cible en vigueur et cible à venir, avec le levier de cible.
- **Affichage du rappel de dette, en branche 8** (P758 ; `jeu` ; fiche T2, § 11.4 et 11.5) : ligne d'impôt détaillée, avec « dont part liée à la dette », jamais « rappel » ; barème du joueur affiché inchangé ; montant du tour suivant ; dette visée et φ_b ; dette brute, dette nette de la caisse et leur différence ; bornes des leviers par cible, avec leur motif ; à la saisie d'un levier budgétaire, annoncer la part de l'effort que l'impôt reprendra à un, cinq et dix ans (critère 13), calculée et jamais écrite en dur (`jeu`).
- **À l'ouverture du levier de dépense, en branche 8** (`jeu`) : dire au joueur que la dépense publique n'a qu'un effet de demande, tant que #37 est ouverte.
- **Épargne de l'État, suites de la ligne 25** (M57) :
  - *branche 8 et #89* (`macro`, `coder`) : à remontée de dépense égale, un État qui a une épargne est servi en entier, un État encore endetté ne l'est pas (fiche 9, § 9.5). Valeurs historiques de CT-9 : même fiche ;
  - *J6* (`monnaie`, `macro`) : la banque se refinance alors sans garantie ni limite, et la neutralité du mécanisme en dépend ; L^CB jusqu'à 31 % de son actif à la borne C51, à π\* = 0 (ADR 0011, annotation du 01/01/2027).
- **Au cadrage de la saisie tour par tour** : un ordre futur saisi sans alerte reste muet si la règle baisse ensuite, même ressaisi à l'identique (ADR 0022, annotation du 01/01/2027).
- **Avant d'ouvrir le levier de couverture des intérêts** (#82 ; branche 8 au plus tôt) : écrire l'énoncé au joueur sur le taux neutre sans couverture (`monnaie`, `jeu`, `docwriter`) ; celui de `sec:banque_centrale-restitution` ne vaut que sous φ = 1 (P719). Passer aussi un essai propre du critère 15 (fiche 8, § 9.6). Sans couverture et à 10 % d'inflation visée, la boucle est instable même sans aucun écart de taux (instabilité connue ; `sec:banque_centrale-conditions`). Avec Dette-2 (P768) : un pays réglé pour 2 %, dont la cible est portée au-dessus de 9,1 % environ sans ajuster la dépense, **n'a plus d'état d'arrivée** ; refus ou annonce au joueur à trancher avant l'ouverture. **Rejuger P563** (φ = 0 exclu du jugement dynamique de #88) : son motif, une boucle explosive, est périmé à 2 %, non à 10 % ; P563 tient jusque-là (P769). Au même moment (`monnaie`), rejuger le libellé « dominance budgétaire ».
- **Plein emploi, en branche 10** (#52) : le rapport en donne les mois, pas la production visée non réalisée que demande `tab:travail-restitution` ; l'observation ne lit pas encore `N_etoile`.
- **Après la fin de la partie** (suites de #155, fermée par la PR #344) :
  - avec la branche qui construira le prolongement (la 10, P724), à trancher : le taux revient-il à la règle (avis de `jeu`) ou suit-il le même journal, sans ordre nouveau (ADR 0022, pt 17) ? Mesures de `jeu` : commentaire du 31/12/2026 sur #155 ;
  - avec elle aussi (P742) : hausse retirée peu avant la fin, dont le rebond se lit comme un gain au dernier mois ; mesures : #89, commentaire du 31/12/2026 (P746) ;
  - avec #143 : point (c) de #155, refus de domaine dans une partie plus longue que 120 tours ;
  - au J7 : assise du score ; avis de `jeu`, **non décidé** : jamais le seul dernier mois, ni la seule consommation (#89).
- **Au cadrage du J5, archétypes de pays** : déclarer pour chacun ses leviers de référence, dont dépend sa dette visée (P757) ; et (P712 ; `macro`) contrôler, pour chaque configuration, que la croissance réelle dépasse le rendement réel après impôt des ménages. Sinon une seconde racine, instable, apparaît (sous 0,8 % de croissance par an environ à π\* = 2 %, 1,15 % à 10 %) et la relance soutenable se réduit.
- **À trancher par le mainteneur, non compris dans P704** : fenêtre de jugement du critère « sans réactivation » après une dépense doublée, qui n'en a pas alors que la réactivation observée survient au tour 124 (`jeu`) ; joindre ou non la ligne 17 de I1, boucle investissement–demande, aux mesures sur le moteur de #272 (`macro`).
- **Ligne « refus typés hors du sentier »** (P316) : #194, #197, #199, #201, #202 et Q-a ; #227, option (i) ; #120 avec #283 (M46).
- **Au plus tard avec les restitutions du J4** (#70, #79, #81, #82) : #335.
- **Au passage** : #177 (P633), #291 (P637), #324 (paquet de partie), #332. **Scénarios appariés** : #269 (P564) avec #56 et #89 ; #273 (P575, P580).

Aucune issue proposée en attente.

## 3. Issues hors plan

*Relevé du 02/01/2027, après la fusion de la PR #346* : **61 issues ouvertes**, hors PR ; chacune a sa ligne ci-dessous. Lignes des issues fermées : `git show b0fafec:docs/feuille-de-route.md`, § 3 ; même commande à `1f2c810`, `dbda59b`, `ea2c5d9` et `70c6b36` ; avant : historique, partie S, § 3, puis parties R, Q, P et O.

| Issue | Objet | Branche prévue | Remarque |
|---|---|---|---|
| #10 | Registre d'exemptions de la concordance | hors plan | aucune exemption prévue |
| #37 | Aucun levier d'offre au socle | J4, au plus tard J7 | M26, M28 ; doit fournir le coût d'une relance, « gratuite » après la partie (M53, D6) ; « Capital » lui est laissée ; phrase au joueur en branche 8 (§ 2) |
| #46, #47, #48 | Okun ; prix administrés ; levier de répartition | J4 (#47 puis J7) | #46 avec #246 : branche 6, avant λ_e (P704, amendant M43 ; P770), avec U^eq et β (P771) ; #48 : levier envisagé sur la marge normale plutôt que sur la norme salariale (fiche « prix », § 9) |
| #52, #53, #63, #70, #79 | Restitutions et scénarios O2, O3 | J4 | #63 : décomposition du taux d'épargne à quatre termes et un cinquième, l'épargne sensible au taux (#340) ; #70 et #79 complétées par `jeu` le 28/12/2026 (m-34, P679) ; #335 au plus tard avec elles ; #52 : production visée non réalisée au plein emploi (§ 2) |
| #54, #56 | Aller-retour de π\* ; signe net d'une hausse de taux | J4, sans `Closes` | conditions d'ouverture tenues dans les deux issues, relues au cadrage du J4 (P672) ; **#54 : levier de cible en fin de J4, sous conditions (P694)** ; #54 : ratio de sacrifice sous une cible changée (P725), critères d'ouverture de `jeu` (commentaire du 19/12/2026, P567), critère 16 amendé (P697, P699), hausse brève de la cible « non classée » (fiche T3, § 5.5, condition 8) ; #56 avec #269 ; #56 : critère 15 tenu à π\* = 2 %, φ = 1 (P730 à P732) ; équilibre entre leviers à juger avant la branche 8 (P733) |
| #57 | Crises de crédit sous la règle F | J6 | inchangé |
| #64 | S-ζ hors cible durable | J5 | ≠ #88 (point 4) |
| #78, #89 | Coût de la dette ; stratégie dominante | J4 (#78 puis J6) | #89 dépend de #269 (P564) et reçoit : combinaison de `jeu`, baisse d'impôt et de dépense (P691) ; fin de partie (P724, P742, P746) ; taux tenu haut toute la partie (P741) ; lire la dette moins l'épargne de l'État, et décider avant l'essai si une épargne compte dans un score (M57, P753). Mesures : ses commentaires |
| #80 | Superneutralité (critère 13 de la fiche 8) | hors branche, échec attendu | clause sur la richesse des ménages « non tenue » depuis #340, texte corrigé (P711) ; voie (c) de M32 maintenue ; #241 rattachée (P515) ; #266 ↔ #80 ; **chaque cause mesurée seule et ensemble avant le cadrage du J5 et le levier de cible** (M42) |
| #81, #82 | Restitutions des blocs 8 et 9 | J4 | republication de #81 sous RD et (L) faite (P457) ; #82 restitue la priorité de caisse (#224) ; #81 : taux réel rapporté à la cible à côté du taux réel constaté (M42) ; un seul des deux indicateurs qui font double emploi (M48) ; #82 : ordre effectif des paiements (M44), et texte sans couverture avant son levier (§ 2) |
| #108 | Identifiants Cn et Co | J5 | P46 (a) |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295), avec #283 | option (a) de P82 maintenue ; **maintenue au J4** (M46), test en échec attendu |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4 ; crise au J6 | reçoit l'arrêt de #247, repoussé, non supprimé, par M54 ; #321 ; point (c) de #155 (§ 2) |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #164 | δ et consommation de capital fixe ; ce que recouvre le « dividende » des entreprises | branche 5, rang 2, **avant ζ** | née de #92 ; `macro` ; Eurostat refusé par le réseau de la session cloud le 02/01/2027 (§ 1) : si δ reste sans source, l'issue le dit et reste ouverte ou se ferme sur ce constat visé (P208) |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de #130 ; plancher du taux des dépôts : laissé ici par avis concordant des experts (fiche T5, § 3.3), non demandé au mainteneur ; montré au joueur dès la ligne 25 (P747) |
| #177 | Concordance : balise d'un label dans le module de son radical | J4, première branche qui ajoute des équations `eq:observation-…` (P633) | non déclenchée par la ligne 24, dont le rapport n'a pas de label (P743) ; le risque décrit y devient réel ; question du mainteneur avant (balises de `moteur/` qui calculeraient des identités `noyau`) |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #227 (P418) ; #194 : `RichesseIndefinie` à ajouter aux listes de refus des outils (commentaire du 02/01/2027) |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017) | J5 ou J7 (P394) | `etat/` |
| #224 | Bloc 9 : priorité de caisse effective | avant J6 (P399) | `macro` pilote ; restitution par #82 ; ordre effectif écrit dans la spécification par #305 (M44) |
| #227 | Identité cumulée jugée sur son incrément : valeur nette « par les flux » fausse à l'état initial | J4, « refus typés », option (i) (M46) | `macro` ; refus nommé à la construction par les scénarios |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer | hors plan : relecture intégrale avant le J4 (P452) | créée contre la recommandation d'`architect` |
| #245 | BC3 : ancrage des anticipations distinct du gain d'apprentissage | hors plan ; fiche comparative sur décision du mainteneur (rouvrirait M32) | #263 tranchée (M54) ; se reprend avec λ_e, rang 6 (fiche T3, § 1.4) ; mesures versées (M41) |
| #246 | Coefficient d'Okun du modèle | J4, avec #46 | `macro` ; branche 6, avant λ_e (P770) : Ball applique un coefficient de 2, contre 1,1 ici |
| #251 | Test zéro, B19 : égalités à 10⁻¹² rompues à échelle effondrée | branche 9 (P704, amendant P498) | ADR 0017 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **branche 7, en premier** (P770) | P532, P654 ; le chapitre de 1994 (tableau 5.3) est lisible depuis une session cloud (02/01/2027), le document de 1993 (w4306) est une image numérisée, à lire page par page ; réserve « citations non relues » maintenue jusque-là ; → règle du creux, M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne** ; #263 étant tranchée, peut s'instruire (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | **branche 5, rang 6** ; échec attendu maintenu si elle reste non tenue (M43) ; écho avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) ; **au J4 après le calage de λ_v et λ_IN (#318)** (M43) ; y joindre les trois critères de stabilité non mesurés sur le moteur (M48) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #283 | Table du cadre : domaines non vérifiés à la construction d'un `Cadre` varié | **J4, « refus typés », avec #120** | née de P616 ; même objet que #120 ; aucune valeur du dépôt ne l'atteint ; deux lectures de la spécification, à trancher alors par le mainteneur |
| #291 | Tests et outils : appels en valeur par défaut d'argument (B008), sept cas | J4, au passage (P637) | priorité faible ; aucun défaut constaté |
| #295 | CI : l'installation de TeX Live se fige jusqu'à la limite de 20 min | **hors plan** (P650) | `enhancement`, `needs-triage` ; cause non établie ; résultats inchangés ; candidate au correctif rapide si elle ne touche que `repo:` |
| #342 | Rattrapage du niveau des prix : creux hors des 720 pas | branche 7, rejouée après λ_e | **constat périmé depuis Dette-2** : l'outil rend « reproduit », creux au pas 611 (remesuré le 02/01/2027 ; P769). Aucune décision d'horizon à prendre, sauf si λ_e le remet en cause ; se ferme alors, ou sur nouvelle décision (P720) |
| #343 | `mesures_publiees_241_252.py` : ligne de contrôle toujours nulle depuis #340 | **branche 5, rang 1** | née de la revue finale (P722) ; `coder`, `audit` ; avis de `macro` ou de `monnaie` si la liste des cas change |
| #347 | Rejuger ζ sur ses sources | **branche 5, rang 2, après δ** | `macro` pilote, `monnaie` ; ζ ne fait pas partie des douze paramètres de P771 : règle de choix propre, écrite avant l'essai, **sans lire les résultats de Dette-2** ; si ζ change : visa, mesures de Dette-2 republiées ; l'issue note une citation à corriger (FEDS 2007-25, fiche T1, § 3.2) |
| #349 | Arrêt du Trésor quand l'impôt, à barème très bas, ne couvre plus les intérêts | **branche 8**, avec #321, avant d'ouvrir le barème, la dépense ou la cible | née de la revue finale de la PR #346 (P773) ; `macro` pilote, `monnaie`, `jeu` ; hors d'atteinte aujourd'hui ; M33 et M36 touchées si une équation change ; ↔ #224, #89 ; numéro à ajouter à la spécification, « Intérêts impayables » |
| #318 | Calibration restante : dix-sept paramètres sans source | branche 5, rang 2 : **douze** (P771, amendant P693) | les cinq autres : a_π et a_I, #322 ; U^eq et β, #46 ; τ_H, archétypes du J5. Change des résultats : visa ; → #322 et λ_e |
| #321 | Arrêt nommé à la sortie du domaine garanti de l'investissement | avant les leviers budgétaires du J4 (M40), branche 8 | avis de `jeu` d'abord ; avec #349, #143, #247 ; plage d'usage déjà fixée au domaine garanti, l'arrêt en jeu reste à trancher (P712) |
| #322 | Instruire ensemble a_π et a_I | **branche 7**, rang 5 du J4 (M41, amendée par P689) | `monnaie` pilote, `jeu` ; critères et conditions : § 2, rangs 5 et 6 ; commentaire du 02/01/2027 sur le code de sortie de l'outil du ratio de sacrifice |
| #324 | Paquet de partie | J4 (M49) | portera le journal des entrées (ADR 0022, pt 15) ; ↔ #222 |
| #333 | Marge de caisse sous choc ; propension totale | J4 (P662) | `macro` |
| #325, #332 | Défauts mineurs différés, première et seconde séance | neuf points de #325 **faits** (PR #334), sans fermeture (P661) ; le reste au fil de l'eau (M52) | #325 porte la mesure du coût d'une désinflation selon sa taille, avant #54 ; certains points demandent un visa |
| #335 | Lier au script d'état stationnaire les niveaux normaux publiés dans les restitutions (ménages, investissement) | au plus tard avec les restitutions du J4 | née de #319 (P681) ; `coder`, `audit` ; aucun résultat changé ; ↔ #70, #79, #81, #82 |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 02/01/2027** (états antérieurs : `git show b0fafec:docs/feuille-de-route.md`, § 3) :
- **ajoutées** : #343 → rejeux de la branche 5 ; δ et κ (#164) → ζ (#347) ; #46 et #246 → #322 et λ_e ; #264 → règle du creux ; #349 → leviers budgétaires et levier de cible ; accès à Eurostat → δ et κ ;
- **levées** : Dette-2 (#338) → #322 ; accès aux textes de Ball → #264 ;
- **maintenues** : #318 et #347 → #322 ; règle du creux de M37 → λ_e ; #322 → λ_e → leviers budgétaires → levier de cible (#54) ; critère 16 rejugé avec Dette-2, #325 (taille du choc) et #80 → levier de cible ; #318 (λ_v, λ_IN) → #272 ; leviers de référence et τ_H → archétypes du J5 ; épargne de l'État (M57) → affichage en branche 8 et règle de #89 ; énoncé sans couverture → levier de couverture des intérêts ; lecture de `N_etoile` par l'observation → restitution du plein emploi (#52) ; #335 → restitutions du J4, au plus tard en même temps ; #283 ↔ #120 ; #269 → #89 ; #267 ↔ #56 ; #266 ↔ #80 ; les listes antérieures (historique, parties R à K) qui ne sont ni levées ni transformées.

## 4. Décisions du mainteneur

M1 à M38, arrêtées du 29/09/2026 au 11/12/2026 : **texte intégral, qui fait foi** : historique, partie J, complément du point d'étape après la fusion de la PR #218, § 4 (M1 à M34) et complément des rangs 0 bis à 3 de la ligne 15 (M35, M36) ; partie Q, complément du rang 1 de la ligne 18 (M37, M38). Le tableau ci-dessous en est l'index ; ses lignes portent les numéros lus par `outils/concordance_spec_moteur.py` (règle 4). M39 à M58 y sont abrégées. Texte plus long : `git show <SHA>:docs/feuille-de-route.md`, § 4, à `b0fafec` (M40 à M58), `34a39cf` (M53 à M56) et `f5f7846` (M39 à M52) ; réponses mot pour mot de M39 à M52 : à `4fa9d17`. Une décision postérieure garde ici son texte intégral tant qu'elle n'en est pas sortie.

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
| M33 | 04/10/2026 | État et dette : option C-HS ; A8 ; M^G\* = m × paiements bruts (règle sans cible de dette **révisée par M53**, codée par #338 ; E9 à E11 sous rachat **amendées par M57**, `91c70ed`) | `docs/blocs/finances_publiques.md` § 8 |
| M34 | 17/11/2026 | Calibration du socle, table T1 ; #163 avant la démonstration J4 (**complétée par M54** : ε = 2,5, codé par #340) | `docs/blocs/calibration.md` § 7 ; PR #162 |
| M35 | 30/11/2026 | Tolérances du noyau, \|r\| ≤ ε × (S + F), révisant M22 sur son point « tolérances » (F d'une contrepartie de règlement **amendée par M45**) | ADR 0017 ; ADR 0005, 0014 et 0016 annotés ; #195, #200 |
| M36 | 30/11/2026 | Encaisse visée du Trésor (E8), forme RD, révisant M33 sur « M^G\* = m × paiements bruts » | ADR 0005, point 13, annoté ; #219, #154 ; fiche 9 § 8 |
| M37 | 02/12/2026 | Réouverture de #163 : source de λ_e = L. Ball (1994), tableau 5.3, borne 2,92 % d'une année ; critères C1 à C6 ; l'ancien verdict reste publié ; M34 inchangée | texte intégral : historique, partie Q, complément du rang 1 de la ligne 18 ; P469 à P475 ; `tab:calibration` |
| M38 | 11/12/2026 | Pic de SR_Y^Ball lu au dernier pas du plateau (lecture C) ; **λ_e porté de 2,7 à 2,5 par an** ; confirmée le 12/12/2026 sous raison corrigée (P533, P534) | texte intégral, avec son annotation : historique, partie Q, complément du rang 1 de la ligne 18 ; #244, #257 à #259 |
| M39 | 23/12/2026 | **Le projet procède par versions** (ADR 0020). Version 1, close : § 9 ; suite indicative, une version par jalon, à confirmer à chaque clôture. **Règle.** | § 9, § 6 ; ADR 0020 |
| M40 | 24/12/2026 | **Leviers budgétaires** : refus typé à la sortie du domaine garanti de l'investissement avant de les ouvrir (CV-17) ; poids du taux face au budget, critère écrit avant l'essai (CV-20). *Cas.* | #299, #317 ; #321 ; #56 ; fiche 9 § 8 annotée |
| M41 | 24 et 25/12/2026 | **Calibration** : dix-sept paramètres sans source à caler au J4 (CV-2) ; dividende des entreprises (CV-18) ; a_π et a_I instruits ensemble (CV-19) ; λ_e = 2,5 (CV-21, CV-50). *Cas.* | #300, #318 ; #164 ; #307, #322 ; #245 ; #330, #325 ; CV-2 amendée par P693 et P771, CV-19 par P689, CV-18 (échéance) par P704 |
| M42 | 24/12/2026 | **Inflation et cible** : effet réel durable de la cible accepté, causes à instruire avant le J5 (CV-22) ; règle d'endettement, son coût (CV-23) ; glissement sur douze mois et variation mensuelle annualisée (CV-24) ; deux taux réels affichés (CV-32). *Cas.* | #263 ; #307, #80 ; #81, #242 |
| M43 | 24/12/2026 | **Emploi** : fiche sur la participation ou les heures (CV-16) ; M25 maintenue, bande du cycle des stocks remesurée après le calage de λ_v et λ_IN (CV-26). *Cas.* | #306, #46, #246 ; #272 ; CV-16 (échéance) amendée par P704, puis P770 |
| M44 | 24/12/2026 | **Caisse et titres de l'État** : l'État paie son mois sur sa caisse d'ouverture, à rouvrir si ce plafond gêne les scénarios du J4 (CV-29) ; ordre des paiements (CV-14) ; titres négatifs (CV-15). *Cas.* | #224, #248 ; #305 ; #148 ; CV-15 amendée par P689 |
| M45 | 25/12/2026 | **Tolérance d'une contrepartie de règlement** (CV-47), **amendant M35**, lignes 17, 20 et 22. **Règle.** | ADR 0017, annotation du 25/12/2026 ; ADR 0005 et 0014 annotés ; #328 |
| M46 | 24 et 25/12/2026 | **État initial et tables hors domaine** : seize conditions d'existence (CV-43), **règle** ; valeur nette « par les flux », table du cadre à un autre nombre de pas (CV-30, CV-13), *cas.* | ADR 0015, annotation du 25/12/2026 ; #226 ; #227 ; #120, #283 |
| M47 | 24 et 25/12/2026 | **CI et plateforme de référence**, **révisant M16** : image épinglée, tests en parallèle, empreintes des bancs comparées, alertes lues avant tout handoff ; seul le budget du modèle complet bloque. **Règles.** | ADR 0003 et 0014 annotés ; `docs/agents/handoff.md`, « Lire la CI » ; #311, #312, #309, #329, #297 |
| M48 | 24 et 25/12/2026 | **Critères et essais** : un essai dont le choc n'a pas lieu échoue, un banc désaccordé est refusé (CV-44, CV-46), **règles** ; CV-27, CV-31, CV-33 et CV-45, *cas.* | #308, #272 ; #81 ; #330 ; #326, #327 |
| M49 | 24/12/2026 | **Forme du moteur au J4** : modèle assemblé dans `src/`, leviers par les entrées du tour, paquet de partie (CV-34 à CV-36). **Règles**, mises en forme par l'ADR 0022. | #323, #324 ; ADR 0014, annotation du 25/12/2026 |
| M50 | 24 et 25/12/2026 | **Spécification** : PDF une fois par branche (CV-40), valeurs qui portent un verdict liées au texte (CV-49), portée de P566 (CV-28), **règles** ; corrections de texte, *cas.* | ADR 0004 annoté ; #314 ; #301 ; #310 ; #319 ; #302 ; #303 ; #296 |
| M51 | 24/12/2026 | **Organisation** : budget de branches (CV-5), registre des règles (CV-7), `git stash` refusé, commit de republication, inventaire de revue filtré, dépendances à la main. **Règles.** | `CLAUDE.md` ; ADR 0020 annoté ; #320 ; #304 ; #313 ; #315 ; #11, #14 |
| M52 | 24 et 25/12/2026 | **Conduite de la revue de version 1**, close. *Cas.* | #316, #325 ; #331, #332 ; PR #298 |
| M53 | 29/12/2026 | **Fermeture budgétaire** (#317), **révisant M33**, citant M37 et M38 : rappel de dette dans l'impôt des ménages (Dette-2). Dérogation : exigence 1 (a) manquée, 6 cas sur 9, verdict « non tenue » toujours publié (P683). Leviers de référence **complétés par P757**. Codée, `e25dd76`. **Règle** (contrat technique). | `docs/blocs/fermeture_budgetaire.md`, § 8 et § 9 ; #338 |
| M54 | 30/12/2026 | **Lecture de l'inflation et poids du taux directeur** (#263, #337), **révisant M27** sur (d), **complétant M34** et C14 : cible lue par tous, épargne sensible au taux réel des dépôts, ε = 2,5. Onze conditions, dont la règle du creux de M37 corrigée **par une décision à part** avant λ_e. Codée, `24ac60e`. **Règle** (contrat technique). | `docs/blocs/taux_et_anticipations.md`, § 8 et § 9 ; `menages.md`, § 6.3 (C14) et § 8 ; #340 |
| M55 | 30/12/2026 | **Durée de vie d'un levier** (#323), **complétant M49** : maintenu, dans un journal hors de l'état. **Règle** (contrat technique). | ADR 0022, pts 11 à 13 |
| M56 | 30/12/2026 | **Levier de taux** (#323), **amendant les textes d'application de M32** : un écart à la règle, effacement déclaré, précisé par P719. **Règle** (contrat technique). | ADR 0022, pt 14 ; fiche 8, § 9.1, annotée |
| M57 | 31/12/2026 | **Excédent de l'État sans dette** (#148), **amendant M33** (E9 à E11) et, sous rachat, **M32** (part θ_CB) : la dette s'arrête à zéro, le reste devient une épargne de l'État. **Règle** (contrat technique). | fiche T5, § 3.1 et § 8 ; ADR 0011, 0014 et 0015 annotés |
| M58 | 31/12/2026 | **Taux directeur sous zéro** (#223), **confirmant M32**, lecture (b) : aucun plancher, **à rouvrir quand les billets existeront**. **Règle** (contrat technique). | fiche T5, § 3.3 et § 8 ; ADR 0022, annoté |

**M40 à M52, revue de version 1** : réponses à l'outil de questions de la session ; sauf mention, l'option recommandée. « CV-n », numéro du constat ; « Règle » : oblige encore après la branche ; « Cas » : règle un point. Fiches et preuves : `git show 5bf7538:docs/revue-de-version.md`, rubrique 3.

**Décisions sans numéro M et points D1 à D13, G1, F2, S1, S2** : historique, partie A, § 4 ; leur état est au registre.

### Décisions P1 à P659

Texte : `docs/feuille-de-route-historique.md`, index par numéro en tête. Ce que chacune vaut aujourd'hui (règle, contrat, cas ou remplacée) : `docs/regles.md`.

### Décisions P660 à P687 (lignes 20 et 21), du 25 au 29/12/2026

Texte et citations : `git show 3c68108:docs/feuille-de-route.md`, § 4 ; ce que chacune vaut : `docs/regles.md`. Celles qui servent encore ici : P661 (#325 reste ouverte), P663 (branche à supprimer), P672 (conditions d'ouverture tenues dans #54 et #56), P683 (critères fermés avant mesure).

### Décisions P688 à P691 (ligne 21, suites de la mesure), 29/12/2026

Texte et citations : `git show 307e24c:docs/feuille-de-route.md`, § 4. Quatre **cas** (#317) : P688, λ_e recalé une seule fois, après #322, la borne de 2,92 étant publiée « non tenue » d'ici là ; P689, ordre des travaux du J4 (§ 2) ; P690, règle de #243 inchangée ; P691, création de #337 et #338.

### Décisions P692 à P701 (ligne 22), 29/12/2026

Texte : `git show 70c6b36:docs/feuille-de-route.md`, § 4 ; questions, réponses citées et options écartées : même commande à `6f5bd1f` (P692 à P699) et `d085997` (P700, P701). Closes avec la ligne 22 : P692, P695, P698, P700 (plafonds de lignes, pour cette seule branche) et P701. Critère 16 (P697, P699) et rebond au retrait (P696) : fiche T3, § 2. Servent encore ici :
- P693 (#318), *cas*, **amendant M41** (CV-2) : calage des paramètres sans source après la première tranche et avant #322. **Amendée par P771** (douze paramètres).
- P694 (#54), *cas*, **amendant M32** : levier de cible ouvert en dernier au J4, seulement si les conditions de M32 sont tenues (essai d'aller-retour, #54, et les deux critères de `jeu`), sinon reporté sans bloquer le jalon. Les autres conditions portées par #54 (condition (c) du 14/11/2026 ; domaine monotone) ne sont pas levées (P672).

### Décisions P702 à P746 (lignes 22 à 24, ouverture de la ligne 25), du 30 au 31/12/2026

Texte, questions, réponses citées et mesures : `git show 34a39cf:docs/feuille-de-route.md`, § 4, qui renvoie aux états antérieurs. Celles qui ne sont pas nommées ici sont closes, ou se lisent par `docs/regles.md` : en partie 1, P709, P723, P724, P733, P740 et P743 ; en partie 3, P712, P715 et P719, entre autres. Servent encore ici :
- **P702**, **P727** à **P729**, **P734** à **P737** et **P744** (#56, #242), *règles* (contrats techniques) : levier de taux, cible de 2 % seulement, hausse d'au plus 4 points, alerte dès 3 de niveau d'écart, taux négatif signalé sans arrêter la partie, critère D2 (ADR 0022, annotation du 31/12/2026).
- **P704** (M51, CV-5), *règle*, **amendée par P770** : cadrage de la version 2 (§ 2) ; toute branche de plus demande sa décision.
- **P726** (#54), *cas*, **amendant P721** : exception prolongée pour la seule part « cible » de `_a_la_main` (terme : § 2, dernier rang 7).

### Décisions P747 à P754 (ligne 25), 31/12/2026 et 01/01/2027

Texte, questions et réponses citées : `git show 1f2c810:docs/feuille-de-route.md`, § 4 ; fiche T5, § 8. Règle P751 : `docs/regles.md`, partie 1 ; contrats P747 à P750 : partie 3 ; P752 à P754, cas clos.

### Décisions P755 à P769 (ligne 26), 01 et 02/01/2027

Texte : `git show b0fafec:docs/feuille-de-route.md`, § 4, qui donne les SHA des questions et réponses citées. Closes avec la ligne 26 : P759, P760, P765, P768. Servent encore ici :
- **P755** (#347), *cas* : ζ = 8, « contestée », rejugée avant #322.
- **P756**, **P757**, **P764**, **P766** et **P767**, *règles* (contrats techniques) : `docs/regles.md`, partie 3 ; P767, horizon du critère S2 (J3) quand la racine lente oscille : fiche T2, § 11, critère 4.
- **P758**, *cas* : affichage du rappel de dette, reste en branche 8 (§ 2).
- **P761** (#322), *cas* : coût de désinflation publié « non tenu » sans arrêt pour la ligne 26 ; **prolongée par P770**.
- **P762** (#56), *règle*, **complétant P740** : le message de retrait suit la part mesurée, à chaque réglage du taux (fiche T2, § 11.3).
- **P763** (#148, #89), *règle*, **complétant P751** : CT-9 « non tenu » avec Dette-2, CT-9′ à côté (fiche T5, § 2.2 et § 9.1).
- **P769** (#236), *cas* : complément au tableau V2 visé ; P563 maintenue, à rejuger avant le levier de couverture (#82, § 2).

### Décisions P770 à P777 (point à mi-budget, ouverture et protocole de la ligne 27), 02/01/2027

Questions de la session, réponses citées par leur libellé.
- **P770** (#318, #322, #46, #246), *règle*, **amendant P704** et **prolongeant P761**. « Comment découper la calibration ? » : « **Scinder, λ_e en dernier (Recommandé)** ». Branche 5, calibration sur sources ; branche 6, participation ou heures ; branche 7, règle de taux puis λ_e ; ensuite les leviers budgétaires, les refus typés et les restitutions (8 à 10). Dix branches au lieu de neuf, une onzième si le levier de cible s'ouvre. D'ici au recalage de λ_e, le coût de désinflation reste publié « non tenu » ; lecture d'`architect`, à confirmer : sans arrêt, comme pour la ligne 26. Mainteneur prévenu : l'effet de la branche 6 sur ce coût est déduit, non mesuré. Écartés (avis d'`architect`) : une seule branche de sept issues ; scinder sans avancer la branche 6.
- **P771** (#318), *cas*, **amendant P693** et **précisant P208** ; **précisée par P775**. « Pour les paramètres sans source (#318), quelle règle décide de changer une valeur ? » : « **Garder si compatible (Recommandé)** ». La valeur est gardée si elle est dans la fourchette lue, sinon portée à la borne la plus proche ; sans source, elle est gardée et déclarée « choix de conception ». Vaut pour les **douze** paramètres de la branche 5 (§ 1) ; a_π et a_I vont à #322, U^eq et β à la branche 6, τ_H aux archétypes du J5. **Décidée avant toute lecture des sources.** Biais déclaré : en faveur des valeurs en vigueur.
- **P772** (#347, #318, #164, #272, #343), *cas* : « Ouvrir maintenant la branche 5 selon le découpage choisi ? » : « **Ouvrir et avancer (Recommandé)** ». Feuille de route, puis #343 et lecture des sources ; **arrêt avant tout changement de valeur, pour visa**.
- **P773** (#349, #194, #322), *cas*, clos : « **Oui, les trois (Recommandé)** ». Issue #349 créée, commentaires publiés sur #194 et #322.

P774 à P777 : réponses données avant toute lecture de source ; protocole complet, fiche T1, § 8.
- **P774** (#347), *cas*. Règle pour ζ : « **Médiane des études (Recommandé)** » (§ 8.5.3, règle B). Mainteneur prévenu : les deux experts connaissaient déjà des chiffres, et la médiane donnerait ζ de 5 à 11 selon les études admises (§ 8.5.6). Écarté : garder si compatible.
- **P775** (#318), *cas*, **précisant P771**. Une valeur déduite par formule d'une grandeur voisine (« transposition ») peut-elle changer un paramètre ? « **Oui, sous conditions (Recommandé)** » : une source suffit pour un niveau, il en faut deux pour un comportement. Écarté : jamais.
- **P776** (#164, #318), *cas*. Production à laquelle rapporter le capital (κ) : « **Valeur ajoutée totale (Recommandé)** », au prix de base, toutes branches ; base commune à μ̄, κ, ν_F et σ. Mainteneur prévenu : κ passe presque sûrement de 1,6 à environ 1,5 ; visa toujours requis (P772). Écartés : valeur ajoutée sans les loyers ; PIB.
- **P777** (#318), *cas*. Champ du stock visé σ : « **Tous les stocks (Recommandé)** ». Libellé de la spécification à préciser en fin de branche (`docwriter`, rang 7). Écarté : produits finis seuls.

**Points ouverts au 02/01/2027**, à trancher par le mainteneur sauf mention :
- **règle du creux de M37** : à corriger avant le recalage de λ_e, branche 7, rang 6 du J4 (M54, condition 10), citant M37 et M38 ; texte de `monnaie` (fiche T3, § 6.3) ; avec elle, **reporté de la revue finale de la PR #339** : faire publier « non probant » par l'outil sur A7 (`outils/lecture_inflation.py` ; fiche T3, § 4, note (c)) ;
- **sort du taux après la fin de la partie**, avec la branche 10 (§ 2 ; P742, P746) ;
- **deux points du § 2**, « Autres rattachements », non compris dans P704 : critère « sans réactivation », ligne 17 de I1 ;
- **à confirmer** : dans `c61fdf1`, valeur jointe après la réponse P680, rapport de la masse salariale à la production marginale (condition C52), 0,8 → 0,625 (marge de 0,25, puis de 0,60, M34) ; et lecture du registre, « P668, seule exception à P667 » (handoff `96dace6`, § 3) ;
- **actions du mainteneur** : supprimer la branche distante `claude/bold-maxwell-ptoa7q`, toujours présente le 02/01/2027 (P663) ; vérifier la liste de contournement du ruleset (#14), que l'API ne montre pas ;
- #283 : deux lectures de la spécification, à trancher au J4 ;
- versions (M39) : avant la fin de J6, source des volumes 1 et 2 du cours (J8), rangés dans `archive/`, que M6 supprime. Points pour mémoire, sans décision attendue : `git show f5f7846:docs/feuille-de-route.md`, § 4.

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).

## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). Un jalon qui termine une version (§ 9) est prononcé à la clôture de sa revue de version (M39). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2 : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Texte : `git show 4fa9d17:docs/feuille-de-route.md`, § 6 ; critères : `tab:criteres-j3` | **Prononcé le 25/12/2026**, à la fusion de la revue de version 1 (PR #298, `60cd01d` ; M39). Restes ouverts et déclarés : #318, #80, #272 (P649, M48) et #264. Contrôles de calibration hors de leur bande et déroulé : `git show 34a39cf:docs/feuille-de-route.md`, § 6. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | En cours (version 2) : levier de taux seul ouvert |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau : PR #345 (`1f2c810`) et #344 (`dbda59b`), `git show b0fafec:docs/feuille-de-route.md` et `git show 1f2c810:docs/feuille-de-route.md`, § 7 ; `git show 34a39cf:docs/feuille-de-route.md`, § 7, qui donne le commit où lire chacune des PR #294 à #341 ; PR #232 à #290 : historique, partie S, § 7, puis parties R à J.

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/dette-2` | #346 | aucun (ligne 26) | **02/01/2027, 11:54:10 UTC, commit de fusion `b0fafec`** (parents `1f2c810`, `e74621d`) | Fermées : #338 et #348, et elles seules. P755 à P769 ; ADR 0014, 0015 et 0022 annotés. Visas V1, V2 et complément. Handoff de fin : `e74621d`. Détail : `git show b0fafec:docs/feuille-de-route.md`, § 1, et corps de la PR. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). **02/01/2027**, `architect-approfondi`, Opus : point à mi-budget et cadrage de la ligne 27, hors branche ; statut « revue requise », réponses P770 à P772 ; aucune escalade. Consultations des lignes 19 à 26 : corps des PR #298, #334, #336, #339, #341, #344, #345 et #346. Lignes antérieures : historique, partie S, § 8, puis parties R à K.

Compteur Fable à la fusion : lignes 19 (hors relecture de fond, P658), 20, 21 et 22, **0 sur 3** chacune ; ligne 23, **1 sur 3** (ADR 0022) ; lignes 24, 25 et 26, **0 sur 3** chacune.

## 9. Versions

Le projet procède par versions (M39, 23/12/2026 ; ADR 0020). **Version en cours : la 2**, simulateur (J4), cadrée le 30/12/2026 (P704) et recadrée le 02/01/2027 (P770, § 2) ; la version 1 est close. Suite indicative, à confirmer à chaque clôture : une version par jalon. Un jalon qui termine une version est prononcé à la clôture de sa revue de version, qui tient lieu de sa revue de fond.

| Version | Contenu exploitable | Branches (PR) | SHA de départ | État |
|---|---|---|---|---|
| 1, « socle » (spécification 3.0-socle) | Économie fermée à un pays : cadre et huit blocs spécifiés et exécutés, état initial résolu, critères de J3 jugés, premières références. Sans levier ni restitution au joueur. | J0 à J3 : PR #7 à #294, soit 51 fusions dans `fdb3fd4..eec04fd` ; revue : ligne 19, PR #298 | `fdb3fd4` | `close (PR #298, 60cd01d)`, le 25/12/2026 |
| 2, « simulateur » (J4) | Leviers ouverts un à un, scénarios appariés, rapports en ligne de commande ; critères du J4 (§ 6). | Lignes 20 à 22 (PR #334, #336, #339), puis dix branches, dont les lignes 23 à 26 (PR #341, #344, #345 et #346, fusionnées) et la ligne 27, en cours, onze si le levier de cible s'ouvre, et la revue de version (P704, P770, § 2) | `60cd01d` | `en cours` |

**Borne basse de la version 1** (PR #1) et état `achevée, revue à faire` non écrit (P653) : `git show 6f5bd1f:docs/feuille-de-route.md`, § 9. **Coût de sa revue** : ADR 0020, annotation du 25/12/2026.

- **SHA de départ** : commit de fusion qui clôt la version précédente ; pour la première version, premier commit du projet, inclus. Il reste le même pour une nouvelle revue de la version.
- **État**, dans l'ordre (`en correction` seulement s'il y a un plan de correction) :
  - `en cours` ;
  - `achevée, revue à faire` : dernière branche de la version fusionnée ; la revue de version est la branche suivante (§ 2) ;
  - `en revue (PR #n)` ;
  - `en correction (revue : PR #n)` : plan de correction approuvé, ses branches au § 2, une nouvelle revue de version en dernier ; l'état revient ensuite à `achevée, revue à faire` ;
  - `revue faite (PR #n), close à la fusion` : écrit sur la branche de revue, avant sa fusion ;
  - `close (PR #n, <SHA de fusion>)` : SHA ajouté au point d'étape qui suit la fusion ; la version suivante peut être cadrée.

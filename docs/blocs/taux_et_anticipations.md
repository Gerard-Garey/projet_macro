---
bloc: Lecture de l'inflation et poids du taux directeur (fiche transverse T3 : blocs 5, 6 et 8)
module: aucun module nouveau ; src/nations/blocs/menages.py et src/nations/etat/menages.py
expert pilote: macro
experts consultés: monnaie (règle de taux, anticipations, bornes de la hausse saisie) ; jeu
statut: décidée (M54, 30/12/2026 ; critères du § 2 validés par le mainteneur le 29/12/2026, P695 à P697, liste fermée) ; **implémentée** (`24ac60e`, 30/12/2026 ; #340, PR #341)
décision: M54 (30/12/2026), S0 pour #263 et V3 à ε = 2,5 pour #337 ; suites P702 (amendée par P784), P703
issue: #263 (question A) ; #337 (question B)
---

# Fiche comparative — Lecture de l'inflation et poids du taux directeur

*Rédigée par `macro` (expert pilote), 29/12/2026, sur la branche `claude/taux-et-anticipations`, après les avis de `monnaie` et de `jeu` rendus avant tout essai. Sauf source citée, les chiffres sont des résultats du modèle, non des faits.*

**Une fiche, deux questions, deux décisions.** La question B dépend de la réponse à la question A : « Taux » lit la même inflation que les ménages. Les options des deux questions se croisent donc dans un seul tableau, et le mainteneur tranche les deux après ce croisement.

**Repères de lecture**
- **[S]** : sonde sur le statu quo, 29/12/2026 (`macro`, `jeu`), **hors dépôt, à remesurer par le lot A** (P566). Elle retrouve les valeurs publiées par `outils/fermeture_trajectoires.py`.
- **[S28]** : sonde plus ancienne, hors dépôt, publiée dans la fiche T2 (`fermeture_budgetaire.md`), § 3.G, § 6.6 et § 7.3.
- **(T2, …)** : valeur versée dans un outil et publiée par la fiche T2.
- **[M]** : calcul à la main sur les équations. **[H]** : hypothèse à éprouver.
- π\* : cible d'inflation. π^e : inflation attendue. Tour 1 : premier pas où le choc est lu, soit le tour suivant la décision (M30).

## 1. Question posée

### 1.1 En clair

**A. À quelle inflation croient les gens ?** La banque centrale vise 2 %. Les salariés demandent des hausses fondées sur l'inflation qu'ils ont constatée. Les ménages et les entreprises, eux, raisonnent toujours avec 2 %, même si les prix montent de 6 %. Et si le joueur annonce une nouvelle cible, ils y croient dès le tour suivant. Deux effets étranges en découlent :
1. Quand le joueur vise une inflation **plus basse**, la consommation commence par **monter**, et les prix accélèrent pendant deux ou trois mois.
2. Quand l'inflation s'emballe, les entreprises croient emprunter à un taux réel énorme. Leur investissement tombe à zéro et le moteur s'arrête (#247).

**B. Le taux directeur sert-il à quelque chose ?** Un point de taux pendant un an change l'inflation de 0,3 point au plus. Un point de PIB de dépense publique la change de 1,6 point. De plus, une hausse du taux ne fait pas baisser la consommation : elle monte même un peu. Faut-il renforcer ce levier, et comment, ou dire au joueur qu'il est faible ?

| Constat au statu quo, π\* = 2 % | Valeur | Source |
|---|---|---|
| Baisse d'un point de la cible, tours 1 et 2 | C^vol +0,575 % puis +0,749 % ; I^vol −2,10 % puis −1,12 % ; i_CB −0,51 point dès le tour 1 | [S] |
| *Idem*, tour 3 | y +0,143 % ; inflation mensuelle annualisée +0,205 point | [S] |
| Désancrage extrême | arrêt aux pas 114, 113 et 114 (π\* de 0, 2 et 10 %) | `tests/invariants/test_echelle_effondree.py` |
| Un point de taux, tours 1 à 12 | glissement −0,280 point (tour 14) ; y −0,302 % (tour 9) ; C^vol au plus +0,117 % (tour 14) | (T2, critère 8) ; [S] |
| Un point de PIB de dépense, tours 1 à 12 | glissement +1,560 points | (T2, § 1.1) |

### 1.2 Qui lit quoi aujourd'hui

Code et spécification concordent : #263 n'est pas un écart de conformité, c'est une question de conception.

| Qui | Équation | Lit | Code (`src/nations/`) |
|---|---|---|---|
| Ménages | H2 revenu attendu ; H3 richesse visée ; H4 entretien de la richesse | π\* | `blocs/menages.py:71`, `:81`, `:91` |
| Entreprises | S1 taux réel du crédit, qui agit sur S2, S3 et S6 | π\* | `blocs/investissement.py:93`, `:244` |
| Entreprises | S4 prix du plan ; F2 dépôts visés ; F4 impôt anticipé | π\* | `blocs/investissement.py:116`, `:163`, `:169` |
| État | E1, E3, E6, E12 ; taux de référence de E4 | π\* | `blocs/finances_publiques.py:123`, `:137`, `:170`, `:244`, `:317` |
| Banque centrale | BC1 règle de taux ; BC2 taux neutre | π\* et glissement | `blocs/banque_centrale.py:73`, `:83` |
| Salaires | T3 | **π^e** | `blocs/travail.py:89`, `:142` |
| Banque centrale | BC3 **forme** π^e à partir du glissement | glissement | `blocs/banque_centrale.py:90` |

La production, les prix et la banque commerciale ne lisent ni π\* ni π^e. Le facteur Γ^e, calculé sur π\* (`moteur/ouverture.py:153`), est partagé par H2, F4 et E3.

**Trois précisions sur #263**
1. **S1 freine, il ne pousse pas.** Après une baisse de cible, ϱ_L monte de 1,02 point au tour 1 et l'investissement recule [S]. Le corps de l'issue rangeait S1 parmi les poussées de demande. Seuls les ménages poussent.
2. **Une partie de la cause est dans BC1.** Avec a_π = 0,5, baisser la cible d'un point baisse le taux de 0,51 point.
3. **Sous π^e, l'inflation durable joue dans les deux sens** (correction de `monnaie`). Un point de π^e en plus, avec 0,5 point de taux en plus, pousse l'investissement (+0,14 point de PIB) mais freine la consommation (−0,37). Le net est faiblement stabilisant. Avec « Taux » lu sur π^e, il change de signe [M]. **Le risque est dans le croisement des deux questions.**

**Ce qui ne change sous aucune lecture** [M, contrôlé par A1]. À tout état stationnaire, π^e = π̄ (BC3) et π̄ = π\* (BC2). L'état de référence, les arrivées, la plage des leviers et le gain statique sont donc les mêmes. La question A porte sur le chemin et la stabilité.

### 1.3 Contraintes et frontières

- **Décisions en jeu** : M27 (a) et (d), M28 (b), M30, M32, M34. Clause C26 : trois conditions pour lire π^e. Condition **C32** : ménages et entreprises lisent la même inflation. Condition C14 : ordre de recours pour le canal du taux. M42 : instruire les entreprises seules, puis les ménages aussi.
- **Frontière** : règle de taux, π^e et bornes de saisie chez `monnaie` ; ménages, investissement et bouclage chez `macro` ; rebond et lisibilité chez `jeu`.

### 1.4 Ce que la fiche ne tranche pas

- Forme de BC3 (#245) ; a_π et a_I (#322) ; λ_e, recalé une seule fois (P688) ; effet réel durable de la cible (#80) ; régimes B, D et E (J5).
- **L'ouverture du levier de cible** : en fin de J4, si les conditions de M32 sont tenues (P694, #54), donc rejugées aux réglages définitifs.
- **#245** se reprend avec λ_e (rang 6 de P689), `monnaie` pilote : « qui lit π^e » et « comment π^e se forme » sont deux questions.
- **#247** : son sort dépend du critère A8.

## 2. Critères d'évaluation, écrits avant l'instruction

**Statut** : proposés par `macro`, amendés sur les avis de `monnaie` et de `jeu`, **validés par le mainteneur le 29/12/2026, avant toute mesure des options** (P697). La liste est fermée (P262).

**Conventions communes**
- Table T1, règle M33 (Dette-2 à l'étape d seulement), n_a = 12, λ_e = 2,5, a_π = 0,5, a_I = 0,25, graine et état initial du socle.
- Écarts au contrôle apparié de la même configuration. Trajectoires à π\* = 2 %.
- « Inflation mensuelle annualisée » : (P_t/P_{t−1})^{12} − 1. « Glissement » : inflation sur 12 mois.
- **Ce qui est jugé est un couple** (lecture de l'inflation, voie du taux). Le verdict se rend à la valeur centrale des coefficients ; A2 et B2 valent aussi sur les grilles.
- « Non mesurable » n'est ni « tenu » ni « manqué ».

### 2.1 Liste A : lecture de l'inflation

| N° | Critère, grandeur, fenêtre (proposé par) | Attendu | Nature | Statu quo |
|---|---|---|---|---|
| **A1** | **Même référence, même arrivée** (`macro`). État initial résolu ; arrivée après E = ±1 point de PIB de dépense permanente et après une marche de cible de ±1 point, écart relatif à l'arrivée de la même voie sous S0. C26 (i) | Initial identique à 1e−12 ; arrivée à 1e−3 en 20 demi-vies au plus ; \|π^e − π\*\| ≤ 1e−5 par an à l'arrivée | **exigence**, contrôle d'écriture : démontré à la main, ne départage pas | référence |
| **A2** | **Stabilité** (`macro`, `monnaie`). Rayon spectral hors racines déclarées, deux régimes de l'emploi, grille du critère S1 (J3), π\* ∈ {0 ; 2 ; 10 %}. C26 (ii) et (iii) | < 1 partout ; demi-vie et période publiées ; toute instabilité attribuée par comparaison avec S0 et E | **exigence** | tenu ; pire 0,998291 (T2, § 3.C) |
| **A3** | **Changer la cible n'agit pas à contresens** (`macro`, `jeu`, `monnaie`). Marches de −1 et de +1 point. Plus grand écart de signe contraire à la marche : (a) y (%) et inflation mensuelle annualisée (point), tours 1 à 24 ; (b) C^vol (%), tours 1 et 2 | (a) ≤ 0,1 % et ≤ 0,1 point ; (b) ≤ 0,1 %. Publiés : C^vol et I^vol des tours 1 à 24, i_CB et T^cou (points de PIB) des tours 1, 2, 3 et 12 | **exigence** | **manqué** : (a) 0,143 % et 0,205 point (−1), 0,140 % et 0,195 point (+1), tour 3 ; (b) 0,749 % et 0,741 %, tour 2 [S] |
| **A3 bis** | **Une nouvelle cible est suivie** (`jeu` ; critères (a) et (b) de la fiche 8, § 7, réponse 6 ; M32). Mêmes marches, glissement | (a) au plus tard au tour 24, écart d'au moins 0,1 point dans le sens de la marche, sans avoir dépassé 0,1 point dans l'autre sens ; (b) au moins 0,5 point au tour 120. Verdict « aux réglages provisoires », sans effet sur l'ouverture du levier | **exigence** | tenu : −0,403 et +0,428 au tour 24 ; −0,995 et +1,016 au tour 120 ; contresens 0,035 au plus [S] |
| **A4** | **Aller-retour de la cible** (#54 ; critère 16 de la fiche 8). ±1 point pendant k = 1, 3 et 12 tours ; G_24 et G_60 de y ; coût visible ; répété sur 120 tours | verdict du critère 16, publié à la lettre, complété par la mention « sous l'affichage » (§ 2.6) | mesure : réserve à la décision, donnée pour #54 | baisse puis retour : « non rentable ». Hausse puis retour : « gratuit » à la lettre à k = 1 et 3 (G_24 = +0,015 et +0,048 %), **« sous l'affichage »** ; k = 12 : arbitrage (+0,184 %) [S] |
| **A5** | **La partie n'est pas moins stable** (`macro`). E = ±1 permanent par la dépense ; \|écart de glissement\| aux tours 60 et 120 | ≤ valeur du statu quo + 0,1 point | **exigence** | +1,21 et +0,84 ; −1,16 et −0,84 [S] ; T2, § 1.1 pour E = +1 |
| **A6** | **Le taux garde le bon signe** (critère 15 de la fiche 8). P1 et P2, branches (A) et (B) | tenus | **exigence** | tenus ; Σy −0,214 % (A) [S] |
| **A7** | **La baisse d'inflation reste réglable** (`monnaie` ; M37, M38, P688). SR_Y^Ball, % d'une année de production par point, lecture C, sans Dette-2 | ≤ 2,92 à λ_e = 2,5 ; à défaut, la règle de M37 rejouée **conclut** | **exigence** | tenu : 2,87 (T2, § 5.7) |
| **A8** | **Désancrage extrême** (#247). Banc de `test_echelle_effondree.py`, θ_Tr = 0,4, 120 pas : pas et motif de l'arrêt | publié | mesure : décide du sort de #247 (§ 2.7) | arrêt aux pas 114, 113, 114 |
| **A9** | **Comptes et coût** (gabarit 1, 4 et 6). Identités sur 720 pas ; ms par pays-pas ; états nouveaux | tenues ; ≤ 52/12 ms ; aucun état nouveau | **exigence** | tenu |
| **A10** | **Lisibilité et source** (`jeu`, `macro`) | Une phrase pour le joueur ; signe du premier geste de la banque centrale après un changement de cible ; saut d'impôt ; effet sur les deux taux réels affichés (M42) ; source lue, ou « choix de conception » (P208) | exigence de texte | phrase de `jeu` : « à clarifier » |

### 2.2 Liste B : poids du taux

Les numéros suivent ceux de #337. B8, B9 et B12 sont retirés (§ 2.6).

| N° | Critère, grandeur, fenêtre (proposé par) | Attendu | Nature | Statu quo |
|---|---|---|---|---|
| **B1** | **Arrivée indépendante des vitesses** (`macro`, `monnaie`). Huit vitesses, a_π, a_I, β, ψ_ξ et toute vitesse nouvelle × 0,5 et × 2 ; π\* ∈ {0 ; 2 ; 10 %} ; tout E de −3 à +3 où l'arrivée existe au centre | arrivée identique à 1e−6 près en relatif, sans disparition ; coefficient de richesse des ménages positif à chacune, y compris à λ_H × 0,5 | **exigence** | tenu (T2, § 4) |
| **B2** | **Stabilité** (`macro`, `monnaie`). Comme A2, plus la grille des coefficients nouveaux ; gain statique de la demande au taux réel | rayon < 1 ; gain < 0 ; ni l'instabilité 13 (normes figées) ni la 17 | **exigence** | tenu ; gain −0,32 à 2 % (T2, § 6.2, Q4) |
| **B3** | **Aucun refus dans l'usage** (`jeu`, `monnaie`). Taux décidé à −3, +1, +2, +3, +4 et +5 points de sa prescription, 12 puis 60 tours ; 120 tours | (a) aucun refus du moteur ; (b) plus bas i_CB, d'où la **borne de saisie**, par la règle du § 2.5 | (a) **exigence** ; (b) mesure | aucun refus ; plus bas i_CB 1,28 % (+5, 60 tours) [S] |
| **B4** | **Bon signe sur la consommation** (`jeu`, `macro`). ΣC^vol/ΣC^vol_contrôle − 1, tours 1 à 12, +1 point, branche (A) du critère 15 | strictement négatif ; mention « visible » à partir de 0,1 % ; publiés : tours 1 à 36, et (B) au tour 120 | **exigence** | **manqué** : +0,065 % [S] |
| **B5** | **Poids du taux** (CV-20 ; T2, critère 8). R = \|A\|/\|B\| sur le glissement, tours 1 à 36 ; lu si A6 est tenu | 1/2 ≤ R ≤ 2. Publiés : A ; P3 ; plus petit écart de taux visible, 0,1/\|A\|, par proportionnalité | **exigence** | **manqué** : 0,18 (T2, § 4) ; un quart de point ne se voit pas : 0,071 point [S] |
| **B6** | **La baisse d'inflation reste réglable** (`monnaie`) | Sans Dette-2 : texte d'A7. Avec Dette-2 : SR_Y^Ball publié, sans verdict (P688) | **exigence**, puis mesure | tenu : 2,87 ; avec Dette-2, 3,08 (T2, § 5.7) |
| **B7** | **Le retrait d'une hausse ne défait pas son effet** (`jeu`) : texte au § 2.3 | (a) rapport < 1 ; (b) rapport ≤ 1/2 | **exigence** (a), (b) ; mesure (c) (P696) | tenu : 0,31 et 0,16 ; −1 point : 0,22 [S] |
| **B10** | **Source** (`macro`, P208) | Pour chaque coefficient, source lue et objet qu'elle mesure, ou « choix de conception, source non trouvée » ; dire quel effet, court ou durable, n'est pas représenté | exigence de texte | — |
| **B11** | **Comptes et coût** | texte d'A9 | **exigence** | tenu |
| **B13** | **Pas de relance gratuite par le taux** (`jeu`). Taux à −1 point aux tours 1 à 12, puis tenu 120 tours ; grandeurs, seuils et mentions du critère 7 de T2 | mention publiée ; « gratuit » : réserve écrite dans la décision | mesure | aucun gain de y : −0,017 et +0,034 %, seuil 0,2 % [S] |

### 2.3 Texte de B7 (`jeu`)

- **Essai.** Taux décidé à +1 point de sa prescription, tours 1 à 12, puis (i) retrait en une fois au tour 13 ; (ii) retrait par quarts de point aux tours 13, 19, 25 et 31. Mêmes essais avec −1 point.
- **Grandeurs.** Écart de glissement au contrôle, en points. *Pic* : plus grand écart du signe attendu, tours 1 à 36. *Rebond* : plus grand écart de signe opposé, du tour du pic au tour 120. *Rapport* : rebond/pic.
- **Lecture.** Pic sous 0,1 point : « sans effet à juger ». Rebond sous 0,1 point : tenu.
- **(a)** Retrait en une fois : rapport < 1, dans les deux sens. **(b)** Retrait par quarts : rapport ≤ 1/2, dans les deux sens.
- **(c) Mesure.** Rapport au-dessus de 1/2 au retrait en une fois : « rebond à annoncer au joueur ». Publiés : inflation mensuelle annualisée, y et C^vol (pic, rebond, tours) ; prix aux tours 36, 60 et 120.

**Motif des seuils** (`jeu`). À 1, le plus grand mouvement contredit ce que le levier annonce. 1/2 était déjà le repère de M32 et la borne basse de R. 0,1 point est le cran d'affichage.

**Deux positions, tranchées par le mainteneur le 29/12/2026 : exigence (P696)**

| | Position | Argument |
|---|---|---|
| `monnaie` | mesure | Pour V3, le rapport est presque connu : écrire le seuil, c'est choisir |
| `jeu`, **suivi par `macro`** | exigence | Le motif ne dépend pas des valeurs. Le seuil n'élimine pas V3 sur ce qu'on sait, et ce qui reste inconnu décide encore : la baisse du taux, V5, et toute voie croisée avec EM ou EM-R |

**À dire avec ce critère.** Il a été écrit en connaissant la forme déjà mesurée (0,83 et environ 0,30 ; remesuré par le lot B : 0,82 et 0,29), et il la laisse passer. Le même seuil de 1/2 au retrait en une fois l'éliminerait.

### 2.4 Valeurs déjà connues, qui ont pu influencer les seuils

La **forme 2** (« Taux » de T2, voie V2) est déjà mesurée, sous la lecture π\*.

| Critère | Forme 2 | Source |
|---|---|---|
| A5 | +0,77 et +0,56 : tenu | (T2, § 3.G) |
| A7, B6 | 2,86 ; avec Dette-2, 3,18 et règle de M37 non concluante | (T2, § 5.7) |
| B1 | manqué : arrivée perdue à λ_H × 2 dès E = +1,42 | (T2, § 3.G) |
| B2 | tenu ; pire rayon 0,998647 | (T2, § 3.G) |
| B3 | +5 points, 12 tours : taux négatif au tour 15 ; jusqu'à +3 points, au-dessus de 1,1 % | [S28], `monnaie` |
| B4 | −0,80 % ; remesuré : −0,79 % | [S28], `jeu` (#337) ; lot B |
| B5 | 0,74 ; « non lisible » à a_π = 1,45 et a_I = 1, P1 étant manqué | (T2, § 3.G) |
| B7 | en une fois : 0,98 → 0,81, soit 0,83 ; quarts tous les 6 tours : environ 0,30 ; remesurés : 0,98 → 0,80, soit 0,82, et 0,29 | [S28], `jeu` ; lot B |
| Prix au tour 36 | −0,27 %, contre −0,18 % au statu quo | (T2, § 3.G) |

- **Origine des seuils.** 0,1 : cran d'affichage. A5 : marge du critère 6 (a) de T2. A7 : M37. A3 (a) a été écrit en connaissant la valeur du statu quo (0,143 %), qu'il manque.
- **V5** : `macro` savait, par simple proportion, que R dépasserait sans doute 1/2 à η_r = 7 (0,18 × 7/2 ≈ 0,63) [M, grossier]. Le centre vient de l'extrait d'enquête du § 3.0.3, non de ce calcul.

### 2.5 Prédictions, écrites avant l'essai

Un démenti est un résultat à expliquer, non une raison de changer un critère.

| Configuration | Prédiction | Statut |
|---|---|---|
| E | A3 (a) manqué, bosse **aggravée** : le frein de S1 disparaît et la poussée des ménages reste ; poussée de demande au tour 2 d'environ +0,62 point de PIB, contre +0,32 au statu quo (`monnaie`) | [M] |
| EM | A3 (b) tenu ; A3 (a) **manqué** : le taux baisse de 0,51 point, π^e ne bouge pas, l'investissement monte d'environ 1 % au tour 2 | [M] |
| EM-R | A3 **tenu** : le taux monte de 0,50 point au tour 1, I^vol baisse d'environ 1 % au tour 2 | [H] |
| EM-R | Saut de l'impôt de couverture au tour 1 : **0,53 point de PIB**, contre 0,18 sous S0 et EM, sans effet au premier ordre sur le revenu privé net (`monnaie`) | [M] |
| EM ; EM-R | A8 : EM lève peut-être l'arrêt de #247 ; EM-R ne le lève pas | [H] |
| S0 × V3 | A3 peut être **tenu** : ϱ_D monte d'un point quand la cible baisse, soit −1,1 % de consommation contre +0,575 % | [M] |
| S0 × V3 | Comme la forme 2 sur A5, A7, B2, B4, B5, B7 ; rayon égal à 1e−9 près, sinon erreur d'écriture ; borne de saisie de 3 ou 4 points | [M] |
| EM × V3 | Risque sur A2 et A5 : l'effet net d'une inflation durable devient déstabilisant | [M] |
| V3 et V5, critère 1 (a) de T2 | V3 : 0 et 7 cas sur 9 (M33 ; Dette-2), arrivée de la forme 2. V5 : 0 et 6, η_r n'entrant pas dans l'arrivée | [M] ; T2, § 3 |

*Annotation du 01/01/2027 (#148 ; M57, P748).* Ligne « V3 et V5, critère 1 (a) de T2 », prédiction inchangée : depuis qu'un État sans dette est une arrivée admise, les mêmes comptes valent 0 et 9 (V3 : « Taux », « Dette-2 + Taux »), 0 et 8 (V5 : statu quo, « Dette-2 »). Détail : `fermeture_budgetaire.md`, annotation du même jour en tête de fiche.

**Règle de la borne de saisie** (B3 (b), `monnaie`), fixée d'avance : plus grande hausse entière, de 1 à 5 points, pour laquelle i_CB ≥ 0 sur 120 tours dans les deux durées, sous le couple retenu, à π\* = 2 % ; à la baisse, taux décidé ≥ 0. Borne provisoire (P689).

### 2.6 Amendements adoptés, et ce qui est retiré

**Deux textes antérieurs amendés avant l'essai, validés avec la liste (P697)**
- **C26 (ii)** (`monnaie`) : la condition se juge sur le moteur, qui distribue le résultat des entreprises dans le pas (θ_H = 1), cas le plus sévère ; θ_H = 0,8 est sans objet.
- **Critère 16 de la fiche 8** (`jeu`) : un « stimulant gratuit » est dit « **sous l'affichage** » et n'appelle aucune contrepartie si G_24(y) < 0,1 % **et** si, répété sur 120 tours, l'écart moyen de y et de C^vol reste sous 0,1 % ou s'accompagne du coût visible du critère 16. Le verdict à la lettre reste publié.

**Trois lectures précisées après la mesure du lot A, avant le lot B** (`monnaie`, sur constats d'`audit`, 29/12/2026). Aucune ne change un verdict du lot A.
- *Grille d'A2 et de B2.* Définition d'origine du critère S1 (J3) : grille G, 29 branches, puis 31 avec ζ × 0,5 et × 2. Les deux verdicts sont publiés ; celui des 31 branches est le verdict d'A2 et de B2 et compte dans le tri. Au lot A, les deux coïncident pour S0, E, EM et EM-R (P262).
- *Centre instable ou illisible* (P701). Si le rayon au centre n'est pas < 1, A2 est manqué ; si la lecture y est refusée, A2 est non mesurable, sauf si une autre branche le fait manquer. Dans les deux cas, ce qui se lit sur un horizon en demi-vies (arrivée d'A1, A7, B6) est non mesurable ; ce qui se lit sur une fenêtre fixe (A3, A3 bis, A5, A6, B4, B5, B7) est mesuré et jugé. Un arrêt du moteur dans la fenêtre d'une exigence la fait manquer.
- *Critère 16, cas sans lettre* (constat). G_24 > 0, G_60 < 0, sans coût visible, et clause de l'aller-retour répété non remplie : publié « non classé par la lettre », avec G_24, G_60 et l'écart de glissement. Aucune contrepartie n'est exigée ; le cas est signalé à #54.

**Retiré : aucune décision de cette fiche n'en dépend**

| Mesure | Motif | Où elle va |
|---|---|---|
| B8, prix au tour 36 | double emploi | B7 (c) |
| B9, R selon la règle de taux | R sera rejugé après #322 (P689) ; le coin fort est déjà « non lisible » | #322 |
| B12, cas du critère 1 (a) de T2 | connu d'avance pour V3 et V5 | § 2.5 ; à mesurer seulement si V4 est essayée |
| A3, cumul de y sur 12 tours | sous l'affichage (−0,067 %) ; A4 lit déjà un cumul | — |
| A11, premier geste de la banque centrale | connu par construction | A3 (publié) et A10 |
| Délai entre signal et arrêt (`jeu`, A8) | porte sur l'avertissement, non sur la lecture | #321 |
| Chômage, revenus par source, charge d'intérêts (`jeu`, B14 (c)) | restitution du levier ; demande des séries nouvelles | restitutions du J4 (#82, #269) |

### 2.7 Règles de verdict et de tri

**Verdict**
1. Un couple qui manque une exigence est « non tenu » et n'est pas recommandé.
2. **Le statu quo (S0, V1) reste éligible** : le garder, c'est accepter ses défauts par décision (A3, B4 et B5 manqués) et les déclarer au joueur.
3. **Le verdict de S0 sur A3 n'est rendu qu'après l'étape b**, « Taux » pouvant le changer.
4. E contredit C32 : elle est mesurée pour comparer (C26 (iii), M42). Elle ne devient candidate que si EM et EM-R manquent A2, et tous les critères lui sont alors appliqués.
5. Si aucun couple ne tient tout, aucun critère ne bouge ; le tableau complet va au mainteneur.
6. **#247** : si l'arrêt disparaît sous le couple retenu, elle se ferme avec le code. Sinon elle reste ouverte et rejoint #321 et #143.

**Tri, fixé d'avance**
1. Étape c : V3 et V5 sont croisées avec la lecture classée première entre EM et EM-R, celle qui manque le moins d'exigences A ; à égalité, EM, qui rouvre une décision de moins.
2. Étape d : la finaliste est le couple qui tient toutes les exigences ; à défaut, celui qui en manque le moins, en simple mesure. À égalité : moins de décisions rouvertes, puis moins de coefficients nouveaux. Si la finaliste est le statu quo, l'étape d est sans objet.
3. **R ne sert jamais à classer.** Le rang organise les mesures ; il ne vaut pas recommandation. *Précision de `macro`, écrite le 29/12/2026 avant tout résultat du lot A* : le verdict de B5, tenu ou manqué, compte dans le nombre d'exigences manquées, comme celui de toute autre exigence. La valeur de R ne départage jamais deux couples : ni à verdict égal sur B5, ni à l'étape c, où seules les exigences de la liste A classent les lectures.
4. Une exigence portée par les deux listes (A2 et B2 pour le rayon, A7 et B6, A9 et B11) ne compte qu'une fois (P698, 29/12/2026, avant tout résultat du lot A).
5. Une exigence non mesurable ne compte pas parmi les manquées, mais un couple qui en a une ne tient pas toutes les exigences. À nombre égal d'exigences manquées, le couple qui a le moins d'exigences non mesurables passe devant, avant le nombre de décisions rouvertes (P701, 29/12/2026, après le lot A, où le cas ne s'est pas produit, et avant le lot B).

## 3. Options

### 3.0 Liste, équations, coefficients et plan de mesure

Notation : π^lu est l'inflation lue. π^{lu,pas} = (1 + π^lu)^{1/n_a} − 1 ; Γ^lu = [(1 + g_pr)(1 + g_N)(1 + π^lu)]^{1/n_a} ; γ^lu = Γ^lu − 1. π^e_t est lue à l'ouverture, à la même date que i_L et i_D.

#### 3.0.1 Question A : quatre lectures et un témoin

| Option | Équations | Décisions rouvertes |
|---|---|---|
| **S0**, statu quo déclaré | aucune | aucune |
| **E**, entreprises seules | S1 : ϱ_L = (1 + i_L)/(1 + π^e) − 1 ; S4 : I^plan = P_{t−1}(1 + π^{e,pas}) I^{vol,plan} ; F2 : D\*_F = ν_F n_a P_{t−1}(1 + π^{e,pas})² v^e ; F4 : T^e_F = Γ^lu(π^e) T_{F,t−1} | M28 (b), M30 ; contredit C32 |
| **EM**, entreprises et ménages | E, plus H2 : YD^e = Γ^lu(π^e) YD_{t−1} ; H3 : V\* = ν_H n_a (YD^e − π^{e,pas} Ṽ) ; H4 : C^règle = YD^e − γ^lu(π^e) Ṽ − (λ_H/n_a)(V\* − Ṽ) | M27 (a), M28 (b), M30 |
| **EM-R**, essai accepté sans engagement (P695) | EM, plus BC1 : 1 + i = (1 + r̂\*)(1 + π^e_t) + a_π(π_{t−1} − π\*_t) ; BC2 inchangée | *idem*, plus M32 |
| **Témoin**, non éligible | EM avec a_π = 1,45 | aucune : il dit si le réglage (#322) corrige A3 aussi bien que la forme |

- **L'État reste sur π\*** : E1, E3, E6, E12 et le taux de référence de E4 sont des règles budgétaires (M33, C45). Il faut donc un second facteur Γ, privé.
- **Aucun coefficient nouveau, aucun état nouveau.**
- **EM-R garde sous π^e ce que M32 assure sous π\*** : (1 + i)/(1 + π^e) − 1 = r̂\* + a_π(π − π\*)/(1 + π^e) [M, `monnaie`]. Forme de J. Taylor (1993, p. 202, lu par `monnaie`), sans terme d'activité et avec l'action intégrale. a_π et a_I sont gelés : une décision ne porterait que sur la forme.
- **Avertissement.** À λ_e = 2,5, π^e rattrape le glissement avec une demi-vie de trois tours. EM est plus proche de la lecture explosive de l'instabilité 17 que lorsque C26 a été écrite (λ_e = 0,2). Présomption, non conclusion : A2 tranche.

**Écartées sans mesure** : glissement mesuré à la place de π\*, écarté par choix déclaré, sans fait nouveau (P458, P464, P606) ; mélange de π\* et du glissement, au poids sans source ; ménages seuls, contraires à M42 et à C32.

#### 3.0.2 Question B : les voies

Notation : ϱ_D = (1 + i_D)/(1 + π^lu) − 1, avec la lecture des ménages ; x = ϱ_D − ϱ̄_D, norme **figée** à l'état initial.

| Voie | Équation | Décisions rouvertes |
|---|---|---|
| **V1**, levier faible déclaré | aucune | aucune |
| **V3**, richesse détenue (H4) | C^règle = YD^e − γ^lu Ṽ − (λ_H/n_a)(V\* − e^{−εx} Ṽ), ν_H constant dans V\* | M27 (d), M34, C14 |
| **V5**, investissement (S3) | I^{vol,plan} = ti (1 + g)^{1/n_a} y_{t−1} e^{−η_r(ϱ_L − ϱ̄_L)}, η_r relevé | M28 |
| **V4**, *en réserve* | V3, avec εx remplacé par ε_c(ϱ_D − ϱ^ℓ) + ε_ℓ(ϱ^ℓ − ϱ̄_D) ; ϱ^ℓ_{t+1} = ϱ^ℓ_t + (λ_ϱ/n_a)(ϱ_D,t − ϱ^ℓ_t) ; ϱ^ℓ_0 = ϱ̄_D | comme V3, plus un état |

- **V3 [M].** À l'arrivée, V\* = e^{−εx} Ṽ, donc Ṽ = ν_H e^{εx} n_a(YD^e − π^{lu,pas} Ṽ) : l'arrivée de la forme 2, **sans λ_H**. Même effet au premier ordre, −(λ_H/n_a) ε x Ṽ. La condition ν_t λ_H < 1 disparaît. Reste le coefficient de richesse positif : au centre, x < 102 points à π\* = 2 % et 68 à 10 % ; à λ_H × 0,5, 69 et 30. Le rythme d'ajustement effectif devient λ_H e^{−εx} : à déclarer.
- *[Annotation du 30/12/2026 (#340, M54) : V3 n'est plus une variante composée. Le bloc ménages de `src/` la porte (η_D = 2,5, le ε de cette fiche), et `outils/poids_du_taux.py` lit ce bloc sous « S0 × V3 ». La forme composée d'origine est gardée en témoin dans `outils/epargne_et_borne_du_taux.py`, qui compare les deux. « S0 » y désigne désormais l'ancien modèle, à η_D = 0.]*
- **V3 : le rebond est dans la forme.** Quand le taux monte, les ménages épargnent plus tôt ; quand il redescend, ils redépensent cette épargne. V4 l'atténuerait, en équilibre partiel (+0,13 % du revenu contre +0,37 %, `monnaie`) [M].
- **V5** : `ti` absorbe l'effet de η_r, donc aucun effet durable. À dire en B10.

**Écartées sans nouvelle mesure**

| Quoi | Raison |
|---|---|
| **V2**, richesse visée (H3) | manque B1, verdict maintenu (P262) ; V3 a la même arrivée et le même premier ordre sans ce défaut. V2 reste la prédiction de V3 |
| **ζ** | agit par S6, à λ_ti = 0,02 par an : pour un point pendant 12 tours, 0,13 % d'investissement à ζ = 8 et 0,35 % à la borne de 20, contre 2 % par η_r [M]. Déplace l'arrivée ; sa source est déjà retenue (M34) |
| **a_π, a_I** | R reste entre 0,178 et 0,182 sur 25 couples (T2, § 5.3, S4) |

**V4 en réserve** : ses deux coefficients propres n'ont pas de source suffisante. Elle n'est mesurée que si V3 tient ses exigences **et** que `jeu` ou le mainteneur juge son rebond inacceptable. R n'est pas un déclencheur.

**Hypothèse réfutée n° 3 de la première tentative** (`archive/faits_mesures_G_K.md`, § 7) : elle portait sur le **niveau** du chômage du v2.0 (9,02 → 8,88 %). Le fait nouveau est le **poids** du taux face au budget, 0,18 sur le moteur v3. La réfutation demeure pour son objet.

#### 3.0.3 Coefficients et grilles, fixés avant l'essai

| Coefficient | Centre ; grille | Source |
|---|---|---|
| **ε**, par unité de taux réel annuel (V3) | **2,5** ; {1,25 ; 2,5 ; 5} | D. Elmendorf, FEDS 1996-27, tableau 8 (lu pour T2, § 3.0, non relu ici) : effet de **court terme**. Valeurs arrêtées le 28/12/2026, avant toute mesure de « Taux ». L'effet durable, plus fort et contesté, n'est pas représenté |
| **η_r**, par unité de taux réel annuel (V5) | **7** ; {3,5 ; 7 ; 14}, au lieu de 2 | P208 en attendant la lecture. Extrait seulement : Best, Born et Menkhoff, [CESifo WP 12167](https://www.ifo.de/DocDL/cesifo1_wp12167.pdf), environ 7 % d'investissement par point de taux du crédit, firmes allemandes, équilibre partiel, moins pour de grandes variations. La valeur en vigueur, 2, est elle-même une hypothèse (#318) |
| ε_c ; ε_ℓ ; λ_ϱ (V4, réserve) | 2,5 ; 10 ; 0,2 par an. Grilles : celle de ε ; {5 ; 10 ; 20} ; {0,1 ; 0,2 ; 0,4} | ε_ℓ : bas d'une fourchette de modèles, 10 à 74, rapportée de seconde main (T2, § 6.2, Q3). λ_ϱ : aucune source |

- **Aucun coefficient ne se choisit d'après R.** Un changement demande une source nouvelle, avant l'essai, ou un nouvel essai.
- Un coefficient à la fois ; les autres au centre.

#### 3.0.4 Plan de mesure : dix configurations, douze au plus

| Étape | Configurations | Critères lus | Nombre |
|---|---|---|---|
| **a** | S0 ; EM ; EM-R | liste A entière | 3 |
| **a** | E | A2, A3, A3 bis, A8 | 1 |
| **a** | témoin EM, a_π = 1,45 | A2 au centre ; A3, A3 bis, A5 | 1 |
| **b** | S0 × V3 ; S0 × V5 | liste B, plus **A2, A3, A3 bis, A5, A6** | 2 |
| **c** | V3 et V5 × la lecture classée première | listes A et B, sauf A4 et A8 | 2 |
| **d** | finaliste avec Dette-2 | A2, A5, A6, B2, B5, B6 ; E = ±3 sur 720 pas, sans divergence (mesure). A4 et A8 sont lus sur la même finaliste, sans Dette-2, s'ils ne l'ont pas été | 1 |
| **réserve** | V4 ; E complète ; seconde lecture ou seconde finaliste à égalité | selon le cas | 2 au plus |

- Les essais à E = ±3 attendent l'étape d : sans Dette-2, ces efforts n'ont pas d'arrivée admise (T2, § 3.C et § 3.G).
- **Non mesuré** : « Taux » sous E ; deux voies ensemble ; « Capital », Dette-1, Dette-3 ; variantes de BC3.
- **Arrêt** : statu quo non retrouvé ; résultat du moteur ou empreinte modifiés.

**Programmes** : 850 lignes d'outil et 550 de tests **en tout**, arrêt au-delà de 25 % (choix de la session). Répartition proposée, à confirmer par `coder` :

| Lot | Contenu | Outil | Tests |
|---|---|---|---|
| **A** (étape a) | lectures, ajoutées à `outils/blocs_des_options.py` ; marches de cible, aller-retour, banc de #247 ; valeurs [S] remesurées | 400 | 250 |
| **B** (étapes b à d) | V3 et V5 ; retraits de B7, hausses de B3, B13 ; tri, tableau croisé, Dette-2 | 450 | 300 |

- **Réutilisés tels quels** : `outils/fermeture_trajectoires.py` (assemblage, contrôles, linéarisation, critères 15 et 8, coût) ; `outils/fermeture_complements.py` et `outils/ratio_de_sacrifice.py` (désinflation, règle de M37).
- La règle de M37 n'est rejouée que si 2,92 est dépassé.
- Les variantes se composent en mémoire. `src/` et les sorties des outils existants ne changent pas. V4 n'est codée que si sa réserve est déclenchée. *[Annotation du 30/12/2026 (#340, M54) : vrai lors de l'instruction. Depuis, V3 est dans `src/` ; sa forme composée n'est gardée qu'en témoin, dans `outils/epargne_et_borne_du_taux.py` (§ 3.0.2).]*

#### 3.0.5 Sources

- **Lues** : Taylor (1993), p. 202-203, [texte](https://web.stanford.edu/~johntayl/Onlinepaperscombinedbyyear/1993/Discretion_versus_Policy_Rules_in_Practice.pdf) (`monnaie`).
- **Par extrait de recherche seulement, à lire avant de servir de preuve** (sites inaccessibles depuis la session) :
  - Best, Born et Menkhoff, ci-dessus ;
  - O. Coibion, Y. Gorodnichenko, E. Knotek et R. Schoenle, [Cleveland Fed WP 20-26R](https://www.clevelandfed.org/-/media/project/clevelandfedtenant/clevelandfedsite/publications/working-papers/2021/wp-2026r-average-inflation-targeting-and-household-expectations-pdf.pdf) : un an après l'annonce, la plupart des ménages américains ignoraient la nouvelle stratégie de la banque centrale ;
  - O. Coibion, Y. Gorodnichenko et S. Kumar, [NBER w21092](https://www.nber.org/papers/w21092) : chez les firmes néo-zélandaises, croyances sur l'inflation très dispersées après près de vingt-cinq ans de ciblage.
- **Non relues** : Elmendorf (1996) ; Summers (1981) et Evans (1983), jamais lues.

### 3.1 Mesures, sources et repères

- **(LA)** : `uv run python outils/lecture_inflation.py`, lot A, relancé le 30/12/2026. **(LB)** : `uv run python outils/poids_du_taux.py`, lot B, relancé le même jour. Tous les verdicts viennent de là.
- **[SD]** : sonde de `macro`, 30/12/2026, **hors dépôt**. Elle explique, elle ne fonde aucun verdict. Un chiffre [SD] qui fonderait la décision est à verser d'abord dans `outils/` (P566), dont le plafond de lignes est atteint (P700).
- **[SM]** : sonde de `monnaie`, même jour, hors dépôt.
- **Découpage par question**, admis par le gabarit : les rubriques communes (comptes, coût, état) sont dites une fois par question.
- **Sources** : § 3.0.5. Aucune source nouvelle n'a été lue pour cette instruction ; `monnaie` a relu celle de ε le 30/12/2026 (§ 6.6), et `macro` en a vérifié les tableaux 8 et 10.

### 3.2 D'où viennent les options (v1.5 et v2.0)

| Origine | Inflation lue | Taux et consommation | Mesure |
|---|---|---|---|
| **A. v1.5** (`archive/v1.5/Nations_et_Marches_v1_5.tex`) | π^e partout : taux réel du crédit (l. 564), consommation d'Euler (`eq:cH`), règle de taux, avec un plafond sur π^e (l. 1019) | par l'équation d'Euler, pour une partie des ménages | non mesuré |
| **B. v2.0** (`archive/v2.0/prototype/model.py`) | π^e partout : ménages (l. 806), entreprises (l. 854), règle de taux, avec le même plafond sur π^e (l. 1371) | par un plan d'épargne calculé à chaque pas | non mesuré ici |
| **v3, statu quo** | π\*, sauf les salaires (§ 1.2) | revenu d'intérêts seul (M27 (d)) | (LA), (LB) |

EM-R est donc la lecture la plus proche des deux premières tentatives. Leurs consommations ne sont pas reprises : la première n'a jamais été garantie exécutée, la seconde optimise à chaque pas, ce que l'architecture exclut.

### 3.3 Question A : les lectures, une par une

Équations : § 3.0.1. Pour S0, EM et EM-R : même état initial et même arrivée que S0 (A1, LA), aucun état nouveau, comptes tenus sans ligne nouvelle, 0,57 à 0,75 ms par pays-pas pour un budget de 4,33 (LA). *[Annotation du 30/12/2026 (#340) : coûts remesurés en temps processeur, machine chargée : S0 0,75, EM 0,68, EM-R 0,70 ms par pays-pas ; 0,63 à 0,72 au repos. Critère A9 toujours tenu.]*

| | Ce qui est mesuré (LA) | Défaut | Ce que le joueur verrait |
|---|---|---|---|
| **S0** | Baisse d'un point de la cible : consommation +0,75 % au tour 2, inflation mensuelle annualisée +0,20 point au tour 3 | A3 manqué ; arrêt de #247 aux pas 113 et 114 | Le premier effet va à l'envers pendant deux à trois mois |
| **E** | La bosse double : +0,40 point au tour 4 ; glissement à contresens de 0,20 point | A3 et A3 bis manqués ; contredit C32 | Pire que S0. **Écartée** : EM et EM-R tiennent A2, elle ne devient pas candidate (§ 2.7, règle 4) |
| **EM** | Plus de contresens. Mais après un point de dépense, l'écart d'inflation reste à 1,13 point au tour 120, contre 0,84 | **A5 manqué** : le taux ne monte pas assez vite face à π^e | La cible agit dans le bon sens, la partie est moins stable |
| **EM-R** | Aucune exigence A manquée. La banque centrale **relève** le taux de 0,50 point quand la cible baisse d'un point | Impôt de couverture : +0,53 point de PIB au tour 1, contre +0,18 | Un premier geste lisible, et un saut d'impôt à expliquer |
| **Témoin**, EM à a_π = 1,45 | Tient A2 au centre, A3, A3 bis et A5 ; taux +0,44 point au tour 1 | non éligible | Presque EM-R : c'est surtout la **force** de la réaction du taux qui compte. À transmettre à #322, avec le fait contraire mesuré sous V3 (§ 6.2) |

EM-R est classée première : aucune exigence A manquée, contre une pour EM. Elle est croisée avec V3 et V5.

### 3.4 Pourquoi EM tient A3, contre la prédiction

**Le fait.** Sous EM, après une baisse de cible d'un point, la consommation baisse de 0,32 % au tour 2, alors que π^e n'a pas bougé.

**La cause : l'impôt de l'État.** L'État lit toujours π\*. Son impôt de couverture (E4) compare le taux directeur à un taux de référence calculé sur la cible.
1. La cible baisse d'un point : le taux de référence baisse aussitôt de 1,01 point, le taux directeur de 0,51 seulement.
2. L'impôt monte de 0,18 point de PIB au tour 1 (LA). Les ménages reçoivent au même tour 0,18 point d'intérêts en moins, par les dividendes de la banque.
3. Leur revenu baisse donc de 0,36 point de PIB au premier ordre, 0,35 mesuré [SD]. Au tour 2, ils réduisent leur consommation de 0,31 % [M], pour 0,32 mesuré.

**La preuve** [SD]. On garde EM, et on laisse les seules règles de l'État sur l'ancienne cible.

| EM, cible −1 point | C^vol, tour 2 | Contresens de y | Contresens de l'inflation mensuelle |
|---|---|---|---|
| telle quelle (LA) | −0,32 % | 0 | 0 |
| E4 sur l'ancienne cible | +0,01 % | 0,05 % | 0,07 point |
| tout l'État sur l'ancienne cible | 0,00 % | **0,13 %** | **0,17 point** |

Avec E4 sur l'ancienne cible, l'impôt baisse de 0,18 point au lieu de monter de 0,18 : il compense les intérêts perdus, à 0,01 point de PIB près. E4 explique donc tout l'écart du tour 2. Avec tout l'État sur l'ancienne cible, EM manquerait A3, comme prédit : la prédiction raisonnait sur les ménages, les entreprises et la banque centrale, et oubliait l'État.

**Ce que cela change**
- **EM ne tient A3 que grâce à l'État.** EM-R le tient aussi sans lui, parce que sa banque centrale relève le taux [SD]. La consommation y baisse des mêmes 0,32 % au tour 2 : l'impôt monte de 0,53 point, les intérêts reçus de 0,18. La perte de revenu est la même que sous EM, 0,35 point de PIB au tour 1 [SD].
- **S0 × V3 en dépend aussi.** Avec E4 sur l'ancienne cible, sa consommation monterait de 0,28 % au tour 2, et A3 (b) serait manqué [SD]. Toute retouche de E4 oblige donc à rejouer A3.

### 3.5 Question B : les voies

Équations : § 3.0.2. V3 et V5 tiennent B1, B3 (a) et B11 sous les deux lectures ; de 0,60 à 0,90 ms par pays-pas (LB). *[Annotation du 30/12/2026 (#340) : coûts remesurés en temps processeur, machine chargée : S0 0,67, S0 × V5 0,70, S0 × V3 0,66, EM-R × V5 0,73, EM-R × V3 0,68 ms par pays-pas ; 0,63 à 0,72 au repos. Critère B11 toujours tenu.]*

| | S0 × V3 | S0 × V5 | EM-R × V3 | EM-R × V5 |
|---|---|---|---|---|
| Un point de taux, 12 tours : plus grand effet sur l'inflation | −0,98 point (tour 14) | −0,84 | −0,94 *[31/12/2026 : −0,95, annotation du § 4]*, puis +1,04 | −0,80 *[31/12/2026 : −0,81, annotation du § 4]* |
| Consommation, tours 1 à 12 | **−0,79 %** | +0,21 % | −0,74 % | +0,29 % |
| Consommation, tours 1 à 36 | −0,05 % | +0,13 % | −0,13 % | +0,13 % |
| Consommation, taux tenu 120 tours, au tour 120 | +0,87 % | +1,79 % | +1,80 % | +4,67 % |
| Retrait en une fois d'une hausse : rebond/pic | 0,82 | 0,62 | **1,10** | 0,87 |
| Retrait par quarts : rebond/pic | 0,29 | 0,25 | 0,45 | 0,24 |
| Borne de saisie d'une hausse | 5 | 4 | 2 | 2 |

*(LB ; retraits : hausse d'un point.)*

- **V3 déplace la consommation dans le temps, elle ne la réduit pas durablement.** Sur trois ans, presque tout est rendu. Une hausse tenue dix ans finit par enrichir les ménages, comme au statu quo. À dire au joueur.
- **V5 agit par l'investissement seul.** La consommation monte quand le taux monte : B4 est manqué, et le défaut signalé par #337 s'aggrave.
- **EM-R amplifie le rebond.** *Hypothèse, non isolée* : quand une hausse a fait baisser l'inflation, π^e baisse aussi ; la règle abaisse alors le taux deux fois, pour π^e et pour l'écart à la cible.
- **V3 demande une constante de plus dans l'état.** La maquette reçoit ϱ̄_D à sa construction. Dans le moteur, elle se range comme ϱ̄_L : constante résolue, tenue avec l'état. Ce n'est pas une dynamique nouvelle, mais A9 et B11 (« aucun état nouveau ») ne le montrent pas.
- **Postes et flux** : aucune ligne nouvelle. V3 change le partage du revenu entre consommation et dépôts ; V5, le volume investi et le crédit demandé.
- **Instabilités connues** : ni la 13 (normes figées à l'état initial), ni la 17 (rayon sous 1 sur toute la grille, gain de −0,34 à 2 % sous V3) (LB).

### 3.6 Prédictions du § 2.5 : ce qui est démenti

Les deux programmes jugent vingt-sept prédictions : vingt-deux confirmées, quatre démenties (ci-dessous), et une écrite « peut-être », réalisée (EM lève l'arrêt de #247 sur 120 pas).

| Prédiction | Mesure | Explication |
|---|---|---|
| E : poussée de demande au tour 2, +0,62 point de PIB | +0,38 (LA) | La prédiction gardait la consommation de S0 (+0,75 %) ; elle n'est que de +0,39 %. Les entreprises, lisant π^e, ne réduisent plus leur trésorerie visée (F2) et ne versent plus le dividende exceptionnel du tour 1. En remettant F2 sur π\*, la consommation remonte à +0,69 % [SD] |
| EM : A3 (a) manqué | tenu (LA) | L'impôt de l'État (§ 3.4) |
| EM-R : ne lève pas l'arrêt de #247 | levé sur 120 pas (LA) | L'arrêt est **repoussé**, au pas 175 à 2 % [SD] : la lettre d'A8 est démentie, l'intuition non |
| S0 × V3 : borne de saisie de 3 ou 4 points | 5 (LB) | Prédiction tirée de la forme 2, juste sous zéro à +5 points (−0,06 %). V3 freine un peu moins pour une forte hausse (1 − e^{−εx} < e^{εx} − 1) : +0,03 %. L'écart entre 4 et 5 tient à moins de 0,1 point |

- **Confirmées, parmi les plus utiles** : bosse aggravée sous E ; A3 tenu sous EM-R ; saut d'impôt de 0,53 point ; S0 × V3 semblable à la forme 2 à 0,9 % près sur A5, A7, B4, B5 et B7, avec le même rayon à 1,9e−10 près ; R de V5 (0,61 pour 0,63).
- **Précision sur le saut d'impôt d'EM-R.** Le § 2.5 le dit « sans effet au premier ordre sur le revenu privé net ». C'est exact du **supplément** par rapport à EM : 0,36 point d'impôt en plus, rendu par 0,36 point d'intérêts. Le revenu net des ménages est le même sous EM et EM-R (−0,35 point de PIB au tour 1) [SD]. Ce n'est pas vrai du saut entier : par rapport au contrôle, ce revenu baisse. La prédiction n'est pas démentie, mais sa rédaction prêtait à confusion. Les programmes n'en jugent que la valeur, 0,53, confirmée : le compte ci-dessus ne change pas.
- **Non mesurées** : EM × V3 (EM n'est pas classée première) ; critère 1 (a) de T2 (§ 2.6).
- **Aucune prédiction chiffrée n'avait été écrite** pour EM-R × V3, dont le rebond manque B7.

### 3.7 Borne de saisie du taux

**La règle du § 2.5 rend 5 points** sous S0 × V3 : plus bas taux directeur de 0,034 % (hausse de 12 tours, tour 15) et de 0,137 % (60 tours) (LB). La règle n'est pas changée.

**Utilisable, mais seulement comme borne provisoire de la première tranche.** Elle vaut pour un seul choc, parti de la référence. Dès qu'un autre s'ajoute, le taux passe sous zéro [SD] :

| Hausse, 12 tours, puis retrait en une fois | +3 | +4 | +5 |
|---|---|---|---|
| seule (LB) | 1,21 % | 0,62 % | 0,03 % |
| répétée un an plus tard | 0,93 % | 0,26 % | **−0,41 %** |
| avec un demi-point de PIB de dépense en moins | 0,80 % | 0,21 % | **−0,38 %** |
| avec un point de PIB de dépense en moins | 0,39 % | **−0,20 %** | ~~−0,79 %~~ **−0,78 %** |

- **Un taux négatif n'arrête pas le moteur** : B3 (a) est tenu même à −3,29 % *[31/12/2026 : −3,32 %, annotation du § 4]* (LB, EM-R × V3). Le risque porte sur le sens économique et l'affichage : c'est l'objet de #223.
- **Avec Dette-2, la même règle rend 4 points** : à +5, le taux descend à 0,017 % pour 12 tours et à −0,016 % pour 60 [SD].
- **À ε = 5, elle rend 3 points** [SD].
- **Retirée par quarts, une hausse de 5 points** laisse le taux au-dessus de 2,4 % [SD] : le danger vient du retrait brutal.
- **Hausses en série pendant 120 tours**, pire de douze calendriers : 0,90 % à +3, 0,21 % à +4, **−0,46 %** à +5 [SD]. La borne de 5 peut donc céder avec le seul levier de taux ; celle de 4 tient. D'où l'avis final du § 5.5, condition 3 : la règle rend 5, j'ouvrirais à 4.

*Annotation du 30/12/2026 (#340, P566).* Les trois lignes du tableau alors issues de sondes [SD], et les hausses en série, sont maintenant publiées par `uv run python outils/epargne_et_borne_du_taux.py`, tableau « Plus bas taux directeur sur 120 tours ». Toutes sont retrouvées, sauf une au dernier chiffre : −0,78 % au lieu de −0,79 % (−0,7845 mesuré). **À noter pour la borne de P702** : une hausse de 4 points jointe à un point de PIB de dépense en moins mène à −0,20 %. La borne de 4 points ne garantit donc un taux positif que si le taux est le seul levier (#223). Restent des sondes [SD] : le cas de Dette-2 et le retrait par quarts. *[Annotation du 31/12/2026 (`monnaie`) : cette phrase vaut à π\* = 2 %. À π\* = 0, la borne de 4 points ne garantit pas un taux positif, même si le taux est le seul levier : il descend à −1,40 % après une hausse de 4 points, à −0,81 % après 3 (hausses de 12 tours ; sonde hors dépôt).]*

### 3.8 Sensibilité à ε, hors verdict

Le verdict se rend à ε = 2,5 (§ 2). Sous S0 × V3, **les deux bouts de la grille manquent une exigence** [SD] :

| ε | A3 (b), C^vol (≤ 0,1 %) | B5, R (≥ 0,5) | B7, retrait en une fois (< 1) | Plus bas taux à +5 points (la plus basse des deux durées) |
|---|---|---|---|---|
| 1,25 | **0,35** | **0,46** | 0,65 | 0,59 % |
| **2,5** (LB) | 0 | 0,73 | 0,82 | 0,03 % |
| 5 | 0 | 1,35 | **1,085** | −1,45 % |

- Ces trois critères sont tenus ensemble pour ε compris entre 2,05 et 4,25 environ [SD]. La lecture d'Elmendorf faite pour T2 donnait 2,3 à 4,5 à l'impact (T2, § 3.0 ; 2,1 à 4,0 recalculé depuis les élasticités du tableau 8, § 6.6) : les deux plages se recouvrent en grande partie.
- **Conséquence.** La conformité de S0 × V3 n'est pas robuste à toute la grille. La stabilité, elle, l'est (B2, LB).
- **Interdit** : prendre cette plage pour choisir ε. La valeur reste 2,5, arrêtée avant l'essai. Une source nouvelle qui la déplacerait hors de la plage rouvrirait la décision.
- EM-R × V3 n'est pas plus robuste : B5 manqué à 1,25 ; A3 (a), A6 et B7 manqués à 5 [SD].

*Annotation du 30/12/2026 (#340, P566).* Les lignes ε = 1,25 et ε = 5 du tableau sont maintenant publiées par `uv run python outils/epargne_et_borne_du_taux.py`, tableau « Sensibilité à η_D », et retrouvées ; la borne de saisie de 3 points à ε = 5 aussi (§ 3.7). Restent des sondes [SD] : la plage de 2,05 à 4,25 et la ligne sur EM-R × V3.

### 3.9 #247 : l'arrêt est repoussé, non supprimé

- **Dans la fenêtre du critère, il disparaît** : 120 pas exécutés aux trois cibles sous S0 × V3 (LB).
- **Par quel mécanisme ?** Le taux monte, les ménages épargnent plus et dépensent moins : la spirale est freinée. L'inflation culmine à 55 % au lieu de 97 %, et le taux réel du crédit lu par les entreprises n'est que de 0,60 par an au pas 119, contre 1,35 au pas 112 sous S0 [SD].
- **La cause de fond demeure** : S1 lit toujours π\*, et S6 fait toujours fondre l'investissement. Au pas 119, il ne vaut plus que 0,03 % de la production, contre 14 % à la référence. L'arrêt revient aux pas 609, 604 et 574 (cibles de 0, 2 et 10 %) [SD]. `audit` n'avait pas trouvé d'arrêt sur 360 pas : c'est cohérent.
- **Lire π^e ne suffit pas non plus** : sans voie du taux, l'arrêt revient au pas 211 sous E, 265 sous EM et 175 sous EM-R, à 2 % [SD].
- **Sort de l'issue.** La règle 6 du § 2.7 s'applique à la lettre : sous S0 × V3, **#247 se ferme avec le code**, non avec cette PR. L'échec attendu de `test_echelle_effondree.py` devient alors un test ordinaire. Avant de fermer, porter à #143, qui suit le même refus de S6, le fait que l'arrêt n'est que repoussé.
- Si le statu quo est gardé, #247 reste ouverte et rejoint #321 et #143.

## 4. Tableau comparatif

Verdicts du lot A (LA) et du lot B (LB), à la valeur centrale. Équations : § 3.0.1 et § 3.0.2. « Non lu » : hors du plan de mesure (§ 3.0.4).

| Critère | S0 | EM | EM-R | **S0 × V3** | S0 × V5 | EM-R × V3 | EM-R × V5 | Établi au |
|---|---|---|---|---|---|---|---|---|
| **A1** arrivée | tenu | tenu | tenu | non lu (a) | non lu | tenu | tenu | § 3.3 |
| **A2, B2** stabilité : pire rayon | tenu, 0,9983 | tenu, 0,9989 | tenu, 0,9984 | tenu, 0,9986 | **non mesurable** (b) | tenu, 0,9986 | **non mesurable** (b) | § 3.5 |
| **A3** pas de contresens | **manqué**, 0,143 % ; 0,205 pt ; 0,749 % | tenu | tenu | tenu | **manqué** (b) : 0,89 % | tenu | tenu | § 3.3, § 3.4 |
| **A3 bis** cible suivie, tour 120 | tenu, 1,00 et 1,02 | tenu, 0,92 et 0,94 | tenu, 0,93 et 0,94 | tenu, 0,97 et 0,98 | tenu, 1,04 et 1,05 | tenu, 0,94 et 0,94 | tenu, 1,02 et 1,02 | § 3.3 |
| **A4** aller-retour, cible +1 (mesure) | « sous l'affichage » ; k = 12 : arbitrage | comme S0 | « non classé » ; k = 12 : arbitrage | « non classé » ; k = 12 : arbitrage | non lu | non lu | non lu | § 3.3 |
| **A5** écart d'inflation, E = +1, tours 60 et 120 | tenu, 1,21 et 0,84 | **manqué**, 1,33 et 1,13 | tenu, 1,07 et 0,91 | tenu, 0,77 et 0,56 | tenu, 0,67 et 0,36 | tenu, 0,83 et 0,58 | tenu, 0,69 et 0,42 | § 3.3 |
| **A6** signe du taux | tenu | tenu | tenu | tenu | tenu | tenu | tenu | § 3.5 |
| **A7, B6** coût de désinflation | tenu, 2,87 | tenu, 2,80 | tenu, 2,85 | tenu, 2,86 | tenu : 3,16, la règle de M37 conclut (λ_e = 3,2) | **tenu à la lettre, non probant** (c), 0,24 | **tenu à la lettre, non probant** (c), 0,47 | § 3.5 |
| **A8** #247, 120 pas (mesure) | arrêt, 114, 113, 114 | aucun arrêt | aucun arrêt | aucun arrêt | non lu | non lu | non lu | § 3.9 |
| **A9, B11** comptes et coût | tenu | tenu | tenu | tenu | tenu | tenu | tenu | § 3.3, § 3.5 |
| **A10, B10** texte et source | texte (d) | texte (d) | texte (d) | texte (d) | texte (d) | texte (d) | texte (d) | § 5.4 |
| **B1** arrivée sans les vitesses | tenu | non lu | non lu | tenu | tenu | tenu | tenu | § 3.5 |
| **B3** aucun refus ; borne | tenu ; 5 | non lu | non lu | tenu ; 5 | tenu ; 4 | tenu ; 2 | tenu ; 2 | § 3.7 |
| **B4** consommation, tours 1 à 12 | **manqué**, +0,07 % | non lu | non lu | tenu, −0,79 % | **manqué**, +0,21 % | tenu, −0,74 % | **manqué**, +0,29 % | § 3.5 |
| **B5** poids du taux, R | **manqué**, 0,18 | non lu | non lu | tenu, 0,73 | tenu, 0,61 | tenu, 0,79 (e) *[31/12/2026 : 0,80, annotation du § 4]* | tenu, 0,60 | § 3.5 |
| **B7** rebond : une fois ; quarts | tenu, 0,31 ; 0,16 | non lu | non lu | tenu, 0,82 ; 0,29 | tenu, 0,62 ; 0,25 | **manqué**, 1,10 ; 0,45 | tenu, 0,87 ; 0,24 | § 3.5 |
| **B13** relance par la baisse du taux, 12 ; 120 tours (mesure) | sans effet ; perdant | non lu | non lu | sans effet ; perdant | sans effet ; perdant | perdant ; perdant | sans effet ; perdant | § 3.5 |
| **Exigences manquées ; non mesurables** | 3 ; 0 | 1 ; 0 (liste A) | 0 ; 0 (liste A) | **0 ; 0** | 2 ; 1 | 1 ; 0 | 1 ; 1 | § 2.7 |

- **(a)** A1 n'était pas au plan pour S0 × V3. B1 y montre une arrivée reproduite par le moteur à 3,7e−15 près (LB). A1 lu en sonde y est tenu, toutes lignes [SD].
- **(b)** *A2 et B2, S0 × V5 et EM-R × V5 : « non mesurable »* (lecture de `monnaie`). À η_r = 3,5 et π\* = 2 %, deux racines sont trop proches pour être attribuées ; branche sans verdict (méthode du critère S1 (J3), #243 ; même cas que « Capital » dans T2, P690). Fait mesuré, sans verdict : rayon d'au plus 0,9968 sous les deux attributions (sonde d'`audit`, hors dépôt). Compté « tenu », EM-R × V5 passerait devant EM-R × V3 ; la finaliste ne changerait pas. *A3, S0 × V5* : la partie (b) du critère est manquée, la partie (a) tenue.
- **(c)** *A7, EM-R × V3 et EM-R × V5 : « tenu à la lettre, non probant »* (lecture de `monnaie`). Le ratio (0,24 et 0,47) est lu sur un creux passager, au tour 18. Au tour 30, la production est encore 0,68 et 0,60 % sous le contrôle, alors que la méthode de Ball la suppose revenue à sa tendance. Aux creux suivants, il vaut 3,07 (tour 453) et 3,31 (tour 119), au-dessus de 2,92 [SM]. **Ces valeurs ne montrent pas une désinflation moins coûteuse.** Retenir l'un de ces couples demanderait d'abord de verser ces chiffres dans `outils/` (P566) et de corriger pour l'avenir la règle du creux, avant le recalage de λ_e (P688).
- **(d)** Exigences de texte : phrases et sources au § 5.4, jugement de `jeu` au § 7.
- **(e)** *B5, EM-R × V3 : « tenu »* (lecture de `monnaie`). R = 0,79 est lu sur le rebond (+1,04 point, tour 26) et non sur l'effet attendu (−0,94 point, tour 14), qui donnerait 0,72. *[31/12/2026 : 0,80 ; −0,95 ; 0,73, annotation en fin de § 4]* Même verdict ; le rebond est jugé par B7, manqué.
- **Hors tableau** : E manque A3 et A3 bis ; le témoin tient les quatre critères lus (§ 3.3).
- **EM-R sans voie du taux** : hors du plan pour la liste B. Elle manquerait B4 (+0,09 %) et B5 (R = 0,18) [SD]. Changer la lecture ne donne donc aucun poids au taux.
- **Finaliste avec Dette-2** (LB, étape d) : A2, A5, A6, B2 et B5 tenus (R = 0,74) ; coût de désinflation **3,18**, publié sans verdict (P688). Dépense de ±3 points : 720 pas sans divergence ; à −3, le taux descend à −4,52 %.

> **Annotation du 31/12/2026** (`monnaie` ; #56, P739, ADR 0022, critère D2 ; décision M54 et verdicts inchangés, P269). *Mesures d'EM-R sous choc de taux.* L'ancienne voie relevait r̂\* de h/(1 + π\*). Sous EM-R, la règle multiplie (1 + r̂\*) par (1 + π^e) : le taux était donc relevé de h(1 + π^e)/(1 + π\*), et non de h. L'écart est de 0,5 % au plus pour un point tenu 12 tours, de 3,7 % au plus pour 5 points tenus 60 tours. Le levier `ecart_taux` injecte h exactement. Les autres lectures ne sont pas touchées. Le critère D2 (mêmes séries à 10⁻¹² près) est **manqué sur EM-R**, pour cette seule cause, et tenu ailleurs.
>
> Les valeurs d'instruction ne sont pas réécrites. Celles qui bougent à leur précision d'affichage (`uv run python outils/poids_du_taux.py`) :
>
> | Lieu | Grandeur | Publié | Remesuré |
> |---|---|---|---|
> | § 3.5, § 4 (e), § 7.2 | EM-R × V3, plus grande baisse du glissement, point | −0,94 | −0,95 |
> | § 3.5, § 7.2 | EM-R × V5, plus grand effet sur le glissement, point | −0,80 | −0,81 |
> | § 3.7 | EM-R × V3, plus bas taux, +5 points, 12 tours | −3,29 % | −3,32 % |
> | § 4, B5 et (e) | EM-R × V3, R | 0,79 | 0,80 |
> | § 4 (e) | EM-R × V3, R lu sur l'effet attendu | 0,72 | 0,73 |
>
> Inchangés à leur précision : B7 (1,10 et 0,45 ; 0,87 et 0,24), borne de saisie (2 points), B4 (−0,74 et +0,29 %), B5 d'EM-R × V5 (0,60).
>
> Les sondes sur EM-R des § 3.8 et § 4 ont été refaites par le levier (`monnaie`, hors dépôt) : mêmes valeurs publiées, mêmes verdicts.

## 5. Avis de l'expert pilote

*`macro`, 30/12/2026. Révisé le même jour après les avis de `monnaie` (§ 6) et de `jeu` (§ 7), qui portent sur la première version. Points changés : § 5.7.*

### 5.1 Recommandation

**Question A (#263) : garder la lecture actuelle, S0, et la déclarer.** Ménages et entreprises raisonnent avec la cible, les salaires avec l'inflation constatée. Changer la lecture ne renforce pas le taux et, avec V3, aggrave le rebond.

**Question B (#337) : retenir V3, épargne des ménages sensible au taux, avec ε = 2,5.** C'est le seul couple qui tient toutes les exigences lues ; il corrige A3, B4 et B5, les trois défauts du statu quo.

Les deux réponses vont ensemble : **sans V3, garder S0 laisse A3 manqué.** Si la question B est refusée, la question A est à reposer.

### 5.2 Les issues possibles

| Issue | Décisions rouvertes | Ce que le joueur verrait | Conditions de suivi |
|---|---|---|---|
| **S0 seul** : éligible, trois défauts acceptés par décision | aucune | Un taux presque sans effet : un quart de point ne se voit pas. Une cible plus basse fait d'abord consommer plus | Déclarer A3, B4 et B5 au joueur ; #247 ouverte ; équilibre entre leviers (#56) à revoir avant la tranche |
| **S0 × V3 : recommandée** | M27 (d), M34, C14 | Un point de taux pendant un an : production −1,2 % au tour 8, consommation −1,3 % au tour 4, inflation −1,0 point au tour 14. Retiré d'un coup : inflation +0,8 point au tour 26 | § 5.5 |
| **EM-R × V3** : non recommandable, B7 manqué | M27 (a) et (d), M28 (b), M30, M32, M34, C14 | Une cible plus basse fait **monter** le taux : geste clair. Mais retirer une hausse d'un coup défait plus qu'elle n'a fait | Dérogation sur B7 ; hausse limitée à 2 points ; notes (c) et (e) |
| **EM-R × V5** : non recommandable, B4 manqué, stabilité non mesurable | M27 (a), M28 (b et η_r), M30, M32 | Le taux agit sur les entreprises ; la consommation **monte** quand le taux monte | Dérogation sur B4 ; source de η_r à lire ; hausse limitée à 2 points ; note (c) |

### 5.3 Ce qui plaide contre la recommandation

1. **V3 compense le défaut d'A3, elle ne le supprime pas.** Les ménages croient toujours aussitôt à la nouvelle cible. Le taux réel qu'ils lisent monte, et ce frein l'emporte sur la poussée. Cela dépend de ε : à 1,25, A3 et B5 sont manqués [SD].
2. **ε est mal connu.** Sa source calcule, sur un modèle de cycle de vie, un effet de court terme ; un autre modèle de la même étude donne le signe contraire. L'effet durable serait plus fort, et il est contesté. À 5, B7 est manqué [SD].
3. **Le rebond est fort.** B7 est tenu sur le glissement (0,82). Mais sur l'inflation mensuelle annualisée, le rebond dépasse le pic (1,41 contre 1,38 point), comme sur la consommation (1,34 contre 1,32 %) (LB). `jeu` le juge acceptable si le joueur est averti et peut l'éviter (§ 7.3) ; V4 reste en réserve (§ 3.0.2).
4. **Le coût d'une désinflation avec Dette-2 vaut 3,18, pour 2,92 au plus.** Avec la forme 2, qui a le même effet au premier ordre, la règle de M37 ne concluait pas sur λ_e (T2, § 5.7). La règle de M37, rejouée sur S0 × V3 avec Dette-2, ne conclut pas non plus [SM] (§ 6.3). **C'est le risque le plus lourd** : le recalage unique du rang 6 peut échouer. Il est surtout de méthode : la règle retient des creux passagers à λ_e faible ; hors de ces points, la courbe descend et passe sous la borne à partir de 3,3 [SM].
5. **La lecture reste peu réaliste quand l'inflation s'emballe.** À 50 % d'inflation, les ménages déflatent encore par 2 %. Le modèle en sort plus stable, pour une raison fausse. Deux travaux connus par extrait seulement (§ 3.0.5) suggèrent que le public suit mal la cible.
6. **EM-R est plus propre sur le fond** : aucune exigence A manquée, un premier geste de la banque centrale dans le bon sens. Si la liste B n'existait pas, elle serait mon choix pour la question A.
7. **La conformité dépend aussi de la règle de taux.** Parmi les quatre valeurs d'a_π essayées par `monnaie` (§ 6.2), S0 × V3 tient les six exigences relues (A3, A5, A6, B4, B5, B7) à 0,5 et 1 ; à 0,25, A3 est manqué ; à 1,45, A3 et B7 le sont [SM ; A3, A5, B5 et B7 retrouvés par `macro`]. À a_π = 1, B7 n'a presque plus de marge (0,97). V3 réduit donc le choix laissé à #322.

**Pourquoi je maintiens l'avis.** Les points 1 et 2 portent sur la grille ; les critères jugent la valeur centrale, fixée avant l'essai. Le point 3 est accepté par `jeu` sous avertissement. Le point 4 demande de corriger la règle du creux avant le rang 6, ce qui peut se faire. Le point 7 ne touche pas le réglage en vigueur (0,5) : il borne le travail de #322, sans changer la décision d'aujourd'hui. EM-R × V3 rouvre en plus M27 (a), M28, M30 et M32, et manque une exigence validée par le mainteneur (P696). Le statu quo laisse au joueur un levier principal qui ne pèse rien.

### 5.4 Textes demandés par A10 et B10

- **Phrases** : les trois ci-dessous sont ma première version. `jeu` les réécrit au § 7.5, et **je retiens les siennes**.
- **Pour le joueur, S0** : « Les ménages et les entreprises comptent sur votre cible d'inflation. Les salariés, eux, regardent l'inflation des derniers mois. »
- **Pour le joueur, V3** : « Quand les dépôts rapportent plus, les ménages épargnent d'abord et dépensent ensuite. Si vous baissez le taux d'un coup, cette dépense revient d'un coup. »
- **Changement de cible sous S0 × V3** (baisse d'un point, tour 1, LB) : taux directeur −0,51 point ; impôt +0,18 point de PIB ; taux réel constaté −0,51 point, taux réel rapporté à la cible +0,49. Les deux taux réels affichés (M42) partent en sens contraires, et les ménages suivent le second : à expliquer.
- **Variante EM-R** : « Tous regardent l'inflation des derniers mois. » Taux directeur +0,50 point, impôt +0,53 point de PIB.
- **Source de ε** : Elmendorf (1996), tableau 8, relue par `monnaie` le 30/12/2026 ; calcul de court terme sur un modèle de cycle de vie, pour une hausse **permanente** du taux. V3 suppose donc que les ménages croient durable chaque taux affiché : choix de conception, à déclarer (§ 6.6). La forme exponentielle et le report de cet effet sur la richesse durable sont des **choix de conception** (P208) ; l'effet durable propre n'est pas représenté.
- **Source de η_r (V5)** : extrait seulement, donc « choix de conception, source non lue ». Aucun effet durable.
- **Lecture π\*** : choix de conception déclaré (M27, M28, M30), non un fait établi.

### 5.5 Conditions si S0 × V3 est retenue

1. **Source de ε relue** (`monnaie`, 30/12/2026) ; ε ne change pas sans source nouvelle, et jamais d'après R.
2. **Norme ϱ̄_D figée**, rangée avec l'état comme ϱ̄_L (instabilité 13).
3. **Borne de hausse : ouvrir à 4 points, à π\* = 2 %, avec une alerte au-delà de 3 *(31/12/2026 : dès 3 points, P728.)*** (`monnaie`, § 6.4 ; `jeu`, § 7.6). La règle du § 2.5 rend 5, et ce résultat reste publié ; ouvrir à 4 est une prudence d'usage, que le mainteneur accepte ou refuse, non un critère déplacé. Motif : 5 peut céder avec le seul levier de taux, 4 non (§ 3.7), et 4 est ce que la règle rendra avec Dette-2 [SD]. Borne provisoire (P689), rejouée à chaque pièce ajoutée et à toute autre cible. #223 est tranchée avant d'ouvrir un second levier.
4. **Rebond annoncé au joueur** (P696), dès la première tranche, par les textes de `jeu` (§ 7.4) : un quart de la hausse tous les six mois, et le piège du retour à la règle.
5. **Après Dette-2 et #322** : A3, A5, B4, B5, B7 et le coût de désinflation rejugés. Si la règle de M37 ne conclut pas au rang 6, même corrigée (condition 10), la borne est publiée « non tenue » et le mainteneur tranche.
6. **E4, ou toute autre règle de l'État qui lit π\*, modifiée ou ajoutée** (dont b̄(π\*) de Dette-2) : A3 rejoué (§ 3.4).
7. **Ajout à C14** (`monnaie`, § 6.6) : « ou, signe et stabilité étant tenus, rapport R hors de 1/2 à 2, lu comme au critère B5 de la fiche T3 (P697) ». La décision dit aussi pourquoi l'ordre de recours est abrégé : V5 manque B4, les autres recours n'ont pas été mesurés.
8. **#54** : sous S0 × V3, une hausse de cible d'un ou trois tours est « non classée par la lettre » (G_24 de +0,006 et +0,039 %, G_60 négatif) (LB). À signaler, sans contrepartie exigée (§ 2.6).
9. **#322** reçoit le résultat du témoin (§ 3.3) et le tableau d'a_π du § 6.2, qui vont en sens contraires. A3, A5 et B7 sont rejugés à chaque réglage essayé ; un réglage qui en fait manquer un sous V3 revient au mainteneur.
10. **Règle du creux de M37 corrigée avant le rang 6**, par une décision à part citant M37 et M38 : texte écrit avant toute mesure de λ_e aux réglages de #322, courbe du § 6.3 déclarée déjà connue.
11. **Déclaré dans la spécification et au joueur** : la cible est crue aussitôt, et chaque taux affiché est lu comme durable (§ 6.7).

**Visa.** Coder V3 ne change pas l'état de référence, mais change les trajectoires sous choc : tableau avant / après et visa du mainteneur.

### 5.6 Place du code

Je conseille la **branche 1 du cadrage** (feuille de route, § 2), avec #323 : la pièce y entre dans le moteur assemblé, avant la première tranche, sans rouvrir le périmètre de la branche actuelle, qui ne touche pas `src/`. La branche actuelle se limite à la décision et à une section « décidée, non codée » de la spécification, comme pour Dette-2.

### 5.7 Points révisés après les avis

| Point | Première version | Version retenue | Origine |
|---|---|---|---|
| Borne de hausse | 5 points, provisoire | 4 points à π\* = 2 %, alerte au-delà de 3 *(31/12/2026 : dès 3 points, P728.)* ; la règle rend toujours 5 | `monnaie`, § 6.4 ; `jeu`, § 7.6 |
| Ajout à C14 | « une fois ce critère adopté comme exigence du J4 » | renvoi au critère B5 | `monnaie`, § 6.6 |
| Source de ε | à relire avant de coder | relue ; calcul sur un modèle, non une mesure | `monnaie`, § 6.6 |
| Recalage de λ_e | risque signalé | règle du creux à corriger avant le rang 6 | `monnaie`, § 6.3 |
| #322 | reçoit le témoin | reçoit aussi la sensibilité de V3 à a_π | `monnaie`, § 6.2 |
| Phrases, rebond | trois phrases ; « par étapes » | textes de `jeu`, un quart tous les six mois | `jeu`, § 7.4 et § 7.5 |

**La recommandation ne change pas** : S0 pour #263, V3 à ε = 2,5 pour #337.

## 6. Avis de l'expert consulté

*`monnaie`, 30/12/2026. Avis formé sur le § 4 et les sorties (LA) et (LB), puis confronté au § 5. Critères et coefficients inchangés (P262).* **[SM]** : sonde de `monnaie`, hors dépôt, sans verdict ; à verser dans `outils/` si la décision s'appuie dessus (P566). [M] et [SD] : comme au § 3.

### 6.1 Position

| Question | Position | En bref |
|---|---|---|
| **A (#263)** | **D'accord : garder S0**, avec V3 | Choix de cohérence avec la règle de taux actuelle, non lecture plus juste. À rejuger avec #322 |
| **B (#337)** | **D'accord : retenir V3**, ε = 2,5 | Seul couple sans exigence manquée. Le coût de désinflation et ε restent ouverts |

**Deux désaccords avec le § 5.5** : la borne de saisie (§ 6.4) ; le texte ajouté à C14 (§ 6.6).

### 6.2 Question A : pourquoi S0 tient avec la règle de taux actuelle

- **S0 et BC1 vont ensemble** [M]. La règle relève le taux de 0,5 point par point d'inflation. Sous S0, ménages et entreprises y voient 0,5 point de taux réel en plus : la demande freine. Sous EM, ils voient 0,5 point en moins, tant que l'action intégrale n'a pas joué : d'où A5 manqué. EM-R corrige ce défaut en ajoutant π^e à la règle. **Ne jamais changer la lecture sans la règle, ni l'inverse sans rejouer A3, A5 et B7.**
- **EM-R est la meilleure forme pour une banque centrale**, et je rejoins `macro` : sans la liste B, je la choisirais. Mais avec V3 elle manque B7 (1,10) et ramène la borne de hausse à 2 points (LB). L'explication du § 3.5 tient en ordre de grandeur : après une hausse d'un point, le plus bas taux est 0,69 point plus bas que sous S0 × V3 (LB) ; la baisse de π^e, d'environ un point, y suffit [M].
- **Ce que S0 suppose** : une cible crue aussitôt et sans réserve par les ménages et les entreprises. C'est une simplification déclarée, non un fait. Elle n'allège presque pas la désinflation : 2,87 sous S0, 2,85 sous EM-R (LA). Ce coût vient surtout des salaires, qui lisent π^e dans les deux cas.
- **Fait nouveau pour #322** [SM]. S0 × V3 n'est conforme que pour une partie des réglages, a_I restant à 0,25 :

| a_π | A3 | R (B5) | B7, une fois ; quarts (hausse) |
|---|---|---|---|
| 0,25 | **manqué**, (b) : 0,23 % | 0,74 | 0,75 ; 0,41 |
| 0,5 (LB) | tenu | 0,73 | 0,82 ; 0,29 |
| 1 | tenu | 0,72 | 0,97 ; 0,47 |
| 1,45 | **manqué**, (a) : 0,39 % et 0,33 point | 0,85 | **1,15 ; 0,82** |

Le témoin du § 3.3 plaide pour un a_π fort, V3 contre : **#322 doit recevoir les deux faits**. A5, A6 et B4 sont tenus aux quatre valeurs.

> *Annotation du 30/12/2026 (`architect`, d'après `monnaie`, #340).* **La ligne a_π = 1,45 a été mesurée dans une économie instable**, ce que l'avis ne disait pas. Sous V3, elle est au-delà de la limite du critère S1 (J3), entre 1,38 et 1,385 ; en trajectoire, le cycle d'environ 18 tours grossit à partir de 1,44. Ses valeurs ne décrivent donc pas un réglage utilisable. Le témoin du § 3.3 (a_π = 1,45 sans V3) reste valable : le cycle s'y amortit.

### 6.3 Coût de désinflation : le risque sur λ_e est réel, mais il est de méthode
**Règle de M37 rejouée en entier, 47 points, contrôles tous tenus** [SM] :

| Configuration | À λ_e = 2,5 | Lecture de la règle |
|---|---|---|
| S0 × V3 | 2,86 | concluante ; plus petite valeur admise : 2,4 |
| S0 × V3 avec Dette-2 | 3,18 | **non concluante** : la courbe remonte à λ_e = 0,3 et 0,4 |

- **La remontée vient du repérage du creux.** À λ_e = 0,2 et 0,3, la règle retient un creux passager, aux tours 17 et 18 : le ratio y est même négatif. À 0,4, elle retient le tour 142. C'est le défaut de la note (c) du § 4.
- **Hors de ces deux points, la courbe descend sans remonter** et passe sous 2,92 à partir de 3,3. La borne est donc accessible dans la grille (4 au plus). Le rayon n'y bouge pas au centre (0,9969). **3,3 est indicatif : aucune valeur n'est proposée**, et #322 peut la déplacer.
- **Une partie du dépassement est un effet de date.** Avec Dette-2, le creux retenu passe du tour 443 au tour 85. Lu au creux local suivant (tour 292), le ratio serait de 2,923, juste au-dessus de la borne.
- **Conséquence.** `macro` écrit que le recalage « peut échouer ». Je précise : à règle inchangée, il s'arrêtera sans doute, comme ici. **Condition** : corriger la règle du creux avant le rang 6, dans une décision à part citant M37 et M38. Le texte s'écrit avant toute mesure de λ_e aux gains de #322, et la courbe ci-dessus y est déclarée comme déjà connue.
- **Avant Dette-2, aucun calage n'est défait** : 2,86 tient la borne. Que la règle rende 2,4 n'appelle aucun changement (P688, recalage unique).
- **Dette-2 ne défait pas le reste** : A3, A3 bis, B4 et B7, que l'étape d ne lisait pas, sont tenus (B7 : 0,81 et 0,28) [SM].

### 6.4 Borne de saisie : la mesure rend 5, je conseille d'ouvrir à 4

La règle du § 2.5 est la mienne. Elle rend 5 et ce résultat reste publié. Mais elle ne teste qu'une hausse isolée, et la marge n'est que de 0,03 point. Plus bas taux directeur, S0 × V3 [SM] :

| Hausse, puis retrait en une fois | +3 | +4 | +5 |
|---|---|---|---|
| deux hausses, pire de 18 calendriers | 0,93 % | 0,26 % | **−0,41 %** |
| 12 tours, à π\* = 1 % | 0,20 % | **−0,39 %** | **−0,98 %** |
| 12 tours, à π\* = 0 % | **−0,81 %** | **−1,40 %** | **−1,99 %** |

- **Quatre points** : la borne résiste à deux hausses enchaînées, et c'est celle que la règle rendra avec Dette-2 ; elle ne changerait donc pas au rang 4. C'est une prudence d'usage que le mainteneur peut refuser, non un critère déplacé.
- **Elle ne vaut qu'à π\* = 2 %.** À 1 %, la règle rend 3 points ; à 0 %, 1 point [SM]. L'écrire avec la borne.
- **Aucune borne sur le taux ne remplace #223.** Un point et demi de PIB de dépense en moins suffit, **sans aucune hausse**, à mener le taux à −0,14 % [SM]. D'accord avec `macro` : #223 est tranchée avant tout second levier, ce que l'ordre de P689 prévoit (rang 3). Il faudra un mécanisme, ou un taux négatif assumé et affiché, non une borne de plus.

### 6.5 Impôt de couverture (§ 3.4) : raisonnement confirmé, à dire plus simplement

- **Contrôlé** [SM] : scripts relus, trois lignes du tableau retrouvées, marches de −1 et +1. Sous S0 × V3 avec E4 sur l'ancienne cible, seule A3 (b) est manquée (0,28 %) ; A3 (a) reste tenue.
- **La cause exacte est le taux de référence, non le taux directeur** [M]. E4 rend aux ménages ce qu'une baisse du taux directeur leur retire. Reste la baisse du taux de référence : 1,01 point sur une dette de 0,35 année de PIB, soit 0,36 point de PIB de revenu en moins. **C'est pourquoi EM et EM-R donnent le même −0,32 %**, alors que leurs taux partent en sens contraires.
- **Portée.** La nouvelle cible passe dans l'impôt en un seul tour. A3 dépend donc d'un réglage budgétaire : la condition 6 du § 5.5 est nécessaire. Je l'étends à toute règle qui lit π\*, dont b̄(π\*) de Dette-2.

### 6.6 ε et C14

- **Source relue ce jour** : D. Elmendorf (1996), FEDS 1996-27, tableau 8, p. 79. Le taux d'épargne y monte de 0,01 à 0,02 par point de taux. Recalculé depuis ses élasticités (0,54 à 1,42, taux initial de 4 %), l'effet va de 0,9 à 1,8 point de revenu, soit **ε ≈ 2,1 à 4,0** à l'impact [M]. La valeur de 2,5 y reste. La condition 1 du § 5.5 est remplie.
- **Son statut est plus faible que le § 5 ne le dit.** Ce n'est pas une mesure, mais un **calcul sur un modèle de cycle de vie**. Le tableau 10 (p. 81), avec un autre modèle, donne le signe contraire : −0,01 à −0,02. L'auteur juge l'effet « probablement positif » et toute estimation précise impossible (p. 55).
- **Durée du choc.** Ce calcul porte sur une hausse **permanente**. Pour un an, la même élasticité de substitution (0,33) ne donnerait qu'environ 0,3 % de consommation [M, ordre de grandeur], contre 1,1 % à l'impact sous V3. **V3 suppose donc que les ménages croient durable chaque taux affiché** : choix de conception à déclarer. B4, B5 et B7, lus sur douze tours, en dépendent.
- **Conséquence.** À ε = 1,25, A3 et B5 sont manqués ; à 5, B7 l'est [SD]. La conformité vaut à la valeur centrale, non sur la grille. Je maintiens 2,5, fixée avant l'essai ; je ne la dis pas établie.
- **C14 : ajout nécessaire, texte à changer.** « Une fois ce critère adopté comme exigence du J4 » n'est pas encore vrai : la condition ne jouerait pas. Texte proposé : « ou, signe et stabilité étant tenus, rapport R hors de 1/2 à 2, lu comme au critère B5 de la fiche T3 (P697) ». La décision dira aussi pourquoi l'ordre de recours est abrégé : l'investissement, premier recours, est essayé (V5) et manque B4 ; les autres n'ont pas été mesurés.

### 6.7 Conditions, en plus de celles du § 5.5

1. Règle du creux corrigée avant le rang 6 (§ 6.3).
2. Borne de 4 points, dite « à π\* = 2 % » (§ 6.4).
3. #322 reçoit le tableau du § 6.2 avec le témoin ; A3 et B7 y sont rejugés à chaque réglage essayé.
4. Déclaré au joueur et dans la spécification : cible crue aussitôt ; chaque taux lu comme durable.

**Non mesuré** : EM-R × V3 sous d'autres gains ; a_π et a_I changés ensemble avec V3 ; plancher du taux ; désinflation de plus d'un point (#325).

## 7. Avis de `jeu`

*`jeu`, 30/12/2026. Avis formé sur les § 3 et 4 et sur les sorties (LA) et (LB), puis confronté au § 5. Aucun critère ne bouge (P262). `jeu` ne juge pas la justesse économique. **[SJ]** : sonde de `jeu`, même jour, hors dépôt, sur les fonctions de `poids_du_taux.py` ; elle éclaire et ne fonde aucun verdict (P566). Écarts au contrôle, S0 × V3, cible de 2 %, sauf mention. L'affichage a un cran de 0,1.*

### 7.1 En bref

- **#337 : favorable sous conditions** (§ 7.8) à V3, ε = 2,5. Elle donne au taux un effet visible, du bon signe, face au budget. Accord avec `macro` sur le choix ; **désaccord** sur la borne (condition 3 du § 5.5) ; **complément** sur le retrait (condition 4).
- **#263 : favorable sous conditions** à S0 avec V3 ; **défavorable** à S0 seul. Accord avec `macro`.
- **V4 : non.** Le rebond est acceptable si le joueur est averti et dispose d'un moyen de l'éviter. Il l'a déjà.

### 7.2 Option par option

| Couple | Ce que le joueur voit | Stratégies | Risque principal | Lisibilité |
|---|---|---|---|---|
| **S0 seul** | Un point de taux : inflation −0,28 point au tour 14 ; un quart de point ne se voit pas (LA, LB) | Le budget domine (R = 0,18) | Levier sans effet perçu ; consommation à contresens | **à revoir** |
| **EM-R seule** | Cible plus basse : le taux **monte** de 0,50 point (LA) | Comme S0 : R = 0,18 [SD] | Impôt +0,53 point de PIB au tour 1 (LA) | geste **lisible** ; impôt **à clarifier** |
| **S0 × V3** | Un point de taux : consommation −1,3 % au tour 4, production −1,2 % au tour 8, inflation −1,0 point au tour 14 (LB) | Le taux et le budget comptent | Le retrait brusque rend presque tout | **à clarifier** : le rebond |
| **S0 × V5**, **EM-R × V5** | Inflation −0,84 et −0,80 *[31/12/2026 : −0,81, annotation du § 4]* point, mais la consommation **monte** : +0,21 et +0,29 % (LB) | Taux utile, effet inexplicable côté ménages | Contresens | **à revoir** |
| **EM-R × V3** | Comme S0 × V3, rebond plus fort que l'effet : 1,04 contre 0,94 *[31/12/2026 : 0,95, annotation du § 4]* point (LB) | Hausse limitée à 2 points | Annuler défait plus qu'on n'a fait | **à revoir** |

### 7.3 Le rebond, et la réponse sur V4

**Le fait est gênant, et B7 ne le voyait pas.** `jeu` a écrit B7 sur le glissement, qui lisse. Sur l'inflation mensuelle annualisée, le rebond vaut 1,41 point pour un pic de 1,38 ; sur la consommation, 1,34 % pour 1,32 (LB). Au cran de 0,1, le joueur verra deux mouvements **égaux**. Il faut donc lui dire « presque tout l'effet est rendu », et non « une partie ». Le verdict de B7 reste « tenu ».

**V4 n'est pas nécessaire**, pour trois raisons. Seul un B7 manqué, quand il sera rejugé après Dette-2 et #322, rouvrirait la question.
1. **Le joueur peut l'éviter.** Retirée par quarts, un tous les six tours, la même hausse ne rend que 0,41 point d'inflation mensuelle et 0,29 de glissement (LB). C'est un savoir-faire à apprendre, donc du jeu.
2. **Une bonne part vient du retour à la règle.** Après un an de hausse, la règle a baissé sa prescription. « Suivre la règle » fait passer le taux de 3,54 à 2,49 %, **sous** son départ de 3,02 %. Ramené à 3,02 % et tenu deux ans, le taux ne laisse qu'un rebond de 0,48 point sur l'inflation mensuelle et de 0,38 sur le glissement [SJ].
3. **V4 coûte en clarté** : un taux de long terme caché de plus, et deux coefficients sans source suffisante (§ 3.0.2). Son gain n'est qu'une estimation à la main. Le rebond de V3, lui, se raconte : l'épargne d'hier est dépensée aujourd'hui.

### 7.4 L'avertissement (P696)

« Retirer par étapes » ne suffit pas : un quart de la hausse **par mois** laisse encore 1,34 point de rebond d'inflation mensuelle, contre 1,41 ; tous les trois mois, 0,70 [SJ] ; tous les six mois, 0,41 (LB). Le conseil doit donner le rythme et le piège de la règle. « Taux de départ » : celui du tour qui précède l'écart.

| Moment | Endroit | Texte |
|---|---|---|
| **Saisie** d'un écart à la prescription | sous le levier, avant validation | « Vos ménages vont épargner plus et dépenser moins. L'effet sur l'inflation culmine au bout d'un an environ. Cette épargne sera dépensée quand vous relâcherez le taux : prévoyez votre sortie. » |
| **Tant que l'écart dure** | ligne du taux, tableau du tour | « Taux actuel 3,5 %. Taux de départ 3,0 %. La règle demande maintenant 2,5 %. » |
| **Retrait** de plus d'un quart de la hausse, ou retour à « suivre la règle » | avant validation, à confirmer | « Attention : la règle est passée sous votre taux de départ. Tout relâcher d'un coup rendrait presque tout l'effet obtenu, en un an environ. Pour en garder l'essentiel, retirez un quart de la hausse tous les six mois. » |

Pour une baisse du taux, les textes s'inversent : son retrait fait reculer la consommation de 1,44 %, pour un gain de 1,34 (LB). Premier emploi : le rapport de la première tranche du J4 ; suivi dans #242. L'interface affiche des valeurs du moteur ; elle ne calcule pas de prévision.

*Annotation du 31/12/2026 (#242 ; `jeu`, sur mesures de `monnaie` et de `jeu`, sondes hors dépôt, sans verdict).* **Texte du retrait corrigé.** « Presque tout l'effet » et « pour en garder l'essentiel » étaient inexacts. Un retrait total rend, en un an, de 34 à 87 % du plus grand écart de prix selon la durée de l'écart, son sens et sa taille (81 % après douze mois à +1 point ; 36 % après 119 mois). Le retrait par quarts affaiblit le rebond ; il ne garde pas l'effet : après douze mois à +1 point, l'écart de prix, 0,97 % au plus, n'est plus que de 0,61 % au tour 36 et de 0,32 % au tour 60. Texte en vigueur : « Tout relâcher d'un coup fait rebondir l'inflation. Un an après, un tiers ou plus du plus grand effet sur les prix est effacé. Si la hausse est restée à ce niveau six mois ou plus, en retirer un quart tous les six mois affaiblit ce rebond. » Motif (31/12/2026, mesures de `jeu`) : le texte précédent, « rend, en un an, un tiers ou plus de l'effet obtenu sur les prix », était faux pour une hausse de 1 point retirée aux mois 2 à 4 : l'écart de prix est plus grand un an après qu'au moment du retrait, et le retrait par quarts y renforce le rebond (retrait au mois 2 : 0,35 point contre 0,11). « À ce niveau » : une hausse portée de 0,5 à 2 points deux mois avant le retrait rebondit plus par quarts (0,69 point contre 0,63 ; `audit`). **Condition précisée** : retraits cumulés sur six tours supérieurs au quart de la hausse, une fois par écart ; le dernier quart d'un retrait qui suit le conseil n'avertit donc pas. **Taux de départ précisé** : celui du dernier tour sans écart.

*Annotation du 31/12/2026 (#242 ; revue finale de la PR #344).* L'avertissement de retrait tolère un cran de saisie (0,01 point) : un quart arrondi au centième, par exemple 0,38 pour un écart de 1,5 point, n'avertit plus ; sous un écart de quelques centièmes, un retrait un peu trop rapide n'est donc plus signalé. Messages ajoutés ou précisés : plein emploi, quand le chômage est nul (mois de début et de fin) ; alerte de hausse depuis un écart négatif, « de −2,00 à +3,00 points par rapport à la règle » ; effacement, sans chiffre quand l'effet sur le taux s'arrondit à zéro.

*Annotation du 01/01/2027 (#338 ; `monnaie` ; règle P762, appliquée au rejeu de P740).* Avec le rappel de dette, la plus petite part du plus grand écart de prix effacée douze mois après un retrait total vaut 0,313 (écart de −0,25 point, retrait au tour 120 ; 0,335 avant). Le texte passe de « un tiers ou plus » à « **un quart ou plus** », pour une hausse comme pour une baisse (`2c0f519`). Par écart : 0,332 (+4), 0,335 (+1), 0,336 (+0,25), 0,313 (−0,25), 0,314 (−1), 0,317 (−3). Cause : après un écart long, la dette accumulée agit encore par l'impôt, et l'effet sur les prix dure un peu plus (`uv run python outils/rappel_de_dette.py`).

### 7.5 Les phrases (A10)

| Lecture ou voie | Verdict | Phrase proposée |
|---|---|---|
| **S0** | **à clarifier** : ne dit ni « aussitôt » ni « même si les prix s'emballent » | « Les ménages et les entreprises croient votre cible d'inflation, dès que vous l'annoncez et même si les prix s'en écartent. Les salariés, eux, regardent la hausse des prix des derniers mois. » |
| **EM-R** | **à clarifier** : « tous » est faux, l'État lit la cible ; le geste n'est pas expliqué | « Ménages, entreprises et salariés jugent sur la hausse des prix des derniers mois. Pour les convaincre d'une cible plus basse, la banque centrale commence par relever son taux, et l'impôt monte aussitôt. » |
| **V3** | **à clarifier** : ne parle pas des prix, et « d'un coup » n'a pas de repère | « Taux plus haut : les ménages épargnent plus, dépensent moins, et les prix ralentissent. Cette dépense est reportée, pas supprimée : elle revient quand le taux redescend. » |

**Deux taux réels (M42).** Après une baisse de cible, l'un perd 0,51 point et l'autre en gagne 0,49 (LB). **Le conflit existe aussi à cible fixe** : au tour 13, quand une hausse est retirée, le taux réel constaté est 0,4 point au-dessus du contrôle et le taux rapporté à la cible 0,5 point au-dessous, alors que la consommation repart au tour 14 [SJ]. L'explication est donc due dès la première tranche. Garder les deux, mais les nommer par leur usage : « **taux réel qui guide les dépenses** (taux moins cible) », en premier ; « **taux réel constaté** (taux moins inflation des douze derniers mois) », en second. S'ils divergent : « Vos ménages et vos entreprises suivent le premier. Le second réagit plus tard, avec les prix. »

*Annotation du 31/12/2026 (#242 ; `jeu`, sur mesures de `monnaie`).* Deux phrases corrigées au rapport. **V3** : la dépense revient aussi quand le taux reste haut (consommation au-dessus du contrôle dès le tour 32, écart de +1 point maintenu), et l'investissement manquait. Texte en vigueur : « Taux plus haut : les ménages épargnent d'abord plus et dépensent moins, les entreprises investissent moins, et les prix ralentissent. La dépense des ménages est reportée, pas supprimée : elle revient quand le taux redescend, ou peu à peu s'il reste haut. » **Deux taux réels** : le second bouge dès le tour 1, comme le premier ; c'est l'inflation qui change plus tard. Texte en vigueur : « À certains mois, l'un des deux taux réels est au-dessus du scénario sans décision et l'autre au-dessous. Vos ménages et vos entreprises suivent le premier, qui guide les dépenses. Le second dépend aussi de l'inflation, qui change plus tard. »

### 7.6 Borne de 5 points et taux négatif

- **5 points : accepté comme garde-fou, pas comme plage de jeu.** À +3 points, l'inflation descend déjà à −0,9 % et la production recule de 3,6 % ; à +5, −2,8 % et 5,8 % [SJ].
- **Désaccord avec la condition 3 du § 5.5.** Trancher #223 « avant un second levier » laisse un trou : une hausse de 5 points **répétée un an plus tard** mène à −0,41 % avec le seul levier de taux (§ 3.7). Le cas est donc possible dès la première tranche. **Demande** : au-delà de 3 points *(31/12/2026 : dès 3 points, P728.)*, prévenir : « Une hausse de cette taille, suivie d'un autre choc, peut conduire à un taux négatif. » À 3 points, aucun des cas du § 3.7 ne passe sous zéro. Si le taux devient négatif, l'afficher tel quel et le signaler, sans le masquer.

### 7.7 Équilibre entre leviers et stratégies

- **R = 0,73 : bon équilibre.** Le budget reste plus fort, le taux devient un vrai second levier. Ils se combinent : avec un point de dépense en plus, un point de taux tenu ramène le pic d'inflation de 1,35 à 0,56 point ; au statu quo, de 1,63 à 1,32 seulement [SJ]. Mais R dit la force du choc, non le gain gardé : au tour 36, les prix n'ont baissé que de 0,27 %, contre 0,18 au statu quo (LB).
- **B13 : pas de relance gratuite sur dix ans**, y compris tenue (« perdant »). Mais « sans effet » se lit mal : un point de baisse pendant un an donne +0,80 % de production sur ces douze tours, et presque tout est rendu au tour 24 (+0,06 % en cumul) [SJ]. **Faille de fin de partie** : lancée dans les douze derniers tours, la relance laisse +0,8 % de production au dernier tour, et sa facture tombe après la fin. À porter à #89 et #155 ; ce n'est pas un motif de refus.
- **Aller-retour de la cible, « non classé » : acceptable.** Gain au tour 24 de +0,006 et +0,039 %, sous l'affichage, et négatif au tour 60 (LB). Tenu un an, il a un coût visible. Aucune stratégie dominante parmi les essais mesurés ; le levier reste fermé jusqu'à la fin du J4 (P694).
- **S0 seul, « levier faible déclaré » : non jouable pour la première tranche**, dont le taux est le seul levier. Le déclarer serait honnête, mais ne donnerait rien à décider. Si le mainteneur le retient, il faut changer le levier de cette tranche.
- **EM-R : son premier geste est le plus lisible de tous**, et son saut d'impôt (trois fois celui de S0) s'annonce en une phrase. `jeu` la préférerait pour le levier de cible. Mais seule, elle ne donne aucun poids au taux ; avec V3, elle manque B7 et réduit la hausse à 2 points. Le geste quotidien passe avant un levier ouvert en dernier.

### 7.8 Conditions, pour les deux questions

1. Phrases du § 7.5, et taux réels nommés par leur usage, dès la première tranche.
2. Avertissement du § 7.4 à ses trois moments ; taux de départ, taux actuel et prescription affichés ensemble ; alerte au-delà de 3 points de hausse *(31/12/2026 : dès 3 points, P728.)*. Le tout dès la première tranche.
3. Avant d'ouvrir le levier de cible : annoncer que baisser la cible fait d'abord **baisser** le taux de 0,51 point et monter l'impôt de 0,18 point de PIB. EM-R peut être réexaminée à ce moment si B7 est tenu avec elle.
4. B7 rejugé après Dette-2 et #322, avec publication de l'inflation mensuelle et de la consommation. Si la décision doit citer le retour au taux de départ [SJ], le verser d'abord dans `outils/` (P566, P700).

## 8. Décision du mainteneur

*Consignée par `architect` le 30/12/2026. Réponses données à l'outil de questions de la session, rapportées par elle et citées par leur libellé.*

- **Numéro** : **M54** (`docs/feuille-de-route.md`, § 4), pour les deux questions ensemble. Deux réponses l'accompagnent ici : **P702** (borne de saisie) et **P703** (place du code). Le cadrage de la version 2, tranché dans la même séance, est P704 : il ne relève pas de cette fiche.
- **Date** : 30/12/2026.
- **Question** : « #263 et #337, à trancher ensemble : quelle inflation lisent ménages et entreprises, et comment renforcer le taux directeur ? »
- **Option retenue** : « **Cible + épargne (Recommended)** », soit le couple **S0 × V3**.
  - *Question A (#263)* : ménages et entreprises continuent de lire la cible π\*. Aucune équation ne change ; la lecture devient un choix déclaré.
  - *Question B (#337)* : l'épargne des ménages réagit au taux réel des dépôts, par la richesse détenue (H4), avec **ε = 2,5** par unité de taux réel annuel et une norme ϱ̄_D figée à l'état initial (§ 3.0.2).
- **Motifs** : le mainteneur retient la recommandation commune de `macro` (§ 5.1), `monnaie` (§ 6.1) et `jeu` (§ 7.1), sans autre motif rapporté.
- **Ce dont il a été prévenu avant de répondre**
  - La conformité ne tient pas aux deux bouts de la plage de ε : à 1,25, A3 et B5 sont manqués ; à 5, B7 l'est (§ 3.8).
  - Le coût de désinflation avec Dette-2 atteint 3,18, pour 2,92 au plus (§ 4, étape d).

**Ce que M54 change aux décisions citées**

| Décision | Effet |
|---|---|
| **M27 (d)**, canal du taux rentier seul | **Révisée.** Un second canal s'ajoute dans H4 ; le canal rentier demeure. Le reste de M27 est maintenu, dont (a), la lecture de π\*. La clause C26 n'est pas déclenchée |
| **M34**, table T1 | **Complétée.** Un paramètre de plus, ε = 2,5 ; aucune valeur existante ne change. ν_H = 1,1 reste constant dans V\*, mais la richesse d'arrivée vaut désormais ν_H e^{εx} années de revenu : elle bouge avec le taux réel (§ 3.0.2) |
| **C14**, condition de `monnaie` (`menages.md`, § 6.3) | **Complétée** par le texte du § 6.6 : « ou, signe et stabilité étant tenus, rapport R hors de 1/2 à 2, lu comme au critère B5 de la fiche T3 (P697) ». Avec R = 0,18 au statu quo, elle est déclenchée : c'est le fait nouveau qui rouvre la substitution chez les ménages |
| **M28, M30, M32**, condition C32 | Maintenues : aucune des options qui les rouvraient n'est retenue |

- **Pourquoi l'ordre de recours de C14 est abrégé.** Il plaçait les ménages en dernier. Le premier recours, l'investissement, a été essayé (V5) : il manque B4, la consommation montant quand le taux monte. Les autres, règle budgétaire et calendrier de la banque, n'ont pas été mesurés.
- **M27 et M34 décrivent le moteur jusqu'au code**, comme M33 pour Dette-2.

**Conditions et réserves** : les onze conditions du § 5.5 accompagnent la décision ; la condition 3 est précisée par P702. Trois commandent la suite :
- **règle du creux de M37 (condition 10)** : **elle n'est pas corrigée par M54.** Elle doit l'être par une décision à part du mainteneur, citant M37 et M38, avant le recalage de λ_e (rang 6 de P689) ;
- **exigences rejugées (conditions 5, 6 et 9)** : après Dette-2, à chaque réglage de #322, et à toute retouche d'une règle de l'État qui lit π\* ;
- **textes au joueur (conditions 4 et 11)** : rebond, cible crue aussitôt, taux lu comme durable.

**Borne de saisie (P702).** Question : quelle hausse maximale du taux, au-dessus de la règle, le joueur peut-il saisir dans la première tranche, cible à 2 % ? Réponse : « **4 points, alerte dès 3 (Recommended)** ».
- **La règle du § 2.5 rend 5 points, et ce résultat reste publié** (§ 3.7). Aucun critère n'est déplacé : 4 est une prudence d'usage.
- Elle vaut pour la première tranche, à π\* = 2 % seulement ; elle est provisoire et se rejoue à chaque pièce ajoutée et à toute autre cible (condition 3). À la baisse, le § 2.5 est inchangé : taux décidé ≥ 0.
- *Point de lecture, non tranché.* La réponse dit « dès 3 » ; les § 5.5 et § 7.6 disent « au-delà de 3 ». Seul le cas d'une hausse de 3 points exactement en dépend. La lettre de la réponse est retenue ici : l'alerte se déclenche à 3. *(Tranché le 31/12/2026, P728 : alerte dès 3 points, sauf si le joueur réduit un écart déjà en place.)*
- *[Annotation du 02/01/2027 (`architect` ; **P784**, amendant P702).]* Avec la table calibrée de la ligne 27, la borne passe à **3 points**, à π\* = 2 %, toujours provisoire. Avis de `jeu` ; `monnaie` recommandait 4 (fiche T1, § 9.10 et 9.11). La règle du § 2.5 rend alors 4 (§ 9.5 de la même fiche), et ce résultat reste publié : 3 est une prudence d'usage. Elle ne garantit pas un taux positif. Le seuil d'alerte, non redécidé, reste « dès 3 » : seul un écart de 3 points exactement le déclenche ; **confirmé le même jour, avec un nouveau texte (P789)**. Contrat : ADR 0022, annotation du 02/01/2027.

**Place du code (P703).** « **Branche suivante (Recommended)** » : première branche de la version 2, avec #323, avant la première tranche. La branche de cette fiche se termine par la décision et par une section « décidée, non codée » de la spécification. La création de l'issue de code a été acceptée avec cette option.

**Ce qui est écarté, et pourquoi**

| Écarté | Motif |
|---|---|
| S0 seul, levier faible déclaré (V1) | A3, B4 et B5 manqués ; un quart de point ne se voit pas ; non jouable pour une tranche dont le taux est le seul levier (§ 7.7) |
| E, entreprises seules | A3 et A3 bis manqués, contresens doublé ; contredit C32 |
| EM | A5 manqué : la partie devient moins stable. Ne tient A3 que grâce à l'impôt de l'État (§ 3.4) |
| EM-R | Seule, aucun poids donné au taux ; avec V3, B7 manqué (1,10) et borne ramenée à 2 points. Meilleur premier geste de la banque centrale : `jeu` demande qu'elle puisse être réexaminée avant l'ouverture du levier de cible, si B7 est tenu avec elle (§ 7.8, condition 3) |
| Témoin, a_π = 1,45 | Non éligible ; transmis à #322 |
| V2, richesse visée (H3) | B1 manqué ; même arrivée et même premier ordre que V3 |
| V5, investissement (S3) | B4 manqué ; stabilité non mesurable sur une branche ; source de η_r non lue |
| V4, deux coefficients et un taux lissé | Restée en réserve, non mesurée : `jeu` juge le rebond acceptable sous avertissement (§ 7.3). Un B7 manqué, quand il sera rejugé, rouvrirait la question |
| Ouvrir à 5 points | Avec le seul levier de taux, une hausse de 5 points répétée un an plus tard mène à un taux négatif (sondes, § 3.7 et § 6.4) |
| Coder sur la présente branche | Elle ne touche pas `src/` ; le code change les trajectoires sous choc et demande un visa |

> **Annotation du 30/12/2026** (`architect` ; #340, décisions P709 à P712, feuille de route, § 4 ; mesures et textes de `macro` et de `monnaie`). L'avis et la décision ci-dessus ne sont pas réécrits (P269). η_D désigne ici le ε de la fiche, dans le code.
>
> **1. Stabilité, fait appris après la décision (P709).** Ni la présente fiche ni l'issue #340 ne l'annonçaient. Le mainteneur, prévenu en visant le tableau avant / après, **maintient M54 et ε = 2,5**.
> - *Marge conjointe* (β, a_π et η_r multipliés par un même facteur ; critère S1 (J3), π\* = 2 %) : de « 2,9 au moins » à **1,90**, dans le régime de hausse de l'emploi ; 2,03 dans celui de baisse. En trajectoire, l'économie diverge à partir de 1,95 environ.
> - *a_π seul*, autres réglages en vigueur : le rayon passe 1 entre **1,38 et 1,385** sur le moteur, aux trois cibles. En trajectoire, le cycle s'éteint encore à 1,43 et grossit à 1,44. Le domaine de la table, a_π < 1,5, contient donc des valeurs instables. Limite à retenir : 1,38.
> - Le réglage en vigueur (a_π = 0,5) est stable, et aucun critère publié ne fixait de marge minimale. #322 en écrit un avant l'essai.
> - *λ_e* : 2,5 est gardé. Borne de 2,92 tenue (2,86) ; règle de choix de M37 « non tenue », car elle désigne 2,4 (2,91). Un seul recalage, plus tard (P688).
>
> **2. Critère 2 de #340 (P710).** « Tenu » selon les conventions du projet : écart absolu si la valeur attendue est nulle, plancher de 0,01 pour un taux. « Non tenu à la lettre, sans dénominateur » : 34 séries sur 903. *(31/12/2026, P714, précisant P710 : le plancher de 0,01 vaut pour toutes les séries, montants compris. L'outil versionné, `outils/epargne_et_borne_du_taux.py`, compte à la lettre 37 séries sur 924 ; 34 sur 903 vient d'une sonde antérieure. Verdict inchangé.)* *(31/12/2026, #56, P738 : 36 séries sur 931 depuis le portage des essais sur le levier, 37 sur 931 juste avant ; arrondi seul, verdict inchangé.)*
>
> **3. Textes corrigés (P711)** : prospectifs, **écrits après la mesure**, M54 ayant changé le mécanisme. Les anciens textes et verdicts restent publiés ; les anciens critères sont « non tenus » depuis #340.
> - *E-7a, et condition C43* : « Même choc. (i) À η_D de la table, sous φ = 0 comme sous φ = 1 : C^plan inchangé au pas 0, modifié au pas 1 (tour n + 1), signe −. (ii) Témoin à η_D = 0, canal rentier seul : l'ancien libellé (φ = 0 : pas 1, signe + ; φ = 1 : pas 2, signe publié). (iii) Au pas 1, l'écart de ΔC^plan/C^plan_c entre (i) et (ii) égale −(λ_H/n_a)(1 − e^{−η_D x})·Ṽ_H/C^plan_c, à 1e−9 près en relatif, x = ϱ_D − ϱ̄_D et Ṽ_H étant lus à l'ouverture du pas 1 de la trajectoire choquée, C^plan_c au contrôle. »
> - *Clause de #80* (critère 13 de la fiche 8) : « V_H/(n_a YD^HS) = ν_H·e^{η_D(ϱ_D − ϱ̄_D)} à 1e−12 près en relatif ; son étendue sur π\* ∈ {0 ; 2 ; 10 %} rejoint les grandeurs jugées de la liste L2, seuil de 0,1 point. » Étendue mesurée : 0,92 point, **non tenu** ; le critère 13 reste non tenu dans son ensemble.
>
> **4. Plage des leviers budgétaires et condition C51 (P712).** La plage d'usage publiée est le domaine garanti de l'investissement, |Δϱ_L| ≤ 10 points ; la recherche jusqu'à un taux réel de 100 % passe en annexe. L'arrêt en jeu relève de #321.
> - *C51* : « Une seule racine dans ]−5 % ; 100 %] : c'est l'arrivée. S'il y en a plusieurs, l'arrivée est la seule qui se trouve dans le domaine garanti de l'investissement, |Δϱ_L| ≤ 10 points ; les autres sont publiées avec leur valeur. Refus si le domaine garanti en contient zéro ou plusieurs, ou en présence d'un pôle. Sous η_D > 0, une seconde racine apparaît quand (1 − τ_H)(i^ref/n_a − π^{∗,pas}) > γ̄ − π^{∗,pas} ; aux tables de référence, l'inégalité est inverse aux trois cibles et la racine est unique. »
> - *C51, annotation du 31/12/2026 (P715, précisant P712 ; `macro` ; écrite après la mesure)*. Début de la règle, désormais : « Une seule racine dans ]−5 % ; 100 %], l'unicité étant acquise (η_D = 0, ou γ̄ − π^{∗,pas} > (1 − τ_H)(i^ref/n_a − π^{∗,pas})) : c'est l'arrivée. S'il y en a plusieurs, ou si l'unicité n'est pas acquise, l'arrivée est la seule qui se trouve dans le domaine garanti de l'investissement, |Δϱ_L| ≤ 10 points ». La suite est inchangée. Motif : à une croissance de −0,1 %, ζ = 2 et π\* = 0, la règle rendait 40,68 %, l'autre racine, −6,19 %, étant hors du domaine de recherche ; ce cas est refusé. C'est un exemple, non le seul (θ_G et normes lues à l'état résolu à 2 %) : sur 1 890 cas (`audit`, sonde hors dépôt ; θ_G et normes lues à l'état résolu à la même cible), 161 passent d'accepté à refusé, tous à une racine et sans unicité acquise, aucun à la croissance de la table ; ainsi, à une croissance de 1 %, π\* = 10 %, n_a = 12 et θ_G × 1,05, la racine 13,56 % (ζ = 4). À η_D = 0, il n'y a jamais plus d'une racine (420 résolutions sans contre-exemple), et la règle sans cette limite aurait refusé 63 cas valables. Aucun résultat publié ne change (`mesures_longues.py` relancé le 31/12/2026 : empreintes inchangées).
> - *Deux limites* : une croissance réelle sous 0,75 %, 0,78 % et 1,15 % par an à π\* = 0, 2 et 10 % (à contrôler pour les archétypes du J5) ; une cible très haute (à 20 %, la dépense d'arrivée n'est plus croissante en taux réel). La seconde racine est instable et n'existe pas aux réglages en vigueur.

## 9. Conséquences de la décision

*Rédigé par `architect` le 30/12/2026, d'après les § 3.0.2, 3.5, 5.5, 5.6, 6 et 7. **Rien ne change dans `src/` sur cette branche.***

### 9.1 Ce que l'issue de code aura à faire (issue #340)

- **Équations.** H4 devient C^règle = YD^e − γ^e Ṽ − (λ_H/n_a)(V\* − e^{−εx} Ṽ), sous son label actuel, `eq:menages-plan-consommation`. Une équation nouvelle, le taux réel des dépôts lu sur la cible, ϱ_D = (1 + i_D)/(1 + π\*) − 1, sur le modèle de S1 ; label proposé `eq:menages-taux-reel-depots`, posé avec le code. x = ϱ_D − ϱ̄_D.
- **Paramètre.** ε = 2,5, par unité de taux réel annuel, table du bloc ménages (M54). Source : Elmendorf (1996), tableau 8, calcul de court terme sur un modèle ; forme exponentielle et effet durable, « choix de conception » (P208 ; § 5.4). À nommer autrement que ε dans la spécification, où cette lettre est la tolérance du noyau.
- **État.** ϱ̄_D, constante résolue, rangée comme ϱ̄_L (P128) : variable d'état du bloc ménages, recopiée de l'ouverture en phase 2. Le schéma d'état change donc de version : `architect` annote l'ADR 0014 (H1) avec le code.
- **Interfaces.** Le bloc ménages lit en plus i_D et π\* à l'ouverture, en phase 2. Aucune ligne de flux ni phase de plus. Délai inchangé : un taux décidé au tour n agit sur le budget au tour n + 1.
- **État stationnaire.** État de référence inchangé, x étant nul. **Arrivées après un choc permanent modifiées** : le résolveur `src/nations/scenarios/stationnaire.py` et la plage des leviers doivent lire ν_H e^{εx}. Le domaine « coefficient de richesse positif », contrôlé au chargement à x = 0, est borné en x (§ 3.0.2).
- **Demanderaient une nouvelle décision citant M54** : une autre valeur de ε (source nouvelle, avant l'essai ou avec un nouvel essai ; jamais d'après R), une norme ϱ̄_D mobile (instabilité 13), V4, une autre lecture de l'inflation.
- **Programmes de mesure.** Les outils des fiches T2 et T3 composent leurs variantes sur les blocs de `src/` : leur statu quo changera avec le code. La branche du code dit comment ils retrouvent l'ancien (ε = 0) avant de republier. Elle ajoute aussi les tests de l'étape d et des tableaux publiés d'`outils/poids_du_taux.py`, reportés de la revue finale de la PR #339.
- **Chiffres à verser dans `outils/` (P566).** La borne de 4 points et la sensibilité à ε reposent sur des sondes hors dépôt [SD] [SM]. La présente branche a épuisé ses lignes d'outil (P700) : à verser avec le code, avant la première tranche.
- **Résultats.** État de référence inchangé ; trajectoires sous choc, arrivées, plage des leviers, coût de désinflation et références de l'état perturbé modifiés : tableau avant / après et visa au vu du tableau mesuré (P667).

### 9.2 Spécification

Sur la présente branche, un encadré « section proposée », sans label (P703) : équation de H4, taux réel des dépôts, norme, statut des sources, limites déclarées. L'issue de code le remplace par les équations numérotées. Sections touchées : `sec:menages` (plan, inflation lue, conditions), `sec:banque_centrale-conditions`, `sec:ecartees`, table des symboles.

### 9.3 Sort des issues

| Issue | Sort |
|---|---|
| #263 | Tranchée par M54 ; se ferme avec la PR #339. Aucun code : la lecture actuelle est gardée et déclarée |
| #337 | Tranchée par M54 ; se ferme avec la PR #339. Le code a son issue (#340) |
| #247 | **Reste ouverte jusqu'au code de V3**, puis se ferme avec lui (§ 2.7, règle 6). L'échec attendu de `test_echelle_effondree.py` devient un test ordinaire. Avant de la fermer : porter à #143 que l'arrêt n'est que repoussé (§ 3.9) |
| #54 | Reste ouverte : l'ouverture du levier de cible se rejuge en fin de J4 (P694). Reçoit le critère 16 amendé (P697, P699) et le cas « non classé par la lettre » de S0 × V3 (condition 8) |
| #322 | Reçoit deux faits contraires : le témoin plaide pour un a_π fort (§ 3.3), V3 contre (§ 6.2). A3, A5 et B7 y sont rejugés à chaque réglage essayé |
| #143 | Reçoit le fait que l'arrêt de S6 est repoussé, non supprimé |
| #89, #155 | Reçoivent la faille de fin de partie : une baisse du taux dans les douze derniers tours ne paie pas sa facture avant la fin (§ 7.7) |
| #223 | Inchangée : à trancher avant d'ouvrir un second levier (condition 3) |
| #242, #56 | Première tranche : textes du § 7.4 et du § 7.5, taux réels nommés par leur usage ; critère d'équilibre entre leviers, écrit avant l'essai |
| #338 | Dette-2 s'ajoutera à V3, non au statu quo : ses critères 2 (trajectoires de comparaison) et 8 (coût attendu de 3,08) sont à réécrire avant sa validation ; avec V3, le coût mesuré est 3,18. Borne de saisie, A3, A5, B4, B5, B7 rejoués après son code (conditions 3, 5 et 6) |

### 9.4 Reste à trancher par le mainteneur

- La correction de la règle du creux, avant le rang 6 de P689 (condition 10) ; l'outil publiera alors lui-même « non probant » sur A7 (§ 4, note (c)), mention portée d'ici là par la seule fiche. Texte à écrire par `monnaie` avant toute mesure de λ_e aux réglages de #322 ; la courbe du § 6.3 y est déclarée déjà connue.
- Le cas d'une hausse de 3 points exactement, pour l'alerte (P702), avant la première tranche. *(Tranché le 31/12/2026, P728.)*
- Les critères de l'issue de code, avant le code.

### 9.5 Critère d'équilibre entre leviers (M40, P672 ; #56)

*`monnaie`, 31/12/2026 ; cosigné par `macro` ; repère confirmé par `jeu` ; approuvé par le mainteneur le 31/12/2026, P733.*

- **Question.** Le taux directeur pèse-t-il assez, sans écraser le budget (CV-20) ?
- **Quand.** Une fois, à l'ouverture de la branche des leviers budgétaires et avant de les ouvrir : après le rang 6 du J4 et après toute pièce déjà codée à cette date qui change les trajectoires, dont #46 si elle l'est. Exigence à cette date, aucun verdict avant. Si une pièce codée ensuite déplace A ou B avant la clôture de la version 2, R est remesuré au même seuil et le premier verdict reste publié.
- **Grandeur, reprise de B5.** R = |A|/|B|, sans dimension, à π\* = 2 %, φ = 1. A : plus grand écart absolu de glissement au contrôle, en points, tours 1 à 36, taux un point au-dessus de sa prescription aux tours 1 à 12. B : même grandeur pour un effort E = +1 par la dépense (θ_G), soit un point du PIB de référence avant toute réaction (`fermeture_budgetaire.md`, § 2, « Conventions communes »), aux mêmes tours, règle de taux active. Les deux sont mesurées, non extrapolées.
- **Attendu, inchangé** : 1/2 ≤ R ≤ 2. Choix de conception de `jeu`, sans source.
- **Condition de lecture** : P1 et P2 du critère 15 tenus à π\* = 2 %, sous (A) et (B). Sinon, R « non lu ». R n'étant jugé qu'à π\* = 2 %, la condition est lue à cette cible ; un échec ailleurs relève du critère 15. Précision déclarée.
- **Précision de signe.** A doit être une baisse et B une hausse. Si le plus grand écart de l'une est de signe contraire, c'est un rebond : R « non lu ». Aux réglages en vigueur, le verdict est le même avec ou sans cette précision. À ε = 5, elle change la lecture : R = 1,355 y mesure un rebond de +1,55 point, non la baisse de 1,43. Écrite en connaissant ces valeurs, la précision est prospective : la note (e) du § 4, qui lisait « tenu » sur un rebond, reste publiée.
- **« Non lu » ne vaut pas « tenu »**, quelle qu'en soit la cause : les leviers budgétaires ne s'ouvrent pas avant que le mainteneur ait tranché, comme pour « manqué ».
- **Publiés sans repère** :
  - sur la même ligne que R, pour A et pour B : écart des prix au tour 36 et production cumulée des tours 1 à 36 (rapport des sommes), en % ; R ne se publie jamais seul, car il mesure la force du choc et non ce qu'il en reste ;
  - A, B, leurs tours et leurs rebonds ; plus petit écart de taux visible, 0,1/|A|, par proportionnalité ;
  - R sur la production, avec la même mention de signe (A en baisse, B en hausse) ;
  - R avec E = +1 par une baisse d'impôt (τ_H) ;
  - R à π\* = 0 et 10 %, sous DETTE ÉLEVÉE et sous φ = 0.
- **Ce que R ne dit pas** : ce qu'il reste de l'effet après trois ans, ni si une stratégie domine (#89). « Tenu » se lit « poids comparable », non « jeu équilibré ».
- **Manqué ou non lu** : `jeu`, `monnaie` et `macro` décrivent les options ; le mainteneur tranche avant l'ouverture. **Aucun coefficient ne se choisit d'après R.**
- **Déjà connu** : R = 0,731 (A = −0,977, B = +1,337) ; 0,460 à ε = 1,25 ; 1,355 à ε = 5 ; sur la production, 0,836, 0,517 et 1,608 (cette dernière sur deux rebonds, A = +2,50 % et B = −1,56 %) ; 0,18 avant M54 ; 0,61 pour V5.
- **Première tranche.** L'essai publie A, son tour, son rebond, P3 et 0,1/|A| ; ce dernier est une grandeur de documentation, non montrée au joueur. R n'y porte ni valeur ni verdict. Le rapport du joueur montre, pour sa décision et contre le scénario sans elle, en valeurs du moteur : le plus grand écart d'inflation et de production avec leur mois, le plus grand écart de sens contraire avec son mois, puis l'écart restant du niveau des prix au dernier tour. Ces lignes s'ajoutent aux lectures de P723 (tours 12, 24, 60 et 120), qui ne montrent pas les pics. Il ajoute : « Ce rapport montre l'effet de votre taux seul. Les impôts et les dépenses publiques suivent ici leur règle : il ne dit pas si le taux pèse plus ou moins qu'eux. » Aucun qualificatif (« fort », « faible », « équilibré »). Les textes du § 7.4 restent dus (#242).

## 10. Historique de la fiche

| Date | Événement | Auteur |
|---|---|---|
| 29/12/2026 | Ouverture (#263, #337 ; P692) ; § 1, § 2 et § 3.0 proposés | `macro` |
| 29/12/2026 | Avis avant essai ; amendements intégrés (§ 2.6) ; une seule fiche | `monnaie`, `jeu` ; `macro` ; session principale |
| 29/12/2026 | Critères validés, liste fermée ; essai d'EM-R accepté ; B7 en exigence (P695 à P697) | mainteneur |
| 29/12/2026 | Règle de tri complétée avant tout résultat (P698) ; texte du critère 16 amendé confirmé (P699) | `macro` ; mainteneur |
| 29/12/2026 | Lot A mesuré, `audit` conforme avec réserves ; trois lectures précisées avant le lot B, dont le compte des cas instables (P701) | `coder`, `audit` ; `monnaie` ; mainteneur |
| 29/12/2026 | Lot B mesuré (`uv run python outils/poids_du_taux.py`), `audit` conforme avec réserves ; sondes [S28] de la forme 2 remesurées, aucun verdict changé (P262). § 3.1 à § 7 à écrire | `coder`, `audit` ; session principale |
| 30/12/2026 | Mesures relancées, verdicts inchangés ; trois lectures de verdict fixées par mention (A7, A2/B2, B5) ; § 3.1 à § 5 rédigés | `monnaie` ; `macro` ; session principale |
| 30/12/2026 | Avis rendus : d'accord avec la recommandation, sous conditions ; désaccords sur la borne de saisie et le texte de C14 (§ 6, § 7) | `monnaie` ; `jeu` |
| 30/12/2026 | Réponse aux avis : corrections du § 3 au § 5, borne de saisie conseillée de 4 points, conditions ajoutées (§ 5.5, § 5.7) ; recommandation inchangée | `macro` |
| 30/12/2026 | **Décision M54** : S0 × V3, « Cible + épargne », ε = 2,5, révisant M27 (d), complétant M34 et C14 ; hausse saisissable de 4 points, alerte dès 3 (P702) ; code sur la branche suivante (P703). § 8 et § 9 rédigés | mainteneur ; `architect` |
| 30/12/2026 | Section proposée de la spécification (`be0a8db`), levier de cible aligné sur P694 (`97a1bcf`) ; revue finale : `audit` conforme avec réserves, aucun constat bloquant ni majeur ; `macro` et `monnaie` valident, corrections reprises. Deux reports : tests de l'étape d (#340), étiquette « non probant » de l'outil (règle du creux) | `docwriter` ; `audit`, `macro`, `monnaie` ; session principale |
| 30/12/2026 | Visa du tableau avant / après de #340 ; marge de stabilité et limite de a_π apprises après M54, M54 maintenue ; textes corrigés de E-7a, C43, clause de #80 et C51 (P709 à P712). Annotations aux § 6.2 et § 8 | mainteneur ; `macro`, `monnaie` ; `architect` |
| 31/12/2026 | Plancher du critère 2 (P714) et condition C51 limitée à η_D > 0 (P715). Annotations au § 3.7 et au § 8 | mainteneur ; `macro`, `monnaie` ; `architect` |
| 30/12/2026 | Annotations après le code de #340 : V3 portée par le bloc réel (§ 3.0.2, § 3.0.4), coûts en temps processeur (§ 3.3, § 3.5), lignes des § 3.7 et § 3.8 versées dans `outils/`, une valeur corrigée (−0,78 %) | `coder` ; `architect` |
| 31/12/2026 | Alerte dès 3 points (P728) ; critère d'équilibre entre leviers, § 9.5 (P733) | mainteneur ; `monnaie`, `macro`, `jeu` |
| 31/12/2026 | Annotation au § 4 : mesures d'EM-R sous choc de taux refaites par le levier `ecart_taux` ; cinq grandeurs bougent au dernier chiffre, aucun verdict changé (#56, D2, P739) ; compte des séries du critère 2 de #340 (P738) | `monnaie` ; mainteneur (visa) |
| 31/12/2026 | Textes du joueur corrigés au premier rapport : retrait d'un coup (§ 7.4), mécanisme et deux taux réels (§ 7.5) (#242) | `jeu`, `monnaie` |
| 01/01/2027 | Message de retrait : « un quart ou plus » au lieu d'« un tiers ou plus » (§ 7.4 ; P762, #338) | `monnaie` ; `architect` |
| 02/01/2027 | Borne de saisie ramenée à 3 points (P784, amendant P702), alerte confirmée dès 3, nouveau texte (P789) ; annotation au § 8 | mainteneur ; `jeu`, `monnaie` ; `architect` |

---
bloc: Lecture de l'inflation et poids du taux directeur (fiche transverse T3 : blocs 5, 6 et 8)
module: aucun module nouveau ; selon la décision, src/nations/blocs/menages.py, investissement.py, banque_centrale.py et src/nations/moteur/ouverture.py
expert pilote: macro
experts consultés: monnaie (règle de taux, anticipations, bornes de la hausse saisie) ; jeu
statut: en instruction ; critères du § 2 validés par le mainteneur le 29/12/2026 (P695 à P697), liste fermée ; aucune option mesurée
décision: —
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
- Les variantes se composent en mémoire. `src/` et les sorties des outils existants ne changent pas. V4 n'est codée que si sa réserve est déclenchée.

#### 3.0.5 Sources

- **Lues** : Taylor (1993), p. 202-203, [texte](https://web.stanford.edu/~johntayl/Onlinepaperscombinedbyyear/1993/Discretion_versus_Policy_Rules_in_Practice.pdf) (`monnaie`).
- **Par extrait de recherche seulement, à lire avant de servir de preuve** (sites inaccessibles depuis la session) :
  - Best, Born et Menkhoff, ci-dessus ;
  - O. Coibion, Y. Gorodnichenko, E. Knotek et R. Schoenle, [Cleveland Fed WP 20-26R](https://www.clevelandfed.org/-/media/project/clevelandfedtenant/clevelandfedsite/publications/working-papers/2021/wp-2026r-average-inflation-targeting-and-household-expectations-pdf.pdf) : un an après l'annonce, la plupart des ménages américains ignoraient la nouvelle stratégie de la banque centrale ;
  - O. Coibion, Y. Gorodnichenko et S. Kumar, [NBER w21092](https://www.nber.org/papers/w21092) : chez les firmes néo-zélandaises, croyances sur l'inflation très dispersées après près de vingt-cinq ans de ciblage.
- **Non relues** : Elmendorf (1996) ; Summers (1981) et Evans (1983), jamais lues.

### 3.1 et suivantes : instruction des options

Non instruit.

## 4. Tableau comparatif

Non instruit.

## 5. Avis de l'expert pilote

Non instruit. À porter à la décision si une voie est retenue (`monnaie`) : ajout à C14, « ou, signe et stabilité étant tenus, rapport R hors du repère 1/2 à 2, une fois ce critère adopté comme exigence du J4 ».

## 6. Avis de l'expert consulté

Non instruit. L'avis de `monnaie` rendu avant l'essai est intégré aux § 1 à § 3.0.

## 7. Avis de `jeu`

Non instruit. L'avis de `jeu` rendu avant l'essai est intégré aux § 1 et § 2.

## 8. Décision du mainteneur

Non instruit. Deux décisions attendues : question A (#263), question B (#337).

## 9. Conséquences de la décision

Non instruit.

## 10. Historique de la fiche

| Date | Événement | Auteur |
|---|---|---|
| 29/12/2026 | Ouverture (#263, #337 ; P692) ; § 1, § 2 et § 3.0 proposés | `macro` |
| 29/12/2026 | Avis avant essai ; amendements intégrés (§ 2.6) ; une seule fiche | `monnaie`, `jeu` ; `macro` ; session principale |
| 29/12/2026 | Critères validés, liste fermée ; essai d'EM-R accepté ; B7 en exigence (P695 à P697) | mainteneur |
| 29/12/2026 | Règle de tri complétée avant tout résultat (P698) ; texte du critère 16 amendé confirmé (P699) | `macro` ; mainteneur |
| 29/12/2026 | Lot A mesuré, `audit` conforme avec réserves ; trois lectures précisées avant le lot B, dont le compte des cas instables (P701) | `coder`, `audit` ; `monnaie` ; mainteneur |
| 29/12/2026 | Lot B mesuré (`uv run python outils/poids_du_taux.py`), `audit` conforme avec réserves ; sondes [S28] de la forme 2 remesurées, aucun verdict changé (P262). § 3.1 à § 7 à écrire | `coder`, `audit` ; session principale |

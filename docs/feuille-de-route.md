# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Plafond : 60 000 octets** (P76). Elle porte le périmètre courant, les jalons, les versions, les points ouverts et les décisions récentes. Les règles qui valent encore sont dans `docs/regles.md`, le registre.

**Dernière mise à jour** : 29/12/2026 (`architect`) : fermeture budgétaire décidée (M53, « Dette-2 », par dérogation), suites P687 à P691, ordre des travaux du J4 amendé (§ 2) ; rangs 2c, 2d et 3 de la ligne 21 faits. Auparavant : lot 2 mené en entier (P686) ; le 28/12/2026, critères validés (P683 à P685), point d'étape après la PR #334 et ouverture de la ligne 21 (P682). `main` = `b653f88` ; branche de travail `claude/fermeture-budgetaire`, PR #336.

**Lignes sorties de la tête** : elles se lisent dans git (`git log -S'<texte>' -- docs/feuille-de-route.md` ; état à la clôture de la version 1 : `git show 60cd01d:docs/feuille-de-route.md` ; à la fusion de la ligne 20 : `git show b653f88:docs/feuille-de-route.md`). `docs/feuille-de-route-historique.md` (parties A à T) est **figé** depuis le 28/12/2026 (P665, ADR 0021) : il garde le texte de P1 à P659 et de M1 à M38, avec un index par numéro en tête, et sa « Lecture des renvois ».

## 1. Branche de travail en cours

**Ligne 21, instruction de la fermeture budgétaire** : `claude/fermeture-budgetaire`, créée le 28/12/2026 par la session depuis `main` = `b653f88` (P682) ; PR #336, en brouillon vers `main`. **Documentation et mesure** (P685, qui amende P682) : `src/` ne change pas ; `outils/` et `tests/` reçoivent les programmes de mesure des options et leurs tests, environ 1 800 lignes prévues en deux lots. L'option retenue ne serait codée dans le moteur que plus tard, avec la version 2.

**But** : instruire sur fiche comparative la fermeture après un choc budgétaire permanent (dette, consommation, capital), pour que le mainteneur décide avant le cadrage de la version 2 (M40).

**Périmètre** : **#317** seule, à fermer par la fusion de la PR #336 : la question est tranchée (M53) et le code a son issue (#338).

| Rang | Tâche | Agent | Terminé quand |
|---|---|---|---|
| 0, **fait** | Point d'étape après la PR #334 ; P682 | `architect` ; session | feuille de route et registre commités (`1530f03`), PR #336 ouverte en brouillon |
| 1, **fait** | Fiche, § 1 et § 2 : question et critères | `macro` pilote, puis `monnaie` et `jeu` ; mainteneur | dix critères validés avant toute mesure des options (`5d06f38` ; P683, P684) ; liste fermée |
| 2a, **fait** | Équations des options et coefficients arrêtés (fiche, § 3, étape 0 du plan de mesure) | `macro` | équations, comptage et grilles écrits dans la fiche avant le lot 1 (`80c08d2` ; point F8, `e8de8d4`) |
| 2b, **fait** | Lot 1 : arrivées en forme fermée (étape 1), puis tri des options | `coder` → `audit` ; `macro` lit le tri | statu quo retrouvé aux valeurs publiées, sinon arrêt ; toute la grille publiée ; une option qui manque le critère 1 ne passe au lot 2 que dans une combinaison (`6bdc2f6`, `06cb0e6` ; constats `2fc56fb`). **Résultat** : aucune des 16 configurations ne tient toutes les exigences ; le point 6 du § 3.0.3 de la fiche s'applique |
| 2c, **fait** | Lot 2, en entier (P686) : stabilité et trajectoires (étapes 2 et 3) sur huit configurations, dont les quatre avec « Capital » sous deux formes de salaire (F8), soit douze mesures ; robustesse (étape 4) ; mesures complémentaires | `coder` → `audit`, deux reprises (P687) | mesures publiées avec leur commande (`b3159f3`, `46bc6ae`). **Résultat** : exigences des étapes 2 et 3 tenues, sauf pour « Capital » seule, critère 5 (a) non mesurable (P690) et 6 (a) manqué sous la forme tendancielle des salaires |
| 2d, **fait** | Fiche, § 3 à § 7 : options, tableau comparatif, avis | `macro`, `monnaie`, `jeu` | chaque option jugée sur chaque critère (`1ae8b37`) ; accord des trois experts sur Dette-2, avec réserves, et sur l'ordre des travaux |
| 3, **fait** | Décision du mainteneur ; fiche, § 8 et § 9 | mainteneur ; `architect` | M53, P687 à P691 consignées ici, au registre et dans la fiche (`1ae8b37`) ; #337 et #338 créées |
| 4 | Revue finale, puis handoff et sortie du brouillon | vérificateurs selon les déclencheurs ; session | constats traités, handoff en dernier commit |

**Condition d'arrêt** : tout changement d'un résultat du moteur ou d'une empreinte (`tests/references/`) arrête le travail et revient au mainteneur. Les variantes sont composées en mémoire, hors de `src/`.

La fiche de la ligne 20 (PR #334, § 7) se lit par `git show b653f88:docs/feuille-de-route.md`, § 1.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau (ligne 20 : `git show b653f88:docs/feuille-de-route.md` ; ligne 19 : `git show 60cd01d:docs/feuille-de-route.md` ; lignes 18 bis et 19 à `eec04fd`) et paragraphes de renvoi : historique, partie S, § 2, puis parties R, Q, P et O, et « Lecture des renvois ».

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 21, en cours | **Instruction de la fermeture budgétaire**, `claude/fermeture-budgetaire` (§ 1) | #317 | PR #336. Documentation et mesure, `src/` inchangé (P682, P685). **Décidée** (M53) ; restent la revue finale et le handoff (rang 4). |

**Version 2, simulateur (J4), indicative** : la version 1 est close (§ 9) et #317 est tranchée (M53) : le cadrage peut s'ouvrir après la fusion de la PR #336, #263 instruite d'abord (M42).

**Ordre des travaux décidé le 29/12/2026 (P689)** ; motifs : `docs/blocs/fermeture_budgetaire.md`, § 5.8 et § 9.1. Il **amende, pour le seul levier de taux**, « avant les leviers » de M41 (CV-19, #322), de M44 (CV-15, #148) et « avant le J4 » de P398 (#223).

| Rang | Travail | Conditions |
|---|---|---|
| 1 | Trancher « Taux » (#337), la coder si elle est retenue | critères validés avant l'essai ; #263 avant ou avec, « Taux » lisant la cible (proposé par `architect`) |
| 2 | **Première tranche, étroite** (M51, CV-5) : taux directeur, un scénario apparié, rapport en ligne de commande | #323 ; critère d'équilibre entre leviers écrit avant l'essai (M40, #56 ; P672) ; hausse saisie bornée, en niveau et en ampleur. Réglages **provisoires** : aucun verdict de ce critère ni calage n'en est tiré, scénarios rejoués après le rang 6 |
| 3 | #148 (titres négatifs) ; #223 et #248 (taux négatif) | — |
| 4 | Coder Dette-2 (#338) | source de ζ relue (M34) ; #55 étant fermée, #338 porte seule cette condition |
| 5 | #322 (a_π et a_I) | toutes les pièces retenues dans le moteur |
| 6 | λ_e recalé, une seule fois (P688) | règle de M37 rejouée en entier ; visa |
| 7 | Leviers budgétaires, puis levier de cible | budget : #321 (M40, CV-17), avec #89 et #269 ; cible : #54, #80 et la mesure par taille de choc de #325 |

- **Au cadrage** (M51, CV-5) : nombre de branches fixé d'avance ; chaque critère classé « bloque le jalon » ou « suivi plus tard » ; point avec le mainteneur à mi-budget.
- **Avant le cadrage du J4** : #263 (M42).
- **À trancher par le mainteneur au cadrage du J4** : place de #318 et valeurs des bornes provisoires (§ 4, points ouverts) ; fenêtre de jugement du critère « sans réactivation » après une dépense doublée, qui n'en a pas alors que la réactivation observée survient au tour 124 (`jeu`) ; joindre ou non la ligne 17 de I1, boucle investissement–demande, aux mesures sur le moteur de #272 (`macro`).
- **En tête du J4** : #337 ; ADR sur l'assemblage du modèle dans `src/` et la durée de vie des leviers (#323) ; calibration restante (#318), puis #272, et #164 ; fiche sur la participation ou les heures de travail (#46, #246 ; M43).
- **Avant l'ouverture des leviers**, désormais levier par levier : **taux**, rang 1 et conditions du rang 2 ; **budget**, rangs 3 à 6 et #321 ; **cible**, en plus, #54, #80 et #325.
- **Ligne « refus typés hors du sentier »** (P316) : #194, #197, #199, #201, #202 et Q-a ; #227, option (i) ; #120 avec #283 (M46).
- **Au plus tard avec les restitutions du J4** (#70, #79, #81, #82) : #335, niveaux normaux publiés liés au script d'état stationnaire.
- **Au passage** : #177 (P633), #291 (P637), #324 (paquet de partie), #332. **Scénarios appariés** : #269 (P564) avec #56 et #89 ; #273 (P575, P580).

Issues à rédiger plus tard : aucune au 29/12/2026. Créations antérieures : historique, parties S, R, Q, P, O, N et M.

## 3. Issues hors plan

*Relevé du 29/12/2026* : **69 issues ouvertes** (`gh api "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100"`, hors PR) : les 67 du relevé du 28/12/2026, recomptées, plus #337 et #338 (P691). Chacune a sa ligne ci-dessous. Relevés antérieurs et lignes des issues fermées : historique, partie S, § 3, puis parties R, Q, P et O.

| Issue | Objet | Branche prévue | Remarque |
|---|---|---|---|
| #10 | Registre d'exemptions de la concordance | hors plan | aucune exemption prévue |
| #37 | Aucun levier d'offre au socle | J4, au plus tard J7 | M26, M28 ; doit fournir le coût d'une relance, « gratuite » après la partie (M53, D6) ; « Capital » lui est laissée |
| #46, #47, #48 | Okun ; prix administrés ; levier de répartition | J4 (#47 puis J7) | #46 avec #246 ; **#46 en tête du J4** (M43) ; #48 : levier envisagé sur la marge normale plutôt que sur la norme salariale (fiche « prix », § 9) |
| #52, #53, #63, #70, #79 | Restitutions et scénarios O2, O3 | J4 | #70 et #79 complétées par `jeu` le 28/12/2026 (m-34, P679) ; #335 au plus tard avec elles |
| #54, #56 | Aller-retour de π\* ; signe net d'une hausse de taux | J4, sans `Closes` | conditions d'ouverture tenues dans les deux issues, relues au cadrage du J4 (P672) ; #155 (P180) ; **commentaire de `jeu` du 19/12/2026** (critères d'ouverture (a) à (c), P567), à instruire avec #263 ; #56 ↔ #267 (l. 2147) ; #56 avec #269 ; #56 : critère d'équilibre entre leviers (M40), après #337 |
| #57 | Crises de crédit sous la règle F | J6 | inchangé |
| #64 | S-ζ hors cible durable | J5 | ≠ #88 (point 4) |
| #78, #89 | Coût de la dette ; stratégie dominante | J4 (#78 puis J6) | #89 dépend de #269 (partie J4 de #88, P564) ; #89 : combinaison de `jeu` ajoutée, baisse d'impôt et de dépense (P691) |
| #80 | Superneutralité (critère 13 de la fiche 8) | hors branche, échec attendu | voie (c) de M32 maintenue ; #241 rattachée (P515) ; #266 ↔ #80 ; **chaque cause mesurée seule et ensemble avant le cadrage du J5 et le levier de cible** (M42) |
| #81, #82 | Restitutions des blocs 8 et 9 | J4 | republication de #81 sous RD et (L) faite (P457) ; #82 restitue la priorité de caisse (#224) ; #81 : taux réel rapporté à la cible à côté du taux réel constaté (M42) ; un seul des deux indicateurs qui font double emploi (M48) ; #82 : ordre effectif des paiements (M44) |
| #108 | Identifiants Cn et Co | J5 | P46 (a) |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295), avec #283 | option (a) de P82 maintenue ; **maintenue au J4** (M46), test en échec attendu |
| #135 | `tab:phases` et levier de taux au J4 | J4 | recoupe #54, #56 |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4 ; crise au J6 | lien #247 ; #321 |
| #148 | Titres publics négatifs sous rachat net ; L et L^CB négatifs à l'ouverture | **rang 3 du J4, avant #338** (M44, amendée par P689), instruction de `monnaie` avant (P178) | atteint sur le moteur en 87 mois après +10 points de barème ; arrêt ou mécanisme à trancher, ce qui décide de deux cas manqués par Dette-2 ; test en échec attendu ; étendue à L et L^CB (refus strict) |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #155 | Durée d'une partie | avant le J4 (P180) | décisions du mainteneur |
| #164 | δ et consommation de capital fixe ; ce que recouvre le « dividende » des entreprises | **avant les scénarios du J4** (M41) | née de #92 ; `macro` |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de #130 |
| #177 | Concordance : balise d'un label dans le module de son radical | J4, première branche qui ajoute des équations `eq:observation-…` (P633) | le risque décrit y devient réel ; question du mainteneur avant (balises de `moteur/` qui calculeraient des identités `noyau`) |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #227 (P418) |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017) | J5 ou J7 (P394) | `etat/` |
| #223 | Bloc 8 : taux directeur négatif durable ; plancher (P181) | **rang 3 du J4, avant #338** (P398, amendée par P689) | ↔ #88 (point 2), #81, #248 ; mesures à λ_e = 2,5 versées le 25/12/2026 |
| #224 | Bloc 9 : priorité de caisse effective | avant J6 (P399) | `macro` pilote ; restitution par #82 ; ordre effectif écrit dans la spécification par #305 (M44) |
| #227 | Identité cumulée jugée sur son incrément : valeur nette « par les flux » fausse à l'état initial | J4, « refus typés », option (i) (M46) | `macro` ; refus nommé à la construction par les scénarios |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer | hors plan : relecture intégrale avant le J4 (P452) | créée contre la recommandation d'`architect` |
| #242 | Restitution de la règle de taux | J4, avec #54, #135 | `app-review`, `jeu` ; taux réel rapporté à la cible (M42) |
| #245 | BC3 : ancrage des anticipations distinct du gain d'apprentissage | hors plan ; fiche comparative sur décision du mainteneur (rouvrirait M32) | avec #263 ; mesures versées (M41) |
| #246 | Coefficient d'Okun du modèle | J4, avec #46 | `macro` ; en tête du J4 (M43) |
| #247 | ti → 0 quand l'inflation se désancre de π\* | J4, avec #143 ; instruction de `macro` avant | marque maintenue (P526) ; avec #263 |
| #248 | C219 (v) : identité au bit de M36 rompue à π\* = 0 sous −5 % | avec #223 (rang 3) | défaut masqué à λ_e = 2,5 (P525) |
| #251 | Test zéro, B19 : égalités à 10⁻¹² rompues à échelle effondrée | avant les scénarios du J4 (P498) | ADR 0017 |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **avant le cadrage du J4** (M42) : instruction hors branche, entreprises seules, puis ménages aussi ; `macro` pilote, `monnaie`, `jeu` | avec #247, #245 et #54 ; une correction rouvrirait M27 et M28 ; #263 → #266 et #337 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que le mainteneur joint les textes à une session, hors du dépôt | P532, P654 ; serveur de NBER inaccessible (HTTP 403 le 24/12/2026) ; réserve « citations non relues » maintenue ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) ; **au J4 après le calage de λ_v et λ_IN (#318)** (M43) ; y joindre les trois critères de stabilité non mesurés sur le moteur (M48) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #283 | Table du cadre : domaines non vérifiés à la construction d'un `Cadre` varié | **J4, « refus typés », avec #120** | née de P616 ; même objet que #120 ; aucune valeur du dépôt ne l'atteint ; deux lectures de la spécification, à trancher alors par le mainteneur |
| #291 | Tests et outils : appels en valeur par défaut d'argument (B008), sept cas | J4, au passage (P637) | priorité faible ; aucun défaut constaté |
| #295 | CI : l'installation de TeX Live se fige jusqu'à la limite de 20 min | **hors plan** (P650) | `enhancement`, `needs-triage` ; cause non établie ; résultats inchangés ; candidate au correctif rapide si elle ne touche que `repo:` |
| #317 | Fermeture après un choc budgétaire permanent | **ligne 21**, PR #336 : **décidée (M53)**, fermée par la fusion | suites : #337, #338 |
| #337 | Trancher « Taux » (richesse visée sensible au taux) | **rang 1 du J4** (P689) | `macro` pilote, `monnaie`, `jeu` ; critères à valider avant l'essai ; M27 (d), M34 et C14 si une pièce est retenue |
| #338 | Coder Dette-2 (rappel de dette dans l'impôt des ménages) | **rang 4 du J4** (M53, P689) | `coder`, `audit`, `docwriter`, `macro` ; critères à valider avant le code ; visa ; forme de b̄(π\*) à fixer d'abord par `architect` |
| #318 | Calibration restante : dix-sept paramètres sans source | avant les premiers scénarios du J4 (M41) ; **place par rapport à la première tranche à confirmer** (§ 4) | change des résultats : visa ; → #272 ; avant #322 et λ_e, selon `architect` |
| #321 | Arrêt nommé à la sortie du domaine garanti de l'investissement | avant les leviers budgétaires du J4 (M40) | avis de `jeu` d'abord ; avec #143, #247 |
| #322 | Instruire ensemble a_π et a_I | **rang 5 du J4**, après #338 (M41, amendée par P689) | `monnaie` pilote, `jeu` ; critères écrits avant l'essai ; λ_e recalé ensuite, une seule fois (P688) |
| #323, #324 | Assemblage dans `src/` et durée de vie des leviers ; paquet de partie | en tête du J4 ; J4 (M49) | ADR d'`architect` ; ↔ #222 |
| #333 | Marge de caisse sous choc ; propension totale | J4 (P662) | `macro` |
| #325, #332 | Défauts mineurs différés, première et seconde séance | neuf points de #325 **faits** (PR #334), sans fermeture (P661) ; le reste au fil de l'eau (M52) | #325 porte la mesure du coût d'une désinflation selon sa taille, avant #54 ; certains points demandent un visa |
| #335 | Lier au script d'état stationnaire les niveaux normaux publiés dans les restitutions (ménages, investissement) | au plus tard avec les restitutions du J4 | née de #319 (P681) ; `coder`, `audit` ; aucun résultat changé ; ↔ #70, #79, #81, #82 |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 29/12/2026** (états précédents : `git show 3646650:docs/feuille-de-route.md` et `git show 60cd01d:docs/feuille-de-route.md`, § 3 ; historique, parties S et R) :
- **levée** par M53 : #317 → cadrage de la version 2 ;
- **ajoutées** (P689) : #337 → première tranche du J4 (#56) ; #148, #223 et source de ζ → #338 → #322 → λ_e → leviers budgétaires → levier de cible ; #337 → #322 ;
- **proposée par `architect`, à confirmer** : #263 → #337 (« Taux » lit la cible) ; #318 → #322 (a_I est dans les deux) et λ_e ;
- **transformées** : #322, #148 et #223 → leviers du J4 devient → leviers **budgétaires** et de cible, le taux directeur s'ouvrant avant ; #321, inchangée, porte sur les leviers budgétaires (M40) ;
- **maintenues** : #263 → cadrage du J4 ; #323 → interface du J4 ; #318 → #272 et scénarios du J4 ; #335 → restitutions du J4 (#70, #79, #81, #82), au plus tard en même temps ; #325 (taille du choc) et #80 → levier de cible (#54) ; accès aux textes de Ball → #264 ; #283 ↔ #120 ; #88 → #269 → #89 ; #88 (point 2) ↔ #223 ; #267 ↔ #56 ; #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; #264 → M37, M38 ; les listes antérieures (historique, parties R à K) qui ne sont ni levées ni transformées.

## 4. Décisions du mainteneur

M1 à M38, arrêtées du 29/09/2026 au 11/12/2026 : **texte intégral, qui fait foi** : M1 à M34, avec le paragraphe d'introduction (forme canonique `Mn`, décisions de mise en œuvre sans numéro) : historique, partie J, complément du point d'étape après la fusion de la PR #218, § 4 (copié sans modification, P388) ; M35 et M36 : partie J, complément des rangs 0 bis à 3 de la ligne 15 (copié sans modification, P438) ; M37 et M38 : partie Q, complément du rang 1 de la ligne 18 (copié sans modification). Le tableau ci-dessous en est l'index ; ses lignes portent les numéros lus par `outils/concordance_spec_moteur.py` (règle 4). Une décision M-n postérieure garde son texte intégral dans le tableau tant qu'elle n'en est pas sortie.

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
| M27 | 03/10/2026 | Ménages : option C, cible de richesse | `docs/blocs/menages.md` § 8 |
| M28 | 03/10/2026 | Investissement : option S-ζ, règle de financement F | `docs/blocs/investissement.md` § 8 ; motif précisé de façon prospective par P617 (21/12/2026) |
| M29 | 03/10/2026 | Contrat des phases : écritures d'état en phase 9 | ADR 0009 |
| M30 | 03/10/2026 | Cible π\*_t variable d'état ; facteur Γ^e | ADR 0010 |
| M31 | 04/10/2026 | Banque commerciale : option C | `docs/blocs/banque.md` § 8 |
| M32 | 04/10/2026 | Banque centrale et anticipations : option C ; C15 défaut connu | `docs/blocs/banque_centrale.md` § 8 |
| M33 | 04/10/2026 | État et dette : option C-HS ; A8 ; M^G\* = m × paiements bruts (règle sans cible de dette **révisée par M53**, code à venir) | `docs/blocs/finances_publiques.md` § 8 |
| M34 | 17/11/2026 | Calibration du socle, table T1 ; #163 avant la démonstration J4 | `docs/blocs/calibration.md` § 7 ; PR #162 |
| M35 | 30/11/2026 | Tolérances du noyau, \|r\| ≤ ε × (S + F), révisant M22 sur son point « tolérances » (F d'une contrepartie de règlement **amendée par M45**) | ADR 0017 ; ADR 0005, 0014 et 0016 annotés ; #195, #200 |
| M36 | 30/11/2026 | Encaisse visée du Trésor (E8), forme RD, révisant M33 sur « M^G\* = m × paiements bruts » | ADR 0005, point 13, annoté ; #219, #154 ; fiche 9 § 8 |
| M37 | 02/12/2026 | Réouverture de #163 : source de λ_e = L. Ball (1994), tableau 5.3, borne 2,92 % d'une année ; critères C1 à C6 ; l'ancien verdict reste publié ; M34 inchangée | texte intégral : historique, partie Q, complément du rang 1 de la ligne 18 ; P469 à P475 ; `tab:calibration` |
| M38 | 11/12/2026 | Pic de SR_Y^Ball lu au dernier pas du plateau (lecture C) ; **λ_e porté de 2,7 à 2,5 par an** ; confirmée le 12/12/2026 sous raison corrigée (P533, P534) | texte intégral, avec son annotation : historique, partie Q, complément du rang 1 de la ligne 18 ; #244, #257 à #259 |
| M39 | 23/12/2026 | **Le projet procède par versions** (ADR 0020). (1) « Où s'arrête la première version du projet ? » : « **Au socle, J3 (Recommandé)** » ; version 1 = J0 à J3, économie fermée à un pays. (2) « Si la version 1 est le socle, quand faire sa revue ? » : « **Après les deux (Recommandé)** », c'est-à-dire après les lignes 18 et 18 bis ; la revue de version 1 tient lieu des revues de fond de `macro` et de `monnaie`, et J3 est prononcé à sa clôture. (3) « Faut-il fixer dès maintenant les versions suivantes ? » : « **Non, suite indicative (Recommandé)** » ; simulateur (J4), puis une version par jalon, à confirmer à chaque clôture. | Questionnaire de séance du 23/12/2026, rapporté par la session, sur l'avis d'`architect-approfondi` sous Fable ; § 9, § 2 (ligne 19), § 6 |
| M40 | 24/12/2026 | **Leviers budgétaires.** CV-1, « Déclarer et réinstruire (Recommandé) » : M33 maintenue dans la version 1 ; la plage qui admet un état d'arrivée et l'ampleur mesurée sont publiées par un outil et tenues par un test ; avant le cadrage de la version 2, comparer un impôt qui réagit à la dette, une consommation sensible au taux et un capital utile à la production. CV-17, « Arrêt avant les leviers (Recommandé) » : refus typé à la sortie du domaine garanti de l'investissement, choix budgétaires compris, avant d'ouvrir ces leviers. CV-20, « Critère au cadrage du J4 (Recommandé) » : poids du taux directeur face au budget jugé sur un critère écrit avant l'essai. *Cas.* | #299, #317 ; #321 ; #56 ; fiche 9 § 8 annotée |
| M41 | 24 et 25/12/2026 | **Calibration.** CV-2, « Écrire le report (Recommandé) » : J3 prononcé en disant que dix-sept paramètres restent sans source ; calage avant les premiers scénarios du J4. CV-18, « Instruire d'abord (Recommandé) » : dividende des entreprises, calibration maintenue. CV-19, « Corriger, puis instruire (Recommandé) » : a_π et a_I maintenus, instruits ensemble avant les leviers. CV-21, « Garder et corriger (Recommandé) » : λ_e = 2,5 maintenu (M38). CV-50 (25/12), « Corriger la phrase (Recommandé) » : le coût d'une désinflation dépend un peu de sa taille ; λ_e confirmé. *Cas.* | #300, #318 ; #164 ; #307, #322 ; #245 ; #330, #325 ; CV-19 amendée par P689 |
| M42 | 24/12/2026 | **Inflation et cible.** CV-3, « Instruire avant le J4 (Recommandé) » : ménages et entreprises lisent encore la cible ; M27 et M28 maintenues dans la version 1. CV-22, « Dire, instruire avant J5 (Recommandé) » : effet réel durable de la cible toujours accepté (M32), causes dites non établies. CV-23, « Garder, instruire avant J5 (Recommandé) » : règle d'endettement (M28) maintenue, son coût écrit. CV-24, « Garder et expliquer (Recommandé) » : glissement sur douze mois gardé, effet de base déclaré ; variation mensuelle annualisée affichée au J4. CV-32, « Montrer les deux (Recommandé) » : taux réel constaté et taux réel rapporté à la cible, au J4. *Cas.* | #263 ; #307, #80 ; #81, #242 |
| M43 | 24/12/2026 | **Emploi.** CV-16, « Documenter, puis J4 (Recommandé) » : texte corrigé ; fiche sur la participation ou les heures de travail en tête du J4. CV-26, « Rejuger au J4 (Recommandé) » : M25 maintenue dans la version 1 ; bande remesurée, sens du critère et option symétrique réexaminés après le calage de λ_v et λ_IN. *Cas.* | #306, #46, #246 ; #272 |
| M44 | 24/12/2026 | **Caisse et titres de l'État.** CV-29, « Maintenir (Recommandé) » : M22 maintenue, l'État paie son mois sur sa caisse d'ouverture ; à rouvrir seulement si ce plafond gêne les scénarios du J4, découvert infra-mensuel en première piste. CV-14, « Corriger le texte (Recommandé) » : ordre effectif des paiements écrit ; fond à #224. CV-15, « Mesures à #148 (Recommandé) » : titres négatifs, arrêt ou mécanisme avant les leviers. *Cas.* | #224, #248 ; #305 ; #148 ; CV-15 amendée par P689 |
| M45 | 25/12/2026 | **Tolérance d'une contrepartie de règlement**, CV-47, « Corriger la tolérance (Recommandé) », **amendant M35** sur S1 (a) : pour les lignes 17, 20 et 22, F comprend aussi les stocks d'ouverture des moyens de paiement. ε, S et les autres identités sont inchangés ; aucun résultat ne change. **Règle.** | ADR 0017, annotation du 25/12/2026 ; ADR 0005 et 0014 annotés ; #328 |
| M46 | 24 et 25/12/2026 | **État initial et tables hors domaine.** CV-43, « Corriger maintenant (Recommandé) », puis **amendée le même jour**, « Deux conditions exactes (Recommandé) » : six conditions d'existence ajoutées, seize en tout, la marge de E6 n'étant exigée que si des transferts sont visés. **Règle.** CV-30, « Contrôler au J4 (Recommandé) » : valeur nette « par les flux » fausse, refus au J4. CV-13, « Reporter au J4 » : table du cadre à un autre nombre de pas par an ; **seule réponse qui s'écarte de la recommandation** (corriger sur la branche) ; P295 maintenue. *Cas.* | ADR 0015, annotation du 25/12/2026 ; #226 ; #227 ; #120, #283 |
| M47 | 24 et 25/12/2026 | **CI et plateforme de référence.** CV-37, « Figer l'image (Recommandé) », **révisant M16** : image épinglée, changée par une PR dédiée avec tableau avant / après. CV-38, « Tests en parallèle (Recommandé) ». CV-25, « Contrôle rapide et longs (Recommandé) » : empreintes des bancs comparées à chaque PR, outils longs à la demande ; références après choc à l'entrée du J4, sous visa. CV-48 (25/12), « Rouge, non requis (Recommandé) » : un écart d'empreintes met son travail au rouge sans bloquer ; alertes lues avant tout handoff. CV-4, « Publier, test non bloquant (Recommandé) » : trois dépassements du coût du noyau publiés, seuil inchangé, budget du modèle complet seul bloquant. **Règles.** | ADR 0003 et 0014 annotés ; `docs/agents/handoff.md`, « Lire la CI » ; #311, #312, #309, #329, #297 |
| M48 | 24 et 25/12/2026 | **Critères et essais.** CV-27, « Écrire, mesurer au J4 (Recommandé) » : trois lignes de I1 dites non mesurées sur le moteur. CV-31, « Préciser sans abaisser (Recommandé) » : seuil de dette gardé à 0,5 point, seuil d'inflation confirmé. CV-33, « Régler au J4 (Recommandé) » : deux indicateurs qui font double emploi. CV-45 (25/12), « Préciser le verdict (Recommandé) » : critère 16 sous placement raté de moitié, « tenu, non probant pour le délai de désactivation », ancien verdict gardé. *Cas.* CV-44, « Contrôler tous les essais (Recommandé) », et CV-46, « Étendre le refus (Recommandé) » (25/12) : un essai dont le choc n'a pas lieu échoue ; un banc désaccordé de son état de départ est refusé. **Règles.** | #308, #272 ; #81 ; #330 ; #326, #327 |
| M49 | 24/12/2026 | **Forme du moteur au J4.** CV-34, « Décider, déplacer au J4 (Recommandé) » : le modèle complet, assemblé jusqu'ici dans les tests, le sera dans `src/` ; déplacement contrôlé par les références et les empreintes. CV-35, « Confirmer et compléter (Recommandé) » : les leviers passent par les **entrées du tour** ; durée de vie d'un levier à fixer. CV-36, « Créer l'issue du J4 (Recommandé) » : paquet de partie. **Règles**, à mettre en forme par un ADR en tête du J4. | #323, #324 ; ADR 0014, annotation du 25/12/2026 |
| M50 | 24 et 25/12/2026 | **Spécification.** CV-40, « Une fois par branche (Recommandé) » : PDF recommité avec le dernier commit du texte. **Règle.** CV-49 (25/12), « Verdicts + relevé (Recommandé) » : les valeurs qui portent un verdict ou une phrase sont liées au texte par un test ; les autres vont dans un relevé versionné, comparé après tout changement de calibration. **Règle.** CV-28, « Refaire ceux qui comptent (Recommandé) » : P566 vaut pour les chiffres qui fondent une règle ou un verdict. **Règle.** CV-6, « Séparer en annexe (Recommandé) » : corps réduit à l'état en vigueur, journal des mesures en annexe du même fichier. CV-8, « Corriger et tout balayer (Recommandé) » ; CV-9, « Corriger les encadrés (Recommandé) » ; CV-10, « Tableau complet (Recommandé) » ; CV-12, « Étendre #296 (Recommandé) ». *Cas.* | ADR 0004 annoté ; #314 ; #301 ; #310 ; #319 ; #302 ; #303 ; #296 |
| M51 | 24/12/2026 | **Organisation.** CV-5, « Budget et tranche étroite (Recommandé) » : conditions du cadrage de la version 2 (§ 2). CV-7, « Registre et règles clés (Recommandé) » : registre court des règles permanentes ; les règles que les agents appliquent vont dans `CLAUDE.md`, les fiches et `docs/agents` ; **chaque décision dit si elle crée une règle ou règle un cas**. CV-11, « Écrire et bloquer (Recommandé) » : cinq règles écrites, `git stash` refusé. CV-39, « Un seul commit déclaré (Recommandé) » : commit de republication, à la place de P242, P423, P433, P437 et P529. CV-41, « Mesurer, puis filtrer (Recommandé) » : inventaire filtré, seuils fixés, 200 décisions puis question (25/12). CV-42, « À la main, fichier aligné (Recommandé) » : dépendances Python mises à jour une fois par version. **Règles.** | `CLAUDE.md` ; ADR 0020 annoté ; #320 ; #304 ; #313 ; #315 ; #11, #14 |
| M52 | 24 et 25/12/2026 | **Conduite de la revue.** Alerte des corrections retenues : « Continuer ici, deux à part (Recommandé) » le 24/12, soit #319 et #320 dans une branche séparée avant le cadrage de la version 2 ; « Continuer ici (Recommandé) » le 25/12. Défauts mineurs, aux deux séances : « Corriger, trier le reste (Recommandé) ». #226, #148, #223 et #325 : modifications approuvées. Surveillance de la PR #298 une fois prête : « Oui ». Visas du 25/12 : vitesse λ_H, « Publier « tenu » (Recommandé) » ; capital sur PIB, « Publier « non tenu » (Recommandé) ». *Cas.* | #316, #325 ; #331, #332 ; PR #298 |
| M53 | 29/12/2026 | **Fermeture budgétaire** (#317), **révisant M33** et citant M37 et M38. « Quelle règle pour un choix budgétaire permanent ? » : « **Dette-2 (Recommended)** ». L'impôt des ménages reçoit un rappel, 5 % par an de l'écart entre la dette publique et une dette visée, fonction de la cible d'inflation ; la couverture des intérêts reste entière. **Dérogation** à la règle de verdict de la fiche : l'exigence 1 (a) est manquée, 6 cas tenus sur 9 ; le verdict « non tenue » reste publié et aucun critère ne bouge (P683). Écartées : garder la règle actuelle ; Dette-2 + Taux. « Taux » s'instruit à part, « Capital » est laissée à #37. Pas encore dans le moteur : M33 le décrit jusqu'au code. **Règle** (contrat technique). | `docs/blocs/fermeture_budgetaire.md`, § 8 et § 9 ; #338 |

**M40 à M52, revue de version 1** : réponses du mainteneur à l'outil de questions de la session, rapportées par elle, citées par leur libellé ; « CV-n », numéro du constat ; « Règle » : oblige encore après la branche ; « Cas » : règle un point. Fiches et preuves : `git show 5bf7538:docs/revue-de-version.md`, rubrique 3. **Décisions confirmées sans trace écrite** (ADR 0020, mise en œuvre h) : aucune, l'inventaire n'en donne aucune « nulle part » ; seul le lieu d'assemblage du modèle, relevé par CV-34, manquait, et M49 le consigne. Une soixantaine de décisions n'ont pour trace qu'une issue, une PR, un commit ou un test : elles restent en vigueur ; le registre dit lesquelles sont des règles.

**Décisions sans numéro M et points D1 à D13, G1, F2, S1, S2** : historique, partie A, § 4 ; leur état est au registre.

### Décisions P1 à P659

Texte : `docs/feuille-de-route-historique.md`, index par numéro en tête. Ce que chacune vaut aujourd'hui (règle, contrat, cas ou remplacée) : `docs/regles.md`.

### Décisions P660 à P663 (clôture de la revue de version 1, ouverture de la ligne 20), 25 et 28/12/2026

Source : outil de questions de la session, réponses rapportées par elle. Quatre **cas**.
- **P660** (28/12) : question « La PR #298 est fusionnée et aucune branche de travail n'est ouverte. J'ouvre la ligne 20 (« documentation et registre des règles », #320 puis #319) avec sa PR brouillon vers main ? » ; réponse « **Ouvrir (Recommandé)** ».
- **P661** (28/12) : question « L'issue #325 regroupe des défauts mineurs différés de la revue. Ses neuf points d'organisation et de texte (m-7, m-8, m-16, m-22, m-23, m-30, m-34, m-73, m-90) peuvent rejoindre la ligne 20 ; les autres points resteraient pour plus tard. Les joindre ? » ; réponse « **Joindre ces neuf points (Recommandé)** ». Effet : #325 reste ouverte pour le reste, sans `Closes`.
- **P662** (25/12) : réponse « **Créer une issue J4 (Recommandé)** ». Effet : #333 créée, #272 complétée.
- **P663** (25/12) : branche distante `claude/bold-maxwell-ptoa7q`, réponse « **La supprimer (Recommandé)** ». Suppression refusée à la session (HTTP 403, deux essais) : action du mainteneur.

### Décisions P664 à P677 (ligne 20, rangs 1 à 3), 28/12/2026

Source : outil de questions de la session, réponses rapportées par elle et citées par leur libellé. « Règle » : au registre ; « cas » : point réglé une fois.
- **P664** (*règle*) : contenu du registre des règles permanentes (#320) ; « **Règles de conduite seules (Recommandé)** ». Un contrat technique n'y est que listé, son texte faisant foi.
- **P665** (*règle*) : où garder les décisions qui règlent un cas ; « **Numérotées, puis lues dans git (Recommandé)** ». L'historique ne grossit plus.
- **P666** (*règle*) : choix techniques « sans effet sur un résultat, un critère, un ADR ou un contrat partagé » ; « **Oui, tracés dans la PR (Recommandé)** », option ainsi décrite : « Chaque choix est noté dans la PR. En votre absence, une option recommandée sans désaccord entre agents s'applique avec la mention « à confirmer ». » La clause d'absence ne vaut que dans cette portée. Remplace P133, P175 et P301.
- **P667** (*règle*) : visa donné sur un résultat à venir (P377, P441) ; « **Plus de visa d'avance** » : « Tout visa se donne au vu du tableau mesuré. »
- **P668** (*règle*, seule exception à P667) : calibration en plusieurs commits, tableau prédit visé avant le code (P206) ; « **Oui, en faire une règle (Recommandé)** » : « Un seul visa pour la série. Le moindre écart au-delà de 1e-9 arrête le travail et revient vers vous. »
- **P669** (*règle*) : défauts restant après la reprise de `coder` ; « **Seconde reprise sur accord (Recommandé)** » : « Une seconde reprise demande votre accord. Un défaut mineur peut être corrigé par la session et relu par `audit` ; sinon il devient une issue proposée. » Remplace P136, P410, P412 et P462.
- **P670** (*cas*, m-90, #270 D1) : phrase « identiques à deux décimales, sauf deux » de la spécification ; « **Garder la phrase (Recommandé)** ». Point clos.
- **P671** (*cas*, m-90, #261) : deux creux d'inflation à égalité exacte ; « **Garder la règle actuelle (Recommandé)** » : pas de creux retenu, règle de secours. Rouvert si #264 dit autre chose.
- **P672** (*cas*) : conditions d'ouverture des leviers de cible et de taux (P99, inventaire D-374) ; « **Dans leurs issues (Recommandé)** ». Elles y sont : #54 (commentaires (a), (b) et (c)) et #56 (corps) ; relues au cadrage du J4.
- **P673** (*cas*, m-22) : plugin `document-skills` ; « **Le retirer (Recommandé)** » (`4d47399`).
- **P674** (*règle*, m-7) : contrats du moteur décrits par trois ADR ; « **L'ADR 0014 seul (Recommandé)** » fait foi. ADR 0012, 0013 et 0014 annotés.
- **P675** (*règle*, m-16) : bilan des réglages des agents ; « **À chaque fin de version (Recommandé)** ». `docs/agents/routage.md`, § 8.
- **P676** (*cas*, #319) : « **Un commit par lot (Recommandé)** », dérogation à la règle 9 limitée à cette branche.
- **P677** (*cas*, m-34) : mention « davantage s'il dure » sur le recul de l'investissement ; « **La retenir (Recommandé)** », sans chiffre.

### Décisions P678 à P681 (ligne 20, fin), 28/12/2026

Source : outil de questions de la session, sauf P679, message du mainteneur ; rapportées par la session. Quatre **cas**.
- **P678** (#320) : textes versés dans `CLAUDE.md` et les fiches d'agents pour appliquer le registre ; « **Approuver (Recommandé)** » (`40c433f`).
- **P679** (m-34) : message « **Oui, publie les deux commentaires sur #70 et #79** ». Publiés le même jour.
- **P680** (#319) : valeurs de la spécification restées à une ancienne calibration ; « **Corriger maintenant (Recommandé)** », dans un commit à part, anciennes valeurs au journal (`c61fdf1`). Aucun résultat ni verdict ne change. Une valeur jointe après la réponse n'est pas couverte par elle : points ouverts.
- **P681** : contrôle automatique des niveaux normaux publiés dans les restitutions ; « **Créer l'issue (Recommandé)** » : #335.

### Décision P682 (ouverture de la ligne 21), 28/12/2026

Source : outil de questions de la session, réponse rapportée par elle.
- **P682** (*cas*, #317) : question « Aucune branche de travail n'est ouverte depuis la fusion de la PR #334. Où ranger le point d'étape et la fiche comparative de #317 ? » ; réponse « **Nouvelle branche #317 (Recommandé)** » : « Je crée claude/fermeture-budgetaire depuis main et sa PR en brouillon. Documentation seule : point d'étape, fiche, puis ta décision. Le code viendrait plus tard, avec la version 2. »

### Décisions P683 à P685 (ligne 21, critères et mesure), 28/12/2026

Source : outil de questions de la session, réponses rapportées par elle. Trois **cas** (#317).
- **P683** : valider la liste des dix critères de `docs/blocs/fermeture_budgetaire.md` (§ 2, état `5d06f38`) avant toute mesure ; réponse « **Valider la liste (Recommandé)** » : « La liste est ensuite fermée et ne bouge plus après les mesures ».
- **P684** : écarter d'office une solution qui ne réduit pas la hausse du taux d'au moins la moitié (critère 2) ; réponse « **Non, publier et juger (Recommandé)** ». Le critère 2 est une mesure. Dit au mainteneur avec la question : `macro` avait changé d'avis après une estimation à la main ; `jeu` préférait la barre éliminatoire.
- **P685** : où ranger les programmes de mesure et leurs tests, environ 1 800 lignes en deux lots, sans toucher au moteur ni à ses résultats ; réponse « **Dans cette branche (Recommandé)** » : passage par `coder` puis `audit`, premier lot d'abord. Amende P682 (« documentation seule »).

### Décision P686 (ligne 21, ampleur du lot 2), 29/12/2026

Source : outil de questions de la session, réponse rapportée par elle.
- **P686** (*cas*, #317) : quelle ampleur donner au lot 2 (stabilité et trajectoires), sachant qu'aucune des 16 configurations du lot 1 ne tient toutes les exigences ; réponse « **Lot 2 en entier** », option recommandée : les huit configurations du § 3.0.3, point 6, de `docs/blocs/fermeture_budgetaire.md`, les quatre avec « Capital » sous deux formes de salaire (F8), soit douze mesures. Écartées : lot réduit au statu quo, à Dette-2 et à Dette-2 + Taux ; décider sans lot 2. Applique la règle fixée avant la mesure ; critères et coefficients inchangés (P683).

### Décisions P687 à P691 (ligne 21, suites de la mesure), 29/12/2026

Source : outil de questions de la session, réponses rapportées par elle, citées par leur libellé ; prises avec M53. Cinq **cas** (#317).
- **P687** : seconde reprise de `coder` sur le lot 2 (phrase trompeuse dans l'outil des mesures complémentaires, tests manquants ; aucun chiffre changé) ; « **Oui (Recommended)** ». Applique P669.
- **P688** : coût d'une baisse d'inflation sous Dette-2, 3,08 pour 2,92 au plus (M37, M38) ; « **Recalibrer à la fin (Recommended)** » : λ_e ajusté une seule fois, après #322. Aucune valeur n'est fixée ; entre le code de Dette-2 et ce recalage, la borne est publiée « non tenue » (P134) ; visa au moment du changement (P667). Écartées : recalibrer dès le code ; accepter le dépassement.
- **P689** : ordre des travaux ; « **Ouvrir le taux tôt (Recommended)** », sept rangs au § 2. Amende M41 (CV-19), M44 (CV-15) et P398 pour le seul levier de taux. Écartée : tout régler avant d'ouvrir un levier.
- **P690** : règle de #243 (décision du 01/12/2026), qui refuse une lecture de stabilité quand deux racines sont trop proches pour être attribuées ; une lecture sur 1 236 refusée, pour « Capital » seule ; « **La garder (Recommended)** ». La règle est inchangée, et le critère 5 (a) de « Capital » reste « non mesurable ».
- **P691** : issues à la suite de la fiche ; « **Instruire « Taux »** », « **Coder Dette-2** » et « **Commentaires d'issues** ». Effet : #337 et #338 créées ; #89, #148, #223, #321 et #322 commentées.

**Points ouverts ajoutés le 29/12/2026** :
- **à trancher par le mainteneur, au cadrage du J4** : le levier de cible s'ouvre-t-il pendant le J4 ? M32 garde la cible comme paramètre « au socle et au J4 » et n'ouvre le levier qu'après #54 et deux critères de `jeu` ; P689 le place au dernier rang des travaux du J4, sans citer M32. D'ici là, la spécification suit M32. Avis de `monnaie` : l'ouvrir en fin de J4 si les conditions de M32 sont tenues, par une décision qui cite M32 ;
- **à trancher par le mainteneur, au plus tard au cadrage du J4** : #318 (calibration restante) passe-t-elle avant la première tranche ? M41 (CV-2) la veut avant les premiers scénarios du J4, et la tranche en contient un ; P689 ne la cite pas. Avis d'`architect` : après la tranche, dont les réglages sont provisoires, mais avant #322, pour ne recaler λ_e qu'une fois ;
- bornes provisoires de la hausse de taux saisie, niveau et ampleur : aucune valeur décidée ; à proposer par `monnaie` avant la première tranche ;
- textes à reprendre par `docwriter` : phrases de la spécification qui annoncent #317 à venir, ou #322 et #148 avant tous les leviers.

**Points ouverts au 28/12/2026** :
- **à confirmer par le mainteneur** : dans `c61fdf1`, la session a joint une valeur de même nature trouvée après la réponse P680, le rapport de la masse salariale à la production marginale (condition C52), 0,8 → 0,625 (marge de 0,25, puis de 0,60, M34) ; fusionnée avec la PR #334, toujours à confirmer ;
- **lecture à confirmer par le mainteneur** : le registre fait de P668 la seule exception à P667 ; signalé en séance, sans réponse (handoff `96dace6`, § 3) ;
- **AMD EPYC 7763, proche du seuil du noyau seul** : 0,4881 ms pour 0,5 le 25/12/2026 (exécution 51765132287). Un dépassement est publié, sans blocage ni relance qui l'efface (M47, P631). Job « Tests » : 7 min 18 s sur ce processeur, loin des 15 min de P360 ;
- versions (M39) : avant la fin de J6, source des volumes 1 et 2 du cours (J8), rangés dans `archive/`, que M6 supprime ;
- **branche distante `claude/bold-maxwell-ptoa7q`**, présente le 28/12/2026, à supprimer par le mainteneur (P663) ;
- #14 : la liste de contournement du ruleset reste à vérifier par le mainteneur sur GitHub, l'API ne la montrant pas ;
- « Outils longs » : lancé pour la première fois sur GitHub le 28/12/2026, sur `60cd01d` (exécution 52330000381) : six outils sur six en succès, seule annotation la dépréciation de Node.js 20 (#332) ;
- réserves laissées en l'état sur avis de `macro` (historique, partie O), dont la notation de G_r, (1 + g)^{1/n_a}, dans la spécification et trois libellés d'`outils/` : issue éventuelle, à proposer par `macro` ;
- #283 : deux lectures de la spécification, à trancher par le mainteneur au J4 ;
- reportés : « 2,63 % au tour 2 401 » (#273).

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).

## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). Un jalon qui termine une version (§ 9) est prononcé à la clôture de sa revue de version (M39). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2 : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **Prononcé le 25/12/2026**, à la fusion de la revue de version 1 (PR #298, `60cd01d` ; M39), avec ce qui reste ouvert et déclaré : dix-sept paramètres sans source (M41, #318) ; trois verdicts non tenus, E1 et I1-e5 (#80), ligne 4 de I1 (#272) (P649) ; trois lignes de I1 non mesurées sur le moteur (M48, #272) ; citations de Ball non relues (#264). Hors des critères du jalon, deux contrôles de calibration sont hors de leur bande, écarts publiés : taux réel (D3) et capital sur PIB (M52, #164). Critères : `tab:criteres-j3` (`sec:calibration`), arrêtés avant l'essai le 15/10/2026. Déroulé, branche par branche : `git show 60cd01d:docs/feuille-de-route.md`, § 6. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau (PR #294 : `git show 60cd01d:docs/feuille-de-route.md`, § 7 ; PR #232 à #290 comprises) et paragraphes d'introduction des renvois : historique, partie S, § 7 (ligne de la PR #290), puis parties R, Q, P, O, N, M, L, K et J, § 7 de leurs compléments, et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/revue-version-1` | #298 | J3 (ligne 19, revue de version 1), **clôt la version 1** | **25/12/2026, 17:17:35 UTC, commit de fusion `60cd01d`** (parents `eec04fd`, `69c8d69`) | Fermées : les 29 issues annoncées, #11, #14, #226, #296, #297, #299 à #316 et #326 à #331, et elles seules (17:17:37 à 17:17:48 UTC). 97 commits hors fusion (12 `code:`, 11 `tests:`, 67 `docs:`, 4 `repo:`, 3 `claude:` ; `git log --no-merges eec04fd..69c8d69`). Aucun résultat du moteur ne change ; trois verdicts nouveaux ou précisés, avec leur accord (corps de la PR ; M48, M52). 50 constats tranchés : M40 à M52. Fable : 0 sur 3 hors relecture de fond (P658). CI verte sur `main` à `60cd01d` (exécution 51820652893). Handoff de fin : `69c8d69`. |
| `claude/documentation-registre-des-regles` | #334 | aucun (ligne 20) | **28/12/2026, 20:38:54 UTC, commit de fusion `b653f88`** (parents `60cd01d`, `96dace6`) | Fermées : #319 et #320, et elles seules (20:38:55 et 20:38:56 UTC) ; #325 reste ouverte (neuf points faits, P661) ; #335 créée (P681). 35 commits hors fusion (6 `code:`, 4 `tests:`, 23 `docs:`, 2 `claude:` ; `git log --no-merges 60cd01d..96dace6`). Aucun résultat du moteur ne change ; valeurs publiées périmées corrigées (`c61fdf1`, P680 ; tableau dans la PR). Décisions P660, P661 et P664 à P681. Fable : 0 sur 3. CI verte sur `96dace6` (exécution 52379597647). Handoff de fin : `96dace6`. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). **Aucune depuis la fusion de la PR #334** ; consultations de la ligne 20 et de la revue de version 1 : corps des PR #334 et #298. Ligne du 23/12/2026 après la fusion de la PR #290 : historique, partie S, § 8 ; lignes antérieures : parties R, Q, P, O, N, M, L, K et « Lecture des renvois ».

Compteur Fable : ligne 19 à sa fusion, **0 sur 3**, les douze consultations de la relecture de fond étant hors de ce plafond (P658) ; ligne 20, à sa fusion : **0 sur 3** ; ligne 21, à son ouverture : **0 sur 3**.

## 9. Versions

Le projet procède par versions (M39, 23/12/2026 ; ADR 0020). **Aucune version n'est en cours** : la version 1 est close ; la version 2 peut se cadrer, #317 étant tranchée (M53), après la fusion de la PR #336 (§ 2). Suite indicative, à confirmer à chaque clôture : version 2, simulateur (J4) ; puis une version par jalon. Un jalon qui termine une version est prononcé à la clôture de sa revue de version, qui tient lieu de sa revue de fond.

| Version | Contenu exploitable | Branches (PR) | SHA de départ | État |
|---|---|---|---|---|
| 1, « socle » (spécification 3.0-socle) | Économie fermée à un pays, pour le mainteneur, les experts et les lecteurs de la spécification : cadre et huit blocs spécifiés et exécutés, état initial résolu, test zéro et critères de J3 jugés, outils de mesure, premières références. Sans levier ni restitution au joueur. | J0 à J3 : PR #7 à #294, soit 51 fusions dans `fdb3fd4..eec04fd` ; revue : ligne 19, PR #298 | `fdb3fd4` | `close (PR #298, 60cd01d)`, le 25/12/2026 |

SHA de départ de la version 2 : `60cd01d`.

**Borne basse** : la PR #1 (README, 29/09/2026) a été fusionnée avant `fdb3fd4` ; son commit de fusion `7757aa3` n'est pas dans l'historique de `main`, mais sa correction est dans `fdb3fd4`, relu avec la version. L'état `achevée, revue à faire` n'a pas été écrit : le point d'étape et l'ouverture de la revue ont été faits ensemble, le 24/12/2026 (P653).

**Coût de la revue de version 1** : ADR 0020, annotation du 25/12/2026.

- **SHA de départ** : commit de fusion qui clôt la version précédente ; pour la première version, premier commit du projet, inclus. Il reste le même pour une nouvelle revue de la version.
- **État**, dans l'ordre (`en correction` seulement s'il y a un plan de correction) :
  - `en cours` ;
  - `achevée, revue à faire` : dernière branche de la version fusionnée ; la revue de version est la branche suivante (§ 2) ;
  - `en revue (PR #n)` ;
  - `en correction (revue : PR #n)` : plan de correction approuvé, ses branches au § 2, une nouvelle revue de version en dernier ; l'état revient ensuite à `achevée, revue à faire` ;
  - `revue faite (PR #n), close à la fusion` : écrit sur la branche de revue, avant sa fusion ;
  - `close (PR #n, <SHA de fusion>)` : SHA ajouté au point d'étape qui suit la fusion ; la version suivante peut être cadrée.

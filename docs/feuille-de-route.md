# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Plafond : 60 000 octets** (P76). Elle porte le périmètre courant, les jalons, les versions, les points ouverts et les décisions récentes. Les règles qui valent encore sont dans `docs/regles.md`, le registre.

**Dernière mise à jour** : 29/12/2026 (`architect`) : critères de la ligne 22 validés, décisions P695 à P699 ; plan ramené à une seule fiche, T3 (§ 1). `main` = `3c68108` ; branche de travail `claude/taux-et-anticipations`, tête `307e24c`, PR #339 en brouillon. Le même jour : point d'étape après la PR #336, P692 à P694, cadrage de la version 2 **proposé** (§ 2).

**Lignes sorties de la tête** : elles se lisent dans git (`git log -S'<texte>' -- docs/feuille-de-route.md` ; état à la clôture de la version 1 : `git show 60cd01d:docs/feuille-de-route.md` ; à la fusion de la ligne 20 : `git show b653f88:docs/feuille-de-route.md` ; de la ligne 21 : `git show 3c68108:docs/feuille-de-route.md`). `docs/feuille-de-route-historique.md` (parties A à T) est **figé** depuis le 28/12/2026 (P665, ADR 0021) : il garde le texte de P1 à P659 et de M1 à M38, avec un index par numéro en tête, et sa « Lecture des renvois ».

## 1. Branche de travail en cours

**Ligne 22, lecture de l'inflation et poids du taux directeur** : `claude/taux-et-anticipations`, **PR #339** (brouillon), créée le 29/12/2026 depuis `main` = `3c68108` (P692). **Documentation et mesure** : `src/` et `tests/references/` ne changent pas ; `outils/` et `tests/` reçoivent les programmes de mesure.

**But** : que le mainteneur décide quelle inflation lisent les ménages et les entreprises (#263), et quelle pièce, ou aucune, donne au taux directeur un poids lisible (#337), avant la première tranche de la version 2.

**Périmètre** (P692) : **#263** et **#337**, à fermer par la PR si chacune est tranchée ; une pièce retenue reçoit alors son issue de code, comme #317 et #338. **Non décidé** : la place de ce code, cette branche ou la suivante (rang 5).

**Une seule fiche, T3**, `docs/blocs/taux_et_anticipations.md` (choix technique de la session, 29/12/2026, P666). Le plan d'ouverture en prévoyait deux, #263 étant tranchée avant #337. `macro` et `monnaie` situent le risque de stabilité dans le croisement des deux questions (calcul à la main, fiche, § 1.2) : « Taux » lit la même inflation que les ménages. **Les deux décisions viennent donc ensemble, après les essais croisés.** Décisions qui seraient rouvertes, selon l'option : M27, M28, M30, M32 (P695), M34, condition C14 (fiche, § 3.0).

| Rang | Tâche | Agent | Terminé quand |
|---|---|---|---|
| 0 | Point d'étape ; P692 à P694 ; PR en brouillon | `architect` ; session | **fait** (`b9237a3`, PR #339) |
| 1 et 2 | Fiche, § 1 à § 3.0 : questions, critères, options, équations, coefficients, grilles, plan de mesure | `macro` pilote ; `monnaie`, `jeu` ; **mainteneur** | **fait** (`eea7166`) ; liste validée avant toute mesure des options, et fermée (P695 à P697) |
| 3 | **Lot A**, étape a : S0, EM, EM-R, E et le témoin, soit cinq configurations ; valeurs de sonde [S] remesurées | `coder` → `audit` ; `macro` lit et applique le tri (§ 2.7) | statu quo retrouvé, sinon arrêt ; mesures publiées avec leur commande ; lecture classée première désignée |
| 4 | **Lot B**, étapes b à d : V3 et V5 sous S0, puis sous cette lecture ; la finaliste avec Dette-2, soit cinq configurations | comme au rang 3 | tableau croisé complet ; borne de saisie du taux lue par la règle du § 2.5 |
| 5 | Fiche, § 3.1 à § 7 ; **décisions sur #263 et sur #337** ; place du code ; cadrage de la version 2 (§ 2) | trois experts ; `architect` ; **mainteneur** | décisions M-n consignées ; issues de code créées sur accord |
| 6 | Spécification : phrases sur le levier de cible (P694), section proposée si une option est retenue ; revue finale ; handoff | `docwriter`, `macro` ; vérificateurs ; session | constats traités, handoff en dernier commit |

**Configurations** : dix, douze au plus (P697) ; les deux de réserve seulement dans les cas du § 3.0.4 de la fiche.

**Tailles, en tout** : 850 lignes d'outil et 550 de tests (choix de la session). Répartition à confirmer par `coder` : lot A, 400 et 250 ; lot B, 450 et 300. Programmes réutilisés : fiche, § 3.0.4. Précédent : 1 800 lignes prévues à la ligne 21, 4 460 ajoutées.

**Conditions d'arrêt**, retour au mainteneur :
- un résultat du moteur, une empreinte ou une sortie d'un outil existant change ;
- le statu quo n'est pas retrouvé ;
- le total d'outil ou de tests dépasse sa taille de 25 %, en prévision (`coder` l'estime avant d'écrire chaque lot) ou en cours d'écriture ;
- une treizième configuration serait nécessaire.

Si aucun couple ne tient toutes les exigences, le travail continue : aucun critère ne bouge, et le tableau complet va au mainteneur (fiche, § 2.7).

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau : ligne 21, `git show 3c68108:docs/feuille-de-route.md` ; ligne 20, `b653f88` ; ligne 19, `60cd01d` ; avant : historique, partie S, § 2, puis parties R, Q, P et O, et « Lecture des renvois ».

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 22, en cours | **Lecture de l'inflation et poids du taux directeur**, `claude/taux-et-anticipations` (§ 1) | #263, #337 | « Taux » lit l'inflation que #263 choisit (P692) ; PR #339, une fiche, T3 ; critères validés (P697), lot A en cours |

### Ordre des travaux du J4

Décidé le 29/12/2026 (P689, complété par P693 et P694) ; motifs : `docs/blocs/fermeture_budgetaire.md`, § 5.8 et § 9.1. Il amende, pour le seul levier de taux, « avant les leviers » de M41 (CV-19, #322) et de M44 (CV-15, #148), et « avant le J4 » de P398 (#223).

| Rang | Travail | Conditions |
|---|---|---|
| 1 | Trancher « Taux » (#337), la coder si elle est retenue | critères validés avant l'essai (P697) ; tranchée avec #263, après les essais croisés (ligne 22) |
| 2 | **Première tranche, étroite** (M51, CV-5) : taux directeur, un scénario apparié, rapport en ligne de commande | #323 ; critère d'équilibre entre leviers écrit avant l'essai (M40, #56 ; P672) ; hausse saisie bornée, en niveau et en ampleur (règle : fiche T3, § 2.5). Réglages **provisoires** : aucun verdict de ce critère ni calage n'en est tiré, scénarios rejoués après le rang 6 |
| 3 | #148 (titres négatifs) ; #223 et #248 (taux négatif) | — |
| 4 | Coder Dette-2 (#338) | source de ζ relue (M34) ; #55 étant fermée, #338 porte seule cette condition |
| entre 2 et 5 | Calibration restante (#318) | après la tranche, avant #322 (P693) ; visa |
| 5 | #322 (a_π et a_I) | toutes les pièces retenues dans le moteur |
| 6 | λ_e recalé, une seule fois (P688) | règle de M37 rejouée en entier ; visa |
| 7 | Leviers budgétaires | #321 (M40, CV-17), avec #89 et #269 |
| 7, en dernier | Levier de cible, **seulement si** les conditions de M32 sont tenues ; sinon reporté sans bloquer le jalon (P694) | #54, #80 et la mesure par taille de choc de #325 |

### Cadrage de la version 2, simulateur (J4) : proposé, à valider par le mainteneur

**Rien n'est décidé ici.** Proposition d'`architect` du 29/12/2026, demandée par M51 (CV-5) ; à valider au rang 5 de la ligne 22, une fois #263 instruite (M42).

**Nombre de branches : neuf après la ligne 22, une dixième pour le levier de cible s'il s'ouvre, puis la revue de version 2.** Correctifs rapides hors compte ; toute branche de plus demande une décision du mainteneur. Repère : 30 fusions au J3 une fois les équations posées (CV-5).

| N° | Branche | Issues |
|---|---|---|
| 1 | Assemblage du modèle dans `src/`, durée de vie des leviers (ADR) ; pièces retenues par la ligne 22 | #323, issues de code à créer |
| 2 | Première tranche, montrée au mainteneur | #56 (en partie), #135, #155, #242 |
| 3 | Titres et taux négatifs | #148, #223, #248 |
| 4 | Dette-2 | #338 |
| 5 | Calibration, règle de taux, puis λ_e | #318, #164, #322, #272 |
| 6 | Participation ou heures de travail (fiche, puis code) | #46, #246 |
| 7 | Leviers budgétaires | #321, #143, #247, #89, #269 |
| 8 | Refus typés, un seul objet | #194, #197, #199, #201, #202, #227, #120, #283, #251 |
| 9 | Restitutions et scénarios O2 et O3 ; démonstration O5 | #52, #53, #63, #70, #79, #81, #82, #141, #335 |

Les branches 8 et 9 dépassent les trois à cinq issues de `CLAUDE.md` : dérogation à accorder avec le cadrage ; sinon, les découper porte le total à onze ou réduit leur contenu.

**Point à mi-budget** : à la fusion de la quatrième branche (Dette-2), avant la calibration : la tranche aura été montrée, et c'est par les calages et les verdicts rejugés que le J3 s'était allongé.

**Tri des critères**

| Bloque le jalon | Suivi plus tard, par son issue |
|---|---|
| critères du J4 (§ 6) pour chaque levier **ouvert** : signe attendu, délai, distribution ; démonstration ; avis de `jeu` ; revue d'`app-review` | #80, qui ne bloque que le levier de cible ; relance « gratuite » (fiche T2, critère 7 ; #37) |
| acquis du J3 après chaque changement : test zéro, identités, stabilité, retour à l'équilibre, concordance, coût | #272 : rejugé (M43), sans bloquer s'il reste « non tenu » ; #273 |
| équilibre entre leviers (#56), avant les leviers budgétaires | #165, #333, #47, #48, #266, #245 |
| arrêt nommé de #321 ; #148 et #223 tranchées ; coût de désinflation sous 2,92 après le rang 6 (M37) | #264, #238, #177, #291, #324, #332, reste de #325 |

### Autres rattachements

- **À trancher par le mainteneur au cadrage** : questions de calendrier du § 4, points ouverts ; fenêtre de jugement du critère « sans réactivation » après une dépense doublée, qui n'en a pas alors que la réactivation observée survient au tour 124 (`jeu`) ; joindre ou non la ligne 17 de I1, boucle investissement–demande, aux mesures sur le moteur de #272 (`macro`).
- **Ligne « refus typés hors du sentier »** (P316) : #194, #197, #199, #201, #202 et Q-a ; #227, option (i) ; #120 avec #283 (M46).
- **Au plus tard avec les restitutions du J4** (#70, #79, #81, #82) : #335.
- **Au passage** : #177 (P633), #291 (P637), #324 (paquet de partie), #332. **Scénarios appariés** : #269 (P564) avec #56 et #89 ; #273 (P575, P580).

Issues à rédiger plus tard : aucune au 29/12/2026. Créations antérieures : historique, parties S, R, Q, P, O, N et M.

## 3. Issues hors plan

*Relevé du 29/12/2026* : **68 issues ouvertes** (`gh api "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100"`, hors PR), après la fusion de la PR #336 : les 69 du relevé précédent moins #317, fermée. Chacune a sa ligne ci-dessous. Relevés antérieurs et lignes des issues fermées : historique, partie S, § 3, puis parties R, Q, P et O.

| Issue | Objet | Branche prévue | Remarque |
|---|---|---|---|
| #10 | Registre d'exemptions de la concordance | hors plan | aucune exemption prévue |
| #37 | Aucun levier d'offre au socle | J4, au plus tard J7 | M26, M28 ; doit fournir le coût d'une relance, « gratuite » après la partie (M53, D6) ; « Capital » lui est laissée |
| #46, #47, #48 | Okun ; prix administrés ; levier de répartition | J4 (#47 puis J7) | #46 avec #246 ; **#46 en tête du J4** (M43) ; #48 : levier envisagé sur la marge normale plutôt que sur la norme salariale (fiche « prix », § 9) |
| #52, #53, #63, #70, #79 | Restitutions et scénarios O2, O3 | J4 | #70 et #79 complétées par `jeu` le 28/12/2026 (m-34, P679) ; #335 au plus tard avec elles |
| #54, #56 | Aller-retour de π\* ; signe net d'une hausse de taux | J4, sans `Closes` | conditions d'ouverture tenues dans les deux issues, relues au cadrage du J4 (P672) ; **#54 : levier de cible en fin de J4, sous conditions (P694)** ; #155 (P180) ; **commentaire de `jeu` du 19/12/2026** (critères d'ouverture (a) à (c), P567), à instruire avec #263 ; critère 16 amendé (P697, P699) ; #56 ↔ #267 (l. 2147) ; #56 avec #269 ; #56 : critère d'équilibre entre leviers (M40), après #337 |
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
| #164 | δ et consommation de capital fixe ; ce que recouvre le « dividende » des entreprises | **avant les scénarios du J4** (M41) ; place à confirmer (§ 4) | née de #92 ; `macro` |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de #130 |
| #177 | Concordance : balise d'un label dans le module de son radical | J4, première branche qui ajoute des équations `eq:observation-…` (P633) | le risque décrit y devient réel ; question du mainteneur avant (balises de `moteur/` qui calculeraient des identités `noyau`) |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #227 (P418) |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017) | J5 ou J7 (P394) | `etat/` |
| #223 | Bloc 8 : taux directeur négatif durable ; plancher (P181) | **rang 3 du J4, avant #338** (P398, amendée par P689) | ↔ #88 (point 2), #81, #248 ; mesures à λ_e = 2,5 versées le 25/12/2026 |
| #224 | Bloc 9 : priorité de caisse effective | avant J6 (P399) | `macro` pilote ; restitution par #82 ; ordre effectif écrit dans la spécification par #305 (M44) |
| #227 | Identité cumulée jugée sur son incrément : valeur nette « par les flux » fausse à l'état initial | J4, « refus typés », option (i) (M46) | `macro` ; refus nommé à la construction par les scénarios |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer | hors plan : relecture intégrale avant le J4 (P452) | créée contre la recommandation d'`architect` |
| #242 | Restitution de la règle de taux | J4, avec #54, #135 | `app-review`, `jeu` ; taux réel rapporté à la cible (M42) ; rebond à annoncer au joueur (P696) |
| #245 | BC3 : ancrage des anticipations distinct du gain d'apprentissage | hors plan ; fiche comparative sur décision du mainteneur (rouvrirait M32) | avec #263 ; mesures versées (M41) |
| #246 | Coefficient d'Okun du modèle | J4, avec #46 | `macro` ; en tête du J4 (M43) |
| #247 | ti → 0 quand l'inflation se désancre de π\* | J4, avec #143 ; instruction de `macro` avant | marque maintenue (P526) ; avec #263 : critère A8 de la fiche T3, qui décide de son sort (§ 2.7) |
| #248 | C219 (v) : identité au bit de M36 rompue à π\* = 0 sous −5 % | avec #223 (rang 3) | défaut masqué à λ_e = 2,5 (P525) |
| #251 | Test zéro, B19 : égalités à 10⁻¹² rompues à échelle effondrée | avant les scénarios du J4 (P498) | ADR 0017 |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **ligne 22, avec #337** (M42, P692), fiche T3 ; `macro` pilote, `monnaie`, `jeu` | avec #247, #245 et #54 ; une correction rouvrirait M27, M28 et M30, et M32 si la règle de taux change aussi (P695) ; #263 → #266 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que le mainteneur joint les textes à une session, hors du dépôt | P532, P654 ; serveur de NBER inaccessible (HTTP 403 le 24/12/2026) ; réserve « citations non relues » maintenue ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) ; **au J4 après le calage de λ_v et λ_IN (#318)** (M43) ; y joindre les trois critères de stabilité non mesurés sur le moteur (M48) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #283 | Table du cadre : domaines non vérifiés à la construction d'un `Cadre` varié | **J4, « refus typés », avec #120** | née de P616 ; même objet que #120 ; aucune valeur du dépôt ne l'atteint ; deux lectures de la spécification, à trancher alors par le mainteneur |
| #291 | Tests et outils : appels en valeur par défaut d'argument (B008), sept cas | J4, au passage (P637) | priorité faible ; aucun défaut constaté |
| #295 | CI : l'installation de TeX Live se fige jusqu'à la limite de 20 min | **hors plan** (P650) | `enhancement`, `needs-triage` ; cause non établie ; résultats inchangés ; candidate au correctif rapide si elle ne touche que `repo:` |
| #337 | Trancher « Taux » (richesse visée sensible au taux) | **ligne 22, avec #263** (P692), fiche T3 ; rang 1 du J4 (P689) | `macro` pilote, `monnaie`, `jeu` ; critères validés (P696, P697) ; M27 (d), M34 et C14, ou M28, si une pièce est retenue |
| #338 | Coder Dette-2 (rappel de dette dans l'impôt des ménages) | **rang 4 du J4** (M53, P689) | `coder`, `audit`, `docwriter`, `macro` ; critères à valider avant le code ; visa ; forme de b̄(π\*) à fixer d'abord par `architect` |
| #318 | Calibration restante : dix-sept paramètres sans source | **après la première tranche, avant #322** (P693, amendant M41) | change des résultats : visa ; → #272, #322 et λ_e |
| #321 | Arrêt nommé à la sortie du domaine garanti de l'investissement | avant les leviers budgétaires du J4 (M40) | avis de `jeu` d'abord ; avec #143, #247 |
| #322 | Instruire ensemble a_π et a_I | **rang 5 du J4**, après #338 (M41, amendée par P689) | `monnaie` pilote, `jeu` ; critères écrits avant l'essai ; λ_e recalé ensuite, une seule fois (P688) |
| #323, #324 | Assemblage dans `src/` et durée de vie des leviers ; paquet de partie | en tête du J4 ; J4 (M49) | ADR d'`architect` ; ↔ #222 |
| #333 | Marge de caisse sous choc ; propension totale | J4 (P662) | `macro` |
| #325, #332 | Défauts mineurs différés, première et seconde séance | neuf points de #325 **faits** (PR #334), sans fermeture (P661) ; le reste au fil de l'eau (M52) | #325 porte la mesure du coût d'une désinflation selon sa taille, avant #54 ; certains points demandent un visa |
| #335 | Lier au script d'état stationnaire les niveaux normaux publiés dans les restitutions (ménages, investissement) | au plus tard avec les restitutions du J4 | née de #319 (P681) ; `coder`, `audit` ; aucun résultat changé ; ↔ #70, #79, #81, #82 |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 29/12/2026** (états précédents : `git show 3646650:docs/feuille-de-route.md` et `git show 60cd01d:docs/feuille-de-route.md`, § 3 ; historique, parties S et R) :
- **levées** : #317 → cadrage de la version 2 (M53) ; #318 → première tranche du J4 (P693) ;
- **ajoutées** (P689) : #337 → première tranche du J4 (#56) ; #148, #223 et source de ζ → #338 → #322 → λ_e → leviers budgétaires → levier de cible ; #337 → #322 ;
- **ajoutées** (P692, P693) : #263 ↔ #337, décidées ensemble après les essais croisés de la ligne 22 (au lieu de #263 → #337) ; première tranche → #318 → #322 (a_I est dans les deux) et λ_e ; ligne 22, critère B3 → borne de la hausse saisie → première tranche ;
- **retirée** : bornes provisoires de la hausse saisie → critères de #337 (la borne est un résultat, sa règle est fixée d'avance) ;
- **transformées** : #322, #148 et #223 → leviers du J4 devient → leviers **budgétaires** et de cible, le taux directeur s'ouvrant avant ; #321, inchangée, porte sur les leviers budgétaires (M40) ;
- **maintenues** : #263 → cadrage du J4 ; #323 → interface du J4 ; #318 → #272 ; #335 → restitutions du J4 (#70, #79, #81, #82), au plus tard en même temps ; #325 (taille du choc) et #80 → levier de cible (#54) ; accès aux textes de Ball → #264 ; #283 ↔ #120 ; #88 → #269 → #89 ; #88 (point 2) ↔ #223 ; #267 ↔ #56 ; #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; #264 → M37, M38 ; les listes antérieures (historique, parties R à K) qui ne sont ni levées ni transformées.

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
| M27 | 03/10/2026 | Ménages : option C, cible de richesse (clause C26 (ii) **amendée par P697**) | `docs/blocs/menages.md` § 8 |
| M28 | 03/10/2026 | Investissement : option S-ζ, règle de financement F | `docs/blocs/investissement.md` § 8 ; motif précisé de façon prospective par P617 (21/12/2026) |
| M29 | 03/10/2026 | Contrat des phases : écritures d'état en phase 9 | ADR 0009 |
| M30 | 03/10/2026 | Cible π\*_t variable d'état ; facteur Γ^e | ADR 0010 |
| M31 | 04/10/2026 | Banque commerciale : option C | `docs/blocs/banque.md` § 8 |
| M32 | 04/10/2026 | Banque centrale et anticipations : option C ; C15 défaut connu (cible fixe au J4 **amendée par P694** ; critère 16 **par P697 et P699**) | `docs/blocs/banque_centrale.md` § 8 |
| M33 | 04/10/2026 | État et dette : option C-HS ; A8 ; M^G\* = m × paiements bruts (règle sans cible de dette **révisée par M53**, code à venir) | `docs/blocs/finances_publiques.md` § 8 |
| M34 | 17/11/2026 | Calibration du socle, table T1 ; #163 avant la démonstration J4 | `docs/blocs/calibration.md` § 7 ; PR #162 |
| M35 | 30/11/2026 | Tolérances du noyau, \|r\| ≤ ε × (S + F), révisant M22 sur son point « tolérances » (F d'une contrepartie de règlement **amendée par M45**) | ADR 0017 ; ADR 0005, 0014 et 0016 annotés ; #195, #200 |
| M36 | 30/11/2026 | Encaisse visée du Trésor (E8), forme RD, révisant M33 sur « M^G\* = m × paiements bruts » | ADR 0005, point 13, annoté ; #219, #154 ; fiche 9 § 8 |
| M37 | 02/12/2026 | Réouverture de #163 : source de λ_e = L. Ball (1994), tableau 5.3, borne 2,92 % d'une année ; critères C1 à C6 ; l'ancien verdict reste publié ; M34 inchangée | texte intégral : historique, partie Q, complément du rang 1 de la ligne 18 ; P469 à P475 ; `tab:calibration` |
| M38 | 11/12/2026 | Pic de SR_Y^Ball lu au dernier pas du plateau (lecture C) ; **λ_e porté de 2,7 à 2,5 par an** ; confirmée le 12/12/2026 sous raison corrigée (P533, P534) | texte intégral, avec son annotation : historique, partie Q, complément du rang 1 de la ligne 18 ; #244, #257 à #259 |
| M39 | 23/12/2026 | **Le projet procède par versions** (ADR 0020). (1) « Où s'arrête la première version du projet ? » : « **Au socle, J3 (Recommandé)** » ; version 1 = J0 à J3, économie fermée à un pays. (2) « Si la version 1 est le socle, quand faire sa revue ? » : « **Après les deux (Recommandé)** », c'est-à-dire après les lignes 18 et 18 bis ; la revue de version 1 tient lieu des revues de fond de `macro` et de `monnaie`, et J3 est prononcé à sa clôture. (3) « Faut-il fixer dès maintenant les versions suivantes ? » : « **Non, suite indicative (Recommandé)** » ; simulateur (J4), puis une version par jalon, à confirmer à chaque clôture. | Questionnaire de séance du 23/12/2026, rapporté par la session, sur l'avis d'`architect-approfondi` sous Fable ; § 9, § 2 (ligne 19), § 6 |
| M40 | 24/12/2026 | **Leviers budgétaires.** CV-1, « Déclarer et réinstruire (Recommandé) » : M33 maintenue dans la version 1 ; la plage qui admet un état d'arrivée et l'ampleur mesurée sont publiées par un outil et tenues par un test ; avant le cadrage de la version 2, comparer un impôt qui réagit à la dette, une consommation sensible au taux et un capital utile à la production. CV-17, « Arrêt avant les leviers (Recommandé) » : refus typé à la sortie du domaine garanti de l'investissement, choix budgétaires compris, avant d'ouvrir ces leviers. CV-20, « Critère au cadrage du J4 (Recommandé) » : poids du taux directeur face au budget jugé sur un critère écrit avant l'essai. *Cas.* | #299, #317 ; #321 ; #56 ; fiche 9 § 8 annotée |
| M41 | 24 et 25/12/2026 | **Calibration.** CV-2, « Écrire le report (Recommandé) » : J3 prononcé en disant que dix-sept paramètres restent sans source ; calage avant les premiers scénarios du J4. CV-18, « Instruire d'abord (Recommandé) » : dividende des entreprises, calibration maintenue. CV-19, « Corriger, puis instruire (Recommandé) » : a_π et a_I maintenus, instruits ensemble avant les leviers. CV-21, « Garder et corriger (Recommandé) » : λ_e = 2,5 maintenu (M38). CV-50 (25/12), « Corriger la phrase (Recommandé) » : le coût d'une désinflation dépend un peu de sa taille ; λ_e confirmé. *Cas.* | #300, #318 ; #164 ; #307, #322 ; #245 ; #330, #325 ; CV-19 amendée par P689, CV-2 par P693 |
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

### Décisions P660 à P687 (lignes 20 et 21), du 25 au 29/12/2026

Texte et citations : `git show 3c68108:docs/feuille-de-route.md`, § 4 ; ce que chacune vaut : `docs/regles.md`. Celles qui servent encore ici : P661 (#325 reste ouverte), P663 (branche à supprimer), P672 (conditions d'ouverture tenues dans #54 et #56), P683 (critères fermés avant mesure).

### Décisions P688 à P691 (ligne 21, suites de la mesure), 29/12/2026

Texte et citations : `git show 307e24c:docs/feuille-de-route.md`, § 4. Quatre **cas** (#317) : P688, λ_e recalé une seule fois, après #322, la borne de 2,92 étant publiée « non tenue » d'ici là ; P689, ordre des travaux du J4 (§ 2) ; P690, règle de #243 inchangée ; P691, création de #337 et #338.

### Décisions P692 à P694 (ouverture de la ligne 22), 29/12/2026

Source : outil de questions de la session, réponses rapportées par elle, citées par leur libellé. Trois **cas**.
- **P692** (#263, #337) : question « La PR #336 est fusionnée, #317 est fermée, et aucune branche de travail n'est ouverte. Où mener la suite : point d'étape, cadrage de la version 2 (simulateur) et premier travail, #337 (« Taux » : donner au taux directeur un poids lisible sur l'économie) ? » ; réponse « **Une branche, #263 et #337 (Recommandé)** » : « Je crée claude/taux-et-anticipations depuis main, avec sa PR en brouillon. Contenu : point d'étape, plan de la version 2, puis fiches et mesures de #263 et #337 jusqu'à ta décision. Le moteur ne change pas ; le code viendrait après ta décision. #263 (qui lit la cible d'inflation, qui lit l'inflation anticipée) est jointe car M42 la veut avant le cadrage du J4 et « Taux » en dépend. » Écartées : cadrage seul d'abord ; #337 seule. Tranche aussi le point « #263 avant ou avec #337 » : dans la même branche. **Non décidé** : le code éventuel, dans cette branche ou la suivante.
- **P693** (#318), **amendant M41** (CV-2, « avant les premiers scénarios du J4 ») : place des dix-sept paramètres sans source ; réponse « **Après la première tranche (Recommandé)** » : « Après la tranche, mais avant #322 (réglages de la règle de taux). Les réglages de la tranche sont déjà déclarés provisoires et son scénario sera rejoué ; λ_e n'est recalé qu'une fois. Avis d'architect. Amende M41 sur ce point. » Écartée : avant la première tranche.
- **P694** (#54), **amendant M32** (cible fixe « au socle et au J4 ») : ouverture du levier de cible pendant le J4 ; réponse « **En fin de J4, sous conditions (Recommandé)** » : « Ouvert en dernier, seulement si les conditions de M32 sont tenues (essai d'aller-retour de la cible, #54, et les deux critères de jeu). Sinon il est reporté sans bloquer le jalon. Avis de monnaie. Amende M32. » Écartée : pas pendant le J4. Les autres conditions portées par #54 (condition (c), adoptée le 14/11/2026 ; domaine monotone) ne sont pas citées par la réponse, ni levées par elle (P672).

### Décisions P695 à P699 (critères de la ligne 22), 29/12/2026

Source : outil de questions de la session, texte exact rapporté par elle. Trois **cas** et deux **règles** (P697 et P699, contrat technique).
- **P695** (#263), *cas* : question « Peut-on essayer aussi une banque centrale qui réagit autrement ? Aujourd'hui, quand le joueur vise une inflation plus basse, la banque centrale commence par BAISSER son taux d'un demi-point, ce qui relance l'économie. Changer seulement l'inflation à laquelle croient les ménages et les entreprises (#263) ne corrigerait sans doute pas ce premier geste. » ; réponse « **Oui, sans engagement (Recommandé)** » : « Un essai de plus. M32 (règle de la banque centrale) ne serait rouverte que si tu retiens cette option. Un essai témoin dira si un réglage plus fort de la règle actuelle suffirait. Coût prévu, calculé à la main : l'impôt bondirait d'environ 0,5 point de PIB le premier mois, contre 0,2 aujourd'hui. » Écartée : « Non, garder la règle actuelle ». Options EM-R et témoin de la fiche T3.
- **P696** (#337), *cas* : question « Que demander quand le joueur annule une hausse de taux ? L'inflation peut alors rebondir. Une solution déjà mesurée pour renforcer le taux directeur (#337) rebondit de 83 % de l'effet obtenu si l'on annule d'un coup, et d'environ 30 % si l'on procède par étapes. Les experts sont en désaccord. » ; réponse « **Au plus la moitié par étapes (Recommandé)** » : « Exigence : rebond d'au plus la moitié de l'effet si l'on procède par étapes, et inférieur à l'effet si l'on annule d'un coup, avec un avertissement au joueur. Position de jeu et de macro. La solution déjà mesurée passerait. » Écartées : « Au plus la moitié dans les deux cas » ; « Seulement publier le rebond » (position de monnaie). Critère B7 de la fiche T3.
- **P697** (#263, #337, #54), *règle*, **amendant le critère 16 de la fiche 8 (M32) et la clause C26 (ii) (M27)** : question « Valides-tu la liste des critères (docs/blocs/taux_et_anticipations.md, § 2) ? L'essentiel : changer la cible n'agit pas à contresens ; l'économie reste stable ; une hausse de taux fait baisser la consommation et pèse au moins la moitié d'une dépense équivalente ; aucun arrêt du moteur en usage normal ; une baisse d'inflation reste réglable. Le statu quo reste éligible, défauts déclarés. Certains seuils ont été écrits en connaissant déjà des résultats : la fiche dit lesquels. » ; réponse « **Valider la liste (Recommandé)** » : « Avec tes réponses aux deux autres questions. La liste est ensuite fermée : aucun seuil ne bouge après les mesures. Elle précise aussi deux règles anciennes : un gain trop petit pour être affiché, sauf coût visible, ne compte plus comme une relance gratuite (critère 16) ; la stabilité se juge sur le moteur tel qu'il est (C26). Dix configurations mesurées, douze au plus. » Écartée : « Je veux la relire d'abord ». Texte validé, qui fait foi : la fiche à `eea7166` ; les deux amendements y sont au § 2.6.
- **P698** (#263, #337), *cas* : question « Une règle de comptage manque dans la fiche validée, et il vaut mieux la fixer avant de voir les résultats. Pour choisir la solution à essayer jusqu'au bout, on compte les exigences manquées. Or trois exigences (stabilité, coût d'une baisse d'inflation, comptes) figurent dans les deux listes, #263 et #337. Un même défaut compte-t-il une ou deux fois ? Aucun critère ni seuil ne change. » ; réponse « **Une seule fois (Recommandé)** » : « Proposition de macro : un même défaut ne pèse pas double. Cela ne joue que si aucune solution ne tient toutes les exigences. » Écartée : « Deux fois ». Fiche T3, § 2.7, tri, point 4.
- **P699** (#54), *règle*, **précisant P697** sur le critère 16 : question « Je corrige aussi une phrase de ma question précédente. J'avais écrit : « un gain trop petit pour être affiché, sauf coût visible, ne compte plus comme une relance gratuite ». La fiche dit autre chose : quand le joueur relève puis ramène la cible, un gain invisible (moins de 0,1 % de production sur deux ans) n'est plus traité comme un abus si, en répétant la manœuvre pendant dix ans, le gain reste invisible OU se paie d'un coût visible. Confirmes-tu le texte de la fiche ? » ; réponse « **Oui, le texte de la fiche (Recommandé)** » : « Texte de jeu, déjà dans la fiche validée. Le verdict strict reste publié à côté. » Écartée : « Non, garder la règle d'origine ». Fiche T3, § 2.6.

**Points ouverts au 29/12/2026**, à trancher par le mainteneur sauf mention :
- **ligne 22**, au rang 5, après les essais croisés : lecture de l'inflation (#263) ; poids du taux (#337) ; place du code (P692) ;
- **cadrage de la version 2** (§ 2), proposé : nombre de branches, tri des critères, point à mi-budget ;
- **calendrier, au cadrage** : quatre clauses que ni P689 ni P693 ne citent : #155, durée d'une partie, « avant le J4 » (P180) ; #251 « avant les scénarios du J4 » (P498) ; #164, même échéance (M41, CV-18) ; #46, fiche « en tête du J4 » (M43). Avis d'`architect` : #155 avant la première tranche, dont elle fixe la fenêtre ; les trois autres après elle, #164 avec #318 ;
- **à confirmer** : dans `c61fdf1`, valeur jointe après la réponse P680, rapport de la masse salariale à la production marginale (condition C52), 0,8 → 0,625 (marge de 0,25, puis de 0,60, M34) ; et lecture du registre, « P668, seule exception à P667 » (handoff `96dace6`, § 3) ;
- **actions du mainteneur** : supprimer la branche distante `claude/bold-maxwell-ptoa7q`, présente le 29/12/2026 (P663) ; vérifier la liste de contournement du ruleset (#14), que l'API ne montre pas ;
- #283 : deux lectures de la spécification, à trancher au J4 ;
- versions (M39) : avant la fin de J6, source des volumes 1 et 2 du cours (J8), rangés dans `archive/`, que M6 supprime ;
- *pour mémoire, sans décision attendue* : AMD EPYC 7763 proche du seuil du noyau seul, 0,4881 ms pour 0,5 le 25/12/2026 (exécution 51765132287), un dépassement étant publié sans blocage ni relance (M47, P631) ; réserves laissées en l'état sur avis de `macro` (historique, partie O), dont la notation de G_r, (1 + g)^{1/n_a}, et trois libellés d'`outils/` ; « 2,63 % au tour 2 401 », reporté (#273).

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

Lignes antérieures du présent tableau : PR #298 (revue de version 1, `60cd01d`, 25/12/2026), `git show 3c68108:docs/feuille-de-route.md`, § 7 ; PR #294, `git show 60cd01d:docs/feuille-de-route.md`, § 7 ; PR #232 à #290 et paragraphes d'introduction des renvois : historique, partie S, § 7, puis parties R, Q, P, O, N, M, L, K et J, § 7 de leurs compléments, et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/documentation-registre-des-regles` | #334 | aucun (ligne 20) | **28/12/2026, 20:38:54 UTC, commit de fusion `b653f88`** (parents `60cd01d`, `96dace6`) | Fermées : #319 et #320, et elles seules (20:38:55 et 20:38:56 UTC) ; #325 reste ouverte (neuf points faits, P661) ; #335 créée (P681). 35 commits hors fusion (6 `code:`, 4 `tests:`, 23 `docs:`, 2 `claude:` ; `git log --no-merges 60cd01d..96dace6`). Aucun résultat du moteur ne change ; valeurs publiées périmées corrigées (`c61fdf1`, P680 ; tableau dans la PR). Décisions P660, P661 et P664 à P681. Fable : 0 sur 3. CI verte sur `96dace6` (exécution 52379597647). Handoff de fin : `96dace6`. |
| `claude/fermeture-budgetaire` | #336 | aucun (ligne 21) | **29/12/2026, 13:20:46 UTC, commit de fusion `3c68108`** (parents `b653f88`, `6de604d`) | Fermée : #317, et elle seule (13:20:47 UTC) ; #337 et #338 créées (P691). 18 commits hors fusion (2 `code:`, 2 `tests:`, 14 `docs:` ; `git log --no-merges b653f88..6de604d`). Aucun résultat du moteur ne change ; Dette-2 décidée par dérogation, non codée (M53). 4 460 lignes ajoutées dans `outils/` et `tests/`. Décisions P682 à P691. Fable : 0 sur 3. CI verte sur `main` à `3c68108` (exécution 52529480671). Handoff de fin : `6de604d`. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). **Aucune depuis la fusion de la PR #336** ; consultations des lignes 19 à 21 : corps des PR #298, #334 et #336. Ligne du 23/12/2026 après la fusion de la PR #290 : historique, partie S, § 8 ; lignes antérieures : parties R, Q, P, O, N, M, L, K et « Lecture des renvois ».

Compteur Fable à la fusion : lignes 19 (hors relecture de fond, P658), 20 et 21, **0 sur 3** chacune ; ligne 22, à son ouverture : **0 sur 3**.

## 9. Versions

Le projet procède par versions (M39, 23/12/2026 ; ADR 0020). **Aucune version n'est en cours** : la version 1 est close ; le cadrage de la version 2 est **proposé** au § 2, à valider par le mainteneur au rang 5 de la ligne 22. Suite indicative, à confirmer à chaque clôture : version 2, simulateur (J4) ; puis une version par jalon. Un jalon qui termine une version est prononcé à la clôture de sa revue de version, qui tient lieu de sa revue de fond.

| Version | Contenu exploitable | Branches (PR) | SHA de départ | État |
|---|---|---|---|---|
| 1, « socle » (spécification 3.0-socle) | Économie fermée à un pays, pour le mainteneur, les experts et les lecteurs de la spécification : cadre et huit blocs spécifiés et exécutés, état initial résolu, test zéro et critères de J3 jugés, outils de mesure, premières références. Sans levier ni restitution au joueur. | J0 à J3 : PR #7 à #294, soit 51 fusions dans `fdb3fd4..eec04fd` ; revue : ligne 19, PR #298 | `fdb3fd4` | `close (PR #298, 60cd01d)`, le 25/12/2026 |

SHA de départ de la version 2 : `60cd01d` (lignes 20 à 22 comprises).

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

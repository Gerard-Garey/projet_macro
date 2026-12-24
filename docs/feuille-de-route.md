# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76, plafond de 60 ko) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à R et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 24/12/2026, rang 9 de la ligne 18 bis (`architect`, branche à `3a4f661`) : campagne faite, verdicts de G1, de H1 et de #179, premières références, critères de J3 en vigueur, **P647 à P652** (§ 4). `main` = `8941bd3` (§ 7). Précédente : avant la campagne, texte à `08817b6`. Extraits sortis : historique, partie R et son complément du 24/12/2026 ; antérieurs : parties Q à A.

## 1. Branche de travail en cours

**Ligne 18 bis, J3-g2b2 « budget et références »** : `claude/j3-g2b2-budget-references`, créée le 23/12/2026 par la session depuis `main` = `8941bd3` (fusion de la PR #290) ; PR brouillon **#294**. Plan : point d'étape d'`architect-approfondi` du 23/12/2026, approuvé par le mainteneur (**P639 à P642**). Dernière branche de la version 1 (M39). Ligne 18, fusionnée : § 7 ; sa fiche à la fusion : historique, partie R.

**But** : rendre le verdict du budget (critère G1), figer les premières références de non-régression (critère H1), contrôler en CI l'identité de la sortie du script d'état stationnaire et les mots-clés de fermeture, donner son statut au tableau des critères de J3. Aucune trajectoire du moteur ne change.

**Périmètre**, fermé, cinq issues ; dans le corps de la PR, une ligne `Closes` par issue :
- **#292** (critère G1, budget du socle complet) ;
- **#293** (critère H1, références et `outils/regenerer_references.py`) ;
- **#179** (sortie du script d'état stationnaire, identité à l'octet) ;
- **#216** (point 2, script de CI) ;
- **#254** (statut de l'encadré des critères de J3).

**Hors périmètre** : `src/` ; tout seuil de `tab:criteres-j3` ; les autres encadrés « proposée » de la spécification, dont celui de `tab:etat-stationnaire` ; #251, #266, #272, #80 ; #264 (hors branche) ; la durée du job « Tests » ; le prononcé de J3 (M39).

**Experts** : `macro` (pilote de #292, #293, #254) ; `monnaie` (grandeurs nulles ou presque des blocs 7 et 8 dans #293) ; `jeu` et `app-review` : non déclenchés ; désaccord : le mainteneur tranche.

| Rang | Issue | Travail | Agent, fiche | Circuit ; domaine | Point d'arrêt |
|---|---|---|---|---|---|
| 0 | — | Point d'étape, P639 à P642, partie R de l'historique, annotation de l'ADR 0019, `CONTEXT.md` ; #292 et #293 créées ; PR brouillon | `architect-approfondi` ; session (issues, commits) | — ; `docs:` | aucun |
| 1 | #292, #293, #179 | Critères précisés avant l'essai : banc et chronométrage de G1 ; liste des grandeurs de H1 et règle des valeurs nulles ; règle de la campagne | `macro-approfondi` ; `monnaie` | texte dans la PR, aucun commit | désaccord ; **approbation du mainteneur** sur la règle des valeurs nulles |
| 2 | #216 | Script d'`outils/` et ses tests ; étape de CI sur les PR, dans « Contrôles du dépôt » | `coder` → `audit` | 3 ; `code:`, `tests:`, `repo:` | un message légitime déjà poussé est refusé |
| 3 | #292 | Test du seuil de CI (4,3333 ms) à la place du test sauté ; `releve_cout_ci.py` lit aussi le socle complet | `coder` → `audit` ; `macro` | 3 ; `code:`, `tests:` | besoin de toucher `src/` |
| 4 | #293, #179 | `outils/regenerer_references.py` (calcul, écriture, comparaison) et ses tests ; étape de CI, au lancement manuel seulement, qui publie au journal les valeurs candidates et l'empreinte du script | `coder` → `audit` ; `macro` | 3 ; `code:`, `tests:`, `repo:` | besoin de toucher `src/` ; plus de 20 s de tests ajoutées |
| 5 | #292, #293, #179 | **Campagne unique** : dix lancements manuels de la CI au même commit | session | — | voir « Campagne » ci-dessous |
| 6 | #292, #293, #179 | Verdicts et premières références **au visa du mainteneur** ; puis références et tests de comparaison ; puis empreintes des bancs à jour | session (références) ; `coder` → `audit` ; `macro-approfondi` (verdicts) | 2 ; `tests:`, `code:` | **visa** ; critère non tenu |
| 7 | toutes | Un seul passage : verdicts, contrôle de #179, phrase de P641 (surface : historique, partie R), encadré de #254, journal, README | `docwriter` ; `macro` (visa), `monnaie` (relecture de #293) | règle 9 ; `docs:`, un commit par issue | label d'équation nouveau |
| 8 | toutes | Revue finale complète (règle 10), puis `/code-review` | `audit` | — | corrections revues sur leur diff |
| 9 | — | Consignation, annotation de l'ADR 0003 (tolérance, marge, plateforme) ; handoff en dernier commit ; `controle_handoff.sh` ; CI ; sortie du brouillon ; fusion | `architect` ; session ; mainteneur | `docs:` | — |

**Ordre** : #216 d'abord, indépendant, son contrôle protège les messages suivants ; les instruments avant la campagne, qui sert trois mesures d'un coup ; les références après elle, dont elles proviennent ; #254 en dernier, quand toutes les lignes sont jugées.

**Campagne** (P640, P645, P646), faite le 23/12/2026 : dix exécutions `workflow_dispatch` au commit `08817b6`, aucune remplacée ; deux, notées « cancelled » pour la seule installation de TeX Live (#295), avaient publié leurs mesures et comptent. Mesures par exécution : PR #294, « Campagne de dix exécutions », et spécification, `tab:verdict-g1`. Règle et consignes, appliquées sans écart : historique, partie R, complément du 24/12/2026. Résultats :
- **G1** (P647) : au plus 0,4695 ms par pas mensuel, soit 0,7512 ms avec la marge, pour 4,3333 ms permis : **tenu, avec constat** (rapport maximum / minimum de 1,65, au-delà de 1,60 ; AMD EPYC 7763, le plus lent connu, non tiré) ;
- **H1** (P647) : les 4 665 valeurs sont identiques dans les dix exécutions : **tenu** ;
- **#179** (P647) : une seule empreinte, code 0 : **favorable**, contrôle bloquant ;
- **limite** : identité établie sur une image et quatre modèles de processeur.

**Hors campagne, sans entrer dans les verdicts** : CI de la PR sur `3a4f661` (run 51539642701, 24/12/2026, AMD EPYC 7763, même image) : socle complet 0,5706 ms ; noyau seul 0,4907 ms pour 0,5 ; job « Tests » 14 min 22 s pour 15 min ; écart de H1 nul dans les trois classes ; contrôle de #179 tenu.

**Articulation de H1 et de #179** : deux contrôles. H1 demande si un résultat a changé de façon mesurable : états et moyennes, 10⁻¹⁰ relatif, sur toute machine. #179 demande si le calcul a été réordonné, même sans effet mesurable : texte affiché par le script, à l'octet, en CI seulement (ADR 0003). Règle de #179, écrite avant la mesure :
- **une seule empreinte sur les dix exécutions** : contrôle bloquant, contre un texte de référence versionné en entier ;
- **plusieurs** : aucun contrôle bloquant contre une référence versionnée ; arrêt et compte rendu. Repli recommandé : comparer, dans la même exécution, la sortie de la base de la PR et celle de sa tête.

**Mesures préparatoires et surfaces du rang 7** : historique, partie R, complément du 24/12/2026. À retenir : les empreintes des bancs dépendent du jeu d'instructions du processeur ; elles restent un outil local avant / après, sur une même machine.

**Critères d'acceptation** (écrits avant l'essai) :
1. **Commun** : quatre batteries vertes ; 3 échecs attendus unitaires et 5 d'invariants ; aucun fichier de `src/` modifié ; labels et balises d'équation inchangés ; empreintes `11481a9f…` et `966a6e45…` inchangées sur la machine de session ; au plus 20 s de tests ajoutées pour toute la branche ; tests sautés recomptés et expliqués.
2. **#216** : le script signale la phrase de `17c26c2` et aucun autre message de `c93ddd8..2c8919a` ; il refuse les neuf mots-clés, en majuscules, avec deux-points, et la forme `propriétaire/dépôt#N`, dans les messages et dans le titre de la PR ; il accepte « sans fermeture de #N ». Ce n'est pas une batterie.
3. **#292** : max_k CT_k × 1,60 ≤ 52/12 = 4,3333 ms sur les dix exécutions (m_CT = 0,60, P639) ; rapport max / min publié, constat s'il dépasse 1,60 ; en CI continue, CT ≤ 4,3333 ms, sans marge.
4. **#293** : écart relatif à la référence ≤ 10⁻¹⁰ sur les neuf autres exécutions, pour toutes les grandeurs de la liste ; plateforme, image, processeur, commit et graine dans le fichier ; une altération relative de 10⁻⁹ d'une valeur fait échouer le test. *Précisé avant l'essai (P643, P644)* : **4 665 valeurs** en trois classes, 3 675 ordinaires (relatif), 576 zéros par règle (nullité exacte), 414 écarts (10⁻¹⁰ × max(|x_réf| ; E), altération à la même échelle).
5. **#179** : règle ci-dessus appliquée telle quelle ; l'inversion `delta * K / n` → `delta / n * K`, rejouée sur copie, est détectée.
6. **#254** : l'encadré ne dit plus « proposée, non exécutée » ; il est daté, nomme les lignes non tenues, E1 (#80) et la ligne 4 de I1 (#272), et ne dit pas que J3 est passé ; aucun seuil ne change ; l'ancien texte reste lisible. *Complété le 24/12/2026* : l'encadré nomme aussi **I1-e5 (#80)**, troisième verdict non tenu, que le plan avait oublié ; l'omission est au plan, le verdict était déjà publié.

**Conditions d'arrêt** (rapport au mainteneur avant tout commit) : celles du tableau ; G1 ou H1 non tenu ; plusieurs empreintes du script ; noyau seul au-dessus de 0,5 ms (P631) ; job « Tests » au-delà de 15 min à deux mesures (P360, P391 ; pendant la campagne, P645) ; seconde reprise `coder` → `audit` sur une issue ; Fable au-delà de 3.

**Visas** : mainteneur, la règle des valeurs nulles de H1, le statut de #254, puis les verdicts de G1 et H1 et les premières références ; `macro`, critères du rang 1, instruments, diff de la spécification ; `monnaie`, relecture de #293.

**Vigilance** : l'AMD EPYC 7763 est proche de deux seuils (§ 4, points ouverts) ; mots-clés de fermeture dans le seul corps de PR.

**État** (24/12/2026, branche à `3a4f661`) :
- rangs 0 à 4 : faits ; SHA : historique, partie R, complément du 24/12/2026 ;
- rang 5, campagne : faite le 23/12/2026 (ci-dessus) ;
- **rang 6** : visas du 24/12/2026 (P647, P648) ; `9e18bac` (références de H1), `b66adc1` (texte de référence du script), `7b27bdb` (contrôle à l'octet, deux références écrites ensemble), `eaa7b5d` (empreintes des bancs à jour), `e120356` (étape de CI bloquante), `3a4f661` (tests de comparaison) ; CI verte ;
- **rang 7** : `docwriter`, visas de `macro` et de `monnaie` sous réserves, toutes reprises : #216 `8cc3d0c`, #179 `8201712`, #292 `dfaf591`, #293 `e17a2d2`, #254 `284bee3` ; `CLAUDE.md` `57e308a` ;
- rang 8, revue finale complète : à faire ;
- rang 9 : consignation faite par la présente mise à jour (ADR 0003 annoté, `CONTEXT.md`, « Pays-semaine ») ; restent le handoff, la CI, la sortie du brouillon et la fusion.

**Après la fusion, à écrire au point d'étape** (prévu, rien n'en est fait) :
1. contrôle des fermetures : #292, #293, #179, #216 et #254, et aucune autre ; #295, #296, #297, #80 et #272 restent ouvertes ;
2. § 7 : ligne de la PR #294 ; fiche de la ligne 18 bis et texte de P639 à P652 vers l'historique ; § 3 : lignes des cinq issues sorties, relevé refait ;
3. § 9 : version 1, « J0 à J3 : PR #7 à #294 », état `achevée, revue à faire` ;
4. § 2 : la ligne 18 bis sort, la ligne 19, revue de version 1, devient la branche suivante ; la session la propose, le mainteneur la commande ; version 2 non cadrée avant sa clôture (M39) ;
5. § 6 : J3 reste « en cours » ; il est prononcé à la clôture de la revue (M39) ;
6. avant d'ouvrir la revue : questions du § 4, points ouverts.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau (dont les lignes 18 et 18 bis à `8941bd3`) et paragraphes de renvoi : historique, partie R, § 2, puis parties Q, P et O, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune. J3-g2a (P326) : trois lignes fusionnées (16 ter, 16 quater, 16 quinquies). J3-g1 : deux lignes fusionnées, 17 et 17 bis (P624). J3-g2b : deux lignes, 18, fusionnée, et 18 bis, en cours (P633).

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 18 bis | J3-g2b2 « budget et références », `claude/j3-g2b2-budget-references`, **en cours depuis le 23/12/2026** (§ 1 ; P639 à P652) | #292 (G1), #293 (H1), #179, #216 (point 2), #254 (chacune `Closes`) | G1, H1 et #179 jugés, premières références écrites, critères de J3 en vigueur ; restent la revue finale et la fusion. **Dernière branche de la version 1** (M39). Pas de revue de fond séparée : la revue de version 1 en tient lieu. |
| 19 | Revue de version 1 « socle », `claude/revue-version-1` (M39 ; ADR 0020) | corrections retenues en séance | Après la ligne 18 bis, sur commande du mainteneur (`docs/agents/revue-de-version.md`) ; #264 avant elle. Tient lieu des revues de fond de `macro` et de `monnaie` ; **J3 prononcé à sa clôture**. |

**Version 2, simulateur (J4), indicative** : rien n'est cadré avant la clôture de la version 1 (M39, § 9). **J4, ligne « refus typés hors du sentier »** (P316), indicative : #194, #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418) ; #120 avec #283. **J4, première branche qui ajoute des équations `eq:observation-…`** : #177 (P633), après la question du mainteneur. **J4, au passage** : #291 (P637). **J4, scénarios appariés** : #269 (partie J4 de #88, P564) avec #56 et #89 ; #273 (mémoire du taux neutre, P575, P580).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard : aucune au 24/12/2026 (#295 à #297 créées, P650 et P652). Créations antérieures : historique, parties R, Q, P, O, N et M.

## 3. Issues hors plan

*Relevé du 24/12/2026, rang 9 de la ligne 18 bis* : **67 issues ouvertes** (`gh api "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100"`, hors PR), les 64 du relevé précédent plus #295 (P650), #296 et #297 (P652) ; une seule PR ouverte, #294, en brouillon. Chaque issue ouverte a sa ligne ci-dessous. Relevés antérieurs et lignes des issues fermées ou modifiées : historique, partie R, § 3 et complément du 24/12/2026, puis parties Q, P et O. Remarques condensées ci-dessous.

| Issue | Objet | Branche prévue | Remarque |
|---|---|---|---|
| #10 | Registre d'exemptions de la concordance | hors plan | aucune exemption prévue |
| #11, #14 | Dependabot ; ruleset de `main` | mainteneur, hors branche | `ready-for-human` depuis le 30/09/2026 |
| #37 | Aucun levier d'offre au socle | J4, au plus tard J7 | M26, M28 |
| #46, #47, #48 | Okun ; prix administrés ; levier de répartition | J4 (#47 puis J7) | #46 avec #246 |
| #52, #53, #63, #70, #79 | Restitutions et scénarios O2, O3 | J4 | inchangé |
| #54, #56 | Aller-retour de π\* ; signe net d'une hausse de taux | J4, sans `Closes` | conditions (a) à (c) d'ouverture du levier de cible (M32, P99) ; #155 (P180) ; **commentaire de `jeu` du 19/12/2026** (critères d'ouverture (a) à (c), P567), à instruire avec #263 ; #56 ↔ #267 (l. 2147) ; #56 avec #269 |
| #57 | Crises de crédit sous la règle F | J6 | inchangé |
| #64 | S-ζ hors cible durable | J5 | ≠ #88 (point 4) |
| #78, #89 | Coût de la dette ; stratégie dominante | J4 (#78 puis J6) | #89 dépend de #269 (partie J4 de #88, P564) |
| #80 | Superneutralité (critère 13 de la fiche 8) | hors branche, échec attendu | voie (c) de M32 maintenue ; #241 rattachée (P515) ; #266 ↔ #80 |
| #81, #82 | Restitutions des blocs 8 et 9 | J4 | republication de #81 sous RD et (L) faite (P457) ; #82 restitue la priorité de caisse (#224) |
| #108 | Identifiants Cn et Co | J5 | P46 (a) |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295), avec #283 | option (a) de P82 maintenue |
| #135 | `tab:phases` et levier de taux au J4 | J4 | recoupe #54, #56 |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4 ; crise au J6 | lien #247 |
| #148 | B_Bk, B_CB ≥ 0 sans contrôle sous rachat net | J4, instruction de `monnaie` avant (P178) | inactif au socle |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #155 | Durée d'une partie | avant le J4 (P180) | décisions du mainteneur |
| #164 | δ et consommation de capital fixe ; dividendes dans la valeur ajoutée | hors branche (P214) | née de #92 |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de #130 |
| #177 | Concordance : balise d'un label dans le module de son radical | J4, première branche qui ajoute des équations `eq:observation-…` (P633) | le risque décrit y devient réel ; question du mainteneur avant (balises de `moteur/` qui calculeraient des identités `noyau`) |
| #179 | CI : identité à l'octet de la sortie du script d'état stationnaire | **ligne 18 bis, `Closes`** (P647) | favorable ; contrôle bloquant en place (`7b27bdb`, `e120356`) |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #226, #227 (P418) |
| #216 | Mots-clés de fermeture dans les messages de commit | **ligne 18 bis, `Closes`** (P598, P640) | faite : point 1 (PR #281, `681a9af`), point 2 (`aadf453`, `9a7dbfc`, `0f9e6d7`) ; phrase de `CLAUDE.md` `57e308a` (P651) |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017) | J5 ou J7 (P394) | `etat/` |
| #223 | Bloc 8 : taux directeur négatif durable ; plancher (P181) | avant J4 (P398) | ↔ #88 (point 2), #81, #248 |
| #224 | Bloc 9 : priorité de caisse effective | avant J6 (P399) | `macro` pilote ; restitution par #82 |
| #226, #227 | Résolveur sous E8 RD ; identité cumulée sur son incrément | instruction hors branche, puis J4, « refus typés » (P418) | #226 : `monnaie` ; #227 : `macro`, option (i) ou (ii) |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer | hors plan : relecture intégrale avant le J4 (P452) | créée contre la recommandation d'`architect` |
| #242 | Restitution de la règle de taux | J4, avec #54, #135 | `app-review`, `jeu` |
| #245 | BC3 : ancrage des anticipations distinct du gain d'apprentissage | hors plan ; fiche comparative sur décision du mainteneur (rouvrirait M32) | avec #263 |
| #246 | Coefficient d'Okun du modèle | J4, avec #46 | `macro` |
| #247 | ti → 0 quand l'inflation se désancre de π\* | J4, avec #143 ; instruction de `macro` avant | marque maintenue (P526) ; avec #263 |
| #248 | C219 (v) : identité au bit de M36 rompue à π\* = 0 sous −5 % | avant le J4, avec #223 | défaut masqué à λ_e = 2,5 (P525) |
| #251 | Test zéro, B19 : égalités à 10⁻¹² rompues à échelle effondrée | avant les scénarios du J4 (P498) | ADR 0017 |
| #254 | Spécification : statut « proposée » de l'encadré des critères J3 | **ligne 18 bis, `Closes`** (P649) | critères en vigueur, texte `284bee3` |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **hors plan** : instruction hors branche, `macro` pilote, `monnaie`, `jeu`, avec #247, #245 et #54 | une correction rouvrirait M27 et M28 ; #263 → #266 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que la source est disponible ; avant la revue de version 1 (M39) | P532 ; nber.org répond 403 le 23/12/2026 (504 les 11 et 12/12) ; question au mainteneur (§ 4, points ouverts) ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #283 | Table du cadre : domaines non vérifiés à la construction d'un `Cadre` varié | **J4, « refus typés », avec #120** | née de P616 ; même objet que #120 ; aucune valeur du dépôt ne l'atteint ; deux lectures de la spécification, à trancher alors par le mainteneur |
| #291 | Tests et outils : appels en valeur par défaut d'argument (B008), sept cas | J4, au passage (P637) | priorité faible ; aucun défaut constaté |
| #292 | Critère G1 : budget du socle complet, dix exécutions de CI | **ligne 18 bis, `Closes`** (P647) | tenu, avec constat |
| #293 | Critère H1 : premières références, `outils/regenerer_references.py` | **ligne 18 bis, `Closes`** (P647, P648) | tenu ; références écrites (`9e18bac`) |
| #295 | CI : l'installation de TeX Live se fige jusqu'à la limite de 20 min | **hors plan** (P650) | `enhancement`, `needs-triage` ; cause non établie ; résultats inchangés ; candidate au correctif rapide si elle ne touche que `repo:` |
| #296 | Spécification : titre, résumé et introduction de version périmés (État et dette exécuté depuis #132) | **hors plan** (P652) | `documentation`, `needs-triage` ; résultats inchangés |
| #297 | Coût du noyau seul : trois dépassements du seuil de 0,5 ms en CI, non publiés | **hors plan** (P652) | `needs-triage` ; 0,5022 ms (16/11/2026), 0,5010 et 0,5009 ms (27/11/2026, la dernière masquée par une relance ; trouvée par `audit` à la revue finale) ; verdict du critère du J2 à relire ; G1 non concerné |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 24/12/2026** (états précédents : historique, partie R, § 3 et complément du 24/12/2026) :
- **levées** : règle des valeurs nulles de H1 → campagne ; instruments de #292, #293 et #179 → campagne → verdicts et références → #254 (P647 à P649) ;
- **ajoutées** : aucune ; #295, #296 et #297 sont indépendantes ;
- **transformée** : #216 point 2 ↔ #179 se réduit au fichier commun `ci.yml` ;
- **maintenues** : ligne 18 bis → revue de version 1 → J3 prononcé → cadrage de J4 (M39) ; #264 → revue de version 1 ; accès aux textes de Ball → #264 ; #283 ↔ #120 ; #88 → #269 → #89 ; #88 (point 2) ↔ #223 ; #267 ↔ #56 ; #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; #264 → M37, M38 ; les listes antérieures (historique, parties Q à K) qui ne sont ni levées ni transformées.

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
| M16 | 29/09/2026 | Plateforme de référence : CI Linux, Python 3.12, `uv.lock` | ADR 0003, pt 4 |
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
| M33 | 04/10/2026 | État et dette : option C-HS ; A8 ; M^G\* = m × paiements bruts | `docs/blocs/finances_publiques.md` § 8 |
| M34 | 17/11/2026 | Calibration du socle, table T1 ; #163 avant la démonstration J4 | `docs/blocs/calibration.md` § 7 ; PR #162 |
| M35 | 30/11/2026 | Tolérances du noyau, \|r\| ≤ ε × (S + F), révisant M22 sur son point « tolérances » | ADR 0017 ; ADR 0005, 0014 et 0016 annotés ; #195, #200 |
| M36 | 30/11/2026 | Encaisse visée du Trésor (E8), forme RD, révisant M33 sur « M^G\* = m × paiements bruts » | ADR 0005, point 13, annoté ; #219, #154 ; fiche 9 § 8 |
| M37 | 02/12/2026 | Réouverture de #163 : source de λ_e = L. Ball (1994), tableau 5.3, borne 2,92 % d'une année ; critères C1 à C6 ; l'ancien verdict reste publié ; M34 inchangée | texte intégral : historique, partie Q, complément du rang 1 de la ligne 18 ; P469 à P475 ; `tab:calibration` |
| M38 | 11/12/2026 | Pic de SR_Y^Ball lu au dernier pas du plateau (lecture C) ; **λ_e porté de 2,7 à 2,5 par an** ; confirmée le 12/12/2026 sous raison corrigée (P533, P534) | texte intégral, avec son annotation : historique, partie Q, complément du rang 1 de la ligne 18 ; #244, #257 à #259 |
| M39 | 23/12/2026 | **Le projet procède par versions** (ADR 0020). (1) « Où s'arrête la première version du projet ? » : « **Au socle, J3 (Recommandé)** » ; version 1 = J0 à J3, économie fermée à un pays. (2) « Si la version 1 est le socle, quand faire sa revue ? » : « **Après les deux (Recommandé)** », c'est-à-dire après les lignes 18 et 18 bis ; la revue de version 1 tient lieu des revues de fond de `macro` et de `monnaie`, et J3 est prononcé à sa clôture. (3) « Faut-il fixer dès maintenant les versions suivantes ? » : « **Non, suite indicative (Recommandé)** » ; simulateur (J4), puis une version par jalon, à confirmer à chaque clôture. | Questionnaire de séance du 23/12/2026, rapporté par la session, sur l'avis d'`architect-approfondi` sous Fable ; § 9, § 2 (ligne 19), § 6 |

**Décisions sans numéro M et points P1 à P73, D1 à D13, G1, F2, S1, S2** : historique, partie A, § 4. Elles restent en vigueur tant qu'aucune décision ultérieure ne les remplace ; numéros rappelés par les fiches des branches jusqu'à J3-e2 : historique, partie J, complément du point d'étape après la fusion de la PR #208.

**Décisions P74 à P171** : historique, parties B à F, § 4 et compléments (texte inchangé ; plage par partie : « Lecture des renvois »), en vigueur ; anciens paragraphes de renvoi : partie G, complément du rang 1 de la calibration.

### Décisions P172 à P332 (index)

Index des décisions P172 à P322 (sous-sections « P200 et suivantes » à « P312 et suivantes » de la tête jusqu'au 28/11/2026) et texte de P323 à P332 (plan de la ligne 14 et critères du rang 1) : historique, partie J, complément du rang 9 de la ligne 14 (texte inchangé), en vigueur ; chaque paragraphe d'index y renvoie au lieu du texte.

### Décisions P333 à P354 (ligne 14, rangs 2 à 9), 28 et 29/11/2026 (index)

Texte de P333 à P354 et lectures validées sans numéro des rangs 2 à 7 : historique, partie J, complément du point d'étape après la fusion de la PR #208 (texte inchangé), en vigueur, sauf P348, remplacée par P356.

### Décisions P355 à P377 (point d'étape après la fusion de la PR #208, ligne 14 bis), 29/11/2026 (index)

Texte : P355 à P366, historique, partie J, complément du point d'étape après la fusion de la PR #218, § 4 ; P367 à P377, partie J, décisions P367 et suivantes et P373 et suivantes ; index d'une ligne par décision : complément du point d'étape après la fusion de la PR #221. En vigueur, sauf P355, modifiée par P379. Rappels : P356 (J3-f2 redécoupée en lignes 14 bis et 16 ; remplace P348) ; P359 (#211, #214 et (c) de E-8a vers la ligne 16) ; P360 (job « Tests » au-delà de 15 min : condition d'arrêt, étendue par P391) ; P361 (#114 ouverte jusqu'à la ligne 16) ; P364 (option A sur #154 et #195) ; P366 (#216 entière en J3-g2a).

### Décisions P378 à P391 (point d'étape après la fusion de la PR #218, rang 0 de la ligne 14 ter), 30/11/2026 (index)

Texte : historique, partie J, complément du rang 2 de la ligne 14 ter (copié sans modification), en vigueur ; index d'une ligne par décision : complément des rangs 3 et 4. Rappels : **P379** (ligne 14 ter avant la ligne 15, **modifie P355**) ; P380 (clause de sortie, § 1) ; P381 (#154 sur visa exprès) ; P382 (Fable 1 sur 3) ; P383 (accord de principe pour M35) ; P388 (texte de M1 à M34 sorti) ; P389 (suppression de `ccr-e5be5328-tvkv0d`) ; P390 (#131, #190 et S1 hors branche) ; P391 (condition d'arrêt de P360 étendue).

### Décisions P392 à P441 (lignes 14 ter et 15, rangs 0 à 3), 30/11/2026 (index)

Index d'une ligne par décision : historique, partie J, complément du rang 11 de la ligne 15, § 2 ; textes : P392 à P401, complément des rangs 3 et 4 de la ligne 14 ter ; P402 à P410, complément des rangs 5 à 9 ; P411 à P414, complément du point d'étape après la fusion de la PR #221 ; P415 à P427, complément du rang 1 de la ligne 15 ; P428 à P431, complément des rangs 0 bis à 3 ; P432 à P441, complément du rang 3 (tests) et du rang 9 partiel (copiés sans modification), en vigueur. Rappels : P402 (visa du rang 4 de la ligne 14 ter) ; P403 (résolveur de l'état initial, option (b)) ; P413 (borne de sommation, précise P392) ; **P415** (#131, forme (L)) ; P416 (découpage (a) de J3-f1, ligne 15 bis indicative) ; P418 (#226, #227 hors branche ; #228, #229 en J3-g1) ; P419 (classe « famille de #195 » décidée avant J3-g1) ; P421 (visa de S1) ; P422 et P423 (Q-b à Q-d) ; P424 (#190, critère avant le rang 0 de la ligne 15 bis) ; P425 (`ccr-e5be5328-tvkv0d`, action du mainteneur) ; P426 et P431 (règle d'unités) ; P427 (a_I coefficient de niveau, C11) ; P428 à P430 (critères de S1 et de #147) ; P437 (exception à la règle 9) ; P439 ({k} = 1/a_I dérivé) ; P441 (visas a priori, validés par P442).

### Décisions P442 à P449 (ligne 15, rangs 4 à 10), 01/12/2026 (index)

Texte : historique, partie J, complément du point d'étape après la fusion de la PR #232 (copié sans modification), en vigueur ; passation correspondante : complément du rang 11 de la ligne 15, § 1. Rappels : P442 (visas de P441 validés a posteriori) ; P443 (#233 créée) ; P444 (lecture (a) de #116, extension à C62 (b)) ; P445 (seuils de l'outil de S1) ; **P446** (**critère S1 (J3) tenu sur le moteur**, réserves (a) à (c)) ; P447 (borne 2,9 de la marge conjointe) ; P448 (forme du test de S1) ; P449 (réserve (c) précisée).

### Décisions P450 à P562 (lignes 15 bis à 16), du 01/12/2026 au 19/12/2026 (index)

Texte : historique, partie K, complément du 19/12/2026, § 4 (copié sans modification de la tête à `1b771c6`, avec le critère de #190, les questions et les points ouverts du 11/12/2026 au 19/12/2026), en vigueur, sous les révisions et annotations que ce texte porte (par exemple P500 et P508 ; P543 annotée ; M38 annotée par P533) ; P519 est tranchée par P564. Rappels : P455 (job « Tests » mesuré, rapport au-delà de 30 s ajoutées par rang) ; P456 (« critère S1 (J3) », « critère S2 (J3) », « critère F2 (J3) ») ; P458 (critère de #190) ; P474 (C7 « tenu, non robuste ») ; P477 (handoff en fichier, ADR 0018) ; P502 (ADR 0019) ; P509 (critère F2 (J3) tenu) ; P514 (redécoupage de la ligne 16, option A) ; P517 (mesures longues dans `outils/`, commande et SHA-256 publiés) ; P520 (placement de #252, #253, #254) ; P525 et P526 (marques de #248 et #247) ; P529 (exception P242 étendue aux littéraux d'`outils/`) ; P531 (empreinte normalisée de l'outil de S1) ; P532 (citations de Ball non relues, #264) ; P533 et P534 (λ_e = 2,5, lecture C, lecture D en sensibilité) ; P542 à P553 (S2 : lecture P1, règle de validité, choix de la racine, enveloppe « fenêtre », k = 24 sous (π\*)) ; P554 à P556 ; P557 (**critère S2 (J3) tenu à π̄ = 2 %**) ; P558 à P560 (#252, R2) ; P561 (#267 créée, #114 fermée) ; P562 (ligne 8-5 « non déterminant »).

### Décisions P563 à P582 (ligne 16 bis), 19 et 20/12/2026 (index)

Texte : historique, partie L, complément du 20/12/2026, § 4 (copié sans modification de la tête à `bef5b22`, avec les points ouverts du 19/12/2026 et du 20/12/2026), en vigueur. Rappels : P563 (φ = 0 exclu du jugement dynamique) ; P564 (#88 partagée, partie J4 dans #269) ; P565 (#267 au périmètre) ; P566, P569 (#270, #271 créées) ; P570 (condensation de la tête) ; P572 (lecture de ρ_b, ADR 0008 annoté) ; P575 (visas des rangs 3 à 5) ; P576 (#275) ; P577 (#56) ; P578 (« écart résiduel au tour 60 ») ; P579 (F9-17) ; P580 (#273) ; P581 (#274, critère d'empreinte levé pour M1 seul) ; P582 (choix du rang 7).

### Décisions P583 à P596 (ligne 16 ter), 20 et 21/12/2026 (index)

Texte : historique, partie M, complément du 21/12/2026, § 4 (copié sans modification de la tête à `09c6913`, avec les questions Q1 à Q3 de #261 tranchées par `monnaie` et les points ouverts du 21/12/2026), en vigueur. Rappels : P583 (ligne 16 ter avant J3-g1) ; P584 (périmètre de la ligne 16 ter) ; P585 (#275 en J3-g2a2) ; P586 (visa des empreintes de #274) ; P587 (règle R271 visée) ; P588 (portée de P569, #277) ; P589 (libellé d'une racine de C51 refusée, #278) ; P590 à P595 (#270 : pilotage, lectures, séquence de levée des échecs attendus) ; P596 (lecture D de #261 liée au texte) ; Q1 à Q3 de #261 (plateau de P533, contrôle du plateau sur [−12 ; −1], « au plus 0,0156 point » reformulé).

### Décisions P597 à P608 (ligne 16 quater), 21/12/2026 (index)

Texte : historique, partie N, complément du 21/12/2026, § 4 (copié sans modification de la tête à `e5cbb22`, avec les points ouverts du rang 8), en vigueur. Rappels :
- P597 : ligne 16 quater avant J3-g1 ;
- P598 : J3-g2a3 indicative ; #216, point 1 en correctif rapide et point 2 en J3-g2b ;
- P599 : instruction de #204 ;
- P600 : commentaires sur #272 et #274 ;
- P601 : R271 jointe à #277 ; #270 D1 et #261 restent ouverts ;
- P602 : #204, option A ;
- P603 : R271 étendue visée ;
- P604 : trois précisions du plan ;
- P605 : #280 ;
- P606 : texte de #275 ;
- P607 : décalage de la maquette accepté, `279626d1…` ;
- P608 : fragilité d'arrondi signalée sur #277.

### Décisions P609 à P614 (point d'étape après la fusion de la PR #279, rang 0 de la ligne 16 quinquies), 21/12/2026 (index)

Texte : historique, partie N, complément du 21/12/2026, après P618, § 4 (copié sans modification de la tête à `806a8b5`, avec les points ouverts du rang 0), en vigueur. Rappels :
- P609 : J3-g2a3 avant J3-g1, sans ligne intercalée ;
- P610 : périmètre et ordre de la ligne 16 quinquies ; visas de la règle des deux outils et des empreintes de #277 ;
- P611 : #280 instruite hors branche, republication en J3-g2b ;
- P612 : P419, classe « famille de #195 » maintenue, note datée en J3-g1 ;
- P613 : #229, option (ii) soumise à `macro-approfondi` ;
- P614 : P608 hors de #277, constat sans action.

### Décisions P615 à P619 (instructions hors branche de #229 et de #280 ; rang 1 de la ligne 16 quinquies), 21/12/2026 (index)

Texte : historique, partie N, complément du 21/12/2026, rang 7 de la ligne 16 quinquies, § 4 (copié sans modification de la tête à `71b4b4e`, avec les points ouverts après P619), en vigueur. Rappels :
- P615 : #229, option (ii-b) : 0 < ε < 1, paramètre typé et noyau, en J3-g1b ; annotation de l'ADR 0017 ;
- P616 : #283 créée ;
- P617 : M28 maintenue, motif précisé de façon prospective ; republication de #280 en J3-g2b ; **amendée par P636**, trois précisions sous P638 ;
- P618 : colonne « Publié » de la contre-épreuve requalifiée, en J3-g2b ;
- P619 : règle R277 consolidée de #277 visée (R277-0 à R277-8, critère 6 du § 1 ; texte : PR #282, section « Rang 1 ») ; empreintes republiées une seule fois au rang 5, avec visa du mainteneur (P620).

### Décisions P620 à P622 (rangs 5 et 6 de la ligne 16 quinquies), 21/12/2026 (index)

Texte : historique, partie N, complément du 21/12/2026, rang 8 de la ligne 16 quinquies, § 4 (copié sans modification de la tête à `66a41cc`, avec les points ouverts après P622), en vigueur. Rappels :
- P620 : empreintes de #277 visées, republiées par `71b4b4e` ; marge des lectures de la linéarisation corrigée (prospectif) ; ADR 0008 annoté ;
- P621 : écart d'invariance de la superneutralité republié avec #206 (`7a25e4d`) ;
- P622 : décalage de la maquette pris en compte (numéros de ligne seuls, #189).

### Décision P623 (rang 7 de la ligne 16 quinquies), 21/12/2026 (index)

Texte : historique, partie O, complément du 22/12/2026, § 4 (copié sans modification de la tête à `6a04047`, avec les points ouverts après P623), en vigueur. Rappel : #284 et #285 créées, hors périmètre de la ligne 16 quinquies.

### Décisions P624 à P629 (ligne 17), 22/12/2026 (index)

Texte : historique, partie P, complément du 22/12/2026, § 4 (copié sans modification de la tête à `5899168`, avec les points ouverts du rang 8), en vigueur. Rappels :
- P624 : J3-g1 en deux branches, J3-g1a (ligne 17) puis J3-g1b (ligne 17 bis) ;
- P625 : trois conversions publiées à l'ouverture, aucun produit ;
- P626 : contrôles d'`etat_de_cloture` tous gardés et documentés ;
- P627 : refus de i_L avancé en phase 0, accepté ;
- P628 : même acceptation pour i_D ;
- P629 : #287 créée.

### Décisions P630 à P632 (ligne 17 bis), 22/12/2026 (index)

Texte : historique, partie Q, § 4 (copié sans modification de la tête à `1ec782e`, avec les points ouverts du rang 9), en vigueur. Rappels :
- P630 : plan de J3-g1b approuvé, six issues, #288 créée et jointe ;
- P631 : seuil du noyau seul gardé (0,5 ms) ; arrêt au premier dépassement, sans relance qui l'efface ;
- P632 : mise en cache de `_flux_des_postes` écartée.

### Décisions P633 à P638 (ligne 18), 23/12/2026 (index)

Texte : historique, partie R, § 4 (copié sans modification de la tête à `8941bd3`, avec les précisions de P617 et les points ouverts du rang 9), en vigueur. Rappels :
- P633 : J3-g2b en deux lignes, 18 et 18 bis ; #177 en J4 ;
- P634 : critères de #284, #285 et #287 corrigés avant l'essai ;
- P635 : empreinte du banc « essai pur » à π\* = 10 % changée ;
- P636 : P617 amendée, aucun seuil en ν_H ;
- P637 : #291 créée ;
- P638 : contrôle permanent de l'ancienne forme des facteurs dans `tests/`.

### Décisions P639 à P642 (point d'étape après la fusion de la PR #290, rang 0 de la ligne 18 bis), 23/12/2026

Source : questionnaire de séance du 23/12/2026, rapporté par la session, sur le compte rendu d'`architect-approfondi` du même jour (questions 1 à 4).
- **P639** (critère G1) : question « Garde-t-on la marge de sécurité de 60 % (m_CT = 0,60) sur le budget de calcul ? » ; réponse « **Garder 60 % (Recommandé)** ». Prise avant la campagne, en connaissant les dix coûts de `tab:cout-noyau-processeur` : rapport de 1,93 entre machines, au-delà du 1,60 qui avait fixé la marge ; le verdict prévisible était le même dans les deux options. Critère inchangé : max_k CT_k ≤ 2,708 ms.
- **P640** : question « Approuvez-vous le plan de la ligne 18 bis, dernière branche de la version 1 ? » ; réponse « **Approuver (Recommandé)** ». Effet : § 1, dont la règle de la campagne. Celle-ci **précise P631** pour cette campagne seule : un dépassement de 0,5 ms par le noyau seul n'interrompt pas les dix exécutions ; l'arrêt et le compte rendu suivent la dernière.
- **P641** (critère H1 ; ADR 0019, point 28.2) : question sur l'inclusion, dans les références, des dix simulations parties d'un état perturbé, le critère d'octobre et l'ADR 0019 se contredisant ; réponse « **Les inclure à part (Recommandé)** ». Effet : ADR 0019 annoté, `CONTEXT.md` corrigé ; spécification au rang 7 ; critère H1 inchangé.
- **P642** : création des issues du budget et des références ; réponse « **Les créer (Recommandé)** ». Effet : #292 (G1) et #293 (H1).

### Décisions P643 à P646 (rangs 1 à 5 de la ligne 18 bis, avant la campagne), 23/12/2026 (index)

Texte : historique, partie R, complément du 24/12/2026, § 4 (copié sans modification de la tête à `3a4f661`), en vigueur. Rappels :
- P643 : valeurs nulles de H1 : zéro par règle exactement nul, écart à 10⁻¹⁰ à l'échelle de ses termes ;
- P644 : états aux pas 120 et 720 aux trois cibles, 0, 2 et 10 % ;
- P645 : job « Tests » au-delà de 15 min pendant la campagne : la série va à son terme ;
- P646 : campagne lancée dès la CI verte ; classe de π^e au pas 0 à cible nulle approuvée.

### Décisions P647 à P652 (rangs 6 et 7 de la ligne 18 bis, après la campagne), 24/12/2026

Source : outil de questions de la session, réponses rapportées par elle.
- **P647** (verdicts, une seule question) : « Validez-vous les trois verdicts de la campagne de dix exécutions ? » ; réponse « **Valider les trois (Recommandé)** ». Effet : (1) **critère G1 tenu**, avec le constat de dispersion publié (§ 1) ; (2) **critère H1 (J3) tenu** ; (3) **#179 favorable**, donc contrôle bloquant en CI. La question disait que (2) et (3) ne sont établis que sur les quatre modèles de processeur tirés.
- **P648** (premières références) : question « Autorisez-vous l'enregistrement des premières références de non-régression dans tests/references/, depuis la première exécution (51420477167), comme la règle le prévoyait ? » ; réponse « **Enregistrer (Recommandé)** ». Effet : `9e18bac`, `b66adc1`. La question précisait qu'elles figent ce que le modèle produit, sans prouver qu'il a raison.
- **P649** (#254) : question « Quel statut donner au tableau des critères du jalon J3 dans la spécification (#254) ? » ; réponse « **En vigueur maintenant (Recommandé)** ». Effet : critères en vigueur dès cette branche ; trois verdicts non tenus nommés, E1 et I1-e5 (#80), ligne 4 de I1 (#272). **J3 n'est pas prononcé** : il l'est à la clôture de la revue de version 1 (M39).
- **P650** : question « Créer l'issue « CI : l'installation de TeX Live se fige jusqu'à la limite de 20 min » ? » ; réponse « **Créer l'issue (Recommandé)** ». Effet : #295, hors plan (§ 3).
- **P651** : question sur l'ajout à `CLAUDE.md` de « La CI le contrôle sur les PR, titre compris » (#216) ; réponse « **Ajouter (Recommandé)** ». Effet : `57e308a`.
- **P652** : questions sur deux issues, page de titre périmée de la spécification et dépassements non publiés du noyau seul ; réponses « **Créer l'issue (Recommandé)** ». Effet : #296 et #297, hors plan (§ 3).

Sans numéro : la session surveille la PR #294 (réponse « Oui, surveiller »).

**Points ouverts au 24/12/2026, rang 9 de la ligne 18 bis** :
- **AMD EPYC 7763, proche de deux seuils** : le 24/12, à `3a4f661`, noyau seul 0,4907 ms pour 0,5 ; job « Tests » 14 min 22 s pour 15 min, contrôles du rang 6 compris. Plus hautes valeurs connues : noyau seul 0,5022 ms, en échec le 16/11/2026, 0,5010 et 0,5009 ms le 27/11/2026, processeur non journalisé (#297) ; 14 min 49 s à `5899168`. Un dépassement est publié, sans relance (P631) ; au-delà de 15 min à deux mesures, arrêt et compte rendu (P360, P391) ;
- **levé** : empreintes des bancs périmées ; la référence à jour est `outils/empreintes_des_bancs_48181f4.json` (`eaa7b5d`), l'ancien fichier `0ce870e` est conservé ;
- **avant la revue de version 1** :
  - D4, sans réponse : fournir, hors du dépôt public, les deux textes de L. Ball (NBER 4306, 1993 ; *Monetary Policy*, chapitre 5, 1994) que #264 doit relire ; à défaut, clore la version 1 avec la réserve publiée « citations non relues » ;
  - effort d'`app-review` : à l'appel (ADR 0020, correspondances) ou `effort: high` dans sa fiche ;
  - un défaut déjà suivi par une issue compte-t-il dans le seuil de dix ?
- versions (M39) : à la clôture de la version 1, portée de la revue à partir de la version 2 ; avant la fin de J6, source des volumes 1 et 2 du cours (J8), rangés dans `archive/`, que M6 supprime ;
- **branche distante `claude/bold-maxwell-ptoa7q`** à supprimer par le mainteneur (HTTP 403 pour la session) ; son commit `8404907` est dans `main` ;
- instruits par un expert, sans décision du mainteneur (P601) : #270, D1 ; #261, creux ex æquo ; texte entier : historique, partie M ;
- réserves laissées en l'état sur avis de `macro` (historique, partie O), dont la notation de G_r, (1 + g)^{1/n_a}, dans la spécification et trois libellés d'`outils/` : issue éventuelle, à proposer par `macro` ;
- #283 : deux lectures de la spécification, à trancher par le mainteneur au J4 ;
- reportés : « 2,63 % au tour 2 401 » (#273).

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). Un jalon qui termine une version (§ 9) est prononcé à la clôture de sa revue de version (M39). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; critère S1 (J3) tenu sur le moteur (ligne 15, PR #232, `0a80260`, P446) ; C7 calibrée, λ_e = 2,7 sous Ball (1994) (ligne 15 bis, PR #240, `21b0fe5`, M37, P474) ; critère F2 (J3) tenu (ligne 15 ter, PR #249, `338c5b0`, P509) ; **recalibration de λ_e à 2,5 par an** (M38, confirmée sous raison corrigée par P533 ; ligne 15 quater : C7 « tenu, non robuste à a_I ×2 », critère S1 (J3) et critère F2 (J3) rejugés et tenus ; PR #260, `805460d`, 12/12/2026) ; critère S2 (J3) tenu et lignes (s) de I1 jugées (ligne 16, PR #265, `1b771c6`, P557, P561) ; trajectoires republiées (#88, partie J3, #111, #214, #267 ; ligne 16 bis, PR #268, `bef5b22`, 20/12/2026) ; outils des mesures repris (#274, #271, #270, #261 ; ligne 16 ter, PR #276, `09c6913`, 21/12/2026) ; statut des instabilités 17 et 18 et suites de la maquette (#275, #192, #262, #278, #207 ; ligne 16 quater, PR #279, `e5cbb22`, 21/12/2026) ; suites du script et empreintes LAPACK (#204, #205, #206, #253, #277 ; ligne 16 quinquies, PR #282, `6a04047`, 22/12/2026) ; grandeurs d'ouverture et localité (#156, #159, #160, #161 ; ligne 17, PR #286, `5899168`, 22/12/2026) ; coût en CI, bancs et domaine de ε (#110, #228, #288, #229, #220, #250 ; ligne 17 bis, PR #289, `1ec782e`, 22/12/2026) ; maquette, script et oracles (#189, #280, #285, #287, #284 ; ligne 18, PR #290, `8941bd3`, 23/12/2026) ; budget (critère G1, tenu avec constat, #292), premières références (critère H1 (J3), tenu, #293) et critères en vigueur (#254 ; ligne 18 bis, PR #294, P647 à P649, **non fusionnée**) ; J3 est prononcé à la clôture de la revue de version 1 (ligne 19, M39) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau (PR #232 à #289 comprises) et paragraphes d'introduction des renvois : historique, partie R, § 7 (ligne de la PR #289), puis parties Q, P, O, N, M, L, K et J, § 7 de leurs compléments, et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-g2b1-maquette-oracles` | #290 | J3 (ligne 18, J3-g2b1 « maquette, script et oracles ») | **23/12/2026, 17:14:57 UTC, commit de fusion `8941bd3`** (parents `1ec782e`, `2b8535a`) | Fermées : #189, #280, #285, #287, #284, et elles seules (17:14:58 à 17:15:00 UTC). 24 commits hors fusion (5 `code:`, 9 `tests:`, 8 `docs:`, 2 `claude:` ; `git log --no-merges 1ec782e..2b8535a`). Aucun fichier de `src/` modifié ; aucun résultat final changé (P633 à P638). Fable : 1 sur 3. CI verte sur `main` à `8941bd3` (run 51391775373, 4 contrôles ; « Tests » 14 min 07 s, 17:15:08 → 17:29:15 UTC, AMD EPYC 7763 ; noyau seul 0,4909 ms par pas). Fiche à la fusion : historique, partie R. Handoff de fin : `2b8535a`. Issue née : #291 (P637), ouverte. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Lignes du 23/12/2026 après la fusion de la PR #289 : historique, partie R, § 8 ; lignes antérieures : parties Q, P, O, N, M, L, K et « Lecture des renvois ».

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 23/12/2026 | Point d'étape après la fusion de la PR #290 et plan de la ligne 18 bis / `architect-approfondi` / Opus, effort `high` / plan de branche (`routage.md` § 3) ; § 4.2 : le critère H1 et l'ADR 0019, point 28.2, se contredisent / `revue requise` ; quatre réponses du mainteneur le jour même (P639 à P642) / Fable 0. |

Compteur Fable : ligne 18 à sa fusion, **1 sur 3** (handoff `2b8535a`) ; ligne 18 bis, au rang 6 : **0 sur 3**.

## 9. Versions

Le projet procède par versions (M39, 23/12/2026 ; ADR 0020). **Seule la version en cours est cadrée** ; la suivante l'est à la clôture de celle-ci. Suite indicative, à confirmer à chaque clôture : version 2, simulateur (J4) ; puis une version par jalon. Un jalon qui termine une version est prononcé à la clôture de sa revue de version, qui tient lieu de sa revue de fond.

| Version | Contenu exploitable | Branches (PR) | SHA de départ | État |
|---|---|---|---|---|
| 1, « socle » (spécification 3.0-socle) | Économie fermée à un pays, pour le mainteneur, les experts et les lecteurs de la spécification : cadre et huit blocs spécifiés et exécutés, état initial résolu, test zéro et critères de J3 jugés, outils de mesure, premières références. Sans levier ni restitution au joueur. | J0 à J3 : PR #7 à #290, puis ligne 18 bis (§ 2) ; revue : ligne 19 | `fdb3fd4` | `en cours` |

**Prévu, non fait** : la fusion de la ligne 18 bis achève la version 1 ; le point d'étape qui la suit porte son état à `achevée, revue à faire` (§ 1, « Après la fusion »).

- **SHA de départ** : commit de fusion qui clôt la version précédente ; pour la première version, premier commit du projet, inclus. Il reste le même pour une nouvelle revue de la version.
- **État**, dans l'ordre (`en correction` seulement s'il y a un plan de correction) :
  - `en cours` ;
  - `achevée, revue à faire` : dernière branche de la version fusionnée ; la revue de version est la branche suivante (§ 2) ;
  - `en revue (PR #n)` ;
  - `en correction (revue : PR #n)` : plan de correction approuvé, ses branches au § 2, une nouvelle revue de version en dernier ; l'état revient ensuite à `achevée, revue à faire` ;
  - `revue faite (PR #n), close à la fusion` : écrit sur la branche de revue, avant sa fusion ;
  - `close (PR #n, <SHA de fusion>)` : SHA ajouté au point d'étape qui suit la fusion ; la version suivante peut être cadrée.

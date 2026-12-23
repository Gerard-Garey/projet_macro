# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76, plafond de 60 ko) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à Q et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 23/12/2026, consignation de fin de la ligne 18, rang 9 (`architect` ; branche à `81b9eac`, PR brouillon #290) : **P638**, précisions de P617, état des rangs 2 à 8 (§ 1, § 4). `main` = `1ec782e` (§ 7). Précédentes : rang 1 (M39, P636, P637), texte à `ecd425f` ; rang 0 (P633 à P635), texte à `354a952`. Extraits sortis : historique, partie Q et son complément ; antérieurs : parties P à A.

## 1. Branche de travail en cours

**Ligne 18, J3-g2b1 « maquette, script et oracles »** : `claude/j3-g2b1-maquette-oracles`, créée le 23/12/2026 par la session depuis `8404907` ; PR brouillon #290. Plan : point d'étape d'`architect-approfondi` du 23/12/2026, approuvé par le mainteneur (**P633 à P635**). Ligne 17 bis, fusionnée : § 7 ; sa fiche à la fusion : historique, partie Q.

**But** : rendre la sortie de la maquette indépendante des numéros de ligne, republier l'instabilité 18 à la calibration en vigueur, assainir script et oracles avant de figer les références. Aucun résultat final ne change.

**Périmètre**, fermé, cinq issues ; dans le corps de la PR, une ligne `Closes` par issue :
- **#189** (sortie de `outils/maquette_conjointe.py` sans numéro de ligne) ;
- **#280** (instabilité 18 republiée ; P617 amendée par P636, P618) ;
- **#285** (section superneutralité : plus de « nan » ni d'« inf ») ;
- **#287** (test direct de l'impôt des entreprises en phase 6) ;
- **#284** (oracles des tests : cinq sites alignés sur P88, les autres déclarés).

**Hors du périmètre d'issues** : `8404907`, premier commit (alignement sur la revue de version du dépôt modèle, ADR 0020, sur instruction du mainteneur) ; la revue finale le relit.

**Hors périmètre** : G1, H1, #179, #216, #254 (ligne 18 bis) ; #177 (J4) ; #264 ; `src/` ; tout seuil ; une réouverture de M28 ; ~~une garde permanente du détecteur de `test_compositions_cadre.py` sur `tests/`~~ (entrée dans le périmètre de #284 par P638).

**Experts** : `macro` (pilote de #280, #284 et #287) ; `monnaie` (crédit de #280 ; #285) ; `jeu` et `app-review` : non déclenchés ; désaccord : le mainteneur tranche.

| Rang | Issue | Travail | Agent, fiche | Circuit ; domaine | Point d'arrêt |
|---|---|---|---|---|---|
| 0 | — | Point d'étape, P633 à P635, partie Q de l'historique, corps d'issues corrigés, empreintes « avant » | `architect-approfondi` ; session (commits, issues) | — ; `docs:` | CI rouge sur `8404907` |
| 1 | #280, #284, #287, #285 | Critères écrits avant l'essai : chiffres `instabilite18.*` (configuration, décimales, seuils en λ_w, ν_H, λ_H) ; site par site pour #284 ; permutations visées pour #287 ; motif du rapport qui déborde pour #285 | `macro-approfondi` ; `monnaie` | texte dans la PR, aucun commit | désaccord entre experts |
| 2 | #189 | Repères stables à la place des numéros de ligne, « l. 340-345 » compris | `coder` → `audit` | 3 ; `code:`, `tests:` | une valeur ou un verdict change |
| 3 | #280 | Colonne « Publié » requalifiée (P618) ; fonctions de mesure des chiffres `instabilite18.*`, sans les relier au texte ; `ECARTS_EN_ATTENTE` reste vide | `coder` → `audit` ; `macro` | 2 ; `code:`, `tests:` | une mesure sort du texte de P617 amendé (P636) |
| 4 | #285 | « sans objet » dans toute la section ; motif propre au débordement | `coder` → `audit` ; `monnaie` | 3 ; `code:`, `tests:` | sortie de T1 modifiée |
| 5 | #287 | Test direct de `phase_6` à τ_F > 0 | `coder` → `audit` ; `macro` | 3 ; `tests:` | besoin de toucher `src/` |
| 6 | #284 | Deux commits : (i) les quatre sites alignés hors `socle_partiel.py`, dont `test_production.py:31`, et les sites déclarés « oracle indépendant », dont `test_prix.py` et `test_travail.py` ; (ii) `socle_partiel.py:206` seul, avec son tableau avant / après | `coder` → `audit` ; `macro-approfondi` | 3 ; `tests:` | un banc autre que « essai pur » à π\* = 10 % change |
| 7 | #280, surface d'impact des autres | Un seul passage : `tab:instabilites` ligne 18, `sec:ecartees`, introduction du tableau, journal, annotation d'`investissement.md` § 3.N ; puis `code:` (relevé et `PARAGRAPHES`) et `tests:` (décomptes), poussés avec lui | `docwriter` ; `macro` (visa), `monnaie` (relecture) | règle 9 ; `docs:`, `code:`, `tests:` | écart au texte de P617 amendé (P636) ; label nouveau |
| 8 | toutes | Revue finale complète (règle 10), `8404907` compris, puis `/code-review` | `audit` | — | corrections revues sur leur diff |
| 9 | — | Consignation ; handoff en dernier commit ; `controle_handoff.sh` ; CI ; sortie du brouillon ; fusion ; contrôle des fermetures | `architect` ; session ; mainteneur | `docs:` | — |

**Ordre** : #189 avant #280, pour que les commits `docs:` ne décalent plus la sortie de la maquette ; #284 en dernier, pour que les autres rangs se contrôlent sur un banc d'empreintes inchangé. Commits qui changent une sortie ou un chiffre publié : #189, #280 (`code:`, rang 3), #284 (ii), #280 (`docs:`, puis `code:`, rang 7). #284 compte trois commits au lieu de deux : le contrôle permanent (P638) n'est vert qu'après (ii). Les rangs 4 et 5 peuvent avancer en parallèle des rangs 2 et 3 (`git worktree`, jamais `git stash`).

**Forme de #189** : la colonne « lignes » cite le label de section, avec un rang quand un label porte plusieurs paragraphes ; pour une fiche, le fichier et un repère stable ; le numéro de ligne reste disponible par une option, hors de la sortie par défaut. Écarté : une empreinte calculée sur une sortie privée de la colonne (la sortie resterait instable).

**État** (23/12/2026) : rang 0 fait (`354a952` ; corps des quatre issues publiés ; CI de `8404907` verte, run 51263062728) ; rang 1 fait (critères publiés dans la PR : `monnaie`, commentaire 7982159641 ; `macro`, 7982348515), décisions `ecd425f`. Rangs suivants :
- **2**, #189 : `5e5051f`, `fd33378` ; **3**, #280 : `89348bb`, `383dbd9` ; **4**, #285 : `695278e`, `bd08c51` ; **5**, #287 : `70f4c73` ; **6**, #284 : `d92b7e1`, `48181f4`, `21294bc` ;
- **7** : #189 `9948bf1` ; #285 `c3b14e3` ; #280 `9d0705a` (`docs:`), `18e2596` (`code:`), `ee2240d` (`tests:`). Visas : `macro` (#280), sous dix substitutions ; `monnaie` (#285), sous C1 à C3 ; toutes appliquées. Précisions de P617 : § 4 ;
- **8** : revue finale complète par `audit` à `ee2240d` : conforme avec réserves, sept constats mineurs (m1 à m7). `/code-review` : un constat important, un seuil de l'instabilité 18 disparu après recalibration arrêtait la maquette. Corrections : `afe2871` (m7), `9dfba73` (`/code-review`, m4), `81b9eac` (m1 à m3) ; m5 : ADR 0020, correspondances. m6 : cette consignation et le corps de la PR. **Relecture de ce diff par `audit` : conforme**, un constat mineur facultatif non repris (n1, cause d'un seuil disparu testée sans son intervalle) ; CI de `81b9eac` verte ;
- **9** : la présente consignation ; restent le handoff et la sortie du brouillon.

**Mesures « avant »** (23/12/2026, à `8404907`, dont `src/`, `tests/` et `outils/` sont ceux de `1ec782e`) : banc d'empreintes, globale `21a618a2…` ; `outils/etat_stationnaire.py`, `966a6e45…` ; `outils/maquette_conjointe.py`, `3058a40d…` ; `outils/contre_epreuve_financement.py`, `5f31ddd2…` ; codes de sortie 0. Effet de #284 mesuré sur copie, sept sites alignés : « essai pur » à π\* = 10 %, `0737e5db…` → `6e23d711…` ; globale → `11481a9f…` ; autres bancs inchangés ; 317 tests réussis sur neuf fichiers ; `ratio_de_sacrifice.py` et `rattrapage_du_niveau_des_prix.py` identiques hors en-tête.

**Critères d'acceptation** (écrits avant l'essai) :
1. **Commun** : quatre batteries vertes ; 3 échecs attendus unitaires et 5 d'invariants en fin de branche ; aucun fichier de `src/` modifié ; labels et balises d'équation inchangés ; au plus 30 s de tests ajoutées par rang (P455) ; contrôle P366 vide ; banc d'empreintes en code 0 contre `1ec782e` jusqu'au rang 6 (i) compris.
2. **#189** : une ligne ajoutée en tête de la spécification et d'une fiche ne change pas la sortie ; hors de la colonne « lignes » et du libellé de la grille G, sortie identique à l'octet ; un paragraphe déclaré introuvable reste une erreur.
3. **#280** (détail : partie 1 du commentaire de `macro`) : 24 chiffres et 4 valeurs d'origine ; chaque chiffre republié est produit par une commande du dépôt ; anciennes valeurs barrées (P242) ; tableau avant / après, chaque ligne expliquée ; aucune valeur « publiée » sur les lignes « socle » de la contre-épreuve ; les deux écritures restent concordantes ; seuils en λ_w et λ_H publiés en nommant l'écriture p̂·K^vol d'ouverture, aucun seuil en ν_H (P636).
4. **#285** (corrigé, P634) : aucun **mot entier** « nan » ni « inf » dans la section sous les deux injections ; sortie de T1 à `966a6e45…`.
5. **#287** (corrigé, P634 ; précisé par `macro`, partie 3) : toute permutation, tout remplacement et toute omission d'un argument de E5 font échouer le test, hors neuf permutations équivalentes déclarées ; oracle calculé à la main, T_F = 10,4574.
6. **#284** (corrigé, P634, P635, P638) : aucune forme ancienne dans `tests/` hors des sites déclarés, chacun avec son motif et sa tolérance (table de `macro`, partie 2) ; contrôle statique ~~joué une seule fois, relevé publié~~ permanent : un test échoue si une forme ancienne apparaît dans `tests/` hors de la liste fermée `ORACLES_INDEPENDANTS`, dont chaque entrée sert ; pour (ii), seul « essai pur » à π\* = 10 % change, et la sortie des outils qui lisent `socle_partiel` ne change pas.

**Conditions d'arrêt** (rapport au mainteneur avant tout commit) : celles du tableau ; besoin de toucher `src/` ; résultat final ou verdict changé ; noyau seul au-dessus de 0,5 ms (P631) ; job « Tests » au-delà de 15 min à deux mesures (P360, P391) ; seconde reprise `coder` → `audit` sur une issue ; Fable au-delà de 3.

**Visas** : mainteneur, le plan (P633), puis #280 seulement si une mesure s'écarte du texte de P617 amendé (P636) ; `macro`, tableaux de #280 et de #284 (ii), et #287 ; `monnaie`, #285 et relecture de #280.

**Sortie du brouillon** (ADR 0018) : rangs 0 à 8 faits ; consignation, puis handoff en dernier commit ; `bash .claude/outils/controle_handoff.sh origin/claude/j3-g2b1-maquette-oracles` au statut 0 ; CI verte sur ce commit.

**Vigilance** : mots-clés de fermeture dans le seul corps de PR (#216) ; un paragraphe ajouté à `PARAGRAPHES` oblige à déclarer tous ses nombres décimaux (rang 7) ; la concordance des deux écritures est tenue par `test_concordance_maquettes.py`.

**Après la fusion** : contrôle des fermetures (#189, #280, #284, #285, #287, et aucune autre) ; point d'étape ; ligne 18 bis (§ 2), avec la confirmation de m_CT.

**Escalades, relances et arrêts** (détail : lignes de la PR) : rang 0 par `architect-approfondi` (Opus, effort `high`). Compteur Fable : 1 sur 3 (§ 8).

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau (dont les lignes 17 bis et 18 à `1ec782e`) et paragraphes de renvoi : historique, partie Q, § 2, puis parties P et O, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune. J3-g2a (P326) : trois lignes fusionnées (16 ter, 16 quater, 16 quinquies). J3-g1 : deux lignes fusionnées, 17 et 17 bis (P624). J3-g2b : deux lignes, 18, en cours, et 18 bis (P633).

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 18 | J3-g2b1 « maquette, script et oracles », `claude/j3-g2b1-maquette-oracles`, **en cours depuis le 23/12/2026** (rang 0, § 1 ; P633 à P635) | #189, #280, #285, #287, #284 (chacune `Closes`) | Outils, oracles de tests et une page de la spécification, à assainir **avant** de figer les références : #284 change une empreinte de banc, #285 touche le script que #179 comparera. Aucun résultat final attendu. |
| 18 bis | J3-g2b2 « budget et références » (indicative, plan au point d'étape qui la précède) | G1 (budget du socle complet, à rédiger) ; H1 (références et `outils/regenerer_references.py`, à rédiger) ; #179 avec #216 point 2 (P598) ; #254 (P520) | Dix exécutions, premières références : dernière branche de la version 1 (M39). Tolérance de H1 déjà fixée : 10⁻¹⁰ relatif (`tab:criteres-j3`, D11) ; à écrire avant l'essai : l'articulation avec #179 (identité à l'octet), dont la dépendance au processeur est à mesurer. **Avant l'essai de G1, le mainteneur confirme ou révise m_CT = 0,60** (§ 4, points ouverts). Pas de revue de fond séparée : la revue de version 1 en tient lieu (M39). |
| 19 | Revue de version 1 « socle », `claude/revue-version-1` (M39 ; ADR 0020) | corrections retenues en séance | Après la ligne 18 bis, sur commande du mainteneur (`docs/agents/revue-de-version.md`) ; #264 avant elle. Tient lieu des revues de fond de `macro` et de `monnaie` ; **J3 prononcé à sa clôture**. |

**Version 2, simulateur (J4), indicative** : rien n'est cadré avant la clôture de la version 1 (M39, § 9). **J4, ligne « refus typés hors du sentier »** (P316), indicative : #194, #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418) ; #120 avec #283. **J4, première branche qui ajoute des équations `eq:observation-…`** : #177 (P633), après la question du mainteneur. **J4, au passage** : #291 (P637). **J4, scénarios appariés** : #269 (partie J4 de #88, P564) avec #56 et #89 ; #273 (mémoire du taux neutre, P575, P580).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : G1, budget du socle complet, et H1, références avec `outils/regenerer_references.py` (J3-g2b2). Créations antérieures : historique, parties P, O, N et M.

## 3. Issues hors plan

*Relevé du 23/12/2026, point d'étape de la ligne 18* : **66 issues ouvertes** (`gh api "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100&page=N"`, hors PR, `architect-approfondi`) : les 72 du relevé précédent, moins #110, #228, #288, #229, #220 et #250, fermées par la fusion de la PR #289 (12:04:48 à 12:04:51 UTC). Aucune PR ouverte au relevé. **67 depuis la création de #291** (P637), le même jour. Chaque issue ouverte a sa ligne ci-dessous. Relevés antérieurs et lignes des issues fermées ou modifiées : historique, partie Q, § 3, puis parties P et O. Remarques condensées ci-dessous.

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
| #179 | CI : identité au bit de la sortie du script d'état stationnaire | ligne 18 bis, avec #216 point 2 (P598), après #285 | empreinte normalisée de #271 en place (P587) ; à articuler avec H1 |
| #189 | Maquette : sortie dépendante des numéros de ligne du `.tex` | **ligne 18, `Closes`** (P633), avant #280 | repère stable (label, rang) au lieu du numéro ; un numéro en dur périmé (« l. 340-345 », grille G aux lignes 342 à 347) |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #226, #227 (P418) |
| #216 | Mots-clés de fermeture dans les messages de commit | point 1 fait (PR #281, `681a9af`) ; point 2 (script de CI) : ligne 18 bis, avec #179 (P598) | vigilance (§ 1) |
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
| #254 | Spécification : statut « proposée » de l'encadré des critères J3 | ligne 18 bis (P520) | décision du mainteneur ; tous les critères y seront jugés, J3 prononcé ensuite (M39) |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **hors plan** : instruction hors branche, `macro` pilote, `monnaie`, `jeu`, avec #247, #245 et #54 | une correction rouvrirait M27 et M28 ; #263 → #266 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que la source est disponible ; avant la revue de version 1 (M39) | P532 ; nber.org répond 403 le 23/12/2026 (504 les 11 et 12/12) ; question au mainteneur (§ 4, points ouverts) ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #280 | Instabilité 18 : chiffres de `50daa4c` non reproduits à T1 ; levier sur p K^vol stable au socle (0,9968 à 0,9980) | **ligne 18, `Closes`** (P611, P633), après #189 | `macro` pilote, `monnaie` ; pas de fait nouveau, M28 maintenue, motif précisé (P617, amendée par P636) ; colonne « Publié » requalifiée (P618) ; visa de `macro` ; plages et seuils en λ_w et λ_H reproduits le 23/12/2026 |
| #283 | Table du cadre : domaines non vérifiés à la construction d'un `Cadre` varié | **J4, « refus typés », avec #120** | née de P616 ; même objet que #120 ; aucune valeur du dépôt ne l'atteint ; deux lectures de la spécification, à trancher alors par le mainteneur |
| #284 | Tests : oracles de G_r, Γ̄ et du facteur du salaire restés sur l'ancienne forme | **ligne 18, `Closes`** (P633 à P635), en dernier ; avant H1 | `macro` ; cinq sites à aligner, les autres déclarés ; `socle_partiel.py:206` change l'empreinte du banc « essai pur » à π\* = 10 % |
| #285 | Section superneutralité : lignes encore « nan » et « inf » | **ligne 18, `Closes`** (P633, P634), avant #179 | `monnaie` ; inatteignable sur T1 ; sortie de T1 à l'octet |
| #287 | Tests : câblage de E5 en phase 6 éprouvé par un seul test indirect (τ_F = 0 au socle) | **ligne 18, `Closes`** (P633, P634) | `macro` (bloc 9), P629 ; tests seuls, code actuel correct |
| #291 | Tests et outils : appels en valeur par défaut d'argument (B008), sept cas | J4, au passage (P637) | priorité faible ; aucun défaut constaté |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 23/12/2026, après la fusion de la PR #289** (état précédent : historique, partie Q, § 3) :
- **levées** : #110 et #228 → G1 (dispersion par processeur publiée, `tab:cout-noyau-processeur`) ; #220 ↔ banc d'empreintes ; #229 ↔ #283 (domaine de ε déclaré ; #283 reste avec #120) ;
- **ajoutées** : #189 → #280 (les commits `docs:` ne décalent plus la sortie de la maquette) ; #285 → #284 (contrôle sur un banc d'empreintes inchangé) ; ligne 18 → ligne 18 bis → revue de version 1 → J3 prononcé → cadrage de J4 (M39) ; #264 → revue de version 1 ; accès aux textes de Ball → #264 ;
- **transformée** : #284 → premières références devient #284 → H1 ;
- **maintenues** : décision du mainteneur sur m_CT → essai de G1 ; #285 → #179 ; #287 ↔ #284 ; #283 ↔ #120 ; #284 ↔ #280 ; #216 point 2 ↔ #179 ; #88 → #269 → #89 ; #88 (point 2) ↔ #223 ; #267 ↔ #56 ; #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; #264 → M37, M38 ; les listes antérieures (historique, parties P à K) qui ne sont ni levées ni transformées.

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

### Décisions P633 à P635 (point d'étape après la fusion de la PR #289, rang 0 de la ligne 18), 23/12/2026

Source : message du mainteneur du 23/12/2026, **« J'approuve le plan de la ligne 18 »**, rapporté par la session, sur le compte rendu d'`architect-approfondi` du même jour (questions D1 à D5). Le message ne cite aucun numéro de question. **Lecture de la session** : il vaut réponse à D1 et, comme éléments du plan (rangs 0 et 6), à D2 et D3, dans l'option recommandée ; il ne répond ni à D4 ni à D5 (points ouverts).
- **P633** (D1) : question « Approuvez-vous le découpage et le plan ? La fin du jalon J3 se ferait en deux branches. » ; option (a), « Approuver : deux branches de cinq issues (Recommandé) ». Effet : J3-g2b en deux lignes, 18 (J3-g2b1 : #189, #280, #285, #287, #284) et 18 bis (J3-g2b2, indicative : G1, H1, #179, #216 point 2, #254) ; #177 reportée à J4 ; plan du § 1 approuvé.
- **P634** (D2, lecture de la session) : question « Peut-on corriger trois critères d'acceptation avant de commencer ? » ; option (a), « Corriger les trois textes, l'ancien restant cité (Recommandé) ». Effet : critères de #284, #285 et #287 corrigés avant tout essai (§ 1, critères 4 à 6) ; corps des trois issues, et de #280 (mise à jour sans changement de critère), publiés par la session.
- **P635** (D3, lecture de la session) : question « Acceptez-vous que l'empreinte d'un banc de test change ? » (« essai pur » à π\* = 10 %, écart d'arrondi) ; option (a), « Aligner maintenant, avec tableau avant / après validé par `macro` (Recommandé) ». Effet : `tests/invariants/socle_partiel.py:206` aligné sur P88 au rang 6, seul dans son commit.

### Décisions P636 et P637 (rang 1 de la ligne 18), 23/12/2026

Source : **questionnaire de séance du 23/12/2026**, rapporté par la session.
- **P636**, amendement de P617 (texte de P617 non réécrit) : question sur le membre « de ν_H (en deçà de 0,60 à 0,70 an) » du texte approuvé pour l'instabilité 18 ; réponse « **Le retirer (Recommandé)** ». Motif, mesuré par `macro-approfondi` : sous ν_H = 0,754 an, la dette publique brute de l'état stationnaire est négative, cas interdit par `sec:finances_publiques-conditions` ; dans le domaine, ν_H ∈ [0,754 ; 1,1], le levier sur p K^vol reste stable (rayon ≤ 0,99887). Restent les seuils en λ_w (0,62 à 0,82 par an) et en λ_H (0,22 à 0,23 par an, taux exogène), en nommant l'écriture p̂·K^vol d'ouverture. M28 inchangée. Critères : PR #290, commentaire 7982348515, partie 1.
- **P637** (D5) : question « Créer l'issue de priorité faible sur sept valeurs par défaut calculées à l'import […] ? » ; réponse « **La créer (Recommandé)** ». Effet : #291, au passage en J4.

### Décision P638 et précisions de P617 (rangs 6 et 7 de la ligne 18), 23/12/2026

- **P638** (#284 ; source : questionnaire de séance du 23/12/2026, rapporté par la session) : réponse « **Contrôle permanent** ». Un test échoue si l'ancienne écriture des facteurs revient dans `tests/`, hors d'une liste fermée de cas motivés ; il remplace le « contrôle joué une seule fois » du plan approuvé (P633). Effet : « Hors périmètre » et critère 6 du § 1 corrigés ; mise en œuvre `21294bc` (`test_compositions_cadre.py`).
- **Précisions de P617, pour information du mainteneur** (visa de `macro`, rang 7 ; publiées par `9d0705a` ; texte de P617 non réécrit). Elles touchent des mots du texte approuvé, sans changer ni valeur, ni verdict, ni motif de M28 :
  - le seuil en λ_w (0,62 à 0,82 par an) vaut sous la règle de taux et à taux exogène seulement ; si π^e est tenue à la cible, le levier au socle reste stable jusqu'à λ_w = 1 par an ;
  - le seuil en λ_H (0,22 à 0,23 par an, taux exogène) est plus bas sous la règle de taux ;
  - la racine dominante du levier au socle, à taux exogène, est « de même nature que celle de F et très voisine », au lieu de « celle de F ».

**Points ouverts au 23/12/2026, rang 9 de la ligne 18** :
- **effort d'`app-review` en revue de version** : passé à l'appel (ADR 0020, correspondances) ; ajouter plutôt le champ `effort: high` à sa fiche : au mainteneur, avant la revue de version 1 ;
- **`outils/empreintes_des_bancs_0ce870e.json` est ancien** : `--comparer` rend le code 1 à `81b9eac` (29 écarts : 5 dus à #284, « essai pur » à π\* = 10 % ; 24 sur les seules grandeurs d'ouverture, déjà présents à `1ec782e`, code 3) ; à traiter avec les premières références (ligne 18 bis) ;
- **branche distante `claude/bold-maxwell-ptoa7q`** à supprimer par le mainteneur (HTTP 403 pour la session) ; son seul commit propre, `8404907`, est sur la branche de travail ;
- **sans réponse du mainteneur, D4** : fournir, hors du dépôt public, les deux textes de L. Ball (NBER, document de travail 4306, 1993 ; *Monetary Policy*, chapitre 5, 1994) que #264 doit relire et que nber.org refuse à nos sessions (403) ; à défaut, clore la version 1 avec la réserve publiée « citations non relues ». Échéance : avant la revue de version 1 (M39) ;
- **m_CT = 0,60, à confirmer ou à réviser par le mainteneur avant l'essai de G1**, de façon prospective, avec le plan de la ligne 18 bis : les rapports entre processeurs du noyau seul (1,92) et du socle complet (1,93) dépassent 1,60. Avis de `macro` : garder 0,60, la marge s'appliquant au maximum des dix exécutions (0,5620 × 1,60 = 0,90 ms pour 4,33 ms ; même à 1,93, 1,08 ms) ;
- versions (M39), sans décision à ce jour :
  - à l'ouverture de la revue de version 1 : un défaut déjà suivi par une issue compte-t-il dans le seuil de dix ?
  - à sa clôture : portée de la revue à partir de la version 2 ;
  - avant la fin de J6 : source des volumes 1 et 2 du cours (J8, `docs/exigences.md`), rangés dans `archive/`, que M6 supprime ;
- **CI sur l'AMD EPYC 7763** : un échec y reste possible, sur le coût (plus haute valeur connue 0,4980 ms, seuil 0,5) comme sur la durée (14 min 49 s à `5899168`) ; suites : P631 et P360 ;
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
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; critère S1 (J3) tenu sur le moteur (ligne 15, PR #232, `0a80260`, P446) ; C7 calibrée, λ_e = 2,7 sous Ball (1994) (ligne 15 bis, PR #240, `21b0fe5`, M37, P474) ; critère F2 (J3) tenu (ligne 15 ter, PR #249, `338c5b0`, P509) ; **recalibration de λ_e à 2,5 par an** (M38, confirmée sous raison corrigée par P533 ; ligne 15 quater : C7 « tenu, non robuste à a_I ×2 », critère S1 (J3) et critère F2 (J3) rejugés et tenus ; PR #260, `805460d`, 12/12/2026) ; critère S2 (J3) tenu et lignes (s) de I1 jugées (ligne 16, PR #265, `1b771c6`, P557, P561) ; trajectoires republiées (#88, partie J3, #111, #214, #267 ; ligne 16 bis, PR #268, `bef5b22`, 20/12/2026) ; outils des mesures repris (#274, #271, #270, #261 ; ligne 16 ter, PR #276, `09c6913`, 21/12/2026) ; statut des instabilités 17 et 18 et suites de la maquette (#275, #192, #262, #278, #207 ; ligne 16 quater, PR #279, `e5cbb22`, 21/12/2026) ; suites du script et empreintes LAPACK (#204, #205, #206, #253, #277 ; ligne 16 quinquies, PR #282, `6a04047`, 22/12/2026) ; grandeurs d'ouverture et localité (#156, #159, #160, #161 ; ligne 17, PR #286, `5899168`, 22/12/2026) ; coût en CI, bancs et domaine de ε (#110, #228, #288, #229, #220, #250 ; ligne 17 bis, PR #289, `1ec782e`, 22/12/2026) ; restent la maquette, le script et les oracles (J3-g2b1, ligne 18 en cours), puis le budget (G1), les références (H1 ; J3-g2b2, ligne 18 bis) ; J3 est prononcé à la clôture de la revue de version 1 (ligne 19, M39) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau (PR #232 à #286 comprises) et paragraphes d'introduction des renvois : historique, partie Q, § 7 (ligne de la PR #286), puis parties P, O, N, M, L, K et J, § 7 de leurs compléments, et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-g1b-cout-ci-bancs-epsilon` | #289 | J3 (ligne 17 bis, J3-g1b « coût en CI, bancs et domaine de ε ») | **22/12/2026, 12:04:47 UTC, commit de fusion `1ec782e`** (parents `5899168`, `e12d3b7`) | Fermées : #110, #228, #288, #229, #220, #250, et elles seules (12:04:48 à 12:04:51 UTC). 27 commits hors fusion (5 `code:`, 7 `tests:`, 15 `docs:` ; `git log --no-merges 5899168..e12d3b7`). Trois fichiers de `src/` modifiés (+16 / −12) ; aucun résultat changé (P630 à P632). Fable : 0 sur 3. CI verte sur `main` à `1ec782e` (run 51052849475, 4 contrôles ; « Tests » 9 min 14 s, 12:04:57 → 12:14:11 UTC, AMD EPYC 9V74 ; noyau seul 0,3196 ms par pas ; socle complet 0,3683 ms par pas, 0,0850 ms par pays-semaine). Fiche à la fusion : historique, partie Q. Handoff de fin : `e12d3b7`. Issue née : #288 (P630), fermée par la même fusion. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Ligne du 22/12/2026 après la fusion de la PR #286 et compteur Fable de la ligne 17 bis : historique, partie Q, § 8 ; lignes antérieures : parties P, O, N, M, L, K et « Lecture des renvois ».

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 23/12/2026 | Point d'étape après la fusion de la PR #289 et plan de la ligne 18 / `architect-approfondi` / Opus, effort `high` / plan de branche (`routage.md` § 3) ; § 4.2 et § 4.3 : aucun critère atteint / `revue requise` ; plan approuvé le jour même (P633 à P635), deux questions sans réponse (§ 4, points ouverts) / Fable 0. |
| 23/12/2026 | Découpage du projet en versions (section 9) / `architect-approfondi` / Fable, sur indication du mainteneur (message du 23/12/2026) / question hors du périmètre d'issues de la ligne 18, notée aussi dans la PR #290 / `revue requise`, rendue ; décision **M39** du mainteneur, le jour même / Fable 1, comptée sur la ligne 18. |

Compteur Fable : ligne 17 bis à sa fusion, **0 sur 3** (handoff `e12d3b7`) ; ligne 18, au handoff `44867a0` (rang 6) : **1 sur 3** (consultation sur les versions, rendue).

## 9. Versions

Le projet procède par versions (M39, 23/12/2026 ; ADR 0020). **Seule la version en cours est cadrée** ; la suivante l'est à la clôture de celle-ci. Suite indicative, à confirmer à chaque clôture : version 2, simulateur (J4) ; puis une version par jalon. Un jalon qui termine une version est prononcé à la clôture de sa revue de version, qui tient lieu de sa revue de fond.

| Version | Contenu exploitable | Branches (PR) | SHA de départ | État |
|---|---|---|---|---|
| 1, « socle » (spécification 3.0-socle) | Économie fermée à un pays, pour le mainteneur, les experts et les lecteurs de la spécification : cadre et huit blocs spécifiés et exécutés, état initial résolu, test zéro et critères de J3 jugés, outils de mesure, premières références. Sans levier ni restitution au joueur. | J0 à J3 : PR #7 à #289, puis lignes 18 (PR #290) et 18 bis (§ 2) ; revue : ligne 19 | `fdb3fd4` | `en cours` |

- **SHA de départ** : commit de fusion qui clôt la version précédente ; pour la première version, premier commit du projet, inclus. Il reste le même pour une nouvelle revue de la version.
- **État**, dans l'ordre (`en correction` seulement s'il y a un plan de correction) :
  - `en cours` ;
  - `achevée, revue à faire` : dernière branche de la version fusionnée ; la revue de version est la branche suivante (§ 2) ;
  - `en revue (PR #n)` ;
  - `en correction (revue : PR #n)` : plan de correction approuvé, ses branches au § 2, une nouvelle revue de version en dernier ; l'état revient ensuite à `achevée, revue à faire` ;
  - `revue faite (PR #n), close à la fusion` : écrit sur la branche de revue, avant sa fusion ;
  - `close (PR #n, <SHA de fusion>)` : SHA ajouté au point d'étape qui suit la fusion ; la version suivante peut être cadrée.

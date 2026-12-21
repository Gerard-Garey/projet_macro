# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76, plafond de 60 ko) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à L et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 21/12/2026, rang 7 de la ligne 16 ter (`architect`, consignation), branche à `478c84b`, PR #276 : P585 et P586 tranchées, décisions de séance du 20/12/2026 numérotées **P587 à P596**, questions Q1 à Q3 de #261 tranchées par `monnaie` (§ 4) ; rangs 0 à 5 faits, rang 6 à venir (§ 1). Mise à jour précédente : 20/12/2026, point d'étape après la fusion de la PR #268 (ligne 16 bis) et rang 0 de la ligne 16 ter (`architect`). `main` = `bef5b22` : fusion de la PR #268 le 20/12/2026 à 10:51:49 UTC (parents `1b771c6`, `cd2a6ff`) ; #88, #111, #214 et #267 fermées, et elles seules (10:51:50 à 10:51:51 UTC) (§ 7). Branche de travail `claude/j3-g2a1-outils-des-mesures`, créée le 20/12/2026 depuis `bef5b22` (§ 1). Décisions du mainteneur du 20/12/2026 numérotées **P583 à P596** (§ 4). Relevé du 20/12/2026 : 82 issues ouvertes, aucune PR ouverte avant celle de la ligne 16 ter (§ 3). **Tête condensée** (P76, P570) : fiche de la ligne 16 bis, en-tête, § 2, § 3, P563 à P582, ligne J3 du § 6, § 7 et § 8 de la tête à `bef5b22` copiés sans modification dans l'historique, partie L. Mise à jour précédente : 20/12/2026, rang 9 de la ligne 16 bis (`architect`), branche à `a47cd76`, PR #268 ; son texte et les mises à jour antérieures : historique, partie L, complément du 20/12/2026, en-tête ; puis parties K à A et `git log -- docs/feuille-de-route.md`.

## 1. Branche de travail en cours

**Ligne 16 ter, J3-g2a1 « outils des mesures »** — `claude/j3-g2a1-outils-des-mesures`, créée le 20/12/2026 par la session depuis `main` = `bef5b22` (fusion de la PR #268) ; PR brouillon #276. Plan : point d'étape d'`architect` du 20/12/2026 ; ordre et périmètre approuvés par le mainteneur (**P583**, **P584**). La ligne passe avant J3-g1 (P583) : elle ne touche qu'`outils/`, et J3-g1 ne précède que G1 (J3-g2b). Ligne 16 bis, fusionnée : § 7 ; sa fiche à la fusion : historique, partie L.

**Périmètre**, fermé, quatre issues, dans cet ordre ; dans le corps de la PR, une ligne `Closes` par issue :
- **#274** (outils : tests manquants et docstring de l'outil des mesures de linéarisation, réserves r1 à r3 ; clé de branche de l'outil des trajectoires, m6 ; constat majeur M1 et mineurs m1, m2, P581) : `Closes` ;
- **#271** (empreinte normalisée de la sortie de `outils/mesures_longues.py`, indépendante des derniers chiffres rendus par LAPACK) : `Closes` ;
- **#270** (verser dans un outil d'`outils/` les mesures publiées de la propriété de #241 et de la nature de la paire de #252) : `Closes` ;
- **#261** (outil du ratio de sacrifice : constats m2, m3, Q1 d'`audit`, lecture D, reliquat de `/code-review`) : `Closes`.

Rien d'autre : tout ajout demande l'accord du mainteneur et se note dans la PR. **Hors périmètre** : #275 (J3-g2a2, P585) ; #277 (portée de P569, P588) et #278 (libellé de la racine de C51 refusée, P589), créées sur accord du mainteneur le 20/12/2026 ; #262, #192, #204 à #207, #216, #253 (J3-g2a2) ; J3-g1 (§ 2) ; #269, #273 (J4) ; #272 (hors branche, échec attendu).

**Experts** :
- **#274** : `macro`, **expert pilote** (φ = 0, P563, P575 ; fiche 9) ; `monnaie` consulté si une ligne du bloc 8 change ;
- **#271** : `macro`, expert pilote (critère S2 (J3), E-8b) ;
- **#270** : groupe (a), propriété de #241, piloté par `macro`, `monnaie` consulté pour r̂\* ; groupe (b), paire de #252, piloté par `monnaie`, `macro` consulté pour la « Nature de la paire » (P590) ;
- **#261** : `monnaie`, expert pilote (ratio de sacrifice, P534) ;
- `jeu` : non déclenché (aucun levier, indicateur ni restitution ne change).

| Rang | Issue | Travail | Agent, fiche | Circuit ; domaine | Effet attendu ; point d'arrêt |
|---|---|---|---|---|---|
| 0 | — | Point d'étape, plan, P583 et P584, partie L de l'historique et condensation de la tête (P76, P570) | `architect` ; session (commits) | — ; `docs:` | aucun |
| 1 | #274 | M1 d'abord (libellé des points φ = 0 hors de C51, conforme à P563 et P575 ; lecture établie par `macro` avant le code), puis m1 (code de sortie typé), m2, r1 à r3 (tests qui tuent les mutations survivantes), m6 | `macro` (lecture) → `coder` → `audit` | 2 ; `code:`, puis `tests:` | **moteur inchangé** ; empreintes `bbcb8535…` (spécification, fiche 9) et `d024a746…` changées par M1 seul (P581) : tableau avant / après ; visa : **P586** (20/12/2026) ; aucune autre empreinte ne bouge ; **fait** (`ec763ed`, `00e440b`) |
| 2 | #271 | Empreinte normalisée (arrondi déclaré des grandeurs issues de LAPACK), à côté du SHA interne | `coder` → `audit` ; `macro` consulté | 3 ; `code:`, puis `tests:` | sortie `--strict` identique à l'octet hors la ligne ajoutée ; SHA interne `3f854ec3…` reproduit sur les lignes existantes ; règle R271 visée (P587) ; **fait** (`73caa4c`, `a2da669`) |
| 3 | #270 | Outil qui produit les mesures de la propriété de #241 (spécification l. 3172) et de la paire de #252, par import des fonctions de `mesures_longues.py` sans recopie ; empreinte de #271 réemployée | `monnaie` (critère, avant le code) → `coder` → `audit` | 1 ; `code:`, puis `tests:` | chiffres publiés remesurés ; tout écart : tableau avant / après, visa de `monnaie` ; pilotage et lectures : P590 à P595 ; **fait** (`742e3b5`, `615cd21`, deux reprises, la seconde autorisée par P594) |
| 4 | #261 | Lecture D dans `outils/ratio_de_sacrifice.py` (hors verdict, comme la lecture B), test qui lie les valeurs de P534 au texte ; m2, m3, Q1 | `monnaie` → `coder` → `audit` | 3 ; `code:`, puis `tests:` | verdict de SR_Y^Ball inchangé ; tout écart aux valeurs de P534 : tableau avant / après, visa de `monnaie` ; lecture D et D5 : P596 ; **fait** (`fad1f02`, `d8cb186` ; reprise de Q2 : `4c46a02`, `660170c`) |
| 5 | toutes | `docwriter`, un seul passage (règle 9), un commit `docs:` par issue, dans l'ordre #274, #271, #270, #261, chacun suivi du commit `tests:` qui retire les marques qu'il fait passer | `docwriter` ; validation : `macro`, `monnaie` | règle 9 ; `docs:` | valeurs barrées et republiées une fois (P242) ; **fait** : #274 `6e028eb`, `478c84b` ; #271 `11d55e5` ; #270 `3d3a396`, puis `deb33e5` (`code:`) et `6efc445` (`tests:`, marques R1 et D1 retirées), séquence visée (P595) ; #261 `1ccd215` (Q3) |
| 6 | toutes | Revue finale complète (règle 10), puis `/code-review` | `audit` (`app-review` non déclenché) | — | corrections revues sur leur diff ; **à venir** (mineurs renvoyés : m1 et m2 de #270, m1 et m2 de #261) |
| 7 | — | Consignation ; handoff en dernier commit ; `controle_handoff.sh` ; CI ; sortie du brouillon ; fusion | `architect` ; session ; mainteneur | `docs:` | consignation faite le 21/12/2026 (P585 à P596, Q1 à Q3, ADR 0008 annoté) ; vérifier que #274, #271, #270 et #261 sont fermées, et elles seules |

**Ordre et changements de résultats** : aucun commit ne change la trajectoire du moteur. #274 précède (constat majeur publié, P581) ; #271 précède #270 (empreinte commune, outils qui importent `mesures_longues.py`) ; #261 est indépendante. Résultats publiés changés : #274 (M1), et #270 ou #261 si une remesure s'écarte ; un tableau avant / après et un commit `docs:` par issue.

**Critères d'acceptation** (écrits avant l'essai) :
1. **Commun** : aucun fichier de `src/` modifié ; SHA-256 de la sortie d'`outils/etat_stationnaire.py` `90b4f184…` ; verdicts du test zéro, du critère S1 (J3), du critère F2 (J3) et du critère S2 (J3) inchangés ; empreinte normalisée de l'outil de S1 `425bdafa…` ; `outils/maquette_conjointe.py` intact ; marques d'échec attendu inchangées hors celles que la branche fait passer ; contrôle P366 vide contre `origin/main` ; job « Tests » sous 15 min, au plus 30 s ajoutées par rang (P455).
2. **#274** : chaque réserve (M1, m1, m2, r1 à r3, m6) traitée par un code et un test, ou par un renvoi nommé ; chaque mutation survivante relevée par `audit` tuée ; empreintes republiées (M1 seul) avec leur cause.
3. **#271** : deux plateformes ou deux bibliothèques LAPACK qui diffèrent aux derniers chiffres donnent la même empreinte normalisée (test par perturbation déclarée) ; arrondi déclaré, avec sa justification.
4. **#270** : chaque chiffre de la l. 3172 et de la paire de #252 produit par une commande du dépôt, citée ; la limite déclarée du texte levée.
5. **#261** : valeurs de la lecture D produites par l'outil et liées au texte par un test ; aucune entrée dans un verdict.

**Conditions d'arrêt** (rapport au mainteneur avant tout commit) : le besoin de modifier `src/`, la sortie d'`outils/etat_stationnaire.py` ou `outils/maquette_conjointe.py` ; une sortie des outils de S1 ou de S2 qui change ailleurs que par la ligne ajoutée de #271 ; une empreinte qui change hors de M1 ; un verdict publié qui change ; une seconde reprise `coder` → `audit` sur une issue ; le job « Tests » au-delà de 15 min à deux mesures (P360, P391) ; Fable au-delà de 3.

**Visas** : rang 1, M1 : **P586** (mainteneur, 20/12/2026) ; rang 2, R271 : **P587** ; rangs 3 et 4, `monnaie` (rang 3 : P590 à P595 ; rang 4 : P596 ; Q1 à Q3 tranchées par `monnaie` le 21/12/2026, § 4) ; rang 5, `macro` et `monnaie`.

**Sortie du brouillon** (ADR 0018) : rangs 0 à 6 faits ; consignation du rang 7, puis handoff en dernier commit ; `bash .claude/outils/controle_handoff.sh origin/claude/j3-g2a1-outils-des-mesures` au statut 0, sortie citée dans la PR ; CI verte sur le commit du handoff ; contrôle P366 vide ; fusion par le mainteneur en commit de fusion.

**Vigilance** : celle de la ligne 16 bis, reconduite (historique, partie L) : `git stash` interdit ; aucun mot-clé de fermeture dans un message de commit, pas même nié (#216, P366) ; « critère S1 (J3) », « critère S2 (J3) » et « critère F2 (J3) » dans les issues et les PR (P456) ; la passation ne se publie pas en commentaire de PR (ADR 0018).

**Escalades, relances et arrêts** (détail : lignes de la PR) : rang 0 par `architect` (Opus, effort `medium`), point d'étape hors branche le 20/12/2026 (§ 8), puis écriture du rang 0 sur la branche. Rangs 1 à 5 : lignes de la PR #276 (deux reprises `coder` au rang 3, la seconde autorisée par P594) ; rang 7 par `architect` (Opus, effort `medium`, consignation), 21/12/2026. Compteur Fable : 0 sur 3.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau (dont la ligne 16 bis à sa fusion) et paragraphes de renvoi : historique, partie L, complément du 20/12/2026, § 2, puis partie K, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune.

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 16 ter | J3-g2a1 « outils des mesures » `claude/j3-g2a1-outils-des-mesures`, **en cours depuis le 20/12/2026** (plan au § 1 ; P583, P584) | #274 (`Closes`), #271 (`Closes`), #270 (`Closes`), #261 (`Closes`) | Prise dans J3-g2a, avant J3-g1 (P583). Motifs : mêmes outils (`outils/mesures_longues.py` et les outils qui l'importent ; `outils/ratio_de_sacrifice.py`) ; constat majeur M1 de #274 publié (P581). Moteur inchangé ; empreintes republiées pour M1 (visa P586). |
| 17 | J3-g1 « chemin chaud » | #110, #159, #160, #161, #156, #220 (P385), #228, #229 (P418), #250 (P497) | **Après la ligne 16 ter (P583).** Forme du code sans changement de résultat (critère « identique au bit ») ; avant G1, qui mesure le coût final. Point 1 de #110 fait (P455, PR #239). #229 : option (ii) à confirmer par `macro` avant J3-g1 (P418). Maintien ou retrait de la « famille de #195 » de `classer_l_arret` décidé au point d'étape qui précède J3-g1 (P419). À redécouper à ce point d'étape (proposition du 20/12/2026 : J3-g1a, #156, #159, #160, #161, puis J3-g1b, #110, #228, #220, #250, #229). |
| 18 | J3-g2 « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #192 (P316), #204 (après décision du mainteneur), #205, #206, #207 (P326), #216 (P366, P384), #253 (P520), #262 (P539) ; #261, #270, #271 passées à la ligne 16 ter (P584) ; #275 en J3-g2a2 (P585) | Dix exécutions, premières références, passage de J3. **Redécoupage proposé** (P326) : J3-g2a « suites du script » (#192, #204 à #207, #216, #253, #262 ; #261, #270, #271 en ligne 16 ter, le reste en J3-g2a2) puis J3-g2b « budget, références, passage » (G1, références, #179, #177, #189 ; #254 au passage du J3, P520). Seize éléments au 19/12/2026 : liste indicative, à redécouper au point d'étape qui la précède. |

**J4, ligne « refus typés hors du sentier »** (P316), indicative : #194, #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418). **J4, scénarios appariés** : #269 (partie J4 de #88, P564) avec #56 et #89 ; #273 (mémoire du taux neutre, P575, P580).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2). Aucune issue à créer au 20/12/2026. Créations antérieures : historique, partie L, complément du 20/12/2026, § 2, puis partie K.

## 3. Issues hors plan

*Relevé du 20/12/2026, point d'étape après la fusion de la PR #268 et rang 0 de la ligne 16 ter* : **82 issues ouvertes** (`gh api --paginate "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100"`, hors PR, `architect`, 20/12/2026). Ce sont les 79 du relevé précédent, moins #88, #111, #214 et #267, fermées par la fusion de la PR #268, et elles seules (`gh api "repos/…/issues?state=closed&since=2026-12-20T00:00:00Z"` ne rend que ces quatre), plus #269 à #275, nées dans la ligne 16 bis. Aucune PR ouverte au relevé. Relevés antérieurs, lignes des issues fermées et remarques entières : historique, partie L, complément du 20/12/2026, § 3, puis partie K. Remarques condensées ci-dessous.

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
| #110 | Processeur de l'exécuteur en CI | J3-g1 (P60) ; point 1 fait (PR #239, P455) | avec #228 (P418) ; variance du job « Tests » |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295) | option (a) de P82 maintenue |
| #135 | `tab:phases` et levier de taux au J4 | J4 | recoupe #54, #56 |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4 ; crise au J6 | lien #247 |
| #148 | B_Bk, B_CB ≥ 0 sans contrôle sous rachat net | J4, instruction de `monnaie` avant (P178) | inactif au socle |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #155 | Durée d'une partie | avant le J4 (P180) | décisions du mainteneur |
| #156 | Bloc 7 : lecture nette de D_H et D_F hors de la phase 6 | J3-g1 (P212) | critère « identique au bit » |
| #159, #160, #161 | f(π\*_t) deux fois ; contrôles refaits ; i_L·L/n_a et δK/n_a recalculés | J3-g1 (P212) | critère « identique au bit » |
| #164 | δ et consommation de capital fixe ; dividendes dans la valeur ajoutée | hors branche (P214) | née de #92 |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de #130 |
| #177 | Concordance : balise d'un label dans le module de son radical | J3-g2 | question du mainteneur avant |
| #179 | CI : identité au bit de la sortie du script d'état stationnaire | J3-g2 | ↔ #271, P531 |
| #189 | Maquette : sortie dépendante des numéros de ligne du `.tex` | J3-g2, avec #179 (P300) | ↔ #271 |
| #192 | Constats mineurs de la revue finale de la PR #184 | J3-g2a (P316, P326) | avec #204 à #207 |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #226, #227 (P418) |
| #204 | `Calculs.r_alpha` hors du domaine 0 ≤ ζ ≤ 20 | instruction de `monnaie`, décision du mainteneur, puis J3-g2a (P326) | si refus : lignes publiées changées, visa |
| #205, #206 | `superneutralite` : allocation non finie ; division sans garde | J3-g2a (P326) | sortie identique |
| #207 | Fiche de calibration : sondes à dater d'avant #185 | J3-g2a (P326) | annotations datées versées |
| #216 | Mots-clés de fermeture dans les messages de commit | J3-g2a (P366, P384) | d'ici là, vigilance (§ 1) |
| #220 | Banc des bornes sous chocs : doublons, mineurs de la PR #218 | J3-g1 (P385) | avec #250 |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017) | J5 ou J7 (P394) | `etat/` |
| #223 | Bloc 8 : taux directeur négatif durable ; plancher (P181) | avant J4 (P398) | ↔ #88 (point 2), #81, #248 |
| #224 | Bloc 9 : priorité de caisse effective | avant J6 (P399) | `macro` pilote ; restitution par #82 |
| #226, #227 | Résolveur sous E8 RD ; identité cumulée sur son incrément | instruction hors branche, puis J4, « refus typés » (P418) | #226 : `monnaie` ; #227 : `macro`, option (i) ou (ii) |
| #228, #229 | Coût du noyau seul en CI ; hypothèse ε < 1 | J3-g1 (P418) | #229 : option (ii) à confirmer par `macro` |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer | hors plan : relecture intégrale avant le J4 (P452) | créée contre la recommandation d'`architect` |
| #242 | Restitution de la règle de taux | J4, avec #54, #135 | `app-review`, `jeu` |
| #245 | BC3 : ancrage des anticipations distinct du gain d'apprentissage | hors plan ; fiche comparative sur décision du mainteneur (rouvrirait M32) | avec #263 |
| #246 | Coefficient d'Okun du modèle | J4, avec #46 | `macro` |
| #247 | ti → 0 quand l'inflation se désancre de π\* | J4, avec #143 ; instruction de `macro` avant | marque maintenue (P526) ; avec #263 |
| #248 | C219 (v) : identité au bit de M36 rompue à π\* = 0 sous −5 % | avant le J4, avec #223 | défaut masqué à λ_e = 2,5 (P525) |
| #250 | Tests : marque de T2 renvoyée à #163 ; champs d'un arrêt lus avant son type | J3-g1, avec #220 (P497) | `enhancement` |
| #251 | Test zéro, B19 : égalités à 10⁻¹² rompues à échelle effondrée | avant les scénarios du J4 (P498) | ADR 0017 |
| #253 | Outils : compositions de G_r et Γ̄ sur l'ancienne forme | J3-g2a (P520) | avec #192, #179, #189 |
| #254 | Spécification : statut « proposée » de l'encadré des critères J3 | J3-g2b, au passage du J3 (P520) | décision du mainteneur |
| #261, #262 | Outil du ratio de sacrifice (N-a) ; racine à 10 % en régime de baisse (N-b) | #261 : **ligne 16 ter, en cours, `Closes`** (P584) ; #262 : J3-g2a2 (P539) | nit de coalescence de D5 dans #261 (P541) |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **hors plan** : instruction hors branche, `macro` pilote, `monnaie`, `jeu`, avec #247, #245 et #54 | une correction rouvrirait M27 et M28 ; #263 → #266 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que la source répond ; avant la revue de fond de `monnaie` du passage de J3 | P532 ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #270, #271 | Mesures de #241 et de #252 versées dans un outil ; empreinte normalisée de `mesures_longues.py` | **ligne 16 ter, en cours, `Closes`** (P584) | #271 → #270 (empreinte commune) ; #271 ↔ #179, #189, P531 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #274 | Réserves des outils de la ligne 16 bis (M1, m1, m2, r1 à r3, m6) | **ligne 16 ter, en cours, `Closes`** (P584) | P581 ; empreintes `bbcb8535…` → `08c732ba…` et `d024a746…` → `73081702…` republiées (visa P586) |
| #275 | Statut des instabilités 17 et 18 (variantes écartées) | J3-g2a2, avec #262 et #207 (P585) | P576 ; `macro` |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 20/12/2026** (point d'étape après la fusion de la PR #268) :
- **levées** par la fusion de la PR #268 (`bef5b22`) : #88 → #111 ; #267 ↔ #111, #88 ; #214 → remesure de E-7b ; proposition (b) de `docwriter` ↔ #111 ; ligne 16 bis → ligne 16 ter ;
- **ajoutées** : #271 → #270 (empreinte normalisée commune) ; #274 → republication des empreintes `bbcb8535…` et `d024a746…` (P586, faite au rang 5) ; #277 ↔ P569, outils de la ligne 16 bis (P588) ; #278 ↔ #274, M1 (P589) ; ligne 16 ter → J3-g1 (P583) ;
- **maintenues** : #88 → #269 → #89 (P564) ; #88 (point 2) ↔ #223 ; #267 ↔ #56 (l. 2147), désormais porté par #56 ; #271 ↔ #179, #189 et P531 ; #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; commentaire de `jeu` sur #54 ↔ #263 ; #264 → M37, M38 ; et celles des listes du 19/12/2026 et antérieures (historique, partie L, complément du 20/12/2026, § 3, puis partie K) qui ne sont ni levées ni transformées.

## 4. Décisions du mainteneur

M1 à M36, arrêtées du 29/09/2026 au 30/11/2026 : **texte intégral, qui fait foi** : M1 à M34, avec le paragraphe d'introduction (forme canonique `Mn`, décisions de mise en œuvre sans numéro) : historique, partie J, complément du point d'étape après la fusion de la PR #218, § 4 (copié sans modification, P388) ; M35 et M36 : partie J, complément des rangs 0 bis à 3 de la ligne 15 (copié sans modification, P438). Le tableau ci-dessous en est l'index ; ses lignes portent les numéros lus par `outils/concordance_spec_moteur.py` (règle 4). Une décision M-n postérieure garde son texte intégral dans le tableau tant qu'elle n'en est pas sortie.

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
| M28 | 03/10/2026 | Investissement : option S-ζ, règle de financement F | `docs/blocs/investissement.md` § 8 |
| M29 | 03/10/2026 | Contrat des phases : écritures d'état en phase 9 | ADR 0009 |
| M30 | 03/10/2026 | Cible π\*_t variable d'état ; facteur Γ^e | ADR 0010 |
| M31 | 04/10/2026 | Banque commerciale : option C | `docs/blocs/banque.md` § 8 |
| M32 | 04/10/2026 | Banque centrale et anticipations : option C ; C15 défaut connu | `docs/blocs/banque_centrale.md` § 8 |
| M33 | 04/10/2026 | État et dette : option C-HS ; A8 ; M^G\* = m × paiements bruts | `docs/blocs/finances_publiques.md` § 8 |
| M34 | 17/11/2026 | Calibration du socle, table T1 ; #163 avant la démonstration J4 | `docs/blocs/calibration.md` § 7 ; PR #162 |
| M35 | 30/11/2026 | Tolérances du noyau, \|r\| ≤ ε × (S + F), révisant M22 sur son point « tolérances » | ADR 0017 ; ADR 0005, 0014 et 0016 annotés ; #195, #200 |
| M36 | 30/11/2026 | Encaisse visée du Trésor (E8), forme RD, révisant M33 sur « M^G\* = m × paiements bruts » | ADR 0005, point 13, annoté ; #219, #154 ; fiche 9 § 8 |
| M37 | 02/12/2026 | **Réouverture de #163 dans la ligne 15 bis** : la fourchette de w4306 (3,0 à 11,7 %) est à l'échelle d'un trimestre (lecture B de P1) ; la source de λ_e devient L. Ball (1994), tableau 5.3, borne 2,92 % d'une année ; nouvel essai (option (a), critères C1 à C6), nouveau tableau avant / après, nouveau visa ; l'ancien verdict « tenu » (λ_e = 0,30, borne 11,7 %) reste publié (correction prospective) ; M34 inchangée (λ_w·β = 0,36) | § 4, P469 à P475 (texte intégral ci-dessous) ; PR #240, commentaire 7342692836 ; `tab:calibration` |
| M38 | 11/12/2026 | **Lecture du pic de SR_Y^Ball corrigée, λ_e recalé** (#244 ; P515, P516). Correction prospective du point (c) du critère SR_Y^Ball (C1 de M37), **lecture C** : le pic est daté au dernier pas du plateau de l'inflation tendancielle (pas −14, inflation tendancielle égale au glissement stationnaire) ; le dénominateur est le glissement stationnaire moins TI_{t_c} ; la droite de tendance de la production part de ce pas ; le seuil du creux est le glissement stationnaire moins 0,5 Δ ; la lecture B est publiée en robustesse. Règle C3, grille G′ ∪ M, borne de 2,92 % (Ball, 1994, tableau 5.3) et critères C2, C4 à C6 inchangés ; λ_w β = 0,36 (M34 inchangée). **λ_e porté de 2,7 à 2,5 par an** (premier point de G′ qui tient la borne, courbe sans remontée ; marge du point 2,4 publiée : 2,9232 contre 2,92). Le verdict C7 sous M37 (λ_e = 2,7, lecture A, « tenu, non robuste à a_π ×2 et a_I ×2 ») reste publié. Recalibration sur une branche dédiée, avant la ligne 16 (S2, #256) : S1, F2 et C7 republiés, ainsi que les valeurs qui dépendent de λ_e ; nouveau tableau avant / après, nouveau visa. *Annotation du 12/12/2026 (P533, P534 ; PR #260, commentaire 7650231310)* : la raison donnée à l'adoption (« le plateau est le maximum de TI ») est fausse : à λ_e = 2,5, TI culmine au pas −9 (+0,015627 point au-dessus du plateau), bosse créée par le choc lui-même ; **M38 est confirmée** (lecture C, λ_e = 2,5), sous la raison corrigée : la lecture C est une transposition déclarée de Ball, le pic étant le maximum de TI sur les pas dont la fenêtre ne contient que des glissements antérieurs au choc (t ≤ −14, plateau, dernier pas retenu) ; sensibilité à la lettre de Ball (lecture D, pic au pas −9) publiée : λ retenu 2,4. Le texte ci-dessus n'est pas réécrit. | Séance du 11/12/2026 ; texte proposé par `monnaie` (instruction de #244, compte rendu du 11/12/2026, § 1.4), adopté tel quel ; ligne 15 quater (§ 1), #244, #257, #258, #259 |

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

### Décisions P583 et suivantes (point d'étape après la fusion de la PR #268, ligne 16 ter), 20 et 21/12/2026

- **P583** (20/12/2026, réponse du mainteneur en séance, « Approuver la branche »). La ligne 16 ter, J3-g2a1 « outils des mesures », passe **avant** J3-g1 (lignes 17 et 18 du § 2 interverties pour leur ordre d'exécution). Motif (point d'étape d'`architect` du 20/12/2026) : localité (les outils de la ligne 16 bis importent `outils/mesures_longues.py`) ; constat majeur M1 de #274 publié dans la spécification ; J3-g1 ne précède que G1 (J3-g2b), aucune dépendance n'est retirée. Option écartée : J3-g1a « chemin chaud » d'abord (#156, #159, #160, #161).
- **P584** (20/12/2026, même réponse). Périmètre fermé de la ligne 16 ter : #274, #271, #270, #261, dans cet ordre, selon le plan d'`architect` (§ 1).

- **P585** (20/12/2026, réponse du mainteneur en séance, questionnaire, « Oui et lancer rang 1 » ; corps de la PR #276). #275 est placée en J3-g2a2, avec #262 et #207 (circuit 4 : `macro`, puis `docwriter`).
- **P586** (20/12/2026, même séance, « Viser et commiter » ; corps de la PR #276). Visa du tableau avant / après de #274 : empreintes normalisées `bbcb8535…` → `08c732ba…` (outil des trajectoires après choc ; libellé M1 de la racine φ = 0, ζ = 4, θ_G × 0,95, hors de C51) et `d024a746…` → `73081702…` (outil des mesures de linéarisation ; mention « essai, non publié » retirée de l'en-tête, des deux lignes VERDICT et de la ligne BILAN). Verdicts et codes de sortie inchangés. Republiées au rang 5 ; ADR 0008 annoté le 21/12/2026.
- **P587** (20/12/2026, même séance, « Consulter macro puis viser » ; corps de la PR #276). #271 : la règle R271 de `monnaie` est visée après consultation de `macro`. Les deux amendements de `macro` (test C3 renforcé ; note pour `docwriter` sur les lignes « t½/κ (κ < 0,7 … ») ne touchent ni le calcul ni l'empreinte.
- **P588** (20/12/2026, même séance ; corps de la PR #276). Portée de P569 : elle vise aussi les grandeurs issues de LAPACK des outils de la ligne 16 bis. Issue #277 créée sur accord du mainteneur, hors périmètre.
- **P589** (20/12/2026, même séance ; corps de la PR #276). Une racine de C51 refusée par le contrôle de domaine prend le libellé « … ; refusée par le contrôle de domaine ; non classée ». Issue #278 créée sur accord du mainteneur, hors périmètre.
- **P590** (20/12/2026, même séance ; corps de la PR #276). #270, pilotage : groupe (a), propriété de #241, piloté par `macro`, avec `monnaie` consulté pour r̂\* ; groupe (b), paire de #252, piloté par `monnaie`, avec `macro` consulté pour la « Nature de la paire ».
- **P591** (20/12/2026, même séance ; corps de la PR #276). #270, périmètre et lecture : les chiffres de la « Nature de la paire » sont inclus ; 4,2·10⁻¹⁰ se lit en absolu, |U − U^eq|.
- **P592** (20/12/2026, même séance ; corps de la PR #276). #270, D1 : les élasticités à λ_e = 2,7 sont mesurées et la phrase est corrigée par `docwriter` (exception ξ_Λ à η_r ajoutée ; précision « 0,004 et −0,010 à λ_e = 2,7 » ajoutée).
- **P593** (20/12/2026, même séance ; corps de la PR #276). #270, D2 : le critère de `macro` pour le « poids du capital » est fixé avant l'essai.
- **P594** (20/12/2026, même séance ; corps de la PR #276). #270, R1 : lecture A (écart λ\* – paire complexe, inchangé), avec correction prospective de la locution « juste sous elle » (quatre exceptions, à η_r × 2, π̄ = 0 et 2 %) ; aucun verdict ne change. Pas d'issue dédiée : l'échec attendu est levé dans la branche. Une seconde reprise ciblée de `coder` est autorisée, au-delà du plafond d'une reprise.
- **P595** (20/12/2026, même séance ; corps de la PR #276). #270, séquence de levée des échecs attendus visée : `docs:` (texte seul) → `code:` (littéraux `PUBLIE_RACINE_SUIVANTE`, `PUBLIE_SAUF_2_7` ; batterie rouge à ce seul commit, P242 ne couvrant pas ces littéraux) → `tests:` (marques retirées), poussés ensemble. Exécutée : `3d3a396`, `deb33e5`, `6efc445`.
- **P596** (20/12/2026, même séance ; corps de la PR #276). #261 : les trois valeurs de la lecture D (2,9339, 2,8824 et 2,8346 % à λ_e = 2,3, 2,4 et 2,5) sont liées au texte ; le λ retenu (2,4) est produit par `--grille`, sans liaison. Pour D5, le texte et la docstring sont alignés sur le code (position de la racine par rapport à la fenêtre), qui reste inchangé.

**Questions Q1 à Q3 de #261, tranchées par l'expert pilote** (`monnaie`, 21/12/2026, dans son ressort : aucun résultat ni verdict changé, aucune décision du mainteneur requise ; non numérotées) :
- **Q1, plateau de P533** : la clause « TI_{−13} ≠ x_stat » est abandonnée (sur le banc, TI_{−13} = x_stat exactement : le glissement du pas 0 vaut x_stat et le choc n'entre dans les prix qu'au pas 1). P524 et P533 sont inchangées : plateau structurel au pas −14, plateau effectif jusqu'au pas −13. La valeur du pic de la lecture C (x_stat) ne change pas.
- **Q2, contrôle du plateau** : contrôle réel sur les glissements du registre des prix, x_s pour s ∈ [−12 ; −1], comparés à x_stat avec une tolérance déclarée de 1e−9 point ; il remplace le contrôle sur [−27 ; −14], vrai par construction. Commits `4c46a02` (`code:`) et `660170c` (`tests:`), reprise du rang 4.
- **Q3** : « au plus 0,0156 point » est reformulé (0,015627 mesuré à λ_e = 2,5), commit `1ccd215`.

**Points ouverts au 21/12/2026, rang 7 de la ligne 16 ter** :
- instruits par un expert, sans décision du mainteneur (corps de la PR #276 ; `docs/handoff.md`) : #270, D1, question d'`audit` (« écart au plus 1e−3 » plutôt que « identiques à deux décimales sauf » ; effet de seuil d'arrondi, pas une fragilité) ; #261, creux ex-æquo (deux minima voisins égaux ne forment pas de creux local, inégalité stricte, d'où le repli ; lecture de la lettre de Ball documentée, non tranchée) ;
- reportés : « 2,63 % au tour 2 401 » (mémoire de r̂\*) non publié, faute d'une commande du dépôt qui le produise (#273 ou #274) ; P419 (« famille de #195 » de `classer_l_arret`) au point d'étape qui précède J3-g1 ; redécoupage de J3-g1 en J3-g1a et J3-g1b au même point d'étape.

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; critère S1 (J3) tenu sur le moteur (ligne 15, PR #232, `0a80260`, P446) ; C7 calibrée, λ_e = 2,7 sous Ball (1994) (ligne 15 bis, PR #240, `21b0fe5`, M37, P474) ; critère F2 (J3) tenu (ligne 15 ter, PR #249, `338c5b0`, P509) ; **recalibration de λ_e à 2,5 par an** (M38, confirmée sous raison corrigée par P533 ; ligne 15 quater : C7 « tenu, non robuste à a_I ×2 », critère S1 (J3) et critère F2 (J3) rejugés et tenus ; PR #260, `805460d`, 12/12/2026) ; critère S2 (J3) tenu et lignes (s) de I1 jugées (ligne 16, PR #265, `1b771c6`, P557, P561) ; trajectoires republiées (#88, partie J3, #111, #214, #267 ; ligne 16 bis, PR #268, `bef5b22`, 20/12/2026) ; restent G1, H1, les suites des outils et du script (ligne 16 ter en cours, J3-g2a2), le chemin chaud (J3-g1), le budget, les références et le passage (J3-g2b) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau (PR #232 à #260 comprises) et paragraphe d'introduction des renvois : historique, partie L, complément du 20/12/2026, § 7 (ligne de la PR #265 comprise, telle qu'à `bef5b22`), partie K, complément du 19/12/2026, § 7, puis partie J et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-f2c-trajectoires-republiees` | #268 | J3 (ligne 16 bis, J3-f2c « trajectoires republiées ») | **20/12/2026, 10:51:49 UTC, commit de fusion `bef5b22`** (parents `1b771c6`, `cd2a6ff`) | Fermées : #88, #111, #214, #267, et elles seules (10:51:50 à 10:51:51 UTC). 29 commits hors fusion (3 `code:`, 5 `tests:`, 21 `docs:` ; `git rev-list --count --no-merges 1b771c6..cd2a6ff`), sans fusion de `main`. Aucun fichier de `src/` modifié (`git diff --stat 1b771c6 bef5b22 -- src/` vide). Issues nées dans la branche : #269 à #275. Fiche à la fusion : historique, partie L. |
| `claude/j3-f2b-vitesses-arrivees` | #265 | J3 (ligne 16, J3-f2b « vitesses et arrivées ») | **19/12/2026, 14:29:03 UTC, commit de fusion `1b771c6`** (parents `805460d`, `bcb6738`) | Fermées : #256, #211, #252, #114, et elles seules (14:29:04 à 14:29:06 UTC). 24 commits hors fusion (3 `code:`, 3 `tests:`, 18 `docs:` ; `git rev-list --count --no-merges 805460d..bcb6738`), sans fusion de `main`. Aucun fichier de `src/` modifié (`git diff --stat 805460d 1b771c6 -- src/` vide). Résultats : critère S2 (J3) tenu à π̄ = 2 % (3 598 statuts sur 3 598, P557) ; E-8b « nouveau palier » à H = 7 943, ē(H) = +0,740110 point (P545, P557) ; lignes (s) de I1 tenues, ou renvoyées par clause à #267 (P561) ; ligne 8-5 « non déterminant » (P562) ; réserve (c) de #252 (P558, P559). Outil `outils/mesures_longues.py` : sortie `--strict` identique à l'octet sur `4bb5497`, `e51d470` et `5f9d8e4`, SHA-256 interne `3f854ec39aad002db480b4fdd0268ff2da439cb7a7fedbc506fc8edb37f3d4c3`. Décisions P538 à P562. Fable : 0 sur 3. CI verte à `bcb6738` (4 contrôles ; « Tests » 13 min 47 s, 12:21:03 → 12:34:50 UTC) et sur `main` à `1b771c6` (4 contrôles ; « Tests » 9 min 42 s, 14:29:20 → 14:39:02 UTC). Fiche à la fusion : historique, partie K. Handoff de fin : `bcb6738`. Issues nées : #266 (P550), #267 (P561). |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Ligne du 19/12/2026 et compteur Fable de la ligne 16 bis : historique, partie L, complément du 20/12/2026, § 8 ; lignes du 01/12/2026 et du 11/12/2026, compteurs Fable des lignes 15 bis à 16 : partie K, complément du 19/12/2026, § 8 ; lignes antérieures : « Lecture des renvois ».

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 20/12/2026 | Point d'étape après la fusion de la PR #268 et plan de la ligne 16 ter / `architect` / Opus, effort `medium` / point d'étape périodique (routine, `routage.md` § 3) ; critères signalés : réordonnancement des lignes, changement d'un résultat publié (#274, M1) ; seuil du § 4.3 non atteint / `revue requise`, P583 et P584 rendues le jour même, P585 et P586 en attente / Fable 0, reporté sur la ligne 16 ter (§ 1). |

Compteur Fable : ligne 16 bis à sa fusion, **1 sur 3** (lecture de ρ_b, P572 ; historique, partie L) ; ligne 16 ter, au 20/12/2026, rang 0 : 0 sur 3.

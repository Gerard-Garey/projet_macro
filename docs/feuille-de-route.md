# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76, plafond de 60 ko) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à L et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 21/12/2026, rang 8 de la ligne 16 quater (`architect`), branche à `db48abf`, PR brouillon #279 : rangs 0 à 7 faits (§ 1), **P607, P608** (§ 4). `main` = `09c6913` (§ 7). Précédentes : rangs 0 et 1 (P597 à P606), texte à `629ba64` ; tête condensée au rang 0 (P76, P570) : historique, partie M ; antérieures : parties M à A.

## 1. Branche de travail en cours

**Ligne 16 quater, J3-g2a2 « instabilités et maquette »** — `claude/j3-g2a2-instabilites-et-maquette`, créée le 21/12/2026 par la session depuis `main` = `09c6913` (fusion de la PR #276) ; PR brouillon #279. Plan : point d'étape d'`architect` du 21/12/2026 ; ordre et périmètre approuvés par le mainteneur (**P597**). La ligne passe avant J3-g1 (P597) : les préalables de J3-g1 (P419, « famille de #195 » de `classer_l_arret` ; #229, option (ii) à confirmer par `macro`, P418) ne sont pas instruits. Ligne 16 ter, fusionnée : § 7 ; sa fiche à la fusion : historique, partie M.

**Périmètre**, fermé, cinq issues, dans cet ordre ; dans le corps de la PR, une ligne `Closes` par issue :
- **#275** (statut « mesuré en maquette » des instabilités 17 et 18, variantes écartées du moteur : forme durable du statut dans `tab:instabilites` et règle de réintroduction qui leur est applicable ; P576, P585) : `Closes` ;
- **#192** (constats mineurs 1 à 5 de la revue finale de la PR #184 : étiquettes de ζ d'`outils/etat_stationnaire.py` ; valeur d'origine « 1,0415 » jamais contrôlable et cause « sans objet » écrasée par « origine » dans `outils/maquette_conjointe.py` ; publication « sans verdict » de `_premier_ecart_d_un_point` ; docstring de `tests/unitaires/test_menages.py`) : `Closes` ;
- **#262** (partie réelle de la racine à π̄ = 10 % en régime de baisse, à côté de celle du régime de hausse, dans `sec:banque_centrale-conditions` ; réserve R-a de `macro` ; relevé hors de l'exception P242, P529) : `Closes` ;
- **#278** (libellé « … ; refusée par le contrôle de domaine ; non classée » d'une racine de C51 refusée, `lignes_phi_nul` d'`outils/trajectoires_apres_choc.py` ; P589) : `Closes` ;
- **#207** (fiche de calibration : sondes faites par `calculer` sur des variantes, à dater d'avant #185 ; annotations datées, la fiche décidée (M34) ne se réécrit pas) : `Closes`.

Rien d'autre : tout ajout demande l'accord du mainteneur et se note dans la PR. **Hors périmètre** : #253, #204, #205, #206, #277 (J3-g2a3, indicative, P598 ; #204 en instruction hors branche, P599) ; #216 (point 1 en correctif rapide hors branche, point 2 en J3-g2b, P598) ; J3-g1 (§ 2) ; #179, #177, #189, #254 (J3-g2b) ; #272 (hors branche, échec attendu ; commentaire P600) ; #269, #273 (J4).

**Experts** :
- **#275** : `macro`, **expert pilote** (P576, P585) ; `monnaie` consulté (auteur du texte provisoire versé par la PR #268) ;
- **#192** : `macro`, expert pilote des points 2 et 3 (maquette conjointe) et de l'argument du point 5 (monotonie du coefficient en π\*, si la docstring le cite) ; points 1 et 4 techniques ;
- **#262** : `macro` établit la phrase et la grandeur ; `monnaie`, pilote du bloc 8, les valide (définition, régime, π̄, décimales) ;
- **#278** : `macro`, expert pilote (P589 ; lecture du rang 1 de la ligne 16 ter) ;
- **#207** : `monnaie` pour la l. ~1206 (§ 4, #130) ; `macro` pour les l. 668, 701 et 1895 (§ 3, #55 ; § 6, #45) ; chacun écrit son annotation, la session la verse ;
- `jeu` : non déclenché (aucun levier, indicateur ni restitution ne change) ;
- désaccord entre `macro` et `monnaie` : le mainteneur tranche.

| Rang | Issue | Travail | Agent, fiche | Circuit ; domaine | Effet attendu ; point d'arrêt |
|---|---|---|---|---|---|
| 0 | — | Point d'étape, plan, P597 à P601, partie M de l'historique et condensation de la tête (P76, P570) | `architect` ; session (commits) | — ; `docs:` | aucun |
| 1 | #275, #192 | **Lectures avant le code.** #275 : forme durable du statut des lignes 17 et 18, statut distinct ou non dans `tab:instabilites`, règle de réintroduction « sans fait nouveau et test », texte proposé pour `docwriter`. #192 : option du point 2 (remesurer la valeur d'origine sous ses propres entrées, ou écrire que seule la présence du jumeau est contrôlée), forme du point 3 (cause mesurée citée par `juger_origines`), argument du point 5 | `macro` ; `monnaie` consulté sur #275 | 4 (#275) et 2 (#192) ; avis | aucun ; si #275 crée un statut distinct dans `tab:instabilites` : décision du mainteneur avant le rang 6 |
| 2 | #192 | Points 1 à 5 selon la lecture du rang 1, un test par point (point 1 : variante à ζ = 4 ; point 4 : arrêt au pas 0 publié « non mesurable / fenêtre censurée » avec `arret`) | `coder` → `audit` | 3 ; `code:`, puis `tests:` | SHA `90b4f184…` inchangé (le point 1 ne touche que les variantes) ; sortie de la maquette identique, sauf une ligne que l'option du point 2 ou 3 change : tableau avant / après, visa de `macro` |
| 3 | #262 | Grandeur fixée par `macro` et validée par `monnaie` ; relevé ajouté dans `outils/maquette_conjointe.py` et test de liaison au texte en échec attendu strict renvoyant à #262 | `macro` → `coder` → `audit` | 2 ; `code:`, puis `tests:` | aucun résultat ne change : valeur déjà calculée (racine 0,997444 − 0,002949 i, ligne « π̄ = 10 % baisse » de la sortie à `09c6913`, à remesurer) ; une ligne de relevé ajoutée, les autres identiques |
| 4 | #278 | Libellé de P589 dans la branche `except es.HorsDomaine` de `lignes_phi_nul`, test direct (racine refusée → « refusée … ; non classée », sans « non attractif ») | `coder` → `audit` ; `macro` consulté | 3 ; `code:`, puis `tests:` | sortie `--strict` identique à l'octet, empreinte normalisée `08c732ba…` (le cas n'y figure pas) |
| 5 | #207 | Annotations datées (« mesure faite par `calculer` avant #185 ; depuis, le relevé ne porte que sur la table de référence, voir `publier` ») ; réponse à « un refus sur variante perdu par `calculer` doit-il rester mesuré ailleurs ? » (si oui : issue proposée, accord du mainteneur) | `monnaie`, `macro` (texte) ; session (versement) | 4 ; `docs:` | aucun |
| 6 | #275, #192, #262, #278 | `docwriter`, un seul passage (règle 9), un commit `docs:` par issue touchée, dans l'ordre du périmètre ; le commit `tests:` qui retire la marque de #262 suit immédiatement le sien | `docwriter` ; validation : `macro`, `monnaie` | règle 9 ; `docs:` | valeur de #262 publiée une fois ; phrase du § « Racine (condition C51) » (#278) |
| 7 | toutes | Revue finale complète (règle 10), puis `/code-review` | `audit` (`app-review` non déclenché) | — | corrections revues sur leur diff |
| 8 | — | Consignation ; handoff en dernier commit ; `controle_handoff.sh` ; CI ; sortie du brouillon ; fusion | `architect` ; session ; mainteneur | `docs:` | vérifier que #275, #192, #262, #278 et #207 sont fermées, et elles seules |

**État** : 0 : `5f16af6`. 1 : lecture de `macro`, consultations de `monnaie` et `macro`, relance ciblée de `monnaie` (R271) ; P602 à P606, `629ba64`. 2, #192 : `fa45799`, `eaf1d39` (une reprise). 3, #262 : `1abc0d3`, `d4c46f5` (une reprise : constat majeur d'`audit`). 4, #278 : `6d4001d`, `ea516fa`. 5, #207 : `ed866b8`. 6, `docwriter` : #275 `eafd1ba`, #262 `cc007e4` puis `c1ad7fb` (marque levée), #278 `17f473f`, #192 rien à changer ; visé sans réserve (`macro`, `monnaie`). 7 : revue finale d'`audit` à `17f473f`, conforme avec réserves (M1, P607 ; m1 à m5), `/code-review` sans constat important ; corrections `674a002` (m4), `94686e0`, `db48abf` (m1 à m3), conformes sur leur diff. **Fin** (`audit`, `17f473f`) : unitaires 2700 passed, 2 skipped, 3 xfailed ; invariants 1064 passed, 3 skipped, 5 xfailed ; concordance et matrices « Aucun écart » ; `90b4f184…`, `08c732ba…`, `73081702…`, `--motifs-m27` `6065a0e6…` inchangés ; S1 `425bdafa…` remesurée (1re fois sur la branche) ; maquette `279626d1…` (P607) ; P366 vide ; `src/` intact ; « Tests » à `17f473f` 14 min 22 s (base 10 min 58 s ; exécuteur : invariants à code identique 7 min 21 s → 10 min 31 s).

**Ordre et changements de résultats** : aucun commit ne change la trajectoire du moteur. Le rang 1 précède tout code (lectures de fond de #275 et des points 2, 3 et 5 de #192). #192 précède #262 : même module, `outils/maquette_conjointe.py`, et une base de comparaison de la sortie par rang. #278 est indépendante ; #275 et #207 sont documentaires. Résultats publiés changés : #262 (valeur nouvelle publiée, calcul inchangé) ; #192 si l'option du point 2 remesure la valeur d'origine ; un tableau avant / après et un commit `docs:` par issue.

**Critères d'acceptation** (écrits avant l'essai) :
1. **Commun** : aucun fichier de `src/` modifié ; SHA-256 de la sortie d'`outils/etat_stationnaire.py` `90b4f184…` (remesuré le 21/12/2026 sur `09c6913`) ; verdicts du test zéro, du critère S1 (J3), du critère F2 (J3) et du critère S2 (J3) inchangés ; empreinte normalisée de l'outil de S1 `425bdafa…` ; empreintes normalisées `08c732ba…` (`outils/trajectoires_apres_choc.py --strict`, code 0) et `73081702…` (`outils/mesures_de_linearisation.py --strict`, code 1, ligne 4 non tenue, #272) inchangées (remesurées le 21/12/2026) ; sortie d'`outils/maquette_conjointe.py` (SHA-256 `86d364cb…`, 506 lignes, code 0, mesurée le 21/12/2026 sur `09c6913`) changée par les seules lignes que nomment les rangs 2 et 3, chacune à un tableau avant / après, code de sortie inchangé ; marques d'échec attendu inchangées hors celles que la branche pose et retire ; contrôle P366 vide contre `origin/main` ; job « Tests » sous 15 min, au plus 30 s ajoutées par rang (P455).
2. **#275** : statut des lignes 17 et 18 sous une forme qui ne promet aucune remesure sur le moteur ; règle de réintroduction énoncée ; aucune variante écartée réintroduite dans `src/`.
3. **#192** : chaque point (1 à 5) traité par un code et un test, ou par un renvoi nommé ; la valeur d'origine « 1,0415 » soit contrôlée sous ses propres entrées, soit déclarée non contrôlée (seule la présence du jumeau l'est) ; la cause mesurée « sans objet » citée par `juger_origines`.
4. **#262** : valeur produite par `outils/maquette_conjointe.py` et liée au texte par un test ; régime, π̄ et décimales déclarés.
5. **#278** : libellé de P589 produit par `lignes_phi_nul` sur une racine refusée, vérifié par un appel direct.
6. **#207** : aucune phrase de `docs/blocs/calibration.md` ne décrit au présent un comportement de `calculer` démenti par la tête ; annotations datées, texte d'origine intact.

**Conditions d'arrêt** (rapport au mainteneur avant tout commit) : le besoin de modifier `src/` ou la sortie d'`outils/etat_stationnaire.py` ; une ligne de la sortie de la maquette changée hors des rangs 2 et 3, ou son code de sortie ; une empreinte `08c732ba…` ou `73081702…` qui change ; un verdict publié qui change ; une lecture de #275 qui demanderait de remettre une variante écartée dans le code ou de rouvrir une décision M-n ; une seconde reprise `coder` → `audit` sur une issue ; le job « Tests » au-delà de 15 min à deux mesures (P360, P391) ; Fable au-delà de 3.

**Visas** : rang 1, #275 : mainteneur si un statut distinct est créé, sinon `macro` ; rang 2, `macro` (toute ligne de la maquette changée) ; rang 3, `macro` et `monnaie` (grandeur) ; rang 4, `macro` (conformité à P589) ; rang 5, `macro` et `monnaie` (leur texte) ; rang 6, `macro` et `monnaie`.

**Sortie du brouillon** (ADR 0018) : rangs 0 à 7 faits ; consignation du rang 8, puis handoff en dernier commit ; `bash .claude/outils/controle_handoff.sh origin/claude/j3-g2a2-instabilites-et-maquette` au statut 0, sortie citée dans la PR ; CI verte sur le commit du handoff ; contrôle P366 vide ; fusion par le mainteneur en commit de fusion.

**Vigilance** : celle de la ligne 16 ter, reconduite (historique, partie M) : `git stash` interdit ; aucun mot-clé de fermeture dans un message de commit, pas même nié (#216, P366), ni dans le corps de la PR du correctif rapide de #216 (point 1, P598), qui ne ferme pas #216 ; « critère S1 (J3) », « critère S2 (J3) » et « critère F2 (J3) » dans les issues et les PR (P456) ; la passation ne se publie pas en commentaire de PR (ADR 0018) ; #192 et #262 touchent le même fichier : un rang à la fois, sortie de la maquette remesurée à chaque rang.

**Escalades, relances et arrêts** (détail : lignes de la PR) : rang 0 par `architect` (Opus, effort `medium`), point d'étape hors branche le 21/12/2026 (§ 8), puis écriture du rang 0 sur la branche ; relais du rang 1 perdu par un redémarrage du conteneur, récupéré dans la transcription ; second redémarrage pendant la revue finale, résultat récupéré. Compteur Fable : 0 sur 3.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau (dont la ligne 16 ter à sa fusion) et paragraphes de renvoi : historique, partie M, complément du 21/12/2026, § 2, puis partie L, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune. Redécoupage de J3-g2a (P326) réalisé en trois lignes : 16 ter (fusionnée), 16 quater (en cours) et J3-g2a3 (indicative, P598).

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 16 quater | J3-g2a2 « instabilités et maquette » `claude/j3-g2a2-instabilites-et-maquette`, **en cours depuis le 21/12/2026** (plan au § 1 ; P597) | #275, #192, #262, #278, #207 (chacune `Closes`) | Suite de J3-g2a, avant J3-g1 (P597). Motifs : même module (`outils/maquette_conjointe.py` : points 2 et 3 de #192, #262) ; statuts et annotations de fond documentaires (#275, #207) ; libellé d'outil (#278, P589). Moteur inchangé ; SHA `90b4f184…` inchangé. |
| à fixer | J3-g2a3 « suites du script et empreintes LAPACK », **indicative** (P598) | #253, #204 (option A, P602), #205, #206, #277 | Une seule republication du SHA de l'état stationnaire et des empreintes LAPACK (P598) : #253 (compositions de G_r et Γ̄ sur l'ancienne forme), #204 (domaine ]0 ; 1 000] déclaré, P602), #205 et #206 (`superneutralite`, sortie identique), #277 (portée de P569, P588 ; R271 étendue, P603). Ordre par rapport à J3-g1 : fixé au point d'étape qui suit la ligne 16 quater. |
| 17 | J3-g1 « chemin chaud » | #110, #159, #160, #161, #156, #220 (P385), #228, #229 (P418), #250 (P497) | **Après la ligne 16 quater (P597).** Forme du code sans changement de résultat (critère « identique au bit ») ; avant G1, qui mesure le coût final. Point 1 de #110 fait (P455, PR #239). #229 : option (ii) à confirmer par `macro` avant J3-g1 (P418). Maintien ou retrait de la « famille de #195 » de `classer_l_arret` décidé au point d'étape qui précède J3-g1 (P419). À redécouper à ce point d'étape (proposition du 20/12/2026 : J3-g1a, #156, #159, #160, #161, puis J3-g1b, #110, #228, #220, #250, #229). |
| 18 | J3-g2b « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #216 point 2 (script de CI, P598) ; #254 au passage du J3 (P520) | Dix exécutions, premières références, passage de J3. Liste indicative, à redécouper au point d'étape qui la précède. #192, #204 à #207, #253, #262 sorties vers 16 quater et J3-g2a3 (P597, P598) ; #216 point 1 en correctif rapide (P598). |

**J4, ligne « refus typés hors du sentier »** (P316), indicative : #194, #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418). **J4, scénarios appariés** : #269 (partie J4 de #88, P564) avec #56 et #89 ; #273 (mémoire du taux neutre, P575, P580).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2b). Aucune issue à créer au 21/12/2026 (P601 : la question R271 rejoint #277). Créations antérieures : historique, partie M, complément du 21/12/2026, § 2, puis partie L.

## 3. Issues hors plan

*Relevé du 21/12/2026, point d'étape après la fusion de la PR #276 et rang 0 de la ligne 16 quater* : **80 issues ouvertes** (`gh api --paginate "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100"`, hors PR, `architect`, 21/12/2026). Ce sont les 82 du relevé précédent, moins #274, #271, #270 et #261, fermées par la fusion de la PR #276, et elles seules (`gh api "repos/…/issues?state=closed&since=2026-12-20T12:00:00Z"` ne rend que ces quatre, et la PR #276), plus #277 et #278, créées le 20/12/2026 sur accord du mainteneur (P588, P589). Aucune PR ouverte au relevé. Relevés antérieurs, lignes des issues fermées et remarques entières : historique, partie M, complément du 21/12/2026, § 3, puis partie L. Remarques condensées ci-dessous.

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
| #179 | CI : identité au bit de la sortie du script d'état stationnaire | J3-g2b, avec #216 point 2 (P598) | empreinte normalisée de #271 en place (P587) ; ↔ #277 |
| #189 | Maquette : sortie dépendante des numéros de ligne du `.tex` | J3-g2b, avec #179 (P300) | ↔ #262 (relevé ajouté dans la maquette, ligne 16 quater) |
| #192 | Constats mineurs de la revue finale de la PR #184 | **ligne 16 quater, en cours, `Closes`** (P597) | points 2, 3 et 5 lus par `macro` au rang 1 ; ↔ #262 (même fichier) |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #226, #227 (P418) |
| #204 | `Calculs.r_alpha` hors du domaine 0 ≤ ζ ≤ 20 | J3-g2a3 (option A : déclarer, P602) | instruite par `monnaie` (P599) |
| #205, #206 | `superneutralite` : allocation non finie ; division sans garde | J3-g2a3, indicative (P598) | sortie identique |
| #207 | Fiche de calibration : sondes à dater d'avant #185 | **ligne 16 quater, en cours, `Closes`** (P597) | annotations écrites par `monnaie` et `macro`, versées par la session |
| #216 | Mots-clés de fermeture dans les messages de commit | point 1 : correctif rapide `claude:` hors branche, sans `Closes` ; point 2 (script de CI) : J3-g2b, avec #179 (P598) | d'ici là, vigilance (§ 1) |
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
| #253 | Outils : compositions de G_r et Γ̄ sur l'ancienne forme | J3-g2a3, indicative (P598) | republication unique du SHA de l'état stationnaire (P598) |
| #254 | Spécification : statut « proposée » de l'encadré des critères J3 | J3-g2b, au passage du J3 (P520) | décision du mainteneur |
| #262 | Racine à 10 % en régime de baisse (N-b) | **ligne 16 quater, en cours, `Closes`** (P597) | `macro`, puis `monnaie` (bloc 8) ; ↔ #192 |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **hors plan** : instruction hors branche, `macro` pilote, `monnaie`, `jeu`, avec #247, #245 et #54 | une correction rouvrirait M27 et M28 ; #263 → #266 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que la source répond ; avant la revue de fond de `monnaie` du passage de J3 | P532 ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #275 | Statut des instabilités 17 et 18 (variantes écartées) | **ligne 16 quater, en cours, `Closes`** (P597) | P576, P585 ; `macro` ; #280 née (P605) |
| #277, #278 | Empreinte normalisée des grandeurs LAPACK des outils de la ligne 16 bis (portée de P569) ; libellé d'une racine de C51 refusée | #277 : J3-g2a3, indicative (P598) ; #278 : **ligne 16 quater, en cours, `Closes`** (P597) | P588, P589 ; R271 étendue, visée (P601, P603) |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 21/12/2026** (point d'étape après la fusion de la PR #276) :
- **levées** par la fusion de la PR #276 (`09c6913`) : #271 → #270 ; #274 → republication des empreintes `bbcb8535…` et `d024a746…` (faite, P586) ; #278 ↔ #274, M1 (P589 en tient lieu) ; ligne 16 ter → J3-g1 ;
- **transformées** : #271 ↔ #179, #189 et P531 devient #277 ↔ #179 (empreinte normalisée de R271 en place, P587 ; #277 en étend la portée, P588) ; #261, #262 → J3-g2a devient #262 → ligne 16 quater ;
- **ajoutées** : ligne 16 quater → J3-g1 (P597) ; #192 → #262 (même fichier, `outils/maquette_conjointe.py`, rangs 2 puis 3) ; #262 ↔ #189 (relevé ajouté dans la maquette) ; #275 (rang 1) → rang 6 (statut, décision possible du mainteneur) ; instruction de #204 (P599) → J3-g2a3 ; #253, #204, #205, #206, #277 → une seule republication du SHA de l'état stationnaire et des empreintes LAPACK (P598) ; question R271 (t½, κ, P) → #277 (P601) ; #216 point 2 ↔ #179 (J3-g2b, P598) ;
- **maintenues** : #88 → #269 → #89 (P564) ; #88 (point 2) ↔ #223 ; #267 ↔ #56 (l. 2147), porté par #56 ; #277 ↔ P569, outils de la ligne 16 bis (P588) ; #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; commentaire de `jeu` sur #54 ↔ #263 ; #264 → M37, M38 ; et celles des listes du 20/12/2026 et antérieures (historique, partie M, complément du 21/12/2026, § 3, puis parties L et K) qui ne sont ni levées ni transformées.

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

### Décisions P583 à P596 (ligne 16 ter), 20 et 21/12/2026 (index)

Texte : historique, partie M, complément du 21/12/2026, § 4 (copié sans modification de la tête à `09c6913`, avec les questions Q1 à Q3 de #261 tranchées par `monnaie` et les points ouverts du 21/12/2026), en vigueur. Rappels : P583 (ligne 16 ter avant J3-g1) ; P584 (périmètre de la ligne 16 ter) ; P585 (#275 en J3-g2a2) ; P586 (visa des empreintes de #274) ; P587 (règle R271 visée) ; P588 (portée de P569, #277) ; P589 (libellé d'une racine de C51 refusée, #278) ; P590 à P595 (#270 : pilotage, lectures, séquence de levée des échecs attendus) ; P596 (lecture D de #261 liée au texte) ; Q1 à Q3 de #261 (plateau de P533, contrôle du plateau sur [−12 ; −1], « au plus 0,0156 point » reformulé).

### Décisions P597 et suivantes (point d'étape après la fusion de la PR #276, rang 0 de la ligne 16 quater), 21/12/2026

Source : **questionnaire de séance du 21/12/2026** (questions de la session, réponses du mainteneur relevées mot pour mot), sur le point d'étape d'`architect` du même jour.
- **P597** (Q1) : question « Périmètre de la prochaine branche (J3-g2a2, « instabilités et maquette ») : architect propose cinq issues dans cet ordre — #275 (statut des instabilités 17 et 18), #192 (constats mineurs de la maquette), #262 (racine à 10 % en régime de baisse), #278 (libellé d'une racine de C51 refusée), #207 (annotations datées de la fiche de calibration) — et la place avant J3-g1 (chemin chaud), dont les préalables P419 et #229 ne sont pas instruits. Quel choix ? » ; réponse « **Tel quel (Recommandé)** ». Effet : ligne 16 quater, `claude/j3-g2a2-instabilites-et-maquette`, périmètre fermé et rangs 1 à 5 dans cet ordre (§ 1) ; J3-g1 après elle (§ 2).
- **P598** (Q2) : question « Reste de J3-g2a et #216 (mots-clés de fermeture) : architect propose J3-g2a3 indicative = #253, #204, #205, #206, #277 (une seule republication du SHA de l'état stationnaire et des empreintes LAPACK), et pour #216 le point 1 en correctif rapide (CLAUDE.md) et le point 2 (script de CI) en J3-g2b avec #179. Quel choix ? » ; réponse « **Approuver les deux (Recommandé)** ». Effet : ligne J3-g2a3 indicative (§ 2) ; #216 point 1 en correctif rapide `claude:` hors branche (PR sans `Closes`, #216 reste ouverte), point 2 en J3-g2b.
- **P599** (Q3) : question « Faire instruire dès maintenant, hors branche, l'issue #204 (domaine de ζ de r_alpha : déclarer ou refuser l'extension 0 ≤ ζ ≤ 20) par l'expert monnaie, pour que vous puissiez trancher avant J3-g2a3 ? » ; réponse « **Oui (Recommandé)** ». Effet : instruction lancée par la session le 21/12/2026 ; décision du mainteneur avant J3-g2a3.
- **P600** (Q4, « Points en attente du handoff : lesquels autorisez-vous ? ») : choix « **Commentaires #272 et #274** ». Effet : commentaires de la session postés le 21/12/2026 à 09:10 UTC (7907173332 sur #272, 7907173724 sur #274), qui signalent l'empreinte citée `d024a746…` devenue `73081702…` (P586).
- **P601** (Q4, même question) : choix « **R271 jointe à #277** » et « **#270 D1 et #261 restent ouverts** ». Effet : la question d'`audit` sur R271 (t½, κ et P lus sur des valeurs propres LAPACK, laissés tels quels dans l'empreinte normalisée de `mesures_longues.py`) est jointe à #277, sur avis de `monnaie`, plutôt qu'une issue nouvelle ; commentaire de `monnaie` posté par la session le 21/12/2026 (#277, commentaire 7907330053 : extension proposée à t½, P, κ_b, κ_c et à la ligne E-8b, à viser par le mainteneur) ; #270 D1 et le creux ex æquo de #261 restent des points ouverts.

- **P602** (21/12/2026, questionnaire de séance, « Issue #204 […] Quelle option retenez-vous ? ») : choix « **A : déclarer (Recommandé)** ». Effet : domaine ]0 ; 1 000] déclaré pour les seules mesures de sensibilité de la forme fermée (contrôle dans `mesure_alpha`, refus `HorsDomaine` pour ζ ≤ 0, > 1 000, nan, inf), spécification : ζ > 20 sans trajectoire du moteur ; `controler_domaine` inchangé ; sortie d'`outils/etat_stationnaire.py` identique à l'octet (`90b4f184…`) ; mise en œuvre en J3-g2a3 (critère de `monnaie`, instruction du 21/12/2026).
- **P603** (même questionnaire, extension de R271) : choix « **Consulter macro d'abord** », puis (second questionnaire du 21/12/2026) « **Viser (Recommandé)** » sur la règle consolidée par `macro` (amendements A1 : E-8b reste brut, sans LAPACK ; A2 : signe et jetons non numériques) et `monnaie` (relance ciblée, accord). Texte visé : commentaire 7908072950 sur #277 ; mise en œuvre en J3-g2a3 ; empreinte `2e0510d4…` republiée.
- **P604** (même questionnaire, « architect a ajouté trois précisions au plan approuvé ») : choix « **Accepter les trois** » : au rang 1, `macro` confirme l'argument de monotonie du point 5 de #192 ; visa du mainteneur avant le rang 6 si #275 crée un statut distinct ; `monnaie` valide la grandeur relevée par #262.
- **P605** (second questionnaire, « Instabilité 18 (#275) […] Comment traiter la republication ? ») : choix « **Issue séparée (Recommandé)** ». Effet : issue #280 créée le 21/12/2026 (chiffres de la ligne 18 publiés à la calibration de `50daa4c`, non reproduits à T1 ; levier sur p K^vol stable au socle, 0,9971 ; fait nouveau éventuel au regard de M28 à dire par le mainteneur), hors périmètre ; #275 la cite.
- **P606** (second questionnaire, « Texte de #275 pour docwriter ») : choix « **Approuver** ». Texte approuvé pour le rang 6 (lecture de `macro`, rang 1 ; amendements de `monnaie`) : aucune catégorie nouvelle dans `tab:instabilites` (visa de P604 sans objet) ; définition de « mesuré en maquette » : « \emph{mesuré en maquette}, produit par une maquette de l'instruction v3, hors du moteur : c'est un résultat du modèle, non un fait du moteur. Les lignes 17 et 18 portent sur des variantes écartées, sorties du code (aucun drapeau de mode, \S\ref{sec:ecartees}) : le moteur ne les exécute pas et ne les remesurera pas ; leurs chiffres ne se reproduisent que par les maquettes : \code{outils/maquette_conjointe.py} pour la ligne 17, à la calibration en vigueur, dont le relevé les compare au texte à chaque exécution ; pour la ligne 18, cette maquette et la contre-épreuve \code{outils/contre_epreuve_financement.py}, deux écritures indépendantes concordantes entre elles (\nolinkurl{tests/unitaires/test_concordance_maquettes.py}), dont les chiffres publiés datent de la calibration du commit \texttt{50daa4c} et restent à republier à la calibration en vigueur (issue \#280). Une telle variante ne se réintroduit dans le moteur que sur un fait nouveau, c'est-à-dire une mesure, en maquette ou sur le moteur, qui contredit le motif de l'écart publié au \S\ref{sec:ecartees}, et par une décision du mainteneur qui rouvre la décision qui l'a écartée (M27 pour la ligne 17, M28 pour la ligne 18) ; le test qui l'accompagne mesure sur le moteur la boucle qu'elle déstabilisait, dans la configuration où la maquette la trouvait explosive, sous un critère écrit avant l'essai. » ; cellule de statut de la ligne 18 complétée par « ; chiffres de la calibration du commit \texttt{50daa4c}, non reproduits à la calibration en vigueur (issue \#280) ». Hypothèse à vérifier par `docwriter` : la contre-épreuve « concordante au quatrième chiffre » de la ligne 17 est historique (calibration indicative).

- **P607** (questionnaire de séance, constat M1 de la revue finale) : choix « **Prendre acte (Recommandé)** ». Effet : accepté, le décalage de 24 lignes de la sortie d'`outils/maquette_conjointe.py`, par la seule colonne « calibration.md:N » (2313 → 2321, 2458 → 2466, 2480 → 2488 ; valeurs et verdicts identiques ; défaut #189), dû aux annotations de #207 (`ed866b8`), hors des rangs 2 et 3 du critère 1. Chaîne : `86d364cb…` (`09c6913`) → `1b3ce2ac…` (rang 2) → `0cd1a947…` (rang 3) → `fff0ba68…` (#207) → `279626d1…` (#262 publié, tête).
- **P608** (même questionnaire) : choix « **Oui, commenter #277** ». Effet : fragilité d'arrondi de la partie réelle publiée en hausse à 10 % (0,9974445052, à 5,2·10⁻⁹ du seuil 0,997444/0,997445) signalée sur #277, commentaire 7911289078.

**Points ouverts au 21/12/2026, rang 8 de la ligne 16 quater** :
- instruits par un expert, sans décision du mainteneur (P601) : #270, D1 ; #261, creux ex æquo ; texte entier : historique, partie M, complément du 21/12/2026, § 4 ;
- à mettre en œuvre en J3-g2a3 : P602 (#204), P603 (#277) ;
- à faire par la session : correctif rapide de #216, point 1 (P598), non fait ;
- hors périmètre, à trier : #280 (ligne 18, P605) ;
- reportés : « 2,63 % au tour 2 401 » (mémoire de r̂\*) non publié, faute d'une commande du dépôt qui le produise (#273) ; P419 (« famille de #195 » de `classer_l_arret`) et redécoupage de J3-g1 en J3-g1a et J3-g1b au point d'étape qui précède J3-g1 ; ordre de J3-g2a3 par rapport à J3-g1 au point d'étape qui suit la ligne 16 quater.

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; critère S1 (J3) tenu sur le moteur (ligne 15, PR #232, `0a80260`, P446) ; C7 calibrée, λ_e = 2,7 sous Ball (1994) (ligne 15 bis, PR #240, `21b0fe5`, M37, P474) ; critère F2 (J3) tenu (ligne 15 ter, PR #249, `338c5b0`, P509) ; **recalibration de λ_e à 2,5 par an** (M38, confirmée sous raison corrigée par P533 ; ligne 15 quater : C7 « tenu, non robuste à a_I ×2 », critère S1 (J3) et critère F2 (J3) rejugés et tenus ; PR #260, `805460d`, 12/12/2026) ; critère S2 (J3) tenu et lignes (s) de I1 jugées (ligne 16, PR #265, `1b771c6`, P557, P561) ; trajectoires republiées (#88, partie J3, #111, #214, #267 ; ligne 16 bis, PR #268, `bef5b22`, 20/12/2026) ; outils des mesures repris (#274, #271, #270, #261 ; ligne 16 ter, PR #276, `09c6913`, 21/12/2026) ; restent G1, H1, les suites de la maquette et du script (ligne 16 quater en cours, J3-g2a3), le chemin chaud (J3-g1), le budget, les références et le passage (J3-g2b) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau (PR #232 à #265 comprises) et paragraphe d'introduction des renvois : historique, partie M, complément du 21/12/2026, § 7 (lignes des PR #268 et #265 comprises, telles qu'à `09c6913`), partie L, complément du 20/12/2026, § 7, partie K, complément du 19/12/2026, § 7, puis partie J et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-g2a1-outils-des-mesures` | #276 | J3 (ligne 16 ter, J3-g2a1 « outils des mesures ») | **21/12/2026, 09:03:00 UTC, commit de fusion `09c6913`** (parents `bef5b22`, `b763bf4`) | Fermées : #274, #271, #270, #261, et elles seules (09:03:02 à 09:03:03 UTC). 35 commits hors fusion (10 `code:`, 10 `tests:`, 15 `docs:` ; `git rev-list --count --no-merges bef5b22..b763bf4`), sans fusion de `main`. Aucun fichier de `src/` modifié (`git diff --stat bef5b22 09c6913 -- src/` vide). Résultats : empreintes normalisées `bbcb8535…` → `08c732ba…` et `d024a746…` → `73081702…` (M1 de #274, visa P586) ; règle R271 (P587) ; mesures de #241 et de #252 versées dans `outils/mesures_publiees_241_252.py` (P590 à P595) ; lecture D du ratio de sacrifice liée au texte (P596). Fable : 0 sur 3. CI verte à `b763bf4` (4 contrôles ; « Tests » 9 min 40 s, 08:33:15 → 08:42:55 UTC) et sur `main` à `09c6913` (4 contrôles ; « Tests » 10 min 58 s, 09:03:11 → 09:14:09 UTC). Fiche à la fusion : historique, partie M. Handoff de fin : `b763bf4`. Issues nées : #277 (P588), #278 (P589). |
| `claude/j3-f2c-trajectoires-republiees` | #268 | J3 (ligne 16 bis, J3-f2c « trajectoires republiées ») | **20/12/2026, 10:51:49 UTC, commit de fusion `bef5b22`** (parents `1b771c6`, `cd2a6ff`) | Fermées : #88, #111, #214, #267, et elles seules (10:51:50 à 10:51:51 UTC). 29 commits hors fusion (3 `code:`, 5 `tests:`, 21 `docs:` ; `git rev-list --count --no-merges 1b771c6..cd2a6ff`), sans fusion de `main`. Aucun fichier de `src/` modifié (`git diff --stat 1b771c6 bef5b22 -- src/` vide). Issues nées dans la branche : #269 à #275. Fiche à la fusion : historique, partie L. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Ligne du 20/12/2026 et compteur Fable de la ligne 16 ter : historique, partie M, complément du 21/12/2026, § 8 ; ligne du 19/12/2026 et compteur Fable de la ligne 16 bis : partie L, complément du 20/12/2026, § 8 ; lignes antérieures : partie K et « Lecture des renvois ».

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 21/12/2026 | Point d'étape après la fusion de la PR #276 et plan de la ligne 16 quater / `architect` / Opus, effort `medium` / point d'étape périodique (routine, `routage.md` § 3) ; critères signalés : réordonnancement des lignes (J3-g2a2 avant J3-g1), changement d'un résultat publié possible (#262, #192 point 2), statut de `tab:instabilites` (#275) ; seuil du § 4.3 non atteint / `revue requise`, P597 à P601 rendues le jour même (questionnaire de séance) / Fable 0, reporté sur la ligne 16 quater (§ 1) ; instruction de #204 par `monnaie` lancée hors branche par la session le 21/12/2026 (P599, ligne suivante). |
| 21/12/2026 | Instruction de #204 (domaine de ζ des mesures de sensibilité) et avis sur R271 (#277) / `monnaie-approfondi` / Opus, effort `high` / fiche ou plan, deux lectures de la spécification (l. 2514 et l. 3907) / `revue requise` : options A et B de #204, extension de R271 proposée (commentaire 7907330053 sur #277) / décision du mainteneur ; Fable 0 |

Compteur Fable : ligne 16 ter à sa fusion, **0 sur 3** (handoff `b763bf4`) ; ligne 16 quater, au 21/12/2026, rang 8 : 0 sur 3.

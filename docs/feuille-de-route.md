# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76, plafond de 60 ko) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à K et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 19/12/2026, point d'étape après la fusion de la PR #265 (ligne 16) et rang 0 de la ligne 16 bis (`architect`). `main` = `1b771c6` : fusion de la PR #265 le 19/12/2026 à 14:29:03 UTC (parents `805460d`, `bcb6738`) ; #256, #211, #252 et #114 fermées, et elles seules (14:29:04 à 14:29:06 UTC, `state_reason` « completed ») (§ 7). Branche de travail `claude/j3-f2c-trajectoires-republiees`, créée le 19/12/2026 depuis `1b771c6`, PR brouillon **#268**, premier commit `5fad270` (§ 1). Décisions du mainteneur du 19/12/2026 (questionnaire de séance) numérotées **P563 à P570** (§ 4). Relevé du 19/12/2026 : 79 issues ouvertes, une PR ouverte, la #268 (§ 3). **Tête condensée** (P570) : tout ce qui en sort est copié sans modification dans l'historique, partie K : fiches des lignes 15 bis à 16 à leur fusion (`5fad270`), puis complément du 19/12/2026 (en-tête, § 2, § 3, § 4, § 7 et § 8 de la tête à `1b771c6`). Mise à jour précédente : 19/12/2026, rang 9 de la ligne 16, consignation de fin de branche (`architect`), `main` = `805460d`, branche à `5f9d8e4`, PR #265 ; son texte et les mises à jour antérieures : historique, partie K, complément du 19/12/2026, en-tête ; puis parties J à A et `git log -- docs/feuille-de-route.md`.

## 1. Branche de travail en cours

**Ligne 16 bis, J3-f2c « trajectoires republiées »** — `claude/j3-f2c-trajectoires-republiees`, créée le 19/12/2026 par la session depuis `main` = `1b771c6` (fusion de la PR #265) ; PR brouillon **#268**, **en cours depuis le 19/12/2026**. Premier commit : `5fad270` (`docs:`, session : partie K de l'historique, D7). Périmètre fixé par le redécoupage P514 et par P564 et P565 ; **plan d'`architect` du 19/12/2026** (rang 0), à approuver par le mainteneur. Ligne 16, fusionnée : § 7 ; sa fiche à la fusion : historique, partie K.

**Périmètre**, fermé, quatre issues ; dans le corps de la PR, une ligne `Closes` par issue :
- **#88**, partie J3 (fenêtre longue : arrivée et gain de long terme de la fermeture monétaire après un choc budgétaire permanent) : `Closes` ; sa partie J4 (scénario apparié aux tours 60, 120 et 600, seuils de `jeu`) sort dans **#269**, placée au J4 avec #56 et #89 (P564) ;
- **#111** (trajectoires C-HS publiées avant l'amendement de E12) : `Closes` ;
- **#214** (délai de consommation sous φ = 1 « par l'investissement », contredit par E-7b ; documentaire) : `Closes` ;
- **#267** (clauses de I1 sans verdict : gain statique de la demande au taux réel, période de la boucle combinée, ρ_b) : `Closes`, ajoutée au périmètre (P565).

Rien d'autre : tout ajout demande l'accord du mainteneur et se note dans la PR. **Hors périmètre** : #269 (J4) ; #266 (hors ligne, après #263, P550) ; #261, #262, #270 et #271 (J3-g2a) ; #263 (instruction hors branche avec #247, #245 et #54) ; #264 (hors branche) ; #54 (J4 ; commentaire de `jeu`, P567) ; #56, #89 (J4) ; #223 (avant J4).

**Experts** :
- **#88** : `macro`, **expert pilote** (blocs 6 et 9, S-ζ, couverture) ; `monnaie` consulté (r̂\*, i_CB, racines de la forme fermée sous φ = 0) ;
- **#111** : `monnaie`, **expert pilote** (auteur de l'issue, chiffres du bloc 8) ; `macro`, pilote des chiffres de la fiche 9 (§ 6.1, § 6.4, § 7) ;
- **#214** : `monnaie`, **expert pilote** (canal) ; `macro` consulté (revenu des ménages) ;
- **#267** : `macro` (lignes 4, 19 (i), 21, et définition commune du gain statique) ; `monnaie` (ligne 8-4, ρ_b) ;
- `jeu` : non déclenché (aucun levier, indicateur ni restitution ne change) ;
- désaccord entre `macro` et `monnaie` : le mainteneur tranche, après instruction par `architect-approfondi` (`docs/agents/routage.md`, § 4.1, point 2).

| Rang | Issue | Travail | Agent, fiche | Circuit ; domaine | Effet attendu ; point d'arrêt |
|---|---|---|---|---|---|
| 0 | — | Point d'étape, plan, consignation de P563 à P570, ligne du § 7 ; partie K de l'historique (`5fad270`) et condensation de la tête (P570) | `architect-approfondi` ; session (commits) | — ; `docs:` | aucun |
| 1a | #88 | **Précisions écrites avant toute exécution** : chocs permanents de θ_G (× 0,95, × 0,99, × 1,05 ; × 1,01 rejoué au seuil de 10⁻⁶) ; **φ = 1 seul jugé en dynamique ; φ = 0 exclu** (P563 : socle explosif, racines de la forme fermée publiées comme points stationnaires non attractifs, motif écrit) ; ζ = 8 (T1) jugé, ζ = 4 en sensibilité (état initial résolu à nouveau) ; grandeurs r̂\*, i_CB, tu, T^cou/PIB, C/PIB, avec définition, unité, dénominateur et fenêtre ; comparateur : forme fermée d'`outils/etat_stationnaire.py` (appel direct) ; seuil de 10⁻⁶ ; multiple k de t½ par la règle de P544 et P552, marge chiffrée ; règle de validité de P553 réemployée ; dérivées à i^ref et à norme tenus publiées par l'outil du rang 2 ; sort de « +96 pb et 0,28 % » et de « +141 pb et 0,42 % » (P267) ; points 2 (→ #223), 3 (tu = 1,10, point contesté) et 4 (≠ #64) ; nombre de trajectoires et coût | `macro-approfondi` (pilote) ; `monnaie` consulté | 1 ; commentaire daté de la PR | aucun ; **arrêt : approbation du mainteneur avant toute exécution** |
| 1b | #111 | Inventaire nominatif de chaque chiffre de trajectoire (spécification l. 179, 3164, 3623 et voisines ; fiche 9, § 6.1, § 6.4, § 7 ; #56 (A) et (B) ; complément 6198922803) : remesure sur le moteur (choc, horizon, grandeur, fenêtre) ou barre avec sa cause ; proposition (b) de `docwriter` intégrée (P568, commentaire sur #111) ; « +96 pb » renvoyé au rang 1a | `monnaie-approfondi` (pilote) ; `macro` (fiche 9) | 1 ; commentaire daté | aucun ; même point d'arrêt |
| 1c | #267 | Définitions et critères, écrits avant l'essai : gain statique de la demande totale au taux réel, tous canaux réunis (une définition pour 19 (i), 21 et 8-4, et son rapport à dθ_G/dr̄) ; période de la boucle combinée à prix figé (composé hors de `src/`) ; ρ_b (lecture (b) de la clause II.7, ADR 0008) | `macro-approfondi` (pilote : 4, 19 (i), 21, définition) ; `monnaie-approfondi` (8-4, ρ_b) | 1 ; commentaire daté | aucun ; même point d'arrêt |
| 1d | #214 | Lecture du canal sous φ = 1 et texte proposé des trois passages (`sec:banque_centrale-phases`, `-restitution`, `sec:banque-restitution`) ; **E-7b remesurée sur `main`** avant d'être citée (mesurée à la PR #208, avant M37 et M38) | `monnaie` (pilote) ; `macro` consulté | 4 ; commentaire daté | aucun ; si E-7b a changé : ligne au tableau avant / après, visa de `monnaie` |
| 2 | #88, #111 | **Outil des trajectoires après choc** : nouveau module d'`outils/` qui importe les fonctions de jugement d'`outils/mesures_longues.py` (horizon, enveloppe, κ, statut) sans les recopier ; chocs paramétrés (amplitude de θ_G, ζ ; choc de taux si 1b l'exige), valeurs par défaut qui gardent S2 inchangé ; **empreinte brute et empreinte normalisée** publiées (règle de P531 ; P569) | `coder` → `audit` ; `macro` (conformité à 1a), `monnaie` (1b) | 3, sous 1a et 1b ; `code:`, puis `tests:` | **moteur inchangé** ; sortie de `mesures_longues.py --strict` identique à l'octet (SHA interne `3f854ec3…f3d4c3`) ; `etat_stationnaire.py` `90b4f184…` ; au plus 30 s de tests (P455) ; `outils/maquette_conjointe.py` intact |
| 2 bis | #267 | Mesures de linéarisation : gain statique, période à prix figé, ρ_b, sur `outils/linearisation.py` ou à côté | `coder` → `audit` ; `macro`, `monnaie` | 3, sous 1c ; `code:`, puis `tests:` | empreinte normalisée de l'outil de S1 (`425bdafa…`) et verdict de S1 inchangés |
| 3 | #88 | Essai : verdict par choc et par ζ sous φ = 1 ; racines sous φ = 0 publiées sans verdict dynamique ; tableau avant / après | session ou `coder` ; `macro` (conformité), `monnaie` consulté | 1 ; commentaire daté | **visa du mainteneur** |
| 4 | #111 | Remesure : tableau avant / après, une ligne par chiffre | session ou `coder` ; `monnaie`, `macro` | 1 ; commentaire daté | **visa du mainteneur** |
| 5 | #267 | Essai : verdict de chaque clause, ρ_b publié | session ou `coder` ; `macro`, `monnaie` | 1 ; commentaire daté | verdicts de I1 : **visa du mainteneur** (précédent P557) |
| 6 bis | — | Mesures « après » : job « Tests », `test_budget.py`, empreintes des bancs, SHA-256 des sorties, contrôle P366 | session | — | commentaire daté |
| 7 | toutes | `docwriter`, un seul passage (règle 9), un commit `docs:` par issue, **dans l'ordre #88, #111, #267, #214** (paragraphe des l. 3164 et 3623 commun aux trois premiers), chacun suivi du commit `tests:` qui retire les marques qu'il fait passer ; κ d'une enveloppe infinie et commande de `mesures_longues.py` au `README.md` (P569) | `docwriter` ; validation : `macro`, `monnaie` | règle 9 ; `docs:` | valeurs barrées et republiées une fois (P242) |
| 7 bis | #88, #111, #267 | Annotations datées des fiches 3, 8 et 9 | `macro`, `monnaie` (texte) ; session | 4 ; `docs:` | aucun |
| 8 | toutes | Revue finale complète (règle 10), puis `/code-review` | `audit` (`app-review` non déclenché) | — | corrections revues sur leur diff |
| 9 | — | Consignation ; handoff en dernier commit ; `controle_handoff.sh` ; CI ; sortie du brouillon ; fusion | `architect` ; session ; mainteneur | `docs:` | vérifier que #88, #111, #214 et #267 sont fermées, et elles seules |

Le rang 1d est indépendant et peut précéder les rangs 1a à 1c.

**Ordre et changements de résultats** : aucun commit ne change la trajectoire du moteur (modifier `src/` est une condition d'arrêt). Les résultats publiés changent aux rangs 3 (#88), 4 (#111) et 5 (#267), et en 1d si E-7b a bougé ; un tableau avant / après et un commit `docs:` par issue. #88 précède #111 (« +96 pb » mesuré une seule fois) ; #267 suit #111 (même paragraphe).

**Critères d'acceptation** (écrits avant l'essai) :
1. **Commun** : aucun fichier de `src/` modifié ; SHA-256 de la sortie d'`outils/etat_stationnaire.py` `90b4f184…` ; empreintes des bancs identiques ; verdicts du test zéro, du critère S1 (J3), du critère F2 (J3) et du critère S2 (J3) inchangés ; sortie de `mesures_longues.py --strict` identique à l'octet (`3f854ec3…`, même conteneur) ; empreinte normalisée de l'outil de S1 `425bdafa…` ; marques d'échec attendu inchangées (#80, #247, ancienne clause de T2) ; contrôle P366 vide contre `origin/main` ; job « Tests » sous 15 min (13 min 47 s à `bcb6738`, 9 min 42 s sur `main` à `1b771c6`), au plus 30 s ajoutées par rang.
2. **#88** : précisions approuvées avant toute exécution et non déplacées après observation ; deux exécutions de l'outil identiques à l'octet, commande et empreintes publiées ; verdict publié par choc et par ζ sous φ = 1, avec H, l'arrivée, la forme fermée et l'écart ; sous φ = 0, racines de la forme fermée publiées comme points stationnaires non attractifs, avec le motif (P563) ; « +96 pb et 0,28 % » et « +141 pb et 0,42 % » republiés ou barrés avec leur cause (P267) ; dérivées à i^ref et à norme tenus publiées avec leur sens ; points 2 à 4 traités par un texte ou un renvoi nommé ; visa du mainteneur.
3. **#111** : chaque chiffre de l'inventaire remesuré (commande et sortie citées) ou barré avec sa cause ; tableau avant / après ; aucune valeur non remesurée publiée comme en vigueur.
4. **#267** : chaque clause a sa définition et son critère, approuvés avant l'essai, puis un verdict, ou un « non déterminant » motivé et approuvé ; ρ_b publié.
5. **#214** : les trois passages corrigés, appuyés sur E-7b mesurée sur `main` ; aucun résultat changé.

**Conditions d'arrêt** (rapport au mainteneur avant tout commit) : celles de la ligne 16, reconduites (historique, partie K) ; une arrivée qui dépend d'une vitesse ; une divergence ou un événement de C1 sous un choc dont le critère attend une arrivée ; le besoin de modifier `src/`, la sortie d'`outils/etat_stationnaire.py` ou `outils/maquette_conjointe.py` ; une sortie des outils de S1 ou de S2 qui change ; un statut « non concluant (racine) » ou un domaine d'enveloppe vide ; une définition du gain statique sur laquelle `macro` et `monnaie` divergent ; une seconde reprise `coder` → `audit` sur une issue ; le job « Tests » au-delà de 15 min à deux mesures (P360, P391) ; Fable au-delà de 3.

**Visas** : rangs 1a à 1c, mainteneur (avant l'essai) ; rang 1d, `monnaie` si E-7b change ; rangs 3, 4 et 5, mainteneur ; rang 7, `macro` et `monnaie`.

**Coût** (hypothèse, déclarée au rang 1a ; hors des batteries, P517) : pour #88, environ 8 trajectoires sous φ = 1 (4 amplitudes, 2 valeurs de ζ), plus les contrôles, de 4 656 à 5 600 pas chacune, à 0,62 ms par pas (repère de #256), soit moins d'une minute de calcul.

**Sortie du brouillon** (ADR 0018) : rangs 0 à 8 faits ; consignation du rang 9, puis handoff en dernier commit ; `bash .claude/outils/controle_handoff.sh origin/claude/j3-f2c-trajectoires-republiees` au statut 0, sortie citée dans la PR ; CI verte sur le commit du handoff ; contrôle P366 vide ; fusion par le mainteneur en commit de fusion.

**Vigilance** : `git stash` interdit ; clone superficiel : `git log -S` peut désigner une fausse racine ; **aucun mot-clé de fermeture dans un message de commit, pas même nié** (#216, P366) ; clone cloud : `origin/main` pour P366 ; « critère S1 (J3) », « critère S2 (J3) » et « critère F2 (J3) » dans les issues et les PR (P456) ; **la passation ne se publie pas en commentaire de PR** (ADR 0018) ; sous φ = 0, les temps de doublement à citer sont ceux de la calibration en vigueur (716,3 et 70 tours à 2 et 10 %, maquette, spécification l. 3414) ; 381 et 63 tours sont ceux de la calibration indicative, barrés.

**Escalades, relances et arrêts** (détail : lignes de la PR) : rang 0 par `architect-approfondi` (Opus, effort `high` ; plan de branche, jugement, `docs/agents/routage.md`, § 3 ; issue sensible, § 4.2 : verdicts nouveaux attendus ; seuil du § 4.3 non atteint), consultation faite hors branche le 19/12/2026 (§ 8) et reportée ici ; rang 0 repris le 19/12/2026 sur la branche (consignation, `architect-approfondi`). Fable : **0 sur 3** au 19/12/2026.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau (dont la ligne 16 à sa fusion) et paragraphes de renvoi : historique, partie K, complément du 19/12/2026, § 2, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune.

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 16 bis | J3-f2c « trajectoires republiées » `claude/j3-f2c-trajectoires-republiees`, **en cours depuis le 19/12/2026** (plan au § 1, rang 0 ; PR brouillon #268) | #88 (partie J3, `Closes`, P564), #111 (`Closes`), #214 (`Closes`), #267 (`Closes`, P565) | Motifs (P514) : mêmes passages de la spécification (blocs 8 et 9, `sec:calibration`) ; « +96 pb » commun à #88 et #111 ; même paragraphe pour le gain statique de #111 (complément 6198922803) et pour la clause 1 de #267 (spécification l. 3164 et 3623). Outil des mesures longues de la ligne 16 réemployé ; aucun fichier de `src/`. Chiffres publiés changés : tableau avant / après, visa du mainteneur. |
| 17 | J3-g1 « chemin chaud » | #110, #159, #160, #161, #156, #220 (P385), #228, #229 (P418), #250 (P497) | Forme du code sans changement de résultat (critère « identique au bit ») ; avant G1, qui mesure le coût final. Point 1 de #110 fait (P455, PR #239). #229 : option (ii) à confirmer par `macro` avant J3-g1 (P418). Maintien ou retrait de la « famille de #195 » de `classer_l_arret` décidé au point d'étape qui précède J3-g1 (P419). À redécouper à ce point d'étape. |
| 18 | J3-g2 « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #192 (P316), #204 (après décision du mainteneur), #205, #206, #207 (P326), #216 (P366, P384), #253 (P520), #261 (P537), #262 (P539), #270 (P566), #271 (P569) | Dix exécutions, premières références, passage de J3. **Redécoupage proposé** (P326) : J3-g2a « suites du script » (#192, #204 à #207, #216, #253, #261, #262, #270, #271) puis J3-g2b « budget, références, passage » (G1, références, #179, #177, #189 ; #254 au passage du J3, P520). Seize éléments au 19/12/2026 : liste indicative, à redécouper au point d'étape qui la précède. |

**J4, ligne « refus typés hors du sentier »** (P316), indicative : #194, #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418). **J4, scénarios appariés** : #269 (partie J4 de #88, P564) avec #56 et #89.

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2). Issues à créer par la session sur l'accord du 19/12/2026 (P564, P566, P569) : #269, #270, #271. Créations antérieures : historique, partie K, complément du 19/12/2026, § 2.

## 3. Issues hors plan

*Relevé du 19/12/2026, point d'étape après la fusion de la PR #265 et rang 0 de la ligne 16 bis* : **79 issues ouvertes** (`gh api --paginate "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100"`, hors PR, `architect`, 19/12/2026, deux relevés concordants). Ce sont les 83 du relevé précédent, moins #256, #211, #252 et #114, fermées par la fusion de la PR #265 (14:29:04 à 14:29:06 UTC), et elles seules (`gh api "repos/…/issues?state=closed&since=2026-12-19T00:00:00Z"` ne rend que ces quatre). Une PR ouverte, la #268 (brouillon, tête `5fad270`). Relevés antérieurs, lignes des issues fermées et remarques entières : historique, partie K, complément du 19/12/2026, § 3. Remarques condensées ci-dessous.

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
| #88, #111 | Fenêtre longue ; trajectoires C-HS | **ligne 16 bis, en cours** (`Closes` #88, P564 ; `Closes` #111) | *[19/12/2026 : la partie (Gp) +1 %, φ = 1, ζ calibré, 1e−3 est faite par S2 ; valeurs publiées : r̂\*_H − r̄ = 0,70865946 point contre 0,70866097 pour la forme fermée, et T^cou/PIB = 0,2810601 % contre 0,2810607 % (spécification l. 4191). Reste à #88 : amplitudes −5, −1 et +5 %, comparaison à 10⁻⁶, ζ = 4 en sensibilité, sort de « +96 pb et 0,28 % » et de « +141 pb et 0,42 % » (P267) ; φ = 0 exclu du jugement dynamique (P563). Le complément de #111 (gain statique −0,2208 %) recoupe la clause 1 de #267.]* |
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
| #214 | Délai de consommation sous φ = 1 « par l'investissement », contredit par E-7b | **ligne 16 bis, en cours, `Closes`** | E-7b à remesurer sur `main` (rang 1d) |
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
| #261, #262 | Outil du ratio de sacrifice (N-a) ; racine à 10 % en régime de baisse (N-b) | **J3-g2a** (P537, P539) | nit de coalescence de D5 dans #261 (P541) |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **hors plan** : instruction hors branche, `macro` pilote, `monnaie`, `jeu`, avec #247, #245 et #54 | une correction rouvrirait M27 et M28 ; #263 → #266 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que la source répond ; avant la revue de fond de `monnaie` du passage de J3 | P532 ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #267 | I1 : gain statique, période de la boucle combinée, ρ_b, sans verdict | **ligne 16 bis, en cours, `Closes`** (P565) | ↔ #111, #88, #56 |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 19/12/2026** (point d'étape après la fusion de la PR #265) :
- **levées** par la fusion de la PR #265 (`1b771c6`) : #256 → #114 ; #211 ↔ #256 ; #252 ↔ S2 (réserve (c)) ; S2 (#256) → #88 (outil des mesures longues sur `main`) ; ligne 16 → ligne 16 bis ; dépendances internes aux rangs de la ligne 16 ;
- **transformée** : la frontière « S2 : G + 1 % permanent, φ = 1, 1e−3 ; #88 : le reste » (P542) est réalisée ; #88 garde les amplitudes −5, −1 et +5 %, le seuil de 10⁻⁶, ζ = 4 en sensibilité et la republication de P267 ; φ = 0 sort du jugement dynamique (P563) ;
- **ajoutées** : #267 ↔ #111 (gain statique, l. 3164 et 3623) ; #267 ↔ #88 ; #267 ↔ #56 (l. 2147) ; #88 → #111 (« +96 pb » mesuré une fois, par #88) ; #88 (point 2) ↔ #223 (P181) ; #88 → #269 → #89 (P564) ; #214 → remesure de E-7b sur `main` ; proposition (b) de `docwriter` ↔ #111 (P568) ; #271 ↔ #179, #189 et P531 ; #270 ↔ #241 (fermée) et #252 (fermée) : mesures publiées sans outil ; commentaire de `jeu` sur #54 ↔ #263 ;
- **maintenues** : #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; #263 → C7, critère S1 (J3), critère F2 (J3), lectures C et D du pic ; #264 → M37, M38 ; #261, #262 → J3-g2a ; et celles des listes du 18/12/2026 et antérieures (historique, partie K, complément du 19/12/2026, § 3) qui ne sont ni levées ni transformées.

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

### Décisions P563 et suivantes (point d'étape après la fusion de la PR #265, rang 0 de la ligne 16 bis), 19/12/2026

Source : **questionnaire de séance du 19/12/2026** (questions de la session, réponses du mainteneur relevées mot pour mot), sur le point d'étape d'`architect` du même jour (D1 à D7). Numérotées dans l'ordre du questionnaire. Les options écartées sont nommées d'après le point d'étape et le plan d'`architect` ; les libellés des autres réponses du questionnaire ne sont pas relevés ici.
- **P563** (#88, φ = 0) : question « #88 demande de comparer l'arrivée à la forme fermée à 1e−6 sous φ = 0, alors que le socle y est explosif. Comment corriger ce critère avant l'essai ? » ; réponse « **Exclure φ = 0 (Recommandé)** ». φ = 0 sort du jugement dynamique de #88. Motif : sous « intérêts financés par le déficit », la boucle conjointe est explosive (maquette, calibration de M34 : rayons 1,000968 à π̄ = 2 % et 1,009982 à 10 %, écart doublé en 716,3 et 70 tours ; spécification l. 3414) ; aucune arrivée n'attire la trajectoire, et la comparer à 10⁻⁶ serait un critère impossible à tenir. Les racines de la forme fermée (deux pour une dépense réduite, aucune pour une dépense accrue : #88, apport de `monnaie`) sont publiées comme **points stationnaires non attractifs**. C'est une correction du critère de l'issue, écrite avant l'essai (aucune exécution sous φ = 0 n'a eu lieu) ; le texte de #88 reste publié. Option écartée : garder φ = 0 au seuil de 10⁻⁶, inapplicable. Juger φ = 0 par sa vitesse de divergence serait un critère nouveau ; la condition C62 et #89 (combinaison 1) le couvrent déjà.
- **P564** (D1, P519 : partie J4 de #88) : question « D1 (P519) : que faire de la partie J4 de #88 (scénario apparié aux tours 60, 120 et 600, avec les seuils de jeu) ? » ; réponse « **Issue nouvelle J4 (Recommandé)** ». La partie J4 sort dans **#269**, placée au J4 avec #56 et #89 ; #88 se ferme par la ligne 16 bis (`Closes #88`). Motif : la partie J3 se juge sur le moteur seul ; la partie J4 demande le simulateur et les seuils de lisibilité de `jeu`. Option écartée : P519 (b), #88 laissée ouverte sans mot-clé de fermeture jusqu'au J4.
- **P565** (D2) : question « D2 : où placer #267, qui couvre les clauses de I1 sans verdict (gain statique, période de la boucle combinée, ρ_b) ? » ; réponse « **A : ligne 16 bis (Recommandé)** ». #267 entre au périmètre fermé (`Closes #267` ; rangs 1c, 2 bis et 5). Motif : la clause 1 (gain statique) est dans le paragraphe de la spécification que touchent #111 (complément 6198922803) et #88 (l. 3164 et 3623) ; la traiter ailleurs ferait reprendre ce paragraphe une seconde fois (règle 9). Options écartées : les autres options de D2 du point d'étape, qui plaçaient #267 hors de la ligne 16 bis.
- **P566** (D3) : question « Pour D3 à D7 (propositions de docwriter, de jeu et d'audit, taille de la feuille de route), suivre les recommandations d'architect ? » ; réponse « **Oui, toutes (Recommandé)** », qui fonde P566 à P570. D3 : l'issue (a) de `docwriter` est créée, **#270** (verser dans un outil d'`outils/` les mesures de la propriété de #241 et de la nature de la paire de #252, publiées d'après des scripts de lecture seule non versés au dépôt, limite déclarée ; spécification l. 3172), placée en J3-g2a. Motif : un chiffre publié doit être reproductible par une commande du dépôt. Option écartée : garder la seule limite déclarée.
- **P567** (D4) : commentaire de `jeu` posté sur #54 (critères d'ouverture du levier de cible (a) à (c), d'après PR #265, commentaire 7865932918), sans changer le périmètre de #54 ; à instruire avec #263, #247 et #245.
- **P568** (D5) : commentaire sur #111, **sans issue nouvelle** : la proposition (b) de `docwriter` (mention de la marge conjointe à remesurer au J3 et valeurs de maquette de la fiche 9, spécification l. 3623) entre dans l'inventaire de #111 (rang 1b). Motif : même paragraphe, même remesure. Option écartée : issue distincte.
- **P569** (D6) : empreinte normalisée de la sortie publiée par le **nouvel outil** de la ligne 16 bis (rang 2, règle de P531) ; **#271** en J3-g2a pour `outils/mesures_longues.py`, dont le SHA-256 dépend des valeurs rendues par LAPACK (question d'`audit`, rang 8 de la ligne 16) ; les deux notes du handoff `bcb6738` (κ d'une enveloppe infinie, arrêt sans verdict non écrit dans la spécification ; commande de `mesures_longues.py` absente du `README.md`) vont au passage de `docwriter` de la ligne 16 bis (rang 7). Option écartée : modifier `mesures_longues.py` dans la ligne 16 bis, ce qui toucherait une sortie que le critère commun fige.
- **P570** (D7) : fiches des lignes 15 bis à 16 à leur fusion copiées dans l'historique, partie K (`5fad270`, session) ; condensation de la tête au rang 0 par `architect`, ce qui en sort étant copié sans modification dans la partie K, complément du 19/12/2026 (autorisation de la session pour ce rang, en ajout seulement). Motif : tête à 168 667 octets au 19/12/2026 pour un plafond de 60 ko (P76).

**Points ouverts au 19/12/2026, après la fusion de la PR #265** : ceux du 19/12/2026 (rang 9 de la ligne 16) et des listes antérieures (historique, partie K, complément du 19/12/2026, § 4) sont reconduits, avec ces changements :
- **levés** : PR #265 fusionnée (`1b771c6`) ; #256, #211, #252 et #114 fermées, et elles seules ; placement de #267 (P565) ; partie J4 de #88 (P564) ; sort des propositions non créées (P566 à P569) ; report dans l'historique des fiches des lignes 15 bis à 16 et condensation de la tête (P570) ;
- **à faire par la session** : créer #269, #270 et #271, poster les commentaires sur #54 et #111 (textes d'`architect`, 19/12/2026), puis remplacer les marqueurs de la présente tête par les numéros réels ;
- **ligne 16 bis** : plan du rang 0 (§ 1) à approuver par le mainteneur ; précisions des rangs 1a à 1c approuvées avant toute exécution ;
- **reconduits**, notamment : #263 (instruction hors branche, avant l'ouverture du levier de cible) ; #264 (dès que la source répond) ; #266 (après #263) ; #248 (défaut masqué à λ_e = 2,5, témoin à 2,7 à juger par `monnaie`) ; #247 (marque maintenue) ; Q-a, #227 (option (i) ou (ii)), #254 (statut de l'encadré), #229 (option à confirmer par `macro`), en attente du mainteneur ou de l'expert ; P181 (instruite par #223), #155, #11, #14 ; J3-g1 et J3-g2 à redécouper au point d'étape qui précède chacune ; 19 erreurs ruff de `tests/invariants/test_socle_complet.py` (ruff hors de la CI) ; issues proposées de la passation du 02/12/2026 non créées (double sens de δ ; V5 et V6 ; points mineurs) ;
- **job « Tests »** : 13 min 47 s à `bcb6738` (marge de 1 min 13 s sous P360) ; 9 min 42 s sur `main` à `1b771c6` (14:29:20 → 14:39:02 UTC, relevé d'`architect` du 19/12/2026) ;
- **taille de la tête** : à remesurer à chaque mise à jour (`wc -c`) ; au-delà de 60 ko, sortie vers l'historique au point d'étape suivant.

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; critère S1 (J3) tenu sur le moteur (ligne 15, PR #232, `0a80260`, P446) ; C7 calibrée, λ_e = 2,7 sous Ball (1994) (ligne 15 bis, PR #240, `21b0fe5`, M37, P474) ; critère F2 (J3) tenu (ligne 15 ter, PR #249, `338c5b0`, P509) ; **recalibration de λ_e à 2,5 par an** (M38, confirmée sous raison corrigée par P533 ; ligne 15 quater : C7 « tenu, non robuste à a_I ×2 », critère S1 (J3) et critère F2 (J3) rejugés et tenus ; PR #260, `805460d`, 12/12/2026) ; restent S2, G1, H1 et les lignes (s) de I1 (lignes 16 à 18 ; ligne 16 en cours depuis le 18/12/2026) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau (PR #232 à #260 comprises) et paragraphe d'introduction des renvois : historique, partie K, complément du 19/12/2026, § 7, puis partie J et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-f2b-vitesses-arrivees` | #265 | J3 (ligne 16, J3-f2b « vitesses et arrivées ») | **19/12/2026, 14:29:03 UTC, commit de fusion `1b771c6`** (parents `805460d`, `bcb6738`) | Fermées : #256, #211, #252, #114, et elles seules (14:29:04 à 14:29:06 UTC). 24 commits hors fusion (3 `code:`, 3 `tests:`, 18 `docs:` ; `git rev-list --count --no-merges 805460d..bcb6738`), sans fusion de `main`. Aucun fichier de `src/` modifié (`git diff --stat 805460d 1b771c6 -- src/` vide). Résultats : critère S2 (J3) tenu à π̄ = 2 % (3 598 statuts sur 3 598, P557) ; E-8b « nouveau palier » à H = 7 943, ē(H) = +0,740110 point (P545, P557) ; lignes (s) de I1 tenues, ou renvoyées par clause à #267 (P561) ; ligne 8-5 « non déterminant » (P562) ; réserve (c) de #252 (P558, P559). Outil `outils/mesures_longues.py` : sortie `--strict` identique à l'octet sur `4bb5497`, `e51d470` et `5f9d8e4`, SHA-256 interne `3f854ec39aad002db480b4fdd0268ff2da439cb7a7fedbc506fc8edb37f3d4c3`. Décisions P538 à P562. Fable : 0 sur 3. CI verte à `bcb6738` (4 contrôles ; « Tests » 13 min 47 s, 12:21:03 → 12:34:50 UTC) et sur `main` à `1b771c6` (4 contrôles ; « Tests » 9 min 42 s, 14:29:20 → 14:39:02 UTC). Fiche à la fusion : historique, partie K. Handoff de fin : `bcb6738`. Issues nées : #266 (P550), #267 (P561). |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Lignes du 01/12/2026 et du 11/12/2026, compteurs Fable des lignes 15 bis à 16 : historique, partie K, complément du 19/12/2026, § 8 ; lignes antérieures : « Lecture des renvois ».

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 19/12/2026 | Point d'étape après la fusion de la PR #265 et plan de la ligne 16 bis / `architect-approfondi` / Opus, effort `high` / plan de branche (jugement, `routage.md` § 3) ; issue sensible (§ 4.2 : verdicts nouveaux attendus, #88 à 10⁻⁶ et lignes de I1 de #267) ; seuil du § 4.3 non atteint / `revue requise`, décisions D1 à D7 rendues le jour même (P563 à P570) / Fable 0, reporté sur la ligne 16 bis (§ 1). |

Compteur Fable : ligne 16 à sa fusion, 0 sur 3 ; ligne 16 bis, au 19/12/2026, rang 0 : 0 sur 3 (§ 1).

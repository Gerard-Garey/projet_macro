# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76, plafond de 60 ko) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à L et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 21/12/2026, décision **P619** (§ 4 ; `architect`, après le rang 4 : visa de R277, #277), branche à `a5d9a24`, PR brouillon #282. `main` = `681a9af` (PR #281), fusionnée dans la branche par `5a34296`. Précédentes : P615 à P618, branche à `806a8b5` ; rang 0 de la ligne 16 quinquies (point d'étape après la fusion de la PR #279, P609 à P614), texte à `806a8b5` ; rang 8 de la ligne 16 quater, texte à `e5cbb22` ; tête condensée au rang 0 (P76, P570) : historique, partie N ; antérieures : parties N à A.

## 1. Branche de travail en cours

**Ligne 16 quinquies, J3-g2a3 « suites du script et empreintes LAPACK »** : `claude/j3-g2a3-suites-du-script-et-empreintes`, créée le 21/12/2026 par la session depuis `main` = `e5cbb22` (fusion de la PR #279) ; PR brouillon #282. Plan : point d'étape d'`architect` du 21/12/2026 ; ordre et périmètre approuvés par le mainteneur (**P609, P610**). La ligne passe avant J3-g1 (P609). Pendant ce temps, les préalables de J3-g1 s'instruisent hors branche : P419 (P612) et #229 (P613), tranchés (P612, P615). Ligne 16 quater, fusionnée : § 7 ; sa fiche à la fusion : historique, partie N.

**Périmètre**, fermé, cinq issues, dans cet ordre ; dans le corps de la PR, une ligne `Closes` par issue :
- **#204** (`Calculs.r_alpha`, `mesure_alpha` : domaine ]0 ; 1 000] déclaré pour les seules mesures de sensibilité ; option A de P602) : `Closes` ;
- **#205** (`superneutralite` : une allocation non finie est publiée « sans objet (valeur non finie) », jamais classée en silence) : `Closes` ;
- **#206** (`superneutralite` : dénominateur de `invariance` gardé ; motif « sans objet » ou refus typé, jamais `ZeroDivisionError`) : `Closes` ;
- **#253** (compositions de G_r et Γ̄ des outils alignées sur P88, ou déclarées en exemption (P258) avec un test) : `Closes` ;
- **#277** (empreinte normalisée des grandeurs LAPACK de `trajectoires_apres_choc.py` et de `mesures_de_linearisation.py` ; règle R271 étendue de P603 dans `mesures_longues.py`) : `Closes`.

Rien d'autre : tout ajout demande l'accord du mainteneur et se note dans la PR. **Hors périmètre** :
- #280 (instruite hors branche, P611 ; M28 maintenue, P617 ; republication en J3-g2b, avec la colonne « Publié », P618) ;
- J3-g1 (§ 2) ; P419 et #229, tranchées hors branche (P612, P615) ;
- #283 (née de #229, P616 ; à rattacher au prochain point d'étape) ;
- #179, #177, #189, #216 point 2, #254 (J3-g2b) ;
- #216 point 1 (correctif rapide hors branche, P598 : PR #281) ;
- #272 (hors branche, échec attendu) ;
- #269, #273 (J4).

**Experts** :
- **#204, #205, #206** : `monnaie`, expert pilote (instruction de #204, P599, P602 ; suite de #188) ;
- **#253** : `macro`, expert pilote (P88) ;
- **#277** : `monnaie`, expert pilote (auteur de R271 étendue), `macro` consulté (amendements A1 et A2 de P603) ;
- `jeu` et `app-review` : non déclenchés (aucun levier, indicateur ni restitution ne change) ;
- désaccord entre `macro` et `monnaie` : le mainteneur tranche.

| Rang | Issue | Travail | Agent, fiche | Circuit ; domaine | Effet attendu ; point d'arrêt |
|---|---|---|---|---|---|
| 0 | — | Point d'étape, plan, P609 à P614, partie N de l'historique et condensation de la tête (P76, P570) | `architect` ; session (commits) | — ; `docs:` | aucun |
| 1 | #253, #277 | **Lectures avant le code.** #253 : pour chaque site (maquette `_cadre`, `gam_lu` ; `hausse_W` d'`etat_stationnaire.py` ; contre-épreuve, l. 210, 232-234 et suivantes), aligner sur P88 ou déclarer une exemption (P258) ; liste des libellés imprimés qui citent l'ancienne forme ; lignes de sortie que l'écart d'un ulp peut faire changer (mesure de `coder` avant l'essai). #277 : lignes des deux sorties qui dépendent de LAPACK au-delà de l'arrondi publié (perturbation (1 + ε), comme pour #271) ; règle écrite avant l'essai, en réemployant par import `normaliser_lapack` et `empreinte_normalisee` | `macro` (#253) ; `monnaie`, `macro` consulté (#277) ; `coder` pour les mesures | 2 ; avis | aucun ; **visa du mainteneur sur la règle des deux outils de #277 avant le rang 5** : donné (P619) |
| 2 | #204 | Contrôle de domaine dans `mesure_alpha` (refus `HorsDomaine` pour ζ ≤ 0, ζ > 1 000, nan, ±inf), `controler_domaine` inchangé ; tests directs | `coder` → `audit` ; `monnaie` contrôle la conformité à P602 | 2 ; `code:`, puis `tests:` | sortie d'`outils/etat_stationnaire.py` identique à l'octet |
| 3 | #205, #206 | `superneutralite` : #205 (test de finitude, publication « sans objet (valeur non finie) » ; injection de #188), puis #206 (garde du dénominateur) ; un commit `code:` et un commit `tests:` par issue | `coder` → `audit` ; `monnaie` | 3 ; `code:`, `tests:` | sortie identique à l'octet |
| 4 | #253 | Option de chaque site fixée au rang 1 ; test à g_N ≠ 0 contre `facteurs` de `scenarios/stationnaire.py` ; commentaire de la l. 234 de la contre-épreuve corrigé | `coder` → `audit` ; `macro` | 3 ; `code:`, puis `tests:` | sorties des trois outils identiques à l'octet, sauf les lignes nommées au rang 1 : tableau avant / après, visa de `macro` |
| 5 | #277 | Règle des deux outils (visée au rang 1) ; R271 étendue (P603, huit points) dans `mesures_longues.py` ; trois empreintes normalisées republiées (`08c732ba…`, `73081702…`, `2e0510d4…`) | `coder` → `audit` ; `monnaie`, `macro` | 3 ; `code:`, `tests:` ; republication liée au texte selon P242 | sorties brutes inchangées ; deux exécutions identiques ; **visa du mainteneur sur les empreintes** (précédent P586) |
| 6 | #204, #253, #277 (#205, #206 si besoin) | `docwriter`, un seul passage (règle 9), un commit `docs:` par issue touchée, dans l'ordre du périmètre | `docwriter` ; validation : `monnaie`, `macro` | règle 9 ; `docs:` | domaine ]0 ; 1 000] et « ζ > 20 sans trajectoire du moteur » (#204) ; formes de P88 citées (#253) ; empreintes et point 6 de R271 étendue (#277) |
| 7 | toutes | Revue finale complète (règle 10), puis `/code-review` | `audit` | — | corrections revues sur leur diff |
| 8 | — | Consignation ; handoff en dernier commit ; `controle_handoff.sh` ; CI ; sortie du brouillon ; fusion | `architect` ; session ; mainteneur | `docs:` | vérifier que #204, #205, #206, #253 et #277 sont fermées, et elles seules |

**État** : 0 : point d'étape hors branche (21/12/2026, § 8), P609 à P614 rendues le jour même ; écriture du rang 0 sur la branche (le présent texte). Remesures du rang 0 sur `e5cbb22` (21/12/2026) : `uv run python outils/etat_stationnaire.py 2>/dev/null | sha256sum` → `90b4f184…` (1 261 lignes, code 0) ; `uv run python outils/maquette_conjointe.py 2>/dev/null | sha256sum` → `279626d1…` (507 lignes, code 0).

**Ordre et changements de résultats** :
- Aucun commit ne change la trajectoire du moteur, et aucun fichier de `src/` n'est modifié.
- Le rang 1 précède tout code : options de #253 et règle des deux outils de #277, écrites avant l'essai.
- #204 précède #205 et #206 : `superneutralite` appelle `mesure_alpha` sur ζ ∈ {2 ; 4 ; ζ de T1}, donc le contrôle de #204 se trouve sur son chemin.
- #205 précède #206 : même fonction, et #206 reprend la publication « sans objet » de #205.
- #253 vient après les rangs 2 et 3 : `etat_stationnaire.py` est un fichier commun, et la sortie sert de base de comparaison par rang.
- #277 vient en dernier : les trois empreintes se republient une seule fois, sur l'état final des outils (P598).
- Résultats publiés qui changent :
  - les trois empreintes normalisées (#277) ;
  - les lignes de #253 que nomme le rang 1 (libellés, ou écart d'un ulp) ;
  - un tableau avant / après et un commit par issue concernée.

**Critères d'acceptation** (écrits avant l'essai) :
1. **Commun** :
   - aucun fichier de `src/` modifié ;
   - SHA-256 de la sortie d'`outils/etat_stationnaire.py` : `90b4f184…`, remesuré le 21/12/2026 sur `e5cbb22` (code 0) ;
   - sortie d'`outils/maquette_conjointe.py` : `279626d1…` (P607), 507 lignes, code 0, remesurée le 21/12/2026 sur `e5cbb22` ;
   - ces deux sorties restent identiques, sauf les lignes que le rang 1 nomme pour #253 ;
   - sorties brutes inchangées : `outils/trajectoires_apres_choc.py --strict` (code 0), `outils/mesures_de_linearisation.py --strict` (code 1, ligne 4 non tenue, #272), `outils/mesures_longues.py` (`3f854ec3…`) ;
   - verdicts inchangés : test zéro, critère S1 (J3), critère F2 (J3), critère S2 (J3) ;
   - empreinte normalisée de l'outil de S1 : `425bdafa…` ;
   - marques d'échec attendu inchangées, hors celles que la branche pose et retire ;
   - contrôle P366 vide contre `origin/main` ;
   - job « Tests » sous 15 min, au plus 30 s ajoutées par rang (P455).
2. **#204** :
   - ζ ≤ 0, ζ > 1 000, nan et ±inf refusés par `mesure_alpha` (appel direct) ; ζ = 1 000 accepté ;
   - lignes publiées à ζ = 68 et minimum sur [2 ; 200] inchangés ;
   - `controler_domaine` inchangé.
3. **#205** : une allocation non finie injectée (méthode de #188) est publiée « sans objet (valeur non finie) » ; la liste `dependantes_de_zeta` ne la classe pas.
4. **#206** : une allocation invariante injectée à 0 donne le motif ou un refus typé, jamais `ZeroDivisionError`.
5. **#253** :
   - chaque site est aligné sur P88 (G_r = f(g_pr)·f(g_N), Γ̄ = G_r·f(π̄)) ou déclaré en exemption avec un test ;
   - un test à g_N ≠ 0 compare chaque site à la composition du moteur ;
   - aucun commentaire ne dit « Γ^e du moteur » d'une forme qui en diffère.
6. **#277** :
   - règle visée avant l'essai : R277-0 à R277-8 (P619, § 4) ;
   - deux exécutions identiques ;
   - une perturbation (1 + 1e−12) est absorbée ;
   - un chiffre publié changé, un 3ᵉ chiffre significatif changé ou un entier changé modifient l'empreinte ;
   - jetons non numériques intacts ; lignes d'E-8b brutes (point 5 de R271 étendue) ;
   - trois empreintes republiées.

**Conditions d'arrêt** (rapport au mainteneur avant tout commit) :
- le besoin de modifier `src/` ;
- une ligne de la sortie d'`etat_stationnaire.py` ou de la maquette changée hors de celles que nomme le rang 1, ou un code de sortie qui change ;
- une sortie brute d'un des trois outils LAPACK qui change ;
- un verdict publié qui change ;
- un ζ utilisé par une ligne publiée que refuserait #204 ;
- une seconde reprise `coder` → `audit` sur une issue ;
- le job « Tests » au-delà de 15 min à deux mesures (P360, P391) ;
- Fable au-delà de 3.

**Visas** :
- rang 1 : `macro` (#253) ; mainteneur (règle des deux outils de #277 : visée le 21/12/2026, P619, avant le rang 5) ;
- rang 2 : `monnaie` ;
- rang 3 : `monnaie` ;
- rang 4 : `macro` (toute ligne changée) ;
- rang 5 : mainteneur (empreintes, P586) ;
- rang 6 : `monnaie`, `macro`.

**Sortie du brouillon** (ADR 0018) :
- rangs 0 à 7 faits ;
- consignation du rang 8, puis handoff en dernier commit ;
- `bash .claude/outils/controle_handoff.sh origin/claude/j3-g2a3-suites-du-script-et-empreintes` au statut 0 ;
- CI verte sur le commit du handoff ;
- contrôle P366 vide.

**Vigilance** :
- celle de la ligne 16 quater, reconduite (historique, partie N) ;
- correctif rapide de #216, point 1 (PR #281, `c9e1dfa`, sans fermeture) : à sa fusion, `main` est fusionnée dans la branche de travail (règle du correctif rapide) ;
- `outils/maquette_conjointe.py` publie des numéros de ligne de `docs/blocs/calibration.md` (#189) : aucune ligne ajoutée à cette fiche dans la branche ;
- republication des empreintes liées au texte : ordre de P242 (commit `code:` et commit `docs:` poussés ensemble) ;
- `mesures_longues.py` : environ 877 s par exécution, deux exécutions ;
- #253 touche `contre_epreuve_financement.py`, que #280 republiera ensuite (J3-g2b).

**Escalades, relances et arrêts** (détail : lignes de la PR) : rang 0 par `architect` (Opus, effort `medium`), point d'étape hors branche le 21/12/2026 (§ 8), puis écriture du rang 0 sur la branche ; instructions hors branche de #280 (`macro`, P611 ; `monnaie-approfondi` consulté) et de #229 (`macro-approfondi`, P613), lancées et rendues le 21/12/2026 (§ 8), tranchées par P615 à P618. Compteur Fable : 0 sur 3.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau (dont la ligne 16 quater à sa fusion) et paragraphes de renvoi : historique, partie N, complément du 21/12/2026, § 2, puis partie M, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune. Redécoupage de J3-g2a (P326) réalisé en trois lignes : 16 ter et 16 quater (fusionnées), 16 quinquies (en cours).

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 16 quinquies | J3-g2a3 « suites du script et empreintes LAPACK », `claude/j3-g2a3-suites-du-script-et-empreintes`, **en cours depuis le 21/12/2026** (plan au § 1 ; P609, P610) | #204, #205, #206, #253, #277 (chacune `Closes`) | Fin de J3-g2a, avant J3-g1 (P609). Motifs : même module (`outils/etat_stationnaire.py` : #204, #205, #206, #253) ; une seule republication des empreintes LAPACK, sur l'état final des outils (P598 ; R271 étendue, P603). Moteur inchangé. |
| 17 | J3-g1 « chemin chaud » | #110, #159, #160, #161, #156, #220 (P385), #228, #229 (P418, P615), #250 (P497) | **Après la ligne 16 quinquies, sans ligne intercalée hors correctif rapide (P609).** Forme du code sans changement de résultat (critère « identique au bit ») ; avant G1. Point 1 de #110 fait (P455). Préalables instruits hors branche pendant la ligne 16 quinquies : P419 tranchée (P612 : classe maintenue, note datée dans la docstring de `classer_l_arret`, à écrire en J3-g1) ; #229 tranchée (P615, option (ii-b) : 0 < ε < 1, domaine déclaré sur le paramètre typé `TOLERANCE_IDENTITE_PAS` et vérifié par le noyau à chaque ouverture, `_verifier_tolerance` ; commits `code:` et `tests:` en J3-g1b, aucun changement de résultat ; annotation datée de l'ADR 0017, section III, point 13, par `architect` au rang 0 de J3-g1, avec celle de l'ADR 0014 si elle est retenue ; spécification au passage de `docwriter` ; `CONTEXT.md`, « Tolérance ε » ; corps de #229 à corriger). Annotations de l'ADR 0014 avant le code de #159 et #161 (grandeurs d'ouverture, contrat partagé) : `architect`, au rang 0. Redécoupage au point d'étape qui la précède (proposition du 20/12/2026 : J3-g1a, #156, #159, #160, #161 ; J3-g1b, #110, #228, #220, #250, #229 (ii-b, P615)). |
| 18 | J3-g2b « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #216 point 2 (P598), #280 (P611, P617, P618) ; #254 au passage du J3 (P520) | Dix exécutions, premières références, passage de J3. #280 avec #189 (même outil, `outils/maquette_conjointe.py`), après #253 : M28 maintenue, motif précisé de façon prospective, texte amendé de `monnaie` (P617, § 4) ; republication de `tab:instabilites` ligne 18 et de `sec:ecartees`, tableau avant / après, visa et relecture de `macro` ; colonne « Publié » de `outils/contre_epreuve_financement.py` requalifiée, commit `code:` avec #280 (P618). Liste indicative, à redécouper au point d'étape qui la précède. |

**J4, ligne « refus typés hors du sentier »** (P316), indicative : #194, #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418). **J4, scénarios appariés** : #269 (partie J4 de #88, P564) avec #56 et #89 ; #273 (mémoire du taux neutre, P575, P580).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2b). Aucune issue à créer au 21/12/2026, rang 0 de la ligne 16 quinquies. Créations antérieures : historique, partie N, complément du 21/12/2026, § 2, puis partie M.

## 3. Issues hors plan

*Relevé du 21/12/2026, après P618* : **77 issues ouvertes** (`gh api --paginate "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100"`, hors PR, `architect`) : les 76 du rang 0, plus #283 (P616) ; aucune fermée depuis (`issues?state=closed&since=2026-12-21T12:00:00Z` : les cinq de la PR #279, et les PR #279 et #281). PR ouverte : #282 seule. Relevé du rang 0 : historique, partie N, complément du 21/12/2026, après P618, § 3 ; relevés antérieurs et remarques entières : partie N, complément du 21/12/2026, § 3, puis partie M. Remarques condensées ci-dessous.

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
| #189 | Maquette : sortie dépendante des numéros de ligne du `.tex` | J3-g2b, avec #179 (P300) et #280 (P611) | décalage accepté par P607 (#207) ; relevé de #262 en place |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #226, #227 (P418) |
| #204 | `Calculs.r_alpha` hors du domaine 0 ≤ ζ ≤ 20 | **ligne 16 quinquies, `Closes`** (option A, P602) | `monnaie` ; avant #205, #206 (même chemin) |
| #205, #206 | `superneutralite` : allocation non finie ; division sans garde | **ligne 16 quinquies, `Closes`** (P610) | `monnaie` ; sortie identique |
| #216 | Mots-clés de fermeture dans les messages de commit | point 1 : correctif rapide `claude:` hors branche, sans `Closes` (`c9e1dfa`, PR #281, non fusionnée au 21/12/2026) ; point 2 (script de CI) : J3-g2b, avec #179 (P598) | vigilance (§ 1) |
| #220 | Banc des bornes sous chocs : doublons, mineurs de la PR #218 | J3-g1 (P385) | avec #250 |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017) | J5 ou J7 (P394) | `etat/` |
| #223 | Bloc 8 : taux directeur négatif durable ; plancher (P181) | avant J4 (P398) | ↔ #88 (point 2), #81, #248 |
| #224 | Bloc 9 : priorité de caisse effective | avant J6 (P399) | `macro` pilote ; restitution par #82 |
| #226, #227 | Résolveur sous E8 RD ; identité cumulée sur son incrément | instruction hors branche, puis J4, « refus typés » (P418) | #226 : `monnaie` ; #227 : `macro`, option (i) ou (ii) |
| #228, #229 | Coût du noyau seul en CI ; hypothèse ε < 1 | J3-g1 (P418) ; #229 en J3-g1b (P615) | #229 : option (ii-b) retenue (P615) : 0 < ε < 1, paramètre typé et noyau ; aucun résultat ne change ; contrat partagé (ADR 0017 annotée en J3-g1) ; corps de l'issue à corriger ; #229 ↔ #283 |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer | hors plan : relecture intégrale avant le J4 (P452) | créée contre la recommandation d'`architect` |
| #242 | Restitution de la règle de taux | J4, avec #54, #135 | `app-review`, `jeu` |
| #245 | BC3 : ancrage des anticipations distinct du gain d'apprentissage | hors plan ; fiche comparative sur décision du mainteneur (rouvrirait M32) | avec #263 |
| #246 | Coefficient d'Okun du modèle | J4, avec #46 | `macro` |
| #247 | ti → 0 quand l'inflation se désancre de π\* | J4, avec #143 ; instruction de `macro` avant | marque maintenue (P526) ; avec #263 |
| #248 | C219 (v) : identité au bit de M36 rompue à π\* = 0 sous −5 % | avant le J4, avec #223 | défaut masqué à λ_e = 2,5 (P525) |
| #250 | Tests : marque de T2 renvoyée à #163 ; champs d'un arrêt lus avant son type | J3-g1, avec #220 (P497) | `enhancement` |
| #251 | Test zéro, B19 : égalités à 10⁻¹² rompues à échelle effondrée | avant les scénarios du J4 (P498) | ADR 0017 |
| #253 | Outils : compositions de G_r et Γ̄ sur l'ancienne forme | **ligne 16 quinquies, `Closes`** (P610) | `macro` ; écart d'un ulp à g_N = 0 possible (mesure du 21/12/2026) |
| #254 | Spécification : statut « proposée » de l'encadré des critères J3 | J3-g2b, au passage du J3 (P520) | décision du mainteneur |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **hors plan** : instruction hors branche, `macro` pilote, `monnaie`, `jeu`, avec #247, #245 et #54 | une correction rouvrirait M27 et M28 ; #263 → #266 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que la source répond ; avant la revue de fond de `monnaie` du passage de J3 | P532 ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #277 | Empreinte normalisée des grandeurs LAPACK (portée de P569) | **ligne 16 quinquies, `Closes`** (P610) | R271 étendue visée (P603) ; P608 : constat sans action (P614) |
| #280 | Instabilité 18 : chiffres de `50daa4c` non reproduits à T1 ; levier sur p K^vol stable au socle (0,9968 à 0,9980) | J3-g2b avec #189 (P611), après #253 | instruite hors branche (`macro` pilote, `monnaie-approfondi`) ; pas de fait nouveau, M28 maintenue, motif précisé (P617) ; colonne « Publié » requalifiée (P618) ; visa de `macro` |
| #283 | Table du cadre : domaines non vérifiés à la construction d'un `Cadre` varié | à rattacher au prochain point d'étape (`needs-triage`) | née de l'avis de `macro-approfondi` sur #229 (P616) ; aucune trajectoire ne change ; la spécification admet deux lectures ; #229 ↔ #283 |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 21/12/2026, après P618** (celles du rang 0, avec les levées et transformées par la PR #279 : historique, partie N, complément du 21/12/2026, après P618, § 3) :
- **levée** : #280 ↔ M28, par P617 (M28 maintenue) ;
- **transformée** : P419 et #229 → J3-g1 devient « #229 → J3-g1b (P615) » ;
- **ajoutées** :
  - #229 ↔ #283 (domaines de la table du cadre ; P616) ;
  - annotation de l'ADR 0017 (P615) → code de #229 ;
- **en vigueur depuis le rang 0** :
  - ligne 16 quinquies → J3-g1 (P609) ;
  - #204 → #205 → #206 (même chemin, `mesure_alpha` sous `superneutralite`) ;
  - rangs 2 à 4 → #277 (empreintes sur l'état final des outils) ;
  - #253 → #280 et colonne « Publié » (P618) (`outils/contre_epreuve_financement.py`, `outils/maquette_conjointe.py`) ;
  - #280 → J3-g2b, avec #189 (P611) ;
  - annotations de l'ADR 0014 → #159, #161 ;
  - P608 ↔ #277 (constat sans action, P614) ;
  - fusion de la PR #281 (`681a9af`) → fusion de `main` dans la branche de travail ;
- **maintenues** : #216 point 2 ↔ #179 ; #277 ↔ #179 ; #277 ↔ P569 ; #88 → #269 → #89 ; #88 (point 2) ↔ #223 ; #267 ↔ #56 ; #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; #264 → M37, M38 ; les listes antérieures (historique, parties N, M, L, K) qui ne sont ni levées ni transformées.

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
| M28 | 03/10/2026 | Investissement : option S-ζ, règle de financement F | `docs/blocs/investissement.md` § 8 ; motif précisé de façon prospective par P617 (21/12/2026) |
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

### Décisions P615 et suivantes (après P614, instructions hors branche de #229 et de #280), 21/12/2026

Source : **questionnaires de séance du 21/12/2026, après P614** (deux formulaires, Q7 et Q8 puis Q9 et Q10 ; questions de la session, réponses du mainteneur relevées mot pour mot), sur les avis rendus hors branche (§ 8) : `macro-approfondi` (#229), `macro` pilote et `monnaie-approfondi` (#280). Chaque réponse suit la recommandation.
- **P615** (Q7, #229) : question « #229 (préalable de J3-g1) : macro-approfondi confirme l'option (ii). Avec ε ≥ 1, la tolérance du noyau ε·S déborde vers l'infini et le noyau accepte alors un résidu infini, y compris au contrôle de caisse (mesuré). Aucune valeur ≥ 1 n'est utilisée dans le dépôt : aucun résultat ne change, pour un coût mesuré d'environ +73 ns par pas. Quel domaine retenir pour ε, et où le vérifier ? » ; réponse « **(ii-b) 0<ε<1, paramètre + noyau (Recommandé)** ». Effet : domaine 0 < ε < 1 (forme stricte, lettre de P418) déclaré sur le paramètre typé (`src/nations/moteur/parametres/cadre.py:48-52`) et vérifié par le noyau à chaque ouverture (`_verifier_tolerance`, `src/nations/noyau/grand_livre.py:217-223`) ; commits `code:` et `tests:` en J3-g1b, aucun changement de résultat ; annotation datée de l'ADR 0017 (section III, point 13) par `architect` en J3-g1 ; spécification au passage de `docwriter` (l. 3827, l. 3864, encadrés de `eq:noyau-tolerance-pas` et `eq:noyau-caisse-nette`) ; `CONTEXT.md`, « Tolérance ε » ; corps de #229 à corriger : (ii) demande code, tests et spécification. Constats de l'avis (sondes hors dépôt) : avec ε ≥ 1, ε·S vaut l'infini et `dans_la_tolerance` accepte un résidu infini, contrôle de caisse compris ; condition exacte ε ≤ 1 ; valeurs de ε en usage 1e−12 et 1e−6, aucune ≥ 1 ; +73 ns par ouverture de pas, hors plateforme de référence.
- **P616** (Q8) : question « macro propose une issue hors périmètre : « Table du cadre : domaines non vérifiés à la construction d'un Cadre varié » (needs-triage) […] Faut-il la créer ? » ; réponse « **Créer l'issue (Recommandé)** ». Effet : #283 créée le 21/12/2026 par la session (`needs-triage`), à rattacher au prochain point d'étape ; lien avec #229 (§ 3).
- **P617** (Q9, #280, M28) : question « #280 et M28 : à la calibration en vigueur T1, le levier sur p K^vol est stable au socle (0,9968 à 0,9980), mais reste explosif dans la boucle de la fiche à taux exogène (1,0034 à 1,0049). Les dépôts sur les ventes du pas restent explosifs (1,38 à 1,58). La stabilité au socle tient à l'impôt des ménages τ_H et aux fonds propres retenus par la banque ϑ, et elle cède pour λ_w au-dessus de 0,62 par an. macro et monnaie lisent P606 « sur le fond » (L2) : ce n'est pas un fait nouveau. Quelle option retenez-vous ? » ; réponse « **A : M28 maintenue (Recommandé)** ». Effet : lecture L2 de P606, pas de réouverture de M28 ; motif précisé de façon prospective (ancien texte barré, précédent P276), texte amendé de `monnaie` : « ~~explosif dans la boucle de la fiche et au socle sous la règle de taux~~ ; à la table T1 (M34, λ_e de M38), le levier sur p K^vol reste explosif dans la boucle de la fiche à taux exogène, configuration de la décision (1,0034 à 1,0049, paire complexe de période 212 à 220 pas) ; il y est stable si π^e est tenue à la cible (0,9969 à 0,9992), et à la frontière de stabilité sous la règle de taux (0,9993 à 1,0004, au-dessus de 1 en régime de baisse à λ_ti × 2 seulement). Il est stable au socle (0,9968 à 0,9980) ; à taux exogène, sa racine dominante y est celle de F. Cette stabilité tient à deux fuites absentes de la boucle de la fiche, l'impôt des ménages (τ_H) et les fonds propres retenus par la banque (ϑ), dont chacune suffit, et dépend de λ_w (explosif au-delà de 0,62 à 0,82 par an), de ν_H (en deçà de 0,60 à 0,70 an) et de λ_H (en deçà de 0,22 à 0,23 par an, taux exogène), alors que F est stable sur ces plages. Le levier n'est stable nulle part où F ne l'est pas, et son rayon au socle diffère de celui de F de moins de 6·10⁻⁴. Le motif de M28 tient : le levier ne garantit pas la stabilité. Les dépôts sur les ventes du pas restent explosifs (1,38 à 1,58). » Republication en J3-g2b, après #253 : `tab:instabilites` ligne 18, `sec:ecartees` (nouvelles plages ; « mêmes conditions » 1,003630–1,003761 / 1,435294 / 1,388115 ; F 0,997904 / 0,997961 ; commande citée ; motif), journal `sec:changements-v3x`, annotation datée d'`investissement.md` § 3.N, `outils/maquette_conjointe.py` relié à la ligne 18 (chiffres `instabilite18.*`) ; tableau avant / après, lignes remesurées, expliquées par T1 (λ_w bascule le levier au socle ; ν_H baisse les dépôts ; λ_e en sens contraire ; BC2 en log, environ 2e−4 sous la règle) ; visa de `macro` (chiffres de maquette). Ces chiffres sont des constats d'instruction, mesurés sans critère écrit avant l'essai, à remesurer en J3-g2b. Désaccord factuel de `monnaie` avec `macro` (écart levier − F de −2,5e−4 à +5,9e−4 ; « racine dominante celle de F » vraie à taux exogène seulement) intégré au texte ; relecture de `macro` en J3-g2b.
- **P618** (Q10, colonne « Publié ») : question « Colonne « Publié » de outils/contre_epreuve_financement.py (#66) : elle compare aussi les lignes « socle » à des valeurs de la fiche, que ni la fiche ni la spécification n'ont jamais publiées pour le socle. Que faire en J3-g2b ? » ; réponse « **Requalifier (Recommandé, monnaie)** ». Effet : colonne gardée pour la seule configuration « fiche », étiquetée « fiche § 3.N, calibration indicative » ; aucune valeur publiée sur les lignes « socle » ; `sec:ecartees` retiré des sources de ces lignes (`outils/contre_epreuve_financement.py:720-735`) ; seul `outils/maquette_conjointe.py` relié au texte en vigueur ; commit `code:` en J3-g2b, avec #280.

### Décision P619 (rang 1 de la ligne 16 quinquies, règle des deux outils de #277), 21/12/2026

Source : **questionnaire de séance du 21/12/2026, avant le code du rang 5** (réponse relevée mot pour mot), sur la règle de `monnaie` (pilote), amendements M1 à M4 de `macro` intégrés, sans désaccord. Texte : corps de la PR #282, section « Rang 1 — règle des deux outils de #277 (R277 consolidée) ». La réponse suit la recommandation.
- **P619** (#277, R277 consolidée) : question « Visa de la règle des deux outils de #277 (R277 consolidée, monnaie pilote, macro d'accord), avant le code du rang 5. […] Quel choix ? » ; réponse « **Viser R277 consolidée (Recommandé)** ». Effet : R277-0 à R277-8 deviennent le critère du rang 5 (critère 6 du § 1) ; point 6 de P603 étendu aux t½ (27 lignes du tableau du critère S2 et #88, à 4 décimales, couverts seulement par l'empreinte brute ; R277-5) ; trois assertions de `tests/unitaires/test_mesures_longues.py` (l. 281, 321, 322-323) changent avec le point 2 de P603 (R277-6) ; empreintes de prototype (`6b322216…`, `c85a8097…`) indicatives, non publiées ; les trois empreintes normalisées (`08c732ba…`, `73081702…`, `2e0510d4…`) republiées une seule fois au rang 5, tableau avant / après et visa du mainteneur (R277-8, précédent P586).

**Points ouverts au 21/12/2026, après P619** :
- instruits par un expert, sans décision du mainteneur (P601) : #270, D1 ; #261, creux ex æquo ; texte entier : historique, partie M ;
- correctif rapide de #216, point 1 (P598) : fait, `c9e1dfa` (`CLAUDE.md`, règle « Mots-clés de fermeture dans le seul corps de PR »), branche temporaire `claude/laughing-gates-2masxb`, PR #281 vers `main`, sans fermeture (#216 reste ouverte) ; **fusionnée le 21/12/2026 à 13:37:34 UTC, `681a9af`** ; `main` fusionnée dans la branche de travail par `5a34296` (`git merge-base --is-ancestor origin/main HEAD` vérifié à `a5d9a24`) ;
- #277 : règle visée (P619) ; rang 5 à faire, puis visa du mainteneur sur les empreintes (P586) ;
- #280 : tranchée (P617, P618) ; republication en J3-g2b, après #253 ; relecture de `macro` sur le texte amendé ;
- #283 : créée (P616), à rattacher au prochain point d'étape ;
- préalables de J3-g1 :
  - P419 tranchée par P612 ; note datée de la docstring à écrire en J3-g1 ;
  - #229 : tranchée (P615, option (ii-b)), en J3-g1b ; corps de l'issue à corriger ;
  - annotations de l'ADR 0014 (#159, #161) et de l'ADR 0017 (P615), au rang 0 de J3-g1 ;
  - redécoupage au point d'étape qui la précède ;
- reportés : « 2,63 % au tour 2 401 » (#273).

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; critère S1 (J3) tenu sur le moteur (ligne 15, PR #232, `0a80260`, P446) ; C7 calibrée, λ_e = 2,7 sous Ball (1994) (ligne 15 bis, PR #240, `21b0fe5`, M37, P474) ; critère F2 (J3) tenu (ligne 15 ter, PR #249, `338c5b0`, P509) ; **recalibration de λ_e à 2,5 par an** (M38, confirmée sous raison corrigée par P533 ; ligne 15 quater : C7 « tenu, non robuste à a_I ×2 », critère S1 (J3) et critère F2 (J3) rejugés et tenus ; PR #260, `805460d`, 12/12/2026) ; critère S2 (J3) tenu et lignes (s) de I1 jugées (ligne 16, PR #265, `1b771c6`, P557, P561) ; trajectoires republiées (#88, partie J3, #111, #214, #267 ; ligne 16 bis, PR #268, `bef5b22`, 20/12/2026) ; outils des mesures repris (#274, #271, #270, #261 ; ligne 16 ter, PR #276, `09c6913`, 21/12/2026) ; statut des instabilités 17 et 18 et suites de la maquette (#275, #192, #262, #278, #207 ; ligne 16 quater, PR #279, `e5cbb22`, 21/12/2026) ; restent G1, H1, les suites du script et les empreintes LAPACK (ligne 16 quinquies en cours, J3-g2a3), le chemin chaud (J3-g1), le budget, les références et le passage (J3-g2b) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau (PR #232 à #268 comprises) et paragraphe d'introduction des renvois : historique, partie N, complément du 21/12/2026, § 7 (lignes des PR #276 et #268 comprises, telles qu'à `e5cbb22`), partie M, complément du 21/12/2026, § 7, partie L, complément du 20/12/2026, § 7, partie K, complément du 19/12/2026, § 7, puis partie J et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-g2a2-instabilites-et-maquette` | #279 | J3 (ligne 16 quater, J3-g2a2 « instabilités et maquette ») | **21/12/2026, 12:45:01 UTC, commit de fusion `e5cbb22`** (parents `09c6913`, `0204eba`) | Fermées : #275, #262, #192, #278, #207, et elles seules (12:45:03 à 12:45:05 UTC). 18 commits hors fusion (4 `code:`, 5 `tests:`, 9 `docs:` ; `git rev-list --count --no-merges 09c6913..0204eba`), sans fusion de `main`. Aucun fichier de `src/` modifié (`git diff --stat 09c6913 e5cbb22 -- src/` vide). Résultats : 0,997444 publié (#262) ; statut « mesuré en maquette » redéfini (#275, P606) ; maquette `86d364cb…` → `279626d1…` (P607). Fable : 0 sur 3. CI verte à `0204eba` (4 contrôles ; « Tests » 10 min 04 s, 12:20:23 → 12:30:27 UTC) et sur `main` à `e5cbb22` (« Tests » `success`, check-runs relevés par la session le 21/12/2026). Fiche à la fusion : historique, partie N. Handoff de fin : `0204eba`. Issue née : #280 (P605). |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Lignes du 21/12/2026 de la ligne 16 quater et son compteur Fable : historique, partie N, complément du 21/12/2026, § 8 ; ligne du 20/12/2026 et compteur Fable de la ligne 16 ter : partie M, complément du 21/12/2026, § 8 ; lignes antérieures : partie L, partie K et « Lecture des renvois ».

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 21/12/2026 | Point d'étape après la fusion de la PR #279 et plan de la ligne 16 quinquies / `architect` / Opus, effort `medium` / point d'étape périodique (routine) ; critères signalés : une ligne placée (J3-g2a3 avant J3-g1), empreintes publiées republiées (#277), contrat partagé à venir en J3-g1 (#229 (ii), #159, #161) ; seuil du § 4.3 non atteint (J3-g1 non redécoupée) / `revue requise`, P609 à P614 rendues le jour même (questionnaires de séance) / Fable 0, reporté sur la ligne 16 quinquies. |
| 21/12/2026 | Instruction de #280 (instabilité 18 : chiffres de `50daa4c` à republier à T1 ; fait nouveau éventuel au regard de M28) / `macro`, pilote ; `monnaie` consulté / Opus, effort `medium` / question de fond hors branche (P611) / `revue requise`, rendue le 21/12/2026 ; consultation de `monnaie-approfondi`, Opus, effort `high` (jugement : validation de plan, deux lectures), `revue requise`, rendue / décisions P617 et P618 ; republication en J3-g2b. |
| 21/12/2026 | Confirmation de l'option (ii) de #229 (hypothèse ε < 1 de la tolérance du noyau, domaine d'un paramètre typé, ADR 0017, M35) / `macro-approfondi` / Opus, effort `high` / contrat partagé (`routage.md` § 4), sur décision du mainteneur (P613) / `revue requise`, rendue le 21/12/2026 / décisions P615 et P616 ; code et tests en J3-g1b. |

Compteur Fable : ligne 16 quater à sa fusion, **0 sur 3** (handoff `0204eba`) ; ligne 16 quinquies, au 21/12/2026, après P618 : 0 sur 3.

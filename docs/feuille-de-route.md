# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76, plafond de 60 ko) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à O et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 22/12/2026, rang 8 de la ligne 17 (`architect-approfondi` : consignation, décisions **P627 à P629**), branche à `c4139af`, rangs 0 à 7 faits, PR brouillon #286. `main` = `6a04047` (§ 7). Précédentes : rang 0 de la ligne 17 (P624 à P626), texte à `afeb4ae` ; tête condensée au rang 0 (P76, P570) : historique, partie O ; antérieures : parties O à A.

## 1. Branche de travail en cours

**Ligne 17, J3-g1a « chemin chaud : grandeurs d'ouverture et localité »** : `claude/j3-g1a-chemin-chaud`, créée le 22/12/2026 par la session depuis `main` = `6a04047` (fusion de la PR #282) ; PR brouillon #286. Plan : point d'étape d'`architect-approfondi` du 22/12/2026, approuvé par le mainteneur (**P624 à P626**). J3-g1b suit (§ 2, ligne 17 bis). Ligne 16 quinquies, fusionnée : § 7 ; sa fiche à la fusion : historique, partie O.

**But** : une seule écriture de chaque conversion et de chaque lecture nette, trajectoires identiques au bit. Aucun gain de temps mesurable n'est attendu (P625).

**Périmètre**, fermé, quatre issues, dans cet ordre ; dans le corps de la PR, une ligne `Closes` par issue :
- **#156** (bloc 7 : lecture nette de D_H et D_F dans B4 et B5, non en phase 6) : `Closes` ;
- **#159** (f(π\*_t) calculé une fois par pas) : `Closes` ;
- **#161** (i_L/n_a et i_D/n_a convertis une fois par pas ; produits non publiés, P625) : `Closes` ;
- **#160** (contrôles d'`etat_de_cloture` : tous gardés, voie de chacun documentée, P626) : `Closes`.

Rien d'autre : tout ajout demande l'accord du mainteneur et se note dans la PR. **Hors périmètre** :
- #110, #228, #220, #250, #229 et l'annotation de l'ADR 0017 (J3-g1b) ;
- #284 (change une empreinte de banc, § 3), #285 (J3-g2b) ; #283 (J4) ;
- i_CB/n_a, converti quatre fois par pas (`banque.py:159`, `banque_centrale.py:172` et `178`, `finances_publiques.py:321` ; numéros de ligne à `6a04047`) : i_CB est écrit en phase 1, ce n'est pas une grandeur d'ouverture ; constat noté dans la PR.

**Experts** : `monnaie`, pilote du bloc 7 (#156 ; B3 à B5 de #161) ; `macro`, pilote des blocs 1, 6 et 9 (#159, #160 ; F3, S7 et E5 de #161) ; `jeu` et `app-review` : non déclenchés ; désaccord : le mainteneur tranche.

| Rang | Issue | Travail | Agent, fiche | Circuit ; domaine | Effet attendu ; point d'arrêt |
|---|---|---|---|---|---|
| 0 | — | Point d'étape, P624 à P626, partie O de l'historique et condensation de la tête, annotation de l'ADR 0014, `CONTEXT.md` (grandeur calculée à l'ouverture, croissance tendancielle) | `architect-approfondi` ; session (commits) | — ; `docs:` | aucun |
| 1 | — | Mesures « avant » : empreintes de `6a04047` (`outils/empreintes_des_bancs.py --ecrire`, hors dépôt) ; coût P57 et noyau seul de la CI de `6a04047` | session | — | globale `21a618a2…` attendue |
| 2 | #156 | `max(0 ; ·)` dans `interets_sur_depots` et `resultat` ; `phase_6` passe D_H et D_F bruts ; contrôle de localité étendu au bloc 7 ; appel direct à D < 0 | `coder` → `audit` ; `monnaie` | 3 ; `code:`, `tests:` | banc en code 0 |
| 3 | #159 | Grandeur `facteur_pi_etoile`, juste avant `pi_etoile_pas` ; test de décompte | `coder` → `audit` ; `macro` | 3 ; `code:`, `tests:` | banc en code 3 |
| 4 | #161 | Grandeurs `i_L_pas` et `i_D_pas`, après `gamma_e` ; trois déclarations de siège (phase 6) ; point 7 du contrôle statique étendu ; test de décompte | `coder` → `audit` ; `monnaie`, `macro` | 3 ; `code:`, `tests:` | banc en code 3 |
| 5 | #160 | Docstring d'`etat_de_cloture` : voie qui garantit chaque contrôle, ou « seul contrôle » ; aucun contrôle retiré | `coder` → `audit` ; `macro` | 3 ; `code:` | banc en code 0 |
| 6 | #156, #159, #161 (#160 si besoin) | Un seul passage, un commit par issue : `sec:cadre-calendrier` (liste et règle des conversions partagées), `eq:moteur-croissance-nominale-attendue`, tableaux des phases des blocs 6, 7 et 9, `sec:banque` | `docwriter` ; `macro`, `monnaie` | règle 9 ; `docs:` | aucun label nouveau |
| 7 | toutes | Revue finale complète (règle 10), puis `/code-review` | `audit` | — | corrections revues sur leur diff |
| 8 | — | Mesures « après » ; consignation ; handoff en dernier commit ; `controle_handoff.sh` ; CI ; sortie du brouillon ; fusion | `architect` ; session ; mainteneur | `docs:` | vérifier que #156, #159, #160 et #161 sont fermées, et elles seules |

**État** (22/12/2026 ; vérifications et batteries rapportées par la session, détail dans la PR #286) :
- **0** : point d'étape hors branche (§ 8), P624 à P626, écriture du rang 0 : `309a731`, `afeb4ae`.
- **1** : mesures « avant » à `6a04047` : banc d'empreintes, globale `21a618a2…` ; `outils/etat_stationnaire.py`, `966a6e45…` (code 0) ; `outils/mesures_de_linearisation.py --strict`, SHA-256 normalisée `c85a8097…` (code 1, attendu, #272).
- **2** : #156, `cd00ec7`, `caa67f3` ; banc en code 0.
- **3** : #159, `21d68cd`, `33d226b` ; banc en code 3, globale inchangée.
- **4** : #161, `523c935`, `14ba5f1` ; banc en code 3, globale inchangée ; arrêt avant commit sur un refus déplacé, accepté (P627, complétée par P628).
- **5** : #160, `95e1ed1` ; docstring seule.
- **6** : `docwriter`, `54ac06d` (#156), `7254a50` (#159), `6160fa7` (#161) ; validés par `monnaie` et `macro`.
- **7** : `audit` sur la branche entière : conforme avec réserves, quatre constats mineurs. m1 : numéros de ligne d'i_CB/n_a datés de `6a04047` (ci-dessus) ; m2 : corps de la PR, par la session ; m3 : docstring d'`etat/banque.py`, `9dec607` ; m4 : lecteurs de D̃_H et D̃_F, table des symboles, `c4139af` (`docs:`, #156). `/code-review` (effort `medium`) : aucune constatation importante. Batteries à `6160fa7` : unitaires 2 846 passed, 2 skipped, 3 xfailed ; invariants 1 072 passed, 3 skipped, 5 xfailed ; concordance et matrices « Aucun écart. » ; 76 tests ajoutés. Contrôle P366 vide sur les 14 commits de `309a731` à `c4139af`.
- **8** : consignation (le présent texte). Restent : handoff en dernier commit, `controle_handoff.sh`, CI, sortie du brouillon, fusion, contrôle des fermetures.

**Coût en CI** (noyau seul en ms par pas ; socle complet en ms par pays-semaine ; durée du job « Tests »). Aucune condition d'arrêt atteinte : 0,5 ms et 15 min ne sont pas dépassés.

| Commit | Processeur | Noyau seul | Socle complet | « Tests » |
|---|---|---|---|---|
| `6a04047` (`main`, avant) | AMD EPYC 9V74 | 0,3066 | 0,0834 | 9 min 59 s |
| `33d226b` (#159) | AMD EPYC 9V74 | 0,3105 | 0,0837 | 9 min 58 s |
| `caa67f3` (#156) | Intel Xeon 6973P-C | 0,3291 | 0,0884 | 10 min 19 s |
| `afeb4ae` (avant tout code) | AMD EPYC 7763 | 0,4822 | 0,1304 | 14 min 45 s |
| `14ba5f1` (#161 ; exécution annulée en fin de job) | AMD EPYC 7763 | 0,4913 | 0,1313 | sans objet |
| `6160fa7` (#156, #159, #161, #160) | AMD EPYC 7763 | 0,4926 | 0,1308 | 15 min 00 s |

Sur le 7763, 14 exécutions antérieures au code de la branche donnent déjà 0,4795 à 0,4980 ms et 13 min 44 s à 14 min 54 s (relevé de la session par `gh api`, 60 exécutions réussies : les échecs éventuels n'y sont pas). L'écart de la branche reste dans cette dispersion.

**Mesures préalables** (prototype hors dépôt, 720 pas, huit bancs, trois π\*, 22/12/2026) : #156 seul, code 0 ; #159 seul, code 3 ; #156, #159 et #161 ensemble, code 3, globale égale à celle de `6a04047` (`21a618a2…`) ; tests d'invariants sans échec (`test_archive_*` non lancés). Coût sur la plateforme de référence à `6a04047` (run 50986624328, AMD EPYC 9V74) : socle complet 0,3613 ms par pas, soit 0,0834 ms par pays-semaine ; noyau seul 0,3066 ms par pas.

**Ordre** : #156 d'abord (seul en code 0, même méthode `Banque.phase_6` que #161) ; #159 avant #161 (même module `ouverture.py`) ; #160 en dernier (docstring). Aucun résultat ne change.

**Regroupements flottants interdits** (ils changeraient un arrondi, ou ne garantiraient pas l'identité au bit) :
- B5 garde i_D (D_H + D_F), qui n'est pas la somme des deux termes de B4 ;
- Γ^e = `facteur_g` × f(π\*_t), f lu tel quel, jamais reconstruit par 1 + `pi_etoile_pas` ;
- ordre des termes de F3, E5 et B5 inchangé ;
- (1 − δ/n_a) K n'est pas réécrit en K − δK/n_a.

**Critères d'acceptation** (écrits avant l'essai) :
1. **Commun** :
   - banc d'empreintes contre `6a04047`, sur une même machine : code 0 (#156, #160) ou 3 (#159, #161), jamais 1 ni 2 ;
   - quatre batteries vertes en tête de chaque paire `code:` / `tests:` poussée ;
   - marques d'échec attendu inchangées (3 unitaires, 5 invariants) ;
   - sorties d'`outils/etat_stationnaire.py` et d'`outils/mesures_de_linearisation.py --strict` identiques à l'octet, code de sortie compris ;
     - *correction prospective du 22/12/2026* : mal posé pour la linéarisation, dont la sortie contient des durées (deux exécutions du même code diffèrent). À la lettre, **non tenu** au rang 2, par ces seules lignes ; à partir du rang 3, il se lit sur la SHA-256 normalisée (R277-3), inchangée ;
   - verdicts inchangés : test zéro, critères S1, F2 et S2 (J3) ;
   - `VERSION_SCHEMA` à 5 ; labels et balises en nombre inchangé ; aucune exemption nouvelle de « conversion unique » ;
   - coût P57 et noyau seul publiés avant et après, avec le modèle du processeur, sans seuil de gain ;
   - contrôle P366 vide ; au plus 30 s de tests ajoutées par rang (P455).
2. **#156** :
   - aucun `max` dans la classe `Banque` ;
   - B4 et B5 égales au bit (`float.hex`) à l'ancienne composition, sur les poussières, ±0 et un lot tiré à graine déclarée ;
   - lectures brutes du bloc 7 : `fonds_propres` (D_H, D_F), et elles seules.
3. **#159** :
   - f(π\*_t) calculé une fois par pas ;
   - Γ^e, γ^e et π^{∗,pas} identiques au bit, à π\* ∈ {0 ; 2 % ; 10 %} et g_N ∈ {0 ; 0,001 ; 0,005} ;
   - aucun siège de bloc ne déclare `facteur_pi_etoile`.
4. **#161** :
   - i_L/n_a et i_D/n_a convertis une fois par pas ;
   - `par_pas` appliqué à `i_L` ou `i_D` dans un bloc refusé par le contrôle statique, module fictif à l'appui ;
   - aucun produit publié, aucune lecture du grand livre ajoutée ;
   - B3, B4, B5, F3, S7 et E5 conformes à leurs labels.
5. **#160** :
   - `git diff` limité à la docstring ;
   - chaque contrôle y a sa voie, ou la mention « seul contrôle » ;
   - refus toujours couverts par `test_etat_de_cloture_*` (`tests/unitaires/test_etat.py`).

**Conditions d'arrêt** (rapport au mainteneur avant tout commit) :
- banc d'empreintes en code 1 ou 2 ; sortie d'outil ou verdict changé ;
- pas, étape ou bloc d'un refus existant modifié ;
- besoin de toucher `noyau/`, les champs du schéma d'état ou `PHASES` ;
- quatrième grandeur d'ouverture nouvelle, ou exemption nouvelle ;
- part d'un bloc au-delà de 0,48 ms par pas, ou noyau seul au-delà de 0,5 ms, sur la plateforme de référence ;
- seconde reprise `coder` → `audit` sur une issue ; job « Tests » au-delà de 15 min à deux mesures (P360, P391) ; Fable au-delà de 3.

**Visas** : mainteneur, P624 à P626, puis P627 et P628 (refus déplacé par #161), rendues ; aucun visa de résultat, aucun ne change ; `monnaie`, rangs 2, 4 et 6 ; `macro`, rangs 3 à 6.

**Sortie du brouillon** (ADR 0018) : rangs 0 à 7 faits ; consignation, puis handoff en dernier commit ; `bash .claude/outils/controle_handoff.sh origin/claude/j3-g1a-chemin-chaud` au statut 0 ; CI verte sur ce commit.

**Vigilance** :
- commits `code:` et `tests:` d'une même issue poussés ensemble : le premier seul fait échouer les tests de déclaration (#161) et de liste des grandeurs (#159, #161) ;
- `tests/invariants/socle_partiel.py` non modifié : il construit les bancs d'empreintes ;
- la part P57 des blocs 6, 7 et 9 peut baisser et le noyau seul monter (trois écritures de plus en phase 0) : effet attendu, non une régression ;
- mots-clés de fermeture dans le seul corps de PR (#216).

**Escalades, relances et arrêts** (détail : lignes de la PR) : rang 0 par `architect-approfondi` (Opus, effort `high`) ; rang 4, `macro` et `monnaie` (Opus, effort `medium`) : condition d'arrêt « refus existant modifié », arrêt avant le commit de #161, tranché par P627 ; le cas de i_D, omis de la question, a été soumis après le commit et le push (P628). Compteur Fable : 0 sur 3.

## 2. Branches suivantes

Les branches fusionnées sont au § 7. Lignes antérieures du présent tableau (dont la ligne 16 quinquies à sa fusion) et paragraphes de renvoi : historique, partie O, complément du 22/12/2026, § 2, puis partie N, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune. J3-g2a (P326) : trois lignes fusionnées (16 ter, 16 quater, 16 quinquies). J3-g1 : deux lignes, 17 et 17 bis (P624).

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 17 | J3-g1a « chemin chaud : grandeurs d'ouverture et localité », `claude/j3-g1a-chemin-chaud`, **en cours depuis le 22/12/2026** (rangs 0 à 7 faits, § 1 ; P624 à P629) | #156, #159, #161, #160 (chacune `Closes`) | Forme du moteur, vérifiable d'un bloc par le banc d'empreintes ; avant #228, qui mesure le coût final. |
| 17 bis | J3-g1b « coût en CI, bancs et domaine de ε » | #110, #228, #220 (P385), #250 (P497), #229 (P615) | **Après la ligne 17 (P624)**, sans changement de résultat ; avant G1. #110 : point 1 fait (P455), reste la colonne « processeur ». #228 : au moins trois exécutions de CI, après #159 et #161 ; marges minces sur l'EPYC 7763 (§ 4, points ouverts). #220 avec la note datée de P612 (docstring de `classer_l_arret`, classe « famille de #195 » maintenue). #229, option (ii-b) : 0 < ε < 1, domaine déclaré sur `TOLERANCE_IDENTITE_PAS` et vérifié par le noyau à chaque ouverture (`_verifier_tolerance`) ; annotation de l'ADR 0017 (section III, point 13) au rang 0 de cette ligne, `CONTEXT.md` (« Tolérance ε »), spécification au passage de `docwriter`. |
| 18 | J3-g2b « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #216 point 2 (P598), #280 (P611, P617, P618), #284, #285 ; #254 au passage du J3 (P520) | Dix exécutions, premières références, passage de J3. #280 avec #189 (même outil) : M28 maintenue, motif précisé, texte amendé de `monnaie` (P617) ; republication de `tab:instabilites` ligne 18 et de `sec:ecartees`, tableau avant / après, visa et relecture de `macro` ; colonne « Publié » requalifiée, commit `code:` avec #280 (P618). **À redécouper** au point d'étape qui la précède ; proposition du 22/12/2026 : d'abord script, maquette et oracles (#189, #280, #284, #285, #177), puis budget, références et passage (G1, références, #179 avec #216 point 2, #254). |

**J4, ligne « refus typés hors du sentier »** (P316), indicative : #194, #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418) ; #120 avec #283. **J4, scénarios appariés** : #269 (partie J4 de #88, P564) avec #56 et #89 ; #273 (mémoire du taux neutre, P575, P580).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2b). Aucune issue à créer au 22/12/2026. Créations antérieures : historique, parties O, N et M.

## 3. Issues hors plan

*Relevé du 22/12/2026, rang 8 de la ligne 17* : **75 issues ouvertes** (`gh api "repos/Gerard-Garey/projet_macro/issues?state=open&per_page=100&page=N"`, hors PR, `architect-approfondi`) : les 74 du relevé du rang 0, plus #287 (P629). PR ouverte : #286. Relevé du rang 0 : historique, partie O, complément du rang 8 de la ligne 17 ; relevés antérieurs et lignes des issues fermées : complément du 22/12/2026, § 3, puis partie N. Remarques condensées ci-dessous.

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
| #110 | Processeur de l'exécuteur en CI | **J3-g1b** (P624) ; point 1 fait (PR #239, P455) | reste la colonne « processeur » de `outils/releve_cout_ci.py` ; avec #228 |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295), avec #283 | option (a) de P82 maintenue |
| #135 | `tab:phases` et levier de taux au J4 | J4 | recoupe #54, #56 |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4 ; crise au J6 | lien #247 |
| #148 | B_Bk, B_CB ≥ 0 sans contrôle sous rachat net | J4, instruction de `monnaie` avant (P178) | inactif au socle |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #155 | Durée d'une partie | avant le J4 (P180) | décisions du mainteneur |
| #156 | Bloc 7 : lecture nette de D_H et D_F hors de la phase 6 | **ligne 17, `Closes`** (P624) | `monnaie` ; banc d'empreintes en code 0 sur prototype |
| #159, #160, #161 | f(π\*_t) deux fois ; contrôles refaits ; i_L/n_a et i_D/n_a recalculés | **ligne 17, `Closes`** (P624) | #159, #161 : conversions seules (P625) ; #160 : contrôles gardés et documentés (P626) |
| #164 | δ et consommation de capital fixe ; dividendes dans la valeur ajoutée | hors branche (P214) | née de #92 |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de #130 |
| #177 | Concordance : balise d'un label dans le module de son radical | J3-g2b | question du mainteneur avant |
| #179 | CI : identité au bit de la sortie du script d'état stationnaire | J3-g2b, avec #216 point 2 (P598), après #285 | empreinte normalisée de #271 en place (P587) |
| #189 | Maquette : sortie dépendante des numéros de ligne du `.tex` | J3-g2b, avec #179 (P300) et #280 (P611) | décalage accepté par P607 (#207) ; relevé de #262 en place |
| #194, #197, #199, #201, #202 | Refus typés hors du sentier (N1 à N6) | J4, ligne « refus typés » (P316) | ADR 0016 ; avec Q-a, #226, #227 (P418) |
| #216 | Mots-clés de fermeture dans les messages de commit | point 1 fait (PR #281, `681a9af`) ; point 2 (script de CI) : J3-g2b, avec #179 (P598) | vigilance (§ 1) |
| #220 | Banc des bornes sous chocs : doublons, mineurs de la PR #218 | **J3-g1b** (P385, P624) | avec #250 et la note de P612 (même fichier) |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017) | J5 ou J7 (P394) | `etat/` |
| #223 | Bloc 8 : taux directeur négatif durable ; plancher (P181) | avant J4 (P398) | ↔ #88 (point 2), #81, #248 |
| #224 | Bloc 9 : priorité de caisse effective | avant J6 (P399) | `macro` pilote ; restitution par #82 |
| #226, #227 | Résolveur sous E8 RD ; identité cumulée sur son incrément | instruction hors branche, puis J4, « refus typés » (P418) | #226 : `monnaie` ; #227 : `macro`, option (i) ou (ii) |
| #228, #229 | Coût du noyau seul en CI ; hypothèse ε < 1 | **J3-g1b** (P418, P615, P624) | #228 mesure après #159 et #161 ; #229 : option (ii-b) (P615), ADR 0017 annotée au rang 0 de J3-g1b ; correction du corps de #229 autorisée le 22/12/2026 (session) |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer | hors plan : relecture intégrale avant le J4 (P452) | créée contre la recommandation d'`architect` |
| #242 | Restitution de la règle de taux | J4, avec #54, #135 | `app-review`, `jeu` |
| #245 | BC3 : ancrage des anticipations distinct du gain d'apprentissage | hors plan ; fiche comparative sur décision du mainteneur (rouvrirait M32) | avec #263 |
| #246 | Coefficient d'Okun du modèle | J4, avec #46 | `macro` |
| #247 | ti → 0 quand l'inflation se désancre de π\* | J4, avec #143 ; instruction de `macro` avant | marque maintenue (P526) ; avec #263 |
| #248 | C219 (v) : identité au bit de M36 rompue à π\* = 0 sous −5 % | avant le J4, avec #223 | défaut masqué à λ_e = 2,5 (P525) |
| #250 | Tests : marque de T2 renvoyée à #163 ; champs d'un arrêt lus avant son type | **J3-g1b**, avec #220 (P497, P624) | `enhancement` |
| #251 | Test zéro, B19 : égalités à 10⁻¹² rompues à échelle effondrée | avant les scénarios du J4 (P498) | ADR 0017 |
| #254 | Spécification : statut « proposée » de l'encadré des critères J3 | J3-g2b, au passage du J3 (P520) | décision du mainteneur |
| #263 | Sources des anticipations : H4 et S1 lisent π\*, T3 et BC3 lisent π^e | **hors plan** : instruction hors branche, `macro` pilote, `monnaie`, `jeu`, avec #247, #245 et #54 | une correction rouvrirait M27 et M28 ; #263 → #266 |
| #264 | Relire à la source les citations de Ball (1993 ; 1994) | **hors branche**, dès que la source répond ; avant la revue de fond de `monnaie` du passage de J3 | P532 ; #264 → M37, M38 |
| #266 | Point fixe à taux directeur tenu (palier de C46) | **hors ligne, après #263** (P550) | ↔ #80 |
| #269 | J4 : scénario apparié après un choc budgétaire permanent (partie J4 de #88) | J4, scénarios appariés (P564) | avec #56 et #89 ; #89 dépend de #269 |
| #272 | Ligne 4 de I1 : cycle des stocks à prix figé de 111,5 tours (non tenu) | hors branche, échec attendu ; écho au J4 avec `jeu` (P575) | née de #267 ; empreinte citée `d024a746…` → `73081702…`, commentaire 7907173332 (P600) |
| #273 | Mémoire du taux neutre retenu par la règle | J4 (P575) | points 4 à 7 de `jeu` (P580) ; P578 |
| #280 | Instabilité 18 : chiffres de `50daa4c` non reproduits à T1 ; levier sur p K^vol stable au socle (0,9968 à 0,9980) | J3-g2b avec #189 (P611) | instruite hors branche (`macro` pilote, `monnaie-approfondi`) ; pas de fait nouveau, M28 maintenue, motif précisé (P617) ; colonne « Publié » requalifiée (P618) ; visa de `macro` |
| #283 | Table du cadre : domaines non vérifiés à la construction d'un `Cadre` varié | **J4, « refus typés », avec #120** | née de P616 ; même objet que #120 ; aucune valeur du dépôt ne l'atteint ; deux lectures de la spécification, à trancher alors par le mainteneur |
| #284 | Tests : oracles de G_r, Γ̄ et du facteur du salaire restés sur l'ancienne forme | **J3-g2b, avant les premières références** ; jamais en ligne 17 | `macro` ; aligner `tests/invariants/socle_partiel.py:206` change l'empreinte du banc « essai pur » à π\* = 10 % (code 1, mesure du 22/12/2026) ; commentaire autorisé (session) |
| #285 | Section superneutralité : lignes encore « nan » et « inf » | **J3-g2b, avant #179** (même script) | inatteignable sur T1 ; sortie de T1 à l'octet |
| #287 | Tests : câblage de E5 en phase 6 éprouvé par un seul test indirect (τ_F = 0 au socle) | **à rattacher au prochain point d'étape** (`needs-triage`) | `macro` (bloc 9), P629 ; constat d'`audit` sur #161, défaut de couverture antérieur à la branche ; tests seuls |

**Points ouverts sans issue** : historique, partie K, complément du 19/12/2026, § 3 (quatre points, inchangés : mutant B_Bk/Res, J6, P116 ; réserves mineures de J3-d2 ; divergences de l'ADR 0013 relevées par l'ADR 0014 ; exception au contrat F3, P265).

**Dépendances, mise à jour du 22/12/2026** (celles du 21/12/2026 : historique, partie O, complément du 22/12/2026, § 3) :
- **levées** par la fusion de la PR #282 : ligne 16 quinquies → J3-g1 ; #204 → #205 → #206 ; rangs 2 à 4 → #277 ; #253 → #280 et colonne « Publié » (P618) ; P608 ↔ #277 ; #277 ↔ #179 ; fusion de la PR #281 → branche de travail ;
- **transformées** :
  - #229 → J3-g1b (P615) devient « annotation de l'ADR 0017, rang 0 de J3-g1b → code de #229 » ;
  - annotations de l'ADR 0014 → #159, #161 devient « annotation du 22/12/2026 → #156, #159, #160, #161 » ;
- **ajoutées** : ligne 17 → ligne 17 bis (P624) ; #159, #161 → #228 (trois écritures de plus en phase 0 dans le coût du noyau seul) ; #284 → premières références ; #285 → #179 ; #283 ↔ #120 ; #161 → #287 (câblage de E5, rang 8) ;
- **maintenues** : #280 → J3-g2b, avec #189 (P611) ; #229 ↔ #283 ; #284 ↔ #280 ; #216 point 2 ↔ #179 ; #88 → #269 → #89 ; #88 (point 2) ↔ #223 ; #267 ↔ #56 ; #263 → #266 ; #266 ↔ #80 ; #263 ↔ #247, #245, #54 ; #264 → M37, M38 ; les listes antérieures (historique, parties O à K) qui ne sont ni levées ni transformées.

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

### Décisions P615 à P619 (instructions hors branche de #229 et de #280 ; rang 1 de la ligne 16 quinquies), 21/12/2026 (index)

Texte : historique, partie N, complément du 21/12/2026, rang 7 de la ligne 16 quinquies, § 4 (copié sans modification de la tête à `71b4b4e`, avec les points ouverts après P619), en vigueur. Rappels :
- P615 : #229, option (ii-b) : 0 < ε < 1, paramètre typé et noyau, en J3-g1b ; annotation de l'ADR 0017 ;
- P616 : #283 créée ;
- P617 : M28 maintenue, motif précisé de façon prospective ; republication de #280 en J3-g2b ;
- P618 : colonne « Publié » de la contre-épreuve requalifiée, en J3-g2b ;
- P619 : règle R277 consolidée de #277 visée (R277-0 à R277-8, critère 6 du § 1 ; texte : PR #282, section « Rang 1 ») ; empreintes republiées une seule fois au rang 5, avec visa du mainteneur (P620).

### Décisions P620 à P622 (rangs 5 et 6 de la ligne 16 quinquies), 21/12/2026 (index)

Texte : historique, partie N, complément du 21/12/2026, rang 8 de la ligne 16 quinquies, § 4 (copié sans modification de la tête à `66a41cc`, avec les points ouverts après P622), en vigueur. Rappels :
- P620 : empreintes de #277 visées, republiées par `71b4b4e` ; marge des lectures de la linéarisation corrigée (prospectif) ; ADR 0008 annoté ;
- P621 : écart d'invariance de la superneutralité republié avec #206 (`7a25e4d`) ;
- P622 : décalage de la maquette pris en compte (numéros de ligne seuls, #189).

### Décision P623 (rang 7 de la ligne 16 quinquies), 21/12/2026 (index)

Texte : historique, partie O, complément du 22/12/2026, § 4 (copié sans modification de la tête à `6a04047`, avec les points ouverts après P623), en vigueur. Rappel : #284 et #285 créées, hors périmètre de la ligne 16 quinquies.

### Décisions P624 à P626 (point d'étape après la fusion de la PR #282, rang 0 de la ligne 17), 22/12/2026

Source : **questionnaire de séance du 22/12/2026** (questions de la session, réponses transmises par elle), sur le point d'étape d'`architect-approfondi` du même jour. Chaque réponse suit la recommandation.
- **P624** : question « Les neuf issues du « chemin chaud » (J3-g1) dépassent la règle de trois à cinq par branche. Quelle branche ouvrir ? » ; réponse « **Deux branches (Recommandé)** ». Effet : J3-g1a (#156, #159, #161, #160 ; ligne 17, § 1), puis J3-g1b (#110, #228, #220, #250, #229 ; ligne 17 bis, § 2).
- **P625** : question « Le facteur mensuel de la cible d'inflation est calculé deux fois par pas, les taux mensuels du crédit et des dépôts trois fois chacun. Faut-il les calculer une seule fois, à l'ouverture ? Le prototype donne des trajectoires identiques au bit, mais aucun gain de temps mesurable (0,083 ms par pays-semaine pour un budget de 1 ms). » ; réponse « **Les conversions seules (Recommandé)** ». Effet : trois grandeurs d'ouverture de plus (`facteur_pi_etoile`, `i_L_pas`, `i_D_pas`), treize en tout ; aucun produit publié ; ADR 0014, annotation du 22/12/2026, points 1 à 4.
- **P626** : question « En fin de pas, le moteur revérifie l'état (champs, identité, types), en partie déjà garanti ailleurs (#160). Retirer ces contrôles gagnerait environ 6 µs par pas, soit 1 % environ, et modifierait l'ADR 0014 qui les prescrit. Que faire ? » ; réponse « **Tout garder, documenter (Recommandé)** ». Effet : aucun contrôle retiré ; voie de chacun écrite dans la docstring d'`etat_de_cloture` ; piste écartée consignée (même annotation, point 5) ; #160 fermée par la ligne 17.
- **Sans numéro**, même questionnaire : commentaire sur #284 (empreinte du banc « essai pur ») et correction du corps de #229 (P615) autorisés, faits le 22/12/2026 (constat de #284 remesuré par la session : code 1, seul « essai pur » à π\* = 10 % change).

### Décisions P627 à P629 (rangs 4 à 7 de la ligne 17), 22/12/2026

Source : **questionnaires de séance du 22/12/2026** (questions de la session, réponses transmises par elle).
- **P627** (#161, i_L), rendue **avant** le commit de #161 : question « #161 déplace un refus existant, ce que le plan range parmi les conditions d'arrêt. Un taux du crédit i_L infini ou NaN, forcé dans un état déjà construit, était refusé en phase 2 par le bloc investissement ; il l'est désormais dès la phase 0, avec un message sans pas ni bloc. Le moteur ne peut pas produire ce cas : `audit` a vérifié l'état initial, la reprise de sauvegarde et l'écriture en fin de pas, qui refusent tous ces valeurs. L'acceptez-vous ? » ; réponse « **Accepter (Recommandé)** ». Effet : #161 commitée (`523c935`, `14ba5f1`).
- **P628** (#161, i_D), rendue **après** le commit et le push de #161 : la question de P627 ne mentionnait pas ce second refus déplacé. Question « Ma question sur #161 était incomplète : elle ne parlait que du taux du crédit i_L. Un taux des dépôts i_D infini ou NaN, forcé dans un état déjà construit, est lui aussi refusé plus tôt : en phase 0 au lieu de la phase 6, avec exactement le même type et le même message. Le cas est tout aussi inatteignable par le moteur (vérifié par `audit`). L'acceptez-vous aussi ? #161 est déjà commitée et poussée sur la branche, pas encore fusionnée. » ; réponse « **Accepter (Recommandé)** ». Effet : #161 maintenue telle quelle ; les deux refus sont décrits dans la spécification (`6160fa7`).
- **P629** : question « `audit` signale une couverture mince, antérieure à la branche : permuter i_L et i_D dans l'impôt des entreprises (E5) n'est détecté que par un seul test, indirect, car l'impôt est nul dans la configuration de base (τ_F = 0). Faut-il créer une issue pour un test direct à τ_F > 0 ? » ; réponse « **Créer l'issue (Recommandé)** ». Effet : #287 créée le 22/12/2026, hors périmètre (aucune fermeture par la PR #286).

**Points ouverts au 22/12/2026, rang 8 de la ligne 17** :
- ligne 17 : handoff, sortie du brouillon et fusion ; puis vérifier que #156, #159, #160 et #161 sont fermées, et elles seules, et consigner la fusion (§ 7) ;
- **CI sur l'AMD EPYC 7763, pour J3-g1b (#110, #228)** : le noyau seul y vaut 0,4795 à 0,4980 ms pour un seuil de 0,5 ms, et le job « Tests » y dure 13 min 44 s à 15 min 00 s pour une condition d'arrêt à 15 min. Un échec aléatoire de la CI est possible selon le processeur tiré ; le risque est antérieur à la ligne 17. Aucun seuil n'est décidé ici ;
- #287 : à rattacher au prochain point d'étape ;
- instruits par un expert, sans décision du mainteneur (P601) : #270, D1 ; #261, creux ex æquo ; texte entier : historique, partie M ;
- réserves laissées en l'état sur avis de `macro` (historique, partie O), dont la notation de G_r, (1 + g)^{1/n_a}, dans la spécification et trois libellés d'`outils/` : issue éventuelle, à proposer par `macro` ;
- #283 : deux lectures de la spécification, à trancher par le mainteneur au J4 ;
- redécoupage de J3-g2b, au point d'étape qui la précède ;
- reportés : « 2,63 % au tour 2 401 » (#273).

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; critère S1 (J3) tenu sur le moteur (ligne 15, PR #232, `0a80260`, P446) ; C7 calibrée, λ_e = 2,7 sous Ball (1994) (ligne 15 bis, PR #240, `21b0fe5`, M37, P474) ; critère F2 (J3) tenu (ligne 15 ter, PR #249, `338c5b0`, P509) ; **recalibration de λ_e à 2,5 par an** (M38, confirmée sous raison corrigée par P533 ; ligne 15 quater : C7 « tenu, non robuste à a_I ×2 », critère S1 (J3) et critère F2 (J3) rejugés et tenus ; PR #260, `805460d`, 12/12/2026) ; critère S2 (J3) tenu et lignes (s) de I1 jugées (ligne 16, PR #265, `1b771c6`, P557, P561) ; trajectoires republiées (#88, partie J3, #111, #214, #267 ; ligne 16 bis, PR #268, `bef5b22`, 20/12/2026) ; outils des mesures repris (#274, #271, #270, #261 ; ligne 16 ter, PR #276, `09c6913`, 21/12/2026) ; statut des instabilités 17 et 18 et suites de la maquette (#275, #192, #262, #278, #207 ; ligne 16 quater, PR #279, `e5cbb22`, 21/12/2026) ; suites du script et empreintes LAPACK (#204, #205, #206, #253, #277 ; ligne 16 quinquies, PR #282, `6a04047`, 22/12/2026) ; restent G1, H1, le chemin chaud (J3-g1a, ligne 17 en cours, puis J3-g1b), le budget, les références et le passage (J3-g2b) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau (PR #232 à #279 comprises) et paragraphes d'introduction des renvois : historique, partie O, complément du 22/12/2026, § 7 (ligne de la PR #279), puis parties N, M, L, K et J, § 7 de leurs compléments, et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-g2a3-suites-du-script-et-empreintes` | #282 | J3 (ligne 16 quinquies, J3-g2a3 « suites du script et empreintes LAPACK ») | **22/12/2026, 06:03:42 UTC, commit de fusion `6a04047`** (parents `681a9af`, `1c8e835`) | Fermées : #204, #205, #206, #253, #277, et elles seules (06:03:44 à 06:03:46 UTC). 26 commits hors fusion (6 `code:`, 8 `tests:`, 12 `docs:` ; `git log --no-merges 681a9af..1c8e835`). Aucun fichier de `src/` modifié (`git diff --stat 681a9af 6a04047 -- src` vide). Résultats : trois empreintes normalisées republiées (P620), écart d'invariance de la superneutralité (P621), lignes nommées pour #253. Fable : 0 sur 3. CI verte sur `main` à `6a04047` (4 contrôles ; « Tests » 9 min 59 s, 06:03:53 → 06:13:52 UTC). Fiche à la fusion : historique, partie O. Handoff de fin : `1c8e835`. Issues nées : #283 (P616), #284, #285 (P623). |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Lignes du 21/12/2026 (point d'étape de la ligne 16 quinquies, instructions de #280 et de #229) et compteur Fable : historique, partie O, complément du 22/12/2026, § 8 ; lignes antérieures : parties N, M, L, K et « Lecture des renvois ».

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 22/12/2026 | Point d'étape après la fusion de la PR #282 et plan de la ligne 17 / `architect-approfondi` / Opus, effort `high` / plan de branche, contrat partagé (`routage.md` § 4.2 : grandeurs d'ouverture, ADR 0014, C3, F2, H4, H5 ; D1 pour #160) ; seuil du § 4.3 jugé non atteint (J3-g1 scindée comme prévu, J3-g2b indicative) / `revue requise`, P624 à P626 rendues le jour même (questionnaire de séance) / Fable 0. |

Compteur Fable : ligne 16 quinquies à sa fusion, **0 sur 3** (handoff `1c8e835`) ; ligne 17, au rang 8 : 0 sur 3.

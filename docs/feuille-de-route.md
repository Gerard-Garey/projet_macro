# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à J et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 29/11/2026, rang 10 de la ligne 14 bis (`architect`) — `main` = `191de21` (§ 7) ; branche `claude/j3-f2a-bornes-sous-chocs` à `3e90769`, PR brouillon #218, rangs 0 à 10 faits, sortie du brouillon et fusion en attente (§ 1) ; P373 à P377 (§ 4) ; 71 issues ouvertes (§ 3) ; extraits sortis : historique, partie J, complément du rang 10 de la ligne 14 bis. Mises à jour antérieures : même lieu, puis partie J et ses compléments, partie I et ses compléments, parties H à A et `git log -- docs/feuille-de-route.md`.

## 1. Branche de travail en cours

**Ligne 14 bis, J3-f2a « bornes sous chocs »** — `claude/j3-f2a-bornes-sous-chocs`, créée le 29/11/2026 par la session depuis `main` = `191de21` (fusion de la PR #217, correctif rapide #213, P362) ; **PR brouillon #218** ; tête `3e90769` au rang 10. Plan : P355 à P360 et P364 à P366 (§ 4). **Rangs 0 à 10 faits ; sortie du brouillon et fusion par le mainteneur en attente** (visas a priori, P377). Rangs, verdicts, mesures, escalades et suites : historique, partie J, complément du rang 10 de la ligne 14 bis ; fiche de la ligne 14 à sa fusion et sondes de la relecture Fable : complément du point d'étape après la fusion de la PR #208.

**Périmètre (P357, P364)** : avec `Closes` : #210, #87 ; sans `Closes` : #154 (partie E6 en échec attendu strict, renvoi à #195), #195 et #200 (instruction au rang 1, P316, puis ligne « échelle effondrée », § 2). Bornes déclarées (D_F ≥ 0 en fin de phase 4, plancher de Div_F, plafond de E1) éprouvées hors de l'état stationnaire, sur le socle complet depuis l'état résolu ; aucune dépendance à J3-f1 (P355). Aucun fichier de `src/` ni d'`outils/` (P364).

| Rang | Issue | État |
|---|---|---|
| 0 à 2 | #195, #200 ; #87, #210, #154 | fait : `c0492e5`, `575298c`, `c3a59ff` (P367 à P372) |
| 3 | #210 | fait : `01593dc`, aides en module de `tests/invariants/`, sorties identiques |
| 4 | #87 | fait : `d7502da` ; tenu, plancher de Div_F inactif, marge tenue par F3 (×15) ; visa |
| 5 | #210 | fait : `f3e90f0` ; I : f\* = 0,50 ×3, tenu ; L : f\* = 0,05 / 0,05 / 0,10, tenu ; G : sans objet ×3 (P373) |
| 6 | #154 | fait : `db7ed5c` ; volet 1 tenu ×6 ; volet 2 : six échecs attendus stricts (#195) ; témoin tenu, probant pour E6 ×3 (P375, P376) |
| 7 | — | fait : CI verte à `db7ed5c`, job « Tests » 12 min 10 s (8 min 25 s à `d7502da` ; seuil de 15 min, P360) |
| 8 | toutes | fait : `106b8e9` (#87), `73d1f71` (#210), `8ef3eca` (#154) ; `cb5232e`, retouches de validation de #154 et #87 (dérogation déclarée à la règle 9) |
| 9 | toutes | fait : `audit` (conforme avec réserves), `/code-review` (nits) ; `070374c`, `3e90769`, relus par `audit` |
| 10 | — | fait : présente consignation |

**Batteries à `3e90769`** : unitaires 2310 passed, 2 skipped, 2 xfailed ; invariants 909 passed, 3 skipped, 7 xfailed ; concordance 92 / 92 ; matrices sans écart.

**Critères d'acceptation** : critères et grilles écrits avant l'essai et approuvés ; état stationnaire, sortie du script, verdict du test zéro et verdicts publiés inchangés ; un `tests:` par issue, verdict visé ; durée du job « Tests » publiée à chaque `tests:` (P360).

**Conditions d'arrêt** : critère qui appelle un changement de règle (circuit 1, hors branche) ; un arrêt du noyau hors de la grille déclarée de #154 arrête l'issue (P364) ; seconde reprise `coder` → `audit` sur une issue ; job « Tests » au-delà de 15 min à deux mesures (P360) ; Fable au-delà de 3.

**Sortie du brouillon** : contrôles de la PR cochés ; CI verte à la tête ; `git log --format=%B main..HEAD | grep -iE '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +#[0-9]+'` ne rend rien (P366) ; fusion par le mainteneur en commit de fusion ; puis vérifier que #210 et #87 sont fermées, et elles seules (#154, #195 et #200 restent ouvertes).

**Vigilance** : `git stash` interdit ; clone superficiel : `git log -S` peut désigner une fausse racine ; **aucun mot-clé de fermeture dans un message de commit, pas même nié** (#216, P366) : écrire « #N reste ouverte » ; #163 (condition de M34) : § 4.

**Escalades** : Fable 1 sur 3 ; fiches approfondies aux rangs 0 à 2 ; une reprise de `coder` aux rangs 4, 5 et 6 ; aucune condition d'arrêt rencontrée (liste : historique, partie J, complément du rang 10).

## 2. Branches suivantes

Les branches fusionnées sont au § 7 ; lignes antérieures du présent tableau et renvois vers elles : historique, partie J, compléments du rang 1 de la ligne 13 ter, du rang 0 de la ligne 14 et du point d'étape après la fusion de la PR #208, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune ; texte du 16/11/2026 : historique, partie J, complément du point d'étape après la fusion de la PR #208.

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 14 bis | J3-f2a « bornes sous chocs » `claude/j3-f2a-bornes-sous-chocs` — **rangs 0 à 10 faits**, fusion en attente (PR brouillon #218 ; § 1) | #210, #87 (`Closes`) ; #154 (sans `Closes`, P364) ; #195, #200 (instruction, P316) | P355 à P358, P364 ; sans dépendance à J3-f1. Ligne 14, fusionnée (PR #208) : § 7. |
| 15 | J3-f1 « stabilité linéarisée » | S1 (à rédiger), #147, #116, #125 (point 2, `Closes`), #163 (P204) ; F2 (P249) ; #190 après décision du mainteneur (P300) ; #131 (points 1 et 3), #215 (P359) | Après la ligne 14 bis (P355). Linéarisation sur le moteur ; C7 sur le socle linéarisé. **Condition de M34 : #163 avant la démonstration J4.** #180 avant F2 (P296). Redécoupage indicatif : J3-f1a « linéarisation » (S1, #116, #125, #147), puis J3-f1b « fiche 8 » (#163, #131, #190, #215 ; F2 et #180 à placer), à confirmer au point d'étape qui la précède. |
| 16 | J3-f2b « vitesses et arrivées » | S2 (à rédiger), #88, #111, #211, #214 (P356, P359) | Après J3-f1 (#116 → #111 ; demi-vies de S1 → horizon H de S2) ; ferme #114 (P361). Horizons de S2 jusqu'à 11 167 pas : forme dans la batterie à décider avant (P360). |
| 17 | J3-g1 « chemin chaud » | #110, #159, #160, #161, #156 | Forme du code sans changement de résultat (critère « identique au bit ») ; avant G1, qui mesure le coût final. |
| 18 | J3-g2 « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #192 (P316), #204 (après décision du mainteneur), #205, #206, #207 (P326), #216 (P366) | Dix exécutions, premières références, passage de J3. **Redécoupage proposé** (P326, à confirmer au point d'étape qui la précède) : J3-g2a « suites du script » (#192, #204 à #207, #216) puis J3-g2b « budget, références, passage » (G1, références, #179, #177, #189). Motifs par issue : historique, partie J, complément du rang 9 de la ligne 14 ; § 3. Onze éléments : à redécouper au point d'étape qui la précède. |

**J4, ligne « refus typés hors du sentier »** (P316), indicative, découpée au point d'étape qui précède le J4 : #194 (familles de refus hors d'`ArretMoteur`, ADR 0016, II), #197, #199, #201, #202 et Q-a.

**Ligne « échelle effondrée »** (P364), indicative, placée au point d'étape qui suit la ligne 14 bis : #195, #200 et partie « rationnement par E6 » de #154 (noyau, ADR probable).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : S1 (J3-f1 ; #163 rédigée le 16/11/2026, P204) ; S2 (J3-f2b, ligne 16, P356) ; G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2). N1 et N2 du rang 0 de J3-e1 : créées le 26/11/2026, #175 et #176 (P257). N1 du rang 1 de J3-e2 : créée le 27/11/2026, #194 (P297). N2 à N6 du rang 9 de J3-e2 : créées le 27/11/2026, #198 à #202 (§ 3).

## 3. Issues hors plan

*Relevé du 29/11/2026, rangs 1 et 2 de la ligne 14 bis* : **71 issues ouvertes** (`list_issues`, état ouvert, `totalCount` = 71, `architect`) : 70 au point d'étape après la fusion de la PR #208, + #219 (P369). Relevés antérieurs : historique, partie J, compléments. La colonne « Branche prévue » n'est pas reportée sur GitHub.

| Issue | Objet | Branche prévue | Remarque |
|---|---|---|---|
| #10 | Registre d'exemptions de la concordance | hors plan | aucune exemption prévue |
| #11, #14 | Dependabot ; ruleset de `main` | mainteneur, hors branche | `ready-for-human` depuis le 30/09/2026 |
| #37 | Aucun levier d'offre au socle | J4, au plus tard J7 | M26, M28 |
| #46, #47, #48 | Okun ; prix administrés ; levier de répartition | J4 (#47 puis J7) | inchangé |
| #52, #53, #63, #70, #79 | Restitutions et scénarios O2, O3 | J4 | inchangé |
| #54, #56 | Aller-retour de π\* ; signe net d'une hausse de taux | J4, sans `Closes` | condition (c) du levier de cible sur #54 (P99) ; durée d'une partie : #155 (P180) |
| #57 | Crises de crédit sous la règle F | J6 | inchangé |
| #64 | S-ζ hors cible durable | J5 | inchangé |
| #78, #89 | Coût de la dette ; stratégie dominante | J4 (#78 puis J6) | #89 dépend de #88 |
| #80 | Superneutralité (critère 13 de la fiche 8) | hors branche, échec attendu | republiée à la table T1 (`tab:criteres-j3`, E1) ; voie (c) de M32 maintenue ; I1-e5 (#114, `c77e33f`) non tenue pour la même cause, échec attendu strict, sans commentaire sur l'issue (P343) ; C15 et I1-e5 : deux critères distincts, chacun avec son verdict (P349) |
| #81, #82 | Restitutions des blocs 8 et 9 | J4 | #81 : plancher du taux directeur, avis de `monnaie` avant le J4 (P181) ; #82 amendée (P178) |
| #87, #88, #111 | D_F ≥ 0 hors stationnaire ; fenêtre longue ; trajectoires C-HS | #87 : ligne 14 bis, **jugée** (rang 4, `d7502da`, tenu ; `Closes`) ; #88, #111 : ligne 16 (P356) | #116 → #111 ; #88 reçoit « +141 pb et 0,42 % » de #171 (P267) ; #87 ↔ P216 ↔ #57 |
| #108 | Identifiants Cn et Co | J5 | P46 (a) |
| #110 | Processeur de l'exécuteur en CI | J3-g1 (P60) | marge du noyau seul (P57, rang 8 de la calibration : historique, partie G) |
| #114, #131 | Critère I1 ; BC2 en log | #114 : ligne 16, sans `Closes` d'ici là (P332, P361) ; #131, points 1 et 3 : ligne 15 (P359) | #114 rouverte le 29/11/2026 (§ 3, relevé) ; lignes (s) vers S1, S2, F2 (P331 (b)) ; #131 : (A) ou (L), § 4, questions |
| #116, #147 | Maquette conjointe ; C62 en régime linéaire | J3-f1 (S1) | #147 reçoit l'harmonisation « 63 tours » (P178) |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295) | option (a) de P82 maintenue, déplacée : n_a constante tant qu'aucun cadre n'est chargé par un scénario |
| #125 | Facteur de croissance par pas, formes et domaines du script | points 3 à 5 : faits en J3-e1 ; point 6 : **fait en J3-e2** (`74e1213`, `b9f66cd` ; P306), sans `Closes`, commentaire posté le 27/11/2026 (symptôme non observable depuis `d69a70e`) ; point 2 : J3-f1, `Closes` | point 1 réalisé en J3-c (P88) |
| #135 | `tab:phases` et levier de taux au J4 | J4 | recoupe #54, #56 |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* de la table | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4, avec le levier de taux (P303) ; crise au J6 (P215) | instruite au rang 1 de la calibration (P207) ; M28 non rouverte ; caisse : refus voulu (P216) |
| #148 | B_Bk, B_CB ≥ 0 sans contrôle sous rachat net | J4, instruction de `monnaie` avant (P178) | inactif au socle ; voie (ii) remesurée par la session le 27/11/2026, par appel direct de E10 et E11 : (B_CB ; B_Bk) = (7,5 ; −2,5) pour B = 5 (commentaire sur l'issue) ; lieu d'écriture : `sec:finances_publiques-conditions` (P311) |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #154 | Plafond de E1 sous placement raté prolongé | ligne 14 bis, **jugée** (rang 6, `db7ed5c`, P375), sans `Closes` | volet 2 en échec attendu strict (#195) ; publication précisée par P376 ; reste ouverte |
| #155 | Durée d'une partie | avant le J4 (P180) | décisions du mainteneur |
| #156 | Bloc 7 : lecture nette de D_H et D_F hors de la phase 6 | J3-g1 (P212) | P191 ; suite de #142, critère « identique au bit » |
| #159, #160, #161 | f(π\*_t) deux fois ; contrôles refaits par `etat_de_cloture` ; i_L·L/n_a et δK/n_a recalculés | J3-g1 (P212) | critère « identique au bit » ; #161 recoupe #144 point 2 et respecte C41 |
| #163 | C7 : a_π, a_I, λ_e sur un ratio de sacrifice sourcé (fiche 8, critère 23) | J3-f1 (P204) | **condition de M34 : traitée avant la démonstration J4** |
| #164 | δ et consommation de capital fixe ; dividendes dans la valeur ajoutée | hors branche (P214) | née de l'instruction de #92 |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de l'instruction de #130 |
| #177 | Concordance : balise d'un label dans le module de son radical | J3-g2 (rang 10) | `audit` ; question du mainteneur à trancher avant ; résultats identiques |
| #179 | CI : identité au bit de la sortie du script d'état stationnaire | J3-g2 (rang 10) | avec les références ; remesure manuelle d'ici là |
| #180 | Série du test zéro : B19 à S^CB = 0, bande B17 vide à L ≡ 0 | J4, au plus tard avant F2 (P296) | `monnaie` ; « sans objet » ou « x = 0 exactement » déclaré avant l'essai |
| #189 | Maquette : sortie dépendante des numéros de ligne du `.tex` | J3-g2, avec #179 (P300) | recoupe #179 |
| #190 | Motifs d'écartement des ménages non réexaminés à T1 | décision du mainteneur d'abord, puis J3-f1 (P300) | sans rouvrir M27 ; critère avant l'essai |
| #192 | Constats mineurs de la revue finale de la PR #184 | J3-g2, avec #189 (P316) | sort de la ligne 13 ter (P312) ; avec #204 à #207 (P326) ; `outils/etat_stationnaire.py`, `outils/maquette_conjointe.py`, deux tests |
| #194 | Familles de refus hors d'`ArretMoteur` (N1) | J4 (P297), ligne « refus typés hors du sentier » (P316) | forme fixée par l'ADR 0016, II (P309) ; résultats identiques ; avec #197, #199, #201, #202 et Q-a |
| #195 | Noyau : identité cumulée de la valeur nette jugée contre une échelle effondrée | ligne « échelle effondrée » (§ 2), sans `Closes` | instruite au rang 1 de la ligne 14 bis (P367) ; corps à actualiser : 5 configurations sur 6 s'arrêtent au moteur actuel ; #195 → #154 (partie E6) |
| #197 | Moteur : `registre.avancer` hors de `_appeler`, `ValueError` brute si P_t ≤ 0 | J4, ligne « refus typés hors du sentier » (P316) | audit du rang 3 de J3-e2 ; défaut au sens de l'ADR 0016, pt 11 ; recoupe #199, Q-a, #194 |
| #199 | T3 : `ValueError` brute de `math.log(ω*/ω)` à μ̃ = −ln(DBL_MAX) et μ̄ au-delà d'environ 1e15 (N3) | J4, ligne « refus typés hors du sentier » (P316) | recoupe #197, Q-a ; pistes : borner μ̄, ou T3 en logarithmes |
| #200 | Noyau : `_echelle_de_ligne` juge « non nul » sur la cellule nette (N4) | instruction au rang 1 de la ligne 14 bis, sans `Closes` (P316, P364), puis ligne « échelle effondrée » (§ 2) | avec #195 |
| #201 | Bloc prix : ξ non fini refusé sous « mu_tilde_suivant » ; docstring « Bornes » incomplète (N5) | J4, ligne « refus typés hors du sentier » (P316) | écrire ξ, puis μ̃, puis p respecte m2 |
| #202 | ADR 0016, point 10.4 : aucune division non gardée dans les chemins de vue et de noyau, hypothèse sans test (N6) | J4, ligne « refus typés hors du sentier » (P316) | `0.0 ** -a` serait aussi traduit en « division par zéro » |
| #204 | `Calculs.r_alpha` évalué hors du domaine déclaré 0 ≤ ζ ≤ 20 | instruction de `monnaie` (`macro` consulté), décision du mainteneur, puis J3-g2 (P326) | intervalle [2 ; 200] et ligne à ζ = 68 décidés par P273, sans mention de la borne P139 ; si refus : lignes publiées changées, visa |
| #205 | `superneutralite` : allocation non finie classée « non dépendante de ζ » (`dependantes_de_zeta`) | J3-g2, avec #206 (P326) | suite de #188 ; `monnaie`, circuit 3 ; sortie identique |
| #206 | `superneutralite` : `invariance` divise sans garde | J3-g2, avec #205 (P326) | ex-point (b) du rang 10 de la ligne 13 ter ; inatteignable (ν_H > 0 refusé au chargement) |
| #207 | Fiche de calibration : sondes par `calculer` à dater d'avant #185 | J3-g2 (P326) | ex-point (a) ; annotation datée par `monnaie` (l. 1206) et `macro` (l. 668, 701, 1895), versée par la session ; refus sur variante à remesurer ailleurs : à décider |
| #210 | Bornes (c) de la fiche 6 : choc qui éprouve le délai de désactivation | ligne 14 bis, **jugée** (rang 5, `f3e90f0`, P373 ; `Closes`) | I et L tenues, G sans objet ; arrêt hors f\* versé à #219 (P374) |
| #211 | E-8b : horizon en demi-vies, ē à définir (correction prospective) | ligne 16 (P359) | avec S2 et la question (c) de E-8a ; #211 → C46 |
| #214 | Délai de consommation sous φ = 1 « par l'investissement », contredit par E-7b | ligne 16 (P359) | documentaire ; mêmes passages que #111 ; `monnaie`, `macro` |
| #215 | Superneutralité : libellé du critère 13 (fiche 8) contre L2 ; seuil de C15 absent de `docs/blocs/menages.md` | ligne 15 (P359) | documentaire ; avec #190 (fiche 8) ; V_H = D_H à mesurer ; `macro`, `monnaie` |
| #216 | Mots-clés de fermeture dans les messages de commit | J3-g2a, règle et script (P366) | créée le 29/11/2026 (P363) ; d'ici là, vigilance et contrôle de sortie du brouillon du § 1 |
| #219 | E8 négative, cliquet de E1 après un compte du Trésor vidé | hors plan, circuit 1 (P369) | #219 → #154 ; second déclencheur sans placement raté (banc de #210, P374) |

**Points ouverts sans issue** :
- mutant équivalent B_Bk/Res dans B5, à rouvrir avec le corridor (J6, P116) ;
- réserves mineures de J3-d2 non corrigées : lectures de `TABLEAU_DES_PHASES` non reliées au `.tex` ; contrôle de priorité du critère 12 doublé par le noyau pour les erreurs qui créent un découvert ; coût du socle complet publié sans verdict jusqu'à G1 (J3-g2) ;
- divergences du texte de l'ADR 0013 relevées par l'ADR 0014 (n5.1, n1.5, n6.3, n1.4, n7.5 ; compte rendu du rang 9, PR #151), sans effet sur les règles : non traitées par l'annotation du 26/11/2026, limitée aux contrats de J3-e1 ; elles restent à porter dans une annotation de l'ADR 0014.
- exception au contrat F3 (« seules fonctions qui indexent le registre ») : `SerieDuTestZero` lit `registre_prix[0]` et `registre_prix[n_a − 1]` (`2c31301`) ; exception déclarée (P265 ; ADR 0014, annotation F3 du 26/11/2026) ; une seconde lectrice dans `observation/` rouvre la forme ;

**Dépendances** (29/11/2026, rangs 1 et 2 de la ligne 14 bis ; levées et modifiées au point d'étape après la fusion de la PR #208, et versions antérieures : historique, partie J, compléments du rang 1 de la ligne 14 bis et du point d'étape après la fusion de la PR #208).
- **Ajoutées aux rangs 1 à 10** : #219 → #154 (retour sous θ_Tr temporaire) ; #219 ↔ #210 (second déclencheur, famille G, P374).
- **Ajoutées** : #195 → #154 (partie E6, mesurée ; P364) ; #87 → #210 (marge de D_F, ordre des rangs) ; #87 ↔ #154 (placement raté) ; #87 ↔ P216 ↔ #57 (J6) : refus de caisse des entreprises voulu au socle ; instruction de #195 et #200 → ligne « échelle effondrée » (P364) ; #131 (points 1 et 3) → S2 (P359) ; #211 ↔ S2 ; #214 ↔ #111 ; #215 ↔ #190 ; #216 → J3-g2a (P366).
- **Maintenues** : lignes (s) de I1 → S1 et F2 (ligne 15), S2 (ligne 16) ; #80 ↔ #114 ; #211 → C46 ; C43 ↔ #214 ; C15 ↔ #215 ↔ #80 ; #114 ↔ #163 ; S1 → #163 → démonstration J4 (M34) ; #116 → #111 ; #204 ↔ #191 (lien historique) ; #205 ↔ #204 ; #205 ↔ #206 ; #207 ↔ #185 ; décision du mainteneur → #204 → J3-g2 (P326) ; #192 → J3-g2, avec #189 (P316) ; #195 ↔ #200 ; #197 ↔ #199 ↔ Q-a, avec #201, #202 et #194 (ligne J4, P316) ; ADR 0016, II → #194 ; #180 → F2 (P296) ; décision du mainteneur → #190 → J3-f1.

## 4. Décisions du mainteneur

M1 à M33 sont arrêtées par le mainteneur du 29/09/2026 au 04/10/2026 ; dates, lieux de consignation, forme canonique `Mn` et trois décisions de mise en œuvre sans numéro : historique, partie E, § 4 (sorti le 15/11/2026, texte inchangé).

| N° | Date | Décision | Où elle est consignée |
|---|---|---|---|
| M1 | 29/09/2026 | Nouveau moteur modulaire « v3 », écrit bloc par bloc ; v1.5 et v2.0 servent d'archives de référence. Rouvre la décision du 19/09/2026 « pas de reconstruction du prototype v2.0 » (motifs dans l'ADR 0001). | ADR 0001, pt 1 ; `CLAUDE.md`, « Contexte » |
| M2 | 29/09/2026 | Le mainteneur tranche lui-même, bloc par bloc, l'origine de chaque approche (v1.5, v2.0 ou nouvelle), sur fiche comparative. | ADR 0001, pt 2 ; ADR 0004, pt 7 ; `docs/exigences.md` § 2.3 |
| M3 | 29/09/2026 | Des approches autres que celles de la v1.7 et de la v2.0 sont bienvenues, appuyées sur des références vérifiées. | ADR 0001, pt 3 |
| M4 | 29/09/2026 | Simulateur d'abord ; jeu tour par tour mensuel à terme. | ADR 0001, pt 4 ; `docs/exigences.md` § 1.1 |
| M5 | 29/09/2026 | Interface cible : navigateur web, moteur Python côté serveur ; ligne de commande d'abord. | ADR 0001, pt 5 ; `docs/exigences.md` § 5 |
| M6 | 29/09/2026 | Dossier `archive/` dans le dépôt, strict nécessaire, voué à être supprimé (au plus tard fin J6) ; contenu et exclusions fixés. | ADR 0001, pt 6 ; `CONTEXT.md`, « Archive » |
| M7 | 29/09/2026 | Premier jalon économique : économie fermée, un pays (le socle). | ADR 0001, pt 7 |
| M8 | 29/09/2026 | Spécification en LaTeX (XeLaTeX), forme de la v1.5, chaîne documentaire reprise d'`outil_usp`. | ADR 0001, pt 8 ; ADR 0004 |
| M9 | 29/09/2026 | Trois experts de fond : `macro`, `monnaie`, `jeu`. | ADR 0001, pt 9 ; `CLAUDE.md`, « Sous-agents » |
| M10 | 29/09/2026 | On se passe de la v1.7 : ni prototype ni document. | ADR 0001, pt 10 ; `docs/exigences.md` § 2.2 |
| M11 | 29/09/2026 | Claude seul sur le dépôt, sans autre flux d'assistants. | ADR 0001, pt 11 |
| M12 | 29/09/2026 | Les six objectifs du 17/09/2026, reformulés « simulateur d'abord », fondent `docs/exigences.md`. | ADR 0001, pt 12 ; `docs/exigences.md` § 1.3 |
| M13 | 29/09/2026 | Budget de calcul : au plus 1 ms par pays-semaine. | ADR 0001, pt 13 ; ADR 0002, inv. 11 ; `CLAUDE.md`, « Architecture » |
| M14 | 29/09/2026 | Code en français, identifiants ASCII ; commentaires et docstrings en français avec accents ; symboles courts admis quand la spécification les nomme. | ADR 0001, pt 14 ; `docs/exigences.md` § 4.2 |
| M15 | 29/09/2026 | Cours magistral reporté au jalon J8. | ADR 0001, pt 15 ; `docs/exigences.md` § 3.6 |
| M16 | 29/09/2026 | Plateforme de référence des résultats : la CI Linux de GitHub Actions (`ubuntu-latest`), Python 3.12 géré par uv, versions verrouillées dans `uv.lock`. | ADR 0003, pt 4 ; `CLAUDE.md`, « Changements de résultats » |
| M17 | 29/09/2026 | Les pièces d'`archive/` sont versées intactes. Le source v1.5 et le cours citent des pays réels comme épisodes historiques et en bibliographie seulement, jamais dans la grille des dix configurations ; la règle est « aucun nom de pays réel associé aux configurations » ; le critère de l'issue #5 (« aucune occurrence ») est corrigé en ce sens. | ADR 0001, pt 6 ; `docs/exigences.md` § 2.9 |
| M18 | 29/09/2026 | Le gabarit de fiche comparative (`docs/blocs/0000-gabarit.md`, issue #6) est validé par le mainteneur après la fusion de la PR #7, avant la première fiche du jalon J1. Précisée par M20. | § 2 ci-dessus et § 6 ci-dessous (J1) |
| M19 | 29/09/2026 | Critères de passage des jalons J1 à J8 arrêtés (§ 6) ; le budget de calcul passe de J2 à J3, J2 ne mesurant que le coût du noyau. | § 6 ci-dessous |
| M20 | 30/09/2026 | Précise M18 : le gabarit de fiche comparative est validé **à l'usage**, éprouvé sur la première fiche (« temps et comptabilité ») puis validé par le mainteneur avec ses retouches, à la décision de cette fiche. Aucune validation préalable n'est requise pour l'ouvrir. **Fait le 30/09/2026** : gabarit retouché (retours de #15 et #16) validé par le mainteneur. | § 1 ci-dessus (issues 1 et 3 de la branche) ; ADR 0004, pt 7 (annotation) ; `docs/blocs/README.md` |
| M21 | 30/09/2026 | Organisation du jalon J1 : la première branche de travail porte la **fiche « temps et comptabilité » seule** (gabarit éprouvé, fiche instruite jusqu'à la décision, puis sa section de spécification) ; les issues d'outillage #8 à #14 font l'objet d'une **branche technique à part**, plus tard, intercalée entre deux branches de fiches (workflow `circuit-technique`). | § 1, § 2 et § 3 ci-dessus |
| M22 | 30/09/2026 | Fiche « temps et comptabilité » : **option C**, pas mensuel unique (12 pas par an, un pas = un tour, date de décision à tout pas), combinée au socle commun § 3.N de la fiche corrigé par les constats de `monnaie` : règle de conversion **linéaire unique** (taux, flux, vitesses) ; six instruments financiers et deux actifs réels, matrices des bilans et des flux en tableaux, aucun solde résiduel, valeur nette calculée deux fois ; tolérance ε = 1e−12 × échelle du bilan, par pas et en cumul ; neuf phases triangulaires ; compte du Trésor **à la banque centrale** ; **k = 0** ; résultat de la banque centrale versé **chaque tour sans troncature** ; ratio stationnaire = stock d'ouverture / (12 × flux du pas) ; émission des titres publics **après les règlements** (α), encaisse M^G stationnaire résolue. Écartés : A, B, D, E, conversion composée, Trésor à la banque, troncature du versement, émission avant les règlements (β). Réouverture par une décision M-m citant M22 si un fait établit un besoin infra-mensuel. | `docs/blocs/temps_comptabilite.md` § 8 ; ADR 0005 (accepté) ; `docs/blocs/README.md` ; `CONTEXT.md` |
| M24 | 02/10/2026 | Fiche « production et stocks » : **option C**, socle commun § 3.N de la fiche (forme du modèle DIS de Godley et Lavoie, 2007, chap. 9, lue par reproductions, avec cinq modifications motivées) à **bien unique, J = 1**, équations indexées par j dès le socle. Lectures, toutes en (i) : (a) stocks valorisés au **coût moyen pondéré** (conforme à `sec:cadre` l. 520, sans réévaluation) ; (b) **ordre interne de la phase 4 « travail, puis production »**, l'emploi effectif tenu par le bloc 3 et lu par le bloc 2 — modifie un contrat partagé (`tab:phases`), décision citant M22, **ADR 0007** ; (c) anticipations assises sur la **demande adressée**, servie ou non ; (d) **J = 1** ; (e) capacité normale du capital tenue comme **indicateur sans plafond** ; (f) conversion **linéaire** de la croissance de productivité, g_pr/n_a, croissance effective (2,0184 % pour 2 %) publiée ; (g) rationnement **proportionnel** au socle, la priorité de l'État relevant d'un levier éventuel du mode planifié (J7). Q4 : volume du capital au bloc 2, ajustement de l'emploi au bloc 3, à confirmer par les fiches 3 et 6. Conditions : les cinq réserves de `macro` (seuils écrits avant l'essai, J3 ; remesure S1 dont le verdict ne change pas la décision) et les sept conditions de restitution de `jeu` (fiche § 7), pour le § 9. Écartés : A (v1.5) et B (v2.0), qui échouent au critère 4 (ratio stocks / ventes dépendant des vitesses) et aux critères 1 (b) et 3 (b), B ayant en outre une borne active à l'état stationnaire et un cycle propre de 6 ans ; D (J = 2), qui n'ajoute aucune identité vérifiable et paie un prix relatif à stabiliser sans levier qui l'exploite ; la valorisation au coût courant ; l'ordre « production, puis travail » ; le plafond de capacité ; la priorité de l'État au socle. Issue liée : #37. Recommandations concordantes de `macro` (§ 5) et de `jeu` (§ 7). *Lecture (f) révisée par M25, lecture (b), le 03/10/2026 (conversion géométrique de g_pr ; ADR 0008, partie I).* | `docs/blocs/production.md` § 8 ; ADR 0007 (lecture (b)) ; `docs/blocs/README.md` ; § 5 ci-dessous (piste « deux secteurs ») |
| M23 | 30/09/2026 | Routage du modèle et de l'effort d'`architect`, `macro`, `monnaie` et `jeu` : Opus par défaut (effort `medium` en routine, `high` en jugement, fiches `-approfondi` générées), Fable réservé aux cas de `docs/agents/routage.md` § 4.1 ou à l'accord du mainteneur, plafonds d'escalade, lecture ciblée, retour structuré, journal local des sous-agents, trace des escalades hors branche (section « Escalades, relances et arrêts hors branche ») ; politique du modèle `Modele_vibe_code` adaptée au projet. Branche `claude/routage-modele-effort` (PR #22), ad hoc, sur instruction du mainteneur : pendant qu'elle est ouverte, la PR #22 n'est pas la PR d'une branche de travail ; la branche de travail reste `claude/j1-temps-comptabilite` (PR #20) ; les consultations faites pour #22 sont tracées dans la PR #22 et comptent pour son propre plafond Fable. Numéro M23 retenu parce que M20 à M22 sont pris par la PR #20. **Confirmée par le mainteneur le 02/10/2026** (point d'étape après la PR #20) : la présente ligne, y compris les constats de la relecture d'`architect-approfondi` retenus le 02/10/2026 (`b81265d`, `14f86f5`, `b331ee3`, `a554cf4`) ; l'ouverture de la PR #22 en parallèle de la PR #20 est une exception ponctuelle à la règle « une seule branche de travail à la fois », **sans valeur de précédent** ; termes de routage de `CONTEXT.md` confirmés, complétés le même jour (« Relance ciblée » ; une consultation Fable reste de niveau « jugement »). | ADR 0006, `docs/agents/routage.md`, `CONTEXT.md` |
| M25 | 03/10/2026 | Fiche « travail et salaires » : **option C**, rétention asymétrique avec terme de tendance, **λ_N = 3,5 par an** (demi-vie de 2,01 tours), salaire **SN** (avec niveau), sous la **lecture (i)** du critère 10 (b) : retard d'emploi établi par les sources lues ; forme asymétrique, non établie, déclarée comme approximation dans les `\limites` (réserve 9). Lectures : (a) anticipation lue **à l'ouverture** ; (b) lecture commune **(G)** des taux annuels pour les fiches 3, 4 et 8, conversion **géométrique**, (1 + x)^{1/n_a} par pas, des taux de croissance et d'inflation, les taux d'intérêt, flux et vitesses restant linéaires (M22 (a)) — **révise M24 (f)** et `sec:cadre-calendrier`, décision citant M22 et M24, **ADR 0008**, partie I ; (c) norme ω* = 1/(1 + μ̄), lecture **(w1)**, (w2) renvoyée au J4 ; (d) population active en tendance exogène, **tenue par le bloc 3** ; (e) Q4 de la fiche 2 confirmée (emploi au bloc 3) ; (f) aucun levier propre. **Bande commune** du test zéro sur la part salariale (fiches 3 et 4) : centrée sur la valeur résolue de ΣWB/ΣVA sur 12 tours (0,7989 à π̄ = 2 %). Conditions : neuf réserves de `macro` (§ 5, seuils écrits avant l'essai) ; conditions de restitution de `jeu` (§ 7) ; C1 à C8 transmises à la fiche 8 (§ 6.3) ; règle de salaire sur le dernier prix connu (constat T2). Écartés : A et B (critères 4 et 5 (b), révision de M24) ; D (critère 5 (c)) ; SP (critère 5 (b)) ; R, gardée comme référence sans retard mais contredite par le retard établi. Remesure T1 proposée, non lancée, sans effet sur la décision. Issues créées : #44, #45, #46. Prise par paire avec M26. | `docs/blocs/travail.md` § 8 ; ADR 0008, partie I (accepté le 03/10/2026) ; annotation de l'ADR 0005 ; `docs/blocs/README.md` ; `CONTEXT.md` |
| M26 | 03/10/2026 | Fiche « prix » : **option M**, prix égal au coût unitaire UC majoré d'une marge rappelée vers la marge normale μ̄, avec un terme de stocks ξ. Base UC, **UC écrit par le bloc 2 en phase 2** ; aucune anticipation consommée ; partage ancré par μ̄, avec (w1) à la fiche 3 ; aucun terme en taux d'utilisation : la variante T est transmise à la fiche 6, à décider au plus tard à M28 (#37) ; prix administrés renvoyés au J4 et au J7. **Phase de P_t, lecture (c)** : l'indice est le prix du tour, les règles le lisent au tour suivant — modifie l'ADR 0005, pt 16, décision citant M22, **ADR 0008**, partie II (forme : registre de 13 niveaux, point II.3, retenu à l'acceptation de l'ADR le 03/10/2026) ; **clause de réouverture** vers (b) si l'analyse C10 de la fiche 8 montre que le délai d'un tour est déterminant à la calibration retenue (décision citant M26, M24 et M22). Lecture (G) et bande commune de part salariale : décidées avec M25. Conditions : réserves de `macro` (§ 5, seuils écrits avant l'essai), dont le test d'alternance étendu à la variation mensuelle du prix ; conditions de restitution de `jeu` (§ 7) ; C9 à C13 transmises à la fiche 8 (§ 6.4) ; seuil du critère 10 (d) proposé par `jeu` (0,2 point pour +1 %, 1,0 point pour +5 %), à confirmer avant le J4. Écartés : A et B (critères 4, 7 et 11 ; B viole λ ≤ n_a et a un état caché) ; C (variation mensuelle alternée, explosive dès que les vitesses doublent) ; D (sensible à un défaut des anticipations, marge contracyclique contestée) ; R, gardée comme référence ; coût complet et marge sur cm (critère 3 (d)) ; lectures (a) et (b) de P_t. Remesure P1 proposée, non lancée, sans effet sur la décision. Issues créées : #47, #48. Volet « prix » de #24 tranché. Prise par paire avec M25. | `docs/blocs/prix.md` § 8 ; ADR 0008, partie II (accepté le 03/10/2026) ; annotation de l'ADR 0005 ; `docs/blocs/README.md` ; `CONTEXT.md` |
| M27 | 03/10/2026 | Fiche « ménages » : **option C**, cible de richesse avec terme de tendance, ménage représentatif ; Q10 en **lecture (c)** sur la cible déclarée π\* (jamais π̄), réouverture vers (b) par la seule clause C26 ; **cible de richesse sur le revenu de Haig-Simons** (π_s lu sur π\*) ; plafond du plan en phase 2, B_H ≡ 0 au socle, canal du taux rentier seul, taux d'épargne restitué nominal et corrigé. Correction prospective du critère 4 (ii) (#59). Recommandation concordante de `macro`, `monnaie` et `jeu` | `docs/blocs/menages.md` § 8 |
| M28 | 03/10/2026 | Fiche « investissement et financement » : **option S-ζ** (part d'investissement visée, taux d'utilisation visé fonction du taux réel du crédit ; ζ déclaré, calibré au J3), règle de financement **F** (levier sur K comptable, cible de dépôts, dividende résiduel) ; lecture (a) de Q7, i_L lu à l'ouverture, ϱ_L sur π\*, **voie (i)** de #36, aucun levier d'offre (#37 ouverte jusqu'au J7), Div ≥ 0 en contrainte de domaine ; C36 dans la rédaction de `monnaie` ; seuils (d1) à (d3) du critère 12 (d) ; C37 transmise à la fiche 9 | `docs/blocs/investissement.md` § 8 |
| M29 | 03/10/2026 | Contrat des phases (citant M22, M27 et M28) : en phase 9, après les identités du noyau et avant l'avancée du registre et le passage au pas suivant, les blocs déclarés écrivent leurs variables d'état du pas suivant, sans flux et sans lecture mutuelle, les montants exécutés du pas se lisant au grand livre en lecture seule ; T_{F,t} (bloc 6) et YD_t (H7, bloc 5) retenus en phase 9 ; ménages retirés des écrivains de la phase 7 au socle. Lecture (i) d'`architect`, acceptée après relecture Fable (consultation 1 sur 3) | ADR 0009 ; fiches 5 et 6 § 9.10 ; `CONTEXT.md` |
| M30 | 03/10/2026 | Cible d'inflation en vigueur et facteur Γ^e (citant M27 et M28) : π\*_t variable d'état par pays, lue à l'ouverture par les blocs (délai d'un tour), écrite en phase 1 (reconduite par le moteur jusqu'à la fiche 8, puis écrite par le bloc 8) ; Γ^e = [(1 + g)(1 + π\*_t)]^{1/n_a} grandeur du moteur calculée une fois par pas (`eq:moteur-croissance-nominale-attendue`) ; Γ̂ supprimé. Rédigé par Fable dans la consultation 1 sur 3 ; accepté avec ses points de forme 3, 4 et 6 | ADR 0010 ; fiches 5 et 6 § 9.10 ; #61 ; `CONTEXT.md` |
| M31 | 04/10/2026 | Fiche « banque commerciale » (#71) : **option C**, socle commun § 3.N de la fiche — taux des crédits et des dépôts à écart constant du taux directeur, écrits en phase 8 (c) et lus au tour suivant (i_L, i_D variables d'état du bloc 7) ; ligne 21 décidée sur la position nette de réserves (Res·L^CB = 0 à la clôture, sans paramètre) ; fonds propres ancrés à ϑ·L par un dividende résiduel versé le tour même ; crédit à la demande ; entrées de scénario ς_L et ς_B ; aucun levier bancaire au socle. Lectures (a) à (e), (g), (h) selon l'avis commun de `monnaie`, `macro` et `jeu` ; (f), propriétaire des lignes 19a, renvoyée à M33. Conditions C38 à C44 (`macro`) et neuf conditions de restitution (`jeu`). Fiche `docs/blocs/banque.md`, § 8. |
| M32 | 04/10/2026 | Fiche « banque centrale et anticipations » (#72), par paire avec M33 : **option C** — action intégrale sans fuite sous Fisher sur π\*, a_π = 0,5, k_I = 0,25/an, anticipation adaptative λ_e = 0,2/an en phase 1, sans crédibilité ni plancher, corridor nul, E^CB_0 = 0, fermeture monétaire (#44, lecture (1)) ; π\* paramètre au socle et au J4 (ouverture du levier après #54 et deux critères de `jeu`). **Critère 13 (C15) : défaut connu déclaré** (voie (c)), critère gardé, échec attendu au J3, issue de suivi ; aucune réouverture. Fiche `docs/blocs/banque_centrale.md`, § 8. |
| M33 | 04/10/2026 | Fiche « État et dette » (#73), par paire avec M32, citant M22, M25, M28, M29 et M31 : **option C-HS** (reprise réelle intégrale des intérêts, T9 réel ; impôt sur le revenu de Haig-Simons retardé ; dépense indexée sur la production potentielle ; valeur par défaut des leviers) ; **couverture des intérêts en levier distinct du barème, à deux valeurs** (lecture du critère 19) ; **A8** (lignes 19a au bloc 9, s_CB écrit par le bloc 8 en phase 1 ; ADR d'architecture à rédiger, consultation Fable) ; **i_B ≡ i_CB** ; contrôle de caisse en lecture nette (deux conditions d'`architect`) ; **M^G\* = m × paiements bruts, m > 1** fixé avant l'essai sur la propriété de `jeu` (modification de la l. 502, l. 2064 et de l'ADR 0005 pt 13) ; critère « −2 points » de la fiche 6 lu sur le taux directeur, écarts constants. Fiche `docs/blocs/finances_publiques.md`, § 8. |
| M34 | 17/11/2026 | Calibration du socle (branche « calibration », PR #162 ; P206), sur le dossier du § 7 de `docs/blocs/calibration.md`, avis des experts retenus pour chaque question du § 7.13 et du § 7.16 : **table T1** — μ̄ = 0,60 (#92), ζ = 8 (#55), ϑ = 0,15 (#130 ; ϖ_L = 0,02, ϖ_D = 0,01, r̄ = 0,01 inchangés et sourcés), ν_H = 1,1 et λ_H = 0,4 (#62), λ_w = 0,18 et β = 2 (#45), autres paramètres inchangés ; **visa du tableau prédit** : colonnes E1 (#92, #55), E2 (#130), E3 (#62, #45) du § 7.5, référence « mesuré égal au prédit à 1e−9 » de chaque commit ; **λ_w commité au rang 7**, coût de désinflation publié « non calibré, #163 », **condition : #163 traitée avant la démonstration J4** ; **ligne 17** republiée à la table de M34 (formulation du § 7.13 q. 4) et issue du § 7.14 créée (#168) ; **C62** : formulation du § 7.7 (remplace P222 et P232), retouche « stable, quasi neutre (demi-vie ≈ 125 ans) » à π̄ = 0 soumise à `jeu` ; critère des valeurs prédites nulles et critère des tests C62 à 720 pas (§ 1, précisions prospectives) ; **dette de référence publiée sans cible** (réserve de `monnaie` sur les seuils futurs de la prime) ; 26 chiffres de la maquette versés à la surface de #92 ; ROE publié « brut, nominal, sans charges » ; lien canal rentier ↔ rayon mesuré au rang 8 ; points ouverts du § 7.13 q. 9 sans effet sur la table. | `docs/blocs/calibration.md` § 7 ; PR #162 |

**Décisions sans numéro M et points P1 à P73, D1 à D13, G1, F2, S1, S2** : historique, partie A, § 4. Elles restent en vigueur tant qu'aucune décision ultérieure ne les remplace ; numéros rappelés par les fiches des branches jusqu'à J3-e2 : historique, partie J, complément du point d'étape après la fusion de la PR #208.

**Décisions P74 à P171** : historique, parties B à F, § 4 et compléments (texte inchangé ; plage par partie : « Lecture des renvois »), en vigueur ; anciens paragraphes de renvoi : partie G, complément du rang 1 de la calibration.

### Décisions P172 à P332 (index)

Index des décisions P172 à P322 (sous-sections « P200 et suivantes » à « P312 et suivantes » de la tête jusqu'au 28/11/2026) et texte de P323 à P332 (plan de la ligne 14 et critères du rang 1) : historique, partie J, complément du rang 9 de la ligne 14 (texte inchangé), en vigueur ; chaque paragraphe d'index y renvoie au lieu du texte.

### Décisions P333 à P354 (ligne 14, rangs 2 à 9), 28 et 29/11/2026 (index)

Texte de P333 à P354 et lectures validées sans numéro des rangs 2 à 7 : historique, partie J, complément du point d'étape après la fusion de la PR #208 (texte inchangé), en vigueur, sauf P348, remplacée par P356.

### Décisions P355 et suivantes (point d'étape après la fusion de la PR #208), 29/11/2026

Décisions du mainteneur du 29/11/2026, sur la proposition d'`architect` corrigée par la relecture Fable (P365) :
- **P355** : ligne 14 bis (J3-f2a) avant la ligne 15 (J3-f1) : aucune de ses issues ne dépend de la linéarisation ni de #116 ; « J3-f1 → J3-f2 » restreinte à J3-f2b ;
- **P356** : J3-f2 redécoupée : ligne 14 bis (J3-f2a : #210, #87, #154), puis ligne 16 (J3-f2b : S2, #88, #111, #211, #214), après J3-f1 ; S2 rédigée au point d'étape qui précède la ligne 16 ; remplace P348 ; précise P42, P60 et P178 ;
- **P357** : périmètre de la ligne 14 bis : #210 et #87 avec `Closes` ; #154 sans `Closes` (P364) ; #195 et #200 sans `Closes`, instruites au rang 1 avant tout essai (P316) ; rangs au § 1 (#87 avant #210) ;
- **P358** : #87 jugée sur le socle complet depuis l'état résolu, à n_a = 12, aux trois π\*, au lieu de la maquette conjointe (#65) ; critère complété avant l'essai par `macro`, lecture « A = θ_G » comprise ; n_a ≠ 12 attend #120 (J4) ;
- **P359** : #211, #214 et la question (c) de E-8a vers la ligne 16 ; #131 (points 1 et 3) et #215 vers la ligne 15 ;
- **P360** : job « Tests » au-delà de 15 min : condition d'arrêt des lignes 14 bis et 16. Mesure : job « Tests » du run de la PR à chaque `tests:` ; au-delà de 15 min, une relance ; arrêt si la seconde mesure dépasse aussi ; durée locale des tests ajoutés publiée (`pytest --durations`). Forme des horizons longs de S2 dans la batterie décidée avant la ligne 16 ;
- **P361** : #114 reste ouverte jusqu'à la ligne 16 (précise P332) ; fermée quand S1, F2 (ligne 15) et S2 (ligne 16) ont jugé ses lignes (s) ;
- **P362** : #213 en correctif rapide `tests:` (`claude/correctif-213`), fusionné le 29/11/2026 (PR #217, `191de21`), #213 fermée, avant la création de la ligne 14 bis ;
- **P363** : issue « mots-clés de fermeture dans les messages de commit » créée (#216) ;
- **P364** : **option A sur #154 et #195**, choisie après la mesure de la relecture Fable (sondes à `191de21`, ς_B = 1 aux pas 0 à 11, trois π\* : à θ_Tr ≤ 0,1, aucun arrêt ni rationnement par E6 ; dès 0,2, arrêt du noyau aux pas 2 à 5, après rationnement par E6 ; sans placement raté, aucun arrêt ; texte entier : historique, partie J, complément du point d'étape après la fusion de la PR #208). La branche ne touche pas `src/` ; #154 est jugée sur une grille de θ_Tr déclarée avant l'essai (plafond de E1, levée, retour) ; la partie « rationnement par E6 » est codée en échec attendu strict, avec renvoi à #195, sans retirer de configuration arrêtée de la grille ; #154 reste ouverte, sauf visa exprès au verdict ; #195 et #200 sont instruites au rang 1 (instruction élargie à `eq:noyau-cloture-poste`, `monnaie-approfondi` selon P316, `macro` consulté comme pilote du bloc 1), puis partent vers une ligne propre « échelle effondrée » (noyau, ADR), placée au point d'étape suivant ;
- **P365** : corrections de la relecture Fable du plan (29/11/2026) acceptées en bloc ; leur effet est porté par la présente consignation ;
- **P366** : #216 entière (règle et script) en J3-g2a ; d'ici là, la fiche de la branche porte la vigilance et le contrôle de sortie du brouillon (§ 1).

### Décisions P367 à P372 (ligne 14 bis, rangs 1 et 2), 29/11/2026 (index)

Texte : historique, partie J, décisions P367 et suivantes.
- **P367** : règle du noyau et #200 renvoyées à l'ADR « échelle effondrée » ;
- **P368** : grille de #154 (témoin ς_B = 0,95, η = 1e−6) ;
- **P369** : #219 créée, hors ligne 14 bis ;
- **P370** à **P372** : critères de #210, #87 et #154.

### Décisions P373 à P377 (ligne 14 bis, rangs 5 à 10), 29/11/2026 (index)

Texte : historique, partie J, décisions P373 et suivantes.
- **P373** : verdict de #210 visé, avec les précisions (a) et (b) du banc ;
- **P374** : commentaire sur #219 autorisé (second déclencheur) ;
- **P375** : verdict de #154 visé ; #154 reste ouverte ;
- **P376** : précisions prospectives de publication de #154 (règle resserrée du témoin) ;
- **P377** : visas a priori de la fin de la branche, à valider a posteriori à la session suivante.

**Questions au mainteneur, non bloquantes** : Q-b à Q-d (texte : historique, partie J, § 4) ; Q-a : ligne J4 « refus typés hors du sentier » (P316). Ouvertes au rang 9 de la ligne 14, placées par P359 :
- **#131, points 1 et 3** : (A), dérive du second ordre du niveau des prix déclarée, ou (L) (une équation ; transitions changées au second ordre ; état stationnaire inchangé) ; `monnaie` instruit, le mainteneur tranche avant la ligne 15 ;
- **E-8a, (c)** : arrivée lue en rapport ou en différence, sans effet sur le verdict ; `monnaie` tranche à la ligne 16, avec #211.

**Points ouverts au 29/11/2026** (rang 10 de la ligne 14 bis ; version du point d'étape après la fusion de la PR #208 : historique, partie J, complément du rang 10 de la ligne 14 bis) :
- fusion de la PR #218 : vérifier que #210 et #87 sont fermées, elles seules ; visas de P377 à valider a posteriori ;
- #219 : second déclencheur (P374) ; circuit 1, hors plan ;
- ligne « échelle effondrée » (#195, #200, partie E6 de #154 ; P364, P367) : ADR et placement au point d'étape suivant ; ligne de `tab:chantiers` ajoutée ; corps de #195 à actualiser ;
- frontière `monnaie` : i_CB < 0 prolongé sous déflation (environ 300 pas à π\* = 0, sans plancher de taux ; P181) ; `jeu` : priorité de caisse de G avant Tr, peu intuitive ;
- issues proposées non créées (extraction de `derouler`, `_intervalle_dans_la_fenetre_e2`, `ensemble_publie` « 1 à 1 ») et mineurs reportés : historique, partie J, complément du rang 10 de la ligne 14 bis ;
- seuils et horizons des lignes (s) de I1 (P331 (b)) ; #114 ouverte jusqu'à la ligne 16 (P361) ;
- condition de M34 : **#163 traitée avant la démonstration J4** (ligne 15) ;
- identité au bit des sorties du script et de la maquette (#179, #189, J3-g2) ; #110 (J3-g1) ; refus typés : ligne J4 (P316) ; catégorie « placement raté » de C1 (J6) ;
- 19 erreurs ruff de `tests/invariants/test_socle_complet.py`, antérieures à la ligne 14 (ruff hors de la CI) ;
- déjà ouverts : P181, #155, #11, #14 ; J3-f1 et J3-g2 à redécouper (P326, P366) ; sortie de M22 à M34 vers l'historique non décidée ;
- prochaine branche : point d'étape d'`architect` après la fusion de la PR #218 (ordre du § 2, P355 ; ligne « échelle effondrée » à placer ; #216 en J3-g2a, P366) ;
- en attente du mainteneur : #190 ; Q-b à Q-d et questions ci-dessus ; suppression de la branche distante `ccr-e5be5328-tvkv0d`.


## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; restent S1, S2, F2, G1, H1 et les lignes (s) de I1 (lignes 15 à 18) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau et renvois vers elles : historique, partie J, compléments du rang 1 de la ligne 13 ter, du rang 0 et du rang 9 de la ligne 14 et du point d'étape après la fusion de la PR #208, et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/correctif-213` | #217 | J3 (correctif rapide des quatre mineurs de la revue finale de la PR #208, `tests:` seul, P362) | **29/11/2026, 12:55 UTC, commit de fusion `191de21`** (parents `2c8919a`, `1adae2e`) | `c9cb209`, `1adae2e` ; #213 fermée, elle seule ; deux fichiers de `tests/invariants/` ; aucun verdict ni publication changé (sortie des 13 tests concernés identique : `coder`, `audit`, session) ; branche supprimée ; CI verte (job « Tests » : 10 min 48 s). |
| `claude/j3-e3-critere-i1` | #208 | J3 (J3-e3, critère I1) | **29/11/2026, 10:19 UTC, commit de fusion `2c8919a`** (parents `c61735c`, `688ec1c`) | Fermées : #139, #169, #140, #187, #209 ; #114 fermée par erreur (`17c26c2`), rouverte (P361) ; #131 ouverte. 28 commits hors fusion (14 `tests:`, 14 `docs:`), sans `src/` ni `outils/` ; P323 à P354 ; Fable : 0 sur 3 ; valeurs « après » et ligne d'avant la fusion : historique, partie J, complément du point d'étape après la fusion de la PR #208. Issues nées : #209 à #211, #213 à #215 ; branche distante supprimée. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Lignes antérieures au 13/11/2026 : historique, partie A, § 8 ; ligne du 13/11/2026 : partie B, § 8 ; lignes du 14/11/2026 et du 15/11/2026 (rang 0 de J3-d2) : partie E, § 8.

Aucune ligne depuis le 15/11/2026, rang 0 de J3-d2.

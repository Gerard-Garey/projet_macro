# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à J et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 30/11/2026, rang 9 de la ligne 14 ter (`architect`, consignation finale avant la sortie du brouillon), `main` = `5690177`, tête `f96d24b` — fiche du § 1 : rangs 5 (`f298557`, `0642ee6`, #195), 5 bis (`6abbba8`, #154, **visa du mainteneur du 30/11/2026**), 6 (mesures « après »), 7 (`0ec6e71`, `1dbc31b`, `830d0dd`, `fc7a7ce`) et 8 (`f96d24b`) faits ; P411 à P414 (§ 4) ; ADR 0017 annoté (points 5, 15, 16, 17.5, S3) ; `CONTEXT.md` (tolérance, identité, échelle, flux bruts de l'identité, compte du Trésor, encaisse visée, paiements dus) ; sortie du brouillon (§ 1) ; lignes de la tête remplacées et texte de P402 à P410 : historique, partie J, complément des rangs 5 à 9 de la ligne 14 ter. Mise à jour précédente : 30/11/2026, rangs 3 et 4 (`architect`), tête `a319c5b` (texte : même lieu). Mises à jour antérieures : historique, partie J, compléments des rangs 3 et 4, du rang 2 et des rangs 1a et 1b de la ligne 14 ter, puis partie J et ses compléments, partie I et ses compléments, parties H à A et `git log -- docs/feuille-de-route.md`.

## 1. Branche de travail en cours

**Ligne 14 ter, J3-f2c « échelle effondrée et Trésor vidé »** — `claude/j3-f2c-echelle-effondree`, créée le 30/11/2026 par la session depuis `main` = `5690177` (fusion de la PR #218) ; **PR brouillon #221**. Plan : P378 à P391 (§ 4), sur le point d'étape d'`architect` du 30/11/2026 (texte entier, sondes, mesures et plan de l'ADR 0017 : historique, partie J, complément du point d'étape après la fusion de la PR #218). Fiche de la ligne 14 bis à sa fusion : même lieu.

**Périmètre (P379 à P381)**, un `Closes` par ligne dans le corps de la PR : #195 ; #200 ; #219 (clause de sortie ci-dessous, P380) ; #154, sur visa exprès, quand le volet 2 (E6) et le retour sous θ_Tr temporaire sont jugés (P381). Rien d'autre. Le retour sous θ_Tr temporaire est porté par le critère de #219.

| Rang | Issue | Travail | Agent, fiche | Circuit | État |
|---|---|---|---|---|---|
| 0 | — | Consignation : fiche, P378 à P391, bascule de la tête, PR brouillon | `architect` ; session | — | fait : présente consignation |
| 1a | #195, #200 | Dossier de l'ADR 0017 (texte de la ligne : historique, complément des rangs 3 et 4 ; dossiers : complément des rangs 1a et 1b) | `monnaie-approfondi`, `macro` | avis | **fait** (30/11/2026) ; Higham à vérifier avant `docwriter` (P392) |
| 1b | #195, #200 | **ADR 0017** « échelle effondrée » | `architect-approfondi`, Fable 1 sur 3 (P382) | décision **M35** | **fait** : ADR 0017 accepté, M35 du 30/11/2026 ; ADR 0005, 0014, 0016 annotés |
| 2 | #219 (+ #154) | Instruction de la forme de E8 et des critères de retour (texte de la ligne : historique, complément des rangs 3 et 4 ; avis : complément du rang 2) | `macro-approfondi` ; `monnaie` ; `jeu` | 1 : décision du mainteneur | **fait** (30/11/2026) : forme RD, **M36** ; C219 (P395), volet 2 de #154 (P396) ; P398 à P401 |
| 3 | #200 | Lecture par terme dans `_echelle_de_ligne` (`grand_livre.py:85`) ; test par appel direct, deux termes opposés sur le secteur de plus petite échelle | `coder` → `audit` → `monnaie` | 3 ; empreintes identiques attendues | **fait** : `da3af8e` (30/11/2026) ; empreintes identiques (`outils/empreintes_des_bancs.py --comparer`, code 0, `b8cbd18…`) ; coût du noyau seul +0,8 % (médianes 0,3874 et 0,3906 ms par pas, machine de session), dans la dispersion ; `audit` conforme après une reprise `coder` ; contrôle de `monnaie` non documenté dans les sources de la consignation ; test de contrepartie relevé (ligne 17, S^H < S^Bk) reporté au rang 5 |
| 4 | #219 | Règle **RD** de E8 (M36) dans `encaisse_visee` et le siège de la phase 7 ; tests par appel direct (iB < 0 et G = Tr = 0 → 0 ; Π^CB < 0) ; jugement de C219 (P395) ; tableau avant / après : trajectoires sous chocs, volet 1 de #154, témoin de E6, banc ν_G = 1 de P274 (P397) | `coder` → `audit` → `macro` | 1 ; **visa du mainteneur** sur le tableau (P397) | **fait** : `a319c5b` (30/11/2026) ; C219 tenu, 27 cas sur 27 ; état stationnaire, sortie du script (même SHA-256) et test zéro inchangés ; empreintes changées des seuls bancs « socle complet D » et « socle complet BF » ; résolveur de l'état initial aligné (P403) ; banc P274 sous critère nouveau (P404) ; **visa du mainteneur du 30/11/2026** (P402) ; une reprise `coder` ; mineurs appliqués par la session, relus par `audit` : conforme, sans constat (P410) |
| 5 | #195 | Règle de l'ADR 0017 dans `noyau/identites.py` et `grand_livre.py` ; ε_V fusionné avec ε (`moteur/parametres/cadre.py`) ; tests de mutation au pas effondré ; garde de reprise ; test de contrepartie du rang 3 | `coder` → `audit` → `monnaie`, `macro` | 2 ; trajectoires identiques au bit | **fait** : `f298557` (`docs:` d'exception de la règle 9 : ligne ε_V de `tab:calibration`, concordance) puis `0642ee6` ; empreintes des 8 bancs identiques (`bd04609…`), sortie du script, test zéro, socle complet et A du J2 inchangés ; label « tolerance-cumulee » : incrément (1,58e−15 → 2,01e−16 à π\* = 0), ancien niveau republié au bit sous « niveau de l'identité cumulée » (avis de `macro`) ; δ_min remesurés avant l'essai, 4,0e−12 et 5,49e−12 ; banc de #195 sans arrêt ; une reprise `coder` (B1 bloquant d'`audit` : NaN non arrêté par le raccourci du premier temps ; m1) ; m2 (S + F qui déborde) corrigé par la session, relu par `audit` (P412) ; conformité jugée par `macro` et `monnaie` ; cas δ = 2e−11 refusé (P414) |
| 5 bis | #154 | Marques `xfail` strictes du volet 2 retirées ; verdicts du volet 2 (E6) et du retour sous θ_Tr temporaire ; le `tests:` suit le `code:` du rang 5, poussés ensemble | `coder` → `audit` → `macro`, `monnaie` | 2 ; **visa du mainteneur** avant le couple | **fait** : `6abbba8`, poussé avec `0642ee6` et `f298557` ; volet 2 **tenu** aux six configurations sous P396 ((i) à (iii), étape 5) ; (iv) publiés sans verdict ; **visa du mainteneur du 30/11/2026** (P411) ; retour sous θ_Tr temporaire : (T1') de C219, tenu au rang 4 |
| 6 | — | Mesures « après » : job « Tests » (volet 2 de 2-5 pas à 120 pas), coût du noyau seul | session | — | **fait** : job « Tests » de `6abbba8` 6 min 24 s (14:35:43 → 14:42:07 UTC), de `fc7a7ce` 6 min 41 s, sous 15 min (P360, P391) ; coût du noyau seul en CI (`outils/releve_cout_ci.py`, une exécution, image ubuntu26 20261122.9.1) : 0,2469 ms par pas (seuil 0,5 ms), au bas de la dispersion connue (#105, #110), **non comparable** au plus haut publié (0,4877 ms, `a059d10`) ; socle complet 0,2911 ms par pas mensuel, 0,0672 ms par pays-semaine ; poste : +0,8 % (#200), +1,1 % (#195), dans le bruit |
| 7 | toutes | Un `docs:` par issue (règle 9) | `docwriter`, validé par `macro`, `monnaie` consulté | règle 9 | **fait** : `0ec6e71` (#200), `1dbc31b` (#219), `830d0dd` (#195), `fc7a7ce` (#154), validés par `macro` (pilote), `monnaie` consulté ; borne de sommation écrite comme vérifiée par la mesure, sans attribution bibliographique (P413) ; erreur de fait du message de `a319c5b` corrigée au texte (forme antérieure : pas 13 à 36, arrêt au pas 20 sous ν_G = 1,1) ; `CONTEXT.md` porté au rang 9 |
| 8 | toutes | Revue finale complète (règle 10) | `audit`, `/code-review` | — | **fait** : mineur 1 et note 3 d'`audit` corrigés par `f96d24b` (commentaires de test) ; coût du noyau seul sur le poste : HEAD 0,3882 contre `main` 0,3952 ms |
| 9 | — | Consignation | `architect` | — | fait : présente consignation |

Lettre de `CLAUDE.md`, « Architecture », et de `docs/exigences.md`, l. 190, modifiée par la session après M35 (`8f54cbd`, `7308485` ; P383, P393) ; l. 40 inchangée (texte du paragraphe : historique, complément des rangs 3 et 4).

**Ordre des commits qui changent un résultat** : #200 (sans changement), puis #219 (trajectoires sous chocs), puis le couple #195 / #154 (rapports et verdict) : #154 n'est jugée qu'une fois, sur la règle finale du bloc 9. **Clause de sortie (P380)** : si la décision sur #219 n'est pas prise quand le rang 5 est prêt, l'ordre s'inverse (#195 et #154, volet 2 seul, d'abord) ; #219 sort du périmètre, avec une note dans la PR, et #154 reste ouverte pour le retour sous θ_Tr temporaire.

**Critères d'acceptation** : ADR 0017 accepté et M35 consignée avant tout commit de `src/nations/noyau/` ; trajectoires identiques au bit aux rangs 3 et 5 (empreintes du test zéro et de l'état stationnaire inchangées) ; le test de mutation au pas effondré détecte une erreur de routage injectée ; chaque critère écrit avant l'essai et approuvé ; pour #219, état stationnaire, sortie du script et verdict du test zéro inchangés, tout changement de verdict visé par le mainteneur ; coût du noyau seul sous son seuil ; contrôle `grep` de sortie du brouillon vide (P366). **Critères du rang 5** (ADR 0017, point 17, acceptés avec M35, écrits avant l'essai) : empreintes des bancs, sortie d'`outils/etat_stationnaire.py`, test zéro et socle complet inchangés ; plus aucun arrêt de la famille de #195, qui compte **cinq membres** (clôture de M^G, porte ΔH de la ligne 20, ΔH du pas, identité cumulée de la banque centrale et **clôture du poste Res**, relevée au rang 1b) ; deux tests de mutation au pas effondré, dont les seuils δ_min (≈ 4e−12 et 7,5e−12, mesurés par `macro` sous sa variante de F) **se remesurent sous S1 (a), flux seuls, avant l'essai** ; tests par appel direct de la tolérance et de #200 ; ajouts de l'ADR : la clôture de Res passe au pas effondré, le niveau de l'identité cumulée reste tenu au critère du J2 (`tests/invariants/test_jalon_j2.py`), le niveau recalculé à l'ouverture après reprise est égal au bit à celui de la clôture précédente.

**Critères de #219 (C219, P395)**, approuvés le 30/11/2026 avant l'essai (texte : historique, partie J, complément des rangs 3 et 4 de la ligne 14 ter) : **jugés au rang 4, 27 cas sur 27 tenus** (T1, T1', T2 × trois π\* × ν_G ∈ {1,15 ; 1,1 ; 1,2}, `a319c5b`) ; (iii bis) jugé avec (i), (ii) et (iv) (P406) ; pas où les lectures de signe mordent publiés (P408) ; (vi) publié sans verdict.

**Critères du volet 2 de #154 réécrits sous M35 (P396)**, approuvés le 30/11/2026 avant l'essai (rang 5 bis) : grille P368 (θ_Tr ∈ {0,2 ; 0,3} tenu à tous les pas, ς_B = 1 aux pas 0 à 11, θ_CB = 0, trois π\*, 120 pas) ; (i) aucun arrêt sur 120 pas, toutes natures (un arrêt non arrondi est une condition d'arrêt, fait versé à #219) ; (ii) critère 12 tenu ; (iii) A_E1, A_E6 ⊂ [0 ; 23], consécutifs (fenêtre de P364 et P372, inchangée) ; contrôle (v) apparié et étape 5 de `juger_154` inchangés ; (iv) publiés sans verdict : part maximale (G^visé − G^plan)/G^visé et son pas ; part maximale Tr_non_versés/Tr^lev ; Σ des parts sur [0 ; 23] ; minimum de S^CB de fin de pas (u.m.) ; minimum de M^G/S^G de clôture ; B/(n_a PIB) aux pas 23, 59 et 119.

**Conditions d'arrêt** : ADR 0017 refusé ou M22 non rouverte (#195 et #200 sortent ; #219 ne continue qu'avec l'accord du mainteneur) ; une trajectoire change au rang 3 ou au rang 5 ; sous la règle nouvelle, une configuration du volet 2 de #154 ou du banc de #195 s'arrête sur un défaut non arrondi (arrêt de l'issue, fait versé à #219) ; pour #219, seule une borne évite le cliquet (non atteinte au rang 2 : le max(0 ; ·) de M36 est une lecture de signe déclarée), ou l'état stationnaire change ; désaccord entre `macro` et `monnaie` (désaccord partiel du rang 2 tranché par M36, P401) ; seconde reprise `coder` → `audit` sur une issue ; job « Tests » au-delà de 15 min à deux mesures (P360, étendue par P391) ; Fable au-delà de 3.

**Sortie du brouillon** (état au rang 9, tête `f96d24b`) : restent à cocher dans la PR : (a) CI verte à la tête `f96d24b` (exécution en cours au relevé, 15:40 UTC ; `fc7a7ce` verte) et au commit de la présente consignation ; (b) contrôle `grep` ci-dessous rejoué sur `main..HEAD` final ; (c) revue `/code-review` versée à la PR, si elle n'y est pas ; (d) question au mainteneur : le visa du 30/11/2026 (P411) vaut-il le « visa exprès » de P381 pour fermer #154, ou #154 sort-elle du corps de la PR (§ 4, questions) ; (e) ligne d'escalades de la PR à jour (ci-dessous). Issues du périmètre : #195, #200, #219, et #154 selon (d). Contrôles de la PR cochés ; CI verte à la tête ; `git log --format=%B main..HEAD | grep -iE '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +#[0-9]+'` ne rend rien (P366) ; fusion par le mainteneur en commit de fusion ; puis vérifier que les issues du périmètre restées dans le corps de la PR sont fermées, et elles seules.

**Vigilance** : `git stash` interdit ; clone superficiel : `git log -S` peut désigner une fausse racine ; **aucun mot-clé de fermeture dans un message de commit, pas même nié** (#216, P366) ; #163 (condition de M34) : § 4.

**Escalades** : Fable 1 sur 3 (rang 1b, ADR 0017, P382) ; aucune relecture Fable du plan (§ 4.3 de `routage.md`, P382) ; une reprise `coder` → `audit` consommée aux rangs 3 et 4 ; mineurs du rang 4 appliqués par la session (P410) ; arrêt de la session demandé par le mainteneur après le rang 4, sans condition d'arrêt de la fiche rencontrée (passation du 30/11/2026). Rang 5 : une reprise `coder` → `audit` (B1 bloquant, m1) ; m2 corrigé par la session (P412). Rang 7 : `macro` et `monnaie` arrêtés à leur plafond de tours (40), puis relancés pour rendre leur rapport ; une relance ciblée de `macro` (base) sur la partie #219. Fable : 1 sur 3, inchangé. Aucune condition d'arrêt de la fiche rencontrée (job « Tests » sous 15 min aux deux mesures du rang 6 ; aucune seconde reprise sur une issue ; trajectoires identiques au bit aux rangs 3 et 5).

## 2. Branches suivantes

Les branches fusionnées sont au § 7 ; lignes antérieures du présent tableau et renvois vers elles : historique, partie J, compléments du rang 1 de la ligne 13 ter, du rang 0 de la ligne 14 et du point d'étape après la fusion de la PR #208 et du point d'étape après la fusion de la PR #218, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune ; texte du 16/11/2026 : historique, partie J, complément du point d'étape après la fusion de la PR #208.

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 14 ter | J3-f2c « échelle effondrée et Trésor vidé » `claude/j3-f2c-echelle-effondree` — **rangs 0 à 9 faits**, sortie du brouillon à venir (PR brouillon #221, tête `f96d24b` ; ADR 0017, M35, M36 ; § 1) | #195, #200, #219, #154 (`Closes` ; #154 sur visa exprès, P381 ; clause de sortie de #219, P380) | P378 à P391 ; insérée avant la ligne 15, ce qui modifie P355 (P379). Ligne 14 bis, fusionnée (PR #218) : § 7. |
| 15 | J3-f1 « stabilité linéarisée » | S1 (à rédiger), #147, #116, #125 (point 2, `Closes`), #163 (P204) ; F2 (P249) ; #190 après décision du mainteneur (P300) ; #131 (points 1 et 3), #215 (P359) | Après la ligne 14 ter (P379 ; ordre 15 à 18 de P355 gardé). Préalables instruits hors branche pendant la ligne 14 ter : #131 (points 1 et 3) par `monnaie`, #190 ; S1 rédigée au point d'étape qui la précède (P390). Linéarisation sur le moteur ; C7 sur le socle linéarisé. **Condition de M34 : #163 avant la démonstration J4.** #180 avant F2 (P296). Redécoupage indicatif : J3-f1a « linéarisation » (S1, #116, #125, #147), puis J3-f1b « fiche 8 » (#163, #131, #190, #215 ; F2 et #180 à placer), à confirmer au point d'étape qui la précède. |
| 16 | J3-f2b « vitesses et arrivées » | S2 (à rédiger), #88, #111, #211, #214 (P356, P359) | Après J3-f1 (#116 → #111 ; demi-vies de S1 → horizon H de S2) ; ferme #114 (P361). Horizons de S2 jusqu'à 11 167 pas : forme dans la batterie à décider avant (P360). |
| 17 | J3-g1 « chemin chaud » | #110, #159, #160, #161, #156, #220 (P385) | Forme du code sans changement de résultat (critère « identique au bit ») ; avant G1, qui mesure le coût final. Six éléments : à redécouper au point d'étape qui la précède ; #220 après la ligne 14 ter, qui retire la « famille de #195 » de `classer_l_arret`. |
| 18 | J3-g2 « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #192 (P316), #204 (après décision du mainteneur), #205, #206, #207 (P326), #216 (P366, P384) | Dix exécutions, premières références, passage de J3. **Redécoupage proposé** (P326, à confirmer au point d'étape qui la précède) : J3-g2a « suites du script » (#192, #204 à #207, #216) puis J3-g2b « budget, références, passage » (G1, références, #179, #177, #189). Motifs par issue : historique, partie J, complément du rang 9 de la ligne 14 ; § 3. Onze éléments : à redécouper au point d'étape qui la précède. |

**J4, ligne « refus typés hors du sentier »** (P316), indicative, découpée au point d'étape qui précède le J4 : #194 (familles de refus hors d'`ArretMoteur`, ADR 0016, II), #197, #199, #201, #202 et Q-a.

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : S1 (J3-f1 ; #163 rédigée le 16/11/2026, P204) ; S2 (J3-f2b, ligne 16, P356) ; G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2). N1 et N2 du rang 0 de J3-e1 : créées le 26/11/2026, #175 et #176 (P257). N1 du rang 1 de J3-e2 : créée le 27/11/2026, #194 (P297). N2 à N6 du rang 9 de J3-e2 : créées le 27/11/2026, #198 à #202 (§ 3).

## 3. Issues hors plan

*Relevé du 30/11/2026, rang 4 de la ligne 14 ter* : **74 issues ouvertes** (`gh api` REST, issues ouvertes hors PR, 74 numéros, `architect`) : 73 au relevé du rang 2, plus #225 (P409). Relevés antérieurs : historique, partie J, compléments. La colonne « Branche prévue » n'est pas reportée sur GitHub.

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
| #81, #82 | Restitutions des blocs 8 et 9 | J4 | #81 : durée de i_CB < 0 sous déflation, commentaire du 30/11/2026 (P386), corrigé le même jour : deux épisodes, pas 4-27 et 38-327, minimum −7,870 % au pas 15 ; republication sous RD après le rang 4 (P400), non documentée comme faite : sous RD, (T2) à π\* = 0, pas 4-22 et 35-287, minimum −7,7790 % au pas 14 (C219 (vi), `a319c5b`) ; plancher (P181) et profondeur : #223 (P398) ; #82 amendée (P178) ; commentaire de `jeu` du 30/11/2026 : trésorerie disponible à la saisie, origine du plafond, infobulle de priorité, événement « adjudication non couverte » (demandé / couvert), motif de ν_G (P400) |
| #88, #111 | Fenêtre longue ; trajectoires C-HS | ligne 16 (P356) | #116 → #111 ; #88 reçoit « +141 pb et 0,42 % » de #171 (P267) |
| #108 | Identifiants Cn et Co | J5 | P46 (a) |
| #110 | Processeur de l'exécuteur en CI | J3-g1 (P60) | marge du noyau seul (P57, rang 8 de la calibration : historique, partie G) |
| #114, #131 | Critère I1 ; BC2 en log | #114 : ligne 16, sans `Closes` d'ici là (P332, P361) ; #131, points 1 et 3 : instruits hors branche par `monnaie` pendant la ligne 14 ter, tranchés avant la ligne 15 (P359, P390) | #114 rouverte le 29/11/2026 (§ 3, relevé) ; lignes (s) vers S1, S2, F2 (P331 (b)) ; #131 : (A) ou (L), § 4, questions |
| #116, #147 | Maquette conjointe ; C62 en régime linéaire | J3-f1 (S1) | #147 reçoit l'harmonisation « 63 tours » (P178) |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295) | option (a) de P82 maintenue, déplacée : n_a constante tant qu'aucun cadre n'est chargé par un scénario |
| #125 | Facteur de croissance par pas, formes et domaines du script | points 3 à 5 : faits en J3-e1 ; point 6 : **fait en J3-e2** (`74e1213`, `b9f66cd` ; P306), sans `Closes`, commentaire posté le 27/11/2026 (symptôme non observable depuis `d69a70e`) ; point 2 : J3-f1, `Closes` | point 1 réalisé en J3-c (P88) |
| #135 | `tab:phases` et levier de taux au J4 | J4 | recoupe #54, #56 |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* de la table | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4, avec le levier de taux (P303) ; crise au J6 (P215) | instruite au rang 1 de la calibration (P207) ; M28 non rouverte ; caisse : refus voulu (P216) |
| #148 | B_Bk, B_CB ≥ 0 sans contrôle sous rachat net | J4, instruction de `monnaie` avant (P178) | inactif au socle ; voie (ii) remesurée par la session le 27/11/2026, par appel direct de E10 et E11 : (B_CB ; B_Bk) = (7,5 ; −2,5) pour B = 5 (commentaire sur l'issue) ; lieu d'écriture : `sec:finances_publiques-conditions` (P311) |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #154 | Plafond de E1 sous placement raté prolongé | ligne 14 ter, rang 5 bis fait (`6abbba8`), `Closes` sur visa exprès (P381) : portée de P411 à confirmer (§ 4, questions) | volet 1 tenu (P375), republié au rang 4 (visa P402) ; volet 2 tenu aux six configurations sous P396, visa du 30/11/2026 (P411), ancien verdict conservé (`fc7a7ce`) ; retour sous θ_Tr temporaire : (T1') de C219, tenu |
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
| #190 | Motifs d'écartement des ménages non réexaminés à T1 | instruite hors branche pendant la ligne 14 ter, décision du mainteneur, puis J3-f1 (P300, P390) | sans rouvrir M27 ; critère avant l'essai |
| #192 | Constats mineurs de la revue finale de la PR #184 | J3-g2, avec #189 (P316) | sort de la ligne 13 ter (P312) ; avec #204 à #207 (P326) ; `outils/etat_stationnaire.py`, `outils/maquette_conjointe.py`, deux tests |
| #194 | Familles de refus hors d'`ArretMoteur` (N1) | J4 (P297), ligne « refus typés hors du sentier » (P316) | forme fixée par l'ADR 0016, II (P309) ; résultats identiques ; avec #197, #199, #201, #202 et Q-a |
| #195 | Noyau : identités jugées à l'échelle d'un bilan de banque centrale effondré | ligne 14 ter, rang 5 fait (`0642ee6`), `Closes` | ADR 0017, M35 ; banc sans arrêt, trajectoires identiques au bit ; `docs:` fait (`830d0dd`) ; suites proposées (b) et (c) du rang 9 (§ 4) |
| #197 | Moteur : `registre.avancer` hors de `_appeler`, `ValueError` brute si P_t ≤ 0 | J4, ligne « refus typés hors du sentier » (P316) | audit du rang 3 de J3-e2 ; défaut au sens de l'ADR 0016, pt 11 ; recoupe #199, Q-a, #194 |
| #199 | T3 : `ValueError` brute de `math.log(ω*/ω)` à μ̃ = −ln(DBL_MAX) et μ̄ au-delà d'environ 1e15 (N3) | J4, ligne « refus typés hors du sentier » (P316) | recoupe #197, Q-a ; pistes : borner μ̄, ou T3 en logarithmes |
| #200 | Noyau : `_echelle_de_ligne` juge « non nul » sur la cellule nette (N4) | ligne 14 ter, rang 3 fait (`da3af8e`), `Closes` | lecture par terme (M35) ; empreintes identiques ; `docs:` fait (`0ec6e71`) |
| #201 | Bloc prix : ξ non fini refusé sous « mu_tilde_suivant » ; docstring « Bornes » incomplète (N5) | J4, ligne « refus typés hors du sentier » (P316) | écrire ξ, puis μ̃, puis p respecte m2 |
| #202 | ADR 0016, point 10.4 : aucune division non gardée dans les chemins de vue et de noyau, hypothèse sans test (N6) | J4, ligne « refus typés hors du sentier » (P316) | `0.0 ** -a` serait aussi traduit en « division par zéro » |
| #204 | `Calculs.r_alpha` évalué hors du domaine déclaré 0 ≤ ζ ≤ 20 | instruction de `monnaie` (`macro` consulté), décision du mainteneur, puis J3-g2 (P326) | intervalle [2 ; 200] et ligne à ζ = 68 décidés par P273, sans mention de la borne P139 ; si refus : lignes publiées changées, visa |
| #205 | `superneutralite` : allocation non finie classée « non dépendante de ζ » (`dependantes_de_zeta`) | J3-g2, avec #206 (P326) | suite de #188 ; `monnaie`, circuit 3 ; sortie identique |
| #206 | `superneutralite` : `invariance` divise sans garde | J3-g2, avec #205 (P326) | ex-point (b) du rang 10 de la ligne 13 ter ; inatteignable (ν_H > 0 refusé au chargement) |
| #207 | Fiche de calibration : sondes par `calculer` à dater d'avant #185 | J3-g2 (P326) | ex-point (a) ; annotation datée par `monnaie` (l. 1206) et `macro` (l. 668, 701, 1895), versée par la session ; refus sur variante à remesurer ailleurs : à décider |
| #211 | E-8b : horizon en demi-vies, ē à définir (correction prospective) | ligne 16 (P359) | avec S2 et la question (c) de E-8a ; #211 → C46 |
| #214 | Délai de consommation sous φ = 1 « par l'investissement », contredit par E-7b | ligne 16 (P359) | documentaire ; mêmes passages que #111 ; `monnaie`, `macro` |
| #215 | Superneutralité : libellé du critère 13 (fiche 8) contre L2 ; seuil de C15 absent de `docs/blocs/menages.md` | ligne 15 (P359) | documentaire ; avec #190 (fiche 8) ; V_H = D_H à mesurer ; `macro`, `monnaie` |
| #216 | Mots-clés de fermeture dans les messages de commit | J3-g2a, règle et script (P366, P384) | créée le 29/11/2026 (P363) ; d'ici là, vigilance et contrôle de sortie du brouillon du § 1 |
| #219 | E8 négative, cliquet de E1 après un compte du Trésor vidé | ligne 14 ter, rang 4 fait (`a319c5b`), `Closes` | forme RD de E8 (M36) ; C219 tenu 27/27, visa du 30/11/2026 (P402) ; arrêt sous (T2) à π\* = 2 % (pas 26) levé ; `docs:` fait (`1dbc31b`) ; suite proposée (a) du rang 9 (§ 4) |
| #220 | Banc des bornes sous chocs : doublons d'aides de test, `ensemble_publie` « 1 à 1 », mineurs de la PR #218 | J3-g1 (P385) | créée le 30/11/2026 ; circuit 3, publications identiques à l'octet ; après la ligne 14 ter |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017, S4, G3) | J5 ou J7, hors branche (P394) | création approuvée le 30/11/2026 ; `etat/` ; le contrat déclaré (G1, M35) tient d'ici là |
| #223 | Bloc 8 : taux directeur négatif profond et durable après un choc déflationniste ; plancher et anti-emballement (P181) | avant J4 (P398) | créée le 30/11/2026 (`monnaie`) ; P181 hors de #219 ; liens #81, #163, #167, #131 |
| #224 | Bloc 9 : priorité de caisse effective (achats rationnés, transferts protégés après une adjudication non couverte) | avant J6 (P399) | créée le 30/11/2026 (`jeu`) ; `macro` pilote ; restitution au J4 par #82 |
| #225 | `outils/empreintes_des_bancs.py` : la docstring du banc « socle complet D » affirme Π^CB < 0 à π\* = 0, non mesuré | correctif rapide hors branche (P409) | créée le 30/11/2026 (`needs-triage`), relevée au rang 4 ; `main` fusionnée ensuite dans la branche de travail |

**Points ouverts sans issue** :
- mutant équivalent B_Bk/Res dans B5, à rouvrir avec le corridor (J6, P116) ;
- réserves mineures de J3-d2 non corrigées : lectures de `TABLEAU_DES_PHASES` non reliées au `.tex` ; contrôle de priorité du critère 12 doublé par le noyau pour les erreurs qui créent un découvert ; coût du socle complet publié sans verdict jusqu'à G1 (J3-g2) ;
- divergences du texte de l'ADR 0013 relevées par l'ADR 0014 (n5.1, n1.5, n6.3, n1.4, n7.5 ; compte rendu du rang 9, PR #151), sans effet sur les règles : non traitées par l'annotation du 26/11/2026, limitée aux contrats de J3-e1 ; elles restent à porter dans une annotation de l'ADR 0014.
- exception au contrat F3 (« seules fonctions qui indexent le registre ») : `SerieDuTestZero` lit `registre_prix[0]` et `registre_prix[n_a − 1]` (`2c31301`) ; exception déclarée (P265 ; ADR 0014, annotation F3 du 26/11/2026) ; une seconde lectrice dans `observation/` rouvre la forme ;

**Dépendances** (30/11/2026, rangs 0 à 9 de la ligne 14 ter ; versions antérieures : historique, partie J, compléments du point d'étape après la fusion de la PR #218 et antérieurs).
- **Rangs 5 à 9** : réalisées : M35 → #195 (rang 5) → #154 (rang 5 bis) ; P396 → #154 ; surface d'impact documentaire → rang 7. **Ajoutées** (sous réserve de création des issues proposées, § 4) : #219 → (a) forme fermée de E8 RD ; #195 → (b) niveau initial de l'identité cumulée ; #195 → (c) remesure du coût en CI → #110 (J3-g1) ; P413 → chantier de la référence de la borne de sommation (`tab:chantiers`).
- **Levées** : #87 → #210, #87 ↔ #154 et #219 ↔ #210 (#87 et #210 fermées par la PR #218 ; le second déclencheur reste dans le critère de #219) ; instruction de #195 et #200 → ligne « échelle effondrée » (réalisée : ligne 14 ter).
- **Ajoutées au rang 0** : ADR 0017 → M35 → #195 (rang 5) → #154 (rang 5 bis) ; #200 (rang 3) → #219 (rang 4) → #195 / #154 (ordre des commits, P380) ; #219 → #154 (retour sous θ_Tr temporaire, P381) ; #81 ↔ #219 (durée de i_CB < 0, P386) ; #220 → J3-g1, après la ligne 14 ter (`classer_l_arret`) ; #131 (points 1 et 3), #190 et S1 → ligne 15 (P390) ; M35 → `CLAUDE.md` et `docs/exigences.md` (P383).
- **Ajoutées au rang 1b** : M35 → #195 (rang 5) et #200 (rang 3), réalisée ; P392 (Higham vérifiée) → rang 7 ; #195 ↔ #222 (intégrité des sauvegardes : le contrat G1 de M35 tient jusqu'à #222, J5 ou J7, P394). **Levée** : ADR 0017 → M35 (réalisée).
- **Ajoutées au rang 2** : M36 → #219 (rang 4) ; P395 → rang 4 ; P396 → #154 (rang 5 bis) ; P397 → visa au rang 4 ; #219 (rang 4) → #81 (republication sous RD, P400) ; #81 ↔ #223 ↔ #163, #167, #131 (P398) ; #82 ↔ #224 → J6 (P399) ; M36 → rang 7 (encadré de E8, E1, options écartées, motif de ν_G). **Levée** : #81 ↔ #219 (question de P386 instruite au rang 2 ; P181 renvoyée à #223).
- **Rangs 3 et 4** : réalisées : M35 → #200 (rang 3) ; M36, P395 et P397 → #219 (rang 4) ; **levée** : #200 (rang 3) → #219 (rang 4), ordre tenu. **Ajoutées** : surface d'impact documentaire de `da3af8e` et `a319c5b` → rang 7 ; #225 → correctif rapide, puis `main` → branche de travail (P409). #219 (rang 4) → #81 (republication, P400) maintenue.
- **Maintenues** : #195 → #154 (partie E6, P364) ; #87 ↔ P216 ↔ #57 (J6) ; #131 (points 1 et 3) → S2 (P359) ; #211 ↔ S2 ; #214 ↔ #111 ; #215 ↔ #190 ; #216 → J3-g2a (P366, P384) ; lignes (s) de I1 → S1 et F2 (ligne 15), S2 (ligne 16) ; #80 ↔ #114 ; #211 → C46 ; C43 ↔ #214 ; C15 ↔ #215 ↔ #80 ; #114 ↔ #163 ; S1 → #163 → démonstration J4 (M34) ; #116 → #111 ; #204 ↔ #191 (lien historique) ; #205 ↔ #204 ; #205 ↔ #206 ; #207 ↔ #185 ; décision du mainteneur → #204 → J3-g2 (P326) ; #192 → J3-g2, avec #189 (P316) ; #195 ↔ #200 ; #197 ↔ #199 ↔ Q-a, avec #201, #202 et #194 (ligne J4, P316) ; ADR 0016, II → #194 ; #180 → F2 (P296) ; décision du mainteneur → #190 → J3-f1.

## 4. Décisions du mainteneur

M35 et suivantes : texte intégral dans le tableau ci-dessous, qui fait foi (historique, en-tête, annotation P388). M1 à M34, arrêtées du 29/09/2026 au 17/11/2026 : **texte intégral, qui fait foi**, avec le paragraphe d'introduction (forme canonique `Mn`, décisions de mise en œuvre sans numéro) : historique, partie J, complément du point d'étape après la fusion de la PR #218, § 4 (copié sans modification, P388). Le tableau ci-dessous en est l'index ; ses lignes portent les numéros lus par `outils/concordance_spec_moteur.py` (règle 4).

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
| M35 | 30/11/2026 | Tolérances du noyau, **révisant M22 sur son point « tolérances »** (ADR 0005, points 14 et 18 ; précédent : M25 révisant M24) : ADR 0017 accepté avec toutes les recommandations d'`architect`. Toute identité du noyau est jugée à \|r\| ≤ ε × (S + F) : S, échelle de bilan à l'ouverture, inchangée ; F, flux bruts de l'identité (somme des valeurs absolues des montants élémentaires exécutés depuis l'ouverture du pas) ; ε = 1e−12 inchangée. L'identité cumulée de la valeur nette est jugée sur son incrément ; son niveau est publié sans arrêt, hors de l'état. ε_V est fusionnée dans ε (trois paramètres du cadre). L'échelle d'une ligne se lit par terme (#200). Aucune constante absolue, aucun plancher, aucun état nouveau ; trajectoires identiques au bit. Sous-options : S1 (a) F en flux seuls ; S2 (a) toutes les identités à tolérance ; S3 (a) rapports publiés en \|r\| / S, F calculée seulement en cas d'échec du premier temps ; S4 (G1) contrat déclaré de sauvegarde exacte ; S5 (a) domaine S_s > 0 et repli de l'ADR 0016, I, gardés. Masquage déclaré : au pas effondré, seuil de détection ≈ ε × flux bruts de l'identité. Lettre de `CLAUDE.md`, « Architecture », et de `docs/exigences.md`, l. 190, modifiée par la session ; l. 40 inchangée (P393). | ADR 0017 ; ADR 0005, 0014 et 0016 annotés ; #195, #200 |
| M36 | 30/11/2026 | Encaisse visée du Trésor (E8), **citant et révisant M33** sur « M^G\* = m × paiements bruts », lus jusqu'ici en montants exécutés (ADR 0005, point 13, annotation du 04/10/2026 ; précédents : M25 révisant M24, M35 révisant M22) : forme **RD**, M^{G\*}_t = ν_G × paiements **dus** du pas = ν_G × [G + Tr + max(0 ; i_CB B/n_a) + max(0 ; −Π^CB) + (G^visé − G^plan) + (Tr^lev − Tr)]. Le max(0 ; i_CB B/n_a) est une **lecture de signe déclarée, dans E8 seule** ; E9 garde i_B B signé. max(0 ; −Π^CB), couverture de la perte de la banque centrale (ligne 16), entre dans les paiements bruts ; test par appel direct avec Π^CB < 0 ; identité au bit sans choc. ν_G = 1,15 inchangé. Motif : encaisse visée négative et cliquet de E1 après un compte du Trésor vidé (#219), levés par un mécanisme, sans borne. Désaccord partiel entre `macro` (R seul admis en variante, domaine déclaré) et `monnaie` (opposé) tranché par ce choix (P401). | ADR 0005, point 13, annoté ; #219, #154 ; fiche 9 § 8 : mention à porter (points ouverts) |

**Décisions sans numéro M et points P1 à P73, D1 à D13, G1, F2, S1, S2** : historique, partie A, § 4. Elles restent en vigueur tant qu'aucune décision ultérieure ne les remplace ; numéros rappelés par les fiches des branches jusqu'à J3-e2 : historique, partie J, complément du point d'étape après la fusion de la PR #208.

**Décisions P74 à P171** : historique, parties B à F, § 4 et compléments (texte inchangé ; plage par partie : « Lecture des renvois »), en vigueur ; anciens paragraphes de renvoi : partie G, complément du rang 1 de la calibration.

### Décisions P172 à P332 (index)

Index des décisions P172 à P322 (sous-sections « P200 et suivantes » à « P312 et suivantes » de la tête jusqu'au 28/11/2026) et texte de P323 à P332 (plan de la ligne 14 et critères du rang 1) : historique, partie J, complément du rang 9 de la ligne 14 (texte inchangé), en vigueur ; chaque paragraphe d'index y renvoie au lieu du texte.

### Décisions P333 à P354 (ligne 14, rangs 2 à 9), 28 et 29/11/2026 (index)

Texte de P333 à P354 et lectures validées sans numéro des rangs 2 à 7 : historique, partie J, complément du point d'étape après la fusion de la PR #208 (texte inchangé), en vigueur, sauf P348, remplacée par P356.

### Décisions P355 à P366 (point d'étape après la fusion de la PR #208), 29/11/2026 (index)

Texte : historique, partie J, complément du point d'étape après la fusion de la PR #218, § 4 (texte inchangé), en vigueur, sauf P355, modifiée par P379.
- **P355** : ligne 14 bis avant la ligne 15 (ordre modifié par P379) ;
- **P356** : J3-f2 redécoupée en lignes 14 bis et 16 ; remplace P348 ;
- **P357** : périmètre de la ligne 14 bis ;
- **P358** : #87 jugée sur le socle complet depuis l'état résolu ;
- **P359** : #211, #214 et (c) de E-8a vers la ligne 16 ; #131 et #215 vers la ligne 15 ;
- **P360** : job « Tests » au-delà de 15 min : condition d'arrêt (étendue par P391) ;
- **P361** : #114 ouverte jusqu'à la ligne 16 ;
- **P362** : #213 en correctif rapide (PR #217) ;
- **P363** : #216 créée ;
- **P364** : option A sur #154 et #195 ; ligne « échelle effondrée » ;
- **P365** : corrections de la relecture Fable du plan acceptées ;
- **P366** : #216 entière en J3-g2a.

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

### Décisions P378 à P391 (point d'étape après la fusion de la PR #218, rang 0 de la ligne 14 ter), 30/11/2026 (index)

Texte : historique, partie J, complément du rang 2 de la ligne 14 ter (copié sans modification), en vigueur ; index d'une ligne par décision : complément des rangs 3 et 4. Rappels : **P379** (ligne 14 ter avant la ligne 15, **modifie P355**) ; P380 (clause de sortie, § 1) ; P381 (#154 sur visa exprès) ; P382 (Fable 1 sur 3) ; P383 (accord de principe pour M35) ; P388 (texte de M1 à M34 sorti) ; P389 (suppression de `ccr-e5be5328-tvkv0d`) ; P390 (#131, #190 et S1 hors branche) ; P391 (condition d'arrêt de P360 étendue).

### Décisions P392 à P401 (rangs 1b et 2 de la ligne 14 ter), 30/11/2026 (index)

Texte : historique, partie J, complément des rangs 3 et 4 de la ligne 14 ter (copié sans modification), en vigueur.
- **P392** : Higham (2002) à vérifier sur l'ouvrage avant le rang 7 (précisée par P413) ;
- **P393** : `docs/exigences.md`, l. 40 inchangée ; l. 190 et `CLAUDE.md` modifiés par la session (précise P383) ;
- **P394** : #222 créée (empreinte d'intégrité des sauvegardes, J5 et J7) ;
- **P395** : critères C219 approuvés avant l'essai ;
- **P396** : critères du volet 2 de #154 réécrits sous M35, approuvés avant l'essai ;
- **P397** : changements publiés attendus au rang 4, annoncés ; visa du mainteneur au rang 4 (donné : P402) ;
- **P398** : #223 créée ; P181 hors de #219 ;
- **P399** : #224 créée ;
- **P400** : commentaires sur #82 et sur #81 ;
- **P401** : désaccord partiel `macro` / `monnaie` tranché par M36.

### Décisions P402 à P410 (rangs 3 et 4 de la ligne 14 ter), 30/11/2026 (index)

Texte : historique, partie J, complément des rangs 5 à 9 de la ligne 14 ter (copié sans modification), en vigueur.
- **P402** : visa du rang 4 (C219, banc P274, état initial à r̄ < 0) ;
- **P403** : résolveur de l'état initial, option (b), forme fermée branchée sur le signe de i_CB ;
- **P404** : banc ν_G = 1 (P274), critère nouveau prospectif, ancien verdict publié ;
- **P405** : lecture R5 (part de G^plan non servie faute de biens non due) ;
- **P406** : lecture R6 ((iii bis) de C219 jugé avec (i), (ii) et (iv)) ;
- **P407** : garde NaN de E8, max(x ; 0) ;
- **P408** : publication des pas où les lectures de signe de E8 mordent ;
- **P409** : #225 créée, correctif rapide hors branche ;
- **P410** : mineurs du rang 4 appliqués par la session, relus par `audit`.

### Décisions P411 et suivantes (rangs 5 à 9 de la ligne 14 ter), 30/11/2026

Décisions du mainteneur du 30/11/2026, consignées d'après les messages de `0642ee6`, `6abbba8` et `830d0dd` et le brief de la session :
- **P411** : **visa** du verdict du volet 2 de #154 sous les critères P396 (six configurations « tenu ») et du banc de #195 sans arrêt, pour pousser ensemble `code:` #195 (`0642ee6`), `tests:` #154 (`6abbba8`) et le `docs:` d'exception de la règle 9 (`f298557`) ; tableau avant / après du message de `0642ee6` ;
- **P412** : mineur m2 d'`audit` sur `0642ee6` (seuil ε (S + F) non fini quand S + F déborde) corrigé **par la session**, sans nouvelle reprise `coder`, puis relu par `audit` : conforme (précédent : P410) ;
- **P413** : borne de sommation (`sec:cadre-identites`, pire cas, u = 2^−53) écrite dans la spécification **comme vérifiée par la mesure sur le moteur, sans attribution bibliographique** ; la vérification de Higham reste un chantier (`tab:chantiers`), le réseau de la session ayant refusé `epubs.siam.org` et `maths.manchester.ac.uk` ; **précise P392**, qui demandait la vérification sur l'ouvrage avant le rang 7 ;
- **P414** : cas δ = 2e−11 de la mutation (b) (variation d'instrument, ligne 21), proposé par `macro` à titre prospectif : **refusé** ; le critère écrit avant l'essai (ADR 0017, point 17.5) est tenu, et le test publie les rapports de la banque (2,27) et de la banque centrale (18,2).

**Questions au mainteneur, non bloquantes** : Q-b à Q-d (texte : historique, partie J, § 4) ; Q-a : ligne J4 « refus typés hors du sentier » (P316) ; **#131, points 1 et 3** : (A) ou (L), `monnaie` instruit hors branche (P390), le mainteneur tranche avant la ligne 15 ; **E-8a, (c)** : `monnaie` tranche à la ligne 16, avec #211. **Rang 9** (avant la sortie du brouillon) : **(Q1)** P411 vaut-elle le visa exprès de P381 pour fermer #154 (ligne `Closes` gardée), ou #154 reste-t-elle ouverte (ligne retirée du corps de la PR) ? **(Q2)** déclarer dans l'encadré de `eq:noyau-tolerance-pas` l'hypothèse ε < 1 (premier temps fini), remarque d'`audit` et de `macro` : commit `docs:` dans la branche, ou issue ? **(Q3)** création des issues proposées (a) à (c) du rang 9 (compte rendu d'`architect` du 30/11/2026).

**Points ouverts au 30/11/2026** (rang 9 de la ligne 14 ter ; version du rang 4 : historique, partie J, complément des rangs 5 à 9 de la ligne 14 ter ; versions antérieures : même lieu, compléments des rangs 3 et 4 et du rang 2, et `git show 32b7c64:docs/feuille-de-route.md`) :
- ligne 14 ter : sortie du brouillon (§ 1) ; Q1 à Q3 ci-dessus ; issues proposées, non créées : (a) forme fermée de l'état stationnaire sous E8 RD (B > 0 supposé, D2 < 0 rendu sans refus), (b) niveau initial e_0 de l'identité cumulée non contrôlé, (c) coût du noyau seul à remesurer en CI et republier ; référence de la borne de sommation : chantier (P413) ; republication sur #81 sous RD (P400) ; #225 en correctif rapide (P409) ; M36 portée au § 8 de la fiche 9 (annotation du 30/11/2026, `docs/blocs/finances_publiques.md:1581`), la mention « à porter » du tableau du § 4 est caduque ;
- branche distante `ccr-e5be5328-tvkv0d` (`caa6cce`) : suppression autorisée (P389), refusée par le proxy ; branche assignée de la session cloud du 30/11/2026, `ccr-be3a358b-dd929y` : suppression refusée par l'outil ; **toutes deux à supprimer par le mainteneur** ;
- préalables de la ligne 15, hors branche : #131 (points 1 et 3), #190, S1 (P390) ; condition de M34 : **#163 traitée avant la démonstration J4** (ligne 15) ;
- priorité de caisse de G avant Tr : restituée au J4 (#82), ordre à instruire avant J6 (#224, P399) ;
- seuils et horizons des lignes (s) de I1 (P331 (b)) ; #114 ouverte jusqu'à la ligne 16 (P361) ;
- identité au bit des sorties du script et de la maquette (#179, #189, J3-g2) ; #110 et #220 (J3-g1) ; refus typés : ligne J4 (P316) ; catégorie « placement raté » de C1 (J6) ;
- 19 erreurs ruff de `tests/invariants/test_socle_complet.py`, antérieures à la ligne 14 (ruff hors de la CI) ;
- déjà ouverts : P181 (instruite par #223, P398), #155, #11, #14 ; J3-f1, J3-g1 et J3-g2 à redécouper au point d'étape qui précède chacune (P326, P366, P385) ;
- en attente du mainteneur : #190 ; Q-b à Q-d et questions ci-dessus.


## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; restent S1, S2, F2, G1, H1 et les lignes (s) de I1 (lignes 15 à 18) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau et renvois vers elles : historique, partie J, compléments du rang 1 de la ligne 13 ter, du rang 0 et du rang 9 de la ligne 14, du point d'étape après la fusion de la PR #208, du point d'étape après la fusion de la PR #218 et des rangs 3 et 4 de la ligne 14 ter (PR #208 et #217), et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-f2a-bornes-sous-chocs` | #218 | J3 (ligne 14 bis, J3-f2a « bornes sous chocs ») | **30/11/2026, 06:03 UTC, commit de fusion `5690177`** (parents `191de21`, `134feba`) | Fermées : #87, #210, elles seules (relevé du 30/11/2026) ; #154, #195, #200 ouvertes, reprises par la ligne 14 ter. 14 commits hors fusion (5 `tests:`, 9 `docs:`), sans `src/` ni `outils/` ; P367 à P377 ; Fable : 1 sur 3 ; CI verte, dernier run de la PR : 11 min 24 s (29/11/2026, 21:32 UTC, `gh run list`). Rangs, verdicts et mesures : historique, partie J, complément du rang 10 de la ligne 14 bis. Issues nées : #219, #220. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Lignes antérieures au 13/11/2026 : historique, partie A, § 8 ; ligne du 13/11/2026 : partie B, § 8 ; lignes du 14/11/2026 et du 15/11/2026 (rang 0 de J3-d2) : partie E, § 8.

Aucune ligne depuis le 15/11/2026, rang 0 de J3-d2. L'instruction hors branche de #131 (points 1 et 3, `monnaie`) et de #190 pendant la ligne 14 ter (P390) y sera tracée.

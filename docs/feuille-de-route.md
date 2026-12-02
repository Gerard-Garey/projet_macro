# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à J et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 02/12/2026, rang 10 de la ligne 15 bis (`architect`) — `main` = `1272e75` (fusion de la PR #239, correctif rapide de #110, point 1), fusionnée dans la branche par `851e7ff` (rang 0 bis) ; branche `claude/j3-f1b-calibration-c7` à `f14a2cf` (PR #240, brouillon) ; fiche de la ligne 15 bis mise à jour : rangs 0 bis à 9 faits, #243 au périmètre, réouverture de #163 sous Ball (1994) (**M37**), critères d'acceptation, escalades et relevé de fin (§ 1) ; décisions P460 à P476 du 02/12/2026 et M37 (§ 4) ; #241 à #248 au relevé (§ 3) ; points ouverts au 02/12/2026 (§ 4). Mise à jour précédente : 01/12/2026, rang 0 de la ligne 15 bis (`architect`) — `main` = `0a80260` (fusion de la PR #232 : ligne 15 fusionnée, § 7) ; branche `claude/j3-f1b-calibration-c7` créée le 01/12/2026 depuis `0a80260`, PR brouillon ouverte par la session avec la présente consignation ; **fiche de la ligne 15 bis** (§ 1) ; ligne 15 ter ajoutée (§ 2) ; relevé du 01/12/2026, #235 à #238 créées (§ 3) ; décisions P450 à P459, dont le critère de #190 écrit avant l'essai (P458) et le rang 3 bis (P459) ; texte de P442 à P449 sorti, index en tête (§ 4) ; fiche de la ligne 15 à sa fusion, lignes remplacées, point d'étape d'`architect` et critère de #190 en texte entier : historique, partie J, complément du point d'étape après la fusion de la PR #232. Mises à jour antérieures : même lieu, puis complément du rang 11 de la ligne 15 et compléments précédents, partie I et ses compléments, parties H à A et `git log -- docs/feuille-de-route.md`.

## 1. Branche de travail en cours

**Ligne 15 bis, J3-f1b « calibration C7 de la fiche 8 »** — `claude/j3-f1b-calibration-c7`, créée le 01/12/2026 par la session depuis `main` = `0a80260` (fusion de la PR #232) ; PR brouillon ouverte par la session avec la présente consignation. Plan : point d'étape d'`architect` du 01/12/2026 ; décisions P450 à P459 (§ 4). Textes entiers (point d'étape, critère de #190 écrit par `macro` avant l'essai) et fiche de la ligne 15 à sa fusion : historique, partie J, complément du point d'étape après la fusion de la PR #232. Ligne 15 ter : § 2. **État au 02/12/2026** (tête `f14a2cf`, PR #240) : rangs 0 à 9 faits ; #163 rouvert dans la branche sous Ball (1994) le 02/12/2026 (M37, P469 à P475), recalé à λ_e = 2,7 et republié par un second passage de `docwriter`. **Reste** : rang 10 (cases de la PR, sortie du brouillon, fusion par le mainteneur).

**Périmètre (P450, P463)**, un `Closes` par ligne dans le corps de la PR : #234 (durcissements des outils de S1 et de la maquette, P453) ; #236 (rattrapage du niveau des prix versé dans `outils/`, P451) ; #163 (C7 : a_π, a_I, λ_e, P454, rouvert par M37) ; #190 (motifs de M27 à T1, critère P458) ; #215 (libellé du critère 13, P459) ; **#243** (attribution de la racine quasi double de E^CB dans l'outil de S1, ajoutée le 02/12/2026, P463). Rien d'autre. Le point 1 de #110 passe par un correctif rapide hors périmètre, sans `Closes` (P455).

| Rang | Issue | Travail | Agent, fiche | Circuit | Effet attendu ; état |
|---|---|---|---|---|---|
| 0 | — | Consignation : fiche, P450 à P459, bascule de la tête, entrée « critère S1 (J3) » de `CONTEXT.md` (P456) ; #235 à #238 créées (P451, P452) ; PR brouillon | `architect` ; session | — | aucun ; fait : présente consignation |
| 0 bis | #110 (pt 1) | Fusion de `main` dans la branche après celle de la PR #239 (correctif rapide `repo:`, `lscpu` dans le job « Tests », branche `claude/correctif-110-lscpu`, sans `Closes`, P455) ; **avant le rang 4** | mainteneur (fusion de la PR #239) ; session | correctif rapide | aucun ; fait : fusion `851e7ff` |
| 1 | #234 | Les cinq durcissements de l'issue, chacun protégé par un test (points 1, 4 et 5 requis par les critères 4 et 6 de #163) | `coder` → `audit` | 3 | aucun : 8,48 et 3,66 remesurés identiques ; empreintes des bancs identiques ; fait : `ef4e74e`, `b76e9e5` |
| 2 | #236 | Rattrapage du niveau des prix (38 % / 77 % / pas 342) versé dans `outils/` avec sa commande, et test de propriété | `coder` → `audit` → `monnaie` (contrôle de la reproduction) | 3 ; critère écrit avant l'essai par `monnaie` | aucun : valeurs reproduites à la précision publiée ; fait : `1a7b27b`, `9e61fb9`, `90e560b` (`docs:` minimal, exception à la règle 9) |
| 3 | #163 | **Précisions (i) à (v) des critères, avant l'essai** (P454) ; sources lues ; définition du ratio de sacrifice ; critère 12 | `monnaie-approfondi` (pilote ; propose (ii)) ; `macro` ((v), λ_w·β) ; `jeu` (frontière de a_π, lisibilité) | approbation du mainteneur avant l'essai | aucun ; fait le 01/12/2026 (critères consolidés : PR #240, commentaire 7324533690) |
| 3 bis | #215 | **Instruction avant le rang 4** (P459) : lecture de L2 et libellé du critère 13 ; correction prospective du 05/10/2026 (spécification l. 3163) non appliquée par le script ; seuil d'I1-e5 ; critère V_H = D_H | `monnaie-approfondi` (pilote du critère 13) ; `macro` consulté | deux lectures : avis, décision du mainteneur avant le rang 4 | aucun ; fixe le libellé sous lequel le rang 4 republie le critère 13 ; peut se mener avec le rang 3 ; fait le 01/12/2026 (commentaire 7323775097) |
| 4 | #163 | **Essai et calibration** de a_π, a_I et λ_e dans `moteur/parametres/banque_centrale.py`, avec les sources | `coder` → `audit` → `monnaie-approfondi` ; `macro` consulté ; `jeu` si a_π approche de la zone d'inversion | 1 (approche décidée par M32) ; **visa du mainteneur a priori** (P454) | état stationnaire inchangé ; valeurs dans la fourchette sourcée : seuls les champs `source` changent ; sinon, trajectoires sous chocs changées au premier ordre ; fait en deux temps : λ_e = 0,30 sous la borne 11,7 % (`3667dac`, `9a5eb1c`, `379a34e`, `bc991d8`, `dab2070`, `04a9682` ; visa P460, verdict publié), puis **réouverture M37** : λ_e = 2,7 sous la borne 2,92 % (`2908d7f`, `6959fb7`, `8033e51`, `59edcc4`, `a77ecca`, `f402ce7`, `6d8670c`, `dbc796f`, `f14a2cf` ; visa P474) ; #243 (P463) : `e63ac73`, `1b45a38`, `86d4d54`, `2d31271` |
| 5 | #190 | Mesure du critère P458 sur la table T1 finale par `releve_motifs_m27()` (`outils/maquette_conjointe.py`) | `coder` → `audit` ; `macro` (pilote, visa des valeurs) ; mainteneur (textes des motifs, condition d'arrêt 5) | 2 | lignes nouvelles de la maquette (tableau avant / après) ; verdicts des motifs 1 et 2 ; aucun résultat du moteur ; fait : `08283d3`, `0597119`, `dda10c9`, `b96c4a4` ; arrêt sur la condition 5, M27 maintenue (P464) |
| 6 | #215 | Libellé du critère 13 selon le rang 3 bis ; seuil de 0,1 point reporté dans `menages.md` ; V_H = D_H mesuré par un test | `macro` + `monnaie` ; `coder` → `audit` (test) | 4 (+ 3) | aucun verdict ; correction prospective si le critère change, ancien verdict publié ; fait : `991dac3`, `a0c631f` |
| 7 | — | Mesures « après » : job « Tests » ; coût du noyau ; empreintes | session | — | fait à `e2c989d` (relevé de fin ci-dessous) ; non remesuré à la tête |
| 8 | toutes | `docwriter`, un seul passage (règle 9), un commit `docs:` par issue ; qualification « critère S1 (J3) » (P456) ; l. 3218 republiée par l'outil du rang 2 | `docwriter` ; validation : `monnaie` (#163, #236), `macro` (#190, #215) | règle 9 | aucun ; fait : `dae8831`, `e77697f`, `e89298b`, `2d31271`, `a7fe762`, `6a4466f`, validation `e2c989d` ; **second passage** après la réouverture (exception à la règle 9) : `a77ecca`, `f14a2cf` |
| 9 | toutes | Revue finale complète (règle 10) sur `git diff main...HEAD`, et `/code-review` | `audit` (`app-review` non déclenché : restitution inchangée) | — | fait à `e2c989d` : conforme avec réserves (m1 à m4) ; `/code-review` (6 constats) ; après la réouverture : audit léger (`8033e51`) et `/code-review` de `e2c989d..f402ce7` (`6d8670c`, `dbc796f`) |
| 10 | — | Consignation ; cases de la PR ; sortie du brouillon ; fusion | `architect` ; session ; mainteneur | — | consignation faite (02/12/2026) ; reste : cases, sortie du brouillon, fusion |

**Ordre des commits qui changent un résultat** : un seul, #163 au rang 4. Il vient après #234 (rang 1 : tableau mesuré avec les outils durcis), #236 (rang 2 : republication mécanique du rattrapage) et le rang 3 bis (libellé du critère 13 republié) ; il précède #190 (motifs mesurés sur T1 finale) et `docwriter`. Forme P423 (`code:` et `tests:` séparés, exception déclarée si une batterie échoue au commit intermédiaire). Lignes attendues du tableau avant / après : a_π, a_I, λ_e ; critère S1 (J3) aux trois π̄ (ρ_c, demi-vies, pire branche) et marge conjointe ; C11 (−δ/a_I) et k = 1/a_I de l'énoncé destiné au joueur (P439) ; 38 % / 77 % / pas 342 ; D3 (13,62) ; ratio de sacrifice, à côté de 1/(λ_e λ_w β (1 + π\*)) ; critère 12 (ρ_c, ρ_b) ; critère 13 republié ; empreintes des bancs ; verdicts republiés des lignes 14 et 14 bis touchées ; SHA-256 de l'état stationnaire (inchangé attendu).

**Critères d'acceptation** (écrits avant l'essai ; ceux de #163 précisés au rang 3, la lecture de #215 instruite au rang 3 bis) :
1. **Commun** : aucun fichier de `src/` ne change, sauf `moteur/parametres/banque_centrale.py` au rang 4 ; SHA-256 de la sortie d'`outils/etat_stationnaire.py` (`e3e89e6a…dd0f8`) et verdicts du test zéro identiques — **précisé le 02/12/2026** : le SHA-256 passe de `e3e89e6a…dd0f8` à `c6ab4dc2…4c2a`, par les seules lignes de λ_e (rang 4, P460 puis P474 ; `2908d7f` : `9d8cdcf9…` → `c6ab4dc2…`) et les libellés et l'ordre de la liste L2 (#215, `991dac3` : `d1471600…` → `9d8cdcf9…`, paires identiques au bit) ; aucune valeur de l'état stationnaire ne change ; empreintes des bancs identiques hors du rang 4 ; contrôle P366 vide contre `origin/main` ; job « Tests » sous 15 min.
2. **#234** : les cinq points de l'issue, chacun protégé par un test ; valeurs publiées inchangées.
3. **#236** : la commande reproduit 38 %, 77 % et le pas 342 à la précision publiée ; le test énonce une propriété (rattrapage partiel en 120 tours, changement de signe ultérieur, écart d'arrivée −δ/a_I, C11) ; valeurs liées au texte (P242).
4. **#163** : **essai rouvert (M37) jugé aux critères C1 à C6 du 02/12/2026** (P470 ; PR #240, commentaire 7342692836), écrits avant l'essai : SR_Y^Ball (π̄₀ = 2 %, Δ = 1 point, fenêtre [0 ; t_c + 12] tours) ≤ 2,92 % (Ball 1994, tableau 5.3) ; grille G′ = {0,20 ; … ; 4,00} et contrôle de monotonie {5 ; … ; 12}, λ_e = min{λ ∈ G′ : SR_Y^Ball(λ′) ≤ 2,92 pour tout λ′ ≥ λ} ; R0 à R4, T3 ≤ 1 %, sensibilité de SR_U ≤ 1 % ; C4 bis et C6 publiés sans seuil ; S1 « < 1 » sur 29 et 31 branches aux trois π̄, mode D5 |λ| < 1 − 1e−6, marge « ≥ 2,9 (domaine de a_π) » ; T2 remplacé par T2′ (P471). L'essai à λ_e = 0,30 a été jugé aux critères 1 à 8 de l'issue, avec les précisions du rang 3 (P454), et son verdict « tenu » reste publié (correction prospective) : (i) H = max(720 ; 20 demi-vies), jusqu'à environ 11 800 pas : mesure longue dans `outils/` avec sa commande, test au niveau de la propriété ; (ii) points de la grille ×2 hors du domaine 0 < a_π < 1,5, traitement proposé par `monnaie` ; (iii) conversion chômage → production (loi d'Okun ; #46 au J4) ; (iv) lien entre D3 et le ratio de sacrifice de l'issue ; (v) racine ≈ 0,9969 déclarée, ou attribuée par `macro`.
5. **#190** : critère P458 (résumé au § 4 ; texte entier dans l'historique).
6. **#215** : critères de l'issue, lus selon le rang 3 bis ; V_H = D_H mesuré par un test (proposition de `macro` : B_H,t = 0 exactement à chaque pas du test zéro, 720 pas, π\* ∈ {0 ; 2 % ; 10 %}).
7. **#243** (P463) : la limite de l'attribution des racines déclarées de S1 (racine de E^CB quasi double avec le mode de r̂\*) est déclarée dans l'outil (`86d4d54`) et dans la méthode du critère S1 (`2d31271`, `a77ecca`).

**Conditions d'arrêt** : celles de #163 (source illisible ; cible tenable seulement en changeant λ_w ou β ; valeur hors domaine ; vitesse qui change l'état stationnaire ; rayon ≥ 1 ; désaccord entre `monnaie` et `macro`) ; racine ≈ 0,9969 non attribuable (continuum : rapport sans verdict, exigences § 2.7) ; critère 12 devenu « déterminant » (ADR 0008, II.7 : décision et nouvel ADR) ; critère S1 (J3) republié « non tenu » ; valeur publiée issue d'un jeu de paramètres refusé par le moteur (point 5 de #234 : rapport, décision du mainteneur) ; conditions 1 à 7 du critère de #190 (P458), la 5 décidée à la mesure ; ligne du tableau inexpliquée ; changement dans `src/` hors du rang 4 ; seconde reprise `coder` → `audit` sur une issue ; job « Tests » au-delà de 15 min à deux mesures (P360, P391) ; plus de 30 s de tests ajoutés par un rang : rapport avant le commit (P455) ; Fable au-delà de 3.

**Visas** : #163, **mainteneur a priori** (P454 : contrat partagé des paramètres typés, verdicts republiés) ; #236, `monnaie` ; #234, aucun (`audit`) ; #190, `macro` (valeurs) et mainteneur (textes des motifs, condition d'arrêt 5) ; #215, `macro` et `monnaie`, mainteneur si le libellé du critère 13 change (correction prospective, ancien verdict publié).

**Consultation de `jeu`** (fiche de base) : au rang 3, puis au rang 4 si a_π se rapproche de la zone d'inversion : frontière de la marge (a_π ≈ 1,39 ; inversion du signe dès le facteur 2,02, zone non mesurée : borner le levier de règle au J4 ?) ; lisibilité du ratio de sacrifice (critère 19 (a) de la fiche 8) ; demi-vies de plus de 60 tours à déclarer (critère 19 (e) (iii)).

**Sortie du brouillon** : rang 0 bis fait ; contrôles de la PR cochés ; CI verte à la tête ; `git log --format=%B origin/main..HEAD | grep -iE '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +#[0-9]+'` ne rend rien (P366) ; fusion par le mainteneur en commit de fusion ; puis vérifier que #234, #236, #163, #190, #215 et #243 sont fermées, et elles seules (#244 à #248 restent ouvertes).

**Relevé de fin** (02/12/2026, tête `f14a2cf`) :
- 38 commits sur `origin/main`, dont la fusion `851e7ff` ; seul `src/nations/moteur/parametres/banque_centrale.py` change dans `src/` (`git diff --stat origin/main...HEAD -- src`, 26 insertions, 2 suppressions) ;
- SHA-256 de la sortie d'`outils/etat_stationnaire.py` : `c6ab4dc2…4c2a` (remesuré par `architect` à `f14a2cf`) ;
- contrôle P366 vide contre `origin/main` (remesuré à `f14a2cf`, 0 ligne) ;
- batteries (messages de commit, non remesurées par `architect`) : unitaires 2 457 réussis, 2 ignorés, 2 xfail (#80) à `dbc796f` ; invariants 993 réussis, 3 ignorés, 6 xfail à `f402ce7`, puis, sur les trois fichiers touchés par `dbc796f`, 104 réussis et 5 xfail (1 C219 (v) #248, 3 banc de #195 #247, 1 ancienne clause de T2) ; concordance et matrices `--strict` sans écart ;
- coût du noyau : 0,3106 ms par pas à `e2c989d` (run 46853945255), contre 0,4052 ms sur `main` (run 46730411633) ;
- job « Tests » : 9 min 15 s à `e2c989d` (12 min 03 s à `6a4466f`) ; **non remesuré à la tête** : CI de `f14a2cf` à lire avant la sortie du brouillon ;
- empreintes des bancs : 93 écarts à la référence `3667dac` sous λ_e = 2,7 (seul « essai pur π\* = 0 » inchangé), au tableau visé (P474) ;
- fermetures attendues : #234, #236, #163, #190, #215, #243.

**Vigilance** : `git stash` interdit ; clone superficiel : `git log -S` peut désigner une fausse racine ; **aucun mot-clé de fermeture dans un message de commit, pas même nié** (#216, P366) ; clone cloud : `origin/main` pour P366 ; « critère S1 (J3) » dans les issues et les PR (P456) ; job « Tests » à 13 min 27 s sur `main` à `0a80260`, marge ≈ 1 min 33 s.

**Escalades, relances et arrêts** (détail : PR #240, passations des 01 et 02/12/2026) : point d'étape d'`architect` et critère de #190 de `macro`, hors branche : § 8 ; dans la branche, en plus des lignes de la PR :
- **arrêt sur P1** (unité de la fourchette de Ball, constatée par `monnaie` à la validation de fin de branche) avant la revue finale ; instruction par `monnaie-approfondi`, puis décision du mainteneur (P469, M37) ;
- **second passage de `docwriter`** (`a77ecca`, `f14a2cf`), exception à la règle 9 justifiée par la réouverture de #163 après le premier passage (M37) ;
- **arrêt sur les invariants rouges à `8033e51`** (banc de #195 à θ_Tr = 0,4, C219 (v) à π\* = 0) : décision du mainteneur, λ_e = 2,7 gardé et échecs attendus (P475) ;
- deux redémarrages du conteneur, dont un pendant le premier passage de `docwriter`, repris par un nouveau passage ;
- incident `git stash` de `monnaie` (passation du 02/12/2026, § 7 : arbre vérifié intact) ;
- Fable : 0 sur 3.

## 2. Branches suivantes

Les branches fusionnées sont au § 7 ; lignes antérieures du présent tableau et renvois vers elles : historique, partie J, compléments du rang 1 de la ligne 13 ter, du rang 0 de la ligne 14, du point d'étape après la fusion de la PR #208, du point d'étape après la fusion de la PR #218 du point d'étape après la fusion de la PR #221 et du point d'étape après la fusion de la PR #232, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune ; texte du 16/11/2026 : historique, partie J, complément du point d'étape après la fusion de la PR #208.

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 15 bis | J3-f1b « calibration C7 de la fiche 8 » `claude/j3-f1b-calibration-c7` — **en cours, rang 10** (§ 1) | #234, #236, #163, #190, #215, #243 (`Closes`, P463) | P450 à P476, M37 ; ligne indicative de P416 redécoupée en 15 bis et 15 ter (P450) : F2 dépend de la calibration finale (#163 → #235) ; motifs de #190 mesurés sur T1 finale ; marge du job « Tests » (deux essais lourds séparés). **Condition de M34 : #163 avant la démonstration J4.** Ligne 15, fusionnée (PR #232) : § 7. |
| 15 ter | J3-f1c « attraction » `claude/j3-f1c-attraction` (P450) | #233, #180, #235 (F2), #237 | Module `scenarios/` et série du test zéro. #233 avant F2, visa du mainteneur sur son tableau (P453) ; #180 avant F2 (P296) ; #163 → #235 (attraction jugée à la calibration finale) ; #237 après la republication de T1 par #163, pour ne barrer qu'une fois ; précisions (i) à (iv) de F2 écrites avant l'essai (#235) ; coût de 10 graines × 720 pas à mesurer (P360, P391, P455). |
| 16 | J3-f2b « vitesses et arrivées » | S2 (à rédiger), #88, #111, #211, #214 (P356, P359) | Après J3-f1 (#116 → #111 ; #163 → horizon H de S2 ; réserve (a) du critère S1 (J3) partagée avec F2) ; ferme #114 (P361). Horizons de S2 jusqu'à 11 167 pas : forme dans la batterie à décider avant (P360, P455 : mesures longues dans `outils/`). |
| 17 | J3-g1 « chemin chaud » | #110, #159, #160, #161, #156, #220 (P385), #228, #229 (P418) | Forme du code sans changement de résultat (critère « identique au bit ») ; avant G1, qui mesure le coût final. Point 1 de #110 fait en correctif rapide (P455, PR #239). Huit éléments : à redécouper au point d'étape qui la précède. #228 avec #110 ; #229 : option (ii) (domaine 0 < ε < 1 refusé au chargement) à confirmer par `macro` avant J3-g1 (P418). #220 après la ligne 14 ter. La ligne 14 ter **n'a pas** retiré la « famille de #195 » de `classer_l_arret` (`tests/invariants/test_bornes_sous_chocs.py:119-139`) : les jugements de #87, #210 et #154 la lisent encore (l. 384, 916, 1446). Depuis M35, aucun arrêt de cette famille n'est observé (banc de #195 sans arrêt, `0642ee6`). Son maintien comme classe de garde, ou son retrait avec ses gabarits de publication, se décide au point d'étape qui précède J3-g1 (P419) ; le point 1 de #220 se fait sur le fichier tel qu'il est. |
| 18 | J3-g2 « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #192 (P316), #204 (après décision du mainteneur), #205, #206, #207 (P326), #216 (P366, P384) | Dix exécutions, premières références, passage de J3. **Redécoupage proposé** (P326, à confirmer au point d'étape qui la précède) : J3-g2a « suites du script » (#192, #204 à #207, #216) puis J3-g2b « budget, références, passage » (G1, références, #179, #177, #189). Motifs par issue : historique, partie J, complément du rang 9 de la ligne 14 ; § 3. Onze éléments : à redécouper au point d'étape qui la précède. |

**J4, ligne « refus typés hors du sentier »** (P316), indicative, découpée au point d'étape qui précède le J4 : #194 (familles de refus hors d'`ArretMoteur`, ADR 0016, II), #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418 : #226, `monnaie` pilote, `macro` consulté ; #227, `macro` pilote, option (i) contrôle dans `scenarios/` ou (ii) déclaration).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : S2 (J3-f2b, ligne 16, P356) ; G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2). F2 : créée le 01/12/2026, #235 (P451). S1 : créée le 30/11/2026, #231 (P417). N1 et N2 du rang 0 de J3-e1 : créées le 26/11/2026, #175 et #176 (P257). N1 du rang 1 de J3-e2 : créée le 27/11/2026, #194 (P297). N2 à N6 du rang 9 de J3-e2 : créées le 27/11/2026, #198 à #202 (§ 3).

## 3. Issues hors plan

*Relevé du 01/12/2026, point d'étape après la fusion de la PR #232 (rang 0 de la ligne 15 bis)* : **75 issues ouvertes** (`gh api` REST, issues ouvertes hors PR, 75 numéros, `architect`, 01/12/2026) : 71 au relevé du point d'étape du même jour (75 du 30/11/2026, moins #231, #131, #125, #116 et #147, fermées par la PR #232, et #225, fermée par la PR #230 ; plus #233 et #234), plus #235 à #238 (P451, P452). Relevés antérieurs : historique, partie J, compléments. La colonne « Branche prévue » n'est pas reportée sur GitHub.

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
| #81, #82 | Restitutions des blocs 8 et 9 | J4 | #81 : durée de i_CB < 0 sous déflation (commentaire du 30/11/2026, P386, corrigé le même jour) ; **republication sous RD et (L) faite** le 01/12/2026 (P457 : C219 (vi) à `0a80260`, π\* = 0 %, pas 4 à 22 et 34 à 289, 275 pas, minimum de i_CB −7,883 % au pas 14) ; plancher (P181) et profondeur : #223 (P398) ; #82 amendée (P178) ; commentaire de `jeu` du 30/11/2026 (P400) |
| #88, #111 | Fenêtre longue ; trajectoires C-HS | ligne 16 (P356) | #116 → #111 ; #88 reçoit « +141 pb et 0,42 % » de #171 (P267) |
| #108 | Identifiants Cn et Co | J5 | P46 (a) |
| #110 | Processeur de l'exécuteur en CI | J3-g1 (P60) ; point 1 (`lscpu` dans le job « Tests ») : correctif rapide, PR #239, sans `Closes` (P455) | marge du noyau seul (P57, rang 8 de la calibration : historique, partie G) ; avec #228 (P418) |
| #114 | Critère I1 | ligne 16, sans `Closes` d'ici là (P332, P361) | rouverte le 29/11/2026 ; lignes (s) vers S1, S2, F2 (P331 (b)) ; #131 fermée par la PR #232 (forme (L), P415) |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295) | option (a) de P82 maintenue, déplacée : n_a constante tant qu'aucun cadre n'est chargé par un scénario |
| #135 | `tab:phases` et levier de taux au J4 | J4 | recoupe #54, #56 |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* de la table | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4, avec le levier de taux (P303) ; crise au J6 (P215) | instruite au rang 1 de la calibration (P207) ; M28 non rouverte ; caisse : refus voulu (P216) |
| #148 | B_Bk, B_CB ≥ 0 sans contrôle sous rachat net | J4, instruction de `monnaie` avant (P178) | inactif au socle ; voie (ii) remesurée par la session le 27/11/2026, par appel direct de E10 et E11 : (B_CB ; B_Bk) = (7,5 ; −2,5) pour B = 5 (commentaire sur l'issue) ; lieu d'écriture : `sec:finances_publiques-conditions` (P311) |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #155 | Durée d'une partie | avant le J4 (P180) | décisions du mainteneur |
| #156 | Bloc 7 : lecture nette de D_H et D_F hors de la phase 6 | J3-g1 (P212) | P191 ; suite de #142, critère « identique au bit » |
| #159, #160, #161 | f(π\*_t) deux fois ; contrôles refaits par `etat_de_cloture` ; i_L·L/n_a et δK/n_a recalculés | J3-g1 (P212) | critère « identique au bit » ; #161 recoupe #144 point 2 et respecte C41 |
| #163 | C7 : a_π, a_I, λ_e sur un ratio de sacrifice sourcé (fiche 8, critère 23) | ligne 15 bis, rangs 3 et 4, `Closes` (P450, P454) ; rouverte dans la branche le 02/12/2026 (M37) | λ_e = 2,7 sous Ball (1994), verdict « tenu, non robuste à a_π ×2 et a_I ×2 » (P474) ; **condition de M34 : traitée avant la démonstration J4** ; visa du mainteneur a priori (P454) ; après #234 et #236 ; #163 → #235, #190, #237 et horizon H de S2 |
| #164 | δ et consommation de capital fixe ; dividendes dans la valeur ajoutée | hors branche (P214) | née de l'instruction de #92 |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de l'instruction de #130 |
| #177 | Concordance : balise d'un label dans le module de son radical | J3-g2 (rang 10) | `audit` ; question du mainteneur à trancher avant ; résultats identiques |
| #179 | CI : identité au bit de la sortie du script d'état stationnaire | J3-g2 (rang 10) | avec les références ; remesure manuelle d'ici là |
| #180 | Série du test zéro : B19 à S^CB = 0, bande B17 vide à L ≡ 0 | ligne 15 ter, avant F2 (P296, P450) | `monnaie` ; « sans objet » ou « x = 0 exactement » déclaré avant l'essai |
| #189 | Maquette : sortie dépendante des numéros de ligne du `.tex` | J3-g2, avec #179 (P300) | recoupe #179 |
| #190 | Motifs d'écartement des ménages non réexaminés à T1 | ligne 15 bis, rang 5, `Closes` (P450) | critère écrit par `macro` avant l'essai (P424), approuvé (P458) ; sans rouvrir M27 ; mesuré sur T1 finale |
| #192 | Constats mineurs de la revue finale de la PR #184 | J3-g2, avec #189 (P316) | sort de la ligne 13 ter (P312) ; avec #204 à #207 (P326) ; `outils/etat_stationnaire.py`, `outils/maquette_conjointe.py`, deux tests |
| #194 | Familles de refus hors d'`ArretMoteur` (N1) | J4 (P297), ligne « refus typés hors du sentier » (P316) | forme fixée par l'ADR 0016, II (P309) ; résultats identiques ; avec #197, #199, #201, #202, Q-a, #226 et #227 (P418) |
| #197 | Moteur : `registre.avancer` hors de `_appeler`, `ValueError` brute si P_t ≤ 0 | J4, ligne « refus typés hors du sentier » (P316) | audit du rang 3 de J3-e2 ; défaut au sens de l'ADR 0016, pt 11 ; recoupe #199, Q-a, #194 |
| #199 | T3 : `ValueError` brute de `math.log(ω*/ω)` à μ̃ = −ln(DBL_MAX) et μ̄ au-delà d'environ 1e15 (N3) | J4, ligne « refus typés hors du sentier » (P316) | recoupe #197, Q-a ; pistes : borner μ̄, ou T3 en logarithmes |
| #201 | Bloc prix : ξ non fini refusé sous « mu_tilde_suivant » ; docstring « Bornes » incomplète (N5) | J4, ligne « refus typés hors du sentier » (P316) | écrire ξ, puis μ̃, puis p respecte m2 |
| #202 | ADR 0016, point 10.4 : aucune division non gardée dans les chemins de vue et de noyau, hypothèse sans test (N6) | J4, ligne « refus typés hors du sentier » (P316) | `0.0 ** -a` serait aussi traduit en « division par zéro » |
| #204 | `Calculs.r_alpha` évalué hors du domaine déclaré 0 ≤ ζ ≤ 20 | instruction de `monnaie` (`macro` consulté), décision du mainteneur, puis J3-g2 (P326) | intervalle [2 ; 200] et ligne à ζ = 68 décidés par P273, sans mention de la borne P139 ; si refus : lignes publiées changées, visa |
| #205 | `superneutralite` : allocation non finie classée « non dépendante de ζ » (`dependantes_de_zeta`) | J3-g2, avec #206 (P326) | suite de #188 ; `monnaie`, circuit 3 ; sortie identique |
| #206 | `superneutralite` : `invariance` divise sans garde | J3-g2, avec #205 (P326) | ex-point (b) du rang 10 de la ligne 13 ter ; inatteignable (ν_H > 0 refusé au chargement) |
| #207 | Fiche de calibration : sondes par `calculer` à dater d'avant #185 | J3-g2 (P326) | ex-point (a) ; annotation datée par `monnaie` (l. 1206) et `macro` (l. 668, 701, 1895), versée par la session ; refus sur variante à remesurer ailleurs : à décider |
| #211 | E-8b : horizon en demi-vies, ē à définir (correction prospective) | ligne 16 (P359) | avec S2 et la question (c) de E-8a ; #211 → C46 |
| #214 | Délai de consommation sous φ = 1 « par l'investissement », contredit par E-7b | ligne 16 (P359) | documentaire ; mêmes passages que #111 ; `monnaie`, `macro` |
| #215 | Superneutralité : libellé du critère 13 (fiche 8) contre L2 ; seuil de C15 absent de `docs/blocs/menages.md` | ligne 15 bis, rangs 3 bis et 6, `Closes` (P450, P459) | instruction de `monnaie` avant le rang 4 (L2, correction prospective de la l. 3163, seuil d'I1-e5) ; avec #190 (fiche 8) ; V_H = D_H mesuré par un test ; `macro`, `monnaie` |
| #216 | Mots-clés de fermeture dans les messages de commit | J3-g2a, règle et script (P366, P384) | créée le 29/11/2026 (P363) ; d'ici là, vigilance et contrôle de sortie du brouillon du § 1 |
| #220 | Banc des bornes sous chocs : doublons d'aides de test, `ensemble_publie` « 1 à 1 », mineurs de la PR #218 | J3-g1 (P385) | créée le 30/11/2026 ; circuit 3, publications identiques à l'octet ; sort de la classe « famille de #195 » décidé au point d'étape qui précède J3-g1 (P419, § 2) |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017, S4, G3) | J5 ou J7, hors branche (P394) | création approuvée le 30/11/2026 ; `etat/` ; le contrat déclaré (G1, M35) tient d'ici là |
| #223 | Bloc 8 : taux directeur négatif profond et durable après un choc déflationniste ; plancher et anti-emballement (P181) | avant J4 (P398) | créée le 30/11/2026 (`monnaie`) ; P181 hors de #219 ; liens #81, #163, #167 ; commentaire du 01/12/2026 (P457) : sous-ajustement du niveau des prix sous (A), remarque J6 (réponse de r̂\* à π concave sous (L)) |
| #224 | Bloc 9 : priorité de caisse effective (achats rationnés, transferts protégés après une adjudication non couverte) | avant J6 (P399) | créée le 30/11/2026 (`jeu`) ; `macro` pilote ; restitution au J4 par #82 |
| #226 | Résolveur de l'état initial sous E8 RD : B > 0 supposé sans vérification, D2 < 0 rendu sans refus | instruction hors branche (`monnaie` pilote, `macro` consulté), puis J4, ligne « refus typés hors du sentier », avec #194 (P418) | créée le 30/11/2026 (`bug`) ; ne bloque pas S1 : B et M^G > 0 à la table de référence aux trois π̄ (sonde d'`architect`) ; D2 < 0 seulement pour \|i_CB\| > n_a Γ̄/ν_G ≈ 10,4 par an ; recoupe #223 |
| #227 | Identité cumulée jugée sur son incrément : un état initial à niveau e_0 non nul n'est plus arrêté | instruction hors branche (`macro` pilote, bloc 1 ; (i) contrôle dans `scenarios/` ou (ii) déclaration), puis J4, ligne « refus typés hors du sentier », avec #194 (P418) | créée le 30/11/2026 ; ne touche pas S1 (`outils/linearisation.py:114-116`) |
| #228 | Coût du noyau seul en CI après #200 et #195, republication ; cache de `_flux_des_postes` | J3-g1, avec #110 (P418) | créée le 30/11/2026 ; critère « identique au bit » |
| #229 | Tolérance du noyau : hypothèse ε < 1 du premier temps | J3-g1, avec #228 (P418) | créée le 30/11/2026 (`documentation`) ; option (ii) (domaine 0 < ε < 1 refusé au chargement) à confirmer par `macro` avant J3-g1 ; (i) et (ii) sans effet sur la trajectoire |
| #233 | Script d'état stationnaire : facteurs composés comme le moteur (P88) | ligne 15 ter, avant F2 (P453) | créée le 01/12/2026 (P443) ; état initial changé d'au plus un ulp hors de la référence : tableau avant / après, visa du mainteneur ; avant les références (J3-g2) |
| #241 | Cible d'inflation abaissée : effet réel permanent (ti, K, r̂\*) au socle | hors plan, à placer au prochain point d'étape | `needs-triage` ; lien #247 (ti) |
| #242 | Restitution de la règle de taux : décomposition de la prescription, taux réel rapporté à la cible, aide sur une cible abaissée remesurée sur le moteur | J4, à placer au prochain point d'étape | `needs-triage` ; restitution (`app-review`, `jeu`) |
| #243 | S1 (J3) : racine de E^CB quasi double avec le mode de r̂\* ; règle d'attribution et tolérance d'appariement de la maquette | ligne 15 bis, `Closes` (P463) | limite déclarée (`86d4d54`, `2d31271`, `a77ecca`) |
| #244 | Critère SR_Y^Ball : pic à la fin du plateau de l'inflation tendancielle (définition de Ball) | hors plan, à placer au prochain point d'étape | créée le 02/12/2026 (P467) ; correction prospective du point (c) du critère |
| #245 | BC3 : ancrage des anticipations sur la cible distinct du gain d'apprentissage | hors plan ; rouvrirait M32 sur fiche | créée le 02/12/2026 (P476) ; `monnaie` ; réserve de `jeu` sur la crédibilité comme capital (P470) |
| #246 | Coefficient d'Okun du modèle (k_O ≈ 1,08) : marges des heures et de la participation absentes | hors plan, à placer au prochain point d'étape | créée le 02/12/2026 (P476) ; `macro` ; reste de k_O de 0,059 |
| #247 | Investissement : ti tombe à 0 flottant quand l'inflation se désancre de π\* (S1, S2, S6) | hors plan, à placer au prochain point d'étape | créée le 02/12/2026 (P476) ; banc de #195 à θ_Tr = 0,4 en échec attendu (P475) ; arrêt au pas 572 à 10 % |
| #248 | C219 (v) : identité au bit de M36 rompue à π\* = 0 sous −5 %, i_CB < 0 au pas 14 (λ_e = 2,7) | hors plan, à placer au prochain point d'étape | créée le 02/12/2026 (P476) ; échec attendu ciblé (`dbc796f`) ; lien #223, #81 |
| #234 | Outils de S1 et maquette : cinq durcissements (`/code-review` de la PR #232) | ligne 15 bis, rang 1, `Closes` (P453) | créée le 01/12/2026 ; points 1, 4 et 5 requis par les critères 4 et 6 de #163 ; deux domaines : pas un correctif rapide |
| #235 | Critère F2 (J3), attraction : état initial perturbé, graines 1 à 10, jugé à la calibration finale | ligne 15 ter (P450) | créée le 01/12/2026 (P451) ; précisions (i) à (iv) écrites avant l'essai ; visa du mainteneur sur le verdict |
| #236 | Rattrapage du niveau des prix (C1 de #131) versé dans `outils/` avec un test de propriété | ligne 15 bis, rang 2, `Closes` (P450) | créée le 01/12/2026 (P451) ; pilote `monnaie` ; avant #163 |
| #237 | Fiches : valeurs de la maquette sous (A) ou d'avant T1 non barrées (8,76 → 8,48) | ligne 15 ter (P450) | créée le 01/12/2026 (P452) ; après #163 ; numéros de ligne à remesurer ; `macro`, `monnaie` pour BC2 |
| #238 | Fiches : lignes qui disent « maquette » sans la nommer (hors de la lecture (a) de #116) | hors plan : relecture intégrale avant le J4 (P452) | créée le 01/12/2026 sur décision du mainteneur, contre la recommandation d'`architect` ; ≈ 130 lignes ; `macro` |

**Points ouverts sans issue** :
- mutant équivalent B_Bk/Res dans B5, à rouvrir avec le corridor (J6, P116) ;
- réserves mineures de J3-d2 non corrigées : lectures de `TABLEAU_DES_PHASES` non reliées au `.tex` ; contrôle de priorité du critère 12 doublé par le noyau pour les erreurs qui créent un découvert ; coût du socle complet publié sans verdict jusqu'à G1 (J3-g2) ;
- divergences du texte de l'ADR 0013 relevées par l'ADR 0014 (n5.1, n1.5, n6.3, n1.4, n7.5 ; compte rendu du rang 9, PR #151), sans effet sur les règles : non traitées par l'annotation du 26/11/2026, limitée aux contrats de J3-e1 ; elles restent à porter dans une annotation de l'ADR 0014.
- exception au contrat F3 (« seules fonctions qui indexent le registre ») : `SerieDuTestZero` lit `registre_prix[0]` et `registre_prix[n_a − 1]` (`2c31301`) ; exception déclarée (P265 ; ADR 0014, annotation F3 du 26/11/2026) ; une seconde lectrice dans `observation/` rouvre la forme ;

**Dépendances** (01/12/2026, rang 0 de la ligne 15 bis ; versions du rang 0 de la ligne 15 et antérieures : historique, partie J, complément du point d'étape après la fusion de la PR #232 et antérieurs).
- **Levées** (réalisées par la PR #232 ou au point d'étape) : #131 (L) → #231 ; #125 (point 2) → #231 ; #116 → #231 ; #231 → #147 ; #231 → #163 ; #231 → F2 (P249) ; #116 → #111 ; #131 → S2 (P359) ; P426 → rang 9 ; P427 → C11 ; #131 → #81 (republication faite, P457) ; #131 ↔ #223 (fait versé sur #223, P457) ; P424 → #190 → rang 0 de la ligne 15 bis (critère écrit, P458).
- **Transformée** : demi-vies de #231 → horizon H de S2 devient **#163 → horizon H de S2** (H se déclare sur la calibration finale).
- **Ajoutées** : #234 → #163 ; #236 → #163 ; rang 3 bis (#215) → rang 4 (#163) (P459) ; #163 → #190 (motifs mesurés sur T1 finale) ; #163 → #237 ; #233 → #235 ; #233 → références (J3-g2) ; #235 ↔ S2 (réserve (a) du critère S1 (J3)) ; PR #239 (#110, point 1) → rang 0 bis → rang 4 (P455).
- **Maintenues** : #163 → démonstration J4 (M34) ; #163 → #235 ; #180 → #235 (P296) ; #215 ↔ #190 ; lignes (s) de I1 → S1, F2, S2 ; ligne J4 des refus typés (P316) ; #219 → #81 (P400) ; #81 ↔ #223 (P398) ; #82 ↔ #224 → J6 (P399) ; #226 ↔ #194 ; #227 ↔ #194 ; #226 ↔ #223 ; #228 → #110 ; #229 ↔ #228.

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

### Décisions P450 et suivantes (point d'étape après la fusion de la PR #232, rang 0 de la ligne 15 bis), 01/12/2026

Décisions du mainteneur du 01/12/2026, sur le point d'étape d'`architect` et le critère de `macro` (textes entiers : historique, partie J, complément du point d'étape après la fusion de la PR #232) :
- **P450** : redécoupage adopté : ligne 15 bis `claude/j3-f1b-calibration-c7` = #234, #236 (C1-outil), #163, #190, #215 ; ligne 15 ter `claude/j3-f1c-attraction` = #233, #180, #235 (F2), #237 ; option (α) (périmètre indicatif de P416) écartée ;
- **P451** : F2 et C1-outil créées par la session le 01/12/2026 : #235 et #236 ;
- **P452** : issue proposée 1 créée par la session le 01/12/2026, #237 (fiches non barrées, 8,76 → 8,48), placée en ligne 15 ter ; issue proposée 3 créée le même jour, **#238** (inventaire élargi « maquette »), **contre la recommandation d'`architect`**, sur décision du mainteneur, et placée hors plan (relecture intégrale avant le J4) ;
- **P453** : #234 en ligne 15 bis, rang 1, avec `Closes` ; #233 en ligne 15 ter, avant F2, avec visa du mainteneur sur son tableau avant / après ;
- **P454** : #163 approuvée telle que proposée : visa du mainteneur a priori ; précisions (i) à (v) au rang 3, approuvées avant l'essai ; la précision (ii) (grille ×2 hors du domaine) est proposée par `monnaie` ;
- **P455** : temps de CI : P360 et P391 maintenues ; job « Tests » mesuré à chaque rang qui ajoute des tests, rapport avant le commit si un rang ajoute plus de 30 s ; mesures longues (horizon H) dans `outils/`, avec leur commande ; job « Tests » non scindé (contrôle exigé par le ruleset) ; point 1 de #110 (`lscpu` dans `ci.yml`) en correctif rapide, fait par la session : PR #239 vers `main`, branche `claude/correctif-110-lscpu`, commit `repo:`, sans `Closes`, **en attente de fusion par le mainteneur** ; après la fusion, `main` est fusionnée dans la branche de travail (rang 0 bis, avant le rang 4) ;
- **P456** : double sens de « S1 », « S2 », « F2 » : un critère du J3 s'écrit « critère S1 (J3) » dans les issues et les PR ; entrée de `CONTEXT.md` ajoutée au rang 0 ; qualification dans la spécification par `docwriter` au passage de la ligne 15 bis ; identifiants S1 à S7 et F1 à F4 du bloc investissement non renommés (cités par `src/nations/blocs/investissement.py`) ;
- **P457** : approuvée et faite par la session le 01/12/2026 : commentaire sur #81, C219 (vi) remesuré à `0a80260` sous RD et (L), π\* = 0 % : pas 4 à 22 et 34 à 289 (275 pas), minimum de i_CB −7,883 % au pas 14 (https://github.com/Gerard-Garey/projet_macro/issues/81#issuecomment-7316827233) ; commentaire sur #223 : sous-ajustement du niveau des prix sous (A) et remarque J6 (https://github.com/Gerard-Garey/projet_macro/issues/223#issuecomment-7316827740) ; la republication sur #81 sous RD (P400) est faite ;
- **P458** : **critère de #190** (P424), écrit par `macro` avant l'essai et avant le rang 0, **approuvé**, avec trois choix : motif 1 jugé au **standard C26** (24 cartes, plus 12 R_c) ; motif 2 : h sur **[0 ; 1]** ; condition d'arrêt 5 (motif 1 « tombé » pour O2) **décidée à la mesure** (rapport, puis décision du mainteneur au rang 5). Mesure au rang 5, sur la table T1 finale, par `releve_motifs_m27()` (`coder` → `audit`, visa des valeurs par `macro`, adoption des textes par le mainteneur) ;
- **P459** : #215 : `monnaie` instruit **avant le rang 4** la lecture de L2 et le libellé du critère 13 (critère de `macro`, § 2, points 3 et 4 : correction prospective du 05/10/2026, spécification l. 3163, non appliquée par le script ; seuil d'I1-e5 ; critère V_H = D_H) ; le travail de #215 reste au rang 6. Rang nommé **3 bis** par `architect`, sans renumérotation : P453, P454 et P458 citent les rangs 1, 3 et 5, et le point d'étape les rangs 4 et 6.

**Critère de #190 (P458), écrit avant l'essai**, résumé ; le texte entier fait foi (historique, partie J, complément du point d'étape après la fusion de la PR #232) :
- **objet** : préciser à T1 deux motifs de M27 sans le rouvrir : motif 1, « π_s sur π_{t−1}, explosive à θ_H = 1 » ; motif 2, « variante h (frontière de stabilité, non calibration sourcée) » ; le motif (a) de P276 n'est pas rejugé ;
- **instrument** : `carte_menages` d'`outils/maquette_conjointe.py` (n_a = 12, `cout_unitaire`, ν_H de T1, vitesses = 1 et h = 1 hors grille) ; R, rayon spectral par tour hors de la racine nominale ; R_c, celui de la lecture (c) ; h_f, frontière en h ; ν_H,f, frontière en ν_H (an, revenu nominal) ;
- **motif 1** : lectures O1 (`hs_glissement_pas`) et O2 (`hs_glissement`) × θ_H ∈ {0,8 ; 1} × deux régimes × vitesses ∈ {0,5 ; 1 ; 2} ; « tenu » si R > 1 + δ pour O1 à θ_H = 1 et vitesses = 1 dans les deux régimes ; « à reformuler » si un point a R > 1 + δ (O1 ou O2) avec R_c < 1 − δ ; « tombé » si R < 1 − δ partout, pour O1 et O2 ; point à R_c ≥ 1 − δ exclu et signalé ;
- **motif 2** : lecture `a`, θ_H = 1, deux régimes ; h ∈ {0 ; 0,1 ; … ; 1} et ν_H ∈ [0,3 ; 2] au pas 0,17 ; « tenu » si une frontière unique h_f ∈ ]0 ; 1[ existe avec R > 1 + δ du côté h = 1 ; « à reformuler » s'il n'existe qu'une frontière ν_H,f ; « tombé » (partie « frontière ») sinon, motif réduit à « non calibration sourcée », déclaré par `macro` ;
- **seuils** : δ = 1e−6 sur R ; point fixe 1e−10 ; racine nominale 1e−8 ; bissection de 40 itérations ; R publié à 6 décimales, h_f et ν_H,f à 3 ; contrôles : résidu, racine nominale, deux exécutions identiques à l'octet, concordance avec `releve()` au point de T1 ;
- **suites** : correction prospective, ancien texte barré (modèle de P276) ; changer l'option (c), une option écartée ou C26 demande de rouvrir M27, hors du mandat de #190 ; conditions d'arrêt 1 à 7, dont la 5 décidée à la mesure ;
- **indépendance** : `carte_menages` ne lit ni a_π, ni a_I, ni λ_e ; insensible à #163 par construction ; empreinte des 16 paramètres lus comparée à `0a80260` ;
- **impact** : aucun résultat du moteur, d'`etat_stationnaire` ni des batteries ; lignes nouvelles de la maquette au tableau avant / après.

Faits consignés, sans numéro : CI de `main` verte à `0a80260` (4 contrôles ; job « Tests » de 15:18:09 à 15:31:36 UTC, 13 min 27 s) ; `/code-review` lancé à `bb265c3` (d'où #234), alors que la fiche de la ligne 15 le disait non lancé ; branche assignée de la session `ccr-3e886517-2mc5ws` supprimée en local, jamais poussée.

### Décisions P460 et suivantes (ligne 15 bis, rangs 4 à 10), 02/12/2026

Décisions du mainteneur du 02/12/2026 ; sources : passation du 02/12/2026 (PR #240, commentaire 7341418788, § 1), commentaire 7342692836 (réouverture de #163 et critères), décisions de séance de la session du même jour, citées par les messages de `2908d7f`, `a77ecca`, `f402ce7` et `dbc796f`.

*a. Décisions du § 1 de la passation :*
- **P460** : visa du premier tableau avant / après de #163 (commentaire 7329414078) : λ_e = 0,30 ; critère S1 (J3) « < 1 », l'ancien « non établi » restant publié ; marge « ≥ 2,9 » ; ratio de sacrifice « tenu ». **Remplacée prospectivement par M37 et P474** ; ses verdicts restent publiés ;
- **P461** : Q1 : λ_e « calé sur le **haut** de la fourchette » (et non « bas »), dans le code et la spécification ;
- **P462** : m1 : garde `voisines == ()` dans `forme_lineaire`, appliquée par la session dans le commit `code:` (précédent P410) ;
- **P463** : **#243 ajoutée au périmètre** de la ligne 15 bis (`Closes #243` dans le corps de la PR) ;
- **P464** : #190, condition d'arrêt 5 de P458 : **M27 maintenue** ; O2 écartée par un choix de conception déclaré (lecture de la seule cible, élasticité au glissement nulle à l'impact (C16), aucune lecture du registre en phase 2) ;
- **P465** : #190 : texte de `macro` pour les motifs de M27 **adopté tel quel** (commentaire 7338134795) ; le sha256 qui y était cité est erroné, la valeur publiée `6065a0e6…3abb` est la bonne ;
- **P466** : #190 : correction prospective du § 1.11 de P458 : `n_a` est publié « pour contrôle » et n'est pas lu par `carte_menages` ;
- **P467** : #163, TI₋₁ : λ_e = 0,30 gardé à cette date ; la spécification déclare que la lecture B (TI = 2) est la plus proche de Ball et retiendrait 0,28 ; **#244 créée** pour la correction prospective du point (c) du critère ;
- **P468** : #163 : libellés et code approuvés : « environ un quart », « environ deux cinquièmes », moyenne des chocs de D3, libellé de k_O corrigé (2,5 attribué à Ball, et non à Blinder).

*b. à i. Réouverture de #163 :*
- **P469** : P1, **lecture B** (instruite par `monnaie-approfondi`, certitude forte par recoupements : rapport exactement 4 entre w4306 et le chapitre de 1994 sur chaque épisode, dans les deux colonnes) : la fourchette de w4306 est à l'échelle d'un trimestre de production ; la source devient L. Ball (1994), « What Determines the Sacrifice Ratio? », dans N. G. Mankiw (dir.), *Monetary Policy*, tableau 5.3, p. 170, borne **2,92 %** d'une année, coefficient d'Okun de 2 (note 5) ; w4306 gardé en trace barrée. #163 est **rouvert dans la branche, par la décision M37** (§ 4, tableau) ;
- **P470** : **option (a)** : λ_e recalé seul ; λ_w·β = 0,36 gardé, **M34 inchangée** (avis : `monnaie` recommande (a) ; `macro` refuse (b) et toute option mixte, qui rouvriraient M34 sans source, accepte (a), sinon (d) ; `jeu` écarte (d), préfère (b) ou une option mixte, juge (a) la plus lisible, mais relève qu'elle supprime la crédibilité comme capital, demi-vie de π^e d'environ 3 mois, d'où #245). **Critères C1 à C6 approuvés tels quels**, écrits avant toute exécution (commentaire 7342692836 ; résumé au § 1, critère d'acceptation 4), avec l'hypothèse déclarée d'un ratio invariant à Δ ;
- **P471** : **T2** : correction prospective, **T2′** (SR_U(120) > 0 et SR_U(H) > 0 ; maximum du cumul et part payée à 120 tours publiés sans seuil) ; T2 non tenu au critère du 01/12/2026 (2,5729 < 2,6213), ancien verdict publié ; l'ancienne clause reste en échec attendu strict ;
- **P472** : **règle D5 révisée** (fenêtre de coalescence, « racine suivante »), puis complétée de la garde |Im z| ≤ s et d'une référence identifiée sans fenêtre ;
- **P473** : **R2** : en-tête aligné sur le code (R2 et charge nominale exigés à 2 %, publiés à 10 %) ;
- **P474** : **visa du tableau avant / après** de la réouverture (message de `2908d7f`) : λ_e = 2,7 par an ; SR_Y^Ball 2,9041 ≤ 2,92 ; verdict C7 « **tenu, non robuste à a_π ×2 et a_I ×2** » ; la colonne « explication » de t_c a été corrigée après le visa par la réserve R1 de `monnaie` (paire dominante complexe, demi-vie 233 tours, période 1 647, et non le mode D5), sans changement de valeur (`a77ecca`) ;
- **P475** : **invariants** : λ_e = 2,7 gardé ; le banc de #195 à θ_Tr = 0,4 aux trois π̄ (arrêt au pas 113, phase 5, bloc investissement, « ti » ; au pas 138 à λ_e = 0,30, hors fenêtre ; critère du noyau tenu, 4,483e−5) et C219 (v) à π\* = 0 sous −5 % aux tours 1 à 12 (i_CB = −2,1137e−5 au pas 14) sont **déclarés en échec attendu**, anciens verdicts publiés (`f402ce7`, ciblés par `dbc796f`) ;
- **P476** : issues créées par la session le 02/12/2026, sur accord du mainteneur : **#245** (ancrage de BC3), **#246** (Okun), **#247** (ti sous désancrage), **#248** (C219 (v)) ; placées hors plan (§ 3).

**Questions au mainteneur, non bloquantes** : Q-a : ligne J4 « refus typés » (P316) ; **E-8a, (c)** : `monnaie` tranche à la ligne 16, avec #211 ; #227, option (i) ou (ii), après l'instruction de `macro`. Questions de la branche tranchées : précisions (i) à (v) de #163 et lecture de #215 (01/12/2026, non numérotées, voir les points ouverts) ; condition d'arrêt 5 de P458 (P464) ; P1 (P469). PR #239 fusionnée sur `main` (`1272e75`, 01/12/2026) puis dans la branche (`851e7ff`).

**Points ouverts au 02/12/2026** (rang 10 de la ligne 15 bis ; version du 01/12/2026 : `git show 50d76c3:docs/feuille-de-route.md` ; versions antérieures : historique, partie J, complément du point d'étape après la fusion de la PR #232 et compléments précédents) :
- ligne 15 bis : § 1 ; rang 10 (cases, sortie du brouillon, fusion) ; job « Tests » à remesurer à la tête `f14a2cf` ;
- **décisions du mainteneur du 01/12/2026 non numérotées** (`revue requise`, à numéroter au point d'étape qui suit la fusion, ou à confirmer comme déjà couvertes) : passation du 01/12/2026 (commentaire 7326119734, § 2 : rang 1, #234, point 3 option (b), point 5 sans extension ; rang 2, #236, critère de `monnaie`, P242 étendue aux littéraux de l'outil, `docs:` minimal) et son complément (commentaire 7326465302 : arrêt du rang 4, (A) S1 non établi instruit par `macro` et `monnaie`, (B) dernière reprise `coder` → `audit` de #163) ; elles demandaient elles aussi « P460 et suivantes » ; P460 à P476 ne couvrent que le 02/12/2026, sur consigne de la session ;
- **ancienne clause de T2 en échec attendu** (P471) : sa marque ne renvoie qu'à #163, qui se ferme à la fusion ; renvoi à reporter sur une issue ouverte ou motif à reformuler (« correction prospective du 02/12/2026 ») ;
- **nits de `/code-review` non traités** : coalescence de D5 par absence de racine réelle ; exclusion de 0,604 de la maquette (`calibration.md`) qui ne tient que par coïncidence (φ\* à 10 % vaut 0,604 aux deux λ_e, `59edcc4`) ;
- spécification, l. 3646 : « le test marqué n'imprimant pas sa sortie » est devenue inexacte depuis `dbc796f` (C219 (v) paramétré, défaut ciblé au pas 14) ; à corriger au prochain passage de `docwriter` ;
- `test_valeurs_barrees` : la fiche 9 a été mise à jour (0,244 et 0,604 en vigueur, 0,270 et 0,615 barrées, `f402ce7`) ; #237 (ligne 15 ter) part de cet état ;
- issues proposées non créées (passation du 02/12/2026, § 5) : double sens de δ (amortissement et choc de C11) ; chiffres de V5 et V6 (T3 ↔ BC3) publiés à `8209838` non reproduits ; points mineurs du § 6 de la passation (« atteint à h = 1 », N-R1 et N-R2, double sens d'E1, ΔIN/PIB) ;
- #163 → #235, #237 et horizon H de S2 : à rejuger sur λ_e = 2,7 (demi-vies et t_c changés) ;
- **job « Tests »** : 13 min 27 s sur `main` à `0a80260`, marge ≈ 1 min 33 s sous 15 min (P360, P391, P455) ; variance de l'exécuteur, **#110** (J3-g1, point 1 par la PR #239) ;
- **pour #163 et S2** : racine réelle ≈ 0,9969 au-delà de a_I ×2, non monétaire (précision (v)) ; demi-vies jusqu'à 590 tours : horizon H, déclaré après #163 ; frontière de la marge (a_π ≈ 1,39, inversion dès le facteur 2,02) : `jeu` au rang 3 ;
- **grandeur sensible à la plateforme** : contrôle du registre à ×1,09 (κ = 1,2e3) ; une bascule sur le poste Windows serait un signal à instruire, pas un défaut (ADR 0003) ;
- pour `jeu` (J4) : sous (L), le niveau des prix dépasse le sentier de la cible vers 30 à 40 ans, puis oscille, période ≈ 124 ans (mesure hors test) ; visible si l'écart au sentier est affiché (P439) ;
- branche distante `ccr-e5be5328-tvkv0d` (`caa6cce`) : **existe toujours, à supprimer par le mainteneur** (P389, P425) ;
- hors branche : #226 (`monnaie`) et #227 (`macro`) avant le J4 (P418) ; #229, option à confirmer par `macro` avant J3-g1 ; S2 à rédiger au point d'étape qui précède la ligne 16 ; #238 à la relecture intégrale avant le J4 (P452) ;
- condition de M34 : **#163 traitée avant la démonstration J4** : remplie à la fusion de la ligne 15 bis (λ_e = 2,7, P474) ;
- référence de la borne de sommation : chantier (P413) ; priorité de caisse de G avant Tr : restituée au J4 (#82), ordre à instruire avant J6 (#224, P399) ;
- seuils et horizons des lignes (s) de I1 (P331 (b)) ; #114 ouverte jusqu'à la ligne 16 (P361) ;
- identité au bit des sorties du script et de la maquette (#179, #189, J3-g2) ; #110, #220, #228, #229 (J3-g1) ; catégorie « placement raté » de C1 (J6) ;
- 19 erreurs ruff de `tests/invariants/test_socle_complet.py`, antérieures à la ligne 14 (ruff hors de la CI) ;
- déjà ouverts : P181 (instruite par #223, P398), #155, #11, #14 ; J3-g1 et J3-g2 à redécouper au point d'étape qui précède chacune (P326, P366, P385) ;
- en attente du mainteneur : questions ci-dessus.

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; critère S1 (J3) tenu sur le moteur (ligne 15, PR #232, `0a80260`, P446) ; restent S2, F2 (#235), G1, H1 et les lignes (s) de I1 (lignes 15 bis à 18) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau et renvois vers elles : historique, partie J, compléments du rang 1 de la ligne 13 ter, du rang 0 et du rang 9 de la ligne 14, du point d'étape après la fusion de la PR #208, du point d'étape après la fusion de la PR #218, des rangs 3 et 4 de la ligne 14 ter (PR #208 et #217) du point d'étape après la fusion de la PR #221 (PR #218) et du point d'étape après la fusion de la PR #232 (PR #221), et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-f1a-linearisation` | #232 | J3 (ligne 15, J3-f1a « linéarisation sur le moteur ») | **01/12/2026, 15:18:00 UTC, commit de fusion `0a80260`** (parents `6c56ca8`, `bb265c3`) | Fermées : #231, #131, #125, #116, #147, et elles seules (de 15:18:02 à 15:18:10 UTC). 32 commits hors fusion (7 `code:`, 8 `tests:`, 17 `docs:`), plus la fusion de `main` `ecdbc53` (rang 0 bis, PR #230, #225). Critère S1 (J3) tenu sur le moteur (P446) ; P415 à P449. Fable : 0 sur 3. CI verte à `bb265c3` (job « Tests » 13 min 33 s, 14:39:54 → 14:53:27 UTC) et sur `main` à `0a80260` (4 contrôles ; « Tests » 13 min 27 s, 15:18:09 → 15:31:36 UTC). Rangs, verdicts et mesures : historique, partie J, complément du rang 11 de la ligne 15 ; fiche à la fusion : complément du point d'étape après la fusion de la PR #232. Issues nées : #233 (P443), #234 (`/code-review` lancé à `bb265c3`). |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Lignes antérieures au 13/11/2026 : historique, partie A, § 8 ; ligne du 13/11/2026 : partie B, § 8 ; lignes du 14/11/2026 et du 15/11/2026 (rang 0 de J3-d2) : partie E, § 8 ; lignes du 30/11/2026 et compteur de la ligne 15 : partie J, complément du point d'étape après la fusion de la PR #232.

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 01/12/2026 | Point d'étape après la fusion de la PR #232 et plan de la ligne 15 bis / `architect-approfondi` / Opus, effort `high` / seuil du § 4.3 non atteint (une seule branche redécoupée, insérée avant la ligne 16) ; issue sensible (#163 : contrat partagé, verdicts republiés) ; changement de résultat (#163 ; #233 d'un ulp) / `revue requise`, décisions P450 à P457 du 01/12/2026 (#238 créée contre la recommandation, P452) / Fable 0. |
| 01/12/2026 | #190, critère écrit avant l'essai et avant le rang 0 de la ligne 15 bis (P424) / `macro-approfondi` (critère avant l'essai : jugement, `routage.md` § 3) / Opus, effort `high` / deux lectures d'une source (motif 2 de M27 et `sec:ecartees` ; liste L2 selon #215, le script et la l. 3163), frontière avec `monnaie` (critère 13) / `revue requise`, critère approuvé avec trois choix (P458) ; instruction de #215 par `monnaie` au rang 3 bis (P459) / Fable 0. |

Compteur Fable de la ligne 15 bis : 0 sur 3.

# Feuille de route

Tenue par `architect`, après chaque série de PR fusionnées. Chaque mise à jour est datée et cite le SHA de `main` et de la branche de travail. **Tête condensée** (#119, P76) : périmètre courant, jalons, décisions en vigueur et points ouverts ; le reste est dans `docs/feuille-de-route-historique.md` (parties A à J et leurs compléments, sans rien supprimé ni réécrit), dont la « Lecture des renvois » dit où lire chaque renvoi absent de la tête.

**Dernière mise à jour** : 01/12/2026, rang 11 de la ligne 15 (`architect`) — `main` = `6c56ca8` (fusion de la PR #230, correctif rapide #225) ; branche `claude/j3-f1a-linearisation` à `3843bb9` avant le commit de la présente consignation, PR brouillon #232, **rangs 0 à 10 faits, S1 tenu sur le moteur** (§ 1) ; décisions P442 à P449 et lectures de la session (§ 4) ; index de P392 à P441, questions et points ouverts de la version précédente sortis (§ 4) ; passation des rangs 4 à 10 et lignes remplacées : historique, partie J, complément du rang 11 de la ligne 15. Mises à jour antérieures : même lieu, puis complément du rang 3 (tests) et du rang 9 partiel de la ligne 15 et compléments précédents, partie I et ses compléments, parties H à A et `git log -- docs/feuille-de-route.md`.

## 1. Branche de travail en cours

**Ligne 15, J3-f1a « linéarisation sur le moteur »** — `claude/j3-f1a-linearisation`, créée le 30/11/2026 par la session depuis `main` = `382096d` (fusion de la PR #221) ; **PR brouillon #232**. Plan : P415 à P427 ; critères du rang 1 : P428 à P431 ; rangs 0 bis à 3 : P432 à P441 ; rangs 4 à 10 : P442 à P449 (§ 4). Textes entiers et pièces : historique, partie J, compléments du point d'étape après la fusion de la PR #221, du rang 1, des rangs 0 bis à 3, du rang 3 (tests) et du rang 9 partiel, et du rang 11 de la ligne 15. Fiche de la ligne 14 ter à sa fusion : même lieu. Ligne 15 bis : § 2. Visas accordés a priori sous P441 : **validés a posteriori, sans réserve (P442)**. **Tête `3843bb9`** (avant la présente consignation) ; **CI verte à `3843bb9`** (4 contrôles ; job « Tests » 13 min 39 s, de 13:21:06 à 13:34:45). **Reste** : cases de la PR, sortie du brouillon sur accord du mainteneur, fusion en commit de fusion par le mainteneur.

**Périmètre (P416)**, un `Closes` par ligne dans le corps de la PR : #231 (S1) ; #131 (points 1 et 3, forme (L), P415 ; point 2 fait à la ligne 14) ; #125 (point 2, seul restant) ; #116 ; #147. Rien d'autre.

| Rang | Issue | Travail | Agent, fiche | Circuit | Effet attendu ; état |
|---|---|---|---|---|---|
| 0 | — | Consignation : fiche, P415 à P427, bascule de la tête ; #231 créée (P417) ; PR brouillon | `architect` ; session | — | aucun ; fait : présente consignation |
| 0 bis | #225 | Fusion de `main` dans la branche après celle de la PR #230 (`e7a97c0`, P420) | session | — | aucun ; **fait** : `ecdbc53` (`main` = `6c56ca8`, PR #230 fusionnée, #225 fermée) |
| 1 | #231, #147 | **Critères précisés avant l'essai** : S1 (P428, P429), #147 (P430) ; règle d'unités relue par `monnaie` (P431) ; avis entiers : historique, partie J, complément du rang 1 de la ligne 15 | `macro-approfondi` (pilote) ; `monnaie` (routine, P426) | approbation du mainteneur avant l'essai (30/11/2026) | aucun ; **fait** : consignation : commit `docs:` « rang 1 de la ligne 15 consigné » |
| 2 | #131 | **BC2 sous (L)** (P415) : `log1p` dans `blocs/banque_centrale.py`, a_I inchangé ; maquette, script et contre-épreuve alignés ; P432 à P436, P439 | `coder` → `audit` → `monnaie` ; `jeu` ; `macro` (P426) | 2 ; **visa du mainteneur** (P434, validé P442) | trajectoires sous chocs changées au premier ordre ; SHA-256 de l'état stationnaire et verdict du test zéro (128 « tenu ») inchangés ; tableau : message de `c80306f` ; **fait** : `c80306f` (exception à P423), `003b594` (P433), `6cd7b45` ; `monnaie` : conforme avec réserves |
| 3 | #125 (pt 2) | `facteur_de_tendance` composé comme le moteur ; test de propriété Q-b sur κ **et σ** (P422, Q3) | `coder` → `audit` ; `macro` | 3 | aucun (outil) : 1 ulp de Γ̄ à π̄ = 10 %, visé par `macro` (Q1) ; **fait** : `74a8083`, `1cac228` |
| 4 | #116 | Relevé des annotations des fiches dans `outils/maquette_conjointe.py`, lecture (a) avec `LIGNES_SANS_NOM` ; item C62 (b) ajouté (extension du rang) ; résidu des 119 cartes partielles contrôlé, code 2 ; constantes périmées (P444) | `coder` → `audit` → `macro` | 3 | aucun : 148 → 176 chiffres relevés, 8,76 en écart connu (levé au rang 9) ; **fait** : `67aee8b`, `5c1509f` (exception à P423) |
| 5 | #231 | Outil `outils/linearisation.py` (P428, P445) : 36 coordonnées réduites, registre de 13 niveaux, 8 lignes structurelles sorties, dérivées d'ordre 2 par régime, un seul coude (σ₂/σ₁ ≤ 1e−7), racines déclarées | `coder` → `audit` | 3 | aucun (aucun fichier de `src/`) ; **fait** : `58b4114` (exception à P423), `25741c6` |
| 6 | #231 | **Essai** sur la grille G (29 et 31 branches × 3 π̄, pire des deux régimes) ; marge conjointe sur [1 ; 2,9] et domaine contrôlé dans `parametres_socle` (P447, P448) | `coder` → `audit` → `macro` (+ `monnaie`) | 1 ; **visa du mainteneur** (P421) **accordé** (P446) | **S1 tenu sur le moteur**, réserves (a) à (c) (P446, P449) ; ρ_c de référence 0,99770 / 0,99749 / 0,99755 (demi-vies 301 / 276 / 283 tours) ; pire branche (vitesses ×0,5) jusqu'à 0,99882480, marge 1,2e−3, demi-vie ≤ 590 tours ; concordance avec la maquette ≤ 9,2e−10 ; marge conjointe ×2,7830718 ; **fait** : `23172a1`, `3549ac2` (exception à P423), `f7e88b8`, `cd65475` |
| 7 | #147 | Définition de P430 : E publié ; marques « hors régime linéaire » et « régime linéaire non établi » (lecture de la session, § 4) | `coder` → `audit` → `macro` | 1 | publication de C62 : E = 3,7e−5 à 2 % et 1,4e−5 à 10 %, aucune marque ; **fait** : `e2f24bd` |
| 8 | — | Mesures « après » : job « Tests » ; coût du noyau seul | session | — | `log1p` sans coût mesurable (noyau seul, local : 0,3826 à 0,3885 ms par pas, contre 0,3853 à 0,3878 à `ecdbc53`) ; coût C en CI bimodal, mode haut antérieur à la branche (#110) ; job « Tests » de 6 min 58 s à 13 min 39 s (`3843bb9`), marge ≈ 1 min 21 s sous 15 min, variance de l'exécuteur (#110) ; **fait** |
| 9 | toutes | `docwriter`, deux passages (P437) : partiel (#131, #125), puis second (#116 : aucune modification, motif validé par `macro` ; #231 ; #147) ; #131 : 8,76 barré, 8,48 publié | `docwriter` ; `monnaie` valide #131 ; `macro` valide #125, S1, #116, #147 | règle 9, exception P437 | aucun résultat ; **fait et validé** : partiel `c948e0f`, `934d35e`, `8ed2e24`, `3329587` (#131), `9cfc1da`, `1259a63` (#125) ; second `ad22e8a` (P242), `9ba51fa`, `0253304` (#131, #116), `986e731`, `3843bb9` (#231), `24c8582` (#147) |
| 10 | toutes | Revue finale complète (règle 10) sur `git diff main...HEAD` | `audit` (`/code-review` non lancé : PR) | — | **fait** à `24c8582` : conforme avec réserves, aucun constat bloquant ni majeur ; mineur 1 appliqué par la session, mineur 2 par `docwriter` (`3843bb9`), mineur 3 : issue proposée (§ 4) |
| 11 | — | Consignation ; cases de la PR, sortie du brouillon, fusion | `architect` ; session ; mainteneur | — | consignation : présent commit ; CI verte à `3843bb9` ; **reste** : cases, sortie du brouillon sur accord du mainteneur, fusion |

**Ordre des commits qui changent un résultat** : #131 (L) seul, au rang 2, **avant** toute mesure de S1, mesurée une seule fois sur la forme finale de BC2 (P415). Les rangs 3 à 7 ne changent aucune trajectoire ; #125 et #116 précèdent l'essai de S1, qui lit leur facteur et leur résidu. **Forme des commits (P423)** : `code:` et `tests:` séparés, exception déclarée dans le message si la séparation fait échouer une batterie au commit intermédiaire (modèle de P242) ; cas attendu au rang 2 (10 échecs de la suite d'invariants sous (L) sans les tests réécrits, mesure de `monnaie`).

**Critères d'acceptation** (écrits avant l'essai) :
1. **Commun** : aucun fichier de `src/` ne change, sauf `blocs/banque_centrale.py` au rang 2 ; hors du rang 2, empreintes des bancs (`outils/empreintes_des_bancs.py --comparer`), SHA-256 de la sortie d'`outils/etat_stationnaire.py`, verdict du test zéro et état stationnaire identiques ; contrôle `grep` de P366 vide ; job « Tests » sous 15 min.
2. **S1 (#231)** : critères du rang 1 approuvés avant l'essai (P428, P429) ; valeur propre connue retrouvée à 1e−8, y compris sur un cas à registre ; résidu du point fixe sous le seuil publié en chaque point de la grille ; valeurs propres stables au pas (1e−5 et 1e−7 contre 1e−6) à un seuil déclaré ; concordance moteur–maquette au seuil déclaré, branche de référence, trois π̄ ; verdict « < 1 » ou « non tenu » publié sur 29 et 31 branches, avec demi-vies en tours.
3. **#131 (L)** : état stationnaire et verdict du test zéro inchangés ; SHA-256 de la sortie d'`outils/etat_stationnaire.py` comparé (inchangé attendu ; tout écart est une ligne du tableau) ; trajectoires sans choc égales à l'arrondi, sous un seuil déclaré par `monnaie` avant l'essai ; point 2 de #131 republié (\|ln(P/P_c)\| ≤ 9,6e−14 le 28/11/2026, à remesurer) ; propriété C11 (P427) : après un choc sur r̂\*_0, ln(P/P_c) d'arrivée = −δ/a_I aux trois λ_e ; tableau avant / après, chaque ligne expliquée : rayons et grille de la maquette, sa ligne 706, maximum d'A2 (6,7e−13 → 7,3e−13), valeurs (A) de #131 point 2, C219 (vi), empreintes des bancs, tests du rang 2.
4. **#125 (pt 2)** : égalité au bit avec le facteur du moteur à g_N = 0,005 ; test de propriété κ = DBL_MIN.
5. **#116 et #147** : critères des issues ; pour #147, définition de P430 (E ≤ 1e−3, marque « hors régime linéaire » au-delà) ; harmonisation « 63 tours » abandonnée.

**Conditions d'arrêt** : rayon ≥ 1 à T1 sur la branche de référence (rapport, décision du mainteneur) ; racine voisine de 1 non attribuable (continuum : rapport sans verdict, exigences § 2.7) ; discordance moteur–maquette au-delà du seuil (arrêt, issue) ; point fixe non atteint ; ligne structurelle non tenue à une branche, ou rayon dans la bande \|ρ_c − 1\| ≤ 1e−6 (P428 : arrêt ou rapport) ; changement nécessaire dans `src/` hors du rang 2 ; sous #131 (L) : état stationnaire ou verdict du test zéro changé, écart sans choc au-delà du seuil, ligne du tableau inexpliquée, critère du banc #153 à déplacer ; désaccord entre `macro` et `monnaie` (P426 compris) ; seconde reprise `coder` → `audit` sur une issue ; job « Tests » au-delà de 15 min à deux mesures (P360, P391) ; Fable au-delà de 3 ; précision du rang 1 qui change le critère S1 au-delà d'une précision (seuil du § 4.3 de `routage.md` : Fable proposé au mainteneur).

**Sortie du brouillon** : rang 0 bis fait ; contrôles de la PR cochés ; CI verte à la tête ; `git log --format=%B main..HEAD | grep -iE '(close[sd]?|fix(e[sd])?|resolve[sd]?):? +#[0-9]+'` ne rend rien (P366) ; fusion par le mainteneur en commit de fusion ; puis vérifier que #231, #131, #125, #116 et #147 sont fermées, et elles seules.

**Vigilance** : `git stash` interdit ; clone superficiel : `git log -S` peut désigner une fausse racine ; **aucun mot-clé de fermeture dans un message de commit, pas même nié** (#216, P366) ; #163 (condition de M34) : ligne 15 bis.

**Escalades** : Fable 0 sur 3 ; rangs 0 à 3 et rang 9 partiel : historique, partie J, complément du rang 11 de la ligne 15, § 2 ; rangs 4 à 10 (passation du 01/12/2026, § 8, même lieu, § 1) : une reprise de `coder` aux rangs 4 (plus une relance ciblée, 8,76), 5 et 6, aucune au rang 7 ; audits légers à chaque rang, un « non conforme » au rang 4 (écart masqué) et au rang 5 (seuils non figés), corrigés ; revue finale complète conforme avec réserves ; mineurs appliqués par la session (précédent P410) ; `macro` et `monnaie` en routine ; `docwriter` : un passage, cinq missions ; aucune condition d'arrêt atteinte ; détail : PR #232 ; hors branche : § 8.

## 2. Branches suivantes

Les branches fusionnées sont au § 7 ; lignes antérieures du présent tableau et renvois vers elles : historique, partie J, compléments du rang 1 de la ligne 13 ter, du rang 0 de la ligne 14, du point d'étape après la fusion de la PR #208, du point d'étape après la fusion de la PR #218 et du point d'étape après la fusion de la PR #221, et « Lecture des renvois ».

**Découpage de J3-e à J3-g** (P61, P177, P212) : lignes indicatives jusqu'au point d'étape qui précède chacune ; texte du 16/11/2026 : historique, partie J, complément du point d'étape après la fusion de la PR #208.

| Ordre | Branche | Issues | Motif du regroupement et état |
|---|---|---|---|
| 15 | J3-f1a « linéarisation sur le moteur » `claude/j3-f1a-linearisation` — **rangs 0 à 10 faits, S1 tenu sur le moteur (P446)** ; CI verte à `3843bb9` ; sortie du brouillon et fusion en attente (PR brouillon #232 ; § 1) | #231 (S1), #131 (forme (L), P415), #125 (point 2), #116, #147 (`Closes`) | P415 à P449 ; découpage (a) de J3-f1 (P416) ; #131 au rang 2, avant S1 (P415). Ligne 14 ter, fusionnée (PR #221) : § 7. |
| 15 bis | J3-f1b « fiche 8 et attraction » (indicative) | #163, F2 (à rédiger), #180, #190, #215 | P416 ; confirmée au point d'étape après la fusion de la ligne 15. C7 sur le socle linéarisé (#163) ; **condition de M34 : #163 avant la démonstration J4** ; #163 → F2 (attraction jugée à la calibration finale) ; #180 avant F2 (P296) ; #190 : motifs précisés à T1 sans rouvrir M27, critère de `macro` écrit avant l'essai, avant le rang 0 (P424) ; #215 avec #190 (fiche 8). |
| 16 | J3-f2b « vitesses et arrivées » | S2 (à rédiger), #88, #111, #211, #214 (P356, P359) | Après J3-f1 (#116 → #111 ; demi-vies de S1 → horizon H de S2) ; ferme #114 (P361). Horizons de S2 jusqu'à 11 167 pas : forme dans la batterie à décider avant (P360). |
| 17 | J3-g1 « chemin chaud » | #110, #159, #160, #161, #156, #220 (P385), #228, #229 (P418) | Forme du code sans changement de résultat (critère « identique au bit ») ; avant G1, qui mesure le coût final. Huit éléments : à redécouper au point d'étape qui la précède. #228 avec #110 ; #229 : option (ii) (domaine 0 < ε < 1 refusé au chargement) à confirmer par `macro` avant J3-g1 (P418). #220 après la ligne 14 ter. La ligne 14 ter **n'a pas** retiré la « famille de #195 » de `classer_l_arret` (`tests/invariants/test_bornes_sous_chocs.py:119-139`) : les jugements de #87, #210 et #154 la lisent encore (l. 384, 916, 1446). Depuis M35, aucun arrêt de cette famille n'est observé (banc de #195 sans arrêt, `0642ee6`). Son maintien comme classe de garde, ou son retrait avec ses gabarits de publication, se décide au point d'étape qui précède J3-g1 (P419) ; le point 1 de #220 se fait sur le fichier tel qu'il est. |
| 18 | J3-g2 « budget, références, passage » | G1 (à rédiger), références et `outils/regenerer_references.py` (à rédiger), #179, #177, #189 (P300), #192 (P316), #204 (après décision du mainteneur), #205, #206, #207 (P326), #216 (P366, P384) | Dix exécutions, premières références, passage de J3. **Redécoupage proposé** (P326, à confirmer au point d'étape qui la précède) : J3-g2a « suites du script » (#192, #204 à #207, #216) puis J3-g2b « budget, références, passage » (G1, références, #179, #177, #189). Motifs par issue : historique, partie J, complément du rang 9 de la ligne 14 ; § 3. Onze éléments : à redécouper au point d'étape qui la précède. |

**J4, ligne « refus typés hors du sentier »** (P316), indicative, découpée au point d'étape qui précède le J4 : #194 (familles de refus hors d'`ArretMoteur`, ADR 0016, II), #197, #199, #201, #202 et Q-a ; #226 et #227 après leur instruction hors branche (P418 : #226, `monnaie` pilote, `macro` consulté ; #227, `macro` pilote, option (i) contrôle dans `scenarios/` ou (ii) déclaration).

Ordre des modules de J3-b à J3-d (P41 (a), P111) : historique, partie E, complément du rang 8 de J3-d2.

Issues à rédiger plus tard (`architect`, au point d'étape qui précède chaque branche, approuvées par le mainteneur) : F2 (ligne 15 bis, critère de `tab:criteres-j3`) ; S2 (J3-f2b, ligne 16, P356) ; G1, budget du socle complet, et références avec `outils/regenerer_references.py` (J3-g2). S1 : créée le 30/11/2026, #231 (P417). N1 et N2 du rang 0 de J3-e1 : créées le 26/11/2026, #175 et #176 (P257). N1 du rang 1 de J3-e2 : créée le 27/11/2026, #194 (P297). N2 à N6 du rang 9 de J3-e2 : créées le 27/11/2026, #198 à #202 (§ 3).

## 3. Issues hors plan

*Relevé du 30/11/2026, point d'étape après la fusion de la PR #221 (rang 0 de la ligne 15)* : **75 issues ouvertes** (`gh api` REST, issues ouvertes hors PR, 75 numéros, `architect`) : 74 au relevé du rang 4 de la ligne 14 ter, moins #154, #195, #200 et #219 (fermées par la PR #221), plus #226 à #229 (créées le 30/11/2026) et #231 (P417). Relevés antérieurs : historique, partie J, compléments. La colonne « Branche prévue » n'est pas reportée sur GitHub.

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
| #81, #82 | Restitutions des blocs 8 et 9 | J4 | #81 : durée de i_CB < 0 sous déflation (commentaire du 30/11/2026, P386, corrigé le même jour) ; republication sous RD (P400) non documentée comme faite, à faire après le rang 2 de la ligne 15 (C219 (vi) change sous (L)) ; plancher (P181) et profondeur : #223 (P398) ; #82 amendée (P178) ; commentaire de `jeu` du 30/11/2026 (P400) |
| #88, #111 | Fenêtre longue ; trajectoires C-HS | ligne 16 (P356) | #116 → #111 ; #88 reçoit « +141 pb et 0,42 % » de #171 (P267) |
| #108 | Identifiants Cn et Co | J5 | P46 (a) |
| #110 | Processeur de l'exécuteur en CI | J3-g1 (P60) | marge du noyau seul (P57, rang 8 de la calibration : historique, partie G) ; avec #228 (P418) |
| #114, #131 | Critère I1 ; BC2 en log | #114 : ligne 16, sans `Closes` d'ici là (P332, P361) ; #131, points 1 et 3 : ligne 15, rang 2, forme (L), `Closes` (P415) | #114 rouverte le 29/11/2026 (§ 3, relevé) ; lignes (s) vers S1, S2, F2 (P331 (b)) ; #131 : avis de `monnaie` du 30/11/2026, hors branche (§ 8 ; texte : historique, partie J, complément du point d'étape après la fusion de la PR #221) ; (L') écartée ; règle d'unités (P426) ; a_I coefficient de niveau (P427) |
| #116, #147 | Maquette conjointe ; C62 en régime linéaire | ligne 15, rangs 4 et 7, `Closes` | #147 reçoit l'harmonisation « 63 tours » (P178) ; écart d'homogénéité défini au rang 1 |
| #120 | `Cadre` à n_a ≠ 12 | J4 (P295) | option (a) de P82 maintenue, déplacée : n_a constante tant qu'aucun cadre n'est chargé par un scénario |
| #125 | Facteur de croissance par pas, formes et domaines du script | points 3 à 5 : faits en J3-e1 ; point 6 : **fait en J3-e2** (`74e1213`, `b9f66cd` ; P306), sans `Closes`, commentaire posté le 27/11/2026 (symptôme non observable depuis `d69a70e`) ; point 2 : ligne 15, rang 3, `Closes` | point 1 réalisé en J3-c (P88) ; Q-b et Q-c : option (a) (P422) |
| #135 | `tab:phases` et levier de taux au J4 | J4 | recoupe #54, #56 |
| #141, #145 | Restitution du refus de crédit ; coefficient de richesse sur π\* de la table | J4 (P152) | #141 avec #70 ; #145 avec #54 |
| #143 | S6 : ti = 0 au-delà d'une frontière | (1′) de P215 au J4, avec le levier de taux (P303) ; crise au J6 (P215) | instruite au rang 1 de la calibration (P207) ; M28 non rouverte ; caisse : refus voulu (P216) |
| #148 | B_Bk, B_CB ≥ 0 sans contrôle sous rachat net | J4, instruction de `monnaie` avant (P178) | inactif au socle ; voie (ii) remesurée par la session le 27/11/2026, par appel direct de E10 et E11 : (B_CB ; B_Bk) = (7,5 ; −2,5) pour B = 5 (commentaire sur l'issue) ; lieu d'écriture : `sec:finances_publiques-conditions` (P311) |
| #152 | E5 par colonne des entreprises | J5 (P172) | point 3 de #150 |
| #155 | Durée d'une partie | avant le J4 (P180) | décisions du mainteneur |
| #156 | Bloc 7 : lecture nette de D_H et D_F hors de la phase 6 | J3-g1 (P212) | P191 ; suite de #142, critère « identique au bit » |
| #159, #160, #161 | f(π\*_t) deux fois ; contrôles refaits par `etat_de_cloture` ; i_L·L/n_a et δK/n_a recalculés | J3-g1 (P212) | critère « identique au bit » ; #161 recoupe #144 point 2 et respecte C41 |
| #163 | C7 : a_π, a_I, λ_e sur un ratio de sacrifice sourcé (fiche 8, critère 23) | ligne 15 bis (P204, P416) | **condition de M34 : traitée avant la démonstration J4** ; après S1 (#231) ; #163 → F2 |
| #164 | δ et consommation de capital fixe ; dividendes dans la valeur ajoutée | hors branche (P214) | née de l'instruction de #92 |
| #165 | Indicateur d'investissement au tour | J4 (P221) | avis de `jeu` sur ζ = 8 |
| #167 | Bêta des dépôts (limite de B2) | J4 ou J6 (P227) | née de l'instruction de #130 |
| #177 | Concordance : balise d'un label dans le module de son radical | J3-g2 (rang 10) | `audit` ; question du mainteneur à trancher avant ; résultats identiques |
| #179 | CI : identité au bit de la sortie du script d'état stationnaire | J3-g2 (rang 10) | avec les références ; remesure manuelle d'ici là |
| #180 | Série du test zéro : B19 à S^CB = 0, bande B17 vide à L ≡ 0 | ligne 15 bis, avant F2 (P296, P416) | `monnaie` ; « sans objet » ou « x = 0 exactement » déclaré avant l'essai |
| #189 | Maquette : sortie dépendante des numéros de ligne du `.tex` | J3-g2, avec #179 (P300) | recoupe #179 |
| #190 | Motifs d'écartement des ménages non réexaminés à T1 | ligne 15 bis (P416) ; motifs précisés à T1, critère de `macro` écrit avant l'essai, avant le rang 0 de la ligne 15 bis (P424) | sans rouvrir M27 ; instruction hors branche de P390 non faite pendant la ligne 14 ter (§ 8) |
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
| #215 | Superneutralité : libellé du critère 13 (fiche 8) contre L2 ; seuil de C15 absent de `docs/blocs/menages.md` | ligne 15 bis (P359, P416) | documentaire ; avec #190 (fiche 8) ; V_H = D_H à mesurer ; `macro`, `monnaie` |
| #216 | Mots-clés de fermeture dans les messages de commit | J3-g2a, règle et script (P366, P384) | créée le 29/11/2026 (P363) ; d'ici là, vigilance et contrôle de sortie du brouillon du § 1 |
| #220 | Banc des bornes sous chocs : doublons d'aides de test, `ensemble_publie` « 1 à 1 », mineurs de la PR #218 | J3-g1 (P385) | créée le 30/11/2026 ; circuit 3, publications identiques à l'octet ; sort de la classe « famille de #195 » décidé au point d'étape qui précède J3-g1 (P419, § 2) |
| #222 | Empreinte d'intégrité des sauvegardes (ADR 0017, S4, G3) | J5 ou J7, hors branche (P394) | création approuvée le 30/11/2026 ; `etat/` ; le contrat déclaré (G1, M35) tient d'ici là |
| #223 | Bloc 8 : taux directeur négatif profond et durable après un choc déflationniste ; plancher et anti-emballement (P181) | avant J4 (P398) | créée le 30/11/2026 (`monnaie`) ; P181 hors de #219 ; liens #81, #163, #167, #131 |
| #224 | Bloc 9 : priorité de caisse effective (achats rationnés, transferts protégés après une adjudication non couverte) | avant J6 (P399) | créée le 30/11/2026 (`jeu`) ; `macro` pilote ; restitution au J4 par #82 |
| #225 | `outils/empreintes_des_bancs.py` : docstring du banc « socle complet D » (Π^CB < 0 à π\* = 0, non mesuré) | correctif rapide (P409, P420) : **fermée** par la PR #230 (`6c56ca8`), 30/11/2026 | `main` fusionnée dans la branche (`ecdbc53`) ; à retirer au prochain relevé |
| #226 | Résolveur de l'état initial sous E8 RD : B > 0 supposé sans vérification, D2 < 0 rendu sans refus | instruction hors branche (`monnaie` pilote, `macro` consulté), puis J4, ligne « refus typés hors du sentier », avec #194 (P418) | créée le 30/11/2026 (`bug`) ; ne bloque pas S1 : B et M^G > 0 à la table de référence aux trois π̄ (sonde d'`architect`) ; D2 < 0 seulement pour \|i_CB\| > n_a Γ̄/ν_G ≈ 10,4 par an ; recoupe #223 |
| #227 | Identité cumulée jugée sur son incrément : un état initial à niveau e_0 non nul n'est plus arrêté | instruction hors branche (`macro` pilote, bloc 1 ; (i) contrôle dans `scenarios/` ou (ii) déclaration), puis J4, ligne « refus typés hors du sentier », avec #194 (P418) | créée le 30/11/2026 ; ne touche pas S1 (`outils/linearisation.py:114-116`) |
| #228 | Coût du noyau seul en CI après #200 et #195, republication ; cache de `_flux_des_postes` | J3-g1, avec #110 (P418) | créée le 30/11/2026 ; critère « identique au bit » |
| #229 | Tolérance du noyau : hypothèse ε < 1 du premier temps | J3-g1, avec #228 (P418) | créée le 30/11/2026 (`documentation`) ; option (ii) (domaine 0 < ε < 1 refusé au chargement) à confirmer par `macro` avant J3-g1 ; (i) et (ii) sans effet sur la trajectoire |
| #231 | Critère S1 : rayon spectral du socle linéarisé sur le moteur (registre des prix compris), grille G recentrée sur T1, trois π̄ | ligne 15, rangs 1, 5 et 6, `Closes` | créée le 30/11/2026 (P417) ; visa du mainteneur sur le verdict (P421) ; après #131, #125 (point 2) et #116 ; avant #163, F2 et S2 |

**Points ouverts sans issue** :
- mutant équivalent B_Bk/Res dans B5, à rouvrir avec le corridor (J6, P116) ;
- réserves mineures de J3-d2 non corrigées : lectures de `TABLEAU_DES_PHASES` non reliées au `.tex` ; contrôle de priorité du critère 12 doublé par le noyau pour les erreurs qui créent un découvert ; coût du socle complet publié sans verdict jusqu'à G1 (J3-g2) ;
- divergences du texte de l'ADR 0013 relevées par l'ADR 0014 (n5.1, n1.5, n6.3, n1.4, n7.5 ; compte rendu du rang 9, PR #151), sans effet sur les règles : non traitées par l'annotation du 26/11/2026, limitée aux contrats de J3-e1 ; elles restent à porter dans une annotation de l'ADR 0014.
- exception au contrat F3 (« seules fonctions qui indexent le registre ») : `SerieDuTestZero` lit `registre_prix[0]` et `registre_prix[n_a − 1]` (`2c31301`) ; exception déclarée (P265 ; ADR 0014, annotation F3 du 26/11/2026) ; une seconde lectrice dans `observation/` rouvre la forme ;

**Dépendances** (30/11/2026, rang 0 de la ligne 15 ; versions du rang 9 de la ligne 14 ter et antérieures : historique, partie J, complément du point d'étape après la fusion de la PR #221 et antérieurs).
- **Levées** (réalisées par la PR #221) : M35 → #195 → #154 ; #200 → #219 → #195 / #154 (P380) ; #219 → #154 ; P396 → #154 ; #195 → #154 (E6, P364) ; #195 ↔ #200 ; surface d'impact documentaire → rang 7 ; M35 → `CLAUDE.md` et `docs/exigences.md` (P383, P393).
- **Transformées** : #195 ↔ #222 devient M35 (S4, G1) ↔ #222 ; (a), (b), (c) du rang 9 deviennent #226, #227, #228 → #110 ; #220 → J3-g1 sans condition sur `classer_l_arret` (P419) ; #131, #190 et S1 → ligne 15 (P390) devient #131 et #231 → ligne 15, #190 → ligne 15 bis (P416, P424) ; #225 → correctif rapide devient PR #230 → fusion de `main` dans la branche (P420).
- **Ajoutées** : #131 (L, rang 2) → #231 (gain linéarisé de BC2 a_I/(1 + π̄)) ; #125 (point 2) → #231 ; #116 → #231 ; #231 → #147 ; P426 → rang 9 ; P427 → C11 (rang 9) ; #131 (rang 2) → #81 (C219 (vi) republié sous (L)) ; #163 → F2 ; P424 → #190 → rang 0 de la ligne 15 bis ; #226 ↔ #194 ; #227 ↔ #194 ; #226 ↔ #223 ; #228 → #110 ; #229 ↔ #228 ; #131 ↔ #223 (sous-ajustement du niveau des prix sous (A) après un grand choc, hypothèse de `monnaie`).
- **Maintenues** : celles du rang 9 de la ligne 14 ter non levées ci-dessus (texte : complément cité), dont #231 → #163 → démonstration J4 (M34) ; #231 → F2 (P249) ; #180 → F2 (P296) ; demi-vies de #231 → horizon H de S2 ; #116 → #111 ; #215 ↔ #190 ; #131 → S2 (P359) ; lignes (s) de I1 → S1, F2, S2 ; ligne J4 des refus typés (P316) ; #219 → #81 (P400) ; #81 ↔ #223 (P398) ; #82 ↔ #224 → J6 (P399).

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

### Décisions P442 et suivantes (rangs 4 à 10 de la ligne 15), 01/12/2026

Décisions du mainteneur du 01/12/2026 (passation de la session principale : historique, partie J, complément du rang 11 de la ligne 15, § 1, sous-section 2) :
- **P442** : visas accordés a priori sous P441 **validés a posteriori, sans réserve** : P432 à P435 (dont P434, tableau du rang 2), extension de Q-b à σ (`1cac228`), C3 corrigé hors périmètre (`934d35e`), P242 appliquée par analogie aux littéraux de `maquette_conjointe.py` (P433) ;
- **P443** : issue #233 créée (« Script d'état stationnaire : facteurs composés comme le moteur (P88) », proposée au rang 3) ;
- **P444** : rang 4 (#116) : lecture (a) du critère (« cite » = nomme), avec ajouts explicites (`LIGNES_SANS_NOM`, dont `finances_publiques.md` l. 1998-1999) ; **extension du rang 4** à l'item C62 (b) de la spécification ; republication de 8,76 dans ce rang (faite au rang 9 : 8,48, `ad22e8a`) ;
- **P445** : rang 5, précisions de P428 avant l'essai : seuil « un seul coude » σ₂/σ₁ ≤ **1e−7** ; contrôle du registre à h = 1e−6, seuil 1e−7 gardés (marge ×1,09 publiée avec sa cause) ; échelle de W : famille définie par l'unité ;
- **P446** : rang 6 : **visa de P421 accordé, « S1 tenu sur le moteur »**, avec les réserves (a) régimes linéarisés séparément, stabilité du passage de l'un à l'autre non prouvée (F2, S2), (b) convergence lente, (c) racine dominante réelle positive dans 8 cas, nature non robuste ;
- **P447** : borne haute de la marge conjointe **2,9** ; contrôle de domaine dans la maquette (`parametres_socle`) ;
- **P448** : forme du test de S1 : garde « < 1 », échec explicite sur « indéterminé », contrôle d'effet, passage de 1 exigé pour la marge publiée ;
- **P449** : précision de la réserve (c) proposée par `monnaie` : acceptée.

Fait consigné, sans numéro : `macro` a confirmé les trois amendements de `monnaie` à P431 ; le texte de la spécification (l. 335 à 346) est conforme (point ouvert levé).

**Lectures de la session** (passation du 01/12/2026), consignées comme telles, sans numéro : contrôles de P428 au seul pas de l'outil ; lecture sans contrôles refusée hors de `PAS_DE_CONTROLE` ; passage de 1 exigé pour la seule marge publiée (pire des régimes) ; explorations hors domaine de la maquette (bissection en φ, fiche à ϑ = 0) déclarées, non refusées ; extension prospective de P430 sur avis de `macro` : la marque « régime linéaire non établi » s'applique quand E n'est pas mesurable.

**Proposées, non créées (accord du mainteneur requis)** ; corps : historique, complément du rang 11 de la ligne 15, § 1, sous-section 6 :
1. « Fiches : valeurs de la maquette sous la forme (A) ou d'avant T1 non barrées » (`documentation`, `needs-triage`) : `finances_publiques.md` l. 1998-1999, `calibration.md` (l. 1704 à 2458), motifs de `FICHES_HORS_RELEVE` ;
2. « Rattrapage du niveau des prix (C1 de #131) sans test ni commande dans le dépôt » (`needs-triage`, pilote `monnaie` ; mineur 3 de la revue finale ; avant #163) ;
3. *(facultative, `macro`)* inventaire élargi des lignes de fiche qui disent « maquette » sans la nommer (≈ 130 lignes).

**Questions au mainteneur, non bloquantes** : Q-a : ligne J4 « refus typés » (P316) ; **E-8a, (c)** : `monnaie` tranche à la ligne 16, avec #211 ; #227, option (i) ou (ii), après l'instruction de `macro` ; commentaire sur #223 du fait proposé par `monnaie` (sous (A), sous-ajustement du niveau des prix après un grand choc ; hypothèse) : à approuver ; création des issues proposées ci-dessus ; lancement de `/code-review` avant la sortie du brouillon, si le mainteneur l'exige (règle 10 ; la revue finale complète d'`audit` en a tenu lieu). Levées : validation des visas de P441 (P442) ; création de l'issue du rang 3 (#233, P443) ; confirmation des amendements de P431 ; Q-b à Q-d (P422, P423) ; #131 (P415, P434).

**Points ouverts au 01/12/2026** (rang 11 de la ligne 15 ; version précédente : historique, partie J, complément du rang 11 de la ligne 15, § 2 ; versions antérieures : même lieu, compléments précédents) :
- ligne 15 : § 1 ; cases de la PR ; `Closes` par ligne pour #231, #131, #125, #116, #147 (vérifié par `audit`) ; contrôle P366 ; sortie du brouillon sur accord du mainteneur ; fusion ; puis vérifier que ces cinq issues sont fermées, et elles seules ;
- **job « Tests »** : 13 min 39 s à `3843bb9`, marge ≈ 1 min 21 s sous le seuil de 15 min (P360, P391) ; condition d'arrêt (deux mesures au-delà) non atteinte ; variance de l'exécuteur, à rattacher à **#110** (J3-g1) ;
- **pour #163 et S2** (lignes 15 bis et 16) : au-delà de a_I ×2, convergence plafonnée par une racine réelle ≈ 0,9969, non monétaire (`monnaie` ; à identifier par `macro`) ; demi-vies de 178 à 590 tours : horizon H de S2 ; frontière de la marge (a_π ≈ 1,39, inversion du signe dès le facteur 2,02), en zone non mesurée : **à soumettre à `jeu`** ;
- **grandeur sensible à la plateforme** : contrôle du registre à ×1,09 (bruit d'arrondi, κ = 1,2e3) ; une bascule sur le poste Windows serait un signal à instruire avec ce diagnostic, pas un défaut (ADR 0003) ;
- **double sens de « S1 »** dans la spécification (équation du bloc investissement, l. 2280, et critère de stabilité), antérieur à la branche, non tranché : à instruire par `docwriter` au prochain passage ;
- mesure du rattrapage du niveau des prix (C1) : issue proposée 2 ci-dessus, avant #163 (recommandation de `monnaie`) ;
- pour `jeu` (J4) : sous (L), le niveau des prix dépasse le sentier de la cible vers 30 à 40 ans, puis oscille, période ≈ 124 ans (mesure hors test) ; visible si l'écart au sentier est affiché (P439) ; remarque J6 de `monnaie` (réponse de r̂\* à π concave sous (L)) : à verser à #223 ;
- branche distante `ccr-e5be5328-tvkv0d` (`caa6cce`) : **existe toujours, à supprimer par le mainteneur** (P389, P425) ;
- clone cloud : la référence `main` locale n'existe pas ; utiliser `origin/main` pour P366 ;
- hors branche : #226 (`monnaie`) et #227 (`macro`) avant le J4 (P418) ; #229, option à confirmer par `macro` avant J3-g1 ; #190, critère de `macro` avant le rang 0 de la ligne 15 bis (P424) ; F2 et S2 à rédiger au point d'étape qui précède les lignes 15 bis et 16 ; #233 (P443) à rattacher au point d'étape ; republication sur #81 sous RD (P400), à faire ;
- condition de M34 : **#163 traitée avant la démonstration J4** (ligne 15 bis) ;
- référence de la borne de sommation : chantier (P413) ; priorité de caisse de G avant Tr : restituée au J4 (#82), ordre à instruire avant J6 (#224, P399) ;
- seuils et horizons des lignes (s) de I1 (P331 (b)) ; #114 ouverte jusqu'à la ligne 16 (P361) ;
- identité au bit des sorties du script et de la maquette (#179, #189, J3-g2) ; #110, #220, #228, #229 (J3-g1) ; catégorie « placement raté » de C1 (J6) ;
- 19 erreurs ruff de `tests/invariants/test_socle_complet.py`, antérieures à la ligne 14 (ruff hors de la CI) ;
- déjà ouverts : P181 (instruite par #223, P398), #155, #11, #14 ; ligne 15 bis à confirmer au point d'étape après la fusion de la ligne 15 (P416) ; J3-g1 et J3-g2 à redécouper au point d'étape qui précède chacune (P326, P366, P385) ;
- en attente du mainteneur : questions ci-dessus.

## 5. Pistes à instruire dans les fiches comparatives (aucune n'est décidée)

Ouvertes par M2 et M3 ; texte complet (motifs, pistes tranchées : pas mensuel unique, retenu par M22 ; deux secteurs, écartée par M24) : historique, partie B, § 5. Pistes encore ouvertes : consommation à cible de richesse (ménages), corridor de taux explicite et loi de crédibilité ou apprentissage à gain constant (banque centrale), prix au coût normal majoré (prix), encours hypothécaires par strate (actifs et crises, J6).


## 6. Jalons

Critères de passage arrêtés par le mainteneur le 29/09/2026 (M19). La colonne « État » est condensée ; son historique est dans l'historique, partie A, § 6. Lignes de J0 à J2, jalons passés : historique, partie G, complément du rang 1 de la calibration.

| Jalon | Contenu | Critère de passage | État |
|---|---|---|---|
| **J0 à J2** (fondations, socle, noyau) | Contenu et critère : voir ci-dessus | — | **Passés** : J0 le 30/09/2026 (PR #7, `facf97f`), J1 le 07/10/2026 (PR #85, `833afd9`), J2 le 15/10/2026 (PR #99, `2e643a2`). |
| **J3 Économie fermée** | Blocs du socle, état stationnaire résolu, test zéro, premières références de non-régression | Critères d'O1 fixés **avant l'essai** et confirmés par le mainteneur (point de départ : critères du 16/09/2026, `docs/exigences.md` § 1.3) ; test zéro réussi sur les deux fenêtres pour plusieurs graines ; budget ≤ 1 ms par pays-semaine mesuré sur le socle complet, sur la plateforme de référence (M16) ; références régénérées après visa. | **En cours depuis le 15/10/2026** : neuf fiches sur neuf (J3-d2, PR #146) ; état initial résolu, test zéro tenu (J3-e1, PR #174, P261) ; table T1 (M34, PR #162) ; lignes (e) de I1 jugées (ligne 14, PR #208, `2c8919a`) ; bornes sous chocs jugées (ligne 14 bis, PR #218, `5690177`) ; échelle effondrée et Trésor vidé (ligne 14 ter, PR #221, `382096d` ; M35, M36) ; restent S1 (#231), S2, F2, G1, H1 et les lignes (s) de I1 (lignes 15, 15 bis et 16 à 18) ; fusions de J3-a à J3-e2 : historique, partie J, complément du rang 9 de la ligne 14 ; découpage au § 2. Critères arrêtés avant l'essai le 15/10/2026 : `tab:criteres-j3` (`sec:calibration`), D12 sur #107. |
| **J4 Simulateur utilisable** | Scénarios, leviers, rapports en ligne de commande, catalogue des effets des leviers | O2 : pour chaque levier, scénario apparié du signe attendu avec délai et distribution ; O5 : démonstration au mainteneur sur des scénarios de 5 à 10 ans ; avis de `jeu` ; revue d'`app-review`. | À venir |
| **J5 N pays** | Commerce, change, balance des paiements, régimes A à E, barrières entre pays | O4 : tests d'invariance sur les deux fenêtres (5 et 60 ans) — pays seul contre monde à un pays, unité monétaire (×100), permutation des pays, reprise de sauvegarde — à 1e-12 relatif à l'échelle du bilan, aucun solde de bilan calculé comme résidu ; balance des paiements bouclée exactement à chaque pas (somme mondiale des soldes courants et financiers nulle) ; chaque régime A à E expose ses leviers et eux seuls (un test par régime) ; budget ≤ 1 ms par pays-semaine avec au moins quatre pays. | À venir |
| **J6 Actifs et crises** | Blocs actifs et crises financières ; grille des dix configurations en tests | O3 : pour chaque type de crise retenu, précondition, contrefactuel, signal précurseur, intervention, reprise sans effacement gratuit ; **`archive/` supprimée au plus tard à la fin de J6** (M6). | À venir |
| **J7 Web, puis jeu** | Serveur, client web, tours mensuels, plusieurs joueurs, IA des pays non joueurs, conditions de fin | Mêmes résultats, bit à bit, en ligne de commande et par le web à graine et décisions égales (test) ; aucun calcul économique hors du moteur, vérifié par `app-review` ; O5 : partie complète menée par le mainteneur, au moins deux joueurs et une IA, jusqu'à une condition de fin ; reprise d'une partie sauvegardée identique ; revue de jouabilité de `jeu` avant la démonstration. | À venir |
| **J8 Cours** | Dérivations des volumes 1 et 2 corrigées et alignées sur la spécification v3 ; table de correspondance générée par script | Chaque chiffre du cours produit par un test ou un script, jamais recopié (les corrigés faux relevés le 29/09/2026 corrigés) ; chaque équation porte son statut *dérivée / approchée / choix de conception* et renvoie à son label de la spécification ; table de correspondance cours ↔ spécification générée par script et contrôlée en CI ; relecture de fond de `macro` et `monnaie`. | À venir |

## 7. Branches fusionnées

Lignes antérieures du présent tableau et renvois vers elles : historique, partie J, compléments du rang 1 de la ligne 13 ter, du rang 0 et du rang 9 de la ligne 14, du point d'étape après la fusion de la PR #208, du point d'étape après la fusion de la PR #218, des rangs 3 et 4 de la ligne 14 ter (PR #208 et #217) et du point d'étape après la fusion de la PR #221 (PR #218), et « Lecture des renvois ».

| Branche | PR | Jalon | Fusion | Détail |
|---|---|---|---|---|
| `claude/j3-f2c-echelle-effondree` | #221 | J3 (ligne 14 ter, J3-f2c « échelle effondrée et Trésor vidé ») | **30/11/2026, 17:22 UTC, commit de fusion `382096d`** (parents `5690177`, `cd5718c`) | Fermées : #195, #200, #219, #154, et elles seules (relevé du 30/11/2026, 17:23 UTC) ; #154 fermée sur visa exprès (P381, P411). 19 commits hors fusion (3 `code:`, 2 `tests:`, 13 `docs:`, 1 `claude:`). ADR 0017, M35, M36 ; P378 à P414. Fable : 1 sur 3. CI verte à `cd5718c` (dernier run de la PR : 8 min 41 s, 15:47 → 15:56 UTC) et sur `main` à `382096d` (12 min 36 s, `gh run list --branch main`). Rangs, verdicts et mesures : historique, partie J, complément des rangs 5 à 9 de la ligne 14 ter ; fiche à la fusion : complément du point d'étape après la fusion de la PR #221. Issues nées : #220, #222 à #229. |

## 8. Escalades, relances et arrêts hors branche

Consultations faites hors de toute branche ouverte (`docs/agents/routage.md`, § 7) ; une consultation Fable compte pour la branche suivante (`docs/agents/routage.md`, § 5.2). Lignes antérieures au 13/11/2026 : historique, partie A, § 8 ; ligne du 13/11/2026 : partie B, § 8 ; lignes du 14/11/2026 et du 15/11/2026 (rang 0 de J3-d2) : partie E, § 8.

| Date | Fiche / modèle / critère déclenché / statut obtenu / suite |
|---|---|
| 30/11/2026 | Point d'étape après la fusion de la PR #221 et plan de la ligne 15 / `architect-approfondi` / Opus, effort `high` / seuil du § 4.3 non atteint (une seule branche redécoupée, déjà prévue au § 2 ; aucune couche de l'ADR 0002 ni critère de jalon changés ; réserve sur la précision du critère S1 au rang 1) / `revue requise` (décisions demandées), décisions P415 à P427 du 30/11/2026 / Fable 0. |
| 30/11/2026 | #131, points 1 et 3, instruction hors branche (P390) / `monnaie-approfondi` / Opus, effort `high` / changement de résultat (trajectoires sous chocs au premier ordre), frontière de l'inflation (point 3) / avis : (L) recommandée, (L') écartée ; état stationnaire et verdict du test zéro inchangés (mesurés, copie de `382096d` par `git archive`) / P415, P426, P427 ; `macro` consulté sur le point 3 à la ligne 15 (P426) ; Fable 0. |
| 30/11/2026 | #190, instruction hors branche prévue par P390 pendant la ligne 14 ter / — / — / non faite / remplacée par P424 (critère de `macro` avant le rang 0 de la ligne 15 bis). |

Compteur Fable de la ligne 15 : 0 sur 3.

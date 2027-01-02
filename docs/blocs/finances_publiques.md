---
bloc: État et dette
module: src/nations/blocs/finances_publiques.py
expert pilote: macro
experts consultés: monnaie (placement de la dette et prime : frontière dette publique) ; jeu
statut: implémentée (J3-d2, 15/11/2026)
décision: M33 (04/10/2026)
issue: #73
---

# Fiche comparative — État et dette

> Fiche ouverte à partir du gabarit `0000-gabarit.md` (validé à l'usage, M20), sur le modèle de forme des fiches 5 « ménages » et 6 « investissement et financement des entreprises » (M27, M28). Jalon 1 de l'issue #73 : § 1 et § 2 seuls ; les rubriques suivantes portent « à instruire (jalon 2) ». La fiche est **décidée par paire avec la fiche 8** « banque centrale et anticipations » (décision P14 du 04/10/2026 ; numéros M32 et M33 sous réserve de l'ordre réel des décisions). Ses critères sont validés avec ceux des fiches 7 et 8, en tête de branche, avant tout commit d'instruction. Son instruction (jalon 2) attend que la fiche 8 soit « avis rendus » (`docs/feuille-de-route.md` § 1, rang 6).

Une fiche comparative instruit **l'origine de l'approche** d'un bloc (`docs/exigences.md` § 2.3) : la spécification v1.5, le moteur v2.0, ou une approche nouvelle. Elle est **instruite par l'expert pilote**, commentée par `jeu` et par l'expert consulté que désigne `README.md`, et **décidée par le mainteneur** (décision M-n, reportée dans `docs/feuille-de-route.md`). Aucune approche n'entre dans le moteur ni dans la spécification sans cette décision. Les agents n'écrivent pas la fiche dans le dépôt : elle figure dans leur compte rendu et la session principale la commite. Un **bloc-cadre** (temps et comptabilité) n'est pas un module de `blocs/` : sa fiche instruit ce que le cadre **définit** (conventions, matrices, règles), non des flux proposés ; les adaptations que cela impose sont signalées rubrique par rubrique.

Règles de rigueur (`CLAUDE.md`, « Rigueur ») :
- un chiffre se remesure ou cite sa source ;
- une équation de la v1.5 n'a jamais été garantie exécutée ;
- un comportement de la v2.0 ne vaut que sous son profil (état D1, **non versé** : aucun fait ne peut y être remesuré) et avec ses défauts connus ;
- chaque fait de la première tentative porte son **statut** S+O, O, R, L, V ou V+O (`CONTEXT.md`, « Statut d'un fait ») ; un fait V sur le prototype v2.0 reste un fait de la première tentative, non un résultat v3 ;
- chaque référence est une publication retrouvée ;
- citer `archive/v1.5/…` avec numéro d'équation et section, ou avec le **numéro de ligne du `.tex`** quand section ou équation ne sont pas identifiables sans compiler ; citer `archive/v2.0/…` avec fichier et ligne.

**Principe de simplicité** (adopté par le mainteneur le 30/09/2026, fiche « temps et comptabilité » § 2 ; `CONTEXT.md`) :
- à exigences comptables égales, l'option la plus simple pour le joueur et pour le moteur est préférée ;
- toute complexité se justifie par une identité qu'elle rend vérifiable ou par un mécanisme perçu à l'échelle d'une partie ;
- une simplification ne supprime ni une contrepartie comptable visible d'un levier ni une grandeur restituée au tour ;
- les identités, les tolérances relatives, le déterminisme, les invariants de l'ADR 0002 et la concordance ne se simplifient pas.

## 1. Question posée

*Rédigé par `macro` (expert pilote), 04/10/2026, sur la spécification à l'état `10391a1` (branche `claude/j1-monnaie-etat`, PR #77). Les numéros de ligne sans fichier renvoient à `docs/specification/nations_et_marches.tex` à cet état.*

Le bloc porte le secteur de l'État du socle. Il comprend :
- **les dépenses** : la dépense publique, plan en u.m. écrit en phase 2 (« dépense publique du pas », `tab:phases`, l. 530) puis ligne 2 exécutée en phase 5 sur le volume servi ; les transferts aux ménages (ligne 6, phase 6) ;
- **les recettes** : les impôts des ménages et des entreprises (ligne 7, phase 6) ;
- **la charge d'intérêts** sur les titres publics, au taux i_B (lignes 11a à 11c, phase 6), et la réception du résultat de la banque centrale (ligne 16, phase 8 (b)), dont le montant est calculé par le bloc 8 en phase 1 (l. 495) ;
- **l'émission** des titres publics en phase 7, après les règlements (M22, lecture (f), position α) : ligne 19a, avec un compte du Trésor M^G qui clôt le pas à l'encaisse M^G\* (l. 497 à 502) ;
- **le solde public, la dette publique et la règle budgétaire de référence** (pays non joués, test zéro) ;
- **les leviers budgétaires du joueur** : taux d'imposition, dépense publique, transferts (`tab:leviers-cadre`, l. 2034 à 2036). L'émission n'est pas un levier du socle (l. 502 et 2017).

C'est le dernier bloc du socle : il « clôt le bouclage stock-flux » (`docs/blocs/README.md` § 3, rang 9 ; `sec:finances_publiques`, l. 2008). Deux identités, dérivées du cadre, structurent la fiche.

1. **La dette publique n'est pas un paramètre libre à l'état stationnaire.** Dans `tab:matrice-bilans` (l. 298 à 307), la somme des valeurs nettes vaut K + IN. On en tire, avec B = B_H + B_Bk + B_CB :
   - B − M^G = V_H + (D_F − L) + E^Bk + E^CB ;
   - autrement dit, la dette nette de l'encaisse égale la richesse financière nette du secteur privé, plus les fonds propres de la banque et de la banque centrale.
   - Les fiches décidées fixent déjà deux termes :
     - V_H = ν_H n_a YD^HS (M27) ;
     - L − D_F (M28) : (L − D_F)/(12 × PIB) vaut 0,456 à π̄ = 2 % et 0,169 à 10 % (condition C30, `investissement.md` l. 1397).
   - *Illustration*, sous les hypothèses ν_H = 1 an, E^Bk = E^CB = 0 et π̄ = 2 % : si YD^HS/PIB vaut 0,6, 0,7 ou 0,8, (B − M^G)/(12 × PIB) vaut 0,144, 0,244 ou 0,344 an.
   - Une règle qui vise la dette fait donc d'un autre instrument son résultat (fiche 6 § 3.E, l. 784).
2. **Le solde stationnaire est fixé par la dette et la croissance nominale** (identité de Domar, dérivée de la formule d'émission des l. 499 et 500). Sur la trajectoire de référence, B et M^G croissent du facteur Γ̄ par pas, si M^G\* croît comme le PIB (critère 11). On a alors :
   - Déficit_t = G + Tr + i_B B/n_a − T_H − T_F − Π^CB = (Γ̄ − 1)(B_t − M^G_t) ;
   - en part du PIB annuel, n_a(Γ̄ − 1) × (B − M^G)/(12 × PIB), soit **3,9671 %** de la dette nette à g = π̄ = 2 % et n_a = 12 ;
   - 3,9802 % et 3,9620 % à n_a = 4 et 52 ; 11,5667 % à π̄ = 10 % et n_a = 12 (commande au compte rendu de `macro` du 04/10/2026).

   Le solde n'est donc pas un paramètre libre non plus.

Il reste au bloc à dire quel instrument porte le résultat, et quelle variable ferme le niveau d'activité (#44, avec la fiche 8). Sous M22, un pas est un tour (n_a = 12, n_m = 1) : toute fenêtre exprimée en pas l'est aussi en tours.

### 1.1 Contrats hérités

| Contrat | Source | Ce qu'il impose à la fiche 9 | Ce qui le rouvrirait |
|---|---|---|---|
| Calendrier, conversions et phases | M22 ; ADR 0005 ; ADR 0008, I.2 ; `tab:phases` (l. 528 à 537) ; `sec:cadre-phases` (l. 510) | **Pas et conversions** : pas mensuel, n_a = 12. i_B est un taux de flux, converti linéairement (i_B B/n_a). Les vitesses de la règle budgétaire sont linéaires, avec λ ≤ n_a. Les taux de croissance et d'inflation (indexation d'un plan, croissance d'une cible) sont géométriques. **Phases** : plan de dépense en phase 2 ; ligne 2 en phase 5, après prix et production (l. 533) ; lignes 6, 7 et 11a à 11c en phase 6, **sans ordre interne** (l. 510 et 534) ; émission en phase 7, l'ordre « État, banque, banque centrale » restant « à fixer par leurs fiches » (l. 535) ; ligne 16 en 8 (b) (l. 536). Neuf phases triangulaires, aucune résolution simultanée | Décision citant M22 ; un ADR pour tout ordre interne nouveau |
| Compte du Trésor et émission après les règlements | M22, lectures (b) et (f) ; ADR 0005, points 9 et 13 ; `sec:cadre-caisse` (l. 497 à 502) | **Compte du Trésor** : M^G est tenu à la banque centrale, sans intérêt ; chaque impôt draine des réserves, chaque dépense publique en crée. **Émission** : en phase 7, l'État émet le besoin réalisé du pas (formule des l. 499 et 500), et M^G clôt à M^G\*. **Encaisse M^G\*** (l. 502) : elle « n'excède pas les paiements bruts d'un pas avant impôts » ; elle « n'est pas un paramètre : c'est une variable de l'état initial résolu », calculée « selon la règle du bloc État et dette » ; un placement raté laisse M^G sous M^G\*, et le rationnement de la dépense frappe le tour suivant. L'émission n'est pas un levier. La position β, émission avant les règlements, est écartée (ADR 0005, options écartées, l. 80) | Décision citant M22 |
| Résultat de la banque centrale | M22, lecture (d) ; ADR 0005, point 12 ; l. 491 à 495 | Π^CB est versé chaque tour, sans troncature ; il est calculé en phase 1 sur des encours d'ouverture. Une perte est un versement négatif, payé depuis M^G et soumis à la règle de caisse de l'État. E^CB reste à sa valeur initiale résolue. Troncature et recapitalisation sont réservées au J6 | Décision citant M22 |
| Intérêts et durée de la dette | M22, lecture (c) ; ADR 0005, point 11, et § Conséquences (l. 89) ; l. 483 et 548 | Intérêt assis sur l'encours brut d'ouverture. Toute la dette porte le taux de la dernière date de décision. Au socle, aucun encours à taux fixe, qui « relèverait du bloc État et dette » | Décision citant M22 (C24) |
| Instruments et portefeuille | M22 ; ADR 0005, point 7 ; M27, lecture (c) ; l. 1441 | **Instruments** : ni avances au Trésor ni billets ; la seule porte de monnaie centrale vers l'État est l'achat de titres par la banque centrale. **Portefeuille** : B_H ≡ 0 ; les lignes 11a, 19a-ménages et 19b-ménages restent à montant nul, sans retrait (un retrait exigerait une décision citant M22) ; le placement est assuré par la banque et la banque centrale | Décision citant M22 ou M27 |
| Matrices et portes de la monnaie | `tab:matrice-flux` (l. 341 à 368) ; `tab:portes-monnaie` (l. 410 à 437) ; sortie de `verifier_matrices.py --strict` à `10391a1` : 9 / 28 / 28 lignes, 44 / 62 / 31 termes, « Aucun écart » | La colonne de l'État porte les lignes 2, 6, 7, 11a à 11c, 16, 19a (trois souscripteurs) et 22. La ligne 22 est une contrepartie de règlement, appliquée par le noyau. Aucune ligne ni aucun poste n'est ajouté sans décision. La CI bloque une table dont une ligne ne somme pas à zéro | Décision citant M22, et un ADR |
| Règles de caisse | `sec:cadre-caisse` (l. 481) ; ADR 0005, point 10 | L'État paie sur M^G. Un payeur ne paie pas plus que son moyen de paiement ; la part non payée est une ligne nommée du bloc payeur, jamais un découvert implicite ni un ajout au principal. Le bloc déclare son ordre de priorité. La date du contrôle de caisse dans une phase sans ordre interne n'est pas fixée (constat de la fiche 5, § 9.8, `menages.md` l. 1978) | Décision citant M22 |
| Dates d'effet des leviers | M22 ; `tab:leviers-cadre` (l. 2033 à 2036) | Taux d'imposition : ligne 7, phase 6, délai 0. Dépense publique : ligne 2, phase 5, délai 0. Transferts : ligne 6, phase 6, délai 0. Les contreparties visibles le même tour sont listées | Décision du mainteneur citant M22 |
| Variables d'état et phase 9 | M29 ; ADR 0009 ; l. 512 | Une variable d'état assise sur un flux lit le montant exécuté, au grand livre. Elle est écrite en phase 9 si aucune phase du bloc ne convient | Décision citant M29 |
| Cible d'inflation et facteur du moteur | M30 ; ADR 0010 ; l. 222 | Toute lecture de la cible porte sur π\*_t d'ouverture. Γ^e est calculé par le moteur et n'est jamais recalculé | Décision citant M30 |
| Bornes | #38, lecture (ii) ; `CONVENTIONS.md` § 2.4 | Une borne à seuil libre a un paramètre déclaré et un motif contre un mécanisme. Une contrainte de conservation n'a pas de paramètre : elle est déclarée dans les `\limites`, avec son activité à l'état stationnaire et un test | Décision citant #38 |
| Fiche 3 (M25) | M25 ; l. 977 | Les allocations de chômage (ligne 6) et les cotisations et impôts sur les salaires (ligne 7) relèvent du bloc 9. La relation salaires – chômage est verticale (U^eq) : l'état stationnaire exige y = pr(1 − U^eq)N^pa (#44) | M25 |
| Fiche 5 (M27) | Critère 10 (`menages.md` l. 188) ; § 6.3 (l. 1221 à 1224) ; § 9.4 (l. 1729) ; § 9.8 (l. 1976 à 1979) ; `sec:menages` (l. 1478, 1542, 1638) | **Lecture de H7** : H7 a une forme symbolique ; T_H et Tr sont lus au grand livre en phase 9 ; transferts et impôts du tour n agissent sur le budget du tour n + 1. **Comportement** : aucun comportement ricardien ; V_H = ν_H n_a YD^HS. **Insuffisance de dépôts pour la ligne 7** : rationnement déclaré (impôt non recouvré), sans créance fiscale. **Conditions** C23 à C25 | M27 |
| Fiche 6 (M28) | § 3.E (`investissement.md` l. 773 à 791) ; § 6.3 (C30, C36) ; § 6.6 (C37) ; § 9.8 (l. 2291) ; `sec:investissement` (l. 1779, 1865) | **Impôt des entreprises** : l'assiette de T_F comprend la ligne 8 comptable ; T_F tombe sur Div_F, jamais sur l'investissement ; impôt anticipé T^e_F = Γ^e T_{F,t−1} (F4), exécuté et retenu en phase 9, avec un rattrapage au tour n + 1. **Dette** : B/PIB porte le solde des normes privées ; si la règle vise B/PIB, le taux d'impôt est son résultat. **Taux réel ϱ̄_L** : deux lectures (l. 1865). **Terme ζ** : il sort de la spécification si la fiche 9 retient un autre canal de niveau (M28). **Condition** C37 | M28 |
| Statut des faits | Décision P1 du 03/10/2026 ; `CONTEXT.md` | Statuts S+O, O, R, L, V ou V+O. L'état D1 n'est pas versé | — |

### 1.2 Ce que le bloc doit produire

Les symboles **ne sont pas fixés** : ils le seront à l'instruction, sous le critère 21. **PIB nominal du pas** : PIB_t = C_t + G_t + I_t + ΔIN_t (lignes 1 à 4), en u.m. par pas. C'est la définition déjà employée par la fiche 6 (« p v + ΔIN », l. 1853).

| Grandeur | Définition | Unité | Dénominateur | Fenêtre |
|---|---|---|---|---|
| Plan de dépense publique | Budget de dépense du pas, fixé en phase 2 | u.m. par pas | — | le pas, phase 2 |
| Dépense exécutée G ; taux d'exécution | p_t·v_{G,t}, ligne 2, phase 5 ; G/plan | u.m. par pas ; fraction | plan du pas | le tour ; 12 tours |
| Transferts Tr | Ligne 6, phase 6 | u.m. par pas | — | le tour ; 12 tours |
| Impôts T_H, T_F ; taux apparents | Ligne 7, phase 6 ; impôt rapporté à son assiette déclarée | u.m. par pas ; fraction | assiette | le tour ; 12 tours |
| Charge d'intérêts, brute et nette | i_B B/n_a (lignes 11a à 11c) ; i_B B/n_a − Π^CB | u.m. par pas ; part du PIB | PIB nominal sur 12 tours | 12 tours |
| Solde primaire | T_H + T_F − G − Tr | u.m. par pas ; part du PIB | PIB nominal sur 12 tours | 12 tours |
| Solde public | Solde primaire − i_B B/n_a + Π^CB = −(ΔB − ΔM^G) | u.m. par pas ; part du PIB | PIB nominal sur 12 tours | 12 tours |
| Émission | ΔB^prim par souscripteur, ligne 19a, phase 7 | u.m. par pas | — | le pas |
| Encaisse du Trésor M^G ; encaisse M^G\* | Ouverture ; clôture ; rapport aux paiements bruts du pas | u.m. ; tours de paiements | paiements bruts du pas | ouverture, clôture |
| Dette publique | Brute B ; nette de l'encaisse B − M^G ; consolidée État et banque centrale B − M^G − E^CB = B_H + B_Bk + Res − L^CB ; part détenue par la banque centrale B_CB/B | u.m. ; années de PIB ; fraction | test zéro : 12 × PIB du pas ; restitution : somme des 12 derniers PIB | ouverture (test zéro) ; clôture (restitution) |
| Taux des titres i_B | Taux de la dernière date de décision (l. 483) ; règle à déclarer avec `monnaie` | par an, taux de flux | — | phase 1 |
| Variables d'état du bloc, si l'option en a | Par exemple : dépense du pas précédent, taux apparent de la dette, impôt retardé | unité propre | — | ouverture |
| Parts non payées, si lignes nommées | Dépense rationnée ; impôt non recouvré ; perte de la banque centrale non versée | u.m. par pas | — | le pas |

### 1.3 Ce qu'il lit

- **Ouverture** :
  - B_Bk et B_CB (B_H ≡ 0) ; M^G ; ses variables d'état ;
  - π\*_t et Γ^e (moteur) ;
  - le dernier prix connu P_{t−1}, s'il en a besoin.
- **Phase 1** :
  - les leviers, lus par le moteur ;
  - les taux arrêtés par le bloc 8, pour i_B ;
  - Π^CB, calculé par le bloc 8 (l. 495).
- **Phase 2** : aucun autre plan (phase sans ordre interne).
- **Phase 4** : WB_t et N_t, comme assiettes ou bases d'allocations.
- **Phase 5** :
  - p_t et v_{G,t}, pour proposer la ligne 2 après les blocs 4 et 2 ;
  - C_t, I_t et ΔIN_t, comme assiette éventuelle de T_F.
- **Phase 6** : rien de ce qu'un autre bloc y écrit, puisque la phase n'a pas d'ordre interne (critère 2 (c)).
- **Phase 7** :
  - les positions exécutées des phases 5 et 6, qui donnent le besoin réalisé ;
  - un ordre interne avec la banque et la banque centrale (C25).
- **Phase 9** : les montants exécutés du pas, au grand livre (M29).
- **Leviers du joueur** : taux d'imposition, dépense publique, transferts. Aucun autre sans décision.
- **Décisions qui le contraignent** :
  - M13, M19 (critère de J1), M22 (ADR 0005), M24 (ADR 0007), M25 et M26 (ADR 0008), M27, M28, M29 (ADR 0009), M30 (ADR 0010) ;
  - décision du 03/10/2026 sur #38 ;
  - P14 (décision par paire) et P16 (a) (script d'état stationnaire à la branche n° 4 bis).

### 1.4 Frontières

**Blocs décidés**
- **Ménages (fiche 5, M27)** : le bloc 5 lit T_H, Tr, i_B et la ligne 19a-ménages (nulle). Les hypothèses provisoires de `sec:menages` sont à remplacer, et l'impôt non recouvré à déclarer. Critères 12 et 14.
- **Investissement (fiche 6, M28)** :
  - le bloc 6 lit G (ligne 2) et T_F ; l'assiette de T_F est fixée ;
  - B/PIB est le résultat des normes privées (§ 3.E) ;
  - ϱ̄_L reste entre deux lectures (l. 1865) ;
  - condition C37 ; le terme ζ n'est garanti que si la fiche 9 ne retient pas un autre canal de niveau.

  Critères 4, 5, 6, 9 et 14.
- **Travail (fiche 3, M25)** : la verticale U^eq ; allocations de chômage et cotisations. Critères 6 et 14.

**Blocs en instruction, tenus par `monnaie`**
- **Banque commerciale (fiche 7)** :
  - C19 : la banque souscrit le reliquat ;
  - C22 : limite de détention, dont l'activation est le placement raté ;
  - E^Bk entre dans l'identité de la dette.

  Critères 5, 12 et 13.
- **Banque centrale et anticipations (fiche 8, décidée par paire)**. Critères 5, 6, 8, 9, 11, 12, 13 et 18.

**Frontière dette publique** (`docs/blocs/README.md` § 2, l. 31) :
- chez `macro` : le solde, la dynamique de la dette et la règle budgétaire ;
- chez `monnaie` : le placement (banque, banque centrale) et la prime.

**`jeu`** : critère 17 et avis au § 7.

**Points de frontière à coordonner avec la fiche 8**. `macro` n'a pas consulté `monnaie` à ce jalon ; ces points sont à reprendre dans le jalon 1 de la fiche 8 ou à sa validation :
- (a) **#44** :
  - quelle variable ferme le niveau d'activité ;
  - un tableau de comptage commun ;
  - **une seule action intégrale par condition stationnaire** : sous la verticale de M25, U = U^eq tient dans tout état stationnaire ; une action intégrale sur l'activité n'ajoute aucune équation, seulement une inconnue (critères 6 (b) et 4 (b), amendés le 04/10/2026) ;
  - les deux lectures de ϱ̄_L (l. 1865).
- (b) **C36 et C37** : mesure conjointe, sur la même maquette, avec ζ dans l'ordre de grandeur de M28 (4 à 8, hypothèse).
- (c) **#56** : la propriété attendue est écrite une seule fois, avant l'essai. `macro` en propose le texte au critère 18.
- (d) **i_B** :
  - `tab:instruments` (l. 277) en confie la règle à `sec:finances_publiques`, mais la prime relève de `monnaie` ;
  - à fixer : rapport à i_CB, prime nulle ou mécanisme, date.
- (e) **Π^CB négatif et E^CB** (#26, points 1 et 2) :
  - ligne nommée ou règle de recapitalisation, et quel bloc la propose ;
  - effet sur l'identité B − M^G.
- (f) **Phase 7 (C25)** : souscription primaire et achats décidés de la banque centrale (19a-BC, 19b-banque).
- (g) **M^G\* et réserves** : chaque impôt draine des réserves ; l'effet du niveau de M^G\* sur Res et L^CB à la clôture (légende de `tab:leviers-cadre`, l. 2024).
- (h) **Dominance budgétaire** (pays joué, intérêts financés par le déficit) et divergence de C2 (`monnaie`, fiche 6 § 6.6, l. 1540 et 1550).
- (i) **Symbole de la dette** : `sec:menages` emploie déjà b pour « la dette publique nette détenue hors banque centrale en années de revenu hors intérêts » (l. 1546).

### 1.5 Ce que la fiche ne tranche pas, et questions ouvertes

**Hors du périmètre**
- **Défaut, restructuration, prime souveraine endogène, plafond indicatif** (v1.5, `eq:spread` l. 1223, `eq:default` l. 1528, plafond l. 1539 à 1541) : J6, `monnaie`.
- **Avances au Trésor, monétisation, billets** : absents du socle (ADR 0005, point 7) ; instabilité 2.
- **Dette en devise, tarifs** : J5.
- **Composition de la dépense et effets d'offre** (investissement public, éducation, santé, capital public ; v1.5 l. 1472 à 1480) : aucun levier d'offre au socle (M28 ; #37, ouverte jusqu'au J7).
- **Recettes multiples de la v1.5** (l. 1452 à 1470) :
  - fiscalité de la consommation : renvoyée au catalogue des leviers du J4 (fiche 5, Q11) ;
  - capitation, capacité administrative et courbe de Laffer : décrites au § 3 comme éléments de l'option A, leur retrait est motivé.
- **Entreprises publiques, nationalisation** : J7.
- **Strates de ménages** : fiche 5, variante D, J4.
- **Calibration** : J3. Les bandes du test zéro sont confirmées avec O1 avant l'essai (M19).

**Questions ouvertes à instruire**
- **Q1 — Règle budgétaire de référence.** Options à instruire :
  - **A (v1.5)** :
    - facteur des achats `eq:fiscrule` (l. 1513 à 1518) ;
    - recettes (l. 1457 à 1470) ;
    - contrainte `eq:gbc` et dynamique `eq:debtdyn` (l. 1500 à 1503) ;
    - taux apparent `eq:iapp` (l. 1484 à 1490) ;
    - placement (l. 1520 à 1527).
  - **B (v2.0)**, branche active de D1 : `tax_rule=True`, `fiscal_rule=False` (`archive/faits_mesures_G_K.md` l. 11) :
    - multiplicateur des impôts sur le revenu (`policies.py` l. 73 à 96) ;
    - émission vers une encaisse égale à `gov_cash_ratio` × PIB annuel (`model.py` l. 1215, `gov_cash_ratio` = 0,04 par défaut, l. 201) ;
    - placement aux ménages, puis à la banque dans sa limite (l. 1220 à 1244).
  - **Nouvelles** :
    - reprise intégrale de la charge d'intérêts (« T9 », fiche 6 § 3.L, l. 934) ;
    - réaction de Bohn (fiche 6 § 6.6) ;
    - instrument ancré sur l'activité (finance fonctionnelle, Lerner, 1943) ;
    - dépense et taux d'imposition fixés, forme des modèles SIM et PC de Godley et Lavoie (2007), lus par reproduction.
- **Q2 — Instrument qui porte le résultat** : dépense, taux d'imposition des ménages ou transferts (critères 4 et 5).
- **Q3 — Fermeture du niveau d'activité** (#44, avec la fiche 8 ; critère 6).
- **Q4 — Charge d'intérêts** (C23, C37 ; critère 9).
- **Q5 — Durée de la dette** (C24 ; critère 10).
- **Q6 — Encaisse M^G\* et contrôle de caisse** (#26, point 3 ; P2 ; critère 11).
- **Q7 — Ordre des paiements de l'État et parts non payées** (#26, point 1 ; critère 12).
- **Q8 — Assiettes et phases des impôts et transferts** : T_H sur WB_t (phase 4), sur YD_{t−1} ou autre ; cotisations ; allocations ; T_F selon la fiche 6 (critères 2 et 14).
- **Q9 — Phase 7 et taux des titres** (C25 ; i_B avec `monnaie` ; critère 13).
- **Q10 — Forme du plan de dépense.** Trois formes candidates :
  - part du PIB passé, prolongée par Γ^e ;
  - volume indexé ;
  - autre.

  Sous M24 (g), un plan en u.m. a une élasticité de −1 du volume au prix du pas. La gratuité de la sur-commande est à traiter (#53 ; critère 17 (e)).
- **Q11 — Règle de référence et leviers du joueur** (pays joué ou non joué), sans drapeau de mode (critère 19).
- **Q12 — Restitution** : dette brute ou nette ; soldes ; charge d'intérêts (critères 5 et 17).

### 1.6 Conditions et issues reçues : traitement

Chaque élément listé par #73 est **retenu**, **écarté** ou **transmis**, avec sa raison. Les éléments que les fiches décidées ont transmis à la fiche 9 sans figurer dans #73 suivent, sous la ligne de séparation.

| Élément | Source | Traitement | Où | Raison |
|---|---|---|---|---|
| C23, règle face à la charge d'intérêts | Fiche 5 § 6.3 (`menages.md` l. 1222) | Retenu | Critère 9 (a) | Elle fixe le signe de long terme du canal rentier (Auclert, 2017, p. 17, lu par `monnaie`) |
| C24, durée de la dette | Fiche 5 § 6.3 (l. 1223) ; ADR 0005, § Conséquences (l. 89) | Retenu | Critère 10 | Variante instruite ; si elle est retenue, la décision cite M22 (l. 548) |
| C25, ordre de la phase 7 sous B_H ≡ 0 | Fiche 5 § 6.3 (l. 1224) | Retenu, avec les fiches 7 et 8 | Critère 13 | L'ordre de la phase 7 reste « à fixer par leurs fiches » (l. 535). La variante de Tobin est transmise au J6 |
| C36, gain statique et stationnarité de l'action intégrale | Fiche 6 § 6.3 (`investissement.md` l. 1408 à 1413) ; rédaction de M28 (l. 1849) | Retenu comme mesure conjointe ; la règle de taux reste à la fiche 8 | Critères 8 (d) et 9 (c) | M28 : « côté monétaire, C36 se juge avec la règle de la fiche 9 » |
| C37, qui paie le surcroît d'intérêts | Fiche 6 § 6.6 (l. 1531 à 1541) | Retenu (exigence) | Critère 9 (b) | Sans reprise budgétaire, aucun ζ testé ne tient C36 (fiche 6 § 5 et § 6.6, maquettes) |
| Règle visant B/PIB sans surdétermination | Fiche 6 § 3.E (l. 783 et 784) | Retenu | Critères 4 (b) et 5 | Identité de la dette (§ 1, point 1) |
| Grandeurs lues par le bloc 5 ; hypothèses provisoires | Fiche 5, critère 10 (`menages.md` l. 188) ; `sec:menages` l. 1542 | Retenu | Critère 14 | La fiche 5 a écrit ses formes symboliques pour que la fiche 9 ne la réécrive pas |
| #26, point 1 : perte de la banque centrale non payée | #26 | Retenu côté État ; transmis à la fiche 8 côté banque centrale (E^CB, recapitalisation) | Critère 12 (c) ; point (e) du § 1.4 | Répartition décidée par P13 : point 1 → fiches 8 et 9 |
| #26, point 3 : règle de M^G\* | #26 ; renvoi du mainteneur du 02/10/2026 | Retenu | Critère 11 | L'illustration du point 3 est reproduite (5,69 à 25,80 ans, commande au compte rendu) |
| P2 : notation de M^G\* | Décision du 03/10/2026 ; commentaire sur #26 | Retenu | Critères 11 (d) et 21 | La marque ∗ (cible) et « stationnaire » (barre) se cumulent sans explication (`CONVENTIONS.md` § 5.2 ; l. 502, 2064, 2410) |
| #44, variable de fermeture du niveau d'activité | #44 et ses commentaires | Retenu pour les variantes budgétaires ; fermeture déclarée avec la fiche 8 | Critère 6 | P14 ; #44 se ferme à la n° 4 bis (P16 (a)) |
| #56, propriété attendue avant l'essai | #56 | Retenu comme critère partagé : texte commun de `monnaie` et `macro` au critère 15 de la fiche 8 | Critère 18 | #56 demande une propriété écrite par `monnaie` et `macro` avant l'essai |
| — | — | — | — | — |
| Insuffisance de dépôts pour la ligne 7 | Fiche 5 § 9.8 (l. 1978) ; `sec:menages` l. 1441 | Retenu | Critère 12 (d) | Le traitement compatible avec le socle est une ligne nommée du bloc 9 |
| Gratuité de la sur-commande (#53) | Fiche 2 § 7 (`production.md` l. 914) ; fiche 5, condition 9 de `jeu` (`menages.md` l. 1468) | Retenu | Critère 17 (e) | « Soit supprimée, soit rendue visible et coûteuse (fiche 9, J4) » |
| Assiette et date de T_F | Fiche 6 § 9.8 (`investissement.md` l. 2291) | Retenu | Critère 14 (b) | Contrat de la fiche 6 (F3, F4) |
| Dépendance de B/PIB à π̄ (C30) | Fiche 6 § 6.3 (l. 1397) | Retenu (mesure) | Critère 5 (d) | Renvoi explicite à la fiche 9 |
| #26, point 2 : E^CB constant en niveau | #26 ; P13 (point 2 → #72) | Transmis à la fiche 8 ; la fiche 9 porte E^CB dans son identité | Critère 5 (b) ; point (e) du § 1.4 | Décision de P13 |
| Allocations de chômage, cotisations | l. 977 | Retenu comme options de Tr et de T_H | Critère 14 (e) | Renvoi de `sec:travail` |
| Capital public, effets d'offre de la dépense | Fiche 6, critère 10 (a) ; #37 | Écarté au socle ; transmis au J7 | § 1.5 | M28 : aucun levier d'offre au socle |
| Fiscalité de la consommation | Fiche 5, Q11 | Écartée du socle ; transmise au catalogue du J4 | § 1.5 | Amendement de la fiche 5, Q11 |
| Avances au Trésor ; prime et défaut | ADR 0005, point 7 ; v1.5 l. 1223, 1528 | Écartés du socle ; transmis à J5 et J6 (`monnaie`) | § 1.5 | Instruments absents (M22) ; instabilité 2 |

## 2. Critères d'évaluation, écrits avant l'instruction

**Statut** : proposés par `macro` le 04/10/2026, **validés par le mainteneur le 04/10/2026**, avec les amendements ci-dessous avec ceux des fiches 7 et 8 (P14), avant tout commit d'instruction (jalon 1 de #73). La liste est fermée : elle ne se déplace pas après observation (`docs/exigences.md` § 2.5). Un amendement adopté avant l'instruction se consigne sous le tableau.

Correspondance avec le gabarit :

| Critère du gabarit | Critère de la fiche |
|---|---|
| 1 | 1 |
| 2 | 4, 5 et 7 |
| 3 | 8 |
| 4 | 20 |
| 5 | 17 |
| 6 | 16 et 19 |

Critères propres au bloc : 2, 3, 6, 9 à 15, 18, 21, 22 et 23.

**Exigences** (elles peuvent écarter une option) :
- 1 à 3 ;
- 4 (a) à (c) ;
- 5 (a) à (c) ;
- 6 ;
- 7 ;
- 8 (a) à (d), pour le rayon spectral ;
- 9 (a) à (c) ;
- 10 (a) et (b) ;
- 11 (a) à (c) ;
- 12 ; 13 ; 14 ; 15 ; 16 ;
- 17 (b) et (e) ;
- 18 au J4 ;
- 19 (sans historique, état caché ni drapeau) ;
- 20 (sans itération) ;
- 21 et 23.

**Mesures** (elles décrivent sans écarter) :
- 4 (d) et 5 (d) ;
- 8 : période et demi-vie, et (e) ;
- 9 (d) ; 10 (c) ;
- 11 (d), qui est une lecture soumise au mainteneur ;
- 17 (a), (c), (d), (f), (g) et (h) ;
- 18 à la fiche ;
- 19 et 20 (décomptes) ;
- 22.

| N° | Critère | Ce qui est attendu (seuil ou forme du verdict) | Par quoi on le vérifie | Qui | Quand |
|---|---|---|---|---|---|
| 1 | Cohérence stock-flux (gabarit 1 ; `macro`) — **exigence** | (a) **Lignes proposées par le bloc** : 2 (G = p_t·v_{G,t}, phase 5, après les blocs 4 et 2 ; État −, entreprises « courant » +) ; 6 (Tr) et 7 (T_H, T_F), en phase 6 ; 11a à 11c (intérêts payés, phase 6 ; 11a nulle) ; 19a (montant émis en phase 7, réparti entre souscripteurs selon l'ordre du critère 13). **Propriétaire des lignes 19a, à trancher par le mainteneur (choix à M33)** : (A8) le bloc 9 propose les trois lignes 19a, la part s_CB étant écrite par le bloc 8 en phase 1 et la banque retirée de la phase 7 — recommandée par `monnaie` et `macro` ; **modification** (`temps_comptabilite.md:838`, ADR 0009 l. 84 : décision citant M22 et M29, ADR d'architecture) ; (variante) chaque détenteur propose sa part, le bloc 9 publie le besoin, ordre État → banque centrale → banque fixé par les fiches — **interprétation**, note à la table de la fiche 1. La propriété de 19a-banque dans M31 reste conditionnelle. Reçue : ligne 16 (bloc 8, phase 8 (b)). Contrepartie : ligne 22 (noyau). Signatures de `tab:portes-monnaie` inchangées. Toute ligne ajoutée (part non payée, critère 12) est déclarée avec sa phase et sa signature : c'est un contrat partagé, donc une décision citant M22. (b) B et M^G ne varient que par leurs lignes ; aucun poste n'est obtenu par différence ; V_G = M^G − B est calculée par le stock et par les flux. (c) La contrainte budgétaire de l'État est écrite sur un pas : ΔB − ΔM^G = G + Tr + i_B B/n_a − T_H − T_F − Π^CB. (d) L'identité de la dette (§ 1, point 1), dérivée de `tab:matrice-bilans`, est écrite et contrôlée sur le cas à la main | Matrice des flux de l'option, en tableau. **Cas à la main sur un pas** : dépense publique +10 %, souscription primaire d'un montant décidé par la banque centrale, reliquat par la banque ; lignes 2, 6, 7, 11b, 11c, 16, 19a, 20 et 22 ; B, M^G, Res ; V_G par le stock et par les flux. Si une table change : `uv run python outils/verifier_matrices.py --strict <copie>`, sortie citée avant et après | `macro` ; `monnaie` (19a, 11c, 16) | fiche ; J3 (identités, ε = 1e−12 × S, M22) |
| 2 | Contrats hérités, phases et lectures (§ 1.1 ; ADR 0005, 0008, 0009 ; `macro` ; `monnaie` pour (d)) — **exigence** | (a) Le plan de dépense de la phase 2 ne lit que l'ouverture et la phase 1 (ni plan de la phase 2, ni revenu du pas). (b) La ligne 2 est proposée en phase 5, après les blocs 4 et 2, sur v_{G,t} (M24 (g)) ; le bloc ne lit ni C ni I du pas pour la proposer. (c) **Phase 6 sans ordre interne** : T_H, T_F, Tr et les intérêts se calculent sur l'ouverture, les phases 1 à 5 et les taux de la phase 1. Une assiette qui lirait une ligne de la phase 6 (intérêts reçus, dividendes) exige un ordre interne de la phase 6, donc une décision citant M22 et un ADR. (d) **Phase 7** : le besoin réalisé se lit sur les positions exécutées des phases 5 et 6, avec Π^CB de la phase 1 (l. 495) ; l'ordre interne (critère 13) est déclaré pour report dans `tab:phases` (l. 535). (e) Une variable d'état assise sur un flux prend le montant exécuté ; elle est écrite en phase 9 si nécessaire (M29). (f) Les dates d'effet des trois leviers de `tab:leviers-cadre` sont confirmées, ou une révision est proposée. (g) Chaque taux annuel est classé selon l'ADR 0008, I.2. (h) La matrice des lectures reste triangulaire | Tableau phase → lit / écrit, par option ; triangularité vérifiée à la main | `macro` ; `monnaie` ((d)) | fiche ; J2 (test de triangularité de l'ordonnanceur) |
| 3 | Relevé des lignes de `tab:matrice-flux` (critère d'acceptation de #73 ; `macro`) — **exigence** | Chacune des **28 lignes** reçoit : le bloc qui la propose et sa phase, concordante avec la colonne « Lignes » de `tab:phases` ; ou « contrepartie de règlement » (17, 20, 22) ; ou « montant nul au socle », avec la décision qui le fixe (11a, 19a-ménages, 19b-ménages : M27). **Verdict** : zéro ligne sans bloc qui la propose ; zéro ligne à deux propriétaires. Les lignes dont le propriétaire relève des fiches 7 et 8 (9, 10, 12, 13, 15, 16, 19b-banque, 21 ; la souscription des lignes 19a-banque et 19a-BC) sont reprises de M31 et M32, ou signalées « en attente » avec la fiche qui les tient | Tableau au § 9 de la fiche. Décompte des lignes par `uv run python outils/verifier_matrices.py --strict` (28) ; lecture de la colonne « Lignes » de `tab:phases` (l. 528 à 537). Commandes et sorties citées | `macro` ; `monnaie` (lignes des blocs 7 et 8) | fiche, § 9, après M31 à M33 (jalon 4 de #73) |
| 4 | État stationnaire en forme fermée, sans surdétermination (gabarit 2 ; fiche 6 § 3.E ; `macro`) — **exigence** pour (a) à (c), **mesure** pour (d) | (a) **Trajectoire de référence** des fiches 3 à 6 : volumes en hausse de γ = (1 + g)^{1/n_a} − 1 par pas, prix de (1 + π̄)^{1/n_a} − 1, nominal Γ̄. Chaque grandeur du bloc a sa valeur stationnaire en forme fermée, sans simulation : G/PIB, Tr/PIB, taux d'imposition apparents, solde primaire, solde public, charge d'intérêts brute et nette, dette (critère 5), M^G\*/PIB (critère 11), B_CB/B (avec la fiche 8). Chaque variable d'état a sa valeur stationnaire, d'où se déduit l'état initial résolu, sans préparation. (b) **Comptage** : tableau « équation stationnaire → grandeur qu'elle détermine » pour le socle (blocs 2 à 9). Il comprend le supermultiplicateur (fiche 6 § 3.E, l. 775), l'identité de la dette, la condition de fermeture (critère 6), les ancres de la règle budgétaire (G/PIB, taux d'imposition, transferts, cible de dette ou de solde) et r̄ (fiche 8). **Verdict** : autant d'ancres que d'inconnues. Aucune grandeur ancrée deux fois : viser à la fois un taux d'impôt et B/PIB surdétermine l'état (fiche 6, l. 784). Aucune ancre manquante : une règle sur ΔB ou sur le solde sans ancre de niveau laisse un continuum. L'identité de Domar (§ 1, point 2) est montrée redondante (loi de Walras) et n'est pas comptée comme une équation de plus. (c) **Indépendance envers n_a** : les dépendances par n_a(Γ̄ − 1) (3,9802 %, 3,9671 % et 3,9620 % à n_a = 4, 12 et 52, g = π̄ = 2 %) et par le facteur de fenêtre sont déclarées et chiffrées ; toute autre est écrite avec la condition qui la supprime. (d) **Dépendance à π̄**, chiffrée à π̄ = π\* ∈ {0 ; 2 % ; 10 %}. La non-superneutralité est déclarée (avec C15 de la fiche 8) | Calcul à la main dans la fiche ; script d'état stationnaire de la branche n° 4 bis (P16 (a)). **Au J3** : un pas sans choc depuis l'état résolu laisse les variables d'état du bloc sur leur trajectoire à 1e−10 près en relatif (seuil reconduit) ; ratios du script égaux à ceux du moteur à t = 0 à 1e−9 près (ADR 0005, point 20) | `macro` ; `monnaie` ((b) pour r̄ ; (d) pour C15) | fiche ; n° 4 bis ; J3 |
| 5 | Ratio dette publique / PIB stationnaire (critère de passage de J1, M19 ; `macro`) — **exigence** pour (a) à (c), **mesure** pour (d) | (a) **Définition publiée**. Numérateurs possibles :<br>– dette brute B = B_H + B_Bk + B_CB ;<br>– dette nette de l'encaisse, B − M^G ;<br>– dette consolidée de l'État et de la banque centrale, B − M^G − E^CB = B_H + B_Bk + Res − L^CB.<br>La fiche dit lequel est le ratio du critère de J1, lequel est restitué et lequel entre au test zéro. **Dénominateur** : PIB nominal (§ 1.2). **Unité** : années de PIB. **Fenêtre au test zéro** : stock d'ouverture / (12 × PIB du pas) (M22, lecture (e)). **Fenêtre à la restitution** : stock de clôture / somme des 12 derniers PIB, avec un facteur de fenêtre de 1,0216 à π̄ = 2 % et 1,0638 à 10 % (n_a = 12), et de 1,0250 et 1,0203 à n_a = 4 et 52 (π̄ = 2 %). **Choix** : numérateur du test zéro et du critère de J1 (M19) : dette consolidée B − M^G − E^CB = B_H + B_Bk + Res − L^CB (égale à B − M^G sous E^CB_0 = 0) ; indicateur montré au joueur : dette brute, fin du mois, en % du PIB des 12 derniers mois, à une décimale ; en infobulle, dette nette de l'encaisse et part détenue par la banque centrale ; la dette consolidée n'est restituée que dans la fiche détaillée. Le ratio du test zéro (stock d'ouverture / 12 × PIB du pas) n'est jamais affiché à côté du ratio restitué : le facteur de fenêtre (1,0216 à 2 %, 1,0638 à 10 %) ferait voir deux dettes différentes. La bande de ±0,02 année de PIB (critère 15) porte sur la dette consolidée. (b) **Forme fermée**, tirée de l'identité du § 1 : (B − M^G)/(12 PIB) = ν_H·YD^HS/PIB − (L − D_F)/(12 PIB) + (E^Bk + E^CB)/(12 PIB). Chaque terme est renvoyé à sa fiche (5, 6, 7, 8). (c) **Valeurs publiées** à π̄ = π\* ∈ {0 ; 2 % ; 10 %} et n_a ∈ {4 ; 12 ; 52}, avec le solde stationnaire (Domar) ; la fiche dit quel paramètre fixe le ratio. (d) **Dépendance à π̄** chiffrée : la condition C30 en donne déjà +0,287 année de PIB entre 2 % et 10 %, par le seul côté des entreprises. Pour mémoire, la v1.5 rapporte une première cible de dette rapportée par erreur à 52 fois le PIB annuel (l. 1518, R) : l'unité de la cible se vérifie | Calcul à la main ; le script de la n° 4 bis publie le ratio (M19), ses valeurs égales à celles de la fiche aux chiffres publiés | `macro` ; `monnaie` (E^CB, B_CB) | fiche ; n° 4 bis (critère de J1) ; J3 |
| 6 | Fermeture du niveau d'activité (#44, avec la fiche 8 ; `macro`, `monnaie`, `jeu` pour (d)) — **exigence** | (a) **Au moins deux fermetures instruites** :<br>– (i) **monétaire** : r̄ résolu (condition C3), la règle budgétaire ne visant aucune grandeur d'activité ;<br>– (ii) **budgétaire** : la règle budgétaire porte l'action intégrale sans fuite sur l'écart d'inflation (ou de niveau des prix) et la règle de taux a un r\* paramètre sans action intégrale ; la règle budgétaire porte alors C2, ce qui rouvre M25 quant au porteur de C2. Une réponse budgétaire *proportionnelle* à l'écart d'activité (stabilisateur) est compatible avec (i) : elle laisse G/PIB à son paramètre à l'état stationnaire. Une action intégrale budgétaire sur l'écart d'activité n'est pas une fermeture : sous la verticale de M25, U = U^eq tient dans tout état stationnaire quelle que soit π̄ (maquette de `monnaie` du 04/10/2026 : racine unitaire, arrivée fonction du gain budgétaire ; π̄ ≠ π\* si r\* est un paramètre). Les deux lectures de ϱ̄_L (l. 1865) sont deux inversions de calibration de (i) : elles fixent l'état initial, non la grandeur qui se déplace après un choc permanent. (ii) instruite pour mémoire, non admissible pour un pays joué (avis concordants de `macro` et `monnaie`) ; la retenir rouvre C2 (décision citant M25, sans ADR, qualification d'`architect`).<br>S'y ajoutent les deux lectures de ϱ̄_L (l. 1865) : « taux réel stationnaire posé en paramètre, la dépense publique initiale étant résolue », ou « taux réel résolu à part de la dépense publique dans le PIB donnée ». (b) **Une seule action intégrale par condition stationnaire.** Les conditions stationnaires indépendantes sont π̄ = π\* (ancre nominale) et l'égalité de la demande à y = pr(1 − U^eq)N^pa (une équation en r̄, G/PIB…). U = U^eq n'en est pas une de plus. Deux actions intégrales sur π̄ = π\*, ou une action intégrale sur l'activité, laissent un continuum (r̄, G/PIB) choisi par l'histoire et les gains. **Verdict** : rang plein du comptage du critère 4 (b), et, sur la maquette conjointe, le critère commun des vitesses (critère 7) tenu dans les branches ×0,5 et ×2 de chaque gain, avec ses trois chocs. Le choc de dépense seul ne suffit pas (dans la maquette de `monnaie`, le cumul « C2 + action intégrale budgétaire sur l'inflation » est de plus instable quand les deux gains sont ×2). (c) La fermeture est déclarée avec la fiche 8, à M32 et M33 ; #44 se ferme avec le script de la n° 4 bis. (d) **Persistance**, critère de `jeu` (commentaire de #44 ; `sec:menages` l. 1564), reconduit : après une hausse de la dépense publique ou des transferts aux tours 1 à 12, l'écart de production revient sous la moitié de son pic en **au plus 60 tours**, sous la fermeture retenue | Comptage du critère 4 ; formes fermées. Pour (d), maquette conjointe (blocs 2 à 6 décidés, règle de la fiche 9, règle de taux de la fiche 8), commande et sortie citées, puis scénario au J3 | `macro` ; `monnaie` ; `jeu` ((d)) ; mainteneur | fiche, avec la fiche 8 ; M32-M33 ; n° 4 bis ; J3 ((d)) |
| 7 | Aucune vitesse d'ajustement ne détermine l'état d'arrivée (`docs/exigences.md` § 2.7 ; `macro`) — **exigence** | (a) Ni les gains de réaction de la règle budgétaire, ni les vitesses, ni la durée du pas n'apparaissent dans les formes fermées des critères 4 et 5. **Cas à examiner explicitement** :<br>– (i) **v1.5**, `eq:fiscrule` (l. 1513 à 1518) : facteur proportionnel des achats sur b\* − b, φ_b = 0,3 ; l'écart stationnaire à b\* dépend-il de φ_b ?<br>– (ii) **v2.0**, `update_taxes` (`policies.py` l. 73 à 96 ; actif dans D1, `tax_rule=True`, faits l. 11) : le déficit visé est le déficit de croissance moins 0,20 × l'écart de dette nette (`tax_debt_feedback`, `model.py` l. 297), à la vitesse `tax_adjust_speed` (l. 298) ; l'arrivée n'est exacte que si la croissance estimée (l. 86, lissée et écrêtée) égale la croissance réalisée, à vérifier ;<br>– (iii) **règle de Bohn** : la part reprise du surcroît d'intérêts, φ_B/(g − i + φ_B), est une hypothèse de `monnaie` (fiche 6 § 6.6, l. 1490), à établir ;<br>– (iv) **reprise T9**, sans vitesse.<br>Toute dépendance subsistante est écrite et chiffrée pour un gain divisé et multiplié par 2, avec la condition qui la supprime (terme de tendance, comme à la l. 617). (b) Aucun intégrateur sans ancre (critère 4 (b)) | Calcul à la main. Sur la maquette conjointe (A4), puis au J3, dans chaque branche où une vitesse ou un gain est ×0,5 et ×2 (λ ≤ n_a) : (i) **point fixe** résolu, identique entre branches à 1e−6 près en relatif, avec π̄ = π\* ; (ii) **module dominant < 1**, hors racine nominale et hors état inerte déclaré, aucun n'entrant dans un ratio testé ; (iii) **arrivée simulée** après chacun de trois chocs — dépense publique +1 % aux tours 1 à 12 ; marche de π\* de +1 point ; π^e +1 point au tour 0 — : écart relatif de chaque ratio au point fixe de sa branche, et entre branches, d'au plus **1e−6 après H = max(720 ; 20 demi-vies de la racine dominante mesurée) pas**, H déclaré avant l'essai ; (iv) après une dépense publique +1 % permanente, arrivée au point fixe déplacé à moins de 1e−3 en au plus 20 demi-vies (C36 (ii-b), rédaction de M28). Le choc « dépense publique » est un déplacement de l'ancre de dépense de la règle de référence, ou du levier, défini une fois pour les fiches 6, 8 et 9. L'amendement de la fiche 6 (2 160 pas) reste en vigueur. Lieu d'exécution des simulations à horizon H (CI, job séparé ou hors CI, sortie publiée) fixé au plan de J3 (`architect` : au plafond de 52/12 ms par pays-pas, H = 12 640 pas coûte 54,8 s par simulation) | `macro` | fiche ; J3 |
| 8 | Stabilité (gabarit 3 ; `macro` ; `monnaie` pour (d) et (e)) — **exigence** pour (a) à (d) quant au rayon spectral, **mesure** pour la période, la demi-vie et (e) | (a) **Instabilités connues** (`archive/faits_mesures_G_K.md` l. 225 à 243), non réintroduites sans fait nouveau :<br>– n° 2 : avances au Trésor sans intérêt ;<br>– n° 3 : coupon de consolidation au taux du moment, pour toute variante de durée (critère 10) ;<br>– n° 5 : dividende de trésorerie sans règle fiscale (v2.0 : `treasury_rebate_speed`, `model.py` l. 203, interdit avec `tax_rule`, l. 379 et 380) ;<br>– n° 4 : estimateur de r\* sans ancre, si la fermeture lit un taux ;<br>– n° 15 : un plafond produit un cycle (v1.5, facteur écrêté à [0,6 ; 1,6], l. 1515 ; v2.0, exécution des dépenses `rhoG` écrêtée à [0,2 ; 1], `model.py` l. 1244) ;<br>– n° 16.<br>Résultats de maquette v3 discutés (fiche 6 § 6.6, maquette de `monnaie` ; ce ne sont pas des faits de la première tentative) : une cible intégrale de B/PIB est explosive pour tous les ζ testés ; une règle de Bohn localement stable manque l'arrivée dans deux cas sur quatre ; T9 suffit. (b) **Boucle propre** (dette et règle), revenus privés et taux exogènes : modules strictement inférieurs à 1 à la calibration et pour chaque gain multiplié par 0,5 et par 2 ; demi-vie et période publiées. (c) **Boucle conjointe avec les blocs 2 à 6** (N1 à N7, T2 à T4, P1 à P3, H2 à H6, S-ζ et F), taux exogène : rayon spectral strictement inférieur à 1 à la calibration (exigence) ; aux gains ×0,5 et ×2, module, demi-vie et période publiés (mesure) ; θ_H effectif sous la règle retenue (critère 14). (d) **Boucle complète avec la règle de taux de la fiche 8** : C36 (critère 9 (c)). (e) Le couple « règle de taux – règle budgétaire » est situé dans la classification de Leeper (1991) en politiques actives et passives (cité par `monnaie`, fiche 6 § 6.6, résumé lu) | Faits § 6 à 8, puis `tab:instabilites`. Valeurs propres calculées à la main ou par `uv run python`, commande et sortie citées | `macro` ; `monnaie` ((d), (e)) | fiche ; J3 |
| 9 | Charge d'intérêts : C23, C37 et C36 (fiches 5 et 6 ; `macro`, `monnaie`, `jeu` pour (d)) — **exigence** pour (a) à (c), **mesure** pour (d) | (a) **C23** : la règle de référence déclare sa réponse à la charge d'intérêts (forme, délai en tours, part reprise à fréquence nulle), et le signe de long terme du canal rentier qui en résulte (`sec:menages` l. 1546). (b) **C37** : la règle de référence (test zéro, pays non joués) reprend aux agents privés, à fréquence nulle, le surcroît d'intérêts sur B qu'entraîne une hausse durable du taux. Elle doit garantir que C36 (i) tient, tous canaux réunis, et que l'arrivée existe après G +1 % permanent. (c) **C36**, rédaction de M28 (`investissement.md` l. 1849) :<br>– (i) gain statique de la demande totale au taux réel strictement négatif ;<br>– (ii-a) r̄ et π̄ résolus par point fixe à 1e−6 près en relatif dans chaque branche ×0,5 et ×2 de toutes les vitesses, avec π̄ = π\* ;<br>– (ii-b) arrivée simulée après G +1 % permanent, à moins de 1e−3 en relatif, en au plus 20 demi-vies de la racine dominante ;<br>– (iii) module dominant inférieur à 1, hors racine nominale et hors état inerte déclaré, **et** (ii-b) satisfait.<br>C36 est mesurée à la fiche sur maquette, avec ζ de 4 à 8 (hypothèse de M28), puis au J3 sur le moteur. (d) **Régime « intérêts financés par le déficit »** (pays joué) : déclaré comme dominance budgétaire (Leeper, 1991), non comme référence ; ses conséquences (gain positif de la demande au taux, divergence de C2) sont chiffrées sur la maquette ; sa disponibilité pour le joueur est soumise à `jeu` et au mainteneur | Maquette conjointe (fiches 2 à 6 décidées, règle de la fiche 9, règle de taux de la fiche 8), commandes et sorties citées ; au J3, test C36 de la fiche 6 (§ 9.6). Une seule maquette conjointe, versionnée au compte rendu, sert aux critères 6 (d), 11, 12, 15 et 16 de la fiche 8 et aux critères 6, 8 (c) et (d), 9 et 18 de cette fiche. | `macro` ; `monnaie` ; `jeu` ((d)) | fiche, avec la fiche 8 ; M32-M33 ; J3 |
| 10 | Durée de la dette : C24 (fiche 5 ; ADR 0005, § Conséquences ; `macro`, `monnaie`) — **exigence** pour (a) et (b), **mesure** pour (c) | (a) **Variante de référence** : toute la dette au taux de la dernière date de décision (M22 ; l. 548). (b) **Au moins une variante** avec une part à taux fixe ou une maturité moyenne (v1.5, `eq:iapp`, l. 1484 à 1490 : taux apparent à mémoire, fraction refinancée 1/T̄ plus déficit/B, dette consolidée avec la banque centrale). Pour chaque variante :<br>– le contrat qu'elle rouvre (décision citant M22 ; lignes 11a à 11c ; sortie de `verifier_matrices.py`) ;<br>– ses variables d'état : un taux apparent agrégé, de valeur stationnaire i_B sous taux constant, sans historique de cohortes ;<br>– son effet sur la vitesse du canal rentier (C24) et sur C36 ;<br>– l'examen de l'instabilité n° 3.<br>(c) La part détenue par la banque centrale « se reprice » immédiatement (v1.5, l. 1493) : frontière avec la fiche 8, mesurée | Formes fermées ; maquette pour (b), commande et sortie citées | `macro` ; `monnaie` | fiche ; M33 |
| 11 | Encaisse du Trésor M^G\* (#26, point 3 ; P2 ; ADR 0005, point 13 ; `macro`) — **exigence** pour (a) à (c), **mesure** pour (d) et (e) | (a) **Une règle de M^G\*** qui donne un ratio M^G\*/PIB stationnaire : option sans paramètre : M^G\*_t = paiements bruts exécutés du pas (G_t + Tr_t + i_B B_t/n_a), lus en phase 7 ; option à paramètre : m × paiements bruts, m ∈ ]0 ; 1] déclaré. Une encaisse de niveau fixe est écartée sauf fait nouveau : sous croissance nominale, la dépense de la phase 5 finit par la dépasser. L'illustration de #26 est reproduite : rationnement après 5,69 ans (croissance nominale de 4 %, dépense égale à 80 % des paiements bruts) à 25,80 ans (2 %, 60 %). La règle ne lit que des grandeurs disponibles en phase 7. (b) **Contrôle de caisse inactif à l'état stationnaire, marge chiffrée.** M^G_t = M^G\*_{t−1} couvre les paiements qui précèdent les recettes. Avec M^G\*_t = m × P_t (P : paiements bruts du pas), deux lectures du contrôle dans la phase 6, sans ordre interne, sont à instruire :<br>– (i) **net par phase** : m ≥ Γ̄ × max{s_G ; 1 − T/P}, s_G étant la part de G dans P ; à g = π̄ = 2 % et n_a = 12, Γ̄ − 1 = 0,3306 % ;<br>– (ii) **brut, paiements avant recettes** : m ≥ Γ̄ > 1, ce qui contredit la borne de la l. 502 (« n'excède pas les paiements bruts d'un pas ») et demande une décision citant M22.<br>La lecture (i) est la seule compatible avec une phase sans ordre interne ; elle s'écrit dans `sec:cadre-caisse` pour tous les payeurs (fiche 5 § 9.8). Sous m = 1, marge 1 − Γ̄ s_G publiée ; une hausse de dépense d'un tour au suivant supérieure à 1/s_G − 1 est rationnée au premier tour (critère 12 (b)).<br>(c) **Contrat partagé** : la l. 502 et la l. 2064 disent que M^G\* « n'est pas un paramètre ». La fiche déclare si sa règle introduit un paramètre du bloc ; `architect` qualifie l'effet sur l'ADR 0005 (point 13). Avis de `monnaie` : m = 1 est une interprétation du point 13 ; m libre en est une modification. **Qualification d'`architect`** : m = 1 est une **interprétation** (annotation datée de l'ADR 0005, point 13) ; m libre : deux lectures de la l. 2064, le mainteneur tranche ; m > 1 est une **modification**. Contrôle de caisse : la lecture nette est une **interprétation à deux conditions** — première condition, la banque est exclue (découvert intra-pas, l. 485, ADR 0005, point 10) ; seconde condition, la contrainte nette est tenue par le plan du payeur en phase 2, le noyau ne faisant qu'une vérification de fin de phase ; sinon **modification** (décision citant M22 et M29, ADR d'architecture). Règle de M^G\* et lecture du contrôle de caisse décidées ensemble, à M33 (**à trancher par le mainteneur**). (d) **P2**, deux lectures :<br>– (i) garder M^{G\*}, marque de cible cohérente avec une encaisse visée à chaque pas, renommer « encaisse stationnaire » en « encaisse visée » et l'expliquer dans `tab:symboles` (l. 2410) ;<br>– (ii) noter la valeur stationnaire par la barre.<br>Avis au § 5. (e) Effet de M^G\* sur les réserves : une hausse de M^G\* de x réduit Res − L^CB de x à la clôture, à B_CB et E^CB donnés (identité A9 ; légende de `tab:leviers-cadre`, l. 2024). | Forme fermée ; cas à la main sur 24 tours de croissance nominale ; au J3, aucun rationnement sur 720 pas | `macro` ; `monnaie` ((e)) ; `architect` ((c)) ; `docwriter` ((d), dans la section) | fiche ; M33 ; J3 |
| 12 | Ordre des paiements de l'État et parts non payées (#26, point 1 ; fiche 5 § 9.8 ; ADR 0005, points 10, 12 et 13 ; `macro`, `monnaie` pour (b) et (c)) — **exigence** | (a) **Ordre de priorité déclaré** : ligne 2 (phase 5) ; lignes 6, 11b et 11c (phase 6) ; ligne 16 négative (phase 8 (b)). (b) **Placement raté** (limite de détention de la banque, C22 de la fiche 7) : M^G clôt sous M^G\*. La fiche dit quelle dépense du tour suivant est rationnée et par quel mécanisme, par exemple un plafond du plan sur l'encaisse d'ouverture, sur le modèle du budget des ménages ; le signal précède d'un tour (l. 502). (c) **#26, point 1, côté État** : montrer à la main que sous α l'émission compte −Π^CB, calculé en phase 1, si bien qu'une perte de la banque centrale est couverte sauf placement raté. Dans ce cas, la part non versée est une ligne nommée (versement rationné, E^CB réduit) ou une règle de recapitalisation, décidée avec la fiche 8. (d) **Impôt non recouvré** (fiche 5 § 9.8 ; entreprises, D_F ≥ 0) : ligne nommée du bloc 9, sans créance fiscale, instrument absent. (e) Aucun découvert implicite, aucune avance, aucun intérêt impayé capitalisé dans le principal (pratique de la v1.5, l. 1522). (f) Chaque ligne nouvelle passe par une décision citant M22 et une sortie de `verifier_matrices.py --strict` avant et après (`cmp`) ; toutes sont inactives à l'état stationnaire, marge chiffrée | Cas à la main, postes après chaque phase : (i) placement raté de moitié sur un tour ; (ii) perte de la banque centrale égale à deux fois M^G, avec la condition de Π^CB ≥ 0 qu'elle viole (fiche 8, critère 2 (b)), combinée à un placement raté (sinon l'émission couvre la perte) ; (iii) impôt des ménages supérieur à leurs dépôts | `macro` ; `monnaie` ((b), (c)) ; `architect` ((f)) | fiche ; J3 ou J4 (scénarios adverses) |
| 13 | Phase 7, émission et placement (C25 ; frontière dette publique ; `macro`, `monnaie`) — **exigence** | (a) **C25, ordre interne** : besoin de l'État, puis souscription primaire et achats décidés de la banque centrale, puis reliquat de la banque (19a-banque = besoin − 19a-BC ; C19). La ligne 19b n'est jamais en acheteur passif. La Q5 de la fiche 5 est sans objet (B_H ≡ 0). La variante de Tobin est transmise au J6. Propriétaire unique de chaque ligne 19a déclaré (critère 3). **Propriétaire des lignes 19a, à trancher par le mainteneur (choix à M33)** : (A8) le bloc 9 propose les trois lignes 19a, la part s_CB étant écrite par le bloc 8 en phase 1 et la banque retirée de la phase 7 (s_CB ∈ [0 ; 1] contrainte de domaine déclarée, jamais un écrêtage ; limite C22 éventuelle et part refusée du scénario publiées par la banque à l'ouverture ; conditions de `macro`) — recommandée par `monnaie` et `macro` ; **modification** (`temps_comptabilite.md:838`, ADR 0009 l. 84 : décision citant M22 et M29, ADR d'architecture) ; (variante) chaque détenteur propose sa part, le bloc 9 publie le besoin, ordre État → banque centrale → banque fixé par les fiches — **interprétation**, note à la table de la fiche 1. La propriété de 19a-banque dans M31 reste conditionnelle. (b) La formule d'émission des l. 499 et 500 est reprise, ou une révision est proposée par une décision citant M22. (c) **i_B** (prime : `monnaie`). Règle déclarée parmi :<br>– (i) i_B ≡ i_CB du tour, grandeur dérivée : aucune variable d'état, aucun siège du bloc 9 en phase 1, « dernière date de décision » = phase 1 du tour, prime nulle déclarée ;<br>– (ii) i_B = i_CB + écart constant, paramètre avec son motif ;<br>– (iii) i_B = i_CB d'ouverture, variable d'état.<br>Pour chacune : délai du premier flux des lignes 11b et 11c (0 sous (i), 1 sous (iii) ; `tab:leviers-cadre`) ; position par rapport au corridor, i_res ≤ i_B ≤ i_CB, déclarée (cohérence avec une future règle de portefeuille, J6) ; signe de Π^CB (fiche 8, critère 2 (b)). La prime endogène (v1.5 `eq:spread`, l. 1223) relève du J6. Option (β), le bloc 9 écrit i_B en phase 1 : **modification** (cycle bloc 8 → 9 → 8 en phase 1 ; décision citant M22, M29 et M30, ADR d'architecture). Qualifications d'`architect` : (i) est une **interprétation**, `tab:phases` inchangée, à condition d'être déclarée une seule fois dans `sec:finances_publiques` comme identité de notation du socle, sans label `eq:` ni équation exécutée, tout lecteur lisant i_CB ; (iii) contredit probablement la l. 483 (hypothèse à vérifier). Recommandation commune de `macro` et `monnaie` : (i). Choix à M33, **à trancher par le mainteneur**. (d) La limite de détention de la banque (C22), si la fiche 7 la retient, et sa conséquence (critère 12 (b)). (e) Report dans `tab:phases`, ligne 7, sans cycle | Tableau de la phase 7 (qui lit, qui écrit, quelle ligne) ; triangularité | `macro` ; `monnaie` | fiche, avec les fiches 7 et 8 ; M31 à M33 |
| 14 | Grandeurs lues par les blocs 5 et 6 (fiche 5, critère 10 ; fiche 6 § 9.8 ; `macro`) — **exigence** | (a) **Tableau des grandeurs lues**, chacune avec sa phase et sa date :<br>– par le bloc 5 : T_H (ligne 7), Tr (ligne 6), i_B (ligne 11a, nulle), ligne 19a-ménages (nulle) ;<br>– par le bloc 6 : G (ligne 2, phase 5) et T_F (ligne 7).<br>Les formes symboliques de H7, de F3 et de F4 sont conservées : la fiche 9 choisit ses règles sans réécrire les fiches 5 et 6. (b) **Impôt des entreprises** (fiche 6 § 9.8, l. 2291) : assiette avec la ligne 8 comptable ; T_F tombe sur Div_F, jamais sur l'investissement ; rattrapage au tour n + 1 ; assiette calculable sans lire la phase 6. (c) **Hypothèses provisoires remplacées** (fiche 5, critère 10 (c)) : la boucle conjointe de `sec:menages` (l. 1542) est « sans impôts ni transferts », avec θ_H = 0,8 ou 1. La fiche publie θ_H effectif sous sa règle et la part m_G de la propension totale m (fiche 5, critère 6 ; réserve 3 de la fiche 2), puis refait, ou fait refaire, le rayon de la boucle conjointe. (d) Aucune anticipation ricardienne (l. 1638), sauf option déclarée. (e) Allocations de chômage et cotisations (l. 977) : options de Tr et de T_H, avec leur assiette et leur phase | Tableau (bloc, ligne, phase, date) ; maquette conjointe pour (c) | `macro` | fiche |
| 15 | Test zéro des ratios du bloc (`docs/exigences.md` § 2.6 ; O1 ; `macro`) — **exigence**, mesurée au J3 | Sur 60 ans (720 pas) sans choc depuis l'état résolu, pour plusieurs graines, la moyenne par blocs de 5 ans (60 pas) de chaque ratio reste dans sa bande. **Bandes proposées**, à confirmer avec O1 avant l'essai (M19) :<br>– dette publique / PIB (numérateur du critère 5) : **±0,02 année de PIB**, en absolu, parce que c'est une différence de stocks (critère 5 (b)) ;<br>– solde public / PIB sur 12 tours : ±0,2 point ;<br>– M^G\*/PIB : ±2 % en relatif ;<br>– B_CB/B : ±1 point, bande commune avec la fiche 8.<br>**Aucune part non payée** ni rationnement de la dépense sur les 720 pas. B_H/V_H est sans objet (B_H ≡ 0). Pour mémoire, sans valeur de référence :<br>– la v1.5 rapporte une dette passée de 0,61 à 0,04 en 60 ans sans règle, et de 0,40 à 0,45 avec `eq:fiscrule` (l. 1518, R) ;<br>– la v2.0 rapporte une dette publique nette de 62,4225 % du PIB dans le contrôle de F3 (faits § 8, R).<br>Toute dérive depuis l'état résolu est un défaut | Au stade de la fiche, le préalable (critère 4) ; au J3, test zéro du socle | `macro` ; mainteneur (bandes) | J3 |
| 16 | Bornes (gabarit 6 ; #38, lecture (ii) ; `CONVENTIONS.md` § 2.4 ; `macro`) — **exigence** | (a) **Chaque borne est classée.** M^G ≥ 0 est une contrainte de conservation (sans avances). G^plan ≥ 0, Tr ≥ 0 et un taux d'imposition dans [0 ; 1[ sont des conditions déclarées, jamais des écrêtages. Un plafond du plan de dépense sur l'encaisse (critère 12 (b)) est une borne à seuil libre dont le seuil est une base (lecture (i) de la fiche 5, § 9.2). Exemples de la première tentative à classer :<br>– v1.5 : facteur écrêté à [0,6 ; 1,6] (l. 1515) ;<br>– v2.0 : multiplicateur d'impôt dans [0 ; 3] (`model.py` l. 296 ; `policies.py` l. 93) ; taux d'impôt au plus 0,90 (`policies.py` l. 32) ; croissance estimée dans [−0,10 ; 0,20] (l. 86) ; exécution des dépenses dans [0,2 ; 1] (`model.py` l. 1244) ; résultat de la banque centrale tronqué à ses valeurs positives (l. 1208), écarté par M22 (d).<br>(b) Un mécanisme est préféré à une borne. (c) **Instabilité 15** : aucune borne active à l'état stationnaire ni dans les scénarios O2 (dépense publique +1 % et +5 %, taux d'imposition +1 point). Scénarios adverses : placement raté de moitié pendant 12 tours ; dépense doublée pendant 12 tours (#53). Une borne activée cesse de l'être **au plus tard 12 tours après la fin du choc**, sans réactivation (seuil reconduit) | Décompte et classement des bornes par option ; cas à la main ; scénarios au J3 ou au J4 | `macro` ; mainteneur (seuil de (c)) | fiche ; J3 ou J4 |
| 17 | Lisibilité pour le joueur (gabarit 5 ; `macro`, à soumettre à `jeu`) — **exigence** pour (b) et (e), **mesure** pour (a), (c), (d), (f), (g) et (h) | (a) **Indicateurs au tour**, chacun avec définition, unité, dénominateur et fenêtre : dette brute et nette / PIB ; soldes primaire et public / PIB (12 tours) ; charge d'intérêts nette / PIB et i_B ; émission du tour par souscripteur ; encaisse en tours de paiements ; part de la dette détenue par la banque centrale ; dépense demandée et exécutée ; parts non payées. Les niveaux normaux sont publiés par le script de la n° 4 bis, avec le facteur de fenêtre d'un stock en u.m. (1,0216 à 2 %). **Indicateur de soutenabilité** (avis de `jeu`, définition de `macro`) : solde primaire stabilisant, défini comme i_B B/n_a − Π^CB − (Γ^e − 1)(B − M^G) par pas (égal à [i/n_a − (Γ^e − 1)](B − M^G) sous i_B = i_res = i_CB et E^CB = 0), en part du PIB sur 12 tours, et écart au solde primaire réalisé ; écart i_B − croissance nominale annuelle, sur 12 tours. Le signe de r − g est un point contesté (critère 22). (b) **Délais en tours entiers** :<br>– du levier au premier flux : délai 0 (`tab:leviers-cadre`) ;<br>– vers les ménages et les entreprises : fiches 5 et 6 (budget au tour n + 1 ; dividendes au tour n) ;<br>– puis vers le solde et la dette ;<br>– du taux directeur à la charge d'intérêts (lignes 11b, 11c, 16) : délai 0.<br>La contrepartie est visible le même tour ; aucun effet plus rapide que le tour sans contrepartie. (c) Tableau levier → indicateur → délai → contrepartie, pour les trois leviers et pour le taux directeur vu du budget. (d) **Ampleur** : effet d'une hausse d'un point du taux d'imposition des ménages et d'une dépense publique +1 % et +5 % pendant 12 tours sur le solde, la dette et la production, perceptible à l'échelle d'une partie. **Seuils de `jeu`** (mesure, avant l'essai) : (d1) taux d'imposition des ménages +1 point : solde public / PIB (12 tours) en hausse d'au moins 0,2 point au tour 12, écart de production d'au moins 0,1 % avant le tour 12 ; (d2) dépense publique +1 % pendant 12 tours : écart maximal de production d'au moins 0,1 % ; +5 % : d'au moins 0,5 % ; (d3) dépense publique +5 % pendant 12 tours : dette / PIB restituée en hausse d'au moins 0,5 point au tour 12, et toujours au-dessus du contrôle au tour 60 en configuration de pays joué (aucun effacement gratuit de la dette) ; sous la règle, le tour où l'écart repasse sous la moitié de son maximum est publié. (e) **Gratuité de la sur-commande** (#53 ; `production.md` l. 914 ; `menages.md` l. 1468) : la part non servie de la dépense est soit supprimée, soit rendue visible et coûteuse ; la fiche propose le mécanisme, `jeu` le juge, essai au J4. (f) Dominance budgétaire (critère 9 (d)) : lisible si l'indicateur de soutenabilité de (a) et la décomposition du revenu des ménages par source sont restitués (avis de `jeu`). (g) Signes contre-intuitifs déclarés : hausse de taux qui accroît le revenu des ménages ; changement de cible. (h) **Perceptibilité à l'échelle d'une partie** (mesure ; avis de `jeu`, accepté par `macro` et `monnaie`), définie avant l'essai : (i) au moins un indicateur du tableau du tour s'écarte du contrôle apparié d'au moins **deux crans d'affichage** (0,2 point pour un taux, un glissement ou un ratio affiché en % à une décimale ; 0,2 % pour un niveau) dans les **12 tours** qui suivent la décision ; (ii) le pic de l'écart survient au plus tard au **tour 24** ; (iii) toute dynamique de demi-vie supérieure à **60 tours** est déclarée, avec l'écart résiduel qu'elle laisse au tour 60 sur le glissement et sur la production. Un écart résiduel supérieur à un cran au tour 60 est signalé à `jeu` comme transition non attribuable. | Tableau du § 9, « Interfaces ». Exemple daté à la main : dépense publique +1 % aux tours 1 à 12, avec G, émission, M^G, solde, dette / PIB et production aux tours 1, 2, 3, 4, 9, 13, 14, 18 et 24. Avis de `jeu` (§ 7) ; au J4, scénario apparié (O2) | `jeu` ; `macro` (exemple daté) | fiche ; J4 |
| 18 | Signe net d'une hausse de taux (#56) — **critère partagé, écrit une seule fois au critère 15 de la fiche 8** (texte commun de `macro` et `monnaie`) — **mesure** à la fiche, **exigence** au J4 | La fiche 9 fournit la règle budgétaire de référence (C37), la règle de i_B et la configuration de pays joué (critère 19). Pour chaque règle candidate, elle publie P1 et P2, et la configuration de pays joué du critère 15 de la fiche 8, sur la maquette conjointe, avec la part du surcroît d'intérêts reprise à fréquence nulle (critère 9 (a)). La propriété ne se modifie qu'à la fiche 8, par un amendement commun adopté avant l'essai *[31/12/2026 : texte d'essai et dette élevée, fiche 8, § 9.6, P730 à P732.]* | Maquette conjointe ; scénario apparié au J4 | `macro` ; `monnaie` | fiche (mesure) ; J4 (exigence) |
| 19 | Simplicité, empreinte sur l'état, déterminisme, leviers sans drapeau (gabarit 6 et rubrique 9 ; principe de simplicité ; `macro`, `jeu` pour les leviers) — **mesure** (décompte) et **exigence** (sans historique, état caché ni drapeau) | **Décompte** par option : paramètres, bornes, variables d'état, lignes et phases touchées. Chaque élément est justifié ; chaque variable d'état a son unité et sa valeur stationnaire. **Aucun historique ni état caché** : `update_taxes` lit les quatre dernières semaines d'un historique (`policies.py` l. 82 et 83) et un `getattr` avec valeur par défaut (l. 86), ce qui est exclu (ADR 0002). **Une seule règle par mécanisme** : `fiscal_rule`, `tax_rule`, `fiscal_on_net_debt` et `treasury_redeem_all` (`model.py` l. 202, 206, 249 et 294) ne sont pas repris comme drapeaux. **Règle de référence et leviers du joueur** : le joueur fixe directement la dépense, le taux d'imposition des ménages et les transferts ; « suivre la règle » est une **valeur de chaque levier**, non un drapeau de mode, et la prescription de la règle est restituée à chaque tour (comme le taux indiqué par la règle, fiche 8, C9). La partie commence sur la règle, depuis l'état résolu. L'unité de chaque levier est telle qu'un levier inchangé laisse l'état stationnaire (part du PIB tendanciel ou volume indexé, Q10). Quand le joueur ne suit pas la règle, le surcroît d'intérêts est financé par le déficit ; c'est déclaré et restitué (critère 9 (d), critère 17 (f)). Avis de `jeu` : préférence pour cette forme. La règle de référence agit par ses instruments déclarés ; un levier fixé par le joueur sort de la règle pour cet instrument, et les conséquences (par exemple le surcroît d'intérêts financé par le déficit sous T9 si le taux d'imposition est fixé) sont restituées. (exigence) un levier inchangé laisse l'état stationnaire ; un plan de dépense en u.m. fixe est écarté. « Le joueur peut la désactiver » (v1.5, l. 1518) n'est pas repris comme drapeau ; la forme est soumise à `jeu`. Aucun tirage, ou un tirage par la graine du pays, déclaré | Tableau de décompte ; liste des variables d'état | `macro` ; `jeu` (leviers) | fiche ; J2 (reprise exacte) |
| 20 | Coût de calcul (gabarit 4 ; invariant 3 ; `macro`) — **exigence** (aucune itération) et **mesure** (décompte) | Aucune itération ni optimisation à chaque pas (ADR 0002). Un placement qui ferait monter le taux « jusqu'à équilibre » (v1.5, l. 1525) est écarté ou écrit en forme fermée. Décompte des opérations par pas. **Part indicative proposée** : 0,48 ms par pays-pas, celle des blocs 2 à 6 ((52/12 − 0,5)/8) | Décompte dans la fiche ; au J3, `tests/invariants/test_budget.py` | `macro` ; `audit` | fiche ; J3 |
| 21 | Notation (`CONVENTIONS.md` § 5.2 ; décision du 02/10/2026 sur #23 ; `macro`) — **exigence** | Chaque symbole a un seul sens ; aucune collision avec les indices réservés (c, j, k, h, t ; s, ℓ, u) ni avec `tab:symboles`. **Déjà pris** : S, s, m, A, β, θ_H, r, G (dépense et marque de secteur), T_H, T_F, T^e_F. Le symbole du ratio de dette est harmonisé avec le b de `sec:menages` (l. 1546), sur la dette consolidée, numérateur du canal rentier (le b de la l. 1546, « dette publique nette détenue hors banque centrale », omet Res − L^CB) : précision de définition d'une section décidée, rédigée par `docwriter`, approuvée par le mainteneur. M^G\* suit la lecture retenue de P2 (critère 11 (d)). Un taux d'imposition, un gain de réaction et une cible de dette reçoivent des symboles vérifiés par `grep -c -F` sur le `.tex`, sortie citée | Liste des symboles confrontée à `tab:symboles` | `macro` ; `docwriter` (section) | fiche ; section proposée |
| 22 | Calibrabilité et faits établis (`macro`) — **mesure** | Les paramètres se calibrent sur des ordres de grandeur établis, chacun avec sa source retrouvée et sa date : dette publique / PIB, solde, charge d'intérêts, G/PIB, transferts/PIB, taux de prélèvement, encaisse du Trésor en mois de dépense. Statistiques publiques à retrouver ; aucune configuration n'est associée à un pays réel. Points **contestés**, séparés : multiplicateur budgétaire ; signe de r − g. **Sources**, existence vérifiée, **non lues à ce jalon** :<br>– Domar (1944), *American Economic Review* 34, 798-827 ;<br>– Lerner (1943), « Functional Finance and the Federal Debt », *Social Research* 10 (pages non vérifiées, 38-51 ou 38-57 selon les sources) ;<br>– Blanchard (2019), *American Economic Review* 109(4), 1197-1229.<br>Lues par `monnaie` (fiche 6 § 6.6), en résumé seulement, non lues par `macro` :<br>– Bohn (1998), *Quarterly Journal of Economics* 113(3), 949-963 ;<br>– Leeper (1991), *Journal of Monetary Economics* 27(1), 129-147.<br>Godley et Lavoie (2007), chap. 3 et 4 (secteur public des modèles SIM et PC), connus par les reproductions `sfcr` déjà citées dans la spécification, livre non lu. Blanchard (1990), cité par la v1.5 (l. 1507), n'a pas été retrouvé à ce jalon. Un résultat de la v1.5 ou de la v2.0 n'est pas un fait établi | Sources citées ; « non trouvée » le cas échéant | `macro` | fiche ; J3 (calibration) |
| 23 | Remesure des faits de la première tentative (décision P1 du 03/10/2026 ; `CONTEXT.md` ; `macro`) — **exigence** de procédure | (a) Chaque fait cité porte son statut ; les faits établis sur D1 ne sont pas remesurables. (b) Toute remesure (statut V) passe par un script d'`outils/` qui exécute le prototype dans un processus séparé, jamais par import (invariant 4). Le script est revu par `audit` (circuit 3), avec ses critères écrits avant l'essai et son verdict publié même défavorable. (c) Un fait V sur le prototype v2.0 reste un fait de la première tentative. (d) Les lectures de code (L) citent fichier et ligne, avec la branche active et les coefficients effectifs. Dans D1 : `tax_rule=True`, `fiscal_rule=False`, `treasury_redeem_all=True` (faits l. 11). Les valeurs dans D1 de `tax_debt_feedback`, `tax_adjust_speed`, `gov_cash_ratio`, `b_target` et `phi_Bbank` ne sont pas établies par la synthèse. Les chiffres du prototype de la v1.5 sont rapportés (R) | Liste des faits et statuts ; commande, sortie et commit de chaque script | `macro` ; `coder` ; `audit` | fiche (jalon 2) |

### Amendements adoptés

Décisions du mainteneur du 04/10/2026, prises avant l'instruction, sur les questions des experts (validation groupée des critères des fiches 7, 8 et 9, P14) :

- **Critères** : la liste est validée telle qu'amendée par la relecture croisée du 04/10/2026 (avis de `macro`, `monnaie` et `jeu` ; qualifications d'`architect`), avec la nature de chaque critère (exigence ou mesure) ; les seuils reconduits et les seuils de `jeu` sont adoptés.
- **Options marquées « à trancher par le mainteneur » au choix M31 à M33** (propriétaire des lignes 19a, règle de i_B, règle de M^{G*} et lecture du contrôle de caisse, forme de E^CB) : instruites telles qu'écrites, avec leur qualification (interprétation ou modification) ; elles se décident aux décisions de fiche, non à cette validation.
- **Critère 18 (#56)** : renvoi au critère 15 de la fiche 8, dont la branche (A) de référence est la règle de taux en vigueur plus un écart d'un point à la prescription.

## 3. Options

*Rédigé par `macro` (expert pilote), 04/10/2026, sur l'état `3edff4e` (branche `claude/j1-monnaie-etat`, PR #77). Les numéros de ligne de la spécification renvoient à `docs/specification/nations_et_marches.tex` à cet état. Les numéros de ligne de la v1.5 renvoient à `archive/v1.5/Nations_et_Marches_v1_5.tex`.*

### 3.0 Conventions, maquette conjointe, mesures et littérature

**Découpage par question** (gabarit § 3).
- Les options A (v1.5) et B (v2.0) sont instruites en entier.
- Sur Q5 à Q10 et Q12, les contrats hérités (M22 à M31) ne laissent qu'une forme compatible, à une lecture près chacune. Cette forme est instruite une fois, comme socle commun (§ 3.N).
- Les options nouvelles diffèrent sur Q1 à Q4 (règle de référence, instrument, fermeture, charge d'intérêts) et sur Q8 pour l'assiette de T_H. Il y en a six :
  - **C** : reprise réelle T9, en quatre variantes d'assiette : C-WB, C-Y, C-Yhi, C-HS ;
  - **D** : rappel proportionnel de la dette (forme de Bohn), ajouté à C ou seul ;
  - **E** : leviers tenus, forme SIM/PC de Godley et Lavoie. C'est le « pays joué » des fiches 6 et 8 ;
  - **F** : fermeture budgétaire sur le taux neutre (nouvelle) ;
  - **L** : finance fonctionnelle (Lerner), instruite par argument ;
  - **V** : variante de durée de la dette, à taux apparent ; elle se combine avec C.

**Maquette conjointe unique** (critère 11 de la fiche 8 ; critères 6, 8 (c) et (d), 9 et 18 de cette fiche).
- Fichier : `m9.py`, extension de la maquette indépendante de `macro` pour la fiche 8 (`maquette_f8_macro/m.py`), copiée dans le bloc-notes de la session (`…/scratchpad/maquette_f9/`). Empreinte : `sha256sum m9.py`, début `cbe8da70131a4464`.
- Avec les paramètres par défaut, m9.py reproduit m.py à 9,7e−14 près en relatif sur 300 pas, dans trois réglages (`cmp_m.py`). C'est donc le même code pour les fiches 8 et 9 ; les options du bloc 9 s'activent par paramètre.
- Elle exécute les équations décidées :
  - N1 à N11, T1 à T6, P1 à P4, H2 à H7, S1 à S7, F1 à F4 ;
  - l'option C de M31 (fiche 7) et l'option C de la fiche 8 (a_π = 0,5, k_I = 0,25 par an, λ_e = 0,2 par an) ;
  - le cadre : émission en position α, Π^CB, registre de 13 niveaux, π\*_t.
- Bloc 9, commun à toutes les options :
  - plan de dépense en volume indexé sur la production potentielle : G^plan_t = P_{t−1}(1 + π\*^pas)·s_G·ŷ_t ;
  - T_F = Tr = 0 ;
  - M^G\* égale aux paiements bruts du pas (m = 1) ;
  - A8 avec une part s_CB de la banque centrale (0 sauf mention) ;
  - i_B = i_res = i_CB ; E^CB_0 = 0.
- Calibration indicative :
  - celle de `tab:calibration`, avec ζ = 4 (variante 8), ϖ_L = 2 %, ϖ_D = 1 %, ϑ = 0,10, g = 2 %, g_N = 0,5 %, τ = 0,25 ;
  - r̄ = 1 % (Fisher), état initial résolu en lecture (1) de #44 : r̄ donné, s_G résolu.
- **Contrôles**, sur 10 réglages × 3 cibles (`chk9.py`) :
  - un pas depuis l'état résolu laisse l'état normalisé inchangé à 3,6e−15 près ;
  - E^Bk calculé par le stock et par les flux coïncide à 3,1e−15 près ; E^CB = 0 à 5,6e−17 près (s_CB = 0). Avec s_CB ∈ {0,25 ; 0,5 ; 1}, π̄ ∈ {0 ; 2 ; 10 %}, G +10 % au tour 1 et 24 pas : |E^CB|/B ≤ 1,2e−16 (`c58.py`), après correction du diagnostic de `m9.py:209` (C58).
- **Méthode spectrale** : celle de la fiche 8 (§ 3.0). Les deux régimes de T4 sont linéarisés séparément, la racine nominale est retirée, et les états inertes de chaque option sont retirés.
- Coût : 22,1 µs par pas pour la maquette entière, sous C-Y ; 21,0 µs sous F (`ratios.py`).

**Mesures exécutées** (04/10/2026). Commandes : `cd …/scratchpad/maquette_f9 && /home/user/projet_macro/.venv/bin/python <script>`, avec l'interpréteur du `.venv` du projet, le même que `uv run python`.

| Script | Objet |
|---|---|
| `chk9.py` | Stationnarité et identités, 30 cas |
| `tab.py` | Gain statique, Δr̄, racines du critère 13, assiettes C |
| `decomp.py`, `decomp2.py` | Décomposition de la dépendance à π̄ (§ 3.Q) |
| `tab2.py` | Rayons, #56, palier, options A, B, C, D, E, V |
| `tab3.py` | φ\*, gain et arrivée sous D |
| `tabF.py`, `simF.py`, `arr9.py` | Option F ; chocs permanents ; taux tenu long |
| `jeu9.py` | Seuils de `jeu`, θ_H, arrivée |
| `hs.py`, `grid.py`, `final_hs.py` | Option C-HS : critère 13, grille, ratios, scénarios |
| `ratios.py`, `uniq.py`, `main9.py`, `cmp_m.py` | Ratios stationnaires, unicité de r̄, cas à la main, concordance des maquettes |

Aucune mesure n'a été recalculée par un autre agent. Toutes sont des **résultats de modèle**, sans statut de fait.

**Littérature.**
- *Retrouvée, contenu lu par résumé seulement* :
  - H. Bohn, « The Behavior of U.S. Public Debt and Deficits », *QJE* 113(3), 1998, p. 949-963. Le résumé, retrouvé par moteur de recherche (PDF bloqué par le proxy, deux miroirs essayés), dit : « the primary surplus is an increasing function of the debt-GDP ratio », sur 1916-1995. Cela soutient la *forme* de l'option D, pas une valeur de pente.
  - E. M. Leeper (1991), *JME* 27(1), p. 129-147 : lu par `monnaie` en résumé (fiche 6 § 6.6), non lu par `macro`.
- *Existence vérifiée, non lus* :
  - M. Feldstein, « Inflation, Income Taxes, and the Rate of Interest: A Theoretical Analysis », *AER* 66(5), 1976, p. 809-830 (le non-neutralisme d'un impôt sur les intérêts nominaux) ;
  - Domar (1944) ; Lerner (1943) ; Blanchard (2019) (critère 22).
- *Lus par reproduction* : Godley et Lavoie (2007), chap. 3 (SIM), par la reproduction `sfcr` déjà citée dans `sec:menages`.
- *Ce que la littérature permet de conclure* :
  - la forme « surplus primaire croissant avec la dette » est documentée empiriquement (Bohn) ;
  - le non-neutralisme d'un impôt sur intérêts nominaux est une identité arithmétique, montrée ici (§ 3.Q) sans appui de littérature lue.
- *Ce qu'elle ne permet pas* : calibrer φ_b, ni départager les assiettes.

**Statut des faits de la première tentative** (critère 23).

| Fait | Statut |
|---|---|
| D1 : `tax_rule=True`, `fiscal_rule=False`, `treasury_redeem_all=True` (faits l. 11) | S+O |
| Dette 0,61 → 0,04 sans règle ; 0,40 à 0,45 avec `eq:fiscrule` (v1.5, l. 1518) | R |
| Dette publique nette de 62,4225 % du PIB (F3) ; monétisation, 293,0506 % (faits l. 277) | R |
| Lectures de `policies.py` l. 25-96 et de `model.py` l. 195-210, 288-300, 375-382, 508, 1200-1250, 1400 | L, le 04/10/2026 |

Aucune remesure V n'a été faite.

### 3.A Option A — v1.5

1. **Source exacte.** Dans `archive/v1.5/Nations_et_Marches_v1_5.tex`, § `sec:etat` :
   - recettes (l. 1457 à 1470) et capacité administrative (l. 1471) ;
   - `eq:iapp` (l. 1484 à 1490) ;
   - `eq:gbc` et `eq:debtdyn` (l. 1500 à 1503) ;
   - `eq:fiscrule` (l. 1513 à 1518) ;
   - placement v1.2 et trésorerie v0.9 (l. 1520 à 1527) ;
   - `eq:default` et plafond indicatif (l. 1528 à 1541).
2. **Équations.**
   - Facteur des achats : φ^fisc_t = clip(1 + φ_b(b\* − b_t), 0,6, 1,6), avec φ_b = 0,3 et b\* = 0,6 (*choix de conception*). Il multiplie les achats, l'investissement public et les minima.
   - Recettes : impôts du travail par strate, du capital distribué, des sociétés, TVA, tarifs, capitation, le tout multiplié par ε^adm(1 − ε^ev τ̄²), forme de Laffer (*approchée*).
   - Taux apparent : i^app_{t+1} = (1 − θ_t) i^app_t + θ_t i^B_t, avec θ = 1/T̄ + déficit⁺/B (*approchée*).
   - Contrainte budgétaire : `eq:gbc` (*dérivée*).
   - Placement : « le taux monte jusqu'à équilibre » ; rationnement ρ^G = min(1, T^disp/D^prev) ; intérêts impayés capitalisés (l. 1522).
   - **Forme retenue sur la maquette**, déclarée : G^plan multiplié par 1 + φ_A(b̄ − b_t), sans écrêtage (inactif près de l'état stationnaire), sans T9, avec b_t la dette nette d'ouverture sur 12 × le PIB potentiel au prix attendu. La cible b\* est remplacée par la valeur résolue b̄ : sinon l'état initial n'est pas stationnaire.
3. **État stationnaire impliqué.**
   - Avec b\* ≠ b̄, le facteur stationnaire vaut 1 + φ_b(b\* − b̄) ≠ 1. L'écart stationnaire à b\* dépend donc de φ_b (critère 7 (a) (i)). La dette reste fixée par les normes privées (identité du § 1), b\* n'est pas atteinte, et G/PIB porte l'écart.
   - En v3, la seule lecture stationnaire est b\* = b̄. Mais après tout choc permanent (marche de π\*, G +1 %), l'arrivée dépend encore de φ_A : continuum par le gain, comme sous D (§ 3.D-3).
4. **Comportement mesuré.**
   - R (v1.5, l. 1518) : dette 0,61 → 0,04 en 60 ans sans règle, 0,40 à 0,45 avec elle ; une première version rapportait la cible à 52 fois le PIB annuel.
   - Maquette (`tab2.py`), rayon dans les deux régimes :

     | φ_A | π̄ = 0 | 2 % | 10 % |
     |---|---|---|---|
     | 0,15 | 0,999033 | 1,005479 | 1,018550 |
     | 0,3 | 0,998371 | **1,003214** | 1,017313 |
     | 0,6 | 0,997472 | 0,999366 | 1,014580 |

   - #56 (A) à 2 % : P_36 > P_36^réf (+0,201 / +0,165 / +0,097 %), signe inversé.
   - Taux tenu un point bas : glissement −0,220 / −0,144 / −0,021 au tour 120, signe inversé (critère 10 (b) (ii) de la fiche 8).
   - **La règle de la v1.5, à sa pente d'origine, est instable dans la boucle conjointe v3 à 2 % et à 10 %.** Un rappel par les achats ne reprend pas le surcroît d'intérêts à fréquence nulle (C37).
5. **Coût de calcul.** Négligeable pour le facteur et `eq:iapp`. Le placement « jusqu'à équilibre » est une itération par pas, exclue (critère 20). La capacité administrative et le terme de Laffer sont en forme fermée.
6. **Défauts connus.**
   - L'écrêtage [0,6 ; 1,6] est une borne à seuil libre (instabilité 15) ;
   - capitalisation des intérêts impayés (exclue, critère 12 (e)) ;
   - placement itératif ;
   - avances au Trésor dans T^disp (instabilité 2, exclue par M22) ;
   - prime et défaut : J6 ;
   - sans T9, C37 n'est pas tenue (mesure ci-dessus).
7. **Identités de bilan touchées.**
   - Lignes 2, 6, 7, 11a à 11c, 16 et 19a, comme le socle.
   - Les avances (ΔA^G) et la capitalisation créent un poste hors des portes de `tab:portes-monnaie` (ADR 0005, point 7) : incompatible sans décision citant M22.
   - Le rationnement ρ^G est une part non payée sans ligne nommée.
8. **Ce que le joueur en percevrait.**
   - Une dépense qui baisse quand la dette monte : lisible.
   - Mais la reprise passe par les achats, et non par l'impôt : un choc de taux devient expansionniste (signe inversé).
   - L'écrêtage fait un mur invisible. À soumettre à `jeu`.
9. **Empreinte sur l'état.**
   - Facteur : aucune variable d'état ; b_t se lit sur l'ouverture.
   - `eq:iapp` : une variable d'état i^app, de valeur stationnaire i_B (§ 3.V).
   - Le rationnement v0.9 exige T^disp, une prévision des recettes : un état caché à déclarer.

### 3.B Option B — v2.0 (branche active de D1 : `tax_rule=True`)

1. **Source exacte.**
   - `archive/v2.0/prototype/policies.py:73-96` (`update_taxes`) ; l. 30-32 (taux plafonnés à 0,90) ; l. 86 (croissance estimée, écrêtée dans [−0,10 ; 0,20]) ; l. 89 (déficit visé) ; l. 93-94 (multiplicateur écrêté dans [0 ; 3], vitesse).
   - `archive/v2.0/prototype/model.py` : l. 201 (`gov_cash_ratio` = 0,04) ; l. 202 (`treasury_redeem_all`) ; l. 297-298 (`tax_debt_feedback` = 0,20, `tax_adjust_speed` = 1 par an) ; l. 379-380 (interdiction du dividende de trésorerie sous `tax_rule`) ; l. 1208 (Π^CB tronqué) ; l. 1215 (encaisse visée = `gov_cash_ratio` × PIB) ; l. 1220-1244 (placement : ménages, puis banque dans sa limite, puis ρ^G écrêté dans [0,2 ; 1]) ; l. 1248 (rachat) ; l. 508 et 1400 (i_B = i_app ; i_B = i_cb + min(prime, prime_max)).
   - Statut L.
2. **Équations.**
   - Déficit visé : d\* = 52 (b\* − k)(1 − e^{−g_n/52}) − κ(b^net − (b\* − k)), avec κ = 0,20 par an.
   - Multiplicateur : x ← x + (1 − e^{−λ_τ/52})·[clip(x + (d − d\*)/base, 0, 3) − x], avec λ_τ = 1 par an.
   - Ces équations lisent les quatre dernières semaines d'un historique (l. 82-83) et un `getattr` avec valeur par défaut (l. 86).
   - **Forme v3 retenue sur la maquette**, déclarée :
     - τ_{t+1} = τ_t + (λ_τ/n_a)(d_t − d\*_t)/base_t, avec d\*_t = n_a(Γ^e − 1) b̄ − κ(b_t − b̄) ;
     - grandeurs rapportées au PIB potentiel du pas au prix attendu, assiette WB, sans T9 ;
     - sans historique ni écrêtage ;
     - Γ^e du moteur remplace la croissance estimée.
   - Statut : *choix de conception* (contrôleur PI sur la dette).
3. **État stationnaire impliqué.**
   - À l'arrêt, d = d\* ⇒ b̄ = b\* exactement, si Γ^e égale la croissance réalisée. Sous la v2.0, l'arrivée n'est exacte que si la croissance estimée (lissée et écrêtée, l. 86) égale la croissance réalisée : vérifié non exact hors de la trajectoire de référence (lecture, critère 7 (a) (ii)).
   - Comptage : B **ancre la dette** ; τ est son résultat. Le rang est plein avec r̄ résolu par la demande. Mais la dette dépend de π̄ (C30 : +0,287 année de PIB entre 2 et 10 %) : une cible réelle b̄ fixe alors le taux réel, et les deux dépendances se cumulent dans r̄ (mesure ci-dessous).
4. **Comportement mesuré.**
   - R (D1) : dette publique nette de 62,4225 % du PIB (contrôle F3). Coût de la monétisation sous barèmes figés (faits l. 277).
   - Maquette (`tab2.py`, `simF.py`), rayon dans les deux régimes, κ = 0,2 :

     | λ_τ | π̄ = 0 | 2 % | 10 % |
     |---|---|---|---|
     | 0,5 | 0,997082 | 0,997156 | 0,997261 |
     | 1 | 0,997080 | 0,997149 | 0,997244 |
     | 2 | 0,997079 | 0,997146 | 0,997235 |

     **Stable.** Ce n'est pas la cible intégrale de B/PIB « explosive pour tous les ζ » de la fiche 6 § 6.6 : la forme est PI sur la dette, via le déficit.
   - #56 à λ_τ = 1 : (A) écart cumulé −0,033 %, P_36 −0,228 % ; (B) P_120 −2,49 %, glissement −0,295.
   - Taux tenu −1 point : palier +0,302 au tour 120.
   - G +1 % permanent : glissement −0,011 au tour 60 ; Δi +0,075 point au tour 2 400 ; Δτ = +0,00279.
   - **Marche de π\* de 2 à 3 % : r̄ de Fisher passe de 1 % à −1,03 % au tour 2 400.** Le critère 13 est très loin.
5. **Coût de calcul.**
   - Forme v3 : quelques opérations par pas.
   - La v2.0 lit une moyenne sur quatre semaines d'historique, exclue par l'ADR 0002.
6. **Défauts connus.**
   - Historique et `getattr` (critère 19).
   - Quatre écrêtages : multiplicateur [0 ; 3], taux ≤ 0,90, croissance [−0,10 ; 0,20], ρ^G [0,2 ; 1] (instabilité 15).
   - Π^CB tronqué (écarté par M22 (d)).
   - Instabilité 5 évitée par l'interdiction croisée (l. 379-380).
   - Drapeaux `tax_rule`, `fiscal_rule`, `fiscal_on_net_debt`, `treasury_redeem_all`.
   - Encaisse en part du PIB annuel, au lieu des paiements du pas (critère 11 : une encaisse de 4 % du PIB annuel vaut à peu près ½ mois de PIB).
7. **Identités de bilan touchées.**
   - Lignes du socle.
   - Le placement aux ménages (B_H > 0) contredit M27 (B_H ≡ 0).
   - Le rachat (`redeem_public_debt`) est une ligne 19a négative.
   - Le rationnement ρ^G n'a pas de ligne nommée.
8. **Ce que le joueur en percevrait.**
   - Un multiplicateur d'impôt qui bouge sans levier du joueur : boîte noire.
   - Un choc de dépense presque sans effet sur l'inflation, l'impôt l'ayant compensé (glissement −0,011).
   - Une cible de dette qui fait bouger le taux réel de deux points par point de cible.
9. **Empreinte sur l'état.**
   - Une variable d'état τ (taux de prélèvement, sans dimension, de valeur stationnaire résolue).
   - La v2.0 ajoute un historique de quatre semaines et l'état `tax_scale`.

### 3.N Socle commun des options nouvelles (Q5 à Q10, Q12)

**N-1, Q9 : i_B et phase 7.**
- Recommandation commune, celle du § 2, critère 13 (c) : **(i) i_B ≡ i_CB**.
  - Grandeur dérivée, prime nulle déclarée, délai 0 des lignes 11b et 11c.
  - Position dans le corridor : i_res = i_B = i_CB.
  - Π^CB = i_CB(B_CB + L^CB − Res)/n_a ; sous E^CB_0 = 0, Π^CB = i_CB·M^G/n_a, négatif si i_CB < 0.
- Phase 7 sous A8 :
  - besoin de l'État (formule l. 497 à 500), puis 19a-BC = s_CB × besoin (s_CB écrit par le bloc 8 en phase 1), puis 19a-banque = reliquat (C19) ;
  - les trois lignes 19a sont proposées par le bloc 9 ;
  - 19b n'est jamais en acheteur passif ;
  - triangulaire : la phase 7 lit les phases 5 et 6 et Π^CB de la phase 1.
- Instruit, avis au § 5, non tranché.

**N-2, Q6 : M^G\*.**
- Option sans paramètre : **M^G\*_t = G_t + Tr_t + i_B B_t/n_a**, paiements bruts exécutés, lus en phase 7 (m = 1).
- M^G\*/(12 PIB) sous C-HS à n_a = 12 : 0,018282 / 0,018904 / 0,022857 à π̄ = 0 / 2 / 10 %. Valeurs à n_a = 4 et 52 au § 3.C-3.
- Contrôle de caisse en lecture nette, (i), marge 1 − Γ̄ max{s_G ; 1 − T/P} (où P désigne les paiements bruts du pas, critère 11) :

  | π̄ | 0 | 2 % | 10 % |
  |---|---|---|---|
  | Marge (C-HS) | **0,0037** | 0,0334 | 0,2061 |

  - À n_a = 4 et 52, à π̄ = 0 : 0,0019 et 0,0044.
  - Le contrôle est inactif à l'état stationnaire, mais **la marge plafonne la hausse de G d'un tour au suivant** à 1/(Γ̄ s_G) − 1.
  - À π̄ = 2 %, une dépense +5 % est rationnée au premier tour d'environ 1,5 % de G (1,05 × 0,9666 = 1,0149). À π̄ = 0, toute hausse au-delà de 0,37 % l'est.
  - Cas à la main (`main9.py`, G +10 %) : G/M^G d'ouverture = 1,0642, le plan serait rationné de 6 %.
  - La maquette n'exécute pas ce plafond ; les scénarios de `jeu` (§ 3.C-8) sont donc mesurés sans lui.
- Effet sur les réserves (critère 11 (e)) : sous E^CB = 0 et Res = 0, L^CB = M^G. Une hausse de M^G\* de x relève L^CB de x (cas à la main : L^CB = 0,281969 avec M^G = 0,316582 et B_CB = 0,034613).

**N-3, Q7 : ordre des paiements et parts non payées.**
- Ordre déclaré :
  1. **plan de dépense plafonné en phase 2 sur l'encaisse d'ouverture**, G^plan_t ≤ M^G_t. C'est une borne à seuil libre dont le seuil est une base, sur le modèle de H5 ;
  2. phase 6 : intérêts (11b, 11c) prioritaires, puis Tr ; la part de Tr non versée devient la ligne nommée « transferts non versés » ;
  3. ligne 16 négative en 8 (b), dernière ; la part non versée devient la ligne nommée « perte de la banque centrale non couverte », qui réduit E^CB (à décider avec la fiche 8).
- Impôt non recouvré (ménages, entreprises) : ligne nommée du bloc 9, sans créance.
- Sous α, une perte de la banque centrale est couverte par l'émission. Montré à la main : −Π^CB entre dans le besoin de la phase 7, et Π^CB est calculé en phase 1. Elle n'est donc non couverte que si le placement rate.
- **Non mesuré** : cas à la main (i) à (iii) du critère 12, postes après chaque phase, renvoyés au J3.

**N-4, Q5 : durée de la dette.**
- Référence : toute la dette au taux de la dernière date de décision (M22, l. 548). Variante V au § 3.V.

**N-5, Q10 : forme du plan de dépense.**
- **Volume indexé sur la production potentielle, au prix attendu** : G^plan_t = P_{t−1}(1 + π\*^pas_t)·s_G·ŷ_t, avec ŷ_t = pr_t(1 − U^eq)N^pa_t.
  - Unité du levier : s_G, en part du potentiel en volume.
  - Un levier inchangé laisse l'état stationnaire (critère 19). Pas d'ancre nominale en u.m. (critère 10 (b) (ii) de la fiche 8).
- Sur-commande (#53) : la part non servie (rationnement proportionnel du bloc production) n'est pas payée.
  - Elle est **bornée par le plafond de caisse** (N-3).
  - Son coût est l'éviction proportionnelle de C et de I au même tour.
  - Elle est visible par « dépense demandée et exécutée ».
  - Proposition soumise à `jeu`.

**N-6, Q8 : T_F, Tr, cotisations.**
- T_F suit le contrat de la fiche 6 : assiette avec la ligne 8, chute sur Div_F, T^e_F = Γ^e T_{F,t−1}, rattrapage au tour n + 1. Taux τ_F, valeur indicative 0 au socle ; à trancher, puisque l'assiette HS de T_H impose déjà les dividendes distribués.
- Tr en part du PIB potentiel nominal (levier), valeur indicative 0 au test zéro.
- Allocations de chômage (l. 977) : variante de stabilisateur proportionnel, compatible avec la fermeture (i). **Non mesurée.**
- T_F > 0 et Tr > 0 : **non mesurés** sur la maquette.

**N-7, Q12 : restitution.**
- Choix adopté au § 2 : dette brute de clôture sur la somme des 12 derniers PIB, à une décimale.
- Sous C-HS à 2 % : 0,27564 × 1,0216 = **28,2 % du PIB affiché**, contre 0,25674 année de PIB pour la dette consolidée du test zéro.

### 3.C Option C — reprise réelle du surcroît d'intérêts (T9 réel), quatre assiettes (nouvelle)

1. **Source exacte.**
   - Nouvelle : fiche 6 § 3.L (T9, l. 934) et § 6.6 (C37) ; fiche 8 § 6.6 (C45, C46) ; assiette de Haig-Simons transposée de H3 (`sec:menages`, l. 1410).
   - Godley et Lavoie (2007, chap. 9, DISINF), lus par reproduction.
2. **Équations** (phase 6, lues sur l'ouverture et les phases 1 à 5, sans ordre interne).
   - T_{H,t} = τ_H·A_t + φ·(i_B,t − i^ref_t)·(B_t − M^G_t − E^CB)/n_a, avec i^ref_t = (1 + r^ref)(1 + π\*_t) − 1 (T9 réel, C45) et φ = 1. Statut *choix de conception*.
   - r^ref = r̄ de l'état résolu. T9 est nul à l'état stationnaire de référence.
   - Les quatre assiettes A_t, toutes lues sur l'ouverture pour respecter le critère 2 (c) :

     | Variante | Assiette A_t |
     |---|---|
     | C-WB | WB_t (phase 4) |
     | C-Y | Γ^e Y^pre_{H,t−1}, avec Y^pre = WB + i_D D_H/n_a + Div_F + Div_Bk |
     | C-Yhi | Γ^e (WB + Div_F + Div_Bk)_{t−1} |
     | **C-HS** | Γ^e (Y^pre_{H,t−1} − π\*^pas D_{H,t−1}) : revenu de Haig-Simons avant impôt, les intérêts n'étant imposés qu'au-delà de l'érosion des dépôts par l'inflation visée |

   - « C-WB nominal » (T9 de référence nominale) est la règle provisoire de la fiche 8.
3. **État stationnaire impliqué.**
   - T9 = 0. La dette consolidée est fixée par l'identité (critère 5 (b)) : (B − M^G − E^CB)/(12 PIB) = ν_H·YD^HS/PIB − (L − D_F)/(12 PIB) + E^Bk/(12 PIB).
   - Vérifié sous C-HS à 2 % : 0,6505 − 0,4560 + 0,0622 = 0,2567, contre 0,25674 mesuré.
   - Solde de Domar : déficit/PIB = n_a(Γ̄ − 1) × dette consolidée, soit 3,9671 % × 0,25674 = 1,0185 %, égal à la mesure.
   - **C'est l'assiette qui fixe la dette**, par YD^HS/PIB.
   - Valeurs (`final_hs.py`, `ratios.py`), avec r̄ = 1 % et s_G résolu :

     | C-HS | n_a | π̄ = 0 | 2 % | 10 % |
     |---|---|---|---|---|
     | Dette brute B/(n_a PIB) | 12 | ~~0,11712~~ **0,22291** | ~~0,27564~~ **0,37274** | ~~0,53299~~ **0,61731** |
     | Dette consolidée (B − M^G)/(n_a PIB) | 4 | ~~0,09466~~ ~~0,09880~~ **0,20440** | ~~0,25237~~ ~~0,25726~~ **0,35398** | ~~0,49978~~ ~~0,51172~~ **0,59499** |
     | | 12 | ~~0,09884~~ **0,20444** | ~~0,25674~~ **0,35350** | ~~0,51013~~ **0,59359** |
     | | 52 | ~~0,10045~~ ~~0,09886~~ **0,20446** | ~~0,25844~~ ~~0,25654~~ **0,35331** | ~~0,51438~~ ~~0,50952~~ **0,59305** |
     | M^G/(n_a PIB) | 12 | ~~0,018282~~ **0,018469** | ~~0,018904~~ **0,019246** | ~~0,022857~~ **0,023722** |

     > Lignes n_a = 4 et 52 de la dette consolidée : *[remesure du script d'état stationnaire, 05/10/2026 (#84), visa du mainteneur du même jour : la maquette tenait σ en pas (même cause que les écarts à 2 %, reproduite en tenant σ en pas) ; point n_a = 4 hors domaine (#87)]*
     | Déficit / PIB (Domar) | 12 | ~~0,1959 %~~ **0,4052 %** | ~~1,0185 %~~ **1,4023 %** | ~~5,9005 %~~ **6,8659 %** |

     > *Annotation du 17/11/2026 (M34, #92, #130, #62 ; republication à la table T1, rang 9 de la calibration ; décision inchangée).* Valeurs en gras : script d'état stationnaire (`uv run python outils/etat_stationnaire.py`) à la table T1 (μ̄ = 0,60, ϑ = 0,15, ν_H = 1,1 ; dette brute et M^G au point de référence ν_G = 1) ; dernière valeur barrée : calibration indicative. Le point n_a = 4 entre dans le domaine de la lecture nette du contrôle de caisse (#87 ; ν_F,min = 0,1504 an < 1/6). Décomposition à 2 % : 0,7165 − 0,4564 + 0,0934 = 0,3535 (~~0,6505 − 0,4560 + 0,0622 = 0,2567~~) ; Domar : 3,9671 % × 0,35350 = 1,4023 %.
     | Solde primaire / PIB | 12 | −0,0971 % | −0,2432 % | −0,2381 % |
     | Charge d'intérêts brute / nette (PIB) | 12 | 0,1171 / 0,0988 % | 0,8324 / 0,7754 % | 5,9162 / 5,6625 % |
     | G/PIB ; T_H/PIB | 12 | 21,86 ; 21,76 % | 21,93 ; 21,68 % | 21,78 ; 21,54 % |
     | YD^HS/PIB | 12 | 0,6528 | 0,6505 | 0,6462 |

   - Sous C-WB à 2 % : dette consolidée 0,27403 ; sous C-Y : 0,25351.
   - **Paramètre qui fixe le ratio** : ν_H (fiche 5), avec les normes de la fiche 6 et ϑ. **La dépendance à π̄** (+0,253 entre 2 et 10 % sous C-HS) vient de C30 et de YD^HS (critère 5 (d)).
   - La dette du socle (environ 26 % du PIB à 2 %) est basse au regard des ordres de grandeur publics. **Non sourcé ici** : c'est une question de calibration au J3 (critère 22).
4. **Comportement mesuré** (π̄ = 2 % sauf mention ; `tab.py`, `tab2.py`, `tab3.py`, `hs.py`, `uniq.py`, `final_hs.py`, `grid.py`).

   | Grandeur | C-WB nominal | C-WB réel | C-Y réel | C-Yhi réel | **C-HS réel** |
   |---|---|---|---|---|---|
   | Gain statique, % de y par point de i | −0,0259 | −0,0259 | −0,2216 | −0,0599 | **−0,2208** |
   | Δr̄ après G +1 % permanent | +918 pb | +918 pb | +97 pb | +322 pb | **+96 pb** *[19/12/2026 : voir l'annotation du § 6.1, Q2 (#88).]* |
   | Δr̄/k_I, point-années | 36,7 | 36,7 | 3,9 | 12,9 | **3,8** |
   | Critère 13 : r̄ à π\* = 0 / 10 % (paramètres de 2 %) | −7,87 / −17,69 % | +5,73 / +2,60 % | +3,11 / −3,09 % | +3,55 / +1,92 % | ~~+1,536 / +1,075 %~~ **+1,632 / +1,146 %** |
   | Critère 13 : écart de C/PIB à 0 / 10 % | −5,80 / −16,02 pt | +2,55 / +0,34 pt | +1,27 / −2,99 pt | +1,49 / −0,01 pt | ~~+0,435 / −0,473 pt~~ ~~+0,487 / −0,434 pt~~ ~~+0,433 / −0,191 pt~~ ~~+0,415 / −0,211 pt~~ **+0,255 / −0,304 pt** (table T1, ζ = 8 ; en dernier, annotation du 01/01/2027 (#338, M53 ; décision inchangée) ; Annotation du 30/12/2026 (#340, M54 ; décision inchangée) ; Annotation du 17/11/2026 (M34, #55, #130, #62 ; republication à la table T1, rang 9 de la calibration ; décision inchangée).) |
   | Racines de r̄ dans [−60 ; 100 %] à 0 / 2 / 10 % | une / une / une | une / une / une | −21,53 et +3,11 / −26,95 et +1,00 / −40,80 et −3,09 | −7,54 et +3,55 / −14,79 et +1,00 / −39,04 et +1,92 | ~~−20,63 et +1,54 / −26,65 et +1,00 / −40,49 et +1,08~~ **une / une / une** (1,632 / 1,000 / 1,146 %) |
   | Palier, taux tenu −1 point, tours 60 / 120 | +0,159 / +0,155 | idem | +0,367 / +0,402 | +0,104 / +0,100 | +0,363 / **+0,396** |
   | Rayon à 0 / 2 / 10 % (deux régimes) | 0,999270 / 0,999413 / 0,999814 | idem | 0,997497 / 0,997482 / 0,997537 | 0,999098 / 0,998517 (période 3 737) / 0,997761 | **0,997497 / 0,997486 / 0,997558** |
   | Demi-vie dominante | 1 181 tours | 1 181 | 275 | 467 | **275** |
   | #56 (A) : écart cumulé des tours 1 à 12 ; P_36 | −0,160 ; −0,138 % | idem | −0,216 ; −0,227 % | −0,134 ; −0,073 % | −0,216 ; −0,226 % |
   | #56 (B) : P_120 ; glissement | −1,81 % ; −0,151 | idem | −3,76 % ; −0,391 | −1,24 % ; −0,096 | −3,72 % ; −0,385 |
   | φ\* (rayon = 1) à 0 / 2 / 10 % | — | 0,709 / 0,905 / 0,986 | ≤ 0 / 0,112 / 0,454 | 0,702 / 0,764 / 0,806 | ≤ 0 / **0,131** / **0,487** |
   | Pays joué (φ = 0) à 2 / 10 % | 1,007482 / 1,019719 | idem | 1,001642 / 1,010681 | 1,007929 / 1,018494 | 1,001818 / 1,011036 |

   > *Annotation du 05/10/2026 (#84, #80).* Les chiffres de C-HS en lecture (α) de ce tableau viennent de la maquette perdue à la PR #77 et ne sont pas reproduits par le script d'état stationnaire (`outils/etat_stationnaire.py`, lecture A, norme ϱ̄_L tenue, ζ = 4) : r̄ = 1,632 / 1,146 % à π\* = 0 / 10 % ; écart de C/PIB +0,487 / −0,434 point ; une seule racine sur [−60 ; 100 %], aucune racine parasite ; marche de π\* de 2 à 3 % : r̄ = 0,818 % (stationnaire). Les autres colonnes (options non retenues) ne sont pas remesurées. Lignes « Racines » et « Critère 13 » de la colonne C-HS barrées et republiées en gras depuis le script (lecture (α), n_a = 12, décisions du mainteneur du même jour) ; les autres valeurs du tableau sont gardées comme trace de l'instruction.

   > *Annotation du 15/10/2026 (#65, remesure ; visa du mainteneur du 15/10/2026 ; décision inchangée).* Sous l'assiette E12 amendée le 04/10/2026 (−T^cou_t, § 8), la maquette conjointe de la spécification (`outils/maquette_conjointe.py`, lecture (c) du rayon : variété des identités de bilan, hors des deux racines en 1/Γ̄ des stocks de la banque centrale tenus en niveau, déclarées) donne pour la colonne C-HS : rayons 0,997390 / 0,997118 / 0,997045 à 0 / 2 / 10 % (paire complexe à 10 %, période d'environ 3 617 tours), demi-vie 240 tours à 2 %, φ\* ≤ 0 / 0,174 / 0,650 ; pays joué (φ = 0) inchangé, 1,001818 / 1,011036, T^cou y étant nul. Les chiffres en gras du tableau ont été mesurés avant l'amendement : sans −T^cou, la maquette les reproduit à la sixième décimale. Ils restent publiés ; la spécification publie les remesures.

   - Les valeurs de la fiche 8 (§ 6.1 et 6.2) sont reproduites : −0,0259 ; +918 pb ; 36,7 ; −0,2216 ; +97 pb ; 3,9 ; 0,999413 ; 0,997482 ; −7,87 / −17,69 ; +5,73 / +2,60 ; 3,11 et −21,53.
   - **Sous C-HS** (`final_hs.py`) :
     - après G +1 % permanent, arrivée sur i à 1,9e−8 en relatif au tour 5 500 (20 demi-vies) ;
     *[Annotation du 19/12/2026 : mesure de maquette (final_hs.py), antérieure à la table T1 (M34, 17/11/2026) et au calage de λ_e (#163, M38) ; « 20 demi-vies » s'y lit sur la demi-vie de cette maquette. Sur le moteur (critère S2 (J3), #256 ; visa P557), l'arrivée après G +1 % permanent se lit au pas 4 655 (H = ⌈20 t½⌉ = 4 656, t½ = 232,77 tours) : r̂\* à 8,82e−7 près de la forme fermée (α). Ancien texte conservé.]*
     - glissement +0,214 / +0,161 / +0,085 / −0,006 aux tours 60 / 120 / 240 / 600 ;
     - Δi +0,652 point au tour 120 ;
     - marche de π\* de 2 à 3 % : glissement 2,949 % au tour 120, 3,0000 au tour 2 400 ; r̄ de Fisher 0,8788 % ;
     - taux tenu −1 point : +0,014 au tour 3, +0,580 au tour 12, +0,396 au tour 120, +0,596 au tour 2 400. C'est un **nouveau palier**.
   - **Grille G sous C-HS** (`grid.py`), 31 branches, chaque vitesse et chaque gain ×0,5 et ×2, deux régimes : toutes sous 1, pire cas 0,998883 (toutes vitesses ×0,5). ζ = 8 : 0,996234.
     - *Annotation du 15/10/2026 (#65).* Sous l'assiette E12 amendée le 04/10/2026 (−T^cou_t, § 8) : 29 branches exécutées par le socle (a_U sans objet sous M32), toutes sous 1, pire cas 0,998732 à π̄ = 2 % (η_r ×2) ; toutes vitesses ×0,5 : 0,998437 ; avec ζ ×0,5 et ×2, 31 branches, pire cas 0,998802 (ζ = 2) ; ζ = 8 : 0,996922. 0,996234 (ζ = 8) est reproduit sans −T^cou en lecture (c) (0,996234 ; variante de travail sans −T^cou, non versionnée) ; 0,996705 est le rayon brut, égal à 1/Γ̄ à 2 %, racine déclarée qui domine ce spectre ; la cause de l'écart est celle des autres chiffres, l'amendement de E12 (`outils/maquette_conjointe.py`).
   - **θ_H (C50)**, sous les deux définitions (`jeu9.py`, `final_hs.py`) :
     - part d'une vente imprévue qui atteint les ménages (ΔDiv_F/ΔG au tour 1) : 0,4983, quelle que soit l'assiette ;
     - θ_H au sens de la l. 1543 (ΔYD/Δ(p·y), production marginale non vendue) : −0,2000 sous C-WB, −τ·UC/p ; 0,0000 sous C-Y et C-HS. F2 finance la masse salariale d'une production invendue sur le dividende : ΔWB/Δ(py) = 0,80, ΔDiv_F/Δ(py) = −0,80.
     - Les hypothèses provisoires θ_H = 0,8 ou 1 de `sec:menages` ne sont donc pas celles du socle sous F2 : la propension opérante est la part de la vente, 0,498.
5. **Coût de calcul.** Une assiette et T9 : une dizaine d'opérations. Sans itération. 22,1 µs par pas pour la maquette entière.
6. **Défauts connus.**
   - Aucune instabilité connue réintroduite : ni avance, ni coupon de consolidation, ni dividende de trésorerie.
   - C-WB : traîne d'inflation de 36,7 point-années et φ\* de 0,905 à 0,986.
   - C-Y : impôt sur les intérêts nominaux, d'où le critère 13 dégradé (−3,09 % à 10 %).
   - Deux racines de r̄ sous C-Y, C-Yhi et C-HS (C49) : la seconde est à r̄ ≤ −7,5 % à 0 % et ≤ −14,8 % à 2 %. **Aucune n'est dans le domaine de la fiche 8** : une condition de domaine, r̄ > −5 % par exemple, à déclarer en `\limites`, sélectionne la racine. Son voisinage dynamique n'est pas mesuré.
7. **Identités de bilan touchées.**
   - Lignes 2, 7 (T9 compris), 11b, 11c, 16 et 19a ; aucune ligne ajoutée.
   - Cas à la main (`main9.py`, C-Y, s_CB = 0,5, G +10 %) :
     - ligne 2 : 0,306275 ; ligne 7 : 0,275426 ; ligne 11b : 0,010307 ; ligne 11c : 0 (B_CB d'ouverture nul) ; ligne 16 : 0,000724 ; 19a-banque = 19a-BC = 0,034613 ;
     - ΔV_G par le stock = par les flux = −0,040431486786, écart −2,8e−16 ;
     - M^G de clôture = M^G\* = 0,316582 ; E^CB = 0 (stock de clôture, `main9.py` corrigé : 0,00e+00 ; la sortie de `18d2868` affichait ~~−3,46e−02~~, diagnostic qui sommait B_CB d'ouverture avec des postes de clôture, C58) ; E^Bk stock − flux = −2,0e−15.
8. **Ce que le joueur en percevrait** (C-HS ; `final_hs.py` ; mesures sans le plafond de caisse de N-2).
   - Taux d'imposition +1 point :
     - production −0,838 % au tour 8 (moitié du pic au tour 15) ;
     - solde sur 12 tours +0,791 point au tour 12 ;
     - dette restituée −0,529 point au tour 12, −2,441 au tour 60.
   - Dépense +1 % pendant 12 tours : production +0,290 % au tour 6, moitié au tour 12 ; dette +0,095 point au tour 12.
   - Dépense +5 % pendant 12 tours : production +1,445 % ; solde −0,944 point ; dette **+0,473** point au tour 12, +0,599 au tour 60.
   - Transferts +0,2 % du PIB potentiel mensuel pendant 12 tours : production +0,175 % au tour 7, moitié au tour 14 (critère 6 (d) tenu).
   - Une hausse de taux alourdit l'impôt (T9) le tour même : la reprise est visible.
9. **Empreinte sur l'état.**
   - C-Y, C-Yhi et C-HS : une variable d'état assise sur un flux (Y^pre_{t−1} ou sa variante, u.m. par pas, valeur stationnaire Y^pre/Γ̄), écrite en phase 9 au montant exécuté (M29).
   - C-WB : aucune.
   - T9 : aucune (r^ref est une constante de l'état résolu).

### 3.D Option D — rappel proportionnel de la dette (forme de Bohn), nouvelle

1. **Source exacte.** Bohn (1998), résumé retrouvé : forme qualitative seulement. Demande de la fiche 8 § 6.3 (d).
2. **Équation.** T^rap_t = (φ_b/n_a)·[(B − M^G − E^CB)_t − b̄·n_a·P_{t−1}(1 + π\*^pas)ŷ_t], ajouté à T_H. Proportionnel, sans action intégrale. Statut *choix de conception*.
3. **État stationnaire impliqué.**
   - À la référence, b = b̄ et T^rap = 0.
   - Après tout choc permanent, la dette d'arrivée reste fixée par les normes privées, et T^rap ≠ 0 en permanence : **l'arrivée dépend de φ_b**.
4. **Comportement mesuré** (`tab2.py`, `tab3.py`).
   - Avec C-Y réel :

     | φ_b (par an) | 0,05 | 0,1 | 0,2 |
     |---|---|---|---|
     | Rayon à 2 % | 0,997282 | 0,997234 | 0,997204 |
     | Gain statique (% de y par point) | −0,3401 | −0,4477 | −0,6361 |
     | Δr̄ après G +1 % permanent | +64,2 pb | +48,9 pb | +34,5 pb |
     | r̄ à π\* = 3 % | −0,237 % | −0,452 % | −0,655 % |

     L'écart d'arrivée entre branches dépasse de loin 1e−6 : **le critère 7 (iii) échoue**.
   - Sans T9 (D0) :
     - φ_b = 0,1 : 0,998096 à 2 %, **1,006585 à 10 %** ;
     - φ_b = 0,3 : 0,997085 et 0,999740.
5. **Coût de calcul.** Négligeable.
6. **Défauts connus.** Continuum d'arrivées indexé par le gain (`docs/exigences.md` § 2.7). Sans T9, instable à 10 % pour φ_b = 0,1.
7. **Identités de bilan touchées.** Ligne 7 seulement.
8. **Ce que le joueur en percevrait.** « Plus de dette, plus d'impôt » : lisible. Mais l'état d'arrivée dépend d'un réglage caché.
9. **Empreinte sur l'état.** Aucune variable d'état (b̄ est une constante de l'état résolu).

### 3.E Option E — leviers tenus, forme SIM/PC (pays joué, « intérêts financés par le déficit »)

1. **Source exacte.** Godley et Lavoie (2007, chap. 3, SIM ; chap. 4, PC), par reproduction `sfcr` : G exogène, taux d'imposition fixe.
2. **Équations.** T_H = τ_H·A_t ; G^plan selon N-5 ; aucune reprise (φ = 0).
3. **État stationnaire impliqué.** Le même que C à la référence, puisque T9 y est nul. Après un choc de taux, le surcroît d'intérêts est financé par le déficit.
4. **Comportement mesuré** (`tab2.py`, `final_hs.py`).
   - Rayons (WB / Y / Yhi / HS) :

     | | WB | Y | Yhi | HS |
     |---|---|---|---|---|
     | π̄ = 2 % | 1,007482 | 1,001642 | 1,007929 | 1,001818 |
     | π̄ = 10 % | 1,019719 | 1,010681 | 1,018494 | 1,011036 |
     | π̄ = 0 | 1,002307 | 0,997894 | 1,003219 | non mesuré |

   - #56 (A) sous E-HS :
     - à 0 % : écart cumulé −0,136 %, P_36 −0,110 % ;
     - à 2 % : −0,053 % et **P_36 +0,033 %**, P1 échoue ;
     - à 10 % : +0,085 % et +0,463 %. *[Annotation du 20/12/2026 (F9-02, #111) : P_36 sous φ = 0 remesuré à λ_e = 2,5 (M38) : +0,072 % à 2 % et +0,409 % à 10 % ; voir l'annotation du 19/12/2026 sous la table φ (§ 7, réponse 2). Ancien texte conservé.]*
   - Scénarios : G +5 % pendant 12 tours, dette +0,603 point au tour 12 et +1,073 au tour 60 (au-dessus du contrôle) ; taux d'imposition +1 point, production moitié du pic au tour 34. *[Annotation du 20/12/2026 (F9-17, #111) : ~~+0,603~~ et ~~+1,073~~ barrés, comme au § 7.E et au seuil (d3). Ancien texte conservé.]*
5. **Coût de calcul.** Négligeable.
6. **Défauts connus.** Divergence de C2 (dominance budgétaire, critère 9 (d)). Lecture de Leeper (1991) au § 3.N-8 ci-dessous, par analogie et non établie.
7. **Identités de bilan touchées.** Celles du socle.
8. **Ce que le joueur en percevrait.** Une hausse de taux inflationniste à moyen terme, explosive à 10 %. C'est le piège signalé par `jeu` (fiche 8 § 7, réponse 5).
9. **Empreinte sur l'état.** Aucune.

### 3.F Option F — fermeture budgétaire sur le taux neutre (nouvelle)

1. **Source exacte.** Nouvelle. L'idée est voisine de la finance fonctionnelle : le taux réel est fixé, le budget règle la demande. Aucune référence lue ne la soutient sous cette forme.
2. **Équation.**
   - τ_{H,t+1} = τ_{H,t} + (k_F/n_a)(r̂\*_t − r^ref), en phase 9, avec C-Y réel.
   - Le bloc 9 lit r̂\*, variable d'état d'ouverture du bloc 8.
   - Statut *choix de conception*.
3. **État stationnaire impliqué.**
   - Il y a deux actions intégrales et deux conditions : π̄ = π\* (bloc 8) et r̄ = r^ref (bloc 9). τ_H est fixé par l'égalité de la demande au potentiel. Le rang est plein.
   - r̄ est indépendant de π̄ et des gains. G/y, I/y, tu, ti et V_H/(n_a YD^HS) sont invariants : **c'est la seule option qui tient le critère 13 par construction.**
   - La fermeture est nouvelle, ni (i) ni (ii) du critère 6 (a). C2 reste au bloc 8.
4. **Comportement mesuré** (`tabF.py`, `simF.py`, `arr9.py`).
   - Rayon sous C-Y réel :

     | k_F | 0,003 | 0,01 | 0,03 | 0,1 | 0,3 |
     |---|---|---|---|---|---|
     | π̄ = 2 % | 0,999045 | 0,998184 | 0,998267 (période 793) | 0,998951 | 0,999969 |
     | π̄ = 0 | 0,998894 | 0,998234 | 0,998866 | 0,999462 | **1,000432** |
     | π̄ = 10 % | 0,999223 | 0,998267 | 0,998009 | 0,997949 | 0,999031 |

   - Sous l'assiette WB : instable dès k_F = 0,03 (1,000097).
   - Marche de π\* de 2 à 3 % : r̄ = 1,0007 % au tour 2 400 (k_F = 0,01).
   - G +1 % permanent : Δi au tour 2 400 = −0,001 point, Δτ_H = +0,00256 ; arrivée sur i à 3,0e−8.
   - #56 : (A) −0,216 %, P_36 −0,225 % ; (B) P_120 −3,57 %.
   - **Taux tenu −1 point (k_F = 0,01) : glissement +0,345 au tour 120, −0,591 au tour 600, +1,045 au tour 1 200, +3,238 au tour 2 400 : oscillation divergente.** Sous un taux tenu, r̂\* intègre encore l'écart d'inflation sans agir sur le taux, et le budget devient une double action intégrale sur l'inflation.
5. **Coût de calcul.** 21,0 µs par pas pour la maquette entière.
6. **Défauts connus.**
   - Instable dès que le levier de taux est tenu : c'est l'usage du joueur.
   - Le budget devient alors l'ancre nominale. C'est le cas « retour » du critère 10 (b) (ii) de la fiche 8, ici divergent.
   - Lecture croisée d'une variable d'état du bloc 8 par le bloc 9 : contrat partagé.
   - Cycle long, de 66 ans.
7. **Identités de bilan touchées.** Ligne 7.
8. **Ce que le joueur en percevrait.**
   - Après un choc permanent, l'impôt paie la dépense et r̂\* revient à sa référence. Cela répond à la « mémoire de r̂\* » de `jeu`.
   - Mais tenir le taux fait diverger l'économie sans signal.
9. **Empreinte sur l'état.** τ_H, variable d'état (sans dimension, valeur stationnaire résolue).

### 3.L Option L — finance fonctionnelle (Lerner, 1943), instruite par argument

- Une action intégrale budgétaire sur l'écart d'activité est exclue par le critère 6 (b) : sous la verticale de M25, elle n'ajoute aucune équation et laisse un continuum.
- La version proportionnelle (stabilisateur) est compatible avec la fermeture (i). Elle est déjà présente sous les assiettes C-Y et C-HS (impôt pro-cyclique) et sous l'allocation de chômage (N-6).
- La version « taux fixé, budget sur la demande » est l'option F.
- **Non mesurée séparément** : rubriques 2 à 9 sans objet, parce que l'option se ramène à F ou à N-6.

### 3.V Variante V — durée de la dette, à taux apparent (C24, critère 10 (b))

1. **Source exacte.** v1.5, `eq:iapp`, l. 1484 à 1490.
2. **Équation.** i^app_{t+1} = [i^app_t(B_t − B_t/(n_a T̄)) + i_CB,t(B_t/(n_a T̄) + émission⁺_t)]/(B_t + émission⁺_t), avec T̄ = 5 ans. i_B = i^app pour les lignes 11b et 11c, et pour T9.
3. **État stationnaire impliqué.** i^app = i_B. Aucun effet stationnaire.
4. **Comportement mesuré.**
   - Rayons : C-Y réel 0,997503 ; C-HS 0,997507 (contre 0,997482 et 0,997486 sans la variante).
   - Pays joué C-Y : 1,001125 à 2 % et 1,006981 à 10 % (contre 1,001642 et 1,010681) ; pays joué C-HS : 1,001266.
   - #56 (A) sous C-Y : −0,191 % et −0,207 %.
   - La variante **ralentit le canal rentier sans stabiliser le pays joué**.
5. **Coût de calcul.** Négligeable.
6. **Défauts connus.**
   - Pas de coupon de consolidation : l'instabilité 3 n'est pas réintroduite (moyenne pondérée, sans coupon au taux du moment).
   - La part détenue par la banque centrale « se reprice » immédiatement (critère 10 (c)) : non modélisé ici (B_CB = 0).
7. **Identités de bilan touchées.** Lignes 11b et 11c : leur taux n'est plus celui de la dernière décision. C'est une décision citant M22 (l. 548), puisque `tab:leviers-cadre` voit son délai changer.
8. **Ce que le joueur en percevrait.** Une hausse de taux qui pèse sur la charge d'intérêts sur plusieurs années.
9. **Empreinte sur l'état.** i^app (par an, valeur stationnaire i_B), sans cohortes.

### 3.Q Dépendance de la demande privée à π̄ et critère 13 (C15) (fiche 8 § 6.3 (e))

**Décomposition** (`decomp.py`, `decomp2.py`). Grandeur mesurée : Δs_G entre π̄ = 0 et 10 % à r̄ = 1 % donné, en fraction de y. Trois canaux sont neutralisés à la main (pour la mesure seulement) :
- **C30** : capital et stocks à la valeur comptable de π̄ = 2 % ;
- **conversion** : taux annuels convertis exactement, (1 + i)^{1/n_a} − 1, au lieu de i/n_a (ADR 0008, I.2) ;
- **écarts réels** : ϖ_L et ϖ_D proportionnels à 1 + π̄, dans le revenu stationnaire et dans le taux réel du crédit lu par S-ζ. *Corrigé le 04/10/2026 (C57)* : la mesure de `18d2868` ne neutralisait les écarts que dans le revenu, qui est neutre en agrégat. Le canal opérant est ϱ_L − r = ϖ_L/(1 + π̄).

| Assiette | Base | C30 neutralisé | Conversion exacte | C30 + conversion | Les trois |
|---|---|---|---|---|---|
| WB | +0,00134 | −0,00141 | +0,00411 | +0,00002 | +0,00002 |
| Yhi | +0,00023 | −0,00182 | +0,00295 | −0,00011 | +0,00004 |
| Y | +0,01618 | +0,01415 | +0,01808 | — | +0,01507 |
| HS | +0,00109 (s_G : 0,218474 / 0,219573 / 0,219568) | — | — | — | — |

Ce tableau est mesuré en lecture (1) : ϱ̄_L est résolu à chaque π̄. Il ne voit donc pas le canal des écarts par S-ζ, et sa colonne « les trois » vaut « C30 + conversion ». Le critère 13 se lit sur r̄ en lecture (α), ci-dessous.

- **Les deux sources dominantes sont C30 (fiches 2 et 6) et la conversion linéaire (cadre).** Elles sont de signes opposés et se compensent en partie.
- Sous l'assiette Y, l'impôt sur les intérêts nominaux domine.
- H3 (Haig-Simons) ne laisse pas de résidu mesurable au-delà de 2e−5 y.
- T9 nominal, au lieu de réel : −7,87 / −17,69 % au lieu de +5,73 / +2,60 % (assiette WB).

**r̄ au critère 13** (paramètres de 2 % fixés) :
- tel quel : C-HS ~~+1,536 / +1,075 % (écart de 0,46 point entre 0 et 10 %)~~ **+1,632 / +1,146 % (écart de 0,486 point entre 0 et 10 %)** *[remesure du script d'état stationnaire `outils/etat_stationnaire.py`, 05/10/2026 (#84, #80) : lecture (α), lecture A, norme ϱ̄_L tenue, ζ = 4, décisions du mainteneur du même jour ; valeur barrée : maquette perdue à la PR #77, non reproduite]* ; C-WB réel +5,73 / +2,60 % ;
- les trois canaux neutralisés **complètement** (C57, `c57.py`, `c57b.py`) : C-HS 1,004 / 0,985 %, soit **0,019 point** ; C-WB 1,017 / 0,936 % (0,081) ; C-Yhi 1,014 / 0,948 % (0,066) ; C-Y 2,396 / −4,654 % (impôt sur les intérêts nominaux).
- valeurs de `18d2868`, neutralisation incomplète, maintenues barrées : ~~C-WB 0,978 / 1,078 % (0,100 point) ; C-HS 0,976 / 1,088 % (0,112 point) ; C-Yhi 0,913 / 1,311 % ; C-Y 2,369 / −4,526 %~~.
- profil C-HS tel quel, r̄ à π\* = 0 / 1 / 2 / 3 / 4 / 6 / 10 % : ~~1,536 / 1,203 / 1,000 / 0,878 / 0,813 / 0,799 / 1,075 % ; non monotone ; écart maximal 0,74 point ; une marche de cible de 2 à 3 % déplace r̄ de −0,12 point~~ ~~1,632 / 1,264 / 1,000 / 0,818 / 0,706 / 0,656 / 1,146 % ; non monotone ; écart maximal 0,976 point ; écart du verdict (max − min sur {0 ; 2 ; 10 %}) 0,632 point ; une marche de cible de 2 à 3 % déplace r̄ de −0,18 point (−0,38 / −0,08 à ζ = 2 / 8)~~ ~~1,270 / 1,109 / 1,000 / 0,932 / 0,899 / 0,922 / 1,278 % ; non monotone ; écart maximal 0,379 point ; écart du verdict (max − min sur {0 ; 2 ; 10 %}) 0,278 point ; une marche de cible de 2 à 3 % déplace r̄ de −0,07 point (−0,33 / −0,15 à ζ = 2 / 4)~~ ~~1,254 / 1,103 / 1,000 / 0,936 / 0,904 / 0,925 / 1,260 % ; non monotone ; écart maximal 0,356 point ; écart du verdict (max − min sur {0 ; 2 ; 10 %}) 0,260 point ; une marche de cible de 2 à 3 % déplace r̄ de −0,06 point (−0,26 / −0,14 à ζ = 2 / 4)~~ **1,108 / 1,045 / 1,000 / 0,971 / 0,958 / 0,976 / 1,176 % ; non monotone ; écart maximal 0,217 point ; écart du verdict (max − min sur {0 ; 2 ; 10 %}) 0,176 point ; une marche de cible de 2 à 3 % déplace r̄ de −0,03 point (−0,11 / −0,06 à ζ = 2 / 4)** (*Annotation du 01/01/2027 (#338, M53) : remesure par le même script, avec le rappel de dette ; décision inchangée ; valeurs barrées en quatrième : avant #338.* *Annotation du 30/12/2026 (#340, M54) : remesure par le même script, avec l'épargne sensible au taux ; décision inchangée ; valeurs barrées en troisième : avant #340.* *Annotation du 17/11/2026 (M34, #55, #130, #62 ; republication à la table T1, rang 9 de la calibration ; décision inchangée).* table T1, ζ = 8 ; valeurs barrées en second : calibration indicative, ζ = 4) *[remesure du script d'état stationnaire `outils/etat_stationnaire.py`, 05/10/2026 (#84, #80) : lecture (α), lecture A, norme ϱ̄_L tenue, ζ = 4, décisions du mainteneur du même jour ; valeur barrée : maquette perdue à la PR #77, non reproduite]*.
- contribution de chaque source, les deux autres neutralisées, en r̄(10 %) − r̄(0) : C30 −1,30 ; conversion +0,43 ; écarts +0,11. Toute neutralisation partielle aggrave l'écart. *[05/10/2026 (#84, #80) : maquette perdue à la PR #77, non reproductible ; sous le script, seul le canal des écarts nominaux est isolé, +0,182 point sur r̄_α(10 %) − r̄_α(0) quel que soit ζ (canal dans le modèle complet, non source seule) ; attribution complète renvoyée à C61, au J3]* *[Annotation du 30/12/2026 (#340, M54 ; décision inchangée) : avec l'épargne sensible au taux, le canal des écarts nominaux dépend de ζ : +0,163 point à ζ = 4 (`uv run python outils/etat_stationnaire.py`), +0,172 à ζ = 8 (appel direct de la même fonction) ; +0,182 quel que soit ζ à η_D = 0.]*

**Conclusion.**
- Aucune règle de la fiche 9 qui garde la fermeture (i) ne tient le critère 13 au seuil adopté. La meilleure, C-HS, divise l'écart par 20 par rapport à C-WB nominal, mais le seuil demande de toucher la fiche 6 (C30), le cadre (ADR 0008) et la fiche 7 (écarts nominaux), toutes trois ensemble. Il serait alors tenu (0,019 point). ~~et encore il ne serait que frôlé~~ (corrigé, C57).
- La seule règle qui le tient (F) diverge sous taux tenu (§ 3.F).


## 4. Tableau comparatif

Abréviations : « ok » = tenu ; « échec » = non tenu ; « mesure » = critère de mesure, valeur publiée ; « n. m. » = non mesuré. Les renvois portent sur le § 3. La colonne C-HS est l'option recommandée ; « C autres » regroupe C-WB, C-Y et C-Yhi.

| Critère | A. v1.5 | B. v2.0 | C-HS | C autres | D. rappel | E. leviers tenus | F. taux neutre |
|---|---|---|---|---|---|---|---|
| 1 (a)-(d) flux et identités | avances et capitalisation hors portes (A-7) | B_H > 0, rachats (B-7) | ok, cas à la main 2,8e−16 (C-7) | ok (C-7) | ok (D-7) | ok (E-7) | ok (F-7) |
| 2 phases et lectures | ρ^G lit des recettes prévues (A-9) | historique (B-1) | ok : assiette retardée, ouverture (C-2) | WB lu en phase 4 (C-2) | ok | ok | lit r̂\* du bloc 8 : contrat partagé (F-6) |
| 3 relevé des 28 lignes | jalon 4 | jalon 4 | jalon 4 | jalon 4 | jalon 4 | jalon 4 | jalon 4 |
| 4 (a) forme fermée | b\* ≠ b̄ (A-3) | ok si Γ^e (B-3) | ok (C-3) | ok (C-3) | ok à la référence (D-3) | ok (E-3) | ok (F-3) |
| 4 (b) comptage | rang plein, continuum après choc (A-3) | dette ancrée, τ résultat (B-3) | rang plein, r̄ résolu ; racine parasite r̄ < −7 % (C-6) | idem | arrivée fonction de φ_b (D-4) | rang plein | rang plein, 2 intégrateurs pour 2 conditions (F-3) |
| 4 (c) n_a | n. m. | n. m. | Domar 3,98 / 3,97 / 3,96 %, fenêtre déclarée (C-3) | C-WB et C-Y mesurées (`ratios.py`) | n. m. | idem C | n. m. |
| 4 (d) dépendance à π̄ | n. m. | r̄ −2,03 pt par point de π\* (B-4) | +0,253 année de PIB entre 2 et 10 % (C-3) | C-Y +0,241 (`ratios.py`) | mesure | idem C | r̄ invariant (F-4) |
| 5 (a)-(c) ratio de dette | b\* fixe (A-3) | b̄ visé (B-3) | 0,09884 / **0,25674** / 0,51013, consolidée (C-3) | C-WB 0,27403 ; C-Y 0,25351 | idem C | idem C | idem C |
| 5 (d) | n. m. | n. m. | mesure (C-3) | mesure | — | — | — |
| 6 (a)-(c) fermeture | (i) avec continuum | (i) + ancre de dette | (i), lecture (1) | (i) | (i), arrivée fonction du gain | (i) | fermeture nouvelle (F-3) |
| 6 (d) persistance ≤ 60 tours | n. m. | n. m. | ok : tours 12 et 14 (C-8) | ok | n. m. | ok : tours 14 à 55 (E-4) | n. m. |
| 7 vitesses et arrivée | **échec** (A-3) | ok à Γ^e exact (B-3) | ok : aucun gain du bloc 9 ; grille 31 branches (C-4) | ok | **échec** : r̄(3 %) de −0,24 à −0,66 % (D-4) | ok | ok à la référence ; instable sous taux tenu (F-4) |
| 8 (a) instabilités connues | 2, 15 (A-6) | 5 évitée, 15 (B-6) | aucune (C-6) | aucune | aucune | dominance déclarée | nouvelle, sous taux tenu (F-6) |
| 8 (b) boucle propre | Domar, rayon < 1 sous r̄ < g | idem | (1 + i^ref/n_a)/Γ̄ = 0,999214 à 2 % | idem | 0,99088 (φ_b = 0,1) | 0,999214 | idem C |
| 8 (c) boucle conjointe | **1,003214** (A-4) | 0,997149 (B-4) | 0,997486 ; pire 0,998883 (C-4) | 0,997482 à 0,999413 | 0,997234 | **1,001818 à 1,007929** | 0,998184 |
| 8 (d) avec la règle de la fiche 8 | échec | ok | ok | ok | ok | échec | ok, sauf taux tenu |
| 8 (e) Leeper | budget passif, mal réglé | passif | passif (C37) | passif | passif | actif : dominance | budget sur la demande |
| 9 (a) C23 | réponse sur les achats | réponse par τ, délai | reprise intégrale à délai 0 ; canal rentier nul à fréquence nulle | idem | idem + rappel | aucune : rentier positif | idem C |
| 9 (b) C37 | échec | partiel (B-4) | ok | ok | ok | échec | ok |
| 9 (c) C36 (i)-(iii) | échec | ok | ok : gain −0,2208, arrivée 1,9e−8 (C-4) | ok (C-WB très lent) | (i) ok, (ii-a) échec | échec | ok, sauf taux tenu |
| 9 (d) dominance budgétaire | — | — | voir E | voir E | — | mesure (E-4) | — |
| 10 (a)-(b) durée | `eq:iapp` (A-2) | i_app (l. 508) | variante V (§ 3.V) | idem | idem | V pays joué 1,001125 | — |
| 10 (c) part de la banque centrale | n. m. | n. m. | n. m. (B_CB = 0) | n. m. | n. m. | n. m. | n. m. |
| 11 (a)-(c) M^G\* | T^disp | 4 % du PIB annuel (B-6) | m = 1 ; marge 0,37 / 3,34 / 20,6 % (N-2) | idem | idem | idem | idem |
| 11 (d) P2 | — | — | avis § 5 | — | — | — | — |
| 11 (e) | — | — | L^CB = M^G (N-2) | idem | idem | idem | idem |
| 12 parts non payées | ρ^G implicite, capitalisation (A-6) | ρ^G écrêté (B-6) | ordre déclaré (N-3) ; cas (i) à (iii) n. m. | idem | idem | idem | idem |
| 13 phase 7 et i_B | « jusqu'à équilibre » (A-5) | ménages et banque (B-7) | A8, i_B ≡ i_CB (N-1) | idem | idem | idem | idem |
| 14 grandeurs lues ; θ_H | — | — | θ vente 0,498 ; θ_H 0 (C-4) | θ_H −0,20 sous WB | — | — | — |
| 15 test zéro | n. m. | n. m. | préalable : un pas 3,6e−15 (§ 3.0) ; au J3 | idem | idem | idem | idem |
| 16 bornes | écrêtage [0,6 ; 1,6] (A-6) | 4 écrêtages (B-6) | plafond du plan sur M^G (base), domaine de r̄ (C-6) | idem | idem | idem | idem |
| 17 (a)-(c) | — | — | § 3.C-8 et § 5 | — | — | — | — |
| 17 (d) seuils de `jeu` | — | — | d1 ok ; d2 ok ; **d3 0,473 < 0,5 sous la règle** ; pays joué 0,603 ok (C-8, E-4) *[20/12/2026 : ~~0,603~~ barré ; « ok » reste publié, sans mesure en vigueur ; voir le seuil (d3), F9-17 (#111).]* | C-Y 0,489 ; C-WB 0,376 | — | ok | idem C-Y |
| 17 (e) sur-commande | rationnement ρ^G | ρ^G | plafond de caisse et éviction (N-5) | idem | idem | idem | idem |
| 18 #56 (P1, P2) | **échec** : P_36 +0,165 % | ok | ok : −0,216 / −0,226 % ; −3,72 % | ok | ok | échec à 2 et 10 % | ok |
| 19 simplicité, sans drapeau | écrêtage, T^disp | historique, 4 drapeaux | 1 paramètre (τ_H) + T9 ; 1 état | 0 ou 1 état | + φ_b | aucun | + k_F, état τ |
| 20 coût | itération (A-5) | ok | 22,1 µs par pas | idem | idem | idem | 21,0 µs |
| 21 notation | — | — | § 5 (symboles proposés) | — | — | — | — |
| 22 calibrabilité | — | — | dette basse, environ 26 % (C-3) | — | — | — | — |
| 23 statut des faits | § 3.0 | § 3.0 | — | — | — | — | — |
| **13 de la fiche 8 (C15)** | n. m. | **échec** (r̄ −1,03 % à 3 %) | **échec** : 0,46 point (§ 3.Q) | échec : de 3,1 à 9,2 points | échec | idem C | **ok** par construction (F-3) |

*Annotation du 15/10/2026 (#65).* Ligne 8 (c), colonne C (retenue) : sous l'assiette E12 amendée le 04/10/2026 (−T^cou_t, § 8), 0,997118 à 2 %, pire cas 0,998732 sur 29 branches (`outils/maquette_conjointe.py`) ; les valeurs du tableau ont été mesurées avant l'amendement et restent publiées.


## 5. Avis de l'expert pilote

### Recommandation

**Option C-HS**, avec le socle commun du § 3.N.
- **Règle de référence** (test zéro, pays non joués), sous la fermeture monétaire (i), lecture (1) de #44 :
  - plan de dépense en volume indexé sur la production potentielle (s_G résolu) ;
  - impôt des ménages au taux τ_H, assis sur le revenu de Haig-Simons avant impôt, retardé d'un tour, Γ^e(Y^pre_{t−1} − π\*^pas D_{H,t−1}) ;
  - reprise intégrale et réelle du surcroît d'intérêts : T9 avec i^ref de Fisher sur π\*, φ = 1 ;
  - Tr et τ_F en leviers, à valeur indicative nulle au test zéro.
- **Motifs, critère par critère** :
  - critère 9 : gain statique −0,2208 % de y par point de taux, Δr̄ +96 pb, traîne d'inflation de 3,8 point-années (contre 36,7) ;
  - critère 8 : rayon 0,997486, stable à 0, 2 et 10 %, pire cas de la grille 0,998883 ;
    - *Annotation du 15/10/2026 (#65 ; verdict inchangé).* Remesuré sous l'assiette E12 amendée le 04/10/2026 (−T^cou_t, § 8) : rayons 0,997390 / 0,997118 / 0,997045 à 0 / 2 / 10 %, pire cas 0,998732 sur 29 branches (`outils/maquette_conjointe.py`).
  - critère 18 : #56 tenue ;
  - critère 7 : aucun gain du bloc 9 ;
  - critère 13 : la plus faible dépendance à π̄ des options sûres, et aucun impôt sur les intérêts nominaux (critère 13 (c)) ;
  - critère 19 : un paramètre et une variable d'état.
- **Valeur par défaut du levier budgétaire en pays joué** (C47) : « suivre la règle » = C-HS avec T9.
  - φ\* sous l'assiette HS : 0,131 à 2 % et 0,487 à 10 % ; ≤ 0 à 0 %. L'assiette HS donne donc **une marge de stabilité que l'assiette WB n'a pas** (φ\* de 0,905 à 0,986).
  - « Leviers tenus » (E) est un écart déclaré, avec la mention « charge d'intérêts financée par le déficit » : instable à 2 % (1,001818) et à 10 %.
- **Écartées** :
  - A, instable à sa pente d'origine ;
  - B, qui fait de la dette l'ancre du taux réel (r̄ −2,03 points par point de cible), avec un historique et des drapeaux ;
  - D, arrivée fonction de φ_b (critère 7) ;
  - F, divergente sous taux tenu.

### Critère 13 de la fiche 8 (C15), réponse demandée

**Établi sur la maquette** : aucune règle recommandable de la fiche 9 ne le tient au seuil de 0,1 point. C-HS en est à 0,46 point sur r̄ et à ±0,45 point sur C/PIB. Les sources restantes sont hors de la fiche 9 (§ 3.Q). La seule règle qui le tient, F, diverge sous taux tenu.

Voies au mainteneur, comme au § 6.3 de la fiche 8 :
- (a) une correction prospective du critère 13, l'ancien verdict restant publié ;
- (b) la réouverture conjointe de C30 (M28), de la conversion linéaire (M22, ADR 0008) et des écarts nominaux (M31, critère 4 (c) de la fiche 7) : résidu de 0,019 point *[05/10/2026 (#84, #80) : maquette perdue à la PR #77, non reproductible ; sous le script, seul le canal des écarts nominaux est isolé, +0,182 point sur r̄_α(10 %) − r̄_α(0) quel que soit ζ (canal dans le modèle complet, non source seule) ; attribution complète renvoyée à C61, au J3]* *[Annotation du 31/12/2026 (#340, M54 ; `macro`, `monnaie`) : « quel que soit ζ » n'est plus vrai qu'à η_D = 0 ; ce canal vaut maintenant +0,163 point à ζ = 4 et +0,172 à ζ = 8.]*. Toute réouverture partielle aggrave l'écart. ~~Même alors, l'écart est de 0,10 à 0,11 point : la voie (b) ne suffit pas seule.~~ (corrigé, C57).
- (c) voie de `monnaie` (§ 6.3) : critère gardé, échec déclaré comme défaut connu, codé en échec attendu au J3, issue. Avis de `macro` (relance du 04/10/2026) : favorable.

Je ne propose aucun seuil nouveau.

**Deux lectures du critère 13** (à trancher) :
- (α) paramètres fixés (s_G fixé, r̄ résidu) : lecture appliquée ci-dessus ;
- (β) état résolu à chaque π\* en lecture (1), r̄ donné : r̄ est alors invariant par construction ; s_G +0,110 point de 0 à 10 % ; C/PIB −0,662 point, dont la valorisation des stocks (C30). Mesure : `uv run python` sur `lib9`, sortie au compte rendu.

Avis : (α) est la seule lecture qui teste quelque chose.

### Options renvoyées à M33 (avis, non tranchées)

- **Lignes 19a** : A8, comme recommandé au § 2. Il exige que s_CB soit écrit par le bloc 8 en phase 1 ; le cas à la main (C-7) le montre exécutable et triangulaire.
- **i_B** : (i) i_B ≡ i_CB. La variante V (taux apparent) n'apporte pas de stabilité au pays joué (§ 3.V) ; je la renvoie au J6 avec la prime.
- **M^G\* et contrôle de caisse** : m = 1 (interprétation), avec la lecture nette du contrôle.
  - Constat : la marge plafonne une hausse de dépense au premier tour à 0,37 % à π̄ = 0, 3,34 % à 2 % et 20,6 % à 10 %. La dépense +5 % du scénario de `jeu` serait rationnée d'environ 1,5 % au premier tour à 2 %.
  - Si `jeu` juge ce rationnement non lisible, m > 1 est une **modification** (borne de la l. 502, décision citant M22). À trancher avec `jeu`.
- **E^CB_0 = 0** : favorable. La dette consolidée égale alors B − M^G, et Π^CB = i_CB M^G/n_a.
- **P2** : lecture (i), garder M^G\* comme encaisse visée.

### Réserves et conditions (à vérifier au premier essai)

Numérotées C51 à C56 sous réserve de l'ordre réel d'intégration.
- **C51 (C49)** : la racine parasite de r̄ (≤ −7,5 %) est exclue par une condition de domaine déclarée en `\limites`. Son voisinage dynamique est à mesurer au J3.
- **C52 (C50)** : θ_H est republié au sens de la l. 1543 (0 sous HS) et sous le sens « vente imprévue » (0,498). La boucle de `sec:menages` est à refaire avec les impôts.
- **C53** : la maquette n'exécute ni le plafond de caisse, ni Tr > 0, ni τ_F > 0. Le J3 mesure le scénario G +5 % avec le plafond.
- **C54 (critère 17 (d3))** : la dette restituée monte de 0,473 point au tour 12 sous la règle, sous le seuil de 0,5 point. Elle monte de 0,603 point en pays joué. Je signale l'écart à `jeu` sans changer le seuil. *[Annotation du 20/12/2026 (F9-17, #111) : ~~0,603~~ en pays joué, chiffre de maquette barré (voir le seuil (d3)) ; 0,473 sous la règle : maquette, non remesuré, renvoyé au J4 (D-d). Ancien texte conservé.]*
- **C55** : ratio de dette bas (environ 26 % du PIB) : calibration de ν_H au J3, sur des sources (critère 22).
- **C56** : symboles proposés au critère 21 :
  - τ_H, Y^{pre}_H, i^{ref} (ou ϱ^{ref}) et T^{rep} pour la reprise : 0 occurrence chacun dans le `.tex` (`grep -c -F`) ;
  - s_G : 4 occurrences de la chaîne, dont « mesures_G_K » ; à vérifier par `docwriter` ;
  - m est déjà pris : le multiplicateur d'encaisse, s'il existe, prendra κ_G (0 occurrence).
- **C57 et C58** : corrections reçues de `monnaie` et intégrées au § 3.Q, au § 3.0 et au § 3.C-7 (04/10/2026), remesurées par `macro`.

### Lectures possibles

- (a) Assiette HS contre assiette Y : un écart de dynamique de 0,1 % au plus ; HS supprime l'impôt sur la part inflationniste des intérêts. Avis : HS.
- (b) T_F : τ_F = 0 au socle, l'assiette HS imposant les dividendes distribués, contre un τ_F actif. Avis : τ_F levier, valeur indicative 0.

### Questions pour `monnaie`

1. A8 et i_B ≡ i_CB sous C-HS : accord ? Π^CB = i_CB M^G/n_a est négatif si i_CB < 0 : quelle ligne pour la part non couverte ?
2. T9 réel reste non nul dans les états déplacés (r̄ ≠ r^ref après un choc permanent) : est-ce compatible avec la règle SN de la fiche 8 ?
3. Les écarts ϖ_L et ϖ_D nominaux sont l'une des trois sources du critère 13 : accepteriez-vous des écarts réels (décision citant M31) ?
4. Option F : la lecture de r̂\* par le bloc 9 est-elle recevable ? Partagez-vous le constat de divergence sous taux tenu ?
5. Leeper : C-HS est-elle « passive » au sens de Leeper (1991), et E « active » ?
6. B est stable ici, contrairement à la cible intégrale de B/PIB de la fiche 6 § 6.6 : différence de forme (PI sur le déficit) ou de maquette ?
7. Valeur stationnaire de s_CB (B_CB/B) sous l'option C de la fiche 8 ?
8. Variante V : la part détenue par la banque centrale qui se reprice immédiatement (critère 10 (c)) suffit-elle à la renvoyer au J6 ?

### Questions pour `jeu`

1. L'assiette de Haig-Simons, « impôt sur le revenu ; les intérêts ne sont imposés qu'au-delà de l'inflation visée », est-elle lisible ? Quel libellé pour T9 (« reprise des intérêts ») ?
2. Valeur par défaut « suivre la règle » avec reprise, et « leviers tenus » en écart déclaré : faut-il exposer la part reprise φ comme levier, puisque φ\* vaut 0,13 à 2 % et 0,49 à 10 % ?
3. M^G\* = paiements bruts : une hausse de dépense au-delà de 3,3 % (2 %) ou de 0,37 % (π\* = 0) est rationnée au premier tour. Coût visible acceptable, ou faut-il m > 1 ?
4. Sur-commande (#53) : plafond de caisse et éviction proportionnelle de C et de I, avec « dépense demandée et exécutée » : suffisant ?
5. Seuil (d3) : 0,473 point sous la règle, 0,603 en pays joué : lecture du seuil ? *[Annotation du 20/12/2026 (F9-17, #111) : ~~0,603~~ en pays joué, chiffre de maquette barré (voir le seuil (d3)) ; 0,473 sous la règle : maquette, non remesuré, renvoyé au J4 (D-d). Ancien texte conservé.]*
6. Après une dépense permanente : glissement +0,161 au tour 120 et +0,085 au tour 240 (contre +0,238 et +0,224) : acceptable ?
7. Taux tenu un point bas : palier +0,396 au tour 120 puis +0,596 au tour 2 400 : un nouveau palier lisible ?
8. Option F : elle ramène le taux neutre à sa référence après un choc permanent, mais diverge si le taux est tenu. Confirmez-vous qu'elle est à écarter ?

### Recommandation en une phrase

Retenir C-HS (reprise réelle intégrale des intérêts, impôt sur le revenu de Haig-Simons retardé, dépense en volume indexée sur la production potentielle) comme règle de référence et valeur par défaut du levier budgétaire, avec le socle commun (A8, i_B ≡ i_CB, M^G\* = paiements bruts, E^CB_0 = 0), et porter au mainteneur le constat qu'aucune règle recommandable de la fiche 9 ne tient le critère 13.

## 6. Avis de l'expert consulté

*Rédigé par `monnaie` le 04/10/2026, comme expert consulté sur trois sujets :*
- *la frontière dette publique : placement, prime, i_B ;*
- *la banque centrale : Π^CB, s_CB, M^G\* ;*
- *la règle de taux et l'option F.*

*Avis porté sur la fiche à l'état `18d2868` (branche `claude/j1-monnaie-etat`, PR #77). Les conditions nouvelles sont numérotées C57 à C63 (§ 6.6), à la suite de C51 à C56 du § 5, sous réserve de l'ordre réel d'intégration.*

*Sources lues :*
- *fiche 9 : § 1 (identités de la dette et de Domar), § 1.1, § 1.4, critères 6 et 8 à 13 avec leurs amendements, § 3 à § 5 ;*
- *fiche 8 : critères 2 et 13, § 5, § 6.3, § 6.6 ;*
- *fiche 7 : critère 4 (c), § 6.1 (Q5, Q8) ;*
- *fiche 6 : § 6.6 et l. 1476 (cible intégrale de B/PIB) ;*
- *fiche 3 : forme SN (`travail.md` l. 324) ;*
- *ADR 0008, I.2 ;*
- *maquette conjointe de `macro` (`m9.py`, empreinte `cbe8da70131a4464`, et `lib9.py`), lue en entier.*

*Calculs :*
- *Les essais sont faits dans un répertoire créé par `mktemp -d` (`…/scratchpad/mon9.Jgu8/`, scripts `qa.py` à `qj.py`, sorties `*.out`). Commande : `/home/user/projet_macro/.venv/bin/python <script>`.*
- *Ils importent `m9.py` et `lib9.py` de `macro` sans les modifier, avec une exception : une copie de `m9.py` ajoute une seule ligne, la règle intégrale pure de la Q6 (`diff` : ligne 191).*
- *Ce sont des **ré-exécutions du même code**, pas une contre-épreuve indépendante.*
- *Les sorties sont des résultats de modèle, sans statut de fait.*

### 6.1 Réponses aux huit questions de `macro`

**Q1 — A8 et i_B ≡ i_CB sous C-HS : accord. Un Π^CB négatif est couvert par l'émission sous α ; la ligne nommée ne joue qu'en cas de placement raté.**
1. **Neutralité de la composition du bilan de la banque centrale.**
   - Sous (i) et i_res = i_CB, l'identité du critère 2 (b) de la fiche 8 se réduit à Π^CB = i_CB(M^G + E^CB)/n_a, quels que soient B_CB, L^CB et Res.
   - Mesure (`qb.py`) : avec s_CB = 0,05 puis 0,5 au lieu de 0, l'écart relatif maximal sur y, p, i, C, YD et T_H, sur 240 tours, vaut 2,2e−16 puis 3,3e−16.
2. **Signe de Π^CB.**
   - Sous E^CB = 0, Π^CB < 0 si et seulement si i_CB < 0.
   - C'est atteignable : la règle n'a pas de plancher (fiche 8, lecture (b)), et i_CB stationnaire vaut 1 % à π̄ = 0.
   - Mesure (`qb.py`), avec i_CB tenu à −0,5 % pendant six tours :
     - Π^CB = −1,18e−4 par pas, soit i_CB·M^G/n_a ;
     - M^G clôt à M^G\* (écart 0) ;
     - E^CB par le stock de clôture vaut 0.
   - Le besoin de la phase 7 contient −Π^CB (`m9.py:184`), calculé en phase 1 (`m9.py:118`). La perte est donc financée par l'émission avant la ligne 16 de 8 (b).
3. **Part non couverte.** Elle n'existe que si deux conditions se réunissent au même tour : i_CB < 0, et un placement raté (entrée ς_B de M31, ou limite C22).
   - J'approuve le point 3 de N-3 : une ligne nommée « perte de la banque centrale non couverte », proposée par le bloc 9 (payeur) en 8 (b), en dernier, sans créance. Sa contrepartie est une baisse de E^CB : la banque centrale constate la perte.
   - À déclarer : ensuite E^CB < 0, et ce niveau reste constant sous M22 (d).
     - Π^CB devient négatif même à i_CB > 0 dès que −E^CB > M^G.
     - La condition E^CB ≥ 0 du critère 2 (b) de la fiche 8 est rompue.
     - La recapitalisation relève du J6.
   - Cas à la main (ii) du critère 12, au J3 (C60).

**Q2 — T9 réel non nul dans les états déplacés : compatible avec la règle de salaire SN (M25) et avec la règle de taux de la fiche 8.**
1. **Mesure** (`qc.py`, `qh.py`), après G +1 % permanent, au tour 5 500 :
   - π − π\* = −1,0e−10 ; prescription − i = 0 ;
   - U − U^eq = −1,1e−11 ; part salariale rapportée à la référence : 5,7e−13 ;
   - Δi = +0,981 point (Fisher : +0,96, soit les +96 pb de `macro`) ;
   - T9/PIB = +0,276 % en permanence ; T_H/PIB = 22,16 %, contre 21,68 %. *[Annotation du 19/12/2026 : chiffres de #88 republiés depuis le moteur (`uv run python outils/trajectoires_apres_choc.py --strict`, empreinte normalisée ~~bbcb8535…~~ ~~08c732ba…~~ 6b322216…). *[Annotation du 21/12/2026 : empreinte republiée après l'issue #274 (libellé « racine de la forme fermée hors du domaine C51 ; non classée » de la racine r̂ = −7,615716 %, φ = 0, ζ = 4, θ_G × 0,95 ; visa P586) ; chiffres et verdict inchangés.]* *[Annotation du 21/12/2026 (#277) : empreinte ~~08c732ba…~~ 6b322216… (règle R277-2 : chiffres lus sur LAPACK ramenés par la règle R271 étendue ; visa du mainteneur du 21/12/2026) ; sortie brute hors durées, chiffres et verdict inchangés.]* θ_G × 1,01 permanent, φ = 1, ζ = 8, T1 : r̂\* − r̄ = ~~≈ +96 pb~~ +70,87 pb (forme fermée +70,87) ; T^cou/PIB = ~~0,276 %~~ 0,2810607 % au pas 5 819 (forme fermée 0,2810607 %). Valeurs barrées : maquette `m9.py`, perdue, calibration indicative, avant que E12 ne gagne −T^cou ; cause de l'écart de −25 pb non établie ; accord des couvertures fortuit (0,29 point de PIB par point de taux sur la maquette, contre 0,397 sur le moteur). ζ = 4 (sensibilité) : ~~+141 pb~~ +141,73 pb, ~~0,42 %~~ 0,5621213 %. Arrivée « ~~à 1,9·10⁻⁸ près au tour 5 500~~ » : grandeur non définie, barrée ; sur le moteur, d(r̂\*) = 7,5·10⁻⁸ au tour 5 500, pour information (#111). Verdict de #88 : tenu, 20 statuts sur 20. Ancien texte conservé.]*
2. **Raisons.**
   - SN lit π^e, U et la part salariale avant impôt : T9 n'y entre pas.
   - La règle de la fiche 8 lit π et r̂\* : T9 n'y entre pas non plus.
   - T9 est une fonction de niveau de i − i^ref, sans action intégrale, avec φ fixe : aucun continuum.
   - r^ref est une constante de l'état résolu, non une estimation. T9 ne lit donc aucun estimateur sans ancre (instabilité 4), contrairement à F (Q4).
3. **Deux déclarations.**
   - (a) Après un choc permanent, l'impôt apparent reste déplacé (T9 ≠ 0). T9 doit être restitué à part (§ 6.7).
   - (b) Sous taux tenu, T9 transmet le taux au budget : il devient négatif si le taux est tenu bas. Cela contribue au palier mesuré par `macro`, +0,396 au tour 120 et +0,596 au tour 2 400, contre +0,155 et +0,085 sous la règle provisoire (non remesuré ici). *[Annotation du 19/12/2026 : taux tenu un point sous sa valeur à l'état résolu, prescription calculée et non appliquée, r̂\* figé (banc de E-8b) : glissement ~~+0,396~~ +0,3251 point au tour 120 et ~~+0,596~~ +0,7319 au tour 2 400 ; il rejoint lentement le palier +0,7401 (E-8b) ; règle provisoire (+0,155, +0,085) barrée, remplacée par C-HS (M33). Valeurs barrées : maquette, calibration indicative, avant E12 ; écart non attribué, seuls ζ et λ_e ayant été testés (#111). Ancien texte conservé.]*
     - Cela rapproche le modèle de l'intention du 17/09/2026 (fiche 8 § 5, point (3)).

**Q3 — Écarts ϖ réels : non pris seuls. Une décision citant M31 n'a de sens que dans un ensemble.**
1. **La mesure du § 3.Q est à corriger.**
   - L'option `spreadreal` (`m9.py:44`) met à l'échelle ϖ dans le revenu stationnaire seulement.
   - Or les écarts sont neutres pour le revenu agrégé (fiche 7 § 6.1, Q5). La neutralisation n'a donc rien mesuré : r̄ est identique à quatre décimales (`qa.py`).
   - Le canal réel est le taux du crédit lu par S-ζ. Avec un écart nominal, ϱ_L = r + ϖ_L/(1 + π̄), qui dépend de π̄ (`m9.py:127` ; `lib9.py:5, 20, 26`).
   - Avec ϖ_L(1 + π\*)/1,02, ϱ_L − r est invariant.
2. **Mesures** (lecture (α), C-HS ; `qe.py`, `qg.py`, `qj.py`) :

   | Neutralisé | r̄ à π\* = 0 | r̄ à 10 % | Écart |
   |---|---|---|---|
   | rien | 1,5363 % | 1,0750 % | 0,461 |
   | écarts, complets | 1,5697 | 1,0018 | 0,568 |
   | C30 + conversion | 0,9757 | 1,0879 | −0,112 |
   | conversion + écarts | 1,6086 | 0,3121 | 1,297 |
   | C30 + écarts | 0,9729 | 1,4025 | −0,430 |
   | **les trois, complets** | **1,0039** | **0,9853** | **0,019** |

   > *Annotation du 05/10/2026 (#84, #80).* Mesures sur la maquette perdue ; le script d'état stationnaire donne, sans variante, 1,632 / 1,146 % (écart 0,486). Les variantes ne sont pas remesurées.

3. **Fond économique.**
   - Un écart réel constant est la cohérence de Fisher exacte avec S1, qui lit ϱ_L sous forme de Fisher.
   - Aucune source que j'ai lue n'établit la dépendance de long terme des écarts à l'inflation.
   - Côté dépôts, Drechsler, Savov et Schnabl (2017, *QJE* 132(4), p. 1819-1876 ; résumé retrouvé, texte non lu) trouvent que les banques américaines **élargissent** l'écart sur dépôts quand le taux directeur monte. Cela ne soutient ni l'écart nominal constant, ni l'écart réel constant. **Contesté** à long terme.
4. **Contrat.**
   - Des écarts réels contrediraient la lettre du critère 4 (c) de la fiche 7, que j'ai écrit : écarts i_L − i_CB et i_CB − i_D identiques à 1e−10 près pour π̄ ∈ {0 ; 2 ; 10 %}.
   - Ils contrediraient aussi M31 (écart constant).
   - Il faudrait une correction prospective de ce critère et une décision citant M31 (C63).
5. **Verdict : non.** Seuls, ils aggravent l'écart (0,461 → 0,568). Ils ne servent qu'à l'intérieur de la voie (b) complète (§ 6.3).

**Q4 — Option F : la lecture de r̂\* est recevable techniquement, mais l'option est à écarter, car elle réintroduit l'instabilité 4 par le budget.**
1. **Techniquement**, r̂\* est une variable d'état d'ouverture du bloc 8 : la lecture est triangulaire, sans cycle. Mais elle transforme un estimateur interne du bloc 8 en contrat d'interface, que la fiche 8 n'a pas publié comme tel.
2. **Divergence confirmée** (`qc.py`, k_F = 0,01, taux tenu −1 point) :
   - glissement +0,345 / −0,591 / +1,045 / +3,238 aux tours 120 / 600 / 1 200 / 2 400 ;
   - prescription − taux tenu = +2,10 / +0,78 / +1,73 / +4,95 points.
3. **Mécanisme.**
   - Sous taux tenu, r̂\* intègre encore l'écart d'inflation sans agir sur le taux : c'est un estimateur sans ancre, l'instabilité 4 du critère 8 (a).
   - F intègre cet estimateur dans τ_H. On obtient une double action intégrale sur l'inflation, portée par le budget.
4. **Pas de contournement admissible.**
   - Geler r̂\* sous taux tenu serait un drapeau de mode (ADR 0002).
   - F deviendrait en outre inerte précisément quand le joueur se sert du levier de taux.

**Q5 — Leeper : la classification ne vaut que par analogie, et le mécanisme diffère.**
1. **Ce que je sais du texte.**
   - Leeper (1991), *JME* 27(1), p. 129-147 : existence vérifiée (IDEAS, sans résumé) ; texte non lu.
   - Selon le résumé retrouvé par moteur de recherche : le taux répond à l'inflation, un impôt forfaitaire répond à la dette réelle, et deux régimes en découlent, monnaie active et budget passif, ou budget actif et monnaie passive.
2. **C-HS est « passive » par analogie.** Le solde primaire absorbe le surcroît d'intérêts que la politique monétaire induit (φ = 1), si bien que le signe de #56 est tenu.
   - Mais T9 ne répond pas au niveau de la dette (∂T9/∂b = i − i^ref = 0 à la référence) : au sens de Leeper, la réponse à la dette est nulle.
   - La dette est stable par r̄ < g (boucle propre 0,999214) et par les normes privées. Le modèle de Leeper, sans croissance, ne couvre pas ce cas.
3. **E est « active » par analogie.** Mais sa divergence (1,001818 à 2 %) ne vient pas d'une dette explosive, puisque la boucle de Domar est stable. Elle vient de la boucle rentière combinée à l'action intégrale monétaire.
4. **Côté monétaire**, a_π = 0,5 < 1 et l'ancre vient de l'action intégrale : ni l'un ni l'autre n'est dans Leeper.
5. **Rédaction proposée** : « dominance budgétaire, par analogie avec Leeper (1991) ; mécanisme : canal rentier, non explosion de la dette ».

**Q6 — Option B stable, contrairement à la cible intégrale de la fiche 6 : c'est une différence de forme, établie sur la même maquette.**
1. **Mesure.** Copie de `m9.py` à une ligne : τ ← τ + (k_B/n_a)(b − b̄), forme de la fiche 6 l. 1476, sans T9 (`qd.py`).

   | Réglage | Rayon | Période |
   |---|---|---|
   | k_B = 0,05 | 1,004152 | 484 tours |
   | k_B = 0,2 | 1,004713 | 235 tours |
   | k_B = 1 | 1,008681 | 106 tours |
   | Option B (λ_τ = 1), même maquette | 0,997149 | — |
   | Intégrale pure k_B = 0,2 avec T9 HS | 0,998976, stable mais lent | 235 tours |

   L'intégrale pure est explosive et oscillante, comme à la fiche 6 § 6.6.
2. **Explication.**
   - La dette intègre les déficits. Une action intégrale seule sur la dette fait donc une double intégration, d'où l'oscillation.
   - La cible de déficit de B donne d − d\* ≈ n_a Δb + (n_a(Γ − 1) + κ)(b − b̄) : un terme proportionnel sur b, qui amortit.
   - De plus, comme le déficit contient i_B B/n_a, B reprend la charge d'intérêts avec un délai 1/λ_τ : c'est un T9 implicite.
3. **Aucun désaccord avec la fiche 6.** B reste écartée pour les motifs du § 5.

**Q7 — Valeur stationnaire de s_CB : 0 au socle. B_CB/B tend vers s_CB, ce qui est neutre pour les allocations mais pas pour la position dans le corridor.**
1. **Convergence.** Sous A8 en croissance équilibrée, B_CB/B tend vers s_CB.
   - Mesure : 0,0274 au tour 240 pour s_CB = 0,05, depuis B_CB,0 = 0.
   - C'est conforme à s_CB(1 − Γ̄^−240) = 0,05 × 0,547.
2. **Seuil de position.** Au-delà de s_CB = M^G/B, soit 0,0686 à 2 % sous C-HS, la banque centrale détient plus de titres que le compte du Trésor.
   - On passe alors à Res > 0 et L^CB = 0 à la clôture. À s_CB = 0,5 : Res/M^G = 2,99 au tour 240.
   - Sans effet sur les revenus sous i_res = i_CB, mais la position nette de la banque (ligne 21, M31) change de signe. À déclarer (C59).
3. **Recommandation.** s_CB est un paramètre d'archétype, valant 0 au test zéro (fiche 8 § 1.5, Q7). Des valeurs non nulles ne prennent sens qu'au J6, avec la prime, quand elles cessent d'être neutres.

**Q8 — Variante V : renvoi au J6 approuvé, mais pas pour ce seul motif.**
1. Le critère 10 (c) est **vide au socle** : avec s_CB = 0, B_CB ≡ 0, et il n'y a rien à « repricer ».
2. Les motifs réels sont :
   - (a) aucun gain de stabilité pour le pays joué : 1,001266 contre 1,001818 (mesure de `macro`) ;
   - (b) i_B ≠ i_CB ajoute (i_B − i_CB)B_CB/n_a à Π^CB. Cela rouvre le point 1 de #26 et la condition Π^CB ≥ 0, et rend s_CB non neutre. C'est donc un levier d'achats, qui relève du J6 ;
   - (c) une décision citant M22 (l. 548) serait nécessaire ;
   - (d) un taux apparent rétrospectif, sans prime ni anticipations, n'est pas une structure par terme. Il est à instruire avec la prime.

### 6.2 Contrôle des chiffres de mon domaine (ré-exécution du même code)

| Grandeur | Publiée (§ 3 à 5) | Ré-exécution | Verdict |
|---|---|---|---|
| r̄ critère 13, C-HS, (α) | +1,536 / +1,075 % | +1,5363 / +1,0750 % | conforme |
| C/PIB, écart de 0 à 10 % | +0,435 / −0,473 | 0,908 | conforme |
| C30 + conversion neutralisés | 0,976 / 1,088 % | 0,9757 / 1,0879 % | conforme |
| « Les trois » neutralisés | 0,112 point | 0,112 en neutralisation incomplète ; **0,019 en neutralisation complète** | **écart de méthode** (Q3) |
| Option F, taux tenu, glissement | +0,345 / −0,591 / +1,045 / +3,238 | idem | conforme |
| φ\* sous HS à 2 % et 10 % | 0,131 / 0,487 | 0,1305 / 0,4871 | conforme |
| Pays joué E-HS | 1,001818 / 1,011036 | idem | conforme |
| Option B (λ_τ = 1) | 0,997149 | idem | conforme |
| Marche de π\* de 2 à 3 %, r̄ | 0,8788 % (tour 2 400, simulation) | 0,8784 % (stationnaire) | conforme |
| E^CB, cas à la main de C-7 (s_CB = 0,5) | « E^CB = 0 » | `main9.py` affiche −3,46e−02 ; le stock de clôture donne 0 | **écart de traçabilité** (C58) |

> *Annotation du 05/10/2026 (#84, #80).* Contrôle fait sur la maquette perdue ; le script d'état stationnaire donne r̄ = 1,632 / 1,146 %, C/PIB à 0 et à 10 % moins à 2 % +0,487 / −0,434 point (écart 0,921 point), marche de 2 à 3 % 0,8185 % (stationnaire, ζ = 4). Les lignes gardent la trace de l'instruction.

L'écart de traçabilité E^CB vient du diagnostic `ECB` de `m9.py:209`, qui somme B_CB d'**ouverture** avec L^CB, Res et M^G de clôture.
- Mesure (`qf.py`) : la sortie vaut −1,5e−03 et −1,5e−02 au tour 240 pour s_CB = 0,05 et 0,5, contre 2e−16 et 4e−16 par le stock de clôture.
- La dynamique n'est pas atteinte. Le contrôle du § 3.0 (« E^CB = 0 à 5,6e−17 ») ne vaut que pour s_CB = 0.

### 6.3 Critère 13 de la fiche 8 (C15) : avis pour la décision par paire

1. **Verdict (α) publié : échec.**
   - L'écart de r̄ vaut ~~0,461~~ ~~0,486~~ ~~−0,008~~ ~~−0,007~~ **−0,068** point entre π̄ = 0 et 10 % (r̄_α(0) − r̄_α(10 %)). Celui de C/PIB vaut ~~0,908~~ ~~0,921~~ ~~0,624~~ ~~0,626~~ **0,559** point (*Annotation du 01/01/2027 (#338, M53 ; décision inchangée) pour les dernières valeurs ; celles d'avant :* *Annotation du 30/12/2026 (#340, M54 ; décision inchangée) pour les dernières valeurs.* *Annotation du 17/11/2026 (M34, #55, #130, #62 ; republication à la table T1, rang 9 de la calibration ; décision inchangée).* table T1, ζ = 8). *[remesure du script d'état stationnaire `outils/etat_stationnaire.py`, 05/10/2026 (#84, #80) : lecture (α), lecture A, norme ϱ̄_L tenue, ζ = 4, décisions du mainteneur du même jour ; valeur barrée : maquette perdue à la PR #77, non reproduite]*
   - La lecture (β) échoue aussi, sur s_G (~~+0,110~~ +**0,101** point) et sur C/PIB (~~−0,662 point~~ ; étendue **0,494** point), remesurées par le script d'état stationnaire (lecture (β), 05/10/2026, étendues max − min : ~~0,110~~ et ~~0,662~~ point ; *Annotation du 17/11/2026 (M34, #130, #62 ; republication à la table T1, rang 9 de la calibration ; décision inchangée).* table T1, étendues 0,101 et 0,494 point) : la lecture ne change pas le verdict.
   - **Avis : (α)**, seule lecture qui teste une statique comparative à paramètres structurels fixés. En (β), s_G, levier budgétaire, devient une variable de calibration.
2. **Diagnostic de `macro` : accord sur l'attribution, désaccord sur le résidu.**
   - La dépendance vient entièrement de trois conventions hors des blocs 8 et 9 : C30 (M28), la conversion linéaire des taux de flux (M22, ADR 0005 point 4, confirmée par l'ADR 0008, I.2) et les écarts nominaux (M31).
   - Une fois les trois complètement neutralisés, l'écart maximal de r̄ sur [0 ; 10 %] vaut 0,019 point (`qi.py`), et non 0,11 *[05/10/2026 (#84, #80) : maquette perdue à la PR #77, non reproductible ; sous le script, seul le canal des écarts nominaux est isolé, +0,182 point sur r̄_α(10 %) − r̄_α(0) quel que soit ζ (canal dans le modèle complet, non source seule) ; attribution complète renvoyée à C61, au J3]* *[Annotation du 31/12/2026 (#340, M54 ; `macro`, `monnaie`) : « quel que soit ζ » n'est plus vrai qu'à η_D = 0 ; ce canal vaut maintenant +0,163 point à ζ = 4 et +0,172 à ζ = 8.]*. Ni C-HS ni la règle de la fiche 8 ne laissent de résidu matériel.
3. **Contribution de chaque source, les deux autres neutralisées** (r̄ à π\* = 0 / 1 / 2 / 3 / 4 / 10 %, `qj.py`) :

   | Source gardée | 0 | 1 % | 2 % | 3 % | 4 % | 10 % |
   |---|---|---|---|---|---|---|
   | C30 seule | 1,609 | 1,244 | 1,000 | 0,827 | 0,697 | 0,312 |
   | Conversion seule | 0,973 | 0,983 | 1,000 | 1,025 | 1,057 | 1,402 |
   | Écarts seuls | 0,976 | 0,988 | 1,000 | 1,012 | 1,023 | 1,088 |

   - C30 domine (−1,30 point) *[05/10/2026 (#84, #80) : maquette perdue à la PR #77, non reproductible ; attribution renvoyée à C61, au J3]*. C'est une non-neutralité comptable porteuse de sens : le levier et les stocks sont à la valeur comptable.
   - La conversion (+0,43) est un artefact de convention. Les écarts pèsent +0,11. *[05/10/2026 (#84, #80) : maquette perdue à la PR #77, non reproductible ; sous le script, seul le canal des écarts nominaux est isolé, +0,182 point sur r̄_α(10 %) − r̄_α(0) quel que soit ζ (canal dans le modèle complet, non source seule) ; attribution complète renvoyée à C61, au J3]* *[Annotation du 31/12/2026 (#340, M54 ; `macro`, `monnaie`) : « quel que soit ζ » n'est plus vrai qu'à η_D = 0 ; ce canal vaut maintenant +0,163 point à ζ = 4 et +0,172 à ζ = 8.]*
   - **Les effets se compensent.** Rouvrir une seule convention, ou deux, porte l'écart entre 0,43 et 1,30 point (tableau de la Q3).
4. **Le critère, mesuré aux bornes, sous-estime la dépendance.** Le profil tel quel est non monotone (`qi.py`) :
   - r̄ = ~~1,536 / 1,203 / 1,000 / 0,878 / 0,813 / 0,799 / 1,075 %~~ **1,632 / 1,264 / 1,000 / 0,818 / 0,706 / 0,656 / 1,146 %** à π\* = 0 / 1 / 2 / 3 / 4 / 6 / 10 % *[remesure du script d'état stationnaire `outils/etat_stationnaire.py`, 05/10/2026 (#84, #80) : lecture (α), lecture A, norme ϱ̄_L tenue, ζ = 4, décisions du mainteneur du même jour ; valeur barrée : maquette perdue à la PR #77, non reproduite]* ;
   - l'écart maximal vaut ~~0,74~~ **0,976** point ;
   - **une marche de cible de 2 à 3 % déplace r̄ de ~~−0,12~~ −0,18 point** à ζ = 4, au-delà du cran d'affichage (−0,08 point à ζ = 8, en deçà). Ce point est à porter à `jeu`, avant l'ouverture du levier de cible (#54).
5. **Deux lectures du « seuil de matérialité ».** J'ai proposé ce seuil.
   - Mon intention était un seuil sur la **dépendance totale** : moins d'un cran d'affichage.
   - Le texte admet une seconde lecture, où le seuil fixerait ce qu'il faut attribuer. L'adopter après observation déplacerait le critère : je ne la soutiens pas.
6. **Voies pour la décision par paire.**
   - **(a) Correction prospective**, l'ancien verdict restant publié : le seuil de 0,1 point porterait sur le résidu, une fois les conventions déclarées neutralisées dans le script de mesure.
     - Elle serait tenue (0,019) *[05/10/2026 (#84, #80) : maquette perdue à la PR #77, non reproductible ; attribution renvoyée à C61, au J3]*.
     - Mais elle change ce qui est testé et laisse une dépendance perceptible près de la référence (point 4).
   - **(b) Réouverture.** Seule la réouverture conjointe des trois conventions atteint le seuil :
     - M28 (C30, `macro`) ;
     - M22 / ADR 0008 I.2 (conversion, `architect`) ;
     - M31 et le critère 4 (c) de la fiche 7 (écarts, `monnaie`).
     - Toute réouverture partielle aggrave l'écart. Le coût est élevé, et C30 n'est pas un artefact.
   - **(b′) Écarts réels seuls** : écartée (0,568 point).
   - **(c) Ma recommandation : garder le critère 13 tel qu'écrit et décider M33 avec l'échec déclaré comme défaut connu du socle.**
     - Le défaut est attribué, chiffré par source et suivi par une issue (proposée en fin de compte rendu).
     - Il est codé en échec attendu au script d'état stationnaire du J3 (P16 (a)).
     - Aucune réouverture n'a lieu sur cette branche. L'issue instruit, au J3, s'il faut traiter C30 ou la conversion, avec une remesure conjointe (C61).
     - **Motif** : le critère protège une propriété perceptible en jeu (point 4). Le redéfinir pour qu'il passe la masquerait. (a) reste acceptable si elle est rédigée pour ce qu'elle est.
7. **M32.** Retenir l'option C de la fiche 8 sur ses propres critères : l'échec du critère 13 ne lui est pas imputable (fiche 8 § 6.3, point 2, confirmé).

### 6.4 Options renvoyées à M33 et stabilité du pays joué

- **A8 : favorable.**
  - s_CB est écrit par le bloc 8 en phase 1. C'est un paramètre d'archétype, valant 0 au socle, avec une contrainte de domaine [0 ; 1].
  - La position Res/L^CB est déclarée au-delà de M^G/B (Q7).
- **i_B ≡ i_CB, lecture (i) : favorable.**
  - Prime nulle déclarée ; corridor dégénéré au socle (i_res = i_B = i_CB) ; délai 0 des lignes 11b et 11c.
  - C'est ce qui rend Π^CB = i_CB(M^G + E^CB)/n_a et s_CB neutre (Q1, Q7).
  - Prime, durée et achats au J6 (Q8).
- **M^G\* = paiements bruts, m = 1, lecture nette : favorable comme interprétation.**
  - **Du côté monétaire, m est neutre pour les revenus sous (i).** Un surcroît x d'encaisse est financé par x de titres :
    - l'État paie i_B x/n_a et en reçoit i_CB x/n_a par Π^CB ;
    - la banque finance x par L^CB, reçoit i_B x et paie i_CB x.
    - Le solde est nul. C'est une algèbre : m n'est pas un paramètre de `m9.py`, donc **non mesuré**.
  - Seul le niveau de L^CB change : L^CB = M^G − B_CB (cas de `main9.py` : 0,316582 − 0,034613 = 0,281969).
  - Le plafond de premier tour dépend de π̄ : 0,37 % à 0, 3,34 % à 2 %, 20,6 % à 10 %. C'est une question de `jeu`. Si `jeu` demande m > 1, je n'ai pas d'objection monétaire ; c'est une modification de la l. 502 citant M22.
- **E^CB_0 = 0 : favorable.** C'est la forme (ii) du critère 2 (a) de la fiche 8, et la condition de Π^CB ≥ 0 à i_CB ≥ 0.
- **P2 : (i)**, garder M^G\* au sens d'encaisse visée.
- **Stabilité du pays joué.**
  - φ\* est confirmé : ≤ 0 / 0,1305 / 0,4871 à π̄ = 0 / 2 / 10 %.
    - *Annotation du 15/10/2026 (#65).* Sous l'assiette E12 amendée le 04/10/2026 (−T^cou_t, § 8), φ\* = 0,174 / 0,650 à 2 / 10 % (≤ 0 à 0 %) (`outils/maquette_conjointe.py`) ; 0,1305 / 0,4871 ont été mesurés avant l'amendement.
  - Sans reprise (E-HS), l'écart double en 382 tours (≈ 32 ans) à 2 % et en **63 tours (≈ 5 ans) à 10 %** (`qg.py`). *[Annotation du 15/11/2026 (#132, rang 6 de J3-d2) : 381 tours (maquette 381,6 = ln 2/ln 1,001818 ; « 382 » arrondissait) ; le moteur mesure 381 et 63 tours en régime linéaire, et 320 et 31 tours par la méthode du choc de 1 % (F11), qui ne sont pas des racines (`sec:finances_publiques-conditions` de la spécification).]*
  - Recommandation, en trois points :
    - la reprise est automatique (φ = 1), et le levier d'impôt du joueur est τ_H, T9 s'y ajoutant ;
    - φ n'est **pas** exposé comme levier, son seuil de stabilité bougeant avec π̄ : ce serait un mur invisible ;
    - « leviers tenus » ne serait qu'un écart déclaré, sur avis de `jeu`, avec l'indicateur « charge d'intérêts financée par le déficit ».

*Complément de `monnaie` du 04/10/2026, après l'avis de `jeu` (§ 7) :*

**M^G\* et le multiplicateur m, après l'avis de `jeu` (cliquet à π̄ = 0)**

1. **Je reçois le constat de `jeu` sans le remesurer.** `jeu` l'a mesuré sur une copie de `m9.py` à laquelle il a ajouté le plafond G^plan ≤ M^G d'ouverture :
   - une baisse de 5 % pendant 12 tours, suivie d'un retour, reste rationnée 79 tours à π̄ = 0 [27/11/2026 (#171, n° 1 ; P274, P269) : remesuré sur le moteur à la table T1, 28 tours (13 à 40), plafond de E1 levé au tour 41 sans réactivation sur 120 pas ; socle complet à π̄ = 0, bloc 9 dérivé dans les tests, encaisse visée de E8 à ν_G = 1 ; `tests/invariants/test_socle_complet.py::test_cliquet_de_l_encaisse_egale_a_un_pas_de_paiements` ; valeur de la maquette non réécrite] ;
   - m = 1,1 supprime tout rationnement dans ces scénarios.

   Le mécanisme est confirmé par la forme fermée. Le plafond limite la hausse de G d'un tour au suivant à m/(Γ̄·s_G) − 1, où s_G = G/P (P : paiements bruts du pas) vaut 0,99467 à π̄ = 0, 0,96342 à 2 % et 0,78637 à 10 %. À π̄ = 0, les intérêts ne pèsent presque rien dans P, si bien que la dépense ne peut presque pas remonter.

2. **Effet sur Res et L^CB (critère 11 (e)).**
   - Sous E^CB = 0, s_CB = 0 et la position nette de la banque (M31), Res reste nul à la clôture et L^CB = M^G = m·P.
   - Passer de m = 1 à m = 1,1 relève L^CB de 0,1·P, soit environ +0,0019 année de PIB à 2 %. Pour mémoire, M^G/(12 PIB) vaut 0,018904 à m = 1.
   - L'identité du critère 11 (e) tient : Res − L^CB baisse de (m − 1)P.
   - Le seuil de s_CB au-delà duquel Res devient positif monte avec m : il vaut m·M^G/B, soit 0,0686 × m à 2 % (C59 à lire avec ce facteur).

3. **Effet sur les revenus : nul au socle.**
   - Sous i_B = i_res = i_CB, l'encaisse supplémentaire est financée par des titres.
   - L'État paie i_B(m − 1)P/n_a et reçoit autant par Π^CB, qui vaut i_CB·M^G/n_a.
   - La banque finance les titres par L^CB, au même taux.
   - Ce résultat vient d'une algèbre et n'est pas mesuré : m n'est pas un paramètre de `m9.py`.
   - **Au J6** (prime, durée, i_B ≠ i_CB), le portage de l'encaisse coûtera (i_B − i_CB)(m − 1)P/n_a par pas. Ce coût est à déclarer.

4. **Valeur de m : un calcul de premier tour sur la forme fermée, non une mesure.**
   - Pour la propriété « hausse de 10 % de la dépense d'un tour au suivant sans rationnement », il faut m ≥ 1,10·Γ̄·s_G, soit **1,0959** à π̄ = 0, 1,0633 à 2 % et 0,8733 à 10 %.
   - Pour le retour après une baisse de 5 %, il faut environ m ≥ Γ̄·s_G/0,95, soit 1,0488 à π̄ = 0. Ce calcul est approché : P a baissé pendant la phase basse.
   - **m = 1,1 tient donc la propriété de `jeu` avec 0,4 % de marge seulement à π̄ = 0.** Il faut confirmer m sur la maquette avec plafond, en particulier pour une cible inférieure à 0 si le levier de cible le permet.
   - Je recommande de fixer m à partir de la propriété écrite par `jeu`, avant l'essai, avec une marge déclarée, plutôt que de retenir 1,1 tel quel.

5. **Qualification.** m > 1 contredit deux passages de la spécification : la l. 502 (« n'excède pas les paiements bruts d'un pas ») et la l. 2064 (M^G\* « n'est pas un paramètre »). C'est une **modification**, ce qui exige :
   - une décision citant M22 ;
   - une annotation du point 13 de l'ADR 0005 par `architect`, dont la qualification range déjà m > 1 en modification ;
   - le constat que m est un paramètre déclaré du bloc 9.

   Je n'ai pas trouvé de règle sans paramètre qui tienne la propriété : une telle règle porterait de toute façon un niveau de marge.

**Couverture des intérêts (T9) en levier distinct : accord avec `jeu`, et amendement de C62**

- **Accord** sur la forme proposée par `jeu` : un levier propre, distinct du barème τ_H, à deux valeurs.
  - « Couverture intégrale » (φ = 1) : valeur de la règle et valeur par défaut.
  - « Intérêts financés par le déficit » (φ = 0) : écart déclaré, accompagné de ses deux précurseurs.
  - Un changement du barème garde la couverture.
- **Ce qui reste exclu, c'est un curseur continu.** Le seuil de stabilité φ\* vaut ≤ 0 / 0,13 / 0,49 à π̄ = 0 / 2 / 10 %. Les mesures de `jeu` montrent aussi qu'à φ = 0,5 et 10 %, le taux directeur devient presque inerte (P_36 −0,015 % [27/11/2026 : hors du domaine du levier (M33), non remesuré à T1, #111]). *[Annotation du 30/12/2026 (#340, M54) : φ\* est sans objet à 0 et 2 % et vaut 0,483 à 10 % (0,246 depuis le rappel de dette, #338) ; refus maintenu, voir l'annotation du 30/12/2026, fin du § 7.]*
- **C62, rédaction amendée** : « φ n'est pas un levier continu. La couverture des intérêts est un levier distinct du barème, à deux valeurs, 1 par défaut et 0 en écart déclaré. Sont publiés φ\* par π̄, et les temps de doublement sous φ = 0 : 382 tours à 2 % et 63 tours à 10 %. » *[Annotation du 15/11/2026 (#132, rang 6 de J3-d2) : 381 tours (maquette 381,6 = ln 2/ln 1,001818 ; « 382 » arrondissait) ; le moteur mesure 381 et 63 tours en régime linéaire, et 320 et 31 tours par la méthode du choc de 1 % (F11), qui ne sont pas des racines (`sec:finances_publiques-conditions` de la spécification).]*
- À signaler : à 10 %, φ = 0 double l'écart en 5 ans environ. L'affichage des précurseurs n'est donc pas facultatif.

### 6.5 Avis général

**Favorable à l'option C-HS**, avec le socle commun du § 3.N (A8, i_B ≡ i_CB, M^G\* = paiements bruts en lecture nette, E^CB_0 = 0). Motifs dans mon domaine :
- elle neutralise le canal rentier à fréquence nulle sans lire d'estimateur (contrairement à F) ;
- elle est compatible avec SN et avec la règle de la fiche 8 dans les états déplacés (Q2) ;
- elle laisse Π^CB et s_CB neutres ;
- elle tient le signe de #56.

**Écartées** : A et B (§ 5) ; F, qui réintroduit l'instabilité 4 (Q4) ; V, renvoyée au J6 (Q8).

**Réserves** :
1. Le critère 13 est en échec, et je recommande la voie (c) (§ 6.3).
2. Il faut corriger le § 3.Q et le § 3.C-7 (C57, C58).
3. Pays joué : la reprise est automatique, sans levier φ (§ 6.4).

### 6.6 Conditions transmises

- **C57 (fiche 9, § 3.Q et § 5, `macro`).**
  - Republier la décomposition avec des écarts réels complets : revenu et taux réel du crédit lu par S-ζ (`m9.py:127`, `lib9.py:5, 20, 26`).
  - Résidu des trois sources : 0,019 point, au lieu de 0,112. Publier aussi le tableau par source et le profil de r̄ sur [0 ; 10 %].
- **C58 (fiche 9, § 3.0 et § 3.C-7, `macro`).**
  - Calculer E^CB par le stock de clôture (diagnostic de `m9.py:209`).
  - Citer pour le cas à la main une sortie qui affiche 0, non −3,46e−02.
  - Refaire le contrôle « E^CB = 0 » avec s_CB > 0.
- **C59 (fiches 8 et 9, J3).**
  - Tester la neutralité de s_CB sous i_B = i_res = i_CB.
  - Déclarer la borne s_CB ≤ M^G/B (0,0686 à 2 %), au-delà de laquelle Res > 0 et L^CB = 0 à la clôture.
- **C60 (fiche 9, critère 12 (c) ; fiche 8, critère 2 (b) ; J3).**
  - Ligne « perte de la banque centrale non couverte » : bloc 9, 8 (b), en dernier, sans créance, contrepartie −ΔE^CB.
  - Elle n'est active que si i_CB < 0 et que le placement rate au même tour. Ensuite, E^CB < 0 est déclaré, et la condition Π^CB ≥ 0 est rompue.
  - Cas (ii) du critère 12. Recapitalisation au J6.
- **C61 (critère 13, toute réouverture de C30, de la conversion ou des écarts).** Remesurer le critère conjointement sur les trois sources : elles se compensent, et une réouverture isolée aggrave l'écart (jusqu'à 1,30 point).
- **C62 (fiche 9, `jeu`, J4).** φ n'est pas un levier. Publier φ\* par π̄, ainsi que les temps de doublement de E (382 et 63 tours). *[Annotation du 15/11/2026 (#132, rang 6 de J3-d2) : 381 tours (maquette 381,6 = ln 2/ln 1,001818 ; « 382 » arrondissait) ; le moteur mesure 381 et 63 tours en régime linéaire, et 320 et 31 tours par la méthode du choc de 1 % (F11), qui ne sont pas des racines (`sec:finances_publiques-conditions` de la spécification).]*
- **C63 (fiche 7, critère 4 (c)).** Si des écarts réels sont retenus un jour, corriger le critère de façon prospective (lettre nominale) et prendre une décision citant M31.

### 6.7 Points signalés à `jeu` (non tranchés)

- **Taux neutre et cible.** Une marche de cible de 2 à 3 % déplace r̄ de ~~−0,12~~ **−0,18** point, et de ~~+0,54~~ **+0,632** point de 2 à 0 % (§ 6.3, point 4) *[remesure du script d'état stationnaire `outils/etat_stationnaire.py`, 05/10/2026 (#84, #80) : lecture (α), lecture A, norme ϱ̄_L tenue, ζ = 4, décisions du mainteneur du même jour ; valeur barrée : maquette perdue à la PR #77, non reproduite]*. C'est perceptible au cran d'affichage.
- **Impôt apparent après un choc permanent.** T9 reste à +0,28 % du PIB : à restituer à part (« reprise des intérêts »).
- **Pays joué sans reprise à cible haute.** L'écart double en 5 ans environ à 10 %.
- **Plafond de caisse.** Il dépend de π̄ (0,37 % à 3,34 % à 0 et 2 %) ; m > 1 n'a pas de coût monétaire au socle.

## 7. Avis de `jeu`

*`jeu`, 04/10/2026 (issue #73, jalon 2), sur la fiche à l'état `18d2868` (branche `claude/j1-monnaie-etat`, PR #77). Réponses aux huit questions de `macro` (§ 5, l. 950 à 959).*

**Chiffres.**
- Aucun moteur n'existe encore. J'ai rejoué la maquette conjointe `m9.py` de `macro` (§ 3.0, empreinte `cbe8da70131a4464`), copiée sans modification dans un répertoire temporaire, avec mes propres scénarios vus du joueur (neuf scripts hors dépôt, 04/10/2026, interpréteur du `.venv` du projet).
- **Deux ajouts déclarés**, sur une copie distincte, pour les questions 3 et 4 :
  - le plafond du plan de dépense sur l'encaisse d'ouverture, G^plan_t ≤ M^G_t (§ 3.N-3 (1), l. 551), que la maquette n'exécute pas (C53) ;
  - une encaisse visée M^G\* = m × paiements bruts, avec m = 1 ou 1,1, et une variante indexée sur la dépense tendancielle.

  Sans ces ajouts, la copie reproduit `m9.py`.
- **Mes remesures retrouvent** les valeurs du § 3 :
  - dette restituée +0,473 point au tour 12 et +0,599 au tour 60 (G +5 % pendant 12 tours) ;
  - glissement +0,214 / +0,161 / +0,085 / −0,006 aux tours 60 / 120 / 240 / 600 (G +1 % permanente) ;
  - palier +0,580 au tour 12 et +0,396 au tour 120 (taux tenu −1 point) ;
  - rayons du pays joué 1,001818 et 1,011036 ;
  - option F : +0,345 / −0,591 / +1,045 / +3,238 aux tours 120 / 600 / 1 200 / 2 400.
- Ce sont des résultats de maquette, non des faits. Le cran d'affichage est de 0,1 point. La fenêtre de partie va de 60 à 120 tours (`docs/exigences.md`, O5, l. 41).

**Question ludique de la fiche.** Le bloc porte les trois leviers budgétaires du joueur et la contrepartie de tous les autres : chaque décision finit dans le solde et la dette. Quatre questions en découlent :
- chaque levier budgétaire a-t-il un effet identifiable, au bon tour, avec un coût visible ?
- la règle de référence est-elle une boussole que le joueur peut suivre ou quitter instrument par instrument, sans basculer à son insu dans un autre régime ?
- la dette porte-t-elle la trace des décisions, sans effacement gratuit ni signe trompeur ?
- un mécanisme comptable (encaisse, sur-commande) crée-t-il un mur ou un cliquet invisible ?

### 7.A, 7.B, 7.D, 7.E, 7.F, 7.L et 7.V (brièvement)

- **A : à revoir.**
  - Une dépense qui baisse quand la dette monte est lisible (§ 3.A-8, l. 453).
  - Mais l'écrêtage [0,6 ; 1,6] fait un mur invisible.
  - L'option est instable à 2 % (1,003214).
  - Une hausse de taux y devient expansionniste.
- **B : à revoir.**
  - Le taux d'imposition bouge sans levier du joueur : c'est une boîte noire.
  - La cible de dette devient un levier caché du taux réel (−2,03 points par point de cible).
  - L'option repose sur un historique et des drapeaux (critère 19).
- **D : à revoir.** « Plus de dette, plus d'impôt » est lisible, mais l'arrivée dépend d'un gain que le joueur ne voit pas (§ 3.D-8, l. 702).
- **E (leviers tenus, intérêts financés par le déficit) : à revoir comme valeur par défaut ; lisible comme écart déclaré** (réponse 2).
  - À 2 %, une hausse de taux d'un point pendant 12 tours relève P_36 de +0,033 % [remesuré ~~+0,049 %~~ à T1, socle complet, configuration (A) ; annotation du 27/11/2026 sous la table φ ; +0,050 % à λ_e = 0,30, calé par #163, annotation du 02/12/2026 sous la même table]. *[Annotation du 19/12/2026 : Remesuré à λ_e = 2,5 (décision M38) : P_36 à φ = 0 / 1 = +0,072 / −0,176 % à π̄ = 2 % et +0,409 / −0,153 % à 10 % (~~+0,050 / −0,111~~ et ~~+0,242 / −0,096~~ à λ_e = 0,30, reproduits à λ_e = 0,30 sur le code courant) ; écart de r̂\* à l'ouverture du pas 35 : +1,21·10⁻⁴ / −4,87·10⁻⁴ par an à 2 % et +8,66·10⁻⁴ / −4,32·10⁻⁴ à 10 %. Les signes ne changent pas (#111). Ancien texte conservé.]*
    - *[Annotation du 30/12/2026 (#340, M54) : signe d'avant l'épargne sensible au taux, non republié ici ; voir l'annotation du 30/12/2026, fin du § 7.]*
  - Après G +5 % pendant 12 tours : *[Annotation du 19/12/2026 : Chiffres du pays joué (φ = 0, G +5 % pendant 12 tours) : barrés. Ils sont remplacés par la condition C62, republiée sur le moteur en régime linéaire (décision M34). Sous une boucle divergente, une lecture à tour fixe croît avec le tour choisi et ne fait pas repère. Voir la combinaison 1 de #89 (#111). Ancien texte conservé.]*
    - à 2 %, la dérive est lente mais visible : i +0,68 point et dette +1,32 point au tour 120 ;
    - à 10 %, elle est explosive : glissement +1,09 point au tour 120, +5,95 au tour 240.
- **F : à écarter** (réponse 8).
- **L : sans objet**, ramenée à F ou à N-6.
- **V : à garder pour le J6.**
  - Une hausse de taux qui pèse sur plusieurs années serait un mécanisme lisible.
  - Mais la variante ôte la contrepartie du tour même (T9 et lignes 11b et 11c au délai 0), et elle ne stabilise pas le pays joué (§ 3.V).

### 7.C Option C-HS — reprise réelle intégrale, assiette de Haig-Simons retardée

- **Récit en une phrase** : « l'État dépense une part constante de la production potentielle et impose le revenu des ménages du mois précédent ; quand le taux des titres dépasse son niveau de référence, l'impôt couvre le surcroît d'intérêts, et il le rend quand le taux est en dessous ». Il n'y a ni seuil, ni gain caché, ni état d'arrivée réglé par une vitesse.
- **Ce que voit le joueur** (π̄ = 2 %, sans plafond de caisse, sauf mention) :
  - *taux d'imposition +1 point* : production −0,838 % au tour 8, solde sur 12 tours +0,791 point au tour 12, dette −0,529 point au tour 12 (§ 3.C-8, l. 664) ; en permanence : glissement −1,25 point au tour 12, dette −2,44 au tour 60 et −10,97 au tour 600, consommation −0,96 % au tour 60 ;
  - *dépense +5 % pendant 12 tours* :
    - production +1,445 % au tour 6, puis **−1,41 % au tour 18** ;
    - glissement +2,82 points au tour 12, puis −1,58 au tour 24 ;
    - taux directeur +1,55 point au tour 12 ;
    - dette +0,473 point au tour 12, au plus +0,693 au tour 30, sous la moitié de ce maximum au tour 193 ;
  - *hausse de taux d'un point* : T9 de +0,257 % du PIB dès le tour même. C'est la dette consolidée (0,257 année de PIB) multipliée par l'écart de taux. *[Annotation du 19/12/2026 : T9 (couverture des intérêts T^cou, E4) ~~+0,257 %~~ +0,3535 % du PIB au tour 1 (pas 0) d'une hausse du taux directeur d'un point (K-A(1), table T1, π̄ = 2 %, φ = 1) : c'est la dette consolidée d'ouverture, ~~0,257~~ 0,3535 année de PIB à la calibration de la décision M34, multipliée par l'écart de taux, identité de E4 (`uv run python outils/trajectoires_apres_choc.py --strict` : 0,353496 point). Valeur barrée : calibration indicative (#111). Ancien texte conservé.]*
- **Gagnants et perdants d'une hausse de taux.**
  - Au tour 1, le revenu disponible des ménages ne bouge pas (+0,000 %) : le supplément de dividendes de la banque est repris exactement par T9.
  - Au tour 12, il recule de ~~0,43 %~~, parce que les dividendes des entreprises endettées baissent.

    > *Annotation du 05/10/2026 (`macro`, rang 6 de la branche n° 4 bis ; P26).* Le chiffre « au tour 12, il recule de 0,43 % » a été mesuré sur la maquette de `jeu` sous l'**assiette brute** de l'impôt des ménages, avant la décision du mainteneur du 04/10/2026 (assiette nette de la couverture des intérêts, E12, `70b5771`). Sous l'assiette nette, la couverture n'est plus reprise une seconde fois par l'impôt sur le revenu : le chiffre est **caduc** et n'est pas remplacé. Son signe et son ampleur sont à remesurer sur la maquette conjointe au J3 (#65). La spécification ne le cite pas. Le chiffre de +0,39 % sous E (φ = 0) n'est pas touché par ce changement, la couverture y étant nulle ; il reste « non remesuré ».

  - Sous E, il **monte** de 0,39 %. *[Annotation du 19/12/2026 : revenu disponible sous « intérêts financés par le déficit », hausse d'un point aux tours 1 à 12 : ~~+0,39 %~~ +0,60 % au tour 12 (pas 11), écart au contrôle apparié sous φ = 0 ; valeur de maquette barrée, configuration non établie, non comparée (#111). Ancien texte conservé.]*
  - Le récit devient : « taux haut : l'État reprend aux contribuables ce qu'il verse aux épargnants ; les entreprises endettées perdent ».
  - Le signe contre-intuitif de #56 disparaît sous la règle.
- **Aucune remise à zéro gratuite** dans la fenêtre de partie.
  - Après une dépense transitoire, la dette reste au-dessus du contrôle jusqu'au tour 193 au moins à la moitié de son maximum. Elle revient ensuite vers le ratio que fixent les normes privées (identité du § 1).
  - C'est une transition longue, à déclarer, non un effacement.
  - Une consolidation permanente, à l'inverse, baisse durablement la dette : −11 à −16 points au tour 1 200.
- **Stratégies.**
  - Relance financée par le déficit : production d'abord, puis inflation, hausse des taux et contrecoup au tour 18.
  - Relance financée par l'impôt (G +1 % permanente et taux d'imposition +0,253 point) : aucune traîne d'inflation (+0,002 point au tour 60), mais la consommation recule de 0,33 %.
  - Consolidation : dette en baisse et désinflation (−0,84 point au tour 60).
  - Ces trois approches sont viables, avec des coûts différents et visibles. Aucune n'est dominante dans les scénarios joués.
- **Risques.**
  - *Fixer le barème éteint-il T9 ?* Le critère 19 (l. 316) le laisse lire ainsi (réponse 2, condition 1).
  - *Cliquet de l'encaisse à basse inflation* (réponse 3).
  - *Dette qui baisse quand on dépense, à 10 %* (réponse 5).
  - *Relance suivie d'une récession au tour 18* : elle est explicable par la hausse du taux (+1,55 point), à dire dans l'aide.
  - *Fenêtre longue* : après G −5 % permanente, la consommation est à −2,92 % au tour 600, alors qu'elle était à +0,02 % au tour 120. Le signe est contre-intuitif hors de la fenêtre de partie. Je le signale à `macro` pour le simulateur de 60 ans (J4), sans le juger.
- **Verdict : lisible**, sous les conditions 1 à 9.
- **Autres assiettes.**
  - C-WB est **à revoir** : traîne de 36,7 point-années, que j'avais signalée à la fiche 8.
  - C-Y est **à clarifier** : elle impose les intérêts nominaux, d'où une dépendance à l'inflation que le joueur ne peut pas attribuer.
  - C-Yhi est acceptable, mais sa traîne est plus longue (12,9 point-années).

### Réponses aux huit questions de `macro`

1. **Assiette et libellé de T9 : à clarifier.**
   - *Assiette.* Le libellé « Impôt sur le revenu des ménages » convient, avec l'infobulle : « porte sur les salaires, dividendes et intérêts du mois précédent ; les intérêts des dépôts n'y entrent qu'au-delà de l'inflation visée ».
   - Le retard d'un tour se dit dans l'infobulle : une récession ne réduit l'impôt qu'au tour suivant.
   - Le tableau du tour montre le **barème** τ_H, qui est le levier, et le **taux apparent**, c'est-à-dire l'impôt rapporté à l'assiette. Les deux ne coïncident que si T9 est nul.
   - *T9.* « Reprise des intérêts » est ambigu (reprise de quoi ?). Je propose « **couverture des intérêts** », avec l'infobulle : « quand le taux des titres publics dépasse son niveau de référence (taux réel de référence plus cible d'inflation), l'impôt couvre le surcroît d'intérêts payé sur la dette ; en dessous, il le rend ».
   - Ordre de grandeur à afficher : « un point de taux au-dessus de la référence = dette/PIB × 1 point du PIB d'impôt par an ». Mesure : +0,257 % du PIB au tour 1, pour une dette consolidée de 0,257 année de PIB. *[Annotation du 19/12/2026 : T9 (couverture des intérêts T^cou, E4) ~~+0,257 %~~ +0,3535 % du PIB au tour 1 (pas 0) d'une hausse du taux directeur d'un point (K-A(1), table T1, π̄ = 2 %, φ = 1) : c'est la dette consolidée d'ouverture, ~~0,257~~ 0,3535 année de PIB à la calibration de la décision M34, multipliée par l'écart de taux, identité de E4 (`uv run python outils/trajectoires_apres_choc.py --strict` : 0,353496 point). Valeur barrée : calibration indicative (#111). Ancien texte conservé.]*
   - Le taux de référence i^ref s'affiche à côté de i_B.
2. **φ comme levier : à revoir s'il est continu ; lisible en levier distinct à deux valeurs.**
   - Mesure, rayon et P_36 après une hausse de taux d'un point pendant 12 tours :

     | φ | 0 | 0,1 | 0,25 | 0,5 | 1 |
     |---|---|---|---|---|---|
     | π̄ = 2 % : rayon | ~~1,000866~~ ~~1,000900~~ ~~1,000969~~ ~~1,000968~~ ~~0,999954~~ 0,998886 | ~~1,000565~~ ~~1,000573~~ ~~1,000569~~ ~~0,999702~~ 0,998667 | ~~1,000101~~ ~~1,000070~~ ~~0,999974~~ ~~0,999976~~ ~~0,999325~~ 0,998346 | ~~0,999292~~ ~~0,999194~~ ~~0,998995~~ ~~0,998997~~ ~~0,998699~~ 0,997831 | ~~0,997490~~ ~~0,997255~~ ~~0,997026~~ ~~0,997027~~ ~~0,997410~~ 0,996879 |
     | π̄ = 2 % : P_36 | +0,033 % | +0,001 % | −0,045 % | −0,112 % | −0,226 % |
     | π̄ = 10 % : rayon | ~~1,007656~~ ~~1,008142~~ ~~1,010017~~ ~~1,009982~~ ~~1,005613~~ 1,001123 | ~~1,006516~~ ~~1,006914~~ ~~1,008341~~ ~~1,008316~~ ~~1,004526~~ 1,000659 | ~~1,004676~~ ~~1,004939~~ ~~1,005765~~ ~~1,005752~~ ~~1,002798~~ 0,999983 | ~~1,000664~~ ~~1,000683~~ ~~1,000716~~ ~~1,000715~~ ~~0,999926~~ 0,998914 | ~~0,997553~~ ~~0,997463~~ ~~0,997449~~ ~~0,997890~~ 0,997021 |
     | π̄ = 10 % : P_36 | +0,463 % | +0,327 % | +0,164 % | −0,015 % | −0,248 % |

     > *Annotation du 17/11/2026 (M34, #55, #130, #62, #45 ; republication à la table T1, rang 9 de la calibration ; décision inchangée).* Rayons des deux lignes, maquette conjointe (`outils/maquette_conjointe.py`, lecture (c), pire des deux régimes, table T1, ζ = 8), à φ = 0 / 0,1 / 0,25 / 0,5 / 1 : 1,000891 / 1,000585 / 1,000115 / 0,999293 / 0,997460 à 2 % et 1,008216 / 1,007014 / 1,005077 / 1,000784 / 0,997414 à 10 % ; valeurs d'origine de la table, mesurées avant l'amendement de E12 : ~~1,001818 / 1,000575 / 0,999076 / 0,997792 / 0,997486~~ et ~~1,011036 / 1,008794 / 1,005564 / 0,999488 / 0,997558~~. À la table T1, la boucle diverge encore à 10 % pour φ = 0,5 et ne se stabilise à 2 % qu'au-delà de φ = 0,25 : le motif du refus d'un curseur continu tient. Les lignes P_36 (trajectoires) et la note du 15/10/2026 restent à la calibration indicative, non remesurées ici ; le seuil de couverture qui stabilise vaut 0,286 et 0,632 à la table T1 (spécification, `sec:finances_publiques-impots`).

     > *Annotation du 30/11/2026 (#131, P415, P433 ; remesure de la maquette ; décision inchangée).* Rayons des deux lignes remesurés par `outils/maquette_conjointe.py` (lecture (c), pire des deux régimes, table T1, ζ = 8) sous la forme (L) de BC2, en logarithme, qu'exécute le moteur depuis le commit `c80306f` : à φ = 0 / 0,1 / 0,25 / 0,5 / 1, ~~1,000866 / 1,000565 / 1,000101 / 0,999292 / 0,997490~~ et ~~1,007656 / 1,006516 / 1,004676 / 1,000664 / 0,997553~~ ; remesurés le 01/12/2026, à la première calibration de #163 : ~~1,000900 / 1,000573 / 1,000070 / 0,999194 / 0,997255~~ à 2 % et ~~1,008142 / 1,006914 / 1,004939 / 1,000683 / 0,997463~~ à 10 % ; remesurés le 02/12/2026, λ_e calé par #163 rouverte sous Ball, 1994 (PR #240 ; `uv run python outils/maquette_conjointe.py`, commit `8033e51`) : ~~1,000969 / 1,000569 / 0,999974 / 0,998995 / 0,997026~~ à 2 % et ~~1,010017 / 1,008341 / 1,005765 / 1,000716 / 0,997449~~ à 10 % ; remesurés le 12/12/2026, après la décision M38 (#259) : ~~1,000968 / 1,000569 / 0,999976 / 0,998997 / 0,997027~~ à 2 % et ~~1,009982 / 1,008316 / 1,005752 / 1,000715 / 0,997449~~ à 10 % ; remesurés le 30/12/2026, avec l'épargne sensible au taux (#340, M54) : ~~0,999954 / 0,999702 / 0,999325 / 0,998699 / 0,997410~~ à 2 % et ~~1,005613 / 1,004526 / 1,002798 / 0,999926 / 0,997890~~ à 10 % ; remesurés le 01/01/2027, avec le rappel de dette (#338, M53) : 0,998886 / 0,998667 / 0,998346 / 0,997831 / 0,996879 à 2 % et 1,001123 / 1,000659 / 0,999983 / 0,998914 / 0,997021 à 10 %. Ceux de l'annotation du 17/11/2026 avaient été mesurés sous la forme (A) : ~~1,000891 / 1,000585 / 1,000115 / 0,999293 / 0,997460~~ et ~~1,008216 / 1,007014 / 1,005077 / 1,000784 / 0,997414~~. Ses deux constats tenaient jusqu'à la première calibration de #163 : à 10 %, la boucle diverge encore pour φ = 0,5 ; à 2 %, elle ne se stabilisait qu'au-delà de φ = 0,25. À la calibration de #163 sous Ball (1994), le premier tient ; le second ne tient plus, le rayon à φ = 0,25 étant sous 1 à 2 % ; le motif du refus d'un curseur continu tient par le premier (décision M33 inchangée). Le seuil de couverture qui stabilise vaut ~~0,244~~ et ~~0,604~~, puis, depuis #340, ~~0,483~~ et, depuis #338, 0,246 à 10 % et sans objet à 2 % (~~0,270~~ et ~~0,615~~ à la première calibration de #163 ; ~~0,282~~ et ~~0,620~~ avant #163 ; ~~0,286~~ et ~~0,632~~ sous la forme (A)) ; il recule continûment avec λ_e (avis de `macro`, 02/12/2026), sans qu'aucun verdict ne change. *[Annotation du 30/12/2026 (#340, M54) : les deux constats ci-dessus sont dépassés. À 2 %, la boucle est amortie quelle que soit φ ; à 10 % et à mi-couverture, elle l'est aussi, à peine (nettement depuis le rappel de dette, #338). Le refus du curseur continu reste décidé (M33) ; son motif est désormais que le seuil se déplace avec l'inflation, absent à 2 %, présent à 10 %.]*

     > *Annotation du 27/11/2026 (#171, n° 6 ; P275, P269 ; remesure sur le moteur ; décision inchangée).* P_36 = 100 (p^choc_36/p^contrôle_36 − 1), en %, où p est l'indice des prix du tour (phase 5). Il est lu au tour 36 (pas 35) contre le contrôle apparié (même état initial résolu, mêmes tables). Le choc est une hausse du taux décidé d'un point au-dessus de la prescription de la règle aux tours 1 à 12, sans réinitialiser l'action intégrale : c'est la configuration (A) du critère 15 de la fiche 8, décidée le 04/10/2026. Mesure sur le socle complet (blocs 2 à 9), table T1, ν_G = 1,15 (`tests/invariants/test_socle_complet.py::test_p36_d_une_hausse_de_taux_aux_deux_valeurs_de_phi`). À φ = 0 / 1 : +0,049 / −0,100 % à π̄ = 2 %, et +0,226 / −0,085 % à π̄ = 10 %. Écart de r̂\* (choqué − contrôle) à l'ouverture du tour 36 (pas 35) : +1,08·10⁻⁴ / −2,35·10⁻⁴ par an à 2 %, et +5,70·10⁻⁴ / −2,18·10⁻⁴ par an à 10 %. Sous φ = 0, la mesure est lue sur un sentier qui diverge lentement (rayon supérieur à 1, voir la note du 17/11/2026) : la valeur au tour 36 dépend de l'horizon de lecture. Aux deux inflations, la hausse de taux reste désinflationniste sous « couverture intégrale » et devient inflationniste sous « intérêts financés par le déficit ». L'inversion de signe qui fait de φ = 0 un écart déclaré se retrouve sur le moteur ; c'est le régime déclaré du critère 15 de la fiche 8. Le refus d'un curseur continu (M33) n'est pas remesuré ici (colonnes intermédiaires, #111). Les valeurs du tableau ont été mesurées sur la maquette de `jeu`, à la calibration indicative. Elles ne sont pas réécrites et ne se comparent pas terme à terme aux nouvelles : le modèle, la calibration et la configuration du choc diffèrent. Les colonnes φ = 0,1 / 0,25 / 0,5 sont hors du domaine du levier (M33) : elles ne sont pas remesurées et sont renvoyées à #111 ; leurs valeurs restent à la calibration indicative. Ces mesures ne valent ni verdict de P1 du critère 15 de la fiche 8 (seul le signe de P_36 est mesuré, sans l'écart cumulé de production ; exigence au J4), ni P3 (grandeur différente), ni résultat final (J3-e).

     > *Annotation du 02/12/2026 (#163 ; remesure sur le moteur à λ_e = 0,30 ; décision inchangée).* Mêmes définition, configuration et banc, λ_e calé par #163 (`uv run pytest -q -s tests/invariants/test_socle_complet.py -k p36`, au commit `dae8831`). À φ = 0 / 1 : +0,050 / −0,111 % à π̄ = 2 % (~~+0,049 / −0,100 %~~) et +0,242 / −0,096 % à π̄ = 10 % (~~+0,226 / −0,085 %~~). Écart de r̂\* à l'ouverture du tour 36 (pas 35) : +1,06·10⁻⁴ / −2,58·10⁻⁴ par an à 2 % (~~+1,08·10⁻⁴ / −2,35·10⁻⁴~~) et +5,46·10⁻⁴ / −2,25·10⁻⁴ par an à 10 % (~~+5,70·10⁻⁴ / −2,18·10⁻⁴~~). Les signes ne changent pas : l'inversion de signe sous φ = 0 se retrouve à la nouvelle calibration.

     > *[Annotation du 19/12/2026 : Remesuré à λ_e = 2,5 (décision M38) : P_36 à φ = 0 / 1 = +0,072 / −0,176 % à π̄ = 2 % et +0,409 / −0,153 % à 10 % (~~+0,050 / −0,111~~ et ~~+0,242 / −0,096~~ à λ_e = 0,30, reproduits à λ_e = 0,30 sur le code courant) ; écart de r̂\* à l'ouverture du pas 35 : +1,21·10⁻⁴ / −4,87·10⁻⁴ par an à 2 % et +8,66·10⁻⁴ / −4,32·10⁻⁴ à 10 %. Les signes ne changent pas (#111). Ancien texte conservé.]*

   - Un curseur φ aurait une zone dangereuse qui se déplace avec l'inflation, sans signal. À φ = 0,5 et 10 %, le taux directeur devient presque inerte (P_36 −0,015 % [27/11/2026 : hors du domaine du levier (M33), non remesuré à T1, #111]) : le budget désactiverait en silence le levier monétaire.
   - *Annotation du 15/10/2026 (#65, remesure ; décision inchangée, motif renforcé).* Sous l'assiette E12 amendée le 04/10/2026 (−T^cou_t, § 8), rayons (lecture (c)) à φ = 0 / 0,1 / 0,25 / 0,5 / 1 : 1,001818 / 1,000927 / 0,999364 / 0,998471 / 0,997118 à 2 % et 1,011036 / 1,009342 / 1,006885 / 1,002898 / 0,997045 à 10 % (`outils/maquette_conjointe.py`). À φ = 0,5 et 10 %, la boucle diverge : le taux directeur n'y est pas « presque inerte », il cesse de stabiliser. Les P_36 ne sont pas remesurés (trajectoires, #111). Le refus d'un curseur continu en est renforcé (M33) ; à porter à `jeu`.
   - **Préférence** : la couverture des intérêts est un **levier propre**, distinct du barème, à deux valeurs.
     - « Couverture intégrale » (φ = 1) : valeur de la règle et valeur par défaut.
     - « Aucune couverture : intérêts financés par le déficit » (φ = 0) : écart déclaré, avec la mention et deux précurseurs, l'écart au solde primaire stabilisant et l'écart de r̂\* à sa valeur initiale.
   - Le joueur qui change le barème τ_H **garde** la couverture.
   - C'est une lecture du critère 19, dont l'exemple (« sous T9 si le taux d'imposition est fixé ») laisse lire l'inverse. Elle est soumise au mainteneur.
   - Ce n'est pas un drapeau de mode : c'est une valeur de levier, d'un paramètre déjà présent (φ).
3. **Rationnement au premier tour sous m = 1 : à revoir.**
   - Mesure avec le plafond G^plan ≤ M^G d'ouverture (ajout déclaré) :

     | Scénario | π̄ = 0, m = 1 | π̄ = 2 %, m = 1 | m = 1,1 (0 et 2 %) |
     |---|---|---|---|
     | G +5 % pendant 12 tours | rationnée les 12 tours (exécuté/demandé 0,956 au tour 1) | tour 1 seul (0,985) | aucun rationnement |
     | G +10 % pendant 12 tours | 12 tours (0,913) ; **même effet que +5 %** | tours 1 et 2 (0,941 ; 0,972) | aucun |
     | G +20 % et +100 % | volume de G +2,0 % au tour 6 dans les deux cas | volume +19,0 % au tour 6 dans les deux cas | — |
     | G −5 % pendant 12 tours, puis retour | **rationnée 79 tours** (13 à 90) [27/11/2026 : 28 tours (13 à 40) sur le moteur à la table T1, π̄ = 0, ν_G = 1 (#171, n° 1 ; P274)] ; production −2,96 % ; dette −11,8 points au tour 60, contre −0,67 sans plafond | 2 tours (13 et 14) | aucun |

   - À π̄ = 2 %, le coût est lisible s'il est affiché : un tour de rationnement pour +5 %.
   - À π̄ = 0, le levier de dépense sature dès +0,37 % par tour. Une baisse temporaire devient un **cliquet** : on ne peut plus revenir au niveau antérieur pendant 79 tours, sans aucun signal [27/11/2026 : 28 tours sur le moteur à la table T1 (#171, n° 1 ; P274) ; le seuil de +0,37 % par tour vaut 0,85 % à la table T1 (spécification, `sec:finances_publiques-depense`)]. C'est un piège irréversible à l'échelle d'une partie, et une asymétrie artificielle entre pays peu et très inflationnistes.
   - Une encaisse indexée sur la dépense tendancielle (m = 1) supprime presque le cliquet (10 tours à π̄ = 0) mais rationne toute hausse pendant 12 tours : ce n'est pas la solution.
   - **Préférence** : m > 1, par exemple 1,1 (M^G/(12 PIB) passe de 0,0183 à 0,0201 à π̄ = 0), ce qui est une **modification** (l. 502, décision citant M22, § 5, l. 917). Une autre règle conviendrait si elle tient la propriété suivante, que je propose d'écrire avant l'essai du J3 : « aucun rationnement de caisse pour une hausse de dépense de 10 % d'un tour au suivant, ni au retour d'une baisse de 5 % pendant 12 tours, à π̄ ∈ {0 ; 2 ; 10 %} ».
   - Si m = 1 est retenu, le plafond de trésorerie du tour s'affiche **dans la saisie du levier**, avant la décision.
4. **Sur-commande (#53) : à clarifier.**
   - Le rationnement proportionnel du bloc production ne mord presque jamais : seulement 5 % de dépense non servie pour G doublée pendant 12 tours.
   - Le vrai coût est le prix. Le plan est en u.m. au prix attendu, si bien que l'inflation ronge le volume (glissement +11,6 points au tour 12 pour G +20 %, sans plafond).
   - Sous plafond de caisse à 2 %, l'excès au-delà d'environ 3,3 % par tour est coupé à la saisie.
   - La sur-commande n'est donc pas gratuite. Mais « dépense demandée et exécutée » ne dit pas **pourquoi** l'exécution manque : il faut décomposer l'écart en trois causes, à savoir le plafond de trésorerie (phase 2), le prix plus haut que prévu (volume obtenu sous le volume visé) et la production non servie (phase 5).
   - L'éviction de C et de I se lit sur leurs volumes, qui sont déjà au tableau.
5. **Seuil d3 : lisible ; le seuil ne bouge pas.**
   - *Lecture du texte* (critère 17 (d3), l. 314) : le seuil de 0,5 point au tour 12 et l'exigence « au-dessus du contrôle au tour 60 » portent sur la « configuration de pays joué ». Sous la règle, seul le tour de demi-retour est publié.
   - E tient le seuil : +0,603 au tour 12, +1,073 au tour 60. C-HS publie :
     - +0,473 au tour 12, soit 4,7 crans, au-dessus des deux crans du critère (h) ;
     - +0,599 au tour 60 ;
     - un maximum de +0,693 au tour 30, sous sa moitié au tour 193 (+0,471 et +0,585 avec le plafond de caisse).
   - L'intention du seuil (pas d'effacement gratuit, effet perceptible) est tenue sous la règle.
   - La valeur par défaut du levier devient la règle, alors que d3 a été écrit quand le pays joué tenait ses leviers. Je ne propose pas de déplacer le seuil.
   - **Fait nouveau, à 10 %** : sous C-HS, la dette restituée **baisse** au tour 12 (−0,153 point) et ne repasse au-dessus du contrôle qu'au tour 23. Sous E, elle monte de +0,084. L'encours, lui, monte (+2,16 %), mais le PIB nominal monte plus vite (glissement +3,0 points) et T9 suit le taux. Le joueur y lirait « dépenser réduit la dette ».
   - Ce n'est pas un critère : c'est une infobulle (condition 6). L'archétype à 10 % entre dans le scénario O2 du J4.
    - *[Annotation du 20/12/2026 (`macro`, sur avis de `jeu`, F9-17, #111 ; renvoi au § 7.E, « Après G +5 % pendant 12 tours ») : « E tient le seuil » reste publié ; il n'a plus de mesure en vigueur. Les chiffres de E (pays joué, G +5 % pendant 12 tours ; φ = 0 dans le moteur), ~~+0,603 au tour 12~~, ~~+1,073 au tour 60~~ et, à 10 %, ~~+0,084~~, sont barrés avec ceux du § 7.E : maquette de `jeu`, avant l'amendement de E12 ; configuration de la maquette non établie identique à φ = 0 du moteur. Sous φ = 0, la boucle conjointe diverge (C62 : écart doublé en 716 tours à 2 %, 70 tours à 10 %) : une lecture à tour fixe y dépend de l'horizon, nettement à 10 %. C62 caractérise cette configuration ; elle ne mesure pas (d3). Le seuil et sa lecture (configuration de pays joué, ci-dessus) sont inchangés ; (d3) est jugé au J4, en pays joué et sous la règle (§ 9.6, ligne « Seuils de `jeu` »). Les chiffres sous C-HS (+0,473, +0,599, +0,693 au tour 30, tour 193 ; −0,153 à 10 %) restent ceux de la maquette, non remesurés, renvoyés au J4 (D-d). Ancien texte conservé.]*
6. **Traîne après une dépense permanente : à clarifier.**
   - Sous C-HS : +0,214 / +0,161 / +0,085 aux tours 60 / 120 / 240, avec un taux directeur à +0,65 point au tour 120. Sous la règle provisoire de la fiche 8 : +0,238 et +0,224.
   - L'écart reste au-dessus d'un cran au tour 60 : il est signalé au titre du critère 17 (h) (iii).
   - Il est **attribuable** : la même dépense financée par le barème (+0,253 point) ne laisse que +0,002 au tour 60 et −0,006 au tour 120, au prix d'une consommation à −0,33 %.
   - Le récit au joueur : « une dépense permanente financée par le déficit entretient l'inflation et fait monter le taux pendant des années ; financée par l'impôt, elle évince la consommation ».
   - Condition 7 : l'aide le dit, et le solde primaire stabilisant le montre.
7. **Palier sous taux tenu : lisible.**
   - Taux tenu un point bas :
     - glissement +0,58 au tour 12, de +0,36 à +0,43 entre les tours 24 et 120 ;
     - production +0,21 % au tour 12, +0,04 % au tour 120.
   - Le récit tient en une phrase : « un taux tenu bas donne une inflation durablement plus haute, sans relance durable ».
   - La dérive vers +0,54 au tour 600 sort de la fenêtre de partie et reste sous deux crans.
   - La consommation à −0,48 % au tour 120 reste un signe contre-intuitif à déclarer (fiche 8, condition 8) : l'inflation ronge l'épargne, que les ménages reconstituent. *[Annotation du 30/12/2026 (#340, M54) : le signe des premiers tours s'inverse ; voir l'annotation du 30/12/2026, fin du § 7.]*
   - *[Annotation du 19/12/2026 (`jeu`, sur remesure, #111 ; visée par `macro`) : moteur, `uv run python outils/trajectoires_apres_choc.py --strict`, bloc K-T(−0,01 ; ∞ ; hors), r̂\* figé (BC2 hors de la boucle). Le verdict « lisible » ci-dessus reste publié ; il devient **à clarifier**. Pas de pic au tour 12 : le glissement saute d'environ trois crans la première année (+0,266 point au tour 12), puis rejoint lentement le palier de +0,7401 (E-8b) : +0,302 / +0,279 / +0,304 / +0,325 aux tours 24 / 36 / 60 / 120, +0,387 au tour 240, +0,552 au tour 600, +0,732 au tour 2 400 ; dans la fenêtre de partie, la hausse des tours 12 à 120 (+0,06 point) reste sous un cran, et le joueur voit à peu près un palier, à 36 % du palier de long terme au tour 12 et 44 % au tour 120. « Reste sous deux crans » est faux, et le critère était mal invoqué : les deux crans du critère 17 (h) (i) sont un plancher de perceptibilité à 12 tours, pas un plafond qui rendrait une dérive négligeable ; la dérive de +0,227 point des tours 120 à 600 relève du critère 17 (h) (iii), à déclarer, et sa cause, qui n'est pas r̂\* (figé), n'est pas attribuée (#273). Production +0,30 % au tour 12 et +0,20 % au tour 24, puis à moins de 0,03 % du contrôle des tours 120 à 600 ; consommation en volume −0,13 % / −0,46 % / −0,68 % / −1,27 % aux tours 12 / 60 / 120 / 600 : le signe contre-intuitif (fiche 8, condition 8) grandit avec la durée ; niveau des prix +3,03 % au tour 120. Récit au joueur : « tenir le taux un point bas relève l'inflation d'environ trois dixièmes dès la première année, puis la pousse encore lentement pendant des décennies ; la production ne gagne qu'un temps ; la consommation recule. » Ancien texte conservé.]*
8. **Option F : à écarter, confirmé.**
   - Dans la fenêtre de partie, F ne se distingue pas de C-HS : après G +1 % permanente, glissement +0,139 au tour 120, contre +0,161, et barème déplacé de +0,03 point. Son avantage, ramener le taux neutre à sa référence, est donc imperceptible.
   - Son défaut est un piège à retardement dans le simulateur de 60 ans. Sous taux tenu, le glissement passe à −0,59 au tour 600, +1,05 au tour 1 200 et +3,24 au tour 2 400, avec un barème qui bouge seul de +0,59 puis −1,56 point.
   - Tenir le taux est un geste ordinaire du joueur, et l'impôt qui bouge seul est la boîte noire de B.

### Critère 19 : verdict par option

| Option | Décompte (§ 4, l. 556) | « Suivre la règle » comme valeur de levier | Prescription restituable au tour | Verdict |
|---|---|---|---|---|
| A | écrêtage, T^disp | sur G, multiplicatif | oui, mais avec un mur à 0,6 et 1,6 | **à revoir** |
| B | historique, 4 drapeaux, état τ | sur τ, qui bouge seul | trajectoire de τ, cible de dette qui fixe r̄ | **à revoir** |
| C-HS | 1 paramètre, T9, 1 état | s_G et τ_H constants, couverture intégrale | triviale (niveaux) plus montant de T9 | **lisible**, sous les conditions 1 et 2 |
| C-WB / C-Y / C-Yhi | 0 ou 1 état | idem | idem | à revoir / à clarifier / lisible |
| D | + φ_b | idem plus rappel | oui, mais l'arrivée dépend de φ_b | **à revoir** |
| E | aucun | absence de règle | solde stabilisant | **lisible comme écart déclaré** ; à revoir comme valeur par défaut |
| F | + k_F, état τ | τ déplacé par la règle | divergence hors fenêtre | **à écarter** |

### Indicateurs (critère 17 (a))

| Indicateur | Niveau | Verdict | Motif ou point à clarifier |
|---|---|---|---|
| Dette brute, fin du mois, en % du PIB des 12 derniers mois | tableau du tour | **lisible** | 28,2 % à 2 % ; infobulle : dette nette et part de la banque centrale ; infobulle « le PIB nominal croît plus vite que la dette » quand le ratio baisse alors que l'encours monte (réponse 5) |
| Soldes primaire et public sur 12 tours | tableau du tour | **lisible** | — |
| Solde primaire stabilisant et écart au solde réalisé | tableau du tour | **lisible** | Précurseur de l'écart « aucune couverture » |
| Charge d'intérêts nette, i_B et i^ref | tableau du tour | **à clarifier** | i^ref affiché à côté de i_B (réponse 1) |
| Couverture des intérêts (T9) en % du PIB | tableau du tour | **à ajouter** | Ligne distincte de l'impôt ; règle « dette/PIB × écart de taux » |
| Barème τ_H et taux apparent | tableau du tour | **à clarifier** | Deux lignes (réponse 1) |
| Dépense demandée, exécutée et causes de l'écart | tableau du tour | **à clarifier** | Plafond de trésorerie, prix, non servi (réponse 4) |
| Plafond de trésorerie du tour | saisie du levier | **à ajouter si m = 1** | Annonce le rationnement avant la décision (réponse 3) |
| i_B − croissance nominale | fiche détaillée | **à clarifier** | Point contesté (critère 22) : jamais présenté comme une règle de soutenabilité |
| Encaisse en tours de paiements | fiche détaillée | **hors du tableau** | Vaut m par construction : indicateur mort |
| Émission par souscripteur ; part de la banque centrale | fiche détaillée | **lisible** | B_CB = 0 au socle, mention « constant au socle » |
| Parts non payées | événement | **lisible** | Avec « Adjudication non couverte » (fiche 7, condition 7) |

### Préférence motivée

- **Ma préférence va à C-HS**, comme celle de `macro`.
  - **Mes motifs propres** :
    - une règle en une phrase ;
    - une hausse de taux qui ne distribue plus de revenu aux épargnants aux frais du déficit (ΔYD = 0 au tour 1) ;
    - trois approches budgétaires viables, aux coûts visibles ;
    - aucune remise à zéro gratuite dans la fenêtre de partie ;
    - le piège de la fiche 8 (réponse 5) fermé par défaut.
  - **Les motifs de `macro`**, que je ne juge pas : critères 1 à 16, 18 et 20 à 23.
- **Deux réserves** qui conditionnent ma préférence et que `macro` n'a pas posées :
  - la couverture des intérêts doit être un levier distinct du barème ;
  - m = 1 crée un cliquet à basse inflation.
- **Classement** : C-HS > C-Y > C-Yhi > D > C-WB > B > A. F est écartée. E est hors classement, comme écart déclaré. L et V sont hors classement (V au J6).
- **Lectures du § 5.** (a) HS : accord. (b) τ_F comme levier de valeur 0 : sans enjeu ludique au socle. P2 (i) : sans enjeu ludique.
- **Coût en fidélité.**
  - Le levier distinct de couverture et m > 1 sont des **choix de conception**. `macro` dira ce qu'ils coûtent : pour m, la borne de la l. 502 ; pour la couverture, la lecture du critère 19.
  - Libellés, infobulles et décomposition de l'exécution sont des choix de restitution.

### Conditions demandées au § 9

1. **Couverture des intérêts, levier distinct du barème**, à deux valeurs : « couverture intégrale », qui est la règle et la valeur par défaut, et « aucune couverture : intérêts financés par le déficit », écart déclaré avec mention et précurseurs. Changer le barème ne touche pas la couverture. Lecture du critère 19 soumise au mainteneur.
2. **Encaisse du Trésor sans cliquet** : m > 1, ou une règle qui tient la propriété de la réponse 3. À défaut, le plafond de trésorerie s'affiche dans la saisie du levier.
3. **Libellés** : « impôt sur le revenu des ménages », avec l'infobulle de l'assiette et du retard ; « couverture des intérêts », avec son infobulle et i^ref.
4. **Barème et taux apparent** sur deux lignes ; T9 en ligne propre, en % du PIB.
5. **Dépense demandée, exécutée et causes de l'écart** (trésorerie, prix, non servi), avec les volumes de C et de I.
6. **Infobulle de la dette** quand le ratio baisse alors que l'encours monte ; un archétype à π̄ = 10 % dans le scénario O2 du J4.
7. **Aide** : une dépense permanente non financée entretient l'inflation et le taux (réponse 6) ; une relance est suivie d'un contrecoup au tour 18 *(Annotation du 24/12/2026, #316 : valeur de maquette ; sur le moteur, creux au tour 23, −0,79 % après +5 % de dépense pendant 12 tours)* ; un taux tenu bas réduit la consommation (fiche 8, condition 8). *[Annotation du 30/12/2026 (#340, M54) : la dernière phrase n'est plus exacte, l'aide est à réécrire ; voir l'annotation du 30/12/2026, fin du § 7.]*
8. **Tableau levier → indicateur → délai → contrepartie** (critère 17 (c)) :

   | Levier | Indicateur | Délai | Contrepartie |
   |---|---|---|---|
   | Barème τ_H | impôt, solde, production, glissement | impôt au tour n, sur l'assiette du tour n − 1 ; production à son pic au tour 8 | revenu disponible des ménages au tour n, consommation au tour n + 1 |
   | Dépense publique | dépense exécutée, production, dette | tour n ; production au tour 3 ; glissement en deux crans avant le tour 12 | émission et dépôts des entreprises au tour n ; plafond de trésorerie si m = 1 |
   | Transferts | revenu disponible des ménages, production | tour n ; production au tour 7 | solde et émission au tour n |
   | Couverture des intérêts | T9, solde stabilisant | tour n | revenu disponible des ménages au tour n ; signe d'une hausse de taux |
   | Taux directeur, vu du budget | charge d'intérêts, T9 | tour n | revenu des épargnants repris par T9 au tour n |

9. **Fenêtre longue** : pour le simulateur de 60 ans, `macro` dit si la consommation à −2,92 % au tour 600 après G −5 % permanente est un comportement à déclarer.

### Seuils (critère 17 (d) et (h))

- (d1) tenu : solde +0,791 point au tour 12 ; production −0,838 % au tour 8.
- (d2) tenu : +0,290 % (G +1 %) ; +1,445 % (G +5 %).
- (d3) tenu en pays joué (E) : +0,603 au tour 12, +1,073 au tour 60. Publié sous la règle : +0,473 au tour 12, +0,599 au tour 60, demi-retour au tour 193. Non tenu à 10 % dans les deux configurations (−0,153 et +0,084). C'est une mesure publiée, non un déplacement de seuil. *[Annotation du 20/12/2026 (F9-17, #111 ; voir le § 7.E et la réponse 5 de `jeu`) : « tenu en pays joué (E) », et « non tenu à 10 % » pour E, restent publiés ; ils n'ont plus de mesure en vigueur. ~~+0,603~~, ~~+1,073~~ et, à 10 %, ~~+0,084~~ : chiffres de maquette de la configuration E (φ = 0 dans le moteur), barrés avec ceux du § 7.E ; sous φ = 0, la boucle conjointe diverge (C62 : 716 tours à 2 %, 70 tours à 10 %). Les chiffres sous la règle (+0,473, +0,599, tour 193, −0,153) restent ceux de la maquette, non remesurés, renvoyés au J4 (D-d). Seuil et lecture inchangés ; (d3) est jugé au J4, en pays joué et sous la règle (§ 9.6). Ancien texte conservé.]* *[Annotation du 30/12/2026 (#340, M54) : 716 et 70 tours dépassés : aucun doublement à 2 %, 124 tours à 10 %.]*
- (h) (i) tenu par les trois leviers.
- (h) (ii) tenu : pic de production au tour 6 ou 8, pic du glissement au tour 12.
- (h) (iii) déclaré : demi-vie dominante de 275 tours. Écarts signalés au tour 60 :
  - production −0,116 % (G +5 % pendant 12 tours) ;
  - glissement +0,214 (G +1 % permanente), attribuable (réponse 6).
  - *[Annotation du 20/12/2026 (décision du mainteneur du 20/12/2026, précision prospective ; anciens verdicts publiés inchangés) : l'« écart résiduel au tour 60 » s'entend comme la distance au palier, |e_60 − ē|, où ē est l'écart au contrôle à l'arrivée ; même lecture au critère 19 (e) (iii) de la fiche 8. Pour les chocs ci-dessus, ē = 0 : lecture inchangée. Sous taux tenu un point bas (réponse 7, annotation du 19/12/2026), ē = +0,7401 (E-8b) et e_60 = +0,3044, soit une distance de 0,436 point de glissement, au-delà d'un cran comme l'écart au contrôle (+0,304) ; production +0,059 % au tour 60, sous un cran dans les deux lectures (+0,0005 % au tour 2 400). Aucun verdict n'est modifié ; attribution renvoyée à #273.]*
- Aucun seuil nouveau. La propriété de la réponse 3 est proposée pour l'essai du J3, à écrire avant lui.

**Issue proposée par `jeu`** (création soumise au mainteneur ; corps dans le compte rendu de la session, PR #77) : « J4 — restitution du bloc État et dette : couverture des intérêts distincte du barème, assiette libellée, dépense demandée et causes de l'écart, solde stabilisant ». Commentaire proposé sur #73 : cliquet de l'encaisse sous m = 1 à basse inflation.

*Annotation du 30/12/2026 (#340, décisions M54, P711 et P712 ; mesures de `macro`, textes de la présente fiche non réécrits).* Depuis que l'épargne des ménages dépend du taux réel des dépôts, plusieurs énoncés de cette fiche ne décrivent plus que l'ancien modèle. L'état de référence et la décision M33 sont inchangés. Détail : spécification, `sec:finances_publiques-conditions`, `sec:finances_publiques-restitution` et `sec:calibration`.
- **Hausse de taux sous « intérêts financés par le déficit » (φ = 0).** La consommation baisse dès le tour n + 1, avec ou sans couverture : −0,76 % sous φ = 0 et −1,09 % sous φ = 1 pour un point (E-7a, π\* = 2 %). Le « signe inversé » n'est donc plus vrai à court terme. À 2 %, la hausse ne relève plus le revenu des ménages qu'aux deux premiers tours, et le glissement est de 0,72 point plus bas au tour 12. *[Annotation du 31/12/2026 (`monnaie`) : « qu'aux deux premiers tours » ne vaut que pour le début. Le revenu passe ensuite sous le contrôle jusqu'au tour 22, repasse au-dessus aux tours 23 à 29, puis à partir du tour 43, de peu (+0,04 % au tour 60, +0,13 % au tour 120). Sonde hors dépôt.]*
- **Textes d'aide à réécrire avant l'ouverture du levier (#82).** « Un taux tenu bas réduit la consommation » : c'est l'effet tardif, non le premier. Un taux tenu haut réduit d'abord la consommation, puis finit par la relever (+0,87 % au tour 120). La mention « une hausse du taux directeur relève le revenu des ménages et peut entretenir l'inflation » est inexacte à 2 %. `jeu` réécrit ces phrases. *[Annotation du 31/12/2026 (P718, révisant la mention de M33 ; `monnaie`, `jeu`) : nouveau texte de la mention : « intérêts financés par le déficit : une hausse du taux directeur freine moins la consommation et l'inflation, parce que l'impôt ne reprend pas aux ménages le surcroît d'intérêts que leur verse l'État ; si elle dure des années, elle perd de sa force contre l'inflation et peut finir par l'entretenir, surtout quand l'inflation visée est haute ».]*
- **φ\* et pays joué (C62).** Rayons sous φ = 0 à 0 / 2 / 10 % : 0,998806 / 0,999954 / 1,005613. φ\* est sans objet à 0 et 2 %, et vaut 0,483 à 10 %. À 2 %, la boucle n'est plus explosive, mais un écart ne perd la moitié de sa taille qu'en 15 000 tours environ ; à 10 %, il double en 124 tours. « Sous φ = 0, la boucle diverge » n'est donc plus vrai qu'à 10 %.
- **Boucle de la dette.** Un point de PIB de dépense permanente porte la dette consolidée d'arrivée à +21,2 points de PIB au lieu de +16,0, pour un taux neutre de +3,28 points au lieu de +3,59 (π\* = 2 %). La hausse passe d'abord par le crédit net des entreprises à 0 et 2 %, par la richesse des ménages à 10 %.
- **Plage d'usage des leviers (P712)** : domaine garanti de l'investissement, |Δϱ_L| ≤ 10 points. Les bornes « garanti » en viennent ; « B » est la dette brute nulle, « C51 » le domaine du taux neutre. Source : `uv run python outils/plage_des_leviers.py`.

| π\* | Barème τ_H | Dépense θ_G, multiple | Transferts θ_Tr |
|---|---|---|---|
| 0 % | 22,260 (garanti) à ~~26,153 % (B)~~ 28,416 % (C51) | ~~×0,9546 (B)~~ ×0,8791 (C51) à ×1,1161 (garanti) | 0 à 2,594 % (garanti) |
| 2 % | 22,340 (garanti) à ~~27,326 % (B)~~ 28,323 % (C51) | ~~×0,9117 (B)~~ ×0,8832 (C51) à ×1,1121 (garanti) | 0 à 2,517 % (garanti) |
| 10 % | 22,633 (garanti) à 28,032 % (C51) | ×0,8933 (C51) à ×1,1010 (garanti) | 0 à 2,251 % (garanti) |

*Annotation du 01/01/2027 (#148 ; M57, P748).* « B » n'est plus une borne : un État dont la dette est éteinte garde l'excédent au Trésor, et l'arrivée existe. Les valeurs barrées sont les seuils où la dette s'éteint. La borne de rigueur est désormais le domaine déclaré (C51), non une limite économique : spécification, `sec:finances_publiques-stationnaire`.

*Annotation du 02/01/2027 (#338, rappel de dette de M53 ; valeurs visées, P768 et P769 ; `docwriter`).* **Les chiffres de l'annotation du 30/12/2026 datent d'avant le rappel de dette**, sauf la consommation au tour n + 1 et le glissement au tour 12, inchangés. En vigueur :
- **Textes d'aide.** Un taux tenu un point plus haut finit par relever la consommation de 0,85 % au tour 120 (0,87 avant).
- **φ\* et pays joué (C62).** Rayons sous φ = 0 à 0 / 2 / 10 % : 0,997950 / 0,998886 / 1,001123. φ\* est sans objet à 0 et 2 %, et vaut 0,246 à 10 %. À 2 %, un écart perd la moitié de sa taille en 622 tours ; à 10 %, il double en 618 tours. Ces valeurs valent à la dette de référence : à 2 % et dette élevée, la boucle est instable sans couverture.
- **Boucle de la dette.** Un point de PIB de dépense permanente porte la dette consolidée d'arrivée à +9,96 points de PIB, pour un taux neutre de +1,57 point (π\* = 2 %). La hausse passe d'abord par le crédit net des entreprises à 0 et 2 % ; à 10 %, par la richesse des ménages d'abord pour le barème et les transferts, à parts voisines pour la dépense.
- **Plage d'usage des leviers.** Bornes de la commande citée ci-dessus :

| π\* | Barème τ_H | Dépense θ_G, multiple | Transferts θ_Tr |
|---|---|---|---|
| 0 % | 18,584 (garanti) à 32,255 % (C51) | ×0,7549 (C51) à ×1,2537 (garanti) | 0 à 6,074 % (garanti) |
| 2 % | 19,103 (garanti) à 31,581 % (C51) | ×0,7793 (C51) à ×1,2321 (garanti) | 0 à 5,581 % (garanti) |
| 10 % | 20,112 (garanti) à 30,344 % (C51) | ×0,8204 (C51) à ×1,1945 (garanti) | 0 à 4,647 % (garanti) |

## 8. Décision du mainteneur

> *Annotation du 29/12/2026 (#317 ; M53, révisant M33).* La règle budgétaire recevra un rappel de dette (Dette-2), en plus de la couverture : `fermeture_budgetaire.md`, § 8 et § 9. M33 décrit le moteur jusqu'au code (#338).

- **Numéro** : M33 (reporté dans `docs/feuille-de-route.md`, § 4), prise par paire avec M32 (fiche 8, P14), citant M22, M25, M28, M29 et M31 pour les contrats qu'elle touche.
- **Date** : 04/10/2026.
- **Option retenue** : **C-HS** :
  - reprise réelle intégrale du surcroît d'intérêts (T9 réel : taux de référence indexé sur π\* par Fisher, C45) ;
  - impôt des ménages assis sur le revenu de Haig-Simons du tour précédent ;
  - dépense en volume indexée sur la production potentielle ;
  - règle de référence et **valeur par défaut** des leviers budgétaires (« suivre la règle » est une valeur de chaque levier).
- **Couverture des intérêts** : levier **distinct du barème τ_H**, à deux valeurs — « couverture intégrale » (φ = 1, règle et défaut) et « intérêts financés par le déficit » (φ = 0, écart déclaré, avec la mention et deux précurseurs) ; changer le barème ne touche pas la couverture ; φ n'est jamais un curseur continu. Lecture du critère 19 retenue par le mainteneur (avis de `jeu`, accepté par `macro` et `monnaie`).
- **Socle commun avec M32** :
  - **lignes 19a : A8** — le bloc 9 propose les trois lignes 19a ; la part s_CB est écrite par le bloc 8 en phase 1 (paramètre d'archétype, 0 au socle, domaine [0 ; 1]) ; la banque ne siège plus en phase 7. **Modification** de contrat (`temps_comptabilite.md:838`, ADR 0009) : décision citant M22 et M29, **ADR d'architecture** (consultation Fable, routage § 4.1) ; la lecture (f) de M31 est ainsi tranchée ;
  - **i_B ≡ i_CB du tour** (option (i)) : identité de notation du socle, déclarée une seule fois dans `sec:finances_publiques`, sans label `eq:` ; prime nulle déclarée (J6) ;
  - **E^CB_0 = 0** ; ligne nommée « perte de la banque centrale non couverte » (C60) ;
  - **contrôle de caisse en lecture nette**, écrit dans `sec:cadre-caisse` aux deux conditions d'`architect` (banque exclue ; contrainte tenue par le plan du payeur, vérification du noyau en fin de phase) ;
  - **encaisse visée M^G\* = m × paiements bruts avec m > 1** : m est un paramètre déclaré du bloc 9, fixé **avant l'essai** du J3, avec une marge déclarée, pour tenir la propriété de `jeu` (aucun rationnement de caisse pour une hausse de dépense de 10 % d'un tour au suivant, ni au retour d'une baisse de 5 % pendant 12 tours, à π̄ ∈ {0 ; 2 ; 10 %} ; borne algébrique m ≥ 1,0959 à π̄ = 0 [*corrigé le 04/10/2026 sur décision du mainteneur : le texte initial, au commit `29dea85`, portait 1,0965, erreur de recopie ; 1,10 × Γ̄ × s_G = 1,0959, § 6.4 et § 9.2*]). **Modification** de la l. 502 et de la l. 2064 et du point 13 de l'ADR 0005 : décision citant M22 ;
    - *Annotation du 30/11/2026 (#219 ; décision M36 du mainteneur, citant et révisant M33 ; ADR 0005, annotation du 30/11/2026 au point 13).* Les « paiements bruts » se lisent désormais comme les paiements **dus** : PB_t = G_t + Tr_t + max(0 ; i_CB B_t/n_a) + max(0 ; −Π^CB_t) + (G^visé_t − G^plan_t) + (Tr^lev_t − Tr_t). Le max sur les intérêts est une lecture de signe propre à E8 (E9 garde le terme signé). Motif : lus en montants exécutés, plafonnés par l'encaisse d'ouverture (E1), les paiements bruts faisaient cliquet après un compte du Trésor vidé et, sous i_CB < 0, rendaient l'encaisse visée négative (arrêt du moteur sur la caisse nette ; instruction de `macro`, avis de `monnaie` et de `jeu`, rang 2 de la ligne 14 ter, PR #221). ν_G = 1,15 inchangé ; sans plafond actif, les parts non payées sont nulles et toute trajectoire est identique au bit. Critère de retour C219 (P395), jugé au rang 4 de la ligne 14 ter.
  - P2 : lecture (i), M^G\* encaisse visée.
- **Critère 13 de la fiche 8** : voie (c), voir M32.
- **Critère « −2 points » de la fiche 6** (essai du J3, #55) : la baisse porte sur le taux directeur, écarts du bloc banque constants (borne ζ < 17,85) ; précision prospective, écrite avant l'essai.
- **Précisions du mainteneur du 04/10/2026, sur les questions du § 9** (sans numéro M ; consignées aussi dans `docs/feuille-de-route.md` § 4) :
  - **ADR 0011 accepté** (lignes 19a sous A8), avec ses points de forme 3 et 4, en **lecture (i)** de la ligne 19b : aucun proposant de 19b au socle (J6), l'État seul écrivain de la phase 7 ;
  - **QM1** : borne de m corrigée en 1,0959 (ci-dessus) ;
  - **QM2** : lecture (a) — les parts non payées (E13, C60) sont enregistrées, sans ligne nouvelle de `tab:matrice-flux` ;
  - **QM5** : les points N-3, N-5 et N-6 du socle commun (§ 3.N) et τ_F comme levier à 0 au socle sont **retenus** avec M33 ;
  - **QM6** : la valeur de m, fixée avant l'essai du J3, est visée par l'expert pilote (`macro`) ;
  - **notation** : m (encaisse visée), P (paiements bruts) et s_CB sont **renommés** (collisions avec la propension m, l'indice des prix P et l'indice s des secteurs acheteurs) ; symboles nouveaux fixés au rang 9 bis (`architect`) et appliqués par `docwriter` ; les § 1 à § 9 gardent les symboles d'origine ;
  - **QM3, QM4 et QM8** : qualifiés par `architect`, points P1 à P4 de l'ADR 0011, **confirmés** par le mainteneur le même jour : perte non couverte de la banque centrale, État écrivain de 8 (b) sans ordre interne (P1) ; transferts et impôt des ménages planifiés en phase 2 (P2) ; assiette Y^HS écrite **en phase 7**, non dans le groupe de la phase 9 (P3 ; la lecture du § 9.4 est ainsi remplacée) ; impôt non recouvré : vérification seule du noyau, une violation est un défaut, la part non payée relève du **bloc payeur** (l. 482), non du bloc 9 (P4 ; E13 du § 9.1 est à lire ainsi) ;
  - **symboles fixés** (ADR 0011, note de notation) : θ_CB (ex-s_CB), ν_G (ex-m), PB_t (ex-P), θ_G (ex-s_G, part de dépense du potentiel) et θ_Tr (ex-s_Tr) ; au § 9.2, le ratio G/PB (0,99467 dans la borne de ν_G) n'est **pas** θ_G et reçoit un nom distinct dans `sec:finances_publiques`.
  - **assiette de l'impôt des ménages nette de la couverture** (décision du mainteneur du 04/10/2026, citant M33, sur la revue finale de `macro` et de `monnaie`) : E12 gagne −T^cou_t, pour que la couverture soit exactement intégrale à tous les tours (sans quoi le supplément d'intérêts serait repris deux fois, par T^cou au tour n puis à τ_H par l'assiette au tour n + 1) ; état stationnaire inchangé (T^cou = 0), aucun chiffre du J1 ne change ; trajectoires après un choc de taux modifiées.
    - *Annotation du 15/10/2026 (#65 ; cause établie par `monnaie`, confirmée par `macro`, visa du mainteneur du 15/10/2026).* « Aucun chiffre du J1 ne change » est exact pour l'état stationnaire, T^cou y étant nul, mais non pour la stabilité : les rayons de la boucle conjointe publiés aux § 3.C-4, § 6.4 et § 7, mesurés avant cet amendement, ne sont pas reproduits sous l'assiette amendée (sans −T^cou, la maquette conjointe les reproduit à la sixième décimale). Remesures publiées dans la spécification (`outils/maquette_conjointe.py`) : 0,997390 / 0,997118 / 0,997045 à 0 / 2 / 10 %, φ\* 0,174 / 0,650.
- **Motifs** : le mainteneur a retenu la recommandation de `macro`, à laquelle `monnaie` (§ 6) et `jeu` (§ 7, sous deux conditions, toutes deux retenues) se rangent. Motifs dans ses propres mots : à compléter par le mainteneur s'il le souhaite.
- **Conditions et réserves** : réserves du § 5 ; C51 à C56 ; C57 et C58 intégrées ; C59 à C63 (`monnaie`, C62 amendée) ; conditions 1 à 9 de `jeu`.
- **Ce qui est écarté et pourquoi** : A (instable dans la boucle conjointe), B (dette ancre du taux réel), C-WB (traîne de 36,7 point-années), C-Y (impôt sur les intérêts nominaux), D (arrivée réglée par un gain), E comme valeur par défaut (divergence), F (instabilité 4 réintroduite par le budget), V (J6).
  - *Annotation du 25/12/2026 (#299 ; revue de version 1, CV-1 ; décision M33 inchangée).* **Le motif d'écart de l'option D est corrigé.** « Arrivée réglée par un gain » ne la départage pas de l'option retenue : sous C-HS, la couverture des intérêts reste elle aussi non nulle après un choc permanent (0,28 % du PIB après +1 % de dépense, mesuré sur le moteur ; spécification, `sec:finances_publiques-impots`), et l'arrivée y dépend de φ. Ce qui distingue D dans les mesures de cette fiche est la **dépendance du taux réel neutre à la cible d'inflation** : à π\* = 3 %, −0,24 à −0,66 % selon φ_b (§ 3.D, point 4), contre 0,8788 % sous C-HS (§ 3.C, point 4 ; 0,932 % à la table T1, `tests/references/etat_stationnaire.txt`), pour 1 % à la cible de 2 %. En sens inverse, D amortit la réponse du taux à une dépense permanente (+64 à +35 points de base pour +1 %, § 3.D, point 4). Les chiffres de D sont ceux de la maquette, à l'ancienne calibration, non remesurés à la table T1. L'option D n'est donc pas écartée pour toujours : elle est à réinstruire avant le cadrage de la version 2, avec une consommation sensible au taux et un capital utile à la production (M40, #317).

## 9. Conséquences de la décision

*Rédigé par `macro` (expert pilote), 04/10/2026, d'après M33 (§ 8) et le socle commun pris avec M32 (fiche 8, `docs/blocs/banque_centrale.md` § 8). La fiche lue est à l'état `9cc1ead` (branche `claude/j1-monnaie-etat`, PR #77).*

*Numéros de ligne de la spécification : ce sont ceux de `docs/specification/nations_et_marches.tex` à `9cc1ead`. La spécification n'a pas changé depuis `3edff4e`, état sur lequel les § 3 à 8 ont été instruits (`git diff --shortstat 3edff4e 9cc1ead -- docs/specification/` : sortie vide). Les lignes citées aux § 1 et 2, relevées à `10391a1`, ont bougé depuis : l. 502 → l. 503 ; l. 2064 → l. 2411 ; l. 2410 → l. 2779 (`tab:symboles`).*

*Conventions :*
- *Identifiants. « E1 » à « E13 » désignent les équations du bloc 9 retenues par M33 (E pour « État »).*
  - *`grep -cE '\bE[0-9]{1,2}\b'` renvoie 0 sur la spécification et 0 sur `docs/blocs/*.md`.*
  - *Ces identifiants ne croisent ni les conditions C1 à C63, ni B1 à B8 (fiche 7), N1 à N11, T1 à T6, P1 à P4, H1 à H7, S1 à S7 ou F1 à F4.*
  - *Ne pas confondre E4 avec « E-4 » des § 3 et 4, qui désigne la rubrique 4 de l'option E.*
- *Symboles provisoires, à fixer par `docwriter` sous le critère 21 (§ 9.8) :*
  - *PB_t : paiements bruts du pas. La fiche les note P, déjà pris par l'indice des prix P_{t−1}.*
  - *Em_t : besoin d'émission du pas.*
  - *Y^HS_t : assiette de l'impôt des ménages. A est déjà pris (critère 21).*
  - *T^cou_t : couverture des intérêts, « T9 » dans la fiche.*
  - *m : multiplicateur d'encaisse, ainsi noté par M33. Ce symbole est pris (§ 9.8).*
- *Conversions (ADR 0008, I.1 et I.2) :*
  - *taux d'intérêt annuels i_CB, i_B, i^ref, r̄ : conversion linéaire (x/n_a) ;*
  - *π\*, π̄, g : conversion géométrique, avec π\*^pas_t = (1 + π\*_t)^{1/n_a} − 1 et Γ̄ = [(1 + g)(1 + π̄)]^{1/n_a} ;*
  - *Γ^e_t est calculé par le moteur (M30) ;*
  - *τ_H, τ_F, s_G, s_Tr, φ et m sont sans dimension.*
- *Ce que le § 9 fait et ne fait pas :*
  - *il ne décide rien. Il traduit M33, les réserves du § 5, les conditions C51 à C63 et les conditions 1 à 9 de `jeu` (§ 7) ;*
  - *un point qui demanderait une décision nouvelle figure parmi les questions au mainteneur (§ 9.3, QM1 à QM8) ;*
  - *l'ADR d'architecture qui consigne A8 est l'ADR 0011 (proposé), `docs/adr/0011-lignes-19a-et-phase-7.md`, rédigé par `architect` ;*
  - *les annotations de l'ADR 0005 (point 13 pour m > 1, point 10 pour la lecture nette, point 5 pour la dépendance à n_a) sont qualifiées par `architect` et ne sont pas rédigées ici.*

### 9.1 Équations retenues et labels

**Au jalon J1, aucun label.**
- C'est la convention de #42 ; la spécification compte 0 `\label{eq:` à `9cc1ead`.
- `sec:finances_publiques` s'écrit en encadrés `proposee` citant M33, avec des équations `equation*` (`CONVENTIONS.md` § 4.1).
- Chaque mécanisme y est repéré par son identifiant E1 à E13 et son label prévu en `\texttt{}`, sur le modèle de `tab:banque-equations` (l. 2024-2041).

**Labels à créer au J3**, avec `src/nations/blocs/finances_publiques.py`.
- Le radical est `finances_publiques` (`CONVENTIONS.md` § 2.1, confirmé par `src/nations/blocs/__init__.py` l. 5).
- `coder` pose une balise par label ; `docwriter` retire l'encadré et pose le label dans le même passage.

| Label | Id. | Ce que l'équation détermine | Équation | Phase | Statut | Provenance |
|---|---|---|---|---|---|---|
| `eq:finances_publiques-plan-depense` | E1 | plan de dépense publique du pas, G^plan_t | G^plan_t = min{M^G_t ; P_{t−1}(1 + π\*^pas_t)·s_{G,t}·ŷ_t}, avec ŷ_t = pr_t(1 − U^eq)N^pa_t | 2 | choix de conception (plan indexé sur le potentiel) ; le min est une borne à seuil libre dont le seuil est une base, sur le modèle de H5 (l. 1418) | § 3.N-5 et § 3.N-3 (1) ; M33. Plan en u.m. au prix attendu ; élasticité −1 du volume au prix du pas (M24 (g)) |
| `eq:finances_publiques-depense` | E2 | ligne 2 | G_t = p_t·v_{G,t}, v_{G,t} servi par N6 sur la demande G^plan_t/p_t | 5, après prix et production | dérivée (ligne 2 du cadre, l. 343) | critère 1 (a) et 2 (b) ; M33 |
| `eq:finances_publiques-impot-menages` | E3 | ligne 7, part des ménages | T_{H,t} = τ_{H,t}·Γ^e_t·Y^HS_{t−1} + T^cou_t | calculé en 2 (plan de l'État, § 9.4), proposé en 6 | choix de conception | option C-HS (§ 3.C-2) : assiette de Haig-Simons transposée de H3 (l. 1411), retardée d'un tour (critère 2 (c)) ; M33 |
| `eq:finances_publiques-couverture-interets` | E4 | couverture des intérêts T^cou_t (T9), part de la ligne 7 | T^cou_t = φ_t·(i_{CB,t} − i^ref_t)·(B_t − M^G_t − E^CB_t)/n_a, avec i^ref_t = (1 + r̄)(1 + π\*_t) − 1 et φ_t ∈ {0 ; 1} | 2 (calcul) ; 6 (ligne) | choix de conception | T9 (fiche 6 § 3.L ; C37) ; forme réelle (C45, fiche 8 § 6.6) ; levier distinct du barème, à deux valeurs (M33 ; C62 amendée, § 6.4). r̄ est le taux réel de l'état résolu, donné en lecture (1) de #44 (M32 (e)) |
| `eq:finances_publiques-impot-entreprises` | E5 | ligne 7, part des entreprises | T_{F,t} = τ_{F,t}·Π^av_{F,t}, avec Π^av_{F,t} = C_t + G_t + I_t + ΔIN_t − WB_t − δK_t/n_a − i_{L,t}L_t/n_a + i_{D,t}D_{F,t}/n_a, soit FU_t + Div_{F,t} + T_{F,t} (l. 1787) | 6 | choix de conception ; τ_F = 0 au socle | contrat de la fiche 6 : assiette avec la ligne 8, chute sur Div_F, F4 (l. 1780) ; § 3.N-6 ; lecture (b) du § 5 (QM5) |
| `eq:finances_publiques-transferts` | E6 | ligne 6 et transferts non versés | Tr^lev_t = P_{t−1}(1 + π\*^pas_t)·s_{Tr,t}·ŷ_t ; Tr_t = min{Tr^lev_t ; max{0 ; M^G_t + T_{H,t} − i_{CB,t}B_t/n_a − G^plan_t}} | plan en 2, ligne en 6 | choix de conception | § 3.N-6 (levier en part du potentiel nominal) ; § 3.N-3 (2) (intérêts prioritaires, puis Tr) ; lecture nette (M33). Forme du plafond : lecture proposée (QM3) |
| `eq:finances_publiques-interets-titres` | E7 | lignes 11a, 11b, 11c | i_{CB,t}·B_{X,t}/n_a, X ∈ {H ; Bk ; CB} ; 11a nulle (B_H ≡ 0) | 6 | dérivée (lignes 11 du cadre, l. 352-354) | M22 (c) ; M27 (c) ; i_B ≡ i_CB (M33) |
| `eq:finances_publiques-encaisse-visee` | E8 | encaisse visée M^G\*_t | M^G\*_t = m·PB_t, avec PB_t = G_t + Tr_t + i_{CB,t}B_t/n_a (montants exécutés des phases 5 et 6) | 7 | choix de conception ; m paramètre (§ 9.2) | § 3.N-2 ; #26, point 3 ; M33 : modification de la l. 503, de la l. 2411 et du point 13 de l'ADR 0005 (décision citant M22) |
| `eq:finances_publiques-besoin-emission` | E9 | besoin d'émission Em_t | Em_t = G_t + Tr_t + i_{CB,t}B_t/n_a − T_{H,t} − T_{F,t} − Π^CB_t + M^G\*_t − M^G_t | 7 | dérivée (formule du cadre, l. 499-502) | M22 (f), position α ; ADR 0005, point 13 ; M33. La formule du cadre devient un rappel renvoyant à E9 |
| `eq:finances_publiques-souscription-banque-centrale` | E10 | lignes 19a-BC et 19a-ménages | ΔB^prim_{CB,t} = s_{CB,t}·Em_t ; ΔB^prim_{H,t} = 0 | 7 | choix de conception | A8 (M33) : s_CB écrit par le bloc 8 en phase 1 ; § 3.N-1 ; C25 ; B_H ≡ 0 (M27) |
| `eq:finances_publiques-souscription-banque` | E11 | ligne 19a-banque | ΔB^prim_{Bk,t} = (1 − ς_{B,t})·(Em_t − ΔB^prim_{CB,t}) | 7 | choix de conception | B8 de la fiche 7 (`sec:banque-placement`, l. 2127), transférée au bloc 9 par A8 ; C19, C22, C25 ; ς_B lu à l'ouverture (fiche 7 § 9.1) |
| `eq:finances_publiques-assiette-impot` | E12 | assiette Y^HS_t, variable d'état du pas suivant | Y^HS_t = WB_t + i_{D,t}D_{H,t}/n_a + Div_{F,t} + Div_{Bk,t} − π\*^pas_t·D_{H,t} : montants exécutés des lignes 5, 10 (part des ménages), 14 et 15 ; D_{H,t} d'ouverture | 9 | dérivée (colonne des ménages, hors Tr et impôts) ; la déduction de l'érosion relève du choix de conception (H3) | M29 (ADR 0009) ; § 3.C-9 ; QM4 |
| `eq:finances_publiques-parts-non-payees` | E13 | parts non payées nommées : transferts non versés (Tr^lev_t − Tr_t) ; impôt non recouvré ; perte de la banque centrale non couverte | montant proposé moins montant exécuté, ligne par ligne, dans l'ordre de priorité du § 9.4 | 2 et 6 (Tr), 6 (impôt), 8 (b) (perte) | choix de conception | `sec:cadre-caisse` l. 482 ; ADR 0005, point 10 ; § 3.N-3 ; C60 ; M33. Forme d'enregistrement : QM2 ; siège en 8 (b) : QM3 |

*Annotation du 01/01/2027 (#148 ; M57 ; `docwriter`).* **E9 à E11 sont amendées**, en vigueur depuis `91c70ed` ; les lignes ci-dessus gardent leur rédaction d'origine.
- *E9* : l'État rachète au plus les titres que détiennent la banque et la banque centrale ; l'excédent qui reste est gardé au compte du Trésor.
- *E10 et E11* : un rachat se répartit selon les titres détenus, non selon s_CB ; à l'émission, rien ne change.
- Forme exacte : fiche `titres_et_taux_negatifs.md`, § 3.1 ; spécification, `sec:finances_publiques-emission`. Notation : Em° et S de la fiche y sont Em^av et B^rach, le rond et S y ayant déjà un autre sens.

*Annotation du 01/01/2027 (#248 ; P750 ; `docwriter`).* **E8, forme en vigueur (M36)** : elle ajoute au tableau la perte de la banque centrale couverte et les parts non payées, et ne compte que des intérêts positifs. Elle égale au bit la forme ci-dessus seulement là où i_CB·B ≥ 0, Π^CB ≥ 0 et où aucun plafond de caisse ne mord. Le critère CS-2 exige cette égalité à ces pas, et sa rupture ailleurs ; il est tenu (`947e085`).

*Annotation du 15/11/2026 (#132, rang 6 de J3-d2, `docwriter`). La spécification fait foi (`sec:finances_publiques`, `tab:finances_publiques-equations`, `tab:correspondance`) ; ce tableau garde sa rédaction du 04/10/2026. Les treize labels y sont posés, chacun avec sa balise dans `src/nations/blocs/finances_publiques.py` (concordance stricte : 90 labels, 90 balises). Écarts de ce tableau à l'état exécuté : notation de l'ADR 0011 (« Notation ») et de la décision du mainteneur du 04/10/2026, m → ν_G, P → PB_t, s_G, s_Tr, s_CB → θ_G, θ_Tr, θ_CB, ŷ_t → y^pot_t ; E1 lit max(0 ; M^G_t) (P125) ; E5 lit D̃_F = max(0 ; D_F) ; E12 s'écrit en phase 7, non en 9 (ADR 0011, P3), lit D̃_H = max(0 ; D_H) et déduit T^cou_t (décision du mainteneur du 04/10/2026) ; E13 a deux parts, les transferts non versés (phase 6) et la perte non couverte (8 (b)), sous un seul label ; l'impôt non recouvré n'en est pas une : au socle, c'est un défaut vérifié par le noyau (ADR 0011, P4) ; ς_B est publiée par le moteur en phase 0 (P138), non par la banque ; E6, E9 et l'assiette de E4 lisent M^G brut, liste fermée (ADR 0013, annotation du 15/11/2026 (J3-d2), point 4).*

**Contrôle mécanique des labels.**
- Les treize labels vérifient l'expression régulière de `CONVENTIONS.md` § 2.1, `eq:[a-z][a-z0-9_]*-[a-z0-9]+(-[a-z0-9]+)*`.
- Contrôle : `uv run --no-project python`, sortie « [True × 13] 13 ».
- `grep -c 'eq:finances_publiques'` sur la spécification renvoie 0 : aucune collision.

**Ce qui n'a pas de label.**
- **i_B ≡ i_CB.** C'est une identité de notation du socle, déclarée une seule fois dans `sec:finances_publiques`, sans label ni équation exécutée.
  - Tout lecteur lit i_{CB,t} (qualification d'`architect`, critère 13 (c) ; M33).
  - Le symbole i_B reste dans les lignes 11 du cadre, comme notation.
- **Identités vérifiées par le noyau (J2) :**
  - la contrainte budgétaire ΔB − ΔM^G = G + Tr + i_B B/n_a − T_H − T_F − Π^CB (critère 1 (c)) ;
  - l'identité de la dette (§ 1, point 1 ; C42) ;
  - la relation de Domar (§ 1, point 2).
- **Grandeurs internes à une équation :**
  - r^ref ≡ r̄, valeur de la fiche 8 (lecture (1)) : ce n'est pas un paramètre nouveau du bloc 9 ;
  - i^ref_t est interne à E4 ;
  - ŷ_t est interne à E1 et E6.
- **Grandeurs écrites ailleurs :**
  - s_{CB,t} : écrit par le bloc 8 en phase 1, label de la fiche 8 ;
  - ς_{B,t} : entrée de scénario publiée par la banque à l'ouverture (fiche 7) ;
  - ligne 16 : bloc 8.
- **Définitions de restitution** (solde primaire stabilisant, ratios, taux apparent) : elles relèvent de `observation/` (§ 9.5).
- **Conséquence d'A8 pour la fiche 7.** B8 sort du bloc 7, qui garde sept labels (fiche 7 § 9.1, « branche A8 »).

### 9.2 Paramètres

**Paramètres du bloc**, à porter dans `tab:calibration` au J1, sans `\code{}` avant le code. Les noms sont des propositions.

| Symbole | Nom proposé | Valeur | Unité | Domaine (contrôlé au chargement, jamais écrêté) | Calibration | Équation |
|---|---|---|---|---|---|---|
| τ_H | `bareme_impot_menages` | 0,25 (indicative, § 3.0) ; c'est aussi le levier « barème » | fraction de l'assiette Y^HS | [0 ; 1[ | J3, sur des taux de prélèvement observés, sources à retrouver (critère 22). En lecture (1) de #44, τ_H est donné et s_G résolu | E3 |
| m | `multiplicateur_encaisse` (symbole : QM7) | **m > 1, fixé avant l'essai du J3, avec une marge déclarée** (M33). Borne : voir sous le tableau | paiements bruts d'un pas (sans dimension) | m > 1 et m ≥ max_{π̄} 1,10·Γ̄·s_G(π̄) | avant l'essai du J3, sur la propriété de `jeu` (§ 9.6) ; qui la vise : QM6 | E8 |

**Borne de m.**
- La borne algébrique est 1,10·Γ̄·s_G, avec s_G = G/PB.
- **Recalculée** à partir des grandeurs du § 3.C-3 (`uv run python`, sortie au compte rendu) : **1,0959 / 1,0633 / 0,8734** à π̄ = 0 / 2 / 10 % (s_G = 0,99467 / 0,96343 / 0,78639 ; Γ̄ = 1,0016516 / 1,0033059 / 1,0096389).
- Le § 6.4 (point 4) donne 1,0959 / 1,0633 / 0,8733.
- **Le § 8 écrit « m ≥ 1,0965 à π̄ = 0 », que je ne reproduis pas (QM1).**
- À π̄ = 0, la borne vaut 1,0979 à n_a = 4 et 1,0952 à n_a = 52, soit 1,10 × (1 − marge), avec les marges 0,0019 et 0,0044 du § 3.N-2.
- Le retour après une baisse de 5 % pendant 12 tours demande environ m ≥ 1,0485 à π̄ = 0 (Γ̄·s_G/(1 − 0,05·s_G) ; le § 6.4 donne 1,0488 en approximation) : la borne de la hausse de 10 % est la plus contraignante.
- La valeur 1,1, proposée par `jeu`, laisse une marge de 0,37 % à π̄ = 0. `monnaie` la juge trop mince (§ 6.4, point 4).

**Leviers du bloc.** Ce ne sont pas des paramètres de calibration : leur valeur de règle est celle de l'état résolu, et « suivre la règle » est une valeur de chaque levier (critère 19 ; M33).

| Symbole | Nom proposé | Valeur de la règle | Unité | Domaine | Équation |
|---|---|---|---|---|---|
| s_G | `part_depense_publique` | résolue en lecture (1) : 0,218474 / 0,219573 / 0,219568 à π̄ = 0 / 2 / 10 % (§ 3.Q) | part du potentiel en volume | ≥ 0 | E1 |
| s_Tr | `part_transferts` | 0 au test zéro (§ 3.N-6) | part du potentiel au prix attendu | ≥ 0 | E6 |
| τ_H | (ci-dessus) | 0,25 (indicative) | — | [0 ; 1[ | E3 |
| τ_F | `taux_impot_entreprises` | 0 au socle (lecture (b) du § 5, QM5) | fraction de Π^av_F | [0 ; 1[ | E5 |
| φ | `couverture_interets` | 1, couverture intégrale (règle et défaut) ; 0, « intérêts financés par le déficit », écart déclaré | {0 ; 1} | valeur de levier, ni drapeau ni curseur continu (M33 ; C62) | E4 |

**Ce qui n'est pas un paramètre du bloc :**
- r̄ (fiche 8, lecture (1) de #44), dont E4 se sert comme r^ref ;
- s_CB : paramètre d'archétype de la fiche 8, valant 0 au socle, de domaine [0 ; 1] ;
- ς_{B,t} : entrée de scénario (fiche 7) ;
- U^eq (fiche 3) ; π\*, Γ^e, π\*^pas (moteur, M30) ;
- i_B, identité de notation ;
- M^G\*_t : variable du pas (E8), qui n'est plus une « variable de l'état initial résolu » (l. 503, l. 2411 : modification portée par M33).

**Décompte (critère 19)** :
- **2 paramètres** : τ_H, également levier, et m. La fiche annonçait « 1 paramètre » avant M33 (§ 4), m s'y ajoute.
- **5 leviers** : s_G, s_Tr, τ_H, τ_F, φ.
- **1 variable d'état** : Y^HS (u.m. par pas, valeur stationnaire Y^HS_t/Γ̄ à l'ouverture du pas t + 1).
- **1 borne à seuil libre dont le seuil est une base**, sans valeur numérique : le plafond de E1, sur le modèle de la fiche 5 (§ 9.2, lecture (i)).
- **Contraintes sans paramètre :**
  - M^G ≥ 0, contrainte de conservation (aucune avance) ;
  - B_Bk ≥ 0 et B_CB ≥ 0, en cas de rachat net (Em_t < 0), contraintes de conservation inactives à l'état stationnaire (Em > 0 par Domar) ; *[Annotation du 01/01/2027 (#148 ; M57) : rien ne les tenait hors de cet état ; les bornes de E9 à E11 les tiennent exactement depuis `91c70ed`, et le noyau refuse un encours négatif à l'ouverture.]*
  - la contrainte de caisse nette (§ 9.4).
- **Conditions de domaine :** τ_H et τ_F dans [0 ; 1[, s_G ≥ 0, s_Tr ≥ 0, m > 1 ; r̄ > −5 % en `\limites` (C51).
- **Lignes :** 2, 6, 7, 11a à 11c et les trois lignes 19a ; la ligne 16 est reçue.
- **Parts non payées :** trois, selon E13.
- Aucun drapeau, aucun tirage, aucun historique.

**Dépendance à n_a (critère 4 (c) ; ADR 0005, point 5, qualifié par `architect`).**
- M^G\* est définie par pas : M^G\*/(n_a·PIB) vaut environ m·(PB/PIB du pas)/n_a.
- Elle dépend donc de n_a par construction : c'est « un pas de paiements » (l. 503).
- Les valeurs à m = 1 et n_a = 12 sont 0,018282 / 0,018904 / 0,022857 (§ 3.C-3).
- La dette consolidée (critère du J1) ne dépend pas de m (§ 9.6).

### 9.3 Conditions et réserves

**Lectures de M33 reprises** (§ 8) :
- (a) option C-HS, avec le socle commun du § 3.N, que la recommandation retenue (§ 5) comprend. N-3 (ordre des paiements), N-5 (forme du plan) et N-6 (T_F, Tr) ne sont pas nommés au § 8 : je les lis comme retenus avec la recommandation (QM5) ;
- (b) A8 ; i_B ≡ i_CB ; E^CB_0 = 0 ; lecture nette du contrôle de caisse, aux deux conditions d'`architect` ; M^G\* = m × paiements bruts, avec m > 1 ; P2, lecture (i) ;
- (c) couverture des intérêts à deux valeurs, distincte du barème ;
- (d) critère 13 de la fiche 8 : voie (c) (#80) ;
- (e) critère « −2 points » de la fiche 6 : lu sur le taux directeur, écarts constants, borne ζ < 17,85 (#55).

**Classement des bornes (critère 16).**

| Borne | Classe | Activité à l'état stationnaire | Test |
|---|---|---|---|
| Plafond de E1, G^plan ≤ M^G_t | borne à seuil libre dont le seuil est une base | inactive : marge 1 − Γ̄·s_G/m. À m = 1 : 0,0037 / 0,0334 / 0,2060 (§ 3.N-2, recalculées) | § 9.6, « Caisse », « Bornes » |
| Plafond de E6 (contrainte nette de la phase 6) | contrainte de conservation tenue par le plan | inactive : M^G_t ≥ PB_t − T_t, marge 1 − Γ̄(1 − T/PB)/m, avec 1 − T/PB = 0,0099 / 0,0476 / 0,2223 | idem |
| M^G ≥ 0 ; B_Bk ≥ 0 ; B_CB ≥ 0 | contraintes de conservation | inactives | « Bornes » |
| r̄ > −5 % | condition de domaine (C51) | sélectionne la racine : la racine parasite vaut ≤ −7,5 % à π̄ = 0 et ≤ −14,8 % à 2 % (§ 3.C-6) | « Racine » |

**Réserves du § 5 et conditions de `monnaie`.** Elles sont tenues au § 9.6 :
- **C51** : domaine de r̄ en `\limites`, et voisinage dynamique de la racine parasite mesuré au J3.
  > *Annotation du 06/10/2026 (#88).* Critère J3 corrigé de façon prospective par deux décisions du mainteneur du 05/10/2026 (commits `6631f7d` et `bfb01f8`) : sous la lecture retenue (lecture A, norme ϱ̄_L tenue, φ = 1), racine unique mesurée au J1 par le script d'état stationnaire, sans racine parasite, mesure refaite au J3 à ζ calibré ; sous φ = 0, racines publiées avec le signe de dθ_G/dr̂\* en chacune, trajectoire du moteur classée sans présomption (arrivée à une racine à 0,01 point près, ou divergence), aucune arrivée exigée. Texte en vigueur : `sec:finances_publiques-conditions` de la spécification.
- **C52** : θ_H republié aux deux sens, 0 (sens de la l. 1543) et 0,498 (part de la vente imprévue) ; la boucle de `sec:menages` (l. 1543) est refaite avec les impôts.
- **C53** : mesures au J3 avec le plafond de caisse, Tr > 0 et τ_F > 0, jamais exécutés par la maquette.
- **C54** : (d3) publié, soit +0,473 point au tour 12 sous la règle et +0,603 en pays joué, seuil inchangé. *[Annotation du 20/12/2026 (F9-17, #111) : ~~0,603~~ en pays joué, chiffre de maquette barré (voir le seuil (d3)) ; 0,473 sous la règle : maquette, non remesuré, renvoyé au J4 (D-d). Ancien texte conservé.]*
- **C55** : la dette du socle est basse (0,25674 an de PIB consolidée à 2 %) ; ν_H est calibré au J3 sur des sources.
- **C56** : symboles (§ 9.8).
- **C57 et C58** : intégrées aux § 3.Q, 3.0 et 3.C-7.
- **C59** : neutralité de s_CB ; seuil de position s_CB ≈ m·M^G/B, soit 0,0686 × m à 2 % (§ 6.4, point 2).
- **C60** : perte de la banque centrale non couverte (E13).
- **C61** : remesure conjointe des trois sources du critère 13 lors de toute réouverture.
- **C62** : φ\* et temps de doublement publiés.
- **C63** : transmise à la fiche 7.

**Défauts déclarés : coût en fidélité de l'option.** Ils vont aux `\limites` des équations concernées et à l'encadré `portee`. Ce sont des résultats de maquette, non des faits.
1. **Superneutralité.**
   - Le critère 13 de la fiche 8 échoue : r̄ vaut ~~1,536 / 1,075 %~~ **1,632 / 1,146 %** à π\* = 0 / 10 %, l'écart maximal est de ~~0,74~~ **0,976** point, et une marche de cible de 2 à 3 % déplace r̄ de ~~−0,12~~ **−0,18** point (§ 3.Q ; #80) *[remesure du script d'état stationnaire `outils/etat_stationnaire.py`, 05/10/2026 (#84, #80) : lecture (α), lecture A, norme ϱ̄_L tenue, ζ = 4, décisions du mainteneur du même jour ; valeur barrée : maquette perdue à la PR #77, non reproduite]*.
   - La dépendance de la dette à π̄ est de +0,253 an de PIB entre 2 et 10 % (C30 et YD^HS, § 3.C-3).
2. **Ratio de dette bas et non sourcé** : environ 26 % du PIB à 2 % (C55).
3. **Dominance budgétaire en pays joué (φ = 0).**
   - Rayon 1,001818 à 2 % et 1,011036 à 10 % ; l'écart double en 382 et en 63 tours (§ 6.4). *[Annotation du 15/11/2026 (#132, rang 6 de J3-d2) : 381 tours (maquette 381,6 = ln 2/ln 1,001818 ; « 382 » arrondissait) ; le moteur mesure 381 et 63 tours en régime linéaire, et 320 et 31 tours par la méthode du choc de 1 % (F11), qui ne sont pas des racines (`sec:finances_publiques-conditions` de la spécification).]* *[Annotation du 30/12/2026 (#340, M54) : 0,999954 à 2 %, boucle amortie ; 1,005613 à 10 %, écart doublé en 124 tours ; voir l'annotation du 30/12/2026, fin du § 7.]*
   - Formulation : « dominance budgétaire, par analogie avec Leeper (1991) ; mécanisme : canal rentier, non explosion de la dette » (§ 6.1, Q5).
4. **Couverture non nulle après un choc permanent** : T^cou/PIB = +0,276 % après G +1 % permanente (§ 6.1, Q2).
5. **Nouveau palier sous taux tenu** : +0,396 point au tour 120 et +0,596 au tour 2 400 (§ 3.C-4).
6. **Transitions longues de la dette.**
   - Après une dépense transitoire, la dette reste au-dessus du contrôle jusqu'au tour 193 au moins à la moitié de son maximum ; demi-vie dominante de 275 tours (§ 7).
   - À π̄ = 10 %, la dette restituée baisse au tour 12 (−0,153 point) après une dépense de +5 % (§ 7, réponse 5).
7. **Socle sans prime, sans durée de la dette, sans limite de détention** : la banque souscrit tout le reliquat (#78). La variante V est renvoyée au J6.
8. **Assiette retardée d'un tour** : une récession ne réduit l'impôt qu'au tour suivant.

**Ce qui reste paramétrable sans rouvrir M33** : les valeurs de τ_H et de m dans leurs domaines, m restant fixé avant l'essai (QM6).

**Par une décision citant M33** :
- φ en curseur continu ;
- une durée de la dette (variante V) ou une prime (J6) ;
- une règle visant la dette ou le solde (options B et D, écartées) ;
- m ≤ 1 ;
- une limite de détention de titres (C22) ;
- une autre assiette de T_H ;
- l'ouverture de τ_F > 0 au J4, avec le traitement d'une assiette Π^av_F négative, non fixé ici.

**Questions au mainteneur** (aucune n'est tranchée ici) :
- **QM1. Borne de m.**
  - Le § 8 écrit 1,0965 à π̄ = 0 ; le recalcul donne 1,0959, comme le § 6.4.
  - Faut-il corriger le § 8, ou dire l'origine de 1,0965 ?
- **QM2. Forme des parts non payées** (E13 ; C60 ; critère 12 (f)).
  - Lecture (a) : un enregistrement du montant non exécuté d'une ligne existante (6, 7, 16). Les tables sont inchangées ; la baisse de E^CB est la conséquence automatique d'une ligne 16 partiellement exécutée.
  - Lecture (b) : une ligne nouvelle de `tab:matrice-flux`, transfert en capital nommé (État +x, banque centrale −x), qui demande une décision citant M22 et une sortie de `verifier_matrices.py --strict` avant et après.
  - Avis : (a). Un rationnement déclaré n'est pas une transaction, et (a) suit la formulation de la l. 482.
- **QM3. Sièges du bloc 9 dans `tab:phases`.**
  - (i) C60 place le bloc 9 en 8 (b), après le bloc 8 (perte non couverte) : retouche de `tab:phases` (l. 537).
  - (ii) La contrainte nette de la phase 6 est tenue par le plan de la phase 2, avec des transferts planifiés en phase 2 (E6) : retouche du contenu de la phase 2 (l. 531).
  - Qualification d'`architect` : interprétation, ou point de l'ADR 0011 (proposé) ?
- **QM4. Bloc 9 dans le groupe de la phase 9**, pour l'assiette Y^HS (E12).
  - Retouche de `tab:phases` (l. 538) et de la l. 513.
  - Qualification d'`architect` au regard de M29 (ADR 0009).
  - Date de π\*^pas dans E12 : π\*^pas_t, la cible du pas où l'intérêt est perçu. Ce choix est sans effet à l'état stationnaire, mais n'a pas été vérifié sur `m9.py`, indisponible dans cette session.
- **QM5. Points du socle commun non nommés au § 8** : N-3, N-5, N-6, et τ_F levier à valeur 0 (lecture (b) du § 5). Les confirmez-vous ?
- **QM6. Visa de la valeur de m** : expert pilote, comme pour les autres paramètres, ou mainteneur, puisque la valeur tient une propriété écrite par `jeu` et qu'elle porte sur un contrat partagé modifié ?
- **QM7. Symboles, à proposer par `docwriter`.**
  - m est pris par la propension, et m_G par sa part publique (critère 14 (c)).
  - κ_G, proposé par C56, se lirait comme κ_j pour j = G (κ_j : `grep -c` 20 occurrences de `\kappa`, dont κ_j aux l. 612, 2458 et 2828).
  - P est pris par l'indice des prix.
- **QM8. Impôt non recouvré en phase 6, sans ordre interne.**
  - Pour le déclarer, le bloc 9 devrait lire la position nette des ménages après leurs recettes de la phase 6, qui sont des écritures d'autres blocs de la même phase.
  - Ni le plan des ménages (H5), ni celui de l'État ne garantissent la seconde condition d'`architect` pour la ligne 7.
  - La contrainte est inactive à l'état stationnaire. D_H d'ouverture vaut environ ν_H·n_a mois de revenu, soit de l'ordre de 36 fois l'impôt du mois (calcul à la main sous ν_H = 1 an, T_H/YD^HS ≈ 1/3, non mesuré).
  - Le traitement reste à fixer avec `architect` au J2 (noyau) : ordre interne, vérification seule, ou ligne nommée calculée par le noyau. Les deux derniers seraient une modification.

### 9.4 Propriétaires et phases des lignes de `tab:matrice-flux`

*Annotation du 15/11/2026 (#132, rang 6 de J3-d2, `docwriter`). La spécification fait foi (`sec:finances_publiques-phases`, `tab:finances_publiques-phases`, transcription de la déclaration du bloc vérifiée par un test ; ADR 0013, annotation du 15/11/2026 (J3-d2), point 1). Écarts de ce paragraphe à l'état exécuté, sans réécriture : E12 s'écrit en phase 7 (ADR 0011, P3 ; M29), si bien que la ligne « 9 » du tableau des phases ci-dessous est périmée ; E13 a deux parts, en phase 6 et en 8 (b), sans condition (QM3 tranchée) ; m s'écrit ν_G, d'où M^G_0 = ν_G PB_0/Γ̄ ; en phase 7, le bloc lit M^G_t brut et D̃_H à l'ouverture, non B_t, les intérêts étant lus au grand livre ; la condition des intérêts impayables s'écrit M^G_t − G_t + T_{H,t} + T_{F,t} < i_CB B_t/n_a, la dépense étant payée avant eux (`sec:finances_publiques-transferts`, encadré de E7).*

**Relevé des 28 lignes** (critère 3).
- Sortie de `uv run python outils/verifier_matrices.py --strict` à `9cc1ead`, code de sortie 0 :
  - « tab:matrice-bilans : 9 lignes, 6 colonnes, 44 termes ;
  - tab:matrice-flux : 28 lignes, 6 colonnes, 62 termes ;
  - tab:portes-monnaie : 28 lignes, 3 colonnes, 31 termes ;
  - Aucun écart. »
- Les lignes de `tab:matrice-flux` sont aux l. 342-369, et la colonne « Lignes » de `tab:phases` aux l. 529-538.

| Ligne | Propose | Phase | Règle | Statut |
|---|---|---|---|---|
| 1 | bloc 5 | 5 | H6 | M27 |
| 2 | **bloc 9** | 5, après prix et production | E2 | M33 |
| 3 | bloc 6 | 5 | S5 | M28 |
| 4 | bloc 2 | 5 | N8 (variation des stocks, `eq:production-variation-stocks`) | M24 |
| 5 | bloc 3 | 4 | T6 | M25 |
| 6 | **bloc 9** | 6 | E6 | M33 |
| 7 | **bloc 9** | 6 | E3, E4 (T_H) ; E5 (T_F) | M33 |
| 8 | bloc 6 | 6 | S7 | M28 |
| 9, 10 | bloc 7 | 6 | B3, B4 | M31 |
| 11a | **bloc 9** | 6 | E7, montant nul | M27, M33 |
| 11b, 11c | **bloc 9** | 6 | E7 | M33 |
| 12, 13 | bloc 8 | 8 (a) | fiche 8 | M32 |
| 14 | bloc 6 | 6 | F3 | M28 |
| 15 | bloc 7 | 6 | B6 | M31 |
| 16 | bloc 8 | 8 (b) | Π^CB calculé en phase 1 (l. 491-495) | M22 (d), M32. Part non couverte : E13, bloc 9 (C60 ; QM2, QM3) |
| 17 | noyau | — | contrepartie de règlement | inchangé |
| 18 | bloc 6 | 3 | F1 (clause C40) | M28, M31 |
| 19a-ménages | **bloc 9** | 7 | E10, montant nul | A8 (M33) ; M27 |
| 19a-banque | **bloc 9** | 7 | E11 | A8 (M33) ; M31, lecture (f), tranchée |
| 19a-BC | **bloc 9** | 7 | E10 (s_CB du bloc 8, phase 1) | A8 (M33) |
| 19b-ménages | bloc 8 | 7 | montant nul | M27, M32 |
| 19b-banque | bloc 8 | 7 | achats décidés, banque passive au pair | M32 |
| 20, 22 | noyau | — | contreparties de règlement | inchangé |
| 21 | bloc 7 | 8 (c) | B7 | M31 |

**Verdict du critère 3.**
- Aucune ligne sans propriétaire.
- Aucune ligne à deux propriétaires : A8 lève la propriété conditionnelle de 19a-banque.
- Les phases concordent avec la colonne « Lignes » de `tab:phases` : 3 : 18 ; 4 : 5 ; 5 : 1 à 4 ; 6 : 6 à 10, 11a à 11c, 14, 15 ; 7 : 19a, 19b ; 8 : 12, 13, 16, 21.
- `tab:matrice-flux`, `tab:portes-monnaie` et `tab:matrice-bilans` sont inchangées sous la lecture (a) de QM2.

**Phases du bloc 9.**

| Phase | Le bloc 9 lit | Le bloc 9 écrit ou propose | Autres blocs |
|---|---|---|---|
| 0 | — | rien. L'ouverture contient Y^HS_{t−1}, M^G_t, B_{X,t}, E^CB_t (noyau), P_{t−1}, pr_t, N^pa_t, π\*_t et ς_{B,t} | moteur |
| 1 | — | **rien** : i_B ≡ i_CB est une notation, sans siège (critère 13 (c), (i)) | moteur : leviers s_G, s_Tr, τ_H, τ_F, φ ; bloc 8 : i_CB, i_res, Π^CB, s_CB (A8) |
| 2 | ouverture ; phase 1 (leviers, i_CB) ; moteur (Γ^e, π\*^pas) | G^plan_t (E1) ; Tr_t planifiés (E6) ; T_{H,t} calculé (E3, E4), proposé en 6 | ménages, investissement, production |
| 5 | p_t, v_{G,t} (blocs 4 et 2) | ligne 2 (E2), après prix et production | ménages, investissement |
| 6 | ouverture ; phase 1 ; phase 4 (WB_t) ; phase 5 (C, G, I, ΔIN) ; ses propres calculs de la phase 2 | lignes 6 (E6), 7 (E3 à E5), 11a à 11c (E7) ; parts non payées de la phase 6 (E13) | banque : 9, 10, 15 ; investissement : 8, 14. Aucun ordre interne |
| 7 | lignes exécutées des phases 5 et 6 ; Π^CB et s_CB (phase 1) ; ς_B et M^G_t (ouverture) | M^G\*_t (E8), Em_t (E9) ; trois lignes 19a (E10, E11) | banque centrale : 19b ; **banque retirée** (A8) |
| 8 (b) | Π^CB ; M^G au grand livre | part non couverte de la ligne 16 (E13, C60), en dernier, si QM3 (i) est retenue | banque centrale : ligne 16 |
| 9 | montants exécutés des lignes 5, 10, 14 et 15 au grand livre ; D_{H,t} d'ouverture | Y^HS_t (E12), si QM4 est retenue | noyau, puis ménages, investissement, État, puis moteur |

**Triangularité.**
- En phase 2, le bloc ne lit que l'ouverture, la phase 1 et le moteur.
- En phase 5, il lit p_t et v_{G,t}, écrits avant lui dans l'ordre déclaré de la phase.
- En phase 6, il ne lit rien de ce qu'un autre bloc y écrit (critère 2 (c)) : T_H et Tr sont calculés dès la phase 2, et T_F sur les phases 4 et 5, l'ouverture et les taux de la phase 1. Les intérêts que lit T_F sont recalculés sur l'ouverture, comme le fait F3.
- En phase 7, il lit des montants exécutés et des variables de la phase 1. Aucun ordre interne n'est nécessaire entre le bloc 9 (19a) et le bloc 8 (19b), à confirmer par la fiche 8 § 9.
- En phase 9, il ne lit que le grand livre et l'ouverture (M29).

**Ordre de la phase 7 (C25), sous A8.**
- L'ordre est : besoin de l'État (E9), puis part de la banque centrale (E10, s_CB fixé en phase 1), puis reliquat de la banque (E11).
- Les trois lignes sont calculées dans la même proposition du bloc 9, si bien que l'ordre est interne à l'équation, sans ordre entre blocs.
- La ligne 19b n'est jamais en acheteur passif.
- La variante de Tobin est transmise au J6.

**Contrôle de caisse en lecture nette, aux deux conditions d'`architect`** (M33 ; critère 11 (c)).
- **Définition.** Pour chaque payeur autre que la banque, le moyen de paiement à la fin de chaque phase, recettes de la phase comprises, est positif ou nul. Les paiements et les recettes d'une phase sans ordre interne sont simultanés.
- **Première condition : la banque est exclue.** Son découvert intra-pas reste déclaré (l. 485-490 ; ADR 0005, point 10).
- **Seconde condition : la contrainte est tenue par le plan du payeur en phase 2.** Le noyau ne fait qu'une vérification en fin de phase et ne rationne rien. Pour l'État, deux inégalités, toutes deux évaluables en phase 2 :
  - phase 5 : G_t ≤ G^plan_t ≤ M^G_t (E1) ;
  - phase 6 : M^G_t − G^plan_t − i_{CB,t}B_t/n_a − Tr_t + T_{H,t} ≥ 0 (E6). T_F ≥ 0 est omis, ce qui est prudent.
- **Ordre de priorité de l'État**, repris de § 3.N-3 :
  1. dépense (ligne 2, phase 5), plafonnée en phase 2 ;
  2. intérêts (11b, 11c), jamais réduits au socle ;
  3. transferts : la part non versée est planifiée en phase 2 et enregistrée par E13 ;
  4. ligne 16 négative, en 8 (b), en dernier : la part non couverte est enregistrée par E13 (C60).
- **Intérêts impayables.** Ils supposeraient M^G_t + T_H < i_CB B/n_a, ce qui exige un placement raté de plus d'un pas de paiements. C'est hors du socle (J6, défaut), déclaré en `\limites`.
- **Point ouvert** : l'impôt non recouvré (QM8).

**Perte de la banque centrale non couverte (C60, § 6.1, Q1).**
- Sous α, Em_t compte −Π^CB, calculé en phase 1. Avant 8 (b), M^G vaut donc M^G\*_t − Π^CB_t, diminué de la part non souscrite.
- La part non couverte vaut max{0 ; −Π^CB_t − M^G avant 8 (b)}. Elle n'existe que si i_CB < 0 et si le placement rate au point d'épuiser l'encaisse.
- Ensuite, E^CB < 0 reste constant (M22 (d)) ; la condition Π^CB ≥ 0 du critère 2 (b) de la fiche 8 est rompue ; la recapitalisation relève du J6.

**État initial résolu** (lecture (1) de #44, M32 (e)) :
- r̄ est donné ; s_G est résolu ; τ_H est donné ; φ = 1 ; s_Tr = τ_F = 0 ; s_CB = 0 ; E^CB_0 = 0.
- (B − M^G − E^CB)_0 est donné par l'identité de la dette (C42).
- M^G_0 = M^G\*_{−1} = m·PB_0/Γ̄ ; B_{CB,0} = 0 ; B_{Bk,0} = B_0.
- Y^HS_{−1} = Y^HS_0/Γ̄ ; T^cou_0 = 0, puisque i_CB = i^ref à l'état résolu.

**Interfaces.**

| Bloc | Le bloc 9 lit | Le bloc 9 rend | Contrat |
|---|---|---|---|
| 2, production | v_{G,t} (N6) | G^plan_t (phase 2) | M24 (g) ; #53 |
| 3, travail | WB_t (pour T_F et Y^HS) ; U^eq, N^pa (ŷ) | — | M25 |
| 5, ménages | lignes 5, 10, 14 et 15 exécutées (E12) | T_H, Tr exécutés, lus par H7 en phase 9 ; impôt non recouvré | C23 à C25 ; θ_H (C52) ; QM8 |
| 6, investissement | C, G, I, ΔIN, K, L, D_F, i_L, i_D (E5) | G (ligne 2) ; T_F exécuté (F4 au tour n + 1) | C37 tenue par E4 sous φ = 1 ; ζ maintenu (§ 9.7) |
| 7, banque | ς_{B,t} (ouverture) ; i_D, i_L | lignes 11b et 19a-banque ; reliquat sans limite (#78) | A8 ; C19, C22, C25 ; C29 au signe de (i) |
| 8, banque centrale | i_CB, Π^CB, s_CB (phase 1) ; E^CB | lignes 11c et 19a-BC ; part non couverte de la ligne 16 | A8 ; C59, C60 ; critère 13 (#80) |

### 9.5 Restitution

Les conditions 1 à 9 de `jeu` (§ 7) sont reprises telles quelles. Leur mise en œuvre au J4 relève de l'issue **#82** ; la couche `observation/` lit l'état et les montants exécutés, sans effet sur la trajectoire.
1. **Couverture des intérêts, levier distinct du barème**, à deux valeurs (M33).
   - *Mise en œuvre* : φ (E4). Le changement de barème τ_H ne touche pas φ.
   - Sous φ = 0, la mention « intérêts financés par le déficit » s'affiche avec deux précurseurs : l'écart au solde primaire stabilisant, et l'écart de r̂\* à sa valeur initiale (fiche 8).
   - *[Annotation du 30/12/2026 (#340, M54) : le texte de la mention est à réécrire, une hausse de taux abaissant désormais la consommation sous φ = 0 aussi ; voir l'annotation du 30/12/2026, fin du § 7.]* *[31/12/2026 : nouveau texte de la mention au même endroit (P718).]*
2. **Encaisse sans cliquet.** Elle est tenue par m > 1 (§ 9.2 ; propriété du § 9.6).
   - L'affichage du plafond de trésorerie dans la saisie n'était demandé que sous m = 1.
   - Le plafond reste visible comme cause d'écart après un placement raté (condition 5).
3. **Libellés.**
   - « Impôt sur le revenu des ménages », avec l'infobulle : « porte sur les salaires, dividendes et intérêts du mois précédent ; les intérêts des dépôts n'y entrent qu'au-delà de l'inflation visée ».
   - « Couverture des intérêts », avec l'infobulle du § 7 (réponse 1) et i^ref affiché à côté de i_B.
4. **Barème et taux apparent sur deux lignes** ; T^cou en ligne propre, en % du PIB.
   - Ordre de grandeur à afficher : « un point de taux au-dessus de la référence = dette/PIB × 1 point du PIB d'impôt par an ». Mesure : +0,257 % du PIB au tour 1 (§ 7). *[Annotation du 19/12/2026 : T9 (couverture des intérêts T^cou, E4) ~~+0,257 %~~ +0,3535 % du PIB au tour 1 (pas 0) d'une hausse du taux directeur d'un point (K-A(1), table T1, π̄ = 2 %, φ = 1) : c'est la dette consolidée d'ouverture, ~~0,257~~ 0,3535 année de PIB à la calibration de la décision M34, multipliée par l'écart de taux, identité de E4 (`uv run python outils/trajectoires_apres_choc.py --strict` : 0,353496 point). Valeur barrée : calibration indicative (#111). Ancien texte conservé.]*
5. **Dépense demandée, exécutée, et causes de l'écart.**
   - Les trois causes sont le plafond de trésorerie (E1, phase 2), le prix (G^plan/p_t contre le volume visé) et la part non servie (N6, phase 5).
   - Elles s'affichent avec les volumes de C et de I.
6. **Infobulle de la dette** quand le ratio baisse alors que l'encours monte ; un archétype à π̄ = 10 % dans le scénario O2 du J4.
7. **Aide.** Elle dit qu'une dépense permanente non financée entretient l'inflation et le taux (§ 7, réponse 6), qu'une relance est suivie d'un contrecoup au tour 18 *(annotation du 24/12/2026, #316 : creux au tour 23 sur le moteur)*, et qu'un taux tenu bas réduit la consommation (fiche 8, condition 8). *[Annotation du 30/12/2026 (#340, M54) : un taux tenu bas relève d'abord la consommation et ne la réduit qu'ensuite ; phrase à réécrire, voir l'annotation du 30/12/2026, fin du § 7.]*
8. **Tableau levier → indicateur → délai → contrepartie** (critère 17 (c)). Il est repris tel quel du § 7 dans l'encadré `joueur` de `sec:finances_publiques`, complété par la ligne « Couverture des intérêts » et par la contrepartie de la dépense : « émission et dépôts des entreprises au tour n ; aucun rationnement de trésorerie hors placement raté ». *(Annotation du 24/12/2026, #316 : vrai sous la hausse maximale servie en un tour, 20,52 % à π\* = 2 % ; au-delà, le plafond de caisse est actif au tour 1.)*
9. **Fenêtre longue** (après G −5 % permanente : consommation à −2,92 % au tour 600, +0,02 % au tour 120). **Réponse de `macro` : comportement à déclarer.**
   - *Hypothèse de mécanisme*, chiffrée à la main, non remesurée.
   - Sous la fermeture monétaire, une baisse permanente de G abaisse r̄ : de l'ordre de −4,8 points si la réponse est linéaire, d'après +96 pb par point de G (§ 3.C-4).
   - Sous S-ζ (ζ = 4), K/(n_a y) est multiplié par e^{ζ·0,048} = 1,212. La part d'investissement passe alors d'environ 13,95 % (fiche 8 § 3.C-4) à 16,9 % du PIB, soit +2,95 points, quand G baisse de 1,10 point.
   - À production potentielle donnée, C/PIB doit baisser d'environ 1,85 point, soit −2,8 % de la consommation, ordre de grandeur de la mesure de `jeu`.
   - Le taux directeur d'arrivée serait négatif, environ −1,9 % sans plancher.
   - À mesurer au J4, dans la fenêtre longue du scénario O2 (§ 9.6).

**Grandeurs restituées.**
- Niveaux normaux du § 3.C-3 à m = 1 ; les grandeurs marquées † changent avec m et seront republiées par le script d'état stationnaire.
- Les calculs à m = 1,1 sont faits à la main, sur la forme fermée exacte m·p_0/(1 − m·i/n_a), et non mesurés.

| Grandeur | Définition | Unité | Dénominateur | Fenêtre | Niveau normal (2 % ; 10 %) |
|---|---|---|---|---|---|
| Dette brute † (tableau du tour) | B de clôture / ΣPIB | % du PIB, une décimale | PIB des 12 derniers tours | clôture | 28,2 % ; 56,7 % (facteurs de fenêtre 1,0216 ; 1,0638). À 2 % et m = 1,1 : 28,4 % |
| Dette nette de l'encaisse ; part de la banque centrale (infobulle) | (B − M^G)/ΣPIB ; B_CB/B | % ; fraction | idem | clôture | sous E^CB = 0, la dette nette égale la consolidée (ligne suivante) ; B_CB/B = 0 au socle, « constant au socle » |
| Dette consolidée (fiche détaillée ; test zéro) | (B − M^G − E^CB) d'ouverture / (12 × PIB du pas) | années de PIB | 12 × PIB du pas | ouverture | 0,25674 ; 0,51013 ; indépendante de m |
| Solde public ; solde primaire | sommes sur 12 tours / ΣPIB | % du PIB | PIB des 12 derniers tours | 12 tours | −1,0185 et −0,2432 % ; −5,9005 et −0,2381 % |
| Solde primaire stabilisant et écart au solde réalisé | i_B B/n_a − Π^CB − (Γ^e − 1)(B − M^G − E^CB), sommé sur 12 tours, encours d'ouverture de chaque tour [*erratum du 04/10/2026 (`macro`, validation de `sec:finances_publiques`, C1) : le texte initial portait un facteur n_a en trop et la base (B − M^G), exacte sous E^CB = 0 seulement*] | % du PIB | PIB des 12 derniers tours | 12 tours | −0,2432 % à 2 % (0,7754 − 1,0185) ; écart nul à l'état stationnaire |
| Charge d'intérêts brute † et nette | i_B B/n_a ; i_B B/n_a − Π^CB | % du PIB | idem | 12 tours | 0,8324 et 0,7754 % ; 5,9162 et 5,6625 % |
| i_B ; i^ref | i_CB du tour ; (1 + r̄)(1 + π\*) − 1 | % par an | — | le tour | 3,02 et 3,02 % ; 11,10 et 11,10 % |
| Couverture des intérêts | T^cou/ΣPIB | % du PIB | idem | 12 tours | 0 à l'état stationnaire |
| Barème ; taux apparent | τ_H ; T_H/(Γ^e Y^HS_{t−1}) | % | assiette | le tour | 25 % ; égal au barème quand T^cou = 0 |
| Dépense demandée, exécutée, et ses trois causes | G^plan ; G ; décomposition (condition 5) | u.m. ; % | G^plan | le tour | exécuté/demandé = 1 |
| Encaisse en tours de paiements (hors tableau) | M^G/PB | tours | PB du pas | clôture | m par construction : indicateur mort (§ 7) |
| Émission par souscripteur (fiche détaillée) | lignes 19a | u.m. par tour | — | le tour | 19a-BC = 0 au socle |
| Parts non payées (événement) | E13 | u.m. | — | le tour | 0, avec « Adjudication non couverte » (fiche 7, condition 7) |

*Annotation du 01/01/2027 (#148 ; M57 ; mot de `jeu`).* S'y ajoute l'**épargne de l'État**, max(0 ; M^G − M^G\*) à la clôture, en % du PIB des 12 derniers tours, hors adjudication ratée ; 0 à l'état de référence. La dette brute s'arrête à zéro, l'épargne prend la suite. Affichage en branche 7, avec les leviers budgétaires.

**À savoir pour la branche 7 et #89 : l'épargne avance la reprise, puis le repli.** L'État qui a une épargne paie la remontée en entier, tant que l'épargne y suffit ; l'État encore endetté n'en a pas la caisse, même pour une remontée plus faible.

| Dépense visée, puis rendue | État à ce moment | Part payée le premier mois |
|---|---|---|
| × 0,6, tours 1 à 80, π\* = 2 % | épargne, 4,0 % du PIB des 12 derniers tours | 100 % (72 % avant M57) |
| × 0,6, tours 1 à 60, π\* = 2 % | dette, 8,2 % | 69,7 % |
| × 0,8, tours 1 à 120, π\* = 2 % | dette, 8,0 % | 92,5 % |

Dans le premier cas, contre le moteur d'avant : production +2,57 % au tour 82, puis −1,72 % au tour 96. Première ligne : `91c70ed` et `outils/releve_titres.py`. Deuxième et troisième lignes : sondes hors dépôt, remesurées le 01/01/2027 par la fonction `derouler` du même outil ; à porter dans un outil avant de fonder une règle.

*Annotation du 01/01/2027 (P763 ; #338).* **La première ligne et la production qui la suit sont historiques** : elles valent pour `91c70ed`, sans rappel de dette. Au code du rang 5 de la ligne 26 (visa V1 donné, P765), la dette n'est pas éteinte au tour 80 et 69,73 % de la dépense visée sont payés au tour 81, puis 100 % au tour 82. La règle demeure là où l'épargne existe : dépense × 0,6 aux tours 1 à 130, 100 % payés au tour 131 (CT-9′, fiche T5, § 2.2 et § 9.1). Deuxième et troisième lignes non remesurées avec le rappel.

### 9.6 Tests prévus au J3, puis au J4

Chaque test énonce une propriété et un seuil écrits avant l'essai : critères 1 à 23, réserves C51 à C56, conditions C59 à C62.

| Jalon | Test | Propriété | Seuil |
|---|---|---|---|
| **J1 (n° 4 bis, P16 (a))** | **Ratio dette/PIB stationnaire (critère 5 ; critère de passage de J1, M19)** | Le script d'état stationnaire publie la dette consolidée (B − M^G − E^CB) d'ouverture / (12 × PIB du pas), **en années de PIB** : ~~0,09466 / 0,25237 / 0,49978~~ ~~0,09880 / 0,25726 / 0,51172~~ **0,20440 / 0,35398 / 0,59499** (n_a = 4, dans le domaine à la table T1, #87), ~~0,09884 / 0,25674 / 0,51013~~ **0,20444 / 0,35350 / 0,59359** (n_a = 12), ~~0,10045 / 0,25844 / 0,51438~~ ~~0,09886 / 0,25654 / 0,50952~~ **0,20446 / 0,35331 / 0,59305** (n_a = 52) (*Annotation du 17/11/2026 (M34, #92, #130, #62 ; republication à la table T1, rang 9 de la calibration ; décision inchangée).*) *[remesure du script d'état stationnaire, 05/10/2026 (#84), visa du mainteneur du même jour : la maquette tenait σ en pas (même cause que les écarts à 2 %, reproduite en tenant σ en pas) ; point n_a = 4 hors domaine (#87)]*, à π̄ = π\* = 0 / 2 / 10 % ; avec le solde de Domar (~~0,1959 / 1,0185 / 5,9005~~ **0,4052 / 1,4023 / 6,8659** % du PIB à n_a = 12) et la décomposition ν_H·YD^HS/PIB − (L − D_F)/(12 PIB) + E^Bk/(12 PIB) (~~0,6505 − 0,4560 + 0,0622~~ **0,7165 − 0,4564 + 0,0934** à 2 %). La dette brute est publiée à la valeur de m retenue | égal aux chiffres publiés de la fiche ; au J3, égal au moteur à t = 0 à 1e−9 près (ADR 0005, point 20) |
| J1 (n° 4 bis), puis J3 | Critère 13 de la fiche 8 (#80) | r̄ en lecture (α) à π\* ∈ {0 ; 1 ; 2 ; 3 ; 4 ; 6 ; 10 %} : ~~1,536 / 1,203 / 1,000 / 0,878 / 0,813 / 0,799 / 1,075 %~~ ~~1,632 / 1,264 / 1,000 / 0,818 / 0,706 / 0,656 / 1,146 %~~ ~~1,270 / 1,109 / 1,000 / 0,932 / 0,899 / 0,922 / 1,278 %~~ ~~1,254 / 1,103 / 1,000 / 0,936 / 0,904 / 0,925 / 1,260 %~~ **1,108 / 1,045 / 1,000 / 0,971 / 0,958 / 0,976 / 1,176 %** (dernières valeurs : annotation du 01/01/2027 (#338, M53 ; décision inchangée) ; Annotation du 30/12/2026 (#340, M54 ; décision inchangée) ; script, 05/10/2026, puis table T1, ζ = 8, Annotation du 17/11/2026 (M34, #55, #130, #62 ; republication à la table T1, rang 9 de la calibration ; décision inchangée). ; verdict sur la liste L2, puis I^vol/y et C/PIB au J3) | **échec attendu**, avec renvoi à #80 ; un succès inattendu fait échouer la batterie |
| J3 | État stationnaire (critère 4) | Un pas sans choc depuis l'état résolu laisse Y^HS sur son sentier, T^cou = 0, M^G\* = m·PB et les ratios du tableau du § 9.5 à leurs formes fermées, pour π̄ ∈ {0 ; 2 ; 10 %} et n_a ∈ {4 ; 12 ; 52} ; facteur de Domar 3,9802 / 3,9671 / 3,9620 % à 2 % | 1e−10 relatif |
| J3 | Cas à la main (critère 1) | Appel direct, dépense +10 % sur un pas, s_CB = 0,5 : lignes 2, 6, 7, 11b, 11c, 16, 19a, 20 et 22 ; V_G par le stock et par les flux (référence de maquette : écart −2,8e−16, § 3.C-7) ; E^CB = 0 par le stock de clôture (C58) | 1e−12 × S |
| J3 | Parts non payées (critère 12) | Cas (i) : placement raté de moitié sur un tour. Cas (ii) : perte de la banque centrale égale à deux fois M^G, avec un placement raté (C60). Cas (iii) : impôt des ménages supérieur à leurs dépôts (QM8). Postes publiés après chaque phase ; aucun découvert implicite, aucun intérêt capitalisé | 1e−12 × S ; ordre de priorité exact |
| J3 | Caisse (critère 11 ; **propriété de `jeu`**, écrite ici avant l'essai) | « Aucun rationnement de caisse pour une hausse de dépense de 10 % d'un tour au suivant, ni au retour d'une baisse de 5 % pendant 12 tours, à π̄ ∈ {0 ; 2 ; 10 %} » ; aucun rationnement sur 720 pas sans choc ; G +5 % pendant 12 tours avec le plafond (C53) | exécuté/demandé = 1 à 1e−12 ; m et sa marge publiés avant l'essai |
| J3 | Lecture nette | En fin des phases 5 et 6, M^G ≥ 0 sans rationnement par le noyau ; la contrainte est tenue par E1 et E6 | exact |
| J3 | Neutralité de m et de s_CB (C59 ; § 6.4) | m 1 → 1,1 : revenus, y, p, i inchangés ; L^CB et B_Bk relevés de (m − 1)·PB ; s_CB 0 → 0,05 → 0,5 : allocations inchangées ; Res > 0 au-delà de s_CB ≈ m·M^G/B | 1e−12 relatif |
| J3 | Couverture (E4 ; C45) | Appel direct : +1 point de i_CB → ΔT^cou = Δ·(B − M^G − E^CB)/n_a au tour n ; ΔYD des ménages au tour 1 nulle (§ 7 : +0,000 %) ; φ = 0 → T^cou = 0 | 1e−12 relatif |
| J3 | Vitesses et arrivée (critère 7 ; C36) | Le bloc 9 n'a aucune vitesse. Branches ×0,5 et ×2 des autres blocs : point fixe identique ; arrivée après trois chocs (dépense +1 % aux tours 1 à 12 ; marche de π\* +1 point ; π^e +1 point) ; G +1 % permanente : arrivée à moins de 1e−3 en 20 demi-vies (maquette : 1,9e−8 au tour 5 500) | 1e−6 relatif après H = max(720 ; 20 demi-vies), H déclaré avant l'essai *[Annotation du 19/12/2026 : critère jugé par le critère S2 (J3), tenu à π̄ = 2 % (#256 ; visa du mainteneur, P557). Horizons précisés avant l'essai (P544, P546, P552). Pour la dépense +1 % sur 12 tours, π^e +1 point et G +1 % permanente : H = max(720 ; ⌈20 t½⌉). Pour la marche de π\* : ⌈24 t½⌉. t½ est la demi-vie de la racine dominante du socle complet lue par l'outil du critère S1 (J3), pire des deux régimes, plus grande des lectures à 2 et 3 %. Soit 4 656 et 5 587 pas à la référence (t½ = 232,77 tours), au lieu des 5 450 pas tirés de la maquette (272,50 tours), et 6 298 et 7 557 pas pour toutes les vitesses ×0,5 (t½ = 314,87 tours). Le seuil « 1e−6 relatif après H » est jugé branche contre référence (seuil 1 de S2). G +1 % permanente : la mesure du moteur remplace celle de la maquette (« 1,9e−8 au tour 5 500 », sur i, non comparable terme à terme). r̂\* est à 8,82e−7 de la forme fermée (α) au pas H − 1 = 4 655 à la référence, à 9,11e−7 au plus sur les 27 branches (λ_e ×0,5), pour un seuil de 1e−3. Point fixe identique : ligne 19 (ii-a) de I1, tenue. Ancien texte conservé. Spécification, § calibration, « Critère S2 (J3), verdict ».]* |
| J3 | Stabilité (critère 8 ; C36 (i)) | Rayon < 1 à la calibration (maquette ~~0,997486~~ ~~0,997026~~ ~~0,997027~~ ~~0,997410~~ 0,996879 à 2 %) et dans la grille (pire cas ~~0,998883~~ ~~0,997938~~ ~~0,997940~~ ~~0,998306~~ 0,997648 ; 12/12/2026 : après la décision M38, #258 ; 30/12/2026 : après la décision M54, #340 ; 01/01/2027 : avec le rappel de dette, M53, #338) ; gain statique < 0 (maquette ~~−0,2208 % de y par point~~, barré dans la spécification, P275 : grandeur non identique à dθ_G/dr̄) [06/12/2026, #237 : valeurs barrées d'avant T1 ; en vigueur sous (L), λ_e calé par #163 sous Ball (1994), `sec:finances_publiques-conditions`] *[Annotation du 19/12/2026 : ligne 21 de I1. Rayon < 1 tenu par le critère S1 (J3) à la calibration et sur la grille G (P421, P446 ; M38). La clause « gain statique < 0 » n'a pas de verdict sur le moteur ni à T1 : elle est versée à #267 (P561), avec la ligne 19 (i), et un critère est à écrire avant l'essai. #114 est fermée par la PR #265. Ancien texte conservé.]* | exigence *[Annotation du 19/12/2026, suite : ligne 21 de I1, clause « gain statique < 0 », jugée à la table T1 (#267 ; verdicts visés par le mainteneur le 19/12/2026) : G₀ = ∂(C + I)/∂r̂\* ÷ (p·y_pot) à production tenue = −0,320 point de p·y_pot par point de r̂\* au point de référence (−0,314 par point de i_CB), négatif aux 9 points jugés sous φ = 1 : **tenu**. Valeur de maquette ~~−0,2208 %~~ barrée (P275 : autre grandeur, autre calibration, autre unité). Ancien texte conservé.]* |
| J3 | Pays joué (C62) | φ\* publié par π̄ (~~≤ 0~~ sans objet / ~~0,131~~ ~~0,244~~ sans objet / ~~0,487~~ ~~0,604~~ ~~0,483~~ 0,246) ; temps de doublement sous φ = 0 (~~382~~ ~~716~~ sans objet, boucle amortie, et ~~63~~ ~~70~~ ~~124~~ 618 tours ; ~~*381 tours, maquette 381,6, annotation du 15/11/2026 ci-dessous*~~) [06/12/2026, #237 : valeurs barrées d'avant T1 ; en vigueur sous (L), λ_e calé par #163 sous Ball (1994), `sec:finances_publiques-conditions` ; 30/12/2026, #340 : remesure après la décision M54 ; 01/01/2027, #338 : remesure avec le rappel de dette (M53)] | publication |
| J3 | Racine (C51) | ~~r̄ > −5 % : racine unique dans le domaine ; voisinage dynamique de la racine parasite mesuré~~ φ = 1 : racine unique, sans racine parasite, à ζ calibré ; φ = 0 : racines publiées avec le signe de dθ_G/dr̂\*, trajectoire classée sans présomption, aucune arrivée exigée (correction prospective du 05/10/2026, `6631f7d`, `bfb01f8`) | publication |
| J3 | θ_H (C52 ; critère 14) | θ_H au sens de la l. 1543 (0 sous HS) et part de la vente imprévue (0,498) ; rayon de la boucle de `sec:menages` refait avec les impôts | publication |
| J3 | Bornes (critère 16) | Placement raté de moitié pendant 12 tours ; dépense doublée pendant 12 tours (#53) | plafond de E1 désactivé au plus tard 12 tours après la fin du choc, sans réactivation |
| J3 | Test zéro (critère 15) | 720 pas sans choc, moyennes par blocs de 60 pas, plusieurs graines | bandes à confirmer avec O1 (M19) : dette consolidée ±0,02 an de PIB ; solde ±0,2 point ; M^G\*/PIB ±2 % relatif ; B_CB/B ±1 point ; aucune part non payée |
| J3 | « −2 points » de la fiche 6 (#55 ; M33) | Baisse permanente de 2 points **du taux directeur**, écarts du bloc banque constants : distribution positive au ζ calibré | ζ < 17,85 (lecture écrite avant l'essai) |
| J3 | Phases et empreinte (critères 2 et 19) | Aucune écriture en phase 1 ; en phase 6, aucune lecture d'une écriture de la phase ; une variable d'état (Y^HS) ; reprise exacte, y compris φ = 0 et ς_B ≠ 0 | décompte exact ; trajectoire identique |
| J3 | Coût (critère 20) | Part du bloc dans `tests/invariants/test_budget.py` | ≤ 0,48 ms par pays-pas |
| J3 | Calibration (critère 22 ; C55) | τ_H, ν_H et la dette publique sur des sources lues et datées ; r − g et le multiplicateur budgétaire restent des points contestés | sources citées, ou « non trouvée » |
| J4 | #56 (critère 18 ; P1, P2) | Règle de référence, puis pays joué, à π̄ = 0, 2 et 10 % ; archétype à dette élevée | critères écrits avant l'essai (fiche 8, critère 15) |
| J4 | Seuils de `jeu` (critère 17 (d), (h)) | (d1) τ_H +1 point : solde +0,2 point au tour 12, production 0,1 % (maquette : +0,791 ; −0,838 %) ; (d2) +1 % : 0,1 % ; +5 % : 0,5 % ; (d3) publié sous la règle et en pays joué, archétype à 10 % compris | seuils du § 2, inchangés |
| J4 | Fenêtre longue (condition 9) | G −5 % permanente, 600 tours : consommation, part d'investissement et taux directeur publiés ; hypothèse du § 9.5 confrontée | publication |
| J4 | Restitution (#82) | Niveaux normaux restitués égaux à ceux du script ; scénario O2 (G +5 % pendant 12 tours, à 2 % et à 10 %), écarts aux tours 12, 60 et 120 | 1e−9 relatif |

*Annotation du 31/12/2026 (#56 ; `macro`, corrigée par `monnaie` ; P730 à P732 ; décision inchangée).* **P1 et P2 tenus** au moteur assemblé sous la règle de référence (φ = 1), dans les cinq configurations (π\* = 0, 2 et 10 % ; DETTE ÉLEVÉE « épargne », dette brute de 97 % du PIB annuel, et « crédit faible », 77 %) et sous (A) et (B) (`uv run python outils/critere_15.py` ; texte d'essai et résultat : fiche 8, § 9.6). Essai peu sévère pour le canal rentier, comme annoncé : la couverture E4 l'annule, et la dette n'agit alors qu'à travers la désinflation. Prédiction « effet voisin de la référence » vérifiée à court terme sous (A) (production cumulée des tours 1 à 12 à 6 % près, prix au tour 36 à 16 % près), **démentie à long terme** : sous (B), l'écart de glissement au tour 120 vaut −0,226 et −0,217 point, contre −0,392 à la référence. E4 reprend l'excédent de taux nominal, non le gain réel que la désinflation donne aux créanciers de l'État, d'autant plus grand que la dette l'est ; sens établi, part non isolée en entier. **Sans couverture (φ = 0), publié sans verdict** : production cumulée des tours 1 à 12 en baisse partout sous (A), mais signe inversé des prix au tour 36 (A) et au tour 120 (B) à π\* = 10 % et sous les deux DETTE ÉLEVÉE, et du glissement au tour 120 (B) dans ces trois cas et à π\* = 2 %. C'est la dominance budgétaire déclarée. « Crédit faible » s'inverse plus qu'« épargne » (prix au tour 120 : +2,649 contre +1,291 %), contrairement à la prédiction, juste à l'impact seulement : l'épargne supplémentaire des ménages y est plus vite achevée, ce qui fait environ la moitié de l'écart ; l'autre moitié existe sans ce frein, et les dividendes des entreprises, qui n'y baissent pas, en sont une cause possible, non isolée. Le niveau de la dette ne suffit donc pas à prédire l'inversion : à reprendre dans l'essai du levier qui ouvrira φ. Résultats du modèle, non faits empiriques ; configurations d'essai sans source. #56 reste ouverte (équilibre entre leviers, P733). *Annotation du 01/01/2027 (#338 ; `monnaie` ; P740).* Avec le rappel de dette, « signe inversé des prix à π\* = 10 % et sous les deux DETTE ÉLEVÉE » ne vaut plus que pour « crédit faible » ; le glissement au tour 120 (B) reste inversé à 10 % et sous les deux DETTE ÉLEVÉE, non à 2 %. Sous φ = 1, l'écart de glissement au tour 120 (B) vaut −0,455 et −0,396 point, contre −0,513 à la référence : l'affaiblissement à long terme demeure, mais il est bien moindre. Détail : fiche 8, § 9.6.

*Annotation du 15/10/2026 (#65, #107 ; décision inchangée).* Lignes « Stabilité » et « Pays joué » : sous l'assiette E12 amendée le 04/10/2026 (−T^cou_t, § 8), la maquette conjointe de la spécification (`outils/maquette_conjointe.py`, lecture (c) du rayon) donne 0,997118 à 2 %, pire cas 0,998732 sur les 29 branches de la grille G que le socle exécute, et φ\* ≤ 0 / 0,174 / 0,650 ; les valeurs de ces lignes ont été mesurées avant l'amendement et restent publiées. Les critères du jalon J3 sont arrêtés dans `tab:criteres-j3` de la spécification (S1).

*Annotation du 15/11/2026 (#132, rang 6 de J3-d2, `docwriter` ; critères précisés avant tout essai par P156 à P164, `docs/feuille-de-route.md` § 1).* Verdicts et publications sur le socle complet : spécification, `sec:finances_publiques-conditions` (« Verdicts sur le socle complet ») et `sec:calibration` (« Stationnarité du socle complet ») ; aucune ligne (a) n'échoue. Lignes de ce tableau en retard sur la spécification, sans réécriture : « Neutralité de m et de s_CB » se lit ν_G porté de 1,1 à 1,2, référence 1,15 (et non m de 1 à 1,1), θ_CB de 0 à 0,05 puis 0,5, seuils de 1e−10 relatif sur 720 pas et de 1e−12·S par pas, réserves et refinancement à leur forme exacte (P156, P160) ; « Lecture nette » se lit M^G + ε S^G ≥ 0, E1 lisant max(0 ; M^G) et E6 M^G brut (P125) ; « Cas à la main » : s_CB se lit θ_CB ; « Pays joué » : voir l'annotation des temps de doublement ci-dessus et les deux méthodes publiées ; « État stationnaire » : M^G\* = ν_G·PB, et le facteur de Domar de référence est celui du script, non de la maquette (précédent P77).

### 9.7 Conditions transmises

**Fiche 5 (`macro`) :**
- C52 : θ_H effectif (0 au sens de la l. 1543 ; 0,498 en part de la vente). La boucle de la l. 1543 (« sans impôts ni transferts », θ_H = 0,8 ou 1) est refaite au J3.
- L'impôt non recouvré relève de E13, sous la réserve de QM8.
- Sous M33, i_B ≡ i_CB : les conditionnels « si le taux des titres suit le taux directeur du tour » (l. 1547, l. 1629) deviennent affirmatifs.
- b est déjà la dette consolidée (C42, l. 1547).

**Fiche 6 (`macro`) :**
- C37 est tenue par E4 sous φ = 1 ; sous φ = 0, le surcroît d'intérêts est financé par le déficit (écart déclaré).
- **ζ est maintenu** : M33 ne retient pas « un autre canal de niveau du taux » (l. 1660).
- T_F : E5, avec τ_F = 0 au socle (QM5).
- Le critère « −2 points » se lit sur le taux directeur, écarts constants (l. 1794, l. 1897).
- La fermeture retenue est monétaire (M32 (e)) ; la contestation de la littérature reste déclarée (l. 1869).

**Fiche 7 (`monnaie`) :**
- La lecture (f) est tranchée : A8. B8 devient E11 du bloc 9 ; la banque est retirée de la phase 7 ; ς_B est lu par le bloc 9.
- C29, au signe de (i) : +Δ·(B − M^G − E^CB)/n_a.
- Les valeurs stationnaires de `sec:banque-stationnaire`, calculées sous l'hypothèse « M^G\* égal à un pas de paiements bruts de 25 % du PIB » (l. 2214), sont à republier avec E8. L^CB et B_Bk montent de (m − 1)·PB, soit environ +0,0019 an de PIB à 2 % pour m = 1,1 (§ 6.4).
- C59 (seuil de position × m) ; C63.

**Fiche 8 (`monnaie`, M32) :**
- s_CB écrit en phase 1, paramètre d'archétype valant 0, de domaine [0 ; 1].
- Π^CB = i_CB(M^G + E^CB)/n_a sous (i).
- C60 (forme : QM2 ; siège : QM3) ; C59.
- r̄ de la lecture (1), lu par E4 comme r^ref.
- Le pays joué (φ = 0) est déclaré en dominance budgétaire.
- Critère 13 : #80.
- La fiche confirme, à son § 9, qu'aucun ordre interne n'est nécessaire entre 19a et 19b en phase 7.

**J4 :**
- #82 (conditions 1 et 3 à 8) ; #56 ; scénario O2 avec un archétype à 10 % ; fenêtre longue (condition 9).
- **Levier de cible (#54)** : si π\* < 0 devient possible, la propriété de caisse est revérifiée. La borne 1,10·Γ̄·s_G y change (§ 6.4, point 4 ; s_G > 1 si i_CB < 0).

**J6 :**
- prime souveraine, durée de la dette (variante V), limite de détention (C22), défaut ;
- intérêts impayables ; recapitalisation après une perte non couverte (C60) ;
- coût de portage de l'encaisse (i_B − i_CB)(m − 1)·PB/n_a dès que i_B ≠ i_CB (§ 6.4, point 3).

**`architect` :**
- ADR 0011 (proposé) ;
- annotations de l'ADR 0005 (points 5, 10, 13) ;
- qualification des retouches de `tab:phases` (QM3, QM4) et des points de M31 restés à qualifier (phase 3, phase 8 (c)) ;
- QM8 au J2 ;
- `CONTEXT.md` : « encaisse visée », « couverture des intérêts », « assiette de Haig-Simons », « transferts non versés », « perte de la banque centrale non couverte » ;
- statut de l'inventaire `docs/blocs/README.md`.

**`jeu` :** #82 ; réponse à la condition 9 (§ 9.5) ; valeur de m et sa marge, à lui communiquer avant l'essai.

### 9.8 Surface d'impact documentaire (pour `docwriter`)

Encadrés `proposee` citant M33, sans label (§ 9.1). Les numéros de ligne sont ceux de `9cc1ead`.

**`sec:finances_publiques`**, à écrire à la place du texte d'attente (l. 2353-2357) :
- **encadré de décision M33** : option C-HS ; socle commun pris avec M32 (A8, i_B ≡ i_CB, E^CB_0 = 0, lecture nette, M^G\* = m × paiements bruts, P2 (i)) ; couverture des intérêts à deux valeurs ; critère 13 (#80) ; « −2 points » ;
- **tableau E1 à E13**, avec phase, statut et label prévu, sur le modèle de `tab:banque-equations` ;
- **identité de notation i_B ≡ i_CB**, déclarée une seule fois, sans label (prime nulle, J6) ;
- **dépense** (E1, E2) :
  - plan indexé sur le potentiel ; plafond à seuil-base ; élasticité −1 ;
  - sur-commande (#53) : plafond, prix et part non servie ;
- **impôts et couverture** (E3 à E5) :
  - assiette de Haig-Simons retardée ; T9 réel ; φ ∈ {0 ; 1} ;
  - `\limites` : non-superneutralité, Leeper par analogie, racine parasite (r̄ > −5 %) ;
- **transferts** (E6) et **intérêts** (E7) ;
- **phase 7 sous A8** (E8 à E11) : ordre C25, ς_B, reliquat sans limite (#78) ;
- **parts non payées et ordre de priorité** (E13 ; QM2, QM3) ;
- **tableau des phases du bloc** (§ 9.4) ;
- **état stationnaire** :
  - identité de la dette ; Domar ; valeurs du § 3.C-3 ;
  - dépendances à n_a et à π̄ ;
  - état initial résolu ;
- **conditions** C51 à C63 et **tests** du § 9.6 ;
- **grandeurs restituées** (§ 9.5) ;
- **encadré `joueur`** : tableau de la condition 8 ;
- **encadré `portee`** :
  - B_H ≡ 0 ; ni prime, ni durée, ni défaut (J6) ;
  - aucun levier d'offre ;
  - fiscalité de la consommation renvoyée au J4.

**`sec:cadre-caisse`** :
- l. 482 : **lecture nette du contrôle de caisse**, écrite pour tous les payeurs sauf la banque, avec ses deux conditions (renvoi à l'ADR 0011 (proposé), et à l'annotation du point 10 de l'ADR 0005 par `architect`) ;
- l. 498-503 :
  - la formule devient un rappel de E9, avec M^G\*_t daté ;
  - « encaisse stationnaire » devient « **encaisse visée** » (P2 (i)) ;
  - « n'excède pas les paiements bruts d'un pas » devient « vaut m fois les paiements bruts exécutés du pas, m > 1, paramètre du bloc État et dette (décision M33, citant M22) » ;
  - « Elle n'est pas un paramètre : c'est une variable de l'état initial résolu » est supprimé ;
  - « environ un mois de dépenses publiques » devient « environ m mois » ;
- l. 505 : provenance complétée par M33.

**`sec:calibration`** :
- l. 2411 : retirer « l'encaisse stationnaire du Trésor M^{G\*} » de la liste « Ne sont pas des paramètres » ;
- nouvel encadré « paramètres du bloc État et dette, décision M33 » : τ_H et m, leurs domaines, la règle de fixation de m avant l'essai ;
- lignes τ_H et m de `tab:calibration`. Les leviers vont à `tab:leviers`.

**`tab:phases` (l. 529-538)** :
- l. 530, phase 1 : contenu + « part de souscription de la banque centrale s_CB (décision M33) » ;
- l. 531, phase 2 : contenu + « transferts du pas » si QM3 (ii) est retenue ;
- l. 532, phase 3 : banque retirée des écrivains (M31, retouche restée à qualifier) ;
- l. 536, phase 7 : écrivains « État, banque centrale » ; contenu « émission ; souscriptions primaires proposées par l'État (A8) ; achats décidés de la banque centrale » ;
- l. 537, phase 8 : (b) « banque centrale, puis État » si QM3 (i) ; (c) « taux des crédits et des dépôts du pas suivant » (M31) ;
- l. 538, phase 9 : « noyau, puis ménages, investissement, État, puis moteur » si QM4 est retenue ; l. 513 : ajouter l'assiette de l'impôt des ménages aux variables servies.

**Autres passages du cadre** :
- l. 549 (`portee`) : la durée de la dette est renvoyée au J6 (variante V, décision M33).

**`sec:banque` (lecture (f) tranchée)** :
- l. 1998 et 2009 : A8, la banque ne souscrit plus en phase 7 ;
- l. 2040 : ligne B8 de `tab:banque-equations`, retirée ou marquée « équation E11 du bloc État et dette » ;
- l. 2120-2136 (`sec:banque-placement`) : la règle renvoie à E11 ; la banque est passive ;
- l. 2094, 2097, 2171, 2314 : i_B ≡ i_CB affirmatif ;
- l. 2165 : retouches de `tab:phases` faites ;
- l. 2214 et 2229 : M^G\* selon E8, valeurs stationnaires republiées ;
- l. 2253.

**`sec:menages`** :
- l. 1443 : renvoi à E13 ;
- l. 1543 et 1545 : C52 ;
- l. 1547 et 1629 : conditionnels rendus affirmatifs.

**`sec:investissement`** :
- l. 1660 : ζ maintenu ;
- l. 1794 et 1897 : « −2 points » lu sur le taux directeur, écarts constants, ζ < 17,85 ;
- l. 1869 : fermeture monétaire retenue (M32 (e), M33), le point restant contesté dans la littérature ;
- l. 1907 : C37 tenue par la couverture des intérêts.

**`sec:leviers`** :
- l. 2380 (`tab:leviers-cadre`) : « dans la mesure où leur taux suit le taux directeur » devient « au taux directeur du tour (i_B ≡ i_CB, décision M33) » ;
- l. 2399 (`tab:leviers`) : lignes barème τ_H, dépense s_G, transferts s_Tr, couverture φ (deux valeurs), τ_F si QM5 est confirmée, chacune avec type, unité, délai et contrepartie.

**`tab:symboles`** :
- l. 2766 (i_X) : i_B ≡ i_CB au socle ;
- l. 2779 : M^{G\*}, « encaisse visée du Trésor, m fois les paiements bruts du pas, variable du pas ». Explication du cumul de la marque ∗ avec une valeur stationnaire (P2 (i) ; `CONVENTIONS.md` § 5.2) ;
- l. 2794 : Π^CB = i_CB(M^G + E^CB)/n_a sous (i) ;
- nouveaux symboles, chacun vérifié par `grep -c -F` à 0 occurrence à `9cc1ead` :
  - `\tau` : 0 ;
  - `\varphi` : 0 ;
  - `i^{\mathrm{ref}}` : 0 ;
  - `Y^{\mathrm{HS}}` : 0 ;
  - `G^{\mathrm{plan}}` : 0 ;
  - `\hat y` : 0 ;
  - `mathit{PB}` : 0 ;
  - `mathit{Em}` : 0 ;
  - `T^{\mathrm{cou}}` : 0 ;
  - `s_G` : 0 comme symbole (les quatre occurrences de la chaîne sont le nom de fichier `mesures_G_K`, ce qui corrige C56) ;
- s_G, s_Tr et s_CB prennent la lettre s, réservée comme indice d'acheteur (v_{s,j,t}) : explication ou autre lettre (QM7) ;
- symbole de m (QM7).

**Autres tables et sections** :
- **`sec:ecartees`**, nouvelle sous-section « État et dette (décision M33) », après la l. 2647 :
  - A (instable dans la boucle conjointe) ; B (dette ancre du taux réel, historique, drapeaux) ;
  - C-WB, C-Y, C-Yhi ; D (arrivée réglée par un gain) *(motif corrigé le 25/12/2026, § 8 : dépendance du taux réel neutre à la cible d'inflation)* ;
  - E comme valeur par défaut ; F (instabilité 4 par le budget) ; L ; V (J6) ;
  - φ continu ; m = 1 (cliquet) ; encaisse de niveau fixe ;
  - variante de propriété des lignes 19a ; i_B (ii), (iii) et (β).
- **`tab:instabilites`**, paragraphe après la l. 2715 :
  - le bloc ne réintroduit ni la 2 (aucune avance), ni la 3 (aucun coupon de consolidation), ni la 5 (aucun dividende de trésorerie), ni la 4 (F écartée) ;
  - la 15 : plafond à seuil-base, inactif avec marge, désactivation testée ;
  - la 16 : aucun poste par différence.
- **`sec:changements-v3x`** : ligne 14 après la l. 115, « État et dette (décision M33), proposé ».
- **Synthèse des cinq points de #26** (rang 11 de la feuille de route ; SHA à compléter par `docwriter`) :

  | Point | Fiche | Réponse |
  |---|---|---|
  | 1. Perte de la banque centrale non payée | 8 et 9 | couverte par l'émission sous α ; sinon E13 « perte de la banque centrale non couverte », bloc 9, 8 (b), sans créance, E^CB réduit ; recapitalisation au J6 (C60 ; M32, M33) |
  | 2. E^CB constant en niveau | 8 | E^CB_0 = 0, forme (ii) (M32) |
  | 3. Encaisse M^G\* | 9 | M^G\*_t = m × paiements bruts du pas, m > 1 (E8 ; M33), lecture nette ; P2 (i) |
  | 4. Découvert intra-pas | 7 | sans intérêt (l. 485 ; M31) |
  | 5. Corridor | 7 et 8 | corridor de largeur nulle (M32) ; refinancement B7 (M31) |

- **Inchangées** (sous QM2 (a)) :
  - `tab:matrice-flux`, `tab:portes-monnaie` et `tab:matrice-bilans` (sortie de `verifier_matrices.py` au § 9.4) ;
  - `tab:instruments` ; `tab:correspondance` (aucun label au J1) ;
  - `tab:chantiers` (l. 2665 : aucun essai sur le moteur).
- **Hors périmètre, signalé** : `tab:production-equations` porte deux lignes « N8 » (l. 595 et 596 : coût unitaire, et coût moyen pondéré et variation des stocks).

## 10. Historique de la fiche

| Date | Événement | Auteur |
|---|---|---|
| 04/10/2026 | Ouverture (issue #73) ; § 1 et § 2 proposés (jalon 1), en attente de validation des critères par le mainteneur | `macro` ; session principale |
| 04/10/2026 | Relecture croisée intégrée (avis de `macro`, `monnaie` et `jeu`, une relance ciblée ; qualifications d'`architect`) ; options ouvertes marquées « à trancher par le mainteneur » | `macro` ; `monnaie` ; `jeu` ; `architect` ; session principale |
| 04/10/2026 | Critères validés par le mainteneur (jalon 1 de #73 terminé), amendements adoptés consignés au § 2 | mainteneur ; session principale |
| 04/10/2026 | Jalon 2, première partie : § 3 à § 5 instruits (huit options sur la maquette conjointe unique des fiches 8 et 9 ; recommandation de l'option C-HS) ; § 6 et § 7 à rendre | `macro` ; session principale |
| 04/10/2026 | Avis de `jeu` (§ 7) : C-HS lisible sous neuf conditions, dont deux soumises au mainteneur (couverture des intérêts en levier distinct du barème ; encaisse sans cliquet, m > 1 ou propriété équivalente) ; F écartée | `jeu` ; session principale |
| 04/10/2026 | Avis de `monnaie`, expert consulté (§ 6) : favorable à C-HS ; critère 13 de la fiche 8 : résidu des trois conventions 0,019 point (contre 0,112, C57), voie (c) recommandée (échec déclaré, défaut connu, échec attendu au J3) ; conditions C57 à C63 ; fiche « avis rendus », sous réserve de C57 et C58 | `monnaie` ; session principale |
| 04/10/2026 | Complément de `monnaie` au § 6.4 : aucune objection monétaire à m > 1 (modification de la l. 502, décision citant M22) ; accord avec `jeu` sur la couverture des intérêts en levier distinct à deux valeurs ; C62 amendée | `monnaie` ; session principale |
| 04/10/2026 | C57 et C58 intégrées (remesurées par `macro`) : résidu du critère 13 à 0,019 point, profil de r̄, contributions par source ; diagnostic E^CB corrigé. Avis de `macro` : favorable à la voie (c), au levier de couverture à deux valeurs et à m > 1 | `macro` ; `monnaie` ; session principale |
| 04/10/2026 | Décision du mainteneur : M33, prise par paire (M32-M33) ; voir § 8 | mainteneur ; session principale |
| 04/10/2026 | Issues créées sur accord du mainteneur : #80 (critère 13), #81 (restitution J4 banque centrale), #82 (restitution J4 État et dette) ; commentaires publiés sur #54, #73 et #55 | session principale |
| 04/10/2026 | § 9 instruit (conséquences de M33 et du socle commun avec M32) : équations E1 à E13 et labels prévus ; paramètres τ_H et m (m > 1, borne 1,10·Γ̄·s_G recalculée) ; 28 lignes de `tab:matrice-flux` avec leur propriétaire sous A8 ; lecture nette du contrôle de caisse ; restitution (#82) ; tests J1, J3 et J4 ; conditions transmises ; surface d'impact documentaire ; questions QM1 à QM8 au mainteneur | `macro` ; session principale |
| 04/10/2026 | Section `sec:finances_publiques` proposée (`4e158fb`), validée par `macro` avec reprises (`e4ba6c0`, `ca10fc8`, `2d017b4`) ; décision du mainteneur : assiette nette de la couverture ; revue finale de la branche (règle 10) ; **fiche « spécifiée »** | `docwriter` ; `macro` ; `monnaie` ; `jeu` ; session principale |
| 01/01/2027 | E9 à E11 amendées par M57 (#148, `91c70ed`) : annotations des § 9.1, 9.2 et 9.5, textes d'origine inchangés ; épargne de l'État, suites pour la branche 7 et #89 | `docwriter` ; à valider par `macro` et `monnaie` |
| 01/01/2027 | E8 : égalité au bit restreinte aux pas où elle doit tenir (#248, P750, critère CS-2) ; § 9.1 annoté | `docwriter` ; à valider par `macro` |
| 02/01/2027 | M53 codée (#338, `e25dd76`) : E3 reçoit le rappel de dette ; annotations du § 7 (fin) et du § 9.6 | `docwriter` ; `monnaie` (§ 9.6) ; validé par `macro` le même jour |

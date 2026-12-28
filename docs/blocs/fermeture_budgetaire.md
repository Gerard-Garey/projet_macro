---
bloc: Fermeture après un choc budgétaire permanent (fiche transverse T2 : blocs 5, 6 et 9, et 2 selon l'option)
module: aucun module nouveau ; selon la décision, src/nations/blocs/finances_publiques.py, menages.py, investissement.py, production.py
expert pilote: macro
experts consultés: monnaie (taux réel neutre, règle de taux, placement de la dette) ; jeu
statut: en instruction (critères du § 2 validés par le mainteneur le 28/12/2026, P683 ; liste fermée)
décision: —
issue: #317
---

# Fiche comparative — Fermeture après un choc budgétaire permanent

*Rédigée par `macro` (expert pilote), 28/12/2026, sur `main` = `b653f88` ; § 1 et § 2 révisés le même jour sur les avis de `monnaie` et de `jeu`. Aucune option n'a été mesurée : seul le statu quo l'a été. Sauf source citée, les chiffres sont des résultats du modèle, non des faits. **[R]** : chiffre d'une sonde hors dépôt, à remesurer par une commande du dépôt (P566).*

## 1. Question posée

### 1.1 Ce qui ne va pas, en clair

Un joueur baisse l'impôt ou dépense plus, **pour toujours**. À long terme, la production ne change pas : elle est fixée par le marché du travail. Quelqu'un d'autre doit donc dépenser moins. Dans le modèle, un seul mécanisme fait la place : le taux d'intérêt monte jusqu'à ce que les entreprises investissent moins. Quatre défauts en découlent.

1. **Le taux bouge trop, et parfois rien ne se stabilise.** Un point de PIB dépensé en plus finit par relever le taux réel (le taux moins l'inflation) d'environ 3,6 points. À 5 points de PIB, aucun taux ne suffit : l'économie ne se stabilise jamais.
2. **Pendant la partie, l'inflation reste loin de la cible.** Pour ce même point de PIB, elle est encore 1,2 point trop haute après cinq ans, et 0,8 point après dix ans.
3. **Le recul de l'investissement ne coûte rien.** Le capital ne sert pas à produire. Quand les entreprises investissent moins, elles versent plus de dividendes, et les ménages finissent par consommer **plus** : dès la première année après une baisse d'impôt, après plus de dix ans pour une dépense.
4. **Le budget écrase le taux directeur.** Pour annuler l'inflation d'une relance d'un point de PIB pendant un an, il faudrait relever le taux de cinq à six points pendant un an.

Statu quo : M33, couverture intégrale des intérêts (φ = 1), table T1, π\* = 2 %.

| Constat | Valeur | Définition, unité, fenêtre | Source |
|---|---|---|---|
| Taux réel neutre à l'arrivée | +3,59 points par an (dépense) ; +3,13 (barème) | Δr̂\* pour θ_G + 1 point de production potentielle ; pour τ_H − 1 point, soit 0,87 point de PIB ; arrivée = état stationnaire, sans date | `uv run python outils/plage_des_leviers.py`, tableau (c) |
| Qui fait la place, dépense +1 point | I −3,49 ; C +2,49 ; dette +16,0 | points de PIB à l'arrivée ; dette consolidée, points de PIB annuel | *idem* |
| Plage qui admet une arrivée | τ_H de 20,96 à 27,79 % (référence 25 %) ; dépense de × 0,895 à × 1,181 ; transferts jusqu'à 4,06 % | un levier seul, changé pour toujours ; % de l'assiette ; multiple de θ_G résolu ; % de la production potentielle | *idem*, tableau (a) |
| Taux directeur d'arrivée négatif | τ_H > 26,30 % ; dépense < × 0,952 | i_CB, par an | *idem*, tableau (b) |
| Écart d'inflation, relance d'un point de PIB | dépense : +1,42 ; +1,21 ; +0,84. Impôt : +0,83 ; +1,12 ; +0,90 | points de glissement sur 12 mois, écart au contrôle, tours 12, 60 et 120 | sonde de `jeu` **[R]**, recoupée avec CV-1 (`e8fedc1`) |
| *Idem*, volumes cumulés | dépense : y +0,20 %, C −0,24 %. Impôt : y +0,23 %, C +1,20 % | écart relatif des sommes, tours 1 à 120 | *idem* **[R]** |
| Un point de taux, puis un point de PIB de dépense, aux tours 1 à 12 | −0,280 ; +1,559 | écart maximal de glissement en points, tours 1 à 36 | *idem* et CV-20 **[R]** |

**Repère extérieur.** Le taux réel neutre bouge de 17 à 22 points de base par point de PIB de dette, contre 3 à 5 chez T. Laubach (FEDS 2003-12, texte lu ; version publiée en 2009, résumé lu), soit 3 à 7 fois plus. Les objets sont voisins, non identiques (spécification, `sec:finances_publiques-stationnaire`). La comparaison par point de déficit n'est pas retenue.

### 1.2 La question

Quelle fermeture retenir pour qu'un choix budgétaire durable ait une arrivée, une ampleur et un coût défendables, sans défaire ce qui marche au socle : comptes exacts, stabilité, arrivée unique ? Trois pistes (M40), seules ou combinées, sont comparées au maintien de M33.

| Piste | En clair | Défaut visé (hypothèse) | Décisions rouvertes |
|---|---|---|---|
| **Dette** | plus l'État doit, plus il prélève : l'impôt fait une partie de la place | 1, 2 | **M33** (règle sans cible de dette ; T_H = barème + couverture) |
| **Taux** | quand le taux réel monte, les ménages veulent plus de richesse et dépensent moins | 1, 2 et 4 | **M27** (d), canal du taux rentier seul, et ν_H constant ; **M34** pour ν_H. La condition C14 de `monnaie` n'est pas déclenchée : l'instruction s'appuie sur M40, et une adoption devrait ajouter ce motif à C14 |
| **Capital** | moins d'investissement, c'est moins de production plus tard | 3 | **M24** (technique, capacité sans plafond) ; **M28** (« aucun levier d'offre au socle », #37) ; M25 et M26 à vérifier (demande de travail, coût unitaire) |

M32 n'est pas rouverte : la règle de taux garde sa forme.

### 1.3 Ce que la fermeture produit et lit

- **Arrivée après un choc permanent** : r̂\* et i_CB (par an) ; dette consolidée D_c = B − M^G − E^CB (années de PIB) ; I, C et G (part du PIB, volume) ; production y (volume). Le niveau des prix n'en fait pas partie : son écart durable, Δr̂\*/a_I, est publié à part.
- **Chemin** vers cette arrivée, en tours.
- **Pourrait ajouter** : une part d'impôt assise sur la dette (ligne 7, phase 6, u.m. par pas) ; une richesse visée fonction du taux réel (années de revenu, phase 2) ; une productivité fonction du capital par travailleur (phase 4). Aucune ligne nouvelle de `tab:matrice-flux`.
- **Lit** à l'ouverture : D_c, V_H, K^vol, π\*, r̄, i_D, i_L ; leviers τ_H, θ_G, θ_Tr et φ.

### 1.4 Frontières

| Sujet | Chez `macro` | Consulté | Critères |
|---|---|---|---|
| Taux réel neutre, règle de taux, taux négatif | effet du budget sur r̂\* | `monnaie` | 1, 2, 4, 5, 8 |
| Dette publique | règle budgétaire, dynamique | `monnaie` (placement, titres négatifs, #148) | 1, 10 |
| Partie jouée | — | `jeu` | 1, 6, 7, 8, 10 |

### 1.5 Ce que la fiche ne tranche pas

- Force et vitesse de la règle de taux, a_π et a_I (#322) ; plancher du taux directeur (#223) ; inflation lue par ménages et entreprises (#263, la fiche garde π\*).
- Calibration restante, dont δ, κ, η_r et λ_ti (#318, #164) : la fiche travaille à la table T1.
- Arrêt à la sortie du domaine (#321), requis dans tous les cas ; borne de saisie du budget, à fixer avec les leviers du J4.
- Capital public, productivité endogène, mode planifié (#37, J7) ; stratégie dominante sur combinaisons (#89) et scénario du simulateur (#269), J4.

## 2. Critères d'évaluation, écrits avant l'instruction

**Statut** : proposés par `macro`, amendés sur les avis de `monnaie` et de `jeu` le 28/12/2026, **validés par le mainteneur le 28/12/2026, avant toute mesure des options (P683)**. La liste est fermée.

**Conventions communes**
- **Effort E**, en points de PIB : changement permanent et **net**, tous leviers additionnés, du solde primaire à production de référence, avant toute réaction. E > 0 est une relance. E = ΔG/PIB + ΔTr/PIB − Δτ_H × Y^HS/PIB. À π\* = 2 %, un point de barème vaut 0,868 point de PIB et 1 % de dépense 0,22.
- **Configuration** : table T1, n_a = 12, ν_G = 1,15, un seul levier changé, norme ϱ̄_L et i^ref tenus à l'état initial résolu. Arrivées et stabilité à π\* ∈ {0 ; 2 ; 10 %}, verdict exigé aux trois ; trajectoires à π\* = 2 %.
- **Coefficients nouveaux** : valeur centrale et grille fixées avant la mesure (§ 3.0). Le verdict se rend à la valeur centrale ; le reste de la grille est publié, sans changer le verdict, sauf au critère 5, qui vaut sur toute la grille.
- **« Tour n »** : lu au pas où la grandeur se forme (n − 1). Écarts au contrôle apparié. Le statu quo passe par la même commande.

| N° | Critère | Ce qui est attendu | Vérifié par | Qui | Quand |
|---|---|---|---|---|---|
| 1 | **Une arrivée existe dans la plage d'usage** (`macro` ; `jeu`, `monnaie`) — **exigence** (a), **mesure** (b) | (a) Pour chaque levier et tout E de −3 à +3 (transferts : 0 à +3), l'arrivée existe, est unique, est acceptée par le résolveur (B ≥ 0 compris) et par C51, et reste dans le domaine garanti de l'investissement, \|Δϱ_L\| ≤ 10 points. (b) Plage entière et motif de chaque borne ; plage où i_CB ≥ 0 ; valeurs à ±5 ; mention « dépend de #223 » si (a) n'est tenu qu'avec un taux négatif, « hors de l'expérience relevée » sous −0,75 %. Sur trajectoire (θ_G et τ_H, E = ±3 et ±5, 720 pas) : premier tour où i_CB < 0, où \|Δϱ_L\| > 10 points, où B < 0 | Formes fermées, bissection et grille ; trajectoires | `macro` ; `audit` (outil) | étapes 1 et 3 |
| 2 | **Le taux ne porte plus tout l'ajustement** (`macro` ; `monnaie`) — **mesure** (P684) | Δr̂\* à l'arrivée pour E = ±1, par θ_G et τ_H : rapport au statu quo ; signe contraire à celui de E signalé. Écart durable du niveau des prix, Δr̂\*/a_I. Points de base par point de dette consolidée : « même ordre que la source » jusqu'à 15 (3 × 5) | Formes fermées | `macro` ; `monnaie` | étape 1 |
| 3 | **L'arrivée ne dépend d'aucune vitesse ni de l'histoire** (`docs/exigences.md` § 2.7 ; `macro` ; `monnaie`) — **exigence** (a), (b) ; **mesure** (c) | (a) Chacune des huit vitesses (λ_v, λ_IN, λ_w, λ_N, λ_μ, λ_H, λ_ti, λ_e) et chacun des gains a_I, a_π, β et ψ_ξ, × 0,5 et × 2, laisse l'arrivée du § 1.3 identique à 1e−6 près en relatif. Exceptions déclarées : ζ et η_r, élasticités de niveau (P546) ; l'écart durable du niveau des prix, qui dépend de a_I (P427). (b) Rang plein du comptage équations / inconnues, aucun continuum. (c) Tout coefficient qui déplace l'arrivée est déclaré, avec sa source lue ou la mention P208, et l'effet de sa grille | Comptage à la main ; formes fermées | `macro` | étape 1 |
| 4 | **Le taux neutre ne dépend pas davantage de la cible d'inflation** (#80 ; `monnaie`) — **exigence** (a), **mesure** (b) | (a) Paramètres fixés (lecture (α)), π\* ∈ {0 ; 1 ; 2 ; 3 ; 4 ; 6 ; 10 %} : étendue de r̄ au plus celle du statu quo + 0,1 point. Une grandeur indexée sur π\* est une fonction déclarée de π\* seul, calculée aux leviers de référence, jamais relue après le choc ; une option qui tient ainsi le critère est dite « tenue par construction ». (b) Marche de 2 à 3 % ; C/PIB, I^vol/y, tu, V_H/(n_a YD^HS). Le critère 13 de la fiche 8 reste « non tenu » dans tous les cas | Formes fermées | `macro` ; `monnaie` | étape 1 |
| 5 | **Stabilité** (gabarit 3 ; `macro` ; `monnaie`) — **exigence** | (a) Rayon spectral < 1, hors racines déclarées, dans les deux régimes de l'emploi, sur la grille G en vigueur (critère S1 (J3) : huit vitesses et cinq gains) et sur la grille des coefficients nouveaux. (b) Arrivée rejointe par le moteur pour E = ±1 (θ_G, π\* = 2 %) à 1e−3 près en au plus 20 demi-vies (C36 (ii-b)). (c) Gain statique de la demande au taux réel strictement négatif, tous canaux réunis (C36 (i), C14). (d) Aucune instabilité connue réintroduite, sauf la voie de P606. Demi-vie et période publiées | Linéarisation du moteur ; trajectoires | `macro` ; `monnaie` | étapes 2 et 3 |
| 6 | **Chemin à l'échelle d'une partie** (gabarit 5 ; `macro`, `jeu`) — **exigence** (a), **mesure** (b) | Choc permanent E = +1 puis −1, par θ_G et par τ_H, règle de taux suivie. (a) Σy/Σy_contrôle − 1 aux tours 1 à 12 du signe de E ; écart maximal de production avant le tour 12 d'au moins 0,45 % (θ_G) et 0,1 % (τ_H) ; \|écart de glissement\| aux tours 60 et 120 au plus celui du statu quo + 0,1 point. (b) Inflation aux tours 60 et 120 : « résorbée » jusqu'à 0,2 point, « dans la bande » jusqu'à 1, « hors bande » au-delà. Aux tours 12, 60 et 120 : glissement, i_CB, r̂\*, y, C^vol, I^vol, K^vol, dette, impôt automatique (couverture et rappel, points de PIB et de barème) ; nombre de tours à i_CB < 0 ; maximum de r̂\* sur 720 pas. **Choix défait** (E = +1 par θ_G aux tours 1 à 36, puis retour) : écarts aux tours 60 et 120, creux de production | Scénarios appariés, socle complet | `macro` ; `jeu` | étape 3 ; J4 (#269) |
| 7 | **Aucune politique budgétaire gratuite** (`jeu` ; `macro` ; #37, #89) — **mesure** ; exigence proposée au J4 avec #89 | **Dans la partie**, E = ±1, θ_G et τ_H : y et C^vol cumulés des tours 1 à 120 (seuil 0,2 %) et moyenne de \|glissement − π\*\| aux tours 13 à 120 (seuil 0,2 point). « Arbitrage » : au moins une améliorée et une dégradée ; « gratuit » : au moins une améliorée, aucune dégradée ; « perdant » : l'inverse. **Après la partie**, relance, tour 600 et arrivée : « coût réel présent » si y ou C^vol est sous le contrôle d'au moins 0,2 %, « à peine visible » de 0,1 à 0,2 %, « gratuit » sinon. Dette et taux publiés à côté, sans compter comme coût | Scénarios du critère 6 ; formes fermées | `jeu` ; `macro` | étapes 1 et 3 |
| 8 | **Poids du taux face au budget** (#56, CV-20 ; `jeu` ; `monnaie`) — **mesure** ; exigence proposée au J4 | R = \|A\|/\|B\|. A : écart maximal de glissement, tours 1 à 36, d'un taux décidé un point au-dessus de sa prescription aux tours 1 à 12 (configuration (A), critère 15 de la fiche 8). B : même grandeur pour une dépense de E = +1 aux mêmes tours, mesurée, non extrapolée. Repère : **1/2 ≤ R ≤ 2**. R n'est lu que si P1 et P2 du critère 15 sont tenus, y compris pour une option sans couverture. A, B, P3 et le même rapport sur la production sont publiés, sans repère | Scénarios appariés | `macro` ; `monnaie` ; `jeu` | étape 3 ; J4 |
| 9 | **Comptes et coût de calcul** (gabarit 1 et 4) — **exigence** | Aucune ligne hors de `tab:matrice-flux` ; identités du noyau tenues sur 720 pas ; au plus 52/12 ms par pays-pas ; aucune résolution dans un pas | Grand livre des trajectoires ; décompte | `macro` ; `audit` | étape 3 |
| 10 | **Simplicité, lisibilité et coût de reprise** (gabarit 5 et 6 ; `macro` ; `jeu` ; `monnaie`) — **mesure** | Décompte : paramètres (dont sans source), états, équations, bornes, décisions rouvertes, critères du J3 et calages à rejuger ; état de référence sans choc inchangé ou non. Une phrase : ce que lit le joueur. **Options « Dette »** : réaction totale du solde primaire à la dette, couverture comprise ; régime obtenu si le joueur suspend le rappel ; saut d'impôt à la reprise et à un changement de cible | Tableau | `macro` ; `jeu` | étape 4 |

**Règles de verdict**
- Une option qui manque une exigence est publiée « non tenue » et n'est pas recommandée seule ; elle peut entrer dans une combinaison, jugée à son tour en entier.
- Le statu quo manque le critère 1. Il reste éligible : le garder, c'est accepter ce défaut par décision, avec des leviers bornés à la plage publiée et l'arrêt de #321.
- Une option classée « gratuit » au critère 7 n'est pas éliminée. Sa recommandation porte une réserve écrite, et la décision dit quel mécanisme ou quelle issue fournira le coût.
- Si aucune option ne tient toutes les exigences, aucun critère ne bouge : le tableau complet va au mainteneur.
- **Robustesse, sans élimination** : pour les options en lice à l'étape 4, critères 1 et 2 refaits avec ζ, δ, η_r, λ_ti et a_I × 0,5 et × 2 (#318, #322) ; un verdict qui bascule est publié « non robuste ».

**Chiffres connus avant la validation, qui ont pu influencer les seuils**

| Critère | Connu | Origine du seuil |
|---|---|---|
| 1 | Statu quo : tenu à E = ±1 ; à ±2, échec à π\* = 0 côté rigueur (B < 0) et à 10 % pour τ_H (Δr̂\* de 11,2 points) ; à ±3, échec aux trois cibles dans les deux sens (B < 0 à 0 et 2 %, C51 à 10 % ; relance à 2 % : 16,8 à 22,7 points) ; à +5, aucune racine **[R]**. Sur trajectoire, sortie du domaine aux tours 137 et 153 à ±3, 59 et 69 à ±5 **[R]** | ±3 : sur 17 pays de l'OCDE, 1978-2009, la plus forte rigueur cumulée sur cinq ans dépasse 2 points de PIB dans les 17, 3 points dans 12, 5 points dans 8 (P. Devries et al., FMI, WP/11/128, 2011, tableau A1, lu ; cumuls calculés pour cette fiche). 10 points : domaine garanti déjà déclaré (CV-17) |
| 2 | Statu quo : +3,6 (θ_G) et +3,7 (τ_H) points à E = +1. « Dette » sur l'assiette C-Y, ancienne calibration : +64, +49 et +35 points de base à φ_b = 0,05, 0,1 et 0,2, contre +97 (fiche 9, § 3.D). Estimation à la main à la table T1 : § 3.0 | « La moitié » n'a pas de source. 15 points de base : haut de Laubach, × 1,5 pour l'économie fermée (son éviction de 0,6, p. 12), × 2 de tolérance |
| 4 | Statu quo : étendue 0,379 point ; 2 à 3 % : −0,068. « Dette », même maquette C-Y : r̄ de −0,24 à −0,66 % à π\* = 3 % ; C-Y dépend déjà seule bien plus de la cible que l'assiette en vigueur | cran d'affichage, seuil du critère 13 de la fiche 8 |
| 5 | Rappel de dette sans couverture, anciennes maquettes : instable à 10 % pour φ_b = 0,1 (fiche 9, § 3.D) ; stable sans arrivée dans deux cas sur quatre (fiche 6, § 6.6) | S1 (J3), C36, C14, inchangés |
| 6 | § 1.1 ; production au tour 12 : 1,44 % (θ_G) et 1,01 % (τ_H) **[R]** | seuils (d1) et (d2) de la fiche 9, ramenés à E = 1 ; deux crans ; bande ±1 point de la liste O1 du 16/09/2026 |
| 7 | Statu quo, relance : arbitrage pour la dépense comme pour l'impôt, l'inflation étant le seul coût de la baisse d'impôt **[R]** | deux crans d'affichage (fiche 9, critère 17 (h)) |
| 8 | Statu quo : R = 0,18 sur le glissement, 0,20 sur la production **[R]** | choix de conception de `jeu` (CV-20), sans source |

**Ordre d'écriture.** `macro` a écrit ses seuils en connaissant les arrivées du statu quo et les chiffres publiés de la revue de version. `jeu` a écrit avant sa sonde la plage ±3, les seuils de 0,2 et 1 point, de 0,2 % et de 0,45 %, la bande de R et le principe du critère 7 ; **après** elle, la lecture en cumul des tours 1 à 120, l'ajout de τ_H au critère 6 et le maximum de r̂\*. `macro` a changé le critère 2 d'exigence en mesure **après** l'estimation à la main du § 3.0, qui place « Dette » tout près de la moitié.

### Amendements adoptés avant l'instruction

Tous du 28/12/2026. M : `monnaie` ; J : `jeu`.

| Critère | Amendements |
|---|---|
| Conventions | M2 (coefficients fixés d'abord) ; J2 (effort net) |
| 1 | M11 ; J1 |
| 2 | M3, M4 (points de base par dette), M10 ; passage en mesure (`macro`) |
| 3 | M1 |
| 4 | M5 |
| 5 | M6, étendu à toute la grille G ; M7 |
| 6 | M9 ; J3, J4, J5, J6, J7 |
| 7 | J8 et J10, réunis |
| 8 | M8 ; J9 |
| 10 | M12 ; ajouts de `jeu` sur la suspension du rappel |
| Verdict | règle « gratuit » de `jeu` |
| § 1 | M14, M15 ; réécriture du § 1.1 par `jeu` ; M13 au tableau des chiffres connus |

## 3. Options

### 3.0 Liste, coefficients et plan de mesure

**Options instruites**

| Option | Contenu |
|---|---|
| **Statu quo** | M33, leviers bornés à la plage publiée, arrêt de #321 |
| **A. v1.5** | Dépense réglée sur la dette (`eq:fiscrule`, l. 1516), consommation d'Euler (`eq:cH`), Cobb-Douglas (`eq:prod`, l. 503). Par renvoi aux fiches 2, 5, 6 et 9, sans remesure |
| **B. v2.0** | Impôt réglé sur le déficit et la dette (`policies.py:73-96`), Cobb-Douglas (`model.py:637`). Par renvoi, sans remesure |
| **Dette-1** | Rappel φ_b·(D_c − b̄), b̄ constant, couverture gardée (option D de la fiche 9) |
| **Dette-2** | *Idem*, b̄(π\*) fonction déclarée de la cible, aux leviers de référence |
| **Dette-3** | Rappel à la place de la couverture (φ = 0) |
| **Taux** | Richesse visée ν_H·exp[ε(ϱ_D − ϱ̄_D)], où ϱ_D = (1 + i_D)/(1 + π\*) − 1 est lu à l'ouverture, avant impôt, sa norme étant tenue à l'état initial |
| **Capital** | Production potentielle fonction du capital par travailleur, élasticité α, rendements constants, normée à l'état de référence |
| **Combinaisons** | Dette + Taux ; Dette + Capital ; Taux + Capital ; les trois. Les trois formes de « Dette » y sont essayées selon la règle du § 3.0.3, fixée avant toute mesure |

**Écartées par argument** : action intégrale sur la dette (explosive, fiche 6, § 6.6) ; budget réglé sur le taux neutre (option F de la fiche 9, diverge sous taux tenu) ; plafond de capacité (instabilité 15) ; effet du taux sur le seul plan de consommation (l'arrivée dépendrait de λ_H) ; recalage de ζ seul (sous φ = 1, il change le taux d'arrivée, non le partage).

**Coefficients**

| Coefficient | Valeur centrale ; grille | Source | Ce qui manque |
|---|---|---|---|
| φ_b, point de solde primaire annuel par point de dette | **0,05** ; {0,025 ; 0,05 ; 0,10} | C. Checherita-Westphal et V. Žďárek, BCE, Working Paper 2036, 2017, lu : 0,03 à 0,05 (zone euro) ; 0,01 à 0,10 (revue) ; 0,054 pour Bohn (1998), rapporté | La source mesure la réaction **totale**. Elle cale Dette-3. Sous Dette-1 et Dette-2, la couverture réagit déjà : solde primaire +0,108 point par point de dette au statu quo (E = +1, π\* = 2 %) **[R]**. La valeur y est un choix de conception, et la réaction totale est publiée |
| ε, par unité de taux réel annuel | **2,5** ; {1,25 ; 2,5 ; 5}, proposée | D. Elmendorf, FEDS 1996-27, lu, tableau 8 : +0,01 à +0,02 de taux d'épargne par point de taux, à court terme, élasticité de substitution de 0,33. À l'impact, le modèle donne λ_H ν_H ε = 0,44 ε, d'où ε ≈ 2,3 à 4,5 | Une source sur l'effet **durable**. L'auteur écarte le long terme et juge toute estimation précise impossible. Lue comme un effet durable, la même table donnerait 14 à 20 et plus. Niveau **contesté** |
| α, sans dimension | **0,33** ; {0,20 ; 0,33 ; 0,40}, proposée | Laubach (2003), p. 11-12 : part du capital 0,33 ; part salariale de 62,4 % en zone euro (fiche T1, #92), soit 0,38 au plus | Une source sur l'élasticité de la production, distincte d'une part de revenu qui contient les marges ; la cohérence avec ζ = 8 (élasticité de substitution de 0,64, et non 1) |

**Estimation à la main pour « Dette », couverture gardée** (premier ordre, **non mesurée**). Le rappel réduit l'effort à E/(1 + φ_b·ΔD), ΔD étant la dette d'arrivée par point d'effort au statu quo (16 points à 2 %) ; l'ampleur suit la forme fermée du statu quo, pour θ_G. À φ_b = 0,05, Δr̂\* vaudrait environ 0,48, 0,52 et 0,61 fois le statu quo pour E = +1 à π\* = 0, 2 et 10 %, et 0,54, 0,58 et 0,67 fois pour E = −1. À E = −3 et π\* = 0, la dette brute passerait sous zéro.

**Plan de mesure**

| Étape | Contenu | Critères |
|---|---|---|
| 0 | Équations, comptage, coefficients arrêtés | 3 (b), 10 |
| 1 | Arrivées en forme fermée : trois cibles, trois leviers, E ∈ {±1 ; ±2 ; ±3 ; ±5} ; profil de r̄ sur sept cibles | 1 (a), 2, 3, 4, 7 |
| 2 | Rayons spectraux et gain statique | 5 (a), (c) |
| 3 | Trajectoires du socle complet : 120 et 720 pas, puis 20 demi-vies | 1 (b), 5 (b), 6, 7, 8, 9 |
| 4 | Combinaisons, robustesse, décompte | tous |

Les variantes sont composées en mémoire, hors de `src/`, comme dans `outils/trajectoires_apres_choc.py` ; le statu quo doit retrouver les valeurs publiées, sinon arrêt. Une option qui manque le critère 1 à l'étape 1 ne passe aux étapes 2 et 3 que dans une combinaison. Toute la grille est publiée.

**Sources non accessibles, à lire** : H. Bohn (1998), *QJE* 113(3) ; Ł. Rachel et L. Summers (2019), *Brookings Papers on Economic Activity*, pour un repère en économie fermée.

*Étape 0 : § 3.0.1 à 3.0.4 rédigés par `macro` le 28/12/2026, après la validation des critères (P683) et **avant toute évaluation d'une option** ; algèbre et valeurs du statu quo seulement.*

### 3.0.1 Équations des options

#### 3.0.1.0 Notations communes

- u = e^{−ζ Δϱ}, avec Δϱ = ϱ_L − ϱ̄_L = r̂\* − r̄ à π\* donné. Au statu quo, u est le rapport du capital d'arrivée au capital de référence.
- p·y^pot : production potentielle du pas en u.m. ; D_c = B − M^G − E^CB, dette consolidée d'ouverture ; n = n_a = 12.
- A′, c′, X0 : grandeurs `A0p`, `cp` et `X0` du résolveur (`stationnaire.py:455-459`), soit le revenu hors richesse, le rendement marginal de la richesse net de l'érosion et de la couverture, et D_c − V_H.
- **Relation commune à l'arrivée**, tirée de H3 et de H4 : C = V_H·[1/(ν_H n) + π\*^pas − γ̄]. Elle vaut pour toutes les options, avec la valeur de ν_H à l'arrivée.
- **Fermeture commune** : θ_G·p·y^pot = p·v − I − C. C'est l'équation scalaire en r̂\*.

#### 3.0.1.1 « Dette » (blocs 9, phases 2 et 6)

**Au pas.**
- D̄_t = b̄ · n · P_{t−1}(1 + π\*^pas) · y^pot_t (phase 2, mêmes lectures que E1 et E6).
- **T^rap_t = (φ_b/n)·(D_c,t − D̄_t)**, de signe quelconque (phase 2, lectures d'ouverture).
- E3 devient T_H,t = τ_H Γ^e Y^HS_{t−1} + T^cou_t + T^rap_t (ligne 7, phase 6).
- E12 est **inchangée** : l'assiette Y^HS n'est pas diminuée du rappel (point F1).
- Aucune ligne, aucune variable d'état, aucune phase nouvelle.

| Forme | φ | b̄ |
|---|---|---|
| Dette-1 | 1 | constante, valeur de l'état initial résolu |
| Dette-2 | 1 | b̄(π\*), valeur de l'état résolu à la cible π\* (point F2) |
| Dette-3 | 0 | b̄(π\*), comme Dette-2 (point F3) |

**Unité de φ_b.** T^rap/PIB = φ_b (D_c/(n·PIB) − b̄), à la conversion PIB / p·y^pot près (1,0006 à π\* = 2 %) : point de solde primaire annuel par point de dette, unité de la source. φ_b est un taux de flux par an, converti linéairement.

**Arrivée.** Avec YD − π\*^pas V_H = (1 − τ_H) Y^HS + Tr − T^rap :

V_H = ν_H n [(1 − τ_H) A′ + Tr − (φ_b/n)(X0 − D̄)] / [1 − ν_H n (1 − τ_H) c′ + ν_H φ_b].

- À φ_b = 0, c'est la forme du résolveur.
- **Sous φ = 1** (Dette-1, Dette-2), A′ et X0 sont affines en u, c′ et le dénominateur constants. θ_G = α′ + β′u reste donc linéaire : une arrivée et une seule si (θ_G − α′)/β′ > 0, aucune sinon.
- **Sous φ = 0** (Dette-3), i_CB entre dans c′ : la fermeture n'est plus linéaire, plusieurs racines sont possibles. Il faut un balayage.

**Équivalence exacte, utile au code.** À l'arrivée, T^rap/Y^HS est constant. L'arrivée de « Dette » au barème τ_H est donc celle du statu quo au barème **τ′ = τ_H + T^rap/Y^HS**, au même r̂\*.

**Conséquence.** À une cible donnée, Dette-1 et Dette-2 ont la **même** arrivée après un choc budgétaire (critères 1, 2, 3 et 7). Elles ne diffèrent qu'au critère 4.

#### 3.0.1.2 « Taux » (bloc 5, phase 2)

**Au pas.**
- ϱ_D,t = (1 + i_D,t)/(1 + π\*_t) − 1, lu à l'ouverture, avant impôt. Forme de S1.
- **ν_t = ν_H · exp[ε (ϱ_D,t − ϱ̄_D)]**, et H3 lit ν_t au lieu de ν_H. H4, H5 et H7 sont inchangées.
- ϱ̄_D : norme de l'état initial résolu, constante tenue avec l'état, comme ϱ̄_L. C'est une variable recopiée de plus. Au critère 4, elle garde sa valeur de π\* = 2 %.
- Domaine : ν_t λ_H < 1 à chaque pas, condition déjà exigée de la table (`etat_stationnaire.py:384`) ; au-delà, refus typé, jamais un écrêtage. Il est atteint à Δϱ = 65,7, 32,8 et 16,4 points pour ε = 1,25, 2,5 et 5. Une racine hors de ce domaine n'est pas une arrivée : elle est publiée avec ce motif.
- **Constat du lot 1** : ce domaine dépend de λ_H. À λ_H × 2, l'arrivée disparaît dès Δϱ = 5,1 points au centre (10,2 et 2,6 points pour ε = 1,25 et 5). Le critère 3 (a) est donc manqué par toute configuration avec « Taux », à la lettre du critère ; l'autre lecture (condition de table à part, « hors domaine, sans objet ») donnerait « tenue », et P262 interdit de l'adopter après l'essai.
- **Marche de cible** : ϱ_D lit π\* à l'ouverture, alors que i_D ne suit qu'au tour suivant. Une baisse de cible d'un point relève donc ϱ_D d'un coup et réduit le plan de consommation d'environ 0,44·ε % du revenu de Haig-Simons, soit 1,1 % à ε = 2,5 (calcul à la main). Saut déclaré, de même origine que celui de S1.

**Arrivée.** ν = ν_H e^{ε(ϱ_D − ϱ̄_D)}, soit ν_H u^{−ε/ζ} à cible inchangée ; puis la forme du résolveur à ν. C'est **celle du statu quo au paramètre ν′ = ν**. La fermeture n'est pas linéaire en u : balayage.

#### 3.0.1.3 « Capital » (bloc 2, phases 2, 4 et 5 ; bloc 9, phase 2)

**Au pas.** Tout est connu à l'ouverture.
- x_t = K^vol_t · t̄u / [n κ · pr_t (1 − U^eq) N^pa_t] : capital par travailleur potentiel, rapporté à sa valeur de référence. pr_t reste la tendance exogène (N9 inchangée).
- **pr^eff_t = pr_t · x_t^α**. Rendements constants : α sur le capital, 1 − α sur le travail potentiel.
- pr^eff remplace pr dans N4 (demande de travail), N5 (production), N8 (coût unitaire) et dans y^pot (E1, E6, b̄).
- **T3** (point F8) : ln W_t = ln W_{t−1} + ln(pr^eff_t/pr^eff_{t−1}) + ln(1 + π^e_t)/n + (λ_w/n)[ln(ω\*/ω_{t−1}) − β(U_{t−1} − U^eq)]. pr^eff_{t−1} = W_{t−1}·e^{μ̃_{t−1}}/P_{t−1} se lit à l'ouverture, par P3 et N8 : aucun état de plus. À x constant, c'est la forme en vigueur.
- T2 reste lue sur μ̃_{t−1} : e^{−μ̃} vaut W/(P·pr^eff). N9, N10, N11, S1 à S7, T1 et T4 à T6 ne changent pas de forme.

**Normalisation.** À l'état initial résolu, K^vol = n κ y/t̄u et y = pr(1 − U^eq)N^pa, donc x = 1 exactement, à toute cible. L'état de référence sans choc et le test zéro sont inchangés. α n'est pas un paramètre de niveau.

**Arrivée.** Avec tu = t̄u/u (S2) et y = pr·x^α·N : **x = u^{1/(1−α)}** et **y/y_réf = u^{α/(1−α)}**. C'est l'arrivée du statu quo à la normalisation pr′ = pr·x^α.

**Effets sur les autres blocs**

| Grandeur | Pendant la transition | À l'arrivée |
|---|---|---|
| Emploi | N\* = y\*/pr^eff : moins de capital demande plus de travail pour la même production | U = U^eq, inchangé |
| Salaire | T3 suit la productivité effective : le salaire ralentit avec elle (point F8) | W croît de g_pr et de π\* ; salaire réel plus bas que le contrôle dans le rapport x^α |
| Coût unitaire | aucune poussée directe : W et pr^eff varient ensemble ; poussée par l'emploi seulement (N\* monte, U baisse) | UC = p/(1 + μ̄), inchangé en part |
| Prix | poussée par l'emploi seulement, formule de prix inchangée | glissement = π\* |

- **M25** : rouverte si « Capital » est retenue, T3 lisant la productivité effective ; le bloc lit aussi une demande de travail nouvelle.
- **M26** : la règle de prix et « UC écrit par le bloc 2 » sont conservés. Seul le contenu de UC change, par M24.
- **M24 et M28** sont rouvertes : la technique, et « aucun levier d'offre ».

**Résultat établi par l'algèbre, sans mesure.** À rendements constants, toutes les grandeurs réelles et nominales sont proportionnelles à y, et les leviers sont des parts de p·y^pot. **« Capital » laisse donc inchangés r̂\*, les parts du PIB et la plage.** Pour les critères 1 à 4, « Capital » seul a le verdict du statu quo, et « X + Capital » celui de X. **« Capital » seul manque donc le critère 1.** Son apport est au critère 7, et aux critères 5, 6 et 8 en trajectoire.

#### 3.0.1.4 Combinaisons

Les pièces se composent sans terme croisé : T^rap dans E3, ν_t dans H3, pr^eff dans N4, N5, N8 et y^pot. À l'arrivée :
1. ν = ν_H e^{ε(ϱ_D − ϱ̄_D)} ;
2. V_H par la forme du § 3.0.1.1 à ce ν ;
3. T^rap, puis τ′ ;
4. y et pr′ par u ;
5. fermeture en r̂\*.

Sous « Dette-1/2 » seule ou avec « Capital », la fermeture reste linéaire en u ; dès que « Taux » ou Dette-3 entre, elle ne l'est plus.

#### 3.0.1.5 Comptage et rang (critère 3 (b))

Inconnues d'arrivée, l'offre étant donnée par U = U^eq :

| Inconnue | Équation | Options |
|---|---|---|
| r̂\* | fermeture du marché des biens | toutes |
| i_CB, i_L, i_D, ϱ_L (Δϱ) | BC1, B1, B2, S1 | toutes |
| K^vol, I | S2 avec N11, N10 | toutes |
| L, D_F, E^Bk, Div_F, Div_Bk | F1, F2, B6, F3, B5 | toutes |
| V_H | H3 et H4 | toutes |
| D_c | identité de la dette (C42) | toutes |
| T^cou, T_H, Y^HS, C | E4, E3, E12, H4 | toutes |
| M^G, B | E8, D_c + M^G | toutes |
| **T^rap** | rappel | + Dette |
| **ν** | H3 modifiée | + Taux |
| **x (pr^eff)** | définition avec S2 | + Capital |

- **Autant d'équations que d'inconnues** : chaque piste ajoute une inconnue et une équation. b̄, ϱ̄_D et la normalisation de x sont des données de l'état initial, non des inconnues. L'identité de Domar reste redondante.
- **Rang.** À r̂\* donné, le système est triangulaire : il est de rang plein si D1′ = 1 − ν_H n(1 − τ_H)c′ + ν_H φ_b ≠ 0, D2 ≠ 0 et 1 − α ≠ 0. Le rang complet demande en plus dθ_G/dr̂\* ≠ 0 au point trouvé. Sous Dette-1/2, dθ_G/du = β′ < 0, comme au statu quo (test existant de `plage_des_leviers.py`) : le rappel rend β′ plus négatif.
- **Aucun continuum** : aucune option n'ajoute d'action intégrale. T^rap est proportionnel, ν_t et x_t sont des fonctions de l'état.
- Il reste à **constater** D1′ > 0, D2 > 0 et le signe de dθ_G/dr̂\* à chaque point (lot 1).

#### 3.0.1.6 Origine de chaque forme

| Forme | Origine |
|---|---|
| Rappel linéaire et symétrique de l'impôt sur la dette | Bohn (1998), *QJE* 113(3), forme du surplus primaire, rapportée par Checherita-Westphal et Žďárek (BCE, WP 2036, 2017, lu) ; texte de Bohn non lu |
| Dette rapportée au potentiel et non au PIB constaté | P208 : même lecture que E1 et E6, connue en phase 2 |
| Assiette Y^HS non diminuée du rappel | P208 : une surtaxe n'est pas la reprise d'un revenu |
| b̄(π\*) | P208 : par analogie avec i^ref(π\*) (condition C45) |
| ν(ϱ_D), exponentielle | P208 : fiche 5, § 6, Q3 ; même forme que S2. Signe positif de l'épargne au taux : Elmendorf (FEDS 1996-27, lu), « probably positive » |
| Taux des dépôts, Fisher sur la cible | avis de `monnaie` du 28/12/2026 ; cohérence avec S1 et M27 |
| Productivité fonction du capital par travailleur | Cobb-Douglas de la v1.5 (`eq:prod`) et du v2.0 (`model.py:637`) ; rapport au travail **potentiel** : P208, pour garder pr^eff prédéterminée et N4 linéaire |
| T3 sur la productivité effective | avis de monnaie du 28/12/2026, suivi par macro ; cohérence avec T2 et F4. Source rapportée par monnaie, non relue par macro : BCE, Occasional Paper 232, 2019, p. 44 et 49 |

### 3.0.2 Coefficients arrêtés

**Aucun ne bouge par rapport à la fiche § 3.0.** Ils sont désormais définitifs.

| Coefficient | Centre | Grille | Statut |
|---|---|---|---|
| φ_b, par an | **0,05** | {0,025 ; 0,05 ; 0,10} | source lue pour Dette-3 ; choix de conception (P208) pour Dette-1 et Dette-2, où la couverture réagit déjà |
| ε, par unité de taux réel annuel | **2,5** | {1,25 ; 2,5 ; 5} | source lue, correspondance contestée (F7) |
| α, sans dimension | **0,33** | {0,20 ; 0,33 ; 0,40} | source lue, part de revenu et non élasticité |
| b̄ (Dette-1), années de production potentielle | **0,35369638** | aucune | état initial résolu, π\* = 2 % |
| b̄(π\*) (Dette-2, Dette-3) | valeur de l'état résolu à r̄ = 1 %, τ_H = 25 %, θ_Tr = 0 | aucune | fonction déclarée de π\* seul |

- **b̄(π\*)** aux sept cibles du critère 4 (0 ; 1 ; 2 ; 3 ; 4 ; 6 ; 10 %) : 0,20426249 ; 0,28858504 ; 0,35369638 ; 0,40552561 ; 0,44779565 ; 0,51270940 ; 0,59712175 année de production potentielle. Statu quo, à retrouver par l'outil. En années de PIB à 2 % : 0,3535, valeur publiée.
- **Dette-1 aux critères 1, 2, 3 et 7** : b̄ est la valeur de l'état initial résolu **à la cible examinée**, puisque la cible n'y change pas. Au critère 4 seulement, b̄ garde sa valeur de 2 %.
- **Grille** : un coefficient à la fois, les autres au centre. Dans les combinaisons, de même. Le verdict se rend au centre ; le critère 5 porte sur toute la grille.
- Ces coefficients ne dépendent d'aucune mesure d'option : ils viennent des sources et du statu quo.

### 3.0.3 Règle de choix de la forme « Dette » dans les combinaisons

Elle précise la phrase de la fiche § 3.0 (« la meilleure des trois formes au sens des exigences ») sans toucher aux critères (P683). « Famille » : Dette, Dette + Taux, Dette + Capital, Dette + Taux + Capital.

1. **Étape 1 : aucun choix.** Les trois formes sont calculées dans les quatre familles. Avec le statu quo, « Taux », « Capital » et « Taux + Capital », cela fait 16 configurations.
2. **Tri après l'étape 1.** Une forme reste en lice dans sa famille si elle tient les exigences 1 (a), 3 (a), 3 (b) et 4 (a) au centre.
3. **Étape 2 : aucun choix non plus.** Les formes en lice passent toutes les exigences 5 (a) et 5 (c). Celles qui les manquent sortent.
4. **Étape 3 : une forme à la fois par famille**, dans un ordre fixé par les seuls résultats de l'étape 1 :
   - d'abord la forme au plus petit rapport de |Δr̂\*| au statu quo, pris dans son **pire** cas (E = ±1, θ_G et τ_H, trois cibles) ;
   - si deux rapports diffèrent de moins de 0,05, la plus simple d'abord : Dette-3 (elle retire une règle), puis Dette-1, puis Dette-2.
5. **Repli.** Si la forme essayée manque 5 (b), 6 (a) ou 9, la suivante est essayée. La première qui tient tout représente la famille. Une forme en lice que le repli n'a pas atteinte est publiée « non essayée à l'étape 3 ». Si aucune ne tient, la famille est « non tenue », et chaque forme est publiée avec l'exigence manquée. Dans une famille avec « Capital », la représentante est choisie sous la forme de verdict de F8, puis mesurée sous l'autre.
6. **Si aucune configuration ne passe l'étape 1 ou l'étape 2**, l'étape 3 est faite en simple mesure sur une forme par famille : celle qui tient le plus d'exigences, puis l'ordre du point 4. Le mainteneur reçoit ainsi un tableau complet (règle de verdict de la fiche).

**Pourquoi cet ordre est neutre** : il se lit avant toute trajectoire, il ne peut éliminer personne (le repli garantit l'essai), et il utilise un critère de mesure pour ranger, non pour juger.

**Volume de mesure**

| Étape | Sans la règle (une forme choisie) | Avec la règle |
|---|---|---|
| 1 | 10 configurations | 16, soit 6 de plus ; formes fermées, quelques secondes ; aucun code de plus |
| 2 | 7 au plus | 15 au plus ; un calcul par branche, régime et cible |
| 3 | 7 familles et le statu quo | les mêmes 8 ; jusqu'à 8 essais de plus si le repli joue partout |

Lecture secondaire de F8 : au plus 7 configurations de plus à l'étape 2 et 3 à l'étape 3, « Capital » seul manquant déjà le critère 1.

Une configuration de l'étape 3 demande environ 20 000 pas (seize trajectoires, dont deux arrivées à 20 demi-vies), soit de l'ordre d'une minute, d'après les 0,1 s pour 36 pas de #56 (ordre de grandeur, non mesuré ici).

### 3.0.4 Points où deux formes sont défendables

| N° | Choix | Forme retenue pour le verdict | Autre forme | Verdict qui peut changer | Traitement |
|---|---|---|---|---|---|
| **F1** | Le rappel diminue-t-il l'assiette de l'impôt ? | Non : la réaction du solde vaut φ_b, unité de la source | Oui, comme la couverture : la réaction vaut φ_b(1 − τ_H), soit 0,0375 au lieu de 0,05 | 1 pour « Dette » | Autre forme publiée en lecture secondaire. Elle équivaut à un φ_b intérieur à la grille |
| **F2** | Que vaut b̄(π\*) pour Dette-2 ? | (A) Dette de l'état **résolu** à cette cible, r̄ = 1 %, θ_G résolue | (B) Dette d'arrivée du statu quo à dépense **tenue**. Le rappel y serait nul : étendue du statu quo par construction, critère 4 tenu sans rien apporter | 4 | (A) : une forme fermée, aucune racine à chercher dans le pas. (B) est connue sans calcul |
| **F3** | b̄ de Dette-3 : fonction de π\* ou constante ? | Fonction, comme Dette-2 | Constante, comme Dette-1 | 4 | Les deux publiées ; verdict sur la première |
| **F4** | Dépense, transferts et b̄ indexés sur le potentiel **effectif** ou **tendanciel** ? (« Capital ») | Effectif : ce que l'économie peut produire ; parts inchangées | Tendanciel : la dépense pèse plus quand le capital recule. Prévision d'avant mesure (« le taux bouge davantage ») démentie au lot 1 : une relance fait baisser le taux neutre (−1,89 point à E = +1, π\* = 2 %), l'offre reculant plus vite que la demande | 1, 2, 4 pour toute combinaison avec « Capital » ; « Capital » seul manque le critère 1 dans les deux cas | Verdict sur l'effectif ; tendanciel en lecture secondaire |
| **F5** | « Arrivée unique » sur quel domaine ? (« Taux », Dette-3) | Une seule racine dans ]−5 % ; 100 %], règle en vigueur (`racine_unique`) | Une seule racine dans le domaine garanti, \|Δϱ_L\| ≤ 10 points | 1 et 3 (b), surtout Dette-3, où deux racines sont connues sans rappel (#88, calibration antérieure à T1) | Toutes les racines publiées ; mention si le verdict diffère |
| **F6** | Rappel symétrique ? | Oui : l'impôt baisse si la dette passe sous b̄ | Seulement au-dessus de b̄ : côté rigueur, le statu quo est inchangé | 1 côté rigueur | Symétrique, forme de la source. L'autre se déduit des deux lectures publiées |
| **F7** | Lecture d'Elmendorf pour ε | Effet de court terme : 2,5 | Effet durable : 14 et plus | 1 et 2 pour « Taux ». **C'est l'incertitude la plus lourde de cette option** | Coefficient arrêté à 2,5. **Aucune valeur de 14 n'est mesurée pour le verdict** ; à signaler si « Taux » échoue |
| **F8** | T3 suit-il la productivité tendancielle ou effective ? (« Capital ») | Effective : même productivité que T2, N8 et F4 ; aucun état de plus ; aucune poussée directe des coûts, poussée par l'emploi seulement ; M25 rouverte si « Capital » est retenue | Tendancielle : M25 non rouverte ; un recul du capital pousse le coût unitaire, puis les prix | 5 (a), 5 (b), 6 (a) et 8 ; **aucun au lot 1** | Verdict sur l'effective ; tendancielle en lecture secondaire **obligatoire** sur ces critères, avec la mention « dépend de F8 » si un verdict diffère. Choix fait avant mesure, mais en connaissant l'estimation à la main de monnaie : la forme tendancielle pourrait faire manquer 6 (a) |
| **F9** | Cobb-Douglas ou élasticité de substitution de 0,64, cohérente avec ζ = 8 ? | Cobb-Douglas, α constant | CES : l'élasticité change avec le capital | aucun sur les exigences ; ampleur au critère 7 | Déclaré, non mesuré |

F1 à F6 et F8 n'attendent pas de décision du mainteneur pour la mesure : la forme retenue donne le verdict, l'autre est publiée à côté. F8 est tranchée par accord de macro et de monnaie (28/12/2026) ; retenir « Capital » demanderait une décision citant M25.

### 3.A à 3.K

Non instruit.

## 4. Tableau comparatif

Non instruit.

## 5. Avis de l'expert pilote

Non instruit.

## 6. Avis de l'expert consulté

Non instruit sur les options. Avis de `monnaie` sur les critères : intégré au § 2.

## 7. Avis de `jeu`

Non instruit sur les options. Avis de `jeu` sur les critères : intégré aux § 1.1 et § 2. Conditions déjà posées pour un rappel de dette : ligne d'impôt propre, barème inchangé ; montant du tour suivant annoncé ; b̄ et φ_b affichés ; suspension par un levier à deux valeurs, jamais un curseur.

## 8. Décision du mainteneur

Non instruit.

## 9. Conséquences de la décision

Non instruit.

## 10. Historique de la fiche

| Date | Événement | Auteur |
|---|---|---|
| 28/12/2026 | Ouverture (#317 ; M40, P682). § 1 et § 2 proposés | `macro` |
| 28/12/2026 | Avis sur les critères : quinze amendements de `monnaie`, dix de `jeu` ; § 1, § 2 et § 3.0 révisés | `monnaie` ; `jeu` ; `macro` |
| 28/12/2026 | Dix critères validés avant toute mesure des options, liste fermée (P683) | mainteneur |
| 28/12/2026 | Critère 2 maintenu en mesure, sans barre éliminatoire à la moitié (P684) | mainteneur |
| 28/12/2026 | Étape 0 : équations, coefficients définitifs, règle de choix de la forme « Dette », points F1 à F9 (§ 3.0.1 à 3.0.4), avant toute mesure | `macro` |
| 28/12/2026 | F8 tranché avant mesure (productivité effective), domaine de « Taux » et règle du § 3.0.3 précisés | `monnaie` ; `macro` |
| 28/12/2026 | Lot 1, étape 1 mesurée (`uv run python outils/fermeture_budgetaire.py`) : aucune des 16 configurations ne tient toutes les exigences ; § 3.A à § 5 à rédiger après le lot 2 | `coder` ; `audit` ; `macro` |

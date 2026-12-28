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
| **Combinaisons** | Dette + Taux ; Dette + Capital ; Taux + Capital ; les trois. « Dette » y est la meilleure des trois formes au sens des exigences, à la valeur centrale |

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

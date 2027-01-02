---
bloc: Fermeture après un choc budgétaire permanent (fiche transverse T2 : blocs 5, 6 et 9, et 2 selon l'option)
module: aucun module nouveau ; selon la décision, src/nations/blocs/finances_publiques.py, menages.py, investissement.py, production.py
expert pilote: macro
experts consultés: monnaie (taux réel neutre, règle de taux, placement de la dette) ; jeu
statut: décidée (M53, 29/12/2026 ; critères du § 2 validés par le mainteneur le 28/12/2026, P683, liste fermée) ; **implémentée** (`e25dd76`, 01/01/2027 ; #338), critères du § 11, verdicts au § 11.7
décision: M53 (29/12/2026), par dérogation à la règle de verdict du § 2 ; suites P688, P689 ; critère 6 (a) du § 11, seconde dérogation P783 (02/01/2027)
issue: #317
---

# Fiche comparative — Fermeture après un choc budgétaire permanent

*Rédigée par `macro` (expert pilote), 28/12/2026, sur `main` = `b653f88` ; § 1 et § 2 révisés le même jour sur les avis de `monnaie` et de `jeu`. Les § 1 et § 2 ont été écrits avant toute mesure des options ; les § 3.A à § 5 l'ont été après, le 29/12/2026. Sauf source citée, les chiffres sont des résultats du modèle, non des faits. Les chiffres du statu quo tirés d'une sonde hors dépôt ont été remesurés le 29/12/2026 par `uv run python outils/fermeture_trajectoires.py` (section 9 de la sortie ; P566) : trois chiffres et une mention corrigés, l'ancien barré.*

> **Annotation du 01/01/2027** (`docwriter`, relecture de `macro` ; #148 ; M57, P748 ; visa du mainteneur du même jour). **Comptes du critère 1 (a), relecture prospective.** Le texte d'origine, les critères et la décision M53 (§ 8) ne sont pas réécrits.
>
> Depuis qu'un État sans dette est une arrivée admise, les comptes du critère 1 (a) sont de 8 sur 9 (Dette-2) et 9 sur 9 (Dette-2 + Taux) ; cette relecture prospective ne révise pas M53, prise sur 6 et 7 cas : Dette-2 manque toujours l'exigence, Dette-2 + Taux manque toujours 3 (a), et son 9 sur 9 bascule sous ζ × 0,5 ou δ × 0,5.
>
> - **Pourquoi.** Le refus « dette publique brute négative » n'est plus atteint : la dette s'arrête à zéro, l'excédent reste au Trésor (B = 0), et c'est alors un état stationnaire des règles. Le § 5.5 (« forme fermée prolongée », « ces cas restent manqués ») et le § 6.2, Q1, décrivent le moteur d'avant. Dette-2 ne manque plus que la baisse du barème à π\* = 10 % (E = +2,987).
> - **Autres comptes.** Avec « Capital » : ceux de la même configuration sans lui. Dette-1 : 8 ; Dette-1 + Taux : 9. Statu quo, « Taux », « Capital » : 0. Lecture F1 (§ 3) : 6 pour Dette-2, 9 avec « Taux », au lieu de 4 et 7. Au tri, aucune configuration n'entre en lice.
> - **Rigueur à 2 %** (§ 3.C et 3.G), limite désormais fixée par C51 : statu quo, −2,46 par la dépense et −2,76 par le barème, au lieu de −2,32 et −2,42 ; « Taux », −2,57 par la dépense, au lieu de −1,95.
> - **Robustesse** (tableau du § 3). « Aucun verdict de 1 (a) ne bascule » ne vaut plus : cinq cas, en gras, sont « non robustes ».
>
> | Paramètre | Statu quo | Taux | Dette-2 | Dette-2 + Taux |
> |---|---|---|---|---|
> | table T1 | 0 | 0 | 8 | 9 |
> | ζ × 0,5 | 0 | 0 | 0 | **3** |
> | ζ × 2 | 4 | 8 | **9** | 9 |
> | δ × 0,5 | 0 | 0 | 4 | **8** |
> | δ × 2 | 8 | **9** | **9** | 9 |
> | η_r, λ_ti, a_I × 0,5 et × 2 | inchangé | inchangé | inchangé | inchangé |
>
> - **Planchers du taux directeur** (§ 5.3, D2, et § 6.2, Q2), inchangés : à 0, 4 cas sur 9 (Dette-2) et 5 (Dette-2 + Taux) ; à −0,75 %, 4 et 6.
> - **Critère 1 (b)** : « premier tour où B < 0 » se lit « premier tour où B = 0 », la dette s'arrêtant à zéro. C'est le même tour : 350 est retrouvé (statu quo, 2 %, E = −3 par la dépense). L'ancien libellé reste publié.
> - **Portée.** Ces comptes partent du statu quo de cette fiche (η_D = 0), antérieur à M54 ; le moteur actuel est « Taux ». La borne de rigueur C51 est un domaine déclaré, non une limite économique.
> - **Commandes** : `uv run python outils/fermeture_budgetaire.py` (sections 1, 7 et 8), `fermeture_trajectoires.py` (sections 2 et 7), `fermeture_complements.py` (section 4).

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
| Écart d'inflation, relance d'un point de PIB | dépense : +1,42 ; +1,21 ; +0,84. Impôt : +0,83 ; +1,12 ; +0,90 | points de glissement sur 12 mois, écart au contrôle, tours 12, 60 et 120 | `uv run python outils/fermeture_trajectoires.py`, section 9 ; recoupée avec CV-1 (`e8fedc1`) |
| *Idem*, volumes cumulés | dépense : y ~~+0,20 %~~ +0,19 %, C −0,24 %. Impôt : y +0,23 %, C +1,20 % | écart relatif des sommes, tours 1 à 120 | *idem* ; note du 29/12/2026 sous le tableau |
| Un point de taux, puis un point de PIB de dépense, aux tours 1 à 12 | −0,280 ; ~~+1,559~~ +1,560 | écart maximal de glissement en points, tours 1 à 36 | *idem* et CV-20 ; note du 29/12/2026 sous le tableau |

*[Note du 29/12/2026, `macro`. Trois chiffres du statu quo et une mention étaient inexacts. +1,559 et le tour 137 (§ 2) : la sonde comptait l'effort en points de production, soit 0,06 % de moins qu'en points de PIB, unité du § 2. +0,20 % : double arrondi (0,1949, puis 0,195). La mention du critère 7 pour la dépense (§ 2) devient « perdant », y restant sous 0,2 %. Aucun critère ni seuil ne bouge (P683) ; l'ancienne mention était connue du mainteneur quand il a validé la liste.]*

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
| 8 | **Poids du taux face au budget** (#56, CV-20 ; `jeu` ; `monnaie`) — **mesure** ; exigence proposée au J4 | R = \|A\|/\|B\|. A : écart maximal de glissement, tours 1 à 36, d'un taux décidé un point au-dessus de sa prescription aux tours 1 à 12 (configuration (A), critère 15 de la fiche 8). B : même grandeur pour une dépense de E = +1 aux mêmes tours, mesurée, non extrapolée. Repère : **1/2 ≤ R ≤ 2**. R n'est lu que si P1 et P2 du critère 15 sont tenus, y compris pour une option sans couverture. A, B, P3 et le même rapport sur la production sont publiés, sans repère *[31/12/2026 : date du verdict, lecture et signe, fiche T3, § 9.5, P733.]* | Scénarios appariés | `macro` ; `monnaie` ; `jeu` | étape 3 ; J4 |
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
| 1 | Statu quo : tenu à E = ±1 ; à ±2, échec à π\* = 0 côté rigueur (B < 0) et à 10 % pour τ_H (Δr̂\* de 11,2 points) ; à ±3, échec aux trois cibles dans les deux sens (B < 0 à 0 et 2 %, C51 à 10 % ; relance à 2 % : 16,8 à 22,7 points) ; à +5, aucune racine. Sur trajectoire, par la dépense, sortie du domaine aux tours ~~137~~ 136 et 153 à ±3, 59 et 69 à ±5 (remesurés le 29/12/2026, § 1.1, note) | ±3 : sur 17 pays de l'OCDE, 1978-2009, la plus forte rigueur cumulée sur cinq ans dépasse 2 points de PIB dans les 17, 3 points dans 12, 5 points dans 8 (P. Devries et al., FMI, WP/11/128, 2011, tableau A1, lu ; cumuls calculés pour cette fiche). 10 points : domaine garanti déjà déclaré (CV-17) |
| 2 | Statu quo : +3,6 (θ_G) et +3,7 (τ_H) points à E = +1. « Dette » sur l'assiette C-Y, ancienne calibration : +64, +49 et +35 points de base à φ_b = 0,05, 0,1 et 0,2, contre +97 (fiche 9, § 3.D). Estimation à la main à la table T1 : § 3.0 | « La moitié » n'a pas de source. 15 points de base : haut de Laubach, × 1,5 pour l'économie fermée (son éviction de 0,6, p. 12), × 2 de tolérance |
| 4 | Statu quo : étendue 0,379 point ; 2 à 3 % : −0,068. « Dette », même maquette C-Y : r̄ de −0,24 à −0,66 % à π\* = 3 % ; C-Y dépend déjà seule bien plus de la cible que l'assiette en vigueur | cran d'affichage, seuil du critère 13 de la fiche 8 |
| 5 | Rappel de dette sans couverture, anciennes maquettes : instable à 10 % pour φ_b = 0,1 (fiche 9, § 3.D) ; stable sans arrivée dans deux cas sur quatre (fiche 6, § 6.6) | S1 (J3), C36, C14, inchangés |
| 6 | § 1.1 ; production au tour 12 : 1,44 % (θ_G) et 1,01 % (τ_H) | seuils (d1) et (d2) de la fiche 9, ramenés à E = 1 ; deux crans ; bande ±1 point de la liste O1 du 16/09/2026 |
| 7 | Statu quo, relance : ~~arbitrage pour la dépense comme pour l'impôt~~ perdant pour la dépense, arbitrage pour l'impôt (remesuré le 29/12/2026, § 1.1, note), l'inflation étant le seul coût de la baisse d'impôt | deux crans d'affichage (fiche 9, critère 17 (h)) |
| 8 | Statu quo : R = 0,18 sur le glissement, 0,20 sur la production | choix de conception de `jeu` (CV-20), sans source |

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
| φ_b, point de solde primaire annuel par point de dette | **0,05** ; {0,025 ; 0,05 ; 0,10} | C. Checherita-Westphal et V. Žďárek, BCE, Working Paper 2036, 2017, lu : 0,03 à 0,05 (zone euro) ; 0,01 à 0,10 (revue) ; 0,054 pour Bohn (1998), rapporté | La source mesure la réaction **totale**. Elle cale Dette-3. Sous Dette-1 et Dette-2, la couverture réagit déjà : solde primaire +0,108 point par point de dette au statu quo (E = +1, π\* = 2 % ; remesuré le 29/12/2026, `uv run python outils/fermeture_trajectoires.py`, section 8). La valeur y est un choix de conception, et la réaction totale est publiée |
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
  *[Annotation du 01/01/2027 (`architect`) : à 1 %, la valeur exacte est 0,28858503479, soit 0,28858503 et non 0,28858504 ; les six autres sont justes à la dernière décimale. Coquille sans effet : l'écart, 5e−9, est sous la tolérance de l'outil (1e−8), qui recalcule la valeur et ne reprend celle-ci que pour la comparer.]*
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

*[Note du 29/12/2026, `macro` : « 3 à l'étape 3 » supposait « Capital » seul écarté par le critère 1 (a). Aucune configuration n'ayant passé l'étape 1, le point 6 s'applique : l'étape 3 est une simple mesure sur une forme par famille, « Capital » seul compris. La lecture secondaire porte donc sur 4 configurations (Capital ; Taux + Capital ; Dette-2 + Capital ; Dette-2 + Taux + Capital), soit 8 + 4 = 12 mesures (P686). Le point 6 est appliqué de même à l'étape 2 (lecture technique, P666). Ni critère, ni coefficient, ni forme de verdict ne change.]*

Une configuration de l'étape 3 demande environ 20 000 pas (seize trajectoires, dont deux arrivées à 20 demi-vies), soit de l'ordre d'une minute, d'après les 0,1 s pour 36 pas de #56 (ordre de grandeur, non mesuré ici).

### 3.0.4 Points où deux formes sont défendables

| N° | Choix | Forme retenue pour le verdict | Autre forme | Verdict qui peut changer | Traitement |
|---|---|---|---|---|---|
| **F1** | Le rappel diminue-t-il l'assiette de l'impôt ? | Non : la réaction du solde vaut φ_b, unité de la source | Oui, comme la couverture : la réaction vaut φ_b(1 − τ_H), soit 0,0375 au lieu de 0,05 | 1 pour « Dette » | Autre forme publiée en lecture secondaire. Elle équivaut à un φ_b intérieur à la grille |
| **F2** | Que vaut b̄(π\*) pour Dette-2 ? | (A) Dette de l'état **résolu** à cette cible, r̄ = 1 %, θ_G résolue | (B) Dette d'arrivée du statu quo à dépense **tenue**. Le rappel y serait nul : étendue du statu quo par construction, critère 4 tenu sans rien apporter | 4 | (A) : une forme fermée, aucune racine à chercher dans le pas. (B) est connue sans calcul |
| **F3** | b̄ de Dette-3 : fonction de π\* ou constante ? | Fonction, comme Dette-2 | Constante, comme Dette-1 | 4 | Les deux publiées ; verdict sur la première |
| **F4** | Dépense, transferts et b̄ indexés sur le potentiel **effectif** ou **tendanciel** ? (« Capital ») | Effectif : ce que l'économie peut produire ; parts inchangées | Tendanciel : la dépense pèse plus quand le capital recule. Prévision d'avant mesure (« le taux bouge davantage ») démentie au lot 1 : une relance fait baisser le taux neutre (−1,89 point à E = +1, π\* = 2 %), l'offre reculant plus vite que la demande | 1, 2, 4 pour toute combinaison avec « Capital » ; « Capital » seul manque le critère 1 dans les deux cas | Verdict sur l'effectif ; tendanciel en lecture secondaire |
| **F5** | « Arrivée unique » sur quel domaine ? (« Taux », Dette-3) | Une seule racine dans ]−5 % ; 100 %], règle en vigueur (`racine_unique`) *(31/12/2026 : `racine_unique` suit depuis P712 et P715 ; l'outil de cette fiche garde la règle énoncée ici)* | Une seule racine dans le domaine garanti, \|Δϱ_L\| ≤ 10 points | 1 et 3 (b), surtout Dette-3, où deux racines sont connues sans rappel (#88, calibration antérieure à T1) | Toutes les racines publiées ; mention si le verdict diffère |
| **F6** | Rappel symétrique ? | Oui : l'impôt baisse si la dette passe sous b̄ | Seulement au-dessus de b̄ : côté rigueur, le statu quo est inchangé | 1 côté rigueur | Symétrique, forme de la source. L'autre se déduit des deux lectures publiées |
| **F7** | Lecture d'Elmendorf pour ε | Effet de court terme : 2,5 | Effet durable : 14 et plus | 1 et 2 pour « Taux ». **C'est l'incertitude la plus lourde de cette option** | Coefficient arrêté à 2,5. **Aucune valeur de 14 n'est mesurée pour le verdict** ; à signaler si « Taux » échoue |
| **F8** | T3 suit-il la productivité tendancielle ou effective ? (« Capital ») | Effective : même productivité que T2, N8 et F4 ; aucun état de plus ; aucune poussée directe des coûts, poussée par l'emploi seulement ; M25 rouverte si « Capital » est retenue | Tendancielle : M25 non rouverte ; un recul du capital pousse le coût unitaire, puis les prix | 5 (a), 5 (b), 6 (a) et 8 ; **aucun au lot 1** | Verdict sur l'effective ; tendancielle en lecture secondaire **obligatoire** sur ces critères, avec la mention « dépend de F8 » si un verdict diffère. Choix fait avant mesure, mais en connaissant l'estimation à la main de monnaie : la forme tendancielle pourrait faire manquer 6 (a) |
| **F9** | Cobb-Douglas ou élasticité de substitution de 0,64, cohérente avec ζ = 8 ? | Cobb-Douglas, α constant | CES : l'élasticité change avec le capital | aucun sur les exigences ; ampleur au critère 7 | Déclaré, non mesuré |

F1 à F6 et F8 n'attendent pas de décision du mainteneur pour la mesure : la forme retenue donne le verdict, l'autre est publiée à côté. F8 est tranchée par accord de macro et de monnaie (28/12/2026) ; retenir « Capital » demanderait une décision citant M25.

### 3.A à 3.K : instruction (29/12/2026, après mesure)

**Commandes.** Tout chiffre marqué (a) vient de `uv run python outils/fermeture_budgetaire.py` (étape 1, arrivées), tout chiffre marqué (t) de `uv run python outils/fermeture_trajectoires.py` (étapes 2 à 4) ; **(c)** vient de `uv run python outils/fermeture_complements.py`, mesures hors critères et sans verdict, demandées après les étapes 1 à 4. Le numéro qui suit est celui de la section de la sortie. Exécutées le 29/12/2026. **[S]** : sonde de `macro`, `monnaie` ou `jeu`, hors dépôt ; elle éclaire, elle ne fonde aucun verdict (P566).

**Conventions.** Sauf mention : coefficients au centre, π\* = 2 %, socle complet, table T1. Δr̂\* : écart du taux réel neutre à l'arrivée, en points par an. Écart d'inflation : glissement sur 12 mois moins celui du contrôle, en points. « Tour » : § 2. « Cas » du critère 1 (a) : trois leviers × trois cibles, soit neuf.

**Rubriques du gabarit communes aux options nouvelles** (3.D à 3.K)

| Rubrique | Contenu commun |
|---|---|
| 1 et 2. Source, équations | § 3.0.1 ; origine de chaque forme, § 3.0.1.6 ; coefficients, § 3.0.2 |
| 3. État stationnaire | À la référence, identique au statu quo : 720 pas sans choc s'en écartent d'au plus 1,6e−14 en relatif (t, 8). Après un choc : formes fermées du § 3.0.1 |
| 5. Coût de calcul | 0,44 à 0,68 ms par pays-pas en session cloud, statu quo compris, pour un budget de 52/12 = 4,33 (t, sortie d'erreur) ; aucune résolution dans un pas |
| 7. Identités | 26 lignes exécutées, aucune hors de `tab:matrice-flux` ; plus grand résidu relatif 5,3e−16 (t, 6). Ligne 7 pour « Dette » ; aucune ligne touchée directement par « Taux » ni « Capital » |
| 9. Empreinte sur l'état | Aucune variable d'état retardée. « Taux » recopie une norme constante, ϱ̄_D |

**Contrôles.** Le moteur rejoint les arrivées de la forme fermée, écart relatif au plus 9,1e−5 pour 1e−3 admis (t, 1) : deux calculs indépendants concordent. `macro` a récrit les équations au pas à la main et les retrouve sur 121 pas à 7e−16 près.

**Critère 5 (d), jugé par `macro` : tenu pour les huit configurations mesurées.** Aucune ligne de `tab:instabilites` n'est réintroduite :
- pas de plafond (15) : le domaine de « Taux » est un refus ;
- pas d'inflation lue sur le glissement (17) : ϱ_D se lit sur la cible ;
- pas d'amortissement dans le coût (10, 11), ni d'estimateur sans ancre (4), ni d'action intégrale sur la dette (fiche 6, § 6.6) ;
- le rappel **sans** couverture, instable à 10 % dans une ancienne maquette (fiche 9, § 3.D), n'est que dans Dette-3, écartée à l'étape 1.

Réserves. « Capital » rend un objet à l'instabilité 7 (ancrage salarial fort sur la productivité marginale), que la technique de M24 avait supprimée : T3 suit ici la productivité **moyenne**, et la stabilité est mesurée. « Taux » norme la richesse visée ; le contenu exact de l'instabilité 6 (« effet richesse normé par défaut ») n'est documenté nulle part, donc la parenté n'est ni établie ni exclue. Trois précisions de `monnaie` (§ 6.2, Q6), acceptées :
- instabilité 13 (référence mobile) : écartée tant que ϱ̄_D reste figée ;
- instabilité 15 (plafond) : un plancher du taux directeur (#223) serait actif **à l'arrivée** sous forte rigueur ; il faudrait rejuger ;
- instabilité 17 : conclusion à refaire si #263 fait lire aux ménages autre chose que la cible.

**Points F du § 3.0.4, résultats**

| Point | Résultat |
|---|---|
| F1 | L'autre forme affaiblit le rappel : 4 cas sur 9 au lieu de 6 pour Dette-2, 7 inchangés avec « Taux » (a, 7) |
| F3 | Sans effet : Dette-3 manque les neuf cas dans les deux formes (a, 7) |
| F4 | Sous le potentiel tendanciel, « Capital » change le **signe** de l'effet : une relance baisse le taux neutre (−1,89 point) ; avec Dette-2, aucun cas tenu, l'arrivée étant multiple ou absente dans certains cas (a, 7) |
| F5 | Aucun verdict ne change (a, 7) |
| F8 | Un seul verdict change : « Capital » seul manque 6 (a) sous la forme tendancielle. Son 5 (a) n'est pas comparable (§ 3.H) |

---

#### 3.A Option A — v1.5 (par renvoi, sans remesure)

1. **Source.** `archive/v1.5/Nations_et_Marches_v1_5.tex` : `eq:fiscrule` (l. 1513 à 1518), `eq:cH` (l. 647), `eq:prod` (l. 503).
2. **Équations.** Achats publics multipliés par clip(1 + 0,3·(0,6 − b) ; 0,6 ; 1,6) ; cible d'Euler pour les ménages aisés ; Cobb-Douglas.
3. **État stationnaire.** L'arrivée dépend du gain (fiche 9, § 3.A). La cible d'Euler seule n'a pas d'ancre (fiche 5, § 3.A).
4. **Mesure.** Statut R pour l'original. Sur une ancienne maquette v3, la règle des achats est instable à 2 % (rayon 1,003214) et à 10 % (1,017313) (fiche 9, § 3.A). **Non remesuré à la table T1.**
5. **Coût.** Négligeable, hors placement itératif de la dette, exclu.
6. **Défauts.** Écrêtage à seuils libres (instabilité 15) ; signe inversé d'une hausse de taux sur les prix (fiche 9, § 3.A).
7. **Identités.** Lignes 1 et 2 ; les avances au Trésor de la v0.9 sont exclues (M22).
8. **Joueur.** Une dépense qui baisse quand la dette monte se lit bien ; l'écrêtage fait un mur invisible.
9. **État.** Six variables au moins pour les ménages (fiche 5, § 3.A).

#### 3.B Option B — v2.0 (par renvoi, sans remesure)

1. **Source.** `archive/v2.0/prototype/policies.py:73-96` ; `archive/v2.0/prototype/model.py:637`.
2. **Équations.** Le barème s'ajuste jusqu'à un déficit visé, qui dépend de l'écart de dette ; Cobb-Douglas.
3. **État stationnaire.** La règle ramène la dette **à sa cible** : c'est la seule option de la fiche qui l'ancre (fiche 9, § 3.B).
4. **Mesure.** Sur une ancienne maquette v3 : stable (0,997149 à 2 %), effet d'une dépense permanente presque annulé (+0,075 point sur le taux pour +1 % de dépense), mais taux neutre tombant de 1 % à −1,03 % quand la cible passe de 2 à 3 % (fiche 9, § 3.B). **Non remesuré à la table T1.**
5. **Coût.** Quelques opérations par pas ; la moyenne sur quatre semaines d'historique est exclue (ADR 0002).
6. **Défauts.** Quatre écrêtages, quatre drapeaux, un historique ; critère 4 très loin d'être tenu avec une cible de dette constante.
7. **Identités.** Lignes du socle ; le placement aux ménages contredit M27.
8. **Joueur.** Un barème qui bouge sans lui : boîte noire.
9. **État.** Un état de plus, le taux de prélèvement, et un historique.

*Constat d'instruction.* Le § 3.0 écarte toute « action intégrale sur la dette ». Le motif vaut pour une cible purement intégrale ; il ne vaut pas pour cette forme, stable en maquette. Une version **avec cible de dette b̄(π\*)** n'a jamais été instruite : voir le § 5.

#### 3.C Statu quo (M33)

- **Équations.** Socle en vigueur, couverture φ = 1.
- **Arrivée.** 0 cas sur 9 au critère 1 (a). À 2 %, l'arrivée n'est admise que de E = −2,32 à +2,20 par la dépense et de −2,42 à +2,06 par le barème (a, 1). Δr̂\* = +3,60 (dépense) et +3,71 (barème) pour E = +1 (a, 2).
- **Stabilité.** Tenue. Pire rayon de la grille G : 0,998291 (λ_ti × 0,5, 10 %) (t, 1).
- **Partie, relance E = +1.** Écart d'inflation de +1,21 au tour 60 et +0,84 au tour 120 (dépense) ; +1,12 et +0,90 (barème) (t, 3).
- **Rigueur E = −1 par la dépense.** Taux directeur négatif pendant 603 tours sur 720, dont 3 dans la partie (t, 3).
- **Politique gratuite.** Après la partie, la consommation finit **au-dessus** du contrôle de 3,9 % (dépense) et de 5,6 % (barème), production inchangée : « gratuit » (t, 4).
- **Poids du taux.** R = 0,18, hors du repère de 1/2 à 2 (t, 5).
- **Domaine sur trajectoire.** À E = ±3 par la dépense, sortie aux tours 136 et 153 (t, 2).
- **Taux directeur à contresens sur la consommation** : une hausse d'un point pendant un an la fait **monter** de 0,11 % au tour 12 (t, 5) ; cause non établie ici (#56).
- **Joueur.** Dans la partie, la dépense perd dans les deux sens ; seule la baisse d'impôt est un arbitrage (t, 4). Un grand choix finit par sortir du domaine : après la partie à ±3 points, **pendant** à ±5 (tours 59 et 69) (t, 2).

#### 3.D Dette-1 (cible de dette constante)

- **Arrivée.** Après un choc budgétaire, identique à Dette-2 (§ 3.0.1.1) : 6 cas sur 9.
- **Exigence manquée en plus : 4 (a).** Le taux neutre passe de 2,31 % à −1,11 % quand la cible d'inflation va de 0 à 10 % : étendue de 3,42 points, pour 0,48 admis (a, 4).
- **Étapes 2 et 3.** Non essayée (§ 3.0.3, point 6).
- **Joueur.** Changer la cible d'inflation déplacerait l'impôt et le taux, sans rapport visible.
- **Avis** : dominée par Dette-2.

#### 3.E Dette-2 (cible de dette fonction de la cible d'inflation)

- **Équations.** T^rap = (φ_b/n)(D_c − D̄), φ_b = 0,05 par an ; b̄(π\*) déclarée.
- **Arrivée : 6 cas sur 9, exigence 1 (a) manquée** (a, 1).

| Cas manqué | Première limite | Motif |
|---|---|---|
| π\* = 0, barème | E = −2,35 | dette publique brute négative |
| π\* = 0, dépense | E = −2,33 | *idem* |
| π\* = 10 %, barème | E = +2,987, pour 3 exigé | \|Δϱ_L\| > 10 points |

*[Annotation du 01/01/2027 (#148, P748) : comptes du critère 1 (a) relus en tête de fiche ; texte d'origine conservé.]*

- **À 2 %, les trois leviers tiennent**, mais la rigueur exige un taux directeur négatif dès E = −1,87 (dépense) et −2,09 (barème) : « dépend de #223 », « hors de l'expérience relevée » (a, 1).
- **Ampleur.** Δr̂\* = +1,93 (dépense) et +1,83 (barème) pour E = +1, soit 0,54 et 0,50 fois le statu quo ; pire des douze cas : 0,69 (a, 2). L'estimation à la main du § 3.0 donnait 0,52 pour la dépense à E = +1, contre 0,54 mesuré.
- **L'arrivée dépend de φ_b**, sans source pour cette forme : Δr̂\* = +2,49, +1,93 et +1,36 pour φ_b = 0,025, 0,05 et 0,10 (a, 3).
- **À φ_b = 0,10, les neuf cas sont tenus** (a, 6). C'est un fait publié, **non un verdict** : le verdict se rend à 0,05, arrêté avant mesure (P683).
- **Cible d'inflation.** Étendue du taux neutre de 0,28 point, contre 0,38 au statu quo : 4 (a) tenue par construction (a, 4).
- **Stabilité.** Tenue. Pire rayon de G : 0,998023 (η_r × 0,5, 0 %). Gain statique −0,560 (t, 1).
- **Partie.** Gain faible : +1,13 au tour 60 et +0,67 au tour 120 (dépense), soit 0,07 et 0,18 point de moins que le statu quo. Le rappel ne vaut que 0,18 point de PIB au tour 120, contre 1,12 pour la couverture (t, 3).
- **Rigueur E = −1 par la dépense.** Taux négatif pendant 296 tours sur 720, aucun dans la partie (t, 3).
- **R = 0,18**, inchangé (t, 5). **« Gratuit »** après la partie : consommation à +1,6 % et +3,0 % (t, 4).
- **Sur trajectoire**, E = +3 par la dépense sort du domaine au tour 202, alors que l'arrivée y est admise : le taux dépasse sa valeur finale avant d'y revenir (t, 2).
- **Suspendre puis reprendre le rappel** : saut d'impôt de 0,80 point de production potentielle, si la suspension dure **jusqu'à l'arrivée** (t, 8). Suspendu dès le tour 1 et repris au tour 120 : 0,20 à 0,23 point, et 0,56 à 0,64 pour trois points d'effort [S, `jeu`, approché].
- **Changer la cible change l'impôt** : +0,33 point de production potentielle pour une baisse de 2 à 1 %, le tour même (calcul : 0,05 × (0,354 − 0,289), § 3.0.2). Effet sur le coût de désinflation : § 5.7.
- **Joueur.** « Plus l'État doit, plus il prélève » : une ligne d'impôt de plus, lisible, mais presque imperceptible pour un point d'effort : le rappel n'atteint 0,1 point de PIB qu'au tour 55 (barème) ou 72 (dépense) [S, `jeu`].

#### 3.F Dette-3 (rappel à la place de la couverture)

- **Exigence 1 (a) manquée, 0 cas sur 9** : deux arrivées dès E = 0. **4 (a) non mesurable** (a, 1 et 4).
- La pente de la fermeture change de signe d'une racine à l'autre (−0,78 à 1,43) (a, 3) : une des deux arrivées est du mauvais côté.
- **Étapes 2 et 3.** Non essayée.
- **Avis** : à écarter. Retirer la couverture supprime l'unicité de l'arrivée.

#### 3.G Taux (richesse visée sensible au taux réel)

- **Équation.** ν_t = ν_H·exp[2,5·(ϱ_D − ϱ̄_D)].
- **Exigence 1 (a) manquée, 0 cas sur 9.** À 2 %, plage de −1,95 à +2,47 par la dépense (a, 1).
- **Exigence 3 (a) manquée** : si λ_H double, l'arrivée disparaît dès E = +1,42 à 2 % (a, 3). C'est la lettre du critère ; une autre lecture la dirait tenue (§ 3.0.1.2), et P262 interdit de l'adopter après l'essai.
- **À l'arrivée, presque rien ne change** : Δr̂\* = +3,28 (dépense), 0,91 fois le statu quo (a, 2).
- **Dans la partie, l'effet est net** : +0,77 au tour 60 et +0,56 au tour 120 (dépense), « dans la bande » (t, 3).
- **R = 0,74, dans le repère** (t, 5) : c'est la seule pièce qui l'y amène.
- **Stabilité.** Tenue. Pire rayon de G : 0,998647 (λ_ti × 0,5, 10 %) (t, 1).
- **Une hausse d'un point du taux** baisse la consommation de 1,1 % dès le tour 2 et la production de 1,2 % au plus (t, 5). **Au retrait brusque, l'effet s'inverse** : l'inflation passe de −0,98 point au tour 14 à +0,81 au tour 26, et la consommation de −1,34 % à +1,33 % [S, `jeu`]. Au tour 36, les prix n'ont baissé que de 0,27 %, contre 0,18 % au statu quo (t, 5) : R mesure la force du choc, non celle du résultat. Sous une règle de taux très forte (a_π = 1,45 ; a_I = 1), R vaut 1,02 mais **n'est pas lisible** : P1 est manqué, et le plus grand écart est un rebond à la hausse (c, 5).
- **Défauts.** ε est **contesté** : la source porte sur le court terme (F7). La forme a un domaine borné. Une marche de cible fait sauter le plan de consommation (§ 3.0.1.2). La première tentative avait classé l'élasticité de la consommation au taux parmi les hypothèses réfutées, mais pour un autre effet, le niveau du chômage (`archive/faits_mesures_G_K.md`, § 7, n° 3 ; fiche 5, § 6, Q3).
- **Joueur.** Le taux directeur redevient un levier qui se voit, avec un rebond à annoncer.

#### 3.H Capital (production fonction du capital par travailleur)

- **Équation.** pr^eff = pr·x^0,33.
- **Exigence 1 (a) manquée, 0 cas sur 9.** Critères 1 à 4 identiques au statu quo, comme l'algèbre l'annonçait (a, 1 à 4).
- **Critère 5 (a) : NON MESURABLE.** Une lecture sur 99 est refusée (a_I × 2, π\* = 2 %, deux régimes) : la racine déclarée de E^CB (0,99670500) et la racine dominante (0,99678516 et 0,99678352) sont trop proches pour que la règle de la décision du 01/12/2026 (#243) rende un verdict. Les 98 autres lectures sont toutes < 1 ; pire rayon 0,998719 (η_r × 0,5, 0 %) (t, 1). *Fait mesuré, sans verdict* : dans la lecture refusée, toute valeur propre autre que la racine nominale a un module d'au plus 0,99678516. Le critère 5 n'est donc ni tenu ni manqué.
- **Son apport : un coût réel.** À l'arrivée d'une relance E = +1, production −13,2 % et consommation −9,8 % (dépense) ; −13,6 % et −8,7 % (barème) (t, 4). Aucune source lue ne permet de juger cette ampleur.
- **Ce coût arrive tard** : la production passe durablement sous −0,5 % au tour 84 (dépense) ou 99 (barème), dans le dernier tiers d'une partie de 120 tours [S, `jeu`] ; production −1,00 % au tour 120, contre −0,34 % au statu quo (dépense) (t, 3).
- **Partie et R** : comme le statu quo (+0,89 au tour 120 ; R = 0,18) (t, 3 et 5).
- **F8.** Sous la forme tendancielle des salaires, 6 (a) est **manquée** : +1,07 au tour 120, pour +0,94 admis (t, 3).
- **Joueur.** Investir moins finit par coûter ; le début se voit dans le dernier tiers, le gros vient après la partie, et rien ne l'annonce.

#### 3.I Dette + Taux (forme Dette-2)

- **Exigence 1 (a) manquée, 7 cas sur 9** : à π\* = 0, la dette brute devient négative à E = −2,17 (barème) et −2,15 (dépense) (a, 1). À 2 et 10 %, tout est tenu.
- **Exigence 3 (a) manquée** : si λ_H double, l'arrivée disparaît à E = +2,95 (2 %, dépense) et dès +2,43 (10 %, dépense) (a, 3). Même remarque de lecture qu'au § 3.G.
- **Ampleur.** Δr̂\* = +1,57 (dépense) et +1,49 (barème), soit 0,44 et 0,40 fois le statu quo ; pire cas 0,58 (a, 2).
- **Cible d'inflation.** Étendue de 0,22 point (a, 4).
- **Stabilité.** Tenue. Meilleur pire rayon de toutes les configurations : 0,997716 (a_I × 0,5, 0 %). Gain statique −0,666 (t, 1).
- **Partie.** +0,69 au tour 60 et +0,40 au tour 120 (dépense) ; +0,63 et +0,42 (barème) : l'inflation reste « dans la bande » dès le tour 60, sans être « résorbée » (t, 3).
- **Taux directeur jamais négatif pour E = −1** sur 720 tours (t, 3). À E = −3, il l'est dès le tour 42 (dépense) (t, 2).
- **À E = ±3, aucune sortie du domaine en 720 tours** (t, 2).
- **R = 0,75, dans le repère** (t, 5). **« Gratuit »** après la partie : consommation à +1,0 % et +2,5 % (t, 4).
- **À φ_b = 0,10**, neuf cas sur neuf au critère 1 (a) (a, 6) ; fait publié, sans verdict.
- **Reprise du rappel** : saut d'impôt de 1,06 point de production potentielle à l'arrivée (t, 8) ; 0,29 à 0,31 si le rappel, suspendu dès le tour 1, est repris au tour 120 [S, `jeu`, approché].
- **Défauts** : ceux de 3.E et de 3.G réunis.

#### 3.J Dette + Capital et Taux + Capital

| | Dette-2 + Capital | Taux + Capital |
|---|---|---|
| 1 (a) (a, 6) | manquée, 6 sur 9 | manquée, 0 sur 9 |
| 3 (a) (a, 3) | tenue | manquée |
| 5 (t, 1) | tenue ; pire rayon 0,998574 (η_r × 0,5, 0 %) | tenue ; 0,998755 (η_r × 0,5, 10 %) |
| 6 (a), deux formes F8 (t, 3) | tenue | tenue |
| Inflation, dépense, tours 60 et 120 (t, 3) | +1,13 ; +0,71 | +0,77 ; +0,58 |
| R (t, 5) | 0,18 | 0,74 |
| Production à l'arrivée, dépense ; barème (t, 4) | −7,3 % ; −7,0 % | −12,1 % ; −12,4 % |

Chacune a les verdicts de sa première pièce, plus le coût réel de « Capital ».

#### 3.K Dette + Taux + Capital (forme Dette-2)

- **Exigences manquées** : 1 (a), 7 cas sur 9, et 3 (a), comme Dette-2 + Taux (a, 6 et 8).
- **Stabilité.** Tenue ; pire rayon 0,998228 (a_I × 0,5, 0 %) (t, 1).
- **Partie.** +0,69 et +0,42 (dépense) ; R = 0,75 (t, 3 et 5).
- **Coût réel** : production −6,0 % (dépense) et −5,7 % (barème) à l'arrivée ; −0,66 % au tour 120, contre −0,34 % au statu quo (dépense) (t, 3 et 4). **F8** : aucun verdict ne change.
- **C'est la seule configuration qui touche les quatre défauts du § 1.1.** C'est aussi la plus lourde : quatre paramètres ou fonctions de plus, une norme, huit équations modifiées, six décisions rouvertes.

#### Robustesse (étape 4)

Règle du § 2, inchangée. Elle ne définit que la mention « non robuste », quand un verdict bascule. **Aucun verdict de 1 (a) ne bascule, parce qu'il est manqué partout** : on écrit « verdict inchangé : manquée », jamais « robuste », qui ferait croire à un bon résultat. Le nombre de cas tenus, lui, bouge beaucoup (t, 7) :

| Paramètre | Statu quo | Taux | Dette-2 | Dette-2 + Taux |
|---|---|---|---|---|
| table T1 | 0 | 0 | 6 | 7 |
| ζ × 0,5 | 0 | 0 | **0** | 3 |
| ζ × 2 | 2 | 4 | 7 | 7 |
| δ × 0,5 | 0 | 0 | 2 | 6 |
| δ × 2 | 4 | 5 | 7 | 6 |
| η_r, λ_ti, a_I × 0,5 et × 2 | inchangé | inchangé | inchangé | inchangé |

« X + Capital » a les nombres de X. L'avantage de Dette-2 dépend donc de ζ, la sensibilité de l'investissement au taux : si elle est moitié moindre, Dette-2 ne tient plus aucun cas. Dette-2 + Taux résiste mieux.

*[Annotation du 01/01/2027 (#148, P748) : comptes du critère 1 (a) relus en tête de fiche ; texte d'origine conservé.]*

## 4. Tableau comparatif

Chiffres et commandes : § 3, option et rubrique nommées dans la dernière colonne. **E** : exigence ; **M** : mesure. Les options A et B ne sont instruites que par renvoi (§ 3.A et 3.B) et n'ont pas de colonne : « non mesuré » à la table T1 pour tous les critères. Relances et rigueurs d'un point de PIB, π\* = 2 %, sauf mention.

**Pièces seules**

| Critère | Statu quo | Dette-1 | Dette-2 | Dette-3 | Taux | Capital | Établi au |
|---|---|---|---|---|---|---|---|
| 1 (a) E, cas tenus sur 9 | **manquée**, 0 | **manquée**, 6 | **manquée**, 6 | **manquée**, 0 | **manquée**, 0 | **manquée**, 0 | 3.C à 3.H |
| 1 (b) M, tour de sortie du domaine, dépense, E = +3 ; −3 (sur 720) | 136 ; 153 | non essayée | 202 ; aucune | non essayée | 361 ; 239 | 132 ; 144 | (t, 2) |
| 2 M, Δr̂\* dépense ; barème | +3,60 ; +3,71 | +1,93 ; +1,83 | +1,93 ; +1,83 | — | +3,28 ; +3,36 | +3,60 ; +3,71 | (a, 2) |
| 2 M, pire rapport au statu quo | 1,00 | 0,69 | 0,69 | — | 0,96 | 1,00 | (a, 2) |
| 3 (a) E | tenue | tenue | tenue | tenue | **manquée** | tenue | (a, 3) |
| 3 (b) E | tenue | tenue | tenue | tenue | tenue | tenue | (a, 3) |
| 4 (a) E, étendue de r̄ (0,48 admis) | tenue, 0,38 | **manquée**, 3,42 | tenue par construction, 0,28 | **non mesurable** | tenue, 0,36 | tenue, 0,38 | (a, 4) |
| 5 (a) E | tenue | non essayée | tenue | non essayée | tenue | **non mesurable** | (t, 1) ; 3.H |
| 5 (b), (c), (d) E | tenues | non essayée | tenues | non essayée | tenues | tenues | (t, 1) ; en-tête du § 3 |
| 6 (a) E | tenue | non essayée | tenue | non essayée | tenue | tenue ; dépend de F8 | (t, 3) |
| 6 (b) M, inflation tours 60 ; 120, dépense | +1,21 ; +0,84 | — | +1,13 ; +0,67 | — | +0,77 ; +0,56 | +1,21 ; +0,89 | (t, 3) |
| 7 M, partie, relance par dépense ; barème | perdant ; arbitrage | — | perdant ; arbitrage | — | perdant ; arbitrage | perdant ; arbitrage | (t, 4) |
| 7 M, partie, rigueur par dépense ; barème | perdant ; perdant | — | arbitrage ; perdant | — | arbitrage ; perdant | arbitrage ; perdant | (t, 4) |
| 7 M, après la partie | gratuit | gratuit | gratuit | — | gratuit | coût réel | (a, 5) ; (t, 4) |
| 8 M, R (repère 1/2 à 2) | 0,18, hors | — | 0,18, hors | — | 0,74, dans | 0,18, hors | (t, 5) |
| 9 E | tenue | non essayée | tenue | non essayée | tenue | tenue | (t, 6) |
| 10 M, coefficients nouveaux | aucun | φ_b, b̄ | φ_b ; b̄(π\*) déclarée | φ_b ; b̄(π\*) | ε ; norme ϱ̄_D | α | (t, 8) ; § 3.0.2 |
| 10 M, décisions rouvertes | aucune | M33 | M33 | M33 | M27 (d), M34 | M24, M28, M25 | (t, 8) |

**Combinaisons** (forme Dette-2)

| Critère | Dette + Taux | Dette + Capital | Taux + Capital | Les trois | Établi au |
|---|---|---|---|---|---|
| 1 (a) E, cas tenus sur 9 | **manquée**, 7 | **manquée**, 6 | **manquée**, 0 | **manquée**, 7 | 3.I à 3.K |
| 1 (b) M, tour de sortie du domaine, dépense, E = +3 ; −3 (sur 720) | aucune ; aucune | 172 ; 215 | 313 ; 230 | aucune ; aucune | (t, 2) |
| 2 M, Δr̂\* dépense ; barème | +1,57 ; +1,49 | +1,93 ; +1,83 | +3,28 ; +3,36 | +1,57 ; +1,49 | (a, 2) |
| 2 M, pire rapport au statu quo | 0,58 | 0,69 | 0,96 | 0,58 | (a, 2) |
| 3 (a) E | **manquée** | tenue | **manquée** | **manquée** | (a, 3) |
| 3 (b), 4 (a) E ; étendue de r̄ | tenues ; 0,22 | tenues ; 0,28 | tenues ; 0,36 | tenues ; 0,22 | (a, 3 et 4) |
| 5 E | tenue | tenue | tenue | tenue | (t, 1) |
| 6 (a) E, deux formes F8 | tenue | tenue | tenue | tenue | (t, 3) |
| 6 (b) M, inflation tours 60 ; 120, dépense | +0,69 ; +0,40 | +1,13 ; +0,71 | +0,77 ; +0,58 | +0,69 ; +0,42 | (t, 3) |
| 7 M, partie, relance par dépense ; barème | perdant ; arbitrage | perdant ; arbitrage | perdant ; arbitrage | perdant ; arbitrage | (t, 4) |
| 7 M, partie, rigueur par dépense ; barème | arbitrage ; perdant | arbitrage ; perdant | arbitrage ; perdant | arbitrage ; perdant | (t, 4) |
| 7 M, après la partie | gratuit | coût réel | coût réel | coût réel | (t, 4) |
| 8 M, R (repère 1/2 à 2) | 0,75, dans | 0,18, hors | 0,74, dans | 0,75, dans | (t, 5) |
| 9 E | tenue | tenue | tenue | tenue | (t, 6) |
| 10 M, décisions rouvertes | M33, M27 (d), M34 | M33, M24, M28, M25 | M27 (d), M34, M24, M28, M25 | les six | (t, 8) |

**Aucune option, seule ou combinée, ne tient toutes les exigences.** Celles qui n'en manquent qu'une, 1 (a), sont le statu quo (0 cas sur 9), Dette-2 et Dette-2 + Capital (6 sur 9). « Capital » seul manque 1 (a) et a un critère 5 (a) non mesurable, ce qui n'est pas « tenu ». Dette-2 + Taux en tient plus de cas (7 sur 9), mais manque aussi 3 (a). *[Annotation du 01/01/2027 (#148, P748) : comptes du critère 1 (a) relus en tête de fiche ; texte d'origine conservé.]*

**Lecture du critère 7.** Il juge une relance lancée à l'équilibre et tenue 120 tours. Au statu quo, « perdant » pour la dépense tient à peu : production cumulée de +0,195 %, pour un seuil de 0,2 % ; l'écart est net sous Dette-2 (+0,15 %), « Taux » (+0,11 %) et les deux (+0,07 %) (t, 4). Sur 12, 36 ou 60 tours, la même relance serait un arbitrage [S, `jeu`] ; la mention publiée ne change pas.

**Hors critères.** Un fait nouveau, le coût de désinflation, n'est couvert par aucun critère de la liste fermée (P683). Il n'entre dans aucun verdict de ce tableau : § 5.7.

## 5. Avis de l'expert pilote

*`macro`, 29/12/2026. Révisé le même jour après les avis de `monnaie` (§ 6) et de `jeu` (§ 7), rendus sur une première version, puis après leurs notes (§ 6.6 et § 7.7) et le versement des mesures dans l'outil. Les points changés sont au § 5.9. **(a)**, **(t)**, **(c)** et **[S]** : en-tête du § 3.*

### 5.1 Ce que disent les règles

- **Aucune option n'est recommandée au sens du § 2** : toutes manquent au moins une exigence. Aucun critère ne bouge (P683).
- **Le statu quo est le seul choix éligible sans dérogation**, en acceptant son défaut par décision.
- Retenir une autre option, c'est accepter **de même** un défaut par décision. Seul le mainteneur le peut.

### 5.2 Avis : déroger pour Dette-2, et trancher « Taux » d'abord

1. **Retenir Dette-2 pour les leviers budgétaires de la version 2**, φ_b = 0,05, leviers bornés, sous les conditions du § 5.4. Elle entre dans le moteur après la première tranche du J4 et avant les réglages de #322 (§ 5.8).
2. **Trancher « Taux », ou un autre remède, avant la première tranche du J4**, qui ouvre le taux directeur. Dette-2 n'y apporte rien : R reste à 0,18.
3. **Laisser « Capital » à #37**, tant qu'aucune source n'en cale l'ampleur.

**Pourquoi Dette-2 plutôt que le statu quo**
- Le défaut accepté est de même nature, mais plus petit : trois cas manqués sur neuf, au lieu de neuf. À 2 % d'inflation, toute la plage de ±3 points a une arrivée.
- Le taux d'arrivée bouge de 0,50 à 0,60 fois ce qu'il fait au statu quo, à 2 %.
- Une équation, un coefficient, une fonction déclarée, aucun état ; l'état de référence sans choc ne change pas.

**Ce que Dette-2 coûte et ne fait pas**
- Elle oblige à recaler λ_e (§ 5.7). Elle n'est donc **pas** « sans regret ».
- Après un choix budgétaire d'un point, le joueur ne verra presque pas la différence : 0,18 point d'inflation au tour 120. Une baisse de la cible, elle, creuse davantage la production (§ 5.7). Son motif est la **plage** des choix, non l'expérience de jeu.
- Si le mainteneur juge d'abord l'expérience de jeu, la pièce utile est « Taux ».

**Pourquoi pas Dette-2 + Taux tout de suite.** C'est la meilleure configuration mesurée. Mais elle manque une exigence de plus, repose sur ε, la valeur la plus contestée de la fiche (F7), produit un rebond qu'aucun critère ne lit, et laisse λ_e sans calage : la règle de M37 n'y conclut pas (§ 5.7).

### 5.3 Réserves, une par défaut connu

**Garder le statu quo**

| N° | Défaut | Conséquence |
|---|---|---|
| S1 | 1 (a) manquée partout : à 2 %, pas d'arrivée admise hors de −2,3 à +2,1 points environ ; à 0 %, la rigueur s'arrête à −1,2 | Leviers bornés, #321 avant d'ouvrir les leviers |
| S2 | Un point de dépense relève le taux de 3,6 points à terme | À déclarer au joueur |
| S3 | Inflation « hors bande » au tour 60 | À déclarer ; critère du J4 (#269) |
| S4 | R = 0,18 : le critère 8, proposé comme exigence au J4, serait manqué ; une hausse du taux fait même monter la consommation | « Taux » ou une autre sensibilité de l'investissement, avant le levier de taux (#56). **#322 n'y peut rien** : au statu quo, R reste entre 0,178 et 0,182 sur 25 réglages de la règle (c, 5) |
| S5 | Relance « gratuite » après la partie | #37 et #89 doivent fournir le coût |
| S6 | À 2 %, taux négatif à l'arrivée dès −1,07 point de rigueur par la dépense et −1,13 par le barème (a, 1) | Dépend de #223, plus que Dette-2 |

**Dette-2**

| N° | Défaut | Conséquence |
|---|---|---|
| D1 | 1 (a) manquée : π\* = 0, rigueur au-delà de −2,3 points ; π\* = 10 %, baisse du barème à +2,987 | À 0 %, le motif est l'absence de ligne pour garder un excédent public : **#148 à trancher**, les bornes n'étant qu'une attente. Sans ce motif, la forme fermée prolongée aux titres négatifs compterait 8 cas sur 9 (c, 4). **Ce n'est ni un verdict, ni une arrivée admise du moteur actuel** (§ 5.5) : le compte reste de 6. À 10 %, bornes |
| D2 | À 2 %, la forte rigueur demande un taux négatif à l'arrivée, dès −1,87 (dépense) et −2,09 (barème), et plus tôt en chemin (§ 9.1) | Dépend de #223 ; d'ici là, rigueur bornée à la plage sans taux négatif, à l'arrivée **et** en chemin (§ 9.1). Un plancher à zéro ou à −0,75 % n'en laisserait que 4 sur 9 (c, 4) |
| D3 | φ_b sans source pour cette forme, et l'arrivée en dépend | Déclaré « choix de conception » (P208) ; ne pas passer à 0,10 au vu du résultat |
| D4 | Effet faible dans la partie | À déclarer |
| D5 | R = 0,18, inchangé | Comme S4 |
| D6 | « Gratuit » après la partie | Réserve exigée par le § 2 : le coût vient de #37 et #89 |
| D7 | Si ζ est moitié moindre, aucun cas tenu | Reprendre la source de ζ (#55, M34) avant de coder |
| D8 | E = +3 par la dépense : sortie du domaine au tour 202, malgré une arrivée admise | L'arrêt de #321 frapperait là, après la partie ; avertir avant |
| D9 | Reprise du rappel : saut de 0,80 point à l'arrivée ; 0,20 à 0,23 pour un rappel suspendu du tour 1 au tour 120 [S, `jeu`, approché] | Pas de levier de suspension à la première version (`jeu`) |
| D10 | Transferts : le plafond de E6 lit l'impôt avant le rappel dans la maquette | À corriger dans le moteur, avant tout essai par les transferts |
| **D11** | **Coût de désinflation : 3,08 pour 2,92 au plus** à λ_e = 2,5 (c, 1) | λ_e à recaler, une fois ; borne publiée « non tenue » d'ici là ; M37 et M38 à citer (§ 5.7) |
| D12 | Changer la cible change l'impôt le tour même (0,33 point de 2 à 1 %) | À annoncer au joueur avant d'ouvrir le levier de cible |

*[Annotation du 01/01/2027 (`architect` ; P755, #347). **D7, condition levée : Dette-2 se code à ζ = 8, valeur « contestée ».** Relecture des sources par `macro-approfondi` : ζ = 8 n'est pas infirmée, mais les sources vont de σ = 0,25 à 0,70 et plus, soit ζ de 3 à 9 et au-delà. Critère 1 (a), comptes prospectifs (annotation en tête de fiche), cas tenus sur 9 par Dette-2 + Taux : 3 à ζ = 4, 9 à ζ = 8 et à ζ = 16 ; par Dette-2 seule, aucun à ζ = 4. Décision du mainteneur : « Coder, rejuger ζ ensuite (Recommended) ». M53 n'est pas remise en cause. ζ sera rejugé par #347, avant #322 et sans lire les résultats de Dette-2 ; s'il change, les mesures de Dette-2 seront republiées. Le texte de la ligne D7 reste tel quel.]*

**Dette-2 + Taux** : D1 (à π\* = 0 seulement ; 9 cas sur 9 sur la forme fermée prolongée, sans ce motif (c, 4) : même réserve que D1, le compte reste de 7), D2, D3, D6, D7 (3 cas sur 9 au lieu de 0), D10, D12, et :

| N° | Défaut | Conséquence |
|---|---|---|
| T1 | 3 (a) manquée : l'arrivée disparaît si λ_H double | Seconde dérogation, ou autre forme (§ 6.2, Q3) |
| T2 | ε contesté ; la source ne vaut qu'à court terme | Deux coefficients, selon `monnaie` (§ 6.2, Q3) |
| T3 | Refus du moteur si ν λ_H atteint 1 | Forme sans domaine borné, ou avertissement |
| T4 | Coût de désinflation : 3,18 à λ_e = 2,5 ; « Taux » seul, 2,86, reste sous la borne (c, 1) | La règle de M37 ne conclut pas sur λ_e (§ 5.7) |
| T5 | Reprise du rappel : 1,06 point à l'arrivée ; 0,29 à 0,31 pour un rappel suspendu du tour 1 au tour 120 [S, `jeu`, approché] | Comme D9 |
| T6 | Rebond de l'inflation, à +0,81 point, après le retrait brusque d'une hausse de taux [S, `jeu`] | Critère à écrire avant l'essai |

**Toute option avec « Capital »**

| N° | Défaut | Conséquence |
|---|---|---|
| K1 | Seule : critère 5 (a) **non mesurable** | Aucun verdict de stabilité, malgré un encadrement sous 1 |
| K2 | Production de −6 à −13 % à terme pour un point de relance, sans source de comparaison | Ampleur non défendable en l'état |
| K3 | α est une part de revenu, non une élasticité ; ζ = 8 suppose une autre technique (F9) | Source à trouver |
| K4 | Le coût paraît dans le dernier tiers de la partie, l'essentiel après, sans signal | Indicateur précoce à prévoir (`jeu`, § 7.3) |
| K5 | F4 inverse le signe de l'effet d'une relance sur le taux ; F8 change un verdict | Deux conventions à trancher par décision |
| K6 | Un changement de cible déplace durablement la production ; le coût de désinflation n'est plus mesurable par l'outil (Dette-2 + Capital, contrôles non tenus) [S] | À instruire avec #80 |

### 5.4 Ce que chaque choix rouvre et coûte

| Choix | Décisions à citer | À reprendre dans le code et la spécification | À rejuger | #317 |
|---|---|---|---|---|
| **Statu quo** | aucune ; M33 confirmée | rien, hors bornes et #321 | rien | **fermée** : fiche et décision faites ; les défauts restent suivis par #37, #56, #89, #269, #321 |
| **Dette-2** | **M33** (règle sans cible de dette) ; **M37 et M38** (λ_e) | bloc 9 : E3, T^rap, φ_b, b̄(π\*) ; une balise `eq:` de plus ; restitution ; valeur de λ_e | critères S1, S2 et F2 (J3), coût de désinflation, références, plage des leviers | **fermée** ; une issue de code ouverte pour la version 2 |
| **Dette-2 + Taux** | **M33** ; **M27 (d)**, canal rentier seul ; **M34** pour ν_H ; **M37 et M38** ; motif à ajouter à C14 (§ 6.2, Q4) | en plus, bloc 5 : H3 ou H4, ε, norme ϱ̄_D | en plus, critères des ménages, critère 15 de la fiche 8 | **fermée** ; une issue de code, précédée d'une issue d'instruction de « Taux » |
| **avec Capital** | **M24** (technique), **M28** (aucun levier d'offre), **M25** (T3) | en plus, blocs 2, 3 et 9 : N4, N5, N8, E1, E6, T3 | en plus, critères de production, travail et prix ; #80 | **fermée** ; #37 à réécrire, « aucun levier d'offre » n'étant plus vrai |
| **Aucune décision** | — | — | — | **ouverte** ; le cadrage de la version 2 reste bloqué (M40) |

L'état de référence sans choc ne change dans aucun cas. **Recaler λ_e change en revanche des résultats publiés** (stabilité, coût de désinflation, trajectoires, références) : visa du mainteneur. L'effet sur F2 (J3) et sur les références n'est **pas mesuré** ici.

**Conditions à la décision, si Dette-2 est retenue** (reprises de `monnaie`, § 6.4, et de `jeu`, § 7.6) : M33, M37 et M38 citées ; #148 et #223 tranchées avant l'ouverture des leviers budgétaires ; rigueur bornée d'ici là à la plage sans taux négatif ; ligne d'impôt propre ; avant le levier de cible, changement d'impôt **et** creux de production annoncés. La décision ne fixe **aucune valeur de λ_e**. Les mesures du § 5.7 sont dans `outils/` (P566).

### 5.5 Lectures possibles et piste non instruite

- **φ_b = 0,10.** Dette-2 et Dette-2 + Taux y tiennent les exigences 1 (a) et 4 (a), et la stabilité est tenue. Le retenir reviendrait à choisir le coefficient d'après le résultat, ce que P683 interdit. Il faudrait un motif indépendant et un nouvel essai, critères écrits d'avance.
- **« Taux » et le critère 3 (a).** Deux lectures, deux verdicts ; la lettre est appliquée. La forme proposée par `monnaie` (§ 6.2, Q3) rend la question sans objet : sur H3 et H4 seules, même arrivée, même effet au premier ordre, aucune dépendance à λ_H [S, `monnaie`, relancé par `macro`]. **Non essayée dans le moteur.**
- **« Capital » et le critère 5 (a).** Le refus vient de la règle de #243, non d'un doute sur la racine. La changer relève du mainteneur ; rien n'en dépend ici.
- **Titres publics négatifs et critère 1 (a)** (constat d'`audit`, vérifié par `macro`). Les comptes « sans le motif B < 0 » (6 → 8 pour Dette-2, 7 → 9 avec « Taux » ; c, 4) jugent la **forme fermée prolongée**.
  - *À B < 0, cet état n'est pas exactement stationnaire pour les règles.* À π\* = 0 et E = −3 par la dépense, les règles rejouées une fois s'en écartent de 2,3e−3 du PIB du pas (E9, E11) et de 1,9e−4 de douze PIB du pas (E8, B7). À E = −1 et −2, où B > 0, l'écart est nul à l'arrondi près [S, `audit` et `macro`].
  - *Cause.* Quand le taux et les titres sont tous deux négatifs, l'État doit des intérêts. E8 les compte dans l'encaisse visée ; la forme fermée, écrite pour B ≥ 0, ne les compte pas.
  - *Ce que fait le moteur.* Aucune règle ne refuse B < 0 (#148). Lancé 10 000 tours dans les quatre cas à E = −3, il passe à B < 0 aux tours 155 à 181, puis rejoint un état **voisin** : même taux, mêmes parts du PIB et même dette consolidée, à 1e−13 près ; seules l'encaisse et la dette brute diffèrent, de 0,02 point de PIB annuel [S, `macro`].
  - *Conclusion.* Le critère 1 (a) exige B ≥ 0 : ces cas restent **manqués**. Seule la décision sur #148 peut les changer : un arrêt rend l'échec définitif, un mécanisme demande une nouvelle mesure. *[Annotation du 01/01/2027 : mécanisme retenu (M57) et mesure refaite (P748), en tête de fiche.]*
- **Piste non instruite : une règle qui ramène la dette à b̄(π\*)**, forme de l'option B avec la cible de Dette-2. *Hypothèse, non mesurée* : elle pourrait tenir 1 (a). Son prix probable : l'impôt annulerait vite la relance, ce que `jeu` juge contraire au sens du levier (§ 7.5). À instruire seulement si le mainteneur veut une option qui tienne tout.

### 5.6 Coût en fidélité

La source de φ_b mesure la réaction **totale** du solde primaire. Dette-2 y ajoute un rappel à une couverture qui réagit déjà : entre la référence et l'arrivée de E = +1 par la dépense, le solde primaire monte de 0,090 point par point de dette, contre 0,03 à 0,05 dans la source pour la zone euro et 0,01 à 0,10 dans la revue qu'elle cite (§ 3.0). Les deux objets sont voisins, non identiques : la première valeur compare deux états d'arrivée, la seconde est une réaction estimée sur données. Le taux d'arrivée bouge de 22 points de base par point de dette, comme au statu quo : au-dessus des 15 du critère 2.

### 5.7 Fait nouveau : le coût d'une désinflation

**Statut.** Relevé par `monnaie` après la mesure (§ 6.3), vérifié par `macro`, puis versé dans `outils/fermeture_complements.py`. Aucun critère de la fiche ne le couvre, et aucun n'est ajouté : il ne change aucun verdict du § 4 (P683). Mais il touche une **règle de calibration déjà décidée** (M37, M38), donc le mainteneur doit le connaître.

**Mesure.** SR_Y^Ball : production perdue, en % d'une année, par point de baisse de l'inflation tendancielle, pour une baisse permanente d'un point de la cible depuis 2 %, lecture C (M38). Borne : **2,92 au plus**, haut de la fourchette de L. Ball (1994, tableau 5.3). C'est elle qui a fixé λ_e = 2,5. Même banc, mêmes horizons (20 demi-vies) et mêmes contrôles qu'`outils/ratio_de_sacrifice.py`, tous tenus. Le statu quo rend la valeur publiée, 2,8748.

**Mécanisme.** b̄(π\*) baisse avec la cible : l'État vise aussitôt une dette plus faible, et l'impôt monte pendant la désinflation.

| Configuration, λ_e = 2,5 | SR_Y^Ball | Production perdue, tours 1 à 120 | Production perdue, horizon entier | Creux de production |
|---|---|---|---|---|
| Statu quo (c, 1) | 2,87 | 2,98 | 2,86 | −0,50 %, tour 38 |
| Dette-2 (c, 1) | **3,08** | 3,52 | 2,90 | −0,67 %, tour 21 |
| Taux (c, 1) | 2,86 | 2,93 | 2,87 | −0,64 %, tour 10 |
| Dette-2 + Taux (c, 1) | **3,18** | 3,35 | 2,94 | −0,94 %, tour 9 |
| Dette-2 à b̄ constante, forme de Dette-1 (c, 3) | 2,84 | 2,77 | 2,86 | −0,46 %, tour 38 |
| Dette-2 + Taux à b̄ constante (c, 3) | **3,27** | 2,84 | 2,87 | −0,64 %, tour 10 |

*Production perdue : en % d'une année, pour un point de baisse de la cible.*

- **Le dépassement est réel, sa taille dépend de la définition.** La perte est surtout **avancée** : +18 % sur 120 tours, +1,3 % sur tout l'horizon.
- **Vrai surcoût ou déplacement de la fenêtre ?** Le ratio monte de 7,2 %, la production perdue sur tout l'horizon de 1,3 % seulement (2,863 à 2,900 ; c, 1). **Ces 1,3 % sont le vrai surcoût total** ; le reste tient au calendrier. La formule s'arrête un an après le creux d'inflation, et ce creux saute du tour 364 au tour 96. À fenêtre égale [S, `macro`] :

  | Creux tenu au | Statu quo | Dette-2 | Écart |
  |---|---|---|---|
  | tour 364 (celui du statu quo) | 2,87 | 3,03 | +5 % |
  | tour 96 (celui de Dette-2) | 2,49 | 3,08 | +24 % |

  La part exacte due à la fenêtre **n'est donc pas établie** : elle dépend de la fenêtre prise pour référence. Au tour 364, Dette-2 ne perd d'ailleurs pas plus de production que le statu quo (numérateur du ratio : 3,11 contre 3,19) ; son ratio monte parce que l'inflation tendancielle y a moins baissé (1,03 point contre 1,11). La borne de M37 porte sur le ratio : elle reste « non tenue ».
- La marche de b̄ explique le dépassement de Dette-2 seule. Elle n'explique pas celui de Dette-2 + Taux, qui demeure à b̄ constante.
- « Taux » seul reste sous la borne : avant Dette-2, aucun calage n'est défait.

**Les deux remèdes**

| Remède | Mesure | Avis |
|---|---|---|
| **Recaler λ_e**, par la règle de M37 | Dette-2 : règle **concluante**, 2,9. Dette-2 + Taux : règle **non concluante**, la courbe remontant à λ_e = 0,3 et 0,4 (c, 2) | **Recommandé, une seule fois, après #322.** 2,9 est **indicatif**, aux a_π et a_I actuels ; la règle sera rejouée en entier, et la stabilité avec elle. La décision n'inscrit aucune valeur |
| **b̄ qui rejoint sa valeur peu à peu** | 3,13 à 0,2 par an ; 3,08 à 1 par an ; 2,85 à 0,05 par an, soit quatorze ans de demi-vie (c, 3). À 0,06, déjà 3,16 [S, `monnaie`] | **Écarté**, avec l'accord de `monnaie` : un état et une vitesse de plus, et une conformité qui tient à un saut de date |

- L'étalement **adoucit pourtant le creux** : −0,58 % à 0,2 par an et −0,50 % à 0,05, contre −0,67 % pour une marche immédiate ; mais −0,69 % à 1 par an (c, 3).
- Le recalage respecte la borne, il **n'efface pas** le choc d'impôt : à λ_e = 2,9, le creux reste à −0,66 % [S, `macro`].
- **Dette-2 + Taux** : à la lettre de M37, « non concluant » vaut arrêt pour rapport. La remontée vient de λ_e = 0,2 et 0,3, où le creux local tombe dès les pas 16 et 17 [S, `macro`]. Restreindre la grille pour conclure changerait M37 : ce n'est pas fait ici. À régler avec la calibration, si les deux pièces sont retenues.
- **Entre le code de Dette-2 et le recalage**, la borne de 2,92 se publie « non tenue ».

### 5.8 Ordre des travaux : accord des trois experts

1. **« Taux » tranché, et codé s'il est retenu.**
2. **Première tranche du J4** (taux directeur), aux réglages actuels, dits provisoires.
3. #148 et #223 tranchées.
4. **Dette-2.**
5. #322, réglages a_π et a_I.
6. **λ_e recalé, une seule fois.**
7. Leviers budgétaires, puis levier de cible.

**Pourquoi.** « Taux » d'abord, comme le demande `jeu` ; un seul réglage de la règle de taux et de λ_e, **après** toutes les pièces nouvelles, comme le demande `monnaie`. Trois faits l'appuient :
- Dette-2 ne change presque rien à l'effet du taux directeur : R = 0,18 dans les deux cas (t, 5) ;
- « Taux » seul ne défait pas le calage de λ_e : 2,86 (c, 1) ;
- les critères annoncés pour #322 portent sur une baisse de cible, un choc budgétaire et la profondeur du taux négatif, non sur un usage simple du taux.

**R et la règle de taux.** Au statu quo, R ne dépend pas des réglages de #322 (c, 5). Avec « Taux », **ce n'est pas établi** : deux réglages seulement sont versés, 0,74 au réglage actuel, et une valeur non lisible sous une règle très forte (§ 3.G). C'est une raison de plus de régler #322 après « Taux ».

**Conditions de `monnaie`** (§ 6.6)
- **Borner aussi l'ampleur de la hausse saisie**, pas seulement le taux : avec « Taux », cinq points de plus pendant 12 tours rendent le taux négatif au tour 15, quand la règle reprend la main [S, `monnaie`].
- **« Provisoires » veut dire** : aucun verdict du critère 8 ni aucun calage tiré de la première tranche ; ses scénarios sont rejoués après #322 et λ_e.

**Ce qu'il coûte.** La feuille de route place #322, #148 et #223 avant l'ouverture des leviers, taux compris. Il faut l'amender pour les reporter après la première tranche : décision du mainteneur.

### 5.9 Suites données aux avis

| Point | Réponse de `macro` |
|---|---|
| `monnaie`, 1 : coût de Dette-2 sous-estimé | **Je me range.** Vérifié ; D11 et § 5.7 ajoutés. b̄ graduelle écartée, d'accord avec `monnaie` (§ 6.6) |
| `monnaie`, 2 : « pas de regret » | **Retiré** |
| `monnaie`, 3 : ordre | **Accord** (§ 5.8 et § 6.6), avec ses deux conditions |
| `monnaie`, 4 : D1 et #148 | **Accepté** : un mécanisme, les bornes n'étant qu'une attente. Que l'arrivée soit inchangée sous ce mécanisme reste à mesurer. Les comptes 8 et 9 sur 9 ne sont pas des cas tenus (§ 5.5) |
| `monnaie`, S4 et D5 : #322 | **Corrigé** ; vrai au statu quo, non établi avec « Taux » |
| `monnaie`, 5 (d) : instabilités 13, 15 et 17 | **Accepté**, en tête du § 3 |
| `jeu`, ordre | **Je me range** : « Taux » tranché avant la première tranche |
| `jeu`, corrections des § 3.C, 3.E, 3.G, 3.H, 3.I, 4, D9, T5 et K4 | **Faites** |
| `jeu`, § 7.4 : baisser l'impôt et la dépense ensemble | **Pris en note** : aucune option ne le corrige ; à verser à #89 et #37 |
| `jeu`, § 7.7 : annoncer aussi le creux avant le levier de cible | **Accepté**, au § 5.4 |

## 6. Avis de l'expert consulté

*`monnaie`, 29/12/2026. Avis formé sur les sorties des lots 1 et 2, puis confronté au § 5. Critères et coefficients inchangés (P683).*

**Repères de lecture.** (a) et (t) : comme au § 3. **[S]** : sonde de `monnaie`, hors dépôt, menée après les lots 1 et 2 ; elle ne change aucun verdict et reste à verser dans `outils/` si la décision s'appuie dessus. Elle retrouve les valeurs publiées : Δϱ_L et i_CB d'arrivée, R = 0,18, ratio de sacrifice de 2,8748 à λ_e = 2,5 et de 2,9232 à 2,4.

### 6.1 Position

| Option | Position de `monnaie` |
|---|---|
| Statu quo | Acceptable par défaut, non recommandé. Il dépend plus du taux négatif que Dette-2 |
| Dette-1 | À écarter : 4 (a) manquée |
| **Dette-2** | **D'accord pour déroger, sous les conditions du § 6.4.** Son coût monétaire est sous-estimé au § 5 : elle défait le calage de λ_e |
| Dette-3 | À écarter : deux arrivées |
| Taux | À instruire à part, sous une autre forme (§ 6.2, Q3), et **avant** la fin de #322 |
| Dette-2 + Taux | Meilleure cible à terme ; pas maintenant : 3 (a) manquée, ε contesté |
| Avec Capital | À laisser à #37 |

### 6.2 Réponses aux questions de `macro`

**Q1. Dette brute négative à π\* = 0 : c'est #148, non une limite économique.**
- À E = −3 par la dépense, D_c = −8,3 % du PIB annuel, encaisse +1,8 %, donc B = −6,5 %. L'État a plus que remboursé sa dette, et le modèle n'a pas de ligne pour garder l'excédent. Aucune autre condition n'est violée [S].
- Avec le mécanisme que je préfère à #148 (B = 0, excédent gardé au compte du Trésor), l'arrivée serait la même. Raison, à la main, **non mesurée** : la caisse prélevée réduit les réserves, la banque se refinance d'autant au taux directeur, et la banque centrale reverse ce gain à l'État. Le revenu de l'État et D_c, que lisent la couverture et le rappel, ne changent pas.
- Sans ce motif de refus, Dette-2 tiendrait 8 cas sur 9 et Dette-2 + Taux 9 sur 9 [S]. **Fait publié, non un verdict.** Si #148 retient au contraire un arrêt, l'échec devient définitif.
- L'effet compte aussi à 2 % : à E = −3 par la dépense, la dette brute du statu quo devient négative au tour 350 ; celle de Dette-2 jamais en 720 tours (t, 2).

**Q2. Taux directeur négatif : acceptable pour comparer, pas pour ouvrir le levier.**

| Cas tenus sur 9 au critère 1 (a) [S] | Sans plancher (verdict) | Plancher à −0,75 % | Plancher à 0 |
|---|---|---|---|
| Statu quo | 0 | 0 | 0 |
| Dette-2 | 6 | 4 | 4 |
| Dette-2 + Taux | 7 | 6 | 5 |

- À 2 %, « les trois leviers tiennent » dépend donc de #223 pour deux d'entre eux. À E = −3 par la dépense, i_CB = −1,53 % et le taux des dépôts −2,53 %, sans billets pour y échapper.
- **Un plancher ne ferait pas que ralentir : il supprimerait l'arrivée.** À cible donnée, la fermeture n'a qu'une racine ; si le taux ne peut l'atteindre, aucun autre état stationnaire ne la remplace. G. Eggertsson et M. Woodford (2003, version de conférence, lue, p. 24) l'écrivent pour leur modèle : la cible est hors d'atteinte quand le taux réel naturel est inférieur à −π\*.
- Dette-2 réduit cette dépendance. À 2 %, l'arrivée passe sous zéro à E = −1,87 (dépense), contre −1,07 au statu quo. À π\* = 0, elle y passe dès −0,65.

**Q3. ε : une source partielle sur l'effet durable, et une forme sans domaine.**
- *Source.* Elmendorf (1996), déjà citée, relue. P. 10 : à long terme, c'est le **stock de richesse** qui compte, l'objet même de ν. P. 33 : il rapporte des élasticités d'état stationnaire de l'épargne, au taux de 4 %, de 2,38 (Summers, 1981) et de 0,41 à 2,97 (Evans, 1983). Divisées par 0,04, elles donnent, en régime permanent, **ε ≈ 10 à 74** (calcul de `monnaie`). P. 37-38 : infini pour des ménages à horizon infini. Summers et Evans n'ont pas été lus. Ce sont des résultats de modèles, **contestés**.
- *Conséquence.* L'effet durable vaudrait 4 à 30 fois le centre de 2,5, qui est calé sur le court terme. **Un seul ε ne peut pas tenir les deux** : à ε = 10, la consommation baisserait dès l'impact de 4,4 % du revenu par point de taux, contre 1 à 2 dans la source. Il faut deux coefficients, l'effet durable passant par un taux lissé : un état et une vitesse de plus.
- *Pistes, seulement repérées, non lues* : A. Auclert et al. (NBER w29161, 2021), sur la demande d'actifs ; K. Jakobsen et al. (*QJE*), dont un extrait donne une élasticité de long terme de la richesse de 0,77 à 1,15 au rendement net. Sites inaccessibles depuis la session.
- *Forme sans domaine borné.* Faire porter le taux sur la richesse détenue, non sur la cible : dans H4, remplacer V\*(ν_t) − V par **V\*(ν_H) − e^{−ε(ϱ_D − ϱ̄_D)}·V**. Par l'algèbre, contrôlée sur H3 et H4 [S] : même arrivée, même effet au premier ordre à la référence, et arrivée identique à λ_H × 0,5 et × 2. La seule condition restante est ν_H λ_H < 1, déjà exigée. 3 (a) serait tenue par construction. À juger dans un **nouvel** essai (P262).

**Q4. M40 et C14 : M40 suffit pour instruire, pas pour adopter.**
- C14 demande un signe faux ou une boucle instable. Ni l'un ni l'autre n'est constaté : gain statique de −0,32, rayon inférieur à 1 (t, 1). C14 n'est pas déclenchée.
- Le motif d'adoption serait un fait que C14 n'avait pas prévu : **le signe est juste, mais l'ampleur est trop faible** (R = 0,18). Je propose d'ajouter à C14 : « ou R hors du repère du critère 8, une fois ce critère adopté comme exigence du J4 ».
- L'ordre de recours de C14 plaçait les ménages en dernier. Neutraliser le canal rentier ne suffirait pas : la consommation ne monte que de 0,11 % au tour 12 (t, 5). Même effacée en entier, le rapport sur la production resterait sous 0,3 (à la main, effets induits exclus).

**Q5. Non : #322 ne peut pas amener R dans le repère.**
- Sur a_π de 0,125 à 1,45 et a_I de 0,0625 à 1 par an, soit 25 couples, **R reste entre 0,178 et 0,182** au statu quo ; de 0,180 à 0,183 sous Dette-2, sur trois couples [S].
- Raison : une règle plus forte amortit l'effet du taux et celui de la dépense dans la même proportion. R mesure la force du canal du taux, non celle de la règle.
- Les réserves S4 et D5 citent donc #322 à tort. Restent « Taux », ou une autre sensibilité de l'investissement (#318, non mesurée ici).

**Q6. Critère 5 (d) : d'accord avec `macro`, avec trois précisions.**
- *Instabilité 13* (élasticité à référence mobile), non citée au § 3 : « Taux » n'y tombe pas tant que ϱ̄_D reste figée. La recalculer en cours de partie la réintroduirait.
- *Instabilité 15* (un plafond produit un cycle) : un plancher de #223 serait actif **à l'arrivée** sous forte rigueur, ce qu'exclut le critère 18 (c) de la fiche 8.
- *Instabilité 17* : la conclusion vaut parce que « Taux » lit la cible. Si #263 fait lire autre chose aux ménages, elle est à refaire.

### 6.3 Désaccords avec le § 5

**1. Le coût de Dette-2 est sous-estimé : elle défait le calage de λ_e (M37, M38).** Le § 5 ne cite le coût de désinflation que pour « Taux ». Or b̄(π\*) baisse avec la cible. De 2 à 1 %, elle passe de 0,354 à 0,289 année de production potentielle : l'impôt monte aussitôt de 0,33 point, au moment même de la désinflation.

| Coût d'une baisse d'un point de la cible, SR_Y^Ball, π̄₀ = 2 %, lecture C ; **au plus 2,92 exigé (M37)** [S] | λ_e = 2,5 | λ_e = 2,8 | λ_e = 2,9 | λ_e = 3,0 |
|---|---|---|---|---|
| Statu quo | 2,87 | 2,75 | 2,71 | 2,68 |
| **Dette-2** | **3,08** | 2,95 | 2,90 | 2,88 |
| Dette-2 + Taux | **3,18** | 3,06 | 3,03 | 3,01 |

- La cause est bien la marche de b̄ : à b̄ constante, le ratio reste à 2,84. C'est le prix de 4 (a) « tenue par construction ».
- Une partie de l'écart vient de la date du creux d'inflation, qui passe du pas 363 au pas 95. Le chômage cumulé, lui, ne bouge pas (2,58).
- Suites possibles : recaler λ_e (vers 2,9), ce qui change des résultats publiés ; ou faire rejoindre b̄(π\*) peu à peu, au prix d'un état de plus et d'un nouvel essai. Le mainteneur tranche.

**2. « Coût faible, pas de regret » ne tient donc qu'à cible inchangée.** Au § 5.4, ajouter à la ligne « Dette-2 » : M37 et M38 à rejuger.

**3. Ordre des travaux.** `macro` place « Taux » avant le levier de taux. Je le place **avant la fin de #322** : régler la règle de taux, puis tripler l'effet du taux, obligerait à la régler deux fois. Ordre proposé : #148 et #223 ; Dette-2 ; « Taux » ; #322 ; λ_e recalé **une seule fois** ; leviers du J4.

**4. D1 renvoie d'abord à des bornes ; je le renvoie à un mécanisme** (Q1). Les bornes ne sont qu'une attente.

**Accord sur le reste**, dont : ne pas passer à φ_b = 0,10 au vu du résultat ; ne pas retenir Dette-2 + Taux maintenant ; laisser « Capital » à #37. L'effet de Dette-2 dans la partie est très faible : je la soutiens pour l'arrivée, non pour l'expérience de jeu.

### 6.4 Conditions à porter à la décision, si Dette-2 est retenue

1. **M33, M37 et M38 citées** ; le sort de λ_e décidé avec elles. Mesure versée dans `outils/` avant le code.
2. **#148 tranché avant l'ouverture des leviers**, avec l'effet de chaque branche sur le critère 1 (a).
3. **#223 tranché de même.** D'ici là, rigueur bornée à la plage où i_CB ≥ 0 : à 2 %, E ≥ −1,87 (dépense) et −2,09 (barème) ; à π\* = 0, −0,65 et −0,71.
4. **b̄(π\*) annoncée au joueur** quand il change la cible : changer la cible change l'impôt.
5. **S4 et D5 corrigées** : #322 ne résout pas le poids du taux.

### 6.5 Limites de cet avis

- Non mesurés : le mécanisme de #148, un plancher sur trajectoire, la forme du Q3 dans le moteur, le ratio de sacrifice pour une baisse de plus d'un point (#325).
- Le ratio de sacrifice est mesuré sur 2 600 pas, hors de l'outil publié et sans ses contrôles d'horizon.

### 6.6 Note du 29/12/2026, après lecture des § 5.7 à 5.9

*L'avis ci-dessus n'est pas réécrit. Mesures [S], sans verdict.*

**b̄ graduelle : remède retiré.** Je l'avais proposé au § 6.3 sans le mesurer. `macro` le mesure, et j'ai relancé son script à 0,05, 0,06 et 0,07 par an. Deux raisons de l'écarter :
- il n'allège pas la perte de production sur 120 tours, sauf à être très lent : 3,50 à 0,2 par an et 3,63 à 0,4, contre 3,52 pour une marche immédiate ;
- sa conformité à 0,05 (2,85) tient à un saut de date : à 0,06, le ratio est déjà de 3,16, le creux d'inflation passant du pas 339 au pas 152.

**Recalage de λ_e : accord, une seule fois, après #322.** Le chiffre de 2,9 reste **indicatif** : il vaut pour Dette-2 seule, aux a_π et a_I actuels (3,3 avec « Taux »). La règle de M37 est à rejouer en entier à ce moment-là, et la stabilité (S1) avec elle. Entre le code de Dette-2 et ce recalage, la borne de 2,92 est publiée « non tenue ».

**Ordre des travaux : accord avec celui de `macro` (§ 5.8).** Ma demande de fond y est : « Taux » et Dette-2 avant #322, puis λ_e une fois. Fait qui l'appuie : avant Dette-2, la borne de M37 reste tenue, avec « Taux » (2,86) comme sans (2,87). La première tranche ne défait donc aucun calage. Deux conditions :
1. **Borner aussi l'ampleur de la hausse, pas seulement le taux saisi.** Le taux peut devenir négatif après la hausse, quand la règle reprend la main : avec « Taux », cinq points de plus pendant 12 tours donnent −0,06 % au tour 15. Jusqu'à trois points, pendant 12 ou 60 tours, il reste au-dessus de 1,1 %.
2. **« Provisoires » veut dire** : aucun verdict du critère 8 ni aucun calage tiré de cette tranche ; ses scénarios sont rejoués après #322 et λ_e.

**Correction de Q5.** « R ne dépend pas de #322 » vaut pour le statu quo et Dette-2. Avec « Taux », R reste à 0,74 à a_π divisé par deux, mais passe à 1,02 au coin haut (a_π = 1,45 ; a_I = 1) : le plus grand écart d'inflation y devient un **rebond à la hausse**. C'est une raison de plus de régler #322 après « Taux ». Recaler λ_e à 2,9 ou 3,3 ne change pas R (écart d'au plus 0,001).

**Correction du § 6.3.** « La cause est bien la marche de b̄ » ne vaut que pour Dette-2 seule. Pour Dette-2 + Taux, le ratio dépasse la borne même à b̄ constante (3,27, `macro`).

*[Note du 29/12/2026, `monnaie`. La condition 3 du § 6.4 donne la plage sans taux négatif **à l'arrivée**, sous Dette-2. En chemin, le taux passe sous zéro dès −1,09 point (dépense) et −1,24 (barème) sur 120 tours à 2 % [S]. Voir § 9.1.]*

*[Note du 29/12/2026, `macro`. L'avis de `monnaie` est inséré tel quel. Depuis sa rédaction, `outils/fermeture_complements.py` retrouve ses chiffres sur les cas du critère 1 (a), les planchers, R au statu quo et le ratio de sacrifice, contrôles d'horizon compris : la réserve du § 6.5 sur le ratio de sacrifice est levée. Deux chiffres se lisent autrement. (1) « 3,3 avec "Taux" » (§ 6.6) : la règle de M37 est **non concluante** pour Dette-2 + Taux (§ 5.7). (2) « R passe à 1,02 » (§ 6.6) : cette valeur n'est **pas lisible**, P1 étant manqué. (3) « Sans ce motif de refus, Dette-2 tiendrait 8 cas sur 9 et Dette-2 + Taux 9 sur 9 » (§ 6.2, Q1) : ce compte porte sur la forme fermée prolongée à B < 0, qui n'est pas exactement un état stationnaire des règles en vigueur ; ces cas restent manqués, 6 et 7 sur 9 (§ 5.5, constat d'`audit`).]*

## 7. Avis de `jeu`

*`jeu`, 29/12/2026, après mesure. Avis formé d'abord sur les mesures, puis confronté au § 5. Critères et coefficients inchangés (P683). `jeu` ne juge pas la justesse économique.*

**Chiffres.** (a, n) et (t, n) : sorties citées en tête du § 3. **(s)** : sondes de `jeu` du 29/12/2026, hors dépôt, qui appellent les fonctions d'`outils/fermeture_trajectoires.py` et retrouvent d'abord ses valeurs (+0,195 % et −0,244 %, critère 7, statu quo). Un chiffre (s) éclaire et ne fonde aucun verdict ; s'il devait motiver la décision, il faudrait d'abord le verser dans l'outil. Une partie dure 60 à 120 tours. Un écart de moins de 0,1 point ne se voit pas à l'affichage. Sauf mention : π\* = 2 %, choc d'un point de PIB.

### 7.1 En bref

- **Pour la partie, une seule pièce change le jeu : « Taux ».** Elle rend un vrai rôle au taux directeur.
- **Dette-2 change surtout la plage des choix possibles**, très peu ce que vit le joueur après un choix d'un point.
- **« Capital » n'est pas prêt** : son coût arrive tard et rien ne l'annonce.
- **Aucune option ne corrige un échange presque gratuit** : baisser l'impôt en baissant d'autant la dépense (§ 7.4).
- **Préférence de `jeu`** : Dette-2 + Taux comme but, pas comme décision d'aujourd'hui. Dérogation pour Dette-2 acceptée, avec un **désaccord sur l'ordre** (§ 7.5).

### 7.2 Option par option

| Option | Ce que le joueur voit | Stratégies | Risque principal | Lisibilité |
|---|---|---|---|---|
| **Statu quo** | Inflation +1,21 au tour 60, +0,84 au tour 120 après une relance par la dépense (t, 3). Un point de taux ne déplace l'inflation que de 0,28 point (t, 5), et la consommation **monte** un peu, de 0,12 % au plus après une hausse d'un an (s) | La dépense perd dans les deux sens sur 120 tours ; seule la baisse d'impôt est un arbitrage (t, 4) | Le taux directeur paraît inutile, et agit à contresens sur la consommation | **à revoir** pour le taux ; lisible pour le budget |
| **Dette-1** | Comme Dette-2, mais changer la cible d'inflation déplace durablement l'impôt et le taux | — | Effet inexplicable | **à revoir** |
| **Dette-2** | Une ligne « rappel de dette », qui n'atteint 0,1 point de PIB qu'au tour 55 (barème) ou 72 (dépense) (s) ; 0,18 à 0,20 au tour 120 (t, 3) | Comme le statu quo ; la rigueur par la dépense devient un arbitrage (t, 4) | Réponse presque imperceptible à un point d'effort | **lisible**, sous les conditions du § 7.6 |
| **Dette-3** | Deux arrivées possibles sans aucun choix (a, 1) | — | Impossible à expliquer | **à revoir** |
| **Taux** | Un point de taux : consommation dès le tour 2, inflation −0,98 point au tour 14, puis **rebond** à +0,81 au tour 26 si la hausse est retirée d'un coup (s) | Le taux devient un vrai choix face au budget (R = 0,74) | Rebond non annoncé ; refus du moteur au bord du domaine | **à clarifier** : le rebond |
| **Capital** | Production −1,00 % au tour 120, contre −0,34 % au statu quo (t, 3) | La relance garde les mêmes mentions | Perte de 13 % à terme, sans signal pendant la partie | **à revoir** : signal absent |
| **Dette-2 + Taux** | Inflation +0,69 au tour 60 et +0,40 au tour 120 (t, 3) | Les deux leviers comptent (R = 0,75) ; aucun taux négatif à E = −1 | Ceux de « Taux » ; rappel un peu plus fort (0,25 au tour 120) | **à clarifier** : le rebond |
| **Dette-2 + Capital** ; **Taux + Capital** ; **les trois** | La première pièce, plus le coût tardif de « Capital » | Celles de la première pièce | Trop de mécanismes à expliquer à la fois | **à revoir** tant que « Capital » l'est |

A et B ne sont pas exécutées à la table T1. Sur leur description : l'écrêtage de A est un mur invisible, et le barème de B bouge sans le joueur. **À ne pas retenir en l'état.**

### 7.3 Réponses aux cinq questions de `macro`

**1. Dette-2 vaut-elle une ligne d'impôt de plus ?** *Oui, mais pas pour son effet sur l'inflation.*
- Cet effet ne dépasse 0,1 point qu'au tour 77 (dépense) ou 60 (barème), et n'atteint jamais 0,2 point (s). L'écart de production ne dépasse pas 0,07 %.
- Son intérêt est la **plage** : à 2 %, la relance admise passe de +2,1 ou +2,2 points à +3. La rigueur possible sans taux négatif à l'arrivée passe de −1,1 à −1,9 (dépense) ou −2,1 (barème) (a, 1).
- Pour de grands choix, la ligne se voit : à E = +3, le rappel passe 0,1 point au tour 29 (dépense) ou 16 (barème), et vaut 0,50 ou 0,58 au tour 120 (s).
- **Réserve** : la rigueur de −3 points « a une arrivée », mais elle n'est pas jouable pour autant. Le taux directeur tombe à −5,1 % pendant la partie, et il est négatif 104 tours sur 120 (dépense) (s). Cela dépend de #223.

**2. Les sauts de 0,80 à 1,06 point à la reprise sont-ils acceptables ?** *Ces valeurs n'arrivent pas dans une partie. Celles d'une partie sont acceptables si elles sont annoncées.*
- 0,80 et 1,06 supposent un rappel suspendu **jusqu'à l'arrivée**, bien après la partie.
- Rappel suspendu dès le tour 1, repris au tour 120 (s, approché par la dette sur PIB) : 0,20 à 0,23 point sous Dette-2, 0,29 à 0,31 avec « Taux ». Pour trois points d'effort : 0,56 à 0,64, et 0,84 à 0,90.
- **Le vrai problème est la suspension elle-même** : elle ramène au statu quo, donc à sa plage plus étroite. Une relance de +3 points admise sous Dette-2 n'a plus d'arrivée admise une fois le rappel suspendu. Et suspendre toute la partie donne le statu quo : après une baisse d'impôt, +0,14 % de consommation cumulée pour 0,11 point d'inflation moyenne en plus (t, 4). Le joueur sera tenté.
- **Avis** : pas de levier de suspension à la première version. S'il vient, les bornes du statu quo s'appliquent tant que le rappel est suspendu, et le saut de reprise est affiché en continu.

**3. La relance par la dépense « perdante » partout est-elle un choix jouable ?** *Oui à court terme, ou comme riposte maintenue ; non comme programme de dix ans lancé à l'équilibre.*
- La mention tient à la fenêtre. Sur les tours 1 à 12, 1 à 36 ou 1 à 60, la même relance est un arbitrage dans les six configurations sondées, avec les mêmes seuils (s). Défaite au tour 36, elle redevient perdante sur 120 tours.
- Le critère part d'une économie à l'équilibre, où toute action éloigne l'inflation de sa cible. Or une relance sert à répondre à un creux. Dans une économie déprimée, une dépense maintenue rapproche l'inflation de la cible : arbitrage, au statu quo comme sous Dette-2 et « Taux » (s, un seul type de creux essayé). Limitée à 12 ou 24 tours, la riposte ne donne rien de net sur 120 tours, et celle de 24 tours perd sous « Taux ».
- La dépense publique n'apporte rien d'autre au joueur : ni service visible, ni offre (#37). C'est la vraie faiblesse, et aucune option ne la touche.
- **La mention publiée reste « perdant »** ; `jeu` ne demande pas de la déplacer. Le J4 devrait juger la dépense aussi depuis un creux (critère à écrire avant l'essai).
- **À dire au mainteneur** : quand il a validé les critères, la fiche annonçait « arbitrage » au statu quo. La remesure dit « perdant », à 0,195 % pour un seuil de 0,2 %. Au statu quo, la mention tient donc à un cheveu. Sous les options, l'écart est net : 0,15 % sous Dette-2, 0,11 % sous « Taux », 0,07 % avec les deux (t, 4).

**4. Sous « Taux », −1,1 % de consommation au tour 2 : lisible ou brutal ?** *Lisible à la hausse, brutal au retrait.*
- **Lisible** : bon signe, un tour de délai, effet proportionné. Un quart de point donne −0,28 % (s). La production suit au tour 3 et l'inflation culmine au tour 14 : le joueur peut raconter l'enchaînement.
- **Brutal** : la consommation descend à −1,34 % au tour 4, puis bondit à +1,33 % au tour 16, après le retrait. L'inflation passe de −0,98 à +0,81 point. Au tour 36, les prix n'ont baissé que de 0,27 %, contre 0,18 % au statu quo (t, 5).
- **Donc R = 0,74 dit la force du choc, pas celle du résultat** : le pic est 3,5 fois plus fort qu'au statu quo, l'effet sur les prix au tour 36 seulement 1,5 fois. Le verdict du critère 8 ne change pas.
- **Ce rebond peut devenir du bon jeu** : retirer la hausse par quarts de point, tous les trois ou six tours, le ramène de +0,81 à +0,56 ou +0,29 point (s). C'est un savoir-faire que le joueur peut apprendre, si on le lui montre.

**5. Un coût de « Capital » qui n'arrive qu'après la partie a-t-il un intérêt ?** *Pas en l'état.*
- « Après la partie » est un peu trop fort : la production passe durablement sous −0,5 % au tour 84 (dépense) ou 99 (barème), ce que le statu quo ne fait jamais (s). Le coût apparaît dans le dernier tiers.
- Mais il ne change pas la décision : la baisse d'impôt laisse encore +1,08 % de consommation cumulée (t, 4). Le gros de la perte vient après.
- **Il en aurait un avec deux choses absentes aujourd'hui** : un indicateur précoce (production possible dans dix ans au rythme d'investissement actuel), et une fin de partie qui compte l'économie laissée derrière soi. Sans elles, c'est un piège sans signal.
- Un point fort à garder pour #37 : c'est la seule pièce où un choix défait laisse une trace nette, −0,57 % de production au tour 120, contre −0,15 % au statu quo (t, 3).

### 7.4 Ce qu'aucune option ne corrige

Le critère 7 juge un levier à la fois. `jeu` a sondé l'échange **sans effort net** : un point de dépense en moins, un point d'impôt en moins (s, hors critères, sans verdict).

| Configuration | Consommation cumulée, tours 1 à 120 | Production cumulée | Écart moyen d'inflation, tours 13 à 120 |
|---|---|---|---|
| Statu quo | +1,41 % | +0,01 % | 0,11 point |
| Dette-2 | +1,38 % | 0,00 % | 0,12 point |
| Taux | +1,45 % | 0,00 % | 0,06 point |
| Dette-2 + Taux | +1,44 % | 0,00 % | 0,07 point |
| Capital | +1,45 % | +0,05 % | 0,11 point |

Avec les seuils du critère 7, cet échange serait « gratuit » dans les huit configurations sondées. Il a un prix au début : production −0,46 % au tour 12 au statu quo, dette +0,4 à +0,5 point de PIB. Le gain, lui, est durable. Avec la règle proposée dans #89, qui compte la dette, l'échange ne serait pas « dominant » : le classement dépend donc de la règle, à fixer avant l'essai. **La cause est la même qu'à la question 3 : la dépense publique ne sert à rien de visible.** Le remède est chez #37, la mesure chez #89.

### 7.5 Position sur la recommandation de `macro`

| Point du § 5 | Position de `jeu` |
|---|---|
| Déroger pour Dette-2 | **Accord, avec réserve.** Motif ludique : la plage. L'effet d'un point d'effort est presque invisible ; ne pas la présenter comme un progrès de la partie |
| Ne pas retenir Dette-2 + Taux aujourd'hui | **Accord.** Une exigence de plus manquée, un coefficient contesté, et un rebond qu'aucun critère ne lit |
| Instruire « Taux » à part, « puis » | **Désaccord sur l'ordre.** La première tranche du J4, indicative, est le taux directeur (`docs/feuille-de-route.md`, § 2). Dette-2 n'y apporte rien : R reste à 0,18. C'est « Taux », ou un autre remède, qui doit être tranché **avant cette tranche** ; Dette-2 peut attendre les leviers budgétaires |
| Laisser « Capital » à #37 | **Accord** |
| φ_b = 0,10 (§ 5.5) | **Accord pour ne pas le retenir** : ce serait choisir d'après le résultat |
| Lectures de 3 (a) et 5 (a) (§ 5.5) | Sans objet pour le joueur ; `jeu` ne se prononce pas |
| Règle qui ramène la dette à b̄(π\*) (§ 5.5) | **Réservé** : si l'impôt annule vite la relance, le levier budgétaire perd son sens |
| K4, « le coût arrive après la partie » | **À nuancer** : dernier tiers de la partie (question 5) |
| D9 et T5, sauts de 0,80 et 1,06 | **À préciser** : valeurs à l'arrivée, non dans une partie (question 2) |

**Préférence de `jeu`, distincte de celle de `macro`** : Dette-2 + Taux comme but, atteint en deux décisions. Si « Taux » échoue à son instruction, il faudra un autre moyen de donner du poids au taux, ou déclarer au joueur que ce levier est faible. **Si une seule pièce devait entrer dans le jeu, `jeu` choisirait « Taux », pas Dette-2.**

### 7.6 Conditions demandées au § 9

**Si Dette-2 est retenue**
1. Ligne d'impôt propre, « rappel de dette », distincte de la couverture ; barème du joueur inchangé.
2. Montant du tour suivant annoncé ; b̄ et φ_b affichés.
3. Pas de levier de suspension à la première version ; sinon, deux valeurs et jamais un curseur, bornes du statu quo pendant la suspension, saut de reprise affiché en continu.
4. Bornes des leviers affichées par cible d'inflation, avec leur motif. Côté rigueur, la borne attend la décision de #223.
5. Avant d'ouvrir le levier de cible : relever la cible de 2 à 3 % baisse aussitôt l'impôt de 0,26 point (t, 8). À annoncer, ou à étaler.

**Pour l'instruction de « Taux »**, critères à écrire avant l'essai
1. Le rebond après le retrait, brusque et graduel : inflation et consommation.
2. L'effet sur le niveau des prix au tour 36, à côté de R, qui ne lit qu'un pic.
3. Une forme sans refus du moteur, ou un avertissement avant le bord.

**Quelle que soit la décision**
1. Avertir avant la sortie du domaine, pas seulement arrêter (#321).
2. Ajouter à #89 l'échange du § 7.4.
3. Dire au joueur, tant que #37 est ouverte, que la dépense publique n'a qu'un effet de demande.

**Non mesuré par `jeu`** : autres cibles que 2 % en trajectoire ; transferts ; creux d'une autre origine qu'une hausse d'impôt ; saut de reprise calculé par une trajectoire où le rappel revient réellement.

### 7.7 Note du 29/12/2026, après la révision du § 5

*L'avis ci-dessus n'est pas réécrit. Il répondait à la première version du § 5 ; `macro` a depuis repris les corrections et l'ordre demandés (§ 5.9). Chiffres [S] : sondes de `macro` et de `monnaie`, lues et non relancées par `jeu`.*

**Fait nouveau : sous Dette-2, baisser la cible d'inflation coûte plus (§ 5.7).** Pour une baisse de 2 à 1 % :

| Ce que verrait le joueur [S, `macro`] | Statu quo | Dette-2 | Taux | Dette-2 + Taux |
|---|---|---|---|---|
| Creux de production, et sa date approchée | −0,50 %, tour 38 | −0,67 %, tour 21 | −0,64 %, tour 10 | −0,94 %, tour 9 |
| Production perdue, tours 1 à 120, en % d'une année | 2,98 | 3,52 | 2,93 | 3,35 |

- **La position ne change pas** : dérogation acceptée pour Dette-2, « Taux » tranché d'abord. Les leviers budgétaires s'ouvrent à cible fixe ; ce coût n'apparaît qu'avec le levier de cible.
- **Une phrase est à limiter** : « Dette-2 change très peu ce que vit le joueur » (§ 7.1) ne vaut que pour un choix budgétaire d'un point. Pour une baisse de cible, l'effet se voit : creux plus profond et plus tôt.
- **Recaler λ_e ne suffit pas pour le joueur.** À 2,9, le ratio repasse sous 2,92, mais le creux reste à −0,66 % [S, `macro`]. Le calage respecte la borne ; il n'efface pas le choc d'impôt.
- **Condition 5 du § 7.6, précisée** : avant d'ouvrir le levier de cible, afficher le changement d'impôt **et** le creux attendu. L'étalement n'est plus demandé : il adoucit le creux (−0,53 % à 0,1 par an), mais le ratio reste au-dessus de la borne (3,17) et il ajoute un état.
- **La préférence pour « Taux » en sort renforcée** : seule, elle reste sous la borne (2,86). Le but « Dette-2 + Taux » garde un prix de plus : le creux le plus profond des quatre.
- Les chiffres du § 7 sont mesurés à λ_e = 2,5. Ils seront à remesurer après un recalage.

*[Note du 29/12/2026, `macro`. L'avis de `jeu` est inséré tel quel. Le tableau du § 7.7 est désormais retrouvé par `outils/fermeture_complements.py` (section 1). Les autres chiffres (s) ou [S] des § 7.2 à 7.7 restent des sondes hors dépôt. Le « désaccord sur l'ordre » des § 7.1 et § 7.5 est levé (§ 5.8). La relance du critère 1 (a) sans le motif B < 0 (§ 5.5) ne touche aucun chiffre de cet avis.]*

## 8. Décision du mainteneur

*Consignée par `architect` le 29/12/2026. Réponses données à l'outil de questions de la session, rapportées par elle et citées par leur libellé.*

- **Numéro** : **M53** (`docs/feuille-de-route.md`, § 4), citant **M33**, **M37** et **M38**. Deux réponses l'accompagnent : **P688** (coût de désinflation) et **P689** (ordre des travaux).
- **Date** : 29/12/2026.
- **Option retenue** : « **Dette-2 (Recommended)** », φ_b = 0,05 par an, b̄(π\*) fonction déclarée de la cible (§ 3.0.1.1, § 3.0.2). L'impôt des ménages reçoit un rappel de dette, **en plus** de la couverture des intérêts, qui reste entière (φ = 1).
- **C'est une dérogation.** Aucune option n'est recommandable au sens du § 2. Dette-2 **manque l'exigence 1 (a)** : 6 cas tenus sur 9 (§ 3.E). Le mainteneur accepte ce défaut par décision ; le verdict reste « non tenue », et aucun critère, seuil ni coefficient ne bouge (P683). Les trois cas manqués :

| Cible | Choix permanent | Limite, en points de PIB | Motif |
|---|---|---|---|
| 0 % | rigueur par la dépense | −2,33, pour −3 exigé | dette publique brute négative (#148) |
| 0 % | rigueur par le barème | −2,35, pour −3 exigé | *idem* |
| 10 % | baisse du barème | +2,987, pour +3 exigé | écart de taux de plus de 10 points |

- **Ce que M53 change aux décisions citées**
  - **M33** : la règle budgétaire n'est plus « sans cible de dette » ; E3 reçoit T^rap. Le reste de M33 est maintenu : couverture intégrale, assiette Y^HS, dépense indexée sur le potentiel. M33 décrit le moteur tant que Dette-2 n'est pas codée.
  - **M37 et M38** : inchangées. Leur borne de 2,92 sera dépassée une fois Dette-2 codée (3,08 à λ_e = 2,5) ; suite en P688.
- **Motifs.** Le mainteneur retient la recommandation commune de `macro` (§ 5.2), de `monnaie` (§ 6.1) et de `jeu` (§ 7.5), sans autre motif rapporté.
- **Coût de désinflation (P688)** : « **Recalibrer à la fin (Recommended)** ». λ_e sera ajusté **une seule fois, après #322**, en rejouant toute la règle de M37 et la stabilité. **Aucune valeur n'est fixée** ; le 2,9 du § 5.7 est indicatif. Du code de Dette-2 jusqu'à ce recalage, la borne est publiée « non tenue ». Le visa se donne au moment du changement, au vu du tableau mesuré (P667).
- **Ordre des travaux (P689)** : « **Ouvrir le taux tôt (Recommended)** », ordre du § 5.8, repris au § 9.
- **Conditions et réserves** : celles des § 5.4, 6.4, 6.6, 7.6 et 7.7 ; réserves D1 à D12 du § 5.3. **Coût d'un choix « gratuit » après la partie** (critère 7, D6 ; mention exigée par le § 2) : il viendra de #37, et se mesurera avec #89.

> **Annotation du 02/01/2027** (`architect` ; **P783**, dérogeant à M53 ; #347, #351). Avec ζ = 3 (P780, tableau prédit visé par P782), le critère 6 (a) du § 11 passera de « tenu » à « **non tenu** » : trois des six cas acceptés par M53 sont manqués, la rigueur durable par la dépense à 2 et 10 % de cible et par le barème à 2 % (fiche T1, § 9.5 et § 9.6). Le mainteneur pose la table et fait publier l'échec. Critère, seuil, borne C51, φ_b et η_D ne bougent pas ; les verdicts du § 11.7, à ζ = 8, restent publiés. La fermeture budgétaire est instruite à part, avant les leviers budgétaires (branche 8).

**Ce qui est écarté, et pourquoi**

| Écarté | Motif |
|---|---|
| Garder la règle actuelle (M33 seule) | Aucun des neuf cas du critère 1 (a) n'est tenu ; pour un point de PIB, le taux d'arrivée bouge près de deux fois plus que sous Dette-2 (à 2 %) |
| Dette-2 + Taux, maintenant | Manque aussi 3 (a) ; ε contesté ; rebond qu'aucun critère ne lit. « Taux » n'est **pas rejetée** : elle s'instruit à part (#337) |
| Dette-1 | 4 (a) manquée : le taux neutre dépend de la cible d'inflation |
| Dette-3 | Deux arrivées dès E = 0 |
| « Capital », seule ou combinée | Ampleur sans source ; critère 5 (a) non mesurable pour « Capital » seule, lecture maintenue (P690). Laissée à #37 |
| φ_b = 0,10 | Ce serait choisir le coefficient d'après le résultat (P683) |
| Recaler λ_e dès le code de Dette-2 | Il faudrait le refaire après #322 |
| Accepter pour de bon le dépassement de 2,92 | Écarté par le mainteneur au profit d'un recalage (P688) |
| b̄ qui rejoint peu à peu sa valeur | Un état et une vitesse de plus ; conformité due à un saut de date (§ 5.7) |
| Tout régler avant d'ouvrir un levier | Écarté par le mainteneur (P689) |

**Lien avec l'option D de la fiche 9, écartée par M33.** Dette-2 en reprend la forme, avec une dette visée qui dépend de la cible et l'assiette de M33.
- *Stabilité.* Seule la variante de D **sans** couverture était instable (maquette, π\* = 10 %, φ_b = 0,1 ; fiche 9, § 3.D). Ici la couverture reste, et la stabilité est tenue sur la grille G et pour φ_b de 0,025 à 0,10 (§ 3.E ; critère 5).
- *Dépendance du taux neutre à la cible*, motif d'écart de D (fiche 9, § 8, annotation du 25/12/2026) : ramenée sous celle de la règle actuelle par b̄(π\*) (étendue de 0,28 point contre 0,38 ; critère 4 (a), tenu par construction).
- *Arrivée qui dépend de φ_b* : ce défaut **demeure**, déclaré (critère 3 (c), D3).

## 9. Conséquences de la décision

*Rédigé par `architect` le 29/12/2026, d'après les § 3.0.1.1, 5.4, 5.8, 6.4, 6.6 et 7.6. **Rien ne change dans `src/` sur cette branche.***

### 9.1 Ordre des travaux (P689)

| Rang | Travail | Issue | Avant de commencer |
|---|---|---|---|
| 1 | Trancher « Taux », et la coder si elle est retenue | #337 | critères validés par le mainteneur ; #263 instruite avant ou avec, « Taux » lisant la cible (proposé par `architect` ; § 6.2, Q6) |
| 2 | Première tranche du J4 : levier de taux directeur, réglages actuels dits **provisoires** | #56 ; #323 | borne sur le taux saisi **et** sur l'ampleur de la hausse |
| 3 | Trancher les titres publics négatifs et le taux négatif | #148 ; #223 | — |
| 4 | Coder Dette-2 | #338 | source de ζ relue (D7) |
| 5 | Régler ensemble a_π et a_I | #322 | toutes les pièces retenues dans le moteur |
| 6 | Recaler λ_e, une seule fois (P688) | #322 | règle de M37 rejouée en entier, stabilité comprise ; visa |
| 7 | Ouvrir les leviers budgétaires, puis le levier de cible | #321, #89, #269 ; puis #54, #80, #325 | rangs 3 à 6 faits ; arrêt de #321 en place |

- **« Provisoires »** : aucun verdict du critère 8 ni aucun calage n'est tiré de la première tranche ; ses scénarios sont rejoués après les rangs 5 et 6.
- **Rigueur sans taux négatif à l'arrivée.** Sous M33, donc jusqu'au code de Dette-2 : à 2 %, −1,07 point (dépense) et −1,13 (barème) ; à 0 %, −0,34 et −0,35. Sous Dette-2 : −1,87 et −2,09 ; −0,65 et −0,71 (`uv run python outils/fermeture_budgetaire.py`, section 1). Les leviers budgétaires ne s'ouvrant qu'au rang 7, ces bornes ne servent d'ici là qu'aux essais ; ensuite, la décision sur #223 les remplace. Ces bornes n'empêchent pas un taux négatif en chemin : sur 120 tours et à 2 %, la rigueur sans taux négatif s'arrête à −0,99 (dépense) et −1,09 (barème) sous M33, à −1,09 et −1,24 sous Dette-2 [S, `monnaie`].
- **Reste à placer par le mainteneur** : la calibration restante (#318), que M41 veut avant les premiers scénarios du J4 et que l'ordre retenu ne cite pas (feuille de route, § 4, points ouverts).

### 9.2 Ce que #338 aura à faire

- **Équations** : E3 modifiée ; une équation nouvelle, T^rap, label proposé `eq:finances_publiques-rappel-dette`, posé avec le code. E12, l'assiette, est inchangée (F1).
- **Paramètres** : φ_b = 0,05 par an, taux de flux, « choix de conception » (P208). b̄(π\*) n'est pas un paramètre : fonction déclarée de la cible, aux leviers de **référence**, jamais relue après un choc.
- **Demanderaient une nouvelle décision du mainteneur** : une autre valeur de φ_b (motif indépendant et nouvel essai, § 5.5), une autre fonction b̄, un rappel qui remplace la couverture. Pas de levier de suspension à la première version (§ 7.6).
- *[Annotation du 01/01/2027 (`architect` ; P756, P757).]* Leviers de référence complétés : τ_F = 0, avec τ_H = 25 % et θ_Tr = 0. « Point de forme à régler », ci-dessous, réglé : b̄ est calculée à l'ouverture de chaque tour, par une formule unique dans un module commun au moteur et à l'état initial (ADR 0014 et 0015, annotations du 01/01/2027). De la restitution, seule une phrase du rapport est faite avec le code ; le reste va en branche 7 (P758).
- *[Annotation du 01/01/2027 (`architect` ; #338).]* **Deux** équations nouvelles, et non une : le rappel, `eq:finances_publiques-rappel-dette`, et la dette visée, `eq:moteur-dette-visee`, chacune avec sa balise (ADR 0014, annotation du 01/01/2027, points 4 et 7). Les « critères 1 à 10 » cités plus bas sont remplacés par les treize du § 11 (P759).
- **Interfaces** : lectures d'ouverture en phase 2, ligne 7 en phase 6 ; aucune ligne de flux, aucun état, aucune phase de plus. Le rappel est placé **avant** le plafond de E6 (D10).
- **Point de forme à régler avant le code** (`architect`) : où calculer b̄(π\*). Sa forme fermée est dans `src/nations/scenarios/stationnaire.py`, qu'un bloc n'importe pas (ADR 0002) ; il faut éviter une seconde écriture de la même formule.
- **Tests** : critères 1 à 10 de #338, à valider par le mainteneur avant le code.
- **Spécification** : l'encadré « section proposée » du rappel est posé sur la présente branche ; #338 le remplace par l'équation numérotée. Puis `sec:finances_publiques` (impôt, état d'arrivée, plage des leviers), `sec:calibration`, `sec:ecartees`, table des symboles ; `docwriter`, sur la branche du code.
- **Restitution** : ligne « rappel de dette » distincte, montant du tour suivant annoncé, bornes par cible avec leur motif ; avant le levier de cible, changement d'impôt et creux de production annoncés.
- **Résultats** : état de référence sans choc inchangé ; trajectoires sous choc, coût de désinflation, plage des leviers et références de l'état perturbé modifiés, sous visa.

### 9.3 Issues

- **Créées à la suite de cette fiche (P691)** : #337 et #338.
- **Commentées** : #89, #148, #223, #321 et #322.
- **#317** : terminée avec cette fiche. La question est tranchée, le code a son issue, et les défauts restants sont suivis par #37, #56, #89, #148, #223, #269, #321 et #322.

## 11. Critères de #338, écrits avant l'essai

*`macro`, 01/01/2027, avant tout code du rappel. **Statut : validés par le mainteneur le 01/01/2027, liste fermée (P262 ; P759 à P762).** Ils remplacent le tableau du corps de #338. Les avis de `monnaie` et de `jeu` du même jour y sont reportés. Décisions d'appui : M53, M54, M57, P755 à P758 ; forme du code : ADR 0014 et 0015, annotations du 01/01/2027.*

*Aucune mesure nouvelle du rappel n'a été faite pour les écrire. Les valeurs « déjà connues » viennent d'outils du dépôt relancés le 01/01/2027 : **(PT)** `outils/poids_du_taux.py`, configuration S0 × V3 × Dette-2 (sortie SHA-256 `5a755a00…`) ; **(FB)** `outils/fermeture_budgetaire.py`, configuration « Dette-2 + Taux » ; ou de sondes hors dépôt, notées **[S]**.*

### 11.1 Conventions

- **Configuration, sauf mention** : moteur assemblé, tables en vigueur (ζ = 8, « contestée », P755 ; η_D = 2,5 ; λ_e = 2,5 ; a_π = 0,5 ; a_I = 0,25 ; φ = 1 ; n_a = 12 ; ν_G = 1,15), φ_b = 0,05 par an, π\* = 2 %, graine 0, départ de l'état initial résolu. Écarts au contrôle apparié de même configuration. Tour n = pas n − 1.
- **E** : effort net permanent, en points de PIB, défini au § 2. E > 0 est une relance.
- **Dénominateur commun** : |x − x attendu| / max(|x attendu| ; 0,01), pour toutes les séries, montants compris (P710, P714). Une grandeur nulle par construction se juge en absolu (P66). Sont déclarées nulles ici, avant l'essai, à l'état de référence : T^rap, T^cou, E^CB, réserves, B_H et B_CB.
- **Exigence ou mesure.** Exigence manquée : verdict « non tenue » publié (P134), aucun seuil déplacé, **arrêt et retour au mainteneur** (feuille de route, § 1). Mesure : la valeur est publiée ; un écart à l'attendu s'explique avant le visa, il n'arrête rien.
- **« Non mesurable »** n'est ni « tenu » ni « manqué », et revient au mainteneur pour une exigence. Un choc qui n'a pas eu lieu fait refuser l'essai (M48).
- **Outil nouveau** : `outils/rappel_de_dette.py`, **à écrire** avec le code, sur le modèle d'`outils/epargne_et_borne_du_taux.py`. Il mesure le moteur réel. Les outils des fiches T2 et T3 restent à φ_b = 0 (ADR 0015, point 9) et ne disent donc rien du moteur après le code.

### 11.2 Les critères

| N° | En une phrase | Nature |
|---|---|---|
| 1 | Sans choc, rien ne bouge, même si le pays ne part pas des réglages de référence | exigence |
| 2 | Le moteur fait ce que la fiche a mesuré, et rien d'autre ne change | exigence |
| 3 | L'économie reste stable | exigence |
| 4 | Elle arrive où le calcul le dit, quelles que soient les vitesses | exigence |
| 5 | Elle revient d'un petit écart au départ | exigence |
| 6 | Les choix budgétaires d'usage gardent une arrivée | exigence (a), (b) ; mesure (c) |
| 7 | Les transferts marchent aussi | exigence |
| 8 | Coût d'une désinflation | mesure, borne publiée « non tenue » |
| 9 | Plages des leviers | mesure, publication exigée |
| 10 | Spécification, comptes et temps de calcul | exigence |
| 11 | La dette visée suit la cible d'inflation, et elle seule | exigence |
| 12 | Le rappel reste continu quand l'État n'a plus de dette | exigence |
| 13 | Ce que le joueur voit du rappel | mesure |

#### Critère 1. État sans choc — exigence

- **(a) État de référence.** π\* ∈ {0 ; 2 ; 10 %}, 720 pas.
  - Chaque grandeur d'A2 du test zéro : |x_t/x̄ − 1| ≤ 1e−12, x̄ étant la valeur résolue portée sur le sentier. Grandeurs nulles : ≤ 1e−12 en absolu, rapportées au PIB nominal du pas pour un flux, à S^CB pour E^CB et les réserves.
  - État initial résolu et θ_G : égaux à ceux d'avant le code à 1e−12 près ; attendu, identiques au bit.
  - Test zéro tenu à ses propres seuils, inchangés (1e−9 pour A2). Le seuil de 1e−12 se lit sur les valeurs qu'il publie.
- **(b) Départ hors référence.** π\* = 2 %, 720 pas, un seul réglage changé, θ_G résolue : τ_H = 22 % ; θ_Tr = 2 % ; τ_F = 10 %.
  - Rappel non nul : |T^rap|/PIB ≥ 1e−4 au tour 1, de signe +, + et − respectivement.
  - État quand même stationnaire : A2 tenu à 1e−9, seuil du test zéro.
- **Commandes** : `uv run pytest -q tests/invariants/test_zero.py` ; `uv run python outils/regenerer_references.py --comparer tests/references/test_zero.json` et `--controler-script` ; (b) : outil nouveau.
- **Déjà connu** : (a) maquette de la fiche, écart d'au plus 1,6e−14 (§ 3) ; écart actuel d'au plus 2,0e−13, sur r̂\* à 10 % [S, `architect`]. (b) Sans rappel, la dette consolidée de ces trois pays vaut 0,383, 0,376 et 0,331 année de production potentielle, pour 0,354 visés : d'où les signes.
- **Si manqué** : arrêt. Un écart en (b) seul désigne l'état initial, non la règle au pas.

#### Critère 2. Fidélité à la fiche — exigence

- **(a) Trajectoires.** Neuf essais de 120 tours : contrôle ; dépense, E = ±1 ; barème, E = ±1 ; taux, ±1 point aux tours 1 à 12 ; cible, ±1 point dès le tour 1. Le moteur réel rend les séries de S0 × V3 × Dette-2 à 1e−12 près, dénominateur commun, sur toutes les séries communes. T^rap est comparé à celui de la composition.
  - *Pour la marche de cible*, la composition doit recevoir b̄(π\*) du tour (argument `dette_visee` d'`outils/blocs_des_options.py`). `poids_du_taux.py` ne le fait pas : ses marches gardent b̄ constante. Ces deux marches sont les seules de ce critère qui éprouvent b̄(π\*).
  - *Témoin* : la composition se pose sur le bloc réel à φ_b = 0, sinon le rappel compterait deux fois.
- **(b) Rappel neutralisé.** À φ_b = 0, montants identiques **au bit** à ceux d'avant le code, sur les huit bancs (précédent : P707).
- **(c) Arrivées.** Trois cibles, trois leviers, E de −3 à +3 au pas de 1 (transferts : E ≥ 0) : r̂\*, D_c/(n_a PIB), C/PIB, I/PIB, G/PIB et T^rap/PIB du résolveur égaux à ceux de (FB), écrits par une autre voie, à 1e−9 près.
- **Commandes** : (a) et (c), outil nouveau ; (b) `uv run python outils/empreintes_des_bancs.py --phi-b 0 --comparer outils/empreintes_des_bancs_91c70ed.json`, **option `--phi-b` à écrire** sur le modèle de `--eta-D`.
- **Déjà connu** : les trajectoires elles-mêmes, hors marche de cible à b̄ mobile.
- **Si manqué** : erreur d'écriture jusqu'à preuve du contraire ; `coder` corrige, sans toucher au seuil. Non résolu : arrêt.

#### Critère 3. Stabilité, critère S1 (J3) — exigence

- **Grandeur** : rayon spectral hors racines déclarées, pire des deux régimes de l'emploi, sans dimension ; < 1 au sens de l'outil (ρ < 1 − 1e−6), à π\* ∈ {0 ; 2 ; 10 %}.
  - Grille G du critère S1 (J3), 31 branches, au centre des coefficients.
  - Grille croisée φ_b ∈ {0,025 ; 0,05 ; 0,10} × η_D ∈ {1,25 ; 2,5 ; 5}, autres réglages au centre : neuf points.
  - Gain statique de la demande au taux réel strictement négatif, aux neuf points.
- **Racine non attribuable** (#243, P690) : la lecture est « non mesurable », jamais comptée tenue ; le critère l'est aussi, sauf si une autre lecture le fait manquer.
- **Publiés sans seuil** : pire branche, demi-vies, périodes ; marge conjointe de β, a_π et η_r ; limite de a_π seul (P709). Si l'un d'eux ne vaut plus, les nouveaux points sont fixés d'avance sur la maquette **avec rappel**, par la même méthode. Les nouvelles valeurs s'ajoutent, dans #322, aux valeurs déclarées déjà connues (P709) ; 1,90 et 1,38 restent publiées. Une marge que l'outil refuse de lire est publiée « non mesurable », sans arrêt.
- **Commande** : `uv run pytest -q tests/invariants/test_stabilite_lineaire.py`, grille croisée à y ajouter.
- **Déjà connu** (PT) : 0 lecture refusée ; pire rayon 0,9977 (a_I × 0,5, à 0 et 10 %) ; grille « un coefficient à la fois » tenue, gain de −1,07 à −0,43. **Non connus** : les quatre coins de la grille croisée, la marge conjointe (1,90 avant Dette-2) et la limite de a_π (1,38 avant).
- **Si manqué ou non mesurable** : arrêt, sauf pour les mesures publiées sans seuil.

#### Critère 4. Arrivée — exigence

- **(a) Critère S2 (J3)**, texte, chocs et seuils inchangés : 1e−6 entre branches, 1e−3 contre la forme fermée pour le choc permanent de dépense ; verdict à 2 %. Le taux tenu (E-8b) est rejoué avec le même outil.
  - Les horizons déclarés (`H_DECLARES`, et ceux d'E-8b) sont **relus avant l'essai**, par la règle en vigueur (20 ou 24 demi-vies) : ce sont des constantes, non un critère déplacé.
- **(b) Exigence 3 (a) de la fiche, relue sur le moteur** (texte de B1, fiche T3). Arrivées admises de E = −3 à +3 au pas de 0,25, trois cibles, trois leviers ; huit vitesses et quatre gains × 0,5 et × 2. Aucune arrivée perdue ; résidu d'un pas ≤ 1e−6 en relatif ; coefficient de richesse des ménages positif. φ_b n'est pas une vitesse de cette liste : il déplace l'arrivée, défaut déclaré (M53, D3 ; critère 3 (c) de la fiche).
- **Commandes** : (a) `uv run python outils/mesures_longues.py --strict` ; (b) outil nouveau.
- **Déjà connu** : demi-vie au centre de 267 tours avant, 222 après à 2 % (PT) ; celle de 3 %, qui fixe l'horizon à 2 %, reste à lire. En (b), S0 × V3 sans Dette-2 est tenu (178 arrivées, résidu 3,7e−15). Le « manqué » du § 3.I vient de l'ancienne forme de « Taux » (richesse visée, H3), non de celle du moteur (H4).
- **Si manqué** : arrêt. « Non concluant (horizon) » : règle de validité de l'outil, inchangée.

> *Annotation du 01/01/2027 (`architect` ; #338 ; **P767**, amendant P544, P552 et, pour ce critère, la liste fermée de P759).* Décision du mainteneur sur le critère 4 (a) : « **Allonger l'essai, double contrôle (Recommended)** ». Elle a été posée en disant que l'issue probable était déjà connue par un essai plus long, hors règle. Le texte du critère ci-dessus ne change pas. Règle, texte qui fait foi :
>
> **Horizon du critère S2 (J3), complément prospectif** (#338 ; texte commun de `macro` et `monnaie`, 01/01/2027). Écrit **après** l'essai qui l'a motivé : l'issue est connue (diagnostic hors règle, 276 statuts « tenu » sur 276). Le résultat « arrêt, aucun verdict » (3 322 « tenu », 276 « arrêt sans verdict ») reste publié. Chocs, grandeurs, seuils, t½, P, ℓ, D, W, marge 2 et κ_min = 0,7 : inchangés.
>
> 1. **Horizon d'arrivée** : H₀ = max(720 ; ⌈k t½⌉) pas, k = 20 pour (G), (π^e) et (Gp), k = 24 pour (π\*). C'est l'horizon en vigueur (P544, P552).
> 2. **Horizon exécuté** : si les lectures qui fixent t½ contiennent une paire complexe, H = max(H₀ ; D + W + ℓ + 24) pas, avec D = ⌈5 t½⌉, ℓ = ⌈t½⌉, W = max(D ; ⌈P⌉) ; t½ et P en pas, non arrondis avant ⌈·⌉. Les 24 pas : 12 parce que les grandeurs sur douze tours ne sont relevées qu'à partir du pas 11, 12 de marge sur la lecture de P. Sans paire complexe, H = H₀.
> 3. **Double lecture**, quand H > H₀ : une grandeur est « tenue » si son écart est sous le seuil au pas H − 1 **et** au pas H₀ − 1, le comparateur étant lu au même rang : à son propre H − 1 pour la première lecture, à son propre H₀ − 1 pour la seconde ; une forme fermée est la même aux deux lectures. Sous le seuil à H − 1 seulement : « non concluant (horizon) », retour au mainteneur. Au-dessus à H − 1 : règle de validité en vigueur. La clause « en au plus 20 demi-vies » de (Gp) (C36) reste donc jugée à 20 demi-vies.
> 4. **Plafond** : si H dépasse 100 t½, la branche n'est pas exécutée au-delà de H₀ ; elle est « non mesurable » et revient au mainteneur. Garde de calcul, sans source : P tend vers l'infini quand deux racines lentes se confondent.
> 5. **Constantes** : chaque H est déclaré avant l'essai ; l'outil relit t½ et P et refuse un H > H₀ qui s'écarte de plus d'un pas du calcul. Le contrôle de H₀ ne change pas.
> 6. **Portée** : S2 aux trois cibles (verdict à 2 % seulement), et #88 avec k = 25, où elle ne change rien aujourd'hui. E-8b n'est pas visé : racine réelle, sans période ; si sa racine devenait complexe, l'essai s'arrête et revient au mainteneur. Aucun verdict antérieur n'est rejugé.
> 7. **Motif de la fenêtre** : la fenêtre d'une période entière est gardée. Une demi-période suffirait, l'écart |x_s − x_{s−ℓ}|, ramené au pas t, se répétant toutes les demi-périodes ; la raccourcir après l'essai serait un assouplissement et n'éviterait pas l'allongement (vitesses × 0,5 : 6 661 pas nécessaires, pour 4 243). Une fenêtre de cinq demi-vies ne suffirait pas : sur cette branche, elle peut sous-estimer le reste d'un facteur 3,2, plus que la marge de 2.
>
> | H (pas) | 2 % : (G), (π^e), (Gp) | 2 % : (π\*) | 0 % | 10 % |
> |---|---|---|---|---|
> | λ_ti × 0,5 | 4 822 → 7 050 | 5 786 → 7 050 | 5 060 → 6 154 | 5 468 → 7 252 |
> | vitesses × 0,5 | 4 243 → 12 023 | 5 091 → 12 023 | 4 653 → 7 024 | 4 978 → 8 917 |

#### Critère 5. Retour au sentier, critère F2 (J3) — exigence

- **Texte du critère F2 (J3) inchangé** : perturbations de 0,1 % et de 0,0005 par an, graines 1 à 10, 720 pas ; bandes B1 à B26 et clause d'attraction tenues à **chaque** graine.
- **Commande** : `uv run pytest -q tests/invariants/test_attraction_f2.py`.
- **Déjà connu** : tenu avant Dette-2 ; **jamais mesuré avec elle**.
- **Si manqué** : arrêt, **non échec attendu**. Le compte rendu donne les graines, les bandes ou la clause manquées, et le même essai à φ_b = 0, pour dire si le rappel est en cause.

#### Critère 6. Choix budgétaires d'usage

- **(a) Exigence 1 (a) de la fiche, au résolveur du moteur.** Neuf cas, trois leviers × trois cibles : pour tout E de −3 à +3 au pas de 0,25 (transferts : 0 à +3), arrivée existante, unique, admise par C51, |Δϱ_L| ≤ 10 points. **Exigence** : les six cas acceptés par M53 restent tenus, soit les neuf, moins la rigueur à 0 % par la dépense et par le barème, et la baisse du barème à 10 % (fiche, § 8). Ce sont les transferts aux trois cibles, la dépense à 2 et 10 %, le barème à 2 %. **Attendu** : 9 sur 9 ; un compte moindre s'explique avant le visa.
  - L'unicité se contrôle en comptant les racines de −5 à 100 % : que `marge_d_unicite` suffise avec le rappel est une hypothèse de l'ADR 0015 (point 8).
  - Le verdict de M53, « non tenue », 6 sur 9, reste publié : le nouveau compte ne le révise pas.
- **(b) Exigence 4 (a) de la fiche.** Étendue du taux réel neutre r̄ sur π\* ∈ {0 ; 1 ; 2 ; 3 ; 4 ; 6 ; 10 %}, θ_G et normes tenues à leurs valeurs de 2 %, b̄ de chaque cible : **au plus 0,479 point** (étendue du statu quo de la fiche, 0,379, + 0,1). Publiée « tenue par construction ».
- **(c) Mesure.** Δr̂\* à l'arrivée pour E = ±1, et points de base par point de dette consolidée.
- **Commande** : outil nouveau ; (b) recoupé, aux cibles communes, par `uv run python outils/etat_stationnaire.py` (mesure de #80).
- **Déjà connu** (FB) : (a) 9 sur 9 pour Dette-2 + Taux, 8 pour Dette-2 seule ; à ζ = 4, 3 sur 9 (annotation en tête de fiche) ; (b) 0,217 point ; (c) +1,57 (dépense) et +1,49 (barème) à 2 %, soit 15,8 et 14,1 points de base par point de dette. Unicité : une seule racine dans tous les cas (FB).
- **Si manqué** : (a) ou (b), arrêt. La sensibilité à ζ n'est **pas** remesurée ici : elle relève de #347.

#### Critère 7. Transferts — exigence

- **(a) Arrivée.** Transferts portés à E = +1 puis +3, permanents, π\* = 2 %. Horizon H = max(720 ; 20 demi-vies).
  - **« Arrivée rejointe »** : au dernier tour de H, les douze grandeurs du critère 5 (b) de la fiche (r̂\*, i_CB, glissement, dette consolidée, I, C, G, production, utilisation, capital, T^cou et T^rap) et Tr/PIB sont à 1e−3 près de la forme fermée, dénominateur commun, sans arrêt du moteur.
- **(b) Plafond de caisse (E6).** Publiés : tours où Tr < Tr visé, et part non versée.
  - Jamais actif : rien à ajouter. Actif en chemin seulement : l'arrivée se juge quand même, avec la mention « transferts servis en partie aux tours … ». Actif dans les 12 derniers tours : non tenu. Actif dès le tour 1 : choc non injecté, essai refusé.
- **(c) Place du rappel** (D10). Sur un pas où le plafond est actif et T^rap ≠ 0, Tr = max(0 ; M^G + T_H − intérêts − G^plan), T_H **rappel compris**, à 1e−12 près. Un plafond qui lirait l'impôt avant le rappel doit faire échouer ce test.
- **Commandes** : (a) et (b), outil nouveau ; (c) test unitaire à écrire dans `tests/unitaires/test_finances_publiques.py`.
- **Déjà connu** : arrivées (FB) : r̂\* = 2,46 et 5,78 %. Plafond attendu inactif : au tour 1, la caisse laisse 25 % du PIB du mois pour 3 % demandés (calcul à la main). Trajectoires **jamais mesurées**.
- **Si manqué** : arrêt.

#### Critère 8. Coût d'une désinflation — mesure, « non tenue » jusqu'au recalage

- **Grandeur** : SR_Y^Ball, en % d'une année de production par point d'inflation, baisse permanente de la cible de 2 à 1 %, lecture C, λ_e = 2,5. Borne : 2,92 au plus (M37). Contrôles R0 à R4 de l'outil tenus, sinon « non mesurable ».
- **Publiés avec** : lectures B et D ; creux de production et son tour ; production perdue aux tours 1 à 120 et sur tout l'horizon ; courbe et verdict de la règle de choix de λ_e.
- **Commandes** : `uv run python outils/ratio_de_sacrifice.py`, puis avec `--grille`.
- **Déjà connu** : **3,1809** (PT ; ici b̄ suit la cible, par `fermeture_complements.py`) pour 2,92 au plus, contre 2,86 aujourd'hui. Règle de M37 : **non concluante**, la courbe remontant à λ_e = 0,3 et 0,4 (fiche T3, § 6.3, [S]) ; creux de production de −0,94 % au tour 9 (§ 5.7, ancienne forme de « Taux »). Un écart de plus de 0,001 à 3,1809 s'explique avant le visa.
- **Conduite** : borne publiée « non tenue » et règle « non concluante », sans arrêt : P688 a renvoyé le recalage après #322.
  - Les clauses concernées passent en **échec attendu strict, renvoi à #322** (ouverte ; #163 est fermée). Chaque clause qui échoue est séparée des autres : grille complète, λ_e égal dans la table et dans le script, points finis restent des tests ordinaires. Toute valeur autre que celle mesurée échoue hors de la marque.
    - `test_lambda_e_de_la_table_tient_la_borne_sur_la_courbe_publiee` : borne et absence de remontée ;
    - `test_lambda_e_de_la_table_retenu_par_la_regle_de_choix`, déjà marqué : motif **et valeur admise (2,4)** à récrire sur la mesure ;
    - `test_courbe_publiee_sur_la_grille_sans_remontee_point_retenu_dans_g_prime` : absence de remontée et point retenu ;
    - `test_courbe_de_la_regle_de_choix_remesuree_autour_de_la_borne` (invariants) : passage de la borne entre 2,3 et 2,4. L'égalité à la courbe publiée y reste une exigence, sur la courbe republiée.
    - dans le premier et le troisième, l'égalité « λ retenu = premier point qui tient la borne » est aussi une clause attendue en échec : à λ_e = 0,2 et 0,3 le ratio est négatif, donc sous la borne (fiche T3, § 6.3, [S]).
  - **Aucune valeur de λ_e n'est tirée de cette courbe**, même si la règle concluait (P688).
- T1, T2′ et T3 de `tests/invariants/test_ratio_de_sacrifice.py` restent des exigences.

#### Critère 9. Plages des leviers — mesure, publication exigée

- **(a) Arrivées**, par cible et par levier : bornes de la plage d'usage, motif de chacune (domaine garanti, |Δϱ_L| ≤ 10 points ; ou C51, r̂\* > −5 %) (P712, P748), et seuil où le taux d'arrivée devient négatif (#338, critère 9 ; M58). **Le motif « dette éteinte » ne ferme plus rien** (M57).
- **(b) En chemin** : plus forte rigueur, au centième de point. **CS-1 rejoué en entier** (P751) : trois cibles, dépense et barème, choc permanent et choc de 12 tours, 120 et 720 tours ; sans taux négatif, sans taux sous −0,75 % (repère, non limite), sans |Δϱ_L| > 10 points. La publication est exigée ; les valeurs sont des mesures.
- **Commandes** : `uv run python outils/plage_des_leviers.py` ; `uv run python outils/rigueur_et_taux_negatif.py`.
- **Déjà connu.** Rigueur permanente, 120 tours, **avant** Dette-2 (fiche T5, § 9.1) : −1,43 (dépense) et −1,56 (barème) à 2 % ; −0,48 et −0,53 à 0 % ; −4,73 et −5,11 à 10 %. À l'arrivée, **avec** elle (FB) : −2,17 et −2,41 à 2 % ; −0,76 et −0,82 à 0 %.
- **Prédiction** : aucune plage **budgétaire** ne se resserre. Un démenti s'explique avant le visa.
- La condition de `monnaie` qui bornait la rigueur à la plage sans taux négatif est **sans objet** depuis M58 ; ses chiffres (−1,09 ; −1,24 ; −0,38 ; −0,43), mesurés sans « Taux », ne servent plus.

#### Critère 10. Concordance, comptes et coût — exigence

- **Concordance** : deux labels et deux balises de plus, `eq:finances_publiques-rappel-dette` et `eq:moteur-dette-visee` ; E3 (`eq:finances_publiques-impot-menages`) modifiée (ADR 0014, annotation du 01/01/2027, points 4 et 7). Aucune ligne de flux, aucune phase, aucune variable d'état de plus ; version du schéma inchangée.
- **Comptes** : identités du noyau tenues sur toutes les trajectoires de cette liste.
- **Coût**, sur la plateforme de référence : au plus 52/12 = 4,33 ms par pays-pas pour le socle complet ; au plus 0,48 ms pour le bloc 9. Coût de b̄ en phase 0 publié à part : il n'entre dans la part d'aucun bloc. Noyau seul publié en regard de 0,5 ms, sans bloquer.
- **Commandes** : `uv run python outils/concordance_spec_moteur.py --strict` ; `uv run python outils/verifier_matrices.py --strict` ; `uv run pytest -q tests/invariants/test_budget.py`.
- **Déjà connu** : bloc 9, 0,0485 ms ; noyau seul, 0,4717 ms (fiche T5, § 9.1, hors plateforme de référence) ; b̄, environ 0,03 ms [S, `architect`]. **Le noyau seul peut passer au-dessus de 0,5** : le publier, ce n'est pas un échec.

#### Critère 11. La dette visée — exigence

- **(a) Valeur.** À π\* ∈ {0 ; 1 ; 2 ; 3 ; 4 ; 6 ; 10 %}, b̄ calculée en phase 0 égale D_c/(n_a p y^pot) de l'état résolu à cette cible et aux leviers de référence, à 1e−12 près en relatif. Années de production potentielle.
- **(b) Insensibilité.** π\* = 2 %, 12 tours : b̄ identique **au bit** quand on change, un à la fois dès le tour 1, la dépense, le barème, les transferts, τ_F, l'écart de taux, φ et θ_CB. Chaque changement est contrôlé sur un montant exécuté.
- **(c) Cible.** Cible changée à l'ouverture du tour n : b̄ vaut celle de la nouvelle cible dès ce tour, et T^rap change le même tour. T^rap monte si la cible baisse, et l'inverse. Cible rendue : b̄ retrouve sa valeur au bit.
- **Commande** : test à écrire dans `tests/invariants/`. Fautes à détecter : leviers en vigueur lus à la place des leviers de référence ; cible de départ gardée.
- **Déjà connu** : 0,20426249 ; 0,28858503 ; 0,35369638 ; 0,40552561 ; 0,44779565 ; 0,51270940 ; 0,59712175. De 2 à 1 %, le rappel monte de 0,33 point de production potentielle ; de 2 à 3 %, il baisse de 0,26.
- **Si manqué** : erreur d'écriture, à corriger ; sinon arrêt.

#### Critère 12. Rappel sur la dette consolidée — exigence

- **Essai** : TR8 de la fiche T5 (rigueur de 3 points, π\* = 0, 1 200 tours), par la dépense puis par le barème. La dette brute doit s'éteindre pendant l'essai ; sinon, essai refusé.
- **(a)** À chaque tour, T^rap recalculé hors du bloc, D_c = B − M^G − E^CB étant lu à la clôture précédente : écart d'au plus 1e−12 S^G, S^G étant l'échelle du bilan de l'État.
- **(b) Continuité.** D'un tour au suivant, T^rap varie de (φ_b/n_a) × (déficit exécuté du tour − variation de D̄), à 1e−12 S^G près, **y compris aux tours où la dette brute atteint zéro**.
- **Commande** : test à écrire dans `tests/invariants/test_titres_publics.py`, qui porte déjà ces trajectoires. Faute à détecter : un rappel qui lit la dette brute.
- **Déjà connu** : sur la maquette, la dette s'éteint entre les tours 155 et 181 (§ 5.5).
- **Si manqué** : erreur d'écriture, à corriger ; sinon arrêt.

#### Critère 13. Ce que le joueur voit du rappel — mesure

Tours 12, 24, 60 et 120, π\* = 2 %.

- **(a) Levier de taux** : écart de ±1 point tenu, ou retiré au tour 13. T^rap, en % du PIB du mois ; premier tour où |T^rap| atteint 0,1 % ; part du rappel dans l'écart cumulé de « dont impôt payé » ; signe comparé à celui de l'écart de « Dette publique ».
- **(b) Leviers budgétaires** : E = ±1, essais du critère 2 (a). T^rap/PIB rapporté à E : part de l'effort reprise par le rappel.
- **Commande** : outil nouveau.
- **Attendu** : (a) moins de 0,1 % du PIB, environ 0,04 (calcul à la main) ; (b) environ un cinquième au tour 120 par le barème (0,58 point pour E = 3, fiche, § 7.3, mesuré avant « Taux »).
- **Usage** : aucun arrêt. Un signe contraire à « Dette publique » alors que les deux écarts atteignent 0,1, ou une part reprise de plus de la moitié au tour 120, est transmis à `jeu` pour l'affichage et les bornes de la branche 7. « Plus de la moitié » est un choix de conception, sans source.

### 11.3 Critères antérieurs à rejouer

Textes et seuils inchangés, hors la règle du message de retrait, nouvelle (sous le tableau). Tous se lisent sur le moteur réel, **b̄ suivant la cible**.

| Critère | Seuil | Commande | Déjà connu | Si manqué |
|---|---|---|---|---|
| **A3**, cible à contresens (condition 6 de T3) | ≤ 0,1 % et ≤ 0,1 point, tours 1 à 24 ; consommation ≤ 0,1 %, tours 1 et 2 | outil nouveau | 0 avant Dette-2. **Avec elle, tenu seulement en sonde**, sans dire si b̄ suivait la cible. À la main : le rappel agit dans le sens de la marche | arrêt |
| **A3 bis**, cible suivie | 0,1 point au tour 24 ; 0,5 au tour 120 | outil nouveau | 0,97 et 0,98 au tour 120, avant | arrêt |
| **A5**, écart d'inflation, E = ±1 | au plus 1,306 et 0,944 (E = +1) ; 1,255 et 0,937 (E = −1), tours 60 et 120 | outil nouveau | 0,695 et 0,402 ; 0,687 et 0,432 (PT) | arrêt |
| **B3 (a) et borne de saisie** | aucun refus ; règle du § 2.5 de T3. **Publié avec, sans seuil** : plus bas taux directeur à π\* = 2 %, hausses de 3, 4 et 5 points, seule, répétée un an plus tard, et en série (douze calendriers, fiche T3, § 3.7). Avant : 0,62, 0,26 et 0,21 % à +4 | outil nouveau | règle : 5 points avant, **4 avec Dette-2** [S] | règle ≥ 4 : borne d'usage de 4 points maintenue (P702) ; < 4 : arrêt ; un taux négatif à +4 sous une hausse répétée ou en série revient aussi au mainteneur : le motif de P702 ne tiendrait plus |
| **B4**, consommation | < 0, tours 1 à 12 | outil nouveau | −0,79 % avant | arrêt |
| **B5**, poids du taux | 1/2 ≤ R ≤ 2, relu au titre de M54 (fiche T3, § 5.5, condition 5) ; **ce n'est pas le verdict de P733**. A doit être une baisse et B une hausse, P1 et P2 tenus ; sinon « non lu », qui ne vaut pas « tenu » | outil nouveau | 0,7396 (PT) | arrêt ; aucun coefficient choisi d'après R |
| **B7**, rebond au retrait | < 1 en une fois ; ≤ 1/2 par quarts ; dans les deux sens | outil nouveau | 0,82 et 0,29 avant ; 0,81 et 0,28 avec [S] | arrêt |
| **Critère 15** (P740) | P1 et P2, (A) et (B), φ = 1, cinq configurations, admission des deux DETTE ÉLEVÉE comprise | `uv run python outils/critere_15.py` ; publié avec : `uv run python outils/ecart_de_taux_maintenu.py` | tenus à CIBLE 2 seulement (PT) ; **les quatre autres, jamais mesurées** | arrêt (P730) |
| **Phrase du message de retrait**, « un tiers ou plus » | m = plus petite part du plus grand écart de prix effacée douze mois après un retrait total ; retraits aux tours 2 à 120 ; écarts +4, +1, +0,25, −0,25, −1, −3 points. Texte selon m, ci-dessous | outil nouveau, m publiée ; `uv run pytest -q tests/unitaires/test_comparaison_appariee.py`, avec −0,25 ajouté | 33,5 % (écart −0,25, tour 120) : **marge presque nulle** | le texte suit la règle ; aucun arrêt |
| **Critère 13** de la fiche 8 (#80) | 0,1 point | `uv run python outils/etat_stationnaire.py` | non tenu ; attendu non tenu | republié ; échec attendu existant, #80 |

**Règle du message de retrait**, arrêtée avant l'essai. m ≥ 1/3 : texte inchangé. 1/4 ≤ m < 1/3 : « un tiers ou plus » devient « un quart ou plus ». 0 < m < 1/4 : la phrase devient « Un an après, une partie du plus grand effet sur les prix est effacée. » m ≤ 0 : la phrase est retirée. Le même texte vaut pour une hausse et pour une baisse ; m n'est pas arrondie avant la comparaison ; le seuil du test suit le texte. La règle se réapplique à chaque rejeu demandé par P740, dans les deux sens.

**Autres mots fixes des messages** (« au bout d'un an environ » ; retrait par quarts qui « affaiblit » le rebond ou la chute), suivis par `test_les_mots_fixes_des_messages_restent_vrais` : si le test échoue, la phrase fausse est retirée ou corrigée avec `jeu`, sans arrêt ni seuil déplacé.

Déjà couverts plus haut : S1, S2, E-8b et F2 (critères 3 à 5), coût de désinflation (8), CS-1 et plage des leviers (9), marge de stabilité et a_π (3). Le banc de #247, les critères CT de la fiche T5, la sauvegarde et la reprise restent dans les batteries : un test qui y change sans être nommé ici est une ligne à expliquer au tableau avant / après.

### 11.4 Conditions des experts : où elles en sont

| Condition | Sort |
|---|---|
| Source de ζ relue avant de coder (D7) | **Faite** : 8 « contestée » (P755) ; suite, #347, avant #322 |
| #148 et #223 tranchées | **Faites** : M57, M58. Borne de rigueur de `monnaie` **sans objet** ; remplacée par la publication du critère 9 et, en branche 7, par l'alerte de rigueur (J3, P751) |
| Le rappel lit la dette consolidée (T5, § 6) | Critère 12 |
| Rappel avant le plafond de E6 (D10) | Critère 7 (c) |
| b̄ jamais relue après un choc | Critère 11 (b) |
| λ_e recalé une seule fois, après #322 | **Maintenue**. Avant : règle du creux de M37 corrigée par une décision à part (M54, condition 10). Aucune valeur fixée |
| Ne pas passer φ_b à 0,10 au vu du résultat | **Maintenue** : φ_b ∈ {0,025 ; 0,10} n'est lu que pour la stabilité |
| Pas de levier de suspension du rappel | **Maintenue** |
| Ligne d'impôt propre (« dont part liée à la dette »), barème du joueur affiché inchangé, montant du tour suivant, dette visée et φ_b affichés, bornes par cible et leur motif | **Branche 7** (P758) ; feuille de route, § 2, à compléter : dette visée, φ_b et motif des bornes y manquent ; une phrase du rapport ici (§ 11.5) |
| Dire au joueur que la dépense publique n'a qu'un effet de demande, tant que #37 est ouverte | **Maintenue**, branche 7, à l'ouverture du levier de dépense ; à porter à la feuille de route, § 2 |
| Annoncer changement d'impôt **et** creux de production avant le levier de cible | **Maintenue**, avec ce levier (#54) ; à porter à la feuille de route, rang « 7, en dernier » |
| Aller-retour de la cible (critère 16 amendé, P697, P699) | **Non rejoué ici** : les verdicts A4 publiés valent avant Dette-2. À rejuger avant le levier de cible (#54), le rappel ajoutant une baisse d'impôt à toute hausse de cible |
| Avertir avant la sortie du domaine (#321) | **Maintenue**, branche 7. Le cas cité, E = +3 par la dépense au tour 202, ne se produit plus : 720 tours sans sortie, \|Δϱ_L\| de 6,8 points au plus (PT) |
| Plancher du taux à réexaminer si le taux reste très négatif (T5, § 5) | **Après #322 et λ_e**, non ici |
| Leviers de référence par archétype | Cadrage du J5 (P757) |

### 11.5 Phrase du rapport

Texte et place de `jeu`, acceptés par `macro` :

> « L'impôt des ménages comprend un supplément quand la dette publique, caisse de l'État déduite, dépasse un niveau calculé par le modèle, ou une réduction quand elle est au-dessous : 5 % de l'écart par an. »

- **Place** : partie 6, « Pour lire ce rapport », paragraphe à part, juste après celui qui dit « Les impôts et les dépenses publiques suivent ici leur règle ». L'en-tête reste inchangé.
- **5 %** est lu sur φ_b, jamais écrit en dur (P439). La phrase est absente si φ_b = 0.
- Elle ne dit pas que la dette **revient** au niveau visé : ce serait faux.
- Elle dit que la dette lue est nette de la caisse de l'État, mais ne donne aucun niveau : 35,3 et 37,6 % du PIB, côte à côte, se liraient comme une erreur. Les deux dettes et leur différence s'affichent avec la ligne d'impôt, en branche 7.
- **Ne pas écrire « rappel »** au joueur, ici comme en branche 7 : ce mot titre déjà les messages du taux. Libellé affiché : « dont part liée à la dette » (`jeu`, corrigeant la condition 1 du § 7.6) ; « rappel de dette » reste le terme du modèle.
- **Contrôles** : taux lu sur φ_b ; phrase absente à φ_b = 0 ; sur un rapport de référence, T^rap est positif quand D_c dépasse D̄, négatif sinon ; E^CB nul à 1e−12 près, sans quoi « caisse de l'État déduite » serait inexact. Revue de `jeu` et d'`app-review`.

### 11.6 À choisir par le mainteneur

**Réponses du mainteneur, 01/01/2027** (questions de la session, réponses citées par leur libellé ; feuille de route, § 4) :

- **Questions 4 et 5, et liste entière** : « Valider les 13 critères (Recommended) ». Liste fermée, les quatre coins φ_b × η_D en exigence et le critère 13 en mesure compris ; une exigence manquée arrête le travail et revient au mainteneur (P759).
- **Question 1** : « Les six acceptés (Recommended) ». Six cas exigés, neuf attendus ; un compte moindre s'explique avant le visa (P760).
- **Questions 2 et 3** : « Coût : continuer ; F2 : arrêter (Recommended) ». Le coût est publié « non tenu », avec renvoi à #322 ; la dérogation à l'arrêt de la règle de M37 vaut pour cette seule branche, et aucun λ_e n'est choisi (P688). F2 manqué arrête (P761).
- **Question 6** : « Oui, règle d'avance (Recommended) ». La règle du § 11.3 est permanente, réappliquée à chaque réglage du taux (P740 ; P762).

Les reports que le § 11.4 demandait à la feuille de route, § 2, y sont portés depuis le 01/01/2027. Questions et avis, tels que soumis :

| N° | Question | Avis de `macro` | `monnaie` | `jeu` |
|---|---|---|---|---|
| 1 | Critère 6 (a) : exiger les **six** cas de M53, ou les **neuf** attendus ? | **Six**, neuf étant l'attendu. Exiger neuf, c'est poser un seuil d'après un résultat connu, alors que ζ sera rejugée (#347) ; le critère 2 (c) verrait déjà une erreur de calcul | d'accord | aucun avis contraire |
| 2 | Critère 8 : la règle de M37 sera « non concluante ». Sa lettre demande un arrêt ; continuer quand même ? | **Oui, pour cette branche seulement.** L'arrêt protège le choix de λ_e ; ici aucun λ_e n'est choisi (P688). La règle se rejoue au rang 6, une fois la règle du creux corrigée | d'accord ; motif et limite repris de son avis | aucun avis contraire |
| 3 | Critère 5 : si F2 est manqué, arrêt ou échec attendu ? | **Arrêt** : F2 est un acquis du J3, jamais mesuré avec Dette-2 | d'accord | aucun avis contraire |
| 4 | Critère 3 : juger aussi les quatre coins φ_b × η_D ? | **Oui, en exigence** : douze lectures de plus, seul point de stabilité encore inconnu sur ces coefficients | d'accord ; coin à surveiller : φ_b = 0,025 et η_D = 1,25 | aucun avis contraire |
| 5 | Ajouter le **critère 13**, ce que le joueur voit du rappel, en mesure ? | **Oui** : presque aucun essai de plus, et aucun arrêt possible | non consulté | le demande |
| 6 | Arrêter d'avance la **règle du message de retrait** (§ 11.3) ? | **Oui** : la phrase « un tiers ou plus » n'a presque pas de marge ; le texte suivra la mesure, sans nouvelle question | non consulté | la demande |

### 11.7 Résultats

*Ajouté le 02/01/2027 (`docwriter` ; #338), d'après les tableaux visés par le mainteneur (V1, V2 et complément : P765, P768, P769 ; PR #346). Texte des critères inchangé. R : `uv run python outils/rappel_de_dette.py`, code 0. Détail et valeurs : spécification, `sec:finances_publiques-impots`, `sec:finances_publiques-stationnaire` et `sec:calibration`.*

**Aucune exigence du § 11 n'est manquée. Deux résultats sont « non tenus », et attendus : le coût d'une désinflation (critère 8) et le critère 13 de la fiche 8 (#80).** Hors de cette liste, CT-9 (fiche T5) n'est plus tenu (P763).

| Critère | Nature | Verdict | Mesure | Commande |
|---|---|---|---|---|
| 1 (a) Sans choc | exigence | **tenu** | écart d'au plus 1,4e−13, 2,0e−13 et 4,6e−13 à 0, 2 et 10 % (seuil 1e−12) ; état initial résolu identique au bit | `tests/invariants/test_zero.py` |
| 1 (b) Départ hors référence | exigence | **tenu** | T^rap/PIB : +0,00137, +0,00105 et −0,00106 ; stationnaire à 2,1e−13 | R |
| 2 (a) Trajectoires de la fiche | exigence | **tenu** | 9,5e−15 au plus, neuf essais | R |
| 2 (b) Rappel neutralisé | exigence | **tenu** | huit bancs identiques au bit | `outils/empreintes_des_bancs.py --phi-b 0` |
| 2 (c) Arrivées de la fiche | exigence | **tenu** | 2,9e−12 au plus | R |
| 3 Stabilité | exigence | **tenu** | pire rayon 0,997716 ; neuf points φ_b × η_D, pire 0,997516 ; gain statique de −1,258 à −0,402 | `tests/invariants/test_stabilite_lineaire.py` |
| 4 (a) Arrivée, S2 | exigence | **tenu**, sous la règle d'horizon P767 | 3 598 statuts sur 3 598, dont 276 à double lecture. Le premier essai, arrêté sans verdict, reste publié | `outils/mesures_longues.py --strict` |
| 4 (b) Arrivées et vitesses | exigence | **tenu** | 189 arrivées, aucune perdue ; résidu 3,2e−15 | R |
| 5 Retour au sentier, F2 | exigence | **tenu** | dix graines sur dix | `tests/invariants/test_attraction_f2.py` |
| 6 (a) Choix d'usage | exigence | **tenu** | six cas exigés sur six ; neuf sur neuf, comme attendu. Le verdict de M53, six sur neuf, reste publié | R |
| 6 (b) Étendue du taux neutre | exigence | **tenu, par construction** | 0,217 point (au plus 0,479) | R |
| 6 (c) Mouvement du taux, 2 %, E = +1 | mesure | publié | +1,57 point (dépense), +1,49 (barème), +1,46 (transferts) | R |
| 7 Transferts | exigence | **tenu** | distance à l'arrivée 1,9e−6 et 1,6e−6 ; plafond de caisse jamais actif ; place du rappel à 1e−12 | R ; `tests/unitaires/test_termes_neutres_au_socle.py` |
| 8 Coût d'une désinflation | mesure | **non tenu**, attendu (P761) | 3,1809 pour 2,92 au plus ; règle de choix de λ_e non concluante, aucune valeur tirée (P688) | `outils/ratio_de_sacrifice.py`, puis `--grille` |
| 9 Plages des leviers | mesure | publié | aucune plage budgétaire ne se resserre : la prédiction est vérifiée | `outils/plage_des_leviers.py` ; `outils/rigueur_et_taux_negatif.py` |
| 10 Concordance, comptes, coût | exigence | **tenu** | socle 0,3994 et 0,6040 ms par pas sur deux machines de la CI (seuil 4,33) ; bloc 9, 0,0362 et 0,0536 (0,48). Noyau seul : 0,3461 et 0,5225, le second au-dessus du repère de 0,5, qui ne bloque pas ; son code n'a pas changé | `tests/invariants/test_budget.py` |
| 11 Dette visée | exigence | **tenu** | — | `tests/invariants/test_dette_visee.py` |
| 12 Rappel sans dette | exigence | **tenu** | — | `tests/invariants/test_titres_publics.py` |
| 13 (a) Rappel vu du joueur, taux +1 point tenu | mesure | publié | 0,018, 0,025, 0,033 et 0,024 % du PIB aux tours 12, 24, 60 et 120 ; aucun signe contraire à « Dette publique » | R |
| 13 (b) Part de l'effort reprise, tours 12 ; 24 ; 60 ; 120 | mesure | publié | dépense : 2, 5, 13 et 25 % ; barème : 3, 6, 14 et 26 %. L'attendu, un cinquième au tour 120, était un peu bas | R |

**Critères antérieurs rejoués (§ 11.3).** A3, A3 bis, A5, B3 (a), B4, B5, B7 et le critère 15 : **tenus**. La règle de la borne de saisie rend 4 points, au lieu de 5 : la limite d'usage de 4 points est maintenue (P702). Poids du taux : 0,74. Message de retrait : plus petite part effacée 0,313, d'où « un quart ou plus » (règle P762). Critère 13 de la fiche 8 : toujours **non tenu** (0,176 point pour 0,1 ; #80).

> **Annotation du 02/01/2027** (`architect` ; journaux de 89 exécutions de la CI, du 24/12/2026 au 02/01/2027). Ligne 10 : « son code n'a pas changé » est exact pour `src/nations/noyau/`, mais laisse croire que la mesure du noyau seul est restée la même. Elle passe par l'ordonnanceur, donc par la phase 0, qui calcule b̄ à chaque pas depuis `e25dd76`.
> - **Établi** : l'écart entre 0,3461 et 0,5225 ms vient du processeur tiré (EPYC 9V74, puis EPYC 7763). À processeur égal, la médiane est plus haute de 7 à 15 % depuis ce code, sur les six modèles comparables ; les étendues d'avant et d'après sont disjointes sur cinq d'entre eux.
> - **Probable** : b̄ en est la cause (0,022 ms par pas, mesuré hors plateforme de référence).
> - **Non établi** : la part exacte de b̄ ; un à cinq relevés seulement par modèle après le code, et un essai local avec et sans b̄ noyé dans le bruit.
> - Le verdict du critère 10 ne change pas : ce repère ne bloque pas. Détail : ADR 0014, annotation du 02/01/2027.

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
| 29/12/2026 | Lot 2, étapes 2 à 4 mesurées (`uv run python outils/fermeture_trajectoires.py` ; P686) : 1 236 lectures de stabilité, une refusée (« Capital », critère 5 (a) non mesurable) ; critères 5, 6 (a) et 9 tenus ailleurs, sauf 6 (a) pour « Capital » sous la forme tendancielle des salaires | `coder` ; `macro` |
| 29/12/2026 | Chiffres du statu quo remesurés, marques [R] levées : trois chiffres et une mention corrigés (§ 1.1, § 2) ; note au § 3.0.3 sur les douze mesures | `macro` |
| 29/12/2026 | Instruction déposée (§ 3.A à § 5) : aucune option ne tient toutes les exigences ; avis de `macro` : déroger pour Dette-2, trancher « Taux » à part | `macro` |
| 29/12/2026 | Avis de `monnaie` (§ 6) et de `jeu` (§ 7) ; § 3 à § 5 révisés (§ 5.9). Fait nouveau, hors critères : Dette-2 porte le coût de désinflation à 3,08 pour 2,92 au plus (M37). Mesures versées dans `outils/fermeture_complements.py` ; accord des trois experts sur l'ordre des travaux (§ 5.8) | `monnaie` ; `jeu` ; `macro` ; `coder` |
| 29/12/2026 | Relecture d'`audit` : les comptes du critère 1 (a) sans le motif B < 0 portent sur la forme fermée prolongée, non sur des cas tenus (§ 5.3, § 5.5, note sous le § 6) ; surcoût d'une désinflation séparé de son calendrier (§ 5.7). Aucun verdict changé | `audit` ; `macro` |
| 29/12/2026 | **Décision M53** : Dette-2, par dérogation (exigence 1 (a) manquée, 6 cas sur 9), citant M33, M37 et M38 ; λ_e recalé une seule fois après #322 (P688) ; taux directeur ouvert d'abord (P689) ; lecture « non mesurable » de « Capital » maintenue (P690). § 8 et § 9 rédigés | mainteneur ; `architect` |
| 01/01/2027 | Annotation en tête de fiche : comptes du critère 1 (a) relus après M57 et P748 (#148), à titre prospectif ; M53 et textes d'origine inchangés | mainteneur (visa) ; `macro` ; `docwriter` |
| 01/01/2027 | ζ relue, D7 levée : Dette-2 codée à ζ = 8 « contestée », #347 ensuite (P755) ; forme de b̄ et leviers de référence arrêtés (P756, P757) ; coquille de b̄(1 %) annotée. Critères et décision M53 inchangés | `macro-approfondi` ; mainteneur ; `architect` |
| 01/01/2027 | § 11 : critères de #338 récrits avant tout essai, **proposés** au mainteneur | `macro-approfondi` ; avis de `monnaie-approfondi` et de `jeu-approfondi` |
| 01/01/2027 | § 11 : treize critères **validés, liste fermée** (P759 à P762) ; réponses au § 11.6, annotation du § 9.2. Texte des critères inchangé | mainteneur ; `architect` |
| 01/01/2027 | § 11, critère 4 (a) : arrêt sans verdict au premier essai (3 322 « tenu », 276 « arrêt sans verdict », 0 manqué), publié ; règle d'horizon complétée, essai allongé et double lecture (P767), écrite après cet essai. Texte d'origine et seuils inchangés | mainteneur ; `macro`, `monnaie` ; `architect` |
| 02/01/2027 | § 11.7 : résultats des treize critères et des critères antérieurs rejoués ; en-tête, « implémentée » (`e25dd76`) | `docwriter` ; validé par `macro` et `monnaie` le même jour |
| 02/01/2027 | § 11.7 : annotation sur le coût du noyau seul ; aucun verdict changé | `architect` |
| 02/01/2027 | Critère 6 (a) : « non tenu » à publier avec ζ = 3, par dérogation à M53 (P783) ; fermeture à instruire à part (#351). Annotation au § 8 ; critères et verdicts d'origine inchangés | mainteneur ; `architect` |

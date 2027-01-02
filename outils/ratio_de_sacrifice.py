"""Ratio de sacrifice d'une désinflation sur le socle complet et calibration de λ_e (#163, rang 4 de la
ligne 15 bis).

**Objet.** Mesure le coût d'une baisse permanente d'un point de la cible π* (choc de cible, Δ = 1 point,
0,01 par an), en chômage (SR_U) et en production (SR_Y, SR_Y^Ball), sur le moteur complet et sur sa forme
linéaire ; applique la règle de choix de λ_e (critères de `monnaie`, écrits avant l'essai et approuvés par
le mainteneur le 01/12/2026, sous son visa a priori, P454 ; décisions D1 à D6 du même jour ; réouverture
sous Ball (1994), critères C1 à C6 écrits avant l'essai et approuvés le 02/12/2026, option (a), PR #240).
Seul λ_e est calibré (D1) : a_π et a_I restent ceux de la table, λ_w β = 0,36 (M34).

**Banc** : socle complet (blocs 2 à 9 réels, table T1, ν_G = 1,15, BC2 sous la forme en logarithme, bloc 8
réel, n_a = 12), état initial résolu à π̄₀ (`tests/invariants/socle_partiel.py`, chargé par son chemin),
entrées du tour sans levier. Choc : π*_0 abaissé de Δ à l'ouverture du tour 0, reconduit par BC4 (choc
permanent) ; contrôle apparié : même état résolu, même graine, cible inchangée. Les sommes se font contre
le contrôle : le point d'arrivée est la limite de la trajectoire choquée, non l'état résolu à π̄₀ − Δ
(effet réel permanent de la cible, #241). Une branche (λ_e de la grille, a_π ou a_I ×0,5 et ×2, λ_ti) est
construite comme celles de S1 (`tests/invariants/test_stabilite_lineaire.py`, `construire`), à valeur
absolue : le sentier est résolu à nouveau par le script pour les paramètres des tables alignées sur le
sentier (a_π, a_I, λ_e), les autres sont variés dans les tables par `varier` ; chaque valeur relue dans la
table du moteur égale la valeur demandée (contrôle d'activité).

**Grandeurs** (pas = tour t, à partir de 0 ; U_t et π^e_{t+1} lus sur l'état de fin du pas t, y_t sur
les variables du pas, P_t en tête du registre de fin du pas t) :

- SR_U(H) = Σ_{t<H} (U_t − U_{t,c})/(n_a Δ), années-point de chômage par point de désinflation, Δ = 0,01 ;
- SR_Y(H) = 100 Σ_{t<H} ln(y_{t,c}/y_t)/n_a, % d'une année de production par point (Δ = 1 point) ;
  y : production réalisée (u.v. par pas) ; k_O = SR_Y/SR_U, sans seuil ;
- SR_Y^Ball : définition de L. Ball (1994, p. 157 et 160-161) transposée (§ 2.4 des critères, C1) : x_t = (P_t/P_{t−1})^{n_a}
  − 1 en points (x_t stationnaire x_stat, lu sur le registre passé, pour t < 0) ; TI_t, moyenne de x sur
  [t − 13 ; t + 13] ; **lecture C du pic** (décision du mainteneur M38, 11/12/2026, #244, confirmée sous une
  raison corrigée le 12/12/2026) : transposition déclarée de Ball, non sa lettre ; sur le banc, TI culmine au
  pas −9 par une bosse que crée le choc, et le pic est le maximum de TI sur les pas dont la moyenne centrée
  ne contient que des glissements antérieurs au choc (t ≤ −14, plateau), daté au dernier, t_p = −14,
  de valeur TI_{t_p} = x_stat ; creux t_c : premier t ≥ 13 tel que TI_t < TI_s pour tout
  s ∈ [t − 12 ; t + 12] ∖ {t} et TI_t ≤ x_stat − 0,5 Δ, cherché tant que TI_{t+12} existe ; à défaut,
  premier t où |TI_t − (x_stat − Δ)| ≤ 0,1 point ; à défaut, non concluant. Numérateur
  100 Σ_{t=t_p+1}^{t_c+12} (ℓ_t − d_t)/n_a, d_t = ln(y_t/y_{t,c}) (d_t = 0 pour t < 0), ℓ droite de (t_p ; 0)
  à (t_c + 12 ; d_{t_c+12}) ; dénominateur x_stat − TI_{t_c}, en points. **Lecture B**, publiée en
  robustesse (M38) ; l'outil ne la fait entrer dans aucun verdict : même pic de valeur x_stat, même creux,
  pic daté et droite ancrée au pas t_p = −1. **Lecture D**, lettre de Ball (décision P534 du 12/12/2026,
  #261), publiée en robustesse ; l'outil ne la fait entrer dans aucun verdict : TI prolongée aux pas t < −1
  par la même moyenne centrée (x_s = x_stat pour s < 0), même creux t_c que la lecture C (non relu sur
  TI_{t_p}) ; pic t_p, dernier pas avant t_c strictement au-dessus de ses 12 voisins de chaque côté (aucun
  pic : non concluant, sans repli) ; dénominateur TI_{t_p} − TI_{t_c} ; droite partant de (t_p ; 0). La
  lecture A du critère d'origine (pic au pas −1 de valeur TI_{−1}, verdict publié, P454) sort de l'outil.
  Contrôle du plateau (raison de P533, #261), sur la trajectoire choquée de chaque mesure, avant toute
  grandeur : les glissements x_s du registre des prix de l'état initial résolu (s ∈ [−12 ; −1]) valent
  x_stat à 1e−9 point près ; refus typé (`MesureRefusee`) sinon ;
- A = 1/(λ_e λ_w β (1 + π̄₀)), B = (6,5/12)/(λ_w β (1 + π̄₀)), résidu SR_U(H) − A − B ;
- SR_U^lin : somme de la réponse linéaire de U à l'échelon de π* (forçage par la colonne structurelle de
  π*, `colonnes_hors_spectre`), sur la jacobienne réduite de l'outil de S1 (`outils/linearisation.py`),
  restreinte au complémentaire spectral de la racine nominale (décomposition modale, mesure de `macro`
  du rang 3, `modes.py`, versée ici) ; somme sur k = 1, …, T de l'écart transitoire x_k − x_∞ (U_t du
  moteur = x_{t+1}), infinie en forme close ; les deux régimes de l'emploi, critère T3 contre « baisse ».

**Horizon** : H = max(720 ; ⌈20 t½⌉), t½ = ln 0,5/ln ρ_c, ρ_c pire des deux régimes lu par
`lecture_du_socle` à la branche et au π̄₀ de la mesure, fixé avant chaque simulation.

**Contrôles** (non concluant si l'un échoue) : R0, |U_{t,c} − U^eq| ≤ 1e−12 sur [0 ; H − 1] ; R1,
|SR(H) − SR(H′)| ≤ 1e−3 SR(H), H′ = ⌈0,75 H⌉, pour SR_U et SR_Y ; R2, |SR_U^lin(∞) − SR_U^lin(H)|
≤ 1e−3 SR_U^lin(∞) ; R3, |U_{H−1} − U_{H−1,c}| ≤ 1e−6 et |ln(y_{H−1}/y_{H−1,c})| ≤ 1e−6 ; R4, aucun
`ArretNoyau` ni `ArretMoteur` ni refus ; charge de U sur le vecteur nominal ≤ 1e−6. R2 et la charge
nominale portent sur la forme linéaire : exigés à π̄₀ = 2 % ; mesurés et publiés à 10 % ; sur les points
de grille (`--grille`) et les branches de sensibilité, mesurés sans forme linéaire, seuls R0, R1, R3, R4
et le creux de SR_Y^Ball sont exigés.

**Verdicts** (à π̄₀ = 2 %) : borne de la règle, SR_Y^Ball ≤ 2,92 % (C2) ; T3, |SR_U(H)/SR_U^lin(∞) − 1|
≤ 1 % (régime « baisse ») ; sensibilité, |SR_U^branche/SR_U^réf − 1| ≤ 1 % aux branches a_π et a_I ×0,5
et ×2, contrôles R0 à R4 exigés sur chaque branche ; mode identifié D5, |λ| < 1 − 1e−6. C4 bis, publié
sans seuil : SR_Y^Ball aux mêmes branches ; si une branche dépasse la borne, le verdict tenu se publie
« tenu, non robuste à <branche> ». C6, publié sans seuil : t_c en tours, en regard des 2 à 29 trimestres de
Ball (1994, tableau 5.1, p. 167), k_O, les quatre grandeurs de `jeu`. À π̄₀ = 10 %, les mêmes grandeurs
sont publiées sans verdict. Portée déclarée : le ratio est mesuré pour une baisse d'un point ; il croît
faiblement avec la taille de la baisse et avec l'inflation de départ, la borne n'est vérifiée que pour ce
choc, et la mesure par taille reste à publier (#325 ; Ball exige une baisse d'au moins 2 points).

**Mode identifié D5** : racine réelle positive restante (hors racines déclarées) de plus grand module
(règle d'identification de l'outil, déclarée : à la calibration indicative, elle rend les trois valeurs de
`macro`, 0,996933, 0,996188 et 0,995840 à 0, 2 et 10 %) ; publiée à 1e−8 aux trois π̄ et par régime, avec
ses charges (vecteurs normés à 1 en norme infinie), son conditionnement, sa sensibilité à λ_ti, a_I et λ_e
×0,5 et ×2, et la racine suivante (plus grande racine restante hors de la dominante et de D5), qui signale
une coalescence d'autres racines en paire complexe (λ_ti ×2). Révision prospective de la règle (décision du
mainteneur du 02/12/2026) : sur une branche, si la plus grande racine réelle positive restante est sous la
fenêtre de coalescence [v − s ; d + s] (d et v : D5 et sa voisine réelle à la référence, même π̄ et même
régime ; s = d − v), ou s'il n'y a aucune racine réelle positive restante, D5 a coalescé avec sa voisine
réelle (la position de la plus grande racine réelle positive par rapport à la borne basse v − s décide, non
l'absence de racine réelle dans la fenêtre : une racine réelle positive sous v − s n'empêche pas la
coalescence, une racine réelle au-dessus de d + s reste D5) : la paire complexe restante de plus grand
module dans la fenêtre et de partie imaginaire au plus s (garde de coalescence, qui écarte une paire
étrangère de la fenêtre), hors de la paire dominante, est publiée (module, argument) avec la mention « D5 coalescé
avec sa voisine réelle » (cas de λ_ti ×0,5 à 2 %), au lieu de la plus grande racine réelle positive restante.
À la référence, D5 s'identifie sans fenêtre (règle réelle) ; sans voisine réelle, ou si s = 0, la fenêtre
est publiée « — » et seule la détection de coalescence est désactivée sur les branches.

**Quatre grandeurs de `jeu`** (critère 19 (e) (ii), précision prospective) : écart transitoire e_t,
(π_t − π_{t,c}) + Δ pour le glissement π_t = P_t/P_{t−12} − 1, ln(y_t/y_{t,c}) pour la production ; cran
de 0,1 point (glissement) et 0,1 % (production) ; e_60 ; t*, premier tour à partir duquel |e_t| < 1 cran
jusqu'à H − 1 ; parts de SR_U et SR_Y payées aux tours 60 et 120, pic du chômage, tour des 90 % de SR_U(H) ;
dépassement après le premier changement de signe de e_t (signe, ampleur maximale, tour), cherché parmi
les seuls e_t de signe opposé au signe initial.

**Règle de choix** (`--grille`, C3) : G′ = {0,20 ; 0,30 ; … ; 4,00}, 39 points, complétée du contrôle de
monotonie M = {5 ; 6 ; … ; 12} ; λ_e retenu = min{λ ∈ G′ : SR_Y^Ball(λ′) ≤ 2,92 % pour tout λ′ ≥ λ de
G′ ∪ M}, sur la valeur non arrondie ; si la courbe remonte entre deux points consécutifs de G′ ∪ M
(courbe non monotone, même sans effet sur le point retenu ; un λ retenu différent du premier point qui
tient la borne en est un cas), ou si λ retenu dépasse 4, non concluant (arrêt pour rapport). La courbe
publiée par la dernière exécution est `COURBE_PUBLIEE` (G′ puis M, valeurs à six décimales) ; les tests la
remesurent autour de la borne et lui appliquent la règle, sans réexécuter la grille. **Deux verdicts séparés**,
une ligne chacun : la borne (SR_Y^Ball ≤ 2,92 % à λ_e de la table) et la règle de choix (λ_e de la table = λ
retenu). Depuis le rappel de dette (#338), la borne n'est pas tenue et la règle de choix est non concluante (la courbe
remonte) : λ_e = 2,5 est gardé et recalé une seule fois, après l'instruction de a_π et a_I (P688, #322). Le code 1 dit la
borne manquée, voulu.
Règle antérieure, gardée comme trace (verdict « tenu » à λ_e = 0,30, publié, P454) : G_λ = {0,20 ; 0,21 ;
… ; 0,60}, borne 11,7 % de L. Ball, NBER WP 4306, 1993, tableau III, source antérieure, à l'échelle d'un
trimestre (sommes d'écarts trimestriels : le rapport au chapitre de 1994 est exactement 4).

**Commande** : `uv run python outils/ratio_de_sacrifice.py [--grille] [--strict]`. Codes de sortie sous
`--strict` : 0 tenu, 1 non tenu, 2 non concluant (refus typé du moteur ou de l'outil de S1 compris) ; sans
`--strict`, toujours 0. Refus typés : `LinearisationRefusee` (outil de S1), `HorsDomaine` et
`ReferenceNonPubliee` (script de l'état stationnaire), `EtatStationnaireInexistant`, `NormalisationHorsDomaine`
et `EchelleNonRepresentable` (couche des scénarios), `ArretNoyau`, `ArretMoteur` et `MesureRefusee` (outil) ;
toute autre exception remonte. Exception : un refus typé de la mesure d'une valeur liée de la lecture D
(hors verdict) est publié sur sa ligne, « non concluant », la valeur déclarée non reproduite, sans effet
sur le code de sortie ni sur les verdicts (#261).

**Liaison au texte (P242, étendue).** `VALEURS_PUBLIEES` porte λ_e retenu, SR_U, SR_Y et SR_Y^Ball à 2 %,
et SR_Y^Ball sous la lecture D à λ_e = 2,3, 2,4 et 2,5 (catégorie D, paramétrée par λ_e, hors verdict,
publiée par la commande sans option ; le λ retenu sous D est publié par `--grille`, sans liaison au texte) ;
`tests/unitaires/test_ratio_de_sacrifice.py` vérifie qu'elles figurent hors de `\\barre{…}` dans leur
section de la spécification. Un commit `docs:` qui les republie peut modifier ces seuls littéraux.

Fragilité déclarée : l'outil dépend de noms de modules de test chargés par leur chemin (précédent :
`outils/rattrapage_du_niveau_des_prix.py`).
"""

from __future__ import annotations

import argparse
import dataclasses
import importlib.util
import math
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from nations.assemblage import socle as assemblage
from nations.moteur import ordonnanceur as ordo
from nations.moteur.diagnostics import ArretMoteur
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES
from nations.noyau.diagnostics import ArretNoyau
from nations.observation.observateur import FinDePas
from nations.scenarios.initial import EchelleNonRepresentable, NormalisationHorsDomaine
from nations.scenarios.stationnaire import EtatStationnaireInexistant

RACINE = Path(__file__).resolve().parents[1]
INVARIANTS = RACINE / "tests" / "invariants"
OUTILS = RACINE / "outils"

N_A = 12
DELTA = 0.01  # baisse de la cible, fraction par an (1 point)
PI_CRITERE = 0.02  # π̄₀ du critère
PI_PUBLIE = 0.10  # π̄₀ publié sans critère
POINTS_PI_D5 = (0.0, 0.02, 0.10)
GRILLE = tuple(round(0.20 + 0.10 * k, 2) for k in range(39))  # G′, par an, 39 points (C3)
GRILLE_MONOTONIE = tuple(float(k) for k in range(5, 13))  # M, contrôle de monotonie, par an (C3)
LAMBDA_MAXIMAL = 4.0  # point retenu au-delà : arrêt pour rapport (C3)
# C2 : % d'une année de production par point de baisse de l'inflation tendancielle. L. Ball, « What
# Determines the Sacrifice Ratio? », chap. 5 de N. G. Mankiw (dir.), *Monetary Policy*, University of
# Chicago Press pour le NBER, 1994 (NBER c8332), tableau 5.3, p. 170 : données trimestrielles, maximum des
# neuf moyennes par pays (Allemagne, 2,92) ; définitions p. 157 et 160-161 ; vérifié sur le PDF du NBER le
# 02/12/2026. Source antérieure, à l'échelle d'un trimestre : NBER WP 4306, 1993, tableau III, 11,7.
BORNE_BALL = 2.92
OKUN_BALL = 2.0  # coefficient d'Okun de Ball (1994, note 5, p. 170), au lieu du 2,5 de WP 4306, p. 3
TC_BALL = (2, 29)  # durées des épisodes de Ball (1994, tableau 5.1, p. 167), en trimestres
H_MIN = 720
DEMI_VIES = 20  # H = max(720 ; ⌈20 t½⌉)
DEMI_FENETRE_TI = 13  # moyenne centrée de 27 tours (9 trimestres de Ball)
DEMI_FENETRE_CREUX = 12  # 4 trimestres de part et d'autre
PAS_DU_PIC = -(DEMI_FENETRE_TI + 1)  # −14 : dernier pas du plateau de TI, lecture C (M38, #244)
PAS_DU_PIC_B = -1  # lecture B, publiée en robustesse (M38) ; l'outil ne la fait entrer dans aucun verdict
PREMIER_PAS_PROLONGE = -(2 * DEMI_FENETRE_TI + 1)  # −27 : premier pas de TI prolongée (lecture D, plateau)
FRACTION_CREUX = 0.5  # TI_{t_c} ≤ x_stat − 0,5 Δ
TOLERANCE_REPLI = 0.1  # point : règle de repli du creux
# point : contrôle du plateau, max |x_s − x_stat| sur les glissements du registre de l'état initial résolu,
# s ∈ [−12 ; −1] (#261, point 3). Écart mesuré : 2,9e−13 point à π̄₀ = 2 %, nul à 0 et 10 % ; une erreur ε
# sur la valeur du pic déplace SR_Y^Ball d'environ 2,6 ε, et 1e−9 reste très en deçà de la demi-unité de
# la 4e décimale publiée.
TOLERANCE_PLATEAU = 1e-9
FRACTION_H_PRIME = 0.75
SEUIL_R0 = 1e-12
SEUIL_R1 = 1e-3
SEUIL_R2 = 1e-3
SEUIL_R3 = 1e-6
SEUIL_T1 = 1e-11  # fraction-années, absolu (seuil de #131)
SEUIL_T3 = 0.01
SEUIL_SENSIBILITE = 0.01
SEUIL_CHARGE_NOMINALE = 1e-6
BANDE_D5 = 1e-6
REGIME_DU_CRITERE = "baisse"
RETARD_DU_GLISSEMENT = 6.5 / 12  # B : retard du glissement lu par BC3, en années
BRANCHES_DE_SENSIBILITE = (("a_pi", 0.5), ("a_pi", 2.0), ("a_I", 0.5), ("a_I", 2.0))
LIBELLES_TYPOGRAPHIQUES = {"a_pi": "a_π", "a_I": "a_I"}  # noms publiés des branches (verdict de C4 bis)
BRANCHES_D5 = (("lambda_ti", 0.5), ("lambda_ti", 2.0), ("a_I", 0.5), ("a_I", 2.0),
               ("lambda_e", 0.5), ("lambda_e", 2.0))
CHARGES_D5 = {"droite": ("B_Bk", "K_vol", "K", "L", "r_hat_etoile"),
              "gauche": ("W", "K", "ti", "K_vol", "D_H")}
TOURS_PARTIELS = (60, 120)
TOUR_E = 60
CRAN = 0.001  # 0,1 point (glissement) ou 0,1 % (production), en fraction
PART_DU_COUT = 0.9
SEUIL_PARTIE_IMAGINAIRE = 1e-12
MENTION_COALESCENCE = "D5 coalescé avec sa voisine réelle"

# Courbe SR_Y^Ball(λ) publiée par la dernière exécution de `--grille` (λ, % d'une année de production par
# point, six décimales), à π̄₀ = 2 %, G′ puis M, sous la lecture C du pic (M38, #244), tête de la mesure :
# `TETE_DE_LA_COURBE` (λ_e passé explicitement à chaque point, la table n'entre pas dans la courbe). Aucun
# contrôle R en échec ; remontées : `remontees`, jugées par `tests/unitaires/test_ratio_de_sacrifice.py`.
# `tests/invariants/test_ratio_de_sacrifice.py` remesure la courbe à λ_e = 2,3, 2,4 et 2,5 : une courbe périmée y
# échoue. La courbe d'avant #340 (tête a677ec9, λ retenu 2,5) reste dans
# `outils/fermeture_complements.py` (`COURBE_DU_STATU_QUO`).
TETE_DE_LA_COURBE = "e25dd76"  # commit dont l'outil a mesuré la courbe
COURBE_PUBLIEE: tuple[tuple[float, float], ...] = (
    (0.20, -0.315365), (0.30, -0.163340), (0.40, 8.117568), (0.50, 7.109596), (0.60, 6.368138),
    (0.70, 5.887514), (0.80, 5.464596), (0.90, 5.084257), (1.00, 4.813607), (1.10, 4.604263),
    (1.20, 4.414418), (1.30, 4.241406), (1.40, 4.113631), (1.50, 3.966435), (1.60, 3.858999),
    (1.70, 3.730178), (1.80, 3.637741), (1.90, 3.551276), (2.00, 3.470177), (2.10, 3.393867),
    (2.20, 3.322019), (2.30, 3.281011), (2.40, 3.216424), (2.50, 3.180941), (2.60, 3.147513),
    (2.70, 3.091484), (2.80, 3.062353), (2.90, 3.034819), (3.00, 3.008755), (3.10, 2.984056),
    (3.20, 2.938227), (3.30, 2.916405), (3.40, 2.895656), (3.50, 2.875907), (3.60, 2.857093),
    (3.70, 2.839160), (3.80, 2.801259), (3.90, 2.785260), (4.00, 2.769961),
    # contrôle de monotonie M
    (5.00, 2.628335), (6.00, 2.505801), (7.00, 2.308170), (8.00, 2.238745), (9.00, 2.179370),
    (10.00, 2.149963), (11.00, 2.103604), (12.00, 2.082807),
)

SECTION_CALIBRATION = "tab:calibration"
SECTION_ANTICIPATION = "sec:banque_centrale-anticipation"
SECTION_CALIBRATION_TEXTE = "sec:calibration"  # texte de la section, hors du tableau (lecture D)
SANS_VALEUR_D = "sans valeur sous la lettre de Ball"  # littéral publié quand la lecture D n'a pas de pic (#340)
# (section, grandeur, valeur publiée, fonction de calcul dans l'unité publiée, catégorie, λ_e de la mesure) ;
# catégorie T : trajectoire du moteur depuis l'état initial résolu, λ_e de la table (None), deux décimales ;
# P : paramètre de la table ; D : SR_Y^Ball sous la lecture D (robustesse, hors verdict, P534, #261),
# trajectoire mesurée à π̄₀ = 2 % et au λ_e donné, quatre décimales.
VALEURS_PUBLIEES: tuple[tuple[str, str, str, object, str, float | None], ...] = (
    (SECTION_CALIBRATION, "λ_e retenu, par an", "2,5", lambda m: m.parametres["lambda_e"], "P", None),
    (SECTION_ANTICIPATION, "SR_U(H), années-point de chômage par point, π̄₀ = 2 %", "2,58",
     lambda m: m.sr_u, "T", None),
    (SECTION_ANTICIPATION, "SR_Y(H), % d'une année de production par point, π̄₀ = 2 %", "2,94",
     lambda m: m.sr_y, "T", None),
    (SECTION_ANTICIPATION, "SR_Y^Ball, % d'une année de production par point, π̄₀ = 2 %", "3,18",
     lambda m: m.ball.valeur, "T", None),
    (SECTION_CALIBRATION_TEXTE, "SR_Y^Ball, lecture D, %, π̄₀ = 2 %, λ_e = 2,3", SANS_VALEUR_D,
     lambda m: m.ball_d.valeur, "D", 2.3),
    (SECTION_CALIBRATION_TEXTE, "SR_Y^Ball, lecture D, %, π̄₀ = 2 %, λ_e = 2,4", SANS_VALEUR_D,
     lambda m: m.ball_d.valeur, "D", 2.4),
    (SECTION_CALIBRATION_TEXTE, "SR_Y^Ball, lecture D, %, π̄₀ = 2 %, λ_e = 2,5", SANS_VALEUR_D,
     lambda m: m.ball_d.valeur, "D", 2.5),
)


# --------------------------------------------------------------------------
# Chargement par chemin
# --------------------------------------------------------------------------


def _charger(nom: str, chemin: Path):
    """Module chargé par son chemin ; un module de même nom venu d'un autre chemin est refusé."""
    if nom in sys.modules:
        deja = Path(sys.modules[nom].__file__).resolve()
        if deja != chemin.resolve():
            raise ImportError(f"module {nom} déjà chargé depuis {deja}, non {chemin}")
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[nom]
        raise
    return module


def modules():
    """(socle partiel, outil de linéarisation, module de S1), chargés par leur chemin."""
    socle = _charger("socle_partiel", INVARIANTS / "socle_partiel.py")
    lin = _charger("linearisation", OUTILS / "linearisation.py")
    s1 = _charger("ratio_stabilite_lineaire", INVARIANTS / "test_stabilite_lineaire.py")
    return socle, lin, s1


def valeur_de_la_table(nom: str) -> float:
    """Valeur du paramètre `nom` dans la table de référence qui le porte."""
    _, lin, s1 = modules()
    return lin.valeur_relue(PARAMETRES_DE_REFERENCE, s1.table_du_parametre(nom), nom)


# --------------------------------------------------------------------------
# Construction d'une branche
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Branche:
    pi: float
    valeurs: tuple  # (nom, valeur absolue) variés
    sentier: object
    ordonnanceur: object
    etat: object


def construire(pi: float, valeurs: dict | None = None) -> Branche:
    """Branche à π̄₀ = `pi`, paramètres `valeurs` (nom → valeur absolue) : re-résolus par le script s'ils
    sont portés par les tables alignées sur le sentier, variés par `varier` sinon (même construction que
    `construire` de S1, à valeur absolue) ; activité contrôlée (`controler_activite`)."""
    socle, lin, s1 = modules()
    valeurs = dict(valeurs or {})
    au_script = {n: v for n, v in valeurs.items() if n in s1.RESOLUS_PAR_LE_SCRIPT}
    aux_tables = {}
    for nom, v in valeurs.items():
        radical = s1.table_du_parametre(nom)
        if radical not in socle.PARAMETRES_DES_TABLES_DU_SENTIER:
            aux_tables.setdefault(radical, {})[nom] = v
    sentier = socle.sentier(pi, **au_script)
    parametres = dataclasses.replace(
        PARAMETRES_DE_REFERENCE,
        **{radical: varier(getattr(PARAMETRES_DE_REFERENCE, radical), **vals)
           for radical, vals in sorted(aux_tables.items())})
    o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(),
                       socle.parametres_du_sentier(sentier, parametres), assemblage.ENTREES_DU_SOCLE)
    lin.controler_activite(o.parametres, {(s1.table_du_parametre(n), n): v for n, v in valeurs.items()})
    return Branche(pi, tuple(sorted(valeurs.items())), sentier, o, socle.etat_initial(sentier))


def comparer(publie: str, mesure: float) -> tuple[float, float, bool]:
    """(écart, seuil, concordance) : arrondi au plus proche de la dernière décimale publiée (`comparer`
    d'`outils/etat_stationnaire.py`). `SANS_VALEUR_D` publié concorde avec une mesure sans valeur, et avec elle seule."""
    if publie == SANS_VALEUR_D:
        return math.nan, 0.0, math.isnan(mesure)
    socle, _, _ = modules()
    return socle.script().comparer(publie, mesure)


def parametre_effectif(branche: Branche, radical: str, nom: str) -> float:
    _, lin, _ = modules()
    return lin.valeur_relue(branche.ordonnanceur.parametres, radical, nom)


# --------------------------------------------------------------------------
# Lecture de S1 et horizon
# --------------------------------------------------------------------------


class MesureRefusee(Exception):
    """Refus typé de l'outil : horizon sans ρ_c dans ]0 ; 1[, forçage et linéarisation de S1 à des points
    différents, glissements du registre des prix antérieurs au choc hors du plateau x_stat. Non concluant dans
    `main`, comme les refus typés du moteur et de l'outil de S1."""


def horizon(rayon: float) -> tuple[float, int]:
    """(t½ en tours, H) : H = max(720 ; ⌈20 t½⌉), t½ = ln 0,5/ln ρ_c."""
    if not 0.0 < rayon < 1.0:
        raise MesureRefusee(f"ρ_c = {rayon!r} hors de ]0 ; 1[ : aucun horizon")
    t_demi = math.log(0.5) / math.log(rayon)
    return t_demi, max(H_MIN, math.ceil(DEMI_VIES * t_demi))


def lecture(branche: Branche):
    """Lecture de S1 (`lecture_du_socle`, contrôles de P428 compris)."""
    _, lin, _ = modules()
    return lin.lecture_du_socle(branche.etat, branche.ordonnanceur, branche.pi,
                                assemblage.ENTREES_SANS_SCENARIO)


# --------------------------------------------------------------------------
# Trajectoires
# --------------------------------------------------------------------------


class _Releve:
    """Observateur léger : U_t, π^e_{t+1}, P_t (état de fin du pas t) et y_t (variables du pas)."""

    __slots__ = ("U", "pi_e", "prix", "y")

    def __init__(self, etat):
        self.U, self.y, self.prix = [], [], []
        self.pi_e = [etat.pi_e]  # π^e_t d'ouverture, t = 0, …, H

    def relever(self, e):
        if type(e) is FinDePas:
            et = e.etat
            self.U.append(et.U)
            self.pi_e.append(et.pi_e)
            self.prix.append(et.registre_prix[0])
            self.y.append(dict(e.variables_du_pas)["y"])


@dataclass(frozen=True)
class Trajectoire:
    U: np.ndarray  # U_t, t = 0, …, H − 1
    y: np.ndarray  # y_t
    prix: np.ndarray  # P_k, k = −13, …, H − 1 (indice k + 13)
    pi_e: np.ndarray  # π^e_t, t = 0, …, H
    arret: Exception | None


def trajectoire(branche: Branche, nb_pas: int, choc: float) -> Trajectoire:
    """`nb_pas` pas depuis l'état résolu, π*_0 abaissé de `choc` (0 : contrôle apparié)."""
    etat = branche.etat
    if choc != 0.0:
        etat = dataclasses.replace(etat, pi_etoile=etat.pi_etoile - choc)
    releve = _Releve(etat)
    passe = list(reversed(etat.registre_prix))  # P_{−13}, …, P_{−1}
    entrees = assemblage.entrees_du_tour()
    arret = None
    try:
        for _ in range(nb_pas):
            etat = ordo.executer_pas(etat, entrees, branche.ordonnanceur, releve)
    except (ArretNoyau, ArretMoteur) as erreur:
        arret = erreur
    return Trajectoire(np.array(releve.U), np.array(releve.y), np.array(passe + releve.prix),
                       np.array(releve.pi_e), arret)


def paire(branche: Branche, nb_pas: int) -> tuple[Trajectoire, Trajectoire]:
    """(choquée, contrôle apparié)."""
    return trajectoire(branche, nb_pas, DELTA), trajectoire(branche, nb_pas, 0.0)


# --------------------------------------------------------------------------
# Grandeurs
# --------------------------------------------------------------------------


def _somme(x, fin: int) -> float:
    return math.fsum(x[:fin])


def sr_u(choc: Trajectoire, controle: Trajectoire, fin: int) -> float:
    """Σ_{t<fin} (U_t − U_{t,c})/(n_a Δ), années-point par point."""
    return _somme(choc.U - controle.U, fin) / (N_A * DELTA)


def sr_y(choc: Trajectoire, controle: Trajectoire, fin: int) -> float:
    """100 Σ_{t<fin} ln(y_{t,c}/y_t)/n_a, % d'une année de production par point."""
    return 100.0 * _somme(np.log(controle.y / choc.y), fin) / N_A


@dataclass(frozen=True)
class Ball:
    t_c: int | None
    regle: str  # « creux local » , « repli », « aucun »
    pas_du_pic: int | None  # t_p : −14 sous la lecture C, −1 sous la lecture B, pic strict sous D (None : aucun)
    ti_pic: float  # valeur du pic, points : x_stat sous C et B, TI_{t_p} sous D
    ti_creux: float  # TI_{t_c}, points
    denominateur: float  # ti_pic − TI_{t_c}, points
    numerateur: float  # % d'une année de production
    part_apres_creux: float  # part du numérateur sur ]t_c ; t_c + 12]
    valeur: float  # % par point


def _inflation_tendancielle(prix: np.ndarray, premier: int) -> tuple[np.ndarray, float]:
    """(TI_t pour t = `premier`, …, H − 14 (indice t − `premier`), x stationnaire), en points ; x_t =
    (P_t/P_{t−1})^{n_a} − 1, x_t = x_stat pour t < 0 (lu sur P_{−1}/P_{−2}) ; TI_t, moyenne centrée de x
    sur [t − 13 ; t + 13]. Pour t ≥ −1, la somme porte sur les mêmes termes, dans le même ordre, quel que
    soit `premier`."""
    x_stat = 100.0 * ((prix[12] / prix[11]) ** N_A - 1.0)
    x = 100.0 * ((prix[13:] / prix[12:-1]) ** N_A - 1.0)  # t = 0, …, H − 1
    nb = len(x)
    etendu = np.concatenate([np.full(DEMI_FENETRE_TI - premier, x_stat), x])  # t = premier − 13, …, H − 1
    largeur = 2 * DEMI_FENETRE_TI + 1
    ti = np.array([math.fsum(etendu[t - premier:t - premier + largeur]) / largeur
                   for t in range(premier, nb - DEMI_FENETRE_TI)])
    return ti, x_stat


def inflation_tendancielle(prix: np.ndarray) -> tuple[np.ndarray, float]:
    """(TI_t pour t = −1, …, H − 14 (indice t + 1), x stationnaire), en points ; x_t = (P_t/P_{t−1})^{n_a}
    − 1, x_t stationnaire pour t < 0 (lu sur P_{−1}/P_{−2}). TI_t = x_stat pour t ≤ −14 (plateau, valeur du
    pic des lectures C et B), sans calcul : découle du remplissage des glissements t < 0 par x_stat
    (hypothèse déclarée) et de `controler_le_plateau` sur les glissements effectifs du registre."""
    return _inflation_tendancielle(prix, -1)


def inflation_tendancielle_prolongee(prix: np.ndarray) -> tuple[np.ndarray, float]:
    """(TI_t pour t = −27, …, H − 14 (indice t + 27), x stationnaire), en points : TI prolongée aux pas
    t < −1 par la même moyenne centrée, x_s = x_stat pour s < 0 (lecture D) ; égale
    à `inflation_tendancielle` pour t ≥ −1."""
    return _inflation_tendancielle(prix, PREMIER_PAS_PROLONGE)


def controler_le_plateau(prix: np.ndarray) -> None:
    """Contrôle du plateau (raison de P533, #261, point 3) sur les prix de la trajectoire choquée (`prix`
    indexé par k + 13, registre de l'état initial résolu P_{−13}, …, P_{−1} en tête) : les glissements
    annualisés effectifs x_s = (P_s/P_{s−1})^{n_a} − 1, en points, s ∈ [−12 ; −1], valent x_stat (lu sur
    P_{−1}/P_{−2}) à `TOLERANCE_PLATEAU` près ; `MesureRefusee` sinon. TI_t = x_stat pour t ≤ −14 (valeur
    du pic des lectures C et B) découle du remplissage par x_stat des glissements t < 0 dans le calcul de TI
    (hypothèse déclarée) et de ce contrôle. x_0 n'est pas contrôlé : son égalité à x_stat sur le banc tient
    au délai du moteur (le choc de cible n'entre dans les prix qu'au pas 1, P524), non à la définition."""
    x_stat = 100.0 * ((prix[12] / prix[11]) ** N_A - 1.0)
    x_passe = 100.0 * ((prix[1:13] / prix[:12]) ** N_A - 1.0)  # s = −12, …, −1
    ecart = float(np.max(np.abs(x_passe - x_stat)))
    if not ecart <= TOLERANCE_PLATEAU:
        raise MesureRefusee(f"plateau absent : max |x_s − x_stat| = {ecart!r} point > {TOLERANCE_PLATEAU:g} "
                            "sur [−12 ; −1]")


def creux(ti: np.ndarray, pic: float) -> tuple[int | None, str]:
    """Creux t_c de l'inflation tendancielle (`ti` indexé par t + 1, t = −1, …), pic de valeur `pic`
    (x_stat, lectures C, B et D) : (t_c, règle).

    Creux local : premier t ∈ [13 ; dernier − 12] (12 voisins de chaque côté, TI_{t+12} existant) tel
    que TI_t ≤ pic − 0,5 Δ (une TI égale au seuil est retenue) et TI_t < TI_s pour tout
    s ∈ [t − 12 ; t + 12] ∖ {t}. L'inégalité stricte aux voisins est la lecture que l'outil fait de la lettre
    de Ball (« strictement inférieure aux voisins »), déclarée et non tranchée : deux minima voisins de même
    valeur ne forment pas de creux local, et la recherche passe au repli. Repli : premier t où
    |TI_t − (pic − Δ)| ≤ 0,1 point ; à défaut, aucun."""
    dernier = len(ti) - 2  # t maximal où TI_t existe
    seuil = pic - FRACTION_CREUX * DELTA * 100.0
    for t in range(DEMI_FENETRE_CREUX + 1, dernier - DEMI_FENETRE_CREUX + 1):
        v = ti[t + 1]
        if v > seuil:
            continue
        voisins = np.concatenate([ti[t + 1 - DEMI_FENETRE_CREUX:t + 1], ti[t + 2:t + 2 + DEMI_FENETRE_CREUX]])
        if np.all(v < voisins):
            return t, "creux local"
    cible = pic - DELTA * 100.0
    for t in range(dernier + 1):
        if abs(ti[t + 1] - cible) <= TOLERANCE_REPLI:
            return t, "repli (|TI − (x_stat − Δ)| ≤ 0,1 point)"
    return None, "aucun"


def _ball(choc: Trajectoire, controle: Trajectoire, pas_du_pic: int) -> Ball:
    """SR_Y^Ball, pic de valeur x_stat daté au pas `pas_du_pic` (t_p < 0) : droite de tendance de la
    production de (t_p ; 0) à (t_c + 12 ; d_{t_c+12}), somme des écarts ℓ_t − d_t sur t = t_p + 1, …,
    t_c + 12, d_t = 0 avant le choc ; `valeur` NaN si aucun creux, ou si t_c + 12 dépasse la trajectoire."""
    ti, x_stat = inflation_tendancielle(choc.prix)
    t_c, regle = creux(ti, x_stat)
    if t_c is None or t_c + DEMI_FENETRE_CREUX >= len(choc.y):
        return Ball(t_c, regle, pas_du_pic, x_stat, math.nan, math.nan, math.nan, math.nan, math.nan)
    numerateur, apres = _numerateur(choc, controle, pas_du_pic, t_c)
    denominateur = x_stat - ti[t_c + 1]
    return Ball(t_c, regle, pas_du_pic, x_stat, ti[t_c + 1], denominateur, numerateur,
                apres / numerateur if numerateur != 0.0 else math.nan, numerateur / denominateur)


def _numerateur(choc: Trajectoire, controle: Trajectoire, pas_du_pic: int, t_c: int) -> tuple[float, float]:
    """(numérateur, sa part sur t = t_c + 1, …, t_c + 12), % d'une année de production : somme des écarts
    ℓ_t − d_t sur t = t_p + 1, …, t_c + 12 à la droite de (t_p ; 0) à (t_c + 12 ; d_{t_c+12}), d_t = 0 avant
    le choc."""
    fin = t_c + DEMI_FENETRE_CREUX
    d = np.log(choc.y[:fin + 1] / controle.y[:fin + 1])
    pente = d[fin] / (fin - pas_du_pic)
    ecarts = [pente * (t - pas_du_pic) - (d[t] if t >= 0 else 0.0) for t in range(pas_du_pic + 1, fin + 1)]
    numerateur = 100.0 * math.fsum(ecarts) / N_A
    apres = 100.0 * math.fsum(ecarts[-DEMI_FENETRE_CREUX:]) / N_A  # t = t_c + 1, …, t_c + 12
    return numerateur, apres


def sr_y_ball(choc: Trajectoire, controle: Trajectoire) -> Ball:
    """SR_Y^Ball sous la lecture C du pic (M38, #244) : pic au dernier pas du plateau de TI, t_p = −14."""
    return _ball(choc, controle, PAS_DU_PIC)


def sr_y_ball_b(choc: Trajectoire, controle: Trajectoire) -> Ball:
    """SR_Y^Ball sous la lecture B, publiée en robustesse (M38) ; l'outil ne la fait entrer dans aucun
    verdict : pic de valeur x_stat, t_p = −1."""
    return _ball(choc, controle, PAS_DU_PIC_B)


def pic_d(ti_prolongee: np.ndarray, t_c: int) -> int | None:
    """Pic de la lecture D (lettre de Ball) : dernier pas t < t_c où TI prolongée (indice t + 27) est
    strictement au-dessus de ses 12 voisins de chaque côté ; None si aucun (règle « aucun pic », sans repli).
    Seuls les pas qui ont leurs 12 voisins de chaque côté sont candidats."""
    dernier = PREMIER_PAS_PROLONGE + len(ti_prolongee) - 1  # t maximal où TI_t existe
    for t in range(min(t_c - 1, dernier - DEMI_FENETRE_CREUX), PREMIER_PAS_PROLONGE + DEMI_FENETRE_CREUX - 1,
                   -1):
        i = t - PREMIER_PAS_PROLONGE
        v = ti_prolongee[i]
        voisins = np.concatenate([ti_prolongee[i - DEMI_FENETRE_CREUX:i],
                                  ti_prolongee[i + 1:i + 1 + DEMI_FENETRE_CREUX]])
        if np.all(v > voisins):
            return t
    return None


def sr_y_ball_d(choc: Trajectoire, controle: Trajectoire) -> Ball:
    """SR_Y^Ball sous la lecture D (lettre de Ball, P534, #261), publiée en robustesse ; l'outil ne la fait
    entrer dans aucun verdict : creux t_c de la lecture C (seuil x_stat − 0,5 Δ, non relu sur TI_{t_p}) ;
    pic t_p de `pic_d` sur TI prolongée, de valeur TI_{t_p} ; dénominateur TI_{t_p} − TI_{t_c} ; droite de
    (t_p ; 0) à (t_c + 12 ; d_{t_c+12}). `valeur` NaN si la lecture C n'a pas de valeur ou s'il n'y a aucun
    pic (`pas_du_pic` None)."""
    c = sr_y_ball(choc, controle)
    ti, _ = inflation_tendancielle_prolongee(choc.prix)
    t_p = pic_d(ti, c.t_c) if math.isfinite(c.valeur) else None
    if t_p is None:
        return Ball(c.t_c, c.regle, None, math.nan, c.ti_creux, math.nan, math.nan, math.nan, math.nan)
    ti_pic = ti[t_p - PREMIER_PAS_PROLONGE]
    numerateur, apres = _numerateur(choc, controle, t_p, c.t_c)
    denominateur = ti_pic - c.ti_creux
    return Ball(c.t_c, c.regle, t_p, ti_pic, c.ti_creux, denominateur, numerateur,
                apres / numerateur if numerateur != 0.0 else math.nan, numerateur / denominateur)


def identite_bc3(traj: Trajectoire, lambda_e: float, fin: int) -> float:
    """T1 : Σ_{t<T}(π_{t−1} − π^e_t)/n_a − (π^e_T − π^e_0)/λ_e, fraction-années ; π_{t−1} = P_{t−1}/P_{t−13}
    − 1 (même calcul que le registre)."""
    prix = traj.prix
    termes = [prix[t + 12] / prix[t] - 1.0 - traj.pi_e[t] for t in range(fin)]
    return math.fsum(termes) / N_A - (traj.pi_e[fin] - traj.pi_e[0]) / lambda_e


# --------------------------------------------------------------------------
# Forme linéaire (décomposition modale)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Lineaire:
    regime: str
    infini: float  # SR_U^lin(∞)
    a_horizon: float  # SR_U^lin(H)
    charge_nominale: float  # |composante U du vecteur propre nominal normé|
    arrivee_U: float  # U_∞ − U^eq (fraction)


def mention_de_retrait(ident, regime: str) -> str:
    """Motif du refus de la forme linéaire : le mode nominal est quasi double, son retrait d'une somme
    modale n'est pas robuste (la mention de S1, « sans effet sur ρ_c », ne s'applique pas ici)."""
    _, lin, _ = modules()
    return (f"{ident.nom} ({regime}) : racine quasi double (séparation {ident.separation:.3e} < "
            f"{lin.SEPARATION:g}, valeurs propres voisines {ident.voisines}) ; retrait du mode nominal non "
            "robuste dans la somme modale : SR_U^lin refusée")


def forme_lineaire(branche: Branche, lec, nb_pas: int) -> dict:
    """SR_U^lin par régime : x_{k+1} = J x_k + b, x_0 = 0, b colonne structurelle de π* × (−Δ)/s_π* ;
    U_t du moteur = x_{t+1} ; mode nominal (identifié par `identifier`) retiré ; refus si une autre valeur propre est à moins
    de `SEPARATION` du mode nominal (racine quasi double : retrait non robuste dans une somme modale)."""
    _, lin, _ = modules()
    e, o = branche.etat, branche.ordonnanceur
    carte = lin.carte_du_moteur(e, o, lin.coordonnees_du_socle(len(e.registre_prix) - 1), branche.pi,
                                assemblage.ENTREES_SANS_SCENARIO)
    j = carte.noms.index("pi_etoile")
    colonne = lin.colonnes_hors_spectre(carte, [j], lin.PAS_RELATIF)[:, 0]
    li = lec.linearisation
    if not np.array_equal(li.x0, carte.x0[[carte.noms.index(n) for n in li.noms]]):
        raise MesureRefusee("carte du forçage et linéarisation de S1 au point différent")
    b = colonne[[carte.noms.index(n) for n in li.noms]] * (-DELTA / carte.echelle[j])
    iU = li.noms.index("U")
    sU = li.echelle[iU]
    nominal = lin.racines_du_socle(li, lec.inverse_gamma)[0]
    rendus = {}
    for regime in lin.REGIMES:
        jac = li.jacobienne(regime)
        w, V = np.linalg.eig(jac)
        k_nom, ident = lin._identifier(jac, w, nominal)
        if ident.voisines:  # retrait d'une racine quasi double non robuste dans une somme modale (m1)
            raise lin.RacineNonAttribuable(mention_de_retrait(ident, regime))
        Wb = np.linalg.solve(V, b)
        infini = a_h = arrivee = 0.0
        for k in range(len(w)):
            if k == k_nom:
                continue
            lam = w[k]
            zs = Wb[k] / (1.0 - lam)
            arrivee += V[iU, k] * zs
            infini += -V[iU, k] * zs * lam / (1.0 - lam)
            a_h += -V[iU, k] * zs * lam * (1.0 - lam ** nb_pas) / (1.0 - lam)
        rendus[regime] = Lineaire(regime, float(infini.real) * sU / (N_A * DELTA),
                                  float(a_h.real) * sU / (N_A * DELTA),
                                  float(abs(V[iU, k_nom])), float(arrivee.real) * sU)
    return rendus


# --------------------------------------------------------------------------
# Mode identifié D5
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class ModeD5:
    valeur: float | None  # D5 réel : racine réelle positive restante de plus grand module ; None sinon
    paire: complex | None  # D5 coalescé avec sa voisine réelle : paire (représentant de partie imaginaire > 0)
    suivante: complex | None  # plus grande racine restante hors dominante et D5 (représentant Im ≥ 0)
    charges: dict  # côté → {nom: charge} (D5 réel seulement)
    conditionnement: float | None


@dataclass(frozen=True)
class FenetreD5:
    bas: float  # v − s
    haut: float  # d + s
    separation: float  # s = d − v > 0, borne aussi la partie imaginaire d'une paire coalescée


def fenetre_d5(lec, regime: str) -> FenetreD5 | None:
    """Fenêtre de coalescence de D5, lue à la référence (calibration de la table, même π̄ et même régime) :
    [v − s ; d + s], d et v les deux plus grandes racines réelles positives restantes (D5 et sa voisine
    réelle), s = d − v leur séparation ; None s'il y en a moins de deux ou si s = 0 (séparation non définie :
    la détection de coalescence est alors désactivée sur les branches, D5 y reste identifié par la règle
    réelle)."""
    reelles = sorted((z.real for z in lec.lectures[regime].restantes
                      if abs(z.imag) <= SEUIL_PARTIE_IMAGINAIRE and z.real > 0.0), reverse=True)
    if len(reelles) < 2 or reelles[0] == reelles[1]:
        return None
    d, v = reelles[0], reelles[1]
    return FenetreD5(v - (d - v), d + (d - v), d - v)


def mode_d5(lec, regime: str, fenetre: FenetreD5 | None) -> ModeD5:
    """Mode identifié D5 (règle d'identification de l'outil, déclarée, révisée de façon prospective par
    décision du mainteneur du 02/12/2026, #163) :

    1. D5 réel : la plus grande racine réelle positive restante (hors racines déclarées), si `fenetre` est
       None ou si elle est au moins à la borne basse de `fenetre` (`fenetre_d5`, lue à la référence) ; à la
       référence, D5 s'identifie sans fenêtre (`fenetre` = None : règle antérieure inchangée ; à la
       calibration indicative, elle rend les valeurs de `macro`, 0,996933, 0,996188 et 0,995840 à 0, 2 et
       10 %) ; sur une branche dont la référence n'a pas de fenêtre (pas de voisine réelle, ou s = 0), de
       même ;
    2. sinon (`fenetre` définie : D5 a coalescé si la plus grande racine réelle positive restante est sous
       la borne basse de la fenêtre ou s'il n'y en a aucune ; une racine réelle positive sous la borne
       basse n'empêche donc pas la coalescence), D5 coalescé avec sa voisine réelle : la paire complexe
       restante de plus grand module dans `fenetre` et de partie imaginaire |Im z| ≤ s (garde de
       coalescence : une paire étrangère de la fenêtre, par exemple 0,986 ± 0,028i à 10 % pour s = 0,0070,
       est écartée), hors de la paire dominante (première restante, si elle est complexe) ; publiée en
       (module, argument), sans charges ;
    3. sinon, D5 non identifié (ni valeur, ni paire).

    La borne haute d + s de `fenetre` n'agit que sur une paire ; un D5 réel peut la dépasser (η_r ×2 à 2 % :
    0,997180 > 0,997043).

    D5 réel : charges des vecteurs propres à droite et à gauche (coordonnées mises à l'échelle, normés à 1 en
    norme infinie) et conditionnement. `suivante` : plus grande racine restante hors de la dominante (et de
    sa conjuguée) et hors de D5 (et de sa conjuguée), qui signale une coalescence d'autres racines réelles en
    paire complexe (λ_ti ×2).

    Limite déclarée : `restantes` est celle de l'attribution identifiée par `lire_rayon`, dont la
    robustesse n'est contrôlée que sur ρ_c et λ* ; sur une branche à racine quasi double, la valeur
    D5 et `suivante`, s'ils ne sont pas la première restante, valent pour cette attribution."""
    _, lin, _ = modules()
    li = lec.linearisation
    jac = li.jacobienne(regime)
    restantes = [complex(z) for z in lec.lectures[regime].restantes]

    def hors(z, *exclues):
        return all(abs(z - x) > SEUIL_PARTIE_IMAGINAIRE and abs(z - x.conjugate()) > SEUIL_PARTIE_IMAGINAIRE
                   for x in exclues)

    reelles = [z.real for z in restantes if abs(z.imag) <= SEUIL_PARTIE_IMAGINAIRE and z.real > 0.0]
    valeur = (max(reelles) if reelles and (fenetre is None or max(reelles) >= fenetre.bas) else None)
    paire = None
    if valeur is None and fenetre is not None:
        dominante = restantes[0] if abs(restantes[0].imag) > SEUIL_PARTIE_IMAGINAIRE else None
        candidates = [z for z in restantes if SEUIL_PARTIE_IMAGINAIRE < z.imag <= fenetre.separation
                      and fenetre.bas <= abs(z) <= fenetre.haut and (dominante is None or hors(z, dominante))]
        paire = candidates[0] if candidates else None  # restantes triées par module décroissant
    d5 = complex(valeur) if valeur is not None else paire
    exclues = [restantes[0]] + ([d5] if d5 is not None else [])
    autres = [z for z in restantes if hors(z, *exclues)]
    suivante = complex(autres[0].real, abs(autres[0].imag)) if autres else None  # représentant Im ≥ 0
    if valeur is None:
        kappa = lin.conditionnement(jac, paire)[1] if paire is not None else None
        return ModeD5(None, paire, suivante, {}, kappa)
    w, V = np.linalg.eig(jac)
    k = int(np.argmin(np.abs(w - valeur)))
    wg, U = np.linalg.eig(jac.T)
    u = U[:, int(np.argmin(np.abs(wg - w[k])))].real
    v = V[:, k].real
    v, u = v / v[np.argmax(np.abs(v))], u / u[np.argmax(np.abs(u))]
    charges = {"droite": {n: float(v[li.noms.index(n)]) for n in CHARGES_D5["droite"]},
               "gauche": {n: float(u[li.noms.index(n)]) for n in CHARGES_D5["gauche"]}}
    _, kappa = lin.conditionnement(jac, w[k])
    return ModeD5(float(valeur), None, suivante, charges, kappa)


def publication_d5(d5: ModeD5) -> str:
    """D5 tel que publié : valeur réelle à 1e−8, paire coalescée (module, argument), ou non identifié."""
    if d5.valeur is not None:
        return f"{d5.valeur:.8f}"
    if d5.paire is not None:
        return (f"paire de module {abs(d5.paire):.8f} et d'argument ±{np.angle(d5.paire):.8f} rad "
                f"({_z(d5.paire)}, {MENTION_COALESCENCE})")
    return "non identifié"


# --------------------------------------------------------------------------
# Mesure complète à un π̄₀
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Mesure:
    pi: float
    parametres: dict
    rayon: float
    t_demi: float
    H: int
    arrets: dict
    sr_u: float
    sr_u_prime: float
    sr_y: float
    sr_y_prime: float
    ball: Ball  # lecture C (M38)
    ball_b: Ball  # lecture B, publiée en robustesse (M38) ; dans aucun verdict de l'outil
    ball_d: Ball  # lecture D, lettre de Ball, publiée en robustesse (P534, #261) ; dans aucun verdict
    lineaire: dict
    r0: float  # max |U_{t,c} − U^eq|
    r3_U: float
    r3_y: float
    identite_t1: float
    partiels_u: dict  # T → SR_U(T)
    partiels_y: dict
    choc: Trajectoire
    controle: Trajectoire


def mesurer(pi: float, valeurs: dict | None = None, *, avec_lineaire: bool = True) -> Mesure:
    """Paire de trajectoires sur H (lu par S1 à la branche) et grandeurs du § 2 ; plateau de TI contrôlé
    sur la trajectoire choquée avant toute grandeur (`controler_le_plateau`, `MesureRefusee` sinon)."""
    branche = construire(pi, valeurs)
    lec = lecture(branche)
    t_demi, H = horizon(lec.rayon)
    choc, controle = paire(branche, H)
    controler_le_plateau(choc.prix)
    p = {n: parametre_effectif(branche, r, n) for r, n in (
        ("banque_centrale", "lambda_e"), ("banque_centrale", "a_pi"), ("banque_centrale", "a_I"),
        ("travail", "lambda_w"), ("travail", "beta"), ("travail", "U_eq"), ("investissement", "lambda_ti"))}
    arrets = {"choquée": choc.arret, "contrôle": controle.arret}
    lineaire = forme_lineaire(branche, lec, H) if avec_lineaire else {}
    if any(a is not None for a in arrets.values()):
        nan = math.nan
        return Mesure(pi, p, lec.rayon, t_demi, H, arrets, nan, nan, nan, nan,
                      Ball(None, "aucun", PAS_DU_PIC, nan, nan, nan, nan, nan, nan),
                      Ball(None, "aucun", PAS_DU_PIC_B, nan, nan, nan, nan, nan, nan),
                      Ball(None, "aucun", None, nan, nan, nan, nan, nan, nan), lineaire, nan, nan,
                      nan, nan, {}, {}, choc, controle)
    h_prime = math.ceil(FRACTION_H_PRIME * H)
    return Mesure(
        pi, p, lec.rayon, t_demi, H, arrets, sr_u(choc, controle, H), sr_u(choc, controle, h_prime),
        sr_y(choc, controle, H), sr_y(choc, controle, h_prime), sr_y_ball(choc, controle),
        sr_y_ball_b(choc, controle), sr_y_ball_d(choc, controle), lineaire,
        float(np.max(np.abs(controle.U - p["U_eq"]))), float(abs(choc.U[-1] - controle.U[-1])),
        float(abs(math.log(choc.y[-1] / controle.y[-1]))), identite_bc3(choc, p["lambda_e"], H),
        {T: sr_u(choc, controle, T) for T in TOURS_PARTIELS},
        {T: sr_y(choc, controle, T) for T in TOURS_PARTIELS}, choc, controle)


def decomposition(m: Mesure) -> tuple[float, float, float]:
    """(A, B, résidu SR_U(H) − A − B)."""
    p = m.parametres
    lwb = p["lambda_w"] * p["beta"] * (1.0 + m.pi)
    a = 1.0 / (p["lambda_e"] * lwb)
    b = RETARD_DU_GLISSEMENT / lwb
    return a, b, m.sr_u - a - b


def controles(m: Mesure) -> list[tuple[str, bool]]:
    """R0 à R4 et charge nominale (libellé, tenu)."""
    sortie = [("R4 : aucun ArretNoyau ni ArretMoteur : "
               + (", ".join(f"{k} : {a!r}" for k, a in m.arrets.items() if a is not None) or "aucun"),
               all(a is None for a in m.arrets.values()))]
    if not sortie[0][1]:
        return sortie
    sortie.append((f"R0 : max |U_t,c − U^eq| = {m.r0:.2e} ≤ {SEUIL_R0:g}", m.r0 <= SEUIL_R0))
    for nom, x, xp in (("SR_U", m.sr_u, m.sr_u_prime), ("SR_Y", m.sr_y, m.sr_y_prime)):
        ecart = abs(x - xp)
        sortie.append((f"R1 : |{nom}(H) − {nom}(H′)| = {ecart:.3e} ≤ {SEUIL_R1:g} × {abs(x):.4f}",
                       ecart <= SEUIL_R1 * abs(x)))
    for regime, li in sorted(m.lineaire.items()):
        reste = abs(li.infini - li.a_horizon)
        sortie.append((f"R2 ({regime}) : |SR_U^lin(∞) − SR_U^lin(H)| = {reste:.3e} ≤ {SEUIL_R2:g} × "
                       f"{abs(li.infini):.4f}", reste <= SEUIL_R2 * abs(li.infini)))
        sortie.append((f"charge de U sur le vecteur nominal ({regime}) = {li.charge_nominale:.1e} ≤ "
                       f"{SEUIL_CHARGE_NOMINALE:g}", li.charge_nominale <= SEUIL_CHARGE_NOMINALE))
    sortie.append((f"R3 : |U_(H−1) − U_(H−1),c| = {m.r3_U:.2e}, |ln(y_(H−1)/y_(H−1),c)| = {m.r3_y:.2e} ≤ "
                   f"{SEUIL_R3:g}", m.r3_U <= SEUIL_R3 and m.r3_y <= SEUIL_R3))
    sortie.append((f"creux de SR_Y^Ball : t_c = {m.ball.t_c} ({m.ball.regle})",
                   m.ball.t_c is not None and math.isfinite(m.ball.valeur)))
    return sortie


# --------------------------------------------------------------------------
# Quatre grandeurs de `jeu` (§ 4)
# --------------------------------------------------------------------------


def ecarts_transitoires(m: Mesure) -> dict:
    """Écarts transitoires e_t (fraction), t = 0, …, H − 1 : glissement et production."""
    pc, pk = m.choc.prix, m.controle.prix
    gl = (pk[13:] / pk[1:-12] - 1.0)  # P_t/P_{t−12} − 1, contrôle
    gc = (pc[13:] / pc[1:-12] - 1.0)
    return {"glissement": (gc - gl) + DELTA, "production": np.log(m.choc.y / m.controle.y)}


def t_etoile(e: np.ndarray) -> int | None:
    """Premier tour à partir duquel |e_t| < 1 cran jusqu'à H − 1."""
    hors = np.flatnonzero(np.abs(e) >= CRAN)
    if len(hors) == 0:
        return 0
    return int(hors[-1]) + 1 if hors[-1] + 1 < len(e) else None


def depassement(e: np.ndarray) -> tuple[int, float, int] | None:
    """(signe, ampleur maximale signée, tour) après le premier changement de signe de e_t, cherchée parmi
    les seuls e_t de signe opposé au signe initial (un retour au signe initial n'est pas un dépassement) ;
    None sans changement de signe (signes stricts, zéros exacts ignorés)."""
    non_nuls = np.flatnonzero(e != 0.0)
    if len(non_nuls) == 0:
        return None
    signe0 = np.sign(e[non_nuls[0]])
    opposes = np.flatnonzero(np.sign(e) == -signe0)
    if len(opposes) == 0:
        return None
    k = int(opposes[int(np.argmax(np.abs(e[opposes])))])
    return int(np.sign(e[k])), float(e[k]), k


def cumul_maximal(m: Mesure) -> tuple[float, int]:
    """(max_T SR_U(T), T), T ∈ [1 ; H] : maximum du cumul de SR_U et son horizon T (somme des tours 0 à T − 1),
    publiés sans seuil (T2′, correction prospective de T2, décision du mainteneur du 02/12/2026)."""
    cumul = np.cumsum((m.choc.U - m.controle.U)[:m.H])
    fin = int(np.argmax(cumul)) + 1
    return sr_u(m.choc, m.controle, fin), fin


def quatre_grandeurs(m: Mesure) -> dict:
    e = ecarts_transitoires(m)
    du = m.choc.U - m.controle.U
    cumul = np.cumsum(du)
    total = cumul[-1]
    quatre_vingt_dix = int(np.argmax(cumul >= PART_DU_COUT * total)) if total > 0 else None
    pic = int(np.argmax(du))
    return {
        "e_60": {k: v[TOUR_E] for k, v in e.items()},
        "t_etoile": {k: t_etoile(v) for k, v in e.items()},
        "parts": {T: (m.partiels_u[T] / m.sr_u, m.partiels_y[T] / m.sr_y) for T in TOURS_PARTIELS},
        "pic_U": (float(du[pic]), pic),
        "tour_90": quatre_vingt_dix,
        "depassement": {k: depassement(v) for k, v in e.items()},
    }


# --------------------------------------------------------------------------
# Règle de choix de λ_e
# --------------------------------------------------------------------------


def regle(courbe) -> tuple[float | None, float | None]:
    """(λ retenu par la règle C3, premier point qui tient la borne), sur `courbe` [(λ, SR_Y^Ball)], G′ et
    contrôle de monotonie M compris, triée par λ croissant ; valeurs non arrondies ; un SR_Y^Ball non fini
    ne tient pas la borne. Un λ retenu hors de G′ (dans M) signale qu'aucun point de G′ ne tient la règle."""
    points = sorted(courbe)
    tient = [math.isfinite(s) and s <= BORNE_BALL for _, s in points]
    retenu = None
    for i in range(len(points)):
        if all(tient[i:]):
            retenu = points[i][0]
            break
    premier = next((lam for (lam, _), t in zip(points, tient) if t), None)
    return retenu, premier


def remontees(courbe) -> list[float]:
    """Points de `courbe` [(λ, SR_Y^Ball)], dans l'ordre de la grille, où SR_Y^Ball remonte par rapport au point
    précédent (courbe non monotone : cas d'arrêt de C3). Précondition : points finis (une comparaison à un
    NaN est fausse) ; les points non finis sont rangés dans `non_concluants` par `executer_grille` avant le
    test de monotonie."""
    return [b for (_, sa), (b, sb) in zip(courbe, courbe[1:]) if sb > sa]


def point_de_grille(lam: float) -> dict:
    """SR_Y^Ball à λ_e = `lam`, π̄₀ = 2 %, sur H lu par S1 à la branche (sans forme linéaire) ; contrôles
    R0, R1, R3, R4 et creux (`controles`)."""
    m = mesurer(PI_CRITERE, {"lambda_e": lam}, avec_lineaire=False)
    return {"lambda": lam, "H": m.H, "rayon": m.rayon, "ball": m.ball, "ball_b": m.ball_b, "ball_d": m.ball_d,
            "sr_u": m.sr_u,
            "sr_y": m.sr_y,
            "arret": any(a is not None for a in m.arrets.values()), "controles": controles(m)}


# --------------------------------------------------------------------------
# Sortie
# --------------------------------------------------------------------------


def tete_git() -> str:
    try:
        return subprocess.run(["git", "-C", str(RACINE), "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as erreur:
        return f"indisponible ({erreur})"


ENTETE_BANC = ("socle complet, blocs 2 à 9 réels, table T1, ν_G = 1,15, BC2 en logarithme (bloc 8 réel), "
               "état initial résolu, n_a = 12 ; choc : π*_0 − Δ, Δ = 1 point, permanent ; contrôle apparié")


def _f(x, fmt=".4f") -> str:
    return "—" if x is None or (isinstance(x, float) and not math.isfinite(x)) else format(x, fmt)


def _z(z) -> str:
    if z is None:
        return "—"
    return f"{z.real:.8f}" if abs(z.imag) <= SEUIL_PARTIE_IMAGINAIRE else f"{z.real:.8f} ± {abs(z.imag):.8f}i"


def texte_lecture_d(bd: Ball, bl: Ball) -> str:
    """Ligne de la lecture D (robustesse, sans verdict), en regard de la lecture C `bl`."""
    if bd.pas_du_pic is None:
        return (f"SR_Y^Ball, lecture D (robustesse, sans verdict ; lettre de Ball) : aucun pic strict de TI "
                f"avant t_c = {bd.t_c}, non concluant")
    return (f"SR_Y^Ball, lecture D (robustesse, sans verdict ; lettre de Ball : pic strict de TI prolongée au "
            f"pas {bd.pas_du_pic}, TI_tp = {bd.ti_pic:.6f}, TI_tp − x_stat = {bd.ti_pic - bl.ti_pic:+.6f} point) "
            f"= {_f(bd.valeur, '.6f')} % (t_c = {bd.t_c} ; dénominateur {_f(bd.denominateur, '.6f')} point ; "
            f"numérateur {_f(bd.numerateur, '.6f')} % sur [{bd.pas_du_pic + 1} ; t_c + 12] ; écart à la lecture C "
            f"{_f(bd.valeur - bl.valeur, '+.6f')})")


def publier_mesure(m: Mesure) -> list[tuple[str, bool]]:
    """Publie la mesure à un π̄₀ ; rend ses contrôles."""
    p = m.parametres
    print(f"== π̄₀ = {m.pi:g} : λ_e = {p['lambda_e']:g} par an, a_π = {p['a_pi']:g}, a_I = {p['a_I']:g} par an, "
          f"λ_w = {p['lambda_w']:g} par an, β = {p['beta']:g}, U^eq = {p['U_eq']:g}")
    print(f"  (a) S1 : ρ_c = {m.rayon:.8f} (pire des deux régimes) ; t½ = {m.t_demi:.2f} tours ; H = {m.H} pas")
    ctrl = controles(m)
    for libelle, tenu in ctrl:
        print(f"  [{'tenu' if tenu else 'NON TENU'}] {libelle}")
    if not ctrl[0][1]:
        return ctrl
    a, b, residu = decomposition(m)
    print(f"  SR_U(H) = {m.sr_u:.4f} années-point de chômage par point de désinflation (Σ_t<H (U − U_c)/(n_a Δ), "
          f"fenêtre [0 ; H − 1]) ; SR_U(H′ = {math.ceil(FRACTION_H_PRIME * m.H)}) = {m.sr_u_prime:.4f}")
    print(f"  A = 1/(λ_e λ_w β (1 + π̄₀)) = {a:.4f} ; B = (6,5/12)/(λ_w β (1 + π̄₀)) = {b:.4f} ; résidu "
          f"SR_U − A − B = {residu:+.4f}")
    for regime, li in sorted(m.lineaire.items()):
        print(f"  (b) SR_U^lin ({regime}) : ∞ {li.infini:.4f} ; H {li.a_horizon:.4f} ; U_∞ − U^eq = "
              f"{li.arrivee_U:.2e} ; SR_U(H)/SR_U^lin(∞) − 1 = {m.sr_u / li.infini - 1:+.4%}")
    if len(m.lineaire) == 2:
        h, bs = m.lineaire["hausse"].infini, m.lineaire["baisse"].infini
        print(f"  écart des régimes : SR_U^lin(∞) hausse − baisse = {h - bs:+.2e}")
    print(f"  SR_Y(H) = {m.sr_y:.4f} % d'une année de production par point (100 Σ_t<H ln(y_c/y)/n_a, y réalisée, "
          f"fenêtre [0 ; H − 1]) ; SR_Y(H′) = {m.sr_y_prime:.4f}")
    print(f"  k_O = SR_Y/SR_U = {m.sr_y / m.sr_u:.4f} (C6, sans seuil ; coefficient de la loi d'Okun de "
          f"{OKUN_BALL:g} qu'applique Ball, 1994, note 5, p. 170, au ratio de 2,1 points de chômage par point "
          "d'inflation de Blinder, 1987)")
    bl, bb = m.ball, m.ball_b
    print(f"  SR_Y^Ball = {_f(bl.valeur)} % d'une année de production par point (Ball, 1994, p. 157 et 160-161, "
          f"transposée ; lecture C du pic, M38) : pic au pas {bl.pas_du_pic}, TI = x_stat = "
          f"{_f(bl.ti_pic, '.6f')} ; t_c = {bl.t_c} ({bl.regle}) ; TI_tc = {_f(bl.ti_creux, '.6f')} ; "
          f"dénominateur {_f(bl.denominateur, '.6f')} point ; numérateur {_f(bl.numerateur, '.6f')} % sur "
          f"[{bl.pas_du_pic + 1} ; t_c + 12] ; part après t_c {_f(bl.part_apres_creux, '.4f')}")
    print(f"  SR_Y^Ball, lecture B (robustesse, sans verdict ; pic de valeur x_stat au pas {bb.pas_du_pic}) = "
          f"{_f(bb.valeur, '.6f')} % (t_c = {bb.t_c} ; numérateur {_f(bb.numerateur, '.6f')} % sur "
          f"[{bb.pas_du_pic + 1} ; t_c + 12] ; écart à la lecture C {_f(bb.valeur - bl.valeur, '+.6f')})")
    print("  " + texte_lecture_d(m.ball_d, bl))
    if bl.t_c is not None:
        print(f"  t_c (C6, sans seuil) = {bl.t_c} tours, soit {bl.t_c / 3:.1f} trimestres, en regard des "
              f"{TC_BALL[0]} à {TC_BALL[1]} trimestres des épisodes de Ball (1994, tableau 5.1, p. 167)")
    print(f"  T1 (identité de BC3, T = H) : {m.identite_t1:+.3e} fraction-années (seuil {SEUIL_T1:g})")
    q = quatre_grandeurs(m)
    print("  Quatre grandeurs de `jeu` (écart transitoire e_t ; cran 0,1 point ou 0,1 %) :")
    eg, ey = q["e_60"]["glissement"], q["e_60"]["production"]
    print(f"    (1) e_60 : glissement {eg / CRAN:+.3f} crans ({100 * eg / DELTA:+.2f} % de l'écart d'arrivée Δ) ; "
          f"production {ey / CRAN:+.3f} crans")
    print(f"    (2) t* : glissement {q['t_etoile']['glissement']} ; production {q['t_etoile']['production']}")
    print("    (3) parts payées : " + " ; ".join(
        f"tour {T} : SR_U {100 * u:.2f} %, SR_Y {100 * y:.2f} %" for T, (u, y) in q["parts"].items())
        + f" ; pic du chômage {100 * q['pic_U'][0]:+.4f} point au tour {q['pic_U'][1]} ; 90 % de SR_U(H) au "
          f"tour {q['tour_90']}")
    maximum, fin = cumul_maximal(m)
    print(f"    T2′ (sans seuil) : maximum du cumul SR_U({fin}) = {maximum:.4f} (tours 0 à {fin - 1}) ; part de "
          f"SR_U(H) payée à 120 tours {100 * m.partiels_u[120] / m.sr_u:.1f} %")
    for nom, d in q["depassement"].items():
        texte = "aucun changement de signe" if d is None else (
            f"signe {'+' if d[0] > 0 else '−'}, ampleur {100 * d[1]:+.4f} {'point' if nom == 'glissement' else '%'}"
            f" au tour {d[2]}")
        print(f"    (4) dépassement, {nom} : {texte}")
    return ctrl


def refus_types() -> tuple[type[Exception], ...]:
    """Refus typés du moteur, de la couche des scénarios (existence, normalisation, échelle), de l'outil de
    S1, du script de l'état stationnaire (domaine, référence non publiée) et de l'outil (`MesureRefusee`)."""
    socle, lin, _ = modules()
    return (lin.LinearisationRefusee, socle.script().HorsDomaine, socle.script().ReferenceNonPubliee,
            EtatStationnaireInexistant, NormalisationHorsDomaine, EchelleNonRepresentable, ArretNoyau,
            ArretMoteur, MesureRefusee)


def publier_lecture_d(m: Mesure) -> None:
    """Valeurs liées au texte de la lecture D (catégorie D, robustesse), hors de tout verdict et de tout code
    de sortie : SR_Y^Ball sous D au λ_e de chaque valeur, π̄₀ = 2 %, sur la mesure `m` si λ_e est le sien,
    sinon sur une mesure sans forme linéaire ; contrôles R0, R1, R3, R4 et creux publiés. Un refus typé
    (`refus_types`) de la mesure d'un λ_e est publié sur sa ligne, « non concluant », et la valeur liée
    déclarée non reproduite, sans effet sur le code de sortie ni sur les verdicts (#261)."""
    print("Valeurs publiées de la lecture D (robustesse, sans verdict ; π̄₀ = 2 %, quatre décimales) :")
    for section, grandeur, publie, fonction, categorie, lam in VALEURS_PUBLIEES:
        if categorie != "D":
            continue
        try:
            md = m if lam == m.parametres["lambda_e"] else mesurer(PI_CRITERE, {"lambda_e": lam},
                                                                    avec_lineaire=False)
        except refus_types() as refus:
            print(f"  {grandeur} ({section}) : publiée {publie} ; lecture D à λ_e = {lam:g} : non concluant "
                  f"({type(refus).__name__} : {refus}) ; non reproduite")
            continue
        echecs = [libelle for libelle, tenu in controles(md) if not tenu and not libelle.startswith(("R2", "charge"))]
        valeur = fonction(md)
        ecart, seuil, ok = comparer(publie, valeur)
        print(f"  {grandeur} ({section}) : publiée {publie} ; mesurée {_f(valeur, '.6f')} (pic au pas "
              f"{md.ball_d.pas_du_pic}, TI_tp − x_stat = {_f(md.ball_d.ti_pic - md.ball.ti_pic, '+.6f')} point ; "
              f"t_c = {md.ball_d.t_c}) ; écart {ecart:+.6f} ; seuil {seuil:.4g} ; {'égal' if ok else 'écart'}"
              + "".join(f" ; lecture D, NON TENU : {e}" for e in echecs))


def executer_defaut(strict: bool) -> int:
    lam = valeur_de_la_table("lambda_e")
    print(f"Ratio de sacrifice (#163) — tête {tete_git()}")
    print(f"Banc : {ENTETE_BANC} ; λ_e de la table = {lam:g} par an")
    code = 0
    mesures = {}
    for pi in (PI_CRITERE, PI_PUBLIE):
        m = mesurer(pi)
        mesures[pi] = m
        ctrl = publier_mesure(m)
        if not all(t for _, t in ctrl):
            code = 2 if pi == PI_CRITERE else code
    m = mesures[PI_CRITERE]
    # verdict None : non concluant (règle C3 seule) ; non_robuste : branches de C4 bis au-dessus de la borne
    verdicts, non_robuste = [], []
    if code != 2:
        borne = m.ball.valeur <= BORNE_BALL
        verdicts.append((f"borne de la règle : SR_Y^Ball = {m.ball.valeur:.6f} ≤ {BORNE_BALL}", borne))
        li = m.lineaire[REGIME_DU_CRITERE]
        t3 = abs(m.sr_u / li.infini - 1.0)
        verdicts.append((f"T3 : |SR_U(H)/SR_U^lin(∞) − 1| = {t3:.4%} ≤ {SEUIL_T3:.0%} ({REGIME_DU_CRITERE})",
                         t3 <= SEUIL_T3))
        print("Sensibilité (d), π̄₀ = 2 %, SR_U(H) à H de chaque branche, contrôles R0 à R4 exigés ; C4 bis, "
              "SR_Y^Ball publié sans seuil :")
        for nom, f in BRANCHES_DE_SENSIBILITE:
            base = valeur_de_la_table(nom)
            mb = mesurer(PI_CRITERE, {nom: base * f}, avec_lineaire=False)
            ctrl_b = controles(mb)
            ok_b = all(t for _, t in ctrl_b)
            ecart = mb.sr_u / m.sr_u - 1.0 if ok_b else math.nan
            print(f"  {nom} ×{f:g} = {base * f:g} : H = {mb.H} ; SR_U = {_f(mb.sr_u)} ; écart {ecart:+.4%} ; "
                  f"SR_Y^Ball = {_f(mb.ball.valeur, '.6f')} % (t_c = {mb.ball.t_c}) ; lecture B "
                  f"{_f(mb.ball_b.valeur, '.6f')} %")
            for libelle, tenu in ctrl_b:
                if not tenu:
                    print(f"    [NON TENU] {libelle}")
            if not ok_b:
                code = 2
            elif mb.ball.valeur > BORNE_BALL:
                non_robuste.append(f"{LIBELLES_TYPOGRAPHIQUES[nom]} ×{f:g}")
            verdicts.append((f"sensibilité {nom} ×{f:g} : |écart| ≤ {SEUIL_SENSIBILITE:.0%}",
                             ok_b and abs(ecart) <= SEUIL_SENSIBILITE))
        retenu, premier = regle(COURBE_PUBLIEE)
        choix, motif = retenu_par_la_courbe_publiee(m.parametres["lambda_e"]), motif_non_concluant()
        verdicts.append((f"règle de choix : λ_e de la table {m.parametres['lambda_e']:g} = λ retenu par la courbe "
                         f"publiée ({retenu}, premier franchissement {premier} ; tête {TETE_DE_LA_COURBE})", choix)
                        if motif is None else
                        (f"règle de choix : {motif}, aucune valeur désignée (tête {TETE_DE_LA_COURBE})", None))
        print("Valeurs publiées (π̄₀ = 2 %, deux décimales) :")
        for section, grandeur, publie, fonction, categorie, _ in VALEURS_PUBLIEES:
            if categorie == "D":
                continue
            ecart, seuil, ok = comparer(publie, fonction(m))
            print(f"  {grandeur} ({section}) : publiée {publie} ; mesurée {fonction(m):.6f} ; écart {ecart:+.6f} ; "
                  f"seuil {seuil:.4g} ; {'égal' if ok else 'écart'}")
            verdicts.append((f"valeur publiée {grandeur} : {publie}", ok))
        publier_lecture_d(m)
    print("Mode identifié D5 (f) :")
    for pi in POINTS_PI_D5:
        branche = construire(pi)
        lec = lecture(branche)
        fenetres = {}
        for regime in ("hausse", "baisse"):
            fenetres[regime] = fenetre = fenetre_d5(lec, regime)
            d5 = mode_d5(lec, regime, None)  # à la référence, D5 s'identifie sans fenêtre (règle réelle)
            if d5.valeur is None:
                print(f"  π̄ = {pi:g}, {regime} : aucune racine réelle positive restante ; D5 non identifié")
                verdicts.append((f"D5 identifié à π̄ = {pi:g} ({regime})", False))
                continue
            texte_fenetre = ("—" if fenetre is None
                             else f"[{fenetre.bas:.8f} ; {fenetre.haut:.8f}], s = {fenetre.separation:.8f}")
            print(f"  π̄ = {pi:g}, {regime} : λ = {d5.valeur:.8f} ; t½ {math.log(.5) / math.log(d5.valeur):.1f} "
                  f"tours ; racine suivante (hors dominante et D5) {_z(d5.suivante)} ; κ = "
                  f"{d5.conditionnement:.1f} ; fenêtre de coalescence {texte_fenetre} ; "
                  "droite " + ", ".join(f"{n} {c:+.3f}" for n, c in d5.charges["droite"].items()) + " ; gauche "
                  + ", ".join(f"{n} {c:+.3f}" for n, c in d5.charges["gauche"].items()))
            verdicts.append((f"D5 à π̄ = {pi:g} ({regime}) : |λ| = {d5.valeur:.8f} < 1 − {BANDE_D5:g}",
                             abs(d5.valeur) < 1.0 - BANDE_D5))
        for nom, f in BRANCHES_D5:
            try:
                lb = lecture(construire(pi, {nom: valeur_de_la_table(nom) * f}))
            except modules()[1].LinearisationRefusee as refus:  # refus de l'outil de S1 : publié, non concluant
                print(f"    {nom} ×{f:g} : refus de l'outil de S1 ({type(refus).__name__} : {refus})")
                verdicts.append((f"D5, branche {nom} ×{f:g} à π̄ = {pi:g} : lecture de S1", False))
                code = 2
                continue
            textes = []
            for r, fe in fenetres.items():
                d = mode_d5(lb, r, fe)  # fenêtre « — » (None) : coalescence non détectée, règle réelle
                textes.append(f"{r} {publication_d5(d)} (racine suivante {_z(d.suivante)}"
                              + (" ; fenêtre —)" if fe is None else ")"))
            print(f"    {nom} ×{f:g} : " + " ; ".join(textes))
    print("Verdicts (π̄₀ = 2 %) :")
    for libelle, tenu in verdicts:
        print(f"  [{'NON CONCLUANT' if tenu is None else 'tenu' if tenu else 'NON TENU'}] {libelle}")
    if code == 2:
        print("Verdict : non concluant")
        return 2 if strict else 0
    tenu = all(t for _, t in verdicts)
    print(f"Borne (C2) : SR_Y^Ball = {m.ball.valeur:.4f} % pour {BORNE_BALL} % au plus à λ_e = {lam:g} : "
          + (verdict_tenu(non_robuste) if borne else "non tenu"))
    print(ligne_du_choix(lam, retenu, choix, motif))
    print("Verdict : " + (verdict_tenu(non_robuste) if tenu else "non tenu"))
    return 0 if (tenu or not strict) else 1


def motif_non_concluant() -> str | None:
    """Motif d'une règle C3 non concluante sur `COURBE_PUBLIEE`, None si elle conclut : la courbe remonte (M1), ou λ
    retenu dépasse `LAMBDA_MAXIMAL` ; mêmes cas d'arrêt qu'`executer_grille`."""
    if hausses := remontees(COURBE_PUBLIEE):
        return f"la courbe publiée remonte à λ_e = {enumeration([f'{x:g}' for x in hausses])}"
    retenu, _ = regle(COURBE_PUBLIEE)
    if retenu is not None and retenu > LAMBDA_MAXIMAL:
        return f"λ retenu {retenu:g} > {LAMBDA_MAXIMAL:g}, aucun point de G′"
    return None


def ligne_du_choix(lam: float, retenu: float | None, tenu: bool, motif: str | None = None) -> str:
    """Verdict de la règle de choix C3, séparé de celui de la borne (M54, P688). Avec un `motif`, la règle est non
    concluante et ne désigne aucune valeur ; « non tenu » dit qu'elle conclut, et pas sur λ_e de la table."""
    if motif is not None:
        return f"Règle de choix (C3) : λ_e de la table {lam:g}, λ retenu aucun : non concluante ({motif})"
    texte = "aucun" if retenu is None else f"{retenu:g}"
    return f"Règle de choix (C3) : λ_e de la table {lam:g}, λ retenu {texte} : {'tenu' if tenu else 'non tenu'}"


def retenu_par_la_courbe_publiee(lam: float) -> bool:
    """λ_e = `lam` est le λ retenu par la règle C3 sur `COURBE_PUBLIEE` : premier point qui tient la borne,
    courbe sans remontée (cas d'arrêt de C3, M1) et λ retenu au plus `LAMBDA_MAXIMAL` (dans G′), mêmes
    conditions que le verdict « tenu » de `executer_grille`."""
    retenu, premier = regle(COURBE_PUBLIEE)
    return (retenu is not None and retenu == premier == lam and not remontees(COURBE_PUBLIEE)
            and retenu <= LAMBDA_MAXIMAL)


def enumeration(noms: list[str]) -> str:
    """« a », « a et b », « a, b et c »."""
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


def verdict_tenu(non_robuste: list[str]) -> str:
    """Verdict tenu, qualifié par C4 bis : « tenu, non robuste à <b1>, <b2> et <b3> » (libellés
    typographiques, « et » avant la dernière) si des branches de sensibilité dépassent la borne de Ball
    (sans effet sur le code de sortie)."""
    return f"tenu, non robuste à {enumeration(non_robuste)}" if non_robuste else "tenu"


def executer_grille(strict: bool) -> int:
    lam_table = valeur_de_la_table("lambda_e")
    print(f"Ratio de sacrifice (#163), grille G′ et contrôle de monotonie M — tête {tete_git()}")
    print(f"Banc : {ENTETE_BANC} ; π̄₀ = 2 % ; λ_e de la table = {lam_table:g} par an ; borne {BORNE_BALL} % "
          "(Ball, 1994, tableau 5.3, p. 170)")
    debut = time.perf_counter()
    courbe, courbe_d, non_concluants = [], [], []
    for lam in GRILLE + GRILLE_MONOTONIE:
        pt = point_de_grille(lam)
        bl, bb = pt["ball"], pt["ball_b"]
        echecs = [libelle for libelle, tenu in pt["controles"] if not tenu]
        print(f"  λ_e = {lam:.2f}{' (M)' if lam in GRILLE_MONOTONIE else ''} : ρ_c = {pt['rayon']:.8f} ; "
              f"H = {pt['H']} ; SR_Y^Ball = {_f(bl.valeur, '.6f')} % (t_c = {bl.t_c}, {bl.regle}, dénominateur "
              f"{_f(bl.denominateur, '.4f')}) ; lecture B {_f(bb.valeur, '.6f')} % ; SR_U = {_f(pt['sr_u'])} ; SR_Y = "
              f"{_f(pt['sr_y'])}"
              + "".join(f" ; NON TENU : {e}" for e in echecs), flush=True)
        if pt["arret"] or echecs or not math.isfinite(bl.valeur):
            non_concluants.append(lam)
        courbe.append((lam, bl.valeur))
        courbe_d.append((lam, pt["ball_d"].valeur))
    retenu, premier = regle(courbe)
    print(f"Durée : {time.perf_counter() - debut:.1f} s")
    print("Courbe (λ, SR_Y^Ball) : " + " ; ".join(f"({lam:.2f}, {s:.6f})" for lam, s in courbe))
    hausses = remontees(courbe)
    print(f"Règle : λ_e retenu = {retenu} ; premier point qui tient la borne {BORNE_BALL} % = {premier} ; "
          f"points où la courbe remonte : {hausses or 'aucun'}")
    # lecture D (P534, #261) : robustesse, sans verdict ni code de sortie
    print("Courbe, lecture D (robustesse, sans verdict) : "
          + " ; ".join(f"({lam:.2f}, {_f(s, '.6f')})" for lam, s in courbe_d))
    retenu_d, premier_d = regle(courbe_d)
    finis_d = all(math.isfinite(s) for _, s in courbe_d)
    print(f"Règle C3 sous la lecture D (robustesse, sans verdict) : λ_e retenu = {retenu_d} ; premier point qui "
          f"tient la borne {BORNE_BALL} % = {premier_d} ; points où la courbe remonte : "
          + (str(remontees(courbe_d) or "aucun") if finis_d else "non évalués (point sans valeur sous D)"))
    if non_concluants:
        print(f"Verdict : non concluant (points sans SR_Y^Ball ou contrôle R en échec : {non_concluants})")
        return 2 if strict else 0
    if hausses:  # C3 : courbe non monotone, cas d'arrêt, même si le point retenu n'en dépend pas (M1)
        print(f"Verdict : non concluant (courbe non monotone, remontée aux points {hausses} ; arrêt pour rapport)")
        return 2 if strict else 0
    if retenu is None:
        print("Verdict : non tenu (aucun point de G′ ne tient la règle ; arrêt pour rapport)")
        return 1 if strict else 0
    if retenu > LAMBDA_MAXIMAL:  # seul le contrôle M tient la borne : aucun point de G′
        print(f"Verdict : non concluant (λ retenu {retenu:g} > {LAMBDA_MAXIMAL:g}, aucun point de G′ ; arrêt "
              "pour rapport)")
        return 2 if strict else 0
    tenu, a_la_table = retenu == lam_table, dict(courbe).get(lam_table)
    print("Borne (C2) : " + (
        f"λ_e de la table {lam_table:g} hors de la grille" if a_la_table is None else
        f"SR_Y^Ball = {a_la_table:.4f} % pour {BORNE_BALL} % au plus à λ_e = {lam_table:g} : "
        + ("tenu" if a_la_table <= BORNE_BALL else "non tenu")))
    print(ligne_du_choix(lam_table, retenu, tenu))
    print("Verdict : " + ("tenu (λ_e de la table = λ retenu)" if tenu
                          else f"non tenu (λ_e de la table {lam_table:g} ≠ λ retenu {retenu:g})"))
    return 0 if (tenu or not strict) else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--grille", action="store_true", help="SR_Y^Ball sur G′ et M, règle de choix de λ_e (C3)")
    parser.add_argument("--strict", action="store_true",
                        help="code 1 si non tenu, 2 si le verdict est « non concluant »")
    args = parser.parse_args(argv)
    try:
        return executer_grille(args.strict) if args.grille else executer_defaut(args.strict)
    except refus_types() as exc:
        # refus typé (`refus_types`) : non concluant, jamais « non tenu » ; toute autre exception, `ValueError`
        # non identifiée comprise, est un défaut de l'outil et remonte
        print(f"Verdict : non concluant (mesure interrompue : {type(exc).__name__} : {exc})")
        return 2 if args.strict else 0


if __name__ == "__main__":
    sys.exit(main())

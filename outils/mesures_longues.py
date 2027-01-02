"""Outil des mesures longues : critère S2 (J3) et classement de E-8b à leur horizon en demi-vies
(#256, #211 ; ligne 16, rang 2 ; P517, P542 à P549).

**Sources, écrites avant l'essai et approuvées par le mainteneur le 18/12/2026** (PR #265) :
précisions de S2 de `macro` (commentaire 7850363566) ; correction prospective de E-8b de `monnaie`
(7850243128) ; consultations croisées et décisions (7850883812 : choc permanent (Gp), P542 ; règle
commune de la racine, P544 ; E-8b à H = 7 943, P545, relu sous #338) ; règle de validité amendée
(7851801540) ;
décisions finales (7852923628 : enveloppe « fenêtre » pour toutes les branches, colonne des H du
choc (π*) à 24 demi-vies). En cas d'écart, le texte le plus récent prévaut. Le moteur est inchangé :
les chocs sont composés hors de `src/` (F1), comme `outils/ratio_de_sacrifice.py` et les tests de
E-8a et E-8b (`tests/invariants/test_i1_fiches_7_et_8.py`).

**Banc de S2** : socle complet (blocs 2 à 9 réels), table T1, ν_G = 1,15, n_a = 12, φ = 1, état
initial résolu à π̄ ; branche construite comme celles du critère S1 (J3) (`ratio_de_sacrifice.
construire`, à valeur absolue, activité contrôlée), entrées du tour sans levier. Branches (27,
`BRANCHES`) : référence ×1 ; « vitesses ×0,5 » et « ×2 » (les huit vitesses de la grille G) ; chacun
des douze paramètres de `PARAMETRES_VARIES` ×0,5 et ×2 (ζ et η_r exclus, complément 1). Chocs
(tour n = pas t = n − 1) :
- (G) : θ_G × 1,01 aux pas 0 à 11, puis θ_G (`bloc_9_compose(choc_de_theta_G(1,01))`) ;
- (π*) : π*_0 = 3 % dans l'état d'ouverture du pas 0, reconduite par BC4 (π̄ = 2 % seulement) ;
- (π^e) : π^e_0 + 0,01 ;
- (Gp) : θ_G × 1,01 dès le pas 0, maintenu (table du bloc 9 variée, activité contrôlée) ;
- un contrôle sans choc par π̄, branche de référence, à l'horizon le plus long de la référence.

**Horizons** (P544, constantes déclarées, `H_DECLARES`) : H = max(720 ; ⌈k t½⌉), k = 20 pour (G),
(π^e) et (Gp), k = 24 pour (π*) ; à π̄ = 2 %, t½ = max des lectures à 2 % et à 3 % ; à 0 et 10 %,
lecture à π̄. L'outil ne recalcule pas H : il lit la racine (outil du critère S1 (J3),
`lecture_du_socle`, pire des deux régimes) pour t½, P (paire complexe de plus grand module de
chaque lecture qui entre dans le max de t½, deux régimes de chaque π̄ lu, la plus longue ;
décision 1 du mainteneur, commentaire 7854476242) et la nature de chaque lecture, et refuse (`MesureRefusee`) un H déclaré
dont k t½ s'écarte de plus de `TOLERANCE_HORIZON` de ]H − 1 ; H]. Arrivée au dernier pas exécuté,
T = H − 1 ; contrôle à T′ = T − D, D = ⌈5 t½⌉ (H′ = H − D).

**Horizon exécuté** (P767, #338, 01/01/2027 ; complément prospectif, écrit après l'essai qui l'a motivé, dont le
résultat « arrêt, aucun verdict » reste publié). L'horizon ci-dessus est noté H₀. Si les lectures qui fixent t½ contiennent une paire
complexe, H = max(H₀ ; D + W + ℓ + `MARGE_FENETRE`) ; sinon H = H₀ (`horizon_execute`). H > H₀ : déclaré avant l'essai
(`H_EXECUTES`), refusé s'il s'écarte de plus d'un pas du calcul, comme un allongement non déclaré (`lire_horizon`). **Double lecture** :
une grandeur est « tenue » si elle l'est par la règle à H − 1 et si son écart est sous le seuil à H₀ − 1 ; le comparateur est lu au même
rang, à son propre H − 1 puis à son propre H₀ − 1, une forme fermée étant la même aux deux ; sous le seuil à H − 1
seulement : « non concluant (horizon) ». **Plafond** : si l'allongement porte H au-delà de `PLAFOND_DEMI_VIES` t½, la branche s'arrête à H₀
et est « non mesurable » (retour au mainteneur). E-8b n'est pas visé : racine réelle ; un accroissement qui change de signe ou ne
décroît pas arrête son essai (`controler_racine_e8b`).

**Grandeurs jugées** (`GRANDEURS_JUGEES`) : celles de la série du test zéro
(`nations.observation.serie_test_zero.GRANDEURS`), hors des quatre grandeurs nulles de B19, plus
y/v (production du pas sur ventes du pas), K^vol/(n_a y) (K^vol d'ouverture sur n_a fois la
production du pas) et I^vol/y (ligne 3 exécutée sur p, sur y), relevées par le même observateur
(`_ReleveLong`), hors de l'état. Publiées sans seuil : π^e (état t + 1) et T^cou/PIB (T^cou du pas
sur le PIB du pas, lignes 1 à 4). Contrôle de définition : au pas 0 du contrôle à 2 %, y/v,
K^vol/(n_a y) et I^vol/y égalent leur valeur du script à `SEUIL_DEFINITION` relatif, sinon arrêt
sans verdict. B19 (Res, E^CB, B_CB, identité) : nulles à `SEUIL_B19` S^CB à chaque pas de chaque
trajectoire (et exactement nulles en u.m. aux pas où S^CB = 0, #180) ; un dépassement est
« non tenu ».

**Écart** : d(x) = |x_b − x_c|/max(|x_c| ; 0,01) (`PLANCHER`, celui de l'outil du critère S1 (J3)) ;
seuil absolu : dénominateur 1. **Seuils** : (1) (G), (π*), (π^e), chaque branche contre la référence
sous le même choc, chacune à son H : d ≤ 1e−6 ; (2) (π*) : |r̂*_H − r̄_α(3 %)| ≤ 1e−4 (absolu) ;
tu (B2), K^vol/(n_a y), I^vol/y contre leurs formes fermées (α) à 3 % : d ≤ 1e−6 ; (3) (Gp) : d < 1e−3
(i) contre la forme fermée (α) à θ_G × 1,01 pour r̂*, B7 et π^e (contre π*), tu, K^vol/(n_a y),
I^vol/y, et (ii) contre la référence pour chaque grandeur jugée. Formes fermées : `outils/
etat_stationnaire.py` (`mesure_alpha` à 3 % ; `resoudre_alpha` à θ_G × 1,01, lecture A, ϱ̄_L et ϱ̄_D tenues).

**Règle de validité** (7851801540, enveloppe « fenêtre » pour toutes les branches, 7852923628) :
enveloppe du reste E(t) = max sur s ∈ [t − W ; t] de |x_s − x_{s−ℓ}|/(2^{ℓ/t½} − 1) · 2^{−(t−s)/t½},
ℓ = ⌈t½⌉, W = max(D ; ⌈P⌉) si une paire complexe est lue, D sinon (domaine T′ − W − ℓ au moins le
premier pas relevé, sinon arrêt sans verdict) ; κ = log₂(E(T′)/E(T)) · t½/D ; Δ_min = d(T) −
`MARGE` (E_b(T) + E_c(T))/den (E_c = 0 contre une forme fermée). Statut : d(T) ≤ s (< s pour (Gp)) :
tenu ; sinon Δ_min > s : non tenu ; sinon κ_b ≥ `KAPPA_MIN` et κ_c ≥ `KAPPA_MIN` : non concluant
(horizon) ; sinon non concluant (racine), rapport au mainteneur et t½/κ publié. Agrégation de S2
(`agreger`) : arrêt si une trajectoire s'arrête, compte un événement de C1 ou sort du domaine ; non
tenu si un statut est non tenu ; non concluant, avec le décompte par type, si un statut est non
concluant ; tenu sinon. Verdict à π̄ = 2 % seulement (0 et 10 % publiés sans verdict), sur le
périmètre complet seulement (un sous-ensemble publie ses statuts, sans verdict).

**Hors du champ de la règle** (identités exactes) : identité de C46 sous (Gp), contrôlée à H et à H′,
|(r̂*_H − r̂*_0)/a_I − (L_H − L_0)| ≤ 1e−6 |(r̂*_H − r̂*_0)/a_I|, L_t = (1/n_a) Σ_{k=t−13}^{t−2}
ln(P_k/P*_k), P*_k = P_0 (1 + π*)^{k/n_a} (`identite_c46`) ; B19. Un échec de l'une ou de l'autre
est « non tenu » et entre dans le verdict de S2 et dans `--strict` (décision 3, 7854476242).

**Lignes de I1 publiées avec un statut, hors du verdict de S2** : ligne 14 (B11, absolu, 1e−6 à H) ;
ligne 8-9 (s) sous (Gp) (`juger_ligne_8_9` : r̂*_H − r̄ contre Δr̄ de la forme fermée, den = 0,01,
d < 1e−3 ; décision 2) ; lignes 2 et 14 : écarts après 720 et 1 440 pas, sans verdict.

**E-8b** (correction prospective, #211 ; P545, P547 ; ordre de la règle, point 8) : banc de
`test_i1_fiches_7_et_8.py` (sous-classe du bloc 8 à taux tenu i_CB,0 − 0,01, BC2 hors de la boucle,
K2 ; contrôle apparié), e_t = g_t − g_{t,c}, g = P_t/P_{t−12} − 1 ; t½ = 397,678 pas (racine réelle,
W = D = 1 989, ℓ = 398), H = 7 954, H′ = 5 965 (397,115, 7 943 et 5 957 avant #338) ; classement
(`classer_e8b`) sur les fenêtres [H − 120 ; H − 60[ et [H − 60 ; H[, « retour » sur e_{H−1} ; contrôle
d'arrivée à H′ (même classe et |ē(H) − ē(H′)| ≤ 1e−6) ; statut (`statut_e8b`).

**Publiés** (point 6 de la règle) : pour chaque quintuple (π̄, branche, choc, grandeur, comparateur),
x_b(T), x_c(T) (ou la forme fermée), den, d(T), d(T′), d(T)/d(T′), E_b/den à T et T′, κ_b, les
mêmes pour c, Δ_min et le statut ; pour chaque trajectoire, t½, P, ℓ, D, W, H et la nature de la
racine, le régime de l'emploi parcouru et les événements de C1 ; lignes 2 et 14 de I1 : écarts à
720 et 1 440 pas, sans verdict ; sous (Gp), Δr̂*, Δr̂*/a_I, L_H et T^cou/PIB.

**Commande** : `uv run python outils/mesures_longues.py [--pi 0,0.02,0.1] [--branches NOMS]
[--chocs G,pi*,pi^e,Gp] [--sans-e8b | --e8b-seul] [--court] [--strict]`. Noms de branches de la
maquette, séparés par `;` (« x » admis pour « × »). Sortie déterministe ; avant-dernière ligne :
SHA-256 des lignes précédentes (UTF-8, fin de ligne « \\n ») ; dernière ligne : SHA-256 des mêmes
lignes normalisées par `normaliser_lapack` (règle R271 étendue, P603, #277 : enveloppes et Δ_min à 2
chiffres significatifs ; t½/κ, κ_b, κ_c, et t½ et P d'une racine lue par `outils/linearisation.py`,
à 3 ; derniers chiffres dépendants de LAPACK ; lignes de E-8b brutes). `--court` : essai de la chaîne
sur des horizons fictifs (t½ = `T_DEMI_COURT` déclarée, sans lecture de racine), aucun verdict. Codes de
sortie sous `--strict` : 0 tenu, 1 non tenu, 2 non concluant ou arrêt ; sans `--strict`, 0. Une
exception non typée sort en code 2, avec ou sans `--strict`. Refus
d'argument ou de sélection (branche, π̄ ou choc inconnu, π̄ non numérique, choc (π*) demandé par
`--chocs` avec un π̄ autre que 2 %, P546) : message sur la sortie d'erreur, code 2 avec ou sans
`--strict`.

Fragilité déclarée : l'outil dépend de noms de modules de test chargés par leur chemin (précédent :
`outils/ratio_de_sacrifice.py`).
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import math
import re
import shlex
import sys
import time
import traceback
import types
from dataclasses import dataclass
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
INVARIANTS = RACINE / "tests" / "invariants"
OUTILS = RACINE / "outils"

N_A = 12
PI_VERDICT = 0.02  # π̄ du verdict de S2 (P546)
POINTS_PI = (0.0, 0.02, 0.10)  # 0 et 10 % publiés sans verdict
PI_MARCHE = 0.03  # π*_0 du choc (π*), marche de 2 à 3 % (π̄ = 2 % seulement)
FACTEUR_G = 1.01  # θ_G × 1,01, chocs (G) et (Gp)
TOURS_DU_CHOC_G = 12  # (G) : pas 0 à 11
CHOC_PI_E = 0.01  # π^e_0 + 0,01, fraction par an
CHOCS = ("G", "pi*", "pi^e", "Gp")
CHOCS_PUBLIES = ("G", "pi^e", "Gp")  # chocs exécutés à 0 et 10 % (P546)
LIBELLES_CHOCS = {"G": "(G)", "pi*": "(π*)", "pi^e": "(π^e)", "Gp": "(Gp)", None: "sans choc"}
DEMI_VIES = {"G": 20, "pi*": 24, "pi^e": 20, "Gp": 20}  # k de H = max(720 ; ⌈k t½⌉) (7852923628)
H_MIN = 720
DEMI_VIES_ARRIVEE = 5  # D = ⌈5 t½⌉, H′ = H − D (P544)
TOLERANCE_HORIZON = 0.01  # pas : k t½ dans ]H − 1 − 0,01 ; H + 0,01] (cas à moins de 0,003 pas d'un entier)
MARGE_FENETRE = 24  # pas : 12 (grandeurs sur douze tours, relevées dès le pas 11) et 12 sur la lecture de P (P767)
TOLERANCE_HORIZON_EXECUTE = 1  # pas : écart admis entre un H > H₀ déclaré et le calcul (P767)
PLAFOND_DEMI_VIES = 100  # garde de calcul, sans source : au-delà, « non mesurable » (P767)
SEUIL_S2 = 1e-6  # seuils 1 et 2 (relatif)
SEUIL_R_HAT_MARCHE = 1e-4  # seuil 2 : |r̂*_H − r̄_α(3 %)|, absolu (0,01 point)
SEUIL_GP = 1e-3  # seuil 3, strict (« à moins de 1e−3 », C36)
PLANCHER = 0.01  # dénominateur plancher (`PLANCHER_TAUX` de l'outil du critère S1 (J3))
MARGE = 2.0  # constante déclarée de la règle de validité
KAPPA_MIN = 0.7  # constante déclarée de la règle de validité
SEUIL_C46 = 1e-6  # identité de C46, relatif à |(r̂*_H − r̂*_0)/a_I|
SEUIL_B19 = 1e-12  # grandeurs nulles de B19, rapportées à S^CB
SEUIL_DEFINITION = 1e-10  # contrôle de définition de y/v, K^vol/(n_a y), I^vol/y
PAS_I1 = (719, 1439)  # lignes 2 et 14 de I1 : écarts « après 720 et 1 440 pas » (dernier pas exécuté)
PARAMETRES_VARIES = ("lambda_v", "lambda_IN", "lambda_w", "lambda_N", "lambda_mu", "lambda_H",
                     "lambda_ti", "lambda_e", "a_I", "a_pi", "psi_xi", "beta")
EXCLUS_DE_LA_GRILLE = ("eta_r",)  # complément 1 (ζ n'est pas dans la grille G)
REFERENCE = "calibration"  # nom de la branche de référence dans la maquette
B19_NULLES = ("B19 Res (H)", "B19 E^CB", "B19 B_CB", "B19 identité")
EXTRAS_JUGES = ("y/v", "K^vol/(n_a y)", "I^vol/y")
EXTRAS_PUBLIES = ("π^e", "T^cou/PIB")
# Branches des lignes 2 et 14 de I1 (Q6 (a)) : (paramètres, grandeurs, écart absolu ?).
LIGNE_2 = (("lambda_v", "lambda_IN", "lambda_N"), ("B1", "y/v"), False)
LIGNE_14 = (("lambda_H",), ("B11",), True)

# Horizons déclarés (P546 ; 7850363566, § 2 ; 7852923628), constantes : π̄ → branche → H. À 2 %,
# (H à 20 t½, H à 24 t½) ; à 0 et 10 %, H à 20 t½ (lecture à π̄). Recalculés par la même règle sous l'épargne des
# ménages sensible au taux (#340, M54), puis sous le rappel de dette (#338, M53), t½ relue sur le moteur avant l'essai ; à 2 %, elle
# vient de la lecture à 2 %, sauf à « λ_ti ×0,5 » et « vitesses ×0,5 » (3 %).
H_DECLARES: dict[float, dict[str, object]] = {
    0.02: {
        "calibration": (4436, 5323), "lambda_v ×0.5": (4436, 5323), "lambda_v ×2": (4436, 5323),
        "lambda_IN ×0.5": (4436, 5323), "lambda_IN ×2": (4436, 5323), "lambda_w ×0.5": (4383, 5260),
        "lambda_w ×2": (4460, 5352), "lambda_N ×0.5": (4436, 5323), "lambda_N ×2": (4436, 5323),
        "lambda_mu ×0.5": (4436, 5323), "lambda_mu ×2": (4436, 5323), "lambda_H ×0.5": (4118, 4941),
        "lambda_H ×2": (4600, 5520), "lambda_ti ×0.5": (4822, 5786), "lambda_ti ×2": (4034, 4840),
        "lambda_e ×0.5": (4415, 5298), "lambda_e ×2": (4446, 5335), "a_I ×0.5": (5888, 7065),
        "a_I ×2": (3449, 4139), "a_pi ×0.5": (4395, 5274), "a_pi ×2": (4502, 5402),
        "psi_xi ×0.5": (4436, 5323), "psi_xi ×2": (4436, 5323), "beta ×0.5": (4385, 5262),
        "beta ×2": (4460, 5352), "vitesses ×0.5": (4243, 5091), "vitesses ×2": (4280, 5136)},
    0.0: {
        "calibration": 4595, "lambda_v ×0.5": 4595, "lambda_v ×2": 4595, "lambda_IN ×0.5": 4595,
        "lambda_IN ×2": 4595, "lambda_w ×0.5": 4543, "lambda_w ×2": 4620, "lambda_N ×0.5": 4595,
        "lambda_N ×2": 4595, "lambda_mu ×0.5": 4595, "lambda_mu ×2": 4595, "lambda_H ×0.5": 4293,
        "lambda_H ×2": 4750, "lambda_ti ×0.5": 5060, "lambda_ti ×2": 4150, "lambda_e ×0.5": 4574,
        "lambda_e ×2": 4606, "a_I ×0.5": 6063, "a_I ×2": 3568, "a_pi ×0.5": 4564, "a_pi ×2": 4643,
        "psi_xi ×0.5": 4595, "psi_xi ×2": 4595, "beta ×0.5": 4543, "beta ×2": 4620,
        "vitesses ×0.5": 4653, "vitesses ×2": 4397},
    0.10: {
        "calibration": 4648, "lambda_v ×0.5": 4648, "lambda_v ×2": 4648, "lambda_IN ×0.5": 4648,
        "lambda_IN ×2": 4648, "lambda_w ×0.5": 4597, "lambda_w ×2": 4672, "lambda_N ×0.5": 4648,
        "lambda_N ×2": 4648, "lambda_mu ×0.5": 4648, "lambda_mu ×2": 4648, "lambda_H ×0.5": 4355,
        "lambda_H ×2": 4800, "lambda_ti ×0.5": 5468, "lambda_ti ×2": 4014, "lambda_e ×0.5": 4627,
        "lambda_e ×2": 4658, "a_I ×0.5": 6052, "a_I ×2": 3728, "a_pi ×0.5": 4607, "a_pi ×2": 4717,
        "psi_xi ×0.5": 4648, "psi_xi ×2": 4648, "beta ×0.5": 4598, "beta ×2": 4672,
        "vitesses ×0.5": 4978, "vitesses ×2": 4221},
}
# Horizons exécutés H > H₀ (P767), déclarés avant l'essai depuis t½ et P relus sous le rappel de dette (#338) ; à 2 %, le même pour
# les quatre chocs. Une branche absente s'exécute à H₀.
H_EXECUTES: dict[float, dict[str, int]] = {
    0.02: {"lambda_ti ×0.5": 7050, "vitesses ×0.5": 12023},
    0.0: {"lambda_ti ×0.5": 6154, "vitesses ×0.5": 7024},
    0.10: {"lambda_ti ×0.5": 7252, "vitesses ×0.5": 8917},
}
# Lectures de la racine par π̄ de la colonne (P546 : à 2 %, max des lectures à 2 % et 3 %).
PI_DES_LECTURES = {0.0: (0.0,), 0.02: (0.02, 0.03), 0.10: (0.10,)}

# E-8b (P545, P547 ; règle, point 8).
# Relue avant l'essai sous le rappel de dette (#338), par la règle de 7850243128 : plus lente des lectures sur [1 800 ; 2 400[
# (rapport des accroissements des moyennes de e par 60 pas), au millième. 397,115 avant.
T_DEMI_E8B = 397.678  # pas, racine réelle
H_E8B = 7954
H_PRIME_E8B = 5965
LARGEUR_E8B = 60  # fenêtres W1 = [H − 120 ; H − 60[, W2 = [H − 60 ; H[
SEUIL_PALIER = 1e-3
SEUIL_PLAT = 1e-5
SEUIL_ARRIVEE_E8B = 1e-6  # |ē(H) − ē(H′)| ≤ 0,1 × 1e−5
DEBUT_RACINE_E8B = 1800  # premier pas des moyennes dont les accroissements disent la racine réelle
PAS_PUBLIES_E8B = (2, 11, 59, 119)  # tours 3, 12, 60, 120 (puis H)

# Mode court (`--court`) : essai de la chaîne, horizons fictifs, aucun verdict.
T_DEMI_COURT = 12.0


# --------------------------------------------------------------------------
# Règle de validité (fonctions de jugement, pures)
# --------------------------------------------------------------------------


class MesureRefusee(Exception):
    """Refus typé de l'outil : table des H discordante, banc non conforme. Non concluant dans
    `main`, comme les refus typés du moteur et de l'outil du critère S1 (J3)."""


class HorsDuDomaine(Exception):
    """Enveloppe hors de son domaine (T′ − W − ℓ sous le premier pas relevé) : arrêt sans verdict,
    avec rapport (règle, point 1)."""


@dataclass(frozen=True)
class Racine:
    """Racine déclarée d'une trajectoire : t½ en pas, période P de la paire complexe (ou None),
    nature publiée."""

    t_demi: float
    periode: float | None
    nature: str

    @property
    def D(self) -> int:
        return math.ceil(DEMI_VIES_ARRIVEE * self.t_demi)

    @property
    def ell(self) -> int:
        return math.ceil(self.t_demi)

    @property
    def W(self) -> int:
        return max(self.D, math.ceil(self.periode)) if self.periode is not None else self.D


def horizon(racine: Racine, k: int, minimum: int = H_MIN) -> int:
    """H = max(720 ; ⌈k t½⌉) (P544) ; `minimum` = 0 en mode court seulement."""
    return max(minimum, math.ceil(k * racine.t_demi))


@dataclass(frozen=True)
class Horizon:
    """Horizons d'une trajectoire : H₀ (20 ou 24 demi-vies), H exécuté, et le H demandé s'il dépasse le plafond
    (branche « non mesurable », exécutée à H₀), None sinon."""

    H0: int
    H: int
    hors_plafond: int | None = None


def horizon_execute(racine: Racine, h0: int) -> int:
    """H = max(H₀ ; D + W + ℓ + 24) si une paire complexe est lue, H₀ sinon (P767, point 2)."""
    return h0 if racine.periode is None else max(h0, racine.D + racine.W + racine.ell + MARGE_FENETRE)


def lire_horizon(h0: int, h_declare: int | None, racine: Racine) -> Horizon:
    """Horizon d'une trajectoire depuis H₀ et le H > H₀ déclaré (None : aucun) ; `MesureRefusee` si le déclaré, H₀ compris
    quand rien ne l'est, s'écarte de plus d'un pas du calcul (P767, points 4 et 5)."""
    calcule = horizon_execute(racine, h0)
    if calcule > h0 and calcule > PLAFOND_DEMI_VIES * racine.t_demi:
        return Horizon(h0, h0, calcule)
    h = h0 if h_declare is None else h_declare
    if abs(h - calcule) > TOLERANCE_HORIZON_EXECUTE:
        raise MesureRefusee(f"H exécuté déclaré {h} discordant : calculé {calcule} (H₀ = {h0}, D + W + ℓ + {MARGE_FENETRE} = "
                            f"{racine.D + racine.W + racine.ell + MARGE_FENETRE})")
    return Horizon(h0, h)


@dataclass(frozen=True)
class Serie:
    """Valeurs d'une grandeur aux pas consécutifs premier, premier + 1, …"""

    premier: int
    valeurs: np.ndarray

    @property
    def dernier(self) -> int:
        return self.premier + len(self.valeurs) - 1

    def __call__(self, t: int) -> float:
        if not self.premier <= t <= self.dernier:
            raise IndexError(f"pas {t} hors de [{self.premier} ; {self.dernier}]")
        return float(self.valeurs[t - self.premier])


def enveloppe(x: Serie, t: int, racine: Racine) -> float:
    """E(t) = max_{s ∈ [t − W ; t]} |x_s − x_{s−ℓ}|/(2^{ℓ/t½} − 1) · 2^{−(t−s)/t½} (règle, point 1)."""
    ell, W, t_demi = racine.ell, racine.W, racine.t_demi
    if t - W - ell < x.premier or t > x.dernier:
        raise HorsDuDomaine(f"enveloppe au pas {t} : t − W − ℓ = {t - W - ell} sous le premier pas "
                            f"relevé {x.premier} (W = {W}, ℓ = {ell})")
    i = t - x.premier
    s = np.arange(t - W, t + 1)
    j = s - x.premier
    ecarts = np.abs(x.valeurs[j] - x.valeurs[j - ell]) / (2.0 ** (ell / t_demi) - 1.0)
    return float(np.max(ecarts * np.exp2(-(i - j) / t_demi)))


def taux_kappa(e_T: float, e_Tp: float, racine: Racine) -> float:
    """κ = log₂(E(T′)/E(T)) · t½/D (règle, point 2) ; NaN si l'une des deux enveloppes n'est pas
    finie (les contrôles de finitude de `juger` et de `statut_e8b` en font un arrêt sans verdict,
    jamais un statut ; une enveloppe infinie face à une finie non nulle ferait lever `log2(0)`) ;
    sinon +∞ si E(T) = 0, −∞ si seul E(T′) est nul."""
    if not (math.isfinite(e_T) and math.isfinite(e_Tp)):
        return math.nan
    if e_T == 0.0:
        return math.inf
    if e_Tp == 0.0:
        return -math.inf
    return math.log2(e_Tp / e_T) * racine.t_demi / racine.D


@dataclass(frozen=True)
class Arrivee:
    """Arrivée d'une grandeur sur une trajectoire : x(T), x(T′), E(T), E(T′), κ, T, T′, et valeurs
    aux pas de `PAS_I1` (None hors de la trajectoire) ; `defaut` : motif d'arrêt sans verdict ; `x_H0` : x(H₀ − 1)
    quand H > H₀, None sinon (P767)."""

    x_T: float
    x_Tp: float
    e_T: float
    e_Tp: float
    kappa: float
    T: int
    Tp: int
    aux_pas_i1: tuple
    defaut: str | None = None
    x_H0: float | None = None


def arrivee(x: Serie, T: int, racine: Racine, T0: int | None = None) -> Arrivee:
    """Arrivée de `x` au dernier pas exécuté T, contrôle à T′ = T − D ; `T0` = H₀ − 1 < T : seconde lecture."""
    Tp = T - racine.D
    aux = tuple(x(t) if x.premier <= t <= x.dernier else None for t in PAS_I1)
    try:
        e_T, e_Tp = enveloppe(x, T, racine), enveloppe(x, Tp, racine)
    except HorsDuDomaine as exc:
        return Arrivee(math.nan, math.nan, math.nan, math.nan, math.nan, T, Tp, aux, str(exc))
    return Arrivee(x(T), x(Tp), e_T, e_Tp, taux_kappa(e_T, e_Tp, racine), T, Tp, aux,
                   x_H0=x(T0) if T0 is not None and T0 < T else None)


def arrivee_a_l_horizon(x: Serie, h: Horizon, racine: Racine) -> Arrivee:
    """Arrivée à H − 1, lue aussi à H₀ − 1 si H > H₀ ; au-delà du plafond, « non mesurable » (P767)."""
    a = arrivee(x, h.H - 1, racine, h.H0 - 1)
    return a if h.hors_plafond is None else dataclasses.replace(
        a, defaut=f"{NON_MESURABLE} (plafond : H = {h.hors_plafond} pas au-delà de {PLAFOND_DEMI_VIES} t½, arrêt à H₀ = {h.H0})")


def sous_le_seuil(d: float, seuil: float, strict: bool) -> bool:
    return d < seuil if strict else d <= seuil


def statut(d: float, delta_min: float, kappa_b: float, kappa_c: float, seuil: float, *,
           strict: bool = False) -> str:
    """Statut d'un quintuple (règle, point 4) ; `strict` : tenu si d < seuil (seuil 3, (Gp))."""
    if sous_le_seuil(d, seuil, strict):
        return "tenu"
    if delta_min > seuil:
        return "non tenu"
    if kappa_b >= KAPPA_MIN and kappa_c >= KAPPA_MIN:
        return "non concluant (horizon)"
    return "non concluant (racine)"


@dataclass(frozen=True)
class Jugement:
    """Quintuple jugé (règle, point 6)."""

    x_b: float
    x_c: float
    den: float
    d: float
    d_prime: float
    eb: float  # E_b(T)/den
    eb_prime: float  # E_b(T′)/den
    kappa_b: float
    ec: float
    ec_prime: float
    kappa_c: float
    delta_min: float
    statut: str
    lecture_H0: tuple[float, float, float] | None = None  # (x_b, x_c, d) à H₀ − 1, double lecture (P767)

    @property
    def rapport(self) -> float:
        return self.d / self.d_prime if self.d_prime != 0.0 else math.inf


def juger(b: Arrivee, c: Arrivee | None, seuil: float, *, ferme: float | None = None,
          absolu: bool = False, strict: bool = False, den_fixe: float | None = None) -> Jugement:
    """Juge la branche `b` contre la trajectoire `c` ou contre la forme fermée `ferme` (E_c = 0,
    κ_c = +∞) ; `absolu` : dénominateur 1 (seuil absolu), `den_fixe` : dénominateur déclaré (ligne
    8-9 (s)), sinon max(|x_c| ; `PLANCHER`). Une valeur non finie (x, E) : arrêt sans verdict. Double lecture (P767) dès que
    l'une des deux trajectoires a H > H₀ : « tenu » à H − 1 devient « non concluant (horizon) » si l'écart à H₀ − 1 ne
    l'est pas."""
    if (c is None) == (ferme is None):
        raise ValueError("un comparateur, trajectoire ou forme fermée, est attendu")
    if c is not None:
        x_c, x_cp, e_c, e_cp, k_c = c.x_T, c.x_Tp, c.e_T, c.e_Tp, c.kappa
        defaut = b.defaut or c.defaut
    else:
        x_c = x_cp = ferme
        e_c = e_cp = 0.0
        k_c = math.inf
        defaut = b.defaut
    if defaut is None and not all(math.isfinite(v) for v in (b.x_T, b.x_Tp, b.e_T, b.e_Tp, x_c, x_cp,
                                                              e_c, e_cp)):
        defaut = "valeur non finie"
    lecture = None
    if b.x_H0 is not None or (c is not None and c.x_H0 is not None):
        x_b0 = b.x_T if b.x_H0 is None else b.x_H0
        x_c0 = ferme if c is None else c.x_T if c.x_H0 is None else c.x_H0
        den_0 = den_fixe if den_fixe is not None else 1.0 if absolu else max(abs(x_c0), PLANCHER)
        lecture = (x_b0, x_c0, abs(x_b0 - x_c0) / den_0)
        if defaut is None and not all(map(math.isfinite, lecture)):
            defaut = "valeur non finie"
    if defaut is not None:
        nan = math.nan
        return Jugement(b.x_T, x_c, nan, nan, nan, nan, nan, nan, nan, nan, nan, nan,
                        defaut if defaut.startswith(NON_MESURABLE) else f"arrêt sans verdict ({defaut})")
    if den_fixe is not None:
        den = den_p = den_fixe
    else:
        den = 1.0 if absolu else max(abs(x_c), PLANCHER)
        den_p = 1.0 if absolu else max(abs(x_cp), PLANCHER)
    d = abs(b.x_T - x_c) / den
    d_p = abs(b.x_Tp - x_cp) / den_p
    delta_min = d - MARGE * (b.e_T + e_c) / den
    st = statut(d, delta_min, b.kappa, k_c, seuil, strict=strict)
    if st == "tenu" and lecture is not None and not sous_le_seuil(lecture[2], seuil, strict):
        st = "non concluant (horizon)"
    return Jugement(b.x_T, x_c, den, d, d_p, b.e_T / den, b.e_Tp / den, b.kappa, e_c / den,
                    e_cp / den, k_c, delta_min, st, lecture)


NON_MESURABLE = "non mesurable"  # statut d'une branche au-delà du plafond (P767, point 4)


def est_un_arret(st: str) -> bool:
    """Statut sans verdict, qui arrête l'agrégation : « arrêt … » ou « non mesurable … »."""
    return st.startswith(("arrêt", NON_MESURABLE))


DEN_LIGNE_8_9 = 0.01  # ligne 8-9 (s) : den = 0,01 (avis de `monnaie` 7851558160, § 3.2 ; décision 2)


def juger_ligne_8_9(r_hat: Arrivee, r_bar: float, r_ferme: float) -> Jugement:
    """Ligne 8-9 (s) de I1 sous (Gp) : r̂*_H − r̄ contre la forme fermée r̄(θ_G × 1,01) − r̄,
    den = 0,01, d < 1e−3 (strict) ; publiée avec son statut, hors du verdict de S2."""
    decale = dataclasses.replace(r_hat, x_T=r_hat.x_T - r_bar, x_Tp=r_hat.x_Tp - r_bar,
                                 x_H0=None if r_hat.x_H0 is None else r_hat.x_H0 - r_bar)
    return juger(decale, None, SEUIL_GP, ferme=r_ferme - r_bar, strict=True, den_fixe=DEN_LIGNE_8_9)


def agreger(statuts, arrets: int = 0) -> str:
    """Agrégation de S2 : arrêt (aucun verdict) si `arrets` > 0 ou si un statut est un arrêt (`est_un_arret`) ;
    sinon non tenu si un statut est non tenu ; sinon non concluant, avec le décompte par type ;
    sinon tenu."""
    statuts = list(statuts)
    arrets += sum(map(est_un_arret, statuts))
    if arrets:
        return f"arrêt, aucun verdict (condition d'arrêt : {arrets} cas, rapport au mainteneur)"
    if "non tenu" in statuts:
        return f"non tenu ({statuts.count('non tenu')} quintuple(s))"
    horizon_, racine_ = (statuts.count("non concluant (horizon)"),
                         statuts.count("non concluant (racine)"))
    if horizon_ or racine_:
        return f"non concluant (horizon : {horizon_} ; racine : {racine_})"
    return "tenu"


def controler_horizon(h_declare: int, racine: Racine, k: int) -> None:
    """Contrôle de la table des H : k t½ dans ]H − 1 − `TOLERANCE_HORIZON` ; H + `TOLERANCE_HORIZON`]
    (H > 720), ou k t½ ≤ 720 + tolérance (H = 720) ; sinon `MesureRefusee`."""
    kt = k * racine.t_demi
    if h_declare == H_MIN:
        tenu = kt <= H_MIN + TOLERANCE_HORIZON
    else:
        tenu = h_declare - 1 - TOLERANCE_HORIZON < kt <= h_declare + TOLERANCE_HORIZON
    if not tenu:
        raise MesureRefusee(f"H déclaré {h_declare} discordant : {k} t½ = {kt:.4f} pas "
                            f"(t½ = {racine.t_demi:.4f})")


def periode_declaree(restantes_par_lecture) -> float | None:
    """P : pour chaque lecture qui fixe t½, période de la paire complexe de plus grand module parmi
    ses valeurs propres restantes ; la plus longue des lectures ; None sans paire complexe."""
    periodes = []
    for restantes in restantes_par_lecture:
        complexes = [complex(z) for z in restantes if abs(complex(z).imag) > SEUIL_PARTIE_IMAGINAIRE]
        if complexes:
            z = max(complexes, key=lambda w: (abs(w), -abs(math.atan2(w.imag, w.real))))
            periodes.append(2.0 * math.pi / abs(math.atan2(z.imag, z.real)))
    return max(periodes) if periodes else None


SEUIL_PARTIE_IMAGINAIRE = 1e-12  # celui de `linearisation.nature_racine` (contrôlé par un test)


def identite_c46(r_hat_0: float, r_hat_t: float, a_I: float, L_0: float, L_t: float):
    """Identité de C46 : (écart relatif, tenu) de |(r̂*_t − r̂*_0)/a_I − (L_t − L_0)| ≤ 1e−6
    |(r̂*_t − r̂*_0)/a_I| ; un dépassement est « non tenu » (identité exacte, hors de la règle)."""
    gauche = (r_hat_t - r_hat_0) / a_I
    ecart = abs(gauche - (L_t - L_0))
    rel = ecart / abs(gauche) if gauche != 0.0 else (0.0 if ecart == 0.0 else math.inf)
    return rel, ecart <= SEUIL_C46 * abs(gauche)


def ecart_de_prix(prix, t: int, pi_etoile: float) -> float:
    """L_t = (1/n_a) Σ_{k=t−13}^{t−2} ln(P_k/P*_k), P*_k = P_0 (1 + π*)^{k/n_a} ; `prix` indexé par
    k + 13 (k = −13, …)."""
    ln_p0 = math.log(prix[13])
    pente = math.log1p(pi_etoile) / N_A
    return math.fsum(math.log(prix[k + 13]) - (ln_p0 + k * pente)
                     for k in range(t - 13, t - 1)) / N_A


# E-8b ---------------------------------------------------------------------


NON_FINIE_E8B = "valeur non finie"  # classe de `classer_e8b` hors de la règle
ARRET_E8B = "arrêt sans verdict (valeur non finie)"  # statut de `statut_e8b` correspondant


def classer_e8b(e, fin: int) -> tuple[str, float, float]:
    """Classement de E-8b à la fin `fin` (H ou H′) : (classe, m1, m2), m1 et m2 moyennes de e sur
    [fin − 120 ; fin − 60[ et [fin − 60 ; fin[ (`math.fsum`) ; « valeur non finie » si une valeur de
    e sur [fin − 120 ; fin[ n'est pas finie ; « nouveau palier » si |m2| ≥ 1e−3 et |m1 − m2| < 1e−5 ;
    « retour » si |e_{fin−1}| < 1e−3 ; « dérive continue » sinon."""
    if not all(math.isfinite(v) for v in e[fin - 2 * LARGEUR_E8B:fin]):
        return NON_FINIE_E8B, math.nan, math.nan
    m1 = math.fsum(e[fin - 2 * LARGEUR_E8B:fin - LARGEUR_E8B]) / LARGEUR_E8B
    m2 = math.fsum(e[fin - LARGEUR_E8B:fin]) / LARGEUR_E8B
    if abs(m2) >= SEUIL_PALIER and abs(m1 - m2) < SEUIL_PLAT:
        return "nouveau palier", m1, m2
    if abs(e[fin - 1]) < SEUIL_PALIER:
        return "retour", m1, m2
    return "dérive continue", m1, m2


def controler_racine_e8b(e) -> None:
    """Racine de E-8b réelle, comme déclarée : moyennes de e par 60 pas depuis `DEBUT_RACINE_E8B`, accroissements successifs de même
    signe et décroissants ; sinon `MesureRefusee`, l'essai revient au mainteneur (P767, point 6 : une racine devenue complexe)."""
    m = [math.fsum(e[k:k + LARGEUR_E8B]) / LARGEUR_E8B for k in range(DEBUT_RACINE_E8B, len(e) - LARGEUR_E8B + 1, LARGEUR_E8B)]
    d = [b - a for a, b in zip(m, m[1:])]
    for k, (a, b) in enumerate(zip(d, d[1:])):
        if not 0.0 < (b / a if a != 0.0 else math.nan) < 1.0:
            raise MesureRefusee(f"E-8b : racine non réelle positive, accroissements {a:.3e} puis {b:.3e} au pas "
                                f"{DEBUT_RACINE_E8B + (k + 1) * LARGEUR_E8B} ; retour au mainteneur")


def statut_e8b(classe_H: str, classe_Hp: str, ebar_H: float, ebar_Hp: float, kappa: float,
               arret: bool = False) -> tuple[str, bool | None]:
    """Statut de E-8b dans l'ordre de la règle (point 8) : (statut, contrôle d'arrivée tenu ou None
    s'il ne s'applique pas) ; une classe « valeur non finie » ou un ē ou un κ non fini (NaN) : arrêt
    sans verdict, jamais une classe de la règle."""
    if arret:
        return "non mesurable", None
    if (NON_FINIE_E8B in (classe_H, classe_Hp) or math.isnan(kappa)
            or not (math.isfinite(ebar_H) and math.isfinite(ebar_Hp))):
        return ARRET_E8B, None
    if classe_H == "dérive continue":
        return ("non concluant (horizon)" if kappa >= KAPPA_MIN else "dérive continue"), None
    atteinte = classe_Hp == classe_H and abs(ebar_H - ebar_Hp) <= SEUIL_ARRIVEE_E8B
    if atteinte:
        return classe_H, True
    return ("non concluant (horizon)" if kappa >= KAPPA_MIN else "non concluant (racine)"), False


# --------------------------------------------------------------------------
# Chargement par chemin (modules de test et outils)
# --------------------------------------------------------------------------


def _rs():
    """`outils/ratio_de_sacrifice.py` (construction des branches, lecture de S1, chargeur)."""
    nom = "ratio_de_sacrifice"
    if nom in sys.modules:
        return sys.modules[nom]
    import importlib.util
    spec = importlib.util.spec_from_file_location(nom, OUTILS / "ratio_de_sacrifice.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[nom]
        raise
    return module


def modules():
    """(socle partiel, linéarisation, module de S1, socle complet, test zéro, F2, fiches 7 et 8),
    chargés par leur chemin."""
    rs = _rs()
    socle, lin, s1 = rs.modules()
    t78 = rs._charger("i1_fiches_7_et_8_pour_mesures_longues", INVARIANTS / "test_i1_fiches_7_et_8.py")
    sc = t78._socle_complet()
    zero = rs._charger("test_zero_du_critere_f2", INVARIANTS / "test_zero.py")
    f2 = rs._charger("attraction_f2_pour_mesures_longues", INVARIANTS / "test_attraction_f2.py")
    return types.SimpleNamespace(rs=rs, socle=socle, lin=lin, s1=s1, sc=sc, zero=zero, f2=f2,
                                 t78=t78)


# --------------------------------------------------------------------------
# Branches, racines, horizons
# --------------------------------------------------------------------------


def branches_de_s2() -> tuple[tuple[str, tuple[tuple[str, float], ...]], ...]:
    """Les 27 branches de S2 (§ 1 de `macro`) : grille G de la maquette, sans η_r."""
    m = _rs()._charger("maquette_conjointe", OUTILS / "maquette_conjointe.py")
    return tuple((nom, f) for nom, f in m.branches_grille()
                 if not any(p in EXCLUS_DE_LA_GRILLE for p, _ in f))


def valeurs_absolues(facteurs) -> dict[str, float]:
    rs = _rs()
    return {nom: f * rs.valeur_de_la_table(nom) for nom, f in facteurs}


def nature_des_lectures(lectures, nom: str, non_robustes, points_de_s1, regimes) -> str:
    """Nature de λ* de chaque lecture qui entre dans le max de t½ (π̄, régime), publiée (Q2 de
    `macro`) : « nature non robuste » pour les cas de `NATURE_NON_ROBUSTE` du critère S1 (J3),
    « robustesse non évaluée (π̄ hors de la grille de S1) » pour un π̄ hors de ses points."""
    morceaux = []
    for p, lecture in lectures:
        if p not in points_de_s1:
            mention = " ; robustesse non évaluée (π̄ hors de la grille de S1)"
        elif (nom, p) in non_robustes:
            mention = " ; nature non robuste"
        else:
            mention = ""
        morceaux.append(f"{100 * p:g} % : " + ", ".join(
            f"{lecture.lectures[r].nature} ({r})" for r in regimes) + mention)
    return " | ".join(morceaux)


def racine_de_la_branche(facteurs, pi: float, nom: str):
    """(Racine, π̄ de la lecture retenue) : t½ = max des lectures de `PI_DES_LECTURES[pi]` (pire des
    deux régimes) ; P lue sur toutes les lectures qui entrent dans ce max (chaque π̄ lu, deux
    régimes chacun ; décision 1 du mainteneur, 18/12/2026, commentaire 7854476242) ; nature de λ*
    de chaque lecture (`nature_des_lectures`)."""
    m = modules()
    valeurs = valeurs_absolues(facteurs)
    lectures = [(p, m.rs.lecture(m.rs.construire(p, valeurs))) for p in PI_DES_LECTURES[pi]]
    t_demi, p = max((math.log(0.5) / math.log(lecture.rayon), p) for p, lecture in lectures)
    periode = periode_declaree(lecture.lectures[r].restantes
                               for _, lecture in lectures for r in m.lin.REGIMES)
    nature = nature_des_lectures(lectures, nom, m.s1.NATURE_NON_ROBUSTE, m.s1.POINTS_PI,
                                 m.lin.REGIMES)
    return Racine(t_demi, periode, nature), p


def horizon_de_la_branche(pi: float, branche: str, choc: str, racine: Racine) -> Horizon:
    """H₀ déclaré et contrôlé (`controler_horizon`), puis H exécuté déclaré et contrôlé (`lire_horizon`)."""
    h0 = horizon_declare(pi, branche, choc)
    controler_horizon(h0, racine, DEMI_VIES[choc])
    return lire_horizon(h0, H_EXECUTES[pi].get(branche), racine)


def horizon_declare(pi: float, branche: str, choc: str | None) -> int:
    h = H_DECLARES[pi][branche]
    if pi == PI_VERDICT:
        return h[1] if choc == "pi*" else h[0]
    return h


# --------------------------------------------------------------------------
# Trajectoires
# --------------------------------------------------------------------------


class _ReleveLong:
    """Observateur : série du test zéro, grandeurs ajoutées (y/v, K^vol/(n_a y), I^vol/y, π^e,
    T^cou/PIB), P_t, r̂*_t, ti_t, régime de l'emploi et événements de C1 par pas (fonctions du test
    zéro et de F2, appelées sur un relevé d'un pas), hors de l'état, sans effet sur la trajectoire.
    ti_t (état d'ouverture du pas t, t = 0, …, comme r̂*_t) n'entre dans aucun jugement de S2 : il
    est lu par `outils/mesures_publiees_241_252.py` (#270)."""

    def __init__(self, etat, parametres, r_bar: float, m):
        from nations.observation.serie_test_zero import SerieDuTestZero
        self.serie = SerieDuTestZero(etat, pas_par_an=N_A, r_bar=r_bar)
        self._pas = m.sc.Releve()
        self._m = m
        self._parametres = parametres
        self._ouverture = etat
        self.extras = {nom: [] for nom in EXTRAS_JUGES + EXTRAS_PUBLIES}
        self.prix = list(reversed(etat.registre_prix))  # P_k, k = −13, … (indice k + 13)
        self.r_hat = [etat.r_hat_etoile]  # r̂*_t d'ouverture, t = 0, …
        self.ti = [etat.ti]  # ti_t d'ouverture, t = 0, … (#270, hors de S2)
        self.regimes = []
        self.c1 = {}  # catégorie → (nombre, premier pas)

    def relever(self, e):
        from nations.observation.observateur import FinDePas
        self.serie.relever(e)
        self._pas.relever(e)
        if type(e) is not FinDePas:
            return
        q = self._pas.pas.pop()
        o, v = self._ouverture, q["variables"]
        pib = q["1"] + q["2"] + q["3"] + q["4"]
        self.extras["y/v"].append(v["y"] / v["v"])
        self.extras["K^vol/(n_a y)"].append(o.K_vol / (N_A * v["y"]))
        self.extras["I^vol/y"].append(q["3"] / v["p"] / v["y"])
        self.extras["π^e"].append(e.etat.pi_e)
        self.extras["T^cou/PIB"].append(v["T_cou"] / pib)
        self.prix.append(e.etat.registre_prix[0])
        self.r_hat.append(e.etat.r_hat_etoile)
        self.ti.append(e.etat.ti)
        un_pas = types.SimpleNamespace(pas=[q])
        self.regimes.append(self._m.f2.regimes_de_l_emploi(o, un_pas)[0])
        ei = types.SimpleNamespace(etat=o, parametres=self._parametres)
        for cat, evts in self._m.zero.evenements_c1(ei, un_pas, None).items():
            if evts:
                n, premier = self.c1.get(cat, (0, evts[0][0]))
                self.c1[cat] = (n + len(evts), premier)
        self._ouverture = e.etat


@dataclass
class Trajectoire:
    """Trajectoire relevée : branche, choc, nombre de pas exécutés, arrêt, relevé."""

    branche: str
    choc: str | None
    nb_pas: int
    arret: Exception | None
    releve: _ReleveLong
    a_I: float
    pi_etoile: float


def ordonnanceur_et_etat(branche, choc: str | None, m, pi_marche: float = PI_MARCHE):
    """Ordonnanceur et état d'ouverture du pas 0 sous `choc` (composition hors de `src/`, F1) ;
    `pi_marche` : π*_0 du choc (π*), `PI_MARCHE` pour S2 (autres cibles : mesures de #241, #270)."""
    from nations.assemblage import socle as assemblage
    from nations.moteur import ordonnanceur as ordo
    from nations.moteur.parametres import varier
    from nations.moteur.phases import PHASES
    socle, sc = m.socle, m.sc
    o, etat = branche.ordonnanceur, branche.etat
    if choc == "G":
        if sc.TOURS_DU_CHOC != TOURS_DU_CHOC_G:
            raise MesureRefusee(f"choc (G) : {sc.TOURS_DU_CHOC} tours au lieu de {TOURS_DU_CHOC_G}")
        o = ordo.assembler(PHASES, sc.blocs(socle, sc.bloc_9_compose(sc.choc_de_theta_G(FACTEUR_G))),
                           o.parametres, assemblage.ENTREES_DU_SOCLE)
    elif choc == "Gp":
        fp = o.parametres.finances_publiques
        theta = fp.theta_G * FACTEUR_G
        parametres = dataclasses.replace(o.parametres, finances_publiques=varier(fp, theta_G=theta))
        o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(), parametres, assemblage.ENTREES_DU_SOCLE)
        m.lin.controler_activite(o.parametres, {("finances_publiques", "theta_G"): theta})
    elif choc == "pi*":
        etat = dataclasses.replace(etat, pi_etoile=pi_marche)
    elif choc == "pi^e":
        etat = dataclasses.replace(etat, pi_e=etat.pi_e + CHOC_PI_E)
    elif choc is not None:
        raise ValueError(f"choc inconnu : {choc!r}")
    return o, etat


def derouler(nom: str, branche, choc: str | None, nb_pas: int,
             pi_marche: float = PI_MARCHE) -> Trajectoire:
    """`nb_pas` pas depuis l'état résolu de `branche` sous `choc` ; arrêt du noyau ou du moteur
    relevé, jamais rattrapé autrement ; `pi_marche` : π*_0 du choc (π*) (`ordonnanceur_et_etat`)."""
    from nations.assemblage import socle as assemblage
    from nations.moteur import ordonnanceur as ordo
    from nations.moteur.diagnostics import ArretMoteur
    from nations.noyau.diagnostics import ArretNoyau
    m = modules()
    o, etat = ordonnanceur_et_etat(branche, choc, m, pi_marche)
    releve = _ReleveLong(etat, o.parametres, float(branche.sentier.par.rbar), m)
    entrees = assemblage.entrees_du_tour()
    arret = None
    try:
        for _ in range(nb_pas):
            etat = ordo.executer_pas(etat, entrees, o, releve)
    except (ArretNoyau, ArretMoteur) as exc:
        arret = exc
    a_I = m.lin.valeur_relue(o.parametres, "banque_centrale", "a_I")
    return Trajectoire(nom, choc, nb_pas, arret, releve, float(a_I), branche.etat.pi_etoile
                       if choc != "pi*" else pi_marche)


def series(traj: Trajectoire) -> dict[str, Serie | None]:
    """Grandeur → `Serie` (pas consécutifs), None si la série a un trou (rapport sans objet)."""
    rendus = {}
    serie = traj.releve.serie
    for nom in GRANDEURS_JUGEES + EXTRAS_PUBLIES:
        if nom in traj.releve.extras:
            rendus[nom] = Serie(0, np.array(traj.releve.extras[nom]))
            continue
        pts = serie.serie(nom)
        if not pts:
            rendus[nom] = None
            continue
        t0 = pts[0][0]
        if any(t != t0 + i for i, (t, _) in enumerate(pts)):
            rendus[nom] = None
            continue
        rendus[nom] = Serie(t0, np.array([x for _, x in pts]))
    return rendus


def controle_b19(traj: Trajectoire) -> tuple[float, bool]:
    """(max |x|/S^CB sur les pas et les quatre grandeurs nulles, tenu) : ≤ 1e−12, et valeurs en u.m.
    exactement nulles aux pas où S^CB = 0 (#180, règle 1)."""
    serie = traj.releve.serie
    pire = max((abs(x) for nom in B19_NULLES for _, x in serie.serie(nom)), default=0.0)
    en_um = all(x == 0.0 for nom in B19_NULLES for _, x in serie.valeurs_a_echelle_nulle(nom))
    return pire, pire <= SEUIL_B19 and en_um


def _grandeurs_jugees() -> tuple[str, ...]:
    from nations.observation.serie_test_zero import GRANDEURS
    return tuple(n for n in GRANDEURS if n not in B19_NULLES) + EXTRAS_JUGES


GRANDEURS_JUGEES = _grandeurs_jugees()


# --------------------------------------------------------------------------
# Formes fermées (script de l'état stationnaire)
# --------------------------------------------------------------------------


def formes_fermees(pi: float) -> dict[str, dict[str, float]]:
    """Formes fermées (α) : « pi* » (marche de 2 à 3 %, `mesure_alpha`) à π̄ = 2 % ; « Gp » (θ_G ×
    1,01, `resoudre_alpha`, lecture A, ϱ̄_L et ϱ̄_D tenues, racine unique) à chaque π̄. Valeurs : r̂*, tu,
    K^vol/(n_a y), I^vol/y, T^cou/PIB (Gp)."""
    m = modules()
    es = m.socle.script()
    par = m.socle.sentier(pi).par
    rendus = {}
    if pi == PI_VERDICT:
        mes = es.mesure_alpha(par, PI_MARCHE, N_A)
        a = mes["allocations"]
        rendus["pi*"] = {"r̂*": mes["r_alpha"], "B2": a["tu"], "K^vol/(n_a y)": a["K^vol/(n_a y)"],
                         "I^vol/y": a["I^vol/y"]}
    base = dataclasses.replace(par, pi_cible=pi, n_a=N_A, rbar=0.01)
    e0 = es.etat_stationnaire(base)
    res = es.resoudre_alpha(base, FACTEUR_G * e0["theta_G"], es.normes_de(e0))
    r = es.racine_unique(res, f"θ_G × {FACTEUR_G}, π* = {pi!r}")["r"]
    e1 = es.etat_stationnaire(base, r_neutre=r, **es.normes_de(e0), controler=False)
    a = es.allocations_alpha(e1, N_A)
    rendus["Gp"] = {"r̂*": r, "B7": pi, "π^e": pi, "B2": a["tu"], "K^vol/(n_a y)": a["K^vol/(n_a y)"],
                    "I^vol/y": a["I^vol/y"], "T^cou/PIB": a["T^cou/PIB"], "r̄": base.rbar}
    e_ref = es.etat_stationnaire(base)
    a0 = es.allocations_alpha(e_ref, N_A)
    rendus["définition"] = {"y/v": e_ref["y"] / e_ref["v"], "K^vol/(n_a y)": a0["K^vol/(n_a y)"],
                            "I^vol/y": a0["I^vol/y"]}
    return rendus


# --------------------------------------------------------------------------
# Publication
# --------------------------------------------------------------------------


def _f(x, fmt: str = ".6e") -> str:
    if x is None:
        return "—"
    if isinstance(x, float) and math.isinf(x):
        return "+inf" if x > 0 else "−inf"
    if isinstance(x, float) and math.isnan(x):
        return "nan"
    return format(x, fmt)


def ligne_de_jugement(prefixe: str, j: Jugement, t_demi_b: float, t_demi_c: float | None) -> str:
    texte = (f"{prefixe} : x_b = {_f(j.x_b, '.12g')} ; x_c = {_f(j.x_c, '.12g')} ; den = {_f(j.den, '.6g')}"
             f" ; d(T) = {_f(j.d)} ; d(T′) = {_f(j.d_prime)} ; d(T)/d(T′) = {_f(j.rapport, '.4g')}"
             f" ; E_b/den = {_f(j.eb)} (T), {_f(j.eb_prime)} (T′) ; κ_b = {_f(j.kappa_b, '.4f')}"
             f" ; E_c/den = {_f(j.ec)} (T), {_f(j.ec_prime)} (T′) ; κ_c = {_f(j.kappa_c, '.4f')}"
             f" ; Δ_min = {_f(j.delta_min)}"
             + (" ; à H₀ − 1 : x_b = {}, x_c = {}, d = {}".format(*(_f(v, f) for v, f in zip(j.lecture_H0, (".12g", ".12g", ".6e"))))
                if j.lecture_H0 is not None else "") + f" : {j.statut}")
    if j.statut == "non concluant (racine)":
        lents = [f"t½/κ_{n} = {t / k:.2f} pas" for n, t, k in (("b", t_demi_b, j.kappa_b),
                                                                 ("c", t_demi_c, j.kappa_c))
                 if t is not None and 0.0 < k < KAPPA_MIN]
        if lents:
            texte += " ; convergence plus lente que la racine déclarée (" + ", ".join(lents) + ")"
        texte += " ; rapport au mainteneur"
    return texte


# Règle de #271 (visée le 20/12/2026, avis de `macro`) : nombres en notation e des enveloppes et de
# Δ_min, à 2 chiffres significatifs ; t½/κ (lignes de jugement et lignes « t½/κ (κ < 0,7 »), à 3.
RE_ENVELOPPE = re.compile(r"(E_[bc]/den = |\(T\), |Δ_min = )([-+]?[0-9.]+e[-+][0-9]+)")
RE_T_DEMI_SUR_KAPPA = re.compile(r"(t½/κ_[bc] = )([0-9.]+)( pas)")  # lignes de jugement
RE_MIN_MAX = re.compile(r"(min |max )([0-9.]+)( pas|,)")  # lignes « t½/κ (κ < 0,7 » seules
# R271 étendue (P603, visée le 21/12/2026 ; mise en œuvre par R277-6, #277) : κ_b et κ_c des lignes de
# jugement, t½ et P des lignes de racine lue par `outils/linearisation.py`, à 3 chiffres significatifs.
# Nombre reconnu (R277-4) ; « nan », « +inf », « −inf » et « — » ne le sont pas et restent intacts.
NOMBRE = r"[-+]?[0-9.]+(?:e[-+][0-9]+)?"
RE_KAPPA = re.compile(r"( ; κ_[bc] = )(" + NOMBRE + ")")  # « t½/κ_b = » n'est pas précédé de « ; »
# Seul critère d'une racine lue (R277-6 (i)), partagé avec `outils/trajectoires_apres_choc.py` : la
# racine de E-8b, déclarée sans lecture (`pi_lu = None`), ne porte pas « lue à π̄ = » et reste brute.
RE_RACINE_LUE = re.compile(r"(t½ = )(" + NOMBRE + r")( pas, lue à π̄ = )")
RE_PERIODE = re.compile(r"( ; P = )(" + NOMBRE + ")( ; )")


def _a_3_chiffres(m) -> str:
    """Groupe 2 de `m` réécrit à 3 chiffres significatifs (« .2e »), signe compris, entre ses ancres."""
    return m.group(1) + format(float(m.group(2)), ".2e") + "".join(m.groups()[2:])


def normaliser_lapack(ligne: str) -> str:
    """Ligne de l'empreinte normalisée (règle R271 étendue, P603, #277 ; distincte de celle des durées
    de P531) : dans une ligne de jugement (« ; E_b/den = »), E_b/den, E_c/den (à T et T′) et Δ_min finis
    réécrits en « .1e », t½/κ_b, t½/κ_c, κ_b et κ_c en « .2e » ; dans une ligne « t½/κ (κ < 0,7 », min
    et max en « .2e » ; dans une ligne de racine lue (« t½ = <nombre> pas, lue à π̄ = »), t½ et P en
    « .2e » ; nan, ±inf, « — », les entiers (ℓ, D, W, H, H′), les lignes de E-8b et toute autre ligne
    inchangés."""
    if " ; E_b/den = " in ligne:
        ligne = RE_ENVELOPPE.sub(lambda m: m.group(1) + format(float(m.group(2)), ".1e"), ligne)
        ligne = RE_T_DEMI_SUR_KAPPA.sub(_a_3_chiffres, ligne)
        return RE_KAPPA.sub(_a_3_chiffres, ligne)
    if ligne.startswith("  t½/κ (κ < 0,7"):
        return RE_MIN_MAX.sub(_a_3_chiffres, ligne)
    if RE_RACINE_LUE.search(ligne):
        return RE_PERIODE.sub(_a_3_chiffres, RE_RACINE_LUE.sub(_a_3_chiffres, ligne, count=1), count=1)
    return ligne


def empreinte_normalisee(lignes, normaliser=normaliser_lapack) -> str:
    """SHA-256 des lignes normalisées par `normaliser` (UTF-8, fin de ligne « \\n ») ; par défaut
    `normaliser_lapack`, règle R271 étendue ; un autre outil passe la sienne (#270, R277-1)."""
    corps = "".join(normaliser(ligne) + "\n" for ligne in lignes)
    return hashlib.sha256(corps.encode("utf-8")).hexdigest()


def ligne_de_racine(racine: Racine, H: int, pi_lu: float | None) -> str:
    lu = f", lue à π̄ = {100 * pi_lu:g} %" if pi_lu is not None else ""
    return (f"t½ = {racine.t_demi:.4f} pas{lu} ; P = {_f(racine.periode, '.2f')} ; ℓ = {racine.ell} ; "
            f"D = {racine.D} ; W = {racine.W} ; H = {H} ; H′ = {H - racine.D} ; nature : {racine.nature}")


@dataclass
class Resume:
    """Résumé d'une trajectoire jugée : arrivées par grandeur, racine, horizons, et contrôles."""

    branche: str
    choc: str | None
    racine: Racine
    horizon: Horizon
    arrivees: dict
    arret: Exception | None
    c1: dict
    b19: tuple
    parcours: object
    r_hat: list
    prix: list
    a_I: float
    pi_etoile: float

    @property
    def H(self) -> int:
        return self.horizon.H


def resumer(traj: Trajectoire, racine: Racine, h: Horizon, m) -> Resume:
    T = h.H - 1
    sers = series(traj) if traj.arret is None else {}
    arr = {}
    for nom in GRANDEURS_JUGEES + EXTRAS_PUBLIES:
        s = sers.get(nom)
        if traj.arret is not None:
            arr[nom] = Arrivee(*([math.nan] * 5), T, T - racine.D, (None, None), "arrêt du moteur")
        elif s is None:
            arr[nom] = Arrivee(*([math.nan] * 5), T, T - racine.D, (None, None), "rapport sans objet")
        else:
            arr[nom] = arrivee_a_l_horizon(s, h, racine)
    return Resume(traj.branche, traj.choc, racine, h, arr, traj.arret, dict(traj.releve.c1),
                  controle_b19(traj), m.f2.parcours(traj.releve.regimes, len(traj.releve.regimes)),
                  traj.releve.r_hat, traj.releve.prix, traj.a_I, traj.pi_etoile)


def lignes_de_trajectoire(r: Resume, pi_lu: float | None, m) -> list[str]:
    lignes = [f"  racine : {ligne_de_racine(r.racine, r.H, pi_lu)}"]
    if r.horizon.hors_plafond is not None:
        lignes.append(f"  horizon : {r.horizon.hors_plafond} pas demandés, au-delà de {PLAFOND_DEMI_VIES} t½ : exécution à H₀ = "
                      f"{r.horizon.H0}, {NON_MESURABLE}, retour au mainteneur")
    elif r.H > r.horizon.H0:
        lignes.append(f"  horizon : H₀ = {r.horizon.H0} ; H = {r.H}, déclaré sur D + W + ℓ + {MARGE_FENETRE} = "
                      f"{horizon_execute(r.racine, 0)} (P767) ; double lecture à H − 1 et à H₀ − 1")
    if r.arret is not None:
        lignes.append(f"  ARRÊT au pas {len(r.r_hat) - 1} : {type(r.arret).__name__} : {r.arret}")
    nb_c1 = sum(n for n, _ in r.c1.values())
    lignes.append(f"  C1 : {nb_c1} événement(s)" + "".join(
        f" ; {cat} : {n} (premier au pas {p})" for cat, (n, p) in sorted(r.c1.items())))
    lignes.append(f"  B19 (Res, E^CB, B_CB, identité) : max |x|/S^CB = {r.b19[0]:.3e} (seuil 1e−12) : "
                  + ("tenu" if r.b19[1] else "non tenu"))
    lignes.append(f"  régime de l'emploi : {m.f2.texte_du_parcours(r.parcours)}")
    return lignes


# --------------------------------------------------------------------------
# Essai S2
# --------------------------------------------------------------------------


@dataclass
class Selection:
    pis: tuple
    branches: tuple  # (nom, facteurs)
    chocs: tuple
    court: bool
    complet: bool


def executer_s2(sel: Selection, sortie: list[str]) -> list[str]:
    """Exécute S2 sur la sélection ; écrit les lignes publiées dans `sortie` ; rend les statuts à
    π̄ = 2 % (agrégés par l'appelant)."""
    m = modules()
    statuts_verdict: list[str] = []
    arrets_verdict = 0
    for pi in sel.pis:
        chocs = tuple(c for c in sel.chocs if pi == PI_VERDICT or c in CHOCS_PUBLIES)
        if not chocs:
            continue
        sortie.append(f"=== S2, π̄ = {100 * pi:g} % " + ("(verdict)" if pi == PI_VERDICT
                                                       else "(publié sans verdict)"))
        fermees = formes_fermees(pi)
        if "pi*" in chocs:
            f = fermees["pi*"]
            sortie.append("formes fermées (α), marche de 2 à 3 % : " + " ; ".join(
                f"{k} = {v:.12g}" for k, v in f.items()))
        sortie.append("formes fermées (α), θ_G × 1,01 : " + " ; ".join(
            f"{k} = {v:.12g}" for k, v in fermees["Gp"].items()))
        resumes: dict[tuple[str, str | None], Resume] = {}
        lus: dict[str, tuple[Racine, float | None]] = {}
        for nom, facteurs in sel.branches:
            if sel.court:
                lus[nom] = (Racine(T_DEMI_COURT, None, "déclarée (mode court)"), None)
            else:
                lus[nom] = racine_de_la_branche(facteurs, pi, nom)

        def h_de(nom, choc):
            racine = lus[nom][0]
            if sel.court:
                h = horizon(racine, DEMI_VIES[choc], 0)
                return Horizon(h, h)
            return horizon_de_la_branche(pi, nom, choc, racine)

        # Contrôle sans choc (référence, horizon le plus long de la référence).
        branche_ref = m.rs.construire(pi, {})
        h_ctrl = max((h_de(REFERENCE, c) for c in chocs), key=lambda h: (h.H, h.H0))
        ctrl = derouler(REFERENCE, branche_ref, None, h_ctrl.H)
        sortie.append(f"--- contrôle sans choc, {REFERENCE}, {h_ctrl.H} pas")
        r_ctrl = resumer(ctrl, lus[REFERENCE][0], h_ctrl, m)
        sortie.extend(lignes_de_trajectoire(r_ctrl, lus[REFERENCE][1], m))
        sortie.append("  régime de l'emploi du contrôle : point fixe sur la frontière des régimes, "
                      "alternance numérique attendue, sans seuil")
        if pi == PI_VERDICT:
            arrets_verdict += r_ctrl.arret is not None or bool(r_ctrl.c1)
            if not r_ctrl.b19[1]:
                statuts_verdict.append("non tenu")
        sers_ctrl = series(ctrl) if ctrl.arret is None else {}
        planchers = []
        for g in GRANDEURS_JUGEES:
            s = sers_ctrl.get(g)
            if s is None:
                continue
            x0 = s(s.premier)
            planchers.append((float(np.max(np.abs(s.valeurs - x0))) / max(abs(x0), PLANCHER), g))
        if planchers:
            pire = max(planchers)
            sortie.append(f"  plancher numérique (max_t |x_t − x_0|/max(|x_0| ; 0,01)) : pire "
                          f"{pire[0]:.3e} ({pire[1]})")
        if pi == PI_VERDICT and ctrl.arret is None:
            sortie.append("  contrôle de définition au pas 0 (script) : " + " ; ".join(
                f"{g} : moteur {ctrl.releve.extras[g][0]:.15g}, script {v:.15g}, écart relatif "
                f"{abs(ctrl.releve.extras[g][0] / v - 1.0):.1e}"
                for g, v in fermees["définition"].items()))
            if not all(abs(ctrl.releve.extras[g][0] / v - 1.0) <= SEUIL_DEFINITION
                       for g, v in fermees["définition"].items()):
                sortie.append("  contrôle de définition NON TENU : arrêt sans verdict")
                arrets_verdict += 1
        resolues = {g: (s(s.premier) if s is not None else None) for g, s in sers_ctrl.items()}

        # Trajectoires : la référence d'abord (comparateur), puis les branches dans l'ordre canonique.
        ordre = sorted(sel.branches, key=lambda b: b[0] != REFERENCE)
        for nom, facteurs in ordre:
            branche = m.rs.construire(pi, valeurs_absolues(facteurs))
            for choc in chocs:
                h = h_de(nom, choc)
                traj = derouler(nom, branche, choc, h.H)
                r = resumer(traj, lus[nom][0], h, m)
                resumes[(nom, choc)] = r
                sortie.append(f"--- {nom}, {LIBELLES_CHOCS[choc]}")
                sortie.extend(lignes_de_trajectoire(r, lus[nom][1], m))
                kappas = [a.kappa for a in r.arrivees.values() if a.defaut is None
                          and 0.0 < a.kappa < KAPPA_MIN]
                if kappas:
                    sortie.append(f"  t½/κ (κ < 0,7, grandeurs de la trajectoire) : min "
                                  f"{r.racine.t_demi / max(kappas):.2f}, max {r.racine.t_demi / min(kappas):.2f} pas")
                if pi == PI_VERDICT:
                    arrets_verdict += (r.arret is not None or bool(r.c1))
                    if not r.b19[1]:
                        statuts_verdict.append("non tenu")
                statuts = juger_trajectoire(r, resumes.get((REFERENCE, choc)), fermees, resolues,
                                            sortie)
                if pi == PI_VERDICT:
                    statuts_verdict.extend(statuts)
        if pi == PI_VERDICT:
            sortie.append(f"S2 à π̄ = 2 % : {len(statuts_verdict)} statut(s) ; "
                          + ", ".join(f"{s} : {statuts_verdict.count(s)}"
                                      for s in sorted(set(statuts_verdict))))
    return statuts_verdict + ["arrêt"] * arrets_verdict


def juger_trajectoire(r: Resume, ref: Resume | None, fermees, resolues, sortie) -> list[str]:
    """Jugements d'une trajectoire (seuils 1 à 3, lignes 2 et 14 de I1, identité de C46) ; rend les
    statuts qui entrent dans l'agrégation de S2."""
    statuts = []
    choc, nom = r.choc, r.branche
    a = r.arrivees
    t_b, t_c = r.racine.t_demi, (ref.racine.t_demi if ref is not None else None)

    def publier(prefixe, j, contre_la_reference=True):
        statuts.append(j.statut)
        sortie.append(ligne_de_jugement(prefixe, j, t_b, t_c if contre_la_reference else None))
    if choc in ("G", "pi*", "pi^e") and ref is not None and nom != REFERENCE:
        for g in GRANDEURS_JUGEES:
            publier(f"  [1] {g} contre la référence", juger(a[g], ref.arrivees[g], SEUIL_S2))
    if choc in ("G", "pi^e"):
        for g in GRANDEURS_JUGEES:
            x0 = resolues.get(g)
            if x0 is not None and a[g].defaut is None:
                sortie.append(f"  écart à la valeur résolue (sans seuil), {g} : "
                              f"{abs(a[g].x_T - x0) / max(abs(x0), PLANCHER):.3e}")
    if choc == "pi*":
        f = fermees["pi*"]
        publier("  [2] r̂* contre r̄_α(3 %) (absolu, 1e−4)",
                juger(a["r̂*"], None, SEUIL_R_HAT_MARCHE, ferme=f["r̂*"], absolu=True), False)
        for g in ("B2", "K^vol/(n_a y)", "I^vol/y"):
            publier(f"  [2] {g} contre la forme fermée (α) à 3 %",
                    juger(a[g], None, SEUIL_S2, ferme=f[g]), False)
        for g in ("B7", "B8"):
            if a[g].defaut is None:
                sortie.append(f"  {g} à l'arrivée (publié) : {a[g].x_T:.12g}"
                              + (f" ; B7 − π* = {a[g].x_T - PI_MARCHE:.3e}" if g == "B7" else ""))
    if choc == "Gp":
        f = fermees["Gp"]
        for g in ("r̂*", "B7", "π^e", "B2", "K^vol/(n_a y)", "I^vol/y"):
            publier(f"  [3 (i)] {g} contre la forme fermée (α) à θ_G × 1,01",
                    juger(a[g], None, SEUIL_GP, ferme=f[g], strict=True), False)
        if ref is not None and nom != REFERENCE:
            for g in GRANDEURS_JUGEES:
                publier(f"  [3 (ii)] {g} contre la référence",
                        juger(a[g], ref.arrivees[g], SEUIL_GP, strict=True))
        if r.arret is None:
            r_H = r.r_hat[r.H]
            sortie.append(f"  Δr̂* = r̂*_H − r̄ = {r_H - f['r̄']:.10e} ; Δr̂*/a_I = "
                          f"{(r_H - f['r̄']) / r.a_I:.10e} (a_I = {r.a_I:g}) ; forme fermée Δr̄ = "
                          f"{f['r̂*'] - f['r̄']:.10e} ; L_H = {ecart_de_prix(r.prix, r.H, r.pi_etoile):.10e}"
                          f" ; T^cou/PIB(T) = {a['T^cou/PIB'].x_T:.6e} (forme fermée "
                          f"{f['T^cou/PIB']:.6e})")
            # Ligne 8-9 (s) de I1 (décision 2) : publiée avec son statut, hors du verdict de S2.
            j = juger_ligne_8_9(a["r̂*"], f["r̄"], f["r̂*"])
            sortie.append(ligne_de_jugement("  [8-9 (s)] r̂*_H − r̄ contre la forme fermée (den = 0,01, "
                                            "< 1e−3 ; ligne de I1, hors du verdict de S2)", j, t_b, None))
            # Identité exacte de C46 (décision 3) : un échec entre dans le verdict de S2, comme B19.
            for libelle, t in (("H", r.H), ("H′", r.H - r.racine.D)):
                rel, tenu = identite_c46(r.r_hat[0], r.r_hat[t], r.a_I,
                                         ecart_de_prix(r.prix, 0, r.pi_etoile),
                                         ecart_de_prix(r.prix, t, r.pi_etoile))
                if not tenu:
                    statuts.append("non tenu")
                sortie.append(f"  identité de C46 à {libelle} = {t} : écart relatif {rel:.3e} "
                              f"(seuil 1e−6 ; entre dans le verdict de S2) : "
                              f"{'tenu' if tenu else 'non tenu'}")
    if choc == "G" and ref is not None and nom != REFERENCE:
        for params, grandeurs, absolu in (LIGNE_2, LIGNE_14):
            if not any(nom.startswith(p + " ") for p in params):
                continue
            ligne = "2" if not absolu else "14"
            for g in grandeurs:
                ecarts = []
                for i, t in enumerate(PAS_I1):
                    xb, xc = a[g].aux_pas_i1[i], ref.arrivees[g].aux_pas_i1[i]
                    if xb is None or xc is None:
                        ecarts.append(None)
                    else:
                        ecarts.append(abs(xb - xc) / (1.0 if absolu else max(abs(xc), PLANCHER)))
                texte = " ; ".join(f"après {t + 1} pas : {_f(e, '.3e')}" for t, e in zip(PAS_I1, ecarts))
                if absolu and None not in ecarts and ecarts[1] != 0.0:
                    texte += f" ; rapport 720/1 440 : {ecarts[0] / ecarts[1]:.3g} (sans verdict)"
                sortie.append(f"  ligne {ligne} de I1, {g} ({'absolu' if absolu else 'relatif'}), "
                              f"sans verdict : {texte}")
                if absolu:
                    j = juger(a[g], ref.arrivees[g], SEUIL_S2, absolu=True)  # ligne de I1, hors de S2
                    sortie.append(ligne_de_jugement(f"  ligne 14 de I1, {g} à H (absolu, 1e−6)", j,
                                                    t_b, t_c))
    return statuts


# --------------------------------------------------------------------------
# E-8b
# --------------------------------------------------------------------------


def trajectoires_e8b(nb_pas: int):
    """(choc, arrêt), (contrôle, arrêt), i_CB,0 du banc de E-8b (fixture `persistance` du test,
    à `nb_pas`)."""
    from nations.assemblage import socle as assemblage
    from nations.moteur import ordonnanceur as ordo
    from nations.moteur.phases import PHASES
    m = modules()
    socle, t78 = m.socle, m.t78
    sentier = socle.sentier(t78.PI_DU_BANC)
    tables = socle.parametres_du_sentier(sentier)
    if tables.finances_publiques.phi != 1.0:
        raise MesureRefusee("E-8b : φ ≠ 1 (C-HS attendu)")
    i_cb_0 = (1.0 + sentier.par.rbar) * (1.0 + t78.PI_DU_BANC) - 1.0
    tenu = t78.bloc_8_a_taux_tenu(lambda i_regle: i_cb_0 - t78.BAISSE_TENUE, t78._taux_neutre_inchange)
    rendus = []
    for blocs in (t78._avec_bloc_8(socle, tenu), assemblage.blocs_du_socle_complet()):
        o = ordo.assembler(PHASES, blocs, tables, assemblage.ENTREES_DU_SOCLE)
        etat = socle.etat_initial(sentier)
        releve = t78._ReleveDeE8b(etat)
        _, arret = t78._arreter_ou_mener(etat, o, releve, nb_pas, assemblage.entrees_du_tour())
        rendus.append((releve, arret))
    return rendus[0], rendus[1], i_cb_0


def texte_du_statut_e8b(st: str, kappa: float, t_demi: float, ebar: float) -> str:
    """Ligne publiée du statut de E-8b (réserves R1 et R2 de `monnaie`) : ē(H), palier pour C46 si
    le statut est « nouveau palier » ; si 0 < κ < 0,7, « convergence plus lente que la racine
    déclarée » et t½/κ ; « non concluant (racine) » : rapport au mainteneur."""
    texte = (f"  statut (sans verdict) : {st} ; ē(H) = {100 * ebar:+.6f} point (palier pour C46 si le "
             "statut est « nouveau palier », sous C-HS, φ = 1)")
    if 0.0 < kappa < KAPPA_MIN:
        texte += f" ; convergence plus lente que la racine déclarée (t½/κ = {t_demi / kappa:.2f} pas)"
    if st == "non concluant (racine)":
        texte += " ; rapport au mainteneur"
    return texte


def executer_e8b(court: bool, sortie: list[str]) -> str:
    """Classement de E-8b à son horizon (statut publié sans verdict)."""
    racine = Racine(T_DEMI_COURT if court else T_DEMI_E8B, None,
                    "déclarée (mode court)" if court else "réelle positive")
    H = horizon(racine, 20, 0) if court else H_E8B
    Hp = H - racine.D
    if not court and Hp != H_PRIME_E8B:
        raise MesureRefusee(f"E-8b : H′ = {Hp} au lieu de {H_PRIME_E8B}")
    sortie.append(f"=== E-8b (#211), banc à taux tenu (i_CB,0 − 1 point), {H} pas")
    sortie.append(f"  racine : {ligne_de_racine(racine, H, None)}")
    (choc, arret), (controle, arret_c), i_cb_0 = trajectoires_e8b(H)
    if arret is not None or arret_c is not None:
        sortie.append(f"  non mesurable (choc : {arret!r} ; contrôle : {arret_c!r})")
        return "non mesurable"
    if not all(i == i_cb_0 - modules().t78.BAISSE_TENUE for i in choc.i_cb):
        raise MesureRefusee("E-8b : i_CB du choc non tenu")
    if not all(r == choc.r_hat[0] for r in choc.r_hat):
        raise MesureRefusee("E-8b : r̂* du choc non figé")
    e = [choc.glissement(t) - controle.glissement(t) for t in range(H)]
    if not court:
        controler_racine_e8b(e)
    classe, m1, m2 = classer_e8b(e, H)
    classe_p, m1p, m2p = classer_e8b(e, Hp)
    x = Serie(0, np.array(e))
    try:
        e_T, e_Tp = enveloppe(x, H - 1, racine), enveloppe(x, Hp - 1, racine)
    except HorsDuDomaine as exc:
        sortie.append(f"  arrêt sans verdict : {exc}")
        return "arrêt"
    kappa = taux_kappa(e_T, e_Tp, racine)
    st, atteinte = statut_e8b(classe, classe_p, m2, m2p, kappa)
    sortie.extend([
        f"  i_CB,0 = {100 * i_cb_0:.6f} % ; i^règle (choc) à H − 1 : {100 * choc.i_regle[H - 1]:.6f} %",
        "  e_t : " + " ; ".join(f"tour {t + 1} : {e[t]:+.6e}" for t in (*PAS_PUBLIES_E8B, H - 1)),
        f"  à H : m1 = {m1:+.9e}, m2 = ē = {m2:+.9e}, |m1 − m2| = {abs(m1 - m2):.3e} ; |e_(H−1)| = "
        f"{abs(e[H - 1]):.6e} ; classe : {classe}",
        f"  à H′ = {Hp} : m1 = {m1p:+.9e}, ē(H′) = {m2p:+.9e} ; classe : {classe_p} ; |ē(H) − ē(H′)| = "
        f"{abs(m2 - m2p):.3e} (au plus 1e−6)" + ("" if atteinte is None else
                                              (" : atteinte" if atteinte else " : non atteinte")),
        f"  enveloppe : E(T) = {e_T:.6e}, E(T′) = {e_Tp:.6e}, κ = {_f(kappa, '.4f')}"
        + (f", t½/κ = {racine.t_demi / kappa:.2f} pas" if 0.0 < kappa < math.inf else ""),
        texte_du_statut_e8b(st, kappa, racine.t_demi, m2),
    ])
    return st


# --------------------------------------------------------------------------
# Entrée
# --------------------------------------------------------------------------


def _nom_de_branche(texte: str) -> str:
    return texte.strip().replace(" x", " ×")


CODE_REFUS = 2  # code de sortie d'un refus d'argument ou de sélection (convention d'argparse)


def refuser(message: str):
    """Refus d'argument ou de sélection : message sur la sortie d'erreur, code `CODE_REFUS` (avec
    ou sans `--strict`), distinct du code 1 réservé à « non tenu »."""
    print(f"mesures_longues.py : refus : {message}", file=sys.stderr)
    raise SystemExit(CODE_REFUS)


def selection(args) -> Selection:
    toutes = branches_de_s2()
    noms = [n for n, _ in toutes]
    if args.branches:
        voulues = [_nom_de_branche(t) for t in args.branches.split(";")]
        inconnues = [n for n in voulues if n not in noms]
        if inconnues:
            refuser(f"branches inconnues : {inconnues} (noms : {noms})")
        voulues = set(voulues) | {REFERENCE}
        branches = tuple(b for b in toutes if b[0] in voulues)
    else:
        branches = toutes
    if args.pi is None:
        pis = POINTS_PI
    else:
        try:
            demandes = {float(x) for x in args.pi.split(",")}
        except ValueError:
            refuser(f"--pi {args.pi!r} : nombres attendus, séparés par des virgules "
                    f"(points : {POINTS_PI})")
        if demandes - set(POINTS_PI):
            refuser(f"π̄ inconnus : {sorted(demandes - set(POINTS_PI))} (points : {POINTS_PI})")
        pis = tuple(p for p in POINTS_PI if p in demandes)
    if args.chocs is None:
        chocs = CHOCS
    else:
        demandes = set(args.chocs.split(","))
        if demandes - set(CHOCS):
            refuser(f"chocs inconnus : {sorted(demandes - set(CHOCS))} (chocs : {CHOCS})")
        chocs = tuple(c for c in CHOCS if c in demandes)
        # Choc demandé à un π̄ où il n'est pas exécuté (P546) : refus, jamais un retrait muet.
        hors = [c for c in chocs if c not in CHOCS_PUBLIES]
        pis_hors = [p for p in pis if p != PI_VERDICT]
        if hors and pis_hors:
            refuser(f"chocs {hors} exécutés à π̄ = {PI_VERDICT} seulement (P546), demandés aussi à "
                    f"π̄ = {pis_hors} : restreindre --pi à {PI_VERDICT} ou retirer ces chocs")
    complet = (args.branches is None and args.pi is None and args.chocs is None and not args.court)
    return Selection(pis, branches, chocs, args.court, complet)


def executer(argv) -> tuple[list[str], int]:
    """Lignes publiées (les deux dernières : SHA-256 brute et normalisée des précédentes) et code de
    sortie."""
    # Options exactes, sans abréviation : `main` lit `--strict` dans `argv` pour le code d'une
    # mesure interrompue, et la ligne « Commande » publiée nomme les options telles qu'écrites.
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--pi", help="π̄ exécutés, séparés par des virgules (0, 0.02, 0.1)")
    parser.add_argument("--branches", help="branches (noms de la maquette, séparés par « ; »)")
    parser.add_argument("--chocs", help="chocs, séparés par des virgules (G, pi*, pi^e, Gp)")
    groupe = parser.add_mutually_exclusive_group()
    groupe.add_argument("--sans-e8b", action="store_true", help="S2 seulement")
    groupe.add_argument("--e8b-seul", action="store_true", help="E-8b seulement")
    parser.add_argument("--court", action="store_true", help="essai de la chaîne, horizons fictifs")
    parser.add_argument("--strict", action="store_true",
                        help="code 1 si non tenu, 2 si non concluant ou arrêt")
    args = parser.parse_args(argv)
    sortie = [f"Commande : uv run python outils/mesures_longues.py {shlex.join(argv)}".rstrip()]
    sel = selection(args)
    if sel.court:
        sortie.append(f"mode court : t½ déclarée {T_DEMI_COURT:g} pas, sans lecture de racine ; essai "
                      "de la chaîne, aucun verdict")
    code = 0
    if not args.e8b_seul:
        statuts = executer_s2(sel, sortie)
        if PI_VERDICT in sel.pis:
            arrets = statuts.count("arrêt")
            verdict = agreger([s for s in statuts if s != "arrêt"], arrets)
            if sel.complet:
                sortie.append(f"VERDICT S2 (π̄ = 2 %) : {verdict}")
                code = 0 if verdict == "tenu" else (1 if verdict.startswith("non tenu") else 2)
            else:
                sortie.append(f"agrégation du sous-ensemble (sans verdict de S2) : {verdict}")
    if not args.sans_e8b:
        executer_e8b(sel.court, sortie)
    corps = "".join(ligne + "\n" for ligne in sortie)
    normalisee = empreinte_normalisee(sortie)
    sortie.append(f"SHA-256 de la sortie (lignes précédentes) : "
                  f"{hashlib.sha256(corps.encode('utf-8')).hexdigest()}")
    sortie.append(f"SHA-256 normalisée (mêmes lignes, enveloppes et Δ_min à 2 chiffres significatifs ; "
                  f"t½/κ, κ_b, κ_c, t½ et P des racines lues à 3 ; règle R271 étendue, #277) : {normalisee}")
    return sortie, (code if args.strict else 0)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    debut = time.perf_counter()
    rs = _rs()
    socle, lin, _ = rs.modules()
    from nations.moteur.diagnostics import ArretMoteur
    from nations.noyau.diagnostics import ArretNoyau
    from nations.scenarios.initial import EchelleNonRepresentable, NormalisationHorsDomaine
    from nations.scenarios.stationnaire import EtatStationnaireInexistant
    try:
        lignes, code = executer(argv)
    except (lin.LinearisationRefusee, socle.script().HorsDomaine, socle.script().ReferenceNonPubliee,
            EtatStationnaireInexistant, NormalisationHorsDomaine, EchelleNonRepresentable,
            ArretNoyau, ArretMoteur, MesureRefusee, rs.MesureRefusee) as exc:
        print(f"Verdict : non concluant (mesure interrompue : {type(exc).__name__} : {exc})")
        return 2 if "--strict" in argv else 0
    except Exception as exc:  # noqa: BLE001 — une exception non typée sort en code 2, jamais en 1, « non tenu » (#331)
        traceback.print_exc()
        print(f"Verdict : non concluant (exception non typée : {type(exc).__name__} : {exc})")
        return 2
    for ligne in lignes:
        print(ligne)
    print(f"(durée : {time.perf_counter() - debut:.1f} s, hors de la sortie hachée)", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())

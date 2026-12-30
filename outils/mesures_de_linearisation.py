"""Mesures de linéarisation des clauses de I1 sans verdict (#267) : gain statique de la demande au taux
réel (lignes 19 (i), 21 et 8-4), période de la boucle combinée à prix figé (ligne 4), ρ_b (ligne 8-5,
clause II.7 de l'ADR 0008) ; ligne 16 bis, rang 2 bis.

**Sources, écrites avant l'essai et approuvées par le mainteneur le 19/12/2026** (PR #268) : cahier
de `macro` du rang 1c (§ 1 gain statique, § 2 période à prix figé, lecture L2, § 3 critères, § 4
contenu de l'outil) ; décisions du questionnaire de séance (domaine du verdict de G₀ : 9 points,
φ = 1, ζ ∈ {4 ; 8 ; 16} × π̄ ∈ {0 ; 2 ; 10 %} ; seuil de signe 100 × l'erreur de Richardson ; φ = 0
publié sans verdict ; seuils d'attribution 0,5, 0,25 et 0,1, « aucun cycle » classé « non tenu ») ;
décision sur ρ_b après l'instruction Fable (option C, tout le bloc 8 ; B et A publiées sans verdict,
D facultative ; contre-épreuve à deux passes ; seuils de l'avis). La construction par enveloppe du
§ 3 de `macro` est écartée. L'outil importe `outils/linearisation.py`, `outils/etat_stationnaire.py`
et `outils/ratio_de_sacrifice.py` (construction des branches du socle complet) sans les modifier ni
en recopier une forme ; le moteur est inchangé (aucun fichier de `src/`).

**1. Gain statique** (`gain_statique`) : G₀(π̄, ζ, φ) = −∂θ_G/∂r̂* à norme ϱ̄_L et i^ref tenus
(`macro`, § 1.1 : C et I ne lisent pas G dans le résolveur, G = p v − C − I), en point de production
potentielle (au prix du pas, dénominateur p·y_pot) par point de r̂*, fréquence nulle ; table T1,
ν_G = 1,15, n_a = 12, r̄ = 1 %, ϱ̄_L à sa valeur de l'état résolu au point, i^ref lu sur le paramètre
r̄ (lecture A). Différence centrée de pas `PAS_G0` autour de r̂* = r̄, erreur de Richardson
|D(h) − D(h/2)| × 4/3 (règle de `sensibilite_fermeture`) ; états par `etat_stationnaire(…,
controler=True)` : un refus (`HorsDomaine`) est rendu, jamais contourné. Publiés avec G₀ : G₀ par
point de i_CB, G₀/(1 + π̄) ; hausse finie d'un point, −100 (θ_G(r̄ + 0,01) − θ_G(r̄)), en point de
p·y_pot ; décomposition du § 1.2, dθ_G/dr̄ = ∂θ_G/∂r̂* + ∂θ_G/∂ϱ̄_L + ∂θ_G/∂r̄|_(r̂*, ϱ̄_L) (r̄ n'entre
que par i^ref), chaque partielle avec son erreur de Richardson ; contrôle : |somme − dθ_G/dr̄| ≤
10 × (somme des erreurs des trois partielles et de dθ_G/dr̄), dθ_G/dr̄ lu sur
`sensibilite_fermeture` ; contrôle de concordance : à π̄ = 2 %, ∂θ_G/∂r̂* égal au bit à
`_derivee_norme_tenue` du script, bloquant. Grille : 9 points jugés sous φ = 1, 9 publiés sans
verdict sous φ = 0. Verdict (`verdict_g0`, puis `verdict_g0_complet`) : un refus en un point jugé,
non déterminant (condition d'arrêt) ; sinon une concordance au script en défaut, non déterminant ;
sinon un point de signe positif établi (G₀ > 0, |G₀| > 100 × l'erreur), non tenu ; sinon un signe
non établi, non déterminant ; sinon une décomposition en défaut sur un point sans refus, non
déterminant ; sinon tenu (ordre déclaré par l'outil ; constats m1 et m2 de l'audit du rang 2 bis).

**2. Période à prix figé** (`lire_prix_fige`), lecture L2 : socle complet dont le seul bloc 4 est
remplacé par son bloc d'essai sur le sentier (`tests/invariants/socle_partiel.py`, chargé par son
chemin), sous l'option `prix_exogene_marge_identite` (précision P-4a de `macro`, approuvée par le
mainteneur le 19/12/2026) : p_t et P_t sur le sentier ; UC_t, W_t et μ̃_t = ln(p_t/UC_t) endogènes
(identité de P54). Carte de l'outil de S1 (`carte_du_moteur`) sur les coordonnées de
`coordonnees_du_socle(12)` moins les 13 niveaux du registre (figés), μ̃ compris ;
lignes structurelles de S1 sorties et contrôlées (π* en fait partie) ; r̂* et π^e exclus, après
contrôle que leurs lignes sont nulles hors d'elles-mêmes sur les coordonnées gardées (≤
`SEUIL_HORS_DIAGONALE`, structure triangulaire par blocs) ; deux régimes de l'emploi
(`linearisation_par_regime`, coude de rang un contrôlé). Racine déclarée : E^CB (1/Γ̄, vecteur
propre à gauche), seule. Contrôle connu : en régime de baisse, 1 − λ_N/n_a (`par_pas` du moteur)
présente à `SEUIL_LAMBDA_N`. Contrôle de composition (P-4a) : 1 − λ_w/n_a présente à `SEUIL_LAMBDA_W`
dans les deux régimes, et |J[hors {W, IN, μ̃}, {W, IN, μ̃}]| ≤ `SEUIL_FUITE_DU_BLOC` ; un échec au pas
de l'outil est un refus (« non déterminant (refus d'un contrôle) »). Continuum : une valeur propre
restante à `SEUIL_CONTINUUM` de 1 est une condition d'arrêt, publiée avec le support de ses vecteurs
propres. Facteurs de participation p_ik = l_ik r_ik (l_kᵀ r_k = 1 ; Pérez-Arriaga, Verghese et
Schweppe, 1982), part « production » P_k sur {v_e, IN_vol, IN} ; paire attribuée : paire complexe de
plus grande part, si P_k ≥ `PART_ATTRIBUEE` et si elle dépasse la seconde paire d'au moins
`MARGE_D_ATTRIBUTION` ; aucune paire de part ≥ `PART_MINIMALE` : « aucun cycle des stocks à prix
figé ». Publiés : période 2π/|arg λ| en tours, module, demi-vie, rayon de la composition (sans
verdict). Verdict (`verdict_periode`) à π̄ = 2 %, les deux régimes, aux pas `PAS_DE_LA_PERIODE`,
contrôles au pas de l'outil seulement : bande [36 ; 96] tours, |λ| < 1. Sans verdict : π̄ = 0 et
10 %, λ_v, λ_IN et λ_N × 0,5 et × 2 (activité contrôlée) ; une branche refusée par le contrôle
1 − λ_N/n_a est « non publié », avec à côté l'écart mesuré sans refus aux trois pas
(`diagnostic_lambda_N`, précision P-4b). Premier essai, avant P-4a (μ̃ figé) : « arrêt (continuum :
valeur propre à 1e−8 de 1) », vecteur à droite (W, IN), consigné tel quel.

**C1** (contrôle, non un verdict ; cahier de `macro`, § 3 ; constat M1 de l'audit) : sécante des
arrivées de #88 (θ_G × 0,99 et × 1,01, ζ = 8, φ = 1) contre celle de la forme fermée, même signe et
écart relatif ≤ 1e−3 ; déclaré dans la sortie (`DECLARATION_C1`), exécuté au rang 3 sur les arrivées
de #88, non par cet outil.

**3. ρ_b** (`rho_b`), lecture (b) de la clause II.7 : J_S = J_c + u_S wᵀ sur la jacobienne réduite
de S1 (`lecture_du_socle`, contrôles de P428 compris), u = −J_c[:, R_12]/(R_0/R_12) (effet d'un
glissement sur l'état suivant, seul R_12 étant lu par le seul glissement), w = ∇π_t − ∇π_{t−1}
(π_t = P_t/R_11 − 1, P_t lu sur la ligne de R_0 ; π_{t−1} = R_0/R_12 − 1), u_S restreint aux lignes
des équations de l'option S (`LIGNES_DES_EQUATIONS`) : C (BC1, BC2 et BC3, ρ_b), B (BC1 et BC2) et A
(BC1), publiées sans verdict, D (BC3) en complément. Contrôles (seuils de l'avis) : support de u dans
les lignes déclarées (`SEUIL_SUPPORT`) ; u[r̂*] et u[π^e] contre leur forme analytique
(`SEUIL_ANALYTIQUE`) ; u et w identiques entre régimes (`SEUIL_ENTRE_REGIMES`) ; |w·v_nom| et
|g_{E^CB}·u_S| (`SEUIL_RACINES`) ; colonne R_12 de J_C nulle (`SEUIL_SUPPORT`). Contre-épreuve de C
(`contre_epreuve_de_c` ; C seule en a une propre, B, A et D partageant u et w) : carte non linéaire
à deux passes (`carte_a_deux_passes`, R_12 := R_0 R_11/P_t(x)), linéarisée par l'outil de S1, spectre
complet comparé à celui de J_C à `SEUIL_PAS` au pas de l'outil, marge publiée ; publiés sans seuil
(avis de `monnaie` du 19/12/2026) : pire racine appariée et son conditionnement κ (`conditionnement`),
écarts de ρ et de λ*, et la même comparaison au pas `PAS_CONTRE_EPREUVE_PUBLIE`. Publication : « rayon
hors des racines déclarées (nominale, E^CB), lu comme ρ_c de S1 », avec sa nature, sa demi-vie et sa
période, aux trois π̄ et dans les deux régimes, ρ_c à côté ; un contrôle en défaut : « non publié ».

**Pied** : commande, durées, puis deux empreintes SHA-256 (P569) : brute, sur les lignes précédentes
(UTF-8, fin de ligne « \\n ») ; normalisée (règle R277-3, #277), sur les mêmes lignes, par
`mesures_longues.empreinte_normalisee` et `normaliser` = `residus` ∘ `normaliser_duree` ∘
`mesures_longues.normaliser_lapack` : règle R271 étendue (sans effet sur cette sortie), chaque durée
« <nombre> s » des lignes « Durée » remplacée par « <durée> s » (règle de P531), puis les seuls
résidus lus sur LAPACK remplacés par « <résidu> » (`residus`) ; les lectures (valeurs propres,
périodes, modules, t½, ρ), les seuils, les mots de verdict et la distance de hausse |λ − (1 − λ_N/n_a)|
(fait du modèle) restent bruts.

**Commande** : `uv run python outils/mesures_de_linearisation.py [--strict]`. Codes de sortie sous
`--strict` (`code_de_sortie`) : 0 si les clauses jugées sont tenues et ρ_b publié, 1 si une clause est
non tenue (sans arrêt ni non déterminant), 2 sinon (non déterminant, arrêt, ρ_b non publié, refus
typé) ; sans `--strict`, 0 ; une exception non typée : 2, avec ou sans `--strict` (constat m4).
Hors des batteries (P517).

Fragilité déclarée : l'outil dépend de noms de modules de test chargés par leur chemin (précédent :
`outils/ratio_de_sacrifice.py`).
"""

from __future__ import annotations

import argparse
import cmath
import dataclasses
import hashlib
import importlib.util
import math
import re
import shlex
import sys
import time
import traceback
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
OUTILS = RACINE / "outils"

# --- 1. Gain statique -----------------------------------------------------------------------------
PAS_G0 = 1e-4  # pas de la différence centrée en r̂*, ϱ̄_L et r̄ (règle de `sensibilite_fermeture`)
FACTEUR_RICHARDSON = 4.0 / 3.0
MULTIPLE_DE_SIGNE = 100.0  # signe établi si |G₀| > 100 × l'erreur (décision du mainteneur, 19/12/2026)
MULTIPLE_DE_SOMME = 10.0  # contrôle de la décomposition : 10 × la somme des erreurs (`macro`, § 4)
HAUSSE_FINIE = 0.01  # un point de r̂*
ZETAS_G0 = (4.0, 8.0, 16.0)
POINTS_PI = (0.0, 0.02, 0.10)
PHI_JUGE = 1.0
PHI_PUBLIE = 0.0  # configuration C62 du pays joué, sans verdict (P563)
PI_CONCORDANCE = 0.02  # π̄ de `_derivee_norme_tenue`

# --- 2. Période à prix figé -------------------------------------------------------------------------
PI_VERDICT = 0.02
PAS_DE_LA_PERIODE = (1e-6, 1e-5, 1e-7)  # le premier est le pas de l'outil de S1 (contrôles)
BANDE_DE_PERIODE = (36.0, 96.0)  # tours, bornes comprises (3 à 8 ans)
PART_ATTRIBUEE = 0.5
PART_MINIMALE = 0.25
MARGE_D_ATTRIBUTION = 0.1
COORDONNEES_PRODUCTION = ("v_e", "IN_vol", "IN")
EXCLUES_TRIANGULAIRES = ("r_hat_etoile", "pi_e")  # π* sort comme ligne structurelle de S1
SEUIL_LAMBDA_N = 1e-8
# Contrôle de composition de P-4a (décision du mainteneur du 19/12/2026) : 1 − λ_w/n_a présente dans les
# deux régimes, et colonnes du bloc {W, IN, μ̃} nulles hors du bloc.
BLOC_DU_SALAIRE = ("W", "IN", "mu_tilde")
SEUIL_LAMBDA_W = 1e-8
SEUIL_FUITE_DU_BLOC = 1e-9
SEUIL_CONTINUUM = 1e-8
SEUIL_VECTEUR_AFFICHE = 1e-6  # support publié des vecteurs propres d'un continuum (norme infinie 1)
BRANCHES_DE_LA_PERIODE = (("lambda_v", 0.5), ("lambda_v", 2.0), ("lambda_IN", 0.5), ("lambda_IN", 2.0),
                          ("lambda_N", 0.5), ("lambda_N", 2.0))

# --- 3. ρ_b ---------------------------------------------------------------------------------------
LIGNES_DES_EQUATIONS = {
    "BC1": ("i_D", "i_L", "M_G", "L_CB", "B_Bk"),  # i_CB du pas : taux des banques, flux d'intérêts
    "BC2": ("r_hat_etoile",),
    "BC3": ("pi_e",),
}
OPTIONS_RHO_B = (("C", ("BC1", "BC2", "BC3"), "ρ_b, tout le bloc 8 (décision du 19/12/2026)"),
                 ("B", ("BC1", "BC2"), "BC1 et BC2, sans verdict"),
                 ("A", ("BC1",), "BC1 seule, sans verdict"),
                 ("D", ("BC3",), "BC3 seule, complément sans verdict"))
OPTION_RHO_B = "C"
SEUIL_SUPPORT = 1e-9
SEUIL_ANALYTIQUE = 1e-8
SEUIL_ENTRE_REGIMES = 1e-8
SEUIL_RACINES = 1e-8
# Contrôle C1 (cahier de `macro`, § 3 ; constat M1 de l'audit du rang 2 bis) : déclaré, non exécuté ici.
DECLARATION_C1 = ("sécante des arrivées de #88, −Δθ_G/Δr̂*_H du moteur (θ_G × 0,99 et × 1,01, ζ = 8, φ = 1) contre "
                  "la sécante de la forme fermée sur les mêmes θ_G : même signe et écart relatif ≤ 1e−3, sinon "
                  "arrêt ; exécuté au rang 3 sur les arrivées de #88, non par cet outil")
PAS_CONTRE_EPREUVE_PUBLIE = 1e-5  # même comparaison, publiée sans seuil (avis de `monnaie`, 19/12/2026)
LIBELLE_RHO = "rayon hors des racines déclarées (nominale, E^CB), lu comme ρ_c de S1"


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


def rs():
    """`outils/ratio_de_sacrifice.py` (construction des branches du socle complet)."""
    return _charger("ratio_de_sacrifice", OUTILS / "ratio_de_sacrifice.py")


def ml():
    """`outils/mesures_longues.py` (`normaliser_lapack`, `empreinte_normalisee` ; R277-1)."""
    return _charger("mesures_longues", OUTILS / "mesures_longues.py")


def modules():
    """(socle partiel, outil de linéarisation, module de S1, script de l'état stationnaire)."""
    socle, lin, s1 = rs().modules()
    return socle, lin, s1, socle.script()


# --------------------------------------------------------------------------
# 1. Gain statique de la demande au taux réel
# --------------------------------------------------------------------------


def derivee_richardson(f, h: float = PAS_G0) -> tuple[float, float]:
    """(D(h), erreur) : D(h) = (f(h) − f(−h))/(2h), erreur |D(h) − D(h/2)| × 4/3 ; f(δ) : grandeur au
    point décalé de δ."""
    d_h = (f(h) - f(-h)) / (2.0 * h)
    d_h2 = (f(h / 2.0) - f(-h / 2.0)) / h
    return d_h, abs(d_h - d_h2) * FACTEUR_RICHARDSON


@dataclass(frozen=True)
class GainStatique:
    """G₀ en un point (π̄, ζ, φ) et sa décomposition (`macro`, § 1.1 et § 1.2) ; `refus` : texte du
    `HorsDomaine` du résolveur, les grandeurs étant alors NaN."""

    pi: float
    zeta: float
    phi: float
    g0: float
    erreur: float
    d_r_hat: float  # ∂θ_G/∂r̂*, norme et i^ref tenus
    d_rho: tuple[float, float]  # ∂θ_G/∂ϱ̄_L, r̂* et i^ref tenus ; erreur
    d_rbar: tuple[float, float]  # ∂θ_G/∂r̄ à r̂* et ϱ̄_L tenus (canal de i^ref) ; erreur
    d_total: tuple[float, float]  # dθ_G/dr̄ de `sensibilite_fermeture` ; erreur
    hausse_finie: float  # −100 (θ_G(r̄ + 0,01) − θ_G(r̄)), point de p·y_pot
    refus: str | None = None

    @property
    def g0_par_i_cb(self) -> float:
        """G₀ par point de i_CB, i_CB = (1 + r̂*)(1 + π̄) − 1."""
        return self.g0 / (1.0 + self.pi)

    @property
    def ecart_de_somme(self) -> float:
        return abs(self.d_r_hat + self.d_rho[0] + self.d_rbar[0] - self.d_total[0])

    @property
    def tolerance_de_somme(self) -> float:
        return MULTIPLE_DE_SOMME * (self.erreur + self.d_rho[1] + self.d_rbar[1] + self.d_total[1])

    @property
    def somme_tenue(self) -> bool:
        return self.refus is None and self.ecart_de_somme <= self.tolerance_de_somme


def parametres_du_point(pi: float, zeta: float, phi: float):
    """Paramètres du script au point : table T1 (défauts du script), ν_G = 1,15, π* = π̄."""
    es = modules()[3]
    return replace(es.Parametres(), pi_cible=pi, nu_G=es.NU_G_RETENU, zeta=zeta, phi=phi)


def gain_statique(pi: float, zeta: float, phi: float, h: float = PAS_G0) -> GainStatique:
    """G₀ et sa décomposition au point ; un `HorsDomaine` du résolveur est rendu dans `refus`."""
    es = modules()[3]
    par = parametres_du_point(pi, zeta, phi)
    r_bar = par.rbar
    try:
        normes = es.normes_de(es.etat_stationnaire(par))

        def theta(p=par, r=r_bar, d_norme=0.0):  # ϱ̄_L et ϱ̄_D vont ensemble : r̂* les déplace d'autant
            return es.etat_stationnaire(p, r_neutre=r, controler=True,
                                        **{nom: x + d_norme for nom, x in normes.items()})["theta_G"]

        d_r, e_r = derivee_richardson(lambda d: theta(r=r_bar + d), h)
        d_rho = derivee_richardson(lambda d: theta(d_norme=d), h)
        d_rbar = derivee_richardson(lambda d: theta(p=replace(par, rbar=r_bar + d)), h)
        ferme = es.sensibilite_fermeture(par, h)
        hausse = -100.0 * (theta(r=r_bar + HAUSSE_FINIE) - theta())
    except es.HorsDomaine as refus:
        nan = (math.nan, math.nan)
        return GainStatique(pi, zeta, phi, math.nan, math.nan, math.nan, nan, nan, nan, math.nan,
                            f"{type(refus).__name__} : {refus}")
    return GainStatique(pi, zeta, phi, -d_r, e_r, d_r, d_rho, d_rbar,
                        (ferme["dtheta_G_dr"], ferme["erreur"]), hausse)


def signe_etabli(g: GainStatique) -> str:
    """« négatif » ou « positif » si |G₀| > 100 × l'erreur, sinon « non établi » ; « refus »."""
    if g.refus is not None:
        return "refus"
    if not abs(g.g0) > MULTIPLE_DE_SIGNE * g.erreur:
        return "non établi"
    return "négatif" if g.g0 < 0.0 else "positif"


def verdict_g0(points) -> str:
    """Verdict des lignes 19 (i), 21 et 8-4 sur les points jugés (§ 3) : refus → non déterminant
    (condition d'arrêt) ; un signe positif établi → non tenu ; un signe non établi → non déterminant ;
    sinon tenu."""
    signes = [signe_etabli(g) for g in points]
    if not signes:
        raise ValueError("aucun point jugé")
    if "refus" in signes:
        return "non déterminant (refus du résolveur, condition d'arrêt)"
    if "positif" in signes:
        return "non tenu"
    if "non établi" in signes:
        return "non déterminant (signe non établi)"
    return "tenu"


def verdict_g0_complet(juges, concordances) -> str:
    """Verdict de `verdict_g0` sous les contrôles (constats m1 et m2 de l'audit du rang 2 bis) : un refus
    du résolveur garde son libellé de condition d'arrêt ; sinon une concordance au script en défaut
    (points jugés, π̄ = 2 %) rend « non déterminant » ; sinon un contrôle de la décomposition en défaut
    sur un point sans refus rend « non déterminant » au lieu de « tenu » seulement (il ne masque ni un
    « non tenu » ni un autre « non déterminant »)."""
    verdict = verdict_g0(juges)
    if verdict.startswith("non déterminant (refus"):
        return verdict
    if not concordances or not all(concordances):
        return "non déterminant (concordance au bit avec `_derivee_norme_tenue` en défaut)"
    if verdict == "tenu" and not all(g.somme_tenue for g in juges if g.refus is None):
        return "non déterminant (contrôle de la décomposition en défaut)"
    return verdict


def concordance_au_script(g: GainStatique) -> bool:
    """∂θ_G/∂r̂* égal au bit à `_derivee_norme_tenue` du script (π̄ = 2 %, ν_G retenu, même ζ, φ)."""
    es = modules()[3]
    calc = es.Calculs(es.Parametres())
    return float(es._derivee_norme_tenue(calc, g.phi, g.zeta, PAS_G0)).hex() == float(g.d_r_hat).hex()


# --------------------------------------------------------------------------
# 2. Période de la boucle combinée à prix figé
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class BranchePrixFige:
    pi: float
    valeurs: tuple  # (nom, valeur absolue) variés
    ordonnanceur: object
    etat: object


def construire_prix_fige(pi: float, valeurs: dict | None = None) -> BranchePrixFige:
    """Socle complet dont le bloc 4 est le bloc d'essai sur le sentier (lecture L2), à π̄ = `pi`, sous
    l'option `prix_exogene_marge_identite` du socle partiel (précision P-4a, décision du mainteneur du
    19/12/2026) : p_t et P_t sur le sentier, μ̃_t = ln(p_t/UC_t) avec UC_t du bloc 2 réel ; `valeurs` : vitesses des tables (nom → valeur absolue), variées par `varier`, activité contrôlée.
    Un paramètre résolu par le script ou porté par une table alignée sur le sentier est refusé
    (`ValueError`) : il changerait le sentier, hors des branches de la période."""
    from nations.assemblage import socle as assemblage
    from nations.moteur import ordonnanceur as ordo
    from nations.moteur.parametres import varier
    from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
    from nations.moteur.phases import PHASES

    socle, lin, s1, _ = modules()
    valeurs = dict(valeurs or {})
    aux_tables: dict[str, dict[str, float]] = {}
    for nom, v in valeurs.items():
        radical = s1.table_du_parametre(nom)
        if nom in s1.RESOLUS_PAR_LE_SCRIPT or radical in socle.PARAMETRES_DES_TABLES_DU_SENTIER:
            raise ValueError(f"{nom} : paramètre du sentier, hors des branches de la période")
        aux_tables.setdefault(radical, {})[nom] = v
    sentier = socle.sentier(pi)
    parametres = dataclasses.replace(
        PARAMETRES_DE_REFERENCE,
        **{radical: varier(getattr(PARAMETRES_DE_REFERENCE, radical), **vals)
           for radical, vals in sorted(aux_tables.items())})
    reels = tuple(b for b in assemblage.blocs_du_socle_complet() if b.declaration.radical != "prix")
    o = ordo.assembler(PHASES, socle.blocs(sentier, reels=reels, **socle.prix_exogene_marge_identite()),
                       socle.parametres_du_sentier(sentier, parametres), assemblage.ENTREES_DU_SOCLE)
    lin.controler_activite(o.parametres, {(s1.table_du_parametre(n), n): v for n, v in valeurs.items()})
    return BranchePrixFige(pi, tuple(sorted(valeurs.items())), o, socle.etat_initial(sentier))


def coordonnees_a_prix_fige(n_a: int) -> tuple[str, ...]:
    """`coordonnees_du_socle(n_a)` moins les niveaux du registre (figés par le bloc 4 d'essai : P_t sur le
    sentier) ; μ̃ y reste, endogène par l'identité de P54 (précision P-4a)."""
    lin = modules()[1]
    return tuple(n for n in lin.coordonnees_du_socle(n_a) if lin.niveau_du_registre(n) is None)


def parts_de_participation(jac: np.ndarray, noms, groupe) -> tuple[np.ndarray, np.ndarray]:
    """(valeurs propres, part de `groupe`) : p_ik = l_ik r_ik, l_k ligne k de R⁻¹ (l_kᵀ r_k = 1),
    part P_k = Σ_{i ∈ groupe} |p_ik| / Σ_i |p_ik| (invariante par S⁻¹JS)."""
    valeurs, droite = np.linalg.eig(jac)
    gauche = np.linalg.inv(droite)
    p = np.abs(gauche.T * droite)  # p[i, k] = l_ik r_ik
    masque = np.array([n in groupe for n in noms])
    return valeurs, p[masque].sum(axis=0) / p.sum(axis=0)


@dataclass(frozen=True)
class Paire:
    """Paire complexe (représentant à partie imaginaire positive) et sa part de production."""

    valeur: complex
    part: float

    @property
    def periode(self) -> float:
        return 2.0 * math.pi / abs(cmath.phase(self.valeur))

    @property
    def module(self) -> float:
        return abs(self.valeur)


def paires_complexes(valeurs, parts, seuil_imaginaire: float) -> tuple[Paire, ...]:
    """Paires complexes (|Im λ| > seuil), une par conjuguée (Im > 0), triées par part décroissante,
    puis par module décroissant et partie réelle (ordre déterministe)."""
    paires = [Paire(complex(z), float(q)) for z, q in zip(valeurs, parts) if z.imag > seuil_imaginaire]
    return tuple(sorted(paires, key=lambda p: (-p.part, -abs(p.valeur), p.valeur.real)))


@dataclass(frozen=True)
class Attribution:
    """Attribution de la paire du cycle des stocks : statut (« attribuée », « aucun cycle »,
    « ambiguë »), meilleure paire et seconde (ou None), marge de part."""

    statut: str
    paire: Paire | None
    seconde: Paire | None

    @property
    def marge(self) -> float:
        if self.paire is None:
            return math.nan
        return self.paire.part - (self.seconde.part if self.seconde is not None else 0.0)


def attribuer(paires) -> Attribution:
    """Paire attribuée si sa part ≥ 0,5 et dépasse la seconde d'au moins 0,1 ; « aucun cycle » si
    aucune paire n'a de part ≥ 0,25 ; « ambiguë » sinon."""
    paires = tuple(paires)
    meilleure = paires[0] if paires else None
    seconde = paires[1] if len(paires) > 1 else None
    if meilleure is None or meilleure.part < PART_MINIMALE:
        return Attribution("aucun cycle", meilleure, seconde)
    marge = meilleure.part - (seconde.part if seconde is not None else 0.0)
    if meilleure.part >= PART_ATTRIBUEE and marge >= MARGE_D_ATTRIBUTION:
        return Attribution("attribuée", meilleure, seconde)
    return Attribution("ambiguë", meilleure, seconde)


def cote_des_bornes(paire: Paire) -> tuple[str, bool]:
    """(position de T dans la bande [36 ; 96] : « sous », « dans », « au-dessus » ; |λ| < 1)."""
    t = paire.periode
    position = "sous" if t < BANDE_DE_PERIODE[0] else ("au-dessus" if t > BANDE_DE_PERIODE[1] else "dans")
    return position, paire.module < 1.0


def support(vecteur: np.ndarray, noms) -> str:
    """Support d'un vecteur normé à 1 en norme infinie : composantes de module > `SEUIL_VECTEUR_AFFICHE`."""
    v = np.real_if_close(vecteur / vecteur[np.argmax(np.abs(vecteur))])
    return ", ".join(f"{n} {complex(x).real:+.4f}" for n, x in zip(noms, v) if abs(x) > SEUIL_VECTEUR_AFFICHE)


@dataclass(frozen=True)
class Continuum:
    valeur: complex
    droite: str
    gauche: str


@dataclass(frozen=True)
class RegimePrixFige:
    """Lecture d'un régime : rayon de la composition hors de E^CB, valeurs propres restantes, paires,
    attribution, écart à 1 − λ_N/n_a, ligne pire des exclues, continuums ; contrôle de composition
    (P-4a) : écart à 1 − λ_w/n_a et |J[hors du bloc, bloc {W, IN, μ̃}]|."""

    rayon: float
    restantes: np.ndarray
    paires: tuple[Paire, ...]
    attribution: Attribution
    ecart_lambda_N: float
    exclusion: float
    continuums: tuple[Continuum, ...]
    ecart_lambda_w: float
    fuite_du_bloc: float


@dataclass(frozen=True)
class LecturePrixFige:
    pi: float
    pas: float
    noms: tuple[str, ...]
    residu: float
    rapport_rang_un: float
    structurelles: tuple
    lambda_N_connu: float
    regimes: dict
    lambda_w_connu: float


CONTROLE_EXCLUSION = "exclusion"  # lignes de r̂* et π^e hors d'elles-mêmes
CONTROLE_LAMBDA_N = "lambda_N"  # 1 − λ_N/n_a en régime de baisse (diagnostic de P-4b)
CONTROLE_COMPOSITION_P4A = "composition_P4a"  # 1 − λ_w/n_a et bloc {W, IN, μ̃}


class ControlePrixFige(Exception):
    """Contrôle de la composition à prix figé en défaut (exclusion de r̂* et π^e, 1 − λ_N/n_a ;
    composition de P-4a : 1 − λ_w/n_a, bloc {W, IN, μ̃}) ; `controle` : contrôle en défaut, l'une des
    constantes `CONTROLE_*` (le diagnostic de P-4b se déclenche sur `CONTROLE_LAMBDA_N`, non sur le
    texte du message ; constat r2 de #274)."""

    def __init__(self, message: str, controle: str):
        super().__init__(message)
        self.controle = controle


def lire_prix_fige(branche: BranchePrixFige, pas: float = 1e-6, controles: bool = True) -> LecturePrixFige:
    """Lecture de la composition à prix figé (§ 2.2 de `macro`) au pas relatif `pas` ; `controles` :
    refus de l'outil de S1 (point fixe, lignes, coude) et de la composition (exclusion, 1 − λ_N/n_a en
    régime de baisse, composition de P-4a : 1 − λ_w/n_a à `SEUIL_LAMBDA_W` et colonnes du bloc
    {W, IN, μ̃} nulles hors du bloc à `SEUIL_FUITE_DU_BLOC`, dans les deux régimes ; `ControlePrixFige`)
    au pas de l'outil ; aux autres pas, mesurés et rendus sans refus (`controles=False` admis aux seuls
    pas de `PAS_DE_CONTROLE`, garde de l'outil de S1)."""
    _, lin, _, _ = modules()
    from nations.moteur.conversions import par_pas

    lin._garder_les_controles(pas, controles, "lecture à prix figé")
    o, pi = branche.ordonnanceur, branche.pi
    li, structurelles, exclues, gardees = _linearisation_prix_fige(branche, pas, controles)
    noms = tuple(li.noms[i] for i in gardees)
    racine = lin.RacineDeclaree("E^CB", structurelles["B_CB"],
                                lin.gradient_de_valeur_nette(noms, li.echelle[gardees], "banque_centrale"),
                                "gauche")
    connu = 1.0 - par_pas(o.parametres.travail.lambda_N)
    connu_w = 1.0 - par_pas(o.parametres.travail.lambda_w)
    bloc = [k for k, n in enumerate(noms) if n in BLOC_DU_SALAIRE]
    hors_bloc = [k for k in range(len(noms)) if k not in bloc]
    regimes = {}
    for regime in lin.REGIMES:
        jac = li.jacobienne(regime)
        exclusion = float(np.max(np.abs(jac[np.ix_(exclues, gardees)])))
        reduite = jac[np.ix_(gardees, gardees)]
        lecture = lin.lire_rayon(reduite, (racine,))
        valeurs, parts = parts_de_participation(reduite, noms, COORDONNEES_PRODUCTION)
        paires = paires_complexes(valeurs, parts, lin.SEUIL_PARTIE_IMAGINAIRE)
        ecart_n = float(np.min(np.abs(valeurs - connu)))
        ecart_w = float(np.min(np.abs(valeurs - connu_w)))
        fuite = float(np.max(np.abs(reduite[np.ix_(hors_bloc, bloc)])))
        continuums = tuple(_continuum(reduite, z, noms) for z in lecture.restantes
                           if abs(z - 1.0) <= SEUIL_CONTINUUM)
        if controles and not exclusion <= lin.SEUIL_HORS_DIAGONALE:
            raise ControlePrixFige(f"{regime} : lignes de r̂* et π^e hors d'elles-mêmes {exclusion:.3e} > "
                                   f"{lin.SEUIL_HORS_DIAGONALE:.0e}", CONTROLE_EXCLUSION)
        if controles and regime == "baisse" and not ecart_n <= SEUIL_LAMBDA_N:
            raise ControlePrixFige(f"1 − λ_N/n_a = {connu!r} absente du régime de baisse à "
                                   f"{SEUIL_LAMBDA_N:.0e} (écart {ecart_n:.3e})", CONTROLE_LAMBDA_N)
        if controles and not (ecart_w <= SEUIL_LAMBDA_W and fuite <= SEUIL_FUITE_DU_BLOC):
            raise ControlePrixFige(f"{regime} : composition de P-4a, |λ − (1 − λ_w/n_a)| {ecart_w:.3e} (seuil "
                                   f"{SEUIL_LAMBDA_W:.0e}), |J[hors bloc, {{W, IN, μ̃}}]| {fuite:.3e} (seuil "
                                   f"{SEUIL_FUITE_DU_BLOC:.0e})", CONTROLE_COMPOSITION_P4A)
        regimes[regime] = RegimePrixFige(lecture.rayon, lecture.restantes, paires, attribuer(paires),
                                         ecart_n, exclusion, continuums, ecart_w, fuite)
    return LecturePrixFige(pi, pas, noms, li.residu, li.rapport_rang_un, li.structurelles, connu, regimes,
                           connu_w)


def _linearisation_prix_fige(branche: BranchePrixFige, pas: float, controles: bool):
    """(linéarisation par régime de l'outil de S1, lignes structurelles, indices exclus (r̂*, π^e),
    indices gardés) de la composition à prix figé."""
    from nations.assemblage import socle as assemblage
    _, lin, _, _ = modules()
    o, etat, pi = branche.ordonnanceur, branche.etat, branche.pi
    carte = lin.carte_du_moteur(etat, o, coordonnees_a_prix_fige(len(etat.registre_prix) - 1), pi,
                                assemblage.ENTREES_SANS_SCENARIO)
    structurelles = lin.lignes_structurelles_du_socle(o.parametres, pi)
    li = lin.linearisation_par_regime(carte, structurelles, pas, controles)
    exclues = [li.noms.index(n) for n in EXCLUES_TRIANGULAIRES]
    gardees = [i for i in range(len(li.noms)) if i not in exclues]
    return li, structurelles, exclues, gardees


def diagnostic_lambda_N(branche: BranchePrixFige) -> tuple[tuple[float, float], ...]:
    """Diagnostic publié à côté d'un « non publié » (précision P-4b) : (pas, |λ − (1 − λ_N/n_a)|) du
    régime de baisse aux pas `PAS_DE_LA_PERIODE`, mesuré sans refus ; un écart qui croît comme 1/h
    signe l'arrondi des différences finies."""
    from nations.moteur.conversions import par_pas

    connu = 1.0 - par_pas(branche.ordonnanceur.parametres.travail.lambda_N)
    rendus = []
    for h in PAS_DE_LA_PERIODE:
        li, _, _, gardees = _linearisation_prix_fige(branche, h, False)
        valeurs = np.linalg.eigvals(li.jacobienne("baisse")[np.ix_(gardees, gardees)])
        rendus.append((h, float(np.min(np.abs(valeurs - connu)))))
    return tuple(rendus)


def _continuum(jac: np.ndarray, z: complex, noms) -> Continuum:
    """Valeur propre la plus proche de z et support de ses vecteurs propres à droite et à gauche."""
    w, droite = np.linalg.eig(jac)
    wg, gauche = np.linalg.eig(jac.T)
    i = int(np.argmin(np.abs(w - z)))
    j = int(np.argmin(np.abs(wg - w[i])))
    return Continuum(complex(w[i]), support(droite[:, i], noms), support(gauche[:, j], noms))


def verdict_periode(lectures) -> str:
    """Verdict de la ligne 4 sur les lectures du point de verdict aux pas `PAS_DE_LA_PERIODE` (la
    première au pas de l'outil, contrôles tenus) : continuum → arrêt ; attribution (paire la plus
    proche) ou côté des bornes qui change avec le pas → non déterminant ; un régime « aucun cycle »
    ou à paire attribuée hors de la bande ou |λ| ≥ 1 → non tenu ; un régime ambigu → non
    déterminant ; sinon tenu."""
    reference = lectures[0]
    regimes = reference.regimes
    if any(r.continuums for lecture in lectures for r in lecture.regimes.values()):
        return "arrêt (continuum : valeur propre à 1e−8 de 1)"
    for lecture in lectures[1:]:
        for nom, r in regimes.items():
            autre = lecture.regimes[nom]
            if autre.attribution.statut != r.attribution.statut:
                return f"non déterminant (attribution changée au pas {lecture.pas:g}, régime {nom})"
            if r.attribution.statut == "attribuée":
                proche = min(autre.paires, key=lambda p: abs(p.valeur - r.attribution.paire.valeur))
                if proche != autre.attribution.paire:
                    return f"non déterminant (paire attribuée changée au pas {lecture.pas:g}, régime {nom})"
                if cote_des_bornes(proche) != cote_des_bornes(r.attribution.paire):
                    return f"non déterminant (côté des bornes changé au pas {lecture.pas:g}, régime {nom})"
    for nom, r in regimes.items():
        a = r.attribution
        if a.statut == "aucun cycle":
            return f"non tenu (aucun cycle des stocks à prix figé, régime {nom})"
        if a.statut == "attribuée" and cote_des_bornes(a.paire) != ("dans", True):
            return f"non tenu (paire attribuée hors de la bande ou |λ| ≥ 1, régime {nom})"
    if any(r.attribution.statut == "ambiguë" for r in regimes.values()):
        return "non déterminant (attribution ambiguë)"
    return "tenu"


# --------------------------------------------------------------------------
# 3. ρ_b, lecture (b) de la clause II.7
# --------------------------------------------------------------------------


def lignes_de_l_option(equations) -> frozenset[str]:
    return frozenset(n for eq in equations for n in LIGNES_DES_EQUATIONS[eq])


def vecteurs_u_w(li, regime: str) -> tuple[np.ndarray, np.ndarray, float]:
    """(u, w, R_0/R_12) sur la linéarisation réduite de S1 : u = −J[:, R_12]/(R_0/R_12) ;
    w = (R_0/R_12)(J[R_0, :] − e_{R_11} − e_{R_0} + e_{R_12}) (mise à l'échelle S⁻¹JS ; P_t/R_11 = R_0/R_12
    sur le sentier)."""
    lin = modules()[1]
    noms = list(li.noms)
    r0, r11, r12 = (noms.index(lin.nom_du_registre(u)) for u in (0, 11, 12))
    jac = li.jacobienne(regime)
    facteur = float(li.x0[r0] / li.x0[r12])
    u = -jac[:, r12] / facteur
    w = facteur * jac[r0, :].copy()
    w[r11] -= facteur
    w[r0] -= facteur
    w[r12] += facteur
    return u, w, facteur


def jacobienne_b(jac: np.ndarray, u: np.ndarray, w: np.ndarray, noms, lignes) -> np.ndarray:
    """J_S = J_c + u_S wᵀ, u_S : u restreint aux lignes `lignes`."""
    u_s = np.where(np.array([n in lignes for n in noms]), u, 0.0)
    return jac + np.outer(u_s, w)


def carte_a_deux_passes(etat, ordonnanceur, pi: float, entrees):
    """Carte de la contre-épreuve : première passe pour P_t(x), puis R_12 := R_0 R_11/P_t(x) et seconde
    passe, dont le glissement lu par le bloc 8 vaut P_t/R_11 − 1 = π_t ; régime de la seconde passe."""
    lin = modules()[1]
    base = lin.carte_du_moteur(etat, ordonnanceur, lin.coordonnees_du_socle(len(etat.registre_prix) - 1),
                               pi, entrees)
    noms = list(base.noms)
    r0, r11, r12 = (noms.index(lin.nom_du_registre(u)) for u in (0, 11, 12))
    f_p = lin.facteur_de_tendance(lin.unite_de(lin.nom_du_registre(0)), ordonnanceur.parametres, pi)

    def avec_regime(x):
        premiere, _ = base.avec_regime(x)
        x2 = np.array(x, dtype=float)
        x2[r12] = x[r0] * x[r11] / (premiere[r0] * f_p)
        return base.avec_regime(x2)

    return lin.Carte(base.noms, base.x0, base.echelle, lambda x: avec_regime(x)[0], avec_regime)


@dataclass(frozen=True)
class OptionRhoB:
    nom: str
    libelle: str
    lectures: dict  # régime → Lecture de l'outil de S1, ou None
    racines: dict  # régime → (|w·v_nom|, |g·u_S|)
    refus: str | None


@dataclass(frozen=True)
class RhoB:
    pi: float
    rho_c: dict  # régime → Lecture de S1
    controles: tuple  # (libellé, valeur, seuil, tenu)
    options: tuple[OptionRhoB, ...]
    contre_epreuve: dict  # pas → (régime → `ComparaisonDeC`), ou texte du refus au pas publié sans seuil
    refus_contre_epreuve: str | None


def rho_b(pi: float) -> RhoB:
    """ρ_b et ses options à π̄ (§ 3 du présent outil) ; S1 lue par `lecture_du_socle` (contrôles de
    P428) ; contrôles de l'avis et contre-épreuve à deux passes."""
    _, lin, _, _ = modules()
    from nations.assemblage import socle as assemblage
    from nations.moteur.conversions import par_pas

    branche = rs().construire(pi)
    lec = rs().lecture(branche)
    li = lec.linearisation
    noms = list(li.noms)
    racines = lin.racines_du_socle(li, lec.inverse_gamma)
    v_nom, g_ecb = racines[0].vecteur, racines[1].vecteur
    table = branche.ordonnanceur.parametres.banque_centrale
    i_r, i_e = noms.index("r_hat_etoile"), noms.index("pi_e")
    declarees = lignes_de_l_option(("BC1", "BC2", "BC3"))
    hors = [i for i, n in enumerate(noms) if n not in declarees]
    vecteurs = {r: vecteurs_u_w(li, r) for r in lin.REGIMES}
    controles = []
    for regime in lin.REGIMES:
        u, w, facteur = vecteurs[regime]
        att_r = par_pas(table.a_I) / facteur / li.echelle[i_r]
        att_e = par_pas(table.lambda_e) / li.echelle[i_e]
        j_c = jacobienne_b(li.jacobienne(regime), u, w, noms, declarees)
        col = float(np.max(np.abs(j_c[:, noms.index(lin.nom_du_registre(12))])))
        controles += [
            (f"{regime} : support de u hors des lignes de BC1 à BC3", float(np.max(np.abs(u[hors]))),
             SEUIL_SUPPORT),
            (f"{regime} : u[r̂*] − (a_I/n_a)/(1 + π)/s", abs(u[i_r] - att_r), SEUIL_ANALYTIQUE),
            (f"{regime} : u[π^e] − (λ_e/n_a)/s", abs(u[i_e] - att_e), SEUIL_ANALYTIQUE),
            (f"{regime} : colonne R_12 de J_C", col, SEUIL_SUPPORT),
        ]
    (u_h, w_h, _), (u_b, w_b, _) = vecteurs["hausse"], vecteurs["baisse"]
    controles += [("u entre régimes", float(np.max(np.abs(u_h - u_b))), SEUIL_ENTRE_REGIMES),
                  ("w entre régimes", float(np.max(np.abs(w_h - w_b))), SEUIL_ENTRE_REGIMES)]
    controles = tuple((libelle, v, s, bool(v <= s)) for libelle, v, s in controles)
    tenus = all(c[3] for c in controles)

    options = []
    for nom, equations, libelle in OPTIONS_RHO_B:
        lignes = lignes_de_l_option(equations)
        lectures, contacts, refus = {}, {}, None
        for regime in lin.REGIMES:
            u, w, _ = vecteurs[regime]
            u_s = np.where(np.array([n in lignes for n in noms]), u, 0.0)
            contacts[regime] = (abs(float(w @ v_nom)), abs(float(g_ecb @ u_s)))
            if not tenus:
                refus = "contrôle de u ou de w en défaut"
                continue
            if not max(contacts[regime]) <= SEUIL_RACINES:
                refus = (f"{regime} : |w·v_nom| = {contacts[regime][0]:.3e} ou |g·u_S| = "
                         f"{contacts[regime][1]:.3e} > {SEUIL_RACINES:.0e}")
                continue
            try:
                lectures[regime] = lin.lire_rayon(jacobienne_b(li.jacobienne(regime), u, w, noms, lignes),
                                                  racines)
            except lin.RacineNonAttribuable as exc:
                refus = f"{regime} : {type(exc).__name__} : {exc}"
        options.append(OptionRhoB(nom, libelle, lectures, contacts, refus))

    ecarts, refus_ce = {}, None
    try:
        ecarts[lin.PAS_RELATIF] = contre_epreuve_de_c(branche, li, lec.inverse_gamma, lin.PAS_RELATIF, True)
    except lin.LinearisationRefusee as exc:
        refus_ce = f"{type(exc).__name__} : {exc}"
    try:  # même comparaison au pas de contrôle 1e−5, publiée sans seuil (avis de `monnaie`)
        h = PAS_CONTRE_EPREUVE_PUBLIE
        li_h = lin.lecture_du_socle(branche.etat, branche.ordonnanceur, pi, assemblage.ENTREES_SANS_SCENARIO, h,
                                    controles=False).linearisation
        ecarts[h] = contre_epreuve_de_c(branche, li_h, lec.inverse_gamma, h, False)
    except lin.LinearisationRefusee as exc:
        ecarts[PAS_CONTRE_EPREUVE_PUBLIE] = f"{type(exc).__name__} : {exc}"
    return RhoB(pi, dict(lec.lectures), controles, tuple(options), ecarts, refus_ce)


@dataclass(frozen=True)
class ComparaisonDeC:
    """Contre-épreuve de C dans un régime : écart des spectres (critère, au pas de l'outil), pire racine
    appariée de J_C et son conditionnement κ, écarts de ρ et de λ* (sans seuil)."""

    ecart: float
    pire: complex
    kappa: float
    ecart_rho: float
    ecart_racine: float


def contre_epreuve_de_c(branche, li, inverse_gamma: float, pas: float, controles: bool) -> dict:
    """Contre-épreuve de l'option C seule (B, A et D partagent u et w et n'en ont pas de propre) : J_C
    construite sur `li` contre la linéarisation, au même pas, de la carte à deux passes ; régime →
    `ComparaisonDeC`."""
    from nations.assemblage import socle as assemblage
    _, lin, _, _ = modules()
    noms = list(li.noms)
    deux = lin.linearisation_par_regime(
        carte_a_deux_passes(branche.etat, branche.ordonnanceur, branche.pi, assemblage.ENTREES_SANS_SCENARIO),
        lin.lignes_structurelles_du_socle(branche.ordonnanceur.parametres, branche.pi), pas, controles)
    if list(deux.noms) != noms:
        raise lin.LinearisationRefusee("coordonnées réduites de la contre-épreuve différentes de S1")
    declarees = lignes_de_l_option(("BC1", "BC2", "BC3"))
    rendus = {}
    for regime in lin.REGIMES:
        u, w, _ = vecteurs_u_w(li, regime)
        j_c = jacobienne_b(li.jacobienne(regime), u, w, noms, declarees)
        j_2 = deux.jacobienne(regime)
        paires = lin.appariement_de_spectres(np.linalg.eigvals(j_c), np.linalg.eigvals(j_2))
        if paires is None:
            raise lin.LinearisationRefusee(f"{regime} : spectres de J_C et des deux passes de tailles différentes")
        ecart, pire, _ = max(paires, key=lambda p: (p[0], -abs(p[1]), p[1].real, p[1].imag))
        _, kappa = lin.conditionnement(j_c, pire)
        premiere = lin.lire_rayon(j_c, lin.racines_du_socle(li, inverse_gamma))
        seconde = lin.lire_rayon(j_2, lin.racines_du_socle(deux, inverse_gamma))
        rendus[regime] = ComparaisonDeC(ecart, pire, kappa, abs(premiere.rayon - seconde.rayon),
                                        abs(premiere.racine - seconde.racine))
    return rendus


def rho_b_publie(r: RhoB) -> tuple[bool, str]:
    """(publié, motif) : ρ_b (option C) publié si les contrôles, l'option C et la contre-épreuve
    (spectres à `SEUIL_PAS` dans les deux régimes) sont tenus, sans continuum."""
    lin = modules()[1]
    if not all(c[3] for c in r.controles):
        return False, "contrôle de u ou de w en défaut"
    c = next(o for o in r.options if o.nom == OPTION_RHO_B)
    if c.refus is not None:
        return False, c.refus
    if r.refus_contre_epreuve is not None:
        return False, "contre-épreuve refusée : " + r.refus_contre_epreuve
    if not all(c.ecart <= lin.SEUIL_PAS for c in r.contre_epreuve[lin.PAS_RELATIF].values()):
        return False, "contre-épreuve : spectres à plus de SEUIL_PAS"
    if any(abs(z - 1.0) <= SEUIL_CONTINUUM for lec in c.lectures.values() for z in lec.restantes):
        return False, "continuum (valeur propre restante à 1e−8 de 1)"
    return True, "contrôles et contre-épreuve tenus"


# --------------------------------------------------------------------------
# Sortie
# --------------------------------------------------------------------------


RE_DUREE = re.compile(r"[0-9]+\.[0-9]+ s\b")


def normaliser_duree(ligne: str) -> str:
    """Règle de P531 : dans une ligne « Durée », chaque « <nombre> s » devient « <durée> s » ; toute
    autre ligne est inchangée."""
    return RE_DUREE.sub("<durée> s", ligne) if ligne.startswith("Durée") else ligne


# Règle R277-3 (#277, visée le 21/12/2026, P619) : résidus lus sur LAPACK, remplacés par un jeton, le
# seul nombre qui suit chaque libellé (« nan », « inf » et « infinie » ne sont pas des nombres et restent
# intacts).
JETON_RESIDU = "<résidu>"
NOMBRE = r"[-+]?[0-9.]+(?:e[-+][0-9]+)?"  # celui de `mesures_longues` (R277-4 ; contrôlé par un test)
RE_RESIDU_W = re.compile(r"(\|λ − \(1 − λ_w/n_a\)\| )" + NOMBRE)  # (a) deux régimes ; (c) P-4a
RE_RESIDU_N = re.compile(r"(\|λ − \(1 − λ_N/n_a\)\| )" + NOMBRE)  # (a) régime de baisse seul
RE_RESIDU_DIAGNOSTIC = re.compile(r"(pas " + NOMBRE + " : )" + NOMBRE)  # (b) le pas h reste intact
RE_RESIDU_ECART = re.compile(r"(\(écart )" + NOMBRE + r"(\))")  # (c)
RE_RESIDU_CONTRE_EPREUVE = re.compile(r"(écart des spectres |marge ×|écarts de ρ | et de λ\* )" + NOMBRE)  # (d)


def residus(ligne: str) -> str:
    """Règle R277-3 : remplace par « <résidu> » le nombre qui suit (a) « |λ − (1 − λ_w/n_a)| » dans une
    ligne d'un régime (« hausse : », « baisse : »), et « |λ − (1 − λ_N/n_a)| » dans une ligne du seul
    régime de baisse (la distance de hausse, fait du modèle, reste brute) ; (b) chaque « pas <h> : »
    d'une ligne « diagnostic (P-4b » ; (c) « (écart » et « |λ − (1 − λ_w/n_a)| » d'une ligne qui
    contient `ControlePrixFige` ; (d) « écart des spectres », « marge × », « écarts de ρ » et « et de
    λ* » d'une ligne « contre-épreuve de C ». Toute autre ligne est inchangée."""
    def jeton(m):
        return m.group(1) + JETON_RESIDU + "".join(m.groups()[1:])
    if ligne.startswith(("      hausse : ", "      baisse : ")):
        ligne = RE_RESIDU_W.sub(jeton, ligne)
        return RE_RESIDU_N.sub(jeton, ligne) if ligne.startswith("      baisse : ") else ligne
    if ligne.startswith("    diagnostic (P-4b"):
        return RE_RESIDU_DIAGNOSTIC.sub(jeton, ligne)
    if "ControlePrixFige" in ligne:
        return RE_RESIDU_W.sub(jeton, RE_RESIDU_ECART.sub(jeton, ligne))
    if ligne.startswith("    contre-épreuve de C"):
        return RE_RESIDU_CONTRE_EPREUVE.sub(jeton, ligne)
    return ligne


def normaliser(ligne: str) -> str:
    """Ligne de l'empreinte normalisée (règle R277-3, #277) : `residus` ∘ `normaliser_duree` ∘
    `normaliser_lapack` de `mesures_longues` (règle R271 étendue, importée sans recopie)."""
    return residus(normaliser_duree(ml().normaliser_lapack(ligne)))


def empreintes(lignes) -> tuple[str, str]:
    """(SHA-256 brute, SHA-256 normalisée par `normaliser`) des lignes (UTF-8, fin de ligne « \\n ») ;
    la normalisée par `mesures_longues.empreinte_normalisee` (R277-1)."""
    brut = "".join(ligne + "\n" for ligne in lignes)
    return hashlib.sha256(brut.encode("utf-8")).hexdigest(), ml().empreinte_normalisee(lignes, normaliser)


def _z(z: complex) -> str:
    return f"{z.real:.8f}" if abs(z.imag) <= 1e-12 else f"{z.real:.8f} ± {abs(z.imag):.8f}i"


def _t(x) -> str:
    return "—" if x is None else f"{x:.2f}"


def code_de_sortie(verdicts, rho_b_ok: bool) -> int:
    """0 si toutes les clauses jugées sont tenues et ρ_b publié ; 1 si une clause est non tenue et
    aucune n'est non déterminante ou arrêtée ; 2 sinon."""
    if any(not v.startswith(("tenu", "non tenu")) for v in verdicts) or not rho_b_ok:
        return 2
    return 1 if any(v.startswith("non tenu") for v in verdicts) else 0


def lignes_g0(sortie: list[str]) -> str:
    sortie.append("=== 1. Gain statique G₀ = −∂θ_G/∂r̂* (lignes 19 (i), 21, 8-4), norme ϱ̄_L et i^ref tenus ; "
                  "point de p·y_pot par point de r̂*, fréquence nulle ; T1, ν_G = 1,15, n_a = 12, r̄ = 1 % ; "
                  f"h = {PAS_G0:g}, erreur de Richardson ; signe établi si |G₀| > {MULTIPLE_DE_SIGNE:g} × l'erreur")
    juges, concordances = [], []
    for phi in (PHI_JUGE, PHI_PUBLIE):
        sortie.append(f"-- φ = {phi:g} ({'jugé' if phi == PHI_JUGE else 'publié sans verdict, P563'})")
        for zeta in ZETAS_G0:
            for pi in POINTS_PI:
                g = gain_statique(pi, zeta, phi)
                if phi == PHI_JUGE:
                    juges.append(g)
                tete = f"  ζ = {zeta:g}, π̄ = {pi:g} : "
                if g.refus is not None:
                    sortie.append(tete + f"refus ({g.refus})")
                    continue
                sortie.append(
                    tete + f"G₀ = {g.g0:+.9f} (erreur {g.erreur:.3e}, signe {signe_etabli(g)}) ; par point de "
                    f"i_CB {g.g0_par_i_cb:+.9f} ; hausse finie d'un point {g.hausse_finie:+.9f} point")
                sortie.append(
                    f"    ∂θ_G/∂r̂* {g.d_r_hat:+.9f} ; ∂θ_G/∂ϱ̄_L {g.d_rho[0]:+.9f} ({g.d_rho[1]:.2e}) ; "
                    f"∂θ_G/∂r̄|(r̂*, ϱ̄_L) {g.d_rbar[0]:+.9f} ({g.d_rbar[1]:.2e}) ; dθ_G/dr̄ {g.d_total[0]:+.9f} "
                    f"({g.d_total[1]:.2e}) ; |somme − dθ_G/dr̄| {g.ecart_de_somme:.2e} ≤ {g.tolerance_de_somme:.2e} : "
                    f"{'tenu' if g.somme_tenue else 'NON TENU'}")
                if pi == PI_CONCORDANCE:
                    concorde = concordance_au_script(g)
                    if phi == PHI_JUGE:
                        concordances.append(concorde)
                    sortie.append(f"    concordance au bit avec `_derivee_norme_tenue` : "
                                  f"{'tenue' if concorde else 'NON TENUE'}")
    verdict = verdict_g0_complet(juges, concordances)
    sortie.append(f"VERDICT lignes 19 (i), 21 et 8-4 : {verdict}")
    return verdict


def _lignes_lecture(lecture: LecturePrixFige, sortie: list[str], detail: bool) -> None:
    sortie.append(f"    pas {lecture.pas:g} : résidu du point fixe {lecture.residu:.2e} ; σ₂/σ₁ "
                  f"{lecture.rapport_rang_un:.2e} ; 1 − λ_N/n_a = {lecture.lambda_N_connu:.8f} ; 1 − λ_w/n_a = "
                  f"{lecture.lambda_w_connu:.8f} ; "
                  f"{len(lecture.noms)} coordonnées")
    for nom, r in lecture.regimes.items():
        a = r.attribution
        paire = a.paire
        texte = "aucune paire complexe" if paire is None else (
            f"meilleure paire {_z(paire.valeur)}, part {paire.part:.4f}, T = {paire.periode:.4f} tours, "
            f"|λ| = {paire.module:.8f}, t½ = {_t(math.log(0.5) / math.log(paire.module)) if paire.module < 1 else '—'}"
            f" tours ; marge {a.marge:.4f}")
        sortie.append(f"      {nom} : {a.statut} ; {texte} ; rayon de la composition (sans verdict) "
                      f"{r.rayon:.8f} ; |λ − (1 − λ_N/n_a)| {r.ecart_lambda_N:.2e} ; exclusion {r.exclusion:.2e} ; "
                      f"composition (P-4a) : |λ − (1 − λ_w/n_a)| {r.ecart_lambda_w:.2e}, |J[hors bloc, "
                      f"{{W, IN, μ̃}}]| {r.fuite_du_bloc:.2e}")
        if detail:
            sortie.append("        paires (part, T) : " + " ; ".join(
                f"{_z(p.valeur)} ({p.part:.4f}, {p.periode:.2f})" for p in r.paires))
        for c in r.continuums:
            sortie.append(f"        CONTINUUM λ = {_z(c.valeur)} (|λ − 1| = {abs(c.valeur - 1):.2e}) ; à droite : "
                          f"{c.droite} ; à gauche : {c.gauche}")


def lignes_periode(sortie: list[str]) -> str:
    _, lin, s1, _ = modules()
    from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
    sortie.append("=== 2. Période de la boucle combinée à prix figé (ligne 4), lecture L2 : bloc 4 d'essai sur le "
                  "sentier, blocs 2, 3, 5 à 9 réels ; bande [36 ; 96] tours, |λ| < 1 ; parts sur "
                  f"{{{', '.join(COORDONNEES_PRODUCTION)}}} ; seuils {PART_ATTRIBUEE:g}, {PART_MINIMALE:g}, "
                  f"{MARGE_D_ATTRIBUTION:g}")
    sortie.append(f"-- point de verdict : π̄ = {PI_VERDICT:g}, pas {', '.join(f'{h:g}' for h in PAS_DE_LA_PERIODE)}")
    branche = construire_prix_fige(PI_VERDICT)
    lectures = []
    verdict = None
    for h in PAS_DE_LA_PERIODE:
        try:
            lecture = lire_prix_fige(branche, h, controles=(h == PAS_DE_LA_PERIODE[0]))
        except (lin.LinearisationRefusee, ControlePrixFige) as exc:
            sortie.append(f"    pas {h:g} : refus ({type(exc).__name__} : {exc})")
            verdict = "non déterminant (refus d'un contrôle)"
            break
        lectures.append(lecture)
        _lignes_lecture(lecture, sortie, detail=True)
    if verdict is None:
        verdict = verdict_periode(lectures)
    sortie.append("-- publiés sans verdict (pas 1e−6, contrôles exigés)")
    branches = [(f"π̄ = {pi:g}", pi, {}) for pi in POINTS_PI if pi != PI_VERDICT]
    for nom, f in BRANCHES_DE_LA_PERIODE:
        base = lin.valeur_relue(PARAMETRES_DE_REFERENCE, s1.table_du_parametre(nom), nom)
        branches.append((f"π̄ = {PI_VERDICT:g}, {nom} ×{f:g} = {base * f:g}", PI_VERDICT, {nom: base * f}))
    for libelle, pi, valeurs in branches:
        sortie.append(f"  {libelle}")
        branche_publiee = construire_prix_fige(pi, valeurs)
        try:
            _lignes_lecture(lire_prix_fige(branche_publiee), sortie, detail=False)
        except (lin.LinearisationRefusee, ControlePrixFige) as exc:
            sortie.append(f"    non publié ({type(exc).__name__} : {exc})")
            if isinstance(exc, ControlePrixFige) and exc.controle == CONTROLE_LAMBDA_N:
                sortie.append("    diagnostic (P-4b, sans verdict) : |λ − (1 − λ_N/n_a)| du régime de baisse, "
                              + " ; ".join(f"pas {h:g} : {e:.2e}" for h, e in diagnostic_lambda_N(branche_publiee)))
    sortie.append(f"VERDICT ligne 4 : {verdict}")
    sortie.append(f"-- C1 (contrôle, non un verdict) : {DECLARATION_C1}")
    return verdict


def lignes_rho_b(sortie: list[str]) -> bool:
    lin = modules()[1]
    sortie.append(f"=== 3. ρ_b (ligne 8-5, clause II.7, lecture (b)) : J_S = J_c + u_S wᵀ ; {LIBELLE_RHO} ; "
                  "sans verdict (P562)")
    tous = True
    for pi in POINTS_PI:
        r = rho_b(pi)
        sortie.append(f"-- π̄ = {pi:g}")
        for libelle, v, s, tenu in r.controles:
            sortie.append(f"    [{'tenu' if tenu else 'NON TENU'}] {libelle} : {v:.3e} (seuil {s:.0e})")
        for regime in lin.REGIMES:
            c = r.rho_c[regime]
            sortie.append(f"    ρ_c ({regime}, S1) = {c.rayon:.8f} ; λ* {_z(c.racine)} ({c.nature}) ; t½ "
                          f"{_t(c.demi_vie)} ; T {_t(c.periode)} tours")
        for o in r.options:
            for regime in lin.REGIMES:
                lec = o.lectures.get(regime)
                contact = o.racines.get(regime, (math.nan, math.nan))
                tete = f"    {o.nom} ({o.libelle}), {regime} : "
                if lec is None:
                    sortie.append(tete + f"non publié ({o.refus})")
                    continue
                sortie.append(tete + f"ρ = {lec.rayon:.8f} ; λ* {_z(lec.racine)} ({lec.nature}) ; t½ "
                              f"{_t(lec.demi_vie)} ; T {_t(lec.periode)} tours ; |w·v_nom| {contact[0]:.2e}, "
                              f"|g·u_S| {contact[1]:.2e}")
        if r.refus_contre_epreuve is not None:
            sortie.append(f"    contre-épreuve de C (deux passes) : refus ({r.refus_contre_epreuve})")
        for h, comparaisons in r.contre_epreuve.items():
            critere = h == lin.PAS_RELATIF
            if isinstance(comparaisons, str):
                sortie.append(f"    contre-épreuve de C, pas {h:g} (sans seuil) : refus ({comparaisons})")
                continue
            for regime, c in comparaisons.items():
                tete = (f"    contre-épreuve de C (deux passes), pas {h:g}, {regime} : écart des spectres "
                        f"{c.ecart:.3e}")
                if critere:
                    marge = f"×{lin.SEUIL_PAS / c.ecart:.3f}" if c.ecart > 0.0 else "infinie"
                    tete += (f" (seuil {lin.SEUIL_PAS:.0e}, marge {marge}) : "
                             f"{'tenue' if c.ecart <= lin.SEUIL_PAS else 'NON TENUE'}")
                else:
                    tete += " (sans seuil)"
                sortie.append(tete + f" ; pire racine appariée {_z(c.pire)}, κ = {c.kappa:.2e} ; écarts de ρ "
                              f"{c.ecart_rho:.2e} et de λ* {c.ecart_racine:.2e} (sans seuil)")
        ok, motif = rho_b_publie(r)
        sortie.append(f"    ρ_b à π̄ = {pi:g} : {'publié' if ok else 'NON PUBLIÉ'} ({motif})")
        tous = tous and ok
    sortie.append(f"BILAN ligne 8-5 : ρ_b {'publié' if tous else 'non publié'} aux trois π̄ ; "
                  "verdict « non déterminant » acquis (P562)")
    return tous


def executer(argv) -> tuple[list[str], int]:
    """Lignes publiées (les deux dernières : empreintes des précédentes) et code de sortie."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--strict", action="store_true",
                        help="code 1 si non tenu, 2 si non déterminant, arrêt ou ρ_b non publié")
    args = parser.parse_args(argv)
    debut = time.perf_counter()
    durees = []
    sortie = [("Mesures de linéarisation de #267 (lignes 4, 19 (i), 21, 8-4, 8-5 de I1) ; critères écrits avant "
               "l'essai et approuvés le 19/12/2026 ; verdicts visés le 19/12/2026 (P575), publiés dans la "
               "spécification (critère I1, clauses de l'issue #267)")]
    t0 = time.perf_counter()
    v_g0 = lignes_g0(sortie)
    durees.append(("gain statique", time.perf_counter() - t0))
    t0 = time.perf_counter()
    v_periode = lignes_periode(sortie)
    durees.append(("période à prix figé", time.perf_counter() - t0))
    t0 = time.perf_counter()
    ok_rho = lignes_rho_b(sortie)
    durees.append(("ρ_b", time.perf_counter() - t0))
    code = code_de_sortie((v_g0, v_periode), ok_rho)
    sortie.append(f"Commande : uv run python outils/mesures_de_linearisation.py {shlex.join(argv)}".rstrip())
    for nom, d in durees:
        sortie.append(f"Durée : {nom} : {d:.1f} s")
    sortie.append(f"Durée : totale : {time.perf_counter() - debut:.1f} s")
    brute, normalisee = empreintes(sortie)
    sortie.append(f"SHA-256 brute (lignes précédentes) : {brute}")
    sortie.append(f"SHA-256 normalisée (mêmes lignes, durées des lignes « Durée » remplacées par "
                  f"« <durée> s », résidus lus sur LAPACK par « <résidu> » ; règle R277-3, #277) : {normalisee}")
    return sortie, (code if args.strict else 0)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    _, lin, _, es = modules()
    from nations.moteur.diagnostics import ArretMoteur
    from nations.noyau.diagnostics import ArretNoyau
    from nations.scenarios.initial import (
        EchelleNonRepresentable,
        NormalisationHorsDomaine,
    )
    from nations.scenarios.stationnaire import EtatStationnaireInexistant
    try:
        lignes, code = executer(argv)
    except (lin.LinearisationRefusee, es.HorsDomaine, es.ReferenceNonPubliee, EtatStationnaireInexistant,
            NormalisationHorsDomaine, EchelleNonRepresentable, ArretNoyau, ArretMoteur) as exc:
        print(f"Verdict : non concluant (mesure interrompue : {type(exc).__name__} : {exc})")
        return 2 if "--strict" in argv else 0
    except Exception as exc:  # noqa: BLE001 — constat m4 de l'audit : une exception non typée sort en code 2
        traceback.print_exc()
        print(f"Verdict : non concluant (exception non typée : {type(exc).__name__} : {exc})")
        return 2
    for ligne in lignes:
        print(ligne)
    return code


if __name__ == "__main__":
    sys.exit(main())

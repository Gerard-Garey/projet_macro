"""Fermeture après un choc budgétaire permanent : arrivées des options en forme fermée (#317, étape 1).

**Objet.** Pour les 16 configurations {sans, Dette-1, Dette-2, Dette-3} × {sans, Taux} × {sans, Capital} de la fiche
`docs/blocs/fermeture_budgetaire.md` (§ 3.0.1), l'état d'arrivée après un changement permanent d'un seul levier, et les
tableaux des critères 1 (a), 1 (b) hors trajectoire, 2, 3, 4 et 7 (arrivée) du § 2. L'outil publie, il n'interprète
pas. Aucune trajectoire : ni la stabilité ni le délai ne sont jugés ici.

**Principe.** L'arrivée d'une option est une arrivée du statu quo à trois paramètres équivalents (§ 3.0.1) :
τ′ = τ_H + T^rap/Y^HS, ν = ν_H exp[ε(ϱ_D − ϱ̄_D)], pr′ = pr_0 x^α avec x = u^{1/(1−α)}, u = exp(−ζ Δϱ). À r̂* donné, le
résolveur `nations.scenarios.stationnaire` donne A′, c′ et D_c − V_H ; V_H suit de la forme du § 3.0.1.1 ; le
résolveur, non modifié, est rappelé à (τ′, ν, pr′). Il rend l'état publié, le résidu de la fermeture et les refus.

**Recherche de r̂*.** Sous φ = 1 et sans « Taux », θ_G = α′ + β′ u : une racine ou aucune, à quelque taux que ce soit,
donc l'existence et l'unicité sont prouvées. Sinon, `racines_balayage` d'`outils/etat_stationnaire.py` sur
[−60 % ; 100 %] ; la règle est celle du point F5, antérieure à P712 et P715 : une seule racine dans ]−5 % ; 100 %], aucun pôle.
Une racine ou un pôle où ν λ_H ≥ 1 est hors du domaine de « Taux » (§ 3.0.1.2) : publié avec ce motif, il ne compte pas.
Les conditions d'existence sont jugées sur la grille d'efforts `EFFORTS_DE_VERDICT` ; un changement est
réduit par bissection.

**Contrôles d'arrêt** (`controler`) : statu quo de `plage_des_leviers.py` et d'`etat_stationnaire.py` retrouvé, option
neutralisée, effort nul, résidu de la fermeture, richesse, « Capital » sans effet sur r̂*, règles évaluées une fois
(contre-épreuve A). Un seul manque lève `ControleNonTenu` et rien n'est publié.

**Commande** : `uv run python outils/fermeture_budgetaire.py`, sans argument ; les coefficients sont ceux du § 3.0.2.
Code de sortie 0, ou 1 sur un contrôle non tenu. La sortie ne contient ni date, ni durée, ni version.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import numpy as np

RACINE = Path(__file__).resolve().parents[1]


def _charger(nom: str):
    """Outil voisin, chargé par son chemin ; un module de même nom venu d'ailleurs est refusé."""
    chemin = RACINE / "outils" / f"{nom}.py"
    if nom in sys.modules:
        if Path(sys.modules[nom].__file__).resolve() != chemin:
            raise ImportError(f"module {nom} déjà chargé depuis {sys.modules[nom].__file__}, non {chemin}")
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


pdl = _charger("plage_des_leviers")
es, resolveur, ControleNonTenu, _n, _tableau = pdl.es, pdl.resolveur, pdl.ControleNonTenu, pdl._n, pdl._tableau

# Coefficients arrêtés (fiche, § 3.0.2) : grille, valeur centrale au milieu.
GRILLES = {"phi_b": (0.025, 0.05, 0.10), "eps": (1.25, 2.5, 5.0), "alpha": (0.20, 0.33, 0.40)}
SYMBOLES = {"phi_b": "φ_b", "eps": "ε", "alpha": "α"}
B_BAR_PUBLIES = (0.20426249, 0.28858503, 0.35369638, 0.40552561, 0.44779565, 0.51270940, 0.59712175)  # `PROFIL_PI`

N = 12  # pas par an
# Statu quo de la fiche : épargne insensible au taux et aucun rappel de dette (ADR 0015, annotation du 01/01/2027, point 9).
# « Taux » de T2 porte ε dans H3 et « Dette » écrit son rappel par paramètres équivalents, l'un et l'autre hors du moteur.
TABLE_DU_STATU_QUO = {"eta_D": 0.0, "phi_b": 0.0}  # par unité de taux réel annuel ; par an
B_BAR_SANS_RAPPEL = 0.0  # argument du résolveur, sans effet à φ_b = 0
PI_REF = 0.02  # cible du critère 4 dont les normes sont tenues
EFFORTS = (-5.0, -3.0, -2.0, -1.0, 1.0, 2.0, 3.0, 5.0)  # points de PIB
EFFORTS_DE_VERDICT = tuple(k / 4 for k in range(-12, 13))
LARGEUR_EFFORT = 1e-6  # bissection en effort, points de PIB
DOMAINE_GARANTI = pdl.es.DOMAINE_GARANTI  # |Δϱ_L|, par an
TAUX_RELEVE = -0.0075  # plus bas taux directeur de l'expérience relevée (critère 1 (b))
MARGE_SUPERNEUTRALITE = 0.001  # critère 4 (a)
PB_DE_LA_SOURCE = 15.0  # critère 2, points de base par point de dette
PAS_DERIVEE = 1e-4  # dθ_G/dr̂*, différence centrée
TOL_STATU_QUO, TOL_B_BAR, TOL = 1e-10, 1e-8, 1e-12
VITESSES = ("lambda_v", "lambda_IN", "lambda_w", "lambda_N", "lambda_mu", "lambda_H", "lambda_ti", "lambda_e")
GAINS = ("a_I", "a_pi", "beta", "psi_xi")

COMPTES_PROSPECTIFS = ("Comptes prospectifs, un État sans dette étant admis (M57, P748) ; les comptes et le verdict « non tenue » de la "
                       "décision M53 restent publiés.")  # exigence 1 (a), ici et dans `fermeture_trajectoires.py`
MOTIF_POLE = "pôle dans le balayage"
MOTIF_LAMBDA_H = "hors du domaine ν λ_H < 1"
MOTIF_GARANTI = "Δϱ_L hors de ±10 points"


# --- Configurations et cadre --------------------------------------------------------


@dataclass(frozen=True)
class Configuration:
    """Option ou combinaison ; un coefficient à None est une pièce absente. Les trois derniers champs sont les lectures
    secondaires F1, F3 et F4 (§ 3.0.4), sans verdict."""

    forme: str = ""  # "", "Dette-1", "Dette-2", "Dette-3"
    phi_b: float | None = None  # par an
    eps: float | None = None  # par unité de taux réel annuel
    alpha: float | None = None  # sans dimension
    assiette_reduite: bool = False  # F1
    b_constant: bool = False  # F3
    tendanciel: bool = False  # F4

    @property
    def famille(self) -> str:
        pieces = ("Dette" if self.forme else "", "Taux" if self.eps is not None else "",
                  "Capital" if self.alpha is not None else "")
        return " + ".join(p for p in pieces if p) or "Statu quo"

    @property
    def nom(self) -> str:
        return self.famille.replace("Dette", self.forme) if self.forme else self.famille

    @property
    def table(self) -> dict[str, float]:
        """Paramètres des tables du moteur que la configuration fixe, sous leur nom commun aux tables et au script."""
        return dict(TABLE_DU_STATU_QUO)

    @property
    def phi(self) -> float:
        return 0.0 if self.forme == "Dette-3" else 1.0

    @property
    def lineaire(self) -> bool:
        """θ_G affine en u : φ = 1, sans « Taux », leviers sur le potentiel effectif."""
        return self.phi == 1.0 and self.eps is None and not self.tendanciel


CENTRE = {nom: grille[1] for nom, grille in GRILLES.items()}
STATU_QUO = Configuration()
CONFIGURATIONS = tuple(
    Configuration(forme, CENTRE["phi_b"] if forme else None, CENTRE["eps"] if taux else None,
                  CENTRE["alpha"] if capital else None)
    for forme in ("", "Dette-1", "Dette-2", "Dette-3") for taux in (False, True) for capital in (False, True))


def variantes(conf: Configuration) -> list[tuple[str, Configuration]]:
    """Extrémités de la grille, un coefficient à la fois, les autres au centre."""
    return [(f"{SYMBOLES[nom]} = {_n(x, 3)}", replace(conf, **{nom: x})) for nom, grille in GRILLES.items()
            if getattr(conf, nom) is not None for x in (grille[0], grille[2])]


@dataclass(frozen=True)
class Cadre:
    """Grandeurs tenues après le changement de levier."""

    ref: object  # `plage_des_leviers.Reference` : paramètres (φ de l'option) et état initial résolu
    rho_bar_L: float  # par an
    rho_bar_D: float  # ϱ̄_D, par an
    b_bar: float  # années de production potentielle


@lru_cache(maxsize=None)
def reference(pi: float):
    """Statu quo de la fiche : l'épargne insensible au taux (η_D = 0), H4 d'avant la décision M54 (#340 ; ADR 0022, point 23),
    et aucun rappel de dette (φ_b = 0), E3 d'avant M53 (#338)."""
    par = replace(pdl.reference(pi).par, **TABLE_DU_STATU_QUO)
    return pdl.Reference(par, es.etat_stationnaire(par))


def dette_visee(pi: float) -> float:
    """b̄(π*) : dette consolidée de l'état résolu, en années de production potentielle."""
    e = reference(pi).etat
    return e["D_c"] / (N * e["p"] * e["y_pot"])


@lru_cache(maxsize=None)
def cadre(conf: Configuration, pi: float, origine: float) -> Cadre:
    """Cadre à la cible π*, normes et dépense de l'état résolu à `origine` (π* aux critères 1 à 3 et 7, 2 % au 4)."""
    tenu = reference(origine).etat
    b_bar = dette_visee(origine if conf.forme == "Dette-1" or conf.b_constant else pi)
    return Cadre(pdl.Reference(replace(reference(pi).par, phi=conf.phi), tenu), tenu["rho_L"],
                 (1 + tenu["i_D"]) / (1 + origine) - 1, b_bar)


# --- Fermeture en r̂* ----------------------------------------------------------------


class Termes(NamedTuple):
    """Termes de la fermeture à un r̂* (ou sur la grille du balayage), en parts de p·y^pot. Aucun ne dépend de τ_H, de
    ν_H ni de θ_Tr."""

    rho_D: object  # ϱ_D, par an
    x_alpha: object  # x^α, sans dimension
    X0: object  # D_c − V_H
    A: object  # A′, revenu hors richesse
    c: object  # c′, rendement marginal de la richesse
    hors_C: object  # p v − I
    pis: object  # π*^pas
    gam: object  # γ̄


def _termes(entrees, r: float, rho_bar_L: float, alpha: float) -> Termes:
    t = resolveur.taux(entrees, r)
    x_alpha = math.exp(-entrees.zeta * (t.rho_L - rho_bar_L) * alpha / (1 - alpha))
    e = resolveur.etat_stationnaire(replace(entrees, pr_0=entrees.pr_0 * x_alpha), r, rho_bar_L, t.rho_D,  # ϱ_D sans effet à η_D = 0
                                    B_BAR_SANS_RAPPEL)
    X0, echelle = e.D_c - e.D_H, e.p * e.y_pot
    return Termes((1 + e.i_D) / (1 + entrees.pi_etoile) - 1, x_alpha, X0 / echelle,
                  (e.A0 - e.t_cou * X0 / N) / echelle, e.c - e.t_cou / N, (e.p * e.v - e.I) / echelle, e.pis, e.gam)


GRILLE_DU_BALAYAGE = [-0.60 + k * 0.001 for k in range(1601)]  # points de `racines_balayage`


@lru_cache(maxsize=None)
def _termes_du_balayage(par, rho_bar_L: float, alpha: float) -> Termes:
    entrees = es.entrees_stationnaires(par)
    return Termes(*map(np.array, zip(*(_termes(entrees, r, rho_bar_L, alpha) for r in GRILLE_DU_BALAYAGE))))


@dataclass(frozen=True)
class Solution:
    """État d'arrivée à une racine et paramètres équivalents."""

    r: float  # r̂*, par an
    etat: resolveur.EtatStationnaire
    par: object  # `etat_stationnaire.Parametres` à (τ′, ν, pr′)
    T_rap: float  # u.m. par pas
    D1: float  # D1′, sans dimension
    dtheta: float  # dθ_G/dr̂*, par unité de taux annuel
    motifs: tuple[str, ...]  # conditions violées, hors unicité


@dataclass(frozen=True)
class Arrivee:
    """Résultat pour une valeur de levier. `motifs` est vide si l'arrivée est unique et admise (critère 1 (a), hors
    domaine garanti) ; `solution` est None si la racine n'est pas unique."""

    racines: tuple[float, ...]  # dans le domaine ν λ_H < 1
    hors_domaine: tuple[float, ...]  # racines où ν λ_H ≥ 1 : publiées, non comptées
    poles: tuple[float, ...]  # dans le domaine ν λ_H < 1
    poles_hors_domaine: tuple[float, ...]
    solution: Solution | None
    motifs: tuple[str, ...]
    admise_F5: bool  # autre lecture : une seule racine dans le domaine garanti, et admise

    nu_lambda_H: tuple[float, ...]  # ν λ_H à chaque racine du domaine, sans dimension

    @property
    def manque(self) -> str | None:
        """Première condition manquée de l'exigence 1 (a)."""
        if self.motifs:
            return self.motifs[0]
        return MOTIF_GARANTI if abs(self.solution.etat.d_rho) > DOMAINE_GARANTI else None


class Fermeture:
    """Fermeture d'une configuration à paramètres donnés : θ_G(r̂*) − θ_G tenue."""

    def __init__(self, conf: Configuration, cad: Cadre, par, theta: float) -> None:
        self.conf, self.cad, self.par, self.theta = conf, cad, par, theta
        self.entrees = es.entrees_stationnaires(par)
        self.alpha = conf.alpha or 0.0
        self.eps = conf.eps or 0.0
        # F1 : déduire le rappel de l'assiette laisse au solde φ_b (1 − τ_H) par unité d'écart de dette.
        self.phi_b = (conf.phi_b or 0.0) * (1 - par.tau_H if conf.assiette_reduite else 1.0)

    def termes(self, r: float) -> Termes:
        return _termes(self.entrees, r, self.cad.rho_bar_L, self.alpha)

    def nu(self, q: Termes, exp=math.exp):
        """ν = ν_H exp[ε(ϱ_D − ϱ̄_D)], années de revenu."""
        return self.par.nu_H * exp(self.eps * (q.rho_D - self.cad.rho_bar_D))

    def richesse(self, q: Termes, nu):
        """(V_H/(p y^pot), D1′), forme du § 3.0.1.1."""
        tau, s = self.par.tau_H, q.x_alpha if self.conf.tendanciel else 1.0
        D1 = 1 - nu * N * (1 - tau) * q.c + nu * self.phi_b
        rappel_hors_V = self.phi_b / N * (q.X0 - N * self.cad.b_bar / s)
        return nu * N * ((1 - tau) * q.A + self.par.theta_Tr / s - rappel_hors_V) / D1, D1

    def ecart(self, q: Termes, exp=math.exp):
        nu = self.nu(q, exp)
        V, _ = self.richesse(q, nu)
        tenu = self.theta / (q.x_alpha if self.conf.tendanciel else 1.0)
        return q.hors_C - V * (1 / (nu * N) + q.pis - q.gam) - tenu

    def racines(self) -> tuple[tuple[float, ...], tuple[float, ...]]:
        """(racines, pôles) ; forme linéaire en u si elle vaut, balayage sinon."""
        if self.conf.lineaire:
            def taux_neutre(u: float) -> float:  # inverse de u = exp[−ζ(ϱ_L − ϱ̄_L)], S1 et B1
                return (self.cad.rho_bar_L - math.log(u) / self.par.zeta
                        - self.par.varpi_L / (1 + self.par.pi_cible))
            en_1, en_2 = (self.ecart(self.termes(taux_neutre(u))) for u in (1.0, 2.0))
            if en_1 == en_2:
                raise ControleNonTenu(f"{self.conf.nom} : β′ = 0, la fermeture ne détermine pas r̂*")
            u = 1 - en_1 / (en_2 - en_1)
            return ((taux_neutre(u),), ()) if u > 0 else ((), ())
        socle = replace(self.par, tau_H=es.Parametres().tau_H, theta_Tr=es.Parametres().theta_Tr)
        with np.errstate(divide="ignore", invalid="ignore"):
            valeurs = self.ecart(_termes_du_balayage(socle, self.cad.rho_bar_L, self.alpha), np.exp)
        sur_la_grille = dict(zip(GRILLE_DU_BALAYAGE, valeurs.tolist()))

        def F(r: float) -> float:
            f = sur_la_grille.get(r)
            return self.ecart(self.termes(r)) if f is None else f
        res = es.racines_balayage(F)
        return tuple(x["r"] for x in res["racines"]), tuple(res["poles"])

    def solution(self, r: float) -> Solution:
        """État à la racine r, par le résolveur aux paramètres équivalents ; contrôles de la fermeture et de V_H."""
        q = self.termes(r)
        nu = self.nu(q)
        V, D1 = self.richesse(q, nu)
        s = q.x_alpha if self.conf.tendanciel else 1.0
        rappel = self.phi_b / N * (V + q.X0 - N * self.cad.b_bar / s)
        par = replace(self.par, tau_H=self.par.tau_H + rappel / (q.A + q.c * V), nu_H=nu,
                      pr_0=self.par.pr_0 * q.x_alpha, theta_Tr=self.par.theta_Tr / s)
        e = resolveur.etat_stationnaire(es.entrees_stationnaires(par), r, self.cad.rho_bar_L, self.cad.rho_bar_D,
                                        B_BAR_SANS_RAPPEL)
        ou = f"{self.conf.nom}, π* = {par.pi_cible!r}, τ_H = {self.par.tau_H!r}, θ_G = {self.theta!r}, r̂* = {r!r}"
        if not all(math.isfinite(x) for x in e):
            raise ControleNonTenu(f"{ou} : valeur non finie")
        echelle = e.p * e.y_pot
        if not abs(e.V_H / echelle - V) <= TOL * abs(V):
            raise ControleNonTenu(f"{ou} : V_H = {e.V_H / echelle!r} au résolveur, {V!r} par la forme de l'option")
        if not abs(e.theta_G - self.theta / s) <= es.TOL_F:
            raise ControleNonTenu(f"{ou} : résidu de la fermeture {e.theta_G - self.theta / s!r}")
        violees = [c.identifiant for c in resolveur.relever_conditions(e)][:1]
        motifs = [pdl.motif_du_resolveur(nom) for nom in violees]
        if not r > pdl.BORNE_C51:
            motifs.append(pdl.MOTIF_C51)
        dtheta = (self.ecart(self.termes(r + PAS_DERIVEE)) - self.ecart(self.termes(r - PAS_DERIVEE))) / (
            2 * PAS_DERIVEE)
        return Solution(r, e, par, rappel * echelle, D1, dtheta, tuple(motifs))

    def arrivee(self) -> Arrivee:
        (racines, hors_domaine), (poles, poles_hors) = (
            tuple(tuple(r for r in points if (self.nu(self.termes(r)) * self.par.lambda_H < 1) == dedans)
                  for dedans in (True, False)) for points in self.racines())
        retenues = [r for r in racines if r > pdl.BORNE_C51] or list(racines)
        solution = self.solution(retenues[0]) if len(retenues) == 1 else None
        if solution is not None:
            motifs = solution.motifs
        elif retenues:
            motifs = (f"{len(retenues)} racines",)
        else:
            motifs = (MOTIF_LAMBDA_H if hors_domaine else pdl.AUCUNE_RACINE,)
        if poles:
            motifs += (MOTIF_POLE,)
        norme = self.par.varpi_L / (1 + self.par.pi_cible) - self.cad.rho_bar_L  # Δϱ = r̂* + norme
        proches = [r for r in racines if abs(r + norme) <= DOMAINE_GARANTI]
        return Arrivee(racines, hors_domaine, poles, poles_hors, solution, motifs,
                       len(proches) == 1 and not self.solution(proches[0]).motifs,
                       tuple(self.nu(self.termes(r)) * self.par.lambda_H for r in racines))


@lru_cache(maxsize=None)
def arrivee(conf: Configuration, pi: float, levier: str, valeur: float) -> Arrivee:
    cad = cadre(conf, pi, pi)
    return Fermeture(conf, cad, *pdl.parametres(cad.ref, levier, valeur)).arrivee()


# --- Efforts et critères ------------------------------------------------------------


def valeur_du_levier(pi: float, levier: str, E: float) -> float:
    """Valeur du levier pour un effort E, en points de PIB, à l'état de référence (conventions du § 2)."""
    e = reference(pi).etat
    montant = E * e["PIB"] / 100
    return {"theta_G": 1 + montant / e["G"], "tau_H": es.Parametres().tau_H - montant / e["Y_HS"],
            "theta_Tr": es.Parametres().theta_Tr + montant / (e["p"] * e["y_pot"])}[levier]


def effort(pi: float, levier: str, valeur: float) -> float:
    """Effort E, en points de PIB, d'une valeur du levier : inverse de `valeur_du_levier`."""
    zero, un = (valeur_du_levier(pi, levier, E) for E in (0.0, 1.0))
    return (valeur - zero) / (un - zero)


def a_l_effort(conf: Configuration, pi: float, levier: str, E: float) -> Arrivee:
    return arrivee(conf, pi, levier, valeur_du_levier(pi, levier, E))


def efforts(levier: str, grille=EFFORTS) -> list[float]:
    """Efforts d'une grille ; les transferts, nuls à la référence, n'admettent que E ≥ 0."""
    return [E for E in grille if E >= 0 or levier != "theta_Tr"]


CAS = tuple((pi, levier) for pi in es.POINTS_PI for levier in pdl.LEVIERS)


def tenu_1a(conf: Configuration, lecture_F5: bool = False) -> dict[tuple[float, str], bool]:
    """Exigence 1 (a) par (cible, levier), sur `EFFORTS_DE_VERDICT`."""
    return {(pi, lev.nom): all((a.admise_F5 if lecture_F5 else a.manque is None) for a in (
        a_l_effort(conf, pi, lev.nom, E) for E in efforts(lev.nom, EFFORTS_DE_VERDICT))) for pi, lev in CAS}


def manque_1a(a: Arrivee) -> str | None:
    return a.manque


def perte_sous_lambda_H(a: Arrivee) -> str | None:
    """Exigence 3 (a) : motif si une racine du domaine cesse d'être une arrivée, ν k λ_H ≥ 1, avec λ_H × k, k = 0,5 ou 2.
    Une arrivée refusée par ailleurs est comptée, et son refus signalé."""
    if not any(nu_lambda * k >= 1 for nu_lambda in a.nu_lambda_H for k in (0.5, 2.0)):
        return None
    return "arrivée perdue" + (f" ({' ; '.join(a.motifs)})" if a.motifs else "")


def premier_effort(conf: Configuration, pi: float, levier: str, sens: int, motif_de) -> tuple[float, str] | None:
    """(effort, motif) du premier effort où `motif_de(arrivée)` n'est pas None, depuis E = 0 dans le sens `sens` ; None
    si rien n'est relevé jusqu'à ±3."""
    dedans = 0.0
    for E in sorted((E for E in efforts(levier, EFFORTS_DE_VERDICT) if E * sens >= 0), key=abs):
        motif = motif_de(a_l_effort(conf, pi, levier, E))
        if motif is None:
            dedans = E
            continue
        while abs(E - dedans) > LARGEUR_EFFORT:
            milieu = (dedans + E) / 2
            essai = motif_de(a_l_effort(conf, pi, levier, milieu))
            if essai is None:
                dedans = milieu
            else:
                E, motif = milieu, essai
        return E, motif
    return None


def intervalles(conf: Configuration, pi: float, levier, taux_positif: bool) -> list[tuple]:
    """Intervalles admis du levier, (borne basse, borne haute) en `plage_des_leviers.Borne`, sur toute la grille du statu
    quo et à la même largeur de bissection. La borne basse du domaine se juge juste au-dessus d'elle (`LARGEUR_BORNE`) :
    en θ_G = 0, la dépense rendue par la fermeture est nulle au bruit près, et son signe n'est pas un motif."""
    def refus(x: float) -> str | None:
        a = arrivee(conf, pi, levier.nom, x)
        if a.motifs:
            return " ; ".join(a.motifs)
        return "taux directeur négatif" if taux_positif and a.solution.etat.i_CB < 0 else None

    def bord(dedans: float, dehors: float):
        while abs(dehors - dedans) > pdl.LARGEUR_BORNE:
            milieu = (dedans + dehors) / 2
            if refus(milieu) is None:
                dedans = milieu
            else:
                dehors = milieu
        return pdl.Borne((dedans + dehors) / 2, refus(dehors))

    grille = pdl.grille(levier)
    grille[0] += pdl.LARGEUR_BORNE
    admis = [refus(x) is None for x in grille]
    rendus = []
    for k, x in enumerate(grille):
        if admis[k] and (k == 0 or not admis[k - 1]):
            basse = pdl.Borne(0.0, pdl.MOTIF_DOMAINE) if k == 0 else bord(x, grille[k - 1])
        if admis[k] and (k == len(grille) - 1 or not admis[k + 1]):
            haute = (pdl.Borne(x, "fin de la grille de recherche") if k == len(grille) - 1 else bord(x, grille[k + 1]))
            rendus.append((basse, haute))
    return rendus


def plage(conf: Configuration, pi: float, levier, taux_positif: bool) -> tuple | None:
    """Intervalle admis qui contient la référence ; None si elle est refusée. Un second intervalle à côté de la plage est
    refusé, comme par `plage_des_leviers.plage`."""
    tous = intervalles(conf, pi, levier, taux_positif)
    contenant = [i for i in tous if i[0].valeur <= levier.reference <= i[1].valeur]
    if contenant and len(tous) > 1:
        raise ControleNonTenu(f"{conf.nom}, π* = {pi!r}, {levier.nom} : valeurs admises hors de la plage {tous!r}")
    return contenant[0] if contenant else None


def ecart_de_taux(conf: Configuration, pi: float, levier: str, E: float) -> float | None:
    """Δr̂* à l'arrivée, en points ; None sans arrivée unique."""
    s = a_l_effort(conf, pi, levier, E).solution
    return None if s is None else 100 * (s.r - reference(pi).par.rbar)


UN_POINT = tuple((pi, levier, E) for pi in es.POINTS_PI for levier in ("theta_G", "tau_H") for E in (1.0, -1.0))


def pire_rapport(conf: Configuration) -> float | None:
    """Plus grand rapport de |Δr̂*| au statu quo, E = ±1, θ_G et τ_H, trois cibles (§ 3.0.3) ; None s'il manque une
    arrivée unique. Une arrivée refusée est comptée (`refus_du_pire_rapport`)."""
    ecarts = [(ecart_de_taux(conf, *cas), ecart_de_taux(STATU_QUO, *cas)) for cas in UN_POINT]
    return None if any(d is None for d, _ in ecarts) else max(abs(d / temoin) for d, temoin in ecarts)


def refus_du_pire_rapport(conf: Configuration) -> str:
    """Motifs des arrivées refusées que compte `pire_rapport`, « » s'il n'y en a pas."""
    refus = {f"{levier} à π* = {_pct(pi)}, E = {_n(E, 0, True)} : {' ; '.join(a.motifs)}" for pi, levier, E in UN_POINT
             if (a := a_l_effort(conf, pi, levier, E)).motifs}
    return " / ".join(sorted(refus))


@lru_cache(maxsize=None)
def profil(conf: Configuration) -> dict[float, Arrivee]:
    """Critère 4 : arrivées aux sept cibles, leviers, normes et dépense de l'état résolu à π* = 2 %."""
    rendu = {}
    for pi in es.PROFIL_PI:
        cad = cadre(conf, pi, PI_REF)
        rendu[pi] = Fermeture(conf, cad, cad.ref.par, cad.ref.etat["theta_G"]).arrivee()
    return rendu


def etendue(conf: Configuration) -> float | None:
    """Étendue de r̄ sur les sept cibles, en points ; None si une arrivée n'est pas unique."""
    solutions = [a.solution for a in profil(conf).values()]
    if None in solutions:
        return None
    return 100 * (max(s.r for s in solutions) - min(s.r for s in solutions))


NON_MESURABLE = "non mesurable (arrivée non unique ou absente)"


def verdict_4a(conf: Configuration) -> str:
    """Exigence 4 (a) : arrivée admise aux sept cibles, étendue au plus celle du statu quo + 0,1 point."""
    e = etendue(conf)
    if e is None:
        return NON_MESURABLE
    return _oui(not any(a.motifs for a in profil(conf).values())
                and e <= etendue(STATU_QUO) + 100 * MARGE_SUPERNEUTRALITE)


# --- Critère 3 et contre-épreuve A --------------------------------------------------


@lru_cache(maxsize=None)
def _residu_du_socle(etat, par) -> float:
    """Règles du socle à la table et sous chaque vitesse et chaque gain × 0,5 et × 2. Ne dépend que de l'état et des
    paramètres équivalents : une même arrivée atteinte par plusieurs configurations n'est éprouvée qu'une fois."""
    e = etat._asdict()
    o = es.ouverture(e, par)
    branches = [par] + [replace(par, **{nom: k * getattr(par, nom)}) for nom in VITESSES + GAINS for k in (0.5, 2.0)]
    return max(max(es.residus_des_regles(e, es.un_pas(o, x), x).values()) for x in branches)


def residu_des_regles(f: Fermeture, s: Solution) -> float:
    """Contre-épreuve A : chaque règle évaluée une fois à l'état trouvé, à la table et avec chaque vitesse et chaque gain
    × 0,5 et × 2, puis règles de l'option relues sur les stocks d'ouverture. Sous F4, la dépense, les transferts et la
    dette visée se relisent sur le potentiel tendanciel. Plus grand résidu, relatif."""
    conf, cad = f.conf, f.cad
    e = s.etat._asdict()
    o = es.ouverture(e, s.par)
    residus = [_residu_du_socle(s.etat, s.par)]
    table = cad.ref.par
    x = o["K_vol"] * table.tu_bar / (N * table.kappa * table.pr_0 * (1 - table.U_eq) * o["N_pa"])
    pr_eff = table.pr_0 * x ** (conf.alpha or 0.0)
    D_c = o["B_H"] + o["B_Bk"] + o["B_CB"] - o["M_G"] - o["E_CB"]
    potentiel = (o["registre"][0] * (1 + e["pis"]) * (table.pr_0 if conf.tendanciel else pr_eff) * (1 - table.U_eq)
                 * o["N_pa"])
    vise = cad.b_bar * N * potentiel
    T_rap = (conf.phi_b or 0.0) / N * (D_c - vise)
    rho_D = (1 + o["i_D"]) / (1 + o["pi_cible"]) - 1
    nu = table.nu_H * math.exp((conf.eps or 0.0) * (rho_D - cad.rho_bar_D))
    residus += [abs(pr_eff / s.par.pr_0 - 1), abs(nu / s.par.nu_H - 1), abs(T_rap - s.T_rap) / e["PIB"],
                abs(f.par.tau_H * e["Gam"] * o["Y_HS_m1"] + e["T_cou"] + T_rap - e["T_H"]) / e["PIB"],
                abs(f.theta * potentiel - e["G"]) / e["PIB"], abs(f.par.theta_Tr * potentiel - e["Tr"]) / e["PIB"]]
    return max(residus)


@dataclass(frozen=True)
class Critere3:
    """Constats du § 3.0.1.5 sur les arrivées publiées d'une configuration."""

    residu: float
    points: int  # arrivées éprouvées
    D1: float  # plus petit D1′
    D2: float  # plus petit D2
    dtheta: tuple[float, float]  # étendue de dθ_G/dr̂*
    pente: float  # plus petite |dθ_G/dr̂*|, publiée sans seuil : `rang_plein` compare au zéro exact
    rang_plein: bool  # D1′, D2 et dθ_G/dr̂* non nuls à chaque racine
    racines: int  # plus grand nombre de racines
    perte: bool  # une arrivée de `EFFORTS_DE_VERDICT` perdue avec λ_H × 0,5 ou × 2

    @property
    def tenu_a(self) -> bool:
        return self.residu <= TOL and not self.perte

    @property
    def mention_b(self) -> str:
        return ("deux arrivées isolées ; pente négative, voir 5 (c)" if self.racines == 2 and self.dtheta[0] < 0
                else "—")


def perte_d_arrivee(conf: Configuration) -> bool:
    return any(perte_sous_lambda_H(a_l_effort(conf, pi, lev.nom, E)) is not None for pi, lev in CAS
               for E in efforts(lev.nom, EFFORTS_DE_VERDICT))


def fermetures_du_critere_3(conf: Configuration) -> list[tuple[Fermeture, Arrivee]]:
    """Fermetures et arrivées aux efforts publiés (et E = 0), puis aux cibles du critère 4."""
    fermetures = []
    for pi, levier in CAS:
        cad = cadre(conf, pi, pi)
        for E in (0.0, *efforts(levier.nom)):
            par, theta = pdl.parametres(cad.ref, levier.nom, valeur_du_levier(pi, levier.nom, E))
            fermetures.append((Fermeture(conf, cad, par, theta), a_l_effort(conf, pi, levier.nom, E)))
    for pi, a in profil(conf).items():
        cad = cadre(conf, pi, PI_REF)
        fermetures.append((Fermeture(conf, cad, cad.ref.par, cad.ref.etat["theta_G"]), a))
    return fermetures


def points_eprouves(fermetures) -> tuple[list[tuple[Fermeture, Solution]], list[tuple[Fermeture, Solution]]]:
    """(solutions à chaque racine du domaine ν λ_H < 1, celles que le résolveur accepte). Les règles ne sont éprouvées
    qu'aux secondes : un état refusé n'est pas une arrivée ; un État sans dette en est une (B = 0, M57 et P748)."""
    points = [(f, f.solution(r)) for f, a in fermetures for r in a.racines]
    return points, [(f, s) for f, s in points if not resolveur.relever_conditions(s.etat)]


@lru_cache(maxsize=None)
def critere_3(conf: Configuration) -> Critere3:
    fermetures = fermetures_du_critere_3(conf)
    points, admis = points_eprouves(fermetures)
    pentes = [s.dtheta for _, s in points]
    return Critere3(max(residu_des_regles(f, s) for f, s in admis), len(admis),
                    min(s.D1 for _, s in points), min(s.etat.D2 for _, s in points), (min(pentes), max(pentes)),
                    min(map(abs, pentes)),
                    all(x != 0 for _, s in points for x in (s.D1, s.etat.D2, s.dtheta)),
                    max(len(a.racines) for _, a in fermetures), perte_d_arrivee(conf))


# --- Tri de l'étape 1 (§ 3.0.3) -----------------------------------------------------


SIMPLICITE = ("Dette-3", "Dette-1", "Dette-2", "")
ECART_DE_RAPPORT = 0.05


def ordre_d_essai(rapports: dict[str, float | None]) -> list[str]:
    """Formes « Dette » dans l'ordre d'essai : plus petit rapport d'abord ; parmi celles à moins de 0,05 du plus petit
    rapport restant, la plus simple. Une forme sans rapport défini vient en dernier."""
    reste = {forme: math.inf if x is None else x for forme, x in rapports.items()}
    ordre = []
    while reste:
        plus_petit = min(reste.values())
        premiere = next(f for f in SIMPLICITE if f in reste
                        and (reste[f] == plus_petit or reste[f] - plus_petit < ECART_DE_RAPPORT))
        ordre.append(premiere)
        del reste[premiere]
    return ordre


def trier(exigences: dict[str, dict[str, tuple[bool, ...]]], rapports: dict[str, dict[str, float | None]]
          ) -> dict[str, tuple[list[str], list[str]]]:
    """Par famille : (formes en lice, ordre d'essai). `exigences[famille][forme]` : verdicts 1 (a), 3 (a), 3 (b), 4 (a) ;
    la forme d'une famille sans « Dette » est "". Si aucune configuration, toutes familles réunies, n'est en lice, l'essai
    de chaque famille porte sur la forme qui tient le plus d'exigences, puis dans l'ordre des rapports (point 6)."""
    en_lice = {fam: [f for f, v in formes.items() if all(v)] for fam, formes in exigences.items()}
    aucune = not any(en_lice.values())
    rendu = {}
    for fam, formes in exigences.items():
        candidates = en_lice[fam]
        if aucune:
            meilleur = max(map(sum, formes.values()))
            candidates = [f for f, v in formes.items() if sum(v) == meilleur]
        ordre = ordre_d_essai({f: rapports[fam][f] for f in candidates})
        rendu[fam] = (en_lice[fam], ordre[:1] if aucune else ordre)
    return rendu


# --- Contrôles d'arrêt --------------------------------------------------------------


def _exiger(ecart: float, tolerance: float, quoi: str) -> None:
    if not ecart <= tolerance:
        raise ControleNonTenu(f"{quoi} : écart {ecart!r}, au plus {tolerance:g} attendu")


def _ecart(a: Arrivee, b: Arrivee) -> float:
    """Plus grand écart de r̂* et des parts du PIB entre deux arrivées ; infini si une seule existe."""
    if (a.solution is None) != (b.solution is None) or a.motifs != b.motifs:
        return math.inf
    if a.solution is None:
        return 0.0
    ga, gb = pdl.grandeurs(a.solution.etat), pdl.grandeurs(b.solution.etat)
    return max(abs(a.solution.r - b.solution.r), *(abs(ga[k] - gb[k]) / 100 for k in ga))


def _statu_quo_retrouve() -> None:
    for pi, attendu in zip(es.PROFIL_PI, B_BAR_PUBLIES, strict=True):
        _exiger(abs(dette_visee(pi) - attendu), TOL_B_BAR, f"b̄(π* = {pi!r})")
        r_alpha = es.mesure_alpha(reference(PI_REF).par, pi, N)["r_alpha"]
        _exiger(abs(profil(STATU_QUO)[pi].solution.r - r_alpha), TOL_STATU_QUO, f"statu quo, r̄ à π* = {pi!r}")
    for pi, levier in CAS:
        ref, ou = reference(pi), f"statu quo, π* = {pi!r}, {levier.nom}"
        for E in efforts(levier.nom):
            temoin = pdl.arrivee(ref, levier.nom, valeur_du_levier(pi, levier.nom, E))
            a = a_l_effort(STATU_QUO, pi, levier.nom, E)
            if a.motifs != temoin.motifs:
                raise ControleNonTenu(f"{ou}, E = {E!r} : motifs {a.motifs!r}, {temoin.motifs!r} attendus")
            if temoin.etat is not None:
                _exiger(abs(a.solution.r - temoin.r), TOL_STATU_QUO, f"{ou}, E = {E!r}")
        p = pdl.plage(ref, levier)
        bornes = plage(STATU_QUO, pi, levier, False) + plage(STATU_QUO, pi, levier, True)
        for b, attendue in zip(bornes, (p.basse, p.haute, p.basse_taux, p.haute_taux), strict=True):
            _exiger(abs(b.valeur - attendue.valeur) if b.motif == attendue.motif else math.inf, TOL_STATU_QUO,
                    f"{ou}, borne {attendue.motif}")
    for pi in es.POINTS_PI:
        avant = pdl.grandeurs(a_l_effort(STATU_QUO, pi, "theta_G", 0.0).solution.etat)
        for libelle, levier, valeur in pdl.pas_unitaires(reference(pi)):
            _, attendu = pdl.sensibilite(reference(pi), levier, valeur)
            apres = pdl.grandeurs(arrivee(STATU_QUO, pi, levier, valeur).solution.etat)
            _exiger(max(abs(apres[k] - avant[k] - attendu[k]) for k in attendu), TOL_STATU_QUO,
                    f"statu quo, sensibilité {libelle}, π* = {pi!r}")


def _options_neutralisees() -> None:
    for conf in (Configuration("Dette-1", phi_b=0.0), Configuration("Dette-2", phi_b=0.0), Configuration(eps=0.0),
                 Configuration(alpha=0.0)):
        for pi, levier in CAS:
            for E in efforts(levier.nom, (-3.0, -1.0, 0.0, 1.0, 3.0)):
                _exiger(_ecart(a_l_effort(conf, pi, levier.nom, E), a_l_effort(STATU_QUO, pi, levier.nom, E)), TOL,
                        f"{conf.nom} neutralisée, π* = {pi!r}, {levier.nom}, E = {E!r}")


def _effort_nul() -> None:
    """r̄ est une racine de chaque configuration, sans rappel ni déplacement de ν ou de x. Une seconde racine n'est pas un
    défaut de l'outil : elle relève du critère 1."""
    for conf in CONFIGURATIONS:
        for pi in es.POINTS_PI:
            cad, ou = cadre(conf, pi, pi), f"{conf.nom}, π* = {pi!r}, E = 0"
            f = Fermeture(conf, cad, cad.ref.par, cad.ref.etat["theta_G"])
            r = min(f.racines()[0], key=lambda r: abs(r - cad.ref.par.rbar), default=math.inf)
            _exiger(abs(r - cad.ref.par.rbar), TOL, ou)
            s = f.solution(r)
            _exiger(max(abs(s.T_rap) / s.etat.PIB, abs(s.par.nu_H / cad.ref.par.nu_H - 1),
                        abs(s.par.pr_0 / cad.ref.par.pr_0 - 1)), TOL, f"{ou}, rappel, ν ou x")


def _capital_neutre() -> None:
    """« Capital » ne déplace ni r̂* ni les parts du PIB (§ 3.0.1.3)."""
    for conf in CONFIGURATIONS:
        if conf.alpha is None:
            continue
        for pi, levier in CAS:
            for E in efforts(levier.nom):
                _exiger(_ecart(a_l_effort(conf, pi, levier.nom, E),
                               a_l_effort(replace(conf, alpha=None), pi, levier.nom, E)), TOL_STATU_QUO,
                        f"{conf.nom} contre la même sans Capital, π* = {pi!r}, {levier.nom}, E = {E!r}")


def _regles_eprouvees() -> None:
    """Contre-épreuve A au centre, à chaque extrémité de la grille et sous les lectures F3 et F4."""
    for conf in CONFIGURATIONS:
        _exiger(critere_3(conf).residu, TOL, f"{conf.nom}, contre-épreuve A")
        autres = variantes(conf)
        autres += [("F3", replace(conf, b_constant=True))] if conf.forme == "Dette-3" else []
        autres += [("F4", replace(conf, tendanciel=True))] if conf.alpha is not None else []
        for libelle, autre in autres:
            for f, s in points_eprouves(fermetures_du_critere_3(autre))[1]:
                _exiger(residu_des_regles(f, s), TOL, f"{conf.nom}, {libelle}, contre-épreuve A")


CONTROLES = (_statu_quo_retrouve, _options_neutralisees, _effort_nul, _capital_neutre, _regles_eprouvees)


def controler() -> None:
    for controle in CONTROLES:
        controle()


# --- Sortie -------------------------------------------------------------------------


def _pct(x: float) -> str:
    return f"{_n(100 * x, 0)} %"


def _oui(tenu: bool) -> str:
    return "tenue" if tenu else "manquée"


def _ou_tiret(x: float | None, decimales: int, signe: bool = False) -> str:
    return "—" if x is None else _n(x, decimales, signe)


def _racines(dedans, dehors, aucun: str) -> str:
    """Racines ou pôles, en % par an, ceux hors du domaine avec leur motif."""
    return " ; ".join((*dict.fromkeys(_n(100 * r, 2) for r in dedans),
                       *dict.fromkeys(f"{_n(100 * r, 2)} ({MOTIF_LAMBDA_H})" for r in dehors))) or aucun


def _intervalle(pi: float, levier: str, bornes: tuple) -> str:
    return " ; ".join(f"{pdl._valeur(levier, b.valeur)} (E = {_n(effort(pi, levier, b.valeur), 2, True)}), {b.motif}"
                      for b in bornes)


def _plage(conf: Configuration, pi: float, levier, taux_positif: bool) -> str:
    bornes = plage(conf, pi, levier, taux_positif)
    if bornes is not None:
        return _intervalle(pi, levier.nom, bornes)
    ailleurs = [_intervalle(pi, levier.nom, i) for i in intervalles(conf, pi, levier, taux_positif)]
    return "référence refusée ; " + ("admis ailleurs : " + " / ".join(ailleurs) if ailleurs else "aucun intervalle admis")


def _pire(conf: Configuration) -> str:
    return _ou_tiret(pire_rapport(conf), 3)


def _section(titre: str, *corps: str) -> str:
    return "\n\n".join((f"## {titre}", *corps))


def mentions_du_taux(tenue: bool, taux_bas: float) -> list[str]:
    """Mentions du critère 1 (b), sur le plus bas taux directeur d'arrivée des efforts admis, par an."""
    return ((["dépend de #223"] if tenue and taux_bas < 0 else [])
            + (["hors de l'expérience relevée"] if taux_bas < TAUX_RELEVE else []))


def _critere_1() -> str:
    lignes, balayees = [], []
    for conf in CONFIGURATIONS:
        tenus, autres = tenu_1a(conf), tenu_1a(conf, lecture_F5=True)
        for pi, levier in CAS:
            nom, manques, extremes = levier.nom, [], []
            for sens in (-1, 1):
                if nom == "theta_Tr" and sens < 0:
                    continue
                manque = premier_effort(conf, pi, nom, sens, manque_1a)
                if manque is not None and (manque[0] != 0.0 or not manques):
                    manques.append(f"E = {_n(manque[0], 3, True)} : {manque[1]}")
                a = a_l_effort(conf, pi, nom, 5.0 * sens)
                extremes.append(f"{'+' if sens > 0 else '−'}5 : " + (
                    a.manque if a.solution is None
                    else f"r̂* = {_n(100 * a.solution.r, 2)}" + (f" ({a.manque})" if a.manque else "")))
            taux_bas = min((a.solution.etat.i_CB for a in (
                a_l_effort(conf, pi, nom, E) for E in efforts(nom, EFFORTS_DE_VERDICT)) if a.manque is None),
                default=0.0)
            mentions = mentions_du_taux(tenus[pi, nom], taux_bas)
            mentions += [f"F5 : autre lecture {_oui(autres[pi, nom])}"] if autres[pi, nom] != tenus[pi, nom] else []
            lignes.append((conf.nom, _pct(pi), levier.libelle, _oui(tenus[pi, nom]), " ; ".join(manques) or "—",
                           *(_plage(conf, pi, levier, taux) for taux in (False, True)), " ; ".join(extremes), " ; ".join(mentions) or "—"))
            if not conf.lineaire:
                points = [a_l_effort(conf, pi, nom, E) if E in efforts(nom, (*EFFORTS, 0.0)) else None
                          for E in sorted((*EFFORTS, 0.0))]
                poles = _racines(*(sorted(p for a in points if a is not None for p in getattr(a, champ))
                                   for champ in ("poles", "poles_hors_domaine")), "aucun")
                balayees.append((conf.nom, _pct(pi), levier.libelle,
                                 *("—" if a is None else _racines(a.racines, a.hors_domaine, "aucune") for a in points),
                                 poles))
    return _section(
        "1. Critère 1 : arrivée dans la plage d'usage",
        "(a) : pour tout E de −3 à +3 points de PIB (transferts : 0 à +3), arrivée unique, acceptée par le résolveur et par "
        "C51, |Δϱ_L| ≤ 10 points ; efforts au pas de 0,25, bissection au changement. Plage entière : domaine garanti non "
        "exigé. i_CB lu aux efforts admis de [−3 ; +3].",
        COMPTES_PROSPECTIFS,
        _tableau(("configuration", "π*", "levier", "(a)", "première condition manquée", "plage entière",
                  "plage où i_CB ≥ 0", "à E = ±5 (r̂* en %)", "mentions"), lignes),
        "Racines trouvées dans [−60 % ; 100 %] (r̂* en % par an), configurations dont la fermeture n'est pas linéaire en u. "
        "Pour les autres, la racine est unique ou absente à quelque taux que ce soit. Une racine ou un pôle hors "
        "du domaine ν λ_H < 1 ne compte pas.",
        _tableau(("configuration", "π*", "levier", *(f"E = {_n(E, 0, True)}" for E in sorted((*EFFORTS, 0.0))),
                  "pôles"), balayees))


def _critere_2() -> str:
    lignes = []
    a_I = es.Parametres().a_I
    for conf in CONFIGURATIONS:
        for pi in es.POINTS_PI:
            avant = pdl.grandeurs(pdl._etat(reference(pi).par, reference(pi).par.rbar, es.normes_de(reference(pi).etat)))
            for levier in ("theta_G", "tau_H"):
                for E in (1.0, -1.0):
                    d, debut = ecart_de_taux(conf, pi, levier, E), (conf.nom, _pct(pi), levier, _n(E, 0, True))
                    a = a_l_effort(conf, pi, levier, E)
                    if d is None:
                        lignes.append((*debut, *("—",) * 5, " ; ".join(a.motifs)))
                        continue
                    dette = pdl.grandeurs(a.solution.etat)["dette"] - avant["dette"]
                    pb = 100 * d / dette
                    mentions = ["signe contraire à E"] if d * E < 0 else []
                    mentions += ["même ordre que la source"] if 0 < pb <= PB_DE_LA_SOURCE else []
                    mentions += list(a.motifs)
                    lignes.append((*debut, _n(d, 3, True), _n(d / ecart_de_taux(STATU_QUO, pi, levier, E), 3),
                                   _n(d / a_I, 2, True), _n(dette, 2, True), _n(pb, 1), " ; ".join(mentions) or "—"))
    return _section(
        "2. Critère 2 : ampleur du taux réel neutre (mesure)",
        "Δr̂* en points ; niveau des prix : Δr̂*/a_I, en points de logarithme ; dette consolidée en points de PIB annuel ; "
        "pb : points de base de r̂* par point de dette, « même ordre que la source » jusqu'à 15.",
        _tableau(("configuration", "π*", "levier", "E", "Δr̂*", "rapport au statu quo", "Δr̂*/a_I", "Δ dette", "pb",
                  "mentions"), lignes),
        "Pire cas : plus grand rapport de |Δr̂*| au statu quo, E = ±1, θ_G et τ_H, trois cibles.",
        _tableau(("configuration", "pire cas", "arrivées comptées mais refusées"),
                 [(c.nom, _pire(c), "—" if pire_rapport(c) is None else refus_du_pire_rapport(c) or "—")
                  for c in CONFIGURATIONS]))


def _verdict_3a(c: Critere3) -> str:
    return _oui(c.tenu_a) + (" (λ_H × 2 : arrivée perdue)" if c.perte else "")


def _perte(conf: Configuration, pi: float, levier: str) -> str:
    """Premiers efforts où une arrivée est perdue avec λ_H × 2, dans chaque sens."""
    trouves = dict.fromkeys(premier_effort(conf, pi, levier, sens, perte_sous_lambda_H) for sens in (-1, 1))
    return " ; ".join(f"E = {_n(t[0], 3, True)}{t[1].removeprefix('arrivée perdue')}" for t in trouves if t) or "—"


def _critere_3() -> str:
    lignes, effets, pertes = [], [], []
    for conf in CONFIGURATIONS:
        c = critere_3(conf)
        lignes.append((conf.nom, _verdict_3a(c), str(c.points), f"{c.residu:.1e}".replace(".", ",").replace("-", "−"),
                       _oui(c.rang_plein), _n(c.D1, 4), _n(c.D2, 4), f"{_n(c.dtheta[0], 4)} à {_n(c.dtheta[1], 4)}",
                       _n(c.pente, 4), str(c.racines), c.mention_b))
        for libelle, variante in [("centre", conf), *variantes(conf)]:
            if conf.eps is not None:
                pertes.append((conf.nom, libelle, *(_perte(variante, pi, levier.nom) for pi, levier in CAS)))
            effets.append((conf.nom, libelle, *(_ou_tiret(ecart_de_taux(variante, PI_REF, levier, E), 3, True)
                                                for levier in ("theta_G", "tau_H") for E in (1.0, -1.0))))
    return _section(
        "3. Critère 3 : vitesses, histoire et rang",
        "(a) : chaque règle évaluée une fois aux arrivées publiées, à la table puis avec chacune des huit vitesses et chacun "
        "des gains a_I, a_π, β et ψ_ξ × 0,5 et × 2 ; aucun n'est une entrée du résolveur, mais sous « Taux » λ_H borne le "
        "domaine ν λ_H < 1 : l'exigence demande aussi que chaque arrivée de [−3 ; +3] y reste avec λ_H × 0,5 et × 2. "
        "(b) : D1′, D2 et dθ_G/dr̂* non nuls à chaque racine ; minimums, étendue et plus petite pente en valeur absolue "
        "(sans seuil) sur les arrivées publiées.",
        _tableau(("configuration", "(a)", "arrivées éprouvées", "plus grand résidu", "(b)", "D1′ min", "D2 min",
                  "dθ_G/dr̂*", "plus petite pente (valeur absolue)", "racines au plus", "mention (b)"), lignes),
        "(a), configurations avec « Taux » : premier effort où une arrivée est perdue avec λ_H × 2 (motif de refus de cette "
        "arrivée à la table, s'il y en a un). Le verdict se rend au centre.",
        _tableau(("configuration", "coefficient", *(f"{_pct(pi)}, {levier.nom}" for pi, levier in CAS)), pertes),
        "(c) Effet de la grille des coefficients sur Δr̂*, en points, à π* = 2 %.",
        _tableau(("configuration", "coefficient", "θ_G, E = +1", "θ_G, E = −1", "τ_H, E = +1", "τ_H, E = −1"), effets))


def _critere_4() -> str:
    lignes, parts = [], []
    for conf in CONFIGURATIONS:
        p = profil(conf)
        marche = [p[pi].solution for pi in (0.02, 0.03)]
        verdict = verdict_4a(conf)
        mentions = ["tenue par construction"] if verdict == _oui(True) and conf.forme in ("Dette-2", "Dette-3") else []
        mentions += [f"π* = {_pct(pi)} : {' ; '.join(a.motifs)}" for pi, a in p.items() if a.motifs]
        lignes.append((conf.nom, *("—" if a.solution is None else _n(100 * a.solution.r, 3) for a in p.values()),
                       _ou_tiret(etendue(conf), 3),
                       "—" if None in marche else _n(100 * (marche[1].r - marche[0].r), 3, True), verdict,
                       " / ".join(mentions) or "—"))
        allocations = {pi: es.allocations_alpha(a.solution.etat._asdict(), N) for pi, a in p.items()
                       if a.solution is not None}
        for q in ("C/PIB", "I^vol/y", "tu", "V_H/(n_a YD^HS)"):
            parts.append((conf.nom, q, *(_n(100 * allocations[pi][q], 2) if pi in allocations else "—"
                                         for pi in es.PROFIL_PI)))
    cibles = tuple(_pct(pi) for pi in es.PROFIL_PI)
    return _section(
        "4. Critère 4 : taux neutre et cible d'inflation",
        "r̄ en % par an, leviers, dépense et normes de l'état résolu à π* = 2 % ; (a) : étendue au plus celle du statu quo + "
        f"0,1 point, soit {_n(etendue(STATU_QUO) + 100 * MARGE_SUPERNEUTRALITE, 3)} point.",
        _tableau(("configuration", *cibles, "étendue", "de 2 à 3 %", "(a)", "mentions"), lignes),
        "Allocations aux mêmes arrivées, en % (V_H/(n_a YD^HS) : % d'une année de revenu).",
        _tableau(("configuration", "grandeur", *cibles), parts))


def mention_du_cout(y: float, C: float) -> str:
    """Mention du critère 7 après la partie, sur les écarts relatifs de y et de C^vol, en %."""
    recul = -min(y, C)
    return "coût réel présent" if recul >= 0.2 else "à peine visible" if recul >= 0.1 else "gratuit"


def _critere_7() -> str:
    lignes = []
    for conf in CONFIGURATIONS:
        for pi, levier in CAS:
            e, s = reference(pi).etat, a_l_effort(conf, pi, levier.nom, 1.0).solution
            if s is None:
                lignes.append((conf.nom, _pct(pi), levier.libelle, "—", "—", "sans arrivée unique"))
                continue
            y = 100 * (s.etat.y / e["y"] - 1)
            C = 100 * ((s.etat.C / s.etat.p) / (e["C"] / e["p"]) - 1)
            lignes.append((conf.nom, _pct(pi), levier.libelle, _n(y, 2, True), _n(C, 2, True), mention_du_cout(y, C)))
    return _section(
        "5. Critère 7 : coût réel à l'arrivée, relance E = +1 (mesure)",
        "Écarts relatifs à la référence, en %.",
        _tableau(("configuration", "π*", "levier", "y", "C^vol", "mention"), lignes))


def _resume(conf: Configuration) -> tuple[str, ...]:
    tenus = tenu_1a(conf)
    motifs = sorted({m for a in profil(conf).values() for m in a.motifs}) if etendue(conf) is not None else []
    d = ecart_de_taux(conf, PI_REF, "theta_G", 1.0)
    return (_oui(all(tenus.values())) + f" ({sum(tenus.values())}/{len(tenus)})",
            _ou_tiret(d, 3, True) + (" (signe contraire à E)" if d is not None and d < 0 else ""), _pire(conf),
            _ou_tiret(etendue(conf), 3), verdict_4a(conf) + (f" ({' ; '.join(motifs)})" if motifs else ""))


ENTETES_DU_RESUME = ("1 (a) (cas tenus)", "Δr̂*, θ_G, E = +1, 2 %", "pire cas du critère 2", "étendue de r̄", "4 (a)")


def _grille() -> str:
    lignes = [(conf.nom, libelle, *_resume(v)) for conf in CONFIGURATIONS
              for libelle, v in [("centre", conf), *variantes(conf)]]
    return _section(
        "6. Grille des coefficients : critères 1, 2 et 4",
        "Un coefficient à la fois, les autres au centre. Le verdict se rend au centre.",
        _tableau(("configuration", "coefficient", *ENTETES_DU_RESUME), lignes))


def _lectures() -> str:
    lignes, unicite, identiques = [], [], 0
    for conf in CONFIGURATIONS:
        lectures = []
        if conf.forme:
            lectures.append(("F1, rappel déduit de l'assiette", replace(conf, assiette_reduite=True)))
        if conf.forme == "Dette-3":
            lectures.append(("F3, b̄ constant", replace(conf, b_constant=True)))
        if conf.alpha is not None:
            lectures.append(("F4, potentiel tendanciel", replace(conf, tendanciel=True)))
        lignes += [(conf.nom, libelle, *_resume(v)) for libelle, v in lectures]
        if not conf.lineaire:
            for libelle, v in [("centre", conf), *variantes(conf)]:
                retenue, autre = tenu_1a(v), tenu_1a(v, lecture_F5=True)
                if retenue == autre:
                    identiques += 1
                else:
                    unicite.append((conf.nom, libelle, f"{sum(retenue.values())}/{len(CAS)}",
                                    f"{sum(autre.values())}/{len(CAS)}"))
    return _section(
        "7. Lectures secondaires, sans verdict",
        "F1, F3 et F4 : coefficients au centre ; « tenue » et « manquée » disent l'exigence sous cette lecture, sans verdict.",
        _tableau(("configuration", "lecture", *ENTETES_DU_RESUME), lignes),
        "F5 : cas de 1 (a) tenus selon le domaine où la racine doit être unique, ]−5 % ; 100 %] sans pôle (lecture retenue) "
        f"ou domaine garanti (autre lecture). Lignes identiques, non affichées : {identiques} ; lignes qui diffèrent : "
        f"{len(unicite)}.",
        *([_tableau(("configuration", "coefficient", "retenue", "autre"), unicite)] if unicite else []))


def _tri() -> str:
    exigences: dict[str, dict[str, tuple[bool, ...]]] = {}
    rapports: dict[str, dict[str, float | None]] = {}
    lignes = []
    for conf in CONFIGURATIONS:
        c = critere_3(conf)
        verdict_4 = verdict_4a(conf)
        verdicts = (all(tenu_1a(conf).values()), c.tenu_a, c.rang_plein, verdict_4 == _oui(True))
        exigences.setdefault(conf.famille, {})[conf.forme] = verdicts
        rapports.setdefault(conf.famille, {})[conf.forme] = pire_rapport(conf)
        lignes.append((conf.nom, _oui(verdicts[0]), _verdict_3a(c), _oui(verdicts[2]), verdict_4, _pire(conf),
                       "en lice" if all(verdicts) else "hors lice"))
    ordres = [(famille, " ; ".join(famille.replace("Dette", f) for f in lice) or "aucune",
               " ; ".join(famille.replace("Dette", f) for f in ordre) or "—")
              for famille, (lice, ordre) in trier(exigences, rapports).items()]
    return _section(
        "8. Tri après l'étape 1",
        "Exigences au centre des coefficients (fiche, § 3.0.3) ; une exigence non mesurable n'est pas tenue.",
        COMPTES_PROSPECTIFS,
        _tableau(("configuration", "1 (a)", "3 (a)", "3 (b)", "4 (a)", "pire cas du critère 2", "tri"), lignes),
        _tableau(("famille", "formes en lice", "ordre d'essai à l'étape 3"), ordres))


SECTIONS = (_critere_1, _critere_2, _critere_3, _critere_4, _critere_7, _grille, _lectures, _tri)


def _entete() -> str:
    return (
        "# Fermeture après un choc budgétaire permanent : arrivées des options (#317, étape 1)\n\n"
        "Fiche `docs/blocs/fermeture_budgetaire.md`, § 2 et § 3.0. Table T1, n_a = 12, ν_G = 1,15 ; un seul levier change, "
        "pour toujours. Effort E en points de PIB, relance si E > 0. Coefficients : "
        + " ; ".join(f"{SYMBOLES[nom]} = {_n(g[1], 3)} ({' ; '.join(_n(x, 3) for x in g)})" for nom, g in GRILLES.items())
        + ".\n\nEffort d'un point de PIB : " + " ; ".join(
            f"π* = {_pct(pi)}, θ_G × {_n(valeur_du_levier(pi, 'theta_G', 1.0), 7)}, τ_H "
            f"{_n(100 * (valeur_du_levier(pi, 'tau_H', 1.0) - valeur_du_levier(pi, 'tau_H', 0.0)), 7, True)} point, "
            f"θ_Tr {_n(100 * valeur_du_levier(pi, 'theta_Tr', 1.0), 7)} %" for pi in es.POINTS_PI) + ".")


def rendre() -> str:
    controler()
    return "\n\n".join((_entete(), *(section() for section in SECTIONS))) + "\n"


def main() -> int:
    sys.stdout.write(rendre())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

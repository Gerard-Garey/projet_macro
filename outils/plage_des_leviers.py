"""Plage admissible et sensibilité de long terme des leviers budgétaires (#299, constat CV-1).

**Objet.** Pour un changement permanent d'un seul levier budgétaire, le barème τ_H, la dépense publique θ_G
(multiplicateur de sa valeur de référence) ou les transferts θ_Tr : (a) la plage admissible du levier, où l'arrivée
existe, est acceptée par le résolveur et reste dans le domaine déclaré C51, avec le motif de chaque borne ; (b) la
plage où, de plus, le taux directeur d'arrivée est positif ou nul ; (c) la variation de l'état d'arrivée pour un pas
unitaire du levier ; (d) l'arrivée à des points d'illustration, sans seuil ; (e) la décomposition du mouvement de la
dette consolidée. Aucune trajectoire n'est calculée : l'existence d'un état d'arrivée ne dit ni que le moteur
l'atteint, ni en combien de tours.

**Configuration.** Celle d'`outils/etat_stationnaire.py` : table T1, n_a = 12, ν_G = `NU_G_RETENU`, r̄ = 1 %,
couverture intégrale des intérêts (φ = 1), π* ∈ `POINTS_PI`. À chaque π*, la référence est l'état initial
résolu ; sa dépense θ_G et sa norme ϱ̄_L sont ensuite tenues, le taux de référence de E4 garde r̄ (lecture A),
et le taux réel neutre d'arrivée r̂* est la racine de θ_G(r̂*) = θ_G tenue. L'état est toujours calculé par le
résolveur en forme fermée `nations.scenarios.stationnaire`, ses refus par `relever_conditions`.

**« Aucune racine » est établi pour tout r̂*, non sur un intervalle.** Sous φ = 1 et τ_F = 0, la couverture
(i_CB − i^ref) D_c annule le taux directeur dans le revenu des ménages : r̂* n'entre dans la fermeture que par
u = exp(−ζ Δϱ), rapport du capital d'arrivée au capital de référence (S2), et linéairement :
θ_G = α + β u, α et β ne dépendant que des autres paramètres. u décrit ]0 ; +∞[ quand r̂* décrit les réels. Donc, pour
β ≠ 0 : une racine et une seule si (θ_G tenue − α)/β > 0, aucune, à quelque taux que ce soit, sinon ;
r̂* = r̄ − ln(u)/ζ. Le cas « aucune racine » est celui où l'équilibre demanderait un capital nul ou négatif. La
linéarité est contrôlée par les tests sur le résolveur, et chaque racine par son résidu (`TOL_F`). Le balayage de
[−60 % ; 100 %] d'`outils/etat_stationnaire.py` (`resoudre_alpha`) est l'autre route : sa fin est publiée à part, ligne
« r̂* = 100 % (fin du balayage) », car il ne voit pas une racine supérieure à 100 %. À l'approche de la borne « aucune
racine », r̂* croît sans limite ; le refus D2 du résolveur (i_CB ≥ n_a Γ̄/ν_G, plus de 1 000 % par an, soit u < 1e−30)
la précède en toute rigueur, d'un écart très inférieur à `LARGEUR_BORNE`.

**Motifs.** « aucune racine » (ci-dessus) ; première condition violée du résolveur, dans son ordre (ici, dette brute
B < 0) ; « condition C51 », r̂* ≤ −5 %, domaine déclaré (`sec:finances_publiques-conditions`) et non fin des états d'arrivée :
sous φ = 1 la racine est unique et, à π* = 10 %, seul cas où C51 ferme la plage, l'arrivée existe au-delà jusqu'au
seuil B = 0 publié à part ;
« domaine du levier », borne de définition (0 ≤ τ_H < 1, θ_G ≥ 0, θ_Tr ≥ 0).

**Recherche.** Chaque seuil est encadré depuis la référence sur la grille du levier (`LEVIERS`), puis réduit par
bissection à `LARGEUR_BORNE` (en unité du levier) ; la valeur publiée est arrondie au plus proche. L'absence d'une
seconde plage admissible est contrôlée sur la même grille, jusqu'à `fin_de_grille` ; au-delà, pour θ_G et θ_Tr, elle
suit de la linéarité (α ne dépend pas de θ_G et décroît linéairement en θ_Tr, β n'en dépend pas).

**Forme fermée de r̂* dans la plage (d).** r̂* = r̄ − (1/ζ) ln[(x_max − x)/(x_max − x_réf)], x_max étant la borne
« aucune racine » du levier x. Elle suit de u = (θ_G tenue − α)/β : exacte pour θ_G et θ_Tr, où β est constant et le
numérateur linéaire en x ; approchée pour τ_H, dont β dépend. À mi-chemin de x_max, r̂* a donc monté de ln 2/ζ pour
θ_G et θ_Tr.

**Dette (e).** Au socle (E^CB = 0, B_H = 0, C42), D_c = V_H − (L − D_F) + E^Bk : richesse des ménages, moins crédit net
des entreprises, plus fonds propres de la banque. Les parts rapportent chaque terme signé au mouvement de D_c.

**Commande** : `uv run python outils/plage_des_leviers.py`. Code de sortie 0 ; un contrôle non tenu lève
`HorsDomaine` ou `ControleNonTenu` (code 1). La sortie ne contient ni date, ni durée, ni version.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path

from nations.scenarios import stationnaire as resolveur

RACINE = Path(__file__).resolve().parents[1]

LARGEUR_BORNE = 1e-10  # largeur finale de la bissection, en unité du levier (fraction ou multiplicateur)
BORNE_C51 = -0.05  # r̂* > −5 % par an (condition C51)
FIN_DU_BALAYAGE = 1.00  # borne haute de `racines_balayage` d'`etat_stationnaire.py`, par an

AUCUNE_RACINE = "aucune racine"
MOTIF_C51 = "condition C51 (r̂* ≤ −5 %)"
MOTIF_DOMAINE = "domaine du levier"
MOTIFS_DU_RESOLVEUR = {"B": "dette publique brute négative (B < 0)"}  # autres conditions : leur identifiant


class ControleNonTenu(RuntimeError):
    """Un contrôle numérique de l'outil n'est pas tenu : aucune valeur n'est publiée."""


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


es = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py")


@dataclass(frozen=True)
class Levier:
    """Un levier : valeur de référence, borne basse de son domaine, grille de recherche."""

    nom: str
    libelle: str
    reference: float
    pas_de_grille: float
    fin_de_grille: float  # exclue


LEVIERS = (
    Levier("tau_H", "barème τ_H", es.Parametres().tau_H, 0.005, 1.0),
    Levier("theta_G", "dépense θ_G, multiplicateur", 1.0, 0.01, 3.0),
    Levier("theta_Tr", "transferts θ_Tr", es.Parametres().theta_Tr, 0.005, 1.0),
)


@dataclass(frozen=True)
class Reference:
    """État initial résolu à π*, dont θ_G et la norme ϱ̄_L sont tenues après le changement de levier."""

    par: object  # `etat_stationnaire.Parametres`
    etat: dict[str, float]


@dataclass(frozen=True)
class Arrivee:
    """État d'arrivée d'une valeur de levier. `etat` est None sans racine ; `motifs` est vide si l'état est admis."""

    u: float  # rapport du capital d'arrivée au capital de référence, sans dimension (≤ 0 : aucune racine)
    r: float  # r̂*, par an (NaN sans racine)
    etat: resolveur.EtatStationnaire | None
    motifs: tuple[str, ...]


def reference(pi: float) -> Reference:
    par = replace(es.Parametres(), pi_cible=pi, n_a=12, nu_G=es.NU_G_RETENU, phi=1.0)
    es.controler_domaine(par)
    return Reference(par, es.etat_stationnaire(par))


def parametres(ref: Reference, levier: str, valeur: float) -> tuple[object, float]:
    """Paramètres et part de la dépense publique tenue, pour une valeur du levier ; refus hors de son domaine."""
    if levier == "theta_G":
        if not valeur >= 0:
            raise es.HorsDomaine(f"theta_G × {valeur!r} : multiplicateur ≥ 0 attendu")
        return ref.par, valeur * ref.etat["theta_G"]
    par = replace(ref.par, **{levier: valeur})
    es.controler_domaine(par)
    return par, ref.etat["theta_G"]


def _etat(par, r: float, rho_bar_L: float) -> resolveur.EtatStationnaire:
    return resolveur.etat_stationnaire(es.entrees_stationnaires(par), r, rho_bar_L)


def coefficients(par, rho_bar_L: float) -> tuple[float, float]:
    """(α, β) de θ_G = α + β u, en part de la production potentielle, lus en u = 1 et u = 2 ; φ = 1 et τ_F = 0
    seulement (l'impôt des entreprises porte sur des intérêts que la couverture ne compense pas)."""
    if par.phi != 1.0:
        raise es.HorsDomaine(f"phi = {par.phi!r} : la fermeture n'est linéaire en u que sous φ = 1 et τ_F = 0")
    if par.tau_F != 0.0:
        raise es.HorsDomaine(f"tau_F = {par.tau_F!r} : la fermeture n'est linéaire en u que sous φ = 1 et τ_F = 0")
    en_1 = _etat(par, taux_neutre(par, 1.0), rho_bar_L).theta_G
    en_2 = _etat(par, taux_neutre(par, 2.0), rho_bar_L).theta_G
    return 2 * en_1 - en_2, en_2 - en_1


def taux_neutre(par, u: float) -> float:
    """r̂* pour un rapport de capital u : Δϱ = r̂* − r̄ à π* donné, d'où r̂* = r̄ − ln(u)/ζ."""
    return par.rbar - math.log(u) / par.zeta


def arrivee(ref: Reference, levier: str, valeur: float) -> Arrivee:
    par, theta = parametres(ref, levier, valeur)
    rho_bar_L = ref.etat["rho_L"]
    alpha, beta = coefficients(par, rho_bar_L)
    if beta == 0.0:
        raise ControleNonTenu(f"{levier} = {valeur!r} : β = 0, la fermeture ne détermine pas r̂*")
    u = (theta - alpha) / beta
    if not u > 0:
        return Arrivee(u, math.nan, None, (AUCUNE_RACINE,))
    r = taux_neutre(par, u)
    etat = _etat(par, r, rho_bar_L)
    if not abs(etat.theta_G - theta) <= es.TOL_F:
        raise ControleNonTenu(f"{levier} = {valeur!r} : résidu de la fermeture {etat.theta_G - theta!r}")
    violees = [c.identifiant for c in resolveur.relever_conditions(etat)]
    motifs = tuple(MOTIFS_DU_RESOLVEUR.get(nom, f"condition {nom} du résolveur") for nom in violees[:1])
    if not r > BORNE_C51:
        motifs += (MOTIF_C51,)
    return Arrivee(u, r, etat, motifs)


# --- Recherche des seuils -------------------------------------------------------


def grille(levier: Levier) -> list[float]:
    """Grille du domaine, de 0 à `fin_de_grille` exclue ; elle contient la valeur de référence."""
    nombre = round(levier.fin_de_grille / levier.pas_de_grille)
    return [k * levier.fin_de_grille / nombre for k in range(nombre)]


def seuil(ref: Reference, levier: Levier, sens: int, tenu) -> float | None:
    """Première valeur du levier, depuis la référence dans le sens `sens` (±1), où `tenu(arrivée)` cesse ; None si
    `tenu` est vrai jusqu'au bout de la grille. Milieu d'un intervalle de largeur ≤ `LARGEUR_BORNE`."""
    if not tenu(arrivee(ref, levier.nom, levier.reference)):
        raise ControleNonTenu(f"{levier.nom}, π* = {ref.par.pi_cible!r} : propriété fausse à la référence")
    dedans = levier.reference
    points = sorted((x for x in grille(levier) if (x - dedans) * sens > 0), reverse=sens < 0)
    for dehors in points:
        if not tenu(arrivee(ref, levier.nom, dehors)):
            break
        dedans = dehors
    else:
        return None
    while abs(dehors - dedans) > LARGEUR_BORNE:
        milieu = (dedans + dehors) / 2
        if tenu(arrivee(ref, levier.nom, milieu)):
            dedans = milieu
        else:
            dehors = milieu
    return (dedans + dehors) / 2


SEUILS = (  # (libellé, propriété tenue avant le seuil)
    (AUCUNE_RACINE, lambda a: a.etat is not None),
    ("r̂* = 100 % (fin du balayage)", lambda a: a.etat is not None and a.r <= FIN_DU_BALAYAGE),
    ("taux directeur nul", lambda a: a.etat is None or a.etat.i_CB >= 0),
    (MOTIFS_DU_RESOLVEUR["B"], lambda a: a.etat is None or a.etat.B >= 0),
    (MOTIF_C51, lambda a: a.etat is None or a.r > BORNE_C51),
)


@dataclass(frozen=True)
class Borne:
    valeur: float
    motif: str


@dataclass(frozen=True)
class Plage:
    """Plage admissible d'un levier à π* donné, plage à taux directeur ≥ 0 et seuils rencontrés."""

    pi: float
    levier: Levier
    basse: Borne
    haute: Borne
    basse_taux: Borne
    haute_taux: Borne
    seuils: tuple[tuple[str, float, Arrivee], ...]  # (libellé, valeur, arrivée au seuil)


def _borne(ref: Reference, levier: Levier, sens: int, taux_positif: bool) -> Borne:
    def tenu(a: Arrivee) -> bool:
        return not a.motifs and (not taux_positif or a.etat.i_CB >= 0)

    valeur = seuil(ref, levier, sens, tenu)
    if valeur is None:
        if sens > 0:
            raise ControleNonTenu(f"{levier.nom} : plage admissible jusqu'à la fin de la grille")
        return Borne(0.0, MOTIF_DOMAINE)
    au_dela = arrivee(ref, levier.nom, valeur + sens * LARGEUR_BORNE)
    return Borne(valeur, " ; ".join(au_dela.motifs) if au_dela.motifs else "taux directeur négatif")


def plage(ref: Reference, levier: Levier) -> Plage:
    basse, haute = (_borne(ref, levier, sens, False) for sens in (-1, 1))
    basse_taux, haute_taux = (_borne(ref, levier, sens, True) for sens in (-1, 1))
    hors = [x for x in grille(levier) if not basse.valeur <= x <= haute.valeur
            and not arrivee(ref, levier.nom, x).motifs]
    if hors:
        raise ControleNonTenu(f"{levier.nom}, π* = {ref.par.pi_cible!r} : valeurs admises hors de la plage {hors!r}")
    releves = []
    for libelle, tenu in SEUILS:
        for sens in (-1, 1):
            valeur = seuil(ref, levier, sens, tenu)
            if valeur is not None:
                releves.append((libelle, valeur, arrivee(ref, levier.nom, valeur)))
    releves.sort(key=lambda s: s[1])
    return Plage(ref.par.pi_cible, levier, basse, haute, basse_taux, haute_taux, tuple(releves))


# --- Sensibilité de long terme ----------------------------------------------------


def grandeurs(etat: resolveur.EtatStationnaire, n: int = 12) -> dict[str, float]:
    """Taux en % par an ; dette consolidée en % du PIB annuel (n_a fois le PIB du pas), à l'ouverture ; flux et
    déficit en % du PIB du pas. Le déficit d'arrivée est le flux qui tient la dette constante, n_a γ̄ × dette."""
    dette = 100 * etat.D_c / (n * etat.PIB)
    return {
        "r": 100 * etat.r_neutre, "i_CB": 100 * etat.i_CB, "dette": dette, "I": 100 * etat.I / etat.PIB,
        "C": 100 * etat.C / etat.PIB, "G": 100 * etat.G / etat.PIB, "deficit": n * etat.gam * dette,
    }


def formule_fermee(ref: Reference, levier: Levier, valeur: float, x_max: float) -> float:
    """r̂* = r̄ − (1/ζ) ln[(x_max − x)/(x_max − x_réf)], par an ; NaN si x n'est pas du côté de la référence. Exacte pour
    θ_G et θ_Tr, approchée pour τ_H."""
    rapport = (x_max - valeur) / (x_max - levier.reference)
    return ref.par.rbar - math.log(rapport) / ref.par.zeta if rapport > 0 else math.nan


# Points d'illustration du tableau (d), sans seuil : aucun n'est une limite d'usage.
POINTS_D_ILLUSTRATION: dict[str, tuple[float, ...]] = {
    "tau_H": (0.27, 0.26, 0.24, 0.23, 0.22, 0.21),
    "theta_G": (0.90, 0.95, 1.05, 1.10, 1.15),
    "theta_Tr": (0.01, 0.02, 0.03, 0.04),
}


def decomposition_dette(etat: resolveur.EtatStationnaire, n: int = 12) -> dict[str, float]:
    """Termes signés de D_c = V_H − (L − D_F) + E^Bk, et D_c, en % du PIB annuel."""
    annuel = n * etat.PIB / 100
    return {"V_H": etat.V_H / annuel, "credit_net": -(etat.L - etat.D_F) / annuel, "E_Bk": etat.E_Bk / annuel,
            "dette": etat.D_c / annuel}


def pas_unitaires(ref: Reference) -> tuple[tuple[str, str, float], ...]:
    """(libellé, levier, valeur) : un point de barème, 1 % de dépense, un point de production potentielle de dépense
    et de transferts. Le pas de −1 point de transferts sort du domaine (θ_Tr = 0 à la référence)."""
    theta = ref.etat["theta_G"]
    return (
        ("τ_H − 1 point", "tau_H", ref.par.tau_H - 0.01), ("τ_H + 1 point", "tau_H", ref.par.tau_H + 0.01),
        ("θ_G × 1,01", "theta_G", 1.01), ("θ_G × 0,99", "theta_G", 0.99),
        ("θ_G + 1 point", "theta_G", 1 + 0.01 / theta), ("θ_G − 1 point", "theta_G", 1 - 0.01 / theta),
        ("θ_Tr + 1 point", "theta_Tr", ref.par.theta_Tr + 0.01),
    )


def sensibilite(ref: Reference, levier: str, valeur: float) -> tuple[Arrivee, dict[str, float] | None]:
    """Arrivée, et variation de chaque grandeur entre la référence et l'arrivée (None sans racine)."""
    a = arrivee(ref, levier, valeur)
    if a.etat is None:
        return a, None
    avant = grandeurs(_etat(ref.par, ref.par.rbar, ref.etat["rho_L"]))
    apres = grandeurs(a.etat)
    return a, {nom: apres[nom] - avant[nom] for nom in avant}


# --- Sortie -----------------------------------------------------------------------


def _n(x: float, decimales: int, signe: bool = False) -> str:
    """Nombre à virgule décimale, sans zéro négatif."""
    x = round(x, decimales) + 0.0
    return f"{x:{'+' if signe else ''}.{decimales}f}".replace(".", ",").replace("-", "−")


def _valeur(levier: str, valeur: float) -> str:
    return f"× {_n(valeur, 4)}" if levier == "theta_G" else f"{_n(100 * valeur, 3)} %"


def _tableau(entetes: tuple[str, ...], lignes: list[tuple[str, ...]]) -> str:
    return "\n".join("| " + " | ".join(ligne) + " |"
                     for ligne in (entetes, tuple("---" for _ in entetes), *lignes))


def rendre() -> str:
    references = [reference(pi) for pi in es.POINTS_PI]
    plages = [plage(ref, levier) for ref in references for levier in LEVIERS]
    blocs = [
        "Leviers budgétaires : plage admissible et sensibilité de long terme (#299)",
        "Configuration : table T1, n_a = 12, ν_G = " + _n(es.NU_G_RETENU, 2)
        + ", r̄ = 1 %, φ = 1 ; un seul levier change, pour toujours ; θ_G et norme ϱ̄_L de l'état initial résolu tenues.\n"
        f"Bornes par bissection, largeur {LARGEUR_BORNE:g} en unité du levier ; grille d'encadrement : "
        "τ_H 0,5 point sur [0 ; 100 %[, θ_G 0,01 sur [0 ; 3[, θ_Tr 0,5 point sur [0 ; 100 %[.\n"
        "« aucune racine » vaut pour tout r̂* (θ_G = α + β u, u = K d'arrivée/K de référence ; il faudrait u ≤ 0), "
        "non pour le seul balayage de [−60 % ; 100 %].",
        "Référence : " + " ; ".join(
            f"π* = {_n(100 * ref.par.pi_cible, 0)} % : θ_G = {_n(100 * ref.etat['theta_G'], 4)} % de la production "
            f"potentielle, i_CB = {_n(100 * ref.etat['i_CB'], 2)} %" for ref in references),
    ]
    lignes = []
    for p in plages:
        nom = p.levier.nom
        lignes.append((f"{_n(100 * p.pi, 0)} %", p.levier.libelle, _valeur(nom, p.levier.reference),
                       _valeur(nom, p.basse.valeur), p.basse.motif, _valeur(nom, p.haute.valeur), p.haute.motif,
                       _valeur(nom, p.basse_taux.valeur), p.basse_taux.motif,
                       _valeur(nom, p.haute_taux.valeur), p.haute_taux.motif))
    blocs.append("(a) Plage admissible : arrivée existante, acceptée par le résolveur, dans le domaine déclaré C51 ; "
                 "(b) plage où, de plus, le taux directeur d'arrivée est ≥ 0\n"
                 + _tableau(("π*", "levier", "référence", "(a) borne basse", "motif", "(a) borne haute", "motif",
                             "(b) borne basse", "motif", "(b) borne haute", "motif"), lignes))
    lignes = []
    for p in plages:
        for libelle, valeur, a in p.seuils:
            debut = (f"{_n(100 * p.pi, 0)} %", p.levier.libelle, _valeur(p.levier.nom, valeur), libelle)
            if libelle == AUCUNE_RACINE:  # r̂* n'a pas de limite finie : l'état n'y est pas publié
                lignes.append((*debut, "→ +∞", "→ +∞", "—", "—", "→ 0"))
                continue
            g = grandeurs(a.etat)
            brute = 100 * a.etat.B / (12 * a.etat.PIB)
            lignes.append((*debut, _n(g["r"], 3), _n(g["i_CB"], 3), _n(g["dette"], 2), _n(brute, 2), _n(g["I"], 2)))
    blocs.append("Seuils rencontrés depuis la référence, dans l'ordre du levier, et état d'arrivée au seuil "
                 "(taux en % par an ; dettes en % du PIB annuel ; I en % du PIB)\n"
                 + _tableau(("π*", "levier", "valeur", "seuil", "r̂*", "i_CB", "dette consolidée", "dette brute", "I"),
                            lignes))
    lignes = []
    for ref in references:
        g = grandeurs(_etat(ref.par, ref.par.rbar, ref.etat["rho_L"]))
        pi = f"{_n(100 * ref.par.pi_cible, 0)} %"
        lignes.append((pi, "référence (niveau)", _n(g["r"], 4), _n(g["i_CB"], 4),
                       *(_n(g[k], 2) for k in ("dette", "I", "C", "G", "deficit")), "—", "—"))
        for libelle, levier, valeur in pas_unitaires(ref):
            a, d = sensibilite(ref, levier, valeur)
            if d is None:
                lignes.append((pi, libelle, *("—",) * 8, AUCUNE_RACINE))
                continue
            lignes.append((pi, libelle, _n(d["r"], 4, True), _n(d["i_CB"], 4, True),
                           *(_n(d[k], 2, True) for k in ("dette", "I", "C", "G", "deficit")),
                           _n(100 * d["r"] / d["dette"], 1),
                           " ; ".join(a.motifs) if a.motifs else "admis"))
    blocs.append("(c) Sensibilité de long terme : écart de l'arrivée à la référence pour un pas unitaire du levier\n"
                 "(taux en points ; dette consolidée en points de PIB annuel ; I, C, G et déficit d'arrivée en points de "
                 "PIB ; « point » de θ_G et de θ_Tr : point de production potentielle ; pb : points de base de r̂*)\n"
                 + _tableau(("π*", "pas", "r̂*", "i_CB", "dette", "I", "C", "G", "déficit", "pb par point de dette",
                             "état"), lignes))
    lignes = []
    for p in plages:
        ref, levier = references[es.POINTS_PI.index(p.pi)], p.levier
        x_max = next(valeur for libelle, valeur, _ in p.seuils if libelle == AUCUNE_RACINE)
        points = [("", x) for x in POINTS_D_ILLUSTRATION[levier.nom]]
        for note, x in (*points, (" (mi-chemin)", (levier.reference + x_max) / 2)):
            a = arrivee(ref, levier.nom, x)
            debut = (f"{_n(100 * p.pi, 0)} %", levier.libelle, _valeur(levier.nom, x) + note)
            if a.etat is None:
                lignes.append((*debut, *("—",) * 5, AUCUNE_RACINE))
                continue
            g = grandeurs(a.etat)
            lignes.append((*debut, _n(g["r"], 2), _n(100 * formule_fermee(ref, levier, x, x_max), 2),
                           *(_n(g[k], 2) for k in ("i_CB", "dette", "I")),
                           " ; ".join(a.motifs) if a.motifs else "admis"))
    zeta = es.Parametres().zeta
    blocs.append("(d) Arrivée à des points d'illustration, sans seuil "
                 "(taux en % par an ; dette consolidée en % du PIB annuel ; I en % du PIB)\n"
                 "Forme fermée : r̂* = r̄ − (1/ζ) ln[(x_max − x)/(x_max − x_réf)], x_max borne « aucune racine » ; exacte "
                 "pour θ_G et θ_Tr, approchée pour τ_H ; à mi-chemin de x_max, hausse de ln 2/ζ = "
                 f"{_n(100 * math.log(2) / zeta, 2)} points pour θ_G et θ_Tr\n"
                 + _tableau(("π*", "levier", "valeur", "r̂*", "r̂*, forme fermée", "i_CB", "dette", "I", "état"), lignes))
    lignes = []
    for ref in references:
        avant = decomposition_dette(_etat(ref.par, ref.par.rbar, ref.etat["rho_L"]))
        pi = f"{_n(100 * ref.par.pi_cible, 0)} %"
        lignes.append((pi, "référence (niveau)", *(_n(avant[k], 2) for k in avant), "—", "—", "—"))
        for libelle, levier, valeur in pas_unitaires(ref):
            a = arrivee(ref, levier, valeur)
            if a.etat is None:
                lignes.append((pi, libelle, *("—",) * 7))
                continue
            apres = decomposition_dette(a.etat)
            d = {k: apres[k] - avant[k] for k in avant}
            lignes.append((pi, libelle, *(_n(d[k], 2, True) for k in d),
                           *(f"{_n(100 * d[k] / d['dette'], 0)} %" for k in ("V_H", "credit_net", "E_Bk"))))
    blocs.append("(e) Mouvement de la dette consolidée : ΔD_c = ΔV_H − Δ(L − D_F) + ΔE^Bk, en points de PIB annuel, et "
                 "part de chaque terme dans ΔD_c\n"
                 + _tableau(("π*", "pas", "ΔV_H", "−Δ(L − D_F)", "ΔE^Bk", "ΔD_c", "part de V_H",
                             "part du crédit net", "part de E^Bk"), lignes))
    return "\n\n".join(blocs) + "\n"


def main() -> int:
    sys.stdout.write(rendre())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

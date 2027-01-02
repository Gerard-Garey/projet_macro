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
résolu ; sa dépense θ_G et ses normes ϱ̄_L et ϱ̄_D sont ensuite tenues, le taux de référence de E4 garde r̄
(lecture A), et le taux réel neutre d'arrivée r̂* est la racine de θ_G(r̂*) = θ_G tenue. La richesse d'arrivée des
ménages vaut ν_H e^{η_D(ϱ_D − ϱ̄_D)} années de revenu (#340, décision M54) ; l'impôt des ménages comprend le rappel
de dette, vers la dette visée b̄ de la cible, qu'aucun levier ne déplace (#338, décision M53). L'état est toujours calculé par le
résolveur en forme fermée `nations.scenarios.stationnaire`, ses refus par `relever_conditions`.

**Racine cherchée jusqu'à r̂* = 100 %.** Sous η_D > 0, θ_G(r̂*) n'est plus affine en u (paragraphe suivant) : la
richesse d'arrivée monte avec le taux, et θ_G croît avec r̂*. Sans rappel de dette, elle tendrait vers l'infini au pôle
D1 = 0 ; avec lui (#338), elle reste bornée, à environ six fois la référence par la dépense, et c'est la condition D1 > 0 du
résolveur, pôle sans rappel, qui refuse l'état (au-delà de r̂* ≈ 190 % à π* = 0 et 2 %, avant à 10 %). Une racine existe donc
au-delà de 100 %, à un taux de plus en plus élevé. La recherche s'arrête à la fin du balayage, règle en vigueur d'une fermeture non affine (fiche `docs/blocs/fermeture_budgetaire.md`, § 3.0.4, F5) :
« r̂* > 100 % » est la borne d'une recherche, non la fin des états d'arrivée. Elle n'a de sens ni économique ni pour le
joueur (à π* = 2 % et r̂* = 100 %, atteint par la dépense, l'impôt des ménages dépasse sept fois le PIB) : c'est une mesure annexe. La
croissance de θ_G sur [−60 % ; 100 %], donc l'unicité, tient tant que la croissance réelle dépasse le rendement réel
après impôt des ménages (`marge_d_unicite` d'`outils/etat_stationnaire.py`, exigée à chaque recherche) ; les tests la
contrôlent. Le **coefficient de richesse** des ménages à l'arrivée,
(λ_H/n_a) e^{−η_D(ϱ_D − ϱ̄_D)} + ν_H λ_H π^{∗,pas} − γ^e, positif au chargement, s'annule à un taux plus bas à
π* = 10 % : son zéro est publié comme seuil, sans fermer la plage.

**Plage d'usage** (décision du mainteneur du 30/12/2026, #340) : celle du domaine garanti de l'investissement,
|Δϱ_L| ≤ 10 points par an (`DOMAINE_GARANTI`), soit r̂* ≤ 11 %, à l'intérieur des arrivées admises. Tableaux (a) et (b).

**À η_D = 0, « aucune racine » est établi pour tout r̂*, non sur un intervalle** (statu quo des fiches T2 et T3, qui
composent cet outil). Sous φ = 1 et τ_F = 0, la couverture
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

**Motifs.** « r̂* > 100 % » et, à η_D = 0, « aucune racine » (ci-dessus) ; première condition violée du résolveur, dans son
ordre, sous son identifiant ; « condition C51 », r̂* ≤ −5 %, domaine déclaré (`sec:finances_publiques-conditions`) et non fin
des états d'arrivée : sous φ = 1 la racine est unique et, là où C51 ferme la plage, l'arrivée existe au-delà jusqu'au seuil
« fin des arrivées », publié à part avec la condition du résolveur qui y cède ;
« domaine du levier », borne de définition (0 ≤ τ_H < 1, θ_G ≥ 0, θ_Tr ≥ 0).

**Dette éteinte** (décisions M57 et P748, #148). Là où la dette consolidée tombe sous l'opposé de l'encaisse visée, l'État
n'a plus de titres et garde l'excédent au compte du Trésor : B = 0, l'arrivée existe et la dette consolidée dit l'épargne.
Ce n'est ni un refus ni une borne ; le seuil « dette publique éteinte » est publié.

**Recherche.** Chaque seuil est encadré depuis la référence sur la grille du levier (`LEVIERS`), puis réduit par
bissection à `LARGEUR_BORNE` (en unité du levier) ; la valeur publiée est arrondie au plus proche. L'absence d'une
seconde plage admissible est contrôlée sur la même grille, jusqu'à `fin_de_grille`.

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

AUCUNE_RACINE = "aucune racine"  # à η_D = 0 seulement : pour tout r̂*
DEBUT_DU_BALAYAGE = -0.60  # par an
MOTIF_FIN = "r̂* > 100 % (fin de la recherche)"
MOTIF_C51 = "condition C51 (r̂* ≤ −5 %)"
MOTIF_GARANTI = "domaine garanti (Δϱ_L hors de ±10 points)"
MOTIF_DOMAINE = "domaine du levier"
DETTE_ETEINTE = "dette publique éteinte (B = 0)"  # seuil, non un refus (M57, P748)
FIN_DES_ARRIVEES = "fin des arrivées"  # la condition du résolveur qui cède est ajoutée au libellé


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
    """État initial résolu à π*, dont θ_G et les normes ϱ̄_L et ϱ̄_D sont tenues après le changement de levier."""

    par: object  # `etat_stationnaire.Parametres`
    etat: dict[str, float]


@dataclass(frozen=True)
class Arrivee:
    """État d'arrivée d'une valeur de levier. `etat` est None sans racine ; `motifs` est vide si l'état est admis."""

    u: float  # rapport du capital d'arrivée au capital de référence, sans dimension (≤ 0 : aucune racine ; NaN : hors recherche)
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


def _etat(par, r: float, normes: dict[str, float]) -> resolveur.EtatStationnaire:
    """État résolu à r̂* = r ; `normes` : ϱ̄_L et ϱ̄_D de l'état initial, tenues (`es.normes_de`)."""
    return resolveur.etat_stationnaire(es.entrees_stationnaires(par), r, **normes, b_bar=es.dette_visee(par))


def coefficients(par, normes: dict[str, float]) -> tuple[float, float]:
    """(α, β) de θ_G = α + β u, en part de la production potentielle, lus en u = 1 et u = 2 ; η_D = 0, φ = 1 et τ_F = 0
    seulement (l'impôt des entreprises porte sur des intérêts que la couverture ne compense pas)."""
    if par.eta_D != 0.0:
        raise es.HorsDomaine(f"eta_D = {par.eta_D!r} : la fermeture n'est linéaire en u que sous η_D = 0")
    if par.phi != 1.0:
        raise es.HorsDomaine(f"phi = {par.phi!r} : la fermeture n'est linéaire en u que sous φ = 1 et τ_F = 0")
    if par.tau_F != 0.0:
        raise es.HorsDomaine(f"tau_F = {par.tau_F!r} : la fermeture n'est linéaire en u que sous φ = 1 et τ_F = 0")
    en_1 = _etat(par, taux_neutre(par, 1.0), normes).theta_G
    en_2 = _etat(par, taux_neutre(par, 2.0), normes).theta_G
    return 2 * en_1 - en_2, en_2 - en_1


def taux_neutre(par, u: float) -> float:
    """r̂* pour un rapport de capital u : Δϱ = r̂* − r̄ à π* donné, d'où r̂* = r̄ − ln(u)/ζ."""
    return par.rbar - math.log(u) / par.zeta


def racine(par, theta: float, normes: dict[str, float]) -> float | None:
    """r̂* de [−60 % ; 100 %] où θ_G(r̂*) = `theta`, par bissection jusqu'à deux flottants voisins (θ_G y croît) ; None si
    θ_G(100 %) reste sous `theta`. Refus si la croissance de θ_G, donc l'unicité, n'est pas acquise."""
    if not (marge := es.marge_d_unicite(par)) > 0:
        raise ControleNonTenu(f"croissance réelle sous le rendement réel après impôt ({marge!r} par pas) : racine non unique")
    entrees, b_bar = es.entrees_stationnaires(par), es.dette_visee(par)

    def theta_G(r):
        return resolveur.etat_stationnaire(entrees, r, **normes, b_bar=b_bar).theta_G

    bas, haut = DEBUT_DU_BALAYAGE, FIN_DU_BALAYAGE
    if theta_G(haut) < theta:
        return None
    if theta_G(bas) > theta:
        raise ControleNonTenu(f"θ_G = {theta!r} : racine sous {DEBUT_DU_BALAYAGE!r}, hors de la recherche")
    while bas < (milieu := (bas + haut) / 2) < haut:
        if theta_G(milieu) < theta:
            bas = milieu
        else:
            haut = milieu
    return haut


def motif_du_resolveur(identifiant: str) -> str:
    """Motif publié d'une condition d'existence violée, sous son identifiant."""
    return f"condition {identifiant} du résolveur"


def arrivee(ref: Reference, levier: str, valeur: float) -> Arrivee:
    par, theta = parametres(ref, levier, valeur)
    normes = es.normes_de(ref.etat)
    if par.eta_D == 0.0:
        alpha, beta = coefficients(par, normes)
        if beta == 0.0:
            raise ControleNonTenu(f"{levier} = {valeur!r} : β = 0, la fermeture ne détermine pas r̂*")
        u = (theta - alpha) / beta
        if not u > 0:
            return Arrivee(u, math.nan, None, (AUCUNE_RACINE,))
        r = taux_neutre(par, u)
    else:
        r = racine(par, theta, normes)
        if r is None:
            return Arrivee(math.nan, math.nan, None, (MOTIF_FIN,))
        u = math.exp(-par.zeta * (r - par.rbar))
    etat = _etat(par, r, normes)
    if not abs(etat.theta_G - theta) <= es.TOL_F:
        raise ControleNonTenu(f"{levier} = {valeur!r} : résidu de la fermeture {etat.theta_G - theta!r}")
    violees = [c.identifiant for c in resolveur.relever_conditions(etat)]
    motifs = tuple(motif_du_resolveur(nom) for nom in violees[:1])
    if not r > BORNE_C51:
        motifs += (MOTIF_C51,)
    return Arrivee(u, r, etat, motifs)


def garantie(a: Arrivee) -> bool:
    """L'arrivée est dans le domaine garanti de l'investissement, |Δϱ_L| ≤ 10 points."""
    return a.etat is not None and abs(a.etat.d_rho) <= es.DOMAINE_GARANTI


def mention(a: Arrivee) -> str:
    """État publié d'une arrivée : ses motifs de refus, sinon la sortie du domaine garanti, sinon « admis »."""
    return " ; ".join(a.motifs) or ("admis" if garantie(a) else MOTIF_GARANTI)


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


def coefficient_de_richesse(par, etat: resolveur.EtatStationnaire) -> float:
    """Coefficient de Ṽ_H dans C^règle à l'arrivée (H3, H4), par pas ; positif au chargement des tables, où ϱ_D = ϱ̄_D."""
    return (par.lambda_H / par.n_a * math.exp(-par.eta_D * (etat.rho_D - etat.rho_bar_D))
            + par.nu_H * par.lambda_H * etat.pis - etat.gam)


SEUILS = (  # (libellé, propriété tenue avant le seuil)
    (AUCUNE_RACINE, lambda a: a.motifs != (AUCUNE_RACINE,)),
    ("r̂* = 100 % (fin du balayage)", lambda a: a.etat is not None and a.r <= FIN_DU_BALAYAGE),
    ("bord du domaine garanti (Δϱ_L = ±10 points)", garantie),
    ("taux directeur nul", lambda a: a.etat is None or a.etat.i_CB >= 0),
    (DETTE_ETEINTE, lambda a: a.etat is None or a.etat.B > 0),
    (MOTIF_C51, lambda a: a.etat is None or a.r > BORNE_C51),
    (FIN_DES_ARRIVEES, lambda a: a.etat is None or not resolveur.relever_conditions(a.etat)),
)


@dataclass(frozen=True)
class Borne:
    valeur: float
    motif: str


@dataclass(frozen=True)
class Plage:
    """Plage d'un levier à π* donné : usage (domaine garanti), recherche (toute arrivée admise), chacune aussi à taux
    directeur ≥ 0 ; seuils rencontrés."""

    pi: float
    levier: Levier
    basse: Borne
    haute: Borne
    basse_taux: Borne
    haute_taux: Borne
    usage: tuple[Borne, Borne]  # (basse, haute)
    usage_taux: tuple[Borne, Borne]
    seuils: tuple[tuple[str, float, Arrivee], ...]  # (libellé, valeur, arrivée au seuil)


def _borne(ref: Reference, levier: Levier, sens: int, taux_positif: bool, usage: bool) -> Borne:
    def tenu(a: Arrivee) -> bool:
        return not a.motifs and (not taux_positif or a.etat.i_CB >= 0) and (not usage or garantie(a))

    valeur = seuil(ref, levier, sens, tenu)
    if valeur is None:
        if sens > 0:
            raise ControleNonTenu(f"{levier.nom} : plage admissible jusqu'à la fin de la grille")
        return Borne(0.0, MOTIF_DOMAINE)
    au_dela = arrivee(ref, levier.nom, valeur + sens * LARGEUR_BORNE)
    if usage and not au_dela.motifs and not garantie(au_dela):
        return Borne(valeur, MOTIF_GARANTI)
    return Borne(valeur, " ; ".join(au_dela.motifs) if au_dela.motifs else "taux directeur négatif")


def plage(ref: Reference, levier: Levier) -> Plage:
    (basse, haute), (basse_taux, haute_taux), usage, usage_taux = (
        tuple(_borne(ref, levier, sens, taux_positif, usage) for sens in (-1, 1))
        for usage in (False, True) for taux_positif in (False, True))
    hors = [x for x in grille(levier) if not basse.valeur <= x <= haute.valeur
            and not arrivee(ref, levier.nom, x).motifs]
    if hors:
        raise ControleNonTenu(f"{levier.nom}, π* = {ref.par.pi_cible!r} : valeurs admises hors de la plage {hors!r}")
    releves = []
    seuils = (*SEUILS, ("coefficient de richesse des ménages nul",
                        lambda a: a.etat is None or coefficient_de_richesse(ref.par, a.etat) > 0))
    for libelle, tenu in seuils:
        for sens in (-1, 1):
            valeur = seuil(ref, levier, sens, tenu)
            if valeur is not None:
                a = arrivee(ref, levier.nom, valeur)
                if a.motifs == (MOTIF_FIN,):  # milieu de la bissection juste au-delà de 100 % : état du côté admis
                    a = arrivee(ref, levier.nom, valeur - sens * LARGEUR_BORNE)
                if libelle == FIN_DES_ARRIVEES:
                    au_dela = arrivee(ref, levier.nom, valeur + sens * LARGEUR_BORNE)
                    libelle = f"{libelle} ({au_dela.motifs[0]})"
                releves.append((libelle, valeur, a))
    releves.sort(key=lambda s: s[1])
    return Plage(ref.par.pi_cible, levier, basse, haute, basse_taux, haute_taux, usage, usage_taux, tuple(releves))


# --- Sensibilité de long terme ----------------------------------------------------


def grandeurs(etat: resolveur.EtatStationnaire, n: int = 12) -> dict[str, float]:
    """Taux en % par an ; dette consolidée en % du PIB annuel (n_a fois le PIB du pas), à l'ouverture ; flux et
    déficit en % du PIB du pas. Le déficit d'arrivée est le flux qui tient la dette constante, n_a γ̄ × dette."""
    dette = 100 * etat.D_c / (n * etat.PIB)
    return {
        "r": 100 * etat.r_neutre, "i_CB": 100 * etat.i_CB, "dette": dette, "I": 100 * etat.I / etat.PIB,
        "C": 100 * etat.C / etat.PIB, "G": 100 * etat.G / etat.PIB, "deficit": n * etat.gam * dette,
    }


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
    avant = grandeurs(_etat(ref.par, ref.par.rbar, es.normes_de(ref.etat)))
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


def calculer_plages() -> list[Plage]:
    """Plages dans l'ordre publié, cible puis levier."""
    return [plage(reference(pi), levier) for pi in es.POINTS_PI for levier in LEVIERS]


def rendre(plages: list[Plage] | None = None) -> str:
    """Texte publié ; `plages` : rendues par `calculer_plages`, recalculées par défaut."""
    references = [reference(pi) for pi in es.POINTS_PI]
    plages = calculer_plages() if plages is None else plages
    blocs = [
        "Leviers budgétaires : plage admissible et sensibilité de long terme (#299)",
        "Configuration : table T1, n_a = 12, ν_G = " + _n(es.NU_G_RETENU, 2)
        + ", r̄ = 1 %, φ = 1 ; η_D = " + _n(es.Parametres().eta_D, 1) + " ; un seul levier change, pour toujours ; θ_G et normes "
        "ϱ̄_L et ϱ̄_D de l'état initial résolu tenues.\n"
        f"Bornes par bissection, largeur {LARGEUR_BORNE:g} en unité du levier ; grille d'encadrement : "
        "τ_H 0,5 point sur [0 ; 100 %[, θ_G 0,01 sur [0 ; 3[, θ_Tr 0,5 point sur [0 ; 100 %[.\n"
        "Plage d'usage : domaine garanti de l'investissement, |Δϱ_L| ≤ 10 points (r̂* ≤ 11 %). « r̂* > 100 % » est la "
        "borne de la recherche, non la fin des états d'arrivée : une racine existe au-delà.",
        "Référence : " + " ; ".join(
            f"π* = {_n(100 * ref.par.pi_cible, 0)} % : θ_G = {_n(100 * ref.etat['theta_G'], 4)} % de la production "
            f"potentielle, i_CB = {_n(100 * ref.etat['i_CB'], 2)} %" for ref in references),
    ]
    lignes = []
    for p in plages:
        nom = p.levier.nom
        lignes.append((f"{_n(100 * p.pi, 0)} %", p.levier.libelle, _valeur(nom, p.levier.reference),
                       *(x for b in (*p.usage, *p.usage_taux) for x in (_valeur(nom, b.valeur), b.motif))))
    blocs.append("(a) Plage d'usage : arrivée existante, acceptée par le résolveur, dans le domaine déclaré C51 et dans le "
                 "domaine garanti ; (b) plage où, de plus, le taux directeur d'arrivée est ≥ 0\n"
                 + _tableau(("π*", "levier", "référence", "(a) borne basse", "motif", "(a) borne haute", "motif",
                             "(b) borne basse", "motif", "(b) borne haute", "motif"), lignes))
    lignes = [(f"{_n(100 * p.pi, 0)} %", p.levier.libelle,
               *(x for b in (p.basse, p.haute) for x in (_valeur(p.levier.nom, b.valeur), b.motif))) for p in plages]
    blocs.append("(a bis) Mesure annexe, non une plage d'usage : recherche élargie à toute arrivée admise jusqu'à r̂* = 100 %, "
                 "hors du domaine garanti\n"
                 + _tableau(("π*", "levier", "borne basse", "motif", "borne haute", "motif"), lignes))
    lignes = []
    for p in plages:
        for libelle, valeur, a in p.seuils:
            debut = (f"{_n(100 * p.pi, 0)} %", p.levier.libelle, _valeur(p.levier.nom, valeur), libelle)
            g = grandeurs(a.etat)
            brute = 100 * a.etat.B / (12 * a.etat.PIB)
            lignes.append((*debut, _n(g["r"], 3), _n(g["i_CB"], 3), _n(g["dette"], 2), _n(brute, 2), _n(g["I"], 2)))
    blocs.append("Seuils rencontrés depuis la référence, dans l'ordre du levier, et état d'arrivée au seuil "
                 "(taux en % par an ; dettes en % du PIB annuel ; I en % du PIB)\n"
                 + _tableau(("π*", "levier", "valeur", "seuil", "r̂*", "i_CB", "dette consolidée", "dette brute", "I"),
                            lignes))
    lignes = []
    for ref in references:
        g = grandeurs(_etat(ref.par, ref.par.rbar, es.normes_de(ref.etat)))
        pi = f"{_n(100 * ref.par.pi_cible, 0)} %"
        lignes.append((pi, "référence (niveau)", _n(g["r"], 4), _n(g["i_CB"], 4),
                       *(_n(g[k], 2) for k in ("dette", "I", "C", "G", "deficit")), "—", "—"))
        for libelle, levier, valeur in pas_unitaires(ref):
            a, d = sensibilite(ref, levier, valeur)
            if d is None:
                lignes.append((pi, libelle, *("—",) * 8, a.motifs[0]))
                continue
            lignes.append((pi, libelle, _n(d["r"], 4, True), _n(d["i_CB"], 4, True),
                           *(_n(d[k], 2, True) for k in ("dette", "I", "C", "G", "deficit")),
                           _n(100 * d["r"] / d["dette"], 1), mention(a)))
    blocs.append("(c) Sensibilité de long terme : écart de l'arrivée à la référence pour un pas unitaire du levier\n"
                 "(taux en points ; dette consolidée en points de PIB annuel ; I, C, G et déficit d'arrivée en points de "
                 "PIB ; « point » de θ_G et de θ_Tr : point de production potentielle ; pb : points de base de r̂*)\n"
                 + _tableau(("π*", "pas", "r̂*", "i_CB", "dette consolidée", "I", "C", "G", "déficit", "pb par point de dette",
                             "état"), lignes))
    lignes = []
    for p in plages:
        ref, levier = references[es.POINTS_PI.index(p.pi)], p.levier
        for x in POINTS_D_ILLUSTRATION[levier.nom]:
            a = arrivee(ref, levier.nom, x)
            debut = (f"{_n(100 * p.pi, 0)} %", levier.libelle, _valeur(levier.nom, x))
            if a.etat is None:
                lignes.append((*debut, *("—",) * 4, a.motifs[0]))
                continue
            g = grandeurs(a.etat)
            lignes.append((*debut, *(_n(g[k], 2) for k in ("r", "i_CB", "dette", "I")), mention(a)))
    blocs.append("(d) Arrivée à des points d'illustration, sans seuil "
                 "(taux en % par an ; dette consolidée en % du PIB annuel ; I en % du PIB)\n"
                 + _tableau(("π*", "levier", "valeur", "r̂*", "i_CB", "dette consolidée", "I", "état"), lignes))
    lignes = []
    for ref in references:
        avant = decomposition_dette(_etat(ref.par, ref.par.rbar, es.normes_de(ref.etat)))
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

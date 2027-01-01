"""Fermeture après un choc budgétaire permanent : stabilité et trajectoires des options (#317, étapes 2 à 4).

**Objet.** Pour huit configurations de la fiche `docs/blocs/fermeture_budgetaire.md` (§ 3.0.3, point 6), dont les quatre
qui portent « Capital » sous les deux formes de T3 (point F8), les mesures des critères 1 (b) sur trajectoire, 5, 6, 7
dans la partie, 8 et 9 du § 2, puis la robustesse des critères 1 et 2 et le décompte du critère 10. L'outil publie, il
n'interprète pas. Aucune configuration n'étant en lice après l'étape 1, l'étape 3 est une **simple mesure**.

**Principe.** Le moteur est inchangé : les équations au pas des options sont les sous-classes de blocs d'
`outils/blocs_des_options.py`, assemblées sur le socle complet (table T1, ν_G = 1,15, état initial résolu, φ = 1). Les
arrivées, les conversions d'effort et le gain statique viennent d'`outils/fermeture_budgetaire.py` ; la linéarisation,
d'`outils/linearisation.py` sur la grille du critère S1 (J3).

**Conventions.** Tour n = pas n − 1 ; une grandeur se lit au pas où elle se forme (D-348). Un levier change au tour 1.
Écart au contrôle apparié : mêmes blocs, même état, sans choc, même longueur ; en points pour un taux ou une part, en %
pour un volume. Un choc non injecté est refusé (`ControleNonTenu`). Un arrêt du moteur ou du noyau termine la
trajectoire : le pas et le motif sont publiés, les lectures postérieures sont « non mesurable », jamais prolongées.

**Contrôles d'arrêt** (`controler`) : statu quo contre les valeurs publiées (rayons du critère S1 (J3), arrivée de S2,
P_36, taux tenu de E-8b), options neutralisées égales au statu quo à 1e−12, état résolu point fixe d'un pas à 1e−12. Un
seul manque lève `ControleNonTenu` et rien n'est publié.

**Lecture refusée.** Une racine déclarée que `lire_rayon` n'attribue pas (`RacineNonAttribuable`, P428, #243) rend la
lecture sans verdict : elle est publiée avec son motif et fait du critère 5 (a) un « non mesurable », sauf si une lecture
rendue suffit à le manquer. Au statu quo, ou au centre des coefficients sur la table T1, elle arrête l'outil, comme tout
autre refus de la linéarisation.

**Commande** : `uv run python outils/fermeture_trajectoires.py`, sans argument. Code de sortie 0, ou 1 sur un
contrôle non tenu. La sortie ne contient ni date, ni durée ; le coût mesuré par pays-pas, qui dépend de la
machine, va sur la sortie d'erreur, avec l'empreinte SHA-256 brute de la sortie, comparable sur une même machine.
"""

from __future__ import annotations

import hashlib
import importlib.util
import math
import statistics
import sys
import time
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import numpy as np

from nations.assemblage import socle as assemblage
from nations.moteur import ordonnanceur as ordo
from nations.moteur.diagnostics import ArretMoteur
from nations.moteur.parametres import varier
from nations.moteur.phases import PHASES
from nations.noyau import catalogue
from nations.noyau.diagnostics import ArretNoyau
from nations.noyau.grand_livre import ClotureDePhase
from nations.observation.observateur import FinDePas, ObservateurNul

OUTILS = Path(__file__).resolve().parent


def _charger(nom: str):
    """Outil voisin, chargé par son chemin ; un module de même nom venu d'ailleurs est refusé."""
    chemin = OUTILS / f"{nom}.py"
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


fb = _charger("fermeture_budgetaire")
blocs_des_options = _charger("blocs_des_options")
tac = _charger("trajectoires_apres_choc")
ControleNonTenu, _n, _tableau, _section, _oui, _pct = (
    fb.ControleNonTenu, fb._n, fb._tableau, fb._section, fb._oui, fb._pct)

N = 12  # pas par an
PI = 0.02  # cible des trajectoires
CIBLES = (0.0, 0.02, 0.10)
H = 720  # pas des trajectoires longues
TOURS = (12, 60, 120)
FIN_DE_PARTIE = 120
DUREE = 12  # tours d'un choc temporaire (critère 8)
RETOUR = 36  # dernier tour du choix défait
DEMI_VIES = 20  # critère 5 (b)
LEVIERS = ("theta_G", "tau_H")
SYMBOLES = {"theta_G": "θ_G", "tau_H": "τ_H"}
TOL = 1e-12

# Seuils des critères (fiche, § 2) ; points ou %, comme publiés.
SEUIL_ARRIVEE = 1e-3  # 5 (b), relatif, dénominateur plancher de `trajectoires_apres_choc.ecart_relatif`
PRODUCTION_MIN = {"theta_G": 0.45, "tau_H": 0.1}  # 6 (a), %
MARGE_GLISSEMENT = 0.1  # 6 (a), point
RESORBEE, BANDE = 0.2, 1.0  # 6 (b), point
SEUIL_VOLUME, SEUIL_INFLATION = 0.2, 0.2  # 7, % et point
REPERE_R = (0.5, 2.0)  # 8
P3_PRODUCTION, P3_GLISSEMENT, P3_PLAFOND = 0.2, 0.1, 4.3  # critère 15 de la fiche 8 : %, point, %
BUDGET_MS = 52 / 12  # 9, par pays-pas

NON_MESURABLE = "non mesurable"


# --- Configurations et modules du banc ----------------------------------------------


@dataclass(frozen=True)
class Essai:
    """Configuration de l'étape 1 et forme de T3 (F8), sans objet sans « Capital »."""

    conf: object  # `fermeture_budgetaire.Configuration`
    salaire_tendanciel: bool = False

    @property
    def nom(self) -> str:
        return self.conf.nom + (" (T3 tendancielle)" if self.salaire_tendanciel else "")


NOMS = ("Statu quo", "Taux", "Capital", "Taux + Capital", "Dette-2", "Dette-2 + Taux", "Dette-2 + Capital",
        "Dette-2 + Taux + Capital")
ESSAIS = tuple(Essai(conf, tendanciel) for nom in NOMS for conf in fb.CONFIGURATIONS if conf.nom == nom
               for tendanciel in ((False, True) if conf.alpha is not None else (False,)))
STATU_QUO = Essai(fb.STATU_QUO)


@lru_cache(maxsize=None)
def modules():
    return tac.ml().modules()


@lru_cache(maxsize=None)
def branche(pi: float, facteurs: tuple = ()):
    """Branche du critère S1 (J3) : paramètres × facteurs, état initial résolu, activité contrôlée ; tables du statu quo de
    la fiche, η_D = 0 (#340) et φ_b = 0 (#338)."""
    return modules().rs.construire(pi, {**fb.TABLE_DU_STATU_QUO, **tac.ml().valeurs_absolues(facteurs)})


def assembler(essai: Essai, pi: float, tables, bloc_8=None):
    """Ordonnanceur du socle, blocs de l'essai et paramètres que sa configuration fixe : η_D des ménages, φ_b de l'État."""
    table = essai.conf.table
    tables = replace(tables, menages=varier(tables.menages, eta_D=table["eta_D"]),
                     finances_publiques=varier(tables.finances_publiques, phi_b=table["phi_b"]))
    blocs = blocs_des_options.blocs_de_l_option(assemblage, essai.conf, fb.cadre(essai.conf, pi, pi),
                                                salaire_tendanciel=essai.salaire_tendanciel)
    if bloc_8 is not None:
        blocs = tuple(bloc_8 if b.declaration.radical == "banque_centrale" else b for b in blocs)
    return ordo.assembler(PHASES, blocs, tables, assemblage.ENTREES_DU_SOCLE)


# --- Trajectoires -------------------------------------------------------------------


class Releve:
    """Observateur : séries par pas, lignes exécutées et plus grand résidu relatif d'identité des phases 1 à 8."""

    def __init__(self, etat, tau_H: float) -> None:
        self.series: dict[str, list[float]] = {}
        self.lignes: set[str] = set()
        self.residu = 0.0
        self.tau_H = tau_H
        self._etat, self._montants = etat, {}

    def relever(self, e) -> None:
        if type(e) is ClotureDePhase:
            for ligne, termes in e.montants:
                self.lignes.add(ligne)
                self._montants[ligne] = sum(x for _, x in termes)
            if e.phase != "9":
                self.residu = max(self.residu, *(abs(x) for _, _, x in e.rapports), 0.0)
        elif type(e) is FinDePas:
            v, g, o, s = dict(e.variables_du_pas), dict(e.grandeurs_ouverture), self._etat, e.etat
            q = self._montants
            PIB = q["1"] + q["2"] + q["3"] + q["4"]
            assiette = g["Gamma_e"] * o.Y_HS_m1  # assiette du barème au pas, Γ^e Y^HS_{t−1}
            T_rap = v["T_H"] - self.tau_H * assiette - v["T_cou"]
            valeurs = {
                "glissement": s.registre_prix[0] / s.registre_prix[N] - 1, "i_CB": v["i_CB"], "i_regle": v["i_regle"],
                "r_hat": s.r_hat_etoile, "p": v["p"], "y": v["y"], "C_vol": v["C_vol"], "I_vol": v["I_vol"],
                "K_vol": s.K_vol, "K/y": o.K_vol / (N * v["y"]), "tu": v["tu"],
                "dette": (o.B_H + o.B_Bk + o.Res - o.L_CB) / (N * PIB), "B": s.B_H + s.B_Bk + s.B_CB,
                "T_cou": v["T_cou"] / PIB, "T_rap": T_rap / PIB, "auto": (v["T_cou"] + T_rap) / PIB,
                "bareme": (v["T_cou"] + T_rap) / assiette, "d_rho": v["varrho_L"] - o.varrho_bar_L,
                "C": q["1"] / PIB, "G": q["2"] / PIB, "I": q["3"] / PIB, "G_vise": v["G_vise"], "T_H": v["T_H"],
                "PIB": PIB,
            }
            for nom, x in valeurs.items():
                self.series.setdefault(nom, []).append(x)
            self._etat, self._montants = s, {}


@dataclass(frozen=True)
class Trajectoire:
    nb_pas: int
    arret: Exception | None
    series: dict[str, np.ndarray] = field(compare=False)
    lignes: frozenset[str]
    residu: float

    @property
    def executes(self) -> int:
        return len(self.series.get("y", ()))

    @property
    def refus(self) -> str:
        """Pas et motif de l'arrêt, « » si la trajectoire est complète."""
        return "" if self.arret is None else (
            f"arrêt au pas {self.executes} (tour {self.executes + 1}), {type(self.arret).__name__} : "
            + " ".join(str(self.arret).split()).replace("|", "/"))

    def au_tour(self, nom: str, tour: int) -> float | None:
        return float(self.series[nom][tour - 1]) if tour <= self.executes else None


def _exiger_ecart_de_taux(series, ecarts) -> None:
    """i_CB = i^règle + écart décidé, au bit, à chaque tour exécuté : le levier a agi, puis il a été retiré."""
    lus = zip(series.get("i_CB", ()), series.get("i_regle", ()), ecarts)
    for tour, (i_CB, i_regle, attendu) in enumerate(lus, 1):
        if i_CB != i_regle + attendu:
            raise ControleNonTenu(f"écart de taux non injecté au tour {tour} : i_CB − i^règle = {i_CB - i_regle!r}, "
                                  f"{attendu!r} décidé")


def derouler(segments, etat, nb_pas: int, observer=None) -> Trajectoire:
    """`nb_pas` pas depuis `etat`. `segments` : (premier pas, ordonnanceur, écart du taux directeur à la prescription), par pas
    croissant ; l'écart, levier `ecart_taux` (par an, taux de flux), tient jusqu'au segment suivant. Il est contrôlé à chaque
    tour, sauf s'il est nul partout : un taux tenu n'est pas la prescription. `observer` : observateur qui hérite de `Releve`
    et relève d'autres séries ; `Releve` par défaut, lu à l'appel (`lecture_inflation.py` le remplace)."""
    debuts = {debut: (o, ecart) for debut, o, ecart in segments}
    releve = (observer or Releve)(etat, debuts[0][0].parametres.finances_publiques.tau_H)
    ecarts, arret = [], None
    try:
        for t in range(nb_pas):
            if t in debuts:
                ordonnanceur, ecart = debuts[t]
                releve.tau_H = ordonnanceur.parametres.finances_publiques.tau_H
                entrees = assemblage.entrees_du_tour(ecart_taux=ecart)
            ecarts.append(ecart)
            etat = ordo.executer_pas(etat, entrees, ordonnanceur, releve)
    except (ArretNoyau, ArretMoteur) as exc:
        arret = exc
    if any(ecarts):
        _exiger_ecart_de_taux(releve.series, ecarts)
    return Trajectoire(nb_pas, arret, {nom: np.array(x) for nom, x in releve.series.items()}, frozenset(releve.lignes),
                       releve.residu)


def tables_du_levier(levier: str, E: float):
    """Tables où un seul levier a changé, pour un effort E en points de PIB, à π* = 2 %."""
    tables = branche(PI).ordonnanceur.parametres
    fp, valeur = tables.finances_publiques, fb.valeur_du_levier(PI, levier, E)
    return replace(tables, finances_publiques=varier(
        fp, **{levier: fp.theta_G * valeur if levier == "theta_G" else valeur}))


@lru_cache(maxsize=None)
def demi_vie(essai: Essai) -> float:
    """Demi-vie de la racine dominante au centre, π* = 2 %, pire des deux régimes ; en tours."""
    return max(lecture.demi_vie for lecture in lire(essai, PI).lectures.values())


def horizon(essai: Essai) -> int:
    return max(H, math.ceil(DEMI_VIES * demi_vie(essai)))


@lru_cache(maxsize=None)
def controle(essai: Essai) -> Trajectoire:
    """Trajectoire sans choc, aussi longue que la plus longue des trajectoires appariées."""
    b = branche(PI)
    return derouler(((0, assembler(essai, PI, b.ordonnanceur.parametres), 0.0),), b.etat, horizon(essai))


def _exiger_injection(essai: Essai, choc: Trajectoire, nom: str, attendu: float, quoi: str, temoin=None) -> None:
    """Le choc a eu lieu dès le tour 1, et il a l'ampleur déclarée."""
    if temoin is None:
        temoin = controle(essai).au_tour(nom, 1)
    lu = choc.au_tour(nom, 1)
    if lu is None or not abs(lu - temoin - attendu) <= TOL * max(abs(temoin), abs(attendu)):
        raise ControleNonTenu(f"{essai.nom}, {quoi} : choc non injecté, {nom} = {lu!r} contre {temoin!r} sans choc")


@lru_cache(maxsize=None)
def permanent(essai: Essai, levier: str, E: float, fin: int | None = None) -> Trajectoire:
    """Effort E par `levier` dès le tour 1, pour toujours ou jusqu'au tour `fin` compris."""
    b, o = branche(PI), assembler(essai, PI, tables_du_levier(levier, E))
    segments = [(0, o, 0.0)]
    if fin is not None:
        segments.append((fin, assembler(essai, PI, b.ordonnanceur.parametres), 0.0))
    nb_pas = FIN_DE_PARTIE if fin is not None else horizon(essai) if (levier, abs(E)) == ("theta_G", 1.0) else H
    choc = derouler(segments, b.etat, nb_pas)
    quoi, avant = f"{SYMBOLES[levier]}, E = {E!r}", controle(essai)
    if levier == "theta_G":
        attendu = (fb.valeur_du_levier(PI, levier, E) - 1) * avant.au_tour("G_vise", 1)
        _exiger_injection(essai, choc, "G_vise", attendu, quoi)
    else:
        e = fb.reference(PI).etat  # le premier tour lit l'assiette de l'état résolu
        attendu = (fb.valeur_du_levier(PI, levier, E) - fb.valeur_du_levier(PI, levier, 0.0)) * e["Y_HS"]
        _exiger_injection(essai, choc, "T_H", attendu, quoi)
    return choc


@lru_cache(maxsize=None)
def hausse_de_taux(essai: Essai, tenue: bool) -> Trajectoire:
    """Critère 15 de la fiche 8 : (A) taux décidé un point au-dessus de sa prescription aux tours 1 à 12, action intégrale
    non réinitialisée ; (B), `tenue`, taux exogène un point au-dessus de sa valeur stationnaire pendant 120 tours."""
    b = branche(PI)
    tables, point = b.ordonnanceur.parametres, modules().sc.HAUSSE_DE_TAUX
    if tenue:
        choc = derouler(((0, a_taux_tenu(essai, point), 0.0),), b.etat, FIN_DE_PARTIE)
    else:
        o = assembler(essai, PI, tables)
        choc = derouler(((0, o, point), (DUREE, o, 0.0)), b.etat, FIN_DE_PARTIE)
    _exiger_injection(essai, choc, "i_CB", point, "hausse de taux")
    return choc


def a_taux_tenu(essai: Essai, ecart: float):
    """Ordonnanceur où i_CB est tenu à sa valeur stationnaire + `ecart`, BC2 hors de la boucle (banc de E-8b)."""
    b, t78 = branche(PI), modules().t78
    taux = tac.i_cb_0(b) + ecart
    return assembler(essai, PI, b.ordonnanceur.parametres,
                     t78.bloc_8_a_taux_tenu(lambda i_regle: taux, t78._taux_neutre_inchange))


# --- Lectures -----------------------------------------------------------------------

VOLUMES = ("p", "y", "C_vol", "I_vol", "K_vol")


def ecart(essai: Essai, choc: Trajectoire, nom: str, tour: int) -> float | None:
    """Écart au contrôle apparié au tour n : en % pour un volume ou le prix, en points sinon ; None après un arrêt."""
    x, x0 = choc.au_tour(nom, tour), controle(essai).au_tour(nom, tour)
    if x is None or x0 is None:
        return None
    return 100 * (x / x0 - 1) if nom in VOLUMES else 100 * (x - x0)


def ecarts(essai: Essai, choc: Trajectoire, nom: str, debut: int, fin: int) -> list[float] | None:
    """Écarts des tours `debut` à `fin` compris ; None si la trajectoire s'arrête avant."""
    if fin > min(choc.executes, controle(essai).executes):
        return None
    return [ecart(essai, choc, nom, tour) for tour in range(debut, fin + 1)]


def cumul(essai: Essai, choc: Trajectoire, nom: str, fin: int) -> float | None:
    """Écart relatif des sommes des tours 1 à `fin`, en %."""
    if fin > min(choc.executes, controle(essai).executes):
        return None
    return 100 * (float(choc.series[nom][:fin].sum()) / float(controle(essai).series[nom][:fin].sum()) - 1)


def pointe(valeurs: list[float] | None) -> float | None:
    """Valeur de plus grande valeur absolue, avec son signe."""
    return None if valeurs is None else max(valeurs, key=abs)


def premier_tour(choc: Trajectoire, nom: str, viole, fin: int | None = None) -> int | None:
    """Premier tour où `viole(valeur)` ; None si aucun tour exécuté ne le fait."""
    return next((t + 1 for t, x in enumerate(choc.series[nom][:fin]) if viole(x)), None)


# --- Étape 2 : critère 5 (a) et (c) -------------------------------------------------


@dataclass(frozen=True)
class RefusParRegime:
    """Fait mesuré d'une lecture refusée, dans un régime de l'emploi ; aucun verdict n'en est tiré."""

    regime: str
    racine: str  # racine déclarée dont la voisine est la plus proche
    c: float
    voisine: complex
    rho_identifiee: float  # ρ, les racines déclarées retirées telles qu'identifiées
    rho_echangee: float  # ρ, la voisine retirée à la place de la racine
    module_max: float  # plus grand module, la seule racine nominale retirée


@dataclass(frozen=True)
class LectureRefusee:
    """Lecture du critère S1 (J3) refusée par `RacineNonAttribuable` : aucun rayon, aucun verdict."""

    motif: str
    regimes: tuple[RefusParRegime, ...]


def refus_par_regime(jac, regime: str, racines) -> RefusParRegime:
    """Racine déclarée la plus proche d'une autre valeur propre, et rayon sous les deux attributions."""
    valeurs = np.linalg.eigvals(jac)
    places = [int(np.argmin(np.abs(valeurs - racine.valeur))) for racine in racines]
    distances = [np.where(np.isin(np.arange(len(valeurs)), places), math.inf, np.abs(valeurs - racine.valeur))
                 for racine in racines]
    k = min(range(len(racines)), key=lambda q: float(distances[q].min()))
    voisine = int(np.argmin(distances[k]))
    echange = [voisine if q == k else place for q, place in enumerate(places)]

    def rayon(retirees) -> float:
        return float(np.max(np.abs(np.delete(valeurs, retirees))))
    nominale = next(place for place, racine in zip(places, racines, strict=True) if racine.nom == "nominale")
    return RefusParRegime(regime, racines[k].nom, racines[k].valeur, complex(valeurs[voisine]), rayon(places),
                          rayon(echange), rayon([nominale]))


def au_centre(essai: Essai) -> bool:
    return all(getattr(essai.conf, nom) in (None, centre) for nom, centre in fb.CENTRE.items())


@lru_cache(maxsize=None)
def lire(essai: Essai, pi: float, facteurs: tuple = ()):
    """Lecture du critère S1 (J3) d'une branche, ou `LectureRefusee` si une racine déclarée n'est pas attribuable. Tout
    autre refus de la linéarisation arrête l'outil, de même qu'un refus au statu quo ou au centre sur la table T1."""
    b, m = branche(pi, facteurs), modules()
    lin, o = m.lin, assembler(essai, pi, b.ordonnanceur.parametres)
    try:
        return lin.lecture_du_socle(b.etat, o, pi, assemblage.ENTREES_SANS_SCENARIO)
    except lin.LinearisationRefusee as exc:
        if (not isinstance(exc, lin.RacineNonAttribuable) or essai.conf == STATU_QUO.conf
                or (not facteurs and au_centre(essai))):
            raise ControleNonTenu(f"{essai.nom}, π* = {pi!r}, {facteurs!r} : linéarisation refusée, "
                                  f"{type(exc).__name__} : {exc}") from exc
        motif = str(exc)
    carte = lin.carte_du_moteur(b.etat, o, lin.coordonnees_du_socle(N), pi, assemblage.ENTREES_SANS_SCENARIO)
    structurelles = lin.lignes_structurelles_du_socle(o.parametres, pi)
    lineaire = lin.linearisation_par_regime(carte, structurelles)
    racines = lin.racines_du_socle(lineaire, structurelles["B_CB"])
    return LectureRefusee(motif, tuple(refus_par_regime(lineaire.jacobienne(regime), regime, racines)
                                       for regime in lin.REGIMES))


@lru_cache(maxsize=None)
def branches_de_la_grille() -> tuple[tuple[tuple[str, tuple], ...], tuple[tuple[str, tuple], ...]]:
    """(29 branches de G, deux branches de ζ)."""
    m = modules().rs._charger("maquette_conjointe", OUTILS / "maquette_conjointe.py")
    return tuple(m.branches_grille()), tuple(m.branches_ajoutees())


def extremites(essai: Essai) -> list[tuple[str, Essai]]:
    return [(libelle, replace(essai, conf=conf)) for libelle, conf in fb.variantes(essai.conf)]


class PireBranche(NamedTuple):
    """Pire lecture rendue (branche « — », rayon None si aucune ne l'est) et nombre de lectures refusées."""

    branche: str
    rayon: float | None
    refus: int


def pire_branche(essai: Essai, pi: float, branches) -> PireBranche:
    lectures = [(nom, lire(essai, pi, facteurs)) for nom, facteurs in branches]
    rendues = [(nom, x.rayon) for nom, x in lectures if not isinstance(x, LectureRefusee)]
    return PireBranche(*max(rendues, key=lambda x: x[1], default=("—", None)), len(lectures) - len(rendues))


def lectures_de_l_etape_2(essai: Essai) -> list[tuple[str, float, object]]:
    """(branche ou coefficient, π*, lecture) : grille G, ζ, puis extrémités des coefficients nouveaux."""
    cas = [(nom, essai, facteurs) for branches in branches_de_la_grille() for nom, facteurs in branches]
    cas += [(libelle, autre, ()) for libelle, autre in extremites(essai)]
    return [(nom, pi, lire(e, pi, facteurs)) for nom, e, facteurs in cas for pi in CIBLES]


def gain_statique(conf, pi: float) -> float:
    """−dθ_G/dr̂* à la référence, points de production potentielle par point de taux réel."""
    return -fb.a_l_effort(conf, pi, "theta_G", 0.0).solution.dtheta


def _tenu(verdicts) -> bool | None:
    """Conjonction de verdicts dont None est « non mesurable » : un seul manque suffit à manquer."""
    verdicts = list(verdicts)
    return False if any(v is False for v in verdicts) else None if None in verdicts else True


def _verdict(tenu: bool | None) -> str:
    return NON_MESURABLE if tenu is None else _oui(tenu)


def verdict_des_lectures(lectures) -> bool | None:
    """Faux si une lecture rendue n'est pas « < 1 » (« indéterminé » compris) ; sinon None si une lecture est refusée."""
    return _tenu(None if isinstance(x, LectureRefusee) else modules().lin.verdict_s1(x.rayon) == "< 1" for x in lectures)


@lru_cache(maxsize=None)
def tenu_5a(essai: Essai) -> bool | None:
    """Rayon < 1 sur la grille G et sur celle des coefficients nouveaux."""
    lectures = [lire(essai, pi, facteurs) for _, facteurs in branches_de_la_grille()[0] for pi in CIBLES]
    return verdict_des_lectures(lectures + [lire(autre, pi) for _, autre in extremites(essai) for pi in CIBLES])


def tenu_5c(essai: Essai) -> bool:
    return all(gain_statique(e.conf, pi) < 0 for e in (essai, *(x for _, x in extremites(essai))) for pi in CIBLES)


# --- Critère 5 (b) ------------------------------------------------------------------

GRANDEURS_D_ARRIVEE = {  # nom de la série : libellé
    "r_hat": "r̂*", "i_CB": "i_CB", "glissement": "glissement", "dette": "dette", "I": "I/PIB", "C": "C/PIB",
    "G": "G/PIB", "y": "y", "tu": "tu", "K/y": "K^vol/(n_a y)", "T_cou": "T^cou/PIB", "T_rap": "T^rap/PIB"}


def valeurs_d_arrivee(essai: Essai, E: float) -> dict[str, float]:
    """Arrivée du lot 1, mêmes définitions que les séries ; y : rapport au contrôle."""
    s = fb.a_l_effort(essai.conf, PI, "theta_G", E).solution
    e = s.etat
    return {"r_hat": s.r, "i_CB": e.i_CB, "glissement": PI, "dette": e.D_c / (N * e.PIB), "I": e.I / e.PIB,
            "C": e.C / e.PIB, "G": e.G / e.PIB, "y": e.y / fb.reference(PI).etat["y"], "tu": e.tu,
            "K/y": e.K_vol / (N * e.y), "T_cou": e.T_cou / e.PIB, "T_rap": s.T_rap / e.PIB}


@dataclass(frozen=True)
class Rejointe:
    """Arrivée du critère 5 (b) à l'horizon de 20 demi-vies : distance à la forme fermée par grandeur."""

    horizon: int
    distances: dict[str, float]
    tour: int | None  # premier tour à partir duquel toutes les distances restent sous le seuil
    refus: str

    @property
    def tenue(self) -> bool:
        return not self.refus and max(self.distances.values()) <= SEUIL_ARRIVEE


@lru_cache(maxsize=None)
def rejointe(essai: Essai, E: float) -> Rejointe:
    choc, avant, fin = permanent(essai, "theta_G", E), controle(essai), horizon(essai)
    if choc.arret is not None or avant.arret is not None:
        return Rejointe(fin, {}, None, choc.refus or avant.refus)
    attendues, distances = valeurs_d_arrivee(essai, E), {}
    for nom in GRANDEURS_D_ARRIVEE:
        serie = choc.series[nom] / avant.series[nom] if nom == "y" else choc.series[nom]
        distances[nom] = np.abs(serie - attendues[nom]) / max(abs(attendues[nom]), tac.ml().PLANCHER)
    loin = np.flatnonzero(np.max(list(distances.values()), axis=0) > SEUIL_ARRIVEE)
    tour = 1 if not len(loin) else int(loin[-1]) + 2
    return Rejointe(fin, {nom: float(d[fin - 1]) for nom, d in distances.items()}, tour if tour <= fin else None, "")


# --- Critères 6 à 9 -----------------------------------------------------------------

CHOCS = tuple((levier, E) for levier in LEVIERS for E in (1.0, -1.0))


def constats_6a(essai: Essai, levier: str, E: float) -> dict[str, tuple[float | None, bool | None]]:
    """Exigence 6 (a) pour un choc : libellé → (valeur, tenu ou None si non mesurable)."""
    choc = permanent(essai, levier, E)
    somme = cumul(essai, choc, "y", 12)
    rendu = {"Σy, tours 1 à 12": (somme, None if somme is None else somme * E > 0)}
    y = pointe(ecarts(essai, choc, "y", 1, 11))
    rendu["écart maximal de y avant le tour 12"] = (y, None if y is None else abs(y) >= PRODUCTION_MIN[levier])
    for tour in (60, 120):
        g, temoin = (ecart(e, permanent(e, levier, E), "glissement", tour) for e in (essai, STATU_QUO))
        rendu[f"glissement, tour {tour}"] = (
            g, None if g is None or temoin is None else abs(g) <= abs(temoin) + MARGE_GLISSEMENT)
    return rendu


def tenu_6a(essai: Essai) -> bool | None:
    return _tenu(tenu for choc in CHOCS for _, tenu in constats_6a(essai, *choc).values())


def mention_6b(g: float) -> str:
    """Écart de glissement, en points, aux tours 60 et 120."""
    return "résorbée" if abs(g) <= RESORBEE else "dans la bande" if abs(g) <= BANDE else "hors bande"


def mention_7(y: float, C: float, inflation: float) -> str:
    """Mention du critère 7 dans la partie : écarts cumulés de y et de C^vol, en %, et moyenne de |glissement − π*| en
    points. Le contrôle est à la cible : l'inflation ne peut que se dégrader."""
    ameliore = max(y, C) >= SEUIL_VOLUME
    degrade = min(y, C) <= -SEUIL_VOLUME or inflation >= SEUIL_INFLATION
    return {(True, True): "arbitrage", (True, False): "gratuit", (False, True): "perdant",
            (False, False): "aucun effet au-dessus des seuils"}[ameliore, degrade]


def mesure_7(essai: Essai, levier: str, E: float) -> tuple[float, float, float, str] | None:
    choc = permanent(essai, levier, E)
    if choc.executes < FIN_DE_PARTIE:
        return None
    y, C = (cumul(essai, choc, nom, FIN_DE_PARTIE) for nom in ("y", "C_vol"))
    inflation = 100 * float(np.mean(np.abs(choc.series["glissement"][12:FIN_DE_PARTIE] - PI)))
    return y, C, inflation, mention_7(y, C, inflation)


PREMIERS_ECARTS = {"y": (2, 3), "C_vol": (2, 3), "I_vol": (2, 2), "p": (2, math.inf)}  # P2 : (au plus tôt, au plus tard)


@dataclass(frozen=True)
class CritereQuinze:
    """Critère 15 de la fiche 8 sur une branche, (A) ou (B)."""

    cumul_y: float  # %, tours 1 à 12
    p: float  # %, tour 36 en (A), 120 en (B)
    glissement: float  # point, écart au tour 120
    premiers: dict[str, int | None]
    y_max: float  # %, tours 1 à 36
    g_max: float  # point, tours 1 à 36
    P1: bool
    P2: bool
    P3: bool


@lru_cache(maxsize=None)
def critere_15(essai: Essai, tenue: bool) -> CritereQuinze | None:
    """None si la trajectoire s'arrête avant le tour 120."""
    choc, temoin = hausse_de_taux(essai, tenue), controle(essai)
    if choc.executes < FIN_DE_PARTIE:
        return None
    premiers = {nom: next((tour for tour in range(1, FIN_DE_PARTIE + 1)
                           if abs(choc.au_tour(nom, tour) / temoin.au_tour(nom, tour) - 1) > TOL), None)
                for nom in PREMIERS_ECARTS}
    y, p = cumul(essai, choc, "y", 12), ecart(essai, choc, "p", FIN_DE_PARTIE if tenue else 36)
    g = ecart(essai, choc, "glissement", FIN_DE_PARTIE)
    y_max, g_max = (pointe(ecarts(essai, choc, nom, 1, 36)) for nom in ("y", "glissement"))
    g_avant = pointe(ecarts(essai, choc, "glissement", 1, 35))  # P3 : « avant le tour 36 »
    P1 = p < 0 and (g < 0 if tenue else y < 0)
    P2 = all(premiers[nom] is not None and tot <= premiers[nom] <= tard for nom, (tot, tard) in PREMIERS_ECARTS.items())
    P3 = abs(y_max) <= P3_PLAFOND if tenue else abs(y_max) >= P3_PRODUCTION and abs(g_avant) >= P3_GLISSEMENT
    return CritereQuinze(y, p, g, premiers, y_max, g_max, P1, P2, P3)


@lru_cache(maxsize=None)
def poids_du_taux(essai: Essai) -> dict[str, tuple[float, float, float]] | None:
    """grandeur → (A, B, R) : écarts maximaux des tours 1 à 36, taux + 1 point puis dépense E = +1, tours 1 à 12."""
    depense, A = permanent(essai, "theta_G", 1.0, DUREE), critere_15(essai, False)
    if A is None or depense.executes < 36:
        return None
    rendu = {}
    for nom, a in (("glissement", A.g_max), ("y", A.y_max)):
        b = pointe(ecarts(essai, depense, nom, 1, 36))
        rendu[nom] = (a, b, abs(a) / abs(b))
    return rendu


def R_est_lu(essai: Essai) -> bool:
    """P1 et P2 tenus sur les deux branches, sans quoi R n'est pas lu."""
    return all(c is not None and c.P1 and c.P2 for c in (critere_15(essai, tenue) for tenue in (False, True)))


# B = 0 : dette éteinte. Le critère 1 (b) demande le premier tour où B < 0 ; depuis la décision M57 (#148), l'encours s'arrête à
# zéro à ce tour et l'excédent reste au compte du Trésor.
SORTIES = (("i_CB < 0", "i_CB", lambda x: x < 0), ("|Δϱ_L| > 10 points", "d_rho", lambda x: abs(x) > fb.DOMAINE_GARANTI),
           ("dette éteinte, B = 0", "B", lambda x: x <= 0))
GRANDS_EFFORTS = (3.0, -3.0, 5.0, -5.0)


def trajectoires_longues(essai: Essai) -> list[tuple[str, Trajectoire]]:
    """Contrôle et chocs permanents, 720 pas au moins demandés."""
    return [("sans choc", controle(essai))] + [
        (f"{SYMBOLES[levier]}, E = {_n(E, 0, True)}", permanent(essai, levier, E))
        for levier in LEVIERS for E in (1.0, -1.0, *GRANDS_EFFORTS)]


@lru_cache(maxsize=None)
def cout_ms(essai: Essai) -> float:
    """Médiane de cinq mesures du coût d'un pays-pas, en ms, sur 240 pas, sans observateur."""
    b = branche(PI)
    o, entrees, mesures = assembler(essai, PI, b.ordonnanceur.parametres), assemblage.entrees_du_tour(), []
    for _ in range(5):
        etat, debut = b.etat, time.perf_counter()
        for _ in range(240):
            etat = ordo.executer_pas(etat, entrees, o, ObservateurNul())
        mesures.append((time.perf_counter() - debut) / 240 * 1e3)
    return statistics.median(mesures)


def lignes_hors_matrice(essai: Essai) -> set[str]:
    return set().union(*(t.lignes for _, t in trajectoires_longues(essai))) - set(catalogue.IDENTIFIANTS)


def tenu_9(essai: Essai) -> bool:
    """Aucune ligne hors du catalogue, aucun arrêt sur les trajectoires de E = ±1 et sans choc, coût au budget.
    Au-delà de ±1, un arrêt est une sortie de domaine, publiée au critère 1 (b)."""
    usage = [controle(essai), *(permanent(essai, *choc) for choc in CHOCS)]
    return (not lignes_hors_matrice(essai) and all(t.executes >= H for t in usage) and cout_ms(essai) <= BUDGET_MS)


# --- Étape 4 : robustesse et décompte -----------------------------------------------

PARAMETRES_DE_ROBUSTESSE = {"zeta": "ζ", "delta": "δ", "eta_r": "η_r", "lambda_ti": "λ_ti", "a_I": "a_I"}


def copie_neuve(module, suffixe: str):
    """Exemplaire neuf d'un outil, à caches vides, dont on peut remplacer une fonction sans toucher au module partagé."""
    spec = importlib.util.spec_from_file_location(f"{module.__name__}_{suffixe}", module.__file__)
    copie = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = copie
    try:
        spec.loader.exec_module(copie)
    finally:
        del sys.modules[spec.name]
    return copie


@lru_cache(maxsize=None)
def lot_1_sous(nom: str, facteur: float):
    """Module neuf de l'étape 1 dont l'état de référence est résolu à nouveau avec un paramètre × `facteur` : normes, b̄,
    dépense tenue et conversion d'effort en suivent. Le module partagé n'est pas touché."""
    module = copie_neuve(fb, f"{nom}_{facteur}")

    @lru_cache(maxsize=None)
    def reference(pi: float):
        par = fb.reference(pi).par
        par = replace(par, **{nom: facteur * getattr(par, nom)})
        fb.es.controler_domaine(par)
        return fb.pdl.Reference(par, fb.es.etat_stationnaire(par))
    module.reference = reference
    return module


def lu_par_le_resolveur(nom: str) -> bool:
    """Le paramètre est une entrée du résolveur : sinon aucune arrivée n'en dépend, et les critères 1 et 2 non plus."""
    par = fb.reference(PI).par
    return fb.es.entrees_stationnaires(par) != fb.es.entrees_stationnaires(replace(par, **{nom: 2 * getattr(par, nom)}))


def resume_1_et_2(module, nom_de_conf: str) -> tuple[str, str, str, str]:
    """(cas de 1 (a) tenus, Δr̂* à E = +1 par θ_G et par τ_H à 2 %, pire rapport au statu quo) d'un module de l'étape 1."""
    conf = next(c for c in module.CONFIGURATIONS if c.nom == nom_de_conf)
    try:
        tenus = module.tenu_1a(conf)
        return (_oui(all(tenus.values())) + f" ({sum(tenus.values())}/{len(tenus)})",
                *(fb._ou_tiret(module.ecart_de_taux(conf, PI, levier, 1.0), 3, True) for levier in LEVIERS),
                module._pire(conf))
    except (fb.es.HorsDomaine, module.ControleNonTenu) as exc:
        return (f"hors domaine, sans objet ({exc})", "—", "—", "—")


# Décompte du critère 10 (fiche, § 3.0.1 et § 3.0.2) : pièce → (paramètres, états, équations, bornes, décisions rouvertes).
DECOMPTE = {
    "Dette": ("φ_b (choix de conception, P208) ; b̄(π*), fonction déclarée, sans valeur libre", "aucun",
              "T^rap nouvelle ; E3 modifiée", "aucune", "M33"),
    "Taux": ("ε (source lue, niveau contesté)", "norme ϱ̄_D, constante recopiée", "ν_t nouvelle ; H3 modifiée",
             "domaine ν λ_H < 1, refus", "M27 (d), M34"),
    "Capital": ("α (source lue, part de revenu)", "aucun", "x et pr^eff nouvelles ; N4, N5, N8, E1, E6{T3} modifiées",
                "aucune", "M24, M28{M25}")}


def decompte(essai: Essai) -> tuple[str, ...]:
    pieces = [piece for piece, present in (("Dette", essai.conf.forme), ("Taux", essai.conf.eps is not None),
                                           ("Capital", essai.conf.alpha is not None)) if present]
    if not pieces:
        return ("aucun", "aucun", "aucune", "aucune", "aucune")
    effectif = not essai.salaire_tendanciel
    rendu = []
    for colonne in zip(*(DECOMPTE[piece] for piece in pieces), strict=True):
        termes = [t.replace("{T3}", ", T3" if effectif else "").replace("{M25}", ", M25" if effectif else "")
                  for t in dict.fromkeys(colonne) if t not in ("aucun", "aucune")]
        rendu.append(" ; ".join(termes) or colonne[0])
    return tuple(rendu)


def solde_primaire(etat) -> float:
    """T_H + T_F − G − Tr, en points de PIB."""
    return 100 * (etat.T_H + etat.T_F - etat.G - etat.Tr) / etat.PIB


def reaction_a_la_dette(conf, E: float) -> float:
    """Variation du solde primaire par point de dette consolidée, entre la référence et l'arrivée de E par θ_G, π* = 2 %."""
    avant, apres = (fb.a_l_effort(conf, PI, "theta_G", x).solution.etat for x in (0.0, E))
    dette = [100 * e.D_c / (N * e.PIB) for e in (avant, apres)]
    return (solde_primaire(apres) - solde_primaire(avant)) / (dette[1] - dette[0])


def sauts_d_impot(conf) -> tuple[float, float]:
    """Sauts d'impôt au premier tour, π* = 2 %, en points de production potentielle : (reprise du rappel depuis l'arrivée
    de E = +1 par la dépense sans rappel, cible portée de 2 à 3 %)."""
    sans = fb.a_l_effort(replace(conf, forme="", phi_b=None), PI, "theta_G", 1.0).solution.etat
    return (100 * conf.phi_b * (sans.D_c / (N * sans.p * sans.y_pot) - fb.dette_visee(PI)),
            -100 * conf.phi_b * (fb.dette_visee(0.03) - fb.dette_visee(PI)))


# --- Contrôles d'arrêt --------------------------------------------------------------

# Statu quo publié avant la décision M54 (#340), celui de la fiche : résultats du critère S1 (J3), arrivée de S2, E-8b et
# P_36. Ces valeurs ne suivent pas les republications du moteur.
RAYONS_PUBLIES = {0.0: ("0,99725", "252", "eta_r ×0.5", "0,99820015"), 0.02: ("0,99703", "233", "eta_r ×0.5", "0,99794030"),
                  0.10: ("0,99745", "271", "lambda_ti ×0.5", "0,99829056")}
S2_PUBLIE = {"r̂* − r̄ (point)": "0,70865946", "T^cou/PIB (%)": "0,2810601"}  # avant #340 (η_D = 0)
PAS_S2_PUBLIE = 4655  # H − 1 de S2 à cette publication ; celui de `trajectoires_apres_choc.py` suit l'horizon en vigueur
E8B_PUBLIE = "0,3251"  # point, tour 120, avant #340
P36_PUBLIE = "−0,176"  # %, remesure du 19/12/2026 (`outils/mesures_publiees.txt`, #171)


def _publie(attendu: str, mesure: float, quoi: str) -> None:
    if not modules().rs.comparer(attendu.replace("−", "-"), mesure)[2]:
        raise ControleNonTenu(f"{quoi} : {mesure!r}, {attendu} publié")


def _statu_quo_retrouve() -> None:
    toutes = sum(branches_de_la_grille(), ())
    for pi, (rayon, tours, pire, rayon_pire) in RAYONS_PUBLIES.items():
        ou, lecture = f"statu quo, π* = {pi!r}", lire(STATU_QUO, pi)
        _publie(rayon, lecture.rayon, f"{ou}, rayon")
        _publie(tours, max(x.demi_vie for x in lecture.lectures.values()), f"{ou}, demi-vie")
        nom, r, _ = pire_branche(STATU_QUO, pi, toutes)
        _publie(rayon_pire, r, f"{ou}, pire branche")
        if nom != pire:
            raise ControleNonTenu(f"{ou} : pire branche {nom!r}, {pire!r} publiée")
    b, tables = branche(PI), branche(PI).ordonnanceur.parametres
    fp = tables.finances_publiques
    o = assembler(STATU_QUO, PI, replace(tables, finances_publiques=varier(fp, theta_G=1.01 * fp.theta_G)))
    pas = PAS_S2_PUBLIE
    choc = derouler(((0, o, 0.0),), b.etat, pas + 1)
    for libelle, nom, base in (("r̂* − r̄ (point)", "r_hat", b.sentier.par.rbar), ("T^cou/PIB (%)", "T_cou", 0.0)):
        _publie(S2_PUBLIE[libelle], 100 * (choc.au_tour(nom, pas + 1) - base), f"statu quo, S2, {libelle}")
    _publie(P36_PUBLIE, ecart(STATU_QUO, hausse_de_taux(STATU_QUO, False), "p", tac.ml().modules().sc.PAS_DE_P36 + 1),
            "statu quo, P_36")
    baisse = derouler(((0, a_taux_tenu(STATU_QUO, -modules().t78.BAISSE_TENUE), 0.0),), b.etat, FIN_DE_PARTIE)
    _publie(E8B_PUBLIE, 100 * (baisse.au_tour("glissement", 120) - PI), "statu quo, E-8b")


NEUTRALISEES = (Essai(fb.Configuration("Dette-2", phi_b=0.0)), Essai(fb.Configuration(eps=0.0)),
                Essai(fb.Configuration(alpha=0.0)), Essai(fb.Configuration(alpha=0.0), True),
                Essai(fb.Configuration("Dette-2", 0.0, 0.0, 0.0)))


def _options_neutralisees() -> None:
    """120 pas sous E = +1 par la dépense, toutes séries : identité au statu quo à 1e−12."""
    b, tables = branche(PI), tables_du_levier("theta_G", 1.0)
    temoin = derouler(((0, assembler(STATU_QUO, PI, tables), 0.0),), b.etat, FIN_DE_PARTIE)
    for essai in NEUTRALISEES:
        choc = derouler(((0, assembler(essai, PI, tables), 0.0),), b.etat, FIN_DE_PARTIE)
        for nom, serie in choc.series.items():
            fb._exiger(float(np.max(np.abs(serie - temoin.series[nom]) / np.maximum(1.0, np.abs(serie)))), TOL,
                       f"{essai.nom} neutralisée, {nom}")


def _etat_resolu_point_fixe() -> None:
    lin = modules().lin
    for essai in ESSAIS:
        for pi in CIBLES:
            b = branche(pi)
            carte = lin.carte_du_moteur(b.etat, assembler(essai, pi, b.ordonnanceur.parametres),
                                        lin.coordonnees_du_socle(N), pi, assemblage.ENTREES_SANS_SCENARIO)
            fb._exiger(lin.residu_point_fixe(carte), TOL, f"{essai.nom}, π* = {pi!r}, un pas depuis l'état résolu")


CONTROLES = (_statu_quo_retrouve, _options_neutralisees, _etat_resolu_point_fixe)


def controler() -> None:
    for controle_d_arret in CONTROLES:
        controle_d_arret()


# --- Sortie -------------------------------------------------------------------------


def _tirets(x: float | None, decimales: int, signe: bool = True) -> str:
    return fb._ou_tiret(x, decimales, signe)


def _choc(levier: str, E: float) -> tuple[str, str]:
    return SYMBOLES[levier], _n(E, 0, True)


def _tour(tour: int | None, choc: Trajectoire) -> str:
    return str(tour) if tour is not None else f"aucun jusqu'au tour {min(choc.executes, H)}"


def _depend_de_F8(essai: Essai, verdict) -> str:
    """Mention du point F8, sur le verdict de chaque forme de T3."""
    if essai.conf.alpha is None:
        return ""
    ici, autre = verdict(essai), verdict(replace(essai, salaire_tendanciel=not essai.salaire_tendanciel))
    if None in (ici, autre):
        return " ; F8 : non comparable"
    return "" if ici == autre else " ; dépend de F8"


def _verdict_s1(rayon: float | None, refus: int) -> str:
    """Même ordre que `verdict_des_lectures` : un rayon rendu qui n'est pas « < 1 » l'emporte sur un refus."""
    rendu = None if rayon is None else modules().lin.verdict_s1(rayon)
    if refus and rendu in (None, "< 1"):
        return f"{NON_MESURABLE} ({refus} lecture{'s refusées' if refus > 1 else ' refusée'})"
    return rendu


def _demi_vie(rayon: float | None) -> str:
    tours = None if rayon is None else modules().lin.demi_vie(rayon)
    return _tirets(tours, 0, False)


def _lectures_refusees() -> tuple[str, str]:
    toutes = [(essai.nom, *x) for essai in ESSAIS for x in lectures_de_l_etape_2(essai)]
    refusees = [x for x in toutes if isinstance(x[-1], LectureRefusee)]
    texte = f"Lectures de l'étape 2 : {len(toutes)}, dont {len(refusees)} refusée{'s' if len(refusees) > 1 else ''}."
    if not refusees:
        return texte, "Aucune lecture refusée."
    module = max(x.module_max for *_, refus in refusees for x in refus.regimes)
    texte += (" Fait mesuré, sans verdict (P428, #243) : toute valeur propre autre que la racine nominale a un module "
              f"d'au plus {_n(module, 8)} dans les lectures refusées.")
    return texte, "Lectures refusées\n\n" + _tableau(
        ("configuration", "branche", "π*", "régime", "racine", "c", "voisine", "écart", "ρ, racine identifiée retirée",
         "ρ, voisine retirée", "motif"),
        [(nom, branche_lue, _pct(pi), x.regime, x.racine, _n(x.c, 8), _complexe(x.voisine), _sci(abs(x.voisine - x.c)),
          _n(x.rho_identifiee, 8), _n(x.rho_echangee, 8), refus.motif) for nom, branche_lue, pi, refus in refusees
         for x in refus.regimes])


def _complexe(z: complex) -> str:
    return _n(z.real, 8) + (f" {'+' if z.imag > 0 else '−'} {_n(abs(z.imag), 8)} i" if z.imag else "")


def _critere_5() -> str:
    lin, (g, ajoutees) = modules().lin, branches_de_la_grille()
    centre, grille, extremes, quasi_doubles = [], [], [], 0
    for essai in ESSAIS:
        for pi in CIBLES:
            lecture = lire(essai, pi)
            pire = max(lin.REGIMES, key=lambda r: lecture.lectures[r].rayon)
            lu = lecture.lectures[pire]
            centre.append((essai.nom, _pct(pi), *(_n(lecture.lectures[r].rayon, 6) for r in lin.REGIMES), lu.nature,
                           _n(lu.demi_vie, 0) if lu.demi_vie else "—", _n(lu.periode, 0) if lu.periode else "—",
                           lin.verdict_s1(lecture.rayon), _n(gain_statique(essai.conf, pi), 4, True)))
            nom, rayon, refus = pire_branche(essai, pi, g)
            nom_z, rayon_z, refus_z = pire_branche(essai, pi, ajoutees)
            grille.append((essai.nom, _pct(pi), nom, _tirets(rayon, 6, False), _demi_vie(rayon),
                           str(refus), _verdict_s1(rayon, refus), nom_z, _tirets(rayon_z, 6, False), _verdict_s1(rayon_z, refus_z)))
            quasi_doubles += sum(i.quasi_double for _, facteurs in (*g, *ajoutees)
                                 if not isinstance(lue := lire(essai, pi, facteurs), LectureRefusee)
                                 for x in lue.lectures.values() for i in x.identifications)
        for libelle, autre in extremites(essai):
            lues = [lire(autre, pi) for pi in CIBLES]
            rayons = [None if isinstance(x, LectureRefusee) else x.rayon for x in lues]
            extremes.append((essai.nom, libelle, *("refusée" if r is None else _n(r, 6) for r in rayons),
                             _verdict_s1(max((r for r in rayons if r is not None), default=None), rayons.count(None)),
                             *(_n(gain_statique(autre.conf, pi), 4, True) for pi in CIBLES)))
    arrivees, detail = [], []
    for essai in ESSAIS:
        for E in (1.0, -1.0):
            r = rejointe(essai, E)
            if r.refus:
                arrivees.append((essai.nom, _n(E, 0, True), str(r.horizon), "—", "—", "—", _oui(False), r.refus))
                continue
            pire = max(r.distances, key=r.distances.get)
            arrivees.append((essai.nom, _n(E, 0, True), str(r.horizon), _sci(r.distances[pire]), GRANDEURS_D_ARRIVEE[pire],
                             "—" if r.tour is None else f"{r.tour} ({_n(r.tour / demi_vie(essai), 1)} demi-vies)",
                             _oui(r.tenue), "—"))
            detail.append((essai.nom, _n(E, 0, True), *(_sci(r.distances[nom]) for nom in GRANDEURS_D_ARRIVEE)))
    return _section(
        "1. Critère 5 : stabilité (exigence)",
        "(a) Rayon spectral hors racines déclarées, une linéarisation par régime de l'emploi ; « < 1 » si ρ < 1 − 1e−6. "
        "Demi-vie et période de la racine dominante du pire régime, en tours. (c) Gain statique : −dθ_G/dr̂* à la référence, "
        "points de production potentielle par point de taux réel. Coefficients au centre.",
        _tableau(("configuration", "π*", "ρ, hausse", "ρ, baisse", "racine dominante", "demi-vie", "période", "verdict",
                  "(c) gain statique"), centre),
        f"Grille G ({len(g)} branches, dont dépend le verdict), pire branche des deux régimes ; à côté, ζ × 0,5 et × 2. "
        f"Pire lecture rendue, nombre de lectures refusées à côté. Racines quasi doubles d'attribution robuste : {quasi_doubles}.",
        _tableau(("configuration", "π*", "pire branche de G", "ρ", "demi-vie", "refus", "verdict", "pire de ζ", "ρ",
                  "verdict"), grille),
        *_lectures_refusees(),
        "Extrémités des coefficients nouveaux, un à la fois, table T1 : rayon et gain statique aux trois cibles.",
        _tableau(("configuration", "coefficient", *(f"ρ, {_pct(pi)}" for pi in CIBLES), "verdict",
                  *(f"gain, {_pct(pi)}" for pi in CIBLES)), extremes),
        "(b) Distance à l'arrivée de l'étape 1, E = ±1 par la dépense, π* = 2 %, au dernier tour de l'horizon de 20 "
        "demi-vies : |x − x_c|/max(|x_c| ; 0,01), au plus 1e−3. « Rejointe » : premier tour à partir duquel toutes les "
        "grandeurs restent sous le seuil.",
        _tableau(("configuration", "E", "horizon", "plus grande distance", "grandeur", "rejointe au tour", "(b)", "arrêt"),
                 arrivees),
        _tableau(("configuration", "E", *GRANDEURS_D_ARRIVEE.values()), detail))


def _sci(x: float) -> str:
    return f"{x:.1e}".replace(".", ",").replace("-", "−")


def _critere_1b() -> str:
    lignes = []
    for essai in ESSAIS:
        for levier in LEVIERS:
            for E in GRANDS_EFFORTS:
                choc = permanent(essai, levier, E)
                lignes.append((essai.nom, *_choc(levier, E), *(_tour(premier_tour(choc, nom, viole), choc)
                                                               for _, nom, viole in SORTIES), choc.refus or "aucun"))
    return _section(
        "2. Critère 1 (b) sur trajectoire (mesure)",
        "Premier tour, sur 720, où chaque condition est vraie ; Δϱ_L au tour où il se forme (phase 2), B à la clôture. Dette "
        "éteinte : l'encours s'arrête à zéro, et l'excédent reste au compte du Trésor (M57, #148) ; ce n'est pas une sortie de domaine.",
        _tableau(("configuration", "levier", "E", *(libelle.replace("|", "∣") for libelle, *_ in SORTIES),
                  "arrêt du moteur"), lignes))


CHEMIN = (("glissement", "glissement", 2), ("i_CB", "i_CB", 2), ("r_hat", "r̂*", 2), ("y", "y", 2), ("C_vol", "C^vol", 2),
          ("I_vol", "I^vol", 2), ("K_vol", "K^vol", 2), ("dette", "dette", 2), ("T_cou", "couverture", 2),
          ("T_rap", "rappel", 2), ("auto", "impôt automatique", 2), ("bareme", "points de barème", 2))


def _critere_6() -> str:
    exigence, chemin, extremes, defaits = [], [], [], []
    for essai in ESSAIS:
        for levier, E in CHOCS:
            choc, constats = permanent(essai, levier, E), constats_6a(essai, levier, E)
            exigence.append((essai.nom, *_choc(levier, E), *(_tirets(x, 3) + ("" if tenu else f" ({_verdict(tenu)})")
                                                             for x, tenu in constats.values()),
                             _verdict(_tenu(tenu for _, tenu in constats.values()))))
            for tour in TOURS:
                g = ecart(essai, choc, "glissement", tour)
                chemin.append((essai.nom, *_choc(levier, E), str(tour),
                               *(_tirets(ecart(essai, choc, nom, tour), decimales) for nom, _, decimales in CHEMIN),
                               "—" if tour == 12 else NON_MESURABLE if g is None else mention_6b(g)))
            negatifs = [int(np.sum(choc.series["i_CB"][:fin] < 0)) for fin in (FIN_DE_PARTIE, H)]
            r = choc.series["r_hat"][:H]
            extremes.append((essai.nom, *_choc(levier, E), *map(str, negatifs), _n(100 * float(r.max()), 2),
                             str(int(r.argmax()) + 1), choc.refus or "aucun"))
        defait = permanent(essai, "theta_G", 1.0, RETOUR)
        y = ecarts(essai, defait, "y", 1, FIN_DE_PARTIE)
        creux = None if y is None else min(y)
        defaits.append((essai.nom, *(_tirets(ecart(essai, defait, nom, tour), 2) for tour in (60, 120)
                                     for nom in ("glissement", "y", "C_vol", "dette")),
                        _tirets(creux, 2), "—" if y is None else str(y.index(creux) + 1), defait.refus or "aucun"))
    return _section(
        "3. Critère 6 : chemin à l'échelle d'une partie",
        "Écarts au contrôle apparié. (a) Exigence : cumul de y des tours 1 à 12 du signe de E ; plus grand écart de y avant "
        "le tour 12 d'au moins 0,45 % (θ_G) et 0,1 % (τ_H) ; |écart de glissement| aux tours 60 et 120 au plus celui du "
        "statu quo, mesuré ici, + 0,1 point. y en %, glissement en points.",
        _tableau(("configuration", "levier", "E", *constats_6a(STATU_QUO, *CHOCS[0]), "(a)"), exigence),
        "(b) Mesure. Volumes en % ; glissement, i_CB et r̂* en points ; dette consolidée d'ouverture sur douze PIB du pas, "
        "en points de PIB ; couverture, rappel et leur somme en points de PIB, puis en points de barème.",
        _tableau(("configuration", "levier", "E", "tour", *(libelle for _, libelle, _ in CHEMIN), "mention"), chemin),
        "Taux directeur négatif : nombre de tours ; maximum de r̂* sur 720 pas, en % par an.",
        _tableau(("configuration", "levier", "E", "i_CB < 0, tours 1 à 120", "tours 1 à 720", "r̂* maximal", "au tour",
                  "arrêt du moteur"), extremes),
        "Choix défait : E = +1 par la dépense aux tours 1 à 36, puis retour. Creux : plus bas écart de y des tours 1 à 120.",
        _tableau(("configuration", *(f"{g}, tour {t}" for t in (60, 120) for g in ("glissement", "y", "C^vol", "dette")),
                  "creux de y", "au tour", "arrêt du moteur"), defaits))


def _critere_7() -> str:
    partie, apres = [], []
    for essai in ESSAIS:
        for levier, E in CHOCS:
            m = mesure_7(essai, levier, E)
            partie.append((essai.nom, *_choc(levier, E), *(("—",) * 3 + (NON_MESURABLE,) if m is None else
                                                           (_n(m[0], 3, True), _n(m[1], 3, True), _n(m[2], 3), m[3]))))
            if E < 0:
                continue
            choc = permanent(essai, levier, E)
            y, C = (ecart(essai, choc, nom, 600) for nom in ("y", "C_vol"))
            e, e0 = fb.a_l_effort(essai.conf, PI, levier, E).solution.etat, fb.reference(PI).etat
            y1, C1 = 100 * (e.y / e0["y"] - 1), 100 * ((e.C / e.p) / (e0["C"] / e0["p"]) - 1)
            apres.append((essai.nom, SYMBOLES[levier], _tirets(y, 2), _tirets(C, 2),
                          NON_MESURABLE if y is None else fb.mention_du_cout(y, C), _n(y1, 2, True), _n(C1, 2, True),
                          fb.mention_du_cout(y1, C1)))
    return _section(
        "4. Critère 7 : aucune politique budgétaire gratuite (mesure)",
        "Dans la partie : écarts relatifs des sommes des tours 1 à 120, en % (seuil 0,2), et moyenne de |glissement − π*| des "
        "tours 13 à 120, en points (seuil 0,2) ; seuils lus sur les valeurs exactes.",
        _tableau(("configuration", "levier", "E", "y cumulé", "C^vol cumulé", "∣glissement − π*∣ moyen", "mention"), partie),
        "Après la partie, relance E = +1 : écarts au tour 600 et à l'arrivée de l'étape 1, en %.",
        _tableau(("configuration", "levier", "y, tour 600", "C^vol, tour 600", "mention", "y, arrivée", "C^vol, arrivée",
                  "mention"), apres))


def _critere_8() -> str:
    rapports, quinze, chemin = [], [], []
    for essai in ESSAIS:
        R, lu = poids_du_taux(essai), R_est_lu(essai)
        if R is None:
            rapports.append((essai.nom, *("—",) * 6, NON_MESURABLE))
        else:
            (a, b, r), (ay, by, ry) = R["glissement"], R["y"]
            mention = ("non lu (P1 ou P2 manqué)" if not lu else
                       "dans le repère" if REPERE_R[0] <= r <= REPERE_R[1] else "hors du repère")
            rapports.append((essai.nom, _n(a, 3, True), _n(b, 3, True), _n(r, 2), mention, _n(ay, 3, True), _n(by, 3, True),
                             _n(ry, 2)))
        for tenue, nom in ((False, "(A)"), (True, "(B)")):
            c, choc = critere_15(essai, tenue), hausse_de_taux(essai, tenue)
            if c is None:
                quinze.append((essai.nom, nom, *("—",) * 7, NON_MESURABLE, NON_MESURABLE, choc.refus))
                continue
            premiers = " ; ".join(f"{q} {'—' if c.premiers[k] is None else c.premiers[k]}"
                                  for k, q in (("y", "y"), ("C_vol", "C^vol"), ("I_vol", "I^vol"), ("p", "P")))
            quinze.append((essai.nom, nom, _n(c.cumul_y, 3, True), _n(c.p, 3, True), _n(c.glissement, 3, True), premiers,
                           _n(c.y_max, 3, True), _n(c.g_max, 3, True), *(_oui(x) for x in (c.P1, c.P2, c.P3)), "aucun"))
            chemin += [(essai.nom, nom, libelle, *(_tirets(ecart(essai, choc, cle, tour), 3)
                                                   for tour in (1, 2, 3, 12, 36, 120)))
                       for cle, libelle in (("y", "y"), ("p", "P"), ("C_vol", "C^vol"), ("I_vol", "I^vol"),
                                            ("glissement", "glissement"))]
    return _section(
        "5. Critère 8 : poids du taux face au budget (mesure)",
        "R = ∣A∣/∣B∣, plus grands écarts de glissement des tours 1 à 36, en points. A : taux décidé un point au-dessus de sa "
        "prescription aux tours 1 à 12 ; B : dépense de E = +1 aux mêmes tours. Repère : 1/2 ≤ R ≤ 2, lu si P1 et P2 sont "
        "tenus sur les deux branches. À droite, le même rapport sur y, sans repère.",
        _tableau(("configuration", "A", "B", "R", "lecture", "A, y (%)", "B, y (%)", "R, y"), rapports),
        "Critère 15 de la fiche 8. (A) : ci-dessus, P lu au tour 36 ; (B) : taux tenu un point au-dessus de sa valeur "
        "stationnaire pendant 120 tours, P lu au tour 120. P1 : signes ; P2 : délais ; P3 : ordre de grandeur, mesure.",
        _tableau(("configuration", "branche", "y cumulé, tours 1 à 12 (%)", "P (%)", "glissement, tour 120 (points)",
                  "tour du premier écart", "y maximal (%)", "glissement maximal (points)", "P1", "P2", "P3",
                  "arrêt du moteur"), quinze),
        "Écarts aux tours 1, 2, 3, 12, 36 et 120, en % (glissement : points).",
        _tableau(("configuration", "branche", "grandeur", *(f"tour {t}" for t in (1, 2, 3, 12, 36, 120))), chemin))


def _critere_9() -> str:
    lignes = []
    for essai in ESSAIS:
        toutes = trajectoires_longues(essai)
        dehors = lignes_hors_matrice(essai)
        lignes.append((essai.nom, str(len(set().union(*(t.lignes for _, t in toutes)))), ", ".join(sorted(dehors)) or "aucune",
                       str(sum(t.executes >= H for _, t in toutes)) + f"/{len(toutes)}",
                       _sci(max(t.residu for _, t in toutes)), _oui(cout_ms(essai) <= BUDGET_MS), "aucune",
                       _oui(tenu_9(essai)), " / ".join(f"{nom} : {t.refus}" for nom, t in toutes if t.refus) or "aucun"))
    return _section(
        "6. Critère 9 : comptes et coût de calcul (exigence)",
        "Contrôle, E = ±1, ±3 et ±5 par θ_G et τ_H, 720 pas. Identités : contrôlées par le noyau à chaque phase, un manque "
        "l'arrête ; plus grand résidu relatif à l'échelle du bilan, phases 1 à 8. Coût : au plus 52/12 ms par pays-pas "
        "(mesure sur la sortie d'erreur). Résolution dans un pas : par lecture des équations, toutes explicites. L'exigence "
        "demande les 720 pas complets sans choc et à E = ±1 ; au-delà, un arrêt est une sortie de domaine, au critère 1 (b).",
        _tableau(("configuration", "lignes exécutées", "hors matrice", "trajectoires de 720 pas complètes", "résidu", "coût",
                  "résolution dans un pas", "critère 9", "arrêts"), lignes))


def lecture_de_robustesse(base: str, varie: str) -> str:
    """Verdicts de 1 (a), « tenue (9/9) » ou « manquée (6/9) », à la table et sous la variation."""
    if varie.startswith("hors"):
        return "sans objet"
    a, b = base.split(" ")[0], varie.split(" ")[0]
    return f"verdict inchangé : {b}" if a == b else "non robuste"


def _robustesse() -> str:
    lignes, prix = [], []
    a_I = fb.reference(PI).par.a_I
    for nom_de_conf in NOMS:
        base = resume_1_et_2(fb, nom_de_conf)
        lignes.append((nom_de_conf, "table T1", *base, "—"))
        for nom, symbole in PARAMETRES_DE_ROBUSTESSE.items():
            if not lu_par_le_resolveur(nom):
                lignes.append((nom_de_conf, f"{symbole} × 0,5 et × 2", *base, "verdict inchangé : absent du résolveur"))
                continue
            for facteur in (0.5, 2.0):
                x = resume_1_et_2(lot_1_sous(nom, facteur), nom_de_conf)
                lignes.append((nom_de_conf, f"{symbole} × {_n(facteur, 1)}", *x, lecture_de_robustesse(base[0], x[0])))
        d = fb.ecart_de_taux(next(c for c in fb.CONFIGURATIONS if c.nom == nom_de_conf), PI, "theta_G", 1.0)
        prix.append((nom_de_conf, *(_n(d / (k * a_I), 2, True) for k in (0.5, 1.0, 2.0))))
    return _section(
        "7. Étape 4 : robustesse des critères 1 (a) et 2, sans élimination",
        "Un paramètre × 0,5 ou × 2, état de référence, normes et b̄ résolus à nouveau. Δr̂* en points, E = +1, π* = 2 %. "
        "« Non robuste » : le verdict de 1 (a) bascule. « Verdict inchangé : manquée » n'est pas un bon résultat ; lire le "
        "nombre de cas tenus.",
        fb.COMPTES_PROSPECTIFS,
        _tableau(("configuration", "paramètre", "1 (a) (cas tenus)", "Δr̂*, θ_G", "Δr̂*, τ_H", "pire cas du critère 2",
                  "verdict de 1 (a)"), lignes),
        "a_I ne change que l'écart durable du niveau des prix, Δr̂*/a_I, en points de logarithme (θ_G, E = +1).",
        _tableau(("configuration", "a_I × 0,5", "a_I", "a_I × 2"), prix))


def _critere_10() -> str:
    comptes = [(essai.nom, *decompte(essai), _sci(max(float(np.max(np.abs(controle(essai).series[nom][:H] - controle(
        STATU_QUO).series[nom][:H]) / np.maximum(1.0, np.abs(controle(STATU_QUO).series[nom][:H]))))
        for nom in controle(STATU_QUO).series))) for essai in ESSAIS]
    dettes = []
    for nom in NOMS:
        conf = next(c for c in fb.CONFIGURATIONS if c.nom == nom)
        ligne = [nom, *(_n(reaction_a_la_dette(conf, E), 3, True) for E in (1.0, -1.0))]
        if conf.phi_b is None:
            dettes.append((*ligne, "—", "—", "sans objet"))
            continue
        reprise, cible = sauts_d_impot(conf)
        dettes.append((*ligne, _n(reprise, 2, True), _n(cible, 2, True),
                       replace(conf, forme="", phi_b=None).nom + " (φ_b = 0)"))
    return _section(
        "8. Critère 10 : décompte (mesure)",
        "D'après la fiche, § 3.0.1 et § 3.0.2. Référence : plus grand écart au contrôle du statu quo sur 720 pas sans choc. "
        "Critères du J3 et calages à rejuger, et ce que lit le joueur : non décomptés ici.",
        _tableau(("configuration", "paramètres nouveaux", "états nouveaux", "équations", "bornes", "décisions rouvertes",
                  "état de référence"), comptes),
        "Réaction totale : points de solde primaire par point de dette consolidée, de la référence à l'arrivée de E par la "
        "dépense, π* = 2 %, couverture comprise. Sauts d'impôt au premier tour, en points de production potentielle : reprise "
        "du rappel depuis l'arrivée de E = +1 sans rappel ; cible portée de 2 à 3 %.",
        _tableau(("configuration", "réaction, E = +1", "réaction, E = −1", "saut à la reprise", "saut, cible de 2 à 3 %",
                  "régime si le rappel est suspendu"), dettes))


def chiffres_a_remesurer() -> list[tuple[str, str, float]]:
    """Chiffres marqués [R] dans la fiche, § 1.1, § 2 et § 3.0 : (libellé, valeur écrite, remesure), statu quo, π* = 2 %."""
    sq, rendu = STATU_QUO, []
    for levier, anciens in (("theta_G", ("+1,42", "+1,21", "+0,84")), ("tau_H", ("+0,83", "+1,12", "+0,90"))):
        rendu += [(f"glissement, {SYMBOLES[levier]}, E = +1, tour {tour} (points)", ancien,
                   ecart(sq, permanent(sq, levier, 1.0), "glissement", tour))
                  for tour, ancien in zip(TOURS, anciens, strict=True)]
    for levier, y, C, au_tour_12 in (("theta_G", "+0,20", "−0,24", "1,44"), ("tau_H", "+0,23", "+1,20", "1,01")):
        choc = permanent(sq, levier, 1.0)
        rendu += [(f"y cumulé des tours 1 à 120, {SYMBOLES[levier]} (%)", y, cumul(sq, choc, "y", 120)),
                  (f"C^vol cumulé des tours 1 à 120, {SYMBOLES[levier]} (%)", C, cumul(sq, choc, "C_vol", 120)),
                  (f"y au tour 12, {SYMBOLES[levier]} (%)", au_tour_12, ecart(sq, choc, "y", 12))]
    a, b, r = poids_du_taux(sq)["glissement"]
    rendu += [("glissement maximal, taux + 1 point (points)", "−0,280", a),
              ("glissement maximal, dépense E = +1, tours 1 à 12 (points)", "+1,559", b),
              ("R, glissement", "0,18", r), ("R, y", "0,20", poids_du_taux(sq)["y"][2]),
              ("réaction du solde primaire à la dette, E = +1", "+0,108", reaction_a_la_dette(sq.conf, 1.0))]
    rendu += [(f"sortie du domaine, θ_G, E = {_n(E, 0, True)} (tour)", ancien,
               premier_tour(permanent(sq, "theta_G", E), "d_rho", SORTIES[1][2]))
              for E, ancien in ((3.0, "137"), (-3.0, "153"), (5.0, "59"), (-5.0, "69"))]
    relances = [fb.ecart_de_taux(sq.conf, PI, levier.nom, 3.0) for levier in fb.pdl.LEVIERS]
    rendu += [("Δr̂*, E = +3, π* = 2 %, plus petit des trois leviers (points)", "16,8", min(relances)),
              ("Δr̂*, E = +3, π* = 2 %, plus grand des trois leviers (points)", "22,7", max(relances)),
              ("Δr̂*, τ_H, E = +2, π* = 10 % (points)", "11,2", fb.ecart_de_taux(sq.conf, 0.10, "tau_H", 2.0))]
    return rendu


def motifs_du_critere_1() -> list[tuple[str, ...]]:
    """[R] du critère 1 au § 2 de la fiche : Δr̂* du statu quo, en points, et première condition manquée de 1 (a)."""
    lignes = []
    for pi, levier in fb.CAS:
        cellules = []
        for E in (1.0, -1.0, 2.0, -2.0, 3.0, -3.0, 5.0):
            if E not in fb.efforts(levier.nom):
                cellules.append("—")
                continue
            a, d = (f(STATU_QUO.conf, pi, levier.nom, E) for f in (fb.a_l_effort, fb.ecart_de_taux))
            cellules.append(" : ".join(x for x in (_n(d, 2, True) if d is not None else "", a.manque or "tenue") if x))
        lignes.append((_pct(pi), SYMBOLES.get(levier.nom, "θ_Tr"), *cellules))
    return lignes


def _remesures() -> str:
    lignes = []
    for libelle, ancien, x in chiffres_a_remesurer():
        decimales = len(ancien.partition(",")[2])
        lu = _n(x, decimales, ancien[0] in "+−")
        lignes.append((libelle, ancien, lu, _n(x, decimales + 2, ancien[0] in "+−"), "identique" if lu == ancien else "diffère"))
    for levier in LEVIERS:
        mention = mesure_7(STATU_QUO, levier, 1.0)[3]
        lignes.append((f"mention du critère 7, relance par {SYMBOLES[levier]}", "arbitrage", mention, "—",
                       "identique" if mention == "arbitrage" else "diffère"))
    return _section(
        "9. Chiffres marqués [R] de la fiche, remesurés",
        "Statu quo, π* = 2 % sauf mention. Sorties du domaine : |Δϱ_L| > 10 points. Causes des écarts, établies par l'expert "
        "pilote : la sonde comptait l'effort en points de production, non de PIB (+1,559 et tour 137) ; +0,20 vient d'un "
        "double arrondi, 0,1949 puis 0,195, et la mention du critère 7 en dépend.",
        _tableau(("grandeur", "valeur de la sonde [R]", "remesuré, même précision", "remesuré, deux décimales de plus",
                  "lecture"), lignes),
        "Critère 1 (a) au statu quo : Δr̂* à l'arrivée, en points, et première condition manquée. " + fb.COMPTES_PROSPECTIFS,
        _tableau(("π*", "levier", *(f"E = {E}" for E in ("+1", "−1", "+2", "−2", "+3", "−3", "+5"))),
                 motifs_du_critere_1()))


def _synthese() -> str:
    lignes = []
    for essai in ESSAIS:
        premiers = [premier_tour(permanent(essai, "theta_G", E), "d_rho", SORTIES[1][2]) for E in GRANDS_EFFORTS]
        b = _tenu(rejointe(essai, E).tenue for E in (1.0, -1.0))
        R = poids_du_taux(essai)
        lignes.append((
            essai.nom, "mesure : " + " ; ".join("—" if t is None else str(t) for t in premiers),
            _verdict(tenu_5a(essai)) + _depend_de_F8(essai, tenu_5a),
            _verdict(b) + _depend_de_F8(essai, lambda e: _tenu(rejointe(e, E).tenue for E in (1.0, -1.0))),
            _verdict(tenu_5c(essai)), _verdict(tenu_6a(essai)) + _depend_de_F8(essai, tenu_6a),
            "mesure : " + " ; ".join(m[3] if (m := mesure_7(essai, *choc)) else NON_MESURABLE for choc in CHOCS),
            "mesure : " + (NON_MESURABLE if R is None or not R_est_lu(essai) else f"R = {_n(R['glissement'][2], 2)}"),
            _verdict(tenu_9(essai))))
    return _section(
        "10. Synthèse",
        "1 (b) : tours où ∣Δϱ_L∣ dépasse 10 points, par θ_G, E = +3 ; −3 ; +5 ; −5. 7 : mentions pour θ_G, E = +1 ; −1, puis "
        "τ_H, E = +1 ; −1. 5 (d) : « aucune instabilité connue réintroduite » relève de l'expert pilote.",
        _tableau(("configuration", "1 (b)", "5 (a)", "5 (b)", "5 (c)", "6 (a)", "7", "8", "9"), lignes))


SECTIONS = (_critere_5, _critere_1b, _critere_6, _critere_7, _critere_8, _critere_9, _robustesse, _critere_10, _remesures,
            _synthese)


def _entete() -> str:
    return (
        "# Fermeture après un choc budgétaire permanent : stabilité et trajectoires (#317, étapes 2 à 4)\n\n"
        "Fiche `docs/blocs/fermeture_budgetaire.md`, § 2 et § 3.0. Socle complet, table T1, n_a = 12, ν_G = 1,15, état initial "
        "résolu ; trajectoires à π* = 2 %, un seul levier changé au tour 1. Simple mesure : aucune configuration n'est en lice "
        "après l'étape 1. Dette-1 et Dette-3 : non essayées aux étapes 2 et 3. « Capital » : T3 sur la productivité effective "
        "pour le verdict (F8), « T3 tendancielle » en lecture secondaire. Coefficients : "
        + " ; ".join(f"{fb.SYMBOLES[nom]} = {_n(g[1], 3)} ({' ; '.join(_n(x, 3) for x in g)})" for nom, g in fb.GRILLES.items())
        + ".")


def rendre() -> str:
    controler()
    return "\n\n".join((_entete(), *(section() for section in SECTIONS))) + "\n"


def publier(sortie: str) -> None:
    """Sortie sur la sortie standard ; son empreinte brute sur la sortie d'erreur."""
    sys.stdout.write(sortie)
    print(f"SHA-256 de la sortie : {hashlib.sha256(sortie.encode('utf-8')).hexdigest()}", file=sys.stderr)


def main() -> int:
    publier(rendre())
    print("Coût mesuré, ms par pays-pas (médiane de cinq mesures de 240 pas) : "
          + " ; ".join(f"{essai.nom} {cout_ms(essai):.2f}" for essai in ESSAIS), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

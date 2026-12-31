"""Critère 15 de la fiche 8 au moteur assemblé : signe, délai et ampleur d'une hausse de taux d'un point (#56).

**Objet.** Texte d'essai approuvé avant l'essai : `docs/blocs/banque_centrale.md`, § 9.6, annotation du 31/12/2026
(P730 à P732), qui fait foi pour le banc, les chocs, les configurations, les propriétés et le verdict. L'outil juge P1 et
P2 sous φ = 1, publie P3, le critère 19 (e) et les grandeurs sans verdict ; il n'interprète pas.

**Principe.** Moteur inchangé : `nations.assemblage`, état initial résolu, normalisation de référence, graine 0. Une
configuration est posée par `varier`, puis résolue (θ_G). Trajectoires, relevés et sorties d'`outils/fermeture_trajectoires.py`,
rayon d'`outils/linearisation.py`, bloc 8 à taux tenu et centres du test zéro des tests d'invariants, chargés par leur chemin.
(A) passe par le levier `ecart_taux`, règle en vigueur ; (B) et la variante exogène de (A) par le bloc à taux tenu, contre un
contrôle au même bloc tenu à i^ref = (1 + r̄)(1 + π*) − 1, valeur stationnaire.

**Conventions.** Tour n = pas n − 1. Écart d'un volume ou du prix : 100 (x/x_contrôle − 1), en % ; d'un taux ou du glissement :
différence, en points. Ratios publics et revenus : somme des 12 derniers tours sur le PIB des 12 derniers tours, dette à la clôture
(fiche 9, § 9.5). Un arrêt du moteur ou du noyau termine la trajectoire : il fait manquer une exigence dont il coupe la
fenêtre, et rend P3 « non lu ».

**Contrôles d'arrêt.** Admission de DETTE ÉLEVÉE avant tout choc ; à chaque tour exécuté de chaque trajectoire, le taux est
celui que le choc impose, au bit. Un seul manque lève `ControleNonTenu` et rien n'est publié (M48).

**Commande** : `uv run python outils/critere_15.py`, sans argument, quelques secondes sur quatre cœurs. Code 0, quel que soit le verdict, ou 1
sur un contrôle non tenu. Ni date ni durée dans la sortie ; son empreinte SHA-256 va sur la sortie d'erreur.
"""

from __future__ import annotations

import importlib.util
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import lru_cache
from multiprocessing import get_all_start_methods, get_context
from pathlib import Path

from nations.assemblage import socle as assemblage
from nations.blocs.finances_publiques import taux_de_reference
from nations.moteur import ordonnanceur as ordo
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES
from nations.noyau.grand_livre import ClotureDePhase
from nations.observation.observateur import FinDePas
from nations.observation.serie_test_zero import SerieDuTestZero
from nations.scenarios import initial


def _charger(nom: str):
    """Outil voisin, chargé par son chemin ; un module de même nom venu d'ailleurs est refusé."""
    chemin = Path(__file__).resolve().parent / f"{nom}.py"
    if nom in sys.modules:
        if Path(sys.modules[nom].__file__).resolve() != chemin:
            raise ImportError(f"module {nom} déjà chargé depuis {sys.modules[nom].__file__}, non {chemin}")
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    sys.modules[nom] = module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[nom]
        raise
    return module


ft = _charger("fermeture_trajectoires")
ControleNonTenu, _n, _tableau, _section, _tirets = ft.ControleNonTenu, ft._n, ft._tableau, ft._section, ft._tirets

N, FIN, DUREE = ft.N, ft.FIN_DE_PARTIE, ft.DUREE
POINT = 0.01  # un point de taux, par an
PHIS = (1.0, 0.0)
GRAINE = 0

# Seuils du texte d'essai ; ceux de P2 et de P3 sont ceux d'`outils/fermeture_trajectoires.py` (contrôlés par un test).
PRIX_A = 36  # tour de lecture du prix, branche (A)
FENETRE_P3, AVANT_P3 = 36, 35  # tours 1 à 36 pour y ; 1 à 35 pour le glissement
DEUX_CRANS, CRAN, TOUR_DU_PIC, TOUR_RESIDUEL = 0.2, 0.1, 24, 60  # critère 19 (e)
PAS_D_ADMISSION, SEUIL_D_ADMISSION = 720, 1e-9
TOURS_PUBLIES, TOURS_PUBLICS = (1, 2, 3, 12, 36, 120), (12, 36, 120)

NOMS = {"y": "y", "p": "P", "C_vol": "C^vol", "I_vol": "I^vol", "glissement": "glissement", "G_vol": "G^vol"}
SOURCES = {"WB": "salaires", "iD_DH": "intérêts des dépôts", "iB_BH": "intérêts des titres", "Div_F": "dividendes des entreprises",
           "Div_Bk": "dividendes de la banque", "Tr": "transferts", "T_H": "impôt (en moins)"}


# --- Configurations -----------------------------------------------------------------


@dataclass(frozen=True)
class Configuration:
    """Tables en vigueur à la cible `pi`, sauf les `reglages` (table, paramètre, valeur)."""

    nom: str
    pi: float
    reglages: tuple[tuple[str, str, float], ...] = ()


CONFIGURATIONS = (
    Configuration("CIBLE 0", 0.0), Configuration("CIBLE 2", 0.02), Configuration("CIBLE 10", 0.10),
    Configuration("DETTE ÉLEVÉE, épargne", 0.02, (("menages", "nu_H", 2.0), ("menages", "lambda_H", 0.22))),
    Configuration("DETTE ÉLEVÉE, crédit faible", 0.02, (("investissement", "lv_etoile", 0.1),)))
CIBLE_2 = CONFIGURATIONS[1]


@lru_cache(maxsize=None)
def resoudre(conf: Configuration, phi: float) -> initial.EtatInitial:
    """État initial résolu et tables alignées ; les réglages sont relus sur les tables."""
    tables = PARAMETRES_DE_REFERENCE
    reglages = (("banque_centrale", "pi_etoile", conf.pi), ("finances_publiques", "phi", phi), *conf.reglages)
    for table, nom, valeur in reglages:
        tables = replace(tables, **{table: varier(getattr(tables, table), **{nom: valeur})})
    lin = ft.modules().lin
    resolu = initial.etat_initial(tables, initial.NORMALISATION_DE_REFERENCE, identifiant="A", graine=GRAINE)
    lin.controler_activite(resolu.parametres, {(table, nom): valeur for table, nom, valeur in reglages})
    return resolu


# --- Trajectoires -------------------------------------------------------------------


class Releve(ft.Releve):
    """Relevé d'`outils/fermeture_trajectoires.py`, plus G^vol, les intérêts sur titres et le revenu des ménages par source."""

    def __init__(self, etat, tau_H: float) -> None:
        super().__init__(etat, tau_H)
        self._termes: dict[str, float] = {}

    def relever(self, e) -> None:
        if type(e) is ClotureDePhase:
            self._termes.update(terme for _, termes in e.montants for terme in termes)
        elif type(e) is FinDePas:
            t = self._termes
            valeurs = {"G_vol": dict(e.variables_du_pas)["G_vol"], "interets": t["iB_BH"] + t["iB_BBk"] + t["iB_BCB"],
                       **{nom: t[nom] for nom in SOURCES if nom != "T_H"}}
            for nom, x in valeurs.items():
                self.series.setdefault(nom, []).append(x)
            self._termes = {}
        super().relever(e)


@dataclass(frozen=True)
class Choc:
    """Écart du taux, en points, par paliers (premier tour, écart). Règle en vigueur : écart à la prescription, par le levier ;
    `tenu` : écart à la valeur stationnaire, règle désactivée."""

    paliers: tuple[tuple[int, float], ...]
    tenu: bool = False

    def au_tour(self, tour: int) -> float:
        return POINT * next(h for debut, h in reversed(self.paliers) if debut <= tour)


TEMPORAIRE, PERMANENT, NUL = ((1, 1.0), (DUREE + 1, 0.0)), ((1, 1.0),), ((1, 0.0),)
A, B, A_EXOGENE = Choc(TEMPORAIRE), Choc(PERMANENT, tenu=True), Choc(TEMPORAIRE, tenu=True)
CHOCS = {"(A)": A, "(B)": B, "(A) à taux exogène": A_EXOGENE}
VARIANTES = {"écart de +1 point maintenu 120 tours, règle active": Choc(PERMANENT),
             "(A) avec −1 point": Choc(((1, -1.0), (DUREE + 1, 0.0))), "(A) avec +4 points": Choc(((1, 4.0), (DUREE + 1, 0.0)))}


def taux_stationnaire(conf: Configuration, phi: float) -> float:
    bc = resoudre(conf, phi).parametres.banque_centrale
    return taux_de_reference(bc.r_bar.valeur, bc.pi_etoile.valeur)


def exiger_le_taux(choc: Choc, traj, stationnaire: float, quoi: str) -> None:
    """À chaque tour exécuté, i_CB est au bit la prescription du tour ou la valeur stationnaire, plus l'écart du choc (M48)."""
    if not traj.executes:
        raise ControleNonTenu(f"{quoi} : aucun tour exécuté, {traj.refus}")
    for tour in range(1, traj.executes + 1):
        base = stationnaire if choc.tenu else traj.au_tour("i_regle", tour)
        lu, attendu = traj.au_tour("i_CB", tour), base + choc.au_tour(tour)
        if lu != attendu:
            raise ControleNonTenu(f"{quoi} : choc non injecté au tour {tour}, i_CB = {lu!r}, {attendu!r} attendu")


@lru_cache(maxsize=None)
def trajectoire(conf: Configuration, phi: float, choc: Choc):
    """120 tours depuis l'état résolu, taux contrôlé à chaque tour."""
    resolu, i_0 = resoudre(conf, phi), taux_stationnaire(conf, phi)
    segments = []
    for debut, _ in choc.paliers:
        ecart, blocs = choc.au_tour(debut), assemblage.blocs_du_socle_complet()
        if choc.tenu:
            t78 = ft.modules().t78
            bloc_8 = t78.bloc_8_a_taux_tenu(lambda i_regle, taux=i_0 + ecart: taux, t78._taux_neutre_inchange)
            blocs = tuple(bloc_8 if b.declaration.radical == "banque_centrale" else b for b in blocs)
        o = ordo.assembler(PHASES, blocs, resolu.parametres, assemblage.ENTREES_DU_SOCLE)
        segments.append((debut - 1, o, 0.0 if choc.tenu else ecart))
    traj = ft.derouler(segments, resolu.etat, FIN, Releve)
    exiger_le_taux(choc, traj, i_0, f"{conf.nom}, φ = {phi:g}, {choc}")
    return traj


@dataclass(frozen=True)
class Paire:
    """Trajectoire choquée et son contrôle apparié : même configuration, même φ, même règle ou même taux tenu."""

    choc: object  # `fermeture_trajectoires.Trajectoire`
    controle: object

    @property
    def executes(self) -> int:
        return min(self.choc.executes, self.controle.executes)

    @property
    def arrets(self) -> str:
        return " ; ".join(f"{nom} : {t.refus}" for nom, t in (("choc", self.choc), ("contrôle", self.controle)) if t.refus)

    def ecart(self, nom: str, tour: int) -> float | None:
        """% pour un volume ou le prix, points sinon ; None après un arrêt."""
        x, x0 = self.choc.au_tour(nom, tour), self.controle.au_tour(nom, tour)
        if x is None or x0 is None:
            return None
        return 100 * (x / x0 - 1) if nom in (*ft.VOLUMES, "G_vol") else 100 * (x - x0)

    def ecarts(self, nom: str, fin: int) -> list[float] | None:
        """Tours 1 à `fin` ; None si l'une des deux s'arrête avant."""
        return None if fin > self.executes else [self.ecart(nom, tour) for tour in range(1, fin + 1)]

    def cumul(self, nom: str, fin: int) -> float | None:
        """100 (Σx/Σx_contrôle − 1), tours 1 à `fin`, en %."""
        if fin > self.executes:
            return None
        return 100 * (float(self.choc.series[nom][:fin].sum()) / float(self.controle.series[nom][:fin].sum()) - 1)

    def premier(self, nom: str) -> int | None:
        """Tour du premier écart supérieur à 1e−12 en relatif, tours exécutés."""
        return next((t for t in range(1, self.executes + 1)
                     if abs(self.choc.au_tour(nom, t) / self.controle.au_tour(nom, t) - 1) > ft.TOL), None)

    def part_du_pib(self, nom: str, tour: int) -> float | None:
        """Écart, en points de PIB annuel (somme des 12 derniers tours) ; `B` est lue à la clôture."""
        if tour > self.executes:
            return None

        def part(t) -> float:
            fenetre = slice(tour - N, tour)
            numerateur = t.series[nom][tour - 1] if nom == "B" else t.series[nom][fenetre].sum()
            return float(numerateur / t.series["PIB"][fenetre].sum())
        return 100 * (part(self.choc) - part(self.controle))


def paire(conf: Configuration, phi: float, choc: Choc) -> Paire:
    return Paire(trajectoire(conf, phi, choc), trajectoire(conf, phi, Choc(NUL, choc.tenu)))


# --- Propriétés ---------------------------------------------------------------------


@dataclass(frozen=True)
class Constat:
    """Une grandeur d'une propriété ; `tenu` None : mesure non lue."""

    propriete: str
    grandeur: str
    unite: str
    denominateur: str
    fenetre: str
    valeur: float | int | None
    seuil: str
    tenu: bool | None


def p1(paire: Paire, tenue: bool) -> list[Constat]:
    """P1, signe : un arrêt dans la fenêtre fait manquer l'exigence."""
    lus = ([("P, écart", "%", "P du contrôle", f"tour {FIN}", paire.ecart("p", FIN)),
            ("glissement, écart", "point", "P_{t−12}", f"tour {FIN}", paire.ecart("glissement", FIN))] if tenue else
           [("production cumulée, 100 (Σy/Σy_contrôle − 1)", "%", "Σy du contrôle", f"tours 1 à {DUREE}", paire.cumul("y", DUREE)),
            ("P, écart", "%", "P du contrôle", f"tour {PRIX_A}", paire.ecart("p", PRIX_A))])
    return [Constat("P1", *lu, "< 0", lu[-1] is not None and lu[-1] < 0) for lu in lus]


def p2(paire: Paire) -> list[Constat]:
    """P2, délai : tour du premier écart, sur 120 tours exécutés."""
    rendu = []
    for nom, (tot, tard) in ft.PREMIERS_ECARTS.items():
        tour = paire.premier(nom)
        seuil = f"tour {tot}" if tot == tard else f"tour {tot} au plus tôt" if tard > FIN else f"tours {tot} à {tard}"
        rendu.append(Constat("P2", f"{NOMS[nom]}, premier écart > 1e−12", "tour", "valeur du contrôle", f"tours 1 à {FIN}", tour, seuil,
                             paire.executes >= FIN and tour is not None and tot <= tour <= tard))
    return rendu


def pic(ecarts: list[float] | None) -> tuple[float, int] | None:
    """(écart de plus grande valeur absolue, son tour)."""
    return None if ecarts is None else max(((x, t) for t, x in enumerate(ecarts, 1)), key=lambda c: abs(c[0]))


def _pic_attendu(ecarts: list[float] | None, unite: str) -> str:
    """Tour et signe du maximum ; si c'est une hausse, plus grand écart du signe attendu, une baisse, et son tour."""
    if ecarts is None:
        return ""
    x, tour = pic(ecarts)
    if x < 0:
        return f", baisse, tour {tour}"
    bas = min(ecarts)
    return f", rebond (hausse), tour {tour} ; plus forte baisse {_n(bas, 3, True)} {unite}, tour {ecarts.index(bas) + 1}"


def p3(paire: Paire, tenue: bool) -> list[Constat]:
    """P3, ordre de grandeur : en valeur absolue, signe et tour publiés."""
    y, g = paire.ecarts("y", FENETRE_P3), paire.ecarts("glissement", AVANT_P3)
    lus = [("y", y, "%", "y du contrôle", FENETRE_P3, ft.P3_PLAFOND if tenue else ft.P3_PRODUCTION)]
    if not tenue:
        lus.append(("glissement", g, "point", "P_{t−12}", AVANT_P3, ft.P3_GLISSEMENT))
    rendu = []
    for nom, x, unite, denominateur, fin, seuil in lus:
        valeur = None if x is None else pic(x)[0]
        dedans = None if valeur is None else abs(valeur) <= seuil if tenue else abs(valeur) >= seuil
        rendu.append(Constat("P3", f"plus grand ∣écart∣ de {nom}{_pic_attendu(x, unite)}", unite, denominateur, f"tours 1 à {fin}", valeur,
                             f"∣·∣ {'≤' if tenue else '≥'} {_n(seuil, 1)}", dedans))
    return rendu


def constats(paire: Paire, tenue: bool) -> list[Constat]:
    return [*p1(paire, tenue), *p2(paire), *p3(paire, tenue)]


@dataclass(frozen=True)
class Critere19e:
    """Critère 19 (e) sous le choc (A). Écart résiduel |e_60| ; ē = 0 est écrit pour φ = 1, et sans objet sans arrivée."""

    pic_court: dict[str, float | None]  # tours 1 à 12
    pics: dict[str, tuple[float, int] | None]  # tours 1 à 120
    residuel: dict[str, float | None]  # tour 60
    rayon: float

    @property
    def i(self) -> bool | None:
        x = self.pic_court.values()
        return None if None in x else any(abs(e) >= DEUX_CRANS for e in x)

    @property
    def ii(self) -> bool | None:
        return None if None in self.pics.values() else all(tour <= TOUR_DU_PIC for _, tour in self.pics.values())

    @property
    def iii(self) -> str:
        if self.rayon >= 1:
            return "sans arrivée, (iii) sans objet"
        t = ft.tac.ml().modules().lin.demi_vie(self.rayon)
        if t <= TOUR_RESIDUEL:
            return f"demi-vie {_n(t, 0)} tours, sans déclaration"
        x = self.residuel.values()
        signal = "non lu" if None in x else "signalé à `jeu`" if any(abs(e) > CRAN for e in x) else "sous le cran"
        return f"demi-vie {_n(t, 0)} tours, déclarée ; {signal}"


def critere_19e(paire: Paire, rayon: float) -> Critere19e:
    noms = ("y", "glissement")
    court = {nom: pic(paire.ecarts(nom, DUREE)) for nom in noms}
    return Critere19e({nom: x and x[0] for nom, x in court.items()}, {nom: pic(paire.ecarts(nom, FIN)) for nom in noms},
                      {nom: paire.ecart(nom, TOUR_RESIDUEL) for nom in noms}, rayon)


@lru_cache(maxsize=None)
def rayons(conf: Configuration, phi: float) -> dict[str, float]:
    """Rayon du critère S1 (J3) dans chaque régime de l'emploi, sans choc."""
    r, lin = resoudre(conf, phi), ft.modules().lin
    try:
        lu = lin.lecture_du_socle(r.etat, assemblage.assembler(r.parametres), conf.pi, assemblage.ENTREES_SANS_SCENARIO)
    except lin.LinearisationRefusee as exc:
        raise ControleNonTenu(f"{conf.nom}, φ = {phi:g} : linéarisation refusée, {type(exc).__name__} : {exc}") from exc
    return {regime: lecture.rayon for regime, lecture in lu.lectures.items()}


# --- Admission de DETTE ÉLEVÉE ------------------------------------------------------


@dataclass(frozen=True)
class Admission:
    """Tenue de l'état résolu sans choc : plus grand écart d'une grandeur du test zéro à sa valeur résolue, sur 720 pas."""

    pas: int
    arret: str
    pire: float  # relatif si la valeur résolue n'est pas nulle, absolu sinon
    grandeur: str
    rayons: dict[str, float]

    @property
    def tenue(self) -> bool:
        return self.pas == PAS_D_ADMISSION and self.pire <= SEUIL_D_ADMISSION and all(
            ft.modules().lin.verdict_s1(x) == "< 1" for x in self.rayons.values())


def admettre(conf: Configuration) -> Admission:
    """Sous φ = 1 ; un refus du résolveur se propage."""
    etat, tables = resoudre(conf, 1.0).etat, resoudre(conf, 1.0).parametres
    serie = SerieDuTestZero(etat, pas_par_an=tables.cadre.pas_par_an, r_bar=tables.banque_centrale.r_bar.valeur)
    arret = ""
    try:
        assemblage.derouler(etat, PAS_D_ADMISSION, assemblage.assembler(tables), serie)
    except (ft.ArretNoyau, ft.ArretMoteur) as exc:
        arret = f"{type(exc).__name__} : {exc}"
    # Une grandeur nulle à l'état résolu ne l'est qu'à l'arrondi près : son écart se lit en absolu.
    pire = max(((abs(x - centre) if abs(centre) <= ft.TOL else abs(x / centre - 1), nom)
                for nom, centre in ft.modules().zero.centres(tables).items() for _, x in serie.serie(nom)), default=(math.inf, "aucune"))
    return Admission(len(serie.pas()), arret, *pire, rayons(conf, 1.0))


def ratios_de_dette(conf: Configuration) -> tuple[float, ...]:
    """Ratios de l'état résolu, en % : dette brute et consolidée, dépôts des ménages (ouverture, 12 × PIB du pas), dépense publique et
    intérêts (PIB), puis dette brute affichée (clôture, 12 tours, au tour 12 du contrôle)."""
    e, t = initial.resolution(resoudre(conf, 1.0).parametres, initial.NORMALISATION_DE_REFERENCE).etat, trajectoire(conf, 1.0, Choc(NUL))
    o = resoudre(conf, 1.0).etat
    annuel = N * e.PIB
    return tuple(100 * x for x in ((o.B_H + o.B_Bk + o.B_CB) / annuel, t.series["B"][N - 1] / t.series["PIB"][:N].sum(), e.D_c / annuel,
                                   e.D_H / annuel, e.G / e.PIB, e.interets / e.PIB))


# --- Mesure d'une configuration -----------------------------------------------------


@dataclass(frozen=True)
class Mesure:
    """Tout ce que l'outil publie d'une configuration sous un φ ; valeurs simples, transmises entre processus."""

    conf: Configuration
    phi: float
    constats: dict[str, list[Constat]]  # (A), (B)
    arrets: dict[str, str]
    ecarts: list[tuple[str, ...]]
    complements: list[tuple[str, ...]]
    publiques: list[tuple[str, ...]]
    revenus: list[tuple[str, ...]]
    critere_19e: Critere19e

    @property
    def tete(self) -> tuple[str, str]:
        return self.conf.nom, _n(self.phi, 0)


def lignes_d_ecarts(tete: tuple[str, ...], p: Paire) -> list[tuple[str, ...]]:
    return [(*tete, NOMS[nom], "point" if nom == "glissement" else "%", *(_tirets(p.ecart(nom, t), 3) for t in TOURS_PUBLIES),
             str(p.premier("p" if nom == "glissement" else nom) or "aucun")) for nom in ("y", "p", "C_vol", "I_vol", "glissement")]


def ligne_de_complements(tete: tuple[str, ...], p: Paire) -> tuple[str, ...]:
    y, i = p.ecarts("y", DUREE), p.choc.series["i_CB"]
    return (*tete, _tirets(p.ecart("G_vol", 1), 3), _tirets(p.cumul("y", DUREE), 3), _tirets(None if y is None else sum(y) / DUREE, 3),
            _tirets(p.cumul("C_vol", DUREE), 3), _tirets(p.cumul("C_vol", PRIX_A), 3),
            f"{_n(100 * float(i.min()), 2)} (tour {int(i.argmin()) + 1})", str(int((i < 0).sum())), p.arrets or "aucun")


def mesurer(conf: Configuration, phi: float) -> Mesure:
    tete = (conf.nom, _n(phi, 0))
    paires = {nom: paire(conf, phi, choc) for nom, choc in CHOCS.items()}
    publiques = [(*tete, nom, libelle, *(_tirets(p.part_du_pib(serie, t), 3) for t in TOURS_PUBLICS))
                 for nom, p in paires.items()
                 for libelle, serie in (("dette publique brute", "B"), ("charge d'intérêts", "interets"), ("impôt des ménages", "T_H"))]
    revenus = [] if phi else [(conf.nom, nom, libelle, *(_tirets(p.part_du_pib(serie, t), 3) for t in TOURS_PUBLICS))
                              for nom, p in paires.items() for serie, libelle in SOURCES.items()]
    return Mesure(conf, phi, {nom: constats(paires[nom], CHOCS[nom].tenu) for nom in ("(A)", "(B)")},
                  {nom: p.arrets for nom, p in paires.items()},
                  [x for nom, p in paires.items() for x in lignes_d_ecarts((*tete, nom), p)],
                  [ligne_de_complements((*tete, nom), p) for nom, p in paires.items()], publiques, revenus,
                  critere_19e(paires["(A)"], max(rayons(conf, phi).values())))


def tenue(mesure: Mesure, branche: str, propriete: str) -> bool:
    """Exigence P1 ou P2 d'une branche ; sans objet sous φ = 0."""
    if mesure.phi != 1.0:
        raise ValueError(f"{mesure.conf.nom}, φ = {mesure.phi:g} : aucun verdict sous φ = 0")
    return all(c.tenu for c in mesure.constats[branche] if c.propriete == propriete)


def critere_tenu(mesures: list[Mesure]) -> bool:
    """P1 et P2 dans les cinq configurations, sous (A) et (B) ; aucune compensation."""
    jugees = [m for m in mesures if m.phi == 1.0]
    if [m.conf for m in jugees] != list(CONFIGURATIONS):
        raise ValueError(f"cinq configurations attendues sous φ = 1, {[m.conf.nom for m in jugees]} reçues")
    return all(tenue(m, branche, propriete) for m in jugees for branche in m.constats for propriete in ("P1", "P2"))


# --- Sortie -------------------------------------------------------------------------


def _valeur(c: Constat) -> str:
    return "—" if c.valeur is None else str(c.valeur) if c.unite == "tour" else _n(c.valeur, 3, True)


def _verdict(c: Constat, phi: float) -> str:
    if phi != 1.0:
        inverse = c.propriete == "P1" and c.valeur is not None and c.valeur >= 0
        return "sans verdict" + (" ; signe inversé" if inverse else "")
    if c.propriete == "P3":
        return "non lu" if c.tenu is None else "dans la fourchette" if c.tenu else "hors fourchette"
    return "tenu" if c.tenu else "non tenu"


ENTETES = ("configuration", "φ", "branche", "propriété", "grandeur", "unité", "dénominateur", "fenêtre", "valeur", "seuil", "verdict")


def _detail(mesures, proprietes) -> str:
    return _tableau(ENTETES, [(*m.tete, nom, c.propriete, c.grandeur, c.unite, c.denominateur, c.fenetre, _valeur(c), c.seuil,
                               _verdict(c, m.phi)) for m in mesures for nom, lus in m.constats.items() for c in lus
                              if c.propriete in proprietes])


def _oui(x: bool | None) -> str:
    return "non lu" if x is None else "tenu" if x else "non tenu"


def _admission(admissions) -> str:
    lignes = [(conf.nom, str(a.pas), f"{a.pire:.1e}".replace(".", ",").replace("-", "−"), a.grandeur,
               *(_n(x, 6) for x in a.rayons.values()), "admise") for conf, a in admissions]
    return _section("Admission de DETTE ÉLEVÉE, avant tout choc", "Résolveur sans refus ; φ = 1.", _tableau(
        ("configuration", "pas sans choc", "plus grand écart à l'état résolu", "grandeur", *(f"rayon, {r}" for r in admissions[0][1].rayons),
         "verdict"), lignes), "État résolu, en % du PIB annuel :", _tableau(
        ("configuration", "dette brute, ouverture", "dette brute affichée", "dette consolidée", "dépôts des ménages", "dépense publique",
         "intérêts"), [(c.nom, *(_n(x, 2) for x in ratios_de_dette(c))) for c in (CIBLE_2, *(conf for conf, _ in admissions))]))


def _critere_19e(mesures) -> str:
    lignes = []
    for m in mesures:
        c = m.critere_19e
        lignes.append((*m.tete, *(_tirets(c.pic_court[nom], 3) for nom in c.pic_court), _oui(c.i),
                       *("—" if x is None else f"{_n(x[0], 3, True)} (tour {x[1]})" for x in c.pics.values()), _oui(c.ii),
                       *(_tirets(x, 3) for x in c.residuel.values()), _n(c.rayon, 6), c.iii))
    return _section("Critère 19 (e), choc (A) (mesure)", "y en %, glissement en points. ē = 0 sous φ = 1 ; le texte ne l'écrit pas sous φ = 0.",
                    _tableau(("configuration", "φ", "y, tours 1 à 12", "glissement, tours 1 à 12", "(i)", "pic de y", "pic du glissement",
                              "(ii)", "y, tour 60", "glissement, tour 60", "rayon sans choc", "(iii)"), lignes))


def _variantes() -> str:
    paires = {nom: paire(CIBLE_2, 1.0, choc) for nom, choc in VARIANTES.items()}
    return _section("Variantes à π* = 2 % et φ = 1 (sans verdict)", _tableau(
        ("variante", *ENTETES_D_ECARTS), [x for nom, p in paires.items() for x in lignes_d_ecarts((nom,), p)]), _tableau(
        ("variante", *ENTETES_DES_COMPLEMENTS), [ligne_de_complements((nom,), p) for nom, p in paires.items()]))


ENTETES_D_ECARTS = ("grandeur", "unité", *(f"tour {t}" for t in TOURS_PUBLIES), "premier écart (tour)")
ENTETES_DES_COMPLEMENTS = ("G^vol, tour 1 (%)", "Σy, tours 1 à 12 (%)", "y, moyenne des 12 écarts (%)", "ΣC^vol, 1 à 12 (%)", "ΣC^vol, 1 à 36 (%)",
                           "plus bas i_CB (%)", "tours où i_CB < 0", "arrêt")


def coeurs() -> int:
    return len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1


def tout_mesurer() -> tuple[list, list[Mesure]]:
    """Admissions, puis mesures, φ = 1 d'abord ; en parallèle, dans un ordre fixe ; à la suite sans « fork » (Windows)."""
    cas = [(conf, phi) for phi in PHIS for conf in CONFIGURATIONS]
    elevees = [conf for conf in CONFIGURATIONS if conf.reglages]
    ft.modules()
    if "fork" not in get_all_start_methods():
        admissions = [admettre(conf) for conf in elevees]
        exiger_l_admission(elevees, admissions)
        return list(zip(elevees, admissions)), [mesurer(*c) for c in cas]
    with ProcessPoolExecutor(min(coeurs(), len(cas)), get_context("fork")) as calcul:
        admissions = list(calcul.map(admettre, elevees))
        exiger_l_admission(elevees, admissions)
        return list(zip(elevees, admissions)), list(calcul.map(mesurer, *zip(*cas)))


def exiger_l_admission(elevees, admissions) -> None:
    for conf, a in zip(elevees, admissions, strict=True):
        if not a.tenue:
            raise ControleNonTenu(f"{conf.nom} non admise avant tout choc : {a}")


def rendre() -> str:
    admissions, mesures = tout_mesurer()
    jugees, publiees = [m for m in mesures if m.phi == 1.0], [m for m in mesures if m.phi != 1.0]
    synthese = [(m.conf.nom, nom, *(f"{p} {_oui(tenue(m, nom, p))}" for p in ("P1", "P2")), m.arrets[nom] or "aucun")
                for m in jugees for nom in m.constats]
    return "\n\n".join((
        "# Critère 15 de la fiche 8 au moteur assemblé : hausse de taux d'un point (#56)\n\nTexte d'essai : `docs/blocs/banque_centrale.md`, "
        "§ 9.6, annotation du 31/12/2026 (P730 à P732).",
        _section("Verdict, φ = 1", _tableau(("configuration", "branche", "P1, signe", "P2, délai", "arrêt"), synthese),
                 f"**Critère 15 : {'tenu' if critere_tenu(mesures) else 'non tenu'}.**"),
        _section("P1 et P2, φ = 1 (exigences)", _detail(jugees, ("P1", "P2"))),
        _section("P3, φ = 1 (mesure)", _detail(jugees, ("P3",))), _critere_19e(mesures),
        _section("φ = 0, sans verdict", _detail(publiees, ("P1", "P2", "P3"))), _admission(admissions),
        _section("Écarts au contrôle (sans verdict)", "Premier écart du glissement : celui du prix.", _tableau(
            ("configuration", "φ", "choc", *ENTETES_D_ECARTS), [x for m in mesures for x in m.ecarts])),
        _section("Compléments (sans verdict)", _tableau(("configuration", "φ", "choc", *ENTETES_DES_COMPLEMENTS),
                                                        [x for m in mesures for x in m.complements])),
        _section("Finances publiques (sans verdict)", "Écarts en points de PIB annuel (12 derniers tours), dette à la clôture.", _tableau(
            ("configuration", "φ", "choc", "grandeur", *(f"tour {t}" for t in TOURS_PUBLICS)), [x for m in mesures for x in m.publiques])),
        _section("Revenu des ménages par source, φ = 0 (sans verdict)", "Écarts en points de PIB annuel (12 derniers tours).", _tableau(
            ("configuration", "choc", "source", *(f"tour {t}" for t in TOURS_PUBLICS)), [x for m in publiees for x in m.revenus])),
        _variantes())) + "\n"


def main() -> int:
    ft.publier(rendre())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

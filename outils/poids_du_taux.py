"""Poids du taux directeur : voies V3 et V5, couples lecture × voie, liste B et étapes b à d (#337, lot B).

**Objet.** Fiche `docs/blocs/taux_et_anticipations.md`, critères validés (§ 2, P697), plan du § 3.0.4. Étape b : voies sous
S0. Étape c : voies sous EM-R, classée première par `outils/lecture_inflation.py`. Étape d : la finaliste du tri (§ 2.7) avec
Dette-2, puis A4 et A8 sans Dette-2. L'outil ne recommande rien. A10 et B10 sont des textes.

**Principe.** Moteur inchangé : V3 est le bloc réel des ménages à η_D de la table (M54, #340), V5 une voie
d'`outils/blocs_des_options.py` ; liste A, verdicts et tri d'un exemplaire neuf
d'`outils/lecture_inflation.py`, où la composition des blocs reçoit la voie et la table des exigences la liste B. Une exigence
des deux listes est une seule ligne (P698). Toutes les tables sont à φ_b = 0 (#338) : « Dette-2 » est la composition de la fiche,
non le rappel du moteur, et aucune mesure n'est celle du moteur à la table en vigueur. Couples mesurés en parallèle, rendus dans un ordre fixe.

**Conventions** (§ 2) : celles de la liste A. Taux décidé à h points de sa prescription : levier `ecart_taux` = 0,01 h, le même
sous toute lecture ; action intégrale non réinitialisée, comme au critère 15. B1 : l'arrivée en forme
fermée est rejouée un pas par le moteur sous chaque vitesse et chaque gain ; un résidu nul prouve la même arrivée.

**Commande** : `uv run python outils/poids_du_taux.py`, sans argument, environ 16 minutes sur quatre cœurs. Code 1, et rien de
publié, si un contrôle d'arrêt manque. Ni date ni durée dans la sortie ; coût par pays-pas et empreinte sur la sortie d'erreur.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product
from multiprocessing import get_all_start_methods, get_context, pool
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple

from nations.assemblage import socle as assemblage
from nations.moteur.parametres import varier
from nations.scenarios import initial

_li = importlib.util.spec_from_file_location("lecture_inflation_des_couples",
                                             Path(__file__).resolve().parent / "lecture_inflation.py")
sys.modules[_li.name] = li = importlib.util.module_from_spec(_li)  # exemplaire neuf, comme les outils qu'il charge
_li.loader.exec_module(li)
sys.modules[li.ft.__name__] = li.ft  # ses essais passent d'un processus à l'autre
ft, fb, fc, bo, PI, FIN, CRAN = li.ft, li.fb, li.fc, li.bo, li.PI, li.FIN, li.CRAN
Constat, _n, _tableau, _section, _tirets = li.Constat, li._n, li._tableau, li._section, li._tirets

GRILLE_ETA_R = (3.5, 7.0, 14.0)  # V5, par unité de taux réel annuel (§ 3.0.3) ; ε de V3 : `fb.GRILLES`
SEUIL_B1 = 1e-6  # relatif


# --- Couples ------------------------------------------------------------------------


@dataclass(frozen=True)
class Configuration(li.Configuration):
    """Lecture de l'inflation et voie du taux. `detenue` : ε agit sur la richesse détenue (V3, bloc réel à η_D = ε), non sur la
    richesse visée (forme 2 de T2) ; les deux ont la même arrivée, donc la même forme fermée. `eta_r` : valeur de V5."""

    detenue: bool = False
    eta_r: float | None = None

    @property
    def nom(self) -> str:
        voies = (("V3", self.detenue), ("forme 2", self.eps and not self.detenue), ("V5", self.eta_r), (self.forme, self.forme))
        return " × ".join((self.lecture, *(nom for nom, posee in voies if posee)))

    @property
    def table(self) -> dict[str, float]:
        return {**super().table, "eta_D": self.eps} if self.detenue else super().table


def composer(assemblage, conf, cad, **options):
    """Blocs réels, option de T2, V5, puis lecture : H4 lit l'inflation que lisent les ménages."""
    blocs = bo.blocs_de_l_option(assemblage, replace(conf, eps=None) if conf.detenue else conf, cad, **options)
    return bo.blocs_de_la_lecture(bo.blocs_de_la_voie(
        blocs, conf.eta_r and conf.eta_r / fb.es.Parametres().eta_r), conf.lecture, conf.a_pi)


li._composer, ft.blocs_des_options = composer, SimpleNamespace(blocs_de_l_option=composer)
S0 = li.S0 = ft.STATU_QUO = ft.Essai(Configuration())

# Ordre des décisions rouvertes (§ 3.0), qui départage à égalité : aucune ; M28 ; M27 (d), M34, C14 ; puis celles d'EM-R en plus.
S0_V5, S0_V3, EMR_V5, EMR_V3 = VOIES = tuple(
    ft.Essai(Configuration(lecture=lecture, **voie)) for lecture in ("S0", "EM-R")
    for voie in ({"eta_r": GRILLE_ETA_R[1]}, {"eps": fb.CENTRE["eps"], "detenue": True}))
COUPLES, FORME_2 = (S0, *VOIES), ft.Essai(Configuration(eps=fb.CENTRE["eps"]))


def extremites(essai) -> list[tuple[str, object]]:
    """Extrémités de la grille de chaque coefficient, un à la fois : ceux de T2, puis η_r."""
    grille = (GRILLE_ETA_R[0], GRILLE_ETA_R[2]) if essai.conf.eta_r else ()
    return ft.extremites(essai) + [(f"η_r = {_n(x, 1)}", replace(essai, conf=replace(essai.conf, eta_r=x))) for x in grille]


# --- B1 et B2 -----------------------------------------------------------------------


def etat_d_arrivee(essai, pi: float, s):
    """État du moteur à l'ouverture d'une arrivée `s` en forme fermée (`fb.Solution`), construit comme l'état initial résolu."""
    entrees = fb.es.entrees_stationnaires(replace(s.par, eta_r=essai.conf.eta_r or s.par.eta_r))
    o = fb.resolveur.ouverture(fb.resolveur.etat_stationnaire(
        entrees, s.r, s.etat.rho_bar_L, fb.cadre(essai.conf, pi, pi).rho_bar_D, fb.B_BAR_SANS_RAPPEL), entrees)._asdict()
    postes = {nom: o[nom] for nom in initial.cat.NOMS_POSTES}
    nettes = {initial.cat.VALEUR_NETTE_FLUX[x]: initial.idt.valeur_nette_stock(postes, x) for x in initial.cat.SECTEURS}
    return replace(ft.branche(pi).etat, registre_prix=o["registre"], **postes, **nettes,
                   **{v.nom: o[initial.OUVERTURE_DES_VARIABLES[v.nom]] for v in initial.schema.VARIABLES_DES_BLOCS})


def residu_a_l_arrivee(essai, pi: float, levier: str, E: float, s, facteurs: tuple = ()) -> float:
    """Résidu relatif d'un pas du moteur depuis l'arrivée, sous des vitesses ou des gains × facteurs ; infini s'il refuse."""
    lin, tables = ft.modules().lin, ft.branche(pi, facteurs).ordonnanceur.parametres
    fp, x = tables.finances_publiques, fb.valeur_du_levier(pi, levier, E)
    tables = replace(tables, finances_publiques=varier(fp, **{levier: fp.theta_G * x if levier == "theta_G" else x}))
    try:
        return lin.residu_point_fixe(lin.carte_du_moteur(etat_d_arrivee(essai, pi, s), ft.assembler(essai, pi, tables),
                                     lin.coordonnees_du_socle(ft.N), pi, assemblage.ENTREES_SANS_SCENARIO))
    except (ft.ArretNoyau, ft.ArretMoteur):
        return math.inf


def coefficient_de_richesse(essai, s, facteur: float) -> float:
    """Pente de C^règle en Ṽ à l'arrivée (H3, H4), par pas, λ_H × `facteur`. `s.par` porte ν = ν_H e^{εx} : celle de la forme 2
    est λ_H(1/n_a + ν π^pas) − γ, celle de V3 λ_H(e^{−εx}/n_a + ν_H π^pas) − γ."""
    lam, e = s.par.lambda_H * facteur, s.etat
    ecart = fb.reference(s.par.pi_cible).par.nu_H / s.par.nu_H if essai.conf.detenue else 1.0
    return lam * ecart * (1 / ft.N + s.par.nu_H * e.pis) - e.gam


def b1(essai) -> list[Constat]:
    """Arrivées admises au centre, E de −3 à +3 au pas de 0,25 par chacun des trois leviers (transferts : E ≥ 0)."""
    points = [(pi, levier.nom, E, a.solution) for pi, levier in fb.CAS for E in fb.efforts(levier.nom, fb.EFFORTS_DE_VERDICT)
              for a in [fb.a_l_effort(essai.conf, pi, levier.nom, E)] if not a.motifs]
    branches = [()] + [((nom, k),) for nom in fb.VITESSES + fb.GAINS for k in (0.5, 2.0)]
    residus = {(point, f): residu_a_l_arrivee(essai, *point, f) for point in points for f in branches}
    pertes = [(point, f) for (point, f), x in residus.items() if not math.isfinite(x)]
    ou = f" ; la première : {pertes[0][0][:3]}, {pertes[0][1]}" if pertes else ""
    fenetre = f"{len(points)} arrivées, {len(branches)} branches"
    pente = min(coefficient_de_richesse(essai, s, k) for *_, s in points for k in (0.5, 1.0, 2.0))
    return [Constat(essai.nom, f"arrivées perdues{ou}", len(pertes), "arrivées", fenetre, "= 0", not pertes),
            li.borne(essai, "plus grand résidu d'un pas, arrivées non perdues",
                     max(x for x in residus.values() if math.isfinite(x)), "relatif", fenetre, SEUIL_B1),
            Constat(essai.nom, "plus petit coefficient de richesse, λ_H × 0,5, 1 et 2", pente, "par pas", fenetre, "> 0", pente > 0)]


def b2(essai) -> list[Constat]:
    """A2, puis table T1 aux extrémités des coefficients nouveaux, et gain statique de la demande au taux réel."""
    rendu, verdict_s1 = li.a2(essai), ft.modules().lin.verdict_s1
    for libelle, autre in [("centre", essai), *extremites(essai)]:
        for pi in ft.CIBLES:
            lu, gain, fenetre = ft.lire(autre, pi), ft.gain_statique(autre.conf, pi), f"π* = {fb._pct(pi)}"
            if autre != essai:
                refus = isinstance(lu, ft.LectureRefusee)
                rendu.append(Constat(essai.nom, f"{libelle}{', lecture refusée' if refus else ''}", None if refus else lu.rayon,
                                     "module", fenetre, "< 1", None if refus else verdict_s1(lu.rayon) == "< 1"))
            rendu.append(Constat(essai.nom, f"{libelle}, gain statique", gain, "part de y^pot par unité de taux", fenetre, "< 0",
                                 gain < 0))
    return rendu


# --- B3 à B13 : taux décidé ---------------------------------------------------------


@lru_cache(maxsize=None)
def taux_decide(essai, profil: tuple[tuple[int, float], ...]):
    """120 tours ; `profil` : (pas, écart du taux à sa prescription, en points, dès ce pas), par pas croissant depuis 0."""
    b = ft.branche(PI)
    o = ft.assembler(essai, PI, b.ordonnanceur.parametres)
    choc = ft.derouler(tuple((t, o, 0.01 * h) for t, h in profil), b.etat, FIN)
    li.exiger_injection(essai, choc, "i_CB", 0.01 * profil[0][1], f"taux décidé, {profil!r}")
    return choc


HAUSSES, DUREES = (1, 2, 3, 4, 5), (12, 60)


def borne_de_saisie(bas: dict[tuple[int, int], float | None]) -> int | None:
    """Plus grande hausse entière où i_CB ≥ 0 sur 120 tours dans les deux durées (§ 2.5) ; None s'il n'y en a pas."""
    return max((h for h in HAUSSES if all(bas[h, d] is not None and bas[h, d] >= 0 for d in DUREES)), default=None)


def b3(essai) -> list[Constat]:
    rendu, bas = [], {}
    for h, d in product((-3, *HAUSSES), DUREES):
        choc = taux_decide(essai, ((0, h), (d, 0)))
        i, complet = choc.series.get("i_CB"), choc.executes == FIN
        bas[h, d] = 100 * float(i.min()) if complet else None
        rendu.append(Constat(essai.nom, f"taux {_n(h, 0, True)}, {d} tours : plus bas i_CB" + (
            f", tour {i.argmin() + 1}" if complet else ""), bas[h, d], "%", "tours 1 à 120", "aucun refus", complet))
    return rendu + [Constat(essai.nom, "borne de saisie d'une hausse", borne_de_saisie(bas), "points", "tours 1 à 120", "", None)]


def b4(essai) -> list[Constat]:
    A, B = ft.hausse_de_taux(essai, False), ft.hausse_de_taux(essai, True)
    x = ft.cumul(essai, A, "C_vol", 12)
    return [Constat(essai.nom, "ΣC^vol, branche (A)" + (", visible" if x is not None and x <= -CRAN else ""), x, "%",
                    "tours 1 à 12", "< 0", x is not None and x < 0),
            Constat(essai.nom, "ΣC^vol, branche (A)", ft.cumul(essai, A, "C_vol", 36), "%", "tours 1 à 36", "", None),
            Constat(essai.nom, "C^vol, branche (B)", ft.ecart(essai, B, "C_vol", FIN), "%", "tour 120", "", None)]


def b5(essai) -> list[Constat]:
    """R, lu si A6 est tenu, sinon non mesurable ; un arrêt avant le tour 36 le fait manquer (P701)."""
    chocs = (ft.hausse_de_taux(essai, False), ft.permanent(essai, "theta_G", 1.0, ft.DUREE), ft.controle(essai))
    arret, lu, (bas, haut) = min(x.executes for x in chocs) < 36, li.tenu(essai, "A6"), ft.REPERE_R
    A, _, R = (ft.poids_du_taux(essai) or {"glissement": (None,) * 3})["glissement"]
    c = ft.critere_15(essai, False)
    return [Constat(essai.nom, "R = ∣A∣/∣B∣ sur le glissement" + ("" if lu else ", non lu : A6 manqué"), R, "rapport",
                    "tours 1 à 36", "0,5 à 2", False if arret else bas <= R <= haut if lu else None),
            Constat(essai.nom, "A", A, "point", "tours 1 à 36", "", None),
            Constat(essai.nom, "plus petit écart de taux visible, 0,1/∣A∣", A and CRAN / abs(A), "point", "tours 1 à 36", "", None),
            Constat(essai.nom, f"P3, ordre de grandeur de (A) : {ft._oui(bool(c and c.P3))}", None, "—", "tours 1 à 36", "", None)]


EN_UNE_FOIS, PAR_QUARTS = "en une fois", "par quarts"
RETRAITS = {EN_UNE_FOIS: ((0, 1.0), (12, 0.0)), PAR_QUARTS: ((0, 1.0), (12, 0.75), (18, 0.5), (24, 0.25), (30, 0.0))}


class Retrait(NamedTuple):
    pic: float  # du signe attendu, ≥ 0
    tour_du_pic: int
    rebond: float  # de signe opposé, ≥ 0
    tour_du_rebond: int
    rapport: float


def pic_et_rebond(ecarts: list[float] | None, sens: int) -> Retrait | None:
    """§ 2.3 : une hausse du taux (`sens` = 1) doit faire baisser ; None après un arrêt."""
    if ecarts is None:
        return None
    x = [-sens * e for e in ecarts]
    t = x.index(max(x[:36]))
    pic, rebond = max(0.0, x[t]), max(0.0, -min(x[t:]))
    return Retrait(pic, t + 1, rebond, x.index(min(x[t:]), t) + 1, rebond / pic if pic else math.inf)


def verdict_b7(lu: Retrait | None, nom: str) -> bool | None:
    """Manqué après un arrêt ; None : pic sous 0,1 point, « sans effet à juger »."""
    if lu is None or lu.pic < CRAN:
        return False if lu is None else None
    return lu.rebond < CRAN or (lu.rapport < 1 if nom == EN_UNE_FOIS else lu.rapport <= 0.5)


def retrait(essai, sens: int, nom: str):
    return taux_decide(essai, tuple((t, sens * h) for t, h in RETRAITS[nom]))


def lire_retrait(essai, sens: int, nom: str, serie: str = "glissement") -> Retrait | None:
    return pic_et_rebond(ft.ecarts(essai, retrait(essai, sens, nom), serie, 1, FIN), sens)


def _pic_et_rebond(lu: Retrait | None) -> str:
    return "arrêt du moteur" if lu is None else "pic {} (tour {}), rebond {} (tour {})".format(
        _n(lu.pic, 3), lu.tour_du_pic, _n(lu.rebond, 3), lu.tour_du_rebond)


def b7(essai) -> list[Constat]:
    rendu = []
    for sens, nom in product((1, -1), RETRAITS):
        lu = lire_retrait(essai, sens, nom)
        note = "" if lu is None else ", sans effet à juger" if lu.pic < CRAN else (
            ", rebond à annoncer au joueur" if nom == EN_UNE_FOIS and lu.rapport > 0.5 else "")
        rendu.append(Constat(essai.nom, f"taux {_n(sens, 0, True)}, retrait {nom} : {_pic_et_rebond(lu)}{note}",
                             lu and lu.rapport, "rebond/pic", "tours 1 à 120",
                             ("< 1" if nom == EN_UNE_FOIS else "≤ 0,5") + ", ou rebond < 0,1 point", verdict_b7(lu, nom)))
    return rendu


BAISSES = {"tours 1 à 12": ((0, -1), (12, 0)), "tours 1 à 120": ((0, -1),)}


def b13(essai) -> list[tuple[str, ...]]:
    """Grandeurs, seuils et mentions du critère 7 de T2, taux à −1 point."""
    lignes = []
    for libelle, profil in BAISSES.items():
        choc = taux_decide(essai, profil)
        y, C = (ft.cumul(essai, choc, nom, FIN) for nom in ("y", "C_vol"))
        g = None if y is None else 100 * float(abs(choc.series["glissement"][12:] - PI).mean())
        lignes.append((essai.nom, libelle, _tirets(y, 3, True), _tirets(C, 3, True), _tirets(g, 3),
                       ft.NON_MESURABLE if y is None else ft.mention_7(y, C, g)))
    return lignes


# --- Exigences, mémoire et tri ------------------------------------------------------

EXIGENCES = {"A1": li.a1, "A2, B2": b2, "A3": li.a3, "A3 bis": li.a3_bis, "A5": li.a5, "A6": li.a6, "A7, B6": li.a7,
             "A9, B11": li.a9, "B1": b1, "B3": b3, "B4": b4, "B5": b5, "B7": b7}
MEMOIRE: dict[tuple[object, str], tuple[Constat, ...]] = {}


def lus(essai) -> tuple[str, ...]:
    """Plan du § 3.0.4 : S0 × voie sans A1 ; Dette-2, étape d ; forme 2, ce que la fiche en publie."""
    conf = essai.conf
    if conf.forme:
        return "A2, B2", "A5", "A6", "B5"
    hors = ("A1", "A3", "A3 bis", "A9, B11") if essai == FORME_2 else ("A1",) if conf.lecture == "S0" and essai != S0 else ()
    return tuple(x for x in EXIGENCES if x not in hors)


def constats(essai, critere: str) -> tuple[Constat, ...]:
    if (essai, critere) not in MEMOIRE:
        MEMOIRE[essai, critere] = tuple(EXIGENCES[critere](essai))
    return MEMOIRE[essai, critere]


li.EXIGENCES, li.lus, li.constats = EXIGENCES, lus, constats


def mesurer(essais, criteres=lus) -> None:
    """Remplit la mémoire, dans l'ordre, en quatre processus ; à la suite, dans un seul fil, sans « fork » (Windows).
    `criteres` : essai → exigences mesurées."""
    taches = [(e, critere) for e in essais for critere in criteres(e)]
    with get_context("fork").Pool(4) if "fork" in get_all_start_methods() else pool.ThreadPool(1) as calcul:
        MEMOIRE.update(zip(taches, calcul.starmap(constats, taches, chunksize=1), strict=True))


def valeur(essai, critere: str, debut: str) -> float | None:
    return next(c.valeur for c in constats(essai, critere) if c.grandeur.startswith(debut))


def valeurs_de_la_fiche() -> list[tuple[str, str, str, str]]:
    """(configuration, grandeur, valeur [S] ou [S28] des § 2.2 et § 2.4, remesure, retrouvée) : liste B."""
    une, quarts, F = "taux +1, retrait en une fois", "taux +1, retrait par quarts", FORME_2
    lues = [(e, f"{c}, {debut}", publie, valeur(e, c, debut)) for e, c, debut, publie in (
        (S0, "B3", "taux +5, 60 tours", "1,28"), (S0, "B4", "ΣC^vol", "+0,065"), (S0, "B7", une, "0,31"),
        (S0, "B7", quarts, "0,16"), (S0, "B7", "taux −1, retrait en une fois", "0,22"), (F, "B3", "taux +5, 12 tours", "−0,06"),
        (F, "B4", "ΣC^vol", "−0,80"), (F, "B7", une, "0,83"), (F, "B7", quarts, "0,30"))]
    brusque = lire_retrait(F, 1, EN_UNE_FOIS)
    quart = pic_et_rebond(ft.ecarts(S0, taux_decide(S0, ((0, 0.25), (12, 0))), "glissement", 1, FIN), 1).pic
    lues += [(F, "B7, pic en une fois", "0,98", brusque.pic), (F, "B7, rebond en une fois", "0,81", brusque.rebond),
             (S0, "B5, effet d'un quart de point", "0,071", quart),
             *((S0, f"B13, y cumulé, {nom}", s, ft.cumul(S0, taux_decide(S0, profil), "y", FIN))
               for s, (nom, profil) in zip(("−0,017", "+0,034"), BAISSES.items(), strict=True))]
    return [(e.nom, nom, s, _n(x, 4, True), li._ouinon(li.retrouve(s, x))) for e, nom, s, x in lues]


def predictions() -> list[tuple[str, str, str, str]]:
    """(couple, prédiction du § 2.5 ou du § 2.4, mesure, issue) ; « comme la forme 2 » : même verdict, valeurs à 20 % près."""
    def ecarts(critere: str) -> list[tuple[float, float]]:
        return [(a.valeur, b.valeur) for a, b in zip(constats(S0_V3, critere), constats(FORME_2, critere), strict=True)
                if a.seuil and None not in (a.valeur, b.valeur)]
    propre = li._marche(S0_V3, -1, "C_vol", 1) - li._marche(S0, -1, "C_vol", 1)
    rayon, borne = max(abs(a - b) for a, b in ecarts("A2, B2")), valeur(S0_V3, "B3", "borne")
    lignes = [(S0_V3, "A3 tenu", li._rendu(S0_V3, "A3"), li.tenu(S0_V3, "A3") is True),
              (S0_V3, "cible −1, tour 1, effet propre sur C^vol, −1,1 %", _n(propre, 3, True), abs(propre + 1.1) <= 0.22),
              (S0_V3, "rayon et gain de la forme 2, à 1e−9 près", ft._sci(rayon), rayon <= 1e-9)]
    for c in ("A5", "A7, B6", "B4", "B5", "B7"):
        pire, memes = max(abs(a / b - 1) for a, b in ecarts(c)), li.tenu(S0_V3, c) is li.tenu(FORME_2, c)
        lignes.append((S0_V3, f"{c} comme la forme 2", f"{li._rendu(S0_V3, c)}, écart de {_n(100 * pire, 1)} % au plus",
                       memes and pire <= 0.2))
    R = valeur(S0_V5, "B5", "R")
    lignes += [(S0_V3, "borne de saisie de 3 ou 4 points", str(borne), borne in (3, 4)),
               (S0_V5, "R d'environ 0,63 (§ 2.4)", _n(R, 3), abs(R / 0.63 - 1) <= 0.2)]
    return [(e.nom, texte, mesure, "confirmée" if vrai else "démentie") for e, texte, mesure, vrai in lignes]


# --- Étape d et sortie --------------------------------------------------------------


def _etape_d(essai, dette) -> list[str]:
    (m, controles, r2), efforts = fc.desinflation(dette.conf), []
    for E in (3.0, -3.0):
        choc = ft.permanent(dette, "theta_G", E)
        g = [_tirets(ft.ecart(dette, choc, "glissement", t), 3, True) for t in (60, 120, 360, 720)]
        extremes = (100 * float(x) for x in (abs(choc.series["d_rho"]).max(), choc.series["i_CB"].min()))
        efforts.append((_n(E, 0, True), str(choc.executes), *g, *(_n(x, 2) for x in extremes), choc.refus or "aucun"))
    return [
        _section("Étape d : B6 avec Dette-2 (mesure)", f"SR_Y^Ball = {_tirets(m.ball.valeur, 4)} % d'une année de y par point, "
                 f"λ_e = 2,5 ; R2 {r2} ; contrôles manqués : {sum(not tenu for _, tenu in controles)}. Sans verdict (P688)."),
        _section("Étape d : dépense de ±3 points de PIB, 720 pas (mesure)", _tableau(
            ("E", "pas exécutés", *(f"glissement, tour {t}" for t in (60, 120, 360, 720)), "∣Δϱ_L∣ maximal (points)",
             "plus bas i_CB (%)", "arrêt"), efforts)),
        _section("Étape d : A4, sans Dette-2 (mesure)", _tableau(
            ("couple", "cible", "k", "G_24", "G_60", "glissement, pointe 1 à 24", "coût visible", "y, répété", "C^vol, répété",
             "coût visible, répété", "critère 16"), li.a4(essai))),
        _section("Étape d : A8, sans Dette-2 (mesure)", "Banc de #247, θ_Tr = 0,4, 120 pas.", _tableau(
            ("couple", "π*", "pas exécutés", "arrêt"),
            [(essai.nom, fb._pct(pi), *map(str, li.desancrage(essai, pi))) for pi in ft.CIBLES]))]


def _retraits() -> str:
    lignes = [(e.nom, _n(s, 0, True), nom, *(_pic_et_rebond(lire_retrait(e, s, nom, x)) for x in ("mensuelle", "y", "C_vol")),
               *(_tirets(ft.ecart(e, retrait(e, s, nom), "p", t), 3, True) for t in (36, 60, 120)))
              for e, s, nom in product(COUPLES, (1, -1), RETRAITS)]
    return _section("B7 (c), publiés", "Inflation mensuelle annualisée en points ; y, C^vol et prix en %.", _tableau(
        ("couple", "taux", "retrait", "inflation mensuelle", "y", "C^vol", *(f"prix, tour {t}" for t in (36, 60, 120))), lignes))


def _tableau_croise(retenu) -> str:
    lignes = [(e.nom, *(li._rendu(e, c) if c in lus(e) else "non lu" for c in EXIGENCES), *map(str, li.manques(e)))
              for e in li.classer(COUPLES)]
    return _section("Couples × exigences, dans l'ordre du tri (§ 2.7)", _tableau(
        ("couple", *EXIGENCES, "manquées", "non mesurables"), lignes), f"Finaliste : {retenu.nom}.",
        "Verdict de S0 sur A3, rendu après l'étape b : " + " ; ".join(
            f"{e.nom} {li.verdict(li.tenu(e, 'A3'))}" for e in (S0, S0_V5, S0_V3)) + ".",
        f"Borne de saisie sous {retenu.nom} : {valeur(retenu, 'B3', 'borne')} points à la hausse ; à la baisse, taux décidé ≥ 0.")


def rendre() -> str:
    li.controler()
    li.ESSAIS, li.ENTIERES = (*COUPLES, FORME_2), COUPLES
    mesurer(li.ESSAIS)
    retenu, etape_d = li.classer(COUPLES)[0], [_section("Étape d", "La finaliste est le statu quo : sans objet (§ 2.7).")]
    if retenu != S0:
        dette = replace(retenu, conf=replace(retenu.conf, forme="Dette-2", phi_b=fb.CENTRE["phi_b"]))
        li.ESSAIS += (dette,)
        mesurer((dette,))
        etape_d = _etape_d(retenu, dette)
    sections = [_tableau_croise(retenu), *map(li._critere, EXIGENCES), li._publies(), li._a10(), _retraits(), _section(
        "B13 (mesure)", "Taux à −1 point ; écarts cumulés et moyenne de ∣glissement − π*∣, critère 7 de T2.", _tableau(
            ("couple", "durée", "y (%)", "C^vol (%)", "inflation (point)", "mention"), [x for e in COUPLES for x in b13(e)])),
        *etape_d, _section("Valeurs [S] et [S28] de la liste B, remesurées", _tableau(
            ("configuration", "grandeur", "fiche", "remesure", "retrouvée"), valeurs_de_la_fiche())),
        _section("Prédictions des § 2.4 et § 2.5", "Non mesurées : EM × V3 et critère 1 (a) de T2 (§ 2.6).", _tableau(
            ("couple", "prédiction", "mesure", "issue"), predictions()))]
    return "\n\n".join(("# Poids du taux directeur : couples lecture × voie, étapes b à d (#337)\n\nFiche "
                        "`docs/blocs/taux_et_anticipations.md`. Simple mesure : aucune recommandation. Forme 2 : « Taux » de "
                        "T2, référence hors tri.", *sections)) + "\n"


if __name__ == "__main__":
    ft.publier(rendre())
    print("Coût mesuré, ms par pays-pas :", " ; ".join(f"{e.nom} {_tirets(li.cout_ms(e), 2)}" for e in COUPLES), file=sys.stderr)

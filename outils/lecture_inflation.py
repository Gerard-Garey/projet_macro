"""Lecture de l'inflation par les agents privés : liste A mesurée à l'étape a (#263, lot A).

**Objet.** Fiche `docs/blocs/taux_et_anticipations.md`, critères validés (§ 2, P697) : S0 (statu quo), EM, EM-R sur toute la
liste A ; E sur A2, A3, A3 bis et A8 ; témoin (EM, a_π = 1,45) sur A2 au centre, A3, A3 bis et A5. L'outil ne recommande
rien. A10 est un texte : seules ses grandeurs sont publiées.

**Principe.** Moteur inchangé : lectures d'`outils/blocs_des_options.py` ; trajectoires, linéarisation et critères 6 et 15 d'
`outils/fermeture_trajectoires.py`, désinflation d'`outils/fermeture_complements.py`, en exemplaires neufs où seuls changent la
composition des blocs, le relevé, le statu quo et le sort d'un centre sans demi-vie ; banc de #247 (`tests/invariants`).

**Conventions** (§ 2) : table T1, π* = 2 %, écart au contrôle apparié de la même configuration. Marche : cible changée à
l'ouverture du tour 1. Arrivée de A1 : dernier tour de l'horizon max(720 ; 20 demi-vies), contre celle de S0 au sien.
Contresens : plus grand écart de signe contraire à la marche, 0 s'il n'y en a pas. Un arrêt du moteur dans la fenêtre d'une
exigence la fait manquer ; si le centre à 2 % est instable ou refusé, l'arrivée de A1 et A7 ne sont pas mesurables (P701).

**Commande** : `uv run python outils/lecture_inflation.py`, sans argument. Code 0, ou 1 si un contrôle d'arrêt manque (rien
n'est alors publié). Ni date ni durée dans la sortie ; coût par pays-pas et empreinte SHA-256 sur la sortie d'erreur.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple

import numpy as np

from nations.assemblage import socle as assemblage

_fc = importlib.util.spec_from_file_location("fermeture_complements_lectures",
                                             Path(__file__).resolve().parent / "fermeture_complements.py")
sys.modules[_fc.name] = fc = importlib.util.module_from_spec(_fc)  # exemplaire neuf ; il contrôle l'origine des autres outils
_fc.loader.exec_module(fc)
ft, bo = fc.ft.copie_neuve(fc.ft, "lectures"), fc.ft.blocs_des_options
fb, PI, FIN = ft.fb, ft.PI, ft.FIN_DE_PARTIE
_n, _tableau, _section, _tirets = fb._n, fb._tableau, fb._section, fb._ou_tiret

# Seuils du § 2.1 ; %, points ou unité dite.
SEUIL_INITIAL, SEUIL_ARRIVEE, SEUIL_ANTICIPATION = 1e-12, 1e-3, 1e-5  # A1 ; relatif, relatif, par an
CRAN = 0.1  # A3, A3 bis (a), « sous l'affichage »
SUIVI, TOUR_DU_SUIVI = 0.5, 24  # A3 bis (b) ; dernier tour de A3 (a) et de A3 bis (a)
COUT_VISIBLE, TOURS_DU_COUT = 0.2, 3  # A4 : point, tours consécutifs
SENS, RETOURS = (-1, 1), (1, 3, 12)


# --- Configurations -----------------------------------------------------------------


@dataclass(frozen=True)
class Configuration(fb.Configuration):
    """Configuration de l'étape 1, plus la lecture de l'inflation et, s'il est changé, le gain a_π."""

    lecture: str = "S0"
    a_pi: float | None = None

    @property
    def nom(self) -> str:
        voie = "" if super().nom == "Statu quo" else f" × {super().nom}"
        return self.lecture + voie + ("" if self.a_pi is None else f", a_π = {_n(self.a_pi, 2)}")


def _composer(assemblage, conf, cad, **options):
    return bo.blocs_de_la_lecture(bo.blocs_de_l_option(assemblage, conf, cad, **options), conf.lecture, conf.a_pi)


class Releve(ft.Releve):
    """Relevé de l'étape 3, plus la cible, l'inflation attendue formée au pas et l'inflation mensuelle annualisée."""

    def relever(self, e) -> None:
        super().relever(e)
        if type(e) is ft.FinDePas:
            P = e.etat.registre_prix
            for nom, x in (("pi_etoile", e.etat.pi_etoile), ("pi_e", e.etat.pi_e), ("mensuelle", (P[0] / P[1]) ** 12 - 1)):
                self.series.setdefault(nom, []).append(x)


S0, E, EM, EM_R, TEMOIN = ESSAIS = tuple(ft.Essai(Configuration(lecture=nom, a_pi=a_pi)) for nom, a_pi in (
    ("S0", None), ("E", None), ("EM", None), ("EM-R", None), ("EM", 1.45)))
ENTIERES = (S0, EM, EM_R)
ft.STATU_QUO, ft.Releve, ft.blocs_des_options = S0, Releve, SimpleNamespace(blocs_de_l_option=_composer)
fc.ft, fc.configuration = ft, lambda conf: S0.conf if conf == "Statu quo" else conf  # la configuration, jamais son nom
_lire, _exiger_injection = ft.lire, ft._exiger_injection


@lru_cache(maxsize=None)
def lire(essai, pi: float, facteurs: tuple = ()):
    """`ft.lire`, dont tout refus de la linéarisation est une lecture refusée (P701) ; il arrête toujours l'outil sous S0."""
    try:
        return _lire(essai, pi, facteurs)
    except ft.ControleNonTenu as exc:
        if essai == S0 or not isinstance(exc.__cause__, ft.modules().lin.LinearisationRefusee):
            raise
        return ft.LectureRefusee(str(exc), ())


def centre_lisible(essai) -> bool:
    lu = ft.lire(essai, PI)
    return not isinstance(lu, ft.LectureRefusee) and ft.modules().lin.verdict_s1(lu.rayon) == "< 1"


def demi_vie(essai) -> float:
    """Celle de `ft` ; 0, donc un horizon de 720 pas, si le centre n'en a pas."""
    return max(x.demi_vie for x in ft.lire(essai, PI).lectures.values()) if centre_lisible(essai) else 0.0


def exiger_injection(essai, choc, *attendu) -> None:
    if choc.arret is None or choc.executes:  # arrêt au premier pas : rien à contrôler, l'exigence est manquée
        _exiger_injection(essai, choc, *attendu)


ft.lire, ft.demi_vie, ft._exiger_injection = lire, demi_vie, exiger_injection
ft.time = SimpleNamespace(perf_counter=ft.time.process_time)  # A9 : temps processeur, insensible à la charge de la machine


class Constat(NamedTuple):
    """Une grandeur mesurée ; `tenu` : None si elle n'est pas mesurable. `seuil` vide : grandeur sans verdict."""

    essai: str
    grandeur: str
    valeur: float | None
    unite: str
    fenetre: str
    seuil: str
    tenu: bool | None


def _ouinon(x: bool) -> str:
    return "oui" if x else "non"


def verdict(tenu: bool | None) -> str:
    return ft.NON_MESURABLE if tenu is None else "tenu" if tenu else "manqué"


def borne(essai, grandeur: str, x: float | None, unite: str, fenetre: str, seuil: float, plancher: bool = False) -> Constat:
    """Constat jugé contre un seuil compris : x ≤ seuil, ou x ≥ seuil (`plancher`). x None, arrêt du moteur dans la fenêtre :
    manqué ; x non fini : non mesurable (P701)."""
    return Constat(essai.nom, grandeur, x, unite, fenetre, ("≥ " if plancher else "≤ ") + _valeur(seuil),
                   False if x is None else None if not math.isfinite(x) else x >= seuil if plancher else x <= seuil)


def _valeur(x: float | None) -> str:
    return "—" if x is None or not math.isfinite(x) else ft._sci(x) if x and abs(x) < 1e-3 else _n(x, 4)


# --- Trajectoires sous changement de cible ------------------------------------------


@lru_cache(maxsize=None)
def sous_cibles(essai, cibles: tuple[tuple[int, float], ...], nb_pas: int):
    """`nb_pas` pas depuis l'état résolu ; `cibles` : (pas, π* posée à son ouverture), par pas croissant."""
    b, posees = ft.branche(PI), dict(cibles)
    etat, o = b.etat, ft.assembler(essai, PI, b.ordonnanceur.parametres)
    releve, entrees, arret = Releve(etat, o.parametres.finances_publiques.tau_H), assemblage.entrees_du_tour(), None
    try:
        for t in range(nb_pas):
            if t in posees:
                etat = replace(etat, pi_etoile=posees[t])
            etat = ft.ordo.executer_pas(etat, entrees, o, releve)
    except (ft.ArretNoyau, ft.ArretMoteur) as exc:
        arret = exc
    traj = ft.Trajectoire(nb_pas, arret, {nom: np.array(x) for nom, x in releve.series.items()}, frozenset(releve.lignes),
                          releve.residu)
    for t, cible in cibles:
        if t < traj.executes and traj.series["pi_etoile"][t] != cible:
            raise ft.ControleNonTenu(f"{essai.nom} : cible {cible!r} non injectée au tour {t + 1}")
    return traj


def marche(essai, sens: int):
    """Cible déplacée d'un point, dans le sens donné, dès le tour 1 et pour toujours."""
    return sous_cibles(essai, ((0, PI + 0.01 * sens),), ft.horizon(essai))


def aller_retour(essai, sens: int, k: int, repete: bool):
    """Cible déplacée d'un point pendant k tours, puis rétablie ; `repete` : période 2k sur 120 tours."""
    debuts = range(0, FIN, k) if repete else (0, k)
    return sous_cibles(essai, tuple((t, PI + (0.01 * sens if (t // k) % 2 == 0 else 0.0)) for t in debuts), FIN)


def contresens(ecarts: list[float] | None, sens: int) -> float | None:
    """Plus grand écart de signe contraire à `sens`, en valeur absolue ; 0 s'il n'y en a pas."""
    return None if ecarts is None else max(0.0, *(-sens * x for x in ecarts))


# --- Liste A ------------------------------------------------------------------------

CHOCS = {**{f"dépense, E = {_n(s, 0, True)}": lambda essai, s=s: ft.permanent(essai, "theta_G", float(s)) for s in SENS},
         **{f"cible {_n(s, 0, True)} point": lambda essai, s=s: marche(essai, s) for s in SENS}}


def valeurs_a_l_arrivee(essai, choc: str) -> dict[str, float] | None:
    """Grandeurs d'arrivée du critère 5 (b) de T2 au dernier tour de l'horizon ; y : rapport au contrôle."""
    traj, avant, fin = CHOCS[choc](essai), ft.controle(essai), ft.horizon(essai)
    if min(traj.executes, avant.executes) < fin:
        return None
    return {nom: traj.au_tour(nom, fin) / (avant.au_tour(nom, fin) if nom == "y" else 1) for nom in ft.GRANDEURS_D_ARRIVEE}


def distance_a_S0(essai, sous_S0, choc: str) -> float | None:
    """Plus grand écart relatif, dénominateur plancher de `trajectoires_apres_choc.py`, à l'arrivée du même choc sous S0, même
    voie ; NaN si celle-ci manque."""
    ici, la = valeurs_a_l_arrivee(essai, choc), valeurs_a_l_arrivee(sous_S0, choc)
    return math.nan if la is None or not centre_lisible(sous_S0) else None if ici is None else max(
        ft.tac.ecart_relatif(ici[nom], la[nom]) for nom in ici)


def a1(essai) -> list[Constat]:
    lin, rendu = ft.modules().lin, []
    for pi in ft.CIBLES:
        b = ft.branche(pi)
        carte = lin.carte_du_moteur(b.etat, ft.assembler(essai, pi, b.ordonnanceur.parametres),
                                    lin.coordonnees_du_socle(ft.N), pi, assemblage.ENTREES_SANS_SCENARIO)
        rendu.append(borne(essai, f"état initial de S0 à π* = {fb._pct(pi)}, résidu d'un pas", lin.residu_point_fixe(carte),
                           "relatif", "un pas", SEUIL_INITIAL))
    tour, sous_S0 = ft.horizon(essai), replace(essai, conf=replace(essai.conf, lecture="S0", a_pi=None))

    def a_l_arrivee(grandeur: str, x: float | None, unite: str, seuil: float) -> None:
        rendu.append(borne(essai, grandeur, x if centre_lisible(essai) else math.nan, unite, f"tour {tour}", seuil))
    for choc, trajectoire in CHOCS.items():
        if essai != sous_S0:
            a_l_arrivee(f"{choc}, distance à l'arrivée de S0", distance_a_S0(essai, sous_S0, choc), "relatif", SEUIL_ARRIVEE)
        elif choc.startswith("dépense"):
            distances = ft.rejointe(essai, 1.0 if "+" in choc else -1.0).distances.values()
            a_l_arrivee(f"{choc}, distance à la forme fermée", max(distances, default=None), "relatif", SEUIL_ARRIVEE)
        traj = trajectoire(essai)
        fin = traj.au_tour("pi_e", tour)
        a_l_arrivee(f"{choc}, ∣π^e − π*∣", None if fin is None else abs(fin - traj.au_tour("pi_etoile", tour)), "par an",
                    SEUIL_ANTICIPATION)
    return rendu


def a2(essai) -> list[Constat]:
    """Verdict de S1 (J3) : « < 1 » si ρ < 1 − 1e−6 ; grille d'origine, 29 branches, puis 31 avec ζ × 0,5 et × 2. Celui des 31,
    qui contiennent les 29 et le centre, est celui d'A2 (§ 2.6). Témoin : centre seulement."""
    lin, (G, zeta), rendu = ft.modules().lin, ft.branches_de_la_grille(), []

    def ajouter(grandeur: str, rayon: float | None, pi: float, tenu: bool | None) -> None:
        rendu.append(Constat(essai.nom, grandeur, rayon, "module", f"π* = {fb._pct(pi)}", "< 1", tenu))
    for pi in ft.CIBLES:
        lu = ft.lire(essai, pi)
        if isinstance(lu, ft.LectureRefusee):
            ajouter("centre, lecture refusée", None, pi, None)
        else:
            pire = max(lu.lectures.values(), key=lambda x: x.rayon)
            ajouter(f"centre, demi-vie {ft._tirets(pire.demi_vie, 0, False)} tours, période "
                    f"{ft._tirets(pire.periode, 0, False)}", lu.rayon, pi, lin.verdict_s1(lu.rayon) == "< 1")
        for branches in () if essai == TEMOIN else (G, G + zeta):
            nom, rayon, refus = ft.pire_branche(essai, pi, branches)
            lues = [ft.lire(essai, pi, f) for _, f in branches]
            motif = next((f" ({x.motif.replace('|', '∣')})" for x in lues if isinstance(x, ft.LectureRefusee)), "")
            instables = sum(lin.verdict_s1(x.rayon) != "< 1" for x in lues if not isinstance(x, ft.LectureRefusee))
            ajouter(f"pire des {len(branches)} branches ({nom}), demi-vie {ft._demi_vie(rayon)} tours, {instables} instables, "
                    f"{refus} refusées{motif}", rayon, pi, False if instables else None if refus else True)
    return rendu


def a3(essai) -> list[Constat]:
    rendu = []
    for sens in SENS:
        traj, nom = marche(essai, sens), f"cible {_n(sens, 0, True)}, contresens de "
        for lettre, serie, libelle, unite, fin in (("(a)", "y", "y", "%", TOUR_DU_SUIVI), ("(a)", "mensuelle",
                "l'inflation mensuelle annualisée", "point", TOUR_DU_SUIVI), ("(b)", "C_vol", "C^vol", "%", 2)):
            e = ft.ecarts(essai, traj, serie, 1, fin)
            x = contresens(e, sens)
            tour = "" if not x else f", tour {[-sens * v for v in e].index(x) + 1}"
            rendu.append(borne(essai, f"{lettre} {nom}{libelle}{tour}", x, unite, f"tours 1 à {fin}", CRAN))
    return rendu


def a3_bis(essai) -> list[Constat]:
    """(a) se lit sur les tours 1 à 24 entiers, contresens compris."""
    rendu = []
    for sens in SENS:
        traj, nom = marche(essai, sens), f"cible {_n(sens, 0, True)}, glissement"
        e, fin = ft.ecarts(essai, traj, "glissement", 1, TOUR_DU_SUIVI), ft.ecart(essai, traj, "glissement", FIN)
        rendu += [borne(essai, f"(a) {nom}, plus grand écart dans le sens de la marche",
                        None if e is None else max(sens * x for x in e), "point", "tours 1 à 24", CRAN, plancher=True),
                  borne(essai, f"(a) {nom}, contresens", contresens(e, sens), "point", "tours 1 à 24", CRAN),
                  borne(essai, f"(b) {nom}, écart dans le sens de la marche", None if fin is None else sens * fin, "point",
                        "tour 120", SUIVI, plancher=True)]
    return rendu


def cout_visible(ecarts: list[float]) -> bool:
    """Critère 16 : |écart de glissement| d'au moins 0,2 point pendant au moins trois tours consécutifs."""
    return any(all(abs(x) >= COUT_VISIBLE for x in ecarts[t:t + TOURS_DU_COUT]) for t in range(len(ecarts) - TOURS_DU_COUT + 1))


def verdict_16(G24: float, G60: float, cout: bool, y_repete: float, cout_repete: bool) -> str:
    """Critère 16 de la fiche 8, à la lettre, clause de l'aller-retour répété comprise."""
    if (G24 > 0 and G60 >= 0 and not cout) or (y_repete > 0 and not cout_repete):
        return "stimulant gratuit"
    if G24 <= 0:
        return "non rentable"
    return "arbitrage avec coût visible" if cout else "non classé par la lettre (G_60 < 0, sans coût visible)"


def sous_l_affichage(G24: float, y_repete: float, C_repete: float, cout_repete: bool) -> bool:
    """Complément de P697 : G_24 < 0,1 % et, répété, écarts moyens de y et de C^vol sous 0,1 %, ou coût visible. « Sous 0,1 % »
    se lit avec le signe : un écart négatif n'est pas un gain."""
    return G24 < CRAN and (max(y_repete, C_repete) < CRAN or cout_repete)


def a4(essai) -> list[tuple[str, ...]]:
    lignes = []
    for sens, k in product(SENS, RETOURS):
        une, rep = (aller_retour(essai, sens, k, repete) for repete in (False, True))
        tete = (essai.nom, _n(sens, 0, True), str(k))
        if min(une.executes, rep.executes, ft.controle(essai).executes) < FIN:
            lignes.append((*tete, *("—",) * 7, ft.NON_MESURABLE))
            continue
        G24, G60 = (ft.cumul(essai, une, "y", h) for h in (24, 60))
        y, C = (ft.cumul(essai, rep, nom, FIN) for nom in ("y", "C_vol"))
        g, gr = ft.ecarts(essai, une, "glissement", 1, 24), ft.ecarts(essai, rep, "glissement", 1, FIN)
        texte = verdict_16(G24, G60, cout_visible(g), y, cout_visible(gr))
        if texte == "stimulant gratuit" and sous_l_affichage(G24, y, C, cout_visible(gr)):
            texte += ", « sous l'affichage »"
        lignes.append((*tete, _n(G24, 3, True), _n(G60, 3, True), _n(ft.pointe(g), 3, True), _ouinon(cout_visible(g)),
                       _n(y, 3, True), _n(C, 3, True), _ouinon(cout_visible(gr)), texte))
    return lignes


def a5(essai) -> list[Constat]:
    return [borne(essai, f"dépense, E = {_n(s, 0, True)}, ∣écart de glissement∣", None if g is None else abs(g), "point",
                  f"tour {tour}", abs(ft.ecart(S0, ft.permanent(S0, "theta_G", float(s)), "glissement", tour))
                  + ft.MARGE_GLISSEMENT)
            for s in SENS for tour in (60, 120)
            for g in [ft.ecart(essai, ft.permanent(essai, "theta_G", float(s)), "glissement", tour)]]


def a6(essai) -> list[Constat]:
    rendu = []
    for branche, tenue, nom, quoi, unite, fenetre in (("(A)", False, "cumul_y", "Σy", "%", "tours 1 à 12"),
                                                      ("(B)", True, "glissement", "écart de glissement", "point", "tour 120")):
        c = ft.critere_15(essai, tenue) if ft.controle(essai).executes >= FIN else None  # None : arrêt, donc manqué
        rendu += [Constat(essai.nom, f"P1 {branche}, {quoi}", getattr(c, nom, None), unite, fenetre, "< 0, prix aussi",
                          bool(c and c.P1)),
                  Constat(essai.nom, f"P2 {branche}, premier écart de y", c and c.premiers["y"], "tour", "tours 1 à 120",
                          "2 à 3, et C^vol, I^vol, p", bool(c and c.P2))]
    return rendu


def a7(essai) -> list[Constat]:
    """Lecture C ; au-delà de 2,92, la règle de M37 est rejouée et tient si elle conclut (47 points, plusieurs minutes)."""
    vide = Constat(essai.nom, "SR_Y^Ball, centre instable ou refusé", None, "% d'une année", "—", "≤ 2,9200", None)
    if not centre_lisible(essai):
        return [vide]
    rs, (m, constats, r2) = ft.modules().rs, fc.desinflation(essai.conf)
    if any(arret is not None for arret in m.arrets.values()):
        return [vide._replace(grandeur="SR_Y^Ball, arrêt du moteur", tenu=False)]
    if r2 != "tenu" or not all(tenu for _, tenu in constats):
        return [vide._replace(grandeur="SR_Y^Ball, contrôles manqués", valeur=m.ball.valeur)]
    rendu = [borne(essai, "SR_Y^Ball, lecture C, λ_e = 2,5", m.ball.valeur, "% d'une année de y par point",
                   f"horizon {m.H}", rs.BORNE_BALL)]
    if not rendu[0].tenu:
        retenu, lecture = fc.lecture_de_la_regle(rs, fc.courbe(essai.conf))
        rendu = [rendu[0]._replace(seuil="≤ 2,9200, sinon la règle conclut", tenu=lecture.startswith("concluant")),
                 Constat(essai.nom, f"règle de M37, λ_e retenu {retenu} : {lecture}", None, "—", "grille de C3", "", None)]
    return rendu


ARRETS_DE_247 = {0.0: 114, 0.02: 113, 0.10: 114}  # statu quo de la fiche (η_D = 0) : pas de l'arrêt, par cible


def banc_247():
    return ft.modules().rs._charger("echelle_effondree_pour_lecture", ft.modules().rs.INVARIANTS / "test_echelle_effondree.py")


@lru_cache(maxsize=None)
def desancrage(essai, pi: float) -> tuple[int, str]:
    """(pas exécutés, arrêt) sur le banc de #247, θ_Tr = 0,4, dont seuls changent le jeu de blocs et la table des ménages, voie comprise."""
    banc, socle = banc_247(), ft.modules().socle
    blocs = _composer(assemblage, essai.conf, fb.cadre(essai.conf, pi, pi))
    releve, arret = banc.derouler(socle, pi, 0.4, banc.PAS_RATES_195, banc.NB_PAS, base=blocs, **essai.conf.table)
    return len(releve.pas), "aucun arrêt" if arret is None else " ".join(str(arret).split()).replace("|", "∣")


def cout_ms(essai) -> float | None:
    """Coût d'un pays-pas ; None si le contrôle s'arrête dans les 240 pas chronométrés."""
    return ft.cout_ms(essai) if ft.controle(essai).executes >= 240 else None


def a9(essai) -> list[Constat]:
    trajectoires, o = [ft.controle(essai), *(choc(essai) for choc in CHOCS.values())], ft.branche(PI).ordonnanceur
    pas, cout = min(t.executes for t in trajectoires), cout_ms(essai)
    hors = set().union(*(t.lignes for t in trajectoires)) - set(ft.catalogue.IDENTIFIANTS)
    nouveaux = set(ft.assembler(essai, PI, o.parametres).variables_des_blocs) - set(o.variables_des_blocs)
    return [Constat(essai.nom, "pas exécutés sans arrêt du noyau ni du moteur, cinq trajectoires de A1", pas, "pas",
                    "au moins 720", "≥ 720", pas >= ft.H),
            Constat(essai.nom, "lignes hors du catalogue", len(hors), "lignes", "les mêmes", "= 0", not hors),
            Constat(essai.nom, "aucun état nouveau : variables d'état des blocs, absentes du socle", len(nouveaux), "états",
                    "assemblage", "= 0", not nouveaux),
            Constat(essai.nom, "coût d'un pays-pas (valeur sur la sortie d'erreur)", None, "ms", "240 pas, médiane de cinq",
                    "≤ 52/12", cout is not None and cout <= ft.BUDGET_MS)]


EXIGENCES = {"A1": a1, "A2": a2, "A3": a3, "A3 bis": a3_bis, "A5": a5, "A6": a6, "A7": a7, "A9": a9}


def lus(essai) -> tuple[str, ...]:
    """Exigences de la liste A lues (§ 3.0.4) : à part, E, le témoin et les voies du taux sous S0 (étape b)."""
    conf, courtes = essai.conf, ("A2", "A3", "A3 bis")
    if conf.lecture == "E" or conf.a_pi is not None:
        return courtes if conf.lecture == "E" else (*courtes, "A5")
    return (*courtes, "A5", "A6") if conf.lecture == "S0" and essai != S0 else tuple(EXIGENCES)


@lru_cache(maxsize=None)
def constats(essai, critere: str) -> tuple[Constat, ...]:
    return tuple(EXIGENCES[critere](essai))


def tenu(essai, critere: str) -> bool | None:
    return ft._tenu(c.tenu for c in constats(essai, critere) if c.seuil)


def manques(essai) -> tuple[int, int]:
    """(exigences lues manquées, exigences lues non mesurables) ; A10, exigence de texte, n'est pas comptée."""
    rendus = [tenu(essai, critere) for critere in lus(essai)]
    return rendus.count(False), rendus.count(None)


def classer(essais) -> list:
    """Tri du § 2.7 : moins de manquées, puis moins de non mesurables, puis l'ordre reçu, celui des décisions rouvertes."""
    return sorted(essais, key=manques)


# --- Statu quo [S] et prédictions ---------------------------------------------------


def _marche(essai, sens: int, serie: str, tour: int) -> float | None:
    return ft.ecart(essai, marche(essai, sens), serie, tour)


def poussee(essai) -> float | None:
    """Demande privée au tour 2 d'une baisse de cible : écarts de C^vol et d'I^vol à leurs parts du PIB, point de PIB."""
    avant, volumes = ft.controle(essai), [_marche(essai, -1, vol, 2) for vol in ("C_vol", "I_vol")]
    return None if None in volumes else sum(avant.au_tour(part, 1) * x for part, x in zip("CI", volumes, strict=True))


def releve_du_statu_quo() -> list[tuple[str, str, float]]:
    """(grandeur, valeur [S] de la fiche, remesure) : § 1.1, § 2.1 et, pour B4 et B5, § 2.2."""
    x = [(f"cible {_n(m, 0, True)}, {nom}, tour {tour}", s, _marche(S0, m, serie, tour)) for m, nom, serie, tour, s in (
        (-1, "C^vol", "C_vol", 1, "+0,575"), (-1, "C^vol", "C_vol", 2, "+0,749"), (-1, "I^vol", "I_vol", 1, "−2,10"),
        (-1, "I^vol", "I_vol", 2, "−1,12"), (-1, "i_CB", "i_CB", 1, "−0,51"), (-1, "y", "y", 3, "+0,143"),
        (-1, "inflation mensuelle", "mensuelle", 3, "+0,205"), (-1, "glissement", "glissement", 24, "−0,403"),
        (-1, "glissement", "glissement", 120, "−0,995"), (1, "C^vol", "C_vol", 2, "−0,741"), (1, "y", "y", 3, "−0,140"),
        (1, "inflation mensuelle", "mensuelle", 3, "−0,195"), (1, "glissement", "glissement", 24, "+0,428"),
        (1, "glissement", "glissement", 120, "+1,016"))]
    x.append(("A3 bis, plus grand contresens du glissement", "0,035", max(
        c.valeur for c in constats(S0, "A3 bis") if "contresens" in c.grandeur)))
    x += [(f"A4, cible +1 pendant {k} tours, G_24(y)", s, ft.cumul(S0, aller_retour(S0, 1, k, False), "y", 24))
          for k, s in ((1, "+0,015"), (3, "+0,048"), (12, "+0,184"))]
    x += [(f"A5, E = {_n(E_, 0, True)}, tour {tour}", s, ft.ecart(S0, ft.permanent(S0, "theta_G", E_), "glissement", tour))
          for E_, tour, s in ((1.0, 60, "+1,21"), (1.0, 120, "+0,84"), (-1.0, 60, "−1,16"), (-1.0, 120, "−0,84"))]
    taux, (A, B, R) = ft.hausse_de_taux(S0, False), ft.poids_du_taux(S0)["glissement"]
    return x + [("A2, pire rayon", "0,998291", max(c.valeur for c in constats(S0, "A2"))),
                ("A6, Σy de la branche (A)", "−0,214", ft.critere_15(S0, False).cumul_y),
                ("A7, SR_Y^Ball", "2,87", constats(S0, "A7")[0].valeur),
                ("B4, ΣC^vol, tours 1 à 12, taux +1", "+0,065", ft.cumul(S0, taux, "C_vol", 12)),
                ("B5, A", "−0,280", A), ("B5, B", "+1,560", B), ("B5, R", "0,18", R)]


def retrouve(publie: str, mesure: float) -> bool:
    return ft.modules().rs.comparer(publie.replace("−", "-"), mesure)[2]


def predictions() -> list[tuple[str, str, str, str]]:
    """(configuration, prédiction du § 2.5, mesure, issue). Un « environ » chiffré est confirmé à 20 % près, marge posée par
    l'outil avant la mesure ; les autres prédictions se lisent sur les verdicts. « — » : valeur absente après un arrêt."""
    def issue(vrai: bool | None) -> str:
        return "—" if vrai is None else "confirmée" if vrai else "démentie"

    def chiffre(essai, texte: str, attendu: float, x: float | None, unite: str):
        return (essai.nom, texte, "—" if x is None else f"{_n(x, 3, True)} {unite}",
                issue(None if x is None else abs(x - attendu) <= 0.2 * abs(attendu)))

    def part(essai, lettre: str) -> bool:
        return all(c.tenu for c in constats(essai, "A3") if c.grandeur.startswith(lettre))

    def levee(essai) -> bool:
        return all(desancrage(essai, pi)[1] == "aucun arrêt" for pi in ft.CIBLES)
    arrets = {e: " ; ".join(str(desancrage(e, pi)[0]) for pi in ft.CIBLES) + " pas exécutés" for e in ENTIERES}
    b, b_S0 = (constats(e, "A3")[0].valeur for e in (E, S0))
    ancree = ft.pointe(ft.ecarts(EM, marche(EM, -1), "pi_e", 1, 2))
    lignes = [(E.nom, "A3 (a) manqué", verdict(part(E, "(a)")), issue(not part(E, "(a)"))),
              (E.nom, "bosse de y aggravée après une baisse de cible", f"{_tirets(b, 3)} % contre {_n(b_S0, 3)} sous S0",
               issue(None if b is None else b > b_S0)),
              chiffre(E, "poussée de demande au tour 2, environ +0,62", 0.62, poussee(E), "point de PIB"),
              chiffre(S0, "poussée de demande au tour 2, +0,32", 0.32, poussee(S0), "point de PIB"),
              (EM.nom, "A3 (b) tenu", verdict(part(EM, "(b)")), issue(part(EM, "(b)"))),
              (EM.nom, "A3 (a) manqué", verdict(part(EM, "(a)")), issue(not part(EM, "(a)"))),
              chiffre(EM, "i_CB au tour 1, −0,51", -0.51, _marche(EM, -1, "i_CB", 1), "point"),
              (EM.nom, "π^e ne bouge pas (tours 1 et 2, sous le cran de 0,1 point)",
               f"{_tirets(ancree, 3, True)} point", issue(None if ancree is None else abs(ancree) < CRAN)),
              chiffre(EM, "I^vol au tour 2, environ +1", 1.0, _marche(EM, -1, "I_vol", 2), "%"),
              (EM_R.nom, "A3 tenu", verdict(tenu(EM_R, "A3")), issue(tenu(EM_R, "A3") is True)),
              chiffre(EM_R, "i_CB au tour 1, +0,50", 0.5, _marche(EM_R, -1, "i_CB", 1), "point"),
              chiffre(EM_R, "I^vol au tour 2, environ −1", -1.0, _marche(EM_R, -1, "I_vol", 2), "%")]
    lignes += [chiffre(e, f"saut de l'impôt de couverture au tour 1, {_n(x, 2)} en valeur absolue", x,
                       None if (saut := _marche(e, -1, "T_cou", 1)) is None else abs(saut), "point de PIB")
               for e, x in ((EM_R, 0.53), (S0, 0.18), (EM, 0.18))]
    return lignes + [(EM.nom, "A8 : lève peut-être l'arrêt de #247", arrets[EM],
                      "arrêt levé" if levee(EM) else "arrêt non levé"),
                     (EM_R.nom, "A8 : ne lève pas l'arrêt de #247", arrets[EM_R], issue(not levee(EM_R)))]


def controler() -> None:
    """Statu quo publié par les deux outils réutilisés, puis pas d'arrêt du banc de #247."""
    ft._statu_quo_retrouve()
    fc.controler()
    for pi, pas in ARRETS_DE_247.items():
        if desancrage(S0, pi)[0] != pas:
            raise ft.ControleNonTenu(f"banc de #247, π* = {pi!r} : {desancrage(S0, pi)!r}, arrêt au pas {pas} publié")


def _critere(critere: str) -> str:
    essais = [e for e in ESSAIS if critere in lus(e)]
    lignes = [(c.essai, c.grandeur, _valeur(c.valeur), c.unite, c.fenetre, c.seuil or "—",
               verdict(c.tenu) if c.seuil else "mesure") for e in essais for c in constats(e, critere)]
    return _section(critere, _tableau(("configuration", "grandeur", "valeur", "unité", "fenêtre", "seuil", "verdict"), lignes),
                    "Verdict : " + " ; ".join(f"{e.nom} {_rendu(e, critere)}" for e in essais) + ".")


def _rendu(essai, critere: str) -> str:
    return verdict(tenu(essai, critere)) + (" (rendu après l'étape b)" if (essai, critere) == (S0, "A3") else "")


def _publies() -> str:
    tours, premiers = range(1, TOUR_DU_SUIVI + 1), (1, 2, 3, 12)
    volumes = [(e.nom, _n(s, 0, True), nom, *(_tirets(_marche(e, s, serie, t), 2, True) for t in tours))
               for e in ESSAIS for s in SENS for serie, nom in (("C_vol", "C^vol"), ("I_vol", "I^vol"))]
    taux = [(e.nom, _n(s, 0, True), *(_tirets(_marche(e, s, serie, t), 3, True) for serie in ("i_CB", "T_cou") for t in premiers))
            for e in ESSAIS for s in SENS]
    return _section("A3, grandeurs publiées", "Écarts après une marche de cible : volumes en % ; i_CB en points ; T^cou en "
                    "points de PIB.", _tableau(("configuration", "marche", "volume", *map(str, tours)), volumes),
                    _tableau(("configuration", "marche", *(f"{x}, tour {t}" for x in ("i_CB", "T^cou") for t in premiers)), taux))


def _a10() -> str:
    def ligne(e, s) -> tuple[str, ...]:
        taux = [(_marche(e, s, "i_CB", tour), _marche(e, s, "glissement", tour)) for tour in (1, 12)]
        reels = [_tirets(None if i is None else i - x, 3, True) for i, g in taux for x in (g, s)]
        return e.nom, _n(s, 0, True), *(_tirets(_marche(e, s, serie, 1), 3, True) for serie in ("i_CB", "T_cou")), *reels
    return _section("A10, grandeurs citées (exigence de texte, sans verdict)",
                    "Écarts en points. Taux réel constaté : i_CB − glissement ; rapporté à la cible : i_CB − π* (M42).",
                    _tableau(("configuration", "marche", "i_CB, tour 1", "T^cou, tour 1 (point de PIB)",
                              *(f"taux réel {nom}, tour {t}" for t in (1, 12) for nom in ("constaté", "rapporté à la cible"))),
                             [ligne(e, s) for e in ENTIERES for s in SENS]))


def rendre() -> str:
    controler()
    entetes = ("configuration", "cible", "k", "G_24", "G_60", "glissement, pointe 1 à 24", "coût visible", "y, répété",
               "C^vol, répété", "coût visible, répété", "critère 16")
    sections = [_critere(c) for c in ("A1", "A2", "A3")] + [_publies(), _critere("A3 bis"), _section(
        "A4 (mesure)", "G : cumul de y, %. Répété : période 2k sur 120 tours, écarts moyens en %. Coût visible : 0,2 point de "
        "glissement pendant trois tours.", _tableau(entetes, [x for e in ENTIERES for x in a4(e)]))]
    sections += [_critere(c) for c in ("A5", "A6", "A7")] + [_section(
        "A8 (mesure)", "Banc de #247, θ_Tr = 0,4, 120 pas.", _tableau(("configuration", "π*", "pas exécutés", "arrêt"), [
            (e.nom, fb._pct(pi), str(desancrage(e, pi)[0]), desancrage(e, pi)[1]) for e in (S0, E, EM, EM_R)
            for pi in ft.CIBLES])), _critere("A9"), _a10()]
    sections += [
        _section("Statu quo : valeurs [S] de la fiche, remesurées", _tableau(("grandeur", "fiche", "remesure", "retrouvée"), [
            (nom, s, _n(x, 6, True), _ouinon(retrouve(s, x))) for nom, s, x in releve_du_statu_quo()])),
        _section("Prédictions du § 2.5 qui portent sur l'étape a", "« Environ » : confirmé à 20 % près.",
                 _tableau(("configuration", "prédiction", "mesure", "issue"), predictions())),
        _section("Synthèse et tri du § 2.7", _tableau(("configuration", *EXIGENCES), [
            (e.nom, *(_rendu(e, c) if c in lus(e) else "non lu" for c in EXIGENCES)) for e in ESSAIS]),
            " ; ".join("{} : {} exigence(s) A manquée(s), {} non mesurable(s)".format(e.nom, *manques(e)) for e in (EM, EM_R))
            + ", A10 non comptée. Classée première : " + classer((EM, EM_R))[0].nom + ".")]
    entete = ("# Lecture de l'inflation : liste A, étape a (#263)\n\nFiche `docs/blocs/taux_et_anticipations.md`, § 2 et § 3.0. "
              "Simple mesure : aucune recommandation.")
    return "\n\n".join((entete, *sections)) + "\n"


def main() -> int:
    ft.publier(rendre())
    print("Coût mesuré, ms par pays-pas :", " ; ".join(f"{e.nom} {_tirets(cout_ms(e), 2)}" for e in ENTIERES), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

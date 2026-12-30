"""Fermeture budgétaire : mesures complémentaires, hors critères et sans verdict de la fiche (#317).

**Statut.** Faits mesurés après les étapes 1 à 4, à la demande des experts, pour éclairer la décision. Les critères de la
fiche `docs/blocs/fermeture_budgetaire.md` (§ 2, P683) n'en contiennent aucun : rien ici ne tient ni ne manque une exigence,
et aucun coefficient ne se choisit d'après ces mesures.

**Mesures**
1. Coût d'une désinflation d'un point depuis π* = 2 %, par `outils/ratio_de_sacrifice.py` : même banc, mêmes lectures B, C
   et D de Ball (1994), même horizon max(720 ; 20 demi-vies), mêmes contrôles R0 à R4 et plateau. L'outil est chargé en un
   exemplaire neuf dont la seule `construire` pose les blocs de l'option. b̄ suit la cible lue à l'ouverture, b̄(π*_t) :
   b̄(1 %) dès le tour 1 sous le choc, b̄(2 %) sans lui.
2. λ_e que la règle C3 de M37 retiendrait, même grille et même borne.
3. b̄ constante, et b̄ qui rejoint b̄(π*) à la vitesse λ_b : b̄_t = b̄_{t−1} + (λ_b/12)(b̄(π*) − b̄_{t−1}), écrite sous sa
   forme résolue, fonction de t et de π* seuls.
4. Critère 1 (a) relu sous une autre hypothèse sur les titres négatifs ou sur le taux directeur.
5. Rapport R du critère 8 selon les gains a_π et a_I de la règle de taux.

**Contrôle d'arrêt** : le statu quo rend les valeurs publiées du ratio de sacrifice ; sinon rien n'est publié.

**Commande** : `uv run python outils/fermeture_complements.py`, sans argument. Code de sortie 0, ou 1 sur un contrôle non
tenu. La sortie ne contient ni date, ni durée ; son empreinte SHA-256 brute va sur la sortie d'erreur.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import replace
from functools import lru_cache
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple

import numpy as np

from nations.assemblage import socle as assemblage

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


ft = _charger("fermeture_trajectoires")
fb = ft.fb
_n, _tableau, _section, _tirets = fb._n, fb._tableau, fb._section, fb._ou_tiret

PI = 0.02
N = 12
CONSTANTE = "constante"
VITESSES_DE_B_BAR = (0.05, 0.2, 1.0)  # λ_b, par an
PLANCHERS = (0.0, -0.0075)  # taux directeur, par an
A_PI = (0.125, 0.25, 0.5, 1.0, 1.45)
A_I = (0.0625, 0.125, 0.25, 0.5, 1.0)
CONDITIONS_DES_TITRES = frozenset({"B", "B_Bk"})  # identifiants du résolveur : B ≥ 0 et B_Bk ≥ 0
SR_PUBLIES = {"C": "2,8748", "D": "2,8346", "SR_U": "2,58", "SR_Y": "2,86"}  # statu quo, λ_e = 2,5
# Courbe SR_Y^Ball(λ_e) du statu quo, publiée le 11/12/2026 (#244), avant l'épargne sensible au taux (#340) : celle de la
# fiche T2, qui ne suit pas les republications de `ratio_de_sacrifice.py`.
COURBE_DU_STATU_QUO: tuple[tuple[float, float], ...] = (
    (0.20, 14.684266), (0.30, 11.001390), (0.40, 8.893329), (0.50, 7.433543), (0.60, 6.456070),
    (0.70, 5.772296), (0.80, 5.268139), (0.90, 4.885290), (1.00, 4.570003), (1.10, 4.316295),
    (1.20, 4.108294), (1.30, 3.925468), (1.40, 3.771366), (1.50, 3.640373), (1.60, 3.520256),
    (1.70, 3.416750), (1.80, 3.323665), (1.90, 3.239479), (2.00, 3.165965), (2.10, 3.095965),
    (2.20, 3.034450), (2.30, 2.975347), (2.40, 2.923163), (2.50, 2.874802), (2.60, 2.829881),
    (2.70, 2.788048), (2.80, 2.749006), (2.90, 2.712496), (3.00, 2.678278), (3.10, 2.647655),
    (3.20, 2.617369), (3.30, 2.588853), (3.40, 2.561942), (3.50, 2.537722), (3.60, 2.513618),
    (3.70, 2.490776), (3.80, 2.469112), (3.90, 2.449537), (4.00, 2.429926),
    (5.00, 2.278647), (6.00, 2.176976), (7.00, 2.104514), (8.00, 2.049898), (9.00, 2.007551),
    (10.00, 1.973812), (11.00, 1.946298), (12.00, 1.923010),
)


def configuration(nom: str):
    return next(c for c in fb.CONFIGURATIONS if c.nom == nom)


# --- Coût de désinflation -----------------------------------------------------------


def dette_visee_du_pas(regime):
    """État d'ouverture → b̄ du pas : `None`, b̄(π*_t) sans délai ; `CONSTANTE`, b̄(2 %) ; une vitesse λ_b, par an."""
    depart = fb.dette_visee(PI)
    if regime == CONSTANTE:
        return lambda o: depart
    if regime is None:
        return lambda o: fb.dette_visee(o.pi_etoile)

    def graduelle(o) -> float:
        visee = fb.dette_visee(o.pi_etoile)
        return visee + (depart - visee) * (1 - regime / N) ** (o.t + 1)
    return graduelle


@lru_cache(maxsize=None)
def ratio_de_l_option(nom: str, regime=None):
    """Exemplaire neuf d'`outils/ratio_de_sacrifice.py` dont `construire` pose les blocs de l'option."""
    rs, conf = ft.modules().rs, configuration(nom)
    module = ft.copie_neuve(rs, "de_l_option")

    def construire(pi: float, valeurs: dict | None = None):
        b = rs.construire(pi, {**fb.TABLE_DU_STATU_QUO, **(valeurs or {})})
        blocs = ft.blocs_des_options.blocs_de_l_option(
            assemblage, conf, fb.cadre(conf, pi, pi), dette_visee=dette_visee_du_pas(regime) if conf.forme else None)
        return replace(b, ordonnanceur=ft.ordo.assembler(ft.PHASES, blocs, b.ordonnanceur.parametres,
                                                         assemblage.ENTREES_DU_SOCLE))
    module.construire = construire
    return module


@lru_cache(maxsize=None)
def desinflation(nom: str, regime=None):
    """(mesure, contrôles, mention de R2). La forme linéaire de R2 suppose une carte qui ne dépend pas du tour : elle est
    sans objet quand b̄ rejoint sa cible avec le temps. Un mode nominal quasi double la refuse sans toucher au reste."""
    module, lin = ratio_de_l_option(nom, regime), ft.modules().lin
    if isinstance(regime, float):
        m, r2 = module.mesurer(PI, avec_lineaire=False), "sans objet"
    else:
        try:
            m, r2 = module.mesurer(PI), ""
        except lin.RacineNonAttribuable:
            m, r2 = module.mesurer(PI, avec_lineaire=False), "refusé (mode nominal quasi double)"
    constats = module.controles(m)
    if not r2:
        r2 = "tenu" if all(tenu for libelle, tenu in constats if libelle.startswith(("R2", "charge"))) else "manqué"
    return m, constats, r2


def production(m) -> tuple[float, int, float]:
    """(creux de production en %, son tour, production perdue des tours 1 à 120 en % d'une année)."""
    d = 100 * np.log(m.choc.y / m.controle.y)
    return float(d.min()), int(d.argmin()) + 1, -float(d[:120].sum()) / N


SANS_CREUX = "—"


def _ligne_de_desinflation(nom: str, regime, libelle: str) -> tuple[str, ...]:
    m, constats, r2 = desinflation(nom, regime)
    manques = [libelle for libelle, tenu in constats if not tenu]

    def valeur(ball) -> str:
        return _tirets(ball.valeur if math.isfinite(ball.valeur) else None, 4)
    creux, tour, perdue = production(m)
    return (nom, libelle, str(m.H), valeur(m.ball), str(m.ball.t_c + 1) if m.ball.t_c is not None else SANS_CREUX,
            _tirets(m.ball.denominateur if math.isfinite(m.ball.denominateur) else None, 3), valeur(m.ball_b),
            valeur(m.ball_d), _n(m.sr_y, 4), _n(m.sr_u, 4), _n(creux, 3), str(tour), _n(perdue, 3), r2,
            " ; ".join(manques) or "tous tenus")


ENTETES_DE_DESINFLATION = (
    "configuration", "b̄", "horizon", "SR_Y^Ball, C", "tour du creux d'inflation", "baisse de l'inflation tendancielle",
    "lecture B", "lecture D", "SR_Y", "SR_U", "creux de y (%)", "au tour", "y perdu, tours 1 à 120", "R2", "contrôles")


def _desinflation() -> str:
    rs = ft.modules().rs
    return _section(
        "1. Coût d'une désinflation d'un point, π* de 2 à 1 %, λ_e = 2,5",
        "SR_Y^Ball, SR_Y et y perdu : % d'une année de production par point de baisse ; SR_Y porte sur tout l'horizon. "
        "SR_U : années-point de chômage. Lecture C (M38) ; B et D en robustesse, « — » si la lecture n'a pas de valeur. "
        f"Borne de la règle qui a calé λ_e, rappelée sans verdict (M37, M38) : {_n(rs.BORNE_BALL, 2)}. Contrôles : R0, R1, "
        "R3, R4, plateau et creux ; R2 porte sur la forme linéaire.",
        _tableau(ENTETES_DE_DESINFLATION, [_ligne_de_desinflation(nom, None, "b̄(π*), immédiate")
                                           for nom in ("Statu quo", "Dette-2", "Taux", "Dette-2 + Taux")]))


def _dette_visee_lente() -> str:
    cas = [(nom, CONSTANTE, "constante, b̄(2 %)") for nom in ("Dette-2", "Dette-2 + Taux")]
    cas += [("Dette-2", x, f"rejointe, λ_b = {_n(x, 2)}") for x in VITESSES_DE_B_BAR]
    return _section(
        "3. Même mesure, dette visée constante ou rejointe lentement",
        "λ_b par an. b̄ constante est la forme de Dette-1, qui manque le critère 4 (a) à l'étape 1.",
        _tableau(ENTETES_DE_DESINFLATION, [_ligne_de_desinflation(*x) for x in cas]))


# --- λ_e retenu par la règle C3 -----------------------------------------------------


class Point(NamedTuple):
    lam: float  # λ_e, par an
    valeur: float  # SR_Y^Ball, lecture C ; NaN si le point est refusé
    motif: str  # refus ou contrôles manqués, « » si le point est concluant
    creux: int | None  # tour du creux d'inflation retenu par la lecture C


@lru_cache(maxsize=None)
def courbe(nom: str) -> tuple[Point, ...]:
    """Points de la grille de C3 et de son contrôle de monotonie."""
    module, points = ratio_de_l_option(nom), []
    for lam in module.GRILLE + module.GRILLE_MONOTONIE:
        try:
            point = module.point_de_grille(lam)
        except (ft.modules().lin.LinearisationRefusee, module.MesureRefusee) as exc:
            points.append(Point(lam, math.nan, f"{type(exc).__name__} : {exc}", None))
            continue
        ball = point["ball"]
        points.append(Point(lam, ball.valeur, " ; ".join(x for x, tenu in point["controles"] if not tenu),
                            None if ball.t_c is None else ball.t_c + 1))
    return tuple(points)


def lecture_de_la_regle(rs, points) -> tuple[str, str]:
    """(λ_e retenu, lecture) : règle C3, sans remontée de la courbe ni point non concluant, λ_e d'au plus 4. Aucune valeur
    n'est rendue si la règle n'est pas concluante. Une remontée est rapportée avec le creux d'inflation de ses points."""
    paires = [(p.lam, p.valeur) for p in points]
    retenu, premier = rs.regle(paires)
    manques = [f"λ_e = {_n(lam, 1)} : {motif}" for lam, valeur, motif, _ in points if motif or not math.isfinite(valeur)]
    if manques:
        return "—", "non concluant, " + " / ".join(manques)
    if hausses := rs.remontees(paires):
        creux = " ; ".join(f"tour {p.creux} à λ_e = {_n(p.lam, 1)}" for p, suivant in pairwise(points)
                           if p.lam in hausses or suivant.lam in hausses)
        dernier = next(p for p in points if p.lam == hausses[-1])
        return "—", ("non concluant, la courbe remonte à λ_e = " + " ; ".join(_n(x, 1) for x in hausses)
                     + f" ; premier creux d'inflation admis par la lecture C : {creux}"
                     + (f" ; tour {dernier.creux} à λ_e = {_n(dernier.lam, 1)}" if dernier is points[-1] else ""))
    if retenu is None or retenu > rs.LAMBDA_MAXIMAL:
        return "—", "aucun point de la grille ne tient la borne"
    return _n(retenu, 1), "concluant" + ("" if premier == retenu else f", premier point sous la borne {_n(premier, 1)}")


def _lambda_e() -> str:
    rs, noms = ft.modules().rs, ("Dette-2", "Dette-2 + Taux")
    courbes = {nom: courbe(nom) for nom in noms}
    publiee = dict(COURBE_DU_STATU_QUO)
    lignes = [(_n(lam, 1), _n(publiee[lam], 4), *(_tirets(courbes[nom][k][1], 4) if math.isfinite(courbes[nom][k][1])
                                                 else "—" for nom in noms))
              for k, (lam, *_) in enumerate(courbes[noms[0]])]
    return _section(
        "2. λ_e que retiendrait la règle C3 de M37",
        f"Plus petit λ_e de la grille à partir duquel SR_Y^Ball (lecture C) reste au plus à {_n(rs.BORNE_BALL, 2)} ; grille au "
        "pas de 0,1 de 0,2 à 4, puis 5 à 12. Statu quo : courbe publiée, λ_e = 2,5. Aucune calibration n'en est tirée.",
        _tableau(("configuration", "λ_e retenu", "lecture"),
                 [("Statu quo (publié)", _n(rs.regle(COURBE_DU_STATU_QUO)[0], 1), "concluant"),
                  *((nom, *lecture_de_la_regle(rs, courbes[nom])) for nom in noms)]),
        "Courbes SR_Y^Ball(λ_e).", _tableau(("λ_e", "Statu quo (publié)", *noms), lignes))


# --- Critère 1 (a) sous une autre hypothèse -----------------------------------------


def admise_sans_titres(a) -> bool:
    """Exigence 1 (a) sans les conditions B ≥ 0 et B_Bk ≥ 0 ; toutes les autres sont relues, et non la première violée. À
    B < 0, l'état est la forme fermée prolongée, pas exactement un état stationnaire des règles (E8, #148)."""
    if a.solution is None or a.poles:
        return False
    etat = a.solution.etat
    autres = {c.identifiant for c in fb.resolveur.relever_conditions(etat)} - CONDITIONS_DES_TITRES
    return not autres and a.solution.r > fb.pdl.BORNE_C51 and abs(etat.d_rho) <= fb.DOMAINE_GARANTI


def admise_sous_plancher(a, plancher: float) -> bool:
    """Exigence 1 (a), et taux directeur d'arrivée au plancher ou au-dessus."""
    return a.manque is None and a.solution.etat.i_CB >= plancher


HYPOTHESES = (("lettre du critère", lambda a: a.manque is None), ("sans B < 0 ni B_Bk < 0", admise_sans_titres),
              *((f"plancher de i_CB à {_n(100 * x, 2)} %", lambda a, x=x: admise_sous_plancher(a, x)) for x in PLANCHERS))


def cas_tenus(conf, admise) -> list[tuple[float, str]]:
    return [(pi, levier.nom) for pi, levier in fb.CAS
            if all(admise(fb.a_l_effort(conf, pi, levier.nom, E))
                   for E in fb.efforts(levier.nom, fb.EFFORTS_DE_VERDICT))]


def _critere_1_autrement() -> str:
    symboles, lignes = {**ft.SYMBOLES, "theta_Tr": "θ_Tr"}, []
    for nom in ("Statu quo", "Dette-2", "Dette-2 + Taux"):
        for libelle, admise in HYPOTHESES:
            tenus = cas_tenus(configuration(nom), admise)
            lignes.append((nom, libelle, f"{len(tenus)}/{len(fb.CAS)}",
                           " ; ".join(f"{symboles[levier]} à {fb._pct(pi)}" for pi, levier in tenus) or "aucun"))
    return _section(
        "4. Critère 1 (a) sous une autre hypothèse",
        "Cas tenus sur neuf (trois cibles, trois leviers), E de −3 à +3.",
        "Sans B < 0 ni B_Bk < 0 : l'état jugé est la forme fermée prolongée aux titres négatifs. Ce n'est pas exactement un "
        "état stationnaire des règles, rejouées une fois : l'encaisse visée (E8) y compte des intérêts que la forme fermée "
        "omet. Le critère exige B ≥ 0 : ces cas restent manqués, et leur sort dépend de #148.",
        "Plancher de i_CB : l'arrivée ne change pas. Le plancher n'est pas dans la règle de taux, il dit seulement quelles "
        "arrivées il interdirait.",
        _tableau(("configuration", "hypothèse", "cas tenus", "lesquels"), lignes))


# --- R selon la règle de taux -------------------------------------------------------


@lru_cache(maxsize=None)
def poids_sous_la_regle(nom: str, a_pi: float, a_I: float):
    """((A, B, R) sur le glissement, R lu, conditions manquées) du critère 8, la règle de taux ayant les gains a_π et a_I."""
    module = ft.copie_neuve(ft, "regle_de_taux")
    b = ft.modules().rs.construire(PI, {**fb.TABLE_DU_STATU_QUO, "a_pi": a_pi, "a_I": a_I})
    module.branche = lambda pi, facteurs=(): b
    module.horizon = lambda essai: module.FIN_DE_PARTIE
    essai = module.Essai(next(c for c in module.fb.CONFIGURATIONS if c.nom == nom))
    manquees = [f"{nom_du_critere} sur la branche {'(B)' if tenue else '(A)'}" for tenue in (False, True)
                for nom_du_critere in ("P1", "P2") if not getattr(module.critere_15(essai, tenue), nom_du_critere)]
    return module.poids_du_taux(essai)["glissement"], module.R_est_lu(essai), " ; ".join(manquees)


def _regle_de_taux() -> str:
    grille = []
    for a_pi in A_PI:
        poids = [poids_sous_la_regle("Statu quo", a_pi, a_I) for a_I in A_I]
        grille.append((_n(a_pi, 3), *(_n(x[2], 3) + ("" if lu else " (non lu)") for x, lu, _ in poids)))
    lignes = []
    for a_pi, a_I in ((0.5, 0.25), (1.45, 1.0)):
        (a, b, r), lu, manquees = poids_sous_la_regle("Taux", a_pi, a_I)
        lignes.append((_n(a_pi, 3), _n(a_I, 4), _n(a, 3, True), _n(b, 3, True), _n(r, 3),
                       "lu" if lu else f"non lu : {manquees} manqué"))
    return _section(
        "5. R du critère 8 selon la règle de taux",
        "R = ∣A∣/∣B∣, défini comme au critère 8 ; non lu si P1 ou P2 manque. A est l'écart de glissement de plus grande valeur "
        "absolue : un A positif dit qu'après la hausse du taux, le plus grand écart est un rebond au-dessus du contrôle. Règle "
        "en vigueur : a_π = 0,5 et a_I = 0,25. Rien ne dit ici si ces gains conviennent à la règle de taux elle-même (#322).",
        "Statu quo", _tableau(("a_π", *(f"a_I = {_n(x, 4)}" for x in A_I)), grille),
        "Taux", _tableau(("a_π", "a_I", "A", "B", "R", "lecture"), lignes))


# --- Contrôle et sortie -------------------------------------------------------------


def controler() -> None:
    """Le statu quo rend les valeurs publiées de `outils/ratio_de_sacrifice.py`, tous contrôles tenus."""
    m, constats, r2 = desinflation("Statu quo")
    for nom, x in (("C", m.ball.valeur), ("D", m.ball_d.valeur), ("SR_U", m.sr_u), ("SR_Y", m.sr_y)):
        ft._publie(SR_PUBLIES[nom], x, f"statu quo, désinflation, {nom}")
    if r2 != "tenu" or not all(tenu for _, tenu in constats):
        raise ft.ControleNonTenu(f"statu quo, désinflation : contrôles {constats!r}")


SECTIONS = (_desinflation, _lambda_e, _dette_visee_lente, _critere_1_autrement, _regle_de_taux)


def rendre() -> str:
    controler()
    entete = ("# Fermeture budgétaire : mesures complémentaires (#317)\n\n"
              "Hors critères et sans verdict : faits mesurés après les étapes 1 à 4 de la fiche "
              "`docs/blocs/fermeture_budgetaire.md`, dont les critères ne changent pas (P683). Coefficients au centre.")
    return "\n\n".join((entete, *(section() for section in SECTIONS))) + "\n"


def main() -> int:
    ft.publier(rendre())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

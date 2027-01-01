"""Rappel de dette dans l'impôt des ménages (#338, M53) : critères de Dette-2 mesurés sur le moteur réel.

**Objet.** Fiche `docs/blocs/fermeture_budgetaire.md`, § 11, critères écrits avant l'essai et liste fermée (P759 à P762) : ceux que
le § 11 marque « outil nouveau », soit 1 (b), 2 (a) et (c), 4 (b), 6, 7 (a) et (b), 13, puis au § 11.3 A3, A3 bis, A5, B3 (a) et la borne de
saisie, B4, B5, B7 et la part m du message de retrait. Les autres critères ont leur propre commande. L'outil publie et juge ; il ne
choisit aucun seuil, coefficient ni horizon.

**Principe.** Le moteur mesuré est celui de `nations.assemblage` : blocs réels, tables en vigueur, φ_b compris, b̄ calculée par le
moteur à la cible du tour. Les fonctions viennent des outils des fiches T2 et T3, qui restent à φ_b = 0 (ADR 0015, annotation du
01/01/2027, point 9) : un exemplaire neuf d'`outils/epargne_et_borne_du_taux.py`, et de ceux qu'il charge, reçoit une configuration
`Moteur` qui ne compose aucun bloc et fixe φ_b à la table. Ces outils et leurs sorties ne changent pas. Arrivées : résolveur du
moteur, par `outils/plage_des_leviers.py`.

**Conventions** (§ 11.1) : π* = 2 % sauf mention, graine 0, état initial résolu, écart au contrôle apparié, tour n = pas n − 1. E : effort
net permanent en points de PIB ; E > 0 est une relance. Écart relatif : |x − x attendu|/max(|x attendu| ; 0,01) pour toutes les séries. Un
choc qui n'a pas eu lieu, ou un contrôle d'arrêt manqué, arrête l'outil et rien n'est publié.

**Critère 2 (a).** Témoin : composition « Dette-2 » d'`outils/blocs_des_options.py` posée sur les blocs réels à φ_b = 0, sinon le rappel
compterait deux fois ; b̄(π*) du tour lui est passée par l'argument `dette_visee`, pour les neuf essais. `T_rap`, écrite nulle par le
bloc du témoin, est comparée à l'impôt que la composition ajoute. Le plancher de 0,01 rend le seuil plus sévère, pour une grandeur
nulle par construction, que l'écart absolu de 1e−12 du § 11.1 : aucune n'a donc de règle à part.

**Option** `--phi-b` : même essai à une autre force du rappel, en diagnostic ; φ_b = 0 est le moteur d'avant M53. Les verdicts rendus ne
sont alors pas ceux du § 11.

**Commande** : `uv run python outils/rappel_de_dette.py`, environ deux minutes. Codes : 0, toutes les exigences tenues ; 1, une exigence
non tenue ; 2, une exigence non mesurable, aucune non tenue ; 3, contrôle d'arrêt manqué. Ni date ni durée dans la sortie ;
empreinte sur la sortie d'erreur.
"""

from __future__ import annotations

import argparse
import importlib.util
import math
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import numpy as np

from nations.assemblage import socle as assemblage
from nations.interface import partie
from nations.interface.journal import OrdreLu
from nations.leviers.journal import Journal
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.observation import comparaison_appariee as ca
from nations.observation.observateur import ObservateurNul
from nations.scenarios import initial


def _exemplaire_neuf():
    """`epargne_et_borne_du_taux.py` et les outils qu'il charge, à part de ceux qu'un autre appelant aurait déjà chargés : les
    remplacements faits ici ne les atteignent pas."""
    deja = sys.modules.pop("poids_du_taux", None)
    spec = importlib.util.spec_from_file_location("epargne_du_rappel_de_dette",
                                                  Path(__file__).resolve().parent / "epargne_et_borne_du_taux.py")
    sys.modules[spec.name] = module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules.pop("poids_du_taux", None)
        if deja is not None:
            sys.modules["poids_du_taux"] = deja
    return module


eb = _exemplaire_neuf()
pt, ft, li, fb = eb.pt, eb.ft, eb.li, eb.fb
pdl, es, resolveur, PI, FIN, N = fb.pdl, fb.es, fb.resolveur, eb.PI, eb.FIN, fb.N
ControleNonTenu, _n, _tableau, _section, _sci, _pct = ft.ControleNonTenu, fb._n, fb._tableau, fb._section, ft._sci, fb._pct

PHI_B = es.Parametres().phi_b  # table en vigueur, par an
ETA_D = es.Parametres().eta_D

# Seuils du § 11, fixés avant l'essai.
SEUIL_A2, RAPPEL_VISIBLE, PAS_1B = 1e-9, 1e-4, 720  # 1 (b) ; part du PIB, pas
SEUIL_2A, SEUIL_2C = 1e-12, 1e-9  # relatifs
SEUIL_4B = 1e-6  # relatif
ETENDUE_MAX = 0.479  # 6 (b), point
SEUIL_7A, DERNIERS_TOURS = 1e-3, 12  # relatif ; tours
SEUILS_A5 = {(-1.0, 60): "1,255", (-1.0, 120): "0,937", (1.0, 60): "1,306", (1.0, 120): "0,944"}  # point, ordre de `li.a5`
BORNE_D_USAGE = 4  # B3, points (P702)
VISIBLE_13, MOITIE = 0.1, 0.5  # 13 : % du PIB du mois ; part
ECARTS_DU_RETRAIT = (4.0, 1.0, 0.25, -0.25, -1.0, -3.0)  # points
TOURS_LUS = (12, 24, 60, 120)
DEPARTS = {"τ_H = 22 %": ("tau_H", 0.22, 1), "θ_Tr = 2 %": ("theta_Tr", 0.02, 1), "τ_F = 10 %": ("tau_F", 0.10, -1)}
CAS_ACCEPTES_PAR_M53 = frozenset({(0.0, "theta_Tr"), (0.02, "theta_Tr"), (0.10, "theta_Tr"), (0.02, "theta_G"), (0.10, "theta_G"),
                                  (0.02, "tau_H")})
NOMS = {"theta_G": "dépense", "tau_H": "barème", "theta_Tr": "transferts"}
TENU, NON_TENU, NON_MESURABLE = "tenu", "non tenu", "non mesurable"


# --- Configurations -----------------------------------------------------------------


@dataclass(frozen=True)
class Moteur(pt.Configuration):
    """Blocs réels seuls : ni option, ni voie, ni lecture. `rappel` : φ_b de la table des finances publiques, par an."""

    rappel: float = PHI_B

    @property
    def nom(self) -> str:
        return f"moteur, φ_b = {_n(self.rappel, 3)}"

    @property
    def table(self) -> dict[str, float]:
        return {"eta_D": self.eps, "phi_b": self.rappel}


@dataclass(frozen=True)
class Composee(pt.Configuration):
    """Composition « Dette-2 » sur les blocs réels à φ_b = 0 (table de `pt.Configuration`), b̄ suivant la cible du tour."""


def moteur(phi_b: float = PHI_B):
    return ft.Essai(Moteur(eps=ETA_D, detenue=True, rappel=phi_b))


def composee(phi_b: float = PHI_B):
    return ft.Essai(Composee(eps=ETA_D, detenue=True, forme="Dette-2", phi_b=phi_b))


def composer(assemblage_, conf, cad, **options):
    if isinstance(conf, Composee):
        options["dette_visee"] = lambda o: fb.dette_visee(o.pi_etoile)
    return eb.composer(assemblage_, conf, cad, **options)


_branche = ft.branche


@lru_cache(maxsize=None)
def branche(pi: float, facteurs: tuple = ()):
    """Branche de l'outil des trajectoires, graine 0 : l'état est alors celui de `nations.scenarios`."""
    b = _branche(pi, facteurs)
    return replace(b, etat=replace(b.etat, graine=0))


ft.branche, ft.horizon = branche, lambda essai: FIN  # 120 tours ; le critère 7 a son propre horizon
ft.blocs_des_options.blocs_de_l_option = composer


# --- Lignes publiées ----------------------------------------------------------------


class Ligne(NamedTuple):
    """Grandeur mesurée. `tenu` : vrai, faux, ou None, non mesurable ; sans objet si `seuil` est vide. `exigence` : la ligne compte
    dans le verdict du critère."""

    critere: str
    grandeur: str
    valeur: str
    unite: str
    denominateur: str
    fenetre: str
    seuil: str = ""
    tenu: bool | None = None
    exigence: bool = True


def verdict(lignes) -> str:
    """Verdict d'un critère sur ses exigences : un seul manque l'emporte sur un « non mesurable »."""
    return {True: TENU, False: NON_TENU, None: NON_MESURABLE}[ft._tenu(x.tenu for x in lignes if x.seuil and x.exigence)]


def code_de_sortie(verdicts) -> int:
    verdicts = list(verdicts)
    return 1 if NON_TENU in verdicts else 2 if NON_MESURABLE in verdicts else 0


DENOMINATEURS = {"%": "contrôle du même tour", "relatif": "max(∣x attendu∣ ; 0,01)"}


def depuis_constats(critere: str, constats) -> list[Ligne]:
    """Constats d'un outil des fiches T2 et T3, mêmes valeurs et mêmes seuils."""
    return [Ligne(critere, c.grandeur, "—" if c.valeur is None else _n(c.valeur, 4, c.unite in ("%", "point")), c.unite,
                  DENOMINATEURS.get(c.unite, "—"), c.fenetre, c.seuil, c.tenu, bool(c.seuil)) for c in constats]


def relatif(x, attendu) -> float:
    """Dénominateur commun du § 11.1 ; séries ou nombres. Une valeur non finie rend l'infini : `max` ignorerait un NaN."""
    x, attendu = np.asarray(x, dtype=float), np.asarray(attendu, dtype=float)
    ecart = float((np.abs(x - attendu) / np.maximum(np.abs(attendu), ft.tac.ml().PLANCHER)).max())
    return ecart if math.isfinite(ecart) else math.inf


# --- Critère 1 (b) ------------------------------------------------------------------


def critere_1b(essai) -> list[Ligne]:
    """Pays parti d'un seul réglage hors de la référence, dépense résolue : rappel non nul, et état stationnaire quand même."""
    zero, lignes = ft.modules().zero, []
    for nom, (levier, valeur, signe) in DEPARTS.items():
        fp = varier(PARAMETRES_DE_REFERENCE.finances_publiques, phi_b=essai.conf.rappel, **{levier: valeur})
        tables = replace(PARAMETRES_DE_REFERENCE, finances_publiques=fp)
        depart = initial.etat_initial(tables, initial.NORMALISATION_DE_REFERENCE, identifiant="A", graine=0)
        serie = zero.SerieDuTestZero(depart.etat, pas_par_an=N, r_bar=tables.banque_centrale.r_bar.valeur)
        releve = zero.Releve()
        _, arret = zero.derouler(depart, PAS_1B, zero.Ensemble(serie, releve))
        pas, centres = releve.pas[0], zero.centres(tables)
        part = pas["variables"]["T_rap"] / sum(pas[x] for x in "1234")
        lignes.append(Ligne("1 (b)", f"{nom} : T^rap", _n(part, 6, True), "part", "PIB du pas", "tour 1",
                            f"signe {'+' if signe > 0 else '−'}, ∣x∣ ≥ 1e−4", part * signe >= RAPPEL_VISIBLE))
        if arret is not None:
            lignes.append(Ligne("1 (b)", f"{nom} : {arret}", "—", "—", "—", f"{PAS_1B} pas", "aucun arrêt", False))
            continue
        nulles = {cle: abs(centres[cle] or 0.0) <= zero.SEUIL_NUL for cle in centres}
        juges = {cle: zero.juger_a2(serie, cle, centres[cle], nulles[cle], PAS_1B) for cle in centres}
        ecarts = [(pire, cle) for cle, (pire, _, rendu) in juges.items() if rendu != zero.SANS_OBJET and not nulles[cle]]
        pire, ou = max(ecarts)
        lignes.append(Ligne("1 (b)", f"{nom} : plus grand ∣x_t/x̄ − 1∣ ({ou}), {len(juges)} grandeurs d'A2", _sci(pire), "relatif",
                            "valeur résolue", f"{PAS_1B} pas", "≤ 1e−9 (nulles : 1e−12)",
                            all(rendu != zero.NON_TENU for _, _, rendu in juges.values())))
    return lignes


# --- Critère 2 ----------------------------------------------------------------------

CHOCS = {"contrôle": ft.controle,
         **{f"{NOMS[levier]}, E = {_n(E, 0, True)}": lambda e, levier=levier, E=E: ft.permanent(e, levier, E)
            for levier in ft.LEVIERS for E in (1.0, -1.0)},
         **{nom: f for nom, f in eb.CHOCS.items() if nom.startswith(("taux", "cible"))}}


def critere_2a(essai) -> list[Ligne]:
    """Neuf essais de 120 tours, toutes les séries communes (état, variables du pas, relevé), blocs réels contre composition."""
    temoin, lignes = composee(essai.conf.rappel), []
    for nom, choc in CHOCS.items():
        ici, la = choc(essai), choc(temoin)
        communes = [x for x in la.series if x in ici.series and x != "v:T_rap"]
        complet = min(ici.executes, la.executes) >= FIN and len(communes) == len(la.series) - 1 == len(ici.series) - 1
        ecarts = {x: relatif(ici.series[x][:FIN], la.series[x][:FIN]) for x in communes} if complet else {"arrêt": math.inf}
        if complet:  # impôt ajouté par la composition, lu sur T_H moins le barème et la couverture
            ecarts["T^rap"] = relatif(ici.series["v:T_rap"][:FIN], (la.series["T_rap"] * la.series["PIB"])[:FIN])
        pire = max(ecarts, key=ecarts.get)
        lignes.append(Ligne("2 (a)", f"{nom} : plus grand écart de {len(ecarts)} séries ({pire})", _sci(ecarts[pire]), "relatif",
                            "max(∣x∣ ; 0,01), composition", "tours 1 à 120", "≤ 1e−12", ecarts[pire] <= SEUIL_2A))
    return lignes


@lru_cache(maxsize=None)
def reference(pi: float, phi_b: float):
    """État résolu à π*, tables en vigueur, et le cadre qu'un levier laisse en place."""
    par = replace(pdl.reference(pi).par, phi_b=phi_b)
    return pdl.Reference(par, es.etat_stationnaire(par))


@lru_cache(maxsize=None)
def arrivee(pi: float, phi_b: float, levier: str, E: float):
    """Arrivée du résolveur du moteur pour un effort E permanent."""
    return pdl.arrivee(reference(pi, phi_b), levier, fb.valeur_du_levier(pi, levier, E))


def parts(r: float, e, T_rap: float) -> dict[str, float]:
    return {"r̂*": r, "D_c/(n_a PIB)": e.D_c / (N * e.PIB), "C/PIB": e.C / e.PIB, "I/PIB": e.I / e.PIB, "G/PIB": e.G / e.PIB,
            "T^rap/PIB": T_rap / e.PIB}


def configuration_de_la_fiche(phi_b: float):
    """« Dette-2 + Taux » de la fiche T2, arrivées seulement : H3 et H4 ont la même."""
    return replace(next(c for c in fb.CONFIGURATIONS if c.nom == "Dette-2 + Taux"), phi_b=phi_b, eps=ETA_D)


def critere_2c(essai) -> list[Ligne]:
    """Arrivées du résolveur contre celles de la fiche, écrites par paramètres équivalents."""
    phi_b, lignes = essai.conf.rappel, []
    conf = configuration_de_la_fiche(phi_b)
    for pi, levier in fb.CAS:
        ecarts = {}
        for E in fb.efforts(levier.nom, [float(k) for k in range(-3, 4)]):
            a, s = arrivee(pi, phi_b, levier.nom, E), fb.a_l_effort(conf, pi, levier.nom, E).solution
            if a.etat is None or s is None:
                ecarts[E, "arrivée absente"] = math.inf
                continue
            la = parts(s.r, s.etat, s.T_rap)
            ecarts |= {(E, nom): relatif(x, la[nom]) for nom, x in parts(a.r, a.etat, a.etat.T_rap).items()}
        (E, nom), pire = max(ecarts.items(), key=lambda x: x[1])
        lignes.append(Ligne("2 (c)", f"{NOMS[levier.nom]}, π* = {_pct(pi)} : plus grand écart ({nom}, E = {_n(E, 0, True)})", _sci(pire),
                            "relatif", "max(∣x∣ ; 0,01), fiche T2", "arrivée", "≤ 1e−9", pire <= SEUIL_2C))
    return lignes


# --- Critère 4 (b) ------------------------------------------------------------------


def etat_d_arrivee(essai, pi: float, a):
    """État du moteur à l'ouverture d'une arrivée du résolveur ; remplace, dans l'exemplaire neuf, celui des formes sans rappel."""
    o = resolveur.ouverture(a.etat, es.entrees_stationnaires(a.par))._asdict()
    postes = {nom: o[nom] for nom in initial.cat.NOMS_POSTES}
    nettes = {initial.cat.VALEUR_NETTE_FLUX[x]: initial.idt.valeur_nette_stock(postes, x) for x in initial.cat.SECTEURS}
    return replace(ft.branche(pi).etat, registre_prix=o["registre"], **postes, **nettes,
                   **{v.nom: o[initial.OUVERTURE_DES_VARIABLES[v.nom]] for v in initial.schema.VARIABLES_DES_BLOCS})


pt.etat_d_arrivee = etat_d_arrivee


class Point(NamedTuple):
    """Arrivée et paramètres du levier qui y mène."""

    etat: object
    par: object


def critere_4b(essai) -> list[Ligne]:
    """Toute arrivée admise est un point fixe d'un pas du moteur, sous chaque vitesse et chaque gain × 0,5 et × 2."""
    phi_b, points = essai.conf.rappel, []
    for pi, levier in fb.CAS:
        for E in fb.efforts(levier.nom, fb.EFFORTS_DE_VERDICT):
            a = arrivee(pi, phi_b, levier.nom, E)
            if not a.motifs:
                par, _ = pdl.parametres(reference(pi, phi_b), levier.nom, fb.valeur_du_levier(pi, levier.nom, E))
                points.append((pi, levier.nom, E, Point(a.etat, par)))
    branches = [()] + [((nom, k),) for nom in fb.VITESSES + fb.GAINS for k in (0.5, 2.0)]
    residus = {(p[:3], f): pt.residu_a_l_arrivee(essai, *p, f) for p in points for f in branches}
    perdues = [cle for cle, x in residus.items() if not math.isfinite(x)]
    pire = max((x for x in residus.values() if math.isfinite(x)), default=math.inf)
    pente = min(pdl.coefficient_de_richesse(replace(p.par, lambda_H=k * p.par.lambda_H), p.etat)
                for *_, p in points for k in (0.5, 1.0, 2.0))
    ou = f"{len(points)} arrivées, {len(branches)} branches"
    return [Ligne("4 (b)", "arrivées perdues" + (f", la première : {perdues[0]}" if perdues else ""), str(len(perdues)), "arrivées", "—",
                  ou, "= 0", not perdues),
            Ligne("4 (b)", "plus grand résidu d'un pas", _sci(pire), "relatif", "valeur d'ouverture", ou, "≤ 1e−6", pire <= SEUIL_4B),
            Ligne("4 (b)", "plus petit coefficient de richesse des ménages, λ_H × 0,5, 1 et 2", _sci(pente), "par pas", "—",
                  f"{len(points)} arrivées", "> 0", pente > 0)]


# --- Critère 6 ----------------------------------------------------------------------


def racines_du_domaine(pi: float, phi_b: float, levier: str, E: float) -> tuple[int, int]:
    """(racines de θ_G(r̂*) = θ_G tenue dans ]−5 % ; 100 %], pôles), comptés par balayage, sans supposer la marge d'unicité."""
    ref = reference(pi, phi_b)
    par, theta = pdl.parametres(ref, levier, fb.valeur_du_levier(pi, levier, E))
    res = es.resoudre_alpha(par, theta, es.normes_de(ref.etat))
    return sum(x["r"] > pdl.BORNE_C51 for x in res["racines"]), len(res["poles"])


def manque_6a(pi: float, phi_b: float, levier: str, E: float) -> str:
    """Première condition manquée, « » si l'arrivée existe, est unique, admise et dans le domaine garanti."""
    a, (racines, poles) = arrivee(pi, phi_b, levier, E), racines_du_domaine(pi, phi_b, levier, E)
    if a.motifs:
        return " ; ".join(a.motifs)
    if (racines, poles) != (1, 0):
        return f"{racines} racines, {poles} pôles"
    return "" if pdl.garantie(a) else pdl.MOTIF_GARANTI


def critere_6a(essai) -> list[Ligne]:
    lignes, tenus = [], 0
    for pi, levier in fb.CAS:
        efforts = fb.efforts(levier.nom, fb.EFFORTS_DE_VERDICT)
        manques = [(abs(E), E, m) for E in efforts if (m := manque_6a(pi, essai.conf.rappel, levier.nom, E))]
        etats = [arrivee(pi, essai.conf.rappel, levier.nom, E).etat for E in efforts]
        pire = max(abs(e.d_rho) for e in etats if e is not None)
        tenus += not manques
        detail = f" ; manqué à E = {_n(min(manques)[1], 2, True)} : {min(manques)[2]}" if manques else ""
        lignes.append(Ligne("6 (a)", f"{NOMS[levier.nom]}, π* = {_pct(pi)}, plus grand ∣Δϱ_L∣{detail}", _n(100 * pire, 2), "point", "—",
                            "arrivée, E de −3 à +3" if levier.nom != "theta_Tr" else "arrivée, E de 0 à +3",
                            "arrivée unique et admise, ≤ 10" if (pi, levier.nom) in CAS_ACCEPTES_PAR_M53 else
                            "même lettre, attendu seulement", not manques, (pi, levier.nom) in CAS_ACCEPTES_PAR_M53))
    return lignes + [Ligne("6 (a)", "cas tenus sur neuf (attendu : 9 ; verdict de M53, 6 sur 9, publié)", str(tenus), "cas", "—", "arrivée")]


@lru_cache(maxsize=None)
def profil(phi_b: float) -> dict[float, float]:
    """r̄(π*) aux sept cibles, θ_G et normes de l'état résolu à 2 %, b̄ de chaque cible (mesure (α) de #80), par an."""
    par = reference(PI, phi_b).par
    return {pi: es.mesure_alpha(par, pi, N)["r_alpha"] for pi in es.PROFIL_PI}


def etendue(valeurs) -> float:
    return 100 * (max(valeurs) - min(valeurs))


def critere_6b(essai) -> list[Ligne]:
    r = profil(essai.conf.rappel)
    autre = fb.etendue(configuration_de_la_fiche(essai.conf.rappel))
    if autre is None or abs(autre - etendue(r.values())) > 1e-9:
        raise ControleNonTenu(f"critère 6 (b) : étendue {etendue(r.values())!r} au résolveur, {autre!r} par la fiche T2")
    return [Ligne("6 (b)", "étendue du taux réel neutre (" + " ; ".join(f"{_pct(pi)} : {_n(100 * x, 4)}" for pi, x in r.items()) + ")",
                  _n(etendue(r.values()), 4), "point", "—", "arrivée, π* de 0 à 10 %", "≤ 0,479", etendue(r.values()) <= ETENDUE_MAX)]


def critere_6c(essai) -> list[Ligne]:
    lignes, phi_b = [], essai.conf.rappel
    for pi, levier in fb.CAS:
        for E in fb.efforts(levier.nom, (1.0, -1.0)):
            a, ref = arrivee(pi, phi_b, levier.nom, E), reference(pi, phi_b)
            dr = 100 * (a.r - ref.par.rbar)
            dette = 100 * (a.etat.D_c / a.etat.PIB - ref.etat["D_c"] / ref.etat["PIB"]) / N
            ou = f"{NOMS[levier.nom]}, E = {_n(E, 0, True)}, π* = {_pct(pi)}"
            lignes += [Ligne("6 (c)", f"{ou} : Δr̂*", _n(dr, 3, True), "point", "—", "arrivée", exigence=False),
                       Ligne("6 (c)", f"{ou} : Δr̂* par point de dette consolidée", _n(100 * dr / dette, 1), "point de base",
                             "Δ dette, points de PIB annuel", "arrivée", exigence=False)]
    return lignes


# --- Critère 7 ----------------------------------------------------------------------


def horizon_du_critere_7(essai) -> int:
    return max(ft.H, math.ceil(ft.DEMI_VIES * ft.demi_vie(essai)))


@lru_cache(maxsize=None)
def transferts(essai, E: float, nb_pas: int):
    """(transferts portés à E dès le tour 1, contrôle) ; refus si les transferts visés ne sont pas ceux de l'effort."""
    b = ft.branche(PI)
    choc = ft.derouler(((0, ft.assembler(essai, PI, ft.tables_du_levier("theta_Tr", E)), 0.0),), b.etat, nb_pas)
    controle = ft.derouler(((0, ft.assembler(essai, PI, b.ordonnanceur.parametres), 0.0),), b.etat, nb_pas)
    attendu = fb.valeur_du_levier(PI, "theta_Tr", E) * reference(PI, essai.conf.rappel).etat["p"] * reference(
        PI, essai.conf.rappel).etat["y_pot"]
    lu = choc.au_tour("v:Tr_lev", 1)
    if lu is None or not abs(lu - controle.au_tour("v:Tr_lev", 1) - attendu) <= ft.TOL * attendu:
        raise ControleNonTenu(f"transferts, E = {E!r} : choc non injecté, {lu!r} visés au tour 1")
    return choc, controle


def plafond_de_caisse(verses, vises) -> tuple[list[int], float]:
    """(tours où les transferts versés sont sous les transferts visés, part non versée du total visé)."""
    verses, vises = np.asarray(verses), np.asarray(vises)
    return [int(t) + 1 for t in np.flatnonzero(verses < vises)], 1 - float(verses.sum()) / float(vises.sum())


def arrivee_jugee(distance: float, tours_plafonnes: list[int], fin: int) -> bool:
    """7 (a) et (b) : distance au seuil, et plafond de caisse inactif dans les 12 derniers tours."""
    return distance <= SEUIL_7A and not any(t > fin - DERNIERS_TOURS for t in tours_plafonnes)


def critere_7(essai) -> list[Ligne]:
    fin, lignes = horizon_du_critere_7(essai), []
    for E in (1.0, 3.0):
        (choc, controle), ou = transferts(essai, E, fin), f"transferts, E = {_n(E, 0, True)}"
        plafonnes, part = plafond_de_caisse(choc.series["v:Tr"], choc.series["v:Tr_lev"])
        if 1 in plafonnes:
            raise ControleNonTenu(f"{ou} : plafond de caisse actif dès le tour 1, choc non injecté")
        if choc.executes < fin or controle.executes < fin:
            lignes.append(Ligne("7 (a)", f"{ou} : {choc.refus or controle.refus}", "—", "—", "—", f"{fin} tours", "aucun arrêt", False))
            continue
        a = arrivee(PI, essai.conf.rappel, "theta_Tr", E)
        e = a.etat
        attendues = {"r_hat": a.r, "i_CB": e.i_CB, "glissement": PI, "dette": e.D_c / (N * e.PIB), "I": e.I / e.PIB, "C": e.C / e.PIB,
                     "G": e.G / e.PIB, "y": e.y / reference(PI, essai.conf.rappel).etat["y"], "tu": e.tu, "K/y": e.K_vol / (N * e.y),
                     "T_cou": e.T_cou / e.PIB, "T_rap": e.T_rap / e.PIB, "Tr": e.Tr / e.PIB}
        lues = {nom: choc.au_tour(nom, fin) for nom in ft.GRANDEURS_D_ARRIVEE}
        lues |= {"y": lues["y"] / controle.au_tour("y", fin), "Tr": choc.au_tour("v:Tr", fin) / choc.au_tour("PIB", fin)}
        distances = {nom: relatif(lues[nom], attendues[nom]) for nom in attendues}
        pire = max(distances, key=distances.get)
        mention = f", transferts servis en partie aux tours {plafonnes[0]} à {plafonnes[-1]}" if plafonnes else ""
        lignes += [
            Ligne("7 (a)", f"{ou} : plus grande distance à l'arrivée ({pire}), {len(distances)} grandeurs, r̂* = {_n(100 * a.r, 2)} %{mention}",
                  _sci(distances[pire]), "relatif", "max(∣x∣ ; 0,01), forme fermée", f"tour {fin}", "≤ 1e−3",
                  arrivee_jugee(distances[pire], plafonnes, fin)),
            Ligne("7 (b)", f"{ou} : tours où le plafond de caisse est actif", str(len(plafonnes)), "tours", "—", f"tours 1 à {fin}"),
            Ligne("7 (b)", f"{ou} : part des transferts non versée", _n(100 * part, 3), "%", "transferts visés cumulés", f"tours 1 à {fin}")]
    return lignes


# --- Critère 13 ---------------------------------------------------------------------


@lru_cache(maxsize=None)
def tours_de_la_partie(phi_b: float, ordres: tuple[tuple[int, float], ...]):
    """Tours de 120 mois joués par `nations.interface.partie` ; `ordres` : (mois, écart de taux en points)."""
    fp = varier(PARAMETRES_DE_REFERENCE.finances_publiques, phi_b=phi_b)
    pays = partie.depart(replace(PARAMETRES_DE_REFERENCE, finances_publiques=fp))
    journal = partie.saisir_les_ordres(tuple(OrdreLu(m, x / 100) for m, x in ordres), pays)[0] if ordres else Journal()
    return partie.derouler(pays, journal)


def rappel_cumule(avec, sans, mois: int) -> float:
    """Écart cumulé du rappel au témoin, avec le signe de « dont impôt payé » : mêmes dénominateur et fenêtre que `ca.repartition`."""
    ecart = math.fsum(x.variables["T_rap"] / x.variables["p"] - x0.variables["T_rap"] / x0.variables["p"]
                      for x, x0 in zip(avec[:mois], sans[:mois], strict=True))
    return -100 * ecart / math.fsum(ca.pib(x0) / x0.variables["p"] for x0 in sans[:mois])


def signes_contraires(rappel: float, dette: float) -> bool:
    """Signe contraire à « Dette publique » alors que les deux écarts atteignent 0,1 : à transmettre à `jeu`."""
    return rappel * dette < 0 and min(abs(rappel), abs(dette)) >= VISIBLE_13


def critere_13(essai) -> list[Ligne]:
    phi_b, lignes = essai.conf.rappel, []
    sans = tours_de_la_partie(phi_b, ())
    for points in (1.0, -1.0):
        for fin, ordres in (("tenu", ((1, points),)), ("retiré au tour 13", ((1, points), (13, 0.0)))):
            avec, ou = tours_de_la_partie(phi_b, ordres), f"taux {_n(points, 0, True)} point {fin}"
            rappel = [100 * (x.variables["T_rap"] / ca.pib(x) - x0.variables["T_rap"] / ca.pib(x0))
                      for x, x0 in zip(avec, sans, strict=True)]
            dette = ca.effet_sur_la_dette(avec, sans)
            impot = {t: ca.repartition(avec, sans, "menages_impot", t) for t in TOURS_LUS}
            premier = next((t for t, x in enumerate(rappel, 1) if abs(x) >= VISIBLE_13), None)
            contraires = [t for t, d in zip(ca.TOURS_LUS, dette, strict=True) if signes_contraires(rappel[t - 1], d)]
            fenetre = "tours " + ", ".join(map(str, TOURS_LUS))

            def suite(f, decimales):
                return " ; ".join(_n(f(t), decimales, True) for t in TOURS_LUS)
            lignes += [
                Ligne("13 (a)", f"{ou} : T^rap", suite(lambda t, r=rappel: r[t - 1], 4), "%", "PIB du mois", fenetre),
                Ligne("13 (a)", f"{ou} : écart de « Dette publique »", " ; ".join(_n(x, 3, True) for x in dette), "point",
                      "PIB des 12 derniers mois", fenetre),
                Ligne("13 (a)", f"{ou} : premier tour où ∣T^rap∣ atteint 0,1 %", str(premier or "aucun"), "tour", "PIB du mois",
                      "tours 1 à 120"),
                Ligne("13 (a)", f"{ou} : part du rappel dans « dont impôt payé »",
                      suite(lambda t, a=avec, i=impot: 100 * rappel_cumule(a, sans, t) / i[t], 1), "%", "écart cumulé de l'impôt", fenetre),
                Ligne("13 (a)", f"{ou} : tours de signe contraire à « Dette publique », à transmettre à jeu",
                      ", ".join(map(str, contraires)) or "aucun", "tour", "—", fenetre)]
    for levier in ft.LEVIERS:
        for E in (1.0, -1.0):
            choc = ft.permanent(essai, levier, E)
            reprise = {t: 100 * choc.au_tour("T_rap", t) / E for t in TOURS_LUS}  # points de PIB par point de PIB
            lignes.append(Ligne("13 (b)", f"{NOMS[levier]}, E = {_n(E, 0, True)} : part de l'effort reprise par T^rap"
                                + (", plus de la moitié : à transmettre à jeu" if reprise[FIN] > MOITIE else ""),
                                " ; ".join(_n(100 * x, 1) for x in reprise.values()), "%", "E, points de PIB",
                                "tours " + ", ".join(map(str, TOURS_LUS))))
    return lignes


# --- § 11.3 -------------------------------------------------------------------------


def critere_a5(essai) -> list[Ligne]:
    """Seuils de la fiche, recalculés par l'outil sur le statu quo et comparés aux valeurs publiées avant de juger."""
    constats, lignes = pt.constats(essai, "A5"), []
    for c, ((E, tour), publie) in zip(constats, SEUILS_A5.items(), strict=True):
        calcule = float(c.seuil.removeprefix("≤ ").replace(",", "."))
        if abs(calcule - float(publie.replace(",", "."))) > 5.01e-4:
            raise ControleNonTenu(f"A5, E = {E!r}, tour {tour} : seuil {c.seuil}, {publie} publié")
        lignes += depuis_constats("A5", [c])
    return lignes


def sous(essai, f, *args):
    """`f`, fonction d'`epargne_et_borne_du_taux.py`, sur l'essai voulu : elle lit la configuration `REEL` de son module."""
    eb.REEL = essai
    return f(*args)


def negatif_sous_la_borne(nom: str, hausse: int, bas: float) -> bool:
    """Taux négatif à la borne d'usage sous une hausse répétée ou en série : le motif de P702 ne tiendrait plus."""
    return hausse == BORNE_D_USAGE and nom != "seule" and bas < 0


def critere_b3(essai) -> list[Ligne]:
    constats = pt.constats(essai, "B3")
    borne = constats[-1].valeur
    lignes = [x._replace(unite="% par an", denominateur="—") for x in depuis_constats("B3 (a)", constats[:-1])]
    lignes.append(Ligne("B3 (a)", "borne de saisie, règle du § 2.5 de T3", str(borne or "aucune"), "points", "—", "tours 1 à 120",
                        "≥ 4 (P702)", borne is not None and borne >= BORNE_D_USAGE))
    for nom, (E, profils) in eb.CAS.items():  # jointes à une dépense réduite : mesure seule, hors du motif de P702
        for hausse in eb.HAUSSES:
            bas, tour, rang = min((*sous(essai, eb.plus_bas_taux, hausse, p, E), k) for k, p in enumerate(profils))
            calendrier = "" if len(profils) == 1 else ", {} tours tenus puis {} de retrait".format(*eb.CALENDRIERS[rang])
            alerte = " ; négatif : revient au mainteneur (P702)" if not E and negatif_sous_la_borne(nom, hausse, bas) else ""
            lignes.append(Ligne("B3 (a)", f"plus bas taux directeur, hausse de {hausse} points {'jointe à ' if E else ''}{nom} (tour {tour}{calendrier}){alerte}",
                                _n(bas, 3), "% par an", "—", "tours 1 à 120"))
    return lignes


def critere_b5(essai) -> list[Ligne]:
    """R, et le signe des deux effets qu'il rapporte : A baisse, B hausse ; sinon R n'est pas lu."""
    constats, poids = list(pt.constats(essai, "B5")), ft.poids_du_taux(essai)
    A, B = (None, None) if poids is None else poids["glissement"][:2]
    lisible = poids is not None and A < 0 < B
    if constats[0].tenu is not None and not lisible:
        constats[0] = constats[0]._replace(tenu=None, grandeur=constats[0].grandeur + ", non lu : signe de A ou de B")
    return depuis_constats("B5", constats) + [Ligne("B5", "B, écart extrême du glissement, dépense de 1 point pendant 12 tours",
                                                    "—" if B is None else _n(B, 4, True), "point", "—", "tours 1 à 36")]


def parts_effacees(phi_b: float, points: float) -> dict[int, float]:
    """Tour du retrait total (2 à 120) → part du plus grand écart de prix effacée douze mois après. Écart saisi au tour 1 ;
    dénominateur : le plus grand écart atteint jusqu'à douze mois après le retrait. Chaque retrait repart de l'état de la hausse."""
    b, essai = ft.branche(PI), moteur(phi_b)
    o = ft.assembler(essai, PI, b.ordonnanceur.parametres)

    def suivre(etat, ecart: float, nb_pas: int) -> list:
        etats, entrees = [etat], assemblage.entrees_du_tour(ecart_taux=ecart)
        for _ in range(nb_pas):
            etats.append(ft.ordo.executer_pas(etats[-1], entrees, o, ObservateurNul()))
        return etats
    sans = [e.registre_prix[0] for e in suivre(b.etat, 0.0, FIN + N)[1:]]
    tenus = suivre(b.etat, points / 100, FIN)
    if tenus[1].i_D == b.etat.i_D:
        raise ControleNonTenu(f"message de retrait : écart de {points} points sans effet sur le taux des dépôts")
    rendu = {}
    for retrait in range(2, FIN + 1):
        avec = [e.registre_prix[0] for e in tenus[1:retrait] + suivre(tenus[retrait - 1], 0.0, N + 1)[1:]]
        ecarts = [x / x0 - 1 for x, x0 in zip(avec, sans, strict=False)]
        rendu[retrait] = 1 - ecarts[-1] / max(ecarts, key=abs)
    return rendu


def texte_du_retrait(m: float) -> str:
    """Règle du § 11.3 (P762), m non arrondie."""
    if m >= 1 / 3:
        return "« un tiers ou plus »"
    if m >= 1 / 4:
        return "« un quart ou plus »"
    return "« Un an après, une partie du plus grand effet sur les prix est effacée. »" if m > 0 else "phrase retirée"


def message_de_retrait(essai) -> list[Ligne]:
    lignes, minima = [], []
    for points in ECARTS_DU_RETRAIT:
        lues = parts_effacees(essai.conf.rappel, points)
        tour = min(lues, key=lues.get)
        minima.append(lues[tour])
        lignes.append(Ligne("Message", f"écart de {_n(points, 2, True)} point : plus petite part effacée (retrait au tour {tour})",
                            _n(lues[tour], 4), "part", "plus grand écart de prix", "douze mois après, retraits aux tours 2 à 120"))
    return lignes + [Ligne("Message", f"m, plus petite des six ; texte selon la règle : {texte_du_retrait(min(minima))}",
                           _n(min(minima), 4), "part", "plus grand écart de prix", "idem")]


# --- Contrôles et sortie ------------------------------------------------------------


def controler(essai) -> None:
    """L'essai est le moteur de `nations.assemblage` : mêmes tables, même état, mêmes blocs, même trajectoire au bit."""
    fp = varier(PARAMETRES_DE_REFERENCE.finances_publiques, phi_b=essai.conf.rappel)
    depart = partie.depart(replace(PARAMETRES_DE_REFERENCE, finances_publiques=fp))
    b = ft.branche(PI)
    o = ft.assembler(essai, PI, b.ordonnanceur.parametres)
    if o.parametres != depart.parametres or b.etat != depart.etat:
        raise ControleNonTenu("tables ou état initial autres que ceux de `nations.scenarios`")
    blocs = ft.blocs_des_options.blocs_de_l_option(assemblage, essai.conf, fb.cadre(essai.conf, PI, PI))
    if [type(x) for x in blocs] != [type(x) for x in assemblage.blocs_du_socle_complet()]:
        raise ControleNonTenu("blocs autres que ceux de `nations.assemblage`")
    for points in (0.0, 1.0):
        fin = assemblage.derouler(depart.etat, FIN, assemblage.assembler(depart.parametres), ObservateurNul(),
                                  lambda t, x=points: assemblage.entrees_du_tour(ecart_taux=x / 100))
        lu = (pt.taux_decide(essai, ((0, 1),)) if points else ft.controle(essai)).au_tour("e:r_hat_etoile", FIN)
        if lu != fin.r_hat_etoile:
            raise ControleNonTenu(f"trajectoire, écart de {points} point : r̂* = {lu!r}, {fin.r_hat_etoile!r} au moteur")


CRITERES = {
    "1 (b)": ("Départ hors référence", critere_1b), "2 (a)": ("Trajectoires contre la composition de la fiche", critere_2a),
    "2 (c)": ("Arrivées contre celles de la fiche", critere_2c), "4 (b)": ("Arrivées indépendantes des vitesses", critere_4b),
    "6 (a)": ("Choix budgétaires d'usage", critere_6a), "6 (b)": ("Taux neutre selon la cible, tenue par construction", critere_6b),
    "6 (c)": ("Taux d'arrivée, mesure", critere_6c), "7": ("Transferts, arrivée et plafond de caisse", critere_7),
    "13": ("Ce que le joueur voit du rappel, mesure", critere_13),
    "A3": ("Cible à contresens", lambda e: depuis_constats("A3", pt.constats(e, "A3"))),
    "A3 bis": ("Cible suivie", lambda e: depuis_constats("A3 bis", pt.constats(e, "A3 bis"))),
    "A5": ("Écart d'inflation, E = ±1", critere_a5), "B3 (a)": ("Plus bas taux et borne de saisie", critere_b3),
    "B4": ("Consommation", lambda e: depuis_constats("B4", pt.constats(e, "B4"))), "B5": ("Poids du taux", critere_b5),
    "B7": ("Rebond au retrait", lambda e: depuis_constats("B7", pt.constats(e, "B7"))),
    "Message": ("Phrase du message de retrait, mesure", message_de_retrait)}
MESURES = ("6 (c)", "13", "Message")


def mesurer(phi_b: float) -> dict[str, list[Ligne]]:
    essai = moteur(phi_b)
    controler(essai)
    return {critere: f(essai) for critere, (_, f) in CRITERES.items()}


def rendre(phi_b: float, mesures: dict[str, list[Ligne]]) -> tuple[str, int]:
    """(texte, code de sortie)."""
    verdicts = {c: "mesure" if c in MESURES else verdict(lignes) for c, lignes in mesures.items()}
    temoin = "" if phi_b == PHI_B else " **Diagnostic** : force du rappel autre que celle de la table ; verdicts hors du § 11."
    sections = [
        "# Rappel de dette : critères de Dette-2 sur le moteur réel (#338)\n\nFiche `docs/blocs/fermeture_budgetaire.md`, § 11. "
        f"φ_b = {_n(phi_b, 3)} par an, b̄ suivant la cible.{temoin}",
        _section("Verdicts", _tableau(("critère", "objet", "verdict"), [(c, CRITERES[c][0], v) for c, v in verdicts.items()]))]
    for c, lignes in mesures.items():
        sections.append(_section(f"{c} : {CRITERES[c][0]}", _tableau(
            ("grandeur", "valeur", "unité", "dénominateur", "fenêtre", "seuil", "verdict"),
            [(x.grandeur, x.valeur, x.unite, x.denominateur, x.fenetre, x.seuil or "—",
              "mesure" if not x.seuil else verdict([x._replace(exigence=True)]) + ("" if x.exigence else " (attendu)"))
             for x in lignes]), f"Verdict : {verdicts[c]}."))
    return "\n\n".join(sections) + "\n", code_de_sortie(verdicts.values())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--phi-b", type=float, default=PHI_B, help="force du rappel, par an ; table en vigueur par défaut")
    phi_b = parser.parse_args(argv).phi_b
    try:
        sortie, code = rendre(phi_b, mesurer(phi_b))
    except ControleNonTenu as exc:
        print(f"Contrôle d'arrêt non tenu, rien n'est publié : {exc}", file=sys.stderr)
        return 3
    ft.publier(sortie)
    return code


if __name__ == "__main__":
    raise SystemExit(main())

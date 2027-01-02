"""Tests de l'outil `outils/fermeture_budgetaire.py` (#317, étape 1), en propriétés.

Aucune valeur mesurée d'une option n'est figée ici : seules le sont celles du statu quo, déjà publiées par
`outils/plage_des_leviers.py` et par la fiche. La contre-épreuve A (chaque règle évaluée une fois) est un contrôle de
l'outil, éprouvé ici sur des versions fautives ; la contre-épreuve B déroule un pas du moteur avec les équations au pas
de la fiche `docs/blocs/fermeture_budgetaire.md` (§ 3.0.1), portées par `outils/blocs_des_options.py`.
"""

import importlib.util
import math
import re
import sys
from dataclasses import fields, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from nations.assemblage import socle as assemblage
from nations.etat import schema
from nations.moteur import ordonnanceur as ordo
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES
from nations.noyau import catalogue
from nations.noyau.identites import valeur_nette_stock
from nations.observation.observateur import ObservateurNul
from nations.scenarios import initial

RACINE = Path(__file__).resolve().parents[2]
CIBLES = (0.0, 0.02, 0.10)
UN_POINT = [(levier, E) for levier in ("theta_G", "tau_H") for E in (1.0, -1.0)]


def _charger(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def outil():
    return _charger("fermeture_budgetaire", RACINE / "outils" / "fermeture_budgetaire.py")


@pytest.fixture
def fautif():
    """Copie neuve de l'outil, sans cache partagé, à rendre fautive."""
    nom = "fermeture_budgetaire_fautive"
    yield _charger(nom, RACINE / "outils" / "fermeture_budgetaire.py")
    del sys.modules[nom]


def configuration(outil, nom):
    return next(c for c in outil.CONFIGURATIONS if c.nom == nom)


# --- Contrôles d'arrêt et statu quo ---------------------------------------------------


def test_controles_d_arret(outil):
    """Statu quo retrouvé, options neutralisées, effort nul, « Capital » neutre, contre-épreuve A."""
    outil.controler()
    assert len(outil.CONFIGURATIONS) == len({c.nom for c in outil.CONFIGURATIONS}) == 16


# (π*, E) : Δr̂* du statu quo en points, par θ_G, τ_H et θ_Tr ; None : effort hors du domaine du levier.
STATU_QUO = {
    (0.0, 1): (3.46, 3.56, 3.41), (0.0, -1): (-2.71, -2.59, None), (0.0, 3): (16.19, 20.46, 15.74),
    (0.02, 1): (3.60, 3.71, 3.54), (0.02, -1): (-2.79, -2.66, None), (0.02, 3): (17.33, 22.68, 16.84),
    (0.10, 1): (3.98, 4.15, 3.94), (0.10, -1): (-3.01, -2.88, None), (0.10, 3): (21.30, 33.69, 20.77),
}


def test_valeurs_du_statu_quo(outil):
    sq = outil.STATU_QUO
    for (pi, E), attendus in STATU_QUO.items():
        for levier, attendu in zip(("theta_G", "tau_H", "theta_Tr"), attendus, strict=True):
            if attendu is not None:
                assert round(outil.ecart_de_taux(sq, pi, levier, E), 2) == attendu, (pi, E, levier)
    for pi, levier in outil.CAS:
        assert outil.a_l_effort(sq, pi, levier.nom, 5.0).motifs == (outil.pdl.AUCUNE_RACINE,)
        if levier.nom != "theta_Tr":
            assert outil.a_l_effort(sq, pi, levier.nom, -3.0).motifs == (outil.pdl.MOTIF_C51,)
    assert round(outil.etendue(sq), 3) == 0.379
    p = outil.profil(sq)
    assert round(100 * (p[0.03].solution.r - p[0.02].solution.r), 3) == -0.068
    assert round(outil.valeur_du_levier(0.02, "theta_G", 1.0), 7) == 1.0453600
    assert round(100 * (outil.valeur_du_levier(0.02, "tau_H", 1.0) - 0.25), 7) == -1.1514853
    assert round(100 * outil.valeur_du_levier(0.02, "theta_Tr", 1.0), 7) == 1.0005677


def test_effort_inverse_de_la_valeur(outil):
    for pi, levier in outil.CAS:
        for E in (0.0, 0.5, 3.0):
            assert abs(outil.effort(pi, levier.nom, outil.valeur_du_levier(pi, levier.nom, E)) - E) <= 1e-12


# --- « Dette » ------------------------------------------------------------------------


def test_dette_signe_du_rappel_et_formes(outil):
    """T^rap a le signe de D_c − D̄ ; Dette-1 et Dette-2 ont la même arrivée à cible inchangée, non au critère 4."""
    une, deux = (configuration(outil, nom) for nom in ("Dette-1", "Dette-2"))
    for pi in CIBLES:
        for levier, E in UN_POINT:
            s = outil.a_l_effort(une, pi, levier, E).solution
            vise = outil.cadre(une, pi, pi).b_bar * 12 * s.etat.p * s.etat.y_pot
            assert s.T_rap * (s.etat.D_c - vise) > 0 and s.T_rap * E > 0
            assert s == outil.a_l_effort(deux, pi, levier, E).solution
    assert abs(outil.profil(une)[0.10].solution.r - outil.profil(deux)[0.10].solution.r) > 1e-3


def test_dette_reduit_l_ecart_de_taux(outil):
    """Sous φ = 1, |Δr̂*| décroît strictement en φ_b à E = ±1, depuis le statu quo."""
    dette = configuration(outil, "Dette-2")
    suite = [outil.STATU_QUO, *(replace(dette, phi_b=x) for x in outil.GRILLES["phi_b"])]
    for pi in CIBLES:
        for levier, E in UN_POINT:
            ecarts = [abs(outil.ecart_de_taux(c, pi, levier, E)) for c in suite]
            assert all(a > b for a, b in zip(ecarts, ecarts[1:], strict=False)), (pi, levier, E, ecarts)


@pytest.mark.parametrize("nom", ["Dette-1", "Dette-2 + Capital"])
def test_fermeture_lineaire_en_u_sous_dette(outil, nom):
    """θ_G = α′ + β′ u, β′ < 0, de r̂* = −30 % à 300 %, et racine égale à celle du balayage."""
    conf = configuration(outil, nom)
    for pi in CIBLES:
        cad = outil.cadre(conf, pi, pi)
        par, theta = outil.pdl.parametres(cad.ref, "tau_H", outil.valeur_du_levier(pi, "tau_H", 1.0))
        f = outil.Fermeture(conf, cad, par, theta)

        def en(u, f=f, par=par):
            return f.ecart(f.termes(par.rbar - math.log(u) / par.zeta))
        beta = en(2.0) - en(1.0)
        assert beta < 0
        for r in (-0.30, -0.05, 0.05, 0.5, 1.0, 3.0):
            u = math.exp(-par.zeta * (r - par.rbar))
            assert abs(en(u) - (en(1.0) + beta * (u - 1))) <= 1e-12 * max(1.0, u)
        balayage = outil.es.racines_balayage(lambda r, f=f: f.ecart(f.termes(r)))
        assert balayage["poles"] == [] and len(balayage["racines"]) == 1
        assert abs(balayage["racines"][0]["r"] - f.arrivee().solution.r) <= 1e-10


def test_rappel_deduit_de_l_assiette(outil):
    """F1 : à l'état rendu, T_H = τ_H (Y^HS − T^rap) + T^cou + T^rap avec T^rap = φ_b (D_c − D̄)/n_a, φ_b non réduit."""
    for nom in ("Dette-2", "Dette-3", "Dette-1 + Taux"):
        conf = replace(configuration(outil, nom), assiette_reduite=True)
        for pi in CIBLES:
            cad = outil.cadre(conf, pi, pi)
            for levier, E in UN_POINT:
                par, theta = outil.pdl.parametres(cad.ref, levier, outil.valeur_du_levier(pi, levier, E))
                f = outil.Fermeture(conf, cad, par, theta)
                for r in f.arrivee().racines:
                    e = f.solution(r).etat
                    rappel = conf.phi_b / 12 * (e.D_c - cad.b_bar * 12 * e.p * e.y_pot)
                    T_H = par.tau_H * (e.Y_HS - rappel) + e.T_cou + rappel
                    assert abs(T_H - e.T_H) <= 1e-12 * e.PIB and abs(rappel) > 1e-6 * e.PIB


# --- « Taux » et « Capital » ----------------------------------------------------------


@pytest.mark.parametrize("nom", ["Taux", "Dette-1 + Taux"])
def test_richesse_visee_sous_taux(outil, nom):
    """ν croît avec r̂*, sans dépendre de λ_H ; C = V_H [1/(ν n_a) + π*^pas − γ̄]."""
    conf = configuration(outil, nom)
    for pi in CIBLES:
        solutions = [outil.a_l_effort(conf, pi, "theta_G", E).solution for E in (-1.0, 0.0, 1.0, 2.0)]
        assert all(a.r < b.r and a.par.nu_H < b.par.nu_H for a, b in zip(solutions, solutions[1:], strict=False))
        for s in solutions:
            e = s.etat
            assert abs(e.C - e.V_H * (1 / (s.par.nu_H * 12) + e.pis - e.gam)) <= 1e-12 * e.PIB
        cad = outil.cadre(conf, pi, pi)
        par, theta = outil.pdl.parametres(cad.ref, "theta_G", outil.valeur_du_levier(pi, "theta_G", 1.0))
        autre = outil.Fermeture(conf, cad, replace(par, lambda_H=par.lambda_H / 2), theta).arrivee().solution
        assert (autre.r, autre.par.nu_H) == (solutions[2].r, solutions[2].par.nu_H)


def test_racine_hors_du_domaine_de_nu(outil, monkeypatch):
    """Une racine où ν λ_H ≥ 1 est publiée avec son motif et ne compte pas : seuil Δϱ = ln[1/(ν_H λ_H)]/ε."""
    par = outil.reference(0.02).par
    for eps in outil.GRILLES["eps"]:
        conf = outil.Configuration(eps=eps)
        cad = outil.cadre(conf, 0.02, 0.02)
        f = outil.Fermeture(conf, cad, par, cad.ref.etat["theta_G"])
        seuil = par.rbar + math.log(1 / (par.nu_H * par.lambda_H)) / eps
        for ecart, dedans in ((-1e-9, True), (1e-9, False)):
            monkeypatch.setattr(f, "racines", lambda r=seuil + ecart: ((r,), ()))
            monkeypatch.setattr(f, "solution", lambda r: SimpleNamespace(r=r, motifs=()))
            a = f.arrivee()
            assert (len(a.racines), len(a.hors_domaine)) == ((1, 0) if dedans else (0, 1))
            assert a.motifs == (() if dedans else (outil.MOTIF_LAMBDA_H,)) and (a.solution is not None) == dedans
        monkeypatch.setattr(f, "racines", lambda r=seuil + 0.01: ((par.rbar, r), ()))
        a = f.arrivee()
        assert a.motifs == () and a.solution.r == par.rbar and len(a.hors_domaine) == 1
        assert outil.MOTIF_LAMBDA_H in outil._racines(a.racines, a.hors_domaine, "aucune")
        # Un pôle suit la même règle : seul celui du domaine est un motif de refus.
        for pole, motifs in ((seuil + 0.01, ()), (seuil - 0.01, (outil.MOTIF_POLE,))):
            monkeypatch.setattr(f, "racines", lambda p=pole: ((par.rbar,), (p,)))
            a = f.arrivee()
            assert a.motifs == motifs and len(a.poles) == len(motifs) and len(a.poles_hors_domaine) == 1 - len(motifs)


def test_perte_d_une_arrivee_sous_lambda_H(outil, fautif, monkeypatch):
    """3 (a) sous « Taux » : l'arrivée se perd exactement à Δϱ = ln[1/(2 ν_H λ_H)]/ε, avec λ_H × 2 ; une arrivée refusée
    est comptée et signalée ; sans « Taux », aucune perte."""
    par = outil.reference(0.02).par
    for eps in outil.GRILLES["eps"]:
        conf = outil.Configuration(eps=eps)
        cad = outil.cadre(conf, 0.02, 0.02)
        f = outil.Fermeture(conf, cad, par, cad.ref.etat["theta_G"])
        seuil = par.rbar + math.log(1 / (2 * par.nu_H * par.lambda_H)) / eps
        for ecart, motifs, attendu in ((-1e-9, (), None), (1e-9, (), "arrivée perdue"),
                                       (1e-9, ("B < 0",), "arrivée perdue (B < 0)")):
            monkeypatch.setattr(f, "racines", lambda r=seuil + ecart: ((r,), ()))
            monkeypatch.setattr(f, "solution", lambda r, m=motifs: SimpleNamespace(r=r, motifs=m))
            assert outil.perte_sous_lambda_H(f.arrivee()) == attendu
    assert not outil.perte_d_arrivee(configuration(outil, "Dette-2")) and outil.critere_3(outil.STATU_QUO).tenu_a
    # Une seule arrivée perdue, à un seul effort de la grille, suffit ; ±5 n'y entre pas.
    def a_l_effort(conf, pi, levier, E):
        perdue = (pi, levier, E) in perdues
        return SimpleNamespace(nu_lambda_H=(0.2, 0.6 if perdue else 0.4), motifs=())
    fautif.a_l_effort = a_l_effort
    for perdues, attendu in (({(0.10, "tau_H", -2.75)}, True), ({(0.10, "tau_H", 5.0)}, False), (set(), False)):
        assert fautif.perte_d_arrivee(fautif.STATU_QUO) == attendu


@pytest.mark.parametrize("nom", ["", "Taux", "Dette-2", "Dette-2 + Taux"])
def test_capital_ne_change_que_le_niveau(outil, nom):
    """« Capital » laisse r̂*, les parts du PIB et les bornes à 1e−10 ; y/y_réf = u^{α/(1−α)}, x = u^{1/(1−α)}."""
    avec = configuration(outil, f"{nom} + Capital" if nom else "Capital")
    sans = configuration(outil, nom or "Statu quo")
    for pi in CIBLES:
        e_ref = outil.reference(pi).etat
        for levier, E in UN_POINT:
            a, b = (outil.a_l_effort(c, pi, levier, E) for c in (avec, sans))
            assert outil._ecart(a, b) <= 1e-10
            e, u = a.solution.etat, math.exp(-8.0 * a.solution.etat.d_rho)
            x = e.K_vol / e_ref["K_vol"]  # emploi inchangé : capital par travailleur
            assert e.y / e_ref["y"] == pytest.approx(u ** (avec.alpha / (1 - avec.alpha)), rel=1e-12)
            assert x == pytest.approx(u ** (1 / (1 - avec.alpha)), rel=1e-12) and (e.y - e_ref["y"]) * E < 0
    for a, b in zip(*(outil.plage(c, 0.02, outil.pdl.LEVIERS[1], False) for c in (avec, sans)), strict=True):
        assert a.motif == b.motif and abs(a.valeur - b.valeur) <= 1e-9


# --- Verdicts, sur des arrivées fabriquées --------------------------------------------


def test_coefficients_et_seuils_de_la_fiche(outil):
    """Coefficients du § 3.0.2 et seuils du § 2 de la fiche, écrits une seconde fois ; cadre de chaque forme."""
    assert outil.GRILLES == {"phi_b": (0.025, 0.05, 0.10), "eps": (1.25, 2.5, 5.0), "alpha": (0.20, 0.33, 0.40)}
    assert outil.CENTRE == {"phi_b": 0.05, "eps": 2.5, "alpha": 0.33}
    assert (outil.DOMAINE_GARANTI, outil.MARGE_SUPERNEUTRALITE, outil.PB_DE_LA_SOURCE, outil.TAUX_RELEVE) == (
        0.10, 0.001, 15.0, -0.0075)
    assert outil.EFFORTS_DE_VERDICT == tuple(k * 0.25 for k in range(-12, 13))
    for forme, phi, cible in (("Dette-1", 1.0, 0.02), ("Dette-2", 1.0, 0.10), ("Dette-3", 0.0, 0.10)):
        cad = outil.cadre(configuration(outil, forme), 0.10, 0.02)
        assert (cad.ref.par.phi, cad.b_bar) == (phi, outil.dette_visee(cible))
        e = outil.reference(0.02).etat
        assert (cad.rho_bar_L, cad.ref.etat["theta_G"]) == (e["rho_L"], e["theta_G"])
        assert cad.rho_bar_D == (1 + e["i_D"]) / 1.02 - 1
    constante = replace(configuration(outil, "Dette-3"), b_constant=True)
    assert outil.cadre(constante, 0.10, 0.02).b_bar == outil.dette_visee(0.02)


@pytest.mark.parametrize(("ecarts", "poles", "manque", "admise_F5"), [
    ((0.0,), (), None, True), ((0.0999,), (), None, True), ((0.1001,), (), "garanti", False),
    ((-0.0599,), (), None, True), ((0.0, 0.05), (), "2 racines", False), ((0.0, 0.20), (), "2 racines", True),
    ((-0.20, 0.0), (), None, True), ((), (), "aucune racine", False), ((0.0,), (0.90,), "pôle", True),
])
def test_unicite_et_domaine_garanti(outil, monkeypatch, ecarts, poles, manque, admise_F5):
    """Exigence 1 (a) : une seule racine dans ]−5 % ; 100 %], aucun pôle, |Δϱ_L| ≤ 10 points ; autre lecture F5."""
    cad = outil.cadre(outil.STATU_QUO, 0.02, 0.02)
    f = outil.Fermeture(outil.STATU_QUO, cad, cad.ref.par, cad.ref.etat["theta_G"])
    monkeypatch.setattr(f, "racines", lambda: (tuple(0.01 + x for x in ecarts), poles))
    monkeypatch.setattr(f, "solution", lambda r: SimpleNamespace(r=r, motifs=(), etat=SimpleNamespace(d_rho=r - 0.01)))
    a = f.arrivee()
    attendu = {"garanti": outil.MOTIF_GARANTI, "pôle": outil.MOTIF_POLE}.get(manque, manque)
    assert (a.manque, a.admise_F5) == (attendu, admise_F5)


def test_exigence_1a_a_chaque_effort(fautif):
    """Un seul effort manqué suffit à manquer le cas, sous chaque lecture, et lui seul."""
    def a_l_effort(conf, pi, levier, E):
        manque = (pi, levier, E) == (0.02, "tau_H", -2.25)
        return SimpleNamespace(manque="B < 0" if manque else None, admise_F5=not manque)
    fautif.a_l_effort = a_l_effort
    for lecture_F5 in (False, True):
        tenus = fautif.tenu_1a(fautif.STATU_QUO, lecture_F5)
        assert len(tenus) == 9 and [cas for cas, tenu in tenus.items() if not tenu] == [(0.02, "tau_H")]


def test_premier_effort(fautif):
    """Premier motif rencontré depuis E = 0, dans chaque sens, à 1e−6 point, du côté manqué ; E = 0 compris."""
    def motif(E):
        return "loin" if E >= 2.6 else "près" if E >= 1.3 else "rigueur" if E <= -0.6 else None
    fautif.a_l_effort = lambda conf, pi, levier, E: E
    for sens, seuil, attendu in ((1, 1.3, "près"), (-1, -0.6, "rigueur")):
        E, trouve = fautif.premier_effort(fautif.STATU_QUO, 0.02, "tau_H", sens, motif)
        assert trouve == attendu == motif(E) and abs(E - seuil) <= 1e-6
    assert fautif.premier_effort(fautif.STATU_QUO, 0.02, "theta_Tr", -1, motif) is None
    assert fautif.premier_effort(fautif.STATU_QUO, 0.02, "tau_H", 1, lambda E: "toujours") == (0.0, "toujours")
    assert fautif.manque_1a(SimpleNamespace(manque="B < 0")) == "B < 0"


def test_plage_et_intervalles(fautif):
    """Plage qui contient la référence ; référence refusée et valeurs admises ailleurs ; second intervalle refusé."""
    levier, admis = fautif.pdl.LEVIERS[1], []

    def arrivee(conf, pi, nom, x):
        dedans = any(bas <= x <= haut for bas, haut in admis)
        return SimpleNamespace(motifs=() if dedans else ("B < 0",),
                               solution=SimpleNamespace(etat=SimpleNamespace(i_CB=x - 0.95)))
    fautif.arrivee = arrivee
    cas = (fautif.STATU_QUO, 0.02, levier)
    admis[:] = [(0.905, 1.105)]
    for taux_positif, bas, motif in ((False, 0.905, "B < 0"), (True, 0.95, "taux directeur négatif")):
        basse, haute = fautif.plage(*cas, taux_positif)
        assert (basse.motif, haute.motif) == (motif, "B < 0")
        assert abs(basse.valeur - bas) <= 1e-9 and abs(haute.valeur - 1.105) <= 1e-9
    admis[:] = [(0.0, 0.805)]
    assert fautif.plage(*cas, False) is None
    assert re.match(r"référence refusée ; admis ailleurs : × 0,0000 .*domaine du levier ; × 0,8050", fautif._plage(*cas, False))
    assert fautif._plage(*cas, True) == "référence refusée ; aucun intervalle admis"
    admis[:] = [(0.905, 1.105), (1.505, 1.605)]
    with pytest.raises(fautif.ControleNonTenu, match="hors de la plage"):
        fautif.plage(*cas, False)


def test_verdict_du_critere_4(fautif):
    """Étendue au plus celle du statu quo + 0,1 point et arrivée admise aux sept cibles ; non mesurable sans arrivée
    unique. « Tenue par construction » : Dette-2 et Dette-3, si l'exigence est tenue."""
    def arrivees(haut, motifs=(), solution=True):
        rs = [0.01] * 6 + [0.01 + haut / 100]
        return {pi: SimpleNamespace(solution=SimpleNamespace(r=r) if solution else None, motifs=motifs)
                for pi, r in zip(fautif.es.PROFIL_PI, rs, strict=True)}
    essai, origine = configuration(fautif, "Dette-1"), fautif.profil
    for profil, verdict in ((arrivees(0.399), "tenue"), (arrivees(0.401), "manquée"),
                            (arrivees(0.1, ("pôle",)), "manquée"),
                            (arrivees(0.1, solution=False), fautif.NON_MESURABLE)):
        fautif.profil = lambda conf, p=profil: p if conf == essai else arrivees(0.300)
        assert fautif.verdict_4a(essai) == verdict
    fautif.profil = origine
    fautif.CONFIGURATIONS = tuple(configuration(fautif, nom) for nom in ("Statu quo", "Dette-1", "Dette-2"))
    for verdict, marquees in (("tenue", ["Dette-2"]), ("manquée", [])):
        fautif.verdict_4a = lambda conf, v=verdict: v
        assert [ligne.split("|")[1].strip() for ligne in fautif._critere_4().splitlines()
                if "tenue par construction" in ligne] == marquees


def test_pire_rapport(fautif):
    """Plus grand rapport de valeurs absolues au statu quo, sur les trois cibles ; None s'il manque une arrivée ; une
    arrivée refusée est comptée et signalée."""
    essai = configuration(fautif, "Dette-1")
    ecarts = {(pi, *cas): 0.5 for pi in CIBLES for cas in UN_POINT}
    fautif.ecart_de_taux = lambda conf, *cas: ecarts[cas] if conf == essai else 2.0 * cas[2]
    fautif.a_l_effort = lambda conf, *cas: SimpleNamespace(motifs=("B < 0",) if cas == refusee else ())
    for pi in CIBLES:
        for levier, E in UN_POINT:
            refusee = (pi, levier, E)
            ecarts[refusee] = -1.5
            assert fautif.pire_rapport(essai) == 0.75
            refus = fautif.refus_du_pire_rapport(essai)
            assert refus.startswith(levier) and f"{100 * pi:.0f} %" in refus and refus.endswith("B < 0")
            ecarts[refusee] = None
            assert fautif.pire_rapport(essai) is None
            ecarts[refusee] = 0.5
    refusee = None
    assert fautif.refus_du_pire_rapport(essai) == ""


def test_mentions_du_taux(outil):
    dessous, dehors = "dépend de #223", "hors de l'expérience relevée"
    assert [outil.mentions_du_taux(*x) for x in (
        (True, 0.0), (True, -0.0074), (True, -0.0076), (False, -0.0074), (False, -0.0076))] == [
        [], [dessous], [dessous, dehors], [], [dehors]]


def test_signe_contraire_en_lecture_secondaire(fautif):
    """Un Δr̂* de signe contraire à E est signalé dans les résumés (sections 6 et 7)."""
    fautif.tenu_1a = lambda conf: dict.fromkeys(range(9), True)
    fautif.pire_rapport, fautif.verdict_4a = lambda conf: 0.5, lambda conf: "tenue"
    for d, signale in ((1.0, False), (-1.0, True), (None, False)):
        fautif.ecart_de_taux = lambda conf, pi, levier, E, d=d: d
        assert ("signe contraire à E" in fautif._resume(fautif.STATU_QUO)[1]) == signale


def test_lignes_de_F5(fautif):
    """Seules les lignes où les deux lectures diffèrent sont affichées ; les autres sont comptées."""
    fautif._resume = lambda conf: ("",) * 5
    fautif.CONFIGURATIONS = (configuration(fautif, "Taux"),)
    fautif.tenu_1a = lambda conf, lecture_F5=False: {"a": True, "b": lecture_F5 and conf.eps == 5.0}
    sortie = fautif._lectures()
    assert "non affichées : 2 ; lignes qui diffèrent : 1." in sortie
    assert sortie.endswith("| Taux | ε = 5,000 | 1/9 | 2/9 |")


@pytest.mark.parametrize("manquee", [None, 0, 1, 2, 3])
def test_le_tri_lit_les_quatre_exigences(fautif, manquee):
    """Chaque exigence manquée met hors lice ; « non mesurable » n'est pas « tenue »."""
    def constats(conf):
        return SimpleNamespace(tenu_a=manquee != 1, perte=manquee == 1, rang_plein=manquee != 2)
    fautif.CONFIGURATIONS = tuple(configuration(fautif, f"Dette-{k} + Capital") for k in (1, 2, 3))
    fautif.tenu_1a, fautif.critere_3 = lambda conf: {"cas": manquee != 0, "autre": True}, constats
    fautif.verdict_4a = lambda conf: fautif.NON_MESURABLE if manquee == 3 else "tenue"
    fautif.pire_rapport = lambda conf: {"Dette-1": 0.6, "Dette-2": 0.4, "Dette-3": 0.8}[conf.forme]
    sortie = fautif._tri()
    assert sortie.count("| en lice |") == (3 if manquee is None else 0)
    ordre = "Dette-2 + Capital ; Dette-1 + Capital ; Dette-3 + Capital" if manquee is None else "Dette-2 + Capital"
    assert sortie.endswith(f"| {ordre} |") and sortie.count("λ_H × 2") == (3 if manquee == 1 else 0)


def test_affichage_du_critere_2(outil):
    """Niveau des prix = Δr̂*/a_I et points de base par point de dette, relus sur les valeurs affichées."""
    lignes = [[c.strip().replace("−", "-").replace(",", ".") for c in ligne.split("|")[1:-1]]
              for ligne in outil._critere_2().splitlines() if ligne.startswith(("| Statu quo | ", "| Dette-1 | "))]
    lignes = [c for c in lignes if len(c) == 10]
    assert len(lignes) == 2 * 3 * 4
    for _, _, _, E, d, rapport, prix, dette, pb, mentions in lignes:
        d, rapport, prix, dette, pb = map(float, (d, rapport, prix, dette, pb))
        assert d * float(E) > 0 and rapport > 0 and "signe contraire" not in mentions
        assert abs(prix - 4 * d) <= 0.01 and abs(pb - 100 * d / dette) <= 0.1
        assert ("même ordre" in mentions) == (pb <= 15.0)


# --- Critère 3, tri, mentions ---------------------------------------------------------


def test_rang_et_verdict_3a(outil):
    """3 (a) demande les résidus et aucune arrivée perdue ; 3 (b), le rang seul : une pente négative est une mention."""
    def constats(**champs):
        return outil.Critere3(**({"residu": 0.0, "points": 1, "D1": 1.0, "D2": 1.0, "dtheta": (0.1, 0.8), "pente": 0.1,
                                  "rang_plein": True, "racines": 1, "perte": False} | champs))
    assert constats().tenu_a and not constats(residu=2e-12).tenu_a and not constats(perte=True).tenu_a
    assert "λ_H × 2 : arrivée perdue" in outil._verdict_3a(constats(perte=True))
    assert constats().mention_b == constats(racines=2).mention_b == "—"
    assert "voir 5 (c)" in constats(racines=2, dtheta=(-0.1, 0.8)).mention_b


@pytest.mark.parametrize("nulle", [None, "D1", "D2", "dtheta"])
def test_rang_plein_a_chaque_racine(fautif, nulle):
    """Un seul terme nul, à une seule racine, fait manquer 3 (b) ; un signe négatif ne le fait pas."""
    origine, vues = fautif.Fermeture.solution, []

    def solution(self, r):
        s = origine(self, r)
        vues.append(r)
        if len(vues) == 10 and nulle is not None:
            return replace(s, etat=s.etat._replace(D2=0.0)) if nulle == "D2" else replace(s, **{nulle: 0.0})
        return replace(s, dtheta=-s.dtheta) if len(vues) == 11 else s
    conf = configuration(fautif, "Dette-1")
    for pi, levier in fautif.CAS:
        for E in (0.0, *fautif.efforts(levier.nom), *fautif.efforts(levier.nom, fautif.EFFORTS_DE_VERDICT)):
            fautif.a_l_effort(conf, pi, levier.nom, E)
    fautif.profil(conf)
    fautif.Fermeture.solution = solution
    fautif.residu_des_regles = lambda *args: 0.0
    assert fautif.critere_3(conf).rang_plein == (nulle is None)


def test_aucune_vitesse_dans_le_resolveur(outil):
    """Aucune vitesse, aucun gain dans les entrées du résolveur ; tous sont variés par la contre-épreuve A."""
    entrees = {f.name for f in fields(outil.resolveur.EntreesStationnaires)}
    declares = {f.name for f in fields(outil.es.Parametres)}
    assert len(outil.VITESSES) == 8 and len(outil.GAINS) == 4
    assert set(outil.VITESSES + outil.GAINS) <= declares and not entrees & set(outil.VITESSES + outil.GAINS)
    assert {nom for nom in declares if nom.startswith("lambda_")} == set(outil.VITESSES)


@pytest.mark.parametrize(("rapports", "attendu"), [
    ({"Dette-1": 0.60, "Dette-2": 0.40, "Dette-3": 0.80}, ["Dette-2", "Dette-1", "Dette-3"]),
    ({"Dette-1": 0.60, "Dette-2": 0.60, "Dette-3": 0.64}, ["Dette-3", "Dette-1", "Dette-2"]),
    ({"Dette-1": 0.60, "Dette-2": 0.60, "Dette-3": 0.66}, ["Dette-1", "Dette-2", "Dette-3"]),
    ({"Dette-1": 0.54, "Dette-2": 0.50, "Dette-3": 0.58}, ["Dette-1", "Dette-2", "Dette-3"]),
    ({"Dette-1": 0.60, "Dette-3": None}, ["Dette-1", "Dette-3"]), ({}, []),
])
def test_ordre_d_essai(outil, rapports, attendu):
    assert outil.ordre_d_essai(rapports) == attendu


def test_tri_des_formes(outil):
    oui, non = (True,) * 4, (False, True, True, False)
    rapports = {"Dette": {"Dette-1": 0.6, "Dette-2": 0.4, "Dette-3": 0.8}, "Taux": {"": 0.9}}
    toutes = {"Dette": dict.fromkeys(rapports["Dette"], oui), "Taux": {"": non}}
    assert outil.trier(toutes, rapports) == {
        "Dette": (["Dette-1", "Dette-2", "Dette-3"], ["Dette-2", "Dette-1", "Dette-3"]), "Taux": ([], [])}
    une = {"Dette": {"Dette-1": oui, "Dette-2": non, "Dette-3": non}, "Taux": {"": non}}
    assert outil.trier(une, rapports)["Dette"] == (["Dette-1"], ["Dette-1"])
    aucune = {"Dette": {"Dette-1": (False, True, True, True), "Dette-2": non, "Dette-3": (True, True, True, False)},
              "Taux": {"": non}}
    assert outil.trier(aucune, rapports) == {"Dette": ([], ["Dette-1"]), "Taux": ([], [""])}


def test_mention_du_cout(outil):
    assert [outil.mention_du_cout(*x) for x in ((0.0, 5.0), (0.0, -0.15), (-0.2, 5.0), (0.0, -0.05))] == [
        "gratuit", "à peine visible", "coût réel présent", "gratuit"]


# --- Outil fautif ---------------------------------------------------------------------


def _rappel_inverse(m):
    origine = m.Fermeture.__init__

    def initialiser(self, *args):
        origine(self, *args)
        self.phi_b = -self.phi_b
    m.Fermeture.__init__ = initialiser


def _rappel_absent_de_la_richesse(m):
    origine = m.Fermeture.richesse

    def richesse(self, q, nu):
        phi_b, self.phi_b = self.phi_b, 0.0
        try:
            return origine(self, q, nu)
        finally:
            self.phi_b = phi_b
    m.Fermeture.richesse = richesse


def _nu_oublie(m):
    m.Fermeture.nu = lambda self, q, exp=math.exp: self.par.nu_H * exp(0.0 * q.rho_D)


def _b_bar_d_une_autre_cible(m):
    origine = m.cadre
    m.cadre = lambda conf, pi, base: replace(origine(conf, pi, base), b_bar=m.dette_visee(0.04))


def _dette_visee_decalee(m):
    origine = m.dette_visee
    m.dette_visee = lambda pi: origine(pi) * (1 + 1e-6)


def _alpha_au_numerateur(m):
    origine = m._termes

    def termes(entrees, r, rho_bar_L, alpha):  # x = u au lieu de u^{1/(1−α)}
        return origine(entrees, r, rho_bar_L, alpha / (1 + alpha))
    m._termes = termes


def _norme_du_taux_oubliee(m):
    origine = m.cadre
    m.cadre = lambda conf, pi, base: replace(origine(conf, pi, base), rho_bar_D=0.0)


@pytest.mark.parametrize(("saboter", "controle", "nom", "message"), [
    (_rappel_inverse, "_regles_eprouvees", "Dette-1", "résidu de la fermeture|contre-épreuve A"),
    (_rappel_absent_de_la_richesse, "_regles_eprouvees", "Dette-1", "V_H = "),
    (_nu_oublie, "_regles_eprouvees", "Taux", "contre-épreuve A"),
    (_b_bar_d_une_autre_cible, "_effort_nul", "Dette-2", "E = 0"),
    (_dette_visee_decalee, "_statu_quo_retrouve", "Dette-2", "b̄"),
    (_alpha_au_numerateur, "_regles_eprouvees", "Capital", "contre-épreuve A"),
    (_norme_du_taux_oubliee, "_effort_nul", "Taux", "E = 0"),
])
def test_un_outil_fautif_ne_publie_rien(fautif, saboter, controle, nom, message):
    """Chaque faute est vue par le contrôle attendu, qui passe sur l'outil intact."""
    fautif.CONFIGURATIONS = (configuration(fautif, nom),)
    getattr(fautif, controle)()
    for cache in ("reference", "cadre", "_termes_du_balayage", "arrivee", "profil", "critere_3"):
        getattr(fautif, cache).cache_clear()
    saboter(fautif)
    with pytest.raises(fautif.ControleNonTenu, match=message):
        getattr(fautif, controle)()


def _fermeture(outil, conf, pi, levier, E):
    cad = outil.cadre(conf, pi, pi)
    return outil.Fermeture(conf, cad, *outil.pdl.parametres(cad.ref, levier, outil.valeur_du_levier(pi, levier, E)))


def test_contre_epreuve_A_voit_le_signe_du_rappel(outil):
    """Un rappel de signe contraire, ou un ν resté à ν_H, est vu par les règles relues sur l'ouverture."""
    f = _fermeture(outil, configuration(outil, "Dette-1 + Taux"), 0.02, "theta_G", 1.0)
    s = f.arrivee().solution
    assert outil.residu_des_regles(f, s) <= outil.TOL
    assert outil.residu_des_regles(f, replace(s, T_rap=-s.T_rap)) > 1e-6
    assert outil.residu_des_regles(f, replace(s, etat=s.etat._replace(ti=1.01 * s.etat.ti))) > 1e-6  # règle du socle
    assert outil.residu_des_regles(f, replace(s, par=replace(s.par, nu_H=f.par.nu_H))) > 1e-6


@pytest.mark.parametrize(("nom", "levier"), [("Capital", "theta_G"), ("Dette-3 + Capital", "theta_Tr")])
def test_contre_epreuve_A_sous_F4(outil, nom, levier):
    """F4 : dépense, transferts et dette visée relus sur le potentiel tendanciel ; la même arrivée relue sur le potentiel
    effectif, ou l'inverse, est vue."""
    vus = 0
    for tendanciel in (False, True):
        conf = replace(configuration(outil, nom), tendanciel=tendanciel)
        for E in (0.25, 0.5):
            f = _fermeture(outil, conf, 0.02, levier, E)
            autre = _fermeture(outil, replace(conf, tendanciel=not tendanciel), 0.02, levier, E)
            for r in f.arrivee().racines:
                s = f.solution(r)
                if outil.resolveur.relever_conditions(s.etat):
                    continue  # état refusé : les règles y sont écrêtées, ce n'est pas une arrivée
                assert outil.residu_des_regles(f, s) <= outil.TOL
                assert outil.residu_des_regles(autre, s) > 1e-6
                vus += 1
    assert vus >= 2


@pytest.mark.parametrize(("nom", "eprouvee"), [
    ("Dette-2", {"phi_b": 0.025}), ("Dette-2", {"phi_b": 0.10}), ("Dette-3", {"b_constant": True}),
    ("Capital", {"tendanciel": True})])
def test_contre_epreuve_A_couvre_la_grille_F3_et_F4(fautif, nom, eprouvee):
    """Une faute propre à une extrémité de la grille, à F3 ou à F4 arrête l'outil ; le centre seul ne la verrait pas."""
    conf, origine = configuration(fautif, nom), fautif.residu_des_regles
    visee = replace(conf, **eprouvee)
    fautif.CONFIGURATIONS = (conf,)
    fautif.residu_des_regles = lambda f, s: 1.0 if f.conf == visee else origine(f, s)
    assert fautif.critere_3(conf).residu <= fautif.TOL
    with pytest.raises(fautif.ControleNonTenu, match="contre-épreuve A"):
        fautif._regles_eprouvees()


def test_borne_basse_du_domaine(fautif):
    """En θ_G = 0, le signe de la dépense n'est que du bruit : le motif de borne est le domaine du levier, jamais une
    condition du résolveur ; une valeur refusée juste au-dessus de la borne reste refusée."""
    levier, juges = fautif.pdl.LEVIERS[1], []

    def arrivee(conf, pi, nom, x):
        juges.append(x)
        return SimpleNamespace(motifs=("condition theta_G du résolveur",) if x < seuil else (), solution=None)
    fautif.arrivee = arrivee
    for seuil, motif in ((1e-13, fautif.pdl.MOTIF_DOMAINE), (0.005, "condition theta_G du résolveur")):
        (basse, _), = fautif.intervalles(fautif.STATU_QUO, 0.02, levier, False)
        assert basse.motif == motif and abs(basse.valeur - (0.0 if seuil < 1e-10 else seuil)) <= 1e-9
    assert min(juges) > 0


def test_plus_petite_pente(outil):
    """Plus petite |dθ_G/dr̂*| publiée, sans entrer dans le verdict de rang."""
    seule, double = (outil.critere_3(configuration(outil, nom)) for nom in ("Statu quo", "Dette-3"))
    assert 0 < seule.pente == seule.dtheta[0]  # pentes toutes positives : la plus petite est la borne basse
    assert double.dtheta[0] < 0 < double.dtheta[1]  # deux racines : les bornes ne disent pas la plus petite
    assert 0 < double.pente < min(map(abs, double.dtheta)) and double.rang_plein


def test_residu_de_fermeture_refuse(outil):
    """Une racine déplacée de 1e−9 est refusée : l'état publié ferme le marché des biens à `TOL_F`."""
    conf = configuration(outil, "Dette-2 + Taux + Capital")
    cad = outil.cadre(conf, 0.02, 0.02)
    f = outil.Fermeture(conf, cad, cad.ref.par, cad.ref.etat["theta_G"])
    f.solution(0.01)
    with pytest.raises(outil.ControleNonTenu, match="résidu de la fermeture"):
        f.solution(0.01 + 1e-9)


def test_sortie_stable(fautif):
    """Deux rendus identiques sur deux modules neufs, colonnes régulières, ni valeur non finie ni zéro négatif. Trois
    configurations seulement (durée) : une linéaire, une à balayage, le statu quo."""
    noms = ("Statu quo", "Dette-2 + Capital", "Dette-3")
    autre = _charger("fermeture_budgetaire_bis", RACINE / "outils" / "fermeture_budgetaire.py")
    for m in (fautif, autre):
        m.CONFIGURATIONS = tuple(configuration(m, nom) for nom in noms)
    sortie = fautif.rendre()
    assert sortie == autre.rendre() and sortie.count("\n## ") == 8
    sections = sortie.split("\n## ")[1:]  # les comptes prospectifs le disent, au critère 1 et au tri (M53 reste publiée)
    assert [k for k, x in enumerate(sections, 1) if fautif.COMPTES_PROSPECTIFS in x] == [1, 8]
    assert "« non tenue » de la décision M53 restent publiés" in fautif.COMPTES_PROSPECTIFS
    assert not re.search(r"\b(nan|inf)\b", sortie)
    cellules = [c.strip() for ligne in sortie.splitlines() if ligne.startswith("|") for c in ligne.split("|")]
    assert not {c for c in cellules if c.startswith("−") and not c.strip("−0, %")}
    for bloc in sortie.split("\n\n"):
        assert len({ligne.count("|") for ligne in bloc.splitlines() if ligne.startswith("|")}) <= 1
    # Critère 1 : « dépend de #223 » si et seulement si (a) est tenue et si un effort de [−3 ; +3] rend i_CB négatif ;
    # critère 7 : écarts du statu quo à E = +1, relus sur `plage_des_leviers.py`.
    lignes = [[c.strip() for c in ligne.split("|")[1:-1]] for ligne in sortie.splitlines() if ligne.startswith("| ")]
    plages = [c for c in lignes if len(c) == 9 and c[3] in ("tenue", "manquée") and c[6].startswith(("×", "0,", "1", "2"))]
    assert len(plages) == 2 * 9
    for _, _, _, tenue, _, _, positive, _, mentions in plages:
        seuil = re.search(r"\(E = (−[\d,]+)\), taux directeur négatif", positive)
        negatif = seuil is not None and float(seuil[1].replace("−", "-").replace(",", ".")) > -3
        assert ("dépend de #223" in mentions) == (tenue == "tenue" and negatif)
    assert {c[2] for c in plages if "#223" in c[8]}
    for pi, levier in fautif.CAS:
        ref = fautif.reference(pi)
        e = fautif.pdl.arrivee(ref, levier.nom, fautif.valeur_du_levier(pi, levier.nom, 1.0)).etat
        ecart = fautif._n(100 * (e.C / ref.etat["C"] - 1), 2, True)
        assert ["Statu quo", fautif._pct(pi), levier.libelle, "+0,00", ecart, "gratuit"] in lignes
        if levier.nom != "theta_Tr":
            r = fautif.pdl.arrivee(ref, levier.nom, fautif.valeur_du_levier(pi, levier.nom, -5.0)).r
            ligne = next(c for c in plages if c[:3] == ["Statu quo", fautif._pct(pi), levier.libelle])
            assert ligne[7].startswith(f"−5 : r̂* = {fautif._n(100 * r, 2)} (")
        conf = fautif.CONFIGURATIONS[1]
        e = fautif.a_l_effort(conf, pi, levier.nom, 1.0).solution.etat
        y, C = 100 * (e.y / ref.etat["y"] - 1), 100 * (e.C / ref.etat["C"] - 1)
        assert y < -0.1 and [conf.nom, fautif._pct(pi), levier.libelle, fautif._n(y, 2, True), fautif._n(C, 2, True),
                             fautif.mention_du_cout(y, C)] in lignes


# --- Contre-épreuve B : un pas du moteur ----------------------------------------------


@pytest.fixture(scope="module")
def blocs_des_options():
    if "blocs_des_options" in sys.modules:
        return sys.modules["blocs_des_options"]
    return _charger("blocs_des_options", RACINE / "outils" / "blocs_des_options.py")


def _residu_d_un_pas(outil, blocs_des_options, conf, executee, salaire_tendanciel):
    """Plus grand écart relatif, après un pas depuis l'arrivée de `conf` (π* = 2 %, θ_G, E = +1), entre l'état et le
    sentier de croissance équilibrée, sous les équations au pas de `executee` et la forme de T3 demandée (F8)."""
    cad = outil.cadre(conf, 0.02, 0.02)
    par, theta = outil.pdl.parametres(cad.ref, "theta_G", outil.valeur_du_levier(0.02, "theta_G", 1.0))
    # Sans racine à E = +1 (Dette-3), le point est pris à E = −1, à la racine voisine de r̄.
    f = outil.Fermeture(conf, cad, par, theta)
    if not f.racines()[0]:
        par, theta = outil.pdl.parametres(cad.ref, "theta_G", outil.valeur_du_levier(0.02, "theta_G", -1.0))
        f = outil.Fermeture(conf, cad, par, theta)
    s = f.solution(min(f.racines()[0], key=lambda r: abs(r - par.rbar)))
    assert abs(s.r - par.rbar) > 1e-3
    o = outil.resolveur.ouverture(s.etat, outil.es.entrees_stationnaires(s.par))._asdict()
    positions = {nom: o[nom] for nom in catalogue.NOMS_POSTES}
    variables = {v.nom: o[initial.OUVERTURE_DES_VARIABLES[v.nom]] for v in schema.VARIABLES_DES_BLOCS}
    variables["pr"] = par.pr_0  # productivité tendancielle : N9 inchangée
    v_flux = {catalogue.VALEUR_NETTE_FLUX[x]: valeur_nette_stock(positions, x) for x in catalogue.SECTEURS}
    etat = schema.EtatPays(identifiant="A", graine=1, t=0, registre_prix=o["registre"], **positions, **v_flux,
                           **variables)
    statu_quo = outil.TABLE_DU_STATU_QUO
    assert set(statu_quo) == {"eta_D", "phi_b"}
    tables = replace(
        PARAMETRES_DE_REFERENCE, menages=varier(PARAMETRES_DE_REFERENCE.menages, eta_D=statu_quo["eta_D"]),
        finances_publiques=varier(PARAMETRES_DE_REFERENCE.finances_publiques, phi_b=statu_quo["phi_b"]))
    assert initial.resolution(tables, initial.NORMALISATION_DE_REFERENCE).entrees == (
        outil.es.entrees_stationnaires(outil.reference(0.02).par))
    tables = replace(tables, finances_publiques=varier(tables.finances_publiques, theta_G=theta, phi=conf.phi))
    apres = ordo.executer_pas(etat, assemblage.entrees_du_tour(), ordo.assembler(
        PHASES, blocs_des_options.blocs_de_l_option(assemblage, executee, cad, salaire_tendanciel=salaire_tendanciel),
        tables, assemblage.ENTREES_DU_SOCLE), ObservateurNul())
    e, constants = s.etat, ("U", "N", "N_pa", "mu_tilde", "i_L", "i_D", "pi_e", "r_hat_etoile", "pi_etoile", "ti",
                            "varrho_bar_D", "varrho_bar_L")
    volumes = ("v_e", "IN_vol", "pr", "K_vol", "y_m1")
    facteurs = {nom: 1.0 if nom in constants else e.Gr if nom in volumes else e.Gam
                for nom in (*positions, *v_flux, *variables)}
    echelle = 12 * e.PIB
    return max(abs(getattr(apres, nom) - k * getattr(etat, nom))
               / (echelle if nom in positions or nom in v_flux else max(abs(getattr(etat, nom)), 1e-300))
               for nom, k in facteurs.items() if getattr(etat, nom) != 0.0 or nom in positions)


@pytest.mark.parametrize(("nom", "salaire_tendanciel"), [
    ("Dette-2", False), ("Dette-3", False), ("Taux", False), ("Capital", False), ("Capital", True),
    ("Dette-2 + Taux + Capital", False), ("Dette-2 + Taux + Capital", True)])
def test_un_pas_du_moteur_reste_a_l_arrivee(outil, blocs_des_options, nom, salaire_tendanciel):
    """Contre-épreuve B : chaque stock croît de Γ̄, chaque volume de G_r ; r̂*, ti et U inchangés, à 1e−10, sous les deux
    formes de T3. Une pièce omise au pas fait quitter l'arrivée."""
    conf = configuration(outil, nom)
    assert _residu_d_un_pas(outil, blocs_des_options, conf, conf, salaire_tendanciel) <= 1e-10
    for piece in ("phi_b", "eps", "alpha"):
        if getattr(conf, piece) is not None:
            assert _residu_d_un_pas(outil, blocs_des_options, conf, replace(conf, **{piece: 0.0}),
                                    salaire_tendanciel) > 1e-6, piece

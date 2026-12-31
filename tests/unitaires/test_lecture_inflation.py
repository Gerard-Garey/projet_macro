"""Tests de l'outil `outils/lecture_inflation.py` et des lectures d'`outils/blocs_des_options.py` (#263), en propriétés : nulle
valeur mesurée d'une option n'est figée. Trajectoires réelles bornées à 120 tours ; verdicts sur des trajectoires posées."""

import importlib.util
import math
import sys
import time
from dataclasses import replace
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nations.assemblage import socle as assemblage
from nations.moteur.parametres import varier

CHEMIN = Path(__file__).resolve().parents[2] / "outils" / "lecture_inflation.py"
PI_E, CIBLE, MANQUE, TENU, MUET = 0.05, 0.01, False, True, None


@pytest.fixture(scope="module")
def outil():
    spec = importlib.util.spec_from_file_location("lecture_inflation", CHEMIN)
    sys.modules[spec.name] = module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.horizon_reel, module.ft.horizon = module.ft.horizon, lambda essai: 120  # `ft`, exemplaire neuf propre à ce module
    return module


def _pas(outil, essai, etat, ecart_taux=0.0):
    """(variables du pas, montants par terme, état de clôture) d'un pas du moteur, sous un écart de taux du joueur."""
    vu, ft = SimpleNamespace(termes={}), outil.ft
    def relever(e):
        if type(e) is ft.FinDePas:
            vu.v, vu.etat = dict(e.variables_du_pas), e.etat
        else:
            vu.termes.update({(ligne, nom): x for ligne, termes in e.montants for nom, x in termes})
    ft.ordo.executer_pas(etat, assemblage.entrees_du_tour(ecart_taux=ecart_taux), ft.assembler(
        essai, 0.02, ft.branche(0.02).ordonnanceur.parametres), SimpleNamespace(relever=relever))
    return vu.v, vu.termes, vu.etat


@pytest.mark.parametrize(("nom", "entreprises", "menages", "taux", "a_pi"), [
    ("S0", CIBLE, CIBLE, CIBLE, None), ("E", PI_E, CIBLE, CIBLE, None), ("EM", PI_E, PI_E, CIBLE, None),
    ("EM-R", PI_E, PI_E, PI_E, None), ("EM, a_π = 1,45", PI_E, PI_E, CIBLE, 1.45)])
def test_equations_a_la_main(outil, nom, entreprises, menages, taux, a_pi):
    """Équations du § 3.0.1 récrites sur les seuls nombres de l'état : π^e = 5 %, π* = 1 %, glissement 2 %, et T_F non nul, sans
    quoi F4 serait muette. Paramètres : inflation lue par les entreprises, les ménages, la règle de taux ; l'État lit π*."""
    b, essai = outil.ft.branche(0.02), next(e for e in outil.ESSAIS if e.nom == nom)
    s, p = replace(b.etat, pi_e=PI_E, pi_etoile=CIBLE, T_F_m1=0.01), b.ordonnanceur.parametres
    (v, q, fin), n, bc = _pas(outil, essai, s), 12, p.banque_centrale
    inv, men, fp = p.investissement, p.menages, p.finances_publiques
    g = (1 + p.production.g_pr.valeur) ** (1 / n) * (1 + p.travail.g_N.valeur) ** (1 / n)  # facteurs par pas
    gamma = {pi: g * (1 + pi) ** (1 / n) for pi in (entreprises, menages, s.pi_etoile)}
    ecart, P, W = (1 + s.i_L) / (1 + entreprises) - 1 - s.varrho_bar_L, s.registre_prix[0], max(0, s.D_H) + s.B_H
    volume, tu, YD = (s.ti * g * s.y_m1 * math.exp(-inv.eta_r * ecart), inv.tu_bar * math.exp(inv.zeta * ecart),
                      gamma[menages] * s.YD_m1)
    vise = men.nu_H * n * (YD - ((1 + menages) ** (1 / n) - 1) * W)
    i = (1 + s.r_hat_etoile) * (1 + taux) + (a_pi or bc.a_pi) * (P / s.registre_prix[12] - 1 - s.pi_etoile) - 1
    f, i_ref = (1 + s.pi_etoile) ** (1 / n), (1 + bc.r_bar.valeur) * (1 + s.pi_etoile) - 1
    potentiel = P * f * s.pr * (1 - p.travail.U_eq) * s.N_pa
    T_cou = fp.phi * (i - i_ref) / n * (s.B_H + s.B_Bk + s.Res - s.L_CB)
    recus = sum(q[terme] for terme in (("5", "WB"), ("10", "iD_DH"), ("14", "Div_F"), ("15", "Div_Bk")))
    lus = {**v, "ti": fin.ti, "Y_HS": fin.Y_HS_m1, "ligne 12": q["12", "ires_Res"], "BC2": fin.r_hat_etoile, "BC3": fin.pi_e}
    for quoi, x in {
            "varrho_L": ecart + s.varrho_bar_L, "tu_etoile": tu, "ti": s.ti * math.exp(inv.lambda_ti.valeur / n * (v["tu"] - tu)),
            "I_vol_plan": volume, "I_plan": P * (1 + entreprises) ** (1 / n) * volume,  # S1, S2, S6, S3, S4 ; F2, F4 ; H2 à H4
            "D_etoile_F": inv.nu_F * n * P * (1 + entreprises) ** (2 / n) * fin.v_e, "T_e_F": gamma[entreprises] * s.T_F_m1,
            "YD_e": YD, "V_etoile_H": vise, "C_regle": YD - (gamma[menages] - 1) * W - men.lambda_H.valeur / n * (vise - W),
            "i_regle": i, "i_CB": i, "Pi_CB": i / n * (s.B_CB + s.L_CB - s.Res), "ligne 12": i / n * s.Res,  # BC1, BC6
            "BC2": s.r_hat_etoile + bc.a_I.valeur / n * math.log(1.02 / 1.01), "BC3": 0.05 - bc.lambda_e.valeur / n * 0.03,
            "G_vise": potentiel * fp.theta_G, "Tr_lev": potentiel * fp.theta_Tr, "T_cou": T_cou,  # E1, E6, E4
            "T_H": fp.tau_H * gamma[s.pi_etoile] * s.Y_HS_m1 + T_cou, "Y_HS": recus + (1 - f) * max(0, s.D_H) - T_cou,  # E3, E12
            }.items():
        assert (fin.pi_etoile, lus[quoi]) == (CIBLE, pytest.approx(x, rel=1e-11, abs=1e-15)), quoi
    assert a_pi or _pas(outil, essai, s := replace(s, pi_e=0.033, pi_etoile=0.033)) == _pas(outil, outil.S0, s)  # S0 au bit


def test_ecart_de_taux_lu_par_les_blocs_8_composes(outil):
    """Écart du joueur variable, non nul, sur 24 pas : S0 à a_π donné, celui de la table, est le bloc réel au bit ; sous EM-R et EM
    à a_π = 1,45, i_CB = i^règle + écart et Π^CB est au taux décidé, la prescription du premier pas étant celle de l'écart nul.
    θ_CB = 0,5 : sans titres à la banque centrale, Π^CB serait nul à tout taux. Mutations : écart ignoré ; écart ajouté à i^règle ;
    Π^CB au taux de la règle."""
    ft, S0 = outil.ft, outil.S0
    b = ft.branche(0.02)
    table = varier(b.ordonnanceur.parametres.banque_centrale, theta_CB=0.5)
    tables = replace(b.ordonnanceur.parametres, banque_centrale=table)

    def pas(essai, ecarts=(0.01, -0.005, 0.02)):
        etat, rendus, o = b.etat, [], ft.assembler(essai, 0.02, tables)
        for t in range(24):
            ouverture, vu = etat, []
            etat = ft.ordo.executer_pas(etat, assemblage.entrees_du_tour(ecart_taux=ecarts[t % 3]), o,
                                        SimpleNamespace(relever=vu.append))
            rendus.append((ouverture, dict(vu[-1].variables_du_pas), [e.montants for e in vu[:-1]], etat))
        return rendus
    compose = replace(S0, conf=replace(S0.conf, a_pi=table.a_pi))
    blocs = ft.blocs_des_options.blocs_de_l_option(assemblage, compose.conf, outil.fb.cadre(compose.conf, 0.02, 0.02))
    assert type(blocs[6]).__name__ == "BanqueCentraleDeLaLecture"
    au_bit = repr(pas(compose)) == repr(pas(S0))  # `repr` d'un flottant le détermine au bit ; comparé hors de l'assertion, dont
    assert au_bit  # le compte rendu d'écart serait interminable
    for essai in (outil.EM_R, outil.TEMOIN):
        rendus = pas(essai)
        for t, (o, v, _, _) in enumerate(rendus):
            assert v["i_CB"] == v["i_regle"] + (0.01, -0.005, 0.02)[t % 3], (essai.nom, t)
            assert v["Pi_CB"] == pytest.approx(v["i_CB"] / 12 * (o.B_CB + o.L_CB - o.Res), rel=1e-12), (essai.nom, t)
        assert abs(rendus[-1][0].B_CB + rendus[-1][0].L_CB - rendus[-1][0].Res) > 1e-3
        assert rendus[0][1]["i_regle"] == pas(essai, (0.0, 0.0, 0.0))[0][1]["i_regle"]


def test_statu_quo_retrouve(outil, monkeypatch):
    """Valeurs [S] de la fiche, sauf A2 et A7, longues ; arrêt publié du banc de #247 ; cible alternée ; choc non posé : arrêt."""
    S0, a3_bis = outil.S0, outil.constats(outil.S0, "A3 bis")
    monkeypatch.setattr(outil, "constats", lambda _, nom: a3_bis if nom == "A3 bis" else (SimpleNamespace(valeur=math.nan),))
    lus = [("poussée", "+0,32", outil.poussee(S0)), *(x for x in outil.releve_du_statu_quo() if x[0][:2] not in ("A2", "A7"))]
    assert len(lus) == 28 and [x for x in lus if not outil.retrouve(*x[1:])] == [] and not outil.retrouve("−0,51", 0.51)
    assert outil.desancrage(S0, 0.02)[0] == outil.banc_247().PAS_D_ARRET_04[0.02] != outil.desancrage(outil.EM, 0.02)[0]
    assert list(outil.aller_retour(S0, 1, 3, True).series["pi_etoile"]) == ([0.02 + 0.01] * 3 + [0.02] * 3) * 20
    monkeypatch.setattr(outil, "replace", lambda etat, **champs: etat)
    with pytest.raises(outil.ft.ControleNonTenu, match="non injectée"):
        outil.sous_cibles(S0, ((2, 0.03),), 4)


def _posee(outil, nb=120, **ecarts):
    """Trajectoire plate de `nb` tours, sauf `ecarts` : série → {tour : écart}, en % pour un volume, en points sinon."""
    ft, noms = outil.ft, (*outil.ft.VOLUMES, *outil.ft.GRANDEURS_D_ARRIVEE, "mensuelle", "pi_e", "pi_etoile")
    series = {nom: np.full(nb, float(nom in ft.VOLUMES)) for nom in noms}
    for nom, tour, x in ((nom, tour, x) for nom, par_tour in ecarts.items() for tour, x in par_tour.items() if tour <= nb):
        series[nom][tour - 1] += x / 100
    return ft.Trajectoire(nb, None if nb >= 120 else RuntimeError("arrêt posé"), series, frozenset({"1"}), 0.0)


@pytest.fixture
def pose(outil, monkeypatch):
    """Contrôle plat ; `pose(nom=f)` remplace des fonctions de l'outil, `pose(module, nom=f)` celles d'un module réutilisé."""
    def poser(module=outil, **fonctions):
        for nom, f in fonctions.items():
            monkeypatch.setattr(module, nom, f)
    poser(outil.ft, controle=lambda essai, plat=_posee(outil, 720): plat)
    poser(constats=outil.constats.__wrapped__)  # sans mémoire : `outil.tenu` relit la trajectoire posée
    return poser


@pytest.mark.parametrize("sens", [-1, 1])
def test_verdicts_des_marches(outil, pose, sens):
    """A3 et A3 bis : la marche de `sens` est posée, l'autre conforme ; écarts comptés dans le sens de la marche."""
    def lire(critere, nb=120, **ecarts):
        conforme = {"glissement": {24: 0.1001, 120: 0.5001}}
        pose(marche=lambda essai, s: _posee(outil, nb if s == sens else 120, **{nom: {t: s * x for t, x in e.items()}
             for nom, e in (conforme | ecarts if s == sens else conforme).items()}))
        return outil.tenu(outil.EM, critere)
    for serie, dernier in (("y", 24), ("mensuelle", 24), ("C_vol", 2)):
        for tour, x, attendu in ((1, -.0999, TENU), (1, -.1001, MANQUE), (dernier, -.1001, MANQUE), (dernier + 1, -9, TENU)):
            assert lire("A3", **{serie: {tour: x}}) is attendu, (serie, tour, x)
    assert [lire("A3", nb) for nb in (0, 1, 23, 24)] == [MANQUE] * 3 + [TENU] and lire("A3 bis", 119) is MANQUE  # arrêts
    for g in ({}, {24: 0, 1: .1001}, {5: -.0999}, {25: -9}):
        assert lire("A3 bis", glissement={24: .1001, 120: .5001, **g}) is TENU, g
    for g in ({24: .0999}, {24: 0, 25: 9}, {120: .4999}, {120: 0, 119: 9}, {5: -.1001}):
        assert lire("A3 bis", glissement={24: .1001, 120: .5001, **g}) is MANQUE, g
    juges = [outil.borne(outil.EM, "", x, "", "", 0.1, bas).tenu for x in (0.1, None, math.nan) for bas in (False, True)]
    assert juges == [TENU, TENU, MANQUE, MANQUE, MUET, MUET]  # seuil compris ; arrêt ; non mesurable


def test_horloge_du_systeme_intacte(outil):
    """L'horloge de processeur d'A9 est posée sur l'exemplaire de l'outil, jamais sur le module `time`, que tout le processus
    partage. Mutation : `ft.time.perf_counter` remplacée en place."""
    assert outil.ft.time is not time and outil.ft.time.perf_counter is time.process_time
    assert time.perf_counter.__name__ == "perf_counter" != time.process_time.__name__
    assert outil.fc._charger("fermeture_trajectoires").time is time  # exemplaire partagé des outils de T2


def test_verdict_a1(outil, pose):
    """Résidu à chaque cible ; sous chaque choc, au dernier tour, arrivée de la même voie sous S0 et ∣π^e − π*∣."""
    ft, couple = outil.ft, replace(outil.EM, conf=replace(outil.EM.conf, eps=2.5))
    def lire(essai=outil.EM, choc=(1.0, "theta_G"), mauvaise=None, nb=120, **ecarts):
        def traj(e, *lu):
            voie = {"y": {120: 5.0}} if e.conf.eps else {}  # la voie déplace l'arrivée de 5 %, sous EM comme sous S0
            return _posee(outil, nb, **voie | ecarts) if (e, lu) == (essai, choc) else _posee(outil, **voie)
        pose(ft, permanent=lambda e, levier, E: traj(e, E, levier))
        pose(marche=traj, centre_lisible=lambda e: True)
        residus = iter([1.1e-12 if pi == mauvaise else 9e-13 for pi in ft.CIBLES])
        pose(ft.modules().lin, residu_point_fixe=lambda carte: next(residus))
        return [c for c in outil.a1(essai) if c.tenu is not True]
    assert lire() == lire(couple) == [] and all(lire(mauvaise=pi) for pi in ft.CIBLES)
    for choc in ((1.0, "theta_G"), (-1.0, "theta_G"), (1,), (-1,)):
        assert {c.tenu for c in lire(choc=choc, nb=119)} == {MANQUE}
        for serie, seuil in (("y", 0.1), ("i_CB", 0.001), ("pi_e", 0.001)):  # i_CB : dénominateur plancher de 0,01
            for tour, x, tenu in ((120, 0.99, True), (120, 1.01, False), (120, -1.01, False), (119, 9, True)):
                assert (lire(choc=choc, **{serie: {tour: x * seuil}}) == []) is tenu, (choc, serie, tour, x)
    for signe, E in (("−", -1.0), ("+", 1.0)):  # S0 : forme fermée du même effort
        pose(ft, rejointe=lambda e, lu, E=E: SimpleNamespace(distances={"y": 1.01e-3 if lu == E else 0.0}))
        assert [c.grandeur for c in lire(outil.S0)] == [f"dépense, E = {signe}1, distance à la forme fermée"]


@pytest.mark.parametrize("nom", ["E", "EM", "EM_R"])
def test_identites_comptables(outil, nom):
    """120 pas réels sous une marche de cible puis sous une dépense, sans arrêt, identités tenues."""
    essai, ft = getattr(outil, nom), outil.ft
    for traj in (*(outil.marche(essai, s) for s in (-1, 1)), *(ft.permanent(essai, "theta_G", s) for s in (-1.0, 1.0))):
        assert (traj.executes, traj.arret) == (120, None) and 0 < traj.residu <= 1e-12


def test_verdict_a2_et_centre_sans_demi_vie(outil, pose):
    """A2 à chaque cible, 29 branches puis 31, témoin au centre seul. P701 : 720 pas, arrivée de A1 et A7 non mesurables, le reste
    jugé ; sous S0, ou sans refus de la linéarisation pour cause, un contrôle non tenu reste un arrêt."""
    ft, EM, S0, bande = outil.ft, outil.EM, outil.S0, 0.9999995
    def lu(r):
        return ft.LectureRefusee("|posé|", ()) if r is None else SimpleNamespace(rayon=r, lectures={
            "h": SimpleNamespace(demi_vie=200.0 if r < 1 else None, periode=None, rayon=r)})
    pose(ft, branches_de_la_grille=lambda: ((("centre", ()), ("g", ("g",))), (("zeta", ("z",)),)))
    for cible, (centre, g, zeta, attendu) in product(ft.CIBLES, (
            (0.99, 0.999998, 0.99, TENU), (0.99, bande, 0.99, MANQUE), (0.99, 0.99, None, MUET), (0.99, 1.01, None, MANQUE),
            (bande, 0.99, 0.99, MANQUE), (None, 0.99, 0.99, MUET), (None, None, None, MUET), (None, 0.99, 1.01, MANQUE))):
        rayons = {(): centre, ("g",): g, ("z",): zeta}
        pose(ft, lire=lambda essai, pi, f=(): lu(rayons[f] if pi == cible else 0.99))
        lus, seul = [c.tenu for c in outil.a2(EM)], MUET if centre is None else centre == 0.99
        assert (ft._tenu(lus), outil.tenu(outil.TEMOIN, "A2")) == (attendu, seul), (cible, centre, g, zeta)
    assert lus == [TENU] * 6 + [MUET, MUET, MANQUE]
    pose(ft, lire=lambda essai, pi, f=(): lu(None if f else 0.99))  # motif d'un refus, sans séparateur de colonne
    assert [c.grandeur.split("refusées")[-1] for c in outil.a2(EM)[:3]] == ["centre, demi-vie 200 tours, période —"] + [" (∣posé∣)"] * 2
    def leve(essai, pi, facteurs):
        raise ft.ControleNonTenu("posé") from (None if facteurs == ("autre",) else ft.modules().lin.LinearisationRefusee("motif"))
    pose(marche=lambda *_: _posee(outil), _lire=leve)
    for rayon, (residu, attendu) in product((1.01, bande, None), ((0.0, MUET), (1.1e-12, MANQUE))):
        pose(ft, lire=lambda e, pi, f=(): lu(0.99 if e == S0 else rayon), permanent=lambda *_: _posee(outil))
        pose(ft.modules().lin, residu_point_fixe=lambda carte: residu)
        assert [*map(outil.horizon_reel, (EM, S0))] == [720, 4000] and math.isnan(outil.distance_a_S0(S0, EM, "cible +1 point"))
        assert [outil.tenu(EM, x) for x in ("A1", "A7", "A3", "A3 bis")] == [attendu, MUET, TENU, MANQUE]
    assert all(isinstance(outil.lire.__wrapped__(EM, 0.02, f), ft.LectureRefusee) for f in ((), ("g",)))
    for arguments in ((S0, 0.02), (S0, 0.02, ("g",)), (EM, 0.02, ("autre",))):
        with pytest.raises(ft.ControleNonTenu, match="posé"):
            outil.lire.__wrapped__(*arguments)


def test_verdicts_a6_a7_a9(outil, pose):
    ft, fc, EM, socle = outil.ft, outil.fc, outil.EM, outil.ft.branche(0.02).ordonnanceur.variables_des_blocs
    for P1, P2, arret, nb, attendu in ((True, True, False, 120, TENU), (False, True, False, 120, MANQUE),
                                       (True, False, False, 120, MANQUE), (1, 1, True, 120, MANQUE), (1, 1, False, 119, MANQUE)):
        pose(ft, controle=lambda essai: _posee(outil, nb), critere_15=lambda essai, tenue: None if arret else SimpleNamespace(
            glissement=-1.0, cumul_y=-1.0, P1=P1 or not tenue, P2=P2 or tenue, premiers={"y": 2}))
        assert outil.tenu(EM, "A6") is attendu, (P1, P2, arret, nb)
    assert outil.cout_ms(EM) is None and ft.time.perf_counter.__name__ == "process_time"  # arrêt avant 240 pas ; horloge d'A9
    for ball, r2, r3, regle, arret, attendu in (
            (2.92, "tenu", True, "", None, TENU), (2.8, "tenu", False, "", None, MUET), (2.8, "", True, "", None, MUET),
            (2.9201, "tenu", True, "non", None, MANQUE), (2.9201, "tenu", True, "concluant", None, TENU),
            (math.nan, "tenu", False, "", ValueError(), MANQUE)):
        m = SimpleNamespace(H=720, ball=SimpleNamespace(valeur=ball), arrets={"choquée": arret, "contrôle": None})
        pose(fc, courbe=lambda conf: (), lecture_de_la_regle=lambda rs, courbe: ("2,5", regle),
             desinflation=lambda conf: (m, [("R3", r3)], r2) if conf == EM.conf else None)
        assert outil.tenu(EM, "A7") is attendu, (ball, r2, r3, regle)
    for nb, cout, ligne, etats, attendu in (
            (720, 4.33, "1", (), TENU), (719, 4.33, "1", (), MANQUE), (720, 4.34, "1", (), MANQUE),
            (720, 4.33, "intruse", (), MANQUE), (720, 4.33, "1", ("intrus",), MANQUE)):
        pose(CHOCS={"x": lambda essai: replace(_posee(outil, nb), lignes=frozenset({ligne}))})
        pose(ft, controle=lambda essai: _posee(outil, 720), cout_ms=lambda essai: cout,
             assembler=lambda *_: SimpleNamespace(variables_des_blocs=socle + etats))
        assert outil.tenu(EM, "A9") is attendu


def test_verdict_a5(outil, pose):
    """Valeur de S0, posée à ±1 + 0,2 et à sa moitié, au même tour et au même signe, + 0,1 point ; autres tours non lus."""
    for (signe, tour, seuil), (sens, marge, nb, attendu) in product(
            ((1, 60, 1.3), (1, 120, 0.7), (-1, 60, 0.9), (-1, 120, 0.5)),
            ((1, -1e-4, 120, TENU), (1, 1e-4, 120, MANQUE), (-1, 1e-4, 120, MANQUE), (1, -1e-4, 119, MANQUE))):
        ici = {60: 0, 120: 0, 59: 9, 119: 9, tour: sens * (seuil + marge)}
        pose(outil.ft, permanent=lambda essai, levier, E: _posee(outil, 120 if essai is outil.S0 else nb, glissement=(
            ici if (essai, E) == (outil.EM, signe) else {60: E + .2, 120: E / 2 + .1})))
        assert outil.tenu(outil.EM, "A5") is attendu, (signe, tour, sens, marge, nb)


def test_verdict_16_et_sous_l_affichage(outil, pose):
    """Critère 16 à la lettre, puis la mention de P697, lue avec son signe ; un gain perdu au tour 60 : non classé."""
    assert [outil.cout_visible(x) for x in ([0.2, -0.2, 0.2], [0.2, 0.2, 0, 0.2], [0.1999, 0.5, 0.5])] == [True, False, False]
    gratuit, arbitrage, perte = "stimulant gratuit", "arbitrage avec coût visible", "non rentable"
    hors, sous = "non classé par la lettre (G_60 < 0, sans coût visible)", gratuit + ", « sous l'affichage »"
    gain, visible = {"y": {24: 2.0}}, [{"glissement": dict.fromkeys(range(t, t + 3), -0.21)} for t in (22, 23, 118)]
    for une, rep, nb, attendu in (  # G_24 = 0,083 %
            (gain, {"y": {120: 11.9}, "C_vol": {120: 11.9}}, 120, sous), ({"y": {24: 2.5}}, gain, 120, gratuit),
            (gain, {"y": {120: -99}, "C_vol": {120: -99}}, 120, sous), (gain, {"y": {120: 12.1}}, 120, gratuit),
            (gain, {"C_vol": {120: 12.1}}, 120, gratuit), (gain, {"C_vol": {120: 99}, **visible[2]}, 120, sous),
            ({"y": {25: 2}}, {}, 120, perte), ({"y": {24: 4, 60: -4}}, {}, 120, gratuit), (gain | visible[0], {}, 120, arbitrage),
            (gain | visible[1], {}, 120, sous), ({"y": {24: -2}}, {"y": {120: 9}}, 120, sous), (gain, gain, 119, "non mesurable"),
            ({"y": {24: 2, 60: -3}}, {}, 120, hors), ({"y": {24: -2}}, {"y": {120: 9}, **visible[2]}, 120, perte)):
        pose(aller_retour=lambda essai, s, k, repete: _posee(outil, nb, **(rep if repete else une)))
        assert {ligne[-1] for ligne in outil.a4(outil.EM)} == {attendu}, (une, rep)


def test_publications_apres_un_arret(outil, pose):
    """« — » à la place de toute valeur perdue après le tour 1 ; sous S0, qui ne s'arrête pas, aucune."""
    pose(marche=lambda essai, s: _posee(outil, 120 if essai == outil.S0 else 1), desancrage=lambda essai, pi: (1, "arrêt"))
    for texte, perdues in ((outil._publies(), {23, 6}), (outil._a10(), {2})):
        lignes = [x for x in texte.splitlines() if " | −1 | " in x or " | +1 | " in x]
        assert [{x.count("—") for x in lignes if ("| S0" in x) is S0} for S0 in (True, False)] == [{0}, perdues]
    lues = {(nom, texte[:4]): lu for nom, texte, *lu in outil.predictions()}
    assert lues["EM", "I^vo"] == lues["E", "pous"] == ["—", "—"] and lues["E", "boss"][1] == "—" != lues["EM", "i_CB"][1]
    outil.exiger_injection(outil.EM, _posee(outil, 0), "i_CB", 0.01, "arrêt au premier pas")  # rien à contrôler
    with pytest.raises(outil.ft.ControleNonTenu, match="non injecté"):
        outil.exiger_injection(outil.EM, _posee(outil, 1), "i_CB", 0.01, "choc absent")


def test_tri_et_portee(outil, pose):
    """§ 2.7, point 5 compris ; plan du § 3.0.4 ; un couple n'est jamais pris pour sa seule lecture."""
    (S0, E, EM, EM_R, TEMOIN), courtes = outil.ESSAIS, ("A2", "A3", "A3 bis")
    toutes, couples = ("A1", *courtes, "A5", "A6", "A7", "A9"), [replace(e, conf=replace(e.conf, eps=2.5)) for e in (S0, EM)]
    assert tuple(outil.EXIGENCES) == toutes and [outil.lus(e) for e in (S0, E, EM, EM_R, TEMOIN, *couples)] == [
        toutes, courtes, toutes, toutes, (*courtes, "A5"), (*courtes, "A5", "A6"), toutes]
    assert [e.nom for e in couples] == ["S0 × Taux", "EM × Taux"] and outil.fc.configuration(couples[1].conf) == couples[1].conf
    rendus = dict.fromkeys(toutes, TENU) | {"A1": MANQUE, "A2": MUET, "A9": MANQUE}
    pose(constats=lambda _, nom: [outil.Constat("", "", None, "", "", s, x) for s, x in (("≤ 1", rendus[nom]), ("", None))])
    assert (outil.manques(EM), outil.manques(E)) == ((2, 1), (0, 1))
    assert "après l'étape b" in outil._rendu(S0, "A3") and outil._rendu(EM, "A3") == "tenu"
    for em, em_r, premiere in (((1, 0), (0, 9), EM_R), ((0, 1), (0, 0), EM_R), ((1, 1), (1, 1), EM), ((0, 1), (1, 0), EM)):
        pose(manques=lambda essai: em if essai == EM else em_r)
        assert outil.classer((EM, EM_R))[0] == premiere, (em, em_r)

"""Tests de l'outil `outils/poids_du_taux.py` et des voies V3 et V5 d'`outils/blocs_des_options.py` (#337), en propriétés : nulle
valeur mesurée d'un couple n'est figée. Trajectoires réelles bornées à 120 tours ; verdicts sur des trajectoires posées."""

import importlib.util
import math
import sys
from dataclasses import replace
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nations.assemblage import socle as assemblage

CHEMIN = Path(__file__).resolve().parents[2] / "outils" / "poids_du_taux.py"
PI_E, CIBLE, MANQUE, TENU, MUET = 0.05, 0.01, False, True, None


@pytest.fixture(scope="module")
def outil():
    spec = importlib.util.spec_from_file_location("poids_du_taux", CHEMIN)
    sys.modules[spec.name] = module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ft.horizon = lambda essai: 120  # `ft`, exemplaire neuf propre à ce module
    return module


@pytest.fixture
def pose(outil, monkeypatch):
    """Contrôle plat ; `pose(nom=f)` remplace des fonctions de l'outil, `pose(module, nom=f)` celles d'un module réutilisé."""
    def poser(module=outil, **fonctions):
        for nom, f in fonctions.items():
            monkeypatch.setattr(module, nom, f)
    poser(outil.ft, controle=lambda essai, plat=_posee(outil): plat)
    return poser


def _variante(essai, **champs):
    return replace(essai, conf=replace(essai.conf, **champs))


def _pas(outil, essai, etat, facteurs=()):
    """(variables du pas, montants par terme, état de clôture) d'un pas du moteur, sous une branche de la grille."""
    vu, ft = SimpleNamespace(termes={}), outil.ft

    def relever(e):
        if type(e) is ft.FinDePas:
            vu.v, vu.etat = dict(e.variables_du_pas), e.etat
        else:
            vu.termes.update({(ligne, nom): x for ligne, termes in e.montants for nom, x in termes})
    ft.ordo.executer_pas(etat, assemblage.entrees_du_tour(), ft.assembler(
        essai, 0.02, ft.branche(0.02, facteurs).ordonnanceur.parametres), SimpleNamespace(relever=relever))
    return vu.v, vu.termes, vu.etat


def _etat_ecarte(outil):
    """État résolu à 2 %, dont π^e, π* et les taux servis sont déplacés (x et ϱ_L − ϱ̄_L non nuls), et des titres aux ménages."""
    s, titres = outil.ft.branche(0.02).etat, 7.8
    return replace(s, pi_e=PI_E, pi_etoile=CIBLE, i_D=s.i_D + 0.013, i_L=s.i_L + 0.021, D_H=s.D_H - titres,
                   B_H=s.B_H + titres, B_Bk=s.B_Bk - titres)


@pytest.mark.parametrize(("lecture", "lue"), [("S0", CIBLE), ("EM-R", PI_E)])
def test_equations_des_voies_a_la_main(outil, lecture, lue):
    """V3 (H4) et V5 (S3) récrites sur les seuls nombres de l'état ; `lue` : inflation que lisent les ménages et les entreprises.
    ϱ̄_D est celle de l'état initial, à 2 %, quelle que soit la cible du pas ; V* garde ν_H constant."""
    s, s0, p, n = _etat_ecarte(outil), outil.ft.branche(0.02).etat, outil.ft.branche(0.02).ordonnanceur.parametres, 12
    men, g = p.menages, (1 + p.production.g_pr.valeur) ** (1 / n) * (1 + p.travail.g_N.valeur) ** (1 / n)
    Gamma, W = g * (1 + lue) ** (1 / n), max(0, s.D_H) + s.B_H
    YD = Gamma * s.YD_m1
    vise = men.nu_H * n * (YD - ((1 + lue) ** (1 / n) - 1) * W)
    x = (1 + s.i_D) / (1 + lue) - (1 + s0.i_D) / 1.02
    ecart = (1 + s.i_L) / (1 + lue) - 1 - s.varrho_bar_L
    assert min(abs(x), abs(ecart), s.B_H) > 1e-3
    for eps, eta_r in product((None, 1.25, 2.5, 5.0), (None, 3.5, 7.0, 14.0)):
        essai = outil.ft.Essai(outil.Configuration(lecture=lecture, eps=eps, detenue=eps is not None, eta_r=eta_r))
        v, _, _ = _pas(outil, essai, s)
        C = YD - (Gamma - 1) * W - men.lambda_H.valeur / n * (vise - math.exp(-(eps or 0) * x) * W)
        for quoi, attendu in {"V_etoile_H": vise, "C_regle": C, "C_plan": min(max(0, s.D_H), max(0, C)), "varrho_L": ecart
                              + s.varrho_bar_L, "I_vol_plan": s.ti * g * s.y_m1 * math.exp(-(eta_r or 2.0) * ecart),
                              "tu_etoile": p.investissement.tu_bar * math.exp(p.investissement.zeta * ecart)}.items():
            assert v[quoi] == pytest.approx(attendu, rel=1e-11), (eps, eta_r, quoi)
    assert outil.S0_V3.conf.eps == 2.5 and outil.EMR_V5.conf.eta_r == 7.0  # centres du § 3.0.3


@pytest.mark.parametrize("lecture", ["S0", "EM", "EM-R"])
def test_voies_neutralisees_au_bit(outil, lecture):
    """ε = 0, ou η_r de la table : le pas entier de la lecture seule, au bit ; un coefficient de la grille le change."""
    s, seule = _etat_ecarte(outil), outil.ft.Essai(outil.Configuration(lecture=lecture))
    temoin = _pas(outil, seule, s)
    for champs, neutre in (({"eps": 0.0, "detenue": True}, True), ({"eta_r": 2.0}, True), ({"eta_r": 2.0, "eps": 0.0,
                           "detenue": True}, True), ({"eps": 1.25, "detenue": True}, False), ({"eta_r": 3.5}, False)):
        assert (_pas(outil, _variante(seule, **champs), s) == temoin) is neutre, champs


def test_branches_de_eta_r(outil):
    """Les branches η_r × 0,5 et × 2 multiplient la valeur relevée ; extrémités de chaque grille, une à la fois."""
    s = _etat_ecarte(outil)
    base = {f: math.log(_pas(outil, outil.S0_V5, s, (("eta_r", f),))[0]["I_vol_plan"]) for f in (0.5, 1.0, 2.0)}
    ecart = (1 + s.i_L) / (1 + CIBLE) - 1 - s.varrho_bar_L
    assert [base[0.5] - base[1.0], base[1.0] - base[2.0]] == pytest.approx([3.5 * ecart, 7 * ecart], rel=1e-9)
    assert [[(e.conf.eps, e.conf.eta_r) for _, e in outil.extremites(x)] for x in (outil.S0, outil.EMR_V3, outil.S0_V5)] == [
        [], [(1.25, None), (5.0, None)], [(None, 3.5), (None, 14.0)]]


def test_arrivee_rejouee_par_le_moteur(outil):
    """L'arrivée en forme fermée est un point fixe du moteur sous une vitesse doublée ; la forme 2 la perd à λ_H × 2. Le
    coefficient de richesse est la pente de C^règle, lue sur le moteur."""
    fb, E, double = outil.fb, 2.0, (("lambda_H", 2.0),)
    for essai in (outil.S0, *outil.VOIES, outil.FORME_2):
        s = fb.a_l_effort(essai.conf, 0.02, "theta_G", E).solution
        attendu = math.inf if essai == outil.FORME_2 else pytest.approx(0, abs=1e-12)
        assert outil.residu_a_l_arrivee(essai, 0.02, "theta_G", E, s, double) == attendu, essai.nom
        assert outil.residu_a_l_arrivee(essai, 0.02, "theta_G", 1.0, s) > 1e-6  # un autre effort n'a pas cette arrivée
        etat, h = outil.etat_d_arrivee(essai, 0.02, s), 1e-3
        for f in (0.5, 1.0):
            haut, bas = (_pas(outil, essai, replace(etat, D_H=etat.D_H * (1 + k * h)), (("lambda_H", f),))[0]["C_regle"]
                         for k in (1, -1))
            pente = (haut - bas) / (2 * h * etat.D_H)
            assert outil.coefficient_de_richesse(essai, s, f) == pytest.approx(pente, rel=1e-6), (essai.nom, f)


def _posee(outil, nb=120, **ecarts):
    """Trajectoire plate de `nb` tours, sauf `ecarts` : série → {tour : écart}, en % pour un volume, en points sinon."""
    ft, noms = outil.ft, (*outil.ft.VOLUMES, "i_CB", "glissement", "mensuelle")
    series = {nom: np.full(nb, 1.0 if nom in ft.VOLUMES else 0.02) for nom in noms} if nb else {}
    for nom, tour, x in ((nom, tour, x) for nom, par_tour in ecarts.items() for tour, x in par_tour.items() if tour <= nb):
        series[nom][tour - 1] += x / 100
    return ft.Trajectoire(nb, None if nb >= 120 else RuntimeError("arrêt posé"), series, frozenset({"1"}), 0.0)


def test_verdict_b1(outil, pose):
    """Arrivée identique à 1e−6, aucune perdue, pente positive ; 25 branches : centre, huit vitesses et quatre gains."""
    vues = set()
    for residu, pente, attendu in ((9e-7, 1e-9, TENU), (1.1e-6, 1e-9, MANQUE), (math.inf, 1.0, MANQUE), (0.0, 0.0, MANQUE)):
        def rejoue(essai, pi, levier, E, s, facteurs, residu=residu):
            vues.add((pi, levier, E, facteurs))
            return residu if (pi, levier, E, facteurs) == (0.02, "tau_H", -3.0, (("lambda_e", 0.5),)) else 0.0
        pose(residu_a_l_arrivee=rejoue, coefficient_de_richesse=lambda essai, s, f, pente=pente: pente if f == 0.5 else 1.0)
        pose(outil.fb, a_l_effort=lambda conf, pi, levier, E: SimpleNamespace(motifs=("x",) if E == 3.0 else (), solution=pi))
        assert outil.ft._tenu(c.tenu for c in outil.b1(outil.S0_V3)) is attendu, (residu, pente)
    assert len({x[3] for x in vues}) == 25 and {x[0] for x in vues} == set(outil.ft.CIBLES)
    assert {x[2] for x in vues if x[1] == "theta_G"} == {k / 4 for k in range(-12, 12)}  # E = +3, refusé au centre : non lu


def test_verdict_b2(outil, pose):
    """A2, puis extrémités et gain statique à chaque cible ; un refus aux extrémités : non mesurable."""
    ft = outil.ft
    for eps, cible, (rayon, gain, attendu) in product((2.5, 1.25, 5.0), ft.CIBLES, (
            (0.99, -1e-9, TENU), (0.9999995, -1.0, MANQUE), (None, -1.0, MUET), (0.99, 0.0, MANQUE))):
        def lu(essai, pi, eps=eps, cible=cible, rayon=rayon):
            r = rayon if (essai.conf.eps, pi) == (eps, cible) else 0.5
            return ft.LectureRefusee("posé", ()) if r is None else SimpleNamespace(rayon=r)
        pose(ft, lire=lu, gain_statique=lambda conf, pi: gain if (conf.eps, pi) == (eps, cible) else -1.0)
        pose(outil.li, a2=lambda essai: [])
        assert ft._tenu(c.tenu for c in outil.b2(outil.S0_V3)) is (TENU if eps == 2.5 and gain == -1.0 else attendu)
    pose(outil.li, a2=lambda essai: [outil.Constat("", "", 1.1, "", "", "< 1", False)])
    assert outil.b2(outil.S0_V3)[0].tenu is MANQUE


def test_borne_de_saisie_et_b3(outil, pose):
    """§ 2.5 : i_CB ≥ 0, zéro compris, dans les deux durées ; un arrêt ne tient pas ; exigence (a) : aucun refus."""
    bas = {(h, d): 1.0 for h in outil.HAUSSES for d in (12, 60)}
    for change, attendu in (({}, 5), ({(5, 12): 0.0}, 5), ({(5, 12): -1e-9}, 4), ({(5, 60): -1e-9}, 4), ({(5, 60): None}, 4),
                            ({(4, 12): -1.0, (5, 60): -1.0}, 3), (dict.fromkeys(bas, -1.0), None)):
        assert outil.borne_de_saisie(bas | change) == attendu, change
    for profil, tour, attendu, borne in ((((0, 4), (60, 0)), 120, TENU, 5), (((0, -3), (12, 0)), 119, MANQUE, 5),
                                         (((0, 5), (12, 0)), 119, MANQUE, 4), (((0, 1), (60, 0)), 119, MANQUE, 5)):
        pose(taux_decide=lambda essai, p: _posee(outil, tour if p == profil else 120, i_CB={7: -1.5}))
        *lignes, derniere = outil.b3(outil.S0_V3)
        assert (outil.ft._tenu(c.tenu for c in lignes), derniere.valeur, len(lignes)) == (attendu, borne, 12), profil
        assert "tour 7" in lignes[2].grandeur and lignes[2].valeur == pytest.approx(0.5)
    pose(taux_decide=lambda essai, p: _posee(outil, i_CB={119: -2.1 if p == ((0, 3), (60, 0)) else 0}))
    assert outil.b3(outil.S0_V3)[-1].valeur == 5  # la plus grande hausse qui tient, au texte du § 2.5


def test_taux_decide(outil, monkeypatch):
    """Taux posé à l'écart voulu dès le tour 1, retiré au tour dit ; un choc non injecté arrête l'outil."""
    ft, essai = outil.ft, outil.S0_V3
    for sens in (1, -1):
        choc, brusque = (outil.retrait(essai, sens, nom) for nom in (outil.PAR_QUARTS, outil.EN_UNE_FOIS))
        assert ft.ecart(essai, choc, "i_CB", 1) == pytest.approx(sens) and choc.executes == 120
        assert np.array_equal(brusque.series["i_CB"], ft.hausse_de_taux(essai, False).series["i_CB"]) is (sens == 1)
        sauts = np.diff(choc.series["r_hat"][:36] - brusque.series["r_hat"][:36]) * 102 * sens
        assert [t + 2 for t, x in enumerate(sauts) if abs(x) > 0.2] == [13, 19, 25, 31]  # r̂* : un quart de point par palier
    monkeypatch.setattr(ft, "derouler", lambda segments, etat, nb: _posee(outil))
    with pytest.raises(ft.ControleNonTenu, match="non injecté"):
        outil.taux_decide.__wrapped__(essai, ((0, 1),))


def test_verdicts_b4_et_b5(outil, pose):
    ft, essai = outil.ft, outil.S0_V3
    for nb, x, tour, attendu, visible in ((120, -1e-6, 12, TENU, False), (120, 0.0, 12, MANQUE, False), (120, 1e-6, 1, MANQUE, False),
                                          (120, -1.21, 12, TENU, True), (120, -9, 13, MANQUE, False), (11, -9, 1, MANQUE, False)):
        pose(ft, hausse_de_taux=lambda e, tenue: _posee(outil, nb, C_vol={tour: x}))
        lu = outil.b4(essai)
        assert (ft._tenu(c.tenu for c in lu if c.seuil), "visible" in lu[0].grandeur) == (attendu, visible), (nb, x, tour)
    for R, a6, nb, attendu in ((0.5, TENU, 120, TENU), (2.0, TENU, 120, TENU), (0.4999, TENU, 120, MANQUE), (2.0001, TENU, 120, MANQUE),
                               (1.0, MANQUE, 120, MUET), (1.0, MANQUE, 35, MANQUE), (1.0, MANQUE, 36, MUET)):
        pose(ft, hausse_de_taux=lambda e, tenue: _posee(outil, nb), permanent=lambda *_: _posee(outil), critere_15=lambda *_: None,
             poids_du_taux=lambda e: {"glissement": (-0.4, 1.0, R)} if nb == 120 else None)
        pose(outil.li, tenu=lambda e, critere: a6)
        lu = outil.b5(essai)
        assert (lu[0].tenu, lu[2].valeur) == (attendu, pytest.approx(0.25) if nb == 120 else None), (R, a6, nb)


@pytest.mark.parametrize("sens", [1, -1])
def test_verdict_b7(outil, pose, sens):
    """§ 2.3 : pic des tours 1 à 36, du signe attendu ; rebond de signe opposé, du tour du pic au tour 120 ; les deux retraits."""
    une, quarts = outil.EN_UNE_FOIS, outil.PAR_QUARTS
    for pic, rebond, attendu_une, attendu_quarts in (
            ({5: 1.0}, {20: 0.9999}, TENU, MANQUE), ({5: 1.0}, {120: 1.0001}, MANQUE, MANQUE), ({36: 1.0}, {37: 0.4999}, TENU, TENU),
            ({36: 1.0}, {37: 0.5001}, TENU, MANQUE), ({5: 1.0}, {4: 9.0}, TENU, TENU), ({5: 0.2, 37: 9.0}, {40: 0.3}, MANQUE, MANQUE),
            ({5: 0.0999}, {9: 5.0}, MUET, MUET), ({5: 0.1001}, {9: 0.0999}, TENU, TENU), ({}, {9: 5.0}, MUET, MUET),
            ({5: 0.1001}, {9: 0.1002}, MANQUE, MANQUE), (None, {}, MANQUE, MANQUE)):
        ecarts = {} if pic is None else {t: -sens * x for t, x in pic.items()} | {t: sens * x for t, x in rebond.items()}
        for nom, attendu in ((une, attendu_une), (quarts, attendu_quarts)):
            pose(retrait=lambda e, s, n: _posee(outil, 119 if pic is None else 120, glissement=ecarts) if (s, n) == (sens, nom)
                 else _posee(outil, glissement={3: -s}))
            assert outil.ft._tenu(c.tenu for c in outil.b7(outil.S0_V3)) is attendu, (pic, rebond, nom)
    assert outil.pic_et_rebond([-sens * x for x in (0, 2, 2, -1, 0, -1.5)] + [0] * 30, sens) == (2, 2, 1.5, 6, 0.75)
    assert [outil.verdict_b7(outil.Retrait(2, 1, 2 * x, 2, x), n) for x, n in ((1, une), (0.5, quarts))] == [MANQUE, TENU]


def test_b13(outil, pose):
    """Mentions du critère 7 de T2 ; inflation : moyenne des tours 13 à 120, écart à la cible, non au contrôle."""
    for y, g, attendu in ((0.21, 0.0, "gratuit"), (0.19, 0.0, "aucun effet au-dessus des seuils"), (0.21, 0.21, "arbitrage"),
                          (-0.21, 0.0, "perdant")):
        pose(taux_decide=lambda e, p: _posee(outil, y=dict.fromkeys(range(1, 121), y), glissement={
            **dict.fromkeys(range(1, 13), 9), **dict.fromkeys(range(13, 121), g)}))
        assert {x[-1] for x in outil.b13(outil.S0)} == {attendu}
    pose(taux_decide=lambda e, p: _posee(outil, 119))
    assert {x[-1] for x in outil.b13(outil.S0)} == {"non mesurable"}


def test_tri_et_portee(outil, pose):
    """§ 2.7 : une exigence commune aux deux listes compte une fois, puis non mesurables, puis décisions rouvertes ; B5 compte par
    son verdict, jamais par R. Plan du § 3.0.4. Mémoire de `mesurer`, avec ou sans « fork » : la séquentielle."""
    li, (S0, V5, V3, R5, R3), toutes, rendus = outil.li, outil.COUPLES, tuple(outil.EXIGENCES), {}
    assert [e.nom for e in outil.COUPLES] == ["S0", "S0 × V5", "S0 × V3", "EM-R × V5", "EM-R × V3"]
    assert "".join(toutes).count("B") == 8 and [x for x in toutes if "," in x] == ["A2, B2", "A7, B6", "A9, B11"]
    assert outil.lus(S0) == outil.lus(R3) == toutes and outil.lus(V3) == outil.lus(V5) == toutes[1:]
    assert outil.lus(_variante(V3, forme="Dette-2", phi_b=0.05)) == ("A2, B2", "A5", "A6", "B5")
    pose(MEMOIRE={}, EXIGENCES={c: lambda e, c=c: [outil.Constat(e.nom, c, None, "", "", s, x) for s, x in (
        ("≤ 1", rendus.get((e, c), TENU)), ("", None))] for c in toutes})
    for cas, ordre in ((dict.fromkeys(((S0, "A3"), (S0, "B4"), (V5, "B5"), (R5, "A2, B2")), MANQUE), [V3, R3, V5, R5, S0]),
                       ({(V3, "B1"): MUET, (S0, "A3"): MANQUE}, [V5, R5, R3, V3, S0]), ({}, [S0, V5, V3, R5, R3])):
        rendus.clear(), rendus.update(cas), outil.MEMOIRE.clear()
        assert li.classer(outil.COUPLES) == ordre, cas
    sequentielle = dict(outil.MEMOIRE)
    for absent in ({}, {"get_all_start_methods": lambda: ["spawn"], "get_context": None}):  # Windows, simulé
        pose(**absent), outil.MEMOIRE.clear(), outil.mesurer(outil.COUPLES)
        assert outil.MEMOIRE == sequentielle and list(outil.MEMOIRE) == [(e, c) for e in outil.COUPLES for c in outil.lus(e)]


def test_valeurs_de_la_fiche(outil):
    """Statu quo et forme 2 remesurés : tout [S] retrouvé ; la forme 2 est, au bit, celle de l'outil de T2, et ses valeurs [S28]
    sont retrouvées à une unité près du dernier chiffre écrit."""
    ft, F = outil.ft, outil.FORME_2
    lignes = outil.valeurs_de_la_fiche()
    assert len(lignes) == 14 and all(x[-1] == "oui" for x in lignes if x[0] == "S0")
    nombres = [[float(x.replace("−", "-").replace(",", ".")) for x in ligne[2:4]] for ligne in lignes if ligne[0] == F.nom]
    assert len(nombres) == 6 and all(abs(a - b) <= 0.0151 for a, b in nombres)
    (neuf := ft.copie_neuve(ft, "de_T2")).horizon = lambda essai: 120  # exemplaire sans aucune substitution
    taux = next(e for e in neuf.ESSAIS if e.nom == "Taux")
    brusque = outil.retrait(F, 1, outil.EN_UNE_FOIS).series
    assert all(np.array_equal(serie, brusque[nom]) for nom, serie in neuf.hausse_de_taux(taux, False).series.items())


def test_etape_d(outil, pose):
    """La finaliste du tri reçoit Dette-2 à φ_b central ; statu quo premier : étape sans objet."""
    vus, li, nul = [], outil.li, lambda *_: ""
    pose(li, controler=nul, _critere=nul, _publies=nul, _a10=nul), pose(mesurer=vus.append, _tableau_croise=nul, _retraits=nul)
    pose(b13=lambda e: [], valeurs_de_la_fiche=list, predictions=list, _etape_d=lambda e, dette: [f"{e.nom} ; {dette.conf.phi_b}"])
    for premiere, texte in ((outil.S0_V3, "S0 × V3 ; 0.05"), (outil.S0, "sans objet")):
        pose(li, classer=lambda essais, x=premiere: [x])
        assert texte in outil.rendre()
    assert [[e.nom for e in x][-1] for x in vus] == ["S0 × forme 2", "S0 × V3 × Dette-2", "S0 × forme 2"]

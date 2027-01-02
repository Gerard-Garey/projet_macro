"""Tests de l'outil `outils/poids_du_taux.py`, de V3 portée par le bloc réel (#340) et de V5 d'`outils/blocs_des_options.py`
(#337), en propriétés : nulle valeur mesurée d'un couple n'est figée. Trajectoires réelles bornées à 120 tours, 720 à l'étape d ;
verdicts sur des trajectoires posées ; étape d et tableaux publiés sur des trajectoires réelles, refaites à la main."""

import importlib.util
import math
import re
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
    """État résolu à 2 %, dont π^e, π* et les taux servis sont déplacés (x et ϱ_L − ϱ̄_L non nuls), et des titres nouveaux aux
    ménages, payés sur leurs dépôts : l'État en garde le produit, que la banque refinance. Les bilans se bouclent, aucun encours
    n'est négatif (#148) et les dépôts sont assez bas pour que le plafond de caisse de la consommation agisse."""
    s, titres = outil.ft.branche(0.02).etat, 7.8
    return replace(s, pi_e=PI_E, pi_etoile=CIBLE, i_D=s.i_D + 0.013, i_L=s.i_L + 0.021, D_H=s.D_H - titres,
                   B_H=s.B_H + titres, M_G=s.M_G + titres, L_CB=s.L_CB + titres)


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
        assert v["C_plan"] == s.D_H < C  # plafond de caisse actif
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
    """Taux posé à l'écart voulu dès le tour 1, retiré au tour dit, r̂* n'en portant rien ; un choc non injecté arrête l'outil.
    Mutations : palier omis ou décalé ; écart divisé par 1 + π*, comme sous l'ancienne voie."""
    ft, essai = outil.ft, outil.S0_V3
    for sens in (1, -1):
        choc, brusque = (outil.retrait(essai, sens, nom) for nom in (outil.PAR_QUARTS, outil.EN_UNE_FOIS))
        assert ft.ecart(essai, choc, "i_CB", 1) == pytest.approx(sens) and choc.executes == 120
        assert np.array_equal(brusque.series["i_CB"], ft.hausse_de_taux(essai, False).series["i_CB"]) is (sens == 1)
        paliers = [1.0] * 12 + [0.75] * 6 + [0.5] * 6 + [0.25] * 6 + [0.0] * 90  # un quart de point aux tours 13, 19, 25 et 31
        assert 100 * sens * (choc.series["i_CB"] - choc.series["i_regle"]) == pytest.approx(paliers, abs=1e-12)
        assert np.max(np.abs(np.diff(choc.series["r_hat"]))) < 1e-3  # aucun saut : 0,0098 sous l'ancienne voie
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


# --- Étape d et tableaux publiés, sur des trajectoires réelles ----------------------


def _a_la_main(outil, essai, nb=120, depense=1.0, hausses=(), cibles=()):
    """Séries d'une trajectoire refaite sans les fonctions de l'outil qui la lisent ni la déroulent. `depense` : multiple de
    θ_G ; `hausses` : (pas, points de taux ajoutés à la prescription dès ce pas), par le levier `ecart_taux`, contrôlées à chaque
    tour ; `cibles` : (pas, π* dès ce pas), posée dans l'état, sans levier de cible (dérogation P726). L'une ou l'autre, jamais les
    deux."""
    if hausses and cibles:
        raise ValueError("hausses de taux et cibles ensemble : jamais comparées à un levier, refusées")
    ft, b = outil.ft, outil.ft.branche(0.02)
    tables, etat, ecart, series = b.ordonnanceur.parametres, b.etat, 0.0, {}
    fp = tables.finances_publiques
    o = ft.assembler(essai, 0.02, replace(tables, finances_publiques=ft.varier(fp, theta_G=fp.theta_G * depense)))

    def relever(e):
        if type(e) is ft.FinDePas:
            v, P = dict(e.variables_du_pas), e.etat.registre_prix
            assert v["i_CB"] == v["i_regle"] + ecart, f"écart de taux non injecté au pas {e.t}"
            for nom, x in {"glissement": P[0] / P[12] - 1, "mensuelle": (P[0] / P[1]) ** 12 - 1, "i_CB": v["i_CB"], "p": v["p"],
                           "y": v["y"], "C_vol": v["C_vol"], "I_vol": v["I_vol"], "d_rho": v["varrho_L"] - e.etat.varrho_bar_L
                           }.items():
                series.setdefault(nom, []).append(x)
    for t in range(nb):
        if t in dict(hausses):
            ecart = dict(hausses)[t] / 100
        if t in dict(cibles):
            etat = replace(etat, pi_etoile=dict(cibles)[t])
        etat = ft.ordo.executer_pas(etat, assemblage.entrees_du_tour(ecart_taux=ecart), o, SimpleNamespace(relever=relever))
    return {nom: np.array(x) for nom, x in series.items()}


def test_a_la_main_refuse_hausses_et_cibles_ensemble(outil):
    """Aucun levier de cible n'est ouvert : les deux chocs ensemble n'ont pas de témoin par levier (P726). Mutation : garde
    retirée."""
    with pytest.raises(ValueError, match="hausses de taux et cibles ensemble"):
        _a_la_main(outil, outil.S0, 1, hausses=((0, 1),), cibles=((0, 0.03),))


def _ecarts(choc, temoin, nom):
    """% pour un volume ou le prix, points sinon."""
    return 100 * (choc[nom] / temoin[nom] - 1) if nom in ("p", "y", "C_vol", "I_vol") else 100 * (choc[nom] - temoin[nom])


def _lignes(texte, titre=""):
    """Lignes, en cellules, du tableau ou de la section dont le titre commence par `titre`, entête comprise."""
    section = next(x for x in texte.split("## ") if x.startswith(titre))
    return [[c.strip() for c in ligne.strip("| ").split(" | ")] for ligne in section.splitlines()
            if ligne.startswith("| ") and not ligne.startswith("| ---")]


def _nombre(cellule):
    return float(cellule.replace("−", "-").replace(",", "."))


def _egales(cellules, valeurs, decimales):
    return [_nombre(c) for c in cellules] == pytest.approx(list(valeurs), abs=0.5000001 * 10 ** -decimales)


@pytest.fixture
def deux_couples(outil, monkeypatch):
    """S0 et S0 × V3 seuls, exigences lues sur 120 tours seules, mémoire neuve."""
    courtes = {c: outil.EXIGENCES[c] for c in ("A3", "A3 bis", "A5", "A6", "B3", "B4", "B5", "B7")}
    couples = (outil.S0, outil.S0_V3)
    for module, champs in ((outil, {"COUPLES": couples, "EXIGENCES": courtes, "MEMOIRE": {}}),
                           (outil.li, {"ESSAIS": couples, "ENTIERES": couples})):
        for nom, x in champs.items():
            monkeypatch.setattr(module, nom, x)
    return couples


def test_etape_d_sur_le_moteur(outil, monkeypatch):
    """Les quatre tableaux de l'étape d, relus et refaits à la main : dépense de ±3 points sous Dette-2, aller-retour de la cible
    sans elle, désinflation sous Dette-2, banc de #247. Mutations : Dette-2 oubliée ou de trop ; tour décalé ; extrême
    signé au lieu de l'extrême absolu ; aller-retour répété lu sur l'aller simple."""
    essai, ft = outil.S0_V3, outil.ft
    dette = _variante(essai, forme="Dette-2", phi_b=0.05)
    monkeypatch.setattr(ft, "horizon", lambda e: 720 if e == dette else 120)
    texte = "\n\n".join(outil._etape_d(essai, dette))
    temoin = _a_la_main(outil, dette, 720)
    efforts = _lignes(texte, "Étape d : dépense")[1:]
    assert [_nombre(ligne[0]) for ligne in efforts] == [3, -3] and _nombre(efforts[0][2]) > 0 > _nombre(efforts[1][2])
    ligne, choc = efforts[1], _a_la_main(outil, dette, 720, depense=outil.fb.valeur_du_levier(0.02, "theta_G", -3.0))
    g = _ecarts(choc, temoin, "glissement")
    assert all((x[1], x[-1]) == ("720", "aucun") for x in efforts)
    assert _egales(ligne[2:6], [g[t - 1] for t in (60, 120, 360, 720)], 3)
    assert _egales(ligne[6:8], [100 * abs(choc["d_rho"]).max(), 100 * choc["i_CB"].min()], 2)
    plat = _a_la_main(outil, essai)
    lus = _lignes(texte, "Étape d : A4")[1:]
    assert [(ligne[0], _nombre(ligne[1]), int(ligne[2])) for ligne in lus] == [
        (essai.nom, s, k) for s in (-1, 1) for k in (1, 3, 12)]
    for ligne in lus:
        s, k = _nombre(ligne[1]), int(ligne[2])
        une = _a_la_main(outil, essai, cibles=((0, 0.02 + 0.01 * s), (k, 0.02)))
        rep = _a_la_main(outil, essai, cibles=[(t, 0.02 + 0.01 * s * (t // k % 2 == 0)) for t in range(0, 120, k)])
        pointe = max(_ecarts(une, plat, "glissement")[:24], key=abs)
        sommes = [100 * (x[nom][:h].sum() / plat[nom][:h].sum() - 1) for x, nom, h in (
            (une, "y", 24), (une, "y", 60), (rep, "y", 120), (rep, "C_vol", 120))]
        assert _egales([*ligne[3:5], *ligne[7:9], ligne[5]], [*sommes, pointe], 3), ligne
    assert [x[2:] for x in _lignes(texte, "Étape d : A8")[1:]] == [["120", "aucun arrêt"]] * 3
    ratio = texte.split("SR_Y^Ball = ")[1]
    assert "R2 tenu ; contrôles manqués : 0" in ratio
    sans = 2.857538  # S0 × V3 : moteur sans rappel de dette, λ_e = 2,5, courbe publiée avant #338
    assert 0.1 < _nombre(ratio.split(" ")[0]) - sans < 1.0  # Dette-2 renchérit la désinflation


def test_tableaux_publies_sur_le_moteur(outil, deux_couples):
    """Retraits, B13, marches de la cible et A10, refaits à la main pour S0 et S0 × V3. Mutations : colonnes ou tours décalés ;
    témoin d'un autre couple ; V3 mesurée sur la table du statu quo."""
    plats = {e.nom: _a_la_main(outil, e) for e in deux_couples}
    essais = {e.nom: e for e in deux_couples}
    retraits = _lignes(outil._retraits(), "B7 (c)")[1:]
    assert len(retraits) == 2 * 2 * 2
    for nom, sens, libelle, *series, p36, p60, p120 in retraits:
        s, quarts = _nombre(sens), {"en une fois": (0, 1), "par quarts": (0, 0.25, 0.5, 0.75, 1)}[libelle]
        pas = (0, 12, 18, 24, 30)
        choc = _a_la_main(outil, essais[nom], hausses=[(t, s * (1 - q)) for t, q in zip(pas, quarts)])
        for cellule, serie in zip(series, ("mensuelle", "y", "C_vol"), strict=True):
            x = -s * _ecarts(choc, plats[nom], serie)
            t = int(np.argmax(x[:36]))
            r = t + int(np.argmin(x[t:]))
            pic, tour_pic, rebond, tour_rebond = re.findall(r"\d+(?:,\d+)?", cellule)
            assert (int(tour_pic), int(tour_rebond)) == (t + 1, r + 1), (nom, sens, libelle, serie)
            assert _egales((pic, rebond), (max(0, x[t]), max(0, -x[r])), 3), (nom, sens, libelle, serie)
        assert _egales((p36, p60, p120), _ecarts(choc, plats[nom], "p")[[35, 59, 119]], 3)
    for e in deux_couples:
        for (_, duree, y, C, g, _), hausses in zip(outil.b13(e), (((0, -1), (12, 0)), ((0, -1),)), strict=True):
            choc = _a_la_main(outil, e, hausses=hausses)
            sommes = [100 * (choc[x].sum() / plats[e.nom][x].sum() - 1) for x in ("y", "C_vol")]
            assert _egales((y, C, g), [*sommes, 100 * abs(choc["glissement"][12:] - 0.02).mean()], 3), (e.nom, duree)
    marches = {(e.nom, s): _a_la_main(outil, e, cibles=((0, 0.02 + 0.01 * s),)) for e in deux_couples for s in (-1, 1)}
    volumes, taux = outil.li._publies().split("| configuration | marche | i_CB")
    for nom, sens, libelle, *cellules in _lignes(volumes, "A3, grandeurs")[1:]:
        serie = {"C^vol": "C_vol", "I^vol": "I_vol"}[libelle]
        assert _egales(cellules, _ecarts(marches[nom, _nombre(sens)], plats[nom], serie)[:24], 2), (nom, sens, libelle)
    for nom, sens, *cellules in _lignes("## x\n" + taux.split("\n", 1)[1], "x"):
        assert _egales(cellules[:4], _ecarts(marches[nom, _nombre(sens)], plats[nom], "i_CB")[[0, 1, 2, 11]], 3), (nom, sens)
    for nom, sens, i1, _, *reels in _lignes(outil.li._a10(), "A10")[1:]:
        s = _nombre(sens)
        i, g = (_ecarts(marches[nom, s], plats[nom], x) for x in ("i_CB", "glissement"))
        assert _egales((i1, *reels), (i[0], i[0] - g[0], i[0] - s, i[11] - g[11], i[11] - s), 3), (nom, sens)


def test_tableau_croise_sur_le_moteur(outil, deux_couples):
    """Exigences mesurées, non posées, sauf A1, A2, A7, A9 et B1, trop longues : S0 manque A3, B4 et B5, S0 × V3 aucune ; il est
    classé premier. Le tableau de B7 porte le pic et le rebond du glissement refaits à la main. Mutations : décompte des
    manquées sur un autre couple ; ordre du tri ignoré ; rapport inversé."""
    S0, V3 = deux_couples
    texte = outil._tableau_croise(outil.li.classer(outil.COUPLES)[0])
    entete, *lignes = _lignes(texte, "Couples")
    assert entete == ["couple", *outil.EXIGENCES, "manquées", "non mesurables"] and [x[0] for x in lignes] == [V3.nom, S0.nom]
    for ligne, manquees in zip(lignes, ((), ("A3", "B4", "B5")), strict=True):
        verdicts = {c: x.split(" (")[0] for c, x in zip(outil.EXIGENCES, ligne[1:-2], strict=True)}
        assert {c for c, x in verdicts.items() if x != "tenu"} == set(manquees), verdicts
        assert ligne[-2:] == [str(len(manquees)), "0"]
    assert f"Finaliste : {V3.nom}." in texte and f"S0 manqué ; {outil.S0_V5.nom} " in texte
    lues = [x for x in _lignes(outil.li._critere("B7"), "B7")[1:] if x[0] == V3.nom and "taux +1, retrait en une fois" in x[1]]
    x = -_ecarts(_a_la_main(outil, V3, hausses=((0, 1), (12, 0))), _a_la_main(outil, V3), "glissement")
    pic, rebond = x[:36].max(), -x[int(np.argmax(x[:36])):].min()
    (_, texte_lu, rapport, *_, verdict), = lues
    assert _egales((texte_lu.split("pic ")[1].split(" ")[0], texte_lu.split("rebond ")[1].split(" ")[0]), (pic, rebond), 3)
    assert _egales((rapport,), (rebond / pic,), 4) and verdict == "tenu"

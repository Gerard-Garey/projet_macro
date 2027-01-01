"""Tests de l'outil `outils/fermeture_trajectoires.py` et du module `outils/blocs_des_options.py` (#317, étapes 2 à 4).

Propriétés, identités et statu quo publié : aucune valeur mesurée d'une option n'est figée ici. L'outil entier, trop
long pour la CI, n'est pas exécuté : ses contrôles d'arrêt rapides le sont, celui des valeurs publiées du statu quo (15 s) ne
l'est que par ses pièces. Les versions fautives sont des modifications en mémoire d'une copie neuve de l'outil."""

import importlib.util
import math
import re
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nations.assemblage import socle as assemblage

RACINE = Path(__file__).resolve().parents[2]
PI = 0.02


def _charger(nom, fichier):
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / f"{fichier}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def outil():
    """Outil dont les trajectoires sont ramenées à 720 pas : l'horizon de 20 demi-vies ne sert qu'au critère 5 (b)."""
    m = _charger("fermeture_trajectoires_courtes", "fermeture_trajectoires")
    m.horizon = lambda essai: m.H
    yield m
    del sys.modules["fermeture_trajectoires_courtes"]


@pytest.fixture
def fautif():
    """Copie neuve de l'outil, sans cache partagé, à rendre fautive ou à alimenter de séries fabriquées."""
    m = _charger("fermeture_trajectoires_fautives", "fermeture_trajectoires")
    m.horizon = lambda essai: m.H
    yield m
    del sys.modules["fermeture_trajectoires_fautives"]


def essai(m, nom, salaire_tendanciel=False):
    return next(e for e in m.ESSAIS if e.conf.nom == nom and e.salaire_tendanciel == salaire_tendanciel)


def test_configurations_et_seuils_de_la_fiche(outil):
    """Huit configurations du § 3.0.3, dont quatre sous deux formes de T3 ; seuils du § 2, écrits une seconde fois."""
    assert [e.nom for e in outil.ESSAIS] == [
        "Statu quo", "Taux", "Capital", "Capital (T3 tendancielle)", "Taux + Capital", "Taux + Capital (T3 tendancielle)",
        "Dette-2", "Dette-2 + Taux", "Dette-2 + Capital", "Dette-2 + Capital (T3 tendancielle)",
        "Dette-2 + Taux + Capital", "Dette-2 + Taux + Capital (T3 tendancielle)"]
    for e in outil.ESSAIS:
        assert e.conf.phi == 1.0 and all(getattr(e.conf, x) in (None, outil.fb.CENTRE[x]) for x in outil.fb.CENTRE)
    assert (outil.SEUIL_ARRIVEE, outil.PRODUCTION_MIN, outil.MARGE_GLISSEMENT) == (
        1e-3, {"theta_G": 0.45, "tau_H": 0.1}, 0.1)
    assert (outil.RESORBEE, outil.BANDE, outil.SEUIL_VOLUME, outil.SEUIL_INFLATION) == (0.2, 1.0, 0.2, 0.2)
    assert (outil.REPERE_R, outil.DEMI_VIES, outil.DUREE, outil.RETOUR, outil.H) == ((0.5, 2.0), 20, 12, 36, 720)
    assert outil.BUDGET_MS == pytest.approx(4.3333, abs=1e-4)
    g, ajoutees = outil.branches_de_la_grille()
    assert (len(g), len(ajoutees)) == (29, 2)


# --- Blocs des options ----------------------------------------------------------------


def test_controles_rapides(outil):
    """Options neutralisées égales au statu quo, sous les deux formes de T3 ; état résolu point fixe des douze essais."""
    outil._options_neutralisees()
    outil._etat_resolu_point_fixe()
    assert {e.salaire_tendanciel for e in outil.NEUTRALISEES} == {True, False}


def test_chaque_piece_agit(outil):
    """Aucune sous-classe inerte : chaque essai s'écarte du statu quo et de l'autre forme de T3 sous un choc, et un socle
    sans pièce garde les blocs réels."""
    b, tables = outil.branche(PI), outil.tables_du_levier("theta_G", 1.0)
    series = {e.nom: outil.derouler(((0, outil.assembler(e, PI, tables), 0.0),), b.etat, 24).series["y"]
              for e in outil.ESSAIS}
    noms = list(series)
    for i, nom in enumerate(noms):
        for autre in noms[i + 1:]:
            assert np.max(np.abs(series[nom] / series[autre] - 1)) > 1e-8, (nom, autre)
    reels = [type(x) for x in assemblage.blocs_du_socle_complet()]
    neutres = outil.blocs_des_options.blocs_de_l_option(assemblage, outil.fb.STATU_QUO, None)
    assert [type(x) for x in neutres] == reels


def test_T3_lit_la_productivite_effective(outil):
    """F8 : un capital d'ouverture 1 % plus haut relève le salaire du pas de 1,01^α sous la forme effective, et ne le change
    pas sous la forme tendancielle ; μ̃, donc T2, est le même."""
    b = outil.branche(PI)
    etat = replace(b.etat, K_vol=1.01 * b.etat.K_vol)
    entrees = assemblage.entrees_du_tour()

    def salaire(e, ouverture):
        o = outil.assembler(e, PI, b.ordonnanceur.parametres)
        return outil.ordo.executer_pas(ouverture, entrees, o, outil.ObservateurNul()).W
    for nom in ("Capital", "Dette-2 + Taux + Capital"):
        effectif, tendanciel = essai(outil, nom), essai(outil, nom, True)
        assert salaire(effectif, etat) / salaire(effectif, b.etat) == pytest.approx(1.01 ** effectif.conf.alpha, rel=1e-13)
        assert salaire(tendanciel, etat) == salaire(tendanciel, b.etat)


def test_N5_lit_la_productivite_effective(outil):
    """Un capital d'ouverture 1 % plus haut ne change pas la production visée ; l'emploi demandé baisse, et pr^eff N la
    produit encore : y = y*. À la productivité tendancielle, y resterait au-dessous."""
    b = outil.branche(PI)
    etat = replace(b.etat, K_vol=1.01 * b.etat.K_vol)
    for nom in ("Capital", "Dette-2 + Taux + Capital"):
        o = outil.assembler(essai(outil, nom), PI, b.ordonnanceur.parametres)
        y, y0 = (outil.derouler(((0, o, 0.0),), x, 1).au_tour("y", 1) for x in (etat, b.etat))
        assert y == pytest.approx(y0, rel=1e-13)


def test_nu_lit_le_taux_reel_sur_la_cible(outil):
    """ϱ_D = (1 + i_D)/(1 + π*) − 1 : la richesse visée ne dépend pas de π^e, et suit i_D et π* par e^{ε Δϱ_D}."""
    b, e = outil.branche(PI), essai(outil, "Taux")
    o = outil.assembler(e, PI, b.ordonnanceur.parametres)

    def visee(**champs):
        vu = {}
        observateur = SimpleNamespace(relever=lambda x: vu.update(getattr(x, "variables_du_pas", ())))
        outil.ordo.executer_pas(replace(b.etat, **champs), assemblage.entrees_du_tour(), o, observateur)
        return vu["V_etoile_H"]
    assert visee(pi_e=b.etat.pi_e + 0.03) == visee()
    assert visee(i_D=b.etat.i_D + 0.01) / visee() == pytest.approx(math.exp(e.conf.eps * 0.01 / (1 + PI)), rel=1e-12)


def test_releve_relu_sur_l_etat(outil):
    """Séries relues sur les états du moteur, titres et refinancement de la banque centrale compris : θ_CB = 0,5 les rend
    non nuls. B et dette consolidée par l'identité D_c = B − M^G − E^CB ; barème : T_H = (τ_H + points) × assiette."""
    b, e = outil.branche(PI), essai(outil, "Dette-2")
    tables = outil.tables_du_levier("theta_G", 1.0)
    tables = replace(tables, banque_centrale=outil.varier(tables.banque_centrale, theta_CB=0.5))
    o, etats = outil.assembler(e, PI, tables), [b.etat]
    choc = outil.derouler(((0, o, 0.0),), b.etat, 6)
    for _ in range(6):
        etats.append(outil.ordo.executer_pas(etats[-1], assemblage.entrees_du_tour(), o, outil.ObservateurNul()))
    assert etats[-1].B_CB > 0
    for t in range(6):
        o_t, tour = etats[t], t + 1
        assert choc.au_tour("B", tour) == etats[tour].B_H + etats[tour].B_Bk + etats[tour].B_CB
        D_c = o_t.B_H + o_t.B_Bk + o_t.B_CB - o_t.M_G - (o_t.B_CB + o_t.L_CB - o_t.Res - o_t.M_G)
        assert choc.au_tour("dette", tour) == pytest.approx(D_c / (12 * choc.au_tour("PIB", tour)), rel=1e-12)
        assiette = outil.fb.reference(PI).etat["Gam"] * o_t.Y_HS_m1
        assert (0.25 + choc.au_tour("bareme", tour)) * assiette == pytest.approx(choc.au_tour("T_H", tour), rel=1e-12)
    assert abs(choc.au_tour("bareme", 6)) > 1e-5 and etats[-1].L_CB + etats[-1].Res > 0


def test_rappel_et_couverture(outil):
    """Dette-2 : T^rap = (φ_b/n_a)(D_c − D̄) à chaque pas, D̄ relu sur la dépense visée ; nul sans « Dette »."""
    e = essai(outil, "Dette-2")
    choc, theta_G = outil.permanent(e, "tau_H", 1.0), outil.branche(PI).ordonnanceur.parametres.finances_publiques.theta_G
    s = choc.series
    vise = outil.fb.dette_visee(PI) * s["G_vise"] / theta_G  # b̄ p y^pot
    attendu = e.conf.phi_b * (s["dette"] - vise / s["PIB"])
    assert np.max(np.abs(s["T_rap"] - attendu)) <= 1e-13 and s["T_rap"][-1] > 1e-3
    assert np.max(np.abs(s["auto"] - s["T_rap"] - s["T_cou"])) <= 1e-15
    assert np.max(np.abs(outil.permanent(outil.STATU_QUO, "tau_H", 1.0).series["T_rap"])) <= 1e-13


def test_refus_type_hors_du_domaine_de_nu(outil):
    """« Taux » : ν_t λ_H ≥ 1 arrête le moteur au pas même, avec son motif ; juste au-dessous, le pas s'exécute. Aucune
    lecture n'est prolongée."""
    b, e = outil.branche(PI), essai(outil, "Taux")
    menages = b.ordonnanceur.parametres.menages
    seuil = math.log(1 / (menages.nu_H * menages.lambda_H.valeur)) / e.conf.eps
    o = outil.assembler(e, PI, b.ordonnanceur.parametres)
    for ecart, arrete in ((-1e-6, False), (1e-6, True)):
        etat = replace(b.etat, i_D=b.etat.i_D + (1 + PI) * (seuil + ecart))
        choc = outil.derouler(((0, o, 0.0),), etat, 1)
        assert (type(choc.arret) is outil.blocs_des_options.RichesseViseeHorsDomaine) == arrete
    assert (choc.arret.t, choc.arret.etape, choc.arret.bloc, choc.executes) == (0, "2", "menages", 0)
    assert choc.refus.startswith("arrêt au pas 0 (tour 1), RichesseViseeHorsDomaine") and choc.au_tour("y", 1) is None


# --- Trajectoires ---------------------------------------------------------------------


def test_deroulement_egal_a_celui_des_trajectoires_apres_choc(outil):
    """Statu quo : θ_G × 1,01 et hausse de taux des tours 1 à 12, au bit contre `trajectoires_apres_choc.py`."""
    b, tac = outil.branche(PI), outil.tac
    fp = b.ordonnanceur.parametres.finances_publiques
    tables = replace(b.ordonnanceur.parametres, finances_publiques=outil.varier(fp, theta_G=fp.theta_G * 1.01))
    depense = outil.derouler(((0, outil.assembler(outil.STATU_QUO, PI, tables), 0.0),), b.etat, 60)
    r_bar = b.sentier.par.rbar
    for a, ref in ((depense, tac.derouler(tac.choc_k_gp(b, 1.01), b.etat, 60, r_bar)),
                   (outil.hausse_de_taux(outil.STATU_QUO, False), tac.derouler(tac.choc_k_a(b, 1.0)[0], b.etat, 60, r_bar))):
        for nom, attendu in (("y", ref.releve.variables["y"]), ("i_CB", ref.releve.variables["i_CB"]),
                             ("C", ref.releve.variables["C/PIB"]), ("T_cou", ref.releve.long.extras["T^cou/PIB"]),
                             ("r_hat", ref.releve.long.r_hat[1:])):
            assert tac.au_bit(a.series[nom][:60]) == tac.au_bit(attendu), nom
    assert outil.ecart(outil.STATU_QUO, outil.hausse_de_taux(outil.STATU_QUO, False), "p", 36) == pytest.approx(
        -0.176, abs=5e-4)


def test_choc_defait(outil):
    """Le levier revient au tour 37 : même trajectoire que le choc permanent jusqu'au tour 36, dépense du contrôle ensuite."""
    e = outil.STATU_QUO
    defait, permanent = outil.permanent(e, "theta_G", 1.0, 36), outil.permanent(e, "theta_G", 1.0)
    assert np.array_equal(defait.series["y"][:36], permanent.series["y"][:36])
    part = defait.series["G_vise"] / outil.controle(e).series["G_vise"][:120]
    multiple = outil.fb.valeur_du_levier(PI, "theta_G", 1.0)
    assert part[35] / part[36] == pytest.approx(multiple, rel=1e-2) and permanent.executes == 720


@pytest.mark.parametrize("levier", ["theta_G", "tau_H"])
def test_choc_non_injecte_refuse(fautif, levier):
    """Un levier resté à sa référence, ou changé d'un autre montant, n'est jamais publié comme un choc."""
    origine = fautif.tables_du_levier
    for E in (0.0, 0.5):
        fautif.tables_du_levier = lambda nom, _, E=E: origine(nom, E)
        with pytest.raises(fautif.ControleNonTenu, match="choc non injecté"):
            fautif.permanent(fautif.STATU_QUO, levier, 1.0)


def test_ecart_de_taux_ignore_par_le_bloc_8_refuse(outil):
    """Bloc 8 sourd au levier `ecart_taux` : ni ce déroulement, ni celui de `trajectoires_apres_choc.py`, ne publie un choc qui n'a
    pas eu lieu, même injecté après le tour 1 ; l'écart nul n'est pas contrôlé. Mutations : contrôle retiré ; contrôle du seul
    tour 1."""
    b, tac = outil.branche(PI), outil.tac
    reel = assemblage.blocs_du_socle_complet()[6]

    class Sourd(type(reel)):
        __slots__ = ()

        def phase_1(self, vue):
            sourde = outil.blocs_des_options._Relais(vue, lire=lambda nom: 0.0 if nom == "ecart_taux" else vue.lire(nom))
            super().phase_1(sourde)
    o = outil.assembler(outil.STATU_QUO, PI, b.ordonnanceur.parametres, Sourd())
    for debut in (0, 3):
        with pytest.raises(outil.ControleNonTenu, match=f"écart de taux non injecté au tour {debut + 1} "):
            outil.derouler(((0, o, 0.0), (debut, o, 0.01)), b.etat, 6)
        with pytest.raises(tac.ml().MesureRefusee, match="écart de taux non injecté"):
            tac.derouler(tac.Choc("sourd", o, o, math.inf, ((debut, 0.01),)), b.etat, 6, b.sentier.par.rbar)
    assert outil.derouler(((0, o, 0.0),), b.etat, 6).executes == 6


def test_taux_non_releve_refuse(fautif):
    fautif.a_taux_tenu, origine = lambda e, ecart: origine(e, 0.0), fautif.a_taux_tenu
    with pytest.raises(fautif.ControleNonTenu, match="choc non injecté"):
        fautif.hausse_de_taux(fautif.STATU_QUO, True)


# --- Verdicts, sur des séries fabriquées ----------------------------------------------


def _trajectoire(m, n=720, arret=None, **series):
    base = {nom: np.full(n, 1.0) for nom in ("y", "C_vol", "I_vol", "K_vol", "p", "B")}
    base |= {nom: np.zeros(n) for nom in ("i_CB", "d_rho", "r_hat")} | {"glissement": np.full(n, PI)}
    for nom, x in series.items():
        base[nom] = base[nom] + np.asarray(x)
    return m.Trajectoire(720, arret, base, frozenset({"1"}), 0.0)


def _marche(n, debut, fin, valeur):
    """Série nulle, sauf `valeur` des tours `debut` à `fin` compris."""
    x = np.zeros(n)
    x[debut - 1:fin] = valeur
    return x


@pytest.fixture
def fabrique(fautif):
    """Outil où les trajectoires viennent de la table `chocs`, le contrôle étant plat."""
    chocs = {}
    fautif.controle = lambda e: _trajectoire(fautif)
    fautif.permanent = lambda e, levier, E, fin=None: chocs[e, fin] if (e, fin) in chocs else chocs[e]
    return fautif, chocs


def test_verdict_6a(fabrique):
    """Signe du cumul, seuil de production propre au levier et lu avant le tour 12, glissement contre le statu quo mesuré."""
    m, chocs = fabrique
    e = essai(m, "Taux")

    def lire(levier, E, g=0.0, **series):
        chocs[m.STATU_QUO] = _trajectoire(m, glissement=np.full(720, 0.005 * E))
        chocs[e] = _trajectoire(m, glissement=np.full(720, g / 100), **series)
        return [tenu for _, tenu in m.constats_6a(e, levier, E).values()]
    assert lire("theta_G", 1.0, 0.59, y=_marche(720, 1, 12, 0.0046)) == [True] * 4
    assert lire("theta_G", -1.0, -0.59, y=_marche(720, 1, 12, -0.0046)) == [True] * 4
    assert lire("theta_G", 1.0, 0.61, y=_marche(720, 1, 12, 0.0044)) == [True, False, False, False]
    assert lire("tau_H", 1.0, 0.0, y=_marche(720, 1, 12, 0.0044)) == [True] * 4
    assert lire("theta_G", -1.0, 0.0, y=_marche(720, 1, 12, 0.0046)) == [False, True, True, True]
    assert lire("theta_G", 1.0, 0.0, y=_marche(720, 12, 12, 0.02)) == [True, False, True, True]
    chocs[e] = _trajectoire(m, 100, RuntimeError("arrêt"), y=_marche(100, 1, 12, 0.01))
    assert [t for _, t in m.constats_6a(e, "theta_G", 1.0).values()] == [True, True, True, None]
    assert m.tenu_6a(e) is False  # E = −1 : signe contraire, un manque l'emporte sur « non mesurable »


def test_conjonction_et_mentions(outil):
    assert [outil._tenu(x) for x in ((True, True), (True, None), (None, False), ())] == [True, None, False, True]
    assert outil._verdict(None) == "non mesurable"
    assert [outil.mention_6b(g) for g in (0.2, -0.21, 1.0, -1.01)] == [
        "résorbée", "dans la bande", "dans la bande", "hors bande"]
    assert [outil.mention_7(*x) for x in ((0.2, -0.1, 0.1), (0.2, -0.2, 0.0), (0.1, 0.3, 0.2), (0.19, -0.3, 0.0),
                                          (0.0, 0.0, 0.2), (0.19, -0.19, 0.19))] == [
        "gratuit", "arbitrage", "arbitrage", "perdant", "perdant", "aucun effet au-dessus des seuils"]


def test_mesure_7_dans_la_partie(fabrique):
    """Cumul des tours 1 à 120 ; moyenne d'inflation des tours 13 à 120 ; non mesurable après un arrêt."""
    m, chocs = fabrique
    e = essai(m, "Dette-2")
    chocs[e] = _trajectoire(m, y=_marche(720, 121, 720, 1.0), C_vol=_marche(720, 1, 12, 0.03),
                            glissement=_marche(720, 1, 12, 0.5) + _marche(720, 13, 66, -0.004))
    y, C, inflation, mention = m.mesure_7(e, "theta_G", 1.0)
    assert (y, mention) == (0.0, "arbitrage") and C == pytest.approx(0.3) and inflation == pytest.approx(0.2)
    chocs[e] = _trajectoire(m, 119, RuntimeError("arrêt"))
    assert m.mesure_7(e, "theta_G", 1.0) is None
    assert m.ecarts(e, chocs[e], "y", 1, 120) is None and m.cumul(e, chocs[e], "y", 120) is None
    assert len(m.ecarts(e, chocs[e], "y", 1, 119)) == 119


def test_arrivee_rejointe(fabrique):
    """5 (b) : la grandeur la plus loin décide, au dernier tour ; tour de l'arrivée après la dernière sortie ; un arrêt du
    moteur la fait manquer."""
    m, chocs = fabrique
    m.GRANDEURS_D_ARRIVEE = {"y": "y", "r_hat": "r̂*"}
    m.valeurs_d_arrivee = lambda e, E: {"y": 1.0, "r_hat": 0.05}

    def lire(**series):
        m.rejointe.cache_clear()
        chocs[m.STATU_QUO] = _trajectoire(m, **series)
        return m.rejointe(m.STATU_QUO, 1.0)
    juste = np.full(720, 0.05)
    assert lire(r_hat=juste).tenue and lire(r_hat=juste).tour == 1
    r = lire(r_hat=juste + _marche(720, 400, 500, 0.01))
    assert r.tenue and r.tour == 501
    r = lire(r_hat=juste * 1.0011)
    assert not r.tenue and r.tour is None and r.distances["r_hat"] == pytest.approx(1.1e-3)
    m.rejointe.cache_clear()
    chocs[m.STATU_QUO] = _trajectoire(m, 300, RuntimeError("motif"), r_hat=np.full(300, 0.05))
    r = m.rejointe(m.STATU_QUO, 1.0)
    assert not r.tenue and "arrêt au pas 300 (tour 301)" in r.refus and "motif" in r.refus


def test_criteres_15_et_8(fabrique):
    """P1, P2, P3 par branche ; R sur les plus grands écarts des tours 1 à 36, lu seulement si P1 et P2 tiennent."""
    m, chocs = fabrique
    e, hausses = essai(m, "Taux"), {}
    m.hausse_de_taux = lambda _, tenue: hausses[tenue]
    bon = {"y": _marche(720, 3, 36, -0.004), "C_vol": _marche(720, 2, 9, 0.01), "I_vol": _marche(720, 2, 9, -0.01),
           "p": _marche(720, 3, 720, -0.01), "glissement": _marche(720, 3, 720, -0.002)}

    def lire(**autres):
        for f in (m.critere_15, m.poids_du_taux):
            f.cache_clear()
        hausses.update({t: _trajectoire(m, **(bon | autres)) for t in (False, True)})
        return m.critere_15(e, False), m.critere_15(e, True)
    chocs[e, 12] = _trajectoire(m, y=_marche(720, 1, 36, 0.008), glissement=_marche(720, 1, 36, 0.004)
                                + _marche(720, 37, 720, 0.9))
    for c in lire():
        assert (c.P1, c.P2, c.P3) == (True, True, True)
    a, b, r = m.poids_du_taux(e)["glissement"]
    assert (a, b, r) == pytest.approx((-0.2, 0.4, 0.5)) and m.R_est_lu(e)
    for faute, champ in (({"y": _marche(720, 3, 36, 0.004)}, "P1"), ({"y": _marche(720, 1, 36, -0.004)}, "P2"),
                         ({"I_vol": _marche(720, 3, 9, -0.01)}, "P2"), ({"p": _marche(720, 3, 720, 0.01)}, "P1")):
        c = lire(**faute)[0]
        assert not getattr(c, champ) and not m.R_est_lu(e), faute
    A, B = lire(y=_marche(720, 3, 36, -0.05))
    assert A.P3 and not B.P3
    # P se lit au tour 36 en (A), 120 en (B) ; P1 (B) demande aussi le glissement ; P3 (A) lit le glissement avant 36.
    A, B = lire(p=_marche(720, 3, 36, -0.01) + _marche(720, 37, 720, 0.01))
    assert A.P1 and not B.P1 and not m.R_est_lu(e)
    A, B = lire(glissement=_marche(720, 3, 36, -0.002) + _marche(720, 37, 720, 0.002))
    assert A.P1 and not B.P1
    A, _ = lire(glissement=_marche(720, 36, 720, -0.002))
    assert not A.P3 and A.g_max == pytest.approx(-0.2)


def test_exigence_9(fabrique):
    """Chacune des trois conditions suffit à manquer : une ligne hors du catalogue, une trajectoire de E = ±1 ou un contrôle
    incomplet, un coût au-delà de 52/12 ms. Un arrêt à E = ±3 ou ±5 n'y entre pas, une ligne inconnue si."""
    m, _ = fabrique
    e, courts, inconnues, cout = essai(m, "Capital"), set(), set(), [1.0]

    def trajectoire(cle):
        t = _trajectoire(m, 719 if cle in courts else 720)
        return replace(t, lignes=frozenset({"1", "zz"} if cle in inconnues else {"1"}))
    m.permanent = lambda _, levier, E, fin=None: trajectoire((levier, E))
    m.controle, m.cout_ms = lambda _: trajectoire("sans choc"), lambda _: cout[0]
    assert m.tenu_9(e)
    for cle in ("sans choc", *m.CHOCS):
        courts.add(cle)
        assert not m.tenu_9(e), cle
        courts.clear()
    courts.update({("theta_G", 3.0), ("tau_H", -5.0)})
    assert m.tenu_9(e)
    for cle in ("sans choc", ("tau_H", 1.0), ("theta_G", -5.0)):
        inconnues.add(cle)
        assert not m.tenu_9(e) and m.lignes_hors_matrice(e) == {"zz"}
        inconnues.clear()
    for ms, tenu in ((52 / 12, True), (4.34, False)):
        cout[0] = ms
        assert m.tenu_9(e) == tenu


def test_demi_vie_et_horizon():
    """Demi-vie du pire des deux régimes, à π* = 2 % ; horizon de 20 demi-vies, arrondi au-dessus, d'au moins 720 tours."""
    m = _charger("fermeture_trajectoires_horizon", "fermeture_trajectoires")
    try:
        for hausse, baisse, attendu in ((100.0, 50.05, 2000), (30.0, 100.01, 2001), (30.0, 20.0, 720)):
            m.demi_vie.cache_clear()
            m.lire = lambda e, pi, h=hausse, b=baisse: SimpleNamespace(
                lectures={"hausse": SimpleNamespace(demi_vie=h if pi == PI else 1e6), "baisse": SimpleNamespace(demi_vie=b)})
            assert m.demi_vie(m.STATU_QUO) == max(hausse, baisse) and m.horizon(m.STATU_QUO) == attendu
    finally:
        del sys.modules["fermeture_trajectoires_horizon"]


def test_premiers_tours_hors_du_domaine(outil):
    seuil = _trajectoire(outil, i_CB=_marche(720, 9, 9, -1e-6), d_rho=_marche(720, 9, 9, 0.0999))
    assert [outil.premier_tour(seuil, nom, viole) for _, nom, viole in outil.SORTIES] == [9, None, None]
    choc = _trajectoire(outil, d_rho=_marche(720, 137, 720, -0.101), B=_marche(720, 200, 200, -1.0))
    tours = [outil.premier_tour(choc, nom, viole) for _, nom, viole in outil.SORTIES]
    assert tours == [None, 137, 200] and outil.SORTIES[2][0] == "dette éteinte, B = 0" and outil._tour(None, choc) == "aucun jusqu'au tour 720"


# --- Étapes 2 et 4 --------------------------------------------------------------------


def _linearisation_qui_refuse(m, monkeypatch, refus, sur=lambda branche, conf: True, rayon=0.99):
    """Lecture remplacée par `refus` là où `sur` le demande, par un rayon ailleurs ; pas de linéarisation réelle."""
    lin, vus = m.modules().lin, {}

    def lire(etat, o, pi, entrees):
        if sur(*vus["cas"]):
            raise refus
        return SimpleNamespace(rayon=rayon)
    monkeypatch.setattr(lin, "lecture_du_socle", lire)
    m.branche = lambda pi, facteurs=(): vus.update(facteurs=facteurs) or SimpleNamespace(
        etat=None, ordonnanceur=SimpleNamespace(parametres=None))
    m.assembler = lambda e, pi, tables: vus.update(cas=(vus["facteurs"], e.conf)) or SimpleNamespace(parametres=None)
    monkeypatch.setattr(lin, "carte_du_moteur", lambda *args: None)
    monkeypatch.setattr(lin, "lignes_structurelles_du_socle", lambda *args: {"B_CB": 0.9})
    monkeypatch.setattr(lin, "linearisation_par_regime", lambda *args: SimpleNamespace(
        jacobienne=lambda regime: np.diag([1.0, 0.9, 0.90005, 0.5])))
    monkeypatch.setattr(lin, "racines_du_socle", lambda *args: (
        SimpleNamespace(nom="nominale", valeur=1.0), SimpleNamespace(nom="E^CB", valeur=0.9)))


@pytest.mark.parametrize(("rayon", "verdict"), [(0.99, None), (1 - 1e-7, False)])
def test_racine_non_attribuable_sur_une_branche(fautif, monkeypatch, rayon, verdict):
    """Point 8 du brief : un refus sur une branche de G donne « non mesurable », jamais « tenue » ; un rayon rendu qui
    n'est pas « < 1 » l'emporte. Les deux attributions sont publiées, sans verdict."""
    m, g = fautif, fautif.branches_de_la_grille()[0]
    refus = m.modules().lin.RacineNonAttribuable("racine quasi double")
    _linearisation_qui_refuse(m, monkeypatch, refus, lambda facteurs, conf: facteurs == g[5][1], rayon)
    e = essai(m, "Dette-2")
    assert m.tenu_5a(e) is verdict and m.pire_branche(e, PI, g)[1:] == (rayon, 1)
    for x in m.lire(e, PI, g[5][1]).regimes:
        assert (x.racine, x.c, x.voisine) == ("E^CB", 0.9, 0.90005)
        assert (x.rho_identifiee, x.rho_echangee, x.module_max) == (0.90005, 0.9, 0.90005)
    monkeypatch.setattr(m, "ESSAIS", (e,))
    texte, tableau = m._lectures_refusees()
    assert f"{3 * (31 + 2)}, dont 3 refusées" in texte and "0,90005000" in texte and "sans verdict" in texte
    assert "tenue" not in texte + tableau and "< 1" not in texte + tableau
    assert m._verdict_s1(0.99, 1) == "non mesurable (1 lecture refusée)" and m._verdict_s1(0.99, 0) == "< 1"
    assert m._verdict_s1(1.01, 1) == "non tenu" and m._verdict_s1(1.0, 2) == "indéterminé"
    assert m.pire_branche(e, PI, g[5:6]) == ("—", None, 1) and m._demi_vie(None) == "—"
    assert m._verdict_s1(None, 2) == "non mesurable (2 lectures refusées)"


def test_plus_grand_module_hors_la_racine_nominale(outil):
    """La racine de E^CB compte dans le module maximal, même au-dessus de sa voisine ; seule la nominale est retirée."""
    racines = (SimpleNamespace(nom="nominale", valeur=1.0), SimpleNamespace(nom="E^CB", valeur=0.9))
    x = outil.refus_par_regime(np.diag([1.0, 0.9, 0.89995, 0.5]), "hausse", racines)
    assert (x.rho_identifiee, x.rho_echangee, x.module_max) == (0.89995, 0.9, 0.9)


def test_autre_refus_de_la_linearisation_arrete(fautif, monkeypatch):
    lin, facteurs = fautif.modules().lin, fautif.branches_de_la_grille()[0][5][1]
    for refus in (lin.LigneStructurelleNonTenue("x"), lin.PointFixeNonAtteint("x"), lin.CoudeMultiple("x")):
        _linearisation_qui_refuse(fautif, monkeypatch, refus)
        with pytest.raises(fautif.ControleNonTenu, match=type(refus).__name__):
            fautif.lire(essai(fautif, "Dette-2"), PI, facteurs)


def test_refus_au_statu_quo_ou_au_centre_arrete(fautif, monkeypatch):
    """Le témoin et le centre, d'où vient la demi-vie, n'admettent aucun refus ; une extrémité de coefficient, si."""
    m, facteurs = fautif, fautif.branches_de_la_grille()[0][5][1]
    _linearisation_qui_refuse(m, monkeypatch, m.modules().lin.RacineNonAttribuable("x"))
    e = essai(m, "Dette-2 + Capital", True)
    for cas in ((m.STATU_QUO, PI, facteurs), (m.STATU_QUO, PI), (e, PI), (e, 0.10)):
        with pytest.raises(m.ControleNonTenu, match="RacineNonAttribuable"):
            m.lire(*cas)
    for _, autre in m.extremites(e):
        assert isinstance(m.lire(autre, PI), m.LectureRefusee)


def test_mention_de_F8(outil):
    """« Dépend de F8 » exige deux verdicts rendus ; sans « Capital », F8 est sans objet."""
    e = essai(outil, "Capital")
    for effectif, tendanciel, mention in ((True, True, ""), (True, False, " ; dépend de F8"),
                                          (None, True, " ; F8 : non comparable"), (False, None, " ; F8 : non comparable")):
        def verdict(x, a=effectif, b=tendanciel):
            return b if x.salaire_tendanciel else a
        assert outil._depend_de_F8(e, verdict) == mention
        assert outil._depend_de_F8(replace(e, salaire_tendanciel=True), verdict) == mention
    assert outil._depend_de_F8(essai(outil, "Taux"), lambda x: None) == ""


def test_lecture_F4_refusee_au_pas(outil):
    conf = replace(essai(outil, "Capital").conf, tendanciel=True)
    with pytest.raises(ValueError, match="F4"):
        outil.assembler(outil.Essai(conf), PI, outil.branche(PI).ordonnanceur.parametres)


def test_verdict_5a_couvre_grille_et_extremites(fautif):
    """Un seul rayon ≥ 1 − 1e−6, sur une branche, une cible ou une extrémité, suffit à manquer ; ζ ne compte pas."""
    e = essai(fautif, "Dette-2")
    bas, haut = (x for _, x in fautif.extremites(e))
    assert {bas.conf.phi_b, haut.conf.phi_b} == {0.025, 0.10}
    g, ajoutees = fautif.branches_de_la_grille()
    cas = [((e, 0.10, g[7][1]), False), ((haut, 0.0, ()), False), ((bas, 0.02, ()), False),
           ((e, 0.0, ajoutees[0][1]), True), (None, True)]
    for mauvais, tenu in cas:
        fautif.lire = lambda x, pi, facteurs=(), m=mauvais: SimpleNamespace(
            rayon=1 - 1e-7 if (x, pi, facteurs) == m else 0.99)
        fautif.tenu_5a.cache_clear()
        assert fautif.tenu_5a(e) == tenu, mauvais


def test_verdict_5c_couvre_les_extremites(fautif, monkeypatch):
    """Un gain positif ou nul à une seule cible, au centre ou à une extrémité, suffit à manquer."""
    e = essai(fautif, "Dette-2 + Taux")
    confs = [e.conf, *(x.conf for _, x in fautif.extremites(e))]
    assert len(confs) == 5
    for mauvais in (None, *((conf, pi) for conf in confs for pi in fautif.CIBLES)):
        monkeypatch.setattr(fautif, "gain_statique", lambda conf, pi, m=mauvais: 0.0 if (conf, pi) == m else -0.3)
        assert fautif.tenu_5c(e) == (mauvais is None)


def test_gain_statique_du_statu_quo(outil):
    """Négatif aux trois cibles, égal à la pente de θ_G entre deux arrivées voisines du statu quo."""
    fb = outil.fb
    for pi in outil.CIBLES:
        r = [fb.a_l_effort(fb.STATU_QUO, pi, "theta_G", E).solution.r for E in (-0.01, 0.01)]
        theta = [fb.reference(pi).etat["theta_G"] * fb.valeur_du_levier(pi, "theta_G", E) for E in (-0.01, 0.01)]
        gain = outil.gain_statique(fb.STATU_QUO, pi)
        assert gain < 0 and gain == pytest.approx(-(theta[1] - theta[0]) / (r[1] - r[0]), rel=1e-4)


def test_robustesse_resout_la_reference_a_nouveau(outil):
    """ζ, δ et η_r entrent dans le résolveur, λ_ti et a_I non ; le module partagé garde sa référence ; b̄ et l'effort
    suivent. Statu quo : 1/ζ met Δr̂* à l'échelle, exactement."""
    assert [outil.lu_par_le_resolveur(nom) for nom in outil.PARAMETRES_DE_ROBUSTESSE] == [True, True, True, False, False]
    avant = outil.fb.reference(PI)
    delta, zeta = outil.lot_1_sous("delta", 2.0), outil.lot_1_sous("zeta", 2.0)
    assert outil.fb.reference(PI) is avant and delta.reference(PI).par.delta == 2 * avant.par.delta
    assert delta.dette_visee(PI) != outil.fb.dette_visee(PI) == zeta.dette_visee(PI)
    assert delta.valeur_du_levier(PI, "theta_G", 1.0) != outil.fb.valeur_du_levier(PI, "theta_G", 1.0)
    x, y = (m.ecart_de_taux(m.STATU_QUO, PI, "theta_G", 1.0) for m in (zeta, outil.fb))
    assert x == pytest.approx(y / 2, rel=1e-10)


def test_decompte_et_reaction(outil):
    """Statu quo : +0,108 (fiche, § 3.0) ; M25 et T3 n'entrent au décompte que sous la forme effective."""
    assert round(outil.reaction_a_la_dette(outil.fb.STATU_QUO, 1.0), 3) == 0.108
    assert outil.solde_primaire(SimpleNamespace(T_H=5.0, T_F=1.0, G=2.0, Tr=3.0, PIB=50.0)) == 2.0
    assert outil.decompte(outil.STATU_QUO) == ("aucun", "aucun", "aucune", "aucune", "aucune")
    effectif, tendanciel = (outil.decompte(essai(outil, "Dette-2 + Capital", x)) for x in (False, True))
    assert "M33" in effectif[4] and "M25" in effectif[4] and "T3" in effectif[2]
    assert "M25" not in tendanciel[4] and "T3" not in tendanciel[2] and "{" not in "".join((*effectif, *tendanciel))


def test_sauts_d_impot(outil):
    """Reprise : φ_b fois la dette que le statu quo a accumulée (+16,0 points, `plage_des_leviers.py`), hausse d'impôt ;
    cible relevée : dette visée plus haute, donc baisse."""
    conf = essai(outil, "Dette-2").conf
    reprise, cible = outil.sauts_d_impot(conf)
    assert reprise == pytest.approx(conf.phi_b * 16.0, abs=5e-3) and cible < 0
    assert outil.sauts_d_impot(replace(conf, phi_b=0.10)) == pytest.approx((2 * reprise, 2 * cible))


def test_lecture_de_robustesse(outil):
    """« Non robuste » dit une bascule du verdict, dans les deux sens ; sinon le verdict est rappelé, jamais « robuste »."""
    assert [outil.lecture_de_robustesse(*x) for x in (
        ("manquée (6/9)", "manquée (0/9)"), ("tenue (9/9)", "tenue (9/9)"), ("manquée (6/9)", "tenue (9/9)"),
        ("tenue (9/9)", "manquée (8/9)"), ("manquée (6/9)", "hors domaine, sans objet (δ)"))] == [
        "verdict inchangé : manquée", "verdict inchangé : tenue", "non robuste", "non robuste", "sans objet"]


# --- Outil fautif et sortie -----------------------------------------------------------


def _capital_mal_norme(m):
    origine = m.blocs_des_options.productivite_effective
    return "productivite_effective", lambda etat, parametres, alpha: origine(etat, parametres, alpha) * (1 + 1e-9)


def _norme_du_taux_oubliee(m):
    origine = m.blocs_des_options.blocs_de_l_option
    return "blocs_de_l_option", lambda socle, conf, cad, **options: origine(
        socle, conf, replace(cad, rho_bar_D=0.0), **options)


def _dette_visee_decalee(m):
    origine = m.blocs_des_options.blocs_de_l_option
    return "blocs_de_l_option", lambda socle, conf, cad, **options: origine(
        socle, conf, replace(cad, b_bar=cad.b_bar * (1 + 1e-6)), **options)


@pytest.mark.parametrize(("saboter", "controle"), [
    (_capital_mal_norme, "_options_neutralisees"), (_capital_mal_norme, "_etat_resolu_point_fixe"),
    (_norme_du_taux_oubliee, "_etat_resolu_point_fixe"), (_dette_visee_decalee, "_etat_resolu_point_fixe")])
def test_blocs_fautifs_arretes(fautif, monkeypatch, saboter, controle):
    """Chaque faute, posée en mémoire sur le module partagé puis retirée, est vue par le contrôle attendu."""
    monkeypatch.setattr(fautif.blocs_des_options, *saboter(fautif))
    with pytest.raises(fautif.ControleNonTenu):
        getattr(fautif, controle)()


def test_valeur_publiee_comparee_a_sa_precision(outil):
    outil._publie("−0,176", -0.1764, "P_36")
    with pytest.raises(outil.ControleNonTenu, match="publié"):
        outil._publie("−0,176", -0.1766, "P_36")
    assert outil.CONTROLES == (outil._statu_quo_retrouve, outil._options_neutralisees, outil._etat_resolu_point_fixe)


def test_statu_quo_publie_retrouve_a_son_propre_pas(outil, monkeypatch):
    """S2, P_36 et E-8b du statu quo de la fiche, hors des lectures de S1, longues : retrouvés au pas de leur publication, non
    à celui de l'horizon en vigueur, que suit `PAS_NON_REGRESSION`. Mutation : pas lu dans `trajectoires_apres_choc.py`."""
    monkeypatch.setattr(outil, "RAYONS_PUBLIES", {})
    outil._statu_quo_retrouve()
    monkeypatch.setattr(outil, "PAS_S2_PUBLIE", outil.tac.ml().H_DECLARES[0.02]["calibration"][0] - 1)
    with pytest.raises(outil.ControleNonTenu, match="S2, r̂"):
        outil._statu_quo_retrouve()


def test_sortie_du_statu_quo(outil, monkeypatch):
    """Toutes les sections se rendent sur le statu quo seul, grille réduite : colonnes régulières, ni valeur non finie ni
    zéro négatif ; chiffres [R] de la fiche retrouvés, sauf quatre ; 720 pas ne valent pas 20 demi-vies, et 5 (b) le dit."""
    g, ajoutees = outil.branches_de_la_grille()
    monkeypatch.setattr(outil, "ESSAIS", (outil.STATU_QUO,))
    monkeypatch.setattr(outil, "NOMS", ("Statu quo",))
    monkeypatch.setattr(outil, "branches_de_la_grille", lambda: (g[:2], ajoutees[:1]))
    sortie = "\n\n".join((outil._entete(), *(section() for section in outil.SECTIONS)))
    assert sortie.count("\n## ") == 10 and not re.search(r"\b(nan|inf)\b", sortie)
    assert [k for k, x in enumerate(sortie.split("\n## ")[1:], 1) if outil.fb.COMPTES_PROSPECTIFS in x] == [7, 9]
    for bloc in sortie.split("\n\n"):
        assert len({ligne.count("|") for ligne in bloc.splitlines() if ligne.startswith("|")}) <= 1
    cellules = [c.strip() for ligne in sortie.splitlines() if ligne.startswith("|") for c in ligne.split("|")]
    assert not {c for c in cellules if c.startswith("−") and not c.strip("−0, %")}
    remesures = [c.split("|") for c in sortie.split("## 9.")[1].split("Critère 1 (a) au statu quo")[0].splitlines() if c.startswith("| ")][2:]
    differents = {c[1].strip() for c in remesures if c[5].strip() == "diffère"}
    assert len(remesures) == 26 and differents == {
        "y cumulé des tours 1 à 120, θ_G (%)", "glissement maximal, dépense E = +1, tours 1 à 12 (points)",
        "sortie du domaine, θ_G, E = +3 (tour)", "mention du critère 7, relance par θ_G"}
    assert not outil.rejointe(outil.STATU_QUO, 1.0).tenue

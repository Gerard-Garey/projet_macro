"""Critère 15 de la fiche 8 au moteur assemblé (#56 ; P730 à P732) : exigences P1 et P2 d'une hausse de taux d'un point.

Texte d'essai approuvé avant l'essai : `docs/blocs/banque_centrale.md`, § 9.6, annotation du 31/12/2026. Mesures
d'`outils/critere_15.py`, chargé par son chemin. Exigences sous φ = 1, un cas par configuration, branche et propriété ; un seul
échec est une condition d'arrêt (P730), jamais un échec attendu. P3, le critère 19 (e) et φ = 0 sont publiés par l'outil, sans
test de leur valeur. Les autres tests vérifient que chaque contrôle sait échouer : choc non injecté (M48), signe, délai, arrêt du
moteur, configuration manquante, admission.

Un test de mécanisme hors critère 15, `test_une_hausse_de_taux_reduit_l_investissement_au_tour_2`, contrôle le signe du taux réel
dans l'investissement (η_r), que P1 ne voit pas : l'effet sur la consommation (η_D) suffit à tenir P1. Le bloc le contrôle aussi, par
`test_delais_du_taux_de_la_cible_de_la_depense_et_de_l_impot` (`test_investissement.py`).

P1 et P2 ne voient pas non plus le signe de ζ (utilisation visée) : ici, seule l'admission le refuse, par le rayon ; le bloc le
contrôle par `test_formes_fermees_sous_un_ecart_de_taux_permanent` (`test_investissement.py`).

Fautes non détectées, déclarées : une transmission de bon signe et de bon délai, mais d'ampleur fausse (P3 est une mesure) ; un
défaut commun au choc et à son contrôle, sans effet sur leur écart.
"""

import importlib.util
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

CHEMIN = Path(__file__).resolve().parents[2] / "outils" / "critere_15.py"
# Indices statiques : l'outil n'est chargé qu'à l'exécution. Réglages écrits une seconde fois, depuis le texte d'essai.
REGLAGES = {
    "CIBLE 0": (0.0, {}), "CIBLE 2": (0.02, {}), "CIBLE 10": (0.10, {}),
    "DETTE ÉLEVÉE, épargne": (0.02, {"nu_H": 2.0, "lambda_H": 0.22}),
    "DETTE ÉLEVÉE, crédit faible": (0.02, {"lv_etoile": 0.1})}


@pytest.fixture(scope="module")
def outil():
    if "critere_15" not in sys.modules:
        spec = importlib.util.spec_from_file_location("critere_15", CHEMIN)
        sys.modules[spec.name] = module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return sys.modules["critere_15"]


def _conf(outil, nom):
    return next(c for c in outil.CONFIGURATIONS if c.nom == nom)


def _posee(outil, arret=None, nb=120, **ecarts):
    """Paire fabriquée : contrôle constant, choc = contrôle × (1 + écart) ; `ecarts` : série → {tour : écart}, prolongé."""
    def series(avec):
        rendu = {}
        for nom in ("y", "p", "C_vol", "I_vol", "glissement"):
            facteur = np.ones(120)
            for tour, x in sorted(ecarts.get(nom, {}).items()) if avec else ():
                facteur[tour - 1:] = 1 + x
            rendu[nom] = facteur[:nb if avec else 120]
        return rendu
    return outil.Paire(*(outil.ft.Trajectoire(120, arret if avec else None, series(avec), frozenset(), 0.0) for avec in (True, False)))


CONFORME = {"y": {3: -0.01}, "p": {3: -0.01}, "C_vol": {2: -0.01}, "I_vol": {2: -0.01}, "glissement": {3: -0.01}}


def _tenus(constats):
    return {p: all(c.tenu for c in constats if c.propriete == p) for p in ("P1", "P2")}


# --- Exigences ----------------------------------------------------------------------


def test_configurations_et_seuils_du_texte(outil):
    assert [c.nom for c in outil.CONFIGURATIONS] == list(REGLAGES)
    for conf in outil.CONFIGURATIONS:
        pi, reglages = REGLAGES[conf.nom]
        assert conf.pi == pi and {nom: x for _, nom, x in conf.reglages} == reglages
    assert outil.ft.PREMIERS_ECARTS == {"y": (2, 3), "C_vol": (2, 3), "I_vol": (2, 2), "p": (2, float("inf"))}
    assert (outil.ft.TOL, outil.FIN, outil.DUREE, outil.PRIX_A, outil.FENETRE_P3, outil.AVANT_P3) == (1e-12, 120, 12, 36, 36, 35)
    assert (outil.ft.P3_PRODUCTION, outil.ft.P3_GLISSEMENT, outil.ft.P3_PLAFOND) == (0.2, 0.1, 4.3)
    assert (outil.DEUX_CRANS, outil.CRAN, outil.TOUR_DU_PIC, outil.TOUR_RESIDUEL) == (0.2, 0.1, 24, 60)
    assert (outil.PAS_D_ADMISSION, outil.SEUIL_D_ADMISSION) == (720, 1e-9)
    assert [outil.A.au_tour(t) for t in (1, 12, 13, 120)] == [0.01, 0.01, 0.0, 0.0] and not outil.A.tenu
    assert [outil.B.au_tour(t) for t in (1, 120)] == [0.01, 0.01] and outil.B.tenu


@pytest.mark.parametrize("propriete", ["P1", "P2"])
@pytest.mark.parametrize("branche", ["(A)", "(B)"])
@pytest.mark.parametrize("nom", REGLAGES)
def test_critere_15(outil, nom, branche, propriete):
    """P1, signe, et P2, délai, sous φ = 1 (critère 15) ; le taux est contrôlé à chaque tour par `trajectoire`."""
    choc = outil.CHOCS[branche]
    lus = [c for c in outil.constats(outil.paire(_conf(outil, nom), 1.0, choc), choc.tenu) if c.propriete == propriete]
    assert len(lus) == {"P1": 2, "P2": 4}[propriete]
    assert all(c.tenu for c in lus), [(c.grandeur, c.fenetre, c.valeur, c.seuil) for c in lus if not c.tenu]


@pytest.mark.parametrize("nom", [nom for nom, (_, reglages) in REGLAGES.items() if reglages])
def test_admission_de_dette_elevee(outil, nom):
    admission = outil.admettre(_conf(outil, nom))
    assert admission.tenue, admission


@pytest.mark.parametrize("branche", ["(A)", "(B)"])
@pytest.mark.parametrize("nom", REGLAGES)
def test_une_hausse_de_taux_reduit_l_investissement_au_tour_2(outil, nom, branche):
    """**Hors critère 15** (demande de `macro`, 31/12/2026 ; P666) : signe du taux réel dans l'investissement. Grandeur :
    100 (I^vol/I^vol_contrôle − 1), en %, contrôle apparié, tour 2, seul tour où I^vol a bougé et où y et P n'ont pas encore bougé ;
    φ = 1. Seul le signe est jugé. Valeurs déjà vues quand le test est écrit : −1,980 % (CIBLE 0), −1,942 % (CIBLE 2 et les deux DETTE
    ÉLEVÉE), −1,802 % (CIBLE 10)."""
    p = outil.paire(_conf(outil, nom), 1.0, outil.CHOCS[branche])
    assert all(abs(p.ecart(serie, 2)) <= 100 * outil.ft.TOL for serie in ("y", "p"))
    assert p.ecart("I_vol", 2) < 0


# --- Les contrôles savent échouer ---------------------------------------------------


def test_choc_non_injecte_refuse(outil, monkeypatch):
    """Levier sourd, puis bloc à taux tenu sourd : la trajectoire est refusée, jamais jugée (M48)."""
    entrees, t78, conf = outil.ft.assemblage.entrees_du_tour, outil.ft.modules().t78, _conf(outil, "CIBLE 2")
    outil.trajectoire.cache_clear()
    with monkeypatch.context() as m:
        m.setattr(outil.ft.assemblage, "entrees_du_tour", lambda ecart_taux: entrees())
        with pytest.raises(outil.ControleNonTenu, match="non injecté au tour 1 "):
            outil.trajectoire(conf, 1.0, outil.A)
    tenu, i_0 = t78.bloc_8_a_taux_tenu, outil.taux_stationnaire(conf, 1.0)
    with monkeypatch.context() as m:
        m.setattr(t78, "bloc_8_a_taux_tenu", lambda taux, neutre: tenu(lambda i_regle: i_0, neutre))
        with pytest.raises(outil.ControleNonTenu, match="non injecté au tour 1,"):
            outil.trajectoire(conf, 1.0, outil.B)
    outil.trajectoire.cache_clear()


def test_choc_prolonge_refuse(outil):
    """Un écart qui dure un tour de trop est vu : (B) lue comme la variante de (A) à taux exogène."""
    conf = _conf(outil, "CIBLE 2")
    with pytest.raises(outil.ControleNonTenu, match="tour 13"):
        outil.exiger_le_taux(outil.A_EXOGENE, outil.trajectoire(conf, 1.0, outil.B), outil.taux_stationnaire(conf, 1.0), "essai")


def test_p1_et_p2_manques_sur_des_chocs_du_moteur(outil):
    """Une baisse de taux manque P1 ; un écart décidé au tour 2 au lieu du tour 1 manque P2, non P1."""
    conf = _conf(outil, "CIBLE 2")
    baisse = _tenus(outil.constats(outil.paire(conf, 1.0, outil.VARIANTES["(A) avec −1 point"]), False))
    tardif = _tenus(outil.constats(outil.paire(conf, 1.0, outil.Choc(((1, 0.0), (2, 1.0), (13, 0.0)))), False))
    assert baisse == {"P1": False, "P2": True} and tardif == {"P1": True, "P2": False}


@pytest.mark.parametrize("tenue", [False, True])
@pytest.mark.parametrize("faute, p1, p2", [
    ({}, True, True), ({"y": {1: -0.01}}, True, False), ({"C_vol": {4: -0.01}}, True, False), ({"I_vol": {3: -0.01}}, True, False),
    ({"p": {1: -0.01}}, True, False), ({"I_vol": {}}, True, False), ({"p": {3: 0.01}}, False, True), ({"p": {3: -0.01, 36: 0.01}}, False, True)])
def test_p1_et_p2_sur_series_posees(outil, faute, p1, p2, tenue):
    assert _tenus(outil.constats(_posee(outil, **{**CONFORME, **faute}), tenue)) == {"P1": p1, "P2": p2}


def test_p1_lit_la_grandeur_propre_a_chaque_branche(outil):
    """(A) lit la production cumulée, (B) le glissement du tour 120 ; un écart nul ne tient pas l'exigence."""
    for nom, lue_en_B in (("y", False), ("glissement", True)):
        p = _posee(outil, **{**CONFORME, nom: {3: 0.01}})
        assert _tenus(outil.constats(p, lue_en_B))["P1"] is False and _tenus(outil.constats(p, not lue_en_B))["P1"] is True
    # Une hausse après le tour 12 n'entre pas dans la production cumulée de (A).
    assert _tenus(outil.constats(_posee(outil, **{**CONFORME, "y": {3: -0.01, 13: 0.5}}), False))["P1"] is True
    assert _tenus(outil.constats(_posee(outil), False)) == _tenus(outil.constats(_posee(outil), True)) == {"P1": False, "P2": False}


@pytest.mark.parametrize("nb, p1_A, lu_P3", [(11, False, False), (35, False, False), (36, True, True), (119, True, True)])
def test_un_arret_fait_manquer_l_exigence_dont_il_coupe_la_fenetre(outil, nb, p1_A, lu_P3):
    p = _posee(outil, arret=outil.ft.ArretMoteur("arrêt posé"), nb=nb, **CONFORME)
    a, b = outil.constats(p, False), outil.constats(p, True)
    assert _tenus(a) == {"P1": p1_A, "P2": False} and _tenus(b) == {"P1": False, "P2": False}
    assert all((c.tenu is not None) is lu_P3 for c in a + b if c.propriete == "P3" and "glissement" not in c.grandeur)
    assert f"tour {nb + 1}" in p.arrets and "arrêt posé" in p.arrets


def test_p3_publie_un_rebond_et_l_ecart_attendu(outil):
    """Maximum de hausse : jugé en valeur absolue, plus forte baisse publiée à côté."""
    y, _ = (c for c in outil.p3(_posee(outil, **{**CONFORME, "y": {3: -0.003, 20: 0.005}}), False))
    assert y.tenu and y.valeur == pytest.approx(0.5) and "rebond (hausse), tour 20" in y.grandeur and "−0,300 %, tour 3" in y.grandeur
    faible = {**CONFORME, "y": {3: -0.0019}, "glissement": {3: -0.0009}}
    assert [c.tenu for c in outil.p3(_posee(outil, **faible), False)] == [False, False]
    assert [c.tenu for c in outil.p3(_posee(outil, y={3: -0.044}), True)] == [False]


def test_critere_19e(outil):
    def lire(rayon, **ecarts):
        return outil.critere_19e(_posee(outil, **{**CONFORME, **ecarts}), rayon)
    assert (lire(0.99).i, lire(0.99).ii) == (True, True) and "signalé" in lire(0.99).iii
    assert lire(0.99, y={3: -0.001}, glissement={13: -0.01}).i is False
    assert lire(0.99, y={3: -0.01, 25: -0.02}).ii is False
    assert "sous le cran" in lire(0.99, y={3: -0.01, 40: 0.0}, glissement={3: -0.01, 40: 0.0}).iii
    assert "sans déclaration" in lire(0.98).iii and "sans arrivée" in lire(1.001).iii


def test_verdict_sans_compensation_ni_configuration_manquante(outil):
    def mesure(conf, phi, **faute):
        p = _posee(outil, **{**CONFORME, **faute})
        return SimpleNamespace(conf=conf, phi=phi, constats={"(A)": outil.constats(p, False), "(B)": outil.constats(p, True)})
    bonnes = [mesure(conf, 1.0) for conf in outil.CONFIGURATIONS]
    assert outil.critere_tenu([*bonnes, mesure(outil.CIBLE_2, 0.0, p={1: 0.01})])  # φ = 0 ne compte pas
    for k, conf in enumerate(outil.CONFIGURATIONS):
        for faute in ({"glissement": {3: 0.01}}, {"y": {1: -0.01}}):  # P1 (B) seul, puis P2
            assert not outil.critere_tenu(bonnes[:k] + [mesure(conf, 1.0, **faute)] + bonnes[k + 1:])
    with pytest.raises(ValueError, match="cinq configurations"):
        outil.critere_tenu(bonnes[:4])
    with pytest.raises(ValueError, match="aucun verdict sous φ = 0"):
        outil.tenue(mesure(outil.CIBLE_2, 0.0), "(A)", "P1")
    inverse = outil.p1(_posee(outil, **{**CONFORME, "p": {3: 0.01}}), False)[1]
    assert outil._verdict(inverse, 0.0) == "sans verdict ; signe inversé" and outil._verdict(inverse, 1.0) == "non tenu"


def test_production_cumulee_rapport_des_sommes(outil):
    """Contrôle non constant : 100 (Σy/Σy_contrôle − 1), non la moyenne des écarts mensuels, qui vaudrait −5 %."""
    choc, controle = (outil.ft.Trajectoire(2, None, {"y": np.array(y)}, frozenset(), 0.0) for y in ([0.9, 3.0], [1.0, 3.0]))
    assert outil.Paire(choc, controle).cumul("y", 2) == pytest.approx(-2.5, rel=1e-12)


@pytest.mark.parametrize("phi", [1.0, 0.0])
@pytest.mark.parametrize("branche", ["(A)", "(B)"])
def test_controle_apparie(outil, branche, phi):
    """Contrôle de même configuration, de même φ, de même règle, sans choc. L'appariement se lit sur la trajectoire elle-même :
    à l'état résolu la couverture des intérêts est nulle, et les séries des contrôles des deux φ sont égales à l'arrondi près."""
    conf, choc = _conf(outil, "CIBLE 2"), outil.CHOCS[branche]
    p = outil.paire(conf, phi, choc)
    assert p.choc is outil.trajectoire(conf, phi, choc)
    assert p.controle is outil.trajectoire(conf, phi, outil.Choc(((1, 0.0),), choc.tenu))


@pytest.mark.parametrize("decalage, admise", [(1e-7, False), (1e-12, True)])
def test_admission_mesure_l_ecart_a_l_etat_resolu(outil, monkeypatch, decalage, admise):
    """r̂* d'ouverture décalé de sa valeur résolue ; rayons posés, la linéarisation exigeant le point fixe."""
    conf = _conf(outil, "DETTE ÉLEVÉE, épargne")
    resolu = outil.resoudre(conf, 1.0)
    decale = replace(resolu, etat=replace(resolu.etat, r_hat_etoile=resolu.etat.r_hat_etoile + decalage))
    monkeypatch.setattr(outil, "resoudre", lambda conf, phi: decale)
    monkeypatch.setattr(outil, "rayons", lambda conf, phi: {"hausse": 0.99, "baisse": 0.99})
    admission = outil.admettre(conf)
    assert admission.pas == 720 and admission.tenue is admise, admission


def test_admission_refusee(outil):
    """Chaque clause de l'admission peut manquer, et un seul manque arrête l'outil avant tout choc."""
    bonne = outil.Admission(720, "", 1e-13, "B1", {"hausse": 0.99, "baisse": 0.99})
    conf = _conf(outil, "DETTE ÉLEVÉE, épargne")
    outil.exiger_l_admission([conf], [bonne])
    for faute in ({"pas": 719}, {"pire": 2e-9}, {"rayons": {"hausse": 0.99, "baisse": 1.001}}):
        with pytest.raises(outil.ControleNonTenu, match="non admise"):
            outil.exiger_l_admission([conf], [replace(bonne, **faute)])

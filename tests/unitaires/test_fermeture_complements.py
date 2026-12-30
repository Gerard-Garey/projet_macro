"""Tests de l'outil `outils/fermeture_complements.py` (#317), en propriétés : aucune valeur mesurée d'une option n'est figée.
Les désinflations complètes et la grille de λ_e, longues, ne sont exécutées que par l'outil."""

import hashlib
import importlib.util
import math
import re
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

RACINE = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def outil():
    nom = "fermeture_complements"
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


def _etat(t, pi_etoile):
    return SimpleNamespace(t=t, pi_etoile=pi_etoile)


def test_dette_visee_du_pas(outil):
    """Immédiate : b̄ de la cible lue ; constante : b̄(2 %) ; graduelle : la récurrence pas à pas ; toutes
    trois valent b̄(2 %) sans choc de cible."""
    depart, visee = outil.fb.dette_visee(0.02), outil.fb.dette_visee(0.01)
    assert outil.dette_visee_du_pas(None)(_etat(0, 0.01)) == visee < depart
    assert outil.dette_visee_du_pas(outil.CONSTANTE)(_etat(50, 0.01)) == depart
    for vitesse in outil.VITESSES_DE_B_BAR:
        b, regle = depart, outil.dette_visee_du_pas(vitesse)
        for t in range(40):
            b += vitesse / 12 * (visee - b)
            assert regle(_etat(t, 0.01)) == pytest.approx(b, rel=1e-14)
    for regime in (None, outil.CONSTANTE, 0.2):
        assert outil.dette_visee_du_pas(regime)(_etat(7, 0.02)) == depart


def test_exemplaire_de_l_option(outil):
    """Statu quo : mêmes trajectoires au bit que l'outil d'origine à η_D = 0, qui garde sa construction ; Dette-2 s'en écarte, et le
    choc abaisse b̄ dans la seule trajectoire choquée : l'impôt y est plus lourd qu'à b̄ constante."""
    rs = outil.ft.modules().rs
    origine = rs.construire
    trajectoires = {}
    for nom, regime in (("Statu quo", None), ("Dette-2", None), ("Dette-2", outil.CONSTANTE)):
        module = outil.ratio_de_l_option(nom, regime)
        trajectoires[nom, regime] = module.paire(module.construire(0.02), 60)
    assert rs.construire is origine
    temoin = rs.paire(rs.construire(0.02, outil.fb.TABLE_DU_STATU_QUO), 60)
    for a, b in zip(trajectoires["Statu quo", None], temoin, strict=True):
        assert np.array_equal(a.y, b.y) and np.array_equal(a.prix, b.prix)
    immediate, constante = trajectoires["Dette-2", None], trajectoires["Dette-2", outil.CONSTANTE]
    assert np.array_equal(immediate[1].y, constante[1].y)
    assert immediate[0].y[:24].sum() < constante[0].y[:24].sum() != temoin[0].y[:24].sum()


def test_controle_d_arret_sur_les_valeurs_publiees(outil, monkeypatch):
    """Les valeurs du statu quo de la fiche (η_D = 0, d'avant #340) sont figées dans l'outil et ne suivent pas les
    republications de `ratio_de_sacrifice.py` ; un écart, ou un contrôle manqué, arrête."""
    assert outil.SR_PUBLIES == {"C": "2,8748", "D": "2,8346", "SR_U": "2,58", "SR_Y": "2,86"}
    assert float(outil.SR_PUBLIES["C"].replace(",", ".")) == round(dict(outil.COURBE_DU_STATU_QUO)[2.5], 4)
    rs = outil.ft.modules().rs
    assert [lam for lam, _ in outil.COURBE_DU_STATU_QUO] == [*rs.GRILLE, *rs.GRILLE_MONOTONIE]

    def desinflation(nom, regime=None):
        m = SimpleNamespace(ball=SimpleNamespace(valeur=valeur), ball_d=SimpleNamespace(valeur=lecture_d), sr_u=2.577,
                            sr_y=2.8632)
        return m, [("R3", tenu)], r2
    monkeypatch.setattr(outil, "desinflation", desinflation)
    for valeur, lecture_d, tenu, r2, attendu in (
            (2.8748, 2.8346, True, "tenu", True), (2.8750, 2.8346, True, "tenu", False),
            (2.8748, 2.8348, True, "tenu", False), (2.8748, 2.8346, False, "tenu", False),
            (2.8748, 2.8346, True, "manqué", False)):
        if attendu:
            outil.controler()
        else:
            with pytest.raises(outil.ft.ControleNonTenu):
                outil.controler()


@pytest.mark.parametrize("pi", [0.02, 0.10])
def test_controle_sur_le_sentier_a_la_cible_demandee(outil, pi):
    """Le cadre de l'option est celui de la cible demandée : sans choc, « Taux » reste sur le sentier. Une norme ϱ̄_D prise à
    une autre cible l'en écarterait."""
    module = outil.ratio_de_l_option("Taux")
    t = module.trajectoire(module.construire(pi), 24, 0.0)
    assert t.arret is None and np.max(np.abs(t.pi_e - pi)) <= 1e-12 and np.max(np.abs(t.U - t.U[0])) <= 1e-12


def test_controles_manques_affiches(outil, monkeypatch):
    """Un contrôle manqué est nommé dans la ligne publiée, R2 compris, à côté des chiffres."""
    ball = SimpleNamespace(valeur=3.0, t_c=94, denominateur=1.1)
    m = SimpleNamespace(H=720, ball=ball, ball_b=ball, ball_d=ball, sr_y=2.9, sr_u=2.5,
                        choc=SimpleNamespace(y=np.full(720, 0.99)), controle=SimpleNamespace(y=np.ones(720)))
    constats = [("R0 : dérive", True), ("R3 : arrivée", True)]
    monkeypatch.setattr(outil, "desinflation", lambda nom, regime=None: (m, constats, "manqué"))
    ligne = outil._ligne_de_desinflation("Dette-2", None, "b̄(π*)")
    assert len(ligne) == len(outil.ENTETES_DE_DESINFLATION) and ligne[-2:] == ("manqué", "tous tenus")
    constats[1] = ("R3 : arrivée", False)
    assert outil._ligne_de_desinflation("Dette-2", None, "b̄(π*)")[-1] == "R3 : arrivée"


def test_production_perdue(outil):
    y = np.ones(720)
    y[4:16], y[130:] = math.exp(-0.01), math.exp(-0.5)
    creux, tour, perdue = outil.production(SimpleNamespace(choc=SimpleNamespace(y=np.where(
        np.arange(720) == 9, math.exp(-0.02), y)[:130]), controle=SimpleNamespace(y=np.ones(130))))
    assert (creux, tour) == (pytest.approx(-2.0), 10) and perdue == pytest.approx((11 * 1.0 + 2.0) / 12)
    for dernier, attendue in ((120, 0.25), (121, 0.0)):  # le tour 120 compte, le tour 121 non
        y = np.where(np.arange(720) == dernier - 1, math.exp(-0.03), 1.0)
        m = SimpleNamespace(choc=SimpleNamespace(y=y), controle=SimpleNamespace(y=np.ones(720)))
        assert outil.production(m)[2] == pytest.approx(attendue)


def test_points_de_la_courbe(outil, monkeypatch):
    """Un contrôle manqué ou un refus typé à un point de la grille le rend non concluant, avec son motif ; toute autre
    exception remonte."""
    lin = outil.ft.modules().lin

    class Refus(Exception):
        pass

    def point(lam):
        if lam in refus:
            raise refus[lam]
        return {"ball": SimpleNamespace(valeur=3.0 - lam, t_c=94), "controles": [("R1 : somme", lam != 0.3), ("R3", True)]}
    module = SimpleNamespace(GRILLE=(0.2, 0.3, 0.4), GRILLE_MONOTONIE=(5.0,), point_de_grille=point, MesureRefusee=Refus)
    monkeypatch.setattr(outil, "ratio_de_l_option", lambda nom: module)
    refus = {0.4: Refus("plateau absent"), 5.0: lin.RacineNonAttribuable("quasi double")}
    outil.courbe.cache_clear()
    a, b, c, d = outil.courbe("Dette-2")
    assert a == (0.2, 2.8, "", 95) and b == (0.3, 2.7, "R1 : somme", 95)
    assert math.isnan(c.valeur) and (c.motif, d.motif) == ("Refus : plateau absent", "RacineNonAttribuable : quasi double")
    refus = {0.2: ZeroDivisionError()}
    outil.courbe.cache_clear()
    with pytest.raises(ZeroDivisionError):
        outil.courbe("Dette-2")
    outil.courbe.cache_clear()


def test_regle_C3(outil):
    """La règle est celle de l'outil d'origine ; un point non concluant, une remontée ou un λ_e au-delà de 4 ne rendent
    aucune valeur, et disent pourquoi."""
    rs = outil.ft.modules().rs
    points = [outil.Point(lam, valeur, "", 100) for lam, valeur in outil.COURBE_DU_STATU_QUO]

    def lire(modifier):
        return outil.lecture_de_la_regle(rs, [modifier(p) for p in points])
    assert lire(lambda p: p) == ("2,5", "concluant")
    assert lire(lambda p: p._replace(motif="R3") if p.lam == 3.0 else p) == ("—", "non concluant, λ_e = 3,0 : R3")
    valeur, lecture = lire(lambda p: p._replace(valeur=-0.1, creux=17) if p.lam == 0.2 else p)
    assert valeur == "—" and lecture == (
        "non concluant, la courbe remonte à λ_e = 0,3 ; premier creux d'inflation admis par la lecture C : tour 17 à "
        "λ_e = 0,2 ; tour 100 à λ_e = 0,3")
    rien = ("—", "aucun point de la grille ne tient la borne")
    assert lire(lambda p: p._replace(valeur=p.valeur + 5)) == rien
    assert lire(lambda p: p._replace(valeur=p.valeur + (0.6 if p.lam <= 4 else 0))) == rien  # seul M tient la borne


def test_hypotheses_du_critere_1(outil):
    """La lettre redonne l'exigence 1 (a) ; retirer une condition n'enlève aucun cas, un plancher n'en ajoute aucun, et le plus
    haut plancher est le plus sévère."""
    fb = outil.fb
    for nom in ("Statu quo", "Dette-2"):
        conf = outil.configuration(nom)
        lettre, sans, zero, bas = (set(outil.cas_tenus(conf, admise)) for _, admise in outil.HYPOTHESES)
        assert lettre == {cas for cas, tenu in fb.tenu_1a(conf).items() if tenu}
        assert lettre <= sans and zero <= bas <= lettre


@pytest.mark.parametrize(("violees", "poles", "r", "d_rho", "admise"), [
    (("B", "B_Bk"), (), 0.0, 0.0, True), (("B", "autre"), (), 0.0, 0.0, False), ((), (0.5,), 0.0, 0.0, False),
    (("B",), (), -0.06, 0.0, False), (("B",), (), 0.0, 0.11, False)])
def test_sans_les_conditions_des_titres(outil, monkeypatch, violees, poles, r, d_rho, admise):
    """Seules B ≥ 0 et B_Bk ≥ 0 sont levées : une autre condition violée derrière elles refuse encore."""
    monkeypatch.setattr(outil.fb.resolveur, "relever_conditions", lambda etat: [
        SimpleNamespace(identifiant=x) for x in violees])
    a = SimpleNamespace(solution=SimpleNamespace(r=r, etat=SimpleNamespace(d_rho=d_rho)), poles=poles)
    assert outil.admise_sans_titres(a) is admise
    assert not outil.admise_sans_titres(SimpleNamespace(solution=None, poles=()))


def test_titres_negatifs_hors_de_l_etat_stationnaire(outil):
    """Appui du texte publié : à B < 0, les règles du socle rejouées une fois ne redonnent pas la forme fermée ; à B > 0, si.
    La sortie le dit, et ne réserve « l'arrivée ne change pas » qu'au plancher."""
    fb = outil.fb
    for nom in ("Dette-2", "Dette-2 + Taux"):
        negatif, positif = (fb.a_l_effort(outil.configuration(nom), 0.0, "theta_G", E).solution for E in (-3.0, -1.0))
        assert negatif.etat.B < 0 < positif.etat.B
        assert fb._residu_du_socle(negatif.etat, negatif.par) > 1e-4
        assert fb._residu_du_socle(positif.etat, positif.par) <= fb.TOL
    paragraphes = outil._critere_1_autrement().split("\n\n")
    titres, = (p for p in paragraphes if p.startswith("Sans B < 0"))
    assert "pas exactement un état stationnaire des règles" in titres and "ces cas restent manqués" in titres
    assert "#148" in titres and "ne change pas" not in titres
    plancher, = (p for p in paragraphes if "l'arrivée ne change pas" in p)
    assert plancher.startswith("Plancher de i_CB")


def test_plancher_du_taux(outil):
    def admise(i_CB, plancher, manque=None):
        a = SimpleNamespace(manque=manque, solution=SimpleNamespace(etat=SimpleNamespace(i_CB=i_CB)))
        return outil.admise_sous_plancher(a, plancher)
    assert outil.PLANCHERS == (0.0, -0.0075)
    assert [admise(*x) for x in ((0.0, 0.0), (-1e-6, 0.0), (-0.0074, -0.0075), (-0.0076, -0.0075), (0.05, 0.0, "B < 0"))] == [
        True, False, True, False, False]


@pytest.mark.parametrize(("critere", "tenue", "nomme"), [("P1", False, "P1 sur la branche (A)"),
                                                         ("P2", True, "P2 sur la branche (B)")])
def test_R_non_lu_est_dit(outil, monkeypatch, critere, tenue, nomme):
    """Un critère manqué sur une seule branche : R n'est pas lu, et la branche fautive est la bonne."""
    origine = outil.ft.copie_neuve

    def copie(module, suffixe):
        m = origine(module, suffixe)
        lire = m.critere_15
        m.critere_15 = lambda essai, t: replace(lire(essai, t), **{critere: False}) if t == tenue else lire(essai, t)
        return m
    monkeypatch.setattr(outil.ft, "copie_neuve", copie)
    outil.poids_sous_la_regle.cache_clear()
    assert outil.poids_sous_la_regle("Statu quo", 0.5, 0.25)[1:] == (False, nomme)
    outil.poids_sous_la_regle.cache_clear()


def test_R_non_lu_est_affiche(outil, monkeypatch):
    """Tableau du statu quo et tableau de « Taux » : la mention suit chaque réglage, et lui seul."""
    def poids(nom, a_pi, a_I):
        lu = (a_pi, a_I) != (1.45, 1.0)
        return (-0.3, 1.5, 0.2), lu, "" if lu else "P1 sur la branche (A)"
    monkeypatch.setattr(outil, "poids_sous_la_regle", poids)
    lignes = [ligne for ligne in outil._regle_de_taux().splitlines() if ligne.startswith("| ")]
    assert sum(ligne.count("0,200 (non lu)") for ligne in lignes) == 1
    assert [ligne.split("|")[-2].strip() for ligne in lignes[-2:]] == ["lu", "non lu : P1 sur la branche (A) manqué"]


def test_publication(outil, capsys):
    """Sortie intacte, et son empreinte brute seule sur la sortie d'erreur."""
    outil.ft.publier("é\n")
    sortie, erreur = capsys.readouterr()
    assert sortie == "é\n" and erreur == f"SHA-256 de la sortie : {hashlib.sha256('é\n'.encode()).hexdigest()}\n"


def test_poids_sous_la_regle(outil):
    """Gains en vigueur : R publié du statu quo, 0,18 ; d'autres gains déplacent A et B sans toucher à l'outil partagé."""
    ft = outil.ft
    avant = ft.branche
    (a, b, r), lu, manquees = outil.poids_sous_la_regle("Statu quo", 0.5, 0.25)
    assert lu and manquees == "" and r == abs(a) / abs(b) and round(r, 2) == 0.18
    autre = outil.poids_sous_la_regle("Statu quo", 1.45, 1.0)
    assert autre[0][:2] != (a, b) and ft.branche is avant
    # Un a_π plus fort, à a_I inchangé, amortit l'effet de la dépense de plus de 5 % : les deux gains ne sont pas échangés.
    assert abs(outil.poids_sous_la_regle("Statu quo", 1.45, 0.25)[0][1]) < 0.95 * abs(b)


def test_sections_rapides(outil):
    """Colonnes régulières, ni valeur non finie ni zéro négatif ; la sortie rappelle qu'elle est sans verdict."""
    sortie = outil._critere_1_autrement()
    assert not re.search(r"\b(nan|inf)\b", sortie) and "tenue" not in sortie and "manquée" not in sortie
    for bloc in sortie.split("\n\n"):
        assert len({ligne.count("|") for ligne in bloc.splitlines() if ligne.startswith("|")}) <= 1
    assert [f.__name__ for f in outil.SECTIONS] == [
        "_desinflation", "_lambda_e", "_dette_visee_lente", "_critere_1_autrement", "_regle_de_taux"]

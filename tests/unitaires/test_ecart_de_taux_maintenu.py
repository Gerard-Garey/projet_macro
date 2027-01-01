"""Tests de l'outil `outils/ecart_de_taux_maintenu.py` (#56) : valeurs citées par la spécification, contrôle du taux tenu.

Les parcours longs sont échantillonnés : sous φ = 1, l'arrivée est lue au tour 3 000 et non 6 000, à π* = 2 % seulement. Fautes non
détectées, déclarées : un défaut commun au choc et à son contrôle ; une erreur propre à π* = 0 %, ou à π* = 10 % sous φ = 1.

Valeurs encore publiées, déplacées par le rappel de dette (#338) : en échec attendu, avec la mesure (`tests/republication.py`)."""

import pytest
import republication as rep

PERIMEE = rep.marque("#338", "valeur d'avant le rappel de dette")


@pytest.fixture(scope="module")
def outil(charger_outil):
    return charger_outil("ecart_de_taux_maintenu")


def test_configurations(outil):
    assert [c.pi for c in outil.CONFIGURATIONS] == [0.0, 0.02, 0.10] and not any(c.reglages for c in outil.CONFIGURATIONS)


def test_l_ecart_maintenu_s_efface_sous_couverture(outil):
    """φ = 1, π* = 2 % : le taux et l'inflation reviennent au contrôle, le niveau des prix reste plus bas."""
    m = outil.maintien(outil.CIBLE_2, 1.0, 3000)
    taux, glissement, prix = m["tours"][3000]
    assert m["pas"] == 3000 and m["arrets"] == ""
    assert abs(taux) < 1e-3 and abs(glissement) < 1e-3 and prix == pytest.approx(-3.85, abs=0.005)


@PERIMEE
def test_hausse_effective_au_tour_12(outil):
    lu = outil.maintien(outil.CIBLE_2, 1.0, 12)["tours"][12][0]
    rep.comparer(lu, publie=pytest.approx(0.516, abs=5e-4), mesure=pytest.approx(0.514, abs=5e-4))


@PERIMEE
def test_l_ecart_maintenu_sans_couverture(outil):
    """φ = 0. Publié : à 2 %, la hausse effective du taux grandit, puis le moteur s'arrête au pas 2 815 ; à 10 %, il s'arrête au
    pas 588. Avec le rappel de dette : à 2 %, elle s'efface et aucun arrêt n'a lieu en 2 900 pas ; à 10 %, arrêt au pas 962."""
    m, a_10 = outil.maintien(outil.CIBLE_2, 0.0, 2900), outil.maintien(outil.CONFIGURATIONS[2], 0.0, 1000)["pas"]
    assert (m["tours"][2900] == (None,) * 3) == bool(m["arrets"]) == (m["pas"] < 2900)
    rep.comparer(([m["tours"][t][0] for t in (120, 1200)], m["pas"], a_10), publie=(pytest.approx([0.66, 1.18], abs=0.005), 2815, 588),
                 mesure=(pytest.approx([0.52, -0.09], abs=0.005), 2900, 962))


@PERIMEE
def test_plus_bas_taux(outil):
    lus = [outil.plus_bas_taux(x) for x in outil.RETRAITS.values()]
    assert [tour for _, tour in lus] == [15, 63, 123, 243, 15]
    rep.comparer([x for x, _ in lus], publie=pytest.approx([0.62, 0.71, 0.33, -0.31, -3.38], abs=0.005),
                 mesure=pytest.approx([0.603, 0.589, 0.115, -0.568, -3.397], abs=0.0006))


@PERIMEE
def test_taux_tenu_en_niveau(outil):
    lu = outil.comparaison_du_niveau()
    derive = outil.derive_du_taux_neutre()
    assert lu["niveau"][3][1] == 134 and lu["écart"][3][0] == pytest.approx(2.98, abs=0.005)
    rep.comparer((lu["niveau"][:3], lu["écart"][:2], lu["niveau"][3][0], derive),
                 publie=(pytest.approx((4.02, 1.34, -0.44), abs=0.005), pytest.approx((3.35, 2.34), abs=0.0051), pytest.approx(4.52, abs=0.005),
                         pytest.approx(-36.0, abs=0.5)),
                 mesure=(pytest.approx((4.02, 1.099, -0.621), abs=6e-4), pytest.approx((3.294, 2.292), abs=6e-4), pytest.approx(4.702, abs=6e-4),
                         pytest.approx(-50.26, abs=0.01)))


def test_l_ecart_maintenu_sans_couverture_a_dette_elevee(outil):
    """φ = 0, π* = 2 %, configurations DETTE ÉLEVÉE : la hausse effective du taux grandit, l'effet sur l'inflation s'inverse et le moteur
    s'arrête avant 1 200 tours ; à la dette de référence, l'écart finit par s'effacer (test précédent)."""
    assert [c.nom for c in outil.DETTE_ELEVEE] == ["DETTE ÉLEVÉE, épargne", "DETTE ÉLEVÉE, crédit faible"]
    for conf, arret in zip(outil.DETTE_ELEVEE, (1041, 663)):
        m = outil.maintien(conf, 0.0, outil.TOURS_DETTE_ELEVEE)
        (taux_12, glissement_12, _), (taux_120, glissement_120, _) = m["tours"][12], m["tours"][120]
        assert conf.pi == 0.02 and 0.0 < taux_12 < taux_120 and glissement_12 < 0.0 < glissement_120
        assert m["pas"] == arret and "choc : arrêt" in m["arrets"]


def test_un_taux_non_tenu_est_refuse(outil, monkeypatch):
    """Un bloc qui suit la règle au lieu du niveau : rien n'est mesuré (M48)."""
    t78 = outil.ft.modules().t78
    reel = t78.bloc_8_a_taux_tenu
    monkeypatch.setattr(t78, "bloc_8_a_taux_tenu", lambda taux, neutre: reel(lambda i_regle: i_regle, neutre))
    with pytest.raises(outil.ControleNonTenu, match="taux tenu en niveau : .* au tour 1,"):
        outil.en_niveau(3, 3)


@PERIMEE
def test_plein_emploi(outil):
    lus = [outil.plein_emploi(x) for x in outil.EMPLOI.values()]
    assert [tours for tours, _ in lus] == [[66, 67, 68, 69], list(range(17, 25)), [], []]
    rep.comparer([x for _, x in lus], publie=pytest.approx([0.42, 4.88, 0.0, 0.0], abs=0.005),
                 mesure=pytest.approx([0.398, 4.833, 0.0, 0.0], abs=6e-4))


def test_suites_de_tours(outil):
    assert outil._suites([3, 5, 6, 7, 9]) == "3 ; 5 à 7 ; 9" and outil._suites([]) == "aucun"

"""Tests de l'outil `outils/mesures_de_linearisation.py` (#267, rang 2 bis de la ligne 16 bis).

Propriétés énoncées (cahier de `macro` du rang 1c, § 4 ; avis sur ρ_b de la consultation Fable) :

- période d'une matrice rotation-homothétie connue, augmentée de modes réels et d'une seconde paire
  hors de la production, identifiée à 1e−12, part de production 1, invariante par mise à l'échelle
  diagonale ; seuils d'attribution 0,5, 0,25 et 0,1 ; ordre du verdict de la ligne 4 ;
- gain statique : somme des trois partielles égale à dθ_G/dr̄ (`sensibilite_fermeture`) ; ∂θ_G/∂r̂*
  égal au bit à `_derivee_norme_tenue` à π̄ = 2 % ; dθ_G/dr̄ indépendant de ζ (Δϱ = 0 le long de
  dθ_G/dr̄, § 1.2) ; seuil de signe 100 × l'erreur et ordre du verdict ;
- composition à prix figé (T1, π̄ = 2 %, P-4a) : 1 − λ_N/n_a présente à 1e−8 en régime de baisse, 1 − λ_w/n_a
  dans les deux régimes, bloc {W, IN, μ̃} isolé, sans continuum ; contrôle de composition de P-4a refusant
  une composition sans l'option de P-4a ; diagnostic de P-4b en 1/h, déclenché par le seul contrôle
  1 − λ_N/n_a (attribut `controle`, #274) ; lignes de
  r̂* et π^e nulles hors d'elles-mêmes ; refus d'un paramètre du sentier ; ligne 4 (période de la paire
  attribuée dans [36 ; 96] tours, deux régimes, trois pas) en échec attendu, défaut connu #272 ;
- ρ_b : u = 0 rend ρ_c de S1 au bit ; colonne R_12 de J_C nulle ; contrôles de l'avis tenus ;
- pied : empreinte normalisée insensible aux seules durées des lignes « Durée » ; codes de sortie ;
- empreinte normalisée de R277-3 (#277) : résidus lus sur LAPACK absorbés, lectures, seuils, verdicts
  et distance de hausse bruts, jetons intacts, deux exécutions et une exécution perturbée de
  (1 + 1e−12) de même empreinte normalisée, `normaliser_lapack` sans effet sur la sortie.
"""

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest

RACINE = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def outil():
    nom = "mesures_de_linearisation"
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / f"{nom}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[nom] = module
        spec.loader.exec_module(module)
    return sys.modules[nom]


# --------------------------------------------------------------------------
# Attribution et période (matrices connues)
# --------------------------------------------------------------------------


def _rotation(r, theta):
    return r * np.array([[math.cos(theta), -math.sin(theta)], [math.sin(theta), math.cos(theta)]])


NOMS = ("v_e", "IN_vol", "W", "U", "D_H", "K")


def _matrice_connue(r=0.9, theta=2 * math.pi / 60.0):
    """Paire r e^{±iθ} sur (v_e, IN_vol), seconde paire 0,5 e^{±i 0,8} sur (W, U), modes réels sur
    D_H et K."""
    jac = np.zeros((6, 6))
    jac[:2, :2] = _rotation(r, theta)
    jac[2:4, 2:4] = _rotation(0.5, 0.8)
    jac[4, 4], jac[5, 5] = 0.95, -0.3
    return jac


def test_periode_d_une_rotation_homothetie_identifiee(outil):
    r, theta = 0.9, 2 * math.pi / 60.0
    for echelle in (np.ones(6), np.array([1e3, 2.0, 1e-2, 5.0, 7e4, 0.3])):
        jac = _matrice_connue(r, theta)
        semblable = jac * echelle[None, :] / echelle[:, None]  # S⁻¹ J S, comme l'outil de S1
        valeurs, parts = outil.parts_de_participation(semblable, NOMS, outil.COORDONNEES_PRODUCTION)
        a = outil.attribuer(outil.paires_complexes(valeurs, parts, 1e-12))
        assert a.statut == "attribuée"
        assert abs(a.paire.periode - 60.0) <= 1e-12 * 60.0
        assert abs(a.paire.module - r) <= 1e-12
        assert abs(a.paire.part - 1.0) <= 1e-12 and abs(a.seconde.part) <= 1e-12
        assert outil.cote_des_bornes(a.paire) == ("dans", True)


@pytest.mark.parametrize("parts, statut", [
    ((), "aucun cycle"),
    ((0.24, 0.1), "aucun cycle"),
    ((0.30, 0.0), "ambiguë"),
    ((0.49, 0.0), "ambiguë"),
    ((0.60, 0.55), "ambiguë"),
    ((0.55, 0.40), "attribuée"),
    ((0.55, 0.46), "ambiguë"),
    ((0.50,), "attribuée"),
])
def test_seuils_d_attribution(outil, parts, statut):
    paires = tuple(outil.Paire(complex(0.9, 0.1 * (k + 1)), p) for k, p in enumerate(parts))
    assert outil.attribuer(paires).statut == statut


def test_cote_des_bornes(outil):
    def paire(module, periode):
        return outil.Paire(module * complex(math.cos(2 * math.pi / periode), math.sin(2 * math.pi / periode)), 1.0)

    assert outil.cote_des_bornes(paire(0.9, 36.0)) == ("dans", True)
    assert outil.cote_des_bornes(paire(0.9, 30.0)) == ("sous", True)
    assert outil.cote_des_bornes(paire(0.9, 111.0)) == ("au-dessus", True)
    assert outil.cote_des_bornes(paire(1.01, 60.0)) == ("dans", False)


def _lecture(outil, pas, statut, paire, continuums=()):
    attribution = outil.Attribution(statut, paire, None)
    regime = outil.RegimePrixFige(0.9, np.array([]), (paire,) if paire else (), attribution, 0.0, 0.0,
                                  continuums, 0.0, 0.0)
    return outil.LecturePrixFige(0.02, pas, (), 0.0, 0.0, (), 0.7, {"hausse": regime, "baisse": regime},
                                 0.985)


def test_ordre_du_verdict_de_la_periode(outil):
    dans = outil.Paire(0.9 * complex(math.cos(2 * math.pi / 60), math.sin(2 * math.pi / 60)), 0.8)
    hors = outil.Paire(0.9 * complex(math.cos(2 * math.pi / 120), math.sin(2 * math.pi / 120)), 0.8)
    tenu = [_lecture(outil, h, "attribuée", dans) for h in outil.PAS_DE_LA_PERIODE]
    assert outil.verdict_periode(tenu) == "tenu"
    assert outil.verdict_periode([_lecture(outil, h, "attribuée", hors)
                                  for h in outil.PAS_DE_LA_PERIODE]).startswith("non tenu")
    assert outil.verdict_periode([_lecture(outil, h, "aucun cycle", None)
                                  for h in outil.PAS_DE_LA_PERIODE]).startswith("non tenu (aucun cycle")
    change = tenu[:2] + [_lecture(outil, 1e-7, "ambiguë", dans)]
    assert outil.verdict_periode(change).startswith("non déterminant (attribution changée")
    cote = tenu[:2] + [_lecture(outil, 1e-7, "attribuée", hors)]
    assert outil.verdict_periode(cote).startswith("non déterminant")
    continuum = outil.Continuum(complex(1.0, 0.0), "W +1", "W +1")
    arret = [_lecture(outil, h, "attribuée", dans, (continuum,)) for h in outil.PAS_DE_LA_PERIODE]
    assert outil.verdict_periode(arret).startswith("arrêt")


# --------------------------------------------------------------------------
# Gain statique
# --------------------------------------------------------------------------


def test_somme_des_partielles_et_concordance_au_script(outil):
    g = outil.gain_statique(0.02, 8.0, 1.0)
    assert g.refus is None
    assert g.somme_tenue, (g.ecart_de_somme, g.tolerance_de_somme)
    assert outil.concordance_au_script(g)
    assert g.g0 == -g.d_r_hat and g.g0_par_i_cb == g.g0 / 1.02


def test_d_theta_d_rbar_independant_de_zeta(outil):
    """Le long de dθ_G/dr̄, Δϱ = 0 : ζ n'y entre pas (§ 1.2) ; G₀, lui, en dépend."""
    a, b = outil.gain_statique(0.02, 4.0, 1.0), outil.gain_statique(0.02, 16.0, 1.0)
    assert abs(a.d_total[0] - b.d_total[0]) <= 10 * (a.d_total[1] + b.d_total[1])
    assert abs(a.g0 - b.g0) > 100 * (a.erreur + b.erreur)


def _gain(outil, g0, erreur, refus=None):
    nan = (math.nan, math.nan)
    return outil.GainStatique(0.02, 8.0, 1.0, g0, erreur, -g0, nan, nan, nan, math.nan, refus)


def test_verdict_complet_du_gain_statique(outil):
    """Constats m1 et m2 : le refus garde son libellé ; la concordance est bloquante ; la décomposition
    en défaut ne masque pas un « non tenu »."""
    neg, pos = _gain(outil, -0.3, 1e-8), _gain(outil, 0.3, 1e-8)  # décomposition NaN : non tenue
    refus = _gain(outil, math.nan, math.nan, "HorsDomaine : D1")
    assert outil.verdict_g0_complet([neg, refus], [True]).startswith("non déterminant (refus")
    assert outil.verdict_g0_complet([neg, pos], [True]) == "non tenu"
    assert outil.verdict_g0_complet([neg, pos], [False]).startswith("non déterminant (concordance")
    assert outil.verdict_g0_complet([neg], [True]).startswith("non déterminant (contrôle de la décomposition")


def test_signe_et_verdict_du_gain_statique(outil):
    neg, pos = _gain(outil, -0.3, 1e-8), _gain(outil, 0.3, 1e-8)
    faible = _gain(outil, -1e-6, 1e-8)  # |G₀| = 100 × l'erreur : non établi (inégalité stricte)
    refus = _gain(outil, math.nan, math.nan, "HorsDomaine : D1")
    assert [outil.signe_etabli(g) for g in (neg, pos, faible, refus)] == [
        "négatif", "positif", "non établi", "refus"]
    assert outil.verdict_g0([neg, neg]) == "tenu"
    assert outil.verdict_g0([neg, pos, faible]) == "non tenu"
    assert outil.verdict_g0([neg, faible]).startswith("non déterminant (signe")
    assert outil.verdict_g0([pos, refus]).startswith("non déterminant (refus")


# --------------------------------------------------------------------------
# Composition à prix figé
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def branche_prix_fige(outil):
    return outil.construire_prix_fige(outil.PI_VERDICT)


@pytest.fixture(scope="module")
def prix_fige(outil, branche_prix_fige):
    return outil.lire_prix_fige(branche_prix_fige)


def test_valeur_propre_decouplee_de_l_emploi_presente(prix_fige):
    """1 − λ_N/n_a = 0,70833 en régime de baisse, à 1e−8 (spécification, `sec:travail-conditions`)."""
    assert abs(prix_fige.lambda_N_connu - (1.0 - 3.5 / 12.0)) <= 1e-15
    assert prix_fige.regimes["baisse"].ecart_lambda_N <= 1e-8
    assert prix_fige.regimes["hausse"].ecart_lambda_N > 1e-3


def test_exclusion_de_r_hat_et_pi_e_exacte(outil, prix_fige):
    assert not set(outil.EXCLUES_TRIANGULAIRES) & set(prix_fige.noms)
    assert "pi_etoile" not in prix_fige.noms and "mu_tilde" in prix_fige.noms
    assert not any(n.startswith("registre_prix") for n in prix_fige.noms)
    assert all(r.exclusion <= 1e-12 for r in prix_fige.regimes.values())


def test_composition_p4a_sans_continuum(prix_fige):
    """P-4a : μ̃ = ln(p/UC) endogène rend au salaire son rappel ; 1 − λ_w/n_a présente dans les deux
    régimes, bloc {W, IN, μ̃} isolé, aucune valeur propre à 1e−8 de 1."""
    assert abs(prix_fige.lambda_w_connu - (1.0 - 0.18 / 12.0)) <= 1e-15
    for r in prix_fige.regimes.values():
        assert r.ecart_lambda_w <= 1e-8 and r.fuite_du_bloc <= 1e-9
        assert not r.continuums and r.rayon < 1.0


def test_composition_sans_l_option_de_p4a_refusee(outil, monkeypatch):
    """#274, r1 : composée sans `prix_exogene_marge_identite` (μ̃ figé, salaire nominal sans rappel),
    la lecture contrôlée est refusée par le contrôle de composition de P-4a (1 − λ_w/n_a absente).
    Mutations : refus de P-4a neutralisé ; `SEUIL_LAMBDA_W = 1e9`."""
    socle = outil.modules()[0]
    monkeypatch.setattr(socle, "prix_exogene_marge_identite", lambda *a, **k: {})
    branche = outil.construire_prix_fige(outil.PI_VERDICT)
    with pytest.raises(outil.ControlePrixFige, match="λ_w") as refus:
        outil.lire_prix_fige(branche)
    assert refus.value.controle == outil.CONTROLE_COMPOSITION_P4A


def test_refus_lambda_n_porte_son_controle(outil):
    """#274, r2 : à π̄ = 10 % (branche publiée « non publié », cf. le test suivant), le refus du
    contrôle 1 − λ_N/n_a porte `controle = CONTROLE_LAMBDA_N`. Mutation : étiquette du refus changée."""
    with pytest.raises(outil.ControlePrixFige) as refus:
        outil.lire_prix_fige(outil.construire_prix_fige(0.10))
    assert refus.value.controle == outil.CONTROLE_LAMBDA_N


def test_diagnostic_de_p4b_declenche_par_le_controle_non_par_le_message(outil, monkeypatch):
    """#274, r2 : dans la section publiée de la période, la ligne « diagnostic (P-4b …) » suit un
    « non publié » si et seulement si le refus vient du contrôle 1 − λ_N/n_a (`controle`), quel que
    soit le texte du message. Mutations : discrimination sur la chaîne du message (« λ_N » ou
    « λ_X ») ; comparaison à une autre constante."""
    def lire(branche, pas=1e-6, controles=True):
        if branche.pi == 0.0:  # refus λ_N, message sans « λ_N »
            raise outil.ControlePrixFige("écart au mode de l'emploi", outil.CONTROLE_LAMBDA_N)
        raise outil.ControlePrixFige("λ_N cité, autre contrôle", outil.CONTROLE_COMPOSITION_P4A)
    monkeypatch.setattr(outil, "lire_prix_fige", lire)
    monkeypatch.setattr(outil, "diagnostic_lambda_N", lambda branche: ((1e-6, 1.0),))
    sortie = []
    outil.lignes_periode(sortie)
    refus = [i for i, ligne in enumerate(sortie) if ligne.startswith("    non publié (ControlePrixFige")]
    assert len(refus) == len(outil.POINTS_PI) - 1 + len(outil.BRANCHES_DE_LA_PERIODE)
    diagnostics = [i for i, ligne in enumerate(sortie) if ligne.startswith("    diagnostic (P-4b")]
    attendus = [i + 1 for i in refus if "écart au mode de l'emploi" in sortie[i]]
    assert len(attendus) == 1 and diagnostics == attendus


def test_diagnostic_lambda_n_en_un_sur_h(outil):
    """P-4b : à π̄ = 10 %, l'écart du contrôle 1 − λ_N/n_a croît quand h diminue (arrondi en 1/h)."""
    ecarts = dict(outil.diagnostic_lambda_N(outil.construire_prix_fige(0.10)))
    assert ecarts[1e-5] < ecarts[1e-6] < ecarts[1e-7]


def test_parametre_du_sentier_refuse(outil):
    with pytest.raises(ValueError, match="sentier"):
        outil.construire_prix_fige(0.02, {"a_I": 0.5})


def test_lecture_du_point_de_verdict_au_pas_de_l_outil(outil, prix_fige):
    """La fixture `prix_fige` est la lecture du point de verdict au pas de l'outil (contrôles exigés)."""
    assert prix_fige.pi == outil.PI_VERDICT and prix_fige.pas == outil.PAS_DE_LA_PERIODE[0]


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="#272 : ligne 4 de I1 (fiche 3, critère 5 (c)) non tenue, période du cycle des stocks "
                          "à prix figé hors de la bande [36 ; 96] tours (décision du mainteneur, PR #268, option A)")
def test_periode_du_cycle_des_stocks_a_prix_fige_dans_la_bande(outil, prix_fige, branche_prix_fige):
    """Ligne 4 de I1, lecture L2 (P-4a, P-4b) : à T1, π̄ = 2 %, dans les deux régimes de l'emploi et aux
    trois pas `PAS_DE_LA_PERIODE` (contrôles au seul pas de l'outil), la paire attribuée au cycle des
    stocks a une période dans [36 ; 96] tours (bornes comprises). Défaut connu : #272."""
    lectures = [prix_fige] + [outil.lire_prix_fige(branche_prix_fige, h, controles=False)
                              for h in outil.PAS_DE_LA_PERIODE[1:]]
    bas, haut = outil.BANDE_DE_PERIODE
    hors = []
    for lecture in lectures:
        for nom, r in sorted(lecture.regimes.items()):
            a = r.attribution
            if a.statut != "attribuée":
                hors.append(f"pas {lecture.pas:g}, régime {nom} : {a.statut}, aucune paire attribuée")
            elif outil.cote_des_bornes(a.paire) != ("dans", True):
                hors.append(f"pas {lecture.pas:g}, régime {nom} : période {a.paire.periode:.2f} tours, bande "
                            f"[{bas:g} ; {haut:g}], module {a.paire.module:.4f}, part attribuée "
                            f"{a.paire.part:.4f}")
    assert not hors, "#272 : " + " ; ".join(hors)
    assert outil.verdict_periode(lectures) == "tenu"


# --------------------------------------------------------------------------
# ρ_b
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def socle_de_s1(outil):
    branche = outil.rs().construire(0.02)
    return branche, outil.rs().lecture(branche)


def test_u_nul_rend_rho_c_au_bit(outil, socle_de_s1):
    _, lin, _, _ = outil.modules()
    _, lec = socle_de_s1
    li = lec.linearisation
    racines = lin.racines_du_socle(li, lec.inverse_gamma)
    for regime in lin.REGIMES:
        u, w, _ = outil.vecteurs_u_w(li, regime)
        jac = outil.jacobienne_b(li.jacobienne(regime), u, w, li.noms, frozenset())
        lecture = lin.lire_rayon(jac, racines)
        assert lecture.rayon == lec.lectures[regime].rayon
        assert lecture.racine == lec.lectures[regime].racine


def test_colonne_r12_de_j_c_nulle_et_support_de_u(outil, socle_de_s1):
    _, lin, _, _ = outil.modules()
    _, lec = socle_de_s1
    li = lec.linearisation
    noms = list(li.noms)
    declarees = outil.lignes_de_l_option(("BC1", "BC2", "BC3"))
    for regime in lin.REGIMES:
        u, w, _ = outil.vecteurs_u_w(li, regime)
        j_c = outil.jacobienne_b(li.jacobienne(regime), u, w, noms, declarees)
        assert np.max(np.abs(j_c[:, noms.index("registre_prix[12]")])) <= outil.SEUIL_SUPPORT
        assert max(abs(u[i]) for i, n in enumerate(noms) if n not in declarees) <= outil.SEUIL_SUPPORT
        assert all(abs(u[noms.index(n)]) > 1e-3 for n in declarees)


def test_rho_b_controles_tenus_a_deux_pour_cent(outil):
    r = outil.rho_b(0.02)
    assert all(c[3] for c in r.controles), [c for c in r.controles if not c[3]]
    publie, motif = outil.rho_b_publie(r)
    assert publie, motif
    c = next(o for o in r.options if o.nom == "C")
    assert set(c.lectures) == {"hausse", "baisse"}
    for h in (1e-6, outil.PAS_CONTRE_EPREUVE_PUBLIE):
        for comparaison in r.contre_epreuve[h].values():
            assert comparaison.kappa >= 1.0 and comparaison.ecart >= 0.0


# --------------------------------------------------------------------------
# Pied et codes de sortie
# --------------------------------------------------------------------------


def test_empreinte_normalisee_insensible_aux_seules_durees(outil):
    a = ["x : 1.5 s", "Durée : totale : 12.3 s", "fin"]
    b = ["x : 1.5 s", "Durée : totale : 45.6 s", "fin"]
    c = ["x : 1.6 s", "Durée : totale : 12.3 s", "fin"]
    assert outil.empreintes(a)[1] == outil.empreintes(b)[1]
    assert outil.empreintes(a)[0] != outil.empreintes(b)[0]
    assert outil.empreintes(a)[1] != outil.empreintes(c)[1]


# Lignes réelles de `uv run python outils/mesures_de_linearisation.py --strict` (régime de baisse,
# diagnostic de P-4b, refus de P-4b, contre-épreuve de C, ρ_b à π̄ = 2 %).
BAISSE = ("      baisse : attribuée ; meilleure paire 0.87408909 ± 0.04929340i, part 0.7124, T = 111.5338 tours, "
          "|λ| = 0.87547791, t½ = 5.21 tours ; marge 0.5282 ; rayon de la composition (sans verdict) 0.99769951 ; "
          "|λ − (1 − λ_N/n_a)| 1.74e-09 ; exclusion 0.00e+00 ; composition (P-4a) : |λ − (1 − λ_w/n_a)| 2.52e-10, "
          "|J[hors bloc, {W, IN, μ̃}]| 2.34e-10")
HAUSSE = BAISSE.replace("      baisse : ", "      hausse : ").replace("| 1.74e-09 ;", "| 1.27e-01 ;")
DIAGNOSTIC = ("    diagnostic (P-4b, sans verdict) : |λ − (1 − λ_N/n_a)| du régime de baisse, pas 1e-06 : 2.93e-08 ; "
              "pas 1e-05 : 7.20e-10 ; pas 1e-07 : 2.26e-07")
REFUS_N = ("    non publié (ControlePrixFige : 1 − λ_N/n_a = 0.7083333333333333 absente du régime de baisse à 1e-08 "
           "(écart 2.932e-08))")
REFUS_W = ("    pas 1e-06 : refus (ControlePrixFige : hausse : composition de P-4a, |λ − (1 − λ_w/n_a)| 2.000e-08 "
           "(seuil 1e-08), |J[hors bloc, {W, IN, μ̃}]| 2.340e-10 (seuil 1e-09))")
CONTRE_EPREUVE = ("    contre-épreuve de C (deux passes), pas 1e-06, hausse : écart des spectres 9.936e-08 (seuil 1e-07, "
                  "marge ×1.006) : tenue ; pire racine appariée 0.44150204, κ = 4.20e+03 ; écarts de ρ 8.03e-12 et de "
                  "λ* 6.14e-11 (sans seuil)")
RHO_B = ("    C (ρ_b, tout le bloc 8 (décision du 19/12/2026)), hausse : ρ = 0.99702446 ; λ* 0.99701727 ± 0.00378715i "
         "(complexe) ; t½ 232.60 ; T 1654.14 tours ; |w·v_nom| 1.94e-12, |g·u_S| 2.72e-11")


def _normalisee(outil, *lignes):
    return outil.empreintes(list(lignes))[1]


@pytest.fixture(scope="module")
def execution_complete(outil):
    """Lignes et code de `executer(["--strict"])` (environ 4 s)."""
    return outil.executer(["--strict"])


def test_residus_lus_sur_lapack_absorbes(outil):
    """R277-3, R277-7 (2) : un résidu changé (a) λ_w des deux régimes, λ_N du régime de baisse,
    (b) diagnostic de P-4b, (c) écart d'un refus de P-4b et λ_w d'un refus de P-4a, (d) écart des
    spectres, marge, écarts de ρ et de λ* de la contre-épreuve) ne change pas l'empreinte normalisée.
    Mutations tuées : un libellé de R277-3 oublié ; `residus` hors de `normaliser`."""
    for ligne, avant, apres in ((BAISSE, "| 1.74e-09 ;", "| 1.71e-09 ;"), (BAISSE, "| 2.52e-10,", "| 2.49e-10,"),
                                (HAUSSE, "| 2.52e-10,", "| 2.49e-10,"), (DIAGNOSTIC, "2.93e-08", "2.95e-08"),
                                (DIAGNOSTIC, "7.20e-10", "7.31e-10"), (DIAGNOSTIC, "2.26e-07", "2.20e-07"),
                                (REFUS_N, "2.932e-08", "2.951e-08"), (REFUS_W, "2.000e-08", "2.100e-08"),
                                (CONTRE_EPREUVE, "9.936e-08", "9.941e-08"), (CONTRE_EPREUVE, "×1.006", "×1.001"),
                                (CONTRE_EPREUVE, "8.03e-12", "8.01e-12"), (CONTRE_EPREUVE, "6.14e-11", "3.38e-11")):
        voisine = ligne.replace(avant, apres)
        assert voisine != ligne and _normalisee(outil, voisine) == _normalisee(outil, ligne), (ligne, apres)


def test_lectures_et_distance_de_hausse_restent_brutes(outil):
    """R277-3, R277-7 (3) : l'empreinte normalisée change avec une lecture publiée (ρ_b 0.99702446
    devenu 0.99702447, période 111.5338, κ de la pire racine), un seuil, un mot de verdict, le pas h
    d'un diagnostic, la fuite du bloc et la distance de hausse |λ − (1 − λ_N/n_a)| (1.27e-01 devenu
    1.27e-09, amendement M4). Mutations tuées : distance de hausse tokenisée ; lectures, seuils ou
    pas réécrits ; ligne entière remplacée."""
    for ligne, avant, apres in ((RHO_B, "0.99702446", "0.99702447"), (BAISSE, "111.5338", "111.5339"),
                                (HAUSSE, "| 1.27e-01 ;", "| 1.27e-09 ;"), (CONTRE_EPREUVE, "4.20e+03", "4.21e+03"),
                                (CONTRE_EPREUVE, ": tenue ;", ": NON TENUE ;"), (CONTRE_EPREUVE, "seuil 1e-07", "seuil 1e-06"),
                                (DIAGNOSTIC, "pas 1e-05", "pas 2e-05"), (REFUS_W, "2.340e-10", "2.350e-10"),
                                (BAISSE, "2.34e-10", "2.35e-10")):
        assert _normalisee(outil, ligne.replace(avant, apres)) != _normalisee(outil, ligne), (ligne, apres)


def test_jetons_intacts_dans_les_residus(outil):
    """R277-4, R277-7 (4) : « <résidu> », le pas « pas 1e-06 », « nan » et « infinie » traversent
    `normaliser` intacts, qui est idempotente. Mutation tuée : motif de nombre qui lit « nan » ou le
    pas h."""
    assert outil.normaliser(DIAGNOSTIC) == (
        "    diagnostic (P-4b, sans verdict) : |λ − (1 − λ_N/n_a)| du régime de baisse, pas 1e-06 : <résidu> ; "
        "pas 1e-05 : <résidu> ; pas 1e-07 : <résidu>")
    for ligne in (DIAGNOSTIC.replace("2.93e-08", "nan"), CONTRE_EPREUVE.replace("marge ×1.006", "marge infinie"),
                  BAISSE, HAUSSE, REFUS_N, REFUS_W, CONTRE_EPREUVE):
        norme = outil.normaliser(ligne)
        assert outil.normaliser(norme) == norme
    assert "pas 1e-06 : nan ; pas 1e-05 : <résidu>" in outil.normaliser(DIAGNOSTIC.replace("2.93e-08", "nan"))
    assert "marge infinie) : tenue" in outil.normaliser(CONTRE_EPREUVE.replace("marge ×1.006", "marge infinie"))
    assert "|λ − (1 − λ_N/n_a)| 1.27e-01 ;" in outil.normaliser(HAUSSE)
    assert outil.NOMBRE == outil.ml().NOMBRE


def test_deux_executions_de_meme_empreinte_normalisee(outil, execution_complete):
    """R277-7 (1) : deux exécutions complètes ont la même empreinte normalisée et les mêmes lignes
    hors des durées. Mutation tuée : durées hors de la normalisation."""
    lignes, code = outil.executer(["--strict"])
    assert code == execution_complete[1] and lignes[-1] == execution_complete[0][-1]
    assert ([x for x in lignes[:-2] if not x.startswith("Durée")]
            == [x for x in execution_complete[0][:-2] if not x.startswith("Durée")])


def _perturber_linalg(monkeypatch, epsilon: float, graine: int) -> None:
    """Sorties de `numpy.linalg` (`eig`, `eigvals`, `svd`, `inv`) perturbées de façon aléatoire (R277,
    perturbation (r)) : chaque valeur propre ou valeur singulière × (1 + ε u), u uniforme sur
    [−1 ; 1], le même facteur pour deux valeurs propres conjuguées ; vecteurs propres, vecteurs
    singuliers et inverse bruités élément par élément à ε ; graine fixe."""
    rng = np.random.default_rng(graine)
    eig, eigvals, svd, inv = np.linalg.eig, np.linalg.eigvals, np.linalg.svd, np.linalg.inv

    def facteurs(w):
        f = 1.0 + epsilon * rng.uniform(-1.0, 1.0, size=w.shape)
        if np.iscomplexobj(w):
            for i in np.flatnonzero(w.imag < 0.0):
                f[i] = f[int(np.argmin(np.abs(w - np.conj(w[i]))))]
        return f

    def bruit(a):
        return a * (1.0 + epsilon * rng.uniform(-1.0, 1.0, size=np.shape(a)))

    def eig_perturbe(a):
        w, v = eig(a)
        return w * facteurs(w), bruit(v)

    def svd_perturbe(a, *args, **kwargs):
        rendu = svd(a, *args, **kwargs)
        if isinstance(rendu, np.ndarray):
            return rendu * facteurs(rendu)
        u, s, vh = rendu
        return bruit(u), s * facteurs(s), bruit(vh)

    monkeypatch.setattr(np.linalg, "eig", eig_perturbe)
    monkeypatch.setattr(np.linalg, "eigvals", lambda a: (lambda w: w * facteurs(w))(eigvals(a)))
    monkeypatch.setattr(np.linalg, "svd", svd_perturbe)
    monkeypatch.setattr(np.linalg, "inv", lambda a: bruit(inv(a)))


def test_perturbation_de_lapack_absorbee(outil, execution_complete, monkeypatch):
    """R277-7 (2) : exécution complète, sorties de `numpy.linalg` perturbées de (1 + 1e−12)
    aléatoire (graine 277, conjugaison conservée) : la sortie brute change, l'empreinte normalisée
    est celle de l'exécution non perturbée, le code de sortie aussi. Mutations tuées : un résidu de
    R277-3 non tokenisé ; une lecture arrondie au-delà de sa marge."""
    _perturber_linalg(monkeypatch, 1e-12, 277)
    lignes, code = outil.executer(["--strict"])
    sans_durees = [x for x in lignes[:-2] if not x.startswith("Durée")]
    assert sans_durees != [x for x in execution_complete[0][:-2] if not x.startswith("Durée")]
    assert code == execution_complete[1] and lignes[-1] == execution_complete[0][-1]


def test_normaliser_lapack_sans_effet_sur_la_sortie(outil, execution_complete):
    """R277-3, R277-7 (6) : `normaliser_lapack` (R271 étendue) ne change aucune ligne de la sortie
    complète (pas d'effet croisé). Mutation tuée : critère de racine lue élargi à toute ligne
    « t½ … »."""
    ml = outil.ml()
    lignes = execution_complete[0]
    assert len(lignes) > 100 and all(ml.normaliser_lapack(x) == x for x in lignes)


RACINE_LUE = ("t½ = 232.6012 pas, lue à π̄ = 2 % ; P = 1654.1400 ; ℓ = 1 ; D = 3 ; W = 4 ; H = 500 ; H′ = 497 ; "
              "nature : complexe")
JUGEMENT = "  E-8 ; E_b/den = 1.234e-05 ; t½/κ_b = 12.345 pas ; κ_b = 0.98765 ; κ_c = 0.5 ; Δ_min = 3.21e-04 : tenu"
DUREE = "Durée : 4.12 s"


def test_normaliser_compose_les_trois_regles(outil):
    """R277-3 : `normaliser` = `residus` ∘ `normaliser_duree` ∘ `normaliser_lapack` (R271 étendue, importée de
    `mesures_longues`). Lignes synthétiques : une racine lue et une ligne de jugement, que seule
    `normaliser_lapack` réécrit (la sortie de l'outil n'en contient pas : test précédent), une durée et des
    lignes de résidus. Mutation tuée : `normaliser_lapack` retirée de la composition (constat m4 de la revue
    finale)."""
    ml = outil.ml()
    assert outil.normaliser(RACINE_LUE) == (
        "t½ = 2.33e+02 pas, lue à π̄ = 2 % ; P = 1.65e+03 ; ℓ = 1 ; D = 3 ; W = 4 ; H = 500 ; H′ = 497 ; "
        "nature : complexe")
    assert outil.normaliser(JUGEMENT) == (
        "  E-8 ; E_b/den = 1.2e-05 ; t½/κ_b = 1.23e+01 pas ; κ_b = 9.88e-01 ; κ_c = 5.00e-01 ; Δ_min = 3.2e-04 : tenu")
    assert outil.normaliser(DUREE) == "Durée : <durée> s"
    for ligne in (RACINE_LUE, JUGEMENT, DUREE, BAISSE, HAUSSE, DIAGNOSTIC, REFUS_N, REFUS_W, CONTRE_EPREUVE, RHO_B):
        assert outil.normaliser(ligne) == outil.residus(outil.normaliser_duree(ml.normaliser_lapack(ligne))), ligne


def test_codes_de_sortie(outil):
    assert outil.code_de_sortie(("tenu", "tenu"), True) == 0
    assert outil.code_de_sortie(("tenu", "non tenu (x)"), True) == 1
    assert outil.code_de_sortie(("non tenu", "non déterminant (x)"), True) == 2
    assert outil.code_de_sortie(("tenu", "arrêt (continuum)"), True) == 2
    assert outil.code_de_sortie(("tenu", "tenu"), False) == 2


def test_lecture_sans_controles_hors_des_pas_de_controle_refusee(outil):
    with pytest.raises(ValueError, match="sans les contrôles"):
        outil.lire_prix_fige(outil.construire_prix_fige(0.02), 1e-6, controles=False)


def test_exception_non_typee_en_code_2(outil, monkeypatch, capsys):
    """Constat m4 : une exception non typée sort en code 2, avec ou sans `--strict`."""
    def casse(argv):
        raise RuntimeError("panne")
    monkeypatch.setattr(outil, "executer", casse)
    assert outil.main([]) == 2 and outil.main(["--strict"]) == 2
    assert "exception non typée" in capsys.readouterr().out


def test_c1_declare(outil):
    """Constat M1 : C1 est déclaré (critère du cahier), exécuté au rang 3."""
    for morceau in ("× 0,99 et × 1,01", "ζ = 8, φ = 1", "même signe", "1e−3", "rang 3"):
        assert morceau in outil.DECLARATION_C1

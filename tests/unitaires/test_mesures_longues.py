"""Tests de l'outil `outils/mesures_longues.py` (#256, #211 ; ligne 16, rang 2), sans trajectoire du
moteur : fonctions de jugement sur des trajectoires artificielles courtes.

- Règle de validité (texte amendé de `macro`, commentaire 7851801540 ; enveloppe « fenêtre » pour
  toutes les branches, 7852923628) : enveloppe exacte pour un mode réel au rythme déclaré ; enveloppe
  qui majore le reste d'un mélange d'un mode réel et d'une paire complexe de même module (fenêtre
  W = max(D ; ⌈P⌉)) ; κ égal à 1 au rythme déclaré, au rapport des demi-vies pour une racine plus
  lente ; statuts sur les cas A (reste pur), B (écart persistant), E (oscillation non amortie),
  F (dérive linéaire) de la batterie de `macro` (`essai_artificiel.py`, version déterministe : phases
  sur une grille), et sur un mélange réel + complexe contre la référence ; ordre des statuts ;
  dénominateur (plancher 0,01, seuil absolu) ; agrégation.
- Table des horizons déclarés (P546, 7852923628) : 27 branches à chaque π̄, sommes de la colonne
  à 2 %, contrôle de concordance d'un H avec k t½ (cas à moins de 0,003 pas d'un entier compris).
- Horizon exécuté (P767, #338) : H = max(H₀ ; D + W + ℓ + 24) sous une paire complexe, déclaré et contrôlé à un pas près, lu à H − 1 et
  à H₀ − 1, comparateur au même rang ; au-delà de 100 t½, « non mesurable ». **Angle mort** : la lecture des trajectoires elles-mêmes,
  éprouvée par le seul essai complet.
- Période déclarée P (paire complexe de plus grand module, la plus longue des lectures).
- E-8b (P545, P547 ; ordre de la règle, point 8) : horizons dérivés de t½ = 397,678 pas, classement
  à une fin donnée, statut dans l'ordre de la règle, contrôle d'arrivée.
- Identité de C46 : exacte sur une trajectoire artificielle qui suit BC2 (forme en log).
- Empreinte normalisée (règle R271 étendue, P603 ; R277-6 et R277-7, #277) : enveloppes et Δ_min à 2
  chiffres significatifs, t½/κ, κ_b, κ_c, t½ et P d'une racine lue à 3 ; entiers, niveaux, jetons non
  numériques et lignes de E-8b bruts.
Chaque test énonce une propriété ; la mutation qu'il tue est nommée dans sa docstring.
"""

import dataclasses
import importlib.util
import math
import sys
import types
from pathlib import Path

import numpy as np
import pytest

RACINE = Path(__file__).resolve().parents[2]

S = 1e-6  # seuil 1 de S2
XS = 0.00932  # r̂* sous (π*) à l'arrivée, ordre de grandeur (amplitude du mode lent : `monnaie`)
A0 = 1.96e-2
REF = (232.77, 1646.0)  # (t½, P) de la référence à 2 %
LW2 = (231.68, 1650.0)  # λ_w ×2 (période supposée, comme la batterie de `macro`)
N_PHASES = 24


def _charger(nom, chemin):
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def ml():
    return _charger("mesures_longues", RACINE / "outils" / "mesures_longues.py")


def _serie(ml, nb_pas, modes, delta=0.0, derive=0.0):
    """x_t = x* + δ + dérive · t + Σ A 2^{−t/t½} cos(2πt/P + φ) (P None : mode réel)."""
    t = np.arange(nb_pas, dtype=float)
    v = np.full(nb_pas, XS + delta) + derive * t
    for a, t_demi, periode, phase in modes:
        v += a * np.exp2(-t / t_demi) * (np.cos(2.0 * np.pi * t / periode + phase)
                                          if periode else 1.0)
    return ml.Serie(0, v)


def _arrivee(ml, t_demi, periode, modes, **kw):
    racine = ml.Racine(t_demi, periode, "artificielle")
    H = ml.horizon(racine, 20)
    return ml.arrivee(_serie(ml, H, modes, **kw), H - 1, racine)


def _statuts(ml, branche, comparateur=None):
    """Statuts sur la grille de phases ; `comparateur` None : forme fermée x*."""
    rendus = []
    for i in range(N_PHASES):
        b = branche(2.0 * math.pi * i / N_PHASES)
        c = comparateur(2.0 * math.pi * ((7 * i) % N_PHASES) / N_PHASES) if comparateur else None
        rendus.append(ml.juger(b, c, S, ferme=None if comparateur else XS).statut)
    return rendus


# --------------------------------------------------------------------------
# Enveloppe et κ
# --------------------------------------------------------------------------


def test_enveloppe_exacte_pour_un_mode_reel_au_rythme_declare(ml):
    """Mode réel seul au rythme déclaré : E(t) égale le reste |x_t − x*| (palier éliminé par
    différence) et κ = 1. Mutations tuées : dénominateur (1 − 2^{−ℓ/t½}) au lieu de
    (2^{ℓ/t½} − 1) ; facteur t½/D de κ omis ou inversé."""
    racine = ml.Racine(232.77, None, "réelle")
    H = ml.horizon(racine, 20)
    x = _serie(ml, H, [(A0, 232.77, None, 0.0)])
    a = ml.arrivee(x, H - 1, racine)
    assert a.e_T == pytest.approx(abs(x(H - 1) - XS), rel=1e-9)
    assert a.e_Tp == pytest.approx(abs(x(H - 1 - racine.D) - XS), rel=1e-9)
    assert a.kappa == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("t_demi, periode", [(182.42, 1356.0), (200.0, 1000.0), (200.0, 1800.0)])
def test_fenetre_majore_le_reste_d_un_melange_reel_et_complexe(ml, t_demi, periode):
    """Mélange d'un mode réel et d'une paire complexe de même module (cas M1, M3, M4 de `macro`),
    rapports d'amplitude 1/10, 1 et 10, signes et phases sur une grille : la fenêtre
    W = max(D ; ⌈P⌉) majore le reste au pas T (couverture ≤ 1) et κ ≥ 0,7. Mutation tuée :
    W = D (sous-estime le reste quand P > D : couverture 1,53 mesurée au cas M4)."""
    racine = ml.Racine(t_demi, periode, "artificielle")
    H = ml.horizon(racine, 20)
    T = H - 1
    for i in range(N_PHASES):
        for q in (0.1, 1.0, 10.0):
            a_r = A0 / math.sqrt(1.0 + q * q)
            x = _serie(ml, H, [((-1) ** i * a_r, t_demi, None, 0.0),
                               (a_r * q, t_demi, periode, 2.0 * math.pi * i / N_PHASES)])
            a = ml.arrivee(x, T, racine)
            assert abs(x(T) - XS) <= a.e_T, (i, q)
            assert a.kappa >= ml.KAPPA_MIN, (i, q, a.kappa)


def test_kappa_d_une_racine_plus_lente_que_declaree(ml):
    """Racine vraie 17 % plus lente que la racine déclarée : κ ≈ 1/1,17 (entre 0,8 et 0,9), sous 1,
    au-dessus de κ_min (cas D de `macro`). Mutation tuée : κ = log₂(E(T)/E(T′)) (signe)."""
    a = _arrivee(ml, 232.77, None, [(A0, 1.17 * 232.77, None, 0.0)])
    assert 0.8 < a.kappa < 0.9


def test_enveloppe_hors_du_domaine_est_un_arret_sans_verdict(ml):
    """T′ − W − ℓ sous le premier pas relevé : arrêt sans verdict (règle, point 1), jamais un
    statut. Mutation tuée : contrôle du domaine retiré (indices négatifs lus en bout de tableau)."""
    racine = ml.Racine(100.0, 3000.0, "artificielle")
    x = _serie(ml, 2000, [(A0, 100.0, None, 0.0)])
    a = ml.arrivee(x, 1999, racine)
    assert a.defaut is not None and "premier pas" in a.defaut
    j = ml.juger(a, None, S, ferme=XS)
    assert j.statut.startswith("arrêt sans verdict")


# --------------------------------------------------------------------------
# Statuts sur les cas de la batterie de `macro`
# --------------------------------------------------------------------------


def test_cas_a_reste_pur_jamais_non_tenu(ml):
    """Cas A : reste pur au rythme déclaré, branche (λ_w ×2) contre la référence, amplitude du mode
    lent de r̂* : jamais « non tenu » ; l'écart au-delà du seuil est « non concluant (horizon) »
    (au moins un cas). Mutation tuée : Δ_min = d + marge (E_b + E_c)/den (signe)."""
    st = _statuts(ml, lambda p: _arrivee(ml, *LW2, [(A0, LW2[0], LW2[1], p)]),
                  lambda p: _arrivee(ml, *REF, [(A0, REF[0], REF[1], p)]))
    assert "non tenu" not in st and "non concluant (racine)" not in st
    assert "non concluant (horizon)" in st


def test_cas_b_ecart_persistant_non_tenu(ml):
    """Cas B : écart persistant de 3 s (en unités de den = 0,01) et restes ×0,05 : « non tenu » à
    chaque phase. Mutation tuée : κ testé avant Δ_min (l'écart persistant, aux restes qui
    décroissent au rythme déclaré, passerait en « horizon »)."""
    st = _statuts(ml, lambda p: _arrivee(ml, *LW2, [(0.05 * A0, LW2[0], LW2[1], p)],
                                         delta=3 * S * 0.01),
                  lambda p: _arrivee(ml, *REF, [(0.05 * A0, REF[0], REF[1], p)]))
    assert set(st) == {"non tenu"}


def test_cas_e_oscillation_non_amortie_jamais_horizon(ml):
    """Cas E : oscillation non amortie d'amplitude 3 s sur la branche (avec ou sans reste) : jamais
    « non concluant (horizon) » ; « non concluant (racine) » quand l'écart
    dépasse le seuil. Mutation tuée : κ_min = 0 (l'oscillation passerait en « horizon »)."""
    for avec_reste in (False, True):
        def branche(p, avec_reste=avec_reste):
            modes = [(3 * S * 0.01, 1e12, LW2[1], 2.0 * p)]
            if avec_reste:
                modes.append((0.05 * A0, LW2[0], LW2[1], p))
            return _arrivee(ml, *LW2, modes)
        st = _statuts(ml, branche, lambda p: _arrivee(ml, *REF, [(0.05 * A0, REF[0], REF[1], p)]))
        assert "non concluant (horizon)" not in st, avec_reste
        assert "non concluant (racine)" in st, avec_reste


def test_cas_f_derive_lineaire_non_tenu(ml):
    """Cas F : dérive linéaire qui atteint 3 s à T, restes ×0,05 : « non tenu » à chaque phase.
    Mutation tuée : enveloppe sans différence décalée (|x_t| au lieu de |x_t − x_{t−ℓ}|)."""
    st = _statuts(ml, lambda p: _arrivee(ml, *LW2, [(0.05 * A0, LW2[0], LW2[1], p)],
                                         derive=3 * S * 0.01 / 4633),
                  lambda p: _arrivee(ml, *REF, [(0.05 * A0, REF[0], REF[1], p)]))
    assert set(st) == {"non tenu"}


def test_melange_reel_et_complexe_contre_la_reference(ml):
    """Branche à racine dominante réelle et paire complexe voisine (a_I ×2 à 2 % : réel 182,42 ;
    complexe 150,9 / 1 356), restes pleins, contre la référence complexe : jamais « non tenu » ni
    « racine » (aucun faux verdict) ; au moins un « horizon ». Mutation tuée : P ignorée
    (W = D)."""
    st = _statuts(ml, lambda p: _arrivee(ml, 182.42, 1356.0, [(0.7 * A0, 182.42, None, 0.0),
                                                              (0.7 * A0, 150.9, 1356.0, p)]),
                  lambda p: _arrivee(ml, *REF, [(A0, REF[0], REF[1], p)]))
    assert "non tenu" not in st and "non concluant (racine)" not in st
    assert "non concluant (horizon)" in st


# --------------------------------------------------------------------------
# Statut, jugement, agrégation
# --------------------------------------------------------------------------


def test_ordre_des_statuts_et_constantes_declarees(ml):
    """Ordre de la règle (point 4) : tenu, puis non tenu (quel que soit κ), puis horizon si κ_b et
    κ_c ≥ 0,7, sinon racine ; seuil 3 strict ; constantes marge 2 et κ_min 0,7. Mutations tuées :
    « non tenu » testé après κ ; ≤ au lieu de < sous `strict` ; κ_c ignoré."""
    assert (ml.MARGE, ml.KAPPA_MIN) == (2.0, 0.7)
    assert ml.statut(S, -1.0, 0.0, 0.0, S) == "tenu"
    assert ml.statut(S, -1.0, 1.0, 1.0, S, strict=True) == "non concluant (horizon)"
    assert ml.statut(2 * S, 1.5 * S, 1.0, 1.0, S) == "non tenu"
    assert ml.statut(2 * S, 0.5 * S, 0.7, 0.7, S) == "non concluant (horizon)"
    assert ml.statut(2 * S, 0.5 * S, 0.7, 0.69, S) == "non concluant (racine)"
    assert ml.statut(2 * S, 0.5 * S, 0.69, math.inf, S) == "non concluant (racine)"


def test_ecart_persistant_minimal_a_marge_2(ml):
    """Δ_min = d(T) − 2 (E_b(T) + E_c(T))/den : d = 3 s et (E_b + E_c)/den = s donnent Δ_min = s,
    qui n'établit pas l'écart (non concluant, horizon) ; 3,5 s l'établit (non tenu). Mutation
    tuée : marge 1 au lieu de 2."""
    def arr(x, e):
        return ml.Arrivee(x, x, e, e / 2 ** 5, 1.0, 99, 49, (None, None))
    c = arr(0.5, 0.25e-6)
    for d, attendu in ((3.0, "non concluant (horizon)"), (3.5, "non tenu")):
        j = ml.juger(arr(0.5 * (1.0 + d * S), 0.25e-6), c, S)
        assert j.d == pytest.approx(d * S, rel=1e-6)
        assert j.delta_min == pytest.approx((d - 2.0) * S, rel=1e-6)
        assert j.statut == attendu, (d, j)


def test_denominateur_plancher_absolu_et_forme_fermee(ml):
    """den = max(|x_c| ; 0,01) (plancher de l'outil du critère S1 (J3)), 1 sous un seuil absolu ;
    contre une forme fermée, E_c = 0 et κ_c = +∞. Mutations tuées : plancher absent ; den = |x_b|."""
    lin = _charger("linearisation", RACINE / "outils" / "linearisation.py")
    assert ml.PLANCHER == lin.PLANCHER_TAUX
    assert ml.SEUIL_PARTIE_IMAGINAIRE == lin.SEUIL_PARTIE_IMAGINAIRE
    b = ml.Arrivee(0.0011, 0.0011, 0.0, 0.0, math.inf, 99, 49, (None, None))
    c = ml.Arrivee(0.001, 0.001, 0.0, 0.0, math.inf, 99, 49, (None, None))
    j = ml.juger(b, c, S)
    assert j.den == 0.01 and j.d == pytest.approx(0.01, rel=1e-9)
    assert ml.juger(b, c, S, absolu=True).den == 1.0
    f = ml.juger(b, None, S, ferme=0.5)
    assert f.den == 0.5 and f.ec == 0.0 and f.kappa_c == math.inf
    with pytest.raises(ValueError):
        ml.juger(b, c, S, ferme=0.5)


def test_t_demi_sur_kappa_publie_pour_une_racine_trop_lente(ml):
    """« Non concluant (racine) » avec 0 < κ < 0,7 : la ligne publiée porte « convergence plus lente
    que la racine déclarée » et t½/κ (règle, point 4). Mutation tuée : t½/κ omis."""
    nan = math.nan
    j = ml.Jugement(1.0, 1.0, 1.0, 2e-6, nan, nan, nan, 0.5, nan, nan, math.inf, 0.0,
                    "non concluant (racine)")
    ligne = ml.ligne_de_jugement("  [1] B3", j, 200.0, 232.77)
    assert "convergence plus lente que la racine déclarée (t½/κ_b = 400.00 pas)" in ligne
    assert "t½/κ_c" not in ligne


# --------------------------------------------------------------------------
# Empreinte normalisée (règle de #271, étendue par P603 : R271 étendue, R277-6)
# --------------------------------------------------------------------------


def _ligne_normalisee(ml, eb=1.234567e-07, x_b=0.016832393456, delta_min=-1.672831e-06,
                      kappa_b=0.9942, statut="tenu", t_demi_b=232.7708):
    """Ligne de jugement publiée par `ligne_de_jugement` (κ_c = +inf, E_c/den = 0)."""
    j = ml.Jugement(x_b, 0.0168323818757, 0.0168324, 6.879760e-07, 1.352398e-05, eb, 3.707581e-05,
                    kappa_b, 0.0, 0.0, math.inf, delta_min, statut)
    return ml.ligne_de_jugement("  [3 (i)] r̂*", j, t_demi_b, 232.77)


def test_empreinte_normalisee_d_une_ligne_de_jugement(ml):
    """Règle R271 étendue : E_b/den au-delà de 2 chiffres significatifs n'entre pas dans l'empreinte
    normalisée ; au 2e chiffre, x_b au dernier chiffre publié, elle change ; « +inf » intact,
    « 0.000000e+00 » réécrit « 0.0e+00 », Δ_min négatif garde son signe ; κ_b à 3 chiffres
    significatifs (point 2 de P603, R277-6 (iii)). Mutations tuées : précision de l'enveloppe, x_b
    normalisé, signe de Δ_min perdu, ligne de jugement ignorée."""
    ref = _ligne_normalisee(ml)
    norme = ml.normaliser_lapack(ref)
    assert "E_b/den = 1.2e-07 (T), 3.7e-05 (T′)" in norme
    assert "E_c/den = 0.0e+00 (T), 0.0e+00 (T′) ; κ_c = +inf" in norme
    assert "Δ_min = -1.7e-06 : tenu" in norme
    assert "x_b = 0.016832393456 ; x_c = 0.0168323818757 ; den = 0.0168324" in norme
    assert "d(T) = 6.879760e-07 ; d(T′) = 1.352398e-05 ; d(T)/d(T′) = 0.05087" in norme
    assert "κ_b = 9.94e-01" in norme
    e = ml.empreinte_normalisee([ref])
    assert ml.empreinte_normalisee([_ligne_normalisee(ml, eb=1.234568e-07)]) == e
    assert ml.empreinte_normalisee([_ligne_normalisee(ml, eb=1.334567e-07)]) != e
    assert ml.empreinte_normalisee([_ligne_normalisee(ml, x_b=0.016832393457)]) != e
    assert ml.empreinte_normalisee([_ligne_normalisee(ml, delta_min=1.672831e-06)]) != e


def test_empreinte_normalisee_de_t_demi_sur_kappa(ml):
    """Règle de #271, branche « t½/κ_[bc] = v » de `ligne_de_jugement` (κ < 0,7) : t½/κ à 3
    chiffres significatifs, insensible au-delà (465,54 et 465,54 pas, t½ = 232,7708 ou 232,7709),
    sensible au 3e chiffre ; idem pour min et max d'une ligne « t½/κ (κ < 0,7 » ; nan intact.
    Mutations tuées : t½/κ non normalisé, ligne « t½/κ (κ < 0,7 » ignorée, min ou max à la
    mauvaise précision."""
    nan = math.nan
    lente = _ligne_normalisee(ml, kappa_b=0.5, statut="non concluant (racine)", eb=nan)
    assert "t½/κ_b = 465.54 pas" in lente
    norme = ml.normaliser_lapack(lente)
    assert "t½/κ_b = 4.66e+02 pas" in norme
    assert "E_b/den = nan (T), 3.7e-05 (T′)" in norme
    assert ml.normaliser_lapack(_ligne_normalisee(ml, kappa_b=0.5, statut="non concluant (racine)",
                                                  eb=nan, t_demi_b=232.7709)) == norme
    assert ml.normaliser_lapack(_ligne_normalisee(ml, kappa_b=0.5, statut="non concluant (racine)",
                                                  eb=nan, t_demi_b=240.0)) != norme
    resume = "  t½/κ (κ < 0,7, grandeurs de la trajectoire) : min 31737.94, max 45157.54 pas"
    assert ml.normaliser_lapack(resume) == (
        "  t½/κ (κ < 0,7, grandeurs de la trajectoire) : min 3.17e+04, max 4.52e+04 pas")
    e = ml.empreinte_normalisee([resume])
    assert ml.empreinte_normalisee([resume.replace("31737.94", "31738.01")]) == e
    assert ml.empreinte_normalisee([resume.replace("45157.54", "45257.54")]) != e


def test_empreinte_normalisee_hors_des_lignes_visees(ml):
    """Règle R271 étendue (point 2 de P603, R277-6 (iii)) : une ligne de racine lue (ligne réelle de
    `outils/trajectoires_apres_choc.py`) a t½ et P à 3 chiffres significatifs, ses entiers bruts, et
    t½ au dernier chiffre (232,7708 devenu 232,7709) n'entre plus dans l'empreinte normalisée ; une
    ligne de E-8b est inchangée ; « min » et « max » ne sont réécrits que dans une ligne « t½/κ
    (κ < 0,7 », ni ailleurs ni dans une ligne de jugement. Mutations tuées : normalisation de min et
    max étendue à toute ligne, ou aux lignes de jugement ; ligne de racine lue ignorée."""
    racine = ("  racine : t½ = 232.7708 pas, lue à π̄ = 2 % ; P = 1742.45 ; ℓ = 233 ; D = 1164 ; W = 1743 ; "
              "H = 5820 ; H′ = 4656 ; nature : 2 % : complexe (hausse), complexe (baisse) | 3 % : complexe "
              "(hausse), complexe (baisse) ; robustesse non évaluée")
    assert ml.normaliser_lapack(racine) != racine
    assert ml.normaliser_lapack(racine) == racine.replace("232.7708", "2.33e+02").replace("1742.45", "1.74e+03")
    assert (ml.empreinte_normalisee([racine])
            == ml.empreinte_normalisee([racine.replace("232.7708", "232.7709")]))
    for texte in ("E-8b : ē = 1.234567e-07 (H), +inf (H′) ; κ = nan", "Δ_min = 1.234567e-07",
                  "  régime de l'emploi : max 1234.56 pas"):
        assert ml.normaliser_lapack(texte) == texte
    jugement = _ligne_normalisee(ml) + " ; min 1234.56, max 1234.56 pas"
    assert "min 1234.56, max 1234.56 pas" in ml.normaliser_lapack(jugement)


# Lignes réelles de E-8b (`uv run python outils/mesures_longues.py --strict`) : racine déclarée sans
# lecture (`pi_lu = None`), enveloppe et statut.
LIGNES_E8B = (
    "=== E-8b (#211), banc à taux tenu (i_CB,0 − 1 point), 7954 pas",
    "  racine : t½ = 397.6780 pas ; P = — ; ℓ = 398 ; D = 1989 ; W = 1989 ; H = 7954 ; H′ = 5965 ; nature : "
    "réelle positive",
    "  à H : m1 = +1.061765876e-02, m2 = ē = +1.061765954e-02, |m1 − m2| = 7.847e-10 ; |e_(H−1)| = 1.061766e-02 ; "
    "classe : nouveau palier",
    "  enveloppe : E(T) = 6.755991e-09, E(T′) = 2.155489e-07, κ = 0.9988, t½/κ = 398.14 pas",
    "  statut (sans verdict) : nouveau palier ; ē(H) = +1.061766 point (palier pour C46 si le statut est "
    "« nouveau palier », sous C-HS, φ = 1)",
)


def test_lignes_de_e8b_brutes(ml):
    """R277-6 (i), R277-7 (5) : les lignes de E-8b sortent identiques de `normaliser_lapack` ; la
    racine de E-8b, construite sans lecture (`ligne_de_racine(…, None)`, sans « lue à π̄ = »), garde
    sa 4e décimale, et son dernier chiffre change l'empreinte normalisée ; l'enveloppe (E(T), κ,
    t½/κ) et le statut restent bruts. Mutation tuée : critère de racine lue réduit à « t½ = »."""
    racine = ml.ligne_de_racine(ml.Racine(ml.T_DEMI_E8B, None, "réelle positive"), ml.H_E8B, None)
    assert "  racine : " + racine == LIGNES_E8B[1]
    for ligne in LIGNES_E8B:
        assert ml.normaliser_lapack(ligne) == ligne
    for ligne, avant, apres in ((LIGNES_E8B[1], "397.6780", "397.6781"), (LIGNES_E8B[3], "κ = 0.9988", "κ = 0.9989"),
                                (LIGNES_E8B[3], "6.755991e-09", "6.755992e-09"),
                                (LIGNES_E8B[3], "398.14 pas", "398.13 pas")):
        assert ml.empreinte_normalisee([ligne.replace(avant, apres)]) != ml.empreinte_normalisee([ligne]), apres


def test_racine_lue_et_kappa_a_trois_chiffres(ml):
    """R271 étendue (points 2, 4 et 7 de P603 ; R277-7 (2) à (4)) : dans une ligne de racine lue, t½
    et P à 3 chiffres significatifs, les entiers ℓ, D, W, H, H′ bruts (H = 5820 devenu 5821 change
    l'empreinte), « — » intact ; dans une ligne de jugement, κ_b et κ_c à 3 chiffres, signe compris,
    « +inf », « −inf » et « nan » intacts ; un κ négatif × (1 + 1e−12) est absorbé, son 3e chiffre
    significatif ne l'est pas. Mutations tuées : P ou κ_c oubliés ; entiers normalisés ; signe perdu."""
    racine = ml.ligne_de_racine(ml.Racine(232.7708, 1742.45, "complexe"), 5820, 0.02)
    assert ml.normaliser_lapack(racine) == ("t½ = 2.33e+02 pas, lue à π̄ = 2 % ; P = 1.74e+03 ; ℓ = 233 ; "
                                            "D = 1164 ; W = 1743 ; H = 5820 ; H′ = 4656 ; nature : complexe")
    e = ml.empreinte_normalisee([racine])
    for avant, apres in (("H = 5820", "H = 5821"), ("D = 1164", "D = 1165"), ("1742.45", "1752.45"),
                         ("232.7708", "231.7708")):
        assert ml.empreinte_normalisee([racine.replace(avant, apres)]) != e, apres
    sans_periode = ml.ligne_de_racine(ml.Racine(232.7708, None, "réelle positive"), 5820, 0.02)
    assert " ; P = — ; ℓ = 233" in ml.normaliser_lapack(sans_periode)
    nan = math.nan
    for kb, kc, attendu in ((-0.61235, 0.70001, "κ_b = -6.12e-01 ; E_c/den = 0.0e+00 (T), 0.0e+00 (T′) ; κ_c = 7.00e-01"),
                            (-math.inf, nan, "κ_b = −inf ; E_c/den = 0.0e+00 (T), 0.0e+00 (T′) ; κ_c = nan"),
                            (nan, math.inf, "κ_b = nan ; E_c/den = 0.0e+00 (T), 0.0e+00 (T′) ; κ_c = +inf")):
        j = ml.Jugement(0.01, 0.01, 0.01, 2e-6, 1e-6, 1e-7, 2e-7, kb, 0.0, 0.0, kc, -1e-7, "tenu")
        assert attendu in ml.normaliser_lapack(ml.ligne_de_jugement("  [1] r̂*", j, 232.77, 232.77))

    def ligne(k):
        j = ml.Jugement(0.01, 0.01, 0.01, 2e-6, 1e-6, 1e-7, 2e-7, k, 0.0, 0.0, math.inf, -1e-7, "tenu")
        return ml.ligne_de_jugement("  [1] r̂*", j, 232.77, None)
    assert ligne(-0.61235) != ligne(-0.61235 * (1.0 + 1e-12))
    assert ml.empreinte_normalisee([ligne(-0.61235)]) == ml.empreinte_normalisee([ligne(-0.61235 * (1.0 + 1e-12))])
    assert ml.empreinte_normalisee([ligne(-0.61235)]) != ml.empreinte_normalisee([ligne(-0.62235)])


def test_agregation_de_s2(ml):
    """Arrêt prioritaire (aucun verdict), puis non tenu, puis non concluant avec le décompte par
    type, puis tenu. Mutations tuées : arrêts ignorés ; non concluant avant non tenu."""
    assert ml.agreger(["tenu", "tenu"]) == "tenu"
    assert ml.agreger(["tenu", "non concluant (horizon)", "non concluant (racine)",
                       "non concluant (horizon)"]) == "non concluant (horizon : 2 ; racine : 1)"
    assert ml.agreger(["non concluant (horizon)", "non tenu"]).startswith("non tenu")
    assert ml.agreger(["non tenu"], arrets=1).startswith("arrêt")
    assert ml.agreger(["tenu", "arrêt sans verdict (domaine)"]).startswith("arrêt")


# --------------------------------------------------------------------------
# Horizons, racines, sélection
# --------------------------------------------------------------------------


def test_table_des_horizons_declares(ml):
    """27 branches à chaque π̄, celles de la grille G sans η_r ; à 2 %, colonne à 24 t½ au-dessus de
    celle à 20 t½ ; sommes sous le rappel de dette (#338) : 119 676 et 143 606 pas (153 241 et 183 888 depuis
    #340, 128 927 et 154 710 à la session 7852923628). Mutation tuée :
    une valeur de la table mal recopiée."""
    noms = [n for n, _ in ml.branches_de_s2()]
    assert len(noms) == 27 and ml.REFERENCE in noms
    assert all(not n.startswith(("eta_r", "zeta")) for n in noms)
    for pi in ml.POINTS_PI:
        assert list(ml.H_DECLARES[pi]) == noms, pi
    col = ml.H_DECLARES[0.02].values()
    assert sum(h for h, _ in col) == 119_676 and sum(h for _, h in col) == 143_606
    assert all(h24 > h20 for h20, h24 in col)
    assert ml.horizon_declare(0.02, ml.REFERENCE, "pi*") == 5323
    assert ml.horizon_declare(0.02, ml.REFERENCE, "Gp") == 4436
    assert ml.horizon_declare(0.10, "lambda_ti ×0.5", "G") == 5468


def test_controle_d_un_horizon_declare(ml):
    """H déclaré accepté si k t½ ∈ ]H − 1 ; H] à 0,01 pas près (λ_μ ×0,5 à 0 % : 20 t½ = 5 037,998,
    H = 5 038), refusé sinon. Mutation tuée : arrondi au plus proche au lieu de l'entier supérieur."""
    ml.controler_horizon(4656, ml.Racine(232.7708, None, "x"), 20)
    ml.controler_horizon(5587, ml.Racine(232.7708, None, "x"), 24)
    ml.controler_horizon(5038, ml.Racine(251.8999, None, "x"), 20)
    for h in (4655, 4657):
        with pytest.raises(ml.MesureRefusee):
            ml.controler_horizon(h, ml.Racine(232.7708, None, "x"), 20)
    with pytest.raises(ml.MesureRefusee):
        ml.controler_horizon(5037, ml.Racine(251.8999, None, "x"), 20)
    assert ml.horizon(ml.Racine(10.0, None, "x"), 20) == 720


def test_horizon_execute_declare_avant_l_essai(ml):
    """P767, points 2 et 5. Les six horizons allongés suivent la règle aux valeurs de t½ et de P relues sous #338 ; sans période,
    H₀. Un H qui s'écarte de plus d'un pas, un allongement non déclaré ou déclaré à tort sont refusés ; H₀ trop long d'un pas ne l'est
    pas. Mutations tuées : les 24 pas, ℓ ou D omis ; W = D ; t½ arrondie avant ⌈·⌉ ; tolérance de deux pas ; période ignorée."""
    lu = {(0.02, "lambda_ti ×0.5"): (241.0665, 5577.8345, 7050), (0.02, "vitesses ×0.5"): (212.1097, 10724.0273, 12023),
          (0.0, "lambda_ti ×0.5"): (252.976, 4611.68, 6154), (0.0, "vitesses ×0.5"): (232.639, 5602.02, 7024),
          (0.10, "lambda_ti ×0.5"): (273.361, 5586.56, 7252), (0.10, "vitesses ×0.5"): (248.869, 7398.28, 8917)}
    assert {(pi, nom) for pi, t in ml.H_EXECUTES.items() for nom in t} == set(lu)
    for (pi, nom), (t_demi, periode, attendu) in lu.items():
        racine = ml.Racine(t_demi, periode, "complexe")
        for choc in ("G", "pi*") if pi == 0.02 else ("G",):
            h0 = ml.horizon_declare(pi, nom, choc)
            assert ml.horizon_de_la_branche(pi, nom, choc, racine) == ml.Horizon(h0, attendu) and h0 < attendu
            assert ml.H_EXECUTES[pi][nom] == attendu == ml.horizon_execute(racine, h0)
    reference = ml.Racine(221.7674, 1957.61, "complexe")
    assert ml.horizon_de_la_branche(0.02, ml.REFERENCE, "G", reference) == ml.Horizon(4436, 4436)
    racine = ml.Racine(241.0665, 5577.8345, "complexe")
    assert ml.horizon_execute(ml.Racine(241.0665, None, "réelle"), 4822) == 4822
    for h in (7049, 7051):
        assert ml.lire_horizon(4822, h, racine).H == h
    for h in (7048, 7052, None):
        with pytest.raises(ml.MesureRefusee, match="discordant"):
            ml.lire_horizon(4822, h, racine)
    with pytest.raises(ml.MesureRefusee):  # allongement déclaré sans période
        ml.lire_horizon(4822, 7050, ml.Racine(241.0665, None, "réelle"))
    assert ml.lire_horizon(7049, None, racine) == ml.Horizon(7049, 7049)


def test_plafond_de_cent_demi_vies(ml):
    """P767, point 4 : au-delà de 100 t½, exécution à H₀, statut « non mesurable », qui arrête l'agrégation ; à 100 t½ juste, la branche
    s'exécute ; H₀ seul, même plus long que 100 t½ (t½ courte, 720 pas), n'est pas visé. Mutations tuées : plafond absent ou large ;
    « non mesurable » non compté."""
    t_demi = 100.0
    juste = ml.Racine(t_demi, 10_000.0 - 500 - 100 - 24, "complexe")  # D + W + ℓ + 24 = 10 000
    assert ml.lire_horizon(2000, 10_000, juste) == ml.Horizon(2000, 10_000)
    h = ml.lire_horizon(2000, 10_001, ml.Racine(t_demi, juste.periode + 1, "complexe"))
    assert h == ml.Horizon(2000, 2000, 10_001)
    assert ml.lire_horizon(720, None, ml.Racine(5.0, 30.0, "complexe")) == ml.Horizon(720, 720)
    a = ml.arrivee_a_l_horizon(_serie(ml, h.H, [(A0, t_demi, None, 0.0)]), h, ml.Racine(t_demi, 900.0, "complexe"))
    st = ml.juger(a, None, S, ferme=XS).statut
    assert st.startswith("non mesurable (plafond : H = 10001 pas")
    assert ml.agreger(["tenu", st]).startswith("arrêt, aucun verdict")


def test_double_lecture(ml):
    """P767, point 3 : sous le seuil aux deux lectures, « tenu » ; à H − 1 seulement, « non concluant (horizon) » ; au-dessus à H − 1, la
    règle en vigueur, quelle que soit la première lecture. Le comparateur est lu au même rang, à ses propres horizons ; sans
    allongement, une seule lecture. Mutations tuées : seconde lecture omise ; comparateur lu à H − 1 aux deux ; « ou » pour « et » ; seuil
    large pour (Gp) ; valeur non finie à H₀ − 1 admise ; comparateur seul allongé lu une fois ; dénominateur pris à H − 1 ; seuil
    absolu oublié à la seconde lecture."""
    t_demi, racine = 50.0, ml.Racine(50.0, 1500.0, "complexe")
    h = ml.lire_horizon(1000, 1824, racine)
    assert h == ml.Horizon(1000, 1824)

    def lue(amplitude, delta=0.0, hz=h):
        return ml.arrivee_a_l_horizon(_serie(ml, hz.H, [(amplitude, t_demi, None, 0.0)], delta=delta), hz, racine)
    reste = 2.0 ** (-999 / t_demi)
    for facteur, attendu in ((0.9, "tenu"), (1.1, "non concluant (horizon)")):
        j = ml.juger(lue(facteur * S * 0.01 / reste), None, S, ferme=XS)
        assert j.statut == attendu and j.d < S and j.lecture_H0[2] == pytest.approx(facteur * S, rel=1e-3)
        ligne = ml.ligne_de_jugement("  [1] r̂*", j, t_demi, None)
        assert ligne.endswith(f" : {attendu}") and " ; à H₀ − 1 : x_b = " in ligne
    # Sous le seuil à H₀ − 1 (le reste compense l'écart), au-dessus à H − 1 : « non tenu », par la règle en vigueur.
    j = ml.juger(lue(-4 * S * 0.01 / reste, delta=4 * S * 0.01), None, S, ferme=XS)
    assert j.lecture_H0[2] < S and j.statut == "non tenu"
    # Comparateur allongé lui aussi : les deux portent le même reste au même rang, à des horizons différents.
    autre = ml.Horizon(1000, 1900)
    b, c = lue(30 * S * 0.01 / reste), lue(30 * S * 0.01 / reste, hz=autre)
    assert ml.juger(b, c, S).lecture_H0[:2] == (b.x_H0, c.x_H0) and ml.juger(b, c, S).statut == "tenu"
    court = ml.Horizon(1000, 1000)
    assert ml.arrivee_a_l_horizon(_serie(ml, 1000, [(A0, t_demi, None, 0.0)]), court, racine).x_H0 is None
    # Comparateur seul allongé : la branche, lue une fois à H₀ − 1, est confrontée aux deux lectures du comparateur.
    seule = ml.Arrivee(0.5, 0.5, 0.0, 0.0, math.inf, 99, 49, (None, None))
    for x, attendu in ((0.5 + 2.0 ** -12, "tenu"), (0.5 + 2.0 ** -9, "non concluant (horizon)")):
        j = ml.juger(seule, dataclasses.replace(seule, x_H0=x), 2.0 ** -10)
        assert j.statut == attendu and j.d == 0.0 and j.lecture_H0 == (0.5, x, abs(x - 0.5) / x)
    # Dénominateur de la seconde lecture : le comparateur à H₀ − 1 (0,25), non à H − 1 (0,5) ; seuil absolu : dénominateur 1.
    b, c = (dataclasses.replace(seule, x_H0=x) for x in (0.25 + 2.0 ** -12, 0.25))
    for absolu, attendu in ((False, 2.0 ** -10), (True, 2.0 ** -12)):
        j = ml.juger(b, c, 1.5 * 2.0 ** -11, absolu=absolu)
        assert j.lecture_H0[2] == attendu and j.statut == ("tenu" if absolu else "non concluant (horizon)")
    un, sans = ml.Arrivee(0.5, 0.5, 0.0, 0.0, math.inf, 99, 49, (None, None)), None
    assert ml.juger(un, sans, S, ferme=0.5).lecture_H0 is None
    for x, strict, attendu in ((0.5 + 2.0 ** -11, True, "non concluant (horizon)"), (0.5 + 2.0 ** -11, False, "tenu"),
                               (math.nan, False, "arrêt sans verdict (valeur non finie)")):
        deux = ml.Arrivee(0.5, 0.5, 0.0, 0.0, math.inf, 99, 49, (None, None), x_H0=x)
        assert ml.juger(deux, None, 2.0 ** -10, ferme=0.5, strict=strict).statut == attendu
    r_hat = ml.Arrivee(0.013, 0.013, 0.0, 0.0, math.inf, 99, 49, (None, None), x_H0=0.01302)
    assert ml.juger_ligne_8_9(r_hat, 0.01, 0.013).lecture_H0[2] == pytest.approx(2e-3)


def test_periode_declaree_et_fenetre(ml):
    """P : paire complexe de plus grand module de chaque lecture (même si la dominante est réelle),
    la plus longue des lectures ; aucune paire : None, W = D. Mutations tuées : période de la
    première paire au lieu de celle de plus grand module ; plus courte au lieu de plus longue."""
    rho = 0.997
    paire = lambda P, r=rho: [r * complex(math.cos(2 * math.pi / P), s * math.sin(2 * math.pi / P))
                              for s in (1, -1)]
    lecture_1 = [0.998 + 0j, *paire(1500.0, 0.5), *paire(1356.0)]
    lecture_2 = [*paire(1646.0)]
    assert ml.periode_declaree([lecture_1]) == pytest.approx(1356.0, rel=1e-9)
    assert ml.periode_declaree([lecture_1, lecture_2]) == pytest.approx(1646.0, rel=1e-9)
    assert ml.periode_declaree([[0.998 + 0j, 0.5 + 0j]]) is None
    r = ml.Racine(232.7708, 1646.196, "complexe")
    assert (r.D, r.ell, r.W) == (1164, 233, 1647)
    assert ml.Racine(232.7708, 900.0, "complexe").W == 1164
    assert ml.Racine(232.7708, None, "réelle").W == 1164


def test_selection_et_grandeurs(ml):
    """Sélection : « x » lu « × », la référence toujours exécutée (comparateur), un sous-ensemble
    n'est pas complet ; 32 grandeurs jugées, sans les quatre nulles de B19. Mutation tuée :
    référence omise d'un sous-ensemble."""
    args = types.SimpleNamespace(branches="lambda_w x2", pi="0.02", chocs="Gp,G", court=False)
    sel = ml.selection(args)
    assert [n for n, _ in sel.branches] == [ml.REFERENCE, "lambda_w ×2"]
    assert sel.pis == (0.02,) and sel.chocs == ("G", "Gp") and not sel.complet
    tout = ml.selection(types.SimpleNamespace(branches=None, pi=None, chocs=None, court=False))
    assert tout.complet and len(tout.branches) == 27 and tout.chocs == ml.CHOCS
    assert len(ml.GRANDEURS_JUGEES) == 32
    assert not set(ml.B19_NULLES) & set(ml.GRANDEURS_JUGEES)
    assert set(ml.EXTRAS_JUGES) <= set(ml.GRANDEURS_JUGEES)


# --------------------------------------------------------------------------
# E-8b
# --------------------------------------------------------------------------


def test_horizons_de_e8b(ml):
    """t½ = 397,678 pas (racine réelle, relue sous #338) : D = 1 989, ℓ = 398, W = D, H = ⌈20 t½⌉ = 7 954,
    H′ = 5 965 (397,115, 7 943 et 5 957 à P545). Mutation tuée : D = ⌊5 t½⌋ et ℓ = ⌊t½⌋ (partie entière inférieure au lieu
    de supérieure)."""
    r = ml.Racine(ml.T_DEMI_E8B, None, "réelle positive")
    assert (r.D, r.ell, r.W) == (1989, 398, 1989)
    assert ml.horizon(r, 20) == ml.H_E8B == 7954
    assert ml.H_E8B - r.D == ml.H_PRIME_E8B == 5965


def test_racine_de_e8b_reelle_ou_essai_arrete(ml):
    """P767, point 6 : une décroissance réelle passe ; une oscillation, même deux fois plus longue que l'essai, une croissance ou un palier
    exact arrêtent l'essai. Mutations tuées : contrôle absent ; lu sur [1 800 ; 2 400[ seulement."""
    t = np.arange(ml.H_E8B)
    decroit = 1e-2 - 1e-2 * np.exp2(-t / ml.T_DEMI_E8B)
    ml.controler_racine_e8b(decroit)
    tardif = 1e-2 - 1e-2 * np.exp2(-t / ml.T_DEMI_E8B) * np.cos(2 * np.pi * (t - 1800) / (2 * ml.H_E8B))
    for e in (tardif, 1e-2 * np.exp2(t / 4000.0), np.full(ml.H_E8B, 1e-2)):
        with pytest.raises(ml.MesureRefusee, match="retour au mainteneur"):
            ml.controler_racine_e8b(e)


def test_classement_de_e8b_a_une_fin_donnee(ml):
    """Classement sur les fenêtres finissant à `fin` : palier plat, retour, dérive ; seuils 1e−3 et
    1e−5 inchangés. Mutation tuée : fenêtres lues à la fin de la série au lieu de `fin`."""
    fin = 400
    assert ml.classer_e8b([2e-3] * fin, fin)[0] == "nouveau palier"
    assert ml.classer_e8b([0.0] * fin, fin)[0] == "retour"
    assert ml.classer_e8b([1e-5 * t for t in range(fin)], fin)[0] == "dérive continue"
    e = [2e-3] * 200 + [5e-3] * 200  # palier à 2e−3 jusqu'au pas 199, puis 5e−3
    assert ml.classer_e8b(e, 200) == ("nouveau palier", 2e-3, 2e-3)
    classe, m1, m2 = ml.classer_e8b(e, 400)
    assert classe == "nouveau palier" and m2 == pytest.approx(5e-3)


def test_statut_de_e8b_dans_l_ordre_de_la_regle(ml):
    """Ordre (point 8) : arrêt → non mesurable ; dérive continue : horizon si κ ≥ 0,7, sinon
    dérive continue, sans contrôle d'arrivée ; palier ou retour : contrôle d'arrivée (même classe,
    |ē(H) − ē(H′)| ≤ 1e−6, borne incluse) ; échec : horizon si κ ≥ 0,7, sinon racine. Mutations
    tuées : contrôle d'arrivée appliqué à la dérive ; borne stricte ; κ ignoré à l'échec."""
    p = "nouveau palier"
    assert ml.statut_e8b(p, p, 0.0, 0.0, 1.0, arret=True) == ("non mesurable", None)
    assert ml.statut_e8b("dérive continue", p, 1.0, 0.0, 0.9) == ("non concluant (horizon)", None)
    assert ml.statut_e8b("dérive continue", p, 1.0, 0.0, 0.2) == ("dérive continue", None)
    assert ml.statut_e8b(p, p, 1e-6, 0.0, 0.1) == (p, True)  # |ē(H) − ē(H′)| = 1e−6 exactement
    assert ml.statut_e8b(p, p, 7.4e-3, 7.4e-3 - 1.1e-6, 0.9) == ("non concluant (horizon)", False)
    assert ml.statut_e8b(p, "dérive continue", 7.4e-3, 7.4e-3, 0.5) == ("non concluant (racine)",
                                                                       False)
    assert ml.statut_e8b("retour", "retour", 0.0, 0.0, 0.0) == ("retour", True)


def test_valeur_non_finie_de_e8b_est_un_arret_sans_verdict(ml):
    """Une valeur non finie de e dans les fenêtres de classement, ou un ē ou un κ NaN, donne
    « arrêt sans verdict (valeur non finie) », jamais « dérive continue » ni une autre classe de
    la règle (mineur 1 d'`audit`, commentaire 7855021510). Mutation tuée : contrôle de finitude
    retiré (NaN classé « dérive continue »)."""
    fin = 400
    for v in (math.nan, math.inf, -math.inf):
        for t in (fin - 120, fin - 61, fin - 1):  # première fenêtre, seconde, dernier pas
            e = [2e-3] * fin
            e[t] = v
            assert ml.classer_e8b(e, fin)[0] == ml.NON_FINIE_E8B
    e = [2e-3] * fin
    e[fin - 121] = math.nan  # hors des fenêtres : sans effet
    assert ml.classer_e8b(e, fin)[0] == "nouveau palier"
    p, nf, arret = "nouveau palier", ml.NON_FINIE_E8B, (ml.ARRET_E8B, None)
    assert ml.statut_e8b(nf, p, math.nan, 2e-3, 1.0) == arret
    assert ml.statut_e8b(p, nf, 2e-3, math.nan, 1.0) == arret
    assert ml.statut_e8b("dérive continue", p, 1.0, 0.0, math.nan) == arret
    assert ml.statut_e8b(p, p, 2e-3, math.nan, 1.0) == arret
    assert ml.statut_e8b(p, p, 2e-3, 2e-3, math.inf) == (p, True)  # κ = +∞ (E(T) = 0) admis


def test_kappa_d_une_enveloppe_non_finie_est_nan(ml):
    """Une enveloppe non finie (±∞ ou NaN), l'autre finie, nulle ou non : κ = NaN, jamais une
    exception ni ±∞ (important de `/code-review`, mineur d'`audit`, revue finale du rang 8) ;
    E(T) = 0 face à une enveloppe finie reste +∞, admis. Mutations tuées : contrôle de finitude
    retiré (`log2(0)` lève `ValueError`, ou E = 0 face à NaN donne ±∞)."""
    racine = ml.Racine(10.0, None, "artificielle")
    for nf in (math.inf, -math.inf, math.nan):
        for fini in (0.0, 1.0):
            assert math.isnan(ml.taux_kappa(nf, fini, racine)), (nf, fini)
            assert math.isnan(ml.taux_kappa(fini, nf, racine)), (fini, nf)
    assert ml.taux_kappa(0.0, 1.0, racine) == math.inf
    assert ml.taux_kappa(1.0, 0.0, racine) == -math.inf


def test_nan_dans_la_fenetre_d_enveloppe_de_s2_est_un_arret(ml):
    """S2 : un NaN de la série dans la fenêtre d'une seule des deux enveloppes, l'autre exactement
    nulle (série constante), donne κ = NaN et « arrêt sans verdict (valeur non finie) », jamais un
    statut ; une enveloppe infinie face à une finie non nulle aussi, sans exception. Mutation tuée :
    contrôle de finitude de `taux_kappa` retiré."""
    racine = ml.Racine(10.0, None, "artificielle")
    T = 400
    Tp = T - racine.D
    # E(T) lit [T − W − ℓ ; T] = [340 ; 400], E(T′) lit [290 ; 350] (D = W = 50, ℓ = 10).
    for t_nan in (T - 1, Tp - racine.W):  # fenêtre de E(T) seule, puis de E(T′) seule
        v = np.full(T + 1, 0.5)
        v[t_nan] = math.nan
        a = ml.arrivee(ml.Serie(0, v), T, racine)
        assert math.isnan(a.kappa), t_nan
        assert ml.juger(a, None, S, ferme=0.5).statut == "arrêt sans verdict (valeur non finie)"
    v = 0.5 + 1e-3 * np.exp2(-np.arange(T + 1) / racine.t_demi)
    v[T - 1] = math.inf  # E(T) = +∞, E(T′) finie non nulle
    a = ml.arrivee(ml.Serie(0, v), T, racine)
    assert math.isnan(a.kappa) and a.e_Tp > 0.0
    assert ml.juger(a, None, S, ferme=0.5).statut == "arrêt sans verdict (valeur non finie)"


def test_nan_dans_la_fenetre_d_enveloppe_de_e8b_est_un_arret(ml):
    """E-8b : e constant (« nouveau palier » à H et à H′) avec un NaN dans la fenêtre d'une seule
    enveloppe, hors des fenêtres de classement : statut « arrêt sans verdict (valeur non finie) »
    (cas d'`audit`, revue finale du rang 8, ici à t½ = 60 pas). Mutation tuée : contrôle de
    finitude de `taux_kappa` retiré (κ = ±∞, statut « nouveau palier »)."""
    # t½ = 60 pas : D = W = 300, ℓ = 60 ; fenêtres de classement [680 ; 800[ et [380 ; 500[ ;
    # E(T) lit [439 ; 799], E(T′) lit [139 ; 499] : NaN au pas 649, puis au pas 349.
    racine = ml.Racine(60.0, None, "artificielle")
    H = 800
    Hp = H - racine.D
    for t_nan in (H - 1 - racine.D // 2, Hp - 1 - racine.D // 2):
        e = [7.4e-3] * H
        e[t_nan] = math.nan
        classe, _, m2 = ml.classer_e8b(e, H)
        classe_p, _, m2p = ml.classer_e8b(e, Hp)
        assert classe == classe_p == "nouveau palier", t_nan
        x = ml.Serie(0, np.array(e))
        kappa = ml.taux_kappa(ml.enveloppe(x, H - 1, racine), ml.enveloppe(x, Hp - 1, racine), racine)
        assert ml.statut_e8b(classe, classe_p, m2, m2p, kappa) == (ml.ARRET_E8B, None), t_nan


# --------------------------------------------------------------------------
# Identité de C46
# --------------------------------------------------------------------------


def test_identite_de_c46_exacte_sous_bc2(ml):
    """Prix artificiels quelconques et r̂* suivant BC2 (forme en log, a_I/n_a par pas, glissement
    π_{t−1} = P_{t−1}/P_{t−13} − 1) : l'identité (r̂*_t − r̂*_0)/a_I = L_t − L_0 tient à 1e−6 à
    chaque fin, et un écart de r̂* la rompt. Mutation tuée : fenêtre de L décalée d'un pas
    (k = t − 12 … t − 1, sans le décalage de BC2)."""
    rng = np.random.default_rng(20261218)
    pi_etoile, a_I = 0.02, 0.25
    log_p = np.cumsum(math.log1p(0.03) / 12 + 1e-3 * rng.standard_normal(400 + 13))
    prix = list(np.exp(log_p))  # P_k, k = −13, … (indice k + 13)
    r_hat = [0.01]
    for t in range(400):
        pi_prec = prix[t + 12] / prix[t] - 1.0  # P_{t−1}/P_{t−13} − 1
        r_hat.append(r_hat[-1] + a_I / 12 * (math.log1p(pi_prec) - math.log1p(pi_etoile)))
    L_0 = ml.ecart_de_prix(prix, 0, pi_etoile)
    for t in (60, 240, 400):
        rel, tenu = ml.identite_c46(r_hat[0], r_hat[t], a_I, L_0, ml.ecart_de_prix(prix, t, pi_etoile))
        assert tenu and rel < 1e-9, (t, rel)
    _, tenu = ml.identite_c46(r_hat[0], r_hat[400] * (1 + 1e-4), a_I, L_0,
                              ml.ecart_de_prix(prix, 400, pi_etoile))
    assert not tenu


# --------------------------------------------------------------------------
# Reprise du rang 2 (commentaire 7854476242 : décisions 1 à 3, mineurs d'`audit`, réserves)
# --------------------------------------------------------------------------


def _arr(ml, x, aux=(None, None)):
    return ml.Arrivee(x, x, 0.0, 0.0, math.inf, 1499, 1000, aux)


def test_ligne_8_9_jugee_au_denominateur_de_0_01(ml):
    """Ligne 8-9 (s) (décision 2) : r̂*_H − r̄ contre Δr̄ de la forme fermée, den = 0,01, seuil
    1e−3 strict : un écart de 1,5e−5 donne d = 1,5e−3, non tenu. Mutation tuée : r̂* jugé sans
    décalage, den = max(|x_c| ; 0,01) = 0,0171 (d = 8,8e−4, « tenu » à tort)."""
    r_bar, r_ferme = 0.01, 0.017086609703
    j = ml.juger_ligne_8_9(_arr(ml, r_ferme + 1.5e-5), r_bar, r_ferme)
    assert j.den == 0.01
    assert j.x_b == pytest.approx(r_ferme - r_bar + 1.5e-5, rel=1e-12)
    assert j.d == pytest.approx(1.5e-3, rel=1e-6)
    assert j.statut != "tenu"
    assert ml.juger_ligne_8_9(_arr(ml, r_ferme + 0.5e-5), r_bar, r_ferme).statut == "tenu"


def test_valeur_non_finie_est_un_arret_sans_verdict(ml):
    """Une valeur non finie (x ou E) donne « arrêt sans verdict (valeur non finie) », jamais un
    statut de la règle (mineur 3 d'`audit`). Mutation tuée : contrôle de finitude retiré."""
    for b in (_arr(ml, math.nan), ml.Arrivee(0.5, 0.5, math.inf, 0.0, 1.0, 1499, 1000, (None, None))):
        assert ml.juger(b, None, S, ferme=0.5).statut == "arrêt sans verdict (valeur non finie)"
    assert ml.juger(_arr(ml, 0.5), _arr(ml, math.nan), S).statut.startswith("arrêt sans verdict")


def test_pi_ou_choc_inconnu_refuse(ml):
    """π̄ ou choc hors de la liste : `SystemExit` avec message, jamais ignoré (mineur 4 d'`audit`).
    Mutation tuée : filtre silencieux."""
    for pi, chocs in (("0.05", None), ("0.02", "G,X")):
        with pytest.raises(SystemExit) as exc:
            ml.selection(types.SimpleNamespace(branches=None, pi=pi, chocs=chocs, court=False))
        assert exc.value.code == ml.CODE_REFUS == 2


def test_refus_d_argument_sort_avec_le_code_2(ml, capsys):
    """Refus d'argument ou de sélection (π̄ non numérique, branche, π̄ ou choc inconnu, choc (π*)
    demandé par `--chocs` avec π̄ = 0 ou 10 %, P546) : code 2, avec ou sans `--strict`, distinct
    du code 1 réservé à « non tenu », et message sur la sortie d'erreur (mineurs 2 et 3 d'`audit`,
    commentaire 7855021510). Mutations tuées : `float()` hors de `try` (`ValueError`) ; refus en
    code 1 ; (π*) retiré sans message à 0 et 10 %."""
    for argv in (["--pi", "abc"], ["--pi", "0.02,"], ["--branches", "inconnue"], ["--pi", "0.05"],
                 ["--chocs", "X"], ["--chocs", "pi*"], ["--pi", "0,0.02", "--chocs", "G,pi*"],
                 ["--pi", "0.1", "--chocs", "pi*"]):
        for strict in ([], ["--strict"]):
            with pytest.raises(SystemExit) as exc:
                ml.executer(argv + strict + ["--court"])
            assert exc.value.code == 2, argv + strict
            assert "refus" in capsys.readouterr().err
    # (π*) à 2 % seulement, ou chocs publiés à 0 et 10 %, ou chocs par défaut : admis.
    for pi, chocs in (("0.02", "pi*"), ("0,0.1", "G,pi^e,Gp"), ("0", None)):
        sel = ml.selection(types.SimpleNamespace(branches=None, pi=pi, chocs=chocs, court=True))
        assert sel.pis and sel.chocs


def test_exception_non_typee_sort_avec_le_code_2(ml, monkeypatch, capsys):
    """#331 : une exception non typée en cours de mesure est « non concluant », code 2, avec ou sans
    `--strict`, jamais le code 1 (« non tenu ») de l'interpréteur ; sa trace est gardée. Mutation tuée :
    clause `except Exception` retirée."""
    def panne(argv):
        raise KeyError("clé absente")
    monkeypatch.setattr(ml, "executer", panne)
    for argv in ([], ["--strict"]):
        assert ml.main(argv) == 2
        rendu = capsys.readouterr()
        assert "non concluant" in rendu.out and "KeyError" in rendu.out and "Traceback" in rendu.err


def test_abreviation_de_strict_refusee(ml, capsys):
    """Options exactes (important de `/code-review`, revue finale du rang 8) : `--stri` ou `--str`
    est un refus d'argparse (code 2), jamais lu comme `--strict` par `executer` alors que `main`
    teste `"--strict" in argv` pour le code d'une mesure interrompue. Mutation tuée :
    `allow_abbrev=False` retiré (l'abréviation passe, le code d'interruption devient 0)."""
    for abrege in ("--stri", "--str", "--cour"):
        with pytest.raises(SystemExit) as exc:
            ml.executer(["--court", abrege, "--sans-e8b", "--pi", "0.05"])
        assert exc.value.code == 2, abrege
        assert "unrecognized arguments" in capsys.readouterr().err, abrege


def _resume(ml, nom, choc, H=1500, r_hat=None, prix=None):
    """`Resume` artificiel de H pas : arrivées constantes, prix sur le sentier de π* (ou `prix`),
    r̂* constant (ou `r_hat`)."""
    racine = ml.Racine(12.0, None, "artificielle")
    aux = {g: (0.5, 0.5) for g in ml.GRANDEURS_JUGEES + ml.EXTRAS_PUBLIES}
    if nom != ml.REFERENCE:
        aux = {g: (0.5 + 2e-6, 0.5 + 1e-8) for g in aux}
    arrivees = {g: _arr(ml, 0.5, aux[g]) for g in aux}
    prix = prix if prix is not None else [1.02 ** (k / 12) for k in range(-13, H)]
    return ml.Resume(nom, choc, racine, ml.Horizon(H, H), arrivees, None, {}, (0.0, True), None,
                     r_hat if r_hat is not None else [0.01] * (H + 1), prix, 0.25, 0.02)


def test_identite_de_c46_en_echec_entre_dans_le_verdict(ml):
    """Sous (Gp), r̂* suit BC2 sur des prix à 3 % l'an (π* = 2 %) : l'identité de C46 tient à H′ ;
    r̂*_H écarté de 1e−4 la rompt à H : « non tenu », qui entre dans les statuts du verdict de S2
    (décision 3) ; la ligne 8-9 (s) est publiée hors de ces statuts. Mutation tuée : échec de
    l'identité seulement publié."""
    H = 1500
    prix = [1.03 ** (k / 12) for k in range(-13, H)]
    r_hat = [0.01]
    for t in range(H):
        r_hat.append(r_hat[-1] + 0.25 / 12 * (math.log1p(prix[t + 12] / prix[t] - 1.0)
                                              - math.log1p(0.02)))
    r_hat[H] += 1e-4
    f = {"r̂*": 0.0170866, "B7": 0.02, "π^e": 0.02, "B2": 0.5, "K^vol/(n_a y)": 0.5, "I^vol/y": 0.5,
         "T^cou/PIB": 0.0028, "r̄": 0.01}
    sortie = []
    statuts = ml.juger_trajectoire(_resume(ml, ml.REFERENCE, "Gp", H, r_hat, prix), None, {"Gp": f},
                                   {}, sortie)
    assert "non tenu" in statuts
    assert len(statuts) == 6 + 1  # 3 (i) (six grandeurs) et l'identité à H ; 8-9 (s) hors verdict
    assert any(x.startswith("  identité de C46 à H = 1500") and x.endswith(": non tenu") for x in sortie)
    assert any(x.startswith("  identité de C46 à H′") and x.endswith(": tenu") for x in sortie)
    assert sum(x.startswith("  [8-9 (s)]") for x in sortie) == 1


def test_publication_des_lignes_2_et_14_de_i1(ml):
    """Lignes 2 et 14 de I1 sous (G) (mineur 5 d'`audit`) : écarts après 720 et 1 440 pas publiés
    sans verdict (relatif pour la ligne 2, absolu et rapport 720/1 440 pour la ligne 14), ligne 14
    jugée à H hors des statuts de S2. Mutation tuée : pas de `PAS_I1` intervertis."""
    ref = _resume(ml, ml.REFERENCE, "G")
    sortie = []
    ml.juger_trajectoire(_resume(ml, "lambda_H ×2", "G"), ref, {}, {}, sortie)
    l14 = [x for x in sortie if x.startswith("  ligne 14 de I1, B11 (absolu)")]
    assert len(l14) == 1
    assert "après 720 pas : 2.000e-06 ; après 1440 pas : 1.000e-08" in l14[0]
    assert "rapport 720/1 440 : 200" in l14[0]
    assert sum(x.startswith("  ligne 14 de I1, B11 à H") for x in sortie) == 1
    sortie = []
    ml.juger_trajectoire(_resume(ml, "lambda_v ×2", "G"), ref, {}, {}, sortie)
    l2 = [x for x in sortie if x.startswith("  ligne 2 de I1")]
    assert [x.split(",")[1].split(" (")[0].strip() for x in l2] == ["B1", "y/v"]
    assert all("après 720 pas : 4.000e-06 ; après 1440 pas : 2.000e-08" in x for x in l2)


def test_nature_de_chaque_lecture(ml):
    """Nature publiée pour chaque lecture qui entre dans le max (Q2 de `macro`) : « nature non
    robuste » aux cas de S1, « robustesse non évaluée » hors de sa grille (3 %). Mutation tuée :
    seule la lecture retenue publiée."""
    lu = lambda n: types.SimpleNamespace(nature=n)
    lecture = lambda a, b: types.SimpleNamespace(lectures={"hausse": lu(a), "baisse": lu(b)})
    texte = ml.nature_des_lectures([(0.02, lecture("complexe", "réelle positive")),
                                    (0.03, lecture("complexe", "complexe"))], "a_I ×2",
                                   {("a_I ×2", 0.02)}, (0.0, 0.02, 0.10), ("hausse", "baisse"))
    assert texte == ("2 % : complexe (hausse), réelle positive (baisse) ; nature non robuste | "
                     "3 % : complexe (hausse), complexe (baisse) ; robustesse non évaluée (π̄ hors "
                     "de la grille de S1)")


def test_texte_du_statut_de_e8b(ml):
    """Réserves R1 et R2 de `monnaie` : ē(H) publié (palier pour C46 si « nouveau palier ») ; si
    0 < κ < 0,7, « convergence plus lente que la racine déclarée » et t½/κ ; « non concluant
    (racine) » : rapport au mainteneur. Mutation tuée : mention de rapport omise."""
    t = ml.texte_du_statut_e8b("non concluant (racine)", 0.5, 397.115, 7.4e-3)
    assert "ē(H) = +0.740000 point (palier pour C46 si le statut est « nouveau palier »" in t
    assert "convergence plus lente que la racine déclarée (t½/κ = 794.23 pas)" in t
    assert t.endswith("rapport au mainteneur")
    assert "rapport" not in ml.texte_du_statut_e8b("nouveau palier", 1.0, 397.115, 7.4e-3)

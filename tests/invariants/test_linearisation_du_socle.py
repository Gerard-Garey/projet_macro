"""Outil de linéarisation sur le socle complet, branche de référence (#231, rang 5 de la ligne 15).

**Banc** : socle complet (blocs 2 à 9 réels, `assemblage.blocs_du_socle_complet()`), tables alignées
sur le sentier du script (`socle.parametres_du_sentier`, table T1), ν_G = 1,15, état initial
résolu (`socle.etat_initial`), π̄ ∈ {0 ; 2 % ; 10 %}, pas 0, sans scénario. C'est la branche de
référence de S1 ; la grille G et les verdicts sont l'essai du rang 6, hors de ce fichier.

**Critères, écrits avant l'essai** (P428, P429 ; avis de `macro`, rang 1 de la ligne 15, § 1),
seuils lus dans l'outil, non déplacés :
- carte à 36 coordonnées réduites (23 variables flottantes, 13 niveaux du registre), résidu du
  point fixe ≤ 1e−12 ;
- huit lignes structurelles sorties (pr, N^pa, π*, ϱ̄_L en 1 ; B_CB, B_H en 1/Γ̄ ; Res, T_{F,t−1}
  en 0), hors diagonale ≤ 1e−12, |diag − c| ≤ 1e−9, dans les deux régimes ;
- côté du coude de T4 lu sur le moteur, J⁺ − J⁻ de rang 1 ;
- racines nominale (à droite) et de E^CB (à gauche) identifiées : 1e−8, 1e−7 ; une
  racine quasi double (séparation < 1e−4) n'est plus refusée : l'outil contrôle la robustesse
  de l'attribution (décision du mainteneur du 01/12/2026, #243) ;
- registre : spectre de module > 1e−3 à 13 niveaux égal à celui à 12 niveaux, R_0 sur la
  variété, à 1e−7 ;
- stabilité au pas : h ∈ {1e−5 ; 1e−7} contre 1e−6, écart de ρ_c et de λ* ≤ 1e−7, nature
  inchangée ;
- concordance avec la maquette alignée sur (L) : cinq plus grandes racines de la lecture (c) à
  1e−8, h = 1e−6, deux régimes.

ρ_c, λ*, demi-vie et période de la branche de référence sont **publiés sans verdict** (le
verdict de S1 est celui de l'essai du rang 6, visa du mainteneur, P421).
"""

import dataclasses

import numpy as np
import pytest

from nations.assemblage import socle as assemblage
from nations.moteur import ordonnanceur as ordo
from nations.moteur.phases import PHASES
from nations.observation.observateur import ObservateurNul

POINTS_PI = (0.0, 0.02, 0.10)


def _tours(x):
    """Durée en tours à une décimale, « — » si sans objet (racine réelle positive, ρ ≥ 1)."""
    return "—" if x is None else f"{x:.1f}"


def _ligne_de_lecture(regime, lu):
    """Ligne publiée sans verdict d'une lecture de S1 : ρ_c, λ*, période et demi-vie (« — » si
    sans objet, #234, point 1), identifications."""
    return (f"{regime} : ρ_c = {lu.rayon:.10f} ; λ* = {lu.racine.real:.10f} "
            f"{lu.racine.imag:+.10f}i ({lu.nature}) ; période {_tours(lu.periode)} tours ; demi-vie "
            f"{_tours(lu.demi_vie)} tours ; identifications |λ − c| : "
            + ", ".join(f"{i.nom} {i.ecart:.1e}" for i in lu.identifications))


@pytest.fixture(scope="module")
def branche(socle):
    """π̄ → (ordonnanceur, état initial) du socle complet, branche de référence."""
    rendus = {}
    for pi in POINTS_PI:
        sentier = socle.sentier(pi)
        o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(),
                           socle.parametres_du_sentier(sentier), assemblage.ENTREES_DU_SOCLE)
        rendus[pi] = (o, socle.etat_initial(sentier))
    return rendus


@pytest.fixture(scope="module")
def lectures(branche, linearisation):
    """π̄ → lecture de S1 de la branche de référence, h = 1e−6."""
    return {pi: linearisation.lecture_du_socle(e, o, pi, assemblage.ENTREES_SANS_SCENARIO)
            for pi, (o, e) in branche.items()}


@pytest.mark.parametrize("pi", POINTS_PI)
def test_lecture_du_socle_sur_la_branche_de_reference(branche, lectures, linearisation, pi,
                                                      publier):
    """Coordonnées, point fixe, lignes structurelles (B_H comprise, P429), coude de T4 et racines
    déclarées, aux seuils de P428 ; ρ_c et λ* publiés sans verdict."""
    lin_ = linearisation
    lecture = lectures[pi]
    li = lecture.linearisation
    assert len(li.noms) == 36 and sum(n.startswith("registre_prix[") for n in li.noms) == 13
    assert li.residu <= lin_.SEUIL_POINT_FIXE
    assert {s.nom for s in li.structurelles} == {"pr", "N_pa", "pi_etoile", "varrho_bar_L", "varrho_bar_D",
                                                  "B_CB", "B_H", "Res", "T_F_m1"}
    # 1/Γ̄ lu sur `facteur_de_tendance`, jamais sur le facteur du sentier du script (Q2).
    inverse = 1.0 / lin_.facteur_de_tendance("u.m.", branche[pi][0].parametres, pi)
    attendues = {"pr": 1.0, "N_pa": 1.0, "pi_etoile": 1.0, "varrho_bar_L": 1.0, "varrho_bar_D": 1.0, "B_CB": inverse,
                 "B_H": inverse, "Res": 0.0, "T_F_m1": 0.0}
    assert lecture.inverse_gamma == inverse
    for s in li.structurelles:
        assert s.valeur == attendues[s.nom]
        assert s.hors_diagonale <= lin_.SEUIL_HORS_DIAGONALE
        assert s.ecart_diagonale <= lin_.SEUIL_DIAGONALE
    assert li.rapport_rang_un <= lin_.SEUIL_RANG_UN
    coudees = [n for n, c in zip(li.noms, li.cotes, strict=True) if c != "neutre"]
    assert coudees, "aucune colonne ne franchit le coude de T4"
    lignes = []
    for regime in lin_.REGIMES:
        lu = lecture.lectures[regime]
        assert [i.nom for i in lu.identifications] == ["nominale", "E^CB"]
        for ident in lu.identifications:
            assert ident.ecart <= lin_.SEUIL_VALEUR_PROPRE
            assert ident.residu_vecteur <= lin_.SEUIL_VECTEUR_PROPRE
            assert ident.quasi_double == (ident.separation < lin_.SEPARATION)
        assert len(lu.restantes) == 34
        assert lu.nature == "complexe" and lu.periode is not None
        lignes.append(_ligne_de_lecture(regime, lu))
    publier(f"Lecture de S1, branche de référence (T1), π̄ = {100 * pi:g} % (#231, rang 5 ; "
            "sans verdict)", [
                f"36 coordonnées ; résidu du point fixe {li.residu:.1e} ; σ₂/σ₁ de J⁺ − J⁻ "
                f"{li.rapport_rang_un:.1e} ; colonnes au coude : {', '.join(coudees)} ; "
                "lignes structurelles : pire |diag − c| "
                f"{max(s.ecart_diagonale for s in li.structurelles):.1e}, hors diagonale "
                f"{max(s.hors_diagonale for s in li.structurelles):.0e}", *lignes])


@pytest.mark.parametrize("pi", POINTS_PI)
def test_registre_a_13_niveaux_contre_12_sur_la_variete(branche, linearisation, pi,
                                                       publier):
    """P428 (`macro`, § 1.1 (a)) : le spectre de module > 1e−3 de la carte à 13 niveaux égale
    celui de la carte à 12 niveaux, R_0 recalculé sur la variété, à 1e−7, dans chaque régime ;
    h = 1e−6 et seuil 1e−7 gardés (décision du mainteneur du 01/12/2026). Publiés : marge
    (seuil/écart), racine la plus écartée et son conditionnement κ sur chaque carte (cause de la
    marge mince : arrondi sur une racine mal conditionnée à 13 niveaux), et, pour information
    sans seuil, l'écart à h = 1e−5."""
    o, e = branche[pi]
    treize, douze = linearisation.linearisations_du_registre(e, o, pi,
                                                             assemblage.ENTREES_SANS_SCENARIO)
    lignes = []
    for regime in linearisation.REGIMES:
        a, b = treize.jacobienne(regime), douze.jacobienne(regime)
        paires = linearisation.appariement_de_spectres(np.linalg.eigvals(a), np.linalg.eigvals(b))
        assert paires is not None, regime
        ecart, z, _ = max(paires, key=lambda paire: paire[0])
        assert ecart <= linearisation.SEUIL_REGISTRE, (regime, ecart)
        _, kappa_13 = linearisation.conditionnement(a, z)
        _, kappa_12 = linearisation.conditionnement(b, z)
        lignes.append(f"{regime} : écart {ecart:.1e} (seuil 1e−7, marge ×"
                      f"{linearisation.SEUIL_REGISTRE / ecart:.2f}) ; racine la plus écartée "
                      f"{z.real:+.4f}{z.imag:+.4f}i, κ = {kappa_13:.1e} à 13 niveaux, "
                      f"{kappa_12:.1e} à 12")
    # Lecture d'information hors du pas de l'outil : sans les refus de P428 (#234, point 2).
    information = linearisation.ecart_du_registre(e, o, pi, assemblage.ENTREES_SANS_SCENARIO, 1e-5,
                                                  controles=False)
    lignes.append("information, sans seuil, h = 1e−5 : "
                  + " ; ".join(f"{r} {x:.1e}" for r, x in information.items()))
    publier(f"Registre à 13 contre 12 niveaux, π̄ = {100 * pi:g} %, h = 1e−6 (#231)", lignes)


def test_prix_precedent_sur_la_variete_des_etats_du_moteur(branche, linearisation):
    """La variété du contrôle du registre est tenue par tout état produit par le moteur :
    R_0 = f(g_pr) W exp(μ̃)/pr, à 1e−15 relatif, à l'état initial résolu et après trois pas
    depuis un état hors du sentier (W × 1,01)."""
    for pi in POINTS_PI:
        o, e = branche[pi]
        h = linearisation.prix_precedent_sur_la_variete(o.parametres)

        def ecart(etat, h=h):
            return abs(h({n: getattr(etat, n) for n in ("W", "mu_tilde", "pr")})
                       / etat.registre_prix[0] - 1.0)

        assert ecart(e) <= 1e-15
        etat = dataclasses.replace(e, W=e.W * 1.01)
        for _ in range(3):
            etat = ordo.executer_pas(etat, assemblage.ENTREES_SANS_SCENARIO, o, ObservateurNul())
            assert ecart(etat) <= 1e-15, pi


@pytest.mark.parametrize("pi", POINTS_PI)
def test_stabilite_au_pas(branche, linearisation, pi, publier):
    """P428 (`macro`, § 1.6 (b)) : écart de ρ_c et de λ* entre h ∈ {1e−5 ; 1e−7} et h = 1e−6
    ≤ 1e−7, dans les deux régimes, nature de λ* inchangée ; contrôles du point fixe, des lignes
    structurelles et du coude au seul pas de l'outil (lecture de la session du 01/12/2026)."""
    o, e = branche[pi]
    ecarts = linearisation.ecarts_au_pas(
        lambda h, controles: linearisation.lecture_du_socle(
            e, o, pi, assemblage.ENTREES_SANS_SCENARIO, h, controles=controles))
    assert ecarts.rayon <= linearisation.SEUIL_PAS
    assert ecarts.racine <= linearisation.SEUIL_PAS
    assert ecarts.nature_inchangee
    publier(f"Stabilité au pas, π̄ = {100 * pi:g} % (#231)", [
        f"h ∈ {{1e−5 ; 1e−7}} contre 1e−6 : |Δρ_c| ≤ {ecarts.rayon:.1e}, |Δλ*| ≤ "
        f"{ecarts.racine:.1e} (seuil 1e−7) ; nature inchangée"])


@pytest.mark.parametrize("pi", POINTS_PI)
def test_concordance_avec_la_maquette(lectures, linearisation, pi, publier):
    """P428 (`macro`, § 1.5) : |λ_moteur − λ_maquette| ≤ 1e−8 sur les cinq plus grandes racines
    de la lecture (c), maquette alignée sur (L) (rang 2), h = 1e−6, deux régimes."""
    lignes = []
    for regime in linearisation.REGIMES:
        maquette = linearisation.racines_de_la_maquette(pi, regime)
        ecart = linearisation.ecart_a_la_maquette(lectures[pi].lectures[regime], maquette)
        assert ecart <= linearisation.SEUIL_MAQUETTE, (regime, ecart)
        moteur = lectures[pi].lectures[regime].restantes[:5]
        lignes.append(f"{regime} : écart {ecart:.1e} (seuil 1e−8) ; modules moteur "
                      + " ".join(f"{abs(z):.9f}" for z in moteur) + " ; maquette "
                      + " ".join(f"{abs(z):.9f}" for z in maquette[:5]))
    publier(f"Concordance moteur–maquette, π̄ = {100 * pi:g} % (#231)", lignes)


def test_lecture_deterministe(branche, linearisation):
    """Deux lectures de la même branche rendent des jacobiennes identiques au bit."""
    o, e = branche[0.02]
    a = linearisation.lecture_du_socle(e, o, 0.02, assemblage.ENTREES_SANS_SCENARIO)
    b = linearisation.lecture_du_socle(e, o, 0.02, assemblage.ENTREES_SANS_SCENARIO)
    for regime in linearisation.REGIMES:
        assert np.array_equal(a.linearisation.jacobienne(regime),
                              b.linearisation.jacobienne(regime))


def test_lecture_sans_controles_refusee_au_pas_de_l_outil(branche, linearisation):
    """Au pas de l'outil, une lecture du socle sans les contrôles de P428 est refusée (audit,
    m-a) : aucune lecture publiée ne contourne les refus ; aux pas de stabilité, elle est admise."""
    o, e = branche[0.02]
    with pytest.raises(ValueError, match="sans les contrôles de P428"):
        linearisation.lecture_du_socle(e, o, 0.02, assemblage.ENTREES_SANS_SCENARIO, controles=False)


@pytest.mark.parametrize("matrice", [np.diag([1.02, 0.5]), np.diag([1.0, 0.5]),
                                     np.array([[1.01, -0.2], [0.2, 1.01]])])
def test_publication_d_un_rayon_sans_demi_vie(linearisation, matrice):
    """Une lecture à ρ ≥ 1 (demi-vie sans objet) se publie : « — » à la place de la demi-vie,
    jamais un `TypeError` (#234, point 1) ; la période d'une racine réelle positive aussi."""
    lu = linearisation.lire_rayon(matrice, [])
    assert lu.rayon >= 1.0 and lu.demi_vie is None
    ligne = _ligne_de_lecture("hausse", lu)
    assert "demi-vie — tours" in ligne
    assert ("période — tours" in ligne) == (lu.periode is None)

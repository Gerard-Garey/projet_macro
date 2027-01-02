"""Linéarisation numérique de la carte d'un pas (issue #112, point 4 ; critère S1, #231).

Critère écrit avant l'essai : la linéarisation retrouve une valeur propre
connue en forme fermée sur un cas d'essai, à 1e−8, y compris sur un cas à
registre (critère d'acceptation 2 de la ligne 15). Ici, sur des cartes
d'essai (valeurs propres connues, complexes comprises : carte de retards purs,
cas à registre avec racine nominale, coude de T4, lignes structurelles), sur
les facteurs de tendance par unité, les échelles de famille et les refus typés
du cahier des charges de P428 ; le cas d'essai sur le moteur (N1 dans le socle
partiel d'essai, 1 − λ_v/n_a) est dans `tests/invariants/test_socle_partiel.py`,
la lecture du socle complet dans `tests/invariants/test_linearisation_du_socle.py`.
"""

import cmath
import dataclasses
import types

import numpy as np
import pytest

from nations.etat import schema
from nations.moteur.conversions import facteur_par_pas
from nations.moteur.ouverture import GRANDEURS_OUVERTURE, GrandeurOuverture
from nations.moteur.parametres import TauxDeCroissance, varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE

SEUIL = 1e-8


def carte_lineaire(linearisation, matrice, x0, facteurs):
    """Carte affine x ↦ f ⊙ (x0 + M (x − x0)), ramenée au sentier par f : point fixe x0,
    jacobienne M."""
    matrice, x0, facteurs = (np.asarray(a, dtype=float) for a in (matrice, x0, facteurs))
    return linearisation.Carte(
        ("a", "b", "c")[:len(x0)], x0, np.where(np.abs(x0) > 0, np.abs(x0), 1.0),
        lambda x: (facteurs * (x0 + matrice @ (x - x0))) / facteurs)


@pytest.mark.parametrize("rayon, angle", [(0.9, 0.3), (0.997, 2 * np.pi / 3617), (1.02, 1.0)])
def test_paire_complexe_retrouvee(linearisation, rayon, angle):
    """Une rotation-homothétie de valeurs propres ρ e^{±iθ} : retrouvées à 1e−8, sur des
    variables d'échelles très différentes (mise à l'échelle S⁻¹ J S)."""
    m = rayon * np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    s = np.diag([1e3, 1e-2])
    carte = carte_lineaire(linearisation, s @ m @ np.linalg.inv(s), [5e3, 0.02], [1.003, 1.0])
    valeurs = linearisation.valeurs_propres(carte)
    attendues = sorted([cmath.rect(rayon, angle), cmath.rect(rayon, -angle)],
                       key=lambda z: (-abs(z), z.real, z.imag))
    assert np.max(np.abs(valeurs - np.array(attendues))) <= SEUIL
    assert linearisation.residu_point_fixe(carte) <= 1e-15


def test_valeurs_reelles_et_variable_nulle(linearisation):
    """Matrice triangulaire : valeurs propres = diagonale (0,75 ; 0,5 ; 0), une variable nulle au
    point fixe (échelle au plancher de la carte d'essai, 1)."""
    m = [[0.75, 0.2, 0.0], [0.0, 0.5, 3.0], [0.0, 0.0, 0.0]]
    carte = carte_lineaire(linearisation, m, [2.0, 0.3, 0.0], [1.0, 1.0, 1.0])
    assert carte.echelle[2] == 1.0
    valeurs = linearisation.valeurs_propres(carte)
    assert np.max(np.abs(valeurs - np.array([0.75, 0.5, 0.0]))) <= SEUIL


def test_facteurs_de_tendance_par_unite(linearisation):
    """La tendance d'un pas est lue dans l'unité, par la conversion géométrique du moteur, sur
    g_pr et g_N des tables de l'ensemble passé ; une unité sans tendance déclarée est refusée."""
    p = PARAMETRES_DE_REFERENCE
    varie = dataclasses.replace(p, production=varier(p.production, g_pr=0.03),
                                travail=varier(p.travail, g_N=0.005))
    pi = 0.1

    def f(x):
        return facteur_par_pas(TauxDeCroissance(x))

    attendus = {
        "u.m.": f(1.03 * 1.005 * 1.1 - 1), "u.v.": f(1.03 * 1.005 - 1),
        "u.v. par pas": f(1.03 * 1.005 - 1), "u.v. par personne et par pas": f(0.03),
        "personnes": f(0.005), "u.m. par personne et par pas": f(1.03 * 1.1 - 1),
        "u.m. par u.v.": f(0.1), "fraction": 1.0, "sans dimension": 1.0,
        "par an, taux de croissance": 1.0, "par an, taux de flux": 1.0,
    }
    for unite, attendu in attendus.items():
        assert linearisation.facteur_de_tendance(unite, varie, pi) == pytest.approx(
            attendu, rel=1e-15, abs=0.0), unite
    # Chaque variable d'état scalaire hors V^flux a une tendance déclarée.
    for v in schema.VARIABLES:
        if v.type is float:
            assert v.unite in linearisation.FACTEURS_PAR_UNITE, v.nom
    with pytest.raises(ValueError, match="tendance non déclarée"):
        linearisation.facteur_de_tendance("pas par tour", p, pi)


@pytest.mark.parametrize("g_n", [0.0, 0.005])
@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_facteurs_de_tendance_egaux_au_bit_a_ceux_du_moteur(linearisation, g_n, pi):
    """#125, point 2 (critère d'acceptation 4 de la ligne 15) : le facteur de tendance est composé
    comme le moteur, produit des facteurs par pas de chaque composante. Égalité au bit, à
    g_N ∈ {0 ; 0,005} et aux trois π̄, avec les grandeurs d'ouverture du moteur évaluées dans
    l'ordre de `GRANDEURS_OUVERTURE` sur une ouverture à π* = π̄ : u.m. avec Γ^e, u.v. avec
    `facteur_g`, productivité avec `facteur_g_pr`, personnes avec `facteur_g_N` ; salaire et
    prix, sans grandeur d'ouverture, avec `facteur_g_pr` · f(π̄) et f(π̄), f = `facteur_par_pas`.
    La recombinaison f[(1 + g_pr)(1 + g_N)(1 + π̄) − 1] en diffère d'un ulp à π̄ = 10 %."""
    p = PARAMETRES_DE_REFERENCE
    ensemble = dataclasses.replace(p, travail=varier(p.travail, g_N=g_n))

    class Ouverture:
        t = 0
        pi_etoile = pi
        i_L = 0.05
        i_D = 0.02

    moteur = {}
    for g in GRANDEURS_OUVERTURE:
        moteur[g.nom] = g.fonction(Ouverture(), ensemble, moteur)
    f_pi = facteur_par_pas(TauxDeCroissance(pi))
    attendus = {
        "u.m.": moteur["Gamma_e"], "u.m. par pas": moteur["Gamma_e"],
        "u.v.": moteur["facteur_g"], "u.v. par pas": moteur["facteur_g"],
        "u.v. par personne et par pas": moteur["facteur_g_pr"],
        "personnes": moteur["facteur_g_N"],
        "u.m. par personne et par pas": moteur["facteur_g_pr"] * f_pi,
        "u.m. par u.v.": f_pi,
    }
    for unite, attendu in attendus.items():
        rendu = linearisation.facteur_de_tendance(unite, ensemble, pi)
        assert rendu == attendu, (unite, rendu.hex(), attendu.hex())
    # Les unités sans tendance : exactement 1 ; toute unité déclarée est couverte.
    sans_tendance = set(linearisation.FACTEURS_PAR_UNITE) - set(attendus)
    assert all(linearisation.FACTEURS_PAR_UNITE[u] == (0, 0, 0) for u in sans_tendance)
    for unite in sans_tendance:
        assert linearisation.facteur_de_tendance(unite, ensemble, pi) == 1.0, unite


@pytest.mark.parametrize("nom", ["facteur_g_pr", "facteur_g_N", "facteur_g"])
def test_facteur_du_moteur_qui_lirait_l_etat_refuse_franchement(linearisation, monkeypatch,
                                                                 nom):
    """O1 de l'audit du rang 3 (#125, point 2) : l'outil évalue les facteurs du moteur sans état
    d'ouverture. Si une grandeur de `FACTEURS_DU_MOTEUR` se mettait à lire l'état, substituée
    ici dans `GRANDEURS_OUVERTURE`, `facteur_de_tendance` lève, pour toute unité qui la lit :
    jamais un autre facteur rendu."""
    assert nom in linearisation.FACTEURS_DU_MOTEUR
    substituees = tuple(
        GrandeurOuverture(g.nom, lambda etat, parametres, grandeurs: etat.t, g.label, g.unite)
        if g.nom == nom else g for g in linearisation.GRANDEURS_OUVERTURE)
    monkeypatch.setattr(linearisation, "GRANDEURS_OUVERTURE", substituees)
    for unite, (a, b, _) in linearisation.FACTEURS_PAR_UNITE.items():
        if (a, b) == (0, 0):
            continue
        with pytest.raises(AttributeError):
            linearisation.facteur_de_tendance(unite, PARAMETRES_DE_REFERENCE, 0.02)


@pytest.mark.parametrize("nom", ["registre_prix", "t", "V_flux_menages", "inconnu"])
def test_carte_du_moteur_refuse_une_variable_hors_de_la_carte(linearisation, nom):
    """Le registre, t et les V^flux (recalculées) ne sont pas des variables de la carte."""
    with pytest.raises(ValueError, match="variable d'état scalaire"):
        linearisation.carte_du_moteur(object(), object(), [nom], 0.02)


# --------------------------------------------------------------------------
# Critère S1 (#231) : cahier des charges de P428 et P429, cas à valeurs propres connues
# --------------------------------------------------------------------------


N_A_ESSAI = 12
F_PRIX = 1.02 ** (1.0 / N_A_ESSAI)  # tendance d'un prix sur un pas, π̄ = 2 %


def registre_au_sentier(linearisation):
    """Noms des 13 niveaux du registre et niveaux au sentier, R_u = P_{−1−u} = f^{−1−u}."""
    noms = tuple(linearisation.nom_du_registre(u) for u in range(N_A_ESSAI + 1))
    return noms, np.array([F_PRIX ** (-1 - u) for u in range(N_A_ESSAI + 1)])


def test_carte_de_retards_purs(linearisation):
    """Carte de retards purs sur les 13 niveaux du registre, ramenée au sentier par f :
    R'_u = R_{u−1} (u ≥ 1), R'_0 = C R_12^w, C tel que le sentier soit un point fixe. Dans les
    coordonnées mises à l'échelle (échelles de famille d'un prix : |x0|), la jacobienne est le
    décalage cyclique pondéré, λ^13 = w : valeurs propres ρ e^{2iπk/13}, w = ρ^13, retrouvées à
    1e−8 (module, argument et nombre)."""
    rho = 0.95
    w = rho ** (N_A_ESSAI + 1)
    noms, x0 = registre_au_sentier(linearisation)
    c = F_PRIX ** ((N_A_ESSAI + 1) * w)

    def detendue(x):
        return np.concatenate([[c * x[-1] ** w], x[:-1]]) / F_PRIX

    echelle = linearisation.echelles_de_famille(noms, x0, linearisation.Planchers(1.0, 1.0))
    assert np.array_equal(echelle, x0)
    carte = linearisation.Carte(noms, x0, echelle, detendue)
    assert linearisation.residu_point_fixe(carte) <= 1e-15
    valeurs = linearisation.valeurs_propres(carte)
    attendues = [cmath.rect(rho, 2 * np.pi * k / (N_A_ESSAI + 1)) for k in range(N_A_ESSAI + 1)]
    # Modules tous égaux : appariement au plus proche (l'ordre de `trier` départage au bruit près).
    assert linearisation.ecart_de_spectres(valeurs, attendues, 0.0) <= SEUIL


# Cas à registre : racines du polynôme compagnon choisies (racine nominale 1, −0,95, et 0,85
# e^{iπ(2k+1)/11}, k = 0 … 10, conjuguées appariées : compagnon bien conditionné, écart mesuré
# ≤ 1,7e−9 sous un bruit de 1e−10 des coefficients), et une coordonnée de taux qui lit le glissement
# R_0/R_12 − 1 sans l'alimenter.
RACINES_DU_REGISTRE = (1.0, -0.95) + tuple(cmath.rect(0.85, np.pi * (2 * k + 1) / 11)
                                           for k in range(11))
RHO_TAUX = 0.8


def carte_a_registre(linearisation):
    """Prix p = Σ a_u f^{1+u} R_u, a_u lus sur le polynôme de racines `RACINES_DU_REGISTRE`
    (Σ a_u = 1 : homogène de degré 1, racine nominale ; p = P_0 au sentier) ; registre décalé ;
    π^e' = π̄ + ρ (π^e − π̄) + κ (R_0/R_12 − 1 − π̄_glissement), homogène de degré 0 en nominal.
    Ramenée au sentier : ligne 0 de S⁻¹JS égale à (a_u), décalage de 1, compagnon."""
    a = -np.poly(RACINES_DU_REGISTRE)[1:].real
    poids = a * F_PRIX ** (1.0 + np.arange(N_A_ESSAI + 1))
    noms_r, r0 = registre_au_sentier(linearisation)
    glissement = F_PRIX ** N_A_ESSAI - 1.0
    pi_barre, kappa = 0.02, 0.3
    noms = noms_r + ("pi_e",)
    x0 = np.concatenate([r0, [pi_barre]])

    def detendue(x):
        p = np.dot(poids, x[:-1])
        pi_e = pi_barre + RHO_TAUX * (x[-1] - pi_barre) + kappa * (x[0] / x[-2] - 1.0 - glissement)
        return np.concatenate([[p], x[:-2], [pi_e]]) / np.concatenate(
            [np.full(N_A_ESSAI + 1, F_PRIX), [1.0]])

    echelle = linearisation.echelles_de_famille(noms, x0, linearisation.Planchers(1.0, 1.0))
    return linearisation.Carte(noms, x0, echelle, detendue)


def test_cas_a_registre_racine_nominale_identifiee_et_rayon(linearisation):
    """Cas à registre (critère d'acceptation 2 de la ligne 15) : les 14 valeurs propres (racines
    du compagnon, ρ du taux) retrouvées à 1e−8 ; la racine nominale identifiée par son vecteur
    propre à droite v_nom = S⁻¹x0 sur les coordonnées nominales (registre ; 0 sur π^e), puis
    retirée : ρ_c = 0,95, racine réelle négative (période 2 tours), demi-vie ln 0,5/ln 0,95."""
    carte = carte_a_registre(linearisation)
    assert carte.echelle[-1] == max(0.02, linearisation.PLANCHER_TAUX)
    assert linearisation.residu_point_fixe(carte) <= linearisation.SEUIL_POINT_FIXE
    valeurs = linearisation.valeurs_propres(carte)
    attendues = list(RACINES_DU_REGISTRE) + [RHO_TAUX]
    assert linearisation.ecart_de_spectres(valeurs, attendues, 0.0) <= SEUIL
    v = linearisation.vecteur_nominal(carte.noms, carte.x0, carte.echelle)
    assert np.array_equal(v, np.concatenate([np.ones(N_A_ESSAI + 1), [0.0]]))
    lecture = linearisation.lire_rayon(
        linearisation.jacobienne(carte),
        [linearisation.RacineDeclaree("nominale", 1.0, v, "droite")])
    (ident,) = lecture.identifications
    assert ident.ecart <= linearisation.SEUIL_VALEUR_PROPRE
    assert ident.residu_vecteur <= linearisation.SEUIL_VECTEUR_PROPRE
    assert abs(ident.separation - min(abs(1.0 - z) for z in attendues[1:])) <= SEUIL
    assert abs(lecture.racine - (-0.95)) <= SEUIL and abs(lecture.rayon - 0.95) <= SEUIL
    assert (lecture.nature, lecture.periode) == ("réelle négative", 2.0)
    assert abs(lecture.demi_vie - np.log(0.5) / np.log(0.95)) <= 1e-5
    assert len(lecture.restantes) == N_A_ESSAI + 1


# Coude de T4 d'essai : F(x) = x0 + s ⊙ (A z + e_0 max(c·z, d·z) + ½ q (Σz)²), z = S⁻¹(x − x0) ;
# « hausse » si c·z ≥ d·z (N = max(N*, rétention) choisit N*).
A_COUDE = np.array([[0.9, 0.1, -0.2, 0.05], [0.0, 0.6, 0.3, 0.1], [0.0, 0.0, -0.3, 0.2],
                    [0.0, 0.0, 0.0, 0.2]])
C_COUDE = np.array([0.05, 0.3, 0.0, 0.2])
D_COUDE = np.array([-0.1, 0.3, 0.4, 0.2])
Q_COUDE = np.array([1.0, 2.0, -1.0, 0.5])
X0_COUDE = np.array([1.0, 2.0, 0.5, 3.0])


def carte_a_coude(linearisation, second=None, regime=None, decalage=0.0):
    """Carte d'essai au coude ; `second` : (b, c2, d2), second coude ; `regime` : z ↦ côté
    (par défaut c·z ≥ d·z) ; `decalage` : écart du point fixe, relatif à l'échelle."""
    s = np.abs(X0_COUDE)

    def avec_regime(x):
        z = (x - X0_COUDE) / s
        y = (A_COUDE @ z + np.eye(4)[0] * max(C_COUDE @ z, D_COUDE @ z)
             + 0.5 * Q_COUDE * z.sum() ** 2)
        if second is not None:
            b, c2, d2 = second
            y = y + b * max(c2 @ z, d2 @ z)
        cote = bool(C_COUDE @ z >= D_COUDE @ z) if regime is None else regime(z)
        return X0_COUDE + s * (y + decalage), cote

    return linearisation.Carte(("a", "b", "c", "d"), X0_COUDE.copy(), s,
                               lambda x: avec_regime(x)[0], avec_regime)


def test_derivees_unilaterales_par_regime_au_coude(linearisation):
    """P428 (`macro`, § 1.2) : côté de chaque colonne lu aux points x0 ± h et x0 ± 2h ; colonne
    du régime en différence unilatérale du second ordre (exacte sur le terme quadratique, où la
    différence d'ordre 1 se trompe de ½ q h, 1,0e−6 mesuré) ; colonnes neutres centrées.
    Jacobiennes attendues A + e_0 cᵀ (hausse) et A + e_0 dᵀ (baisse) à 1e−8, valeurs propres
    (0,95 ; 0,6 ; −0,3 ; 0,2) et (0,8 ; …) ; J⁺ − J⁻ de rang 1."""
    carte = carte_a_coude(linearisation)
    j = linearisation.jacobiennes_par_regime(carte)
    assert j.cotes == ("hausse à droite", "neutre", "hausse à gauche", "neutre")
    assert np.max(np.abs(j.hausse - (A_COUDE + np.outer(np.eye(4)[0], C_COUDE)))) <= SEUIL
    assert np.max(np.abs(j.baisse - (A_COUDE + np.outer(np.eye(4)[0], D_COUDE)))) <= SEUIL
    assert j.rapport_rang_un <= linearisation.SEUIL_RANG_UN
    for jac, premiere in ((j.hausse, 0.95), (j.baisse, 0.8)):
        valeurs = np.sort(np.linalg.eigvals(jac).real)
        assert np.max(np.abs(valeurs - np.sort([premiere, 0.6, -0.3, 0.2]))) <= SEUIL


def test_deux_coudes_refuses(linearisation):
    """Contrôle « un seul coude » : un second coude, de direction indépendante, rend J⁺ − J⁻ de
    rang 2 : refus typé (`CoudeMultiple`), jamais une jacobienne."""
    second = (np.eye(4)[1], np.array([0.0, 0.5, 0.0, 0.0]), np.zeros(4))
    with pytest.raises(linearisation.CoudeMultiple, match="σ₂/σ₁"):
        linearisation.jacobiennes_par_regime(carte_a_coude(linearisation, second=second))


def test_cote_mele_refuse(linearisation):
    """Un côté dont les points x0 + h et x0 + 2h ne sont pas du même régime est refusé
    (`CoteIndetermine`)."""
    carte = carte_a_coude(linearisation, regime=lambda z: bool(abs(z[0]) < 1.5e-6))
    with pytest.raises(linearisation.CoteIndetermine, match="'a'"):
        linearisation.jacobiennes_par_regime(carte)


def test_cote_mele_refuse_a_tout_pas(linearisation):
    """Le côté mêlé est une condition de définition des colonnes de régime, non un contrôle de
    P428 : refusé aussi sans les contrôles, aux pas de `PAS_DE_CONTROLE` (#234, point 3)."""
    for h in linearisation.PAS_DE_CONTROLE:
        # x0 + h e_a en hausse, x0 + 2h e_a en baisse : côté mêlé au pas h.
        carte = carte_a_coude(linearisation, regime=lambda z, h=h: bool(abs(z[0]) < 1.5 * h))
        with pytest.raises(linearisation.CoteIndetermine, match="'a'"):
            linearisation.jacobiennes_par_regime(carte, pas_relatif=h, controles=False)
        with pytest.raises(linearisation.CoteIndetermine, match="'a'"):
            linearisation.linearisation_par_regime(carte, {}, h, controles=False)


def test_deux_coudes_mesures_sans_controles(linearisation):
    """Sans les contrôles (pas de stabilité), un second coude est mesuré et rendu, sans refus :
    σ₂/σ₁ au-dessus du seuil (règle « Pas des contrôles » du module)."""
    second = (np.eye(4)[1], np.array([0.0, 0.5, 0.0, 0.0]), np.zeros(4))
    j = linearisation.jacobiennes_par_regime(carte_a_coude(linearisation, second=second),
                                             controles=False)
    assert j.rapport_rang_un > linearisation.SEUIL_RANG_UN


@pytest.mark.parametrize("fonction", ["linearisations_du_registre", "ecart_du_registre"])
def test_registre_sans_controles_refuse_hors_des_pas_de_controle(linearisation, fonction):
    """Le contrôle du registre garde les refus de P428 au pas de l'outil, et à tout pas hors de
    `PAS_DE_CONTROLE` : `controles=False` y est refusé avant toute évaluation, même garde que
    `lecture_du_socle` (#234, point 2)."""
    f = getattr(linearisation, fonction)
    for h in (linearisation.PAS_RELATIF, 1e-4):
        with pytest.raises(ValueError, match="sans les contrôles de P428"):
            f(object(), object(), 0.02, pas_relatif=h, controles=False)


def carte_structurelle(linearisation, c, fuite=0.0, diagonale=None):
    """Carte au coude augmentée d'une coordonnée nulle « e », ligne c·e_e (plus `fuite`·z_a hors
    diagonale ; diagonale réelle `diagonale` si donnée), qui alimente les autres lignes."""
    base = carte_a_coude(linearisation)
    s = np.concatenate([base.echelle, [0.7]])
    diag = c if diagonale is None else diagonale

    def avec_regime(x):
        y, cote = base.avec_regime(x[:4])
        z_e = x[4] / s[4]
        y = y + base.echelle * 0.3 * z_e
        ligne_e = s[4] * (diag * z_e + fuite * (x[0] - X0_COUDE[0]) / s[0])
        return np.concatenate([y, [ligne_e]]), cote

    return linearisation.Carte(("a", "b", "c", "d", "e"), np.concatenate([X0_COUDE, [0.0]]), s,
                               lambda x: avec_regime(x)[0], avec_regime)


def test_ligne_structurelle_sortie_exactement(linearisation):
    """P428, P429 : une ligne structurelle c·e_i (coordonnée nulle, colonne en différence avant)
    sort de la carte ; la jacobienne réduite est celle de la carte au coude, ses valeurs propres
    exactes ; contrôles publiés (hors diagonale 0, |diag − c| ≤ 1e−9)."""
    c = 1.0 / 1.0016515813
    lin = linearisation.linearisation_par_regime(carte_structurelle(linearisation, c), {"e": c})
    assert lin.noms == ("a", "b", "c", "d")
    (ligne,) = lin.structurelles
    assert ligne.nom == "e" and ligne.valeur == c and ligne.hors_diagonale == 0.0
    assert ligne.ecart_diagonale <= linearisation.SEUIL_DIAGONALE
    assert np.max(np.abs(lin.jacobienne("hausse")
                         - (A_COUDE + np.outer(np.eye(4)[0], C_COUDE)))) <= SEUIL
    with pytest.raises(ValueError):
        lin.jacobienne("plein emploi")


@pytest.mark.parametrize("fuite, diagonale, motif", [(2e-12, None, "hors diagonale"),
                                                     (0.0, 0.9 + 3e-9, r"\|diag − c\|")])
def test_ligne_structurelle_non_tenue_refusee(linearisation, fuite, diagonale, motif):
    """Hors diagonale > 1e−12 ou |diag − c| > 1e−9 : la sortie n'est plus exacte, refus typé
    (`LigneStructurelleNonTenue`), seuils non déplacés."""
    carte = carte_structurelle(linearisation, 0.9, fuite=fuite, diagonale=diagonale)
    with pytest.raises(linearisation.LigneStructurelleNonTenue, match=motif):
        linearisation.linearisation_par_regime(carte, {"e": 0.9})


def test_point_fixe_non_atteint_refuse(linearisation):
    """Résidu du point fixe > 1e−12 (relatif à l'échelle) : refus typé avant toute jacobienne."""
    carte = carte_a_coude(linearisation, decalage=2e-12)
    assert linearisation.residu_point_fixe(carte) > linearisation.SEUIL_POINT_FIXE
    with pytest.raises(linearisation.PointFixeNonAtteint):
        linearisation.linearisation_par_regime(carte, {})
    assert linearisation.controler_point_fixe(carte_a_coude(linearisation)) <= 1e-15


def test_racine_a_gauche_identifiee(linearisation):
    """Racine de E^CB : vecteur propre à gauche (g J = c g). J triangulaire supérieure, e_1 est
    vecteur propre à gauche de 0,95 ; retirée, ρ_c = 0,9."""
    jac = np.array([[0.9, 0.2], [0.0, 0.95]])
    lecture = linearisation.lire_rayon(
        jac, [linearisation.RacineDeclaree("E^CB", 0.95, np.array([0.0, 1.0]), "gauche")])
    assert lecture.rayon == pytest.approx(0.9, abs=1e-15)
    assert lecture.identifications[0].residu_vecteur == 0.0


@pytest.mark.parametrize("jac, vecteur, motif", [
    (np.diag([1.0, 1.0 + 5e-9, 0.5]), [1.0, 0.0, 0.0], "2 valeurs propres"),
    (np.diag([1.0, 1.0 + 5e-5, 0.5]), [1.0, 0.0, 0.0], "racine quasi double"),
    (np.diag([1.0, 0.99, 0.5]) + np.eye(3, k=1) * 1e-6, [1.0, 1.0, 0.0], "résidu du vecteur"),
    (np.diag([0.99, 0.5, 0.2]), [1.0, 0.0, 0.0], "0 valeurs propres"),
])
def test_racine_non_attribuable(linearisation, jac, vecteur, motif):
    """Racine non attribuable (condition d'arrêt de la fiche) : deux candidates à 1e−8, une
    racine quasi double dont l'attribution change ρ_c (autre valeur propre à 5e−5 < 1e−4 de c,
    dominante : retirer l'une ou l'autre déplace ρ_c de 5e−5 > `SEUIL_PAS` ; #243), un vecteur
    propre faux, aucune candidate."""
    racine = linearisation.RacineDeclaree("nominale", 1.0, np.array(vecteur), "droite")
    with pytest.raises(linearisation.RacineNonAttribuable, match=motif):
        linearisation.lire_rayon(jac, [racine])


def test_racine_quasi_double_sans_effet_sur_le_rayon_publiee(linearisation):
    """Contrôle de robustesse de l'attribution (décision du 01/12/2026, #243) : une autre valeur
    propre à 5e−5 (< `SEPARATION`) de c = 0,5, non dominante ; retirer l'une ou l'autre laisse
    ρ_c = 0,9, λ* et sa nature inchangés : la lecture est publiée, celle de la valeur propre
    identifiée (0,5 retirée), avec la séparation et la mention « racine quasi double, sans effet
    sur ρ_c »."""
    jac = np.diag([0.5, 0.5 + 5e-5, 0.9])
    racine = linearisation.RacineDeclaree("E^CB", 0.5, np.array([1.0, 0.0, 0.0]), "gauche")
    lecture = linearisation.lire_rayon(jac, [racine])
    (ident,) = lecture.identifications
    assert ident.voisines == (1,) and ident.quasi_double
    assert ident.separation == pytest.approx(5e-5, rel=1e-9)
    assert lecture.rayon == 0.9 and lecture.racine == 0.9 and lecture.nature == "réelle positive"
    assert lecture.ecart_d_attribution == 0.0
    assert np.array_equal(lecture.restantes, [0.9, 0.5 + 5e-5])
    assert linearisation.mention_de_separation(ident) == (
        "E^CB : séparation 5.000e-05 (racine quasi double, sans effet sur ρ_c)")


def test_racine_quasi_double_attributions_croisees(linearisation):
    """Deux racines déclarées voisines l'une de l'autre (c = 0,5 et 0,50005) : le produit des
    attributions saute celle qui attribue une valeur propre aux deux racines ; l'attribution
    croisée laisse ρ_c = 0,9 : publiée. Sans voisine, `voisines` est vide, mention sans
    « quasi double » et écart d'attribution nul."""
    jac = np.diag([0.5, 0.5 + 5e-5, 0.9])
    racines = [linearisation.RacineDeclaree("a", 0.5, np.eye(3)[0], "droite"),
               linearisation.RacineDeclaree("b", 0.5 + 5e-5, np.eye(3)[1], "droite")]
    lecture = linearisation.lire_rayon(jac, racines)
    assert [i.voisines for i in lecture.identifications] == [(1,), (0,)]
    assert lecture.rayon == 0.9 and lecture.ecart_d_attribution == 0.0
    seule = linearisation.lire_rayon(np.diag([0.5, 0.7, 0.9]), racines[:1])
    assert seule.identifications[0].voisines == () and seule.ecart_d_attribution == 0.0
    assert linearisation.mention_de_separation(seule.identifications[0]) == "a : séparation 2.000e-01"


def test_racine_quasi_double_dominante_refusee(linearisation):
    """Contrôle de robustesse (#243) : c = 0,99 et sa voisine 0,99004 dominent la paire
    0,5 ± 0,1i ; retirer l'une ou l'autre déplace ρ_c et λ* de 4e−5 > `SEUIL_PAS` : refus."""
    jac = np.array([[0.99, 0.0, 0.0, 0.0], [0.0, 0.99 + 4e-5, 0.0, 0.0],
                    [0.0, 0.0, 0.5, 0.1], [0.0, 0.0, -0.1, 0.5]])
    racine = linearisation.RacineDeclaree("E^CB", 0.99, np.eye(4)[0], "gauche")
    with pytest.raises(linearisation.RacineNonAttribuable, match="racine quasi double"):
        linearisation.lire_rayon(jac, [racine])


def test_echelles_de_famille(linearisation):
    """P428 (`macro`, § 1.6 (a)) : s_i = max(|x0_i| ; plancher de famille) : taux 0,01 (i_D ≈
    8,7e−18 à π̄ = 0), montant au PIB du pas, volume à la production du pas ; prix et salaire
    sans plancher ; une coordonnée sans plancher et nulle est refusée."""
    planchers = linearisation.Planchers(0.95, 0.9)
    noms = ("i_D", "B_CB", "D_H", "y_m1", "W", "registre_prix[3]")
    x0 = np.array([8.67e-18, 0.0, 8.17, 0.5, 0.62, 0.99])
    assert np.array_equal(linearisation.echelles_de_famille(noms, x0, planchers),
                          [0.01, 0.95, 8.17, 0.9, 0.62, 0.99])
    with pytest.raises(ValueError, match="'W'"):
        linearisation.echelles_de_famille(("W",), np.array([0.0]), planchers)


def test_coordonnees_et_lignes_structurelles_du_socle(linearisation):
    """P428 : 45 coordonnées (32 variables flottantes hors V^flux, 13 niveaux du registre), dont
    9 lignes structurelles (ϱ̄_D depuis #340 ; P429 : B_H en 1/Γ̄, Γ̄ lu par `facteur_de_tendance`) ; les 36
    restantes sont les 23 variables et les 13 niveaux de l'avis de `macro`, § 1.1 (c)."""
    p = PARAMETRES_DE_REFERENCE
    tous = linearisation.coordonnees_du_socle(N_A_ESSAI)
    structurelles = linearisation.lignes_structurelles_du_socle(p, 0.02)
    inverse = 1.0 / linearisation.facteur_de_tendance("u.m.", p, 0.02)
    assert structurelles == {"pr": 1.0, "N_pa": 1.0, "pi_etoile": 1.0, "varrho_bar_L": 1.0, "varrho_bar_D": 1.0,
                             "B_CB": inverse, "B_H": inverse, "Res": 0.0, "T_F_m1": 0.0}
    reduites = [n for n in tous if n not in structurelles]
    assert len(tous) == 45 and len(reduites) == 36
    assert reduites[:23] == ["D_H", "D_F", "L", "B_Bk", "L_CB", "M_G", "K", "IN", "v_e", "IN_vol",
                             "K_vol", "W", "U", "N", "mu_tilde", "YD_m1", "ti", "y_m1", "i_L",
                             "i_D", "pi_e", "r_hat_etoile", "Y_HS_m1"]
    assert reduites[23:] == [f"registre_prix[{u}]" for u in range(13)]


def test_gradient_de_e_cb_et_vecteur_nominal(linearisation):
    """Gradient de E^CB = B_CB + L^CB − Res − M^G lu sur `valeur_nette_stock`, mis à l'échelle ;
    vecteur nominal S⁻¹x0 sur les seules coordonnées nominales (u.m., salaire, registre)."""
    noms = ("B_CB", "L_CB", "Res", "M_G", "D_H", "pi_e", "W", "registre_prix[0]", "v_e")
    echelle = np.array([2.0, 1.0, 1.0, 4.0, 1.0, 1.0, 1.0, 1.0, 1.0])
    g = linearisation.gradient_de_valeur_nette(noms, echelle, "banque_centrale")
    assert np.array_equal(g, [2.0, 1.0, -1.0, -4.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    x0 = np.array([0.0, 0.25, 0.0, 0.5, 8.0, 0.02, 0.6, 0.99, 0.95])
    v = linearisation.vecteur_nominal(noms, x0, echelle)
    assert np.array_equal(v, [0.0, 0.25, 0.0, 0.125, 8.0, 0.0, 0.6, 0.99, 0.0])


def test_carte_du_moteur_refuse_un_niveau_hors_du_registre(linearisation):
    """Niveau du registre hors de [0 ; n_a], R_0 en coordonnée alors qu'il est recalculé sur la
    variété, coordonnée en double : refusés avant toute évaluation."""
    etat = types.SimpleNamespace(registre_prix=(1.0,) * 13)
    for noms, options in ((["registre_prix[13]"], {}),
                          (["registre_prix[0]"], {"prix_precedent": lambda champs: 1.0}),
                          (["registre_prix[2]", "registre_prix[2]"], {})):
        with pytest.raises(ValueError):
            linearisation.carte_du_moteur(etat, object(), noms, 0.02, **options)
    assert linearisation.niveau_du_registre("registre_prix[12]") == 12
    assert linearisation.niveau_du_registre("registre_prix") is None


def test_controle_d_activite(linearisation):
    """P428 : valeur relue dans la table du moteur = base × f exactement, taux annuel compris ;
    sinon refus typé (`VariationInactive`)."""
    p = PARAMETRES_DE_REFERENCE
    base = p.production.lambda_v.valeur
    varie = dataclasses.replace(p, production=varier(p.production, lambda_v=base * 2.0),
                                travail=varier(p.travail, beta=p.travail.beta * 0.5))
    linearisation.controler_activite(varie, {("production", "lambda_v"): base * 2.0,
                                             ("travail", "beta"): p.travail.beta * 0.5})
    with pytest.raises(linearisation.VariationInactive, match="lambda_v"):
        linearisation.controler_activite(p, {("production", "lambda_v"): base * 2.0})


@pytest.mark.parametrize("rayon, verdict", [(1 - 2e-6, "< 1"), (1 - 1e-6, "indéterminé"),
                                            (1 + 5e-7, "indéterminé"), (1 + 1e-6, "non tenu")])
def test_verdict_s1(linearisation, rayon, verdict):
    """P428 : « < 1 » si ρ_c < 1 − 1e−6 ; « non tenu » si ρ_c ≥ 1 + 1e−6 ; « indéterminé »
    entre les deux."""
    assert linearisation.verdict_s1(rayon) == verdict


@pytest.mark.parametrize("rayon", [float("nan"), float("inf"), float("-inf")])
def test_verdict_s1_refuse_un_rayon_non_fini(linearisation, rayon):
    """Un rayon non fini n'est pas une lecture : refus typé, jamais « indéterminé » ni « non
    tenu » (#234, point 4)."""
    with pytest.raises(linearisation.LinearisationRefusee, match="non fini"):
        linearisation.verdict_s1(rayon)


def test_ecart_de_spectres_et_a_la_maquette(linearisation):
    """Contrôle du registre : écart des spectres de module > 1e−3, appariés au plus proche,
    infini si leurs nombres diffèrent ; concordance : écart des cinq plus grandes racines."""
    a = [0.5, 0.2 + 0.1j, 0.2 - 0.1j, 1e-4, 0.0]
    b = [0.2 - 0.1j + 3e-9, 0.5, 0.2 + 0.1j, 0.0, 2e-4]
    assert linearisation.ecart_de_spectres(a, b) == pytest.approx(3e-9, rel=1e-6)
    assert linearisation.ecart_de_spectres(a, b + [0.3]) == np.inf
    lecture = linearisation.lire_rayon(np.diag([1.0, 0.9, 0.8, 0.7, 0.6, 0.5]), [
        linearisation.RacineDeclaree("nominale", 1.0, np.eye(6)[0], "droite")])
    assert linearisation.ecart_a_la_maquette(lecture, [0.5, 0.6, 0.7, 0.8 + 2e-9, 0.9]) \
        == pytest.approx(2e-9, rel=1e-6)
    with pytest.raises(ValueError):
        linearisation.ecart_a_la_maquette(lecture, [0.9, 0.8])


def test_ecarts_au_pas(linearisation):
    """Stabilité au pas : écarts de ρ_c et de λ* entre h ∈ {1e−5 ; 1e−7} et 1e−6, pire des deux
    régimes, nature comparée. Carte d'essai : ρ_c = 0,9 + 10 h (hausse), 0,8 (baisse)."""
    def lire(h, controles):
        assert controles == (h == linearisation.PAS_RELATIF)
        lectures = {r: linearisation.lire_rayon(
            np.diag([1.0, 0.9 + 10.0 * h if r == "hausse" else 0.8, 0.3]),
            [linearisation.RacineDeclaree("nominale", 1.0, np.eye(3)[0], "droite")])
            for r in linearisation.REGIMES}
        return linearisation.LectureDuSocle(0.02, 1.0, None, lectures)

    ecarts = linearisation.ecarts_au_pas(lire)
    assert ecarts.rayon == pytest.approx(9e-5, rel=1e-9)
    assert ecarts.racine == pytest.approx(9e-5, rel=1e-9) and ecarts.nature_inchangee


def test_constantes_approuvees(linearisation):
    """Constantes de l'outil figées à leur valeur approuvée avant l'essai (P428 ; décisions du
    mainteneur du 01/12/2026 : rang un 1e−7, registre à h = 1e−6 et 1e−7) : une mutation d'un
    seuil lu par les tests échoue ici (constat M1 d'`audit`)."""
    approuvees = {
        "PAS_RELATIF": 1e-6, "PAS_DE_CONTROLE": (1e-5, 1e-7), "PLANCHER_TAUX": 0.01,
        "SEUIL_POINT_FIXE": 1e-12, "SEUIL_HORS_DIAGONALE": 1e-12, "SEUIL_DIAGONALE": 1e-9,
        "SEUIL_VALEUR_PROPRE": 1e-8, "SEUIL_VECTEUR_PROPRE": 1e-7, "SEPARATION": 1e-4,
        "SEUIL_REGISTRE": 1e-7, "MODULE_DU_REGISTRE": 1e-3, "SEUIL_PAS": 1e-7,
        "SEUIL_MAQUETTE": 1e-8, "NOMBRE_DE_RACINES_COMPAREES": 5,
        "BANDE_D_INDETERMINATION": 1e-6, "SEUIL_RANG_UN": 1e-7,
        "SEUIL_PARTIE_IMAGINAIRE": 1e-12, "REGIMES": ("hausse", "baisse"),
        "VARIABLES_DU_COUDE": ("N_suivant", "N_etoile"),
    }
    for nom, valeur in approuvees.items():
        assert getattr(linearisation, nom) == valeur, nom


def test_nature_au_seuil_de_partie_imaginaire(linearisation):
    """Racine complexe si |Im λ| > 1e−12 : une partie imaginaire de 4e−3 (ordre de λ* au socle)
    est complexe, une de 1e−13 réelle."""
    assert linearisation.nature_racine(complex(0.9975, -4e-3))[0] == "complexe"
    assert linearisation.nature_racine(complex(0.9975, 1e-13)) == ("réelle positive", None)


def test_aucun_coude_refuse(linearisation):
    """Rang 0 : aucune colonne ne franchit le coude (côté uniforme) ; T4 n'est pas à son coude,
    ce que P428 suppose : refus typé (`AucunCoude`) ; sans contrôles, jacobiennes rendues."""
    carte = carte_a_coude(linearisation, regime=lambda z: True)
    with pytest.raises(linearisation.AucunCoude):
        linearisation.jacobiennes_par_regime(carte)
    j = linearisation.jacobiennes_par_regime(carte, controles=False)
    assert set(j.cotes) == {"neutre"}


def test_sans_controles_mesures_rendues_sans_refus(linearisation):
    """`controles=False` (lectures aux pas de stabilité) : point fixe, ligne structurelle et coude
    hors de leurs seuils sont mesurés et rendus, sans refus."""
    carte = carte_structurelle(linearisation, 0.9, fuite=2e-12)
    lin = linearisation.linearisation_par_regime(carte, {"e": 0.9}, controles=False)
    assert lin.structurelles[0].hors_diagonale > linearisation.SEUIL_HORS_DIAGONALE
    second = (np.eye(4)[1], np.array([0.0, 0.5, 0.0, 0.0]), np.zeros(4))
    j = linearisation.jacobiennes_par_regime(carte_a_coude(linearisation, second=second),
                                             controles=False)
    assert j.rapport_rang_un > linearisation.SEUIL_RANG_UN
    decalee = carte_a_coude(linearisation, decalage=2e-12)
    assert linearisation.linearisation_par_regime(decalee, {}, controles=False).residu > 1e-12


def test_colonnes_vides_refusees(linearisation):
    """Audit, m4 : `jacobiennes_par_regime` sans colonne à dériver est refusée en tête
    (`LinearisationRefusee`), jamais un `IndexError` sur les valeurs singulières."""
    carte = carte_a_coude(linearisation)
    with pytest.raises(linearisation.LinearisationRefusee, match="aucune colonne"):
        linearisation.jacobiennes_par_regime(carte, colonnes=())


@pytest.mark.parametrize("pas", [1e-6, 2e-6, 1.0000001e-6, 1e-8])
def test_lecture_sans_controles_refusee_hors_des_pas_de_controle(linearisation, pas):
    """Audit, m3 : `lecture_du_socle(..., controles=False)` est refusée à tout pas hors de
    `PAS_DE_CONTROLE` (pas de l'outil compris), avant toute évaluation de la carte."""
    assert pas not in linearisation.PAS_DE_CONTROLE
    with pytest.raises(ValueError, match="sans les contrôles de P428"):
        linearisation.lecture_du_socle(None, None, 0.02, pas_relatif=pas, controles=False)


def test_carte_sans_observation_du_coude_refusee(linearisation):
    """Une carte sans `avec_regime` n'a pas de jacobiennes par régime : refus typé."""
    carte = carte_lineaire(linearisation, np.eye(2) * 0.5, [1.0, 2.0], [1.0, 1.0])
    with pytest.raises(linearisation.LinearisationRefusee, match="sans observation du coude"):
        linearisation.jacobiennes_par_regime(carte)


def _etat_et_pas_d_essai(linearisation, monkeypatch, variables):
    """État d'essai (positions, V^flux, registre, π^e) et `executer_pas` substitué qui rend
    l'état tel quel et relève une `FinDePas` portant `variables`."""
    from nations.noyau import catalogue as cat
    from nations.observation.observateur import FinDePas
    champs = ([(p, float, 1.0) for p in cat.NOMS_POSTES]
              + [(v, float, 0.0) for v in cat.VALEUR_NETTE_FLUX.values()]
              + [("registre_prix", tuple, (1.0,) * 13), ("pi_e", float, 0.02)])
    etat = dataclasses.make_dataclass("EtatDEssai", [(n, t, dataclasses.field(default=d))
                                                     for n, t, d in champs], frozen=True)()

    def executer(etat_ouverture, entrees, ordonnanceur, observateur):
        observateur.relever(FinDePas(0, etat_ouverture, tuple(variables.items()), ()))
        return etat_ouverture

    monkeypatch.setattr(linearisation, "executer_pas", executer)
    return etat, types.SimpleNamespace(parametres=PARAMETRES_DE_REFERENCE)


def test_variables_du_coude_absentes_refusees(linearisation, monkeypatch):
    """Un pas qui ne publie pas `N_suivant` et `N_etoile` ne permet pas de lire le côté du coude :
    refus typé à l'évaluation, jamais un régime supposé."""
    etat, ordonnanceur = _etat_et_pas_d_essai(linearisation, monkeypatch, {"p": 1.0})
    carte = linearisation.carte_du_moteur(etat, ordonnanceur, ["pi_e"], 0.02,
                                          planchers=linearisation.Planchers(1.0, 1.0))
    with pytest.raises(linearisation.LinearisationRefusee, match="variables du coude"):
        carte.avec_regime(carte.x0)


@pytest.mark.parametrize("variables", [{"p": 1.0, "v": 0.0, "y": 0.9},
                                       {"p": 1.0, "v": 0.9, "y": 0.0},
                                       {"p": float("nan"), "v": 0.9, "y": 0.9}])
def test_planchers_non_strictement_positifs_refuses(linearisation, monkeypatch, variables):
    """PIB du pas (p v + ΔIN) ou production du pas nul ou non fini : refus, jamais un plancher
    nul qui laisserait une échelle nulle."""
    etat, ordonnanceur = _etat_et_pas_d_essai(linearisation, monkeypatch, variables)
    with pytest.raises(ValueError, match="planchers non strictement positifs"):
        linearisation.planchers_du_pas(etat, ordonnanceur)

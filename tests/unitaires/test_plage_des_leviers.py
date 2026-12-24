"""Tests de l'outil `outils/plage_des_leviers.py` (#299, constat CV-1).

Bornes et motifs de la plage admissible des leviers budgétaires, taux directeur nul, sensibilités de long terme :
valeurs destinées à la spécification, tenues à la précision affichée. Le lien au texte (valeurs lues hors de
`\\barre{…}`) reste à écrire avec le commit `docs:` qui les publiera. Les propriétés (signes, ordre, linéarité de la
fermeture) et la seconde route (balayage d'`outils/etat_stationnaire.py`) ne dépendent pas de ces valeurs.
"""

import importlib.util
import math
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
B_NEGATIVE = "dette publique brute négative (B < 0)"
AUCUNE = "aucune racine"
C51 = "condition C51 (r̂* ≤ −5 %)"
DOMAINE = "domaine du levier"
TAUX = "taux directeur négatif"


@pytest.fixture(scope="module")
def outil():
    spec = importlib.util.spec_from_file_location("plage_des_leviers", RACINE / "outils" / "plage_des_leviers.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def references(outil):
    return {pi: outil.reference(pi) for pi in (0.0, 0.02, 0.10)}


@pytest.fixture(scope="module")
def plages(outil, references):
    return {(pi, levier.nom): outil.plage(ref, levier) for pi, ref in references.items() for levier in outil.LEVIERS}


# (π*, levier) : (borne basse, motif), (borne haute, motif), (borne basse à taux ≥ 0, motif), (borne haute, motif) ;
# τ_H et θ_Tr en %, θ_G en multiplicateur, aux décimales de la sortie.
BORNES = {
    (0.0, "tau_H"): ((20.835, AUCUNE), (26.351, B_NEGATIVE), (20.835, AUCUNE), (25.406, TAUX)),
    (0.0, "theta_G"): ((0.9467, B_NEGATIVE), (1.1880, AUCUNE), (0.9843, TAUX), (1.1880, AUCUNE)),
    (0.0, "theta_Tr"): ((0.0, DOMAINE), (4.185, AUCUNE), (0.0, DOMAINE), (4.185, AUCUNE)),
    (0.02, "tau_H"): ((20.964, AUCUNE), (27.788, B_NEGATIVE), (20.964, AUCUNE), (26.302, TAUX)),
    (0.02, "theta_G"): ((0.8946, B_NEGATIVE), (1.1814, AUCUNE), (0.9515, TAUX), (1.1814, AUCUNE)),
    (0.02, "theta_Tr"): ((0.0, DOMAINE), (4.056, AUCUNE), (0.0, DOMAINE), (4.056, AUCUNE)),
    (0.10, "tau_H"): ((21.313, AUCUNE), (27.931, C51), (21.313, AUCUNE), (27.931, C51)),
    (0.10, "theta_G"): ((0.8968, C51), (1.1676, AUCUNE), (0.8968, C51), (1.1676, AUCUNE)),
    (0.10, "theta_Tr"): ((0.0, DOMAINE), (3.725, AUCUNE), (0.0, DOMAINE), (3.725, AUCUNE)),
}


@pytest.mark.parametrize("cle", BORNES)
def test_bornes_et_motifs(plages, cle):
    p = plages[cle]
    echelle, decimales = (1, 4) if cle[1] == "theta_G" else (100, 3)
    obtenu = tuple((round(echelle * b.valeur, decimales), b.motif)
                   for b in (p.basse, p.haute, p.basse_taux, p.haute_taux))
    assert obtenu == BORNES[cle]


def test_bornes_separent_admis_et_refuse(outil, references, plages):
    """De part et d'autre de chaque borne, à deux largeurs de bissection : admis dedans, refusé dehors."""
    pas = 2 * outil.LARGEUR_BORNE
    for (pi, levier), p in plages.items():
        for borne, vers_dedans in ((p.basse, 1), (p.haute, -1)):
            if borne.motif == DOMAINE:
                assert outil.arrivee(references[pi], levier, borne.valeur).motifs == ()
                continue
            assert outil.arrivee(references[pi], levier, borne.valeur + vers_dedans * pas).motifs == ()
            assert outil.arrivee(references[pi], levier, borne.valeur - vers_dedans * pas).motifs == (borne.motif,)


# (π*, pas) : écarts (r̂*, i_CB) en points, à 4 décimales, et (dette, I, C, G) en points de PIB, à 2 décimales.
SENSIBILITES = {
    (0.0, "τ_H − 1 point"): (3.0235, 3.0235, 18.00, -3.00, 3.00, 0.0),
    (0.0, "θ_G × 1,01"): (0.6832, 0.6832, 4.21, -0.74, 0.52, 0.22),
    (0.0, "θ_Tr + 1 point"): (3.4130, 3.4130, 20.02, -3.34, 3.34, 0.0),
    (0.02, "τ_H − 1 point"): (3.1323, 3.1949, 15.21, -3.09, 3.09, 0.0),
    (0.02, "τ_H + 1 point"): (-2.3543, -2.4014, -14.22, 2.89, -2.89, 0.0),
    (0.02, "θ_G × 1,01"): (0.7087, 0.7228, 3.53, -0.77, 0.55, 0.22),
    (0.02, "θ_G × 0,99"): (-0.6706, -0.6840, -3.53, 0.77, -0.55, -0.22),
    (0.02, "θ_G + 1 point"): (3.5937, 3.6656, 16.02, -3.49, 2.49, 1.00),
    (0.02, "θ_G − 1 point"): (-2.7879, -2.8437, -16.02, 3.49, -2.49, -1.00),
    (0.02, "θ_Tr + 1 point"): (3.5381, 3.6089, 16.91, -3.44, 3.44, 0.0),
    (0.10, "τ_H − 1 point"): (3.4739, 3.8213, 10.70, -3.37, 3.37, 0.0),
    (0.10, "θ_G × 1,01"): (0.7692, 0.8461, 2.39, -0.83, 0.61, 0.22),
    (0.10, "θ_Tr + 1 point"): (3.9079, 4.2987, 11.84, -3.73, 3.73, 0.0),
}


def test_sensibilites(outil, references):
    obtenu = {}
    for pi, ref in references.items():
        for libelle, levier, valeur in outil.pas_unitaires(ref):
            _, d = outil.sensibilite(ref, levier, valeur)
            obtenu[pi, libelle] = (*(round(d[k], 4) for k in ("r", "i_CB")),
                                   *(round(d[k], 2) + 0.0 for k in ("dette", "I", "C", "G")))
    assert {cle: obtenu[cle] for cle in SENSIBILITES} == SENSIBILITES


def test_signes_et_bouclage(outil, references):
    """Une relance permanente (barème abaissé, dépense ou transferts relevés) élève r̂*, i_CB, la dette et C et
    abaisse I ; un resserrement fait l'inverse. À production et PIB inchangés, ΔC + ΔI + ΔG = 0."""
    for ref in references.values():
        for libelle, levier, valeur in outil.pas_unitaires(ref):
            a, d = outil.sensibilite(ref, levier, valeur)
            assert a.motifs == ()
            relance = valeur < ref.par.tau_H if levier == "tau_H" else valeur > (levier == "theta_G")
            sens = 1 if relance else -1
            assert all(sens * d[k] > 0 for k in ("r", "i_CB", "dette", "C", "deficit")), libelle
            assert sens * d["I"] < 0
            assert abs(d["C"] + d["I"] + d["G"]) <= 1e-10  # en % du PIB, soit 1e−12 du PIB


def test_point_publie_theta_g(outil, references):
    """Point publié de `tab:verdict-88` : θ_G × 1,01 à π* = 2 % donne r̂* = 1,7087 %."""
    a = outil.arrivee(references[0.02], "theta_G", 1.01)
    assert a.motifs == () and round(100 * a.r, 4) == 1.7087
    assert round(100 * (a.r - 0.01), 7) == 0.7086610


# (π*, levier, valeur) : r̂* et I/PIB en %, à 2 décimales ; None sans racine.
ILLUSTRATION = {
    (0.02, "tau_H", 0.24): (4.13, 10.86), (0.02, "tau_H", 0.23): (8.69, 7.55), (0.02, "tau_H", 0.22): (16.67, 3.98),
    (0.02, "tau_H", 0.21): (58.35, 0.14), (0.10, "tau_H", 0.21): None,
}


def test_points_d_illustration(outil, references):
    """Points du tableau (d) cités par le constat CV-1, dont un point hors de la plage à π* = 10 %."""
    for (pi, levier, x), attendu in ILLUSTRATION.items():
        assert x in outil.POINTS_D_ILLUSTRATION[levier]
        a = outil.arrivee(references[pi], levier, x)
        if attendu is None:
            assert a.motifs == (AUCUNE,)
        else:
            assert (round(100 * a.r, 2), round(100 * a.etat.I / a.etat.PIB, 2)) == attendu


def test_forme_fermee_du_taux_neutre(outil, references, plages):
    """r̂* = r̄ − (1/ζ) ln[(x_max − x)/(x_max − x_réf)] : exacte pour θ_G et θ_Tr (à 1e−7 par an, x_max étant connu à
    1e−10), d'où ln 2/ζ à mi-chemin à tout π* ; approchée pour τ_H (4,56 contre 4,13 % à 24 %, π* = 2 %)."""
    for (pi, nom), p in plages.items():
        ref, levier = references[pi], p.levier
        x_max = (p.basse if nom == "tau_H" else p.haute).valeur
        milieu = (levier.reference + x_max) / 2
        assert outil.formule_fermee(ref, levier, milieu, x_max) == pytest.approx(0.01 + math.log(2) / 8, abs=1e-12)
        if nom == "tau_H":
            continue
        for x in (*outil.POINTS_D_ILLUSTRATION[nom], milieu):
            a = outil.arrivee(ref, nom, x)
            if a.etat is not None:
                assert abs(outil.formule_fermee(ref, levier, x, x_max) - a.r) <= 1e-7, (pi, nom, x)
    p = plages[0.02, "tau_H"]
    approchee = outil.formule_fermee(references[0.02], p.levier, 0.24, p.basse.valeur)
    assert (round(100 * approchee, 2), round(100 * outil.arrivee(references[0.02], "tau_H", 0.24).r, 2)) == (4.56, 4.13)


# (π*, pas) : ΔV_H, −Δ(L − D_F), ΔE^Bk, ΔD_c en points de PIB annuel ; part du crédit net en %.
DECOMPOSITION = {
    (0.02, "τ_H − 1 point"): (3.48, 13.80, -2.07, 15.21, 91), (0.02, "θ_G + 1 point"): (2.80, 15.55, -2.33, 16.02, 97),
}
PARTS_DU_CREDIT_NET = {  # en %, selon π* : barème et transferts, puis dépense
    0.0: (96, 101), 0.02: (91, 97), 0.10: (76, 84),
}


def test_decomposition_de_la_dette(outil, references):
    """Identité ΔD_c = ΔV_H − Δ(L − D_F) + ΔE^Bk à 1e−10 point près, valeurs et part du crédit net (tableau (e))."""
    obtenu = {}
    for pi, ref in references.items():
        avant = outil.decomposition_dette(outil._etat(ref.par, ref.par.rbar, ref.etat["rho_L"]))
        for libelle, levier, valeur in outil.pas_unitaires(ref):
            apres = outil.decomposition_dette(outil.arrivee(ref, levier, valeur).etat)
            d = {k: apres[k] - avant[k] for k in avant}
            assert abs(d["V_H"] + d["credit_net"] + d["E_Bk"] - d["dette"]) <= 1e-10
            part = round(100 * d["credit_net"] / d["dette"])
            assert part == PARTS_DU_CREDIT_NET[pi][levier == "theta_G"], (pi, libelle)
            obtenu[pi, libelle] = (*(round(x, 2) for x in d.values()), part)
    assert {cle: obtenu[cle] for cle in DECOMPOSITION} == DECOMPOSITION


def test_reference_retrouvee(outil, references):
    for ref in references.values():
        for levier in outil.LEVIERS:
            a = outil.arrivee(ref, levier.nom, levier.reference)
            assert a.motifs == () and abs(a.u - 1) <= 1e-12 and abs(a.r - ref.par.rbar) <= 1e-13


@pytest.mark.parametrize(("levier", "valeur", "motif"), [
    ("tau_H", 0.205, AUCUNE), ("theta_G", 1.20, AUCUNE), ("theta_Tr", 0.045, AUCUNE),
    ("tau_H", 0.28, B_NEGATIVE), ("theta_G", 0.89, B_NEGATIVE),
])
def test_contre_epreuve_hors_plage(outil, references, levier, valeur, motif):
    """Hors de la plage, la route d'`outils/etat_stationnaire.py` refuse aussi : balayage sans racine, ou
    `HorsDomaine` sur B à la racine trouvée."""
    ref = references[0.02]
    assert outil.arrivee(ref, levier, valeur).motifs == (motif,)
    par, theta = outil.parametres(ref, levier, valeur)
    racines = outil.es.resoudre_alpha(par, theta, ref.etat["rho_L"])["racines"]
    if motif == AUCUNE:
        assert racines == []
    else:
        assert len(racines) == 1
        with pytest.raises(outil.es.HorsDomaine, match="^B = "):
            outil.es.etat_stationnaire(par, r_neutre=racines[0]["r"], rho_bar_L=ref.etat["rho_L"])


@pytest.mark.parametrize(("pi", "levier", "valeur"), [
    (0.0, "tau_H", 0.26), (0.02, "tau_H", 0.22), (0.02, "theta_G", 0.90), (0.10, "theta_G", 1.15),
    (0.02, "theta_Tr", 0.04),
])
def test_racine_egale_a_celle_du_balayage(outil, references, pi, levier, valeur):
    ref = references[pi]
    par, theta = outil.parametres(ref, levier, valeur)
    res = outil.es.resoudre_alpha(par, theta, ref.etat["rho_L"])
    assert len(res["racines"]) == 1 and res["poles"] == []
    assert abs(res["racines"][0]["r"] - outil.arrivee(ref, levier, valeur).r) <= 1e-10


def test_fermeture_lineaire_en_u(outil, references):
    """Fondement de « aucune racine, quel que soit r̂* » : θ_G = α + β u sur le résolveur, de r̂* = −60 % à 800 %, avec
    β < 0 aux bornes ; α décroît linéairement en θ_Tr et β n'en dépend pas (absence de plage au-delà de la grille)."""
    for ref in references.values():
        for levier, valeur in (("tau_H", 0.25), ("tau_H", 0.21), ("theta_Tr", 0.04)):
            par, _ = outil.parametres(ref, levier, valeur)
            alpha, beta = outil.coefficients(par, ref.etat["rho_L"])
            assert beta < 0
            for r in (-0.60, -0.30, -0.05, 0.0, 0.05, 0.5, 1.0, 3.0, 8.0):
                u = math.exp(-par.zeta * (r - par.rbar))
                etat = outil._etat(par, r, ref.etat["rho_L"])
                assert abs(etat.theta_G - (alpha + beta * u)) <= 1e-12 * max(1.0, u)
        (a0, b0), (a1, b1), (a2, b2) = (
            outil.coefficients(outil.parametres(ref, "theta_Tr", x)[0], ref.etat["rho_L"]) for x in (0.0, 1.0, 2.0))
        assert a1 < a0 and abs((a2 - a1) - (a1 - a0)) <= 1e-12 and max(abs(b1 - b0), abs(b2 - b0)) <= 1e-12


def test_seuils_du_taux_directeur_et_de_la_dette(plages):
    """À chaque seuil, la grandeur nommée est nulle (en fraction par an, et en part du PIB annuel)."""
    for p in plages.values():
        for libelle, _, a in p.seuils:
            if libelle == "taux directeur nul":
                assert abs(a.etat.i_CB) <= 1e-8
            elif libelle == B_NEGATIVE:
                assert abs(a.etat.B / (12 * a.etat.PIB)) <= 1e-8
            elif libelle == C51:
                assert abs(a.r + 0.05) <= 1e-8


def test_refus_hors_domaine(outil, references):
    ref = references[0.02]
    for levier, valeur in (("tau_H", 1.0), ("tau_H", -0.01), ("theta_G", -0.01), ("theta_G", math.nan),
                           ("theta_Tr", -0.01)):
        with pytest.raises(outil.es.HorsDomaine):
            outil.arrivee(ref, levier, valeur)
    with pytest.raises(outil.es.HorsDomaine, match="φ = 1"):
        outil.coefficients(outil.replace(ref.par, phi=0.0), ref.etat["rho_L"])
    with pytest.raises(outil.es.HorsDomaine, match="tau_F = 0.1"):
        outil.coefficients(outil.replace(ref.par, tau_F=0.1), ref.etat["rho_L"])


# Lignes entières de la sortie, au moins une par tableau, à l'affichage : (a) et (b), seuils, (c), (d), (e).
LIGNES = (
    ("| 2 % | barème τ_H | 25,000 % | 20,964 % | aucune racine | 27,788 % | dette publique brute négative "
     "(B < 0) | 20,964 % | aucune racine | 26,302 % | taux directeur négatif |"),
    ("| 2 % | barème τ_H | 20,966 % | r̂* = 100 % (fin du balayage) | 100,000 | 104,000 | 103,93 | 117,74 "
     "| 0,01 |"),
    ("| 2 % | barème τ_H | 27,788 % | dette publique brute négative (B < 0) | −4,446 | −2,535 | −2,11 | "
     "0,00 | 21,58 |"),
    ("| 2 % | dépense θ_G, multiplicateur | × 0,9515 | taux directeur nul | −1,961 | 0,000 | 18,21 | "
     "20,22 | 17,69 |"),
    ("| 2 % | référence (niveau) | 1,0000 | 3,0200 | 35,35 | 13,96 | 63,71 | 22,05 | 1,40 | — | — |"),
    ("| 2 % | τ_H − 1 point | +3,1323 | +3,1949 | +15,21 | −3,09 | +3,09 | +0,00 | +0,60 | 20,6 | admis |"),
    ("| 2 % | θ_G + 1 point | +3,5937 | +3,6656 | +16,02 | −3,49 | +2,49 | +1,00 | +0,64 | 22,4 | admis |"),
    ("Forme fermée : r̂* = r̄ − (1/ζ) ln[(x_max − x)/(x_max − x_réf)], x_max borne « aucune racine » ; "
     "exacte pour θ_G et θ_Tr, approchée pour τ_H ; à mi-chemin de x_max, hausse de ln 2/ζ = 8,66 points "
     "pour θ_G et θ_Tr"),
    ("| 2 % | barème τ_H | 24,000 % | 4,13 | 4,56 | 6,21 | 50,56 | 10,86 | admis |"),
    ("| 2 % | dépense θ_G, multiplicateur | × 1,0907 (mi-chemin) | 9,66 | 9,66 | 11,86 | 67,41 | 6,98 | "
     "admis |"),
    ("| 10 % | barème τ_H | 21,000 % | — | — | — | — | — | aucune racine |"),
    ("| 2 % | référence (niveau) | 71,65 | −45,64 | 9,34 | 35,35 | — | — | — |"),
    ("| 2 % | τ_H − 1 point | +3,48 | +13,80 | −2,07 | +15,21 | 23 % | 91 % | −14 % |"),
)


def test_lignes_de_la_sortie(outil):
    lignes = outil.rendre().splitlines()
    assert [ligne for ligne in LIGNES if lignes.count(ligne) != 1] == []


def test_deficit_et_dette_de_la_reference(outil, references):
    """À la référence : déficit n_a γ̄ × dette, égal au solde des flux (solde de Domar,
    `sec:finances_publiques-stationnaire`), et identité de la dette en niveau (tableau (e))."""
    for (pi, ref), attendu in zip(references.items(), (0.4052, 1.4023, 6.8659), strict=True):
        etat = outil._etat(ref.par, ref.par.rbar, ref.etat["rho_L"])
        deficit = outil.grandeurs(etat)["deficit"]
        assert round(deficit, 4) == attendu, pi
        solde = etat.G + etat.Tr + etat.interets - etat.T_H - etat.T_F - etat.Pi_CB
        assert abs(deficit - 100 * solde / etat.PIB) <= 1e-10
        d = outil.decomposition_dette(etat)
        assert abs(d["V_H"] + d["credit_net"] + d["E_Bk"] - d["dette"]) <= 1e-10


def test_sortie_stable(outil):
    """Deux rendus identiques, sans zéro négatif ni valeur non finie."""
    sortie = outil.rendre()
    assert sortie == outil.rendre()
    assert "nan" not in sortie and "inf" not in sortie and "−0,00 " not in sortie

"""Tests de l'outil `outils/mesures_publiees_241_252.py` (#270), sans les six trajectoires de 6 000 pas
(mesures longues hors des batteries, P517) :

- groupe (a) : chiffres des formes fermées (ti selon η_r, invariance de I^vol/y, K^vol/(n_a y) et tu
  en η_r) reproduits ; variations de 2 à 1 % et profil de K^vol/(n_a y) des formes fermées à
  l'arrondi des chiffres publiés à l'arrivée (l'arrivée égale la forme fermée à 2,6e−6 près) ;
  lecture d'une marche courte (π*_0 porté à la cible, ti relevé à l'état t + 1) ;
- groupe (b) : chaque chiffre reproduit (lectures de S1, quelques secondes) ;
- fonctions de lecture : comparaison à l'arrondi publié (décimales, notation scientifique, texte,
  invariance), ligne « non reproduit », empreinte normalisée limitée aux chiffres issus de LAPACK,
  écart à plancher, variation en point ou en %, élasticité, grandeurs de la racine, facteurs de
  participation, paire sous la racine, écart de module lu sous une racine réelle seulement (#343), code
  de sortie.
Chaque test énonce une propriété ; la mutation qu'il tue est nommée dans sa docstring.
"""

import cmath
import hashlib
import importlib.util
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nations.assemblage import socle as assemblage

RACINE = Path(__file__).resolve().parents[2]


# Chiffres de #241 et de #252 en attente de republication : libellé → mesure à l'arrondi publié. L'écart au texte est
# exigé, et la mesure doit être celle-ci. Déplacés par le rappel de dette (#338) ; vides hors d'une republication en cours.
EN_ATTENTE_A: dict[str, str] = {}
EN_ATTENTE_B: dict[str, str] = {}
EN_ATTENTE_2_A_1: dict[str, str] = {}
EN_ATTENTE_PROFIL_K: dict[float, str] = {}


def _non_reproduits(chiffres):
    return {c.libelle: c.mesure_arrondie for c in chiffres if c.compare and not c.reproduit}


@pytest.fixture(scope="module")
def mp():
    nom = "mesures_publiees_241_252"
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / "mesures_publiees_241_252.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


# --------------------------------------------------------------------------
# Fonctions de lecture
# --------------------------------------------------------------------------


def test_comparaison_a_la_derniere_decimale_publiee(mp):
    """Arrondi au plus proche de la dernière décimale publiée, signe compris (mutations : seuil d'un
    ulp de décimale entier, signe ignoré, troncature au lieu de l'arrondi)."""
    assert mp.chiffre_decimal("x", "−1,024", -1.02449, lapack=False).reproduit
    assert not mp.chiffre_decimal("x", "−1,024", -1.02451, lapack=False).reproduit
    assert not mp.chiffre_decimal("x", "−1,024", 1.024, lapack=False).reproduit
    assert mp.chiffre_decimal("x", "+0,70", 0.698351, lapack=False).reproduit
    assert mp.chiffre_decimal("x", "0", 2.2e-14, lapack=False).reproduit
    assert not mp.chiffre_decimal("x", "0,62", math.nan, lapack=False).reproduit


def test_comparaison_en_notation_scientifique(mp):
    """La mantisse se compare à l'exposant publié (mutations : exposant de signe inversé, comparaison
    de la valeur entière au lieu de la mantisse)."""
    assert mp.chiffre_scientifique("x", ("9,8", -5), 9.84306e-5, lapack=True).reproduit
    assert not mp.chiffre_scientifique("x", ("9,8", -5), 9.86e-5, lapack=True).reproduit
    assert not mp.chiffre_scientifique("x", ("9,8", -5), 9.8e-6, lapack=True).reproduit
    assert mp.chiffre_scientifique("x", ("8", -7), 7.9721e-7, lapack=False).reproduit
    assert not mp.chiffre_scientifique("x", ("8", -7), 0.0, lapack=False).reproduit


def test_borne_au_plus(mp):
    """Borne publiée « au plus 8e−7 » : l'arrondi publié ne suffit pas, x ne dépasse pas la borne
    (R2 ; mutation : contrôle de la borne retiré)."""
    assert mp.chiffre_scientifique("x", ("8", -7), 7.9721e-7, lapack=False, au_plus=True).reproduit
    borne = mp.chiffre_scientifique("x", ("8", -7), 8.3e-7, lapack=False, au_plus=True)
    assert not borne.reproduit and borne.publie == "≤ 8e−7"
    assert mp.chiffre_scientifique("x", ("8", -7), 8.3e-7, lapack=False).reproduit


def test_racines_intercalees_et_poids_du_capital(mp):
    """R1 : une racine réelle de module entre celui de la paire et celui de λ* est relevée, une racine hors de
    l'intervalle ou complexe ne l'est pas ; D2 : « tenu » si K + K^vol dans z dépasse la référence
    (mutations : bornes de l'intervalle inversées, comparaison inversée)."""
    lam, z = 0.9973, complex(0.9953, 0.0033)
    restantes = [lam, 0.9968, z, z.conjugate(), 0.99, complex(0.996, 0.01)]
    assert mp.racines_reelles_intercalees(restantes, lam, z) == [complex(0.9968)]
    assert mp.racines_reelles_intercalees([lam, z, 0.99], lam, z) == []
    # En module (R1, seconde reprise) : Re z < w < |z| n'est pas intercalée.
    assert z.real < 0.995303 < abs(z)
    assert mp.racines_reelles_intercalees([lam, 0.995303, z], lam, z) == []
    assert mp.texte_des_exceptions([("eta_r ×2", 0.0, "hausse"), ("eta_r ×2", 0.0, "baisse"),
                                    ("eta_r ×2", 0.02, "hausse"), ("eta_r ×2", 0.02, "baisse")]) == \
        "eta_r ×2 à 0 % et 2 %, deux régimes"
    assert mp.texte_des_exceptions([("a_I ×2", 0.02, "baisse")]) == "a_I ×2 à 2 %, régime de baisse"
    assert mp.chiffre_capital("eta_r ×2", 0.02, "hausse", 1.1, 0.49).reproduit
    non = mp.chiffre_capital("eta_r ×2", 0.02, "hausse", 0.4, 0.49)
    assert not non.reproduit and "non tenu (K + K^vol : 0,400000 dans z, 0,490000 dans Λ)" in non.ligne()


def test_dix_cas_figes_dans_l_outil(mp):
    """Les dix cas de la réserve (c), huit d'origine et deux ajoutés, sont des branches de la grille, et ne suivent pas la
    liste du module de S1 (mutation : `NATURE_NON_ROBUSTE` lue à la place)."""
    m = mp.modules()
    mq = m.rs._charger("maquette_conjointe", mp.OUTILS / "maquette_conjointe.py")
    noms = {nom for nom, _ in mq.branches_grille() + mq.branches_ajoutees()}
    assert len(mp.CAS_DE_LA_RESERVE) == 10 and mp.CAS_AJOUTES < mp.CAS_DE_LA_RESERVE and len(mp.CAS_AJOUTES) == 2
    assert {nom for nom, _ in mp.CAS_DE_LA_RESERVE} <= noms and {pi for _, pi in mp.CAS_DE_LA_RESERVE} <= set(m.s1.POINTS_PI)
    assert "NATURE_NON_ROBUSTE" not in mp.chiffres_des_cas_non_robustes.__code__.co_names


def test_differentes_a_deux_decimales(mp):
    """D1 : liste des élasticités dont les arrondis à deux décimales diffèrent, dans l'ordre publié ;
    −0,00 et 0,00 confondus (mutation : comparaison à trois décimales)."""
    a = {(p, g): 0.5 for p, g, _ in mp.PUBLIES_ELASTICITES}
    b = dict(a)
    b[("eta_r", "ξ")] = 0.4949
    b[("eta_r", "σ")] = 0.5051
    b[("lambda_e", "σ")] = -0.004
    a[("lambda_e", "σ")] = 0.004
    a[("a_I", "σ")], b[("a_I", "σ")] = 0.501, 0.503  # égales à deux décimales, non à trois
    assert mp.differentes_a_deux_decimales(a, b) == ["σ_Λ à eta_r", "ξ_Λ à eta_r"]


def test_invariance_au_seuil_du_script(mp):
    """« Ne change pas » : étendue au plus `TOL_INVARIANCE` (1e−12) (mutation : arrondi à l'entier,
    qui accepterait toute étendue sous 0,5)."""
    assert mp.chiffre_invariant("x", 0.0).reproduit
    assert mp.chiffre_invariant("x", -2.2e-16, "|variation relative|").reproduit
    assert not mp.chiffre_invariant("x", -1e-6, "|variation relative|").reproduit
    assert mp.chiffre_invariant("x", 1e-12).reproduit
    assert not mp.chiffre_invariant("x", 1e-9).reproduit


def test_lignes_reproduit_et_non_reproduit(mp):
    """Forme des lignes : « publié X, mesuré Y, reproduit : oui » ou « non reproduit : publié X,
    mesuré Y » ; la forme normalisée réécrit la mesure à l'arrondi publié pour un chiffre issu de
    LAPACK seulement (mutation : normalisation de tous les chiffres, ou d'aucun)."""
    oui = mp.chiffre_decimal("g", "0,66", 0.656362, lapack=True)
    non = mp.chiffre_decimal("g", "0,66", 0.6449, lapack=False)
    assert oui.ligne() == "g : publié 0,66, mesuré 0,656362, reproduit : oui"
    assert oui.ligne(normalisee=True) == "g : publié 0,66, mesuré 0,66, reproduit : oui"
    assert non.ligne() == "g : non reproduit : publié 0,66, mesuré 0,644900"
    assert non.ligne(normalisee=True) == non.ligne()
    assert mp.chiffre_texte("c", "ti, r̂*", "ti, W", lapack=True).ligne() == \
        "c : non reproduit : publié ti, r̂*, mesuré ti, W"


def test_ecart_variation_et_elasticite(mp):
    """Écart à plancher 0,01 ; r̂* en point, les autres en % relatif ; élasticité exacte d'une
    puissance au second ordre près (mutations : plancher retiré, r̂* en %, pas de 2 % au lieu de 1 %)."""
    assert mp.ecart_ferme(0.0011, 0.001) == pytest.approx(1e-2)
    assert mp.ecart_ferme(2.2, 2.0) == pytest.approx(0.1)
    assert mp.variation("r̂*", 0.0110925, 0.01) == pytest.approx(0.10925)
    assert mp.variation("tu", 1.01035, 1.0) == pytest.approx(1.035)
    a = 0.62
    e = mp.elasticite(1.01 ** a, 0.99 ** a, 1.0)
    assert abs(e - a) < 1e-4


def test_grandeurs_de_la_racine(mp):
    """Λ = e^{−σ + iω} : σ, ω, ω_n = |ln Λ|, ξ = σ/ω_n (mutation : σ et ω intervertis, ω_n = ω)."""
    g = mp.grandeurs_de_la_racine(cmath.exp(complex(-0.003, 0.004)))
    assert g["σ"] == pytest.approx(0.003)
    assert g["ω"] == pytest.approx(0.004)
    assert g["ω_n"] == pytest.approx(0.005)
    assert g["ξ"] == pytest.approx(0.6)


def test_facteurs_de_participation_invariants_a_l_echelle(mp):
    """Facteurs de participation |g_i v_i|/|g·v| : 1 sur la coordonnée d'un mode découplé, inchangés
    par S⁻¹JS diagonale ; vecteur propre rapporté à sa plus grande composante (mutations : g = v,
    normalisation par la somme des |p_i| au lieu de |g·v|)."""
    rng = np.random.default_rng(270)
    j = np.diag([0.9, 0.5, 0.2]) + 0.05 * rng.standard_normal((3, 3))
    j[0, 1:] = j[1:, 0] = 0.0
    f, v = mp.facteurs_de_participation(j, complex(0.9))
    assert f[0] == pytest.approx(1.0) and f[1:] == pytest.approx([0.0, 0.0])
    assert v.max() == pytest.approx(1.0)
    m = rng.standard_normal((4, 4))
    s = np.diag([1.0, 10.0, 0.1, 3.0])
    valeur = complex(max(np.linalg.eigvals(m), key=lambda w: w.imag))  # paire complexe
    f1, _ = mp.facteurs_de_participation(m, valeur)
    f2, _ = mp.facteurs_de_participation(np.linalg.inv(s) @ m @ s, valeur)
    assert f1 == pytest.approx(f2, rel=1e-9)
    # Mode complexe d'une matrice non symétrique : Σ|p_i| > |g·v| = 1 (1,18 ici), que la
    # normalisation par la somme ramènerait à 1.
    assert sum(f1) > 1.0 + 1e-3


def test_paire_sous_la_racine_et_classement(mp):
    """Paire complexe de plus grand module (représentant Im > 0) ; refus sans paire ; classement
    décroissant, noms publiés (mutations : paire de plus petit module, conjuguée Im < 0)."""
    z = mp.paire_sous_la_racine([0.999, complex(0.99, -0.01), complex(0.99, 0.01), complex(0.5, 0.2)])
    assert z == complex(0.99, 0.01)
    with pytest.raises(mp.MesureRefusee):
        mp.paire_sous_la_racine([0.999, 0.5])
    assert mp.classement(np.array([0.2, 0.6, 0.4]), ("K_vol", "ti", "r_hat_etoile")) == \
        ["ti", "r̂*", "K^vol"]


def test_ecart_lu_sous_une_racine_reelle_seulement(mp):
    """#343 : λ* réelle, écart |λ*| − |z| ; λ* complexe, aucun écart, la paire étant λ* elle-même
    (mutation : lecture indistincte, qui rend 0)."""
    z = complex(0.99, 0.01)
    assert mp.ecart_sous_racine_reelle(0.999, [0.999, z, z.conjugate()]) == 0.999 - abs(z)
    for lam in (z, z.conjugate()):
        assert mp.ecart_sous_racine_reelle(lam, [z, z.conjugate(), 0.98, complex(0.5, 0.2)]) is None


REGIMES = ("hausse", "baisse")


def test_lignes_d_ecart_sous_une_racine_complexe(mp):
    """#343, écarts synthétiques : une lecture à λ* complexe (None) ou un cas ajouté n'entre dans aucun extrême ni
    dans le décompte du libellé ; le cas du maximum dont un régime devient complexe et un cas ajouté dont λ* devient
    réelle sont « non reproduit » (mutations : None lu comme 0, nature des cas ajoutés toujours reproduite, cas ajoutés
    non écartés des huit cas)."""
    ecarts = {(nom, pi, r): None for nom, pi in mp.CAS_DE_LA_RESERVE for r in REGIMES}
    ecarts |= {("eta_r ×2", 0.02, r): 2.1e-3 for r in REGIMES} | {("zeta ×0.5", 0.0, "baisse"): 8.7e-4}
    lignes = mp.chiffres_des_ecarts(ecarts, REGIMES)
    assert [c.mesure_arrondie for c in lignes[:2]] == ["8,7e−4", "zeta ×0.5 à 0 %"]
    assert all("là où λ* est réelle (3 lectures sur 16)" in lignes[i].libelle for i in (0, 2))
    assert not any(c.compare for c in lignes[:2]) and _non_reproduits(lignes) == {}
    ecarts[("eta_r ×2", 0.02, "baisse")] = None
    ecarts[("lambda_ti ×2", 0.10, "hausse")] = 1e-4  # extrêmes, hors des huit cas
    ecarts[("lambda_ti ×2", 0.10, "baisse")] = 1e-2
    lignes = mp.chiffres_des_ecarts(ecarts, REGIMES)
    assert [c.mesure_arrondie for c in lignes[:2]] == ["8,7e−4", "zeta ×0.5 à 0 %"]
    assert all("(2 lectures sur 16)" in lignes[i].libelle for i in (0, 2))
    assert _non_reproduits(lignes) == {
        "(b) écart de module, eta_r ×2 à 2 %, régime de baisse": "sans objet, λ* complexe",
        "(b) nature de λ*, lambda_ti ×2 à 10 %, régime de hausse": "réelle, paire sous λ*",
        "(b) nature de λ*, lambda_ti ×2 à 10 %, régime de baisse": "réelle, paire sous λ*"}


def test_ecarts_sans_objet_ou_non_finis(mp):
    """#343 : λ* complexe dans toutes les lectures, lignes « sans objet », celles du maximum « non reproduit », sans
    interruption de l'outil ; un écart non fini est refusé, même dans un cas ajouté (mutations : refus à la place des
    lignes, contrôle de finitude retiré)."""
    ecarts = {(nom, pi, r): None for nom, pi in mp.CAS_DE_LA_RESERVE for r in REGIMES}
    lignes = mp.chiffres_des_ecarts(ecarts, REGIMES)
    assert len(lignes) == 10 and {c.mesure for c in lignes[:6]} == {"sans objet, λ* complexe"}
    assert set(_non_reproduits(lignes)) == {c.libelle for c in lignes[2:6]}
    for cle in (("zeta ×0.5", 0.0, "baisse"), ("lambda_ti ×2", 0.02, "hausse")):
        for x in (math.nan, math.inf, -math.inf):
            with pytest.raises(mp.MesureRefusee, match="non fini"):
                mp.chiffres_des_ecarts(ecarts | {("eta_r ×2", 0.02, "hausse"): 2.1e-3, cle: x}, REGIMES)


def test_releve_d_une_lecture(mp):
    """#343 : nature, racine intercalée et participants relevés sur des lectures synthétiques (mutations : racine
    intercalée ignorée, nature « complexe » comptée comme réelle positive)."""
    z = complex(0.99, 0.01)
    paire = [z, z.conjugate()]
    reelle = SimpleNamespace(racine=0.999, restantes=[0.999, 0.995, *paire], nature="réelle positive")
    assert mp.relever(reelle, ["ti", "K", "W", "r̂*", "B_Bk"]) == mp.Releve(0.999 - abs(z), True, True, True)
    reelle.restantes = [0.999, *paire, 0.98]
    assert mp.relever(reelle, ["ti", "K", "W", "B_Bk", "r̂*"]) == mp.Releve(0.999 - abs(z), True, False, False)
    complexe = SimpleNamespace(racine=z, restantes=[*paire, 0.98], nature="complexe")
    assert mp.relever(complexe, ["r̂*", "ti"]) == mp.Releve(None, False, True, False)


def test_decomptes_la_ou_la_racine_est_reelle(mp):
    """#343, cinq relevés synthétiques, trois sous λ* réelle et deux sous λ* complexe : chaque décompte d'information ne
    retient que les lectures à λ* réelle, et y retire ses propres exceptions (mutations : intersection ou différence
    remplacée par toutes les lectures réelles, décompte sur toutes les lectures)."""
    cles = [("eta_r ×2", pi, "hausse") for pi in (0.0, 0.02, 0.10)] + [("a_I ×2", pi, "hausse") for pi in (0.0, 0.02)]
    valeurs = [(1e-3, True, False, True), (1e-3, True, True, False), (1e-3, True, True, False),
               (None, False, False, True), (None, False, True, False)]
    releves = {k: mp.Releve(*v) for k, v in zip(cles, valeurs, strict=True)}
    lignes = mp.chiffres_des_decomptes(releves)
    assert [c.mesure for c in lignes] == [
        "3 lectures sur 5", "3 lectures sur 5", "2 lectures sur 3",
        "3 lectures sur 5 ; exceptions : a_I ×2 à 0 %, régime de hausse ; eta_r ×2 à 0 %, régime de hausse",
        "2 lectures sur 3"]
    assert [c.compare for c in lignes] == [True, True, False, True, False]
    complexes = {k: x for k, x in releves.items() if x.ecart is None}
    assert [c.mesure for c in mp.chiffres_des_decomptes(complexes) if not c.compare] == ["sans objet, λ* complexe"] * 2


def test_arrivees_synthetiques(mp):
    """Sur des arrivées égales aux formes fermées, l'écart maximal (nul) n'est pas reproduit (2,6e−6
    publié) et la ligne le dit ; un arrêt donne une ligne « non reproduit » (mutations : écart
    maximal pris en minimum, arrêt ignoré). L'arrivée arrêtée porte des NaN, comme celle que rend
    `arrivee_de_la_marche`, et la ligne du cas de l'écart maximal la nomme (#270, m2 ; mutation :
    écart non fini classé `-math.inf` au lieu de `math.inf`)."""
    fermes = {pi: {"r̂*": 0.01 + pi / 10, "tu": 1.0, "K^vol/(n_a y)": 2.0 * (1 + pi), "I^vol/y": 0.1,
                   "ti": 0.14} for pi in (0.02,) + mp.CIBLES}
    arrivees = {pi: mp.Arrivee(pi, dict(fermes[pi]), 0.05, 0.05, None) for pi in mp.CIBLES}
    arrivees[0.03] = mp.Arrivee(0.03, dict.fromkeys(mp.GRANDEURS_A, math.nan), math.nan, 0.05,
                                "ArretMoteur : essai")
    lignes = [c.ligne() for c in mp.chiffres_des_arrivees(arrivees, fermes)]
    assert lignes[0] == "(a) marche à 3 % : non reproduit : publié aucun arrêt, mesuré arrêt : ArretMoteur : essai"
    assert lignes[1].startswith("(a) écart à la forme fermée") and "non reproduit" in lignes[1]
    assert lignes[2].startswith("(a) cas de cet écart maximal") and "non reproduit" in lignes[2]
    assert "mesuré r̂* à 3 %" in lignes[2], lignes[2]


def test_exception_non_typee_en_code_2(mp, monkeypatch, capsys):
    """#270, m1 : une exception non typée sort en code 2 (`CODE_REFUS`, mesure interrompue), jamais
    en code 1 (réservé à « non reproduit »). Mutation : clause `except Exception` retirée."""
    def casse(argv):
        raise RuntimeError("panne")
    monkeypatch.setattr(mp, "executer", casse)
    assert mp.main([]) == mp.CODE_REFUS == 2
    sortie = capsys.readouterr()
    assert "mesure interrompue : exception non typée : RuntimeError : panne" in sortie.out
    assert "Traceback" in sortie.err


def test_ecart_maximal_et_son_cas(mp):
    """L'écart publié est le maximum sur les cibles et les grandeurs, avec son cas (dénominateur
    plancher 0,01 pour r̂*) (mutation : minimum au lieu du maximum). Écarts posés juste sous les valeurs publiées."""
    ferme, ecart_u = (float(m.replace(",", ".")) * 10.0 ** e for m, e in (mp.PUBLIE_ECART_FERME, mp.PUBLIE_ECART_U))
    fermes = {pi: {"r̂*": 0.005, "tu": 1.0, "K^vol/(n_a y)": 2.0, "I^vol/y": 0.1, "ti": 0.14}
              for pi in (0.02,) + mp.CIBLES}
    arrivees = {pi: mp.Arrivee(pi, dict(fermes[pi]), 0.05 + ecart_u, 0.05, None) for pi in mp.CIBLES}
    arrivees[0.10].valeurs["r̂*"] += 0.99 * ferme * mp.PLANCHER
    arrivees[0.04].valeurs["tu"] += 0.1 * ferme
    rendus = {c.libelle: c for c in mp.chiffres_des_arrivees(arrivees, fermes)}
    ecart = next(c for lib, c in rendus.items() if lib.startswith("(a) écart à la forme fermée"))
    assert ecart.reproduit and rendus["(a) cas de cet écart maximal"].reproduit
    assert rendus["(a) |U − U^eq| au dernier pas, max sur six cibles"].reproduit


# --------------------------------------------------------------------------
# Groupe (a) : formes fermées et marche courte
# --------------------------------------------------------------------------


def test_formes_fermees_du_groupe_a(mp):
    """Chiffres publiés d'après les formes fermées seules reproduits ; variations de 2 à 1 % et
    profil de K^vol/(n_a y) des formes fermées à l'arrondi des chiffres publiés à l'arrivée, hors de
    ceux que nomment les `EN_ATTENTE_…`, dont la mesure est exigée
    (mutations : η_r non substitué, référence à 1 % au lieu de 2 %)."""
    rendus = mp.chiffres_des_formes_fermees()
    assert len(rendus) == 9 and _non_reproduits(rendus) == EN_ATTENTE_A, [c.ligne() for c in rendus]
    assert "|variation relative|" in rendus[2].ligne()  # « 0 » publié : invariance (R3)
    f2 = mp.forme_fermee(mp.PI_REF)
    f1 = mp.forme_fermee(mp.PI_UN)
    assert _non_reproduits(mp.chiffre_decimal(g, publie, mp.variation(g, f1[g], f2[g]), lapack=False)
                           for g, (publie, _) in mp.PUBLIES_2_A_1.items()) == EN_ATTENTE_2_A_1
    profil = {pi: mp.chiffre_decimal("K", publie, mp.variation("K", mp.forme_fermee(pi)["K^vol/(n_a y)"],
                                                               f2["K^vol/(n_a y)"]), lapack=False)
              for pi, publie in mp.PUBLIES_PROFIL_K.items()}
    assert {pi: c.mesure_arrondie for pi, c in profil.items() if not c.reproduit} == EN_ATTENTE_PROFIL_K


class _SansReleve:
    def relever(self, evenement):
        pass


def test_marche_courte_porte_la_cible_et_releve_ti(mp):
    """`derouler(…, "pi*", n, pi_marche=π)` égale, au bit, n pas du moteur depuis l'état résolu dont
    π*_0 est porté à π, et relève ti_t, t = 0, …, n (état d'ouverture puis t + 1) ; sans
    `pi_marche`, la marche reste celle de S2 (3 %) (mutations : cible de S2 forcée, ti relevé sur
    l'ouverture du pas)."""
    import dataclasses

    from nations.moteur import ordonnanceur as ordo
    ml = mp._ml()
    m = mp.modules()
    branche = m.rs.construire(mp.PI_REF, {})
    traj = ml.derouler("calibration", branche, "pi*", 3, pi_marche=0.01)
    assert traj.arret is None and traj.pi_etoile == 0.01
    etat, entrees = dataclasses.replace(branche.etat, pi_etoile=0.01), assemblage.entrees_du_tour()
    ti, r_hat = [etat.ti], [etat.r_hat_etoile]
    for _ in range(3):
        etat = ordo.executer_pas(etat, entrees, branche.ordonnanceur, _SansReleve())
        ti.append(etat.ti)
        r_hat.append(etat.r_hat_etoile)
    assert traj.releve.ti == ti and traj.releve.r_hat == r_hat
    assert len(set(ti)) > 1
    assert ml.derouler("calibration", branche, "pi*", 1).pi_etoile == ml.PI_MARCHE == 0.03
    a = mp.arrivee_de_la_marche(0.01, nb_pas=3)
    assert a.arret is None and a.valeurs["ti"] == ti[3] and a.valeurs["r̂*"] == r_hat[3]
    assert a.U_eq == 0.05


# --------------------------------------------------------------------------
# Groupe (b) et sortie
# --------------------------------------------------------------------------


CONTROLE_RACINE_SUIVANTE = "(b) contrôle de la racine suivante"
ENONCE_D1 = "(b) élasticités à λ_e = 2,7 identiques"
ENONCES = (CONTROLE_RACINE_SUIVANTE, ENONCE_D1)  # deux phrases du texte, tests suivants


@pytest.fixture(scope="module")
def groupe_b(mp):
    return mp.chiffres_groupe_b()


def test_groupe_b_reproduit(groupe_b):
    """Chaque chiffre du groupe (b) (réserve (c) de S1, « Nature de la paire », λ_e = 2,7 (D1),
    poids du capital (D2)) est reproduit à l'arrondi publié, hors de ceux d'`EN_ATTENTE_B`, dont la
    mesure est exigée (deux énoncés compris, tests suivants) ; chacun est marqué issu de LAPACK ; les
    lignes d'information, quatre de #343 et deux de D1, ne sont pas comparées."""
    assert len(groupe_b) == 63
    assert _non_reproduits(groupe_b) == EN_ATTENTE_B
    assert all(c.lapack for c in groupe_b)
    informations = [c for c in groupe_b if not c.compare]
    assert all("à publier, #343, non comparé" in c.ligne() for c in informations[:4])
    assert [c.mesure_arrondie for c in informations[:4]] == ["8,7e−4", "zeta ×0.5 à 0 %"] + ["10 lectures sur 10"] * 2
    informations = informations[4:]
    assert [c.mesure_arrondie for c in informations] == ["−0,004", "−0,005"]  # « 0,001 » et « −0,006 » avant le rappel de dette (#338)
    assert all("à publier, D1, non comparé" in c.ligne() for c in informations)


def test_aucun_ecart_nul_par_construction(mp, groupe_b):
    """#343, sur les lectures du moteur : les dix cas contiennent des lectures à λ* complexe, où la paire est λ* ;
    aucune ligne d'écart ne rend pour autant un écart nul, et le minimum vient d'un cas à λ* réelle (mutation : lecture
    indistincte de λ* réelle et complexe)."""
    m = mp.modules()
    mq = m.rs._charger("maquette_conjointe", mp.OUTILS / "maquette_conjointe.py")
    branches = dict(mq.branches_grille() + mq.branches_ajoutees())
    lues = {(nom, pi): mp.lecture_de(pi, branches[nom]).lectures[r]
            for nom, pi in mp.CAS_DE_LA_RESERVE for r in m.lin.REGIMES}
    complexes = {cas for cas, lu in lues.items() if lu.nature == "complexe"}
    if not complexes:
        pytest.fail("non mesurable : aucune lecture à λ* complexe parmi les dix cas")
    for cas in complexes:
        assert abs(mp.paire_sous_la_racine(lues[cas].restantes)) == abs(lues[cas].racine)
    ecarts = [c for c in groupe_b if c.libelle.startswith("(b) écart de module")]
    assert len(ecarts) == 4 and not any(c.mesure.startswith("0,00000e") for c in ecarts)
    [cas_min] = [c.mesure for c in groupe_b if c.libelle == "(b) cas de ce minimum"]
    assert cas_min not in {f"{nom} à {mp.nom_de_cible(pi)}" for nom, pi in complexes}


@pytest.mark.parametrize("enonce", ENONCES)
def test_enonces_du_texte(groupe_b, enonce):
    """R1 (`monnaie`), aucune racine réelle entre λ* et la paire, en module, dix cas × deux régimes ; D1, liste des
    élasticités différentes à deux décimales entre λ_e = 2,7 et 2,5 : chaque ligne reproduit l'énoncé du texte, ou sa
    mesure en attente de republication."""
    [ligne] = [c for c in groupe_b if c.compare and c.libelle.startswith(enonce)]
    assert ligne.reproduit == (ligne.libelle not in EN_ATTENTE_B), ligne.ligne()
    assert ligne.reproduit or ligne.mesure_arrondie == EN_ATTENTE_B[ligne.libelle], ligne.ligne()


def test_sortie_empreintes_et_code(mp, monkeypatch):
    """Dernières lignes : SHA-256 brute des lignes précédentes, puis normalisée (chiffres LAPACK à
    l'arrondi publié) ; code 1 si un chiffre n'est pas reproduit ; l'empreinte normalisée par défaut
    de `mesures_longues` est celle de la règle R271 étendue (mutations : empreinte sur la sortie entière,
    normalisation ignorée, code 0 malgré un échec)."""
    ml = mp._ml()
    chiffres = [mp.chiffre_decimal("l", "0,66", 0.656362, lapack=True),
                mp.chiffre_decimal("f", "0,66", 0.656362, lapack=False)]
    monkeypatch.setattr(mp, "GROUPES", {"a": lambda: chiffres[1:], "b": lambda: chiffres[:1]})
    lignes, code = mp.executer([])
    corps = lignes[:-2]
    assert code == 0 and corps[-1] == "2 chiffres : 2 reproduits, 0 non reproduits ; 0 lignes d'information"
    brute = hashlib.sha256("".join(x + "\n" for x in corps).encode("utf-8")).hexdigest()
    assert lignes[-2].endswith(brute)
    normalises = [x.replace("0,656362", "0,66") if x.startswith("l :") else x for x in corps]
    attendue = hashlib.sha256("".join(x + "\n" for x in normalises).encode("utf-8")).hexdigest()
    assert lignes[-1].endswith(attendue) and attendue != brute
    chiffres.append(mp.chiffre_decimal("n", "0,66", 0.6, lapack=False))
    assert mp.executer(["--groupe", "a"])[1] == 1
    essai = ["  [2] x : x_b = 1 ; E_b/den = 1.234567e-07 (T), 2.345678e-07 (T′) ; Δ_min = 3.456789e-07"]
    assert ml.empreinte_normalisee(essai) == ml.empreinte_normalisee(essai, normaliser=ml.normaliser_lapack)


def test_decompte_hors_lignes_d_information(mp, monkeypatch):
    """Une ligne d'information n'entre ni dans les chiffres comparés ni dans le code de sortie, et le
    décompte la compte à part (mutation : `compares = list(chiffres)`)."""
    chiffres = [mp.chiffre_decimal("l", "0,66", 0.656362, lapack=True),
                mp.chiffre_information("i", "à publier, D1", 0.0043),
                mp.chiffre_information("j", "à publier, D1", -0.0101)]
    monkeypatch.setattr(mp, "GROUPES", {"a": lambda: [], "b": lambda: chiffres})
    lignes, code = mp.executer([])
    assert code == 0
    assert lignes[-3] == "1 chiffres : 1 reproduits, 0 non reproduits ; 2 lignes d'information"
    assert "i (à publier, D1, non comparé) : mesuré 0,0043000" in lignes


def test_ligne_d_information_non_finie_refusee(mp):
    """Une valeur non finie dans une ligne d'information lève `MesureRefusee` au lieu de publier
    « nan » hors du décompte (mutation : contrôle de finitude retiré)."""
    for x in (math.nan, math.inf, -math.inf):
        with pytest.raises(mp.MesureRefusee, match="non finie"):
            mp.chiffre_information("i", "à publier, D1", x)
    info = mp.chiffre_information("i", "à publier, D1", -0.0101)
    assert not info.compare and info.lapack and info.mesure_arrondie == "−0,010"

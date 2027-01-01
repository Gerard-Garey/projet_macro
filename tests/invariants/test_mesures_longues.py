"""Essai court du moteur par l'outil des mesures longues (`outils/mesures_longues.py` ; #256, #211 ;
ligne 16, rang 2).

L'outil est exécuté en mode court (`--court` : t½ déclarée de 12 pas, horizons de 240 et 288 pas,
sans lecture de racine), à π̄ = 2 %, sur la référence et λ_w ×2, aux quatre chocs de S2, et sur le
banc de E-8b : aucune mesure ici n'est un verdict (l'essai à H est le rang 3, sous visa). On vérifie
la chaîne (compositions des chocs hors de `src/`, relevé, jugement, publication) et des propriétés
attendues :
- contrôle de définition : y/v, K^vol/(n_a y) et I^vol/y du pas 0 égaux au script (1e−10 relatif) ;
- aucun arrêt, 0 événement de C1, B19 tenue, sur chaque trajectoire courte (chocs de 1 %) ; les
  événements de C1 sont relevés sous un choc fort (θ_G × 1,5) ;
- identité de C46 sous (Gp), exacte à 1e−6 relatif à H et à H′ (BC2 en log, aucune fuite) ;
- signes : sous (Gp), r̂* monte (Δr̄ > 0 en forme fermée) ; sous (π*), r̂* baisse (r̄_α(3 %) < r̄) ;
- E-8b : premier écart positif au tour 3 (V1 du critère) ;
- sortie déterministe : deux exécutions identiques à l'octet, avant-dernière ligne = SHA-256 des
  précédentes, dernière = leur empreinte normalisée (règle R271 étendue) ; aucun verdict en mode court.
"""

import hashlib
import importlib.util
import math
import sys
from pathlib import Path

import pytest
import republication as rep

RACINE = Path(__file__).resolve().parents[2]
ARGUMENTS = ["--court", "--pi", "0.02", "--branches", "lambda_w x2"]
ARGUMENTS_MINIMAUX = ["--court", "--pi", "0.02", "--branches", "calibration", "--chocs", "Gp", "--sans-e8b"]


def _outil():
    nom = "mesures_longues"
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / "mesures_longues.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[nom] = module
        spec.loader.exec_module(module)
    return sys.modules[nom]


@pytest.fixture(scope="module")
def ml():
    return _outil()


@pytest.fixture(scope="module")
def sortie_courte(ml):
    lignes, code = ml.executer(ARGUMENTS)
    return lignes, code


def test_sortie_courte_deterministe_et_hachee(ml, sortie_courte):
    """Deux exécutions identiques à l'octet (sous-ensemble minimal) ; l'avant-dernière ligne est le
    SHA-256 des lignes précédentes, la dernière leur empreinte normalisée (règle R271 étendue) ; le mode
    court ne rend aucun verdict (ni de S2 ni de E-8b)."""
    a, _ = ml.executer(ARGUMENTS_MINIMAUX)
    b, _ = ml.executer(ARGUMENTS_MINIMAUX)
    assert a == b
    for lignes in (a, sortie_courte[0]):
        corps = "".join(x + "\n" for x in lignes[:-2]).encode("utf-8")
        assert lignes[-2].startswith("SHA-256 de la sortie (lignes précédentes) : ")
        assert lignes[-2].endswith(hashlib.sha256(corps).hexdigest())
        assert lignes[-1].startswith("SHA-256 normalisée (mêmes lignes, ")
        assert lignes[-1].endswith(ml.empreinte_normalisee(lignes[:-2]))
    assert sortie_courte[1] == 0
    assert not any(x.startswith("VERDICT") for x in sortie_courte[0])
    assert any(x.startswith("agrégation du sous-ensemble (sans verdict de S2)")
               for x in sortie_courte[0])


def test_controle_de_definition_au_pas_0(sortie_courte):
    """y/v, K^vol/(n_a y), I^vol/y relevés au pas 0 du contrôle à 2 % égaux à leur valeur du script
    à 1e−10 relatif : aucune mention « NON TENU »."""
    lignes = sortie_courte[0]
    definition = [x for x in lignes if "contrôle de définition" in x]
    assert len(definition) == 1 and "NON TENU" not in definition[0]
    assert definition[0].count("écart relatif") == 3


def test_trajectoires_courtes_sans_arret_ni_crise(sortie_courte):
    """Chocs de 1 % sur 240 à 288 pas (dont le contrôle) : aucun arrêt, 0 événement de C1, B19 tenue,
    à chaque trajectoire (9 trajectoires de S2)."""
    lignes = sortie_courte[0]
    assert not any("ARRÊT" in x for x in lignes)
    c1 = [x for x in lignes if x.startswith("  C1 :")]
    b19 = [x for x in lignes if x.startswith("  B19 ")]
    assert len(c1) == len(b19) == 9
    assert all(x == "  C1 : 0 événement(s)" for x in c1)
    assert all(x.endswith(": tenu") for x in b19)


def test_identite_de_c46_sous_gp(sortie_courte):
    """Identité de C46 (BC2 en log, action intégrale sans fuite) : tenue à H et à H′ sous (Gp), sur
    la référence et sur λ_w ×2."""
    lignes = [x for x in sortie_courte[0] if "identité de C46" in x]
    assert len(lignes) == 4
    assert all(x.endswith(": tenu") for x in lignes)


def test_signes_du_taux_neutre_sous_gp_et_pi_etoile(ml):
    """Sous (Gp), r̂* monte (forme fermée Δr̄ = +0,71 point) ; sous (π*), r̂* baisse vers r̄_α(3 %) <
    r̄ (BC2 intègre π − π* < 0 au départ) ; trajectoires courtes de la référence."""
    m = ml.modules()
    branche = m.rs.construire(0.02, {})
    r_0 = branche.etat.r_hat_etoile
    fermees = ml.formes_fermees(0.02)
    assert fermees["Gp"]["r̂*"] > r_0 > fermees["pi*"]["r̂*"]
    hausse = ml.derouler(ml.REFERENCE, branche, "Gp", 120)
    baisse = ml.derouler(ml.REFERENCE, branche, "pi*", 120)
    assert hausse.arret is None and baisse.arret is None
    assert hausse.releve.r_hat[-1] - r_0 > 1e-5 and r_0 - baisse.releve.r_hat[-1] > 1e-5


def test_evenements_de_c1_releves_sous_un_choc_fort(ml, monkeypatch):
    """Le relevé compte les événements de C1 pas à pas (fonction du test zéro) : sous θ_G × 1,5
    maintenu, l'emploi bute sur N^pa (T4 : N = N^pa) en moins de 24 tours, et l'agrégation de S2
    en ferait un arrêt (aucun verdict)."""
    m = ml.modules()
    monkeypatch.setattr(ml, "FACTEUR_G", 1.5)
    traj = ml.derouler(ml.REFERENCE, m.rs.construire(0.02, {}), "Gp", 24)
    assert traj.arret is None
    nombre, premier = traj.releve.c1["N ≤ N^pa active (T4 : N = N^pa)"]
    assert nombre > 0 and premier < 24
    assert ml.agreger(["tenu"], arrets=int(bool(traj.releve.c1))).startswith("arrêt")


def test_e8b_court_premier_ecart_positif(sortie_courte):
    """Banc de E-8b (taux tenu à i_CB,0 − 1 point) : écart e positif au tour 3 (V1) ; statut publié
    sans verdict."""
    lignes = sortie_courte[0]
    e = next(x for x in lignes if x.startswith("  e_t : tour 3 : "))
    assert float(e.split("tour 3 : ")[1].split(" ;")[0]) > 0.0
    assert any(x.startswith("  statut (sans verdict) : ") for x in lignes)


def test_horizons_declares_de_la_reference_relus_sur_la_racine(ml):
    """Critère 4 (a) de #338 : les horizons déclarés sont ceux que rend la règle sur la racine lue au moteur en vigueur, sans quoi
    l'outil refuse de mesurer (`MesureRefusee`) ; E-8b, plus lente des demi-vies lues sur [1 800 ; 2 400[, au millième. Mutations :
    horizons d'avant le rappel de dette ; demi-vie lue sur une seule fenêtre."""
    racine, _ = ml.racine_de_la_branche((), ml.PI_VERDICT, ml.REFERENCE)
    for nom in ("G", "pi*"):
        ml.controler_horizon(ml.horizon_declare(ml.PI_VERDICT, ml.REFERENCE, nom), racine, ml.DEMI_VIES[nom])
    (choc, arret), (controle, arret_du_controle), _ = ml.trajectoires_e8b(2400)
    assert arret is None and arret_du_controle is None
    _, rapports = ml.modules().t78._racine_lente([choc.glissement(t) - controle.glissement(t) for t in range(2400)])
    assert round(max(60 * math.log(0.5) / math.log(q) for q in rapports), 3) == ml.T_DEMI_E8B


@rep.marque("#338", "demi-vie et période de la référence, tableau du critère S2 (J3)")
def test_periode_lue_sur_toutes_les_lectures(ml):
    """Décision 1 (commentaire 7854476242) : à 2 %, P est lue sur les lectures à 2 et 3 % (deux
    régimes chacune) ; référence, sous l'épargne sensible au taux (#340) : P = 2 338,49 tours,
    W = 2 339 pas, t½ = 275,27, toutes deux de la lecture à 3 % (1 742,45, 1 743 et 232,77, t½ lue à
    2 %, avant) ; l'horizon déclaré est celui que rend la règle sur cette racine ; nature de chaque
    lecture publiée, 3 % hors de la grille de S1. Mutation tuée : lecture à 2 % seule (P = 2 230,64,
    t½ = 267,26). Avec le rappel de dette (#338) : t½ = 221,77, P = 1 957,61, toutes deux de la lecture à 2 %. Les horizons
    ont leur propre test, ci-dessus."""
    racine, pi_lu = ml.racine_de_la_branche((), 0.02, ml.REFERENCE)
    assert "3 % : " in racine.nature and "robustesse non évaluée" in racine.nature
    rep.comparer((pi_lu, racine.t_demi, racine.periode, racine.W),
                 publie=(0.03, pytest.approx(275.2699, abs=1e-4), pytest.approx(2338.49, abs=0.01), 2339),
                 mesure=(0.02, pytest.approx(221.7674, abs=1e-4), pytest.approx(1957.61, abs=0.01), 1958))


"""Tests de l'adaptateur du moteur `nations.scenarios.initial.etat_initial` (#175, commit 2).

Contrat : ADR 0015 (accepté le 26/11/2026, P258), points 9 et 10, décisions S3,
S4 et S7 ; plan de J3-e1, rang 3. Condition de `macro` sur S7, écrite avant
l'essai : une échelle extrême qui rend une grandeur non finie est refusée par un
refus typé et nommé, jamais propagée (ni `inf` ni `NaN` dans l'`EtatPays`).
L'identité au bit avec l'état que construisait `socle_partiel` à `5c19961` est
établie hors de cette batterie (instantané avant / après) et par les empreintes
des bancs (P250) ; ici, l'égalité au bit avec l'ouverture du script et les
propriétés de l'adaptateur.
"""

import ast
import dataclasses
import inspect
import math
import random
import sys
from dataclasses import fields, replace
from pathlib import Path

import pytest

from nations.blocs.banque import Banque
from nations.blocs.banque_centrale import BanqueCentrale
from nations.blocs.finances_publiques import FinancesPubliques
from nations.blocs.investissement import Investissement
from nations.blocs.menages import Menages, taux_reel_des_depots
from nations.blocs.prix import Prix
from nations.blocs.production import Production
from nations.blocs.travail import Travail
from nations.etat import schema
from nations.moteur.diagnostics import DefautDeDeclaration
from nations.moteur.ordonnanceur import (
    DeclarationDesEntrees,
    EntreesDuTour,
    assembler,
    executer_pas,
)
from nations.moteur.entrees_des_formes import ENTREES_DES_TABLES, entrees_des_tables
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE as REFERENCE
from nations.moteur.phases import PHASES
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.observation.observateur import ObservateurNul
from nations.scenarios import initial
from nations.scenarios import stationnaire as resolveur

RACINE = Path(__file__).resolve().parents[2]
MODULE = RACINE / "src" / "nations" / "scenarios" / "initial.py"
POINTS_PI = (0.0, 0.02, 0.10)
GRAINE = 20261113


def tables(**variations):
    """Tables de référence, variées par `variations` : {radical: {champ: valeur}}."""
    return replace(REFERENCE, **{radical: varier(getattr(REFERENCE, radical), **valeurs)
                                 for radical, valeurs in variations.items()})


def tables_a(pi):
    return tables(banque_centrale={"pi_etoile": pi})


def resoudre(parametres, normalisation=initial.NORMALISATION_DE_REFERENCE):
    return initial.etat_initial(parametres, normalisation, identifiant="A", graine=GRAINE)


def flottants(etat):
    """Tous les flottants d'un `EtatPays` (variables et niveaux du registre)."""
    valeurs = [getattr(etat, v.nom) for v in schema.VARIABLES if v.type is float]
    return valeurs + list(etat.registre_prix)


# --- Table fermée et correspondance des noms (point 9.5) -------------------------------


def test_correspondance_des_variables_en_bijection_avec_le_schema():
    assert set(initial.OUVERTURE_DES_VARIABLES) == {v.nom for v in schema.VARIABLES_DES_BLOCS}
    champs = initial.OUVERTURE_DES_VARIABLES.values()
    assert len(set(champs)) == len(initial.OUVERTURE_DES_VARIABLES)
    assert set(champs) <= set(resolveur.Ouverture._fields)
    assert set(cat.NOMS_POSTES) <= set(resolveur.Ouverture._fields)


def test_entrees_lues_sur_les_tables_sous_leurs_noms():
    """Chaque entrée du résolveur, hors normalisations, est un champ de table de même nom ; θ_G n'en
    est pas une (S4)."""
    noms = [c.name for c in fields(resolveur.EntreesStationnaires)]
    assert list(ENTREES_DES_TABLES) + ["p_0", "pr_0", "N_pa_0"] == noms
    for entree, (radical, champ) in ENTREES_DES_TABLES.items():
        assert entree == champ
        assert champ in {f.name for f in fields(getattr(REFERENCE, radical))}, entree
    assert ("finances_publiques", "theta_G") not in ENTREES_DES_TABLES.values()


def _autre_valeur(champ, valeur):
    """Valeur voisine dans le domaine : φ ∈ {0 ; 1} basculé, sinon un écart relatif de 1e−6."""
    if champ == "phi":
        return 1.0 - valeur
    return valeur * (1 + 1e-6) if valeur != 0.0 else 1e-6


def test_entrees_des_tables_lit_exactement_la_correspondance_declaree():
    """`entrees_des_tables` (accès nommés) lit chaque entrée sur le champ que déclare
    `ENTREES_DES_TABLES`, et sur lui seul : un champ varié ne change que son entrée. La cible π* et
    les normalisations viennent des arguments, non des tables ; `initial.resolution` passe celles des
    tables et de la normalisation reçues."""
    def lire(parametres, **valeurs):
        arguments = {"pi_etoile": parametres.banque_centrale.pi_etoile.valeur, "p_0": 1.0, "pr_0": 1.0,
                     "N_pa_0": 1.0}
        return entrees_des_tables(parametres, **(arguments | valeurs))
    temoin = lire(REFERENCE)
    assert temoin.pas_par_an == REFERENCE.cadre.pas_par_an
    for entree, (radical, champ) in ENTREES_DES_TABLES.items():
        if radical == "cadre":
            continue
        brute = getattr(getattr(REFERENCE, radical), champ)
        valeur = _autre_valeur(champ, getattr(brute, "valeur", brute))
        variees = tables(**{radical: {champ: valeur}})
        lues = lire(variees)
        ecarts = {c.name for c in fields(lues) if getattr(lues, c.name) != getattr(temoin, c.name)}
        assert ecarts == {entree} and getattr(lues, entree) == valeur, entree
    assert lire(tables_a(0.03), pi_etoile=0.02) == temoin and lire(REFERENCE, pi_etoile=0.03).pi_etoile == 0.03
    lues = lire(REFERENCE, p_0=2.0, pr_0=3.0, N_pa_0=5.0)
    assert (lues.p_0, lues.pr_0, lues.N_pa_0) == (2.0, 3.0, 5.0)
    autre = initial.Normalisation(2.0, 3.0, 5.0)
    assert initial.resolution(tables_a(0.03), autre).entrees == replace(lues, pi_etoile=0.03)
    assert replace(lues, p_0=1.0, pr_0=1.0, N_pa_0=1.0) == temoin


def test_signature_sans_argument_optionnel():
    signature = inspect.signature(initial.etat_initial)
    assert list(signature.parameters) == ["parametres", "normalisation", "identifiant", "graine"]
    for nom, parametre in signature.parameters.items():
        assert parametre.default is inspect.Parameter.empty, nom
    assert signature.parameters["identifiant"].kind is inspect.Parameter.KEYWORD_ONLY
    assert signature.parameters["graine"].kind is inspect.Parameter.KEYWORD_ONLY


# --- Égalité au bit avec l'ouverture du script --------------------------------------------


@pytest.mark.parametrize("pi", POINTS_PI)
def test_etat_egal_au_bit_a_l_ouverture_du_script(stationnaire, pi):
    """Aux trois π*, positions, variables, registre et θ_G égaux au bit à l'ouverture du script à
    ses paramètres (ν_G = 1,15) ; V^flux = V^stock (`identites.valeur_nette_stock`)."""
    par = replace(stationnaire.Parametres(), pi_cible=pi, nu_G=stationnaire.NU_G_RETENU)
    o = stationnaire.ouverture(stationnaire.etat_stationnaire(par), par)
    rendu = resoudre(tables_a(pi))
    etat = rendu.etat
    for nom in cat.NOMS_POSTES:
        assert getattr(etat, nom).hex() == float(o[nom]).hex(), nom
    for variable, champ in initial.OUVERTURE_DES_VARIABLES.items():
        assert getattr(etat, variable).hex() == float(o[champ]).hex(), variable
    assert [x.hex() for x in etat.registre_prix] == [float(x).hex() for x in o["registre"]]
    assert len(etat.registre_prix) == schema.NIVEAUX_DU_REGISTRE
    positions = {nom: getattr(etat, nom) for nom in cat.NOMS_POSTES}
    for secteur in cat.SECTEURS:
        assert getattr(etat, cat.VALEUR_NETTE_FLUX[secteur]) == idt.valeur_nette_stock(positions,
                                                                                       secteur)
    assert (etat.identifiant, etat.graine, etat.t) == ("A", GRAINE, 0)
    assert rendu.parametres.finances_publiques.theta_G.hex() == float(o["theta_G"]).hex()


def test_litteral_theta_G_de_la_table_egal_au_bit_au_resolu():
    """S3 : le littéral θ_G de la table de référence (π* = 2 %) vaut au bit le θ_G résolu."""
    assert REFERENCE.banque_centrale.pi_etoile.valeur == 0.02
    rendu = resoudre(REFERENCE)
    assert rendu.parametres.finances_publiques.theta_G.hex() == \
        REFERENCE.finances_publiques.theta_G.hex()
    assert rendu.parametres == REFERENCE


# --- Tables alignées et conventions de sélection (points 9.2 à 9.4, 10) ------------------


@pytest.mark.parametrize("pi", POINTS_PI)
def test_seul_theta_G_est_aligne(pi):
    recues = tables_a(pi)
    alignees = resoudre(recues).parametres
    for champ in fields(recues):
        if champ.name != "finances_publiques":
            assert getattr(alignees, champ.name) is getattr(recues, champ.name), champ.name
    assert alignees.finances_publiques == replace(
        recues.finances_publiques, theta_G=alignees.finances_publiques.theta_G)


@pytest.mark.parametrize("theta_G", [0.05, 0.3, 0.9])
def test_theta_G_recu_n_est_pas_lu(theta_G):
    """S4 : θ_G de l'ensemble reçu varié, état et tables alignées identiques au bit."""
    temoin = resoudre(tables_a(0.10))
    varie = resoudre(tables(banque_centrale={"pi_etoile": 0.10},
                            finances_publiques={"theta_G": theta_G}))
    assert varie.etat == temoin.etat
    assert [x.hex() for x in flottants(varie.etat)] == [x.hex() for x in flottants(temoin.etat)]
    assert varie.parametres == temoin.parametres


@pytest.mark.parametrize("pi", POINTS_PI)
def test_pi_etoile_lu_sur_la_table_et_conventions_de_l_etat_initial(pi):
    """π^e_0 = π*_0 = π* de la table ; r̂*_0 = r̄ ; ϱ̄_L = ϱ_{L,0} (point 10)."""
    recues = tables_a(pi)
    etat = resoudre(recues).etat
    assert etat.pi_e == etat.pi_etoile == recues.banque_centrale.pi_etoile.valeur == pi
    assert etat.r_hat_etoile == recues.banque_centrale.r_bar.valeur
    assert etat.varrho_bar_L == (1 + etat.i_L) / (1 + pi) - 1
    # ϱ̄_D = ϱ_{D,0} par la fonction du bloc : x = 0 au bit à l'ouverture du pas 0 (ADR 0014,
    # annotation du 30/12/2026 (rang 3), point 4 ; #340).
    assert etat.varrho_bar_D == taux_reel_des_depots(etat.i_D, etat.pi_etoile)


@pytest.mark.parametrize("pi", POINTS_PI)
def test_etat_resolu_sans_defaut_de_condition_jointe(pi):
    """#122 (critère 4) : l'état résolu aux trois π* passe les conditions jointes du schéma,
    IN^vol et IN strictement positifs (la condition IN^vol = 0 ⇒ IN = 0 tient sans cas limite)."""
    etat = resoudre(tables_a(pi)).etat
    assert schema.defaut_des_conditions_jointes(
        {nom: getattr(etat, nom) for nom in schema.CHAMPS}) is None
    assert etat.IN_vol > 0.0 and etat.IN > 0.0


def test_identite_traversee_sans_effet_sur_les_valeurs():
    a = resoudre(REFERENCE).etat
    b = initial.etat_initial(REFERENCE, initial.NORMALISATION_DE_REFERENCE, identifiant="B",
                             graine=7).etat
    assert (b.identifiant, b.graine) == ("B", 7)
    assert replace(b, identifiant="A", graine=GRAINE) == a


# --- Refus typés (point 8.2) -------------------------------------------------------------


@pytest.mark.parametrize("variations, attendu", [
    ({"finances_publiques": {"theta_Tr": 0.5}}, ("theta_G",)),
    ({"banque": {"varpi_L": 0.0, "varpi_D": 0.0}}, ("existence_dividende_banque",)),
])
def test_condition_d_existence_violee_refusee(variations, attendu):
    with pytest.raises(resolveur.EtatStationnaireInexistant) as refus:
        resoudre(tables(**variations))
    assert tuple(c.identifiant for c in refus.value.conditions) == attendu


def test_etat_sans_dette_admis():
    """P748 (#148) : τ_H = 0,9 à θ_G résolu, refusé sur B ≥ 0 et B_Bk ≥ 0 avant la décision M57, donne un État sans titres, dont
    l'épargne est au compte du Trésor ; il reste sur son sentier à 1e−8 près après 6 pas."""
    rendu = resoudre(tables(finances_publiques={"tau_H": 0.9}))
    etat = rendu.etat
    assert (etat.B_H, etat.B_Bk, etat.B_CB) == (0.0, 0.0, 0.0) and etat.M_G > 1.0
    assert _ecart_au_sentier(rendu, 6) <= 1e-8


# Frontière de chaque condition de #226, trouvée par bissection sur un paramètre des tables :
# (tables, frontière du paramètre varié, condition). L'état existe au-dessus, non au-dessous.
FRONTIERES = {
    "marge_plafond_H5": (lambda x: tables(menages={"nu_H": x}, investissement={"lv_etoile": 0.15}),
                         0.0831957019329743),
    "I_vol": (lambda x: tables(production={"g_pr": -0.03}, banque_centrale={"pi_etoile": 0.0},
                               investissement={"delta": x, "lv_etoile": 0.0}),
              12 * (1 - 0.97 ** (1 / 12))),
    "K": (lambda x: tables(production={"g_pr": 0.0}, banque_centrale={"pi_etoile": -0.03},
                           investissement={"delta": x, "lv_etoile": 0.0}),
          12 * (1 - 0.97 ** (1 / 12))),
    "caisse_phase_4": (lambda x: tables(investissement={"nu_F": x}), 0.0501397860939451),
    "marge_plafond_E6": (lambda x: tables(
        finances_publiques={"nu_G": x, "tau_H": 0.0, "tau_F": 0.2, "theta_Tr": 0.02, "phi_b": 0.0},
        banque_centrale={"pi_etoile": 0.10}), 1.0096388916720553),
    "caisse_phase_6": (lambda x: tables(
        finances_publiques={"nu_G": x, "tau_H": 0.0, "tau_F": 0.0, "theta_Tr": 0.0, "phi_b": 0.0},
        banque_centrale={"pi_etoile": 0.10}), 1.0096388916720558),
}


@pytest.mark.parametrize("identifiant", FRONTIERES)
def test_condition_d_existence_des_deux_cotes_de_sa_frontiere(identifiant):
    """#226, critère 1 : à 1e−6 relatif au-dessus de la frontière, l'état est rendu ; à 1e−6
    au-dessous, `EtatStationnaireInexistant` nomme la condition, et elle seule. Paramètres variés :
    ν_H (C ≤ D_H), δ (I^vol > 0 sous g_pr = −3 % ; K > 0 sous π* = −3 %), ν_F (caisse de la phase 4),
    ν_G (plafond de E6, à θ_Tr = 0,02 et τ_F = 0,2 ; caisse de la phase 6, sans transferts ni impôt
    des entreprises ; ces deux à φ_b = 0 : à τ_H = 0, le rappel de dette remplit la caisse, #338)."""
    construire, frontiere = FRONTIERES[identifiant]
    assert resoudre(construire(frontiere * (1 + 1e-6))).etat.t == 0
    with pytest.raises(resolveur.EtatStationnaireInexistant, match=identifiant) as refus:
        resoudre(construire(frontiere * (1 - 1e-6)))
    assert tuple(c.identifiant for c in refus.value.conditions) == (identifiant,)


def _tables_tirees(rng):
    """Tables tirées dans leur domaine, une fois sur deux près des bords des conditions de #226 ; les
    bords fermés (lv*, θ_Tr, τ_H, τ_F nuls ; θ_CB et φ à 0 ou 1) sont tirés avec une probabilité
    non nulle. `None` si une table refuse le tirage."""
    u = rng.uniform
    v = {
        "production": {"lambda_v": u(0.5, 11), "lambda_IN": u(0.2, 12), "sigma": u(0.02, 0.5),
                       "g_pr": u(-0.03, 0.06), "kappa": u(0.5, 4)},
        "travail": {"lambda_w": u(0.05, 3), "beta": u(0.2, 5), "U_eq": u(0.01, 0.3),
                    "lambda_N": u(0.5, 12), "g_N": u(-0.02, 0.03)},
        "prix": {"mu_bar": u(0.1, 1.5), "lambda_mu": u(0.2, 12), "psi_xi": u(0, 2)},
        "menages": {"nu_H": u(0.05, 2), "lambda_H": u(0.05, 0.49)},
        "investissement": {"delta": u(0.01, 0.15), "tu_bar": u(0.5, 1.2),
                           "lambda_ti": u(0.005, 0.2), "eta_r": u(0, 10), "zeta": u(0, 20),
                           "lv_etoile": rng.choice([0.0, u(0, 0.9)]), "nu_F": u(0.05, 0.6)},
        "banque": {"varpi_L": u(-0.01, 0.06), "varpi_D": u(-0.01, 0.04), "vartheta": u(0.02, 0.4)},
        "banque_centrale": {"a_pi": u(0.1, 1.4), "a_I": u(0.05, 1), "lambda_e": u(0.1, 12),
                            "theta_CB": rng.choice([0.0, u(0, 1), 1.0]),
                            "pi_etoile": u(-0.03, 0.2), "r_bar": u(-0.045, 0.06)},
        "finances_publiques": {"nu_G": u(1.01, 1.6), "theta_Tr": rng.choice([0.0, u(0, 0.25)]),
                               "tau_H": u(0, 0.6), "tau_F": rng.choice([0.0, u(0, 0.5)]),
                               "phi": rng.choice([0.0, 1.0])},
    }
    if rng.random() < 0.5:
        v["menages"]["nu_H"] = u(0.02, 0.3)
        v["finances_publiques"].update(nu_G=u(1.0001, 1.1), theta_Tr=rng.choice([0.0, u(0, 0.4)]),
                                       tau_H=rng.choice([0.0, u(0, 0.2)]))
        v["banque_centrale"]["pi_etoile"] = u(-0.04, 0.6)
    try:
        return tables(**v)
    except (DefautDeDeclaration, ValueError):
        return None


def _ecart_au_sentier(rendu, nb_pas):
    """Plus grand écart relatif des variables de l'état à leur sentier de croissance après `nb_pas`
    pas du socle complet sans choc ; dénominateur plancher : 1e−6 fois le capital pour un montant
    ou un volume, 1e−3 pour un taux (une variable du sentier peut être nulle)."""
    p, depart = rendu.parametres, rendu.etat
    f_pr, f_N, f_P = ((1 + x) ** (1 / 12) for x in (
        p.production.g_pr.valeur, p.travail.g_N.valeur, p.banque_centrale.pi_etoile.valeur))
    G_r, Gamma = f_pr * f_N, f_pr * f_N * f_P
    facteurs = {"v_e": G_r, "IN_vol": G_r, "pr": f_pr, "K_vol": G_r, "W": f_pr * f_P, "U": 1.0,
                "N": f_N, "N_pa": f_N, "mu_tilde": 1.0, "i_L": 1.0, "i_D": 1.0, "pi_e": 1.0,
                "r_hat_etoile": 1.0, "pi_etoile": 1.0, "YD_m1": Gamma, "ti": 1.0, "y_m1": G_r,
                "T_F_m1": Gamma, "varrho_bar_D": 1.0, "varrho_bar_L": 1.0, "Y_HS_m1": Gamma}
    assert set(facteurs) == {v.nom for v in schema.VARIABLES_DES_BLOCS}
    facteurs |= dict.fromkeys(cat.NOMS_POSTES, Gamma)
    taux = {"i_L", "i_D", "pi_e", "r_hat_etoile", "pi_etoile", "varrho_bar_D", "varrho_bar_L"}
    ordonnanceur = assembler(
        PHASES, (Production(), Travail(), Prix(), Menages(), Investissement(), Banque(),
                 BanqueCentrale(), FinancesPubliques()),
        p, DeclarationDesEntrees(("varsigma_L", "varsigma_B"), ("ecart_taux",)))
    entrees = EntreesDuTour((("varsigma_L", 0.0), ("varsigma_B", 0.0)), (("ecart_taux", 0.0),))
    etat = depart
    for _ in range(nb_pas):
        etat = executer_pas(etat, entrees, ordonnanceur, ObservateurNul())
    pire = 0.0
    for nom, facteur in facteurs.items():
        attendu = getattr(depart, nom) * facteur ** nb_pas
        plancher = 1e-3 if nom in taux else 1e-6 * depart.K * facteur ** nb_pas
        pire = max(pire, abs(getattr(etat, nom) - attendu) / max(abs(attendu), plancher))
    return pire


def test_tout_etat_accepte_reste_sur_son_sentier():
    """#226, critère 2 : sur 3 000 tables tirées à graine fixe dans leur domaine, bords compris, tout
    état accepté reste sur son sentier à 1e−8 près après 6 pas, sans arrêt du moteur ni du noyau ;
    aucun refus n'est d'un autre type. Le lot n'est pas vide : états acceptés, dont des États sans
    dette (P748), et refus où chacune des conditions de #226 est relevée, comptés."""
    rng = random.Random(226)
    acceptes, sans_dette, relevees = 0, 0, dict.fromkeys(FRONTIERES, 0)
    for i in range(3000):
        parametres = _tables_tirees(rng)
        if parametres is None:
            continue
        try:
            rendu = resoudre(parametres)
        except resolveur.EtatStationnaireInexistant as refus:
            for condition in refus.conditions:
                if condition.identifiant in relevees:
                    relevees[condition.identifiant] += 1
            continue
        acceptes += 1
        sans_dette += rendu.etat.B_Bk + rendu.etat.B_CB == 0.0
        assert _ecart_au_sentier(rendu, 6) <= 1e-8, i
    assert acceptes >= 300 and sans_dette >= 50, (acceptes, sans_dette)
    assert all(n >= 5 for n in relevees.values()), relevees


def test_marge_de_E6_negative_sans_transferts_admise_si_la_caisse_tient():
    """#226, critère 5 : à θ_Tr = 0, le plafond de E6 n'est pas contraignant ; un état dont la marge est
    négative mais la caisse du Trésor ≥ 0 en fin de phase 6, grâce à l'impôt des entreprises, est
    admis et reste sur son sentier à 1e−8 près après 6 pas. φ_b = 0 : à τ_H = 0, le rappel de dette
    rendrait la marge positive (#338)."""
    parametres = tables(
        finances_publiques={"nu_G": 1.005, "tau_H": 0.0, "tau_F": 0.2, "theta_Tr": 0.0, "phi_b": 0.0},
        banque_centrale={"pi_etoile": 0.10})
    e = initial.resolution(parametres, initial.NORMALISATION_DE_REFERENCE).etat
    marge = e.M_G + e.T_H - e.interets - e.G - e.Tr
    assert e.Tr == 0.0 and marge < 0.0 <= marge + e.T_F
    assert _ecart_au_sentier(resoudre(parametres), 6) <= 1e-8


def test_l_etat_sans_credit_est_rendu():
    """lv* = 0 est dans le domaine : la marge d'existence rapportée à L est sans objet (NaN dans le
    résolveur), l'état est rendu fini."""
    etat = resoudre(tables(investissement={"lv_etoile": 0.0})).etat
    assert etat.L == 0.0
    assert all(math.isfinite(x) for x in flottants(etat))


# --- Normalisation et échelles extrêmes (S7) ----------------------------------------------


@pytest.mark.parametrize("valeur", [0.0, -1.0, math.inf, math.nan, 1, True, "1"])
def test_normalisation_hors_domaine_refusee(valeur):
    for position in range(3):
        arguments = [1.0, 1.0, 1.0]
        arguments[position] = valeur
        with pytest.raises(initial.NormalisationHorsDomaine):
            initial.Normalisation(*arguments)


def test_normalisation_de_reference():
    assert initial.NORMALISATION_DE_REFERENCE == initial.Normalisation(1.0, 1.0, 1.0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        initial.NORMALISATION_DE_REFERENCE.p_0 = 2.0


@pytest.mark.parametrize("normalisation", [
    (1e300, 1.0, 1.0), (1e-300, 1.0, 1.0), (1.0, 1e300, 1.0), (1.0, 1e-300, 1.0),
    (1.0, 1.0, 1e300), (1.0, 1.0, 1e-300),
])
def test_echelle_extreme_representable_rendue_finie_et_homogene(normalisation):
    """Aux bornes p_0 = 1e300 et 1e−300 (et de même pour pr_0, N^pa_0), l'état est fini et
    homogène de degré un : K/(p_0 pr_0 N^pa_0) égal à celui de référence à 1e−12 près."""
    rendu = resoudre(REFERENCE, initial.Normalisation(*normalisation))
    assert all(math.isfinite(x) for x in flottants(rendu.etat))
    reference = resoudre(REFERENCE).etat
    produit = normalisation[0] * normalisation[1] * normalisation[2]
    assert rendu.etat.K / produit == pytest.approx(reference.K, rel=1e-12, abs=0.0)
    assert rendu.parametres.finances_publiques.theta_G == pytest.approx(
        REFERENCE.finances_publiques.theta_G, rel=1e-12, abs=0.0)


@pytest.mark.parametrize("normalisation, grandeur", [
    ((1e307, 1.0, 1.0), "V_F"),  # dépassement : grandeur infinie
    ((1.7e308, 1.0, 1.0), "K"),
    ((1.0, 1.0, 1.7e308), "IN_vol"),
    ((1e200, 1e200, 1.0), "W"),
    ((1e-200, 1e-200, 1.0), "ZeroDivisionError"),  # sous-dépassement : division par zéro
])
def test_echelle_qui_rend_une_grandeur_non_finie_refusee_sous_un_type_nomme(normalisation,
                                                                            grandeur):
    """Condition de `macro` sur S7 : refus `EchelleNonRepresentable`, nommant la grandeur, jamais un
    état portant `inf` ou `NaN`, ni une condition d'existence relevée en `inf` ou `NaN`."""
    n = initial.Normalisation(*normalisation)
    with pytest.raises(initial.EchelleNonRepresentable) as refus:
        resoudre(REFERENCE, n)
    assert refus.value.normalisation == n
    assert refus.value.grandeur == grandeur
    assert not isinstance(refus.value, resolveur.EtatStationnaireInexistant)


@pytest.mark.parametrize("position, grandeur", [(0, "p"), (1, "pr"), (2, "N_pa")])
@pytest.mark.parametrize("valeur", [1e-310, 1e-320, 5e-324])
def test_echelle_qui_rend_une_grandeur_denormale_refusee_sous_un_type_nomme(position, grandeur,
                                                                            valeur):
    """Précision de `macro` sur S7 (écrite avant l'essai) : toute grandeur de l'état est 0,0 ou un
    flottant normal ; une normalisation dénormale (p_0, pr_0 ou N^pa_0) est refusée par
    `EchelleNonRepresentable` avant le relevé des conditions d'existence (5e−324 ne sort plus en
    `EtatStationnaireInexistant`)."""
    arguments = [1.0, 1.0, 1.0]
    arguments[position] = valeur
    n = initial.Normalisation(*arguments)
    with pytest.raises(initial.EchelleNonRepresentable) as refus:
        resoudre(REFERENCE, n)
    assert (refus.value.grandeur, refus.value.valeur) == (grandeur, valeur)
    assert not isinstance(refus.value, resolveur.EtatStationnaireInexistant)


def test_grandeur_denormale_venue_d_un_parametre_de_table_refusee():
    """La cause peut être un paramètre de table (audit, C1) : t̄u = 5e−324 rend tu dénormal."""
    with pytest.raises(initial.EchelleNonRepresentable, match="aux tables reçues") as refus:
        resoudre(tables(investissement={"tu_bar": 5e-324}))
    assert (refus.value.grandeur, refus.value.valeur) == ("tu", 5e-324)


@pytest.mark.parametrize("nom", ["kappa", "sigma"])
def test_parametre_a_dbl_min_admis_par_la_table_puis_refuse_a_la_resolution(nom):
    """Q-b (#125 ; P422, option (a), étendue à σ sur avis de `macro`) : les domaines de κ et σ
    dans la table, κ ≥ DBL_MIN et σ ≥ DBL_MIN, sont des domaines de représentabilité (paramètre
    normal), non des domaines d'existence de l'état stationnaire. À DBL_MIN, le paramètre est
    admis par la table, puis la résolution le refuse par le refus typé
    `EchelleNonRepresentable`, qui nomme une grandeur dénormale de l'état stationnaire : ni
    exception brute, ni `EtatStationnaireInexistant`, ni état rendu."""
    dbl_min = sys.float_info.min
    parametres = tables(production={nom: dbl_min})
    assert getattr(parametres.production, nom) == dbl_min
    with pytest.raises(initial.EchelleNonRepresentable) as refus:
        resoudre(parametres)
    assert not isinstance(refus.value, resolveur.EtatStationnaireInexistant)
    assert refus.value.grandeur in resolveur.EtatStationnaire._fields
    assert 0.0 < abs(refus.value.valeur) < dbl_min


@pytest.mark.parametrize("position", range(3))
@pytest.mark.parametrize("valeur", [1e300, 1e-300])
def test_aux_bornes_toute_grandeur_est_nulle_ou_normale(position, valeur):
    """À 1e±300 sur chaque normalisation, chaque flottant de l'`EtatPays` et θ_G est 0,0 ou normal."""
    arguments = [1.0, 1.0, 1.0]
    arguments[position] = valeur
    rendu = resoudre(REFERENCE, initial.Normalisation(*arguments))
    for x in flottants(rendu.etat) + [rendu.parametres.finances_publiques.theta_G]:
        assert x == 0.0 or (math.isfinite(x) and abs(x) >= sys.float_info.min), x


# --- Imports (point 9.7) ----------------------------------------------------------------------


def test_imports_de_l_adaptateur():
    """`nations.etat`, `nations.moteur.parametres`, `nations.moteur.entrees_des_formes`,
    `nations.noyau` et le résolveur seuls."""
    importes = set()
    for noeud in ast.walk(ast.parse(MODULE.read_text(encoding="utf-8"))):
        if isinstance(noeud, ast.ImportFrom):
            assert noeud.level == 0
            importes.add(noeud.module)
        elif isinstance(noeud, ast.Import):
            importes.update(a.name for a in noeud.names)
    de_nations = {m for m in importes if m.split(".")[0] == "nations"}
    admis = ("nations.etat", "nations.moteur.parametres",
             "nations.moteur.entrees_des_formes", "nations.noyau",
             "nations.scenarios")
    hors = {m for m in de_nations if not any(m == a or m.startswith(a + ".") for a in admis)}
    assert de_nations and hors == set()
    assert importes - de_nations <= {"__future__", "math", "sys", "types", "dataclasses"}


def test_domaine_des_tables_refuse_a_la_construction():
    """Une table hors domaine reste refusée à sa construction (point 8.4), avant l'adaptateur."""
    with pytest.raises(DefautDeDeclaration):
        varier(REFERENCE.finances_publiques, nu_G=1.0)

"""Quatre termes d'équations nuls ou neutres au socle, éprouvés hors du socle (#326 ; défaut
mineur 1 du lot 3 de l'audit de la version 1 ; précédent : E5, #287).

Aux tables de référence et sans scénario, B_CB = Res = E^CB = 0, N^pa = 1, ς_L = 0 et g_N = 0 : une
faute sur l'assiette de E4, sur N^pa dans la production potentielle (E1, E6), sur la part refusée
d'un remboursement (F1) ou sur la croissance de la population (S3) y est sans effet. Chaque test
exécute la méthode de phase du bloc sur une vue d'essai où ces termes ne sont pas neutres, et la
compare à un littéral calculé à la main depuis l'équation de la spécification, sans fonction du
bloc ni conversion du moteur.
"""

import math
import types

import pytest

from nations.blocs.finances_publiques import FinancesPubliques
from nations.blocs.investissement import Investissement
from nations.moteur.parametres import TauxDeFlux

SEUIL = 1e-12  # relatif, écrit avant l'essai (celui de #287)


class _VueDEssai:
    """Vue d'essai, stricte : une lecture non prévue (paramètre, poste, variable) lève une erreur.
    Elle n'est pas la vue du moteur (aucun contrôle de droits) : elle isole le câblage d'une
    méthode de phase."""

    def __init__(self, tables, ouverture, lues, dernier_prix=math.nan):
        self.parametres = types.SimpleNamespace(
            **{radical: types.SimpleNamespace(**champs) for radical, champs in tables.items()})
        self.ouverture = types.SimpleNamespace(**ouverture)
        self.lire = lues.__getitem__
        self.dernier_prix = lambda: dernier_prix
        self.pas, self.etat, self.lignes = {}, {}, {}

    def ecrire_pas(self, nom, valeur):
        assert nom not in self.pas
        self.pas[nom] = valeur

    def ecrire_etat(self, nom, valeur):
        assert nom not in self.etat
        self.etat[nom] = valeur

    def proposer(self, ligne, montants):
        assert ligne not in self.lignes
        self.lignes[ligne] = dict(montants)


def _egal(x, attendu):
    return abs(x / attendu - 1.0) <= SEUIL


def _phase_2_du_bloc_9(theta_G=0.2, theta_Tr=0.1):
    """Phase 2 du bloc 9 : positions toutes non nulles et distinctes (u.m.), N^pa = 40 personnes,
    pr = 2 u.v. par personne et par pas, P_{t−1} = 1,5 u.m. par u.v., taux par an."""
    vue = _VueDEssai(
        tables={"finances_publiques": {"theta_G": theta_G, "theta_Tr": theta_Tr, "tau_H": 0.25,
                                       "phi": 1.0, "phi_b": TauxDeFlux(0.06)},
                "cadre": {"pas_par_an": 12},
                "travail": {"U_eq": 0.05},
                "banque_centrale": {"r_bar": types.SimpleNamespace(valeur=0.01)}},
        ouverture={"pr": 2.0, "N_pa": 40.0, "Y_HS_m1": 60.0, "pi_etoile": 0.02, "B_H": 100.0,
                   "B_Bk": 600.0, "B_CB": 300.0, "L_CB": 50.0, "Res": 180.0, "M_G": 30.0},
        lues={"pi_etoile_pas": 0.002, "Gamma_e": 1.004, "i_CB": 0.05, "b_bar": 0.5}, dernier_prix=1.5)
    FinancesPubliques().phase_2(vue)
    return vue.pas


def test_assiette_de_la_couverture_des_interets():
    """E4 : T^cou = φ (i_CB − i^ref)(B − M^G − E^CB)/n_a, B = B_H + B_Bk + B_CB,
    E^CB = B_CB + L^CB − Res − M^G."""
    # i^ref = 1,01 × 1,02 − 1 = 0,0302, écart 0,05 − 0,0302 = 0,0198 ; B = 1 000 ;
    # E^CB = 300 + 50 − 180 − 30 = 140 ; assiette 1 000 − 30 − 140 = 830 ;
    # T^cou = 0,0198 × 830/12 = 1,3695.
    assert _egal(_phase_2_du_bloc_9()["T_cou"], 1.3695)


def test_rappel_de_dette_dans_l_impot_et_les_transferts():
    """Rappel (#338) : T^rap = (φ_b/n_a)(D_c − b̄ n_a P_{t−1}(1 + π^{∗,pas}) y^pot), dernier terme de E3. Mutations : dette brute ;
    signe ; n_a, prix ou π^{∗,pas} oublié dans D̄ ; T^rap absent de E3."""
    # y^pot = 76 (test suivant) ; D̄ = 0,5 × 12 × 1,5 × 1,002 × 76 = 685,368 ; D_c = 830 ; 0,06/12 = 0,005 ;
    # T^rap = 0,005 × 144,632 = 0,72316 ; T_H = 0,25 × 1,004 × 60 + 1,3695 + 0,72316 = 17,15266.
    pas = _phase_2_du_bloc_9()
    assert _egal(pas["T_rap"], 0.72316) and _egal(pas["T_H"], 17.15266)


def test_plafond_des_transferts_lit_l_impot_rappel_compris():
    """Critère 7 (c) de #338 : caisse réduite, le plafond de E6 est actif et T^rap ≠ 0 ; Tr = max(0 ; M^G + T_H − intérêts − G^plan),
    T_H rappel compris, à 1e−12 près. Mutation : plafond lu sur l'impôt d'avant le rappel."""
    # θ_G = 0,35 : G^visé = 39,9798, la dépense prend toute la caisse, G^plan = M^G = 30 ; Tr^lev = 22,8456 à θ_Tr = 0,2 ;
    # intérêts 0,05 × 1 000/12 = 4,1666… ; Tr = 17,15266 − 4,1666… (impôt : test précédent).
    pas = _phase_2_du_bloc_9(theta_G=0.35, theta_Tr=0.2)
    attendu = 17.15266 - 50.0 / 12.0
    assert pas["G_plan"] == 30.0 and pas["T_rap"] != 0.0
    plafond = 30.0 + pas["T_H"] - (pas["iB_BH"] + pas["iB_BBk"] + pas["iB_BCB"]) - pas["G_plan"]
    assert 0.0 < pas["Tr"] < pas["Tr_lev"], "plafond inactif : le critère n'est pas éprouvé"
    assert abs(pas["Tr"] / plafond - 1.0) <= 1e-12 and _egal(pas["Tr"], attendu)
    assert abs(pas["Tr"] / (plafond - pas["T_rap"]) - 1.0) > 0.01


def test_population_active_dans_la_production_potentielle():
    """E1 et E6 : G^visé = P_{t−1}(1 + π^{∗,pas}) θ_G y^pot et Tr^lev = P_{t−1}(1 + π^{∗,pas}) θ_Tr
    y^pot, y^pot = pr (1 − U^eq) N^pa."""
    # y^pot = 2 × 0,95 × 40 = 76 ; G^visé = 1,5 × 1,002 × 0,2 × 76 = 22,8456, sous M^G = 30 ;
    # Tr^lev = 1,5 × 1,002 × 0,1 × 76 = 11,4228.
    pas = _phase_2_du_bloc_9()
    assert _egal(pas["G_vise"], 22.8456)
    assert pas["G_plan"] == pas["G_vise"]
    assert _egal(pas["Tr_lev"], 11.4228)


@pytest.mark.parametrize("L, demande, servi", [
    (382.0, 20.0, 10.0),     # hausse demandée : la moitié est refusée
    (412.0, -10.0, -10.0)])  # remboursement : accepté en entier
def test_part_refusee_sans_effet_sur_un_remboursement(L, demande, servi):
    """F1, ς_L = 0,5 : ΔL = (1 − ς_L) max(ΔL^d ; 0) + min(ΔL^d ; 0), ligne 18."""
    # ΔL^d = lv* [(1 − δ/n_a) K + I^plan] − L = 0,4 × (0,995 × 1 000 + 10) − L = 402 − L.
    vue = _VueDEssai(tables={"investissement": {"lv_etoile": 0.4}},
                     ouverture={"K": 1000.0, "L": L},
                     lues={"delta_pas": 0.005, "I_plan": 10.0, "varsigma_L": 0.5})
    Investissement().phase_3(vue)
    assert _egal(vue.pas["Delta_L_d"], demande)
    assert set(vue.lignes) == {"18"} and _egal(vue.lignes["18"]["Delta_L"], servi)


def test_croissance_de_la_population_dans_le_plan_d_investissement():
    """S3 : I^{vol,plan} = ti (1 + g)^{1/n_a} y_{t−1} exp[−η_r(ϱ_L − ϱ̄_L)], 1 + g = (1 + g_pr)(1 +
    g_N), à g_pr = 2 % et g_N = 1 % par an (g_N = 0 au socle)."""
    # (1 + g)^{1/12} = 1,0302^{1/12} = 1,0024824894659052 ; ϱ_L = 1,0506/1,02 − 1 = 0,03, écart
    # 0,01, exp(−2 × 0,01) = 0,98019867330675… ; 0,2 × 50 = 10 ;
    # I^{vol,plan} = 9,826320061877336 ; à g_N = 0, 1,02^{1/12} rendrait 9,8181…
    vue = _VueDEssai(tables={"investissement": {"eta_r": 2.0, "tu_bar": 0.8, "zeta": 8.0}},
                     ouverture={"ti": 0.2, "y_m1": 50.0, "varrho_bar_L": 0.02, "i_L": 0.0506,
                                "pi_etoile": 0.02},
                     lues={"facteur_g": 1.0024824894659052, "pi_etoile_pas": 0.002},
                     dernier_prix=1.5)
    Investissement().phase_2(vue)
    assert _egal(vue.pas["I_vol_plan"], 9.826320061877336)

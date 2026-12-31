"""Bloc 5, ménages : lignes « J3 » de classe (a) de la fiche 5 (#60).

Classe (a) du classement du rang 1a de J3-d1 (avis de `macro`, § 1 ; fiche 5, § 9.6) :
état stationnaire de H2 à H5 par appel direct sur l'ouverture du script, à π* ∈ {0 ; 2 ;
10 %} et n_a ∈ {4 ; 12 ; 52} (P77 : n_a ≠ 12 par les fonctions pures et le script) ; identité
du cas à 90 % et cas des impôts doublés (noyau et bloc 5, autres montants posés à la main) ;
lecture de l'inflation (#58) ; effet d'un changement de cible ; phases ; bornes (a) et (b) ;
conditions de domaine ; empreinte. Les mesures publiées de classe (a) (boucle propre,
continuum hors C2, part d'un transfert) sont dans `tests/invariants/test_menages.py`. S'y
ajoutent la lecture nette de D_H (ADR 0013, annotation du 14/11/2026 (rang 1b de J3-d1),
point 4) à −1 ulp et à −0,5 ε S, et la table `menages` (point 2). Seuils écrits avant l'essai
(fiche 5, § 9.6 ; critère de #60, `docs/feuille-de-route.md` § 1), non déplacés.
"""

import ast
import dataclasses
import inspect
import math

import numpy as np
import pytest

from nations.blocs import menages as bloc
from nations.etat import schema
from nations.moteur.contrat_bloc import GRAND_LIVRE, OUVERTURE, Lecture
from nations.moteur.conversions import facteur_par_pas, par_pas
from nations.moteur.diagnostics import DefautDeDeclaration
from nations.moteur.parametres import TauxDeCroissance, TauxDeFlux, varier
from nations.moteur.parametres import menages as table_menages
from nations.moteur.parametres.ensemble import (
    PARAMETRES_DE_REFERENCE,
    coefficient_de_richesse,
)
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.noyau.grand_livre import FluxPropose, ouvrir_pas

N_A = PARAMETRES_DE_REFERENCE.cadre.pas_par_an
TABLE = PARAMETRES_DE_REFERENCE.menages
EPSILON = PARAMETRES_DE_REFERENCE.cadre.tolerance_identite_pas
# Seuils écrits avant l'essai (fiche 5, § 9.6).
SEUIL_ETAT_STATIONNAIRE = 1e-10  # relatif
SEUIL_IDENTITE = 1e-12  # × S
SEUIL_IMPOTS_DOUBLES = 1e-12  # relatif
POINTS_PI = (0.0, 0.02, 0.10)
POINTS_N_A = (4, 12, 52)


def gamma_e_et_cible(pi, n_a, g_pr=0.02, g_N=0.0):
    """Γ^e = f(g_pr) · f(g_N) · f(π*), γ^e et π^{∗,pas} sur la cible π*, f(x) = (1 + x)^{1/n_a}
    (P88), à n_a pas par an ; à n_a = 12, par les conversions du moteur (forme de Γ^e,
    `nations.moteur.ouverture`), ailleurs par la forme du script (`resolveur.facteurs`)."""
    if n_a == N_A:
        f = facteur_par_pas(TauxDeCroissance(pi))
        gamma = (facteur_par_pas(TauxDeCroissance(g_pr))
                 * facteur_par_pas(TauxDeCroissance(g_N)) * f)
        return gamma, gamma - 1.0, f - 1.0
    f = (1 + pi) ** (1 / n_a)
    gamma = (1 + g_pr) ** (1 / n_a) * (1 + g_N) ** (1 / n_a) * f
    return gamma, gamma - 1.0, f - 1.0


def plan(D_H, B_H, YD_m1, pi, n_a=N_A, nu_H=TABLE.nu_H, lambda_H=TABLE.lambda_H.valeur,
         x=0.0, eta_D=TABLE.eta_D):
    """H2 à H5 par les fonctions du bloc, qui lisent D_H en max(0 ; ·) (#142) ; `x` = ϱ_D − ϱ̄_D,
    écart du taux réel des dépôts à sa norme (nul par défaut, #340) ; `V_H` rendu :
    Ṽ_H = max(0 ; D_H) + B_H, pour les critères."""
    Gamma_e, gamma_e, pis = gamma_e_et_cible(pi, n_a)
    V_H = max(0.0, D_H) + B_H
    YD_e = bloc.revenu_attendu(Gamma_e, YD_m1)
    V_etoile = bloc.richesse_visee(nu_H, n_a, YD_e, pis, D_H, B_H)
    C_regle = bloc.plan_de_la_regle(YD_e, gamma_e, D_H, B_H, lambda_H / n_a, V_etoile,
                                    eta_D, x, 0.0)
    return {"YD_e": YD_e, "V_etoile_H": V_etoile, "C_regle": C_regle,
            "C_plan": bloc.budget_de_consommation(D_H, C_regle), "V_H": V_H,
            "pis": pis, "Gamma_e": Gamma_e, "gamma_e": gamma_e}


def ecart(x, reference):
    return abs(x) if reference == 0.0 else abs(x / reference - 1.0)


# --------------------------------------------------------------------------
# Table des paramètres et conditions de domaine (§ 9.2 ; annotation, point 2)
# --------------------------------------------------------------------------


def test_table_egale_aux_defauts_du_script(stationnaire):
    """H3.3 : valeurs de la table égales aux défauts de `Parametres` du script ; unités et
    étiquettes de l'annotation du 14/11/2026 (rang 1b de J3-d1), point 2 ; sources de la décision
    M34 (#62 ; ν_H = 1,1 sur F.2/B.6g d'Eurostat, λ_H = 0,4 choix déclaré dans la fourchette de
    Parker et al.) : source du script, suivie des renvois propres à la table."""
    defauts = stationnaire.Parametres()
    assert TABLE.nu_H == defauts.nu_H and TABLE.lambda_H == TauxDeFlux(defauts.lambda_H)
    nu, lam = table_menages.NU_H, table_menages.LAMBDA_H
    assert (nu.unite, nu.etiquettes) == ("années", ("eq:menages-richesse-visee",))
    assert (lam.unite, lam.etiquettes) == ("par an, taux de flux",
                                          ("eq:menages-plan-consommation",))
    assert TABLE.nu_H == 1.1 and TABLE.lambda_H.valeur == 0.4
    assert nu.source == stationnaire.DECLARATIONS["nu_H"][1] + " ; M27"
    assert lam.source == stationnaire.DECLARATIONS["lambda_H"][1] + " ; M27 ; unité P65"
    assert "F.2" in nu.source and "B.6g" in nu.source and "décision M34" in nu.source
    assert "16684" in lam.source and "décision M34" in lam.source
    eta = table_menages.ETA_D
    assert TABLE.eta_D == defauts.eta_D == 2.5
    assert (eta.symbole, eta.unite, eta.etiquettes) == ("η_D", "sans dimension",
                                                        ("eq:menages-plan-consommation",))
    assert eta.source.startswith(stationnaire.DECLARATIONS["eta_D"][1])
    assert "1996-27" in eta.source and "tableau 8" in eta.source and "décision M54" in eta.source


@pytest.mark.parametrize("variation, motif", [
    ({"nu_H": 2.5}, "0 < ν_H λ_H < 1"),          # ν_H λ_H = 1 exactement
    ({"nu_H": 3.0}, "0 < ν_H λ_H < 1"),          # ν_H λ_H > 1
    ({"lambda_H": 12.5}, "λ ≤ n_a"),             # λ_H > n_a
    ({"lambda_H": 0.0}, "0 < λ"),
    ({"nu_H": 0.0}, "ν_H > 0"),
    ({"nu_H": -1.0}, "ν_H > 0"),
    ({"nu_H": math.nan}, "ν_H > 0"),
    ({"lambda_H": math.inf}, "float fini"),
    ({"eta_D": -0.1}, "η_D ≥ 0"),
    ({"eta_D": math.nan}, "η_D ≥ 0"),
])
def test_domaine_de_la_table_refuse(variation, motif):
    """§ 9.2 et `sec:menages-conditions` : ν_H λ_H = 1 (ou > 1), λ_H > n_a, λ_H ≤ 0, ν_H ≤ 0 ou
    non fini : refus explicite à la construction de la table, sans écrêtage."""
    with pytest.raises(DefautDeDeclaration, match=motif):
        varier(TABLE, **variation)


def test_bornes_de_la_table_admises():
    """λ_H = n_a admise avec ν_H λ_H < 1 (ν_H = 1/24 an) ; ν_H λ_H juste sous 1 admise."""
    varier(TABLE, lambda_H=float(N_A), nu_H=1.0 / 24.0)
    varier(TABLE, nu_H=math.nextafter(2.5, 0.0))
    assert varier(TABLE, eta_D=0.0).eta_D == 0.0  # absence de substitution (P707, ADR 0022, point 23)


def test_coefficient_de_richesse_refuse_au_chargement_de_l_ensemble():
    """`sec:menages-conditions` : coefficient de richesse λ_H/n_a + ν_H λ_H π^{∗,pas} − γ^e ≤ 0
    refusé à la construction de l'ensemble ; 0,369 par an à la calibration (n_a fois le
    coefficient) ; frontière en π* entre 93,18 % (admis) et 93,19 % (refusé) à λ_H = 0,4,
    ν_H = 1,1 an (frontière mesurée à 93,1884 %), et entre 25,64 % et 25,65 % à λ_H = 0,2
    (frontière mesurée à 25,6496 %). Avant M34 (#62), à ν_H = 1 : 0,368, 85,1175 % et 24,9425 %."""
    assert round(N_A * coefficient_de_richesse(PARAMETRES_DE_REFERENCE), 3) == 0.369
    p = PARAMETRES_DE_REFERENCE

    def avec(pi=None, lambda_H=None, g_pr=None):
        champs = {}
        if pi is not None:
            champs["banque_centrale"] = varier(p.banque_centrale, pi_etoile=pi)
        if lambda_H is not None:
            champs["menages"] = varier(p.menages, lambda_H=lambda_H)
        if g_pr is not None:
            champs["production"] = varier(p.production, g_pr=g_pr)
        return dataclasses.replace(p, **champs)
    assert coefficient_de_richesse(avec(pi=0.9318)) > 0.0
    with pytest.raises(DefautDeDeclaration, match="coefficient de richesse"):
        avec(pi=0.9319)
    # λ_H = 0,2 : frontière à 25,65 % ; une croissance réelle forte rend le coefficient négatif.
    assert coefficient_de_richesse(avec(pi=0.2564, lambda_H=0.2)) > 0.0
    with pytest.raises(DefautDeDeclaration, match="coefficient de richesse"):
        avec(pi=0.2565, lambda_H=0.2)
    with pytest.raises(DefautDeDeclaration, match="coefficient de richesse"):
        avec(g_pr=0.5)


# #171, n°3 (P283) : intervalle de π* déclaré avant l'essai, en fraction par an ; précision de la
# bissection, en fraction par an ; pas de la grille qui vérifie l'absence de refus, 1 point.
INTERVALLE_DE_PI_ETOILE = (0.0, 10.0)
PRECISION_DE_LA_FRONTIERE = 1e-6
PAS_DE_LA_GRILLE = 0.01


def _refus_du_coefficient(pi, lambda_H):
    """Vrai si l'ensemble des paramètres à π* = `pi` et λ_H = `lambda_H` (autres valeurs de la
    table de référence) est refusé par le seul coefficient de richesse ; faux s'il est admis.
    Toute autre exception n'est pas un refus du coefficient : elle remonte (#171, n°3)."""
    p = PARAMETRES_DE_REFERENCE
    try:
        dataclasses.replace(p, banque_centrale=varier(p.banque_centrale, pi_etoile=pi),
                            menages=varier(p.menages, lambda_H=lambda_H))
    except DefautDeDeclaration as refus:
        if "coefficient de richesse" not in str(refus):
            raise
        return True
    return False


def _frontiere_du_coefficient(lambda_H):
    """Frontière en π* du refus du coefficient de richesse sur `INTERVALLE_DE_PI_ETOILE`, par
    bissection à `PRECISION_DE_LA_FRONTIERE` : (dernier π* admis, premier refusé), ou None si
    aucune borne n'est refusée. Exige π* = 0 admis ; une borne haute admise est complétée par la
    grille au pas `PAS_DE_LA_GRILLE` (aucun refus intérieur). La bissection suppose un seul
    passage d'admis à refusé : le coefficient λ_H/n_a + ν_H λ_H (f − 1) − (a f − 1), avec
    f = (1 + π*)^{1/n_a} et a = f(g_pr) f(g_N) (`coefficient_de_richesse`), est affine en f, de
    pente ν_H λ_H − a (et non ν_H λ_H − 1), et f est strictement croissant en π* : il change
    donc de signe au plus une fois sur l'intervalle (#192, point 5). À T1 (ν_H = 1,1 an), la
    pente est négative pour λ_H < a/ν_H ≈ 0,91 (passage d'admis à refusé), positive au-delà
    (aucun refus si π* = 0 est admis)."""
    bas, haut = INTERVALLE_DE_PI_ETOILE
    assert not _refus_du_coefficient(bas, lambda_H)
    if not _refus_du_coefficient(haut, lambda_H):
        n = round((haut - bas) / PAS_DE_LA_GRILLE)
        assert not any(_refus_du_coefficient(bas + k * PAS_DE_LA_GRILLE, lambda_H)
                       for k in range(n + 1))
        return None
    while haut - bas > PRECISION_DE_LA_FRONTIERE:
        milieu = 0.5 * (bas + haut)
        if _refus_du_coefficient(milieu, lambda_H):
            haut = milieu
        else:
            bas = milieu
    return bas, haut


@pytest.mark.parametrize("lambda_H, admis, refuse", [(0.2, 0.2564, 0.2565),
                                                     (0.4, 0.9318, 0.9319)])
def test_frontiere_du_coefficient_de_richesse_par_bissection(lambda_H, admis, refuse):
    """#171, n°3 : à ν_H = 1,1 an (table T1), la bissection sur le seul refus du coefficient de
    richesse, sur [0 ; 1 000 %] par an (intervalle déclaré avant l'essai, P283), encadre la
    frontière entre les π* publiés admis et refusé (`sec:menages-conditions` : 25,6496 % à
    λ_H = 0,2 et 93,1884 % à λ_H = 0,4). Mesuré (27/11/2026, `dcc883c`) : 0,256496 et
    0,931884 en fraction par an, à 1e−6 près."""
    frontiere = _frontiere_du_coefficient(lambda_H)
    assert frontiere is not None
    assert admis <= frontiere[0] < frontiere[1] <= refuse


def test_aucune_frontiere_du_coefficient_sous_mille_pour_cent_a_lambda_H_0_8():
    """#171, n°3 (P283) : à λ_H = 0,8 et ν_H = 1,1 an (ν_H λ_H = 0,88), aucun π* de
    [0 ; 1 000 %] par an n'est refusé par le coefficient de richesse (bornes et grille au pas
    de 1 point, `_frontiere_du_coefficient`) : « aucune frontière sous 1 000 % ». La frontière
    publiée à ν_H = 1 an (2 760 %) est hors de cet intervalle, et n'y est pas recherchée."""
    assert PARAMETRES_DE_REFERENCE.menages.nu_H == 1.1  # table T1 (M34), lue par la docstring
    assert _frontiere_du_coefficient(0.8) is None


# --------------------------------------------------------------------------
# État stationnaire, appel direct (réserve 1 ; P77)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("n_a", POINTS_N_A)
@pytest.mark.parametrize("pi", POINTS_PI)
def test_etat_stationnaire_par_appel_direct(stationnaire, pi, n_a):
    """Fiche 5, § 9.6, « État stationnaire » (classe (a) pour H2 à H5) : sur l'ouverture du
    script (π̄ = π*, ν_G = 1,15), YD^e = YD, V* = V_H, C^règle = C^plan = C et
    V_H/(n_a YD^HS) = ν_H, à 1e−10 relatif ; valeurs de contrôle de V/(n_a YD) lues sur le
    script à ν_H = 1,1 (M34, #62 ; égales au § 5.5 de `docs/blocs/calibration.md` à la sixième
    décimale ; la fiche 5 les publie à ν_H = 1)."""
    par = dataclasses.replace(stationnaire.Parametres(), pi_cible=pi, n_a=n_a, nu_G=1.15)
    stationnaire.controler_domaine(par)
    e = stationnaire.etat_stationnaire(par)
    o = stationnaire.ouverture(e, par)
    r = plan(o["D_H"], o["B_H"], o["YD_m1"], pi, n_a, par.nu_H, par.lambda_H)
    assert ecart(r["YD_e"], e["YD"]) <= SEUIL_ETAT_STATIONNAIRE
    assert ecart(r["V_etoile_H"], e["V_H"]) <= SEUIL_ETAT_STATIONNAIRE
    assert ecart(r["C_regle"], e["C"]) <= SEUIL_ETAT_STATIONNAIRE
    assert r["C_plan"] == r["C_regle"]  # bornes inactives : plafond et plancher sans effet
    hs = r["V_H"] / (n_a * (r["YD_e"] - r["pis"] * r["V_H"]))
    assert ecart(hs, par.nu_H) <= SEUIL_ETAT_STATIONNAIRE
    controle = {(0.02, 4): 1.076493, (0.02, 12): 1.076531, (0.02, 52): 1.076545,
                (0.10, 4): 0.994485, (0.10, 12): 0.995242, (0.10, 52): 0.995532,
                (0.0, 4): 1.1, (0.0, 12): 1.1, (0.0, 52): 1.1}[(pi, n_a)]
    assert round(r["V_H"] / (n_a * r["YD_e"]), 6) == controle


# --------------------------------------------------------------------------
# Cas à la main sur le grand livre : 90 % servi, impôts doublés (§ 3.N-6, § 3.N-7)
# --------------------------------------------------------------------------

OUVERTURE_DU_CAS = {"D_H": 1200.0, "D_F": 400.0, "L": 500.0, "B_H": 0.0, "B_Bk": 300.0,
                    "B_CB": 100.0, "Res": 50.0, "L_CB": 20.0, "M_G": 150.0, "K": 900.0,
                    "IN": 100.0}


@dataclasses.dataclass(frozen=True)
class _Cadre:
    tolerance_identite_pas: float = EPSILON


def _etat_du_cas():
    v = {cat.VALEUR_NETTE_FLUX[s]: idt.valeur_nette_stock(OUVERTURE_DU_CAS, s)
         for s in cat.SECTEURS}
    variables = {"v_e": 1.0, "IN_vol": 1.4, "pr": 1.0, "K_vol": 24.0, "W": 0.8, "U": 0.05,
                 "N": 0.95, "N_pa": 1.0, "mu_tilde": 0.2, "YD_m1": 80.0, "ti": 0.14,
                 "y_m1": 1.0, "T_F_m1": 0.0, "varrho_bar_D": 0.0002, "varrho_bar_L": 0.0296, "i_L": 0.05,
                 "i_D": 0.03, "pi_e": 0.02, "r_hat_etoile": 0.01, "pi_etoile": 0.02,
                 "Y_HS_m1": 80.0}
    return schema.EtatPays(identifiant="A", graine=1, t=0,
                           registre_prix=tuple(1.02 ** (-u / 12) for u in range(1, 14)),
                           **OUVERTURE_DU_CAS, **v, **variables)


def _derouler_le_cas(montants):
    """Un pas du grand livre où seules les lignes de `montants` (ligne → terme → u.m.) sont non
    nulles ; rend (grand livre clos en phase 9, D_H après chaque phase)."""
    gl = ouvrir_pas(_etat_du_cas(), _Cadre())
    d_h = {}
    for phase in cat.PHASES:
        for ligne in cat.LIGNES_DE_LA_PHASE[phase]:
            if ligne.proposant is not None:
                termes = {t.nom: montants.get(ligne.identifiant, {}).get(t.nom, 0.0)
                          for t in ligne.termes}
                gl.proposer(FluxPropose(ligne.identifiant, termes, ligne.proposant))
        gl.clore_phase(phase)
        d_h[phase] = gl.position("D_H")
    return gl, d_h


def _revenu_par_h7(gl):
    return bloc.revenu_disponible(tuple(gl.montant_execute(ligne, "menages")
                                        for ligne in bloc.LIGNES_DU_REVENU))


def test_identite_du_cas_a_90_pour_cent():
    """Fiche 5, § 9.6, « Identité, cas à 90 % » (§ 3.N-7) : D_H = 1 200, budget de 96 servi à
    90 % (H6, p × v), WB = 80, intérêts de 0,03 × 1 200/12 = 3 : C = 86,4, YD = 83 par H7 sur
    la colonne des ménages, D_H de clôture = 1 196,6 par le stock et par les flux ; le budget
    non dépensé, 9,6, reste en D_H ; à 1e−12 × S^H."""
    p, budget = 1.2, 96.0
    C = bloc.consommation(p, 0.9 * budget / p)
    interets = par_pas(TauxDeFlux(0.03)) * 1200.0
    gl, d_h = _derouler_le_cas({"5": {"WB": 80.0}, "1": {"C": C}, "10": {"iD_DH": interets}})
    s = gl.echelle("menages")
    yd = _revenu_par_h7(gl)
    assert abs(C - 86.4) <= SEUIL_IDENTITE * s
    assert abs(yd - 83.0) <= SEUIL_IDENTITE * s
    assert abs(d_h["9"] - 1196.6) <= SEUIL_IDENTITE * s
    assert abs(d_h["9"] - (1200.0 + yd - C)) <= SEUIL_IDENTITE * s
    assert abs((budget - C) - 9.6) <= SEUIL_IDENTITE * s


def test_impots_doubles_sur_le_grand_livre_et_budget_du_tour_suivant():
    """Fiche 5, § 9.6, « Bornes » (c) (§ 3.N-6) : impôts des ménages doublés pendant un tour (16
    → 32), D_H = 1 200, WB = 80, budget de 96, intérêts de 3 : D_H vaut 1 280, 1 184 puis 1 155
    après les phases 4, 5 et 6 (à 1e−12 × S^H) ; le budget du tour suivant baisse de
    ΔT_H (α_Y Γ^e + λ_H/n_a − γ^e + ν_H λ_H π^{∗,pas}) = 9,48 pour ΔT_H = 16 à ν_H = 1,1 (10,12
    à ν_H = 1, avant M34), à 1e−12 relatif (appel direct de H2 à H5, YD_{t−1} et D_H d'ouverture
    abaissés de ΔT_H)."""
    interets = par_pas(TauxDeFlux(0.03)) * 1200.0
    gl, d_h = _derouler_le_cas({"5": {"WB": 80.0}, "1": {"C": 96.0},
                                "10": {"iD_DH": interets}, "7": {"T_H": 32.0}})
    s = gl.echelle("menages")
    for phase, attendu in (("4", 1280.0), ("5", 1184.0), ("6", 1155.0)):
        assert abs(d_h[phase] - attendu) <= SEUIL_IDENTITE * s, phase
    yd = _revenu_par_h7(gl)
    sans_choc = plan(1171.0, 0.0, yd + 16.0, 0.02)
    avec_choc = plan(1155.0, 0.0, yd, 0.02)
    gamma_e, pis = sans_choc["gamma_e"], sans_choc["pis"]
    nu, lam = TABLE.nu_H, TABLE.lambda_H.valeur
    attendu = 16.0 * ((1 - nu * lam) * sans_choc["Gamma_e"] + lam / N_A - gamma_e
                      + nu * lam * pis)
    baisse = sans_choc["C_plan"] - avec_choc["C_plan"]
    assert ecart(baisse, attendu) <= SEUIL_IMPOTS_DOUBLES
    assert round(baisse, 2) == 9.48


# --------------------------------------------------------------------------
# Lecture de l'inflation, changement de cible, bornes (a) et (b), lecture nette
# --------------------------------------------------------------------------


class _VueDEssai:
    """Vue d'essai de la phase 2 : ouverture, paramètres, grandeurs du moteur ; écritures
    relevées. Aucun accès au registre (attribut absent : une lecture lèverait)."""

    def __init__(self, etat, grandeurs, parametres=PARAMETRES_DE_REFERENCE):
        self.ouverture = etat
        self.parametres = parametres
        self._grandeurs = grandeurs
        self.pas, self.etat = {}, {}

    def lire(self, nom):
        return self._grandeurs[nom]

    def ecrire_pas(self, nom, valeur):
        assert nom not in self.pas
        self.pas[nom] = valeur

    def ecrire_etat(self, nom, valeur):
        assert nom not in self.etat
        self.etat[nom] = valeur


def _grandeurs(pi):
    gamma, gamma_e, pis = gamma_e_et_cible(pi, N_A)
    return {"Gamma_e": gamma, "gamma_e": gamma_e, "pi_etoile_pas": pis}


def test_plan_insensible_au_registre_de_l_indice():
    """Fiche 5, § 9.6, « Lecture de l'inflation » (#58 ; C16 révisée) : appel direct de la
    phase 2, deux ouvertures qui ne diffèrent que par le registre de l'indice (stationnaire à
    2 %, puis à 10 % et décalé) : les quatre écritures identiques au bit (écart nul)."""
    etat = _etat_du_cas()
    autre = dataclasses.replace(etat, registre_prix=tuple(3.0 * 1.10 ** (-u / 12)
                                                          for u in range(1, 14)))
    assert autre.registre_prix != etat.registre_prix
    vues = [_VueDEssai(e, _grandeurs(0.02)) for e in (etat, autre)]
    for vue in vues:
        bloc.Menages().phase_2(vue)
    assert set(vues[0].pas) == {"YD_e", "V_etoile_H", "varrho_D", "C_regle", "C_plan"}
    assert {k: v.hex() for k, v in vues[0].pas.items()} == {
        k: v.hex() for k, v in vues[1].pas.items()}


def test_changement_de_cible_releve_le_budget(stationnaire):
    """Fiche 5, § 9.6, « Effet d'un changement de cible » (réserve 9) : appel direct, états
    d'ouverture fixés à l'état résolu à 2 %, π* passant de 2 % à 1 %, **à taux réel des dépôts tenu à sa
    norme** (termes de tendance et de richesse visée seuls ; effet net au test suivant) : le plan monte, d'une
    ampleur dans [0,3 % ; 0,8 %] (+0,5750 % à ν_H = 1,1 ; +0,5543 % à ν_H = 1, mesure de la
    fiche 5, avant M34)."""
    par = dataclasses.replace(stationnaire.Parametres(), pi_cible=0.02, nu_G=1.15)
    o = stationnaire.ouverture(stationnaire.etat_stationnaire(par), par)
    a_2 = plan(o["D_H"], o["B_H"], o["YD_m1"], 0.02)["C_plan"]
    a_1 = plan(o["D_H"], o["B_H"], o["YD_m1"], 0.01)["C_plan"]
    hausse = a_1 / a_2 - 1.0
    assert 0.003 <= hausse <= 0.008
    assert round(100 * hausse, 4) == 0.5750


def test_cible_abaissee_reduit_le_budget_par_le_taux_reel(stationnaire):
    """#340 (M54), critère au libellé corrigé par P713 (texte prospectif, écrit après la mesure ; l'ancien, qui veut une
    hausse, reste publié « non tenu ») : mêmes états d'ouverture, π* de 2 à 1 %, effet net de H2 à H5. À i_D d'ouverture
    donné, ϱ_D monte d'environ un point (1,02/1,01 − 1 = 0,99 %) ; l'épargne l'emporte sur les
    termes de tendance et de richesse visée, et le budget baisse. La hausse symétrique le relève. À
    η_D = 0, témoin (ii), le signe s'inverse, dans la fourchette de l'ancien libellé [0,3 % ; 0,8 %]. Identité (iii) :
    l'écart entre les deux, rapporté au budget à 2 %, vaut −(λ_H/n_a)(1 − e^{−η_D x}) Ṽ_H/C^plan, à 1e−12 relatif, x
    lu à la cible de 1 %, Ṽ_H = D_H + B_H d'ouverture. Mutations : signe de l'exposant ; ϱ_D lu sur une autre
    inflation ; facteur porté sur V*_H."""
    par = dataclasses.replace(stationnaire.Parametres(), pi_cible=0.02, nu_G=1.15)
    o = stationnaire.ouverture(stationnaire.etat_stationnaire(par), par)
    norme = bloc.taux_reel_des_depots(o["i_D"], 0.02)
    assert norme == o["rho_bar_D"]

    def variation(pi, eta_D):
        x = bloc.taux_reel_des_depots(o["i_D"], pi) - norme
        assert math.copysign(1.0, x) == math.copysign(1.0, 0.02 - pi) and 0.009 < abs(x) < 0.011
        base = plan(o["D_H"], o["B_H"], o["YD_m1"], 0.02, eta_D=eta_D)["C_plan"]
        return plan(o["D_H"], o["B_H"], o["YD_m1"], pi, x=x, eta_D=eta_D)["C_plan"] / base - 1.0
    assert variation(0.01, 2.5) < 0.0 < variation(0.03, 2.5)
    assert variation(0.01, 0.0) > 0.0 > variation(0.03, 0.0)
    net, temoin = variation(0.01, TABLE.eta_D), variation(0.01, 0.0)
    assert 0.003 <= temoin <= 0.008
    x = (1.0 + o["i_D"]) / 1.01 - (1.0 + o["i_D"]) / 1.02
    budget_a_2 = plan(o["D_H"], o["B_H"], o["YD_m1"], 0.02)["C_plan"]
    attendu = -TABLE.lambda_H.valeur / N_A * (1.0 - math.exp(-TABLE.eta_D * x)) * (o["D_H"] + o["B_H"]) / budget_a_2
    assert attendu < -0.01  # le canal du taux réel agit
    assert net - temoin == pytest.approx(attendu, rel=1e-12)


@pytest.mark.parametrize("x", [-0.05, -0.01, 0.01, 0.05])
def test_h4_pondere_la_seule_richesse_detenue(x):
    """#340 : l'écart de taux réel x déplace C^règle de (λ_H/n_a)(e^{−η_D x} − 1) Ṽ_H, forme recalculée
    ici ; signe opposé à x ; ni YD^e ni V*_H ne changent. Mutations : facteur porté sur V*_H, sur
    γ^e Ṽ_H ou sur λ_H entier."""
    a, b = plan(1200.0, 0.0, 80.0, 0.02), plan(1200.0, 0.0, 80.0, 0.02, x=x)
    attendu = par_pas(TABLE.lambda_H) * math.expm1(-2.5 * x) * 1200.0
    assert b["C_regle"] - a["C_regle"] == pytest.approx(attendu, rel=1e-12)
    assert math.copysign(1.0, attendu) == -math.copysign(1.0, x)
    assert (b["YD_e"], b["V_etoile_H"]) == (a["YD_e"], a["V_etoile_H"])


def test_norme_ou_eta_nul_rendent_h4_d_avant_au_bit():
    """P707, à l'échelle de la fonction : à ϱ_D = ϱ̄_D, ou à η_D = 0 quel que soit ϱ_D, H4 rend au bit la
    forme antérieure (`_ancien_plan_de_la_regle`), 2 000 tirages, graine déclarée."""
    rng = np.random.default_rng(20261230)
    for YD_e, gamma_e, D_H, lam, V_etoile, rho in zip(
            rng.uniform(1.0, 200.0, 2000), rng.uniform(-0.01, 0.02, 2000), rng.uniform(0.0, 3000.0, 2000),
            rng.uniform(0.001, 1.0, 2000), rng.uniform(0.0, 3000.0, 2000), rng.uniform(-0.5, 0.5, 2000)):
        avant = _ancien_plan_de_la_regle(YD_e, gamma_e, D_H, lam, V_etoile).hex()
        assert bloc.plan_de_la_regle(YD_e, gamma_e, D_H, 0.0, lam, V_etoile, 2.5, rho, rho).hex() == avant
        assert bloc.plan_de_la_regle(YD_e, gamma_e, D_H, 0.0, lam, V_etoile, 0.0, rho, 0.01).hex() == avant


def test_phase_2_lit_le_taux_et_la_norme_de_l_ouverture():
    """#340 : la phase 2 compose ϱ_D sur i_D et π*_t d'ouverture, passe ϱ̄_D de l'état à H4 et la recopie
    au bit, quelle que soit la cible (P128) ; η_D est lu sur la table. Mutations : norme recalculée ;
    ϱ_D lu sur π^e ; recopie de ϱ_D."""
    etat = dataclasses.replace(_etat_du_cas(), i_D=0.047, varrho_bar_D=0.0123, pi_e=0.09)
    sans = dataclasses.replace(PARAMETRES_DE_REFERENCE, menages=varier(TABLE, eta_D=0.0))
    vues = [_VueDEssai(etat, _grandeurs(0.02), p) for p in (PARAMETRES_DE_REFERENCE, sans)]
    for vue in vues:
        bloc.Menages().phase_2(vue)
        assert vue.pas["varrho_D"] == 1.047 / 1.02 - 1.0
        assert vue.etat == {"varrho_bar_D": 0.0123}
    ecart_de_plan = vues[0].pas["C_regle"] - vues[1].pas["C_regle"]
    x = 1.047 / 1.02 - 1.0 - 0.0123
    assert ecart_de_plan == pytest.approx(par_pas(TABLE.lambda_H) * math.expm1(-2.5 * x) * 1200.0, rel=1e-12)


def test_bornes_plafond_et_plancher_par_appel_direct(stationnaire):
    """Fiche 5, § 9.6, « Bornes » (a) et (b), exacts : (a) plafond inactif à l'état résolu,
    marge de 13,49 mois de consommation à 2 % à ν_H = 1,1 (12,24 à ν_H = 1, avant M34) ; D_H = 0,5 C^règle donne C^plan = D_H ;
    (b) YD_{t−1} = −YD̄ donne C^plan = 0."""
    par = dataclasses.replace(stationnaire.Parametres(), pi_cible=0.02, nu_G=1.15)
    o = stationnaire.ouverture(stationnaire.etat_stationnaire(par), par)
    r = plan(o["D_H"], o["B_H"], o["YD_m1"], 0.02)
    assert r["C_plan"] == r["C_regle"] < o["D_H"]
    assert round(o["D_H"] / r["C_plan"], 2) == 13.49  # mois de consommation (n_a = 12)
    demi = 0.5 * r["C_regle"]
    assert bloc.budget_de_consommation(demi, r["C_regle"]) == demi
    plancher = plan(o["D_H"], o["B_H"], -o["YD_m1"], 0.02)
    assert plancher["C_regle"] < 0.0 and plancher["C_plan"] == 0.0


# Échelle déclarée du bilan des ménages pour le cas « −0,5 ε × S » (S^H du cas à la main).
_S_H = 1200.0


@pytest.mark.parametrize("D_H", [-math.ulp(0.0), -math.ulp(1.0), -0.5 * EPSILON * _S_H, 0.0,
                                 -0.0], ids=repr)
def test_lecture_nette_de_d_h_dans_h3_h4_h5(D_H):
    """ADR 0013, annotation du 14/11/2026 (rang 1b de J3-d1), point 4 ; A8.2 : un dépôt
    d'ouverture négatif (poussière admise par la lecture nette, testée à −1 ulp et à
    −0,5 ε × S) est lu en max(0 ; ·) par la phase 2 : V_H = B_H dans H3 et H4, plafond nul dans
    H5, C^plan = +0,0 exactement (dans le domaine du plan, P120), sans `PlanHorsDomaine`.
    Comparé au bit à la forme recalculée par le test."""
    etat = dataclasses.replace(_etat_du_cas(), D_H=D_H)
    vue = _VueDEssai(etat, _grandeurs(0.02))
    bloc.Menages().phase_2(vue)
    attendu = plan(0.0, 0.0, 80.0, 0.02)
    assert attendu["V_H"] == 0.0
    for nom in ("YD_e", "V_etoile_H", "C_regle"):
        assert vue.pas[nom] == attendu[nom], nom
    assert vue.pas["C_plan"] == 0.0 and math.copysign(1.0, vue.pas["C_plan"]) == 1.0


# Ancienne composition (`05541fc`, avant #142) : la phase 2 lisait D_H en max(0 ; ·) et passait
# D̃_H et Ṽ_H aux fonctions balisées ; corps recopiés tels quels, référence du test ci-dessous.
def _ancienne_richesse_visee(nu_H, n_a, YD_e, pi_etoile_pas, V_H_net):
    return nu_H * n_a * (YD_e - pi_etoile_pas * V_H_net)


def _ancien_plan_de_la_regle(YD_e, gamma_e, V_H_net, lambda_H_pas, V_etoile_H):
    return YD_e - gamma_e * V_H_net - lambda_H_pas * (V_etoile_H - V_H_net)


def _ancien_budget_de_consommation(D_H_net, C_regle):
    return min(D_H_net, max(0.0, C_regle))


def _ancienne_phase_2(nu_H, n_a, YD_e, pis, gamma_e, lambda_H_pas, D_H, B_H):
    D_H_net = max(0.0, D_H)
    V_H_net = D_H_net + B_H
    V_etoile_H = _ancienne_richesse_visee(nu_H, n_a, YD_e, pis, V_H_net)
    C_regle = _ancien_plan_de_la_regle(YD_e, gamma_e, V_H_net, lambda_H_pas, V_etoile_H)
    return V_etoile_H, C_regle, _ancien_budget_de_consommation(D_H_net, C_regle)


# Dépôts d'ouverture négatifs du critère de #142 (poussière et au-delà) et nuls signés.
D_H_NEGATIFS = (-0.0, 0.0, -math.ulp(0.0), -math.ulp(1.0), -0.5 * EPSILON * _S_H, -1.0, -1e9)


def test_localite_lecture_nette_egale_au_bit_a_l_ancienne_composition():
    """Critère de #142, écrit avant l'essai : H3, H4 et H5 appelées directement avec D_H brut
    (D_H < 0 : poussière et au-delà ; ±0) rendent, au bit (`float.hex`, signe du zéro compris),
    V*_H, C^règle et C^plan de l'ancienne composition « phase → max(0 ; ·) → fonction »
    (`05541fc`) ; lot de 2 000 tirages (graine déclarée) sur YD_e, π^{∗,pas}, γ^e, λ_H/n_a, ν_H,
    B_H ≥ 0 et D_H ∈ D_H_NEGATIFS ∪ [−10^6 ; 10^6]."""
    rng = np.random.default_rng(20261116)
    cas = [(d, b) for d in D_H_NEGATIFS for b in (0.0, 250.0)]
    cas += [(float(d), float(b)) for d, b in zip(rng.uniform(-1e6, 1e6, 2000),
                                                  rng.uniform(0.0, 1e3, 2000))]
    for k, (D_H, B_H) in enumerate(cas):
        YD_e = 80.0 * (1.0 + 0.5 * math.sin(k))
        pis, gamma_e = 0.00165 * (k % 7), 0.0033 * (k % 5)
        lambda_H_pas, nu_H = 0.1 / (1 + k % 3), 0.5 + (k % 11) / 4
        ancien = _ancienne_phase_2(nu_H, N_A, YD_e, pis, gamma_e, lambda_H_pas, D_H, B_H)
        V_etoile_H = bloc.richesse_visee(nu_H, N_A, YD_e, pis, D_H, B_H)
        C_regle = bloc.plan_de_la_regle(YD_e, gamma_e, D_H, B_H, lambda_H_pas, V_etoile_H,
                                        TABLE.eta_D, 0.01, 0.01)
        nouveau = (V_etoile_H, C_regle, bloc.budget_de_consommation(D_H, C_regle))
        assert [x.hex() for x in nouveau] == [x.hex() for x in ancien], (D_H, B_H)


# --------------------------------------------------------------------------
# Phases, empreinte, déclaration (inspection)
# --------------------------------------------------------------------------


def test_declaration_conforme_a_tab_menages_phases():
    """`tab:menages-phases` et fiche 5, § 9.6, « Phases » : sièges en phases 2, 5 et 9
    seulement ; en phase 2, l'ouverture (D_H, B_H, YD_{t−1}, et, pour l'épargne sensible au taux (#340),
    i_D, π*_t et ϱ̄_D, recopiée) et les grandeurs du moteur
    (Γ^e, γ^e, π^{∗,pas}) seulement, ni WB, N*, y*, G^plan, I^plan, ni le registre ; en phase 5,
    p et C^vol (écrits par les blocs prix et production, groupes antérieurs), ligne 1 ; en
    phase 9, les montants exécutés des lignes 5, 6, 7, 10, 11a, 14 et 15 (phases ≤ 6), état
    YD_{t−1} ; aucune ligne hors de la ligne 1, aucune couverture."""
    sieges = {s.etape: s for s in bloc.Menages.declaration.sieges}
    assert set(sieges) == {"2", "5", "9"}
    deux = sieges["2"]
    assert set(deux.lit) == {Lecture(OUVERTURE, "D_H"), Lecture(OUVERTURE, "B_H"),
                             Lecture(OUVERTURE, "YD_m1"), Lecture(OUVERTURE, "varrho_bar_D"),
                             Lecture(OUVERTURE, "i_D"), Lecture(OUVERTURE, "pi_etoile"),
                             Lecture("0", "Gamma_e"),
                             Lecture("0", "gamma_e"), Lecture("0", "pi_etoile_pas")}
    assert deux.ecrit == ("YD_e", "V_etoile_H", "varrho_D", "C_regle", "C_plan")
    assert (deux.propose, deux.couvre, deux.etat) == ((), (), ("varrho_bar_D",))
    cinq = sieges["5"]
    assert set(cinq.lit) == {Lecture("5", "p"), Lecture("5", "C_vol")}
    assert (cinq.ecrit, cinq.propose, cinq.couvre, cinq.etat) == ((), ("1",), (), ())
    neuf = sieges["9"]
    assert set(neuf.lit) == {Lecture(GRAND_LIVRE, ligne) for ligne in bloc.LIGNES_DU_REVENU}
    assert bloc.LIGNES_DU_REVENU == ("5", "6", "7", "10", "11a", "14", "15")
    assert all(cat.LIGNE[ligne].phase in ("4", "6") for ligne in bloc.LIGNES_DU_REVENU)
    assert (neuf.ecrit, neuf.propose, neuf.couvre, neuf.etat) == ((), (), (), ("YD_m1",))
    # Chaque ligne de H7 touche la colonne des ménages ; aucune autre ligne courante du
    # socle ne la touche, hors de la ligne 1 (dépense), des titres (19a, 19b, nuls au socle,
    # M27 (c)) et de la contrepartie 17 (variation des dépôts).
    touchent = {ligne.identifiant for ligne in cat.LIGNES
                if any("menages" in (t.colonne_plus, t.colonne_moins) for t in ligne.termes)}
    assert touchent - set(bloc.LIGNES_DU_REVENU) == {"1", "17", "19a-ménages", "19b-ménages"}


def test_empreinte_deux_variables_d_etat_aucun_tirage():
    """Fiche 5, § 9.6, « Empreinte » : deux variables d'état du radical `menages`, YD_{t−1} et la norme
    recopiée ϱ̄_D (#340) ;
    aucun registre lu (déclaration) ; aucun tirage (ni `numpy`, ni `random`, ni graine dans le
    module)."""
    assert [v.nom for v in schema.VARIABLES_DES_BLOCS if v.proprietaire == "menages"] == [
        "YD_m1", "varrho_bar_D"]
    lues = {lu.source for s in bloc.Menages.declaration.sieges for lu in s.lit}
    assert "registre" not in lues
    arbre = ast.parse(inspect.getsource(bloc))
    importes = {a.name for n in ast.walk(arbre) if isinstance(n, ast.Import) for a in n.names} | {
        n.module for n in ast.walk(arbre) if isinstance(n, ast.ImportFrom)}
    assert not importes & {"random", "numpy", "numpy.random"}
    assert "graine" not in inspect.getsource(bloc)


def test_aucun_attribut_d_instance():
    """Bloc sans état caché : `__slots__` vide, aucun `__dict__`."""
    b = bloc.Menages()
    assert not hasattr(b, "__dict__") and bloc.Menages.__slots__ == ()
    assert isinstance(bloc.Menages.declaration.sieges, tuple)

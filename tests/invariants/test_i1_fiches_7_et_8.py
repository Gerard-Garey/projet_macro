"""Lignes (e) de `monnaie` du critère I1, fiches 7 et 8 (#114, rang 5 de la ligne 14).

**Banc commun des lignes (e)** (critères écrits avant l'essai par `monnaie`, historique, partie J,
complément du rang 1 de la ligne 14, `17c26c2` ; décisions P328 à P332, feuille de route § 4) :
socle complet `socle.blocs_du_socle_complet()`, tables `socle.parametres_du_sentier(
socle.sentier(0.02))` (T1, ζ = 8, ν_G = 1,15, n_a = 12), état `socle.etat_initial`, contrôle
apparié sans choc, chocs par composition dans `tests/` (F1). Aucun arrêt du noyau ni refus du
moteur ; sinon « non mesurable » et rapport. Chaque composition qui copie le corps de `phase_1`
est soumise au contrôle K2 de fidélité au bit.

Une section par fiche, contiguës : fiche 7 (E-7a, E-7b), puis fiche 8 (E-8a, E-8b) ; la section
de la fiche 7 s'exécute seule. Les outils du banc du socle complet (`derouler`, `Releve`,
`_hausse_de_taux_d_un_point`, `_sous_phi_nul`, `_colonne_des_menages`, `_au_bit`) sont lus dans
`test_socle_complet.py`, chargé par son chemin sous un autre nom (`_socle_complet`, précédent
`_module_j3d1`) : ses tests ne sont collectés qu'une fois, depuis leur propre fichier.
Aucune mesure ici ne vaut résultat final hors des verdicts des lignes (e) (visa du mainteneur).
"""

import importlib.util
import math
import sys
from pathlib import Path

import pytest

from nations.blocs import banque_centrale as bloc_8
from nations.blocs.banque_centrale import BanqueCentrale
from nations.etat import schema
from nations.moteur import ordonnanceur as ordo
from nations.moteur.conversions import TauxDeFlux, par_pas
from nations.moteur.diagnostics import ArretMoteur
from nations.moteur.parametres.cadre import PAS_PAR_AN
from nations.moteur.phases import PHASES
from nations.noyau.diagnostics import ArretNoyau
from nations.noyau.grand_livre import ClotureDePhase
from nations.observation.observateur import FinDePas

N_A = PAS_PAR_AN.valeur
PI_DU_BANC = 0.02  # π* du banc commun (T1)
ETIQUETTE = ("socle complet : blocs 2 à 9 réels, aucun bloc d'essai ; ν_G = 1,15 ; table T1, "
             "π* = 2 %")


def _socle_complet():
    """Module `test_socle_complet.py`, chargé par son chemin sous le nom
    `socle_complet_pour_i1_fiches_7_et_8` (`tests/` n'est pas un paquet) ; ses tests ne sont pas
    collectés ici : seuls ses outils sont lus, par attribut."""
    nom = "socle_complet_pour_i1_fiches_7_et_8"
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            nom, Path(__file__).with_name("test_socle_complet.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules[nom] = module
        spec.loader.exec_module(module)
    return sys.modules[nom]


# ==========================================================================
# Fiche 7 : E-7a (C43, date et signe de la consommation), E-7b (parts de ΔYD)
# ==========================================================================

SEUIL_INCHANGE = 1e-12  # |ΔC^plan/C^plan_c| ≤ 1e−12 : « inchangé »
SEUIL_MODIFIE = 1e-9  # > 1e−9 : « modifié » ; entre les deux : « non concluant »
NB_PAS_PUBLIES_E7A = 4  # pas 0 à 3 publiés
SEUIL_YD = 1e-12  # ΣΔ_k contre ΔYD_m1 de l'état, relatif à YD_t du contrôle
SEUIL_DYD_NUL = 1e-9  # |ΔYD_t| ≤ 1e−9 YD_t : « ΔYD nul à 1e−9 »
PAS_DES_PARTS = (1, 2, 11)  # tours 2, 3 et 12


def _classer_e7a(x):
    """Classe de |ΔC^plan_t/C^plan_t,c| : « inchangé », « modifié » ou « non concluant »."""
    if abs(x) <= SEUIL_INCHANGE:
        return "inchangé"
    if abs(x) > SEUIL_MODIFIE:
        return "modifié"
    return "non concluant"


def test_classer_e7a_sur_des_valeurs_synthetiques():
    """Bornes de la classe de E-7a : 1e−12 inclus dans « inchangé », 1e−9 dans « non
    concluant », strictement au-delà « modifié »."""
    assert _classer_e7a(0.0) == _classer_e7a(-1e-12) == "inchangé"
    assert _classer_e7a(2e-12) == _classer_e7a(1e-9) == "non concluant"
    assert _classer_e7a(1.0000001e-9) == _classer_e7a(-1e-3) == "modifié"


def _choc_de_taux_e7(socle, phi):
    """Choc (A) de P275 sous φ (`_hausse_de_taux_d_un_point`, injection vérifiée par
    `_verifier_l_injection`) : (relevé du contrôle, relevé du choc, arrêt ou None)."""
    sc = _socle_complet()
    sentier = socle.sentier(PI_DU_BANC)
    tables = (socle.parametres_du_sentier(sentier) if phi == 1.0
              else sc._sous_phi_nul(socle, sentier))
    assert tables.finances_publiques.phi == phi
    c, s, delta, arret = sc._hausse_de_taux_d_un_point(socle, sentier, tables)
    if arret is None:
        sc._verifier_l_injection(c, s, socle.etat_initial(sentier), delta,
                                 tables.banque_centrale.a_pi)
    return c, s, arret


@pytest.fixture(scope="module")
def choc_de_taux_e7(socle):
    """φ → (contrôle, choc, arrêt) du choc (A) de P275, φ ∈ {1 ; 0}, 36 pas."""
    return {phi: _choc_de_taux_e7(socle, phi) for phi in (1.0, 0.0)}


# Attendu de E-7a : φ → (pas « inchangé », pas « modifié », signe jugé ou None).
ATTENDU_E7A = {0.0: ((0,), 1, +1.0), 1.0: ((0, 1), 2, None)}


@pytest.mark.parametrize("phi", [0.0, 1.0])
def test_e7a_date_et_signe_de_la_consommation(choc_de_taux_e7, phi, publier):
    """E-7a (fiche 7, C43, date et signe de la consommation ; critère écrit avant l'essai,
    historique, partie J, `17c26c2`) : choc (A) de P275 (r̂* + 0,01/(1 + π*) à l'ouverture du
    pas 0, retiré au pas 12, `_hausse_de_taux_d_un_point`), sous φ = 1 et φ = 0
    (`_sous_phi_nul`), contre le contrôle apparié. Grandeur ΔC^plan_t/C^plan_t,c, sans
    dimension, par pas (C^plan : variable du pas écrite en phase 2 par le bloc 5). « Inchangé »
    si ≤ 1e−12, « modifié » si > 1e−9, « non concluant » entre les deux.
    - φ = 0 : inchangé aux pas ≤ 0, modifié au pas 1 (tour n + 1), signe + ;
    - φ = 1 : inchangé aux pas ≤ 1, modifié au pas 2 ; signe publié sans verdict.
    Délai lu par H5 : frontière de `macro`. Arrêt du moteur : « non mesurable »."""
    c, s, arret = choc_de_taux_e7[phi]
    if arret is not None:
        publier(f"E-7a, φ = {phi:g} ({ETIQUETTE})", [arret])
        pytest.fail(arret)
    ecarts = [s.pas[t]["variables"]["C_plan"] / c.pas[t]["variables"]["C_plan"] - 1.0
              for t in range(NB_PAS_PUBLIES_E7A)]
    inchanges, modifie, signe = ATTENDU_E7A[phi]
    classes = [_classer_e7a(x) for x in ecarts]
    tenu = (all(classes[t] == "inchangé" for t in inchanges) and classes[modifie] == "modifié"
            and (signe is None or math.copysign(1.0, ecarts[modifie]) == signe))
    publier(f"E-7a (fiche 7, C43), φ = {phi:g} : ΔC^plan_t/C^plan_t,c, choc (A) de P275 "
            f"({ETIQUETTE})", [
                *(f"pas {t} (tour {t + 1}) : {x:+.6e} ({classes[t]})"
                  for t, x in enumerate(ecarts)),
                f"signe au pas {modifie} : {'+' if ecarts[modifie] > 0 else '−'}"
                + ("" if signe is not None else " (publié sans verdict)"),
                f"verdict : {'tenu' if tenu else 'non tenu'}"])
    assert tenu, (phi, ecarts, classes)


def _parts_de_dyd(c, s, t):
    """Δ_k,t (choc − contrôle, colonne des ménages, u.m. par pas), ΔYD_t = Σ_k Δ_k,t, ΔYD_m1 de
    l'état t + 1 (choc − contrôle) et YD_t du contrôle."""
    sc = _socle_complet()
    deltas = {k: sc._colonne_des_menages(s.pas[t], k) - sc._colonne_des_menages(c.pas[t], k)
              for k in sc.LIGNES_DU_REVENU}
    d_yd = math.fsum(deltas.values())
    d_yd_etat = s.pas[t]["etat"].YD_m1 - c.pas[t]["etat"].YD_m1
    return deltas, d_yd, d_yd_etat, c.pas[t]["etat"].YD_m1


@pytest.mark.parametrize("phi", [1.0, 0.0])
def test_e7b_parts_de_dyd_publiees(choc_de_taux_e7, phi, publier):
    """E-7b (fiche 7, (d2), (d3), parts de ΔYD ; critère écrit avant l'essai, historique,
    partie J, `17c26c2`) : même choc que E-7a, φ = 1 (référence), φ = 0 publié comme mesure.
    Pour k ∈ {5, 6, 7, 10, 11a, 14, 15}, Δ_k,t = montant exécuté dans la colonne des ménages
    (`_colonne_des_menages`, signé), choc moins contrôle, en u.m. par pas ; ΔYD_t = Σ_k Δ_k,t,
    contrôlé contre ΔYD_m1 de l'état (YD_t écrit en phase 9) à 1e−12 relatif à YD_t ;
    part_k,t = Δ_k,t/ΔYD_t aux pas 1, 2 et 11 (tours 2, 3, 12). Si |ΔYD_t| ≤ 1e−9 YD_t, Δ_k,t/YD_t
    est publié avec la mention « ΔYD nul à 1e−9 ». Verdict : la publication, aucun seuil ; seuls
    le contrôle à 1e−12 et l'absence d'arrêt sont assertés."""
    c, s, arret = choc_de_taux_e7[phi]
    if arret is not None:
        publier(f"E-7b, φ = {phi:g} ({ETIQUETTE})", [arret])
        pytest.fail(arret)
    lignes, residus = [], []
    for t in PAS_DES_PARTS:
        deltas, d_yd, d_yd_etat, yd = _parts_de_dyd(c, s, t)
        residus.append((t, abs(d_yd - d_yd_etat) / abs(yd)))
        if abs(d_yd) <= SEUIL_DYD_NUL * abs(yd):
            corps = " ; ".join(f"{k} : {x / yd:+.4e}" for k, x in deltas.items())
            lignes.append(f"pas {t} (tour {t + 1}) : ΔYD/YD = {d_yd / yd:+.3e}, ΔYD nul à 1e−9 ; "
                          f"Δ_k/YD : {corps}")
        else:
            corps = " ; ".join(f"{k} : {x / d_yd:+.4f}" for k, x in deltas.items())
            lignes.append(f"pas {t} (tour {t + 1}) : ΔYD = {d_yd:+.6e} u.m. "
                          f"(ΔYD/YD = {d_yd / yd:+.3e}) ; parts : {corps}")
    lignes.append("contrôle ΣΔ_k − ΔYD_m1, relatif à YD : "
                  + " ; ".join(f"pas {t} : {r:.1e}" for t, r in residus))
    publier(f"E-7b (fiche 7, parts de ΔYD), φ = {phi:g}"
            + (" (référence)" if phi == 1.0 else " (mesure)") + f" ({ETIQUETTE})", lignes)
    assert all(r <= SEUIL_YD for _, r in residus), residus


"""Ratio de sacrifice d'une désinflation sur le socle complet, tests T1 à T3 (#163, rang 4 de la ligne 15
bis ; critères de `monnaie`, écrits avant l'essai et approuvés par le mainteneur le 01/12/2026, § 2.8).

À la calibration retenue (λ_e de la table), π̄₀ = 2 % seulement : une paire de trajectoires (choc de cible
−1 point, contrôle apparié) sur H = max(720 ; ⌈20 t½⌉) pas, H lu par l'outil de S1, et la forme linéaire,
par `outils/ratio_de_sacrifice.py` (`mesurer`), chargé par son chemin. Seuils des critères, non déplacés :

- T1, identité de BC3 : |Σ_{t<T}(π_{t−1} − π^e_t)/n_a − (π^e_T − π^e_0)/λ_e| ≤ 1e−11 (fraction-années,
  absolu, seuil de #131), sur la trajectoire choquée, T = H ;
- T2, signe et profil : SR_U partiel à 120 tours > 0, et SR_U partiel à 720 tours > SR_U partiel à 120 ;
- T3, linéaire contre moteur : |SR_U(H)/SR_U^lin(∞) − 1| ≤ 1 %, régime « baisse ».

Contrôles de validité R0 à R4 et charge nominale de l'outil exigés avant T1 à T3 (non concluant sinon) ;
les valeurs liées au texte (`VALEURS_PUBLIEES` de l'outil, catégorie T) sont reproduites à la précision
publiée (deux décimales), sur la même mesure.
"""

import importlib.util
import math
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
TOURS_T2 = (120, 720)


def _charger(nom, chemin):
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def outil():
    return _charger("ratio_de_sacrifice", RACINE / "outils" / "ratio_de_sacrifice.py")


@pytest.fixture(scope="module")
def mesure(outil):
    """Mesure à la calibration de la table, π̄₀ = 2 % ; contrôles de validité tenus (sinon échec :
    non concluant, condition d'arrêt 2 ou 3 des critères)."""
    m = outil.mesurer(outil.PI_CRITERE)
    rates = [libelle for libelle, tenu in outil.controles(m) if not tenu]
    assert rates == [], rates
    return m


def test_t1_identite_de_bc3(outil, mesure, publier):
    publier(f"#163, T1 : identité de BC3 sur la trajectoire choquée, λ_e = "
            f"{mesure.parametres['lambda_e']:g}, π̄₀ = 2 %, T = H = {mesure.H}",
            [f"résidu {mesure.identite_t1:+.3e} fraction-années (seuil {outil.SEUIL_T1:g})"])
    assert abs(mesure.identite_t1) <= outil.SEUIL_T1


def test_t2_signe_et_profil(outil, mesure, publier):
    partiels = {T: outil.sr_u(mesure.choc, mesure.controle, T) for T in TOURS_T2}
    publier(f"#163, T2 : SR_U partiel, λ_e = {mesure.parametres['lambda_e']:g}, π̄₀ = 2 %",
            [f"{T} tours : {x:.4f} années-point par point" for T, x in partiels.items()])
    assert partiels[120] > 0.0
    assert partiels[720] > partiels[120]


def test_t3_lineaire_contre_moteur(outil, mesure, publier):
    lin = mesure.lineaire[outil.REGIME_DU_CRITERE]
    ecart = mesure.sr_u / lin.infini - 1.0
    publier(f"#163, T3 : SR_U(H) moteur contre SR_U^lin(∞), λ_e = {mesure.parametres['lambda_e']:g}, "
            f"π̄₀ = 2 %, H = {mesure.H}, régime « {outil.REGIME_DU_CRITERE} »",
            [f"SR_U(H) = {mesure.sr_u:.4f} ; SR_U^lin(∞) = {lin.infini:.4f} ; écart {ecart:+.4%} "
             f"(seuil {outil.SEUIL_T3:.0%})"])
    assert abs(ecart) <= outil.SEUIL_T3


def test_valeurs_liees_au_texte_reproduites(outil, mesure):
    """Chaque valeur de `VALEURS_PUBLIEES` est reproduite à la précision publiée (arrondi au plus proche
    de la dernière décimale, `comparer` d'`outils/etat_stationnaire.py`)."""
    assert len(outil.VALEURS_PUBLIEES) == 4
    ecarts = []
    for _, grandeur, publie, fonction, _ in outil.VALEURS_PUBLIEES:
        valeur = fonction(mesure)
        ecart, seuil, ok = outil.comparer(publie, valeur)
        if not ok or not math.isfinite(valeur):
            ecarts.append((grandeur, publie, valeur, ecart, seuil))
    assert ecarts == []

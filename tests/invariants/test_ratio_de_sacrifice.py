"""Ratio de sacrifice d'une désinflation sur le socle complet, tests T1 à T3 (#163, rang 4 de la ligne 15
bis ; critères de `monnaie`, écrits avant l'essai et approuvés par le mainteneur le 01/12/2026, § 2.8).

À la calibration retenue (λ_e de la table), π̄₀ = 2 % seulement : une paire de trajectoires (choc de cible
−1 point, contrôle apparié) sur H = max(720 ; ⌈20 t½⌉) pas, H lu par l'outil de S1, et la forme linéaire,
par `outils/ratio_de_sacrifice.py` (`mesurer`), chargé par son chemin. Seuils des critères, non déplacés :

- T1, identité de BC3 : |Σ_{t<T}(π_{t−1} − π^e_t)/n_a − (π^e_T − π^e_0)/λ_e| ≤ 1e−11 (fraction-années,
  absolu, seuil de #131), sur la trajectoire choquée, T = H ;
- T2′, signe (correction prospective de T2, décision du mainteneur du 02/12/2026, #163) : SR_U partiel à
  120 tours > 0 et SR_U(H) > 0 ; publiés sans seuil : le maximum du cumul de SR_U, son tour, et la part de
  SR_U(H) payée à 120 tours. L'ancienne clause de profil de T2 (SR_U partiel à 720 tours > SR_U partiel à
  120 tours, critère du 01/12/2026) reste codée, en échec attendu : elle est mal posée, le cumul oscillant
  sous la paire dominante complexe ;
- T3, linéaire contre moteur : |SR_U(H)/SR_U^lin(∞) − 1| ≤ 1 %, régime « baisse ».

Contrôles de validité R0 à R4 et charge nominale de l'outil exigés avant T1 à T3 (non concluant sinon) ;
les valeurs liées au texte (`VALEURS_PUBLIEES` de l'outil, catégorie T) sont reproduites à la précision
publiée (deux décimales), sur la même mesure, une valeur par cas ; une valeur changée avant sa
republication (P242) est en échec attendu strict, avec renvoi à l'issue qui la republie (`_REPUBLIEES` :
SR_Y^Ball, lecture C du pic, #244 ; λ_e retenu, SR_U(H) et SR_Y(H), λ_e porté à 2,5, #257).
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


def test_t2_prime_signe(outil, mesure, publier):
    """T2′ (correction prospective, décision du mainteneur du 02/12/2026) : SR_U(120) > 0 et SR_U(H) > 0 ;
    maximum du cumul de SR_U, son tour et part payée à 120 tours publiés sans seuil."""
    partiels = {T: outil.sr_u(mesure.choc, mesure.controle, T) for T in TOURS_T2}
    maximum, tour = outil.cumul_maximal(mesure)
    publier(f"#163, T2′ : SR_U partiel, λ_e = {mesure.parametres['lambda_e']:g}, π̄₀ = 2 %, H = {mesure.H}",
            [*(f"{T} tours : {x:.4f} années-point par point" for T, x in partiels.items()),
             f"H tours : {mesure.sr_u:.4f} années-point par point",
             f"maximum du cumul (sans seuil) : {maximum:.4f}, SR_U({tour}), cumul des tours 0 à {tour - 1}",
             f"part de SR_U(H) payée à 120 tours (sans seuil) : {partiels[120]:.4f} / {mesure.sr_u:.4f} = "
             f"{100 * partiels[120] / mesure.sr_u:.1f} %"])
    assert partiels[120] > 0.0
    assert mesure.sr_u > 0.0


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#163 : non tenu au critère du 01/12/2026 (2,5729 < 2,6213) : clause mal "
                   "posée, le cumul oscille sous la paire dominante complexe ; correction prospective T2′")
def test_t2_profil_critere_du_1er_decembre(outil, mesure):
    """Ancienne clause de profil de T2 (critère du 01/12/2026), gardée comme trace : SR_U partiel à 720 tours
    > SR_U partiel à 120 tours."""
    partiels = {T: outil.sr_u(mesure.choc, mesure.controle, T) for T in TOURS_T2}
    assert partiels[720] > partiels[120]


def test_t3_lineaire_contre_moteur(outil, mesure, publier):
    lin = mesure.lineaire[outil.REGIME_DU_CRITERE]
    ecart = mesure.sr_u / lin.infini - 1.0
    publier(f"#163, T3 : SR_U(H) moteur contre SR_U^lin(∞), λ_e = {mesure.parametres['lambda_e']:g}, "
            f"π̄₀ = 2 %, H = {mesure.H}, régime « {outil.REGIME_DU_CRITERE} »",
            [f"SR_U(H) = {mesure.sr_u:.4f} ; SR_U^lin(∞) = {lin.infini:.4f} ; écart {ecart:+.4%} "
             f"(seuil {outil.SEUIL_T3:.0%})"])
    assert abs(ecart) <= outil.SEUIL_T3


# Valeurs liées au texte qu'une modification de l'outil ou du moteur change avant leur republication par un
# commit `docs:` (P242) : échec attendu strict, renvoi à l'issue qui la republie.
_REPUBLIEES = {
    "λ_e retenu, par an": (
        "#257 : λ_e porté de 2,7 à 2,5 par an (M38) ; valeur publiée 2,7, republiée par le commit docs: de #257"),
    "SR_U(H), années-point de chômage par point, π̄₀ = 2 %": (
        "#257 : SR_U(H) à λ_e = 2,5 (M38) ; valeur publiée à λ_e = 2,7, republiée par le commit docs: de #257"),
    "SR_Y(H), % d'une année de production par point, π̄₀ = 2 %": (
        "#257 : SR_Y(H) à λ_e = 2,5 (M38) ; valeur publiée à λ_e = 2,7, republiée par le commit docs: de #257"),
    "SR_Y^Ball, % d'une année de production par point, π̄₀ = 2 %": (
        "#244 : SR_Y^Ball sous la lecture C du pic (M38) ; valeur publiée sous la lecture A, republiée par le "
        "commit docs: de #244"),
}


def test_valeurs_liees_au_texte_au_nombre_de_quatre(outil):
    assert len(outil.VALEURS_PUBLIEES) == 4
    assert set(_REPUBLIEES) <= {grandeur for _, grandeur, *_ in outil.VALEURS_PUBLIEES}


@pytest.mark.parametrize("indice", [
    pytest.param(i, id=grandeur, marks=[pytest.mark.xfail(strict=True, raises=AssertionError,
                                                          reason=_REPUBLIEES[grandeur])]
                 if grandeur in _REPUBLIEES else [])
    for i, (_, grandeur, *_) in enumerate(_charger(
        "ratio_de_sacrifice", RACINE / "outils" / "ratio_de_sacrifice.py").VALEURS_PUBLIEES)])
def test_valeurs_liees_au_texte_reproduites(outil, mesure, indice):
    """Chaque valeur de `VALEURS_PUBLIEES` est reproduite à la précision publiée (arrondi au plus proche
    de la dernière décimale, `comparer` d'`outils/etat_stationnaire.py`)."""
    _, grandeur, publie, fonction, _ = outil.VALEURS_PUBLIEES[indice]
    valeur = fonction(mesure)
    ecart, seuil, ok = outil.comparer(publie, valeur)
    assert ok and math.isfinite(valeur), (grandeur, publie, valeur, ecart, seuil)

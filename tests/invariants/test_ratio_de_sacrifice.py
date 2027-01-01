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
les valeurs liées au texte (`VALEURS_PUBLIEES` de l'outil) sont reproduites à la précision publiée, une
valeur par cas : catégories P et T sur la même mesure, deux décimales ; catégorie D (SR_Y^Ball sous la
lecture D, robustesse, P534, #261) au λ_e de chaque valeur, quatre décimales, sur la même mesure si λ_e est
celui de la table, sinon sur une mesure sans forme linéaire (contrôles R0, R1, R3, R4 et creux exigés). Les
cas sont indexés par une liste statique (`range(7)`, décompte contrôlé par
`test_valeurs_liees_au_texte_au_nombre_de_sept`) et l'outil est chargé par la fixture `outil` : une erreur
d'import de l'outil n'est pas une erreur de collecte du module, qui masquerait T1 à T3 (#261, point 4).
Une valeur changée avant sa republication (P242) est en échec attendu strict, avec renvoi à l'issue qui la
republie (`_REPUBLIEES`, indexé par le rang de la valeur) ; sa mesure y est nommée, et toute autre mesure fait
échouer le test hors de la marque. La courbe de la règle de choix (`COURBE_PUBLIEE`) est remesurée à λ_e = 2,3, 2,4
et 2,5, autour de la borne de 2,92 % (#340).
"""

import importlib.util
import math
import sys
from pathlib import Path

import pytest
import republication as rep

RACINE = Path(__file__).resolve().parents[2]
TOURS_T2 = (120, 720)
NB_VALEURS_LIEES = 7
# Identifiants lisibles des cas de `test_valeurs_liees_au_texte_reproduites`, dans l'ordre de
# `VALEURS_PUBLIEES` (statiques : l'outil n'est chargé qu'à l'exécution) ; le suffixe d'une lecture D est
# son λ_e, contrôlé par `test_valeurs_liees_au_texte_au_nombre_de_sept`.
IDS_DES_VALEURS_LIEES = ("lambda_e_retenu", "SR_U", "SR_Y", "SR_Y_Ball", "Ball_D_lambda_e_2.3",
                         "Ball_D_lambda_e_2.4", "Ball_D_lambda_e_2.5")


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


@pytest.mark.xfail(strict=True, raises=rep.EnAttente, reason="#322 : ancienne clause de profil de T2, mal posée, remplacée par T2′ "
                   "(P471) ; non tenue de nouveau avec le rappel de dette, à relire au recalage de λ_e")
def test_t2_profil_critere_du_1er_decembre(outil, mesure):
    """Ancienne clause de profil de T2 (critère du 01/12/2026, #163), gardée comme trace : SR_U partiel à 720 tours
    > SR_U partiel à 120 tours. Clause mal posée (le cumul oscille sous la paire dominante complexe), remplacée par
    T2′ (P471) ; non tenue avant #340 (2,6567 < 2,7068 à λ_e = 2,5), tenue sous l'épargne sensible au taux, sous une
    paire de période plus longue, et non tenue de nouveau avec le rappel de dette (#338 ; 2,5801 < 2,9897) : l'ancien
    verdict reste publié. Les deux valeurs sont contrôlées hors de la marque."""
    partiels = {T: outil.sr_u(mesure.choc, mesure.controle, T) for T in TOURS_T2}
    assert partiels[120] == pytest.approx(2.9897, abs=5e-4) and partiels[720] == pytest.approx(2.5801, abs=5e-4)
    if not partiels[720] > partiels[120]:
        raise rep.EnAttente(f"SR_U(720) = {partiels[720]:.4f} < SR_U(120) = {partiels[120]:.4f}")


def test_t3_lineaire_contre_moteur(outil, mesure, publier):
    lin = mesure.lineaire[outil.REGIME_DU_CRITERE]
    ecart = mesure.sr_u / lin.infini - 1.0
    publier(f"#163, T3 : SR_U(H) moteur contre SR_U^lin(∞), λ_e = {mesure.parametres['lambda_e']:g}, "
            f"π̄₀ = 2 %, H = {mesure.H}, régime « {outil.REGIME_DU_CRITERE} »",
            [f"SR_U(H) = {mesure.sr_u:.4f} ; SR_U^lin(∞) = {lin.infini:.4f} ; écart {ecart:+.4%} "
             f"(seuil {outil.SEUIL_T3:.0%})"])
    assert abs(ecart) <= outil.SEUIL_T3


# Valeurs liées au texte qu'une modification de l'outil ou du moteur change avant leur republication par un
# commit `docs:` (P242) : échec attendu strict, renvoi à l'issue qui la republie ; clé : rang de la valeur
# dans `VALEURS_PUBLIEES` → mesure (None : aucune valeur, l'inflation tendancielle n'a plus de pic strict avant
# son creux). Déplacées par le rappel de dette (#338) ; vide hors d'une republication en cours.
_REPUBLIEES: dict[int, str | None] = {2: "2,94", 3: "3,18"}


def test_valeurs_liees_au_texte_au_nombre_de_sept(outil):
    assert len(outil.VALEURS_PUBLIEES) == NB_VALEURS_LIEES == len(IDS_DES_VALEURS_LIEES)
    assert set(_REPUBLIEES) <= set(range(NB_VALEURS_LIEES))
    assert [ident.rsplit("_", 1)[1] for ident in IDS_DES_VALEURS_LIEES if ident.startswith("Ball_D")] == \
        [f"{lam:g}" for *_, categorie, lam in outil.VALEURS_PUBLIEES if categorie == "D"]


@pytest.fixture(scope="module")
def mesures_par_lambda(outil, mesure):
    """λ_e → mesure à π̄₀ = 2 % : la mesure de T1 à T3 pour λ_e de la table, sinon une mesure sans forme
    linéaire, faite une fois par λ_e, contrôles de validité tenus."""
    cache = {mesure.parametres["lambda_e"]: mesure}

    def lire(lam):
        if lam not in cache:
            m = outil.mesurer(outil.PI_CRITERE, {"lambda_e": lam}, avec_lineaire=False)
            rates = [libelle for libelle, tenu in outil.controles(m) if not tenu]
            assert rates == [], (lam, rates)
            cache[lam] = m
        return cache[lam]
    return lire


@pytest.mark.parametrize("indice", [
    pytest.param(i, marks=[pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
        f"#338 : valeur à republier (M53) ; mesuré : {_REPUBLIEES[i] or 'aucune valeur'}"))]
                 if i in _REPUBLIEES else [])
    for i in range(NB_VALEURS_LIEES)], ids=IDS_DES_VALEURS_LIEES)
def test_valeurs_liees_au_texte_reproduites(outil, mesure, mesures_par_lambda, indice):
    """Chaque valeur de `VALEURS_PUBLIEES` est reproduite à la précision publiée (arrondi au plus proche
    de la dernière décimale, `comparer` d'`outils/etat_stationnaire.py`), sur la mesure de son λ_e. Une valeur de
    `_REPUBLIEES` doit l'être par la mesure nommée : sinon, échec hors de la marque. Une mesure sans valeur n'est
    admise que sous le littéral `SANS_VALEUR_D`."""
    _, grandeur, publie, fonction, _, lam = outil.VALEURS_PUBLIEES[indice]
    valeur = fonction(mesure if lam is None else mesures_par_lambda(lam))
    ecart, seuil, ok = outil.comparer(publie, valeur)
    if indice in _REPUBLIEES and not ok:
        attendue = _REPUBLIEES[indice]
        if not (math.isnan(valeur) if attendue is None else outil.comparer(attendue, valeur)[2]):
            pytest.fail(f"{grandeur} : mesuré {valeur!r}, {attendue!r} attendu avant republication")
    assert ok and (math.isfinite(valeur) or publie == outil.SANS_VALEUR_D), (grandeur, publie, valeur, ecart, seuil)


AUTOUR_DE_LA_BORNE = {2.3: 3.281011, 2.4: 3.216424, 2.5: 3.180941}  # SR_Y^Ball avec le rappel de dette (#338), %
PASSAGE_DE_LA_BORNE = {3.2: 2.938227, 3.3: 2.916405}  # idem, de part et d'autre de la borne de 2,92 %


@rep.marque("#338", "`COURBE_PUBLIEE`, à remesurer par `--grille` (critère 8)")
def test_courbe_de_la_regle_de_choix_remesuree_autour_de_la_borne(outil, mesures_par_lambda):
    """#340, constat M2 de l'audit : la règle C3 se lit sur une courbe mesurée, non périmée. À λ_e = 2,3, 2,4 et 2,5,
    SR_Y^Ball du moteur retrouve `COURBE_PUBLIEE` à ses six décimales. Limite : les 44 autres points ne sont remesurés que par `--grille`.
    Mutation : courbe d'avant #340."""
    courbe = dict(outil.COURBE_PUBLIEE)
    mesures = {lam: mesures_par_lambda(lam).ball.valeur for lam in (2.3, 2.4, 2.5)}
    rep.comparer({lam: round(float(x), 6) for lam, x in mesures.items()}, publie={lam: courbe[lam] for lam in mesures},
                 mesure=AUTOUR_DE_LA_BORNE)


@pytest.mark.xfail(strict=True, raises=rep.EnAttente, reason="#322 : borne de M37 non tenue avec le rappel de dette ; λ_e recalé une "
                   "seule fois, après #322 (P688 ; critère 8 de #338)")
def test_la_borne_passe_au_plus_a_lambda_e_de_la_table(outil, mesures_par_lambda):
    """Clause de M37 : la borne de 2,92 % passe à λ_e = 2,5 au plus. Seul écart admis, celui mesuré : elle passe entre 3,2 et 3,3, courbe
    strictement décroissante de 2,3 à 3,3 aux points lus. Ce passage est publié, non retenu : il ne désigne aucune valeur de λ_e (P688)."""
    mesures = {lam: mesures_par_lambda(lam).ball.valeur for lam in (*AUTOUR_DE_LA_BORNE, *PASSAGE_DE_LA_BORNE)}
    if mesures[2.5] > outil.BORNE_BALL:
        assert {lam: round(float(x), 6) for lam, x in mesures.items()} == AUTOUR_DE_LA_BORNE | PASSAGE_DE_LA_BORNE
        assert mesures[3.2] > outil.BORNE_BALL >= mesures[3.3] and list(mesures.values()) == sorted(mesures.values(), reverse=True)
        raise rep.EnAttente(f"borne {outil.BORNE_BALL} dépassée à λ_e de la table : {mesures}")

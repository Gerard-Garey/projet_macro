"""Critère I1, lignes (e) de `macro` sur le socle complet : fiches 2 et 9, 3, 4 et 5 (#114, rang 5
de la ligne 14).

**Banc** (convention des critères de `macro`, écrits avant l'essai au rang 1 de la ligne 14,
historique, partie J, complément du rang 1 de la ligne 14, `17c26c2`) : tour n = pas t = n − 1 ;
« socle complet » = huit blocs réels, aucun bloc d'essai (`socle.blocs_du_socle_complet()`), état
initial du moteur (`nations.scenarios.initial.etat_initial`, `socle.etat_initial`), table T1,
n_a = 12, ν_G = 1,15 (`socle.parametres_du_sentier`) ; chocs injectés **par composition dans
`tests/`** (F1 : `bloc_9_compose`, table du bloc 9 lue au pas d'ouverture ; tables de vitesses
variées par `varier`), jamais par un drapeau dans `src/` ; « contrôle apparié » = même banc, sans
choc. Aucune composition ne copie le corps d'une phase : `bloc_9_compose` appelle la méthode
d'étape réelle sur une table modifiée (aucun contrôle de fidélité au bit requis).

Outils du banc repris de `test_socle_complet.py`, chargé par son chemin sous un autre nom
(`tests/` n'est pas un paquet ; le module n'est pas collecté deux fois : ses tests ne sont pas
importés ici). Une section par fiche, dans l'ordre des commits : fiches 2 et 9 (I1-e1) ; fiche 3
(I1-e2) ; fiche 4 (I1-e3) ; fiche 5 (I1-e4, I1-e5). Seuils, unités et fenêtres : au docstring de
chaque test. Les critères ne se déplacent pas après observation.
"""

import dataclasses
import importlib.util
import math
import sys
from pathlib import Path

import pytest

from nations.moteur.diagnostics import ArretMoteur
from nations.moteur.parametres import varier
from nations.noyau.diagnostics import ArretNoyau


def _socle_complet():
    """Module `test_socle_complet.py` chargé par son chemin sous un nom propre (aucune collecte :
    pytest ne voit que les noms importés dans ce module, et aucun test n'y est importé)."""
    nom = "test_socle_complet_outils_de_i1"
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            nom, Path(__file__).with_name("test_socle_complet.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules[nom] = module
        spec.loader.exec_module(module)
    return sys.modules[nom]


sc = _socle_complet()
NB_PAS = sc.NB_PAS  # 720
POINTS_PI = (0.0, 0.02, 0.10)
SOURCE = "critères de `macro`, historique, partie J, complément du rang 1 de la ligne 14, `17c26c2`"


def derouler_sans_arret(socle, sentier, nb_pas, **options):
    """`sc.derouler` (socle complet), l'arrêt du noyau ou du moteur rendu au lieu d'être levé :
    (relevé des pas déroulés, exception ou None)."""
    releve, arret = sc.Releve(), None
    try:
        sc.derouler(socle, sentier, nb_pas, observateur=releve, **options)
    except (ArretNoyau, ArretMoteur) as e:
        arret = e
    return releve, arret


def _arret_publie(releve, arret, nb_pas):
    if arret is None:
        return f"aucun arrêt du noyau ni du moteur sur {nb_pas} pas"
    return f"ARRÊT au pas {len(releve.pas)} : {type(arret).__name__} : {arret}"


# ==========================================================================
# Fiches 2 et 9 : I1-e1, G + 5 % sur 12 tours en boucle fermée
# ==========================================================================

FACTEUR_E1 = 1.05
PAS_DU_CHOC_E1 = range(12)  # pas 0 à 11, tours 1 à 12
SEUIL_E1 = 1e-12  # relatif, ligne 2 / G demandée − 1


@pytest.mark.parametrize("pi", POINTS_PI)
def test_i1_e1_depense_accrue_de_cinq_pour_cent_sur_douze_tours(socle, pi, publier):
    """I1-e1 (fiches 2 et 9 ; #114, commentaire du 13/11/2026 ; source : critères de `macro`,
    partie J, `17c26c2`), critère recopié : « Choc : θ_G × 1,05 aux pas 0 à 11 ; π* ∈ {0 ; 2 % ;
    10 %} ; 720 pas. Critère : (i) 720 pas sans arrêt du noyau ni du moteur ; (ii) à chaque pas,
    |ligne 2 / G demandée − 1| ≤ 1e−12, avec G_plan = G_vise (plafond de E1 inactif). »

    G demandée = G_vise, plan non plafonné de E1 (`depense_visee`, « demandé » du critère 11,
    P158), u.m. par pas ; ligne 2 = dépense exécutée (E2), u.m. par pas ; rapport sans dimension,
    par pas, sur les 720 pas ; G_plan = G_vise jugé au bit (plafond de E1 inactif). Choc par
    `bloc_9_compose(choc_de_theta_G(1,05))`."""
    sentier = socle.sentier(pi)
    releve, arret = derouler_sans_arret(socle, sentier, NB_PAS,
                                        bloc_9=sc.bloc_9_compose(sc.choc_de_theta_G(FACTEUR_E1)))
    pas = releve.pas
    titre = (f"I1-e1, G × 1,05 aux tours 1 à 12, π* = {100 * pi:g} % ({sc.ETIQUETTE} ; table T1 ; "
             f"{SOURCE})")
    if not pas:
        publier(titre, ["verdict : NON TENU ; (i) " + _arret_publie(releve, arret, NB_PAS)])
        pytest.fail(f"I1-e1 : arrêt au pas 0 ({arret!r})")
    ecarts = [abs(p["2"] / p["variables"]["G_vise"] - 1.0) for p in pas]
    plafond = [p["t"] for p in pas if p["variables"]["G_plan"] != p["variables"]["G_vise"]]
    t_max = max(range(len(pas)), key=lambda t: ecarts[t])
    hausse = pas[0]["variables"]["G_vise"] / sentier.s["G_plan"] - 1.0
    tenu = arret is None and len(pas) == NB_PAS and not plafond and ecarts[t_max] <= SEUIL_E1
    publier(titre, [
                "verdict : " + ("tenu" if tenu else "NON TENU")
                + " ; seuils : (i) aucun arrêt sur 720 pas, (ii) |ligne 2/G_vise − 1| ≤ 1e−12 à "
                "chaque pas, G_plan = G_vise au bit",
                "(i) " + _arret_publie(releve, arret, NB_PAS),
                f"(ii) max_t |ligne 2/G_vise − 1| = {ecarts[t_max]:.3e} (pas {t_max}) ; plafond de "
                "E1 actif aux pas : " + (str(plafond) if plafond else "aucun"),
                f"contrôle du choc : G_vise du pas 0 / G^plan du sentier − 1 = {hausse:+.6f}",
            ])
    assert arret is None, arret
    assert len(pas) == NB_PAS
    assert not plafond, plafond[:5]
    assert ecarts[t_max] <= SEUIL_E1, (t_max, ecarts[t_max])

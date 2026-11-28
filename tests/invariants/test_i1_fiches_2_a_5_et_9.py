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


# ==========================================================================
# Fiche 3 : I1-e2, instabilité 15, borne N ≤ N^pa (critère 7 (c))
# ==========================================================================

FACTEURS_E2 = (1.05, 1.10, 1.15, 1.20)  # f, θ_G × f aux pas 0 à 11, dans l'ordre croissant
PAS_DU_CHOC_E2 = range(12)  # pas 0 à 11, tours 1 à 12 (fenêtre du dimensionnement)
FENETRE_E2 = range(24)  # pas actifs ⊂ [0 ; 23]


def pas_ou_la_borne_N_est_active(socle, sentier, releve):
    """Pas t où la borne N ≤ N^pa est active : N_suivant_t ≥ N^pa d'ouverture du pas t (définition
    du test zéro, C1), N^pa d'ouverture lu sur l'état initial puis sur l'état de fin du pas t − 1 ;
    et max_t N_suivant_t/N^pa d'ouverture (sans dimension)."""
    ouvertures = [socle.etat_initial(sentier)] + [p["etat"] for p in releve.pas[:-1]]
    rapports = [p["variables"]["N_suivant"] / o.N_pa for p, o in zip(releve.pas, ouvertures,
                                                                     strict=True)]
    actifs = [p["t"] for p, o in zip(releve.pas, ouvertures, strict=True)
              if p["variables"]["N_suivant"] >= o.N_pa]
    return actifs, rapports


def _intervalle_dans_la_fenetre_e2(actifs):
    """Critère de I1-e2 : pas actifs dans [0 ; 23], intervalle d'entiers consécutifs."""
    return bool(actifs) and (actifs[0] >= FENETRE_E2[0] and actifs[-1] <= FENETRE_E2[-1]
                             and actifs == list(range(actifs[0], actifs[-1] + 1)))


def test_critere_de_i1_e2_sur_des_ensembles_synthetiques():
    """Prédicat de I1-e2 sur des ensembles écrits à la main : intervalles inclus dans [0 ; 23]
    admis ; trou (réactivation), débordement après 23 refusés ; vide refusé (sous f*, la borne est
    active par construction : un ensemble vide serait une erreur du banc)."""
    admis = ([0], [23], list(range(24)), list(range(3, 9)))
    refuses = ([], [0, 2], [5, 6, 8], [23, 24], [24], list(range(10, 30)))
    assert all(_intervalle_dans_la_fenetre_e2(a) for a in admis)
    assert not any(_intervalle_dans_la_fenetre_e2(a) for a in refuses)


@pytest.fixture(scope="module")
def dimensionnement_e2(socle):
    """π* → f → (relevé, arrêt, pas actifs, rapports N_suivant/N^pa) : θ_G × f aux pas 0 à 11,
    720 pas, socle complet, depuis l'état initial résolu."""
    rendus = {}
    for pi in POINTS_PI:
        sentier = socle.sentier(pi)
        rendus[pi] = {}
        for f in FACTEURS_E2:
            releve, arret = derouler_sans_arret(
                socle, sentier, NB_PAS, bloc_9=sc.bloc_9_compose(sc.choc_de_theta_G(f)))
            actifs, rapports = pas_ou_la_borne_N_est_active(socle, sentier, releve)
            rendus[pi][f] = (releve, arret, actifs, rapports)
    return rendus


def _f_etoile(par_f):
    """Plus petit f tel que la borne soit active à au moins un des pas 0 à 11, ou None."""
    return next((f for f in FACTEURS_E2
                 if any(t in PAS_DU_CHOC_E2 for t in par_f[f][2])), None)


def _ligne_de_f(f, rendu):
    releve, arret, actifs, rapports = rendu
    n = len(rapports)
    if n == 0:
        return f"f = {f:.2f} : {_arret_publie(releve, arret, NB_PAS)}"
    t_12 = max(range(min(n, len(PAS_DU_CHOC_E2))), key=lambda t: rapports[t])
    t_tout = max(range(n), key=lambda t: rapports[t])
    return (f"f = {f:.2f} : {_arret_publie(releve, arret, NB_PAS)} ; borne N ≤ N^pa : "
            + sc._ensemble_publie(actifs) + f" ; max N_suivant/N^pa sur les pas 0 à 11 = "
            f"{rapports[t_12]:.6f} (pas {t_12}), sur les {n} pas = {rapports[t_tout]:.6f} "
            f"(pas {t_tout})")


@pytest.mark.parametrize("pi", POINTS_PI)
def test_i1_e2_borne_de_l_emploi_sous_une_depense_accrue(dimensionnement_e2, pi, publier):
    """I1-e2 (fiche 3, instabilité 15, critère 7 (c) ; source : critères de `macro`, partie J,
    `17c26c2`), critère recopié : « Dimensionnement : f* est le plus petit f ∈ {1,05 ; 1,10 ;
    1,15 ; 1,20} tel que, sous θ_G × f aux pas 0 à 11, la borne N ≤ N^pa soit active à au moins
    un des pas 0 à 11. Active : N_suivant ≥ N^pa d'ouverture (définition du test zéro, C1).
    Critère : π* = 2 % (0 et 10 % sont publiés) ; 720 pas sous f* sans arrêt ; les pas actifs
    sont dans [0 ; 23] et forment un intervalle d'entiers consécutifs. Si aucun f n'active la
    borne : la ligne est non probante ; constat publié (max N_suivant/N^pa pour chaque f) ; renvoi
    au jalon J4 (#53) à décider par le mainteneur, la ligne étant « J3 ou J4 ». »

    N_suivant : emploi N_t écrit en phase 4 (personnes) ; N^pa : population active d'ouverture du
    pas (personnes) ; rapport sans dimension ; f* est déterminé à chaque π* sur ses propres
    trajectoires ; verdict à π* = 2 % seulement, 0 et 10 % publiés sans verdict. Ligne non
    probante : test vert qui publie le constat (aucun verdict « tenu »)."""
    par_f = dimensionnement_e2[pi]
    f_etoile = _f_etoile(par_f)
    titre = (f"I1-e2, borne N ≤ N^pa sous θ_G × f aux tours 1 à 12, π* = {100 * pi:g} % "
             f"({sc.ETIQUETTE} ; table T1 ; {SOURCE})")
    lignes = [_ligne_de_f(f, par_f[f]) for f in FACTEURS_E2]
    if f_etoile is None:
        publier(titre, [
            ("verdict : NON PROBANTE (aucun f de {1,05 ; 1,10 ; 1,15 ; 1,20} n'active la borne aux "
             "pas 0 à 11) ; renvoi au jalon J4 (#53) à décider par le mainteneur"
             if pi == 0.02 else "publié sans verdict (π* ≠ 2 %) : aucun f n'active la borne aux "
             "pas 0 à 11"), *lignes])
        return
    releve, arret, actifs, _ = par_f[f_etoile]
    tenu = arret is None and len(releve.pas) == NB_PAS and _intervalle_dans_la_fenetre_e2(actifs)
    publier(titre, [
        (("verdict : " + ("tenu" if tenu else "NON TENU")) if pi == 0.02
         else "publié sans verdict (π* ≠ 2 %) : " + ("dans le critère" if tenu
                                                     else "hors du critère"))
        + f" ; f* = {f_etoile:.2f} ; seuils : aucun arrêt sur 720 pas, pas actifs ⊂ [0 ; 23], "
        "intervalle d'entiers consécutifs", *lignes])
    if pi == 0.02:
        assert arret is None, arret
        assert len(releve.pas) == NB_PAS
        assert _intervalle_dans_la_fenetre_e2(actifs), actifs

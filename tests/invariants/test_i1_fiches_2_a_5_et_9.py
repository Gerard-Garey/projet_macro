"""Critère I1, lignes (e) de `macro` sur le socle complet : fiches 2 et 9, 3, 4 et 5 (#114, rang 5
de la ligne 14).

**Banc** (convention des critères de `macro`, écrits avant l'essai au rang 1 de la ligne 14,
historique, partie J, complément du rang 1 de la ligne 14, `17c26c2`) : tour n = pas t = n − 1 ;
« socle complet » = huit blocs réels, aucun bloc d'essai (`assemblage.blocs_du_socle_complet()`), état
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
SEUIL_D_INJECTION_E1 = 1e-12  # contrôle du banc (vacuité) : hausse non nulle, |hausse − (facteur − 1)|


@pytest.mark.parametrize("pi", POINTS_PI)
def test_i1_e1_depense_accrue_de_cinq_pour_cent_sur_douze_tours(socle, pi, publier):
    """I1-e1 (fiches 2 et 9 ; #114, commentaire du 13/11/2026 ; source : critères de `macro`,
    partie J, `17c26c2`), critère recopié : « Choc : θ_G × 1,05 aux pas 0 à 11 ; π* ∈ {0 ; 2 % ;
    10 %} ; 720 pas. Critère : (i) 720 pas sans arrêt du noyau ni du moteur ; (ii) à chaque pas,
    |ligne 2 / G demandée − 1| ≤ 1e−12, avec G_plan = G_vise (plafond de E1 inactif). »

    G demandée = G_vise, plan non plafonné de E1 (`depense_visee`, « demandé » du critère 11,
    P158), u.m. par pas ; ligne 2 = dépense exécutée (E2), u.m. par pas ; rapport sans dimension,
    par pas, sur les 720 pas ; G_plan = G_vise jugé au bit (plafond de E1 inactif). Choc par
    `bloc_9_compose(choc_de_theta_G(1,05))` ; contrôle du banc (vacuité) : G_vise du pas 0/G^plan
    du sentier − 1 non nul et égal à 0,05 à 1e−12 près, sinon échec."""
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
    injecte = (abs(hausse) > SEUIL_D_INJECTION_E1
               and abs(hausse - (FACTEUR_E1 - 1.0)) <= SEUIL_D_INJECTION_E1)
    # Contrôle du banc (vacuité) : un choc non injecté rendrait le critère vide ; il entre dans la
    # tête publiée (« NON MESURABLE », comme I1-e3 et I1-e4), jamais « tenu » sans choc.
    tenu = (injecte and arret is None and len(pas) == NB_PAS and not plafond
            and ecarts[t_max] <= SEUIL_E1)
    tete = ("verdict : " + ("tenu" if tenu else "NON TENU") if injecte
            else "NON MESURABLE (choc non injecté)")
    publier(titre, [
                tete + " ; seuils : (i) aucun arrêt sur 720 pas, (ii) |ligne 2/G_vise − 1| ≤ 1e−12 à "
                "chaque pas, G_plan = G_vise au bit",
                "(i) " + _arret_publie(releve, arret, NB_PAS),
                f"(ii) max_t |ligne 2/G_vise − 1| = {ecarts[t_max]:.3e} (pas {t_max}) ; plafond de "
                "E1 actif aux pas : " + (str(plafond) if plafond else "aucun"),
                f"contrôle du choc : G_vise du pas 0 / G^plan du sentier − 1 = {hausse:+.6f}",
            ])
    assert injecte, ("choc non injecté", hausse, FACTEUR_E1 - 1.0)
    assert arret is None, arret
    assert len(pas) == NB_PAS
    assert not plafond, plafond[:5]
    assert ecarts[t_max] <= SEUIL_E1, (t_max, ecarts[t_max])


# ==========================================================================
# Fiche 3 : I1-e2, instabilité 15, borne N ≤ N^pa (critère 7 (c))
# ==========================================================================

FACTEURS_E2 = (1.05, 1.10, 1.15, 1.20)  # f, θ_G × f aux pas 0 à 11, dans l'ordre croissant
PAS_DU_CHOC_E2 = range(12)  # pas 0 à 11, tours 1 à 12 (fenêtre du dimensionnement)
FENETRE_DES_BORNES = sc.FENETRE_DES_BORNES  # pas actifs ⊂ [0 ; 23]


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


def _intervalle_dans_la_fenetre_e2(bornes, actifs):
    """Critère de I1-e2 : pas actifs dans [0 ; 23], intervalle d'entiers consécutifs (prédicat
    commun `bornes.intervalle_dans_la_fenetre`, qui admet l'ensemble vide) ; vide refusé ici."""
    return bool(actifs) and bornes.intervalle_dans_la_fenetre(actifs, FENETRE_DES_BORNES)


def test_critere_de_i1_e2_sur_des_ensembles_synthetiques(bornes):
    """Prédicat de I1-e2 sur des ensembles écrits à la main : intervalles inclus dans [0 ; 23]
    admis ; trou (réactivation), débordement après 23 refusés ; vide refusé (sous f*, la borne est
    active par construction : un ensemble vide serait une erreur du banc)."""
    admis = ([0], [23], list(range(24)), list(range(3, 9)))
    refuses = ([], [0, 2], [5, 6, 8], [23, 24], [24], list(range(10, 30)))
    assert all(_intervalle_dans_la_fenetre_e2(bornes, a) for a in admis)
    assert not any(_intervalle_dans_la_fenetre_e2(bornes, a) for a in refuses)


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


def _ligne_de_f(bornes, f, rendu):
    releve, arret, actifs, rapports = rendu
    n = len(rapports)
    if n == 0:
        return f"f = {f:.2f} : {_arret_publie(releve, arret, NB_PAS)}"
    t_12 = max(range(min(n, len(PAS_DU_CHOC_E2))), key=lambda t: rapports[t])
    t_tout = max(range(n), key=lambda t: rapports[t])
    return (f"f = {f:.2f} : {_arret_publie(releve, arret, NB_PAS)} ; borne N ≤ N^pa : "
            + bornes.ensemble_publie(actifs) + f" ; max N_suivant/N^pa sur les pas 0 à 11 = "
            f"{rapports[t_12]:.6f} (pas {t_12}), sur les {n} pas = {rapports[t_tout]:.6f} "
            f"(pas {t_tout})")


@pytest.mark.parametrize("pi", POINTS_PI)
def test_i1_e2_borne_de_l_emploi_sous_une_depense_accrue(dimensionnement_e2, bornes, pi,
                                                         publier):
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
    probante à π* = 2 % : le constat est publié, puis le test échoue, le verdict publié « tenu,
    probant » étant périmé (avis de `macro` du 25/12/2026, #326 ; le critère écrit ne change pas) ;
    à 0 et 10 %, constat publié, test vert."""
    par_f = dimensionnement_e2[pi]
    f_etoile = _f_etoile(par_f)
    titre = (f"I1-e2, borne N ≤ N^pa sous θ_G × f aux tours 1 à 12, π* = {100 * pi:g} % "
             f"({sc.ETIQUETTE} ; table T1 ; {SOURCE})")
    lignes = [_ligne_de_f(bornes, f, par_f[f]) for f in FACTEURS_E2]
    if f_etoile is None:
        publier(titre, [
            ("verdict : NON PROBANTE (aucun f de {1,05 ; 1,10 ; 1,15 ; 1,20} n'active la borne aux "
             "pas 0 à 11) ; renvoi au jalon J4 (#53) à décider par le mainteneur"
             if pi == 0.02 else "publié sans verdict (π* ≠ 2 %) : aucun f n'active la borne aux "
             "pas 0 à 11"), *lignes])
        if pi == 0.02:
            pytest.fail("verdict publié « tenu, probant » périmé : ligne non probante ; republier et "
                        "soumettre au mainteneur le renvoi à #53")
        return
    releve, arret, actifs, _ = par_f[f_etoile]
    tenu = (arret is None and len(releve.pas) == NB_PAS
            and _intervalle_dans_la_fenetre_e2(bornes, actifs))
    publier(titre, [
        (("verdict : " + ("tenu" if tenu else "NON TENU")) if pi == 0.02
         else "publié sans verdict (π* ≠ 2 %) : " + ("dans le critère" if tenu
                                                     else "hors du critère"))
        + f" ; f* = {f_etoile:.2f} ; seuils : aucun arrêt sur 720 pas, pas actifs ⊂ [0 ; 23], "
        "intervalle d'entiers consécutifs", *lignes])
    if pi == 0.02:
        assert arret is None, arret
        assert len(releve.pas) == NB_PAS
        assert _intervalle_dans_la_fenetre_e2(bornes, actifs), actifs


# ==========================================================================
# Fiche 4 : I1-e3, alternance étendue
# ==========================================================================

FACTEUR_E3 = 1.01  # θ_G × 1,01 au seul pas 0 (tour 1)
PAS_DE_L_ALTERNANCE = range(1, 13)  # pas 1 à 12, tours 2 à 13
SEUIL_DE_SIGNE = 1e-12  # termes de |x| ≤ 1e−12 écartés du décompte
CHANGEMENTS_ADMIS = 2


def changements_de_signe(serie, seuil=SEUIL_DE_SIGNE):
    """Nombre de changements de signe de la suite des termes de |x| > `seuil` (critère de
    I1-e3) ; les autres termes sont écartés avant le décompte."""
    signes = [x > 0.0 for x in serie if abs(x) > seuil]
    return sum(a != b for a, b in zip(signes, signes[1:]))


def test_decompte_des_changements_de_signe_sur_des_suites_synthetiques():
    """Décompte de I1-e3 sur des suites écrites à la main : termes sous le seuil écartés (ni
    comptés, ni porteurs d'un signe), zéros exacts écartés."""
    assert changements_de_signe([]) == 0
    assert changements_de_signe([1.0, 2.0, 3.0]) == 0
    assert changements_de_signe([1.0, -1.0, 1.0]) == 2
    assert changements_de_signe([1.0, 1e-13, -1e-13, 1.0]) == 0
    assert changements_de_signe([1.0, 0.0, -2.0, 5e-13, 3.0, -4.0]) == 3
    assert changements_de_signe([-1e-12, 1e-12]) == 0


def alternance(socle, sentier, parametres=None):
    """Choc θ_G × 1,01 au seul pas 0 contre le contrôle apparié (mêmes tables), 13 pas (0 à 12) :
    (a_t, b_t) pour t ∈ [1 ; 12], a_t = ln p_t − ln p^c_t, b_t = (ln p_t − ln p_{t−1}) −
    (ln p^c_t − ln p^c_{t−1}) ; p = indice des prix du pas (phase 5) ; et l'arrêt éventuel. Choc
    contrôlé à chaque pas, à chaque π* (#326)."""
    nb_pas = PAS_DE_L_ALTERNANCE[-1] + 1
    c, arret_c = derouler_sans_arret(socle, sentier, nb_pas, parametres=parametres)
    s, arret = derouler_sans_arret(
        socle, sentier, nb_pas, parametres=parametres,
        bloc_9=sc.bloc_9_compose(sc.choc_de_theta_G(FACTEUR_E3, duree=1)))
    if arret_c is not None or arret is not None:
        return None, None, arret_c or arret
    sc.controler_theta_G(socle, sentier, socle.etat_initial(sentier), s.pas,
                         lambda t: FACTEUR_E3 if t == 0 else 1.0)
    ln_s = [math.log(p["variables"]["p"]) for p in s.pas]
    ln_c = [math.log(p["variables"]["p"]) for p in c.pas]
    a = [ln_s[t] - ln_c[t] for t in PAS_DE_L_ALTERNANCE]
    b = [(ln_s[t] - ln_s[t - 1]) - (ln_c[t] - ln_c[t - 1]) for t in PAS_DE_L_ALTERNANCE]
    return a, b, None


def _variantes_e3(socle, sentier):
    """Nom → tables : calibration (T1), puis λ_v × 2, λ_IN × 2, les deux × 2 et ψ_ξ × 2 (publiés
    sans verdict), tables du bloc 2 ou du bloc 4 variées par `varier` ; les vitesses et ψ_ξ ne
    sont pas lues par le résolveur (`socle.tables_du_sentier`) : l'état initial reste résolu."""
    tables = socle.parametres_du_sentier(sentier)
    prod, prix = tables.production, tables.prix
    lv, lin = prod.lambda_v.valeur, prod.lambda_IN.valeur

    def production(**v):
        return dataclasses.replace(tables, production=varier(prod, **v))
    return {
        "calibration": tables,
        "λ_v × 2": production(lambda_v=2.0 * lv),
        "λ_IN × 2": production(lambda_IN=2.0 * lin),
        "λ_v et λ_IN × 2": production(lambda_v=2.0 * lv, lambda_IN=2.0 * lin),
        "ψ_ξ × 2": dataclasses.replace(tables, prix=varier(prix, psi_xi=2.0 * prix.psi_xi)),
    }


def _ligne_d_alternance(nom, a, b, arret):
    if arret is not None:
        return f"{nom} : non mesurable (arrêt : {type(arret).__name__} : {arret})"
    retenus = [abs(x) for x in a + b if abs(x) > SEUIL_DE_SIGNE]
    return (f"{nom} : changements de signe (a) {changements_de_signe(a)}, (b) "
            f"{changements_de_signe(b)} ; a_t = " + " ".join(f"{x:+.3e}" for x in a)
            + " ; b_t = " + " ".join(f"{x:+.3e}" for x in b)
            + (f" ; min |x| retenu {min(retenus):.1e}" if retenus else " ; aucun terme retenu"))


@pytest.mark.parametrize("pi", POINTS_PI)
def test_i1_e3_alternance_etendue_apres_une_impulsion_de_depense(socle, pi, publier):
    """I1-e3 (fiche 4, alternance étendue ; source : critères de `macro`, partie J, `17c26c2`),
    critère recopié : « Choc : θ_G × 1,01 au seul pas 0 (tour 1) ; contrôle apparié. Grandeurs,
    sur les pas 1 à 12 (tours 2 à 13) : (a) a_t = ln p_t − ln p^c_t ; (b) b_t = (ln p_t −
    ln p_{t−1}) − (ln p^c_t − ln p^c_{t−1}). Changements de signe : comptés sur la suite des termes
    de |x| > 1e−12. Critère : au plus 2 changements de signe pour (a) et au plus 2 pour (b), à
    π* = 2 %. Publiés sans verdict : π* = 0 et 10 % ; λ_v et λ_IN × 2 ; ψ × 2. »

    p : indice des prix du pas (phase 5, u.m. par u.v.) ; a_t, b_t sans dimension (log), par pas,
    fenêtre pas 1 à 12. Verdict à π* = 2 %, calibration T1 ; variantes λ_v × 2, λ_IN × 2, les
    deux × 2 et ψ_ξ × 2 publiées à π* = 2 % seulement, sans verdict ; π* = 0 et 10 % publiés sans
    verdict à la calibration. Contrôle du banc (vacuité) : à la calibration, au moins un terme de
    |x| > 1e−12 en (a) et en (b), sinon « non mesurable » (échec à π* = 2 %)."""
    sentier = socle.sentier(pi)
    variantes = (_variantes_e3(socle, sentier) if pi == 0.02
                 else {"calibration": socle.parametres_du_sentier(sentier)})
    lignes, verdict = [], None
    for nom, tables in variantes.items():
        a, b, arret = alternance(socle, sentier, tables)
        lignes.append(_ligne_d_alternance(nom, a, b, arret))
        if nom == "calibration":
            verdict = (arret, a, b)
    arret, a, b = verdict
    # Contrôle du banc (vacuité) : sans terme retenu en (a) ou en (b), aucun changement de signe
    # n'est compté et le critère serait tenu sans choc.
    mesurable = (arret is None and any(abs(x) > SEUIL_DE_SIGNE for x in a)
                 and any(abs(x) > SEUIL_DE_SIGNE for x in b))
    tenu = (mesurable and changements_de_signe(a) <= CHANGEMENTS_ADMIS
            and changements_de_signe(b) <= CHANGEMENTS_ADMIS)
    if arret is None and not mesurable:
        tete = "NON MESURABLE (calibration : aucun terme de |x| > 1e−12 en (a) ou en (b))"
    elif pi == 0.02:
        tete = "verdict (calibration) : " + ("tenu" if tenu else "NON TENU")
    else:
        tete = "publié sans verdict (π* ≠ 2 %) : " + ("dans le critère" if tenu
                                                      else "hors du critère")
    if b is not None:
        negatif = next((t for t, x in zip(PAS_DE_L_ALTERNANCE, b) if x < -SEUIL_DE_SIGNE), None)
        lignes.append("calibration : premier terme négatif de b_t "
                      + ("à aucun pas" if negatif is None else f"au pas {negatif}"))
    publier(f"I1-e3, alternance étendue, θ_G × 1,01 au tour 1, π* = {100 * pi:g} % "
            f"({sc.ETIQUETTE} ; table T1 ; {SOURCE})", [
                tete + " ; seuil : au plus 2 changements de signe pour (a) et pour (b), pas 1 à 12, "
                "termes de |x| > 1e−12", *lignes])
    if pi == 0.02:
        assert arret is None, arret
        assert mesurable, ("aucun terme retenu", a, b)
        assert changements_de_signe(a) <= CHANGEMENTS_ADMIS, a
        assert changements_de_signe(b) <= CHANGEMENTS_ADMIS, b


# ==========================================================================
# Fiche 5 : I1-e4, persistance (condition 10 de `jeu`, P328) ; I1-e5, superneutralité C15
# ==========================================================================

FACTEUR_E4 = 1.01  # θ_G × 1,01 aux pas 0 à 11
PART_DES_TRANSFERTS = 0.01  # θ_Tr = 0,01 · θ_G aux pas 0 à 11, 0 ensuite
PAS_DU_CHOC_E4 = range(12)  # pas 0 à 11, tours 1 à 12
DELAI_DE_PERSISTANCE = 60  # pas, compté depuis le pic (P328)


def choc_de_transferts(part=PART_DES_TRANSFERTS, pas=PAS_DU_CHOC_E4):
    """Table modifiée : θ_Tr = `part` · θ_G aux pas `pas`, θ_Tr de la table (0 au sentier) aux
    autres (composition dans `tests/`, F1)."""
    def modifier(t, table):
        if t in pas:
            return varier(table, theta_Tr=part * table.theta_G)
        return table
    return modifier


def persistance(e):
    """Sur e_t, t ∈ [0 ; len(e)[ : (t_pic, pic, premier t > t_pic où |e_t| ≤ pic/2 ou None,
    max sur t ≥ t_pic + 60 de |e_t|/pic, ou None si la fenêtre est vide ou si pic = 0, aucune
    réponse) ; t_pic = premier pas où |e_t| est maximal (critère de I1-e4, P328)."""
    absolus = [abs(x) for x in e]
    pic = max(absolus)
    t_pic = absolus.index(pic)
    moitie = next((t for t in range(t_pic + 1, len(e)) if absolus[t] <= pic / 2.0), None)
    queue = absolus[t_pic + DELAI_DE_PERSISTANCE:]
    return t_pic, pic, moitie, (max(queue) / pic if queue and pic > 0.0 else None)


def test_persistance_sur_des_suites_synthetiques():
    """Relevé de I1-e4 sur des suites écrites à la main : premier pas du maximum de |e| retenu en
    cas d'égalité, signe ignoré ; fenêtre [t_pic + 60 ; fin] vide rendue None ; aucune réponse
    (pic = 0) rendue None, sans division par zéro."""
    e = [0.0, -2.0, 1.0, 2.0] + [0.5] * 70
    t_pic, pic, moitie, queue = persistance(e)
    assert (t_pic, pic, moitie) == (1, 2.0, 2) and queue == 0.25
    assert persistance([0.0] * 10 + [1.0] + [0.9] * 30)[3] is None
    assert persistance([1.0] + [0.6] * 59 + [0.4] * 20)[2:] == (60, 0.4)
    assert persistance([0.0] * 80)[1:] == (0.0, 1, None)


@pytest.fixture(scope="module")
def persistance_e4(socle):
    """π* → nom du choc → (relevé du choc, relevé du contrôle, arrêt du choc, arrêt du
    contrôle) : socle complet, 720 pas, contrôle apparié sans choc ; (G) θ_G × 1,01 aux pas 0 à
    11, (Tr) θ_Tr = 0,01 · θ_G aux pas 0 à 11. θ_G et θ_Tr lus contrôlés à chaque pas, à chaque π*
    (#326) : θ_Tr/θ_G = Tr^lev/G^visé."""
    rendus = {}
    for pi in POINTS_PI:
        sentier = socle.sentier(pi)
        c, arret_c = derouler_sans_arret(socle, sentier, NB_PAS)
        rendus[pi] = {}
        for nom, modifier in (("G", sc.choc_de_theta_G(FACTEUR_E4)), ("Tr", choc_de_transferts())):
            s, arret = derouler_sans_arret(socle, sentier, NB_PAS,
                                           bloc_9=sc.bloc_9_compose(modifier))
            sc.controler_theta_G(socle, sentier, socle.etat_initial(sentier), s.pas,
                                 lambda t, g=nom == "G": FACTEUR_E4 if g and t in PAS_DU_CHOC_E4 else 1.0)
            for p in s.pas:
                part = PART_DES_TRANSFERTS if nom == "Tr" and p["t"] in PAS_DU_CHOC_E4 else 0.0
                lue = p["variables"]["Tr_lev"] / p["variables"]["G_vise"]
                assert abs(lue - part) <= sc.SEUIL_D_INJECTION, ("θ_Tr non injecté", nom, p["t"], lue)
            rendus[pi][nom] = (s, c, arret, arret_c)
    return rendus


@pytest.mark.parametrize("choc", ["G", "Tr"])
@pytest.mark.parametrize("pi", POINTS_PI)
def test_i1_e4_persistance_comptee_depuis_le_pic(persistance_e4, pi, choc, publier):
    """I1-e4 (fiche 5, persistance, condition 10 de `jeu` ; P328 : comptée depuis le pic ; source :
    critères de `macro`, partie J, `17c26c2`), critère recopié : « Chocs : (G) θ_G × 1,01 aux pas
    0 à 11 ; (Tr) θ_Tr = 0,01 · θ_G aux pas 0 à 11, 0 ensuite (même impulsion nominale que G).
    Contrôle apparié ; 720 pas ; π* = 2 % (0 et 10 % sont publiés). Grandeur : e_t = y_t/y^c_t − 1
    (production en volume du pas). t_pic = premier pas où |e_t| est maximal sur [0 ; 719] ;
    pic = |e_{t_pic}|. Critère, pour chacun des deux chocs : |e_t| ≤ pic/2 pour tout
    t ∈ [t_pic + 60 ; 719]. Publiés : t_pic, premier pas où |e_t| ≤ pic/2, max sur t ≥ t_pic + 60
    de |e_t|/pic. »

    y : production en volume du pas (phase 4, u.v. par pas) ; e_t sans dimension, par pas, sur
    les 720 pas ; « premier pas où |e_t| ≤ pic/2 » compté après t_pic (premier t > t_pic,
    lecture validée par `macro`). Verdict à π* = 2 %, pour
    chaque choc ; 0 et 10 % publiés sans verdict. Fenêtre [t_pic + 60 ; 719] vide, aucune réponse
    (pic = 0) ou arrêt du choc ou du contrôle (chacun publié sur sa propre série) : « non
    mesurable », échec à π* = 2 %. Publié en contrôle du choc : Tr/Tr^lev au pas 0
    (plafond de E6) et Tr^lev du pas 0 rapporté à 0,01 G_vise du contrôle (impulsion nominale)."""
    s, c, arret, arret_c = persistance_e4[pi][choc]
    titre = (f"I1-e4, persistance, choc ({choc}) aux tours 1 à 12, π* = {100 * pi:g} % "
             f"({sc.ETIQUETTE} ; table T1 ; {SOURCE})")
    if arret is not None or arret_c is not None:
        publier(titre, ["NON MESURABLE : choc : " + _arret_publie(s, arret, NB_PAS)
                        + " ; contrôle : " + _arret_publie(c, arret_c, NB_PAS)])
        assert pi != 0.02, (arret, arret_c)
        return
    e = [p["variables"]["y"] / q["variables"]["y"] - 1.0 for p, q in zip(s.pas, c.pas,
                                                                        strict=True)]
    t_pic, pic, moitie, queue = persistance(e)
    # Fenêtre [t_pic + 60 ; 719] vide ou aucune réponse (pic = 0) : non mesurable, jamais « tenu ».
    tenu = queue is not None and queue <= 0.5
    if queue is None:
        tete = "NON MESURABLE (" + ("aucune réponse, pic = 0" if pic == 0.0 else
                                    f"fenêtre vide, t_pic = {t_pic}") + ")"
    elif pi == 0.02:
        tete = "verdict : " + ("tenu" if tenu else "NON TENU")
    else:
        tete = "publié sans verdict (π* ≠ 2 %) : " + ("dans le critère" if tenu
                                                      else "hors du critère")
    v0, v0c = s.pas[0]["variables"], c.pas[0]["variables"]
    # Choc (Tr) nul (Tr^lev = 0) : rapport sans objet, pour que « aucune réponse, pic = 0 » soit
    # publié au lieu d'une division par zéro.
    rapport_tr = (f"{v0['Tr'] / v0['Tr_lev']:.12f}" if choc == "Tr" and v0["Tr_lev"] != 0.0
                  else "sans objet (Tr^lev = 0)")
    impulsion = (f"Tr/Tr^lev au pas 0 = {rapport_tr} ; Tr^lev du pas 0/(0,01 "
                 f"G_vise du contrôle) = {v0['Tr_lev'] / (0.01 * v0c['G_vise']):.12f}"
                 if choc == "Tr" else
                 f"G_vise du pas 0/G_vise du contrôle − 1 = {v0['G_vise'] / v0c['G_vise'] - 1:+.12f}")
    publier(titre, [
        tete + " ; seuil : |e_t| ≤ pic/2 pour tout t ∈ [t_pic + 60 ; 719], e_t = y_t/y^c_t − 1",
        f"t_pic = {t_pic} ; pic = {pic:.6e} (e_t_pic = {e[t_pic]:+.6e}) ; premier pas où "
        f"|e_t| ≤ pic/2, compté après t_pic (t > t_pic) : " + (str(moitie) if moitie is not None else "aucun")
        + " ; max sur t ≥ t_pic + 60 de |e_t|/pic : "
        + (f"{queue:.6f}" if queue is not None else "sans objet (pic = 0)" if pic == 0.0
           else "fenêtre vide"),
        f"e_t aux pas 0, 11, 23, 59, 119, 359, 719 : "
        + " ; ".join(f"{e[t]:+.3e}" for t in (0, 11, 23, 59, 119, 359, 719)),
        "contrôle du choc : " + impulsion,
    ])
    if pi == 0.02:
        assert queue is not None, ("non mesurable", t_pic, pic)
        assert tenu, (t_pic, pic, queue)


SEUIL_E5 = 1e-3  # (max − min)/(valeur à 2 %), P331 (d), choix de conception déclaré


def allocations_de_la_resolution(socle, sentier):
    """Au pas 0 du socle complet depuis l'état initial résolu : V_H/(n_a Y_o) (années de Y_o) et
    C/Y_o (sans dimension), Y_o = YD − i_D D_H/n_a (u.m. par pas) ; YD = YD_0 écrit en phase 9,
    i_D et D_H d'ouverture du pas 0, C = ligne 1 exécutée au pas 0 ; V_H = D_H (B_H ≡ 0, contrôle
    du banc : `pytest.fail`, jamais pris pour l'échec attendu)."""
    initial = socle.etat_initial(sentier)
    if initial.B_H != 0.0:
        pytest.fail(f"banc de I1-e5 : B_H = {initial.B_H!r} ≠ 0, V_H = D_H ne tient pas")
    _, r = sc.derouler(socle, sentier, 1)
    p = r.pas[0]
    n_a = sc.N_A
    y_o = p["variables"]["YD_m1_suivant"] - initial.i_D * initial.D_H / n_a
    return {"V_H/(n_a Y_o)": initial.D_H / (n_a * y_o), "C/Y_o": p["1"] / y_o}


def allocations_du_script(e, n_a):
    """Mêmes grandeurs sur un état du script (`etat_stationnaire`) : V_H/(n_a Y_o), C/Y_o."""
    y_o = e["YD"] - e["i_D"] * e["V_H"] / n_a
    return {"V_H/(n_a Y_o)": e["V_H"] / (n_a * y_o), "C/Y_o": e["C"] / y_o}


def _etendue_relative(par_pi, cle):
    valeurs = [par_pi[pi][cle] for pi in POINTS_PI]
    return (max(valeurs) - min(valeurs)) / par_pi[0.02][cle]


CLES_E5 = ("V_H/(n_a Y_o)", "C/Y_o")
CAUSE_E5 = ("cause écrite dans la spécification (`sec:menages-stationnaire`, « Superneutralité ») "
            ": le ratio vaut ν_H/[1 + ν_H(n_a π^{*,pas} − i_D)], conversion linéaire de i_D (M22) "
            "contre conversion géométrique de π^{*,pas}, rattachée à #80")


@pytest.fixture(scope="module")
def resolution_e5(socle):
    """Mise en place de I1-e5, hors du test marqué (une erreur de banc y est une erreur, jamais
    l'échec attendu) : π* → allocations du moteur au pas 0, du script (sentier) et du script à
    r_neutre = r̄ du sentier à 2 % ; contrôle du banc : r̂*_0 = r̄ du sentier = r̄ à 2 % aux trois
    π* (attribution à r̄ sans objet à la résolution)."""
    es = socle.script()
    r_2 = socle.sentier(0.02).e["r_neutre"]
    moteur, script, attribution = {}, {}, {}
    for pi in POINTS_PI:
        sentier = socle.sentier(pi)
        r_hat = socle.etat_initial(sentier).r_hat_etoile
        if not r_hat == sentier.e["r_neutre"] == r_2:
            pytest.fail(f"banc de I1-e5 : r̂*_0 = {r_hat!r}, r̄ = {sentier.e['r_neutre']!r} à "
                        f"π* = {pi!r}, r̄ à 2 % = {r_2!r}")
        moteur[pi] = allocations_de_la_resolution(socle, sentier)
        script[pi] = allocations_du_script(sentier.e, sentier.par.n_a)
        attribution[pi] = allocations_du_script(es.etat_stationnaire(sentier.par, r_neutre=r_2),
                                                sentier.par.n_a)
    return r_2, moteur, script, attribution


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="#80 : superneutralité C15 non tenue sur la résolution (I1-e5, P331 (d)) ; étendue "
           "relative de V_H/(n_a Y_o) et de C/Y_o au-dessus de 1e−3 ; attribution à r̄ sans objet "
           "(r̂*_0 = r̄ = 0,01 aux trois π*) ; cause écrite (spécification, "
           "`sec:menages-stationnaire`) : conversion linéaire de i_D (M22) contre conversion "
           "géométrique de π^{*,pas}",
)
def test_i1_e5_superneutralite_des_allocations_de_la_resolution(resolution_e5, publier):
    """I1-e5 (fiche 5, superneutralité C15 ; seuil « fixé avec #49 » : 0,1 point adopté le
    04/10/2026 pour le critère 13 de la fiche 8 (report dans la fiche ménages : D4, #215) ;
    P331 (d) : 1e−3, choix de conception déclaré, critère distinct (décision du 29/11/2026) ;
    source : critères de `macro`, partie J, `17c26c2`),
    critère recopié : « Grandeurs, sur la résolution (pas 0) à π* ∈ {0 ; 2 % ; 10 %} :
    V_H/(n_a·Y_o) et C/Y_o, avec Y_o = YD − i_D·D_H/n_a et V_H = D_H (B_H ≡ 0). Critère :
    (max − min)/(valeur à 2 %) ≤ 1e−3 pour chacune des deux grandeurs. Si le critère n'est pas
    tenu : xfail(strict=True) avec #80 ; l'écart recalculé à r̄ tenu à sa valeur de 2 % (script,
    r_neutre) est publié comme attribution. »

    Grandeurs au pas 0 du moteur (`allocations_de_la_resolution`) ; V_H/(n_a Y_o) en années de
    Y_o, C/Y_o sans dimension ; étendue relative sur les trois π*, sans dimension. Publiés : les
    valeurs du moteur et celles du script (`etat_stationnaire`, sentier). Attribution **sans objet
    à la résolution** : r̂*_0 = r̄ = 0,01 aux trois π* (contrôlé par `resolution_e5`), d'où une
    attribution nulle par construction (étendue recalculée à r_neutre = 0,01 publiée, identique) ;
    la cause est écrite dans la spécification (`sec:menages-stationnaire`) : ratio ν_H/[1 + ν_H(n_a π^{*,pas} − i_D)],
    conversion linéaire de i_D (M22) contre conversion géométrique de π^{*,pas}, rattachée à #80.
    Seule une `AssertionError` du critère vaut échec attendu (`raises`) ; mise en place hors du
    test marqué."""
    r_2, moteur, script, attribution = resolution_e5
    etendues = {cle: _etendue_relative(moteur, cle) for cle in CLES_E5}
    tenu = all(x <= SEUIL_E5 for x in etendues.values())
    publier(f"I1-e5, superneutralité C15 sur la résolution (pas 0) ({sc.ETIQUETTE} ; table T1 ; "
            f"{SOURCE})", [
                "verdict : " + ("tenu" if tenu else "NON TENU (échec attendu strict, #80)")
                + " ; seuil : (max − min)/(valeur à 2 %) ≤ 1e−3 pour chaque grandeur (P331 (d))",
                *(f"{cle} (moteur, pas 0) : " + " / ".join(f"{moteur[pi][cle]:.9f}"
                                                         for pi in POINTS_PI)
                  + f" à π* = 0 / 2 / 10 % ; étendue relative {etendues[cle]:.4e} ; script : "
                  + " / ".join(f"{script[pi][cle]:.9f}" for pi in POINTS_PI)
                  + f" (étendue {_etendue_relative(script, cle):.4e})" for cle in CLES_E5),
                f"attribution à r̄ : sans objet à la résolution, r̂*_0 = r̄ = {r_2:g} aux trois π* "
                "(attribution nulle par construction ; étendue recalculée par le script à "
                f"r_neutre = {r_2:g} : "
                + " ; ".join(f"{cle} {_etendue_relative(attribution, cle):.4e}" for cle in CLES_E5)
                + ", identique) ; " + CAUSE_E5,
            ])
    for cle in CLES_E5:
        assert etendues[cle] <= SEUIL_E5, (cle, etendues[cle])

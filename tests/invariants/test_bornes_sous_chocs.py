"""Bornes sous chocs du socle complet (ligne 14 bis, J3-f2a ; PR #218) : #87 (rang 4).

**Banc commun** (critères écrits avant l'essai au rang 2 de la ligne 14 bis par `macro`, pilote,
`monnaie` consulté ; historique de la feuille de route, « Complément du rang 2 de la ligne 14
bis », « Convention et banc communs » ; décisions P358 et P371) : tour n = pas t = n − 1 ; socle
complet, blocs 2 à 9 réels (`socle.blocs_du_socle_complet()`), état initial résolu
(`socle.etat_initial`), tables `socle.parametres_du_sentier(socle.sentier(π*))` = T1 (n_a = 12,
ζ = 8, ν_G = 1,15, ν_F = 1/6 an, lv* = 0,4, τ_F = 0, θ_Tr = 0, θ_CB = 0) ; π* ∈ {0 ; 2 % ;
10 %}. Chocs par composition dans `tests/` (F1) : `bloc_9_compose` (méthode d'étape réelle sur
une table modifiée, sans copie de corps : aucun contrôle de fidélité au bit requis) et l'entrée
de scénario ς_B. Contrôle apparié : même banc sans choc. Arrêt (`ArretNoyau` ou `ArretMoteur`)
capté : pas atteint, champs de l'arrêt et publications sur la partie déroulée publiés avant
l'échec.

Module commun aux trois issues de mesure de la ligne 14 bis (#87, puis #210 et #154), qui
partagent ce banc et les aides de `bornes_sous_chocs.py` (fixture `bornes`) ;
`test_socle_complet.py` (près de 2 600 lignes) n'en reçoit pas une section de plus. Ses outils
(`derouler`, `ReleveParPhase`, `bloc_9_compose`, `choc_de_theta_G`, `postes_apres_chaque_phase`,
`_positions`, `_actif`) sont lus dans ce module, chargé par son chemin sous un autre nom
(précédent de `test_i1_fiches_2_a_5_et_9.py`) : ses tests ne sont collectés qu'une fois, depuis
leur propre fichier. Les critères ne se déplacent pas après observation.
"""

import importlib.util
import math
import sys
from pathlib import Path

import pytest

from nations.blocs import finances_publiques as bloc_9
from nations.moteur import registre
from nations.moteur.diagnostics import ArretMoteur
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.noyau.diagnostics import ArretNoyau, DefautComptable


def _socle_complet():
    """Module `test_socle_complet.py`, chargé par son chemin sous le nom
    `socle_complet_pour_bornes_sous_chocs` (`tests/` n'est pas un paquet) ; ses tests ne sont pas
    collectés ici : seuls ses outils sont lus, par attribut."""
    nom = "socle_complet_pour_bornes_sous_chocs"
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
PAS_DU_CHOC = range(12)  # pas 0 à 11, tours 1 à 12 ; retour à T1 au pas 12
SOURCE = ("critères de `macro`, historique de la feuille de route, complément du rang 2 de la "
          "ligne 14 bis ; P371")


def derouler_par_phase(socle, sentier, nb_pas, **options):
    """`sc.derouler` (socle complet) relevé par `ReleveParPhase`, l'arrêt du noyau ou du moteur
    rendu au lieu d'être levé : (relevé des pas déroulés, exception ou None)."""
    releve, arret = sc.ReleveParPhase(), None
    try:
        sc.derouler(socle, sentier, nb_pas, observateur=releve, **options)
    except (ArretNoyau, ArretMoteur) as e:
        arret = e
    return releve, arret


def pas_publies(pas):
    """Liste de pas publiée : « aucun », ou des intervalles d'entiers consécutifs « a à b » et des
    pas isolés, avec leur nombre."""
    if not pas:
        return "aucun"
    morceaux, debut = [], pas[0]
    for precedent, courant in zip(pas, [*pas[1:], None]):
        if courant != precedent + 1:
            morceaux.append(str(debut) if debut == precedent else f"{debut} à {precedent}")
            debut = courant
    return ", ".join(morceaux) + f" ({len(pas)} pas)"


def test_pas_publies_sur_des_listes_synthetiques():
    """Libellé des listes de pas sur des listes écrites à la main : vide, isolé, intervalle,
    mélange."""
    assert pas_publies([]) == "aucun"
    assert pas_publies([5]) == "5 (1 pas)"
    assert pas_publies([0, 1, 2]) == "0 à 2 (3 pas)"
    assert pas_publies([0, 1, 3, 7, 8, 9]) == "0 à 1, 3, 7 à 9 (6 pas)"


# ==========================================================================
# #87 (P358, P371) : dépôts des entreprises par phase, hors de l'état stationnaire
# ==========================================================================

EPSILON_87 = 1e-12  # ε de (ii), relatif à S^F d'ouverture (lecture nette, eq:noyau-caisse-nette)
SEUIL_DE_VALIDITE_87 = 1e-12  # |D_F^(4) − (D_F + ligne 18 − ligne 5)| ≤ 1e−12 S^F
SEUIL_D_INJECTION_87 = 1e-12  # |θ_G lu/θ_G déclaré − 1| à chaque pas (contrôle du banc)
# Scénario → (facteur de θ_G, ς_B) aux pas 0 à 11 ; T1 (facteur 1, ς_B = 0) ensuite.
SCENARIOS_87 = {
    "θ_G × 1,01": (1.01, 0.0),
    "θ_G × 1,05": (1.05, 0.0),
    "θ_G × 0,95 (demande autonome −5 %)": (0.95, 0.0),
    "ς_B = 0,5 (placement raté de moitié)": (1.0, 0.5),
    "θ_G × 2 (dépense doublée)": (2.0, 0.0),
}
# Famille de #195 (définie au § #154 des critères) : règles du noyau, et lignes qui portent une
# colonne de la banque centrale pour la porte ligne par ligne (`secteur = None`).
REGLES_DE_LA_FAMILLE_195 = ("eq:noyau-cloture-poste", "eq:noyau-variation-monnaie-centrale",
                            "eq:noyau-tolerance-cumulee", "eq:noyau-echelle-bilan")
LIGNES_DE_LA_BANQUE_CENTRALE = ("11c", "12", "13", "16", "19a-BC", "19b", "20", "21", "22")


def classer_l_arret(arret, s_cb):
    """Nature d'un arrêt pour les verdicts de #87 : « caisse des entreprises » (`DefautComptable`
    sur `eq:noyau-caisse-nette`, entreprises, D_F : « non tenu ») ; « famille de #195 »
    (`DefautComptable` sur une règle de `REGLES_DE_LA_FAMILLE_195`, échelle de l'arrêt égale au bit
    à `s_cb`, S^CB d'ouverture du pas de l'arrêt, secteur `banque_centrale`, ou aucun secteur et
    une ligne de `LIGNES_DE_LA_BANQUE_CENTRALE`) ; « autre » sinon (« non mesurable »)."""
    if type(arret) is not DefautComptable:
        return "autre"
    if (arret.regle, arret.secteur, arret.moyen) == ("eq:noyau-caisse-nette", "entreprises",
                                                      "D_F"):
        return "caisse des entreprises"
    if (arret.regle in REGLES_DE_LA_FAMILLE_195 and arret.echelle == s_cb
            and (arret.secteur == "banque_centrale"
                 or (arret.secteur is None and arret.ligne in LIGNES_DE_LA_BANQUE_CENTRALE))):
        return "famille de #195"
    return "autre"


def test_classer_l_arret_sur_des_arrets_fabriques():
    """Classement des arrêts de #87 sur des arrêts fabriqués (valeurs fabriquées, précédent de M3
    de `monnaie`, rang 2) : refus de caisse des entreprises ; famille de #195 par la banque
    centrale et par la porte ligne par ligne (`secteur = None`, ligne 20) ; échelle différente
    de S^CB au bit, autre secteur, autre ligne, autre règle ou arrêt du moteur : « autre »."""
    s_cb = 3.5
    caisse = DefautComptable("x", regle="eq:noyau-caisse-nette", secteur="entreprises",
                             moyen="D_F", residu=-1.0, echelle=7.0)
    assert classer_l_arret(caisse, s_cb) == "caisse des entreprises"
    menages = DefautComptable("x", regle="eq:noyau-caisse-nette", secteur="menages", moyen="D_H")
    assert classer_l_arret(menages, s_cb) == "autre"
    for regle in REGLES_DE_LA_FAMILLE_195:
        bc = DefautComptable("x", regle=regle, secteur="banque_centrale", residu=1.0,
                             echelle=s_cb)
        assert classer_l_arret(bc, s_cb) == "famille de #195"
        assert classer_l_arret(bc, math.nextafter(s_cb, 0.0)) == "autre"
    porte = DefautComptable("x", regle="eq:noyau-cloture-poste", secteur=None, ligne="20",
                            residu=1.0, echelle=s_cb)
    assert classer_l_arret(porte, s_cb) == "famille de #195"
    for autre in (
            DefautComptable("x", regle="eq:noyau-cloture-poste", secteur=None, ligne="5",
                            residu=1.0, echelle=s_cb),
            DefautComptable("x", regle="eq:noyau-cloture-poste", secteur="banque", residu=1.0,
                            echelle=s_cb),
            DefautComptable("x", regle="eq:noyau-reserves-cloture", secteur="banque_centrale",
                            residu=1.0, echelle=s_cb),
            ArretNoyau("x", regle="eq:noyau-cloture-poste", secteur="banque_centrale",
                       residu=1.0, echelle=s_cb),
            ArretMoteur("x")):
        assert classer_l_arret(autre, s_cb) == "autre", autre


def theta_G_lu(socle, sentier, ouverture, p):
    """θ_G lu par E1 au pas de `p` : G_vise/(P_{t−1}(1 + π^{∗,pas}_t) y^pot_t), membres recalculés
    sur l'ouverture du pas par les fonctions du bloc 9 (`depense_visee` à θ_G = 1,
    `production_potentielle`), P_{t−1} lu sur le registre d'ouverture (`registre.dernier_prix`),
    π^{∗,pas}_t sur les grandeurs du pas ; sans dimension."""
    y_pot = bloc_9.production_potentielle(
        ouverture.pr, socle.parametres_du_sentier(sentier).travail.U_eq, ouverture.N_pa)
    return p["variables"]["G_vise"] / bloc_9.depense_visee(
        registre.dernier_prix(ouverture.registre_prix), p["grandeurs"]["pi_etoile_pas"], 1.0,
        y_pot)


def controle_d_injection(socle, sentier, ouvertures, pas, facteur, part):
    """Contrôle du banc (vacuité, #213) sur les pas déroulés : θ_G lu par E1 égal à θ_G de T1 ×
    `facteur` aux pas 0 à 11 et à θ_G de T1 à partir du pas 12, à 1e−12 relatif ; ς_B lu (entrée
    du pas) égal à `part` aux pas 0 à 11 et à 0 ensuite, au bit. Rend (injecté, max |θ_G lu/θ_G
    déclaré − 1|, max |ς_B lu − ς_B déclaré|) ; injecté vaut None sans pas déroulé."""
    if not pas:
        return None, math.nan, math.nan
    theta_T1 = socle.parametres_du_sentier(sentier).finances_publiques.theta_G
    ecart_theta = max(abs(theta_G_lu(socle, sentier, o, p)
                          / (theta_T1 * (facteur if p["t"] in PAS_DU_CHOC else 1.0)) - 1.0)
                      for o, p in zip(ouvertures, pas, strict=True))
    ecart_part = max(abs(p["variables"]["varsigma_B"] - (part if p["t"] in PAS_DU_CHOC else 0.0))
                     for p in pas)
    return (ecart_theta <= SEUIL_D_INJECTION_87 and ecart_part == 0.0), ecart_theta, ecart_part


def mesures_87(bornes, initial, releve):
    """Grandeurs de #87 sur les pas déroulés d'un relevé `ReleveParPhase`, par pas t :
    D_F^(φ)_t, dépôts des entreprises à la clôture de chaque phase φ de `cat.PHASES`
    (`postes_apres_chaque_phase`, u.m.) ; S^F_t, échelle du bilan des entreprises à l'ouverture ;
    q1_t = D_F^(4)_t/D_F,t (D_F d'ouverture ; None, « sans objet », si D_F,t ≤ 0) ; m_t =
    min_φ D_F^(φ)_t/S^F_t et sa phase φ^min_t (première dans l'ordre des phases en cas
    d'égalité). Contrôles de validité de la reconstruction : phases reconstruites dans l'ordre de
    `cat.PHASES` (sinon le pas est sans mesure : q1_t, m_t et φ^min_t valent None) ; D_F^(9)_t
    égal au bit à D_F,t+1 ; |D_F^(4)_t − (D_F,t + ligne 18 − ligne 5)|/S^F_t ≤ 1e−12. Rend un
    dictionnaire de listes alignées sur les pas, plus les pas où le plancher de Div_F est actif
    (prédicat commun `bornes.pas_actifs`, P365), où le plafond de E1 est actif, où q1 est sans
    objet, les couples (t, φ, D_F^(φ)/S^F) sous 0 et les contrôles de validité ; aucune
    exception levée sur une trajectoire relevée."""
    ouvertures = ([initial] + [p["etat"] for p in releve.pas])[:len(releve.pas)]
    rendu = {"q1": [], "m": [], "phase_min": [], "sous_zero": [], "pas_9_invalides": [],
             "pas_phases_invalides": [], "q1_sans_objet": [], "ecart_4": 0.0}
    for o, p, clotures in zip(ouvertures, releve.pas, releve.clotures, strict=True):
        s_f = idt.echelle_bilan(sc._positions(o), "entreprises")
        postes = sc.postes_apres_chaque_phase(o, clotures)
        if [phase for phase, _ in postes] != list(cat.PHASES):
            rendu["pas_phases_invalides"].append(p["t"])
            rendu["q1"].append(None)
            rendu["m"].append(None)
            rendu["phase_min"].append(None)
            continue
        d_f = {phase: x["D_F"] for phase, x in postes}
        if d_f["9"] != p["etat"].D_F:
            rendu["pas_9_invalides"].append(p["t"])
        rendu["ecart_4"] = max(rendu["ecart_4"],
                               abs(d_f["4"] - (o.D_F + p["18"] - p["5"])) / s_f)
        if o.D_F > 0.0:
            rendu["q1"].append(d_f["4"] / o.D_F)
        else:
            rendu["q1"].append(None)
            rendu["q1_sans_objet"].append(p["t"])
        phase_min = min(cat.PHASES, key=lambda phase: d_f[phase])
        rendu["m"].append(d_f[phase_min] / s_f)
        rendu["phase_min"].append(phase_min)
        rendu["sous_zero"].extend((p["t"], phase, d_f[phase] / s_f) for phase in cat.PHASES
                                  if d_f[phase] < 0.0)
    rendu["ligne_14_nulle"] = bornes.pas_actifs(releve.pas)["plancher de Div_F (ligne 14 = 0)"]
    rendu["E1_actif"] = [p["t"] for p in releve.pas if sc._actif(p)]
    rendu["valide"] = (not rendu["pas_phases_invalides"] and not rendu["pas_9_invalides"]
                       and rendu["ecart_4"] <= SEUIL_DE_VALIDITE_87)
    return rendu


def _minimum(serie):
    """(indice, valeur) du premier minimum des termes non None de `serie`, ou (None, None)."""
    t = min((t for t, x in enumerate(serie) if x is not None), key=lambda t: serie[t],
            default=None)
    return t, (None if t is None else serie[t])


@pytest.fixture(scope="module")
def controles_87(socle):
    """π* → (état initial, relevé par phase, arrêt) du contrôle apparié de #87 : même banc sans
    choc, 720 pas."""
    rendus = {}
    for pi in POINTS_PI:
        sentier = socle.sentier(pi)
        releve, arret = derouler_par_phase(socle, sentier, NB_PAS)
        rendus[pi] = (socle.etat_initial(sentier), releve, arret)
    return rendus


def _arret_publie_87(releve, arret, s_cb, nature):
    if arret is None:
        return f"aucun arrêt du noyau ni du moteur sur {NB_PAS} pas"
    champs = ", ".join(f"{nom} {getattr(arret, nom)!r}" for nom in (
        "t", "phase", "regle", "secteur", "ligne", "terme", "moyen", "echelle", "etape", "bloc",
        "nom")
        if getattr(arret, nom, None) is not None)
    return (f"ARRÊT au pas {len(releve.pas)} sur {NB_PAS} ({nature}) : {type(arret).__name__} ; "
            f"{champs or 'aucun champ'} ; S^CB d'ouverture du pas de l'arrêt {s_cb!r} ; "
            f"message : {arret}")


@pytest.mark.parametrize("pi", POINTS_PI)
@pytest.mark.parametrize("scenario", SCENARIOS_87)
def test_87_depots_des_entreprises_par_phase_sous_chocs(socle, bornes, controles_87, scenario,
                                                       pi, publier):
    """#87 (P358, P371 ; source : critères de `macro`, historique de la feuille de route,
    complément du rang 2 de la ligne 14 bis, § « #87 (P358) »), critère recopié : « Critère, sur
    les 15 trajectoires : (i) 720 pas sans arrêt ; (ii) D_F^(φ)_t ≥ −ε S^F_t pour tout t et tout
    φ (ε = 1e−12, lecture nette de `eq:noyau-caisse-nette`) ; une valeur dans [−ε S^F ; 0[ est
    publiée comme poussière. »

    Scénarios (aux pas 0 à 11, puis T1 ; 720 pas ; trois π*) : θ_G × 1,01 ; θ_G × 1,05 ; θ_G ×
    0,95 (« demande autonome −5 % », lecture « A = θ_G ») ; ς_B = 0,5 ; θ_G × 2. Grandeurs
    (`mesures_87`) : D_F^(φ)_t (u.m.), phases 1 à 9 (8a, 8b, 8c comprises), reconstruites par
    `postes_apres_chaque_phase` avec leurs deux contrôles de validité ; q1_t = D_F^(4)_t/D_F,t,
    sans dimension, dénominateur D_F d'ouverture ; m_t = min_φ D_F^(φ)_t/S^F_t, S^F_t échelle du
    bilan des entreprises à l'ouverture ; fenêtre t ∈ [0 ; 719].

    Verdicts, dans cet ordre (le premier qui s'applique), sur la trajectoire choquée :
    1. « non mesurable (choc non injecté) » (contrôle du banc, #213 : `controle_d_injection`) ;
    2. « non tenu » sur un refus de caisse des entreprises (`DefautComptable` sur
       `eq:noyau-caisse-nette`, entreprises, D_F ; `classer_l_arret`) : arrêt de l'issue, aucun
       échec attendu écrit ;
    3. « non mesurable » si la reconstruction des postes par phase est invalide ;
    4. « non tenu » si (ii) est faux sans arrêt (D_F^(φ)_t < −ε S^F_t) ;
    5. « non mesurable » pour un arrêt de la famille de #195, nommé comme tel avec renvoi à #195 ;
    6. « non mesurable » pour un arrêt d'une autre nature ;
    7. « tenu » si (i) et (ii), qualifié « plancher de Div_F inactif, marge tenue par F3 » si la
       ligne 14 n'est nulle à aucun pas (prédicat commun `bornes.pas_actifs`, P365), « plancher
       actif » sinon, avec les pas.
    Le contrôle apparié ne sert qu'à min_t (q1_t − q1^c_t) et max_t |q1_t − q1^c_t|, publiés
    sans verdict : son arrêt, une reconstruction invalide ou un état initial différent ne
    changent pas le verdict ; ils sont publiés et les grandeurs relatives au contrôle passent
    « sans objet ».

    Publié sans verdict : min q1 (pas) ; min m (pas, phase) ; pas où φ^min ≠ 4 ; min_t (q1_t −
    q1^c_t) et son pas, q1^c du contrôle apparié, et max_t |q1_t − q1^c_t| et son pas (un
    scénario sans effet mesurable sur les entreprises, comme ς_B = 0,5 sur ce banc, s'y lit à
    l'ordre de l'arrondi : publication sans verdict, qui ne qualifie pas le verdict) ; pas où la
    ligne 14 est nulle ; pas où E1 est actif (G^plan < G^vise, prédicat `_actif` du critère 16) ;
    pas où q1 est sans objet (D_F,t ≤ 0). En cas d'arrêt, le pas atteint, les champs de l'arrêt et
    les publications sur la partie déroulée sont publiés avant l'échec ; aucune exception n'est
    levée avant `publier`."""
    facteur, part = SCENARIOS_87[scenario]
    sentier = socle.sentier(pi)
    initial_c, releve_c, arret_c = controles_87[pi]
    releve, arret = derouler_par_phase(
        socle, sentier, NB_PAS,
        bloc_9=None if facteur == 1.0 else sc.bloc_9_compose(sc.choc_de_theta_G(facteur)),
        varsigma_B=lambda t: part if t in PAS_DU_CHOC else 0.0)
    initial = socle.etat_initial(sentier)
    pas = releve.pas
    ouvertures = ([initial] + [p["etat"] for p in pas])[:len(pas)]
    injecte, ecart_theta, ecart_part = controle_d_injection(socle, sentier, ouvertures, pas,
                                                            facteur, part)
    mes = mesures_87(bornes, initial, releve)
    mes_c = mesures_87(bornes, initial_c, releve_c)
    # Contrôle apparié : sert aux seules grandeurs relatives au contrôle (sans verdict).
    if arret_c is not None:
        controle_sans_objet = f"sans objet (contrôle arrêté au pas {len(releve_c.pas)})"
    elif not mes_c["valide"]:
        controle_sans_objet = "sans objet (reconstruction du contrôle invalide)"
    elif initial != initial_c:
        controle_sans_objet = "sans objet (contrôle non apparié : état initial différent)"
    else:
        controle_sans_objet = None
    ouverture_de_l_arret = pas[-1]["etat"] if pas else initial
    s_cb = idt.echelle_bilan(sc._positions(ouverture_de_l_arret), "banque_centrale")
    nature = None if arret is None else classer_l_arret(arret, s_cb)
    poussiere = [(t, phase, x) for t, phase, x in mes["sous_zero"] if x >= -EPSILON_87]
    negatifs = [(t, phase, x) for t, phase, x in mes["sous_zero"] if x < -EPSILON_87]
    plancher = mes["ligne_14_nulle"]
    tenu = False
    if injecte is False:
        tete = "NON MESURABLE (choc non injecté)"
    elif nature == "caisse des entreprises":
        tete = ("NON TENU (refus de caisse des entreprises ; arrêt de l'issue : options (a) à (d) "
                "par `macro` et `monnaie`, bornées par P216, le mainteneur tranche)")
    elif not mes["valide"]:
        tete = "NON MESURABLE (reconstruction des postes par phase invalide)"
    elif negatifs:
        tete = ("NON TENU ((ii) faux : D_F^(φ) sous −ε S^F sans arrêt ; arrêt de l'issue : options "
                "(a) à (d) par `macro` et `monnaie`, bornées par P216, le mainteneur tranche)")
    elif nature == "famille de #195":
        tete = "NON MESURABLE (arrêt de la famille de #195 ; renvoi à #195)"
    elif arret is not None:
        tete = "NON MESURABLE (arrêt d'une autre nature ; rapport au mainteneur)"
    else:
        tenu = len(pas) == NB_PAS
        tete = ("tenu, " + ("plancher de Div_F inactif, marge tenue par F3" if not plancher
                            else f"plancher actif aux pas {pas_publies(plancher)}")
                if tenu else "NON MESURABLE (trajectoire incomplète sans arrêt)")
    n = len(pas)
    t_q1, q1_min = _minimum(mes["q1"])
    t_m, m_min = _minimum(mes["m"])
    if n and t_m is not None:
        commun = min(n, len(releve_c.pas))
        ecarts_q1 = [None if mes["q1"][t] is None or mes_c["q1"][t] is None
                     else mes["q1"][t] - mes_c["q1"][t] for t in range(commun)]
        t_e, e_min = _minimum(ecarts_q1)
        t_abs, abs_max = _minimum([None if x is None else -abs(x) for x in ecarts_q1])
        if controle_sans_objet is not None:
            ecart_publie = abs_publie = controle_sans_objet
        elif t_e is None:
            ecart_publie = abs_publie = "sans objet (aucun pas commun mesuré)"
        else:
            ecart_publie = f"{e_min:+.6e} (pas {t_e}, sur {commun} pas)"
            abs_publie = f"{-abs_max:.6e} (pas {t_abs})"
        q1_publie = ("sans objet à tout pas" if t_q1 is None
                     else f"{q1_min:.6f} (pas {t_q1})")
        mesures = [
            f"(ii) min_t m_t = min_t min_φ D_F^(φ)_t/S^F_t = {m_min:.6f} (pas {t_m}, "
            f"phase {mes['phase_min'][t_m]}) ; valeurs sous −ε S^F : "
            + (str(negatifs[:5]) if negatifs else "aucune") + " ; poussière dans [−ε S^F ; 0[ : "
            + (str(poussiere) if poussiere else "aucune"),
            "plancher de Div_F (ligne 14 = 0) aux pas : " + pas_publies(plancher),
            f"publié sans verdict : min q1 = {q1_publie} ; pas où "
            "φ^min ≠ 4 : " + pas_publies([t for t in range(n) if mes["phase_min"][t] not in
                                          ("4", None)])
            + f" ; min_t (q1_t − q1^c_t) = {ecart_publie} ; max_t |q1_t − q1^c_t| = {abs_publie} ; "
            "plafond de E1 actif (G^plan < G^vise) aux pas : " + pas_publies(mes["E1_actif"])
            + ("" if not mes["q1_sans_objet"] else " ; q1 sans objet (D_F,t ≤ 0) aux pas : "
               + pas_publies(mes["q1_sans_objet"])),
            f"contrôle du choc : max_t |θ_G lu/θ_G déclaré − 1| = {ecart_theta:.3e} (θ_G de T1 × "
            f"{facteur:g} aux pas 0 à 11, T1 ensuite) ; max_t |ς_B lu − ς_B déclaré| = "
            f"{ecart_part:g} (ς_B = {part:g} aux pas 0 à 11, 0 ensuite) ; sur {n} pas",
            "validité de la reconstruction : "
            + ("" if not mes["pas_phases_invalides"] else
               f"phases hors de l'ordre de cat.PHASES aux pas {mes['pas_phases_invalides']} ; ")
            + "D_F^(9)_t = D_F,t+1 au bit à chaque pas : "
            + ("oui" if not mes["pas_9_invalides"] else f"NON aux pas {mes['pas_9_invalides']}")
            + f" ; max_t |D_F^(4)_t − (D_F,t + ligne 18 − ligne 5)|/S^F_t = {mes['ecart_4']:.1e} "
            f"(seuil 1e−12) ; contrôle apparié : D_F^(9) au bit "
            + ("oui" if not mes_c["pas_9_invalides"] else "NON")
            + (" (phases hors d'ordre)" if mes_c["pas_phases_invalides"] else "")
            + f", écart de la phase 4 {mes_c['ecart_4']:.1e}"]
    elif n:
        mesures = ["aucun pas mesuré (reconstruction invalide à chaque pas) : grandeurs sans objet"]
    else:
        mesures = ["aucun pas déroulé : grandeurs sans objet"]
    _, q1_c_min = _minimum(mes_c["q1"])
    publier(f"#87, dépôts des entreprises par phase sous {scenario} aux tours 1 à 12, "
            f"π* = {100 * pi:g} % ({sc.ETIQUETTE} ; table T1 ; {NB_PAS} pas ; {SOURCE})", [
                "verdict : " + tete + " ; seuils : (i) aucun arrêt sur 720 pas, (ii) D_F^(φ)_t ≥ "
                "−1e−12 S^F_t à chaque pas et chaque phase",
                "(i) " + _arret_publie_87(releve, arret, s_cb, nature),
                *mesures,
                "contrôle apparié (sans choc) : " + _arret_publie_87(
                    releve_c, arret_c, math.nan, None if arret_c is None else "contrôle")
                + ("" if q1_c_min is None else f" ; min q1^c = {q1_c_min:.6f}")
                + ("" if initial == initial_c else " ; état initial différent de la trajectoire "
                   "choquée"),
                "ν_F,min à n_a ∈ {4 ; 12 ; 52} : publiée par le script d'état stationnaire (#84), "
                "hors de ce test"])
    assert injecte is not False, ("choc non injecté", ecart_theta, ecart_part)
    assert arret is None, f"{nature} : arrêt au pas {len(pas)} : {arret!r}"
    assert mes["valide"], (mes["pas_phases_invalides"], mes["pas_9_invalides"], mes["ecart_4"])
    assert not negatifs, negatifs[:5]
    assert tenu, (len(pas), tete)

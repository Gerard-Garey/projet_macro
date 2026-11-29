"""Bornes sous chocs du socle complet (ligne 14 bis, J3-f2a ; PR #218) : #87 (rang 4), #210
(rang 5).

**Banc commun** (critères écrits avant l'essai au rang 2 de la ligne 14 bis par `macro`, pilote,
`monnaie` consulté ; historique de la feuille de route, « Complément du rang 2 de la ligne 14
bis », « Convention et banc communs » ; décisions P358, P370 et P371) : tour n = pas t = n − 1 ;
socle complet, blocs 2 à 9 réels (`socle.blocs_du_socle_complet()`), état initial résolu
(`socle.etat_initial`), tables `socle.parametres_du_sentier(socle.sentier(π*))` = T1 (n_a = 12,
ζ = 8, ν_G = 1,15, ν_F = 1/6 an, lv* = 0,4, τ_F = 0, θ_Tr = 0, θ_CB = 0) ; π* ∈ {0 ; 2 % ;
10 %}. Chocs par composition dans `tests/` (F1) : `bloc_9_compose` (méthode d'étape réelle sur
une table modifiée, sans copie de corps : aucun contrôle de fidélité au bit requis) et l'entrée
de scénario ς_B ; pour #210 (P370), `bloc_6_compose`, composition nouvelle du bloc 6 sur le même
patron, contrôlée au bit contre le contrôle apparié sur 24 pas sous le modificateur identité.
Contrôle apparié : même banc sans choc. Arrêt (`ArretNoyau` ou `ArretMoteur`) capté : pas
atteint, champs de l'arrêt et publications sur la partie déroulée publiés avant l'échec.

Module commun aux trois issues de mesure de la ligne 14 bis (#87, puis #210 et #154), qui
partagent ce banc et les aides de `bornes_sous_chocs.py` (fixture `bornes`) ;
`test_socle_complet.py` (près de 2 600 lignes) n'en reçoit pas une section de plus. Ses outils
(`derouler`, `ReleveParPhase`, `bloc_9_compose`, `_VueAvecParametres`, `choc_de_theta_G`,
`postes_apres_chaque_phase`, `_positions`, `_actif`, et `ordo`, `PHASES`) sont lus dans ce
module, chargé par son chemin sous un autre nom (précédent de `test_i1_fiches_2_a_5_et_9.py`) :
ses tests ne sont collectés qu'une fois, depuis leur propre fichier. Les critères ne se
déplacent pas après observation.
"""

import dataclasses
import importlib.util
import math
import sys
from pathlib import Path

import pytest

from nations.blocs import finances_publiques as bloc_9
from nations.blocs import investissement as bloc_6
from nations.moteur import registre
from nations.moteur.conversions import TauxDeFlux, par_pas
from nations.moteur.diagnostics import ArretMoteur
from nations.moteur.parametres import varier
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


# ==========================================================================
# #210 (P370) : plus petit choc de la grille qui active le plancher de Div_F
# ==========================================================================

SOURCE_210 = ("critères de `macro`, historique de la feuille de route, complément du rang 2 de "
              "la ligne 14 bis ; P370")
FENETRE_210 = range(24)  # A(k, f*, π*) ⊂ [0 ; 23] (délai de 12 tours après la fin du choc)
SEUIL_D_INJECTION_210 = 1e-12  # τ_F : absolu (fraction) ; lv* et θ_G : relatif
NB_PAS_DE_LA_COMPOSITION = 24  # contrôle au bit de la composition du bloc 6 (x = 0)
CLE_DU_PLANCHER = "plancher de Div_F (ligne 14 = 0)"
# Famille → (libellé, tailles x dans l'ordre croissant), grille déclarée (P370).
FAMILLES_210 = {
    "I": ("impôt des entreprises, τ_F = x (bloc 9, E5)", (0.10, 0.25, 0.50, 0.75)),
    "L": ("désendettement visé des entreprises, lv* × (1 − x) (bloc 6, F1)",
          (0.01, 0.02, 0.05, 0.10)),
    "G": ("demande publique en baisse, θ_G × (1 − x) (bloc 9, E1)", (0.25, 0.50)),
}


def bloc_6_compose(modifier):
    """Bloc 6 réel dont chaque méthode d'étape lit la table `investissement` rendue par
    `modifier(t, table)` (t : pas d'ouverture) ; sous-classe sans attribut d'instance, même
    déclaration (composition nouvelle dans `tests/`, jamais un drapeau dans `src/`, F1 ; patron
    de `bloc_9_compose`). Contrôlée au bit contre le contrôle apparié sur 24 pas sous le
    modificateur identité (`test_210_composition_du_bloc_6_au_bit_sous_l_identite`)."""
    espace = {"__slots__": ()}
    for siege in bloc_6.Investissement.declaration.sieges:
        nom = f"phase_{siege.etape}"

        def methode(self, vue, _methode=getattr(bloc_6.Investissement, nom)):
            p = vue.parametres
            table = modifier(vue.ouverture.t, p.investissement)
            if table is not p.investissement:
                vue = sc._VueAvecParametres(vue, dataclasses.replace(p, investissement=table))
            _methode(self, vue)
        espace[nom] = methode
    return type("InvestissementCompose", (bloc_6.Investissement,), espace)()


def choc_de_lv_etoile(x):
    """Table modifiée du bloc 6 : lv* × (1 − x) aux pas 0 à 11 ; table T1 ensuite. Sous x = 0, la
    table rendue est une copie (`varier`), non l'objet T1 : la composition passe par la vue
    modifiée, ce que contrôle le test au bit."""
    def modifier(t, table):
        if t in PAS_DU_CHOC:
            return varier(table, lv_etoile=table.lv_etoile * (1.0 - x))
        return table
    return modifier


def choc_de_tau_F(x):
    """Table modifiée du bloc 9 : τ_F = x aux pas 0 à 11 ; table T1 (τ_F = 0) ensuite."""
    def modifier(t, table):
        return varier(table, tau_F=x) if t in PAS_DU_CHOC else table
    return modifier


def derouler_par_phase_sous_bloc_6(socle, sentier, nb_pas, bloc_6_choque):
    """Comme `derouler_par_phase`, le bloc 6 remplacé par `bloc_6_choque` (aucune entrée de
    scénario : ς_L = ς_B = 0, comme `sc.derouler` sans scénario) : (relevé, arrêt ou None)."""
    blocs = tuple(bloc_6_choque if b.declaration.radical == "investissement" else b
                  for b in socle.blocs_du_socle_complet())
    o = sc.ordo.assembler(sc.PHASES, blocs, socle.parametres_du_sentier(sentier),
                          socle.ENTREES_DU_SOCLE)
    releve, arret = sc.ReleveParPhase(), None
    etat = socle.etat_initial(sentier)
    try:
        for _ in range(nb_pas):
            etat = sc.ordo.executer_pas(etat, socle.entrees_du_tour(varsigma_L=0.0,
                                                                    varsigma_B=0.0), o, releve)
    except (ArretNoyau, ArretMoteur) as e:
        arret = e
    return releve, arret


def derouler_210(socle, sentier, famille, x):
    """Trajectoire de la famille `famille` à la taille `x` (720 pas, choc aux pas 0 à 11) :
    (relevé par phase, arrêt ou None)."""
    if famille == "L":
        return derouler_par_phase_sous_bloc_6(socle, sentier, NB_PAS,
                                              bloc_6_compose(choc_de_lv_etoile(x)))
    modifier = choc_de_tau_F(x) if famille == "I" else sc.choc_de_theta_G(1.0 - x)
    return derouler_par_phase(socle, sentier, NB_PAS, bloc_9=sc.bloc_9_compose(modifier))


def valeur_lue_210(socle, sentier, famille, o, p):
    """Valeur du paramètre choqué telle que le bloc la consomme au pas de `p` (ouverture `o`),
    ou None si elle n'est pas définie (base nulle) :
    - I : τ_F lu = T_F/Π^av, Π^av recalculée par E5 à τ_F = 1 sur les lignes 1 à 5 exécutées,
      δK/n_a, i_L L/n_a et i_D D̃_F/n_a de l'ouverture (comme le bloc 9) ; None si Π^av = 0 ;
    - L : lv* lu = (ΔL^d_t + L_t)/((1 − δ/n_a) K_t + I^plan_t) ; None si le dénominateur est nul ;
    - G : θ_G lu par E1 (`theta_G_lu`, comme au rang 4)."""
    if famille == "I":
        base = bloc_9.impot_des_entreprises(
            1.0, p["1"], p["2"], p["3"], p["4"], p["5"], p["grandeurs"]["delta_pas"] * o.K,
            par_pas(TauxDeFlux(o.i_L)) * o.L, par_pas(TauxDeFlux(o.i_D)), o.D_F)
        return None if base == 0.0 else p["variables"]["T_F"] / base
    if famille == "L":
        assiette = (1.0 - p["grandeurs"]["delta_pas"]) * o.K + p["variables"]["I_plan"]
        return None if assiette == 0.0 else (p["variables"]["Delta_L_d"] + o.L) / assiette
    return theta_G_lu(socle, sentier, o, p)


def valeur_declaree_210(tables, famille, x, t):
    """Valeur déclarée du paramètre choqué au pas t : valeur choquée aux pas 0 à 11, T1 ensuite."""
    choc = t in PAS_DU_CHOC
    if famille == "I":
        return x if choc else tables.finances_publiques.tau_F
    if famille == "L":
        return tables.investissement.lv_etoile * ((1.0 - x) if choc else 1.0)
    return tables.finances_publiques.theta_G * ((1.0 - x) if choc else 1.0)


def controle_d_injection_210(socle, sentier, famille, x, ouvertures, pas):
    """Contrôle d'injection (exigence de `macro`, rang 4 ; #213) à chaque pas déroulé, sur la valeur
    telle que le bloc la consomme (`valeur_lue_210`) : écart à la valeur déclarée, absolu pour
    τ_F, relatif pour lv* et θ_G, au plus `SEUIL_D_INJECTION_210`. Un pas à base nulle (valeur
    lue None) n'est pas contrôlable : publié, et refusé aux pas 0 et 12. Rend (injecté, écart
    max, valeurs lues aux pas 0 et 12, pas non contrôlables) ; injecté vaut None sans pas
    déroulé. Les valeurs lues ne portent que les pas 0 et 12 atteints (valeur None : base
    nulle) ; un pas absent n'est pas atteint (trajectoire arrêtée avant lui) : il n'est ni
    contrôlé ni refusé, et `publier_valeur_lue_210` le publie « pas non atteint ». Une
    trajectoire arrêtée avant le pas 12 n'a donc pas son retour à T1 contrôlé ; l'injecté rendu
    ne porte que sur les pas déroulés, et la garde « activation indéterminée » de `juger_210`
    juge ce cas."""
    if not pas:
        return None, math.nan, {}, []
    tables = socle.parametres_du_sentier(sentier)
    ecart, lues, sans_base = 0.0, {}, []
    for o, p in zip(ouvertures, pas, strict=True):
        lu = valeur_lue_210(socle, sentier, famille, o, p)
        if p["t"] in (0, 12):
            lues[p["t"]] = lu
        if lu is None:
            sans_base.append(p["t"])
            continue
        declare = valeur_declaree_210(tables, famille, x, p["t"])
        ecart = max(ecart, abs(lu - declare) if famille == "I" else abs(lu / declare - 1.0))
    injecte = ecart <= SEUIL_D_INJECTION_210 and not any(t in (0, 12) for t in sans_base)
    return injecte, ecart, lues, sans_base


def publier_valeur_lue_210(lues, t):
    """Valeur lue au pas t (0 ou 12) telle que publiée : « pas non atteint » si la trajectoire
    s'est arrêtée avant t (t absent de `lues`, `controle_d_injection_210`), « base nulle » si la
    valeur lue n'est pas définie (None), sa représentation exacte sinon."""
    if t not in lues:
        return "pas non atteint"
    return "base nulle" if lues[t] is None else repr(lues[t])


def test_publier_valeur_lue_210_distingue_pas_non_atteint_et_base_nulle():
    """Publication de la valeur lue (valeurs fabriquées) : pas atteint, base nulle, pas non
    atteint (trajectoire arrêtée avant le pas 12)."""
    lues = {0: 0.25, 12: None}
    assert publier_valeur_lue_210(lues, 0) == "0.25"
    assert publier_valeur_lue_210(lues, 12) == "base nulle"
    assert publier_valeur_lue_210({0: 0.25}, 12) == "pas non atteint"


def juger_210(bornes, essais):
    """Dimensionnement et verdict de #210 pour un couple (k, π*), sur `essais`, liste par taille
    croissante de dictionnaires {"x", "injecte" (True, False ou None sans pas déroulé), "A"
    (pas actifs du plancher, relevés), "nature" (classe de l'arrêt par `classer_l_arret`, ou
    None), "complet" (720 pas déroulés sans arrêt), "nb_pas" (pas déroulés)}. f* est le plus
    petit x tel que A ∩ [0 ; 11] ≠ ∅. Verdicts, dans cet ordre :
    1. « NON MESURABLE (choc non injecté) » si une taille au moins n'est pas injectée ;
    1 bis. garde du banc, hors des critères écrits : « NON MESURABLE (activation indéterminée) »
       si une taille inférieure à f* (toute taille, sans f*) s'est arrêtée avant le pas 12 sans
       plancher actif relevé ;
    2. « sans objet sur la grille déclarée » si aucun x n'active le plancher ;
    3. à f* : « NON MESURABLE, HORS DOMAINE DU SOCLE (P216) » sur un refus de caisse des
       entreprises ; « NON TENU » sur un arrêt d'une autre nature ou une trajectoire incomplète
       sans arrêt ; « NON TENU » si A(f*) n'est pas un intervalle d'entiers consécutifs inclus
       dans [0 ; 23] (`bornes.intervalle_dans_la_fenetre`) ; « tenu » sinon.
    `bornes` : module des aides génériques (fixture `bornes`). Rend (f* ou None, tête du
    verdict, verdict passant : « tenu » ou « sans objet »)."""
    non_injectes = [e["x"] for e in essais if e["injecte"] is False]
    if non_injectes:
        return None, f"NON MESURABLE (choc non injecté aux tailles {non_injectes})", False
    f_star = next((e for e in essais if any(t in PAS_DU_CHOC for t in e["A"])), None)
    # Garde du banc, hors des critères écrits : une taille sous f* (ou sans f*) arrêtée avant le
    # pas 12 sans activation relevée laisse son activation sur [0 ; 11] indéterminée.
    indetermines = [e["x"] for e in essais
                    if (f_star is None or e["x"] < f_star["x"]) and e["nb_pas"] < len(PAS_DU_CHOC)]
    if indetermines:
        return None, ("NON MESURABLE (activation indéterminée : arrêt avant le pas 12 sans "
                      f"plancher actif relevé, x = {indetermines})"), False
    if f_star is None:
        return None, "sans objet sur la grille déclarée", True
    if f_star["nature"] == "caisse des entreprises":
        return f_star["x"], ("NON MESURABLE, HORS DOMAINE DU SOCLE (P216) (refus de caisse des "
                             "entreprises à f*)"), False
    if f_star["nature"] is not None:
        return f_star["x"], ("NON TENU (arrêt à f* autre qu'un refus de caisse des entreprises : "
                             f"{f_star['nature']})"), False
    if not f_star["complet"]:
        return f_star["x"], "NON TENU (trajectoire incomplète sans arrêt à f*)", False
    if not bornes.intervalle_dans_la_fenetre(f_star["A"], FENETRE_210):
        return f_star["x"], ("NON TENU ((ii) faux : A(f*) n'est pas un intervalle d'entiers "
                             "consécutifs inclus dans [0 ; 23])"), False
    return f_star["x"], "tenu", True


def test_juger_210_sur_des_essais_fabriques(bornes):
    """Dimensionnement et verdicts de #210 sur des essais écrits à la main : f* est la plus petite
    taille active sur [0 ; 11], seule jugée (une taille plus grande non tenue ou arrêtée ne
    change pas le verdict) ; « sans objet » sans activation ; refus de caisse des entreprises à
    f* : hors domaine (P216) ; autre arrêt à f* : non tenu ; A(f*) troué ou débordant après 23 :
    non tenu ; choc non injecté : non mesurable, avant tout autre verdict ; arrêt avant le pas 12
    sans activation relevée : non mesurable (activation indéterminée)."""
    def essai(x, a, nature=None, injecte=True, n=NB_PAS):
        return {"x": x, "injecte": injecte, "A": a, "nature": nature, "complet": n == NB_PAS,
                "nb_pas": n}
    tenu = [essai(0.1, []), essai(0.2, [1, 2, 3]), essai(0.3, [1, 2, 30], "autre", n=31)]
    assert juger_210(bornes, tenu) == (0.2, "tenu", True)
    assert juger_210(bornes, [essai(0.1, []), essai(0.2, [30, 31])])[1:] == (
        "sans objet sur la grille déclarée", True)
    f, tete, passe = juger_210(bornes, [essai(0.1, [0], "caisse des entreprises", n=5)])
    assert (f, passe) == (0.1, False) and tete.startswith("NON MESURABLE, HORS DOMAINE")
    f, tete, passe = juger_210(bornes, [essai(0.1, [0], "famille de #195", n=5)])
    assert (f, passe) == (0.1, False) and tete.startswith("NON TENU (arrêt")
    for a in ([1, 3], [11, 24], [5, *range(20, 25)]):
        f, tete, passe = juger_210(bornes, [essai(0.1, a)])
        assert (f, passe) == (0.1, False) and tete.startswith("NON TENU ((ii)"), a
    f, tete, passe = juger_210(bornes, [essai(0.1, [1]), essai(0.2, [1], injecte=False)])
    assert (f, passe) == (None, False) and tete.startswith("NON MESURABLE (choc non injecté")
    assert juger_210(bornes, [essai(0.1, [], injecte=None, n=0), essai(0.2, [2])])[2] is False
    assert juger_210(bornes, [essai(0.1, [], "autre", n=26), essai(0.2, [2])]) == (
        0.2, "tenu", True)


def arrets_hors_f_star_210(essais, f_star):
    """Mention des arrêts hors f* d'une famille, pour la ligne « verdict : » de #210 (M1 de
    `audit`, rang 5) : « x = …, pas …, règle, secteur, moyen » par taille arrêtée autre que f*
    (`essais` porte "x", "nb_pas", "nature" et "arret", l'arrêt ou None ; `f_star` : taille ou
    None), séparés par « ; », ou « aucun ». Le pas est celui de l'arrêt (pas déroulés, comme
    `_arret_publie_87`) ; le type de l'arrêt précède ses champs, et un champ absent (un
    `ArretMoteur` ne porte ni règle, ni secteur, ni moyen) est publié None. Un arrêt classé « autre »
    sur `eq:noyau-caisse-nette`, secteur `etat`, porte le renvoi « (publié sans verdict ; famille
    de #219 selon `macro`, rang 5) » ; aucun autre arrêt ne porte de renvoi."""
    mentions = []
    for e in essais:
        if e["arret"] is None or e["x"] == f_star:
            continue
        regle, secteur, moyen = (getattr(e["arret"], nom, None)
                                 for nom in ("regle", "secteur", "moyen"))
        renvoi = (" (publié sans verdict ; famille de #219 selon `macro`, rang 5)"
                  if (e["nature"], regle, secteur) == ("autre", "eq:noyau-caisse-nette", "etat")
                  else "")
        mentions.append(f"x = {e['x']:g}, pas {e['nb_pas']}, {type(e['arret']).__name__}, "
                        f"{regle}, {secteur}, {moyen}" + renvoi)
    return " ; ".join(mentions) or "aucun"


def test_arrets_hors_f_star_210_sur_des_arrets_fabriques():
    """Mention des arrêts hors f* (arrêts fabriqués) : l'arrêt à f* et les tailles sans arrêt
    sont omis ; renvoi à #219 pour un arrêt « autre » de l'État sur `eq:noyau-caisse-nette`
    seulement ; « aucun » sans arrêt hors f* ; un `ArretMoteur` est nommé par son type."""
    etat = DefautComptable("x", regle="eq:noyau-caisse-nette", secteur="etat", moyen="M_G")
    menages = DefautComptable("x", regle="eq:noyau-caisse-nette", secteur="menages", moyen="D_H")
    def essai(x, arret, nature, n):
        return {"x": x, "arret": arret, "nature": nature, "nb_pas": n}
    essais = [essai(0.25, None, None, NB_PAS), essai(0.5, etat, "autre", 26)]
    assert arrets_hors_f_star_210(essais, None) == (
        "x = 0.5, pas 26, DefautComptable, eq:noyau-caisse-nette, etat, M_G (publié sans "
        "verdict ; famille de #219 selon `macro`, rang 5)")
    assert arrets_hors_f_star_210(essais, 0.5) == "aucun"
    assert arrets_hors_f_star_210([essai(0.1, menages, "autre", 3)], None) == (
        "x = 0.1, pas 3, DefautComptable, eq:noyau-caisse-nette, menages, D_H")
    assert arrets_hors_f_star_210([essai(0.1, etat, "famille de #195", 3)], None) == (
        "x = 0.1, pas 3, DefautComptable, eq:noyau-caisse-nette, etat, M_G")
    moteur = ArretMoteur("x", t=3, etape="2", bloc="investissement", nom="lv_etoile")
    assert arrets_hors_f_star_210([essai(0.3, moteur, "autre", 3)], None) == (
        "x = 0.3, pas 3, ArretMoteur, None, None, None")


def probance_210(bornes, initial, releve, arret, s_cb, nature, releve_c, famille):
    """Lignes de probance de #210 (P370) pour une trajectoire (k, x, π*), sur les pas déroulés,
    appariées pas à pas au contrôle `releve_c` : ensembles des pas actifs du plancher de Div_F
    et de D_F ≥ 0 ; min de la ligne 14 (u.m. par pas) et de son rapport au contrôle ; min de
    D_F/S^F de clôture (S^F échelle du bilan des entreprises de clôture) ; min de q1
    (`mesures_87`, lien avec #87) ; min de la ligne 18 ; arrêt éventuel ; famille L : ΔM =
    Δ(D_H + D_F) du pas 0 et ligne 15 du pas 0, face au contrôle. Aucune exception levée."""
    choc, controle = releve.pas, releve_c.pas
    n = len(choc)
    actifs = bornes.pas_actifs(choc)
    lignes = [f"{nom} : {bornes.ensemble_publie(a)}" for nom, a in actifs.items()]
    if n:
        commun = min(n, len(controle))
        t_14 = min(range(n), key=lambda t: choc[t]["14"])
        rapports = [None if controle[t]["14"] == 0.0 else choc[t]["14"] / controle[t]["14"]
                    for t in range(commun)]
        t_r, r_min = _minimum(rapports)
        d_f = [p["etat"].D_F / idt.echelle_bilan(sc._positions(p["etat"]), "entreprises")
               for p in choc]
        t_df, df_min = _minimum(d_f)
        t_q1, q1_min = _minimum(mesures_87(bornes, initial, releve)["q1"])
        t_18 = min(range(n), key=lambda t: choc[t]["18"])
        lignes += [
            f"ligne 14 (Div_F) : min {choc[t_14]['14']:.6e} u.m. par pas (pas {t_14}) ; min "
            "ligne 14/contrôle "
            + ("sans objet" if t_r is None else f"{r_min:.6f} (pas {t_r})"),
            f"D_F/S^F de clôture : min {df_min:.6f} (pas {t_df}) ; min q1 = D_F^(4)/D_F "
            + ("sans objet" if t_q1 is None else f"{q1_min:.6f} (pas {t_q1})")
            + f" ; ligne 18 (crédit servi) : min {choc[t_18]['18']:.6e} u.m. par pas (pas {t_18})"]
        if famille == "L":
            def delta_m(o, p):
                return (p["etat"].D_H + p["etat"].D_F) - (o.D_H + o.D_F)
            lignes.append(
                f"famille L, pas 0 : ΔM = Δ(D_H + D_F) = {delta_m(initial, choc[0]):.6e} u.m. "
                f"(contrôle {delta_m(initial, controle[0]):.6e}) ; ligne 15 (Div_Bk) "
                f"{choc[0]['15']:.6e} u.m. (contrôle {controle[0]['15']:.6e}) ; ligne 18 "
                f"{choc[0]['18']:.6e} (contrôle {controle[0]['18']:.6e})")
    else:
        lignes.append("aucun pas déroulé : grandeurs sans objet")
    lignes.append(_arret_publie_87(releve, arret, s_cb, nature))
    return lignes


@pytest.fixture(scope="module")
def composition_du_bloc_6(socle, controles_87):
    """π* → (fidèle, pas déroulés, pas différents, arrêt) : bloc 6 composé sous le modificateur
    identité (x = 0) contre le contrôle apparié sans composition (`controles_87`), au bit, sur
    les 24 premiers pas (montants, termes, variables, grandeurs et état de chaque pas, montants
    de chaque clôture ; comparaison par `repr`, exacte au bit, −0,0 compris)."""
    rendus = {}
    for pi in POINTS_PI:
        releve, arret = derouler_par_phase_sous_bloc_6(
            socle, socle.sentier(pi), NB_PAS_DE_LA_COMPOSITION,
            bloc_6_compose(choc_de_lv_etoile(0.0)))
        _, releve_c, _ = controles_87[pi]
        n = min(len(releve.pas), len(releve_c.pas), NB_PAS_DE_LA_COMPOSITION)
        differents = [t for t in range(n)
                      if repr(releve.pas[t]) != repr(releve_c.pas[t])
                      or repr(releve.clotures[t]) != repr(releve_c.clotures[t])]
        fidele = arret is None and n == NB_PAS_DE_LA_COMPOSITION and not differents
        rendus[pi] = (fidele, n, differents, arret)
    return rendus


@pytest.mark.parametrize("pi", POINTS_PI)
def test_210_composition_du_bloc_6_au_bit_sous_l_identite(socle, composition_du_bloc_6, pi,
                                                         publier):
    """Exigence de `macro` (rang 4) et convention du banc commun : la composition nouvelle du
    bloc 6 (`bloc_6_compose`, famille L de #210) est contrôlée au bit contre le contrôle apparié
    sans composition sur 24 pas, sous le modificateur identité (x = 0 : lv* × 1, table copiée
    par `varier`, donc lue par la vue modifiée). Sensibilité de la comparaison : sous x = 0,01,
    la demande de crédit du pas 0 diffère du contrôle."""
    fidele, n, differents, arret = composition_du_bloc_6[pi]
    sentier = socle.sentier(pi)
    t1 = socle.parametres_du_sentier(sentier).investissement
    copie = choc_de_lv_etoile(0.0)(0, t1)
    releve_x, _ = derouler_par_phase_sous_bloc_6(socle, sentier, 1,
                                                 bloc_6_compose(choc_de_lv_etoile(0.01)))
    releve_c, _ = derouler_par_phase(socle, sentier, 1)
    sensible = (len(releve_x.pas) == 1 and releve_x.pas[0]["variables"]["Delta_L_d"]
                != releve_c.pas[0]["variables"]["Delta_L_d"])
    publier(f"#210, composition du bloc 6 sous l'identité (x = 0), π* = {100 * pi:g} % "
            f"({sc.ETIQUETTE} ; table T1 ; {SOURCE_210})", [
                f"pas comparés au bit : {n} sur {NB_PAS_DE_LA_COMPOSITION} ; pas différents : "
                + pas_publies(differents) + " ; arrêt : " + ("aucun" if arret is None
                                                             else repr(arret)),
                (f"table copiée (objet distinct de T1) : {copie is not t1} ; égale à T1 : "
                 f"{copie == t1} ; sensibilité (x = 0,01, ΔL^d du pas 0 différent) : {sensible}"),
                "verdict : " + ("fidèle au bit" if fidele and sensible else "NON FIDÈLE")])
    assert copie is not t1 and copie == t1
    assert fidele, (n, differents, arret)
    assert sensible


@pytest.mark.parametrize("pi", POINTS_PI)
@pytest.mark.parametrize("famille", FAMILLES_210)
def test_210_plus_petit_choc_qui_active_le_plancher_de_div_f(socle, bornes, controles_87,
                                                             composition_du_bloc_6, famille, pi,
                                                             publier):
    """#210 (P370 ; source : critères de `macro`, historique de la feuille de route, complément
    du rang 2 de la ligne 14 bis, § « #210 : plus petit choc de la grille qui active le plancher
    de Div_F »), critères recopiés :
    - « Grandeurs : le plancher est actif au pas t si la ligne 14 exécutée vaut 0,0 exactement
      (prédicat `_pas_actifs` de #140) ; A(k, x, π*) est l'ensemble des pas actifs sur
      [0 ; 719]. D_F ≥ 0, active si D_F de clôture ≤ 0, est publiée. »
    - « Grille déclarée (choc aux pas 0 à 11, retour à T1 au pas 12, 720 pas, trois π*,
      contrôle apparié `banc` ; 30 trajectoires) : famille I, impôt des entreprises (bloc 9) :
      τ_F = x, x ∈ {0,10 ; 0,25 ; 0,50 ; 0,75} ; famille L, désendettement visé des entreprises
      (demande de crédit, F1 ; bloc 6, composition nouvelle dans `tests/`) : lv* × (1 − x),
      x ∈ {0,01 ; 0,02 ; 0,05 ; 0,10}. C'est un choc de demande. [...] ; famille G, demande
      publique en baisse : θ_G × (1 − x), x ∈ {0,25 ; 0,50}. »
    - « Dimensionnement : f*_k(π*) est le plus petit x de la famille k tel que
      A ∩ [0 ; 11] ≠ ∅. Toutes les tailles sont déroulées et publiées ; seul f* est jugé. »
    - « Critère, pour chaque couple (k, π*) qui a un f* : (i) 720 pas sans arrêt ; (ii)
      A(k, f*, π*) ⊂ [0 ; 23] et forme un intervalle d'entiers consécutifs. C'est le délai de 12
      tours après la fin du choc [...], avec le prédicat `_intervalle_dans_la_fenetre`. »
    - « Verdicts par (k, π*) : "tenu" : (i) et (ii) ; "non tenu" : (ii) faux, ou arrêt autre
      qu'un refus de caisse des entreprises ; "non mesurable, hors domaine du socle (P216)" :
      arrêt à f* par `DefautComptable` sur `eq:noyau-caisse-nette`, entreprises, D_F ; "sans
      objet sur la grille déclarée" : aucun x de la famille n'active le plancher. »
    - « Probance publiée, par (k, x, π*) : ensemble publié ; min de la ligne 14 et de son rapport
      au contrôle ; min de D_F/S^F de clôture ; min de q1 (lien avec #87) ; min de la ligne 18 ;
      arrêt éventuel (pas, phase, règle, secteur) ; pour la famille L, ΔM du pas 0 et ligne 15
      [...]. Contrôle d'injection : la table lue au pas 0 porte la valeur choquée, celle du pas
      12 la valeur T1. »

    Précisions du banc, déclarées au rang 5, non rencontrées (précisions prospectives de
    `macro`, Q2) : (a) garde « NON MESURABLE (activation indéterminée) » si une taille
    inférieure à f* (ou toute taille, sans f*) s'arrête avant le pas 12 sans activation
    relevée ; (b) famille entière « non mesurable » si une seule taille n'est pas injectée ou si
    la composition du bloc 6 n'est pas fidèle au bit.

    Prédicats communs (P365) : `bornes.pas_actifs(...)["plancher de Div_F (ligne 14 = 0)"]` et
    `bornes.intervalle_dans_la_fenetre(A, range(24))`. Contrôle d'injection (exigence de
    `macro`, rang 4 ; `controle_d_injection_210`) à chaque pas, sur la valeur telle que le bloc
    la consomme. Famille L : composition du bloc 6 contrôlée au bit (fixture
    `composition_du_bloc_6`) ; une composition non fidèle rend la famille « non mesurable ».
    Contrôle apparié : `controles_87` (même banc sans choc, 720 pas). Les ordres de grandeur à
    la main (R3) sont des hypothèses, non codées comme attentes.

    Verdicts, dans cet ordre : « NON MESURABLE (composition du bloc 6 non fidèle au bit) »
    (famille L) ; puis `juger_210`, dont la garde du banc hors des critères écrits : un arrêt
    avant le pas 12 sans activation relevée, à une taille inférieure à f* (ou sans f*), rend
    l'activation indéterminée (« NON MESURABLE (activation indéterminée) »). « non tenu » et
    « non mesurable » font échouer le test, « tenu » et « sans objet » passent. Toutes les
    tailles sont déroulées et publiées avant toute assertion ; aucune exception n'est levée
    avant `publier`."""
    libelle, tailles = FAMILLES_210[famille]
    sentier = socle.sentier(pi)
    initial_c, releve_c, arret_c = controles_87[pi]
    essais, publications = [], []
    for x in tailles:
        releve, arret = derouler_210(socle, sentier, famille, x)
        initial = socle.etat_initial(sentier)
        pas = releve.pas
        ouvertures = ([initial] + [p["etat"] for p in pas])[:len(pas)]
        injecte, ecart, lues, sans_base = controle_d_injection_210(socle, sentier, famille, x,
                                                                   ouvertures, pas)
        s_cb = idt.echelle_bilan(sc._positions(pas[-1]["etat"] if pas else initial),
                                 "banque_centrale")
        nature = None if arret is None else classer_l_arret(arret, s_cb)
        a = bornes.pas_actifs(pas)[CLE_DU_PLANCHER]
        essais.append({"x": x, "injecte": injecte, "A": a, "nature": nature, "arret": arret,
                       "complet": arret is None and len(pas) == NB_PAS, "nb_pas": len(pas)})
        publications.append([
            f"x = {x:g} : plancher actif sur [0 ; 11] : "
            + ("oui" if any(t in PAS_DU_CHOC for t in a) else "non")
            + " ; contrôle d'injection : valeur lue au pas 0 " + publier_valeur_lue_210(lues, 0)
            + ", au pas 12 " + publier_valeur_lue_210(lues, 12)
            + f" ; écart max {ecart:.3e} (seuil {SEUIL_D_INJECTION_210:g}) ; pas à base nulle : " + pas_publies(sans_base) + " ; "
            + {True: "injecté", False: "NON INJECTÉ", None: "sans pas déroulé"}[injecte],
            *probance_210(bornes, initial, releve, arret, s_cb, nature, releve_c, famille)])
    f_star, tete, passe = juger_210(bornes, essais)
    composition = None
    if famille == "L":
        fidele, n, differents, arret_compo = composition_du_bloc_6[pi]
        composition = (f"composition du bloc 6 sous l'identité : {n} pas comparés au bit, pas "
                       f"différents {pas_publies(differents)}, "
                       + ("fidèle" if fidele else f"NON FIDÈLE (arrêt : {arret_compo!r})"))
        if not fidele:
            tete, passe = "NON MESURABLE (composition du bloc 6 non fidèle au bit)", False
    publier(f"#210, plus petit choc qui active le plancher de Div_F, famille {famille} "
            f"({libelle}), π* = {100 * pi:g} % ({sc.ETIQUETTE} ; table T1 ; {NB_PAS} pas ; "
            f"choc aux pas 0 à 11, T1 ensuite ; {SOURCE_210})", [
                f"verdict : {tete} ; f*_{famille}(π* = {100 * pi:g} %) = "
                + ("aucun" if f_star is None else f"{f_star:g}")
                + " ; arrêts hors f* : " + arrets_hors_f_star_210(essais, f_star)
                + " ; seuils : (i) aucun arrêt sur 720 pas, (ii) A(f*) intervalle d'entiers "
                "consécutifs inclus dans [0 ; 23]",
                *(ligne for bloc in publications for ligne in bloc),
                "contrôle apparié (sans choc) : " + _arret_publie_87(
                    releve_c, arret_c, math.nan, None if arret_c is None else "contrôle")
                + " ; plancher de Div_F : " + bornes.ensemble_publie(
                    bornes.pas_actifs(releve_c.pas)[CLE_DU_PLANCHER])
                + ("" if initial_c == socle.etat_initial(sentier)
                   else " ; état initial différent de la trajectoire choquée"),
                *([] if composition is None else [composition])])
    assert passe, (famille, pi, f_star, tete)

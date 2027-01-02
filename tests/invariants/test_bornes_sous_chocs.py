"""Bornes sous chocs du socle complet (ligne 14 bis, J3-f2a ; PR #218) : #87 (rang 4), #210
(rang 5), #154 (rang 6).

**Banc commun** (critères écrits avant l'essai au rang 2 de la ligne 14 bis par `macro`, pilote,
`monnaie` consulté ; historique de la feuille de route, « Complément du rang 2 de la ligne 14
bis », « Convention et banc communs » ; décisions P358, P370 et P371) : tour n = pas t = n − 1 ;
socle complet, blocs 2 à 9 réels (`assemblage.blocs_du_socle_complet()`), état initial résolu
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
`test_socle_complet.py` (plus de 3 000 lignes) n'en reçoit pas une section de plus. Ses outils
(`derouler`, `ReleveParPhase`, `bloc_9_compose`, `_VueAvecParametres`, `choc_de_theta_G`,
`postes_apres_chaque_phase`, `_positions`, `_actif`, `FENETRE_DES_BORNES`) sont lus dans ce
module, chargé par son chemin sous un autre nom (précédent de `test_i1_fiches_2_a_5_et_9.py`) :
ses tests ne sont collectés qu'une fois, depuis leur propre fichier. Les critères ne se
déplacent pas après observation.
"""

import dataclasses
import functools
import importlib.util
import math
import sys
import traceback
from pathlib import Path
from types import SimpleNamespace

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
FENETRE_DES_BORNES = sc.FENETRE_DES_BORNES  # [0 ; 23], #210 (A) et #154 (A_E1, A_E6)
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


def test_pas_publies_sur_des_listes_synthetiques(bornes):
    """Libellé des listes de pas sur des listes écrites à la main : vide, isolé, intervalle,
    mélange ; de même pour `bornes.ensemble_publie` (un seul pas : jamais « a à a », #220)."""
    assert pas_publies([]) == "aucun"
    assert pas_publies([5]) == "5 (1 pas)"
    assert pas_publies([0, 1, 2]) == "0 à 2 (3 pas)"
    assert pas_publies([0, 1, 3, 7, 8, 9]) == "0 à 1, 3, 7 à 9 (6 pas)"
    assert bornes.ensemble_publie([]) == "actif à aucun pas"
    assert bornes.ensemble_publie([1]) == "actif au pas 1 (1 pas)"
    assert bornes.ensemble_publie([0, 1, 2]) == "actif aux pas 0 à 2 (3 pas)"
    assert bornes.ensemble_publie([0, 2]) == "actif aux pas [0, 2] (2 pas)"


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
LIGNES_DE_LA_BANQUE_CENTRALE = ("11c", "12", "13", "16", "19a-BC", "19b-ménages", "19b-banque",
                                "20", "21", "22")


def classer_l_arret(arret, s_cb):
    """Nature d'un arrêt pour les verdicts de #87 : « caisse des entreprises » (`DefautComptable`
    sur `eq:noyau-caisse-nette`, entreprises, D_F : « non tenu ») ; « famille de #195 »
    (`DefautComptable` sur une règle de `REGLES_DE_LA_FAMILLE_195`, échelle de l'arrêt égale au bit
    à `s_cb`, S^CB d'ouverture du pas de l'arrêt, secteur `banque_centrale`, ou aucun secteur et
    une ligne de `LIGNES_DE_LA_BANQUE_CENTRALE`) ; « autre » sinon (« non mesurable »).

    Note du 22/12/2026 (P612, qui tranche P419) : aucun arrêt de la « famille de #195 » n'est
    observé dans ces bancs depuis M35 (30/11/2026, ADR 0017 : identités du noyau jugées à
    ε (S + F)). La classe est maintenue comme classe de garde : un tel arrêt, s'il revenait,
    serait nommé."""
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


def test_lignes_de_la_banque_centrale_sont_des_identifiants_du_catalogue():
    """Chaque entrée de `LIGNES_DE_LA_BANQUE_CENTRALE` est un identifiant de ligne du catalogue
    (`cat.IDENTIFIANTS`, celui que rapporte la porte ligne par ligne ; réserve R1 de `macro`), et
    la liste est exactement celle des lignes dont un terme porte une colonne de la banque
    centrale (« une ligne qui porte une colonne de la banque centrale », critères de #154)."""
    inconnues = [ligne for ligne in LIGNES_DE_LA_BANQUE_CENTRALE if ligne not in cat.IDENTIFIANTS]
    assert not inconnues, inconnues
    assert len(set(LIGNES_DE_LA_BANQUE_CENTRALE)) == len(LIGNES_DE_LA_BANQUE_CENTRALE)
    colonnes_bc = {c for c, s in cat.SECTEUR_DE_COLONNE.items() if s == "banque_centrale"}
    portees = {ligne.identifiant for ligne in cat.LIGNES
               if any({t.colonne_plus, t.colonne_moins} & colonnes_bc for t in ligne.termes)}
    assert set(LIGNES_DE_LA_BANQUE_CENTRALE) == portees, portees


def theta_G_lu(socle, sentier, ouverture, p):
    """θ_G lu par E1 au pas de `p` : G_vise/(P_{t−1}(1 + π^{∗,pas}_t) y^pot_t), membres recalculés
    sur l'ouverture du pas par les fonctions du bloc 9 (`depense_visee` à θ_G = 1,
    `production_potentielle`), P_{t−1} lu sur le registre d'ouverture (`registre.dernier_prix`),
    π^{∗,pas}_t sur les grandeurs du pas ; sans dimension."""
    y_pot = bloc_9.production_potentielle(
        ouverture.pr, sentier.par.U_eq, ouverture.N_pa)  # U^eq : table alignée sur le sentier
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
        # Échelle nulle : écart nul s'il est nul, infini sinon (reconstruction invalide).
        ecart = abs(d_f["4"] - (o.D_F + p["18"] - p["5"]))
        rendu["ecart_4"] = max(rendu["ecart_4"],
                               _rapport(ecart, s_f, 0.0 if ecart == 0.0 else math.inf))
        if o.D_F > 0.0:
            rendu["q1"].append(d_f["4"] / o.D_F)
        else:
            rendu["q1"].append(None)
            rendu["q1_sans_objet"].append(p["t"])
        phase_min = min(cat.PHASES, key=lambda phase: d_f[phase])
        # Échelle nulle : m_t sans objet (None, ignoré par `_minimum`) ; un D_F^(φ) < 0 y
        # reste sous zéro (rapport −∞), sans exception.
        rendu["m"].append(_rapport(d_f[phase_min], s_f))
        rendu["phase_min"].append(phase_min)
        rendu["sous_zero"].extend((p["t"], phase, _rapport(d_f[phase], s_f, -math.inf))
                                  for phase in cat.PHASES if d_f[phase] < 0.0)
    rendu["ligne_14_nulle"] = bornes.pas_actifs(releve.pas)["plancher de Div_F (ligne 14 = 0)"]
    rendu["E1_actif"] = [p["t"] for p in releve.pas if sc._actif(p)]
    rendu["valide"] = (not rendu["pas_phases_invalides"] and not rendu["pas_9_invalides"]
                       and rendu["ecart_4"] <= SEUIL_DE_VALIDITE_87)
    return rendu


def _rapport(x, echelle, a_echelle_nulle=None):
    """x/échelle si l'échelle est strictement positive, `a_echelle_nulle` sinon (None, « sans
    objet », par défaut) : garde commune des échelles nulles de `mesures_87` et `probance_210`
    (une échelle de bilan est une somme de valeurs absolues ; NaN est exclu en amont, `EtatPays` le
    refuse)."""
    return x / echelle if echelle > 0.0 else a_echelle_nulle


def _minimum(serie):
    """(indice, valeur) du premier minimum des termes non None de `serie`, ou (None, None)."""
    t = min((t for t, x in enumerate(serie) if x is not None), key=lambda t: serie[t],
            default=None)
    return t, (None if t is None else serie[t])


def test_rapport_a_echelle_nulle_sans_objet_et_ignore_par_le_minimum():
    """Garde des échelles nulles de `mesures_87` et `probance_210` (valeurs fabriquées) : un
    rapport à une échelle nulle vaut None, sans exception, et `_minimum` l'ignore ; une série
    entièrement sans objet n'a pas de minimum."""
    assert _rapport(1.0, 0.0) is None
    assert _rapport(-1.0, 4.0) == -0.25
    assert (_rapport(-1.0, 0.0, -math.inf), _rapport(-1.0, 4.0, -math.inf)) == (-math.inf, -0.25)
    assert _minimum([_rapport(3.0, 4.0), _rapport(-5.0, 0.0), _rapport(1.0, 2.0)]) == (2, 0.5)
    assert _minimum([_rapport(1.0, 0.0)]) == (None, None)


def _pas_a_echelle_nulle(ligne_5_relevee):
    """(état d'ouverture aux postes tous nuls, relevé d'un pas) fabriqués : la ligne 5 exécutée en
    phase 4 vaut 1 u.m. et met D_F à −1 de la phase 4 à la clôture ; `ligne_5_relevee` : montant
    de la ligne 5 au relevé du pas (1 : reconstruction exacte ; autre : écart non nul)."""
    ouverture = SimpleNamespace(**dict.fromkeys(cat.NOMS_POSTES, 0.0))
    (terme,) = cat.LIGNE["5"].termes
    clotures = [(phase, (("5", ((terme.nom, 1.0),)),) if phase == "4" else ())
                for phase in cat.PHASES]
    (_, cloture) = sc.postes_apres_chaque_phase(ouverture, clotures)[-1]
    assert cloture["D_F"] == -1.0
    pas = {"t": 0, "5": ligne_5_relevee, "14": 1.0, "18": 0.0, "etat": SimpleNamespace(**cloture),
           "variables": {"G_plan": 1.0, "G_vise": 1.0}}
    return ouverture, SimpleNamespace(pas=[pas], clotures=[clotures])


def test_mesures_87_a_echelle_nulle_depots_negatifs_a_moins_l_infini(bornes):
    """Branche −∞ de `mesures_87` (valeurs fabriquées) : S^F_t = 0 et D_F^(φ) < 0 de la phase 4 à
    la phase 9 : rapport −∞ à chacune de ces phases, donc jugé négatif (ii), jamais poussière ;
    m_t et q1_t sans objet ; écart de reconstruction nul, 0 à l'échelle nulle : pas valide."""
    mes = mesures_87(bornes, *_pas_a_echelle_nulle(ligne_5_relevee=1.0))
    phases = cat.PHASES[cat.PHASES.index("4"):]
    assert mes["sous_zero"] == [(0, phase, -math.inf) for phase in phases]
    assert all(x < -EPSILON_87 for *_, x in mes["sous_zero"])
    assert (mes["m"], mes["q1"], mes["q1_sans_objet"]) == ([None], [None], [0])
    assert (mes["ecart_4"], mes["valide"]) == (0.0, True)


def test_mesures_87_a_echelle_nulle_ecart_de_reconstruction_infini(bornes):
    """Branche +∞ de `mesures_87` (valeurs fabriquées) : S^F_t = 0 et D_F^(4) différent de D_F +
    ligne 18 − ligne 5 : écart rapporté à l'échelle nulle infini, reconstruction invalide."""
    mes = mesures_87(bornes, *_pas_a_echelle_nulle(ligne_5_relevee=0.5))
    assert (mes["ecart_4"], mes["valide"]) == (math.inf, False)
    assert not mes["pas_9_invalides"] and not mes["pas_phases_invalides"]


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


def _arret_publie_87(releve, arret, s_cb, nature, nb_pas=NB_PAS):
    """Arrêt publié (pas atteint sur `nb_pas`, nature, type, champs non None, S^CB d'ouverture du
    pas de l'arrêt, message), ou « aucun arrêt » ; `nb_pas` : horizon (720 pour #87 et #210, 120
    pour #154)."""
    if arret is None:
        return f"aucun arrêt du noyau ni du moteur sur {nb_pas} pas"
    champs = ", ".join(f"{nom} {getattr(arret, nom)!r}" for nom in (
        "t", "phase", "regle", "secteur", "ligne", "terme", "moyen", "echelle", "etape", "bloc",
        "nom")
        if getattr(arret, nom, None) is not None)
    return (f"ARRÊT au pas {len(releve.pas)} sur {nb_pas} ({nature}) : {type(arret).__name__} ; "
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
            (f"contrôle du choc : max_t |θ_G lu/θ_G déclaré − 1| = {ecart_theta:.3e} (θ_G de T1 × "
             f"{facteur:g} aux pas 0 à 11, T1 ensuite) ; max_t |ς_B lu − ς_B déclaré| = "
             f"{ecart_part:g} (ς_B = {part:g} aux pas 0 à 11, 0 ensuite) ; sur {n} pas"),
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
                ("ν_F,min à n_a ∈ {4 ; 12 ; 52} : publiée par le script d'état stationnaire "
                 "(#84), hors de ce test")])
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
    def sous_la_table_modifiee(self, methode_reelle, vue):
        p = vue.parametres
        table = modifier(vue.ouverture.t, p.investissement)
        if table is not p.investissement:
            vue = sc._VueAvecParametres(vue, dataclasses.replace(p, investissement=table))
        methode_reelle(self, vue)
    espace = {"__slots__": ()}
    for siege in bloc_6.Investissement.declaration.sieges:
        nom = f"phase_{siege.etape}"
        espace[nom] = functools.partialmethod(sous_la_table_modifiee,
                                              getattr(bloc_6.Investissement, nom))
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


def derouler_210(socle, sentier, famille, x):
    """Trajectoire de la famille `famille` à la taille `x` (720 pas, choc aux pas 0 à 11) :
    (relevé par phase, arrêt ou None)."""
    if famille == "L":
        return derouler_par_phase(socle, sentier, NB_PAS,
                                  bloc_6=bloc_6_compose(choc_de_lv_etoile(x)))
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
    if not bornes.intervalle_dans_la_fenetre(f_star["A"], FENETRE_DES_BORNES):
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
    `ArretMoteur` ne porte ni règle, ni secteur, ni moyen) est publié None. Un arrêt classé
    « autre » sur `eq:noyau-caisse-nette`, secteur `etat`, porte le renvoi « (publié sans
    verdict ; famille de #219 selon `macro`, rang 5) » ; aucun autre arrêt ne porte de renvoi."""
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
        d_f = [_rapport(p["etat"].D_F, idt.echelle_bilan(sc._positions(p["etat"]), "entreprises"))
               for p in choc]
        t_df, df_min = _minimum(d_f)
        t_q1, q1_min = _minimum(mesures_87(bornes, initial, releve)["q1"])
        t_18 = min(range(n), key=lambda t: choc[t]["18"])
        lignes += [
            f"ligne 14 (Div_F) : min {choc[t_14]['14']:.6e} u.m. par pas (pas {t_14}) ; min "
            "ligne 14/contrôle "
            + ("sans objet" if t_r is None else f"{r_min:.6f} (pas {t_r})"),
            "D_F/S^F de clôture : min "
            + ("sans objet" if t_df is None else f"{df_min:.6f} (pas {t_df})")
            + " ; min q1 = D_F^(4)/D_F "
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
        releve, arret = derouler_par_phase(
            socle, socle.sentier(pi), NB_PAS_DE_LA_COMPOSITION,
            bloc_6=bloc_6_compose(choc_de_lv_etoile(0.0)))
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
    releve_x, _ = derouler_par_phase(socle, sentier, 1,
                                     bloc_6=bloc_6_compose(choc_de_lv_etoile(0.01)))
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
    `bornes.intervalle_dans_la_fenetre(A, FENETRE_DES_BORNES)`. Contrôle d'injection (exigence de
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
            + f" ; écart max {ecart:.3e} (seuil {SEUIL_D_INJECTION_210:g}) ; pas à base nulle : "
            + pas_publies(sans_base) + " ; "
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


# ==========================================================================
# #154 (P364, P368, P372) : plafond de E1, rationnement par E6 et levée sous un placement raté
# ==========================================================================

SOURCE_154 = ("critères de `macro`, historique de la feuille de route, complément du rang 2 de "
              "la ligne 14 bis ; P364, P368, P372")
NB_PAS_154 = 120  # fenêtre de 120 pas (au-delà, la dette explose sous θ_Tr permanent, M5)
ETA_154 = 1e-6  # η, relatif (à G^visé pour E1, à Tr^lev pour E6), déclaré
SEUIL_D_INJECTION_154 = 1e-12  # |θ_Tr lu − θ_Tr déclaré| (absolu, fraction) ; ς_B au bit
PAS_EN_REGARD_154 = (23, 59, 119)  # B/(n_a PIB) et y/y^c − 1 face au contrôle apparié
PAS_DU_CHOC_RESSERRE_154 = range(1, 13)  # [1 ; 12], règle resserrée du témoin (29/11/2026)
# Grille (P368) : (volet, θ_Tr composé à tous les pas, ς_B aux pas 0 à 11) ; θ_CB = 0 (T1).
CONFIGURATIONS_154 = (("volet 1", 0.0, 1.0), ("volet 1", 0.1, 1.0), ("volet 2", 0.2, 1.0),
                      ("volet 2", 0.3, 1.0), ("témoin probant de E6", 0.3, 0.95))
THETA_TR_DES_CONTROLES_154 = (0.0, 0.1, 0.2, 0.3)  # contrôles appariés : ς_B = 0


def _parametres_154():
    """Configurations × π*, sans marque : les échecs attendus stricts du volet 2 (renvoi à
    #195) sont retirés sous la règle de l'ADR 0017 (M35), le volet 2 étant jugé sur les
    critères réécrits avant l'essai (P396)."""
    return [pytest.param(volet, theta_Tr, part, pi,
                         id=f"{volet}-theta_Tr={theta_Tr:g}-varsigma_B={part:g}-pi={pi:g}")
            for volet, theta_Tr, part in CONFIGURATIONS_154 for pi in POINTS_PI]


def derouler_154(socle, sentier, theta_Tr, part):
    """Trajectoire de #154 : θ_Tr composé à tous les pas (`bloc_9_compose`, permanent), ς_B =
    `part` aux pas 0 à 11 et 0 ensuite, 120 pas : (relevé par phase, arrêt ou None)."""
    return derouler_par_phase(
        socle, sentier, NB_PAS_154,
        bloc_9=sc.bloc_9_compose(lambda t, table: varier(table, theta_Tr=theta_Tr)),
        varsigma_B=lambda t: part if t in PAS_DU_CHOC else 0.0)


def theta_Tr_lu(socle, sentier, ouverture, p):
    """θ_Tr lu par E6 au pas de `p` : Tr^lev/(P_{t−1}(1 + π^{∗,pas}_t) y^pot_t), membres
    recalculés sur l'ouverture du pas par les fonctions du bloc 9 (`transferts_vises` à
    θ_Tr = 1, `production_potentielle`), comme `theta_G_lu` ; sans dimension."""
    y_pot = bloc_9.production_potentielle(
        ouverture.pr, sentier.par.U_eq, ouverture.N_pa)  # U^eq : table alignée sur le sentier
    return p["variables"]["Tr_lev"] / bloc_9.transferts_vises(
        registre.dernier_prix(ouverture.registre_prix), p["grandeurs"]["pi_etoile_pas"], 1.0,
        y_pot)


def controle_d_injection_154(socle, sentier, ouvertures, pas, theta_Tr, part):
    """Contrôle d'injection à chaque pas déroulé (exigence de `macro` reconduite ; #213), sur les
    valeurs telles que consommées : θ_Tr lu par E6 (`theta_Tr_lu`) égal à `theta_Tr` à 1e−12
    près (absolu) à tous les pas ; ς_B lu (entrée du pas) égal à `part` aux pas 0 à 11 et à 0
    ensuite, au bit. Rend (injecté, max |θ_Tr lu − θ_Tr|, max |ς_B lu − ς_B déclaré|) ; injecté
    vaut None sans pas déroulé."""
    if not pas:
        return None, math.nan, math.nan
    ecart_theta = max(abs(theta_Tr_lu(socle, sentier, o, p) - theta_Tr)
                      for o, p in zip(ouvertures, pas, strict=True))
    ecart_part = max(abs(p["variables"]["varsigma_B"] - (part if p["t"] in PAS_DU_CHOC else 0.0))
                     for p in pas)
    return (ecart_theta <= SEUIL_D_INJECTION_154 and ecart_part == 0.0), ecart_theta, ecart_part


def plafonds_154(variables_par_pas):
    """Activité des plafonds sur une liste de (t, variables du pas) : A_E1 (G^visé − G^plan >
    η G^visé), A_E6 (Tr^lev − Tr > η Tr^lev), nombre de pas où l'écart est dans ]0 ; η] (à son
    échelle), E6 « sans objet » si Tr^lev = 0 à tout pas (vrai sans pas). Rend un dictionnaire."""
    rendu = {"A_E1": [], "A_E6": [], "sous_eta_E1": 0, "sous_eta_E6": 0}
    for t, v in variables_par_pas:
        for cle, vise, servi in (("E1", v["G_vise"], v["G_plan"]), ("E6", v["Tr_lev"], v["Tr"])):
            ecart = vise - servi
            if ecart > ETA_154 * vise:
                rendu[f"A_{cle}"].append(t)
            elif ecart > 0.0:
                rendu[f"sous_eta_{cle}"] += 1
    rendu["E6_sans_objet"] = all(v["Tr_lev"] == 0.0 for _, v in variables_par_pas)
    return rendu


def test_plafonds_154_sur_des_variables_fabriquees():
    """Seuil η relatif (valeurs fabriquées) : écart au-delà de η → actif ; dans ]0 ; η] → compté
    sous η, non actif ; nul → ni l'un ni l'autre ; E6 sans objet si Tr^lev = 0 à tout pas."""
    def v(g_vise, g_plan, tr_lev, tr):
        return {"G_vise": g_vise, "G_plan": g_plan, "Tr_lev": tr_lev, "Tr": tr}
    rendu = plafonds_154([(0, v(1.0, 1.0 - 2e-6, 2.0, 2.0 - 1e-6)),
                          (1, v(1.0, 1.0 - 5e-7, 2.0, 1.0)),
                          (2, v(1.0, 1.0, 2.0, 2.0))])
    assert (rendu["A_E1"], rendu["sous_eta_E1"]) == ([0], 1)
    assert (rendu["A_E6"], rendu["sous_eta_E6"]) == ([1], 1)
    assert not rendu["E6_sans_objet"]
    nul = plafonds_154([(0, v(1.0, 0.5, 0.0, 0.0)), (1, v(1.0, 1.0, 0.0, 0.0))])
    assert (nul["A_E1"], nul["A_E6"], nul["E6_sans_objet"]) == ([0], [], True)


def critere_12_154(initial, releve):
    """Critère 12 à chaque pas déroulé par `controler_le_critere_12` (formules exactes de G^plan
    et Tr, au bit) : (None, marges) s'il est tenu, (défaut publié, None) sinon ; l'assertion du
    contrôle est captée, aucune exception levée."""
    if not releve.pas:
        return "sans pas déroulé", None
    try:
        return None, sc.controler_le_critere_12(initial, releve)
    except AssertionError as e:
        ligne = traceback.extract_tb(e.__traceback__)[-1].lineno
        return (f"assertion de `controler_le_critere_12` (test_socle_complet.py, l. {ligne}) : "
                f"{str(e) or 'sans message'}"), None


def _min_publie(couples):
    """(t, valeur) du minimum d'une liste de (t, valeur ou None), ou None."""
    return min(((t, x) for t, x in couples if x is not None), key=lambda c: c[1], default=None)


def mesures_154(initial, releve):
    """Grandeurs de #154 publiées sans verdict, sur les pas déroulés (aucune exception levée) :
    - plafonds (`plafonds_154`) et parts maximales, (G^visé − G^plan)/G^visé et
      Tr_non_verses/Tr^lev (E13 ; pas où Tr^lev > 0) ;
    - Σ(G^visé − G^plan)/ΣG^visé et ΣTr_non_verses/ΣTr^lev sur [0 ; 23] (None si le dénominateur
      est nul) ;
    - min S^CB de fin de pas (échelle du bilan de la banque centrale à la clôture du pas, u.m.) ;
      min M^G/S^G (M^G et S^G de clôture du pas) ; min M^G/M^{G*} (M^G de clôture, M^{G*} de E8
      du pas) ;
    - volume cumulé d'adjudications non couvertes (redemandes comprises), Σ_{t∈[0;11]} ς_B (Em_t
      − ΔB^prim_CB,t)/B_0 (ΔB^prim_CB : ligne 19a-BC exécutée ; B_0 = B_H + B_Bk + B_CB de l'état
      initial ; ancien libellé « émission non placée », formule inchangée, précision 7) ;
    - aux pas 23, 59 et 119 : B/(n_a PIB), B d'ouverture du pas, PIB = lignes 1 à 4 exécutées du
      pas (convention de B16), et y du pas (u.vol.) ;
    - y_t de chaque pas (u.vol., `y` des variables du pas) et les pas où la borne N ≤ N^pa de T4
      (`eq:travail-emploi`) est active : N_t (N de clôture du pas) égal au bit à N^pa_t (N_pa
      d'ouverture du pas), précision 4."""
    pas = releve.pas
    ouvertures = ([initial] + [p["etat"] for p in pas])[:len(pas)]
    rendu = plafonds_154([(p["t"], p["variables"]) for p in pas])

    def ratio(a, b):
        return None if b == 0.0 else a / b
    v = [p["variables"] for p in pas]
    rendu["part_E1_max"] = _min_publie(
        (p["t"], None if x is None else -x)
        for p, x in zip(pas, (ratio(w["G_vise"] - w["G_plan"], w["G_vise"]) for w in v)))
    rendu["part_E6_max"] = _min_publie(
        (p["t"], None if x is None else -x)
        for p, x in zip(pas, (ratio(w["Tr_non_verses"], w["Tr_lev"]) for w in v)))
    fen = [w for p, w in zip(pas, v) if p["t"] in FENETRE_DES_BORNES]
    rendu["somme_E1"] = ratio(sum(w["G_vise"] - w["G_plan"] for w in fen),
                              sum(w["G_vise"] for w in fen))
    rendu["somme_E6"] = ratio(sum(w["Tr_non_verses"] for w in fen), sum(w["Tr_lev"] for w in fen))
    rendu["S_CB_min"] = _min_publie(
        (p["t"], idt.echelle_bilan(sc._positions(p["etat"]), "banque_centrale")) for p in pas)
    rendu["M_G_sur_S_G_min"] = _min_publie(
        (p["t"], ratio(p["etat"].M_G, idt.echelle_bilan(sc._positions(p["etat"]), "etat")))
        for p in pas)
    rendu["M_G_sur_M_G_etoile_min"] = _min_publie(
        (p["t"], ratio(p["etat"].M_G, p["variables"]["M_G_etoile"])) for p in pas)
    b_0 = initial.B_H + initial.B_Bk + initial.B_CB
    rendu["adjudications_non_couvertes"] = ratio(
        sum(p["variables"]["varsigma_B"] * (p["variables"]["Em"] - p["19a-BC"])
            for p in pas if p["t"] in PAS_DU_CHOC), b_0)
    rendu["en_regard"] = {
        p["t"]: (ratio(o.B_H + o.B_Bk + o.B_CB,
                       sc.N_A * (p["1"] + p["2"] + p["3"] + p["4"])), p["variables"]["y"])
        for o, p in zip(ouvertures, pas, strict=True) if p["t"] in PAS_EN_REGARD_154}
    rendu["y"] = {p["t"]: p["variables"]["y"] for p in pas}
    rendu["borne_N_pa"] = [p["t"] for o, p in zip(ouvertures, pas, strict=True)
                           if p["etat"].N == o.N_pa]
    return rendu


def effet_reel_154(mes, mes_c):
    """Effet réel sur [0 ; 23] face au contrôle apparié (précision 4, décision du 29/11/2026),
    sur les pas de [0 ; 23] déroulés dans l'essai et dans le contrôle : (pas communs,
    (t, min_t (y/y^c − 1)) ou None, Σ(y − y^c)/Σy^c ou None). Un pas où y^c = 0 est exclu du
    minimum (rapport non défini) ; aucune exception levée."""
    communs = [t for t in FENETRE_DES_BORNES if t in mes["y"] and t in mes_c["y"]]
    ecarts = [(t, mes["y"][t] / mes_c["y"][t] - 1.0) for t in communs if mes_c["y"][t] != 0.0]
    somme_c = sum(mes_c["y"][t] for t in communs)
    return (communs, _min_publie(ecarts),
            None if not communs or somme_c == 0.0
            else sum(mes["y"][t] - mes_c["y"][t] for t in communs) / somme_c)


def _en_regard_publie_154(t, mes, mes_c):
    """Ligne « pas t » face au contrôle apparié, pas t atteint dans les deux : B/(n_a PIB) et
    y/y^c − 1, « sans objet » si y^c = 0 (rapport non défini ; aucune exception levée). Précision
    4 : mention de la borne N ≤ N^pa quand y/y^c − 1 vaut 0 au bit et que la borne est active au
    pas t dans les deux."""
    (b, y), (b_c, y_c) = mes["en_regard"][t], mes_c["en_regard"][t]
    ecart = None if y_c == 0.0 else y / y_c - 1.0
    borne = (" (borne N ≤ N^pa active dans les deux)"
             if ecart == 0.0 and t in mes["borne_N_pa"] and t in mes_c["borne_N_pa"] else "")
    return (f"pas {t} : B/(n_a PIB) {_publie(b, '.6f')} (contrôle {_publie(b_c, '.6f')}), "
            f"y/y^c − 1 = {_publie(ecart, '+.6e')}{borne}")


def test_en_regard_publie_154_sans_objet_si_y_c_nul():
    """Ligne « pas t » face au contrôle apparié (valeurs fabriquées) : y^c = 0 publie « sans
    objet » sans exception ; un écart nul au bit porte la mention de la borne N ≤ N^pa si elle
    est active au pas t dans les deux, et seulement alors."""
    def mes(y, borne):
        return {"en_regard": {23: (0.5, y)}, "borne_N_pa": borne}
    assert _en_regard_publie_154(23, mes(1.0, [23]), mes(0.0, [23])) == (
        "pas 23 : B/(n_a PIB) 0.500000 (contrôle 0.500000), y/y^c − 1 = sans objet")
    assert _en_regard_publie_154(23, mes(2.0, [23]), mes(2.0, [23])).endswith(
        "y/y^c − 1 = +0.000000e+00 (borne N ≤ N^pa active dans les deux)")
    assert _en_regard_publie_154(23, mes(2.0, [23]), mes(2.0, [])).endswith(
        "y/y^c − 1 = +0.000000e+00")
    assert _en_regard_publie_154(23, mes(3.0, [23]), mes(2.0, [23])).endswith(
        "y/y^c − 1 = +5.000000e-01")


def juger_154(bornes, volet, essai, controle):
    """Verdict de #154 pour une configuration, sur des dictionnaires : `essai` {"injecte" (True,
    False ou None), "nb_pas", "arrete" (bool), "critere_12" (None si tenu, défaut sinon), "A_E1",
    "A_E6", "E6_sans_objet"} ; `controle` (contrôle apparié, même θ_Tr, ς_B = 0) {"nb_pas",
    "arrete", "A_E1", "A_E6"}. Ordre :
    1. « NON MESURABLE (choc non injecté) » (contrôle du banc, #213) ;
    2. « NON TENU » si (i) est faux (arrêt ou trajectoire incomplète), puis si (ii) est faux ;
    2 bis. garde du banc, hors des critères écrits (réserves m1 d'`audit` et R4 de `macro`) :
       « NON MESURABLE (contrôle apparié incomplet) » si le contrôle s'arrête avant 120 pas ((v)
       non évaluable) ; placée après (i) et (ii), qui ne lisent pas le contrôle ;
    3. (iii) pour E1, (iv) pour E6 (sauf « sans objet ») : non jugé si le plafond est actif dans
       le contrôle apparié à un pas de [24 ; 119] (v) ; sinon A ⊂ [0 ; 23] intervalle d'entiers
       consécutifs (`bornes.intervalle_dans_la_fenetre`), pas de début non jugé (P372) ; « tenu
       (A vide, non probant) » si A = ∅ (réserve R3) ; « NON TENU » si l'un des deux jugés est
       faux ;
    4. « NON MESURABLE : plafond actif sans placement raté » si l'un est non jugé par (v) ;
    5. volets 1 et 2 : « tenu » si A_E1 ≠ ∅, « tenu, non probant pour E1 » sinon ; témoin :
       « tenu, probant pour E6 » si A_E6 ∩ [0 ; 11] ≠ ∅, « tenu, non probant pour E6 » si
       A_E6 = ∅, « NON TENU » sinon.
    Témoin seulement, règle resserrée (correction prospective de `monnaie`, décision du
    29/11/2026) : étapes 1 à 4 identiques ; à l'étape 5, « probant pour E6 » si
    (A_E6 \\ A_E6^contrôle) ∩ [1 ; 12] ≠ ∅, le reste inchangé.
    Rend (tête du verdict, verdict passant, statuts {"E1", "E6"} de (iii) et (iv), verdict
    selon la règle resserrée (tête, passant), None hors du témoin)."""
    statuts = {"E1": "non évalué", "E6": "non évalué"}
    temoin = volet == "témoin probant de E6"

    def rendre(tete, passe, tete_r=None, passe_r=None):
        resserre = ((tete if tete_r is None else tete_r, passe if passe_r is None else passe_r)
                    if temoin else None)
        return tete, passe, statuts, resserre
    if essai["injecte"] is False:
        return rendre("NON MESURABLE (choc non injecté)", False)
    if essai["arrete"] or essai["nb_pas"] < NB_PAS_154:
        return rendre(f"NON TENU ((i) faux : arrêt ou trajectoire incomplète au pas "
                      f"{essai['nb_pas']} ; rapport au mainteneur)", False)
    if essai["critere_12"] is not None:
        return rendre(f"NON TENU ((ii) faux : {essai['critere_12']})", False)
    if controle["arrete"] or controle["nb_pas"] < NB_PAS_154:
        return rendre(f"NON MESURABLE (contrôle apparié incomplet : {controle['nb_pas']} pas ; "
                      "garde du banc, hors des critères écrits)", False)
    for cle in ("E1", "E6"):
        actifs_c = [t for t in controle[f"A_{cle}"] if t >= FENETRE_DES_BORNES[-1] + 1]
        if cle == "E6" and essai["E6_sans_objet"]:
            statuts[cle] = "sans objet"
        elif actifs_c:
            statuts[cle] = ("non jugé (v) : actif dans le contrôle apparié aux pas "
                            + pas_publies(actifs_c))
        elif not bornes.intervalle_dans_la_fenetre(essai[f"A_{cle}"], FENETRE_DES_BORNES):
            statuts[cle] = "non tenu"
        else:
            statuts[cle] = (f"tenu (A_{cle} vide, non probant)" if not essai[f"A_{cle}"]
                            else "tenu")
    if "non tenu" in statuts.values():
        return rendre("NON TENU ((iii) ou (iv) faux : A_E1 ou A_E6 hors de [0 ; 23] ou non "
                      "consécutif ; rapport au mainteneur)", False)
    non_juges = [cle for cle, s in statuts.items() if s.startswith("non jugé")]
    if non_juges:
        return rendre("NON MESURABLE : plafond actif sans placement raté ("
                      + ", ".join(non_juges) + ")", False)
    if not temoin:
        return rendre("tenu" if essai["A_E1"] else "tenu, non probant pour E1", True)

    def etape_5(probant):
        if probant:
            return "tenu, probant pour E6", True
        if not essai["A_E6"]:
            return "tenu, non probant pour E6", True
        return None
    ecrit = etape_5(any(t in PAS_DU_CHOC for t in essai["A_E6"])) or (
        "NON TENU (témoin : A_E6 non vide sans pas dans [0 ; 11])", False)
    resserre = etape_5(any(t in PAS_DU_CHOC_RESSERRE_154 for t in essai["A_E6"]
                           if t not in controle["A_E6"])) or (
        "NON TENU (témoin : A_E6 non vide sans pas de A_E6 \\ A_E6^contrôle dans [1 ; 12])",
        False)
    return rendre(*ecrit, *resserre)


def test_juger_154_sur_des_essais_fabriques(bornes):
    """Verdicts de #154 sur des essais écrits à la main : tenu, non probant pour E1, E6 sans
    objet ; pas de début non jugé (P372) ; A troué ou débordant : non tenu ; arrêt ou critère 12
    faux : non tenu, y compris face à un contrôle incomplet (garde placée après (i) et (ii)) ;
    (v) : non mesurable, un contrôle actif sur [0 ; 23] sans effet ; A vide : « tenu (A vide,
    non probant) » ; témoin probant, non probant, non tenu (A_E6 sur [12 ; 23] seulement) sous
    la règle écrite, et sous la règle resserrée ((A_E6 \\ A_E6^contrôle) ∩ [1 ; 12]) ; choc non
    injecté et contrôle incomplet : non mesurable."""
    def essai(a1, a6, sans_objet=False, **autres):
        return {"injecte": True, "nb_pas": NB_PAS_154, "arrete": False, "critere_12": None,
                "A_E1": a1, "A_E6": a6, "E6_sans_objet": sans_objet, **autres}

    def controle(a1=(), a6=(), **autres):
        return {"nb_pas": NB_PAS_154, "arrete": False, "A_E1": list(a1), "A_E6": list(a6),
                **autres}
    v1 = "volet 1"
    assert juger_154(bornes, v1, essai([1, 2, 3], [], True), controle())[:2] == ("tenu", True)
    tete, passe, statuts, resserre = juger_154(bornes, v1, essai([5, 6], [], True),
                                               controle([0, 1]))
    assert (tete, passe, statuts["E6"], resserre) == ("tenu", True, "sans objet", None)
    tete, passe, statuts, _ = juger_154(bornes, v1, essai([], []), controle())
    assert (tete, passe) == ("tenu, non probant pour E1", True)
    assert statuts == {"E1": "tenu (A_E1 vide, non probant)",
                       "E6": "tenu (A_E6 vide, non probant)"}
    for a in ([1, 3], [20, 24], [5, 30]):
        assert juger_154(bornes, v1, essai(a, []), controle())[0].startswith("NON TENU ((iii)")
    assert juger_154(bornes, v1, essai([1], [1, 25]), controle())[0].startswith("NON TENU ((iii)")
    assert juger_154(bornes, v1, essai([1], [], arrete=True, nb_pas=40),
                     controle())[0].startswith("NON TENU ((i)")
    assert juger_154(bornes, v1, essai([1], [], critere_12="x"),
                     controle())[0].startswith("NON TENU ((ii)")
    # Garde du contrôle incomplet après (i) et (ii) (m1 d'`audit`, R4 de `macro`).
    assert juger_154(bornes, v1, essai([1], [], arrete=True, nb_pas=40),
                     controle(arrete=True, nb_pas=3))[:2] == (
        ("NON TENU ((i) faux : arrêt ou trajectoire incomplète au pas 40 ; rapport au "
         "mainteneur)"), False)
    assert juger_154(bornes, v1, essai([1], [], critere_12="x"),
                     controle(arrete=True, nb_pas=3))[0].startswith("NON TENU ((ii)")
    tete, passe, statuts, _ = juger_154(bornes, v1, essai([1, 50], []), controle([50]))
    assert (tete, passe) == ("NON MESURABLE : plafond actif sans placement raté (E1)", False)
    assert statuts["E1"].startswith("non jugé (v)")
    t = "témoin probant de E6"
    assert juger_154(bornes, t, essai([], [3, 4]), controle())[1:] == (
        True, {"E1": "tenu (A_E1 vide, non probant)", "E6": "tenu"},
        ("tenu, probant pour E6", True))
    assert juger_154(bornes, t, essai([], [3, 4]), controle())[0] == "tenu, probant pour E6"
    assert juger_154(bornes, t, essai([], []), controle())[:2] == (
        "tenu, non probant pour E6", True)
    assert juger_154(bornes, t, essai([], []), controle())[3] == (
        "tenu, non probant pour E6", True)
    assert juger_154(bornes, t, essai([], [13]), controle())[:2] == (
        "NON TENU (témoin : A_E6 non vide sans pas dans [0 ; 11])", False)
    # Règle resserrée : le pas 0 seul, ou des pas aussi actifs dans le contrôle, ne suffisent
    # pas ; le pas 12 suffit (A_E6 \ A_E6^contrôle ∩ [1 ; 12]).
    tete, passe, _, resserre = juger_154(bornes, t, essai([], [0]), controle())
    assert (tete, passe) == ("tenu, probant pour E6", True)
    assert resserre[1] is False and resserre[0].startswith("NON TENU (témoin : A_E6 non vide")
    tete, passe, _, resserre = juger_154(bornes, t, essai([], [0, 1, 2]), controle(a6=[0, 1, 2]))
    assert (passe, resserre[1]) == (True, False)
    tete, passe, _, resserre = juger_154(bornes, t, essai([], [0, 1, 2]), controle(a6=[0, 1]))
    assert (passe, resserre) == (True, ("tenu, probant pour E6", True))
    tete, passe, _, resserre = juger_154(bornes, t, essai([], [12, 13]), controle())
    assert (passe, resserre) == (False, ("tenu, probant pour E6", True))
    assert juger_154(bornes, t, essai([], [1], arrete=True, nb_pas=5), controle())[3][1] is False
    assert juger_154(bornes, v1, essai([1], [], injecte=False), controle())[0].startswith(
        "NON MESURABLE (choc non injecté")
    assert juger_154(bornes, v1, essai([1], []), controle(arrete=True, nb_pas=3))[0].startswith(
        "NON MESURABLE (contrôle apparié incomplet")


@pytest.fixture(scope="module")
def controles_154(socle):
    """(θ_Tr, π*) → (état initial, relevé par phase, arrêt) des contrôles appariés de #154 : même
    banc, même θ_Tr composé à tous les pas, ς_B = 0, 120 pas."""
    rendus = {}
    for theta_Tr in THETA_TR_DES_CONTROLES_154:
        for pi in POINTS_PI:
            sentier = socle.sentier(pi)
            releve, arret = derouler_154(socle, sentier, theta_Tr, 0.0)
            rendus[theta_Tr, pi] = (socle.etat_initial(sentier), releve, arret)
    return rendus


def _publie(x, format_=".6e"):
    return "sans objet" if x is None else format(x, format_)


def _min_ou_max_publie(couple, signe=1.0, format_=".6e"):
    return "sans objet" if couple is None else f"{signe * couple[1]:{format_}} (pas {couple[0]})"


def _part_maximale_publiee(couple, aucun):
    """Part maximale (couple (t, −part) de `mesures_154`) : « 0, `aucun` » si elle est nulle
    (aucun pas où l'écart est positif ; réserve R3 de `macro`), valeur et pas sinon."""
    if couple is not None and couple[1] == 0.0:
        return f"0, {aucun}"
    return _min_ou_max_publie(couple, -1.0)


@pytest.mark.parametrize("volet, theta_Tr, part, pi", _parametres_154())
def test_154_plafond_de_E1_et_rationnement_par_E6_sous_un_placement_rate(
        socle, bornes, controles_154, volet, theta_Tr, part, pi, publier):
    """#154 (P364, P368, P372 ; source : critères de `macro`, historique de la feuille de route,
    complément du rang 2 de la ligne 14 bis, § « #154 (P364) : plafond de E1, rationnement par E6
    et levée sous un placement raté »), critères recopiés :
    - « Grandeurs (η = 1e−6, relatif, déclaré) : E1 est actif au pas t si G^visé_t − G^plan_t >
      η G^visé_t ; A_E1 ⊂ [0 ; 119] ; part plafonnée (G^visé − G^plan)/G^visé ; E6 rationne au
      pas t si Tr^lev_t − Tr_t > η Tr^lev_t ; A_E6 ; part non versée Tr_non_verses/Tr^lev (E13).
      E6 est « sans objet » si Tr^lev = 0 à tout pas (θ_Tr = 0) ; le nombre de pas où l'écart
      est dans ]0 ; η] est publié ; fenêtre : 120 pas. Au-delà, la dette explose sous θ_Tr
      permanent (M5). »
    - « Grille (θ_Tr composé à tous les pas, donc permanent ; θ_CB = 0 ; trois π*) : volet 1 :
      ς_B = 1 aux pas 0 à 11, θ_Tr ∈ {0 ; 0,1} ; volet 2 : ς_B = 1 aux pas 0 à 11, θ_Tr ∈
      {0,2 ; 0,3} ; témoin probant de E6 : ς_B = 0,95 aux pas 0 à 11, θ_Tr = 0,3 ; contrôles
      appariés : θ_Tr ∈ {0 ; 0,1 ; 0,2 ; 0,3}, ς_B = 0. »
    - « Critère commun : (i) 120 pas sans arrêt ; (ii) critère 12 tenu à chaque pas
      (`controler_le_critere_12` : postes après chaque phase, aucun découvert implicite, intérêts
      payés en entier ; G^plan = min(max(0 ; M^G) ; G^visé) et Tr = min(Tr^lev ; max(0 ; M^G +
      T_H − i_CB B/n_a − G^plan)), où i_CB B/n_a est la somme exécutée des lignes 11a à 11c,
      égale au bit à E7 : i_CB du tour (i_B ≡ i_CB, M33), converti au pas, sur l'encours
      d'ouverture B_H + B_Bk + B_CB ; M^G d'ouverture, T_H du tour ; au bit) ; (iii) A_E1 ⊂
      [0 ; 23], intervalle d'entiers consécutifs : levée au plus tard 12 tours après la fin du
      choc, sans réactivation sur [24 ; 119] (seuil reconduit du critère 16 (c) de la fiche 9).
      Le pas de début n'est pas jugé ; (iv) même règle pour A_E6, sauf si E6 est sans objet ;
      (v) si E1 (resp. E6) est actif dans le contrôle apparié (même θ_Tr, ς_B = 0) à un pas de
      [24 ; 119], (iii) (resp. (iv)) n'est pas jugé pour la configuration appariée. Le verdict
      correspondant est « non mesurable : plafond actif sans placement raté », avec les pas du
      contrôle publiés. Un contrôle actif sur [0 ; 23] est publié sans effet sur le verdict. »
    - « Verdicts : volet 1 : "tenu" si (i) à (iv) et A_E1 ≠ ∅ ; "tenu, non probant pour E1" si
      A_E1 = ∅ ; E6 "sans objet" à θ_Tr = 0, jugé par (iv) à 0,1 s'il rationne ; "non tenu"
      sinon, tout arrêt compris, avec rapport au mainteneur ; volet 2 : même critère, une marque
      `xfail(strict=True, raises=DefautComptable)` par configuration, renvoi à #195 ; aucune
      configuration retirée. Avant de relever l'arrêt, le test publie la partie déroulée. Il
      vérifie ensuite que l'arrêt est un `DefautComptable` de la famille de #195 : règle
      `eq:noyau-cloture-poste`, `eq:noyau-variation-monnaie-centrale`,
      `eq:noyau-tolerance-cumulee` ou `eq:noyau-echelle-bilan`, et échelle de l'arrêt
      (`echelle`) égale au bit à S^CB d'ouverture du pas de l'arrêt (`idt.echelle_bilan`). Le
      secteur rapporté est `banque_centrale`, sauf pour la porte ligne par ligne, qui ne rapporte
      aucun secteur et nomme la ligne (une ligne qui porte une colonne de la banque centrale :
      11c, 12, 13, 16, 19a-BC, 19b, 20, 21 ou 22). Le test publie la règle, le secteur, la
      ligne, le terme, l'échelle et S^CB. Sinon, il lève `AssertionError` : c'est un échec
      ordinaire, non masqué ; témoin : "tenu, probant pour E6" si (i) à (iv) et A_E6 ∩ [0 ; 11]
      ≠ ∅ ; "tenu, non probant pour E6" si A_E6 = ∅ ; "non tenu" sinon ; le verdict "retour" est
      limité au cas θ_Tr permanent (#219). Il s'entend au sens de (iii) et (iv), comme une levée
      des plafonds, et non comme un retour des ratios ; #154 reste ouverte, sauf visa exprès. »
    - « Publié sans verdict : |A_E1|, |A_E6|, parts maximales ; Σ(G^visé − G^plan)/ΣG^visé et
      ΣTr_non_verses/ΣTr^lev sur [0 ; 23] ; min S^CB de fin de pas ; min M^G/S^G ; émission non
      placée Σ_{t∈[0;11]} ς_B (Em_t − ΔB^prim_CB,t)/B_0 ; min M^G/M^{G*} ; (B_Bk/B ≡ 1 et
      B_CB/B ≡ 0 sur la grille, B_H ≡ 0 et θ_CB = 0 : non publiés) ; aux pas 23, 59 et 119,
      B/(n_a PIB) et y/y^c − 1, face au contrôle apparié au même θ_Tr, sans placement raté. »

    Critères du volet 2 réécrits sous M35 (P396 ; feuille de route, § 1), approuvés le
    30/11/2026 avant l'essai, pour un noyau qui ne s'arrête plus (ADR 0017) ; ils remplacent,
    pour le volet 2, la marque `xfail` stricte et le garde-fou de famille ci-dessus :
    - « grille P368 (θ_Tr ∈ {0,2 ; 0,3} tenu à tous les pas, ς_B = 1 aux pas 0 à 11, θ_CB = 0,
      trois π*, 120 pas) ; (i) aucun arrêt sur 120 pas, toutes natures (un arrêt non arrondi
      est une condition d'arrêt, fait versé à #219) ; (ii) critère 12 tenu ; (iii) A_E1, A_E6
      ⊂ [0 ; 23], consécutifs (fenêtre de P364 et P372, inchangée) ; contrôle (v) apparié et
      étape 5 de `juger_154` inchangés ; (iv) publiés sans verdict : part maximale
      (G^visé − G^plan)/G^visé et son pas ; part maximale Tr_non_versés/Tr^lev ; Σ des parts
      sur [0 ; 23] ; minimum de S^CB de fin de pas (u.m.) ; minimum de M^G/S^G de clôture ;
      B/(n_a PIB) aux pas 23, 59 et 119. »
    Le volet 2 est donc jugé par `juger_154`, comme le volet 1 ; tout arrêt y rend (i) faux.

    Précisions décidées par le mainteneur le 29/11/2026, prospectives (après le visa du verdict
    de #154 ; les critères recopiés ci-dessus ne changent pas, l'ancienne publication reste ;
    numérotation de la reprise du rang 6, réserves de forme 1 à 3, précisions 4 à 7) :
    4. effet réel sur [0 ; 23] (`macro`) : publier en plus, par configuration,
       min_{t∈[0;23]}(y/y^c − 1) avec son pas, Σ_{[0;23]}(y − y^c)/Σy^c, les pas où la borne
       N ≤ N^pa de T4 (`eq:travail-emploi`) est active dans l'essai et dans le contrôle (N =
       N de clôture du pas égal au bit à N_pa d'ouverture, lu sur les états), et, à côté de
       chaque y/y^c − 1 publié aux pas 23, 59 et 119 qui vaut 0 au bit, la mention « (borne
       N ≤ N^pa active dans les deux) » si c'est le cas ;
    5. A \\ A^contrôle (`macro`) : publier, pour E1 et E6, l'ensemble des pas actifs dans l'essai
       et non dans le contrôle apparié ;
    6. critère du témoin resserré (`monnaie`, correction prospective) : en plus du verdict selon
       le critère écrit, publié et jugé tel quel, publier et juger le verdict selon la règle
       resserrée « probant pour E6 si (A_E6 \\ A_E6^contrôle) ∩ [1 ; 12] ≠ ∅ », le reste du
       critère inchangé ; le test du témoin échoue si l'un des deux verdicts n'est pas tenu ;
    7. libellé (`monnaie`) : la grandeur publiée « émission non placée » s'appelle « volume
       cumulé d'adjudications non couvertes (redemandes comprises) », formule inchangée.

    Mise en œuvre : `derouler_154` (θ_Tr par `bloc_9_compose`, ς_B par l'entrée de scénario) ;
    contrôle d'injection à chaque pas, ς_B et θ_Tr tels que consommés
    (`controle_d_injection_154`, exigence de `macro` reconduite) ; (ii) par `critere_12_154`
    (assertion captée) ; verdict par `juger_154`, dont deux gardes du banc hors des critères
    écrits (choc non injecté, contrôle apparié incomplet), pour les trois volets (P396 pour le
    volet 2) ; la nature d'un arrêt éventuel (`classer_l_arret`) est publiée avec lui. Tout est
    publié avant toute exception."""
    sentier = socle.sentier(pi)
    initial = socle.etat_initial(sentier)
    releve, arret = derouler_154(socle, sentier, theta_Tr, part)
    pas = releve.pas
    ouvertures = ([initial] + [p["etat"] for p in pas])[:len(pas)]
    injecte, ecart_theta, ecart_part = controle_d_injection_154(socle, sentier, ouvertures, pas,
                                                                theta_Tr, part)
    defaut_12, marges = critere_12_154(initial, releve)
    mes = mesures_154(initial, releve)
    initial_c, releve_c, arret_c = controles_154[theta_Tr, pi]
    mes_c = mesures_154(initial_c, releve_c)
    s_cb = idt.echelle_bilan(sc._positions(pas[-1]["etat"] if pas else initial),
                             "banque_centrale")
    nature = None if arret is None else classer_l_arret(arret, s_cb)
    tete, passe, statuts, resserre = juger_154(
        bornes, volet,
        {"injecte": injecte, "nb_pas": len(pas), "arrete": arret is not None,
         "critere_12": defaut_12, "A_E1": mes["A_E1"], "A_E6": mes["A_E6"],
         "E6_sans_objet": mes["E6_sans_objet"]},
        {"nb_pas": len(releve_c.pas), "arrete": arret_c is not None, "A_E1": mes_c["A_E1"],
         "A_E6": mes_c["A_E6"]})
    en_regard = []
    for t in PAS_EN_REGARD_154:
        if t not in mes["en_regard"] or t not in mes_c["en_regard"]:
            en_regard.append(f"pas {t} : pas non atteint")
            continue
        en_regard.append(_en_regard_publie_154(t, mes, mes_c))
    communs, ecart_y_min, somme_y = effet_reel_154(mes, mes_c)
    hors_controle = {cle: [t for t in mes[f"A_{cle}"] if t not in mes_c[f"A_{cle}"]]
                     for cle in ("E1", "E6")}
    lignes = [
        (f"verdict : {tete} ; (iii) E1 : {statuts['E1']} ; (iv) E6 : {statuts['E6']} ; seuils : "
         "(i) aucun arrêt sur 120 pas, (ii) critère 12 à chaque pas, (iii)/(iv) A ⊂ [0 ; 23] "
         "intervalle d'entiers consécutifs (pas de début non jugé), η = 1e−6 relatif"),
        *([] if resserre is None else [
            (f"verdict (règle resserrée, prospective, décision du 29/11/2026) : {resserre[0]} ; "
             "seuil : (A_E6 \\ A_E6^contrôle) ∩ [1 ; 12] ≠ ∅, le reste du critère inchangé")]),
        "(i) " + _arret_publie_87(releve, arret, s_cb, nature, NB_PAS_154),
        "(ii) critère 12 : " + ("tenu à chaque pas déroulé ; marge minimale du payeur "
                                "(position/S) : " + " ; ".join(f"{q} {x:.3e}"
                                                               for q, x in marges.items())
                                if defaut_12 is None else f"NON TENU : {defaut_12}"),
        f"plafond de E1 : A_E1 {pas_publies(mes['A_E1'])} ; |A_E1| = {len(mes['A_E1'])} ; pas "
        f"où l'écart est dans ]0 ; η] : {mes['sous_eta_E1']} ; part plafonnée maximale "
        + _part_maximale_publiee(mes["part_E1_max"], "aucun pas plafonné")
        + " ; Σ(G^visé − G^plan)/ΣG^visé sur [0 ; 23] = " + _publie(mes["somme_E1"]),
        "rationnement par E6 : " + ("sans objet (Tr^lev = 0 à tout pas)" if mes["E6_sans_objet"]
                                    else f"A_E6 {pas_publies(mes['A_E6'])}")
        + f" ; |A_E6| = {len(mes['A_E6'])} ; pas où l'écart est dans ]0 ; η] : "
        f"{mes['sous_eta_E6']} ; part non versée maximale "
        + _part_maximale_publiee(mes["part_E6_max"], "aucun pas rationné")
        + " ; ΣTr_non_verses/ΣTr^lev sur [0 ; 23] = " + _publie(mes["somme_E6"]),
        "min S^CB de fin de pas " + _min_ou_max_publie(mes["S_CB_min"]) + " u.m. ; min M^G/S^G "
        + _min_ou_max_publie(mes["M_G_sur_S_G_min"]) + " ; min M^G/M^{G*} "
        + _min_ou_max_publie(mes["M_G_sur_M_G_etoile_min"])
        + " ; volume cumulé d'adjudications non couvertes (redemandes comprises) "
        "Σ_{t∈[0;11]} ς_B (Em_t − ΔB^prim_CB,t)/B_0 = "
        + _publie(mes["adjudications_non_couvertes"]),
        "face au contrôle apparié (même θ_Tr, ς_B = 0) : " + " ; ".join(en_regard),
        "effet réel sur [0 ; 23] face au contrôle apparié (précision 4, 29/11/2026) : "
        "min_t (y/y^c − 1) = " + _min_ou_max_publie(ecart_y_min, format_="+.6e")
        + " ; Σ(y − y^c)/Σy^c = " + _publie(somme_y, "+.6e")
        + ("" if len(communs) == len(FENETRE_DES_BORNES)
           else f" (sur les pas communs {pas_publies(communs)})")
        + " ; borne N ≤ N^pa (T4), sur tous les pas déroulés : active dans l'essai aux pas "
        + pas_publies(mes["borne_N_pa"]) + ", dans le contrôle aux pas "
        + pas_publies(mes_c["borne_N_pa"]),
        "actifs dans l'essai et non dans le contrôle apparié (précision 5, 29/11/2026) : "
        f"A_E1 \\ A_E1^contrôle {pas_publies(hors_controle['E1'])} ; A_E6 \\ A_E6^contrôle "
        + ("sans objet" if mes["E6_sans_objet"] else pas_publies(hors_controle["E6"])),
        f"contrôle d'injection : max_t |θ_Tr lu − θ_Tr| = {ecart_theta:.3e} (θ_Tr = "
        f"{theta_Tr:g} à tous les pas, seuil 1e−12) ; max_t |ς_B lu − ς_B déclaré| = "
        f"{ecart_part:g} (ς_B = {part:g} aux pas 0 à 11, 0 ensuite) ; sur {len(pas)} pas ; "
        + {True: "injecté", False: "NON INJECTÉ", None: "sans pas déroulé"}[injecte],
        "contrôle apparié (θ_Tr = " + f"{theta_Tr:g}, ς_B = 0) : "
        + _arret_publie_87(releve_c, arret_c, math.nan,
                           None if arret_c is None else "contrôle", NB_PAS_154)
        + " ; A_E1 " + pas_publies(mes_c["A_E1"]) + " ; A_E6 "
        + ("sans objet" if mes_c["E6_sans_objet"] else pas_publies(mes_c["A_E6"]))
        + ("" if initial == initial_c else " ; état initial différent de la trajectoire "
           "choquée")]
    publier(f"#154, plafond de E1 et rationnement par E6 sous un placement raté, {volet}, "
            f"θ_Tr = {theta_Tr:g} (tous les pas), ς_B = {part:g} aux pas 0 à 11, π* = "
            f"{100 * pi:g} % ({sc.ETIQUETTE} ; table T1, θ_CB = 0 ; {NB_PAS_154} pas ; "
            f"{SOURCE_154})", lignes)
    assert passe and (resserre is None or resserre[1]), (volet, theta_Tr, part, pi, tete,
                                                         resserre)


# ==========================================================================
# #219 (C219, P395 ; M36) : forme RD de E8, retour après un compte du Trésor vidé
# ==========================================================================

SOURCE_219 = ("critères C219, feuille de route, § 1, approuvés le 30/11/2026 avant l'essai "
              "(P395) ; décision M36 (forme RD de E8)")
NB_PAS_219 = 120
NB_PAS_LONG_219 = 720  # (v) sans choc et (vi) sous (T2)
FENETRE_219 = range(13)  # A_E1, A_E6 ⊂ [0 ; 12], consécutifs, sans réactivation dans [13 ; 119]
NU_G_DE_REFERENCE_219 = 1.15  # (iii), ν_G retenu (= socle.NU_G)
NU_G_DE_ROBUSTESSE_219 = (1.1, 1.2)  # (iii bis), chacun depuis son état résolu
PAS_DU_PRIX_RELATIF_219 = (119, 719)  # (vi), ln(P/P_c)


SEUIL_D_INJECTION_219 = 1e-12  # θ_G : relatif ; θ_Tr : absolu (fraction) ; ς_B au bit (#326)


def _choc_219(theta_G_facteur=None, theta_Tr=None):
    """Table du bloc 9 modifiée aux pas 0 à 11 (θ_G × `theta_G_facteur`, θ_Tr = `theta_Tr`),
    table de calibration ensuite."""
    def modifier(t, table):
        if t not in PAS_DU_CHOC:
            return table
        valeurs = {}
        if theta_G_facteur is not None:
            valeurs["theta_G"] = table.theta_G * theta_G_facteur
        if theta_Tr is not None:
            valeurs["theta_Tr"] = theta_Tr
        return varier(table, **valeurs)
    return modifier


# Scénario → (table du bloc 9 modifiée, ς_B aux pas 0 à 11) ; ς_B = 0 et T1 ensuite.
SCENARIOS_219 = {
    "T1 (θ_Tr = 0,3, ς_B = 0,95)": (_choc_219(theta_Tr=0.3), 0.95),
    "T1' (θ_Tr = 0,1, ς_B = 1)": (_choc_219(theta_Tr=0.1), 1.0),
    "T2 (θ_G × 0,5)": (_choc_219(theta_G_facteur=0.5), 0.0),
}


# Valeurs déclarées aux pas 0 à 11 : (facteur de θ_G, θ_Tr ou None pour la table, ς_B), écrites à
# part du choc pour que le contrôle d'injection (#326) ne lise pas ce qu'il contrôle.
DECLARES_219 = {
    "T1 (θ_Tr = 0,3, ς_B = 0,95)": (1.0, 0.3, 0.95),
    "T1' (θ_Tr = 0,1, ς_B = 1)": (1.0, 0.1, 1.0),
    "T2 (θ_G × 0,5)": (0.5, None, 0.0),
}


def controle_d_injection_219(socle, sentier, scenario, initial, pas):
    """Contrôle d'injection de C219 (#213, #326) à chaque pas déroulé, sur les valeurs telles que
    consommées : θ_G lu par E1 (`theta_G_lu`), θ_Tr lu par E6 (`theta_Tr_lu`) et ς_B du pas égaux
    aux valeurs de `DECLARES_219` aux pas 0 à 11, à la table et à 0 ensuite. Rend (injecté, défaut
    ou None) ; injecté vaut None sans pas déroulé."""
    if not pas:
        return None, None
    table = socle.parametres_du_sentier(sentier).finances_publiques
    ouvertures = [initial] + [p["etat"] for p in pas[:-1]]
    for o, p in zip(ouvertures, pas, strict=True):
        facteur, theta_Tr, part = (DECLARES_219[scenario] if p["t"] in PAS_DU_CHOC
                                   else (1.0, None, 0.0))
        theta_Tr = table.theta_Tr if theta_Tr is None else theta_Tr
        lus = (theta_G_lu(socle, sentier, o, p), theta_Tr_lu(socle, sentier, o, p),
               p["variables"]["varsigma_B"])
        # Écrit en `not (… <= seuil)` : un NaN lu est un défaut.
        if not (abs(lus[0] / (table.theta_G * facteur) - 1.0) <= SEUIL_D_INJECTION_219
                and abs(lus[1] - theta_Tr) <= SEUIL_D_INJECTION_219 and lus[2] == part):
            return False, (f"pas {p['t']} : (θ_G, θ_Tr, ς_B) lus {lus}, déclarés "
                           f"{(table.theta_G * facteur, theta_Tr, part)}")
    return True, None


def derouler_219(socle, sentier, scenario, nb_pas=NB_PAS_219):
    """Trajectoire de C219 : socle complet, bloc 9 réel composé sur la table du scénario,
    ς_B du scénario aux pas 0 à 11 et 0 ensuite : (relevé par phase, arrêt ou None)."""
    modifier, part = SCENARIOS_219[scenario]
    return derouler_par_phase(socle, sentier, nb_pas, bloc_9=sc.bloc_9_compose(modifier),
                              varsigma_B=lambda t: part if t in PAS_DU_CHOC else 0.0)


def juger_219(bornes, essai):
    """Verdict de C219 sur un dictionnaire `essai` {"injecte" (True, False ou None), "nb_pas",
    "arrete" (bool), "M_G_etoile_min" (minimum de M^{G*} sur les pas déroulés, u.m., None sans
    pas), "critere_12" (None si tenu, défaut sinon), "A_E1", "A_E6", "E6_sans_objet"}. Ordre :
    « NON MESURABLE (choc non injecté) » (contrôle du banc, #213) ; (i) aucun arrêt sur 120 pas ;
    (ii) M^{G*}_t ≥ 0 à chaque pas ; (iv) critère 12 à chaque pas ; (iii) A_E1 ⊂ [0 ; 12] et
    A_E6 ⊂ [0 ; 12] (sauf E6 « sans objet »), intervalles d'entiers consécutifs
    (`bornes.intervalle_dans_la_fenetre`), d'où aucune réactivation dans [13 ; 119]. Si tous sont
    tenus mais A_E1 = ∅, le critère écrit est tenu sans que le retour soit éprouvé : « tenu, non
    probant », verdict non passant (#326, décision du mainteneur du 25/12/2026). Rend (tête du
    verdict, verdict passant, statuts {"E1", "E6"} de (iii))."""
    statuts = {"E1": "non évalué", "E6": "non évalué"}
    if essai["injecte"] is False:
        return "NON MESURABLE (choc non injecté)", False, statuts
    if essai["arrete"] or essai["nb_pas"] < NB_PAS_219:
        return (f"NON TENU ((i) faux : arrêt ou trajectoire incomplète au pas {essai['nb_pas']})",
                False, statuts)
    if essai["M_G_etoile_min"] is None or essai["M_G_etoile_min"] < 0.0:
        return (f"NON TENU ((ii) faux : min M^G* = {essai['M_G_etoile_min']!r})", False, statuts)
    if essai["critere_12"] is not None:
        return f"NON TENU ((iv) faux : {essai['critere_12']})", False, statuts
    for cle in ("E1", "E6"):
        if cle == "E6" and essai["E6_sans_objet"]:
            statuts[cle] = "sans objet"
        elif bornes.intervalle_dans_la_fenetre(essai[f"A_{cle}"], FENETRE_219):
            statuts[cle] = (f"tenu (A_{cle} vide)" if not essai[f"A_{cle}"] else "tenu")
        else:
            statuts[cle] = "non tenu"
    if "non tenu" in statuts.values():
        return ("NON TENU ((iii) faux : A_E1 ou A_E6 hors de [0 ; 12], non consécutif ou "
                "réactivé dans [13 ; 119])", False, statuts)
    if not essai["A_E1"]:
        return ("tenu, non probant (plafond de E1 actif à aucun pas) ; verdict publié périmé, "
                "rapport au mainteneur", False, statuts)
    return "tenu", True, statuts


def test_juger_219_sur_des_essais_fabriques(bornes):
    """Verdicts de C219 sur des essais écrits à la main : tenu ; E6 sans objet ; A_E6 vide : tenu ;
    A_E1 vide : non probant, non passant ; choc non injecté : non mesurable ; A troué, débordant au
    pas 13 ou réactivé : non tenu (iii) ; arrêt : (i) ; M^{G*} < 0 : (ii) ; critère 12 faux :
    (iv)."""
    def essai(a1, a6, sans_objet=False, **autres):
        return {"injecte": True, "nb_pas": NB_PAS_219, "arrete": False, "M_G_etoile_min": 0.0,
                "critere_12": None, "A_E1": a1, "A_E6": a6, "E6_sans_objet": sans_objet,
                **autres}
    assert juger_219(bornes, essai([1, 2, 3], [0, 1, 2]))[:2] == ("tenu", True)
    assert juger_219(bornes, essai(list(range(13)), [], True))[2] == {"E1": "tenu",
                                                                      "E6": "sans objet"}
    assert juger_219(bornes, essai([], []))[2] == {"E1": "tenu (A_E1 vide)",
                                                   "E6": "tenu (A_E6 vide)"}
    assert juger_219(bornes, essai([1], []))[:2] == ("tenu", True)
    for a6 in ([], [1]):
        tete, passe, _ = juger_219(bornes, essai([], a6))
        assert tete.startswith("tenu, non probant") and not passe
    assert juger_219(bornes, essai([1], [1], injecte=False))[:2] == (
        "NON MESURABLE (choc non injecté)", False)
    for a in ([1, 3], [12, 13], [2, 3, 40]):
        assert juger_219(bornes, essai(a, []))[0].startswith("NON TENU ((iii)")
        assert juger_219(bornes, essai([], a))[0].startswith("NON TENU ((iii)")
    assert juger_219(bornes, essai([1], [], arrete=True, nb_pas=30))[0].startswith(
        "NON TENU ((i)")
    assert juger_219(bornes, essai([1], [], nb_pas=119))[0].startswith("NON TENU ((i)")
    assert juger_219(bornes, essai([1], [], M_G_etoile_min=-1e-300))[0].startswith(
        "NON TENU ((ii)")
    assert juger_219(bornes, essai([1], [], critere_12="x"))[0].startswith("NON TENU ((iv)")


def _parametres_219():
    return [pytest.param(scenario, pi, nu_G,
                         id=f"{scenario.split()[0]}-pi={pi:g}-nu_G={nu_G:g}")
            for scenario in SCENARIOS_219 for pi in POINTS_PI
            for nu_G in (NU_G_DE_REFERENCE_219, *NU_G_DE_ROBUSTESSE_219)]


def _part_maximale_219(pas, vise, servi):
    """(t, max_t (vise − servi)/vise) sur les pas où vise > 0, ou None."""
    return max(((p["t"], (p["variables"][vise] - p["variables"][servi]) / p["variables"][vise])
                for p in pas if p["variables"][vise] > 0.0), key=lambda c: c[1], default=None)


@pytest.mark.parametrize("scenario, pi, nu_G", _parametres_219())
def test_219_retour_apres_un_compte_du_tresor_vide(socle, bornes, scenario, pi, nu_G, publier):
    """#219, critères C219 (P395, approuvés le 30/11/2026 avant l'essai ; les sondes
    exploratoires de `macro` et de `monnaie` les précèdent, ce qui est déclaré), recopiés :
    « Socle complet, état initial résolu, θ_CB = 0, π* ∈ {0 ; 2 ; 10 %}, 120 pas ; scénarios :
    (T1) θ_Tr = 0,3 et ς_B = 0,95 aux pas 0 à 11, puis θ_Tr de calibration et ς_B = 0 ; (T1')
    θ_Tr = 0,1 et ς_B = 1 aux pas 0 à 11, puis 0 (retour sous θ_Tr temporaire de #154, P381) ;
    (T2) θ_G × 0,5 aux pas 0 à 11 puis retour, θ_Tr = 0, ς_B = 0. (i) aucun arrêt du noyau ni du
    moteur sur 120 pas ; (ii) M^{G*}_t ≥ 0 (u.m.) à chaque pas, et test par appel direct de
    `encaisse_visee` avec iB < 0 et G = Tr = 0 → 0 ; (iii) A_E1 ⊂ [0 ; 12] et A_E6 ⊂ [0 ; 12],
    intervalles consécutifs, sans réactivation dans [13 ; 119] (A_E1 : pas où G^visé − G^plan
    > η G^visé ; A_E6 : pas où Tr^lev − Tr > η Tr^lev, « sans objet » si Tr^lev = 0 partout ;
    η = 1e−6 relatif, P364 ; u.m. par pas, mesurés au pas même) ; (iii bis) même jugement sous
    ν_G ∈ {1,1 ; 1,2}, chacun depuis son état résolu ; (iv) critère 12 tenu à chaque pas
    (`controler_le_critere_12`). »

    Mise en œuvre : (iii) à ν_G = 1,15 (`socle.sentier(π*)`), (iii bis) à ν_G = 1,1 et 1,2
    (`socle.sentier(π*, nu_G=ν_G)`, état initial résolu à ce ν_G) ; sous (iii bis), le même
    jugement complet, (i), (ii) et (iv) compris, est appliqué. Activités par `plafonds_154`
    (même η, mêmes définitions) ; critère 12 par `critere_12_154` (assertion captée) ; contrôle
    d'injection par `controle_d_injection_219`, publié s'il échoue ; verdict par `juger_219`, qui
    échoue si le plafond de E1 n'est jamais actif (#326). Le test par appel direct de (ii) et celui de (vii) sont dans
    `tests/unitaires/test_finances_publiques.py`. Tout est publié avant l'assertion."""
    sentier = (socle.sentier(pi) if nu_G == NU_G_DE_REFERENCE_219
               else socle.sentier(pi, nu_G=nu_G))
    assert socle.parametres_du_sentier(sentier).finances_publiques.nu_G == nu_G
    initial = socle.etat_initial(sentier)
    releve, arret = derouler_219(socle, sentier, scenario)
    pas = releve.pas
    mes = plafonds_154([(p["t"], p["variables"]) for p in pas])
    defaut_12, marges = critere_12_154(initial, releve)
    m_g_etoile_min = _min_publie((p["t"], p["variables"]["M_G_etoile"]) for p in pas)
    injecte, defaut_d_injection = controle_d_injection_219(socle, sentier, scenario, initial, pas)
    tete, passe, statuts = juger_219(bornes, {
        "injecte": injecte, "nb_pas": len(pas), "arrete": arret is not None,
        "M_G_etoile_min": None if m_g_etoile_min is None else m_g_etoile_min[1],
        "critere_12": defaut_12, "A_E1": mes["A_E1"], "A_E6": mes["A_E6"],
        "E6_sans_objet": mes["E6_sans_objet"]})
    s_cb = idt.echelle_bilan(sc._positions(pas[-1]["etat"] if pas else initial),
                             "banque_centrale")
    critere = "(iii)" if nu_G == NU_G_DE_REFERENCE_219 else "(iii bis)"
    # Pas où les lectures de signe de E8 mordent : max(0 ; i_CB B/n_a) (i_CB B/n_a < 0) et
    # max(0 ; −Π^CB) (Π^CB < 0).
    actifs_iB = sum(1 for p in pas if p["11a"] + p["11b"] + p["11c"] < 0.0)
    actifs_Pi_CB = sum(1 for p in pas if p["variables"]["Pi_CB"] < 0.0)
    lecture = ("" if nu_G == NU_G_DE_REFERENCE_219 else
               " ; (iii bis) jugé avec (i), (ii) et (iv), lecture plus stricte que la lettre "
               "(« même jugement »), déclarée")
    publier(f"#219, C219 {critere}, {scenario}, π* = {100 * pi:g} %, ν_G = {nu_G:g} (socle "
            f"complet, état initial résolu à ce ν_G, θ_CB = 0, E8 forme RD ; {NB_PAS_219} pas ; "
            f"{SOURCE_219})", [
                (f"verdict : {tete} ; (iii) E1 : {statuts['E1']} ; E6 : {statuts['E6']} ; "
                 "seuils : (i) aucun arrêt sur 120 pas, (ii) M^G* ≥ 0 à chaque pas, (iii) A ⊂ "
                 "[0 ; 12] intervalle d'entiers consécutifs, η = 1e−6 relatif, (iv) critère 12 "
                 f"à chaque pas{lecture}"),
                (f"E8, lectures de signe actives (sur {len(pas)} pas) : max(0 ; i_CB B/n_a) "
                 f"{actifs_iB} pas ; max(0 ; −Π^CB) {actifs_Pi_CB} pas"),
                "(i) " + _arret_publie_87(releve, arret, s_cb, "C219", NB_PAS_219),
                "(ii) min M^G* " + _min_ou_max_publie(m_g_etoile_min) + " u.m.",
                f"(iii) A_E1 {pas_publies(mes['A_E1'])} ; pas où l'écart est dans ]0 ; η] : "
                f"{mes['sous_eta_E1']} ; part plafonnée maximale "
                + _min_ou_max_publie(_part_maximale_219(pas, "G_vise", "G_plan"),
                                     format_=".6f"),
                "(iii) A_E6 " + ("sans objet (Tr^lev = 0 à tout pas)" if mes["E6_sans_objet"]
                                 else pas_publies(mes["A_E6"]))
                + f" ; pas où l'écart est dans ]0 ; η] : {mes['sous_eta_E6']} ; part non versée "
                "maximale " + _min_ou_max_publie(_part_maximale_219(pas, "Tr_lev", "Tr"),
                                                 format_=".6f"),
                "(iv) critère 12 : " + ("tenu à chaque pas déroulé ; marge minimale du payeur "
                                        "(position/S) : " + " ; ".join(
                                            f"{q} {x:.3e}" for q, x in marges.items())
                                        if defaut_12 is None else f"NON TENU : {defaut_12}"),
                *([] if defaut_d_injection is None
                  else [f"contrôle d'injection : {defaut_d_injection}"])])
    assert passe, (scenario, pi, nu_G, tete, statuts, defaut_d_injection)


def _paiements_d_avant_m36(p):
    """G + Tr + i_CB B/n_a au pas relevé `p`, paiements de E8 en vigueur avant M36, sur les
    montants exécutés (lignes 2, 6, 11a à 11c), dans l'ordre de sommation de la phase 7 ; sert
    seulement de témoin de l'identité au bit (v)."""
    return p["2"] + p["6"] + (p["11a"] + p["11b"] + p["11c"])


def juger_cs2(initial, pas, nu_G):
    """Critère CS-2 (#248, P750 ; fiche `titres_et_taux_negatifs.md`, § 2.4) sur des pas relevés :
    M^{G*} = ν_G (G + Tr + i_CB B/n_a) **au bit** à chaque pas où i_CB·B ≥ 0 (B d'ouverture,
    `initial` au premier pas), Π^CB ≥ 0, G^plan = G^visé et Tr = Tr^lev ; rupture exigée ailleurs,
    sauf terme ajouté par M36 inférieur à l'arrondi de M^{G*} (lecture déclarée : ν_G fois la somme
    des quatre termes, sous l'écart entre M^{G*} et son flottant voisin, `math.ulp` ; plusieurs termes
    perdus un à un à l'arrondi peuvent donner une fausse alarme, jamais masquer une rupture).
    Rend {"ecarts" : pas où l'identité est rompue ; "exigible" : pas où elle doit tenir ; "gardes" :
    pas → conditions manquantes ; "ecarts_indus" ; "ruptures_absentes"} ; le critère est tenu si
    les deux dernières listes sont vides."""
    juge = {"ecarts": [], "exigible": [], "gardes": {}, "ecarts_indus": [], "ruptures_absentes": []}
    ouvertures = [initial] + [p["etat"] for p in pas[:-1]]
    for o, p in zip(ouvertures, pas, strict=True):
        t, v = p["t"], p["variables"]
        manquantes = [nom for nom, tenue in (
            ("i_CB·B", v["i_CB"] * (o.B_H + o.B_Bk + o.B_CB) >= 0.0),
            ("Π^CB", v["Pi_CB"] >= 0.0),
            ("E1", v["G_plan"] == v["G_vise"]),
            ("E6", v["Tr"] == v["Tr_lev"])) if not tenue]
        rompue = v["M_G_etoile"] != nu_G * _paiements_d_avant_m36(p)
        if rompue:
            juge["ecarts"].append(t)
        if not manquantes:
            juge["exigible"].append(t)
            if rompue:
                juge["ecarts_indus"].append(t)
            continue
        juge["gardes"][t] = manquantes
        ajout = nu_G * (max(-(p["11a"] + p["11b"] + p["11c"]), 0.0) + max(-v["Pi_CB"], 0.0)
                        + (v["G_vise"] - v["G_plan"]) + (v["Tr_lev"] - v["Tr"]))
        if not rompue and not ajout < math.ulp(v["M_G_etoile"]):
            juge["ruptures_absentes"].append(t)
    return juge


def _cs2_publie(juge):
    """Ligne publiée du critère CS-2 : pas où l'identité est exigible, défauts, verdict."""
    tenu = not juge["ecarts_indus"] and not juge["ruptures_absentes"]
    return (f"CS-2 (P750) : {'tenu' if tenu else 'NON TENU'} ; identité exigible : "
            f"{pas_publies(juge['exigible'])} ; rompue à tort : "
            f"{pas_publies(juge['ecarts_indus'])} ; rupture absente : "
            f"{pas_publies(juge['ruptures_absentes'])}")


def test_juger_cs2_sur_des_pas_fabriques():
    """Jugement de CS-2 sur des pas écrits à la main (ν_G = 1, paiements 1, titres 1 ou 0) : chaque
    condition, seule, lève l'exigence ; un écart d'un ulp où l'identité est exigible est un défaut ;
    une rupture absente en est un, sauf terme ajouté sous l'arrondi ; i_CB < 0 sans titres laisse
    l'identité exigible."""
    def juge(M_G_etoile, B=1.0, interets=0.0, **variables):
        v = {"i_CB": 0.01, "Pi_CB": 0.0, "G_vise": 1.0, "G_plan": 1.0, "Tr": 0.0, "Tr_lev": 0.0,
             "M_G_etoile": M_G_etoile, **variables}
        pas = {"t": 0, "2": 1.0 - interets, "6": 0.0, "11a": 0.0, "11b": interets, "11c": 0.0,
               "variables": v}
        rendu = juger_cs2(SimpleNamespace(B_H=0.0, B_Bk=B, B_CB=0.0), [pas], 1.0)
        return rendu["gardes"].get(0, []), rendu["ecarts_indus"], rendu["ruptures_absentes"]

    un_ulp = 1.0 + math.ulp(1.0)
    assert juge(1.0) == ([], [], [])
    assert juge(un_ulp) == ([], [0], [])
    assert juge(1.0, B=0.0, i_CB=-0.01) == ([], [], [])
    assert juge(un_ulp, B=0.0, i_CB=-0.01) == ([], [0], [])
    for nom, options in (("i_CB·B", {"i_CB": -0.01, "interets": -0.25}), ("Π^CB", {"Pi_CB": -0.25}),
                         ("E1", {"G_plan": 0.75}), ("E6", {"Tr_lev": 0.25})):
        assert juge(1.25, **options) == ([nom], [], [])
        assert juge(1.0, **options) == ([nom], [], [0])
    assert juge(1.0, Pi_CB=-1e-17) == (["Π^CB"], [], [])

    # Deux pas sous i_CB < 0, titres 1 puis 0 puis 1 : c'est B d'ouverture qui compte.
    titres = [SimpleNamespace(B_H=0.0, B_Bk=b, B_CB=0.0) for b in (1.0, 0.0, 1.0)]
    pas = [{"t": t, "2": 1.0 - interets, "6": 0.0, "11a": 0.0, "11b": interets, "11c": 0.0,
            "etat": titres[t + 1],
            "variables": {"i_CB": -0.01, "Pi_CB": 0.0, "G_vise": 1.0, "G_plan": 1.0, "Tr": 0.0,
                          "Tr_lev": 0.0, "M_G_etoile": 1.0 - interets}}
           for t, interets in enumerate((-0.25, 0.0))]
    rendu = juger_cs2(titres[0], pas, 1.0)
    assert (rendu["gardes"], rendu["exigible"]) == ({0: ["i_CB·B"]}, [1])
    assert not rendu["ecarts_indus"] and not rendu["ruptures_absentes"]


# Cas de C219 (v) : (nom, choc de θ_G, facteur déclaré de θ_G au pas t, nombre de pas).
CAS_219_V = (
    ("sans choc", lambda t, table: table, lambda t: 1.0, NB_PAS_LONG_219),
    ("+10 % au tour 2", sc.choc_de_theta_G(1.10, debut=1, duree=1),
     lambda t: 1.10 if t == 1 else 1.0, NB_PAS_219),
    ("−5 % aux tours 1 à 12", sc.choc_de_theta_G(0.95),
     lambda t: 0.95 if t in PAS_DU_CHOC else 1.0, NB_PAS_219))


@pytest.mark.parametrize("pi, cas", [
    pytest.param(pi, cas, id=f"{100 * pi:g}-{cas[0]}") for pi in POINTS_PI for cas in CAS_219_V])
def test_219_identite_au_bit_sans_choc_et_sous_la_propriete_de_jeu(socle, pi, cas, publier):
    """C219 (v), partie testée, **restreinte par P750 au critère CS-2** (#248) : l'identité est
    exigée aux pas où elle doit tenir, sa rupture ailleurs (`juger_cs2`) ; l'ancien verdict,
    identité à chaque pas, reste publié sans assertion, sauf sans choc, où l'identité doit rester
    exigible à tous les pas. Critère d'origine : sans choc, 720 pas, et sous les deux chocs de la
    propriété de `jeu` (θ_G × 1,10 au tour 2 seul ; θ_G × 0,95 aux tours 1 à 12 ; 120 pas,
    `test_caisse_sur_le_moteur`), M^{G*}_t de la forme RD égale **au bit**, à chaque pas, à
    ν_G (G + Tr + i_CB B/n_a) sur les montants exécutés : les quatre termes ajoutés par M36 sont
    nuls (i_CB B/n_a ≥ 0, Π^CB ≥ 0, plafonds de E1 et de E6 inactifs), si bien que E8, E9 et
    toute la trajectoire sont identiques au bit à celles d'avant M36, par récurrence sur les pas.
    Un test par couple (π*, cas). Ruptures attendues, sous des chocs plus forts : témoins
    `test_identite_au_bit_rompue_aux_seuls_pas_de_taux_ou_de_profit_negatif` et
    `test_cs2_rupture_sous_une_seule_garde_de_E8` (#248).
    Le reste de (v), sortie d'`outils/etat_stationnaire.py` identique et empreintes des bancs sans
    choc (test zéro compris) inchangées, se mesure par script (`outils/empreintes_des_bancs.py
    --comparer`, principe 7 des workflows), hors de ce test."""
    nom, modifier, declare, nb_pas = cas
    sentier = socle.sentier(pi)
    nu_G = socle.parametres_du_sentier(sentier).finances_publiques.nu_G
    releve, arret = derouler_par_phase(socle, sentier, nb_pas,
                                       bloc_9=sc.bloc_9_compose(modifier))
    if arret is not None or len(releve.pas) != nb_pas:
        pytest.fail(f"{nom} : arrêt {arret!r}, {len(releve.pas)} pas sur {nb_pas}")
    initial = socle.etat_initial(sentier)
    sc.controler_theta_G(socle, sentier, initial, releve.pas, declare)
    juge = juger_cs2(initial, releve.pas, nu_G)
    ecarts = juge["ecarts"]
    min_interets = min(p["11a"] + p["11b"] + p["11c"] for p in releve.pas)
    min_pi_cb = min(p["variables"]["Pi_CB"] for p in releve.pas)
    publier(f"#219, C219 (v), identité au bit de la forme RD, π* = {100 * pi:g} %, {nom} "
            f"({sc.ETIQUETTE} ; {SOURCE_219})", [
                f"{nom}, {nb_pas} pas : pas où M^G* ≠ ν_G (G + Tr + i_CB B/n_a) au bit : "
                f"{pas_publies(ecarts)} ; min i_CB B/n_a {min_interets:.6e} ; min Π^CB "
                f"{min_pi_cb:.6e} u.m.",
                f"ancien verdict de (v), identité à chaque pas : "
                f"{'NON TENU' if ecarts else 'tenu'}",
                _cs2_publie(juge)])
    assert not juge["ecarts_indus"] and not juge["ruptures_absentes"], (nom, juge)
    assert juge["exigible"], f"{nom} : identité exigible à aucun pas, essai vide"
    if nom == "sans choc":
        assert len(juge["exigible"]) == nb_pas, (nom, juge["gardes"])


# Témoin hors critère C219 (#248, décision du mainteneur du 11/12/2026, option (c) de `monnaie`) :
# (π*, λ_e du sentier ou None pour la table, facteur de θ_G aux tours 1 à 12, choc fort). Les chocs
# forts portent i_CB sous zéro (mesure du 11/12/2026 : pas 12 à 17 à π* = 0 sous × 0,94 ; pas 11
# à 19 à π* = 2 % sous × 0,80 ; pas 14 à π* = 0 sous × 0,95 à λ_e = 2,7, défaut de C219 (v)
# publié avant M38) ; le cas × 0,95 à la table, sans écart, est le témoin négatif.
CAS_TEMOIN_248 = (
    (0.0, None, 0.94, True),
    (0.02, None, 0.80, True),
    (0.0, 2.7, 0.95, True),
    (0.0, None, 0.95, False))


@pytest.mark.parametrize("pi, lambda_e, facteur, fort", [
    pytest.param(*cas, id=f"{100 * cas[0]:g}-lambda_e_{cas[1] or 'table'}-x{cas[2]:g}")
    for cas in CAS_TEMOIN_248])
def test_identite_au_bit_rompue_aux_seuls_pas_de_taux_ou_de_profit_negatif(socle, pi, lambda_e,
                                                                          facteur, fort, publier):
    """Témoin publié, hors critère C219 (#248) : sous θ_G × `facteur` aux tours 1 à 12, 120 pas,
    l'ensemble des pas où M^{G*} de la forme RD diffère au bit de ν_G (G + Tr + i_CB B/n_a)
    (`_paiements_d_avant_m36`) est exactement l'ensemble des pas où i_CB < 0 ou Π^CB < 0 :
    l'identité de M36 ne se rompt que par les gardes max(0 ; ·) de E8. Non vide sous les chocs
    forts (sinon le test serait vacueux), vide sous le témoin négatif. Le critère CS-2 (P750) y
    est jugé aussi, le choc × 0,95 à λ_e = 2,7, défaut d'origine de C219 (v), compris."""
    # Le cas à λ_e = 2,7 rejoue la publication d'alors, table entière : η_D = 0 et φ_b = 0, avant #340 (M54) et #338 (M53) ; sous
    # l'épargne sensible au taux, i_CB n'y passe plus sous zéro et le cas ne serait plus fort.
    sentier = socle.sentier(pi) if lambda_e is None else socle.sentier(pi, lambda_e=lambda_e, eta_D=0.0, phi_b=0.0)
    nu_G = socle.parametres_du_sentier(sentier).finances_publiques.nu_G
    releve, arret = derouler_par_phase(socle, sentier, NB_PAS_219,
                                       bloc_9=sc.bloc_9_compose(sc.choc_de_theta_G(facteur)))
    assert arret is None and len(releve.pas) == NB_PAS_219, repr(arret)
    initial = socle.etat_initial(sentier)
    sc.controler_theta_G(socle, sentier, initial, releve.pas,
                         lambda t: facteur if t in PAS_DU_CHOC else 1.0)
    juge = juger_cs2(initial, releve.pas, nu_G)
    ecarts = juge["ecarts"]
    negatifs = [p["t"] for p in releve.pas
                if p["variables"]["i_CB"] < 0.0 or p["variables"]["Pi_CB"] < 0.0]
    publier(f"#248, témoin hors C219 : identité au bit de la forme RD et gardes de E8, π* = "
            f"{100 * pi:g} %, λ_e = {lambda_e or 'table'}, θ_G × {facteur:g} aux tours 1 à 12, "
            f"{NB_PAS_219} pas ({sc.ETIQUETTE})", [
                f"pas où M^G* ≠ ν_G (G + Tr + i_CB B/n_a) au bit : {pas_publies(ecarts)} ; pas où "
                f"i_CB < 0 ou Π^CB < 0 : {pas_publies(negatifs)}",
                _cs2_publie(juge)])
    assert ecarts == negatifs
    assert bool(ecarts) == fort, ecarts
    assert not juge["ecarts_indus"] and not juge["ruptures_absentes"], juge


# Témoins de CS-2 (#248, P750), une garde seule : (π*, scénario de #219 ou None, garde qui
# doit rompre seule l'identité à un pas au moins). Sans scénario : θ_G × 0,5 tenue 240 pas, où les
# titres s'annulent sous i_CB < 0 (intérêts nuls, seule la perte de la banque centrale compte).
NB_PAS_SANS_TITRES_248 = 240
CAS_GARDES_248 = (
    (0.10, "T2 (θ_G × 0,5)", "E1"),
    (0.10, "T1 (θ_Tr = 0,3, ς_B = 0,95)", "E6"),
    (0.0, None, "Π^CB"))


@pytest.mark.parametrize("pi, scenario, garde", [
    pytest.param(*cas, id=f"{100 * cas[0]:g}-{cas[2]}") for cas in CAS_GARDES_248])
def test_cs2_rupture_sous_une_seule_garde_de_E8(socle, pi, scenario, garde, publier):
    """Critère CS-2 (#248, P750) là où une seule condition manque : plafond de E1 (π* = 10 %, taux
    positif), plafond de E6 (premier pas d'un placement raté), Π^CB < 0 sans titres. `garde` est
    seule manquante à un pas au moins, où l'identité est rompue ; elle tient aux autres pas
    exigibles. Le choc est contrôlé. Aucun essai n'isole i_CB·B < 0 : Π^CB < 0 l'accompagne. Des
    intérêts signés dans E8 ne se voient donc pas ici, mais dans
    `test_encaisse_visee_nulle_sous_interets_negatifs_sans_paiement` (tests unitaires)."""
    sentier = socle.sentier(pi)
    initial = socle.etat_initial(sentier)
    if scenario is None:
        nb_pas = NB_PAS_SANS_TITRES_248
        releve, arret = derouler_par_phase(
            socle, sentier, nb_pas,
            bloc_9=sc.bloc_9_compose(sc.choc_de_theta_G(0.5, duree=nb_pas)))
    else:
        nb_pas = NB_PAS_219
        releve, arret = derouler_219(socle, sentier, scenario, nb_pas)
    assert arret is None and len(releve.pas) == nb_pas, repr(arret)
    if scenario is None:
        sc.controler_theta_G(socle, sentier, initial, releve.pas, lambda t: 0.5)
    else:
        injecte, defaut = controle_d_injection_219(socle, sentier, scenario, initial, releve.pas)
        assert injecte, defaut
    juge = juger_cs2(initial, releve.pas,
                     socle.parametres_du_sentier(sentier).finances_publiques.nu_G)
    seule = [t for t, manquantes in juge["gardes"].items() if manquantes == [garde]]
    publier(f"#248, CS-2, garde {garde} seule, π* = {100 * pi:g} %, "
            f"{scenario or 'θ_G × 0,5 permanent'}, {nb_pas} pas ({sc.ETIQUETTE})", [
                f"identité rompue : {pas_publies(juge['ecarts'])} ; garde {garde} seule : "
                f"{pas_publies(seule)}",
                _cs2_publie(juge)])
    assert not juge["ecarts_indus"] and not juge["ruptures_absentes"], juge
    assert juge["exigible"] and seule and set(seule) <= set(juge["ecarts"]), (garde, juge)


@pytest.mark.parametrize("pi", POINTS_PI)
def test_219_taux_directeur_sous_t2_publie_sans_verdict(socle, pi, publier):
    """C219 (vi), publié sans verdict (critère de `monnaie`, pour #81 et #223) : sous (T2),
    720 pas, aux trois π* : pas où i_CB < 0 ; minimum de i_CB (par an) et son pas ; minimum du
    taux des dépôts i_D (par an, état de clôture du pas) et son pas ; ln(P/P_c) aux pas 119 et
    719, P indice des prix du pas (variable `P`), P_c celui du contrôle sans choc, même état
    initial. Un arrêt est publié avec la partie déroulée ; aucune assertion sur les grandeurs, mais
    le choc est contrôlé (#326)."""
    sentier = socle.sentier(pi)
    releve, arret = derouler_219(socle, sentier, "T2 (θ_G × 0,5)", NB_PAS_LONG_219)
    controle, arret_c = derouler_par_phase(socle, sentier, NB_PAS_LONG_219)
    pas = releve.pas
    negatifs = [p["t"] for p in pas if p["variables"]["i_CB"] < 0.0]
    i_cb_min = _min_publie((p["t"], p["variables"]["i_CB"]) for p in pas)
    i_d_min = _min_publie((p["t"], p["etat"].i_D) for p in pas)
    prix = []
    for t in PAS_DU_PRIX_RELATIF_219:
        if t < len(pas) and t < len(controle.pas):
            ecart = math.log(pas[t]["variables"]["P"] / controle.pas[t]["variables"]["P"])
            prix.append(f"pas {t} : ln(P/P_c) = {ecart:+.6e}")
        else:
            prix.append(f"pas {t} : non atteint")
    s_cb = idt.echelle_bilan(sc._positions(pas[-1]["etat"] if pas
                                           else socle.etat_initial(sentier)), "banque_centrale")
    publier(f"#219, C219 (vi), taux directeur sous (T2) θ_G × 0,5 aux pas 0 à 11, π* = "
            f"{100 * pi:g} %, {NB_PAS_LONG_219} pas, sans verdict ({sc.ETIQUETTE} ; E8 forme "
            f"RD ; {SOURCE_219})", [
                "(i) " + _arret_publie_87(releve, arret, s_cb, "C219 (vi)", NB_PAS_LONG_219)
                + " ; contrôle sans choc : "
                + _arret_publie_87(controle, arret_c, math.nan, "contrôle", NB_PAS_LONG_219),
                f"pas où i_CB < 0 : {pas_publies(negatifs)}",
                "min i_CB " + _min_ou_max_publie(i_cb_min, format_="+.6%") + " ; min i_D "
                + _min_ou_max_publie(i_d_min, format_="+.6%"),
                " ; ".join(prix)])
    injecte, defaut = controle_d_injection_219(socle, sentier, "T2 (θ_G × 0,5)",
                                               socle.etat_initial(sentier), pas)
    assert injecte, defaut

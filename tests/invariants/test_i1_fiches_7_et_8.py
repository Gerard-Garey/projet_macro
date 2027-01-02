"""Lignes (e) de `monnaie` du critère I1, fiches 7 et 8 (#114, rang 5 de la ligne 14).

**Banc commun des lignes (e)** (critères écrits avant l'essai par `monnaie`, historique, partie J,
complément du rang 1 de la ligne 14, `17c26c2` ; décisions P328 à P332, feuille de route § 4) :
socle complet `assemblage.blocs_du_socle_complet()`, tables `socle.parametres_du_sentier(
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

from nations.assemblage import socle as assemblage
from nations.blocs import banque as bloc_7
from nations.blocs import banque_centrale as bloc_8
from nations.blocs.banque_centrale import BanqueCentrale
from nations.etat import schema
from nations.moteur import ordonnanceur as ordo
from nations.moteur.conversions import TauxDeFlux, par_pas
from nations.moteur.diagnostics import ArretMoteur
from nations.moteur.parametres.cadre import PAS_PAR_AN
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES
from nations.noyau.diagnostics import ArretNoyau
from nations.noyau.grand_livre import ClotureDePhase
from nations.observation.observateur import FinDePas, ObservateurNul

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


def _choc_de_taux_e7(socle, phi, **variations):
    """Choc (A) de P275 sous φ (`_hausse_de_taux_d_un_point`, injection vérifiée par
    `_verifier_l_injection`) : (relevé du contrôle, relevé du choc, arrêt ou None) ;
    `variations` : paramètres du sentier et de ses tables (η_D = 0 pour le témoin de E-7a)."""
    sc = _socle_complet()
    sentier = socle.sentier(PI_DU_BANC, **variations)
    tables = (socle.parametres_du_sentier(sentier) if phi == 1.0
              else sc._sous_phi_nul(socle, sentier))
    assert tables.finances_publiques.phi == phi
    c, s, arret = sc._hausse_de_taux_d_un_point(socle, sentier, tables,
                                                () if phi == 1.0 else ("phi",))
    if arret is None:
        sc._verifier_l_injection(c, s, socle.etat_initial(sentier),
                                 tables.banque_centrale.a_pi)
    return c, s, arret


@pytest.fixture(scope="module")
def choc_de_taux_e7(socle):
    """φ → (contrôle, choc, arrêt) du choc (A) de P275, φ ∈ {1 ; 0}, 36 pas."""
    return {phi: _choc_de_taux_e7(socle, phi) for phi in (1.0, 0.0)}


@pytest.fixture(scope="module")
def choc_de_taux_e7_sans_substitution(socle):
    """`choc_de_taux_e7` à η_D = 0 : canal rentier seul, témoin de E-7a (ii) (#340)."""
    return {phi: _choc_de_taux_e7(socle, phi, eta_D=0.0) for phi in (1.0, 0.0)}


# Attendu de E-7a : (clause, φ) → (pas « inchangé », pas « modifié », signe jugé ou None).
ATTENDU_E7A = {("i", 0.0): ((0,), 1, -1.0), ("i", 1.0): ((0,), 1, -1.0),
               ("ii", 0.0): ((0,), 1, +1.0), ("ii", 1.0): ((0, 1), 2, None)}
SEUIL_E7A_III = 1e-9  # clause (iii), relatif


def _ecarts_e7a(c, s, nombre=NB_PAS_PUBLIES_E7A):
    """ΔC^plan_t/C^plan_t,c, choc contre contrôle apparié, aux `nombre` premiers pas."""
    return [s.pas[t]["variables"]["C_plan"] / c.pas[t]["variables"]["C_plan"] - 1.0 for t in range(nombre)]


@pytest.mark.parametrize("clause, phi", ATTENDU_E7A)
def test_e7a_date_et_signe_de_la_consommation(choc_de_taux_e7, choc_de_taux_e7_sans_substitution,
                                              clause, phi, publier):
    """E-7a (fiche 7, C43, date et signe de la consommation), texte prospectif (`macro` et
    `monnaie`, #340 ; adopté par le mainteneur le 30/12/2026) : choc (A) de P275 (écart
    de taux de +0,01 aux pas 0 à 11, nul dès le pas 12, `_hausse_de_taux_d_un_point`), sous
    φ = 1 et φ = 0 (`_sous_phi_nul`), contre le contrôle apparié. Grandeur ΔC^plan_t/C^plan_t,c,
    sans dimension, par pas (C^plan : variable du pas écrite en phase 2 par le bloc 5).
    « Inchangé » si ≤ 1e−12, « modifié » si > 1e−9, « non concluant » entre les deux.
    - (i) à η_D de la table, sous φ = 0 comme sous φ = 1 : inchangé au pas 0, modifié au pas 1
      (tour n + 1), signe − ;
    - (ii) témoin à η_D = 0, canal rentier seul, ancien libellé (critère écrit avant l'essai,
      historique, partie J, `17c26c2`) : φ = 0, inchangé aux pas ≤ 0, modifié au pas 1, signe + ;
      φ = 1, inchangé aux pas ≤ 1, modifié au pas 2, signe publié sans verdict ;
    - (iii) : `test_e7a_iii_effet_de_l_epargne_au_pas_1`.
    Correction prospective, écrite après la mesure, la décision M54 ayant changé le mécanisme ;
    l'ancien verdict reste publié, et l'ancien libellé n'est plus tenu à η_D de la table.
    Délai lu par H5 : frontière de `macro`. Arrêt du moteur : « non mesurable »."""
    c, s, arret = (choc_de_taux_e7 if clause == "i" else choc_de_taux_e7_sans_substitution)[phi]
    if arret is not None:
        publier(f"E-7a ({clause}), φ = {phi:g} ({ETIQUETTE})", [arret])
        pytest.fail(arret)
    ecarts = _ecarts_e7a(c, s)
    inchanges, modifie, signe = ATTENDU_E7A[clause, phi]
    classes = [_classer_e7a(x) for x in ecarts]
    tenu = (all(classes[t] == "inchangé" for t in inchanges) and classes[modifie] == "modifié"
            and (signe is None or math.copysign(1.0, ecarts[modifie]) == signe))
    publier(f"E-7a ({clause}) (fiche 7, C43), φ = {phi:g}"
            + (", témoin à η_D = 0" if clause == "ii" else "")
            + f" : ΔC^plan_t/C^plan_t,c, choc (A) de P275 ({ETIQUETTE})", [
                *(f"pas {t} (tour {t + 1}) : {x:+.6e} ({classes[t]})"
                  for t, x in enumerate(ecarts)),
                f"signe au pas {modifie} : {'+' if ecarts[modifie] > 0 else '−'}"
                + ("" if signe is not None else " (publié sans verdict)"),
                f"verdict : {'tenu' if tenu else 'non tenu'}"])
    assert tenu, (clause, phi, ecarts, classes)


@pytest.mark.parametrize("phi", [0.0, 1.0])
def test_e7a_iii_effet_de_l_epargne_au_pas_1(choc_de_taux_e7, choc_de_taux_e7_sans_substitution, phi,
                                             publier):
    """E-7a (iii) (`macro`, précisée par `monnaie`, #340) : au pas 1, l'écart de ΔC^plan/C^plan_c
    entre (i) et (ii) égale −(λ_H/n_a)(1 − e^{−η_D x})·Ṽ_H/C^plan_c, à 1e−9 près en relatif,
    x = ϱ_D − ϱ̄_D et Ṽ_H étant lus à l'ouverture du pas 1 de la trajectoire choquée, C^plan_c au
    contrôle : les deux canaux s'additionnent. Témoin : sans choc, x est nul. Mutations : signe de
    l'exposant ; facteur omis. Non vue ici : ϱ_D déflaté par π^e, égale à π* à ce pas (vue par
    `tests/unitaires/test_menages.py`)."""
    (c, s, arret), (c_0, s_0, arret_0) = choc_de_taux_e7[phi], choc_de_taux_e7_sans_substitution[phi]
    assert arret is None and arret_0 is None, (arret, arret_0)
    table = PARAMETRES_DE_REFERENCE.menages

    def x_et_richesse(releve):
        o = releve.pas[0]["etat"]  # clôture du pas 0 : ouverture du pas 1
        rho_D = (1.0 + o.i_D) / (1.0 + o.pi_etoile) - 1.0
        return rho_D - o.varrho_bar_D, max(0.0, o.D_H) + max(0.0, o.B_H)

    x, richesse = x_et_richesse(s)
    assert abs(x_et_richesse(c)[0]) <= 1e-12 < x
    C_c = c.pas[1]["variables"]["C_plan"]
    attendu = -par_pas(table.lambda_H) * -math.expm1(-table.eta_D * x) * richesse / C_c
    mesure = _ecarts_e7a(c, s)[1] - _ecarts_e7a(c_0, s_0)[1]
    relatif = abs(mesure / attendu - 1.0)
    publier(f"E-7a (iii) (fiche 7, C43), φ = {phi:g} : effet de l'épargne au pas 1 ({ETIQUETTE})",
            [f"x = {x:.6e} par an ; écart (i) − (ii) = {mesure:+.6e} ; attendu {attendu:+.6e} ; "
             f"écart relatif ≤ 1e−9 : {'tenu' if relatif <= SEUIL_E7A_III else 'non tenu'}"])
    assert relatif <= SEUIL_E7A_III, relatif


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


PAS_DU_RETRAIT = 12  # choc (A) de P275 : r̂* rendu à l'ouverture du pas 12
PAS_DE_LA_DECOMPOSITION = 1  # tour 2, première réponse de YD sous φ = 1
SEUIL_COMPENSATION = 1e-12  # |Σ composantes de taux| ≤ 1e−12 YD_t du contrôle

# Composantes de ΔYD_t (E-7b, décomposition) : (groupe, libellé, montant reçu par les ménages,
# u.m. par pas, lu sur (montants du pas t, état d'ouverture du pas t, ϑ)). Les lignes 14 et 15
# sont ouvertes en leurs termes (F3, B6, B5) ; leur somme est contrôlée contre ΔYD.
COMPOSANTES_DE_YD = (
    ("taux", "10, intérêts sur dépôts des ménages i_D D_H/n_a",
     lambda p, o, th: p["10:termes"]["iD_DH"]),
    ("taux", "11a, intérêts sur titres des ménages i_B B_H/n_a",
     lambda p, o, th: p["11a:termes"]["iB_BH"]),
    ("taux", "7, impôt de couverture −T^cou (E4)", lambda p, o, th: -p["variables"]["T_cou"]),
    ("taux", "14, intérêts nets des entreprises −i_L L/n_a + i_D D̃_F/n_a (F3)",
     lambda p, o, th: p["10:termes"]["iD_DF"] - p["9:termes"]["iL_L"]),
    ("taux", "15, résultat de la banque Π^Bk (B5)", lambda p, o, th: p["variables"]["Pi_Bk"]),
    ("financement", "14 et 15, crédit tiré (1 − ϑ)ΔL (F3, B6)",
     lambda p, o, th: (1.0 - th) * p["18"]),
    ("financement", "14, dépôts visés −D*_{F,t+1} (F3)",
     lambda p, o, th: -p["variables"]["D_etoile_F"]),
    ("autres", "5, salaires WB", lambda p, o, th: p["5"]),
    ("autres", "14, salaires −WB (F3)", lambda p, o, th: -p["5"]),
    ("autres", "14, ventes C + G (F3)", lambda p, o, th: p["1"] + p["2"]),
    ("autres", "14, dépôts d'ouverture D̃_F (F3)", lambda p, o, th: max(0.0, o.D_F)),
    ("autres", "14, impôt anticipé −T^e_F (F3)", lambda p, o, th: -p["variables"]["T_e_F"]),
    ("autres", "15, fonds propres d'ouverture E^Bk − ϑ L_t (B6)",
     lambda p, o, th: bloc_7.fonds_propres(o.L, o.B_Bk, o.Res, o.D_H, o.D_F, o.L_CB) - th * o.L),
    ("autres", "6, transferts Tr", lambda p, o, th: p["6"]),
    ("autres", "7, impôt sur l'assiette −(T_H − T^cou) (E3)",
     lambda p, o, th: p["variables"]["T_cou"] - p["variables"]["T_H"]),
)


def _decomposition_de_dyd(c, s, t, vartheta):
    """Δ de chaque composante de `COMPOSANTES_DE_YD` au pas t ≥ 1 (choc − contrôle, u.m. par
    pas), dans l'ordre de la table ; états d'ouverture lus en t − 1."""
    return [f(s.pas[t], s.pas[t - 1]["etat"], vartheta)
            - f(c.pas[t], c.pas[t - 1]["etat"], vartheta) for _, _, f in COMPOSANTES_DE_YD]


def test_e7b_decomposition_du_revenu_au_pas_1(choc_de_taux_e7, socle, publier):
    """E-7b, décomposition (#214, option (a) du mainteneur, commentaire 7870695194 de la PR #268 ;
    publication sans changement de résultat) : même choc que E-7a, φ = 1 seul. Au pas 1 (tour 2),
    ΔYD_1 (choc − contrôle, u.m. par pas, ΣΔ_k de E-7b) est ouvert en composantes reçues par les
    ménages (`COMPOSANTES_DE_YD` : lignes 5, 6, 7, 10, 11a, et lignes 14 et 15 ouvertes en leurs
    termes de F3, B6 et B5), chacune publiée en fraction de YD_1 du contrôle. Propriétés
    attendues (assertées) :
    - la somme des composantes égale ΔYD_1 à 1e−12 YD_1 (`SEUIL_YD`) ;
    - les composantes de taux (10, 11a, T^cou, intérêts nets des entreprises, Π^Bk) se
      compensent : |Σ| ≤ 1e−12 YD_1 (`SEUIL_COMPENSATION`) ;
    - la composante de financement, (1 − ϑ)ΔΔL − ΔD*_{F,t+1}, est positive au pas 1 ;
    - les salaires (ligne 5) sont inchangés au pas 1 : |ΔWB_1/WB_1,c| ≤ 1e−12 ;
    - sous φ = 1, C^plan est sous le contrôle dès le pas 1 (< −1e−9, classe « modifié » de E-7a)
      et jusqu'au retrait du choc ; premier pas où il repasse au-dessus (> +1e−9), publié : pas
      13, tour 14, juste après le retrait (texte de `macro`, « sous φ = 1 » de `monnaie`, #340 ;
      avant l'épargne sensible au taux, la consommation montait d'abord, puis passait sous le
      contrôle) ; un pas plus tard avec le rappel de dette (#338), jugé par
      `test_i1_e7b_en_attente.py`.
    Hypothèse de la décomposition : les planchers max{0 ; ·} de F3 (ligne 14) et de B6 (ligne 15)
    ne mordent pas au pas t, dans le contrôle comme dans le choc ; Div_F > 0 et Div_Bk > 0 y sont
    assertés avant le contrôle du résidu (sinon les termes ouverts ne somment plus à la ligne).
    Les assertions « financement > 0 » (mesure de `monnaie` antérieure à l'option (a),
    commentaire 7870169068 de la PR #268) et « C^plan sous le contrôle, puis au-dessus » sont
    des garde-fous de non-régression d'une publication, non des critères écrits avant
    l'essai ni des verdicts.
    Publiés sans verdict : le premier pas où |ΔWB_t/WB_t,c| > 1e−9 et ΔC^plan aux pas qui
    entourent le retour au-dessus du contrôle. Arrêt du moteur : « non mesurable »."""
    c, s, arret = choc_de_taux_e7[1.0]
    if arret is not None:
        publier(f"E-7b, décomposition, φ = 1 ({ETIQUETTE})", [arret])
        pytest.fail(arret)
    tables = socle.parametres_du_sentier(socle.sentier(PI_DU_BANC))
    assert tables.finances_publiques.phi == 1.0
    vartheta = tables.banque.vartheta
    t = PAS_DE_LA_DECOMPOSITION
    _, d_yd, _, yd = _parts_de_dyd(c, s, t)
    deltas = _decomposition_de_dyd(c, s, t, vartheta)
    groupes = {g: math.fsum(x for (h, _, _), x in zip(COMPOSANTES_DE_YD, deltas) if h == g)
               for g in ("taux", "financement", "autres")}
    residu = abs(math.fsum(deltas) - d_yd) / abs(yd)
    wb = [s.pas[k]["5"] / c.pas[k]["5"] - 1.0 for k in range(len(c.pas))]
    premier_wb = next((k for k, x in enumerate(wb) if abs(x) > SEUIL_MODIFIE), None)
    ecarts = _ecarts_e7a(c, s, len(c.pas))
    retour = next((k for k, x in enumerate(ecarts) if x > SEUIL_MODIFIE), None)
    publier(f"E-7b (fiche 7, décomposition de ΔYD), φ = 1, pas {t} (tour {t + 1}) ; Δ choc − "
            f"contrôle, u.m. par pas, en fraction de YD_{t} du contrôle ({ETIQUETTE})", [
                f"ΔYD_{t}/YD_{t} = {d_yd / yd:+.6e} (ΣΔ_k de E-7b)",
                *(f"[{g}] {libelle} : {x / yd:+.6e}"
                  for (g, libelle, _), x in zip(COMPOSANTES_DE_YD, deltas)),
                "sommes par groupe / YD : " + " ; ".join(f"{g} : {x / yd:+.6e}"
                                                        for g, x in groupes.items()),
                (f"composante de financement (1 − ϑ)ΔΔL − ΔD*_F, ϑ = {vartheta:g} : "
                 f"{groupes['financement'] / yd:+.6e} YD (attendu > 0)"),
                (f"contrôle Σ composantes − ΔYD, relatif à YD : {residu:.1e} (seuil 1e−12) ; "
                 f"|Σ taux|/YD : {abs(groupes['taux']) / yd:.1e} (seuil 1e−12)"),
                f"ΔWB_{t}/WB_{t},c = {wb[t]:+.3e} (inchangé si ≤ 1e−12) ; premier pas où "
                f"|ΔWB/WB_c| > 1e−9 : "
                + (f"{premier_wb} (tour {premier_wb + 1}), {wb[premier_wb]:+.3e}"
                   if premier_wb is not None else f"aucun sur {len(wb)} pas"),
                f"ΔC^plan_t/C^plan_t,c : pas 1 : {ecarts[1]:+.3e} ; "
                + (f"premier pas > +1e−9 : {retour} (tour {retour + 1}), "
                   + " ; ".join(f"pas {k} : {ecarts[k]:+.3e}"
                                for k in range(max(0, retour - 2), min(len(ecarts), retour + 2)))
                   if retour is not None else f"aucun pas > +1e−9 sur {len(ecarts)} pas")])
    for nom, r in (("contrôle", c), ("choc", s)):
        for ligne, dividende in (("14", "Div_F"), ("15", "Div_Bk")):
            assert r.pas[t][f"{ligne}:termes"][dividende] > 0.0, (
                f"plancher de la ligne {ligne} atteint au pas {t} ({nom}) : {dividende} = "
                f"{r.pas[t][f'{ligne}:termes'][dividende]!r} ; décomposition non applicable")
    assert residu <= SEUIL_YD, residu
    assert abs(groupes["taux"]) <= SEUIL_COMPENSATION * abs(yd), groupes
    assert groupes["financement"] > 0.0, groupes
    assert abs(wb[t]) <= SEUIL_INCHANGE, wb[t]
    assert retour is not None and PAS_DU_RETRAIT < retour and all(x < -SEUIL_MODIFIE for x in ecarts[1:retour]), ecarts


# ==========================================================================
# Fiche 8 : E-8a (cible relevée), E-8b (persistance, lecture (i), P329)
# ==========================================================================

PI_RELEVEE = 0.03  # π*_0 de la marche (E-8a), fraction par an
# Horizon du critère, non déplacé : 40 demi-vies de 272,50 tours à son écriture ; la demi-vie
# dominante à π* = 3 % vaut 230,95 tours à la calibration en vigueur (mesure du 24/12/2026, #316),
# soit 47 demi-vies.
H_E8A = 10_900
H_PRIME_E8A = H_E8A - 1_362  # contrôle d'arrivée
FENETRE = 12  # moyennes sur [H − 12 ; H − 1]
RECUL_C = 60  # m_{H−60}
SEUIL_E8A_A = 1e-6  # (a), fraction par an
SEUIL_E8A_B = 1e-6  # (b), fraction de N^pa
SEUIL_E8A_C = 1e-6  # (c), relatif
SEUIL_E8A_D = 1e-4  # (d), 0,01 point de % par an, en fraction
FACTEUR_D_ARRIVEE = 0.1  # écart à H′ au plus 0,1 fois le seuil

BAISSE_TENUE = 0.01  # i_CB,t = i_CB,0 − 0,01 (E-8b), fraction par an
H_E8B = 2_400
SEUIL_PREMIER_ECART = 1e-12  # V1
PAS_MAX_DU_PREMIER_ECART = 2  # V1 : tour 3
PAS_V2 = 119  # tour 120
SEUIL_V2 = 0.001  # g_119 − π* ≥ 0,1 point
SEUIL_PALIER = 1e-3
SEUIL_PLAT = 1e-5
FENETRES_DU_PALIER = (range(2_280, 2_340), range(2_340, 2_400))
PAS_PUBLIES_E8B = (2, 11, 59, 119, 2_399)  # tours 3, 12, 60, 120, 2 400
# Fenêtres de 60 pas de 1 800 à 2 400 (réserve de portée de `monnaie`, publiée sans verdict).
FENETRES_DE_LA_RACINE_LENTE = tuple(range(d, d + 60) for d in range(1_800, 2_400, 60))
ETIQUETTE_E8B = (ETIQUETTE.replace("blocs 2 à 9 réels, aucun bloc d'essai",
                                   "blocs 2 à 7 et 9 réels")
                 + " ; bloc 8 : sous-classe à taux tenu, lecture (i), K2")
NB_PAS_K2_E8B = 720


def _arreter_ou_mener(etat, o, observateur, nb_pas, entrees):
    """`nb_pas` pas depuis `etat` ; (état atteint, arrêt du noyau ou du moteur, ou None)."""
    try:
        for _ in range(nb_pas):
            etat = ordo.executer_pas(etat, entrees, o, observateur)
    except (ArretNoyau, ArretMoteur) as e:
        return etat, e
    return etat, None


def _moyenne(serie, fin, largeur=FENETRE):
    """Moyenne de `serie` (indexée par t) sur [fin − largeur ; fin − 1]."""
    return math.fsum(serie[fin - largeur:fin]) / largeur


class _ReleveDeE8a:
    """Observateur léger de E-8a : par pas t, P_t (tête du registre t + 1), U_t (état t + 1),
    m_t = (D_H + D_F) d'ouverture du pas t/(n_a PIB_t), PIB_t = lignes 1 à 4 exécutées
    (convention de B16, `socle.grandeurs_p94`), et r̂*_{t+1} (état t + 1)."""

    __slots__ = ("prix", "u", "m", "r_hat", "_monnaie", "_pib")

    def __init__(self, etat):
        self.prix = list(reversed(etat.registre_prix))  # P_k, k = −13, …, H − 1 (indice k + 13)
        self.u = []
        self.m = []
        self.r_hat = [etat.r_hat_etoile]  # r̂*_t d'ouverture, t = 0, …, H
        self._monnaie = etat.D_H + etat.D_F
        self._pib = 0.0

    def relever(self, e):
        if type(e) is ClotureDePhase:
            for ligne, termes in e.montants:
                if ligne in ("1", "2", "3", "4"):
                    self._pib += sum(x for _, x in termes)
        elif type(e) is FinDePas:
            self.prix.append(e.etat.registre_prix[0])
            self.u.append(e.etat.U)
            self.m.append(self._monnaie / (N_A * self._pib))
            self.r_hat.append(e.etat.r_hat_etoile)
            self._monnaie = e.etat.D_H + e.etat.D_F
            self._pib = 0.0

    def glissement(self, t):
        """π̄_t = P_t/P_{t−12} − 1, fraction par an."""
        return self.prix[t + 13] / self.prix[t + 1] - 1.0


def _trajectoire_e8a(socle, pi_0):
    """H pas du socle complet aux tables du sentier à 2 %, π*_0 = `pi_0` dans l'état d'ouverture
    du pas 0 (BC4 la reconduit) : (relevé, arrêt ou None)."""
    sentier = socle.sentier(PI_DU_BANC)
    o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(),
                       socle.parametres_du_sentier(sentier), assemblage.ENTREES_DU_SOCLE)
    etat = socle.etat_initial(sentier)
    if pi_0 != etat.pi_etoile:
        etat = schema.EtatPays(**{**{c: getattr(etat, c) for c in schema.CHAMPS},
                                  "pi_etoile": pi_0})
    releve = _ReleveDeE8a(etat)
    _, arret = _arreter_ou_mener(etat, o, releve, H_E8A, assemblage.entrees_du_tour())
    return releve, arret


@pytest.fixture(scope="module")
def cible_relevee(socle):
    """(choc, contrôle) de E-8a : marche π*_0 = 3 % et contrôle apparié π*_0 = 2 %, H pas."""
    return _trajectoire_e8a(socle, PI_RELEVEE), _trajectoire_e8a(socle, PI_DU_BANC)


def _grandeurs_e8a(choc, controle, fin):
    """À la fin `fin` (H ou H′) : (a) (π̄_choc − π̄_c) − 0,01, (b) U_choc − U_c, m (choc),
    m_fin/m_{fin−60} − 1 (choc), r̂*_fin (choc) ; moyennes sur [fin − 12 ; fin − 1]."""
    pi_bar = [_moyenne([r.glissement(t) for t in range(fin)], fin) for r in (choc, controle)]
    u = [_moyenne(r.u, fin) for r in (choc, controle)]
    m = _moyenne(choc.m, fin)
    return {"a": pi_bar[0] - pi_bar[1] - 0.01, "b": u[0] - u[1], "m": m,
            "c": m / _moyenne(choc.m, fin - RECUL_C) - 1.0, "r_hat": choc.r_hat[fin],
            "pi_bar": pi_bar, "u": u, "m_c": _moyenne(controle.m, fin)}


def test_e8a_cible_relevee(cible_relevee, socle, publier):
    """E-8a (fiche 8, cible relevée ; critère écrit avant l'essai, historique, partie J,
    `17c26c2`, jugé après #131, classé (F) sous (A) et (L), `bafd335` : (d) jugée telle
    qu'écrite) : marche π*_0 = 0,03 dans l'état d'ouverture du pas 0 (BC4 la reconduit), contre
    le contrôle apparié π*_0 = 0,02. Horizon H = 10 900 pas (40 demi-vies de 272,50 tours
    à l'écriture du critère ; voir `H_E8A`).
    Moyennes sur [H − 12 ; H − 1] :
    - (a) |(π̄_choc − π̄_c) − 0,01| ≤ 1e−6, π̄ = P_t/P_{t−12} − 1 (fraction par an) ;
    - (b) |U_choc − U_c| ≤ 1e−6 (fraction de N^pa) ;
    - (c) M/(12 PIB) = (D_H + D_F)/(12 PIB) stationnaire : |m_H/m_{H−60} − 1| ≤ 1e−6 (m : moyenne
      sur 12 pas ; D_H + D_F d'ouverture du pas, PIB = lignes 1 à 4 du pas, convention de B16),
      valeur publiée ;
    - (d) |r̂*_H − r̄_α(3 %)| ≤ 0,01 point, r̂*_H d'ouverture du pas H, r̄_α(3 %) calculé par
      `outils/etat_stationnaire.py` (`mesure_alpha`, lecture (α)) au ζ de la table.
    Contrôle d'arrivée : à H′ = H − 1 362, chaque grandeur s'écarte de sa valeur à H d'au plus
    0,1 fois son seuil ((c) : |m_{H′}/m_H − 1|), sinon « non concluant (horizon) ». Arrêt du
    moteur : « non mesurable »."""
    (choc, arret), (controle, arret_c) = cible_relevee
    if arret is not None or arret_c is not None:
        motif = f"non mesurable (choc : {arret!r} ; contrôle : {arret_c!r})"
        publier(f"E-8a ({ETIQUETTE})", [motif])
        pytest.fail(motif)
    sentier = socle.sentier(PI_DU_BANC)
    tables = socle.parametres_du_sentier(sentier)
    assert tables.investissement.zeta == sentier.par.zeta
    r_alpha = socle.script().mesure_alpha(sentier.par, PI_RELEVEE, N_A)["r_alpha"]
    g, g_prime = (_grandeurs_e8a(choc, controle, fin) for fin in (H_E8A, H_PRIME_E8A))
    ecarts = {"a": abs(g["a"]), "b": abs(g["b"]), "c": abs(g["c"]),
              "d": abs(g["r_hat"] - r_alpha)}
    seuils = {"a": SEUIL_E8A_A, "b": SEUIL_E8A_B, "c": SEUIL_E8A_C, "d": SEUIL_E8A_D}
    arrivee = {"a": abs(g["a"] - g_prime["a"]), "b": abs(g["b"] - g_prime["b"]),
               "c": abs(g_prime["m"] / g["m"] - 1.0),
               "d": abs(g["r_hat"] - g_prime["r_hat"])}
    arrivee_atteinte = all(arrivee[k] <= FACTEUR_D_ARRIVEE * seuils[k] for k in seuils)
    verdicts = {k: ("tenu" if ecarts[k] <= seuils[k] else "non tenu") for k in seuils}
    publier(f"E-8a (fiche 8, cible relevée), marche π*_0 = 3 %, H = {H_E8A} pas, moyennes sur "
            f"[H − 12 ; H − 1] ({ETIQUETTE})", [
                f"π̄_choc = {g['pi_bar'][0]:.10f}, π̄_c = {g['pi_bar'][1]:.10f} ; (a) "
                f"|(π̄_choc − π̄_c) − 0,01| = {ecarts['a']:.3e} (seuil 1e−6) : {verdicts['a']}",
                f"U_choc = {g['u'][0]:.10f}, U_c = {g['u'][1]:.10f} ; (b) |U_choc − U_c| = "
                f"{ecarts['b']:.3e} (seuil 1e−6) : {verdicts['b']}",
                f"M/(12 PIB) : choc {g['m']:.10f}, contrôle {g['m_c']:.10f} ; (c) "
                f"|m_H/m_{{H−60}} − 1| = {ecarts['c']:.3e} (seuil 1e−6) : {verdicts['c']}",
                f"r̂*_H = {100 * g['r_hat']:.6f} %, r̄_α(3 %) = {100 * r_alpha:.6f} % (ζ = "
                f"{sentier.par.zeta:g}) ; (d) |r̂*_H − r̄_α| = {100 * ecarts['d']:.3e} point "
                f"(seuil 0,01 point) : {verdicts['d']}",
                f"contrôle d'arrivée à H′ = {H_PRIME_E8A} (au plus 0,1 seuil) : "
                + " ; ".join(f"({k}) {arrivee[k]:.2e}" for k in seuils)
                + (" : atteinte" if arrivee_atteinte else " : non concluant (horizon)")])
    assert arrivee_atteinte, ("non concluant (horizon)", arrivee)
    assert all(v == "tenu" for v in verdicts.values()), (verdicts, ecarts)


def bloc_8_a_taux_tenu(taux_directeur, taux_neutre):
    """Bloc 8 réel dont la phase 1 fixe le taux directeur par `taux_directeur(i^règle)` et le
    taux neutre suivant par `taux_neutre` (signature de `bloc_8.taux_neutre_suivant`) ;
    sous-classe sans attribut d'instance, même déclaration (composition dans `tests/`, précédent
    `bloc_8_compose` de #131, jamais un drapeau dans `src/`, F1). Le corps est une copie de
    `BanqueCentrale.phase_1` où seuls i_CB = i^règle et l'appel de BC2 changent : sa fidélité
    est soumise à K2 (`test_e8b_k2_sous_classe_neutre_au_bit`). i^règle reste calculé (BC1) et
    écrit ; BC3 et BC4 inchangées. Le taux étant exogène, un écart de taux du joueur
    (`ecart_taux`) non nul est refusé par `ValueError`, jamais ignoré en silence : une erreur
    d'essai, ni `ArretMoteur` ni `ArretNoyau`, que les bancs rattrapent."""

    def phase_1(self, vue):
        if (ecart := vue.lire("ecart_taux")) != 0.0:
            raise ValueError(f"bloc 8 à taux tenu : écart de taux {ecart!r} au pas "
                             f"{vue.ouverture.t}, sans effet sur un taux exogène ; refusé")
        table = vue.parametres.banque_centrale
        pi_prec = vue.glissement()
        pi_etoile = vue.ouverture.pi_etoile
        r_hat = vue.ouverture.r_hat_etoile
        i_regle = bloc_8.taux_indique_par_la_regle(r_hat, pi_etoile, pi_prec, table.a_pi)
        i_CB = taux_directeur(i_regle)
        vue.ecrire_pas("i_regle", i_regle)
        vue.ecrire_pas("i_CB", i_CB)
        vue.ecrire_etat("r_hat_etoile",
                        taux_neutre(r_hat, pi_prec, pi_etoile, par_pas(table.a_I)))
        vue.ecrire_etat("pi_e", bloc_8.anticipation_suivante(vue.ouverture.pi_e, pi_prec,
                                                             par_pas(table.lambda_e)))
        vue.ecrire_etat("pi_etoile", bloc_8.cible_suivante(pi_etoile))
        vue.ecrire_pas("theta_CB", bloc_8.part_a_l_emission(table.theta_CB))
        i_pas = par_pas(TauxDeFlux(i_CB))
        vue.ecrire_pas("Pi_CB", bloc_8.resultat(i_pas, vue.ouverture.B_CB, i_pas,
                                                vue.ouverture.L_CB, i_pas, vue.ouverture.Res))

    return type("BanqueCentraleATauxTenu", (BanqueCentrale,),
                {"__slots__": (), "phase_1": phase_1})()


def _avec_bloc_8(socle, bloc):
    """Socle complet dont le bloc 8 est `bloc` ; `socle` n'est plus lu, des outils le passent."""
    return tuple(bloc if b.declaration.radical == "banque_centrale" else b
                 for b in assemblage.blocs_du_socle_complet())


def _taux_neutre_inchange(r_hat, pi_prec, pi_etoile, a_I_pas):
    """BC2 hors de la boucle (E-8b, lecture (i), P329) : r̂*_{t+1} = r̂*_t."""
    return r_hat


def test_e8b_k2_sous_classe_neutre_au_bit(socle):
    """K2 de E-8b (fidélité au bit de la copie de `phase_1`) : `bloc_8_a_taux_tenu` muni de
    i_CB = i^règle et de BC2 réelle (`bloc_8.taux_neutre_suivant`) reproduit au bit le bloc 8
    réel, π* = 2 %, Δ = +0,01 sur π^e_0 (trajectoire hors de l'état stationnaire), 720 pas : à
    chaque pas, états de fin de pas (tous les champs du schéma), variables du pas, grandeurs
    d'ouverture et montants exécutés de chaque ligne (et leurs termes), flottants comparés par
    `float.hex` (`_au_bit` de #131). Le chemin surchargé est pris : `phase_1` de la sous-classe
    n'est pas celle du bloc réel, et une variante non neutre (i_CB = i^règle relevé d'un ulp)
    écarte i_CB du bloc réel dès le pas 0 sur le même ordonnanceur."""
    sc = _socle_complet()
    sentier = socle.sentier(PI_DU_BANC)
    tables = socle.parametres_du_sentier(sentier)
    compose = bloc_8_a_taux_tenu(lambda i_regle: i_regle, bloc_8.taux_neutre_suivant)
    assert type(compose) is not BanqueCentrale and isinstance(compose, BanqueCentrale)
    assert type(compose).phase_1 is not BanqueCentrale.phase_1
    pas_0 = []
    for bloc in (BanqueCentrale(), bloc_8_a_taux_tenu(lambda i_regle: math.nextafter(i_regle, 1.0),
                                                      bloc_8.taux_neutre_suivant)):
        releve = sc.Releve()
        ordo.executer_pas(socle.etat_initial(sentier, choc_pi_e0=0.01), assemblage.entrees_du_tour(),
                          ordo.assembler(PHASES, _avec_bloc_8(socle, bloc), tables,
                                         assemblage.ENTREES_DU_SOCLE), releve)
        pas_0.append(releve.pas[0]["variables"]["i_CB"])
    assert pas_0[1] == math.nextafter(pas_0[0], 1.0), pas_0
    suites = []
    for blocs_du_banc in (assemblage.blocs_du_socle_complet(), _avec_bloc_8(socle, compose)):
        o = ordo.assembler(PHASES, blocs_du_banc, tables, assemblage.ENTREES_DU_SOCLE)
        etat = socle.etat_initial(sentier, choc_pi_e0=0.01)
        releve = sc.Releve()
        for _ in range(NB_PAS_K2_E8B):
            etat = ordo.executer_pas(etat, assemblage.entrees_du_tour(), o, releve)
        suites.append([sc._au_bit({**{k: v for k, v in p.items() if k != "etat"},
                                   "etat": [getattr(p["etat"], c) for c in schema.CHAMPS]})
                       for p in releve.pas])
    reel, compose_ = suites
    assert len(reel) == len(compose_) == NB_PAS_K2_E8B
    for t, (a, b) in enumerate(zip(reel, compose_)):
        assert a == b, f"pas {t}"


def test_bloc_8_a_taux_tenu_refuse_un_ecart_de_taux(socle):
    """Taux exogène : un écart de taux du joueur non nul est refusé par `ValueError` au pas même, des
    deux signes, et n'est ni un `ArretMoteur` ni un `ArretNoyau`, qu'un banc publierait comme un
    arrêt du modèle ; l'écart nul s'exécute. Mutation : écart ignoré en silence."""
    sentier = socle.sentier(PI_DU_BANC)
    o = ordo.assembler(PHASES, _avec_bloc_8(socle, bloc_8_a_taux_tenu(
        lambda i_regle: 0.02, _taux_neutre_inchange)), socle.parametres_du_sentier(sentier),
        assemblage.ENTREES_DU_SOCLE)
    etat = assemblage.derouler(socle.etat_initial(sentier), 2, o, ObservateurNul())
    for ecart in (0.01, -0.01):
        with pytest.raises(ValueError, match="écart de taux .* au pas 2.*taux exogène") as refus:
            assemblage.derouler(etat, 1, o, ObservateurNul(),
                                lambda t: assemblage.entrees_du_tour(ecart_taux=ecart))
        assert not isinstance(refus.value, (ArretMoteur, ArretNoyau))


class _ReleveDeE8b:
    """Observateur léger de E-8b : par pas t, P_t (tête du registre t + 1), i_CB,t, i^règle_t
    et r̂*_{t+1}."""

    __slots__ = ("prix", "i_cb", "i_regle", "r_hat")

    def __init__(self, etat):
        self.prix = list(reversed(etat.registre_prix))  # P_k, k = −13, …, H − 1 (indice k + 13)
        self.i_cb = []
        self.i_regle = []
        self.r_hat = [etat.r_hat_etoile]

    def relever(self, e):
        if type(e) is FinDePas:
            v = dict(e.variables_du_pas)
            self.prix.append(e.etat.registre_prix[0])
            self.i_cb.append(v["i_CB"])
            self.i_regle.append(v["i_regle"])
            self.r_hat.append(e.etat.r_hat_etoile)

    def glissement(self, t):
        """g_t = P_t/P_{t−12} − 1, fraction par an."""
        return self.prix[t + 13] / self.prix[t + 1] - 1.0


@pytest.fixture(scope="module")
def persistance(socle):
    """(choc, contrôle, i_CB,0, arrêts) de E-8b : bloc 8 à taux tenu (i_CB,0 − 0,01, BC2 hors
    de la boucle) et contrôle apparié (bloc 8 réel), φ = 1, 2 400 pas."""
    sentier = socle.sentier(PI_DU_BANC)
    tables = socle.parametres_du_sentier(sentier)
    assert tables.finances_publiques.phi == 1.0  # C-HS
    i_cb_0 = (1.0 + sentier.par.rbar) * (1.0 + PI_DU_BANC) - 1.0
    tenu = bloc_8_a_taux_tenu(lambda i_regle: i_cb_0 - BAISSE_TENUE, _taux_neutre_inchange)
    rendus = []
    for blocs_du_banc in (_avec_bloc_8(socle, tenu), assemblage.blocs_du_socle_complet()):
        o = ordo.assembler(PHASES, blocs_du_banc, tables, assemblage.ENTREES_DU_SOCLE)
        etat = socle.etat_initial(sentier)
        releve = _ReleveDeE8b(etat)
        _, arret = _arreter_ou_mener(etat, o, releve, H_E8B, assemblage.entrees_du_tour())
        rendus.append((releve, arret))
    return rendus[0], rendus[1], i_cb_0


def _classer_e8b(e):
    """Classement de E-8b (publié sans verdict) sur la série e_t, t = 0, …, 2 399 : « nouveau
    palier » si |ē| ≥ 1e−3, ē moyenne de e sur [2 340 ; 2 400[, et si les moyennes de e sur
    [2 280 ; 2 340[ et [2 340 ; 2 400[ diffèrent de moins de 1e−5 ; « retour » si
    |e_2399| < 1e−3 ; « dérive continue » sinon. Rend (classe, moyennes des deux fenêtres)."""
    m1, m2 = (math.fsum(e[k] for k in f) / len(f) for f in FENETRES_DU_PALIER)
    if abs(m2) >= SEUIL_PALIER and abs(m1 - m2) < SEUIL_PLAT:
        return "nouveau palier", (m1, m2)
    if abs(e[H_E8B - 1]) < SEUIL_PALIER:
        return "retour", (m1, m2)
    return "dérive continue", (m1, m2)


def _racine_lente(e):
    """Réserve de portée de `monnaie` (sans verdict) : moyennes de e par fenêtres de 60 pas de
    1 800 à 2 400 et rapports des accroissements successifs (Δm_{k+1}/Δm_k, par 60 pas)."""
    m = [math.fsum(e[k] for k in f) / len(f) for f in FENETRES_DE_LA_RACINE_LENTE]
    d = [b - a for a, b in zip(m, m[1:])]
    return m, [b / a if a != 0.0 else math.nan for a, b in zip(d, d[1:])]


def test_classer_e8b_sur_des_series_synthetiques():
    """Classement de E-8b sur des séries construites : palier plat, retour, dérive."""
    assert _classer_e8b([2e-3] * H_E8B)[0] == "nouveau palier"
    assert _classer_e8b([0.0] * H_E8B)[0] == "retour"
    assert _classer_e8b([1e-6 * t for t in range(H_E8B)])[0] == "dérive continue"


def test_e8b_persistance_lecture_i(persistance, publier):
    """E-8b (fiche 8, persistance, lecture (i), P329 ; critère écrit avant l'essai, historique,
    partie J, `17c26c2`) : sous-classe du bloc 8 (`bloc_8_a_taux_tenu`, K2), i_CB,t = i_CB,0 −
    0,01 pour tout t, i_CB,0 = (1 + r̄)(1 + π*) − 1 ; i^règle publié ; r̂* inchangé (BC2 hors de
    la boucle) ; BC3 et BC4 inchangées ; φ = 1 (C-HS). Grandeur e_t = g_t − g_t,c,
    g = P_t/P_{t−12} − 1 (fraction par an), contre le contrôle apparié (bloc 8 réel).
    - V1 : premier pas où |e_t| > 1e−12 au plus le pas 2 (tour 3), signe + ;
    - V2 : g_119 − π* ≥ 0,001 (tour 120) ; e_119 publié ;
    - classement publié sans verdict, sur 2 400 pas (`_classer_e8b`), libellé « ancien critère
      (2 400 pas), sans verdict » (P547 ; classement en vigueur à H = 7 954 :
      `outils/mesures_longues.py`, #211) ; e publié aux tours 3, 12, 60, 120 et 2 400.
    Réserve de portée de `monnaie` (publiée sans verdict, à côté du classement) : moyennes de e
    par fenêtres de 60 pas de 1 800 à 2 400 et rapports des accroissements successifs
    (`_racine_lente`) ; classement selon le critère écrit avant l'essai ; horizon de 2 400 pas
    ≈ 6 demi-vies de la racine lente ; ē lu comme la moyenne de e sur [2 340 ; 2 400[ (lecture
    de `monnaie` avant l'essai). Arrêt du moteur : « non mesurable »."""
    (choc, arret), (controle, arret_c), i_cb_0 = persistance
    if arret is not None or arret_c is not None:
        motif = (f"non mesurable (choc : arrêt au pas {len(choc.i_cb)}, {arret!r} ; "
                 f"contrôle : {arret_c!r})")
        publier(f"E-8b ({ETIQUETTE_E8B})", [motif])
        pytest.fail(motif)
    assert all(i == i_cb_0 - BAISSE_TENUE for i in choc.i_cb)
    assert all(r == choc.r_hat[0] for r in choc.r_hat)
    e = [choc.glissement(t) - controle.glissement(t) for t in range(H_E8B)]
    premier = next((t for t, x in enumerate(e) if abs(x) > SEUIL_PREMIER_ECART), None)
    v1 = premier is not None and premier <= PAS_MAX_DU_PREMIER_ECART and e[premier] > 0.0
    g_119 = choc.glissement(PAS_V2)
    v2 = g_119 - PI_DU_BANC >= SEUIL_V2
    classe, (m1, m2) = _classer_e8b(e)
    moyennes, rapports = _racine_lente(e)
    publier(f"E-8b (fiche 8, persistance, lecture (i), P329), i_CB tenu à i_CB,0 − 1 point = "
            f"{100 * (i_cb_0 - BAISSE_TENUE):.4f} %, H = {H_E8B} pas ({ETIQUETTE_E8B})", [
                f"i_CB,0 = (1 + r̄)(1 + π*) − 1 = {100 * i_cb_0:.6f} % ; i_CB du contrôle au "
                f"pas 0 = {100 * controle.i_cb[0]:.6f} %",
                "i^règle (choc) : " + " ; ".join(
                    f"pas {t} : {100 * choc.i_regle[t]:.4f} %" for t in (0, *PAS_PUBLIES_E8B)),
                (f"V1 : premier pas où |e_t| > 1e−12 : {premier} (tour {premier + 1}), e = "
                 f"{e[premier]:+.3e}" if premier is not None else "V1 : aucun écart")
                + f" (au plus le pas 2, signe +) : {'tenu' if v1 else 'non tenu'}",
                f"V2 : g_119 − π* = {100 * (g_119 - PI_DU_BANC):+.4f} point (≥ 0,1 point) : "
                f"{'tenu' if v2 else 'non tenu'} ; e_119 = {e[PAS_V2]:+.6e}",
                "e_t : " + " ; ".join(f"tour {t + 1} : {e[t]:+.6e}" for t in PAS_PUBLIES_E8B),
                f"ancien critère (2 400 pas) : moyennes de e sur [2 280 ; 2 340[ et "
                f"[2 340 ; 2 400[ (ē) : {m1:+.6e}, {m2:+.6e} "
                f"(écart {abs(m1 - m2):.2e}) ; classement : ancien critère (2 400 pas), sans "
                f"verdict : {classe}",
                "moyennes de e par fenêtres de 60 pas de 1 800 à 2 400 (sans verdict) : "
                + " ; ".join(f"[{f.start} ; {f.stop}[ : {x:+.6e}"
                             for f, x in zip(FENETRES_DE_LA_RACINE_LENTE, moyennes)),
                "rapports des accroissements successifs, par 60 pas (sans verdict) : "
                + " ; ".join(f"{q:.3f}" for q in rapports),
                "ancien critère : classement selon le critère écrit avant l'essai ; horizon de "
                "2 400 pas ≈ 6 demi-vies de la racine lente ; ē lu comme la moyenne de e sur "
                "[2 340 ; 2 400[ (lecture de `monnaie` avant l'essai)"])
    assert v1, (premier, e[:4])
    assert v2, g_119

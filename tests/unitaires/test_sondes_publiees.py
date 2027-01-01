"""Tests de l'outil `outils/sondes_publiees.py` (#310), sur des fenêtres courtes : les sondes entières
(environ deux minutes) se lancent par la commande de l'outil.

Chaque test énonce une propriété ; la mutation qu'il tue est nommée dans sa docstring.
"""

import dataclasses
import importlib.util
import math
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from nations.blocs import finances_publiques
from nations.moteur import formes_stationnaires
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.scenarios import stationnaire

RACINE = Path(__file__).resolve().parents[2]
INSTANCES_PAR_PAS = 276  # 8 clôtures à lignes : 47 lignes, 40 colonnes, 88 postes, 94 portes ; phase 9 : 7


@pytest.fixture(scope="module")
def sp():
    nom = "sondes_publiees"
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / "sondes_publiees.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


# --------------------------------------------------------------------------
# Publication et lectures pures
# --------------------------------------------------------------------------


def test_code_de_sortie_strict(sp):
    """Verdict non tenu ou chiffre non reproduit : code 1 ; ligne d'information : sans effet
    (mutation : code 0 inconditionnel, information comptée)."""
    tenu, perdu = sp.verdict("v", []), sp.verdict("v", [("cas", 3)])
    assert sp.publier([tenu, sp.information("i", "0,5")])[1] == 0
    lignes, code = sp.publier([tenu, perdu])
    assert code == 1 and "non reproduit" in lignes[1] and "('cas', 3)" in lignes[1]
    assert sp.publier([sp.decimal("x", "0,339", 0.3396)])[1] == 1
    assert sp.publier([sp.scientifique("x", ("1,39", -17), 3.08e-17)])[1] == 1


def test_grandeur_d_arrondi_signalee_sans_effet_sur_le_code(sp):
    """Un écart d'une grandeur de pur arrondi est imprimé et décompté, code 0 ; le même écart sur une
    grandeur macroscopique échoue (mutation : écart masqué, ou marque ignorée)."""
    c = sp.scientifique("x", ("1,39", -17), 3.08e-17)
    lignes, code = sp.publier([sp.arrondi(c)])
    assert code == 0 and "non reproduit" in lignes[0] and "0 retrouvées sur 1" in lignes[-1]
    assert sp.publier([c])[1] == 1


def _arret(sp, **champs):
    return {**dict.fromkeys(("t", "phase", "regle", "secteur", "ligne", "terme", "moyen", "etape",
                           "bloc", "nom")),
            "type": "DefautComptable", "texte": "défaut", "residu": 1e-17, "echelle": 1e-6, "t": 3,
            "phase": "6", **champs}


def test_defaut_de_la_banque_centrale(sp):
    """Clôture de M^G, Res ou L^CB, secteur, ou porte d'une ligne dont elle est partie ; ni un autre
    poste, ni une autre ligne, ni un refus du moteur (mutation : toute clôture de poste admise)."""
    poste, porte = idt.CLOTURE_POSTE.nom, idt.VARIATION_MONNAIE_CENTRALE.nom
    oui = [dict(regle=poste, secteur="banque_centrale", terme=q) for q in ("M_G", "Res", "L_CB")]
    oui += [dict(regle=idt.TOLERANCE_CUMULEE.nom, secteur="banque_centrale"), dict(regle=porte, ligne="20")]
    non = [dict(regle=poste, secteur="menages", terme="D_H"), dict(regle=porte, ligne="1"),
           dict(regle=idt.TOLERANCE_CUMULEE.nom, secteur="banque"), dict(type="RefusDuMoteur")]
    assert all(sp._est_de_la_banque_centrale(_arret(sp, **c)) for c in oui)
    assert not any(sp._est_de_la_banque_centrale(_arret(sp, **c)) for c in non)


def test_verdict_faux_publie_sans_interruption(sp, monkeypatch):
    """Mesures dégénérées : la sonde publie « non tenu » et rend 1 au lieu de lever (mutation : `min` ou
    `max` d'une liste vide, champs lus sur une absence d'arrêt)."""
    monkeypatch.setattr(sp, "mesurer_regles", lambda *cas: (None, None))
    monkeypatch.setattr(sp, "mesurer_masquage", lambda banc: ([], [], None))
    monkeypatch.setattr(sp, "mesurer_forme", lambda *cas: {"arret": None, "E1": [], "E6": []})
    monkeypatch.setattr(sp, "mesurer_sans_choc", lambda *cas: {
        f: (True, 0.0) for f in sp.FORMES_E8 if f != sp.ANTERIEURE})
    for sonde in (sp.ancienne_regle, sp.masquage, sp.encaisse_visee):
        lignes, code = sp.publier(sonde(1))
        assert code == 1 and any("non tenu" in l for l in lignes), sonde


@pytest.fixture
def arrets_connus(sp, monkeypatch):
    """Liste construite des refus connus, celle d'avant #340 : les tests du jugement ne dépendent pas de la
    liste en vigueur, vide."""
    connus = {(sp.EN_VIGUEUR, sp.BANC_195, 0.4, pi): t for pi, t in ((0.0, 114), (0.02, 113), (0.10, 114))}
    monkeypatch.setattr(sp, "ARRETS_CONNUS", connus)
    return connus


def _mesure_de_rejeu(sp, cas):
    """Mesure de rejeu sans défaut : fenêtre entière, ou refus connu (#247) à son pas."""
    t = sp.ARRETS_CONNUS.get(cas)
    arret = None if t is None else _arret(sp, type="RefusDuMoteur", t=t, etape="5", bloc="investissement",
                                          nom="ti")
    return {"pas": sp.PAS_COURT if t is None else t, "instances": 1, "bit": 0, "exact_non_nul": 0,
            "borne": 0.1, "borne_195": 0.1, "borne_spec": 0.1, "arret": arret}


@pytest.mark.parametrize("rang, defaut, code", [
    (0, {}, 0),
    (0, {"pas": 1, "arret": dict(t=1)}, 1),  # arrêt au pas 1 (défaut comptable)
    (0, {"pas": 119}, 1),  # pas manquant sans arrêt
    (3, {"pas": 113, "arret": dict(type="RefusDuMoteur", t=113, etape="5", bloc="investissement", nom="ti")}, 1),
    (3, {"pas": 114, "arret": dict(type="RefusDuMoteur", t=114, etape="5", bloc="prix", nom="p")}, 1),
    (3, {"pas": 120, "arret": None}, 1),  # refus connu disparu : la liste est à lever
])
def test_rejeu_exact_juge_les_pas_et_les_arrets(sp, arrets_connus, monkeypatch, rang, defaut, code):
    """#331 : dans une seule configuration, un arrêt, un pas manquant, un refus connu à un autre pas,
    d'une autre nature ou disparu est « non tenu », code 1, les autres verdicts restant tenus (mutation :
    arrêt relevé et jamais lu)."""
    vise = (sp.EN_VIGUEUR, *sp.CONFIGURATIONS[rang])
    assert (vise in sp.ARRETS_CONNUS) == (rang == 3)
    if defaut.get("arret"):
        defaut = defaut | {"arret": _arret(sp, **defaut["arret"])}
    monkeypatch.setattr(sp, "mesurer_rejeu",
                        lambda *cas: _mesure_de_rejeu(sp, cas) | (defaut if cas == vise else {}))
    lignes, rendu = sp.publier(sp.rejeu_exact(1))
    assert rendu == code
    assert [("pas clos et rejoués dans" in l) for l in lignes if "mesuré non tenu" in l] == [True] * code


def test_libelles_du_rejeu_disent_les_pas_clos(sp, arrets_connus, monkeypatch):
    """Le verdict de fenêtre dit les configurations arrêtées, tirées d'`ARRETS_CONNUS` et non écrites en dur ;
    les trois verdicts suivants portent « les pas clos » (mutation : décompte ou pas littéral)."""
    monkeypatch.setattr(sp, "mesurer_rejeu", lambda *cas: _mesure_de_rejeu(sp, cas))
    lignes = sp.publier(sp.rejeu_exact(1))[0]
    assert any("[publication] 120 pas clos et rejoués dans chacune des 12 configurations, sans arrêt" in l
               for l in lignes)
    assert any("[en vigueur] 120 pas clos et rejoués dans 9 configurations sur 12 ; les 3 autres (banc de #195, "
               "θ_Tr = 0,4) arrêtées par le refus connu de #247, au pas attendu (114, 113, 114)" in l for l in lignes)
    assert sum("pas clos" in l for l in lignes if "verdict :" in l) == 2 * 4
    monkeypatch.setattr(sp, "ARRETS_CONNUS", {(sp.EN_VIGUEUR, sp.VOLET_2, 0.2, pi): t
                                              for pi, t in ((0.0, 7), (0.02, 9))})
    assert sp._libelle_de_la_fenetre(sp.EN_VIGUEUR).endswith(
        "dans 10 configurations sur 12 ; les 2 autres (volet 2 de #154, θ_Tr = 0,2) arrêtées par le refus connu "
        "de #247, au pas attendu (7, 9)")


def test_aucun_arret_connu_en_vigueur(sp, monkeypatch):
    """Depuis #340, aucun refus connu : le libellé en vigueur dit les douze configurations sans arrêt, et un arrêt
    de #247 qui reviendrait serait « non tenu » (mutation : ancienne liste gardée)."""
    assert sp.ARRETS_CONNUS == {}
    monkeypatch.setattr(sp, "mesurer_rejeu", lambda *cas: _mesure_de_rejeu(sp, cas))
    lignes, code = sp.publier(sp.rejeu_exact(1))
    assert code == 0 and any("[en vigueur] 120 pas clos et rejoués dans chacune des 12 configurations, sans arrêt"
                             in l for l in lignes)
    vise = (sp.EN_VIGUEUR, sp.BANC_195, 0.4, 0.02)
    arret = _arret(sp, type="RefusDuMoteur", t=113, etape="5", bloc="investissement", nom="ti")
    monkeypatch.setattr(sp, "mesurer_rejeu", lambda *cas: _mesure_de_rejeu(sp, cas) | (
        {"pas": 113, "arret": arret} if cas == vise else {}))
    assert sp.publier(sp.rejeu_exact(1))[1] == 1


def test_repartition_dans_l_ordre_des_cas(sp):
    """Même liste ordonnée à un et à deux processus (mutation : résultats dans l'ordre d'arrivée)."""
    cas = [(k, 7) for k in range(20)]
    assert sp.repartir(divmod, cas, 1) == sp.repartir(divmod, cas, 2) == [divmod(*c) for c in cas]


def test_fenetre_part_de_la_borne_et_ecart_d_etat(sp):
    """Libellé des pas ; erreur rapportée à γ_{n−1} F, infinie devant une borne nulle."""
    assert [sp.fenetre(p) for p in ([], [12], [1, 2, 3], [1, 3])] == ["aucun", "12", "1 à 3", "1, 3"]
    assert sp.part_de_la_borne(2.0 ** -53, 2, 1.0) == pytest.approx(1.0)
    assert sp.part_de_la_borne(0.0, 1, 0.0) == 0.0
    assert sp.part_de_la_borne(1e-30, 1, 1.0) == math.inf


def test_operandes_comptes_une_fois_par_chaine(sp):
    """x − (y + z) : trois opérandes, |x| + |y| + |z| (mutation : soustraction des valeurs absolues)."""
    x, y, z = (sp.DECOMPTE[0](v) for v in (3.0, -1.0, 2.0))
    r = x - (y + z)
    assert (r.n, r.f) == (3, 6.0)


def test_formes_de_e8(sp):
    """Sans plafond, sous intérêts et résultat positifs, toutes les formes coïncident ; sous intérêts
    négatifs sans paiement, R est négative et les formes à lecture de signe sont nulles ; seules les
    formes visées ou dues lisent la part plafonnée (mutation : formes interverties)."""
    f = sp.FORMES_E8
    assert {g(1.0, 2.0, 1.0, 0.5, 0.25, 2.0, 2.0, 1.0, 1.0) for g in f.values()} == {3.5}
    negatifs = {nom: g(1.0, 0.0, 0.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0) for nom, g in f.items()}
    assert {n for n, v in negatifs.items() if v < 0.0} == {sp.ANTERIEURE, "A", "R"}
    plafonnes = {nom: g(1.0, 2.0, 0.0, 0.0, 0.0, 5.0, 2.0, 0.0, 0.0) for nom, g in f.items()}
    assert {n for n, v in plafonnes.items() if v == 2.0} == {sp.ANTERIEURE, "D"}
    assert {v for v in plafonnes.values()} == {2.0, 5.0}


# --------------------------------------------------------------------------
# Bancs et substitutions
# --------------------------------------------------------------------------


def test_banc_de_la_publication(sp):
    """Le banc de la publication porte λ_e d'alors et l'état initial d'avant 0e5f1ff, à quelques ulp de
    celui du moteur ; le résolveur est rétabli (mutation : bancs confondus, substitution non défaite)."""
    assert sp.sentier(sp.PUBLICATION, 0.02).par.lambda_e == sp.LAMBDA_E_PUBLICATION
    assert sp.sentier(sp.EN_VIGUEUR, 0.02).par.lambda_e != sp.LAMBDA_E_PUBLICATION
    modules = (formes_stationnaires, stationnaire)
    origine = [(m.facteurs, m.rho_IN, m.rho_K) for m in modules]
    ancien, present = (sp.derouler(b, 0.10, 0)[1] for b in (sp.PUBLICATION, sp.EN_VIGUEUR))
    assert ancien.D_H != present.D_H and ancien.D_H == pytest.approx(present.D_H, rel=1e-13)
    assert origine == [(m.facteurs, m.rho_IN, m.rho_K) for m in modules]


def test_regle_anterieure_arrete_la_ou_la_regle_en_vigueur_passe(sp):
    """Volet 2 de #154, θ_Tr = 0,3, π* = 0 : arrêt au bilan de la banque centrale sur un résidu
    d'arrondi sous |r| ≤ ε S, aucun sur la même fenêtre sous la règle en vigueur ; le noyau est rétabli (mutation : substitution
    sans effet, ou non défaite)."""
    avant = idt.dans_la_tolerance, idt.verifier_tolerance_cumulee, finances_publiques.encaisse_visee
    with sp.regle_anterieure():
        a = sp.resume_de_l_arret(sp.derouler_configuration(
            sp.PUBLICATION, sp.VOLET_2, 0.3, 0.0, 12, forme=sp.ANTERIEURE)[2])
    assert sp._est_de_la_banque_centrale(a) and abs(a["residu"]) < 1e-14
    assert sp.derouler_configuration(sp.PUBLICATION, sp.VOLET_2, 0.3, 0.0, 12,
                                     forme=sp.ANTERIEURE)[2] is None
    assert avant == (idt.dans_la_tolerance, idt.verifier_tolerance_cumulee,
                     finances_publiques.encaisse_visee)


def test_sonde_masquage_entiere(sp):
    """La sonde la plus courte, en entier : chiffres et verdicts retrouvés."""
    lignes, code = sp.publier(sp.masquage(1))
    assert code == 0, lignes


def test_forme_anterieure_arretee_forme_du_moteur_sans_cliquet(sp):
    """T1, π* = 0 : arrêt de caisse non arrondi au pas 13 sous la forme antérieure de E8, ni arrêt ni
    cliquet sous celle du moteur (mutation : `encaisse_visee` non substituée)."""
    ancien = sp.mesurer_forme(sp.PUBLICATION, sp.ANTERIEURE, sp.T1, 0.0)
    assert ancien["arret"]["t"] == 13 and sp._arret_de_caisse(ancien["arret"])
    assert sp._sans_cliquet(sp.mesurer_forme(sp.PUBLICATION, sp.MOTEUR, sp.T1, 0.0))


# Arrêts de caisse publiés sur le banc en vigueur (`ARRETS_DE_CAISSE_PUBLIES`) et qui n'y sont plus mesurés, à republier :
# (scénario, π*) → pas plafonnés par E1 sur 120 pas, sans arrêt. Vide depuis la republication de #340 (T2 à 2 %).
EN_ATTENTE_340: dict[tuple[str, float], str] = {}


def test_arrets_de_caisse_en_attente_de_republication(sp):
    """#340 : sur le banc en vigueur, les arrêts publiés de la forme antérieure de E8 sont ceux mesurés, hors de ceux
    d'`EN_ATTENTE_340`, qui vont au bout des 120 pas avec la fenêtre nommée ; le libellé du verdict dit les cas publiés.
    Mutations : arrêt attendu sans être lu ; banc de la publication mesuré à la place."""
    publies = sp.ARRETS_DE_CAISSE_PUBLIES[sp.EN_VIGUEUR]
    mesures = {cas: sp.mesurer_forme(sp.EN_VIGUEUR, sp.ANTERIEURE, *cas) for cas in publies}
    sans_arret = {cas: sp.fenetre(m["E1"]) for cas, m in mesures.items() if m["arret"] is None}
    assert sans_arret == EN_ATTENTE_340
    assert all(sp._arret_de_caisse(m["arret"]) for cas, m in mesures.items() if cas not in EN_ATTENTE_340)
    assert sp._libelle_des_arrets(sp.ARRETS_DE_CAISSE_PUBLIES[sp.PUBLICATION]) == "T2 à 2 %, T1 à 0 et 2 %"


def test_refus_total_sans_borne_surveillee(sp):
    """Refus total pendant 12 pas, π* = 0 : bornes surveillées inactives, Div_F entamé."""
    m = sp.mesurer_refus(sp.EN_VIGUEUR, 12, 0.0)
    assert not m["arrets"] and not any(m["actifs"].values())
    assert 0.0 < m["div_min"] < 1.0


# --------------------------------------------------------------------------
# Rejeu
# --------------------------------------------------------------------------


def test_rejeu_egal_au_bit_et_residu_exact_nul(sp):
    """Six pas du volet 2 : le rejeu flottant est celui du noyau, le rejeu exact est sans résidu, et des
    erreurs d'arrondi existent (mutation : ordre des lignes changé, instance omise, borne nulle)."""
    m = sp.mesurer_rejeu(sp.EN_VIGUEUR, sp.VOLET_2, 0.3, 0.02, nb_pas=6)
    assert (m["pas"], m["instances"], m["bit"], m["exact_non_nul"]) == (
        6, 6 * INSTANCES_PAR_PAS, 0, 0)
    assert 0.0 < m["borne_195"] <= m["borne"] <= 1.0 and 0.0 < m["borne_spec"] <= 1.0


def test_rejeu_exact_detecte_une_erreur_sous_la_tolerance(sp, monkeypatch):
    """Règlement asymétrique de 1e−13 en relatif (ligne 6, M^G), que la tolérance laisse passer au pas
    effondré : le rejeu exact le relève (mutation : rejeu exact nul par construction)."""
    releve, etat, _ = sp.derouler_configuration(sp.EN_VIGUEUR, sp.VOLET_2, 0.3, 0.02, 1)
    ligne = cat.LIGNE["6"]
    terme, = ligne.termes
    mute = dataclasses.replace(terme, reglement=tuple(
        (q, -(1.0 + 1e-13) if q == "M_G" else c) for q, c in terme.reglement))
    phase = cat.LIGNES_DE_LA_PHASE["6"]
    arguments = (*sp._positions_et_v_flux(etat), releve.clotures[0], sp.EXACTE)
    assert all(r[3] == 0 for r in sp.rejouer(*arguments)[0])
    monkeypatch.setitem(cat.LIGNES_DE_LA_PHASE, "6", tuple(
        dataclasses.replace(ligne, termes=(mute,)) if l is ligne else l for l in phase))
    fautifs = {(r[1], r[2]) for r in sp.rejouer(*arguments)[0] if r[3] != 0}
    assert (idt.SOMME_COLONNE.nom, "banque_centrale") in fautifs
    assert isinstance(sp.rejouer(*arguments)[0][0][3], Fraction)


def test_le_resolveur_du_banc_remplace_les_formes_dans_les_deux_modules(sp):
    """Sous le banc de la publication, le module des formes et le résolveur, qui les réexporte au
    script, portent les mêmes formes antérieures (mutation : une des deux substitutions retirée)."""
    noms = ("facteurs", "rho_IN", "rho_K")
    vigueur = {nom: getattr(formes_stationnaires, nom) for nom in noms}
    with sp.resolveur_du_banc(sp.PUBLICATION):
        for nom in noms:
            assert getattr(stationnaire, nom) is getattr(formes_stationnaires, nom)
            assert getattr(stationnaire, nom) is not vigueur[nom]
    for nom in noms:
        assert getattr(stationnaire, nom) is getattr(formes_stationnaires, nom) is vigueur[nom]

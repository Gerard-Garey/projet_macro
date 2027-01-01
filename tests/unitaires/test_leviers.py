"""Couche `nations.leviers` : catalogue, journal des entrées, contrôle de saisie (#56, #135, #242).

Contrat : ADR 0022, points 11 à 19, et annotation du 31/12/2026, point 5 (P702, P727 à P729),
écrits avant le code ; P734 à P736 ; P747 ; reprise d'une partie pendant un maintien (point 26, D4).
L'effet du levier sur le pas est jugé dans `test_assemblage.py`.
"""

import dataclasses
import math
import random

import pytest

from nations.assemblage import socle
from nations.etat.sauvegarde import charger, sauvegarder
from nations.etat.unites import UNITES
from nations.leviers import saisie
from nations.leviers.catalogue import CATALOGUE, ECART_TAUX
from nations.leviers.diagnostics import (
    CibleNonAdmise,
    HausseExcessive,
    OrdreInvalide,
    PasDejaJoue,
    RefusDeSaisie,
    TauxDecideNegatif,
)
from nations.leviers.journal import (
    Journal,
    Ordre,
    en_place_depuis,
    entrees_du_pas,
    ordre_en_vigueur,
)
from nations.moteur import ordonnanceur as ordo
from nations.moteur.diagnostics import DefautDeDeclaration
from nations.moteur.ordonnanceur import DeclarationDesEntrees
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.observation.observateur import FinDePas
from nations.scenarios import initial

E = "ecart_taux"
DECLARATION = socle.ENTREES_DU_SOCLE


def ordre(pas, valeur, pays="A", nom=E):
    return Ordre(pas, pays, nom, valeur)


def saisir(journal, o, *, pas_courant=0, cible=0.02, prescription=0.03):
    return saisie.saisir(journal, o, pas_courant=pas_courant, cible=cible,
                         prescription=prescription)


def alerte(pas, avant, apres):
    return saisie.AlerteDeHausse(seuil=0.03, pas=pas, valeur_en_place=avant, valeur=apres)


def alerte_de_baisse(pas, valeur, prescription=0.03):
    return saisie.AlerteDeBaisse(pas=pas, valeur=valeur, prescription=prescription,
                                 taux=prescription + valeur)


def ecarts(journal, nb, pays="A"):
    """Écart de taux donné au moteur à chacun des `nb` premiers pas."""
    return [dict(entrees_du_pas(journal, pays, t, DECLARATION).leviers)[E] for t in range(nb)]


# --------------------------------------------------------------------------
# Catalogue
# --------------------------------------------------------------------------


def test_catalogue_de_la_premiere_tranche():
    """Un seul levier, l'écart de taux ; unité, neutre, lecteur et borne décidés (M56, P702)."""
    assert dict(CATALOGUE) == {E: ECART_TAUX}
    assert ECART_TAUX.unite == "par an, taux de flux" and ECART_TAUX.unite in UNITES
    assert ECART_TAUX.bloc == "banque_centrale"
    assert type(ECART_TAUX.neutre) is float and math.copysign(1.0, ECART_TAUX.neutre) == 1.0
    assert ECART_TAUX.neutre == 0.0
    b = ECART_TAUX.borne
    assert (b.cible, b.seuil_d_alerte, b.hausse_max) == (0.02, 0.03, 0.04)


@pytest.mark.parametrize("champs", [
    {"nom": "écart"}, {"unite": "points"}, {"bloc": "marche"}, {"etiquettes": ()},
    {"etiquettes": ("regle",)}, {"source": ""}, {"neutre": math.nan}, {"neutre": 0}])
def test_declaration_de_levier_refusee(champs):
    with pytest.raises(DefautDeDeclaration):
        dataclasses.replace(ECART_TAUX, **champs)


@pytest.mark.parametrize("champs", [
    {"seuil_d_alerte": 0.05}, {"seuil_d_alerte": 0.0}, {"cible": math.nan}, {"cible": math.inf},
    {"cible": 0}, {"hausse_max": math.inf}, {"hausse_max": math.nan},
    {"seuil_d_alerte": math.nan}, {"source": ""}, {"source": None}])
def test_borne_de_saisie_refusee(champs):
    """Désordonnée, sans source, ou non finie : une cible NaN admettrait toute cible."""
    with pytest.raises(DefautDeDeclaration):
        dataclasses.replace(ECART_TAUX.borne, **champs)


# --------------------------------------------------------------------------
# Journal
# --------------------------------------------------------------------------


def test_journal_vide_donne_les_entrees_neutres():
    """Journal vide : neutre et zéro à tout pas, les entrées sans scénario du socle."""
    for t in (0, 1, 719):
        assert entrees_du_pas(Journal(), "A", t, DECLARATION) == ordo.EntreesDuTour(
            (("varsigma_L", 0.0), ("varsigma_B", 0.0)), ((E, 0.0),)) == socle.ENTREES_SANS_SCENARIO


def test_levier_maintenu_et_entree_de_scenario_d_un_seul_tour():
    """M55 : l'écart tient jusqu'à nouvel ordre ; ς_L ne vaut qu'à son pas."""
    j = Journal((ordre(2, 0.01), ordre(5, 0.0), ordre(3, 0.4, nom="varsigma_L")))
    assert ecarts(j, 7) == [0.0, 0.0, 0.01, 0.01, 0.01, 0.0, 0.0]
    refus = [dict(entrees_du_pas(j, "A", t, DECLARATION).scenario)["varsigma_L"]
             for t in range(6)]
    assert refus == [0.0, 0.0, 0.0, 0.4, 0.0, 0.0]


def test_ordres_d_un_pays_sans_effet_sur_un_autre():
    j = Journal((ordre(0, 0.01, "A"), ordre(1, -0.005, "B")))
    assert ecarts(j, 3, "A") == [0.01, 0.01, 0.01]
    assert ecarts(j, 3, "B") == [0.0, -0.005, -0.005]


def test_journal_independant_de_l_ordre_de_saisie():
    """Point 15 : même journal, trié par pas, pays puis nom, quel que soit l'ordre de saisie."""
    ordres = [ordre(t, 0.001 * t, p) for t in (0, 3, 10) for p in ("B", "A", "É")]
    ordres.append(ordre(3, 0.5, "A", "varsigma_B"))
    attendu = tuple(sorted(ordres, key=lambda o: (o.pas, o.pays, o.nom)))
    tirage = random.Random(20261231)
    for _ in range(20):
        tirage.shuffle(ordres)
        assert Journal(tuple(ordres)).ordres == attendu
    assert Journal(attendu) == Journal(tuple(ordres))


def test_journal_refuse_une_cle_en_double_et_une_hausse_hors_borne():
    """La construction directe (scénario, reprise) garde l'unicité et la hausse maximale."""
    with pytest.raises(OrdreInvalide, match="second ordre"):
        Journal((ordre(1, 0.01), ordre(1, 0.02)))
    with pytest.raises(HausseExcessive) as refus:
        Journal((ordre(4, 0.05),))
    assert (refus.value.nom, refus.value.tour, refus.value.limite) == (E, 5, 0.04)


@pytest.mark.parametrize("champs", [
    {"pas": -1}, {"pas": True}, {"pas": 1.0}, {"pays": ""}, {"pays": 1}, {"nom": "pi_etoile"},
    {"nom": ["x"]}, {"valeur": 1}, {"valeur": math.nan}, {"valeur": math.inf},
    {"valeur": -math.inf}, {"nom": "varsigma_L", "valeur": 1.5}])
def test_ordre_mal_forme_refuse(champs):
    with pytest.raises(OrdreInvalide):
        Ordre(**({"pas": 0, "pays": "A", "nom": E, "valeur": 0.01} | champs))


def test_ordre_non_declare_a_l_assemblage_refuse():
    """Un ordre qui resterait sans effet est refusé, même futur ; un levier sans neutre aussi."""
    with pytest.raises(OrdreInvalide, match="non déclarée"):
        entrees_du_pas(Journal((ordre(9, 0.01),)), "A", 0, DeclarationDesEntrees((), ()))
    with pytest.raises(DefautDeDeclaration):
        entrees_du_pas(Journal(), "A", 0, DeclarationDesEntrees((), ("theta_G",)))


def test_ordre_en_vigueur_date_la_decision_en_place():
    """Par pays : B décide aux mêmes tours que A, et entre eux."""
    j = Journal((ordre(2, 0.01), ordre(8, 0.02),
                 ordre(2, -0.01, "B"), ordre(5, 0.03, "B"), ordre(8, 0.0, "B")))
    assert [ordre_en_vigueur(j, "A", E, t) for t in (1, 2, 7, 8)] == [
        None, ordre(2, 0.01), ordre(2, 0.01), ordre(8, 0.02)]
    assert [ordre_en_vigueur(j, "B", E, t) for t in (1, 2, 7, 8)] == [
        None, ordre(2, -0.01, "B"), ordre(5, 0.03, "B"), ordre(8, 0.0, "B")]
    assert ordre_en_vigueur(j, "C", E, 8) is None


def test_duree_en_place_non_remise_a_zero_par_la_meme_valeur():
    """Répéter la valeur garde la date ; une autre valeur la fait repartir, retour compris."""
    j = Journal((ordre(2, 0.03), ordre(3, 0.0, "B"), ordre(4, 0.05 - 0.02), ordre(6, 0.03),
                 ordre(8, 0.01), ordre(9, 0.03)))
    assert [en_place_depuis(j, "A", E, t) for t in range(11)] == [0, 0, 2, 2, 2, 2, 2, 2, 8, 9, 9]
    # Règle suivie depuis le début, l'ordre neutre de B compris.
    assert en_place_depuis(j, "B", E, 7) == 0
    with pytest.raises(OrdreInvalide):
        en_place_depuis(j, "A", E, -1)


@pytest.mark.parametrize("appel", [
    lambda: Journal(None), lambda: Journal([]), lambda: Journal((None,)),
    lambda: entrees_du_pas(None, "A", 0, DECLARATION),
    lambda: entrees_du_pas(Journal(), "A", -1, DECLARATION),
    lambda: ordre_en_vigueur(None, "A", E, 0),
    lambda: ordre_en_vigueur(Journal(), "A", ["x"], 0),
    lambda: ordre_en_vigueur(Journal(), "A", E, -1),
    lambda: ordre_en_vigueur(Journal(), "A", E, 1.0),
    lambda: ordre_en_vigueur(Journal(), "A", E, None),
    lambda: saisir(None, ordre(0, 0.01)),
    lambda: saisir(Journal(), None),
    lambda: saisie.suivre_la_regle(0, "A", ["x"]),
    lambda: saisie.annuler(None, 0, "A", E, pas_courant=0),
    lambda: saisie.annuler(Journal(), 0, "A", ["x"], pas_courant=0),
    lambda: saisie.annuler(Journal(), None, "A", E, pas_courant=0),
    lambda: saisie.annuler(Journal(), 0, None, E, pas_courant=0)])
def test_appel_mal_forme_refuse_par_un_refus_type(appel):
    with pytest.raises(OrdreInvalide):
        appel()


# --------------------------------------------------------------------------
# Saisie : tour, cible, hausse, signe du taux
# --------------------------------------------------------------------------


def test_un_pas_deja_joue_est_refuse_et_le_tour_en_cours_admis():
    j = Journal((ordre(3, 0.01),))
    with pytest.raises(PasDejaJoue) as refus:
        saisir(j, ordre(4, 0.02), pas_courant=5)
    assert (refus.value.nom, refus.value.tour) == (E, 5)
    with pytest.raises(PasDejaJoue):
        saisie.annuler(j, 3, "A", E, pas_courant=4)
    assert ecarts(saisir(j, ordre(5, 0.02), pas_courant=5).journal, 6)[-1] == 0.02


@pytest.mark.parametrize("cible", [0.0, 0.1, 0.0201, 0.0199, -0.02])
@pytest.mark.parametrize("pas", [0, 7])
def test_cible_autre_que_deux_pour_cent_refusee(cible, pas):
    """P727 : refus, tour en cours ou futur, quel que soit l'écart, nommant les deux cibles."""
    for valeur in (-0.01, 0.0, 0.01):
        with pytest.raises(CibleNonAdmise) as refus:
            saisir(Journal(), ordre(pas, valeur), cible=cible)
        assert (refus.value.cible, refus.value.cible_admise) == (cible, 0.02)


def test_cible_de_deux_pour_cent_calculee_admise():
    """Une cible qui ne diffère de 0,02 que par l'arrondi d'un calcul est admise."""
    calculee = 1.02 - 1.0
    assert calculee != 0.02
    assert saisir(Journal(), ordre(0, 0.01), cible=calculee).taux_decide == 0.03 + 0.01


@pytest.mark.parametrize("valeur, admise", [
    (0.04, True), (0.07 - 0.03, True), (math.nextafter(0.04, 1.0), True),
    (0.0401, False), (0.04 + 1e-9, False), (0.05, False)])
@pytest.mark.parametrize("pas", [0, 7])
def test_hausse_maximale_de_quatre_points(valeur, admise, pas):
    """P702 : 4 points admis, arrondi compris ; au-delà, refus, tour futur compris."""
    if admise:
        assert saisir(Journal(), ordre(pas, valeur)).journal.ordres[0].valeur == valeur
    else:
        with pytest.raises(HausseExcessive):
            saisir(Journal(), ordre(pas, valeur))


def test_le_refus_d_une_hausse_porte_les_nombres_du_message():
    """Limite, taux correspondant et écart en vigueur (liste de `jeu`, #242) ; le taux est
    inconnu pour un tour futur."""
    j = Journal((ordre(1, 0.015),))
    with pytest.raises(HausseExcessive) as refus:
        saisir(j, ordre(4, 0.05), pas_courant=4)
    r = refus.value
    assert (r.nom, r.pays, r.pas, r.tour, r.valeur) == (E, "A", 4, 5, 0.05)
    assert (r.limite, r.taux_a_la_limite, r.valeur_en_place) == (0.04, 0.03 + 0.04, 0.015)
    assert r.taux_demande == 0.03 + 0.05
    assert "tour 5" in str(r) and "ecart_taux" in str(r) and "4 points" in str(r)
    with pytest.raises(HausseExcessive) as refus:
        saisir(j, ordre(6, 0.05), pas_courant=4)
    assert (refus.value.taux_a_la_limite, refus.value.taux_demande) == (None, None)


@pytest.mark.parametrize("valeur, admise", [
    (-0.02, True), (-0.03, True), (-0.03 - 1e-15, True), (-0.03 - 1e-9, False), (-0.05, False)])
def test_taux_decide_nul_admis_negatif_refuse_au_tour_en_cours(valeur, admise):
    """P729 : une baisse jusqu'à un taux nul est admise, au-delà refusée."""
    if admise:
        assert saisir(Journal(), ordre(0, valeur)).taux_decide == 0.03 + valeur
        return
    with pytest.raises(TauxDecideNegatif) as refus:
        saisir(Journal((ordre(0, 0.01),)), ordre(2, valeur), pas_courant=2)
    r = refus.value
    assert (r.limite, r.taux_a_la_limite, r.valeur_en_place) == (-0.03, 0.0, 0.01)
    assert r.taux_demande == 0.03 + valeur


def test_signe_du_taux_non_controle_pour_un_tour_futur():
    """P735 : la baisse refusée au tour en cours est acceptée pour un tour futur ; le taux rendu est
    `None`, non une valeur fausse. Cible et hausse maximale y restent contrôlées (tests ci-dessus,
    pas 7)."""
    baisse = ordre(3, -0.05)
    with pytest.raises(TauxDecideNegatif):
        saisir(Journal(), baisse, pas_courant=3)
    s = saisir(Journal(), baisse, pas_courant=2)
    assert (s.taux_decide, s.journal) == (None, Journal((baisse,)))


@pytest.mark.parametrize("valeur, admise_au_futur", [
    (-0.05, False), (-0.001, False), (0.0, True), (-0.0, True), (0.01, True)])
def test_prescription_absente_refusee(valeur, admise_au_futur):
    """Au tour en cours, et pour toute baisse sur un tour futur (P747) : sans elle, le contrôle du
    signe, ou l'alerte, disparaîtrait en silence. Une hausse ou un retour à la règle sur un tour futur
    s'en passe. L'omettre revient à la donner absente."""
    o = ordre(3, valeur)
    for contexte in ({}, {"prescription": None}):
        with pytest.raises(OrdreInvalide, match="prescription") as refus:
            saisie.saisir(Journal(), o, pas_courant=3, cible=0.02, **contexte)
        assert (refus.value.nom, refus.value.tour, refus.value.pays) == (E, 4, "A")
        if admise_au_futur:
            s = saisie.saisir(Journal(), o, pas_courant=2, cible=0.02, **contexte)
            assert (s.taux_decide, s.alertes) == (None, ())
            continue
        with pytest.raises(OrdreInvalide, match="prescription") as refus:
            saisie.saisir(Journal(), o, pas_courant=2, cible=0.02, **contexte)
        assert (refus.value.nom, refus.value.tour, refus.value.pays) == (E, 4, "A")


@pytest.mark.parametrize("valeur", [0.0, -0.0, 0.001])
def test_regle_suivie_ou_hausse_trop_petite_sous_prescription_negative_acceptee(valeur):
    """P734 : la règle demande −0,22 % ; la suivre, ou
    s'en écarter trop peu vers le haut, est accepté, et le taux négatif est rendu à l'affichage."""
    s = saisir(Journal((ordre(0, 0.02),)), ordre(4, valeur), pas_courant=4, prescription=-0.0022)
    assert s.taux_decide == -0.0022 + valeur < 0.0
    assert s.journal == Journal((ordre(0, 0.02), ordre(4, valeur)))
    regle = saisir(s.journal, saisie.suivre_la_regle(4, "A", E), pas_courant=4,
                   prescription=-0.0022)
    assert regle.taux_decide == -0.0022


def test_baisse_sous_prescription_negative_refusee_la_regle_restant_admise():
    """Seules les baisses sont visées ; la limite est alors la valeur neutre, encore admise."""
    with pytest.raises(TauxDecideNegatif) as refus:
        saisir(Journal(), ordre(0, -0.001), prescription=-0.0022)
    r = refus.value
    assert (r.limite, r.taux_a_la_limite, r.taux_demande) == (0.0, -0.0022, -0.0022 - 0.001)
    assert saisir(Journal(), ordre(0, r.limite), prescription=-0.0022).taux_decide == -0.0022


@pytest.mark.parametrize("champs", [
    {"cible": math.nan}, {"cible": 0}, {"prescription": math.nan}, {"prescription": 1},
    {"pas_courant": -1}, {"pas_courant": 0.0}])
def test_contexte_mal_forme_refuse(champs):
    """Une prescription NaN échapperait sinon à la comparaison avec zéro. Le refus nomme le
    levier et le tour (point 19)."""
    with pytest.raises(OrdreInvalide) as refus:
        saisir(Journal(), ordre(0, -0.01), **champs)
    assert (refus.value.nom, refus.value.tour, refus.value.pays) == (E, 1, "A")


@pytest.mark.parametrize("valeur, contexte, message", [
    (0.05, {}, "hausse de 5 points, au plus 4 points"),
    (0.04 + 1e-9, {}, "hausse de 4,0000001 points, au plus 4 points"),
    (0.01, {"cible": 0.1}, "cible d'inflation de 10 % : levier ouvert à 2 % seulement"),
    (0.01, {"cible": 0.02 + 1e-9},
     "cible d'inflation de 2,0000001 % : levier ouvert à 2 % seulement"),
    (-0.03 - 1e-9, {}, "taux décidé négatif : écart de -3,0000001 points, au moins -3 points "
                       "sous une prescription de 3 %"),
    (-0.01, {"prescription": 0.0}, "taux décidé négatif : écart de -1 point, au moins 0 point "
                                   "sous une prescription de 0 %"),
    # 1,9999999 s'écrit « 2 » à six chiffres : l'accord suit le nombre écrit.
    (-0.019999999, {"prescription": 0.01},
     "taux décidé négatif : écart de -2 points, au moins -1 point sous une prescription de 1 %"),
])
def test_message_de_refus_sans_contradiction_d_arrondi(valeur, contexte, message):
    with pytest.raises(RefusDeSaisie) as refus:
        saisir(Journal(), ordre(0, valeur), **contexte)
    assert refus.value.message == message


def test_journal_et_saisie_donnent_le_meme_message_de_hausse():
    with pytest.raises(HausseExcessive) as direct:
        Journal((ordre(0, 0.04 + 1e-9),))
    assert direct.value.message == "hausse de 4,0000001 points, au plus 4 points"


def test_bornes_comptees_depuis_un_neutre_non_nul(monkeypatch):
    """Hausse, alerte et limite se comptent depuis la valeur neutre ; `limite` est une valeur du
    levier. Aucun levier ouvert n'a de neutre non nul : celui-ci est un levier d'essai."""
    monkeypatch.setattr("nations.leviers.journal.CATALOGUE",
                        {E: dataclasses.replace(ECART_TAUX, neutre=0.01)})
    monkeypatch.setattr("nations.leviers.saisie.CATALOGUE",
                        {E: dataclasses.replace(ECART_TAUX, neutre=0.01)})
    for pas in (0, 5):
        assert saisir(Journal(), ordre(pas, 0.05)).valeur_en_place == 0.01
        assert saisir(Journal(), ordre(pas, 0.04)).alertes == (alerte(pas, 0.01, 0.04),)
        assert saisir(Journal(), ordre(pas, 0.035)).alertes == ()
    assert saisir(Journal(), ordre(5, 0.005), prescription=-0.02).alertes == (
        alerte_de_baisse(5, 0.005, -0.02),)
    limite = 0.01 + 0.04
    with pytest.raises(HausseExcessive) as refus:
        saisir(Journal(), ordre(0, 0.06))
    assert (refus.value.limite, refus.value.taux_a_la_limite) == (limite, 0.03 + limite)
    assert refus.value.message == "hausse de 5 points, au plus 4 points"
    with pytest.raises(HausseExcessive) as refus:
        Journal((ordre(0, 0.06),))
    assert refus.value.limite == limite
    assert refus.value.message == "hausse de 5 points, au plus 4 points"


def test_un_refus_laisse_le_journal_inchange():
    j = Journal((ordre(0, 0.01),))
    for o, contexte in ((ordre(1, 0.05), {}), (ordre(1, 0.01), {"cible": 0.0}),
                        (ordre(1, -0.05), {}), (ordre(0, 0.02), {})):
        with pytest.raises(RefusDeSaisie):
            saisir(j, o, pas_courant=1, **contexte)
    assert j == Journal((ordre(0, 0.01),))


def test_une_entree_de_scenario_n_est_pas_un_ordre_du_joueur():
    with pytest.raises(OrdreInvalide, match="scénario"):
        saisir(Journal(), ordre(0, 0.5, nom="varsigma_L"))


# --------------------------------------------------------------------------
# Saisie : alerte, remplacement, retour à la règle
# --------------------------------------------------------------------------


@pytest.mark.parametrize("en_place, valeur, attendue", [
    (0.0, 0.0299, False), (0.0, 0.03, True), (0.0, 0.05 - 0.02, True), (0.0, 0.04, True),
    (0.0, math.nextafter(0.03, 0.0), True), (0.0, -0.03, False),
    (0.04, 0.03, False), (0.03, 0.03, False), (0.03, 0.05 - 0.02, False), (0.03, 0.035, True),
    (0.035, 0.03, False), (0.02, 0.03, True)])
def test_alerte_des_trois_points_si_l_ecart_augmente(en_place, valeur, attendue):
    """P728 : dès 3 points, et seulement si l'écart saisi dépasse l'écart en place."""
    s = saisir(Journal((ordre(0, en_place),)), ordre(5, valeur), pas_courant=5)
    assert s.valeur_en_place == en_place
    assert s.alertes == ((alerte(5, en_place, valeur),) if attendue else ())


def test_ecart_en_place_lu_avant_l_ordre_remplace():
    """L'ordre corrigé dans le même tour n'a jamais été en place : 4 puis 3 points alerte."""
    premier = saisir(Journal(), ordre(2, 0.04), pas_courant=2)
    second = saisir(premier.journal, ordre(2, 0.03), pas_courant=2)
    assert second.journal.ordres == (ordre(2, 0.03),)
    assert (second.valeur_en_place, second.alertes) == (0.0, (alerte(2, 0.0, 0.03),))


def test_ecart_en_place_d_un_ordre_futur_lu_juste_avant_lui():
    """L'alerte d'un ordre futur se juge contre l'ordre programmé qui le précède, non contre
    l'écart du tour en cours."""
    j = Journal((ordre(0, 0.01), ordre(6, 0.04), ordre(20, 0.02)))
    s = saisir(j, ordre(9, 0.03), pas_courant=2)
    assert (s.valeur_en_place, s.alertes) == (0.04, ())
    s = saisir(j, ordre(25, 0.03), pas_courant=2)
    assert (s.valeur_en_place, s.alertes) == (0.02, (alerte(25, 0.02, 0.03),))


def test_un_retour_a_la_regle_signale_la_hausse_programmee_qu_il_cree():
    """P736 : +4 au pas 0, réduits à +3 au pas 6 ; suivre la règle au pas 3 fait de l'ordre du
    pas 6 une hausse de 0 à 3 points, signalée au geste, avec son tour et ses deux écarts."""
    j = Journal((ordre(0, 0.04), ordre(6, 0.03), ordre(9, 0.04)))
    s = saisir(j, saisie.suivre_la_regle(3, "A", E), pas_courant=3)
    assert s.alertes == (alerte(6, 0.0, 0.03),)
    assert s.alertes[0].tour == 7
    # Témoin : un retour partiel qui laisse le pas 6 en réduction ne signale rien.
    assert saisir(j, ordre(3, 0.035), pas_courant=3).alertes == ()


def test_l_annulation_signale_la_hausse_programmee_qu_elle_cree():
    """P736 : l'ordre annulé précédait un maintien à 3 points, qui devient une hausse."""
    j = Journal((ordre(0, 0.01), ordre(3, 0.03), ordre(6, 0.03)))
    a = saisie.annuler(j, 3, "A", E, pas_courant=2)
    assert a == saisie.Annulation(Journal((ordre(0, 0.01), ordre(6, 0.03))),
                                  (alerte(6, 0.01, 0.03),))
    assert saisie.annuler(j, 6, "A", E, pas_courant=2).alertes == ()


def test_une_hausse_deja_signalee_ne_l_est_pas_de_nouveau():
    """P736 : le pas 6 est déjà une hausse, de 2 à 3 points ; l'amplifier, ou ressaisir le
    même ordre, ne la signale pas une seconde fois ; une autre valeur est une autre hausse."""
    j = Journal((ordre(0, 0.01), ordre(3, 0.02), ordre(6, 0.03)))
    assert saisir(j, ordre(3, 0.0), pas_courant=2).alertes == ()
    assert saisie.annuler(j, 3, "A", E, pas_courant=2).alertes == ()
    assert saisir(j, ordre(6, 0.03), pas_courant=2).alertes == ()
    assert saisir(j, ordre(6, 0.035), pas_courant=2).alertes == (alerte(6, 0.02, 0.035),)


@pytest.mark.parametrize("valeur, prescription, attendue", [
    (-0.02, 0.03, False), (-0.03, 0.03, False), (-0.03 - 1e-15, 0.03, False),
    (-0.03 - 1e-9, 0.03, True), (-0.1, 0.03, True), (-0.001, -0.0022, True),
    (0.0, -0.0022, False), (-0.0, -0.0022, False), (0.001, -0.0022, False)])
def test_alerte_d_une_baisse_programmee_sous_zero(valeur, prescription, attendue):
    """P747 : ordre accepté, avec le tour, l'écart, la prescription lue et le taux qui en résulterait ;
    rien à un taux exactement nul, ni pour la règle ou une hausse, même sous une règle négative."""
    s = saisir(Journal(), ordre(7, valeur), pas_courant=2, prescription=prescription)
    assert s.journal == Journal((ordre(7, valeur),)) and s.taux_decide is None
    assert s.alertes == ((alerte_de_baisse(7, valeur, prescription),) if attendue else ())
    assert all((a.tour, type(a)) == (8, saisie.AlerteDeBaisse) for a in s.alertes)


def test_alerte_de_baisse_non_repetee_par_le_meme_ordre():
    """P747 : ressaisir le même ordre, même sous une autre prescription, ne la répète pas ; une autre
    valeur, moins forte comprise, un autre tour ou un autre pays la rend. Toute baisse sous zéro
    alerte, même égale à l'écart en place."""
    j = saisir(Journal((ordre(0, 0.01),)), ordre(7, -0.05), pas_courant=2).journal
    for prescription in (0.03, 0.02):
        s = saisir(j, ordre(7, -0.05), pas_courant=2, prescription=prescription)
        assert (s.journal, s.alertes) == (j, ())
    for o in (ordre(7, -0.06), ordre(7, -0.04), ordre(8, -0.05), ordre(7, -0.05, "B")):
        assert saisir(j, o, pas_courant=2).alertes == (alerte_de_baisse(o.pas, o.valeur),)
    assert saisir(j, ordre(7, -0.02), pas_courant=2).alertes == ()
    # Un ordre voisin, saisi ou annulé, ne change pas cet écart : rien de nouveau à dire.
    assert saisir(j, ordre(4, 0.02), pas_courant=2).alertes == ()
    assert saisie.annuler(j, 0, "A", E, pas_courant=0).alertes == ()


def test_une_baisse_et_la_hausse_qu_elle_cree_alertent_dans_l_ordre_des_tours():
    """P747 et P736 : −5 au pas 3 passe sous zéro, et l'ordre du pas 6, réduction de 4 à 3 points,
    devient une hausse."""
    j = Journal((ordre(0, 0.04), ordre(6, 0.03)))
    s = saisir(j, ordre(3, -0.05), pas_courant=2)
    assert s.alertes == (alerte_de_baisse(3, -0.05), alerte(6, -0.05, 0.03))
    assert [a.tour for a in s.alertes] == [4, 7]


def test_entrees_de_scenario_sans_effet_sur_la_saisie_ni_les_alertes():
    """Des entrées de scénario entre deux ordres, l'une au pas du geste, ne masquent pas l'alerte
    de l'ordre suivant, ne sont pas prises pour l'ordre en vigueur et restent au journal."""
    imposees = tuple(ordre(t, 0.4, nom="varsigma_B") for t in (2, 3, 4))
    j = Journal((ordre(0, 0.04), *imposees, ordre(6, 0.03)))
    assert ordre_en_vigueur(j, "A", E, 4) == ordre(0, 0.04)
    s = saisir(j, saisie.suivre_la_regle(3, "A", E), pas_courant=3)
    assert s.alertes == (alerte(6, 0.0, 0.03),)
    assert s.journal == Journal((ordre(0, 0.04), *imposees, ordre(3, 0.0), ordre(6, 0.03)))
    a = saisie.annuler(s.journal, 3, "A", E, pas_courant=3)
    assert (a.journal, a.alertes) == (j, ())


def test_un_geste_peut_donner_deux_alertes():
    """P736 : +4 remplacés par +3 au pas 3 ; +3,5 au pas 6 devient une hausse à son tour."""
    j = Journal((ordre(3, 0.04), ordre(6, 0.035)))
    assert saisir(j, ordre(3, 0.03), pas_courant=0).alertes == (
        alerte(3, 0.0, 0.03), alerte(6, 0.03, 0.035))


def test_alerte_d_un_ordre_programme_par_pays():
    """P736 : le geste de A ne signale rien des ordres de B, et ceux-ci, placés entre les deux
    ordres de A, ne cachent pas l'alerte de A."""
    ordres_b = (ordre(0, 0.04, "B"), ordre(4, 0.03, "B"), ordre(5, 0.0, "B"), ordre(8, 0.03, "B"))
    seul = Journal((*ordres_b, ordre(0, 0.04)))
    assert saisir(seul, ordre(3, 0.0), pas_courant=3).alertes == ()
    assert saisie.annuler(seul, 0, "A", E, pas_courant=0).alertes == ()
    deux = Journal((*seul.ordres, ordre(6, 0.03)))
    assert saisir(deux, ordre(3, 0.0), pas_courant=3).alertes == (alerte(6, 0.0, 0.03),)
    assert saisie.annuler(deux, 0, "A", E, pas_courant=0).alertes == (alerte(6, 0.0, 0.03),)


def test_saisie_et_annulation_sans_effet_sur_un_autre_pays():
    """Deux pays décident au même tour : remplacer ou annuler l'ordre de l'un laisse tous les
    autres ordres, et l'écart en place est celui du pays de l'ordre."""
    autres = (ordre(0, 0.04, "B"), ordre(3, 0.01, "B"), ordre(3, 0.02, "C"), ordre(9, 0.0, "B"))
    j = Journal((*autres, ordre(3, 0.005)))
    s = saisir(j, ordre(3, 0.03), pas_courant=3)
    assert s.journal == Journal((*autres, ordre(3, 0.03)))
    assert (s.valeur_en_place, s.alertes) == (0.0, (alerte(3, 0.0, 0.03),))
    assert saisie.annuler(s.journal, 3, "A", E, pas_courant=3).journal == Journal(autres)
    assert saisie.annuler(j, 3, "B", E, pas_courant=3).journal == Journal(
        (autres[0], autres[2], autres[3], ordre(3, 0.005)))
    with pytest.raises(OrdreInvalide, match="aucun ordre"):
        saisie.annuler(j, 9, "A", E, pas_courant=3)


def test_retrait_programme_en_une_fois_puis_annule():
    """Point 12 : un retrait par étapes se programme d'avance, et s'annule avant d'être joué."""
    j = Journal()
    for t, valeur in ((0, 0.02), (6, 0.015), (12, 0.01), (18, 0.0)):
        j = saisir(j, ordre(t, valeur)).journal
    serie = ecarts(j, 20)
    assert [serie[t] for t in (0, 5, 6, 11, 12, 17, 18, 19)] == [
        0.02, 0.02, 0.015, 0.015, 0.01, 0.01, 0.0, 0.0]
    j = saisie.annuler(j, 12, "A", E, pas_courant=7).journal
    assert j == Journal((ordre(0, 0.02), ordre(6, 0.015), ordre(18, 0.0)))
    assert ecarts(j, 20)[12] == 0.015
    with pytest.raises(OrdreInvalide, match="aucun ordre"):
        saisie.annuler(j, 12, "A", E, pas_courant=7)


def test_suivre_la_regle_est_un_ordre_de_valeur_neutre():
    j = saisir(Journal(), ordre(0, 0.02)).journal
    s = saisir(j, saisie.suivre_la_regle(3, "A", E), pas_courant=3)
    assert ecarts(s.journal, 5) == [0.02, 0.02, 0.02, 0.0, 0.0]
    assert (s.valeur_en_place, s.taux_decide, s.alertes) == (0.02, 0.03, ())
    with pytest.raises(OrdreInvalide):
        saisie.suivre_la_regle(0, "A", "varsigma_L")


# --------------------------------------------------------------------------
# Entrées reçues par le moteur, reprise
# --------------------------------------------------------------------------


class Releve:
    def __init__(self):
        self.ecarts = []

    def relever(self, evenement):
        if type(evenement) is FinDePas:
            self.ecarts.append(dict(evenement.variables_du_pas)[E])


def test_reprise_pendant_un_maintien_exacte_avec_le_journal_seulement():
    """D4 (point 26) : l'état sauvegardé au pas 3, pendant un maintien ouvert au pas 1, ne porte pas
    l'écart. Repris avec le journal entier, chaque état est identique à l'octet à celui de la partie
    continue, avant et après l'ordre levé au pas 5 ; sans lui, il diffère dès le premier pas joué. Le
    choc a eu lieu : la partie continue s'écarte du témoin sans ordre."""
    resolu = initial.etat_initial(PARAMETRES_DE_REFERENCE, initial.NORMALISATION_DE_REFERENCE,
                                  identifiant="A", graine=20261231)
    moteur = socle.assembler(resolu.parametres)
    journal = Journal((ordre(1, 0.01), ordre(5, 0.0)))

    def jouer(etat, nb, j):
        """Écart publié et sauvegarde de l'état de fin de chacun des `nb` pas."""
        releve, etats = Releve(), []
        for _ in range(nb):
            etat = socle.derouler(etat, 1, moteur, releve,
                                  lambda t: entrees_du_pas(j, "A", t, DECLARATION))
            etats.append(sauvegarder([etat]))
        return releve.ecarts, etats

    ecarts_continus, continu = jouer(resolu.etat, 8, journal)
    assert ecarts_continus == [0.0, 0.01, 0.01, 0.01, 0.01, 0.0, 0.0, 0.0]
    _, temoin = jouer(resolu.etat, 8, Journal())
    assert [a == b for a, b in zip(continu, temoin)] == [True] + [False] * 7

    (repris,) = charger(continu[2])
    assert repris.t == 3 and E.encode() not in continu[2]
    # Le journal se relit de ses ordres, seule donnée à conserver avec l'état et les tables.
    assert jouer(repris, 5, Journal(journal.ordres)) == (ecarts_continus[3:], continu[3:])
    ecarts_sans, sans = jouer(repris, 5, Journal())
    assert ecarts_sans == [0.0] * 5
    assert all(a != b for a, b in zip(sans, continu[3:]))

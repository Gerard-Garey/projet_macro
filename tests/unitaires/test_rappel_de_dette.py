"""Tests de l'outil `outils/rappel_de_dette.py` (#338) : il mesure le moteur réel, et chaque verdict sait échouer.

Les fautes sont posées en mémoire : composition, arrivée, état de départ ou force du rappel changés. Les valeurs relues ailleurs
le sont par `nations.interface.partie` ou `nations.scenarios`. **Angles morts** : une faute du moteur que la composition de la fiche
ferait aussi (les deux lisent `dette_visee` des mêmes formes) ; les critères A3, A3 bis, B4 et B7, dont seul le passage des constats
est éprouvé ici (leurs fonctions le sont par `test_poids_du_taux.py` et `test_lecture_inflation.py`) ; la trajectoire entière du
critère 7, lue sur 120 tours seulement, et dont une valeur non finie n'est vue qu'au dernier tour, seul jugé."""

import importlib.util
import math
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nations.interface import partie
from nations.interface.journal import OrdreLu
from nations.leviers.journal import Journal
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.observation import comparaison_appariee as ca
from nations.scenarios import initial

CHEMIN = Path(__file__).resolve().parents[2] / "outils" / "rappel_de_dette.py"


@pytest.fixture(scope="module")
def outil():
    spec = importlib.util.spec_from_file_location("rappel_de_dette", CHEMIN)
    sys.modules[spec.name] = module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def essai(outil):
    return outil.moteur()


def rendus(lignes):
    return [x.tenu for x in lignes if x.seuil]


# --- Moteur mesuré ------------------------------------------------------------------


def test_l_essai_est_le_moteur_a_la_table_en_vigueur(outil, essai, monkeypatch):
    """φ_b vient de la table, et le contrôle d'arrêt refuse tout autre moteur : rappel absent, bloc remplacé, autre graine."""
    assert outil.PHI_B == PARAMETRES_DE_REFERENCE.finances_publiques.phi_b.valeur > 0 and essai.conf.table["phi_b"] == outil.PHI_B
    outil.controler(essai)
    assembler = outil.ft.assembler
    with monkeypatch.context() as m:
        m.setattr(outil.ft, "assembler", lambda e, *a, **k: assembler(outil.moteur(0.0), *a, **k))
        with pytest.raises(outil.ControleNonTenu, match="tables ou état"):
            outil.controler(essai)
    with monkeypatch.context() as m:
        m.setattr(outil.ft, "branche", outil._branche)
        with pytest.raises(outil.ControleNonTenu, match="tables ou état"):
            outil.controler(essai)
    with pytest.raises(outil.ControleNonTenu, match="blocs autres"):
        outil.controler(replace(essai, conf=replace(essai.conf, lecture="EM")))


def test_les_outils_des_fiches_restent_sans_rappel(outil):
    """L'exemplaire chargé ici est à part, et la configuration « statu quo » qu'il sert de référence à A5 garde φ_b = 0."""
    assert sys.modules.get("poids_du_taux") is not outil.pt
    assert outil.li.S0.conf.table == {"eta_D": 0.0, "phi_b": 0.0} and outil.composee().conf.table["phi_b"] == 0.0


# --- Critères 1 (b), 2, 4 (b) -------------------------------------------------------


def test_depart_hors_reference(outil, essai, monkeypatch):
    """Tenu ; sans rappel, ou avec l'état de référence à la place de l'état résolu, non tenu."""
    monkeypatch.setattr(outil, "PAS_1B", 60)
    assert rendus(outil.critere_1b(essai)) == [True] * 6
    sans = outil.critere_1b(outil.moteur(0.0))
    assert rendus(sans) == [False, True] * 3 and outil.verdict(sans) == "non tenu"
    monkeypatch.setattr(outil, "DEPARTS", {nom: (levier, x, -signe) for nom, (levier, x, signe) in outil.DEPARTS.items()})
    assert rendus(outil.critere_1b(essai)) == [False, True] * 3  # signe contraire à celui attendu
    resoudre = initial.etat_initial

    def mal_resolu(tables, *a, **k):
        return replace(resoudre(PARAMETRES_DE_REFERENCE, *a, **k), parametres=resoudre(tables, *a, **k).parametres)
    monkeypatch.setattr(outil.initial, "etat_initial", mal_resolu)
    assert not any(rendus(outil.critere_1b(essai))[1::2])


def test_composition_de_la_fiche_et_fautes_vues(outil, essai, monkeypatch):
    """Critère 2 (a) sur deux des neuf essais. Une dette visée gardée à 2 % ne se voit que sous la marche de cible ; φ_b changé d'un
    cent-millionième se voit partout ; un T^rap faux de la seule variable du pas se voit sur sa ligne."""
    assert len(outil.CHOCS) == 9
    marche, bareme = "cible −1", "barème, E = +1"
    monkeypatch.setattr(outil, "CHOCS", {x: outil.CHOCS[x] for x in (marche, bareme)})
    assert rendus(outil.critere_2a(essai)) == [True, True]
    composee = outil.composee
    with monkeypatch.context() as m:
        m.setattr(outil, "composee", lambda phi_b: composee(phi_b * (1 + 1e-8)))
        assert rendus(outil.critere_2a(essai)) == [False, False]
    with monkeypatch.context() as m:
        m.setattr(outil, "composee", lambda phi_b: replace(composee(phi_b), salaire_tendanciel=True))  # autre clé, mêmes blocs
        m.setattr(outil.ft.blocs_des_options, "blocs_de_l_option", outil.eb.composer)  # b̄ constante
        assert rendus(outil.critere_2a(essai)) == [False, True]
    trajectoire = outil.CHOCS[bareme](essai)
    faux = replace(trajectoire, series={**trajectoire.series, "v:T_rap": 1.001 * trajectoire.series["v:T_rap"]})
    monkeypatch.setattr(outil, "CHOCS", {bareme: lambda e: faux if e == essai else trajectoire})
    ligne, = outil.critere_2a(essai)
    assert not ligne.tenu and "(T^rap)" in ligne.grandeur


def test_arrivees_contre_la_fiche(outil, essai, monkeypatch):
    """Critère 2 (c) : tenu ; une fiche à φ_b à peine différente, ou sous une autre épargne, le fait manquer. Les six grandeurs
    comparées sont distinctes, la dette rapportée à une année de PIB."""
    etat = SimpleNamespace(D_c=36.0, PIB=6.0, C=3.0, I=1.5, G=1.2)
    assert outil.parts(0.01, etat, 0.06) == pytest.approx({"r̂*": 0.01, "D_c/(n_a PIB)": 0.5, "C/PIB": 0.5, "I/PIB": 0.25, "G/PIB": 0.2,
                                                           "T^rap/PIB": 0.01})
    assert rendus(outil.critere_2c(essai)) == [True] * 9
    juste = outil.configuration_de_la_fiche
    for fautive in (lambda phi_b: juste(phi_b * (1 + 1e-6)), lambda phi_b: replace(juste(phi_b), eps=2.4)):
        monkeypatch.setattr(outil, "configuration_de_la_fiche", fautive)
        assert outil.verdict(outil.critere_2c(essai)) == "non tenu"


def test_arrivees_points_fixes_du_moteur(outil, essai, monkeypatch):
    """Critère 4 (b) sur les transferts à 2 %. Une arrivée calculée sans rappel n'est pas un point fixe du moteur ; un refus du moteur
    compte pour une arrivée perdue ; un coefficient de richesse négatif fait manquer."""
    monkeypatch.setattr(outil.fb, "CAS", tuple(x for x in outil.fb.CAS if (x[0], x[1].nom) == (0.02, "theta_Tr")))
    monkeypatch.setattr(outil.fb, "EFFORTS_DE_VERDICT", (1.0, 3.0))
    assert rendus(outil.critere_4b(essai)) == [True] * 3
    with monkeypatch.context() as m:
        juste = outil.arrivee
        m.setattr(outil, "arrivee", lambda pi, phi_b, levier, E: juste(pi, 0.0, levier, E))
        assert rendus(outil.critere_4b(essai)) == [True, False, True]
    with monkeypatch.context() as m:
        m.setattr(outil.pt, "residu_a_l_arrivee", lambda *a: math.inf if a[-1] else 0.0)
        perdues, residu, _ = outil.critere_4b(essai)
        assert (perdues.valeur, perdues.tenu, residu.tenu) == ("48", False, True)
    monkeypatch.setattr(outil.pdl, "coefficient_de_richesse", lambda par, etat: -1e-9)
    assert rendus(outil.critere_4b(essai)) == [True, True, False]


def test_valeur_non_finie_jamais_tenue(outil, essai, monkeypatch):
    """Un NaN dans une seule série, à un seul tour, rend « non tenu » les critères 2 (a), 2 (c) et 7, tenus sans lui. Mutation tuée :
    `relatif` qui rend le maximum d'un NaN (`max` l'ignore selon l'ordre des séries)."""
    def troue(trajectoire, nom, tour):
        x = np.array(trajectoire.series[nom], dtype=float)
        x[tour - 1] = math.nan
        return replace(trajectoire, series={**trajectoire.series, nom: x})
    nom = "barème, E = +1"
    trajectoire = outil.CHOCS[nom](essai)
    for serie, tour in (("dette", 60), ("v:T_rap", 1), ("e:r_hat_etoile", 120)):
        assert math.isfinite(trajectoire.series[serie][tour - 1])
        for lue, attendu in ((trajectoire, "tenu"), (troue(trajectoire, serie, tour), "non tenu")):
            monkeypatch.setattr(outil, "CHOCS", {nom: lambda e, lue=lue: lue if e == essai else trajectoire})
            assert outil.verdict(outil.critere_2a(essai)) == attendu, serie
    monkeypatch.setattr(outil.fb, "CAS", outil.fb.CAS[:1])
    assert outil.verdict(outil.critere_2c(essai)) == "tenu"
    juste = outil.parts
    with monkeypatch.context() as m:
        m.setattr(outil, "parts", lambda r, e, T_rap: {**juste(r, e, T_rap), "I/PIB": math.nan})
        assert outil.verdict(outil.critere_2c(essai)) == "non tenu"
    monkeypatch.setattr(outil, "horizon_du_critere_7", lambda e: 120)
    monkeypatch.setattr(outil, "SEUIL_7A", 1e9)  # au tour 120 l'arrivée n'est pas rejointe : seul le NaN est jugé ici
    assert outil.verdict(outil.critere_7(essai)) == "tenu"
    servis = {E: outil.transferts(essai, E, 120) for E in (1.0, 3.0)}
    for serie in ("dette", "r_hat", "v:Tr"):
        with monkeypatch.context() as m:
            m.setattr(outil, "transferts", lambda e, E, n, serie=serie: (troue(servis[E][0], serie, 120), servis[E][1]))
            assert rendus(outil.critere_7(essai)) == [False, False], serie


# --- Critères 6, 7 et 13 ------------------------------------------------------------


def test_six_cas_exiges_neuf_attendus(outil, essai, monkeypatch):
    """Critère 6 (a) : seuls les six cas de M53 font manquer l'exigence ; une seconde racine, un refus et la sortie du domaine garanti
    se disent. Critère 6 (b) : seuil de 0,479 point, et deux routes."""
    assert len(outil.CAS_ACCEPTES_PAR_M53) == 6
    monkeypatch.setattr(outil.fb, "EFFORTS_DE_VERDICT", (0.0, 1.0))
    for cas, attendu in (((0.0, "theta_G"), "tenu"), ((0.02, "theta_G"), "non tenu")):
        monkeypatch.setattr(outil, "racines_du_domaine", lambda pi, phi_b, levier, E, cas=cas: (2 if (pi, levier) == cas else 1, 0))
        lignes = outil.critere_6a(essai)
        assert outil.verdict(lignes) == attendu and lignes[-1].valeur == "8"
        assert sum("2 racines, 0 pôles" in x.grandeur for x in lignes) == 1
    monkeypatch.undo()
    assert outil.racines_du_domaine(0.02, outil.PHI_B, "theta_G", 1.0) == (1, 0)
    assert outil.manque_6a(0.02, outil.PHI_B, "theta_G", 1.0) == ""
    assert outil.manque_6a(0.02, 0.0, "theta_G", 5.0) == outil.pdl.MOTIF_GARANTI
    assert "C51" in outil.manque_6a(0.02, outil.PHI_B, "theta_G", -6.0)
    ligne, = outil.critere_6b(essai)
    assert ligne.tenu and float(ligne.valeur.replace(",", ".")) < 0.479
    monkeypatch.setattr(outil, "profil", lambda phi_b: {0.0: 0.010, 0.02: 0.0148})
    with pytest.raises(outil.ControleNonTenu, match="par la fiche"):
        outil.critere_6b(essai)
    monkeypatch.setattr(outil.fb, "etendue", lambda conf: 0.48)
    assert not outil.critere_6b(essai)[0].tenu


def test_transferts(outil, essai, monkeypatch):
    """Critère 7 : plafond actif en chemin admis, dans les douze derniers tours non ; au tour 120 l'arrivée n'est pas encore rejointe ;
    plafond dès le tour 1 ou transferts non changés, essai refusé."""
    assert outil.plafond_de_caisse([1.0, 0.5, 1.0], [1.0, 1.0, 1.0]) == ([2], pytest.approx(1 / 6))
    assert [outil.arrivee_jugee(d, t, 720) for d, t in ((1e-3, []), (1.1e-3, []), (0.0, [2, 708]), (0.0, [709]))] == [
        True, False, True, False]
    assert outil.horizon_du_critere_7(essai) == math.ceil(20 * outil.ft.demi_vie(essai)) > 720
    monkeypatch.setattr(outil, "horizon_du_critere_7", lambda e: 120)
    lignes = outil.critere_7(essai)
    assert rendus(lignes) == [False, False] and [x.valeur for x in lignes if "plafond" in x.grandeur] == ["0", "0"]
    choc, controle = outil.transferts(essai, 1.0, 120)
    assert choc.series["v:Tr"][0] > 0 == controle.series["v:Tr"][0]
    plafonne = replace(choc, series={**choc.series, "v:Tr": 0.5 * choc.series["v:Tr_lev"]})
    with monkeypatch.context() as m:
        m.setattr(outil, "transferts", lambda *a: (plafonne, controle))
        with pytest.raises(outil.ControleNonTenu, match="dès le tour 1"):
            outil.critere_7(essai)
    monkeypatch.setattr(outil.ft, "tables_du_levier", lambda levier, E: outil.ft.branche(0.02).ordonnanceur.parametres)
    with pytest.raises(outil.ControleNonTenu, match="non injecté"):
        outil.transferts(essai, 2.0, 120)


def test_ce_que_le_joueur_voit(outil, monkeypatch):
    """Critère 13 : le rappel cumulé est bien une part de « dont impôt payé », le reste étant le barème et la couverture ; un signe
    contraire n'est transmis que si les deux écarts atteignent 0,1."""
    sans, avec = (outil.tours_de_la_partie(outil.PHI_B, x) for x in ((), ((1, 1.0),)))
    autres = [[replace(x, variables={**x.variables, "T_rap": x.variables["T_H"] - x.variables["T_rap"]}) for x in t] for t in (avec, sans)]
    total = outil.rappel_cumule(avec, sans, 120) + outil.rappel_cumule(*autres, 120)
    assert total == pytest.approx(ca.repartition(avec, sans, "menages_impot", 120), abs=1e-12)
    assert outil.rappel_cumule(avec, sans, 120) < 0 == outil.rappel_cumule(sans, sans, 120)
    assert [outil.signes_contraires(*x) for x in ((0.1, -0.1), (0.09, -1.0), (0.2, 0.2))] == [True, False, False]


# --- § 11.3 -------------------------------------------------------------------------


def test_seuils_de_a5_lus_dans_la_fiche(outil, essai, monkeypatch):
    """A5 : les seuils calculés sont les seuils publiés, effort par effort ; une table permutée est refusée ; un écart trop fort, manqué."""
    lignes = outil.critere_a5(essai)
    assert rendus(lignes) == [True] * 4 and [x.seuil[:7] for x in lignes] == ["≤ 1,255", "≤ 0,937", "≤ 1,305", "≤ 0,944"]
    constats = list(outil.pt.constats(essai, "A5"))
    monkeypatch.setitem(outil.pt.MEMOIRE, (essai, "A5"), tuple([constats[0]._replace(tenu=False), *constats[1:]]))
    assert outil.verdict(outil.critere_a5(essai)) == "non tenu"
    monkeypatch.setattr(outil, "SEUILS_A5", dict(reversed(outil.SEUILS_A5.items())))
    with pytest.raises(outil.ControleNonTenu, match="A5"):
        outil.critere_a5(essai)


def test_borne_de_saisie_et_plus_bas_taux(outil, essai, monkeypatch):
    """B3 (a) : une borne sous 4 points, ou un arrêt, fait manquer ; un taux négatif à +4 sous une hausse répétée se signale, jointe à une
    dépense réduite il se publie sans plus, à l'effort du cas ; la mesure lit le rappel. `nations.interface.partie` rend le même plus bas taux."""
    lus = {phi_b: outil.sous(outil.moteur(phi_b), outil.eb.plus_bas_taux, 4, outil.eb.SEULE, 0.0) for phi_b in (0.0, outil.PHI_B)}
    tours = outil.tours_de_la_partie(outil.PHI_B, ((1, 4.0), (13, 0.0)))
    bas = [100 * x.variables["i_CB"] for x in tours]
    assert lus[outil.PHI_B] == (pytest.approx(min(bas), abs=1e-9), bas.index(min(bas)) + 1)
    assert lus[0.0][0] - lus[outil.PHI_B][0] > 0.01
    assert [outil.negatif_sous_la_borne(*x) for x in (("répétée", 4, -0.001), ("répétée", 4, 0.0), ("seule", 4, -1.0), ("répétée", 5, -1.0))
            ] == [True, False, False, False]
    monkeypatch.setattr(outil.eb, "HAUSSES", (4,))
    monkeypatch.setattr(outil.eb, "CAS", {"répétée": (0.0, (outil.eb.SEULE,)), "une dépense": (-1.0, (outil.eb.SEULE,))})
    monkeypatch.setattr(outil.eb, "plus_bas_taux", lambda hausse, profil, E: (-0.20 if E == -1.0 else -0.01, 39))
    constats = list(outil.pt.constats(essai, "B3"))
    for borne, arret, attendu in ((4, False, "tenu"), (3, False, "non tenu"), (None, False, "non tenu"), (5, True, "non tenu")):
        lus = (constats[0]._replace(tenu=not arret), *constats[1:-1], constats[-1]._replace(valeur=borne))
        monkeypatch.setitem(outil.pt.MEMOIRE, (essai, "B3"), lus)
        lignes = outil.critere_b3(essai)
        assert outil.verdict(lignes) == attendu, (borne, arret)
        seule, jointe = lignes[-2:]
        assert "4 points répétée" in seule.grandeur and "revient au mainteneur" in seule.grandeur and seule.valeur == "−0,010"
        assert "4 points jointe à une dépense" in jointe.grandeur and "mainteneur" not in jointe.grandeur
        assert (jointe.valeur, jointe.seuil) == ("−0,200", "") and sum("plus bas taux directeur, hausse" in x.grandeur for x in lignes) == 2


def test_poids_du_taux_non_lu_si_un_effet_change_de_signe(outil, essai, monkeypatch):
    """B5 : tenu ; A positif ou B négatif, « non mesurable », qui ne vaut pas « tenu »."""
    assert outil.verdict(outil.critere_b5(essai)) == "tenu"
    for A, B in ((0.9, 1.3), (-0.9, -1.3)):
        monkeypatch.setattr(outil.ft, "poids_du_taux", lambda e, a=A, b=B: {"glissement": (a, b, abs(a / b))})
        assert outil.verdict(outil.critere_b5(essai)) == "non mesurable", (A, B)


@pytest.mark.parametrize("points, retrait", [(4.0, 120), (-0.25, 25), (-1.0, 2)])
def test_part_effacee_refaite_par_la_partie(outil, points, retrait):
    """Même définition que le test du message, trajectoire jouée par l'interface. Mutations : dénominateur à la date du retrait ;
    retrait décalé d'un tour ; lecture onze mois après."""
    pays = partie.depart()
    journal, _ = partie.saisir_les_ordres((OrdreLu(1, points / 100), OrdreLu(retrait, 0.0)), pays)
    avec, sans = (partie.derouler(pays, j, retrait + 12) for j in (journal, Journal()))
    x = ca.ecarts(avec, sans, "prix")
    assert outil.parts_effacees(outil.PHI_B, points)[retrait] == pytest.approx(1 - x[-1] / max(x, key=abs), abs=1e-9)


def test_regle_du_message_de_retrait(outil):
    """P762, m non arrondie : chaque borne des deux côtés."""
    dits = [outil.texte_du_retrait(m) for m in (1 / 3, 0.3333, 0.25, 0.2499, 0.0)]
    assert dits == ["« un tiers ou plus »", "« un quart ou plus »", "« un quart ou plus »",
                    "« Un an après, une partie du plus grand effet sur les prix est effacée. »", "phrase retirée"]
    assert outil.ECARTS_DU_RETRAIT == (4.0, 1.0, 0.25, -0.25, -1.0, -3.0)


# --- Verdicts, codes et sortie ------------------------------------------------------


def test_verdicts_codes_et_sortie(outil, monkeypatch, capsys):
    """Un manque l'emporte sur un « non mesurable » ; une ligne « attendu » ou sans seuil ne compte pas ; codes 0, 1, 2 et 3 ; un essai à
    une autre force du rappel se dit diagnostic ; empreinte sur la sortie d'erreur, rien d'autre qu'elle."""
    def ligne(tenu, seuil="≤ 1", exigence=True):
        return outil.Ligne("A3", "x", "1", "%", "—", "tour 1", seuil, tenu, exigence)
    vrai, faux, rien = ligne(True), ligne(False), ligne(None)
    for lignes, attendu, code in (([vrai], "tenu", 0), ([vrai, rien], "non mesurable", 2), ([rien, faux, vrai], "non tenu", 1),
                                  ([vrai, ligne(False, exigence=False), ligne(None, seuil="")], "tenu", 0)):
        texte, rendu = outil.rendre(outil.PHI_B, {"A3": lignes, "Message": [ligne(None, seuil="")]})
        assert (outil.verdict(lignes), rendu) == (attendu, code)
        assert f"| A3 | Cible à contresens | {attendu} |" in texte and "| Message | Phrase du message de retrait, mesure | mesure |" in texte
        assert "Diagnostic" not in texte
    assert outil.rendre(outil.PHI_B, {"A3": [rien], "B4": [faux]})[1] == 1  # entre critères aussi
    monkeypatch.setattr(outil, "mesurer", lambda phi_b: {"A3": [vrai]})
    assert outil.main(["--phi-b", "0"]) == 0
    lu = capsys.readouterr()
    assert "φ_b = 0,000 par an" in lu.out and "**Diagnostic**" in lu.out and lu.err.startswith("SHA-256 de la sortie : ")

    def refuse(phi_b):
        raise outil.ControleNonTenu("motif")
    monkeypatch.setattr(outil, "mesurer", refuse)
    assert outil.main([]) == 3
    lu = capsys.readouterr()
    assert lu.out == "" and "rien n'est publié : motif" in lu.err


def test_chaque_critere_de_la_fiche_est_mesure(outil, monkeypatch):
    """Les critères marqués « outil nouveau » au § 11, et eux seuls ; chacun est mesuré sur l'essai à la force demandée."""
    assert list(outil.CRITERES) == ["1 (b)", "2 (a)", "2 (c)", "4 (b)", "6 (a)", "6 (b)", "6 (c)", "7", "13", "A3", "A3 bis", "A5", "B3 (a)",
                                    "B4", "B5", "B7", "Message"]
    vus = []
    monkeypatch.setattr(outil, "controler", lambda e: vus.append(e.conf.rappel))
    monkeypatch.setattr(outil, "CRITERES", {"A3": ("", lambda e: vus.append(e.conf.rappel))})
    outil.mesurer(0.025)
    assert vus == [0.025, 0.025]


def test_ecart_relatif_et_constats(outil):
    """Dénominateur commun, plancher de 0,01 ; un constat sans verdict devient une mesure, un arrêt un manque."""
    assert outil.relatif([2.0, 0.001], [1.0, 0.0]) == 1.0 and outil.relatif(0.001, 0.0) == pytest.approx(0.1)
    for x, attendu in (([0.0, math.nan], [0.0, 1.0]), ([1.0], [math.nan]), ([math.inf], [1.0]), ([math.inf], [math.inf])):
        with np.errstate(invalid="ignore"):
            assert outil.relatif(x, attendu) == math.inf, "une valeur non finie ne doit jamais passer pour tenue"
    constat = SimpleNamespace(grandeur="g", valeur=None, unite="%", fenetre="f", seuil="< 0", tenu=False)
    arret, mesure = outil.depuis_constats("B4", [constat, SimpleNamespace(**{**vars(constat), "seuil": "", "tenu": None})])
    assert (arret.valeur, arret.tenu, arret.exigence, mesure.exigence) == ("—", False, True, False)
    assert arret.denominateur == "contrôle du même tour"

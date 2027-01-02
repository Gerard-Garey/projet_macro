"""Interface en ligne de commande : journal, saisie, textes, sorties, absence de calcul (#155, #242,
#223).

Contrat : ADR 0022, point 7 et annotation du 31/12/2026, points 2 à 5 ; critères d'acceptation 1 et 5
à 10 du contenu du rapport, écrits par `jeu` avant le code. Le graphe d'imports est jugé avec celui
des autres couches, dans `test_observation.py` ; les nombres, dans `test_comparaison_appariee.py`.
"""

import ast
import dataclasses
import functools
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from nations.interface import __main__ as commande
from nations.interface import messages, partie, rapport, version
from nations.interface.journal import (
    JOURNAL_PAR_DEFAUT,
    JOURNAUX,
    JournalIllisible,
    OrdreLu,
    lire_fichier,
    lire_texte,
)
from nations.interface.nombres import ecart, niveau, points
from nations.leviers.catalogue import ECART_TAUX
from nations.leviers.journal import Journal, Ordre
from nations.leviers.saisie import AlerteDeBaisse, annuler, saisir
from nations.moteur.diagnostics import RefusDuMoteur
from nations.moteur import formes_stationnaires as formes
from nations.moteur.entrees_des_formes import entrees_des_tables, leviers_de_reference
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.noyau.diagnostics import DefautComptable
from nations.observation import evenements_du_taux as ev

INTERFACE = Path(partie.__file__).resolve().parent
RACINE = Path(__file__).resolve().parents[2]
A, B = JOURNAUX / "hausse_d_un_an.txt", JOURNAUX / "hausse_maintenue.txt"

PROGRAMMES = {
    "A": "1 ; 1\n13 ; 0", "B": "1 ; 1", "vide": "", "nul": "5 ; 0",
    "baisse": "1 ; −1\n13 ; 0", "baisse maintenue": "1 ; -1,5",
    "taux négatif": "1 ; 4\n13 ; -2", "forte hausse": "1 ; 2\n7 ; 3\n19 ; 4\n100 ; 0,25",
    "quarts": "1 ; 1\n13 ; 0,75\n19 ; 0,5\n25 ; 0,25\n31 ; 0", "changement de signe": "1 ; 1\n13 ; -1", "inversion forte": "1 ; 4\n13 ; -2",
    "plein emploi": "1 ; 4\n13 ; -4", "plein emploi tardif": "1 ; 4\n61 ; 0",
    "J2, −3": "1 ; −3", "J2, 4 puis 0": "1 ; 4\n13 ; 0", "J2, −10 au mois 2": "2 ; −10",
}


def tables(phi=1.0, a_I=0.25, pi_etoile=0.02, phi_b=PARAMETRES_DE_REFERENCE.finances_publiques.phi_b.valeur):
    t = PARAMETRES_DE_REFERENCE
    return dataclasses.replace(
        t, finances_publiques=varier(t.finances_publiques, phi=phi, phi_b=phi_b),
        banque_centrale=varier(t.banque_centrale, a_I=a_I, pi_etoile=pi_etoile))


@functools.lru_cache(maxsize=None)
def sortie(nom, **reglages):
    resultat = partie.jouer(lire_texte(PROGRAMMES[nom]), tables(**reglages))
    return rapport.mettre_en_page(resultat, "abc1234")


def d_un_trait(texte):
    """Texte aux replis effacés, pour y chercher une phrase."""
    return " ".join(texte.split())


@pytest.fixture
def lancer(tmp_path, capsys):
    """Lance la commande sur un texte de journal ; rend (code, sortie, erreur)."""
    def executer(texte=None, *arguments):
        if texte is not None:
            fichier = tmp_path / "ordres.txt"
            fichier.write_text(texte, encoding="utf-8")
            arguments = (str(fichier), *arguments)
        code = commande.main(arguments)
        lu = capsys.readouterr()
        return code, lu.out, lu.err
    return executer


# --------------------------------------------------------------------------
# Journal
# --------------------------------------------------------------------------


def test_lecture_d_un_journal():
    lu = lire_texte("# titre\n\n 13 ; -0,25 # retrait\n1;+1\n20 ; −0.5\n30 ; 1,1\n")
    assert lu == (OrdreLu(1, 0.01), OrdreLu(13, -0.0025), OrdreLu(20, -0.005), OrdreLu(30, 0.011))
    assert lire_texte("") == lire_texte("# rien\n") == ()


def test_journaux_d_exemple(tmp_path):
    assert lire_fichier(A) == (OrdreLu(1, 0.01), OrdreLu(13, 0.0)) and JOURNAL_PAR_DEFAUT == A
    assert lire_fichier(B) == (OrdreLu(1, 0.01),)
    # Marque d'ordre des octets et fins de ligne d'un éditeur Windows.
    copie = tmp_path / "windows.txt"
    copie.write_bytes(b"\xef\xbb\xbf" + A.read_bytes().replace(b"\n", b"\r\n"))
    assert lire_fichier(copie) == lire_fichier(A)


@pytest.mark.parametrize("texte, motif", [
    ("1 1", "ligne 1, « 1 1 » illisible"), ("\n1 ; un", "ligne 2"), ("1 ; 1 ; 1", "illisible"),
    ("1 ; nan", "illisible"), ("1 ; 1e3", "illisible"), ("-1 ; 1", "illisible"), ("1,5 ; 1", "illisible"),
    ("1 ;", "illisible"), ("٣ ; 1", "illisible"), ("0 ; 1", "mois 0 : entier de 1 à 120"),
    ("121 ; 1", "mois 121 : entier de 1 à 120"),
    ("1 ; 1\n13 ; 0,125", "ligne 2, écart « 0,125 » : deux décimales au plus"),
    ("1 ; −1.000", "ligne 1, écart « −1.000 » : deux décimales au plus"), ("1 ; 1\n1 ; 2", "ligne 2, second ordre pour le mois 1"),
])
def test_journal_mal_ecrit(lancer, texte, motif):
    with pytest.raises(JournalIllisible, match=motif):
        lire_texte(texte)
    code, out, err = lancer(texte)
    assert code == 1 and out == "" and motif in d_un_trait(err)
    assert err.startswith("Journal refusé : ") and err.endswith(f"\n{messages.AUCUNE_SIMULATION}\n")


def test_extrait_cite_tronque(lancer):
    """Au plus 40 caractères d'une ligne illisible ou d'un écart trop précis sont cités."""
    for ligne, cite in (("x" * 40, "« " + "x" * 40 + " »"), ("x" * 5000, "« " + "x" * 40 + "… »"),
                        ("1 ; 0," + "1" * 5000, "« 0," + "1" * 38 + "… »")):
        code, _, err = lancer(ligne)
        assert code == 1 and cite in d_un_trait(err) and len(err) < 300


def test_fichier_illisible(lancer, tmp_path):
    latin = tmp_path / "latin.txt"
    latin.write_bytes("# hausse forcée".encode("latin-1"))
    for chemin, motif in ((tmp_path / "absent.txt", "fichier introuvable"),
                          (tmp_path, "fichier impossible à lire"), (latin, "fichier texte UTF-8")):
        code, out, err = lancer(None, str(chemin))
        assert code == 1 and out == "" and motif in d_un_trait(err), chemin


def test_aide_et_commande_mal_ecrite(lancer):
    for argument in ("--aide", "--help", "-h"):
        assert lancer(None, argument) == (0, commande.AIDE, "")
    for arguments in ((str(A), str(B)), ("--phi",)):
        assert lancer(None, *arguments) == (2, "", commande.AIDE)


def test_limites_de_saisie_dites_avant_l_essai():
    """L'aide et le README disent la hausse maximale du catalogue, la limite du mois 1, l'alerte et les
    signaux du rapport, dans les mêmes mots."""
    lisez_moi = (RACINE / "README.md").read_text(encoding="utf-8")
    hausse = points(100.0 * ECART_TAUX.borne.hausse_max, signe=False).replace(",00", "")
    for texte in (commande.AIDE, lisez_moi):
        assert f"au plus {hausse} au-dessus de la règle ; au mois 1, une baisse ne peut pas mener à un " \
               "taux négatif ; plus tard, elle est acceptée, avec une alerte si la règle du mois 1, plus " \
               "votre écart, donne un taux négatif. Le rapport signale les mois où le taux directeur ou le taux des dépôts est " \
               "négatif." in d_un_trait(texte)
    assert max(map(len, commande.AIDE.split("\n"))) <= rapport.LARGEUR
    assert "rapport impossible à écrire" in lisez_moi


def test_cran_de_saisie():
    """Le cran toléré par l'avertissement de retrait est le plus petit écart qu'un journal porte."""
    assert lire_texte("1 ; 0,01") == (OrdreLu(1, ev.CRAN_DE_SAISIE),)
    with pytest.raises(JournalIllisible):
        lire_texte("1 ; 0,001")


# --------------------------------------------------------------------------
# Nombres
# --------------------------------------------------------------------------


def test_ecriture_des_nombres():
    assert [niveau(x) for x in (3.018, -0.98, -0.001, 0.0)] == ["3,02", "−0,98", "0,00", "0,00"]
    assert [ecart(x) for x in (1.0, -0.5, 0.004, -0.004, 0.0)] == [
        "+1,00", "−0,50", "0,00", "0,00", "0,00"]
    assert [points(x, signe=True) for x in (1.996, 1.99, -2.0, 0.0)] == [
        "+2,00 points", "+1,99 point", "−2,00 points", "0,00 point"]
    assert points(3.0, signe=False) == "3,00 points"


# --------------------------------------------------------------------------
# Rapport
# --------------------------------------------------------------------------


@pytest.mark.parametrize("nom", PROGRAMMES)
@pytest.mark.parametrize("phi", [1.0, 0.0])
def test_forme_de_la_sortie(nom, phi):
    """Critères 9, 11 et 14 : largeur, zéros sans signe, parties dans l'ordre, vocabulaire du joueur."""
    texte = sortie(nom, phi=phi)
    lignes = texte.split("\n")
    assert max(map(len, lignes)) <= rapport.LARGEUR and texte.endswith("\n") and "\xa0" not in texte
    assert "+0,00" not in texte and "−0,00" not in texte and "nan" not in texte and "None" not in texte
    assert not any(ligne != ligne.rstrip() or ligne.startswith(("%", ":", ";", "»")) for ligne in lignes)
    titres = [avant for avant, trait in zip(lignes, lignes[1:]) if trait == "-" * rapport.LARGEUR]
    assert [t[:2] for t in titres] == ["1.", "2.", "3.", "4.", "5.", "6.", "DÉ"]
    mots = set(texte.replace("'", " ").replace(".", " ").replace(",", " ").lower().split())
    assert not mots & {"tour", "tours", "pas_t", "i_cb", "r̂*", "φ", "ecart_taux"}


def test_replis_autour_des_guillemets():
    """Ni « « » en fin de ligne, ni « » » en début, quelle que soit la place du repli : le texte est
    décalé d'une colonne à chaque essai. Témoin : sans le lien, le repli tomberait après « « »."""
    coupe = 0
    for n in range(1, rapport.LARGEUR):
        texte = f"{'x' * n} « mot » suite"
        lignes = rapport.paragraphe(texte)
        assert " ".join(lignes) == texte and max(map(len, lignes)) <= rapport.LARGEUR
        assert not any(x.endswith("«") or x.startswith("»") for x in lignes), n
        coupe += any(x.endswith("«") for x in textwrap.wrap(texte, rapport.LARGEUR))
    assert coupe


def test_deux_nombres_ne_se_touchent_jamais():
    """Une baisse de 100 points au mois 2, acceptée, porte l'écart des prix au-delà de 1 000 %."""
    c = partie.jouer(lire_texte("2 ; -100")).comparaison
    prix = next(e for e in c.effets if e.nom == "prix")
    assert max(prix.valeurs) > 1000.0
    ligne = next(x for x in rapport._effets(c) if x.startswith(rapport._EFFETS["prix"]))
    assert ligne[len(rapport._EFFETS["prix"]):].split() == [*map(ecart, prix.valeurs), *"————"]
    assert rapport._colonnes(("+1,00", "—"), 8) == "   +1,00       —"
    assert rapport._colonnes(("+12345,67",) * 2, 8) == " +12345,67 +12345,67"


def test_les_tableaux_affichent_la_comparaison():
    """Colonne par colonne, sans permutation."""
    c = partie.jouer(lire_texte(PROGRAMMES["A"])).comparaison
    lignes = sortie("A").split("\n")

    def valeurs(debut, rang=0):
        return [x for x in lignes if x.startswith(debut)][rang][len(debut):].split()

    assert valeurs("Dette publique, points de PIB") == [*map(ecart, c.dette), *"————"]
    for e in c.effets:
        libelle = rapport._EFFETS[e.nom]
        assert valeurs(libelle) == [*map(ecart, e.valeurs), *(map(ecart, e.cumuls) if e.cumuls else "————")]
        assert valeurs(libelle, 1)[0] == str(e.visible) and valeurs(libelle, 1)[-1] == ecart(e.reste)
    x = c.taux[2]
    assert valeurs("13 ") == [niveau(x.regle), ecart(x.ecart), niveau(x.taux), niveau(x.sans),
                              niveau(x.reel_des_depenses), niveau(x.reel_constate), niveau(x.inflation)]
    y = c.regles[2]
    assert valeurs("13 ", 1) == [*map(ecart, (y.cible, y.inflation, y.neutre, y.total))]
    assert set(rapport._POSTES) == set(c.repartition)
    rangs = [i for i, ligne in enumerate(lignes) if ligne.startswith("Ménages : ")]
    for i, poste in enumerate(rapport._POSTES, start=rangs[0]):
        assert lignes[i].split()[-4:] == [*map(ecart, c.repartition[poste])]


def test_en_tete():
    """Départ, durée, graine, commit, tables et réglages provisoires ; la graine dite est celle jouée."""
    texte = d_un_trait(sortie("A"))
    assert ("Pays A, 120 mois, graine 0. Moteur abc1234. Paramètres : tables de référence de ce commit."
            in texte) and "Réglages provisoires : ces chiffres changeront" in texte
    etat = partie.depart().etat
    assert (etat.identifiant, etat.graine, etat.t) == ("A", 0, 0)


def test_journal_vide():
    """Critère 1 : aucun message, aucune alerte, aucun mécanisme annoncé, et des écarts nuls."""
    texte = sortie("vide")
    assert "Aucun ordre : le taux suit la règle." in texte and "\nAucun message.\n" in texte
    for absent in ("Alerte", "Attention", "rappel", "Taux plus", "À certains mois", "+1", "−1"):
        assert absent not in texte
    # Un seul ordre, à la règle : même absence.
    assert "\nMois 5  : retour à la règle.\n" in sortie("nul") and "\nAucun message.\n" in sortie("nul")


@pytest.mark.parametrize("phrase, avec, sans", [
    ("votre ordre prend effet. Écart : 0,00 → +1,00 point. Règle : ", "A", "vide"),
    ("Écart : +1,00 → 0,00 point.", "A", "B"),
    ("point au-dessus de la règle, sans retour prévu.", "B", "A"),
    ("Vos ménages vont épargner plus et dépenser moins.", "A", "baisse"),
    ("Vos ménages vont épargner moins et dépenser plus.", "baisse", "A"),
    ("Cette dépense manquera quand vous relèverez le taux", "baisse", "A"),
    ("Attention : la règle est passée sous votre taux de départ. Tout relâcher d'un coup fait rebondir "
     "l'inflation. Un an après, un quart ou plus du plus grand effet sur les prix est effacé. Si la hausse "
     "est restée à ce niveau six mois ou plus, en retirer un quart tous les six mois affaiblit ce rebond.",
     "A", "quarts"),
    ("Attention : la règle est passée au-dessus de votre taux de départ. Tout relâcher d'un coup fait "
     "retomber l'inflation. Un an après, un quart ou plus du plus grand effet sur les prix est effacé. Si "
     "la baisse est restée à ce niveau six mois ou plus, en retirer un quart tous les six mois "
     "affaiblit cette chute.", "baisse", "A"),
    ("Taux de départ : 3,02 %.", "inversion forte", "vide"),
    ("en retirer un quart tous les six mois affaiblit cette chute.", "baisse", "baisse maintenue"),
    ("Mois 12, rappel. Votre écart de +1,00 point est en place depuis 12 mois ;", "A", "vide"),
    ("Mois 24, rappel : 24 mois.", "B", "A"),
    ("Taux directeur négatif, mois 13 à 18 ; plus bas : ", "taux négatif", "A"),
    ("Mois 120, fin du rapport : votre écart de +1,00 point est encore en place.", "B", "A"),
    ("votre décision ne relève plus le taux que de", "B", "A"),
    ("Tenu sans fin, l'écart cesserait d'agir sur l'inflation, mais seulement après plusieurs dizaines "
     "d'années ; seuls les prix resteraient plus bas, d'environ 4 % par point d'écart.", "B", "A"),
    ("votre décision n'abaisse plus le taux que de", "baisse maintenue", "B"),
    ("seuls les prix resteraient plus hauts,", "baisse maintenue", "B"),
    ("Alerte, mois 1 : votre écart passe de 0,00 à 4,00 points au-dessus de la règle.", "taux négatif", "A"),
    ("Alerte, mois 2 : votre écart sera de −10,00 points. Si la règle restait à 3,02 %, le taux "
     "directeur serait de −6,98 %.", "J2, −10 au mois 2", "J2, −3"),
    ("Taux des dépôts négatif, mois 2 à 9 ; plus bas : −0,98 % au mois 2.", "J2, −3", "A"),
    ("Alerte, mois 7 : votre écart passe de 2,00 à 3,00 points au-dessus", "forte hausse", "taux négatif"),
    ("elle revient quand le taux redescend, ou peu à peu s'il reste haut.", "A", "baisse"),
    ("elle manque quand le taux remonte, ou peu à peu s'il reste bas.", "baisse", "A"),
    ("Plein emploi du mois 17 au mois 24 : toute la main-d'œuvre est employée, la production ne peut plus "
     "monter qu'au rythme de cette main-d'œuvre et de la productivité.", "plein emploi", "A"),
    ("Plein emploi du mois 66 au mois 69 : ", "plein emploi tardif", "B"),
    ("À certains mois, l'un des deux taux réels est au-dessus du scénario sans décision et l'autre "
     "au-dessous.", "A", "B"),
    ("Intérêts de la dette : couverts par l'impôt.", "A", None),
    ("Ce rapport montre l'effet de votre taux seul.", "vide", None),
])
def test_chaque_phrase_a_son_cas_et_son_temoin(phrase, avec, sans):
    """Critère 5, dans la sortie : la phrase paraît dans un cas et manque dans l'autre."""
    assert phrase in d_un_trait(sortie(avec))
    assert sans is None or phrase not in d_un_trait(sortie(sans))


def test_textes_sous_interets_non_couverts():
    """φ = 0 : ni effacement, ni « couverts par l'impôt » ; la fin reste annoncée."""
    texte = d_un_trait(sortie("B", phi=0.0))
    assert "couverts par l'impôt" not in texte and "Tenu sans fin" not in texte
    assert "encore en place" in texte and "Cible d'inflation : 2,00 % (fixe dans cette version)." in texte


def test_les_chiffres_des_parametres_sont_calcules():
    """Critère 7 (P439) : k suit a_I ; la cible affichée suit la table."""
    assert "d'environ 2 % par point d'écart" in d_un_trait(sortie("B", a_I=0.5))
    assert "Cible d'inflation : 10,00 %" in sortie("vide", pi_etoile=0.10)


IMPOT_ET_DETTE = (
    "L'impôt des ménages comprend un supplément quand la dette publique, caisse de l'État déduite, dépasse un niveau calculé par "
    "le modèle, ou une réduction quand elle est au-dessous : {} % de l'écart par an.")


@pytest.mark.parametrize("phi_b, ecrit", [(0.05, "5"), (0.1, "10"), (0.025, "2,5")])
def test_phrase_de_l_impot_et_de_la_dette(phi_b, ecrit):
    """§ 11.5 de `docs/blocs/fermeture_budgetaire.md` : texte et place exacts, taux lu sur φ_b, absent à φ_b = 0. Mutations : « 5 % »
    en dur ; phrase gardée à φ_b = 0 ; phrase avant « Ce rapport montre… » ou dans les définitions."""
    avant = "Les impôts et les dépenses publiques suivent ici leur règle : il ne dit pas si le taux pèse plus ou moins qu'eux."
    texte = sortie("A", phi_b=phi_b)
    assert f"{avant} {IMPOT_ET_DETTE.format(ecrit)} DÉFINITIONS" in d_un_trait(texte)
    assert "\nL'impôt des ménages comprend" in texte and d_un_trait(texte).count("caisse de l'État déduite") == 1
    sans = d_un_trait(sortie("A", phi_b=0.0))
    assert "caisse de l'État" not in sans and f"{avant} DÉFINITIONS" in sans


@pytest.mark.parametrize("nom", ["B", "baisse", "baisse maintenue"])
def test_la_phrase_de_l_impot_et_de_la_dette_est_vraie(nom):
    """Mêmes contrôles sur les trajectoires d'un rapport : le rappel est positif quand la dette consolidée, recalculée sur
    l'ouverture, dépasse la dette visée, négatif quand elle est au-dessous ; les fonds propres de la banque centrale sont nuls, sans
    quoi « caisse de l'État déduite » serait inexact. Mutation : signe du rappel."""
    pays = partie.depart()
    tours = partie.derouler(pays, partie.saisir_les_ordres(lire_texte(PROGRAMMES[nom]), pays)[0])
    p = pays.parametres
    b_bar = formes.dette_visee(entrees_des_tables(p, pi_etoile=0.02, p_0=1.0, pr_0=1.0, N_pa_0=1.0), leviers_de_reference(p))
    signes = set()
    for x in tours:
        o = x.ouverture
        brute = o.B_H + o.B_Bk + o.B_CB
        assert abs(o.B_CB + o.L_CB - o.Res - o.M_G) <= 1e-12 * brute
        visee = b_bar * 12 * o.registre_prix[0] * 1.02 ** (1 / 12) * o.pr * (1 - p.travail.U_eq) * o.N_pa
        ecart_de_dette = brute - o.M_G - visee
        if abs(ecart_de_dette) > 1e-9 * brute:  # au-dessous, arrondi du départ
            signes.add(ecart_de_dette > 0)
            assert (x.variables["T_rap"] > 0) is (ecart_de_dette > 0), x
    assert signes == {"B": {True}, "baisse": {True, False}, "baisse maintenue": {False}}[nom]


SUITES = [  # mois, dernier, plus bas, mois du plus bas ; période écrite
    ((13, 18, -1.38, 15), "négatif, mois 13 à 18 ; plus bas : −1,38 % au mois 15."),
    ((120, 120, -0.2, 120), "négatif au mois 120 : −0,20 %."),
    ((15, 15, -0.004, 15), "négatif au mois 15 : moins de 0,01 point sous zéro."),
    ((3, 4, -0.004, 4), "négatif, mois 3 à 4 ; plus bas : moins de 0,01 point sous zéro au mois 4."),
]


@pytest.mark.parametrize("suite, periode", SUITES)
@pytest.mark.parametrize("genre, sujet, explication", [
    (ev.TauxNegatif, "Taux directeur",
     "Il s'applique tel quel : le modèle n'a pas de billets, personne n'y échappe."),
    (ev.TauxDesDepotsNegatif, "Taux des dépôts",
     "La banque le fixe au-dessous du taux directeur du mois précédent : vos ménages et vos entreprises "
     "paient pour garder leur argent. Dans la réalité, les banques répercutent rarement un taux négatif sur "
     "les ménages ; le modèle, lui, le répercute en entier."),
])
def test_taux_negatif_explique_a_sa_premiere_suite(genre, sujet, explication, suite, periode):
    assert messages.evenement(genre(*suite, True)) == f"{sujet} {periode} {explication}"
    assert messages.evenement(genre(*suite, False)) == f"{sujet} de nouveau {periode}"


def test_chaque_taux_negatif_explique_une_fois():
    """Quatre suites, deux par taux : chaque explication paraît une fois, à la première."""
    texte = d_un_trait(sortie("J2, −10 au mois 2"))
    for debut, explication, suivante in (
            ("Taux directeur négatif, mois 2 à 12 ; plus bas : −6,98 % au mois 2. Il s'applique",
             "Il s'applique tel quel", "Taux directeur de nouveau négatif, mois 24 à 89 ; plus bas : "
             "−1,83 % au mois 29. Taux des dépôts"),
            ("Taux des dépôts négatif, mois 3 à 14 ; plus bas : −7,98 % au mois 3. La banque le fixe",
             "La banque le fixe", "Taux des dépôts de nouveau négatif, mois 24 à 120 ; plus bas : "
             "−2,83 % au mois 30. Mois 25,")):
        assert debut in texte and suivante in texte and texte.count(explication) == 1


def test_taux_des_depots_defini():
    """Dans tout rapport, témoin compris ; la définition nomme la partie des messages."""
    for nom in ("vide", "A", "J2, −3"):
        assert ("Taux des dépôts (partie 5) : taux que la banque verse sur les dépôts des ménages et des "
                "entreprises, % par an ; c'est le taux directeur du mois précédent, moins la marge de la "
                "banque. Il peut donc être négatif quand le taux directeur est positif."
                ) in d_un_trait(sortie(nom).split("\nDÉFINITIONS\n")[1])


@pytest.mark.parametrize("nom, directeur, depots", [
    ("J2, −3", 0, 1), ("J2, 4 puis 0", 0, 1), ("J2, −10 au mois 2", 2, 2), ("vide", 0, 0)])
def test_mois_et_plus_bas_annonces_egaux_aux_series(nom, directeur, depots):
    """Critère J2 de la fiche T5 : mois couverts, plus bas et son mois, au centième, lus dans le texte et
    dans les séries ; aucun message sur le témoin."""
    pays = partie.depart()
    serie = partie.derouler(pays, partie.saisir_les_ordres(lire_texte(PROGRAMMES[nom]), pays)[0])
    for taux, series, nombre in (("directeur", [x.variables["i_CB"] for x in serie], directeur),
                                 ("des dépôts", [x.ouverture.i_D for x in serie], depots)):
        dits = re.findall(rf"Taux {taux}(?: de nouveau)? négatif, mois (\d+) à (\d+) ; plus bas : (\S+) % au mois (\d+)\.",
                          d_un_trait(sortie(nom)))
        assert len(dits) == len(re.findall(rf"Taux {taux}(?: de nouveau)? négatif", d_un_trait(sortie(nom))
                                           )) == nombre
        assert [m for debut, fin, *_ in dits for m in range(int(debut), int(fin) + 1)] == [
            m for m, i in enumerate(series, 1) if i < 0.0]
        for debut, fin, bas, mois in dits:
            suite = series[int(debut) - 1:int(fin)]
            assert niveau(100.0 * min(suite)) == bas and series[int(mois) - 1] == min(suite)


def test_plein_emploi_d_un_seul_mois():
    assert messages.evenement(ev.PleinEmploi(17, 17)) == (
        "Plein emploi au mois 17 : toute la main-d'œuvre est employée, la production ne peut plus monter "
        "qu'au rythme de cette main-d'œuvre et de la productivité.")


def test_retrait_dit_avant_le_nouvel_episode():
    texte = d_un_trait(sortie("changement de signe"))
    mois_13 = texte[texte.index("Mois 13, votre ordre"):]
    assert mois_13.index("Attention : ") < mois_13.index("Vos ménages vont épargner moins")


def test_definitions_et_arrondis():
    texte = d_un_trait(sortie("A"))
    for phrase in (
            "Écart de taux (parties 1, 2 et 5) : points que votre ordre ajoute à la règle, ou lui retire. "
            "Écart au scénario sans décision (parties 2 et 3) : valeur avec votre décision, moins "
            "(points) ou rapportée à (%) la valeur du même mois sans elle. Cumul (partie 3) : ",
            "4. QUI GAGNE (+), QUI PERD (−) (en volume ; écart cumulé, en % du PIB cumulé sans décision)",
            "Partie 4, en volume : chaque flux payé ou reçu est divisé par le niveau des prix de son mois, "
            "le PIB aussi. Somme depuis le mois 1 avec votre décision, moins la même somme sans elle, en % "
            "du PIB cumulé sans décision.",
            "d'après le taux neutre et l'inflation sur 12 mois du mois précédent.",
            "Niveau des prix : indice des prix du mois.",
            "Reste au mois 120 : écart au scénario sans décision, ce mois-là."):
        assert phrase in texte
    assert "\nSommes justes à 0,02 près, par arrondi.\n\n5. " in sortie("A")
    assert "\nMois : de 1 à 120. Écart : deux décimales au plus.\n" in commande.AIDE


def test_une_seule_mention_de_retour():
    """L'ordre le plus tardif seul porte « sans retour prévu » ; « retour à la règle » ne le porte pas."""
    texte = sortie("forte hausse")
    assert texte.count("sans retour prévu") == 1 and sortie("A").count("sans retour prévu") == 0
    assert "\nMois 7   : 3,00 points au-dessus" in texte and "\nMois 100 : 0,25 point au-dessus" in texte


# --------------------------------------------------------------------------
# Refus et arrêts
# --------------------------------------------------------------------------


@pytest.mark.parametrize("texte, attendu", [
    ("1 ; 5", "Ordre refusé, mois 1 : 5 points au-dessus de la règle. Maximum : 4 points, soit un taux de "
              "7,02 % ce mois-ci. Écart en place : 0 point."),
    ("1 ; 1\n9 ; 4,01", "Ordre refusé, mois 9 : 4,01 points au-dessus de la règle. Maximum : 4 "
                            "points. Écart en place : 1 point."),
    ("1 ; −4", "Ordre refusé, mois 1 : un écart de −4 points donnerait un taux de −0,98 %. Plus forte "
               "baisse possible : −3,02 points, soit un taux de 0 %. Écart en place : 0 point."),
])
def test_refus_sans_simulation(lancer, monkeypatch, texte, attendu):
    """Critère 6. Les nombres sont ceux des tables de référence, écrits par `nations.leviers`."""
    monkeypatch.setattr(partie, "derouler", lambda *_: pytest.fail("simulation faite"))
    code, out, err = lancer(texte)
    assert code == 1 and out == ""
    assert d_un_trait(err) == f"{attendu} {messages.AUCUNE_SIMULATION}"


def test_refus_d_une_autre_cible():
    pays = partie.depart(tables(pi_etoile=0.0))
    with pytest.raises(commande.RefusDeSaisie) as e:
        partie.saisir_les_ordres((OrdreLu(3, 0.01),), pays)
    assert messages.refus(e.value) == (
        "Ordre refusé, mois 3 : la cible d'inflation est de 0 %. Dans cette version, le levier de taux "
        "n'est ouvert qu'à une cible de 2 %.")


def test_autre_refus():
    ordre = Ordre(2, "A", "ecart_taux", 0.01)
    with pytest.raises(commande.RefusDeSaisie) as e:
        saisir(Journal(), ordre, pas_courant=5, cible=0.02, prescription=0.03)
    assert messages.refus(e.value) == (
        "Ordre refusé, mois 3 : tour déjà joué ; premier tour ouvert : 6.")


def test_alerte_nee_d_une_annulation():
    """P736 : un `AlerteDeHausse`, un message, quel que soit le geste."""
    journal = Journal((Ordre(0, "A", "ecart_taux", 0.04), Ordre(6, "A", "ecart_taux", 0.03)))
    alerte, = annuler(journal, 0, "A", "ecart_taux", pas_courant=0).alertes
    assert messages.alerte(alerte).startswith(
        "Alerte, mois 7 : votre écart passe de 0,00 à 3,00 points au-dessus de la règle.")


def test_alerte_depuis_une_baisse():
    """L'écart en place est sous la règle : les deux nombres portent leur signe."""
    pays = partie.depart()
    for en_place, attendu in ((-0.02, "de −2,00 à +3,00 points par rapport à la règle."),
                              (0.0, "de 0,00 à 3,00 points au-dessus de la règle."),
                              (0.01, "de 1,00 à 3,00 points au-dessus de la règle.")):
        _, (alerte,) = partie.saisir_les_ordres((OrdreLu(1, en_place), OrdreLu(13, 0.03)), pays)
        assert messages.alerte(alerte).startswith(f"Alerte, mois 13 : votre écart passe {attendu} Une ")


@pytest.mark.parametrize("ordres, attendues", [
    ("2 ; −10", ["Alerte, mois 2 : votre écart sera de −10,00 points. Si la règle restait à 3,02 %, le taux "
                 "directeur serait de −6,98 %."]),
    ("2 ; −3,02", []),  # règle du mois 1 : 3,02 % exactement, taux nul
    ("2 ; −3,03", ["Alerte, mois 2 : votre écart sera de −3,03 points. Si la règle restait à 3,02 %, le "
                   "taux directeur serait de −0,01 %."]),
    ("1 ; 4\n13 ; −4\n25 ; 4", [
        "Alerte, mois 1 : votre écart passe de 0,00 à 4,00 points au-dessus de la règle. Une hausse de "
        "cette taille, suivie d'un autre choc, peut conduire à un taux négatif.",
        "Alerte, mois 13 : votre écart sera de −4,00 points. Si la règle restait à 3,02 %, le taux "
        "directeur serait de −0,98 %.",
        "Alerte, mois 25 : votre écart passe de −4,00 à +4,00 points par rapport à la règle. Une hausse de "
        "cette taille, suivie d'un autre choc, peut conduire à un taux négatif."]),
])
def test_alertes_de_baisse_et_de_hausse(ordres, attendues):
    """P747 : les deux genres d'alerte, dans l'ordre des mois."""
    _, alertes = partie.saisir_les_ordres(lire_texte(ordres), partie.depart())
    assert [messages.alerte(a) for a in alertes] == attendues


def test_alerte_de_baisse_presque_nulle():
    assert messages.alerte(AlerteDeBaisse(6, -0.01, 0.00996, -0.00004)) == (
        "Alerte, mois 7 : votre écart sera de −1,00 point. Si la règle restait à 1,00 %, le taux "
        "directeur serait sous zéro de moins de 0,01 point.")


@pytest.mark.parametrize("effet, dit", [(0.004, False), (0.006, True), (None, False)])
def test_effacement_sans_effet_a_afficher(effet, dit):
    """« ne relève plus le taux que de 0,00 point » ne s'écrit pas ; la suite reste."""
    for hausse in (True, False):
        texte = messages.evenement(ev.Effacement(120, hausse, effet, 3.9))
        assert ("La règle compense peu à peu votre écart" in texte) is dit and "0,00" not in texte
        assert texte.startswith("Tenu sans fin, l'écart cesserait d'agir") is not dit


@pytest.mark.parametrize("erreur, attendu", [
    (DefautComptable("caisse négative", t=4, phase="5"),
     "Le modèle s'est arrêté au mois 5 : l'économie est sortie de ce qu'il sait calculer. Aucun effet "
     "n'est publié.\nDétail technique : caisse négative."),
    (RefusDuMoteur("plan négatif", t=0),
     "Le modèle s'est arrêté au mois 1 : l'économie est sortie de ce qu'il sait calculer. Aucun effet "
     "n'est publié.\nDétail technique : plan négatif."),
    (RefusDuMoteur("table refusée"),
     "Le modèle s'est arrêté avant le mois 1. Aucun effet n'est publié.\nDétail technique : table "
     "refusée."),
])
def test_arret_sans_effet_publie(lancer, monkeypatch, erreur, attendu):
    def arreter(*_):
        raise erreur
    monkeypatch.setattr(partie.socle, "derouler", arreter)
    code, out, err = lancer("1 ; 1")
    assert code == 1 and out == "" and d_un_trait(err) == d_un_trait(attendu)
    assert "\nDétail technique : " in err


# --------------------------------------------------------------------------
# Sortie identique, UTF-8, version
# --------------------------------------------------------------------------


def test_sortie_identique_a_l_octet():
    """Critère 8 : deux processus, à graines de hachage et encodages de console différents (cp1252 :
    poste Windows), écrivent les mêmes octets, en UTF-8, fins de ligne « \\n »."""
    octets = [subprocess.run([sys.executable, "-m", "nations.interface"], capture_output=True, check=True,
                             env={**os.environ, "PYTHONHASHSEED": graine, "PYTHONIOENCODING": encodage}
                             ).stdout for graine, encodage in (("1", "cp1252"), ("2", "utf-8"))]
    assert octets[0] == octets[1] and b"\r" not in octets[0]
    texte = octets[0].decode("utf-8")
    assert "−" in texte and "→" in texte
    corps = texte[texte.index("\n1. VOTRE DÉCISION"):]
    assert corps == sortie("A")[sortie("A").index("\n1. VOTRE DÉCISION"):]


NON_ECRIT = ("Le rapport n'a pas pu être écrit en entier. Vérifiez la destination et la place "
             "libre sur le disque, puis relancez la commande.")


def _lancer_vers(sortie_standard):
    return subprocess.run([sys.executable, "-m", "nations.interface"], stdout=sortie_standard,
                          stderr=subprocess.PIPE, check=False)


def test_tube_ferme_par_son_lecteur():
    lecture, ecriture = os.pipe()
    os.close(lecture)
    try:
        rendu = _lancer_vers(ecriture)
    finally:
        os.close(ecriture)
    assert b"Traceback" not in rendu.stderr
    if os.name == "posix":  # ailleurs, un tube fermé peut se dire par une autre `OSError`
        assert (rendu.returncode, rendu.stderr) == (0, b"")


@pytest.mark.skipif(not Path("/dev/full").exists(), reason="périphérique toujours plein, sous Linux")
def test_sortie_impossible_a_ecrire():
    with open("/dev/full", "wb") as plein:
        rendu = _lancer_vers(plein)
    assert rendu.returncode == 1
    assert d_un_trait(rendu.stderr.decode()) == NON_ECRIT


@pytest.mark.skipif(os.name != "posix", reason="fermeture d'une sortie par le shell")
def test_sortie_fermee():
    """Python lancé sans `uv run`, qui remplacerait une sortie fermée par `/dev/null`."""
    rendu = subprocess.run(["sh", "-c", 'exec "$0" -m nations.interface >&-', sys.executable],
                           capture_output=True, check=False)
    assert rendu.returncode == 1 and d_un_trait(rendu.stderr.decode()) == NON_ECRIT


@pytest.mark.parametrize("arguments, fermees, code", [
    (["--aide"], ("stdout", "stderr"), 1), (["--inconnu"], ("stderr",), 2), (["/inexistant"], ("stderr",), 1)])
def test_sorties_fermees_sans_exception(monkeypatch, arguments, fermees, code):
    """Sans sortie d'erreur, la phrase est perdue, mais le code ne change pas."""
    for nom in fermees:
        monkeypatch.setattr(sys, nom, None)
    assert commande.main(arguments) == code


def test_version_du_depot():
    attendu = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RACINE, capture_output=True,
                             text=True, check=True).stdout.strip()
    assert version.version() in (attendu, f"{attendu}, src/ modifié")


def test_version_selon_les_reponses_de_git(monkeypatch):
    """`src/` modifié, puis chaque réponse manquante ou étrangère à ce dépôt."""
    propres = {"rev-parse --short": "abc1234", "rev-parse --show-prefix": "src/",
               "ls-files nations/__init__.py": "nations/__init__.py", "status --porcelain -- .": ""}
    for changement, attendu in (
            ({}, "abc1234"),
            ({"status --porcelain -- .": "?? nations/x.py"}, "abc1234, src/ modifié"),
            ({"status --porcelain -- .": None}, version.INCONNUE),
            ({"rev-parse --short": None}, version.INCONNUE),
            ({"rev-parse --show-prefix": "ailleurs/src/"}, version.INCONNUE),
            ({"ls-files nations/__init__.py": ""}, version.INCONNUE)):
        reponses = {**propres, **changement}
        monkeypatch.setattr(version, "_git", lambda _, *a, r=reponses: r[" ".join(a).removesuffix(" HEAD")])
        assert version.version() == attendu, changement


def test_version_sans_git_ou_hors_depot(monkeypatch, tmp_path):
    assert version.version(tmp_path) == version.INCONNUE
    monkeypatch.setenv("PATH", str(tmp_path))
    assert version.version() == version.INCONNUE


# --------------------------------------------------------------------------
# Aucun calcul économique (critère 10)
# --------------------------------------------------------------------------

# Seules fonctions admises à calculer : dates, et décalage décimal d'un nombre saisi.
FONCTIONS_ADMISES = {("journal", "pas_du_mois"), ("journal", "mois_du_pas"), ("journal", "lire_texte")}
CALCULS = {"sum", "abs", "min", "max", "round", "pow", "divmod", "fsum", "prod", "scaleb"}
MODULES_DE_CALCUL = {"math", "cmath", "numpy", "statistics", "operator", "fractions", "itertools"}


def calculs(module, texte):
    """Opérations arithmétiques, comparaisons d'ordre et appels de calcul d'un module, hors
    `FONCTIONS_ADMISES` : (ligne, nature). Admis : un texte répété, une constante négative, « | »
    entre types."""
    releves = []

    def visiter(noeud, admis):
        if isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef)):
            admis = admis or (module, noeud.name) in FONCTIONS_ADMISES
        nature = None
        if isinstance(noeud, ast.BinOp) and not isinstance(noeud.op, ast.BitOr):
            repete = isinstance(noeud.op, ast.Mult) and isinstance(noeud.left, ast.Constant) \
                and type(noeud.left.value) is str
            nature = None if repete else type(noeud.op).__name__
        elif isinstance(noeud, ast.AugAssign):
            nature = type(noeud.op).__name__
        elif isinstance(noeud, ast.UnaryOp) and isinstance(noeud.op, ast.USub):
            nature = None if isinstance(noeud.operand, ast.Constant) else "USub"
        elif isinstance(noeud, ast.Compare) and any(
                isinstance(o, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)) for o in noeud.ops):
            nature = "comparaison d'ordre"
        elif isinstance(noeud, ast.Call):
            nom = getattr(noeud.func, "id", getattr(noeud.func, "attr", None))
            nature = nom if nom in CALCULS else None
        elif isinstance(noeud, (ast.Import, ast.ImportFrom)):
            noms = [a.name for a in noeud.names] if isinstance(noeud, ast.Import) else [noeud.module or ""]
            nature = next((n for n in noms if n.split(".")[0] in MODULES_DE_CALCUL), None)
        elif isinstance(noeud, ast.FormattedValue) and noeud.format_spec is not None:
            # « :.2% » multiplie par cent.
            fin = noeud.format_spec.values[-1] if noeud.format_spec.values else None
            nature = "%" if isinstance(fin, ast.Constant) and str(fin.value).endswith("%") else None
        if nature is not None and not admis:
            releves.append((noeud.lineno, nature))
        for enfant in ast.iter_child_nodes(noeud):
            visiter(enfant, admis)

    visiter(ast.parse(texte), False)
    return releves


def test_aucun_calcul_dans_l_interface():
    modules = {p.stem: p.read_text(encoding="utf-8") for p in sorted(INTERFACE.rglob("*.py"))}
    assert {"partie", "rapport", "messages", "__main__"} <= set(modules)
    assert {m: calculs(m, texte) for m, texte in modules.items()} == dict.fromkeys(modules, [])
    # Chaque exemption sert.
    for module, fonction in FONCTIONS_ADMISES:
        assert calculs("autre", modules[module].replace(f"def {fonction}(", "def f(")), fonction


@pytest.mark.parametrize("texte, natures", [
    ("x = 100 * taux", ["Mult"]), ("x = taux - inflation", ["Sub"]), ("x = a / b", ["Div"]),
    ("x += 1", ["Add"]), ("x = -a", ["USub"]), ("x = abs(a)", ["abs"]), ("x = m.fsum(a)", ["fsum"]),
    ("import math", ["math"]), ("from numpy import mean", ["numpy"]), ("if a < 0: pass", ["comparaison d'ordre"]),
    ("f'{a:.2%}'", ["%"]), ("def pas_du_mois(m):\n    return m * 2", ["Mult"]),
    ("x = '-' * 3 or {-1: a} or (a == 1)", []), ("def f(a: int | None): pass", []), ("f'{a:.2f} %'", []),
])
def test_le_controle_de_calcul_sait_echouer(texte, natures):
    """Limites déclarées : un calcul fait dans une autre couche pour l'interface, ou par une méthode
    d'un objet (`Decimal.multiply`), n'est pas vu."""
    assert [nature for _, nature in calculs("rapport", texte)] == natures

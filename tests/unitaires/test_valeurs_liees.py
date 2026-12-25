"""Valeurs mesurées par les tests d'invariants, lues dans le texte de la spécification (#301).

Côté texte du registre `tests/invariants/valeurs_liees.py` : chaque valeur se lit hors
`\\barre{…}` dans chacune des sections qu'il nomme. La lecture (partage des passages barrés, section,
signe, frontières d'un nombre) est celle de `test_etat_stationnaire.py`, chargé par son chemin. Le
côté mesure est la fixture `publier` de `tests/invariants/conftest.py`.
"""

import functools
import importlib.util
import re
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]


def _charger(nom, chemin):
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(nom, chemin)
        sys.modules[nom] = module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return sys.modules[nom]


registre = _charger("valeurs_liees", RACINE / "tests" / "invariants" / "valeurs_liees.py")
lecture = _charger("lecture_des_valeurs_publiees",
                   RACINE / "tests" / "unitaires" / "test_etat_stationnaire.py")


@functools.cache
def _hors_barre(label):
    tex = lecture.SPECIFICATION.read_text(encoding="utf-8")
    return lecture._partager_tex(lecture._section_tex(tex, label))[1]


def _aplatir(texte):
    """Texte où se cherche une phrase : sans passage barré ni « $ », « , » pour « {,} », espace pour
    « \\, », « ~ » et toute suite d'espaces, « % » pour « \\% », « - » pour « − »."""
    for avant, apres in (("¦", " "), ("$", ""), ("{,}", ","), ("\\,", " "), ("~", " "), ("\\%", "%"),
                         ("−", "-")):
        texte = texte.replace(avant, apres)
    return re.sub(r"\s+", " ", texte)


def _lue(valeurs, phrases, hors_barre):
    """Valeurs, ou phrases qui les portent, absentes du texte hors barre."""
    cherchees = [phrase.format(*valeurs) for phrase in phrases]
    if not cherchees:
        return [v for v in valeurs if not lecture._figure(v, hors_barre)]
    texte = _aplatir(hors_barre)
    return [p for p in cherchees
            if not re.search(r"(?<![\d,])" + re.escape(p) + r"(?![\d]|,\d)", texte)]


# Textes encore périmés : à retirer par le commit de republication de #301.
A_REPUBLIER = frozenset((
    "sec:cadre-caisse : 0,025151",
    "sec:cadre-caisse : 0,031579",
    "sec:cadre-caisse : 0,053165",
    "sec:travail-conditions : active aux pas 4 à 12 à \\pi^\\ast = 2 %",
    "tab:criteres-j3 : à \\pi^\\ast = 2 %, la borne est active aux pas 4 à 12 et ne se réactive pas",
    "tab:instabilites : la borne est active aux pas 4 à 12 et ne se réactive pas",
    "sec:travail-emploi : aux pas 4 à 22 pour \\theta_{\\mathit{Tr}} = 0,1",
    "sec:travail-emploi : 3 à 23 pour 0,2",
    "sec:travail-emploi : 2 à 26 pour 0,3",
    "tab:criteres-j3 : 0,966151",
    "tab:criteres-j3 : 0,982287",
    "tab:criteres-j3 : 0,998406",
    "tab:criteres-j3 : négative à partir du pas 7",
    "tab:criteres-j3 : 4 sous \\lambda_v",
    "tab:criteres-j3 : 2 sous \\lambda_{\\mathit{IN}}",
    "tab:criteres-j3 : 6 sous les deux ensemble",
    "tab:criteres-j3 : 1 sous \\psi_\\xi",
    "sec:menages-conditions : 0,172",
    "tab:criteres-j3 : 0,172",
    "sec:menages-conditions : 0,205",
    "tab:criteres-j3 : 0,205",
    "sec:production-conditions : 0,4487 ; 0,5609",
    "sec:menages-conditions : 0,4487 ; 0,5609",
    "sec:production-conditions : 0,7914 ; 0,9892",
    "sec:menages-conditions : 0,7914 ; 0,9892",
    "sec:menages-conditions : 0,7658 ; 0,9573",
    "sec:menages-conditions : 1,077 ; 0,664",
    "sec:menages-inflation : environ 1,04 % du revenu disponible du mois",
    "tab:menages-restitution : 0,575",
    "sec:investissement-conditions : 0,575",
    "sec:menages-conditions : 6,4 \\cdot 10^{-8} ; 2,7 \\cdot 10^{-9}",
    "sec:menages-conditions : 0,998044",
    "sec:menages-conditions : au pas 4 à 2 %",
    "sec:menages-conditions : au pas 10 à 10 %",
    "sec:investissement-financement : +0,63 % sur les 12 pas qui suivent la levée (pas 12 à 23, au pas "
    "15) ; 0,19 % en valeur absolue sur les pas 24 à 39 (au pas 27)",
    "sec:investissement-conditions : 0,8666296541 ; 1,8462326928",
    "sec:investissement-conditions : 1,5076949162 ; 1,0612226538",
    "sec:investissement-conditions : 4,2 \\cdot 10^{-6}",
    "sec:investissement-conditions : rapport du tour 120 au tour 12 de 1,507",
    "sec:investissement-conditions : ne baisse que de 2,0 % au plus",
    "sec:banque-offre : 96,0 ; 80,3",
    "sec:banque-offre : -8,2 % (pas 16)",
    "sec:banque-conditions : 0,7240",
    "sec:banque-conditions : 0,6660",
    "sec:banque_centrale-conditions : 0,503917",
    "sec:banque_centrale-conditions : 2,65 \\cdot 10^{-5} point",
    "sec:banque_centrale-conditions : 1,80 \\cdot 10^{-6} point",
    "sec:banque_centrale-conditions : d'au plus 2,3 \\cdot 10^{-11} (à \\lambda_e = 0,4)",
    "sec:banque_centrale-conditions : 4,28 \\cdot 10^{-4}",
    "sec:finances_publiques-depense : à l'un des pas 6 à 10 selon",
    "sec:finances_publiques-conditions : à l'un des pas 6 à 10 selon",
    "sec:finances_publiques-transferts : 0,0173",
    "sec:finances_publiques-conditions : 0,0173",
    "sec:finances_publiques-transferts : 0,6212",
    "sec:finances_publiques-conditions : 0,6212",
    "sec:finances_publiques-conditions : -24,0",
    "sec:finances_publiques-conditions : -25,5",
    "sec:finances_publiques-depense : atteint au plus 0,023, 0,080 et 0,393 à \\theta_{\\mathit{Tr}} = "
    "0",
    "sec:finances_publiques-depense : 0,517, 0,575 et 0,912 à \\theta_{\\mathit{Tr}} = 0,1",
    "sec:finances_publiques-depense : 0,048027",
    "sec:finances_publiques-depense : 1,000, 1,568, 1,944, 2,130, 2,183 et 2,166 \\cdot 10^{-3} ; "
    "0,016, 0,030, 0,008, 0,461, 1,180 et 1,970 \\cdot 10^{-3}",
    "sec:finances_publiques-depense : pas 12 et 15 à 20",
    "sec:ecartees : pas 12 et 15 à 20",
    "sec:finances_publiques-depense : +8,026 \\cdot 10^{-6}",
    "sec:finances_publiques-conditions : 0,991241",
    "sec:finances_publiques-conditions : 0,972049",
    "sec:finances_publiques-conditions : 0,891505",
    "sec:finances_publiques-conditions : 10,25, 14,79 et 44,07 % à n_a = 12",
    "sec:finances_publiques-conditions : 10,30, 14,81 et 43,92 % à n_a = 52",
    "sec:finances_publiques-conditions : surestime le moteur de 0,8, 1,4 et 2,6 points",
    "sec:finances_publiques-conditions : minimum 2,00 et 10,01 %, au tour 15",
    "sec:finances_publiques-conditions : 9,48",
    "sec:finances_publiques-conditions : 13,35",
    "sec:finances_publiques-conditions : 41,44",
    "sec:finances_publiques-conditions : 0,23 % par an au tour 12 ; 0,0066 % au plus bas, au tour 15",
    "sec:finances_publiques-conditions : 16, 10 et 0 sous (T1)",
    "sec:finances_publiques-conditions : 16, 10 et 3 sous (T1')",
    "sec:finances_publiques-conditions : 110, 19 et 2 sous (T2)",
    "sec:finances_publiques-conditions : aux pas 4 à 27 et 34 à 235 (226 pas",
    "sec:finances_publiques-conditions : aux pas 6 à 24 à 2 %",
    "sec:finances_publiques-conditions : aux pas 14 et 15 à 10 %",
    "sec:finances_publiques-conditions : -9,43",
    "sec:finances_publiques-conditions : -7,67",
    "sec:finances_publiques-conditions : -0,285",
    "sec:finances_publiques-conditions : au pas 220, soit le tour 221",
    "tab:chantiers : au pas 575",
    "tab:chantiers : au pas 1 501",
))


def _cas():
    """Un cas par texte cherché ; une phrase que mesurent plusieurs cas de test n'est lue qu'une fois."""
    vus = {}
    for lien in registre.LIENS:
        for label, phrases in lien.textes:
            cherche = [p.format(*lien.valeurs) for p in phrases] or lien.valeurs
            vus.setdefault(f"{label} : {' ; '.join(cherche)}", (label, lien.valeurs, phrases))
    for ident, (label, valeurs, phrases) in vus.items():
        marques = [pytest.mark.xfail(strict=True, raises=AssertionError,
                                     reason="#301 : valeur à republier dans la spécification")
                   ] if ident in A_REPUBLIER else []
        yield pytest.param(label, valeurs, phrases, id=ident, marks=marques)


@pytest.mark.parametrize("label, valeurs, phrases", list(_cas()))
def test_valeur_mesuree_lue_dans_sa_section(label, valeurs, phrases):
    """Le littéral que le test d'invariants compare à sa mesure se lit, hors barre, dans la section."""
    assert _lue(valeurs, phrases, _hors_barre(label)) == []


def test_lecture_d_une_phrase():
    """Une phrase se lit à travers un passage barré, les espaces et les nombres du mode mathématique ;
    ni une valeur barrée, ni un nombre plus long ne la font compter."""
    tex = "actif aux pas \\barre{4 à 13} 4 à 12 à $\\pi^\\ast = 2\\,\\%$, $2{,}5 \\cdot 10^{-5}$"
    hors = lecture._partager_tex(tex)[1]
    assert _lue(("4", "12"), ("aux pas {0} à {1} à \\pi^\\ast = 2 %",), hors) == []
    assert _lue(("2,5",), ("{0} \\cdot 10^{{-5}}",), hors) == []
    assert _lue(("4", "13"), ("aux pas {0} à {1}",), hors) == ["aux pas 4 à 13"]
    assert _lue(("4", "1"), ("aux pas {0} à {1}",), hors) == ["aux pas 4 à 1"]
    assert _lue(("5",), ("{0} \\cdot 10^{{-5}}",), hors) == ["5 \\cdot 10^{-5}"]
    assert _lue(("2,5",), (), hors) == [] and _lue(("4,13",), (), hors) == ["4,13"]


def test_marques_de_republication_du_registre():
    """Chaque texte marqué périmé est un cas du registre."""
    assert A_REPUBLIER <= {cas.id for cas in _cas()}


def test_ecart_a_l_arrondi_publie():
    """Côté mesure : une valeur à l'arrondi publié est admise, une unité d'écart ou une ligne absente
    est un défaut."""
    comparer = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py").comparer
    lien = registre.Lien("f", "g", {}, rf"x {registre.NOMBRE} au pas (\d+)", ("-2,65", "4"),
                         (("sec:s", ()),), (1e5, 1.0))
    assert registre.ecarts(lien, ["titre", "x -2.6549e-05 au pas 4"], comparer) == []
    assert len(registre.ecarts(lien, ["x -2.67e-05 au pas 5"], comparer)) == 2
    assert len(registre.ecarts(lien, ["y"], comparer)) == 1
    assert len(registre.ecarts(lien, ["x nan au pas 4"], comparer)) == 1


def test_defauts_de_collecte():
    """Un lien est refusé sans cas unique, vers un test qui ne publie pas ou en échec attendu ; un
    fichier non collecté n'est pas jugé."""
    lien = registre.Lien("f", "g", {"pi": 0.02}, "x", ("1",), (("sec:s", ()),))
    bon = registre.Cas("f", "g", {"pi": 0.02, "n": 1}, True, False)
    assert registre.defauts_de_collecte([lien], [bon, bon._replace(parametres={"pi": 0.0})]) == []
    assert registre.defauts_de_collecte([lien], [bon._replace(fichier="h")]) == []
    for cas, motif in (([bon, bon], "2 cas"), ([bon._replace(fonction="h")], "0 cas"),
                       ([bon._replace(publie=False)], "publier"),
                       ([bon._replace(echec_attendu=True)], "échec attendu")):
        defaut, = registre.defauts_de_collecte([lien], cas)
        assert motif in defaut

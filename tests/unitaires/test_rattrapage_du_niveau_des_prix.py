"""Tests de l'outil `outils/rattrapage_du_niveau_des_prix.py` (#236, rang 2 de la ligne 15 bis).

Liaison au texte (P242, étendue à cet outil par décision du mainteneur du 01/12/2026) : chaque valeur
de `VALEURS_PUBLIEES` figure hors de `\\barre{…}` dans le paragraphe « Énoncé destiné au joueur, taux
neutre retenu par la règle » de `sec:banque_centrale-restitution`, avec son unité (« N\\,\\% » ou
« pas N ») ; et l'outil la reproduit à la précision publiée (pourcentage publié en entier : 0,5 point ;
indice de pas : égalité exacte), contrôles de validité tenus, code 0 sous `--strict`. Codes 1
(discordance) et 2 (non concluant) vérifiés sur une mesure altérée. Une mesure (trois trajectoires de
720 pas, environ 1,5 s) pour tout le module.
"""

import dataclasses
import importlib.util
import re
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SPECIFICATION = RACINE / "docs" / "specification" / "nations_et_marches.tex"
ENTETE = "\\textbf{Énoncé destiné au joueur, taux neutre retenu par la règle}"


def _charger(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def outil():
    return _charger("rattrapage_du_niveau_des_prix",
                    RACINE / "outils" / "rattrapage_du_niveau_des_prix.py")


@pytest.fixture(scope="module")
def mesure(outil):
    return outil.mesurer()


@pytest.fixture(scope="module")
def maquette():
    return _charger("maquette_conjointe", RACINE / "outils" / "maquette_conjointe.py")


@pytest.fixture(scope="module")
def paragraphe(maquette):
    """Paragraphe de l'énoncé, valeurs barrées remplacées par des blancs (`sans_barres` et
    `bornes_section` d'`outils/maquette_conjointe.py`)."""
    lignes = SPECIFICATION.read_text(encoding="utf-8").splitlines()
    debut, fin = maquette.bornes_section(lignes, "sec:banque_centrale-restitution")
    trouve = [i for i in range(debut, fin) if lignes[i].startswith(ENTETE)]
    assert len(trouve) == 1, trouve
    return maquette.sans_barres(lignes[trouve[0]])


def _motif(grandeur, publie):
    """Valeur avec son unité : « pas N » pour un indice de pas, « N\\,\\% » pour un pourcentage ;
    aucun chiffre ni décimale collés."""
    if grandeur.endswith(", pas"):
        return re.compile(r"pas\s+" + re.escape(publie) + r"(?!\d|,\d|\{,\})")
    return re.compile(r"(?<![\d,}])" + re.escape(publie) + r"\\,\\%")


def test_valeurs_publiees_ecrites_hors_barre_dans_le_paragraphe(outil, paragraphe):
    """Chaque valeur figure une seule fois hors barre, et les sept occurrences se suivent dans
    l'ordre de `VALEURS_PUBLIEES` : la liaison vaut pour la grandeur, pas seulement pour le
    paragraphe (une valeur republiée égale à une autre serait refusée)."""
    occurrences = [(grandeur, publie, [m.start() for m in _motif(grandeur, publie).finditer(paragraphe)])
                   for _, grandeur, publie, _, _ in outil.VALEURS_PUBLIEES]
    assert [(g, p, pos) for g, p, pos in occurrences if len(pos) != 1] == []
    positions = [pos[0] for _, _, pos in occurrences]
    assert positions == sorted(positions) and len(set(positions)) == len(positions)


def test_une_valeur_barree_n_est_pas_lue(maquette):
    """Le motif ne lit pas une valeur barrée (`sans_barres` la blanchit avant la recherche), ni un
    nombre dont il ne serait qu'une partie."""
    texte = maquette.sans_barres("réduit de \\barre{77\\,\\%} 76\\,\\% ; au pas \\barre{342}")
    assert _motif("x, %", "76").search(texte) and not _motif("x, %", "77").search(texte)
    assert not _motif("x, pas", "342").search(texte)
    assert not _motif("x, %", "6").search("76\\,\\%") and not _motif("x, pas", "34").search("pas 342")
    assert not _motif("x, pas", "342").search("pas 342,5") and _motif("x, pas", "342").search("pas 342, puis")


def test_valeurs_reproduites_a_la_precision_publiee(outil, mesure, capsys):
    assert all(tenu for _, tenu in outil.controles(mesure)), outil.controles(mesure)
    lignes = outil.table(mesure)
    assert len(lignes) == 7
    assert [li["grandeur"] for li in lignes if li["verdict"] != "égal"] == []
    assert outil.executer(mesure, strict=True) == 0
    assert "Verdict : reproduit" in capsys.readouterr().out


def test_codes_de_discordance_et_de_non_concluant(outil, mesure, capsys):
    """Code 1 si une valeur s'écarte (pas du pic décalé d'un pas), 2 si un contrôle de validité
    échoue (arrêt capté) ; sans `--strict`, 0."""
    decale = dataclasses.replace(mesure, pic=mesure.pic + 1)
    assert outil.executer(decale, strict=True) == 1
    assert outil.executer(decale, strict=False) == 0
    arret = dataclasses.replace(mesure, arrets={**mesure.arrets, "R": RuntimeError("essai")})
    assert outil.executer(arret, strict=True) == 2
    assert outil.executer(arret, strict=False) == 0
    sortie = capsys.readouterr().out
    assert "discordance (1 valeur(s) sur 7)" in sortie and "non concluant" in sortie

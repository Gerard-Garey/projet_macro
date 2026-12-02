"""Tests de l'outil `outils/ratio_de_sacrifice.py` (#163, rang 4 de la ligne 15 bis), sans trajectoire.

- Liaison au texte (P242, étendue) : chaque valeur de `VALEURS_PUBLIEES` (λ_e retenu, SR_U, SR_Y et
  SR_Y^Ball à π̄₀ = 2 %) figure hors de `\\barre{…}` dans sa section de la spécification : λ_e dans la
  cellule de valeur de sa ligne de `tab:calibration`, les trois ratios dans la section de l'anticipation
  (`sec:banque_centrale-anticipation`) ; la reproduction est vérifiée par
  `tests/invariants/test_ratio_de_sacrifice.py`, sur la mesure de T1 à T3.
- λ_e de la table est le λ retenu par la règle du § 1.4 sur la courbe publiée par la dernière exécution de
  `--grille` (`COURBE_PUBLIEE`), sans réexécuter la grille ; la courbe couvre G_λ exactement, et le λ
  retenu est le premier point qui tient la borne (aucune non-monotonie).
- Règle du creux de SR_Y^Ball par appel direct (`creux`) : refus « non concluant » sur une inflation
  tendancielle artificielle sans creux ; creux local et règle de repli reconnus.
- Règle de choix (`regle`) sur des courbes artificielles : non-monotonie signalée, aucun point.
"""

import importlib.util
import re
import sys
from pathlib import Path

import numpy as np
import pytest

from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE

RACINE = Path(__file__).resolve().parents[2]
SPECIFICATION = RACINE / "docs" / "specification" / "nations_et_marches.tex"
LIGNE_LAMBDA_E = re.compile(r"^\$\\lambda_e\$ & [^&]* & (?P<valeur>[^&]*?) & ")


def _charger(nom, chemin):
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def outil():
    return _charger("ratio_de_sacrifice", RACINE / "outils" / "ratio_de_sacrifice.py")


@pytest.fixture(scope="module")
def maquette():
    return _charger("maquette_conjointe", RACINE / "outils" / "maquette_conjointe.py")


@pytest.fixture(scope="module")
def lignes():
    return SPECIFICATION.read_text(encoding="utf-8").splitlines()


def _section(maquette, lignes, label):
    """Lignes de la section ou du tableau `label`, valeurs barrées blanchies (`sans_barres`)."""
    debut, fin = maquette.bornes_section(lignes, label)
    return [maquette.sans_barres(li) for li in lignes[debut:fin]]


def _motif(publie):
    """Valeur à deux décimales, aucun chiffre ni décimale collés (« 10,87 » ne lit ni « 110,87 » ni
    « 10,875 »)."""
    return re.compile(r"(?<![\d,}])" + re.escape(publie) + r"(?![\d]|\{,\}|,\d)")


def test_valeurs_publiees_ecrites_hors_barre_dans_leur_section(outil, maquette, lignes):
    assert [section for section, *_ in outil.VALEURS_PUBLIEES] == [
        outil.SECTION_CALIBRATION] + [outil.SECTION_ANTICIPATION] * 3
    manquantes = []
    for section, grandeur, publie, _, categorie in outil.VALEURS_PUBLIEES:
        texte = _section(maquette, lignes, section)
        if categorie == "P":
            cellules = [m.group("valeur").strip() for li in texte if (m := LIGNE_LAMBDA_E.match(li))]
            if cellules != [publie]:
                manquantes.append((section, grandeur, publie, cellules))
        elif not any(_motif(publie).search(li) for li in texte):
            manquantes.append((section, grandeur, publie))
    assert manquantes == []


def test_une_valeur_barree_n_est_pas_lue(maquette):
    texte = maquette.sans_barres("SR_U \\barre{15,18} 10,61 ; \\barre{0,2} 0,30")
    assert _motif("10,61").search(texte) and not _motif("15,18").search(texte)
    assert not _motif("0,61").search(texte) and not _motif("10,6").search(texte)
    assert not _motif("10,61").search("10,615") and not _motif("10,61").search("110,61")


def test_lambda_e_de_la_table_retenu_par_la_courbe_publiee(outil):
    """λ_e de la table (et du script, égalité H3.3) = λ retenu par la règle sur `COURBE_PUBLIEE`, premier
    point qui tient la borne ; courbe sur G_λ exactement ; valeur publiée égale."""
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    assert [x for x, _ in outil.COURBE_PUBLIEE] == list(outil.GRILLE)
    retenu, premier = outil.regle(outil.COURBE_PUBLIEE)
    assert retenu == premier == lam
    script = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py")
    assert script.Parametres().lambda_e == lam
    (_, _, publie, _, _), = [v for v in outil.VALEURS_PUBLIEES if v[4] == "P"]
    assert float(publie.replace(",", ".")) == lam


def test_grille_de_quarante_et_un_points_exacts(outil):
    assert len(outil.GRILLE) == 41 and outil.GRILLE[0] == 0.2 and outil.GRILLE[-1] == 0.6
    assert all(x == float(f"{x:.2f}") for x in outil.GRILLE)
    assert all(0.0 < x <= 12 for x in outil.GRILLE)


def _ti(valeurs):
    """Inflation tendancielle artificielle, indexée par t + 1 (t = −1, …)."""
    return np.array(valeurs, dtype=float)


def test_creux_absent_non_concluant(outil):
    """Inflation tendancielle qui baisse d'un quart de point, sans creux local sous le seuil de 0,5 Δ ni
    approche de TI_−1 − Δ : aucun creux (règle « aucun »), donc SR_Y^Ball non concluant."""
    ti = _ti([2.0 - 0.25 * (1 - 0.99 ** t) for t in range(400)])
    assert outil.creux(ti) == (None, "aucun")


def test_creux_local_puis_repli(outil):
    """Creux local en V au tour 100 (sous le seuil) ; une descente monotone vers TI_−1 − Δ, sans creux
    local, est lue par la règle de repli au premier tour à 0,1 point de TI_−1 − Δ."""
    v = _ti([2.0] + [2.0 - abs(1.2 - abs(t - 100) * 0.012) if t < 200 else 2.0 for t in range(400)])
    t_c, regle = outil.creux(v)
    assert (t_c, regle) == (100, "creux local")
    descente = _ti([2.0] + [1.0 + np.exp(-t / 50.0) for t in range(400)])
    t_c, regle = outil.creux(descente)
    assert regle.startswith("repli") and t_c == int(np.ceil(-50.0 * np.log(0.1)))


def test_regle_non_monotone_et_sans_point(outil):
    borne = outil.BORNE_BALL
    monotone = [(0.2, borne + 2), (0.21, borne), (0.22, borne - 1)]
    assert outil.regle(monotone) == (0.21, 0.21)
    non_monotone = [(0.2, borne + 2), (0.21, borne - 0.1), (0.22, borne + 0.1), (0.23, borne - 1)]
    assert outil.regle(non_monotone) == (0.23, 0.21)
    assert outil.regle([(0.2, borne + 1), (0.21, float("nan"))]) == (None, None)

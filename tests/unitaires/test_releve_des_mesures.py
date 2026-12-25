"""Tests de `outils/releve_des_mesures.py` (#301) : lecture d'un journal, tolérance, codes de sortie."""

import importlib.util
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def releve():
    nom = "releve_des_mesures"
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / f"{nom}.py")
    sys.modules[nom] = module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def journal(*lignes, fin="3 passed in 1.23s"):
    return "\n".join(["...  [100%]", "===== Mesures publiées (#98) =====", *lignes, fin, ""])


MESURES = ("#87, titre", "  min 0.025151 (pas 12) ; résidu 3.1e-14 ; 93 lectures, 12.8 s ; commit "
           + "a" * 40 + " (arbre modifié)", "Titre B",
           "  x = -2.65e-05")


@pytest.mark.parametrize("a, b, egaux", [
    ("0.025151", "0.025152", True), ("0.025151", "0.025153", False), ("12", "13", False),
    ("3.1e-14", "-9.0e-16", True), ("1.0e-9", "1.2e-09", False), ("-2.65e-05", "2.65e-05", False),
    ("0.0", "4.4e-16", True), ("1.0000", "1.0", True),
    # Écritures `:g`, sans leurs zéros finals : l'unité est celle de l'écriture la plus fine.
    ("0", "0.0239593", False), ("0.5", "1", False), ("0.5", "0.499999", True), ("1", "0.999999", True),
    ("1e-05", "9.99999e-06", True), ("1e+06", "999999", True), ("0.5", "0.50002", False)])
def test_tolerance(releve, a, b, egaux):
    assert releve.nombres_egaux(a, b) is egaux
    assert releve.lignes_egales(f"  x = {a} (pas 1)", f"  x = {b} (pas 1)") is egaux


def test_compare_apres_ecriture(releve, tmp_path, capsys):
    """Relevé écrit puis relu : aucun écart, durée, commit et résidu changés compris ; une valeur, un pas, une
    ligne ou un titre changés sont listés."""
    cible, entree = tmp_path / "releve.txt", tmp_path / "journal.txt"
    entree.write_text(journal(*MESURES), encoding="utf-8")
    assert releve.main([str(entree), "--ecrire"], cible) == 0
    entree.write_text(journal(*MESURES).replace("12.8 s", "9 s").replace("3.1e-14", "2.0e-15")
                      .replace("a" * 40 + " (arbre modifié)", "b" * 40),
                      encoding="utf-8")
    assert releve.main([str(entree)], cible) == 0
    capsys.readouterr()
    for avant, apres in (("0.025151", "0.025160"), ("pas 12", "pas 13"), ("Titre B", "Titre C"),
                         ("\n  x = -2.65e-05", "")):
        entree.write_text(journal(*MESURES).replace(avant, apres), encoding="utf-8")
        assert releve.main([str(entree)], cible) == 1
        assert "- " in capsys.readouterr().out
    entree.write_text(journal(*MESURES[:2]), encoding="utf-8")
    assert releve.main([str(entree), "--ecrire"], cible) == 0
    assert "retiré du relevé : Titre B" in capsys.readouterr().out


@pytest.mark.parametrize("texte", ["", "3 passed in 1s", journal(), journal("  x = 1"),
                                   journal("A", "A"), journal(*MESURES, fin=""),
                                   journal(*MESURES, fin="1 failed, 3 passed in 1s"),
                                   journal(*MESURES, fin="=== 3 passed, 1 error in 1s ==="),
                                   journal(*MESURES, fin="= short test summary info =\nERROR x\n"
                                                         "3 passed, 2 errors in 1s")])
def test_journal_illisible(releve, tmp_path, texte):
    """Journal vide, sans section, sans mesure, sans titre, à titre répété, tronqué ou d'une
    exécution en échec : code 2."""
    entree = tmp_path / "journal.txt"
    entree.write_text(texte, encoding="utf-8")
    assert releve.main([str(entree), "--ecrire"], tmp_path / "releve.txt") == 2
    assert releve.main([str(entree)], tmp_path / "absent.txt") == 2
    assert not (tmp_path / "releve.txt").exists()


def test_releve_versionne_lisible_et_sans_ecart_a_lui_meme(releve):
    mesures = releve.lire(releve.RELEVE.read_text(encoding="utf-8"))
    assert releve.ecarts(mesures, mesures) == [] and list(mesures) == sorted(mesures)

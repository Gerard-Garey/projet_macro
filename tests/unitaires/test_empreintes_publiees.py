"""Tests d'`outils/empreintes_publiees.py` et du workflow des outils longs (#309) : lecture des
valeurs publiées et jugement ; aucun outil long n'est exécuté ici."""

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
WORKFLOW = RACINE / ".github" / "workflows" / "outils-longs.yml"
A, B = "a" * 64, "b" * 64
COMMANDE = r"\texttt{uv run python outils/mesures\_longues.py --strict}"


@pytest.fixture(scope="module")
def ep():
    """Module `outils/empreintes_publiees.py`, chargé par son chemin."""
    spec = importlib.util.spec_from_file_location("empreintes_publiees",
                                                  RACINE / "outils" / "empreintes_publiees.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_valeurs_publiees_lues_dans_la_specification(ep):
    """Chaque empreinte déclarée se lit, une fois et une seule, dans la spécification en vigueur."""
    spec = ep.SPEC.read_text(encoding="utf-8")
    lues = {nom: ep.empreinte_publiee(nom, spec) for nom in ep.OUTILS}
    for nom, outil in ep.OUTILS.items():
        assert (RACINE / "outils" / f"{nom}.py").is_file()
        if outil.empreinte is None:
            assert lues[nom] is None
        else:
            assert re.fullmatch(r"[0-9a-f]{64}", lues[nom]), nom
    declarees = [x for x in lues.values() if x]
    assert len(set(declarees)) == len(declarees) == 4


@pytest.mark.parametrize("texte, attendue", [
    (rf"{COMMANDE} ; empreinte normalisée \nolinkurl{{{A}}}", A),
    (rf"{COMMANDE} ; empreinte normalisée \nolinkurl{{{A[:32]}}}\allowbreak\nolinkurl{{{B[:32]}}}",
     A[:32] + B[:32]),
    # Ancienne valeur barrée, et valeur d'un autre paragraphe : non lues.
    (rf"{COMMANDE} ; empreinte normalisée \barre{{\nolinkurl{{{B}}}}} ; empreinte normalisée des "
     rf"mêmes lignes, \nolinkurl{{{A}}}" + "\n" + rf"empreinte normalisée \nolinkurl{{{B}}}", A),
])
def test_empreinte_publiee(ep, texte, attendue):
    assert ep.empreinte_publiee("mesures_longues", texte) == attendue


@pytest.mark.parametrize("texte", [
    "", COMMANDE, rf"empreinte normalisée \nolinkurl{{{A}}}",
    rf"{COMMANDE} empreinte normalisée \nolinkurl{{{A}}} empreinte normalisée \nolinkurl{{{B}}}",
])
def test_empreinte_publiee_absente_ou_ambigue_refusee(ep, texte):
    with pytest.raises(ep.NonConcluant):
        ep.empreinte_publiee("mesures_longues", texte)


def test_jugement(ep):
    def sortie(x):
        return f"ligne\nSHA-256 brute (lignes précédentes) : {B}\nSHA-256 normalisée (r : s) : {x}\n"
    assert ep.juger("mesures_longues", A, sortie(A), 0) == ([], [])
    ecarts, alertes = ep.juger("mesures_longues", A, sortie(B), 1)
    assert len(ecarts) == 2 and not alertes
    # Ligne 4 de I1 non tenue (#272) : le code publié est 1, un code 0 est un écart.
    assert ep.juger("mesures_de_linearisation", A, sortie(A), 1) == ([], [])
    assert ep.juger("mesures_de_linearisation", A, sortie(A), 0)[0]
    # Empreinte brute seule : une différence est une alerte, le code reste jugé.
    brute = f"SHA-256 de la sortie (lignes précédentes) : {B}\n"
    ecarts, alertes = ep.juger("forme_arithmetique_131", A, brute, 0)
    assert not ecarts and "non jugée" in alertes[0]
    assert ep.juger("forme_arithmetique_131", A, brute, 2)[0]
    # Aucune empreinte publiée : le code seul est jugé.
    for nom in ("mesures_publiees_241_252", "sondes_publiees"):
        assert ep.juger(nom, None, "", 0) == ([], [])
        assert ep.juger(nom, None, "", 1)[0] and ep.juger(nom, None, "", 2)[0]
    with pytest.raises(ep.NonConcluant):
        ep.juger("mesures_longues", A, "sortie coupée\n", 0)


def test_code_publie_des_trajectoires_apres_choc(ep):
    """P716 : le verdict de #88 est « tenu », le code publié 0. Mutation : code 2 d'avant P716 gardé."""
    ligne = f"SHA-256 normalisée (mêmes lignes) : {A}\n"
    assert ep.juger("trajectoires_apres_choc", A, ligne, 0) == ([], [])
    assert ep.juger("trajectoires_apres_choc", A, ligne, 2)[0] == ["code de sortie 2, publié 0"]


@pytest.mark.parametrize("fin, code, attendu, texte", [
    ("publiee", 0, 0, "conforme"), (B, 0, 1, "::error"), (None, 1, 2, "non concluant")])
def test_codes_de_sortie(ep, monkeypatch, capsys, fin, code, attendu, texte):
    publiee = ep.empreinte_publiee("mesures_longues", ep.SPEC.read_text(encoding="utf-8"))
    ligne = "" if fin is None else f"SHA-256 normalisée (r) : {publiee if fin == 'publiee' else fin}\n"
    monkeypatch.setattr(ep.subprocess, "run",
                        lambda commande, **_: subprocess.CompletedProcess(commande, code, stdout=ligne))
    assert ep.main(["mesures_longues"]) == attendu
    assert texte in capsys.readouterr().out


def test_workflow_a_la_demande_seulement_et_complet(ep):
    texte = WORKFLOW.read_text(encoding="utf-8")
    assert re.search(r"^on:\n  workflow_dispatch:\n\n", texte, re.M)
    matrice = texte[texte.index("        outil:\n"):texte.index("    steps:")]
    assert re.findall(r"^ +- (\w+)$", matrice, re.M) == list(ep.OUTILS)

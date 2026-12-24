"""Fixtures partagées des tests unitaires."""

import importlib.util
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def concordance():
    """Module `outils/concordance_spec_moteur.py`, chargé par son chemin.

    `outils/` n'est pas un paquet : le script se charge comme un fichier.
    """
    chemin = RACINE / "outils" / "concordance_spec_moteur.py"
    spec = importlib.util.spec_from_file_location("concordance_spec_moteur", chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def matrices():
    """Module `outils/verifier_matrices.py`, chargé par son chemin."""
    chemin = RACINE / "outils" / "verifier_matrices.py"
    spec = importlib.util.spec_from_file_location("verifier_matrices", chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def remesure():
    """Module `outils/remesurer_v2_production.py`, chargé par son chemin."""
    chemin = RACINE / "outils" / "remesurer_v2_production.py"
    spec = importlib.util.spec_from_file_location("remesurer_v2_production", chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def stationnaire():
    """Module `outils/etat_stationnaire.py`, chargé par son chemin."""
    chemin = RACINE / "outils" / "etat_stationnaire.py"
    spec = importlib.util.spec_from_file_location("etat_stationnaire", chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def releve_cout():
    """Module `outils/releve_cout_ci.py`, chargé par son chemin."""
    chemin = RACINE / "outils" / "releve_cout_ci.py"
    spec = importlib.util.spec_from_file_location("releve_cout_ci", chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def linearisation():
    """Module `outils/linearisation.py`, chargé par son chemin (#112, point 4)."""
    nom = "linearisation"
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / "linearisation.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def fermeture():
    """Module `outils/mots_cles_de_fermeture.py`, chargé par son chemin."""
    chemin = RACINE / "outils" / "mots_cles_de_fermeture.py"
    spec = importlib.util.spec_from_file_location("mots_cles_de_fermeture", chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module

"""Chargement d'un module d'`outils/` par son chemin (`outils/` n'est pas un paquet), commun à tous les tests.

`journal_des_mesures`, qui partage la spécification entre corps et journal (#319), est chargé ici, avant la collecte :
un test l'emploie par `import journal_des_mesures as jm`.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

OUTILS = Path(__file__).resolve().parents[1] / "outils"


def _charger_outil(nom):
    """Module `outils/<nom>.py` ; un module déjà chargé sous ce nom est réutilisé."""
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(nom, OUTILS / f"{nom}.py")
        sys.modules[nom] = module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return sys.modules[nom]


_charger_outil("journal_des_mesures")


@pytest.fixture(scope="session")
def charger_outil():
    return _charger_outil

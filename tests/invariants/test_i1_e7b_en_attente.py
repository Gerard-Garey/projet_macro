"""E-7b (fiche 7) : pas du retour de la consommation au-dessus du contrôle, en attente de republication (#338).

Hors de `test_i1_fiches_7_et_8.py` : ce module est chargé par des outils (`outils/mesures_longues.py`), où `republication`, que seul
`tests/conftest.py` charge, n'existe pas (`tests/unitaires/test_outils_sans_pytest.py`).
"""

import importlib.util
import sys
from pathlib import Path

import republication as rep


def _fiches_7_et_8():
    nom = "i1_fiches_7_et_8_pour_e7b"
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(nom, Path(__file__).with_name("test_i1_fiches_7_et_8.py"))
        sys.modules[nom] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[nom])
    return sys.modules[nom]


@rep.marque("#338", "E-7b, premier pas où C^plan repasse au-dessus du contrôle, pas 13, tour 14")
def test_e7b_pas_du_retour_de_la_consommation(socle):
    """Choc (A) de P275 sous φ = 1 : premier pas où ΔC^plan/C^plan,c > 1e−9 ; signe négatif des pas précédents, jugé par
    `test_e7b_decomposition_du_revenu_au_pas_1`."""
    fiches = _fiches_7_et_8()
    c, s, arret = fiches._choc_de_taux_e7(socle, 1.0)
    assert arret is None
    retour = next(k for k, x in enumerate(fiches._ecarts_e7a(c, s, len(c.pas))) if x > fiches.SEUIL_MODIFIE)
    rep.comparer(retour, publie=fiches.PAS_DU_RETRAIT + 1, mesure=fiches.PAS_DU_RETRAIT + 2)

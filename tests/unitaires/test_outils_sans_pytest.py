"""Les modules de `tests/invariants/` que des outils chargent se chargent hors de pytest (#338).

`republication` et `journal_des_mesures` n'existent, comme modules, qu'après `tests/conftest.py`. Un module de test qui les importe et
qu'un outil charge ferait échouer la commande publiée de cet outil, sans qu'aucune batterie le voie : chaque chargement a donc lieu ici
dans un processus Python neuf, sans pytest lancé ni conftest. Faute volontaire : `import republication` en tête de
`test_i1_fiches_7_et_8.py`. Non vus : un import écrit dans le corps d'une fonction ; un outil ajouté, hors de `CHARGEMENTS`, qui
charge un module de test que les autres ne chargent pas.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
# Outil → appel qui charge ses modules de test. `mesures_longues` : aussi pour les outils qui passent par lui (`critere_15`,
# `rigueur_et_taux_negatif`, `ecart_de_taux_maintenu`, `fermeture_trajectoires`, `trajectoires_apres_choc`, `releve_titres`…).
CHARGEMENTS = {"mesures_longues": "modules()", "mesures_publiees_241_252": "modules()", "lecture_inflation": "banc_247()",
               "sondes_publiees": "modules()", "forme_arithmetique_131": "modules()", "rattrapage_du_niveau_des_prix": "modules()",
               "empreintes_des_bancs": "Racine(Path.cwd())", "rappel_de_dette": "ft.modules()"}
PROGRAMME = """
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location({nom!r}, Path("outils") / ({nom!r} + ".py"))
sys.modules[{nom!r}] = module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.{appel}
assert "conftest" not in sys.modules and "republication" not in sys.modules
print("chargé")
"""


@pytest.mark.parametrize("nom", CHARGEMENTS)
def test_modules_de_test_charges_hors_de_pytest(nom):
    environnement = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    rendu = subprocess.run([sys.executable, "-c", PROGRAMME.format(nom=nom, appel=CHARGEMENTS[nom])], cwd=RACINE, env=environnement,
                           capture_output=True, text=True, encoding="utf-8", check=False)
    assert (rendu.returncode, rendu.stdout.strip()) == (0, "chargé"), rendu.stderr[-2000:]

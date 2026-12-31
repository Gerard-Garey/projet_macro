"""Couche `nations.assemblage` : liste des blocs, entrées du tour, boucle des pas (#323).

Contrat : ADR 0022, section A et critères C3 et C7 (point 25), écrits avant le
code. Le graphe d'imports de la couche (C4) est jugé avec celui des autres
couches, dans `test_observation.py` ; l'identité des trajectoires avec celles du
banc de tests, par les empreintes des bancs (C1).
"""

import inspect
import shutil
from pathlib import Path

import pytest

from nations.assemblage import socle
from nations.etat.sauvegarde import sauvegarder
from nations.moteur import ordonnanceur as ordo
from nations.moteur.ordonnanceur import EntreesDuTour, RefusDuMoteur
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES, RADICAUX_DES_BLOCS
from nations.observation.observateur import FinDePas, ObservateurNul
from nations.scenarios import initial

BLOCS = Path(__file__).resolve().parents[2] / "src" / "nations" / "blocs"
NB_PAS = 6


class Releve:
    """Variables du pas de chaque fin de pas."""

    def __init__(self):
        self.pas = []

    def relever(self, evenement):
        if type(evenement) is FinDePas:
            self.pas.append((evenement.t, dict(evenement.variables_du_pas)))


@pytest.fixture(scope="module")
def resolu():
    return initial.etat_initial(PARAMETRES_DE_REFERENCE, initial.NORMALISATION_DE_REFERENCE,
                                identifiant="A", graine=20261230)


# --------------------------------------------------------------------------
# C3 : liste des blocs
# --------------------------------------------------------------------------


def ecarts_de_la_liste(blocs, dossier):
    """Écarts entre `blocs` et les modules de `dossier` : un bloc par module, de classe définie
    dans ce module, dans l'ordre des radicaux."""
    modules = {p.stem for p in dossier.glob("*.py")} - {"__init__"}
    radicaux = [b.declaration.radical for b in blocs]
    ecarts = [f"module sans bloc : {m}" for m in sorted(modules - set(radicaux))]
    ecarts += [f"bloc sans module : {r}" for r in sorted(set(radicaux) - modules)]
    ecarts += [f"{b.declaration.radical} : classe définie dans {type(b).__module__}" for b in blocs
               if type(b).__module__ != f"nations.blocs.{b.declaration.radical}"]
    if radicaux != list(RADICAUX_DES_BLOCS):
        ecarts.append(f"ordre : {radicaux}")
    return ecarts


def test_un_bloc_par_module_dans_l_ordre_des_radicaux():
    assert ecarts_de_la_liste(socle.blocs_du_socle_complet(), BLOCS) == []


def test_la_liste_des_blocs_sait_echouer(tmp_path):
    """Un module de plus, un module de moins, deux blocs permutés, un bloc omis, un bloc en double,
    une classe dérivée hors de son module : chacun est relevé."""
    blocs = socle.blocs_du_socle_complet()
    dossier = tmp_path / "blocs"
    shutil.copytree(BLOCS, dossier, ignore=shutil.ignore_patterns("__pycache__"))
    assert ecarts_de_la_liste(blocs, dossier) == []
    (dossier / "change.py").touch()
    assert ecarts_de_la_liste(blocs, dossier) == ["module sans bloc : change"]
    (dossier / "change.py").unlink()
    (dossier / "prix.py").unlink()
    assert ecarts_de_la_liste(blocs, dossier) == ["bloc sans module : prix"]
    assert ecarts_de_la_liste((blocs[1], blocs[0], *blocs[2:]), BLOCS)
    assert ecarts_de_la_liste(blocs[:-1], BLOCS)
    assert ecarts_de_la_liste((*blocs, blocs[-1]), BLOCS)
    derive = type("ProductionDerivee", (type(blocs[0]),), {"__slots__": ()})()
    assert ecarts_de_la_liste((derive, *blocs[1:]), BLOCS) == [
        f"production : classe définie dans {__name__}"]


# --------------------------------------------------------------------------
# C7 : entrées du tour ; aucun argument de variante (point 6)
# --------------------------------------------------------------------------


def test_aucun_levier_declare():
    """C7 : deux entrées de scénario, aucun levier."""
    assert socle.ENTREES_DU_SOCLE.leviers == ()
    assert socle.ENTREES_DU_SOCLE.scenario == ("varsigma_L", "varsigma_B")


def test_entrees_du_tour():
    assert socle.entrees_du_tour() == socle.ENTREES_SANS_SCENARIO == EntreesDuTour(
        (("varsigma_L", 0.0), ("varsigma_B", 0.0)), ())
    # Un entier est converti : le moteur n'admet que des `float`.
    entrees = socle.entrees_du_tour(varsigma_L=1, varsigma_B=0.25)
    assert entrees == EntreesDuTour((("varsigma_L", 1.0), ("varsigma_B", 0.25)), ())
    assert all(type(valeur) is float for _, valeur in entrees.scenario)


def test_aucun_argument_de_variante():
    """Points 3 et 6 : ni substitution de bloc, ni option d'assemblage."""
    assert list(inspect.signature(socle.blocs_du_socle_complet).parameters) == []
    assert list(inspect.signature(socle.assembler).parameters) == ["parametres"]
    assert list(inspect.signature(socle.derouler).parameters) == [
        "etat", "nb_pas", "ordonnanceur", "observateur", "programme"]


# --------------------------------------------------------------------------
# Assemblage et boucle des pas
# --------------------------------------------------------------------------


def test_derouler_egale_la_boucle_d_executer_pas(resolu):
    """`assembler` et `derouler` rendent, à l'octet, la boucle écrite à la main sur le moteur."""
    o = socle.assembler(resolu.parametres)
    assert o.parametres is resolu.parametres and o.entrees == socle.ENTREES_DU_SOCLE
    attendu = resolu.etat
    temoin = ordo.assembler(PHASES, socle.blocs_du_socle_complet(), resolu.parametres,
                            socle.ENTREES_DU_SOCLE)
    for _ in range(NB_PAS):
        attendu = ordo.executer_pas(attendu, socle.ENTREES_SANS_SCENARIO, temoin, ObservateurNul())
    releve = Releve()
    fin = socle.derouler(resolu.etat, NB_PAS, o, releve)
    assert fin.t == NB_PAS and [t for t, _ in releve.pas] == list(range(NB_PAS))
    assert sauvegarder([fin]) == sauvegarder([attendu])
    assert socle.derouler(resolu.etat, 0, o, ObservateurNul()) is resolu.etat


def test_programme_lu_au_pas_d_ouverture(resolu):
    """`programme` reçoit le pas d'ouverture t, reprise comprise, et ses entrées valent pour ce seul
    pas ; la trajectoire s'écarte du témoin sans choc."""
    def programme(t):
        return socle.entrees_du_tour(varsigma_L=0.5 if t == 1 else 0.0,
                                     varsigma_B=0.25 if t == 4 else 0.0)

    o, releve = socle.assembler(resolu.parametres), Releve()
    milieu = socle.derouler(resolu.etat, 3, o, releve, programme)
    fin = socle.derouler(milieu, NB_PAS - 3, o, releve, programme)
    lues = [(t, v["varsigma_L"], v["varsigma_B"]) for t, v in releve.pas]
    assert lues == [(0, 0.0, 0.0), (1, 0.5, 0.0), (2, 0.0, 0.0), (3, 0.0, 0.0), (4, 0.0, 0.25),
                    (5, 0.0, 0.0)]
    temoin = socle.derouler(resolu.etat, NB_PAS, o, ObservateurNul())
    assert sauvegarder([fin]) != sauvegarder([temoin])


def test_aucun_arret_rattrape(resolu):
    """Un refus du moteur au pas 2 (entrées mal typées) sort de `derouler`."""
    o = socle.assembler(resolu.parametres)
    with pytest.raises(RefusDuMoteur, match="EntreesDuTour attendu") as refus:
        socle.derouler(resolu.etat, NB_PAS, o, ObservateurNul(),
                       lambda t: 0.5 if t == 2 else socle.ENTREES_SANS_SCENARIO)
    assert refus.value.t == 2

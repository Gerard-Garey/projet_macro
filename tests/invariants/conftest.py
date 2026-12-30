"""Fixtures partagées des tests d'invariants, et publication des mesures du jalon J2 (#98).

Les mesures publiées (accumulation de l'identité cumulée, coût du noyau seul,
couverture du générateur par graine) sont des nombres nouveaux du jalon J2
(feuille de route § 1) : chaque test qui en produit une l'inscrit par la
fixture `publier`, et le résumé de fin de session les écrit, avec leur
définition, sous le titre « Mesures publiées (#98) », y compris en mode `-q`
et en CI.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
_MESURES = pytest.StashKey[list]()
_REUSSI = pytest.StashKey[bool]()


def _charger(nom, chemin):
    """Module chargé par son chemin (`outils/` et `tests/` ne sont pas des paquets)."""
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _fin_de_pas_controlee(t, etat, *args, **kwargs):
    """Fabrique de `FinDePas` des tests d'invariants : reconstruit l'état par le constructeur
    (`EtatPays(**champs)`, contrôle complet) avant de rendre la `FinDePas` réelle."""
    from nations.etat import schema
    from nations.observation.observateur import FinDePas
    schema.EtatPays(**{nom: getattr(etat, nom) for nom in schema.CHAMPS})
    return FinDePas(t, etat, *args, **kwargs)


@pytest.fixture(scope="module", autouse=True)
def etat_de_fin_de_pas_controle_en_entier():
    """Contrôle complet de chaque état de fin de pas, sur toutes les trajectoires des tests
    d'invariants (#144, point 1 ; M1 de l'audit du rang 2 de la branche « forme du code »).

    Le moteur ne recontrôle pas, à la clôture, le domaine des variables d'état des blocs
    (`schema.etat_de_cloture`) : il est contrôlé à l'écriture par `Vue.ecrire_etat`, seul site
    qui remplit `_Pas.etat_suivant`. La `FinDePas` que construit `executer_pas` passe ici par une
    fabrique (`_fin_de_pas_controlee`) qui reconstruit l'état par le constructeur
    (`EtatPays(**champs)`, contrôle complet) avant de rendre la `FinDePas` réelle (le type relevé
    par les observateurs est inchangé).

    **Portée** (réserve r2 de l'audit du rang 2 ; #144, point 1, revue finale du rang 8 ; R1,
    #157) : les seules trajectoires des tests d'invariants (`tests/invariants/`), **fixtures de
    portée module comprises** (`banc`, `trajectoires`…) : la fabrique est posée pour chaque module
    de `tests/invariants/` (`pytest.MonkeyPatch.context()`, portée module, `autouse`), avant toute
    fixture de portée module du module de test (pytest instancie d'abord les fixtures `autouse`
    d'une même portée), et retirée à la fin du module ; une fixture de portée fonction ne couvrait
    pas ces dernières, construites avant elle. La portée session débordait sur les tests
    unitaires lancés dans la même session pytest (`uv run pytest`, `tests/invariants/` collecté
    avant `tests/unitaires/`) ; la portée `package` s'y réduit à la session, faute de
    `__init__.py` (mesuré avec pytest 9.1). Les fixtures de portée session de ce dossier
    chargent des modules sans dérouler le moteur. Contrôle : `test_garde_de_fin_de_pas.py`.
    Exception : les tests du budget (`budget`), qui chronomètrent le moteur, la retirent pour leur
    durée (`_sans_controle_pour_le_budget`) ; un test qui compte les contrôles du moteur seul la
    retire de même (`monkeypatch.setattr(ordo, "FinDePas", FinDePas)`). Ni les tests unitaires
    (même session pytest comprise : `test_fabrique_de_fin_de_pas_du_moteur_hors_des_invariants`)
    ni le moteur hors des tests n'y passent. Sur ces trajectoires, c'est la **garde principale** :
    elle refuse un état de fin de pas hors domaine quelle que soit la voie d'entrée de la valeur.
    Les tests textuels de `tests/unitaires/test_etat.py` (seul site qui remplit `etat_suivant`,
    accès dynamiques et alias sur liste fermée) viennent **en appoint** : ils couvrent tout
    `src/`, mais seulement les voies qu'ils savent reconnaître. Sans coût pour le moteur : tests
    seulement.
    """
    from nations.moteur import ordonnanceur
    with pytest.MonkeyPatch.context() as m:
        m.setattr(ordonnanceur, "FinDePas", _fin_de_pas_controlee)
        yield


@pytest.fixture(autouse=True)
def _sans_controle_pour_le_budget(request, monkeypatch):
    """Tests du budget (`budget`) : fabrique de `FinDePas` du contrôle complet retirée pour la
    durée du test (le chronomètre mesure le moteur seul), puis reposée par `monkeypatch`."""
    if request.node.get_closest_marker("budget") is None:
        return
    from nations.moteur import ordonnanceur
    from nations.observation.observateur import FinDePas
    monkeypatch.setattr(ordonnanceur, "FinDePas", FinDePas)


@pytest.fixture(scope="session")
def generateur():
    """Module `tests/invariants/generateur_j2.py`, le générateur de flux de #98."""
    return _charger("generateur_j2", Path(__file__).with_name("generateur_j2.py"))


@pytest.fixture(scope="session")
def socle():
    """Module `tests/invariants/socle_partiel.py`, le socle partiel d'essai de #112 (P52)."""
    return _charger("socle_partiel", Path(__file__).with_name("socle_partiel.py"))


@pytest.fixture(scope="session")
def bornes():
    """Module `tests/invariants/bornes_sous_chocs.py`, aides génériques des essais de bornes sous
    chocs (#140, puis #87, #210 et #154 ; P365)."""
    return _charger("bornes_sous_chocs", Path(__file__).with_name("bornes_sous_chocs.py"))


@pytest.fixture(scope="session")
def zero():
    """Module `tests/invariants/test_zero.py` (banc, centres, `BANDES`, `juger_bande`, relevé et
    C1 du test zéro), chargé par son chemin sous un nom propre : seule source des demi-largeurs et
    des jugements que reprend le critère F2 (J3) (#235, rang 5 de la ligne 15 ter). Ses tests ne
    sont pas collectés une seconde fois (module chargé hors de la collecte)."""
    return _charger("test_zero_du_critere_f2", Path(__file__).with_name("test_zero.py"))


@pytest.fixture(scope="session")
def linearisation():
    """Module `outils/linearisation.py`, linéarisation de la carte d'un pas (#112, point 4)."""
    return _charger("linearisation", RACINE / "outils" / "linearisation.py")


@pytest.fixture(scope="session")
def maquette():
    """Module `outils/maquette_conjointe.py`, maquette conjointe du socle (C62 : racine en regard
    de celle identifiée sur le moteur, #166)."""
    return _charger("maquette_conjointe", RACINE / "outils" / "maquette_conjointe.py")


@pytest.fixture(scope="session")
def matrices():
    """Module `outils/verifier_matrices.py`, lecteur des tables de la spécification."""
    return _charger("verifier_matrices", RACINE / "outils" / "verifier_matrices.py")


@pytest.fixture(scope="session")
def references():
    """Module `outils/regenerer_references.py`, calcul et comparaison du critère H1 (#293)."""
    return _charger("regenerer_references", RACINE / "outils" / "regenerer_references.py")


def pytest_configure(config):
    config.stash[_MESURES] = []


def _valeurs_liees():
    """Registre `tests/invariants/valeurs_liees.py` (#301)."""
    return _charger("valeurs_liees", Path(__file__).with_name("valeurs_liees.py"))


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """Chaque lien du registre désigne exactement un cas de test de son fichier, qui demande la
    fixture `publier` et n'est pas marqué en échec attendu (#301) : contrôlé avant tout filtre `-k`
    ou `-m`, sur les fichiers collectés en entier. Sauté pour un test désigné par `::` et sous `--lf`,
    qui réduit la collecte d'un fichier à ses derniers échecs avant ce contrôle."""
    if any("::" in argument for argument in config.args) or config.getoption("lf", False):
        return
    registre = _valeurs_liees()
    dossier = Path(__file__).parent
    defauts = registre.defauts_de_collecte(registre.LIENS, [
        registre.Cas(i.path.name, getattr(i, "originalname", None) or i.name,
                     i.callspec.params if hasattr(i, "callspec") else {},
                     "publier" in getattr(i, "fixturenames", ()),
                     i.get_closest_marker("xfail") is not None)
        for i in items if i.path.parent == dossier])
    if defauts:
        raise pytest.UsageError("valeurs_liees.py (#301) : " + " ; ".join(defauts))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Note si le corps du test a réussi : lu par la fixture `publier` à sa fermeture."""
    rapport = yield
    if rapport.when == "call":
        item.stash[_REUSSI] = rapport.passed
    return rapport


@pytest.fixture
def publier(request):
    """Inscrit une mesure publiée : (titre, lignes de texte), écrite au résumé de session. À la fin
    du test, chaque valeur du registre `valeurs_liees.py` qui le désigne est comparée à ce qu'il a
    publié (#301) ; un écart est une erreur, distincte du verdict du test. Un test lié qui réussit
    sans rien publier est une erreur aussi ; échoué ou sauté avant de publier, il est déjà rapporté."""
    publiees = []

    def inscrire(titre, lignes):
        publiees.extend((titre, *lignes))
        request.config.stash[_MESURES].append((request.path.name, titre, tuple(lignes)))
    yield inscrire
    registre = _valeurs_liees()
    parametres = request.node.callspec.params if hasattr(request.node, "callspec") else {}
    liens = [lien for lien in registre.LIENS
             if registre.designe(lien, request.path.name, request.node.originalname, parametres)]
    if not liens or not (publiees or request.node.stash.get(_REUSSI, False)):
        return
    comparer = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py").comparer
    defauts = [d for lien in liens for d in registre.defauts(lien, publiees, comparer)]
    if defauts:
        pytest.fail("valeurs publiées dans la spécification à republier (#301, "
                    "tests/invariants/valeurs_liees.py) : " + " ; ".join(defauts), pytrace=False)


def pytest_sessionfinish(session):
    """Tests répartis sur plusieurs processus (pytest-xdist, #312) : chaque processus de test remet
    ses mesures publiées au processus principal, seul à écrire le résumé."""
    if hasattr(session.config, "workeroutput"):
        session.config.workeroutput["mesures_publiees"] = session.config.stash[_MESURES]


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """Processus principal : reçoit les mesures d'un processus de test qui se termine."""
    node.config.stash[_MESURES].extend(getattr(node, "workeroutput", {}).get("mesures_publiees", ()))


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    # Par module de test : même ordre sur un processus ou plusieurs (tri stable).
    mesures = sorted(config.stash.get(_MESURES, []), key=lambda mesure: mesure[0])
    if not mesures:
        return
    terminalreporter.section("Mesures publiées (#98)")
    for _, titre, lignes in mesures:
        terminalreporter.write_line(titre)
        for ligne in lignes:
            terminalreporter.write_line(f"  {ligne}")

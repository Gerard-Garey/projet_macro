"""Tests de la perturbation de l'état initial `nations.scenarios.perturbation` (#235, rang 4).

Contrat : ADR 0019 (accepté le 06/12/2026, W1 à W9), points 1 à 33 ; les tests suivent les
douze familles du point 33. Tous appellent directement la fonction : **aucun pas du moteur
n'est exécuté depuis un état perturbé** (l'essai F2 est au rang 5). Propriétés attendues
(bornes, égalités au bit, refus), écrites avant l'essai ; un seul littéral de valeur, le
vecteur de référence du point 6 (W7).
"""

import ast
import dataclasses
import hashlib
import inspect
import json
import math
import os
import subprocess
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from nations.etat import sauvegarde, schema
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE as REFERENCE
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.scenarios import initial
from nations.scenarios import perturbation as pt

RACINE = Path(__file__).resolve().parents[2]
NATIONS = RACINE / "src" / "nations"
MODULE = NATIONS / "scenarios" / "perturbation.py"

# Les sept champs du point 20, dans l'ordre du schéma d'état.
SEPT = ("v_e", "W", "YD_m1", "ti", "y_m1", "pi_e", "r_hat_etoile")
FACTEURS = ("v_e", "W", "YD_m1", "ti", "y_m1")
ECARTS = {"pi_e": "pi_e", "r_hat_etoile": "r_hat_etoile"}
GRAINES_DU_TIRAGE = (0, 1, 10, 2**63, 2**64 - 1)
# Tolérance d'arrondi des bornes des lois (point 33.5), déclarée avant l'essai : quatre ulp.
ULP = 4
# Trois amplitudes deux à deux distinctes : une permutation des amplitudes dans `perturber`
# change alors les valeurs rendues (celles d'`AMPLITUDES_F2` ont π^e et r̂* égales).
DISTINCTES = pt.Amplitudes(relative=0.001, pi_e=0.0005, r_hat_etoile=0.0007)


def tables(**variations):
    """Tables de référence à π* = 2 %, variées par `variations` : {radical: {champ: valeur}}."""
    base = {"banque_centrale": {"pi_etoile": 0.02}}
    for radical, valeurs in variations.items():
        base.setdefault(radical, {}).update(valeurs)
    return replace(REFERENCE, **{radical: varier(getattr(REFERENCE, radical), **valeurs)
                                 for radical, valeurs in base.items()})


@pytest.fixture(scope="module")
def resolu():
    """État initial résolu de référence, graine 1, identifiant « A »."""
    return initial.etat_initial(tables(), initial.NORMALISATION_DE_REFERENCE,
                                identifiant="A", graine=1)


def avec_graine(ini, graine, identifiant=None):
    """Même état résolu sous une autre graine (champ d'identité ; contrôle complet d'`EtatPays`)."""
    etat = replace(ini.etat, graine=graine, identifiant=identifiant or ini.etat.identifiant)
    return initial.EtatInitial(etat, ini.parametres)


def bits(etat):
    """Écriture exacte des 40 champs : flottants en hexadécimal, registre niveau par niveau."""
    sortie = {}
    for nom in schema.CHAMPS:
        valeur = getattr(etat, nom)
        if type(valeur) is float:
            sortie[nom] = valeur.hex()
        elif type(valeur) is tuple:
            sortie[nom] = [x.hex() for x in valeur]
        else:
            sortie[nom] = valeur
    return sortie


# --- 1. Déterminisme ----------------------------------------------------------------------


def test_deux_appels_identiques_au_bit(resolu):
    assert len(schema.CHAMPS) == 40  # deux champs d'identité et 38 variables d'état
    premier = pt.perturber(resolu, pt.AMPLITUDES_F2)
    second = pt.perturber(resolu, pt.AMPLITUDES_F2)
    assert bits(premier) == bits(second) and premier == second


_SCRIPT = """
import json
from dataclasses import replace
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE as R
from nations.etat import schema
from nations.scenarios import initial, perturbation as pt
t = replace(R, banque_centrale=varier(R.banque_centrale, pi_etoile=0.02))
ini = initial.etat_initial(t, initial.NORMALISATION_DE_REFERENCE, identifiant="A", graine=7)
e = pt.perturber(ini, pt.AMPLITUDES_F2)
print(json.dumps({n: (getattr(e, n).hex() if type(getattr(e, n)) is float else
                      [x.hex() for x in getattr(e, n)] if type(getattr(e, n)) is tuple else
                      getattr(e, n)) for n in schema.CHAMPS}, sort_keys=True))
"""


def test_meme_sortie_dans_deux_processus_sous_deux_pythonhashseed():
    """Point 29 : la sortie ne dépend ni du processus ni de `PYTHONHASHSEED`."""
    sorties = []
    for semence in ("0", "4242"):
        env = dict(os.environ, PYTHONHASHSEED=semence)
        rendu = subprocess.run([sys.executable, "-c", _SCRIPT], env=env, capture_output=True,
                               text=True, check=True)
        sorties.append(json.loads(rendu.stdout))
    assert sorties[0] == sorties[1]
    ini = initial.etat_initial(tables(), initial.NORMALISATION_DE_REFERENCE,
                               identifiant="A", graine=7)
    assert sorties[0] == json.loads(json.dumps(bits(pt.perturber(ini, pt.AMPLITUDES_F2)),
                                               sort_keys=True))


# --- 2. Tirage recalculé ------------------------------------------------------------------


def test_vecteur_de_reference():
    """Point 6 (W7) : seul littéral de valeur ; le changer est un changement de résultat final."""
    assert pt.tirage(1, "v_e").hex() == "0x1.e474c9894f183p-1"


@pytest.mark.parametrize("graine", GRAINES_DU_TIRAGE)
def test_tirage_recalcule_en_arithmetique_exacte(graine):
    """Écriture indépendante : condensé hexadécimal, entier des 13 premiers chiffres
    hexadécimaux et d'un demi-chiffre, fraction exacte ; u dans [0 ; 1[."""
    for grandeur in pt.GRANDEURS_PERTURBEES:
        texte = "nations/scenarios/perturbation/1/" + str(graine) + "/" + grandeur.cle
        condense = hashlib.sha256(texte.encode("utf-8")).hexdigest()
        k = int(condense[:16], 16) // 2**11
        attendu = Fraction(k, 2**53)
        u = pt.tirage(graine, grandeur.cle)
        assert Fraction(u) == attendu, (graine, grandeur.cle)
        assert 0.0 <= u < 1.0
        assert Fraction(2.0 * u - 1.0) == 2 * attendu - 1  # c exact (point 21)


# --- 3. Table fermée ----------------------------------------------------------------------


def test_table_fermee_des_sept_grandeurs():
    table = pt.GRANDEURS_PERTURBEES
    assert tuple(g.champ for g in table) == SEPT
    assert len({g.cle for g in table}) == len(table)
    assert all(g.cle == g.champ for g in table)
    assert {g.champ: g.loi for g in table} == {
        **{c: pt.FACTEUR for c in FACTEURS}, **{c: pt.ECART for c in ECARTS}}
    assert {g.champ: g.amplitude for g in table} == {
        **{c: "relative" for c in FACTEURS}, **ECARTS}
    blocs = {v.nom for v in schema.VARIABLES_DES_BLOCS}
    interdits = (set(cat.NOMS_POSTES) | set(cat.VALEUR_NETTE_FLUX.values())
                 | {"t", "registre_prix"} | {n for n, _ in schema.CHAMPS_D_IDENTITE})
    for g in table:
        assert g.champ in blocs and g.champ not in interdits, g.champ
    assert "T_F_m1" not in {g.champ for g in table}
    # L'appelant ne choisit pas la table : deux arguments, aucun défaut.
    signature = inspect.signature(pt.perturber)
    assert list(signature.parameters) == ["initial", "amplitudes"]
    assert all(p.default is inspect.Parameter.empty for p in signature.parameters.values())
    assert {f.name for f in dataclasses.fields(pt.Amplitudes)} == {"relative", "pi_e",
                                                                   "r_hat_etoile"}
    assert all(f.default is dataclasses.MISSING for f in dataclasses.fields(pt.Amplitudes))


# --- 4. Rien d'autre ne bouge --------------------------------------------------------------


def test_seuls_les_sept_champs_changent_et_les_identites_tiennent_au_bit(resolu):
    perturbe = pt.perturber(resolu, pt.AMPLITUDES_F2)
    avant, apres = bits(resolu.etat), bits(perturbe)
    assert {n for n in schema.CHAMPS if avant[n] != apres[n]} == set(SEPT)
    assert (perturbe.identifiant, perturbe.graine) == (resolu.etat.identifiant, 1)
    positions = {n: getattr(perturbe, n) for n in cat.NOMS_POSTES}
    for s in cat.SECTEURS:
        assert (getattr(perturbe, cat.VALEUR_NETTE_FLUX[s]).hex()
                == idt.valeur_nette_stock(positions, s).hex()), s


# --- 5. Lois, en propriétés ------------------------------------------------------------------


def _bornes_tenues(ini, perturbe, amplitudes):
    for champ in FACTEURS:
        x, y = getattr(ini.etat, champ), getattr(perturbe, champ)
        assert abs(y / x - 1.0) <= amplitudes.relative + ULP * 2.0**-52, champ
    for champ, amplitude in ECARTS.items():
        x, y = getattr(ini.etat, champ), getattr(perturbe, champ)
        assert abs(y - x) <= getattr(amplitudes, amplitude) + ULP * math.ulp(max(abs(x), abs(y))), champ


def test_lois_bornees_sur_les_graines_1_a_10(resolu):
    for graine in range(1, 11):
        ini = initial.etat_initial(tables(), initial.NORMALISATION_DE_REFERENCE,
                                   identifiant="A", graine=graine)
        for amplitudes in (pt.AMPLITUDES_F2, DISTINCTES):
            _bornes_tenues(ini, pt.perturber(ini, amplitudes), amplitudes)


def test_lois_bornees_et_moyenne_centree_sur_un_lot_large(resolu):
    """Mille graines × sept clés. Tolérance de la moyenne de c, écrite avant l'essai : cinq
    écarts-types de la moyenne de n tirages uniformes sur [−1 ; 1[, 5 / √(3 n)."""
    larges = pt.Amplitudes(relative=0.5, pi_e=0.01, r_hat_etoile=0.02)
    cs = []
    for graine in range(1000):
        ini = avec_graine(resolu, graine)
        _bornes_tenues(ini, pt.perturber(ini, larges), larges)
        cs += [2.0 * pt.tirage(graine, g.cle) - 1.0 for g in pt.GRANDEURS_PERTURBEES]
    assert abs(math.fsum(cs) / len(cs)) <= 5.0 / math.sqrt(3.0 * len(cs))
    assert all(-1.0 <= c < 1.0 for c in cs)


def test_formes_executees(resolu):
    """Point 21 : chaque valeur perturbée est la forme de sa loi sur son seul tirage, dans
    l'ordre des opérations écrit (x × (1 + a × c), et non x + x × a × c), sur les graines 1
    à 10 et sous trois amplitudes distinctes."""
    a = DISTINCTES
    for graine in range(1, 11):
        ini = avec_graine(resolu, graine)
        perturbe = pt.perturber(ini, a)
        for g in pt.GRANDEURS_PERTURBEES:
            c = 2.0 * pt.tirage(graine, g.cle) - 1.0
            x = getattr(ini.etat, g.champ)
            if g.loi == pt.FACTEUR:
                attendu = x * (1.0 + a.relative * c)
            else:
                attendu = x + getattr(a, g.amplitude) * c
            assert getattr(perturbe, g.champ).hex() == attendu.hex(), (graine, g.champ)


# --- 6. Indépendances -----------------------------------------------------------------------


def test_un_tirage_ne_depend_que_de_sa_graine_et_de_sa_cle(resolu):
    """Changer les valeurs des autres grandeurs de l'état reçu ne change pas le facteur ni
    l'écart appliqués à une grandeur."""
    a = pt.AMPLITUDES_F2
    base = pt.perturber(resolu, a)
    autre = initial.EtatInitial(replace(resolu.etat, W=2.0 * resolu.etat.W,
                                        pi_e=resolu.etat.pi_e + 0.01), resolu.parametres)
    modifie = pt.perturber(autre, a)
    for champ in ("v_e", "YD_m1", "ti", "y_m1", "r_hat_etoile"):
        assert getattr(modifie, champ) == getattr(base, champ), champ


def test_dix_graines_dix_etats_distincts_et_identifiant_sans_effet(resolu):
    vecteurs = {tuple(getattr(pt.perturber(avec_graine(resolu, g), pt.AMPLITUDES_F2), c)
                      for c in SEPT) for g in range(1, 11)}
    assert len(vecteurs) == 10
    a = pt.perturber(avec_graine(resolu, 1, "A"), pt.AMPLITUDES_F2)
    b = pt.perturber(avec_graine(resolu, 1, "B"), pt.AMPLITUDES_F2)
    assert all(getattr(a, c).hex() == getattr(b, c).hex() for c in SEPT)
    assert b.identifiant == "B"


# --- 7. Amplitudes nulles -------------------------------------------------------------------


@pytest.mark.parametrize("graine", (1, 2**64 - 1))
def test_amplitudes_nulles_rendent_l_etat_au_bit(resolu, graine):
    ini = avec_graine(resolu, graine)
    assert bits(pt.perturber(ini, pt.Amplitudes(0.0, 0.0, 0.0))) == bits(ini.etat)


# --- 8. Refus --------------------------------------------------------------------------------


@pytest.mark.parametrize("tau_F", (1e-12, 0.1))
def test_tau_F_positif_refuse_avant_tout_tirage(monkeypatch, tau_F):
    ini = initial.etat_initial(tables(finances_publiques={"tau_F": tau_F}),
                               initial.NORMALISATION_DE_REFERENCE, identifiant="A", graine=1)

    def tirage_interdit(graine, cle):
        raise AssertionError("tirage exécuté avant le refus")

    monkeypatch.setattr(pt, "tirage", tirage_interdit)
    with pytest.raises(pt.PerturbationRefusee) as refus:
        pt.perturber(ini, pt.AMPLITUDES_F2)
    assert not isinstance(refus.value, ValueError)
    assert refus.value.tau_F == tau_F and refus.value.renvoi == "tab:criteres-j3, F2"
    assert "τ_F > 0" in refus.value.condition


@pytest.mark.parametrize("champ, valeur", [
    ("relative", -1e-9), ("relative", 1.0), ("relative", math.inf), ("relative", math.nan),
    ("pi_e", -0.0005), ("pi_e", math.inf), ("r_hat_etoile", math.nan),
    ("r_hat_etoile", -math.inf), ("relative", 0), ("pi_e", True), ("r_hat_etoile", "0.0005"),
])
def test_amplitude_hors_domaine_refusee(champ, valeur):
    valeurs = {"relative": 0.001, "pi_e": 0.0005, "r_hat_etoile": 0.0005, champ: valeur}
    with pytest.raises(pt.AmplitudeHorsDomaine) as refus:
        pt.Amplitudes(**valeurs)
    assert not isinstance(refus.value, ValueError)
    assert refus.value.champ == champ
    assert refus.value.valeur is valeur


def test_amplitudes_aux_bornes_admises():
    pt.Amplitudes(relative=math.nextafter(1.0, 0.0), pi_e=0.0, r_hat_etoile=1e300)


def test_valeur_hors_du_domaine_de_l_etat_refusee_par_etat_pays_sans_ecretage(resolu):
    """1 + π^e ≤ 0 après l'écart : `ValueError` d'`EtatPays`, aucun état rendu."""
    graine = next(g for g in range(1000) if 2.0 * pt.tirage(g, "pi_e") - 1.0 < -0.5)
    proche = initial.EtatInitial(replace(resolu.etat, graine=graine, pi_e=-0.9999),
                                 resolu.parametres)
    with pytest.raises(ValueError, match="pi_e"):
        pt.perturber(proche, pt.Amplitudes(relative=0.0, pi_e=1.0, r_hat_etoile=0.0))


# --- 9. Structure --------------------------------------------------------------------------


def _importes(chemin):
    arbre = ast.parse(chemin.read_text(encoding="utf-8"))
    noms = set()
    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Import):
            noms |= {a.name for a in noeud.names}
        elif isinstance(noeud, ast.ImportFrom):
            module = "." * noeud.level + (noeud.module or "")
            noms |= {module} | {f"{module}.{a.name}" for a in noeud.names}
    return arbre, noms


def test_structure_du_module():
    arbre, importes = _importes(MODULE)
    racines = {n.split(".")[0] for n in importes}
    assert not racines & {"random", "numpy", "time", "os", "secrets"}
    assert not any(n.startswith(("nations.blocs", "nations.observation",
                                 "nations.moteur.ordonnanceur")) for n in importes)
    appels = {n.func.id for n in ast.walk(arbre)
              if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert "hash" not in appels
    # Aucune variable de module modifiée : ni `global`, ni affectation hors de la portée de module.
    assert not any(isinstance(n, (ast.Global, ast.Nonlocal)) for n in ast.walk(arbre))
    for fichier in ("initial.py", "stationnaire.py", "__init__.py"):
        _, noms = _importes(NATIONS / "scenarios" / fichier)
        assert not any("perturbation" in n for n in noms), fichier


# Seul script admis à l'importer : la partie « état perturbé » des références de non-régression
# (#293 ; ADR 0019, annotation du 23/12/2026, P641).
SCRIPT_DES_REFERENCES = RACINE / "outils" / "regenerer_references.py"


def test_aucun_module_existant_n_appelle_la_perturbation():
    """Point 30 : aucun chemin existant de `src/` ni d'`outils/` ne l'importe, hors du script des
    références."""
    for chemin in sorted([*NATIONS.rglob("*.py"), *(RACINE / "outils").rglob("*.py")]):
        if chemin in (MODULE, SCRIPT_DES_REFERENCES):
            continue
        _, noms = _importes(chemin)
        assert not any("perturbation" in n for n in noms), chemin


# --- 10. Liste fermée des modules de `src/` qui tirent (W8) --------------------------------

# Modules de `src/nations` admis à importer une source de tirage, avec la source admise.
MODULES_QUI_TIRENT = {"nations.scenarios.perturbation": {"hashlib"}}
SOURCES_DE_TIRAGE = ("random", "secrets", "numpy.random", "hashlib")


def _sources_de_tirage(chemin):
    arbre, importes = _importes(chemin)
    sources = {s for s in SOURCES_DE_TIRAGE for n in importes if n == s or n.startswith(s + ".")}
    # `import numpy as np` puis `np.random` : attribut `random` d'un nom lié à NumPy.
    alias = {a.asname or a.name for n in ast.walk(arbre) if isinstance(n, ast.Import)
             for a in n.names if a.name == "numpy"}
    if any(isinstance(n, ast.Attribute) and n.attr == "random" and isinstance(n.value, ast.Name)
           and n.value.id in alias for n in ast.walk(arbre)):
        sources.add("numpy.random")
    return sources


def test_liste_fermee_des_modules_qui_tirent():
    trouves = {}
    for chemin in sorted(NATIONS.rglob("*.py")):
        relatif = chemin.relative_to(NATIONS.parent).with_suffix("")
        nom = ".".join(p for p in relatif.parts if p != "__init__")
        sources = _sources_de_tirage(chemin)
        if sources:
            trouves[nom] = sources
    assert trouves == MODULES_QUI_TIRENT


# --- 11. Reprise -----------------------------------------------------------------------------


def test_etat_perturbe_sauvegarde_puis_recharge_identique(resolu):
    perturbe = pt.perturber(resolu, pt.AMPLITUDES_F2)
    (repris,) = sauvegarde.charger(sauvegarde.sauvegarder([perturbe]))
    assert repris == perturbe and bits(repris) == bits(perturbe)
    assert schema.VERSION_SCHEMA == 5

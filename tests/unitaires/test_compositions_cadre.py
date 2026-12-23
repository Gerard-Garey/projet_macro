"""Compositions de G_r, Γ̄ et du facteur du salaire dans `outils/`, alignées sur le moteur (issue #253).

Critère écrit avant l'essai (lecture de `macro` au rang 1 de J3-g2a3, points 1 à 5) : les facteurs du
cadre des trois outils (`etat_stationnaire.py`, `maquette_conjointe.py`, `contre_epreuve_financement.py`)
sont composés comme `nations.scenarios.stationnaire.facteurs` (P88) : G_r = f(g_pr) · f(g_N),
Γ̄ = G_r · f(π), f(x) = (1 + x)^{1/n_a}, jamais [(1 + g)(1 + π)]^{1/n_a}, égale en arithmétique exacte.
Le point de contrôle (n_a = 12 ; g_pr = 0,02 ; g_N = 0,001 ; π = 0,02, et π = 0,10 pour le salaire)
est celui où l'ancienne forme diffère d'un ulp (garde de discriminance) ; au point de base (g_N = 0),
les deux formes sont égales au bit et le test ne verrait rien.

Le même contrôle porte sur `tests/` (issue #284) : une valeur donnée au code éprouvé est composée comme le
moteur ; l'ancienne forme n'y subsiste que dans les oracles indépendants d'`ORACLES_INDEPENDANTS`.
"""

import ast
import importlib.util
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from nations.moteur.conversions import facteur_par_pas
from nations.moteur.parametres import TauxDeCroissance
from nations.scenarios.stationnaire import facteurs

RACINE = Path(__file__).resolve().parents[2]
OUTILS = ("etat_stationnaire", "maquette_conjointe", "contre_epreuve_financement")
N_A, G_PR, G_N, PI = 12, 0.02, 0.001, 0.02  # point discriminant (1 ulp entre les deux formes)
PI_SALAIRE = 0.10  # point discriminant du facteur du salaire (1 ulp)

# Taux élémentaires dont un outil peut prendre le facteur par pas (1 + x)^{1/n} ou le logarithme
# log(1 + x) / n (T3) : une puissance 1/n s'applique à 1 plus l'un d'eux, jamais à (1 + g) ni à un produit
# de facteurs (point 5). x est un nom, un attribut (`par.g_pr`) ou une clé (`o["pi_e"]`).
TAUX_ELEMENTAIRES = frozenset({"g_pr", "g_N", "pi", "pi_cible", "pi_c", "pi_lu", "pi_e"})

# Exemptions du point 5, liste fermée (forme de P258 transposée à `outils/`) : (outil, fonction qualifiée
# par `_qualifie`, méthodes et fonctions imbriquées comprises) → motif.
# Chaque exemption doit servir (`test_chaque_exemption_sert`).
EXEMPTIONS = {
    ("etat_stationnaire", "facteur_restitue"):
        "facteur du ratio restitué défini sur x, croissance annuelle du stock, par la spécification "
        "(sec:cadre-calendrier) ; aucune composition du moteur à reproduire ; écart relatif à la forme "
        "en Γ̄ borné par `test_exemption_facteur_restitue_bornee`",
}
# Oracles indépendants de `tests/`, liste fermée (#284, critère 1) : (fichier relatif à `tests/`, fonction
# qualifiée par `_qualifie`) → motif. Réservée aux valeurs auxquelles on compare, écrites sous la forme directe
# à dessein ; motif et tolérance sont en commentaire au site. Chaque entrée doit servir
# (`test_chaque_oracle_independant_sert`).
ORACLES_INDEPENDANTS = {
    ("unitaires/test_prix.py", "un_pas_des_regles_sn_et_m"):
        "cible de U*, forme directe du critère d'état stationnaire (fiche 3, § 9.6)",
    ("unitaires/test_prix.py", "test_t2_a_regles_sn_et_m"):
        "cible de W, forme directe du critère d'état stationnaire (fiche 3, § 9.6)",
    ("unitaires/test_travail.py", "chomage_stationnaire"):
        "cible de U*, forme directe du critère d'état stationnaire (fiche 3, § 9.6)",
    ("unitaires/test_scenarios_stationnaire.py", "test_facteurs_forme_produit_a_n_a_quelconque"):
        "compare les deux formes à 1 ulp",
    ("unitaires/test_croissance_nominale_attendue.py", "test_gamma_e_egal_a_la_forme_directe"):
        "forme directe du critère de #61",
    ("invariants/test_socle_partiel.py", "test_cible_en_vigueur_constante_et_gamma_e_de_la_phase_0"):
        "forme directe du critère de #61",
    ("invariants/test_socle_partiel.py", "test_cible_en_vigueur_hors_du_sentier_reconduite_au_bit"):
        "forme directe du critère de #61",
    ("unitaires/test_moteur_temps.py", "test_facteur_g_produit_des_deux_facteurs"):
        "compare la forme de J3-b, sur g composée, à 1 ulp",
    ("unitaires/test_compositions_cadre.py", "_ancien_Gr"): "ancienne forme des gardes de discriminance",
    ("unitaires/test_compositions_cadre.py", "_ancien_Gam"): "ancienne forme des gardes de discriminance",
    ("unitaires/test_compositions_cadre.py", "test_garde_l_ancienne_forme_differe_au_point_de_controle"):
        "garde de discriminance",
    ("unitaires/test_compositions_cadre.py",
     "test_hausse_du_salaire_egale_au_bit_au_produit_des_facteurs_du_moteur"): "garde de discriminance",
    ("unitaires/test_compositions_cadre.py", "test_valeurs_publie_la_hausse_du_salaire_de_hausse_salaire_pas"):
        "garde de discriminance",
}
TOL_EXEMPTION = 1e-14  # écart relatif admis de `facteur_restitue` à sa forme en Γ̄ (mesuré : ≤ 1,46e−15)


def _charger(nom):
    """Module `outils/<nom>.py`, chargé par son chemin (`outils/` n'est pas un paquet)."""
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def es():
    return _charger("etat_stationnaire")


@pytest.fixture(scope="module")
def mq():
    return _charger("maquette_conjointe")


@pytest.fixture(scope="module")
def ce():
    return _charger("contre_epreuve_financement")


@pytest.fixture(scope="module")
def par(es):
    return replace(es.Parametres(), g_pr=G_PR, g_N=G_N, pi_cible=PI)


# Oracles indépendants (#284) : l'ancienne forme, écrite ici et dans les gardes de discriminance ci-dessous,
# doit différer de la forme du moteur au point de contrôle ; comparaisons exactes (`!=`), sans tolérance.
def _ancien_Gr(n, g_pr, g_N):
    return ((1 + g_pr) * (1 + g_N)) ** (1 / n)


def _ancien_Gam(n, g_pr, g_N, pi):
    return ((1 + g_pr) * (1 + g_N) * (1 + pi)) ** (1 / n)


def test_garde_l_ancienne_forme_differe_au_point_de_controle():
    f = facteurs(N_A, G_PR, G_N, PI)
    # Oracle indépendant (#284) : garde de discriminance, l'ancienne forme doit différer (`!=`, sans tolérance).
    g = (1 + G_PR) * (1 + G_N) - 1
    assert (1 + g) ** (1 / N_A) != f.Gr
    assert _ancien_Gr(N_A, G_PR, G_N) != f.Gr
    assert ((1 + g) * (1 + PI)) ** (1 / N_A) != f.Gam
    assert _ancien_Gam(N_A, G_PR, G_N, PI) != f.Gam


def test_cadre_de_la_maquette_egal_au_bit_aux_facteurs_du_moteur(mq, par):
    """Sites A (`_cadre`), B et C (`_cadre` à π lu et à la cible d'ouverture)."""
    f = facteurs(N_A, G_PR, G_N, PI)
    c = mq._cadre(par)
    assert (c["Gr"], c["Pp"], c["Gam"], c["gam"], c["pis"]) == (f.Gr, f.Pp, f.Gam, f.gam, f.pis)
    for pi in (0.0, PI, PI_SALAIRE):
        fp, cp = facteurs(N_A, G_PR, G_N, pi), mq._cadre(par, N_A, pi)
        assert (cp["Gr"], cp["Gam"], cp["gam"], cp["pis"]) == (fp.Gr, fp.Gam, fp.gam, fp.pis)


def test_facteurs_de_la_contre_epreuve_egaux_au_bit_aux_facteurs_du_moteur(ce, par):
    """Sites E (`facteurs_sentier`), F (`pas`) et G : tous lisent `facteurs_cadre`."""
    for pi in (0.0, PI, PI_SALAIRE):
        f = facteurs(N_A, G_PR, G_N, pi)
        assert ce.facteurs_cadre(par, pi) == (f.Gr, f.Pp, f.Gam)
    fs = ce.facteurs_sentier(par)
    f = facteurs(N_A, G_PR, G_N, PI)
    assert all(fs[k] == f.Gam for k in ce.NOMINAUX if k != "W_m1")
    assert fs["W_m1"] == f.Pp * (1 + G_PR) ** (1 / N_A)  # unité « salaire », f(π) · f(g_pr) (T3)
    assert all(fs[k] == f.Gr for k in ce.VOLUMES)


def test_hausse_du_salaire_egale_au_bit_au_produit_des_facteurs_du_moteur(es):
    """Site D : facteur de l'unité « salaire », T3 du moteur (`facteur_par_pas` à n_a = 12)."""
    attendu = facteur_par_pas(TauxDeCroissance(G_PR)) * facteur_par_pas(TauxDeCroissance(PI_SALAIRE)) - 1
    assert es.hausse_salaire_pas(N_A, G_PR, PI_SALAIRE) == attendu
    # Oracle indépendant (#284) : garde de discriminance, l'ancienne forme doit différer (`!=`, sans tolérance).
    assert ((1 + G_PR) * (1 + PI_SALAIRE)) ** (1 / N_A) - 1 != attendu


def test_valeurs_publie_la_hausse_du_salaire_de_hausse_salaire_pas(es):
    par = replace(es.Parametres(), pi_cible=PI_SALAIRE)
    v = es.valeurs(es.etat_stationnaire(par), par)
    h = es.hausse_salaire_pas(par.n_a, par.g_pr, PI_SALAIRE)
    # Oracle indépendant (#284) : garde de discriminance, l'ancienne forme doit différer (`!=`, sans tolérance).
    ancien = ((1 + par.g_pr) * (1 + PI_SALAIRE)) ** (1 / par.n_a) - 1
    assert v["hausse_salaire_pas"] == 100 * h != 100 * ancien
    assert v["hausse_salaire_an"] == 100 * ((1 + h) ** par.n_a - 1)


def _appels(fonction: ast.AST) -> set[str]:
    return {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", None)
            for n in ast.walk(fonction) if isinstance(n, ast.Call)}


def _fonctions(nom_outil: str) -> dict[str, ast.FunctionDef]:
    arbre = ast.parse((RACINE / "outils" / f"{nom_outil}.py").read_text(encoding="utf-8"))
    return {n.name: n for n in arbre.body if isinstance(n, ast.FunctionDef)}


@pytest.mark.parametrize(("outil", "fonction", "lecteur"), [
    ("maquette_conjointe", "carte_menages", "_cadre"),  # A et B
    ("maquette_conjointe", "carte_socle", "_cadre"),  # A et C
    ("contre_epreuve_financement", "facteurs_sentier", "facteurs_cadre"),  # E
    ("contre_epreuve_financement", "pas", "facteurs_cadre"),  # F
    ("contre_epreuve_financement", "rayon_boucle_propre", "facteurs_cadre"),  # G
    ("contre_epreuve_financement", "part_autonome", "facteurs_cadre"),  # G
    ("contre_epreuve_financement", "rayon_boucle_reduite", "facteurs_cadre"),  # G
    ("contre_epreuve_financement", "calculer", "facteurs_cadre"),  # G (approximation publiée)
    ("etat_stationnaire", "valeurs", "hausse_salaire_pas"),  # D
])
def test_chaque_site_lit_sa_fonction_nommee(outil, fonction, lecteur):
    assert lecteur in _appels(_fonctions(outil)[fonction])


def _identifiant(noeud: ast.AST) -> str | None:
    if isinstance(noeud, ast.Name):
        return noeud.id
    if isinstance(noeud, ast.Attribute):
        return noeud.attr
    if isinstance(noeud, ast.Subscript) and isinstance(noeud.slice, ast.Constant) \
            and isinstance(noeud.slice.value, str):
        return noeud.slice.value  # o["pi_e"]
    return None


def _inverse_de_n(noeud: ast.AST) -> bool:
    """c / n, c constante, le cas échéant précédé d'un signe (n : `n`, `n_a` ou `par.n_a`)."""
    if isinstance(noeud, ast.UnaryOp):
        noeud = noeud.operand
    return (isinstance(noeud, ast.BinOp) and isinstance(noeud.op, ast.Div)
            and _identifiant(noeud.right) in {"n", "n_a"})


def _alias_de_l_inverse(arbre: ast.AST) -> frozenset[str]:
    """Noms affectés, n'importe où dans le module, à une expression c / n (`inv = 1 / n`)."""
    alias = set()
    for n in ast.walk(arbre):
        if isinstance(n, ast.Assign) and _inverse_de_n(n.value):
            alias |= {c.id for c in n.targets if isinstance(c, ast.Name)}
        elif isinstance(n, ast.AnnAssign) and n.value is not None and _inverse_de_n(n.value) \
                and isinstance(n.target, ast.Name):
            alias.add(n.target.id)
    return frozenset(alias)


def _lie_a_l_inverse(noeud: ast.AST, alias: frozenset[str]) -> bool:
    """Expression qui contient une division par n ou un alias de c / n (exposant ou argument d'exp)."""
    return any((isinstance(m, ast.BinOp) and isinstance(m.op, ast.Div) and _identifiant(m.right) in {"n", "n_a"})
               or (isinstance(m, ast.Name) and m.id in alias) for m in ast.walk(noeud))


def _facteur_elementaire(base: ast.AST) -> bool:
    """1 + x, x taux élémentaire de `TAUX_ELEMENTAIRES` (nom, attribut ou clé)."""
    return (isinstance(base, ast.BinOp) and isinstance(base.op, ast.Add)
            and isinstance(base.left, ast.Constant) and base.left.value == 1
            and _identifiant(base.right) in TAUX_ELEMENTAIRES)


def _est_un_produit_de_facteurs(noeud: ast.AST) -> bool:
    """Produit (1 + a)(1 + b), chaque facteur écrit 1 + x ou x + 1."""
    def un_plus(m):
        return isinstance(m, ast.BinOp) and isinstance(m.op, ast.Add) \
            and any(isinstance(c, ast.Constant) and c.value == 1 for c in (m.left, m.right))
    return isinstance(noeud, ast.BinOp) and isinstance(noeud.op, ast.Mult) and un_plus(noeud.left) \
        and un_plus(noeud.right)


def _produit_de_facteurs(noeud: ast.AST) -> bool:
    """Expression qui contient un produit (1 + a)(1 + b) : un taux composé, comme g."""
    return any(_est_un_produit_de_facteurs(m) for m in ast.walk(noeud))


def _logarithme_suspect(appel: ast.AST) -> bool:
    """log, log1p… d'autre chose qu'un facteur élémentaire (log(1 + x) ou log1p(x), x taux élémentaire)."""
    if not (isinstance(appel, ast.Call) and _identifiant(appel.func) in {"log", "log1p", "log2", "log10"}):
        return False
    if len(appel.args) != 1:
        return True
    (argument,) = appel.args
    if _identifiant(appel.func) == "log1p":
        return _identifiant(argument) not in TAUX_ELEMENTAIRES
    return not _facteur_elementaire(argument)


def _qualifie(noeud: ast.AST, parents: dict[int, ast.AST]) -> str:
    """Nom qualifié de la fonction englobante (classes et fonctions imbriquées comprises), « <module> » hors
    de toute fonction ; c'est ce nom que lisent les `EXEMPTIONS`."""
    noms = []
    while id(noeud) in parents:
        noeud = parents[id(noeud)]
        if isinstance(noeud, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            noms.append(noeud.name)
    return ".".join(reversed(noms)) or "<module>"


def _puissances_suspectes(nom_outil: str) -> list[tuple[str, int, str]]:
    """Formes suspectes de `outils/<nom_outil>.py` (`_formes_suspectes`)."""
    return _formes_suspectes((RACINE / "outils" / f"{nom_outil}.py").read_text(encoding="utf-8"))


def _formes_suspectes(source: str) -> list[tuple[str, int, str]]:
    """(fonction qualifiée, ligne, forme) de chaque composition suspecte, sur tout le module (`ast.walk`).

    Formes reconnues :
    - puissance `**` dont l'exposant contient une division par n (`n`, `n_a`, `par.n_a`) ou un alias de c / n
      (`inv = 1 / n`), appliquée à autre chose que 1 + x, x taux élémentaire (`TAUX_ELEMENTAIRES`) ;
    - appel à `pow`, `power` ou `float_power` ;
    - logarithme (`log`, `log1p`, `log2`, `log10`) d'autre chose qu'un facteur élémentaire, dans une
      expression divisée par n ou multipliée par un alias de c / n (`exp(log((1 + g)(1 + π)) / n)`) ;
    - affectation à un nom de `TAUX_ELEMENTAIRES` d'une expression qui contient un produit (1 + a)(1 + b)
      (`pi = (1 + g)(1 + π_c) − 1`, puis `(1 + pi) ** (1 / n)`).

    Formes non reconnues (borne déclarée ; les sites B, C et F sont en outre gardés par un espion,
    `test_gamma_e_des_cartes_lu_sur_cadre` et
    `test_pas_de_la_contre_epreuve_lit_facteurs_cadre`) : exposant littéral (`** 0.0833…`) ou calculé hors d'une
    division par n (`n ** -1`, appel de fonction) ; alias de c / n porté par un attribut (`self.inv`) ou
    défini dans un autre module ; racine par `sqrt`, `cbrt` ou une itération ; taux composé par un autre chemin qu'un produit
    (1 + a)(1 + b) écrit dans le module (somme a + b + ab, valeur lue d'un autre module) ; fonction d'un
    autre module appelée par l'outil.
    """
    arbre = ast.parse(source)
    parents = {id(enfant): noeud for noeud in ast.walk(arbre) for enfant in ast.iter_child_nodes(noeud)}
    alias = _alias_de_l_inverse(arbre)
    suspectes = []
    for n in ast.walk(arbre):
        ou = (_qualifie(n, parents), getattr(n, "lineno", 0))
        if (isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow) and _lie_a_l_inverse(n.right, alias)
                and not _facteur_elementaire(n.left)):
            suspectes.append((*ou, ast.unparse(n.left)))
        elif isinstance(n, ast.Call) and _identifiant(n.func) in {"pow", "power", "float_power"}:
            suspectes.append((*ou, ast.unparse(n)))
        elif (isinstance(n, ast.BinOp) and (
                (isinstance(n.op, ast.Div) and _identifiant(n.right) in {"n", "n_a"})
                or (isinstance(n.op, ast.Mult) and alias & {_identifiant(n.left), _identifiant(n.right)}))
                and any(_logarithme_suspect(m) for m in ast.walk(n))):
            suspectes.append((*ou, ast.unparse(n)))
        elif isinstance(n, ast.Assign | ast.AnnAssign) and n.value is not None and _produit_de_facteurs(n.value):
            cibles = n.targets if isinstance(n, ast.Assign) else [n.target]
            if {_identifiant(c) for c in cibles} & TAUX_ELEMENTAIRES:
                suspectes.append((*ou, ast.unparse(n)))
    return suspectes


@pytest.mark.parametrize("outil", OUTILS)
def test_aucune_puissance_fractionnaire_sur_g_ni_sur_un_produit_hors_exemptions(outil):
    """Point 5 : aucune puissance 1/n sur (1 + g) ni sur un produit de facteurs, hors de `EXEMPTIONS`."""
    suspectes = [s for s in _puissances_suspectes(outil) if (outil, s[0]) not in EXEMPTIONS]
    assert not suspectes, suspectes


def test_chaque_exemption_sert():
    for outil, fonction in EXEMPTIONS:
        assert [s for s in _puissances_suspectes(outil) if s[0] == fonction], (outil, fonction)


def test_les_trois_outils_contiennent_des_puissances_examinees():
    """Le contrôle statique voit bien les facteurs élémentaires (garde contre un examen vide)."""
    for outil in OUTILS:
        arbre = ast.parse((RACINE / "outils" / f"{outil}.py").read_text(encoding="utf-8"))
        alias = _alias_de_l_inverse(arbre)
        assert any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow) and _lie_a_l_inverse(n.right, alias)
                   and _facteur_elementaire(n.left) for n in ast.walk(arbre)), outil


def test_le_scanner_voit_les_formes_qu_il_declare():
    """Chaque forme reconnue par `_formes_suspectes` est vue sur un fragment, méthode de classe comprise."""
    for corps in ("((1 + g) * (1 + pi)) ** (1 / n)", "(1 + c['g']) ** (1 / n)",
                  "math.exp(math.log((1 + g) * (1 + pi)) / n)", "math.exp(math.log1p(g) / n)", "pow(1 + g, 1 / n)"):
        source = f"def f(n, g, pi):\n    return {corps}\n"
        assert _formes_vues(source) == ["f"], corps
    assert _formes_vues("def f(n, g):\n    inv = 1 / n\n    return (1 + g) ** inv\n") == ["f"]
    assert _formes_vues("def f(n, g, pi_c):\n    pi = (1 + g) * (1 + pi_c) - 1\n    return (1 + pi) ** (1 / n)\n") \
        == ["f"]
    assert _formes_vues("class C:\n    def m(self, n, g):\n        return (1 + g) ** (1 / n)\n") == ["C.m"]
    assert _formes_vues("def f(n, g_pr, pi):\n    return (1 + g_pr) ** (1 / n) * (1 + pi) ** (1 / n)\n") == []


def _formes_vues(source: str) -> list[str]:
    """Fonctions qualifiées où `_formes_suspectes` voit une forme suspecte, sur un fragment de source."""
    return [s[0] for s in _formes_suspectes(source)]


# --------------------------------------------------------------------------
# Contrôle permanent sur `tests/` (#284, critère 1)
# --------------------------------------------------------------------------


def _division(noeud: ast.AST) -> bool:
    return isinstance(noeud, ast.BinOp) and isinstance(noeud.op, ast.Div)


def _affectations(arbre: ast.AST) -> list[tuple[str, ast.AST]]:
    """(nom simple affecté, expression) de chaque affectation du module ; « a, b = x, y » est appariée."""
    affectations = []
    for n in ast.walk(arbre):
        if isinstance(n, ast.Assign):
            paires = [(c, n.value) for c in n.targets]
        elif isinstance(n, ast.AnnAssign | ast.NamedExpr) and n.value is not None:
            paires = [(n.target, n.value)]
        else:
            continue
        for cible, valeur in paires:
            if isinstance(cible, ast.Tuple) and isinstance(valeur, ast.Tuple) and len(cible.elts) == len(valeur.elts):
                affectations += [(c.id, v) for c, v in zip(cible.elts, valeur.elts) if isinstance(c, ast.Name)]
            elif isinstance(cible, ast.Name):
                affectations.append((cible.id, valeur))
    return affectations


def _termes_arithmetiques(noeud: ast.AST) -> list[ast.AST]:
    """Nœuds atteints par +, −, ×, ÷ et signe seulement : ni puissance ni appel, dont le résultat (un facteur
    par pas) n'est plus un taux composé."""
    pile, termes = [noeud], []
    while pile:
        n = pile.pop()
        termes.append(n)
        if isinstance(n, ast.BinOp) and not isinstance(n.op, ast.Pow):
            pile += [n.left, n.right]
        elif isinstance(n, ast.UnaryOp):
            pile.append(n.operand)
    return termes


def _noms_composes(affectations: list[tuple[str, ast.AST]]) -> frozenset[str]:
    """Noms affectés, directement ou par d'autres noms, depuis un produit (1 + a)(1 + b) ; chaque nom est
    développé une fois (parcours linéaire du graphe des affectations, sans point fixe itéré)."""
    lecteurs, pile, composes = {}, [], set()
    for cible, valeur in affectations:
        for m in _termes_arithmetiques(valeur):
            if _est_un_produit_de_facteurs(m):
                pile.append(cible)
            elif isinstance(m, ast.Name):
                lecteurs.setdefault(m.id, []).append(cible)
    while pile:
        nom = pile.pop()
        if nom not in composes:
            composes.add(nom)
            pile += lecteurs.get(nom, ())
    return frozenset(composes)


def _compositions_suspectes(source: str) -> list[tuple[str, int, str]]:
    """(fonction qualifiée, ligne, forme) de chaque conversion au pas d'un taux composé, sur tout le module.

    Prolonge `_formes_suspectes` à `tests/`, où les taux élémentaires n'ont pas de noms fixés : la base est
    suspecte si elle contient un produit (1 + a)(1 + b) ou un nom affecté depuis un tel produit (`_noms_composes`,
    à l'échelle du module), et tout diviseur est admis (`n`, `n_a`, `N_A`, `par.n_a`, littéral `1 / 12`).

    Formes reconnues, sur une base suspecte :
    - puissance `**`, `pow`, `power` ou `float_power` dont l'exposant contient une division ou un alias d'une
      division (`inv = 1 / N_A`) ;
    - `TauxDeCroissance(…)`, que `facteur_par_pas` convertit ;
    - logarithme (`log`, `log1p`, `log2`, `log10`) divisé, ou multiplié par une division ou son alias.

    Formes non reconnues (borne déclarée, exemples et non liste exhaustive) : exposant sans division visible (`** 0.0833…`, `n ** -1`, appel de
    fonction), alias porté par un attribut ou une clé ou importé ; racine par `sqrt`, `cbrt` ou une itération ;
    taux composé écrit sans produit (1 + a)(1 + b) adjacent : somme a + b + ab, littéral (`1.02 * (1 + pi)`),
    facteurs nommés (`a = 1 + g`), `prod`, affectation
    augmentée (`x *= 1 + b`), facteurs séparés par un autre terme ; taux composé reçu en paramètre,
    rendu par une fonction, lu d'un attribut, d'une clé (`f.g` seul) ou d'un autre module ; conversion par
    une fonction appelée (`facteur_restitue(n, x)`, `varier(table, g_pr=g)`) ; quotient (1 + a)/(1 + b).
    De même : alias d'un alias ou alias calculé (`2 * (1 / 12)`) ; nom composé passé par `float`, `abs`, une
    conditionnelle ou une liste, ou lié par une boucle, une compréhension ou un défaut de paramètre ; logarithme
    passé par un nom, somme de logarithmes élémentaires ; `x **= 1 / 12`, `pow` à arguments nommés, `Fraction`,
    alias de `TauxDeCroissance` ; facteurs (1 + a + c), (1 - a) ou (1 + a) ** 2.
    Une seconde forme ajoutée dans une fonction d'`ORACLES_INDEPENDANTS` est couverte par son entrée.
    """
    arbre = ast.parse(source)
    affectations = _affectations(arbre)
    alias = {nom for nom, v in affectations if _division(v.operand if isinstance(v, ast.UnaryOp) else v)}
    composes = _noms_composes(affectations)

    def composee(noeud):
        return any(_est_un_produit_de_facteurs(m) or (isinstance(m, ast.Name) and m.id in composes)
                   for m in ast.walk(noeud))

    def fraction(noeud):
        return any(_division(m) or (isinstance(m, ast.Name) and m.id in alias) for m in ast.walk(noeud))

    def logarithme(noeud):
        return any(isinstance(m, ast.Call) and _identifiant(m.func) in {"log", "log1p", "log2", "log10"}
                   and any(composee(a) for a in m.args) for m in _termes_arithmetiques(noeud))

    def suspecte(n):
        if isinstance(n, ast.BinOp):
            if isinstance(n.op, ast.Pow):
                return fraction(n.right) and composee(n.left)
            if isinstance(n.op, ast.Div):
                return logarithme(n.left)
            return isinstance(n.op, ast.Mult) and ((logarithme(n.left) and fraction(n.right))
                                                   or (logarithme(n.right) and fraction(n.left)))
        if isinstance(n, ast.Call):
            if _identifiant(n.func) == "TauxDeCroissance":
                return any(composee(a) for a in [*n.args, *(k.value for k in n.keywords)])
            return (_identifiant(n.func) in {"pow", "power", "float_power"} and len(n.args) >= 2
                    and fraction(n.args[1]) and composee(n.args[0]))
        return False

    trouvees = [n for n in ast.walk(arbre) if suspecte(n)]
    if not trouvees:
        return []
    parents = {id(enfant): noeud for noeud in ast.walk(arbre) for enfant in ast.iter_child_nodes(noeud)}
    return [(_qualifie(n, parents), n.lineno, ast.unparse(n)) for n in trouvees]


@pytest.fixture(scope="module")
def releve_des_tests():
    """(fichier relatif à `tests/`, fonction qualifiée, ligne, forme) de chaque composition suspecte de `tests/`."""
    dossier = RACINE / "tests"
    return [(chemin.relative_to(dossier).as_posix(), *s) for chemin in sorted(dossier.rglob("*.py"))
            for s in _compositions_suspectes(chemin.read_text(encoding="utf-8"))]


def test_aucune_ancienne_forme_dans_tests_hors_des_oracles_independants(releve_des_tests):
    """Critère 1 de #284 : dans `tests/`, un taux composé n'est converti au pas que par un oracle déclaré."""
    suspectes = [s for s in releve_des_tests if s[:2] not in ORACLES_INDEPENDANTS]
    assert not suspectes, suspectes


def test_chaque_oracle_independant_sert(releve_des_tests):
    assert set(ORACLES_INDEPENDANTS) <= {s[:2] for s in releve_des_tests}


# Formes d'avant l'alignement des cinq sites de #284 (`8404907`), réduites à leur fragment, puis écritures
# équivalentes : toutes doivent être vues.
ANCIENNES_FORMES = {
    "invariants/socle_partiel.py": (
        "def sentier(par, pi):\n    n = par.n_a\n    return {'s': ((1 + par.g_pr) * (1 + pi)) ** (1 / n)}\n", 1),
    "unitaires/test_investissement.py": (
        "def facteurs(pi, n_a, g_pr, g_N):\n    g = (1 + g_pr) * (1 + g_N) - 1\n"
        "    return (1 + g) ** (1 / n_a), (1 + pi) ** (1 / n_a) - 1, ((1 + g) * (1 + pi)) ** (1 / n_a)\n", 2),
    "unitaires/test_menages.py": (
        "def f(pi, n_a, g_pr, g_N):\n    return ((1 + g_pr) * (1 + g_N) * (1 + pi)) ** (1 / n_a)\n", 1),
    "invariants/test_menages.py": (
        "def f(pi, g, pi_cible):\n    realise = ((1 + g) * (1 + pi)) ** (1 / N_A)\n"
        "    return realise, ((1 + g) * (1 + pi_cible)) ** (1 / N_A)\n", 2),
    "unitaires/test_production.py": (
        "G = ((1.0 + TABLE.g_pr.valeur) * (1.0 + P.travail.g_N.valeur) - 1.0)\n"
        "FACTEUR_G = facteur_par_pas(TauxDeCroissance(G))\n", 1),
    "exposant littéral": ("x = ((1 + g) * (1 + pi)) ** (1 / 12)\n", 1),
    "exposant par.n_a": ("x = ((1 + g) * (1 + pi)) ** (1.0 / par.n_a)\n", 1),
    "alias de l'exposant": ("inv = 1 / N_A\nx = ((1 + g) * (1 + pi)) ** inv\n", 1),
    "noms en chaîne": ("h = g\ng = (1 + a) * (1 + b) - 1\nx = (1 + h) ** (1 / 12)\n", 1),
    "affectation multiple": ("g, u = (1 + a) * (1 + b) - 1, 0\nx = (1 + g) ** (1 / 12)\n", 1),
    "pow": ("x = math.pow((1 + g) * (1 + pi), 1 / N_A)\n", 1),
    "logarithme divisé": ("x = math.exp(math.log((1 + g) * (1 + pi)) / N_A)\n", 1),
    "logarithme multiplié": ("g = (1 + a) * (1 + b) - 1\nx = math.exp(1 / 12 * math.log1p(g))\n", 1),
    "taux typé direct": ("x = facteur_par_pas(TauxDeCroissance((1 + a) * (1 + b) - 1))\n", 1),
}


@pytest.mark.parametrize("forme", ANCIENNES_FORMES)
def test_le_controle_voit_chaque_ancienne_forme(forme):
    """Discriminance du critère 1 : le contrôle échoue sur chacune des formes d'avant l'alignement."""
    source, nombre = ANCIENNES_FORMES[forme]
    assert len(_compositions_suspectes(source)) == nombre


def test_le_controle_ne_signale_pas_les_formes_du_moteur():
    """Produit de facteurs, facteur élémentaire, taux nominal annuel et puissance entière d'un facteur par pas ;
    les deux faux positifs écartés par `macro` (#284) sont lus dans leur fichier."""
    for source in ("x = (1 + g_pr) ** (1 / n) * (1 + pi) ** (1 / n)\n",
                   "x = facteur_par_pas(TauxDeCroissance(g_pr)) * facteur_par_pas(TauxDeCroissance(pi))\n",
                   "i = (1 + r) * (1 + pi) - 1\ni_pas = i / n_a\n",
                   "g = 1.02 ** (1.0 / 12.0)\nprix = [g ** k for k in range(13)]\n"):
        assert _compositions_suspectes(source) == [], source
    for fichier in ("unitaires/test_ratio_de_sacrifice.py", "invariants/generateur_j2.py"):
        assert _compositions_suspectes((RACINE / "tests" / fichier).read_text(encoding="utf-8")) == [], fichier


DELTA_ESPION = 1e-6  # marque relative portée par l'espion sur un facteur des appels à π explicite

# Facteurs de l'appel à π explicite que lit chaque pas (sites B et C) : « gam » (Γ^e = 1 + γ^e, H2 et H4),
# « pis » (π^{*,pas}, H3 et, au socle, S4, E1, E8, E12, F2). La lecture « cible » n'en lit aucun.
LUS_DES_CARTES = {
    ("menages", "cible"): frozenset(),
    ("menages", "a"): frozenset({"gam"}),
    ("menages", "a_entretien"): frozenset({"gam"}),
    ("menages", "hs_glissement"): frozenset({"gam", "pis"}),
    ("menages", "hs_glissement_pas"): frozenset({"pis"}),
    ("socle", None): frozenset({"gam", "pis"}),
}


@pytest.mark.parametrize("marque", ["gam", "pis"])
@pytest.mark.parametrize(("carte", "lecture"), list(LUS_DES_CARTES),
                         ids=[f"{c}-{l}" if l else c for c, l in LUS_DES_CARTES])
def test_gamma_e_des_cartes_lu_sur_cadre(mq, monkeypatch, carte, lecture, marque):
    """Sites B et C : `carte_menages` (cinq lectures) et `carte_socle` appellent `_cadre` avec π lu (π_lu) ou
    la cible d'ouverture (π_c), et chaque facteur qu'ils lisent en vient : un espion marque, seul, Γ̄ et γ̄
    (« gam ») ou π^{*,pas} (« pis ») de ces appels, et la sortie du pas change si et seulement si la lecture lit
    ce facteur (`LUS_DES_CARTES`). Une réécriture d'un facteur hors de `_cadre`, quelle que soit sa forme
    (exposant littéral compris, constat m2 de la revue finale), laisse la sortie intacte sous sa marque."""
    if carte == "menages":
        c = mq.carte_menages(lecture=lecture)
        x = c.x0.copy()
        i = c.noms.index("lnP_1")
        x[i] += 1e-3  # glissement distinct de la cible
        n = 12
        pi = mq.BASE.pi_cible
        pi_m = math.exp(x[i] - x[i + n]) - 1
        attendu = [pi + 1.0 * (pi_m - pi)]  # π_lu, h = 1
    else:
        c = mq.carte_socle(mq.BASE)
        x = c.x0.copy()
        attendu = [mq.BASE.pi_cible]  # π_c, cible d'ouverture
    sans = np.asarray(c.pas(x), dtype=float)
    reel = mq._cadre
    appels = []

    def espion(par, n_a=None, pi=None):
        resultat = dict(reel(par, n_a, pi))
        if pi is not None:
            appels.append(pi)
            if marque == "gam":
                resultat["Gam"] *= 1 + DELTA_ESPION
                resultat["gam"] = resultat["Gam"] - 1
            else:
                resultat["pis"] *= 1 + DELTA_ESPION
        return resultat

    monkeypatch.setattr(mq, "_cadre", espion)
    avec = np.asarray(c.pas(x), dtype=float)
    assert appels == attendu
    assert bool(np.any(avec != sans)) == (marque in LUS_DES_CARTES[carte, lecture])


@pytest.mark.parametrize("marque", [0, 1, 2], ids=["Gr", "Pp", "Gam"])
def test_pas_de_la_contre_epreuve_lit_facteurs_cadre(ce, monkeypatch, marque):
    """Site F : `pas` appelle `facteurs_cadre` une fois, à la cible d'ouverture, et lit G_r, Π_p (π^{*,pas}) et
    Γ^e de son retour : un espion marque, seul, l'un des trois facteurs, et la sortie du pas change. Une
    réécriture d'un facteur après l'appel, quelle que soit sa forme (exposant littéral compris, constat m3 de la
    revue finale), laisse la sortie intacte sous sa marque."""
    par = ce.Parametres()
    o = ce.ouverture_resolue(par)
    cfg = ce.Config()
    sans = ce.pas(o, par, cfg)
    reel = ce.facteurs_cadre
    appels = []

    def espion(p, pi):
        appels.append(pi)
        f = list(reel(p, pi))
        f[marque] *= 1 + DELTA_ESPION
        return tuple(f)

    monkeypatch.setattr(ce, "facteurs_cadre", espion)
    avec = ce.pas(o, par, cfg)
    assert appels == [o["pi_cible"]]
    assert avec.keys() == sans.keys()
    assert any(avec[k] != sans[k] for k in sans)


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_exemption_facteur_restitue_bornee(es, pi):
    """Point 4 : à g_N = 0,001, l'écart relatif de `facteur_restitue` à n Γ̄ / Σ_{u<n} Γ̄^{−u} est ≤ 1e−14."""
    f = facteurs(N_A, G_PR, G_N, pi)
    x_stock = (1 + f.g) * (1 + pi) - 1
    forme_gamma = N_A * f.Gam / sum(f.Gam ** (-u) for u in range(N_A))
    assert abs(es.facteur_restitue(N_A, x_stock) - forme_gamma) <= TOL_EXEMPTION * forme_gamma


@pytest.mark.parametrize(("ident", "forme"), [
    ("Gamma", "Γ̄ = G_r · (1 + π̄)^{1/n_a}, G_r = (1 + g_pr)^{1/n_a} (1 + g_N)^{1/n_a}"),
    ("hausse_salaire_pas", "(1 + g_pr)^{1/n_a} (1 + π̄)^{1/n_a} − 1"),
])
def test_libelles_publies_dans_la_forme_du_calcul(es, ident, forme):
    """Le libellé de Γ̄ et celui de la hausse du salaire décrivent la composition calculée (P88), pas
    [(1 + g)(1 + π̄)]^{1/n_a} ni [(1 + g_pr)(1 + π̄)]^{1/n_a}."""
    (definition,) = [g.definition for g in es.GRANDEURS if g.ident == ident]
    assert forme in definition
    assert ")(1 + π̄)]^{1/n_a}" not in definition

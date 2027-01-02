"""Cible en vigueur π* et facteur de croissance nominale attendue Γ^e (issue #61, rang 3 de J3-c).

Contrat : ADR 0010, point 4 (M30) ; ADR 0013, annotation du 14/11/2026, points 3,
4 et 7 (P88, P96). Critères de #61, écrits avant l'essai (feuille de route § 1) :
Γ^e = [(1 + g)(1 + π*)]^{1/n_a} par appel direct à 1e−15 relatif, calculé une
seule fois en phase 0, après g ; forme exécutée `facteur_g` · f(π*), π*_t lue à
l'ouverture. Chaque test appelle directement les grandeurs d'ouverture ; l'appel unique
par pas, en phase 0, est éprouvé avec l'ordonnanceur d'essai
(`test_moteur_ordonnanceur.py`, `test_gamma_e_calcule_une_seule_fois_par_pas_en_phase_0`).
S'y ajoute `facteur_pi_etoile` = f(π*_t), converti une fois par pas (#159 ; ADR 0014,
annotation du 22/12/2026, points 1 et 2) : égalité au bit à l'ancienne composition et
absence de lecteur parmi les blocs ; le décompte est dans `test_moteur_ordonnanceur.py`
(`test_facteur_de_la_cible_converti_une_seule_fois_par_pas`).
"""

import dataclasses
import importlib
import inspect
import itertools
import pkgutil

import pytest

from nations import blocs
from nations.moteur.conversions import facteur_par_pas
from nations.moteur.ouverture import GRANDEURS_OUVERTURE
from nations.moteur.parametres import TauxDeCroissance, varier
from nations.moteur.parametres.cadre import PAS_PAR_AN
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE

N_A = PAS_PAR_AN.valeur
SEUIL_DIRECT = 1e-15  # critère de #61, relatif


def grandeurs(pi_etoile, g_pr=0.02, g_n=0.0):
    """Grandeurs d'ouverture calculées dans l'ordre de `GRANDEURS_OUVERTURE`, état d'ouverture
    réduit à t, π*_t, i_L et i_D, tables de référence variées en g_pr et g_N."""
    p = PARAMETRES_DE_REFERENCE
    ensemble = dataclasses.replace(p, production=varier(p.production, g_pr=g_pr),
                                   travail=varier(p.travail, g_N=g_n))

    class Ouverture:
        t = 0
        i_L = 0.05
        i_D = 0.02

    Ouverture.pi_etoile = pi_etoile
    valeurs = {}
    for g in GRANDEURS_OUVERTURE:
        valeurs[g.nom] = g.fonction(Ouverture(), ensemble, valeurs)
    return valeurs


GRILLE = list(itertools.product((0.0, 0.02, 0.03, -0.01), (0.0, 0.001, 0.005),
                                (0.0, 0.02, 0.10, -0.02, 0.5)))


@pytest.mark.parametrize("g_pr, g_n, pi", GRILLE)
def test_gamma_e_egal_a_la_forme_directe(g_pr, g_n, pi):
    """Γ^e = [(1 + g)(1 + π*)]^{1/n_a} à 1e−15 relatif (critère de #61), g = (1 + g_pr)(1 + g_N)
    − 1 ; forme exécutée `facteur_g` · f(π*) au bit ; γ^e = Γ^e − 1 et π^{∗,pas} = f(π*) − 1 au
    bit."""
    v = grandeurs(pi, g_pr, g_n)
    g = (1.0 + g_pr) * (1.0 + g_n) - 1.0  # g n'est plus publiée (#144, point 3)
    # Oracle indépendant (#284) : forme directe écrite au critère de #61 ; écart relatif mesuré
    # ≤ 4,5e−16, seuil 1e−15.
    direct = ((1.0 + g) * (1.0 + pi)) ** (1.0 / N_A)
    assert abs(v["Gamma_e"] / direct - 1.0) <= SEUIL_DIRECT
    f_cible = facteur_par_pas(TauxDeCroissance(pi))
    assert v["Gamma_e"].hex() == (v["facteur_g"] * f_cible).hex()
    assert v["gamma_e"] == v["Gamma_e"] - 1.0
    assert v["pi_etoile_pas"] == f_cible - 1.0


def test_gamma_e_apres_g_et_facteur_g_dans_l_ordre_de_l_annotation():
    """Point 7 : `facteur_g`, puis `facteur_pi_etoile` (#159 ; ADR 0014, annotation du
    22/12/2026, point 1), `pi_etoile_pas`, `Gamma_e`, `gamma_e`, chacun une seule fois
    dans `GRANDEURS_OUVERTURE` (grandeurs de la phase 0, C3) ; `facteur_g_pr` et `facteur_g_N`
    avant `facteur_g`, `delta_pas` après (#144, point 2) ; `g` retirée (#144, point 3) ;
    `i_L_pas` et `i_D_pas`, étrangères à Γ^e, à la suite (#161), puis `b_bar` (#338)."""
    noms = [g.nom for g in GRANDEURS_OUVERTURE]
    assert noms[3:] == ["facteur_g_pr", "facteur_g_N", "facteur_g", "delta_pas",
                        "facteur_pi_etoile", "pi_etoile_pas", "Gamma_e", "gamma_e",
                        "i_L_pas", "i_D_pas", "b_bar"]
    assert len(noms) == len(set(noms))


@pytest.mark.parametrize("g_n", [0.0, 0.001, 0.005])
@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_grandeurs_de_la_cible_egales_au_bit_a_l_ancienne_composition(pi, g_n):
    """#159 : `pi_etoile_pas`, `Gamma_e` et `gamma_e` égales en `float.hex` à la composition
    d'avant #159, où chacune des deux premières convertissait π*_t pour elle-même."""
    v = grandeurs(pi, g_n=g_n)
    gamma_e = v["facteur_g"] * facteur_par_pas(TauxDeCroissance(pi))
    ancienne = {"pi_etoile_pas": facteur_par_pas(TauxDeCroissance(pi)) - 1.0,
                "Gamma_e": gamma_e, "gamma_e": gamma_e - 1.0}
    assert {nom: v[nom].hex() for nom in ancienne} == {n: x.hex() for n, x in ancienne.items()}
    assert v["facteur_pi_etoile"].hex() == facteur_par_pas(TauxDeCroissance(pi)).hex()


def test_aucun_siege_de_bloc_ne_declare_le_facteur_de_la_cible():
    """#159 (ADR 0014, annotation du 22/12/2026, point 2) : `facteur_pi_etoile` n'a de lecteurs
    que dans le moteur ; aucun des huit blocs ne la déclare, à aucun siège."""
    lus = {}
    for module in pkgutil.iter_modules(blocs.__path__):
        for _, classe in inspect.getmembers(importlib.import_module(
                f"{blocs.__name__}.{module.name}"), inspect.isclass):
            if hasattr(classe, "declaration"):
                lus[classe.declaration.radical] = {
                    lu.nom for siege in classe.declaration.sieges for lu in siege.lit}
    assert len(lus) == 8
    assert "pi_etoile_pas" in set().union(*lus.values())  # le relevé voit les lectures du moteur
    assert not [radical for radical, noms in lus.items() if "facteur_pi_etoile" in noms]


def test_gamma_e_lit_la_cible_en_vigueur_non_le_parametre():
    """ADR 0010 (M30) : Γ^e lit π*_t de l'état d'ouverture (`pi_etoile`), non le paramètre de
    la table du bloc 8 (qui n'en est que la valeur initiale) ; la table n'est pas lue."""
    p = PARAMETRES_DE_REFERENCE
    assert p.banque_centrale.pi_etoile.valeur == 0.02
    v = grandeurs(0.10)
    assert v["Gamma_e"] == v["facteur_g"] * facteur_par_pas(TauxDeCroissance(0.10))
    assert v["Gamma_e"] != v["facteur_g"] * facteur_par_pas(p.banque_centrale.pi_etoile)


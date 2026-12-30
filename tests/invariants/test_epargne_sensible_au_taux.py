"""Épargne des ménages sensible au taux réel des dépôts, sur le socle complet (#340 ; décision M54 ; ADR 0014,
annotation du 30/12/2026 (rang 3) ; ADR 0022, points 21 à 23).

Banc : `nations.assemblage.socle`, état initial de `scenarios.initial` aux tables de référence. Les essais sous écart
de taux partent d'un état initial choisi, jamais d'une retouche entre deux pas (ADR 0022, points 9 et 10) : r̂*_0 un
point au-dessus de r̄, ou π*_0 un point sous la cible de la norme. Chacun a son témoin, à η_D = 0 ou sans écart, et
échoue si l'écart de taux n'a pas eu lieu. Les propriétés à une fonction près (H4, ϱ_D, table) sont dans
`tests/unitaires/test_menages.py`, l'arrivée ν_H e^{η_D x} dans `tests/unitaires/test_scenarios_stationnaire.py`,
S1 à η_D = 1,25 et 5 dans `test_stabilite_lineaire.py`, le banc de #247 dans `test_echelle_effondree.py`.
"""

import dataclasses

import pytest

from nations.assemblage import socle as assemblage
from nations.etat import schema
from nations.etat.sauvegarde import charger, sauvegarder
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.observation.observateur import FinDePas, ObservateurNul
from nations.scenarios import initial

POINTS_PI = (0.0, 0.02, 0.10)
POINT = 0.01  # par an


class _Releve:
    """États de fin de pas et variables du pas."""

    def __init__(self):
        self.etats, self.variables = [], []

    def relever(self, evenement):
        if type(evenement) is FinDePas:
            self.etats.append(evenement.etat)
            self.variables.append(dict(evenement.variables_du_pas))


def _depart(pi, eta_D=PARAMETRES_DE_REFERENCE.menages.eta_D):
    """État initial résolu et tables alignées à π*, η_D donné."""
    p = PARAMETRES_DE_REFERENCE
    tables = dataclasses.replace(p, banque_centrale=varier(p.banque_centrale, pi_etoile=pi),
                                 menages=varier(p.menages, eta_D=eta_D))
    return initial.etat_initial(tables, initial.NORMALISATION_DE_REFERENCE, identifiant="A", graine=0)


def _derouler(depart, nb_pas, **champs):
    """Relevé de `nb_pas` pas depuis l'état de `depart`, champs de l'état initial remplacés."""
    releve = _Releve()
    assemblage.derouler(dataclasses.replace(depart.etat, **champs), nb_pas, assemblage.assembler(depart.parametres),
                        releve)
    return releve


@pytest.mark.parametrize("pi", POINTS_PI)
def test_etat_de_reference_sans_effet_de_eta_D(pi):
    """Critère 1 : l'état initial ne dépend pas de η_D (au bit, ϱ̄_D compris), et, sans choc, 720 pas à η_D = 2,5 et 0
    rendent les mêmes états à 1e−12 en relatif de l'échelle de chaque champ (|x| à l'ouverture, plancher 0,01 pour
    un taux, le capital pour un montant). ϱ_D reste à sa norme. Mutation : norme prise à une autre date que le pas 0."""
    a, b = _depart(pi), _depart(pi, 0.0)
    assert a.etat == b.etat
    ra, rb = _derouler(a, 720), _derouler(b, 720)
    monetaires = {v.nom for v in schema.VARIABLES if v.unite == "u.m."}
    for ea, eb, va in zip(ra.etats, rb.etats, ra.variables, strict=True):
        assert abs(va["varrho_D"] - ea.varrho_bar_D) <= 1e-13
        for v in schema.VARIABLES:
            if v.type is float:
                x, y = getattr(ea, v.nom), getattr(eb, v.nom)
                echelle = max(abs(y), ea.K if v.nom in monetaires else 0.01)
                assert abs(x - y) <= 1e-12 * echelle, (ea.t, v.nom, x, y)


def test_une_hausse_du_taux_reduit_la_consommation():
    """M54 : r̂*_0 un point au-dessus de r̄, π* = 2 %. Sous η_D = 2,5, la consommation en volume cumulée des tours 1 à 12
    baisse, d'au moins 0,1 % ; à η_D = 0, elle ne baisse pas de 0,1 % (canal rentier). Le taux monte bien d'environ un
    point au tour 1 dans les deux cas. Mutation : signe de l'exposant de H4."""
    ecarts = {}
    for eta_D in (2.5, 0.0):
        depart = _depart(0.02, eta_D)
        controle = _derouler(depart, 12)
        choc = _derouler(depart, 12, r_hat_etoile=depart.etat.r_hat_etoile + POINT)
        hausse = choc.variables[0]["i_CB"] - controle.variables[0]["i_CB"]
        assert hausse == pytest.approx(1.02 * POINT, rel=1e-9)
        ecarts[eta_D] = 100 * (sum(v["C_vol"] for v in choc.variables)
                               / sum(v["C_vol"] for v in controle.variables) - 1)
    assert ecarts[2.5] < -0.1 < ecarts[0.0], ecarts


def test_norme_figee_sous_une_autre_cible_et_un_autre_taux():
    """Condition de `monnaie` (instabilité 13) : ϱ̄_D garde au bit sa valeur initiale sur 120 pas, sous une cible d'un
    point plus basse et un taux neutre d'un point plus haut, alors que ϱ_D s'en écarte de plus d'un demi-point ; ϱ_D est
    lu sur la cible, non sur l'inflation. Mutations : norme recalculée au pas ; ϱ_D déflaté par π^e."""
    depart = _depart(0.02)
    releve = _derouler(depart, 120, pi_etoile=0.02 - POINT, r_hat_etoile=depart.etat.r_hat_etoile + POINT)
    assert {e.varrho_bar_D for e in releve.etats} == {depart.etat.varrho_bar_D}
    ecarts = [v["varrho_D"] - depart.etat.varrho_bar_D for v in releve.variables]
    assert max(map(abs, ecarts)) > 0.005
    for avant, v in zip(releve.etats, releve.variables[1:]):
        assert v["varrho_D"] == (1.0 + avant.i_D) / (1.0 + avant.pi_etoile) - 1.0


def test_reprise_identique_hors_de_la_norme():
    """Critère 13 : sauvegarde au pas 7 d'une trajectoire hors de la norme (x ≠ 0), rechargée ; les 53 pas suivants sont
    identiques, sauvegardes à l'octet. La norme est dans la sauvegarde : l'y remplacer par ϱ_D du moment change la suite.
    Mutation : ϱ̄_D non recopiée, ou recalculée à la reprise."""
    depart = _depart(0.02)
    ordonnanceur = assemblage.assembler(depart.parametres)
    etat = dataclasses.replace(depart.etat, r_hat_etoile=depart.etat.r_hat_etoile + POINT)
    au_pas_7 = assemblage.derouler(etat, 7, ordonnanceur, ObservateurNul())
    document = sauvegarder((au_pas_7,))
    assert b'"varrho_bar_D"' in document
    (repris,) = charger(document)
    assert repris == au_pas_7 and repris.varrho_bar_D == depart.etat.varrho_bar_D
    fin = assemblage.derouler(au_pas_7, 53, ordonnanceur, ObservateurNul())
    assert sauvegarder((assemblage.derouler(repris, 53, ordonnanceur, ObservateurNul()),)) == sauvegarder((fin,))
    varrho_D = (1.0 + repris.i_D) / (1.0 + repris.pi_etoile) - 1.0
    assert abs(varrho_D - repris.varrho_bar_D) > 1e-3
    autre = dataclasses.replace(repris, varrho_bar_D=varrho_D)
    assert assemblage.derouler(autre, 53, ordonnanceur, ObservateurNul()) != fin

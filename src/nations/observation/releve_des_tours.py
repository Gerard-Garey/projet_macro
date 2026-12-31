"""Relevé des tours d'une trajectoire, matière de la comparaison appariée (#155).

`ReleveDesTours` est un observateur (ADR 0014, E1) : il garde, pour chaque pas clos et hors de
l'état, les valeurs que le moteur lui donne, sans en calculer aucune : l'état d'ouverture et l'état
de clôture, les variables du pas, et le montant exécuté de chaque terme des lignes de résultat du
catalogue (1 à 16), en u.m. par pas. Aucun effet sur la trajectoire. Un pas arrêté avant sa fin
n'est pas relevé.

Le tour n est le pas n − 1. Le registre des prix de l'état porte n_a + 1 niveaux
(`schema.NIVEAUX_DU_REGISTRE`) : le nombre de tours par an se lit là, la couche n'important pas les
paramètres du moteur.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from nations.etat.schema import NIVEAUX_DU_REGISTRE, EtatPays
from nations.noyau import catalogue as cat
from nations.noyau.grand_livre import ClotureDePhase
from nations.observation.observateur import Evenement, FinDePas

TOURS_PAR_AN = NIVEAUX_DU_REGISTRE - 1

_LIGNES_DE_RESULTAT = frozenset(ligne.identifiant for ligne in cat.LIGNES if ligne.resultat)


@dataclass(frozen=True, slots=True)
class Tour:
    """Un tour clos.

    - `ouverture`, `cloture` : états d'ouverture des pas t et t + 1 ;
    - `variables` : variables du pas, sous leur nom du moteur ;
    - `flux` : montant exécuté par terme des lignes 1 à 16, sous son nom du catalogue, u.m. par pas.
    """

    ouverture: EtatPays
    cloture: EtatPays
    variables: Mapping[str, object]
    flux: Mapping[str, float]


class ReleveDesTours:
    """Observateur qui garde un `Tour` par pas clos ; construit sur l'état d'ouverture du premier."""

    __slots__ = ("_flux", "_ouverture", "_tours")

    def __init__(self, etat: EtatPays) -> None:
        self._ouverture = etat
        self._flux: dict[str, float] = {}
        self._tours: list[Tour] = []

    def relever(self, evenement: Evenement) -> None:
        if type(evenement) is ClotureDePhase:
            for ligne, termes in evenement.montants:
                if ligne in _LIGNES_DE_RESULTAT:
                    self._flux.update(termes)
        elif type(evenement) is FinDePas:
            self._tours.append(Tour(self._ouverture, evenement.etat,
                                    MappingProxyType(dict(evenement.variables_du_pas)),
                                    MappingProxyType(self._flux)))
            self._ouverture, self._flux = evenement.etat, {}

    def tours(self) -> tuple[Tour, ...]:
        """Tours clos, dans l'ordre."""
        return tuple(self._tours)

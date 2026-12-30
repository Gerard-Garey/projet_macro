"""Socle complet : les huit blocs réels, leurs entrées du tour et la boucle des pas.

Contrat : ADR 0022, section A, points 1 à 6. Ce module compose, il ne calcule
rien : aucune équation, donc aucune balise de concordance. Le contrôle des
déclarations reste celui de `nations.moteur.ordonnanceur.assembler`.
"""

from __future__ import annotations

from collections.abc import Callable

from nations.blocs.banque import Banque
from nations.blocs.banque_centrale import BanqueCentrale
from nations.blocs.finances_publiques import FinancesPubliques
from nations.blocs.investissement import Investissement
from nations.blocs.menages import Menages
from nations.blocs.prix import Prix
from nations.blocs.production import Production
from nations.blocs.travail import Travail
from nations.moteur import ordonnanceur as ordo
from nations.moteur.ordonnanceur import DeclarationDesEntrees, EntreesDuTour, Ordonnanceur
from nations.moteur.parametres.ensemble import EnsembleDesParametres
from nations.moteur.phases import PHASES

# Entrées du tour du socle (B3, B5 ; ADR 0012, B5, phase 0) : la part refusée de la hausse de
# crédit demandée ς_{L,t}, entrée de scénario publiée en phase 0 et lue par F1 du bloc 6
# (#67 ; `sec:investissement-financement`, `sec:banque-offre`), nulle hors scénario de refus
# (C31) ; la part non souscrite du reliquat de l'émission ς_{B,t}, lue par E11 du bloc 9
# (#132 ; `sec:banque-placement`), nulle hors scénario de placement raté ; aucun levier.
ENTREES_DU_SOCLE = DeclarationDesEntrees(("varsigma_L", "varsigma_B"), ())


def entrees_du_tour(varsigma_L: float = 0.0, varsigma_B: float = 0.0) -> EntreesDuTour:
    """Entrées d'un pas du socle : ς_{L,t} et ς_{B,t} (`float`), nulles hors scénario."""
    return EntreesDuTour((("varsigma_L", float(varsigma_L)), ("varsigma_B", float(varsigma_B))),
                         ())


ENTREES_SANS_SCENARIO = entrees_du_tour()


def blocs_du_socle_complet() -> tuple[object, ...]:
    """Les huit blocs réels du socle complet (blocs 2 à 9), instances neuves, dans l'ordre des
    radicaux (`nations.moteur.phases.RADICAUX_DES_BLOCS`)."""
    return (Production(), Travail(), Prix(), Menages(), Investissement(), Banque(),
            BanqueCentrale(), FinancesPubliques())


def assembler(parametres: EnsembleDesParametres) -> Ordonnanceur:
    """Ordonnanceur du socle complet aux tables `parametres`."""
    return ordo.assembler(PHASES, blocs_du_socle_complet(), parametres, ENTREES_DU_SOCLE)


# `etat` et `observateur` ne sont pas annotés : la couche n'importe ni `etat` ni `observation`
# (ADR 0022, points 2 et 25, C4).
def derouler(etat, nb_pas: int, ordonnanceur: Ordonnanceur, observateur,
             programme: Callable[[int], EntreesDuTour] | None = None):
    """Déroule `nb_pas` pas depuis `etat` (`EtatPays`) sous `observateur` et rend l'état
    d'ouverture du pas suivant (`EtatPays`).

    `programme` : pas d'ouverture t → entrées du tour, complètes ; `ENTREES_SANS_SCENARIO` à
    chaque pas par défaut. Aucun arrêt du noyau ou du moteur n'est rattrapé."""
    for _ in range(nb_pas):
        entrees = ENTREES_SANS_SCENARIO if programme is None else programme(etat.t)
        etat = ordo.executer_pas(etat, entrees, ordonnanceur, observateur)
    return etat

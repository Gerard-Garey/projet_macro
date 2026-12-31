"""Socle complet : les huit blocs réels, leurs entrées du tour et la boucle des pas.

Contrat : ADR 0022, points 1 à 7 et 14. Ce module compose, il ne calcule
rien : aucune équation, donc aucune balise de concordance. Le contrôle des
déclarations reste celui de `nations.moteur.ordonnanceur.assembler`. La prescription
de taux lue avant le pas est l'équation BC1 du bloc 8, appelée, non récrite.
"""

from __future__ import annotations

from collections.abc import Callable

from nations.blocs.banque import Banque
from nations.blocs.banque_centrale import BanqueCentrale, taux_indique_par_la_regle
from nations.blocs.finances_publiques import FinancesPubliques
from nations.blocs.investissement import Investissement
from nations.blocs.menages import Menages
from nations.blocs.prix import Prix
from nations.blocs.production import Production
from nations.blocs.travail import Travail
from nations.leviers.catalogue import ECART_TAUX
from nations.moteur import ordonnanceur as ordo
from nations.moteur import registre
from nations.moteur.ordonnanceur import DeclarationDesEntrees, EntreesDuTour, Ordonnanceur
from nations.moteur.parametres.ensemble import EnsembleDesParametres
from nations.moteur.phases import PHASES

# Entrées du tour du socle (B3, B5 ; ADR 0012, B5, phase 0) : la part refusée de la hausse de
# crédit demandée ς_{L,t}, entrée de scénario publiée en phase 0 et lue par F1 du bloc 6
# (#67 ; `sec:investissement-financement`, `sec:banque-offre`), nulle hors scénario de refus
# (C31) ; la part non souscrite du reliquat de l'émission ς_{B,t}, lue par E11 du bloc 9
# (#132 ; `sec:banque-placement`), nulle hors scénario de placement raté. Un levier du joueur :
# l'écart du taux directeur à la prescription, publié en phase 1 et lu par BC1 du bloc 8 (M56).
ENTREES_DU_SOCLE = DeclarationDesEntrees(("varsigma_L", "varsigma_B"), (ECART_TAUX.nom,))


def entrees_du_tour(varsigma_L: float = 0.0, varsigma_B: float = 0.0,
                    ecart_taux: float = ECART_TAUX.neutre) -> EntreesDuTour:
    """Entrées d'un pas du socle : ς_{L,t} et ς_{B,t} (`float`), nulles hors scénario ; écart de
    taux (par an, taux de flux), neutre par défaut, sans borne de saisie : les ordres d'un joueur
    passent par `nations.leviers.journal.entrees_du_pas`."""
    return EntreesDuTour((("varsigma_L", float(varsigma_L)), ("varsigma_B", float(varsigma_B))),
                         ((ECART_TAUX.nom, float(ecart_taux)),))


# Ni scénario, ni décision du joueur : chaque levier à sa valeur neutre.
ENTREES_SANS_SCENARIO = entrees_du_tour()


def blocs_du_socle_complet() -> tuple[object, ...]:
    """Les huit blocs réels du socle complet (blocs 2 à 9), instances neuves, dans l'ordre des
    radicaux (`nations.moteur.phases.RADICAUX_DES_BLOCS`)."""
    return (Production(), Travail(), Prix(), Menages(), Investissement(), Banque(),
            BanqueCentrale(), FinancesPubliques())


def assembler(parametres: EnsembleDesParametres) -> Ordonnanceur:
    """Ordonnanceur du socle complet aux tables `parametres`."""
    return ordo.assembler(PHASES, blocs_du_socle_complet(), parametres, ENTREES_DU_SOCLE)


# `etat` et `observateur`, ici et dans `derouler`, ne sont pas annotés : la couche n'importe ni
# `etat` ni `observation` (ADR 0022, points 2 et 25, C4).
def prescription_du_tour(etat, parametres: EnsembleDesParametres) -> float:
    """i^règle du pas qui s'ouvre sur `etat` (`EtatPays`), par an, taux de flux, avant toute décision
    du joueur et sans exécuter le pas (ADR 0022, points 1 et 7).

    BC1 ne lit que l'ouverture et les tables : la valeur est, au bit, le `i_regle` que ce pas
    calculera aux mêmes tables, quel que soit l'écart. Un glissement que le pas refuserait
    (`Vue.glissement`) n'est pas refusé ici : le refus reste celui du pas."""
    return taux_indique_par_la_regle(etat.r_hat_etoile, etat.pi_etoile,
                                     registre.glissement(etat.registre_prix),
                                     parametres.banque_centrale.a_pi)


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

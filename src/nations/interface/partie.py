"""Saisie des ordres et trajectoires appariées : le même pays, avec et sans la décision.

Les ordres entrent tous au journal avant le mois 1, dans l'ordre des mois, par
`nations.leviers.saisie.saisir`, avec la prescription du mois 1, lue avant de jouer : elle décide d'un
refus au mois 1, d'une alerte au plus à un mois futur (P735, P747). Un refus (`RefusDeSaisie`) précède
toute simulation. Un arrêt du moteur ou du noyau (`ARRETS`) remonte à l'appelant : rien n'est rattrapé
pour continuer.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import partial

from nations.assemblage import socle
from nations.interface.journal import OrdreLu, pas_du_mois
from nations.leviers.catalogue import ECART_TAUX
from nations.leviers.journal import Journal, Ordre, en_place_depuis, entrees_du_pas
from nations.leviers.saisie import Alerte, saisir
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE, EnsembleDesParametres
from nations.observation.comparaison_appariee import DUREE, Comparaison, comparer
from nations.observation.releve_des_tours import ReleveDesTours, Tour
from nations.scenarios import initial

PAYS = "A"
GRAINE = 0


def depart(tables: EnsembleDesParametres = PARAMETRES_DE_REFERENCE) -> initial.EtatInitial:
    """État initial résolu aux tables reçues, et tables alignées."""
    return initial.etat_initial(tables, initial.NORMALISATION_DE_REFERENCE, identifiant=PAYS,
                                graine=GRAINE)


def saisir_les_ordres(ordres: tuple[OrdreLu, ...], pays: initial.EtatInitial,
                      ) -> tuple[Journal, tuple[Alerte, ...]]:
    """Journal des ordres et alertes de saisie, dans l'ordre des mois."""
    prescription = socle.prescription_du_tour(pays.etat, pays.parametres)
    journal, alertes = Journal(), []
    for ordre in ordres:
        saisie = saisir(journal, Ordre(pas_du_mois(ordre.mois), PAYS, ECART_TAUX.nom, ordre.ecart),
                        pas_courant=pays.etat.t, cible=pays.etat.pi_etoile, prescription=prescription)
        journal = saisie.journal
        alertes.extend(saisie.alertes)
    return journal, tuple(alertes)


def derouler(pays: initial.EtatInitial, journal: Journal, nb_mois: int = DUREE) -> tuple[Tour, ...]:
    """Joue `nb_mois` mois depuis `pays.etat` sous les ordres du journal."""
    releve = ReleveDesTours(pays.etat)
    socle.derouler(pays.etat, nb_mois, socle.assembler(pays.parametres), releve,
                   lambda t: entrees_du_pas(journal, PAYS, t, socle.ENTREES_DU_SOCLE))
    return releve.tours()


@dataclass(frozen=True, slots=True)
class Resultat:
    """Décision saisie et sa comparaison au même pays sans décision."""

    ordres: tuple[OrdreLu, ...]
    alertes: tuple[Alerte, ...]
    comparaison: Comparaison


def jouer(ordres: tuple[OrdreLu, ...],
          tables: EnsembleDesParametres = PARAMETRES_DE_REFERENCE) -> Resultat:
    """Saisit les ordres, joue les deux trajectoires et les compare."""
    pays = depart(tables)
    journal, alertes = saisir_les_ordres(ordres, pays)
    avec, sans = derouler(pays, journal), derouler(pays, Journal())
    depuis = tuple(en_place_depuis(journal, PAYS, ECART_TAUX.nom, t) for t in range(DUREE))
    fp, bc = pays.parametres.finances_publiques, pays.parametres.banque_centrale
    comparaison = comparer(
        avec, sans, depuis, partial(socle.prescription_du_tour, parametres=pays.parametres),
        phi=fp.phi, phi_b=fp.phi_b.valeur, a_I=bc.a_I.valeur)
    return Resultat(ordres, alertes, comparaison)

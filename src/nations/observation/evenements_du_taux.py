"""Événements de l'écart de taux au fil des tours, taux négatifs et plein emploi sous la décision : ce
que le joueur doit lire, et quand (#242, #223).

Fonctions pures de deux trajectoires appariées (`releve_des_tours.Tour`), avec et sans la décision.
Elles rendent des faits typés et datés, sans texte : la mise en phrases est à l'interface. Le tour n
est au rang n − 1.

Vocabulaire :
- **épisode** : suite de tours où l'écart est non nul et de même signe ;
- **taux de départ** : taux directeur du dernier tour sans écart avant l'épisode ; prescription du
  tour 1 si l'écart commence là. Un changement de signe direct ne le change pas : le taux du tour
  précédent porte déjà la décision ;
- **retrait** : baisse de la valeur absolue de l'écart à l'intérieur d'un épisode, retour final à la
  règle compris.

Unités : taux en % par an, écarts en points. Une comparaison se fait à `TOLERANCE` près, celle des
bornes de saisie : l'arrondi d'un calcul ne crée pas d'événement.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from nations.observation.releve_des_tours import TOURS_PAR_AN, Tour

TOLERANCE = 1e-12  # par an, en fraction

# Rebond annoncé quand les retraits des `FENETRE_DU_RETRAIT` derniers tours, tour courant compris,
# dépassent cette part du plus grand écart de l'épisode de plus d'un cran de saisie. Le conseil donné
# au joueur, un quart tous les six mois, ne la dépasse jamais : deux niveaux arrondis chacun au cran le
# plus proche, ou dans le même sens, s'écartent du quart exact d'un cran au plus.
FENETRE_DU_RETRAIT = 6
PART_DU_RETRAIT = 0.25
# Plus petit écart qu'un ordre peut porter : 0,01 point, deux décimales au plus
# (`nations.interface.journal`).
CRAN_DE_SAISIE = 1e-4  # par an, en fraction


@dataclass(frozen=True, slots=True)
class PriseDEffet:
    """L'écart change au tour `mois`."""

    mois: int
    ancien: float
    nouveau: float
    regle: float
    taux_avant: float  # tour précédent ; au tour 1, prescription du tour
    taux: float


@dataclass(frozen=True, slots=True)
class DebutDEpisode:
    mois: int
    hausse: bool


@dataclass(frozen=True, slots=True)
class RetraitRapide:
    """Retrait plus rapide que le conseil ; au plus un par épisode."""

    mois: int
    hausse: bool  # signe de l'écart retiré
    depart_depasse: bool  # prescription passée au-delà du taux de départ, à l'opposé de l'écart


@dataclass(frozen=True, slots=True)
class Rappel:
    """Écart en place depuis `duree` tours, multiple d'une année, tour courant compris."""

    mois: int
    duree: int
    premier: bool
    ecart: float
    regle: float
    taux: float
    taux_de_depart: float
    effet: float  # taux avec la décision, moins taux sans elle


@dataclass(frozen=True, slots=True)
class TauxNegatif:
    """Suite de tours à taux directeur négatif, de `mois` à `dernier`, datée de son premier tour ;
    `premiere` : première suite de ce taux dans la trajectoire."""

    mois: int
    dernier: int
    plus_bas: float
    mois_du_plus_bas: int
    premiere: bool


@dataclass(frozen=True, slots=True)
class TauxDesDepotsNegatif:
    """Suite de tours à taux des dépôts appliqué négatif, de `mois` à `dernier`, datée de son premier
    tour. Le taux appliqué est celui de l'ouverture du tour, i_D (B2, B4) : il suit d'un tour le taux
    directeur (P747). `premiere` : première suite de ce taux dans la trajectoire."""

    mois: int
    dernier: int
    plus_bas: float
    mois_du_plus_bas: int
    premiere: bool


@dataclass(frozen=True, slots=True)
class PleinEmploi:
    """Suite de tours à chômage exactement nul (N = N^pa), de `mois` à `dernier`, datée de son premier
    tour."""

    mois: int
    dernier: int


@dataclass(frozen=True, slots=True)
class FinAvecEcart:
    """Écart encore en place au dernier tour."""

    mois: int
    ecart: float


@dataclass(frozen=True, slots=True)
class Effacement:
    """Écart encore en place au dernier tour, sous une règle qui finit par le compenser.

    - `effet` : |taux avec − taux sans|, en points, ou `None` si la règle n'a encore rien compensé ;
    - `prix_par_point` : écart final du niveau des prix, en %, par point d'écart maintenu.
    """

    mois: int
    hausse: bool
    effet: float | None
    prix_par_point: float


EvenementDuTaux = (PriseDEffet | DebutDEpisode | RetraitRapide | Rappel | TauxNegatif
                   | TauxDesDepotsNegatif | PleinEmploi | FinAvecEcart | Effacement)
# Ordre des événements d'un même tour.
_ORDRE = (PriseDEffet, RetraitRapide, DebutDEpisode, Rappel, TauxNegatif, TauxDesDepotsNegatif,
          PleinEmploi, FinAvecEcart, Effacement)


def signe(ecart: float) -> int:
    """1 au-dessus de la règle, −1 au-dessous, 0 à la règle."""
    return 0 if abs(ecart) <= TOLERANCE else 1 if ecart > 0.0 else -1


def position_a_la_regle(ecart: float) -> tuple[int, float]:
    """`signe` de l'écart et sa taille, en points, sans signe."""
    return signe(ecart), 100.0 * abs(ecart)


def prix_par_point_maintenu(pi_etoile: float, a_I: float) -> float:
    """Écart final du niveau des prix, en valeur absolue, par point d'écart de taux maintenu sans
    fin : 1/[(1 + π*) a_I], en % par point (ADR 0022, point 14). La règle compense tout l'écart
    quand (1 + π*) r̂* a bougé d'autant, et r̂* cumule a_I fois l'écart d'inflation (BC1, BC2).
    Exact en 100·Δln P ; en %, approché. Suppose les intérêts de la dette couverts par l'impôt (P719)."""
    return 1.0 / ((1.0 + pi_etoile) * a_I)


def couverture_integrale(phi: float) -> bool:
    """Vrai si l'impôt couvre tous les intérêts de la dette (φ = 1 exactement)."""
    return phi == 1.0


def _taux(tour: Tour, nom: str) -> float:
    return 100.0 * tour.variables[nom]


def _changements(avec: Sequence[Tour]) -> list[EvenementDuTaux]:
    """Prises d'effet, débuts d'épisode et retraits rapides."""
    faits: list[EvenementDuTaux] = []
    ancien, sens, depart, sommet, annonce = 0.0, 0, 0.0, 0.0, False
    retraits: list[float] = []  # par tour de l'épisode
    for rang, tour in enumerate(avec):
        mois, ecart, regle = rang + 1, tour.variables["ecart_taux"], tour.variables["i_regle"]
        taux_avant = avec[rang - 1].variables["i_CB"] if rang else regle
        retrait = sens and max(0.0, sens * ancien - max(0.0, sens * ecart))
        retraits.append(retrait)
        if signe(ecart - ancien):
            faits.append(PriseDEffet(mois, 100.0 * ancien, 100.0 * ecart, 100.0 * regle,
                                     100.0 * taux_avant, _taux(tour, "i_CB")))
        if (sens and not annonce and retrait > TOLERANCE
                and math.fsum(retraits[-FENETRE_DU_RETRAIT:])
                > PART_DU_RETRAIT * sommet + CRAN_DE_SAISIE + TOLERANCE):
            faits.append(RetraitRapide(mois, sens > 0, sens * (depart - regle) > TOLERANCE))
            annonce = True
        if signe(ecart) != sens:
            depart = depart if sens else taux_avant
            sens, sommet, annonce, retraits = signe(ecart), 0.0, False, []
            if sens:
                faits.append(DebutDEpisode(mois, sens > 0))
        ancien, sommet = ecart, max(sommet, abs(ecart))
    return faits


def _rappels(avec: Sequence[Tour], sans: Sequence[Tour],
             en_place_depuis: Sequence[int]) -> list[Rappel]:
    faits, sens, depart = [], 0, 0.0
    for rang, (tour, temoin, depuis) in enumerate(zip(avec, sans, en_place_depuis, strict=True)):
        ecart = tour.variables["ecart_taux"]
        if signe(ecart) != sens:
            if not sens:
                depart = _taux(avec[rang - 1], "i_CB") if rang else _taux(tour, "i_regle")
            sens = signe(ecart)
        duree = rang + 1 - depuis
        if sens and duree % TOURS_PAR_AN == 0:
            faits.append(Rappel(rang + 1, duree, duree == TOURS_PAR_AN, 100.0 * ecart,
                                _taux(tour, "i_regle"), _taux(tour, "i_CB"), depart,
                                _taux(tour, "i_CB") - _taux(temoin, "i_CB")))
    return faits


def _suites(avec: Sequence[Tour], condition: Callable[[Tour], bool]) -> list[list[int]]:
    """Mois où `condition` est vraie, par suites de mois consécutifs."""
    suites: list[list[int]] = []
    precedent = False
    for mois, tour in enumerate(avec, start=1):
        vraie = condition(tour)
        if vraie and not precedent:
            suites.append([])
        if vraie:
            suites[-1].append(mois)
        precedent = vraie
    return suites


def _suites_negatives(avec: Sequence[Tour],
                      taux: Callable[[Tour], float]) -> list[tuple[int, int, float, int, bool]]:
    """Suites de mois où `taux` (par an, en fraction) est négatif : premier mois, dernier mois, plus bas
    en %, premier mois du plus bas, vrai pour la première suite."""
    return [(s[0], s[-1], *min((100.0 * taux(avec[mois - 1]), mois) for mois in s), not rang)
            for rang, s in enumerate(_suites(avec, lambda tour: taux(tour) < -TOLERANCE))]


def periodes_de_taux_negatif(avec: Sequence[Tour]) -> tuple[TauxNegatif, ...]:
    """Suites de tours consécutifs dont le taux directeur est négatif."""
    return tuple(TauxNegatif(*s) for s in _suites_negatives(avec, lambda tour: tour.variables["i_CB"]))


def periodes_de_taux_des_depots_negatif(avec: Sequence[Tour]) -> tuple[TauxDesDepotsNegatif, ...]:
    """Suites de tours consécutifs dont le taux des dépôts appliqué est négatif."""
    return tuple(TauxDesDepotsNegatif(*s)
                 for s in _suites_negatives(avec, lambda tour: tour.ouverture.i_D))


def periodes_de_plein_emploi(avec: Sequence[Tour]) -> tuple[PleinEmploi, ...]:
    """Suites de tours consécutifs clos à chômage nul : exactement zéro si N = N^pa (bloc 3)."""
    return tuple(PleinEmploi(s[0], s[-1]) for s in _suites(avec, lambda tour: tour.cloture.U == 0.0))


def _fin(avec: Sequence[Tour], sans: Sequence[Tour], phi: float,
         a_I: float) -> list[EvenementDuTaux]:
    dernier, mois = avec[-1], len(avec)
    ecart = dernier.variables["ecart_taux"]
    sens = signe(ecart)
    if not sens:
        return []
    faits: list[EvenementDuTaux] = [FinAvecEcart(mois, 100.0 * ecart)]
    if couverture_integrale(phi):
        # Effet de même sens que l'écart et plus petit que lui : après un écart d'abord plus grand,
        # le taux peut être passé de l'autre côté du témoin, et « ne relève plus que » serait faux.
        effet = sens * (dernier.variables["i_CB"] - sans[-1].variables["i_CB"])
        partiel = 0.0 <= effet < abs(ecart) - TOLERANCE
        faits.append(Effacement(mois, sens > 0, 100.0 * effet if partiel else None,
                                prix_par_point_maintenu(dernier.ouverture.pi_etoile, a_I)))
    return faits


def evenements_du_taux(avec: Sequence[Tour], sans: Sequence[Tour], en_place_depuis: Sequence[int],
                       *, phi: float, a_I: float) -> tuple[EvenementDuTaux, ...]:
    """Événements de la trajectoire `avec`, par tour, puis dans l'ordre de `_ORDRE`.

    - `en_place_depuis` : par tour, pas depuis lequel l'écart a sa valeur (lu au journal) ;
    - `phi` : part des intérêts de la dette couverte par l'impôt ; l'effacement n'est rendu qu'à
      φ = 1 (P719) ;
    - `a_I` : vitesse du taux neutre de la règle, par an.
    """
    faits = [*_changements(avec), *_rappels(avec, sans, en_place_depuis),
             *periodes_de_taux_negatif(avec), *periodes_de_taux_des_depots_negatif(avec),
             *periodes_de_plein_emploi(avec), *_fin(avec, sans, phi, a_I)]
    return tuple(sorted(faits, key=lambda f: (f.mois, _ORDRE.index(type(f)))))

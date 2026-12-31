"""Entrée d'un ordre du joueur au journal : contrôles, refus typés, alertes.

Contrat : ADR 0022, points 12 et 19, et annotation du 31/12/2026, point 5 (P702, P727 à P729) ;
P734 à P736 et P747 (31/12/2026).

`saisir` contrôle, dans cet ordre :

1. le tour n'est pas déjà joué ;
2. la cible en vigueur est celle de la borne de saisie ;
3. la hausse ne dépasse pas la hausse maximale ;
4. pour une **baisse** (écart sous la valeur neutre) sur le **tour en cours**, le taux décidé,
   prescription + écart, est ≥ 0.

Une hausse au moins égale au seuil et supérieure à l'écart en place est acceptée avec une alerte
(P728). L'écart en place est celui du programme, juste avant l'ordre, tour futur compris. Une
saisie ou une annulation peut aussi faire d'un ordre déjà programmé une telle hausse, en changeant
l'écart qui le précède : elle rend alors l'alerte de cet ordre, au moment du geste (P736). Une
hausse déjà signalée ne l'est pas de nouveau, même si le geste l'amplifie : l'alerte vise le niveau
de l'écart, non la taille de la marche. « Déjà signalée » se lit au journal : la hausse y figurait
avant le geste. Un journal construit directement (scénario, reprise) n'a donc rendu aucune alerte.

Une baisse sur un **tour futur** est acceptée avec une alerte si la prescription du tour en cours,
augmentée de l'écart, est négative (P747). Ce n'est pas une prévision : la prescription du tour de
l'ordre reste inconnue. Un ordre déjà au journal, ressaisi à l'identique, ne la rend pas ; un ordre
remplacé par une autre valeur la rend de nouveau. Un geste ne change pas l'écart des autres ordres :
seul l'ordre saisi peut la faire naître. Limite : le journal ne dit pas sous quelle prescription un
ordre a été saisi ; un ordre futur saisi sans alerte, puis ressaisi à l'identique quand la règle a
baissé, reste muet. Sans effet tant que tous les ordres sont saisis avant le mois 1 ; à reprendre avec
la saisie tour par tour.

Deux cas où un taux négatif n'est pas refusé :

- **suivre la règle, ou une hausse trop petite, sous une prescription négative** (P734) :
  l'ordre est accepté, et `Saisie.taux_decide` rend le taux négatif à afficher ;
- **ordre sur un tour futur** (P735), dont la prescription est inconnue : les contrôles 1 à 3
  s'appliquent, le signe du taux ne donne au plus qu'une alerte ; comme pendant un maintien (P729),
  un taux devenu négatif est signalé par la restitution.

Rien n'est calculé de la règle de taux : la prescription est apportée par l'appelant (point 7).
Au tour en cours, et pour toute baisse, son absence est refusée : ni le contrôle 4, ni l'alerte de
baisse ne se sautent en silence.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from nations.leviers.catalogue import CATALOGUE
from nations.leviers.diagnostics import (
    CibleNonAdmise,
    HausseExcessive,
    OrdreInvalide,
    PasDejaJoue,
    TauxDecideNegatif,
    en_points,
    en_pour_cent,
)
from nations.leviers.journal import (
    TOLERANCE_DE_SAISIE,
    Journal,
    Ordre,
    depasse_la_hausse_maximale,
    levier_du_catalogue,
    message_de_hausse,
    valeur_maintenue,
    verifier_journal,
    verifier_pas,
)
from nations.moteur.calendrier import tour_du_pas


@dataclass(frozen=True, slots=True)
class AlerteDeHausse:
    """Hausse acceptée, mais d'au moins `seuil` au-dessus du neutre et supérieure à la valeur en
    place (P728, P736).

    - `pas` : pas de l'ordre qui porte la hausse, saisi ou déjà programmé ; `tour` : pas + 1 ;
    - `valeur_en_place`, `valeur` : valeurs du levier juste avant cet ordre, et à partir de lui.
    """

    seuil: float
    pas: int
    valeur_en_place: float
    valeur: float

    @property
    def tour(self) -> int:
        return tour_du_pas(self.pas)


@dataclass(frozen=True, slots=True)
class AlerteDeBaisse:
    """Baisse acceptée sur un tour futur, qui mènerait à un taux directeur négatif si la règle ne
    bougeait pas (P747).

    - `pas` : pas de l'ordre ; `tour` : pas + 1 ;
    - `valeur` : valeur du levier à partir de l'ordre ;
    - `prescription` : i^règle du tour en cours, lue à la saisie ;
    - `taux` : prescription + valeur, négatif.
    Par an, taux de flux.
    """

    pas: int
    valeur: float
    prescription: float
    taux: float

    @property
    def tour(self) -> int:
        return tour_du_pas(self.pas)


Alerte = AlerteDeHausse | AlerteDeBaisse


@dataclass(frozen=True, slots=True)
class Saisie:
    """Ordre accepté.

    - `journal` : journal augmenté de l'ordre ;
    - `valeur_en_place` : valeur du levier au pas précédant l'ordre ;
    - `taux_decide` : prescription + écart, par an, taux de flux, négatif compris (en-tête du
      module) ; `None` si et seulement si l'ordre porte sur un tour futur, dont la prescription est
      inconnue ;
    - `alertes` : celles que la saisie fait naître, dans l'ordre des tours : hausse ou baisse de
      l'ordre, hausse de l'ordre suivant ; vide sinon.
    """

    journal: Journal
    valeur_en_place: float
    taux_decide: float | None
    alertes: tuple[Alerte, ...]


@dataclass(frozen=True, slots=True)
class Annulation:
    """Ordre retiré : `journal` sans lui, et `alertes` que son retrait fait naître (l'ordre
    suivant devenu une hausse), vide sinon."""

    journal: Journal
    alertes: tuple[AlerteDeHausse, ...]


def suivre_la_regle(pas: int, pays: str, nom: str) -> Ordre:
    """Ordre qui rend le levier `nom` à la règle : sa valeur neutre, à saisir comme tout autre."""
    return Ordre(pas, pays, nom, levier_du_catalogue(nom).neutre)


def _verifier_taux(libelle: str, valeur: object, ordre: Ordre) -> None:
    if type(valeur) is not float or not math.isfinite(valeur):
        raise OrdreInvalide(f"{libelle} {valeur!r} : float fini attendu", nom=ordre.nom,
                            pas=ordre.pas, pays=ordre.pays)


def _verifier_pas_a_jouer(pas: int, pays: str, nom: str, pas_courant: int) -> None:
    verifier_pas(pas, nom=nom, pays=pays)
    verifier_pas(pas_courant, nom=nom, pas=pas, pays=pays)
    if pas < pas_courant:
        raise PasDejaJoue(f"tour déjà joué ; premier tour ouvert : {pas_courant + 1}",
                          nom=nom, pas=pas, pays=pays)


def _valeur_en_place(journal: Journal, pas: int, pays: str, nom: str) -> float:
    """Valeur du levier juste avant le pas `pas` ; au pas 0, la valeur neutre."""
    return valeur_maintenue(journal, pays, nom, pas - 1) if pas else CATALOGUE[nom].neutre


def _alerte(journal: Journal, ordre: Ordre) -> AlerteDeHausse | None:
    """Alerte de hausse de `ordre`, tel que `journal` le programme, ou `None` (P728)."""
    levier = CATALOGUE[ordre.nom]
    seuil = levier.borne.seuil_d_alerte
    en_place = _valeur_en_place(journal, *ordre.cle)
    if (ordre.valeur - levier.neutre >= seuil - TOLERANCE_DE_SAISIE
            and ordre.valeur > en_place + TOLERANCE_DE_SAISIE):
        return AlerteDeHausse(seuil, ordre.pas, en_place, ordre.valeur)
    return None


def _alerte_de_baisse(avant: Journal, ordre: Ordre,
                      prescription: float | None) -> tuple[AlerteDeBaisse, ...]:
    """Alerte de `ordre`, accepté sur le journal `avant`, ou rien (P747). Au tour en cours, la même
    condition est un refus (contrôle 4), qui précède."""
    if ordre.valeur >= CATALOGUE[ordre.nom].neutre or ordre in avant.ordres:
        return ()
    taux = prescription + ordre.valeur
    if taux >= -TOLERANCE_DE_SAISIE:
        return ()
    return (AlerteDeBaisse(ordre.pas, ordre.valeur, prescription, taux),)


def _alertes_nees(avant: Journal, apres: Journal, pas: int, pays: str,
                  nom: str) -> tuple[AlerteDeHausse, ...]:
    """Alertes de hausse de `apres` absentes de `avant`, après un geste au pas `pas` : il ne peut
    changer que l'ordre de ce pas et le suivant du même pays et du même levier (P736)."""
    alertes = []
    for ordre in apres.ordres:
        if ordre.pas < pas or ordre.pays != pays or ordre.nom != nom:
            continue
        alerte = _alerte(apres, ordre)
        deja_signalee = ordre in avant.ordres and _alerte(avant, ordre) is not None
        if alerte is not None and not deja_signalee:
            alertes.append(alerte)
        if ordre.pas > pas:
            break
    return tuple(alertes)


def saisir(journal: Journal, ordre: Ordre, *, pas_courant: int, cible: float,
           prescription: float | None = None) -> Saisie:
    """Entre `ordre` au journal, à la place de l'ordre de même tour, pays et levier s'il existe.

    - `pas_courant` : pas d'ouverture t du tour en cours, non encore exécuté ;
    - `cible` : π* en vigueur à l'ouverture (par an, taux de croissance) ;
    - `prescription` : i^règle du tour en cours (par an, taux de flux) ; obligatoire pour un ordre
      sur ce tour et pour toute baisse ; `None` n'est admis que pour une hausse ou un retour à la
      règle sur un tour futur, où elle est sans usage.
    """
    verifier_journal(journal)
    if type(ordre) is not Ordre:
        raise OrdreInvalide(f"Ordre attendu, {type(ordre).__name__} reçu")
    if ordre.nom not in CATALOGUE:
        raise OrdreInvalide("entrée de scénario : un joueur ne la commande pas", nom=ordre.nom,
                            pas=ordre.pas, pays=ordre.pays)
    levier = CATALOGUE[ordre.nom]
    borne = levier.borne
    _verifier_pas_a_jouer(ordre.pas, ordre.pays, ordre.nom, pas_courant)
    _verifier_taux("cible", cible, ordre)
    if prescription is not None or ordre.pas == pas_courant or ordre.valeur < levier.neutre:
        _verifier_taux("prescription", prescription, ordre)

    en_place = _valeur_en_place(journal, *ordre.cle)
    connue = prescription if ordre.pas == pas_courant else None
    taux = None if connue is None else connue + ordre.valeur
    champs = {"nom": ordre.nom, "pas": ordre.pas, "pays": ordre.pays, "valeur": ordre.valeur,
              "valeur_en_place": en_place, "taux_demande": taux}

    if abs(cible - borne.cible) > TOLERANCE_DE_SAISIE:
        en_vigueur, admise = en_pour_cent(cible, borne.cible)
        raise CibleNonAdmise(
            f"cible d'inflation de {en_vigueur} % : levier ouvert à {admise} % seulement",
            cible=cible, cible_admise=borne.cible, **champs)
    if depasse_la_hausse_maximale(ordre):
        limite = levier.neutre + borne.hausse_max
        raise HausseExcessive(
            message_de_hausse(ordre), limite=limite,
            taux_a_la_limite=None if connue is None else connue + limite, **champs)
    if taux is not None and ordre.valeur < levier.neutre and taux < -TOLERANCE_DE_SAISIE:
        # Sous une prescription négative, la valeur neutre reste admise : c'est elle, la limite.
        limite = min(-connue, levier.neutre)
        ecart, plancher = en_pour_cent(ordre.valeur, limite)
        regle, _ = en_pour_cent(connue, ordre.valeur)
        raise TauxDecideNegatif(
            f"taux décidé négatif : écart de {en_points(ecart)}, au moins {en_points(plancher)} "
            f"sous une prescription de {regle} %",
            limite=limite, taux_a_la_limite=connue + limite, **champs)

    autres = tuple(o for o in journal.ordres if o.cle != ordre.cle)
    nouveau = Journal((*autres, ordre))
    # L'ordre saisi n'est jamais à la fois une baisse et une hausse : l'ordre des tours est tenu.
    return Saisie(nouveau, en_place, taux, (
        *_alerte_de_baisse(journal, ordre, prescription),
        *_alertes_nees(journal, nouveau, *ordre.cle)))


def annuler(journal: Journal, pas: int, pays: str, nom: str, *, pas_courant: int) -> Annulation:
    """Retire l'ordre de ce tour, tant que le tour n'est pas joué : la valeur précédente est
    maintenue. Un ordre absent est refusé."""
    verifier_journal(journal)
    levier_du_catalogue(nom, pays=pays)
    _verifier_pas_a_jouer(pas, pays, nom, pas_courant)
    autres = tuple(o for o in journal.ordres if o.cle != (pas, pays, nom))
    if len(autres) == len(journal.ordres):
        raise OrdreInvalide("aucun ordre à annuler", nom=nom, pas=pas, pays=pays)
    nouveau = Journal(autres)
    return Annulation(nouveau, _alertes_nees(journal, nouveau, pas, pays, nom))

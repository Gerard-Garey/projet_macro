"""Journal des entrées : les ordres datés, hors de l'état, et les entrées de chaque tour.

Contrat : ADR 0022, points 11, 12, 15 et 17 (M55). Un **ordre** est (pas, pays, nom, valeur) ;
le journal en porte au plus un par triplet (pas, pays, nom), trié par pas, identifiant de pays
puis nom : il ne dépend pas de l'ordre de saisie.

- Un **levier** est maintenu jusqu'à nouvel ordre : au pas t, il vaut la valeur du dernier
  ordre de pas ≤ t, sinon sa valeur neutre.
- Une **entrée de scénario** ne vaut que pour son pas : la valeur de l'ordre du pas t, sinon 0.

Le journal est une valeur immuable, sans mémoire de lecture : `entrees_du_pas` est une fonction
pure de t. Une reprise est donc exacte à partir de l'état, des tables et du journal entier ; la
sauvegarde de l'état n'en porte rien. `Journal(journal.ordres)` rend le même journal ; son
format de fichier relève du paquet de partie (#324).

Un ordre du joueur entre au journal par `nations.leviers.saisie.saisir`, qui connaît le tour en
cours, la cible et la prescription. La construction directe d'un `Journal` (scénario, reprise)
ne contrôle que ce qui se lit dans les ordres : forme, domaine, clé unique, hausse maximale.
"""

from __future__ import annotations

from dataclasses import dataclass

from nations.leviers.catalogue import CATALOGUE, Levier
from nations.leviers.diagnostics import (
    HausseExcessive,
    OrdreInvalide,
    en_points,
    en_pour_cent,
)
from nations.moteur.diagnostics import DefautDeDeclaration
from nations.moteur.ordonnanceur import (
    DOMAINES_DES_ENTREES,
    DeclarationDesEntrees,
    EntreesDuTour,
)

# Tolérance des comparaisons à une borne de saisie, en taux annuel : elle absorbe l'arrondi d'un
# calcul de l'appelant (0,05 − 0,02 > 0,03 en double précision). La valeur n'est jamais corrigée.
TOLERANCE_DE_SAISIE = 1e-12


def verifier_pas(pas: object, /, **champs: object) -> None:
    """Refuse un pas mal formé ; `champs` : ceux de l'ordre que le refus doit nommer."""
    if type(pas) is not int or pas < 0:
        raise OrdreInvalide(f"pas {pas!r} : entier ≥ 0 attendu", **champs)


def levier_du_catalogue(nom: object, **champs: object) -> Levier:
    """Levier de ce nom ; refus typé s'il est inconnu, ou si `nom` n'est pas une chaîne."""
    if type(nom) is not str or nom not in CATALOGUE:
        raise OrdreInvalide("levier inconnu du catalogue", nom=nom, **champs)
    return CATALOGUE[nom]


@dataclass(frozen=True, slots=True)
class Ordre:
    """Un ordre daté : `valeur` (`float` finie, dans l'unité du levier) de `nom` à partir du pas
    `pas`, pour le pays d'identifiant `pays`. `nom` : levier du catalogue ou entrée de scénario
    de `DOMAINES_DES_ENTREES`."""

    pas: int
    pays: str
    nom: str
    valeur: float

    def __post_init__(self) -> None:
        verifier_pas(self.pas)
        if type(self.pays) is not str or not self.pays:
            raise OrdreInvalide(f"pays {self.pays!r} : identifiant attendu", pas=self.pas)
        if type(self.nom) is not str:
            raise OrdreInvalide(f"nom {self.nom!r} : chaîne attendue", pas=self.pas,
                                pays=self.pays)
        if self.nom in CATALOGUE:
            texte = CATALOGUE[self.nom].domaine.texte
            admis = CATALOGUE[self.nom].domaine.predicat(self.valeur)
        elif self.nom in DOMAINES_DES_ENTREES:
            texte = DOMAINES_DES_ENTREES[self.nom].condition
            admis = DOMAINES_DES_ENTREES[self.nom].predicat(self.valeur)
        else:
            raise OrdreInvalide("ni levier ouvert, ni entrée de scénario", nom=self.nom,
                                pas=self.pas, pays=self.pays)
        if not admis:
            raise OrdreInvalide(f"valeur {self.valeur!r} hors du domaine : {texte}",
                                nom=self.nom, pas=self.pas, pays=self.pays)

    @property
    def cle(self) -> tuple[int, str, str]:
        return self.pas, self.pays, self.nom


def depasse_la_hausse_maximale(ordre: Ordre) -> bool:
    """Vrai si l'ordre porte un levier au-delà de la hausse maximale de sa borne de saisie."""
    levier = CATALOGUE.get(ordre.nom)
    return (levier is not None
            and ordre.valeur - levier.neutre > levier.borne.hausse_max + TOLERANCE_DE_SAISIE)


def message_de_hausse(ordre: Ordre) -> str:
    """Message du refus : hausse de l'ordre au-dessus du neutre, et hausse maximale."""
    levier = CATALOGUE[ordre.nom]
    hausse, maximum = en_pour_cent(ordre.valeur - levier.neutre, levier.borne.hausse_max)
    return f"hausse de {en_points(hausse)}, au plus {en_points(maximum)}"


@dataclass(frozen=True, slots=True)
class Journal:
    """Suite des ordres, rangée dans l'ordre canonique à la construction ; vide par défaut."""

    ordres: tuple[Ordre, ...] = ()

    def __post_init__(self) -> None:
        if type(self.ordres) is not tuple:
            raise OrdreInvalide(f"n-uplet d'ordres attendu, {type(self.ordres).__name__} reçu")
        for ordre in self.ordres:
            if type(ordre) is not Ordre:
                raise OrdreInvalide(f"Ordre attendu, {type(ordre).__name__} reçu")
        object.__setattr__(self, "ordres", tuple(sorted(self.ordres, key=lambda o: o.cle)))
        for i, ordre in enumerate(self.ordres):
            if i and ordre.cle == self.ordres[i - 1].cle:
                raise OrdreInvalide("second ordre pour le même tour, le même pays et le même nom",
                                    nom=ordre.nom, pas=ordre.pas, pays=ordre.pays)
            if depasse_la_hausse_maximale(ordre):
                levier = CATALOGUE[ordre.nom]
                raise HausseExcessive(
                    message_de_hausse(ordre), nom=ordre.nom, pas=ordre.pas, pays=ordre.pays,
                    valeur=ordre.valeur, limite=levier.neutre + levier.borne.hausse_max)


def verifier_journal(journal: object) -> None:
    if type(journal) is not Journal:
        raise OrdreInvalide(f"Journal attendu, {type(journal).__name__} reçu")


def ordre_en_vigueur(journal: Journal, pays: str, nom: str, t: int) -> Ordre | None:
    """Dernier ordre de pas ≤ t pour ce levier et ce pays ; `None` si aucun (valeur neutre)."""
    verifier_journal(journal)
    levier_du_catalogue(nom)
    verifier_pas(t, nom=nom, pays=pays)
    dernier = None
    for ordre in journal.ordres:
        if ordre.pas > t:
            break
        if ordre.pays == pays and ordre.nom == nom:
            dernier = ordre
    return dernier


def valeur_maintenue(journal: Journal, pays: str, nom: str, t: int) -> float:
    """Valeur du levier au pas t : celle du dernier ordre de pas ≤ t, sinon la valeur neutre."""
    ordre = ordre_en_vigueur(journal, pays, nom, t)
    return CATALOGUE[nom].neutre if ordre is None else ordre.valeur


def en_place_depuis(journal: Journal, pays: str, nom: str, t: int) -> int:
    """Pas depuis lequel le levier a, sans interruption, sa valeur du pas t.

    Un ordre qui répète la valeur en place ne remet pas la durée à zéro ; un ordre d'une autre
    valeur la fait repartir. La valeur neutre est en place dès le pas 0, sans ordre.
    """
    actuelle = valeur_maintenue(journal, pays, nom, t)
    valeur, depuis = CATALOGUE[nom].neutre, 0
    for ordre in journal.ordres:
        if ordre.pas > t:
            break
        if ordre.pays == pays and ordre.nom == nom:
            if abs(valeur - actuelle) > TOLERANCE_DE_SAISIE:
                depuis = ordre.pas
            valeur = ordre.valeur
    return depuis


def entrees_du_pas(journal: Journal, pays: str, t: int,
                   declaration: DeclarationDesEntrees) -> EntreesDuTour:
    """Entrées complètes du pas t pour `pays`, dans l'ordre de `declaration`.

    Un ordre du pays dont le nom n'est pas déclaré est refusé, quel que soit son pas : il
    resterait sans effet. Un levier déclaré hors du catalogue, sans valeur neutre connue, est un
    `DefautDeDeclaration`.

    La fonction ne connaît que `pays` : elle ignore les ordres des autres, y compris ceux d'un
    identifiant qui n'est celui d'aucun pays de la partie. Le contrôler revient à l'appelant,
    qui connaît la liste des pays.
    """
    verifier_journal(journal)
    verifier_pas(t)
    for nom in declaration.leviers:
        if nom not in CATALOGUE:
            raise DefautDeDeclaration("levier déclaré à l'assemblage, absent du catalogue",
                                      nom=nom)
    leviers = {nom: CATALOGUE[nom].neutre for nom in declaration.leviers}
    scenario = dict.fromkeys(declaration.scenario, 0.0)
    for ordre in journal.ordres:
        if ordre.pays != pays:
            continue
        if ordre.nom in leviers:
            if ordre.pas <= t:
                leviers[ordre.nom] = ordre.valeur
        elif ordre.nom in scenario:
            if ordre.pas == t:
                scenario[ordre.nom] = ordre.valeur
        else:
            raise OrdreInvalide("ordre sur une entrée non déclarée à l'assemblage",
                                nom=ordre.nom, pas=ordre.pas, pays=ordre.pays)
    return EntreesDuTour(tuple(scenario.items()), tuple(leviers.items()))

"""Catalogue des leviers ouverts : nom, unité, bloc lecteur, valeur neutre, domaine, borne.

Contrat : ADR 0022, points 14, 18 et 19, et annotation du 31/12/2026, points 1 et 5. Un
levier est déclaré sur le modèle de `nations.moteur.parametres.Parametre`. Un levier fermé
n'y figure pas : sa valeur reste un paramètre de table (point 6).

Deux limites distinctes (point 19) :

- le **domaine de définition** borne ce qu'un ordre peut porter ; celui de l'écart de taux
  est la seule finitude, que le moteur contrôle aussi à la publication : un taux négatif
  n'est pas un refus du moteur ;
- la **borne de saisie** (`BorneDeSaisie`) est une limite d'usage, provisoire, contrôlée quand
  un ordre entre au journal (`nations.leviers.saisie`, `nations.leviers.journal`).
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from nations.moteur.diagnostics import DefautDeDeclaration
from nations.moteur.parametres import UNITE_TAUX_DE_FLUX, UNITES, Domaine, domaine
from nations.moteur.phases import RADICAUX_DES_BLOCS


@dataclass(frozen=True, slots=True)
class BorneDeSaisie:
    """Limite d'usage d'un levier de taux, dans l'unité du levier.

    - `cible` : seule cible d'inflation π* sous laquelle la borne est établie (par an, taux de
      croissance) ; toute autre est refusée à la saisie ;
    - `hausse_max` : plus grande valeur au-dessus du neutre ;
    - `seuil_d_alerte` : hausse à partir de laquelle la saisie est acceptée avec une alerte ;
    - `source` : décisions qui la fixent.

    Un nombre non fini est refusé : comparé à un NaN, aucun ordre ne serait jamais refusé.
    """

    cible: float
    hausse_max: float
    seuil_d_alerte: float
    source: str

    def __post_init__(self) -> None:
        for libelle, nombre in (("cible", self.cible), ("hausse maximale", self.hausse_max),
                                ("seuil d'alerte", self.seuil_d_alerte)):
            if type(nombre) is not float or not math.isfinite(nombre):
                raise DefautDeDeclaration(f"borne de saisie : {libelle} {nombre!r}, float fini "
                                          "attendu")
        if type(self.source) is not str or not self.source:
            raise DefautDeDeclaration("borne de saisie sans source")
        if not 0.0 < self.seuil_d_alerte <= self.hausse_max:
            raise DefautDeDeclaration(f"borne de saisie : 0 < seuil d'alerte "
                                      f"{self.seuil_d_alerte!r} ≤ hausse maximale "
                                      f"{self.hausse_max!r} attendu")


@dataclass(frozen=True, slots=True)
class Levier:
    """Un levier ouvert, immuable.

    - `nom` : identifiant ASCII, nom de l'entrée du tour déclarée à l'assemblage ;
    - `symbole` : symbole de la spécification ;
    - `unite` : dans le vocabulaire fermé `UNITES` ;
    - `bloc` : radical du bloc lecteur ;
    - `neutre` : valeur qui laisse agir la règle, dans le domaine (« suivre la règle ») ;
    - `domaine` : domaine de définition ;
    - `etiquettes` : labels `eq:` des équations qui l'emploient, au moins un ;
    - `source` : décisions qui l'ouvrent ;
    - `borne` : borne de saisie.
    """

    nom: str
    symbole: str
    unite: str
    bloc: str
    neutre: float
    domaine: Domaine
    etiquettes: tuple[str, ...]
    source: str
    borne: BorneDeSaisie

    def __post_init__(self) -> None:
        if not self.nom.isidentifier() or not self.nom.isascii():
            raise DefautDeDeclaration("nom de levier invalide", nom=self.nom)
        if self.unite not in UNITES:
            raise DefautDeDeclaration(f"unité {self.unite!r} hors du vocabulaire", nom=self.nom)
        if self.bloc not in RADICAUX_DES_BLOCS:
            raise DefautDeDeclaration(f"bloc lecteur {self.bloc!r} inconnu", nom=self.nom)
        if type(self.etiquettes) is not tuple or not self.etiquettes or not all(
                type(e) is str and e.startswith("eq:") for e in self.etiquettes):
            raise DefautDeDeclaration(
                f"étiquettes {self.etiquettes!r} : au moins un label eq: attendu", nom=self.nom)
        if not self.source:
            raise DefautDeDeclaration("levier sans source", nom=self.nom)
        if not self.domaine.predicat(self.neutre):
            raise DefautDeDeclaration(f"valeur neutre {self.neutre!r} hors du domaine "
                                      f"({self.domaine.texte})", nom=self.nom)


# Écart du taux directeur à la prescription de la règle, i_CB = i^règle + écart (BC1). La valeur
# est l'écart total, jamais une variation.
ECART_TAUX = Levier(
    nom="ecart_taux",
    symbole="écart",
    unite=UNITE_TAUX_DE_FLUX,
    bloc="banque_centrale",
    neutre=0.0,
    domaine=domaine("aucun intervalle", lambda x: True),
    etiquettes=("eq:banque_centrale-regle-taux",),
    source="M55, M56 ; ADR 0022, point 14",
    borne=BorneDeSaisie(cible=0.02, hausse_max=0.04, seuil_d_alerte=0.03,
                        source="P702, P727, P728 ; provisoire, première tranche du J4"))

CATALOGUE: Mapping[str, Levier] = MappingProxyType({ECART_TAUX.nom: ECART_TAUX})

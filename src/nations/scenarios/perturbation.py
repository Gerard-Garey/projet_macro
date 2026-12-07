"""État initial perturbé : sept tirages à clé sur l'état initial résolu (ADR 0019).

`perturber(initial, amplitudes)` lit l'`EtatInitial` rendu par `initial.etat_initial` (état
résolu, graine comprise, et tables alignées) et rend un `EtatPays` dont seules les sept
grandeurs de `GRANDEURS_PERTURBEES` diffèrent : variables d'anticipation et de retard des
blocs, aucune position du bilan, aucun V^flux (identités et V^flux = V^stock tenues au bit,
puisque rien de ce qu'elles lient ne bouge). L'état rendu est un **état initial perturbé**,
jamais l'état initial résolu ni une référence (ADR 0019, point 28) ; l'appelant le déroule
avec `initial.parametres`.

**Tirage à clé** (point 1) : u(graine, clé) = k × 2^−53, où k est formé des 53 bits de tête
du SHA-256 du texte `<DOMAINE_DE_TIRAGE>/<graine>/<clé>` (UTF-8, graine en décimal). Aucun
objet générateur, aucun état, aucun ordre de tirage : chaque tirage ne dépend que de
(graine, clé). La graine est lue sur l'état reçu (seule source, point 7) ; l'identifiant
n'entre pas dans la clé (point 9).

**Formes** (point 21), c = 2u − 1 sur [−1 ; 1[ (grille de pas 2^−52, borne haute exclue,
point 22) : facteur x′ = x × (1 + a × c) ; écart x′ = x + a × c. Des amplitudes nulles rendent
l'état reçu au bit hors zéro négatif (un champ à −0,0 peut devenir +0,0), sans branche.

**Refus** : τ_F > 0 (`PerturbationRefusee`, avant tout tirage, tant que T_{F,t−1} n'est pas
dans la table ; point 19.1) ; amplitude hors domaine (`AmplitudeHorsDomaine`, à la construction
d'`Amplitudes`) ; valeur perturbée hors du domaine de l'état : refus d'`EtatPays`
(`ValueError`), sans écrêtage. Les deux classes dérivent d'`Exception` (famille « refus du
scénario », ADR 0016 ; rattachement à `RefusDuScenario` par #194).

Limites déclarées (point 19.5) : la fonction ne vérifie ni t = 0, ni que l'état reçu est
l'état résolu, ni que l'appelant déroule avec les tables reçues.

Aucun label `eq:` (point 26) : la perturbation n'est pas une règle d'un pas ; la
spécification la décrit en clair dans `sec:calibration`.

Imports : bibliothèque standard (`hashlib`, `math`, `dataclasses`, et `typing` pour
`NamedTuple`, là où l'ADR 0019, point 14.1, écrit `types`), `nations.etat.schema` et
`nations.scenarios.initial` ; ni `random`, ni `numpy`, ni `blocs`, ni l'ordonnanceur, ni
`observation`. Aucun module du paquet ne l'importe.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, replace
from typing import NamedTuple

from nations.etat.schema import EtatPays
from nations.scenarios.initial import EtatInitial

# Domaine de tirage (point 3) : préfixe du message haché ; le dernier segment est la version de
# la dérivation. Le changer change les états perturbés, donc le verdict de F2 (visa, W7).
DOMAINE_DE_TIRAGE = "nations/scenarios/perturbation/1"

# Lois de la table (point 21).
FACTEUR = "facteur"
ECART = "ecart"

# Renvoi des refus au critère qui fixe la table (tab:criteres-j3, F2).
CRITERE = "tab:criteres-j3, F2"


class GrandeurPerturbee(NamedTuple):
    """Ligne de la table fermée : champ de l'`EtatPays`, clé de tirage (constante propre, égale
    aujourd'hui au nom du champ), loi (`FACTEUR` ou `ECART`) et champ d'`Amplitudes`."""

    champ: str
    cle: str
    loi: str
    amplitude: str


# Table fermée des grandeurs perturbées (point 20), dans l'ordre du schéma d'état ; l'ordre est
# de lecture, non de tirage (point 11). T_{F,t−1} (`T_F_m1`) n'y figure pas (point 25). Chaque
# ligne est une constante nommée, que `perturber` lit par accès nommés (aucun accès dynamique aux
# champs ; la correspondance entre la table et les formes exécutées est tenue par un test).
V_E = GrandeurPerturbee("v_e", "v_e", FACTEUR, "relative")                    # u.v. par pas
W = GrandeurPerturbee("W", "W", FACTEUR, "relative")                          # u.m. par personne et par pas
YD_M1 = GrandeurPerturbee("YD_m1", "YD_m1", FACTEUR, "relative")              # u.m. par pas
TI = GrandeurPerturbee("ti", "ti", FACTEUR, "relative")                       # fraction
Y_M1 = GrandeurPerturbee("y_m1", "y_m1", FACTEUR, "relative")                 # u.v. par pas
PI_E = GrandeurPerturbee("pi_e", "pi_e", ECART, "pi_e")                       # par an
R_HAT_ETOILE = GrandeurPerturbee("r_hat_etoile", "r_hat_etoile", ECART, "r_hat_etoile")  # par an
GRANDEURS_PERTURBEES: tuple[GrandeurPerturbee, ...] = (V_E, W, YD_M1, TI, Y_M1, PI_E,
                                                       R_HAT_ETOILE)


class AmplitudeHorsDomaine(Exception):
    """Refus typé d'une amplitude hors de son domaine (point 19.2). Champs : `champ`, `valeur`."""

    def __init__(self, champ: str, valeur: object, domaine: str) -> None:
        super().__init__(f"Amplitudes.{champ} = {valeur!r} : {domaine} attendu (ADR 0019, point 17)")
        self.champ = champ
        self.valeur = valeur


class PerturbationRefusee(Exception):
    """Refus typé de perturber un état sous τ_F > 0 (point 19.1), levé avant tout tirage :
    T_{F,t−1} n'est pas dans la table. Champs : `condition`, `tau_F`, `renvoi`."""

    def __init__(self, tau_F: float) -> None:
        self.condition = "τ_F > 0 : T_{F,t−1} à rétablir dans la table des grandeurs perturbées"
        self.tau_F = tau_F
        self.renvoi = CRITERE
        super().__init__(f"perturbation refusée : {self.condition} (τ_F = {tau_F!r} ; {CRITERE})")


@dataclass(frozen=True, slots=True)
class Amplitudes:
    """Demi-largeurs de la perturbation, champs obligatoires sans défaut (point 17).

    relative : fraction, demi-largeur du facteur, 0 ≤ relative < 1 (facteur strictement positif) ;
    pi_e, r_hat_etoile : par an, taux de croissance (unité de l'état), demi-largeur de l'écart,
    ≥ 0. Toutes finies, de type `float` exactement.
    """

    relative: float
    pi_e: float
    r_hat_etoile: float

    def __post_init__(self) -> None:
        for nom, valeur, borne_haute in (("relative", self.relative, 1.0),
                                         ("pi_e", self.pi_e, math.inf),
                                         ("r_hat_etoile", self.r_hat_etoile, math.inf)):
            if not (type(valeur) is float and math.isfinite(valeur)
                    and 0.0 <= valeur < borne_haute):
                domaine = ("float fini, 0 ≤ relative < 1" if nom == "relative"
                           else "float fini ≥ 0")
                raise AmplitudeHorsDomaine(nom, valeur, domaine)


# Amplitudes du critère F2 (tab:criteres-j3) : 0,1 % et 0,05 point, ce dernier dans l'unité de
# l'état (0,0005 par an ; lecture W6, approuvée le 06/12/2026).
AMPLITUDES_F2 = Amplitudes(relative=0.001, pi_e=0.0005, r_hat_etoile=0.0005)

_NOMBRE_DE_BITS = 53


def tirage(graine: int, cle: str) -> float:
    """Tirage à clé u(graine, clé) dans [0 ; 1[ (point 1), fonction pure : 53 bits de tête du
    SHA-256 du message `<DOMAINE_DE_TIRAGE>/<graine>/<clé>`, mis à l'échelle par `math.ldexp`."""
    message = f"{DOMAINE_DE_TIRAGE}/{graine}/{cle}".encode("utf-8")
    tete = hashlib.sha256(message).digest()[:8]
    k = int.from_bytes(tete, "big") >> (64 - _NOMBRE_DE_BITS)
    return math.ldexp(float(k), -_NOMBRE_DE_BITS)


# tab:criteres-j3, F2
def perturber(initial: EtatInitial, amplitudes: Amplitudes) -> EtatPays:
    """État initial perturbé (ADR 0019) : les sept grandeurs de `GRANDEURS_PERTURBEES`, tirées
    sur la graine de `initial.etat`, aux `amplitudes` reçues ; tous les autres champs recopiés.

    Refus : `PerturbationRefusee` si τ_F > 0 sur `initial.parametres.finances_publiques`, avant
    tout tirage ; `ValueError` d'`EtatPays` si une valeur perturbée sort du domaine de l'état.
    """
    tau_F = initial.parametres.finances_publiques.tau_F
    if tau_F > 0.0:
        raise PerturbationRefusee(tau_F)
    etat = initial.etat
    graine = etat.graine
    relative = amplitudes.relative

    def c(grandeur: GrandeurPerturbee) -> float:
        """c = 2u − 1 sur [−1 ; 1[, exact en double précision (point 21)."""
        return 2.0 * tirage(graine, grandeur.cle) - 1.0

    # Formes du point 21 : facteur x × (1 + a × c), écart x + a × c.
    return replace(
        etat,
        v_e=etat.v_e * (1.0 + relative * c(V_E)),
        W=etat.W * (1.0 + relative * c(W)),
        YD_m1=etat.YD_m1 * (1.0 + relative * c(YD_M1)),
        ti=etat.ti * (1.0 + relative * c(TI)),
        y_m1=etat.y_m1 * (1.0 + relative * c(Y_M1)),
        pi_e=etat.pi_e + amplitudes.pi_e * c(PI_E),
        r_hat_etoile=etat.r_hat_etoile + amplitudes.r_hat_etoile * c(R_HAT_ETOILE),
    )

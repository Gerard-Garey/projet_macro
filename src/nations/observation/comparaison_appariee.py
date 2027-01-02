"""Comparaison d'une trajectoire à son témoin apparié : même départ, mêmes tables, sans décision.

Contrat : ADR 0022, annotation du 31/12/2026, point 2 (P723) ; #155, #242. Fonctions pures de deux
suites de `releve_des_tours.Tour`, le tour n au rang n − 1 ; `°` désigne le témoin. Chaque grandeur
porte sa définition, son unité, son dénominateur et sa fenêtre (`GRANDEURS`). Ce sont des grandeurs
d'observation : ni flux, ni variables d'état, ni équations du modèle.

**La règle de taux n'est pas récrite.** Sa décomposition demande sa valeur à des états composés : la
fonction qui rend la prescription d'un état d'ouverture est reçue en argument
(`nations.assemblage.socle.prescription_du_tour`, à tables données), la couche n'important pas les
blocs. De même, φ, φ_b et a_I sont lus sur les tables par l'appelant.

Valeurs rendues dans l'unité affichée : %, points ou points de PIB, jamais arrondies.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from types import MappingProxyType

from nations.etat.schema import EtatPays
from nations.observation.evenements_du_taux import (
    EvenementDuTaux,
    PriseDEffet,
    TauxNegatif,
    couverture_integrale,
    evenements_du_taux,
    signe,
)
from nations.observation.releve_des_tours import TOURS_PAR_AN, Tour
from nations.observation.residus import Grandeur

# Tours de lecture : 1, 2, 5 et 10 ans (P723) ; le dernier est la durée du rapport.
TOURS_LUS = tuple(annees * TOURS_PAR_AN for annees in (1, 2, 5, 10))
DUREE = TOURS_LUS[-1]
# Un écart est « visible » à partir d'une unité de la décimale affichée en jeu, dans l'unité affichée.
SEUIL_VISIBLE = 0.1
# Un extrême plus petit s'écrirait 0,00 : il est rendu « aucun ».
SEUIL_D_EXTREME = 0.005

_MOIS, _CUMUL = "le tour", "tours 1 à T, T dans TOURS_LUS"
_PIB_CUMULE = "Σ(PIB°/p°), PIB = C + G + I + ΔIN exécutés"
GRANDEURS: Mapping[str, Grandeur] = MappingProxyType({g.nom: g for g in (
    Grandeur("regle", "taux indiqué par la règle, i_regle", "% par an", "—", _MOIS),
    Grandeur("ecart", "écart de taux décidé, ecart_taux", "point", "—", _MOIS),
    Grandeur("taux", "taux directeur, i_CB = règle + écart", "% par an", "—", _MOIS),
    Grandeur("reel_des_depenses", "taux directeur moins cible d'inflation à l'ouverture",
             "% par an", "—", _MOIS),
    Grandeur("reel_constate", "taux directeur moins inflation sur 12 mois du tour", "% par an", "—",
             _MOIS),
    Grandeur("inflation", "P_t/P_{t−12} − 1 ; en écart : différence", "% par an ; point",
             "P_{t−12}", "12 tours"),
    Grandeur("regle_cible", "part de l'écart de la règle due à la cible", "point", "—", "ouverture"),
    Grandeur("regle_inflation", "part de l'écart de la règle due à l'inflation du tour précédent",
             "point", "—", "12 tours, tour précédent"),
    Grandeur("regle_neutre", "part de l'écart de la règle due au taux neutre qu'elle retient",
             "point", "—", "ouverture"),
    Grandeur("prix", "100 (P/P° − 1)", "%", "P° du tour", _MOIS),
    Grandeur("production", "100 (y/y° − 1)", "%", "y° du tour", _MOIS),
    Grandeur("consommation", "100 (C_vol/C_vol° − 1)", "%", "C_vol° du tour", _MOIS),
    Grandeur("investissement", "100 (I_vol/I_vol° − 1)", "%", "I_vol° du tour", _MOIS),
    Grandeur("cumul", "100 (Σx/Σx° − 1), x volume", "%", "Σx°", _CUMUL),
    Grandeur("chomage", "différence des taux de chômage de fin de tour", "point",
             "population active", "clôture"),
    Grandeur("dette", "différence des ratios (B_H + B_Bk + B_CB)/ΣPIB", "point de PIB",
             "PIB des 12 derniers tours", "clôture ; 12 tours"),
    Grandeur("repartition", "100 Σ(f/p − f°/p°)/Σ(PIB°/p°), f flux exécuté", "% du PIB",
             _PIB_CUMULE, _CUMUL),
)})

# Grandeurs suivies tour par tour : nom → (variable du pas, lue en % du témoin).
_VOLUMES = {"production": "y", "consommation": "C_vol", "investissement": "I_vol"}
SUIVIES = ("inflation", "prix", *_VOLUMES, "chomage")

# Répartition : poste → terme du catalogue et signe. Les quatre soldes de secteur somment au total,
# production moins usure du capital, la banque centrale versant tout son résultat à l'État.
_PIB = {"C": 1.0, "G": 1.0, "I": 1.0, "Delta_IN": 1.0}
_PROFIT_DES_ENTREPRISES = {**_PIB, "WB": -1.0, "T_F": -1.0, "deltaK": -1.0, "iL_L": -1.0, "iD_DF": 1.0}
_PROFIT_DE_LA_BANQUE = {"iL_L": 1.0, "iD_DH": -1.0, "iD_DF": -1.0, "iB_BBk": 1.0, "ires_Res": 1.0,
                        "iCB_LCB": -1.0}
_INTERETS_DE_L_ETAT = {"iB_BH": -1.0, "iB_BBk": -1.0, "iB_BCB": -1.0}
POSTES: Mapping[str, Mapping[str, float]] = MappingProxyType({
    "menages": {"WB": 1.0, "Tr": 1.0, "iD_DH": 1.0, "iB_BH": 1.0, "Div_F": 1.0, "Div_Bk": 1.0,
                "T_H": -1.0},
    "menages_salaires": {"WB": 1.0},
    "menages_interets": {"iD_DH": 1.0, "iB_BH": 1.0},
    "menages_dividendes": {"Div_F": 1.0, "Div_Bk": 1.0},
    "menages_impot": {"T_H": -1.0},
    "entreprises": {**_PROFIT_DES_ENTREPRISES, "Div_F": -1.0},
    "entreprises_avant_dividendes": _PROFIT_DES_ENTREPRISES,
    "banque": {**_PROFIT_DE_LA_BANQUE, "Div_Bk": -1.0},
    "banque_avant_dividendes": _PROFIT_DE_LA_BANQUE,
    "etat": {"T_H": 1.0, "T_F": 1.0, "Tr": -1.0, **_INTERETS_DE_L_ETAT, "Pi_CB": 1.0},
    "etat_interets": _INTERETS_DE_L_ETAT,
    "total": {**_PIB, "deltaK": -1.0},
})
SECTEURS = ("menages", "entreprises", "banque", "etat")


# --------------------------------------------------------------------------
# Grandeurs d'un tour
# --------------------------------------------------------------------------


def _somme(tour: Tour, termes: Mapping[str, float]) -> float:
    return math.fsum(coefficient * tour.flux[nom] for nom, coefficient in termes.items())


def pib(tour: Tour) -> float:
    """PIB nominal du tour, u.m. : C + G + I + ΔIN, lignes 1 à 4 exécutées."""
    return _somme(tour, _PIB)


def inflation(tour: Tour) -> float:
    """Inflation sur 12 mois du tour : P_t/P_{t−12} − 1, lue sur le registre de clôture."""
    registre = tour.cloture.registre_prix
    return registre[0] / registre[-1] - 1.0


def ratio_de_dette(tours: Sequence[Tour], mois: int) -> float:
    """Titres de l'État en clôture du tour `mois`, rapportés au PIB des 12 derniers tours."""
    if mois < TOURS_PAR_AN:
        raise ValueError(f"tour {mois} : moins de {TOURS_PAR_AN} tours de PIB relevés")
    e = tours[mois - 1].cloture
    return (e.B_H + e.B_Bk + e.B_CB) / math.fsum(pib(x) for x in tours[mois - TOURS_PAR_AN:mois])


# --------------------------------------------------------------------------
# Écarts au témoin
# --------------------------------------------------------------------------


def verifier_appariement(avec: Sequence[Tour], sans: Sequence[Tour]) -> None:
    """Refuse deux trajectoires vides, de durées différentes, ou parties de deux états."""
    if not avec or len(avec) != len(sans):
        raise ValueError(f"trajectoires non appariées : {len(avec)} et {len(sans)} tours")
    if avec[0].ouverture != sans[0].ouverture:
        raise ValueError("trajectoires non appariées : états de départ différents")


def ecarts(avec: Sequence[Tour], sans: Sequence[Tour], nom: str) -> tuple[float, ...]:
    """Écart au témoin d'une grandeur de `SUIVIES`, tour par tour : en % pour un volume ou le niveau
    des prix, en points pour l'inflation et le chômage."""
    if nom == "inflation":
        return tuple(100.0 * (inflation(x) - inflation(x0)) for x, x0 in zip(avec, sans, strict=True))
    if nom == "chomage":
        return tuple(100.0 * (x.cloture.U - x0.cloture.U) for x, x0 in zip(avec, sans, strict=True))
    variable = "P" if nom == "prix" else _VOLUMES[nom]
    return tuple(100.0 * (x.variables[variable] / x0.variables[variable] - 1.0)
                 for x, x0 in zip(avec, sans, strict=True))


def cumul(avec: Sequence[Tour], sans: Sequence[Tour], nom: str, mois: int) -> float:
    """100 (Σx/Σx° − 1) sur les tours 1 à `mois`, en %, x volume de `nom` (convention du critère 15
    de la fiche 8)."""
    variable = _VOLUMES[nom]
    somme, somme0 = (math.fsum(x.variables[variable] for x in tours[:mois]) for tours in (avec, sans))
    return 100.0 * (somme / somme0 - 1.0)


@dataclass(frozen=True, slots=True)
class Extreme:
    valeur: float
    mois: int


def premier_mois_visible(valeurs: Sequence[float]) -> int | None:
    """Premier tour où l'écart atteint `SEUIL_VISIBLE` en valeur absolue ; `None` si aucun."""
    return next((n for n, x in enumerate(valeurs, start=1) if abs(x) >= SEUIL_VISIBLE), None)


def plus_forte_baisse(valeurs: Sequence[float]) -> Extreme | None:
    """Écart le plus négatif et le premier tour qui l'atteint ; `None` au-dessus de −`SEUIL_D_EXTREME`."""
    x = min(valeurs)
    return Extreme(x, valeurs.index(x) + 1) if x <= -SEUIL_D_EXTREME else None


def plus_forte_hausse(valeurs: Sequence[float]) -> Extreme | None:
    """Écart le plus positif et le premier tour qui l'atteint ; `None` sous `SEUIL_D_EXTREME`."""
    x = max(valeurs)
    return Extreme(x, valeurs.index(x) + 1) if x >= SEUIL_D_EXTREME else None


@dataclass(frozen=True, slots=True)
class Effet:
    """Effet de la décision sur une grandeur, aux `TOURS_LUS`.

    - `valeurs` : écart du tour ; `cumuls` : écart cumulé d'un volume, `None` pour toute autre
      grandeur, où il n'a pas de sens ;
    - `visible`, `baisse`, `hausse`, `reste` : `premier_mois_visible`, extrêmes et écart du dernier
      tour.
    """

    nom: str
    valeurs: tuple[float, ...]
    cumuls: tuple[float, ...] | None
    visible: int | None
    baisse: Extreme | None
    hausse: Extreme | None
    reste: float


def effet(avec: Sequence[Tour], sans: Sequence[Tour], nom: str) -> Effet:
    x = ecarts(avec, sans, nom)
    cumuls = tuple(cumul(avec, sans, nom, n) for n in TOURS_LUS) if nom in _VOLUMES else None
    return Effet(nom, tuple(x[n - 1] for n in TOURS_LUS), cumuls, premier_mois_visible(x),
                 plus_forte_baisse(x), plus_forte_hausse(x), x[-1])


def effet_sur_la_dette(avec: Sequence[Tour], sans: Sequence[Tour]) -> tuple[float, ...]:
    """Écart du ratio de dette, en points de PIB, aux `TOURS_LUS`."""
    return tuple(100.0 * (ratio_de_dette(avec, n) - ratio_de_dette(sans, n)) for n in TOURS_LUS)


def repartition(avec: Sequence[Tour], sans: Sequence[Tour], poste: str,
                mois: int) -> float:
    """100 Σ(f/p − f°/p°)/Σ(PIB°/p°) sur les tours 1 à `mois`, en % du PIB cumulé du témoin ; f :
    flux exécutés du poste, p : prix du tour. Un poste positif gagne."""
    termes = POSTES[poste]
    ecart = math.fsum(_somme(x, termes) / x.variables["p"] - _somme(x0, termes) / x0.variables["p"]
                      for x, x0 in zip(avec[:mois], sans[:mois], strict=True))
    return 100.0 * ecart / math.fsum(pib(x0) / x0.variables["p"] for x0 in sans[:mois])


# --------------------------------------------------------------------------
# Taux directeur
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class LigneDeTaux:
    """Taux d'un tour, en % par an ; `ecart` en points. `sans` : taux directeur du témoin."""

    mois: int
    regle: float
    ecart: float
    taux: float
    sans: float
    reel_des_depenses: float
    reel_constate: float
    inflation: float


def ligne_de_taux(avec: Sequence[Tour], sans: Sequence[Tour], mois: int) -> LigneDeTaux:
    x, v = avec[mois - 1], avec[mois - 1].variables
    pi = inflation(x)
    return LigneDeTaux(mois, 100.0 * v["i_regle"], 100.0 * v["ecart_taux"], 100.0 * v["i_CB"],
                       100.0 * sans[mois - 1].variables["i_CB"],
                       100.0 * (v["i_CB"] - x.ouverture.pi_etoile), 100.0 * (v["i_CB"] - pi),
                       100.0 * pi)


@dataclass(frozen=True, slots=True)
class LigneDeRegle:
    """Écart de la prescription au témoin et ses trois parts, en points."""

    mois: int
    cible: float
    inflation: float
    neutre: float
    total: float


def ligne_de_regle(avec: Sequence[Tour], sans: Sequence[Tour], mois: int,
                   prescription: Callable[[EtatPays], float]) -> LigneDeRegle:
    """Passe de l'ouverture du témoin à celle de la décision en changeant, dans cet ordre, la cible,
    le registre des prix (inflation du tour précédent), puis le taux neutre retenu ; chaque part est
    la variation de la prescription. Avec la règle du modèle :
    (1 + r̂*° − a_π)(π* − π*°), a_π(π_{t−1} − π_{t−1}°) et (1 + π*)(r̂* − r̂*°).
    L'ordre n'a d'effet que si la cible diffère du témoin : le terme croisé (r̂* − r̂*°)(π* − π*°) va
    au taux neutre."""
    x, x0 = avec[mois - 1], sans[mois - 1]
    e, e0 = x.ouverture, x0.ouverture
    a_la_cible = replace(e0, pi_etoile=e.pi_etoile)
    a_l_inflation = replace(a_la_cible, registre_prix=e.registre_prix)
    au_neutre = replace(a_l_inflation, r_hat_etoile=e.r_hat_etoile)
    i = [prescription(etat) for etat in (e0, a_la_cible, a_l_inflation, au_neutre)]
    return LigneDeRegle(mois, *(100.0 * (apres - avant) for avant, apres in zip(i, i[1:])),
                        100.0 * (x.variables["i_regle"] - x0.variables["i_regle"]))


def taux_reels_opposes(avec: Sequence[Tour], sans: Sequence[Tour], mois: int) -> bool:
    """Vrai si les deux taux réels s'écartent du témoin en sens contraires, chacun d'au moins
    `SEUIL_VISIBLE` point."""
    x, x0 = ligne_de_taux(avec, sans, mois), ligne_de_taux(sans, sans, mois)
    depenses = x.reel_des_depenses - x0.reel_des_depenses
    constate = x.reel_constate - x0.reel_constate
    return depenses * constate < 0.0 and min(abs(depenses), abs(constate)) >= SEUIL_VISIBLE


def sens_du_programme(avec: Sequence[Tour]) -> int:
    """Signe de l'écart de plus grande valeur absolue ; à égalité, celui qui tient le plus de tours, et
    la hausse s'ils en tiennent autant ; 0 si le taux suit la règle à tout tour."""
    valeurs = [x.variables["ecart_taux"] for x in avec]
    signes = [signe(x) for x in valeurs]
    if not any(signes):
        return 0
    return signe(max(valeurs) + min(valeurs)) or (1 if sum(signes) >= 0 else -1)


# --------------------------------------------------------------------------
# Comparaison entière
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Comparaison:
    """Tout ce que le rapport affiche d'une décision comparée à son témoin.

    - `cible` : cible d'inflation du départ, % ; `couverture` : intérêts de la dette couverts en
      entier par l'impôt ;
    - `part_de_la_dette` : part, en % par an, de l'écart de la dette à la dette visée qui entre dans
      l'impôt des ménages (100 φ_b) ; 0 : aucun rappel de dette ;
    - `sens` : `sens_du_programme` ; `reels_opposes` : `taux_reels_opposes` à l'un des tours affichés ;
    - `taux`, `regles` : une ligne par tour affiché (tour 1, `TOURS_LUS`, prises d'effet, et tour du
      plus bas taux s'il est négatif) ;
    - `effets` : `SUIVIES`, dans l'ordre ; `dette` : aux `TOURS_LUS` ;
    - `repartition` : poste → parts aux `TOURS_LUS` ;
    - `evenements` : `evenements_du_taux`.
    """

    cible: float
    couverture: bool
    part_de_la_dette: float
    sens: int
    reels_opposes: bool
    taux: tuple[LigneDeTaux, ...]
    regles: tuple[LigneDeRegle, ...]
    effets: tuple[Effet, ...]
    dette: tuple[float, ...]
    repartition: Mapping[str, tuple[float, ...]]
    evenements: tuple[EvenementDuTaux, ...]


def comparer(avec: Sequence[Tour], sans: Sequence[Tour], en_place_depuis: Sequence[int],
             prescription: Callable[[EtatPays], float], *, phi: float, phi_b: float,
             a_I: float) -> Comparaison:
    """Comparaison de deux trajectoires de `DUREE` tours. `en_place_depuis`, `phi`, `a_I` : voir
    `evenements_du_taux` ; `phi_b` : force du rappel de dette, par an ; `prescription` : voir
    `ligne_de_regle`."""
    verifier_appariement(avec, sans)
    if len(avec) != DUREE:
        raise ValueError(f"{len(avec)} tours relevés, {DUREE} attendus")
    faits = evenements_du_taux(avec, sans, en_place_depuis, phi=phi, a_I=a_I)
    negatifs = [f for f in faits if type(f) is TauxNegatif]
    affiches = {1, *TOURS_LUS, *(f.mois for f in faits if type(f) is PriseDEffet)}
    if negatifs:
        affiches.add(min(negatifs, key=lambda f: f.plus_bas).mois_du_plus_bas)
    mois = sorted(affiches)
    return Comparaison(
        cible=100.0 * avec[0].ouverture.pi_etoile, couverture=couverture_integrale(phi),
        part_de_la_dette=100.0 * phi_b, sens=sens_du_programme(avec),
        reels_opposes=any(taux_reels_opposes(avec, sans, n) for n in mois),
        taux=tuple(ligne_de_taux(avec, sans, n) for n in mois),
        regles=tuple(ligne_de_regle(avec, sans, n, prescription) for n in mois),
        effets=tuple(effet(avec, sans, nom) for nom in SUIVIES),
        dette=effet_sur_la_dette(avec, sans),
        repartition=MappingProxyType({
            poste: tuple(repartition(avec, sans, poste, n) for n in TOURS_LUS) for poste in POSTES}),
        evenements=faits)

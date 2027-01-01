"""Linéarisation de la carte d'un pas du moteur autour du sentier stationnaire (#112, #231).

Contrat : issue #112, point 4 ; synthèse du rang 1a de J3-b (lignes « boucle
propre » des fiches 2 à 4, classe (a)) ; puis critère S1 de `tab:criteres-j3`
(#231), cahier des charges approuvé avant l'essai (P428, P429 ; avis de
`macro`, rang 1 de la ligne 15, § 1.1 à 1.6). Critères d'acceptation, écrits
avant l'essai : la linéarisation retrouve une valeur propre connue en forme
fermée à 1e−8, y compris sur un cas à registre
(`tests/unitaires/test_linearisation.py`, `tests/invariants/test_socle_partiel.py`,
`tests/invariants/test_linearisation_du_socle.py`).

**Carte d'un pas.** `carte_du_moteur` fait de `executer_pas` une carte
x_t ↦ x_{t+1} sur des coordonnées nommées : variables d'état scalaires
(positions, variables des blocs) et niveaux du registre des prix
(`registre_prix[u]`, u = 0 … n_a, `nom_du_registre`), les autres champs de
l'état d'ouverture tenus à leur valeur ; les V^flux sont recalculées égales à
V^stock des positions perturbées, pour que l'état d'ouverture reste cohérent
(le noyau arrêterait sinon sur l'identité cumulée). Les coordonnées du moteur
sont déjà réduites : chaque position est un instrument unique, à un détenteur
et un émetteur, et les valeurs nettes ne sont pas des coordonnées (P428 ;
`macro`, § 1.1 (b)). Le contrôle du registre (`macro`, § 1.1 (a)) compare la
carte à 13 niveaux à celle à 12 niveaux, R_0 = P_{t−1} recalculé sur la
variété {R_0 = f(g_pr) W exp(μ̃)/pr} que tout état produit par le moteur
tient (`prix_precedent_sur_la_variete`, seule recopie d'une équation du
moteur, réservée à ce contrôle).

**Ramenée au sentier.** Une grandeur qui croît sur le sentier est divisée par
son facteur de tendance sur un pas, lu dans son **unité** (`FACTEURS_PAR_UNITE`) :
u.m. par Γ̄ = G_r (1 + π̄)^{1/n_a} ; u.v. et u.v. par pas par
G_r = (1 + g_pr)^{1/n_a} (1 + g_N)^{1/n_a} ; productivité (u.v. par personne
et par pas) par (1 + g_pr)^{1/n_a} ; personnes par (1 + g_N)^{1/n_a} ; salaire
(u.m. par personne et par pas) par (1 + g_pr)^{1/n_a} (1 + π̄)^{1/n_a} ;
prix, registre compris,
par (1 + π̄)^{1/n_a} ; fraction, années, sans dimension et taux par 1. L'invariance
d'unité de la déclaration (ADR 0012, C1) ne suffit pas à fixer la tendance :
N et N^pa sont des volumes au sens de la redénomination mais croissent au taux
g_N, pr au taux g_pr. Le facteur est **composé comme le moteur** (#125,
point 2) : produit des facteurs par pas de chaque composante, f(g_pr),
f(g_N) et leur produit f(g_pr) · f(g_N) étant les grandeurs d'ouverture
`facteur_g_pr`, `facteur_g_N` et `facteur_g` du moteur, évaluées par leurs
fonctions de `GRANDEURS_OUVERTURE` sur les tables de l'ensemble passé (aucune
recombinaison de g, qui divergerait au bit de `facteur_g`, P88) ; π̄ est un
argument, converti par la conversion géométrique du moteur
(`facteur_par_pas`), et multiplié en dernier, comme dans
Γ^e = `facteur_g` · f(π*) : Γ̄ est donc égal au bit au Γ^e du moteur à π* = π̄.
Toute forme fermée en Γ̄ lit `facteur_de_tendance`, jamais les facteurs du
sentier du script (Q2 de `macro`, rang 3 de la ligne 15).

**Échelles de famille** (P428 ; `macro`, § 1.6 (a)), celles de
`outils/maquette_conjointe.py` : s_i = max(|x0_i| ; plancher de famille),
plancher `PLANCHER_TAUX` = 0,01 pour les taux, fractions et grandeurs sans
dimension, PIB du pas pour les montants (u.m., u.m. par pas), production du
pas pour les volumes (u.v., u.v. par pas) (`Planchers`, `planchers_du_pas`) ;
les autres unités (prix, salaire, productivité, personnes) n'ont pas de
plancher, et une valeur nulle y est refusée. La famille est définie par
l'**unité** (décision du mainteneur du 01/12/2026) : W, en u.m. par personne
et par pas, n'a pas de plancher, alors que la maquette range W_{t−1} parmi les
montants (plancher PIB du pas) ; l'écart change le pas de W, non les valeurs
propres (S⁻¹JS est semblable à J quelle que soit S). La règle remplace s_i = |x0_i|
(plancher seulement si x0_i = 0 exactement), qui donnait à π̄ = 0 un pas de
8,7e−24 sur i_D ≈ 8,7e−18, résidu d'arrondi.

**Jacobienne.** Différences finies, pas relatif `PAS_RELATIF` = 1e−6 de
l'échelle de chaque coordonnée, puis mise à l'échelle S⁻¹ J S, qui garde les
valeurs propres. `jacobienne` : différences centrées. `jacobiennes_par_regime`
(P428 ; `macro`, § 1.2) : la règle d'emploi T4 est à son coude à l'état
stationnaire (N* = rétention) ; le côté de chaque colonne est lu sur le
moteur, sans modifier `src/`, par les variables du pas `N_suivant` et
`N_etoile` (régime « hausse » si N = N*), aux points x0 ± h e_j et
x0 ± 2h e_j ; la colonne de chaque régime est la différence unilatérale du
second ordre du côté où il est réalisé, (−3F(x0) + 4F(x0 ± h e_j) −
F(x0 ± 2h e_j))/(±2h) ; une colonne dont les quatre points sont du même
régime est neutre (différence centrée, commune aux deux régimes) ; un côté
mêlé est refusé (`CoteIndetermine`). Contrôle « un seul coude » : J⁺ − J⁻
de rang 1, σ₂/σ₁ ≤ `SEUIL_RANG_UN` = 1e−7 (décision du mainteneur du
01/12/2026, précision de P428 : un second coude à 1e−6 déplacerait λ* de 6 à
8e−4, ordre de la marge de la pire branche ; facteur 30 au-dessus du bruit
mesuré, 3,4e−9), sinon `CoudeMultiple`. Le contrôle porte sur les colonnes
réduites seulement (au socle, les 36 coordonnées hors des 8 lignes
structurelles, dont les colonnes sortent du spectre). Rang 0 (aucune colonne
ne franchit le coude) : T4 n'est pas à son coude, ce que P428 suppose à
l'état stationnaire ; refus typé (`AucunCoude`) quand toutes les colonnes
sont neutres. Un côté observé qui bascule sans saut de pente (σ₁ nul ou au
niveau du bruit) n'est pas distingué : σ₁ = 0 donne un rapport nul (accepté),
un σ₁ de bruit donne `CoudeMultiple`. Cas sans objet au socle (σ₁ ≈ 21, P428).

**Lignes structurelles** (P428, P429 ; `macro`, § 1.1 (c)) : une coordonnée
dont la ligne de S⁻¹JS vaut c·e_i porte la valeur propre c, de vecteur
propre à gauche e_i ; le reste du spectre est celui de J privée de sa ligne
et de sa colonne (structure triangulaire par blocs). Au socle : pr, N^pa,
π*, ϱ̄_L et ϱ̄_D en 1 ; B_CB, B_H en 1/Γ̄ (racine de B_H déclarée, P429) ; Res,
T_{F,t−1} en 0 (`lignes_structurelles_du_socle`). Chaque ligne est contrôlée
avant la sortie, dans les deux régimes : hors diagonale ≤
`SEUIL_HORS_DIAGONALE`, |diag − c| ≤ `SEUIL_DIAGONALE`, sinon refus
(`LigneStructurelleNonTenue`). Leurs colonnes, hors du spectre réduit, sont
des différences centrées, avant du second ordre pour une coordonnée nulle sur
le sentier (bord de domaine : Res − h est refusé par le noyau) ; mesuré au
socle : |diag − c| ≤ 8,2e−11 à h = 1e−6 (pr) ; à h = 1e−7, le bruit
d'arrondi en ε/h l'approche du seuil (5,9e−10 mesuré en différence centrée,
1,7e−9 en différence avant).

**Pas des contrôles** (lecture appliquée par la session le 01/12/2026) : les
contrôles de P428 du point fixe, des lignes structurelles, du registre et du
coude sont faits au pas de l'outil, h = `PAS_RELATIF` = 1e−6 ; aux pas de
`PAS_DE_CONTROLE` (1e−5, 1e−7), `ecarts_au_pas` ne compare que ρ_c, λ* et
leur nature (critère de stabilité au pas de P428) : ces lectures sont faites
`controles=False`, contrôles mesurés et publiés mais sans refus (à 1e−7, le
seuil de 1e−9 des lignes structurelles est à l'échelle du bruit en ε/h ;
constat M2 d'`audit`). Les lignes y sortent comme au pas de l'outil : leur
structure (hors diagonale nulle) est une propriété de la carte, non du pas. À
tout autre pas, `lecture_du_socle`, `linearisations_du_registre` et
`ecart_du_registre` refusent `controles=False` (audit, m3 ; #234, point 2).
Le côté mêlé (`CoteIndetermine`) n'est pas un contrôle de P428 à seuil, mais
une condition de définition : sans côté lu, aucune colonne de régime n'existe
(ni J⁺, ni J⁻, ni σ₂/σ₁ à publier) ; il est refusé à tout pas, contrôles ou
non (#234, point 3).

**Racines déclarées** (P428 ; `macro`, § 1.3), identifiées sur la jacobienne
réduite de chaque régime : racine nominale, valeur propre 1, vecteur propre
**à droite** v_nom = S⁻¹x0 sur les coordonnées nominales (homogénéité de
degré 1 en nominal, ADR 0012, C1) ; racine de E^CB, valeur propre 1/Γ̄,
vecteur propre **à gauche** g = gradient mis à l'échelle de
E^CB = V^stock de la banque centrale, restreint aux coordonnées. Pour
chacune : une seule valeur propre à `SEUIL_VALEUR_PROPRE` de la valeur
déclarée, résidu du vecteur ≤ `SEUIL_VECTEUR_PROPRE` ; sinon
`RacineNonAttribuable` (rapport sans verdict sur la branche, exigences § 2.7).
**Contrôle de robustesse de l'attribution** (décision du mainteneur du
01/12/2026, #243, option 4 de `monnaie`), qui remplace le refus par
`SEPARATION` : si d'autres valeurs propres sont à moins de `SEPARATION` de c
(racine quasi double), ρ_c, λ* et sa nature sont recalculés pour chaque
attribution possible (chacune de ces valeurs propres retirée au lieu de la
valeur propre identifiée, pour chaque racine déclarée) ; la lecture de la
valeur propre identifiée est publiée si les écarts de ρ_c et de λ* restent
≤ `SEUIL_PAS` et la nature inchangée, avec la séparation et la mention
« racine quasi double, sans effet sur ρ_c » (`mention_de_separation`) ;
sinon `RacineNonAttribuable`. Aucun seuil nouveau ; sans racine quasi
double, le chemin de calcul est celui d'avant la décision. Le rayon ρ_c est le plus grand
module des valeurs propres restantes (sans dimension ; carte d'un pas au
point fixe, pas 0 depuis l'état initial résolu) ; λ* est la racine
dominante, publiée avec sa nature, sa demi-vie ln 0,5/ln |λ*| et sa période
2π/|arg λ*| en tours (1 tour = 1 pas = 1/n_a an).

**Contrôles disponibles** : résidu du point fixe ≤ `SEUIL_POINT_FIXE`, relatif
à l'échelle de famille (`PointFixeNonAtteint`) ; activité d'une variation de
paramètre, valeur relue = base × f exactement (`controler_activite`) ;
stabilité au pas, h ∈ `PAS_DE_CONTROLE` contre `PAS_RELATIF`, écart de ρ_c et
de λ* ≤ `SEUIL_PAS`, nature inchangée (`ecarts_au_pas`) ; concordance avec la
maquette alignée sur (L), |λ_moteur − λ_maquette| ≤ `SEUIL_MAQUETTE` sur les
`NOMBRE_DE_RACINES_COMPAREES` plus grandes racines de la lecture (c)
(`racines_de_la_maquette`, `ecart_a_la_maquette`) ; verdict de S1 à
`BANDE_D_INDETERMINATION` près (`verdict_s1`). Le contrôle du registre garde
h = 1e−6 et son seuil de 1e−7 (décision du mainteneur du 01/12/2026) ; sa
marge au socle est mince (6,9e−8 à π̄ = 10 %, régime de hausse, facteur
1,44, à λ_e = 2,5), due à l'arrondi sur la racine réelle −0,1919, mal
conditionnée sur la carte à 13 niveaux (κ = 9,3e2, contre 2,9e2 à 12 niveaux ;
publié par `tests/invariants/test_linearisation_du_socle.py`).
Aucune boucle n'itère jusqu'à un point fixe : une lecture coûte
4k + 2m + 3 évaluations de la carte (résidu du point fixe, F(x0) des
colonnes par régime et des colonnes structurelles, quatre points par colonne
réduite, deux par colonne structurelle) pour k colonnes réduites et m
colonnes structurelles, plus une pour les planchers : 164 au socle
(k = 36, m = 8) ; 2k + 1 pour `jacobienne`.
"""

from __future__ import annotations

import dataclasses
import importlib.util
import itertools
import math
import re
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from nations.etat import schema
from nations.moteur.conversions import facteur_par_pas
from nations.moteur.ordonnanceur import EntreesDuTour, executer_pas
from nations.moteur.ouverture import GRANDEURS_OUVERTURE
from nations.moteur.parametres import TauxDeCroissance, TauxDeFlux
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.observation.observateur import FinDePas

PAS_RELATIF = 1e-6  # pas des différences finies, relatif à l'échelle de chaque coordonnée
PAS_DE_CONTROLE = (1e-5, 1e-7)  # pas comparés à PAS_RELATIF (stabilité au pas, P428)
PLANCHER_TAUX = 0.01  # échelle plancher d'un taux, d'une fraction, d'une grandeur sans dimension

# Seuils du critère S1, approuvés avant l'essai (P428 ; `macro`, rang 1 de la ligne 15, § 1).
SEUIL_POINT_FIXE = 1e-12  # max |F(x0) − x0|/s, sans dimension (§ 1.4)
SEUIL_HORS_DIAGONALE = 1e-12  # ligne structurelle : hors diagonale de S⁻¹JS (§ 1.3)
SEUIL_DIAGONALE = 1e-9  # ligne structurelle : |diag − c| (§ 1.3)
SEUIL_VALEUR_PROPRE = 1e-8  # racine déclarée : |λ − c| d'une seule valeur propre (§ 1.3)
SEUIL_VECTEUR_PROPRE = 1e-7  # racine déclarée : ‖J v − c v‖/‖v‖ ou ‖g J − c g‖/‖g‖ (§ 1.3)
# Racine déclarée : en deçà, autre valeur propre voisine de c, attribution contrôlée (§ 1.3 ; #243).
SEPARATION = 1e-4
SEUIL_REGISTRE = 1e-7  # spectres de module > MODULE_DU_REGISTRE, 13 contre 12 niveaux (§ 1.1 (a))
MODULE_DU_REGISTRE = 1e-3
SEUIL_PAS = 1e-7  # |ρ_c(h) − ρ_c(1e−6)| et |λ*(h) − λ*(1e−6)| (§ 1.6 (b))
SEUIL_MAQUETTE = 1e-8  # |λ_moteur − λ_maquette| sur les cinq plus grandes racines (§ 1.5)
NOMBRE_DE_RACINES_COMPAREES = 5
BANDE_D_INDETERMINATION = 1e-6  # verdict « indéterminé » si |ρ_c − 1| ≤ 1e−6 (§ 1.4)
# Contrôle « un seul coude » (§ 1.2) : σ₂/σ₁ de J⁺ − J⁻ ; décision du mainteneur du 01/12/2026
# (précision de P428, avis de `macro`) ; bruit mesuré ≤ 3,4e−9 (σ₁ ≈ 21), trois π̄, trois pas.
SEUIL_RANG_UN = 1e-7
SEUIL_PARTIE_IMAGINAIRE = 1e-12  # racine complexe si |Im λ| > 1e−12 (comme la maquette)

REGIMES = ("hausse", "baisse")
# Variables du pas lues pour le côté du coude de T4 (`blocs/travail.py`) : N = N* en « hausse ».
VARIABLES_DU_COUDE = ("N_suivant", "N_etoile")

# Tendance de chaque unité sur un pas : (exposant de 1 + g_pr, de 1 + g_N, de 1 + π̄), le facteur
# étant [(1 + g_pr)^a (1 + g_N)^b (1 + π̄)^c]^{1/n_a} à l'arrondi près, composé comme le moteur
# (`facteur_de_tendance`). c = 1 : coordonnée nominale (racine nominale, `vecteur_nominal`).
FACTEURS_PAR_UNITE = {
    "u.m.": (1, 1, 1),
    "u.m. par pas": (1, 1, 1),
    "u.v.": (1, 1, 0),
    "u.v. par pas": (1, 1, 0),
    "u.v. par personne et par pas": (1, 0, 0),
    "personnes": (0, 1, 0),
    "u.m. par personne et par pas": (1, 0, 1),
    "u.m. par u.v.": (0, 0, 1),
    "fraction": (0, 0, 0),
    "sans dimension": (0, 0, 0),
    "par an, taux de croissance": (0, 0, 0),
    "par an, taux de flux": (0, 0, 0),
    "années": (0, 0, 0),
}

# Famille d'échelle de chaque unité (plancher de `Planchers`) ; unité absente : aucun plancher.
FAMILLES_D_ECHELLE = {
    "u.m.": "montant",
    "u.m. par pas": "montant",
    "u.v.": "volume",
    "u.v. par pas": "volume",
    "fraction": "taux",
    "sans dimension": "taux",
    "par an, taux de croissance": "taux",
    "par an, taux de flux": "taux",
    "années": "taux",
}


# Grandeurs d'ouverture du moteur lues pour la tendance réelle (#125, point 2) : conversions de
# paramètres, qui ne lisent pas l'état d'ouverture (`moteur/ouverture.py`).
FACTEURS_DU_MOTEUR = ("facteur_g_pr", "facteur_g_N", "facteur_g")


def facteurs_du_moteur(parametres: object) -> dict[str, float]:
    """`facteur_g_pr`, `facteur_g_N` et `facteur_g`, évalués par les fonctions du moteur, dans
    l'ordre de `GRANDEURS_OUVERTURE` (triangulaire : `facteur_g` lit les deux premiers), sur
    les tables de `parametres`. Ces fonctions ne lisent pas l'état d'ouverture (passé `None`) :
    une version du moteur qui l'y lirait lèverait ici, refus franc, jamais un autre facteur."""
    grandeurs: dict[str, float] = {}
    for grandeur in GRANDEURS_OUVERTURE:
        if grandeur.nom in FACTEURS_DU_MOTEUR:
            grandeurs[grandeur.nom] = grandeur.fonction(None, parametres, grandeurs)
    return grandeurs


def facteur_de_tendance(unite: str, parametres: object, pi_barre: float) -> float:
    """Facteur de tendance d'une grandeur de cette unité sur un pas, sur le sentier à π̄ :
    facteur réel du moteur selon (a, b) (1, f(g_pr), f(g_N) ou `facteur_g`), puis, si c = 1,
    multiplié par f(π̄), comme Γ^e = `facteur_g` · f(π*) dans le moteur."""
    if unite not in FACTEURS_PAR_UNITE:
        raise ValueError(f"unité {unite!r} : tendance non déclarée")
    a, b, c = FACTEURS_PAR_UNITE[unite]
    moteur = facteurs_du_moteur(parametres)
    reel = {(0, 0): 1.0, (1, 0): moteur["facteur_g_pr"], (0, 1): moteur["facteur_g_N"],
            (1, 1): moteur["facteur_g"]}[(a, b)]
    return reel * facteur_par_pas(TauxDeCroissance(pi_barre)) if c else reel


# --------------------------------------------------------------------------
# Refus typés
# --------------------------------------------------------------------------


class LinearisationRefusee(Exception):
    """Refus de l'outil : la linéarisation n'a pas de sens au sens de S1, jamais un résultat."""


class PointFixeNonAtteint(LinearisationRefusee):
    """Résidu du point fixe au-delà de `SEUIL_POINT_FIXE`."""


class CoteIndetermine(LinearisationRefusee):
    """Côté du régime de l'emploi mêlé sur un côté d'une colonne."""


class CoudeMultiple(LinearisationRefusee):
    """J⁺ − J⁻ n'est pas de rang 1 : plus d'un coude franchi."""


class AucunCoude(LinearisationRefusee):
    """Aucune colonne ne franchit le coude : T4 n'est pas à son coude au point linéarisé."""


class LigneStructurelleNonTenue(LinearisationRefusee):
    """Ligne structurelle hors de ses seuils : sa sortie de la carte n'est plus exacte."""


class RacineNonAttribuable(LinearisationRefusee):
    """Racine déclarée non identifiée : rapport sans verdict sur la branche (exigences § 2.7)."""


class VariationInactive(LinearisationRefusee):
    """Paramètre relu dans la table du moteur différent de la valeur variée."""


# --------------------------------------------------------------------------
# Carte d'un pas
# --------------------------------------------------------------------------


_MOTIF_DU_REGISTRE = re.compile(r"registre_prix\[(\d+)\]")


def nom_du_registre(u: int) -> str:
    """Nom de la coordonnée du niveau u du registre des prix, R_u = P_{t−1−u}."""
    return f"registre_prix[{u}]"


def niveau_du_registre(nom: str) -> int | None:
    """Niveau u d'une coordonnée du registre, None pour une variable d'état scalaire."""
    trouve = _MOTIF_DU_REGISTRE.fullmatch(nom)
    return int(trouve.group(1)) if trouve else None


def unite_de(nom: str) -> str:
    """Unité d'une coordonnée : celle du registre pour un niveau du registre."""
    return schema.VARIABLE["registre_prix" if niveau_du_registre(nom) is not None else nom].unite


def coordonnees_du_socle(n_a: int) -> tuple[str, ...]:
    """Les variables d'état scalaires du schéma hors V^flux (ordre du schéma), puis les n_a + 1
    niveaux du registre : coordonnées de la carte complète, lignes structurelles comprises."""
    flottants = tuple(v.nom for v in schema.VARIABLES
                      if v.type is float and v.nom not in cat.VALEUR_NETTE_FLUX.values())
    return flottants + tuple(nom_du_registre(u) for u in range(n_a + 1))


@dataclass(frozen=True)
class Planchers:
    """Planchers d'échelle par famille : montant (u.m., PIB du pas), volume (u.v., production
    du pas), taux (`PLANCHER_TAUX`)."""

    montant: float
    volume: float
    taux: float = PLANCHER_TAUX


class _ReleveDuPas:
    """Observateur d'un seul pas : variables du pas de la `FinDePas`."""

    __slots__ = ("variables",)

    def __init__(self) -> None:
        self.variables: dict[str, object] = {}

    def relever(self, evenement: object) -> None:
        if type(evenement) is FinDePas:
            self.variables = dict(evenement.variables_du_pas)


def planchers_du_pas(etat: object, ordonnanceur: object,
                     entrees: EntreesDuTour = EntreesDuTour((), ())) -> Planchers:
    """Planchers de famille lus sur le pas depuis `etat` : PIB du pas p v + ΔIN (montant,
    `scenarios/stationnaire.py`, PIB = p v + ΔIN) et production du pas y (volume), variables du
    pas `p`, `v`, `y` et IN d'ouverture et de clôture ; refus d'un plancher non strictement
    positif."""
    releve = _ReleveDuPas()
    suivant = executer_pas(etat, entrees, ordonnanceur, releve)
    v = releve.variables
    pib = float(v["p"]) * float(v["v"]) + (suivant.IN - etat.IN)
    y = float(v["y"])
    if not (pib > 0.0 and y > 0.0 and math.isfinite(pib) and math.isfinite(y)):
        raise ValueError(f"planchers non strictement positifs : PIB du pas {pib!r}, y {y!r}")
    return Planchers(pib, y)


def echelles_de_famille(noms: Sequence[str], x0: np.ndarray, planchers: Planchers) -> np.ndarray:
    """s_i = max(|x0_i| ; plancher de la famille de son unité) ; une coordonnée sans plancher et
    nulle (ou d'échelle non finie) est refusée."""
    echelle = np.empty(len(noms))
    for i, nom in enumerate(noms):
        unite = unite_de(nom)
        plancher = getattr(planchers, FAMILLES_D_ECHELLE[unite]) if unite in FAMILLES_D_ECHELLE \
            else 0.0
        echelle[i] = max(abs(float(x0[i])), plancher)
        if not (echelle[i] > 0.0 and math.isfinite(echelle[i])):
            raise ValueError(f"{nom!r} : échelle {echelle[i]!r}, ni valeur non nulle ni plancher")
    return echelle


@dataclass(frozen=True)
class Carte:
    """Carte d'un pas ramenée au sentier : noms, point d'ouverture x0, échelles, x ↦ x_{t+1}/f ;
    `avec_regime` : x ↦ (x_{t+1}/f, régime « hausse » réalisé), si la carte observe un coude."""

    noms: tuple[str, ...]
    x0: np.ndarray
    echelle: np.ndarray
    detendue: Callable[[np.ndarray], np.ndarray]
    avec_regime: Callable[[np.ndarray], tuple[np.ndarray, bool]] | None = None


def prix_precedent_sur_la_variete(parametres: object) -> Callable[[Mapping[str, float]], float]:
    """R_0 = P_{t−1} sur la variété que tient tout état produit par le moteur :
    f(g_pr) · W · exp(μ̃)/pr (P3, P_t = UC_t exp(μ̃_t) ; UC_t = W_t/pr_t ; pr avancé de f(g_pr)
    en phase 5). Recopie déclarée, réservée au contrôle du registre (carte à 12 niveaux)."""
    f_pr = facteurs_du_moteur(parametres)["facteur_g_pr"]
    return lambda champs: f_pr * champs["W"] * math.exp(champs["mu_tilde"]) / champs["pr"]


def carte_du_moteur(etat: object, ordonnanceur: object, noms: Sequence[str], pi_barre: float,
                    entrees: EntreesDuTour = EntreesDuTour((), ()), *,
                    planchers: Planchers | None = None,
                    prix_precedent: Callable[[Mapping[str, float]], float] | None = None) -> Carte:
    """Carte de `executer_pas` sur les coordonnées `noms` (variables d'état scalaires hors
    V^flux, recalculées, et niveaux du registre `registre_prix[u]`), autour de l'état
    d'ouverture `etat`, chaque coordonnée ramenée au sentier par le facteur de son unité, à
    l'échelle de sa famille (`planchers`, lus sur le pas par `planchers_du_pas` si absents).
    `prix_precedent` : R_0 recalculé des champs perturbés (contrôle du registre, R_0 hors des
    coordonnées). La carte observe le côté du coude de T4 (`avec_regime`)."""
    noms = tuple(noms)
    for nom in noms:
        u = niveau_du_registre(nom)
        if u is not None:
            if u >= len(etat.registre_prix) or (u == 0 and prix_precedent is not None):
                raise ValueError(f"{nom!r} : niveau du registre hors de la carte")
            continue
        variable = schema.VARIABLE.get(nom)
        if variable is None or variable.type is not float or nom in cat.VALEUR_NETTE_FLUX.values():
            raise ValueError(f"{nom!r} : variable d'état scalaire hors V^flux attendue")
    if len(set(noms)) != len(noms):
        raise ValueError("coordonnée en double")
    niveaux = [(i, niveau_du_registre(n)) for i, n in enumerate(noms)
               if niveau_du_registre(n) is not None]
    scalaires = [(i, n) for i, n in enumerate(noms) if niveau_du_registre(n) is None]
    facteurs = np.array([facteur_de_tendance(unite_de(n), ordonnanceur.parametres, pi_barre)
                         for n in noms])
    x0 = np.array([etat.registre_prix[niveau_du_registre(n)] if niveau_du_registre(n) is not None
                   else getattr(etat, n) for n in noms], dtype=float)
    if planchers is None:
        planchers = planchers_du_pas(etat, ordonnanceur, entrees)
    echelle = echelles_de_famille(noms, x0, planchers)

    def evaluer(x: np.ndarray) -> tuple[np.ndarray, dict[str, object]]:
        champs = {n: float(x[i]) for i, n in scalaires}
        positions = {p: champs.get(p, getattr(etat, p)) for p in cat.NOMS_POSTES}
        champs.update({cat.VALEUR_NETTE_FLUX[s]: idt.valeur_nette_stock(positions, s)
                       for s in cat.SECTEURS})
        if niveaux or prix_precedent is not None:
            registre = list(etat.registre_prix)
            for i, u in niveaux:
                registre[u] = float(x[i])
            if prix_precedent is not None:
                lus = {n: champs.get(n, getattr(etat, n)) for n in ("W", "mu_tilde", "pr")}
                registre[0] = prix_precedent(lus)
            champs["registre_prix"] = tuple(registre)
        releve = _ReleveDuPas()
        suivant = executer_pas(dataclasses.replace(etat, **champs), entrees, ordonnanceur, releve)
        y = np.array([suivant.registre_prix[niveau_du_registre(n)]
                      if niveau_du_registre(n) is not None else getattr(suivant, n)
                      for n in noms], dtype=float)
        return y / facteurs, releve.variables

    def avec_regime(x: np.ndarray) -> tuple[np.ndarray, bool]:
        y, variables = evaluer(x)
        if any(v not in variables for v in VARIABLES_DU_COUDE):
            raise LinearisationRefusee(f"variables du coude {VARIABLES_DU_COUDE} absentes du pas")
        return y, variables["N_suivant"] == variables["N_etoile"]

    return Carte(noms, x0, echelle, lambda x: evaluer(x)[0], avec_regime)


def residu_point_fixe(carte: Carte) -> float:
    """Plus grand écart du point fixe ramené au sentier, relatif à l'échelle de chaque
    coordonnée."""
    return float(np.max(np.abs(carte.detendue(carte.x0) - carte.x0) / carte.echelle))


def controler_point_fixe(carte: Carte, seuil: float = SEUIL_POINT_FIXE) -> float:
    """Résidu du point fixe, refusé au-delà de `seuil` (`PointFixeNonAtteint`)."""
    residu = residu_point_fixe(carte)
    if not residu <= seuil:
        raise PointFixeNonAtteint(f"résidu du point fixe {residu:.3e} > {seuil:.0e}")
    return residu


def _mise_a_l_echelle(jac: np.ndarray, echelle: np.ndarray, colonnes: Sequence[int]) -> np.ndarray:
    """S⁻¹ J S sur les colonnes retenues : J[i, j] s_j / s_i."""
    return jac * echelle[None, list(colonnes)] / echelle[:, None]


def jacobienne(carte: Carte, pas_relatif: float = PAS_RELATIF) -> np.ndarray:
    """Jacobienne de la carte ramenée au sentier au point x0, différences centrées, mise à
    l'échelle S⁻¹ J S (mêmes valeurs propres que J).

    Limite : la différence centrée évalue la carte en x0 ± h ; elle n'est pas définie au bord
    d'un domaine strict. Une variable nulle sur le sentier dont le domaine est x ≥ 0 (Res = 0,
    par exemple), perturbée de −h, fait arrêter le noyau (`DefautComptable`), refus franc qui
    remonte tel quel. Au socle, Res sort de la carte comme ligne structurelle
    (`linearisation_par_regime`)."""
    k = len(carte.x0)
    jac = np.empty((k, k))
    for j in range(k):
        h = pas_relatif * carte.echelle[j]
        e = np.zeros(k)
        e[j] = h
        jac[:, j] = (carte.detendue(carte.x0 + e) - carte.detendue(carte.x0 - e)) / (2.0 * h)
    return _mise_a_l_echelle(jac, carte.echelle, range(k))


def trier(valeurs: Sequence[complex]) -> np.ndarray:
    """Valeurs propres par module décroissant, puis parties réelle et imaginaire : ordre
    déterministe."""
    return np.array(sorted((complex(z) for z in valeurs), key=lambda z: (-abs(z), z.real, z.imag)),
                    dtype=complex)


def valeurs_propres(carte: Carte, pas_relatif: float = PAS_RELATIF) -> np.ndarray:
    """Valeurs propres de la jacobienne centrée, triées (`trier`)."""
    return trier(np.linalg.eigvals(jacobienne(carte, pas_relatif)))


# --------------------------------------------------------------------------
# Dérivées par régime de l'emploi et lignes structurelles
# --------------------------------------------------------------------------


COTES = ("hausse à droite", "hausse à gauche", "neutre")


@dataclass(frozen=True)
class JacobiennesParRegime:
    """Colonnes `colonnes` de S⁻¹JS (toutes les lignes) : par régime, J⁺ et J⁻ (différences
    unilatérales du second ordre), côté de chaque colonne (`COTES`), σ₂/σ₁ de J⁺ − J⁻."""

    colonnes: tuple[int, ...]
    hausse: np.ndarray
    baisse: np.ndarray
    plus: np.ndarray
    moins: np.ndarray
    cotes: tuple[str, ...]
    rapport_rang_un: float


def jacobiennes_par_regime(carte: Carte, colonnes: Sequence[int] | None = None,
                           pas_relatif: float = PAS_RELATIF,
                           seuil_rang_un: float = SEUIL_RANG_UN,
                           controles: bool = True) -> JacobiennesParRegime:
    """Colonnes de la jacobienne par régime de l'emploi (P428 ; `macro`, § 1.2) : côté lu aux
    points x0 ± h e_j et x0 ± 2h e_j (`Carte.avec_regime`) ; différence unilatérale du second
    ordre du côté où chaque régime est réalisé ; colonne neutre (quatre points du même régime) :
    différence centrée, commune. Refus à tout pas, contrôles ou non (conditions de définition,
    non contrôles de P428 : sans elles, aucune colonne de régime n'existe ; #234, point 3) :
    aucune colonne (`LinearisationRefusee`) ; côté mêlé (`CoteIndetermine`). Si `controles`,
    aucune colonne au coude (`AucunCoude`) ou J⁺ − J⁻ de rang supérieur à 1,
    σ₂ > `seuil_rang_un` σ₁ (`CoudeMultiple`) ; sans `controles` (pas de stabilité au pas),
    σ₂/σ₁ est mesuré et rendu, sans refus."""
    if carte.avec_regime is None:
        raise LinearisationRefusee("carte sans observation du coude")
    k = len(carte.x0)
    colonnes = tuple(range(k)) if colonnes is None else tuple(colonnes)
    if not colonnes:
        raise LinearisationRefusee("aucune colonne à dériver par régime (audit, m4)")
    f0, _ = carte.avec_regime(carte.x0)
    m = len(colonnes)
    plus, moins, centree = (np.empty((k, m)) for _ in range(3))
    hausse, baisse = np.empty((k, m)), np.empty((k, m))
    cotes = []
    for q, j in enumerate(colonnes):
        h = pas_relatif * carte.echelle[j]
        e = np.zeros(k)
        e[j] = 1.0
        (p1, a1), (p2, a2) = (carte.avec_regime(carte.x0 + c * h * e) for c in (1.0, 2.0))
        (m1, b1), (m2, b2) = (carte.avec_regime(carte.x0 - c * h * e) for c in (1.0, 2.0))
        # (−3F(x0) + 4F(x0 ± h) − F(x0 ± 2h))/(±2h), écrite en écarts à F(x0) : nulle exactement
        # si la coordonnée ne bouge pas (la forme développée laisse un résidu d'arrondi ~ulp/h).
        plus[:, q] = (4.0 * (p1 - f0) - (p2 - f0)) / (2.0 * h)
        moins[:, q] = -(4.0 * (m1 - f0) - (m2 - f0)) / (2.0 * h)
        centree[:, q] = (p1 - m1) / (2.0 * h)
        if a1 == a2 == b1 == b2:
            cote = "neutre"
            hausse[:, q] = baisse[:, q] = centree[:, q]
        elif a1 and a2 and not (b1 or b2):
            cote = "hausse à droite"
            hausse[:, q], baisse[:, q] = plus[:, q], moins[:, q]
        elif b1 and b2 and not (a1 or a2):
            cote = "hausse à gauche"
            hausse[:, q], baisse[:, q] = moins[:, q], plus[:, q]
        else:
            raise CoteIndetermine(f"colonne {carte.noms[j]!r} : régimes (+h, +2h, −h, −2h) = "
                                  f"{(a1, a2, b1, b2)} (« hausse » = True)")
        cotes.append(cote)
    echelles = [_mise_a_l_echelle(a, carte.echelle, colonnes)
                for a in (hausse, baisse, plus, moins)]
    sigma = np.linalg.svd(echelles[2] - echelles[3], compute_uv=False)
    rapport = float(sigma[1] / sigma[0]) if len(sigma) > 1 and sigma[0] > 0.0 else 0.0
    if controles and all(c == "neutre" for c in cotes):
        raise AucunCoude(f"aucune colonne ne franchit le coude (σ₁ = {sigma[0]:.3e})")
    if controles and not rapport <= seuil_rang_un:
        raise CoudeMultiple(f"σ₂/σ₁ de J⁺ − J⁻ = {rapport:.3e} > {seuil_rang_un:.0e} "
                            f"(σ₁ = {sigma[0]:.3e}, σ₂ = {sigma[1]:.3e})")
    return JacobiennesParRegime(colonnes, *echelles, tuple(cotes), rapport)


def colonnes_hors_spectre(carte: Carte, colonnes: Sequence[int],
                          pas_relatif: float = PAS_RELATIF) -> np.ndarray:
    """Colonnes de S⁻¹JS des lignes structurelles, hors du spectre réduit : différence centrée ;
    pour une coordonnée nulle en x0 (bord de domaine possible : Res − h est refusé par le
    noyau), différence avant du second ordre (−3F(x0) + 4F(x0 + h e_j) − F(x0 + 2h e_j))/(2h),
    écrite en écarts à F(x0)."""
    k = len(carte.x0)
    f0 = carte.detendue(carte.x0)
    jac = np.empty((k, len(colonnes)))
    for q, j in enumerate(colonnes):
        h = pas_relatif * carte.echelle[j]
        e = np.zeros(k)
        e[j] = h
        if carte.x0[j] == 0.0:
            jac[:, q] = (4.0 * (carte.detendue(carte.x0 + e) - f0)
                         - (carte.detendue(carte.x0 + 2.0 * e) - f0)) / (2.0 * h)
        else:
            jac[:, q] = (carte.detendue(carte.x0 + e) - carte.detendue(carte.x0 - e)) / (2.0 * h)
    return _mise_a_l_echelle(jac, carte.echelle, colonnes)


@dataclass(frozen=True)
class LigneStructurelle:
    """Ligne structurelle contrôlée : valeur propre c, pire hors diagonale et pire |diag − c|
    des deux régimes."""

    nom: str
    valeur: float
    hors_diagonale: float
    ecart_diagonale: float


@dataclass(frozen=True)
class LinearisationParRegime:
    """Jacobiennes réduites (lignes structurelles sorties) de chaque régime, sur les
    coordonnées `noms` (x0, échelles), avec les contrôles qui les fondent."""

    noms: tuple[str, ...]
    x0: np.ndarray
    echelle: np.ndarray
    hausse: np.ndarray
    baisse: np.ndarray
    cotes: tuple[str, ...]
    rapport_rang_un: float
    residu: float
    structurelles: tuple[LigneStructurelle, ...]

    def jacobienne(self, regime: str) -> np.ndarray:
        if regime not in REGIMES:
            raise ValueError(f"régime {regime!r}")
        return self.hausse if regime == "hausse" else self.baisse


def linearisation_par_regime(carte: Carte, structurelles: Mapping[str, float],
                             pas_relatif: float = PAS_RELATIF,
                             controles: bool = True) -> LinearisationParRegime:
    """Point fixe contrôlé ; jacobiennes par régime sur les coordonnées hors des lignes
    structurelles ; colonnes structurelles (`colonnes_hors_spectre`) ; chaque ligne structurelle
    (nom → c) contrôlée dans les deux régimes, hors diagonale ≤ `SEUIL_HORS_DIAGONALE` et
    |diag − c| ≤ `SEUIL_DIAGONALE`, puis sortie exacte de la carte (ligne et colonne).
    `controles=False` (lectures aux pas de `PAS_DE_CONTROLE`, `ecarts_au_pas`) : résidu, lignes
    structurelles et coude mesurés et rendus, sans refus ; le côté mêlé (`CoteIndetermine`) reste
    refusé, condition de définition des colonnes de régime (`jacobiennes_par_regime`)."""
    inconnues = sorted(set(structurelles) - set(carte.noms))
    if inconnues:
        raise ValueError(f"lignes structurelles hors de la carte : {inconnues}")
    residu = controler_point_fixe(carte) if controles else residu_point_fixe(carte)
    k = len(carte.noms)
    indices_s = [i for i, n in enumerate(carte.noms) if n in structurelles]
    indices_r = [i for i, n in enumerate(carte.noms) if n not in structurelles]
    regimes = jacobiennes_par_regime(carte, indices_r, pas_relatif, controles=controles)
    avant = colonnes_hors_spectre(carte, indices_s, pas_relatif)
    completes = {}
    for regime, colonnes in (("hausse", regimes.hausse), ("baisse", regimes.baisse)):
        jac = np.empty((k, k))
        jac[:, indices_r] = colonnes
        jac[:, indices_s] = avant
        completes[regime] = jac
    lignes = []
    for i in indices_s:
        nom, c = carte.noms[i], float(structurelles[carte.noms[i]])
        hors = max(float(np.max(np.abs(np.delete(jac[i], i)))) for jac in completes.values())
        ecart = max(abs(float(jac[i, i]) - c) for jac in completes.values())
        if controles and not (hors <= SEUIL_HORS_DIAGONALE and ecart <= SEUIL_DIAGONALE):
            raise LigneStructurelleNonTenue(
                f"{nom!r} : hors diagonale {hors:.3e} (seuil {SEUIL_HORS_DIAGONALE:.0e}), "
                f"|diag − c| {ecart:.3e} (seuil {SEUIL_DIAGONALE:.0e}), c = {c!r}")
        lignes.append(LigneStructurelle(nom, c, hors, ecart))
    reduites = {regime: jac[np.ix_(indices_r, indices_r)] for regime, jac in completes.items()}
    return LinearisationParRegime(
        tuple(carte.noms[i] for i in indices_r), carte.x0[indices_r], carte.echelle[indices_r],
        reduites["hausse"], reduites["baisse"], regimes.cotes, regimes.rapport_rang_un, residu,
        tuple(lignes))


# --------------------------------------------------------------------------
# Racines déclarées et rayon
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class RacineDeclaree:
    """Racine déclarée : valeur c et vecteur propre (coordonnées mises à l'échelle), à droite
    (J v = c v) ou à gauche (g J = c g)."""

    nom: str
    valeur: float
    vecteur: np.ndarray
    cote: str  # « droite » ou « gauche »


@dataclass(frozen=True)
class Identification:
    """Racine déclarée identifiée : valeur propre retenue, |λ − c|, résidu du vecteur,
    distance minimale des autres valeurs propres à c, indices des valeurs propres à moins de
    `SEPARATION` de c (racine quasi double si non vide ; #243)."""

    nom: str
    valeur_propre: complex
    ecart: float
    residu_vecteur: float
    separation: float
    voisines: tuple[int, ...]

    @property
    def quasi_double(self) -> bool:
        """Autre valeur propre à moins de `SEPARATION` de c : attribution contrôlée (#243)."""
        return bool(self.voisines)


def mention_de_separation(ident: Identification) -> str:
    """Séparation publiée d'une racine déclarée, avec la mention « racine quasi double, sans
    effet sur ρ_c » si elle est sous `SEPARATION` (décision du 01/12/2026, #243) : la lecture
    n'est alors rendue que si le contrôle de robustesse de `lire_rayon` l'a tenue."""
    texte = f"{ident.nom} : séparation {ident.separation:.3e}"
    return texte + (" (racine quasi double, sans effet sur ρ_c)" if ident.quasi_double else "")


def identifier(jac: np.ndarray, valeurs: np.ndarray, racine: RacineDeclaree) -> int:
    """Indice dans `valeurs` (valeurs propres de `jac`) de la racine déclarée : une seule valeur
    propre à `SEUIL_VALEUR_PROPRE` de c, résidu du vecteur ≤ `SEUIL_VECTEUR_PROPRE` ; sinon
    `RacineNonAttribuable`. Une autre valeur propre à moins de `SEPARATION` de c n'est pas un
    refus ici : `lire_rayon` contrôle la robustesse de l'attribution (#243)."""
    return _identifier(jac, valeurs, racine)[0]


def _identifier(jac: np.ndarray, valeurs: np.ndarray,
                racine: RacineDeclaree) -> tuple[int, Identification]:
    if racine.cote not in ("droite", "gauche"):
        raise ValueError(f"côté {racine.cote!r}")
    c, v = racine.valeur, np.asarray(racine.vecteur, dtype=float)
    distances = np.abs(valeurs - c)
    candidates = np.flatnonzero(distances <= SEUIL_VALEUR_PROPRE)
    if len(candidates) != 1:
        raise RacineNonAttribuable(f"{racine.nom} : {len(candidates)} valeurs propres à "
                                   f"{SEUIL_VALEUR_PROPRE:.0e} de {c!r} (une attendue)")
    i = int(candidates[0])
    image = jac @ v if racine.cote == "droite" else v @ jac
    residu = float(np.linalg.norm(image - c * v) / np.linalg.norm(v))
    separation = float(np.min(np.delete(distances, i))) if len(valeurs) > 1 else math.inf
    if not residu <= SEUIL_VECTEUR_PROPRE:
        raise RacineNonAttribuable(f"{racine.nom} : résidu du vecteur propre à {racine.cote} "
                                   f"{residu:.3e} > {SEUIL_VECTEUR_PROPRE:.0e}")
    if math.isnan(separation):
        raise RacineNonAttribuable(f"{racine.nom} : séparation non définie (valeur propre NaN)")
    voisines = tuple(int(j) for j in np.flatnonzero(distances < SEPARATION) if j != i)
    return i, Identification(racine.nom, complex(valeurs[i]), float(distances[i]), residu,
                             separation, voisines)


def nature_racine(z: complex) -> tuple[str, float | None]:
    """Nature d'une racine et période en tours : complexe (2π/|arg λ|), réelle négative (2),
    réelle positive (aucune)."""
    if abs(z.imag) > SEUIL_PARTIE_IMAGINAIRE:
        return "complexe", 2.0 * math.pi / abs(math.atan2(z.imag, z.real))
    return ("réelle négative", 2.0) if z.real < 0 else ("réelle positive", None)


def demi_vie(rayon: float) -> float | None:
    """ln 0,5/ln ρ en tours, si 0 < ρ < 1."""
    return math.log(0.5) / math.log(rayon) if 0.0 < rayon < 1.0 else None


@dataclass(frozen=True)
class Lecture:
    """Rayon hors des racines déclarées : identifications, valeurs propres restantes triées,
    ρ_c, λ*, nature, période et demi-vie en tours ; plus grand écart de ρ_c et de λ* entre les
    attributions possibles d'une racine quasi double (0 sans racine quasi double ; #243)."""

    identifications: tuple[Identification, ...]
    restantes: np.ndarray
    rayon: float
    racine: complex
    nature: str
    periode: float | None
    demi_vie: float | None
    ecart_d_attribution: float


def lire_rayon(jac: np.ndarray, racines: Sequence[RacineDeclaree]) -> Lecture:
    """Identifie chaque racine déclarée (`identifier`), les retire, et lit le rayon des valeurs
    propres restantes. Racine quasi double (autre valeur propre à moins de `SEPARATION` de c) :
    contrôle de robustesse de l'attribution (décision du 01/12/2026, #243) — ρ_c, λ* et sa
    nature sont recalculés pour chaque autre attribution possible (produit des candidates de
    chaque racine, sans valeur propre attribuée deux fois) ; un écart de ρ_c ou de λ* au-delà
    de `SEUIL_PAS`, ou une nature changée, est un refus (`RacineNonAttribuable`). La lecture
    publiée est celle des valeurs propres identifiées, calculée comme sans racine quasi double."""
    valeurs = np.linalg.eigvals(jac)
    retirees, identifications = [], []
    for racine in racines:
        i, ident = _identifier(jac, valeurs, racine)
        if i in retirees:
            raise RacineNonAttribuable(f"{racine.nom} : valeur propre déjà attribuée")
        retirees.append(i)
        identifications.append(ident)
    restantes = trier(np.delete(valeurs, retirees))
    lam = complex(restantes[0])
    nature, periode = nature_racine(lam)
    ecart = 0.0
    candidates = [(i,) + ident.voisines for i, ident in zip(retirees, identifications)]
    for attribution in itertools.islice(itertools.product(*candidates), 1, None):
        if len(set(attribution)) < len(attribution):
            continue  # une valeur propre attribuée à deux racines : attribution impossible
        autre = complex(trier(np.delete(valeurs, list(attribution)))[0])
        ecart = max(ecart, abs(abs(autre) - abs(lam)), abs(autre - lam))
        if not ecart <= SEUIL_PAS or nature_racine(autre)[0] != nature:
            raise RacineNonAttribuable(
                f"racine quasi double : attribution {attribution} au lieu de {tuple(retirees)}, "
                f"écart de ρ_c ou de λ* {ecart:.3e} (seuil {SEUIL_PAS:.0e}), nature "
                f"{nature_racine(autre)[0]} contre {nature}")
    return Lecture(tuple(identifications), restantes, abs(lam), lam, nature, periode,
                   demi_vie(abs(lam)), ecart)


def vecteur_nominal(noms: Sequence[str], x0: np.ndarray, echelle: np.ndarray) -> np.ndarray:
    """v_nom = S⁻¹x0 sur les coordonnées nominales (exposant de π̄ égal à 1, registre compris),
    0 ailleurs : vecteur propre à droite de valeur propre 1 (homogénéité de degré 1)."""
    nominal = np.array([FACTEURS_PAR_UNITE[unite_de(n)][2] == 1 for n in noms])
    return np.where(nominal, x0 / echelle, 0.0)


def gradient_de_valeur_nette(noms: Sequence[str], echelle: np.ndarray, secteur: str) -> np.ndarray:
    """Gradient mis à l'échelle (g_i s_i) de V^stock du secteur sur les coordonnées, lu sur
    `identites.valeur_nette_stock` (linéaire en les positions), 0 hors des positions."""
    nulles = dict.fromkeys(cat.NOMS_POSTES, 0.0)
    base = idt.valeur_nette_stock(nulles, secteur)
    g = np.array([idt.valeur_nette_stock({**nulles, n: 1.0}, secteur) - base
                  if n in cat.NOMS_POSTES else 0.0 for n in noms])
    return g * echelle


# --------------------------------------------------------------------------
# Lecture de S1 sur le socle
# --------------------------------------------------------------------------


def lignes_structurelles_du_socle(parametres: object, pi_barre: float) -> dict[str, float]:
    """Lignes structurelles du socle et leur valeur propre (P428, P429) : pr, N^pa, π*, ϱ̄_L,
    ϱ̄_D (#340) en 1 ; B_CB, B_H en 1/Γ̄ (Γ̄ lu par `facteur_de_tendance`) ; Res, T_{F,t−1} en 0."""
    inverse = 1.0 / facteur_de_tendance("u.m.", parametres, pi_barre)
    return {"pr": 1.0, "N_pa": 1.0, "pi_etoile": 1.0, "varrho_bar_L": 1.0, "varrho_bar_D": 1.0,
            "B_CB": inverse, "B_H": inverse, "Res": 0.0, "T_F_m1": 0.0}


@dataclass(frozen=True)
class LectureDuSocle:
    """Lecture de S1 d'une branche à π̄ : linéarisation par régime, lecture de chaque régime,
    1/Γ̄, racines déclarées (lignes structurelles, puis nominale et E^CB identifiées)."""

    pi_barre: float
    inverse_gamma: float
    linearisation: LinearisationParRegime
    lectures: Mapping[str, Lecture]

    @property
    def rayon(self) -> float:
        """ρ_c, pire des deux régimes."""
        return max(self.lectures[r].rayon for r in REGIMES)


def racines_du_socle(lin: LinearisationParRegime,
                     inverse_gamma: float) -> tuple[RacineDeclaree, ...]:
    """Racine nominale (1, à droite, `vecteur_nominal`) et racine de E^CB (1/Γ̄, à gauche,
    gradient de V^stock de la banque centrale) sur les coordonnées réduites."""
    return (RacineDeclaree("nominale", 1.0, vecteur_nominal(lin.noms, lin.x0, lin.echelle),
                           "droite"),
            RacineDeclaree("E^CB", inverse_gamma,
                           gradient_de_valeur_nette(lin.noms, lin.echelle, "banque_centrale"),
                           "gauche"))


def _garder_les_controles(pas_relatif: float, controles: bool, objet: str) -> None:
    """Garde des contrôles de P428 (audit, m3 ; #234, point 2) : `controles=False` n'est admis
    qu'aux pas de `PAS_DE_CONTROLE`, sinon `ValueError`."""
    if not controles and pas_relatif not in PAS_DE_CONTROLE:
        raise ValueError(f"{objet} au pas {pas_relatif!r} sans les contrôles de P428 : "
                         f"refusée (admise aux seuls pas de PAS_DE_CONTROLE {PAS_DE_CONTROLE})")


def lecture_du_socle(etat: object, ordonnanceur: object, pi_barre: float,
                     entrees: EntreesDuTour = EntreesDuTour((), ()),
                     pas_relatif: float = PAS_RELATIF, *, controles: bool = True) -> LectureDuSocle:
    """S1 sur une branche : carte à `coordonnees_du_socle` (32 variables, 13 niveaux du
    registre), lignes structurelles sorties (`lignes_structurelles_du_socle`), soit 36
    coordonnées réduites, racines nominale et de E^CB identifiées, rayon de chaque régime.
    `controles` : voir `linearisation_par_regime` (les racines déclarées restent identifiées
    à leurs seuils à tout pas). Les contrôles de P428 sont obligatoires à tout pas hors de
    `PAS_DE_CONTROLE` : `controles=False` n'est admis qu'à ces pas (`ecarts_au_pas`), pour
    qu'aucune lecture publiée ne contourne les refus (audit, m3)."""
    _garder_les_controles(pas_relatif, controles, "lecture du socle")
    carte = carte_du_moteur(etat, ordonnanceur, coordonnees_du_socle(len(etat.registre_prix) - 1),
                            pi_barre, entrees)
    structurelles = lignes_structurelles_du_socle(ordonnanceur.parametres, pi_barre)
    lin = linearisation_par_regime(carte, structurelles, pas_relatif, controles)
    inverse = structurelles["B_CB"]
    racines = racines_du_socle(lin, inverse)
    return LectureDuSocle(pi_barre, inverse, lin,
                          {r: lire_rayon(lin.jacobienne(r), racines) for r in REGIMES})


def appariement_de_spectres(a: Sequence[complex], b: Sequence[complex],
                            module_minimal: float = MODULE_DU_REGISTRE
                            ) -> list[tuple[float, complex, complex]] | None:
    """Valeurs propres de module > `module_minimal` de deux spectres, appariées par plus proche
    voisin dans l'ordre de `trier` : (distance, λ de a, λ de b) ; None si leurs nombres
    diffèrent."""
    gardes_a = [z for z in trier(a) if abs(z) > module_minimal]
    gardes_b = [z for z in trier(b) if abs(z) > module_minimal]
    if len(gardes_a) != len(gardes_b):
        return None
    paires = []
    for z in gardes_a:
        j = min(range(len(gardes_b)), key=lambda q: (abs(gardes_b[q] - z), q))
        w = gardes_b.pop(j)
        paires.append((float(abs(w - z)), complex(z), complex(w)))
    return paires


def ecart_de_spectres(a: Sequence[complex], b: Sequence[complex],
                      module_minimal: float = MODULE_DU_REGISTRE) -> float:
    """Plus grande distance de `appariement_de_spectres` ; infini si les nombres diffèrent."""
    paires = appariement_de_spectres(a, b, module_minimal)
    return math.inf if paires is None else max((d for d, _, _ in paires), default=0.0)


def conditionnement(jac: np.ndarray, valeur: complex) -> tuple[complex, float]:
    """Valeur propre de `jac` la plus proche de `valeur` et son conditionnement
    κ = ‖u‖ ‖v‖/|uᵀv| (u, v : vecteurs propres à gauche et à droite) : sensibilité de la valeur
    propre à une perturbation de la matrice (publication de la marge du registre)."""
    w, droite = np.linalg.eig(jac)
    wg, gauche = np.linalg.eig(jac.T)
    i = int(np.argmin(np.abs(w - valeur)))
    j = int(np.argmin(np.abs(wg - w[i])))
    u, v = gauche[:, j], droite[:, i]
    return complex(w[i]), float(np.linalg.norm(u) * np.linalg.norm(v) / abs(u @ v))


def linearisations_du_registre(etat: object, ordonnanceur: object, pi_barre: float,
                               entrees: EntreesDuTour = EntreesDuTour((), ()),
                               pas_relatif: float = PAS_RELATIF, *, controles: bool = True
                               ) -> tuple[LinearisationParRegime, LinearisationParRegime]:
    """Linéarisations réduites à 13 niveaux du registre et à 12 niveaux, R_0 sur la variété
    (`prix_precedent_sur_la_variete`), mêmes planchers, contrôles de P428 compris. `controles` :
    voir `linearisation_par_regime` ; `controles=False` n'est admis qu'aux pas de
    `PAS_DE_CONTROLE`, même garde que `lecture_du_socle` (#234, point 2)."""
    _garder_les_controles(pas_relatif, controles, "linéarisations du registre")
    tous = coordonnees_du_socle(len(etat.registre_prix) - 1)
    structurelles = lignes_structurelles_du_socle(ordonnanceur.parametres, pi_barre)
    planchers = planchers_du_pas(etat, ordonnanceur, entrees)
    treize = linearisation_par_regime(
        carte_du_moteur(etat, ordonnanceur, tous, pi_barre, entrees, planchers=planchers),
        structurelles, pas_relatif, controles)
    douze = linearisation_par_regime(
        carte_du_moteur(etat, ordonnanceur, tuple(n for n in tous if n != nom_du_registre(0)),
                        pi_barre, entrees, planchers=planchers,
                        prix_precedent=prix_precedent_sur_la_variete(ordonnanceur.parametres)),
        structurelles, pas_relatif, controles)
    return treize, douze


def ecart_du_registre(etat: object, ordonnanceur: object, pi_barre: float,
                      entrees: EntreesDuTour = EntreesDuTour((), ()),
                      pas_relatif: float = PAS_RELATIF, *, controles: bool = True
                      ) -> dict[str, float]:
    """Contrôle du registre (P428 ; `macro`, § 1.1 (a)), par régime : écart des spectres de
    module > `MODULE_DU_REGISTRE` des jacobiennes réduites à 13 niveaux et à 12 niveaux, R_0 sur
    la variété ; seuil `SEUIL_REGISTRE`, au pas de l'outil (décision du 01/12/2026).
    `controles` : voir `linearisations_du_registre` (écart d'information aux pas de
    `PAS_DE_CONTROLE`, sans refus de P428)."""
    treize, douze = linearisations_du_registre(etat, ordonnanceur, pi_barre, entrees,
                                               pas_relatif, controles=controles)
    return {r: ecart_de_spectres(np.linalg.eigvals(treize.jacobienne(r)),
                                 np.linalg.eigvals(douze.jacobienne(r))) for r in REGIMES}


@dataclass(frozen=True)
class EcartsAuPas:
    """Stabilité au pas : pire |ρ_c(h) − ρ_c(h_ref)| et |λ*(h) − λ*(h_ref)| sur les pas et les
    régimes, nature de λ* inchangée."""

    rayon: float
    racine: float
    nature_inchangee: bool


def ecarts_au_pas(lire: Callable[[float, bool], LectureDuSocle],
                  pas: Sequence[float] = PAS_DE_CONTROLE,
                  reference: float = PAS_RELATIF) -> EcartsAuPas:
    """Écarts de ρ_c et de λ* de chaque régime entre les pas `pas` et le pas de `reference`
    (P428 ; `macro`, § 1.6 (b)) ; `lire(h, controles)` : lecture de la branche au pas relatif h,
    appelée avec `controles=True` au pas de référence, `False` aux autres pas (seuls ρ_c, λ* et
    leur nature y sont comparés)."""
    base = lire(reference, True)
    pire_rayon = pire_racine = 0.0
    nature = True
    for h in pas:
        autre = lire(h, False)
        for r in REGIMES:
            a, b = base.lectures[r], autre.lectures[r]
            pire_rayon = max(pire_rayon, abs(a.rayon - b.rayon))
            pire_racine = max(pire_racine, abs(a.racine - b.racine))
            nature = nature and a.nature == b.nature
    return EcartsAuPas(pire_rayon, pire_racine, nature)


def ecart_a_la_maquette(lecture: Lecture, racines_maquette: Sequence[complex],
                        nombre: int = NOMBRE_DE_RACINES_COMPAREES) -> float:
    """max |λ_i(moteur) − λ_i(maquette)| sur les `nombre` plus grandes racines restantes, dans
    l'ordre de `trier` (P428 ; `macro`, § 1.5).

    Limite déclarée : sur une branche à racine quasi double, `lecture.restantes` est celle de
    l'attribution identifiée ; `lire_rayon` ne contrôle la robustesse de l'attribution que sur ρ_c
    et λ* (première restante), non sur les suivantes, qu'une autre attribution peut déplacer
    jusqu'à `SEPARATION`, au-dessus de `SEUIL_MAQUETTE`. L'écart rendu vaut pour l'attribution
    identifiée (`lecture.identifications`, `ecart_d_attribution`)."""
    moteur, maquette = trier(lecture.restantes)[:nombre], trier(racines_maquette)[:nombre]
    if len(moteur) < nombre or len(maquette) < nombre:
        raise ValueError(f"moins de {nombre} racines à comparer")
    return float(np.max(np.abs(moteur - maquette)))


def _maquette():
    """Module `outils/maquette_conjointe.py`, voisin, chargé par son chemin."""
    nom = "maquette_conjointe"
    if nom not in sys.modules:
        chemin = Path(__file__).resolve().parent / (nom + ".py")
        spec = importlib.util.spec_from_file_location(nom, chemin)
        module = importlib.util.module_from_spec(spec)
        sys.modules[nom] = module
        spec.loader.exec_module(module)
    return sys.modules[nom]


def racines_de_la_maquette(pi_barre: float, regime: str) -> np.ndarray:
    """Valeurs propres de la lecture (c) de la maquette du socle, table T1, à π̄ : spectre sur
    la variété des identités, hors de la racine nominale et des racines à
    `TOL_RACINE_MULTIPLE` de 1/Γ̄, triées (`trier`)."""
    mq = _maquette()
    _, variete, _, inverse = mq.jacobiennes_socle(pi_barre, regime)
    restantes = [z for z in mq._sans_nominale(np.linalg.eigvals(variete))
                 if abs(z - inverse) > mq.TOL_RACINE_MULTIPLE]
    return trier(restantes)


def verdict_s1(rayon: float) -> str:
    """Verdict de S1 sur un rayon (P428) : « < 1 » si ρ_c < 1 − 1e−6 ; « non tenu » si
    ρ_c ≥ 1 + 1e−6 ; « indéterminé » dans la bande (rapport au mainteneur). Un rayon non fini
    (NaN, ±∞) n'est pas une lecture : refus (`LinearisationRefusee` ; #234, point 4), testé en
    premier (NaN échoue aux deux comparaisons et tomberait dans la bande)."""
    if not math.isfinite(rayon):
        raise LinearisationRefusee(f"rayon {rayon!r} non fini : aucun verdict de S1")
    if rayon < 1.0 - BANDE_D_INDETERMINATION:
        return "< 1"
    if rayon >= 1.0 + BANDE_D_INDETERMINATION:
        return "non tenu"
    return "indéterminé"


# --------------------------------------------------------------------------
# Contrôle d'activité d'une variation de paramètre
# --------------------------------------------------------------------------


def valeur_relue(parametres: object, radical: str, nom: str) -> float:
    """Valeur du paramètre `nom` de la table `radical`, relue dans l'ensemble du moteur (un taux
    annuel par sa valeur)."""
    champ = getattr(getattr(parametres, radical), nom)
    return champ.valeur if isinstance(champ, (TauxDeFlux, TauxDeCroissance)) else champ


def controler_activite(parametres: object, attendues: Mapping[tuple[str, str], float]) -> None:
    """Contrôle d'activité (P428) : chaque valeur relue (`valeur_relue`) égale exactement la
    valeur variée attendue (base × f), sinon `VariationInactive`. Une vitesse ne change pas le
    point fixe : le résidu ne prouve pas que la variation a été appliquée."""
    for (radical, nom), attendu in sorted(attendues.items()):
        lu = valeur_relue(parametres, radical, nom)
        if lu != attendu:
            raise VariationInactive(f"{radical}.{nom} : relu {lu!r}, attendu {attendu!r}")

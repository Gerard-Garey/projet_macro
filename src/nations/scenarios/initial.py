"""État initial résolu du moteur : adaptateur des tables vers le résolveur (ADR 0015, point 9).

`etat_initial(parametres, normalisation, *, identifiant, graine)` lit les
entrées du résolveur en formes fermées (`nations.scenarios.stationnaire`) sur
les tables du moteur (`nations.moteur.entrees_des_formes`), y applique en clair les
conventions de sélection de l'état initial (point 10), refuse un état dont une
condition d'existence est violée (`EtatStationnaireInexistant`, point 8.2) et
rend l'`EtatPays` d'ouverture du pas 0 avec l'ensemble des tables **aligné**,
dont la table `finances_publiques` porte θ_G résolu. `resolution` rend la résolution
elle-même (entrées, état stationnaire, ouverture) sous les mêmes conventions et les mêmes
refus : `etat_initial` l'appelle, et le centre des bandes du test zéro s'y lit (#176).

**Conventions de sélection** (continuum d'équilibres ; ADR 0015, point 10),
appliquées ici et nulle part ailleurs :
- r̂*_0 = r̄ et π^e_0 = π*_0 = π* (`sec:banque_centrale-stationnaire`) ; π* est
  lu sur la table du bloc 8 (`banque_centrale.pi_etoile` ; décision S4), un
  autre π* passe par `varier` ;
- ϱ̄_L = ϱ_{L,0} (M32, lecture (e) ; `sec:investissement-stationnaire`), par
  `stationnaire.taux` sur les mêmes opérandes (Δϱ = 0,0 exactement) ;
- ϱ̄_D = ϱ_{D,0} (M54 ; ADR 0014, annotation du 30/12/2026, rang 3), par `stationnaire.taux`, dont
  l'ordre d'opérations est celui de la fonction du bloc ménages : ϱ_D − ϱ̄_D = 0,0 au bit au pas 0 ;
- b̄ = `dette_visee` aux leviers de référence de la table du bloc 9 (M53, #338 ; ADR 0015, annotation du
  01/01/2027, point 6), la formule même de la phase 0. Un pays dont l'impôt ou les transferts diffèrent de la
  référence a un rappel de dette non nul à son état initial, qui reste un équilibre des règles ;
- θ_G résolu ; r̄, τ_H et ν_G donnés (`sec:finances_publiques-stationnaire`,
  première lecture de #44). **θ_G de l'ensemble reçu n'est pas lu** : il est
  l'inconnue de la fermeture (#44, lecture (e) de M32 ; décision S4) ;
- E^CB_0 = 0, B_H = 0, ς_L = ς_B = 0 : hypothèses structurelles du résolveur ;
- normalisations p_0, pr_0, N^pa_0 (`Normalisation`) : l'état est homogène de
  degré un en ces échelles.

**Normalisation** (décision S7) : domaine « float fini > 0 », sans la borne
d'échelle du script (`BORNE_ECHELLE`, borne de l'outil). Une échelle extrême
(ou un paramètre de table extrême) qui rend une grandeur de l'état non finie ou
dénormale, ou les formes non définies (division par une grandeur tombée à
zéro, dépassement de `**` ou de `math.exp`), est refusée par
`EchelleNonRepresentable`, jamais propagée : toute grandeur de l'état
stationnaire résolu (hors `_RAPPORTS_SANS_OBJET`), de l'`EtatPays`, du registre
et θ_G est exactement 0,0 ou un flottant normal fini (|x| ≥
`sys.float_info.min` ; finitude seule pour `_RESIDUS_D_ARRONDI`), contrôlé avant le relevé des conditions d'existence
(condition de `macro` sur S7 et sa précision, écrites avant l'essai).

**Correspondance** : `OUVERTURE_DES_VARIABLES`, table fermée variable d'état
des blocs → champ de l'ouverture du résolveur, en bijection avec
`schema.VARIABLES_DES_BLOCS` (point 9.5) ; positions : postes du catalogue
sous leur nom ; V^flux = V^stock (`identites.valeur_nette_stock`). La graine
traverse la fonction comme champ d'identité : la résolution ne tire aucun aléa.

n_a ≠ 12 n'est pas servi (registre de 13 niveaux ; #120) : ni `Cadre` ni
`EnsembleDesParametres` ne le refusent ; la résolution a lieu, puis la
construction de l'`EtatPays` le refuse (`TypeError` de
`schema._verifier_types` : `registre_prix` de n_a + 1 niveaux au lieu de 13).
Aucune division par n_a ici (règle
commune du test « conversion unique ») : les formes à n_a quelconque sont dans
le résolveur et le module des formes. La résolution a lieu une fois par scénario, hors
d'`executer_pas`, sans boucle sur un résidu.

Imports (point 9.7) : `nations.etat`, `nations.moteur.parametres`,
`nations.moteur.entrees_des_formes`, `nations.noyau` et le résolveur ; ni `blocs`, ni l'ordonnanceur, ni
`observation`.
"""

from __future__ import annotations

import math
import sys
import types
from dataclasses import dataclass, replace

from nations.etat import schema
from nations.etat.schema import EtatPays
from nations.moteur.entrees_des_formes import entrees_des_tables, leviers_de_reference
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import EnsembleDesParametres
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.scenarios import stationnaire as resolveur

# Variable d'état des blocs → champ de `stationnaire.Ouverture` (valeur à l'ouverture du pas 0).
OUVERTURE_DES_VARIABLES: types.MappingProxyType[str, str] = types.MappingProxyType({
    "v_e": "ve", "IN_vol": "IN_vol", "pr": "pr", "K_vol": "K_vol", "W": "W_m1", "U": "U_m1",
    "N": "N_m1", "N_pa": "N_pa", "mu_tilde": "mu_tilde_m1", "i_L": "i_L", "i_D": "i_D",
    "pi_e": "pi_e", "r_hat_etoile": "r_hat", "pi_etoile": "pi_cible", "YD_m1": "YD_m1",
    "varrho_bar_D": "rho_bar_D",
    "ti": "ti", "y_m1": "y_m1", "T_F_m1": "T_F_m1", "varrho_bar_L": "rho_bar_L",
    "Y_HS_m1": "Y_HS_m1",
})


class NormalisationHorsDomaine(ValueError):
    """Refus d'une normalisation hors de son domaine « float fini > 0 » (décision S7)."""


class EchelleNonRepresentable(ValueError):
    """Refus typé : aux tables et à la normalisation reçues, une grandeur de l'état stationnaire
    ou de l'état initial n'est ni exactement 0,0 ni un flottant normal fini (`inf`, `NaN`,
    nombre dénormal), ou les formes ne sont pas définies en flottants (division par une grandeur
    tombée à zéro, dépassement) ; condition de `macro` sur S7 et sa précision sur les dénormaux.
    La cause peut être la normalisation ou un paramètre de table (par exemple t̄u = 5e−324).
    Champs : `normalisation`, `grandeur` (nom du champ ou de l'opération fautive), `valeur`."""

    def __init__(self, normalisation: Normalisation, grandeur: str, valeur: object) -> None:
        super().__init__(
            f"échelle non représentable : {grandeur} = {valeur!r} aux tables reçues et à la "
            f"normalisation p_0 = {normalisation.p_0!r}, pr_0 = {normalisation.pr_0!r}, "
            f"N_pa_0 = {normalisation.N_pa_0!r} (0,0 ou flottant normal fini attendu ; refusé, "
            "jamais propagé)")
        self.normalisation = normalisation
        self.grandeur = grandeur
        self.valeur = valeur


@dataclass(frozen=True, slots=True)
class Normalisation:
    """Normalisations de l'état initial, champs obligatoires, domaine « float fini > 0 » (S7).

    p_0 : prix, u.m. par u.v. ; pr_0 : productivité, u.v. par personne et par pas ;
    N_pa_0 : population active, personnes. L'état est homogène de degré un en ces échelles.
    """

    p_0: float
    pr_0: float
    N_pa_0: float

    def __post_init__(self) -> None:
        for nom, valeur in (("p_0", self.p_0), ("pr_0", self.pr_0), ("N_pa_0", self.N_pa_0)):
            if not (type(valeur) is float and math.isfinite(valeur) and valeur > 0.0):
                raise NormalisationHorsDomaine(
                    f"Normalisation.{nom} = {valeur!r} : float fini > 0 attendu (S7)")


# Normalisation de référence (p_0, pr_0, N^pa_0) = (1 ; 1 ; 1) (part de `macro`, § 0).
NORMALISATION_DE_REFERENCE = Normalisation(1.0, 1.0, 1.0)


@dataclass(frozen=True, slots=True)
class EtatInitial:
    """État initial résolu : l'`EtatPays` d'ouverture du pas 0 et l'ensemble des tables aligné
    (θ_G résolu dans `finances_publiques`, autres tables celles reçues)."""

    etat: EtatPays
    parametres: EnsembleDesParametres


# Champ de `stationnaire.EtatStationnaire` qui peut être `NaN` dans le domaine : la marge
# d'existence du dividende de la banque rapportée à L, sans objet si L = 0 (lv* = 0) ; le montant
# `existence_Bk_montant` reste contrôlé.
_RAPPORTS_SANS_OBJET = frozenset({"existence_Bk"})
# Champs admis dénormaux : le rappel de dette est nul à l'état de référence, et son résidu d'arrondi, aussi petit
# que l'échelle du pays, n'est pas une grandeur perdue (ADR 0015, annotation du 01/01/2027, point 5).
_RESIDUS_D_ARRONDI = frozenset({"T_rap"})


def _refuser_non_representable(normalisation: Normalisation, valeurs) -> None:
    """Lève `EchelleNonRepresentable` sur la première grandeur de `valeurs` (nom, valeur), dans
    l'ordre reçu, qui n'est ni exactement 0,0 ni un flottant normal fini
    (`sys.float_info.min` ≤ |x| < ∞) : `inf`, `NaN` ou nombre dénormal (précision perdue). Un champ de
    `_RESIDUS_D_ARRONDI` peut être dénormal, jamais non fini."""
    for nom, valeur in valeurs:
        if not (valeur == 0.0 or (math.isfinite(valeur) and (abs(valeur) >= sys.float_info.min
                                                             or nom in _RESIDUS_D_ARRONDI))):
            raise EchelleNonRepresentable(normalisation, nom, valeur)


@dataclass(frozen=True, slots=True)
class Resolution:
    """Résolution de l'état stationnaire aux tables reçues, sous les conventions de sélection
    (point 10) : entrées lues sur les tables, état stationnaire résolu et ouverture du pas 0, en
    formes fermées. Le centre des bandes du test zéro s'y lit (#176), sans recopie ni seconde
    application des conventions."""

    entrees: resolveur.EntreesStationnaires
    etat: resolveur.EtatStationnaire
    ouverture: resolveur.Ouverture


def resolution(parametres: EnsembleDesParametres, normalisation: Normalisation) -> Resolution:
    """Résolution aux tables et à la normalisation reçues, conventions de sélection appliquées
    (point 10), seule maison de ces conventions. Refus relevés ici : `EtatStationnaireInexistant`
    (conditions d'existence) et `EchelleNonRepresentable` sur l'état stationnaire résolu ou sur
    les formes ; le contrôle de représentabilité des positions, de V^flux, des variables, du
    registre et de θ_G reste dans `etat_initial`. `RichesseIndefinie`, levée par la dette visée quand D1 ≤ 0
    aux leviers de référence, n'est pas traduite : elle porte sur b̄, non sur l'état du pays. θ_G de
    `parametres` n'est pas lu."""
    entrees = entrees_des_tables(
        parametres, pi_etoile=parametres.banque_centrale.pi_etoile.valeur,
        p_0=normalisation.p_0, pr_0=normalisation.pr_0, N_pa_0=normalisation.N_pa_0)
    # Conventions de sélection (point 10) : r̂*_0 = r̄ ; ϱ̄_L = ϱ_{L,0} (Δϱ = 0) ; ϱ̄_D = ϱ_{D,0} ;
    # b̄ aux leviers de référence.
    r_neutre = entrees.r_bar
    try:
        normes = resolveur.taux(entrees, r_neutre)
        b_bar = resolveur.dette_visee(entrees, leviers_de_reference(parametres))
        etat = resolveur.etat_stationnaire(entrees, r_neutre, normes.rho_L, normes.rho_D, b_bar)
        # Représentabilité avant le relevé des conditions : une grandeur non finie ou dénormale
        # est un refus d'échelle, non une condition d'existence violée en `inf`, `NaN` ou en une
        # grandeur tombée sous la plage des flottants normaux (critère de `macro`, S7).
        _refuser_non_representable(normalisation, ((nom, valeur) for nom, valeur in etat._asdict().items()
                                          if nom not in _RAPPORTS_SANS_OBJET))
        conditions = resolveur.relever_conditions(etat)
        if conditions:
            raise resolveur.EtatStationnaireInexistant(conditions)
        o = resolveur.ouverture(etat, entrees)
    except (ZeroDivisionError, OverflowError) as erreur:
        # Une grandeur tombée à zéro ou sortie de la plage des flottants à une échelle extrême.
        raise EchelleNonRepresentable(normalisation, type(erreur).__name__, str(erreur)) from erreur
    return Resolution(entrees, etat, o)


def etat_initial(parametres: EnsembleDesParametres, normalisation: Normalisation, *,
                 identifiant: str, graine: int) -> EtatInitial:
    """État initial résolu du pas 0 et tables alignées (ADR 0015, point 9).

    Refus : `EtatStationnaireInexistant` si une condition d'existence est violée (liste de
    `stationnaire.CONDITIONS_D_EXISTENCE`, toutes relevées), jamais un état ni un écrêtage ; à
    un pôle exact des formes fermées (D1 = 0 ou D2 = 0), `stationnaire.etat_stationnaire` lève
    avant le relevé : le refus ne nomme que D1, ou D2 (précédée de D1 si D1 < 0), les autres
    conditions n'étant pas évaluables ;
    `RichesseIndefinie` si la dette visée n'est pas définie (`resolution`) ;
    `EchelleNonRepresentable` si une grandeur de l'état n'est ni 0,0 ni un flottant normal
    fini aux tables et à la normalisation reçues. θ_G de `parametres` n'est pas lu : le résultat ne dépend pas de sa valeur.
    """
    o = resolution(parametres, normalisation).ouverture
    ouverture = o._asdict()
    positions = {nom: ouverture[nom] for nom in cat.NOMS_POSTES}
    variables = {v.nom: ouverture[OUVERTURE_DES_VARIABLES[v.nom]]
                 for v in schema.VARIABLES_DES_BLOCS}
    v_flux = {cat.VALEUR_NETTE_FLUX[s]: idt.valeur_nette_stock(positions, s)
              for s in cat.SECTEURS}
    _refuser_non_representable(normalisation, (
        *positions.items(), *v_flux.items(), *variables.items(), ("theta_G", o.theta_G),
        *((f"registre_prix[{u - 1}]", x) for u, x in enumerate(o.registre, start=1))))
    pays = EtatPays(identifiant=identifiant, graine=graine, t=0, registre_prix=o.registre,
                    **positions, **v_flux, **variables)
    alignees = replace(parametres, finances_publiques=varier(parametres.finances_publiques,
                                                            theta_G=o.theta_G))
    return EtatInitial(pays, alignees)

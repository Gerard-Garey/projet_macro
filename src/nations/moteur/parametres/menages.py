"""Paramètres du bloc 5, ménages : ν_H, λ_H, η_D.

Contrat : ADR 0012, F1 et F2 ; ADR 0013, annotation du 14/11/2026 (rang 1b de J3-d1),
point 2 ; spécification, `sec:menages-plan`, `sec:menages-conditions` et `tab:calibration` ;
fiche `docs/blocs/menages.md`, § 9.2 ; décision M27 ; issue #60. Valeurs fixées
(ν_H) ou gardées (λ_H) par la décision M34 sur les sources lues que portent leurs déclarations
(#62), ou arrêtée par la décision M54 (η_D, #340), égales aux valeurs par défaut de `Parametres` de `outils/etat_stationnaire.py` (H3.3,
égalité tenue par un test). Aucune unité nouvelle : η_D est « sans dimension », sur le précédent
d'η_r et de ζ, la source gardant « par unité de taux réel annuel, sans conversion » (sensibilité de
niveau, non une vitesse). La fiche `docs/blocs/taux_et_anticipations.md` la nomme ε, lettre que la
spécification réserve à la tolérance du noyau.

Domaines, refusés à toute construction de la table, jamais écrêtés :

- ν_H > 0, en années (un niveau, ni taux de flux ni taux de croissance : n_a y est un
  changement d'unité dans H3, non une conversion) ;
- 0 < λ_H ≤ n_a (vitesse d'ajustement, P65), par an, taux de flux, convertie linéairement ;
- η_D ≥ 0, sans borne haute (ADR 0022, point 23) ; η_D = 0 est une valeur économique, l'absence
  de substitution : H4 lit alors la richesse détenue sans pondération ;
- **condition jointe** 0 < ν_H λ_H < 1 (`sec:menages-conditions`), d'où α_Y = 1 − ν_H λ_H > 0,
  contrôlée dans `__post_init__` de la table, toute construction comprise
  (`dataclasses.replace`, `varier`).

Le **coefficient de richesse** λ_H/n_a + ν_H λ_H π^{∗,pas} > γ^e lit aussi les tables de la
production, du travail et de la banque centrale : il est contrôlé par
`EnsembleDesParametres` (`nations.moteur.parametres.ensemble`), à ϱ_D = ϱ̄_D ; hors de la norme,
son premier terme devient λ_H e^{−η_D(ϱ_D − ϱ̄_D)}/n_a, non contrôlé au chargement. Le plafond de H5 n'a pas de
champ (décision du mainteneur du 03/10/2026, lecture (i)).

Les labels `eq:menages-…` sont ceux de la fiche 5 (§ 9.1) ; ils ont été posés dans la
spécification avec leurs balises au passage de `docwriter` (rang 6 de J3-d1, P62) ;
`eq:menages-taux-reel-depots` l'est avec le code de #340.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from nations.moteur.diagnostics import DefautDeDeclaration
from nations.moteur.parametres import (
    Parametre,
    TauxDeFlux,
    domaine,
    table_des_declarations,
    valider_table,
    vitesse,
)
from nations.moteur.parametres.cadre import PAS_PAR_AN

_N_A = PAS_PAR_AN.valeur

NU_H = Parametre(
    "nu_H", "ν_H", 1.1, "années",
    "Eurostat, comptes annuels des secteurs (SEC 2010 ; nasa_10_f_bs, nasa_10_nf_tr), ménages et "
    "ISBLSM (S14_S15), numéraire et dépôts (F.2, actif, non consolidé) sur revenu disponible brut "
    "(B.6g, prix courants), EA21, moyenne 2001-2023 : 1,076 an ; consulté le 16/11/2026 ; "
    "définition déclarée : V_H (dépôts seuls, sans passif) sur le revenu disponible annuel, "
    "rapport comparé à B10, d'où ν_H = R/(1 − R n_a π^{∗,pas}) à π* = 2 % : 1,0995, arrondi à "
    "1,1 ; contrôle stock-flux : acquisition nette de F.2 sur B.6g, 4,32 % (2002-2023), contre "
    "4,27 % d'épargne nominale dans le modèle ; écart déclaré : B.6g contient l'excédent des "
    "logements et le revenu mixte ; tab:calibration ; décision M34 ; M27",
    ("eq:menages-richesse-visee",),
    domaine("ν_H > 0 (sec:menages-conditions)", lambda x: x > 0.0))

LAMBDA_H = Parametre(
    "lambda_H", "λ_H", 0.4, "par an, taux de flux",
    "choix de conception dans la fourchette lue : dépense totale, durables compris, de 50 à 90 % "
    "d'un versement sur le trimestre de réception (J. A. Parker, N. S. Souleles, D. S. Johnson et "
    "R. McClelland, « Consumer Spending and the Economic Stimulus Payments of 2008 », NBER "
    "Working Paper 16684, janvier 2011, résumé lu le 16/11/2026 ; États-Unis, 2008 ; période du "
    "chiffre à confirmer sur l'article) ; dépense cumulée d'une aubaine sur 3 tours de 0,605 à "
    "ν_H = 1,1 ; correspondance : hypothèse, contestée (versements annoncés, données américaines, "
    "ménage représentatif) ; tab:calibration ; décision M34 ; M27 ; unité P65",
    ("eq:menages-plan-consommation",), vitesse(_N_A))

ETA_D = Parametre(
    "eta_D", "η_D", 2.5, "sans dimension",
    "D. W. Elmendorf, « The Effect of Interest-Rate Changes on Household Saving and Consumption: A "
    "Survey », Finance and Economics Discussion Series 1996-27, Federal Reserve Board, juin 1996, "
    "tableau 8, p. 79 : calcul de court terme sur un modèle de cycle de vie, non une mesure ; forme "
    "exponentielle et report de l'effet sur la richesse durable : choix de conception (P208) ; "
    "décision M54 ; valeur arrêtée avant l'essai ; par unité de taux réel annuel, sans conversion "
    "(sensibilité de niveau, non une vitesse)",
    ("eq:menages-plan-consommation",),
    domaine("η_D ≥ 0 (sec:menages-plan ; décision M54)", lambda x: x >= 0.0))

PARAMETRES_DES_MENAGES = (NU_H, LAMBDA_H, ETA_D)


@dataclass(frozen=True, slots=True)
class TableMenages:
    """Les paramètres du bloc 5 sous leur nom ; validée à toute construction, condition jointe
    0 < ν_H λ_H < 1 comprise."""

    DECLARATIONS: ClassVar[tuple[Parametre, ...]] = PARAMETRES_DES_MENAGES

    nu_H: float
    lambda_H: TauxDeFlux
    eta_D: float

    def __post_init__(self) -> None:
        valider_table(self, self.DECLARATIONS)
        produit = self.nu_H * self.lambda_H.valeur
        if not 0.0 < produit < 1.0:
            raise DefautDeDeclaration(
                f"ν_H λ_H = {produit!r} hors du domaine 0 < ν_H λ_H < 1 (sec:menages-conditions ; "
                "α_Y = 1 − ν_H λ_H > 0) : refusé, jamais écrêté", nom="lambda_H")


MENAGES = table_des_declarations(TableMenages, PARAMETRES_DES_MENAGES)

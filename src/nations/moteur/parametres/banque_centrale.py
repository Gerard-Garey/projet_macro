"""Paramètres du bloc 8, banque centrale et anticipations : a_π, a_I, λ_e, θ_CB, π*, r̄.

Contrat : ADR 0012, F1 et F2 ; ADR 0013, annotation du 14/11/2026, points 2 et 6
(P96 ; synthèse du rang 1a de J3-c, § 6) ; spécification, `sec:banque_centrale`
et `tab:calibration`. λ_e est calibré (M38 ; #163, #244), r̄ gardé par M34 dans une
fourchette lue ; seuls a_π et a_I restent indicatifs (#318) ; θ_CB et π* sont les
valeurs du socle. Valeurs égales aux valeurs par défaut de
`Parametres` de `outils/etat_stationnaire.py` (H3.3, égalité tenue par un test) ;
le script nomme `pi_cible` et `rbar` ce que la table nomme `pi_etoile` et `r_bar`,
correspondance portée par le test, le script n'étant pas renommé. Aucune unité
nouvelle (P96).

π* a sa seule maison ici : sa valeur est la valeur initiale de la variable
d'état `pi_etoile`, cible en vigueur (BC4 ; ADR 0010 ; état résolu), que lisent
les blocs et la phase 0 (Γ^e, `nations.moteur.ouverture`). Un champ de table et
une variable d'état portent le même nom (point 2 : espaces de noms distincts).

Domaines (point 6), refusés à toute construction de la table, jamais écrêtés :
0 < a_π < 1,5 ; a_I > 0 ; 0 < λ_e ≤ n_a (P65) ; 0 ≤ θ_CB ≤ 1 ; 1 + π* > 0
(type ; facteur de Fisher de BC1 et f(π*) de Γ^e) ; r̄ > −5 % (C51 ; contient
1 + r̄ > 0).

Les labels `eq:banque_centrale-…` sont ceux de la fiche 8 (§ 9.1) ; ils sont
entrés dans la spécification au passage de `docwriter` (commit `99eea4a`, rang 4
de J3-c, P62), après `eq:moteur-croissance-nominale-attendue` (commit `4d0430f`,
rang 3).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from nations.moteur.parametres import (
    TAUX_DE_CROISSANCE_ANNUEL,
    Parametre,
    TauxDeCroissance,
    TauxDeFlux,
    domaine,
    table_des_declarations,
    valider_table,
    vitesse,
)
from nations.moteur.parametres.cadre import PAS_PAR_AN

_N_A = PAS_PAR_AN.valeur

A_PI = Parametre(
    "a_pi", "a_π", 0.5, "sans dimension",
    "tab:calibration (indicative, inchangée par M34 ; calibration restante : #318) ; M32 ; P96",
    ("eq:banque_centrale-regle-taux",),
    domaine("0 < a_π < 1,5 (sec:banque_centrale-conditions)", lambda x: 0.0 < x < 1.5))

A_I = Parametre(
    "a_I", "a_I", 0.25, "par an, taux de flux",
    "tab:calibration (indicative, inchangée par M34 ; calibration restante : #318) ; M32 ; "
    "unité P96",
    ("eq:banque_centrale-taux-neutre",),
    domaine("a_I > 0 (sec:banque_centrale-conditions)", lambda x: x > 0.0))

LAMBDA_E = Parametre(
    "lambda_e", "λ_e", 2.5, "par an, taux de flux",
    "Calé sur le haut de la fourchette du ratio de sacrifice de L. Ball, « What Determines the Sacrifice "
    "Ratio? », chap. 5 de N. G. Mankiw (dir.), Monetary Policy, University of Chicago Press pour le "
    "NBER, 1994 (NBER c8332), tableau 5.3, p. 170 (données trimestrielles, maximum des neuf moyennes "
    "par pays, Allemagne : 2,92 % d'une année de production par point de baisse de l'inflation "
    "tendancielle ; OCDE, 1960 à 1991, indice des prix à la consommation, PNB ou PIB réel ; définitions "
    "p. 157 et 160-161 ; vérifié le 02/12/2026). Règle (critère C3, décisions du mainteneur du "
    "02/12/2026, option (a), PR #240) : λ_e retenu = plus petit λ de la grille G′ = {0,20 ; 0,30 ; … ; "
    "4,00} tel que SR_Y^Ball(λ′) ≤ 2,92 % à π̄ = 2 % pour lui et tous les points supérieurs de G′ et du "
    "contrôle de monotonie {5 ; 6 ; … ; 12}, sur la valeur non arrondie, SR_Y^Ball mesuré sous la lecture C "
    "du pic (décision M38 du 11/12/2026, #244 : SR_Y^Ball = 2,875 % à 2,5, 2,923 % à 2,4), sous λ_wβ = 0,36 "
    "(M34 ; Galí, 2010, NBER WP 15758, tableau 1) ; valeur antérieure 2,7 sous la lecture A (M37). "
    "Source antérieure, "
    "à l'échelle d'un trimestre : NBER Working Paper 4306, mars 1993, tableau III (3,0 % à 11,7 %, "
    "sommes d'écarts trimestriels), qui retenait λ_e = 0,30 (verdict publié, P454). "
    "Écart déclaré : λ_e = 2,5 par an, soit 0,625 par trimestre en conversion linéaire d'une vitesse "
    "(P65), est très au-dessus du consensus de gain constant rapporté par L. Gáti "
    "(« Monetary policy & anchored expectations: an endogenous gain learning model », ECB Working Paper "
    "2685, juillet 2022, p. 20), de 0,01 à 0,05 par trimestre : « The consensus in the literature on "
    "estimating learning gains is that if the true model is one with constant gain learning, then the "
    "gain lies between 0.01-0.05 » ; l'écart est de 0,575 par trimestre au-dessus de la borne haute. "
    "Le point de référence de 0,05 est en p. 21 : « Since the estimation and calibration literature "
    "has settled on the number 0.05 in particular as the benchmark ». Gáti rapporte en p. 20 "
    "l'estimation de Branch et Evans (2006), 0,062 par trimestre (Branch et Evans non lus). "
    "Lecture déclarée : π^e de BC3 est assimilée à l'ordonnée à l'origine de la règle de prévision de "
    "Gáti (éq. 15 à 20, p. 12-13), qui s'interprète comme une anticipation de long terme, alors que π^e "
    "sert d'anticipation à un an dans la règle de salaire. "
    "tab:calibration ; M32 ; M38 ; #163, #244, #257 (outils/ratio_de_sacrifice.py) ; unité P65",
    ("eq:banque_centrale-anticipation",), vitesse(_N_A))

THETA_CB = Parametre(
    "theta_CB", "θ_CB", 0.0, "fraction",
    "tab:calibration (0 au socle) ; M33 ; P96",
    ("eq:banque_centrale-part-souscription",),
    domaine("0 ≤ θ_CB ≤ 1 (sec:banque_centrale-conditions)", lambda x: 0.0 <= x <= 1.0))

PI_ETOILE = Parametre(
    "pi_etoile", "π*", 0.02, "par an, taux de croissance",
    "tab:calibration ; ADR 0010 (M30) ; P96",
    ("eq:banque_centrale-cible", "eq:banque_centrale-regle-taux",
     "eq:banque_centrale-taux-neutre", "eq:moteur-croissance-nominale-attendue"),
    TAUX_DE_CROISSANCE_ANNUEL)

R_BAR = Parametre(
    "r_bar", "r̄", 0.01, "par an, taux de croissance",
    "choix de conception, niveau contesté (critère 23 de la fiche 8 ; P208) ; fourchette lue de "
    "−0,5 % à +1,0 % (BCE, Economic Bulletin 1/2025, encadré « Natural rate estimates for the euro "
    "area: insights, uncertainties and shortcomings », fin 2024, lu le 16/11/2026) et de 0,9 % à "
    "1,9 % (Réserve fédérale, Summary of Economic Projections du 16/09/2026, tableau 1, lu le "
    "16/11/2026 : étendue des projections de long terme du taux des fonds fédéraux, 2,9 à 3,9 %, "
    "moins l'inflation PCE de long terme projetée, 2,0 %) ; fourchette d'ensemble de −0,5 % à "
    "+1,9 % ; "
    "tab:calibration ; décision M34 ; C51 ; unité P96",
    ("eq:banque_centrale-regle-taux", "eq:banque_centrale-taux-neutre"),
    domaine("r̄ > −5 % (C51 ; contient 1 + r̄ > 0)", lambda x: x > -0.05))

PARAMETRES_DE_LA_BANQUE_CENTRALE = (A_PI, A_I, LAMBDA_E, THETA_CB, PI_ETOILE, R_BAR)


@dataclass(frozen=True, slots=True)
class TableBanqueCentrale:
    """Les paramètres du bloc 8 sous leur nom ; validée à toute construction."""

    DECLARATIONS: ClassVar[tuple[Parametre, ...]] = PARAMETRES_DE_LA_BANQUE_CENTRALE

    a_pi: float
    a_I: TauxDeFlux
    lambda_e: TauxDeFlux
    theta_CB: float
    pi_etoile: TauxDeCroissance
    r_bar: TauxDeCroissance

    def __post_init__(self) -> None:
        valider_table(self, self.DECLARATIONS)


BANQUE_CENTRALE = table_des_declarations(TableBanqueCentrale, PARAMETRES_DE_LA_BANQUE_CENTRALE)

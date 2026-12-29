"""Équations au pas des options de fermeture budgétaire, portées par des sous-classes des blocs du socle (#317).

Fiche `docs/blocs/fermeture_budgetaire.md`, § 3.0.1 : « Dette » (T^rap dans E3), « Taux » (ν_t dans H3), « Capital »
(pr^eff dans N4, N5, N8, E1, E6, b̄ et T3). Les variantes se composent en mémoire, hors de `src/` : `src/nations/` n'est
ni modifié ni recopié, chaque sous-classe rappelle la méthode du bloc réel sur une vue dont elle remplace les seules
lectures nommées. Partagé par `outils/fermeture_trajectoires.py` et par les tests de l'outil des arrivées.

Une pièce absente (coefficient à None) laisse le bloc réel en place ; une pièce neutralisée (coefficient nul) passe par la
sous-classe, ce qui permet d'en éprouver la fidélité.

**T3** (point F8 de la fiche) : forme effective par défaut, ln(pr^eff_t/pr^eff_{t−1}) à la place de ln f(g_pr), avec
pr^eff_{t−1} = W_{t−1} e^{μ̃_{t−1}}/P_{t−1} lue à l'ouverture (P3 et N8), sans état de plus ; `salaire_tendanciel` garde T3
du moteur. T2 reste lue sur μ̃ dans les deux formes.

**Limites.** La lecture secondaire F4 (`conf.tendanciel`) n'a pas d'équations au pas ici : elle est refusée. Le plafond de
E6 (transferts servis sur la caisse) lit T_H avant l'ajout du rappel : sans effet à θ_Tr = 0, seul cas mesuré, à corriger
avant tout essai par les transferts.
"""

from __future__ import annotations

import math
from dataclasses import replace
from types import SimpleNamespace

from nations.blocs.finances_publiques import FinancesPubliques, production_potentielle
from nations.blocs.menages import Menages
from nations.blocs.production import Production
from nations.blocs.travail import Travail
from nations.moteur.diagnostics import RefusDuMoteur
from nations.moteur.parametres import varier


class RichesseViseeHorsDomaine(RefusDuMoteur):
    """« Taux » : ν_t λ_H ≥ 1, hors du domaine de H3 (fiche, § 3.0.1.2) ; refus, jamais un écrêtage."""


class _Relais:
    """Vue d'un bloc dont quelques membres sont remplacés ; le reste est celui de la vue du moteur."""

    def __init__(self, vue, **remplaces):
        self._vue = vue
        self.__dict__.update(remplaces)

    def __getattr__(self, nom):
        return getattr(self._vue, nom)


def productivite_effective(etat, parametres, alpha: float) -> float:
    """pr^eff = pr x^α ; x, capital par travailleur potentiel, vaut 1 à l'état initial résolu."""
    p = parametres
    x = etat.K_vol * p.investissement.tu_bar / (
        p.cadre.pas_par_an * p.production.kappa * etat.pr * (1 - p.travail.U_eq) * etat.N_pa)
    return etat.pr * x ** alpha


def blocs_de_l_option(socle, conf, cad, *, salaire_tendanciel: bool = False, dette_visee=None) -> tuple[object, ...]:
    """Les huit blocs du socle, ceux que `conf` touche étant remplacés par leur sous-classe. `conf` et `cad` :
    `Configuration` et `Cadre` d'`outils/fermeture_budgetaire.py`. b̄ et ϱ̄_D, données de l'état initial, sont passés à la
    construction : le schéma d'état du moteur ne les déclare pas. `dette_visee` : état d'ouverture → b̄ du pas, à la place
    de la constante `cad.b_bar` ; elle ne lit que t et π*."""
    if conf.tendanciel:
        raise ValueError(f"{conf.nom} : lecture F4 (potentiel tendanciel) sans équations au pas")
    alpha, phi_b, eps = conf.alpha or 0.0, conf.phi_b or 0.0, conf.eps or 0.0

    def ouverture_effective(vue):
        return replace(vue.ouverture, pr=productivite_effective(vue.ouverture, vue.parametres, alpha))

    class ProductionDeLOption(Production):
        __slots__ = ()

        def phase_2(self, vue):  # N4, N8
            super().phase_2(_Relais(vue, ouverture=ouverture_effective(vue)))

        def phase_4(self, vue):  # N5
            super().phase_4(_Relais(vue, ouverture=ouverture_effective(vue)))

    class TravailDeLOption(Travail):
        __slots__ = ()

        def phase_1(self, vue):  # T3 sur la productivité effective
            o = vue.ouverture
            precedente = o.W * math.exp(o.mu_tilde) / o.registre_prix[0]
            facteur = productivite_effective(o, vue.parametres, alpha) / precedente
            super().phase_1(_Relais(vue, lire=lambda nom: facteur if nom == "facteur_g_pr" else vue.lire(nom)))

    class MenagesDeLOption(Menages):
        __slots__ = ()

        def phase_2(self, vue):  # H3 à ν_t
            o, p = vue.ouverture, vue.parametres
            nu = p.menages.nu_H * math.exp(eps * ((1 + o.i_D) / (1 + o.pi_etoile) - 1 - cad.rho_bar_D))
            if not nu * p.menages.lambda_H.valeur < 1:
                raise RichesseViseeHorsDomaine(f"ν λ_H = {nu * p.menages.lambda_H.valeur!r}, < 1 attendu", t=o.t,
                                               etape="2", bloc="menages", nom="nu_H")
            super().phase_2(_Relais(vue, parametres=SimpleNamespace(
                cadre=p.cadre, menages=varier(p.menages, nu_H=nu))))

    class FinancesPubliquesDeLOption(FinancesPubliques):
        __slots__ = ()

        def phase_2(self, vue):  # E1, E6 sur le potentiel effectif ; E3 avec T^rap
            o, n = ouverture_effective(vue), vue.parametres.cadre.pas_par_an
            y_pot = production_potentielle(o.pr, vue.parametres.travail.U_eq, o.N_pa)
            b_bar = cad.b_bar if dette_visee is None else dette_visee(o)
            vise = b_bar * n * vue.dernier_prix() * (1 + vue.lire("pi_etoile_pas")) * y_pot
            E_CB = o.B_CB + o.L_CB - o.Res - o.M_G
            T_rap = phi_b / n * (o.B_H + o.B_Bk + o.B_CB - o.M_G - E_CB - vise)

            def ecrire_pas(nom, valeur):
                vue.ecrire_pas(nom, valeur + T_rap if nom == "T_H" else valeur)
            super().phase_2(_Relais(vue, ouverture=o, ecrire_pas=ecrire_pas))

    sous_classes = []
    if conf.alpha is not None:
        sous_classes += [ProductionDeLOption] + ([] if salaire_tendanciel else [TravailDeLOption])
    if conf.eps is not None:
        sous_classes.append(MenagesDeLOption)
    if conf.phi_b is not None or conf.alpha is not None:
        sous_classes.append(FinancesPubliquesDeLOption)
    remplacants = {classe.declaration.radical: classe() for classe in sous_classes}
    return tuple(remplacants.get(b.declaration.radical, b) for b in socle.blocs_du_socle_complet())

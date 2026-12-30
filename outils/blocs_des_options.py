"""Équations au pas des options de fermeture budgétaire, portées par des sous-classes des blocs du socle (#317).

Fiche `docs/blocs/fermeture_budgetaire.md`, § 3.0.1 : « Dette » (T^rap dans E3), « Taux » (ν_t dans H3), « Capital »
(pr^eff dans N4, N5, N8, E1, E6, b̄ et T3). Les variantes se composent en mémoire, hors de `src/` : `src/nations/` n'est
ni modifié ni recopié, chaque sous-classe rappelle la méthode du bloc réel sur une vue dont elle remplace les seules
lectures nommées. Partagé par `outils/fermeture_trajectoires.py` et par les tests de l'outil des arrivées.

**Lectures de l'inflation** (#263 ; fiche `docs/blocs/taux_et_anticipations.md`, § 3.0.1) : `blocs_de_la_lecture` pose E, EM
et EM-R sur des blocs déjà composés, options comprises. π^e est celle de l'ouverture ; l'État garde π* et son facteur Γ^e.

**Voies du taux** (#337 ; même fiche, § 3.0.2) : `blocs_de_la_voie` pose V3 (H4) ou V5 (S3) avant la lecture de l'inflation :
V3 lit ainsi celle des ménages. V3 est dans le moteur depuis #340 (M54) ; les outils des fiches T2 et T3 partent de tables à
η_D = 0 (`TABLE_DU_STATU_QUO` d'`outils/fermeture_budgetaire.py`), le moteur redonnant alors les flux d'avant au bit.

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

from nations.blocs.banque_centrale import resultat
from nations.blocs.finances_publiques import FinancesPubliques, production_potentielle
from nations.blocs.menages import Menages, budget_de_consommation
from nations.blocs.production import Production
from nations.blocs.travail import Travail
from nations.moteur.conversions import TauxDeCroissance, TauxDeFlux, facteur_par_pas, par_pas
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
    construction : le schéma d'état du moteur ne déclare pas b̄, et « Taux » ne lit pas la norme de l'état, propre à l'H4 du
    moteur, que la table neutralise ici (η_D = 0, #340). `dette_visee` : état d'ouverture → b̄ du pas, à la place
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


def blocs_de_la_voie(blocs, eps: float | None, rho_bar_D: float, facteur_eta_r: float | None) -> tuple[object, ...]:
    """`blocs`, dont ceux que la voie touche sont remplacés par une sous-classe de leur propre classe ; None : voie absente.
    V3 : ϱ̄_D figée à l'état initial, ν_H constant dans V*. V5 : η_r de la table × `facteur_eta_r` ; les facteurs d'une branche
    s'appliquent donc à la valeur relevée."""
    par_radical = {b.declaration.radical: b for b in blocs}

    class MenagesDeLaVoie(type(par_radical["menages"])):
        __slots__ = ()

        def phase_2(self, vue):  # H4 : le terme e^{−εx} Ṽ remplace Ṽ dans l'écart à V* ; H5 suit
            o, ecrits = vue.ouverture, {}
            super().phase_2(_Relais(vue, ecrire_pas=ecrits.__setitem__))
            x = (1 + o.i_D) / (1 + o.pi_etoile) - 1 - rho_bar_D
            ecrits["C_regle"] += par_pas(vue.parametres.menages.lambda_H) * math.expm1(-eps * x) * (max(0.0, o.D_H) + o.B_H)
            ecrits["C_plan"] = budget_de_consommation(o.D_H, ecrits["C_regle"])
            for nom, valeur in ecrits.items():
                vue.ecrire_pas(nom, valeur)

    class EntreprisesDeLaVoie(type(par_radical["investissement"])):
        __slots__ = ()

        def phase_2(self, vue):  # S3
            p = vue.parametres
            table = varier(p.investissement, eta_r=facteur_eta_r * p.investissement.eta_r)
            super().phase_2(_Relais(vue, parametres=_Relais(p, investissement=table)))

    sous_classes = ([MenagesDeLaVoie] if eps is not None else []) + (
        [EntreprisesDeLaVoie] if facteur_eta_r is not None else [])
    remplacants = {classe.declaration.radical: classe() for classe in sous_classes}
    return tuple(remplacants.get(b.declaration.radical, b) for b in blocs)


LECTURES = ("S0", "E", "EM", "EM-R")


def taux_sous_l_inflation_attendue(r_hat: float, pi_e: float, pi_etoile: float, pi_prec: float, a_pi: float) -> float:
    """BC1 d'EM-R : 1 + i = (1 + r̂*)(1 + π^e_t) + a_π(π_{t−1} − π*_t), par an ; à π^e = π*, BC1 au bit près."""
    return (1.0 + r_hat) * (1.0 + pi_e) + a_pi * (pi_prec - pi_etoile) - 1.0


def lecture_privee(vue):
    """Vue d'un bloc privé qui lit π^e_t à la place de π*_t : à l'ouverture (S1), et dans π^{lu,pas}, Γ^lu et γ^lu, calculés
    comme les grandeurs du moteur (`nations.moteur.ouverture`), donc égaux à elles au bit près quand π^e = π*."""
    o, p = vue.ouverture, vue.parametres
    facteur = facteur_par_pas(TauxDeCroissance(o.pi_e))
    Gamma = facteur_par_pas(p.production.g_pr) * facteur_par_pas(p.travail.g_N) * facteur
    lus = {"pi_etoile_pas": facteur - 1.0, "Gamma_e": Gamma, "gamma_e": Gamma - 1.0}
    return _Relais(vue, ouverture=_Relais(o, pi_etoile=o.pi_e),
                   lire=lambda nom: lus[nom] if nom in lus else vue.lire(nom))


def blocs_de_la_lecture(blocs, lecture: str, a_pi: float | None = None) -> tuple[object, ...]:
    """`blocs`, dont ceux que la lecture touche sont remplacés par une sous-classe de leur propre classe : E, bloc 6 (S1, S4,
    F2, F4) ; EM, E et bloc 5 (H2, H3, H4) ; EM-R, EM et BC1. `a_pi` : gain a_π de BC1, à la place de celui de la table."""
    if lecture not in LECTURES:
        raise ValueError(f"lecture {lecture!r} inconnue, {LECTURES} attendues")
    par_radical = {b.declaration.radical: b for b in blocs}

    class EntreprisesDeLaLecture(type(par_radical["investissement"])):
        __slots__ = ()

        def phase_2(self, vue):  # S1 (S2, S3 et S6 en suivent), S4
            super().phase_2(lecture_privee(vue))

        def phase_6(self, vue):  # F2, F4
            super().phase_6(lecture_privee(vue))

    class MenagesDeLaLecture(type(par_radical["menages"])):
        __slots__ = ()

        def phase_2(self, vue):  # H2, H3, H4
            super().phase_2(lecture_privee(vue))

    class BanqueCentraleDeLaLecture(type(par_radical["banque_centrale"])):
        __slots__ = ()

        def phase_1(self, vue):  # BC1 ; BC6 suit le taux du tour ; BC2, BC3 et BC4 inchangées
            o, table = vue.ouverture, vue.parametres.banque_centrale
            if a_pi is not None:
                table = varier(table, a_pi=a_pi)
            i = taux_sous_l_inflation_attendue(o.r_hat_etoile, o.pi_e if lecture == "EM-R" else o.pi_etoile, o.pi_etoile,
                                               vue.glissement(), table.a_pi)
            i_pas = par_pas(TauxDeFlux(i))
            lus = {"i_regle": i, "i_CB": i, "Pi_CB": resultat(i_pas, o.B_CB, i_pas, o.L_CB, i_pas, o.Res)}
            super().phase_1(_Relais(vue, ecrire_pas=lambda nom, x: vue.ecrire_pas(nom, lus.get(nom, x))))

    sous_classes = ([EntreprisesDeLaLecture] if lecture != "S0" else []) + (
        [MenagesDeLaLecture] if lecture in ("EM", "EM-R") else []) + (
        [BanqueCentraleDeLaLecture] if lecture == "EM-R" or a_pi is not None else [])
    remplacants = {classe.declaration.radical: classe() for classe in sous_classes}
    return tuple(remplacants.get(b.declaration.radical, b) for b in blocs)

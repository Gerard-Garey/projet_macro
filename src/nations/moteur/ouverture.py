"""Grandeurs calculées à l'ouverture du pas (phase 0).

Contrat : ADR 0012, C3 ; ADR 0010 (mécanisme seulement, P34 (a)). Une
grandeur calculée à l'ouverture (`GrandeurOuverture`) est calculée **une
fois par pas, dans l'ordre de `GRANDEURS_OUVERTURE`**, par une fonction de
l'état d'ouverture, des paramètres et des grandeurs qui la précèdent
(triangulaire) ; elle est déposée dans l'espace du pas sous son nom, lisible
par tout bloc dès la phase 1 (source `"0"`). Ce n'est **jamais une variable
d'état** : elle n'est pas sauvegardée.

Au J2, la séquence porte la date affichée (année, mois) et le prédicat de date
de décision. En J3-b (ADR 0012, annotation du 13/11/2026, point 4 ; P63), elle
reçoit, en tête des grandeurs économiques, la croissance tendancielle
g = (1 + g_pr)(1 + g_N) − 1, qui combine les tables de deux blocs et
n'appartient à aucun, et son facteur par pas, calculés une fois par pas et lus
par les blocs sans recalcul. Le facteur est le produit f(g_pr) · f(g_N),
f = `facteur_par_pas` (P88 ; ADR 0013, annotation du 14/11/2026, point 7).
g est retirée depuis #144, point 3 (ADR 0013, annotation du 16/11/2026,
point 3 ; P51) : aucun lecteur, et un lecteur qui la recombinerait
divergerait au bit de `facteur_g` (P88) ; elle reste une notation de la
spécification (`sec:production-visee`).

Conversions partagées (#144, point 2 ; ADR 0013, annotation du 16/11/2026,
point 2) : la conversion d'un paramètre, invariante pendant une partie, est
une grandeur d'ouverture si plus d'un siège la lit (bloc × étape, `_facteur_g`
compris) ; lue par un seul siège, elle reste au site. Sont publiés à la suite
de `date_de_decision` : `facteur_g_pr` = f(g_pr) (production, phase 5 ;
travail, phase 1 ; `facteur_g`), `facteur_g_N` = f(g_N) (travail, phase 4 ;
`facteur_g`), puis `facteur_g` = `facteur_g_pr` · `facteur_g_N`, et
`delta_pas` = δ/n_a, converti par `par_pas` (production, phase 5 ;
investissement, phases 3 et 6 ; finances publiques, phase 6). Aucun bloc ne
les reconstruit (contrôle statique, `tests/invariants/test_lectures_statiques.py`).

En J3-c (#61 ; ADR 0010, point 4 ; ADR 0013, annotation du 14/11/2026, point 7),
suivent la cible par pas π^{∗,pas}_t = f(π*_t) − 1, le **facteur de croissance
nominale attendue Γ^e_t = `facteur_g` · f(π*_t)**, égal à
[(1 + g)(1 + π*_t)]^{1/n_a} à l'arrondi près, et γ^e_t = Γ^e_t − 1, où π*_t
est la cible en vigueur lue à l'ouverture (`pi_etoile`). Depuis #159, elles sont
précédées de `facteur_pi_etoile` = f(π*_t), converti une fois par pas et lu tel
quel par `pi_etoile_pas` et `Gamma_e` (ADR 0014, annotation du 22/12/2026,
points 1 et 2 : la règle des conversions partagées s'étend aux variables d'état
lues à l'ouverture) ; ses deux lecteurs sont du moteur, aucun bloc ne la déclare,
et f n'est jamais reconstruit par 1 + `pi_etoile_pas`. Aucun bloc ne
recalcule Γ^e : il le lit sous `Gamma_e` (contrôle statique,
`tests/invariants/test_lectures_statiques.py`).

Viennent enfin, depuis #161 (même annotation de l'ADR 0014, points 1 à 4 ; P625),
`i_L_pas` = i_{L,t}/n_a et `i_D_pas` = i_{D,t}/n_a, convertis par `par_pas` sur les
taux lus à l'ouverture et lus par la phase 6 de trois blocs (banque,
investissement, finances publiques). Les produits sur encours restent calculés
dans chaque bloc (M31, C41) ; aucun bloc ne refait la conversion (même contrôle
statique). i_CB, écrit en phase 1, n'est pas une grandeur d'ouverture.

La dernière, depuis #338 (ADR 0014, annotation du 01/01/2027, points 3 à 5 ; P756), est la dette
visée b̄_t = `b_bar`, lue par les finances publiques (phase 2) : formule de
`formes_stationnaires.dette_visee`, sur les tables et sur π*_t lue à l'ouverture, aux leviers de
référence. Calculée à chaque pas, sans cache, même si la cible n'a pas changé.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass

from nations.etat.unites import UNITES
from nations.moteur import calendrier
from nations.moteur.conversions import facteur_par_pas, par_pas
from nations.moteur.diagnostics import DetteViseeHorsDomaine
from nations.moteur.entrees_des_formes import entrees_des_tables, leviers_de_reference
from nations.moteur.formes_stationnaires import RichesseIndefinie, dette_visee
from nations.moteur.parametres import TauxDeCroissance, TauxDeFlux

# Préfixe d'un label d'équation (`CONVENTIONS.md` § 2.1).
_PREFIXE_DE_LABEL = "eq:"


@dataclass(frozen=True, slots=True)
class GrandeurOuverture:
    """Une grandeur calculée à l'ouverture (C3), immuable.

    - `nom` : nom dans l'espace du pas ;
    - `fonction` : (état d'ouverture, paramètres, grandeurs déjà calculées) → valeur ;
    - `label` : label `eq:` de l'équation qui la définit, ou `None` ;
    - `unite` : dans `UNITES`.
    """

    nom: str
    fonction: Callable[[object, object, Mapping[str, object]], object]
    label: str | None
    unite: str

    def __post_init__(self) -> None:
        if not self.nom.isidentifier() or not self.nom.isascii():
            raise ValueError(f"nom de grandeur d'ouverture invalide : {self.nom!r}")
        if self.label is not None and not self.label.startswith(_PREFIXE_DE_LABEL):
            raise ValueError(f"{self.nom} : label {self.label!r} invalide")
        if self.unite not in UNITES:
            raise ValueError(f"{self.nom} : unité {self.unite!r} hors du vocabulaire")


def _annee(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> int:
    return calendrier.date(etat.t)[0]


def _mois(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> int:
    return calendrier.date(etat.t)[1]


def _date_de_decision(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> bool:
    return calendrier.est_date_de_decision(etat.t)


def _facteur_g_pr(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> float:
    """f(g_pr), f = `facteur_par_pas` : facteur par pas de la productivité (renvoi :
    `eq:moteur-conversion-croissance`), lu par la production (phase 5), le travail (phase 1)
    et `facteur_g` (#144, point 2)."""
    return facteur_par_pas(parametres.production.g_pr)


def _facteur_g_N(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> float:
    """f(g_N), f = `facteur_par_pas` : facteur par pas de la population active (renvoi :
    `eq:moteur-conversion-croissance`), lu par le travail (phase 4) et `facteur_g` (#144,
    point 2)."""
    return facteur_par_pas(parametres.travail.g_N)


def _facteur_g(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> float:
    """f(g_pr) · f(g_N), f = `facteur_par_pas`, égal à (1 + g)^{1/n_a} à l'arrondi près (P88 ;
    ADR 0013, annotation du 14/11/2026, point 7 ; #125, point 1) : le produit des facteurs par
    lesquels les blocs font croître pr et N^pa, non le facteur de g déjà arrondie, qui n'en
    diffère au bit qu'à g_N ≠ 0. Le produit lit `facteur_g_pr` et `facteur_g_N`, dans cet
    ordre : même produit des mêmes facteurs, donc identique au bit (#144, point 2)."""
    return grandeurs["facteur_g_pr"] * grandeurs["facteur_g_N"]


def _delta_pas(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> float:
    """δ/n_a, converti par `par_pas` : taux d'amortissement par pas (renvoi :
    `eq:moteur-conversion-taux`), lu par la production (phase 5), l'investissement (phases 3
    et 6) et les finances publiques (phase 6) (#144, point 2)."""
    return par_pas(parametres.investissement.delta)


def _facteur_pi_etoile(etat: object, parametres: object,
                       grandeurs: Mapping[str, object]) -> float:
    """f(π*_t), f = `facteur_par_pas`, π*_t lue à l'ouverture (variable d'état `pi_etoile`) :
    facteur par pas de la cible en vigueur (renvoi : `eq:moteur-conversion-croissance`), lu par
    `pi_etoile_pas` et `Gamma_e` (#159)."""
    return facteur_par_pas(TauxDeCroissance(etat.pi_etoile))


def _cible_par_pas(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> float:
    """π^{∗,pas}_t = f(π*_t) − 1, par pas (renvoi : `eq:moteur-croissance-nominale-attendue`)."""
    return grandeurs["facteur_pi_etoile"] - 1.0


def _croissance_nominale_attendue(etat: object, parametres: object,
                                  grandeurs: Mapping[str, object]) -> float:
    """Γ^e_t = `facteur_g` · f(π*_t), forme exécutée de [(1 + g)(1 + π*_t)]^{1/n_a} (P88) ;
    f(π*_t) lu tel quel dans `facteur_pi_etoile` (#159)."""
    # eq:moteur-croissance-nominale-attendue
    return grandeurs["facteur_g"] * grandeurs["facteur_pi_etoile"]


def _croissance_nominale_attendue_par_pas(etat: object, parametres: object,
                                          grandeurs: Mapping[str, object]) -> float:
    """γ^e_t = Γ^e_t − 1, par pas (renvoi : `eq:moteur-croissance-nominale-attendue`)."""
    return grandeurs["Gamma_e"] - 1.0


def _i_L_pas(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> float:
    """i_{L,t}/n_a, converti par `par_pas`, i_L lu à l'ouverture : taux des crédits par pas
    (renvoi : `eq:moteur-conversion-taux`), lu en phase 6 par la banque (B3, B5),
    l'investissement (F3) et les finances publiques (E5) (#161)."""
    return par_pas(TauxDeFlux(etat.i_L))


def _i_D_pas(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> float:
    """i_{D,t}/n_a, converti par `par_pas`, i_D lu à l'ouverture : taux des dépôts par pas
    (renvoi : `eq:moteur-conversion-taux`), lu en phase 6 par la banque (B4, B5),
    l'investissement (F3) et les finances publiques (E5) (#161)."""
    return par_pas(TauxDeFlux(etat.i_D))


def _b_bar(etat: object, parametres: object, grandeurs: Mapping[str, object]) -> float:
    """b̄_t, dette visée, en années de production potentielle (`formes_stationnaires.dette_visee`, qui porte la
    balise), lue en phase 2 par les finances publiques (#338). Indéfinie : `DetteViseeHorsDomaine`."""
    cause, motif = None, "valeur non finie"
    try:
        # Normalisations sans effet : `dette_visee` pose les siennes.
        b_bar = dette_visee(entrees_des_tables(parametres, pi_etoile=etat.pi_etoile, p_0=1.0, pr_0=1.0, N_pa_0=1.0),
                            leviers_de_reference(parametres))
        if math.isfinite(b_bar):
            return b_bar
    except (RichesseIndefinie, ZeroDivisionError, OverflowError) as exc:
        cause, motif = exc, f"{type(exc).__name__}, {exc}"
    raise DetteViseeHorsDomaine(f"dette visée indéfinie à la cible π* = {etat.pi_etoile!r} : {motif}", t=etat.t,
                                etape="0", bloc="moteur", nom="b_bar") from cause


GRANDEURS_OUVERTURE = (
    # Année et mois affichés : des rangs, non des durées (« années » reste l'unité
    # des durées et des horizons) ; leur type porte la nature (annotation du
    # 07/10/2026, point 6).
    GrandeurOuverture("annee", _annee, "eq:moteur-calendrier-date", "sans dimension"),
    GrandeurOuverture("mois", _mois, "eq:moteur-calendrier-date", "sans dimension"),
    GrandeurOuverture("date_de_decision", _date_de_decision, "eq:moteur-date-decision",
                      "sans dimension"),
    # Conversions partagées et facteur de croissance tendancielle, en tête des grandeurs
    # économiques, avant Γ^e (#61 ; #144, point 2 ; ADR 0013, annotation du 16/11/2026,
    # point 2). Labels de renvoi aux conversions, non balises (annotation du 07/10/2026 sur
    # #97, point 7) ; facteurs et taux par pas « sans dimension » (P96).
    GrandeurOuverture("facteur_g_pr", _facteur_g_pr, "eq:moteur-conversion-croissance",
                      "sans dimension"),
    GrandeurOuverture("facteur_g_N", _facteur_g_N, "eq:moteur-conversion-croissance",
                      "sans dimension"),
    GrandeurOuverture("facteur_g", _facteur_g, "eq:moteur-conversion-croissance",
                      "sans dimension"),
    GrandeurOuverture("delta_pas", _delta_pas, "eq:moteur-conversion-taux", "sans dimension"),
    # Facteur par pas de la cible π*_t lue à l'ouverture, converti une fois (#159 ; ADR 0014,
    # annotation du 22/12/2026, points 1 et 2) ; label de renvoi à la conversion.
    GrandeurOuverture("facteur_pi_etoile", _facteur_pi_etoile, "eq:moteur-conversion-croissance",
                      "sans dimension"),
    # Cible par pas, facteur de croissance nominale attendue et son taux par pas, après
    # `facteur_g` et `facteur_pi_etoile` (#61 ; ADR 0013, annotation du 14/11/2026, point 7).
    # La balise est dans la fonction de `Gamma_e` ; les deux autres labels sont des renvois.
    # Taux par pas : « sans dimension » (P96, aucune unité nouvelle).
    GrandeurOuverture("pi_etoile_pas", _cible_par_pas,
                      "eq:moteur-croissance-nominale-attendue", "sans dimension"),
    GrandeurOuverture("Gamma_e", _croissance_nominale_attendue,
                      "eq:moteur-croissance-nominale-attendue", "sans dimension"),
    GrandeurOuverture("gamma_e", _croissance_nominale_attendue_par_pas,
                      "eq:moteur-croissance-nominale-attendue", "sans dimension"),
    # Taux des crédits et des dépôts par pas, sur i_L et i_D lus à l'ouverture, convertis une
    # fois (#161 ; ADR 0014, annotation du 22/12/2026, points 1 à 3) ; labels de renvoi.
    GrandeurOuverture("i_L_pas", _i_L_pas, "eq:moteur-conversion-taux", "sans dimension"),
    GrandeurOuverture("i_D_pas", _i_D_pas, "eq:moteur-conversion-taux", "sans dimension"),
    # Dette visée, aux leviers de référence et à la cible en vigueur (#338 ; ADR 0014, annotation
    # du 01/01/2027, points 3 et 4) ; la balise est dans `formes_stationnaires.dette_visee`.
    GrandeurOuverture("b_bar", _b_bar, "eq:moteur-dette-visee", "années"),
)

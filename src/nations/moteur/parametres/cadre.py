"""Les trois paramètres du cadre : n_a, n_m, ε.

Contrat : ADR 0012, F1 ; ADR 0005, point 18 (paramètres typés, sans drapeau
de mode) ; ADR 0017, point 13 (ε_V fusionnée dans ε, décision M35 : trois
paramètres) et annotation du 22/12/2026 (domaine 0 < ε < 1, #229) ;
fiche « temps et comptabilité », § 9.2 et § 9.9 ;
spécification, `sec:cadre-calendrier`, `sec:cadre-identites` et
`tab:calibration`. Valeurs fixées par la décision M22 (ε : révisée par M35
sans changer de valeur) : aucune ne varie par archétype.

`CADRE` porte les trois valeurs sous leur nom : c'est l'objet que le moteur
passe au noyau (`ouvrir_pas`, protocole `ParametresCadre` : la tolérance en
`float`) et aux blocs (vue). Il est engendré des déclarations, qui restent la
seule source.
"""

from __future__ import annotations

from dataclasses import dataclass

from nations.moteur.parametres import (
    ENTIER_STRICTEMENT_POSITIF,
    Domaine,
    Parametre,
    domaine,
)

# n_m = 1 : un pas est un tour (M22, pt 1). Le calendrier écrit t = n − 1
# (`sec:cadre-calendrier`), forme qui n'est exacte que sous n_m = 1 : le
# domaine le déclare plutôt que de laisser une autre valeur fausser la date.
UN_PAS_PAR_TOUR = Domaine("entier égal à 1 (un pas est un tour, M22)",
                          lambda x: type(x) is int and x == 1)

PAS_PAR_AN = Parametre(
    "pas_par_an", "n_a", 12, "pas par an",
    "décision M22, pt 1 (ADR 0005, points 1 et 18)",
    ("eq:moteur-calendrier-date", "eq:moteur-conversion-taux",
     "eq:moteur-conversion-croissance", "eq:moteur-registre-prix", "eq:moteur-glissement"),
    ENTIER_STRICTEMENT_POSITIF)

PAS_PAR_TOUR = Parametre(
    "pas_par_tour", "n_m", 1, "pas par tour",
    "décision M22, pt 1 (ADR 0005, points 1, 2 et 18)",
    ("eq:moteur-date-decision",),
    UN_PAS_PAR_TOUR)

# ε : seule tolérance des identités du noyau, |r| ≤ ε × (S + F), incrément de l'identité
# cumulée compris (ADR 0017, points 1, 8 et 13 : ε_V fusionnée dans ε, valeur inchangée).
# Domaine 0 < ε < 1, strict (ADR 0017, annotation du 22/12/2026, #229) : S étant finie,
# ε × S ≤ S reste fini, hypothèse du premier temps |r| ≤ ε × S. Le noyau le vérifie aussi, à
# chaque ouverture (`grand_livre._verifier_tolerance`).
TOLERANCE_IDENTITE_PAS = Parametre(
    "tolerance_identite_pas", "ε", 1e-12, "sans dimension",
    "décision M35 (ADR 0017), révisant M22, point 14, Q4",
    ("eq:noyau-tolerance-pas", "eq:noyau-caisse-nette", "eq:noyau-tolerance-cumulee"),
    domaine("0 < ε < 1", lambda x: 0.0 < x < 1.0))

PARAMETRES_DU_CADRE = (PAS_PAR_AN, PAS_PAR_TOUR, TOLERANCE_IDENTITE_PAS)


@dataclass(frozen=True, slots=True)
class Cadre:
    """Les trois paramètres du cadre, sous leur nom, en `int` et `float`."""

    pas_par_an: int
    pas_par_tour: int
    tolerance_identite_pas: float


CADRE = Cadre(**{p.nom: p.valeur for p in PARAMETRES_DU_CADRE})

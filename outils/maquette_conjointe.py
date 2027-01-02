"""Maquette linéarisée de la boucle conjointe des blocs 2 à 9 : rayons et périodes cités (issue #65).

Contrat : issue #65 et son amendement du 05/10/2026 (P23 (a) : blocs 2 à 9,
une seule maquette conjointe, linéarisée autour de l'état stationnaire de
`outils/etat_stationnaire.py`). Pour chaque rayon spectral, période, demi-vie
et frontière de stabilité que la spécification
(`docs/specification/nations_et_marches.tex`) cite pour une boucle conjointe,
le script rend la valeur publiée, la valeur remesurée, l'écart et les repères
des lignes de la spécification et des fiches où le chiffre est écrit (label
de section, début de ligne de fiche ; `--lignes` rend leurs numéros, qui
changent à chaque ligne ajoutée au-dessus, #189). Verdicts : « reproduit » ou
« écart » à la dernière décimale publiée ; « sans objet » si la remesure
n'existe pas (racine réelle, frontière disparue), avec sa cause mesurée à
l'appel (`Chiffre.cause`) ; « origine » pour une valeur historique citée à
côté de sa remesure en vigueur, relevée à part (`Chiffre.origine`, #168).
La valeur d'origine elle-même n'est pas contrôlée : sa remesure est faite à
la table en vigueur, par le calcul de son jumeau. `juger_origines` contrôle
seulement le renvoi : présence du jumeau (chiffre en vigueur), son verdict
« reproduit », sa nature et l'égalité des remesures ; sinon
« écart » (#192, point 2). La cause ou le renvoi est publié en colonne
« justification » (clé `justification` du JSON) ; l'écart d'une valeur
d'origine est affiché « — » (le JSON garde sa valeur numérique).

**Indépendance.** Le script n'importe ni `src/` ni `archive/` ; il charge
`outils/etat_stationnaire.py` par son chemin, et par lui le résolveur
`nations.scenarios.stationnaire` et le module de ses formes fermées
(ADR 0015, point 14.3). Les cartes
d'un pas sont écrites depuis les règles des encadrés de la spécification,
repérées par leur identifiant (N1 à N11, T1 à T6, P1 à P4, H2 à H7, S1 à S7,
F1 à F4, B1 à B7, BC1 à BC9, E1 à E13) ; seuls l'état stationnaire du socle
complet, les paramètres de la table de calibration et la règle de
comparaison aux valeurs publiées viennent de `outils/etat_stationnaire.py`.
La carte du socle est une seconde transcription des règles, indépendante de
`etat_stationnaire.un_pas` : un test vérifie que les deux rendent la même
clôture depuis l'état initial résolu.

**Méthode.** Chaque maquette est une carte d'un pas x_t ↦ x_{t+1} sur les
variables d'état d'ouverture, évaluée au pas 0 depuis l'état stationnaire.
Les grandeurs qui croissent sur le sentier sont ramenées à la tendance : une
grandeur en u.m. est divisée par Γ̄ = G_r (1 + π̄)^{1/n_a}, un volume par
G_r = (1 + g_pr)^{1/n_a} (1 + g_N)^{1/n_a} (composés comme le moteur, P88,
lus sur `resolveur.facteurs` par `_cadre`), un prix par (1 + π̄)^{1/n_a} (un
logarithme est diminué du logarithme du facteur) ; les taux, les parts et le
chômage ne le sont pas. L'état stationnaire est alors un point fixe de la
carte détendue, ce
que le script contrôle (résidu publié). La jacobienne est calculée par
différences finies centrées, pas relatif `PAS_RELATIF` = 1e−6 de l'échelle
de chaque variable (son module, avec un plancher par famille : PIB du pas
pour les montants, production pour les volumes, 0,01 pour les taux), puis
mise à l'échelle (S⁻¹ J S, mêmes valeurs propres). Le rayon spectral est le
plus grand module des valeurs propres, hors de la racine nominale quand la
maquette la porte (une valeur propre telle que |λ − 1| ≤ 1e−8,
`sec:prix-conditions`), exclue une fois et contrôlée. La période d'une
racine complexe est 2π/|arg λ| tours ; la demi-vie d'une racine de module
inférieur à 1 est ln 0,5/ln |λ| tours. Une frontière de stabilité est
cherchée par bissection déterministe (`ITERATIONS_BISSECTION` pas) sur un
intervalle encadrant déclaré, le rayon y changeant de côté de 1 une seule
fois, contrôlé aux bornes et à neuf points intérieurs (`frontiere_ou_aucune`) ;
seuls les seuils de l'instabilité 18 (`seuil_18`) ne lisent que les bornes, un
test y contrôlant les points intérieurs. Coude de la règle d'emploi T4 : à l'état
stationnaire, N* égale la rétention, et les deux régimes de l'emploi sont
linéarisés séparément (hausse : N = N* ; baisse : N = rétention), comme le
fait la spécification ; N ≥ N* donne y = y* dans les deux (N5). Les autres
bornes (min et max) sont inactives à l'état stationnaire et gardées telles
quelles dans les cartes, sauf deux : le plancher de B6 dans la configuration
« fiche » des variantes de F (deux branches, ci-dessous) ; et, dans la carte
du socle, la borne technique y ≤ pr N de N5, omise (y = y*) : au plein emploi
(N = N^pa < N*), la carte s'écarte du moteur, sans effet sur la linéarisation
à l'état stationnaire, où N < N^pa. Un coude franchi
se lit sur l'écart des jacobiennes avant et arrière (`TOL_COUDE`).

**Maquettes.** Les chiffres cités ont été mesurés sur des maquettes dont les
hypothèses sont écrites dans le paragraphe qui les cite ; chaque relevé
nomme la sienne, et les paragraphes où il est cité (`Chiffre.ou`) ; une
valeur barrée (`\\barre`) n'est plus un chiffre publié (`sans_barres`) :
- `offre` : production N1 à N7, emploi égal à la demande de travail, demande
  d_t = A + m y_{t−1} (`sec:travail-conditions`) ; avec la règle de prix P1
  à P3 à coût unitaire exogène, plans en u.m. au prix du pas précédent
  prolongé de la cible (`sec:prix-conditions`) ; avec les règles de salaire
  T2 et T3, anticipation exogène égale à π̄ (boucle salaires -- prix) ;
- `investissement` : N1 à N7, S3 et S6, demande A + m y_{t−1} + I^{vol,plan},
  prix et taux exogènes (`sec:investissement-conditions`) ;
- `menages` : N1 à N7, T2 à T4 (deux régimes), P1 à P3, H2 à H6,
  anticipation exogène égale à π̄, dépense autonome en u.m. au prix du pas
  précédent prolongé de la cible, sans impôts ni transferts, i_D = 3 %
  (`sec:menages-conditions`, `sec:menages-inflation`, instabilité 17) ;
- `socle` : blocs 2 à 9 complets, linéarisés autour de l'état initial résolu
  d'`etat_stationnaire.etat_stationnaire` à ν_G = `NU_G` (valeur retenue),
  sous la règle budgétaire de référence (φ = 1)
  (`sec:banque_centrale-conditions`, `sec:finances_publiques-conditions`).
  E^CB et E^Bk y sont des états clos par les flux : la carte porte des
  directions qui violent les identités de bilan (`IDENTITES_SOCLE`), dont
  les gradients sont vecteurs propres à gauche de valeur propre 1/Γ̄. Le
  rayon relevé est la lecture (c), retenue par le mainteneur le 15/10/2026 :
  rayon sur la variété des identités, hors de la racine nominale et des
  racines en 1/Γ̄ des stocks tenus en niveau (E^CB, B_CB : ligne de la
  jacobienne égale à e_i/Γ̄), déclarées avec leur multiplicité et leur
  cause ; le rayon brut et celui de la variété sont publiés à côté
  (`lectures`). La grille du socle est la grille G de
  `docs/blocs/banque_centrale.md` (« Grille G »), écart déclaré en
  `ABSENTS_GRILLE`, augmentée de ζ ×0,5 et ×2 (`AJOUTS_GRILLE`, verdicts
  publiés sur les deux grilles) ; la marge conjointe de β, a_π et η_r
  (facteur commun à la frontière) et la couverture φ de E4 (φ*, table φ)
  sont mesurées sur la même carte ;
- `socle`, variantes écartées de F (fiche 6, § 3.N ; `sec:ecartees`) :
  seconde écriture, indépendante de `outils/contre_epreuve_financement.py`
  (#66), depuis les définitions de la fiche ; configurations « socle » et
  « fiche » (i_L = i_D = 3 %, ϑ = 0, τ_H = τ_F = 0), taux directeur selon
  BC1 ou tenu (avec ou sans π^e ancré), deux régimes de T4, λ_ti de base et
  ×2 ; les variantes sont les quatre écritures du levier sur p K^vol, les
  dépôts sur les ventes du pas et leur combinaison (`FINANCEMENTS`). L'état stationnaire d'une variante est celui d'`etat_stationnaire` au
  levier comptable (ou à ν_F) qui donne la cible de la variante
  (`parametres_etat`). Dans « fiche », B6 est à son coude (E^Bk = Π^Bk = 0) :
  ses deux branches sont linéarisées séparément, comme les deux régimes de
  T4, et l'écart des jacobiennes avant et arrière est publié pour chaque
  carte (`ecart_avant_arriere`).

Hypothèses de maquette que la spécification ne définit pas, déclarées
(questions à l'expert pilote dans le compte rendu de #65) :
- θ_H = 1 (« résultat courant des entreprises versé dans le pas ») se lit
  YD = p v + UC (y − v) + i_D V_H/n_a, stock valorisé au coût unitaire du
  pas ; la lecture au coût moyen pondéré de N8 est publiée à côté ;
- la lecture (a) (« glissement mesuré dans le terme d'entretien ») lit le
  glissement π_{t−1} dans γ^e et donc aussi dans Γ^e = 1 + γ^e de H2 ; la
  lecture de l'entretien seul est publiée à côté.

Usage : `uv run python outils/maquette_conjointe.py [--json FICHIER]` ; `--motifs-m27 [--json FICHIER]` ne
mesure que le critère de #190 (motifs de M27 à la table T1, P458 : `releve_motifs_m27`).
Codes de sortie : 0 si chaque carte tient son point fixe (résidu ≤
`TOL_POINT_FIXE` ; au socle, sur chaque carte de `cas_controles` ; aux
maquettes partielles, sur chaque carte de `cas_partiels`, #116), chaque
racine nominale attendue est trouvée, la variété
des identités est invariante (≤ `TOL_GAUCHE`, socle et variantes), aucun
coude n'est franchi par les différences finies (≤ `TOL_COUDE`) et les
racines en 1/Γ̄ de la variété sont celles des stocks `TENUS_ATTENDUS`
et la racine nominale est trouvée sur chaque carte du socle dont une
lecture (c) est publiée (`cas_controles`, `controles_tenus`), quels que soient les écarts aux valeurs publiées (ils
sont publiés : le visa relève de l'expert pilote et du mainteneur) ; 2
sinon. Déterministe : deux
exécutions donnent une sortie identique à l'octet.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
SPEC = RACINE / "docs" / "specification" / "nations_et_marches.tex"


def _charger(nom: str):
    """Module voisin de ce script, chargé par son chemin (`outils/` n'est pas un paquet)."""
    if nom in sys.modules:
        return sys.modules[nom]
    chemin = Path(__file__).resolve().parent / (nom + ".py")
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


es = _charger("etat_stationnaire")
jm = _charger("journal_des_mesures")  # partage de la spécification entre corps et journal (#319)

# --- Méthode commune --------------------------------------------------------------

PAS_RELATIF = 1e-6  # pas des différences finies centrées, relatif à l'échelle de la variable
TOL_RACINE_NOMINALE = 1e-8  # |λ − 1| de la racine nominale (sec:prix-conditions, sec:menages-conditions)
TOL_POINT_FIXE = 1e-10  # résidu du point fixe de la carte détendue, relatif à l'échelle de chaque variable
ITERATIONS_BISSECTION = 40
ECHANTILLONS_INTERIEURS = 9  # points intérieurs équidistants de `frontiere_ou_aucune` (pas d'un dixième ; #172)
NU_G = es.NU_G_RETENU  # ν_G retenu (décision du mainteneur du 05/10/2026, #84)
PLANCHER_TAUX = 0.01  # échelle plancher d'un taux ou d'une part, par an ou fraction

# Familles de variables : (nature, facteur de tendance sur un pas). « mult » : la valeur est divisée par le
# facteur ; « log » : le logarithme est diminué du logarithme du facteur.


@dataclass(frozen=True)
class Carte:
    """Carte d'un pas sur les variables d'état, avec son point stationnaire et sa détendance."""

    noms: tuple[str, ...]
    x0: np.ndarray  # état d'ouverture du pas 0, sur le sentier stationnaire
    echelle: np.ndarray  # échelle de chaque variable (pas des différences finies, résidus)
    log: np.ndarray  # booléens : variable en logarithme
    facteur: np.ndarray  # facteur de tendance d'un pas, par variable
    pas: object  # x_t ↦ x_{t+1}, en niveaux (ou logarithmes), au pas 0
    racine_nominale: bool  # la maquette porte une racine nominale (niveau des prix et des montants)

    def detendue(self, x: np.ndarray) -> np.ndarray:
        """x_{t+1} ramené à la tendance du pas 0."""
        y = np.asarray(self.pas(x), dtype=float)
        return np.where(self.log, y - np.log(self.facteur), y / self.facteur)


def residu_point_fixe(carte: Carte) -> float:
    """Plus grand écart du point fixe, relatif à l'échelle de chaque variable."""
    return float(np.max(np.abs(carte.detendue(carte.x0) - carte.x0) / carte.echelle))


def jacobienne(carte: Carte) -> np.ndarray:
    """Jacobienne de la carte détendue au point stationnaire, différences centrées, mise à l'échelle S⁻¹ J S."""
    k = len(carte.x0)
    J = np.empty((k, k))
    for j in range(k):
        h = PAS_RELATIF * carte.echelle[j]
        e = np.zeros(k)
        e[j] = h
        J[:, j] = (carte.detendue(carte.x0 + e) - carte.detendue(carte.x0 - e)) / (2 * h)
    return J * carte.echelle[None, :] / carte.echelle[:, None]


@dataclass(frozen=True)
class Spectre:
    rayon: float
    racine: complex  # racine dominante, hors racine nominale
    periode: float | None  # tours, si la racine dominante est complexe
    demi_vie: float | None  # tours, si |λ| < 1
    ecart_nominal: float | None  # |λ − 1| de la racine nominale exclue
    residu: float  # résidu du point fixe


def spectre(carte: Carte) -> Spectre:
    """Rayon spectral, hors racine nominale si la maquette la porte, avec période et demi-vie."""
    valeurs = np.linalg.eigvals(jacobienne(carte))
    valeurs = sorted(valeurs, key=lambda z: (-abs(z), z.real, z.imag))
    ecart_nominal = None
    if carte.racine_nominale:
        i = min(range(len(valeurs)), key=lambda q: abs(valeurs[q] - 1))
        ecart_nominal = float(abs(valeurs[i] - 1))
        valeurs = valeurs[:i] + valeurs[i + 1:]
    lam = complex(valeurs[0])
    rayon = abs(lam)
    periode = 2 * math.pi / abs(math.atan2(lam.imag, lam.real)) if abs(lam.imag) > 1e-12 else None
    demi_vie = math.log(0.5) / math.log(rayon) if 0 < rayon < 1 else None
    return Spectre(rayon, lam, periode, demi_vie, ecart_nominal, residu_point_fixe(carte))


def frontiere(rayon_de, bas: float, haut: float, iterations: int = ITERATIONS_BISSECTION) -> float:
    """Valeur du paramètre où le rayon passe 1, par bissection sur [bas ; haut] encadrant (contrôlé)."""
    r_bas, r_haut = rayon_de(bas), rayon_de(haut)
    if not (r_bas - 1) * (r_haut - 1) < 0:
        raise ValueError(f"intervalle non encadrant : rayon {r_bas!r} et {r_haut!r} aux bornes {bas} et {haut}")
    stable_en_bas = r_bas < 1
    for _ in range(iterations):
        milieu = 0.5 * (bas + haut)
        r_milieu = rayon_de(milieu)
        if not math.isfinite(r_milieu):
            raise ValueError(f"rayon {r_milieu!r} non fini au point {milieu} de la bissection")
        if (r_milieu < 1) == stable_en_bas:
            bas = milieu
        else:
            haut = milieu
    return 0.5 * (bas + haut)


def frontiere_ou_aucune(rayon_de, bas: float, haut: float) -> float | None:
    """Frontière de `frontiere`, ou sans objet (None) si le rayon, fini, est sous 1 aux deux bornes et aux
    `ECHANTILLONS_INTERIEURS` points intérieurs équidistants : régime stable sur tout l'intervalle, aucune frontière à
    publier (#45 : à λ_w = 0,18, les frontières en ν_H et h de l'instabilité 17 disparaissent de [0,3 ; 2] et [0,3 ; 1] ; « sans
    objet », M34). Un rayon non fini ou égal à 1 aux bornes reste refusé par `frontiere`. Bornes finies, un
    échantillon intérieur non fini, ou plus d'un passage de 1 sur l'échantillon (frontière double sous deux bornes
    stables, creux stable sous deux bornes instables, ou frontières multiples entre deux bornes de côtés opposés), est
    refusé par une erreur explicite (#172) : il passerait inaperçu aux seules bornes. Un rayon fini au-dessus de 1
    aux deux bornes et à chaque échantillon intérieur (instable aux deux bornes, sans passage échantillonné) est
    refusé par une erreur explicite, jamais publié « sans objet ». Un échantillon intérieur égal à 1 compte du côté
    stable (entre deux bornes de côtés opposés, `frontiere` y trouve la frontière). Un passage double entre deux
    échantillons voisins, ou une tangence à 1, reste hors de portée ; le pas est déclaré."""
    r_bas, r_haut = rayon_de(bas), rayon_de(haut)
    if not all(math.isfinite(r) and r != 1 for r in (r_bas, r_haut)):
        return frontiere(rayon_de, bas, haut)  # refus : intervalle non encadrant
    pas = (haut - bas) / (ECHANTILLONS_INTERIEURS + 1)
    echantillon = [(bas, r_bas)] + [(x, rayon_de(x)) for x in _points_interieurs(bas, haut)] + [(haut, r_haut)]
    for x, r in echantillon[1:-1]:
        if not math.isfinite(r):
            raise ValueError(f"rayon {r!r} non fini au point intérieur {x} de [{bas} ; {haut}]")
    passages = [x for (x, r), (_, r_suivant) in zip(echantillon, echantillon[1:]) if (r > 1) != (r_suivant > 1)]
    if len(passages) > 1:
        raise ValueError(f"{len(passages)} passages de 1 sur [{bas} ; {haut}] (échantillon de pas {pas!r}, après "
                         f"{passages}) : frontière double ou multiple, aucune frontière unique à publier")
    if r_bas > 1 and r_haut > 1:  # aucun passage échantillonné (un nombre pair en aurait levé au moins deux)
        raise ValueError(f"instable aux deux bornes et aux {ECHANTILLONS_INTERIEURS} points intérieurs : rayon "
                         f"{r_bas!r} et {r_haut!r} aux bornes {bas} et {haut}, aucun passage de 1 échantillonné")
    if not passages:
        return None
    return frontiere(rayon_de, bas, haut)


def _points_interieurs(bas: float, haut: float) -> list[float]:
    """Les `ECHANTILLONS_INTERIEURS` points intérieurs équidistants de [bas ; haut] (`frontiere_ou_aucune`)."""
    pas = (haut - bas) / (ECHANTILLONS_INTERIEURS + 1)
    return [bas + k * pas for k in range(1, ECHANTILLONS_INTERIEURS + 1)]


def _carte(variables: list[tuple[str, float, float, bool, float]], pas, racine_nominale: bool) -> Carte:
    """Assemble une carte depuis (nom, valeur, échelle plancher, en logarithme, facteur de tendance)."""
    noms = tuple(v[0] for v in variables)
    x0 = np.array([v[1] for v in variables], dtype=float)
    plancher = np.array([v[2] for v in variables], dtype=float)
    log = np.array([v[3] for v in variables], dtype=bool)
    facteur = np.array([v[4] for v in variables], dtype=float)
    echelle = np.where(log, 1.0, np.maximum(np.abs(x0), plancher))
    return Carte(noms, x0, echelle, log, facteur, pas, racine_nominale)


BASE = es.Parametres()


def _cadre(par, n_a: int | None = None, pi: float | None = None) -> dict[str, float]:
    """Facteurs du cadre (sec:cadre-calendrier) : croissance g, facteurs par pas, à `pi` (défaut : la cible).

    Lus sur `resolveur.facteurs` (P88, #253) : G_r = (1 + g_pr)^{1/n} (1 + g_N)^{1/n}, Γ̄ = G_r (1 + π)^{1/n},
    composés comme le moteur ; g, notation, n'entre ni dans G_r ni dans Γ̄.
    """
    n = par.n_a if n_a is None else n_a
    f = es.resolveur.facteurs(n, par.g_pr, par.g_N, par.pi_cible if pi is None else pi)
    return {"n": n, "g": f.g, "Gr": f.Gr, "Pp": f.Pp, "Gam": f.Gam, "gam": f.gam, "pis": f.pis}


# --- Maquette « offre » : production, stocks, emploi, prix, salaires ---------------------


@lru_cache(maxsize=None)
def carte_offre(m: float, prix: str = "fige", salaires: bool = False, lambda_v: float | None = None,
                lambda_IN: float | None = None, lambda_mu: float | None = None,
                psi_xi: float | None = None, lambda_w: float | None = None) -> Carte:
    """Production N1 à N7, emploi égal à la demande de travail, demande induite d_t = A + m y_{t−1}.

    `prix` : « fige » (prix tenu sur la tendance, sec:travail-conditions), « regle » (P1 à P3,
    sec:prix-conditions) ou « marge » (marge constante μ̄, comparaison de la boucle salaires -- prix).
    Sous un prix endogène, les plans sont en u.m. au prix du pas précédent prolongé de la cible,
    P_{t−1}(1 + π^pas)(A + m y_{t−1}), et la demande en volume est le plan divisé par p_t (N6).
    `salaires` : règles T2 et T3, anticipation exogène π^e = π* ; sinon coût unitaire exogène.
    Vitesses et ψ_ξ omis (None) : valeurs de `BASE`, lues à l'appel (#172).
    """
    par = BASE
    lambda_v = par.lambda_v if lambda_v is None else lambda_v
    lambda_IN = par.lambda_IN if lambda_IN is None else lambda_IN
    lambda_mu = par.lambda_mu if lambda_mu is None else lambda_mu
    psi_xi = par.psi_xi if psi_xi is None else psi_xi
    lambda_w = par.lambda_w if lambda_w is None else lambda_w
    c = _cadre(par)
    n, Gr, Pp, Gam = c["n"], c["Gr"], c["Pp"], c["Gam"]
    sig, mub, Ueq = par.sigma, par.mu_bar, par.U_eq
    v = 1.0
    y = v * (1 + n * sig * (Gr - 1))
    IN = n * sig * v
    y_m1 = y / Gr
    A = v - m * y_m1  # demande autonome en volume, résolue pour d = v
    pr = par.pr_0
    p = par.p_0
    W = p / (1 + mub) * pr
    N_pa = (y / pr) / (1 - Ueq)  # U = U^eq à l'état stationnaire
    variables = [("ve", v, v, False, Gr), ("IN_vol", IN, v, False, Gr), ("y_m1", y_m1, v, False, Gr)]
    if prix != "fige":
        variables.append(("lnP_m1", math.log(p / Pp), 1.0, True, Pp))
    if salaires:
        variables += [("lnW_m1", math.log(W / Gam), 1.0, True, Gam), ("U_m1", Ueq, PLANCHER_TAUX, False, 1.0)]
    idx = {nom: i for i, (nom, *_) in enumerate(variables)}

    def pas(x):
        ve, IN_vol, ym1 = x[idx["ve"]], x[idx["IN_vol"]], x[idx["y_m1"]]
        IN_star = n * sig * ve  # N2
        y_star = ve + (Gr - 1) * IN_star + lambda_IN / n * (IN_star - IN_vol)  # N3
        yy = y_star  # N4, N5 : emploi égal à la demande de travail
        sortie = {}
        if salaires:
            lW_m1, U_m1 = x[idx["lnW_m1"]], x[idx["U_m1"]]
            pr_m1 = pr / Gr
            omega = math.exp(lW_m1 - x[idx["lnP_m1"]]) / pr_m1  # T2
            lW = (lW_m1 + (math.log(1 + par.g_pr) + math.log(1 + par.pi_cible)) / n
                  + lambda_w / n * (math.log(1 / (1 + mub) / omega) - par.beta * (U_m1 - Ueq)))  # T3
            sortie["lnW_m1"] = lW
            sortie["U_m1"] = 1 - (yy / pr) / N_pa  # T4 (régime de hausse), T5
            lUC, lUC_m1 = lW - math.log(pr), lW_m1 - math.log(pr_m1)
        else:
            lUC = math.log(W / pr)
            lUC_m1 = lUC - math.log(Pp)
        if prix == "fige":
            d = A + m * ym1
        else:
            lP_m1 = x[idx["lnP_m1"]]
            if prix == "regle":
                xi = 1 - IN_vol / IN_star  # P1
                mu_t = (1 - lambda_mu / n) * (lP_m1 - lUC_m1) + lambda_mu / n * (math.log(1 + mub) + psi_xi * xi)  # P2
                lp = lUC + mu_t  # P3
            else:
                lp = lUC + math.log(1 + mub)
            d = math.exp(lP_m1) * Pp * (A + m * ym1) / math.exp(lp)  # N6 : plan en u.m. divisé par p_t
            sortie["lnP_m1"] = lp  # P4
        v_t = d  # N6, disponibilité inactive
        sortie["ve"] = Gr * ((1 - lambda_v / n) * ve + lambda_v / n * d)  # N1
        sortie["IN_vol"] = IN_vol + yy - v_t  # N7
        sortie["y_m1"] = yy
        return [sortie[nom] for nom, *_ in variables]

    return _carte(variables, pas, racine_nominale=salaires)


# --- Maquette « investissement » : boucle réduite investissement -- demande ---------------------


@lru_cache(maxsize=None)
def carte_investissement(m: float, ans: float = 2.0, lambda_ti: float | None = None) -> Carte:
    """N1 à N7, S3 et S6 ; demande A + m y_{t−1} + I^{vol,plan} ; prix et taux exogènes (ϱ_L = ϱ̄_L).

    `ans` : capital en années de production, κ/t̄u ; σ = 1,4/12 an (sec:investissement-conditions).
    `lambda_ti` omis (None) : valeur de `BASE`, lue à l'appel (#172).
    """
    par = BASE
    lambda_ti = par.lambda_ti if lambda_ti is None else lambda_ti
    c = _cadre(par)
    n, Gr = c["n"], c["Gr"]
    sig, delta, tub = par.sigma, par.delta, par.tu_bar
    kappa = ans * tub
    v = 1.0
    y = v * (1 + n * sig * (Gr - 1))
    IN = n * sig * v
    y_m1 = y / Gr
    K_vol = n * kappa * y / tub  # tu = t̄u
    I_vol = (Gr - 1 + delta / n) * K_vol  # N10 sur le sentier
    ti = I_vol / y  # S3 : I^{vol,plan} = ti Gr y_{t−1} = I_vol
    A = v - m * y_m1 - I_vol
    variables = [("ve", v, v, False, Gr), ("IN_vol", IN, v, False, Gr), ("y_m1", y_m1, v, False, Gr),
                 ("K_vol", K_vol, v, False, Gr), ("ti", ti, PLANCHER_TAUX, False, 1.0)]

    def pas(x):
        ve, IN_vol, ym1, Kv, ti_t = x
        IN_star = n * sig * ve  # N2
        yy = ve + (Gr - 1) * IN_star + par.lambda_IN / n * (IN_star - IN_vol)  # N3, N5
        I_plan = ti_t * Gr * ym1  # S3, ϱ_L = ϱ̄_L
        d = A + m * ym1 + I_plan
        tu = yy / (Kv / (n * kappa))  # N11
        return [Gr * ((1 - par.lambda_v / n) * ve + par.lambda_v / n * d),  # N1
                IN_vol + yy - d,  # N7
                yy,
                (1 - delta / n) * Kv + I_plan,  # N10
                ti_t * math.exp(lambda_ti / n * (tu - tub))]  # S6, t̄u* = t̄u

    return _carte(variables, pas, racine_nominale=False)


# --- Maquette « ménages » : production, travail, prix et ménages -----------------------------

LECTURES = ("cible", "a", "a_entretien", "hs_glissement", "hs_glissement_pas")
RESULTATS = ("cout_unitaire", "cout_moyen")


@lru_cache(maxsize=None)
def carte_menages(theta_H: float = 0.8, regime: str = "hausse", lecture: str = "cible", h: float = 1.0,
                  nu_H: float | None = None, n_a: int = 12, vitesses: float = 1.0, i_D: float = 0.03,
                  resultat: str = "cout_unitaire") -> Carte:
    """Blocs production (N1 à N8), travail (T2 à T6), prix (P1 à P3) et ménages (H2 à H6), sec:menages-conditions.

    Anticipation exogène π^e = π* ; dépense autonome (État et investissement) en u.m. au prix du pas
    précédent prolongé de la cible ; sans impôts ni transferts ; i_D exogène. `theta_H` : 0,8, les ménages
    reçoivent les salaires et les intérêts de leurs dépôts ; 1, aussi le résultat courant des entreprises,
    p v + UC (y − v) − WB (`resultat` = « cout_unitaire ») ou p v + ΔIN − WB au coût moyen de N8
    (« cout_moyen »). `lecture` : « cible » (H2 à H4 de la spécification) ; « a », richesse visée sur le
    revenu nominal, V* = ν_H n_a YD^e, et inflation lue sur le glissement π_{t−1} dans γ^e, donc dans
    Γ^e = 1 + γ^e de H2, avec un poids `h` (correction partielle) ; « a_entretien », même chose, le
    glissement n'entrant que dans le terme d'entretien de H4 ; « hs_glissement », richesse de Haig-Simons,
    π^{*,pas} de H3 et γ^e (H2, H4) lus sur le glissement ; « hs_glissement_pas », π^{*,pas} de H3 seul lu
    sur le glissement. `vitesses` multiplie λ_v, λ_IN, λ_w, λ_N, λ_μ et λ_H. `nu_H` omis (None) : valeur de
    `BASE`, lue à l'appel (#172).
    """
    if lecture not in LECTURES or resultat not in RESULTATS or regime not in ("hausse", "baisse"):
        raise ValueError(f"maquette ménages : lecture {lecture!r}, résultat {resultat!r}, régime {regime!r}")
    par = BASE
    nu_H = par.nu_H if nu_H is None else nu_H
    c = _cadre(par, n_a)
    n, Gr, Pp, Gam, gam, pis = c["n"], c["Gr"], c["Pp"], c["Gam"], c["gam"], c["pis"]
    pi = par.pi_cible
    sig, mub, Ueq = par.sigma, par.mu_bar, par.U_eq
    lv, lIN, lw, lN = (vitesses * par.lambda_v, vitesses * par.lambda_IN, vitesses * par.lambda_w,
                       vitesses * par.lambda_N)
    lmu, lH = vitesses * par.lambda_mu, vitesses * par.lambda_H
    distribue = theta_H == 1.0
    if theta_H not in (0.8, 1.0):
        raise ValueError(f"θ_H = {theta_H!r} : 0,8 ou 1 attendu")
    # État stationnaire de la maquette (formes fermées).
    v = 1.0
    y = v * (1 + n * sig * (Gr - 1))
    IN_vol = n * sig * v
    p = 1.0
    UC = p / (1 + mub)
    pr = 1.0
    W = UC * pr
    N = y / pr
    N_pa = N / (1 - Ueq)
    IN = es.rho_IN(n, sig, par.g_pr, par.g_N, pi) * UC * IN_vol  # valeur comptable des stocks (N8)
    dIN = gam * IN
    WB = W * N
    if distribue:
        Y_o = p * v + UC * (y - v) if resultat == "cout_unitaire" else p * v + dIN
    else:
        Y_o = WB
    # Richesse stationnaire : C = YD − γ̄ V (entretien) égale à la règle H4, YD = Y_o + i_D V/n_a.
    if lecture in ("a", "a_entretien"):
        D_H = nu_H * n * Y_o / (1 - nu_H * i_D)  # V* = ν_H n_a YD
    else:
        D_H = nu_H * n * Y_o / (1 + nu_H * n * pis - nu_H * i_D)  # V* = ν_H n_a (YD − π^pas V)
    YD = Y_o + i_D * D_H / n
    C = YD - gam * D_H
    autonome = p * v - C  # dépense autonome en u.m. au pas 0
    registre = [math.log(p) - u * math.log(Pp) for u in range(1, n + 2)]  # ln P_{t−u}
    variables = [("ve", v, v, False, Gr), ("IN_vol", IN_vol, v, False, Gr)]
    variables += [(f"lnP_{u}", registre[u - 1], 1.0, True, Pp) for u in range(1, n + 2)]
    variables += [("lnW_m1", math.log(W / Gam), 1.0, True, Gam), ("N_m1", N, N, False, 1.0),
                  ("D_H", D_H, D_H, False, Gam), ("YD_m1", YD / Gam, YD, False, Gam), ("IN", IN, IN, False, Gam)]
    idx = {nom: i for i, (nom, *_) in enumerate(variables)}
    i_P = idx["lnP_1"]

    def pas(x):
        ve, INv = x[idx["ve"]], x[idx["IN_vol"]]
        lP = x[i_P:i_P + n + 1]
        lW_m1, N_m1, DH, YD_m1, IN_nom = (x[idx[k]] for k in ("lnW_m1", "N_m1", "D_H", "YD_m1", "IN"))
        # Phase 1 : salaires (T2, T3), π^e = π*.
        U_m1 = 1 - N_m1 / N_pa
        pr_m1 = pr / Gr
        omega = math.exp(lW_m1 - lP[0]) / pr_m1  # T2
        lW = (lW_m1 + (math.log(1 + par.g_pr) + math.log(1 + pi)) / n
              + lw / n * (math.log(1 / (1 + mub) / omega) - par.beta * (U_m1 - Ueq)))  # T3
        Wt = math.exp(lW)
        # Phase 2 : plans (N2 à N4, N8, H2 à H5).
        IN_star = n * sig * ve  # N2
        y_star = ve + (Gr - 1) * IN_star + lIN / n * (IN_star - INv)  # N3
        N_star = y_star / pr  # N4
        UCt = Wt / pr  # N8
        pi_m = math.exp(lP[0] - lP[n]) - 1  # glissement du tour précédent (registre)
        pi_lu = pi + h * (pi_m - pi)
        c_lu = _cadre(par, n, pi_lu)  # Γ^e lu sur le glissement, composé comme le moteur (P88)
        gam_lu, pis_lu = c_lu["gam"], c_lu["pis"]
        if lecture == "cible":
            YDe = Gam * YD_m1  # H2
            V_star = nu_H * n * (YDe - pis * DH)  # H3
            entretien = gam
        elif lecture == "a":
            YDe = (1 + gam_lu) * YD_m1
            V_star = nu_H * n * YDe
            entretien = gam_lu
        elif lecture == "a_entretien":
            YDe = Gam * YD_m1
            V_star = nu_H * n * YDe
            entretien = gam_lu
        elif lecture == "hs_glissement":
            YDe = (1 + gam_lu) * YD_m1
            V_star = nu_H * n * (YDe - pis_lu * DH)
            entretien = gam_lu
        else:  # hs_glissement_pas
            YDe = Gam * YD_m1
            V_star = nu_H * n * (YDe - pis_lu * DH)
            entretien = gam
        C_plan = min(DH, max(0.0, YDe - entretien * DH - lH / n * (V_star - DH)))  # H4, H5
        # Phase 4 : emploi (T4, un régime), production (N5 : y = y*, N ≥ N*).
        N_t = N_star if regime == "hausse" else (1 - lN / n) * N_m1 + lN / n * N_star  # T4, g_N = 0
        y_t = y_star
        WB_t = Wt * N_t  # T6
        # Phase 5 : prix (P1 à P3), ventes (N6, N7), consommation (H6).
        xi = 1 - INv / IN_star  # P1
        lUC_m1 = lW_m1 - math.log(pr_m1)
        mu_t = (1 - lmu / n) * (lP[0] - lUC_m1) + lmu / n * (math.log(1 + mub) + par.psi_xi * xi)  # P2
        lp = math.log(UCt) + mu_t  # P3
        p_t = math.exp(lp)
        A_plan = math.exp(lP[0]) * Pp * autonome  # plan autonome en u.m., au prix précédent prolongé
        d = (C_plan + A_plan) / p_t  # N6
        v_t = min(d, INv + y_t)
        C_t = p_t * v_t * C_plan / (C_plan + A_plan)  # H6
        cm = (IN_nom + UCt * y_t) / (INv + y_t)  # N8
        dIN_t = UCt * y_t - cm * v_t
        # Phase 6 et 9 : revenu disponible (H7).
        if distribue:
            Y_o_t = p_t * v_t + (UCt * (y_t - v_t) if resultat == "cout_unitaire" else dIN_t)
        else:
            Y_o_t = WB_t
        YD_t = Y_o_t + i_D * DH / n
        sortie = [Gr * ((1 - lv / n) * ve + lv / n * d),  # N1
                  INv + y_t - v_t]  # N7
        sortie += [lp] + list(lP[:n])  # P4, avancée du registre
        sortie += [lW, N_t, DH + YD_t - C_t, YD_t, IN_nom + dIN_t]
        return sortie

    return _carte(variables, pas, racine_nominale=True)


# --- Maquette « socle » : blocs 2 à 9 -------------------------------------------------------

NOMINAUX = ("W_m1", "IN", "K", "T_F_m1", "L", "D_F", "YD_m1", "D_H", "E_Bk", "L_CB", "Res", "B_Bk", "B_CB",
            "M_G", "E_CB", "Y_HS_m1")
VOLUMES = ("ve", "IN_vol", "K_vol", "y_m1")
TAUX = ("U_m1", "ti", "i_L", "i_D", "r_hat", "pi_e")


def etat_endette(par) -> dict:
    """État résolu d'`etat_stationnaire`, refusé si la dette est éteinte : les cartes sont écrites sans la borne du rachat (E9 à
    E11, M57), autour d'une dette positive, et un État sans dette n'est pas leur point fixe (P748, #148)."""
    e = es.etat_stationnaire(par)
    if not e["B"] > 0:
        raise es.HorsDomaine(f"B = {e['B']!r} : dette brute > 0 attendue, les cartes n'ont pas la borne du rachat (M57)")
    return e


@lru_cache(maxsize=None)
def etat_socle(par) -> tuple[dict, dict]:
    """État résolu d'`etat_stationnaire` et ouverture du pas 0 (`ouverture`), pour `par`."""
    e = etat_endette(par)
    return e, es.ouverture(e, par)


# Variantes écartées de la règle de financement F (fiche 6, § 3.N ; sec:ecartees), seconde écriture depuis
# leurs définitions (issues #65 et #66). « Levier sur p K^vol » : la cible de crédit de F1 est
# lv*·p_lu·K_lu au lieu de lv*·[(1 − δ/n_a)K + p̂ I^{vol,plan}], selon les quatre écritures de la fiche :
# prix p̂_t = p_{t−1}(1 + π*)^{1/n_a} ou p_{t−1}, capital d'ouverture K^vol_t ou après investissement
# (1 − δ/n_a)K^vol_t + I^{vol,plan}_t. « Dépôts sur les ventes du pas » : la cible de F2 est ν_F n_a p_t v_t
# au lieu de ν_F n_a p_{t−1}(1 + π*)^{2/n_a} v^e_{t+1}, levier comptable. Combinaison des deux (première ligne du
# tableau de la fiche, 1,4925) : levier sur p K^vol dans l'écriture de la précision de la fiche (L^cible =
# lv*·p̂_t·K^vol_t d'ouverture) et dépôts sur les ventes du pas.
LEVIERS_PK = {"levier_pK.p_hat.ouverture": ("p_hat", "ouverture"),
              "levier_pK.p_prec.ouverture": ("p_prec", "ouverture"),
              "levier_pK.p_hat.apres": ("p_hat", "apres"), "levier_pK.p_prec.apres": ("p_prec", "apres")}
LEVIER_PK_DEPOTS_VENTES = "levier_pK.p_hat.ouverture+depots_ventes"
FINANCEMENTS = ("F",) + tuple(LEVIERS_PK) + ("depots_ventes", LEVIER_PK_DEPOTS_VENTES)


def ecritures_financement(financement: str) -> tuple[str | None, bool]:
    """Écriture du levier sur p K^vol (clé de `LEVIERS_PK`, None : F1 retenue) et dépôts sur les ventes du pas."""
    if financement == LEVIER_PK_DEPOTS_VENTES:
        return "levier_pK.p_hat.ouverture", True
    if financement in LEVIERS_PK:
        return financement, False
    if financement in ("F", "depots_ventes"):
        return None, financement == "depots_ventes"
    raise ValueError(f"financement {financement!r}")
TAUX_SOCLE = ("regle", "exogene", "exogene_ancre")
# B6 : « regle », max(0, ·) tel qu'écrit ; « verse », argument sans plancher ; « plancher », dividende nul.
# Les deux dernières sont les deux branches du coude de B6, linéarisées séparément là où il est atteint à
# l'état stationnaire (ϑ = 0 et i_L = i_D = i_CB : E^Bk = Π^Bk = 0, configuration « fiche »).
BRANCHES_B6 = ("regle", "verse", "plancher")


def parametres_etat(par, financement: str = "F"):
    """Paramètres dont l'état résolu d'`etat_stationnaire` est le point stationnaire de la variante de F.

    `etat_stationnaire` résout la règle F retenue, L = lv K et D_F = ν_F n_a p v. Sous une variante, la cible
    au point stationnaire vaut L_{t+1} = Γ̄ L_t (resp. D_{F,t+1} = Γ̄ D_{F,t}) : le levier comptable (resp.
    ν_F) de l'état est celui qui donne ce stock, la règle de la variante gardant lv* (resp. ν_F) déclaré.
    K, K^vol, p et v ne dépendent ni de lv ni de ν_F (formes fermées, étapes 2 et 3). Le résidu du point
    fixe de la carte contrôle cette résolution.
    """
    levier, depots_ventes = ecritures_financement(financement)
    if financement == "F":
        return par
    e = etat_endette(par)
    c = _cadre(par)
    etat = par
    if levier is not None:
        prix, capital = LEVIERS_PK[levier]
        p_lu = e["p"] if prix == "p_hat" else e["p"] / c["Pp"]  # P_{t−1} = p/(1 + π̄)^{1/n_a}
        K_lu = e["K_vol"] if capital == "ouverture" else (1 - par.delta / par.n_a) * e["K_vol"] + e["I_vol"]
        etat = replace(etat, lv=par.lv * p_lu * K_lu / (c["Gam"] * e["K"]))
    if depots_ventes:
        etat = replace(etat, nu_F=par.nu_F / c["Gam"])  # D_{F,t+1} = ν_F n_a p v, D_{F,t} = D_{F,t+1}/Γ̄
    return etat


@lru_cache(maxsize=None)
def carte_socle(par, regime: str = "hausse", taux: str = "regle", financement: str = "F",
                B6: str = "regle") -> Carte:
    """Blocs 2 à 9 du socle, sur l'ouverture de l'état initial résolu (`etat_stationnaire.ouverture`).

    Variables d'état : registre de l'indice (n_a + 1 niveaux), N_{t−1}, U_{t−1}, W_{t−1}, v^e, IN^vol,
    IN, K^vol, K, ti, y_{t−1}, T_{F,t−1}, L, D_F, YD_{t−1}, D_H, i_L, i_D, E^Bk, L^CB, Res, B_Bk, B_CB,
    M^G, E^CB, r̂*, π^e, Y^HS_{t−1}. Exogènes, tenues sur leur sentier : pr, N^pa (T1, N9), la cible
    (BC4, levier fermé), θ_G (levier), ϱ̄_L et ϱ̄_D (constantes de l'état), B_H ≡ 0 (C42), et la dette visée b̄, qui ne
    dépend que de la cible : celle de l'état de `parametres_etat`, dont la carte part (#338).

    `taux` : « regle » (BC1 à BC3) ; « exogene », taux directeur tenu à sa valeur stationnaire (BC1 et BC2
    hors de la boucle, d'où i_L et i_D constants par B1 et B2), anticipation adaptative BC3 gardée ;
    « exogene_ancre », de plus π^e tenu à π* (BC3 hors de la boucle, comme la maquette `menages`).
    `financement` : F retenue ou une variante écartée (`FINANCEMENTS`), sur l'état de `parametres_etat`.
    `B6` : `BRANCHES_B6`.
    """
    if regime not in ("hausse", "baisse") or taux not in TAUX_SOCLE or financement not in FINANCEMENTS \
            or B6 not in BRANCHES_B6:
        raise ValueError(f"régime {regime!r}, taux {taux!r}, financement {financement!r}, B6 {B6!r}")
    levier, depots_ventes = ecritures_financement(financement)
    par_etat = parametres_etat(par, financement)
    e, o = etat_socle(par_etat)
    b_bar = es.dette_visee(par_etat)
    n = par.n_a
    c = _cadre(par)
    Gr, Pp, Gam = c["Gr"], c["Pp"], c["Gam"]
    G_N = (1 + par.g_N) ** (1 / n)
    echelle_nom = e["PIB"]
    variables = [(f"P_{u}", o["registre"][u - 1], o["registre"][u - 1], False, Pp) for u in range(1, n + 2)]
    variables.append(("N_m1", o["N_m1"], o["N_m1"], False, G_N))
    for nom in ("U_m1", "W_m1", "ve", "IN_vol", "IN", "K_vol", "K", "ti", "y_m1", "T_F_m1", "L", "D_F",
                "YD_m1", "D_H", "i_L", "i_D", "E_Bk", "L_CB", "Res", "B_Bk", "B_CB", "M_G", "E_CB", "r_hat",
                "pi_e", "Y_HS_m1"):
        if nom in NOMINAUX:
            variables.append((nom, o[nom], echelle_nom, False, Gam))
        elif nom in VOLUMES:
            variables.append((nom, o[nom], e["y"], False, Gr))
        else:
            variables.append((nom, o[nom], PLANCHER_TAUX, False, 1.0))
    idx = {nom: i for i, (nom, *_) in enumerate(variables)}
    pr, N_pa, pi_c, theta_G = o["pr"], o["N_pa"], o["pi_cible"], o["theta_G"]
    rho_bar, rho_bar_D = o["rho_bar_L"], o["rho_bar_D"]

    def pas(x):
        s = {nom: x[i] for nom, i in idx.items()}
        P = [s[f"P_{u}"] for u in range(1, n + 2)]
        # Phase 0 : facteurs du moteur sur la cible d'ouverture (sec:cadre-calendrier).
        c_e = _cadre(par, n, pi_c)  # P88
        Gam_e, gam_e, pis = c_e["Gam"], c_e["gam"], c_e["pis"]
        # Phase 1 : salaire (T2, T3) ; règle de taux et anticipation (BC1 à BC3, BC6).
        pi_prec = P[0] / P[n] - 1
        pr_m1 = pr / ((1 + par.g_pr) ** (1 / n))
        omega = s["W_m1"] / (P[0] * pr_m1)  # T2
        W = math.exp(math.log(s["W_m1"]) + (math.log(1 + par.g_pr) + math.log(1 + s["pi_e"])) / n
                     + par.lambda_w / n * (math.log(1 / (1 + par.mu_bar) / omega)
                                           - par.beta * (s["U_m1"] - par.U_eq)))  # T3
        if taux == "regle":
            i_CB = (1 + s["r_hat"]) * (1 + pi_c) + par.a_pi * (pi_prec - pi_c) - 1  # BC1
            r_hat_1 = s["r_hat"] + par.a_I / n * (math.log1p(pi_prec) - math.log1p(pi_c))  # BC2, forme en log (P415)
        else:
            i_CB, r_hat_1 = e["i_CB"], e["r_hat"]  # taux directeur tenu, BC1 et BC2 hors de la boucle
        if taux == "exogene_ancre":
            pi_e_1 = e["pi_e"]  # anticipation ancrée sur la cible, BC3 hors de la boucle
        else:
            pi_e_1 = s["pi_e"] + par.lambda_e / n * (pi_prec - s["pi_e"])  # BC3
        Pi_CB = i_CB * (s["B_CB"] + s["L_CB"] - s["Res"]) / n  # BC6, i_B = i_res = i_CB
        # Phase 2 : plans (N2 à N4, N8, H2 à H5, S1 à S4, E1, E3, E4, E6).
        IN_star = n * par.sigma * s["ve"]  # N2
        y_star = max(0.0, s["ve"] + (Gr - 1) * IN_star + par.lambda_IN / n * (IN_star - s["IN_vol"]))  # N3
        N_star = y_star / pr  # N4
        UC = W / pr  # N8
        YD_e = Gam_e * s["YD_m1"]  # H2
        V_H = s["D_H"]  # B_H ≡ 0
        V_star = par.nu_H * n * (YD_e - pis * V_H)  # H3
        rho_D = (1 + s["i_D"]) / (1 + pi_c) - 1  # taux réel des dépôts (eq:menages-taux-reel-depots)
        V_ponderee = math.exp(-par.eta_D * (rho_D - rho_bar_D)) * V_H
        C_plan = min(s["D_H"], max(0.0, YD_e - gam_e * V_H - par.lambda_H / n * (V_star - V_ponderee)))  # H4, H5
        rho_L = (1 + s["i_L"]) / (1 + pi_c) - 1  # S1
        tu_star = par.tu_bar * math.exp(par.zeta * (rho_L - rho_bar))  # S2
        I_plan = P[0] * (1 + pis) * s["ti"] * Gr * s["y_m1"] * math.exp(-par.eta_r * (rho_L - rho_bar))  # S3, S4
        y_pot = pr * (1 - par.U_eq) * N_pa
        G_plan = min(s["M_G"], P[0] * (1 + pis) * theta_G * y_pot)  # E1
        B = s["B_Bk"] + s["B_CB"]  # B_H ≡ 0
        i_ref = (1 + par.rbar) * (1 + pi_c) - 1
        T_cou = par.phi * (i_CB - i_ref) * (B - s["M_G"] - s["E_CB"]) / n  # E4
        D_bar = b_bar * n * P[0] * (1 + pis) * y_pot  # dette visée
        T_rap = par.phi_b / n * (B - s["M_G"] - s["E_CB"] - D_bar)  # rappel de dette
        T_H = par.tau_H * Gam_e * s["Y_HS_m1"] + T_cou + T_rap  # E3
        Tr_lev = P[0] * (1 + pis) * par.theta_Tr * y_pot
        Tr = min(Tr_lev, max(0.0, s["M_G"] + T_H - i_CB * B / n - G_plan))  # E6
        # Phase 3 : crédit (F1), sans refus.
        if levier is not None:
            prix, capital = LEVIERS_PK[levier]
            p_hat = P[0] * (1 + pis)
            p_lu = p_hat if prix == "p_hat" else P[0]
            K_lu = s["K_vol"] if capital == "ouverture" else (1 - par.delta / n) * s["K_vol"] + I_plan / p_hat
            dL_d = par.lv * p_lu * K_lu - s["L"]  # variante écartée : levier sur p K^vol
        else:
            dL_d = par.lv * ((1 - par.delta / n) * s["K"] + I_plan) - s["L"]
        dL = (1 - par.varsigma_L) * max(dL_d, 0.0) + min(dL_d, 0.0)
        # Phase 4 : emploi (T4, un régime ; borne N^pa inactive), production (N5 : y = y*), N11.
        if regime == "hausse":
            N = N_star
        else:
            N = G_N * (1 - par.lambda_N / n) * s["N_m1"] + par.lambda_N / n * N_star
        N = min(N_pa, N)
        U = 1 - N / N_pa  # T5
        WB = W * N  # T6
        y = y_star  # N5 sans min(y* ; pr N) : écart au moteur au plein emploi seulement (docstring du module)
        tu = y / (s["K_vol"] / (n * par.kappa))  # N11
        # Phase 5 : prix (P1 à P4), ventes (N6, N7), acheteurs (H6, S5, E2), N1, N8 à N10, S6.
        xi = 1 - s["IN_vol"] / IN_star  # P1
        UC_m1 = s["W_m1"] / pr_m1
        mu_t = ((1 - par.lambda_mu / n) * math.log(P[0] / UC_m1)
                + par.lambda_mu / n * (math.log(1 + par.mu_bar) + par.psi_xi * xi))  # P2
        p = UC * math.exp(mu_t)  # P3
        d_H, d_F, d_G = C_plan / p, I_plan / p, G_plan / p  # N6
        d = d_H + d_F + d_G
        v = min(d, s["IN_vol"] + y)
        C, I, G = p * v / d * d_H, p * v / d * d_F, p * v / d * d_G  # H6, S5, E2
        cm = (s["IN"] + UC * y) / (s["IN_vol"] + y)  # N8
        dIN = UC * y - cm * v
        ve_1 = Gr * ((1 - par.lambda_v / n) * s["ve"] + par.lambda_v / n * d)  # N1
        K_vol_1 = (1 - par.delta / n) * s["K_vol"] + v / d * d_F  # N10
        ti_1 = s["ti"] * math.exp(par.lambda_ti / n * (tu - tu_star))  # S6
        # Phase 6 : amortissement, intérêts, impôt des entreprises, dividendes (S7, B3 à B6, E5, F2 à F4).
        amort = par.delta * s["K"] / n  # S7
        l9 = s["i_L"] * s["L"] / n  # B3
        l10_H, l10_F = s["i_D"] * s["D_H"] / n, s["i_D"] * s["D_F"] / n  # B4
        T_F = par.tau_F * (C + G + I + dIN - WB - amort - l9 + l10_F)  # E5
        if depots_ventes:
            D_F_star = par.nu_F * n * p * v  # variante écartée : dépôts visés sur les ventes du pas
        else:
            D_F_star = par.nu_F * n * P[0] * (1 + pis) ** 2 * ve_1  # F2
        T_F_e = Gam_e * s["T_F_m1"]  # F4
        Div_F = max(0.0, s["D_F"] + dL + C + G - WB - l9 + l10_F - T_F_e - D_F_star)  # F3
        L_1 = s["L"] + dL
        Pi_Bk = (s["i_L"] * s["L"] + i_CB * s["B_Bk"] + i_CB * s["Res"] - s["i_D"] * (s["D_H"] + s["D_F"])
                 - i_CB * s["L_CB"]) / n  # B5
        arg_B6 = s["E_Bk"] + Pi_Bk - par.vartheta * L_1
        Div_Bk = {"regle": max(0.0, arg_B6), "verse": arg_B6, "plancher": 0.0}[B6]  # B6
        l11b, l11c = i_CB * s["B_Bk"] / n, i_CB * s["B_CB"] / n  # E7, ligne 11a nulle
        # Phase 7 : émission (E8 à E11), revenu de Haig-Simons (E12).
        # E8, forme RD (M36) : paiements dus, parts non payées comprises (nulles sur le sentier) ;
        # max(x, 0.0) propage un NaN, comme `encaisse_visee`.
        PB = (G + Tr + max(i_CB * B / n, 0.0) + max(0.0 - Pi_CB, 0.0)
              + (P[0] * (1 + pis) * theta_G * y_pot - G_plan) + (Tr_lev - Tr))  # E8
        Em = G + Tr + i_CB * B / n - T_H - T_F - Pi_CB + par.nu_G * PB - s["M_G"]  # E9
        dB_CB = par.theta_CB * Em  # E10
        dB_Bk = (1 - par.varsigma_B) * (Em - dB_CB)  # E11
        Y_HS = WB + l10_H + Div_F + Div_Bk - pis * s["D_H"] - T_cou  # E12
        # Phase 8 : compte du Trésor, réserves et refinancement (BC7 à BC9, B7), taux du pas suivant (B1, B2).
        M_G_8a = s["M_G"] - G - Tr + T_H + T_F - l11b - l11c + dB_Bk + dB_CB
        Res_8b = s["Res"] + G + Tr - T_H - T_F + l11b + i_CB * s["Res"] / n - i_CB * s["L_CB"] / n - dB_Bk
        # B7 en forme −min, comme le script d'état stationnaire (P93 ; ADR 0013, annotation du 14/11/2026,
        # point 9) : Res_{t+1} ≥ 0, L^CB_{t+1} ≥ 0 et Res_{t+1} L^CB_{t+1} = 0 exactement.
        dL_CB = -min(Res_8b, s["L_CB"])  # B7
        L_CB_1 = s["L_CB"] + dL_CB
        Res_1 = Res_8b + dL_CB
        # Phase 9 : revenu disponible (H7), registre, postes de clôture par les flux.
        YD = WB + Tr - T_H + l10_H + Div_F + Div_Bk  # H7
        suivant = {
            "N_m1": N, "U_m1": U, "W_m1": W, "ve": ve_1, "IN_vol": s["IN_vol"] + y - v, "IN": s["IN"] + dIN,
            "K_vol": K_vol_1, "K": s["K"] + I - amort, "ti": ti_1, "y_m1": y, "T_F_m1": T_F, "L": L_1,
            "D_F": s["D_F"] + dL - WB + C + G - l9 + l10_F - T_F - Div_F, "YD_m1": YD,
            "D_H": s["D_H"] + YD - C, "i_L": i_CB + par.varpi_L, "i_D": i_CB - par.varpi_D,
            "E_Bk": s["E_Bk"] + Pi_Bk - Div_Bk, "L_CB": L_CB_1, "Res": Res_1, "B_Bk": s["B_Bk"] + dB_Bk,
            "B_CB": s["B_CB"] + dB_CB, "M_G": M_G_8a + Pi_CB, "E_CB": s["E_CB"], "r_hat": r_hat_1,
            "pi_e": pi_e_1, "Y_HS_m1": Y_HS,
        }
        registre = [p] + P[:n]
        return registre + [suivant[nom] for nom, *_ in variables[n + 1:]]

    return _carte(variables, pas, racine_nominale=True)


def parametres_socle(pi: float = 0.02, n_a: int = 12, facteurs: dict[str, float] | None = None):
    """Paramètres du socle : table T1 de M34 (`tab:calibration` ; paramètres non recalibrés à leur valeur indicative),
    lue dans `BASE`, ν_G retenu, π* = π̄ et vitesses multipliées.

    Domaine contrôlé comme le moteur (décision du mainteneur du 01/12/2026, #231) : un paramètre hors des
    conditions `*-conditions` (0 < a_π < 1,5 compris) est refusé par `es.controler_domaine` (`HorsDomaine`),
    jamais écrêté ; les tables du moteur refusent le même ensemble (`varier`). Le contrôle porte sur les seuls
    paramètres rendus ici : les variantes construites ensuite par `replace` (bissection en φ hors de {0 ; 1},
    `sec:finances_publiques-conditions` ; configuration de la fiche à ϑ = 0, `parametres_fiche`) sont des
    explorations hors domaine assumées, antérieures à ce contrôle et hors de la marge conjointe (audit du
    rang 6 de la ligne 15, Q2). Les variantes en ζ sous φ = 0 (`rayon_phi_zeta`, donc `zeta_critique`, et
    `zeta_bascule_c62`) sont contrôlées après leur remplacement (#234, point 5)."""
    par = replace(BASE, pi_cible=pi, n_a=n_a, nu_G=NU_G)
    if facteurs:
        par = replace(par, **{k: getattr(par, k) * f for k, f in sorted(facteurs.items())})
    es.controler_domaine(par)
    return par


def parametres_fiche(pi: float = 0.02):
    """Configuration « fiche » des variantes de F : hypothèses de la fiche 6, § 3.N, sur le socle.

    i_L = i_D = 3 % (ϖ_L = ϖ_D = 0 et r̄ tel que i_CB = (1 + r̄)(1 + π̄) − 1 = 3 %, d'où T^cou nul à l'état
    stationnaire), ϑ = 0, aucun impôt, τ_H = τ_F = 0 et φ_b = 0 (le rappel de dette, #338, est postérieur à la fiche) ;
    le reste comme `parametres_socle`.
    """
    return replace(parametres_socle(pi), varpi_L=0.0, varpi_D=0.0, vartheta=0.0, tau_H=0.0, tau_F=0.0, phi_b=0.0,
                   rbar=1.03 / (1 + pi) - 1)


def rayon_socle(pi: float = 0.02, facteurs: tuple[tuple[str, float], ...] = ()) -> dict[str, Spectre]:
    """Spectre brut du socle dans les deux régimes de l'emploi."""
    par = parametres_socle(pi, facteurs=dict(facteurs))
    return {regime: spectre(carte_socle(par, regime)) for regime in ("hausse", "baisse")}


# Identités de bilan portées par les états du socle (sec:cadre-identites), coefficients sur les stocks
# d'ouverture : bilan de la banque centrale (actif B_CB + L^CB, passif Res + M^G + E^CB) et bilan des banques
# (actif L + B_Bk + Res, passif D_H + D_F + L^CB + E^Bk). E^CB et E^Bk sont des états de la carte, clos par
# les flux : la jacobienne contient donc des directions qui violent ces identités.
IDENTITES_SOCLE = (
    ("bilan de la banque centrale", (("B_CB", 1.0), ("L_CB", 1.0), ("Res", -1.0), ("M_G", -1.0), ("E_CB", -1.0))),
    ("bilan des banques", (("L", 1.0), ("B_Bk", 1.0), ("Res", 1.0), ("D_H", -1.0), ("D_F", -1.0), ("L_CB", -1.0),
                           ("E_Bk", -1.0))),
)
TOL_RACINE_MULTIPLE = 1e-7  # |λ − 1/Γ̄| d'une valeur propre comptée en 1/Γ̄ (dispersion mesurée ≤ 3e−9 à h = 1e−6)
TOL_NOYAU = 1e-8  # valeur singulière de S⁻¹JS − I/Γ̄ comptée dans le noyau (multiplicité géométrique)
TOL_GAUCHE = 1e-8  # |gJ − g/Γ̄|/|g| : variété des identités invariante (mesuré ≤ 2e−10, six cas du socle)
TOL_COUDE = 1e-3  # écart des jacobiennes avant et arrière (mises à l'échelle) : aucun coude franchi
# Stocks tenus en niveau : ligne de S⁻¹JS égale à e_i/Γ̄ à TOL_NOYAU près (stock que rien ne fait varier,
# ramené à la tendance). Au socle, E^CB (Π^CB entièrement versé, BC9) et B_CB (θ_CB = 0, E10).
TENUS_ATTENDUS = ("B_CB", "E_CB")


@dataclass(frozen=True)
class LecturesSocle:
    """Lectures du rayon du socle : brute, sur la variété des identités, et lecture (c) retenue.

    Lecture (c) (décision du mainteneur du 15/10/2026) : rayon sur la variété des identités, hors de la racine
    nominale et des racines en 1/Γ̄ des stocks tenus en niveau, déclarées avec leur multiplicité et leur cause.
    """

    inv_gamma: float  # 1/Γ̄, racine d'un stock nominal tenu en niveau, ramené à la tendance
    rayon_brut: float  # spectre de la carte entière, hors racine nominale
    multiplicite_brute: int  # valeurs propres telles que |λ − 1/Γ̄| ≤ TOL_RACINE_MULTIPLE
    noyau_brut: int  # valeurs singulières de S⁻¹JS − I/Γ̄ inférieures à TOL_NOYAU
    rayon_variete: float  # spectre restreint au noyau des gradients des identités, hors racine nominale
    multiplicite_variete: int
    suivante: complex  # lecture (c) : plus grande racine de la variété hors de 1/Γ̄ et de la racine nominale
    tenus_en_niveau: tuple[str, ...]  # cause des racines en 1/Γ̄ de la variété : stocks tenus en niveau
    residu_gauche: float  # max |g J − g/Γ̄|/|g| : gradient vecteur propre à gauche, la variété est invariante
    residu_identites: float  # max |g·x0|/(|g| PIB) à l'état initial
    ecart_nominal: float  # |λ − 1| de la racine nominale exclue du spectre de la variété

    @property
    def rayon_c(self) -> float:
        return abs(self.suivante)


def gradients_identites(carte: Carte) -> np.ndarray:
    """Gradients des identités de bilan (une ligne par identité), sur les variables de la carte du socle."""
    G = np.zeros((len(IDENTITES_SOCLE), len(carte.x0)))
    for ligne, (_, coefs) in enumerate(IDENTITES_SOCLE):
        for nom, a in coefs:
            G[ligne, carte.noms.index(nom)] = a
    return G


def jacobienne_unilaterale(carte: Carte, signe: int) -> np.ndarray:
    """Jacobienne avant (signe = +1) ou arrière (−1), même pas que `jacobienne`, mise à l'échelle S⁻¹ J S."""
    k = len(carte.x0)
    J = np.empty((k, k))
    f0 = carte.detendue(carte.x0)
    for j in range(k):
        h = signe * PAS_RELATIF * carte.echelle[j]
        e = np.zeros(k)
        e[j] = h
        J[:, j] = (carte.detendue(carte.x0 + e) - f0) / h
    return J * carte.echelle[None, :] / carte.echelle[:, None]


def ecart_avant_arriere(carte: Carte) -> float:
    """max |J⁺ − J⁻| : d'ordre h hors coude (mesuré ≤ 1e−4 au socle), d'ordre 1 si un coude est franchi."""
    return float(np.max(np.abs(jacobienne_unilaterale(carte, 1) - jacobienne_unilaterale(carte, -1))))


def jacobiennes_carte(carte: Carte, par) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """S⁻¹JS, sa restriction Qᵀ(S⁻¹JS)Q au noyau des gradients mis à l'échelle, ces gradients et 1/Γ̄.

    La restriction est exacte si le noyau est invariant, c'est-à-dire si chaque gradient est vecteur propre
    à gauche (contrôlé par `LecturesSocle.residu_gauche`).
    """
    J = jacobienne(carte)
    Gs = gradients_identites(carte) * carte.echelle[None, :]  # coordonnées mises à l'échelle
    _, _, Vt = np.linalg.svd(Gs)
    Q = Vt[len(IDENTITES_SOCLE):].T  # base orthonormée du noyau des gradients
    return J, Q.T @ J @ Q, Gs, 1 / _cadre(par)["Gam"]


def jacobiennes_socle(pi: float, regime: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """`jacobiennes_carte` du socle à π̄ = π* = `pi`."""
    par = parametres_socle(pi)
    return jacobiennes_carte(carte_socle(par, regime), par)


def _sans_nominale(valeurs):
    valeurs = sorted(valeurs, key=lambda z: (-abs(z), z.real, z.imag))
    i = min(range(len(valeurs)), key=lambda q: abs(valeurs[q] - 1))
    return valeurs[:i] + valeurs[i + 1:]


@lru_cache(maxsize=None)
def lectures(par, regime: str = "hausse", taux: str = "regle", financement: str = "F",
             B6: str = "regle") -> LecturesSocle:
    """Spectre brut, spectre restreint à la variété des identités et lecture (c) d'une carte du socle."""
    carte = carte_socle(par, regime, taux, financement, B6)
    J, J_var, Gs, inv = jacobiennes_carte(carte, par)
    k = len(carte.x0)
    G = gradients_identites(carte)
    PIB = etat_socle(parametres_etat(par, financement))[0]["PIB"]
    residu_identites = float(np.max(np.abs(G @ carte.x0) / np.linalg.norm(G, axis=1)) / PIB)
    residu_gauche = float(np.max(np.linalg.norm(Gs @ J - Gs * inv, axis=1) / np.linalg.norm(Gs, axis=1)))
    valeurs_variete = np.linalg.eigvals(J_var)
    ecart_nominal = float(np.min(np.abs(valeurs_variete - 1)))
    brutes, variete = _sans_nominale(np.linalg.eigvals(J)), _sans_nominale(valeurs_variete)
    multiple = lambda vs: sum(abs(z - inv) <= TOL_RACINE_MULTIPLE for z in vs)  # noqa: E731
    noyau = int(np.sum(np.linalg.svd(J - inv * np.eye(k), compute_uv=False) <= TOL_NOYAU))
    suivante = next(z for z in variete if abs(z - inv) > TOL_RACINE_MULTIPLE)
    tenus = tuple(sorted(nom for i, nom in enumerate(carte.noms)
                         if np.max(np.abs(J[i] - inv * np.eye(k)[i])) <= TOL_NOYAU))
    return LecturesSocle(inv, abs(brutes[0]), multiple(brutes), noyau, abs(variete[0]), multiple(variete),
                         complex(suivante), tenus, residu_gauche, residu_identites, ecart_nominal)


def lectures_socle(pi: float, regime: str) -> LecturesSocle:
    """`lectures` du socle à π̄ = π* = `pi`, règle budgétaire de référence."""
    return lectures(parametres_socle(pi), regime)


def rayon_c(par) -> float:
    """Lecture (c) du rayon, pire des deux régimes de l'emploi."""
    return max(lectures(par, regime).rayon_c for regime in ("hausse", "baisse"))


def nature_racine(z: complex) -> tuple[str, float | None]:
    """Nature d'une racine et période en tours : complexe (2π/|arg λ|), réelle négative (2), réelle positive."""
    if abs(z.imag) > 1e-12:
        return "complexe", 2 * math.pi / abs(math.atan2(z.imag, z.real))
    return ("réelle négative", 2.0) if z.real < 0 else ("réelle positive", None)


# Grille G de la fiche du bloc banque centrale (docs/blocs/banque_centrale.md, « Grille G ») : calibration
# indicative ; chaque vitesse ×0,5 et ×2 ; chaque gain ×0,5 et ×2 ; toutes les vitesses ×0,5, puis ×2 (les
# gains n'y entrent pas) ; deux régimes de l'emploi. k_I de la fiche est `a_I` (BC2).
VITESSES_GRILLE = ("lambda_v", "lambda_IN", "lambda_w", "lambda_N", "lambda_mu", "lambda_H", "lambda_ti",
                   "lambda_e")
GAINS_GRILLE = ("a_I", "a_pi", "psi_xi", "beta", "eta_r")
# Écart déclaré à la grille de la fiche : a_U n'est pas un paramètre du socle (absent de
# `etat_stationnaire.Parametres` ; BC1 sans terme d'activité sous M32), ses deux branches manquent (29 branches).
ABSENTS_GRILLE = ("a_U",)
# Ajout prospectif à la grille (décision du mainteneur du 15/10/2026) : ζ ×0,5 et ×2 (ζ ∈ {4 ; 8 ; 16} autour de
# ζ = 8, table de `BASE`), verdicts publiés sur la grille G (29 branches) et sur la grille G augmentée (31 branches).
AJOUTS_GRILLE = ("zeta",)
# Marge conjointe (mesure publiée, relevée depuis sa citation) : gains de la boucle salaire -- taux réel multipliés ensemble.
GAINS_ENSEMBLE = ("beta", "a_pi", "eta_r")
# Intervalle encadrant du facteur commun (contrôlé par `frontiere`), élargi à [1 ; 3] par décision du mainteneur du
# 17/11/2026 (#45, M34) : à λ_w = 0,18, la lecture (c) passe 1 à 2,7826, au-delà de 2 ; à λ_w = 1, la frontière sur
# [1 ; 3] égale celle sur [1 ; 2] à 4,5e−13 près (1,70128). Le même intervalle sert à la frontière d'un seul régime
# de l'emploi (`frontiere_marge`), élargi à [1 ; 3] par la même décision (#130, M34) : à ϑ = 0,15, la lecture (c) du
# régime de hausse passe 1 au-delà de 2 (une seule constante depuis #172). Borne haute ramenée à 2,9 par décision du
# mainteneur du 01/12/2026 (#231, rang 6 de la ligne 15) : à 3, a_π = 0,5 × 3 = 1,5 sort du domaine 0 < a_π < 1,5
# (`sec:banque_centrale-conditions`), que `parametres_socle` et les tables du moteur refusent ; la frontière (2,7831)
# est inchangée, la bissection ne lisant à la borne haute que le côté de 1. À λ_e = 0,30 (#163, rang 4), la frontière
# du pire des deux régimes vaut 2,7965 (hausse) ; le régime de baisse ne passe plus 1 sur [1 ; 2,9] : sa frontière
# est publiée sans passage (`MARGE_SANS_PASSAGE`, décision du mainteneur du 01/12/2026), l'intervalle n'est pas élargi.
# À λ_e = 2,5 (M38, #258), comme à 2,7 (#163 sous Ball, 1994, PR #240), aucun des deux régimes ne passe 1 sur
# [1 ; 2,9] (rayon du pire à 2,9 : 0,998188) : la marge du pire est publiée « ≥ 2,9 (domaine de a_π) »
# (`MARGE_SANS_PASSAGE`, amendement C5).
BORNES_MARGE = (1.0, 2.9)


def branches_grille() -> tuple[tuple[str, tuple[tuple[str, float], ...]], ...]:
    """Branches de la grille G (banque_centrale.md, « Grille G »), sans a_U (absent du socle)."""
    branches: list[tuple[str, tuple[tuple[str, float], ...]]] = [("calibration", ())]
    for nom in VITESSES_GRILLE + GAINS_GRILLE:
        for f in (0.5, 2.0):
            branches.append((f"{nom} ×{f:g}", ((nom, f),)))
    for f in (0.5, 2.0):
        branches.append((f"vitesses ×{f:g}", tuple((nom, f) for nom in VITESSES_GRILLE)))
    return tuple(branches)


def branches_ajoutees() -> tuple[tuple[str, tuple[tuple[str, float], ...]], ...]:
    """Branches ajoutées à la grille G : ζ ×0,5 et ×2."""
    return tuple((f"{nom} ×{f:g}", ((nom, f),)) for nom in AJOUTS_GRILLE for f in (0.5, 2.0))


def branches_complementaires() -> tuple[tuple[str, tuple[tuple[str, float], ...]], ...]:
    """Mesures hors grille : β, a_π, η_r ensemble ×0,5 et ×2."""
    return tuple((f"{', '.join(GAINS_ENSEMBLE)} ×{f:g}", tuple((nom, f) for nom in GAINS_ENSEMBLE))
                 for f in (0.5, 2.0))


def _pire(branches) -> tuple[tuple[str, float], ...]:
    return tuple((nom, rayon_c(parametres_socle(0.02, facteurs=dict(fac)))) for nom, fac in branches)


@lru_cache(maxsize=None)
def grille_socle() -> tuple[tuple[str, float], ...]:
    """Grille G puis branches ajoutées, à π̄ = 2 % : lecture (c), pire des deux régimes, par branche."""
    return _pire(branches_grille() + branches_ajoutees())


def verdicts_grille(grille: tuple[tuple[str, float], ...] | None = None) -> dict[str, dict[str, object]]:
    """Verdicts sur la grille G (29 branches) et sur la grille G augmentée de ζ (31 branches).

    `grille` : (branche, rayon) dans l'ordre de `grille_socle`, par défaut `grille_socle()`.
    """
    grille = grille_socle() if grille is None else grille
    sortie = {}
    for nom, nb in (("G", len(branches_grille())), ("G + zeta", len(grille))):
        partie = grille[:nb]
        pire = max(partie, key=lambda x: x[1])
        sortie[nom] = {"branches": nb, "stables": sum(r < 1 for _, r in partie), "pire": pire[1],
                       "branche_pire": pire[0]}
    return sortie


@lru_cache(maxsize=None)
def complements_socle() -> tuple[tuple[str, float], ...]:
    """Mesures complémentaires à π̄ = 2 %, hors grille : lecture (c), pire des deux régimes, par branche."""
    return _pire(branches_complementaires())


def _ensemble(f: float):
    return parametres_socle(0.02, facteurs={nom: f for nom in GAINS_ENSEMBLE})


@lru_cache(maxsize=None)
def marge_conjointe() -> dict[str, object]:
    """Facteur commun de β, a_π et η_r où la lecture (c) passe 1 (pire des deux régimes, π̄ = 2 %), bissection
    (`frontiere_ou_aucune`) ; sans objet (None) si le pire des deux régimes est sous 1 sur tout `BORNES_MARGE` :
    la marge se publie alors `MARGE_SANS_PASSAGE` (amendement prospectif C5 du 02/12/2026, PR #240), sans
    échec. Un passage de 1 rend la même bissection que `frontiere`, au bit.

    Rend aussi, au facteur 2, la racine (c) de chaque régime : rayon, nature et période.
    """
    f = frontiere_ou_aucune(lambda x: rayon_c(_ensemble(x)), *BORNES_MARGE)
    regimes = {}
    for regime in ("hausse", "baisse"):
        z = lectures(_ensemble(2.0), regime).suivante
        nature, periode = nature_racine(z)
        regimes[regime] = {"rayon": abs(z), "nature": nature, "periode": periode}
    return {"facteur": f, "x2": regimes}


# Publication d'une marge sans passage de 1 dans `BORNES_MARGE`, un seul libellé pour chaque régime et pour le pire
# des deux : frontière d'un régime (décision du mainteneur du 01/12/2026, #163, rang 4 : à λ_e = 0,30, le régime de
# baisse reste sous 1 sur [1 ; 2,9]) et pire des deux régimes (amendement prospectif C5, décisions du mainteneur du
# 02/12/2026, PR #240 : réouverture de #163 sous Ball, 1994), publiées sans échec ; l'intervalle n'est pas élargi.
# Libellé approuvé « ≥ 2,9 (domaine de a_π) », retenu pour tous les cas le 02/12/2026 (constat m-b d'`audit` ;
# auparavant, « ≥ 2,9 » pour la frontière d'un régime).
MARGE_SANS_PASSAGE = "≥ 2,9 (domaine de a_π)"


@lru_cache(maxsize=None)
def frontiere_marge(regime: str) -> float | None:
    """Facteur commun de β, a_π et η_r où la lecture (c) d'un seul régime de l'emploi passe 1 (π̄ = 2 %),
    bissection sur `BORNES_MARGE` (`frontiere_ou_aucune`) ; sans objet (None) si le rayon de ce régime est sous 1
    aux deux bornes et aux points intérieurs : la frontière est publiée `MARGE_SANS_PASSAGE`, au-delà du domaine
    de a_π (décision du mainteneur du 01/12/2026). Un passage de 1 rend la même bissection que `frontiere`, au
    bit."""
    return frontiere_ou_aucune(lambda x: lectures(_ensemble(x), regime).rayon_c, *BORNES_MARGE)


def publication_marge(regime: str) -> str:
    """Frontière de la marge d'un régime telle que publiée : facteur à quatre décimales, virgule décimale, ou
    `MARGE_SANS_PASSAGE`."""
    f = frontiere_marge(regime)
    return MARGE_SANS_PASSAGE if f is None else f"{f:.4f}".replace(".", ",")


def _ensemble_sans_aI(f_aI: float = 1e-3):
    """β, a_π et η_r ×2 et a_I ×`f_aI` (0,001 par défaut), π̄ = 2 % : branche où la boucle proportionnelle
    subsiste quand a_I tend vers 0."""
    return parametres_socle(0.02, facteurs={nom: 2.0 for nom in GAINS_ENSEMBLE} | {"a_I": f_aI})


def ecart_racine_reelle(f_aI: float) -> float | None:
    """1 − racine (c) du régime de hausse, β, a_π et η_r ×2 et a_I ×`f_aI`, π̄ = 2 % ; sans objet (None) si
    cette racine n'est pas réelle positive (mode nominal lent, proportionnel à a_I quand a_I tend vers 0)."""
    z = lectures(_ensemble_sans_aI(f_aI), "hausse").suivante
    return 1 - z.real if nature_racine(z)[0] == "réelle positive" else None


def module_paire(valeurs) -> float | None:
    """Module de la plus grande paire complexe (|Im λ| > 1e−12) ; sans objet (None) si le spectre est réel."""
    return max((abs(z) for z in valeurs if abs(z.imag) > 1e-12), default=None)


# --- Couverture des intérêts φ (bloc 9, E4) -----------------------------------------------------

PHI_TABLE = (0.0, 0.1, 0.25, 0.5)  # φ de la table de la fiche 9 (finances_publiques.md, § 7), φ = 1 : socle


def rayon_phi(pi: float, phi: float) -> float:
    """Lecture (c), pire des deux régimes, à couverture φ (E4) ; l'état résolu ne dépend pas de φ (T^cou nul)."""
    return rayon_c(replace(parametres_socle(pi), phi=phi))


@lru_cache(maxsize=None)
def phi_star(pi: float) -> float | None:
    """Couverture minimale qui stabilise : φ où la lecture (c) passe 1, bissection sur [0 ; 1] ; sans objet (None) si
    elle reste sous 1 (`frontiere_ou_aucune`)."""
    return frontiere_ou_aucune(lambda phi: rayon_phi(pi, phi), 0.0, 1.0)


# Intervalle encadrant de ζ_c, ζ où la lecture (c) passe 1 sous φ = 0 à π̄ = 0 (contrôlé par `frontiere_ou_aucune`) : fiche de
# calibration, § 7.7, ζ mesuré de 2 à 20, explosive à ζ = 2 et stable à ζ = 8 de la table (#116).
BORNES_ZETA = (2.0, 8.0)


def rayon_phi_zeta(pi: float, phi: float, zeta: float) -> float:
    """Lecture (c), pire des deux régimes, à couverture φ (E4) et ζ donnés ; jeu contrôlé par
    `es.controler_domaine` après le remplacement (φ ∈ {0 ; 1}, 0 ≤ ζ ≤ 20 ; #234, point 5)."""
    par = replace(parametres_socle(pi), phi=phi, zeta=zeta)
    es.controler_domaine(par)
    return rayon_c(par)


@lru_cache(maxsize=None)
def zeta_critique(pi: float) -> float | None:
    """ζ où la lecture (c) passe 1 sous φ = 0 (pire des deux régimes), bissection sur `BORNES_ZETA` ; sans objet (None)
    si elle reste sous 1 (`frontiere_ou_aucune`)."""
    return frontiere_ou_aucune(lambda z: rayon_phi_zeta(pi, 0.0, z), *BORNES_ZETA)


def racine_dominante(par) -> complex:
    """Racine dominante (c) du pire des deux régimes de l'emploi."""
    return max((lectures(par, regime) for regime in ("hausse", "baisse")), key=lambda x: x.rayon_c).suivante


BORNES_ZETA_C62 = (2.0, 20.0)


def rayon_zeta_c62(zeta: float) -> float:
    """Lecture (c), pire des deux régimes, φ = 0, π̄ = 2 %, ϑ = 0,10, ν_H = 1 an, λ_w = 1, à ζ donné ; jeu contrôlé par
    `es.controler_domaine` après le remplacement (#234, point 5)."""
    par = replace(parametres_socle(0.02), phi=0.0, vartheta=0.10, nu_H=1.0, lambda_w=1.0, zeta=zeta)
    es.controler_domaine(par)
    return rayon_c(par)


@lru_cache(maxsize=None)
def zeta_bascule_c62() -> float | None:
    """ζ où la lecture (c) passe 1 sous φ = 0 à π̄ = 2 %, ϑ = 0,10, ν_H = 1 an et λ_w = 1 (C62 ligne (b)), le reste à la
    table de `BASE` ; bissection sur `BORNES_ZETA_C62` ; sans objet (None) si elle reste sous 1 (`frontiere_ou_aucune`)."""
    return frontiere_ou_aucune(rayon_zeta_c62, *BORNES_ZETA_C62)


def argument_dominant(par) -> float:
    """|arg λ| en degrés de la racine dominante (c) du pire des deux régimes de l'emploi."""
    z = racine_dominante(par)
    return abs(math.degrees(math.atan2(z.imag, z.real)))


def doublement(rayon: float) -> float | None:
    """Temps de doublement d'un écart, ln 2/ln |λ| tours ; sans objet si |λ| ≤ 1."""
    return math.log(2) / math.log(rayon) if rayon > 1 else None


# --- Variantes écartées de F : seconde écriture (#65, #66) ------------------------------------------

CONFIGURATIONS_F = {"fiche": parametres_fiche, "socle": parametres_socle}
B6_CONFIGURATION = {"fiche": ("verse", "plancher"), "socle": ("regle",)}  # coude de B6 atteint dans « fiche »
LAMBDA_TI_F = (1.0, 2.0)  # facteur de λ_ti : base et ×2 (λ_ti = 0,04, vitesse des rayons de la fiche)


@lru_cache(maxsize=None)
def variantes_F() -> tuple[dict[str, object], ...]:
    """Lecture (c) de chaque variante de F, π̄ = 2 % : configuration, taux, B6, λ_ti, régime de T4.

    Le contrôle des coudes (`ecart_avant_arriere`) est publié pour chaque carte ; dans la configuration
    « fiche », il est aussi publié sur B6 tel qu'écrit (« regle »), pour montrer le coude que les deux branches
    linéarisées séparément évitent.
    """
    sortie = []
    for config, parametres in CONFIGURATIONS_F.items():
        for f_ti in LAMBDA_TI_F:
            par = parametres(0.02)
            par = replace(par, lambda_ti=par.lambda_ti * f_ti)
            for taux in TAUX_SOCLE:
                for B6 in B6_CONFIGURATION[config]:
                    for financement in FINANCEMENTS:
                        for regime in ("hausse", "baisse"):
                            x = lectures(par, regime, taux, financement, B6)
                            carte = carte_socle(par, regime, taux, financement, B6)
                            nature, periode = nature_racine(x.suivante)
                            ligne = {"configuration": config, "lambda_ti": par.lambda_ti, "taux": taux, "B6": B6,
                                     "financement": financement, "regime": regime, "rayon": x.rayon_c,
                                     "racine": [x.suivante.real, x.suivante.imag], "nature": nature,
                                     "periode": periode, "rayon_brut": x.rayon_brut,
                                     "coude": ecart_avant_arriere(carte),
                                     "residu": residu_point_fixe(carte), "residu_gauche": x.residu_gauche}
                            # B6 écrit : même carte pour les deux branches, publiée une fois.
                            if B6 == B6_CONFIGURATION["fiche"][0] and config == "fiche":
                                ligne["coude_B6_ecrit"] = ecart_avant_arriere(
                                    carte_socle(par, regime, taux, financement, "regle"))
                            sortie.append(ligne)
    return tuple(sortie)


# Instabilité 18 (`tab:instabilites` ; `sec:ecartees`) : mesures des chiffres republiés (#280 ; P617 amendée par P636).
# Seuils en λ_w et λ_H (par an) où la lecture (c) du levier sur p K^vol passe 1 au socle, dans la seule écriture
# L^cible = lv*·p̂·K^vol d'ouverture, celle de la fiche. Aucun seuil en ν_H : l'état stationnaire y a une dette
# publique brute négative, hors domaine (P636) ; B = 0 depuis P748, que `etat_endette` refuse. Chaque borne de la plage
# est mesurée dans la configuration qui l'atteint, (paramètre, taux, facteur de λ_ti, régime) ; un test la compare à
# toutes les autres, et vérifie que le passage de 1 est unique sur l'intervalle (deux contrôles trop longs pour chaque
# exécution).
LEVIER_18 = "levier_pK.p_hat.ouverture"
INTERVALLES_18 = {"lambda_w": (0.18, 1.0), "lambda_H": (0.1, 0.4)}
SEUILS_18 = {
    "seuil.lambda_w.min": ("lambda_w", "regle", 2.0, "hausse"),
    "seuil.lambda_w.max": ("lambda_w", "exogene", 1.0, "hausse"),
    "seuil.lambda_H.min": ("lambda_H", "exogene", 1.0, "hausse"),
    "seuil.lambda_H.max": ("lambda_H", "exogene", 2.0, "baisse"),
}
ITERATIONS_SEUIL_18 = 12  # demi-intervalle final : 1,0e−4 sur λ_w, 3,7e−5 sur λ_H ; seuils publiés à deux décimales


def parametres_18(nom: str, valeur: float, f_ti: float):
    """Socle à π̄ = 2 %, λ_ti × `f_ti`, paramètre `nom` à `valeur` ; hors domaine refusé (`es.controler_domaine`)."""
    par = parametres_socle(0.02)
    par = replace(par, **{"lambda_ti": par.lambda_ti * f_ti, nom: valeur})
    es.controler_domaine(par)
    return par


def rayon_18(nom: str, taux: str, f_ti: float, regime: str) -> Callable[[float], float]:
    """Lecture (c) du levier (`LEVIER_18`) au socle, en fonction de la valeur de `nom`."""
    return lambda x: lectures(parametres_18(nom, x, f_ti), regime, taux, LEVIER_18).rayon_c


def seuil_18(nom: str, taux: str, f_ti: float, regime: str, iterations: int = ITERATIONS_SEUIL_18) -> float | None:
    """Valeur de `nom` où `rayon_18` passe 1 sur `INTERVALLES_18`, par `frontiere`.

    Sans objet (None) si le rayon, fini, reste d'un seul côté de 1, stable ou instable, aux deux bornes et aux points
    intérieurs de `_points_interieurs` : une recalibration a fait disparaître le seuil. À la différence de
    `frontiere_ou_aucune`, instable partout n'est pas une erreur : le verdict (stable ou explosif) est lu dans les
    plages de rayons, et la cause le dit. Deux bornes du même côté avec un passage à l'intérieur restent refusées par
    `frontiere`. Les bornes, évaluées d'abord, suffisent quand elles encadrent 1 : aucun point intérieur n'est calculé."""
    rayon, (bas, haut) = rayon_18(nom, taux, f_ti, regime), INTERVALLES_18[nom]
    points = [bas, haut] + _points_interieurs(bas, haut)
    if all(rayon(x) < 1 for x in points) or all(1 < rayon(x) < math.inf for x in points):
        return None
    return frontiere(rayon, bas, haut, iterations)


@lru_cache(maxsize=None)
def seuils_18() -> dict[str, float | None]:
    """Seuils de `SEUILS_18`, par identifiant ; None si le seuil a disparu (`seuil_18`).

    Chaque borne d'une plage est jugée seule, dans sa configuration : si une seule disparaît, elle est « sans objet » et
    l'autre garde sa mesure et son verdict. Aucune autre configuration ne la remplace : la plage publiée est alors à
    réexaminer, ce que signale le chiffre sans objet."""
    return {ident: seuil_18(*configuration) for ident, configuration in SEUILS_18.items()}


def cas_seuils_18() -> tuple[tuple[str, object, str, str, str, str], ...]:
    """Cartes aux seuils de `seuils_18`, au format de `cas_controles` ; aucune carte pour un seuil disparu (None)."""
    seuils = seuils_18()
    return tuple((f"instabilité 18, {ident}", parametres_18(nom, seuils[ident], f_ti), regime, taux, LEVIER_18,
                  "regle") for ident, (nom, taux, f_ti, regime) in SEUILS_18.items() if seuils[ident] is not None)


def calculs_18() -> dict[str, Callable[[], float | None]]:
    """Calcul de chaque chiffre de l'instabilité 18, par identifiant (sans le préfixe `instabilite18.`), sur
    `variantes_F` et `seuils_18`.

    Plages : λ_ti de base et ×2, deux régimes, les quatre écritures du levier (`LEVIERS_PK`), les deux branches de B6
    dans « fiche ». « Mêmes conditions » : « fiche », taux exogène, régime de hausse, λ_ti × 2, branche « verse » de B6
    (dividende bancaire égal à l'argument de B6), celle que mesure la contre-épreuve de #66. `F.fiche` et `F.socle` :
    mêmes conditions à λ_ti de base ; sur la branche « plancher », F de la fiche vaut 0,999197 et non 0,997904.
    """
    leviers, depots = tuple(LEVIERS_PK), ("depots_ventes", LEVIER_PK_DEPOTS_VENTES)

    def choisir(**filtre) -> list[dict[str, object]]:
        return [x for x in variantes_F() if all(x[cle] in admis for cle, admis in filtre.items())]

    def plage(ident: str, cle: str = "rayon", **filtre) -> dict[str, Callable[[], float | None]]:
        return {f"{ident}.{quel}": lambda quel=quel: _extremes(lambda x: x[cle], choisir(**filtre), quel)()
                for quel in ("min", "max")}

    def valeur(f_ti: float, financement: str, configuration: str = "fiche") -> float:
        (x,) = choisir(configuration=(configuration,), taux=("exogene",), regime=("hausse",),
                       lambda_ti=(parametres_socle(0.02).lambda_ti * f_ti,), financement=(financement,),
                       B6=(B6_CONFIGURATION[configuration][0],))
        return x["rayon"]

    fiche = {"configuration": ("fiche",), "financement": leviers}
    calculs = plage("levier.fiche.exogene", taux=("exogene",), **fiche)
    calculs |= plage("levier.fiche.exogene.periode", "periode", taux=("exogene",), **fiche)
    calculs |= plage("levier.fiche.ancre", taux=("exogene_ancre",), **fiche)
    calculs |= plage("levier.fiche.regle", taux=("regle",), **fiche)
    calculs |= plage("levier.socle", configuration=("socle",), financement=leviers)
    calculs |= plage("depots", financement=depots)
    calculs |= {ident: lambda ident=ident: seuils_18()[ident] for ident in SEUILS_18}
    calculs |= {f"memes_conditions.levier.{quel}": lambda quel=quel: _extremes(lambda f: valeur(2.0, f), leviers, quel)()
                for quel in ("min", "max")}
    calculs["memes_conditions.depots"] = lambda: valeur(2.0, "depots_ventes")
    calculs["memes_conditions.combinaison"] = lambda: valeur(2.0, LEVIER_PK_DEPOTS_VENTES)
    calculs["F.fiche"] = lambda: valeur(1.0, "F")
    calculs["F.socle"] = lambda: valeur(1.0, "F", "socle")
    calculs["depots.fiche.max"] = plage("", configuration=("fiche",), financement=depots)[".max"]
    calculs["depots.socle.min"] = plage("", configuration=("socle",), financement=depots)[".min"]
    return calculs


def cas_controles() -> tuple[tuple[str, object, str, str, str, str], ...]:
    """Cartes du socle dont la lecture (c) est publiée, pour les contrôles du code de sortie (`controles_tenus`).

    (étiquette, paramètres, régime, taux, financement, B6) : six cas du socle (π̄ = 0, 2 et 10 %), grille G
    augmentée (π̄ = 2 %), mesures complémentaires, table φ et φ* (π̄ = 2 et 10 %), φ = 0 à ζ = 2 et 20 (π̄ = 2 et
    10 %), à ζ_c, ζ = 2 et ζ de la table (π̄ = 0 ; C62 et annotations des fiches, #116), marge conjointe (frontière
    des deux régimes, frontière du régime de hausse, ×2, ×2 avec a_I ×0,001 et ×0,01), grille G augmentée à
    π̄ = 0 et 10 %, variantes de F, seuils de l'instabilité 18 (`cas_seuils_18`). Ordre fixe ; un cas présent dans deux
    familles est contrôlé deux fois.
    """
    cas = []
    regimes = ("hausse", "baisse")
    for pi in (0.0, 0.02, 0.10):
        cas += [(f"socle π̄ = {pi:g}", parametres_socle(pi), r, "regle", "F", "regle") for r in regimes]
    for nom, fac in branches_grille() + branches_ajoutees() + branches_complementaires():
        cas += [(f"grille {nom}", parametres_socle(0.02, facteurs=dict(fac)), r, "regle", "F", "regle")
                for r in regimes]
    for pi in (0.02, 0.10):
        for phi in PHI_TABLE + (phi_star(pi),):
            if phi is None:  # frontière sans objet : aucune carte à contrôler
                continue
            cas += [(f"φ = {phi:g}, π̄ = {pi:g}", replace(parametres_socle(pi), phi=phi), r, "regle", "F", "regle")
                    for r in regimes]
    for pi, zeta in ((0.02, 2.0), (0.02, 20.0), (0.10, 2.0), (0.10, 20.0), (0.0, zeta_critique(0.0)), (0.0, 2.0),
                     (0.0, BASE.zeta)):
        if zeta is None:  # frontière sans objet
            continue
        cas += [(f"φ = 0, ζ = {zeta:g}, π̄ = {pi:g}", replace(parametres_socle(pi), phi=0.0, zeta=zeta), r, "regle", "F",
                 "regle") for r in regimes]
    # Frontière sans objet (None : aucun passage de 1 dans `BORNES_MARGE`) : aucune carte à contrôler.
    for f in (marge_conjointe()["facteur"], frontiere_marge("hausse"), 2.0):
        if f is None:
            continue
        cas += [(f"marge ×{f:g}", _ensemble(f), r, "regle", "F", "regle") for r in regimes]
    for f_aI, nom in ((1e-3, "0,001"), (1e-2, "0,01")):
        cas += [(f"marge ×2, a_I ×{nom}", _ensemble_sans_aI(f_aI), r, "regle", "F", "regle") for r in regimes]
    for pi in (0.0, 0.10):
        for nom, fac in branches_grille() + branches_ajoutees():
            cas += [(f"grille {nom}, π̄ = {pi:g}", parametres_socle(pi, facteurs=dict(fac)), r, "regle", "F", "regle")
                    for r in regimes]
    for config, parametres in CONFIGURATIONS_F.items():
        for f_ti in LAMBDA_TI_F:
            par = parametres(0.02)
            par = replace(par, lambda_ti=par.lambda_ti * f_ti)
            for taux in TAUX_SOCLE:
                for B6 in B6_CONFIGURATION[config]:
                    for financement in FINANCEMENTS:
                        cas += [(f"variante {config} λ_ti = {par.lambda_ti:g} {taux} B6 {B6} {financement}", par, r,
                                 taux, financement, B6) for r in regimes]
    return tuple(cas) + cas_seuils_18()


def tenus_et_nominales() -> tuple[int, list[str], float]:
    """Sur `cas_controles` : nombre de cas, cas dont les racines en 1/Γ̄ de la variété ne sont pas celles de
    `TENUS_ATTENDUS` (multiplicité comprise), plus grand |λ − 1| de la racine nominale."""
    cas = cas_controles()
    hors, nominale = [], 0.0
    for etiquette, par, regime, taux, financement, B6 in cas:
        x = lectures(par, regime, taux, financement, B6)
        nominale = max(nominale, x.ecart_nominal)
        if x.tenus_en_niveau != TENUS_ATTENDUS or x.multiplicite_variete != len(TENUS_ATTENDUS):
            hors.append(f"{etiquette} {regime} : {x.multiplicite_variete} en 1/Γ̄, tenus {list(x.tenus_en_niveau)}")
    return len(cas), hors, nominale


def residu_cas_controles() -> float:
    """Plus grand résidu du point fixe (`residu_point_fixe`) sur les cartes de `cas_controles`."""
    return max(residu_point_fixe(carte_socle(par, regime, taux, financement, B6))
               for _, par, regime, taux, financement, B6 in cas_controles())


MAQUETTES_PARTIELLES = ("offre", "investissement", "menages")
# Intervalles encadrants des frontières des maquettes partielles.
BORNES_PSI, BORNES_PSI_VITESSES_2 = (10.0, 20.0), (2.0, 8.0)  # ψ_ξ, vitesses de la table et λ_v, λ_IN × 2
BORNES_LAMBDA_TI = (0.005, 0.5)


def rayon_psi(**vitesses: float) -> Callable[[float], float]:
    """Rayon de la maquette `offre` sous P1 à P3, m = 0,8, en fonction de ψ_ξ."""
    return lambda p: spectre(carte_offre(0.8, "regle", **vitesses, psi_xi=p)).rayon


def rayon_lambda_ti(m: float, ans: float) -> Callable[[float], float]:
    """Rayon de la maquette `investissement`, propension m et `ans` années de capital, en fonction de λ_ti."""
    return lambda l: spectre(carte_investissement(m, ans, l)).rayon


def cas_partiels() -> tuple[tuple[str, tuple, dict[str, object]], ...]:
    """Cartes des maquettes partielles dont un chiffre du relevé est publié, pour le contrôle du point fixe (#116).

    (maquette, arguments positionnels, arguments nommés) de `carte_offre`, `carte_investissement` ou `carte_menages`,
    écrits comme dans `releve` : chaque variante publiée (vitesses, ψ_ξ, λ_μ, λ_w, λ_ti, lectures, θ_H, résultat,
    n_a), la carte à chaque frontière publiée (ψ_ξ, λ_ti ; h et ν_H des motifs de M27) et chaque point de l'échantillon
    des frontières sans objet (ν_H, h ; `frontiere_ou_aucune`) et de celles des motifs de M27 (`frontiere_m27`). Ordre
    fixe ; un cas présent dans deux familles est contrôlé deux fois.
    """
    cas: list[tuple[str, tuple, dict[str, object]]] = []
    # Offre : prix figé, règle P1 à P3, salaires T2 et T3, marge constante (sec:travail-conditions, sec:prix-conditions).
    vitesses = (_vitesses_offre(0.5), _vitesses_offre(2.0))
    prix = vitesses + ({"psi_xi": BASE.psi_xi * 2}, {"lambda_mu": BASE.lambda_mu * 0.5},
                       {"lambda_mu": BASE.lambda_mu * 2})
    salaires = ({**_vitesses_offre(0.5), "lambda_mu": BASE.lambda_mu * 0.5, "lambda_w": BASE.lambda_w * 0.5},
                {**_vitesses_offre(2.0), "lambda_mu": BASE.lambda_mu * 2, "lambda_w": BASE.lambda_w * 2},
                {"lambda_w": BASE.lambda_w * 2}, {"psi_xi": BASE.psi_xi * 2})
    for m in M4:
        cas += [("offre", (m,), {})] + [("offre", (m,), kw) for kw in vitesses]
        cas += [("offre", (m, "regle"), {})] + [("offre", (m, "regle"), kw) for kw in prix]
        cas += [("offre", (m, "regle", True), {})] + [("offre", (m, "regle", True), kw) for kw in salaires]
    cas += [("offre", (0.6, "marge", True), {}), ("offre", (0.8, "regle"), {"psi_xi": 10.0})]
    for kw, bornes in (({}, BORNES_PSI), (_vitesses_offre(2.0), BORNES_PSI_VITESSES_2)):
        psi = frontiere_ou_aucune(rayon_psi(**kw), *bornes)
        if psi is not None:
            cas.append(("offre", (0.8, "regle"), {**kw, "psi_xi": psi}))
    # Investissement : λ_ti de la table, ÷2 et ×2, et frontières en λ_ti (sec:investissement-conditions).
    for lti in (BASE.lambda_ti, BASE.lambda_ti / 2, BASE.lambda_ti * 2):
        cas += [("investissement", (m, 2.0, lti), {}) for m in (0.6, 0.7, 0.8)]
    for ans, ms in ((2.0, (0.6, 0.7, 0.8)), (3.0, (0.6, 0.7))):
        for m in ms:
            lti = frontiere_ou_aucune(rayon_lambda_ti(m, ans), *BORNES_LAMBDA_TI)
            if lti is not None:
                cas.append(("investissement", (m, ans, lti), {}))
    # Ménages : lectures, deux θ_H, deux régimes ; résultat au coût moyen ; frontières sans objet en ν_H et h ; n_a = 4
    # (sec:menages-conditions, sec:menages-inflation, tab:instabilites, sec:changements-v3x).
    for th in (0.8, 1.0):
        for regime in ("hausse", "baisse"):
            cas += [("menages", (th, regime), {})]
            cas += [("menages", (th, regime, lecture), {}) for lecture in LECTURES if lecture != "cible"]
    cas += [("menages", (1.0, regime), {"resultat": "cout_moyen"}) for regime in ("hausse", "baisse")]
    for nom, (bas, haut) in (("nu_H", (0.3, 2.0)), ("h", (0.3, 1.0))):
        cas += [("menages", (0.8, "hausse", "a"), {nom: x}) for x in [bas] + _points_interieurs(bas, haut) + [haut]]
    # Ménages, motifs de M27 (#190) : table du motif 1 (O1, O2 et la cible, vitesses de C26) ; lecture (a), θ_H = 1,
    # échantillons de `frontiere_m27` en h et ν_H, et carte à chaque frontière publiée.
    for lecture in tuple(lecture for _, lecture in OPTIONS_MOTIF_1) + ("cible",):
        cas += [("menages", (th, regime, lecture), {"vitesses": v})
                for th in THETAS_M27 for regime in REGIMES_M27 for v in VITESSES_M27]
    for regime in REGIMES_M27:
        for nom, (bas, haut) in (("h", BORNES_H_M27), ("nu_H", BORNES_NU_H_M27)):
            xs = [bas] + _points_interieurs(bas, haut) + [haut]
            cas += [("menages", (1.0, regime, "a"), {nom: x}) for x in xs]
            f = frontiere_ou_aucune(lambda x, nom=nom, regime=regime:
                                    spectre(carte_menages(1.0, regime, "a", **{nom: x})).rayon, bas, haut)
            if f is not None:
                cas.append(("menages", (1.0, regime, "a"), {nom: f}))
    cas.append(("menages", (0.8, "hausse", "a"), {"n_a": 4}))
    return tuple(cas)


def carte_partielle(maquette: str, positionnels: tuple, nommes: dict[str, object]) -> Carte:
    """Carte d'un cas de `cas_partiels`."""
    return {"offre": carte_offre, "investissement": carte_investissement,
            "menages": carte_menages}[maquette](*positionnels, **nommes)


def residus_cas_partiels() -> dict[str, float]:
    """Plus grand résidu du point fixe (`residu_point_fixe`) par maquette partielle, sur les cartes de `cas_partiels` ;
    un résidu non fini (NaN) se propage (`np.max`) et fait échouer le contrôle."""
    residus: dict[str, list[float]] = {nom: [] for nom in MAQUETTES_PARTIELLES}
    for maquette, positionnels, nommes in cas_partiels():
        residus[maquette].append(residu_point_fixe(carte_partielle(maquette, positionnels, nommes)))
    return {nom: float(np.max(valeurs)) for nom, valeurs in residus.items()}


# --- Relevé des chiffres cités --------------------------------------------------------------


@dataclass(frozen=True)
class Chiffre:
    """Un chiffre cité par la spécification et sa remesure."""

    ident: str
    publie: str  # tel qu'écrit dans la spécification, virgule décimale
    motif: str  # chaîne cherchée dans le texte LaTeX
    nature: str  # rayon, période, demi-vie, frontière, marge, écart à 1
    maquette: str
    hypothese: str
    calcul: object  # () -> float
    # Paragraphes (labels de `PARAGRAPHES`) et fiches (fichiers de `LIGNES_FICHES`) où le chiffre est cité :
    # le motif n'est cherché que là, et un nombre recensé n'est couvert que par un chiffre qui y déclare son
    # paragraphe (un nombre égal cité ailleurs, pour une autre grandeur, ne passe pas par coïncidence).
    ou: tuple[str, ...] = ()
    # Cause d'une remesure sans objet, mesurée à l'appel : rend la phrase, ou None si la cause attendue n'est pas
    # constatée (`evaluer` publie alors « cause non constatée », et les tests échouent).
    cause: Callable[[], str | None] | None = None
    # Valeur d'origine (#168) : chiffre publié comme valeur historique, mesurée sous d'autres entrées que la table
    # en vigueur, et cité à côté de sa remesure en vigueur : (description, identifiant du chiffre en vigueur qui
    # remesure la même grandeur). La valeur d'origine n'est pas contrôlée : elle est remesurée à la table en
    # vigueur, par le calcul de son jumeau (#192, point 2). Verdict « origine » si le jumeau est relevé, reproduit,
    # de même nature et de même remesure (`juger_origines`), « écart » sinon ; le chiffre en vigueur est jugé à part.
    origine: tuple[str, str] | None = None


def _r(carte_de):
    return lambda: spectre(carte_de()).rayon


def _per(carte_de):
    return lambda: spectre(carte_de()).periode


M4 = (0.5, 0.6, 0.7, 0.8)


def _moins(a: float, b: float | None) -> float | None:
    return None if b is None else a - b


def _mise_a_echelle(x: float | None, exposant: int) -> float | None:
    """x en unités de 10^-exposant ; sans objet (None) reste sans objet."""
    return None if x is None else x * 10 ** exposant


def _extremes(fonction, valeurs, quel):
    """Extrême sur `valeurs` ; sans objet (None) si une valeur l'est (racine réelle, rayon ≥ 1)."""
    def calcul():
        xs = [fonction(x) for x in valeurs]
        return None if any(x is None for x in xs) else (min if quel == "min" else max)(xs)
    return calcul


def _vitesses_offre(k: float) -> dict[str, float]:
    """λ_v et λ_IN de la table (`BASE`, lue à l'appel) multipliées par k : variantes « vitesses÷2 » et « vitesses×2 »
    des boucles de l'offre, relatives à la table (#172, comme λ_w : décision du mainteneur du 17/11/2026, #45)."""
    return {"lambda_v": BASE.lambda_v * k, "lambda_IN": BASE.lambda_IN * k}


def _en_annees(tours: float | None, n_a: int) -> float | None:
    """Durée en tours convertie en années ; sans objet (None) reste sans objet."""
    return None if tours is None else tours / n_a


def _milliers(publie: str) -> str:
    """Entier tel que l'écrit la spécification, milliers séparés par « \\, » (« 2125 » en « 2\\,125 »)."""
    return f"{int(publie):,}".replace(",", "\\,")


def _virgule(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def _cause_sans_frontiere(configuration: str, rayon_de, bas: float, haut: float):
    """Cause mesurée d'une frontière sans objet (`frontiere_ou_aucune`, `seuil_18`) dans la configuration balayée : rayon
    sous 1, ou fini et au-dessus de 1 (`seuil_18` seul), aux deux bornes et aux points intérieurs de l'échantillon ;
    None si l'échantillon n'est pas d'un seul côté de 1."""
    def cause():
        rayons = [rayon_de(x) for x in [bas] + _points_interieurs(bas, haut) + [haut]]
        if all(r < 1 for r in rayons):
            cote, extreme = "sous 1", f"au plus {_f(max(rayons))}"
        elif all(1 < r < math.inf for r in rayons):
            cote, extreme = "au-dessus de 1", f"au moins {_f(min(rayons))}"
        else:
            return None
        return (f"{configuration} : rayon {cote} aux {len(rayons)} points de [{_virgule(bas)} ; {_virgule(haut)}] "
                f"({extreme}), frontière disparue ; un passage double entre deux points voisins "
                "reste hors de portée de la grille (#172, point 5)")
    return cause


def _cause_racine_reelle(cas):
    """Cause mesurée d'une période sans objet : racine dominante réelle dans les cas (libellé, () -> racine
    dominante, () -> module de la plus grande paire complexe ou None) où elle l'est ; None si aucune ne l'est."""
    def cause():
        morceaux = []
        for nom, racine, paire in cas:
            z = complex(racine())
            if abs(z.imag) <= 1e-12:
                m = paire()
                morceaux.append(f"{nom} : {_f(z.real)}" + ("" if m is None else
                                                          f", paire complexe de module {_f(m)}, non dominante"))
        return f"racine dominante réelle ({' ; '.join(morceaux)})" if morceaux else None
    return cause


def _cause_periodes_menages(cas, lecture: str):
    """Cause mesurée d'une période sans objet sur des cas (θ_H, régime) de `carte_menages`, regroupés par θ_H : racine
    dominante réelle (valeur et module de la plus grande paire complexe) ou paire dominante (période, en tours) ;
    None si aucune racine dominante n'est réelle."""
    def cause():
        groupes, une_reelle = [], False
        for th in sorted({th for th, _ in cas}):
            reelles, paires = [], []
            for t, regime in cas:
                if t != th:
                    continue
                carte = carte_menages(th, regime, lecture)
                s = spectre(carte)
                if abs(s.racine.imag) <= 1e-12:
                    m = module_paire(np.linalg.eigvals(jacobienne(carte)))
                    reelles.append(f"{regime} : {_f(s.racine.real)}" + ("" if m is None else
                                                                        f", paire de module {_f(m)}"))
                else:
                    paires.append(f"{_f(s.periode, 2)} ({regime})")
            une_reelle |= bool(reelles)
            morceaux = []
            if reelles:
                morceaux.append(f"racine dominante réelle ({' ; '.join(reelles)})")
            if paires:
                morceaux.append(f"paire dominante de période {' et '.join(paires)}")
            groupes.append(f"à θ_H = {_virgule(th)}, " + ", ".join(morceaux))
        return " ; ".join(groupes) if une_reelle else None
    return cause


def releve() -> list[Chiffre]:
    """Liste des chiffres cités, dans l'ordre de la spécification, avec leur calcul."""
    L: list[Chiffre] = []
    courant: list[tuple[str, ...]] = [()]  # paragraphes de citation du groupe en cours (`ou` par défaut)
    calib, men = ("docs/blocs/calibration.md",), ("docs/blocs/menages.md",)  # fiches citées (`LIGNES_FICHES`, #116)
    fiche9 = ("docs/blocs/finances_publiques.md",)  # fiche 9 : table φ, annotation du 30/11/2026 et table J3 (#237)

    def ajouter(ident, publie, nature, maquette, hypothese, calcul, motif=None, ou=None, cause=None, origine=None):
        L.append(Chiffre(ident, publie, motif or publie, nature, maquette, hypothese, calcul,
                         courant[0] if ou is None else ou, cause, origine))

    # sec:travail-conditions : boucle combinée production -- stocks -- emploi, prix figé ; les bornes (m = 0,5
    # et 0,8) sont rappelées par sec:prix-conditions.
    courant[0] = ("sec:travail-conditions",)
    for m, r, per in zip(M4, ("0,9279", "0,9452", "0,9612", "0,9762"), ("68,9", "72,9", "80,7", "95,8")):
        ou = ("sec:travail-conditions", "sec:prix-conditions") if m in (0.5, 0.8) else None
        ajouter(f"travail.rayon.m{m}", r, "rayon", "offre", f"prix figé, m = {m}", _r(lambda m=m: carte_offre(m)),
                ou=ou)
        ajouter(f"travail.periode.m{m}", per, "période", "offre", f"prix figé, m = {m}",
                _per(lambda m=m: carte_offre(m)), ou=ou)
    ajouter("travail.marge_bande.m0.8", "0,16", "marge", "offre", "96 tours moins la période à m = 0,8",
            lambda: _moins(96, spectre(carte_offre(0.8)).periode), motif="marge de 0,16")
    for quel, pub in (("min", "141,9"), ("max", "184,5")):
        ajouter(f"travail.periode.vitesses÷2.{quel}", pub, "période", "offre", "λ_v, λ_IN ÷ 2, m = 0,5 à 0,8",
                _extremes(lambda m: spectre(carte_offre(m, **_vitesses_offre(0.5))).periode, M4, quel))
    for quel, pub in (("min", "34,3"), ("max", "52,2")):
        ajouter(f"travail.periode.vitesses×2.{quel}", pub, "période", "offre", "λ_v, λ_IN × 2, m = 0,5 à 0,8",
                _extremes(lambda m: spectre(carte_offre(m, **_vitesses_offre(2.0))).periode, M4, quel))

    # sec:prix-conditions : boucle prix -- stocks -- demande.
    courant[0] = ("sec:prix-conditions",)
    for m, r, per in zip(M4, ("0,9420", "0,9535", "0,9658", "0,9783"), ("93,8", "94,3", "100,4", "115,5")):
        ajouter(f"prix.rayon.m{m}", r, "rayon", "offre", f"règle P1 à P3, coût exogène, m = {m}",
                _r(lambda m=m: carte_offre(m, "regle")))
        ajouter(f"prix.periode.m{m}", per, "période", "offre", f"règle P1 à P3, coût exogène, m = {m}",
                _per(lambda m=m: carte_offre(m, "regle")))
    variantes_prix = (
        ("vitesses÷2", _vitesses_offre(0.5), ("0,9700", "0,9878"), ("169", "218")),
        ("vitesses×2", _vitesses_offre(2.0), ("0,8791", "0,9647"), ("43", "60")),
        ("psi×2", {"psi_xi": BASE.psi_xi * 2}, ("0,9534", "0,9813"), None),
        ("lambda_mu÷2", {"lambda_mu": BASE.lambda_mu * 0.5}, ("0,9400", "0,9733"), None),
        ("lambda_mu×2", {"lambda_mu": BASE.lambda_mu * 2}, ("0,9477", "0,9808"), None),
    )
    for nom, kw, rayons, periodes in variantes_prix:
        for quel, pub in zip(("min", "max"), rayons):
            ajouter(f"prix.rayon.{nom}.{quel}", pub, "rayon", "offre", f"règle P1 à P3, {nom}, m = 0,5 à 0,8",
                    _extremes(lambda m, kw=kw: spectre(carte_offre(m, "regle", **kw)).rayon, M4, quel))
        if periodes:
            for quel, pub in zip(("min", "max"), periodes):
                ajouter(f"prix.periode.{nom}.{quel}", pub, "période", "offre",
                        f"règle P1 à P3, {nom}, m = 0,5 à 0,8",
                        _extremes(lambda m, kw=kw: spectre(carte_offre(m, "regle", **kw)).periode, M4, quel),
                        motif=f"{periodes[0]} à {periodes[1]}")
    ajouter("prix.frontiere_psi", "13{,}0", "frontière", "offre", "ψ_ξ où le rayon passe 1, m = 0,8",
            lambda: frontiere_ou_aucune(rayon_psi(), *BORNES_PSI),
            cause=_cause_sans_frontiere("ψ_ξ, m = 0,8", rayon_psi(), *BORNES_PSI))
    ajouter("prix.frontiere_psi.vitesses×2", "4{,}875", "frontière", "offre",
            "ψ_ξ où le rayon passe 1, m = 0,8, λ_v et λ_IN × 2",
            lambda: frontiere_ou_aucune(rayon_psi(**_vitesses_offre(2.0)), *BORNES_PSI_VITESSES_2),
            cause=_cause_sans_frontiere("ψ_ξ, m = 0,8, λ_v et λ_IN × 2", rayon_psi(**_vitesses_offre(2.0)),
                                        *BORNES_PSI_VITESSES_2))
    ajouter("prix.rayon.psi10.m0.8", "0,9949", "rayon", "offre", "ψ_ξ = 10, m = 0,8",
            _r(lambda: carte_offre(0.8, "regle", psi_xi=10.0)))

    # sec:prix-conditions : boucle salaires -- prix.
    for m, r in zip(M4, ("0,9357", "0,9471", "0,9596", "0,9724")):
        ajouter(f"salaires_prix.rayon.m{m}", r, "rayon", "offre", f"P1 à P3, T2, T3, π^e = π̄, m = {m}",
                _r(lambda m=m: carte_offre(m, "regle", True)))
    # λ_w relative à la table (× 0,5 et × 2 de `BASE.lambda_w`, décision du mainteneur du 17/11/2026, #45) : les valeurs
    # absolues 0,5 et 2,0 étaient la moitié et le double de λ_w = 1. λ_v, λ_IN, λ_μ et ψ_ξ le sont aussi depuis #172
    # (littéraux 1,5 et 6 ; 0,75 et 3 ; 0,6 et 2,4 ; 1, égaux à × 0,5 et × 2 de leur valeur dans la table).
    variantes_sp = (
        ("toutes÷2", {**_vitesses_offre(0.5), "lambda_mu": BASE.lambda_mu * 0.5, "lambda_w": BASE.lambda_w * 0.5},
         ("0,9650", "0,9841")),
        ("toutes×2", {**_vitesses_offre(2.0), "lambda_mu": BASE.lambda_mu * 2, "lambda_w": BASE.lambda_w * 2},
         ("0,8900", "0,9555")),
        ("lambda_w×2", {"lambda_w": BASE.lambda_w * 2}, ("0,9289", "0,9660")),
        ("psi×2", {"psi_xi": BASE.psi_xi * 2}, ("0,9473", "0,9747")),
    )
    for nom, kw, rayons in variantes_sp:
        for quel, pub in zip(("min", "max"), rayons):
            ajouter(f"salaires_prix.rayon.{nom}.{quel}", pub, "rayon", "offre",
                    f"P1 à P3, T2, T3, {nom}, m = 0,5 à 0,8",
                    _extremes(lambda m, kw=kw: spectre(carte_offre(m, "regle", True, **kw)).rayon, M4, quel))
    ajouter("salaires_prix.rayon.marge_constante.m0.6", "0,9404", "rayon", "offre",
            "marge constante μ̄, T2, T3, m = 0,6", _r(lambda: carte_offre(0.6, "marge", True)))
    ajouter("salaires_prix.racine_nominale", "10^{-9}", "racine nominale", "offre",
            "plus grand |λ − 1| de la racine nominale, m = 0,5 à 0,8",
            lambda: max(spectre(carte_offre(m, "regle", True)).ecart_nominal for m in M4),
            motif="au plus $10^{-9}$")

    # sec:menages-conditions : boucle conjointe (lecture de la cible).
    courant[0] = ("sec:menages-conditions",)
    for th, pubs in ((0.8, ("0,9776", "0,9779")), (1.0, ("0,9733", "0,9736"))):
        for regime, pub in zip(("hausse", "baisse"), pubs):
            # Extrêmes, 0,9733 à 0,9779, cités par le constat de #168 (fiche de calibration, § 7.8).
            ajouter(f"menages.rayon.theta{th}.{regime}", pub, "rayon", "menages",
                    f"lecture de la cible, θ_H = {th}, régime de {regime}",
                    _r(lambda th=th, regime=regime: carte_menages(th, regime)),
                    ou=courant[0] + calib if (th, regime) in ((0.8, "baisse"), (1.0, "hausse")) else None)
    for regime, pub in (("hausse", "0,9740"), ("baisse", "0,9743")):
        ajouter(f"menages.rayon.theta1.0.cout_moyen.{regime}", pub, "rayon", "menages",
                f"lecture de la cible, θ_H = 1, stocks au coût moyen pondéré de N8, régime de {regime}",
                _r(lambda regime=regime: carte_menages(1.0, regime, resultat="cout_moyen")))

    # sec:menages-inflation et instabilité 17 : lectures sur le glissement.
    courant[0] = ("sec:menages-inflation",)
    for th, pubs in ((0.8, ("0,983269", "0,983633")), (1.0, ("1,004371", "0,998967"))):
        for regime, pub in zip(("hausse", "baisse"), pubs):
            ajouter(f"menages_inflation.a_entretien.theta{th}.{regime}", pub, "rayon", "menages",
                    f"lecture (a), glissement dans le seul terme d'entretien de H4, θ_H = {th}, régime de {regime}",
                    _r(lambda th=th, regime=regime: carte_menages(th, regime, "a_entretien")), ou=courant[0] + men)
    ins = ("sec:menages-inflation", "tab:instabilites")
    for lecture, th, pubs in (("hs_glissement", 0.8, ("0,9810", "0,9814")), ("hs_glissement", 1.0, ("0,9797", "0,9790")),
                              ("hs_glissement_pas", 0.8, ("0,9701", "0,9705")),
                              ("hs_glissement_pas", 1.0, ("0,9898", "0,9871"))):
        for regime, pub in zip(("hausse", "baisse"), pubs):
            ajouter(f"menages_inflation.{lecture}.theta{th}.{regime}", pub, "rayon", "menages",
                    f"{lecture}, θ_H = {th}, régime de {regime}",
                    _r(lambda lecture=lecture, th=th, regime=regime: carte_menages(th, regime, lecture)),
                    ou=(ins if (lecture, th) == ("hs_glissement_pas", 1.0) else courant[0])
                    + (men if th == 1.0 else ()))
    hs_pas = [(th, regime) for th in (0.8, 1.0) for regime in ("hausse", "baisse")]
    for quel, pub in (("min", "51"), ("max", "1291")):
        ajouter(f"menages_inflation.hs_glissement_pas.periode.{quel}", pub, "période", "menages",
                "hs_glissement_pas, deux θ_H, deux régimes",
                _extremes(lambda a: spectre(carte_menages(a[0], a[1], "hs_glissement_pas")).periode, hs_pas, quel),
                motif="51 à 1\\,291", ou=ins)
    lect_a = [(th, regime) for th in (0.8, 1.0) for regime in ("hausse", "baisse")]
    for quel, pub in (("min", "17"), ("max", "19")):
        ajouter(f"menages_inflation.a.periode.{quel}", pub, "période", "menages",
                "lecture (a), deux θ_H, deux régimes",
                _extremes(lambda a: spectre(carte_menages(a[0], a[1], "a")).periode, lect_a, quel),
                motif="17 à 19 tours", ou=ins,
                cause=_cause_periodes_menages(lect_a, "a"))
    # Domaine de la clause C26 (#190, P458) : table du motif 1 de `releve_motifs_m27`, options O1 et O2 réunies
    # (`OPTIONS_MOTIF_1`), θ_H, régimes et vitesses de `THETAS_M27`, `REGIMES_M27` et `VITESSES_M27` ; R_c : lecture
    # de la cible au même point. Extrêmes à six décimales.
    def table_m27(lectures):
        return [(lecture, th, regime, v) for lecture in lectures for th in THETAS_M27 for regime in REGIMES_M27
                for v in VITESSES_M27]

    def rayon_m27(x):
        lecture, th, regime, v = x
        return spectre(carte_menages(th, regime, lecture, vitesses=v)).rayon
    lectures_m27 = tuple(lecture for _, lecture in OPTIONS_MOTIF_1)
    for quel, pub in (("min", "0,927199"), ("max", "0,992530")):
        ajouter(f"menages_inflation.motifs_m27.R.{quel}", pub, "rayon", "menages",
                "O1 (hs_glissement_pas) et O2 (hs_glissement) sur le domaine de C26 : θ_H ∈ {0,8 ; 1}, deux régimes, "
                "vitesses ×0,5, ×1, ×2 (#190)", _extremes(rayon_m27, table_m27(lectures_m27), quel))
    for quel, pub in (("min", "0,937459"), ("max", "0,991745")):
        ajouter(f"menages_inflation.motifs_m27.R_c.{quel}", pub, "rayon", "menages",
                "lecture de la cible (R_c) aux points de la table du motif 1, domaine de C26 (#190)",
                _extremes(rayon_m27, table_m27(("cible",)), quel))
    courant[0] = ("tab:instabilites",)
    for th, pubs in ((0.8, ("0,9831", "0,9835")), (1.0, ("1,0019", "0,9965"))):
        for regime, pub in zip(("hausse", "baisse"), pubs):
            ajouter(f"instabilite17.a.theta{th}.{regime}", pub, "rayon", "menages",
                    f"lecture (a), θ_H = {th}, régime de {regime}",
                    _r(lambda th=th, regime=regime: carte_menages(th, regime, "a")),
                    ou=courant[0] + calib + (men if (th, regime) != (0.8, "baisse") else ()))
    rayon_nu_H = lambda nu: spectre(carte_menages(0.8, "hausse", "a", nu_H=nu)).rayon  # noqa: E731
    rayon_h = lambda h: spectre(carte_menages(0.8, "hausse", "a", h=h)).rayon  # noqa: E731
    config_17 = "lecture (a), θ_H = 0,8, régime de hausse"
    # ν_H balayé sur [0,3 ; 2], h (un poids) sur [0,3 ; 1] (visa de macro, #168).
    ajouter("instabilite17.frontiere_nu_H", "0{,}586", "frontière", "menages",
            f"ν_H où le rayon passe 1 sur [0,3 ; 2], {config_17}",
            lambda: frontiere_ou_aucune(rayon_nu_H, 0.3, 2.0),
            cause=_cause_sans_frontiere(f"ν_H, {config_17}", rayon_nu_H, 0.3, 2.0))
    ajouter("instabilite17.frontiere_h", "0{,}604", "frontière", "menages",
            f"poids h où le rayon passe 1 sur [0,3 ; 1], {config_17}",
            lambda: frontiere_ou_aucune(rayon_h, 0.3, 1.0),
            cause=_cause_sans_frontiere(f"h, {config_17}", rayon_h, 0.3, 1.0))
    # Frontières du motif 2 à T1 (#190, P458) : lecture (a), θ_H = 1, `frontiere_m27` sur h ∈ `BORNES_H_M27` et
    # ν_H ∈ `BORNES_NU_H_M27`, comme `releve_motifs_m27` ; trois décimales.
    def rayon_h_m27(regime):
        return lambda h: spectre(carte_menages(1.0, regime, "a", h=h)).rayon

    def rayon_nu_H_m27(regime):
        return lambda nu: spectre(carte_menages(1.0, regime, "a", nu_H=nu)).rayon
    for ident, pub, regime, nom, rayon_de, bornes in (
            ("instabilite17.motifs_m27.frontiere_h.hausse", "0,966", "hausse", "h", rayon_h_m27, BORNES_H_M27),
            ("instabilite17.motifs_m27.frontiere_nu_H.hausse", "1,041", "hausse", "ν_H", rayon_nu_H_m27,
             BORNES_NU_H_M27),
            ("instabilite17.motifs_m27.frontiere_nu_H.baisse", "1,234", "baisse", "ν_H", rayon_nu_H_m27,
             BORNES_NU_H_M27)):
        config = f"lecture (a), θ_H = 1, régime de {regime}"
        ajouter(ident, pub, "frontière", "menages",
                f"{nom} où le rayon passe 1 sur [{_virgule(bornes[0])} ; {_virgule(bornes[1])}], {config} "
                "(`frontiere_m27`, #190)",
                lambda rayon_de=rayon_de, regime=regime, bornes=bornes: frontiere_m27(rayon_de(regime),
                                                                                      *bornes)["frontiere"],
                ou=courant[0] + men, cause=_cause_sans_frontiere(f"{nom}, {config}", rayon_de(regime), *bornes))
    ajouter("instabilite17.motifs_m27.R.O1.max", "0,991432", "rayon", "menages",
            "O1 (hs_glissement_pas) sur le domaine de C26 : θ_H ∈ {0,8 ; 1}, deux régimes, vitesses ×0,5, ×1, ×2 "
            "(#190)", _extremes(rayon_m27, table_m27((OPTIONS_MOTIF_1[0][1],)), "max"))
    # 1,0415 : valeur de la fiche « ménages » (§ 3.C-10, point 3), à la calibration indicative, non reproduite
    # (1,09, publié barré dans sec:changements-v3x, ligne 11 du tableau, non remesuré ici ; cause non établie
    # selon la même ligne), citée comme telle ; la même ligne publie
    # 0,95 à la table T1 (M34), chiffre en vigueur relevé à la ligne suivante (#168).
    ajouter("instabilite17.a.n_a4.hausse", "1,0415", "rayon", "menages",
            "lecture (a), θ_H = 0,8, régime de hausse, n_a = 4 (valeur de la fiche, calibration indicative)",
            _r(lambda: carte_menages(0.8, "hausse", "a", n_a=4)), ou=("sec:changements-v3x",) + men,
            origine=("valeur de la fiche « ménages », calibration indicative",
                     "instabilite17.a.n_a4.hausse.contre_epreuve"))
    ajouter("instabilite17.a.n_a4.hausse.contre_epreuve", "0,95", "rayon", "menages",
            "lecture (a), θ_H = 0,8, régime de hausse, n_a = 4 (contre-épreuve citée par la spécification)",
            _r(lambda: carte_menages(0.8, "hausse", "a", n_a=4)), ou=("sec:changements-v3x",) + men)

    # sec:investissement-conditions : boucle investissement -- demande (boucle réduite).
    courant[0] = ("sec:investissement-conditions",)
    M3 = (0.6, 0.7, 0.8)
    for nom, lti, pubs in (("calibration", BASE.lambda_ti, ("0,9975", "0,9977", "0,9986")),
                           ("lambda_ti÷2", BASE.lambda_ti / 2, ("0,9992", "0,9991", "0,9987")),
                           ("lambda_ti×2", BASE.lambda_ti * 2, ("0,9978", "0,9983", "1,0003"))):
        for m, pub in zip(M3, pubs):
            ajouter(f"investissement.rayon.{nom}.m{m}", pub, "rayon", "investissement",
                    f"2 ans de capital, {nom}, m = {m}", _r(lambda m=m, lti=lti: carte_investissement(m, 2.0, lti)))
    for ans, ms, pubs in ((2.0, M3, ("0,157", "0,097", "0,036")), (3.0, (0.6, 0.7), ("0,077", "0,037"))):
        for m, pub in zip(ms, pubs):
            ajouter(f"investissement.frontiere_lambda_ti.{ans:g}ans.m{m}", pub, "frontière", "investissement",
                    f"λ_ti où le rayon passe 1, {ans:g} ans de capital, m = {m}",
                    lambda m=m, ans=ans: frontiere_ou_aucune(rayon_lambda_ti(m, ans), *BORNES_LAMBDA_TI),
                    ou=("sec:investissement-conditions", "tab:calibration") if ans == 2.0 else None,
                    cause=_cause_sans_frontiere(f"λ_ti, {ans:g} ans de capital, m = {_virgule(m)}",
                                                rayon_lambda_ti(m, ans), *BORNES_LAMBDA_TI))
    ajouter("investissement.racine_lente", "0{,}99255", "rayon", "forme fermée",
            "(1 − δ/n_a)/[(1 + g)^{1/n_a}(1 + π̄)^{1/n_a}], π̄ = 2 % (non une maquette)",
            lambda: (1 - BASE.delta / 12) / (_cadre(BASE)["Gam"]))

    # sec:banque_centrale-conditions et sec:finances_publiques-conditions : socle, blocs 2 à 9, lecture (c).
    # Les valeurs barrées (\barre, anciennes E12) ne sont pas recensées ; la fiche 9 garde les siennes (φ = 1).
    socle_bc, socle_fp = ("sec:banque_centrale-conditions",), ("sec:finances_publiques-conditions",)
    courant[0] = socle_bc + socle_fp
    for pi, pubs in ((0.0, ("0,996987", "0,996987")), (0.02, ("0,996879", "0,996879")),
                     (0.10, ("0,997021", "0,997021"))):
        for regime, pub in zip(("hausse", "baisse"), pubs):
            ajouter(f"socle.rayon.pi{pi:g}.{regime}", pub, "rayon", "socle",
                    f"blocs 2 à 9, π̄ = π* = {pi:.0%}, ν_G = {NU_G:g}, régime de {regime}, lecture (c) : variété des "
                    f"identités, hors des racines en 1/Γ̄ des stocks tenus en niveau ({', '.join(TENUS_ATTENDUS)}, "
                    "déclarées à part)",
                    lambda pi=pi, regime=regime: lectures_socle(pi, regime).rayon_c,
                    ou=courant[0] + calib if regime == "hausse" else None)
    # Racine dominante à 10 % : paire complexe, relevée dans les deux régimes (période de la spécification).
    ajouter("socle.racine.pi0.1.hausse.reelle", "0,997017", "racine", "socle",
            "partie réelle de la racine dominante (c), π̄ = 10 %, régime de hausse",
            lambda: lectures_socle(0.10, "hausse").suivante.real, ou=socle_bc)
    ajouter("socle.racine.pi0.1.hausse.imaginaire", "0,002907", "racine", "socle",
            "|partie imaginaire| de la racine dominante (c), π̄ = 10 %, régime de hausse",
            lambda: abs(lectures_socle(0.10, "hausse").suivante.imag), ou=socle_bc)
    ajouter("socle.racine.pi0.1.baisse.reelle", "0,997017", "racine", "socle",
            "partie réelle de la racine dominante (c), π̄ = 10 %, régime de baisse",
            lambda: lectures_socle(0.10, "baisse").suivante.real, ou=socle_bc)
    ajouter("socle.racine.pi0.1.baisse.imaginaire", "0,002907", "racine", "socle",
            "|partie imaginaire| de la racine dominante (c), π̄ = 10 %, régime de baisse",
            lambda: abs(lectures_socle(0.10, "baisse").suivante.imag), ou=socle_bc)
    periode = "2155"
    ajouter("socle.periode.pi0.1.hausse", periode, "période", "socle",
            "2π/|arg λ| de la racine dominante (c), π̄ = 10 %, régime de hausse",
            lambda: nature_racine(lectures_socle(0.10, "hausse").suivante)[1], motif=_milliers(periode), ou=socle_bc)
    ajouter("socle.demi_vie.pi0.02", "222", "demi-vie", "socle",
            "ln 0,5/ln du rayon à 2 % (lecture (c), régime de hausse)",
            lambda: math.log(0.5) / math.log(lectures_socle(0.02, "hausse").rayon_c))
    ajouter("socle.demi_vie.pi0", "230", "demi-vie", "socle",
            "ln 0,5/ln du rayon à 0 % (lecture (c), régime de hausse)",
            lambda: math.log(0.5) / math.log(lectures_socle(0.0, "hausse").rayon_c), ou=socle_bc)
    for pi, pub in ((0.0, "0,998351"), (0.02, "0,996705"), (0.10, "0,990453")):
        ajouter(f"socle.inv_gamma.pi{pi:g}", pub, "racine", "socle",
                f"1/Γ̄ à π̄ = {pi:.0%}, racine double des stocks tenus en niveau ({', '.join(TENUS_ATTENDUS)})",
                lambda pi=pi: lectures_socle(pi, "hausse").inv_gamma, ou=socle_bc)
    ajouter("socle.grille.pire", "0,997648", "rayon", "socle",
            f"pire branche de la grille G (banque_centrale.md, « Grille G » : {len(VITESSES_GRILLE)} vitesses et "
            f"{len(GAINS_GRILLE)} gains ×0,5 et ×2, toutes les vitesses ×0,5 et ×2 ; {len(branches_grille())} "
            f"branches, sans {', '.join(ABSENTS_GRILLE)} ; deux régimes ; lecture (c))",
            lambda: verdicts_grille()["G"]["pire"], ou=courant[0] + fiche9)
    ajouter("socle.grille.vitesses÷2", "0,996725", "rayon", "socle",
            "toutes les vitesses de la grille G ×0,5, pire des deux régimes, lecture (c)",
            lambda: dict(grille_socle())["vitesses ×0.5"], ou=socle_bc)
    ajouter("socle.grille_zeta.pire", "0,997648", "rayon", "socle",
            f"pire branche de la grille G augmentée de {', '.join(AJOUTS_GRILLE)} ×0,5 et ×2 "
            f"({len(grille_socle())} branches, deux régimes, lecture (c))",
            lambda: verdicts_grille()["G + zeta"]["pire"])
    # Les deux grilles jugées aux trois π̄ (décision du mainteneur du 15/10/2026) : π̄ = 2 % ci-dessus.
    for pi, pub_g, pub_z in ((0.0, "0,997716", "0,997716"), (0.10, "0,997712", "0,997712")):
        grille_pi = lambda pi=pi: tuple((nom, rayon_c(parametres_socle(pi, facteurs=dict(fac))))
                                        for nom, fac in branches_grille() + branches_ajoutees())
        ajouter(f"socle.grille.pire.pi{pi:g}", pub_g, "rayon", "socle",
                f"pire branche de la grille G, π̄ = π* = {pi:.0%}, deux régimes, lecture (c)",
                lambda g=grille_pi: verdicts_grille(g())["G"]["pire"], ou=socle_bc)
        ajouter(f"socle.grille_zeta.pire.pi{pi:g}", pub_z, "rayon", "socle",
                f"pire branche de la grille G augmentée de {', '.join(AJOUTS_GRILLE)} ×0,5 et ×2, "
                f"π̄ = π* = {pi:.0%}, deux régimes, lecture (c)",
                lambda g=grille_pi: verdicts_grille(g())["G + zeta"]["pire"], ou=socle_bc)
    ajouter("socle.marge_conjointe.facteur", "1,9055", "frontière", "socle",
            f"facteur commun de {', '.join(GAINS_ENSEMBLE)} où la lecture (c) passe 1, pire des deux régimes, "
            "π̄ = 2 %", lambda: marge_conjointe()["facteur"], ou=socle_bc,
            cause=_cause_sans_frontiere(f"marge conjointe, pire des deux régimes (publiée {MARGE_SANS_PASSAGE})",
                                        lambda x: rayon_c(_ensemble(x)), *BORNES_MARGE))
    ajouter("socle.marge_conjointe.facteur.hausse", "1,9055", "frontière", "socle",
            f"facteur commun de {', '.join(GAINS_ENSEMBLE)} où la lecture (c) du régime de hausse passe 1, "
            "π̄ = 2 %", lambda: frontiere_marge("hausse"), ou=socle_bc,
            cause=_cause_sans_frontiere(f"marge conjointe, régime de hausse (publiée {MARGE_SANS_PASSAGE})",
                                        lambda x: lectures(_ensemble(x), "hausse").rayon_c, *BORNES_MARGE))
    for regime, pub, per in (("baisse", "0,997450", "19,8"), ("hausse", "1,006683", "18,7")):
        ajouter(f"socle.marge_conjointe.x2.{regime}", pub, "rayon", "socle",
                f"{', '.join(GAINS_ENSEMBLE)} ×2, régime de {regime}, lecture (c), π̄ = 2 %",
                lambda regime=regime: marge_conjointe()["x2"][regime]["rayon"], ou=socle_bc)
        ajouter(f"socle.marge_conjointe.x2.{regime}.periode", per, "période", "socle",
                f"{', '.join(GAINS_ENSEMBLE)} ×2, régime de {regime}, période de la paire complexe (c)",
                lambda regime=regime: marge_conjointe()["x2"][regime]["periode"], ou=socle_bc,
                cause=_cause_racine_reelle([(
                    f"lecture (c), régime de {regime}", lambda regime=regime: lectures(_ensemble(2.0), regime).suivante,
                    lambda regime=regime: module_paire(np.linalg.eigvals(jacobiennes_carte(
                        carte_socle(_ensemble(2.0), regime), _ensemble(2.0))[1])))]))
    ajouter("socle.marge_conjointe.x0.5", "0,997584", "rayon", "socle",
            f"{', '.join(GAINS_ENSEMBLE)} ×0,5, pire des deux régimes, lecture (c), π̄ = 2 %",
            lambda: rayon_c(_ensemble(0.5)), ou=socle_bc)
    ajouter("socle.marge_conjointe.x2.a_I÷1000", "1,004365", "rayon", "socle",
            f"{', '.join(GAINS_ENSEMBLE)} ×2 et a_I ×0,001, pire des deux régimes, lecture (c), π̄ = 2 %",
            lambda: rayon_c(_ensemble_sans_aI()), ou=socle_bc)
    ajouter("socle.marge_conjointe.x2.a_I÷1000.hausse", "1,004365", "rayon", "socle",
            f"{', '.join(GAINS_ENSEMBLE)} ×2 et a_I ×0,001, régime de hausse, π̄ = 2 %, lecture (c)",
            lambda: lectures(_ensemble_sans_aI(), "hausse").rayon_c, ou=socle_bc)

    # sec:finances_publiques-impots, sec:ecartees et fiche 9 (finances_publiques.md, § 7) : couverture φ (E4).
    # La table de la fiche 9 (§ 7) est republiée à la table T1 (annotation du 17/11/2026) ; ses valeurs d'origine,
    # antérieures à l'amendement de E12 du 04/10/2026, y sont barrées dans l'annotation, hors des lignes relevées.
    impots, ecartees = ("sec:finances_publiques-impots",), ("sec:ecartees",)
    for pi, pub in ((0.10, "0,246"),):  # sans objet à 2 % depuis #340, non publié
        ajouter(f"finances.phi_star.pi{pi:g}", pub, "frontière", "socle",
                f"couverture φ de E4 où la lecture (c) passe 1, pire des deux régimes, π̄ = {pi:.0%}",
                lambda pi=pi: phi_star(pi), ou=impots + ecartees + fiche9 + calib + socle_fp,
                cause=_cause_sans_frontiere(f"φ, pire des deux régimes, π̄ = {pi:.0%}",
                                            lambda phi, pi=pi: rayon_phi(pi, phi), 0.0, 1.0))
    table_phi = {0.02: ("0,998886", "0,998667", "0,998346", "0,997831", "0,996879"),
                 0.10: ("1,001123", "1,000659", "0,999983", "0,998914", "0,997021")}
    for pi, pubs in table_phi.items():
        for phi, pub in zip(PHI_TABLE + (1.0,), pubs):
            ajouter(f"finances.rayon.phi{phi:g}.pi{pi:g}", pub, "rayon", "socle",
                    f"couverture φ = {phi:g} (E4), π̄ = {pi:.0%}, pire des deux régimes, lecture (c)"
                    + ("" if phi == 0.0 else " ; valeur de la fiche 9, republiée à la table T1 le 17/11/2026"),
                    lambda pi=pi, phi=phi: rayon_phi(pi, phi),
                    ou=fiche9 + (impots if phi == 0.0 else ()) + (calib + socle_fp if (pi, phi) == (0.02, 0.0) else ()))
    for pi, pub in ((0.02, "0,997831"), (0.10, "0,998914")):
        ajouter(f"finances.rayon.phi0.5.pi{pi:g}.specification", pub, "rayon", "socle",
                f"couverture φ = 0,5 (E4), π̄ = {pi:.0%}, pire des deux régimes, lecture (c)",
                lambda pi=pi: rayon_phi(pi, 0.5), ou=impots)
    ajouter("finances.rayon.phi0.5.pi0.1.ecartees", "0,9989", "rayon", "socle",
            "couverture φ = 0,5 (E4), π̄ = 10 %, pire des deux régimes, lecture (c)",
            lambda: rayon_phi(0.10, 0.5), motif="rayon 0,9989", ou=ecartees)
    # À 2 %, le rayon est sous 1 depuis #340 : aucun doublement publié (716,3 tours auparavant).
    for pi, pub, motif in ((0.10, "618", "double en 618"),):
        ajouter(f"finances.doublement.phi0.pi{pi:g}", pub, "doublement", "socle",
                f"ln 2/ln du rayon à φ = 0, π̄ = {pi:.0%} (pays joué, lecture (c))",
                lambda pi=pi: doublement(rayon_phi(pi, 0.0)), motif=motif, ou=impots)

    # sec:finances_publiques-conditions, pays joué, C62 ligne (b) (#116) : maquette sous φ = 0, pire des deux régimes.
    # 1,0011226, 1,000085, 0,998773, 1,004515, 1,000871 et 0,2070 sont relevés plus bas avec la fiche de calibration
    # qui les cite aussi ; 0,246, 0,998886 et les rayons sous φ = 1 ci-dessus ; les mesures du moteur sont exclues
    # (`EXCLUS`).
    periode = "1739"
    ajouter("c62.periode.phi0.pi0.02", periode, "période", "socle",
            "2π/|arg λ| de la racine dominante (c) du pire des deux régimes, φ = 0, π̄ = 2 %",
            lambda: nature_racine(racine_dominante(replace(parametres_socle(0.02), phi=0.0)))[1],
            motif=_milliers(periode), ou=socle_fp)
    ajouter("c62.doublement.phi0.pi0.1", "618", "doublement", "socle", "ln 2/ln du rayon à φ = 0, π̄ = 10 %, en tours",
            lambda: doublement(rayon_phi(0.10, 0.0)), motif="618 tours", ou=socle_fp + fiche9)
    ajouter("c62.rayon.phi0.pi0", "0,997950", "rayon", "socle",
            "couverture φ = 0, π̄ = 0, ζ de la table, pire des deux régimes, lecture (c)",
            lambda: rayon_phi(0.0, 0.0), ou=socle_fp)
    ajouter("c62.rayon.phi0.pi0.zeta2", "0,999042", "rayon", "socle",
            "couverture φ = 0, π̄ = 0, ζ = 2, pire des deux régimes, lecture (c)",
            lambda: rayon_phi_zeta(0.0, 0.0, 2.0), ou=socle_fp)
    # ζ où le signe à 2 % bascule hors de la table (ϑ = 0,10, ν_H = 1 an, λ_w = 1) : 8,76 est la valeur sous la forme
    # (A) de BC2 (8,763277), oubliée par le passage qui a barré les valeurs (A) ; republiée en 8,48 au rang 9 de la
    # ligne 15 (#116, #131 ; décision du mainteneur du 01/12/2026), 8,76 barré ; 8,22 à λ_e = 0,30 (#163), 8,48 barré ;
    # 7,74 à λ_e = 2,7 (#163 sous Ball, 1994, PR #240), inchangé à λ_e = 2,5 (M38, #258) ; 4,35 depuis #340, sans objet depuis #338.
    ajouter("c62.zeta_bascule.pi0.02", "4{,}35", "frontière", "socle",
            "ζ où la lecture (c) passe 1, φ = 0, π̄ = 2 %, ϑ = 0,10, ν_H = 1 an, λ_w = 1, pire des deux régimes, "
            "bissection sur [2 ; 20]", lambda: zeta_bascule_c62(), ou=socle_fp,
            cause=_cause_sans_frontiere("ζ, jeu de C62, pire des deux régimes", rayon_zeta_c62, *BORNES_ZETA_C62))
    cause_zeta_c = _cause_sans_frontiere("ζ, φ = 0, π̄ = 0, pire des deux régimes",
                                         lambda z: rayon_phi_zeta(0.0, 0.0, z), *BORNES_ZETA)
    ajouter("c62.zeta_c.pi0.phi0", "3{,}12", "frontière", "socle",
            "ζ où la lecture (c) passe 1, φ = 0, π̄ = 0, pire des deux régimes (deux décimales)",
            lambda: zeta_critique(0.0), ou=socle_fp, cause=cause_zeta_c)

    # Instabilité 18 et variantes écartées de F (#280 ; P617 amendée par P636) : calculs de `calculs_18`. Une borne de
    # plage se cherche par la plage entière, telle qu'écrite : ses deux bornes ne se lisent que l'une avec l'autre. Une
    # plage réduite à une valeur s'écrit par cette seule valeur.
    tab18, fiche6, c18 = ("tab:instabilites",), ("docs/blocs/investissement.md",), calculs_18()
    levier = "levier sur p K^vol, quatre écritures, λ_ti de base et ×2, deux régimes"
    depots = "dépôts sur les ventes du pas, seuls ou avec le levier, λ_ti de base et ×2, deux régimes, trois taux"
    seuil = "où la lecture (c) du levier p̂ K^vol d'ouverture passe 1 au socle, λ_ti de base et ×2, deux régimes"
    memes = "« fiche », taux exogène, régime de hausse, λ_ti ×2, B6 versé"
    for ident, pubs, nature, hypothese in (
            ("levier.fiche.exogene", ("1,0034", "1,0049"), "rayon", f"{levier}, « fiche », taux exogène"),
            ("levier.fiche.exogene.periode", ("212", "220"), "période", f"{levier}, « fiche », taux exogène, en pas"),
            ("levier.fiche.ancre", ("0,9969", "0,9992"), "rayon", f"{levier}, « fiche », π^e tenue à la cible"),
            ("levier.fiche.regle", ("0,9993", "0,9993"), "rayon", f"{levier}, « fiche », règle de taux"),
            ("levier.socle", ("0,9955", "0,9981"), "rayon", f"{levier}, socle, trois taux"),
            ("depots", ("1,38", "1,58"), "rayon", f"{depots}, « fiche » et socle"),
            ("seuil.lambda_w", ("0,51", "0,72"), "frontière", f"λ_w {seuil}, règle et taux exogène"),
            ("seuil.lambda_H", ("0,22", "0,23"), "frontière", f"λ_H {seuil}, taux exogène")):
        for quel, pub in zip(("min", "max"), pubs):
            cause = None
            if f"{ident}.{quel}" in SEUILS_18:
                nom, taux, f_ti, regime = SEUILS_18[f"{ident}.{quel}"]
                cause = _cause_sans_frontiere(f"{nom.replace('lambda', 'λ')}, levier p̂ K^vol d'ouverture au socle, "
                                              f"taux {taux}, λ_ti ×{f_ti:g}, régime de {regime}",
                                              rayon_18(nom, taux, f_ti, regime), *INTERVALLES_18[nom])
            ajouter(f"instabilite18.{ident}.{quel}", pub, nature, "socle", hypothese, c18[f"{ident}.{quel}"],
                    motif=" à ".join(dict.fromkeys(pubs)), ou=tab18 + ecartees + fiche6, cause=cause)
    # Trois chiffres de la fiche, § 3.N, à sa calibration indicative, non reproduits : valeurs d'origine (#168), citées
    # par la spécification à côté de leur remesure dans les mêmes conditions.
    for ident, pub, motif, pub_origine, motif_origine, quoi in (
            ("levier.min", "1,003630", "1,003630 à 1,003761", "1,0528", "1,0528 à 1,0538", "levier sur p K^vol"),
            ("levier.max", "1,003761", "1,003630 à 1,003761", "1,0538", "1,0528 à 1,0538", "levier sur p K^vol"),
            ("depots", "1,435294", None, "1,4991", None, "dépôts sur les ventes du pas"),
            ("combinaison", "1,388115", None, "1,4925", None, "levier p̂ K^vol d'ouverture et dépôts sur les ventes")):
        en_vigueur, calcul = f"instabilite18.memes_conditions.{ident}", c18[f"memes_conditions.{ident}"]
        ajouter(en_vigueur, pub, "rayon", "socle", f"{quoi}, {memes}", calcul, motif=motif, ou=ecartees + fiche6)
        ajouter(f"{en_vigueur}.origine", pub_origine, "rayon", "socle",
                f"{quoi}, {memes} (valeur de la fiche, calibration indicative)", calcul, motif=motif_origine,
                ou=ecartees, origine=("valeur de la fiche « investissement », calibration indicative", en_vigueur))
    for config, pub, B6 in (("fiche", "0,997904", ", B6 versé"), ("socle", "0,997974", "")):
        ajouter(f"instabilite18.F.{config}", pub, "rayon", "socle",
                f"F retenue, « {config} », taux exogène, régime de hausse, λ_ti de base{B6}", c18[f"F.{config}"],
                ou=ecartees + fiche6)
    ajouter("instabilite18.depots.fiche.max", "1,44", "rayon", "socle", f"{depots}, « fiche »",
            c18["depots.fiche.max"], motif="1,38 à 1,44", ou=ecartees)
    ajouter("instabilite18.depots.socle.min", "1,53", "rayon", "socle", f"{depots}, socle",
            c18["depots.socle.min"], motif="1,53 à 1,58", ou=ecartees)

    # Annotations des fiches (#116) : chiffres de la maquette que seules les fiches citent. Fiche « ménages »
    # (§ 3.C-10, point 3, annotation du 27/11/2026) : lecture (a) à la table T1, six décimales, périodes à θ_H = 1,
    # échantillon en ν_H, n_a = 4 ; constat de #168 (fiche de calibration, § 7.8) : entretien seul, quatre décimales ;
    # annotation du 30/11/2026 (fiche de calibration, § 7.7) : pays joué sous φ = 0, ζ de 2 à 20, ζ_c à π̄ = 0.
    for th, pubs in ((0.8, ("0,983113", "0,983478")), (1.0, ("1,001931", "0,996549"))):
        for regime, pub in zip(("hausse", "baisse"), pubs):
            ajouter(f"fiches.instabilite17.a.theta{th}.{regime}", pub, "rayon", "menages",
                    f"lecture (a), θ_H = {th}, régime de {regime}, six décimales",
                    _r(lambda th=th, regime=regime: carte_menages(th, regime, "a")), ou=men)
    for regime, pub in (("hausse", "17,81"), ("baisse", "18,28")):
        ajouter(f"fiches.instabilite17.a.theta1.0.{regime}.periode", pub, "période", "menages",
                f"lecture (a), θ_H = 1, régime de {regime}, paire dominante",
                _per(lambda regime=regime: carte_menages(1.0, regime, "a")), ou=men)
    ajouter("fiches.instabilite17.frontiere_nu_H.echantillon.max", "0,984651", "rayon", "menages",
            f"plus grand rayon aux 11 points de [0,3 ; 2] en ν_H, {config_17} (`frontiere_ou_aucune`)",
            lambda: max(rayon_nu_H(x) for x in [0.3] + _points_interieurs(0.3, 2.0) + [2.0]), ou=men)
    ajouter("fiches.instabilite17.frontiere_h.echantillon.max", "0,983113", "rayon", "menages",
            f"plus grand rayon aux 11 points de [0,3 ; 1] en h, {config_17} (`frontiere_ou_aucune`)",
            lambda: max(rayon_h(x) for x in [0.3] + _points_interieurs(0.3, 1.0) + [1.0]), ou=men)
    # Annotation du 02/12/2026 de la fiche « ménages » (§ 8, #190, P458) : période à une décimale et plus grand rayon
    # de l'échantillon en h de `frontiere_m27`, lecture (a), θ_H = 1, régime de baisse (aucune frontière en h) ; h_f,
    # ν_H,f et 1,001931 sont relevés ci-dessus.
    ajouter("fiches.motifs_m27.a.theta1.0.hausse.periode", "17,8", "période", "menages",
            "lecture (a), θ_H = 1, régime de hausse, paire dominante, une décimale",
            _per(lambda: carte_menages(1.0, "hausse", "a")), ou=men)
    ajouter("fiches.motifs_m27.frontiere_h.baisse.echantillon.max", "0,996549", "rayon", "menages",
            f"plus grand rayon aux {ECHANTILLONS_INTERIEURS + 2} points de [{_virgule(BORNES_H_M27[0])} ; "
            f"{_virgule(BORNES_H_M27[1])}] en h, lecture (a), θ_H = 1, régime de baisse (`frontiere_m27`)",
            lambda: max(r for _, r in frontiere_m27(rayon_h_m27("baisse"), *BORNES_H_M27)["echantillon"]), ou=men)
    ajouter("fiches.instabilite17.a.n_a4.hausse", "0,947928", "rayon", "menages",
            "lecture (a), θ_H = 0,8, régime de hausse, n_a = 4, six décimales",
            _r(lambda: carte_menages(0.8, "hausse", "a", n_a=4)), ou=men)
    for th, regime, pub, ou in ((0.8, "hausse", "0,9833", calib), (0.8, "baisse", "0,9836", calib),
                                (1.0, "hausse", "1,0044", calib + men), (1.0, "baisse", "0,9990", calib)):
        ajouter(f"fiches.menages_inflation.a_entretien.theta{th}.{regime}", pub, "rayon", "menages",
                f"lecture (a), glissement dans le seul terme d'entretien de H4, θ_H = {th}, régime de {regime}, quatre "
                "décimales", _r(lambda th=th, regime=regime: carte_menages(th, regime, "a_entretien")), ou=ou)
    ajouter("fiches.socle.argument.phi0.pi0.02", "0,2070", "argument", "socle",
            "|arg λ| en degrés de la racine dominante (c) du pire des deux régimes, φ = 0, π̄ = 2 %",
            lambda: argument_dominant(replace(parametres_socle(0.02), phi=0.0)), ou=calib + socle_fp)
    for pi, pubs in ((0.02, ("1,000085", "0,998773")), (0.10, ("1,004515", "1,000871"))):
        for zeta, pub in zip((2.0, 20.0), pubs):
            ajouter(f"fiches.finances.rayon.phi0.pi{pi:g}.zeta{zeta:g}", pub, "rayon", "socle",
                    f"couverture φ = 0, ζ = {zeta:g}, π̄ = {pi:.0%}, pire des deux régimes, lecture (c)",
                    lambda pi=pi, zeta=zeta: rayon_phi_zeta(pi, 0.0, zeta),
                    ou=calib + socle_fp)
    ajouter("fiches.finances.rayon.phi0.pi0.1.sept_decimales", "1,0011226", "rayon", "socle",
            "couverture φ = 0, π̄ = 10 %, pire des deux régimes, lecture (c), sept décimales",
            lambda: rayon_phi(0.10, 0.0), ou=calib + socle_fp)
    ajouter("fiches.finances.doublement.phi0.pi0.1.ans", "51,5", "doublement", "socle",
            "ln 2/ln du rayon à φ = 0, π̄ = 10 %, en années (n_a tours)",
            lambda: _en_annees(doublement(rayon_phi(0.10, 0.0)), parametres_socle(0.10).n_a), ou=calib)
    return L


# --- Lignes de la spécification et recensement ------------------------------------------------

# Paragraphes où la spécification cite des rayons et des périodes de boucles conjointes : (section ou
# tableau, en-tête qui identifie la ligne du paragraphe dans le source LaTeX).
PARAGRAPHES = (
    ("sec:travail-conditions", r"\textbf{Boucle combinée production"),
    ("sec:prix-conditions", r"\textbf{Boucle prix -- stocks -- demande.}"),
    ("sec:prix-conditions", r"\textbf{Boucle salaires -- prix.}"),
    ("sec:menages-inflation", r"\item \textbf{Stabilité.}"),
    ("sec:menages-conditions", r"\textbf{Boucle conjointe.}"),
    ("sec:investissement-conditions", r"\textbf{Boucle investissement -- demande.}"),
    ("sec:banque_centrale-conditions", r"\textbf{Stabilité, mesurée en maquette}"),
    ("sec:finances_publiques-conditions", r"\textbf{Stabilité, mesurée en maquette}"),
    ("sec:finances_publiques-conditions", r"\item \emph{Pays joué (condition C62), ligne (b)}"),
    ("tab:calibration", r"$\lambda_{\mathit{ti}}$ &"),
    ("tab:instabilites", "17 & "),
    ("tab:instabilites", "18 & "),
    ("sec:changements-v3x", "11 & Ménages (décision M27)"),
    ("sec:finances_publiques-impots", r"\emph{Pays joué}"),
    ("sec:ecartees", r"\textbf{Levier visé sur le capital au prix courant}"),
    ("sec:ecartees", r"\textbf{Couverture des intérêts en curseur continu}"),
)

# Lignes des fiches comparatives où sont publiés des chiffres de la maquette : (fichier relatif à la racine, début
# exact de la ligne). Table φ de la fiche 9 (finances_publiques.md, § 7, « Réponses aux huit questions de `macro` »,
# point 2), lignes « Stabilité » et « Pays joué » de sa table J3 (valeurs d'avant T1 barrées, republiées sous (L) le
# 06/12/2026, #237), et annotations en vigueur qui citent la maquette (#116) : remesure sous la forme (L) de BC2
# (fiche de calibration, § 7.7 ; fiche 9, même point 2), constat de #168 (fiche de calibration, § 7.8) et lecture
# (a) à la table T1 (fiche « ménages », § 3.C-10, point 3, et § 8, dont l'annotation du 02/12/2026 de #190), variantes
# écartées de F à la table T1 (fiche « investissement », § 3.N, #280). Une ligne de fiche qui cite la maquette
# (`lignes_citant_la_maquette`) est relevée ici ou déclarée hors relevé (`FICHES_HORS_RELEVE`).
LIGNES_FICHES = (
    ("docs/blocs/finances_publiques.md", "     | π̄ = 2 % : rayon |"),
    ("docs/blocs/finances_publiques.md", "     | π̄ = 10 % : rayon |"),
    ("docs/blocs/finances_publiques.md", "     > *Annotation du 30/11/2026 (#131, P415, P433 ;"),
    ("docs/blocs/finances_publiques.md", "| J3 | Stabilité (critère 8 ; C36 (i))"),
    ("docs/blocs/finances_publiques.md", "| J3 | Pays joué (C62)"),
    ("docs/blocs/calibration.md", "> *Annotation du 30/11/2026 (#131, P415, P433, P437 ;"),
    # Citation de #168 : à toute recalibration, la ligne passe dans `FICHES_HORS_RELEVE`, motif : citation de #168
    # (fermée), valeurs à T1.
    ("docs/blocs/calibration.md", "> **Constat** (`docs/blocs/calibration.md`, § 6.6 et § 7.8 ;"),
    ("docs/blocs/calibration.md", "- **Test zéro à φ = 1** (demandé par `monnaie`"),
    ("docs/blocs/menages.md", "  *Annotation du 27/11/2026 (#168, P269 ;"),
    ("docs/blocs/menages.md", "  *Annotation du 27/11/2026 (#168, P268, P276, P269 ;"),
    ("docs/blocs/menages.md", "  *Annotation du 02/12/2026 (#190, P458 ; motif tenu"),
    ("docs/blocs/investissement.md", "  *Annotation du 23/12/2026 (#280, P617, P636 ;"),
)

# Une ligne de fiche cite la maquette si elle la nomme : l'outil, son issue (#65) ou « maquette conjointe » (#116,
# lecture (a) du critère, décision du mainteneur du 01/12/2026). S'y ajoutent les lignes en vigueur qui portent des
# chiffres de #65 sans la nommer, repérées par `macro` et `audit` (`LIGNES_SANS_NOM`).
CITE_LA_MAQUETTE = re.compile(r"maquette_conjointe|maquette conjointe|#65\b")
FICHES = RACINE / "docs" / "blocs"
LIGNES_SANS_NOM = (
    ("docs/blocs/finances_publiques.md", "| J3 | Stabilité (critère 8 ; C36 (i))"),
    ("docs/blocs/finances_publiques.md", "| J3 | Pays joué (C62)"),
    ("docs/blocs/calibration.md", "- maquette, φ = 0, ζ = 8 : ~~1,000035 (A"),
    ("docs/blocs/calibration.md", "- **Stationnarité** (`test_stationnarite_du_socle_complet`)"),
    ("docs/blocs/calibration.md", "- **Test zéro à φ = 1** (demandé par `monnaie`"),
    ("docs/blocs/calibration.md", "Une seule traversée de 1 en φ sur 21 points, à chaque cas. E"),
)

# Lignes de fiche qui citent la maquette sans être relevées (`LIGNES_FICHES`) : clé (fichier, début exact de la
# ligne), (motif, nombres décimaux de la ligne hors valeur barrée, figés : une ligne modifiée se réexamine). Chaque
# nombre de la ligne est hors relevé ; un motif qui renvoie à un chiffre en vigueur nomme son identifiant au relevé.
_HISTORIQUE_65 = ("annotation du 15/10/2026 (#65) : valeurs de la maquette à la calibration indicative, avant la "
                  "table T1 (M34) et la forme (L) de BC2 ; historiques, republiées depuis par la spécification")
_ENTREES = "nombres d'entrée ou de critère (facteurs ×0,5 et ×2, θ_H, coefficients, durées), aucun chiffre de la maquette"
_SONDES = "en-tête d'instruction : entrées des sondes (μ̄, ζ, ϑ, ν_H, λ_H, λ_w), aucun chiffre de la maquette"
FICHES_HORS_RELEVE: dict[tuple[str, str], tuple[str, tuple[str, ...]]] = {
    ("docs/blocs/banque.md", "| 9 | Aucune vitesse ne détermine l'état"):
        (_ENTREES,
         ("0,5", "0,5", "54,8")),
    ("docs/blocs/banque_centrale.md", "| 7 | Aucune vitesse ne détermine l'état"):
        (_ENTREES,
         ("0,5", "54,8")),
    ("docs/blocs/banque_centrale.md", "| 11 | Stabilité de la boucle conjointe "):
        (_ENTREES,
         ("0,5", "0,8", "0,5")),
    ("docs/blocs/banque_centrale.md", "*Annotation du 15/10/2026 (#65, #107 ; d"):
        (_HISTORIQUE_65 + " (marge conjointe en vigueur : `socle.marge_conjointe.facteur.hausse`)",
         ("0,5", "1,7135", "1,9921")),
    ("docs/blocs/banque_centrale.md", "*Annotation du 15/10/2026 (#65 ; visa du"):
        (_HISTORIQUE_65 + " (en vigueur : `socle.rayon.pi*.hausse`, `socle.grille.pire`) ; 1/Γ̄ à 2 %, "
         "0,996705, inchangé, est relevé (`socle.inv_gamma.pi0.02`)",
         ("0,997390", "0,997118", "0,997045", "0,998732", "0,996922", "0,996234", "0,996234", "0,996705")),
    ("docs/blocs/calibration.md", "*Instruite par `macro` (expert pilote) le 16/11/2026, rang 1 de la branche « "
                                  "calibration » (PR #162, tête `708"):
        (_SONDES,
         ("0,60",)),
    ("docs/blocs/calibration.md", "| Rayon de la maquette conjointe, φ = 0,"):
        ("tableau de l'instruction du 16/11/2026, mesuré avant la table T1 (M34) et la forme (L) de BC2 ; historique "
         "(en vigueur : `c62.rayon.phi0.pi0`, `finances.rayon.phi0.pi0.02`, `finances.rayon.phi0.pi0.1`)",
         ("0,997894", "1,001818", "1,011036", "0,998235", "1,000035", "1,009661")),
    ("docs/blocs/calibration.md", "*Instruite par `macro` (expert pilote) le 16/11/2026, s"):
        (_SONDES,
         ("0,60",)),
    ("docs/blocs/calibration.md", "> Ce sont des valeurs de la maquette con"):
        ("mesures du moteur (identification de la racine dominante), non de la maquette",
         ("1,0000351", "1,0096608", "0,9999998")),
    ("docs/blocs/calibration.md", "*Instruite par `macro` (expert pilote) le 16/11/2026, rang 1 de la branche « "
                                  "calibration » (PR #162)"):
        (_SONDES,
         ("0,60", "0,15", "1,1")),
    ("docs/blocs/calibration.md", "- **`c62H.py`**, **`zc2.py`**, **`phiH.p"):
        (_SONDES,
         ("0,5",)),
    ("docs/blocs/calibration.md", "> **Constat** (instruction de #45, 16/11"):
        ("constat de #45 (16/11/2026) : lecture (a) à la calibration indicative et à λ_w balayé hors de la table T1 ; "
         "historique (en vigueur : constat de #168, relevé ; `instabilite17.a.theta*`)",
         ("1,0275", "1,0029", "1,0561", "1,0580", "0,586", "0,604", "0,18", "0,9867", "0,9871", "0,9940", "0,9887",
          "0,284", "0,985", "0,985", "1,0046", "0,998", "0,3")),
    ("docs/blocs/calibration.md", "- maquette, φ = 0, ζ = 8 : ~~1,000035 (A"):
        ("variantes de table de l'instruction (A, P, N), aucune n'étant la table en vigueur : valeurs sous la "
         "forme (A) de BC2 barrées, republiées sous (L) le 06/12/2026 (#237), hors relevé (table en vigueur, T1 sous "
         "(L) : `finances.rayon.phi0.pi0.02`) ; 7,7369 : `c62.zeta_bascule.pi0.02` avant #340, à quatre décimales "
         "(publié 7,74 alors, 4,35 depuis) ; les autres, calculs ponctuels sans identifiant ; 0,18 : entrée λ_w",
         ("0,999985", "1,000401", "1,000987", "1,000423", "0,18", "7,7369", "14,5288")),
    ("docs/blocs/calibration.md", "*Préparé par `macro` (expert pilote) le "):
        (_SONDES,
         ("0,60", "0,15", "1,1", "0,4", "0,18")),
    ("docs/blocs/calibration.md", "> Valeurs de la maquette conjointe. Le m"):
        ("mesures du moteur sous la forme (A) de BC2 (l'annotation du 30/11/2026, relevée, le dit) ; 7,74 : ζ de bascule "
         "de la maquette à ϑ = 0,10, ν_H = 1, λ_w = 1, avant #340 (en vigueur : `c62.zeta_bascule.pi0.02`, relevé dans "
         "la spécification), republié le 06/12/2026 (#237) en remplacement de 8,76 (forme (A) de BC2), barré",
         ("1,0008906", "0,084", "1,0082205", "0,10", "7,74")),
    ("docs/blocs/calibration.md", "- **Stationnarité** (`test_stationnarite_du_socle_complet`)"):
        ("demi-vie à λ_w = 0,18, valeurs (A) barrées et republiées sous (L) le 07/12/2026 (#237) : arrivée 232,7 "
         "tours, publiée 233 avant #340 (en vigueur : `socle.demi_vie.pi0.02`) ; départ 231,0 (λ_w = 1, table T1 sous (L)), hors relevé ; "
         "0,18 : entrée λ_w",
         ("0,18", "231,0", "232,7")),
    ("docs/blocs/calibration.md", "Une seule traversée de 1 en φ sur 21 points, à chaque cas. E"):
        ("enveloppe sur 720 tours sous φ = 0 à 2 % : ×2,01 = 1,000969^720, avant #340 (T1 sous (L) ; "
         "rayon en vigueur, sous 1 : `finances.rayon.phi0.pi0.02`), la puissance hors relevé ; ×1,42 : table T0, sous la forme (A) de BC2",
         ("2,01", "1,000969", "1,42")),
    ("docs/blocs/finances_publiques.md", "| 6 | Fermeture du niveau d'activité (#4"):
        (_ENTREES,
         ("0,5",)),
    ("docs/blocs/finances_publiques.md", "| 7 | Aucune vitesse d'ajustement ne dét"):
        (_ENTREES,
         ("0,3", "0,20", "0,5", "54,8")),
    ("docs/blocs/finances_publiques.md", "| 9 | Charge d'intérêts : C23, C37 et C3"):
        (_ENTREES,
         ("0,5",)),
    ("docs/blocs/finances_publiques.md", "| 14 | Grandeurs lues par les blocs 5 et"):
        (_ENTREES,
         ("0,8",)),
    ("docs/blocs/finances_publiques.md", "   > *Annotation du 15/10/2026 (#65, rem"):
        (_HISTORIQUE_65 + " (en vigueur : `socle.rayon.pi*.hausse`, `finances.phi_star.pi*`, "
         "`finances.rayon.phi0.pi*`)",
         ("0,997390", "0,997118", "0,997045", "0,174", "0,650", "1,001818", "1,011036")),
    ("docs/blocs/finances_publiques.md", "     - *Annotation du 15/10/2026 (#65).*"):
        (_HISTORIQUE_65 + " (en vigueur : `socle.grille.pire`) ; 1/Γ̄ à 2 %, 0,996705, inchangé, est relevé "
         "(`socle.inv_gamma.pi0.02`)",
         ("0,998732", "0,5", "0,998437", "0,5", "0,998802", "0,996922", "0,996234", "0,996234", "0,996705")),
    ("docs/blocs/finances_publiques.md", "*Annotation du 15/10/2026 (#65).* Ligne "):
        (_HISTORIQUE_65 + " (en vigueur : `socle.rayon.pi0.02.hausse`, `socle.grille.pire`)",
         ("0,997118", "0,998732")),
    ("docs/blocs/finances_publiques.md", "    - *Annotation du 15/10/2026 (#65 ; v"):
        (_HISTORIQUE_65 + " (en vigueur : `socle.rayon.pi*.hausse`, `socle.grille.pire`)",
         ("0,997390", "0,997118", "0,997045", "0,998732")),
    ("docs/blocs/finances_publiques.md", "    - *Annotation du 15/10/2026 (#65).* "):
        (_HISTORIQUE_65 + " (en vigueur : `finances.phi_star.pi*`)",
         ("0,174", "0,650", "0,1305", "0,4871")),
    ("docs/blocs/finances_publiques.md", "    > *Annotation du 05/10/2026 (`macro`"):
        ("chiffres de la maquette de `jeu` (05/10/2026), antérieure à l'outil de #65, non remesurés",
         ("0,43", "0,39")),
    ("docs/blocs/finances_publiques.md", "     > *Annotation du 17/11/2026 (M34, #55, #"):
        ("annotation du 17/11/2026 : valeurs sous la forme (A) de BC2, historiques (en vigueur : annotation du "
         "30/11/2026, relevée ; `finances.rayon.phi*.pi*`, `finances.phi_star.pi*`)",
         ("0,1", "0,25", "0,5", "1,000891", "1,000585", "1,000115", "0,999293", "0,997460", "1,008216", "1,007014",
          "1,005077", "1,000784", "0,997414", "0,5", "0,25", "0,286", "0,632")),
    ("docs/blocs/finances_publiques.md", "   - *Annotation du 15/10/2026 (#65, rem"):
        (_HISTORIQUE_65 + " (en vigueur : `finances.rayon.phi*.pi*`)",
         ("0,1", "0,25", "0,5", "1,001818", "1,000927", "0,999364", "0,998471", "0,997118", "1,011036", "1,009342",
          "1,006885", "1,002898", "0,997045", "0,5")),
    ("docs/blocs/finances_publiques.md", "    - *Annotation du 15/10/2026 (#65 ; c"):
        (_HISTORIQUE_65 + " (en vigueur : `socle.rayon.pi*.hausse`, `finances.phi_star.pi*`)",
         ("0,997390", "0,997118", "0,997045", "0,174", "0,650")),
    ("docs/blocs/finances_publiques.md", "*Annotation du 15/10/2026 (#65, #107 ; d"):
        (_HISTORIQUE_65 + " (en vigueur : `socle.rayon.pi0.02.hausse`, `socle.grille.pire`, "
         "`finances.phi_star.pi*`)",
         ("0,997118", "0,998732", "0,174", "0,650")),
    ("docs/blocs/investissement.md", "  *Annotation du 15/10/2026 (#66, #65 ; "):
        (_HISTORIQUE_65 + " (en vigueur : annotation du 23/12/2026, relevée ; `instabilite18.*`)",
         ("2,6", "0,04", "0,997100", "0,9971", "1,0511", "1,0522", "1,0530", "1,0528", "1,0538", "1,494670", "1,4991",
          "1,492882", "1,4925", "3,8", "0,997896", "0,9980", "0,997975", "1,0032", "1,0041", "0,9971", "0,9980",
          "1,07", "1,16")),
    ("docs/blocs/investissement.md", "- **Contrôle de la forme fermée** : Div/"):
        ("forme fermée et maquette conjointe de la fiche (J1), antérieure à l'outil de #65",
         ("0,06262", "0,0626", "3,02", "0,06252")),
    ("docs/blocs/investissement.md", "   - Effet net sur la demande à l'impact"):
        ("calcul à la main sur la maquette conjointe de la fiche (J1), antérieure à l'outil de #65",
         ("0,085", "0,193", "0,4")),
    ("docs/blocs/menages.md", "  *Annotation du 04/10/2026 (validation "):
        ("annotation du 04/10/2026, antérieure à l'outil de #65, à la calibration indicative ; 1,0415 est relevé "
         "comme valeur d'origine (`instabilite17.a.n_a4.hausse`)",
         ("1,09", "1,0415")),
    ("docs/blocs/menages.md", "  *Annotation du 15/10/2026 (#65, remesu"):
        (_HISTORIQUE_65 + " (en vigueur : annotation du 27/11/2026, relevée ; "
         "`fiches.instabilite17.a.theta*`)",
         ("0,8", "1,0907", "1,0726", "1,0415", "1,0349", "1,0304", "1,0058", "0,8", "1,0591", "1,0610")),
}

# Nombres recensés dans ces paragraphes qui ne sont ni un rayon, ni une période, ni une demi-vie, ni une
# frontière de boucle conjointe : valeurs d'entrée de la maquette, autres grandeurs (trajectoires simulées,
# gains statiques, formes fermées), hors objet de #65. Clé : (section ou tableau, nombre tel que recensé).
_ENTREE_M = "entrée de la maquette : propension m"
EXCLUS: dict[tuple[str, str], str] = {
    ("sec:travail-conditions", "0,5"): _ENTREE_M,
    ("sec:travail-conditions", "0,6"): _ENTREE_M,
    ("sec:travail-conditions", "0,7"): _ENTREE_M,
    ("sec:travail-conditions", "0,8"): _ENTREE_M,
    ("sec:travail-conditions", "96"): "borne de la bande de périodes exigée (critère), non une mesure",
    ("sec:prix-conditions", "0,5"): _ENTREE_M,
    ("sec:prix-conditions", "0,6"): _ENTREE_M,
    ("sec:prix-conditions", "0,7"): _ENTREE_M,
    ("sec:prix-conditions", "0,8"): _ENTREE_M,
    ("sec:prix-conditions", "96"): "borne de la bande de périodes exigée (critère), non une mesure",
    ("sec:prix-conditions", "1,7"): "écart de la période relevée à m = 0,6 à la borne de 96 tours (96 − 94,3)",
    ("sec:menages-inflation", "1,04"): "effet d'un point de glissement sur le budget, non une valeur propre",
    ("sec:menages-inflation", "0,8"): "entrée de la maquette : θ_H (domaine de C26, `THETAS_M27`)",
    ("sec:menages-conditions", "0,8"): "entrée de la maquette : θ_H",
    ("sec:menages-conditions", "0,498"): "part d'une vente imprévue versée aux ménages, non remesurée ici (fiche 9)",
    ("sec:investissement-conditions", "1,4"): "entrée de la maquette : σ = 1,4/12 an",
    ("sec:investissement-conditions", "0,6"): _ENTREE_M,
    ("sec:investissement-conditions", "0,7"): _ENTREE_M,
    ("sec:investissement-conditions", "0,8"): _ENTREE_M,
    ("sec:investissement-conditions", "0,1396"): "gain de basse fréquence, forme fermée, non une valeur propre",
    ("sec:investissement-conditions", "0,834"): "trajectoire simulée du taux d'utilisation, non une valeur propre",
    ("sec:investissement-conditions", "0,836"): "trajectoire simulée du taux d'utilisation, non une valeur propre",
    ("sec:investissement-conditions", "0,788"): "trajectoire simulée du taux d'utilisation, non une valeur propre",
    ("sec:investissement-conditions", "0,7985"): "trajectoire simulée du taux d'utilisation, non une valeur propre",
    ("sec:investissement-conditions", "0,861"): "part de la production versée aux ménages, cas à la main",
    ("sec:banque_centrale-conditions", "0,5"): "constante ln 0,5 de la demi-vie ; entrée : facteur commun 0,5",
    ("sec:banque_centrale-conditions", "33,44"): "r̂* − r̄ à l'arrivée sur le moteur, en pb, ζ = 8, θ_G × 1,01 (#88)",
    ("sec:banque_centrale-conditions", "57,43"): "r̂* − r̄ à l'arrivée sur le moteur, en pb, ζ = 4, θ_G × 1,01 (#88)",
    ("sec:banque_centrale-conditions", "1,01"): "entrée : part de la dépense visée multipliée par 1,01",
    ("sec:banque_centrale-conditions", "1,15"): "entrée : ν_G retenu",
    ("sec:banque_centrale-conditions", "0,666"): "gain statique G₀ de la demande au taux réel, forme fermée, T1 (#267)",
    ("sec:banque_centrale-conditions", "0,653"): "gain statique G₀ par point de i_CB, forme fermée, T1 (#267)",
    ("sec:banque_centrale-conditions", "0,1526"): "écart du glissement à la cible au tour 60, moteur, θ_G × 1,01 (#111)",
    ("sec:banque_centrale-conditions", "0,0897"): "écart du glissement à la cible au tour 120, moteur, θ_G × 1,01 (#111)",
    ("sec:banque_centrale-conditions", "1,90"): "marge conjointe, régime de hausse, sous 1,9055 et point stable du moteur",
    ("sec:banque_centrale-conditions", "2,035"): "marge conjointe, régime de baisse, sous 2,0379 et point stable du moteur",
    ("sec:banque_centrale-conditions", "2,0379"): "marge conjointe de la maquette, régime de baisse ; contrôlée par les tests",
    ("sec:banque_centrale-conditions", "2,9"): "marge publiée avant #340, borne du domaine de a_π",
    ("sec:finances_publiques-conditions", "33,44"): "r̂* − r̄ à l'arrivée sur le moteur, en pb, ζ = 8, θ_G × 1,01 (#88)",
    ("sec:finances_publiques-conditions", "57,43"): "r̂* − r̄ à l'arrivée sur le moteur, en pb, ζ = 4, θ_G × 1,01 (#88)",
    ("sec:finances_publiques-conditions", "1,01"): "entrée : part de la dépense visée multipliée par 1,01",
    ("sec:finances_publiques-conditions", "1,15"): "entrée : ν_G retenu",
    ("sec:finances_publiques-conditions", "0,666"): "gain statique G₀ de la demande au taux réel, forme fermée, T1 (#267)",
    ("sec:finances_publiques-conditions", "2,0"): "écart relatif de r̂* à la forme fermée au tour 5 500 (2,0e−8), moteur (#88, #111)",
    ("sec:finances_publiques-conditions", "1,0618"): "palier du glissement sous un taux tenu, E-8b, moteur (#111)",
    ("sec:finances_publiques-conditions", "0,5232"): "glissement sous un taux tenu au tour 120, moteur (#111)",
    ("sec:finances_publiques-conditions", "1,0511"): "glissement sous un taux tenu au tour 2 400, moteur (#111)",
    ("sec:finances_publiques-conditions", "1,10"): "glissement sous un taux tenu au tour 12, moteur (#111)",
    ("sec:finances_publiques-conditions", "1,90"): "marge conjointe, régime de hausse, sous 1,9055",
    ("tab:calibration", "0,02"): "entrée : λ_ti indicative",
    ("tab:calibration", "0,6"): _ENTREE_M,
    ("tab:calibration", "0,7"): _ENTREE_M,
    ("tab:calibration", "0,8"): _ENTREE_M,
    ("tab:instabilites", "0,4"): "entrée : λ_H",
    ("sec:ecartees", "0,02"): "entrée : λ_ti de la table",
    ("sec:ecartees", "0,04"): "entrée : λ_ti ×2",
    ("sec:ecartees", "0,18"): "entrée : λ_w de la table",
    ("sec:ecartees", "0,60"): "plus grand seuil en λ_w sous la règle de taux, à l'intérieur de la plage relevée",
    ("sec:ecartees", "0,66"): "plus petit seuil en λ_w à taux exogène, à l'intérieur de la plage relevée",
    ("sec:ecartees", "0,10"): "seuil en λ_H sous la règle de taux, régime de baisse, encadré par `test_instabilite_18_seuils`",
    ("sec:ecartees", "0,11"): "seuil en λ_H sous la règle de taux, régime de baisse, encadré par `test_instabilite_18_seuils`",
    ("sec:ecartees", "1,1"): "plus grand écart de rayon au socle entre le levier et F (1,1e−3), non une valeur propre",
    ("sec:ecartees", "1,0004"): "plus grand rayon du levier sous la règle de taux avant #340",
    ("sec:ecartees", "3,4"): "plus grand écart entre les deux écritures des variantes de F (3,4e−9), non une valeur "
                             "propre ; borné par `tests/unitaires/test_concordance_maquettes.py`",
    ("sec:finances_publiques-impots", "0,1280133"): "T^cou/PIB à l'arrivée sur le moteur, en %, ζ = 8, θ_G × 1,01 (#88)",
    ("sec:finances_publiques-impots", "0,2209696"): "T^cou/PIB à l'arrivée sur le moteur, en %, ζ = 4, θ_G × 1,01 (#88)",
    ("sec:finances_publiques-impots", "0,25"): "φ* à 10 %, arrondi de 0,246 (`finances.phi_star.pi0.1`)",
    ("sec:finances_publiques-impots", "622"): "demi-vie de l'enveloppe à 2 %, φ = 0, arrondi de ln 0,5/ln du rayon",
    ("sec:finances_publiques-impots", "1,000698"): "rayon du critère 15, φ = 0, dette élevée par l'épargne (`outils/critere_15.py`)",
    ("sec:finances_publiques-impots", "1,004397"): "rayon du critère 15, φ = 0, dette élevée par un crédit faible (`outils/critere_15.py`)",
    ("sec:finances_publiques-impots", "1,01"): "entrée : part de la dépense visée multipliée par 1,01",
    ("sec:finances_publiques-impots", "1,15"): "entrée : ν_G retenu",
    ("sec:finances_publiques-impots", "0,5"): "entrée : couverture φ = 0,5",
    ("sec:finances_publiques-impots", "0,1"): "pas du balayage de la fonction de fermeture, en point",
    # Pays joué, C62 ligne (b) (#116) : mesures du moteur et entrées.
    # Mesures du moteur à λ_e = 2,5 (M38, #258 ; publiées par `tests/invariants/test_socle_complet.py`), republiées
    # avec les chiffres de la maquette ; celles à λ_e = 2,7, 0,30 et 0,2 sont barrées.
    ("sec:finances_publiques-conditions", "0,9988870"): "mesure du moteur en régime linéaire, non de la maquette",
    ("sec:finances_publiques-conditions", "8,9"): "résidu relatif de l'identification sur le moteur (8,9e−8)",
    ("sec:finances_publiques-conditions", "622"): "demi-vie de l'enveloppe à 2 %, φ = 0, arrondi de ln 0,5/ln du rayon",
    ("sec:finances_publiques-conditions", "0,2069"): "argument en degrés, mesure du moteur en régime linéaire à 2 %, non de la maquette",
    ("sec:finances_publiques-conditions", "0,0808"): "argument en degrés, mesure du moteur en régime linéaire à 10 %, non de la maquette",
    ("sec:finances_publiques-conditions", "1740"): "période, mesure du moteur en régime linéaire à 2 %, non de la maquette",
    ("sec:finances_publiques-conditions", "4454"): "période, mesure du moteur en régime linéaire à 10 %, non de la maquette",
    ("sec:finances_publiques-conditions", "4455"): "période de la maquette à 10 %, φ = 0, calcul direct (360° / `argument_dominant`)",
    ("sec:finances_publiques-conditions", "0,998620"): "rayon à ζ = 4, 2 %, φ = 0, calcul direct (`rayon_phi_zeta`)",
    ("sec:finances_publiques-conditions", "4,8"): "résidu relatif de l'identification sur le moteur (4,8e−10)",
    ("sec:finances_publiques-conditions", "3,05"): "maximum de |Δi_CB| sur le moteur, choc de 1 % (3,05e−4)",
    ("sec:finances_publiques-conditions", "1,88"): "maximum de |Δi_CB| sur le moteur, choc de 1 % (1,88e−4)",
    ("sec:finances_publiques-conditions", "1,93"): "maximum de |Δi_CB| sur le moteur, choc de 1 % (1,93e−3)",
    ("sec:finances_publiques-conditions", "3,74"): "maximum de |Δi_CB| sur le moteur, choc de 1 % (3,74e−3)",
    # Lignes de fiches de `LIGNES_FICHES` (#116) : clé (fichier, nombre).
    ("docs/blocs/finances_publiques.md", "0,1"): "entrée : couverture φ",
    ("docs/blocs/finances_publiques.md", "0,25"): "entrée : couverture φ",
    ("docs/blocs/finances_publiques.md", "0,5"): "entrée : couverture φ",
    ("docs/blocs/finances_publiques.md", "0,320"): "gain statique G₀ de la demande au taux réel, forme fermée, T1 (#267)",
    ("docs/blocs/finances_publiques.md", "0,314"): "gain statique G₀ par point de i_CB, forme fermée, T1 (#267)",
    ("docs/blocs/calibration.md", "0,9988870"): "mesure du moteur en régime linéaire (forme (L), λ_e = 2,5), non de "
                                                "la maquette",
    ("docs/blocs/calibration.md", "0,2069"): "argument en degrés, mesure du moteur en régime linéaire à 2 %, non de la maquette",
    ("docs/blocs/investissement.md", "0,10"): "seuil en λ_H sous la règle de taux, régime de baisse, encadré par `test_instabilite_18_seuils`",
    ("docs/blocs/investissement.md", "0,11"): "seuil en λ_H sous la règle de taux, régime de baisse, encadré par `test_instabilite_18_seuils`",
    ("docs/blocs/calibration.md", "1,0008907"): "mesure du moteur sous la forme (A) de BC2, non de la maquette",
    ("docs/blocs/calibration.md", "1,0082166"): "mesure du moteur sous la forme (A) de BC2, non de la maquette",
    ("docs/blocs/calibration.md", "1,0008906"): "mesure du moteur sous la forme (A) (corroboration), non de la maquette",
    ("docs/blocs/calibration.md", "1,0082205"): "mesure du moteur sous la forme (A) (corroboration), non de la maquette",
    ("docs/blocs/calibration.md", "1,0275"): "lecture (a) à la calibration indicative (μ̄ = 0,25, λ_w = 1), citée "
                                             "comme telle par le constat de #168",
    ("docs/blocs/calibration.md", "1,0029"): "lecture (a) à la calibration indicative, citée comme telle",
    ("docs/blocs/calibration.md", "1,0561"): "lecture (a) à la calibration indicative, citée comme telle",
    ("docs/blocs/calibration.md", "1,0580"): "lecture (a) à la calibration indicative, citée comme telle",
    ("docs/blocs/calibration.md", "0,586"): "frontière en ν_H à la calibration indicative, disparue à la table T1 "
                                            "(sans objet au relevé : `instabilite17.frontiere_nu_H`)",
    # 0,604, frontière en h à la calibration indicative disparue à la table T1 (sans objet au relevé :
    # `instabilite17.frontiere_h`), a la même valeur publiée que φ* à 10 % (`finances.phi_star.pi0.1`, λ_e = 2,5,
    # M38, comme à 2,7, #163), relevé dans cette fiche : la clé (fiche, nombre) ne peut ni l'exclure ni l'en
    # distinguer. Il est exclu sur sa seule ligne (`EXCLUS_LIGNES`), et φ* ne se lit plus que là où il est écrit
    # (0,483 depuis #340).
    ("docs/blocs/calibration.md", "0,924"): "μ̄ seul changé depuis la calibration indicative : variante que la "
                                            "maquette ne publie pas (sonde du constat de #168)",
    ("docs/blocs/calibration.md", "0,930"): "μ̄ seul changé depuis la calibration indicative : variante que la "
                                            "maquette ne publie pas (sonde du constat de #168)",
    ("docs/blocs/calibration.md", "0,8"): "entrée : θ_H",
    ("docs/blocs/calibration.md", "0,25"): "entrée : μ̄ de la calibration indicative",
    ("docs/blocs/calibration.md", "0,60"): "entrée : μ̄ de la table T1",
    ("docs/blocs/calibration.md", "1,1"): "entrée : ν_H de la table T1",
    ("docs/blocs/calibration.md", "0,18"): "entrée : λ_w de la table T1",
    ("docs/blocs/calibration.md", "0,3"): "entrée : borne de l'intervalle balayé en ν_H et h",
    ("docs/blocs/menages.md", "0,60"): "entrée : μ̄ de la table T1",
    ("docs/blocs/menages.md", "0,15"): "entrée : ϑ de la table T1",
    ("docs/blocs/menages.md", "1,1"): "entrée : ν_H de la table T1",
    ("docs/blocs/menages.md", "0,18"): "entrée : λ_w de la table T1",
    ("docs/blocs/menages.md", "0,8"): "entrée : θ_H",
    ("docs/blocs/menages.md", "0,25"): "entrée : μ̄ de la calibration indicative",
    ("docs/blocs/menages.md", "0,3"): "entrée : borne de l'intervalle balayé en ν_H et h",
    ("docs/blocs/menages.md", "0,586"): "frontière en ν_H de la calibration indicative, citée comme disparue (sans "
                                        "objet au relevé : `instabilite17.frontiere_nu_H`)",
    ("docs/blocs/menages.md", "0,604"): "frontière en h de la calibration indicative, citée comme disparue (sans objet "
                                        "au relevé : `instabilite17.frontiere_h`)",
    ("docs/blocs/investissement.md", "0,754"): "borne du domaine en ν_H (dette publique brute nulle, P636), non une "
                                               "frontière de stabilité ; contrôlée par les tests",
    ("docs/blocs/investissement.md", "1,1"): "entrée : ν_H de la table T1",
    ("docs/blocs/investissement.md", "0,99887"): "majorant du rayon du levier sur ν_H ∈ [0,754 ; 1,1], arrondi par "
                                                 "excès ; contrôlé par les tests",
}

# Nombres exclus sur une seule ligne de fiche, quand la clé (fichier, nombre) d'`EXCLUS` ne suffit pas : le même nombre
# est relevé dans la fiche pour une autre grandeur, ou l'a été et peut le redevenir. Clé : (fichier, début exact de la
# ligne, nombre) ; chaque occurrence hors valeur barrée est blanchie dans `recenser_fiches` et `lignes_du_motif_fiches`
# (`sans_exclus_localises`), et ne couvre donc aucun chiffre du relevé.
EXCLUS_LIGNES: dict[tuple[str, str, str], str] = {
    ("docs/blocs/calibration.md", "> **Constat** (`docs/blocs/calibration.md`, § 6.6 et § 7.8 ;", "0,604"):
        "frontière en h de la calibration indicative, citée comme disparue (sans objet au relevé : "
        "`instabilite17.frontiere_h`)",
}


def lire_spec() -> list[str]:
    return SPEC.read_text(encoding="utf-8").splitlines()


BARRE = "\\barre{"


def sans_barres(ligne: str) -> str:
    """Ligne dont chaque valeur barrée, `\\barre{…}` (CONVENTIONS.md, § 3 et § 4.3), est remplacée par des blancs.

    Une valeur barrée a été remplacée par une remesure : elle n'est plus un chiffre publié, ni recensée ni
    cherchée. Les accolades sont appariées (`\\barre{$-20{,}63$}`) ; une accolade échappée (`\\{`, `\\}`) ne
    compte pas. Un seul parcours de la ligne, de gauche à droite. Un `\\barre{` non refermé est une erreur.
    """
    morceaux, i = [], 0
    while (j := ligne.find(BARRE, i)) >= 0:
        k, profondeur = j + len(BARRE), 1
        while k < len(ligne) and profondeur:
            if ligne[k] == "\\":
                k += 2
                continue
            profondeur += {"{": 1, "}": -1}.get(ligne[k], 0)
            k += 1
        if profondeur:
            raise ValueError(f"\\barre non refermé à la colonne {j + 1} : {ligne[j:j + 40]!r}")
        morceaux += [ligne[i:j], " " * (k - j)]
        i = k
    return "".join(morceaux) + ligne[i:]


def bornes_section(lignes: list[str], label: str) -> tuple[int, int]:
    """Lignes (indices 0) de la section ou du tableau `label`, lues dans le corps seul : un chiffre en vigueur ne se
    lit pas dans le journal des mesures (#319), sauf la table « Ce qui change », qui en fait partie et porte des
    chiffres relevés (`sec:changements-v3x`).

    Un tableau long va de son label (dans sa légende, en tête) à sa fin ; une section, de son titre à la
    section suivante de même niveau ou de niveau supérieur.
    Un label absent est une erreur.
    """
    if label != "sec:changements-v3x":
        lignes = jm.lignes_du_corps(lignes)
    debut = next((i for i, l in enumerate(lignes) if f"\\label{{{label}}}" in l), None)
    if debut is None:
        raise LookupError(f"label introuvable : {label}")
    if label.startswith("tab:"):
        fin = next(i for i in range(debut, len(lignes)) if "\\end{longtable}" in lignes[i])
        return debut, fin + 1
    titre = next(i for i in range(debut, -1, -1) if re.match(r"\\(sub)*section", lignes[i]))
    niveau = re.match(r"\\((?:sub)*)section", lignes[titre]).group(1).count("sub")
    fin_motif = re.compile(r"^\\(?:sub){0,%d}section" % niveau)
    fin = next((i for i in range(debut + 1, len(lignes)) if fin_motif.match(lignes[i])), len(lignes))
    return debut, fin


def lignes_paragraphes(lignes: list[str]) -> list[tuple[str, int]]:
    """(section, numéro de ligne, base 1) de chaque paragraphe de `PARAGRAPHES`, trouvé une seule fois."""
    sortie = []
    for label, entete in PARAGRAPHES:
        debut, fin = bornes_section(lignes, label)
        trouve = [i for i in range(debut, fin) if entete in lignes[i]]
        if label.startswith("tab:instabilites"):
            trouve = [i for i in trouve if lignes[i].startswith(entete)]
        if len(trouve) != 1:
            raise LookupError(f"paragraphe introuvable ou non unique : {label}, {entete!r} "
                              f"({[i + 1 for i in trouve]})")
        sortie.append((label, trouve[0] + 1))
    return sortie


def recenser(lignes: list[str]) -> list[tuple[str, int, str]]:
    """Nombres décimaux et périodes en tours des paragraphes de `PARAGRAPHES` : (section, ligne, nombre).

    Les valeurs barrées ne sont pas recensées (`sans_barres`).
    """
    sortie = []
    for label, num in lignes_paragraphes(lignes):
        texte = sans_barres(lignes[num - 1])
        for m in re.finditer(r"\d+(?:\{,\}|,)\d+", texte):
            sortie.append((label, num, m.group(0).replace("{,}", ",")))
        # Période en tours ; séparateur des milliers « \, » (3\,617 tours, recensé 3617).
        for m in re.finditer(r"(\d+(?:\\,\d{3})*(?:\{,\}|,)?\d*)(?:\s|~|\\,)+tours", texte):
            sortie.append((label, num, m.group(1).replace("{,}", ",").replace("\\,", "")))
    vus = set()
    return [x for x in sortie if not (x in vus or vus.add(x))]


def sans_barres_md(ligne: str) -> str:
    """Ligne de fiche dont chaque valeur barrée, `~~…~~` (Markdown), est remplacée par des blancs, comme
    `sans_barres` dans la spécification ; un `~~` non refermé est une erreur."""
    propre = re.sub(r"~~.*?~~", lambda m: " " * len(m.group(0)), ligne)
    if "~~" in propre:
        raise ValueError(f"~~ non refermé : {ligne[propre.index('~~'):][:40]!r}")
    return propre


def lire_fiches() -> dict[str, list[str]]:
    return {f: (RACINE / f).read_text(encoding="utf-8").splitlines() for f in sorted({f for f, _ in LIGNES_FICHES})}


def lignes_fiches(fiches: dict[str, list[str]]) -> list[tuple[str, int]]:
    """(fichier, numéro de ligne, base 1) de chaque ligne de `LIGNES_FICHES`, trouvée une seule fois."""
    sortie = []
    for fichier, debut in LIGNES_FICHES:
        trouve = [i + 1 for i, l in enumerate(fiches[fichier]) if l.startswith(debut)]
        if len(trouve) != 1:
            raise LookupError(f"ligne de fiche introuvable ou non unique : {fichier}, {debut!r} ({trouve})")
        sortie.append((fichier, trouve[0]))
    return sortie


def sans_exclus_localises(fichier: str, ligne: str) -> str:
    """Ligne de fiche sans valeurs barrées (`sans_barres_md`), dont chaque occurrence d'un nombre exclu sur cette ligne
    (`EXCLUS_LIGNES` : même fichier, ligne commençant par le début déclaré) est remplacée par des blancs ; un nombre
    ne se lit pas à l'intérieur d'un autre (« 0,604 » n'est pas blanchi dans « 10,6045 »)."""
    propre = sans_barres_md(ligne)
    for f, debut, nombre in EXCLUS_LIGNES:
        if f == fichier and ligne.startswith(debut):
            propre = re.sub(r"(?<![\d,])" + re.escape(nombre) + r"(?!\d)", lambda m: " " * len(m.group(0)), propre)
    return propre


def recenser_fiches(fiches: dict[str, list[str]]) -> list[tuple[str, int, str]]:
    """Nombres décimaux des lignes de `LIGNES_FICHES` : (fichier, ligne, nombre), hors valeurs barrées et nombres exclus
    sur leur ligne (`sans_exclus_localises`)."""
    return [(f, num, m.group(0)) for f, num in lignes_fiches(fiches)
            for m in re.finditer(r"\d+,\d+", sans_exclus_localises(f, fiches[f][num - 1]))]


def lignes_du_motif_fiches(fiches: dict[str, list[str]], motif: str, ou: tuple[str, ...]) -> list[str]:
    """« fichier:ligne » des lignes de `LIGNES_FICHES` des fichiers de `ou` où le motif est écrit (même règle
    que `lignes_du_motif`), hors nombres exclus sur leur ligne (`sans_exclus_localises`)."""
    return [f"{Path(f).name}:{num}" for f, num in _places_du_motif_fiches(fiches, motif, ou)]


def _places_du_motif_fiches(fiches: dict[str, list[str]], motif: str, ou: tuple[str, ...]) -> list[tuple[str, int]]:
    """(fichier, numéro de ligne, base 1) des lignes que rend `lignes_du_motif_fiches`."""
    if not any(f in ou for f, _ in LIGNES_FICHES):
        return []
    expression = re.compile(r"(?<![\d,])" + re.escape(motif.replace("{,}", ",")) + r"(?!\d)")
    return [(f, num) for f, num in lignes_fiches(fiches)
            if f in ou and expression.search(sans_exclus_localises(f, fiches[f][num - 1]))]


def lire_toutes_fiches() -> dict[str, list[str]]:
    """Lignes de chaque fiche de `docs/blocs/`, par chemin relatif à la racine, dans l'ordre des noms."""
    return {p.relative_to(RACINE).as_posix(): p.read_text(encoding="utf-8").splitlines()
            for p in sorted(FICHES.glob("*.md"))}


def lignes_citant_la_maquette(fiches: dict[str, list[str]]) -> list[tuple[str, int]]:
    """(fichier, numéro de ligne, base 1) des lignes de fiche qui citent la maquette et portent un nombre décimal hors
    valeur barrée (`sans_barres_md`) : chacune est relevée (`LIGNES_FICHES`) ou déclarée hors relevé
    (`FICHES_HORS_RELEVE`).

    Lecture (a) du critère de #116 (décision du mainteneur du 01/12/2026) : une ligne cite la maquette si elle la
    nomme (`CITE_LA_MAQUETTE` : l'outil, son issue #65 ou « maquette conjointe ») ; une ligne qui porte des chiffres de
    #65 sans la nommer n'est pas trouvée par cette règle et s'ajoute à la main (`LIGNES_SANS_NOM`, `lignes_sans_nom`).
    """
    return [(f, i) for f, lignes in fiches.items() for i, l in enumerate(lignes, 1)
            if CITE_LA_MAQUETTE.search(l) and re.search(r"\d+,\d+", sans_barres_md(l))]


def lignes_sans_nom(fiches: dict[str, list[str]]) -> list[tuple[str, int]]:
    """(fichier, numéro de ligne, base 1) de chaque ligne de `LIGNES_SANS_NOM`, trouvée une seule fois."""
    sortie = []
    for fichier, debut in LIGNES_SANS_NOM:
        trouve = [i + 1 for i, l in enumerate(fiches[fichier]) if l.startswith(debut)]
        if len(trouve) != 1:
            raise LookupError(f"ligne sans nom introuvable ou non unique : {fichier}, {debut!r} ({trouve})")
        sortie.append((fichier, trouve[0]))
    return sortie


def lignes_hors_releve(fiches: dict[str, list[str]]) -> list[tuple[str, int]]:
    """(fichier, numéro de ligne, base 1) de chaque ligne de `FICHES_HORS_RELEVE`, trouvée une seule fois."""
    sortie = []
    for fichier, debut in FICHES_HORS_RELEVE:
        trouve = [i + 1 for i, l in enumerate(fiches[fichier]) if l.startswith(debut)]
        if len(trouve) != 1:
            raise LookupError(f"ligne de fiche hors relevé introuvable ou non unique : {fichier}, {debut!r} ({trouve})")
        sortie.append((fichier, trouve[0]))
    return sortie


def lignes_du_motif(lignes: list[str], motif: str, ou: tuple[str, ...]) -> list[tuple[str, int]]:
    """(section, numéro de ligne, base 1) des paragraphes recensés des sections de `ou` où le motif est écrit,
    comme nombre entier, hors valeurs barrées (`sans_barres`).

    Un motif qui commence ou finit par un chiffre ne se lit pas à l'intérieur d'un autre nombre
    (« 275 » ne se trouve pas dans « 1,0275 »).
    """
    expression = re.compile(r"(?<![\d,])" + re.escape(motif.replace("{,}", ",")) + r"(?!\d)")
    return [(label, num) for label, num in _paragraphes(tuple(lignes))
            if label in ou and expression.search(sans_barres(lignes[num - 1]).replace("{,}", ","))]


@lru_cache(maxsize=4)
def _paragraphes(lignes: tuple[str, ...]) -> tuple[tuple[str, int], ...]:
    return tuple(lignes_paragraphes(list(lignes)))


def reperes_paragraphes() -> list[str]:
    """Repère de chaque paragraphe de `PARAGRAPHES`, dans leur ordre : le label, suivi de son rang entre crochets
    (base 1, ordre de déclaration) quand le label porte plusieurs paragraphes. Aucun numéro de ligne (#189)."""
    labels = [label for label, _ in PARAGRAPHES]
    return [label if labels.count(label) == 1 else f"{label}[{labels[:i].count(label) + 1}]"
            for i, label in enumerate(labels)]


def reperes_fiches() -> list[str]:
    """Repère de chaque ligne de `LIGNES_FICHES`, dans leur ordre : le fichier et le début déclaré de la ligne, sans ses
    espaces de tête. Aucun numéro de ligne (#189)."""
    return [f"{Path(f).name} « {debut.strip()} »" for f, debut in LIGNES_FICHES]


def reperes_du_motif(lignes: list[str], fiches: dict[str, list[str]], motif: str, ou: tuple[str, ...]) -> list[str]:
    """Repères des lignes que rendent `lignes_du_motif` et `lignes_du_motif_fiches`, dans l'ordre de déclaration de
    `PARAGRAPHES` puis de `LIGNES_FICHES`."""
    spec, md = set(lignes_du_motif(lignes, motif, ou)), set(_places_du_motif_fiches(fiches, motif, ou))
    return ([repere for repere, place in zip(reperes_paragraphes(), _paragraphes(tuple(lignes))) if place in spec]
            + ([repere for repere, place in zip(reperes_fiches(), lignes_fiches(fiches)) if place in md] if md else []))


# --- Calcul et affichage ----------------------------------------------------------------------


def evaluer(c: Chiffre, lignes: list[str], fiches: dict[str, list[str]] | None = None) -> dict[str, object]:
    """Remesure d'un chiffre ; une remesure sans objet (None : racine réelle, rayon ≥ 1) est publiée telle quelle."""
    fiches = lire_fiches() if fiches is None else fiches
    valeur, justification = c.calcul(), None
    if valeur is None:
        ecart, verdict = None, "sans objet"
        justification = (c.cause() if c.cause is not None else None) or "cause non constatée"
    else:
        valeur = float(valeur)
        if c.nature == "racine nominale":
            ok, ecart = valeur <= 1e-9, valeur - 1e-9
        else:
            ecart, _, ok = es.comparer(c.publie.replace("{,}", ","), valeur)
        verdict = "reproduit" if ok else "écart"
    if c.origine is not None:  # verdict provisoire, contrôlé par `juger_origines` sur le relevé entier
        # Valeur non contrôlée, remesurée à la table en vigueur (#192, point 2) ; une remesure sans objet garde sa
        # cause mesurée (#192, point 3).
        verdict = "origine"
        justification = (f"{c.origine[0]} ; valeur non contrôlée, remesure à la table en vigueur"
                         + ("" if valeur is not None else f", sans objet : {justification}")
                         + f" ; en vigueur : {c.origine[1]}")
    return {
        "ident": c.ident, "nature": c.nature, "maquette": c.maquette, "hypothese": c.hypothese,
        "publie": c.publie.replace("{,}", ","), "remesure": valeur, "ecart": ecart, "verdict": verdict,
        "reproduit": verdict == "reproduit", "justification": justification,
        "en_vigueur": None if c.origine is None else c.origine[1],
        "lignes": sorted({num for _, num in lignes_du_motif(lignes, c.motif, c.ou)}),
        "lignes_fiches": lignes_du_motif_fiches(fiches, c.motif, c.ou),
        "reperes": reperes_du_motif(lignes, fiches, c.motif, c.ou),
    }


def juger_origines(resultats: list[dict[str, object]]) -> list[dict[str, object]]:
    """Contrôle du renvoi de chaque valeur d'origine (verdict « origine » d'`evaluer`) : le chiffre en vigueur nommé
    doit être relevé, « reproduit », de même nature et de remesure égale (égalité exacte des valeurs
    remesurées) ; sinon le verdict devient « écart », et la justification dit pourquoi, en citant celle du
    jumeau s'il n'est pas reproduit (#192, point 3). La valeur d'origine elle-même n'est pas contrôlée : sa
    remesure est faite à la table en vigueur, non sous ses propres entrées (#192, point 2). Les autres relevés
    sont rendus tels quels."""
    par_ident = {x["ident"]: x for x in resultats}
    sortie = []
    for x in resultats:
        if x["verdict"] == "origine":
            jumeau = par_ident.get(x["en_vigueur"])
            if jumeau is None:
                defaut = "chiffre en vigueur absent du relevé"
            elif jumeau["verdict"] != "reproduit":
                defaut = f"chiffre en vigueur non reproduit ({jumeau['verdict']}" + (
                    "" if jumeau["justification"] is None else f" : {jumeau['justification']}") + ")"
            elif jumeau["nature"] != x["nature"] or jumeau["remesure"] != x["remesure"]:
                defaut = "chiffre en vigueur d'une autre grandeur (nature ou remesure différente)"
            else:
                defaut = None
            if defaut is not None:
                x = x | {"verdict": "écart", "justification": f"{x['justification']} : {defaut}"}
        sortie.append(x)
    return sortie


def calculer() -> dict[str, object]:
    lignes, fiches = lire_spec(), lire_fiches()
    resultats = juger_origines([evaluer(c, lignes, fiches) for c in releve()])
    variantes = variantes_F()
    residus = residus_cas_partiels() | {
        "socle": max(residu_point_fixe(carte_socle(parametres_socle(pi), r)) for pi in (0.0, 0.02, 0.10)
                     for r in ("hausse", "baisse")),
        "variantes_F": max(v["residu"] for v in variantes),
        "cas_controles": residu_cas_controles(),
    }
    n_cas, hors_tenus, nominale_cas = tenus_et_nominales()
    nominales = {
        "socle": max(s.ecart_nominal for pi in (0.0, 0.02, 0.10) for s in rayon_socle(pi).values()),
        "menages": max(spectre(carte_menages(th, r)).ecart_nominal for th in (0.8, 1.0) for r in ("hausse", "baisse")),
        "variete_cas_controles": nominale_cas,
    }
    socle = {f"{pi:g}": {r: {"rayon": s.rayon, "racine": [s.racine.real, s.racine.imag], "periode": s.periode,
                            "demi_vie": s.demi_vie} for r, s in rayon_socle(pi).items()} for pi in (0.0, 0.02, 0.10)}
    lect = {f"{pi:g}": {r: _lectures_dict(lectures_socle(pi, r))
                        | {"coude": ecart_avant_arriere(carte_socle(parametres_socle(pi), r))}
                        for r in ("hausse", "baisse")} for pi in (0.0, 0.02, 0.10)}
    controles = {
        "residu_gauche": max(x["residu_gauche"] for regimes in lect.values() for x in regimes.values()),
        "residu_gauche_variantes": max(v["residu_gauche"] for v in variantes),
        "coude": max(x["coude"] for regimes in lect.values() for x in regimes.values()),
        "coude_variantes": max(v["coude"] for v in variantes),
        "tenus_en_niveau": sorted({tuple(x["tenus_en_niveau"]) for regimes in lect.values()
                                   for x in regimes.values()}),
        "cas_controles": n_cas,
        "cas_partiels": len(cas_partiels()),
        "tenus_hors_attendus": hors_tenus,
    }
    marge = marge_conjointe()
    return {"releve": resultats, "residus": residus, "racines_nominales": nominales, "socle": socle,
            "lectures_socle": lect, "controles": controles, "grille_socle": grille_socle(),
            "verdicts_grille": verdicts_grille(), "complements_socle": complements_socle(),
            "marge_conjointe": marge, "absents_grille": ABSENTS_GRILLE, "ajouts_grille": AJOUTS_GRILLE,
            "variantes_F": list(variantes),
            "recensement": recenser(lignes) + recenser_fiches(fiches)}


def _lectures_dict(x: LecturesSocle) -> dict[str, object]:
    return {"inv_gamma": x.inv_gamma, "rayon_brut": x.rayon_brut, "multiplicite_brute": x.multiplicite_brute,
            "noyau_brut": x.noyau_brut, "rayon_variete": x.rayon_variete,
            "multiplicite_variete": x.multiplicite_variete, "suivante": [x.suivante.real, x.suivante.imag],
            "rayon_c": x.rayon_c, "tenus_en_niveau": list(x.tenus_en_niveau), "residu_gauche": x.residu_gauche,
            "residu_identites": x.residu_identites, "ecart_nominal": x.ecart_nominal}


def controles_tenus(r: dict[str, object]) -> list[str]:
    """Contrôles dont dépend le code de sortie ; liste vide si tous sont tenus."""
    echecs = []
    hors = {cle: v for cle, v in r["residus"].items() if not v <= TOL_POINT_FIXE}  # un NaN est hors tolérance
    if hors:
        echecs.append(f"point fixe non tenu : résidu {hors!r} > {TOL_POINT_FIXE:g}")
    if not max(r["racines_nominales"].values()) <= TOL_RACINE_NOMINALE:
        echecs.append(f"racine nominale non trouvée : {r['racines_nominales']!r}")
    c = r["controles"]
    for cle in ("residu_gauche", "residu_gauche_variantes"):
        if not c[cle] <= TOL_GAUCHE:
            echecs.append(f"variété des identités non invariante ({cle}) : {c[cle]!r} > {TOL_GAUCHE:g}")
    for cle in ("coude", "coude_variantes"):
        if not c[cle] <= TOL_COUDE:
            echecs.append(f"coude franchi par les différences finies ({cle}) : {c[cle]!r} > {TOL_COUDE:g}")
    for pi, regimes in r["lectures_socle"].items():
        for regime, x in regimes.items():
            if tuple(x["tenus_en_niveau"]) != TENUS_ATTENDUS or x["multiplicite_variete"] != len(TENUS_ATTENDUS):
                echecs.append(f"racines en 1/Γ̄ de la variété à π̄ = {pi}, {regime} : {x['multiplicite_variete']} "
                              f"pour les stocks tenus en niveau {x['tenus_en_niveau']} (attendu {TENUS_ATTENDUS})")
    for cas in c["tenus_hors_attendus"]:
        echecs.append(f"racines en 1/Γ̄ de la variété hors des stocks tenus attendus {TENUS_ATTENDUS} : {cas}")
    return echecs


def _f(x: float | None, chiffres: int = 6) -> str:
    if x is None:
        return "—"
    return f"{x:.{chiffres}f}".replace(".", ",")


def _z(z) -> str:
    return f"{_f(z[0])} {'+' if z[1] >= 0 else '−'} {_f(abs(z[1]))} i"


def afficher(r: dict[str, object], sortie=None, numeros: bool = False) -> None:
    """Sortie texte ; la colonne « lignes » porte des repères stables (`reperes_du_motif`), ou les numéros de ligne si
    `numeros` (option `--lignes`, #189)."""
    sortie = sortie or sys.stdout
    p = lambda *a: print(*a, file=sortie)  # noqa: E731
    p("Maquette linéarisée de la boucle conjointe (issue #65)")
    p(f"Pas des différences finies : {PAS_RELATIF:g} relatif ; racine nominale |λ − 1| ≤ {TOL_RACINE_NOMINALE:g} ; "
      f"ν_G = {NU_G:g}")
    p("")
    p("Résidus du point fixe (relatifs) : " + " ; ".join(f"{k} {v:.1e}" for k, v in r["residus"].items())
      + f" ; maquettes partielles sur {r['controles']['cas_partiels']} cartes publiées (`cas_partiels`)")
    p("Racine nominale, plus grand |λ − 1| : " + " ; ".join(f"{k} {v:.1e}" for k, v in r["racines_nominales"].items()))
    c = r["controles"]
    p(f"Variété invariante, max |gJ − g/Γ̄|/|g| : socle {c['residu_gauche']:.1e}, variantes de F "
      f"{c['residu_gauche_variantes']:.1e} (≤ {TOL_GAUCHE:g}) ; coudes, max |J⁺ − J⁻| : socle {c['coude']:.1e}, "
      f"variantes de F {c['coude_variantes']:.1e} (≤ {TOL_COUDE:g})")
    p(f"Stocks tenus en niveau ({', '.join(TENUS_ATTENDUS)}, multiplicité {len(TENUS_ATTENDUS)}) et racine nominale "
      f"de la variété, contrôlés sur {c['cas_controles']} cartes (socle, grille, compléments, φ, φ = 0 à ζ = 2, 20, "
      f"ζ_c et ζ de la table, marge, variantes de F, seuils de l'instabilité 18) : {len(c['tenus_hors_attendus'])} hors attendu")
    p("")
    p(f"{'chiffre':58} {'publié':>9} {'remesuré':>12} {'écart':>12}  verdict   lignes")
    for x in r["releve"]:
        verdict = {"reproduit": "reproduit", "écart": "ÉCART"}.get(x["verdict"], x["verdict"])
        lignes = ", ".join([str(n) for n in x["lignes"]] + x["lignes_fiches"] if numeros else x["reperes"]) or "—"
        remesure = "sans objet" if x["remesure"] is None else _f(x["remesure"])
        ecart = "—" if x["verdict"] == "origine" else _f(x["ecart"])  # écart à une valeur d'une autre calibration
        justification = "" if x["justification"] is None else f"  justification : {x['justification']}"
        p(f"{x['ident']:58} {x['publie']:>9} {remesure:>12} {ecart:>12}  {verdict:10} {lignes}{justification}")
    p("")
    p("Socle (blocs 2 à 9) : racine dominante brute, période et demi-vie")
    for pi, regimes in r["socle"].items():
        for regime, s in regimes.items():
            p(f"  π̄ = {float(pi):>4.0%} {regime:7} rayon {_f(s['rayon'])} racine {_z(s['racine'])}  période "
              f"{_f(s['periode'], 1)} demi-vie {_f(s['demi_vie'], 1)}")
    p("Socle : lectures du rayon ; lecture (c) retenue (décision du 15/10/2026) : variété des identités, hors des "
      "racines en 1/Γ̄ des stocks tenus en niveau, déclarées")
    p(f"  multiplicité : |λ − 1/Γ̄| ≤ {TOL_RACINE_MULTIPLE:g} ; noyau : valeurs singulières de S⁻¹JS − I/Γ̄ "
      f"≤ {TOL_NOYAU:g} ; variété : noyau des gradients de « "
      + " » et « ".join(nom for nom, _ in IDENTITES_SOCLE) + " » ; stock tenu en niveau : ligne de S⁻¹JS égale "
      f"à e_i/Γ̄ (≤ {TOL_NOYAU:g})")
    for pi, regimes in r["lectures_socle"].items():
        for regime, s in regimes.items():
            p(f"  π̄ = {float(pi):>4.0%} {regime:7} 1/Γ̄ {_f(s['inv_gamma'])} | brut : rayon {_f(s['rayon_brut'])}, "
              f"{s['multiplicite_brute']} en 1/Γ̄ (noyau {s['noyau_brut']}) | variété : rayon "
              f"{_f(s['rayon_variete'])}, {s['multiplicite_variete']} en 1/Γ̄, stocks tenus en niveau "
              f"{', '.join(s['tenus_en_niveau']) or 'aucun'} | (c) : {_f(s['rayon_c'])}, racine {_z(s['suivante'])} "
              f"| |gJ − g/Γ̄| {s['residu_gauche']:.1e}, |g·x0| {s['residu_identites']:.1e}, coude {s['coude']:.1e}")
    p(f"Grille du socle à π̄ = 2 % (banque_centrale.md, « Grille G » ; lecture (c), pire des deux régimes ; absents "
      f"du socle : {', '.join(r['absents_grille'])} ; ajoutés : {', '.join(r['ajouts_grille'])} ×0,5 et ×2) :")
    for nom, rayon in r["grille_socle"]:
        p(f"  {nom:24} {_f(rayon)}")
    for nom, v in r["verdicts_grille"].items():
        p(f"  verdict, grille {nom} : {v['stables']} branches sur {v['branches']} de rayon < 1, pire "
          f"{_f(v['pire'])} ({v['branche_pire']})")
    p("Mesures complémentaires hors grille (lecture (c), pire des deux régimes, π̄ = 2 %) :")
    for nom, rayon in r["complements_socle"]:
        p(f"  {nom:24} {_f(rayon)}")
    m = r["marge_conjointe"]
    bornes = " ; ".join(f"{b:g}".replace(".", ",") for b in BORNES_MARGE)
    p(f"Marge conjointe de {', '.join(GAINS_ENSEMBLE)} (facteur commun, lecture (c), pire des deux régimes, π̄ = 2 %) "
      f": frontière "
      + (MARGE_SANS_PASSAGE if m["facteur"] is None else f"×{_f(m['facteur'], 4)}")
      + f" (bissection sur [{bornes}]) ; à ×2 : "
      + " ; ".join(f"{regime} {_f(x['rayon'])}, {x['nature']}, période {_f(x['periode'], 1)}"
                   for regime, x in m["x2"].items()))
    p("")
    p("Variantes écartées de F, seconde écriture (fiche 6, § 3.N ; π̄ = 2 % ; lecture (c) ; « fiche » : "
      "i_L = i_D = 3 %, ϑ = 0, τ_H = τ_F = 0 ; coude de B6 en « fiche », deux branches)")
    p(f"  {'config.':6} {'λ_ti':>5} {'taux':13} {'B6':8} {'financement':28} {'régime':7} {'rayon':>9} "
      f"{'nature':16} {'période':>8} {'coude':>8}")
    for v in r["variantes_F"]:
        coude = f"{v['coude']:.1e}" + (f" (B6 écrit {v['coude_B6_ecrit']:.1e})" if "coude_B6_ecrit" in v else "")
        p(f"  {v['configuration']:6} {_f(v['lambda_ti'], 2):>5} {v['taux']:13} {v['B6']:8} {v['financement']:28} "
          f"{v['regime']:7} {_f(v['rayon']):>9} {v['nature']:16} {_f(v['periode'], 1):>8} {coude}")
    ecarts = [x for x in r["releve"] if x["verdict"] == "écart"]
    sans_objet = [x for x in r["releve"] if x["verdict"] == "sans objet"]
    origines = [x for x in r["releve"] if x["verdict"] == "origine"]
    p("")
    p(f"{len(r['releve'])} chiffres relevés ; {sum(x['reproduit'] for x in r['releve'])} reproduits à la dernière "
      f"décimale publiée ; {len(ecarts)} écarts : {', '.join(x['ident'] for x in ecarts) or 'aucun'} ; "
      f"{len(sans_objet)} sans objet : {', '.join(x['ident'] for x in sans_objet) or 'aucun'} ; "
      f"{len(origines)} valeurs d'origine : {', '.join(x['ident'] for x in origines) or 'aucune'}")


# --- Motifs d'écartement des ménages (M27) à la table T1 : critère de #190 (P458) -------------------------------
# Critère écrit par `macro` avant l'essai (01/12/2026), texte entier dans `docs/feuille-de-route-historique.md`
# (« Critère de #190 », § 1.1 à 1.12) ; décisions P458 : motif 1 au standard C26 (24 cartes et 12 R_c), motif 2 :
# h sur [0 ; 1]. Les verdicts sont calculés mécaniquement (§ 1.6 et 1.7) ; leur adoption revient au mainteneur.

DELTA_M27 = 1e-6  # bande d'indétermination [1 − δ ; 1 + δ] sur R (§ 1.6, 1.8)
OPTIONS_MOTIF_1 = (("O1", "hs_glissement_pas"), ("O2", "hs_glissement"))  # § 1.4
THETAS_M27 = (0.8, 1.0)
REGIMES_M27 = ("hausse", "baisse")
VITESSES_M27 = (0.5, 1.0, 2.0)  # C26 (ii) : calibration, ÷2 et ×2 (sec:menages-inflation)
BORNES_H_M27 = (0.0, 1.0)  # P458 : le poids h sur tout son domaine
BORNES_NU_H_M27 = (0.3, 2.0)  # grille de #168
# Champs de `BASE` que lit `carte_menages` (§ 1.11), et ρ_IN au point de T1 (n_a = 12).
CHAMPS_LUS_MENAGES = ("n_a", "g_pr", "g_N", "pi_cible", "sigma", "mu_bar", "U_eq", "lambda_v", "lambda_IN",
                      "lambda_w", "lambda_N", "lambda_mu", "lambda_H", "nu_H", "beta", "psi_xi")
# Valeurs à la base de la branche (`0a80260`), lues le 02/12/2026 sur `git show 0a80260:outils/etat_stationnaire.py`
# (`Parametres()`, et `rho_IN(12, σ, g, π*)`), § 1.11.
EMPREINTE_BASE_M27 = {"n_a": 12, "g_pr": 0.02, "g_N": 0.0, "pi_cible": 0.02, "sigma": 0.11666666666666665,
                      "mu_bar": 0.6, "U_eq": 0.05, "lambda_v": 3.0, "lambda_IN": 1.5, "lambda_w": 0.18,
                      "lambda_N": 3.5, "lambda_mu": 1.2, "lambda_H": 0.4, "nu_H": 1.1, "beta": 2.0, "psi_xi": 0.5,
                      "rho_IN": 0.9960571465070801}


def _cote_m27(rayon: float) -> str:
    """Côté de 1 d'un rayon, bande δ comprise : « instable » (R > 1 + δ), « stable » (R < 1 − δ), « indéterminé »
    sinon (dans la bande, ou non fini)."""
    if not math.isfinite(rayon) or abs(rayon - 1) <= DELTA_M27:
        return "indéterminé"
    return "instable" if rayon > 1 else "stable"


def empreinte_m27() -> dict[str, float]:
    """Champs de `BASE` lus par `carte_menages`, et ρ_IN au point de T1 (§ 1.11)."""
    return {nom: getattr(BASE, nom) for nom in CHAMPS_LUS_MENAGES} | {
        "rho_IN": es.rho_IN(12, BASE.sigma, BASE.g_pr, BASE.g_N, BASE.pi_cible)}


def frontiere_m27(rayon_de, bas: float, haut: float) -> dict[str, object]:
    """Frontière de `frontiere_ou_aucune` sur [bas ; haut], avec l'échantillon de rayons (bornes et points
    intérieurs), le sens (côté stable) et le refus éventuel (message de l'erreur), jamais converti en frontière."""
    xs = [bas] + _points_interieurs(bas, haut) + [haut]
    echantillon = [(x, rayon_de(x)) for x in xs]
    try:
        f, refus = frontiere_ou_aucune(rayon_de, bas, haut), None
    except ValueError as e:
        f, refus = None, str(e)
    sens = None if f is None else ("stable sous la frontière" if echantillon[0][1] < 1 else
                                   "stable au-dessus de la frontière")
    return {"bas": bas, "haut": haut, "frontiere": f, "sens": sens, "refus": refus,
            "echantillon": [[x, r] for x, r in echantillon],
            "dans_la_bande": [x for x, r in echantillon if _cote_m27(r) == "indéterminé"]}


def verdict_motif_1(lignes: list[dict[str, object]]) -> dict[str, object]:
    """Verdict du motif 1 (§ 1.6) sur les lignes de la table (clés `option`, `theta_H`, `regime`, `vitesses`, `R`,
    `R_c`). Un point où R_c ≥ 1 − δ est exclu ; le verdict est « indéterminé » si l'un des quatre points (θ_H, régime)
    à vitesses = 1 est exclu, ou si un R utile tombe dans la bande δ (condition d'arrêt 1)."""
    exclus = [x for x in lignes if _cote_m27(x["R_c"]) != "stable"]
    valides = [x for x in lignes if _cote_m27(x["R_c"]) == "stable"]
    par_option = {}
    for option, _ in OPTIONS_MOTIF_1:
        cotes = [_cote_m27(x["R"]) for x in valides if x["option"] == option]
        par_option[option] = ("instable en au moins un point" if "instable" in cotes else
                              "stable sur S" if cotes and all(c == "stable" for c in cotes) else "indéterminé")
    calibration = [x for x in lignes if x["vitesses"] == 1.0]
    if any(_cote_m27(x["R_c"]) != "stable" for x in calibration):
        return {"verdict": "indéterminé", "raison": "point (θ_H, régime) à vitesses = 1 exclu (R_c ≥ 1 − δ)",
                "exclus": exclus, "par_option": par_option}
    cotes_tenu = [_cote_m27(x["R"]) for x in lignes if (x["option"], x["theta_H"], x["vitesses"]) == ("O1", 1.0, 1.0)]
    if len(cotes_tenu) == len(REGIMES_M27) and all(c == "instable" for c in cotes_tenu):
        verdict, raison = "tenu", "R > 1 + δ pour O1 à θ_H = 1 et vitesses = 1 dans les deux régimes"
    elif "stable" not in cotes_tenu:
        verdict, raison = "indéterminé", "R de O1 à θ_H = 1, vitesses = 1, dans la bande δ"
    else:
        cotes = [_cote_m27(x["R"]) for x in valides]
        if "instable" in cotes:
            verdict, raison = "à reformuler", "non tenu ; R > 1 + δ en au moins un point valide de S (R_c < 1 − δ)"
        elif all(c == "stable" for c in cotes):
            verdict, raison = "tombé", "R < 1 − δ sur tout S, pour O1 et O2"
        else:
            verdict, raison = "indéterminé", "non tenu ; aucun R > 1 + δ, au moins un R dans la bande δ"
    return {"verdict": verdict, "raison": raison, "exclus": exclus, "par_option": par_option}


def verdict_motif_2(frontieres: dict[str, dict[str, dict[str, object]]]) -> dict[str, str]:
    """Verdict du motif 2 (§ 1.7) sur les frontières à θ_H = 1, par régime (`{"h": …, "nu_H": …}`, sorties de
    `frontiere_m27`). « Indéterminé » si une frontière est refusée (condition d'arrêt 2), si un échantillon tombe
    dans la bande δ (condition 1), ou si une frontière en h laisse h = 1 du côté stable (cas que le critère ne
    prévoit pas)."""
    for regime, f in frontieres.items():
        for nom, x in f.items():
            if x["refus"] is not None:
                return {"verdict": "indéterminé", "raison": f"frontière en {nom} refusée, régime de {regime}"}
            if x["dans_la_bande"]:
                return {"verdict": "indéterminé",
                        "raison": f"rayon dans la bande δ en {nom} = {x['dans_la_bande']}, régime de {regime}"}
    for regime, f in frontieres.items():
        h = f["h"]
        if (h["frontiere"] is not None and h["bas"] < h["frontiere"] < h["haut"]
                and _cote_m27(h["echantillon"][-1][1]) == "instable"):
            return {"verdict": "tenu", "raison": f"frontière unique h_f ∈ ]0 ; 1[, R > 1 + δ à h = 1 (régime de {regime})"}
    if any(f["h"]["frontiere"] is not None for f in frontieres.values()):
        return {"verdict": "indéterminé", "raison": "frontière en h avec h = 1 du côté stable : cas hors critère"}
    for regime, f in frontieres.items():
        if f["nu_H"]["frontiere"] is not None:
            return {"verdict": "à reformuler",
                    "raison": f"aucune frontière en h ; frontière ν_H,f unique sur [0,3 ; 2] (régime de {regime})"}
    return {"verdict": "tombé", "raison": "aucune frontière, ni en h ni en ν_H, dans les deux régimes à θ_H = 1"}


def _mesure_motifs_m27() -> dict[str, object]:
    """Une exécution de la mesure de `releve_motifs_m27`, sans le contrôle de déterminisme."""
    cartes = []  # (libellé, résidu du point fixe, |λ − 1| de la racine nominale) de chaque carte évaluée

    def mesure(libelle: str, **kw) -> Spectre:
        s = spectre(carte_menages(**kw))
        cartes.append((libelle, s.residu, s.ecart_nominal))
        return s

    lignes = []
    for option, lecture in OPTIONS_MOTIF_1:
        for th in THETAS_M27:
            for regime in REGIMES_M27:
                for v in VITESSES_M27:
                    s = mesure(f"{lecture}, θ_H = {th}, {regime}, vitesses {v}", theta_H=th, regime=regime,
                               lecture=lecture, vitesses=v)
                    s_c = mesure(f"cible, θ_H = {th}, {regime}, vitesses {v}", theta_H=th, regime=regime,
                                 lecture="cible", vitesses=v)
                    x = {"option": option, "lecture": lecture, "theta_H": th, "regime": regime, "vitesses": v,
                         "nu_H": BASE.nu_H, "h": 1.0, "R": s.rayon, "racine": [s.racine.real, s.racine.imag],
                         "periode": s.periode, "demi_vie": s.demi_vie, "R_c": s_c.rayon}
                    x["verdict_partiel"] = ("exclu (R_c ≥ 1 − δ)" if _cote_m27(s_c.rayon) != "stable"
                                            else _cote_m27(s.rayon))
                    lignes.append(x)
    frontieres = {}
    for th in THETAS_M27:
        for regime in REGIMES_M27:
            def rayon_h(h, th=th, regime=regime):
                return mesure(f"a, θ_H = {th}, {regime}, h = {h!r}", theta_H=th, regime=regime, lecture="a",
                              h=h).rayon

            def rayon_nu(nu, th=th, regime=regime):
                return mesure(f"a, θ_H = {th}, {regime}, ν_H = {nu!r}", theta_H=th, regime=regime, lecture="a",
                              nu_H=nu).rayon
            s_t1 = mesure(f"a, θ_H = {th}, {regime}, point de T1", theta_H=th, regime=regime, lecture="a")
            frontieres[f"{th:g}"] = frontieres.get(f"{th:g}", {}) | {regime: {
                "h": frontiere_m27(rayon_h, *BORNES_H_M27), "nu_H": frontiere_m27(rayon_nu, *BORNES_NU_H_M27),
                "point_T1": {"nu_H": BASE.nu_H, "h": 1.0, "R": s_t1.rayon,
                             "racine": [s_t1.racine.real, s_t1.racine.imag], "periode": s_t1.periode}}}
    # Concordance au point de T1 avec `releve()` (§ 1.5) : mêmes clés, égalité exacte.
    calculs = {c.ident: c.calcul for c in releve()}
    paires = []
    for x in lignes:
        if x["vitesses"] == 1.0:
            paires.append((f"menages_inflation.{x['lecture']}.theta{x['theta_H']}.{x['regime']}", x["R"]))
            if x["option"] == "O1":
                paires.append((f"menages.rayon.theta{x['theta_H']}.{x['regime']}", x["R_c"]))
    for th in THETAS_M27:
        for regime in REGIMES_M27:
            paires.append((f"instabilite17.a.theta{th}.{regime}", frontieres[f"{th:g}"][regime]["point_T1"]["R"]))
    paires.append(("instabilite17.frontiere_nu_H", frontieres["0.8"]["hausse"]["nu_H"]["frontiere"]))
    concordance = [{"ident": k, "releve": calculs[k](), "motifs": v, "egal": calculs[k]() == v} for k, v in paires]
    empreinte = empreinte_m27()
    a_theta_1 = {regime: {"h": frontieres["1"][regime]["h"], "nu_H": frontieres["1"][regime]["nu_H"]}
                 for regime in REGIMES_M27}
    motif_1, motif_2 = verdict_motif_1(lignes), verdict_motif_2(a_theta_1)
    residu = max(cartes, key=lambda c: c[1])
    nominale = max(cartes, key=lambda c: c[2])
    controles = {
        "cartes": len(cartes),
        "residu_max": residu[1], "residu_max_carte": residu[0], "point_fixe": residu[1] <= TOL_POINT_FIXE,
        "ecart_nominal_max": nominale[2], "ecart_nominal_max_carte": nominale[0],
        "racine_nominale": nominale[2] <= TOL_RACINE_NOMINALE,
        "concordance_releve": all(x["egal"] for x in concordance),
    }
    return {"delta": DELTA_M27, "table": lignes, "frontieres": frontieres, "concordance": concordance,
            "empreinte": empreinte, "empreinte_base": dict(EMPREINTE_BASE_M27),
            "empreinte_changee": sorted(k for k in EMPREINTE_BASE_M27 if empreinte[k] != EMPREINTE_BASE_M27[k]),
            "controles": controles, "motif_1": motif_1, "motif_2": motif_2}


def releve_motifs_m27() -> dict[str, object]:
    """Mesure du critère de #190 (P458) sur la table en vigueur : table du motif 1 (O1 et O2 sur θ_H, régime et
    vitesses, avec R_c), frontières h_f et ν_H,f de la lecture (a) avec leur sens et leur échantillon (verdict à
    θ_H = 1, information à θ_H = 0,8), empreinte des paramètres lus comparée à la base `0a80260`, contrôles du
    § 1.5, verdicts mécaniques des § 1.6 et 1.7 et conditions d'arrêt du § 1.9 constatées (1 à 5 et 7 ; la 6,
    une source, ne se mesure pas). Le déterminisme est contrôlé par une seconde exécution de la mesure dans le même
    processus, cache de `carte_menages` vidé (cartes recalculées), comparée à l'octet sur sa sérialisation JSON ;
    l'identité entre deux processus est un test."""
    r = _mesure_motifs_m27()
    carte_menages.cache_clear()
    seconde = _mesure_motifs_m27()
    r["controles"]["deux_executions_identiques"] = (json.dumps(r, sort_keys=True, default=str)
                                                    == json.dumps(seconde, sort_keys=True, default=str))
    arrets = []
    utiles = [x for x in r["table"] if _cote_m27(x["R_c"]) == "stable"]
    if any(_cote_m27(x["R"]) == "indéterminé" for x in utiles) or any(
            f[nom]["dans_la_bande"] for f in r["frontieres"]["1"].values() for nom in ("h", "nu_H")):
        arrets.append("1 : un R utile au verdict dans [1 − δ ; 1 + δ]")
    if any(f[nom]["refus"] is not None for f in r["frontieres"]["1"].values() for nom in ("h", "nu_H")):
        arrets.append("2 : `frontiere_ou_aucune` refuse à θ_H = 1")
    if not all(v for k, v in r["controles"].items() if isinstance(v, bool)):
        arrets.append("3 : un contrôle du § 1.5 échoue")
    if any(_cote_m27(x["R_c"]) != "stable" for x in r["table"] if (x["theta_H"], x["vitesses"]) == (1.0, 1.0)):
        arrets.append("4 : R_c ≥ 1 − δ à θ_H = 1, vitesses = 1")
    if r["motif_1"]["par_option"]["O2"] == "stable sur S":
        arrets.append("5 : motif 1 « tombé » pour O2 (décision du mainteneur)")
    if r["empreinte_changee"]:
        arrets.append(f"7 : paramètres lus changés depuis 0a80260 : {', '.join(r['empreinte_changee'])}")
    r["conditions_d_arret"] = arrets
    return r


def controles_motifs_m27(r: dict[str, object]) -> list[str]:
    """Contrôles du § 1.5 dont dépend le code de sortie de `--motifs-m27` ; liste vide si tous sont tenus."""
    return [f"contrôle non tenu : {k}" for k, v in r["controles"].items() if isinstance(v, bool) and not v]


def afficher_motifs_m27(r: dict[str, object], sortie=None) -> None:
    sortie = sortie or sys.stdout
    p = lambda *a: print(*a, file=sortie)  # noqa: E731
    p("Motifs d'écartement des ménages (M27) à la table T1 : critère de #190 (P458)")
    p(f"Bande δ = {r['delta']:g} sur R ; point fixe ≤ {TOL_POINT_FIXE:g} ; racine nominale |λ − 1| ≤ "
      f"{TOL_RACINE_NOMINALE:g} ; bissection de {ITERATIONS_BISSECTION} itérations ; maquette `menages`, n_a = 12, "
      "coût unitaire, ν_H de la table")
    p("")
    p("Empreinte des paramètres lus (§ 1.11), base 0a80260 : "
      + " ; ".join(f"{k} {v!r}" for k, v in r["empreinte"].items())
      + f" ; changés : {', '.join(r['empreinte_changee']) or 'aucun'}"
      + " (n_a : `BASE.n_a` publié pour contrôle ; `carte_menages` reçoit n_a = 12 en argument)")
    c = r["controles"]
    p(f"Contrôles (§ 1.5) sur {c['cartes']} cartes : résidu max {c['residu_max']:.1e} ({c['residu_max_carte']}) ; "
      f"|λ − 1| max {c['ecart_nominal_max']:.1e} ({c['ecart_nominal_max_carte']}) ; deux exécutions identiques (cartes recalculées) : "
      f"{'oui' if c['deux_executions_identiques'] else 'NON'} ; concordance avec `releve()` : "
      f"{sum(x['egal'] for x in r['concordance'])}/{len(r['concordance'])}")
    p("")
    p("Motif 1 : O1 = hs_glissement_pas, O2 = hs_glissement ; h = 1 ; R_c : lecture de la cible au même point")
    p(f"  {'opt.':4} {'θ_H':>4} {'régime':7} {'vit.':>4} {'ν_H':>4} {'h':>3} {'R':>9} {'racine dominante':>26} "
      f"{'période':>9} {'demi-vie':>9} {'R_c':>9}  verdict partiel")
    for x in r["table"]:
        p(f"  {x['option']:4} {_f(x['theta_H'], 1):>4} {x['regime']:7} {_f(x['vitesses'], 1):>4} "
          f"{_f(x['nu_H'], 1):>4} {_f(x['h'], 0):>3} {_f(x['R']):>9} {_z(x['racine']):>26} "
          f"{_f(x['periode'], 1):>9} {_f(x['demi_vie'], 1):>9} {_f(x['R_c']):>9}  {x['verdict_partiel']}")
    m1 = r["motif_1"]
    p(f"  verdict du motif 1 : {m1['verdict']} ({m1['raison']}) ; par option : "
      + " ; ".join(f"{k} {v}" for k, v in m1["par_option"].items())
      + f" ; points exclus : {len(m1['exclus'])}")
    p("")
    p("Motif 2 : lecture (a), vitesses = 1 ; h sur [0 ; 1] à ν_H de la table, ν_H sur [0,3 ; 2] à h = 1")
    for th, regimes in r["frontieres"].items():
        role = "verdict" if th == "1" else "information, sans verdict"
        for regime, f in regimes.items():
            t1 = f["point_T1"]
            p(f"  θ_H = {th.replace('.', ',')} ({role}), {regime} : point de T1 R {_f(t1['R'])}, période "
              f"{_f(t1['periode'], 1)}")
            for nom, x in (("h", f["h"]), ("ν_H", f["nu_H"])):
                if x["refus"] is not None:
                    etat = f"refus : {x['refus']}"
                elif x["frontiere"] is None:
                    etat = "aucune frontière"
                else:
                    etat = f"{nom}_f = {_f(x['frontiere'], 3)}, {x['sens']}"
                p(f"    {nom:3} : {etat} ; échantillon "
                  + " ".join(f"{_f(xx, 2)}:{_f(rr)}" for xx, rr in x["echantillon"]))
    m2 = r["motif_2"]
    p(f"  verdict du motif 2 : {m2['verdict']} ({m2['raison']})")
    p("")
    p("Conditions d'arrêt constatées (§ 1.9) : " + (" ; ".join(r["conditions_d_arret"]) or "aucune"))


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    analyseur.add_argument("--json", default=None, help="écrit aussi les résultats en JSON dans ce fichier")
    analyseur.add_argument("--motifs-m27", action="store_true",
                           help="mesure seulement le critère de #190 (motifs de M27 à la table T1, P458)")
    analyseur.add_argument("--lignes", action="store_true",
                           help="colonne « lignes » en numéros de ligne de la spécification et des fiches, au lieu des "
                                "repères stables (sans effet avec --motifs-m27)")
    args = analyseur.parse_args(arguments)
    if args.motifs_m27:
        r = releve_motifs_m27()
        afficher_motifs_m27(r)
        if args.json:
            with open(args.json, "w", encoding="utf-8") as f:
                json.dump(r, f, ensure_ascii=False, indent=1, sort_keys=True, default=str)
                f.write("\n")
        echecs = controles_motifs_m27(r)
        for echec in echecs:
            print(echec, file=sys.stderr)
        return 2 if echecs else 0
    r = calculer()
    afficher(r, numeros=args.lignes)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=1, sort_keys=True, default=str)
            f.write("\n")
    echecs = controles_tenus(r)
    for echec in echecs:
        print(echec, file=sys.stderr)
    return 2 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())

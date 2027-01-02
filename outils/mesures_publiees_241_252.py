"""Remesure des chiffres publiés de #241 et de #252 hors de tout outil (#270, J3-g2a, rang 3 de la
ligne 16 ter ; P566).

Critère écrit avant le code par `monnaie`, avec les décisions du mainteneur du 20/12/2026 : groupe (a)
piloté par `macro`, groupe (b) par `monnaie` ; chiffres de la « Nature de la paire » inclus ; écart
« entre U et U^eq » lu en absolu, |U − U^eq|. L'outil compose les fonctions existantes, sans les
recopier ; le moteur est inchangé. Chaque chiffre est comparé à l'arrondi publié (`comparer` de
`outils/etat_stationnaire.py` : dernière décimale publiée, arrondi au plus proche ; pour un chiffre
publié en notation scientifique, sur la mantisse), sans arrondi ajusté.

**Groupe (a)**, propriété de #241, paragraphe « Effet réel permanent d'un changement de cible »
(`sec:banque_centrale-conditions`). Banc : socle complet, branche de référence (`ratio_de_sacrifice.
construire(0,02)`), table T1, n_a = 12, ν_G = 1,15, état initial résolu à π̄ = 2 % ; cible d'ouverture
du pas 0 portée à π* ∈ `CIBLES` (choc (π*) de `outils/mesures_longues.py`, `derouler(…, pi_marche=π*)`),
`NB_PAS` pas. Au dernier pas (T = 5 999 ; r̂*, U et ti de l'état t + 1, tu, K^vol/(n_a y) et I^vol/y
du pas, définitions de `mesures_longues`) :
- écart à la forme fermée en lecture (α) (`etat_stationnaire.mesure_alpha(par, π*, 12)`, `par` du
  sentier à 2 %) de r̂*, tu, K^vol/(n_a y), I^vol/y et ti, |x − f|/max(|f| ; 0,01), maximum sur les
  six cibles et les cinq grandeurs, et son cas ; borne publiée « au plus » : x ≤ 2,6e−6 contrôlé en
  plus de l'arrondi ;
- |U − U^eq|, maximum sur les six cibles (U^eq relu sur les paramètres de l'ordonnanceur) ;
- de 2 à 1 %, à l'arrivée : r̂* en point (x − f₂ %), tu, K^vol/(n_a y), I^vol/y et ti en variation
  relative (x/f₂ % − 1), f₂ % forme fermée à 2 %, égale à l'état résolu ; profil de K^vol/(n_a y) à
  chaque cible, même référence ;
- formes fermées seules : variation de ti de 2 à 1 % à η_r ∈ `ETA_R` (`mesure_alpha` sur
  `replace(par, eta_r=η_r)` ; « 0 » publié à η_r = 8 lu comme une invariance), et invariance de
  I^vol/y, K^vol/(n_a y) et tu en η_r, publiée « ne changent pas » : étendue relative sur `ETA_R`, à 2 et à 1 %, au plus `TOL_INVARIANCE` du script
  (invariance exacte, 1e−12 relatif).

**Groupe (b)**, nature de la paire de #252 (`sec:calibration`, réserve (c) du critère S1 (J3) et
« Nature de la paire » ; tableau des révisions, ligne 120). Lectures de S1 sur le moteur
(`ratio_de_sacrifice.construire` et `lecture`, `lecture_du_socle`, h = 1e−6, contrôles de P428) :
- écart de module |λ*| − |z|, z paire complexe de plus grand module des valeurs propres restantes
  (`Lecture.restantes`, |Im z| > 1e−12), aux dix cas de la réserve (c) d'avant l'épargne sensible au
  taux (`CAS_DE_LA_RESERVE`, liste figée ici : celle du module de S1, `NATURE_NON_ROBUSTE`, suit le
  moteur), deux régimes, **là où λ* est réelle** (`ecart_sous_racine_reelle`, #343) : où λ* est
  complexe, la paire z est λ* elle-même et l'écart, nul par construction, n'est pas lu. Maximum sur
  les huit cas d'origine (hors de `CAS_AJOUTES`) ; minimum et son cas en lignes d'information (« à
  publier, #343 », non comparées : le texte publie le minimum des six cas en vigueur, dont ζ ×0,5 à
  10 %, hors de la liste figée) ; aux deux cas ajoutés (λ_ti ×2 à 2 et 10 %), nature de λ*, publiée
  complexe (« la paire est de nouveau dominante ») ; nombre de lectures où λ* est réelle positive ;
  contrôle de la racine suivante (R1 de `monnaie`, reprise de #270) :
  aucune racine réelle de module entre celui de la paire et celui de λ*, faute de quoi la paire
  n'est pas « juste sous » λ* (ligne « non reproduit » avec les exceptions nommées, code 1) ; les
  lectures où λ* est complexe y satisfont par construction ; le décompte sur les seules lectures où
  λ* est réelle suit, en ligne d'information (#343) ;
- à la référence et à π̄ = 2 %, dans chaque régime, racine dominante Λ : facteurs de participation
  |g_i v_i|/|g·v| (g, v vecteurs propres à gauche et à droite de la jacobienne mise à l'échelle,
  schéma de `mesures_de_linearisation.parts_de_participation`) et vecteur propre à droite rapporté à
  sa plus grande composante en module ; à 0 et 10 %, les deux premiers participants ; aux dix cas,
  ti et r̂* parmi les quatre premiers participants de la paire z (λ* elle-même où λ* est complexe : rien n'y est
  acquis par construction), puis, en ligne d'information, là où λ* est réelle (#343) ;
- poids du capital (critère de `macro`, décision D2 du 20/12/2026, écrit avant l'essai) : aux cas
  η_r ×2 et ζ ×0,5, la somme des participations de K et de K^vol dans z dépasse celle de Λ à la
  référence, même π̄, même régime (« tenu » ou « non tenu », avec les deux sommes) ;
- élasticités, régime de hausse, π̄ = 2 % : dérivée logarithmique par différences centrées à ±1 %
  du paramètre (valeur absolue de la table, `valeurs_absolues`), (f₊ − f₋)/(0,02 f₀), de
  σ_Λ = −ln|Λ|, ω_Λ = |arg Λ|, ω_Λ,n = |ln Λ| et ξ_Λ = σ_Λ/ω_Λ,n, Λ racine dominante de la branche
  variée (complexe, sinon refus) ; à λ_e = 2,7 (valeur de la table T1 avant M38, substituée en valeur
  absolue ; décision D1 du 20/12/2026) : σ_Λ selon η_r, et liste des élasticités dont l'arrondi à
  deux décimales diffère de celui à λ_e = 2,5, comparée à l'énoncé en vigueur (`PUBLIE_SAUF_2_7`) ;
  élasticités de σ_Λ et de ω_Λ selon λ_e à λ_e = 2,7, à trois décimales, en lignes d'information
  (« à publier, D1 », non comparées, hors du décompte).

**Commande** : `uv run python outils/mesures_publiees_241_252.py [--groupe a|b]`. Une ligne par chiffre :
« <grandeur> : publié X, mesuré Y, reproduit : oui », ou « <grandeur> : non reproduit : publié X,
mesuré Y ». Sortie déterministe ; avant-dernière ligne : SHA-256 des lignes précédentes (UTF-8, fin de
ligne « \\n ») ; dernière ligne : SHA-256 des mêmes lignes, la valeur mesurée des chiffres du groupe
(b), issus de LAPACK (valeurs et vecteurs propres), réécrite à l'arrondi publié
(`mesures_longues.empreinte_normalisee`). Code de sortie : 0 si tous les chiffres sont reproduits, 1
sinon ; 2 si la mesure est interrompue (refus typé du moteur ou des outils, ou exception non typée,
avec sa trace sur la sortie d'erreur) ou un argument refusé.
Durée mesurée : 22 s pour le groupe (a) (six trajectoires de 6 000 pas), 3 s pour le groupe (b) ;
mesures longues hors des batteries (P517).
"""

from __future__ import annotations

import argparse
import cmath
import dataclasses
import functools
import hashlib
import importlib.util
import math
import shlex
import sys
import time
import traceback
from dataclasses import dataclass
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
OUTILS = RACINE / "outils"

N_A = 12
PI_REF = 0.02  # π̄ de l'état initial résolu et de la référence des variations
PI_UN = 0.01  # marche de 2 à 1 % (variations publiées)
CIBLES = (0.0, 0.01, 0.03, 0.04, 0.06, 0.10)  # π* de la marche de cible (#241)
NB_PAS = 6000
ETA_R = (0.0, 2.0, 8.0)  # η_r des formes fermées publiées
PLANCHER = 0.01  # dénominateur plancher de l'écart à la forme fermée (celui de S2)
GRANDEURS_A = ("r̂*", "tu", "K^vol/(n_a y)", "I^vol/y", "ti")
SERIES_A = {"r̂*": "r̂*", "tu": "B2", "K^vol/(n_a y)": "K^vol/(n_a y)", "I^vol/y": "I^vol/y"}
INVARIANTES_EN_ETA_R = ("I^vol/y", "K^vol/(n_a y)", "tu")

PI_NATURE = 0.02  # π̄ de la « Nature de la paire »
PI_EN_TETE = (0.0, 0.10)  # « ti et r̂* restent en tête à π̄ = 0 et 10 % »
CAS_DE_LA_RESERVE = frozenset({  # (branche, π̄) : dix cas, liste d'avant #340
    ("a_I ×2", 0.0), ("a_I ×2", 0.02), ("vitesses ×2", 0.10),
    ("eta_r ×2", 0.0), ("eta_r ×2", 0.02), ("eta_r ×2", 0.10),
    ("zeta ×0.5", 0.0), ("zeta ×0.5", 0.02), ("lambda_ti ×2", 0.02), ("lambda_ti ×2", 0.10)})
CAS_AJOUTES = frozenset({("lambda_ti ×2", 0.02), ("lambda_ti ×2", 0.10)})  # ajoutés à λ_e = 2,7
SEUIL_PARTIE_IMAGINAIRE = 1e-12  # celui de `linearisation.nature_racine`
PAS_ELASTICITE = 0.01  # ±1 % du paramètre
NOMS_PUBLIES = {"r_hat_etoile": "r̂*", "K_vol": "K^vol"}  # coordonnées → noms publiés
LIBELLES_RACINE = {"σ": "σ_Λ", "ω": "ω_Λ", "ω_n": "ω_Λ,n", "ξ": "ξ_Λ"}

# Chiffres publiés (texte de la spécification, à la française) ---------------------------------
# (a), de 2 à 1 %, à l'arrivée : grandeur → (publié, unité).
PUBLIES_2_A_1 = {"r̂*": ("+0,04496", "point"), "tu": ("+0,516", "%"), "K^vol/(n_a y)": ("−0,514", "%"),
                 "I^vol/y": ("−0,514", "%"), "ti": ("−0,386", "%")}
PUBLIES_PROFIL_K = {0.0: "−1,17", 0.01: "−0,51", 0.03: "+0,38", 0.04: "+0,64", 0.06: "+0,79",
                    0.10: "−0,26"}
PUBLIES_TI_ETA_R = {0.0: "−0,514", 2.0: "−0,386", 8.0: "0"}
PUBLIE_ECART_FERME = ("3,0", -8)  # 3,0·10⁻⁸, mantisse et exposant
PUBLIE_PIRE_CAS = "r̂* à 10 %"
PUBLIE_ECART_U = ("1,6", -11)
# (b), réserve (c) du critère S1 (J3).
PUBLIE_ECART_MAX = ("2,1", -3)
PUBLIE_CAS_MAX = "eta_r ×2 à 2 %"
PUBLIE_NATURE_CAS_AJOUTES = "complexe, paire dominante"  # λ_ti ×2, à 2 et 10 %
EXPOSANT_ECART_MIN = -4  # écriture du minimum, ligne d'information
A_PUBLIER_343 = "à publier, #343"
SANS_OBJET = "sans objet, λ* complexe"
PUBLIE_REELLES = "10 lectures sur 20"
PUBLIE_TI_ET_R = "20 lectures sur 20"
# (b), « Nature de la paire ».
PUBLIE_CINQ_PREMIERS = "ti, r̂*, K^vol, W, K"
PUBLIES_DEUX_PREMIERS = {0.0: "ti, r̂*", 0.10: "ti, B_Bk"}
PUBLIES_PARTICIPATION = (("ti", "0,65"), ("r_hat_etoile", "0,30"), ("W", "0,23"), ("K", "0,19"),
                         ("K_vol", "0,25"))
PUBLIES_VECTEUR = (("r_hat_etoile", "1,00"), ("i_D", "0,47"))
# (paramètre, grandeur de Λ, publié), dans l'ordre du texte.
PUBLIES_ELASTICITES = (
    ("eta_r", "σ", "0,47"), ("a_I", "σ", "0,41"), ("lambda_ti", "σ", "0,11"),
    ("lambda_ti", "ω", "0,89"), ("zeta", "ω", "0,64"), ("a_I", "ω", "0,16"), ("eta_r", "ω", "−0,31"),
    ("eta_r", "ω_n", "+0,06"), ("eta_r", "ξ", "0,41"), ("zeta", "ω_n", "0,28"),
    ("lambda_e", "σ", "−0,005"), ("lambda_e", "ω", "−0,006"))
# λ_e = 2,7 : valeur de la table T1 avant la décision M38 (barrée au tableau de calibration),
# substituée en valeur absolue ; élasticités publiées « identiques à deux décimales » à celles de
# λ_e = 2,5, sauf celles de la liste (décision D1 du mainteneur, 20/12/2026).
LAMBDA_E_ANCIEN = 2.7
PUBLIE_SIGMA_ETA_R_2_7 = "0,47"
# Énoncé en vigueur (spécification, « Nature de la paire ») : mêmes valeurs à deux décimales, « sauf
# celle de σ_Λ à a_I ».
PUBLIE_SAUF_2_7 = "σ_Λ à a_I"
INFORMATIONS_2_7 = (("lambda_e", "σ"), ("lambda_e", "ω"))  # à publier, D1 : trois décimales
# Racine suivante (lecture A, décision du 20/12/2026) : aucune racine réelle entre λ* et la paire, en
# module, dans les 20 lectures des dix cas (tableau des révisions de la spécification).
PUBLIE_RACINE_SUIVANTE = "20 lectures sur 20"
# Critère de `macro` (D2, écrit avant l'essai) : « poids du capital croissant avec η_r et
# décroissant avec ζ » — somme des participations de K et de K^vol dans la paire z sous λ* aux cas
# η_r ×2 et ζ ×0,5 supérieure à celle de Λ à la référence, même π̄, même régime.
CAS_DU_CAPITAL = ("eta_r ×2", "zeta ×0.5")
COORDONNEES_DU_CAPITAL = ("K", "K_vol")


class MesureRefusee(Exception):
    """Refus typé de l'outil (racine attendue complexe et lue réelle, liste des cas discordante)."""


# --------------------------------------------------------------------------
# Chargement par chemin
# --------------------------------------------------------------------------


def _ml():
    """`outils/mesures_longues.py`, chargé par son chemin (il charge à son tour l'outil de S1)."""
    nom = "mesures_longues"
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, OUTILS / "mesures_longues.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[nom]
        raise
    return module


def modules():
    """Modules de `mesures_longues.modules()` (rs, socle, lin, s1, …)."""
    return _ml().modules()


# --------------------------------------------------------------------------
# Comparaison à l'arrondi publié (fonctions de lecture, pures)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Chiffre:
    """Chiffre publié et sa remesure : texte publié, texte mesuré (précision pleine) et à l'arrondi
    publié, concordance ; `lapack` : valeur issue de LAPACK, réécrite à l'arrondi publié dans
    l'empreinte normalisée."""

    libelle: str
    publie: str
    mesure: str
    mesure_arrondie: str
    reproduit: bool
    lapack: bool
    compare: bool = True  # False : ligne d'information « à publier », hors du décompte

    def ligne(self, normalisee: bool = False) -> str:
        mesure = self.mesure_arrondie if (normalisee and self.lapack) else self.mesure
        if not self.compare:
            return f"{self.libelle} ({self.publie}, non comparé) : mesuré {mesure}"
        if self.reproduit:
            return f"{self.libelle} : publié {self.publie}, mesuré {mesure}, reproduit : oui"
        return f"{self.libelle} : non reproduit : publié {self.publie}, mesuré {mesure}"


def _comparer(publie: str, x: float) -> bool:
    return _ml().modules().socle.script().comparer(publie, x)[2]


def _decimales(publie: str) -> int:
    return len(publie.split(",")[1]) if "," in publie else 0


def _a_la_francaise(x: float, decimales: int, signe: bool) -> str:
    return format(x, f"{'+' if signe else ''}.{decimales}f").replace(".", ",").replace("-", "−")


def chiffre_decimal(libelle: str, publie: str, x: float, *, lapack: bool, unite: str = "") -> Chiffre:
    """Chiffre publié en décimales (« −1,024 ») : reproduit si x arrondi à la dernière décimale publiée
    l'égale (`comparer`) ; mesuré écrit à 4 décimales de plus."""
    n, signe = _decimales(publie), publie[0] in "+−-"
    suffixe = f" {unite}" if unite else ""
    reproduit = math.isfinite(x) and _comparer(publie, x)
    return Chiffre(libelle, publie + suffixe, _a_la_francaise(x, n + 4, signe) + suffixe,
                   _a_la_francaise(x, n, signe) + suffixe, reproduit, lapack)


def chiffre_scientifique(libelle: str, publie: tuple[str, int], x: float, *, lapack: bool,
                         au_plus: bool = False) -> Chiffre:
    """Chiffre publié en notation scientifique (mantisse, exposant) : reproduit si la mantisse de x à
    cet exposant, arrondie à la dernière décimale publiée, égale la mantisse publiée ; `au_plus` :
    borne publiée (« au plus »), x ne la dépasse pas non plus (R2 de la reprise de #270)."""
    mantisse, exposant = publie
    n = _decimales(mantisse)
    m = x * 10.0 ** (-exposant)
    reproduit = math.isfinite(x) and _comparer(mantisse, m)
    puissance = f"e{exposant}".replace("-", "−")
    if au_plus:
        reproduit = reproduit and m <= float(mantisse.replace(",", "."))
    return Chiffre(libelle, ("≤ " if au_plus else "") + f"{mantisse}{puissance}",
                   _a_la_francaise(m, n + 4, False) + puissance,
                   _a_la_francaise(m, n, False) + puissance, reproduit, lapack)


def chiffre_texte(libelle: str, publie: str, mesure: str, *, lapack: bool) -> Chiffre:
    """Chiffre publié en texte (cas, noms) : reproduit si le texte mesuré l'égale."""
    return Chiffre(libelle, publie, mesure, mesure, mesure == publie, lapack)


def chiffre_information(libelle: str, publie: str, x: float) -> Chiffre:
    """Ligne d'information (valeur « à publier », hors du décompte), issue de LAPACK, écrite à 7
    décimales et, dans l'empreinte normalisée, à 3 ; `MesureRefusee` si x n'est pas fini (une ligne
    non comparée ne doit pas publier silencieusement « nan »)."""
    if not math.isfinite(x):
        raise MesureRefusee(f"{libelle} : valeur non finie ({x!r})")
    return Chiffre(libelle, publie, _a_la_francaise(x, 7, False), _a_la_francaise(x, 3, False),
                   True, True, compare=False)


def en_information(chiffre: Chiffre, publie: str) -> Chiffre:
    """`chiffre` en ligne d'information (`publie` : « à publier, … »), hors du décompte."""
    return dataclasses.replace(chiffre, publie=publie, reproduit=True, compare=False)


def chiffre_invariant(libelle: str, ecart: float, nom: str = "étendue") -> Chiffre:
    """Grandeur publiée « ne change pas » (ou variation publiée « 0 ») : reproduite si son écart
    relatif `nom` (étendue, |variation|) ne dépasse pas `TOL_INVARIANCE` de `outils/
    etat_stationnaire.py` (invariance exacte, 1e−12 relatif)."""
    tol = _ml().modules().socle.script().TOL_INVARIANCE
    mesure = f"{nom} " + format(ecart, ".1e").replace(".", ",").replace("-", "−")
    return Chiffre(libelle, f"ne change pas ({nom} ≤ " + format(tol, ".0e").replace("-", "−") + ")",
                   mesure, mesure, math.isfinite(ecart) and abs(ecart) <= tol, False)


def ecart_ferme(x: float, f: float) -> float:
    """|x − f|/max(|f| ; 0,01)."""
    return abs(x - f) / max(abs(f), PLANCHER)


def variation(grandeur: str, x: float, x_ref: float) -> float:
    """Variation publiée de 2 % à la cible : r̂* en point (100 (x − x_ref)), les autres en % relatif
    (100 (x/x_ref − 1))."""
    return 100.0 * (x - x_ref) if grandeur == "r̂*" else 100.0 * (x / x_ref - 1.0)


def nom_de_cible(pi: float) -> str:
    return f"{100 * pi:g} %"


# --------------------------------------------------------------------------
# Groupe (a) : formes fermées et trajectoires
# --------------------------------------------------------------------------


def parametres_du_script():
    """`par` du sentier à 2 % (état résolu de la référence)."""
    return modules().socle.sentier(PI_REF).par


def forme_fermee(pi: float, eta_r: float | None = None) -> dict[str, float]:
    """Forme fermée en lecture (α) à la cible `pi` (`mesure_alpha`), `eta_r` substitué s'il est
    donné : r̂*, tu, K^vol/(n_a y), I^vol/y, ti."""
    m = modules()
    par = parametres_du_script()
    if eta_r is not None:
        par = dataclasses.replace(par, eta_r=eta_r)
    mes = m.socle.script().mesure_alpha(par, pi, N_A)
    a = mes["allocations"]
    return {"r̂*": mes["r_alpha"], "tu": a["tu"], "K^vol/(n_a y)": a["K^vol/(n_a y)"],
            "I^vol/y": a["I^vol/y"], "ti": a["ti"]}


def chiffres_des_formes_fermees() -> list[Chiffre]:
    """Chiffres de (a) publiés d'après les formes fermées seules : ti de 2 à 1 % selon η_r, et
    invariance de I^vol/y, K^vol/(n_a y) et tu en η_r."""
    rendus = []
    fermes = {eta: (forme_fermee(PI_REF, eta), forme_fermee(PI_UN, eta)) for eta in ETA_R}
    for eta in ETA_R:
        f2, f1 = fermes[eta]
        libelle = f"(a) ti de 2 à 1 %, forme fermée, η_r = {eta:g}"
        if PUBLIES_TI_ETA_R[eta] == "0":  # « 0 » publié : invariance, non arrondi entier (R3)
            rendus.append(chiffre_invariant(libelle, f1["ti"] / f2["ti"] - 1.0, "|variation relative|"))
        else:
            rendus.append(chiffre_decimal(libelle, PUBLIES_TI_ETA_R[eta],
                                          variation("ti", f1["ti"], f2["ti"]), lapack=False, unite="%"))
    for g in INVARIANTES_EN_ETA_R:
        for i, pi in enumerate((PI_REF, PI_UN)):
            valeurs = [fermes[eta][i][g] for eta in ETA_R]
            etendue = (max(valeurs) - min(valeurs)) / abs(valeurs[0])
            rendus.append(chiffre_invariant(f"(a) {g} à {nom_de_cible(pi)}, étendue relative en η_r "
                                            f"∈ {{0 ; 2 ; 8}}, forme fermée", etendue))
    return rendus


@dataclass(frozen=True)
class Arrivee:
    """Arrivée de la marche de cible au dernier pas : grandeurs de `GRANDEURS_A`, U, U^eq, arrêt."""

    pi: float
    valeurs: dict
    U: float
    U_eq: float
    arret: str | None


def arrivee_de_la_marche(pi: float, nb_pas: int = NB_PAS) -> Arrivee:
    """Marche de la cible d'ouverture du pas 0 de 2 % à `pi`, `nb_pas` pas (`mesures_longues.
    derouler`, choc (π*) à `pi_marche`), lue au dernier pas."""
    ml = _ml()
    m = modules()
    branche = m.rs.construire(PI_REF, {})
    traj = ml.derouler("calibration", branche, "pi*", nb_pas, pi_marche=pi)
    U_eq = float(m.lin.valeur_relue(branche.ordonnanceur.parametres, "travail", "U_eq"))
    if traj.arret is not None:
        nan = math.nan
        return Arrivee(pi, dict.fromkeys(GRANDEURS_A, nan), nan, U_eq,
                       f"{type(traj.arret).__name__} : {traj.arret}")
    sers = ml.series(traj)
    T = nb_pas - 1
    valeurs = {g: sers[s](T) for g, s in SERIES_A.items()}
    valeurs["ti"] = float(traj.releve.ti[nb_pas])  # état t + 1 du pas T, comme r̂* et U
    return Arrivee(pi, valeurs, sers["B3"](T), U_eq, None)


def chiffres_des_arrivees(arrivees: dict[float, Arrivee], fermes: dict[float, dict]) -> list[Chiffre]:
    """Chiffres de (a) lus sur les arrivées : écart à la forme fermée (maximum et cas), |U − U^eq|,
    variations de 2 à 1 %, profil de K^vol/(n_a y). `fermes` : formes fermées par cible, 2 % compris."""
    rendus = []
    arrets = [a for a in arrivees.values() if a.arret is not None]
    for a in arrets:
        rendus.append(chiffre_texte(f"(a) marche à {nom_de_cible(a.pi)}", "aucun arrêt",
                                    f"arrêt : {a.arret}", lapack=False))
    ecarts = [(ecart_ferme(a.valeurs[g], fermes[pi][g]), g, pi)
              for pi, a in sorted(arrivees.items()) for g in GRANDEURS_A]
    pire = max(ecarts, key=lambda e: (e[0] if math.isfinite(e[0]) else math.inf))
    rendus.append(chiffre_scientifique(
        "(a) écart à la forme fermée (α) au dernier pas, max sur six cibles et cinq grandeurs, relatif "
        "(plancher 0,01)", PUBLIE_ECART_FERME, pire[0], lapack=False, au_plus=True))
    rendus.append(chiffre_texte("(a) cas de cet écart maximal", PUBLIE_PIRE_CAS,
                                f"{pire[1]} à {nom_de_cible(pire[2])}", lapack=False))
    ecart_u = max((abs(a.U - a.U_eq) for a in arrivees.values()),
                  key=lambda e: e if math.isfinite(e) else math.inf)
    rendus.append(chiffre_scientifique("(a) |U − U^eq| au dernier pas, max sur six cibles",
                                       PUBLIE_ECART_U, ecart_u, lapack=False))
    f2, a1 = fermes[PI_REF], arrivees[PI_UN]
    for g, (publie, unite) in PUBLIES_2_A_1.items():
        rendus.append(chiffre_decimal(f"(a) {g} de 2 à 1 %, à l'arrivée", publie,
                                      variation(g, a1.valeurs[g], f2[g]), lapack=False, unite=unite))
    g = "K^vol/(n_a y)"
    for pi in CIBLES:
        rendus.append(chiffre_decimal(f"(a) {g} de 2 % à {nom_de_cible(pi)}, à l'arrivée",
                                      PUBLIES_PROFIL_K[pi],
                                      variation(g, arrivees[pi].valeurs[g], f2[g]),
                                      lapack=False, unite="%"))
    return rendus


def chiffres_groupe_a() -> list[Chiffre]:
    fermes = {pi: forme_fermee(pi) for pi in (PI_REF,) + CIBLES}
    arrivees = {pi: arrivee_de_la_marche(pi) for pi in CIBLES}
    return chiffres_des_arrivees(arrivees, fermes) + chiffres_des_formes_fermees()


# --------------------------------------------------------------------------
# Groupe (b) : nature de la paire (lectures de S1)
# --------------------------------------------------------------------------


def lecture_de(pi: float, facteurs=()):
    """Lecture de S1 de la branche `facteurs` ((nom, facteur), …) à `pi`."""
    return lecture_absolue(pi, tuple(sorted(_ml().valeurs_absolues(facteurs).items())))


@functools.cache
def lecture_absolue(pi: float, valeurs=()):
    """Lecture de S1 de la branche `valeurs` ((nom, valeur absolue), …) à `pi` (mémorisée : une
    branche lue deux fois l'est à l'identique)."""
    m = modules()
    return m.rs.lecture(m.rs.construire(pi, dict(valeurs)))


def racines_reelles_intercalees(restantes, racine: complex, paire: complex) -> list[complex]:
    """Racines réelles (|Im| ≤ 1e−12) des valeurs propres restantes, autres que λ*, de module
    strictement entre celui de la paire et celui de λ* (R1 des reprises de #270, `monnaie`)."""
    return [complex(w) for w in restantes
            if complex(w) != complex(racine) and abs(complex(w).imag) <= SEUIL_PARTIE_IMAGINAIRE
            and abs(paire) < abs(complex(w)) < abs(complex(racine))]


def texte_des_exceptions(exceptions) -> str:
    """(nom, π̄, régime), … → « eta_r ×2 à 0 % et 2 %, deux régimes » (cas groupés par branche ;
    régimes détaillés par π̄ s'ils diffèrent d'un π̄ à l'autre)."""
    morceaux = []
    for nom in sorted({n for n, _, _ in exceptions}):
        pis = sorted({pi for n, pi, _ in exceptions if n == nom})
        regimes = sorted({r for n, _, r in exceptions if n == nom})
        cibles = " et ".join(f"{100 * pi:g} %" for pi in pis)
        texte_r = "deux régimes" if len(regimes) == 2 else f"régime de {regimes[0]}"
        if any({r for n, p, r in exceptions if n == nom and p == pi} != set(regimes) for pi in pis):
            texte_r = "régimes : " + ", ".join(f"{100 * p:g} % {r}" for n, p, r in sorted(exceptions)
                                               if n == nom)
        morceaux.append(f"{nom} à {cibles}, {texte_r}")
    return " ; ".join(morceaux)


def poids_du_capital(facteurs: np.ndarray, noms) -> float:
    """Somme des facteurs de participation de K et de K^vol."""
    return float(sum(facteurs[noms.index(n)] for n in COORDONNEES_DU_CAPITAL))


def paire_sous_la_racine(restantes) -> complex:
    """Paire complexe de plus grand module parmi les valeurs propres restantes (représentant
    Im > 0) ; `MesureRefusee` s'il n'y en a pas."""
    complexes = [complex(z) for z in restantes if abs(complex(z).imag) > SEUIL_PARTIE_IMAGINAIRE]
    if not complexes:
        raise MesureRefusee("aucune paire complexe parmi les valeurs propres restantes")
    z = max(complexes, key=lambda w: (abs(w), w.imag))
    return complex(z.real, abs(z.imag))


def ecart_sous_racine_reelle(racine: complex, restantes) -> float | None:
    """|λ*| − |z|, z paire de `paire_sous_la_racine`, si λ* est réelle (|Im| ≤ 1e−12) ; None si λ* est
    complexe : z est alors λ* elle-même, et l'écart est nul par construction (#343)."""
    if abs(complex(racine).imag) > SEUIL_PARTIE_IMAGINAIRE:
        return None
    return abs(racine) - abs(paire_sous_la_racine(restantes))


def facteurs_de_participation(jac: np.ndarray, valeur: complex) -> tuple[np.ndarray, np.ndarray]:
    """(facteurs |g_i v_i|/|g·v|, |v_i|/max |v|) du mode de `jac` le plus proche de `valeur` ; g ligne
    de V⁻¹ (g·v = 1), schéma de `mesures_de_linearisation.parts_de_participation`."""
    valeurs, droite = np.linalg.eig(jac)
    gauche = np.linalg.inv(droite)
    k = int(np.argmin(np.abs(valeurs - valeur)))
    g, v = gauche[k, :], droite[:, k]
    facteurs = np.abs(g * v) / abs(g @ v)
    return facteurs, np.abs(v) / np.max(np.abs(v))


def classement(poids: np.ndarray, noms) -> list[str]:
    """Noms par poids décroissant (puis par nom, ordre déterministe), noms publiés."""
    ordre = sorted(range(len(noms)), key=lambda i: (-poids[i], noms[i]))
    return [NOMS_PUBLIES.get(noms[i], noms[i]) for i in ordre]


def grandeurs_de_la_racine(z: complex) -> dict[str, float]:
    """σ_Λ = −Re ln Λ, ω_Λ = |Im ln Λ|, ω_Λ,n = |ln Λ|, ξ_Λ = σ_Λ/ω_Λ,n."""
    ln = cmath.log(z)
    sigma, omega_n = -ln.real, abs(ln)
    return {"σ": sigma, "ω": abs(ln.imag), "ω_n": omega_n, "ξ": sigma / omega_n}


def elasticite(f_plus: float, f_moins: float, f_0: float) -> float:
    """Dérivée logarithmique par différences centrées à ±1 % : (f₊ − f₋)/(0,02 f₀)."""
    return (f_plus - f_moins) / (2.0 * PAS_ELASTICITE * f_0)


def racine_dominante_complexe(lecture, regime: str) -> complex:
    z = complex(lecture.lectures[regime].racine)
    if abs(z.imag) <= SEUIL_PARTIE_IMAGINAIRE:
        raise MesureRefusee(f"racine dominante réelle ({z!r}) : élasticité de la paire sans objet")
    return complex(z.real, abs(z.imag))


def chiffres_des_ecarts(ecarts: dict, regimes) -> list[Chiffre]:
    """Lignes de l'écart de module, `ecarts` : (nom, π̄, régime) → écart, None où λ* est complexe.
    Aucun None n'entre dans un extrême ni ne vaut un écart nul : si λ* est complexe dans toutes les
    lectures des huit cas d'origine, les lignes sont « sans objet » et celles du maximum « non
    reproduit ». `MesureRefusee` si un écart n'est pas fini."""
    for (nom, pi, r), e in ecarts.items():
        if e is not None and not math.isfinite(e):
            raise MesureRefusee(f"écart de module non fini ({e!r}) : {nom} à {nom_de_cible(pi)}, {r}")
    huit = {k: e for k, e in ecarts.items() if (k[0], k[1]) not in CAS_AJOUTES}
    reels = {k: e for k, e in huit.items() if e is not None}
    k_min = min(reels, key=lambda k: (reels[k], k), default=None)
    k_max = max(reels, key=lambda k: (reels[k], k), default=None)
    etendue = (f"sur les huit cas et les deux régimes, là où λ* est réelle ({len(reels)} lectures sur "
               f"{len(huit)})")

    def ligne(libelle, publie, ecart):
        if ecart is None:
            return chiffre_texte(libelle, f"{publie[0]}e{publie[1]}".replace("-", "−"), SANS_OBJET, lapack=True)
        return chiffre_scientifique(libelle, publie, ecart, lapack=True)

    def nom_du_cas(k):
        return SANS_OBJET if k is None else f"{k[0]} à {nom_de_cible(k[1])}"

    rendus = [
        en_information(ligne(f"(b) écart de module de la paire sous λ*, min {etendue}",
                             ("0,0", EXPOSANT_ECART_MIN), reels.get(k_min)), A_PUBLIER_343),
        en_information(chiffre_texte("(b) cas de ce minimum", "", nom_du_cas(k_min), lapack=True),
                       A_PUBLIER_343),
        ligne(f"(b) écart de module de la paire sous λ*, max {etendue}", PUBLIE_ECART_MAX,
              reels.get(k_max)),
        chiffre_texte("(b) cas de ce maximum", PUBLIE_CAS_MAX, nom_du_cas(k_max), lapack=True),
    ]
    cas_max = PUBLIE_CAS_MAX if k_max is None else nom_du_cas(k_max)
    for r in regimes:
        ecart = None if k_max is None else ecarts[(k_max[0], k_max[1], r)]
        rendus.append(ligne(f"(b) écart de module, {cas_max}, régime de {r}", PUBLIE_ECART_MAX, ecart))
    for nom, pi in sorted(CAS_AJOUTES):
        for r in regimes:
            nature = PUBLIE_NATURE_CAS_AJOUTES if ecarts[(nom, pi, r)] is None else "réelle, paire sous λ*"
            rendus.append(chiffre_texte(f"(b) nature de λ*, {nom} à {nom_de_cible(pi)}, régime de {r}",
                                        PUBLIE_NATURE_CAS_AJOUTES, nature, lapack=True))
    return rendus


@dataclass(frozen=True)
class Releve:
    """Relevé d'une lecture de la réserve (c) : écart de module (None où λ* est complexe), λ* réelle
    positive, ti et r̂* parmi les quatre premiers participants de la paire, racine réelle intercalée
    entre λ* et la paire."""

    ecart: float | None
    reelle_positive: bool
    en_tete: bool
    intercalee: bool


def relever(lu, participants) -> Releve:
    """Relevé de la lecture `lu` (`racine`, `restantes`, `nature`) ; `participants` : noms classés de
    la paire."""
    z = paire_sous_la_racine(lu.restantes)
    return Releve(ecart_sous_racine_reelle(lu.racine, lu.restantes), lu.nature == "réelle positive",
                  {"ti", "r̂*"} <= set(participants[:4]),
                  bool(racines_reelles_intercalees(lu.restantes, lu.racine, z)))


def chiffres_des_decomptes(releves: dict) -> list[Chiffre]:
    """Lignes des décomptes, `releves` : (nom, π̄, régime) → `Releve` ; participants et racine
    suivante sur toutes les lectures (comparés au texte), puis là où λ* est réelle (information)."""
    lectures = len(releves)
    sous_reelle = {k for k, x in releves.items() if x.ecart is not None}
    en_tete = {k for k, x in releves.items() if x.en_tete}
    intercalees = {k for k, x in releves.items() if x.intercalee}

    def la_ou_reelle(libelle, retenues):
        mesure = f"{len(retenues)} lectures sur {len(sous_reelle)}" if sous_reelle else SANS_OBJET
        return en_information(chiffre_texte(libelle + "là où λ* est réelle", "", mesure, lapack=True),
                              A_PUBLIER_343)

    participants = "(b) ti et r̂* parmi les quatre premiers participants de la paire sous λ*, "
    suivante = "(b) contrôle de la racine suivante : aucune racine réelle entre λ* et la paire, en module, "
    mesure = f"{lectures - len(intercalees)} lectures sur {lectures}"
    if intercalees:
        mesure += f" ; exceptions : {texte_des_exceptions(intercalees)}"
    return [
        chiffre_texte("(b) λ* réelle positive, dix cas × deux régimes", PUBLIE_REELLES,
                      f"{sum(x.reelle_positive for x in releves.values())} lectures sur {lectures}",
                      lapack=True),
        chiffre_texte(participants + "dix cas × deux régimes", PUBLIE_TI_ET_R,
                      f"{len(en_tete)} lectures sur {lectures}", lapack=True),
        la_ou_reelle(participants, sous_reelle & en_tete),
        chiffre_texte(suivante + "dix cas × deux régimes", PUBLIE_RACINE_SUIVANTE, mesure, lapack=True),
        la_ou_reelle(suivante, sous_reelle - intercalees),
    ]


def chiffres_des_cas_non_robustes() -> list[Chiffre]:
    """Écarts de module des cas de `CAS_DE_LA_RESERVE` (réserve (c)), nature de λ* et participants
    de la paire sous λ* (λ* elle-même où λ* est complexe)."""
    m = modules()
    mq = m.rs._charger("maquette_conjointe", OUTILS / "maquette_conjointe.py")
    branches = dict(mq.branches_grille() + mq.branches_ajoutees())
    releves, capital = {}, []
    for nom, pi in sorted(CAS_DE_LA_RESERVE):
        lec = lecture_de(pi, branches[nom])
        noms = lec.linearisation.noms
        for r in m.lin.REGIMES:
            lu = lec.lectures[r]
            facteurs, _ = facteurs_de_participation(lec.linearisation.jacobienne(r),
                                                    paire_sous_la_racine(lu.restantes))
            releves[(nom, pi, r)] = relever(lu, classement(facteurs, noms))
            if nom in CAS_DU_CAPITAL:
                ref = lecture_de(pi)
                f_ref, _ = facteurs_de_participation(ref.linearisation.jacobienne(r),
                                                     complex(ref.lectures[r].racine))
                capital.append(chiffre_capital(nom, pi, r, poids_du_capital(facteurs, noms),
                                               poids_du_capital(f_ref, ref.linearisation.noms)))
    ecarts = {k: x.ecart for k, x in releves.items()}
    return chiffres_des_ecarts(ecarts, m.lin.REGIMES) + chiffres_des_decomptes(releves) + capital


def chiffre_capital(nom: str, pi: float, regime: str, k_z: float, k_ref: float) -> Chiffre:
    """Critère de `macro` (D2) : K + K^vol dans z (cas `nom`) > K + K^vol dans Λ (référence)."""
    tenu = k_z > k_ref
    def texte(n):
        return (f"{'tenu' if tenu else 'non tenu'} (K + K^vol : {_a_la_francaise(k_z, n, False)} dans z, "
                f"{_a_la_francaise(k_ref, n, False)} dans Λ)")
    return Chiffre(f"(b) poids du capital, {nom} à {nom_de_cible(pi)}, {regime} (critère de macro, D2)",
                   "tenu (K + K^vol dans z > dans Λ de la référence)", texte(6), texte(2), tenu, True)


def chiffres_de_la_nature_de_la_paire() -> list[Chiffre]:
    """Participations, vecteur propre à droite (2 %, deux régimes), participants en tête à 0 et
    10 %, élasticités (hausse, 2 %)."""
    m = modules()
    rendus = []
    lec = lecture_de(PI_NATURE)
    noms = lec.linearisation.noms
    for r in m.lin.REGIMES:
        lam = complex(lec.lectures[r].racine)
        facteurs, vecteur = facteurs_de_participation(lec.linearisation.jacobienne(r), lam)
        en_tete = classement(facteurs, noms)
        rendus.append(chiffre_texte(f"(b) cinq premiers participants de Λ, 2 %, {r}", PUBLIE_CINQ_PREMIERS,
                                    ", ".join(en_tete[:5]), lapack=True))
        for n, publie in PUBLIES_PARTICIPATION:
            rendus.append(chiffre_decimal(f"(b) facteur de participation de {NOMS_PUBLIES.get(n, n)}, "
                                          f"2 %, {r}", publie, float(facteurs[noms.index(n)]),
                                          lapack=True))
        rendus.append(chiffre_texte(f"(b) deux plus grandes composantes du vecteur propre à droite, 2 %, "
                                    f"{r}", ", ".join(NOMS_PUBLIES.get(n, n) for n, _ in PUBLIES_VECTEUR),
                                    ", ".join(classement(vecteur, noms)[:2]), lapack=True))
        for n, publie in PUBLIES_VECTEUR:
            rendus.append(chiffre_decimal(f"(b) composante du vecteur propre à droite sur "
                                          f"{NOMS_PUBLIES.get(n, n)}, 2 %, {r}", publie,
                                          float(vecteur[noms.index(n)]), lapack=True))
    for pi in PI_EN_TETE:
        lec_pi = lecture_de(pi)
        for r in m.lin.REGIMES:
            facteurs, _ = facteurs_de_participation(lec_pi.linearisation.jacobienne(r),
                                                    complex(lec_pi.lectures[r].racine))
            en_tete = classement(facteurs, lec_pi.linearisation.noms)[:2]
            rendus.append(chiffre_texte(f"(b) deux premiers participants de Λ, {nom_de_cible(pi)}, {r}",
                                        PUBLIES_DEUX_PREMIERS[pi], ", ".join(en_tete), lapack=True))
    a_2_5 = elasticites()
    for p, g, publie in PUBLIES_ELASTICITES:
        rendus.append(chiffre_decimal(f"(b) élasticité de {LIBELLES_RACINE[g]} à {p}, 2 %, hausse", publie,
                                      a_2_5[(p, g)], lapack=True))
    a_2_7 = elasticites({"lambda_e": LAMBDA_E_ANCIEN})
    rendus.append(chiffre_decimal("(b) élasticité de σ_Λ à eta_r, 2 %, hausse, λ_e = 2,7",
                                  PUBLIE_SIGMA_ETA_R_2_7, a_2_7[("eta_r", "σ")], lapack=True))
    rendus.append(chiffre_texte("(b) élasticités à λ_e = 2,7 identiques à celles de λ_e = 2,5 à deux "
                                "décimales, sauf", PUBLIE_SAUF_2_7,
                                ", ".join(differentes_a_deux_decimales(a_2_5, a_2_7)) or "aucune",
                                lapack=True))
    for p, g in INFORMATIONS_2_7:
        x = a_2_7[(p, g)]
        rendus.append(chiffre_information(f"(b) élasticité de {LIBELLES_RACINE[g]} à {p}, 2 %, hausse, "
                                          "λ_e = 2,7", "à publier, D1", x))
    return rendus


def elasticites(base: dict | None = None) -> dict[tuple[str, str], float]:
    """Élasticités de `PUBLIES_ELASTICITES` (régime de hausse, π̄ = 2 %), autour de la branche
    `base` (nom → valeur absolue ; référence si vide) : chaque paramètre à (1 ± 1 %) de sa valeur dans
    `base` ou dans la table."""
    rs = modules().rs
    base = dict(base or {})
    g0 = grandeurs_de_la_racine(racine_dominante_complexe(
        lecture_absolue(PI_NATURE, tuple(sorted(base.items()))), "hausse"))
    varies = {}
    for p in sorted({p for p, _, _ in PUBLIES_ELASTICITES}):
        v = base.get(p, rs.valeur_de_la_table(p))
        varies[p] = tuple(grandeurs_de_la_racine(racine_dominante_complexe(lecture_absolue(
            PI_NATURE, tuple(sorted({**base, p: (1.0 + s * PAS_ELASTICITE) * v}.items()))), "hausse"))
            for s in (1, -1))
    return {(p, g): elasticite(varies[p][0][g], varies[p][1][g], g0[g]) for p, g, _ in PUBLIES_ELASTICITES}


def differentes_a_deux_decimales(a: dict, b: dict) -> list[str]:
    """Élasticités (ordre de `PUBLIES_ELASTICITES`) dont les arrondis à deux décimales diffèrent
    (« −0,00 » lu « 0,00 »)."""
    def arrondi(x):
        return format(x, ".2f").replace("-0.00", "0.00")
    return [f"{LIBELLES_RACINE[g]} à {p}" for p, g, _ in PUBLIES_ELASTICITES
            if arrondi(a[(p, g)]) != arrondi(b[(p, g)])]


def chiffres_groupe_b() -> list[Chiffre]:
    return chiffres_des_cas_non_robustes() + chiffres_de_la_nature_de_la_paire()


# --------------------------------------------------------------------------
# Entrée
# --------------------------------------------------------------------------


GROUPES = {"a": chiffres_groupe_a, "b": chiffres_groupe_b}
CODE_REFUS = 2


def executer(argv) -> tuple[list[str], int]:
    """Lignes publiées (les deux dernières : SHA-256 brute et normalisée des précédentes) et code de
    sortie (0 tout reproduit, 1 sinon)."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--groupe", choices=sorted(GROUPES), help="un seul groupe (a : #241, b : #252)")
    args = parser.parse_args(argv)
    sortie = [f"Commande : uv run python outils/mesures_publiees_241_252.py {shlex.join(argv)}".rstrip()]
    chiffres = []
    for nom in sorted(GROUPES):
        if args.groupe in (None, nom):
            chiffres.extend(GROUPES[nom]())
    normalisees = {}
    for c in chiffres:
        sortie.append(c.ligne())
        normalisees[c.ligne()] = c.ligne(normalisee=True)
    compares = [c for c in chiffres if c.compare]
    non = sum(not c.reproduit for c in compares)
    sortie.append(f"{len(compares)} chiffres : {len(compares) - non} reproduits, {non} non reproduits ; "
                  f"{len(chiffres) - len(compares)} lignes d'information")
    corps = "".join(ligne + "\n" for ligne in sortie)
    normalisee = _ml().empreinte_normalisee(sortie, normaliser=lambda ligne: normalisees.get(ligne, ligne))
    sortie.append(f"SHA-256 de la sortie (lignes précédentes) : "
                  f"{hashlib.sha256(corps.encode('utf-8')).hexdigest()}")
    sortie.append(f"SHA-256 normalisée (mêmes lignes, valeurs mesurées du groupe (b), issues de LAPACK, à "
                  f"l'arrondi publié) : {normalisee}")
    return sortie, (1 if non else 0)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    debut = time.perf_counter()
    ml = _ml()
    rs = ml._rs()
    socle, lin, _ = rs.modules()
    from nations.moteur.diagnostics import ArretMoteur
    from nations.noyau.diagnostics import ArretNoyau
    from nations.scenarios.initial import (
        EchelleNonRepresentable,
        NormalisationHorsDomaine,
    )
    from nations.scenarios.stationnaire import EtatStationnaireInexistant
    try:
        lignes, code = executer(argv)
    except (lin.LinearisationRefusee, socle.script().HorsDomaine, socle.script().ReferenceNonPubliee,
            EtatStationnaireInexistant, NormalisationHorsDomaine, EchelleNonRepresentable,
            ArretNoyau, ArretMoteur, MesureRefusee, ml.MesureRefusee, rs.MesureRefusee) as exc:
        print(f"mesure interrompue : {type(exc).__name__} : {exc}")
        return CODE_REFUS
    except Exception as exc:  # noqa: BLE001 — constat m1 de la revue finale (#270) : une exception non typée sort en code 2
        traceback.print_exc()
        print(f"mesure interrompue : exception non typée : {type(exc).__name__} : {exc}")
        return CODE_REFUS
    for ligne in lignes:
        print(ligne)
    print(f"(durée : {time.perf_counter() - debut:.1f} s, hors de la sortie hachée)", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())

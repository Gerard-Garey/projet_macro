"""Outil des trajectoires après choc : arrivée de la fermeture monétaire après un choc budgétaire
permanent (#88, partie J3) et remesure des trajectoires C-HS publiées avant l'amendement de E12
(#111) ; ligne 16 bis, rang 2.

**Sources, écrites avant l'essai et approuvées par le mainteneur le 19/12/2026** (PR #268,
commentaire 7870695194) : précisions de #88 de `macro` (§ 1 à 13 ; k = 25, θ_G × 0,95 non exécuté
à ζ = 4, φ = 0 publié par la forme fermée seule) ; inventaire de #111 de `monnaie` (§ 0 et § 6 ;
D-a lecture (b), D-b voisins inclus, D-c, D-f mémoire de r̂* remesurée ; D-d et D-e renvoyés au
J4). Le moteur est inchangé : les chocs sont composés hors de `src/` (F1), comme dans
`outils/mesures_longues.py`, dont l'outil importe les fonctions de jugement (`enveloppe`,
`taux_kappa`, `arrivee`, `juger`, `statut`, `agreger`, `identite_c46`, `controle_b19`,
`controler_horizon`, `racine_de_la_branche`, `MARGE`, `KAPPA_MIN`) sans les recopier ni les
modifier ; la forme fermée est celle d'`outils/etat_stationnaire.py`, par appel direct.

**Banc** : socle complet (blocs 2 à 9 réels), table T1, ν_G = 1,15, n_a = 12, π̄ = 2 %, φ = 1 sauf
K-A(0), lecture A du taux de référence de E4, état initial résolu (`ratio_de_sacrifice.
construire`, activité contrôlée), entrées du tour sans levier. Tour n = pas n − 1 ; un choc
commence au tour 1 (pas 0). Branches : ζ = 8 (T1, M34 ; verdict de #88) et ζ = 4
(`construire(0,02, {"zeta": 4,0})`, état résolu à nouveau par le script ; sensibilité, hors
verdict).

**Chocs** (catalogue de l'inventaire de #111, § 0) :
- K-Gp(a) : θ_G × a dès le pas 0, maintenu (table du bloc 9 variée par `varier`, activité
  contrôlée), a ∈ {0,95 ; 0,99 ; 1,01 ; 1,05} ; θ_G × 0,95 n'est pas exécuté à ζ = 4 (racine hors
  du domaine C51, aucun comparateur, D-88-2) ;
- K-T(s ; n₂ ; BC2) : sous-classe du bloc 8 du banc de E-8b (`bloc_8_a_taux_tenu`, fidélité K2),
  i_CB = i_CB,0 + s aux tours 1 à n₂, i_CB,0 = (1 + r̄)(1 + π*) − 1, prescription calculée et
  écrite mais non appliquée ; BC2 hors de la boucle (`_taux_neutre_inchange`) ou dedans
  (`bloc_8.taux_neutre_suivant`) ; après n₂, i_CB = i_CB,0, même BC2. Le changement de taux au
  pas n₂ est un changement d'ordonnanceur choisi par le numéro du pas (`ordonnanceur_du_pas`),
  sans compteur ni état caché ;
- K-A(φ) : configuration (A) du critère 15 de la fiche 8, banc de P_36 : r̂* += Δ à l'ouverture
  du pas 0, retiré à l'ouverture du pas 12, Δ = 0,01/(1 + π*), action intégrale non réinitialisée ;
  φ ∈ {0 ; 1}.

**#88, grandeurs jugées** (cinq par trajectoire, `GRANDEURS_88`) : r̂* (état t + 1, série du test
zéro), i_CB (taux directeur du pas), tu (B2 = y/y^cap), T^cou/PIB (couverture du pas sur le PIB
du pas, lignes 1 à 4), C/PIB (ligne 1 sur le PIB du pas). Comparateur : forme fermée (φ = 1) en la
racine unique r de θ_G(r̂ ; π* = 2 %, n_a = 12, ϱ̄_L0 et ϱ̄_D0, lecture A) = a·θ_G0 (`resoudre_alpha`,
`racine_unique`), état `etat_stationnaire(…, controler=True)` (contrôle de domaine exigé), i_CB
de cet état, allocations `allocations_alpha`. Écart d = |x_b(T) − x_c|/max(|x_c| ; 0,01), E_c = 0,
κ_c = +∞ (`juger(b, None, 1e−6, ferme = x_c)`), seuil 1e−6 au sens large. Horizon :
H = max(720 ; ⌈25 t½⌉), t½ lue par `racine_de_la_branche` au départ (pire des deux régimes, max
des lectures à 2 et 3 %), H déclaré (`H_DECLARES_88`) et contrôlé (`controler_horizon`) ;
T = H − 1, T′ = T − ⌈5 t½⌉. Règle de validité de P553 réemployée sans changement. Identités hors
de la règle : C46 à H et à H′ sous chaque K-Gp, B19 à chaque pas. Contrôle sans choc par ζ, même
branche, même H : contrôle de définition au pas 0 (cinq grandeurs contre la forme fermée en
θ_G0, à 1e−10, même d ; sinon arrêt sans verdict) et plancher numérique. Publiées sans seuil :
B7 − π*, π^e − π*, K^vol/(n_a y) et I^vol/y avec leur d, gain de long terme
Δθ_G/(r̂*(T) − r̄). Agrégation (`agreger`) : 20 statuts de ζ = 8 et identités de ses cinq
trajectoires (verdict de #88) ; 15 statuts de ζ = 4 publiés à part. Contrôles : égalité au bit
des états résolus à ζ = 4 et 8 (θ_G0, cinq grandeurs au pas 0) ; non-régression de K-Gp(1,01) à
ζ = 8 au pas 4 655 contre les valeurs publiées par S2 (0,70865946 point et 0,2810601 %, aux
chiffres publiés) ; d(r̂*) au pas 5 499. Sous φ = 0 (P563, exclu du jugement dynamique) : racines
de la forme fermée publiées avec leur appartenance à C51 (lue sur `dans_domaine` de
`racines_balayage`) et dθ_G/dr̂ en la racine (différence centrée, pas `PAS_DERIVEE`) : dans C51,
points stationnaires non attractifs (`LIBELLE_PHI_NUL`), sauf refus du contrôle de domaine, non
classées (`LIBELLE_REFUSEE`, #278) ; hors de C51, non classées (`LIBELLE_HORS_C51`, D-88-3, #274) ;
et le maximum de θ_G/θ_G0
sur la grille de `racines_balayage`. Dérivées à i^ref et à norme tenus (`_derivee_norme_tenue`,
`_hausse_d_un_point`) publiées avec leur sens.

**Conditions d'arrêt de #88** (§ 13) : celles qui ne sont pas un refus typé (forme fermée sans
racine unique ou refusée, H discordant : `MesureRefusee` ou `HorsDomaine`, mesure interrompue)
sont publiées « condition d'arrêt n » et font de l'agrégation un arrêt : contrôle de définition
non tenu (2), non-régression non tenue (3), arrêt, événement de C1, domaine vide ou « non
concluant (racine) » à ζ = 8 (4 ; à ζ = 4 publiés et signalés, sans arrêt), pas au plafond du
régime de l'emploi dans [T′ ; T] (6), états résolus différents (7). Un échec de B19 ou de C46 est
« non tenu » (5).

**#111, lectures** (`LECTURES_111`, tours déclarés `TOURS_111`, pas imprimé à côté) : pour chaque
trajectoire de l'inventaire, choc, contrôle apparié (même état initial, mêmes tables, sans choc)
et écart au même pas : g = P_t/P_{t−12} − 1 (écart en points, et g − π*), i_CB et i^règle − i_CB
(points), r̂* d'ouverture du tour (%, écart en points, et r̂* − r̄), p, y, YD (revenu disponible du
pas, état t + 1) et C^vol (écart relatif 100 (x^choc/x^c − 1), en %), T^cou/PIB (%, écart en
points de PIB). Une trajectoire arrêtée avant un tour rend « non mesurable » pour ce tour.
**Contrôles de composition** (inventaire, § 6.5) : (i) K-Gp(1,01) identique au bit au choc (Gp)
de `mesures_longues` sur 600 pas ; (ii) K-T(−0,01 ; ∞ ; hors) et son contrôle identiques au bit à
`trajectoires_e8b` sur 2 400 pas, et g_119 − π* égal à la valeur publiée de E-8b (0,3251 point) ;
(iii) P_36 de K-A(1) et K-A(0) égal au bit à celui du banc de P_36 ; (iv) et (v) hors de l'outil
(sortie de `mesures_longues.py --strict` inchangée ; deux exécutions à empreinte normalisée
identique, lecture du mainteneur du 19/12/2026, précédent de P531).

**Pied** : commande, nombre de pas, durées, puis deux empreintes SHA-256 (P569) : brute, sur les
lignes précédentes (UTF-8, fin de ligne « \\n ») ; normalisée (règle R277-2, #277), sur les mêmes
lignes, par `mesures_longues.empreinte_normalisee` et `normaliser` = `mesures_longues.
normaliser_lapack` ∘ `normaliser_duree` : chaque durée « <nombre> s » des lignes « Durée » remplacée
par « <durée> s » (règle de P531), puis les chiffres dépendants de LAPACK ramenés par la règle R271
étendue (lignes de jugement : E/den et Δ_min à 2 chiffres significatifs, κ_b, κ_c et t½/κ à 3 ;
lignes de racine lue : t½ et P à 3) ; l'outil n'a aucune règle propre.

**Commande** : `uv run python outils/trajectoires_apres_choc.py [--court] [--strict]`. `--court` :
essai de la chaîne sur des horizons fictifs (t½ = `mesures_longues.T_DEMI_COURT` déclarée, sans
lecture de racine, H = ⌈25 t½⌉, chaque trajectoire limitée à ce H), aucun verdict ; sous `--strict`,
code 2 si un contrôle de composition n'est pas tenu, 0 sinon. Codes de sortie sous `--strict`
(`code_de_sortie`) : 0 tenu, 1 non tenu, 2 non concluant ou arrêt (ou contrôle de composition non
tenu) ; sans `--strict`, 0 ; une exception non typée : 2, avec ou sans `--strict` (constat m1, #274).

Fragilité déclarée : l'outil dépend de noms de modules de test chargés par leur chemin (précédent :
`outils/mesures_longues.py`).
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import importlib.util
import math
import re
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
PI = 0.02  # π̄ = π* du banc
K_DEMI_VIES = 25  # H = max(720 ; ⌈25 t½⌉) (D-88-1)
SEUIL_88 = 1e-6  # d ≤ 1e−6, au sens large
SEUIL_DEFINITION = 1e-10  # contrôle de définition au pas 0 (§ 4)
FACTEURS = (0.95, 0.99, 1.01, 1.05)  # a de K-Gp(a)
ZETA_VERDICT = 8.0
ZETAS = (8.0, 4.0)
NON_EXECUTES = frozenset({(4.0, 0.95)})  # D-88-2 : racine hors de C51, aucun comparateur
FACTEURS_DE_BRANCHE = {8.0: (), 4.0: (("zeta", 0.5),)}  # facteurs de la table (ζ = 8 × 0,5 = 4)
NOMS_DE_BRANCHE = {8.0: "calibration", 4.0: "zeta ×0.5"}  # noms de la maquette (clés de `NATURE_NON_ROBUSTE` de S1)
LIBELLES_DE_BRANCHE = {8.0: "calibration", 4.0: "zeta × 0,5"}  # noms publiés
# Règle des précisions de #88, § 6, t½ relue sous l'épargne sensible au taux (#340) : 25 t½ = 6 881,75 et 6 894,06.
H_DECLARES_88 = {8.0: 6882, 4.0: 6895}
# H − 1 de S2 (§ 1) à la publication de `PUBLIES_S2`, d'avant #340 : pas et valeurs se republient ensemble (H − 1 de
# S2 vaut 5 505 depuis) ; d'ici là, le contrôle signale l'écart (condition d'arrêt 3).
PAS_NON_REGRESSION = 4655
PUBLIES_S2 = {"r̂* − r̄ (point)": "0,70865946", "T^cou/PIB (%)": "0,2810601"}  # spécification, verdict de S2
PAS_5500 = 5499  # d(r̂*) au tour 5 500 (§ 10, point 6)
PAS_DERIVEE = 1e-4  # dθ_G/dr̂ en une racine sous φ = 0 : différence centrée (pas de `_derivee_norme_tenue`)
# Grille de `racines_balayage` (locale à la fonction, non exposée) : recopiée, et contrôlée au bit
# contre les points que `racines_balayage` évalue (`controler_grille`).
GRILLE_BALAYAGE = tuple(-0.60 + k * 0.001 for k in range(1601))
LIBELLE_PHI_NUL = ("point stationnaire de la forme fermée, non attractif au sens de P563 (boucle "
                   "conjointe explosive au point de référence ; spectre local non mesuré)")
# Hors du domaine C51 (−5 % < r̂ ≤ 100 %, `dans_domaine` de `racines_balayage`), le libellé de P563
# ne s'applique pas (D-88-3 ; décision du mainteneur du 19/12/2026, #274, M1).
LIBELLE_HORS_C51 = "racine de la forme fermée hors du domaine C51 ; non classée"
# Dans C51 mais refusée par le contrôle de domaine (`HorsDomaine`), le libellé de P563 ne s'applique
# pas non plus : la racine est publiée « refusée par le contrôle de domaine (<motif>) ; non classée »
# (décision du mainteneur du 20/12/2026, #278). Sous-chaîne de LIBELLE_HORS_C51 : ne pas la chercher
# seule dans une ligne pour classer une racine (forme complète ci-dessus).
LIBELLE_REFUSEE = "non classée"

GRANDEURS_88 = ("r̂*", "i_CB", "B2", "T^cou/PIB", "C/PIB")
DEFINITIONS_88 = {
    "r̂*": "taux neutre retenu par la règle (BC2), état t + 1 écrit au pas t ; fraction par an",
    "i_CB": "taux directeur du pas (BC1) ; fraction par an",
    "B2": "tu = y/y^cap ; fraction de la capacité",
    "T^cou/PIB": "couverture des intérêts du pas (E4) sur PIB du pas (lignes 1 à 4) ; fraction du PIB",
    "C/PIB": "consommation du pas (ligne 1) sur PIB du pas (lignes 1 à 4) ; fraction du PIB",
}
PUBLIEES_88 = ("K^vol/(n_a y)", "I^vol/y")  # publiées avec leur d, sans seuil

# #111 : tours déclarés (inventaire, § 6.3) ; l'ouverture du tour 361 est lue sur la mémoire de r̂*.
TOURS_111 = (1, 3, 12, 24, 36, 60, 120, 240, 360, 600, 2400)
TOUR_DE_LA_MEMOIRE = 361
NB_PAS_E8B = 2400  # S-13 (tour 2 400)
NB_PAS_56B = 120  # #56 (B), P_120
NB_PAS_MEMOIRE = 360  # S-17 (tour 360, ouverture du tour 361)
PAS_CONTROLE_GP = 600  # contrôle (i)
VALEUR_E8B_TOUR_120 = "0,3251"  # g_119 − π*, point (spécification, E-8b, V2)
PAS_E8B_TOUR_120 = 119
# K-A et K-T lisent leurs constantes à leur source : `HAUSSE_DE_TAUX`, `PAS_DE_P36`, `TOURS_DU_CHOC`
# du banc de P_36 (`test_socle_complet.py`) ; `BAISSE_TENUE` du banc de E-8b.


# --------------------------------------------------------------------------
# Chargement par chemin
# --------------------------------------------------------------------------


def ml():
    """`outils/mesures_longues.py`, chargé par son chemin sous son nom (un module de même nom venu
    d'un autre chemin est refusé)."""
    nom, chemin = "mesures_longues", OUTILS / "mesures_longues.py"
    if nom in sys.modules:
        deja = Path(sys.modules[nom].__file__).resolve()
        if deja != chemin.resolve():
            raise ImportError(f"module {nom} déjà chargé depuis {deja}, non {chemin}")
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[nom]
        raise
    return module


# --------------------------------------------------------------------------
# Fonctions de jugement et de publication propres à l'outil (pures)
# --------------------------------------------------------------------------


def ecart_relatif(x: float, x_c: float) -> float:
    """d = |x − x_c|/max(|x_c| ; 0,01) (`PLANCHER` de `mesures_longues`)."""
    return abs(x - x_c) / max(abs(x_c), ml().PLANCHER)


def zero_positif(x: float) -> float:
    """x, avec −0,0 rendu 0,0 (publication : jamais « -0.000e+00 »)."""
    return x + 0.0


def controler_grille() -> None:
    """`GRILLE_BALAYAGE` égale au bit aux points que `racines_balayage` évalue (fonction constante :
    aucun intervalle de changement de signe, seule la grille est évaluée) ; sinon `MesureRefusee`."""
    es = ml().modules().socle.script()
    points = []

    def F(r):
        points.append(r)
        return 1.0
    es.racines_balayage(F)
    if au_bit(points) != au_bit(GRILLE_BALAYAGE):
        raise ml().MesureRefusee("grille de `racines_balayage` différente de `GRILLE_BALAYAGE`")


def pas_au_plafond(regimes, debut: int, fin: int) -> int:
    """Nombre de pas « plafond » du régime de l'emploi sur [debut ; fin] (condition d'arrêt 6)."""
    return sum(1 for r in regimes[debut:fin + 1] if r == "plafond")


def gain_de_long_terme(delta_theta: float, delta_r: float) -> float:
    """Δθ_G/Δr̂, en point de production par point de taux ; NaN si Δr̂ est nul."""
    return delta_theta / delta_r if delta_r != 0.0 else math.nan


def ordonnanceur_du_pas(t: int, n2: float, avant, apres):
    """Ordonnanceur du pas t sous K-T : `avant` aux pas 0 à n₂ − 1 (tours 1 à n₂), `apres` ensuite
    (n₂ = ∞ : `avant` toujours)."""
    return avant if t < n2 else apres


def ecart_lu(choc: float, controle: float, relatif: bool) -> float:
    """Écart d'une lecture de #111 : 100 (x^choc/x^c − 1) (%) si `relatif`, sinon
    100 (x^choc − x^c) (points)."""
    return 100.0 * (choc / controle - 1.0) if relatif else 100.0 * (choc - controle)


def code_de_sortie(verdict: str, composition_tenue: bool) -> int:
    """Code sous `--strict` : 2 si un contrôle de composition n'est pas tenu ; sinon 0 tenu,
    1 non tenu, 2 non concluant ou arrêt."""
    if not composition_tenue:
        return 2
    if verdict == "tenu":
        return 0
    return 1 if verdict.startswith("non tenu") else 2


RE_DUREE = re.compile(r"[0-9]+\.[0-9]+ s\b")


def normaliser_duree(ligne: str) -> str:
    """Règle de P531 : dans une ligne « Durée », chaque « <nombre> s » devient « <durée> s » ; toute
    autre ligne est inchangée."""
    return RE_DUREE.sub("<durée> s", ligne) if ligne.startswith("Durée") else ligne


def normaliser(ligne: str) -> str:
    """Ligne de l'empreinte normalisée (règle R277-2, #277) : `normaliser_lapack` de `mesures_longues`
    (règle R271 étendue, importée sans recopie) après `normaliser_duree`."""
    return ml().normaliser_lapack(normaliser_duree(ligne))


def empreintes(lignes) -> tuple[str, str]:
    """(SHA-256 brute, SHA-256 normalisée par `normaliser`) des lignes (UTF-8, fin de ligne « \\n ») ;
    la normalisée par `mesures_longues.empreinte_normalisee` (R277-1)."""
    brut = "".join(ligne + "\n" for ligne in lignes)
    return hashlib.sha256(brut.encode("utf-8")).hexdigest(), ml().empreinte_normalisee(lignes, normaliser)


def virgule(x: float) -> str:
    """Nombre court écrit à la française (« 0,95 », « −0,01 », « +0,01 » si `signe`)."""
    return f"{x:g}".replace(".", ",").replace("-", "−")


def au_bit(valeurs) -> list[str]:
    """Flottants en `float.hex` (comparaison au bit, −0,0 distinct de 0,0)."""
    return [float(x).hex() for x in valeurs]


def _f(x, fmt: str = ".6e") -> str:
    return ml()._f(x, fmt)


# --------------------------------------------------------------------------
# Observateur et trajectoires
# --------------------------------------------------------------------------


VARIABLES_DU_PAS = ("i_CB", "i_regle", "p", "y", "C_vol")


class _Releve:
    """Observateur : celui de `mesures_longues` (`_ReleveLong` : série du test zéro, T^cou/PIB, P_t,
    r̂*_t, régime de l'emploi, C1), plus, par pas, i_CB, i^règle, p, y, C^vol (variables du pas),
    YD (YD_m1 de l'état t + 1) et C/PIB (ligne 1 sur les lignes 1 à 4, sommées comme le PIB de
    `_ReleveLong`) ; hors de l'état, sans effet sur la trajectoire."""

    def __init__(self, etat, parametres, r_bar: float, m):
        self.long = ml()._ReleveLong(etat, parametres, r_bar, m)
        self.variables = {nom: [] for nom in VARIABLES_DU_PAS + ("YD", "C/PIB")}
        self._lignes = {}

    def relever(self, e):
        from nations.noyau.grand_livre import ClotureDePhase
        from nations.observation.observateur import FinDePas
        self.long.relever(e)
        if type(e) is ClotureDePhase:
            for ligne, termes in e.montants:
                if ligne in ("1", "2", "3", "4"):
                    self._lignes[ligne] = sum(x for _, x in termes)
        elif type(e) is FinDePas:
            v = dict(e.variables_du_pas)
            for nom in VARIABLES_DU_PAS:
                self.variables[nom].append(v[nom])
            self.variables["YD"].append(e.etat.YD_m1)
            q = self._lignes
            self.variables["C/PIB"].append(q["1"] / (q["1"] + q["2"] + q["3"] + q["4"]))
            self._lignes = {}


@dataclass
class Trajectoire:
    """Trajectoire relevée : nom, nombre de pas demandés, arrêt, relevé, a_I, π*."""

    nom: str
    nb_pas: int
    arret: Exception | None
    releve: _Releve
    a_I: float
    pi_etoile: float

    @property
    def executes(self) -> int:
        return len(self.releve.variables["i_CB"])

    def glissement(self, t: int) -> float:
        """g_t = P_t/P_{t−12} − 1 (convention de `_ReleveDeE8b`)."""
        prix = self.releve.long.prix
        return prix[t + 13] / prix[t + 1] - 1.0

    def en_ml(self):
        """Vue `mesures_longues.Trajectoire` (pour `series`, `resumer`, `controle_b19`)."""
        return ml().Trajectoire(self.nom, self.nom, self.nb_pas, self.arret, self.releve.long,
                                self.a_I, self.pi_etoile)


@dataclass(frozen=True)
class Choc:
    """Composition d'un choc : ordonnanceur avant et après n₂ (`ordonnanceur_du_pas`), injections
    sur r̂* d'ouverture (pas, Δ)."""

    nom: str
    avant: object
    apres: object
    n2: float
    injections: tuple = ()


def derouler(choc: Choc, etat, nb_pas: int, r_bar: float) -> Trajectoire:
    """`nb_pas` pas depuis `etat` sous `choc` ; arrêt du noyau ou du moteur relevé, jamais
    rattrapé autrement."""
    from nations.assemblage import socle as assemblage
    from nations.moteur import ordonnanceur as ordo
    from nations.moteur.diagnostics import ArretMoteur
    from nations.noyau.diagnostics import ArretNoyau
    m = ml().modules()
    injections = dict(choc.injections)
    if 0 in injections:
        etat = dataclasses.replace(etat, r_hat_etoile=etat.r_hat_etoile + injections[0])
    releve = _Releve(etat, choc.avant.parametres, r_bar, m)
    entrees = assemblage.entrees_du_tour()
    arret = None
    try:
        for t in range(nb_pas):
            if t in injections and t != 0:
                etat = dataclasses.replace(etat, r_hat_etoile=etat.r_hat_etoile + injections[t])
            etat = ordo.executer_pas(etat, entrees, ordonnanceur_du_pas(t, choc.n2, choc.avant,
                                                                         choc.apres), releve)
    except (ArretNoyau, ArretMoteur) as exc:
        arret = exc
    a_I = m.lin.valeur_relue(choc.avant.parametres, "banque_centrale", "a_I")
    return Trajectoire(choc.nom, nb_pas, arret, releve, float(a_I), PI)


def sans_choc(branche) -> Choc:
    return Choc("sans choc", branche.ordonnanceur, branche.ordonnanceur, math.inf)


def choc_k_gp(branche, a: float) -> Choc:
    """K-Gp(a) : composition du choc (Gp) de `mesures_longues`, facteur a."""
    from nations.assemblage import socle as assemblage
    from nations.moteur import ordonnanceur as ordo
    from nations.moteur.parametres import varier
    from nations.moteur.phases import PHASES
    m = ml().modules()
    o = branche.ordonnanceur
    fp = o.parametres.finances_publiques
    theta = fp.theta_G * a
    parametres = dataclasses.replace(o.parametres, finances_publiques=varier(fp, theta_G=theta))
    o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(), parametres, assemblage.ENTREES_DU_SOCLE)
    m.lin.controler_activite(o.parametres, {("finances_publiques", "theta_G"): theta})
    return Choc(f"K-Gp({virgule(a)})", o, o, math.inf)


def i_cb_0(branche) -> float:
    """i_CB,0 = (1 + r̄)(1 + π*) − 1 (banc de E-8b)."""
    return (1.0 + branche.sentier.par.rbar) * (1.0 + PI) - 1.0


def choc_k_t(branche, s: float, n2: float, bc2_dans: bool, retour: bool) -> Choc:
    """K-T(s ; n₂ ; BC2) : taux tenu à i_CB,0 + s aux tours 1 à n₂, puis à i_CB,0 ; BC2 dans la
    boucle (`taux_neutre_suivant`) ou hors (`_taux_neutre_inchange`) ; `retour` : la trajectoire
    dépasse n₂ (nom publié « puis i_CB,0 »)."""
    from nations.assemblage import socle as assemblage
    from nations.blocs import banque_centrale as bloc_8
    from nations.moteur import ordonnanceur as ordo
    from nations.moteur.phases import PHASES
    m = ml().modules()
    t78, socle = m.t78, m.socle
    i0 = i_cb_0(branche)
    bc2 = bloc_8.taux_neutre_suivant if bc2_dans else t78._taux_neutre_inchange
    tables = branche.ordonnanceur.parametres

    def assembler(taux):
        bloc = t78.bloc_8_a_taux_tenu(lambda i_regle: taux, bc2)
        return ordo.assembler(PHASES, t78._avec_bloc_8(socle, bloc), tables, assemblage.ENTREES_DU_SOCLE)
    avant = assembler(i0 + s)
    apres = assembler(i0) if math.isfinite(n2) else avant
    nom = (f"K-T({'+' if s > 0 else ''}{virgule(s)} ; {'∞' if not math.isfinite(n2) else int(n2)} ; "
           f"{'dans' if bc2_dans else 'hors'})" + (", puis i_CB,0" if retour else ""))
    return Choc(nom, avant, apres, n2)


def tables_sous_phi(branche, phi: float):
    from nations.moteur.parametres import varier
    tables = branche.ordonnanceur.parametres
    if phi == tables.finances_publiques.phi:
        return tables
    return dataclasses.replace(tables, finances_publiques=varier(tables.finances_publiques, phi=phi))


def choc_k_a(branche, phi: float) -> tuple[Choc, Choc]:
    """(K-A(φ), contrôle sous φ) : r̂* += Δ à l'ouverture du pas 0, −Δ à celle du pas 12,
    Δ = 0,01/(1 + π*) (banc de P_36)."""
    from nations.assemblage import socle as assemblage
    from nations.moteur import ordonnanceur as ordo
    from nations.moteur.phases import PHASES
    m = ml().modules()
    o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(), tables_sous_phi(branche, phi),
                       assemblage.ENTREES_DU_SOCLE)
    delta = m.sc.HAUSSE_DE_TAUX / (1.0 + branche.etat.pi_etoile)
    choc = Choc(f"K-A({phi:g})", o, o, math.inf, ((0, delta), (m.sc.TOURS_DU_CHOC, -delta)))
    return choc, Choc(f"sans choc (φ = {phi:g})", o, o, math.inf)


def series_88(traj: Trajectoire):
    """Grandeur → `Serie` : celles de `mesures_longues.series`, plus i_CB et C/PIB."""
    M = ml()
    rendus = M.series(traj.en_ml())
    for nom in ("i_CB", "C/PIB"):
        rendus[nom] = M.Serie(0, np.array(traj.releve.variables[nom]))
    return rendus


# --------------------------------------------------------------------------
# Formes fermées
# --------------------------------------------------------------------------


def base_fermee(branche, phi: float = 1.0):
    return dataclasses.replace(branche.sentier.par, pi_cible=PI, n_a=N_A, rbar=0.01, phi=phi)


def valeurs_fermees(base, e) -> dict[str, float]:
    es = ml().modules().socle.script()
    a = es.allocations_alpha(e, N_A)
    return {"i_CB": e["i_CB"], "B2": a["tu"], "T^cou/PIB": a["T^cou/PIB"], "C/PIB": a["C/PIB"],
            "K^vol/(n_a y)": a["K^vol/(n_a y)"], "I^vol/y": a["I^vol/y"]}


def forme_fermee(branche, a: float) -> dict[str, float]:
    """Forme fermée sous φ = 1 en a·θ_G0 : r̂* (racine unique de C51) et valeurs, contrôle de
    domaine exigé (`HorsDomaine` sinon)."""
    es = ml().modules().socle.script()
    base = base_fermee(branche)
    e0 = es.etat_stationnaire(base)
    res = es.resoudre_alpha(base, a * e0["theta_G"], es.normes_de(e0))
    r = es.racine_unique(res, f"θ_G × {a}, ζ = {base.zeta:g}")["r"]
    e1 = es.etat_stationnaire(base, r_neutre=r, **es.normes_de(e0), controler=True)
    return {"r̂*": r, **valeurs_fermees(base, e1), "θ_G0": e0["theta_G"], "r̄": base.rbar}


def forme_fermee_de_reference(branche) -> dict[str, float]:
    """Forme fermée en θ_G0 (r̂ = r̄) : comparateur du contrôle de définition."""
    es = ml().modules().socle.script()
    base = base_fermee(branche)
    e = es.etat_stationnaire(base)
    return {"r̂*": base.rbar, **valeurs_fermees(base, e), "θ_G0": e["theta_G"]}


def base_et_reference(branche, phi: float):
    """(base de la forme fermée sous φ, état en θ_G0)."""
    es = ml().modules().socle.script()
    base = base_fermee(branche, phi)
    return base, es.etat_stationnaire(base)


def racines_toutes(branche, a: float, phi: float):
    """Racines de θ_G(r̂) = a·θ_G0 sur [−60 % ; 100 %] (sans `racine_unique`)."""
    es = ml().modules().socle.script()
    base, e0 = base_et_reference(branche, phi)
    return es.resoudre_alpha(base, a * e0["theta_G"], es.normes_de(e0))


def lignes_phi_nul(branche, sortie: list[str]) -> None:
    """φ = 0 (P563) : racines de la forme fermée, appartenance à C51, dθ_G/dr̂ en la racine et,
    dans C51, i_CB, tu et C/PIB ; maximum de θ_G/θ_G0 sur la grille de `racines_balayage`. Libellé :
    `LIBELLE_PHI_NUL` pour une racine dans C51 dont le contrôle de domaine est tenu,
    `LIBELLE_REFUSEE` pour une racine dans C51 qu'il refuse (#278), `LIBELLE_HORS_C51` hors de C51
    (D-88-3)."""
    es = ml().modules().socle.script()
    zeta = branche.sentier.par.zeta
    base, e0 = base_et_reference(branche, 0.0)
    theta = [es._theta_alpha(base, r, es.normes_de(e0)) for r in GRILLE_BALAYAGE]
    k = max((i for i, x in enumerate(theta) if not math.isnan(x)), key=lambda i: theta[i])
    sortie.append(f"  φ = 0, ζ = {zeta:g} : θ_G0 = {e0['theta_G']:.12g} ; max θ_G/θ_G0 sur la grille de "
                  f"`racines_balayage` (0,1 point) = {theta[k] / e0['theta_G']:.6f} à r̂ = "
                  f"{100 * GRILLE_BALAYAGE[k]:.1f} %")
    for a in FACTEURS:
        res = racines_toutes(branche, a, 0.0)
        if not res["racines"]:
            sortie.append(f"    θ_G × {virgule(a)} : aucune racine sur [−60 % ; 100 %]")
        for pole in res["poles"]:
            sortie.append(f"    θ_G × {virgule(a)} : pôle à r̂ = {100 * pole:.6f} %")
        for x in res["racines"]:
            r = x["r"]
            dans = any(y is x for y in res["dans_domaine"])
            d = ((es._theta_alpha(base, r + PAS_DERIVEE, es.normes_de(e0))
                  - es._theta_alpha(base, r - PAS_DERIVEE, es.normes_de(e0))) / (2 * PAS_DERIVEE))
            texte = (f"    θ_G × {virgule(a)} : r̂ = {100 * r:.6f} % ; dθ_G/dr̂ = {d:+.4f} (point par point, "
                     f"signe {'+' if d > 0 else '−'}) ; dans C51 : {'oui' if dans else 'non'}")
            libelle = LIBELLE_PHI_NUL if dans else LIBELLE_HORS_C51
            if dans:
                try:
                    e1 = es.etat_stationnaire(base, r_neutre=r, **es.normes_de(e0), controler=True)
                    v = valeurs_fermees(base, e1)
                    texte += (f" ; contrôle de domaine tenu ; i_CB = {100 * v['i_CB']:.6f} % ; tu = "
                              f"{v['B2']:.8f} ; C/PIB = {v['C/PIB']:.8f} ; T^cou/PIB = "
                              f"{zero_positif(v['T^cou/PIB']):.3e}")
                except es.HorsDomaine as exc:
                    texte += f" ; refusée par le contrôle de domaine ({exc})"
                    libelle = LIBELLE_REFUSEE
            sortie.append(f"{texte} ; {libelle}")


# --------------------------------------------------------------------------
# #88 : une branche (ζ)
# --------------------------------------------------------------------------


@dataclass
class Bilan:
    """Agrégats d'une branche ζ : statuts, conditions d'arrêt, contrôle sans choc, trajectoires
    K-Gp (a → trajectoire), cinq grandeurs du contrôle au pas 0, θ_G0 (table, forme fermée)."""

    statuts: list
    arrets: list
    controle: Trajectoire | None
    trajectoires: dict
    pas_zero: dict
    theta_G0: tuple


def executer_branche(zeta: float, court: bool, sortie: list[str], nb_pas_total: list) -> Bilan:
    """Contrôle sans choc et chocs K-Gp(a) de la branche ζ ; jugements de #88. Conditions d'arrêt
    (§ 13) : 2 et 6 à chaque ζ ; 4 à ζ = 8 seulement (à ζ = 4 : publiées et signalées) ; 5 : « non
    tenu », signalé, sans arrêt."""
    M = ml()
    m = M.modules()
    verdict = zeta == ZETA_VERDICT
    branche = m.rs.construire(PI, M.valeurs_absolues(FACTEURS_DE_BRANCHE[zeta]))
    nom = NOMS_DE_BRANCHE[zeta]
    r_bar = float(branche.sentier.par.rbar)
    sortie.append(f"=== #88, ζ = {zeta:g} ({LIBELLES_DE_BRANCHE[zeta]}) " + ("(verdict)" if verdict
                                                         else "(sensibilité, hors verdict)"))
    if court:
        racine, pi_lu = M.Racine(M.T_DEMI_COURT, None, "déclarée (mode court)"), None
        H = M.horizon(racine, K_DEMI_VIES, 0)
    else:
        racine, pi_lu = M.racine_de_la_branche(FACTEURS_DE_BRANCHE[zeta], PI, nom)
        H = H_DECLARES_88[zeta]
        M.controler_horizon(H, racine, K_DEMI_VIES)
    T, Tp = H - 1, H - 1 - racine.D
    sortie.append(f"  racine : {M.ligne_de_racine(racine, H, pi_lu)} ; T = {T} ; T′ = {Tp} ; "
                  f"T′ − W − ℓ = {Tp - racine.W - racine.ell}")
    ref = forme_fermee_de_reference(branche)
    statuts, arrets, signales, trajs, fermees = [], [], [], {}, {}

    def condition_4(texte):
        (arrets if verdict else signales).append(f"condition d'arrêt 4 : {texte}")

    for a in FACTEURS:
        if (zeta, a) in NON_EXECUTES:
            res = racines_toutes(branche, a, 1.0)
            n = len(res["dans_domaine"])
            sortie.append(f"  forme fermée (φ = 1), θ_G × {virgule(a)} : racines "
                          f"{[round(100 * x['r'], 6) for x in res['racines']]} % ; {n} racine(s) dans C51 : "
                          "non exécuté (aucun comparateur, D-88-2)")
            if n:
                arrets.append(f"condition d'arrêt 1 : θ_G × {virgule(a)}, ζ = {zeta:g} : {n} racine(s) dans C51, "
                              "écart à D-88-2 (non exécuté)")
            continue
        f = forme_fermee(branche, a)
        fermees[a] = f
        sortie.append(f"  forme fermée (φ = 1), θ_G × {virgule(a)} : r̂* = {f['r̂*']:.12g} (racine unique dans "
                      "C51) ; contrôle de domaine tenu ; " + " ; ".join(
                          f"{g} = {f[g]:.12g}" for g in GRANDEURS_88[1:] + PUBLIEES_88)
                      + " ; gain de long terme Δθ_G/(r̂ − r̄) = "
                      f"{gain_de_long_terme((a - 1.0) * f['θ_G0'], f['r̂*'] - f['r̄']):.6f}")

    # Contrôle sans choc : contrôle de définition (§ 4) et plancher numérique.
    ctrl = derouler(sans_choc(branche), branche.etat, H, r_bar)
    nb_pas_total.append(("sans choc", zeta, ctrl.executes))
    sortie.append(f"--- ζ = {zeta:g}, contrôle sans choc, {H} pas")
    r_ctrl = M.resumer(ctrl.en_ml(), racine, H, m)
    sortie.extend(M.lignes_de_trajectoire(r_ctrl, pi_lu, m))
    if r_ctrl.arret is not None or r_ctrl.c1:
        condition_4(f"contrôle sans choc, ζ = {zeta:g} : arrêt ou événement de C1")
    if not r_ctrl.b19[1]:
        statuts.append("non tenu")
        signales.append(f"condition 5 : contrôle sans choc, ζ = {zeta:g} : B19 non tenu")
    pas_zero = {}
    if ctrl.arret is None:
        sers = series_88(ctrl)
        pas_zero = {g: sers[g](0) for g in GRANDEURS_88}
        planchers = []
        for g in GRANDEURS_88 + PUBLIEES_88:
            s = sers[g]
            x0 = s(s.premier)
            planchers.append((float(np.max(np.abs(s.valeurs - x0))) / max(abs(x0), M.PLANCHER), g))
        pire = max(planchers)
        sortie.append(f"  plancher numérique (max_t |x_t − x_0|/max(|x_0| ; 0,01)) : pire {pire[0]:.3e} "
                      f"({pire[1]})")
        ecarts = {g: ecart_relatif(pas_zero[g], ref[g]) for g in GRANDEURS_88}
        sortie.append("  contrôle de définition au pas 0 (forme fermée en θ_G0, même d, 1e−10) : " + " ; ".join(
            f"{g} : moteur {pas_zero[g]:.15g}, forme fermée {ref[g]:.15g}, d = {ecarts[g]:.1e}"
            for g in GRANDEURS_88))
        if not all(e <= SEUIL_DEFINITION for e in ecarts.values()):
            sortie.append("  contrôle de définition NON TENU : arrêt sans verdict")
            arrets.append(f"condition d'arrêt 2 : contrôle de définition non tenu, ζ = {zeta:g}")
    else:
        arrets.append(f"condition d'arrêt 2 : contrôle de définition impossible (arrêt), ζ = {zeta:g}")

    # Chocs K-Gp(a).
    for a, f in fermees.items():
        traj = derouler(choc_k_gp(branche, a), branche.etat, H, r_bar)
        nb_pas_total.append((traj.nom, zeta, traj.executes))
        trajs[a] = traj
        sortie.append(f"--- ζ = {zeta:g}, {traj.nom}, {H} pas")
        r = M.resumer(traj.en_ml(), racine, H, m)
        sortie.extend(M.lignes_de_trajectoire(r, pi_lu, m))
        if r.arret is not None or r.c1:
            condition_4(f"{traj.nom}, ζ = {zeta:g} : arrêt ou événement de C1")
        if not r.b19[1]:
            statuts.append("non tenu")
            signales.append(f"condition 5 : {traj.nom}, ζ = {zeta:g} : B19 non tenu")
        sers = series_88(traj) if traj.arret is None else {}
        for g in GRANDEURS_88:
            s = sers.get(g)
            b = (M.arrivee(s, T, racine) if s is not None
                 else M.Arrivee(*([math.nan] * 5), T, Tp, (None, None), "arrêt du moteur"))
            j = M.juger(b, None, SEUIL_88, ferme=f[g])
            statuts.append(j.statut)
            texte = M.ligne_de_jugement(f"  [#88] {g} contre la forme fermée (1e−6)", j, racine.t_demi, None)
            sortie.append(texte + f" ; x_b(T′) = {_f(b.x_Tp, '.12g')} ; x_0 = {_f(pas_zero.get(g), '.12g')}")
            # Un statut « arrêt… » est compté par `agreger` : seule la ligne de la trajectoire entre dans
            # les conditions d'arrêt ; « non concluant (racine) » n'est pas un arrêt pour `agreger`.
            if j.statut == "non concluant (racine)":
                condition_4(f"{traj.nom}, ζ = {zeta:g}, {g} : {j.statut}")
            elif j.statut.startswith("arrêt") and traj.arret is None:
                # Domaine d'enveloppe vide ou valeur non finie sans arrêt du moteur : ligne du § 13,
                # condition 4, publiée sans entrer dans `arrets` (décompte de S2 par `agreger`).
                texte = f"condition d'arrêt 4 : {traj.nom}, ζ = {zeta:g}, {g} : {j.statut}"
                if verdict:
                    sortie.append(f"  {texte} : rapport au mainteneur")
                else:
                    signales.append(texte)
        if traj.arret is not None:
            continue
        for g in PUBLIEES_88:
            x = sers[g](T)
            sortie.append(f"  {g} à l'arrivée (publié sans seuil) : x_b(T) = {x:.12g} ; forme fermée "
                          f"{f[g]:.12g} ; d = {_f(ecart_relatif(x, f[g]))}")
        sortie.append(f"  B7 − π* = {sers['B7'](T) - PI:.3e} ; π^e − π* = {sers['π^e'](T) - PI:.3e} (au pas T, "
                      "publiés sans seuil)")
        r_T = sers["r̂*"](T)
        sortie.append(f"  gain de long terme Δθ_G/(r̂*(T) − r̄) = "
                      f"{gain_de_long_terme((a - 1.0) * f['θ_G0'], r_T - f['r̄']):.6f} point de production par "
                      f"point de taux (forme fermée {gain_de_long_terme((a - 1.0) * f['θ_G0'], f['r̂*'] - f['r̄']):.6f}) ; "
                      f"r̂*(T) − r̄ = {100 * (r_T - f['r̄']):.8f} point")
        for libelle, t in (("H", H), ("H′", H - racine.D)):
            rel, tenu = M.identite_c46(r.r_hat[0], r.r_hat[t], r.a_I,
                                       M.ecart_de_prix(r.prix, 0, r.pi_etoile),
                                       M.ecart_de_prix(r.prix, t, r.pi_etoile))
            if not tenu:
                statuts.append("non tenu")
                signales.append(f"condition 5 : {traj.nom}, ζ = {zeta:g} : identité de C46 à {libelle} non tenue")
            sortie.append(f"  identité de C46 à {libelle} = {t} : écart relatif {rel:.3e} (seuil 1e−6) : "
                          f"{'tenu' if tenu else 'non tenu'}")
        plafond = pas_au_plafond(traj.releve.long.regimes, Tp, T)
        sortie.append(f"  pas au plafond du régime de l'emploi dans [T′ ; T] : {plafond}")
        if plafond:
            arrets.append(f"condition d'arrêt 6 : {traj.nom}, ζ = {zeta:g} : {plafond} pas au plafond dans [T′ ; T]")
        if a == 1.01 and verdict and not court:
            for libelle, publie in PUBLIES_S2.items():
                x = (100 * (sers["r̂*"](PAS_NON_REGRESSION) - f["r̄"]) if libelle.startswith("r̂*")
                     else 100 * sers["T^cou/PIB"](PAS_NON_REGRESSION))
                ecart, seuil, tenu = m.rs.comparer(publie, x)
                sortie.append(f"  non-régression au pas {PAS_NON_REGRESSION} : {libelle} = {x:.10f} ; publié par S2 "
                              f"{publie} ; écart {ecart:+.1e} (seuil {seuil:.1e}) : {'tenu' if tenu else 'NON TENU'}")
                if not tenu:
                    arrets.append(f"condition d'arrêt 3 : non-régression au pas {PAS_NON_REGRESSION} ({libelle})")
            sortie.append(f"  d(r̂*) au pas {PAS_5500} (tour 5 500) contre la forme fermée : "
                          f"{ecart_relatif(sers['r̂*'](PAS_5500), f['r̂*']):.3e}")
    for texte in signales:
        sortie.append(f"  signalé : {texte}")
    theta = (branche.ordonnanceur.parametres.finances_publiques.theta_G, ref["θ_G0"])
    return Bilan(statuts, arrets, ctrl, trajs, pas_zero, theta)


# --------------------------------------------------------------------------
# #111 : lectures et contrôles de composition
# --------------------------------------------------------------------------


# (nom, définition, valeur au pas t, écart relatif ?, décalage publié)
def _r_hat_ouverture(traj, t):
    return traj.releve.long.r_hat[t]


LECTURES_111 = (
    ("g", "glissement P_t/P_{t−12} − 1 (registre, phase 5), fraction par an", lambda tr, t: tr.glissement(t),
     False),
    ("i_CB", "taux directeur du pas, fraction par an", lambda tr, t: tr.releve.variables["i_CB"][t], False),
    ("i^règle − i_CB", "prescription moins taux du pas, fraction par an",
     lambda tr, t: tr.releve.variables["i_regle"][t] - tr.releve.variables["i_CB"][t], False),
    ("r̂* d'ouverture", ("taux neutre de l'état d'ouverture exécuté du tour (sous K-A, Δ compris aux tours "
                         "1 à 12 ; au pas 12, hors des tours déclarés, état avant le retrait de Δ), fraction "
                         "par an"), _r_hat_ouverture, False),
    ("p", "prix du pas, u.m. par u.v.", lambda tr, t: tr.releve.variables["p"][t], True),
    ("y", "production du pas, u.v.", lambda tr, t: tr.releve.variables["y"][t], True),
    ("YD", "revenu disponible du pas (YD_m1 de l'état t + 1), u.m.", lambda tr, t: tr.releve.variables["YD"][t],
     True),
    ("C^vol", "consommation en volume du pas, u.v.", lambda tr, t: tr.releve.variables["C_vol"][t], True),
    ("T^cou/PIB", "couverture du pas sur PIB du pas (lignes 1 à 4), fraction du PIB",
     lambda tr, t: tr.releve.long.extras["T^cou/PIB"][t], False),
)


def lignes_de_lectures(choc: Trajectoire, ctrl: Trajectoire, r_bar: float, sortie: list[str]) -> None:
    """Lectures de #111 aux tours déclarés : choc, contrôle, écart (points ou %, `ecart_lu`)."""
    for n in TOURS_111:
        t = n - 1
        if t >= choc.nb_pas:
            continue
        if t >= choc.executes or t >= ctrl.executes:
            sortie.append(f"  tour {n} (pas {t}) : non mesurable (trajectoire arrêtée)")
            continue
        for nom, _, valeur, relatif in LECTURES_111:
            x, xc = valeur(choc, t), valeur(ctrl, t)
            ecart = ecart_lu(x, xc, relatif)
            texte = (f"  tour {n} (pas {t}), {nom} : choc {x:.12g} ; contrôle {xc:.12g} ; écart "
                     f"{ecart:+.6e} {'%' if relatif else 'point'}")
            if nom == "g":
                texte += f" ; g − π* (choc) = {100 * (x - PI):+.6f} point"
            if nom == "r̂* d'ouverture":
                texte += f" ; r̂* − r̄ (choc) = {100 * (x - r_bar):+.6f} point"
            sortie.append(texte)
    t = TOUR_DE_LA_MEMOIRE - 1
    if choc.nb_pas < t:
        return
    if choc.executes < t or ctrl.executes < t:
        sortie.append(f"  ouverture du tour {TOUR_DE_LA_MEMOIRE} : non mesurable (trajectoire arrêtée)")
    else:
        x, xc = _r_hat_ouverture(choc, t), _r_hat_ouverture(ctrl, t)
        sortie.append(f"  ouverture du tour {TOUR_DE_LA_MEMOIRE} (état {t}), r̂* : choc {100 * x:.6f} % ; contrôle "
                      f"{100 * xc:.6f} % ; écart {100 * (x - xc):+.6e} point ; r̂* − r̄ (choc) = "
                      f"{100 * (x - r_bar):+.6f} point")


def lignes_de_trajectoire_111(traj: Trajectoire, m, sortie: list[str]) -> None:
    M = ml()
    sortie.append(f"  pas exécutés : {traj.executes} sur {traj.nb_pas}"
                  + (f" ; ARRÊT : {type(traj.arret).__name__} : {traj.arret}" if traj.arret else ""))
    c1 = traj.releve.long.c1
    sortie.append(f"  C1 : {sum(n for n, _ in c1.values())} événement(s)" + "".join(
        f" ; {cat} : {n} (premier au pas {p})" for cat, (n, p) in sorted(c1.items())))
    b19 = M.controle_b19(traj.en_ml())
    sortie.append(f"  B19 : max |x|/S^CB = {b19[0]:.3e} (seuil 1e−12) : {'tenu' if b19[1] else 'non tenu'}")
    regimes = traj.releve.long.regimes
    sortie.append(f"  régime de l'emploi : {m.f2.texte_du_parcours(m.f2.parcours(regimes, len(regimes)))}")


def comparer_au_bit(a, b, n: int) -> bool:
    """Les n premières valeurs de `a` et `b` existent et sont égales au bit."""
    return len(a) >= n and len(b) >= n and au_bit(a[:n]) == au_bit(b[:n])


def controle_i(branche, traj_gp: Trajectoire, nb: int, nb_pas_total: list) -> tuple[bool, str]:
    """(i) K-Gp(1,01) contre le choc (Gp) de `mesures_longues`, au bit, sur `nb` pas : extras,
    P_t, r̂*_t, régimes, séries du test zéro."""
    M = ml()
    ref = M.derouler(M.REFERENCE, branche, "Gp", nb)
    nb_pas_total.append(("contrôle (i) : (Gp) de `mesures_longues`", 8.0, len(ref.releve.r_hat) - 1))
    if ref.arret is not None or traj_gp.executes < nb:
        return False, "arrêt"
    a, b = traj_gp.releve.long, ref.releve
    tenu = (all(comparer_au_bit(a.extras[k], b.extras[k], nb) for k in b.extras)
            and comparer_au_bit(a.prix, b.prix, nb + 13) and comparer_au_bit(a.r_hat, b.r_hat, nb + 1)
            and a.regimes[:nb] == b.regimes[:nb])
    for nom in M.GRANDEURS_JUGEES + M.B19_NULLES:
        if nom in b.extras:
            continue
        sa = [x for t, x in a.serie.serie(nom) if t < nb]
        sb = [x for t, x in b.serie.serie(nom) if t < nb]
        tenu = tenu and au_bit(sa) == au_bit(sb)
    return tenu, f"{nb} pas"


def controle_ii(choc: Trajectoire, ctrl: Trajectoire, nb: int, nb_pas_total: list) -> tuple[bool, str]:
    """(ii) K-T(−0,01 ; ∞ ; hors) et contrôle contre `trajectoires_e8b`, au bit, sur `nb` pas
    (P_t, i_CB, i^règle, r̂*), et g_119 − π* contre la valeur publiée de E-8b."""
    M = ml()
    (rc, arret), (rk, arret_c), _ = M.trajectoires_e8b(nb)
    nb_pas_total.append(("contrôle (ii) : `trajectoires_e8b`, choc et contrôle", 8.0, len(rc.i_cb) + len(rk.i_cb)))
    if arret is not None or arret_c is not None or choc.executes < nb or ctrl.executes < nb:
        return False, "arrêt"
    tenu = True
    for tr, ref in ((choc, rc), (ctrl, rk)):
        tenu = tenu and comparer_au_bit(tr.releve.long.prix, ref.prix, nb + 13)
        tenu = tenu and comparer_au_bit(tr.releve.variables["i_CB"], ref.i_cb, nb)
        tenu = tenu and comparer_au_bit(tr.releve.variables["i_regle"], ref.i_regle, nb)
        tenu = tenu and comparer_au_bit(tr.releve.long.r_hat, ref.r_hat, nb + 1)
    texte = f"{nb} pas"
    if nb > PAS_E8B_TOUR_120:
        x = 100 * (choc.glissement(PAS_E8B_TOUR_120) - PI)
        ecart, seuil, egal = M.modules().rs.comparer(VALEUR_E8B_TOUR_120, x)
        tenu = tenu and egal
        texte += (f" ; g_119 − π* = {x:.6f} point, publié {VALEUR_E8B_TOUR_120} (écart {ecart:+.1e}, seuil "
                  f"{seuil:.1e}) : {'égal' if egal else 'DIFFÉRENT'}")
    return tenu, texte


def p36(choc: Trajectoire, ctrl: Trajectoire) -> float:
    t = ml().modules().sc.PAS_DE_P36
    return 100.0 * (choc.releve.variables["p"][t] / ctrl.releve.variables["p"][t] - 1.0)


def controle_iii(phi: float, valeur: float, nb_pas_total: list) -> tuple[bool, str]:
    """(iii) P_36 de K-A(φ) contre le banc de P_36 (`_hausse_de_taux_d_un_point`), au bit."""
    m = ml().modules()
    socle, sc = m.socle, m.sc
    sentier = socle.sentier(PI)
    tables = socle.parametres_du_sentier(sentier) if phi == 1.0 else sc._sous_phi_nul(socle, sentier)
    c, s, _, arret = sc._hausse_de_taux_d_un_point(socle, sentier, tables, () if phi == 1.0 else ("phi",))
    nb_pas_total.append((f"contrôle (iii) : banc de P_36, φ = {phi:g}", 8.0, len(c.pas) + len(s.pas)))
    if arret is not None:
        return False, f"banc : {arret}"
    t = sc.PAS_DE_P36
    ref = 100.0 * (s.pas[t]["variables"]["p"] / c.pas[t]["variables"]["p"] - 1.0)
    return float(ref).hex() == float(valeur).hex(), f"P_36 = {valeur:+.6e} % ; banc {ref:+.6e} %"


def executer_111(court: bool, h_court: int | None, ctrl8: Trajectoire, traj_gp: Trajectoire | None,
                 sortie: list[str], nb_pas_total: list) -> bool:
    """Trajectoires de #111 et contrôles de composition (i) à (iii) ; rend True si tenus."""
    M = ml()
    m = M.modules()
    branche = m.rs.construire(PI, {})
    r_bar = float(branche.sentier.par.rbar)

    def nb(n):
        return min(n, h_court) if court else n

    baisse, hausse = m.t78.BAISSE_TENUE, m.sc.HAUSSE_DE_TAUX
    pas_p36 = m.sc.PAS_DE_P36
    nb_p36 = pas_p36 + 1
    sortie.append("=== #111, lectures aux tours déclarés (choc, contrôle apparié, écart ; tour n = pas n − 1, "
                  "lecture ponctuelle)")
    sortie.append("  définitions : " + " ; ".join(f"{nom} : {d}" + (" (écart relatif 100 (x^choc/x^c − 1), %)"
                                                                     if rel else " (écart 100 (x^choc − x^c), "
                                                                     "points)")
                                                  for nom, d, _, rel in LECTURES_111))
    composition = []
    if traj_gp is not None:
        sortie.append(f"--- {traj_gp.nom}, ζ = 8 (trajectoire de #88), contrôle sans choc de ζ = 8 : S-01, S-02, "
                      "F8-03, F9-08")
        lignes_de_lectures(traj_gp, ctrl8, r_bar, sortie)
    trajs = {}
    for cle, (s, n2, dans, n, refs) in {
        "E-8b": (-baisse, math.inf, False, NB_PAS_E8B, "S-12, S-13, F8-04, F9-05, F9-09"),
        "56B": (hausse, NB_PAS_56B, False, NB_PAS_56B, "F8-06 (#56 (B), P_120 et glissement, sans verdict)"),
        "mémoire": (-baisse, NB_PAS_56B, True, NB_PAS_MEMOIRE, "S-17, F8-07 (mémoire de r̂*)"),
    }.items():
        choc = choc_k_t(branche, s, n2, dans, nb(n) > n2)
        traj = derouler(choc, branche.etat, nb(n), r_bar)
        nb_pas_total.append((traj.nom, 8.0, traj.executes))
        trajs[cle] = traj
        sortie.append(f"--- {traj.nom}, {nb(n)} pas, i_CB,0 = {100 * i_cb_0(branche):.6f} %, contrôle sans choc de "
                      f"ζ = 8 : {refs}")
        lignes_de_trajectoire_111(traj, m, sortie)
        lignes_de_lectures(traj, ctrl8, r_bar, sortie)
    ka = {}
    for phi in (1.0, 0.0):
        choc, controle = choc_k_a(branche, phi)
        traj = derouler(choc, branche.etat, nb_p36, r_bar)
        nb_pas_total.append((traj.nom, 8.0, traj.executes))
        if phi == 1.0:
            ctrl = ctrl8
        else:
            ctrl = derouler(controle, branche.etat, nb_p36, r_bar)
            nb_pas_total.append((ctrl.nom, 8.0, ctrl.executes))
        ka[phi] = (traj, ctrl)
        refs = "F8-05 (P_36), F9-02, F9-16 (tour 1)" if phi == 1.0 else "S-21 (YD, tour 12), F9-02"
        sortie.append(f"--- {traj.nom}, {nb_p36} pas, contrôle {'sans choc de ζ = 8' if phi == 1.0 else ctrl.nom} : "
                      f"{refs}")
        lignes_de_trajectoire_111(traj, m, sortie)
        lignes_de_lectures(traj, ctrl, r_bar, sortie)
        if traj.executes > pas_p36 and ctrl.executes > pas_p36:
            sortie.append(f"  P_36 = 100 (p_35^choc/p_35^c − 1) = {p36(traj, ctrl):+.6e} %")

    sortie.append("=== #111, contrôles de composition (inventaire, § 6.5)")
    if traj_gp is not None:
        tenu, texte = controle_i(branche, traj_gp, nb(PAS_CONTROLE_GP), nb_pas_total)
        composition.append(tenu)
        sortie.append(f"  (i) K-Gp(1,01) contre (Gp) de `mesures_longues`, au bit : {texte} : "
                      f"{'tenu' if tenu else 'NON TENU'}")
    else:
        composition.append(False)
        sortie.append("  (i) K-Gp(1,01) non exécutée : NON TENU")
    tenu, texte = controle_ii(trajs["E-8b"], ctrl8, nb(NB_PAS_E8B), nb_pas_total)
    composition.append(tenu)
    sortie.append(f"  (ii) K-T(−0,01 ; ∞ ; hors) et contrôle contre `trajectoires_e8b`, au bit : {texte} : "
                  f"{'tenu' if tenu else 'NON TENU'}")
    for phi, (traj, ctrl) in ka.items():
        if traj.executes > pas_p36 and ctrl.executes > pas_p36:
            tenu, texte = controle_iii(phi, p36(traj, ctrl), nb_pas_total)
        else:
            tenu, texte = False, "arrêt avant le pas 35"
        composition.append(tenu)
        sortie.append(f"  (iii) K-A({phi:g}) contre le banc de P_36, au bit : {texte} : "
                      f"{'tenu' if tenu else 'NON TENU'}")
    sortie.append("  (iv) sortie de `mesures_longues.py --strict` identique à l'octet et (v) deux exécutions "
                  "à empreinte normalisée identique : hors de l'outil (commandes séparées)")
    return all(composition)


# --------------------------------------------------------------------------
# Dérivées (§ 9)
# --------------------------------------------------------------------------


SENS_DES_DERIVEES = (
    "positif : un taux neutre plus haut élève la part de dépense compatible avec l'arrivée (canal S2) ; "
    "négatif : au voisinage de r̄, le canal rentier, financé par le déficit, l'emporte sur S2 ; dérivées "
    "locales en r̄ = 1 %, distinctes de dθ_G/dr̄ entre archétypes")


def lignes_de_derivees(sortie: list[str]) -> None:
    m = ml().modules()
    es = m.socle.script()
    calc = es.Calculs(m.socle.sentier(PI).par)
    sortie.append("=== dérivées à i^ref et à norme tenus (`_derivee_norme_tenue`, `_hausse_d_un_point`)")
    for phi in (1.0, 0.0):
        for zeta in (4.0, 8.0):
            sortie.append(f"  φ = {phi:g}, ζ = {zeta:g} : dθ_G/dr̂ = {es._derivee_norme_tenue(calc, phi, zeta):+.6f} "
                          f"point de production par point de taux ; θ_G(r̄ + 1 pt) − θ_G(r̄) = "
                          f"{es._hausse_d_un_point(calc, phi, zeta):+.6f} point")
    sortie.append(f"  sens : {SENS_DES_DERIVEES}")


# --------------------------------------------------------------------------
# Entrée
# --------------------------------------------------------------------------


def executer(argv) -> tuple[list[str], int]:
    """Lignes publiées (les deux dernières : empreintes des précédentes) et code de sortie."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--court", action="store_true", help="essai de la chaîne, horizons fictifs")
    parser.add_argument("--strict", action="store_true",
                        help="code 1 si non tenu, 2 si non concluant, arrêt ou composition non tenue")
    args = parser.parse_args(argv)
    M = ml()
    debut = time.perf_counter()
    durees = []
    sortie = [(f"Trajectoires après choc (#88, partie J3 ; #111), π̄ = 2 %, φ = 1 (K-A(0) : φ = 0) ; k = "
               f"{K_DEMI_VIES} ; seuil {f"{SEUIL_88:g}".replace("e-0", "e−")} au sens large ; plancher {virgule(M.PLANCHER)} ; MARGE = "
               f"{virgule(M.MARGE)} ; KAPPA_MIN = {virgule(M.KAPPA_MIN)}")]
    sortie.append("grandeurs jugées de #88 : " + " ; ".join(f"{g} : {d}" for g, d in DEFINITIONS_88.items()))
    h_court = None
    if args.court:
        h_court = M.horizon(M.Racine(M.T_DEMI_COURT, None, "déclarée"), K_DEMI_VIES, 0)
        sortie.append(f"mode court : t½ déclarée {M.T_DEMI_COURT:g} pas, sans lecture de racine, H = {h_court} ; "
                      "essai de la chaîne, aucun verdict")
    nb_pas_total: list = []

    t0 = time.perf_counter()
    m = M.modules()
    controler_grille()
    sortie.append("=== #88, φ = 0 (P563 : exclu du jugement dynamique ; forme fermée seule)")
    for zeta in ZETAS:
        lignes_phi_nul(m.rs.construire(PI, M.valeurs_absolues(FACTEURS_DE_BRANCHE[zeta])), sortie)
    lignes_de_derivees(sortie)
    durees.append(("formes fermées et dérivées", time.perf_counter() - t0))

    bilans = {}
    for zeta in ZETAS:
        t0 = time.perf_counter()
        bilans[zeta] = executer_branche(zeta, args.court, sortie, nb_pas_total)
        durees.append((f"#88, ζ = {zeta:g}", time.perf_counter() - t0))

    # Égalité des états résolus (§ 3).
    b8, b4 = bilans[8.0], bilans[4.0]
    egaux = (au_bit(b8.theta_G0) == au_bit(b4.theta_G0) and b8.pas_zero.keys() == b4.pas_zero.keys()
             and all(float(b8.pas_zero[g]).hex() == float(b4.pas_zero[g]).hex() for g in b8.pas_zero)
             and bool(b8.pas_zero))
    sortie.append(f"=== égalité au bit des états résolus à ζ = 4 et 8 (θ_G0 de la table et de la forme fermée, "
                  f"cinq grandeurs au pas 0) : {'tenue' if egaux else 'NON TENUE'} (θ_G0 = {b8.theta_G0[0]!r})")
    arrets = list(b8.arrets) + list(b4.arrets)
    if not egaux:
        arrets.append("condition d'arrêt 7 : états résolus différents à ζ = 4 et 8")

    t0 = time.perf_counter()
    composition = executer_111(args.court, h_court, b8.controle, b8.trajectoires.get(1.01), sortie,
                               nb_pas_total)
    durees.append(("#111", time.perf_counter() - t0))

    for texte in arrets:
        sortie.append(f"  {texte} : rapport au mainteneur")
    sortie.append(f"ζ = 4 (sensibilité, hors verdict) : {len(b4.statuts)} statut(s) ; "
                  + ", ".join(f"{s} : {b4.statuts.count(s)}" for s in sorted(set(b4.statuts)))
                  + f" ; agrégation publiée : {M.agreger(b4.statuts)}")
    sortie.append(f"ζ = 8 : {len(b8.statuts)} statut(s) ; "
                  + ", ".join(f"{s} : {b8.statuts.count(s)}" for s in sorted(set(b8.statuts))))
    verdict = M.agreger(b8.statuts, len(arrets))
    code = 0
    if args.court:
        sortie.append(f"agrégation de l'essai court (aucun verdict) : {verdict}")
        code = 0 if composition else 2
    else:
        sortie.append(f"VERDICT #88 (ζ = 8, φ = 1) : {verdict}")
        code = code_de_sortie(verdict, composition)
    sortie.append(f"contrôles de composition de #111 : {'tenus' if composition else 'NON TENUS'}")

    # Pied.
    sortie.append(f"Commande : uv run python outils/trajectoires_apres_choc.py {shlex.join(argv)}".rstrip())
    sortie.append(f"nombre de pas : {sum(n for _, _, n in nb_pas_total)} ; " + " ; ".join(
        f"{nom} (ζ = {z:g}) : {n}" for nom, z, n in nb_pas_total))
    for nom, d in durees:
        sortie.append(f"Durée : {nom} : {d:.1f} s")
    sortie.append(f"Durée : totale : {time.perf_counter() - debut:.1f} s")
    brute, normalisee = empreintes(sortie)
    sortie.append(f"SHA-256 brute (lignes précédentes) : {brute}")
    sortie.append(f"SHA-256 normalisée (mêmes lignes, durées des lignes « Durée » remplacées par "
                  f"« <durée> s », chiffres LAPACK par la règle R271 étendue ; règle R277-2, #277) : {normalisee}")
    return sortie, (code if args.strict else 0)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    M = ml()
    rs = M._rs()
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
            ArretNoyau, ArretMoteur, M.MesureRefusee, rs.MesureRefusee) as exc:
        print(f"Verdict : non concluant (mesure interrompue : {type(exc).__name__} : {exc})")
        return 2 if "--strict" in argv else 0
    except Exception as exc:  # noqa: BLE001 — constat m1 de l'audit (#274) : une exception non typée sort en code 2
        traceback.print_exc()
        print(f"Verdict : non concluant (exception non typée : {type(exc).__name__} : {exc})")
        return 2
    for ligne in lignes:
        print(ligne)
    return code


if __name__ == "__main__":
    sys.exit(main())

"""Références de non-régression du critère H1 : calcul, écriture, comparaison, journaux (#293, #179).

**Objet.** Ligne H1 de `tab:criteres-j3` : 4 665 valeurs du banc du test zéro (huit blocs réels,
tables T1, normalisation de référence, identifiant « A », sans choc), en trois parties :
- **états** : 49 flottants de `EtatPays` à t = 0, 120 et 720, pour π* = 0, 2 et 10 %, graine 0,
  depuis l'état initial résolu (441 valeurs) ;
- **moyennes, graine 0** : 32 grandeurs B1 à B26 de `GRANDEURS`, 12 blocs de 60 pas, π* = 2 %,
  depuis l'état initial résolu (384 valeurs) ;
- **« état perturbé »** : les mêmes moyennes pour les graines 1 à 10, depuis l'état perturbé aux
  `AMPLITUDES_F2` (3 840 valeurs ; ADR 0019, point 28.4). Aucun état perturbé n'est enregistré.
Le script compose `nations.scenarios`, l'ordonnanceur et `SerieDuTestZero` ; il ne recopie aucune
formule. Critères écrits avant l'essai, approuvés par le mainteneur le 23/12/2026 (PR #294).

**Classes**, fixées par la définition de la grandeur, jamais par la valeur ou l'écart observés :
- O, ordinaire (3 675 valeurs) : |x − x_ref| ≤ 1e−10 × |x_ref| ;
- Z, zéro par règle (576) : x = 0 exactement, −0 admis ;
- E, écart (414) : |x − x_ref| ≤ 1e−10 × max(|x_ref| ; E), E échelle déclarée.
Écart normalisé publié : |x − x_ref| rapporté à |x_ref| (O) ou à max(|x_ref| ; E) (E), 0 ou infini
(Z). Une valeur non finie est hors critère. Changer une classe ou une échelle demande l'accord du
mainteneur ; elles sont portées par le document et déclarées ici, une différence est refusée.

**Structure.** Tout ce qui n'est ni une valeur ni une métadonnée est comparé à l'identique au
document attendu (`squelette`) : clés, pas, graines, identifiant, version du schéma, bornes et
nombre de valeurs des blocs, absence de pas sans objet et de valeur à S^CB nulle, unités,
dénominateurs, fenêtres, classes, échelles. Une clé absente, en trop ou en double est nommée. Le
texte d'une `definition` est publié, compris dans l'empreinte, mais non comparé.

**Gardes d'écriture d'une référence** (refus, jamais de reclassement) : valeur non finie ; valeur Z
non nulle ; valeur O de valeur absolue inférieure à 1e−3 dans son unité. Elles s'appliquent aussi
à la référence reçue par une comparaison, qui n'est alors pas tenue ; le défaut nomme la garde.

**Empreinte** : SHA-256 du document en JSON, métadonnées vidées. Les flottants sont écrits par leur
`repr`, relu au bit.

**Commandes** (`uv run python outils/regenerer_references.py …`) :
- sans option : calcule le document, publie l'empreinte et les gardes ; `--sortie FICHIER` l'écrit,
  hors de `tests/references/` ;
- `--comparer REFERENCE` : calcule et compare à un document ;
- `--publier` : étape de CI au lancement manuel ; écrit sur la sortie standard, sous une forme que
  `--journaux` reconstitue à l'octet, le document et la sortie standard
  d'`outils/etat_stationnaire.py` (#179), avec leurs empreintes, l'image et le processeur, puis
  fait le contrôle de `--controler-script` sur cette sortie, sans relancer le script ;
- `--controler-script` : étape de CI des autres passages ; exige que la sortie standard
  d'`outils/etat_stationnaire.py` soit identique à l'octet à `tests/references/etat_stationnaire.txt`,
  avec le code 0, et refuse une sortie vide. Ne vaut que sur la plateforme de référence ;
- `--journaux CHEMIN…` : relève la campagne dans les journaux bruts du job « Tests » (fichiers, ou
  répertoires de `*.txt`) ; la référence est l'exécution de plus petit numéro ;
  `--extraire REPERTOIRE` écrit aussi les documents reconstitués ;
- `--ecrire-reference JOURNAL` : **écrit `tests/references/`**, document et sortie du script
  ensemble, depuis le journal d'une exécution de la plateforme de référence (ADR 0003, point 4).
  Réservé à la session principale, après visa du mainteneur (CLAUDE.md, « Changements de
  résultats »).

**Calcul en échec** : un arrêt du moteur, une valeur non finie ou toute autre exception est publié
par `--publier` en une ligne « calcul en échec », avec son motif. `--journaux` y lit une mesure, qui
rend H1 non tenu. Une exécution qui n'a publié ni document complet ni cette ligne a été interrompue :
elle est citée, non retenue, et l'empreinte du script qu'elle aurait publiée compte pour #179.

**Codes de sortie** : 0 ; 1 si un critère n'est pas tenu, si une garde refuse, si le calcul échoue
ou si le verdict de #179 est défavorable (plusieurs empreintes, code du script non nul, sortie vide
ou non publiée), ou si la sortie du script diffère de sa référence ; 2 si l'entrée est refusée,
si l'écriture des références échoue ou si la campagne ne compte pas dix exécutions retenues (aucun
verdict).
"""

from __future__ import annotations

import argparse
import base64
import dataclasses
import functools
import hashlib
import importlib.metadata
import importlib.util
import itertools
import json
import math
import os
import platform
import re
import subprocess
import sys
import traceback
import zlib
from pathlib import Path
from typing import NamedTuple

from nations.etat.schema import VARIABLE, VERSION_SCHEMA
from nations.moteur import ordonnanceur as ordo
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES
from nations.observation.observateur import ObservateurNul
from nations.observation.serie_test_zero import (
    GRANDEURS,
    LONGUEUR_DU_BLOC,
    SUR_12_TOURS,
    SerieDuTestZero,
)
from nations.scenarios import initial
from nations.scenarios import perturbation as pert

RACINE = Path(__file__).resolve().parents[1]
REPERTOIRE_DES_REFERENCES = RACINE / "tests" / "references"
NOM_DE_LA_REFERENCE = "test_zero.json"
NOM_DU_TEXTE = "etat_stationnaire.txt"  # sortie du script d'état stationnaire (#179)
FORMAT = "nations/references/1"

# --------------------------------------------------------------------------
# Liste fermée, classes et échelles
# --------------------------------------------------------------------------

CIBLES = (0.0, 0.02, 0.10)  # par an
CIBLE_DES_MOYENNES = 0.02  # par an
PAS_DES_ETATS = (0, 120, 720)
NB_BLOCS = 12
NB_PAS = NB_BLOCS * LONGUEUR_DU_BLOC
GRAINE_RESOLUE = 0
GRAINES_PERTURBEES = tuple(range(1, 11))
IDENTIFIANT = "A"

# Champs de l'état enregistrés (37 champs, 49 flottants), dans l'ordre du schéma ; `t`, `graine` et
# `identifiant` sont comparés à l'identique, hors de la liste.
CHAMPS_ENREGISTRES = (
    "registre_prix", "D_H", "D_F", "L", "B_H", "B_Bk", "B_CB", "Res", "L_CB", "M_G", "K", "IN",
    "V_flux_menages", "V_flux_entreprises", "V_flux_banque", "V_flux_banque_centrale",
    "V_flux_etat", "v_e", "IN_vol", "pr", "K_vol", "W", "U", "N", "N_pa", "mu_tilde", "YD_m1",
    "ti", "y_m1", "T_F_m1", "varrho_bar_L", "i_L", "i_D", "pi_e", "r_hat_etoile", "pi_etoile",
    "Y_HS_m1",
)
# Moyennes par bloc enregistrées (32) ; r̂* n'est pas une ligne B, et B25 la contient.
MOYENNES_ENREGISTREES = (
    "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "B11", "B12", "B13", "B14",
    "B15", "B16", "B17", "B18 (i) ϖ_L", "B18 (i) ϖ_D", "B18 (ii) ϖ_L", "B18 (ii) ϖ_D", "B19 M^G",
    "B19 Res (H)", "B19 E^CB", "B19 B_CB", "B19 identité", "B20", "B21", "B22", "B24", "B25",
    "B26",
)
NB_VALEURS = 4665

SEUIL_RELATIF = 1e-10
ORDINAIRE, ZERO, ECART = "O", "Z", "E"
CLASSES = {
    ORDINAIRE: "ordinaire : |x − x_ref| ≤ seuil × |x_ref|",
    ZERO: "zéro par règle : x = 0 exactement (−0 admis)",
    ECART: "écart : |x − x_ref| ≤ seuil × max(|x_ref| ; échelle)",
}
# Zéros qu'une règle du modèle impose et maintient aux tables de référence.
ZEROS_PAR_REGLE = frozenset({
    "B_H", "B_CB", "Res", "V_flux_banque_centrale", "T_F_m1",
    "B19 Res (H)", "B19 E^CB", "B19 B_CB", "B26"})
# Seul champ dont la classe change avec la cible : π* recopiée à chaque pas (BC4), nulle à π* = 0.
CHAMP_NUL_A_CIBLE_NULLE = "pi_etoile"
# Échelle d'un taux nul : un point de taux, valeur de r̄ (égalité à la table tenue par un test).
ECHELLE_DES_TAUX = 0.01  # par an
ECHELLES = {
    "pi_e": ECHELLE_DES_TAUX, "i_D": ECHELLE_DES_TAUX, "B8": ECHELLE_DES_TAUX,
    "B25": ECHELLE_DES_TAUX,
    "B19 identité": 1.0,  # résidu déjà rapporté à S^CB de l'état t + 1
}
# Garde d'écriture : plus petite valeur absolue admise d'une valeur O, dans son unité.
GARDE_ORDINAIRE = 1e-3


class ReferenceRefusee(ValueError):
    """Document, journal ou écriture refusés ; le message dit pourquoi."""


class CalculEnEchec(Exception):
    """Trajectoire interrompue ou valeur non finie ; le message nomme la trajectoire ou la clé."""


class EcritureIncomplete(Exception):
    """Une référence remplacée, l'autre non ; le message nomme les deux."""


def classe_et_echelle(nom: str, cible: float) -> tuple[str, float | None]:
    """Classe d'une grandeur à la cible π* = `cible`, et son échelle (classe E seulement)."""
    if nom in ZEROS_PAR_REGLE or (nom == CHAMP_NUL_A_CIBLE_NULLE and cible == 0.0):
        return ZERO, None
    if nom in ECHELLES:
        return ECART, ECHELLES[nom]
    return ORDINAIRE, None


# --------------------------------------------------------------------------
# Document attendu
# --------------------------------------------------------------------------


class _Marque:
    """Place d'une feuille du squelette dont la valeur n'est pas comparée à l'identique."""

    def __init__(self, nom: str) -> None:
        self.nom = nom


VALEUR = _Marque("valeur")
TEXTE = _Marque("texte")
METADONNEES = ("commit", "plateforme", "image", "processeur", "python", "numpy", "execution")


def _serie_attendue() -> dict:
    premier_bloc_12 = LONGUEUR_DU_BLOC - (PARAMETRES_DE_REFERENCE.cadre.pas_par_an - 1)
    return {
        "bornes": [[b * LONGUEUR_DU_BLOC, (b + 1) * LONGUEUR_DU_BLOC - 1] for b in range(NB_BLOCS)],
        "grandeurs": {nom: {
            "nombres": [premier_bloc_12 if nom in SUR_12_TOURS else LONGUEUR_DU_BLOC]
            + [LONGUEUR_DU_BLOC] * (NB_BLOCS - 1),
            "pas_sans_objet": [],
            "valeurs_a_echelle_nulle": [],
            "moyennes": [VALEUR] * NB_BLOCS,
        } for nom in MOYENNES_ENREGISTREES},
    }


def _definitions() -> dict:
    """Unités, dénominateurs, fenêtres, classes et échelles, comparés à l'identique ; `TEXTE` à la
    place des définitions."""
    etats = {}
    for nom in CHAMPS_ENREGISTRES:
        classes = {repr(pi): classe_et_echelle(nom, pi) for pi in CIBLES}
        etats[nom] = {"unite": VARIABLE[nom].unite, "nombre": VARIABLE[nom].longueur,
                      "classe": {pi: c for pi, (c, _) in classes.items()},
                      "echelle": {pi: e for pi, (_, e) in classes.items()}}
    moyennes = {}
    for nom in MOYENNES_ENREGISTREES:
        g = GRANDEURS[nom]
        classe, echelle = classe_et_echelle(nom, CIBLE_DES_MOYENNES)
        moyennes[nom] = {"definition": TEXTE, "unite": g.unite,
                         "denominateur": g.denominateur, "fenetre": g.fenetre,
                         "classe": classe, "echelle": echelle}
    return {"etats": etats, "moyennes": moyennes}


def squelette() -> dict:
    """Document attendu : tout ce qui se compare à l'identique, `VALEUR` à la place des 4 665
    valeurs et `TEXTE` à celle des métadonnées et des définitions. Aucune trajectoire n'est calculée."""
    tables = PARAMETRES_DE_REFERENCE
    return {
        "format": FORMAT,
        "metadonnees": dict.fromkeys(METADONNEES, TEXTE),
        "version_du_schema": VERSION_SCHEMA,
        "seuil_relatif": SEUIL_RELATIF,
        "classes": dict(CLASSES),
        "banc": {
            "description": "test zéro : huit blocs réels, tables de référence, sans choc",
            "identifiant": IDENTIFIANT,
            "pas_par_an": tables.cadre.pas_par_an,
            "nu_G": tables.finances_publiques.nu_G,
            "normalisation": dataclasses.asdict(initial.NORMALISATION_DE_REFERENCE),
        },
        "definitions": _definitions(),
        "etats": {
            "depart": "état initial résolu",
            "cibles": {repr(pi): {str(t): {
                "identite": {"t": t, "graine": GRAINE_RESOLUE, "identifiant": IDENTIFIANT},
                "valeurs": {nom: ([VALEUR] * VARIABLE[nom].longueur
                                  if VARIABLE[nom].type is tuple else VALEUR)
                            for nom in CHAMPS_ENREGISTRES},
            } for t in PAS_DES_ETATS} for pi in CIBLES},
        },
        "moyennes_graine_0": {
            "depart": "état initial résolu",
            "pi_etoile": CIBLE_DES_MOYENNES,
            "graine": GRAINE_RESOLUE,
            "serie": _serie_attendue(),
        },
        "etat_perturbe": {
            "etiquette": "état perturbé",
            "metadonnees": {"commit": TEXTE},
            "pi_etoile": CIBLE_DES_MOYENNES,
            "amplitudes": dataclasses.asdict(pert.AMPLITUDES_F2),
            "domaine_de_tirage": pert.DOMAINE_DE_TIRAGE,
            "graines": {str(g): _serie_attendue() for g in GRAINES_PERTURBEES},
        },
    }


class Cle(NamedTuple):
    """Une valeur de la liste fermée : chemin dans le document, classe, échelle."""

    chemin: tuple
    classe: str
    echelle: float | None


@functools.cache
def cles() -> tuple[Cle, ...]:
    """Les 4 665 clés, dans l'ordre du document."""
    rendues = []
    for pi in CIBLES:
        for t in PAS_DES_ETATS:
            for nom in CHAMPS_ENREGISTRES:
                chemin = ("etats", "cibles", repr(pi), str(t), "valeurs", nom)
                chemins = ([(*chemin, i) for i in range(VARIABLE[nom].longueur)]
                           if VARIABLE[nom].type is tuple else [chemin])
                rendues += [Cle(c, *classe_et_echelle(nom, pi)) for c in chemins]
    for tete in (("moyennes_graine_0", "serie"),
                 *(("etat_perturbe", "graines", str(g)) for g in GRAINES_PERTURBEES)):
        for nom in MOYENNES_ENREGISTREES:
            rendues += [Cle((*tete, "grandeurs", nom, "moyennes", b),
                            *classe_et_echelle(nom, CIBLE_DES_MOYENNES)) for b in range(NB_BLOCS)]
    return tuple(rendues)


def texte_du_chemin(chemin: tuple) -> str:
    """Chemin en clair : clés séparées par « / », indices de liste entre crochets."""
    texte = ""
    for x in chemin:
        texte += f"[{x}]" if type(x) is int else f"{'/' if texte else ''}{x}"
    return texte or "document"


# --------------------------------------------------------------------------
# Structure, gardes, comparaison
# --------------------------------------------------------------------------


def _identiques(a: object, b: object) -> bool:
    return type(a) is type(b) and a == b


def defauts_de_structure(document: object, attendu: object = None, chemin: tuple = ()) -> list[str]:
    """Écarts du document au squelette, chacun nommé par son chemin ; vide s'il est conforme."""
    if attendu is None and not chemin:
        attendu = squelette()
    ou = texte_du_chemin(chemin)
    if attendu is VALEUR:
        if type(document) is not float:
            return [f"{ou} : flottant attendu, {document!r} lu"]
        return [] if math.isfinite(document) else [f"{ou} : valeur non finie ({document!r})"]
    if attendu is TEXTE:
        return [] if type(document) is str else [f"{ou} : texte attendu, {document!r} lu"]
    if isinstance(attendu, dict):
        if type(document) is not dict:
            return [f"{ou} : objet attendu"]
        defauts = [f"{texte_du_chemin((*chemin, c))} : absent" for c in attendu if c not in document]
        defauts += [f"{texte_du_chemin((*chemin, c))} : en trop" for c in document
                    if c not in attendu]
        for c in attendu:
            if c in document:
                defauts += defauts_de_structure(document[c], attendu[c], (*chemin, c))
        return defauts
    if isinstance(attendu, list):
        if type(document) is not list:
            return [f"{ou} : liste attendue"]
        defauts = ([] if len(document) == len(attendu) else
                   [f"{ou} : {len(document)} élément(s), {len(attendu)} attendu(s)"])
        for i, (x, a) in enumerate(zip(document, attendu)):
            defauts += defauts_de_structure(x, a, (*chemin, i))
        return defauts
    return [] if _identiques(document, attendu) else [f"{ou} : {document!r} lu, {attendu!r} attendu"]


def valeur_au_chemin(document: object, chemin: tuple) -> float | None:
    """Valeur au chemin, `None` si elle manque."""
    for x in chemin:
        try:
            document = document[x]
        except (KeyError, IndexError, TypeError):
            return None
    return document


def _finie(x: object) -> bool:
    return type(x) is float and math.isfinite(x)


def gardes(document: dict) -> list[str]:
    """Refus à l'écriture d'une référence, chacun nommé ; aucun reclassement."""
    refus = []
    for cle in cles():
        x, ou = valeur_au_chemin(document, cle.chemin), texte_du_chemin(cle.chemin)
        if not _finie(x):
            refus.append(f"{ou} : garde de finitude, valeur absente ou non finie ({x!r})")
        elif cle.classe == ZERO and x != 0.0:
            refus.append(f"{ou} : garde des zéros par règle, valeur non nulle ({x!r})")
        elif cle.classe == ORDINAIRE and abs(x) < GARDE_ORDINAIRE:
            refus.append(f"{ou} : garde des valeurs ordinaires, |{x!r}| < {GARDE_ORDINAIRE}")
    return refus


class Jugement(NamedTuple):
    """Une valeur jugée : écart normalisé (`inf` si une valeur manque ou n'est pas finie), verdict."""

    cle: Cle
    ecart: float
    tenu: bool


def juger(cle: Cle, reference: object, x: object) -> Jugement:
    """Critère de la classe ; l'échelle se lit sur la référence, jamais sur l'essai."""
    if not (_finie(reference) and _finie(x)):
        return Jugement(cle, math.inf, False)
    if cle.classe == ZERO:
        return Jugement(cle, 0.0 if x == 0.0 else math.inf, x == 0.0)
    echelle = abs(reference)
    if cle.classe == ECART:
        echelle = max(echelle, cle.echelle)
    ecart = abs(x - reference)
    normalise = ecart / echelle if echelle > 0.0 else (0.0 if ecart == 0.0 else math.inf)
    return Jugement(cle, normalise, ecart <= SEUIL_RELATIF * echelle)


class Comparaison(NamedTuple):
    """Défauts de structure et de garde, et les 4 665 jugements, dans l'ordre des clés."""

    defauts: list[str]
    jugements: list[Jugement]

    @property
    def hors_critere(self) -> list[Jugement]:
        return [j for j in self.jugements if not j.tenu]

    @property
    def tenue(self) -> bool:
        return not self.defauts and not self.hors_critere

    def pire(self, classe: str) -> Jugement:
        """Plus grand écart normalisé de la classe (premier dans l'ordre des clés à égalité)."""
        return max((j for j in self.jugements if j.cle.classe == classe), key=lambda j: j.ecart)


def comparer(reference: dict, essai: dict) -> Comparaison:
    """Essai contre référence, sur la liste fermée entière (jamais sur l'intersection des clés)."""
    defauts = [f"référence : {d}" for d in (*defauts_de_structure(reference), *gardes(reference))]
    defauts += [f"essai : {d}" for d in defauts_de_structure(essai)]
    return Comparaison(defauts, [juger(c, valeur_au_chemin(reference, c.chemin),
                                       valeur_au_chemin(essai, c.chemin)) for c in cles()])


# --------------------------------------------------------------------------
# JSON, empreinte
# --------------------------------------------------------------------------


def _ecrire(x: object, retrait: int) -> str:
    if type(x) is dict and x:
        marge = " " * (retrait + 1)
        corps = ",\n".join(f"{marge}{json.dumps(c, ensure_ascii=False)}: {_ecrire(v, retrait + 1)}"
                           for c, v in x.items())
        return "{\n" + corps + "\n" + " " * retrait + "}"
    return json.dumps(x, ensure_ascii=False, allow_nan=False)


def en_json(document: dict) -> bytes:
    """Document en JSON UTF-8, une clé par ligne, une liste par ligne ; une valeur non finie est
    refusée."""
    try:
        return (_ecrire(document, 0) + "\n").encode("utf-8")
    except ValueError as erreur:
        raise ReferenceRefusee(f"écriture : valeur non finie ({erreur})") from erreur


def _sans_cle_double(paires: list[tuple[str, object]]) -> dict:
    rendu = {}
    for c, v in paires:
        if c in rendu:
            raise ReferenceRefusee(f"lecture : clé {c!r} en double")
        rendu[c] = v
    return rendu


def _constante_refusee(nom: str) -> float:
    raise ReferenceRefusee(f"lecture : {nom} refusé")


def depuis_json(octets: bytes) -> dict:
    """Document relu, flottants au bit ; clé en double, `NaN` et infini refusés."""
    try:
        document = json.loads(octets.decode("utf-8"), object_pairs_hook=_sans_cle_double,
                              parse_constant=_constante_refusee)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as erreur:
        raise ReferenceRefusee(f"lecture : JSON invalide ({erreur})") from erreur
    if type(document) is not dict:
        raise ReferenceRefusee("lecture : objet JSON attendu")
    return document


def empreinte(document: dict) -> str:
    """SHA-256 du document, métadonnées vidées (celles du document et de l'état perturbé)."""
    nu = {**document, "metadonnees": {}}
    if type(nu.get("etat_perturbe")) is dict:
        nu["etat_perturbe"] = {**nu["etat_perturbe"], "metadonnees": {}}
    return hashlib.sha256(en_json(nu)).hexdigest()


# --------------------------------------------------------------------------
# Calcul
# --------------------------------------------------------------------------


def _charger(nom: str, chemin: Path):
    """Module chargé par son chemin (`outils/` et `tests/` ne sont pas des paquets)."""
    if nom in sys.modules:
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


def _socle():
    """Banc du socle complet (`tests/invariants/socle_partiel.py`), celui du test zéro."""
    return _charger("socle_partiel", RACINE / "tests" / "invariants" / "socle_partiel.py")


def _lire_etat(etat) -> dict:
    return {"identite": {"t": etat.t, "graine": etat.graine, "identifiant": etat.identifiant},
            "valeurs": {nom: list(x) if type(x := getattr(etat, nom)) is tuple else x
                        for nom in CHAMPS_ENREGISTRES}}


def _lire_serie(serie: SerieDuTestZero) -> dict:
    bornes, grandeurs = None, {}
    for nom in MOYENNES_ENREGISTREES:
        blocs = serie.moyennes_par_bloc(nom)
        lues = [[b.premier, b.dernier] for b in blocs]
        if bornes is None:
            bornes = lues
        elif lues != bornes:
            raise ReferenceRefusee(f"calcul : blocs de {nom} différents de ceux des autres grandeurs")
        grandeurs[nom] = {
            "nombres": [b.nombre for b in blocs],
            "pas_sans_objet": list(serie.pas_sans_objet(nom)),
            "valeurs_a_echelle_nulle": [list(v) for v in serie.valeurs_a_echelle_nulle(nom)],
            "moyennes": [b.moyenne for b in blocs]}
    return {"bornes": bornes, "grandeurs": grandeurs}


def trajectoire(pi: float, graine: int, *, perturbee: bool, avec_serie: bool):
    """720 pas du banc à π* = `pi`, sans choc : (états à t = 0, 120 et 720 ; moyennes ou `None`)."""
    socle = _socle()
    tables = dataclasses.replace(PARAMETRES_DE_REFERENCE, banque_centrale=varier(
        PARAMETRES_DE_REFERENCE.banque_centrale, pi_etoile=pi))
    ei = initial.etat_initial(tables, initial.NORMALISATION_DE_REFERENCE,
                              identifiant=IDENTIFIANT, graine=graine)
    etat = pert.perturber(ei, pert.AMPLITUDES_F2) if perturbee else ei.etat
    serie = SerieDuTestZero(etat, pas_par_an=ei.parametres.cadre.pas_par_an,
                            r_bar=ei.parametres.banque_centrale.r_bar.valeur) if avec_serie else None
    observateur = serie if avec_serie else ObservateurNul()
    o = ordo.assembler(PHASES, socle.blocs_du_socle_complet(), ei.parametres,
                       socle.ENTREES_DU_SOCLE)
    etats = {}
    for n in range(NB_PAS + 1):
        if n:
            etat = ordo.executer_pas(etat, socle.ENTREES_SANS_SCENARIO, o, observateur)
        if n in PAS_DES_ETATS:
            etats[str(n)] = _lire_etat(etat)
    return etats, _lire_serie(serie) if avec_serie else None


def _jouer(pi: float, graine: int, *, perturbee: bool, avec_serie: bool):
    """`trajectoire`, dont tout arrêt nomme la trajectoire."""
    try:
        return trajectoire(pi, graine, perturbee=perturbee, avec_serie=avec_serie)
    except Exception as arret:
        raise CalculEnEchec(f"trajectoire π* = {pi!r}, graine {graine} : {type(arret).__name__} : "
                            f"{arret}") from arret


def calculer(metadonnees: dict) -> dict:
    """Document des 4 665 valeurs : 13 trajectoires de 720 pas ; un arrêt ou une valeur non finie
    lève `CalculEnEchec`. Les parties non numériques sont
    celles du squelette ; pas, graines, bornes et nombres sont ceux qui ont été relevés."""
    document = squelette()
    document["metadonnees"] = metadonnees
    for nom, definition in document["definitions"]["moyennes"].items():
        definition["definition"] = GRANDEURS[nom].definition
    for pi in CIBLES:
        etats, serie = _jouer(pi, GRAINE_RESOLUE, perturbee=False,
                              avec_serie=pi == CIBLE_DES_MOYENNES)
        document["etats"]["cibles"][repr(pi)] = etats
        if serie is not None:
            document["moyennes_graine_0"]["serie"] = serie
    perturbe = document["etat_perturbe"]
    perturbe["metadonnees"] = {"commit": metadonnees["commit"]}
    for g in GRAINES_PERTURBEES:
        _, perturbe["graines"][str(g)] = _jouer(CIBLE_DES_MOYENNES, g, perturbee=True,
                                                avec_serie=True)
    non_finies = [texte_du_chemin(c.chemin) for c in cles()
                  if not _finie(valeur_au_chemin(document, c.chemin))]
    if non_finies:
        raise CalculEnEchec(f"{len(non_finies)} valeur(s) absente(s) ou non finie(s), dont "
                            f"{non_finies[0]}")
    return document


# --------------------------------------------------------------------------
# Métadonnées
# --------------------------------------------------------------------------

HORS_CI = "hors CI"
ARBRE_MODIFIE = "(arbre modifié)"


def _commit() -> str:
    """`git rev-parse HEAD`, suivi de « (arbre modifié) » si un fichier suivi en diffère."""
    try:
        sha, statut = (subprocess.run(["git", "--no-optional-locks", *commande], cwd=RACINE,
                                      capture_output=True, text=True, check=True).stdout.strip()
                       for commande in (("rev-parse", "HEAD"),
                                        ("status", "--porcelain", "--untracked-files=no")))
    except (OSError, subprocess.CalledProcessError):
        return "commit non lu"
    return f"{sha} {ARBRE_MODIFIE}" if statut else sha


def _processeur() -> str:
    try:
        texte = Path("/proc/cpuinfo").read_text(encoding="utf-8")
    except OSError:
        texte = ""
    trouve = re.search(r"^model name\s*:\s*(.+)$", texte, re.MULTILINE)
    return trouve.group(1).strip() if trouve else platform.processor() or "non lu"


def _image() -> str:
    env = os.environ
    return (f"{env['ImageOS']} {env['ImageVersion']}"
            if env.get("ImageOS") and env.get("ImageVersion") else HORS_CI)


def metadonnees_du_calcul() -> dict:
    """Métadonnées publiées, non comparées ; `execution` : numéro de l'exécution de CI."""
    return {"commit": _commit(), "plateforme": platform.platform(), "image": _image(),
            "processeur": _processeur(), "python": platform.python_version(),
            "numpy": importlib.metadata.version("numpy"),
            "execution": os.environ.get("GITHUB_RUN_ID") or HORS_CI}


# --------------------------------------------------------------------------
# Publication au journal et relecture
# --------------------------------------------------------------------------

# Aucune ligne publiée n'a la forme lue par `outils/releve_cout_ci.py` (image, processeur, coût).
PREFIXE = "H1-179"
DOCUMENT, SCRIPT = "document", "etat_stationnaire"
LARGEUR = 120  # caractères de base64 par ligne
LIGNE_DEBUT = re.compile(rf"^{PREFIXE} (\w+) debut octets=(\d+) sha256=([0-9a-f]{{64}}) lignes=(\d+)$")
LIGNE_CORPS = re.compile(rf"^{PREFIXE} (\w+) (\d+) ([A-Za-z0-9+/=]+)$")
LIGNE_SCRIPT = re.compile(rf"^{PREFIXE} empreinte de la sortie du script d'état stationnaire : "
                          r"([0-9a-f]{64}) \(code (-?\d+)\)$")
LIGNE_ECHEC = re.compile(rf"^{PREFIXE} calcul en échec : (.+)$")
LIGNE_EMPREINTE = re.compile(rf"^{PREFIXE} empreinte du document hors métadonnées : ([0-9a-f]{{64}})$")


def lignes_du_journal(nom: str, octets: bytes) -> list[str]:
    """Octets compressés (zlib) puis codés en base64, en lignes numérotées, précédés de leur
    taille, de leur SHA-256 et du nombre de lignes."""
    code = base64.b64encode(zlib.compress(octets, 9)).decode("ascii")
    corps = [code[i:i + LARGEUR] for i in range(0, len(code), LARGEUR)]
    return [f"{PREFIXE} {nom} debut octets={len(octets)} sha256={hashlib.sha256(octets).hexdigest()} "
            f"lignes={len(corps)}",
            *(f"{PREFIXE} {nom} {i} {c}" for i, c in enumerate(corps, 1))]


def octets_du_journal(nom: str, lignes: list[str]) -> bytes:
    """Octets publiés sous `nom`, reconstitués et contrôlés (lignes, taille, SHA-256)."""
    debuts = [m for m in map(LIGNE_DEBUT.match, lignes) if m and m[1] == nom]
    if len(debuts) != 1:
        raise ReferenceRefusee(f"{nom} : {len(debuts)} publication(s) dans le journal, 1 attendue")
    taille, attendu, nombre = int(debuts[0][2]), debuts[0][3], int(debuts[0][4])
    corps = [(int(m[2]), m[3]) for m in map(LIGNE_CORPS.match, lignes) if m and m[1] == nom]
    if [i for i, _ in corps] != list(range(1, nombre + 1)):
        raise ReferenceRefusee(f"{nom} : lignes absentes, en double ou en désordre "
                               f"({len(corps)} lues, {nombre} annoncées)")
    try:
        octets = zlib.decompress(base64.b64decode("".join(c for _, c in corps), validate=True))
    except (ValueError, zlib.error) as erreur:
        raise ReferenceRefusee(f"{nom} : contenu illisible ({erreur})") from erreur
    if len(octets) != taille or hashlib.sha256(octets).hexdigest() != attendu:
        raise ReferenceRefusee(f"{nom} : octets reconstitués différents des octets publiés")
    return octets


def sortie_du_script() -> tuple[bytes, int]:
    """Sortie standard, à l'octet, d'`outils/etat_stationnaire.py` sans argument, et son code.
    L'encodage du script est fixé à l'UTF-8, celui de la référence ; ses fins de ligne restent
    celles de la plateforme."""
    rendu = subprocess.run([sys.executable, str(RACINE / "outils" / "etat_stationnaire.py")],
                           cwd=RACINE, stdout=subprocess.PIPE,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return rendu.stdout, rendu.returncode


def _vide(sortie: bytes) -> bool:
    """Sortie sans autre caractère que des blancs : elle ne prouve rien, même avec le code 0."""
    return not sortie.strip()


LIGNES_DIFFERENTES = 20  # lignes différentes publiées par le contrôle
LARGEUR_PUBLIEE = 200  # caractères publiés par ligne


def lignes_differentes(reference: bytes, sortie: bytes) -> list[str]:
    """Lignes de même numéro qui diffèrent, les premières citées, les autres comptées ; d'une ligne
    longue, la partie citée contient le premier écart."""
    def clair(ligne: bytes | None) -> str:
        return "(absente)" if ligne is None else repr(ligne.decode("utf-8", "backslashreplace"))

    def citer(texte: str, debut: int) -> str:
        fin = debut + LARGEUR_PUBLIEE
        return ("…" if debut else "") + texte[debut:fin] + ("…" if fin < len(texte) else "")

    paires = itertools.zip_longest(reference.split(b"\n"), sortie.split(b"\n"))
    ecarts = [(i, a, b) for i, (a, b) in enumerate(paires, 1) if a != b]
    lignes = [f"{len(ecarts)} ligne(s) de même numéro diffèrent"]
    for i, a, b in ecarts[:LIGNES_DIFFERENTES]:
        a, b = clair(a), clair(b)
        debut = max(0, len(os.path.commonprefix([a, b])) - LARGEUR_PUBLIEE // 2)
        lignes += [f"  ligne {i}, référence : {citer(a, debut)}",
                   f"  ligne {i}, obtenue   : {citer(b, debut)}"]
    reste = len(ecarts) - LIGNES_DIFFERENTES
    return lignes + ([f"  … et {reste} autre(s) ligne(s)"] if reste > 0 else [])


def controler_le_script(sortie: bytes, code: int) -> tuple[list[str], bool]:
    """#179 : (lignes à publier, contrôle tenu). Tenu si le script rend le code 0 et une sortie non
    vide, identique à l'octet à la référence. Aucune ligne publiée n'a une forme lue par
    `--journaux` ou par `outils/releve_cout_ci.py`."""
    reference = (REPERTOIRE_DES_REFERENCES / NOM_DU_TEXTE).read_bytes()
    lignes = ["Contrôle de la sortie d'outils/etat_stationnaire.py (#179)",
              f"  processeur : {_processeur()}", f"  image : {_image()}",
              f"  référence : sha256 {hashlib.sha256(reference).hexdigest()}, "
              f"{len(reference)} octets (tests/references/{NOM_DU_TEXTE})",
              f"  obtenue   : sha256 {hashlib.sha256(sortie).hexdigest()}, {len(sortie)} octets, "
              f"code {code}"]
    motifs = []
    if code != 0:
        motifs.append(f"script en échec (code {code})")
    if _vide(sortie):
        motifs.append("sortie vide")
    if sortie != reference:
        motifs.append("sortie différente de la référence")
    if not motifs:
        return [*lignes, "Contrôle tenu : sortie identique à l'octet, code 0"], True
    lignes.append("CONTRÔLE NON TENU : " + " ; ".join(motifs))
    if sortie != reference and not _vide(sortie):
        lignes += lignes_differentes(reference, sortie)
    return [*lignes,
            "Si ni outils/etat_stationnaire.py, ni src/, ni uv.lock, ni .python-version n'ont "
            "changé, c'est un fait de plateforme (ADR 0003, point 4) : compte rendu au mainteneur, "
            "pas de régénération.",
            "Sinon, le changement est à expliquer ; la référence ne se réécrit qu'après visa, par "
            "la session principale (CLAUDE.md, « Changements de résultats »)."], False


def publier() -> int:
    """Étape de CI : publie le document, ou une ligne « calcul en échec » qui en donne le motif,
    puis la sortie du script et son contrôle ; l'échec de l'un n'empêche pas la publication de
    l'autre."""
    code = 0
    try:
        meta = metadonnees_du_calcul()
        for nom, valeur in meta.items():
            print(f"{PREFIXE} {nom} : {valeur}")
        document = calculer(meta)
        refus = defauts_de_structure(document) + gardes(document)
        lignes = [*lignes_du_journal(DOCUMENT, en_json(document)),
                  f"{PREFIXE} empreinte du document hors métadonnées : {empreinte(document)}"]
        print("\n".join(lignes))
        print(f"{PREFIXE} structure et gardes : {len(refus)} refus")
        for r in refus:
            print(f"  {r}")
        code = 1 if refus else 0
    except Exception as echec:  # publié : une mesure de H1, pas une exécution interrompue
        traceback.print_exc()
        print(f"{PREFIXE} calcul en échec : {type(echec).__name__} : "
              + " ".join(str(echec).split()))
        code = 1
    sys.stdout.flush()
    octets, code_du_script = sortie_du_script()
    print("\n".join(lignes_du_journal(SCRIPT, octets)))
    print(f"{PREFIXE} empreinte de la sortie du script d'état stationnaire : "
          f"{hashlib.sha256(octets).hexdigest()} (code {code_du_script})")
    sys.stdout.flush()
    lignes, tenu = controler_le_script(octets, code_du_script)
    print("\n".join(lignes))
    return code or (0 if tenu else 1)


class Execution(NamedTuple):
    """Une exécution relue dans son journal : document et ses octets, ou `echec`, motif publié d'un
    calcul en échec ; ni l'un ni l'autre si elle a été interrompue avant de publier ses mesures.
    `script` et son code valent `None` si la sortie du script n'est pas publiée en entier."""

    chemin: Path
    numero: int
    commit: str | None  # `None` : interrompue avant l'extraction du dépôt
    image: str
    processeur: str
    document: dict | None
    octets: bytes | None
    echec: str | None
    script: bytes | None
    code_du_script: int | None

    @property
    def interrompue(self) -> bool:
        return self.document is None and self.echec is None

    @property
    def empreinte_du_script(self) -> str | None:
        return None if self.script is None else hashlib.sha256(self.script).hexdigest()


def _releve_cout():
    """Lecture des journaux bruts partagée avec `outils/releve_cout_ci.py`."""
    return _charger("releve_cout_ci", RACINE / "outils" / "releve_cout_ci.py")


def _au_plus_une(motif: re.Pattern, lignes: list[str], quoi: str) -> re.Match | None:
    trouves = [m for m in map(motif.match, lignes) if m]
    if len(trouves) > 1:
        raise ReferenceRefusee(f"{quoi} : {len(trouves)} lignes dans le journal, 1 au plus")
    return trouves[0] if trouves else None


def _document_tronque(lignes: list[str]) -> bool:
    """Vrai si le journal s'arrête avant la fin du document : rien de publié, ou les premières
    lignes seulement et aucune empreinte. Toute autre lacune est une altération, refusée par
    `octets_du_journal`."""
    debuts = [int(m[4]) for m in map(LIGNE_DEBUT.match, lignes) if m and m[1] == DOCUMENT]
    lues = [int(m[2]) for m in map(LIGNE_CORPS.match, lignes) if m and m[1] == DOCUMENT]
    if any(map(LIGNE_EMPREINTE.match, lignes)):
        return False
    if not debuts:
        return not lues
    return (len(debuts) == 1 and len(lues) < debuts[0]
            and lues == list(range(1, len(lues) + 1)))


def lire_execution(chemin: Path) -> Execution:
    """Exécution relue ; les empreintes publiées sont recalculées. Numéro et commit : ceux que
    l'étape publie, à défaut (interruption avant l'étape) nom du fichier et ligne du checkout."""
    outil = _releve_cout()
    lignes = outil.lignes_sans_horodatage(chemin.read_text(encoding="utf-8", errors="replace"))
    try:
        meta = {}
        for nom in METADONNEES:
            trouve = _au_plus_une(re.compile(rf"^{PREFIXE} {nom} : (.*)$"), lignes, nom)
            if trouve:
                meta[nom] = trouve[1]
        echec = _au_plus_une(LIGNE_ECHEC, lignes, "calcul en échec")
        document = octets = None
        if _document_tronque(lignes):
            du_nom = outil.NOM_RUN.search(chemin.name)
            numero = meta.get("execution", du_nom[1] if du_nom else "")
            commit = meta.get("commit", outil.commit_du_journal(lignes))
        else:
            if echec:
                raise ReferenceRefusee("document et calcul en échec publiés ensemble")
            octets = octets_du_journal(DOCUMENT, lignes)
            document = depuis_json(octets)
            publiee = _au_plus_une(LIGNE_EMPREINTE, lignes, "empreinte du document")
            if publiee and publiee[1] != empreinte(document):
                raise ReferenceRefusee("empreinte publiée différente de celle du document "
                                       "reconstitué")
            if document.get("metadonnees") != meta:
                raise ReferenceRefusee("métadonnées publiées différentes de celles du document")
            numero, commit = meta.get("execution", ""), meta.get("commit", "")
        if not re.fullmatch(r"[0-9]{1,20}", numero):
            raise ReferenceRefusee(f"numéro d'exécution illisible ({numero!r})")
        if commit is not None and not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise ReferenceRefusee(f"commit {commit!r} : SHA d'un arbre non modifié attendu")
        script = code = None
        publiee = _au_plus_une(LIGNE_SCRIPT, lignes, "empreinte de la sortie du script")
        if publiee:
            script, code = octets_du_journal(SCRIPT, lignes), int(publiee[2])
            if publiee[1] != hashlib.sha256(script).hexdigest():
                raise ReferenceRefusee("empreinte publiée différente de celle de la sortie du "
                                       "script reconstituée")
        return Execution(chemin, int(numero), commit, meta.get("image", "non lue"),
                         meta.get("processeur", "non lu"), document, octets,
                         echec[1] if echec else None, script, code)
    except ReferenceRefusee as refus:
        raise ReferenceRefusee(f"{chemin} : {refus}") from refus


def lire_executions(chemins: list[Path]) -> list[Execution]:
    """Exécutions triées par numéro, interrompues comprises ; numéros distincts et commit unique
    exigés."""
    outil = _releve_cout()
    try:
        fichiers = outil.fichiers_des_chemins(chemins)
    except outil.JournalRefuse as refus:
        raise ReferenceRefusee(str(refus)) from refus
    executions = sorted((lire_execution(f) for f in fichiers), key=lambda e: e.numero)
    if len({e.numero for e in executions}) != len(executions):
        raise ReferenceRefusee("plusieurs journaux pour une même exécution")
    commits = sorted({e.commit for e in executions if e.commit is not None})
    if len(commits) > 1:
        raise ReferenceRefusee("journaux à commits différents : " + ", ".join(commits))
    return executions


# --------------------------------------------------------------------------
# Restitution
# --------------------------------------------------------------------------

NB_EXECUTIONS = 10  # règle de la campagne (feuille de route, § 1)
LIGNES_DETAILLEES = 50


def texte_du_pire(comparaison: Comparaison, classe: str) -> str:
    j = comparaison.pire(classe)
    if j.ecart == 0.0:
        return "0"
    return f"{j.ecart:.3g} ({texte_du_chemin(j.cle.chemin)})"


def details(comparaison: Comparaison) -> list[str]:
    """Défauts et valeurs hors critère, les premiers en clair, les autres comptés."""
    lignes = comparaison.defauts + [
        f"hors critère (classe {j.cle.classe}, écart normalisé {j.ecart:.3g}) : "
        f"{texte_du_chemin(j.cle.chemin)}" for j in comparaison.hors_critere]
    reste = len(lignes) - LIGNES_DETAILLEES
    return lignes[:LIGNES_DETAILLEES] + ([f"… et {reste} autre(s)"] if reste > 0 else [])


def _ligne_du_tableau(e: Execution, c: Comparaison | None) -> str:
    document = ("interrompue" if e.interrompue else "calcul en échec" if e.document is None
                else empreinte(e.document)[:12])
    script = ("—" if e.script is None else f"{e.empreinte_du_script[:12]} ({e.code_du_script})")
    mesures = (["—"] * 5 if c is None else
               [*(texte_du_pire(c, k) for k in (ORDINAIRE, ECART, ZERO)),
                str(len(c.hors_critere)), str(len(c.defauts))])
    return f"| {e.numero} | {e.image} | {e.processeur} | {document} | {script} | " + (
        " | ".join(mesures) + " |")


def _verdict_du_script(executions: list[Execution]) -> tuple[str, bool]:
    """#179 : favorable si une seule empreinte est publiée, d'une sortie non vide et avec le code 0,
    par chaque exécution retenue ; l'empreinte publiée par une exécution interrompue entre dans le
    décompte."""
    empreintes = {e.empreinte_du_script for e in executions if e.script is not None}
    en_echec = [str(e.numero) for e in executions if e.code_du_script not in (None, 0)]
    vides = [str(e.numero) for e in executions if e.script is not None and _vide(e.script)]
    absentes = [str(e.numero) for e in executions if e.script is None and not e.interrompue]
    motifs = []
    if len(empreintes) > 1:
        motifs.append(f"PLUSIEURS EMPREINTES ({len(empreintes)})")
    if en_echec:
        motifs.append(f"SCRIPT EN ÉCHEC (exécutions {', '.join(en_echec)})")
    if vides:
        motifs.append(f"SORTIE VIDE (exécutions {', '.join(vides)})")
    if absentes:
        motifs.append(f"SORTIE NON PUBLIÉE (exécutions {', '.join(absentes)})")
    if motifs:
        return "DÉFAVORABLE : " + " ; ".join(motifs), False
    return "favorable : une seule empreinte, code 0", True


def releve_de_la_campagne(executions: list[Execution]) -> tuple[list[str], int]:
    """Tableau de la campagne et verdicts, avec le code de sortie. Une exécution interrompue avant
    de publier ses mesures est citée, non retenue. La référence est la première exécution retenue ;
    sa propre ligne la compare à elle-même (écarts nuls, gardes contrôlées). Un calcul en échec
    rend H1 non tenu ; s'il est celui de la première, il n'y a pas de référence, et les écarts sont
    publiés par rapport au premier document, comme mesures seulement. H1 et #179 sont jugés
    séparément."""
    retenues = [e for e in executions if not e.interrompue]
    base = next((e for e in retenues if e.document is not None), None)
    sans_reference = not retenues or base is not retenues[0]
    comparaisons = {e.numero: comparer(base.document, e.document)
                    for e in retenues if e.document is not None}
    if not sans_reference:
        origine = f"Référence : exécution {base.numero}"
    else:
        origine = "Aucune référence : première exécution retenue sans document"
        if base is not None:
            origine += f" ; écarts mesurés par rapport à l'exécution {base.numero}, sans verdict"
    commits = sorted({e.commit for e in executions if e.commit})
    lignes = [f"Commit : {', '.join(commits) or 'non lu'}", origine,
              "Écart normalisé : |x − x_ref| / |x_ref| (O), / max(|x_ref| ; E) (E), 0 ou infini (Z) ; "
              f"seuil {SEUIL_RELATIF:g}", "",
              "| Exécution | Image | Processeur | Document | Script (code) | Pire O | Pire E | Pire Z "
              "| Hors critère | Défauts |", "|" + "---|" * 10]
    lignes += [_ligne_du_tableau(e, comparaisons.get(e.numero)) for e in executions]
    for e in executions:
        if e.interrompue:
            lignes.append(f"Exécution {e.numero} : interrompue avant d'avoir publié le document, non "
                          "retenue ; empreinte du script "
                          + ("non publiée" if e.script is None else "comptée"))
        elif e.echec is not None:
            lignes.append(f"Exécution {e.numero} : calcul en échec : {e.echec}")
        else:
            lignes += [f"Exécution {e.numero} : {d}" for d in details(comparaisons[e.numero])]
    documents = list(dict.fromkeys(empreinte(e.document) for e in executions if e.document))
    scripts = list(dict.fromkeys(e.empreinte_du_script for e in executions if e.script is not None))
    lignes += ["", f"Empreintes du document hors métadonnées ({len(documents)}) : "
               + ", ".join(documents),
               f"Empreintes de la sortie du script d'état stationnaire ({len(scripts)}) : "
               + ", ".join(scripts)]
    if len(retenues) != NB_EXECUTIONS:
        lignes.append(f"Verdict non rendu : {len(retenues)} exécution(s) retenue(s), "
                      f"{NB_EXECUTIONS} attendues par la règle de la campagne")
        return lignes, 2
    tenu = all(e.numero in comparaisons and comparaisons[e.numero].tenue for e in retenues)
    texte, favorable = _verdict_du_script(executions)
    lignes += [f"H1 : {'tenu' if tenu else 'NON TENU'}",
               f"Script d'état stationnaire (#179) : {texte}"]
    return lignes, 0 if tenu and favorable else 1


# --------------------------------------------------------------------------
# Écriture
# --------------------------------------------------------------------------


def _refuser_les_references(chemin: Path) -> None:
    absolu, protege = chemin.resolve(), REPERTOIRE_DES_REFERENCES.resolve()
    if absolu == protege or protege in absolu.parents:
        raise ReferenceRefusee(f"{chemin} : écriture dans tests/references/ réservée à "
                               "--ecrire-reference")


def _empreinte_de_l_ancienne(chemin: Path) -> str:
    """Empreinte d'une référence présente : hors métadonnées pour le document, sinon SHA-256."""
    octets = chemin.read_bytes()
    if chemin.name != NOM_DE_LA_REFERENCE:
        return hashlib.sha256(octets).hexdigest()
    try:
        return empreinte(depuis_json(octets))
    except ReferenceRefusee:
        return "illisible"


def ecrire_reference(execution: Execution, repertoire: Path) -> list[str]:
    """Écrit les deux références reconstituées du même journal, à l'octet : le document, après
    structure, gardes et provenance, et la sortie du script (#179).

    Un refus, ou un échec avant le premier remplacement (lecture des anciennes, écriture des deux
    fichiers temporaires du répertoire), laisse les références en place. Chaque remplacement est
    atomique, pas les deux ensemble : si le second échoue, `EcritureIncomplete` le dit ; un arrêt
    brutal du processus entre les deux n'est pas signalé. Les fichiers temporaires sont retirés,
    sauf arrêt brutal. Rend les lignes à publier : exécution, commit, fichiers et empreintes, et
    l'empreinte de chaque référence remplacée."""
    if execution.document is None:
        raise ReferenceRefusee("référence refusée : aucun document ("
                               f"{execution.echec or 'exécution interrompue'})")
    refus = defauts_de_structure(execution.document) + gardes(execution.document)
    if execution.image == HORS_CI:
        refus.append("document calculé hors de la plateforme de référence (ADR 0003, point 4)")
    if execution.code_du_script != 0:
        refus.append("script d'état stationnaire en échec ou non publié "
                     f"(code {execution.code_du_script})")
    elif _vide(execution.script):
        refus.append("sortie du script d'état stationnaire vide")
    if refus:
        raise ReferenceRefusee("référence refusée :\n  " + "\n  ".join(refus[:LIGNES_DETAILLEES]))
    lignes = [f"exécution : {execution.numero}", f"commit : {execution.commit}"]
    repertoire.mkdir(parents=True, exist_ok=True)
    a_ecrire = []
    for nom, octets, texte in (
            (NOM_DE_LA_REFERENCE, execution.octets,
             f"empreinte hors métadonnées : {empreinte(execution.document)}"),
            (NOM_DU_TEXTE, execution.script, f"sha256 : {execution.empreinte_du_script}")):
        chemin = repertoire / nom
        a_ecrire.append((repertoire / f".{nom}.tmp", chemin, octets))
        lignes += [f"écrit : {chemin}", texte]
        if chemin.exists():
            lignes.append("ATTENTION : référence existante écrasée (empreinte "
                          f"{_empreinte_de_l_ancienne(chemin)})")
    remplaces = []
    try:
        for temporaire, _, octets in a_ecrire:
            temporaire.write_bytes(octets)
        for temporaire, chemin, _ in a_ecrire:
            os.replace(temporaire, chemin)
            remplaces.append(chemin.name)
    except OSError as erreur:
        if remplaces:
            raise EcritureIncomplete(f"{', '.join(remplaces)} remplacé, {chemin.name} non remplacé "
                                     f"({erreur})") from erreur
        raise
    finally:
        for temporaire, _, _ in a_ecrire:
            temporaire.unlink(missing_ok=True)
    return lignes


def extraire(executions: list[Execution], repertoire: Path) -> None:
    """Écrit les documents et les sorties du script reconstitués, un couple par exécution,
    sans ce qu'elle n'a pas publié."""
    _refuser_les_references(repertoire)
    repertoire.mkdir(parents=True, exist_ok=True)
    for e in executions:
        for nom, octets in ((f"{DOCUMENT}.json", e.octets), (f"{SCRIPT}.txt", e.script)):
            if octets is not None:
                (repertoire / f"run_{e.numero}_{nom}").write_bytes(octets)


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                        allow_abbrev=False)
    mode = analyseur.add_mutually_exclusive_group()
    mode.add_argument("--comparer", type=Path, metavar="REFERENCE",
                      help="calcule et compare à un document de référence")
    mode.add_argument("--publier", action="store_true",
                      help="publie le document et la sortie du script d'état stationnaire au journal")
    mode.add_argument("--controler-script", action="store_true",
                      help="compare la sortie du script d'état stationnaire à sa référence, à l'octet")
    mode.add_argument("--journaux", type=Path, nargs="+", metavar="CHEMIN",
                      help="relève la campagne dans les journaux de la CI")
    mode.add_argument("--ecrire-reference", type=Path, metavar="JOURNAL",
                      help="ÉCRIT tests/references/ depuis un journal de la CI (session principale, "
                           "après visa du mainteneur)")
    analyseur.add_argument("--sortie", type=Path, metavar="FICHIER",
                           help="écrit le document calculé, hors de tests/references/")
    analyseur.add_argument("--extraire", type=Path, metavar="REPERTOIRE",
                           help="avec --journaux : écrit les documents reconstitués")
    args = analyseur.parse_args(arguments)
    if args.extraire and not args.journaux:
        analyseur.error("--extraire s'emploie avec --journaux")
    if args.sortie and (args.publier or args.controler_script or args.journaux
                        or args.ecrire_reference):
        analyseur.error("--sortie s'emploie seul ou avec --comparer")
    try:
        if args.publier:
            return publier()
        if args.controler_script:
            lignes, tenu = controler_le_script(*sortie_du_script())
            print("\n".join(lignes))
            return 0 if tenu else 1
        if args.journaux:
            executions = lire_executions(args.journaux)
            if args.extraire:
                extraire(executions, args.extraire)
            lignes, code = releve_de_la_campagne(executions)
            print("\n".join(lignes))
            return code
        if args.ecrire_reference:
            execution = lire_execution(args.ecrire_reference)
            print("\n".join(ecrire_reference(execution, REPERTOIRE_DES_REFERENCES)))
            return 0
        if args.sortie:
            _refuser_les_references(args.sortie)
        reference = depuis_json(args.comparer.read_bytes()) if args.comparer else None
        document = calculer(metadonnees_du_calcul())
        if args.sortie:
            args.sortie.write_bytes(en_json(document))
        print(f"Empreinte du document hors métadonnées : {empreinte(document)}")
        refus = defauts_de_structure(document) + gardes(document)
        print(f"Structure et gardes : {len(refus)} refus")
        for r in refus:
            print(f"  {r}")
        if reference is None:
            return 1 if refus else 0
        comparaison = comparer(reference, document)
        for classe in (ORDINAIRE, ECART, ZERO):
            print(f"Plus grand écart normalisé, classe {classe} : {texte_du_pire(comparaison, classe)}")
        for d in details(comparaison):
            print(f"  {d}")
        print("Comparaison : " + ("tenue" if comparaison.tenue else "NON TENUE"))
        return 0 if comparaison.tenue and not refus else 1
    except CalculEnEchec as echec:
        print(f"calcul en échec : {echec}", file=sys.stderr)
        return 1
    except EcritureIncomplete as echec:
        print(f"écriture incomplète : {echec}", file=sys.stderr)
        return 2
    except (ReferenceRefusee, OSError) as refus:
        print(f"refusé : {refus}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    # La console Windows n'est pas toujours en UTF-8 : sortie forcée en UTF-8.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())

"""Schéma d'état d'un pays : variables déclarées, `EtatPays` engendré, version.

Contrat : ADR 0012, C1, D1 et D2 ; critères du rang 1b de #96 (V^flux dans
l'état, S hors de l'état). Une **variable d'état** est déclarée une fois, par
une valeur immuable `VariableEtat` (propriétaire, phase d'écriture, unité,
type, valeur stationnaire, invariance d'unité) ; `EtatPays`, dataclasse gelée à
champs tous obligatoires, est **engendrée depuis ces déclarations** : aucun
champ n'existe sans déclaration, aucun attribut ne se crée à la volée, aucun
champ n'a de valeur par défaut.

Le vocabulaire des unités est celui de `nations.etat.unites`.

Champs de `EtatPays`, dans l'ordre :

- deux **champs d'identité**, qui ne sont pas des variables d'état (aucune
  phase ne les écrit) : `identifiant` (chaîne non vide, encodable en UTF-8,
  en forme normale NFC, sans caractère de contrôle, de format ni séparateur
  de ligne ou de paragraphe, sans espace de bord ; clé de l'ordre canonique
  des pays, comparée par point de code Unicode) et `graine` (entier de
  [0 ; 2^64[, graine explicite du pays ; seul `scenarios.perturbation` en
  tire des valeurs (ADR 0019), l'ordonnanceur la reporte telle quelle d'un
  état au suivant ; aucun générateur n'est tiré) ;
- les variables du **moteur** : `t` (entier de [0 ; 2^63[) et `registre_prix`, les 13
  niveaux P_{t−1}, …, P_{t−13} de l'indice des prix à l'ouverture du pas t,
  en u.m. par u.v. (spécification, P4), `registre_prix[u − 1]` = P_{t−u}
  (ADR 0008, II.3) ; ensemble, l'**empreinte
  calendaire**, 14 variables (ADR 0008, II.4) ;
- les variables du **noyau** : les onze positions de `catalogue.POSTES` et les
  cinq V^flux de `catalogue.VALEUR_NETTE_FLUX`, en u.m. ;
- les variables des **blocs** (ADR 0012, G1 (a) ; annotation du 13/11/2026,
  point 1), par radical dans l'ordre des blocs, chaque radical déclarant les
  siennes dans son module de `etat/` : `production` (v^e, IN^vol, pr, K^vol),
  `travail` (W, U, N, N^pa), `prix` (μ̃), `menages` (YD_{t−1}, ϱ̄_D), `investissement`
  (ti, y_{t−1}, T_{F,t−1}, ϱ̄_L), `banque` (i_L, i_D), `banque_centrale` (π^e, r̂*, π*),
  `finances_publiques` (Y^HS_{t−1}).

L'échelle S des bilans n'est pas dans l'état : c'est une grandeur dérivée,
recalculée à l'ouverture de chaque pas, reprise comprise (C96-2). Aucun
historique, aucune série, aucun compteur hors de t : les séries relèvent de
`nations.observation`. Les variables des blocs s'ajoutent par leur déclaration
(ADR 0012, G1), une version du schéma par branche (P53).

Journal des versions (D2 : la version est incrémentée à tout changement de la
liste des champs, d'un type, d'une unité ou d'une sémantique) :

- **1** (07/10/2026, #96, ADR 0012, C1, D1, D2) : identifiant, graine, t,
  registre de 13 niveaux, onze positions, cinq V^flux.
- **2** (13/11/2026, #112 ; ADR 0012, annotation du 13/11/2026 ; P53) : dix
  variables des blocs 2 à 4 et π^e.
- **3** (14/11/2026, #61, #91, #90 ; ADR 0013, annotation du 14/11/2026 ;
  P96) : i_L, i_D, r̂*, π*. Version fixée dès le premier commit qui modifie le
  schéma et jusqu'à la fusion de J3-c, sans incrément pendant la branche
  (point 3) : π* au rang 3 (#61) ; r̂* au rang 4 (#91) ; i_L et i_D au rang 5 (#90).
- **4** (14/11/2026, #60, #67 ; ADR 0013, annotation du 14/11/2026 (J3-d1)) :
  YD_{t−1} ; ti, y_{t−1}, T_{F,t−1}, ϱ̄_L. Version fixée dès le premier commit qui
  modifie le schéma (#60, rang 3, `YD_m1`) et jusqu'à la fusion de J3-d1, sans
  incrément pendant la branche ; une sauvegarde v3 est refusée (D4). YD_{t−1} au
  rang 3 (#60) ; ti, y_{t−1}, T_{F,t−1} et ϱ̄_L au rang 4 (#67).
- **5** (15/11/2026, #132 ; ADR 0013, annotation du 15/11/2026 (J3-d2)) : Y^HS_{t−1}.
  Version fixée dès le premier commit de #132 qui modifie le schéma et jusqu'à la fusion de
  J3-d2, sans incrément pendant la branche ; une sauvegarde v4 est refusée (D4).
  Ajout sans incrément (26/11/2026, #122 ; ADR 0015, point 12.4, décision S5) : la
  liste fermée des **conditions jointes** (`CONDITIONS_JOINTES`), évaluée à toute
  construction après les domaines par champ ; ni champ, ni type, ni unité, ni sens
  d'un champ ne change.
- **6** (30/12/2026, #340 ; ADR 0014, annotation du 30/12/2026, rang 3 ; décision M54) : ϱ̄_D
  (`varrho_bar_D`), soit 39 variables ; un seul incrément pour la branche ; une sauvegarde v5 est
  refusée (D4), sans migration.
"""

from __future__ import annotations

import dataclasses
import itertools
import math
import unicodedata
from collections.abc import Callable, Mapping
from typing import NamedTuple

from nations.etat import (
    banque,
    banque_centrale,
    finances_publiques,
    investissement,
    menages,
    prix,
    production,
    travail,
)
# `TYPES`, `Invariance` et `VariableEtat` sont réexportés : leur forme est celle du
# schéma v1, passée dans le module feuille `variables` (annotation du 13/11/2026, point 1.5).
from nations.etat.variables import TYPES, Invariance, VariableEtat
from nations.noyau.catalogue import NOMS_POSTES, SECTEURS, VALEUR_NETTE_FLUX

VERSION_SCHEMA = 6

# Longueur du registre de l'indice des prix : n_a + 1 niveaux (ADR 0008, II.3).
# Copie de `nations.moteur.registre.NIVEAUX` (= PAS_PAR_AN.valeur + 1), que
# `etat` ne peut pas importer (graphe des couches) ; l'égalité est figée par
# `test_registre_du_schema_de_n_a_plus_un_niveaux` (tests/unitaires/test_moteur_temps.py).
NIVEAUX_DU_REGISTRE = 13


# Variables du moteur : l'empreinte calendaire (ADR 0008, II.4 ; ADR 0012, C1).
VARIABLES_MOTEUR = (
    VariableEtat("t", "moteur", "9", "pas", int, 1,
                 "0 à l'état initial résolu, puis t + 1 à chaque pas", Invariance.SANS_DIMENSION),
    VariableEtat("registre_prix", "moteur", "9", "u.m. par u.v.", tuple, NIVEAUX_DU_REGISTRE,
                 "P_{t−u} = P_t (1 + π̄)^{−u/n_a}, u = 1, …, 13 (ADR 0008, II.3)",
                 Invariance.INDICE),
)

# Variables du noyau : onze positions et cinq V^flux, nominales, écrites en
# phase 9 (ADR 0012, A5 et C1 ; C96-1).
VARIABLES_NOYAU = tuple(
    VariableEtat(nom, "noyau", "9", "u.m.", float, 1,
                 "position de l'état initial résolu (J3, scenarios/)", Invariance.NOMINAL)
    for nom in NOMS_POSTES
) + tuple(
    VariableEtat(VALEUR_NETTE_FLUX[s], "noyau", "9", "u.m.", float, 1,
                 f"V par le stock du secteur {s} à l'état initial résolu", Invariance.NOMINAL)
    for s in SECTEURS
)

# Modules de déclarations des blocs, dans l'ordre des blocs (annotation du
# 13/11/2026, point 1.5) : chacun porte `VARIABLES` et `DOMAINES`.
_MODULES_DES_BLOCS = (production, travail, prix, menages, investissement, banque,
                      banque_centrale, finances_publiques)
VARIABLES_DES_BLOCS = tuple(v for module in _MODULES_DES_BLOCS for v in module.VARIABLES)

# Le schéma : toutes les déclarations, dans l'ordre des champs de `EtatPays`.
VARIABLES = VARIABLES_MOTEUR + VARIABLES_NOYAU + VARIABLES_DES_BLOCS
VARIABLE = {v.nom: v for v in VARIABLES}

# Domaines au chargement des variables des blocs (annotation du 13/11/2026,
# points 1.6 et 1.7) : nom → (condition en clair, prédicat de la condition).
DOMAINES_DES_BLOCS = {nom: domaine for module in _MODULES_DES_BLOCS
                      for nom, domaine in module.DOMAINES.items()}
if not set(DOMAINES_DES_BLOCS) <= {v.nom for v in VARIABLES_DES_BLOCS}:
    raise ValueError("schéma d'état : domaine d'une variable non déclarée")

# Champs d'identité du pays, avant les variables d'état (D1).
CHAMPS_D_IDENTITE = (("identifiant", str), ("graine", int))

if len(VARIABLE) != len(VARIABLES) or set(VARIABLE) & {n for n, _ in CHAMPS_D_IDENTITE}:
    raise ValueError("schéma d'état : nom de variable en double")

_ANNOTATIONS = {int: int, float: float, tuple: tuple[float, ...]}
_NOMS_D_IDENTITE = frozenset(n for n, _ in CHAMPS_D_IDENTITE)

# Bornes déclarées des champs entiers (décision du mainteneur du 07/10/2026,
# constat N-2 de l'audit de #96 ; ADR 0012, annotation du 07/10/2026, point 1) :
# graine dans [GRAINE_MINIMALE ; GRAINE_EXCLUE[, t dans [T_MINIMAL ; T_EXCLU[.
# La borne haute de la graine tient aussi le document de sauvegarde loin de la
# limite de conversion des entiers de Python (4 300 chiffres) : une graine de
# 2^64 − 1 s'écrit en 20 chiffres.
GRAINE_MINIMALE = 0
GRAINE_EXCLUE = 2**64
T_MINIMAL = 0
# Borne haute de t, exclue (décision du mainteneur du 07/10/2026, constat C-1
# de l'audit de 1f8917a sur #96) : t dans [0 ; 2^63[, 2^63 − 1 admis.
T_EXCLU = 2**63

# Catégories Unicode refusées à toute position d'un identifiant (décision du
# mainteneur du 07/10/2026 sur #96) : contrôle (`Cc`), format (`Cf`, dont
# U+200B et U+202E), séparateurs de ligne (`Zl`) et de paragraphe (`Zp`).
_CATEGORIES_REFUSEES = {"Cc": "de contrôle", "Cf": "de format",
                        "Zl": "séparateur de ligne", "Zp": "séparateur de paragraphe"}

# Au-delà de ce nombre de bits, un entier est décrit par sa taille dans un
# diagnostic, jamais écrit : son `repr` échouerait au-delà de 4 300 chiffres.
_BITS_ECRITS = 128

# Borne du diagnostic d'une valeur dont le `repr` a échoué (constats M-1 et M-2 de
# l'audit de b9c3fe8 sur #96) : éléments au plus écrits d'un tuple ou d'une liste par
# `_valeur_en_clair`.
_ELEMENTS_ECRITS = 32
# Conteneurs décrits sans `repr` dans l'écriture élément par élément d'un tuple ou d'une
# liste : leur `repr` pourrait coûter autant que celui qui vient d'échouer.
_CONTENEURS = (tuple, list, set, frozenset, dict)


def _entier_en_clair(valeur: int) -> str:
    """Entier écrit tel quel s'il est court, sinon décrit par son nombre de bits."""
    if valeur.bit_length() <= _BITS_ECRITS:
        return repr(valeur)
    return f"{'-' if valeur < 0 else ''}entier de {valeur.bit_length()} bits"


def _description_sure(valeur: object) -> str:
    """Valeur dont le `repr` a échoué, décrite sans la parcourir : type et, si elle en a une, longueur."""
    try:
        return f"<{type(valeur).__name__} de longueur {len(valeur)}>"
    except TypeError:
        return f"<{type(valeur).__name__}>"


def _valeur_en_clair(valeur: object) -> str:
    """Valeur reçue, écrite pour un diagnostic sans lever d'autre exception que celle du
    diagnostic lui-même.

    Un entier passe par `_entier_en_clair` ; toute autre valeur par son `repr`, qui gère
    les structures autoréférentes. Si ce `repr` échoue (`ValueError` d'un entier de plus
    de 4 300 chiffres, `RecursionError` d'une imbrication trop profonde), un tuple ou une
    liste est écrit élément par élément sur un seul niveau (au plus `_ELEMENTS_ECRITS`
    éléments, suivis du nombre des autres) : un élément entier par `_entier_en_clair`, un
    élément conteneur par `_description_sure` (son `repr` pourrait coûter autant que celui
    qui vient d'échouer), un autre élément par son `repr`, ou par `_description_sure` si
    ce `repr` échoue aussi. Toute autre valeur est décrite par `_description_sure`.
    """
    if isinstance(valeur, int):
        return _entier_en_clair(valeur)
    try:
        return repr(valeur)
    except (ValueError, RecursionError):
        pass
    if type(valeur) not in (tuple, list):
        return _description_sure(valeur)
    morceaux = []
    for x in itertools.islice(valeur, _ELEMENTS_ECRITS):
        if isinstance(x, int):
            morceaux.append(_entier_en_clair(x))
            continue
        if type(x) in _CONTENEURS:
            morceaux.append(_description_sure(x))
            continue
        try:
            morceaux.append(repr(x))
        except (ValueError, RecursionError):
            morceaux.append(_description_sure(x))
    if len(valeur) > _ELEMENTS_ECRITS:
        morceaux.append(f"… {len(valeur) - _ELEMENTS_ECRITS} autres éléments")
    elements = ", ".join(morceaux)
    if type(valeur) is list:
        return f"[{elements}]"
    return f"({elements},)" if len(valeur) == 1 else f"({elements})"


def defaut_d_identite(nom: str, valeur: str | int) -> str | None:
    """Motif de refus d'un champ d'identité de bon type hors de son domaine, sinon `None`.

    Domaine (ADR 0012, annotation du 07/10/2026, point 1 ; décision du
    mainteneur du 07/10/2026, constats N-1 et N-2, puis complément du même
    jour) : identifiant non vide, encodable en UTF-8 (aucun substitut isolé),
    sans caractère de catégorie Unicode `Cc`, `Cf`, `Zl` ou `Zp` à aucune
    position, sans espace de bord (`str.isspace`), en forme normale NFC
    (`unicodedata.normalize("NFC", x) == x`) ; graine dans [0 ; 2^64[.
    Partagé par la construction et la reprise.
    """
    if nom == "identifiant":
        if valeur == "":
            return "identifiant vide"
        try:
            valeur.encode("utf-8")
        except UnicodeEncodeError:
            return f"identifiant {valeur!r} non encodable en UTF-8 (substitut isolé)"
        for c in valeur:
            categorie = unicodedata.category(c)
            if categorie in _CATEGORIES_REFUSEES:
                return (f"identifiant {valeur!r} avec un caractère "
                        f"{_CATEGORIES_REFUSEES[categorie]} (U+{ord(c):04X}, {categorie})")
        if valeur != valeur.strip():
            return f"identifiant {valeur!r} avec un espace de bord"
        if unicodedata.normalize("NFC", valeur) != valeur:
            return f"identifiant {valeur!r} hors de la forme normale NFC"
    if nom == "graine":
        if valeur < GRAINE_MINIMALE:
            return (f"graine négative {_entier_en_clair(valeur)} : entier de "
                    "[0 ; 2^64[ attendu")
        if valeur >= GRAINE_EXCLUE:
            return (f"graine {_entier_en_clair(valeur)} ≥ 2^64 : entier de "
                    "[0 ; 2^64[ attendu")
    return None


def defaut_de_t(valeur: int) -> str | None:
    """Motif de refus d'un `t` entier hors de son domaine [0 ; 2^63[, sinon `None`."""
    if valeur < T_MINIMAL:
        return f"t négatif {_entier_en_clair(valeur)} : entier de [0 ; 2^63[ attendu"
    if valeur >= T_EXCLU:
        return f"t {_entier_en_clair(valeur)} ≥ 2^63 : entier de [0 ; 2^63[ attendu"
    return None


def defaut_du_registre(valeur: tuple[float, ...]) -> str | None:
    """Motif de refus d'un registre de bon type dont un niveau n'est pas un float fini > 0.

    Un indice non fini ou non positif est refusé (spécification, lecture de
    `eq:moteur-registre-prix`) : `registre.glissement` divise par un niveau.
    Le premier niveau fautif est nommé, `registre_prix[u − 1]` = P_{t−u}.
    """
    for u, niveau in enumerate(valeur, start=1):
        if not (math.isfinite(niveau) and niveau > 0.0):
            return (f"niveau {u} (P_{{t−{u}}}) {niveau!r} : float fini > 0 attendu")
    return None


def defaut_de_domaine(nom: str, valeur: object) -> str | None:
    """Motif de refus d'un champ de bon type hors de son domaine, sinon `None`.

    Seule fonction de domaine de `EtatPays`, appelée à toute construction (état
    initial, reprise ; à la clôture du pas, par `etat_de_cloture`, pour les champs
    autres que les variables d'état des blocs, dont le domaine est contrôlé à
    l'écriture par `Vue.ecrire_etat`, une fois par pas ; ADR 0013, annotation du
    16/11/2026, point 1) : champs d'identité
    (`defaut_d_identite`), `t` (`defaut_de_t`), `registre_prix`
    (`defaut_du_registre`), variables des blocs (`DOMAINES_DES_BLOCS`, refus
    sous la forme « <valeur> hors du domaine <condition> », qui refuse aussi
    `NaN`, sans écrêtage ; annotation du 13/11/2026, points 1.6 et 1.7) et
    **finitude** de toute variable `float` (positions, V^flux, variables des
    blocs) : `inf`, `-inf` et `NaN` sont refusés (décision du mainteneur du
    13/11/2026, point Q2 de l'audit de #112). Les domaines de signe des
    positions sont contrôlés par le noyau à l'ouverture du pas (`ouvrir_pas`).
    """
    if nom in _NOMS_D_IDENTITE:
        return defaut_d_identite(nom, valeur)
    if nom == "t":
        return defaut_de_t(valeur)
    if nom == "registre_prix":
        return defaut_du_registre(valeur)
    if nom in DOMAINES_DES_BLOCS:
        condition, predicat = DOMAINES_DES_BLOCS[nom]
        if not predicat(valeur):
            return f"{valeur!r} hors du domaine {condition}"
    # Finitude (Q2 de l'audit de #112) : un `float` infini passerait un domaine de signe
    # (v^e > 0, IN^vol ≥ 0…) et un champ sans domaine (positions, V^flux) accepterait `NaN`.
    if type(valeur) is float and not math.isfinite(valeur):
        return f"{valeur!r} non fini : float fini attendu"
    return None


class ConditionJointe(NamedTuple):
    """Condition entre plusieurs champs de `EtatPays` (ADR 0015, point 12.1) : `predicat`
    reçoit les valeurs des `champs` lus, dans leur ordre, et rend vrai si la condition tient ;
    `texte` l'énonce en clair, avec sa source."""

    nom: str
    champs: tuple[str, ...]
    predicat: Callable[..., bool]
    texte: str


# Conditions jointes de l'état (ADR 0015, point 12 ; #122, avis de `macro` du 26/11/2026) :
# liste fermée, évaluée par `defaut_des_conditions_jointes` seule, après les domaines par
# champ. `stock_vide_sans_valeur` : sous la forme B de N8 (P72), tout état produit par le
# moteur a IN = 0 dès que IN^vol = 0 ; égalités au sens `==` (−0,0 admis des deux côtés).
# Exclusions (avis de `macro`) : la réciproque IN = 0 ⇒ IN^vol = 0, que le moteur ne tient
# pas (il produit IN = 0 avec IN^vol > 0) ; toute borne du rapport IN/(UC·IN^vol) (limite
# déclarée, aucun contrôle). Les points 2 (N > N^pa avec U chargé indépendamment) et 3 (IN ≥ 0
# contrôlé à l'ouverture seulement) du commentaire de #122 relèvent de l'ADR 0015, point 12.5 :
# limites déclarées sur avis de `macro`, sans entrée dans cette liste (spécification,
# `eq:travail-chomage`, « État chargé », et `eq:production-variation-stocks`, « Contrôle du
# signe »).
CONDITIONS_JOINTES = (
    ConditionJointe("stock_vide_sans_valeur", ("IN_vol", "IN"),
                    lambda IN_vol, IN: not (IN_vol == 0.0 and IN != 0.0),
                    "IN^vol = 0 ⇒ IN = 0 (N7, N8 : IN_{t+1} = cm·IN^vol_{t+1})"),
)
if not all(set(c.champs) <= set(VARIABLE) for c in CONDITIONS_JOINTES):
    raise ValueError("schéma d'état : condition jointe sur une variable non déclarée")


def defaut_des_conditions_jointes(valeurs: Mapping[str, object]) -> str | None:
    """Motif de refus de la première condition jointe violée, sinon `None`.

    `valeurs` : nom de variable d'état → valeur, de types et domaines déjà contrôlés (les
    champs d'un `EtatPays`, ou ceux d'un pays relu par `charger`). Seule fonction
    d'évaluation de `CONDITIONS_JOINTES`, appelée par `_verifier_types` après les domaines
    par champ (état initial, `dataclasses.replace`, reprise) et par `charger` avant la
    construction, comme `defaut_de_domaine`, sans réparation ; **pas** par
    `etat_de_cloture` (ADR 0015, point 12.3, décision S6) : à la clôture, la condition
    tient par la forme de N8, ce que les tests établissent. Le motif nomme la condition,
    les champs lus et leurs valeurs.
    """
    for condition in CONDITIONS_JOINTES:
        valeurs_lues = tuple(valeurs[nom] for nom in condition.champs)
        if not condition.predicat(*valeurs_lues):
            lus = ", ".join(f"{nom} = {_valeur_en_clair(x)}"
                            for nom, x in zip(condition.champs, valeurs_lues, strict=True))
            return f"condition jointe {condition.nom} violée ({lus}) : {condition.texte}"
    return None


def _controler_identite(nom: str, type_: type, valeur: object) -> None:
    """Refuse un champ d'identité de type faux (`TypeError`) ou hors de son domaine
    (`ValueError`)."""
    if type(valeur) is not type_:
        raise TypeError(f"EtatPays.{nom} : {type_.__name__} attendu, "
                        f"{_valeur_en_clair(valeur)} reçu")
    motif = defaut_de_domaine(nom, valeur)
    if motif is not None:
        raise ValueError(f"EtatPays.{nom} : {motif}")


def _controler_type(variable: VariableEtat, valeur: object) -> None:
    """Refuse une variable d'état qui n'a pas exactement son type déclaré (`TypeError`)."""
    if not variable.admet(valeur):
        raise TypeError(f"EtatPays.{variable.nom} : {variable.description_du_type()} "
                        f"attendu, {_valeur_en_clair(valeur)} reçu")


def _controler_domaine(nom: str, valeur: object) -> None:
    """Refuse une variable d'état de bon type hors de son domaine (`ValueError`)."""
    motif = defaut_de_domaine(nom, valeur)
    if motif is not None:
        raise ValueError(f"EtatPays.{nom} : {motif}")


def _verifier_types(etat: object) -> None:
    """Refuse un `EtatPays` dont un champ n'a pas exactement son type déclaré, ou hors domaine.

    Contrôle complet de toute construction par `EtatPays(...)` : état initial,
    `dataclasses.replace`, reprise (D4) ; aucun argument ni champ ne le module. Après les
    types et les domaines par champ, les conditions jointes (`defaut_des_conditions_jointes`,
    `ValueError` ; ADR 0015, point 12.2).
    """
    for nom, type_ in CHAMPS_D_IDENTITE:
        _controler_identite(nom, type_, getattr(etat, nom))
    valeurs = {}
    for variable in VARIABLES:
        valeur = getattr(etat, variable.nom)
        _controler_type(variable, valeur)
        _controler_domaine(variable.nom, valeur)
        valeurs[variable.nom] = valeur
    motif = defaut_des_conditions_jointes(valeurs)
    if motif is not None:
        raise ValueError(f"EtatPays : {motif}")


EtatPays = dataclasses.make_dataclass(
    "EtatPays",
    [(nom, type_) for nom, type_ in CHAMPS_D_IDENTITE]
    + [(v.nom, _ANNOTATIONS[v.type]) for v in VARIABLES],
    frozen=True,
    slots=True,
    namespace={"__post_init__": _verifier_types},
    module=__name__,
)
EtatPays.__doc__ = """État d'un pays à l'ouverture d'un pas (ADR 0012, D1), gelé.

Champs engendrés depuis `CHAMPS_D_IDENTITE` et `VARIABLES`, tous obligatoires,
sans valeur par défaut ; un champ de type faux est refusé à la construction
(`TypeError`), un champ hors de son domaine aussi (`ValueError`, par
`defaut_de_domaine` : identifiant, graine, t, niveaux du registre, variables
des blocs), puis une condition jointe violée (`ValueError`, par
`defaut_des_conditions_jointes`). L'état de clôture d'un pas est construit par
`etat_de_cloture`, qui ne recontrôle ni le domaine des variables des blocs, contrôlé à
leur écriture, ni les conditions jointes, tenues par la forme des règles (ADR 0015, S6).
L'état d'un monde est une séquence d'`EtatPays` triée par identifiant, par
point de code Unicode.
"""

CHAMPS = tuple(f.name for f in dataclasses.fields(EtatPays))

# Propriétaires des variables d'état dont le domaine est contrôlé à la clôture du pas : le
# moteur (t, registre) et le noyau (positions, V^flux) ; les variables des blocs, contrôlées à
# l'écriture par `Vue.ecrire_etat`, n'y sont pas recontrôlées.
_PROPRIETAIRES_CONTROLES_A_LA_CLOTURE = frozenset(
    v.proprietaire for v in VARIABLES_MOTEUR + VARIABLES_NOYAU)


def etat_de_cloture(champs: dict[str, object]) -> EtatPays:
    """`EtatPays` du pas suivant, construit à la clôture du pas par `executer_pas`, seul
    appelant (ADR 0013, annotation du 16/11/2026, point 1 ; #144, point 1).

    `champs` porte exactement les champs de `EtatPays` (`TypeError` sinon, comme le
    constructeur). Le type de **tous** les champs est contrôlé, et le domaine des champs
    autres que les variables d'état des blocs (identité, `t`, registre, positions,
    V^flux), par `defaut_de_domaine`, seule fonction de domaine, avec les refus de
    `EtatPays` (`TypeError`, `ValueError`). Le domaine d'une variable d'état d'un bloc
    n'est pas contrôlé une seconde fois : sa valeur ne vient que de `_Pas.etat_suivant`,
    que seul `Vue.ecrire_etat` remplit, après son contrôle de domaine (une fois par
    variable et par pas). L'objet est construit sans passer par `EtatPays.__post_init__`,
    que rien ne module : l'état initial, `dataclasses.replace` et la reprise gardent le
    contrôle complet.

    **Voie qui garantit chaque contrôle dans le pas** (#160 ; ADR 0014, annotation du
    22/12/2026, point 5 ; P626). Tous sont maintenus : c'est la dernière garde avant
    l'état t + 1. « Ouverture » : valeur recopiée sans calcul de l'état d'ouverture, gelé
    et contrôlé à sa propre construction ; la voie suppose cet état valide, et la clôture
    peut être le seul contrôle du pas si un état a été altéré malgré le gel.

    - ensemble des champs : `executer_pas`, qui nomme l'identité, `t` et le registre,
      reçoit du noyau toutes ses variables (`clore_pas`) et refuse une variable de bloc
      non écrite ;
    - `identifiant`, `graine`, type et domaine : ouverture ;
    - `t`, type et borne basse : `ouvrir_pas` (entier) et `calendrier.date` (t ≥ 0), puis
      t + 1 ; **borne haute, t + 1 < 2^63 : seul contrôle** ;
    - `registre_prix`, type `tuple`, longueur et niveau P_t (float fini > 0) :
      `registre.avancer` ; les douze niveaux antérieurs, type et domaine : ouverture ;
    - positions et V^flux, type : `ouvrir_pas`, `GrandLivre.proposer` et
      `declarer_montant_couvert` n'admettent que des `float` ; finitude, seul
      domaine contrôlé ici : identités du noyau, qui refusent tout résidu non fini
      (`eq:noyau-cloture-poste` à chaque phase qui a des lignes,
      `eq:noyau-tolerance-cumulee` en phase 9) ;
    - variables d'état des blocs, type : `Vue.ecrire_etat`.
    """
    if champs.keys() != set(CHAMPS):
        manquants = [nom for nom in CHAMPS if nom not in champs]
        en_trop = sorted(set(champs) - set(CHAMPS))
        raise TypeError(f"état de clôture : champs manquants {manquants!r}, "
                        f"champs non déclarés {en_trop!r}")
    for nom, type_ in CHAMPS_D_IDENTITE:
        _controler_identite(nom, type_, champs[nom])
    controles = _PROPRIETAIRES_CONTROLES_A_LA_CLOTURE
    for variable in VARIABLES:
        valeur = champs[variable.nom]
        _controler_type(variable, valeur)
        if variable.proprietaire in controles:
            _controler_domaine(variable.nom, valeur)
    etat = object.__new__(EtatPays)
    for nom in CHAMPS:
        object.__setattr__(etat, nom, champs[nom])
    return etat

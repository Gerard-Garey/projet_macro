"""Lecture d'un fichier d'ordres : une ligne par ordre, « mois ; écart ».

- `mois` : entier de 1 à `DUREE` ;
- `écart` : écart du taux directeur à la règle, en points ; virgule ou point décimal, deux décimales au
  plus ; 0 rend le taux à la règle. L'écart tient jusqu'à l'ordre suivant.

Une ligne vide est ignorée, comme ce qui suit un « # ». L'ordre des lignes est libre ; deux ordres au
même mois sont refusés. Texte UTF-8. Le format du paquet de partie (#324) reste à fixer : celui-ci ne
sert qu'à ce rapport.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from nations.observation.comparaison_appariee import DUREE

JOURNAUX = Path(__file__).resolve().with_name("journaux")
JOURNAL_PAR_DEFAUT = JOURNAUX.joinpath("hausse_d_un_an.txt")

_LIGNE = re.compile(r"([0-9]{1,6})\s*;\s*([+\-−]?[0-9]{1,6}(?:[.,]([0-9]+))?)")
_DECIMALES = re.compile(r"[0-9]{1,2}")


_EXTRAIT = 40  # caractères cités au plus d'un texte illisible


class JournalIllisible(Exception):
    """Fichier absent, illisible ou mal écrit ; le message est une phrase, sans point final."""


@dataclass(frozen=True, slots=True)
class OrdreLu:
    """Écart de taux `ecart` (par an, en fraction : 0,01 = un point) à partir du mois `mois`."""

    mois: int
    ecart: float


def pas_du_mois(mois: int) -> int:
    return mois - 1


def mois_du_pas(pas: int) -> int:
    return pas + 1


def _extrait(texte: str) -> str:
    return f"{texte[:_EXTRAIT]}…" if texte[_EXTRAIT:] else texte


def lire_texte(texte: str) -> tuple[OrdreLu, ...]:
    """Ordres d'un texte, dans l'ordre des mois."""
    ordres: dict[int, OrdreLu] = {}
    for numero, ligne in enumerate(texte.splitlines(), start=1):
        utile = ligne.split("#")[0].strip()
        if not utile:
            continue
        lu = _LIGNE.fullmatch(utile)
        if lu is None:
            raise JournalIllisible(f"ligne {numero}, « {_extrait(utile)} » illisible ; attendu « mois ; écart en "
                                   "points », par exemple « 13 ; 0,5 »")
        mois = int(lu[1])
        if mois not in range(1, mois_du_pas(DUREE)):
            raise JournalIllisible(f"ligne {numero}, mois {mois} : entier de 1 à {DUREE} attendu")
        if mois in ordres:
            raise JournalIllisible(f"ligne {numero}, second ordre pour le mois {mois}")
        if lu[3] is not None and _DECIMALES.fullmatch(lu[3]) is None:
            raise JournalIllisible(f"ligne {numero}, écart « {_extrait(lu[2])} » : deux décimales au plus")
        # Points → fraction par décalage décimal, exact ; un seul arrondi, celui de `float`.
        ecart = Decimal(lu[2].replace(",", ".").replace("−", "-")).scaleb(-2)
        ordres[mois] = OrdreLu(mois, float(ecart))
    return tuple(ordres[mois] for mois in sorted(ordres))


def lire_fichier(chemin: Path) -> tuple[OrdreLu, ...]:
    try:
        texte = chemin.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise JournalIllisible(f"fichier introuvable, {chemin}") from None
    except UnicodeDecodeError:
        raise JournalIllisible(f"{chemin} n'est pas un fichier texte UTF-8") from None
    except (OSError, ValueError):
        raise JournalIllisible(f"fichier impossible à lire, {chemin}") from None
    return lire_texte(texte)

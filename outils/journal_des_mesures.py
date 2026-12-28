"""Partage de la spécification entre le corps et le journal des mesures (#319, décision M50).

Le **corps** décrit l'état en vigueur, le **journal** (annexe C, `\\label{sec:journal}`, dernière section du
document) garde ce qui a été publié puis remplacé (`docs/specification/CONVENTIONS.md`, § 4.5). Un outil ou un
test qui lit une valeur, une équation ou un tableau **en vigueur** passe par `corps` : une valeur que seul le
journal écrit ne la satisfait jamais. Une **ancienne** valeur se lit dans sa section d'origine ou dans la
sous-section du journal qui lui répond, `sec:journal-<section>` (`sous_section`).

Tant que le document n'a pas de journal, `corps` rend le texte entier et `sous_section` un texte vide.
Bibliothèque standard seulement ; n'importe ni `src/` ni `archive/`.
"""

from __future__ import annotations

import re
from functools import lru_cache

JOURNAL = "sec:journal"
PREFIXE = JOURNAL + "-"  # sous-section du journal : sec:journal-<section>, <section> étant sec:<section>
_SECTION = re.compile(r"\\section\*?(?![A-Za-z])")


def _hors_commentaire(motif: re.Pattern, texte: str, debut: int = 0, fin: int | None = None) -> list[int]:
    """Positions de `motif` entre `debut` et `fin`, hors commentaire (aucun `%` non échappé avant elles sur la ligne)."""
    return [m.start() for m in motif.finditer(texte, debut, len(texte) if fin is None else fin)
            if not re.search(r"(?<!\\)%", texte[texte.rfind("\n", 0, m.start()) + 1:m.start()])]


def _positions(motif: str, texte: str) -> list[int]:
    """Positions des `\\label{motif}` écrits hors d'un commentaire."""
    return _hors_commentaire(re.compile(r"\\label\{" + motif + r"\}"), texte)


@lru_cache(maxsize=8)
def debut_du_journal(texte: str) -> int:
    """Position du `\\section` qui porte `sec:journal`, ou la fin du texte sans journal. Un journal ambigu (label
    répété, sous-section hors de lui, autre section après lui) est refusé : le corps ne serait pas délimité."""
    if JOURNAL not in texte:
        return len(texte)
    labels, sous_sections = _positions(JOURNAL, texte), _positions(PREFIXE + "[^}]*", texte)
    if not labels:
        if sous_sections:
            raise ValueError(f"sous-section {PREFIXE}… sans section \\label{{{JOURNAL}}}")
        return len(texte)
    if len(labels) > 1:
        raise ValueError(f"{JOURNAL} : label présent {len(labels)} fois")
    sections = _hors_commentaire(_SECTION, texte, 0, labels[0])
    if not sections:
        raise ValueError(f"{JOURNAL} : aucun \\section ne le précède")
    if _hors_commentaire(_SECTION, texte, labels[0]):
        raise ValueError(f"{JOURNAL} : le journal n'est pas la dernière section du document")
    if sous_sections and sous_sections[0] < sections[-1]:
        raise ValueError(f"sous-section {PREFIXE}… écrite avant le journal")
    return sections[-1]


def corps(texte: str) -> str:
    """Texte de la spécification avant le journal : préfixe du texte, donc numéros de ligne inchangés."""
    return texte[:debut_du_journal(texte)]


def lignes_du_corps(lignes: list[str]) -> list[str]:
    """Lignes du texte avant le `\\section` du journal, mêmes indices."""
    texte = "\n".join(lignes)
    debut = debut_du_journal(texte)
    return lignes if debut == len(texte) else lignes[:texte.count("\n", 0, debut)]


def section_d_origine(texte: str, label: str) -> str:
    """Label de la section (`\\section`) du corps qui contient `label` (sous-section, tableau, ou elle-même). Un
    tableau entièrement ancien, passé au journal avec son label, rend la section de sa sous-section."""
    avant = corps(texte)
    position = avant.find(f"\\label{{{label}}}")
    if position < 0:
        for morceau in re.split(r"(?=\\label\{" + PREFIXE + ")", texte[len(avant):])[1:]:
            if f"\\label{{{label}}}" in morceau:
                return "sec:" + re.match(r"\\label\{" + PREFIXE + r"([^}]*)\}", morceau).group(1)
        raise LookupError(f"label introuvable : {label}")
    if not (sections := _hors_commentaire(_SECTION, avant, 0, position)):
        raise LookupError(f"{label} : hors de toute section")
    return re.compile(r"\\label\{(sec:[^}]*)\}").search(avant, sections[-1]).group(1)


def sous_section(texte: str, label: str) -> str:
    """Texte de la sous-section du journal qui répond à la section d'origine de `label`, ses tableaux compris ; vide
    si elle n'existe pas."""
    debut = debut_du_journal(texte)
    if debut == len(texte):
        return ""
    cible = PREFIXE + section_d_origine(texte, label).removeprefix("sec:")
    position = texte.find(f"\\label{{{cible}}}", debut)
    if position < 0:
        return ""
    suite = _hors_commentaire(re.compile(r"\\(?:sub)?section\*?(?![A-Za-z])"), texte, position)
    return texte[position:suite[0] if suite else len(texte)]

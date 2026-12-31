"""Écriture des nombres : virgule, deux décimales, signe « − » (U+2212), jamais de zéro signé."""

from __future__ import annotations

from nations.leviers.diagnostics import en_points


def _ascii(x: float, signe: bool) -> str:
    texte = f"{x:+.2f}" if signe else f"{x:.2f}"
    return "0,00" if texte in ("+0.00", "-0.00") else texte.replace(".", ",")


def typographie(texte: str) -> str:
    """Tiret ASCII d'un nombre remplacé par le signe moins."""
    return texte.replace("-", "−")


def niveau(x: float) -> str:
    """Nombre sans « + »."""
    return typographie(_ascii(x, False))


def ecart(x: float) -> str:
    """Nombre précédé de « + » s'il est positif."""
    return typographie(_ascii(x, True))


def points(x: float, *, signe: bool) -> str:
    """Nombre suivi de « point », accordé au nombre écrit (`nations.leviers`)."""
    return typographie(en_points(_ascii(x, signe)))

"""Valeurs publiées en attente de republication : échec attendu qui vise sa cause (`CLAUDE.md`, « Règles des tests » ; D-681).

Entre le commit de code qui déplace une valeur et le commit de republication qui corrige le texte, le test de cette valeur
porte `marque(issue)` et appelle `comparer(obtenu, publie=…, mesure=…)` :
- `obtenu` égale la valeur encore publiée : le test passe, donc échoue par sa marque stricte, qui est à retirer ;
- `obtenu` égale la valeur mesurée avec le code présent : `EnAttente`, seule exception que couvre la marque ;
- toute autre valeur : `AssertionError` ordinaire, hors de la marque, la batterie échoue.

Republier : la valeur mesurée devient la valeur publiée, `comparer` redevient une égalité et la marque disparaît.
Chargé par `tests/conftest.py` sous le nom `republication`.
"""

import pytest


class EnAttente(AssertionError):
    """La mesure est celle du code présent, et non celle du texte."""


def marque(issue, objet="valeur publiée"):
    return pytest.mark.xfail(strict=True, raises=EnAttente, reason=f"{issue} : {objet}, à republier")


def comparer(obtenu, *, publie, mesure):
    if obtenu == publie:
        return
    assert obtenu == mesure, "ni la valeur publiée, ni celle mesurée avec le code présent"
    raise EnAttente(f"mesuré {obtenu!r}, publié {publie!r}")

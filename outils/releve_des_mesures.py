"""Relevé versionné des « Mesures publiées » des tests d'invariants, et sa comparaison (#301 ;
décision CV-49 du mainteneur du 25/12/2026).

À lancer après un changement de calibration ou de règle, sur le journal des tests d'invariants :

    uv run pytest -q tests/invariants -n auto --dist loadfile -m "not budget" > journal.txt
    uv run python outils/releve_des_mesures.py journal.txt             # compare, liste les écarts
    uv run python outils/releve_des_mesures.py journal.txt --ecrire    # écrit le relevé

Le relevé (`outils/mesures_publiees.txt`) est la section du journal, titres et lignes, durées
et commit de l'exécution retirés, dans l'ordre alphabétique des titres : un changement s'y lit en diff. L'outil dit ce qui a
bougé, non si la spécification le cite : les valeurs qui portent un verdict ou une phrase sont liées
au texte par `tests/invariants/valeurs_liees.py`. Ni batterie, ni étape de la CI.

**Comparaison**, ligne à ligne sous chaque titre : le texte entre les nombres est identique ; un
nombre écrit avec un point ou un exposant ne diffère pas de plus d'une unité de sa dernière décimale,
celle de l'écriture la plus fine des deux (« 0.5 » et « 0.499999 » sont égaux, « 0.5 » et « 1 » non) ;
un entier est identique. Limites déclarées : sur une mantisse à deux chiffres, la règle admet de 1 à
10 % d'écart (4 % sur 2,5e-5) ; le format `:g` supprime les zéros finals, et deux valeurs qui
s'écrivent toutes deux court, « 0.5 » et « 0.6 », sont admises quoique publiées à six chiffres. Un nombre d'au plus
`ARRONDI` en valeur absolue des deux côtés est un résidu de double précision, admis sans comparaison.
Autre limite : le pas où un résidu est le plus grand peut changer avec le processeur sans que rien
d'autre ne change ; l'écart est alors listé.

Codes de sortie : 0 aucun écart (ou relevé écrit), 1 écarts, 2 journal ou relevé absent, illisible ou
sans mesure, ou journal dont un test a échoué. Avec `--ecrire`, les titres retirés du relevé sont
affichés.
"""

import argparse
import re
import sys
from decimal import Decimal
from pathlib import Path

RELEVE = Path(__file__).resolve().parent / "mesures_publiees.txt"
ENTETE = ("# Relevé des « Mesures publiées » des tests d'invariants, écrit par "
          "outils/releve_des_mesures.py --ecrire ; ne pas modifier à la main.")
ARRONDI = Decimal("1e-9")
DEBUT = re.compile(r"^=+ Mesures publiées")
FIN = re.compile(r"^(=|\d+ (passed|failed|skipped|xfailed|error))")
BILAN = re.compile(r"\b\d+ (?:passed|failed|errors?|skipped|xfailed|xpassed)\b.* in \d")
ECHEC = re.compile(r"\b\d+ (?:failed|errors?)\b")
DUREE = re.compile(r"\b\d+(?:\.\d+)? s\b")
COMMIT = re.compile(r"\bcommit [0-9a-f]{40}(?: \(arbre modifié\))?")
NOMBRE = re.compile(r"(?<![\w.,])[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?(?![\w]|[.,]\d)")


class Illisible(Exception):
    """Journal ou relevé sans mesure lisible."""


def lire(texte: str) -> dict[str, list[str]]:
    """Titre → lignes publiées (deux espaces en tête), durées et commit retirés. Un titre répété est refusé :
    ses mesures ne s'apparieraient pas."""
    mesures: dict[str, list[str]] = {}
    titre = None
    for ligne in texte.splitlines():
        ligne = COMMIT.sub("commit <commit>", DUREE.sub("<durée>", ligne.rstrip()))
        if not ligne or ligne == ENTETE:
            continue
        if ligne.startswith("  "):
            if titre is None:
                raise Illisible(f"ligne de mesure sans titre : {ligne[:80]!r}")
            mesures[titre].append(ligne)
            continue
        if ligne in mesures:
            raise Illisible(f"titre publié deux fois : {ligne[:120]!r}")
        titre = ligne
        mesures[titre] = []
    if not mesures:
        raise Illisible("aucune mesure publiée")
    return mesures


def section(journal: str) -> str:
    """Section « Mesures publiées » d'un journal de pytest, sans son titre ni le bilan qui la suit."""
    lignes = iter(journal.splitlines())
    if not any(DEBUT.match(ligne) for ligne in lignes):
        raise Illisible("section « Mesures publiées » absente du journal")
    retenues, bilan = [], None
    for ligne in lignes:
        if bilan is None and not FIN.match(ligne):
            retenues.append(ligne)
        elif BILAN.search(ligne):
            bilan = ligne
        elif bilan is None:
            bilan = ""
    if not bilan:
        raise Illisible("journal tronqué : bilan de pytest absent après les mesures")
    if ECHEC.search(bilan):
        raise Illisible(f"tests en échec, mesures incomplètes ou fausses : {bilan.strip('= ')}")
    return "\n".join(retenues)


def nombres_egaux(a: str, b: str) -> bool:
    """Égalité à une unité de la dernière décimale de l'écriture la plus fine (règle du module)."""
    if a == b:
        return True
    x, y = Decimal(a), Decimal(b)
    if abs(x) <= ARRONDI and abs(y) <= ARRONDI:
        return True
    if not re.search(r"[.e]", a) and not re.search(r"[.e]", b):
        return False
    unite = min(Decimal(1).scaleb(d.as_tuple().exponent) for d in (x, y))
    return abs(x - y) <= unite


def lignes_egales(a: str, b: str) -> bool:
    x, y = NOMBRE.findall(a), NOMBRE.findall(b)
    return (NOMBRE.sub("#", a) == NOMBRE.sub("#", b) and len(x) == len(y)
            and all(map(nombres_egaux, x, y)))


def ecarts(reference: dict[str, list[str]], mesures: dict[str, list[str]]) -> list[str]:
    """Écarts à publier, titre par titre, dans l'ordre alphabétique."""
    rendus = []
    for titre in sorted(reference.keys() | mesures.keys()):
        if titre not in mesures:
            rendus.append(f"- {titre}\n    absente du journal")
        elif titre not in reference:
            rendus.append(f"- {titre}\n    absente du relevé")
        else:
            avant, apres = reference[titre], mesures[titre]
            if len(avant) == len(apres):
                changees = [f"    avant :{a[1:]}\n    après :{b[1:]}" for a, b in zip(avant, apres)
                            if not lignes_egales(a, b)]
            else:  # lignes sans égale de l'autre côté
                changees = [f"    {len(avant)} lignes au relevé, {len(apres)} au journal",
                            *(f"    {nom} :{x[1:]}" for nom, ici, la in (("avant", avant, apres),
                                                                        ("après", apres, avant))
                              for x in ici if not any(lignes_egales(x, y) for y in la))]
            if changees:
                rendus.append("\n".join([f"- {titre}", *changees]))
    return rendus


def main(arguments: list[str] | None = None, releve: Path = RELEVE) -> int:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("journal", type=Path, help="sortie de pytest sur tests/invariants")
    analyse.add_argument("--ecrire", action="store_true", help="écrit le relevé au lieu de comparer")
    options = analyse.parse_args(arguments)
    try:
        mesures = lire(section(options.journal.read_text(encoding="utf-8")))
        if options.ecrire:
            anciens = lire(releve.read_text(encoding="utf-8")) if releve.exists() else {}
            for titre in sorted(anciens.keys() - mesures.keys()):
                print(f"retiré du relevé : {titre}")
            releve.write_text("\n".join([ENTETE, *(x for titre in sorted(mesures)
                                                    for x in (titre, *mesures[titre]))]) + "\n",
                              encoding="utf-8")
            print(f"{releve.name} écrit : {len(mesures)} titres")
            return 0
        listes = ecarts(lire(releve.read_text(encoding="utf-8")), mesures)
    except (OSError, UnicodeDecodeError, Illisible) as defaut:
        print(f"releve_des_mesures : {defaut}", file=sys.stderr)
        return 2
    print("\n".join([*listes, f"{len(listes)} titres en écart sur {len(mesures)}"]))
    return 1 if listes else 0


if __name__ == "__main__":
    sys.exit(main())

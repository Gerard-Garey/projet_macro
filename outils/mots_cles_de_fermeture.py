"""Contrôle des mots-clés de fermeture dans les messages de commit et le titre de PR (#216).

**Objet.** GitHub ferme une issue dès qu'un message de commit fusionné dans
`main` contient un mot-clé de fermeture suivi d'un renvoi d'issue, même dans
une phrase négative : « Pas de » suivi du mot-clé et du renvoi à #114
(`17c26c2`) a fermé #114. La règle de `CLAUDE.md` (« Mots-clés de fermeture
dans le seul corps de PR ») est contrôlée ici par script (principe 7 des
workflows).

**Entrées.** Un intervalle git (`<base>..<tête>`), dont tous les commits sont
lus, commits de fusion compris ; en option, le titre de la PR (`--titre=…`),
que GitHub peut recopier dans le message du commit de fusion. Le corps de la
PR n'est pas contrôlé : les lignes de fermeture y sont voulues.

**Ce qui est refusé.** Un des neuf mots-clés (close, closes, closed, fix,
fixes, fixed, resolve, resolves, resolved), mot entier, majuscules ou
minuscules, suivi d'un renvoi. Entre les deux : des blancs, un retour à la
ligne compris (message replié), et au plus un deux-points. Des marques
d'emphase Markdown (`*` ou `_`, trois de suite au plus) peuvent border le
mot-clé et le renvoi. Un renvoi est :

- `#N` ;
- `propriétaire/dépôt#N` (ou `dépôt#N`) ;
- `GH-N` ;
- l'adresse `https://github.com/propriétaire/dépôt/issues/N` (ou `/pull/N`).

Le contrôle est volontairement plus large que la syntaxe de GitHub là où
celle-ci n'a pas été vérifiée (adresse, `GH-N`, retour à la ligne, blanc
absent ou placé avant le deux-points) : un refus de trop coûte une
reformulation, un oubli ferme une issue. « sans fermeture de #N » et « #N
reste ouverte » sont acceptés.

**Limites.** Ne sont pas signalés, après un mot-clé : un renvoi écrit en lien
Markdown (`[#N](…)`), un renvoi entre accents graves ou entre parenthèses, un
renvoi précédé d'une espace de largeur nulle (U+200B). L'effet de ces trois
dernières formes chez GitHub n'est pas établi.
Si la base est ancienne, un commit déjà dans `main` peut être signalé : l'écart
va dans le sens sûr.

**Sortie.** Une ligne par passage : SHA complet (ou « titre de la PR »),
numéro de ligne dans le message (1 pour le sujet), passage. Seul le passage
reconnu est imprimé, jamais le reste du texte, qui n'est pas fiable.

**Codes de sortie.** 0 : rien trouvé ; 1 : au moins un passage ; 2 : contrôle
impossible (intervalle mal formé, inconnu ou sans commit, historique
superficiel, git absent), qui ne se lit donc pas comme un succès.

Bibliothèque standard seulement ; n'importe ni `src/` ni `archive/`.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
TITRE = "titre de la PR"

FERMETURE = re.compile(
    r"""
    (?<!\w) _{0,3} (?: close[sd]? | fix(?:es|ed)? | resolve[sd]? ) [*_]{0,3} (?!\w)
    (?: \s* : [*_]{0,3} )? \s* [*_]{0,3}
    (?:
        (?: \w[\w.-]* (?: / [\w.-]+ )? )? \# [0-9]+
      | GH-[0-9]+
      | <? https?://(?:www\.)?github\.com/ [\w.-]+ / [\w.-]+ /(?:issues|pull)/ [0-9]+
    )
    _{0,3} (?!\w)
    """,
    re.IGNORECASE | re.VERBOSE,
)


class ControleImpossible(RuntimeError):
    """Les messages n'ont pas pu être lus ; le message dit pourquoi."""


@dataclass(frozen=True)
class Passage:
    """Mot-clé suivi d'un renvoi. `source` : SHA du commit, ou TITRE."""

    source: str
    ligne: int  # à partir de 1 ; ligne du mot-clé
    texte: str  # blancs réduits à une espace


def passages(source: str, message: str) -> list[Passage]:
    """Passages de `message` que GitHub lirait comme une fermeture."""
    return [
        Passage(source, message.count("\n", 0, m.start()) + 1, " ".join(m.group().split()))
        for m in FERMETURE.finditer(message)
    ]


def _git(depot: Path, *arguments: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(depot), *arguments], capture_output=True, check=False)
    except OSError as erreur:
        raise ControleImpossible(f"git ne s'exécute pas ({erreur.strerror or erreur})") from erreur
    if r.returncode != 0:
        raise ControleImpossible(
            f"git {arguments[0]} : {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8", "replace")


def messages(intervalle: str, depot: Path = RACINE) -> list[tuple[str, str]]:
    """(SHA, message) de chaque commit de l'intervalle, du plus récent au plus ancien."""
    base, _, tete = intervalle.partition("..")
    # git lirait une borne vide comme HEAD ; « a... » en a une aussi.
    if not base or not tete.strip("."):
        raise ControleImpossible(f"intervalle attendu sous la forme <base>..<tête>, lu « {intervalle} »")
    # Un clone superficiel tronque l'intervalle sans le dire.
    if _git(depot, "rev-parse", "--is-shallow-repository").strip() != "false":
        raise ControleImpossible("historique superficiel : l'intervalle peut être tronqué "
                                 "(git fetch --unshallow, ou fetch-depth: 0 dans la CI)")
    sortie = _git(depot, "log", "-z", "--no-show-signature", "--encoding=UTF-8",
                  "--format=%H%n%B", "--end-of-options", intervalle, "--")
    lus = []
    for bloc in sortie.split("\0"):
        if bloc:
            sha, _, message = bloc.partition("\n")
            lus.append((sha, message))
    if not lus:
        raise ControleImpossible(f"aucun commit dans l'intervalle « {intervalle} »")
    return lus


def main(arguments: list[str] | None = None) -> int:
    """Point d'entrée ; codes de sortie dans l'en-tête du script."""
    analyseur = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    analyseur.add_argument("intervalle", help="intervalle git, par exemple origin/main..HEAD")
    analyseur.add_argument("--titre", help="titre de la PR, contrôlé aussi (écrire --titre=…)")
    options = analyseur.parse_args(arguments)
    try:
        commits = messages(options.intervalle)
    except ControleImpossible as erreur:
        print(f"contrôle impossible : {erreur}", file=sys.stderr)
        return 2
    trouves = [p for sha, message in commits for p in passages(sha, message)]
    if options.titre is not None:
        trouves += passages(TITRE, options.titre)
    controle = f"{len(commits)} message(s) de commit" + (
        "" if options.titre is None else " et le titre de la PR")
    if not trouves:
        print(f"Aucun mot-clé de fermeture dans {controle}.")
        return 0
    print(f"{len(trouves)} mot(s)-clé(s) de fermeture dans {controle} :")
    for p in trouves:
        print(f"  {p.source}, ligne {p.ligne} : « {p.texte} »")
    print("GitHub fermerait l'issue à la fusion, même si la phrase est négative. Écrire "
          "« sans fermeture de #N » ou « #N reste ouverte » ; la fermeture voulue va dans "
          "le corps de la PR (CLAUDE.md, « Git et GitHub »).")
    return 1


if __name__ == "__main__":
    # La console Windows n'est pas toujours en UTF-8 : sortie forcée en UTF-8.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())

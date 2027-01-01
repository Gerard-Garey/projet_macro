"""`uv run python -m nations.interface [journal]` : rapport de l'effet d'une décision de taux.

Codes de sortie : 0, rapport écrit sur la sortie standard ; 1, ordre ou journal refusé, arrêt du modèle
ou sortie standard impossible à écrire, dit en clair sur la sortie d'erreur ; 2, commande mal écrite.
Une sortie d'erreur inutilisable perd la phrase, sans changer le code.
Une sortie standard fermée (`>&-`) rend 1 si Python est lancé directement, mais 0 par `uv run` : `uv` la
remplace par `/dev/null`, et le programme ne peut pas le savoir.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Sequence
from pathlib import Path

from nations.interface.journal import JOURNAL_PAR_DEFAUT, JournalIllisible, lire_fichier
from nations.interface.messages import AUCUNE_SIMULATION, arret, refus
from nations.interface.partie import jouer
from nations.interface.rapport import mettre_en_page, paragraphe
from nations.interface.version import version
from nations.leviers.catalogue import ECART_TAUX
from nations.leviers.diagnostics import RefusDeSaisie, en_points, en_pour_cent
from nations.moteur.diagnostics import ARRETS
from nations.observation.comparaison_appariee import DUREE

# Limite du catalogue, écrite comme dans un refus.
_HAUSSE_MAX = en_points(en_pour_cent(ECART_TAUX.borne.hausse_max, ECART_TAUX.neutre)[0])

AIDE = f"""\
Rapport : effet d'une décision de taux directeur, comparée au même pays sans décision.

  uv run python -m nations.interface              exemple : un point de plus pendant un an
  uv run python -m nations.interface FICHIER      vos ordres
  uv run python -m nations.interface --aide       cette aide

FICHIER : texte UTF-8, un ordre par ligne, « mois ; écart en points au-dessus de la règle ».
L'écart tient jusqu'à l'ordre suivant ; 0 rend le taux à la règle ; « # » ouvre un commentaire.
Mois : de 1 à {DUREE}. Écart : deux décimales au plus.
Limites : au plus {_HAUSSE_MAX} au-dessus de la règle ; au mois 1, une baisse ne peut pas mener à un taux
négatif ; plus tard, elle est acceptée, avec une alerte si la règle du mois 1, plus votre écart,
donne un taux négatif. Le rapport signale les mois où le taux directeur ou le taux des dépôts est
négatif.
Exemple :
  1 ; 1
  13 ; 0
Exemples fournis : src/nations/interface/journaux/
"""


def _ecrire(flux, texte: str, code: int) -> int:
    """Écrit en UTF-8, fins de ligne « \\n », quel que soit le poste ; un nom de fichier non
    représentable est échappé. Rend `code` ; 1, avec une phrase, si la sortie standard ne peut pas être
    écrite (disque plein) ou est fermée (`flux` vaut alors `None`). Un tube fermé par son lecteur
    (`| head`) n'est pas une erreur ; une sortie d'erreur inutilisable ne change pas `code`."""
    if flux is None:
        return _rapport_non_ecrit() if code == 0 else code
    try:
        flux.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
        flux.write(texte)
        flux.flush()
    except OSError as erreur:
        # Le texte resté en attente part au néant : l'interpréteur le réécrirait en se fermant.
        os.dup2(os.open(os.devnull, os.O_WRONLY), flux.fileno())
        if isinstance(erreur, BrokenPipeError):
            return code
        if flux is sys.stdout:
            return _rapport_non_ecrit()
    return code


def _rapport_non_ecrit() -> int:
    return _dire("Le rapport n'a pas pu être écrit en entier. Vérifiez la destination et la place libre sur "
                 "le disque, puis relancez la commande.")


def _dire(*phrases: str) -> int:
    return _ecrire(sys.stderr,
                   "".join(f"{ligne}\n" for phrase in phrases for ligne in paragraphe(phrase)), 1)


def main(arguments: Sequence[str]) -> int:
    if any(a in ("-h", "--help", "--aide") for a in arguments):
        return _ecrire(sys.stdout, AIDE, 0)
    if len(arguments) not in (0, 1) or any(a.startswith("-") for a in arguments):
        return _ecrire(sys.stderr, AIDE, 2)
    try:
        resultat = jouer(lire_fichier(Path(arguments[0]) if arguments else JOURNAL_PAR_DEFAUT))
    except JournalIllisible as erreur:
        return _dire(f"Journal refusé : {erreur}.", AUCUNE_SIMULATION)
    except RefusDeSaisie as erreur:
        return _dire(refus(erreur), AUCUNE_SIMULATION)
    except ARRETS as erreur:
        return _dire(*arret(erreur))
    return _ecrire(sys.stdout, mettre_en_page(resultat, version()), 0)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

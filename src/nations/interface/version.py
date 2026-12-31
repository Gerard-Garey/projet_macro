"""Commit du moteur exécuté, lu par `git` à chaque rapport, sans écriture."""

from __future__ import annotations

import subprocess
from pathlib import Path

INCONNUE = "version inconnue"
_ICI = Path(__file__).resolve().parent
_SRC = _ICI.parents[1]
_DELAI = 10  # secondes


def _git(dossier: Path, *arguments: str) -> str | None:
    """Sortie de `git`, ou `None` s'il est absent, refuse le dossier ou ne répond pas."""
    try:
        rendu = subprocess.run(["git", "--no-optional-locks", *arguments], cwd=dossier,
                               capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=_DELAI, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return rendu.stdout.strip() if rendu.returncode == 0 else None


def version(src: Path = _SRC) -> str:
    """« <commit> », « <commit>, src/ modifié » si `src/` diffère du commit, fichiers non suivis
    compris, ou « version inconnue » : sans `git`, ou si le paquet n'est pas dans le `src/` d'un
    dépôt (paquet installé ailleurs, dont le dépôt englobant ne dirait rien)."""
    commit = _git(src, "rev-parse", "--short", "HEAD")
    if not commit or _git(src, "rev-parse", "--show-prefix") != "src/":
        return INCONNUE
    if not _git(src, "ls-files", "nations/__init__.py"):
        return INCONNUE
    etat = _git(src, "status", "--porcelain", "--", ".")
    if etat is None:
        return INCONNUE
    return f"{commit}, src/ modifié" if etat else commit

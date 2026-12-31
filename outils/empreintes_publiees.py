"""Outils longs relancés et comparés aux empreintes publiées par la spécification (#309).

**Objet.** Les outils longs d'`OUTILS` vivent hors des batteries ; leurs verdicts fondent des textes
publiés, la spécification donnant pour certains l'empreinte SHA-256 de leur sortie. Ce script en
relance un et compare ce qu'il rend à ce qui est publié, pour qu'un verdict périmé se voie. Le workflow
`.github/workflows/outils-longs.yml`, lancé à la demande, l'exécute pour chaque outil d'`OUTILS`.

**Valeur attendue.** Elle est lue dans la spécification, dans le paragraphe qui publie la commande
de l'outil, jamais recopiée ici : republier une empreinte ne demande de modifier que le texte. Zéro
ou plusieurs valeurs distinctes lues est un refus (code 2), jamais une comparaison omise. La valeur
en vigueur se lit dans le corps seul ; une valeur différente que le journal des mesures (`sec:journal`)
porterait sans la barrer est refusée de même.

**Ce qui est jugé**, par outil (`OUTILS`) :
- le code de sortie, égal au code publié : 0, sauf `mesures_de_linearisation.py` (1, la ligne 4 du
  critère I1 est non tenue, #272) ; `trajectoires_apres_choc.py` est revenu à 0 par la décision P716
  (2 depuis #340, θ_G × 0,95 à ζ = 4 n'étant pas exécuté) ;
- l'empreinte **normalisée**, quand la spécification en publie une (`mesures_longues.py`,
  `trajectoires_apres_choc.py`, `mesures_de_linearisation.py`).

**Ce qui est publié sans être jugé** :
- `forme_arithmetique_131.py` n'a qu'une empreinte **brute**, « comparable sur une même machine
  seulement » : une différence est une alerte, pas un écart ;
- `mesures_publiees_241_252.py` n'a **aucune empreinte publiée** : il compare lui-même chaque
  chiffre à la valeur publiée et rend 1 si l'un n'est pas reproduit ; son code le juge ;
- `sondes_publiees.py` (toutes les sondes) n'en a pas non plus : il rend 1 si un verdict n'est pas
  tenu ou une grandeur macroscopique pas reproduite ; son code le juge.

**Usage.**

    uv run python outils/empreintes_publiees.py NOM     # NOM : une clé d'OUTILS

La sortie de l'outil est reproduite, puis le bilan. Codes de sortie : 0 conforme (alerte comprise) ;
1 écart ; 2 non concluant (valeur publiée ou empreinte de l'outil introuvable ou ambiguë).
Bibliothèque standard seulement ; n'importe ni `src/` ni `archive/`.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SPEC = RACINE / "docs" / "specification" / "nations_et_marches.tex"


def _charger_journal():
    """Module `journal_des_mesures`, voisin de ce script, chargé par son chemin (corps et journal, #319)."""
    nom = "journal_des_mesures"
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, Path(__file__).resolve().parent / (nom + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


jm = _charger_journal()

CONFORME, ECART, NON_CONCLUANT = 0, 1, 2
NORMALISEE, BRUTE = "normalisée", "brute"

# Empreinte dans la spécification, coupée ou non en deux moitiés. `[^\\]` exclut une valeur barrée
# (`\barre{…}`) entre le libellé et l'empreinte.
_HEXA = r"\\nolinkurl\{([0-9a-f]{64}|[0-9a-f]{32}\}\\allowbreak\\nolinkurl\{[0-9a-f]{32})\}"
PUBLIEE = {
    NORMALISEE: re.compile(r"empreinte normalisée[^\\]{0,40}" + _HEXA),
    BRUTE: re.compile(r"empreinte SHA-256 des lignes précédentes[^\\]{0,80}" + _HEXA),
}
# Empreinte dans la sortie de l'outil : en fin de ligne, après le dernier « : ».
MESUREE = {
    NORMALISEE: re.compile(r"^SHA-256 normalisée \(.*\) : ([0-9a-f]{64})$", re.MULTILINE),
    BRUTE: re.compile(r"^SHA-256 de la sortie \(lignes précédentes\) : ([0-9a-f]{64})$", re.MULTILINE),
}


@dataclass(frozen=True)
class Outil:
    """Options de l'outil, code de sortie publié, nature de l'empreinte publiée (None : aucune)."""

    options: tuple[str, ...]
    code: int
    empreinte: str | None


OUTILS = {
    "mesures_longues": Outil(("--strict",), 0, NORMALISEE),
    "trajectoires_apres_choc": Outil(("--strict",), 0, NORMALISEE),
    "mesures_de_linearisation": Outil(("--strict",), 1, NORMALISEE),
    "forme_arithmetique_131": Outil(("--strict",), 0, BRUTE),
    "mesures_publiees_241_252": Outil((), 0, None),
    "sondes_publiees": Outil(("toutes",), 0, None),
}


class NonConcluant(ValueError):
    """Valeur publiée ou mesurée introuvable ou ambiguë ; le message dit laquelle."""


def unique(valeurs, quoi: str) -> str:
    """L'unique valeur distincte ; refuse sinon."""
    distinctes = sorted(set(valeurs))
    if len(distinctes) != 1:
        raise NonConcluant(f"{quoi} : {len(distinctes)} valeurs lues, une attendue {distinctes}")
    return distinctes[0]


def empreinte_publiee(nom: str, spec: str) -> str | None:
    """Empreinte publiée de l'outil `nom` : dans les paragraphes (une ligne du source) du corps de
    `spec` qui citent sa commande, après elle. None si `OUTILS` n'en déclare aucune. Le journal ne la
    fournit jamais ; une autre empreinte qu'il porterait non barrée est refusée."""
    nature = OUTILS[nom].empreinte
    if nature is None:
        return None
    commande = re.compile(r"\\texttt\{uv run python outils/" + re.escape(nom.replace("_", r"\_"))
                          + r"\.py[ }]")

    def lues(texte: str) -> list[str]:
        trouvees = []
        for ligne in texte.splitlines():
            citee = commande.search(ligne)
            if citee:
                trouvees += [re.sub(r"[^0-9a-f]", "", m.group(1).replace(r"\allowbreak\nolinkurl", ""))
                             for m in PUBLIEE[nature].finditer(ligne, citee.end())]
        return trouvees

    try:
        corps = jm.corps(spec)
    except ValueError as erreur:  # journal mal délimité : rien n'est comparable
        raise NonConcluant(str(erreur)) from erreur
    publiee = unique(lues(corps), f"{nom}, empreinte {nature} publiée par la spécification")
    return unique([publiee, *lues(spec)], f"{nom}, empreinte {nature} du corps et du journal, non barrée")


def juger(nom: str, publiee: str | None, sortie: str, code: int) -> tuple[list[str], list[str]]:
    """(écarts, alertes) de la `sortie` et du `code` de l'outil `nom` à ce qui est publié."""
    outil = OUTILS[nom]
    ecarts, alertes = [], []
    if code != outil.code:
        ecarts.append(f"code de sortie {code}, publié {outil.code}")
    if outil.empreinte is not None:
        mesuree = unique(MESUREE[outil.empreinte].findall(sortie),
                         f"{nom}, empreinte {outil.empreinte} de la sortie")
        if mesuree != publiee:
            texte = f"empreinte {outil.empreinte} {mesuree}, publiée {publiee}"
            if outil.empreinte == BRUTE:
                alertes.append(f"{texte} ; comparable sur une même machine seulement, non jugée")
            else:
                ecarts.append(texte)
    return ecarts, alertes


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    parser.add_argument("nom", choices=list(OUTILS), help="outil à relancer")
    nom = parser.parse_args(argv).nom
    try:
        # Lue avant l'essai : une valeur introuvable n'attend pas la fin d'un long calcul.
        publiee = empreinte_publiee(nom, SPEC.read_text(encoding="utf-8"))
        print(f"{nom} : empreinte publiée {publiee or 'aucune'}, code publié {OUTILS[nom].code}",
              flush=True)
        rendu = subprocess.run(
            [sys.executable, str(RACINE / "outils" / f"{nom}.py"), *OUTILS[nom].options],
            stdout=subprocess.PIPE, encoding="utf-8", cwd=RACINE, check=False)
        print(rendu.stdout, end="")
        ecarts, alertes = juger(nom, publiee, rendu.stdout, rendu.returncode)
    except NonConcluant as erreur:
        print(f"::error title=Outil long non concluant::{erreur}")
        return NON_CONCLUANT
    for alerte in alertes:
        print(f"::warning title=Outil long {nom}::{alerte}")
    for ecart in ecarts:
        print(f"::error title=Outil long {nom}::{ecart}")
    if not ecarts:
        print(f"{nom} : conforme à la valeur publiée" + (" (avec alerte)" if alertes else ""))
    return ECART if ecarts else CONFORME


if __name__ == "__main__":
    sys.exit(main())

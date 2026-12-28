"""Preuve que la séparation « corps / journal des mesures » ne supprime rien (#319, décision M50).

**Contrat** : `docs/specification/CONVENTIONS.md`, § 4.5. La spécification est comparée à sa version d'avant la
séparation, lue par `git show` (`--reference`, défaut `60cd01d`), unité par unité.

**Unité** : la phrase (point final suivi d'une espace ; formule hors texte et points-virgules compris) ou la ligne de
tableau. Un paragraphe, un élément de liste, une légende, un titre, un encadré, une rubrique (`\\variables`, `\\sens`…)
et un argument de `\\tracabilite` bornent la phrase. Un point ne la finit pas après une abréviation (« p. », « éq. »,
« chap. », « u.m. ») ou une initiale, devant « ~ », devant une minuscule, dans une formule ou un `\\code{…}`.

**Perte** : chaque unité de la référence se retrouve, à l'habillage près, dans sa section du corps ou dans la
sous-section du journal qui lui répond (`sec:journal-<section>`), au moins autant de fois. Habillage : `\\item`,
`\\label`, `\\caption`, rubriques, réglages de composition, accolades de groupe, blancs, tête de tableau répétée.
Deux retouches sont admises au journal seulement : une empreinte (`\\nolinkurl` hexadécimal) barrée, un `\\code{…}`
devenu `\\texttt{…}`. Une perte est imprimée avec l'unité ajoutée la plus proche et leur premier écart.

**À relire** (listes, sans effet sur le code de sortie) :
- unité *allégée par suppression seulement* : ses mots sont une sous-suite de ceux de l'unité d'origine, dont la copie
  est au journal ; ponctuation, majuscule initiale et parenthèses libres. Une formule, un nombre avec son signe et un
  passage `\\barre{…}` sont insécables ; une ligne de tableau s'allège cellule par cellule. Une négation ou une
  restriction supprimée est signalée : la phrase peut avoir changé de sens ; dans une ligne de tableau, une valeur
  supprimée sans être barrée l'est aussi : elle était peut-être en vigueur ;
- unité *nouvelle ou réécrite* du corps : à relire par l'expert pilote ;
- entrées du journal : intitulés, unités déplacées (absentes du corps) ou copiées, et lignes ajoutées à « Ce qui
  change », où une ligne neuve est admise.

**Infractions** : unité du corps changée de place ; label disparu, répété, ou du journal en `-conditions` ; équation
ou encadré au journal ; sous-section du journal sans section d'origine, hors de l'ordre du plan ou répétée ; renvoi
au journal hors de sa forme fixe, de sa place, ou répété dans une section ou un tableau ; texte ajouté au journal hors
d'un intitulé (son chapeau excepté) ; intitulé d'une autre section ; tableau du journal sans ses en-têtes ; tableau à
`\\endfirsthead` dont les deux têtes diffèrent (mention « suite » exceptée) ; contenu non composé
(`\\iffalse`, `comment`) ; `\\barre` restant dans une section de `--sans-barre`. Place du renvoi : fin du premier
paragraphe de la section, avant sa dernière phrase si celle-ci finit par « : », ou fin de la légende d'un tableau.

**Non vu** : le script ne juge pas si une unité déplacée était encore en vigueur, ni si l'allégement a gardé la bonne
valeur (« 5 (auparavant 4) » allégé en « 4 » est une suppression) : les listes sont faites pour cette relecture. Le
compte se fait par section : la perte d'un exemplaire au corps est masquée si le journal copie l'autre exemplaire,
identique, de la même section. Un commentaire LaTeX, l'étendue d'une mise en gras et le réglage des colonnes ne sont pas
comparés.

**Usage.**

    uv run python outils/separation_journal.py [fichier.tex] [--reference REV] [--strict]
                                               [--sans-barre sec:menages …] [--resume]

Codes de sortie : 0 ; 1 avec `--strict` sur une perte ou une infraction ; 2 si un texte est illisible.
Bibliothèque standard seulement ; n'importe ni `src/` ni `archive/`.

**Durée de vie** : outil de la branche de #319. Sa référence est fixe : la première republication faite après la
séparation retire du corps une unité que le script chercherait encore. À **retirer** en fin de branche, le dernier lot
commité et relu, après un dernier passage `--strict --sans-barre` sur toutes les sections du corps : ce fichier et
`tests/unitaires/test_separation_journal.py` (l'historique git les garde). **Restent** :
`outils/journal_des_mesures.py`, les outils et tests qui l'emploient, et `tests/unitaires/test_journal_des_mesures.py`.
"""

from __future__ import annotations

import argparse
import bisect
import importlib.util
import re
import subprocess
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SPEC = RACINE / "docs" / "specification" / "nations_et_marches.tex"
REFERENCE = "60cd01d"  # main avant la branche de #319


def _charger(nom: str):
    """Module voisin de ce script, chargé par son chemin (`outils/` n'est pas un paquet)."""
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(nom, Path(__file__).resolve().parent / f"{nom}.py")
        sys.modules[nom] = module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return sys.modules[nom]


jm = _charger("journal_des_mesures")

CHANGEMENTS = "sec:changements-v3x"  # « Ce qui change » : partie du journal, où qu'elle soit écrite
TETE = "(tête du document)"  # résumé et texte avant la première section
CORPS, JOURNAL, PREAMBULE = "corps", "journal", "préambule"
PHRASE, LIGNE, TITRE = "phrase", "ligne", "titre"
TETE_DE_TABLE, TETE_REPETEE, CORPS_DE_TABLE = "tête", "tête répétée", "corps"
RENVOI = "Valeurs remplacées et anciens verdicts : \\S \\ref{{{}}}."

# --- Lecture du LaTeX --------------------------------------------------------------------------

TABLEAUX = ("longtable", "tabular", "array")
ENCADRES = ("lecture", "design", "lit", "joueur", "vic", "proposee", "portee", "tcolorbox")
# Commande → nombre d'arguments. Insécables : le nom et ses arguments forment un seul mot.
INSECABLES = {"\\code": 1, "\\nolinkurl": 1, "\\url": 1, "\\texttt": 1, "\\ref": 1, "\\eqref": 1, "\\autoref": 1,
              "\\barre": 1, "\\textsuperscript": 1}
HABILLAGE = {"\\label": 1, "\\setlength": 2, "\\addcontentsline": 3, "\\vspace": 1, "\\hspace": 1, "\\cmidrule": 1} | {
    m: 0 for m in ("\\noindent \\small \\footnotesize \\scriptsize \\tiny \\normalsize \\centering \\raggedright "
                   "\\smallskip \\medskip \\bigskip \\newpage \\clearpage \\maketitle \\tableofcontents "
                   "\\phantomsection \\appendix \\allowbreak \\toprule \\midrule \\bottomrule \\hline \\endhead "
                   "\\endfirsthead \\endfoot \\endlastfoot").split()}
BORNES = ("\\item", "\\par", "\\variables", "\\sens", "\\hyp", "\\limites")
TITRES = ("\\section", "\\subsection", "\\subsubsection", "\\paragraph")

_JETON = re.compile(r"""
    (?P<verbatim>\\begin\{(?P<v>verbatim\*?|lstlisting)\}.*?\\end\{(?P=v)\}|\\verb\*?(?P<d>[^\sA-Za-z*]).*?(?P=d))
  | (?P<formule>\\begin\{(?P<m>(?:equation|align|gather|multline|flalign|alignat|eqnarray|displaymath|math)\*?)\}
        .*?\\end\{(?P=m)\})
  | (?P<saut>\\\\\*?(?:\[[^\]\n]*\])?)
  | (?P<crochet>\\\[.*?\\\]|\\\(.*?\\\))
  | (?P<commande>\\[A-Za-z@]+)
  | (?P<echappe>\\.)
  | (?P<dollar>\$)
  | (?P<alinea>[ \t]*\n[ \t]*\n\s*)
  | (?P<blanc>\s+)
  | (?P<accolade>[{}])
  | (?P<esperluette>&)
  | (?P<texte>[^\\$\s{}&]+)
""", re.VERBOSE | re.DOTALL)
# Un `%` ouvre un commentaire, sauf échappé ou dans un argument lu tel quel.
_COMMENTAIRE = re.compile(r"\\begin\{(verbatim\*?|lstlisting)\}.*?\\end\{\1\}|\\verb\*?([^\sA-Za-z*]).*?\2"
                          r"|\\(?:nolinkurl|code|url)\{(?:[^{}\\]|\\.|\{[^{}]*\})*\}|\\.|(?P<c>%[^\n]*)", re.DOTALL)
_NON_COMPOSE = re.compile(r"\\iffalse\b|\\if0\b|\\begin\{comment\}")
_LABEL_APRES_TITRE = re.compile(r"(?:\s|\\phantomsection|\\addcontentsline\{[^{}]*\}\{[^{}]*\}\{[^{}]*\})*"
                                r"\\label\{([^}]*)\}")
_ACCOLADES = re.compile(r"\\.|[{}]", re.DOTALL)
_FIN_DE_FORMULE = re.compile(r"\\.|[{}$]", re.DOTALL)


class Illisible(ValueError):
    """Texte que le script ne sait pas découper ; le message donne la ligne."""


@dataclass
class Unite:
    """Une unité, son texte sans habillage (`cle`) et l'endroit où elle est écrite."""

    cle: str
    genre: str
    zone: str
    section: str  # label de la section d'origine (`\\section`), au journal comme au corps
    ligne: int
    alinea: int  # rang du paragraphe
    tableau: int | None  # rang du tableau, légende comprise
    encadre: bool
    legende: bool
    partie: str = ""  # d'une ligne de tableau : tête (avant le premier filet intérieur), tête répétée ou corps


@dataclass
class Document:
    """Un texte découpé : unités dans l'ordre, sections et labels."""

    unites: list[Unite] = field(default_factory=list)
    labels: list[tuple[str, int, str]] = field(default_factory=list)  # (label, ligne, zone)
    sections: list[str] = field(default_factory=list)  # sections du corps, dans l'ordre
    sous_sections: list[tuple[str, int]] = field(default_factory=list)  # titres du journal (label ou "", ligne)
    encadres_au_journal: list[tuple[str, int]] = field(default_factory=list)
    non_compose: list[int] = field(default_factory=list)
    a_deux_tetes: dict[int, int] = field(default_factory=dict)  # tableau → ligne de son \\endfirsthead
    tetes_inegales: list[int] = field(default_factory=list)  # lignes des \\endfirsthead entre deux têtes différentes


def _fermante(texte: str, ouvrante: int, fin: int) -> int:
    """Position de l'accolade qui ferme celle de `ouvrante`."""
    profondeur = 0
    for m in _ACCOLADES.finditer(texte, ouvrante, fin):
        profondeur += {"{": 1, "}": -1}.get(m.group(), 0)
        if not profondeur:
            return m.start()
    raise Illisible(f"accolade non refermée, ligne {texte.count(chr(10), 0, ouvrante) + 1}")


def _argument(texte: str, i: int, fin: int, crochets: bool = False) -> tuple[int, int, int] | None:
    """(début, fin, position suivante) de l'argument, `{…}` ou `[…]`, qui suit la position `i`, blancs compris."""
    while i < fin and texte[i] in " \t\n":
        i += 1
    if i >= fin or texte[i] != ("[" if crochets else "{"):
        return None
    if not crochets:
        j = _fermante(texte, i, fin)
        return i + 1, j, j + 1
    j = i + 1
    while j < fin and texte[j] != "]":  # une accolade du crochet protège le sien : \begin{lecture}[{a [b]}]
        j = _fermante(texte, j, fin) + 1 if texte[j] == "{" else j + (2 if texte[j] == "\\" else 1)
    return i + 1, j, j + 1


def _formule(texte: str, i: int, fin: int) -> int:
    """Position qui suit la formule `$…$` ou `$$…$$` ouverte en `i` ; un `$` entre accolades (celui d'un `\\barre`)
    ne la ferme pas."""
    marque = "$$" if texte.startswith("$$", i) else "$"
    profondeur = 0
    for m in _FIN_DE_FORMULE.finditer(texte, i + len(marque), fin):
        profondeur += {"{": 1, "}": -1}.get(m.group(), 0)
        if not profondeur and texte.startswith(marque, m.start()):
            return m.start() + len(marque)
    raise Illisible(f"formule non refermée, ligne {texte.count(chr(10), 0, i) + 1}")


# Fin de phrase : ponctuation, fermantes, puis un blanc ordinaire (« ~ » n'en est pas un). Un insécable est écrit
# « \ue000 » pendant le découpage : son contenu n'est pas lu.
_FIN_DE_PHRASE = re.compile(r"[.!?…]+(?:[ ~]?»|[)\]”]|\\fg )*(?=[ ]|$)")
_ABREVIATION = re.compile(r"(?:^|[\s~(«\[/'’])(?:p|pp|chap|vol|éqs?|cf|fig|n)$|\.[~ ]?[A-Z]$")
_INTITULE_DU_SEGMENT = re.compile(r"\s*\\textbf .+\(\\S +\ue000\)\.")
_NON_BLANC = re.compile(r"\S")
_UNITE_ABREGEE = re.compile(r"(?:^|[\s~(«\[/,])(?:u\.m|u\.v|rel|al|vs)$")  # finit une phrase devant une majuscule


def _phrases(segment: str, au_journal: bool = False) -> Iterator[tuple[int, int]]:
    """Bornes des phrases d'un segment sans alinéa. Au journal, un intitulé est une phrase, même devant une minuscule
    (copie d'un élément de liste sur la même ligne)."""
    debut = 0
    for m in _FIN_DE_PHRASE.finditer(segment):
        avant = segment[max(0, m.start() - 12):m.start()]
        suite = suivant[0] if (suivant := _NON_BLANC.search(segment, m.end())) else ""
        intitule = au_journal and debut == 0 and _INTITULE_DU_SEGMENT.fullmatch(segment, 0, m.end())
        if not intitule and suite.islower() or m.group()[0] == "." and (
                _ABREVIATION.search(avant) or _UNITE_ABREGEE.search(avant) and suite and not suite.isupper()):
            continue
        yield debut, m.end()
        debut = m.end()
    yield debut, len(segment)


def _nettoyer(texte: str) -> str:
    return re.sub(r"\s+", " ", texte.replace("~", " ")).strip()


class _Decoupeur:
    """Lecture d'un texte en un parcours ; un argument composé (légende, titre) est lu par un appel imbriqué."""

    def __init__(self, texte: str):
        self.doc = Document()
        self.texte = _COMMENTAIRE.sub(lambda m: " " * len(m[0]) if m["c"] else m[0], texte)
        self.sauts = [m.start() for m in re.finditer("\n", texte)]
        self.zone, self.section = CORPS, TETE
        self.alinea = self.nb_tableaux = self.encadres = 0
        self.legende = self.titre = False
        self.tableaux: list[list] = []  # pile [rang, partie]
        self.morceaux: list[tuple[str, int, bool]] = []  # (texte, position, insécable)
        debut = re.search(r"\\begin\{document\}", self.texte)
        fin = self.texte.find("\\end{document}")
        ouverture = debut.end() if debut else 0
        for m in re.finditer(r"[^\n]*\S[^\n]*", self.texte[:debut.start() if debut else 0]):
            self._ajouter(_nettoyer(m.group()), m.start(), PHRASE, PREAMBULE)
        self._lire(ouverture, len(self.texte) if fin < 0 else fin)
        self._vider()
        self.doc.non_compose = [self._no(m.start()) for m in _NON_COMPOSE.finditer(self.texte)]

    def _no(self, position: int) -> int:
        return bisect.bisect_left(self.sauts, position) + 1

    def _ajouter(self, cle: str, position: int, genre: str, zone: str | None = None) -> None:
        tableau = self.tableaux[-1] if self.tableaux else None
        self.doc.unites.append(Unite(cle, genre, zone or self.zone, self.section, self._no(position), self.alinea,
                                     tableau and tableau[0], self.encadres > 0, self.legende,
                                     tableau[1] if genre == LIGNE else ""))

    def _vider(self) -> None:
        """Finit le segment en cours : une ligne de tableau, ou des phrases."""
        morceaux, self.morceaux = self.morceaux, []
        if not morceaux:
            return
        # Texte où chaque insécable tient en un caractère, et position dans la source de chacun de ses caractères.
        parties, longueur, insecables, origines = [], 0, [], []
        for texte, position, insecable in morceaux:
            origines.append((longueur, position))
            if insecable:
                insecables.append(texte)
            parties.append("\ue000" if insecable else texte)
            longueur += len(parties[-1])
        segment = "".join(parties)
        suite = iter(insecables)

        def rendre(a: int, b: int) -> tuple[str, int]:
            cle = _nettoyer(re.sub("\ue000", lambda _: next(suite), segment[a:b]))
            a += len(segment[a:b]) - len(segment[a:b].lstrip())
            rang = bisect.bisect_right(origines, (a, sys.maxsize)) - 1
            return cle, origines[rang][1]

        if self.tableaux and not self.legende:
            cle, position = rendre(0, len(segment))
            if cle.replace("&", "").strip():
                self._ajouter(" & ".join(c.strip() for c in cellules(cle)), position, LIGNE)
            return
        for a, b in _phrases(segment, self.zone == JOURNAL and self.section != CHANGEMENTS):
            cle, position = rendre(a, b)
            if cle:
                self._ajouter(cle, position, TITRE if self.titre else PHRASE)

    def _imbriquer(self, a: int, b: int, legende: bool = False, titre: bool = False) -> None:
        self._vider()
        avant, self.legende, self.titre = (self.legende, self.titre), legende or self.legende, titre
        self._lire(a, b)
        self._vider()
        self.legende, self.titre = avant

    def _lire(self, i: int, fin: int) -> None:
        texte = self.texte
        while i < fin:
            m = _JETON.match(texte, i, fin)
            genre, brut, j = m.lastgroup, m.group(), m.end()
            if m["formule"] or m["verbatim"]:
                for lab in re.finditer(r"\\label\{([^}]*)\}", brut if m["formule"] else ""):
                    self.doc.labels.append((lab[1], self._no(i + lab.start()), self.zone))
                self.morceaux.append((_nettoyer(re.sub(r"\\label\{[^}]*\}", "", brut)), i, True))
            elif genre == "dollar":
                j = _formule(texte, i, fin)
                self.morceaux.append((_nettoyer(texte[i:j]), i, True))
            elif genre == "crochet":
                self.morceaux.append((_nettoyer(brut), i, True))
            elif genre == "alinea":
                self._borne() if not self.tableaux else self.morceaux.append((" ", i, False))
            elif genre == "saut":
                self._vider() if self.tableaux else self.morceaux.append((" ", i, False))
            elif genre == "commande":
                j = self._commande(brut, i, j, fin)
            elif genre != "accolade":  # accolade de groupe : habillage
                self.morceaux.append((" " if genre == "blanc" else brut, i, genre == "echappe" and brut != "\\ "))
            i = j

    def _borne(self) -> None:
        self._vider()
        self.alinea += 1

    def _arguments(self, i: int, nombre: int, fin: int) -> tuple[list[tuple[int, int]], int]:
        lus = []
        for _ in range(nombre):
            if (a := _argument(self.texte, i, fin)) is None:
                break
            lus.append(a[:2])
            i = a[2]
        return lus, i

    def _commande(self, nom: str, i: int, j: int, fin: int) -> int:
        """Traite la commande lue en `i` ; rend la position qui la suit, arguments compris."""
        texte = self.texte
        if nom in INSECABLES:
            _, k = self._arguments(j, INSECABLES[nom], fin)
            self.morceaux.append((nom + _nettoyer(texte[j:k].replace("\\allowbreak", "")), i, True))
            return k
        if nom in HABILLAGE:
            if self.tableaux and nom in ("\\midrule", "\\endfirsthead", "\\endhead"):
                self._vider()
                self.tableaux[-1][1] = TETE_REPETEE if nom == "\\endfirsthead" else CORPS_DE_TABLE
                if nom == "\\endfirsthead":
                    self.doc.a_deux_tetes[self.tableaux[-1][0]] = self._no(i)
            arguments, k = self._arguments(j, HABILLAGE[nom], fin)
            if nom == "\\label" and arguments:
                self.doc.labels.append((texte[slice(*arguments[0])], self._no(i), self.zone))
            return k
        if nom in BORNES:
            if self.tableaux and nom != "\\item":
                self.morceaux.append((" ", i, False))
            else:
                self._borne()
            return j
        if nom in TITRES:
            return self._titre(nom, i, j, fin)
        if nom in ("\\begin", "\\end"):
            return self._environnement(nom, i, j, fin)
        if nom == "\\caption" or nom == "\\tracabilite":
            if court := _argument(texte, j, fin, crochets=True):
                j = court[2]
            arguments, k = self._arguments(j, 1 if nom == "\\caption" else 3, fin)
            for a, b in arguments:
                self._imbriquer(a, b, legende=nom == "\\caption")
            self._borne() if not self.tableaux else None
            return k
        if nom == "\\multicolumn":
            arguments, k = self._arguments(j, 2, fin)  # nombre et réglage ; le texte est lu à la suite
            return k
        self.morceaux.append((nom + " ", i, False))
        return j

    def _titre(self, nom: str, i: int, j: int, fin: int) -> int:
        texte = self.texte
        self._borne()
        j += texte.startswith("*", j)
        if court := _argument(texte, j, fin, crochets=True):
            j = court[2]
        arguments, k = self._arguments(j, 1, fin)
        if not arguments:
            raise Illisible(f"titre sans argument, ligne {self._no(i)}")
        suivant = _LABEL_APRES_TITRE.match(texte, k, fin)
        label = suivant[1] if suivant else ""
        if nom == "\\section":
            self.section = label or _nettoyer(texte[slice(*arguments[0])])
            self.zone = JOURNAL if self.section in (CHANGEMENTS, jm.JOURNAL) else CORPS
            if self.zone == CORPS:
                self.doc.sections.append(self.section)
        elif self.zone == JOURNAL and nom == "\\subsection" and (label or self.section != CHANGEMENTS):
            self.doc.sous_sections.append((label, self._no(i)))
            self.section = "sec:" + label.removeprefix(jm.PREFIXE) if label.startswith(jm.PREFIXE) else (
                label or self.section)
        # Le titre d'une sous-section du journal est neuf : il ne remplace pas celui du corps.
        if not (self.section == jm.JOURNAL or label.startswith(jm.PREFIXE)):
            self._imbriquer(*arguments[0], titre=True)
        self._borne()
        return k

    def _environnement(self, nom: str, i: int, j: int, fin: int) -> int:
        texte = self.texte
        arguments, k = self._arguments(j, 1, fin)
        env = texte[slice(*arguments[0])]
        if env in TABLEAUX:
            self._vider()
            if nom == "\\end":
                if not self.tableaux:
                    raise Illisible(f"\\end{{{env}}} sans \\begin, ligne {self._no(i)}")
                self.tableaux.pop()
                self.alinea += 1
                return k
            self.alinea += 1
            self.nb_tableaux += 1
            self.tableaux.append([self.nb_tableaux, TETE_DE_TABLE])
            if place := _argument(texte, k, fin, crochets=True):
                k = place[2]
            return self._arguments(k, 1, fin)[1]
        if self.tableaux:  # liste ou centrage dans une cellule : la ligne reste une unité
            return k
        self._borne()
        if env in ENCADRES:
            self.encadres += 1 if nom == "\\begin" else -1
            if nom == "\\begin" and self.zone == JOURNAL and self.section != CHANGEMENTS:
                self.doc.encadres_au_journal.append((env, self._no(i)))
        if nom == "\\begin" and (option := _argument(texte, k, fin, crochets=True)):
            if env in ENCADRES:
                self._imbriquer(*option[:2], titre=True)
            k = option[2]
        return k


_SUITE = re.compile(r"\bsuite\b", re.IGNORECASE)


def decouper(texte: str) -> Document:
    """Unités du texte, tête de tableau répétée (`\\endfirsthead … \\endhead`) comptée une fois. Les deux
    têtes doivent être les mêmes, une mention « suite » de la seconde mise à part (`tetes_inegales`)."""
    jm.debut_du_journal(texte)  # refuse un journal ambigu
    doc = _Decoupeur(texte).doc
    vues, gardees, tetes = set(), [], defaultdict(list)
    for u in doc.unites:
        if u.partie == TETE_DE_TABLE or u.partie == TETE_REPETEE and not _SUITE.search(u.cle):
            tetes[u.tableau, u.partie].append(u.cle)
        if u.partie == TETE_DE_TABLE:
            vues.add((u.tableau, u.cle))
        elif u.partie == TETE_REPETEE and (u.tableau, u.cle) in vues:
            continue
        gardees.append(u)
    doc.unites = gardees
    doc.tetes_inegales = [ligne for t, ligne in doc.a_deux_tetes.items()
                          if tetes[t, TETE_DE_TABLE] != tetes[t, TETE_REPETEE]]
    return doc


# --- Mots d'une unité ---------------------------------------------------------------------------

_MOT = re.compile(r"""
    (?P<insecable>\\(?:code|nolinkurl|url|texttt|ref|eqref|autoref|barre|textsuperscript)(?=\s?\{))
  | (?P<formule>\\begin\{(?P<m>[a-z]+\*?)\}.*?\\end\{(?P=m)\}|\\\[.*?\\\]|\\\(.*?\\\))
  | (?P<dollar>\$)
  | (?P<nombre>(?:(?<![\w-])[-−+±])?\d+(?:(?:\{,\}|[.,]|\\,)?\d+)*)
  | (?P<mot>[^\W\d_]\w*(?:-\w+)*['’]?)
  | (?P<libre>[\s.,;:!?…()\[\]«»“”–—]+|--+|\\[,;:! ]|\\(?:og|fg|quad|qquad|dots|ldots)\b)
  | (?P<autre>\\[A-Za-z]+|\\.|.)
""", re.VERBOSE | re.DOTALL)
# Mots dont la suppression peut inverser ou élargir la phrase : signalés, sans effet sur le classement.
NEGATIONS = {"ne", "n'", "n’", "ni", "non", "pas", "sans", "sauf", "hors", "aucun", "aucune", "jamais", "seul", "seule",
             "seulement", "moins", "plus", "excepté"}


@lru_cache(maxsize=None)
def mots(cle: str) -> tuple[str, ...]:
    """Mots de l'unité, ponctuation retirée, première lettre en minuscule ; formule, nombre et `\\barre` insécables."""
    sortie, i = [], 0
    while i < len(cle):
        m = _MOT.match(cle, i)
        brut, i = m.group(), m.end()
        if m["insecable"]:
            fin = _fermante(cle, cle.index("{", i), len(cle)) + 1
            brut, i = brut + cle[i:fin].strip(), fin
        elif m["dollar"]:
            i = _formule(cle, m.start(), len(cle))
            brut = cle[m.start():i]
        elif m["libre"]:
            continue
        elif m["mot"] and (len(brut) > 1 and not brut.isupper() or brut in "ÀÔ" or brut[-1] in "'’"):
            brut = brut[0].lower() + brut[1:]
        sortie.append(brut)
    return tuple(sortie)


def cellules(cle: str) -> list[str]:
    """Cellules d'une ligne de tableau : coupe aux `&` hors formule et hors insécable."""
    sortie, debut, i = [], 0, 0
    while i < len(cle):
        if cle[i] == "\\":
            m = _MOT.match(cle, i)
            i = _fermante(cle, cle.index("{", i), len(cle)) + 1 if m["insecable"] else max(m.end(), i + 2)
        elif cle[i] == "$":
            i = _formule(cle, i, len(cle))
        elif cle[i] == "&":
            sortie.append(cle[debut:i])
            debut = i = i + 1
        else:
            i += 1
    return [*sortie, cle[debut:]]


@lru_cache(maxsize=None)
def _sans_barre(mot: str) -> str:
    """Formule sans ses passages barrés ni ses blancs ; vide si elle n'en a pas."""
    if "\\barre" not in mot or mot.startswith("\\barre"):
        return ""
    while (i := mot.find("\\barre")) >= 0:
        mot = mot[:i] + mot[_fermante(mot, mot.index("{", i), len(mot)) + 1:]
    return re.sub(r"\s|\\[,;:!]", "", mot)


def _est_sous_suite(neuf: tuple[str, ...], ancien: tuple[str, ...], debut: int = 0) -> int | None:
    """Position qui suit la sous-suite `neuf` dans `ancien`, lue depuis `debut` ; None si elle n'en est pas une."""
    j = debut
    for mot in neuf:
        while j < len(ancien) and ancien[j] != mot and (
                not (allegee := _sans_barre(ancien[j])) or allegee != re.sub(r"\s|\\[,;:!]", "", mot)):
            j += 1
        if j == len(ancien):
            return None
        j += 1
    return j


# --- Comparaison ----------------------------------------------------------------------------------

_HEXA = r"\\nolinkurl\{[0-9a-f]{8,64}\}"
_EMPREINTE_BARREE = re.compile(r"\\barre\{((?:" + _HEXA + r"\s?)+)\}")
_CODE, _TEXTTT = re.compile(r"\\code\{([^{}]*)\}"), re.compile(r"\\texttt\{([^{}]*)\}")
_INTITULE = re.compile(r"\\textbf .+\(\\S ?\\ref\{([^}]*)\}\)\.")
_RENVOI = re.compile(r"\\ref\{(" + jm.PREFIXE + r"[^}]*)\}")


@dataclass
class Allegement:
    neuf: Unite
    origine: list[Unite]
    ecartes: list[list[str]]  # suites de mots supprimés

    @property
    def supprimes(self) -> list[str]:
        return [" ".join(suite) for suite in self.ecartes]

    @property
    def valeurs_en_clair(self) -> list[str]:
        """Nombres, ou formules qui en portent, supprimés d'une ligne de tableau sans y être barrés ; un numéro
        d'issue (« \\# 12 ») n'en est pas un."""
        if self.neuf.genre != LIGNE:
            return []
        return [mot for suite in self.ecartes for avant, mot in zip(["", *suite], suite, strict=False)
                if avant != "\\#" and re.match(r"[-−+±]?\d|\$.*\d", mot, re.DOTALL)]


@dataclass
class Rapport:
    """Résultat de la comparaison ; `pertes` et `infractions` donnent le code 1 sous `--strict`."""

    nb_reference: int = 0
    nb_nouveau: int = 0
    pertes: list[str] = field(default_factory=list)
    infractions: list[str] = field(default_factory=list)
    allegees: list[Allegement] = field(default_factory=list)
    nouvelles: list[Unite] = field(default_factory=list)
    intitules: list[Unite] = field(default_factory=list)
    changements: list[Unite] = field(default_factory=list)
    deplacees: list[Unite] = field(default_factory=list)
    copiees: list[Unite] = field(default_factory=list)
    retouches: list[tuple[Unite, Unite]] = field(default_factory=list)
    barres: dict[str, int] = field(default_factory=dict)

    @property
    def defauts(self) -> int:
        return len(self.pertes) + len(self.infractions)


def _forme_retouchee(cle: str) -> str:
    """Forme commune des deux retouches admises au journal : empreinte sans barre, `\\code` écrit `\\texttt`."""
    sans = _EMPREINTE_BARREE.sub(lambda m: m[1], cle)
    return re.sub(r"\s+", " ", _TEXTTT.sub(lambda m: "\\texttt{" + m[1].replace("\\_", "_") + "}",
                                           _CODE.sub(lambda m: "\\texttt{" + m[1] + "}", sans)))


def _retouche_admise(ancien: str, journal: str) -> bool:
    """Le texte du journal est l'ancien, à une empreinte barrée ou un `\\code` devenu `\\texttt` près, jamais
    l'inverse. Suppose la même `_forme_retouchee`."""
    def barrees(cle):
        return Counter(re.sub(r"\s", "", m[1]) for m in _EMPREINTE_BARREE.finditer(cle))
    return not Counter(_CODE.findall(journal)) - Counter(_CODE.findall(ancien)) and not (
        barrees(ancien) - barrees(journal))


def _premier_ecart(ancien: str, neuf: str) -> str:
    k = next((k for k, (a, b) in enumerate(zip(ancien, neuf, strict=False)) if a != b), min(len(ancien), len(neuf)))
    debut = max(0, k - 25)
    return f"« …{ancien[debut:k + 45]} » attendu, « …{neuf[debut:k + 45]} » lu"


def _court(cle: str, longueur: int = 220) -> str:
    return cle if len(cle) <= longueur else f"{cle[:longueur]}… [{len(cle)} caractères]"


def _compter(unites) -> dict[str, Counter]:
    comptes: dict[str, Counter] = defaultdict(Counter)
    for u in unites:
        comptes[u.section][u.cle] += 1
    return comptes


_INTERTITRE = re.compile(r"\\textbf [^.]*? : ")


def _detacher_intertitres(ref: Document, neuf: Document) -> None:
    """Un intertitre suivi de « : » dont la première phrase est ôtée se colle à une phrase gardée (« Titre : ancien.
    Reste. » devenu « Titre : Reste. ») : l'unité est rendue à ses deux parties, l'intertitre, allégement d'une
    phrase de tête, et la phrase gardée, à la majuscule initiale près. Il faut que la référence écrive les deux, dans
    cet ordre et dans le même paragraphe."""
    apres = defaultdict(set)  # (section, phrase) → intertitres écrits avant elle dans son paragraphe
    connues, titres, alinea = set(), set(), None
    for u in ref.unites:
        if u.zone != CORPS or u.genre != PHRASE:
            continue
        if u.alinea != alinea:
            alinea, titres = u.alinea, set()
        connues.add((u.section, u.cle))
        apres[u.section, u.cle] |= titres
        titres = titres | {m.group() for m in _INTERTITRE.finditer(u.cle)}
    unites = []
    for u in neuf.unites:
        m = _INTERTITRE.match(u.cle) if u.zone == CORPS and u.genre == PHRASE else None
        if m and (u.section, u.cle) not in connues:
            reste = u.cle[m.end():]
            formes = [reste, *([reste[0].swapcase() + reste[1:]] if reste[1:2].islower() or reste[1:2] in ("'", "’")
                               else [])]
            if gardee := next((f for f in formes if m.group() in apres.get((u.section, f), ())), None):
                unites += [replace(u, cle=m.group().strip()), replace(u, cle=gardee)]
                continue
        unites.append(u)
    neuf.unites = unites


def comparer(reference: str, texte: str, sans_barre: tuple[str, ...] = ()) -> Rapport:
    """Compare les deux textes ; `sans_barre` : sections dont le corps ne doit plus porter de `\\barre`."""
    ref, neuf = decouper(reference), decouper(texte)
    _detacher_intertitres(ref, neuf)
    r = Rapport(len(ref.unites), len(neuf.unites))
    anciens, presents = _compter(ref.unites), _compter(neuf.unites)
    au_corps = _compter(u for u in neuf.unites if u.zone != JOURNAL)
    corps_ref = _compter(u for u in ref.unites if u.zone != JOURNAL)

    # Unités du journal absentes de leur section d'origine : intitulés, copies retouchées, ou texte ajouté.
    ajouts: dict[str, list[Unite]] = defaultdict(list)
    vus: dict[str, Counter] = defaultdict(Counter)
    for u in neuf.unites:
        if u.zone == JOURNAL:
            vus[u.section][u.cle] += 1
            if u.section != jm.JOURNAL and u.cle not in anciens[u.section]:
                ajouts[u.section].append(u)
    libres: dict[tuple[str, str], list[Unite]] = defaultdict(list)
    for section, liste in ajouts.items():
        for u in liste:
            libres[section, _forme_retouchee(u.cle)].append(u)

    _pertes(r, ref, neuf, anciens, presents, ajouts, libres)
    retouchees = {id(j) for _, j in r.retouches}
    _journal(r, ref, neuf, anciens, ajouts, retouchees)
    # Unités de la référence passées au journal.
    copies: Counter = Counter()
    for u in ref.unites:
        if u.zone == CORPS and vus[u.section][u.cle] > copies[u.section, u.cle]:
            copies[u.section, u.cle] += 1
            (r.deplacees if au_corps[u.section][u.cle] < corps_ref[u.section][u.cle] else r.copiees).append(u)
    _corps(r, ref, neuf, au_corps)
    allegees = {id(o) for a in r.allegees for o in a.origine}
    r.copiees += [u for u in r.deplacees if id(u) in allegees]
    r.deplacees = [u for u in r.deplacees if id(u) not in allegees]
    _structure(r, ref, neuf)
    r.barres = {s: 0 for s in (TETE, *neuf.sections)}
    for u in neuf.unites:
        if u.zone == CORPS:
            r.barres[u.section] += u.cle.count("\\barre{")
    r.infractions += [f"{s} : {r.barres[s]} \\barre restants dans le corps, aucun attendu"
                      for s in sans_barre if r.barres[s]]
    return r


def _pertes(r, ref, neuf, anciens, presents, ajouts, libres) -> None:
    ailleurs = defaultdict(set)
    for u in neuf.unites:
        ailleurs[u.cle].add(u.section)
    neuves = defaultdict(list)  # unités absentes de la référence, comparées à une unité perdue
    for u in neuf.unites:
        if u.cle not in anciens[u.section]:
            neuves[u.section].append((set(mots(u.cle)), u))
    restant = {s: Counter(c) for s, c in presents.items()}
    for u in ref.unites:
        reste = restant.get(u.section, Counter())
        if reste[u.cle] > 0:
            reste[u.cle] -= 1
            continue
        candidats = libres.get((u.section, _forme_retouchee(u.cle)), [])
        if (j := next((j for j in candidats if _retouche_admise(u.cle, j.cle)), None)) is not None:
            candidats.remove(j)
            r.retouches.append((u, j))
            continue
        message = f"l. {u.ligne} ({u.section}, {u.genre}) : {_court(u.cle)}"
        if (n := anciens[u.section][u.cle]) > 1:
            message += f"\n      {presents[u.section][u.cle]} exemplaires lus dans la section, {n} attendus"
        if autres := ailleurs[u.cle] - {u.section}:
            message += f"\n      écrite dans une autre section : {', '.join(sorted(autres))}"
        elif len(r.pertes) < 200:  # rapprochement : aide à la lecture, borné pour un texte tout différent
            siens = set(mots(u.cle))
            proche = max(neuves[u.section], default=None,
                         key=lambda x: len(siens & x[0]) / (len(siens | x[0]) or 1))
            if proche and len(siens & proche[0]) * 2 > len(siens):
                message += f"\n      proche de l. {proche[1].ligne} : {_premier_ecart(u.cle, proche[1].cle)}"
        r.pertes.append(message)


def _journal(r, ref, neuf, anciens, ajouts, retouchees) -> None:
    """Texte ajouté au journal et en-têtes de ses tableaux."""
    section_des_labels = {}
    texte_des_labels = sorted((ligne, label) for label, ligne, _ in neuf.labels)
    titres = sorted((ligne, label) for ligne, label in texte_des_labels
                    if label in neuf.sections or label in (CHANGEMENTS, jm.JOURNAL) or label.startswith(jm.PREFIXE))
    for ligne, label in texte_des_labels:
        if k := bisect.bisect_right(titres, (ligne, "\uffff")):
            section_des_labels[label] = titres[k - 1][1].replace(jm.PREFIXE, "sec:")
    for section, liste in ajouts.items():
        for u in liste:
            if id(u) in retouchees:
                continue
            if section == CHANGEMENTS:
                r.changements.append(u)
            elif u.genre == PHRASE and (m := _INTITULE.fullmatch(u.cle)):
                r.intitules.append(u)
                if section_des_labels.get(m[1]) != section:
                    r.infractions.append(f"l. {u.ligne} : intitulé qui renvoie à {m[1]}, hors de {section}")
            else:
                r.infractions.append(f"l. {u.ligne} (journal, {section}) : texte ajouté hors d'un intitulé, ou unité "
                                     f"modifiée : {_court(u.cle)}")
    # Un tableau du journal porte les en-têtes du tableau d'où viennent ses lignes.
    entetes, venues = defaultdict(set), defaultdict(set)
    for u in ref.unites:
        if u.genre == LIGNE:
            (entetes[u.tableau].add(u.cle) if u.partie == TETE_DE_TABLE else venues[u.section, u.cle].add(u.tableau))
    lignes = defaultdict(list)
    for u in neuf.unites:
        if u.genre == LIGNE and u.zone == JOURNAL and u.section != CHANGEMENTS:
            lignes[u.tableau].append(u)
    for siennes in lignes.values():
        origines = Counter(t for u in siennes for t in venues[u.section, u.cle])
        if origines:
            origine = min(origines, key=lambda t: (-origines[t], t))
            manque = entetes[origine] - {u.cle for u in siennes}
            r.infractions += [f"l. {siennes[0].ligne} : tableau du journal sans l'en-tête d'origine : {_court(e)}"
                              for e in sorted(manque)]


def _corps(r, ref, neuf, au_corps) -> None:
    """Unités du corps : ordre gardé, puis origine de chaque unité neuve."""
    anciennes = defaultdict(list)
    for u in ref.unites:
        if u.zone != JOURNAL:
            anciennes[u.section].append(u)
    actuelles = defaultdict(list)
    for u in neuf.unites:
        if u.zone != JOURNAL and not _RENVOI.search(u.cle):
            actuelles[u.section].append(u)
    for section, liste in actuelles.items():
        source = anciennes[section]
        rangs = defaultdict(list)
        for k, u in enumerate(source):
            rangs[u.cle].append(k)
        occurrences = Counter(u.cle for u in liste)
        # Ordre : les unités gardées forment une sous-suite de la référence.
        rang = -1
        for u in liste:
            if ks := rangs.get(u.cle):
                k = bisect.bisect_right(ks, rang)
                if k < len(ks):
                    rang = ks[k]
                else:
                    r.infractions.append(f"l. {u.ligne} ({section}) : unité du corps changée de place, ou répétée : "
                                         f"{_court(u.cle)}")
        # Une unité neuve vient des unités absentes du corps, entre les deux unités gardées les plus proches qui
        # n'ont qu'un exemplaire de chaque côté.
        repere = [rangs[u.cle][0] if occurrences[u.cle] == 1 and len(rangs.get(u.cle, ())) == 1 else None
                  for u in liste]
        apres, suivant = [0] * len(liste), len(source)
        for k in range(len(liste) - 1, -1, -1):
            apres[k] = suivant
            suivant = suivant if repere[k] is None else repere[k]
        absentes = {k for k, u in enumerate(source) if au_corps[section][u.cle] < len(rangs[u.cle])}
        index = defaultdict(list)  # mot → rangs des unités absentes qui l'ont
        for k in sorted(absentes):
            for mot in set(mots(source[k].cle)):
                index[mot].append(k)
                if allegee := _sans_barre(mot):
                    index[allegee].append(k)
        avant, lus = -1, {}
        for k, u in enumerate(liste):
            if u.cle not in rangs:
                trouve = _origine(u, source, absentes, index, avant, apres[k], lus)
                if trouve:
                    r.allegees.append(trouve)
                else:
                    r.nouvelles.append(u)
            elif repere[k] is not None:
                avant = repere[k]


def _origine(u: Unite, source: list[Unite], absentes: set[int], index: dict[str, list[int]], avant: int, apres: int,
             lus: dict[int, int]) -> Allegement | None:
    """Unité d'origine de `u` si elle n'en est qu'un allégement : une unité absente du corps, ou deux ou trois phrases
    absentes qui se suivent. `lus` : partie déjà employée de chaque origine (une phrase allégée peut en faire deux)."""
    siens = mots(u.cle)
    if not siens:
        return None
    def rangs_du_mot(mot):
        liste = index.get(mot) or index.get(re.sub(r"\s|\\[,;:!]", "", mot), [])
        return liste[bisect.bisect_right(liste, avant):bisect.bisect_left(liste, apres)]
    portes = min((rangs_du_mot(mot) for mot in set(siens)), key=len)
    if u.genre == LIGNE:
        parties = [mots(c) for c in cellules(u.cle)]
        for k in portes:
            anciennes = [mots(c) for c in cellules(source[k].cle)]
            if source[k].genre == LIGNE and k not in lus and len(anciennes) == len(parties) and all(
                    _est_sous_suite(n, a) is not None for n, a in zip(parties, anciennes, strict=True)):
                lus[k] = len(mots(source[k].cle))
                return Allegement(u, [source[k]], _supprimes(siens, mots(source[k].cle)))
        return None
    for k in portes:
        if source[k].genre == u.genre and (fin := _est_sous_suite(siens, mots(source[k].cle), lus.get(k, 0))):
            debut, lus[k] = lus.get(k, 0), fin
            return Allegement(u, [source[k]], _supprimes(siens, mots(source[k].cle)[debut:]))
    for k in portes:
        for nombre in (2, 3):
            for a in range(k - nombre + 1, k + 1):
                suite = range(a, a + nombre)
                if a < 0 or not all(i in absentes and i not in lus and source[i].genre == PHRASE
                                    and source[i].alinea == source[k].alinea for i in suite):
                    continue
                ancien = tuple(mot for i in suite for mot in mots(source[i].cle))
                if (fin := _est_sous_suite(siens, ancien)) is not None:
                    lus.update((i, len(mots(source[i].cle))) for i in suite)
                    return Allegement(u, [source[i] for i in suite], _supprimes(siens, ancien))
    return None


def _supprimes(neuf: tuple[str, ...], ancien: tuple[str, ...]) -> list[list[str]]:
    """Suites de mots de `ancien` que `neuf` ne garde pas."""
    suites, j = [[]], 0
    for mot in ancien:
        if j < len(neuf) and _est_sous_suite((neuf[j],), (mot,)):
            j += 1
            suites.append([])
        else:
            suites[-1].append(mot)
    return [s for s in suites if s]


def _structure(r, ref, neuf) -> None:
    """Labels, encadrés, sous-sections du journal et renvois du corps."""
    compte = Counter(label for label, _, _ in neuf.labels)
    r.infractions += [f"{label} : label écrit {n} fois" for label, n in sorted(compte.items()) if n > 1]
    r.infractions += [f"{label} : label disparu (l. {ligne} de la référence)" for label, ligne, _ in ref.labels
                      if label not in compte]
    for label, ligne, zone in neuf.labels:
        if zone == JOURNAL and label.endswith("-conditions"):
            r.infractions.append(f"l. {ligne} : label du journal en « -conditions » : {label}")
        if zone == JOURNAL and label.startswith("eq:"):
            r.infractions.append(f"l. {ligne} : équation au journal : {label}")
    r.infractions += [f"l. {ligne} : encadré « {env} » au journal" for env, ligne in neuf.encadres_au_journal]
    r.infractions += [f"l. {ligne} : tableau dont la tête de première page et la tête répétée diffèrent"
                      for ligne in neuf.tetes_inegales]
    r.infractions += [f"l. {ligne} : contenu non composé" for ligne in neuf.non_compose[len(ref.non_compose):]]
    ordre, rang = [CHANGEMENTS, *neuf.sections], -1
    for label, ligne in neuf.sous_sections:
        section = "sec:" + label.removeprefix(jm.PREFIXE) if label.startswith(jm.PREFIXE) else label
        if section not in ordre or section != CHANGEMENTS and not label.startswith(jm.PREFIXE):
            r.infractions.append(f"l. {ligne} : sous-section du journal sans section d'origine : "
                                 f"{label or 'sans label'}")
        elif ordre.index(section) <= rang:
            r.infractions.append(f"l. {ligne} : sous-section du journal répétée ou hors de l'ordre du plan : {label}")
        else:
            rang = ordre.index(section)

    # Renvois : une phrase fixe, dernière du premier paragraphe de la section ou de la légende du tableau.
    corps = [u for u in neuf.unites if u.zone == CORPS]
    premiers, lieux = {}, Counter()
    for u in corps:
        if u.genre == PHRASE and not u.legende and u.section not in premiers:
            premiers[u.section] = u.alinea
    for k, u in enumerate(corps):
        for label in _RENVOI.findall(u.cle):
            if u.cle != RENVOI.format(label) or u.encadre:
                r.infractions.append(f"l. {u.ligne} : renvoi au journal dans une phrase, une cellule ou un encadré : "
                                     f"{_court(u.cle)}")
                continue
            if label != jm.PREFIXE + u.section.removeprefix("sec:"):
                r.infractions.append(f"l. {u.ligne} : renvoi à {label} depuis {u.section}")
            lieu = ("tableau", u.tableau) if u.legende else ("section", u.section)
            lieux[lieu] += 1
            if lieux[lieu] > 1:
                r.infractions.append(f"l. {u.ligne} : plus d'un renvoi au journal dans {lieu[0]} ({u.section})")
            suite = corps[k + 1] if k + 1 < len(corps) else None
            derniere = suite is None or suite.alinea != u.alinea or suite.legende != u.legende
            # Un paragraphe qui finit par « : » annonce la suite : le renvoi précède alors sa dernière phrase.
            if not derniere and not u.legende and suite.cle.endswith(":"):
                derniere = k + 2 == len(corps) or corps[k + 2].alinea != u.alinea
            if not derniere or not u.legende and u.alinea != premiers[u.section]:
                r.infractions.append(f"l. {u.ligne} : renvoi au journal ailleurs qu'à la fin du premier paragraphe de "
                                     f"{u.section} ou d'une légende")
    connus = set(compte)
    r.infractions += [f"l. {u.ligne} : renvoi à un label absent : {label}" for u in corps
                      for label in _RENVOI.findall(u.cle) if label not in connus]


# --- Affichage -------------------------------------------------------------------------------------


def afficher(r: Rapport, sortie, resume: bool = False) -> None:
    def ecrire(titre: str, lignes: list[str], court: bool = False) -> None:
        print(f"\n{titre} : {len(lignes)}", file=sortie)
        for ligne in [] if court else lignes:
            print(f"  - {ligne}", file=sortie)

    print(f"Unités : {r.nb_reference} dans la référence, {r.nb_nouveau} dans le texte", file=sortie)
    ecrire("Pertes", r.pertes)
    ecrire("Infractions", r.infractions)
    allegees = []
    for a in r.allegees:
        nies = sorted({m for s in a.supprimes for m in s.split() if m in NEGATIONS})
        allegees.append(
            f"l. {a.neuf.ligne} ({a.neuf.section}) : {_court(a.neuf.cle, 600)}"
            f"\n      origine l. {', '.join(str(o.ligne) for o in a.origine)} ; supprimé : "
            + " | ".join(_court(s) for s in a.supprimes)
            + (f"\n      négation ou restriction supprimée : {', '.join(nies)}" if nies else "")
            + (f"\n      valeur non barrée supprimée : {', '.join(a.valeurs_en_clair)}" if a.valeurs_en_clair else ""))
    ecrire("Corps, unités allégées par suppression seulement", allegees, resume)
    ecrire("Corps, unités nouvelles ou réécrites, à relire par l'expert pilote",
           [f"l. {u.ligne} ({u.section}, {u.genre}) : {_court(u.cle, 600)}" for u in r.nouvelles], resume)
    ecrire("Journal, intitulés ajoutés", [f"l. {u.ligne} ({u.section}) : {_court(u.cle)}" for u in r.intitules], resume)
    ecrire("« Ce qui change », unités ajoutées", [f"l. {u.ligne} : {_court(u.cle)}" for u in r.changements], resume)
    ecrire("Journal, unités déplacées (absentes du corps)",
           [f"l. {u.ligne} de la référence ({u.section}, {u.genre}"
            f"{'' if chr(92) + 'barre' in u.cle else ', sans barre'}) : {_court(u.cle)}" for u in r.deplacees], resume)
    origines = {id(o) for a in r.allegees for o in a.origine}
    ecrire("Journal, unités copiées", [
        f"l. {u.ligne} de la référence ({u.section}, {u.genre}{'' if id(u) in origines else ', corps inchangé'})"
        f" : {_court(u.cle)}" for u in r.copiees], resume)
    ecrire("Journal, copies retouchées (empreinte barrée, \\code devenu \\texttt)",
           [f"l. {j.ligne} : {_premier_ecart(u.cle, j.cle)}" for u, j in r.retouches], resume)
    print(f"\n\\barre restants dans le corps : {sum(r.barres.values())}", file=sortie)
    for section, n in r.barres.items():
        print(f"  {n:5d}  {section}", file=sortie)
    print(f"\nVerdict : {len(r.pertes)} perte(s), {len(r.infractions)} infraction(s)", file=sortie)


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    analyseur.add_argument("tex", nargs="?", type=Path, default=SPEC, help="texte contrôlé (défaut : la spécification)")
    analyseur.add_argument("--reference", default=REFERENCE, help=f"révision git de comparaison (défaut : {REFERENCE})")
    analyseur.add_argument("--strict", action="store_true", help="code 1 sur une perte ou une infraction")
    analyseur.add_argument("--sans-barre", nargs="+", default=[], metavar="SECTION",
                           help="sections du corps, par leur label, où aucun \\barre ne doit rester")
    analyseur.add_argument("--resume", action="store_true", help="décomptes seuls pour les listes à relire")
    options = analyseur.parse_args(arguments)
    try:
        texte = options.tex.read_text(encoding="utf-8")
        reference = subprocess.run(
            ["git", "show", f"{options.reference}:{SPEC.relative_to(RACINE).as_posix()}"], cwd=RACINE, check=True,
            capture_output=True, encoding="utf-8").stdout
        sections = decouper(texte).sections
        if inconnues := [s for s in options.sans_barre if s not in sections]:
            raise Illisible(f"section du corps inconnue : {', '.join(inconnues)}")
        rapport = comparer(reference, texte, tuple(options.sans_barre))
    except subprocess.CalledProcessError as erreur:
        print(f"référence {options.reference} illisible : {erreur.stderr.strip()}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as erreur:
        print(f"texte illisible : {erreur}", file=sys.stderr)
        return 2
    afficher(rapport, sys.stdout, options.resume)
    return 1 if options.strict and rapport.defauts else 0


if __name__ == "__main__":
    sys.exit(main())

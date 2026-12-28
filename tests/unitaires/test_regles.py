"""Rangement des décisions du mainteneur dans `docs/regles.md` (#320, ADR 0021, point 6).

Le registre a quatre parties : règles, décisions remplacées, contrats, cas.
Sont contrôlés :
- chaque numéro de P1 et de M1 au plus grand consigné dans la feuille de route,
  § 4, est rangé, dans une seule partie ;
- chaque règle est une ligne de tableau à trois colonnes remplies, commence par
  « Quand » et cite une source ;
- les décisions remplaçantes existent, sans boucle de remplacements ;
- les fichiers, ADR et sections de la spécification cités en partie 3 existent ;
- la feuille de route tient dans son plafond (P76).

Limites déclarées : l'énoncé d'une règle n'est pas comparé à sa décision, ni la
partie choisie à la nature de la décision ; les sources sans numéro P ni M
(`D-n`, `A:…`) ne sont ni recensées ni vérifiées ; les renvois des parties 1 et 2
à d'autres textes ne sont pas suivis, ni la nature d'une décision remplaçante ;
une décision consignée sous une autre forme que `- **Pn**` ou `| Mn |` n'est pas
vue. Ces points relèvent de la relecture.
"""

import re
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
REGLES = RACINE / "docs" / "regles.md"
FEUILLE = RACINE / "docs" / "feuille-de-route.md"
PLAFOND_FEUILLE = 60_000  # octets (P76)

NOMS = {1: "règles", 2: "remplacées", 3: "contrats", 4: "cas"}
LARGEURS = {1: 3, 2: 2, 3: 3, 4: 2}  # nombre de colonnes
COLONNE_DES_NUMEROS = {1: 1, 2: 0, 3: 1, 4: 1}

# « P12 » ou « P3 à P8 » ; « D-12 », « CP12 » et « -P12 » ne comptent pas.
NUMERO = re.compile(r"(?<![\w-])([PM])([1-9]\d*)\b(?:\s+à\s+\1([1-9]\d*)\b)?")
SOURCE_SANS_NUMERO = re.compile(r"(?<![\w-])(?:D-\d+|A:\S)")
SEPARATEUR = re.compile(r"^\|[\s:|-]+\|$")


# --- Lecture ---------------------------------------------------------------

def lire_numeros(texte):
    """Numéros (série, n) de `texte`, plages développées, et plages mal formées."""
    numeros, erreurs = [], []
    for m in NUMERO.finditer(texte):
        serie, debut, fin = m[1], int(m[2]), int(m[3] or m[2])
        # Une plage démesurée est refusée sans être développée.
        if m[3] and not debut < fin < 10_000:
            erreurs.append(f"plage « {m[0]} » mal formée")
        else:
            numeros += [(serie, n) for n in range(debut, fin + 1)]
    return numeros, erreurs


def ecrire(numeros):
    return ", ".join(f"{serie}{n}" for serie, n in sorted(numeros))


def lignes_de_tableau(texte):
    """Cellules de chaque ligne de tableau, en-têtes et séparateurs exclus."""
    lignes = [ligne.strip() for ligne in texte.splitlines()] + [""]
    return [[c.strip() for c in re.split(r"(?<!\\)\|", ligne)[1:-1]]
            for ligne, suivante in zip(lignes, lignes[1:])
            if ligne.startswith("|") and not SEPARATEUR.match(ligne)
            and not SEPARATEUR.match(suivante)]


def parties(regles):
    """Lignes de tableau de chacune des quatre parties, introduction exclue."""
    morceaux = re.split(r"^## ([1-4])\. ", regles, flags=re.M)
    assert morceaux[1::2] == list("1234"), (
        f"docs/regles.md : parties lues {morceaux[1::2]}, attendues « ## 1. » à « ## 4. »")
    return {int(k): lignes_de_tableau(t) for k, t in zip(morceaux[1::2], morceaux[2::2])}


def plus_grands_consignes(feuille):
    """Plus grand P et plus grand M consignés dans la feuille de route, § 4."""
    section = re.search(r"^## 4\. .*?(?=^## |\Z)", feuille, re.M | re.S)
    assert section, "docs/feuille-de-route.md : § 4 absent"
    tetes = re.findall(r"^- \*\*(P\d[^*]*)\*\*|^\| *\**(M\d[^|]*)\|", section[0], re.M)
    numeros = lire_numeros(" ; ".join(p or m for p, m in tetes))[0]
    maxima = {s: max((n for t, n in numeros if t == s), default=0) for s in "PM"}
    assert all(maxima.values()), (
        f"docs/feuille-de-route.md, § 4 : aucune décision lue pour une série ({maxima})")
    return maxima


# --- Contrôles : chacun rend la liste de ses erreurs --------------------------

def erreurs_de_rangement(regles, feuille):
    """Numéros non rangés, de trop, ou rangés deux fois."""
    maxima = plus_grands_consignes(feuille)
    erreurs, ou = [], {}
    for k, lignes in parties(regles).items():
        for cellules in lignes:
            texte = "".join(cellules[COLONNE_DES_NUMEROS[k]:][:1])
            numeros, mal_formees = lire_numeros(texte)
            erreurs += [f"partie {k} : {e}" for e in mal_formees]
            for numero in numeros:
                ou.setdefault(numero, []).append(k)
    attendus = {(s, n) for s in "PM" for n in range(1, maxima[s] + 1)}
    if manquants := attendus - ou.keys():
        erreurs.append(
            f"{ecrire(manquants)} : à ranger dans docs/regles.md, dans une seule partie "
            "(1 règle, 2 remplacée, 3 contrat, 4 cas ; ADR 0021, point 2)")
    if en_trop := ou.keys() - attendus:
        erreurs.append(
            f"{ecrire(en_trop)} : dans docs/regles.md, mais au-delà du dernier numéro consigné "
            f"(P{maxima['P']}, M{maxima['M']}) ; à consigner dans docs/feuille-de-route.md, "
            "§ 4 (ADR 0021, point 3), ou à retirer")
    for numero, rangs in sorted(ou.items()):
        # Une décision peut être la source de plusieurs règles, d'où l'exception.
        if len(rangs) > 1 and set(rangs) != {1}:
            lieux = ", ".join(f"{k} ({NOMS[k]})" for k in rangs)
            erreurs.append(f"{ecrire([numero])} : rangé {len(rangs)} fois, parties {lieux} ; "
                           "n'en garder qu'une (ADR 0021, point 2)")
    return erreurs


def erreurs_de_forme(regles):
    """Colonnes manquantes ou vides ; règle sans « Quand » ou sans source."""
    premiere = regles[re.search(r"^## 1\. ", regles, re.M).start():
                      re.search(r"^## 2\. ", regles, re.M).start()]
    erreurs = [f"partie 1 : « {ligne.strip()[:70]} » : une règle est une ligne de tableau"
               for ligne in re.findall(r"^[ \t]*(?:[-*+][ \t]+)?Quand .*", premiere, re.M)]
    for k, lignes in parties(regles).items():
        if not lignes:
            erreurs.append(f"partie {k} : aucune ligne de tableau")
        if k == 3:
            for cellules in lignes:
                if egares := lire_numeros(" ; ".join(cellules[2:]))[0]:
                    erreurs.append(f"partie 3 : {ecrire(egares)} dans la colonne « Sans numéro "
                                   "P ni M »")
        for cellules in lignes:
            lieu = f"partie {k}, ligne « {' | '.join(cellules)[:70]} »"
            vides = ("", "—", "-") if k == 1 else ("",)
            if len(cellules) != LARGEURS[k]:
                erreurs.append(f"{lieu} : {len(cellules)} colonnes au lieu de {LARGEURS[k]}")
                continue
            if any(c in vides for c in cellules):
                erreurs.append(f"{lieu} : colonne vide")
                continue
            if k == 1 and not cellules[0].startswith("Quand "):
                erreurs.append(f"{lieu} : une règle commence par « Quand »")
            if k == 1 and not (NUMERO.search(cellules[1])
                               or SOURCE_SANS_NUMERO.search(cellules[1])):
                erreurs.append(f"{lieu} : aucune décision source")
    return erreurs


def erreurs_de_remplacement(regles, feuille):
    """Décisions remplaçantes inexistantes ; première boucle de remplacements."""
    maxima = plus_grands_consignes(feuille)
    erreurs, suite = [], {}
    for cellules in parties(regles)[2]:
        anciens = lire_numeros(cellules[0])[0]
        cibles, mal_formees = lire_numeros("".join(cellules[1:2]))
        erreurs += [f"« Remplacé par » : {e}" for e in mal_formees]
        if absentes := {(s, n) for s, n in cibles if n > maxima[s]}:
            erreurs.append(f"« {cellules[0]} » : remplacé par {ecrire(absentes)}, "
                           "décision inexistante")
        for ancien in anciens:
            suite.setdefault(ancien, set()).update(cibles)

    try:
        TopologicalSorter(suite).prepare()
    except CycleError as boucle:
        chemin = " → ".join(ecrire([n]) for n in reversed(boucle.args[1]))
        erreurs.append(f"boucle de remplacements : {chemin}")
    return erreurs


def etiquettes_de_section(texte):
    """Étiquettes `sec:` d'un source LaTeX, commentaires exclus."""
    return set(re.findall(r"\\label\{(sec:[^}]+)\}", re.sub(r"(?<!\\)%.*", "", texte)))


def erreurs_de_renvoi(regles):
    """Fichiers, ADR et étiquettes `sec:` de la partie 3 qui n'existent pas."""
    sources = sorted((RACINE / "docs" / "specification").rglob("*.tex"))
    etiquettes = set().union(
        *(etiquettes_de_section(f.read_text(encoding="utf-8")) for f in sources))
    erreurs = []
    for cellules in parties(regles)[3]:
        texte = cellules[0]
        adr = re.findall(r"\bADR (\d+)", texte)
        codes = re.findall(r"`([^`]+)`", texte)
        if not adr and not codes:
            erreurs.append(f"« {texte} » : ni fichier, ni ADR, ni étiquette `sec:`")
        erreurs += [f"ADR {n} : inexistant" for n in adr
                    if not list((RACINE / "docs" / "adr").glob(f"{n}-*.md"))]
        for code in codes:
            if code.startswith("sec:"):
                if code not in etiquettes:
                    erreurs.append(f"{code} : étiquette absente de docs/specification/")
            elif not (RACINE / code).is_file():
                erreurs.append(f"{code} : fichier inexistant")
    return erreurs


def erreurs_de_taille(feuille):
    taille = len(feuille.encode("utf-8"))
    return [] if taille <= PLAFOND_FEUILLE else [
        f"docs/feuille-de-route.md : {taille} octets, plafond {PLAFOND_FEUILLE} (P76)"]


def toutes_les_erreurs(regles, feuille):
    return (erreurs_de_rangement(regles, feuille) + erreurs_de_forme(regles)
            + erreurs_de_remplacement(regles, feuille) + erreurs_de_renvoi(regles)
            + erreurs_de_taille(feuille))


# --- Fichiers du dépôt -------------------------------------------------------

@pytest.fixture(scope="module")
def regles():
    return REGLES.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def feuille():
    return FEUILLE.read_text(encoding="utf-8")


def test_chaque_decision_est_rangee_une_seule_fois(regles, feuille):
    erreurs = erreurs_de_rangement(regles, feuille)
    assert not erreurs, "\n".join(erreurs)


def test_chaque_ligne_est_bien_formee(regles):
    erreurs = erreurs_de_forme(regles)
    assert not erreurs, "\n".join(erreurs)


def test_les_decisions_remplacantes_existent_sans_boucle(regles, feuille):
    erreurs = erreurs_de_remplacement(regles, feuille)
    assert not erreurs, "\n".join(erreurs)


def test_les_textes_qui_font_foi_existent(regles):
    erreurs = erreurs_de_renvoi(regles)
    assert not erreurs, "\n".join(erreurs)


def test_la_feuille_de_route_tient_dans_son_plafond(feuille):
    erreurs = erreurs_de_taille(feuille)
    assert not erreurs, "\n".join(erreurs)


def test_lecture_des_numeros():
    """Plages, et numéros précédés d'une lettre, d'un chiffre ou d'un tiret."""
    texte = "P3 à P5, M2 (**P9**) ; D-12, D1, CP7, 4P7, -P7, R-4 (M-1), P7a"
    assert lire_numeros(texte) == (
        [("P", 3), ("P", 4), ("P", 5), ("M", 2), ("P", 9)], [])


# --- Copies altérées en mémoire -----------------------------------------------
# Les altérations se calculent sur le registre lu : elles survivent à ses mises à jour.

def ajouter(regles, k, ligne):
    """Copie du registre, `ligne` ajoutée au dernier tableau de la partie `k`."""
    debut = re.search(rf"^## {k}\. ", regles, re.M).start()
    suivante = re.search(rf"^## {k + 1}\. ", regles, re.M)
    fin = suivante.start() if suivante else len(regles)
    fin_du_tableau = regles.rindex("|", debut, fin) + 1
    return f"{regles[:fin_du_tableau]}\n{ligne}{regles[fin_du_tableau:]}"


def consigner(feuille, ligne):
    """Copie de la feuille de route, `ligne` ajoutée en fin de § 4.

    La suite est ôtée : aucun contrôle ne la lit, et la ligne ajoutée ne peut pas
    faire franchir le plafond à une feuille qui en est proche.
    """
    return f"{feuille[:re.search(r'^## 5\. ', feuille, re.M).start()]}{ligne}\n"


def premier_numero(regles, k):
    """Premier numéro rangé dans la partie `k`."""
    return next(n for cellules in parties(regles)[k]
                for n in lire_numeros(cellules[COLONNE_DES_NUMEROS[k]])[0])


def ligne_remplacee(regles, rang):
    """Ligne de la partie 2, de rang `rang` parmi celles qui portent un numéro P ou M."""
    lignes = [c for c in parties(regles)[2] if lire_numeros(c[0])[0]]
    ancien, cible = lignes[rang]
    return f"| {ancien} | {cible} |", ancien


def verifier(regles, feuille, *fragments):
    """Une erreur par fragment attendu, dans l'ordre, et aucune autre."""
    erreurs = toutes_les_erreurs(regles, feuille)
    assert len(erreurs) == len(fragments), erreurs
    for erreur, fragment in zip(erreurs, fragments):
        assert fragment in erreur, erreurs


def test_numero_ote(regles, feuille):
    ligne, ancien = ligne_remplacee(regles, 0)
    assert regles.count(ligne) == 1
    manquants = ecrire(lire_numeros(ancien)[0])
    verifier(regles.replace(ligne + "\n", ""), feuille,
             f"{manquants} : à ranger dans docs/regles.md")


@pytest.mark.parametrize("k", [1, 2, 3, 4])
def test_numero_en_double(regles, feuille, k):
    """Un cas rangé une seconde fois, dans chacune des quatre parties."""
    numero = ecrire([premier_numero(regles, 4)])
    ligne = {1: f"| Quand essai. | {numero} | essai |",
             2: f"| {numero} | essai |",
             3: f"| ADR 0021 | {numero} | — |",
             4: f"| Essai | {numero} |"}[k]
    verifier(ajouter(regles, k, ligne), feuille, f"{numero} : rangé 2 fois")


def test_une_decision_peut_fonder_deux_regles(regles, feuille):
    numero = ecrire([premier_numero(regles, 1)])
    verifier(ajouter(regles, 1, f"| Quand essai. | {numero} | essai |"), feuille)


@pytest.mark.parametrize("serie", ["P", "M"])
def test_numero_de_trop(regles, feuille, serie):
    numero = f"{serie}{plus_grands_consignes(feuille)[serie] + 1}"
    verifier(ajouter(regles, 4, f"| Essai | {numero} |"), feuille,
             f"{numero} : dans docs/regles.md, mais au-delà")


@pytest.mark.parametrize("serie, forme", [
    ("P", "- **{}** (*cas*) : essai."), ("M", "| {} | 01/01/2027 | essai | § 4 |")])
def test_decision_consignee_mais_non_rangee(regles, feuille, serie, forme):
    numero = f"{serie}{plus_grands_consignes(feuille)[serie] + 1}"
    verifier(regles, consigner(feuille, forme.format(numero)),
             f"{numero} : à ranger dans docs/regles.md")


@pytest.mark.parametrize("plage", ["P8 à P3", "P1 à P999999999"])
def test_plage_mal_formee(regles, feuille, plage):
    verifier(ajouter(regles, 4, f"| Essai | {plage} |"), feuille,
             f"partie 4 : plage « {plage} » mal formée")


def test_plage_mal_formee_parmi_les_remplacantes(regles, feuille):
    verifier(ajouter(regles, 2, "| D-1 | P8 à P3 |"), feuille,
             "« Remplacé par » : plage « P8 à P3 » mal formée")


def test_partie_sans_tableau(regles):
    """Une partie vidée de son tableau est signalée, même sans numéro attendu."""
    debut = re.search(r"^## 4\. ", regles, re.M).end()
    assert erreurs_de_forme(regles[:debut]) == ["partie 4 : aucune ligne de tableau"]


@pytest.mark.parametrize("ligne, fragment", [
    ("| Quand essai. | sans numéro | essai |", "aucune décision source"),
    ("| Quand essai. | D-1 |  |", "colonne vide"),
    ("| Quand essai. | D-1 | — |", "colonne vide"),
    ("| Quand essai. |  | essai |", "colonne vide"),
    ("| Quand essai. | D-1 |", "2 colonnes au lieu de 3"),
    ("| Essai. | D-1 | essai |", "une règle commence par « Quand »"),
])
def test_regle_mal_formee(regles, feuille, ligne, fragment):
    verifier(ajouter(regles, 1, ligne), feuille, fragment)


@pytest.mark.parametrize("prefixe", ["", "- ", "  * "])
def test_regle_hors_tableau(regles, feuille, prefixe):
    """Une règle sortie du tableau n'est plus lue : elle est signalée."""
    copie = regles.replace("\n## 2. ", f"\n{prefixe}Quand essai, faire.\n\n## 2. ", 1)
    verifier(copie, feuille, "une règle est une ligne de tableau")


def test_numero_dans_la_colonne_sans_numero(regles, feuille):
    numero = ecrire([premier_numero(regles, 4)])
    verifier(ajouter(regles, 3, f"| ADR 0021 | — | {numero} |"), feuille,
             f"partie 3 : {numero} dans la colonne")


@pytest.mark.parametrize("serie", ["P", "M"])
def test_cible_inexistante(regles, feuille, serie):
    numero = f"{serie}{plus_grands_consignes(feuille)[serie] + 1}"
    verifier(ajouter(regles, 2, f"| D-1 | {numero} |"), feuille,
             f"« D-1 » : remplacé par {numero}, décision inexistante")


@pytest.mark.parametrize("rangs", [(0, 0), (0, 1)])
def test_boucle_de_remplacements(regles, feuille, rangs):
    """Une décision qui se remplace elle-même, puis deux qui se remplacent."""
    a, b = (ligne_remplacee(regles, rang) for rang in rangs)
    copie = regles
    for (ligne, ancien), (_, cible) in {a: b, b: a}.items():
        premier = ecrire(lire_numeros(cible)[0][:1])
        copie = copie.replace(ligne, f"| {ancien} | {premier} |")
    erreurs = toutes_les_erreurs(copie, feuille)
    assert len(erreurs) == 1 and erreurs[0].startswith("boucle de remplacements : "), erreurs
    boucle = {lire_numeros(ancien)[0][0] for _, ancien in (a, b)}
    assert set(lire_numeros(erreurs[0])[0]) == boucle, erreurs


@pytest.mark.parametrize("texte, fragment", [
    ("Spécification, `sec:inexistante`", "sec:inexistante : étiquette absente"),
    ("`outils/inexistant.py`", "outils/inexistant.py : fichier inexistant"),
    ("ADR 9999", "ADR 9999 : inexistant"),
    ("Essai", "« Essai » : ni fichier, ni ADR"),
])
def test_renvoi_inexistant(regles, feuille, texte, fragment):
    verifier(ajouter(regles, 3, f"| {texte} | — | — |"), feuille, fragment)


def test_etiquette_commentee_ignoree():
    texte = "\\label{sec:a} % \\label{sec:b}\n%\\label{sec:c}\n5\\,\\% \\label{sec:d}"
    assert etiquettes_de_section(texte) == {"sec:a", "sec:d"}


def test_feuille_de_route_trop_longue(regles, feuille):
    """Un octet de trop, compté en octets et non en caractères."""
    manque = PLAFOND_FEUILLE - len(feuille.encode("utf-8"))
    au_plafond = feuille + "x" * manque
    verifier(regles, au_plafond)
    verifier(regles, au_plafond[:-1] + "é", f"{PLAFOND_FEUILLE + 1} octets")

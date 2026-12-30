"""Valeurs mesurées par les tests d'invariants, lues dans le texte de la spécification (#301).

Côté texte du registre `tests/invariants/valeurs_liees.py` : chaque valeur se lit hors
`\\barre{…}` dans chacune des sections qu'il nomme. La lecture (partage des passages barrés, section,
signe, frontières d'un nombre) est celle de `test_etat_stationnaire.py`, chargé par son chemin. Le
côté mesure est la fixture `publier` de `tests/invariants/conftest.py`.
"""

import functools
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]


def _charger(nom, chemin):
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(nom, chemin)
        sys.modules[nom] = module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return sys.modules[nom]


registre = _charger("valeurs_liees", RACINE / "tests" / "invariants" / "valeurs_liees.py")
lecture = _charger("lecture_des_valeurs_publiees",
                   RACINE / "tests" / "unitaires" / "test_etat_stationnaire.py")


@functools.cache
def _hors_barre(label):
    tex = lecture.SPECIFICATION.read_text(encoding="utf-8")
    return lecture._partager_tex(lecture._section_tex(tex, label))[1]


def _aplatir(texte):
    """Texte où se cherche une phrase : sans passage barré ni « $ », « , » pour « {,} », espace pour
    « \\, », « ~ » et toute suite d'espaces, « % » pour « \\% », « - » pour « − »."""
    for avant, apres in (("¦", " "), ("$", ""), ("{,}", ","), ("\\,", " "), ("~", " "), ("\\%", "%"),
                         ("−", "-")):
        texte = texte.replace(avant, apres)
    return re.sub(r"\s+", " ", texte)


def _lue(valeurs, phrases, hors_barre):
    """Valeurs, ou phrases qui les portent, absentes du texte hors barre."""
    cherchees = [phrase.format(*valeurs) for phrase in phrases]
    if not cherchees:
        return [v for v in valeurs if not lecture._figure(v, hors_barre)]
    texte = _aplatir(hors_barre)
    return [p for p in cherchees
            if not re.search(r"(?<![\d,])" + re.escape(p) + r"(?![\d]|,\d)", texte)]


# Textes périmés, en échec attendu strict : identifiants de `_cas`, écrits par le commit qui déplace une
# valeur, retirés par celui qui la republie (`CLAUDE.md`, « Git et GitHub ») ; vide sinon.
A_REPUBLIER = frozenset()


def _cas():
    """Un cas par texte cherché ; une phrase que mesurent plusieurs cas de test n'est lue qu'une fois."""
    vus = {}
    for lien in registre.LIENS:
        for label, phrases in lien.textes:
            cherche = [p.format(*lien.valeurs) for p in phrases] or lien.valeurs
            vus.setdefault(f"{label} : {' ; '.join(cherche)}", (label, lien.valeurs, phrases))
    for ident, (label, valeurs, phrases) in vus.items():
        marques = [pytest.mark.xfail(strict=True, raises=AssertionError,
                                     reason="valeur à republier dans la spécification")
                   ] if ident in A_REPUBLIER else []
        yield pytest.param(label, valeurs, phrases, id=ident, marks=marques)


@pytest.mark.parametrize("label, valeurs, phrases", list(_cas()))
def test_valeur_mesuree_lue_dans_sa_section(label, valeurs, phrases):
    """Le littéral que le test d'invariants compare à sa mesure se lit, hors barre, dans la section."""
    assert _lue(valeurs, phrases, _hors_barre(label)) == []


def test_lecture_d_une_phrase():
    """Une phrase se lit à travers un passage barré, les espaces et les nombres du mode mathématique ;
    ni une valeur barrée, ni un nombre plus long ne la font compter."""
    tex = "actif aux pas \\barre{4 à 13} 4 à 12 à $\\pi^\\ast = 2\\,\\%$, $2{,}5 \\cdot 10^{-5}$"
    hors = lecture._partager_tex(tex)[1]
    assert _lue(("4", "12"), ("aux pas {0} à {1} à \\pi^\\ast = 2 %",), hors) == []
    assert _lue(("2,5",), ("{0} \\cdot 10^{{-5}}",), hors) == []
    assert _lue(("4", "13"), ("aux pas {0} à {1}",), hors) == ["aux pas 4 à 13"]
    assert _lue(("4", "1"), ("aux pas {0} à {1}",), hors) == ["aux pas 4 à 1"]
    assert _lue(("5",), ("{0} \\cdot 10^{{-5}}",), hors) == ["5 \\cdot 10^{-5}"]
    assert _lue(("2,5",), (), hors) == [] and _lue(("4,13",), (), hors) == ["4,13"]


def _valeurs_sans_phrase(lien):
    """(label, valeur) des valeurs du lien qu'aucune phrase d'un texte à phrases ne porte."""
    return [(label, v) for label, phrases in lien.textes if phrases for v in lien.valeurs
            if not any(re.search(r"(?<![\d,])" + re.escape(v) + r"(?![\d]|,\d)", p.format(*lien.valeurs))
                       for p in phrases)]


def test_chaque_valeur_figure_dans_une_phrase():
    """Une valeur mesurée qu'aucune phrase ne porte se périmerait dans le texte sans être vue."""
    assert [(lien.fonction, d) for lien in registre.LIENS for d in _valeurs_sans_phrase(lien)] == []
    lien = registre.Lien("f", "g", {}, "x", ("8,026", "16"), (("sec:s", ("+{0} au pas 160",)),))
    assert _valeurs_sans_phrase(lien) == [("sec:s", "16")]
    assert _valeurs_sans_phrase(lien._replace(textes=(("sec:s", ("+{0} au pas {1}",)),))) == []
    assert _valeurs_sans_phrase(lien._replace(textes=(("sec:s", ()),))) == []


def test_marques_de_republication_du_registre():
    """Chaque texte marqué périmé est un cas du registre."""
    assert A_REPUBLIER <= {cas.id for cas in _cas()}


def test_ecart_a_l_arrondi_publie():
    """Côté mesure : une valeur à l'arrondi publié est admise, une unité d'écart ou une ligne absente
    est un défaut."""
    comparer = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py").comparer
    lien = registre.Lien("f", "g", {}, rf"x {registre.NOMBRE} au pas (\d+)", ("-2,65", "4"),
                         (("sec:s", ()),), (1e5, 1.0))
    assert registre.ecarts(lien, ["titre", "x -2.6549e-05 au pas 4"], comparer) == []
    assert len(registre.ecarts(lien, ["x -2.67e-05 au pas 5"], comparer)) == 2
    assert len(registre.ecarts(lien, ["y"], comparer)) == 1
    assert len(registre.ecarts(lien, ["x nan au pas 4"], comparer)) == 1


def test_defauts_de_collecte():
    """Un lien est refusé sans cas unique, vers un test qui ne publie pas ou en échec attendu ; un
    fichier non collecté n'est pas jugé."""
    lien = registre.Lien("f", "g", {"pi": 0.02}, "x", ("1",), (("sec:s", ()),))
    bon = registre.Cas("f", "g", {"pi": 0.02, "n": 1}, True, False)
    assert registre.defauts_de_collecte([lien], [bon, bon._replace(parametres={"pi": 0.0})]) == []
    assert registre.defauts_de_collecte([lien], [bon._replace(fichier="h")]) == []
    for cas, motif in (([bon, bon], "2 cas"), ([bon._replace(fonction="h")], "0 cas"),
                       ([bon._replace(publie=False)], "publier"),
                       ([bon._replace(echec_attendu=True)], "échec attendu")):
        defaut, = registre.defauts_de_collecte([lien], cas)
        assert motif in defaut


def test_controle_de_collecte_saute_sous_lf(tmp_path):
    """Un lien orphelin arrête une collecte normale (code 4) ; sous `--lf`, qui réduit le fichier à ses
    derniers échecs (dossier en argument), les liens ne sont pas jugés et le test échoué est repris."""
    dossier = "tests/invariants"
    fichier = f"{dossier}/test_banque.py"
    (tmp_path / "orphelin.py").write_text(
        "import importlib.util, sys\n"
        f"spec = importlib.util.spec_from_file_location('valeurs_liees', {registre.__file__!r})\n"
        "sys.modules['valeurs_liees'] = m = importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(m)\n"
        "m.LIENS += (m.Lien('test_banque.py', 'test_orphelin', {}, 'x', ('1',), ()),)\n",
        encoding="utf-8")

    def collecter(*arguments):
        return subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--collect-only", "-o", f"cache_dir={tmp_path / 'cache'}",
             *arguments], cwd=RACINE, check=False, capture_output=True, encoding="utf-8",
            env=os.environ | {"PYTHONPATH": str(tmp_path), "PYTHONIOENCODING": "utf-8"})
    normale = collecter(fichier)
    assert normale.returncode == 0, normale.stdout + normale.stderr
    refusee = collecter("-p", "orphelin", fichier)
    assert refusee.returncode == 4 and "test_orphelin" in refusee.stderr, refusee
    echoue = next(x for x in normale.stdout.splitlines() if x.startswith(f"{fichier}::"))
    derniers = tmp_path / "cache" / "v" / "cache" / "lastfailed"
    derniers.parent.mkdir(parents=True, exist_ok=True)
    derniers.write_text(json.dumps({echoue: True}), encoding="utf-8")
    reprise = collecter("--lf", dossier)
    assert reprise.returncode == 0, reprise.stdout + reprise.stderr
    assert [x for x in reprise.stdout.splitlines() if "::" in x] == [echoue]


def test_lien_en_attente_de_republication():
    """Un lien d'`A_REPUBLIER` attend l'écart et la mesure nommée (#340) : aucun défaut à cette mesure ; défaut à toute
    autre, à une ligne absente et au retour du littéral ; écart ordinaire sans la marque. Mutations : mesure non
    comparée ; ligne absente admise."""
    comparer = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py").comparer
    lien = registre.Lien("f", "g", {"pi": 0.0}, rf"x {registre.NOMBRE} au pas (\d+)", ("2,65", "4"), (("sec:s", ()),))
    attendus = {registre.cle(lien, (lien,)): ("3,10", "4")}

    def lire(*lignes, **options):
        return registre.defauts(lien, lignes, comparer, **{"attendus": attendus, "perimes": {}, "liens": (lien,)} | options)
    assert lire("x 3.1 au pas 4") == []
    assert "autre mesure" in lire("x 3.2 au pas 4")[0] and "autre mesure" in lire("x 3.1 au pas 5")[0]
    assert "0 lignes" in lire("rien")[0] and "0 lignes" in lire()[0]
    attendus[registre.cle(lien, (lien,))] = ("2,65", "4")
    assert "à retirer" in lire("x 2.651 au pas 4")[0]
    assert len(lire("x 3.1 au pas 4", attendus={})) == 1


def test_lien_au_motif_perime():
    """Un lien de `MOTIFS_PERIMES` (#340) : son motif ne lit plus rien, et la ligne d'aujourd'hui porte la mesure nommée ;
    défaut si le motif se lit de nouveau, si la ligne manque ou si la mesure diffère. Un motif sans valeur exige sa seule
    ligne. Mutations : ligne de remplacement non lue ; motif d'origine non contrôlé."""
    comparer = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py").comparer
    lien = registre.Lien("f", "g", {}, rf"x {registre.NOMBRE} au pas 12", ("2,65",), (("sec:s", ()),), 1e3)
    ici = registre.cle(lien, (lien,))

    def lire(perime, *lignes):
        return registre.defauts(lien, lignes, comparer, {}, {ici: perime}, (lien,))
    deplace = registre.MotifPerime(rf"x {registre.NOMBRE} au pas (\d+)", ("3,1", "9"), "maximum déplacé")
    assert lire(deplace, "x 3.1 au pas 9") == []
    assert "à retirer" in lire(deplace, "x 0.00265 au pas 12")[0]
    assert "mesuré 3.4" in lire(deplace, "x 3.4 au pas 9")[0] and "0 lignes" in lire(deplace, "rien")[0]
    absent = registre.MotifPerime(r"x : aucun$", (), "plus de pas")
    assert lire(absent, "x : aucun") == [] and "0 lignes" in lire(absent, "x : 3")[0]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#340 : à republier")
def test_aucun_lien_en_attente():
    assert not (registre.A_REPUBLIER or registre.MOTIFS_PERIMES)


def test_marques_du_registre():
    """Chaque marque désigne un lien du registre, une seule fois et dans un seul dictionnaire ; elle a autant de valeurs que
    son lien, dont une au moins diffère du littéral ; un motif périmé a autant de valeurs que de groupes, et sa raison."""
    comparer = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py").comparer
    par_cle = {registre.cle(x): x for x in registre.LIENS}
    assert len(par_cle) == len(registre.LIENS)
    assert set(registre.A_REPUBLIER) | set(registre.MOTIFS_PERIMES) <= set(par_cle)
    assert not set(registre.A_REPUBLIER) & set(registre.MOTIFS_PERIMES)
    for cle, valeurs in registre.A_REPUBLIER.items():
        textes = par_cle[cle].valeurs
        assert len(valeurs) == len(textes) and any(
            not comparer(t.replace(" ", ""), float(v.replace(" ", "").replace(",", ".")))[2]
            for v, t in zip(valeurs, textes, strict=True)), cle
    for cle, perime in registre.MOTIFS_PERIMES.items():
        assert re.compile(perime.motif).groups == len(perime.valeurs) and perime.raison, cle

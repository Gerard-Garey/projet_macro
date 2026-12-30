"""Tests de l'outil `outils/rattrapage_du_niveau_des_prix.py` (#236, rang 2 de la ligne 15 bis).

Liaison au texte (P242, étendue à cet outil par décision du mainteneur du 01/12/2026) : chaque valeur
de `VALEURS_PUBLIEES` figure hors de `\\barre{…}` dans le paragraphe « Énoncé destiné au joueur, taux
neutre retenu par la règle » de `sec:banque_centrale-restitution`, avec son unité (« N\\,\\% » ou
« pas N ») ; et l'outil la reproduit à la précision publiée (pourcentage publié en entier : 0,5 point ;
à une décimale, part en 120 tours et réduction après le pic : 0,05 point, décision du mainteneur du
01/12/2026 au rang 4 de #163 ; indice de pas : égalité exacte). Depuis #340, un contrôle de validité n'est
pas tenu : verdict « non concluant », code 2 sous `--strict`, mesures imprimées hors verdict. Codes 0 et 1
(discordance) vérifiés sur une mesure altérée. Propriétés P1 et P2 du critère de
#236 à λ_e de la table (décision 3 de #236, décision du mainteneur du 01/12/2026 au rang 4 de #163 :
`LAMBDAS_131` inchangé, la valeur calibrée couverte ici). Une mesure (trois trajectoires de 720 pas,
environ 1,5 s) pour tout le module.
"""

import dataclasses
import importlib.util
import re
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SPECIFICATION = RACINE / "docs" / "specification" / "nations_et_marches.tex"
ENTETE = "\\textbf{Énoncé destiné au joueur, taux neutre retenu par la règle}"


def _charger(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# Mesure sous l'épargne sensible au taux (#340, M54), à republier. Le dépassement du choc R n'est plus encadré par les
# 720 pas de la mesure (creux au dernier pas, 719 ; au pas 746 si l'on prolonge) : l'outil rend « non concluant ».
EN_ATTENTE_340 = {
    "choc R : part rattrapée en 120 tours, %": "64,7", "choc R : pas d'annulation, pas": "461",
    "choc R : dépassement, % de l'écart initial": "6", "choc R : pas du dépassement, pas": "719",
    "choc A : pas du pic, pas": "32", "choc A : réduction 120 tours après le pic, %": "72,9"}
CONTROLE_340 = "t_m intérieur : "  # seul contrôle de validité non tenu


@pytest.fixture(scope="module")
def outil():
    return _charger("rattrapage_du_niveau_des_prix",
                    RACINE / "outils" / "rattrapage_du_niveau_des_prix.py")


@pytest.fixture(scope="module")
def mesure(outil):
    return outil.mesurer()


@pytest.fixture(scope="module")
def maquette():
    return _charger("maquette_conjointe", RACINE / "outils" / "maquette_conjointe.py")


@pytest.fixture(scope="module")
def paragraphe(maquette):
    """Paragraphe de l'énoncé, valeurs barrées remplacées par des blancs (`sans_barres` et
    `bornes_section` d'`outils/maquette_conjointe.py`)."""
    lignes = SPECIFICATION.read_text(encoding="utf-8").splitlines()
    debut, fin = maquette.bornes_section(lignes, "sec:banque_centrale-restitution")
    trouve = [i for i in range(debut, fin) if lignes[i].startswith(ENTETE)]
    assert len(trouve) == 1, trouve
    return maquette.sans_barres(lignes[trouve[0]])


def _motif(grandeur, publie):
    """Valeur avec son unité : « pas N » pour un indice de pas, « N\\,\\% » pour un pourcentage ;
    aucun chiffre ni décimale collés."""
    if grandeur.endswith(", pas"):
        return re.compile(r"pas\s+" + re.escape(publie) + r"(?!\d|,\d|\{,\})")
    return re.compile(r"(?<![\d,}])" + re.escape(publie) + r"\\,\\%")


def test_valeurs_publiees_ecrites_hors_barre_dans_le_paragraphe(outil, paragraphe):
    """Chaque valeur figure une seule fois hors barre, et les sept occurrences se suivent dans
    l'ordre de `VALEURS_PUBLIEES` : la liaison vaut pour la grandeur, pas seulement pour le
    paragraphe (une valeur republiée égale à une autre serait refusée)."""
    occurrences = [(grandeur, publie, [m.start() for m in _motif(grandeur, publie).finditer(paragraphe)])
                   for _, grandeur, publie, _, _ in outil.VALEURS_PUBLIEES]
    assert [(g, p, pos) for g, p, pos in occurrences if len(pos) != 1] == []
    positions = [pos[0] for _, _, pos in occurrences]
    assert positions == sorted(positions) and len(set(positions)) == len(positions)


def test_une_valeur_barree_n_est_pas_lue(maquette):
    """Le motif ne lit pas une valeur barrée (`sans_barres` la blanchit avant la recherche), ni un
    nombre dont il ne serait qu'une partie ; une valeur à une décimale est lue entière."""
    assert _motif("x, %", "40,9").search("de 40,9\\,\\%") and not _motif("x, %", "0,9").search("40,9\\,\\%")
    assert not _motif("x, %", "9").search("40,9\\,\\%")
    texte = maquette.sans_barres("réduit de \\barre{77\\,\\%} 76\\,\\% ; au pas \\barre{342}")
    assert _motif("x, %", "76").search(texte) and not _motif("x, %", "77").search(texte)
    assert not _motif("x, pas", "342").search(texte)
    assert not _motif("x, %", "6").search("76\\,\\%") and not _motif("x, pas", "34").search("pas 342")
    assert not _motif("x, pas", "342").search("pas 342,5") and _motif("x, pas", "342").search("pas 342, puis")


def test_mesures_en_attente_de_republication(outil, mesure):
    """#340 : l'écart au texte est celui d'`EN_ATTENTE_340`, valeur par valeur, et le seul contrôle non tenu est celui
    du creux intérieur ; toute autre mesure est un défaut. À vider avec la republication."""
    assert [libelle.startswith(CONTROLE_340) for libelle, tenu in outil.controles(mesure) if not tenu] == [True]
    en_ecart = {li["grandeur"]: li["mesure"] for li in outil.table(mesure) if li["verdict"] != "égal"}
    assert set(en_ecart) == set(EN_ATTENTE_340)
    assert {g: x for g, x in en_ecart.items() if not outil.comparer_valeur(g, EN_ATTENTE_340[g], x)[2]} == {}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#340 : à republier")
def test_aucune_mesure_en_attente():
    assert not EN_ATTENTE_340


def test_mesures_imprimees_sous_un_verdict_non_concluant(outil, mesure, capsys):
    """#340 : creux du choc R hors des 720 pas, verdict « non concluant », code 2 sous `--strict` ; les sept mesures de la
    convention 1 sont imprimées avant lui, sans verdict par ligne ; aucune si le franchissement manque. Mutations :
    mesures non imprimées ; code 0 ou 1 ; lecture d'une convention absente."""
    assert outil.executer(mesure, strict=True) == 2
    lignes = capsys.readouterr().out.splitlines()
    titre = lignes.index("Mesures (convention 1), hors verdict :")
    assert lignes[titre + 8:] == ["Verdict : non concluant"]
    for ligne, li in zip(lignes[titre + 1:titre + 8], outil.table(mesure), strict=True):
        assert ligne == f"  {li['grandeur']} : publiée {li['publie']} ; mesurée " + outil._format(li["grandeur"], li["mesure"])
    assert outil.executer(dataclasses.replace(mesure, t_0=None, conv1=None, conv2=None), strict=True) == 2
    assert "hors verdict" not in capsys.readouterr().out


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "#340 : rattrapage du niveau des prix publié avant l'épargne sensible au taux (M54), à republier"))
def test_valeurs_reproduites_a_la_precision_publiee(outil, mesure):
    """Cause de l'échec attendu : `test_mesures_en_attente_de_republication`. Le verdict de l'outil, « non concluant »,
    est jugé par `test_mesures_imprimees_sous_un_verdict_non_concluant` et ne dépend pas des valeurs publiées."""
    lignes = outil.table(mesure)
    assert len(lignes) == 7
    # Précision déclarée : 0,05 point pour les deux valeurs publiées à une décimale, 0,5 point en entier.
    seuils = {li["publie"]: li["seuil"] for li in lignes if not li["grandeur"].endswith(", pas")}
    assert seuils == {"50,0": 0.05 + 1e-12, "81": 0.5 + 1e-12, "12": 0.5 + 1e-12, "83,3": 0.05 + 1e-12}
    assert [li["grandeur"] for li in lignes if li["verdict"] != "égal"] == []


def test_codes_de_discordance_et_de_non_concluant(outil, mesure, monkeypatch, capsys):
    """Code 1 si une valeur s'écarte (pas du pic décalé d'un pas : seule la ligne « choc A : pas du
    pic, pas » s'écarte), 2 si un contrôle de validité échoue (arrêt capté) ; sans `--strict`, 0. Le
    décompte publié est celui des verdicts « écart » de la table de la mesure altérée. Les codes se jugent contre des
    valeurs publiées égales à la mesure, creux ramené d'un pas à l'intérieur (#340) : code 0 d'abord."""
    mesure = dataclasses.replace(mesure, pas_du_depassement=min(mesure.pas_du_depassement, outil.N - 2))
    monkeypatch.setattr(outil, "VALEURS_PUBLIEES", tuple(
        (section, grandeur, (f"{f(mesure):d}" if grandeur.endswith(", pas") else f"{f(mesure):.1f}").replace(".", ","),
         f, categorie) for section, grandeur, _, f, categorie in outil.VALEURS_PUBLIEES))
    assert outil.executer(mesure, strict=True) == 0
    assert "Verdict : reproduit" in capsys.readouterr().out
    decale = dataclasses.replace(mesure, pic=mesure.pic + 1)
    table = outil.table(decale)
    en_ecart = [li["grandeur"] for li in table if li["verdict"] == "écart"]
    assert en_ecart == ["choc A : pas du pic, pas"]
    n_ecarts = len(en_ecart)
    assert outil.executer(decale, strict=True) == 1
    assert outil.executer(decale, strict=False) == 0
    arret = dataclasses.replace(mesure, arrets={**mesure.arrets, "R": RuntimeError("essai")})
    assert outil.executer(arret, strict=True) == 2
    assert outil.executer(arret, strict=False) == 0
    sortie = capsys.readouterr().out
    assert f"discordance ({n_ecarts} valeur(s) sur {len(table)})" in sortie and "non concluant" in sortie


ETA_C1 = 0.01  # fraction de δ/a_I : seuil du changement de signe de P2 (critère de #236)
TOURS_D_UNE_PARTIE = 120


def test_p1_et_p2_a_lambda_e_de_la_table(outil, mesure):
    """Propriétés P1 et P2 du critère de #236 (signe, ordre, délai ; aucune valeur reproduite), à λ_e de
    la table, sur les 720 pas de l'outil (P3, l'arrivée, demande H = 14 228 pas : elle reste assertée à
    λ_e ∈ `LAMBDAS_131` par `tests/invariants/test_socle_complet.py`) :

    - P1, rattrapage partiel en une partie : g_t > 0 pour t ∈ [0 ; 119] et 0 < g_119 < g_{−1} = δ/a_I ;
    - P2, changement de signe ultérieur : il existe t ∈ [120 ; N − 1] tel que g_t < −η δ/a_I, η = 0,01.

    Un échec après recalibration est un changement de résultat à rapporter (condition d'arrêt 8 de #163),
    pas un test à ajuster."""
    from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE

    assert mesure.parametres["lambda_e"] == PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    assert all(a is None for a in mesure.arrets.values()), mesure.arrets
    g = mesure.g  # g_t, t = −1, …, N − 1 (indice t + 1)
    cible = mesure.parametres["delta"] / mesure.parametres["a_I"]
    assert g[0] == cible
    assert all(x > 0.0 for x in g[1:TOURS_D_UNE_PARTIE + 1])  # P1
    assert 0.0 < g[TOURS_D_UNE_PARTIE] < g[0]
    assert min(g[TOURS_D_UNE_PARTIE + 1:]) < -ETA_C1 * cible  # P2

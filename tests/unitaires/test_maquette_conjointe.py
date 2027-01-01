"""Tests de la maquette linéarisée de la boucle conjointe (issue #65).

Propriétés de l'outil, écrites avant l'essai par le brief de #65 : il
n'importe ni `src/` ni `archive/` ; il est déterministe ; il s'exécute en
quelques secondes ; son relevé couvre chaque chiffre recensé dans les
paragraphes de la spécification qui citent des boucles conjointes. S'y
ajoutent deux contrôles de la méthode : la carte du socle est une seconde
transcription des règles, qui rend la même clôture qu'`etat_stationnaire.un_pas`
sur l'état résolu et sur des états perturbés ; la jacobienne redonne les
valeurs propres analytiques de la boucle propre du bloc production
(`sec:production-conditions`). Lot de correction de #65 (décisions du
15/10/2026) : contenu des identités de bilan contre `etat_stationnaire`,
liste « Grille G » de la fiche lue ligne à ligne, invariance de la variété
dans les six cas et code de sortie qui en dépend, lecture (c) et cause des
racines déclarées, verdicts des deux grilles, frontières φ* et marge
conjointe, contrôle avant/arrière des coudes, méthode de la seconde écriture
des variantes de F (#66). Republication du 15/10/2026 : un nombre recensé
n'est couvert que par un chiffre qui déclare son paragraphe, et une valeur
barrée n'est ni recensée ni cherchée. Aucun test ne fige une valeur publiée :
leur reproduction est publiée par le script et relève du visa de l'expert
pilote.
"""

import ast
import contextlib
import dataclasses
import fnmatch
import importlib.util
import inspect
import io
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

RACINE = Path(__file__).resolve().parents[2]
SCRIPT = RACINE / "outils" / "maquette_conjointe.py"
DUREE_MAX = 10.0  # secondes, « quelques secondes » (brief de #65), exécution complète en sous-processus
# Le seuil de durée rend son verdict sur la plateforme de référence seulement (ADR 0003, M16), comme les
# seuils de coût du moteur (`tests/invariants/test_budget.py`) ; ailleurs, la mesure est publiée et le test
# se termine par un saut qui la dit (#126). Le déterminisme est vérifié sur toute machine.
PLATEFORME_DE_REFERENCE = os.environ.get("GITHUB_ACTIONS") == "true" and sys.platform == "linux"


# Chiffres du relevé en attente de republication : identifiant → mesure à la dernière décimale publiée, None si la
# remesure est devenue « sans objet ». Vide depuis la republication de #340.
EN_ATTENTE_340: dict[str, str | None] = {}


@pytest.fixture(scope="module")
def maquette():
    """Module `outils/maquette_conjointe.py`, chargé par son chemin (`outils/` n'est pas un paquet)."""
    spec = importlib.util.spec_from_file_location("maquette_conjointe", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_n_importe_ni_src_ni_archive():
    arbre = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    modules = set()
    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Import):
            modules.update(a.name.split(".")[0] for a in noeud.names)
        elif isinstance(noeud, ast.ImportFrom):
            modules.add((noeud.module or "").split(".")[0])
    assert not modules & {"nations", "archive", "src"}
    assert modules <= {"__future__", "argparse", "collections", "dataclasses", "functools", "importlib", "json",
                       "math", "pathlib", "re", "sys", "numpy"}
    # Seuls modules du dépôt chargés par leur chemin : le script d'état stationnaire et la lecture du journal des
    # mesures, sans calcul (#319). Aucun autre chargement dynamique (indépendance de la contre-épreuve #66,
    # symétrique de son propre test).
    charges = [ast.unparse(a) for n in ast.walk(arbre)
               if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "_charger" for a in n.args]
    assert charges == ["'etat_stationnaire'", "'journal_des_mesures'"]
    appels = [n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", None)
              for n in ast.walk(arbre) if isinstance(n, ast.Call)]
    assert appels.count("spec_from_file_location") == 1 and appels.count("module_from_spec") == 1
    natifs = {n.func.id for n in ast.walk(arbre) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert "import_module" not in appels and not {"__import__", "exec", "eval", "compile"} & natifs


@pytest.fixture(scope="module")
def deux_executions():
    """Deux exécutions complètes du script en sous-processus : (sorties, durées en secondes)."""
    sorties, durees = [], []
    for _ in range(2):
        debut = time.perf_counter()
        r = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True, cwd=RACINE, check=False)
        durees.append(time.perf_counter() - debut)
        assert r.returncode == 0, r.stderr
        sorties.append(r.stdout)
    return sorties, durees


def test_deterministe(deux_executions):
    sorties, _ = deux_executions
    assert sorties[0] == sorties[1]


@pytest.mark.budget  # seuil de durée : exécuté sans autre processus de test en CI (#312)
def test_rapide(deux_executions):
    _, durees = deux_executions
    duree = max(durees)
    if not PLATEFORME_DE_REFERENCE:
        verdict = "<" if duree < DUREE_MAX else "≥"
        pytest.skip(f"durée {duree:.2f} s {verdict} {DUREE_MAX} s, hors référence : seuil de durée contrôlé "
                    "sur la plateforme de référence seulement (CI GitHub Actions, ADR 0003, M16) ; "
                    "mesure publiée (#126)")
    assert duree < DUREE_MAX


def test_releve_couvre_chaque_chiffre_recense(maquette):
    lignes = maquette.lire_spec()
    releve = maquette.releve()
    # Un nombre recensé n'est couvert que par un chiffre du relevé qui déclare son paragraphe (`ou`) : un
    # nombre égal relevé pour une autre grandeur, dans un autre paragraphe, ne le couvre pas.
    couverts = {(label, c.publie.replace("{,}", ",")) for c in releve for label in c.ou}
    recenses = maquette.recenser(lignes) + maquette.recenser_fiches(maquette.lire_fiches())
    assert recenses
    # Chaque paragraphe et chaque ligne de fiche déclarés sont recensés.
    assert {label for label, _ in maquette.PARAGRAPHES} | {f for f, _ in maquette.LIGNES_FICHES} \
        <= {label for label, _, _ in recenses}
    manquants = [x for x in recenses if (x[0], x[2]) not in couverts and (x[0], x[2]) not in maquette.EXCLUS]
    assert manquants == []
    # Aucune exclusion périmée : chacune désigne un nombre encore écrit, non barré, dans son paragraphe.
    cles = {(label, nombre) for label, _, nombre in recenses}
    assert set(maquette.EXCLUS) <= cles
    # Une exclusion ne double pas un chiffre relevé.
    assert not set(maquette.EXCLUS) & couverts


def test_racine_baisse_262_publiee(maquette):
    """#262 : la partie réelle de la racine dominante (c) à π̄ = 10 %, régime de baisse (0,997887), est écrite, hors
    valeur barrée, dans sec:banque_centrale-conditions, seul paragraphe qu'elle déclare."""
    (c,) = [c for c in maquette.releve() if c.ident == "socle.racine.pi0.1.baisse.reelle"]
    assert c.motif == "0,997887" and c.ou == ("sec:banque_centrale-conditions",)
    trouves = {label for label, _ in maquette.lignes_du_motif(maquette.lire_spec(), c.motif, c.ou)}
    assert trouves == set(c.ou)


def _lever_barres(ligne):
    """Ligne dont chaque valeur barrée, `\\barre{…}`, est remplacée par son contenu (deux niveaux d'accolades)."""
    levee = re.sub(r"\\barre\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", r"\1", ligne)
    assert "\\barre{" not in levee, ligne
    return levee


def _barre_au_journal(maquette, texte, label, motif):
    """Le motif se lit dans une ligne de la sous-section du journal des mesures qui répond à `label` (#319) une fois ses
    valeurs barrées levées, et non hors d'elles ; faux sans journal."""
    expression = re.compile(r"(?<![\d,])" + re.escape(motif.replace("{,}", ",")) + r"(?!\d)")
    return any(expression.search(_lever_barres(ligne).replace("{,}", ","))
               and not expression.search(maquette.sans_barres(ligne).replace("{,}", ","))
               for ligne in maquette.jm.sous_section(texte, label).splitlines())


def test_chaque_chiffre_releve_a_sa_ligne(maquette):
    """Chaque chiffre est écrit, hors valeur barrée, dans chacun des paragraphes et fiches qu'il déclare, sauf les quatre
    chiffres sans objet à la table T1 (`SANS_OBJET_M34`), écrits barrés dans chacun des paragraphes qu'ils déclarent,
    ou au journal des mesures sous la section de ce paragraphe (#319) :
    un chiffre sans objet encore écrit en vigueur, ou un chiffre en vigueur barré ou effacé, fait échouer la
    batterie."""
    lignes, fiches = maquette.lire_spec(), maquette.lire_fiches()
    paragraphes = {label for label, _ in maquette.PARAGRAPHES} | {f for f, _ in maquette.LIGNES_FICHES}
    releve = maquette.releve()
    absents = []
    for c in releve:
        assert c.ou and set(c.ou) <= paragraphes, c.ident
        trouves = {label for label, _ in maquette.lignes_du_motif(lignes, c.motif, c.ou)}
        trouves |= {f for f in c.ou if maquette.lignes_du_motif_fiches(fiches, c.motif, (f,))}
        absents += [(c.ident, label) for label in c.ou if label not in trouves]
    attendus = [(c.ident, label) for c in releve if c.ident in SANS_OBJET_M34 for label in c.ou]
    assert len(attendus) == 6 and sorted(absents) == sorted(attendus)
    # Les quatre chiffres sans objet se lisent dans chacun de leurs paragraphes une fois les valeurs barrées levées,
    # par la règle de `lignes_du_motif` (aucun n'est déclaré dans une fiche), ou barrés au journal des mesures.
    texte = maquette.SPEC.read_text(encoding="utf-8")
    for c in releve:
        if c.ident in SANS_OBJET_M34:
            assert not set(c.ou) & {f for f, _ in maquette.LIGNES_FICHES}, c.ident
            expression = re.compile(r"(?<![\d,])" + re.escape(c.motif.replace("{,}", ",")) + r"(?!\d)")
            barres = {label for label, num in maquette.lignes_paragraphes(lignes)
                      if label in c.ou and expression.search(_lever_barres(lignes[num - 1]).replace("{,}", ","))}
            barres |= {label for label in c.ou if _barre_au_journal(maquette, texte, label, c.motif)}
            assert barres == set(c.ou), c.ident
    idents = [c.ident for c in releve]
    assert len(idents) == len(set(idents))


def test_valeurs_barrees_ni_recensees_ni_cherchees(maquette):
    """Une valeur barrée (`\\barre{…}`, CONVENTIONS.md, § 4.3) sort du recensement et de la recherche des motifs."""
    s = maquette.sans_barres
    ligne = r"vaut \barre{0,997497} 0,997390, \barre{$-20{,}63$} et \barre{$\{2\}$ 0,5} ; fin"
    propre = s(ligne)
    assert len(propre) == len(ligne)
    assert "0,997390" in propre and "fin" in propre
    assert not any(x in propre for x in ("0,997497", "20{,}63", "0,5", "barre"))
    assert s("sans barre, 0,5") == "sans barre, 0,5"
    # Accolade échappée : ne ferme ni n'ouvre la valeur barrée.
    assert s(r"\barre{$\}$} 0,1 \barre{\{} 0,2") == " " * 12 + " 0,1 " + " " * 10 + " 0,2"
    with pytest.raises(ValueError):
        s(r"ouvert \barre{0,1 et rien")
    # Sur la spécification, seconde écriture (un niveau d'accolades) : un nombre écrit seulement dans une
    # valeur barrée n'est pas recensé dans son paragraphe ; il y en a (anciens rayons du socle et φ*), au paragraphe
    # ou, une fois séparés, au journal des mesures (#319).
    lignes = maquette.lire_spec()
    recenses = maquette.recenser(lignes)
    seulement_barres = set()
    for label, num in maquette.lignes_paragraphes(lignes):
        texte = lignes[num - 1]
        barres = {n for m in re.finditer(r"\\barre\{((?:[^{}]|\{[^{}]*\})*)\}", texte) for n in _nombres(m.group(1))}
        seulement_barres |= {(label, num, n) for n in barres - _nombres(maquette.sans_barres(texte))}
    tex = maquette.SPEC.read_text(encoding="utf-8")
    for label, n in (("sec:finances_publiques-impots", "0,131"), ("sec:banque_centrale-conditions", "0,997497")):
        assert (label, n) not in {(x, y) for x, _, y in recenses}
        assert (label, n) in {(x, y) for x, _, y in seulement_barres} or _barre_au_journal(maquette, tex, label, n)
    assert not seulement_barres & set(recenses)


def test_chiffre_en_vigueur_jamais_lu_au_journal(maquette):
    """#319 : une section et son paragraphe se cherchent dans le corps ; un chiffre barré au journal se lit sous sa
    section d'origine seulement. « Ce qui change », partie du journal, garde sa lecture déclarée."""
    tex = ("\\section{A}\\label{sec:a}\n\\subsection{A1}\\label{sec:a-conditions}\nvaut 0,5\n"
           "\\section{B}\\label{sec:b}\n\\section{Journal}\\label{sec:journal}\n"
           "\\subsection{Ce qui change}\\label{sec:changements-v3x}\n11 & 0,95\n"
           "\\subsection{A}\\label{sec:journal-a}\nvaut \\barre{$0{,}6$} 0,5 \\label{tab:vieux} 0,7\\end{longtable}")
    lignes = tex.splitlines()
    assert maquette.bornes_section(lignes, "sec:a-conditions") == (1, 3)
    assert maquette.bornes_section(lignes, "sec:b") == (3, 4)
    assert maquette.bornes_section(lignes, "sec:changements-v3x") == (5, 7)
    for label in ("tab:vieux", "sec:journal-a", "sec:journal"):
        with pytest.raises(LookupError):
            maquette.bornes_section(lignes, label)
    lus = {(label, n) for label in ("sec:a-conditions", "sec:b") for n in ("0,6", "0,5", "0,7", "6")
           if _barre_au_journal(maquette, tex, label, n)}
    assert lus == {("sec:a-conditions", "0,6")}


def _nombres(texte):
    return {x.replace("{,}", ",") for x in re.findall(r"\d+(?:\{,\}|,)\d+", texte)}


def test_points_fixes_et_racine_nominale(maquette):
    r = maquette.calculer()
    assert max(r["residus"].values()) <= maquette.TOL_POINT_FIXE
    assert max(r["racines_nominales"].values()) <= maquette.TOL_RACINE_NOMINALE
    assert maquette.controles_tenus(r) == []
    for x in r["releve"]:
        assert x["verdict"] in ("reproduit", "écart", "sans objet", "origine")
        assert (x["remesure"] is None) == (x["verdict"] == "sans objet")
        assert x["remesure"] is None or math.isfinite(x["remesure"])


# Chiffres du relevé en écart, liste exacte (#65) : aucun. Les 8 rayons φ ≠ 0 de la table φ de la fiche 9, en écart
# depuis l'amendement de E12 (historique de la spécification, ligne 30), sont republiés à la table T1 dans la fiche
# (reprise du rang 9, constat m1 de `macro`) et reproduits. La valeur de la fiche 5 à n_a = 4 (1,0415, calibration
# indicative, cause de la non-reproduction non établie) est une valeur d'origine (#168) : la spécification la cite
# comme telle à côté de 0,95, sa remesure à la table T1 (ligne 11 de tab:changements-v3x), relevée et reproduite.
# Un chiffre en vigueur qui passe en écart, ou en « sans objet », fait échouer la batterie.
# Écarts connus, avec leur motif (défaut connu codé, renvoi à l'issue) ; aucun depuis la republication de 8,76 (forme (A)
# de BC2) en 8,48 dans la ligne (b) de C62 (rang 9 de la ligne 15, #131).
ECARTS_MOTIFS = {}
ECARTS_ATTENDUS = frozenset(ECARTS_MOTIFS)
# De même pour les trois chiffres de la fiche 6 non reproduits (1,0528 à 1,0538 ; 1,4991 ; 1,4925, soit quatre valeurs,
# calibration indicative), cités par `sec:ecartees` à côté de leur remesure dans les mêmes conditions (#280).
ORIGINES_ATTENDUES = {"instabilite17.a.n_a4.hausse": "instabilite17.a.n_a4.hausse.contre_epreuve"} | {
    f"instabilite18.memes_conditions.{x}.origine": f"instabilite18.memes_conditions.{x}"
    for x in ("levier.min", "levier.max", "depots", "combinaison")}
#
# Calibration du socle (M34) : la spécification republiée au rang 9 (`docwriter`, commits 9cb6ab9 à 1f86f0a) écrit
# en vigueur les chiffres de la table T1 (#92, #55, #130, #62, #45), tous reproduits. Six chiffres sont sans objet à
# la table T1 (λ_w = 0,18, #45) et barrés dans chacun de leurs paragraphes : les frontières en ν_H et h de
# l'instabilité 17 (rayon de la lecture (a) sous 1 sur [0,3 ; 2] en ν_H et [0,3 ; 1] en h ; « sans objet », M34), les périodes de la lecture
# (a) (racine réelle à θ_H = 0,8) et les périodes de la branche ×2 (racines réelles). Ils restent au relevé, publiés
# « sans objet » ; `test_chaque_chiffre_releve_a_sa_ligne` les lit barrés. À λ_e = 2,7 (#163 sous Ball, 1994,
# PR #240), deux chiffres de plus : la marge conjointe du pire des deux régimes et celle du régime de hausse ne
# passent plus 1 sur [1 ; 2,9] (publiées « ≥ 2,9 (domaine de a_π) », amendement prospectif C5). Depuis l'épargne
# sensible au taux (#340), la marge conjointe et ses périodes ont de nouveau une valeur : restent quatre chiffres.
# φ* et le doublement à 2 % (sous φ = 0) et l'écart à 1 de la racine réelle à a_I réduit, sans objet à leur tour et
# retirés du texte, ont quitté le relevé.
SANS_OBJET_M34 = frozenset({
    "instabilite17.frontiere_h",
    "instabilite17.frontiere_nu_H",
    "menages_inflation.a.periode.max",
    "menages_inflation.a.periode.min",
})
NON_REPRODUITS_ATTENDUS = ECARTS_ATTENDUS | SANS_OBJET_M34 | set(ORIGINES_ATTENDUES)
# Cause mesurée de chaque chiffre sans objet (#168), début de la justification publiée : frontière disparue de
# l'intervalle balayé (`frontiere_ou_aucune`), racine dominante réelle (période sans paire complexe dominante).
CAUSES_SANS_OBJET = {
    "instabilite17.frontiere_h": "h, lecture (a), θ_H = 0,8, régime de hausse : rayon sous 1 aux 11 points de [0,3 ; 1]",
    "instabilite17.frontiere_nu_H": "ν_H, lecture (a), θ_H = 0,8, régime de hausse : rayon sous 1 aux 11 points de "
                                    "[0,3 ; 2]",
    "menages_inflation.a.periode.max": "à θ_H = 0,8, racine dominante réelle (hausse : 0,983113, paire de module",
    "menages_inflation.a.periode.min": "à θ_H = 0,8, racine dominante réelle (hausse : 0,983113, paire de module",
}
#
# #45 (λ_w = 1 → 0,18, M34) : les variantes « toutes÷2 », « toutes×2 » et « lambda_w×2 » de la boucle salaires --
# prix prennent λ_w relative à la table, × 0,5 et × 2, comme les autres vitesses (décision du mainteneur du
# 17/11/2026) : elles fixaient λ_w en valeur absolue, 0,5 et 2,0, et « toutes÷2 » accélérait λ_w à 0,18.
VARIANTES_RELATIVES_45 = ("toutes÷2", "toutes×2", "lambda_w×2")


# Chiffres en écart depuis λ_e = 2,5 (M38, #257), avant leur republication (P242), liste exacte par famille ; chaque
# famille est en échec attendu strict jusqu'au commit docs: qui la republie (rang 6 de la ligne 15 quater), puis
# rejoint le reste du relevé. Un écart hors de ces listes fait échouer la famille « reste », sans marque. Vide depuis
# le rang 6 de la ligne 15 quater : 258_socle, 259_finances_c62 et 259_fiches, republiées par les commits docs: de
# #258 et #259, ont rejoint le reste, comme la famille « 340 » (#340), dont la mesure de chaque chiffre était exigée aussi.
ECARTS_EN_ATTENTE: dict[str, tuple[dict[str, str | None], str]] = {
    "338": ({  # rappel de dette dans E3 (M53) ; None : sans objet, rayon sous 1 sur tout l'intervalle
        "socle.rayon.pi0.hausse": "0,996987", "socle.rayon.pi0.baisse": "0,996987", "socle.rayon.pi0.02.hausse": "0,996879",
        "socle.rayon.pi0.02.baisse": "0,996879", "socle.rayon.pi0.1.hausse": "0,997021",
        "socle.rayon.pi0.1.baisse": "0,997021", "socle.racine.pi0.1.hausse.reelle": "0,997017",
        "socle.racine.pi0.1.hausse.imaginaire": "0,002907", "socle.racine.pi0.1.baisse.reelle": "0,997017",
        "socle.racine.pi0.1.baisse.imaginaire": "0,002907", "socle.periode.pi0.1.hausse": "2155",
        "socle.demi_vie.pi0.02": "222", "socle.demi_vie.pi0": "230", "socle.grille.pire": "0,997648",
        "socle.grille.vitesses÷2": "0,996725", "socle.grille_zeta.pire": "0,997648", "socle.grille.pire.pi0": "0,997716",
        "socle.grille_zeta.pire.pi0": "0,997716", "socle.grille.pire.pi0.1": "0,997712",
        "socle.grille_zeta.pire.pi0.1": "0,997712", "socle.marge_conjointe.facteur": "1,9055",
        "socle.marge_conjointe.facteur.hausse": "1,9055", "socle.marge_conjointe.x2.baisse": "0,997450",
        "socle.marge_conjointe.x2.hausse": "1,006683", "socle.marge_conjointe.x0.5": "0,997584",
        "socle.marge_conjointe.x2.a_I÷1000": "1,004365", "socle.marge_conjointe.x2.a_I÷1000.hausse": "1,004365",
        "finances.phi_star.pi0.1": "0,246", "finances.rayon.phi0.pi0.02": "0,998886",
        "finances.rayon.phi0.1.pi0.02": "0,998667", "finances.rayon.phi0.25.pi0.02": "0,998346",
        "finances.rayon.phi0.5.pi0.02": "0,997831", "finances.rayon.phi1.pi0.02": "0,996879",
        "finances.rayon.phi0.pi0.1": "1,001123", "finances.rayon.phi0.1.pi0.1": "1,000659",
        "finances.rayon.phi0.25.pi0.1": "0,999983", "finances.rayon.phi0.5.pi0.1": "0,998914",
        "finances.rayon.phi1.pi0.1": "0,997021", "finances.rayon.phi0.5.pi0.02.specification": "0,997831",
        "finances.rayon.phi0.5.pi0.1.specification": "0,998914", "finances.rayon.phi0.5.pi0.1.ecartees": "0,9989",
        "finances.doublement.phi0.pi0.1": "618", "c62.periode.phi0.pi0.02": "1739", "c62.doublement.phi0.pi0.1": "618",
        "c62.rayon.phi0.pi0": "0,997950", "c62.rayon.phi0.pi0.zeta2": "0,999042", "c62.zeta_bascule.pi0.02": None,
        "c62.zeta_c.pi0.phi0": None, "instabilite18.levier.socle.min": "0,9955", "instabilite18.levier.socle.max": "0,9981",
        "instabilite18.seuil.lambda_w.min": "0,51", "instabilite18.seuil.lambda_w.max": "0,72",
        "instabilite18.F.socle": "0,997974", "fiches.socle.zeta_c.pi0.phi0": None,
        "fiches.socle.argument.phi0.pi0.02": "0,2070", "fiches.finances.rayon.phi0.pi0.02.zeta2": "1,000085",
        "fiches.finances.rayon.phi0.pi0.02.zeta20": "0,998773", "fiches.finances.rayon.phi0.pi0.1.zeta2": "1,004515",
        "fiches.finances.rayon.phi0.pi0.1.zeta20": "1,000871",
        "fiches.finances.rayon.phi0.pi0.1.sept_decimales": "1,0011226", "fiches.finances.doublement.phi0.pi0.1.ans": "51,5",
    }, "#338 : chiffres de la maquette déplacés par le rappel de dette, à republier"),
}


@pytest.fixture(scope="module")
def releve_affiche(maquette):
    """Relevé de la maquette et sa sortie texte, calculés une fois pour les familles de `test_ensemble_des_ecarts_fige`."""
    r = maquette.calculer()
    sortie = io.StringIO()
    maquette.afficher(r, sortie)
    return r, sortie.getvalue()


def test_sortie_sans_numero_de_ligne(maquette, releve_affiche, monkeypatch, tmp_path):
    """#189 : une ligne ajoutée en tête d'une copie de la spécification et de chaque fiche relevée ne change pas la
    sortie par défaut ; `--lignes` rend les numéros, tous décalés d'une ligne (témoin que la copie est lue)."""
    r, texte = releve_affiche
    source = maquette.SPEC
    for chemin in [source] + [RACINE / f for f in maquette.lire_fiches()]:
        copie = tmp_path / chemin.relative_to(RACINE)
        copie.parent.mkdir(parents=True, exist_ok=True)
        copie.write_text("\n" + chemin.read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setattr(maquette, "SPEC", tmp_path / source.relative_to(RACINE))
    monkeypatch.setattr(maquette, "RACINE", tmp_path)
    decale = maquette.calculer()
    sortie = io.StringIO()
    maquette.afficher(decale, sortie)
    assert sortie.getvalue() == texte
    plus_un = lambda x: [n + 1 for n in x["lignes"]] + [  # noqa: E731
        f"{f}:{int(n) + 1}" for f, n in (y.rsplit(":", 1) for y in x["lignes_fiches"])]
    assert [x["lignes"] + x["lignes_fiches"] for x in decale["releve"]] == [plus_un(x) for x in r["releve"]]
    numeros = io.StringIO()
    maquette.afficher(decale, numeros, numeros=True)
    lignes = {l.split()[0]: l for l in numeros.getvalue().splitlines() if l.strip()}
    for x in r["releve"]:
        assert ", ".join(map(str, plus_un(x))) in lignes[x["ident"]], x["ident"]


def test_option_lignes_de_la_ligne_de_commande(maquette, releve_affiche, monkeypatch, capsys):
    """#189 : `main` rend les repères sans option et les numéros de ligne avec `--lignes`."""
    r, texte = releve_affiche
    monkeypatch.setattr(maquette, "calculer", lambda: r)
    numeros = io.StringIO()
    maquette.afficher(r, numeros, numeros=True)
    assert numeros.getvalue() != texte
    for arguments, attendu in (([], texte), (["--lignes"], numeros.getvalue())):
        assert maquette.main(arguments) == 0
        assert capsys.readouterr().out == attendu, arguments


def test_reperes_uniques_et_paragraphe_manquant_refuse(maquette):
    """#189 : chaque ligne relevée a un repère propre, le rang d'un label suivant l'ordre du texte ; un label, un
    paragraphe ou une ligne de fiche introuvable, ou un paragraphe trouvé deux fois, est une erreur, jamais un repère
    vide ou ambigu."""
    lignes, fiches = maquette.lire_spec(), maquette.lire_fiches()
    reperes = maquette.reperes_paragraphes() + maquette.reperes_fiches()
    assert len(set(reperes)) == len(reperes) == len(maquette.PARAGRAPHES) + len(maquette.LIGNES_FICHES)
    assert {"sec:prix-conditions[1]", "sec:prix-conditions[2]", "sec:menages-conditions"} <= set(reperes)
    places = {}
    for label, num in maquette.lignes_paragraphes(lignes):
        places.setdefault(label, []).append(num)
    assert all(nums == sorted(set(nums)) for nums in places.values())
    (c,) = [c for c in maquette.releve() if c.ident == "finances.phi_star.pi0.1"]
    x = maquette.evaluer(c, lignes, fiches)
    assert len(x["reperes"]) == len(x["lignes"]) + len(x["lignes_fiches"]) > 0
    for num in (n for nums in places.values() for n in nums):
        with pytest.raises(LookupError, match="paragraphe introuvable"):
            maquette.evaluer(c, lignes[:num - 1] + [""] + lignes[num:], fiches)
        with pytest.raises(LookupError, match="non unique"):
            maquette.evaluer(c, lignes[:num] + [lignes[num - 1]] + lignes[num:], fiches)
    for label in places:
        sans = [l.replace(f"\\label{{{label}}}", "") for l in lignes]
        with pytest.raises(LookupError, match=re.escape(f"label introuvable : {label}")):
            maquette.evaluer(c, sans, fiches)
    for f, num in maquette.lignes_fiches(fiches):
        with pytest.raises(LookupError, match="ligne de fiche introuvable"):
            maquette.evaluer(c, lignes, fiches | {f: fiches[f][:num - 1] + [""] + fiches[f][num:]})


@pytest.mark.parametrize("famille", ["reste"] + [
    pytest.param(f, marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason=raison))
    for f, (_, raison) in ECARTS_EN_ATTENTE.items()])
def test_ensemble_des_ecarts_fige(maquette, releve_affiche, famille):
    """Liste exacte : 9 chiffres non reproduits sur 209, aucun en écart (`ECARTS_ATTENDUS`, motifs dans
    `ECARTS_MOTIFS`), 4 sans objet à la table
    T1 (`SANS_OBJET_M34`), chacun avec sa cause mesurée (`CAUSES_SANS_OBJET`), et 5 valeurs d'origine
    (`ORIGINES_ATTENDUES`) dont la remesure en vigueur est reproduite ; tous les autres, dont ceux republiés à la
    table T1, sont reproduits. Vérifié par famille : chaque famille de `ECARTS_EN_ATTENTE` sur ses seuls chiffres,
    « reste » sur tous les autres et sur les contrôles d'ensemble."""
    r, texte = releve_affiche
    tous = {x["ident"] for x in r["releve"]}
    en_attente = set().union(*(idents for idents, _ in ECARTS_EN_ATTENTE.values()))
    univers = tous - en_attente if famille == "reste" else set(ECARTS_EN_ATTENTE[famille][0])
    assert univers <= tous
    if famille != "reste":
        # État entier de la famille avant tout contrôle : tout à la mesure nommée (marque) ou tout reproduit (XPASS) ;
        # un état partiel, ou une autre mesure, échoue hors de la marque (Failed, pas AssertionError).
        mesures = ECARTS_EN_ATTENTE[famille][0]
        a_la_mesure = {x["ident"] for x in r["releve"] if x["ident"] in univers and not x["reproduit"] and (
            x["remesure"] is None if mesures[x["ident"]] is None else
            x["remesure"] is not None and maquette.es.comparer(mesures[x["ident"]], x["remesure"])[2])}
        if any(not x["reproduit"] for x in r["releve"] if x["ident"] in univers) and a_la_mesure != univers:
            pytest.fail(f"famille {famille}, mesure différente de celle nommée : {sorted(univers - a_la_mesure)}")
    assert {x["ident"] for x in r["releve"] if not x["reproduit"]} & univers == NON_REPRODUITS_ATTENDUS & univers
    assert {x["ident"] for x in r["releve"] if x["verdict"] == "écart"} & univers == ECARTS_ATTENDUS & univers
    assert {x["ident"] for x in r["releve"] if x["verdict"] == "sans objet"} & univers == SANS_OBJET_M34 & univers
    bilan = texte.splitlines()[-1]
    nombre, liste = re.search(r"(\d+) écarts : (.*?) ; ", bilan).groups()
    publies = [] if liste == "aucun" else liste.split(", ")
    assert int(nombre) == len(publies) and set(publies) & univers == ECARTS_ATTENDUS & univers
    # L'écart connu est visible dans la sortie texte et dans le JSON, jamais masqué par une exclusion.
    lignes_ecart = [l.split()[0] for l in texte.splitlines() if "ÉCART" in l]
    assert sorted(i for i in lignes_ecart if i in univers) == sorted(ECARTS_ATTENDUS & univers)
    if famille != "reste":
        return
    assert len(r["releve"]) == 209
    assert len(SANS_OBJET_M34) == 4 and not set(ORIGINES_ATTENDUES) & SANS_OBJET_M34
    assert en_attente & (NON_REPRODUITS_ATTENDUS | ECARTS_ATTENDUS) == {
        i for i in SANS_OBJET_M34 if i.startswith("socle.marge_conjointe.")}  # ont de nouveau une valeur (#340)
    par_ident = {x["ident"]: x for x in r["releve"]}
    assert set(CAUSES_SANS_OBJET) == SANS_OBJET_M34
    for ident, debut in CAUSES_SANS_OBJET.items():
        if ident in en_attente:
            continue
        assert par_ident[ident]["justification"].startswith(debut), (ident, par_ident[ident]["justification"])
    assert {i for i, x in par_ident.items() if x["verdict"] == "origine"} == set(ORIGINES_ATTENDUES)
    for ident, en_vigueur in ORIGINES_ATTENDUES.items():
        assert par_ident[ident]["justification"].endswith(f"en vigueur : {en_vigueur}")
        assert par_ident[en_vigueur]["verdict"] == "reproduit"
        assert par_ident[en_vigueur]["remesure"] == par_ident[ident]["remesure"]  # même grandeur remesurée
    assert len(NON_REPRODUITS_ATTENDUS) == 9
    assert bilan.endswith(f"5 valeurs d'origine : {', '.join(ORIGINES_ATTENDUES)}")
    assert ("sec:finances_publiques-conditions", "8,76") not in maquette.EXCLUS


def test_cause_sans_objet_et_valeur_d_origine(maquette, capsys):
    """Une remesure sans objet publie la cause que rend `Chiffre.cause`, « cause non constatée » si elle n'en rend
    pas ; une valeur d'origine (`Chiffre.origine`) a le verdict « origine », jamais « écart » ni « reproduit », et
    nomme le chiffre en vigueur (#168). Les causes du relevé sont mesurées : frontière disparue si le rayon est sous 1
    à chaque point de l'échantillon, aucune sinon ; racine dominante réelle seulement si elle l'est."""
    lignes = maquette.lire_spec()
    sans = lambda cause: maquette.Chiffre("essai", "275", "275", "période", "socle", "essai", lambda: None,  # noqa: E731
                                          cause=cause)
    assert maquette.evaluer(sans(lambda: "racine réelle"), lignes)["justification"] == "racine réelle"
    assert maquette.evaluer(sans(lambda: None), lignes)["justification"] == "cause non constatée"
    assert maquette.evaluer(sans(None), lignes)["justification"] == "cause non constatée"
    for valeur in (2.75, 3.0):
        c = maquette.Chiffre("essai", "2,75", "2,75", "rayon", "socle", "essai", lambda valeur=valeur: valeur,
                             origine=("valeur de la fiche", "essai.en_vigueur"))
        x = maquette.evaluer(c, lignes)
        assert x["verdict"] == "origine" and not x["reproduit"]
        assert x["justification"] == ("valeur de la fiche ; valeur non contrôlée, remesure à la table en vigueur ; "
                                      "en vigueur : essai.en_vigueur")
    assert maquette.evaluer(maquette.Chiffre("essai", "2,75", "2,75", "rayon", "socle", "essai", lambda: 2.75),
                            lignes)["justification"] is None
    assert maquette._cause_sans_frontiere("essai", lambda x: 0.5 + 0.4 * x, 0.0, 1.0)() == (
        "essai : rayon sous 1 aux 11 points de [0 ; 1] (au plus 0,900000), frontière disparue ; un passage double "
        "entre deux points voisins reste hors de portée de la grille (#172, point 5)")
    assert maquette._cause_sans_frontiere("essai", lambda x: 0.5 + x, 0.0, 1.0)() is None
    assert maquette._cause_racine_reelle([("cas", lambda: 0.9 + 0.1j, lambda: 0.9)])() is None
    assert maquette._cause_racine_reelle([("cas", lambda: 0.9 + 0j, lambda: None)])() == (
        "racine dominante réelle (cas : 0,900000)")
    # Aucune racine dominante réelle (θ_H = 1 seul : paires dominantes complexes) : cause non constatée.
    assert maquette._cause_periodes_menages([(1.0, "hausse"), (1.0, "baisse")], "a")() is None


def test_valeur_d_origine_publiee_non_controlee(releve_affiche):
    """#192, point 2 (option (b)) : la valeur d'origine n'est pas contrôlée ; sa justification le dit et précise que
    la remesure est faite à la table en vigueur (celle du jumeau, même remesure)."""
    r, texte = releve_affiche
    par_ident = {x["ident"]: x for x in r["releve"]}
    x = par_ident["instabilite17.a.n_a4.hausse"]
    assert x["verdict"] == "origine"
    assert "non contrôlée" in x["justification"] and "remesure à la table en vigueur" in x["justification"]
    assert x["remesure"] == par_ident[x["en_vigueur"]]["remesure"]
    ligne = next(l for l in texte.splitlines() if l.startswith("instabilite17.a.n_a4.hausse "))
    assert "valeur non contrôlée, remesure à la table en vigueur" in ligne


def test_valeur_d_origine_sans_objet_garde_sa_cause(maquette):
    """#192, point 3 : une valeur d'origine dont la remesure vaut None garde la cause mesurée dans sa justification
    (elle n'est plus écrasée par le renvoi), et `juger_origines`, si le jumeau n'est pas reproduit, cite la
    justification du jumeau dans celle de l'écart."""
    lignes = maquette.lire_spec()
    origine = maquette.Chiffre("essai", "275", "275", "période", "socle", "essai", lambda: None,
                               cause=lambda: "racine réelle (essai)", origine=("valeur de la fiche", "essai.vigueur"))
    jumeau = maquette.Chiffre("essai.vigueur", "275", "275", "période", "socle", "essai", lambda: None,
                              cause=lambda: "racine réelle (jumeau)")
    x, y = maquette.evaluer(origine, lignes), maquette.evaluer(jumeau, lignes)
    assert x["verdict"] == "origine" and x["remesure"] is None
    assert x["justification"] == ("valeur de la fiche ; valeur non contrôlée, remesure à la table en vigueur, sans "
                                  "objet : racine réelle (essai) ; en vigueur : essai.vigueur")
    assert y["verdict"] == "sans objet"
    juge = maquette.juger_origines([x, y])[0]
    assert juge["verdict"] == "écart"
    assert juge["justification"].endswith(
        "chiffre en vigueur non reproduit (sans objet : racine réelle (jumeau))"), juge["justification"]
    assert "racine réelle (essai)" in juge["justification"]


# Mesures mises en cache qui lisent `BASE` à l'appel (lecture du module, 17/11/2026) : à vider quand `BASE` est
# remplacée. Les autres caches du module sont indexés par des paramètres complets (`etat_socle`, `carte_socle`,
# `lectures`) ou ne lisent pas la table (`_paragraphes`) ; `test_caches_lisant_la_table_recenses` tient la liste.
CACHES_LISANT_BASE = ("carte_offre", "carte_investissement", "carte_menages", "grille_socle", "complements_socle",
                      "marge_conjointe", "frontiere_marge", "phi_star", "zeta_critique", "zeta_bascule_c62",
                      "variantes_F", "seuils_18")
CACHES_INDEXES_PAR_LES_PARAMETRES = ("etat_socle", "carte_socle", "lectures", "_paragraphes")


def test_caches_lisant_la_table_recenses(maquette):
    """Chaque fonction mise en cache du module est classée : lit `BASE` à l'appel, ou indexée par ses paramètres."""
    caches = {nom for nom, f in vars(maquette).items() if callable(f) and hasattr(f, "cache_clear")}
    assert caches == set(CACHES_LISANT_BASE) | set(CACHES_INDEXES_PAR_LES_PARAMETRES)


def _base_remplacee(maquette, monkeypatch, **champs):
    """Remplace `BASE` de la maquette et vide, avant et après le test, chaque mesure mise en cache qui lit `BASE` à
    l'appel (`CACHES_LISANT_BASE`). Les paramètres omis des cartes (vitesses, ψ_ξ, ν_H) sont lus dans `BASE` à
    l'appel, non figés à l'import (#172) : `test_cartes_lisent_la_table_a_l_appel`."""
    caches = [getattr(maquette, nom) for nom in CACHES_LISANT_BASE]
    for c in caches:
        c.cache_clear()
    monkeypatch.setattr(maquette, "BASE", dataclasses.replace(maquette.BASE, **champs))
    yield maquette
    monkeypatch.undo()
    for c in caches:
        c.cache_clear()


@pytest.fixture
def a_nu_H_un(maquette, monkeypatch):
    """Maquette sur la table d'avant #62 et #45 (ν_H = 1, λ_w = 1 ; état E2, ϑ = 0,15) : les propriétés de la branche
    ×2 sans a_I y sont construites (à ν_H = 1,1 et λ_w = 1, cette branche sort de la région stable du régime de
    hausse ; à λ_w = 0,18, ses racines (c) sont réelles dans les deux régimes). Table d'avant #340 et #338 aussi : η_D = φ_b = 0."""
    yield from _base_remplacee(maquette, monkeypatch, nu_H=1.0, lambda_w=1.0, eta_D=0.0, phi_b=0.0)


@pytest.fixture
def a_eta_D_nul(maquette, monkeypatch):
    """Maquette à η_D = 0, épargne des ménages insensible au taux, et φ_b = 0, sans rappel de dette : table d'avant #340 (M54)
    et #338 (M53), où les propriétés
    publiées de la marge conjointe, de φ* et de l'instabilité 18 ont été construites."""
    yield from _base_remplacee(maquette, monkeypatch, eta_D=0.0, phi_b=0.0)


@pytest.fixture
def a_phi_b_nul(maquette):
    """Maquette à φ_b = 0, sans rappel de dette (#338), η_D de la table."""
    with pytest.MonkeyPatch.context() as contexte:
        yield from _base_remplacee(maquette, contexte, phi_b=0.0)


@pytest.fixture
def a_lambda_w_un(maquette, monkeypatch):
    """Maquette sur la table d'avant #45 (λ_w = 1, ν_H = 1,1 ; état E3) : les propriétés de la frontière de la marge
    conjointe et de la branche ×2 sans a_I construites au rang 6 (#62) y sont gardées."""
    yield from _base_remplacee(maquette, monkeypatch, lambda_w=1.0, eta_D=0.0, phi_b=0.0)


@pytest.fixture
def a_lambda_w_un_avant_163(maquette, monkeypatch):
    """Table d'avant #45 et #163 (λ_w = 1, ν_H = 1,1, λ_e = 0,2) : à λ_e = 2,7 (#163 sous Ball, 1994, PR #240), la
    frontière du régime de hausse à λ_w = 1 passe à 2,0424 et la branche ×2 sans a_I y devient réelle sous 1 ; la
    propriété de #62 est gardée sur la table où elle a été construite."""
    yield from _base_remplacee(maquette, monkeypatch, lambda_w=1.0, lambda_e=0.2, eta_D=0.0, phi_b=0.0)


def test_branche_x2_sans_a_I_explosive_en_hausse_avant_lambda_w(a_lambda_w_un_avant_163):
    """À ν_H = 1,1, λ_w = 1 et λ_e = 0,2 (#62, avant #45 et #163), la frontière du régime de hausse est sous 2 : la
    lecture (c) de la branche ×2 en hausse, à a_I ×0,001 et ×0,01, est une paire complexe de module > 1 ; l'écart à
    1 de la racine réelle est sans objet (None), jamais une valeur silencieuse."""
    maquette = a_lambda_w_un_avant_163
    assert maquette.BASE.nu_H == 1.1 and maquette.BASE.lambda_w == 1.0 and maquette.BASE.lambda_e == 0.2
    assert maquette.frontiere_marge("hausse") < 2.0
    for f_aI in (1e-3, 1e-2):
        l = maquette.lectures(maquette._ensemble_sans_aI(f_aI), "hausse")
        assert maquette.nature_racine(l.suivante)[0] == "complexe" and l.rayon_c > 1.0
        assert maquette.ecart_racine_reelle(f_aI) is None


def test_variantes_de_vitesse_salaires_prix_relatives_a_la_table(maquette):
    """Les variantes « toutes÷2 », « toutes×2 » et « lambda_w×2 » de la boucle salaires -- prix prennent λ_w relative
    à la table (décision du mainteneur du 17/11/2026, #45). À la table calibrée (λ_w = 0,18 ≠ 1, où relatif et absolu
    se distinguent), chacun des six rayons de `releve()` égale l'extrême sur m = 0,5 à 0,8 calculé avec
    λ_w = `BASE.lambda_w` × k (k = 0,5 ou 2) et diffère de celui calculé avec l'ancienne valeur absolue (0,5 ou 2,0)."""
    base = maquette.BASE
    assert base.lambda_w == 0.18
    autres = {"toutes÷2": {"lambda_v": base.lambda_v * 0.5, "lambda_IN": base.lambda_IN * 0.5,
                           "lambda_mu": base.lambda_mu * 0.5},
              "toutes×2": {"lambda_v": base.lambda_v * 2, "lambda_IN": base.lambda_IN * 2,
                           "lambda_mu": base.lambda_mu * 2}, "lambda_w×2": {}}
    k = {"toutes÷2": 0.5, "toutes×2": 2.0, "lambda_w×2": 2.0}
    assert tuple(autres) == VARIANTES_RELATIVES_45
    releve = {c.ident: c for c in maquette.releve()}
    for nom in VARIANTES_RELATIVES_45:
        def rayons(lambda_w, nom=nom):
            return [maquette.spectre(maquette.carte_offre(m, "regle", True, lambda_w=lambda_w, **autres[nom])).rayon
                    for m in maquette.M4]
        relatifs, absolus = rayons(base.lambda_w * k[nom]), rayons(k[nom])
        for quel, extreme in (("min", min), ("max", max)):
            publie = releve[f"salaires_prix.rayon.{nom}.{quel}"].calcul()
            assert publie == extreme(relatifs), (nom, quel)
            assert abs(publie - extreme(absolus)) > 1e-3, (nom, quel)


def test_cartes_lisent_la_table_a_l_appel(a_nu_H_un):
    """#172, point 2 : un paramètre omis d'une carte est lu dans `BASE` à l'appel, non figé à l'import. Sous `BASE`
    remplacée (ν_H = 1, λ_w = 1, `a_nu_H_un`), `carte_offre` sans `lambda_w` égale la carte à λ_w = 1 et diffère de
    celle à λ_w = 0,18 (table T1) ; `carte_menages` sans `nu_H`, de même à ν_H = 1 contre 1,1."""
    maquette = a_nu_H_un
    rayon = lambda carte: maquette.spectre(carte).rayon  # noqa: E731
    omis = rayon(maquette.carte_offre(0.8, "regle", True))
    assert omis == rayon(maquette.carte_offre(0.8, "regle", True, lambda_w=1.0))
    assert abs(omis - rayon(maquette.carte_offre(0.8, "regle", True, lambda_w=0.18))) > 1e-4
    omis = rayon(maquette.carte_menages(0.8, "hausse", "a"))
    assert omis == rayon(maquette.carte_menages(0.8, "hausse", "a", nu_H=1.0))
    assert abs(omis - rayon(maquette.carte_menages(0.8, "hausse", "a", nu_H=1.1))) > 1e-4


def test_variantes_de_vitesse_de_l_offre_relatives_a_la_table(maquette, monkeypatch):
    """#172, point 3 : les variantes de λ_v, λ_IN, λ_μ et ψ_ξ des boucles de l'offre sont × 0,5 et × 2 de la table
    lue à l'appel. À la table T1, elles égalent les anciens littéraux (1,5 et 6 ; 0,75 et 3 ; 0,6 et 2,4 ; 1), au bit ;
    sous `BASE` remplacée (λ_v = 4, λ_IN = 2), « vitesses÷2 » suit la table."""
    base = maquette.BASE
    assert maquette._vitesses_offre(0.5) == {"lambda_v": 1.5, "lambda_IN": 0.75}
    assert maquette._vitesses_offre(2.0) == {"lambda_v": 6.0, "lambda_IN": 3.0}
    assert (base.lambda_mu * 0.5, base.lambda_mu * 2, base.psi_xi * 2) == (0.6, 2.4, 1.0)
    monkeypatch.setattr(maquette, "BASE", dataclasses.replace(base, lambda_v=4.0, lambda_IN=2.0))
    assert maquette._vitesses_offre(0.5) == {"lambda_v": 2.0, "lambda_IN": 1.0}


def test_branche_x2_sans_a_I_racine_reelle_a_la_table_calibree(a_eta_D_nul):
    """À la table calibrée (λ_w = 0,18, #45), la frontière du régime de hausse est au-delà de 2 (sans passage de 1
    sur [1 ; 2,9] à λ_e = 2,7, #163 sous Ball, 1994, publiée « ≥ 2,9 (domaine de a_π) » ; 2,7965 à λ_e = 0,30 ;
    2,7831 à λ_e = 0,2 sous BC2 en log, P415 ; 2,7826 sous la forme arithmétique) : la lecture (c) de la branche ×2 sans a_I est une
    racine réelle positive sous 1 dans les deux régimes, à a_I ×0,001 et ×0,01, et son écart à 1 est mesurable
    (8,44e−6 et 8,51e−5 à λ_e = 0,30 ; 8,44e−6 et 8,52e−5 à λ_e = 0,2 ; à peu près proportionnel à a_I). À η_D = 0 ;
    sous #340, `test_marge_conjointe_sous_l_epargne_sensible_au_taux`."""
    maquette = a_eta_D_nul
    assert maquette.BASE.lambda_w == 0.18 and maquette.BASE.nu_H == 1.1
    f_h = maquette.frontiere_marge("hausse")
    assert f_h is None or f_h > 2.0
    for f_aI in (1e-3, 1e-2):
        for regime in ("hausse", "baisse"):
            l = maquette.lectures(maquette._ensemble_sans_aI(f_aI), regime)
            assert maquette.nature_racine(l.suivante)[0] == "réelle positive" and l.rayon_c < 1.0
    e3, e2 = maquette.ecart_racine_reelle(1e-3), maquette.ecart_racine_reelle(1e-2)
    assert 0 < e3 < e2 < 1e-3 and 9 < e2 / e3 < 11


def test_ecart_a_1_de_la_racine_reelle_proportionnel_a_a_I(a_nu_H_un):
    """Branche ×2 sans a_I, régime de hausse, à ν_H = 1 et λ_w = 1 (`a_nu_H_un`) : la lecture (c) est une racine
    réelle sous 1 dont l'écart à 1 est à peu près proportionnel à a_I (a_I ÷ 1000 et ÷ 100) ; en régime de baisse,
    la lecture (c) est une paire."""
    maquette = a_nu_H_un
    e3, e2 = maquette.ecart_racine_reelle(1e-3), maquette.ecart_racine_reelle(1e-2)
    assert 0 < e3 < e2 < 1e-3
    assert 9 < e2 / e3 < 11
    assert e3 == 1 - maquette.lectures(maquette._ensemble_sans_aI(), "hausse").rayon_c
    baisse = maquette.lectures(maquette._ensemble_sans_aI(), "baisse").suivante
    assert maquette.nature_racine(baisse)[0] == "complexe"
    assert maquette._mise_a_echelle(None, 6) is None


CLOTURE = {
    "N_m1": "N", "U_m1": "U", "W_m1": "W", "ve": "ve_1", "IN_vol": "IN_vol_1", "IN": "IN_1", "K_vol": "K_vol_1",
    "K": "K_1", "ti": "ti_1", "y_m1": "y", "T_F_m1": "T_F", "L": "L_1", "D_F": "D_F_1", "YD_m1": "YD",
    "D_H": "D_H_1", "i_L": "i_L_1", "i_D": "i_D_1", "E_Bk": "E_Bk_1_flux", "L_CB": "L_CB_1", "Res": "Res_1",
    "B_Bk": "B_Bk_1", "B_CB": "B_CB_1", "M_G": "M_G_1", "E_CB": "E_CB_1_flux", "r_hat": "r_hat_1",
    "pi_e": "pi_e_1", "Y_HS_m1": "Y_HS", "P_1": "P_0",
}


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
@pytest.mark.parametrize("regime", ["hausse", "baisse"])
def test_carte_du_socle_egale_un_pas(maquette, pi, regime):
    """Deux transcriptions des règles : même clôture sur l'état résolu et sur des états perturbés du régime."""
    es = maquette.es
    par = maquette.parametres_socle(pi)
    e, o = maquette.etat_socle(par)
    carte = maquette.carte_socle(par, regime)
    n = par.n_a
    assert set(carte.noms) == set(CLOTURE) | {f"P_{u}" for u in range(1, n + 2)}
    rng = np.random.default_rng(65)
    compares = 0
    for k in range(40):
        x = carte.x0 if k == 0 else carte.x0 * (1 + 1e-3 * rng.standard_normal(len(carte.x0)))
        o2 = dict(o)
        o2["registre"] = list(x[:n + 1])
        o2.update({nom: x[n + 1 + i] for i, nom in enumerate(carte.noms[n + 1:])})
        s = es.un_pas(o2, par)
        if (s["N"] == s["N_star"]) != (regime == "hausse"):
            continue  # un_pas applique T4 avec son coude : état d'un autre régime
        x1 = dict(zip(carte.noms, carte.pas(x)))
        echelle = 1e-9 * e["PIB"]
        ecart = max(abs(x1[k] - s[v]) / max(abs(s[v]), echelle) for k, v in CLOTURE.items())
        assert ecart <= 1e-12, (k, ecart)
        compares += 1
    assert compares >= 5


def test_jacobienne_redonne_la_boucle_propre_de_la_production(maquette):
    """À demande exogène (m = 0), valeurs propres 1 − λ_v/n_a et (1 − λ_IN/n_a)/(1 + g)^{1/n_a} (sec:production-conditions)."""
    carte = maquette.carte_offre(0.0)
    valeurs = sorted(abs(np.linalg.eigvals(maquette.jacobienne(carte))))
    par, n = maquette.BASE, 12
    attendues = sorted([0.0, 1 - par.lambda_v / n, (1 - par.lambda_IN / n) / (1 + par.g_pr) ** (1 / n)])
    assert np.allclose(valeurs, attendues, atol=1e-8)


def test_frontiere_refuse_un_intervalle_non_encadrant(maquette):
    with pytest.raises(ValueError):
        maquette.frontiere(lambda x: 0.5, 0.0, 1.0)


@pytest.mark.parametrize("rayon", [math.nan, math.inf])
def test_frontiere_refuse_un_rayon_non_fini_en_cours_de_bissection(maquette, rayon):
    """Un rayon non fini à un point de la bissection est refusé, jamais compté du côté instable (#280)."""
    with pytest.raises(ValueError, match="non fini au point 0.5 "):
        maquette.frontiere(lambda x: rayon if x == 0.5 else 0.5 + x, 0.0, 1.0)


def test_remesure_sans_objet_publiee(maquette, capsys):
    """Une remesure None (racine réelle, rayon ≥ 1) est publiée « sans objet », jamais convertie en nombre."""
    lignes = maquette.lire_spec()
    c = maquette.Chiffre("essai.sans_objet", "275", "275", "période", "socle", "essai", lambda: None)
    x = maquette.evaluer(c, lignes)
    assert x["remesure"] is None and x["ecart"] is None and x["verdict"] == "sans objet" and not x["reproduit"]
    assert maquette._extremes(lambda a: None if a == 2 else 1.0, (1, 2, 3), "min")() is None
    assert maquette._moins(96, None) is None
    r = maquette.calculer()
    r["releve"] = [x]
    maquette.afficher(r)
    sortie = capsys.readouterr().out
    assert "essai.sans_objet" in sortie and "sans objet" in sortie.split("essai.sans_objet")[1].splitlines()[0]
    assert "1 sans objet : essai.sans_objet" in sortie


# Grille G de la fiche du bloc banque centrale (docs/blocs/banque_centrale.md, « Grille G ») : symboles de la
# fiche et paramètres du socle. k_I de la fiche est a_I (BC2).
SYMBOLES = {"λ_v": "lambda_v", "λ_IN": "lambda_IN", "λ_w": "lambda_w", "λ_N": "lambda_N", "λ_μ": "lambda_mu",
            "λ_H": "lambda_H", "λ_ti": "lambda_ti", "λ_e": "lambda_e", "k_I": "a_I", "a_π": "a_pi", "a_U": "a_U",
            "ψ_ξ": "psi_xi", "β": "beta", "η_r": "eta_r"}
# Lignes de la liste « Grille G » dont le texte fixe la composition des branches sans liste de symboles.
LIGNES_FIXES = ("- calibration indicative ;", "- toutes les vitesses ×0,5, puis ×2 ;", "- deux régimes de l'emploi.")


def _grille_de_la_fiche():
    """Liste « Grille G » de la fiche, ligne à ligne, jusqu'à la ligne vide : (vitesses, gains, lignes fixes)."""
    texte = (RACINE / "docs" / "blocs" / "banque_centrale.md").read_text(encoding="utf-8").splitlines()
    i = texte.index("**Grille G** :") + 1
    bloc = []
    while texte[i].strip():
        bloc.append(texte[i])
        i += 1
    listes, fixes = {}, []
    for ligne in bloc:
        for debut in ("- chaque vitesse ×0,5 et ×2", "- chaque gain ×0,5 et ×2"):
            if ligne.startswith(debut):
                listes[debut] = [SYMBOLES[x.strip().rstrip(";").strip()] for x in ligne.split(":", 1)[1].split(",")]
                break
        else:
            fixes.append(ligne)
    return listes["- chaque vitesse ×0,5 et ×2"], listes["- chaque gain ×0,5 et ×2"], fixes


def test_grille_conforme_a_la_fiche(maquette):
    vitesses, gains, fixes = _grille_de_la_fiche()
    # Toute ligne de la liste est lue : une ligne qui change (« toutes les vitesses et les gains », une branche
    # ajoutée) fait échouer le test, au lieu d'une composition codée en dur.
    assert fixes == list(LIGNES_FIXES)
    champs = {f.name for f in dataclasses.fields(maquette.BASE)}
    assert list(maquette.VITESSES_GRILLE) == vitesses
    assert set(maquette.GAINS_GRILLE) | set(maquette.ABSENTS_GRILLE) == set(gains)
    assert not set(maquette.GAINS_GRILLE) & set(maquette.ABSENTS_GRILLE)
    # Un paramètre absent de la grille codée l'est du socle ; un paramètre ajouté n'est pas dans la fiche.
    assert not set(maquette.ABSENTS_GRILLE) & champs
    assert set(maquette.VITESSES_GRILLE + maquette.GAINS_GRILLE + maquette.AJOUTS_GRILLE) <= champs
    assert not set(maquette.AJOUTS_GRILLE) & set(vitesses + gains)
    branches = dict(maquette.branches_grille())
    attendues = {"calibration": ()}
    for nom in vitesses + list(maquette.GAINS_GRILLE):
        for f in (0.5, 2.0):
            attendues[f"{nom} ×{f:g}"] = ((nom, f),)
    for f in (0.5, 2.0):  # « toutes les vitesses ×0,5, puis ×2 » : la liste de la ligne des vitesses
        attendues[f"vitesses ×{f:g}"] = tuple((nom, f) for nom in vitesses)
    assert branches == attendues
    assert len(branches) == 1 + 2 * (len(vitesses) + len(gains)) + 2 - 2 * len(maquette.ABSENTS_GRILLE)
    ajoutees = dict(maquette.branches_ajoutees())
    assert ajoutees == {f"{nom} ×{f:g}": ((nom, f),) for nom in maquette.AJOUTS_GRILLE for f in (0.5, 2.0)}
    # Les mesures complémentaires (gains ensemble) n'entrent ni dans la grille ni dans le relevé.
    complements = dict(maquette.branches_complementaires())
    assert not set(complements) & (set(branches) | set(ajoutees))
    assert all(nom in maquette.GAINS_ENSEMBLE for fac in complements.values() for nom, _ in fac)
    releve = {c.ident: c for c in maquette.releve()}
    assert "socle.grille.vitesses÷2" in releve and "socle.grille.toutes÷2" not in releve


def test_verdicts_des_deux_grilles(maquette):
    """Grille G, puis G augmentée de ζ : décompte des branches, des branches stables et pire branche."""
    grille = maquette.grille_socle()
    n_G = len(maquette.branches_grille())
    assert [nom for nom, _ in grille] == [nom for nom, _ in maquette.branches_grille() + maquette.branches_ajoutees()]
    v = maquette.verdicts_grille()
    for cle, partie in (("G", grille[:n_G]), ("G + zeta", grille)):
        assert v[cle]["branches"] == len(partie)
        assert v[cle]["stables"] == sum(r < 1 for _, r in partie)
        assert (v[cle]["branche_pire"], v[cle]["pire"]) == max(partie, key=lambda x: x[1])
    releve = {c.ident: c.calcul for c in maquette.releve()}
    assert releve["socle.grille.pire"]() == v["G"]["pire"]
    # Grille synthétique : une branche instable de G, une de ζ ; le pire et le décompte suivent.
    synthetique = tuple((nom, 0.9) for nom, _ in grille)
    synthetique = ((grille[0][0], 1.5),) + synthetique[1:-1] + ((grille[-1][0], 1.2),)
    w = maquette.verdicts_grille(synthetique)
    assert (w["G"]["stables"], w["G"]["pire"], w["G"]["branche_pire"]) == (n_G - 1, 1.5, grille[0][0])
    assert (w["G + zeta"]["stables"], w["G + zeta"]["branches"]) == (len(grille) - 2, len(grille))
    # Chaque branche est la lecture (c), pire des deux régimes, de ses paramètres.
    nom, fac = maquette.branches_ajoutees()[0]
    assert dict(grille)[nom] == maquette.rayon_c(maquette.parametres_socle(0.02, facteurs=dict(fac)))


# Amas des racines nulles (décision du mainteneur du 17/11/2026, rang 6 de la calibration, #62) : les racines
# exactement nulles de J et de J_var (8 dans chacune, aux six cas) ne sont connues qu'au bruit des différences
# finies de la jacobienne (h = 1e−6) : |z| ≤ 1,10e−7 à ν_H = 1,1 (E3), où l'appariement glouton atteint 1,10e−7
# > `TOL_RACINE_MULTIPLE`, et ≤ 1,11e−7 à ν_H = 1 (E2, appariement 1,35e−8). Elles sont appariées par
# multiplicité : même nombre de racines de module ≤ `SEUIL_AMAS_NUL` dans J et J_var. Seuil 1e−5 : marge de 90
# sur le plus grand module mesuré de l'amas (1,10e−7), de 96 sous la plus petite racine non nulle (9,57e−4 à
# π̄ = 0, 2,89e−3 à 2 %, 1,05e−2 à 10 %). L'amas compte 8 racines dans J et J_var aux six cas, à E2 comme à E3.
# Toutes les autres racines sont appariées à `TOL_APPARIEMENT` ; `TOL_RACINE_MULTIPLE` (1e−7) reste réservé au
# comptage des racines en 1/Γ̄ retirées (décision du mainteneur du 01/12/2026, #243). Pire appariement à λ_e de la
# table (2,5, décision M38), h = 1e−6 : à π̄ = 0, 1,016e−7 (hausse) et 1,116e−7 (baisse), sur les paires
# 0,152 ± 0,272i et 0,116 ± 0,288i (module ≈ 0,31) ; 3,0e−8 à 2 % ; 3,0e−9 à 10 % ; marge 8,96 sous
# `TOL_APPARIEMENT` (mesures du 12/12/2026, #258 ; à λ_e = 2,7, #163 sous Ball (1994) : 9,85e−8 et 1,091e−7 à
# π̄ = 0, 2,5e−8 à 2 %, 8,3e−9 à 10 %, marge 9,17, mesures du 02/12/2026 ; à λ_e = 0,30 : 9,74e−8 et 1,015e−7 à π̄ = 0, marge 9,85 ; à
# λ_e = 0,2 : 9,60e−8 et 9,86e−8, et non 9,36e−8 et 9,78e−8 publiés le 17/11/2026, écart non expliqué). C'est du bruit des différences finies, sensible au pas (à π̄ = 0,
# baisse, λ_e = 0,30 : 2,1e−8 à `PAS_RELATIF` = 1e−5, 2,8e−6 à 1e−7 ; mesures de `macro` et de `monnaie`), J et
# J_var ayant le même spectre hors des racines retirées.
SEUIL_AMAS_NUL = 1e-5
RACINES_DE_L_AMAS_NUL = 8
# Décision du mainteneur du 01/12/2026 (#243) : 8,96 fois le pire écart mesuré (1,116e−7 à λ_e = 2,5 ; 9,17 fois
# 1,091e−7 à λ_e = 2,7), 470 fois sous la plus petite
# distance entre racines distinctes de J_var hors amas nul et hors 1/Γ̄ (4,77e−4, mesure de `monnaie`, douze cas) :
# l'appariement glouton ne peut confondre deux racines distinctes.
TOL_APPARIEMENT = 1e-6


def _retirer(brutes, variete, tol):
    """Valeurs propres brutes qui ne s'apparient à aucune valeur propre de la variété : amas des racines nulles
    apparié par multiplicité (`SEUIL_AMAS_NUL`), autres racines par appariement glouton à `tol`
    (`TOL_APPARIEMENT`)."""
    amas_brut = sum(abs(z) <= SEUIL_AMAS_NUL for z in brutes)
    amas_variete = sum(abs(z) <= SEUIL_AMAS_NUL for z in variete)
    assert amas_brut == amas_variete == RACINES_DE_L_AMAS_NUL, (amas_brut, amas_variete)
    restantes = [z for z in brutes if abs(z) > SEUIL_AMAS_NUL]
    for z in (z for z in variete if abs(z) > SEUIL_AMAS_NUL):
        i = min(range(len(restantes)), key=lambda q: abs(restantes[q] - z))
        assert abs(restantes[i] - z) <= tol, z
        restantes.pop(i)
    return restantes


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
@pytest.mark.parametrize("regime", ["hausse", "baisse"])
def test_spectre_restreint_retire_les_racines_des_identites(maquette, pi, regime):
    """Sur la variété des identités, les gradients ne portent plus de valeur propre : la restriction retire
    exactement une racine en 1/Γ̄ par identité et garde toutes les autres, racine nominale comprise. Les
    racines en 1/Γ̄ qui restent sont celles des stocks tenus en niveau (lecture (c))."""
    J, J_var, Gs, inv = maquette.jacobiennes_socle(pi, regime)
    n_id = len(maquette.IDENTITES_SOCLE)
    assert J_var.shape == (len(J) - n_id, len(J) - n_id)
    # Chaque gradient est vecteur propre à gauche de valeur propre 1/Γ̄ : la variété est invariante.
    assert np.max(np.linalg.norm(Gs @ J - Gs * inv, axis=1) / np.linalg.norm(Gs, axis=1)) <= maquette.TOL_GAUCHE
    assert maquette.TOL_GAUCHE <= 1e-8
    tol = maquette.TOL_RACINE_MULTIPLE
    retirees = _retirer(np.linalg.eigvals(J), np.linalg.eigvals(J_var), TOL_APPARIEMENT)
    assert len(retirees) == n_id and all(abs(z - inv) <= tol for z in retirees)
    s = maquette.lectures_socle(pi, regime)
    assert s.residu_gauche <= maquette.TOL_GAUCHE
    assert s.multiplicite_brute - s.multiplicite_variete == n_id
    assert s.noyau_brut == s.multiplicite_brute  # racines en 1/Γ̄ semi-simples
    # Cause déclarée : une racine en 1/Γ̄ de la variété par stock dont la ligne de la jacobienne est e_i/Γ̄.
    carte = maquette.carte_socle(maquette.parametres_socle(pi), regime)
    tenus = [nom for i, nom in enumerate(carte.noms) if np.max(np.abs(J[i] - inv * np.eye(len(J))[i])) <= 1e-8]
    assert tuple(sorted(tenus)) == s.tenus_en_niveau == maquette.TENUS_ATTENDUS
    assert s.multiplicite_variete == len(s.tenus_en_niveau)
    assert abs(s.suivante - inv) > tol and abs(s.suivante) <= s.rayon_variete
    assert s.rayon_c == abs(s.suivante) <= s.rayon_brut + tol
    assert s.residu_identites <= 1e-12


@pytest.mark.parametrize("pi", [0.0, 0.10])
def test_identites_conformes_a_etat_stationnaire(maquette, pi):
    """Contenu de `IDENTITES_SOCLE` : sur des états perturbés (E^CB ≠ 0 compris), le gradient appliqué aux postes
    de clôture d'`etat_stationnaire.un_pas` vaut E_1_stock − E_1_flux tels que `un_pas` les définit."""
    es = maquette.es
    par = maquette.parametres_socle(pi)
    _, o = maquette.etat_socle(par)
    carte = maquette.carte_socle(par, "hausse")
    n = par.n_a
    G = maquette.gradients_identites(carte)
    noms = [nom for nom, _ in maquette.IDENTITES_SOCLE]
    capitaux = {"bilan de la banque centrale": "E_CB", "bilan des banques": "E_Bk"}
    assert sorted(noms) == sorted(capitaux)
    rng = np.random.default_rng(65)
    i_res, i_LCB = carte.noms.index("Res"), carte.noms.index("L_CB")
    regimes_B7 = set()
    for k in range(10):
        x = carte.x0 + 1e-3 * carte.echelle * rng.standard_normal(len(carte.x0))
        # Deux côtés de B7, une perturbation d'un PIB : refinancement au-delà des réserves (Res_1 = 0,
        # L^CB_1 > 0), puis réserves au-delà du refinancement (L^CB_1 = 0, Res_1 > 0).
        if k % 2:
            x[i_res] = 2 * x[i_LCB] + carte.echelle[i_res]
        else:
            x[i_res], x[i_LCB] = 0.0, x[i_LCB] + carte.echelle[i_LCB]
        o2 = dict(o)
        o2["registre"] = list(x[:n + 1])
        o2.update({nom: x[n + 1 + i] for i, nom in enumerate(carte.noms[n + 1:])})
        s = es.un_pas(o2, par)
        regimes_B7.add(s["Res_1"] > 0)
        cloture = np.array([s[CLOTURE[nom]] if nom in CLOTURE else 0.0 for nom in carte.noms])
        for ligne, nom in enumerate(noms):
            k = capitaux[nom]
            attendu = s[f"{k}_1_stock"] - s[f"{k}_1_flux"]
            assert abs(attendu) > 1e-6 * o["L"]  # l'état perturbé viole l'identité : le test discrimine
            assert abs(G[ligne] @ cloture - attendu) <= 1e-12 * o["L"], (nom, G[ligne] @ cloture, attendu)
    assert regimes_B7 == {False, True}  # chaque coefficient est sollicité : Res_1 > 0 et L^CB_1 > 0 sont vus


def test_code_de_sortie_depend_des_controles(maquette, monkeypatch, capsys):
    """`main` rend 2 dès qu'un contrôle de `controles_tenus` échoue : variété (≤ TOL_GAUCHE), coudes, racines."""
    r = maquette.calculer()
    assert maquette.controles_tenus(r) == []
    for cle, valeur in (("residu_gauche", 10 * maquette.TOL_GAUCHE), ("residu_gauche_variantes", 1.0),
                        ("coude", 10 * maquette.TOL_COUDE), ("coude_variantes", 1.0)):
        r2 = dict(r, controles=dict(r["controles"], **{cle: valeur}))
        assert maquette.controles_tenus(r2), cle
        monkeypatch.setattr(maquette, "calculer", lambda r2=r2: r2)
        assert maquette.main([]) == 2, cle
    lect = {pi: dict(reg) for pi, reg in r["lectures_socle"].items()}
    lect["0"] = dict(lect["0"], hausse=dict(lect["0"]["hausse"], tenus_en_niveau=["E_CB"]))
    assert maquette.controles_tenus(dict(r, lectures_socle=lect))
    # Une racine en 1/Γ̄ de plus que les stocks tenus attendus, stocks tenus inchangés.
    lect = {pi: dict(reg) for pi, reg in r["lectures_socle"].items()}
    lect["0"] = dict(lect["0"], hausse=dict(lect["0"]["hausse"], multiplicite_variete=3))
    assert maquette.controles_tenus(dict(r, lectures_socle=lect))
    # Stocks tenus hors des six cas du socle (grille, compléments, φ, marge, variantes de F).
    r2 = dict(r, controles=dict(r["controles"], tenus_hors_attendus=["grille beta ×2 hausse"]))
    assert maquette.controles_tenus(r2)
    monkeypatch.setattr(maquette, "calculer", lambda r2=r2: r2)
    assert maquette.main([]) == 2
    r2 = dict(r, racines_nominales=dict(r["racines_nominales"], variete_cas_controles=1e-3))
    assert maquette.controles_tenus(r2)
    monkeypatch.setattr(maquette, "calculer", lambda: r)
    assert maquette.main([]) == 0
    capsys.readouterr()


def test_stocks_tenus_et_racine_nominale_sur_chaque_carte_publiee(maquette, monkeypatch):
    """Les contrôles des stocks tenus en niveau et de la racine nominale portent sur chaque carte du socle dont
    une lecture (c) est publiée : six cas, grille augmentée, compléments, table φ et φ*, marge, variantes de F, seuils de
    l'instabilité 18 (#280)."""
    cas = maquette.cas_controles()
    branches = maquette.branches_grille() + maquette.branches_ajoutees() + maquette.branches_complementaires()
    grille = maquette.branches_grille() + maquette.branches_ajoutees()
    # Marge : frontière des deux régimes, frontière du régime de hausse (chacune si elle existe : sans passage de 1
    # sur `BORNES_MARGE`, aucune carte), ×2, ×2 avec a_I ×0,001 et ×0,01 ;
    # grille G augmentée aussi à π̄ = 0 et 10 % (pires branches publiées) ; φ = 0 à ζ = 2 et 20 (π̄ = 2 et 10 %) et à
    # ζ_c, ζ = 2 et ζ de la table (π̄ = 0), cités par la fiche de calibration et par C62 (#116) ; ζ_c n'existe plus avec le
    # rappel de dette (#338), ni sa carte.
    zetas = 6 + (maquette.zeta_critique(0.0) is not None)
    frontieres = sum(f is not None for f in (maquette.marge_conjointe()["facteur"], maquette.frontiere_marge("hausse")))
    # φ* : une carte par régime là où il existe ; à 2 %, plus de passage de 1 depuis #340.
    phi_etoiles = sum(maquette.phi_star(pi) is not None for pi in (0.02, 0.10))
    assert phi_etoiles == 1
    attendu = (6 + 2 * len(branches) + 2 * 2 * len(maquette.PHI_TABLE) + 2 * phi_etoiles + 2 * (3 + frontieres) + 2 * zetas
               + 2 * 2 * len(grille) + len(maquette.variantes_F()) + len(maquette.SEUILS_18))
    assert len(cas) == attendu
    assert cas[-len(maquette.SEUILS_18):] == maquette.cas_seuils_18()
    variantes = {(v["configuration"], v["lambda_ti"], v["taux"], v["B6"], v["financement"], v["regime"])
                 for v in maquette.variantes_F()}
    assert variantes <= {(e.split()[1], par.lambda_ti, t, B6, f, r) for e, par, r, t, f, B6 in cas
                         if e.startswith("variante")}
    n, hors, nominale = maquette.tenus_et_nominales()
    assert (n, hors) == (len(cas), []) and 0 < nominale <= maquette.TOL_RACINE_NOMINALE
    # Le contrôle discrimine : attendu faux, chaque carte est signalée.
    monkeypatch.setattr(maquette, "TENUS_ATTENDUS", ("E_CB",))
    assert len(maquette.tenus_et_nominales()[1]) == len(cas)
    # Une racine en 1/Γ̄ de plus, stocks tenus attendus : chaque carte est signalée aussi.
    monkeypatch.undo()
    lectures = maquette.lectures
    monkeypatch.setattr(maquette, "lectures", lambda *a: dataclasses.replace(lectures(*a), multiplicite_variete=3))
    assert len(maquette.tenus_et_nominales()[1]) == len(cas)


def test_combinaison_levier_pK_et_depots_ventes(maquette):
    """La combinaison (fiche 6, § 3.N, première ligne) porte les deux écritures : état et carte."""
    combinaison, levier = maquette.LEVIER_PK_DEPOTS_VENTES, "levier_pK.p_hat.ouverture"
    assert maquette.ecritures_financement(combinaison) == (levier, True)
    assert maquette.ecritures_financement(levier) == (levier, False)
    assert maquette.ecritures_financement("depots_ventes") == (None, True)
    assert maquette.ecritures_financement("F") == (None, False)
    with pytest.raises(ValueError):
        maquette.ecritures_financement("inconnu")
    for par in (maquette.parametres_socle(0.02), maquette.parametres_fiche(0.02)):
        etat = maquette.parametres_etat(par, combinaison)
        assert etat.lv == maquette.parametres_etat(par, levier).lv != par.lv
        assert etat.nu_F == maquette.parametres_etat(par, "depots_ventes").nu_F != par.nu_F
        J = maquette.jacobienne(maquette.carte_socle(par, "hausse", "exogene", combinaison, "verse"))
        for seule in (levier, "depots_ventes"):
            J_seule = maquette.jacobienne(maquette.carte_socle(par, "hausse", "exogene", seule, "verse"))
            assert np.max(np.abs(J - J_seule)) > 1e-3


def test_controle_avant_arriere_detecte_un_coude(maquette):
    """Une carte à coude au point fixe (|x|) donne un écart d'ordre 1 ; une carte lisse, d'ordre h."""
    lisse = maquette._carte([("x", 1.0, 1.0, False, 1.0)], lambda x: [1.0 + 0.5 * (x[0] - 1) ** 2], False)
    coude = maquette._carte([("x", 1.0, 1.0, False, 1.0)], lambda x: [1.0 + abs(x[0] - 1)], False)
    assert maquette.ecart_avant_arriere(lisse) <= 10 * maquette.PAS_RELATIF
    assert maquette.ecart_avant_arriere(coude) > maquette.TOL_COUDE


def test_couverture_phi(a_eta_D_nul):
    """φ* est la frontière de la lecture (c) entre φ = 0 (pays joué) et φ = 1 (règle de référence) ; elle
    monte avec l'inflation ; le doublement est ln 2/ln du rayon à φ = 0. À η_D = 0 et φ_b = 0 ; sous #340 et #338, test suivant."""
    maquette = a_eta_D_nul
    phis = {}
    for pi in (0.02, 0.10):
        bas, haut = maquette.rayon_phi(pi, 0.0), maquette.rayon_phi(pi, 1.0)
        assert bas > 1 > haut
        f = phis[pi] = maquette.phi_star(pi)
        assert 0 < f < 1
        assert maquette.rayon_phi(pi, f - 1e-6) > 1 > maquette.rayon_phi(pi, f + 1e-6)
        assert maquette.doublement(bas) == pytest.approx(math.log(2) / math.log(bas), rel=1e-15)
        # L'état résolu ne dépend pas de φ : seule la règle E4 change.
        e0 = maquette.etat_socle(maquette.parametres_socle(pi))[0]
        e1 = maquette.etat_socle(maquette.replace(maquette.parametres_socle(pi), phi=0.0))[0]
        assert e0["D_H"] == e1["D_H"] and e0["T_cou"] == e1["T_cou"] == 0.0
    assert phis[0.10] > phis[0.02]
    assert maquette.doublement(0.999) is None


def test_couverture_phi_sous_l_epargne_sensible_au_taux(maquette):
    """#340 et #338 : l'épargne, puis le rappel de dette, amortissent la boucle de la dette. À π* = 2 %, le pays joué (φ = 0) passe
    sous 1 : φ* n'existe plus, ni temps de doublement ; à 10 %, il reste explosif, φ* et le rayon reculent, et davantage avec le
    rappel. Témoin à η_D = 0 et φ_b = 0 : test précédent."""
    sans = maquette.replace(maquette.parametres_socle(0.10), phi=0.0, phi_b=0.0)
    rayon = maquette.rayon_phi(0.02, 0.0)
    assert 0.998 < rayon < 0.9995 and maquette.phi_star(0.02) is None and maquette.doublement(rayon) is None
    assert 1 < maquette.rayon_phi(0.10, 0.0) < 1.002 < maquette.rayon_c(sans)
    f = maquette.phi_star(0.10)
    assert 0.2 < f < 0.3 and maquette.rayon_phi(0.10, f - 1e-6) > 1 > maquette.rayon_phi(0.10, f + 1e-6)


def test_marge_conjointe_au_dela_de_2_a_la_table_calibree(a_eta_D_nul):
    """À la table calibrée (λ_w = 0,18, #45), la lecture (c) de l'ensemble (β, a_π, η_r) reste sous 1 sur [1 ; 2]
    (0,99726 à ×1, 0,99718 à ×2 à λ_e = 0,30, #163 ; 0,99749 et 0,99718 à λ_e = 0,2 sous BC2 en log, P415). Elle
    passait 1 à 2,7965 à λ_e = 0,30 (2,7831 à λ_e = 0,2 ; 2,7826 sous la forme arithmétique) ; à λ_e = 2,7 (#163
    sous Ball, 1994, PR #240), aucun des deux régimes ne passe 1 sur `BORNES_MARGE` = [1 ; 2,9] (décisions du
    mainteneur du 17/11/2026 et du 01/12/2026, #231 : à 3, a_π = 1,5 est hors domaine) : la marge est sans objet,
    publiée « ≥ 2,9 (domaine de a_π) » (amendement prospectif C5), sans erreur, avec sa cause mesurée. Une marge
    chiffrée reste égale à la frontière du régime de hausse. Les racines (c) à ×2 sont réelles positives sous 1,
    sans période. À η_D = 0 ; sous #340, `test_marge_conjointe_sous_l_epargne_sensible_au_taux`."""
    maquette = a_eta_D_nul
    m = maquette.marge_conjointe()
    assert maquette.BORNES_MARGE == (1.0, 2.9)
    assert maquette.rayon_c(maquette._ensemble(1.0)) < 1 and maquette.rayon_c(maquette._ensemble(2.0)) < 1
    f, f_h = m["facteur"], maquette.frontiere_marge("hausse")
    c = {c.ident: c for c in maquette.releve()}["socle.marge_conjointe.facteur"]
    evalue = maquette.evaluer(c, maquette.lire_spec())
    if f is None:
        assert maquette.rayon_c(maquette._ensemble(maquette.BORNES_MARGE[1])) < 1
        assert evalue["verdict"] == "sans objet" and maquette.MARGE_SANS_PASSAGE in evalue["justification"]
        assert maquette.MARGE_SANS_PASSAGE == "≥ 2,9 (domaine de a_π)"
    else:
        assert f_h is not None and round(f, 4) == round(f_h, 4)
    for x in m["x2"].values():
        assert x["nature"] == "réelle positive" and x["periode"] is None and x["rayon"] < 1
    assert max(x["rayon"] for x in m["x2"].values()) == maquette.rayon_c(maquette._ensemble(2.0))


def test_marge_conjointe_sous_l_epargne_sensible_au_taux(maquette):
    """#340 (`monnaie`, `macro`) : la boucle taux, épargne, dépense, prix fait passer 1 à un cycle court. Facteur commun
    de β, a_π et η_r : 1,91 en régime de hausse, 2,04 en baisse avec le rappel de dette (#338 ; 1,90 et 2,03 sans lui), la
    marge étant celle du pire régime ; à ×2, racine complexe de 18 à 20 tours, au-dessus de 1 en hausse seulement. a_π seul : frontière en hausse entre 1,385 et 1,39
    aux trois cibles (1,38 et 1,385 sans rappel), dans le domaine déclaré a_π < 1,5. Le moteur encadre les mêmes frontières
    (`tests/invariants/test_stabilite_lineaire.py`). Témoins à η_D = 0 : aucun passage. Mutation : H4 sans e^{−η_D x}."""
    m = maquette.marge_conjointe()
    assert (maquette.publication_marge("hausse"), maquette.publication_marge("baisse")) == ("1,9055", "2,0379")
    assert m["facteur"] == pytest.approx(maquette.frontiere_marge("hausse"), abs=1e-12)
    for regime, instable in (("hausse", True), ("baisse", False)):
        x = m["x2"][regime]
        assert x["nature"] == "complexe" and 18 < x["periode"] < 20 and (x["rayon"] > 1) == instable, regime

    def frontiere_a_pi(pi, eta_D):
        def rayon(facteur):
            par = dataclasses.replace(maquette.parametres_socle(pi, facteurs={"a_pi": facteur}), eta_D=eta_D)
            return maquette.lectures(par, "hausse").rayon_c
        return maquette.frontiere_ou_aucune(rayon, 1.0, 2.9)

    a_pi = [maquette.BASE.a_pi * frontiere_a_pi(pi, maquette.BASE.eta_D) for pi in (0.0, 0.02, 0.10)]
    assert [round(x, 3) for x in a_pi] == [1.386, 1.39, 1.39]
    assert [frontiere_a_pi(pi, 0.0) for pi in (0.0, 0.02, 0.10)] == [None] * 3


def test_frontiere_ou_aucune(maquette):
    """`frontiere_ou_aucune` : la frontière de `frontiere` si le rayon passe 1 sur l'intervalle ; sans objet (None)
    si le rayon, fini, est sous 1 aux deux bornes et aux points intérieurs (stable sur l'intervalle) ; erreur
    explicite s'il est au-dessus de 1 aux deux bornes et à chaque échantillon intérieur (instable aux deux bornes) ;
    un rayon non fini ou égal à 1 aux bornes reste refusé (intervalle non encadrant), jamais converti en « sans
    objet »."""
    assert maquette.frontiere_ou_aucune(lambda x: 0.5 + x, 0.0, 1.0) == pytest.approx(0.5, abs=1e-12)
    assert maquette.frontiere_ou_aucune(lambda x: 0.5, 0.0, 1.0) is None
    with pytest.raises(ValueError, match="instable aux deux bornes et aux 9 points intérieurs"):
        maquette.frontiere_ou_aucune(lambda x: 1.5, 0.0, 1.0)
    for rayon in (math.nan, math.inf, 1.0):
        with pytest.raises(ValueError, match="non encadrant"):
            maquette.frontiere_ou_aucune(lambda x, rayon=rayon: rayon, 0.0, 1.0)


def test_frontiere_ou_aucune_echantillonne_l_interieur(maquette):
    """#172, point 5 : sous deux bornes stables, une frontière double intérieure (rayon 0,9 + 0,3 sin πx, au-dessus de
    1 de x ≈ 0,36 à 0,64) est refusée, jamais publiée « sans objet » ; entre deux bornes de côtés opposés, trois
    passages (1 − 0,3 cos(3πx + 0,1)) sont refusés ; sous deux bornes instables, un creux stable intérieur
    (1,1 − 0,3 sin πx, sous 1 de x ≈ 0,11 à 0,89) est refusé pour ses deux passages, et non comme « instable aux deux
    bornes » ; un rayon intérieur non fini est refusé ; le pas d'échantillonnage
    est le dixième de l'intervalle (`ECHANTILLONS_INTERIEURS` = 9) et chaque rayon est évalué une fois par point."""
    assert maquette.ECHANTILLONS_INTERIEURS == 9
    with pytest.raises(ValueError, match="2 passages de 1"):
        maquette.frontiere_ou_aucune(lambda x: 0.9 + 0.3 * math.sin(math.pi * x), 0.0, 1.0)
    with pytest.raises(ValueError, match="3 passages de 1"):
        maquette.frontiere_ou_aucune(lambda x: 1 - 0.3 * math.cos(3 * math.pi * x + 0.1), 0.0, 1.0)
    with pytest.raises(ValueError, match="2 passages de 1"):
        maquette.frontiere_ou_aucune(lambda x: 1.1 - 0.3 * math.sin(math.pi * x), 0.0, 1.0)
    with pytest.raises(ValueError, match="non fini au point intérieur"):
        maquette.frontiere_ou_aucune(lambda x: math.nan if 0.4 < x < 0.6 else 0.5, 0.0, 1.0)
    appels = []
    assert maquette.frontiere_ou_aucune(lambda x: appels.append(x) or 0.5, 0.3, 1.0) is None
    assert len(appels) == 11 and appels[:2] == [0.3, 1.0]
    assert all(b - a == pytest.approx(0.07, abs=1e-15) for a, b in zip(sorted(appels), sorted(appels)[1:]))


def test_frontieres_publiees_refusent_un_passage_multiple(maquette, monkeypatch):
    """#331 : chaque frontière du relevé et de `cas_partiels` lit les points intérieurs de son intervalle. Un rayon à
    trois passages, que deux bornes encadrent, est refusé et jamais publié ; un rayon partout sous 1 est « sans
    objet », avec sa cause (mutation : `frontiere`, qui ne lit que les bornes, à l'un des appels)."""
    def triple(bas, haut):
        return lambda x: 1 - 0.3 * math.cos(3 * math.pi * (x - bas) / (haut - bas) + 0.1)

    caches = (maquette.phi_star, maquette.zeta_critique, maquette.zeta_bascule_c62)
    psi = {"prix.frontiere_psi": maquette.BORNES_PSI, "prix.frontiere_psi.vitesses×2": maquette.BORNES_PSI_VITESSES_2}
    zeta = {"c62.zeta_c.pi0.phi0": maquette.BORNES_ZETA, "fiches.socle.zeta_c.pi0.phi0": maquette.BORNES_ZETA,
            "c62.zeta_bascule.pi0.02": maquette.BORNES_ZETA_C62}
    phi = {c.ident: (0.0, 1.0) for c in maquette.releve() if c.ident.startswith("finances.phi_star.")}
    lti = {c.ident: maquette.BORNES_LAMBDA_TI for c in maquette.releve()
           if c.ident.startswith("investissement.frontiere_lambda_ti.")}
    assert len(lti) == 5 and phi
    lignes, fiches = maquette.lire_spec(), maquette.lire_fiches()
    try:
        for ident, bornes in (psi | zeta | phi | lti).items():
            for rayon in (triple(*bornes), lambda x: 0.9):
                for cache in caches:
                    cache.cache_clear()
                monkeypatch.setattr(maquette, "rayon_psi", lambda r=rayon, **_: r)
                monkeypatch.setattr(maquette, "rayon_lambda_ti", lambda m, ans, r=rayon: r)
                monkeypatch.setattr(maquette, "rayon_phi", lambda pi, x, r=rayon: r(x))
                monkeypatch.setattr(maquette, "rayon_phi_zeta", lambda pi, phi, x, r=rayon: r(x))
                monkeypatch.setattr(maquette, "rayon_zeta_c62", rayon)
                (c,) = [c for c in maquette.releve() if c.ident == ident]
                if rayon(bornes[1]) > 1:
                    assert rayon(bornes[0]) < 1
                    with pytest.raises(ValueError, match="3 passages de 1"):
                        c.calcul()
                else:
                    x = maquette.evaluer(c, lignes, fiches)
                    assert x["verdict"] == "sans objet" and "rayon sous 1 aux 11 points" in x["justification"], ident
                    assert maquette.cas_partiels()  # frontière sans objet : aucune carte, aucune erreur
        for bornes, nom, valeur in ((maquette.BORNES_PSI, "rayon_psi", lambda **_: triple(*maquette.BORNES_PSI)),
                                    (maquette.BORNES_LAMBDA_TI, "rayon_lambda_ti",
                                     lambda m, ans: triple(*maquette.BORNES_LAMBDA_TI))):
            monkeypatch.setattr(maquette, nom, valeur)
            with pytest.raises(ValueError, match="3 passages de 1"):
                maquette.cas_partiels()
            monkeypatch.setattr(maquette, nom, lambda *a, **k: lambda x: 0.9)
    finally:
        monkeypatch.undo()
        for cache in caches:
            cache.cache_clear()


def test_marge_conjointe_est_une_frontiere(a_lambda_w_un):
    """À λ_w = 1 (`a_lambda_w_un`, avant #45), la frontière de la marge conjointe est dans `BORNES_MARGE` ; la
    bissection sur `BORNES_MARGE` = [1 ; 2,9] la rend égale, à 1e−12 près, à celle sur [1 ; 2], intervalle d'avant le
    17/11/2026."""
    maquette = a_lambda_w_un
    m = maquette.marge_conjointe()
    f = m["facteur"]
    sur_1_2 = maquette.frontiere(lambda x: maquette.rayon_c(maquette._ensemble(x)), 1.0, 2.0)
    # 1,7542 à λ_e = 2,5 (M38, #257) ; 1,7444 à λ_e = 2,7 (#163 sous Ball, 1994) ; 1,7110 à λ_e = 0,30 ; 1,7015 à
    # λ_e = 0,2 ; 1,7013 sous BC2 arithmétique
    assert abs(f - sur_1_2) <= 1e-12 and round(f, 4) == 1.7542
    base, ens = maquette.parametres_socle(0.02), maquette._ensemble(1.5)
    modifies = {c.name for c in dataclasses.fields(base) if getattr(base, c.name) != getattr(ens, c.name)}
    assert modifies == set(maquette.GAINS_ENSEMBLE) == {"beta", "a_pi", "eta_r"}
    assert all(getattr(ens, nom) == 1.5 * getattr(base, nom) for nom in modifies)
    assert maquette.BORNES_MARGE[0] < f < maquette.BORNES_MARGE[1]
    assert maquette.rayon_c(maquette._ensemble(f - 1e-6)) < 1 < maquette.rayon_c(maquette._ensemble(f + 1e-6))
    assert max(x["rayon"] for x in m["x2"].values()) == maquette.rayon_c(maquette._ensemble(2.0))


def test_frontiere_de_la_marge_en_regime_de_hausse(maquette):
    """La frontière du régime de hausse, si elle existe, sépare la lecture (c) de ce régime de part et d'autre de 1,
    et n'est pas en deçà de la frontière du pire des deux régimes ; recherchée sur `BORNES_MARGE` = [1 ; 2,9] ([1 ; 3]
    par décision du mainteneur du 17/11/2026, borne haute 2,9 le 01/12/2026, #231 ; #130 : à ϑ = 0,15 et ν_H = 1 elle
    dépasse 2 ; à ν_H = 1,1, #62, elle revient à 1,9693 ; à λ_w = 0,18, #45, elle vaut 2,7826, et 2,7831 sous BC2 en
    log, P415 ; 2,7965 à λ_e = 0,30, #163). À λ_e = 2,7 (#163 sous Ball, 1994, PR #240), le régime de hausse reste
    sous 1 sur tout l'intervalle : frontière sans objet, publiée « ≥ 2,9 (domaine de a_π) » comme celle du régime de
    baisse et la marge du pire des deux régimes (un seul libellé, constat m-b d'`audit`, 02/12/2026)."""
    f_h = maquette.frontiere_marge("hausse")
    assert maquette.BORNES_MARGE == (1.0, 2.9) and not hasattr(maquette, "BORNES_MARGE_HAUSSE")  # une seule (#172)
    rayon = lambda f: maquette.lectures(maquette._ensemble(f), "hausse").rayon_c  # noqa: E731
    if f_h is None:
        assert maquette.publication_marge("hausse") == maquette.MARGE_SANS_PASSAGE
        assert rayon(maquette.BORNES_MARGE[1]) < 1 and maquette.marge_conjointe()["facteur"] is None
        return
    assert maquette.BORNES_MARGE[0] < f_h < maquette.BORNES_MARGE[1]
    assert maquette.publication_marge("hausse") == f"{f_h:.4f}".replace(".", ",")
    assert rayon(f_h - 1e-6) < 1 < rayon(f_h + 1e-6)
    assert f_h >= maquette.marge_conjointe()["facteur"]


def test_frontiere_de_la_marge_en_regime_de_baisse_publiee_au_dela_du_domaine(a_eta_D_nul):
    """Décision du mainteneur du 01/12/2026 (#163, rang 4) : à λ_e = 0,30, la lecture (c) du régime de baisse reste
    sous 1 sur `BORNES_MARGE` = [1 ; 2,9] (0,99961 à 2,9 ; frontière 2,8904 à λ_e = 0,2) ; sa frontière est publiée
    sans passage (`MARGE_SANS_PASSAGE`, « ≥ 2,9 (domaine de a_π) », libellé unique depuis le 02/12/2026, constat m-b
    d'`audit` ; « ≥ 2,9 » auparavant), sans erreur et sans élargir l'intervalle (a_π ×3 = 1,5 est hors domaine).
    À η_D = 0."""
    maquette = a_eta_D_nul
    assert maquette.BORNES_MARGE == (1.0, 2.9)
    assert maquette.frontiere_marge("baisse") is None
    assert maquette.publication_marge("baisse") == maquette.MARGE_SANS_PASSAGE == "≥ 2,9 (domaine de a_π)"
    rayon = lambda f: maquette.lectures(maquette._ensemble(f), "baisse").rayon_c  # noqa: E731
    assert rayon(maquette.BORNES_MARGE[1]) < 1


def test_parametres_du_socle_refuses_hors_domaine(maquette):
    """Décision du mainteneur du 01/12/2026 (#231) : `parametres_socle` refuse un paramètre hors domaine comme le
    moteur (`HorsDomaine`, jamais d'écrêtage) ; a_π ×3 = 1,5 sort de 0 < a_π < 1,5, d'où la borne haute 2,9 de
    `BORNES_MARGE`, où l'ensemble (β, a_π, η_r) reste dans le domaine. La lecture (c) y était au-dessus de 1
    jusqu'à λ_e = 0,30 ; à λ_e = 2,7 (#163 sous Ball, 1994), elle est sous 1 (marge « ≥ 2,9 (domaine de a_π) »,
    amendement C5) : son côté est lu par `test_marge_conjointe_au_dela_de_2_a_la_table_calibree`."""
    with pytest.raises(maquette.es.HorsDomaine, match="a_pi = 1.5"):
        maquette.parametres_socle(0.02, facteurs={"a_pi": 3.0})
    with pytest.raises(maquette.es.HorsDomaine, match="a_pi"):
        maquette._ensemble(3.0)
    assert maquette._ensemble(maquette.BORNES_MARGE[1]).a_pi == 0.5 * 2.9 < 1.5


def test_variantes_en_zeta_controlees_apres_remplacement(a_phi_b_nul, monkeypatch):
    """#234, point 5 : `rayon_phi_zeta` (donc `zeta_critique`) et `zeta_bascule_c62` contrôlent chaque jeu
    construit par `replace` (`es.controler_domaine`) : ζ > 20 (borne haute P139) ou φ hors de {0 ; 1} est refusé
    (`HorsDomaine`), jamais lu. Sans rappel de dette : avec lui (#338), la bascule n'existe plus et la bissection n'a pas lieu."""
    maquette = a_phi_b_nul
    with pytest.raises(maquette.es.HorsDomaine, match="zeta"):
        maquette.rayon_phi_zeta(0.0, 0.0, 20.5)
    with pytest.raises(maquette.es.HorsDomaine, match="phi = 0.5"):
        maquette.rayon_phi_zeta(0.0, 0.5, 4.0)
    # Bissection de C62 : un point hors domaine que la bissection évaluerait est refusé, non lu.
    maquette.zeta_bascule_c62.cache_clear()
    monkeypatch.setattr(maquette, "frontiere", lambda rayon_de, bas, haut: rayon_de(haut + 0.5))
    try:
        with pytest.raises(maquette.es.HorsDomaine, match="zeta"):
            maquette.zeta_bascule_c62()
    finally:
        monkeypatch.undo()
        maquette.zeta_bascule_c62.cache_clear()


def test_paire_sous_la_racine_reelle_a_a_I_reduit(a_nu_H_un):
    """À ν_H = 1 (`a_nu_H_un` ; la frontière du régime de hausse y est au-delà de 2), à a_I ×0,001, la lecture (c)
    en hausse est une racine réelle, sous laquelle se trouve la paire complexe relevée à côté."""
    maquette = a_nu_H_un
    par = maquette._ensemble_sans_aI()
    assert par == maquette.parametres_socle(0.02, facteurs={"beta": 2.0, "a_pi": 2.0, "eta_r": 2.0, "a_I": 1e-3})
    z = maquette.lectures(par, "hausse").suivante
    assert maquette.nature_racine(z)[0] == "réelle positive"
    J_var = maquette.jacobiennes_carte(maquette.carte_socle(par, "hausse"), par)[1]
    assert maquette.module_paire(np.linalg.eigvals(J_var)) < abs(z)


@pytest.mark.parametrize("rayon", [math.nan, math.inf, 1.0])
def test_frontiere_marge_refuse_un_rayon_non_fini_ou_egal_a_un(maquette, monkeypatch, rayon):
    """Un rayon non fini ou égal à 1 aux bornes est refusé par `frontiere` (intervalle non encadrant), jamais
    converti en frontière."""
    monkeypatch.setattr(maquette, "lectures", lambda *a: SimpleNamespace(rayon_c=rayon))
    maquette.frontiere_marge.cache_clear()
    try:
        with pytest.raises(ValueError, match="non encadrant"):
            maquette.frontiere_marge("hausse")
    finally:
        monkeypatch.undo()
        maquette.frontiere_marge.cache_clear()


def test_module_paire_sans_paire_est_sans_objet(maquette):
    """Un spectre sans paire complexe rend « sans objet » (None), sans lever d'erreur ni perdre le relevé."""
    assert maquette.module_paire(np.array([0.5 + 0j, 0.9 + 0j])) is None
    assert maquette.module_paire(np.array([0.99, 0.9 + 0.1j, 0.9 - 0.1j])) == abs(0.9 + 0.1j)
    c = maquette.Chiffre("essai.paire", "0,9993", "0,9993", "racine", "socle", "essai",
                         lambda: maquette.module_paire(np.array([0.5 + 0j])))
    assert maquette.evaluer(c, maquette.lire_spec())["verdict"] == "sans objet"


def test_point_fixe_controle_sur_chaque_carte_publiee(maquette, monkeypatch):
    """Le résidu du point fixe est contrôlé sur chaque carte de `cas_controles`, dont celles de la grille aux
    trois π̄, de la marge conjointe (frontières, ×2, a_I ×0,001), et entre dans le code de sortie."""
    etiquettes = [e for e, *_ in maquette.cas_controles()]
    f_h = maquette.frontiere_marge("hausse")
    assert {"marge ×2, a_I ×0,001", "marge ×2, a_I ×0,01", "grille zeta ×0.5, π̄ = 0",
            "grille eta_r ×2, π̄ = 0.1"} | ({f"marge ×{f_h:g}"} if f_h is not None else set()) <= set(etiquettes)
    r = maquette.calculer()
    assert r["residus"]["cas_controles"] == maquette.residu_cas_controles() <= maquette.TOL_POINT_FIXE
    # Chaque carte compte : un résidu sur la seule carte a_I ×0,001 remonte au contrôle.
    visee = maquette.carte_socle(maquette._ensemble_sans_aI(), "hausse", "regle", "F", "regle")
    residu = maquette.residu_point_fixe
    monkeypatch.setattr(maquette, "residu_point_fixe", lambda c: 1.0 if c is visee else residu(c))
    assert maquette.residu_cas_controles() == 1.0
    monkeypatch.undo()
    r2 = dict(r, residus=dict(r["residus"], cas_controles=1.0))
    assert maquette.controles_tenus(r2)


CARTES_PARTIELLES = {"offre": "carte_offre", "investissement": "carte_investissement", "menages": "carte_menages"}


def _cle_partielle(maquette, nom, positionnels, nommes):
    """Cas d'une carte partielle, arguments complets (valeurs par défaut comprises) : deux écritures du même appel
    donnent la même clé."""
    lie = inspect.signature(getattr(maquette, CARTES_PARTIELLES[nom])).bind(*positionnels, **nommes)
    lie.apply_defaults()
    return nom, tuple(lie.arguments.items())


def test_point_fixe_controle_sur_chaque_carte_partielle_publiee(maquette, monkeypatch, capsys):
    """#116 : le résidu du point fixe des maquettes `offre`, `investissement` et `menages` est contrôlé sur chaque
    carte dont un chiffre du relevé est publié, et sur elles seules (`cas_partiels`) : cartes appelées par le calcul
    ou la cause de chaque chiffre, hors des points d'une recherche de frontière (échantillon et bissection), dont
    seule la carte à la frontière trouvée compte. Un résidu sur une seule de ces cartes remonte au contrôle et donne le code de sortie 2."""
    vues, en_bissection = set(), [False]

    def espion(nom):
        carte = getattr(maquette, CARTES_PARTIELLES[nom])

        def appel(*positionnels, **nommes):
            if not en_bissection[0]:
                vues.add(_cle_partielle(maquette, nom, positionnels, nommes))
            return carte(*positionnels, **nommes)
        appel.__signature__ = inspect.signature(carte)
        return appel

    frontiere_ou_aucune = maquette.frontiere_ou_aucune

    def frontiere_espionnee(rayon_de, bas, haut):
        en_bissection[0] = True
        try:
            x = frontiere_ou_aucune(rayon_de, bas, haut)
        finally:
            en_bissection[0] = False
        if x is not None:
            rayon_de(x)  # carte à la frontière publiée
        return x

    for nom in CARTES_PARTIELLES:
        monkeypatch.setattr(maquette, CARTES_PARTIELLES[nom], espion(nom))
    monkeypatch.setattr(maquette, "frontiere_ou_aucune", frontiere_espionnee)
    lignes, fiches = maquette.lire_spec(), maquette.lire_fiches()
    for c in maquette.releve():
        maquette.evaluer(c, lignes, fiches)
    monkeypatch.undo()
    cas = maquette.cas_partiels()
    assert {nom for nom, _, _ in cas} == set(maquette.MAQUETTES_PARTIELLES) == set(CARTES_PARTIELLES)
    assert vues == {_cle_partielle(maquette, *x) for x in cas}
    # Le résidu publié par maquette partielle est celui de `cas_partiels`, sous la tolérance.
    r = maquette.calculer()
    residus = maquette.residus_cas_partiels()
    assert {k: r["residus"][k] for k in residus} == residus and max(residus.values()) <= maquette.TOL_POINT_FIXE
    # Chaque carte compte : un résidu sur la seule carte n_a = 4 des ménages remonte au contrôle et au code de sortie.
    visee = maquette.carte_menages(0.8, "hausse", "a", n_a=4)
    residu = maquette.residu_point_fixe
    monkeypatch.setattr(maquette, "residu_point_fixe", lambda c: 1.0 if c is visee else residu(c))
    assert maquette.residus_cas_partiels() == dict(residus, menages=1.0)
    # Un résidu non fini sur la dernière carte des ménages se propage (un `max` natif le masquerait).
    assert cas[-1] == ("menages", (0.8, "hausse", "a"), {"n_a": 4})
    monkeypatch.setattr(maquette, "residu_point_fixe", lambda c: math.nan if c is visee else residu(c))
    assert math.isnan(maquette.residus_cas_partiels()["menages"])
    monkeypatch.undo()
    r2 = dict(r, residus=dict(r["residus"], menages=1.0))
    assert maquette.controles_tenus(r2)
    # Un résidu non fini est hors tolérance, où qu'il soit dans la liste.
    assert maquette.controles_tenus(dict(r, residus=dict(r["residus"], menages=math.nan)))
    monkeypatch.setattr(maquette, "calculer", lambda: r2)
    assert maquette.main([]) == 2
    monkeypatch.undo()
    capsys.readouterr()


def test_chaque_ligne_de_fiche_citant_la_maquette_relevee_ou_hors_releve(maquette):
    """#116 : chaque ligne de fiche qui nomme la maquette (outil, issue #65 ou « maquette conjointe », lecture (a) du
    critère) ou qui porte ses chiffres sans la nommer (`LIGNES_SANS_NOM`), avec un nombre décimal hors valeur barrée,
    est relevée (`LIGNES_FICHES`, chaque nombre couvert ou exclu : `test_releve_couvre_chaque_chiffre_recense`) ou
    déclarée hors relevé avec son motif et ses nombres figés (`FICHES_HORS_RELEVE`) ; aucune déclaration n'est
    périmée ni double ; un identifiant cité par un motif est au relevé. L'annotation qui cite 1,9921 est classée."""
    fiches = maquette.lire_toutes_fiches()
    citant = set(maquette.lignes_citant_la_maquette(fiches))
    sans_nom = maquette.lignes_sans_nom(fiches)
    relevees = set(maquette.lignes_fiches(fiches))
    hors = maquette.lignes_hors_releve(fiches)
    # Une ligne sans nom n'est pas trouvée par la règle (sinon sa mention est inutile) et porte un nombre décimal.
    assert sans_nom and not set(sans_nom) & citant
    assert all(re.search(r"\d+,\d+", maquette.sans_barres_md(fiches[f][i - 1])) for f, i in sans_nom)
    citant |= set(sans_nom)
    assert citant and len(set(hors)) == len(hors) == len(maquette.FICHES_HORS_RELEVE)
    assert citant - relevees - set(hors) == set()
    assert set(hors) <= citant and not relevees & set(hors)
    idents = [c.ident for c in maquette.releve()]
    for ((fichier, _), (motif, nombres)), (_, i) in zip(maquette.FICHES_HORS_RELEVE.items(), hors):
        assert motif.strip(), fichier
        # Nombres figés : une ligne modifiée (nombre ajouté, retiré ou barré) se réexamine.
        assert nombres == tuple(re.findall(r"\d+,\d+", maquette.sans_barres_md(fiches[fichier][i - 1]))), (fichier, i)
        for nom in re.findall(r"`([a-z0-9_]+\.[^`]+)`", motif):
            assert fnmatch.filter(idents, nom), (fichier, i, nom)
    exemple = {(f, i) for f, i in citant if "1,9921" in fiches[f][i - 1]}
    assert exemple and exemple <= set(hors)
    # Le classement porte sur toutes les fiches de docs/blocs, y compris hors des fichiers de `LIGNES_FICHES`.
    assert {f for f, _ in hors} - {f for f, _ in maquette.LIGNES_FICHES}


def test_ligne_ne_portant_que_des_nombres_barres_non_selectionnee(maquette):
    """Une ligne qui nomme la maquette mais ne porte que des nombres barrés (`~~0,286~~`) n'est pas sélectionnée : la
    recherche du nombre se fait sur la ligne sans valeurs barrées, non sur la ligne brute."""
    fiches = {"docs/blocs/essai.md": ["maquette conjointe : ~~0,286~~ et ~~0,632~~",
                                      "maquette conjointe : ~~0,286~~ puis 0,282",
                                      "maquette conjointe, sans nombre décimal",
                                      "autre ligne : 0,5"]}
    assert maquette.lignes_citant_la_maquette(fiches) == [("docs/blocs/essai.md", 2)]


def test_valeurs_barrees_des_fiches_ni_recensees_ni_cherchees(maquette):
    """Une valeur barrée d'une fiche (`~~…~~`, Markdown) sort du recensement et de la recherche des motifs, comme
    `\\barre{…}` dans la spécification ; un `~~` non refermé est refusé."""
    s = maquette.sans_barres_md
    ligne = "vaut ~~0,286~~ et ~~0,632~~ ; 0,282"
    propre = s(ligne)
    assert len(propre) == len(ligne) and "0,282" in propre
    assert not any(x in propre for x in ("0,286", "0,632", "~~"))
    assert s("sans barre, 0,5") == "sans barre, 0,5"
    with pytest.raises(ValueError):
        s("ouvert ~~0,1 et rien")
    # Fiche 9, annotation du 30/11/2026 : 0,286 et 0,632 (forme (A)), puis 0,282 et 0,620 (λ_e = 0,2, avant la
    # calibration de #163), puis 0,270 et 0,615 (λ_e = 0,30), puis 0,244 et 0,604 (avant #340), n'y sont écrits que
    # barrés ; 0,483 en vigueur, à 10 % seulement.
    fiches = maquette.lire_fiches()
    recenses = {(f, n) for f, _, n in maquette.recenser_fiches(fiches)}
    fiche9 = "docs/blocs/finances_publiques.md"
    en_vigueur = {(fiche9, c.publie) for c in maquette.releve() if c.ident.startswith("finances.phi_star.") and fiche9 in c.ou}
    assert en_vigueur and en_vigueur <= recenses
    assert not {(fiche9, "0,286"), (fiche9, "0,632"), (fiche9, "0,282"), (fiche9, "0,620"), (fiche9, "0,270"),
                (fiche9, "0,615"), (fiche9, "0,244"), (fiche9, "0,604")} & recenses
    assert maquette.lignes_du_motif_fiches(fiches, "0,286", (fiche9,)) == []


def test_exclusions_localisees_ecrites_une_fois_hors_barre(maquette):
    """#237 (Q7) : chaque exclusion localisée (`EXCLUS_LIGNES`) désigne une ligne relevée de sa fiche, trouvée une seule
    fois, où son nombre est écrit une seule fois hors valeur barrée ; elle ne double pas une exclusion par
    (fichier, nombre) d'`EXCLUS`, et son motif est écrit."""
    fiches = maquette.lire_fiches()
    relevees = set(maquette.lignes_fiches(fiches))
    assert maquette.EXCLUS_LIGNES
    for (fichier, debut, nombre), motif in maquette.EXCLUS_LIGNES.items():
        assert motif.strip() and (fichier, nombre) not in maquette.EXCLUS
        trouve = [i for i, l in enumerate(fiches[fichier], 1) if l.startswith(debut)]
        assert len(trouve) == 1 and (fichier, trouve[0]) in relevees, (fichier, debut, trouve)
        ecrits = re.findall(r"(?<![\d,])" + re.escape(nombre) + r"(?!\d)",
                            maquette.sans_barres_md(fiches[fichier][trouve[0] - 1]))
        assert len(ecrits) == 1, (fichier, trouve[0], nombre)


EXCLU_LOCALISE = "0,604"  # frontière en h de la calibration indicative, seul nombre d'`EXCLUS_LIGNES`


def _fiches_a_phi_star_pose(maquette, phi_star):
    """Fiches relevées, en mémoire, où φ* à 10 % est écrit `phi_star` dans l'annotation du 30/11/2026 de la fiche de
    calibration ; rend aussi les numéros (base 1) de cette ligne et de celle du constat de #168. Le cas de #237, φ* égal
    au nombre exclu sur la ligne du constat, se pose ainsi quelle que soit la valeur publiée de φ*."""
    cal = "docs/blocs/calibration.md"
    assert [n for *_, n in maquette.EXCLUS_LIGNES] == [EXCLU_LOCALISE]
    (publie,) = [c.publie for c in maquette.releve() if c.ident == "finances.phi_star.pi0.1"]
    fiches = {f: list(l) for f, l in maquette.lire_fiches().items()}
    annotation = [i for i, l in enumerate(fiches[cal]) if l.startswith("> *Annotation du 30/11/2026 (#131, P415")]
    constat = [i + 1 for i, l in enumerate(fiches[cal])
               if l.startswith("> **Constat** (`docs/blocs/calibration.md`, § 6.6 et § 7.8 ;")]
    assert len(annotation) == len(constat) == 1 and publie in maquette.sans_barres_md(fiches[cal][annotation[0]])
    fiches[cal][annotation[0]] = fiches[cal][annotation[0]].replace(publie, phi_star)
    return fiches, annotation[0] + 1, constat[0]


def test_exclusion_localisee_ne_couvre_pas_un_chiffre_releve(maquette):
    """#237 (Q7) : 0,604 de la ligne du constat de #168 (frontière en h de la calibration indicative) ne se lit pas
    comme φ* à 10 % (`finances.phi_star.pi0.1`), même si φ* prend cette valeur : φ* retiré de l'annotation qui le
    publie, la recherche du motif ne renvoie aucune ligne de la fiche de calibration."""
    cal = "docs/blocs/calibration.md"
    fiches, _, _ = _fiches_a_phi_star_pose(maquette, "0,6xx")
    assert maquette.lignes_du_motif_fiches(fiches, EXCLU_LOCALISE, (cal,)) == []
    # Témoin : φ* écrit 0,604 se lit dans l'annotation, et seulement là dans cette fiche.
    fiches, annotation, _ = _fiches_a_phi_star_pose(maquette, EXCLU_LOCALISE)
    assert maquette.lignes_du_motif_fiches(fiches, EXCLU_LOCALISE, (cal,)) == [f"calibration.md:{annotation}"]


def test_exclusion_localisee_hors_des_manquants(maquette):
    """#237 (Q7) : si φ* à 10 %, écrit 0,604, était relevé 0,603, l'occurrence de 0,604 sur la ligne du constat de #168 ne serait pas
    parmi les nombres recensés manquants (exclusion localisée), alors que celle de l'annotation, non exclue, le
    serait (témoin)."""
    cal = "docs/blocs/calibration.md"
    releve = [dataclasses.replace(c, publie="0,603") if c.ident == "finances.phi_star.pi0.1" else c
              for c in maquette.releve()]
    assert any(c.publie == "0,603" for c in releve)
    couverts = {(label, c.publie.replace("{,}", ",")) for c in releve for label in c.ou}
    fiches, annotation, constat = _fiches_a_phi_star_pose(maquette, EXCLU_LOCALISE)
    manquants = [x for x in maquette.recenser_fiches(fiches)
                 if (x[0], x[2]) not in couverts and (x[0], x[2]) not in maquette.EXCLUS]
    assert (cal, constat, EXCLU_LOCALISE) not in manquants
    assert (cal, annotation, EXCLU_LOCALISE) in manquants


def _ligne_de(carte, nom):
    return carte.noms.index(nom)


def test_variantes_de_F_methode(maquette):
    """Seconde écriture des variantes de F : point stationnaire propre, règle effectivement changée, taux tenu
    (lignes nulles), branches de B6 et contrôle des coudes."""
    par = maquette.parametres_socle(0.02)
    J_F = maquette.jacobienne(maquette.carte_socle(par, "hausse"))
    for financement in maquette.FINANCEMENTS:
        etat = maquette.parametres_etat(par, financement)
        carte = maquette.carte_socle(par, "hausse", "regle", financement)
        assert maquette.residu_point_fixe(carte) <= maquette.TOL_POINT_FIXE
        if financement == "F":
            assert etat == par and np.array_equal(maquette.jacobienne(carte), J_F)
            continue
        assert etat != par
        assert np.max(np.abs(maquette.jacobienne(carte) - J_F)) > 1e-3  # la variante change la carte
        # Le point fixe de la variante n'est pas celui de F : l'état de F n'est pas stationnaire sous la variante.
        decalee = dataclasses.replace(carte, x0=maquette.carte_socle(par, "hausse").x0)
        assert maquette.residu_point_fixe(decalee) > 1e3 * maquette.TOL_POINT_FIXE
    for taux, figes in (("exogene", ("i_L", "i_D", "r_hat")), ("exogene_ancre", ("i_L", "i_D", "r_hat", "pi_e"))):
        carte = maquette.carte_socle(par, "hausse", taux)
        J = maquette.jacobienne(carte)
        assert all(np.max(np.abs(J[_ligne_de(carte, nom)])) == 0.0 for nom in figes)
        libres = set(("i_L", "i_D", "r_hat", "pi_e")) - set(figes)
        assert all(np.max(np.abs(J[_ligne_de(carte, nom)])) > 0 for nom in libres)
    # Au socle (ϑ > 0), le plancher de B6 est inactif : la règle écrite et la branche « verse » coïncident.
    assert np.array_equal(maquette.jacobienne(maquette.carte_socle(par, "hausse", B6="verse")), J_F)
    # Dans « fiche », B6 est à son coude : la règle écrite le franchit, chaque branche non.
    fiche = maquette.parametres_fiche(0.02)
    e = maquette.etat_socle(fiche)[0]
    assert e["E_Bk"] == 0.0 and e["Pi_Bk"] == 0.0 and abs(e["i_L"] - 0.03) < 1e-15 and abs(e["i_D"] - 0.03) < 1e-15
    assert maquette.ecart_avant_arriere(maquette.carte_socle(fiche, "hausse", B6="regle")) > maquette.TOL_COUDE
    for B6 in maquette.B6_CONFIGURATION["fiche"]:
        assert maquette.ecart_avant_arriere(maquette.carte_socle(fiche, "hausse", B6=B6)) <= maquette.TOL_COUDE
    with pytest.raises(ValueError):
        maquette.carte_socle(par, "hausse", "regle", "inconnu")


def test_variantes_de_F_publiees(maquette):
    """Chaque combinaison déclarée est publiée une fois, avec un point fixe tenu et une nature cohérente."""
    v = maquette.variantes_F()
    cles = [(x["configuration"], x["lambda_ti"], x["taux"], x["B6"], x["financement"], x["regime"]) for x in v]
    assert len(cles) == len(set(cles))
    attendu = sum(len(maquette.LAMBDA_TI_F) * len(maquette.TAUX_SOCLE) * len(b6) * len(maquette.FINANCEMENTS) * 2
                  for b6 in maquette.B6_CONFIGURATION.values())
    assert len(v) == attendu
    for x in v:
        assert x["residu"] <= maquette.TOL_POINT_FIXE and x["coude"] <= maquette.TOL_COUDE
        z = complex(*x["racine"])
        assert x["rayon"] == abs(z)
        assert (x["nature"], x["periode"]) == maquette.nature_racine(z)
    assert maquette.nature_racine(complex(-1.5, 0.0)) == ("réelle négative", 2.0)
    assert maquette.nature_racine(complex(0.5, 0.0)) == ("réelle positive", None)


# Instabilité 18 (#280 ; P617 amendée par P636) : liste fermée des critères de `macro` du 23/12/2026 (parties A et B),
# relevée depuis `calculs_18` ; valeurs publiées et verdicts : `test_ensemble_des_ecarts_fige`.
PARAGRAPHES_18 = (("tab:instabilites", "18 & "), ("sec:ecartees", r"\textbf{Levier visé sur le capital au prix courant}"))
ANNOTATION_18 = ("docs/blocs/investissement.md", "  *Annotation du 23/12/2026 (#280, P617, P636 ;")


def _chiffres_18(maquette):
    """Chiffres en vigueur de l'instabilité 18 au relevé, sans les valeurs d'origine."""
    return [c for c in maquette.releve() if c.ident.startswith("instabilite18.") and c.origine is None]


def _places_18(maquette, lignes, fiches):
    """Numéro (base 1) des deux paragraphes de l'instabilité 18 et de l'annotation de la fiche, par label ou fichier."""
    places = dict(zip(maquette.PARAGRAPHES, maquette.lignes_paragraphes(lignes)))
    places |= dict(zip(maquette.LIGNES_FICHES, maquette.lignes_fiches(fiches)))
    return dict(places[cle] for cle in PARAGRAPHES_18 + (ANNOTATION_18,))


def test_instabilite_18_relevee_en_entier(maquette):
    """Les 24 calculs de `calculs_18` sont tous au relevé, chacun sous son identifiant et avec sa valeur ; chaque nombre
    recensé de la ligne 18, du paragraphe du levier et de l'annotation de la fiche est couvert par un chiffre de
    l'instabilité 18 ou exclu, jamais par un chiffre d'un autre paragraphe du même label (ligne 17, couverture)."""
    calculs, chiffres = maquette.calculs_18(), _chiffres_18(maquette)
    assert len(calculs) == 24
    assert {c.ident: c.calcul() for c in chiffres} == {f"instabilite18.{i}": f() for i, f in calculs.items()}
    lignes, fiches = maquette.lire_spec(), maquette.lire_fiches()
    couverts = {(label, c.publie) for c in maquette.releve() if c.ident.startswith("instabilite18.") for label in c.ou}
    places = set(_places_18(maquette, lignes, fiches).items())
    nombres = {(label, n) for label, num, n in maquette.recenser(lignes) + maquette.recenser_fiches(fiches)
               if (label, num) in places}
    assert {label for label, _ in nombres} == {label for label, _ in places}
    assert nombres - couverts - set(maquette.EXCLUS) == set()


def test_instabilite_18_chiffre_altere_dans_le_texte_detecte(maquette):
    """Sur une copie en mémoire, chaque chiffre de l'instabilité 18 altéré d'une unité de sa dernière décimale dans un
    des textes qui le citent n'y est plus trouvé, même si le nombre altéré est un autre chiffre publié (0,9992 en 0,9993) :
    `test_chaque_chiffre_releve_a_sa_ligne` échouerait.

    Limites du relevé, qui cherche un nombre ou une plage dans un paragraphe sans lire la phrase qui l'entoure : ne sont
    pas détectés (i) l'échange de deux plages publiées dans un même paragraphe (0,9969 à 0,9992 et 0,9993 à 1,0004),
    chacune y restant écrite ; (ii) une valeur barrée remise en vigueur si elle égale un chiffre publié du paragraphe :
    « 0,9980 publié dans la fiche », barré dans `sec:ecartees`, égal à la borne haute du levier au socle."""
    lignes, fiches = maquette.lire_spec(), maquette.lire_fiches()
    places = _places_18(maquette, lignes, fiches)
    essais = 0
    for c in _chiffres_18(maquette):
        entier = str(int(c.publie.replace(",", "")) + 1).zfill(len(c.publie.replace(",", "")))
        altere = entier[0] + "," + entier[1:] if "," in c.publie else entier
        for ou in c.ou:
            spec, md = list(lignes), {f: list(l) for f, l in fiches.items()}
            texte = md[ou] if ou in md else spec
            ligne = texte[places[ou] - 1]
            texte[places[ou] - 1] = re.sub(r"(?<![\d,])" + re.escape(c.publie) + r"(?!\d)", altere, ligne)
            assert texte[places[ou] - 1] != ligne, (c.ident, ou)
            if ou in md:
                assert maquette.lignes_du_motif_fiches(fiches, c.motif, (ou,))  # témoin
                assert maquette.lignes_du_motif_fiches(md, c.motif, (ou,)) == [], (c.ident, ou)
            else:
                assert maquette.lignes_du_motif(lignes, c.motif, (ou,))  # témoin
                assert maquette.lignes_du_motif(spec, c.motif, (ou,)) == [], (c.ident, ou)
            essais += 1
    assert essais == sum(len(c.ou) for c in _chiffres_18(maquette)) > 24


def test_instabilite_18_sous_l_epargne_sensible_au_taux(maquette):
    """#340 : l'épargne sensible au taux réduit l'instabilité 18 sans la supprimer. Sous la règle de taux, le levier de
    la fiche ne passe plus 1 et l'absence des deux fuites (τ_H = 0, ϑ = 0) ne suffit plus à l'explosion ; à taux
    exogène, elle suffit encore, et l'une des deux fuites stabilise. F reste stable, les dépôts oscillants. Témoins à
    η_D = 0 : deux tests suivants."""
    v, leviers = maquette.variantes_F(), set(maquette.LEVIERS_PK)
    assert max(x["rayon"] for x in v if x["configuration"] == "fiche" and x["taux"] == "regle"
               and x["financement"] in leviers) < 1
    assert {x["nature"] for x in v if "depots_ventes" in x["financement"]} == {"réelle négative"}
    assert max(x["rayon"] for x in v if x["configuration"] == "socle" and x["financement"] == "F") < 1
    socle = maquette.parametres_socle(0.02)

    def pire(taux, **fuites):
        return max(maquette.lectures(dataclasses.replace(socle, lambda_ti=socle.lambda_ti * f, **fuites), regime, taux,
                                     levier).rayon_c
                   for f in maquette.LAMBDA_TI_F for levier in leviers for regime in ("hausse", "baisse"))
    assert pire("exogene", tau_H=0.0, vartheta=0.0) > 1 > pire("regle", tau_H=0.0, vartheta=0.0)
    assert pire("exogene", tau_H=0.0) < 1 and pire("exogene", vartheta=0.0) < 1


def test_instabilite_18_proprietes_du_levier_et_des_depots(a_eta_D_nul):
    """Affirmations sans décimale du texte (critère 3 de `macro`) : écart du levier à F au socle, passage de 1 sous la
    règle de taux dans la fiche, dépôts oscillants, F stable sur les plages des seuils ; levier au socle : racine
    dominante de même nature que celle de F à taux exogène, stable jusqu'à λ_w = 1 si π^e est tenue à la cible. À
    η_D = 0."""
    maquette = a_eta_D_nul
    v, leviers = maquette.variantes_F(), set(maquette.LEVIERS_PK)
    cle = lambda x: (x["lambda_ti"], x["taux"], x["regime"])  # noqa: E731
    F = {cle(x): x["rayon"] for x in v if x["configuration"] == "socle" and x["financement"] == "F"}
    ecarts = [x["rayon"] - F[cle(x)] for x in v if x["configuration"] == "socle" and x["financement"] in leviers]
    assert len(ecarts) == 48 and max(map(abs, ecarts)) < 6e-4
    explosifs = {(x["regime"], x["lambda_ti"]) for x in v if x["configuration"] == "fiche" and x["taux"] == "regle"
                 and x["financement"] in leviers and x["rayon"] > 1}
    assert explosifs == {("baisse", 2 * maquette.BASE.lambda_ti)}
    assert {x["nature"] for x in v if "depots_ventes" in x["financement"]} == {"réelle négative"}
    exogene = [x for x in v if x["configuration"] == "socle" and x["taux"] == "exogene"]
    natures_F = {cle(x): x["nature"] for x in exogene if x["financement"] == "F"}
    natures = [(cle(x), x["nature"]) for x in exogene if x["financement"] in leviers]
    assert len(natures) == 16 and all(nature == natures_F[k] for k, nature in natures)
    for lambda_w in (0.6, 1.0):
        for f_ti in maquette.LAMBDA_TI_F:
            par = maquette.parametres_18("lambda_w", lambda_w, f_ti)
            for levier in leviers:
                for regime in ("hausse", "baisse"):
                    assert maquette.lectures(par, regime, "exogene_ancre", levier).rayon_c < 1, (lambda_w, f_ti, levier)
    for nom, (bas, haut) in maquette.INTERVALLES_18.items():
        for x in [bas] + maquette._points_interieurs(bas, haut) + [haut]:
            for f_ti in maquette.LAMBDA_TI_F:
                par = maquette.parametres_18(nom, x, f_ti)
                for taux in maquette.TAUX_SOCLE:
                    for regime in ("hausse", "baisse"):
                        assert maquette.lectures(par, regime, taux).rayon_c < 1, (nom, x, f_ti, taux, regime)


def test_instabilite_18_chacune_des_deux_fuites_suffit(a_eta_D_nul):
    """Critère 4 de `macro` : au socle, sans impôt des ménages (τ_H = 0) ni fonds propres retenus (ϑ = 0), le levier est
    explosif à taux exogène et sous la règle ; l'une des deux fuites rétablie, il est stable ; si π^e est
    tenue à la cible, il l'est sans aucune des deux (table T1). ϑ = 0 est hors du domaine
    de la spécification : exploration assumée, comme `parametres_fiche`, B6 hors de son coude (contrôlé). À η_D = 0."""
    maquette = a_eta_D_nul
    socle = maquette.parametres_socle(0.02)

    def pire(taux, **fuites):
        rayons = []
        for f_ti in maquette.LAMBDA_TI_F:
            par = dataclasses.replace(socle, lambda_ti=socle.lambda_ti * f_ti, **fuites)
            for levier in maquette.LEVIERS_PK:
                for regime in ("hausse", "baisse"):
                    carte = maquette.carte_socle(par, regime, taux, levier)
                    assert maquette.residu_point_fixe(carte) <= maquette.TOL_POINT_FIXE
                    assert maquette.ecart_avant_arriere(carte) <= maquette.TOL_COUDE
                    rayons.append(maquette.lectures(par, regime, taux, levier).rayon_c)
        return max(rayons)
    for taux in ("exogene", "regle"):
        assert pire(taux, tau_H=0.0, vartheta=0.0) > 1, taux
        assert pire(taux, vartheta=0.0) < 1, taux  # τ_H seul
        assert pire(taux, tau_H=0.0) < 1, taux  # ϑ seul
    assert pire("exogene_ancre", tau_H=0.0, vartheta=0.0) < 1


def test_instabilite_18_hors_domaine_refuse(maquette):
    """`parametres_18` refuse un paramètre hors domaine (`controler_domaine`). P636 : à ν_H = 0,6 an, chaque paramètre
    est admis, mais l'état stationnaire du levier n'a plus de dette (B < 0 avant P748, B = 0 depuis) ; la maquette, sans borne du
    rachat, le refuse (`etat_endette`). Chiffres de l'annotation de la fiche (`EXCLUS`) : la dette s'éteint sous 0,754 an (refus à
    0,753), et le
    rayon reste au plus 0,99887 aux 11 points de [0,754 ; 1,1], λ_ti de base et ×2, trois taux, deux régimes."""
    for nom in maquette.INTERVALLES_18:
        with pytest.raises(maquette.es.HorsDomaine, match=nom):
            maquette.parametres_18(nom, 0.0, 1.0)
    rayon = lambda nu_H: maquette.lectures(  # noqa: E731
        maquette.parametres_18("nu_H", nu_H, 1.0), "hausse", "exogene", maquette.LEVIER_18).rayon_c
    with pytest.raises(maquette.es.HorsDomaine, match="dette brute"):
        rayon(0.6)
    with pytest.raises(maquette.es.HorsDomaine, match="dette brute"):
        rayon(0.753)
    assert maquette.BASE.nu_H == 1.1
    for nu_H in [0.754] + maquette._points_interieurs(0.754, 1.1) + [1.1]:  # dans le domaine : le levier y est stable
        for f_ti in maquette.LAMBDA_TI_F:
            par = maquette.parametres_18("nu_H", nu_H, f_ti)
            for taux in maquette.TAUX_SOCLE:
                for regime in ("hausse", "baisse"):
                    assert maquette.lectures(par, regime, taux, maquette.LEVIER_18).rayon_c <= 0.99887, (nu_H, taux)


def test_instabilite_18_seuils(maquette):
    """Les configurations de `SEUILS_18` atteignent les bornes des plages : λ_w sous la règle et à taux exogène, λ_H à
    taux exogène seul, λ_ti de base et ×2, deux régimes. Chaque passage de 1 est unique sur l'intervalle
    (`frontiere_ou_aucune`), du côté annoncé (explosif au-dessus en λ_w, au-dessous en λ_H), et les cartes aux seuils
    tiennent les contrôles de `cas_controles`. Sous la règle de taux, aucun seuil en λ_H en régime de hausse depuis #340 : le
    levier est stable sur tout l'intervalle ; en baisse, le rappel de dette (#338) en rend un, au bord de l'intervalle, sous le
    plus petit seuil à taux exogène."""
    for nom, regles in (("lambda_w", ("regle", "exogene")), ("lambda_H", ("exogene",))):
        bas, haut = maquette.INTERVALLES_18[nom]
        seuils = {}
        for taux in regles:
            for f_ti in maquette.LAMBDA_TI_F:
                for regime in ("hausse", "baisse"):
                    rayon = lambda x: maquette.lectures(  # noqa: E731
                        maquette.parametres_18(nom, x, f_ti), regime, taux, maquette.LEVIER_18).rayon_c
                    assert (rayon(bas) < 1 < rayon(haut)) if nom == "lambda_w" else (rayon(bas) > 1 > rayon(haut))
                    seuils[nom, taux, f_ti, regime] = maquette.frontiere_ou_aucune(rayon, bas, haut)
        for quel, extreme in (("min", min), ("max", max)):
            ident = f"seuil.{nom}.{quel}"
            assert extreme(seuils, key=seuils.get) == maquette.SEUILS_18[ident]
            # Bissection courte du script contre bissection complète : au plus son demi-intervalle final.
            assert abs(maquette.seuils_18()[ident] - extreme(seuils.values())) <= \
                0.5 * (haut - bas) / 2 ** maquette.ITERATIONS_SEUIL_18 + 1e-9
    for f_ti in maquette.LAMBDA_TI_F:
        assert maquette.seuil_18("lambda_H", "regle", f_ti, "hausse") is None
        assert maquette.rayon_18("lambda_H", "regle", f_ti, "hausse")(maquette.INTERVALLES_18["lambda_H"][0]) < 1
        assert 0.10 < maquette.seuil_18("lambda_H", "regle", f_ti, "baisse") < 0.11 < maquette.seuils_18()["seuil.lambda_H.min"]
    cas = maquette.cas_seuils_18()
    assert len(cas) == len(maquette.SEUILS_18)
    for etiquette, par, regime, taux, financement, B6 in cas:
        x, carte = (f(par, regime, taux, financement, B6) for f in (maquette.lectures, maquette.carte_socle))
        assert x.tenus_en_niveau == maquette.TENUS_ATTENDUS, etiquette
        assert x.multiplicite_variete == len(maquette.TENUS_ATTENDUS), etiquette
        assert x.ecart_nominal <= maquette.TOL_RACINE_NOMINALE and x.residu_gauche <= maquette.TOL_GAUCHE, etiquette
        assert maquette.residu_point_fixe(carte) <= maquette.TOL_POINT_FIXE, etiquette
        assert maquette.ecart_avant_arriere(carte) <= maquette.TOL_COUDE, etiquette


@pytest.mark.parametrize("champs, absents, cote", [
    ({"lambda_e": 1.0, "eta_D": 0.0, "phi_b": 0.0}, {"seuil.lambda_w.min", "seuil.lambda_w.max"}, "rayon sous 1 aux 11 points"),
    ({"lambda_w": 1.0}, {"seuil.lambda_H.min", "seuil.lambda_H.max"}, "rayon au-dessus de 1 aux 11 points"),
    ({"lambda_w": 0.69}, {"seuil.lambda_H.max"}, "rayon au-dessus de 1 aux 11 points")])
def test_instabilite_18_seuil_disparu_sans_objet(maquette, monkeypatch, champs, absents, cote):
    """Une recalibration qui fait disparaître un seuil, stable ou instable sur tout l'intervalle, n'interrompt pas la
    maquette : le seul chiffre concerné est « sans objet », avec sa cause mesurée, et sa carte sort de `cas_seuils_18`.
    À λ_w = 0,69, une seule borne de la plage en λ_H disparaît : l'autre garde sa mesure."""
    lignes, fiches = maquette.lire_spec(), maquette.lire_fiches()
    with contextlib.contextmanager(_base_remplacee)(maquette, monkeypatch, **champs):
        chiffres = {c.ident.removeprefix("instabilite18."): c for c in maquette.releve()}
        for ident in maquette.SEUILS_18:
            x = maquette.evaluer(chiffres[ident], lignes, fiches)
            assert (x["verdict"] == "sans objet") == (x["remesure"] is None) == (ident in absents), (ident, x)
            assert ident not in absents or cote in x["justification"], x["justification"]
        assert [e for e, *_ in maquette.cas_seuils_18()] == [
            f"instabilité 18, {i}" for i in maquette.SEUILS_18 if i not in absents]


def test_instabilite_18_seuil_passage_double_refuse(maquette, monkeypatch):
    """Deux bornes du même côté de 1 avec un passage à l'intérieur : erreur explicite, jamais « sans objet »."""
    for signe in (1, -1):
        monkeypatch.setattr(maquette, "rayon_18", lambda *a, signe=signe: lambda x: 1 + signe * (abs(x - 0.6) - 0.1))
        with pytest.raises(ValueError, match="non encadrant"):
            maquette.seuil_18("lambda_w", "regle", 1.0, "hausse")


def test_juger_origines(maquette):
    """`juger_origines` (#168) : une valeur d'origine garde son verdict si le chiffre en vigueur nommé est relevé,
    reproduit, de même nature et de même remesure ; sinon elle passe en « écart », justification à l'appui. L'écart
    d'une valeur d'origine est affiché « — » (le JSON garde sa valeur numérique)."""
    def x(ident, verdict, remesure=0.95, nature="rayon", en_vigueur=None):
        return {"ident": ident, "verdict": verdict, "remesure": remesure, "nature": nature, "ecart": -0.09,
                "reproduit": verdict == "reproduit", "en_vigueur": en_vigueur, "justification": "valeur d'origine",
                "publie": "1,0415", "lignes": [], "lignes_fiches": [], "reperes": []}
    origine = x("o", "origine", en_vigueur="v")
    assert maquette.juger_origines([origine, x("v", "reproduit")])[0]["verdict"] == "origine"
    for jumeaux, defaut in (([], "absent du relevé"), ([x("v", "écart")], "non reproduit (écart : valeur d'origine)"),
                            ([x("v", "reproduit", remesure=0.94)], "d'une autre grandeur"),
                            ([x("v", "reproduit", nature="période")], "d'une autre grandeur")):
        juge = maquette.juger_origines([origine] + jumeaux)[0]
        assert juge["verdict"] == "écart" and defaut in juge["justification"], (jumeaux, juge)
    assert origine["verdict"] == "origine"  # l'entrée n'est pas modifiée
    r = maquette.calculer()
    r["releve"] = [origine, x("v", "reproduit")]
    sortie = io.StringIO()
    maquette.afficher(r, sortie)
    ligne = next(l for l in sortie.getvalue().splitlines() if l.startswith("o "))
    assert ligne.split()[1:5] == ["1,0415", "0,950000", "—", "origine"]


def test_chaque_valeur_d_origine_a_son_jumeau_reproduit(maquette):
    """Tout relevé déclaré « origine » nomme un chiffre en vigueur du relevé, de même nature et de même calcul, qui est
    reproduit à la table en vigueur (#168)."""
    lignes, fiches = maquette.lire_spec(), maquette.lire_fiches()
    releve = {c.ident: c for c in maquette.releve()}
    origines = [c for c in releve.values() if c.origine is not None]
    assert {c.ident for c in origines} == set(ORIGINES_ATTENDUES)
    for c in origines:
        jumeau = releve[c.origine[1]]
        assert jumeau.origine is None and jumeau.nature == c.nature
        x, y = maquette.evaluer(c, lignes, fiches), maquette.evaluer(jumeau, lignes, fiches)
        assert y["verdict"] == "reproduit" and x["remesure"] == y["remesure"]
        assert maquette.juger_origines([x, y])[0]["verdict"] == "origine"


# --- Motifs de M27 à la table T1 : critère de #190 (P458), § 1.10 -------------------------------------------------
# Propriétés de `releve_motifs_m27` énoncées par le critère : déterminisme, concordance au point de T1 avec `releve()`,
# refus explicite d'un passage multiple, verdict « indéterminé » dans la bande δ. Aucune valeur mesurée n'est recopiée.


@pytest.fixture(scope="module")
def motifs_m27(maquette):
    return maquette.releve_motifs_m27()


def test_motifs_m27_deterministe_en_sous_processus():
    """Deux exécutions de `--motifs-m27` en sous-processus : code 0 et sorties identiques à l'octet."""
    sorties = []
    for _ in range(2):
        r = subprocess.run([sys.executable, str(SCRIPT), "--motifs-m27"], capture_output=True, cwd=RACINE,
                           check=False)
        assert r.returncode == 0, r.stderr.decode("utf-8")
        sorties.append(r.stdout)
    assert sorties[0] == sorties[1]


def test_motifs_m27_controles_et_concordance_au_point_T1(maquette, motifs_m27):
    """Contrôles du § 1.5 tenus, et valeurs au point de T1 (vitesses = 1, h = 1, ν_H de la table) égales à celles que
    `releve()` rend pour les mêmes clés, recalculées ici indépendamment de la concordance interne."""
    r = motifs_m27
    assert maquette.controles_motifs_m27(r) == []
    assert r["controles"]["cartes"] > len(r["table"])
    calculs = {c.ident: c.calcul for c in maquette.releve()}
    au_point = [x for x in r["table"] if x["vitesses"] == 1.0]
    assert len(au_point) == len(maquette.OPTIONS_MOTIF_1) * len(maquette.THETAS_M27) * len(maquette.REGIMES_M27)
    for x in au_point:
        assert x["R"] == calculs[f"menages_inflation.{x['lecture']}.theta{x['theta_H']}.{x['regime']}"]()
        assert x["R_c"] == calculs[f"menages.rayon.theta{x['theta_H']}.{x['regime']}"]()
    for th in maquette.THETAS_M27:
        for regime in maquette.REGIMES_M27:
            assert (r["frontieres"][f"{th:g}"][regime]["point_T1"]["R"]
                    == calculs[f"instabilite17.a.theta{th}.{regime}"]())
    # Table du motif 1 : 24 cartes (O1, O2 × θ_H × régime × vitesses), au standard C26 (P458).
    assert len(r["table"]) == 24
    assert {(x["option"], x["theta_H"], x["regime"], x["vitesses"]) for x in r["table"]} == {
        (o, th, reg, v) for o, _ in maquette.OPTIONS_MOTIF_1 for th in maquette.THETAS_M27
        for reg in maquette.REGIMES_M27 for v in maquette.VITESSES_M27}
    assert r["empreinte"].keys() == r["empreinte_base"].keys()


def test_frontiere_m27_refuse_un_passage_multiple(maquette):
    """Un passage double sous deux bornes stables est publié comme refus (message de `frontiere_ou_aucune`), jamais
    comme frontière ni comme « aucune frontière » ; le verdict du motif 2 qui en dépend est « indéterminé »."""
    double = maquette.frontiere_m27(lambda x: 0.9 + 0.3 * math.sin(math.pi * x), 0.0, 1.0)
    assert double["frontiere"] is None and double["sens"] is None
    assert "2 passages de 1" in double["refus"]
    assert len(double["echantillon"]) == maquette.ECHANTILLONS_INTERIEURS + 2
    aucune = maquette.frontiere_m27(lambda x: 0.5, 0.0, 1.0)
    regimes = {"hausse": {"h": double, "nu_H": aucune}, "baisse": {"h": aucune, "nu_H": aucune}}
    assert maquette.verdict_motif_2(regimes)["verdict"] == "indéterminé"
    unique = maquette.frontiere_m27(lambda x: 0.45 + x, 0.0, 1.0)
    assert unique["refus"] is None and unique["sens"] == "stable sous la frontière"
    assert unique["bas"] < unique["frontiere"] < unique["haut"]


def _lignes_m27(maquette, rayon, rayon_c=0.9, **remplacements):
    """Table synthétique du motif 1 : R = `rayon` et R_c = `rayon_c` partout, sauf aux points (option, θ_H, vitesses)
    de `remplacements` (clé « O1_1.0_1.0 », ou « O1_1.0_hausse_1.0 » pour un seul régime ; valeur (R, R_c))."""
    lignes = []
    for option, lecture in maquette.OPTIONS_MOTIF_1:
        for th in maquette.THETAS_M27:
            for regime in maquette.REGIMES_M27:
                for v in maquette.VITESSES_M27:
                    R, Rc = remplacements.get(f"{option}_{th}_{regime}_{v}",
                                              remplacements.get(f"{option}_{th}_{v}", (rayon, rayon_c)))
                    lignes.append({"option": option, "lecture": lecture, "theta_H": th, "regime": regime,
                                   "vitesses": v, "R": R, "R_c": Rc})
    return lignes


def test_verdict_motif_1_indetermine_dans_la_bande(maquette):
    """§ 1.6 : un R utile dans [1 − δ ; 1 + δ] rend le verdict « indéterminé » ; hors de la bande, du même côté, le
    verdict est rendu ; un R_c dans la bande à vitesses = 1 exclut le point et rend le verdict indéterminé."""
    d = maquette.DELTA_M27
    dedans, dehors = 1 + d / 2, 1 + 2 * d
    assert maquette.verdict_motif_1(_lignes_m27(maquette, 1 - 2 * d))["verdict"] == "tombé"
    assert maquette.verdict_motif_1(_lignes_m27(maquette, 0.5, **{"O1_1.0_1.0": (dedans, 0.9)}))["verdict"] == (
        "indéterminé")
    assert maquette.verdict_motif_1(_lignes_m27(maquette, 0.5, **{"O1_1.0_1.0": (dehors, 0.9)}))["verdict"] == "tenu"
    # « Tenu » exige les deux régimes : O1 instable en hausse seulement donne « à reformuler » (audit, constat 1).
    assert maquette.verdict_motif_1(_lignes_m27(maquette, 0.5, **{"O1_1.0_hausse_1.0": (dehors, 0.9)}))[
        "verdict"] == "à reformuler"
    # Non tenu (O1 stable au point de calibration) : un R dans la bande ailleurs, sans R > 1 + δ, laisse indéterminé ;
    # au-dessus de la bande, « à reformuler ».
    assert maquette.verdict_motif_1(_lignes_m27(maquette, 0.5, **{"O2_0.8_2.0": (dedans, 0.9)}))["verdict"] == (
        "indéterminé")
    assert maquette.verdict_motif_1(_lignes_m27(maquette, 0.5, **{"O2_0.8_2.0": (dehors, 0.9)}))["verdict"] == (
        "à reformuler")
    # R_c dans la bande au point de calibration : point exclu, verdict indéterminé.
    v = maquette.verdict_motif_1(_lignes_m27(maquette, 0.5, **{"O2_0.8_1.0": (0.5, 1 - d / 2)}))
    assert v["verdict"] == "indéterminé" and len(v["exclus"]) == len(maquette.REGIMES_M27)


def test_verdict_motif_2_indetermine_dans_la_bande(maquette):
    """§ 1.7 : un échantillon dans la bande δ rend le verdict « indéterminé » ; le même rayon hors de la bande, du
    côté stable, donne « tombé » (aucune frontière) ; une frontière en h laissant h = 1 instable donne « tenu »."""
    d = maquette.DELTA_M27

    def regimes(h, nu):
        f = maquette.frontiere_m27
        return {reg: {"h": f(h, 0.0, 1.0), "nu_H": f(nu, 0.3, 2.0)} for reg in maquette.REGIMES_M27}

    assert maquette.verdict_motif_2(regimes(lambda x: 1 - d / 2, lambda x: 0.5))["verdict"] == "indéterminé"
    assert maquette.verdict_motif_2(regimes(lambda x: 0.5, lambda x: 1 - d / 2))["verdict"] == "indéterminé"
    assert maquette.verdict_motif_2(regimes(lambda x: 1 - 2 * d, lambda x: 1 - 2 * d))["verdict"] == "tombé"
    assert maquette.verdict_motif_2(regimes(lambda x: 0.5, lambda x: 0.5 + x / 2))["verdict"] == "à reformuler"
    assert maquette.verdict_motif_2(regimes(lambda x: 0.45 + x, lambda x: 0.5))["verdict"] == "tenu"
    # Frontière en h laissant h = 1 du côté stable : hors critère, « indéterminé » (décision du 02/12/2026 ; audit,
    # constat 2).
    assert maquette.verdict_motif_2(regimes(lambda x: 1.45 - x, lambda x: 0.5))["verdict"] == "indéterminé"

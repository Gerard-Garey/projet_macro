"""Tests de l'outil `outils/epargne_et_borne_du_taux.py` (#340) : bloc réel contre V3 composée, sensibilité à η_D et plus bas taux
directeur, sur 120 tours. Les valeurs relues sont refaites sur le moteur seul (`nations.assemblage`), sans les outils."""

import importlib.util
import math
import re
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from nations.assemblage import socle as assemblage
from nations.blocs.menages import Menages
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.observation.observateur import FinDePas
from nations.scenarios import initial

CHEMIN = Path(__file__).resolve().parents[2] / "outils" / "epargne_et_borne_du_taux.py"


@pytest.fixture(scope="module")
def outil():
    """Exemplaire neuf de l'outil et de `poids_du_taux` : l'outil change le relevé de ce dernier, dont les trajectoires sont
    gardées en mémoire ; repris de `test_poids_du_taux.py`, il rendrait celles du relevé d'avant."""
    deja = sys.modules.pop("poids_du_taux", None)
    spec = importlib.util.spec_from_file_location("epargne_et_borne_du_taux", CHEMIN)
    sys.modules[spec.name] = module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    finally:
        del sys.modules["poids_du_taux"]
        if deja is not None:
            sys.modules["poids_du_taux"] = deja
    module.ft.horizon = lambda essai: 120
    return module


def _moteur(hausses=(), depense=0.0, cible=0.02, eta_D=2.5):
    """(i_CB, C^vol) de 120 tours du moteur seul à π* = 2 % et φ_b = 0, comme l'outil (#338). `hausses` : (pas, points ajoutés à la prescription dès ce pas),
    par le levier `ecart_taux`, contrôlées à chaque tour ; `depense` : points de production potentielle, sur θ_G ; `cible` : π*
    dès le tour 1."""
    p = replace(PARAMETRES_DE_REFERENCE, menages=varier(PARAMETRES_DE_REFERENCE.menages, eta_D=eta_D),
                finances_publiques=varier(PARAMETRES_DE_REFERENCE.finances_publiques, phi_b=0.0))
    depart = initial.etat_initial(p, initial.NORMALISATION_DE_REFERENCE, identifiant="A", graine=0)
    fp, vus = depart.parametres.finances_publiques, []
    o = assemblage.assembler(replace(depart.parametres, finances_publiques=varier(fp, theta_G=fp.theta_G + depense / 100)))

    def relever(e):
        if type(e) is FinDePas:
            v = dict(e.variables_du_pas)
            assert v["i_CB"] == v["i_regle"] + ecarts[e.t], f"écart de taux non injecté au pas {e.t}"
            vus.append((v["i_CB"], v["C_vol"]))
    ecarts = [next((h / 100 for pas, h in reversed(hausses) if pas <= t), 0.0) for t in range(120)]
    assemblage.derouler(replace(depart.etat, pi_etoile=cible), 120, o, SimpleNamespace(relever=relever),
                        lambda t: assemblage.entrees_du_tour(ecart_taux=ecarts[t]))
    return tuple(zip(*vus, strict=True))


def test_bloc_reel_egal_a_v3_composee(outil):
    """Critère 2 de #340, gardé en test : sept trajectoires, toutes les séries à 1e−12 près. Le témoin est bien une autre
    écriture, sur un bloc à η_D = 0, et l'essai voit une différence : ε = 2,5 + 1e−9 dépasse le seuil. Mutations : signe ou
    norme de H4, dans le bloc comme dans le témoin ; témoin composé sur le bloc à η_D = 2,5 ; écart lu sur le contrôle seul."""
    blocs = [outil.ft.blocs_des_options.blocs_de_l_option(assemblage, e.conf, outil.fb.cadre(e.conf, 0.02, 0.02))
             for e in (outil.REEL, outil.COMPOSEE)]
    menages = [next(type(b) for b in x if b.declaration.radical == "menages") for x in blocs]
    assert menages[0] is Menages and menages[1].__name__ == "MenagesComposes"
    assert (outil.REEL.conf.table, outil.COMPOSEE.conf.table) == (
        {"eta_D": 2.5, "phi_b": 0.0}, {"eta_D": 0.0, "phi_b": 0.0})
    lus = {choc: outil.ecarts_du_critere_2(choc) for choc in outil.CHOCS}
    assert len(lus) == 7 and all(n > 120 and x <= 1e-12 for n, x, *_ in lus.values()), lus
    sans = outil.ft.controle(outil.REEL).series["C_vol"][:24]
    assert all(abs(f(outil.REEL).series["C_vol"][:24] / sans - 1).max() > 1e-3 for c, f in outil.CHOCS.items() if c != "contrôle")
    ici, la, ecart, memes = outil.comparer_un_critere("B4")
    assert ici == la == "tenu" and ecart <= 1e-9 and memes


def test_une_autre_ecriture_est_vue(outil, monkeypatch):
    """Témoin à ε = 2,5 + 1e−9, puis au double : le critère 2, puis les constats, le disent ; code 1."""
    for eps in (2.5 + 1e-9, 5.0):
        monkeypatch.setattr(outil, "COMPOSEE", replace(outil.COMPOSEE, conf=replace(outil.COMPOSEE.conf, eps=eps)))
        assert outil.ecarts_du_critere_2("taux +1, 12 tours")[1] > 1e-12, eps
    ici, la, ecart, memes = outil.comparer_un_critere("B7")
    assert (ici, la, memes) == ("tenu", "manqué", False) and ecart > 0.01
    monkeypatch.setattr(outil.ft, "publier", lambda sortie: None)
    for tenu, code in ((True, 0), (False, 1)):
        monkeypatch.setattr(outil, "rendre", lambda tenu=tenu: ("", tenu))
        assert outil.main() == code


def test_section_du_bloc_reel_sur_des_ecarts_poses(outil, monkeypatch):
    """Tenu au seuil, manqué au-dessus, sur une seule trajectoire ; manqué si une exigence diffère ; chaque exigence de la fiche
    publiée sous le critère de #340 qui la porte. Mutations : section vide et tenue ; seuil franchi ; moyenne au lieu de chaque
    trajectoire ; exigence rattachée à un autre critère."""
    attendus = {"3": ["A2, B2"], "6": ["A3", "A3 bis"], "7": ["A5", "A6"], "8": ["B3", "B4", "B5", "B7"]}
    seuil, chocs = 1e-12, list(outil.CHOCS)
    for ecart, discordant, tenu in ((seuil, None, True), (1.01 * seuil, None, False), (math.inf, None, False),
                                    (0.0, "A5", False), (0.0, "B7", False)):
        monkeypatch.setattr(outil, "ecarts_du_critere_2", lambda choc, e=ecart: (10, e if choc == chocs[3] else 0.0, "s", 2))
        monkeypatch.setattr(outil, "comparer_un_critere", lambda c, d=discordant: ("tenu", "tenu", 0.0, c != d))
        (critere_2, exigences), rendu = outil._bloc_reel()
        assert rendu is tenu, (ecart, discordant)
        assert f"Verdict : {'tenu' if ecart <= seuil else 'manqué'} (P710) ; à la lettre, sans plancher, 14 séries sur 70" in critere_2
        assert all(f"| {choc} | 10 | " in critere_2 for choc in chocs)
        lignes = [[x.strip() for x in ligne.strip("| ").split(" | ")] for ligne in exigences.splitlines() if ligne.startswith("| ")][2:]
        lus = {n: [ligne[0] for ligne in lignes if ligne[1] == n] for n in dict.fromkeys(ligne[1] for ligne in lignes)}
        assert lus == attendus and {ligne[0] for ligne in lignes if ligne[-1] == "non"} == {discordant} - {None}


def test_tableau_de_sensibilite_sur_des_constats_poses(outil, monkeypatch):
    """Chaque cellule est lue sous l'essai de sa ligne, dans le constat de sa colonne : valeurs posées, toutes distinctes.
    Mutations : R ou borne lus sur la table (REEL) ; colonne « par quarts » remplie par « en une fois » ; plus bas taux d'une
    autre hausse ; minimum au lieu du maximum."""
    C, memoire = outil.li.Constat, {}
    for k, essai in enumerate(outil.SENSIBILITE, 1):
        def pose(critere, *grandeurs, tenu=k != 2, essai=essai):
            memoire[essai, critere] = tuple(C(essai.nom, g, x, "", "", "seuil", tenu) for g, x in grandeurs)
        pose("A3", ("(a) tour 1", k + 0.01), ("(a) tour 2", k + 0.11), ("(b) tour 1", k + 0.12), ("(b) tour 2", k + 0.02))
        pose("A6", ("A6", 1.0), tenu=True)
        pose("B5", ("R = ∣A∣/∣B∣", k + 0.21), ("A", k + 0.22), tenu=True)
        pose("B7", *((f"taux {s}, retrait {nom} : pic", k + x) for s, nom, x in (
            ("+1", "en une fois", 0.31), ("+1", "par quarts", 0.42), ("−1", "en une fois", 0.32), ("−1", "par quarts", 0.41))))
        pose("B3", ("taux +4, 12 tours : plus bas i_CB", k - 0.9), ("taux +5, 12 tours : plus bas i_CB", k + 0.52),
             ("taux +5, 60 tours : plus bas i_CB", k + 0.51), ("borne de saisie d'une hausse", k))
    monkeypatch.setattr(outil.pt, "MEMOIRE", memoire)
    lignes = [[x.strip() for x in ligne.strip("| ").split(" | ")] for ligne in outil._sensibilite().splitlines()
              if ligne.startswith("| ")][2:]
    assert lignes == [[eta, f"{k},110", f"{k},120", mot, f"{k},210", "tenu", f"{k},320", f"{k},420", mot, f"{k},51", str(k)]
                      for k, (eta, mot) in enumerate((("1,25", "tenu"), ("2,50", "manqué"), ("5,00", "tenu")), 1)]


def test_plus_bas_taux_refait_sur_le_moteur(outil, monkeypatch):
    """Tableau relu cellule par cellule, série réduite à deux calendriers ; la hausse de 4 points répétée laisse le taux positif,
    celle de 5 non (P702). Mutations : hausse non répétée ; dépense de signe contraire ou non jointe ; pire pris au maximum ;
    choc non injecté."""
    calendriers = ((3, 18), (12, 12))
    serie = [[(t + d, h) for t in range(0, 120, sum(c)) for d, h in ((0, 1), (c[0], 0)) if t + d < 120] for c in calendriers]
    seule, repetee = [(0, 1), (12, 0)], [(0, 1), (12, 0), (24, 1), (36, 0)]
    monkeypatch.setattr(outil, "CALENDRIERS", calendriers)
    monkeypatch.setattr(outil, "HAUSSES", (4, 5))
    noms = list(outil.CAS)
    monkeypatch.setattr(outil, "CAS", {**outil.CAS, noms[-1]: (0.0, tuple(outil.en_serie(*c) for c in calendriers))})
    lignes = [[x.strip() for x in ligne.strip("| ").split(" | ")] for ligne in outil._plus_bas_taux().splitlines()
              if ligne.startswith("| ")][2:]
    assert [ligne[0] for ligne in lignes] == noms and len(noms) == 5
    lus = {}
    for (nom, *cellules), (E, profils) in zip(lignes, ((0, [seule]), (0, [repetee]), (-0.5, [seule]), (-1, [seule]), (0, serie)),
                                              strict=True):
        for h, cellule in zip((4, 5), cellules, strict=True):
            series = [_moteur([(t, h * part) for t, part in profil], E)[0] for profil in profils]
            attendu = min((100 * min(i), i.index(min(i)) + 1) for i in series)
            lu, tour = re.match(r"(\S+) \(tour (\d+)", cellule).groups()
            lus[nom, h] = float(lu.replace("−", "-").replace(",", "."))
            assert (lus[nom, h], int(tour)) == (pytest.approx(attendu[0], abs=0.00501), attendu[1]), (nom, h)
    assert lus[noms[1], 4] > 0 > lus[noms[1], 5] and lus[noms[3], 4] < 0
    assert outil.en_serie(12, 24)[:3] == ((0, 1), (12, 0), (36, 1)) and max(t for t, _ in outil.en_serie(3, 6)) < 120
    monkeypatch.setattr(outil.ft, "derouler", lambda segments, etat, nb: outil.ft.controle(outil.REEL))
    with pytest.raises(outil.ft.ControleNonTenu, match="non injecté"):
        outil.plus_bas_taux(3, outil.SEULE, 0.0)


def test_sensibilite_a_eta_D(outil, monkeypatch):
    """η_D = 1,25 : A3 (b) et B5 manqués (fiche, § 3.8). Contresens de C^vol et plus bas taux à +5 points refaits sur le moteur.
    Mutations : η_D de la table à la place de celui de l'essai ; contresens (a) publié pour (b)."""
    assert [e.conf.table["eta_D"] for e in outil.SENSIBILITE] == [1.25, 2.5, 5.0] and outil.SENSIBILITE[1] == outil.REEL
    monkeypatch.setattr(outil, "SENSIBILITE", outil.SENSIBILITE[:1])
    ligne = [x.strip() for x in outil._sensibilite().splitlines()[-1].strip("| ").split(" | ")]
    assert (ligne[3], ligne[5], ligne[8]) == ("manqué", "manqué", "tenu") and ligne[0] == "1,25"
    controle = _moteur(eta_D=1.25)[1]
    contresens = max(-s * 100 * (_moteur(cible=0.02 + 0.01 * s, eta_D=1.25)[1][t] / controle[t] - 1) for s in (1, -1) for t in (0, 1))
    bas = min(100 * min(_moteur([(0, 5), (d, 0)], eta_D=1.25)[0]) for d in (12, 60))
    lus = [float(x.replace("−", "-").replace(",", ".")) for x in (ligne[2], ligne[9])]
    assert lus == [pytest.approx(contresens, abs=5.01e-4), pytest.approx(bas, abs=5.01e-3)] and not math.isnan(sum(lus))

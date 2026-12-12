"""Tests de l'outil `outils/ratio_de_sacrifice.py` (#163, rang 4 de la ligne 15 bis), sans trajectoire.

- Liaison au texte (P242, étendue) : chaque valeur de `VALEURS_PUBLIEES` (λ_e retenu, SR_U, SR_Y et
  SR_Y^Ball à π̄₀ = 2 %) figure hors de `\\barre{…}` dans sa section de la spécification : λ_e dans la
  cellule de valeur de sa ligne de `tab:calibration`, les trois ratios dans la section de l'anticipation
  (`sec:banque_centrale-anticipation`) ; la reproduction est vérifiée par
  `tests/invariants/test_ratio_de_sacrifice.py`, sur la mesure de T1 à T3.
- λ_e de la table est le λ retenu par la règle C3 sur la courbe publiée par la dernière exécution de
  `--grille` (`COURBE_PUBLIEE`), sans réexécuter la grille ; la courbe couvre G′ puis le contrôle de
  monotonie M exactement, et le λ retenu est le premier point qui tient la borne de Ball (1994), 2,92 %
  (aucune non-monotonie), dans G′.
- Dépassement des grandeurs de `jeu`, refus de la forme linéaire sur un mode nominal quasi double et codes
  de sortie de `main` (0, 1, 2 ; refus typés seulement), par substitution.
- Règle du creux de SR_Y^Ball par appel direct (`creux`) : refus « non concluant » sur une inflation
  tendancielle artificielle sans creux ; creux local et règle de repli reconnus ; seuil lu sur le pic
  x_stat, non sur TI_−1 (lecture C, M38, #244) ; creux strictement sous ses 12 voisins de chaque côté.
- Pic de SR_Y^Ball (lecture C, M38, #244) par appel direct (`sr_y_ball`, `sr_y_ball_b`) sur des
  trajectoires artificielles : pic au dernier pas du plateau de TI (−14), de valeur x_stat ; droite de
  tendance de la production depuis ce pas ; lecture B (robustesse) ancrée au pas −1, même creux et même
  dénominateur ; part du numérateur après le creux (t_c + 1 à t_c + 12) recalculée sous les deux lectures.
- Règle de choix (`regle`) sur des courbes artificielles : non-monotonie signalée, aucun point ; une
  courbe qui remonte est non concluante même au point retenu inchangé (M1).
- Mode identifié D5 sur des lectures substituées (règle révisée le 02/12/2026) : racine réelle à la
  référence, paire publiée si D5 a coalescé avec sa voisine réelle, racine suivante hors D5.
"""

import importlib.util
import re
import sys
import types
from pathlib import Path

import numpy as np
import pytest

from nations.moteur.diagnostics import ArretMoteur
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.noyau.diagnostics import ArretNoyau
from nations.scenarios.initial import EchelleNonRepresentable, Normalisation, NormalisationHorsDomaine
from nations.scenarios.stationnaire import ConditionViolee, EtatStationnaireInexistant

RACINE = Path(__file__).resolve().parents[2]
SPECIFICATION = RACINE / "docs" / "specification" / "nations_et_marches.tex"
LIGNE_LAMBDA_E = re.compile(r"^\$\\lambda_e\$ & [^&]* & (?P<valeur>[^&]*?) & ")


def _charger(nom, chemin):
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def outil():
    return _charger("ratio_de_sacrifice", RACINE / "outils" / "ratio_de_sacrifice.py")


@pytest.fixture(scope="module")
def maquette():
    return _charger("maquette_conjointe", RACINE / "outils" / "maquette_conjointe.py")


@pytest.fixture(scope="module")
def lignes():
    return SPECIFICATION.read_text(encoding="utf-8").splitlines()


def _section(maquette, lignes, label):
    """Lignes de la section ou du tableau `label`, valeurs barrées blanchies (`sans_barres`)."""
    debut, fin = maquette.bornes_section(lignes, label)
    return [maquette.sans_barres(li) for li in lignes[debut:fin]]


def _motif(publie):
    """Valeur à deux décimales, aucun chiffre ni décimale collés (« 10,87 » ne lit ni « 110,87 » ni
    « 10,875 »)."""
    return re.compile(r"(?<![\d,}])" + re.escape(publie) + r"(?![\d]|\{,\}|,\d)")


def test_valeurs_publiees_ecrites_hors_barre_dans_leur_section(outil, maquette, lignes):
    assert [section for section, *_ in outil.VALEURS_PUBLIEES] == [
        outil.SECTION_CALIBRATION] + [outil.SECTION_ANTICIPATION] * 3
    manquantes = []
    for section, grandeur, publie, _, categorie in outil.VALEURS_PUBLIEES:
        texte = _section(maquette, lignes, section)
        if categorie == "P":
            cellules = [m.group("valeur").strip() for li in texte if (m := LIGNE_LAMBDA_E.match(li))]
            if cellules != [publie]:
                manquantes.append((section, grandeur, publie, cellules))
        elif not any(_motif(publie).search(li) for li in texte):
            manquantes.append((section, grandeur, publie))
    assert manquantes == []


def test_une_valeur_barree_n_est_pas_lue(maquette):
    texte = maquette.sans_barres("SR_U \\barre{15,18} 10,61 ; \\barre{0,2} 0,30")
    assert _motif("10,61").search(texte) and not _motif("15,18").search(texte)
    assert not _motif("0,61").search(texte) and not _motif("10,6").search(texte)
    assert not _motif("10,61").search("10,615") and not _motif("10,61").search("110,61")


def test_lambda_e_de_la_table_retenu_par_la_courbe_publiee(outil):
    """λ_e de la table (et du script, égalité H3.3) = λ retenu par la règle C3 sur `COURBE_PUBLIEE`, premier
    point qui tient la borne, dans G′ et au plus `LAMBDA_MAXIMAL` ; courbe sur G′ puis M exactement."""
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    assert [x for x, _ in outil.COURBE_PUBLIEE] == list(outil.GRILLE + outil.GRILLE_MONOTONIE)
    retenu, premier = outil.regle(outil.COURBE_PUBLIEE)
    assert retenu == premier == lam
    assert outil.remontees(outil.COURBE_PUBLIEE) == []  # aucune remontée : pas d'arrêt de C3 (M1)
    assert lam in outil.GRILLE and lam <= outil.LAMBDA_MAXIMAL
    script = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py")
    assert script.Parametres().lambda_e == lam


def test_courbe_publiee_sur_la_grille_sans_remontee_point_retenu_dans_g_prime(outil):
    """Indépendamment de la table : `COURBE_PUBLIEE` couvre G′ puis M exactement, ne remonte pas (M1), et
    le λ retenu par la règle C3 est le premier point qui tient la borne, dans G′ et au plus
    `LAMBDA_MAXIMAL`."""
    assert [x for x, _ in outil.COURBE_PUBLIEE] == list(outil.GRILLE + outil.GRILLE_MONOTONIE)
    assert outil.remontees(outil.COURBE_PUBLIEE) == []
    retenu, premier = outil.regle(outil.COURBE_PUBLIEE)
    assert retenu == premier and retenu in outil.GRILLE and retenu <= outil.LAMBDA_MAXIMAL


def test_lambda_e_publie_egal_a_la_table(outil):
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    (_, _, publie, _, _), = [v for v in outil.VALEURS_PUBLIEES if v[4] == "P"]
    assert float(publie.replace(",", ".")) == lam


def test_grille_de_trente_neuf_points_exacts_et_controle_de_monotonie(outil):
    """G′ = {0,20 ; 0,30 ; … ; 4,00}, 39 points au pas de 0,10 ; M = {5 ; … ; 12} (C3) ; tout point dans le
    domaine de λ_e (0 < λ ≤ n_a = 12) ; borne de Ball (1994), tableau 5.3, p. 170."""
    assert len(outil.GRILLE) == 39 and outil.GRILLE[0] == 0.2 and outil.GRILLE[-1] == 4.0
    assert all(x == float(f"{x:.2f}") for x in outil.GRILLE)
    assert all(round(b - a, 10) == 0.1 for a, b in zip(outil.GRILLE, outil.GRILLE[1:]))
    assert outil.GRILLE_MONOTONIE == tuple(float(k) for k in range(5, 13))
    assert all(0.0 < x <= 12 for x in outil.GRILLE + outil.GRILLE_MONOTONIE)
    assert outil.BORNE_BALL == 2.92 and outil.LAMBDA_MAXIMAL == 4.0


def _ti(valeurs):
    """Inflation tendancielle artificielle, indexée par t + 1 (t = −1, …)."""
    return np.array(valeurs, dtype=float)


def test_creux_absent_non_concluant(outil):
    """Inflation tendancielle qui baisse d'un quart de point, sans creux local sous le seuil de 0,5 Δ ni
    approche de x_stat − Δ : aucun creux (règle « aucun »), donc SR_Y^Ball non concluant."""
    ti = _ti([2.0 - 0.25 * (1 - 0.99 ** t) for t in range(400)])
    assert outil.creux(ti, 2.0) == (None, "aucun")


def test_creux_local_puis_repli(outil):
    """Creux local en V au tour 100 (sous le seuil) ; une descente monotone vers x_stat − Δ, sans creux
    local, est lue par la règle de repli au premier tour à 0,1 point de x_stat − Δ."""
    v = _ti([2.0] + [2.0 - abs(1.2 - abs(t - 100) * 0.012) if t < 200 else 2.0 for t in range(400)])
    t_c, regle = outil.creux(v, 2.0)
    assert (t_c, regle) == (100, "creux local")
    descente = _ti([2.0] + [1.0 + np.exp(-t / 50.0) for t in range(400)])
    t_c, regle = outil.creux(descente, 2.0)
    assert regle.startswith("repli") and t_c == int(np.ceil(-50.0 * np.log(0.1)))


def test_seuil_du_creux_lu_sur_le_pic_x_stat_et_non_sur_ti_moins_un(outil):
    """Propriété (lecture C, M38) : le seuil du creux est x_stat − 0,5 Δ. Un creux local de TI à 1,52 point,
    sous TI_−1 − 0,5 Δ = 1,55 mais au-dessus de x_stat − 0,5 Δ = 1,5, n'est pas retenu ; le creux plus
    profond qui suit, sous 1,5, l'est."""
    def v(t, centre, fond):
        return 2.0 - (2.0 - fond) * max(0.0, 1.0 - abs(t - centre) / 40.0)
    ti = _ti([2.05] + [min(v(t, 100, 1.52), v(t, 250, 1.2)) for t in range(400)])  # TI_−1 = 2,05
    assert ti[0] - outil.FRACTION_CREUX * outil.DELTA * 100.0 > 1.52
    assert outil.creux(ti, 2.0) == (250, "creux local")


def _plateau(points, nb=400):
    """TI artificielle à 2 points (TI_−1 compris), sauf aux tours de `points` ({t: TI_t})."""
    return _ti([2.0] + [points.get(t, 2.0) for t in range(nb)])


def test_creux_local_exige_douze_voisins_plus_hauts_de_chaque_cote(outil):
    """Propriété : un creux local est strictement sous ses 12 voisins de chaque côté (4 trimestres), pas
    sous 11 seulement. Fond à 1,0 au tour 100, entouré de 1,1 sur 11 tours de chaque côté :
    - à droite, 0,9 au tour 112 (12e voisin) : le tour 100 est écarté et le creux est au tour 112 ;
    - à gauche, 1,0 au tour 88 (12e voisin, égal) : ni 88 ni 100 ne sont strictement sous leurs voisins, le
      creux est le V plus profond du tour 250."""
    entoure = {t: 1.1 for t in range(89, 112) if t != 100} | {100: 1.0}
    assert outil.creux(_plateau(entoure | {112: 0.9}), 2.0) == (112, "creux local")
    assert outil.creux(_plateau(entoure), 2.0) == (100, "creux local")  # témoin : 12e voisin à 2 points
    v = {t: 2.0 - 1.8 * max(0.0, 1.0 - abs(t - 250) / 40.0) for t in range(210, 291)}
    assert outil.creux(_plateau(entoure | {88: 1.0} | v), 2.0) == (250, "creux local")


def _part_apres_creux(choc, controle, t_c, pas_du_pic):
    """Recalcul indépendant de la part du numérateur de SR_Y^Ball sur t = t_c + 1, …, t_c + 12 : écart
    ℓ_t − d_t à la droite de (t_p ; 0) à (t_c + 12 ; d_{t_c+12}), d_t = 0 avant le choc."""
    def d(t):
        return float(np.log(choc.y[t] / controle.y[t])) if t >= 0 else 0.0
    fin = t_c + 12
    def ecart(t):
        return d(fin) * (t - pas_du_pic) / (fin - pas_du_pic) - d(t)
    total = sum(ecart(t) for t in range(pas_du_pic + 1, fin + 1))
    return sum(ecart(t) for t in range(t_c + 1, t_c + 13)) / total


class _Traj:
    """Trajectoire artificielle : `prix` P_k, k = −13, …, H − 1 (indice k + 13), `y` y_t, t = 0, …, H − 1."""

    def __init__(self, prix, y):
        self.prix, self.y = np.array(prix, dtype=float), np.array(y, dtype=float)


def _paire_artificielle(nb=200, t_bas=60):
    """Glissement stationnaire 2 % (x_stat = 2 points), puis x_t en V jusqu'à 0,8 point au tour `t_bas`,
    remontée à 1 point ; production choquée en creux, encore sous le contrôle (constant) à t_c + 12 : sinon
    la droite est nulle et les lectures B et C coïncident."""
    g = 1.02 ** (1.0 / 12.0)
    x = [2.0 - 1.2 * min(t, t_bas) / t_bas + (0.2 * min(t - t_bas, 40) / 40 if t > t_bas else 0.0)
         for t in range(nb)]
    prix = [g ** k for k in range(13)]  # P_{−13}, …, P_{−1}
    for xt in x:  # P_t = P_{t−1} (1 + x_t)^{1/n_a}
        prix.append(prix[-1] * (1.0 + xt / 100.0) ** (1.0 / 12.0))
    y = [1.0 - 0.01 * np.sin(np.pi * min(t, 120) / 120) for t in range(nb)]  # d_{t_c+12} ≠ 0
    return _Traj(prix, y), _Traj(prix, [1.0] * nb)


def test_pic_lecture_c_au_dernier_pas_du_plateau_de_valeur_x_stat(outil):
    """Propriété (lecture C, M38, #244) : pic au pas −14 (dernier pas du plateau de TI), de valeur x_stat ;
    dénominateur x_stat − TI_{t_c} ; numérateur = somme sur t = −13, …, t_c + 12 des écarts à la droite de
    (−14 ; 0) à (t_c + 12 ; d_{t_c+12}), d_t = 0 avant le choc (recalcul direct)."""
    choc, controle = _paire_artificielle()
    ti, x_stat = outil.inflation_tendancielle(choc.prix)
    assert x_stat == pytest.approx(2.0, abs=1e-12) and ti[0] < x_stat  # TI baisse déjà au pas −1
    c = outil.sr_y_ball(choc, controle)
    assert outil.PAS_DU_PIC == -14 and c.pas_du_pic == -14 and c.ti_pic == x_stat
    assert c.t_c is not None and c.denominateur == pytest.approx(x_stat - ti[c.t_c + 1], abs=0)
    fin = c.t_c + outil.DEMI_FENETRE_CREUX
    d = np.concatenate([np.zeros(14), np.log(choc.y[:fin + 1] / controle.y[:fin + 1])])  # t = −14, …, fin
    ecarts = [d[-1] * k / (fin + 14) - d[k] for k in range(1, fin + 15)]
    assert c.numerateur == pytest.approx(100.0 * sum(ecarts) / outil.N_A, rel=1e-12)
    assert c.valeur == pytest.approx(c.numerateur / c.denominateur, rel=1e-15)
    assert c.part_apres_creux == pytest.approx(_part_apres_creux(choc, controle, c.t_c, -14), rel=1e-12)


def test_sr_y_ball_lit_le_seuil_du_creux_sur_x_stat(outil):
    """Propriété (lecture C, M38) : `sr_y_ball` et `sr_y_ball_b` cherchent le creux sous x_stat − 0,5 Δ, non
    sous TI_−1 − 0,5 Δ. Glissement nul aux tours 0 à 9 puis 2,5 points jusqu'au tour 39 (TI_−1 ≈ 1,31, TI
    croissant dès avant le tour 13), creux en V à 1,1 point au tour 100 (TI_100 ≈ 1,25) et à 0,2 point au
    tour 250 : le creux du tour 100 est sous 1,5 mais au-dessus de TI_−1 − 0,5 ≈ 0,81 ; seul le seuil x_stat
    le retient."""
    def v(t, centre, fond):
        return 2.0 - (2.0 - fond) * max(0.0, 1.0 - abs(t - centre) / 40.0)
    nb = 400
    x = [0.0 if t < 10 else 2.5 if t < 40 else min(v(t, 100, 1.1), v(t, 250, 0.2)) for t in range(nb)]
    prix = [1.02 ** (k / 12.0) for k in range(13)]  # P_{−13}, …, P_{−1}
    for xt in x:
        prix.append(prix[-1] * (1.0 + xt / 100.0) ** (1.0 / 12.0))
    choc, controle = _Traj(prix, [0.99] * nb), _Traj(prix, [1.0] * nb)
    ti, x_stat = outil.inflation_tendancielle(choc.prix)
    seuil_ti_moins_un = ti[0] - outil.FRACTION_CREUX * outil.DELTA * 100.0
    assert seuil_ti_moins_un < ti[101] < x_stat - outil.FRACTION_CREUX * outil.DELTA * 100.0
    assert outil.creux(ti, ti[0])[0] == 250  # seuil lu sur TI_−1 : creux du tour 100 écarté
    assert outil.sr_y_ball(choc, controle).t_c == 100
    assert outil.sr_y_ball_b(choc, controle).t_c == 100


def test_lecture_b_robustesse_meme_creux_droite_ancree_au_pas_moins_un(outil):
    """Propriété (lecture B, robustesse, M38) : même pic de valeur x_stat, même creux et même dénominateur
    que la lecture C ; droite ancrée au pas −1, somme sur t = 0, …, t_c + 12 ; l'écart entre B et C vient du
    seul numérateur."""
    choc, controle = _paire_artificielle()
    c, b = outil.sr_y_ball(choc, controle), outil.sr_y_ball_b(choc, controle)
    assert b.pas_du_pic == -1 and (b.t_c, b.ti_pic, b.denominateur) == (c.t_c, c.ti_pic, c.denominateur)
    fin = b.t_c + outil.DEMI_FENETRE_CREUX
    d = np.log(choc.y[:fin + 1] / controle.y[:fin + 1])
    ecarts = [d[fin] * (t + 1) / (fin + 1) - d[t] for t in range(fin + 1)]
    assert b.numerateur == pytest.approx(100.0 * sum(ecarts) / outil.N_A, rel=1e-12)
    assert b.numerateur != c.numerateur
    assert b.part_apres_creux == pytest.approx(_part_apres_creux(choc, controle, b.t_c, -1), rel=1e-12)


def test_regle_non_monotone_et_sans_point(outil):
    borne = outil.BORNE_BALL
    monotone = [(0.2, borne + 2), (0.21, borne), (0.22, borne - 1)]
    assert outil.regle(monotone) == (0.21, 0.21)
    non_monotone = [(0.2, borne + 2), (0.21, borne - 0.1), (0.22, borne + 0.1), (0.23, borne - 1)]
    assert outil.regle(non_monotone) == (0.23, 0.21)
    assert outil.regle([(0.2, borne + 1), (0.21, float("nan"))]) == (None, None)


# --------------------------------------------------------------------------
# Dépassement (constat de /code-review) : cherché parmi les seuls e_t de signe opposé au signe initial
# --------------------------------------------------------------------------


@pytest.mark.parametrize("e", [
    [-1.0, 0.2, 0.3, -5.0],  # retour au signe initial, d'ampleur plus grande : pas un dépassement
    [0.0, 2.0, -0.1, 3.0, -0.4, 0.0, -0.2],
    [-0.5, -0.1, 0.0, 0.05, 0.01, -0.02],
])
def test_depassement_de_signe_oppose_au_signe_initial(outil, e):
    """Propriété : le dépassement rendu est de signe opposé au premier e_t non nul, son ampleur est la plus
    grande parmi les e_t de ce signe, et il n'est jamais avant le premier changement de signe."""
    e = np.array(e)
    signe, ampleur, tour = outil.depassement(e)
    signe0 = np.sign(e[np.flatnonzero(e)[0]])
    opposes = e[np.sign(e) == -signe0]
    assert signe == -signe0 and np.sign(ampleur) == signe and e[tour] == ampleur
    assert abs(ampleur) == np.max(np.abs(opposes))
    assert tour >= np.flatnonzero(np.sign(e) == -signe0)[0]


def test_depassement_sans_changement_de_signe(outil):
    assert outil.depassement(np.array([0.0, 0.0])) is None
    assert outil.depassement(np.array([0.0, -1.0, -0.5, 0.0, -0.1])) is None


# --------------------------------------------------------------------------
# m1 : refus de la forme linéaire sur un mode nominal quasi double, motif propre
# --------------------------------------------------------------------------


def test_forme_lineaire_refuse_un_mode_nominal_quasi_double_avec_son_motif(outil, monkeypatch):
    """`_identifier` substitué rend une identification à valeur propre voisine : la forme linéaire est
    refusée (`RacineNonAttribuable`) avec un motif propre à la somme modale, sans la mention de S1
    « sans effet sur ρ_c », qui n'y vaut pas."""
    _, lin, _ = outil.modules()
    noms = ("U", "pi_etoile")
    ident = lin.Identification("nominale", 1.0 + 0j, 0.0, 0.0, 3e-5, (1,))
    faux_lin = types.SimpleNamespace(
        coordonnees_du_socle=lambda n: noms, PAS_RELATIF=lin.PAS_RELATIF, REGIMES=lin.REGIMES,
        carte_du_moteur=lambda *a: types.SimpleNamespace(noms=noms, x0=np.array([0.05, 0.02]),
                                                          echelle=np.array([1.0, 1.0])),
        colonnes_hors_spectre=lambda carte, cols, pas: np.array([[0.1], [1.0]]),
        racines_du_socle=lambda li, inv: ["nominale"],
        _identifier=lambda jac, w, racine: (0, ident),
        RacineNonAttribuable=lin.RacineNonAttribuable, SEPARATION=lin.SEPARATION)
    faux_socle = types.SimpleNamespace(ENTREES_SANS_SCENARIO=None)
    monkeypatch.setattr(outil, "modules", lambda: (faux_socle, faux_lin, None))
    li = types.SimpleNamespace(noms=noms, x0=np.array([0.05, 0.02]), echelle=np.array([1.0, 1.0]),
                               jacobienne=lambda regime: np.diag([1.0, 1.0 - 3e-5]))
    branche = types.SimpleNamespace(etat=types.SimpleNamespace(registre_prix=(1.0,) * 13), ordonnanceur=None,
                                    pi=0.02)
    lec = types.SimpleNamespace(linearisation=li, inverse_gamma=None)
    with pytest.raises(lin.RacineNonAttribuable) as refus:
        outil.forme_lineaire(branche, lec, 720)
    motif = str(refus.value)
    assert "somme modale" in motif and "SR_U^lin refusée" in motif and "quasi double" in motif
    assert "sans effet sur ρ_c" not in motif


# --------------------------------------------------------------------------
# m2 : codes de sortie de `main` sous --strict (grille substituée)
# --------------------------------------------------------------------------


def _point(outil, lam, valeur, tenu=True):
    ball = outil.Ball(100, "creux local", outil.PAS_DU_PIC, 2.0, 1.0, 1.0, valeur, 0.1, valeur)
    ball_b = outil.Ball(100, "creux local", outil.PAS_DU_PIC_B, 2.0, 1.0, 1.0, valeur, 0.1, valeur)
    return {"lambda": lam, "H": 720, "rayon": 0.99, "ball": ball, "ball_b": ball_b, "sr_u": 1.0, "sr_y": 1.0,
            "arret": False, "controles": [("R0 : essai", tenu)]}


@pytest.fixture
def grille_substituee(outil, monkeypatch):
    """Grille substituée : `point_de_grille` lit SR_Y^Ball dans `courbe` (λ → point), λ_e de la table
    substitué ; rend (courbe, table) à remplir."""
    courbe, table = {}, {"lambda_e": 0.3}
    monkeypatch.setattr(outil, "tete_git", lambda: "essai")
    monkeypatch.setattr(outil, "valeur_de_la_table", lambda nom: table[nom])
    monkeypatch.setattr(outil, "point_de_grille", lambda lam: courbe[lam])
    return courbe, table


def _remplir(outil, courbe, valeur_de, tenu_de=lambda lam: True):
    for lam in outil.GRILLE + outil.GRILLE_MONOTONIE:
        courbe[lam] = _point(outil, lam, valeur_de(lam), tenu_de(lam))


def test_main_code_0_tenu(outil, grille_substituee, capsys):
    courbe, table = grille_substituee
    _remplir(outil, courbe, lambda lam: outil.BORNE_BALL + (0.5 if lam < 1.0 else -0.5))
    table["lambda_e"] = 1.0
    assert outil.main(["--grille", "--strict"]) == 0
    assert "Verdict : tenu" in capsys.readouterr().out


def test_main_code_1_non_tenu(outil, grille_substituee, capsys):
    courbe, _ = grille_substituee
    _remplir(outil, courbe, lambda lam: outil.BORNE_BALL + (0.5 if lam < 1.0 else -0.5))
    assert outil.main(["--grille", "--strict"]) == 1  # table à 0,3 ≠ λ retenu 1,0
    assert outil.main(["--grille"]) == 0  # sans --strict, toujours 0
    _remplir(outil, courbe, lambda lam: outil.BORNE_BALL + 1.0)
    assert outil.main(["--grille", "--strict"]) == 1
    assert "aucun point de G′" in capsys.readouterr().out


def test_main_code_2_non_concluant(outil, grille_substituee, capsys):
    courbe, table = grille_substituee
    # non-monotonie : la courbe repasse au-dessus de la borne dans le contrôle M
    _remplir(outil, courbe, lambda lam: outil.BORNE_BALL + (0.5 if lam < 1.0 or lam == 7.0 else -0.5))
    assert outil.main(["--grille", "--strict"]) == 2
    assert "courbe non monotone, remontée aux points [7.0]" in capsys.readouterr().out
    # contrôle R en échec en un point
    _remplir(outil, courbe, lambda lam: outil.BORNE_BALL - 0.5, lambda lam: lam != 2.0)
    table["lambda_e"] = 0.2
    assert outil.main(["--grille", "--strict"]) == 2
    assert "contrôle R en échec : [2.0]" in capsys.readouterr().out
    # point retenu au-delà de 4 : seul M tient la borne
    _remplir(outil, courbe, lambda lam: outil.BORNE_BALL + (0.5 if lam <= 4.0 else -0.5))
    assert outil.main(["--grille", "--strict"]) == 2
    assert "> 4, aucun point de G′" in capsys.readouterr().out


def test_verdict_tenu_qualifie_par_c4_bis(outil):
    """C4 bis, publié sans seuil : une branche de sensibilité au-dessus de la borne qualifie le verdict tenu,
    sans le changer."""
    assert outil.verdict_tenu([]) == "tenu"
    assert outil.verdict_tenu(["a_π ×2"]) == "tenu, non robuste à a_π ×2"
    # libellé publié mot pour mot (fiche de la banque centrale, annotation du 02/12/2026)
    assert outil.verdict_tenu(["a_π ×2", "a_I ×2"]) == "tenu, non robuste à a_π ×2 et a_I ×2"
    assert outil.verdict_tenu(["a_π ×0.5", "a_π ×2", "a_I ×2"]) == "tenu, non robuste à a_π ×0.5, a_π ×2 et a_I ×2"
    assert [outil.LIBELLES_TYPOGRAPHIQUES[nom] for nom, _ in outil.BRANCHES_DE_SENSIBILITE] == [
        "a_π", "a_π", "a_I", "a_I"]


def test_verdict_de_la_courbe_publiee_retient_lambda_e_de_la_table(outil):
    """Le verdict « λ_e de la table = λ retenu par la courbe publiée » de `executer_defaut` est tenu à λ_e de
    la table, et à lui seul parmi ses voisins de G′."""
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    assert outil.retenu_par_la_courbe_publiee(lam)
    assert not outil.retenu_par_la_courbe_publiee(lam + 0.1)


def test_verdict_de_la_courbe_publiee_exige_les_conditions_de_c3(outil, monkeypatch):
    """Le verdict « λ_e de la table = λ retenu par la courbe publiée » de `executer_defaut` exige, comme le
    verdict tenu de `--grille`, une courbe sans remontée (M1) et un λ retenu au plus `LAMBDA_MAXIMAL`."""
    # remontée sous la borne, sans effet sur le point retenu (2,7, premier franchissement) : refusé
    monkeypatch.setattr(outil, "COURBE_PUBLIEE", ((0.2, 5.0), (2.7, 2.9), (3.0, 2.5), (3.1, 2.8)))
    assert outil.regle(outil.COURBE_PUBLIEE) == (2.7, 2.7) and outil.remontees(outil.COURBE_PUBLIEE) == [3.1]
    assert not outil.retenu_par_la_courbe_publiee(2.7)
    # seul le contrôle M tient la borne : λ retenu 5 > 4, refusé
    monkeypatch.setattr(outil, "COURBE_PUBLIEE", ((0.2, 5.0), (4.0, 3.0), (5.0, 2.0), (6.0, 1.0)))
    assert outil.regle(outil.COURBE_PUBLIEE) == (5.0, 5.0) and outil.remontees(outil.COURBE_PUBLIEE) == []
    assert not outil.retenu_par_la_courbe_publiee(5.0)


def test_main_code_2_courbe_non_monotone_au_point_retenu_inchange(outil, grille_substituee, monkeypatch, capsys):
    """M1 (C3, courbe non monotone, cas d'arrêt) : la courbe adverse remonte de 3,0 à 3,1 sous la borne, sans
    changer le point retenu (2,7, premier franchissement) ; le verdict est non concluant (code 2), non « tenu »."""
    courbe, table = grille_substituee
    adverse = {0.2: 5.0, 2.7: 2.9, 3.0: 2.5, 3.1: 2.8}
    monkeypatch.setattr(outil, "GRILLE", tuple(adverse))
    for lam, valeur in adverse.items():
        courbe[lam] = _point(outil, lam, valeur)
    for lam in outil.GRILLE_MONOTONIE:
        courbe[lam] = _point(outil, lam, 2.0)
    table["lambda_e"] = 2.7
    points = sorted((lam, p["ball"].valeur) for lam, p in courbe.items())
    assert outil.regle(points) == (2.7, 2.7) and outil.remontees(points) == [3.1]
    assert outil.main(["--grille", "--strict"]) == 2
    sortie = capsys.readouterr().out
    assert "Verdict : non concluant (courbe non monotone, remontée aux points [3.1]" in sortie
    assert "Verdict : tenu" not in sortie


def test_main_code_2_sur_refus_type_seulement(outil, monkeypatch, capsys):
    """Un refus typé (outil de S1, script de l'état stationnaire, couche des scénarios, noyau, moteur,
    `MesureRefusee` de l'outil) est
    non concluant ; toute autre exception, `ValueError` non identifiée comprise (m-d), est un défaut de l'outil
    et remonte."""
    socle, lin, _ = outil.modules()
    for refus in (lin.RacineNonAttribuable("essai"), ArretMoteur("essai"), ArretNoyau("essai"),
                  socle.script().HorsDomaine("essai"), socle.script().ReferenceNonPubliee(0.02, 12, -1e-3),
                  EtatStationnaireInexistant((ConditionViolee("essai", 0.0, "essai"),)),
                  NormalisationHorsDomaine("essai"),
                  EchelleNonRepresentable(Normalisation(1.0, 1.0, 1.0), "essai", float("nan")),
                  outil.MesureRefusee("essai")):
        def lever(strict, refus=refus):
            raise refus
        monkeypatch.setattr(outil, "executer_defaut", lever)
        assert outil.main(["--strict"]) == 2
        assert "Verdict : non concluant" in capsys.readouterr().out

    for defaut in (KeyError("défaut de l'outil"), ValueError("défaut de l'outil")):
        def lever_defaut(strict, defaut=defaut):
            raise defaut
        monkeypatch.setattr(outil, "executer_defaut", lever_defaut)
        with pytest.raises(type(defaut)):
            outil.main(["--strict"])


def test_sources_de_mesure_refusee(outil):
    """m-d : les refus de l'outil sont typés (`MesureRefusee`), jamais une `ValueError` nue."""
    assert not issubclass(outil.MesureRefusee, ValueError)
    for rayon in (0.0, 1.0, 1.5):
        with pytest.raises(outil.MesureRefusee, match="aucun horizon"):
            outil.horizon(rayon)
    assert outil.horizon(0.5) == (1.0, outil.H_MIN)


# --------------------------------------------------------------------------
# Mode identifié D5 : règle révisée de façon prospective (décision du mainteneur du 02/12/2026)
# --------------------------------------------------------------------------

_NOMS_D5 = ("B_Bk", "K_vol", "K", "L", "r_hat_etoile", "W", "ti", "D_H")


def _lecture_d5(outil, valeurs):
    """Lecture substituée : jacobienne diagonale par blocs de valeurs propres `valeurs` (une paire complexe
    donnée par son représentant de partie imaginaire > 0), base mélangée par une matrice fixe ;
    `restantes` triées par `trier` de l'outil de S1."""
    _, lin, _ = outil.modules()
    blocs, propres = [], []
    for z in valeurs:
        z = complex(z)
        if z.imag == 0.0:
            blocs.append(np.array([[z.real]]))
            propres.append(z)
        else:
            blocs.append(np.array([[z.real, -z.imag], [z.imag, z.real]]))
            propres += [z, z.conjugate()]
    n = sum(len(b) for b in blocs)
    assert n == len(_NOMS_D5)
    d = np.zeros((n, n))
    i = 0
    for b in blocs:
        d[i:i + len(b), i:i + len(b)] = b
        i += len(b)
    t = np.eye(n) + 0.1 * np.triu(np.ones((n, n)), 1)
    jac = t @ d @ np.linalg.inv(t)
    li = types.SimpleNamespace(noms=_NOMS_D5, jacobienne=lambda regime: jac)
    lecture = types.SimpleNamespace(restantes=lin.trier(propres))
    return types.SimpleNamespace(linearisation=li, lectures={"baisse": lecture})


# Racines restantes mesurées à π̄ = 2 %, régime de baisse (arrondies) : référence ; λ_ti ×0,5 (D5 coalescé
# avec sa voisine réelle) ; λ_ti ×2 (D5 réel dominant, paire voisine sous lui).
_REFERENCE = (0.997017 + 0.003802j, 0.996215, 0.995387, 0.986005 + 0.027749j, 0.896668, 0.5)
_COALESCE = (0.997693 + 0.001972j, 0.995343 + 0.000590j, 0.985864 + 0.027751j, 0.897148, 0.5)
_TI_X2 = (0.996584, 0.996450 + 0.006176j, 0.995248, 0.986301 + 0.027748j, 0.895685, 0.5)


def test_d5_a_la_reference_racine_reelle_et_suivante_hors_d5(outil):
    """À la référence, D5 est la plus grande racine réelle positive restante (règle antérieure inchangée) ;
    la racine suivante est sa voisine réelle, et non D5 lui-même (libellé « seconde racine » corrigé)."""
    lec = _lecture_d5(outil, _REFERENCE)
    fenetre = outil.fenetre_d5(lec, "baisse")
    s = 0.996215 - 0.995387
    assert (fenetre.bas, fenetre.haut, fenetre.separation) == pytest.approx(
        (0.995387 - s, 0.996215 + s, s), abs=1e-12)
    d5 = outil.mode_d5(lec, "baisse", None)  # à la référence, D5 s'identifie sans fenêtre
    assert d5.valeur == pytest.approx(0.996215, abs=1e-9) and d5.paire is None
    assert d5.suivante == pytest.approx(0.995387, abs=1e-9)
    assert set(d5.charges) == {"droite", "gauche"} and d5.conditionnement >= 1.0
    assert outil.publication_d5(d5) == f"{d5.valeur:.8f}"


def test_d5_coalesce_publie_en_paire_et_non_la_racine_reelle_lointaine(outil):
    """Propriété : si D5 et sa voisine réelle ont coalescé (aucune racine réelle positive dans la fenêtre lue à
    la référence), D5 est la paire restante de la fenêtre hors de la paire dominante, publiée (module,
    argument) avec sa mention ; jamais la plus grande racine réelle positive restante (0,897), hors fenêtre."""
    fenetre = outil.fenetre_d5(_lecture_d5(outil, _REFERENCE), "baisse")
    d5 = outil.mode_d5(_lecture_d5(outil, _COALESCE), "baisse", fenetre)
    assert d5.valeur is None
    assert d5.paire == pytest.approx(0.995343 + 0.000590j, abs=1e-9)
    assert fenetre.bas <= abs(d5.paire) <= fenetre.haut and abs(d5.paire.imag) <= fenetre.separation
    assert d5.suivante == pytest.approx(0.985864 + 0.027751j, abs=1e-9)
    texte = outil.publication_d5(d5)
    assert outil.MENTION_COALESCENCE in texte and f"{abs(d5.paire):.8f}" in texte
    assert f"{np.angle(d5.paire):.8f}" in texte and "0,897" not in texte and "0.897" not in texte


def test_d5_reel_dans_la_fenetre_l_emporte_sur_une_paire_voisine(outil):
    """Propriété : une racine réelle positive restante dans la fenêtre reste D5, même si une paire voisine y
    est aussi (λ_ti ×2) ; la paire est publiée comme racine suivante. Sans racine réelle ni paire dans la
    fenêtre, D5 n'est pas identifié."""
    fenetre = outil.fenetre_d5(_lecture_d5(outil, _REFERENCE), "baisse")
    d5 = outil.mode_d5(_lecture_d5(outil, _TI_X2), "baisse", fenetre)
    assert d5.valeur == pytest.approx(0.996584, abs=1e-9) and d5.paire is None
    assert d5.suivante == pytest.approx(0.996450 + 0.006176j, abs=1e-9)
    loin = (0.997017 + 0.003802j, 0.95 + 0.01j, 0.986005 + 0.027749j, 0.896668, -0.5)
    d5 = outil.mode_d5(_lecture_d5(outil, loin), "baisse", fenetre)
    assert d5.valeur is None and d5.paire is None and outil.publication_d5(d5) == "non identifié"
    assert outil.fenetre_d5(_lecture_d5(outil, loin), "baisse") is None  # une seule racine réelle positive


def test_d5_garde_de_coalescence_ecarte_une_paire_etrangere_de_la_fenetre(outil):
    """Propriété (garde de coalescence, décision du mainteneur du 02/12/2026) : dans une fenêtre large, une
    paire de partie imaginaire supérieure à s (paire étrangère, de type 0,986 ± 0,028i) n'est pas retenue
    comme D5 coalescé ; une paire de même module et de partie imaginaire au plus s l'est."""
    reference = (0.997017 + 0.003802j, 0.996, 0.97, 0.986005 + 0.027749j, 0.896668, 0.5)
    fenetre = outil.fenetre_d5(_lecture_d5(outil, reference), "baisse")
    assert fenetre.separation == pytest.approx(0.026, abs=1e-12)
    etrangere = 0.986 + 0.028j
    assert fenetre.bas <= abs(etrangere) <= fenetre.haut and etrangere.imag > fenetre.separation
    branche = (0.997017 + 0.003802j, etrangere, 0.896668, 0.6, 0.5, 0.4)
    d5 = outil.mode_d5(_lecture_d5(outil, branche), "baisse", fenetre)
    assert d5.valeur is None and d5.paire is None and outil.publication_d5(d5) == "non identifié"
    coalescee = 0.986 + 0.02j
    branche = (0.997017 + 0.003802j, etrangere, coalescee, 0.896668, 0.5)
    d5 = outil.mode_d5(_lecture_d5(outil, branche), "baisse", fenetre)
    assert d5.paire == pytest.approx(coalescee, abs=1e-9)


def test_d5_sans_voisine_reelle_a_la_reference(outil):
    """Propriété : sans voisine réelle à la référence, la fenêtre n'est pas définie (« — ») ; D5 s'identifie
    à la référence et sur une branche par la règle réelle, et aucune paire n'est retenue comme coalescée."""
    reference = (0.997017 + 0.003802j, 0.996215, 0.986005 + 0.027749j, 0.995 + 0.0005j, -0.5)
    lec = _lecture_d5(outil, reference)
    assert outil.fenetre_d5(lec, "baisse") is None
    d5 = outil.mode_d5(lec, "baisse", None)
    assert d5.valeur == pytest.approx(0.996215, abs=1e-9)
    branche = (0.997017 + 0.003802j, 0.995343 + 0.000590j, 0.985864 + 0.027751j, 0.6, 0.5)
    d5 = outil.mode_d5(_lecture_d5(outil, branche), "baisse", None)
    assert d5.valeur == pytest.approx(0.6, abs=1e-9) and d5.paire is None


def test_d5_separation_nulle_a_la_reference(outil):
    """Propriété : si D5 et sa voisine réelle sont confondus à la référence (s = 0), la fenêtre n'est pas
    définie ; D5 reste identifié par la règle réelle, à la référence comme sur une branche coalescée."""
    reference = (0.997017 + 0.003802j, 0.996215, 0.996215, 0.986005 + 0.027749j, 0.896668, 0.5)
    lec = _lecture_d5(outil, reference)
    assert outil.fenetre_d5(lec, "baisse") is None
    assert outil.mode_d5(lec, "baisse", None).valeur == pytest.approx(0.996215, abs=1e-9)
    d5 = outil.mode_d5(_lecture_d5(outil, _COALESCE), "baisse", None)
    assert d5.valeur == pytest.approx(0.897148, abs=1e-9) and d5.paire is None

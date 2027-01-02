"""Tests de l'outil `outils/ratio_de_sacrifice.py` (#163, rang 4 de la ligne 15 bis), sans trajectoire.

- Liaison au texte (P242, étendue) : chaque valeur de `VALEURS_PUBLIEES` (λ_e retenu, SR_U, SR_Y et
  SR_Y^Ball à π̄₀ = 2 %, SR_Y^Ball sous la lecture D à λ_e = 2,3, 2,4 et 2,5) figure hors de `\\barre{…}`
  dans sa section de la spécification : λ_e dans la cellule de valeur de sa ligne de `tab:calibration`,
  les trois ratios dans la section de l'anticipation (`sec:banque_centrale-anticipation`), les trois
  valeurs de la lecture D dans le texte de la section de la calibration (`sec:calibration`) ; la
  reproduction est vérifiée par `tests/invariants/test_ratio_de_sacrifice.py`.
- λ_e de la table tient la borne, et est le λ retenu par la règle C3 (échec attendu, #322), sur la courbe
  publiée par la dernière exécution de
  `--grille` (`COURBE_PUBLIEE`), sans réexécuter la grille ; la courbe couvre G′ puis le contrôle de
  monotonie M exactement, et le λ retenu est le premier point qui tient la borne de Ball (1994), 2,92 %
  (aucune non-monotonie), dans G′.
- Dépassement des grandeurs de `jeu`, refus de la forme linéaire sur un mode nominal quasi double et codes
  de sortie de `main` (0, 1, 2 ; refus typés seulement), par substitution.
- Règle du creux de SR_Y^Ball par appel direct (`creux`) : refus « non concluant » sur une inflation
  tendancielle artificielle sans creux ; creux local et règle de repli reconnus ; seuil lu sur le pic
  x_stat, non sur TI_−1 (lecture C, M38, #244) ; creux strictement sous ses 12 voisins de chaque côté ;
  cas limites (#261, point 2) : TI égale au seuil retenue, deux minima voisins de même valeur sans creux
  local (repli), aucun creux local avant le tour 13 ni à moins de 12 tours de la fin.
- Plateau (#261, point 3) : `controler_le_plateau` refuse un glissement du registre des prix antérieur au
  choc (s ∈ [−12 ; −1]) à plus de 1e−9 point de x_stat, ne contrôle pas x_0 ; `mesurer` l'applique à la
  trajectoire choquée avant toute grandeur, et le refus est non concluant (code 2) sous `--strict`.
- Refus typé de la mesure d'une valeur liée de la lecture D (#261), par substitution : publié sur sa ligne,
  « non concluant », valeur déclarée non reproduite ; code de sortie et verdicts inchangés.
- Lecture D (lettre de Ball, P534, #261, point 1) sur des trajectoires artificielles : TI prolongée égale à
  TI aux pas t ≥ −1 ; pic strict de TI prolongée avant le creux de la lecture C, creux non relu sur le pic,
  dénominateur TI_{t_p} − TI_{t_c}, droite depuis (t_p ; 0) ; aucun pic : non concluant, sans repli.
- Pic de SR_Y^Ball (lecture C, M38, #244) par appel direct (`sr_y_ball`, `sr_y_ball_b`) sur des
  trajectoires artificielles : pic au dernier pas du plateau de TI (−14), de valeur x_stat ; droite de
  tendance de la production depuis ce pas ; lecture B (robustesse) ancrée au pas −1, même creux et même
  dénominateur ; part du numérateur après le creux (t_c + 1 à t_c + 12) recalculée sous les deux lectures.
- Règle de choix (`regle`) sur des courbes artificielles : non-monotonie signalée, aucun point ; une
  courbe qui remonte est non concluante même au point retenu inchangé (M1).
- Mode identifié D5 sur des lectures substituées (règle révisée le 02/12/2026) : racine réelle à la
  référence, paire publiée si D5 a coalescé avec sa voisine réelle, racine suivante hors D5 ; coalescence
  décidée par la position de la racine réelle par rapport à la fenêtre, non par son absence (#261, point 5).
"""

import importlib.util
import math
import re
import sys
import types
from pathlib import Path

import numpy as np
import pytest
import republication as rep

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
        outil.SECTION_CALIBRATION] + [outil.SECTION_ANTICIPATION] * 3 + [outil.SECTION_CALIBRATION_TEXTE] * 3
    assert [(categorie, lam) for *_, categorie, lam in outil.VALEURS_PUBLIEES] == [
        ("P", None)] + [("T", None)] * 3 + [("D", 2.3), ("D", 2.4), ("D", 2.5)]
    manquantes = []
    for section, grandeur, publie, _, categorie, _ in outil.VALEURS_PUBLIEES:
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


# Clauses de la courbe publiée, une par test (#338, critère 8) : celles que la courbe avec rappel de dette ne tient pas (borne,
# remontée, λ retenu) sont en échec attendu, renvoi à #322 ; les autres restent
# ordinaires. La courbe est remesurée autour de la borne par `tests/invariants/test_ratio_de_sacrifice.py`. Chaque clause nomme
# d'avance le seul écart admis, celui de la courbe mesurée le 01/01/2027 : sous `C3_EN_ATTENTE`, tout autre échoue hors de la marque.
# Ces valeurs reconnaissent la cause de l'échec : aucune n'est un candidat pour λ_e, la règle C3 étant alors non concluante (P688).
C3_EN_ATTENTE = pytest.mark.xfail(strict=True, raises=rep.EnAttente, reason=(
    "#322 : borne ou règle C3 de M37 non tenue ; recalage unique de λ_e (P688). Ni 3,3 ni 0,2 n'est un candidat pour λ_e"))
SR_Y_BALL_ADMIS, RETENU_ET_PREMIER_ADMIS, REMONTEES_ADMISES = 3.180941, (3.3, 0.2), [0.3, 0.4]
RETENU_ADMIS = 3.3  # λ retenu sur la courbe publiée


def _clause(tenue, obtenu, admis):
    """Passe si la clause est `tenue` ; sinon `EnAttente` au seul écart admis, échec ordinaire à tout autre."""
    if not tenue:
        assert obtenu == admis, f"clause de C3 non tenue, et l'écart {obtenu!r} n'est pas celui admis, {admis!r}"
        raise rep.EnAttente(f"clause de C3 non tenue : {obtenu!r}")


def test_courbe_publiee_complete_et_finie(outil):
    """`COURBE_PUBLIEE` couvre G′ puis M exactement, chaque point fini."""
    assert [x for x, _ in outil.COURBE_PUBLIEE] == list(outil.GRILLE + outil.GRILLE_MONOTONIE)
    assert all(math.isfinite(s) for _, s in outil.COURBE_PUBLIEE)


def test_lambda_e_de_la_table_egal_a_celui_du_script_et_dans_la_grille(outil):
    """λ_e de la table, égal à celui du script (H3.3), est dans G′ et au plus `LAMBDA_MAXIMAL`."""
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    assert lam in outil.GRILLE and lam <= outil.LAMBDA_MAXIMAL
    script = _charger("etat_stationnaire", RACINE / "outils" / "etat_stationnaire.py")
    assert script.Parametres().lambda_e == lam


@C3_EN_ATTENTE
def test_lambda_e_de_la_table_tient_la_borne_sur_la_courbe_publiee(outil):
    """Borne (C2), séparée de la règle de choix : SR_Y^Ball de la courbe, à λ_e de la table, est sous la borne."""
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    valeur = dict(outil.COURBE_PUBLIEE)[lam]
    _clause(valeur <= outil.BORNE_BALL, valeur, SR_Y_BALL_ADMIS)


@C3_EN_ATTENTE
def test_lambda_e_de_la_table_au_moins_egal_au_premier_point_qui_tient_la_borne(outil):
    """λ retenu par la règle C3 = premier point qui tient la borne, au plus λ_e de la table."""
    retenu, premier = outil.regle(outil.COURBE_PUBLIEE)
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    _clause(premier is not None and retenu == premier <= lam, (retenu, premier), RETENU_ET_PREMIER_ADMIS)


@C3_EN_ATTENTE
def test_courbe_publiee_sans_remontee(outil):
    """Aucune remontée : pas d'arrêt de C3 (M1)."""
    remontees = outil.remontees(outil.COURBE_PUBLIEE)
    _clause(remontees == [], remontees, REMONTEES_ADMISES)


@C3_EN_ATTENTE
def test_lambda_e_de_la_table_retenu_par_la_regle_de_choix(outil):
    """Règle de choix (C3) : λ_e de la table = λ retenu."""
    retenu, _ = outil.regle(outil.COURBE_PUBLIEE)
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    _clause(retenu == lam, retenu, RETENU_ADMIS)


def test_courbe_publiee_point_retenu_dans_g_prime(outil):
    """Indépendamment de la table : le λ retenu par la règle C3 est dans G′ et au plus `LAMBDA_MAXIMAL`. Sous une courbe qui remonte,
    ce point n'est pas un candidat pour λ_e (P688) : la règle est alors non concluante (M1)."""
    retenu, _ = outil.regle(outil.COURBE_PUBLIEE)
    assert retenu in outil.GRILLE and retenu <= outil.LAMBDA_MAXIMAL


@C3_EN_ATTENTE
def test_courbe_publiee_point_retenu_premier_sous_la_borne(outil):
    """Clause de C3 : le λ retenu est le premier point sous la borne ; une courbe qui passe sous elle, remonte puis repasse, échoue."""
    retenu, premier = outil.regle(outil.COURBE_PUBLIEE)
    _clause(premier is not None and retenu == premier, (retenu, premier), RETENU_ET_PREMIER_ADMIS)


@pytest.mark.parametrize("tenue, obtenu, leve", [(True, 1, None), (False, 2, rep.EnAttente), (False, 3, AssertionError)])
def test_clause_de_c3_n_admet_que_l_ecart_nomme(tenue, obtenu, leve):
    """`_clause` : tenue, elle passe ; à l'écart admis, `EnAttente`, seule exception que couvre `C3_EN_ATTENTE` ; sinon échec ordinaire."""
    if leve is None:
        return _clause(tenue, obtenu, 2)
    with pytest.raises(AssertionError) as erreur:
        _clause(tenue, obtenu, 2)
    assert type(erreur.value) is leve


def test_litteral_sans_valeur_de_la_lecture_d(outil):
    """#340 : « sans valeur sous la lettre de Ball » concorde avec une mesure sans valeur, et avec elle seule ; un nombre
    publié ne concorde jamais avec elle. Le motif lit ce littéral dans le texte. Mutation : concordance inconditionnelle."""
    assert [outil.comparer(outil.SANS_VALEUR_D, x)[2] for x in (math.nan, 2.8346, 0.0, math.inf)] == [True] + [False] * 3
    assert not outil.comparer("2,8346", math.nan)[2]
    assert _motif(outil.SANS_VALEUR_D).search("$\\mathit{SR}$ est sans valeur sous la lettre de Ball à 2,3")


def test_lambda_e_publie_egal_a_la_table(outil):
    lam = PARAMETRES_DE_REFERENCE.banque_centrale.lambda_e.valeur
    (_, _, publie, _, _, _), = [v for v in outil.VALEURS_PUBLIEES if v[4] == "P"]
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


def test_creux_ti_egale_au_seuil_retenue(outil):
    """Propriété (#261, point 2) : TI_{t_c} ≤ x_stat − 0,5 Δ, inégalité large : un V dont le fond vaut
    exactement le seuil (1,5 point pour x_stat = 2) est un creux local. Mutation tuée : « < seuil »."""
    seuil = 2.0 - outil.FRACTION_CREUX * outil.DELTA * 100.0
    assert seuil == 1.5
    v = {t: 2.0 - 0.5 * max(0.0, 1.0 - abs(t - 100) / 20.0) for t in range(80, 121)}
    assert v[100] == seuil
    assert outil.creux(_plateau(v), 2.0) == (100, "creux local")


def test_creux_deux_minima_voisins_egaux_passent_au_repli(outil):
    """Propriété (#261, point 2 ; lecture de la lettre de Ball, déclarée, non tranchée) : deux minima voisins
    de même valeur ne forment pas de creux local (TI_t < TI_s strictement), et la recherche passe au repli,
    premier tour à 0,1 point de x_stat − Δ. Fond plat à 1,0 aux tours 100 et 101 ; repli au premier tour de
    la descente où TI ≤ 1,1. Mutation tuée : « ≤ voisins »."""
    v = {t: min(2.0, 1.0 + 0.05 * (abs(t - 100.5) - 0.5)) for t in range(70, 132)}
    assert v[100] == v[101] == 1.0 and v[99] > 1.0 and v[102] > 1.0
    premier = min(t for t, x in v.items() if abs(x - 1.0) <= outil.TOLERANCE_REPLI)
    t_c, regle = outil.creux(_plateau(v), 2.0)
    assert regle.startswith("repli") and t_c == premier < 100


@pytest.mark.parametrize("fond", ["debut", "fin"])
def test_creux_local_absent_hors_de_la_plage_des_douze_voisins(outil, fond):
    """Propriété (#261, point 2) : aucun creux local avant le tour 13 (le premier candidat a ses 12 voisins
    de gauche à partir de TI_1) ni après dernier − 12 (TI_{t+12} doit exister) ; un V sous le seuil au tour
    12, ou au tour dernier − 11, loin de x_stat − Δ (aucun repli), donne « aucun ». Mutations tuées : boucle
    ouverte au tour 12, ou fermée à dernier − 11."""
    nb = 400
    dernier = nb - 1
    centre = 12 if fond == "debut" else dernier - 11
    v = {t: 2.0 - 0.6 * max(0.0, 1.0 - abs(t - centre) / 10.0) for t in range(nb)}
    ti = _plateau(v, nb)
    assert len(ti) - 2 == dernier and ti[centre + 1] == 1.4 < 2.0 - outil.FRACTION_CREUX * outil.DELTA * 100.0
    assert outil.creux(ti, 2.0) == (None, "aucun")
    temoin = 13 if fond == "debut" else dernier - 12  # même V au premier ou au dernier candidat : retenu
    v = {t: 2.0 - 0.6 * max(0.0, 1.0 - abs(t - temoin) / 10.0) for t in range(nb)}
    assert outil.creux(_plateau(v, nb), 2.0) == (temoin, "creux local")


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


# --------------------------------------------------------------------------
# Plateau et lecture D (#261, points 1 et 3)
# --------------------------------------------------------------------------


def _trajectoires(x, y):
    """Paire artificielle : glissement stationnaire 2 % avant le choc, x_t donnés (points) à partir du tour
    0 ; production choquée `y`, contrôle constant."""
    prix = [1.02 ** (k / 12.0) for k in range(13)]  # P_{−13}, …, P_{−1}
    for xt in x:  # P_t = P_{t−1} (1 + x_t)^{1/n_a}
        prix.append(prix[-1] * (1.0 + xt / 100.0) ** (1.0 / 12.0))
    return _Traj(prix, y), _Traj(prix, [1.0] * len(y))


def _paire_a_bosse(nb=400):
    """Bosse du glissement aux tours 1 à 3 (+4, +8, +4 points), puis V large au tour 70 (fond 1,6 : TI au
    creux ≈ 1,64, au-dessus de x_stat − 0,5 Δ = 1,5 mais sous TI_{t_p} − 0,5 Δ ≈ 2,09) et V au tour 250
    (fond 0,2) ; plat à 2 points entre les deux. TI prolongée culmine strictement au pas −10 ; le creux de
    la lecture C est au tour 250."""
    def v(t, centre, fond, demi):
        return 2.0 - (2.0 - fond) * max(0.0, 1.0 - abs(t - centre) / demi)
    bosse = {1: 6.0, 2: 10.0, 3: 6.0}
    x = [bosse.get(t, min(v(t, 70, 1.6, 70), v(t, 250, 0.2, 40))) for t in range(nb)]
    y = [1.0 - 0.01 * np.sin(np.pi * min(t, 300) / 300) for t in range(nb)]  # d_{t_c+12} ≠ 0
    return _trajectoires(x, y)


def test_inflation_tendancielle_prolongee_egale_a_ti_et_plateau(outil):
    """Propriété : TI prolongée commence au pas −27, égale TI (mêmes termes, même ordre) aux pas t ≥ −1, et
    vaut x_stat à 1 ulp près sur [−27 ; −14] ; `controler_le_plateau` accepte les prix de la trajectoire."""
    choc, _ = _paire_a_bosse()
    ti, x_stat = outil.inflation_tendancielle(choc.prix)
    tp, x_stat_p = outil.inflation_tendancielle_prolongee(choc.prix)
    assert outil.PREMIER_PAS_PROLONGE == -27 and x_stat_p == x_stat
    assert np.array_equal(tp[-1 - outil.PREMIER_PAS_PROLONGE:], ti)
    assert np.all(np.abs(tp[:14] - x_stat) <= np.spacing(x_stat)) and tp[15] != x_stat  # TI_−12 : bosse
    outil.controler_le_plateau(choc.prix)


def _glissements(outil, prix):
    """x_s, s = −12, …, 0, en points (indice s + 12), et x_stat (lu sur P_{−1}/P_{−2})."""
    x = 100.0 * ((prix[1:14] / prix[:13]) ** outil.N_A - 1.0)
    return x, 100.0 * ((prix[12] / prix[11]) ** outil.N_A - 1.0)


def _decale(outil, prix, premier, ecart):
    """Prix P_k, k ≥ `premier` (indice k + 13), multipliés de sorte que x_{premier} augmente de `ecart`
    points et qu'aucun autre glissement ne change."""
    p = np.array(prix, dtype=float)
    x, _ = _glissements(outil, p)
    if premier == -13:  # P_{−13} seul : x_{−12} = (P_{−12}/P_{−13})^{n_a} − 1 change
        base = x[0]
        p[0] /= ((1.0 + (base + ecart) / 100.0) / (1.0 + base / 100.0)) ** (1.0 / outil.N_A)
    else:
        base = x[premier + 12]
        p[premier + 13:] *= ((1.0 + (base + ecart) / 100.0) / (1.0 + base / 100.0)) ** (1.0 / outil.N_A)
    return p


def test_plateau_refuse_un_glissement_anterieur_au_choc_hors_tolerance(outil):
    """Propriété (#261, point 3) : un glissement x_{−12} (P_{−13} perturbé) à 2e−9 point de x_stat est
    refusé (`MesureRefusee`, « plateau ») ; à 5e−10 point, accepté ; x_{−1} (x_stat) déplacé de 2e−9 point,
    refusé ; x_0 seul déplacé d'un point, non refusé (hors du contrôle). Mutations tuées : contrôle de la TI
    remplie (tautologique), fenêtre réduite à [−11 ; −1], fenêtre étendue à x_0, tolérance d'1 ulp,
    registre en NaN accepté."""
    choc, _ = _paire_a_bosse()
    x, x_stat = _glissements(outil, choc.prix)
    assert np.max(np.abs(x[:12] - x_stat)) < 1e-12 and outil.TOLERANCE_PLATEAU == 1e-9
    outil.controler_le_plateau(choc.prix)
    for premier, ecart, refuse in ((-13, 2e-9, True), (-13, 5e-10, False), (-1, 2e-9, True), (0, 1.0, False)):
        prix = _decale(outil, choc.prix, premier, ecart)
        xp, _ = _glissements(outil, prix)
        s = -12 if premier == -13 else premier
        assert xp[s + 12] - x[s + 12] == pytest.approx(ecart, rel=1e-3)  # seul x_s déplacé
        assert np.max(np.abs(np.delete(xp - x, s + 12))) < 1e-12
        if refuse:
            with pytest.raises(outil.MesureRefusee, match="plateau"):
                outil.controler_le_plateau(prix)
        else:
            outil.controler_le_plateau(prix)
    prix = np.array(choc.prix, dtype=float)
    prix[5] = np.nan  # registre non fini : refusé, et non accepté en silence (mutation `ecart > tolérance`)
    with pytest.raises(outil.MesureRefusee, match="plateau"):
        outil.controler_le_plateau(prix)


def _mesurer_substitue(outil, monkeypatch, prix):
    """`mesurer` sur une paire artificielle de prix choqués `prix` ; toute grandeur calculée est relevée."""
    choc, controle = _paire_a_bosse()
    choc.prix = prix
    choc.arret = controle.arret = None
    grandeurs = []

    def relevee(nom):
        def f(*args, **kwargs):
            grandeurs.append(nom)
            raise AssertionError(f"grandeur {nom} calculée avant le contrôle du plateau")
        return f
    monkeypatch.setattr(outil, "construire", lambda pi, valeurs=None: None)
    monkeypatch.setattr(outil, "lecture", lambda branche: types.SimpleNamespace(rayon=0.5))
    monkeypatch.setattr(outil, "paire", lambda branche, nb: (choc, controle))
    for nom in ("parametre_effectif", "forme_lineaire", "sr_u", "sr_y", "sr_y_ball", "sr_y_ball_b",
                "sr_y_ball_d", "identite_bc3"):
        monkeypatch.setattr(outil, nom, relevee(nom))
    return grandeurs


def test_mesurer_controle_le_plateau_avant_toute_grandeur(outil, monkeypatch):
    """`mesurer` applique `controler_le_plateau` aux prix de la trajectoire choquée, avant toute grandeur
    (paramètres effectifs, forme linéaire, ratios) : x_{−12} à 2e−9 point de x_stat est refusé
    (`MesureRefusee`) sans qu'aucune grandeur soit calculée. Mutations tuées : appel retiré, appel après
    les grandeurs, contrôle appliqué au contrôle apparié."""
    prix = _decale(outil, _paire_a_bosse()[0].prix, -13, 2e-9)
    grandeurs = _mesurer_substitue(outil, monkeypatch, prix)
    with pytest.raises(outil.MesureRefusee, match="plateau"):
        outil.mesurer(0.02)
    assert grandeurs == []


def test_main_refus_du_plateau_non_concluant_code_2(outil, monkeypatch, capsys):
    """Un refus du contrôle du plateau, levé dans `mesurer` (sans substitution de `executer_defaut`), est
    non concluant : code 2 sous `--strict`."""
    prix = _decale(outil, _paire_a_bosse()[0].prix, -13, 2e-9)
    _mesurer_substitue(outil, monkeypatch, prix)
    assert outil.main(["--strict"]) == 2
    sortie = capsys.readouterr().out
    assert "Verdict : non concluant (mesure interrompue : MesureRefusee : plateau absent" in sortie


def _courbe_franchissant_en(outil, lam):
    """Courbe artificielle sur G′ et M, strictement décroissante, qui passe sous `BORNE_BALL` entre λ − 0,1 et λ."""
    return tuple((x, outil.BORNE_BALL + 0.1 * (lam - 0.05 - x)) for x in outil.GRILLE + outil.GRILLE_MONOTONIE)


def _defaut_substitue(outil, monkeypatch, refus_a=None, courbe=None):
    """`executer_defaut` sur des mesures artificielles, égales aux valeurs publiées (aucune trajectoire, aucune lecture de S1), sous une
    borne posée juste au-dessus d'elles sauf si l'appelant en a déjà posé une : λ_e de la
    table 2,5, retenu par la courbe publiée sauf si l'appelant donne une autre `courbe` (fonction de l'outil, lue une fois la borne
    posée), contrôles tenus, aucune branche de sensibilité ni point de D5 ; la mesure à λ_e = `refus_a`
    lève `refus_a[1]`. Rend la sortie de `executer_defaut(strict=True)` et son code."""
    sr_u, sr_y, sr_ball = (float(publie.replace(",", ".")) for *_, publie, _, categorie, _ in outil.VALEURS_PUBLIEES if categorie == "T")
    if outil.BORNE_BALL == 2.92:
        monkeypatch.setattr(outil, "BORNE_BALL", sr_ball + 0.06)

    def ball(valeur):
        return outil.Ball(100, "creux local", -9, 2.0, 1.0, 1.0, 1.0, 0.1, valeur)

    def mesurer(pi, valeurs=None, *, avec_lineaire=True):
        lam = (valeurs or {}).get("lambda_e", 2.5)
        if refus_a is not None and lam == refus_a[0]:
            raise refus_a[1]
        return types.SimpleNamespace(
            pi=pi, parametres={"lambda_e": lam}, sr_u=sr_u, sr_y=sr_y, ball=ball(sr_ball), ball_d=ball(2.9),
            lineaire={outil.REGIME_DU_CRITERE: types.SimpleNamespace(infini=2.58)})
    monkeypatch.setattr(outil, "tete_git", lambda: "essai")
    monkeypatch.setattr(outil, "valeur_de_la_table", lambda nom: {"lambda_e": 2.5}[nom])
    monkeypatch.setattr(outil, "mesurer", mesurer)
    monkeypatch.setattr(outil, "publier_mesure", lambda m: [("R0 : essai", True)])
    monkeypatch.setattr(outil, "controles", lambda m: [("R0 : essai", True)])
    monkeypatch.setattr(outil, "COURBE_PUBLIEE", _courbe_franchissant_en(outil, 2.5) if courbe is None else courbe(outil))
    monkeypatch.setattr(outil, "BRANCHES_DE_SENSIBILITE", ())
    monkeypatch.setattr(outil, "POINTS_PI_D5", ())
    return outil.executer_defaut(True)


def test_refus_type_de_la_lecture_d_publie_sans_effet_sur_code_et_verdicts(outil, monkeypatch, capsys):
    """#261 : la lecture D est hors de tout verdict et de tout code de sortie ; un refus typé de la mesure
    à λ_e = 2,3 (`MesureRefusee`, `ArretMoteur`, `LinearisationRefusee`) est publié sur sa ligne, « non
    concluant », la valeur liée déclarée non reproduite ; code de sortie et verdicts identiques à ceux de
    l'exécution sans refus, et la ligne de λ_e = 2,4 toujours publiée. Mutation tuée : refus non rattrapé
    dans `publier_lecture_d` (il remontait à `main` : toute la commande « non concluante »)."""
    def verdicts(sortie):
        return sortie[sortie.index("Verdicts (π̄₀ = 2 %) :"):]
    code_sans = _defaut_substitue(outil, monkeypatch)
    sans = capsys.readouterr().out
    assert code_sans == 0 and "non concluant" not in sans
    _, lin, _ = outil.modules()
    for refus in (outil.MesureRefusee("plateau absent : essai"), ArretMoteur("essai"),
                  lin.LinearisationRefusee("essai")):
        code = _defaut_substitue(outil, monkeypatch, (2.3, refus))
        sortie = capsys.readouterr().out
        assert code == code_sans and verdicts(sortie) == verdicts(sans)
        lignes = [ligne for ligne in sortie.splitlines() if "lecture D, %" in ligne]
        assert len(lignes) == 3, lignes
        assert lignes[0].endswith(f"lecture D à λ_e = 2.3 : non concluant ({type(refus).__name__} : {refus}) ; "
                                  "non reproduite"), lignes[0]
        assert "λ_e = 2,4" in lignes[1] and "mesurée 2.900000" in lignes[1]


def test_lecture_d_pic_strict_de_ti_prolongee_creux_de_la_lecture_c(outil):
    """Propriété (lecture D, P534, #261, point 1) : t_p est le dernier pas avant t_c strictement au-dessus
    de ses 12 voisins de chaque côté sur TI prolongée (−10 ici, de valeur TI_{−10} > x_stat) ; t_c est celui
    de la lecture C (250, seuil x_stat − 0,5 Δ), non relu sur TI_{t_p} (qui retiendrait le V du tour 70) ;
    dénominateur TI_{t_p} − TI_{t_c} ; numérateur sur la droite de (t_p ; 0) à (t_c + 12 ; d_{t_c+12})
    (recalcul direct). Mutations tuées : creux relu sur le pic, dénominateur x_stat − TI_{t_c}, droite
    ancrée au pas −1 ou −14, pic non strict (« ≥ » : plateau tardif à 2 points)."""
    choc, controle = _paire_a_bosse()
    tp, x_stat = outil.inflation_tendancielle_prolongee(choc.prix)
    c, d = outil.sr_y_ball(choc, controle), outil.sr_y_ball_d(choc, controle)
    assert c.t_c == d.t_c == 250 and (d.t_c, d.regle, d.ti_creux) == (c.t_c, c.regle, c.ti_creux)
    assert d.pas_du_pic == -10 and outil.pic_d(tp, d.t_c) == -10
    i = d.pas_du_pic + 27
    assert all(tp[i] > tp[j] for j in range(i - 12, i + 13) if j != i)
    assert d.ti_pic == tp[i] > x_stat + 0.5 and outil.creux(tp[26:], d.ti_pic)[0] == 70  # relu : V du tour 70
    assert d.denominateur == d.ti_pic - d.ti_creux
    fin = d.t_c + outil.DEMI_FENETRE_CREUX
    dd = np.concatenate([np.zeros(10), np.log(choc.y[:fin + 1] / controle.y[:fin + 1])])  # t = −10, …, fin
    ecarts = [dd[-1] * k / (fin + 10) - dd[k] for k in range(1, fin + 11)]
    assert d.numerateur == pytest.approx(100.0 * sum(ecarts) / outil.N_A, rel=1e-12)
    assert d.numerateur not in (c.numerateur, outil.sr_y_ball_b(choc, controle).numerateur)
    assert d.valeur == pytest.approx(d.numerateur / d.denominateur, rel=1e-15)
    assert d.part_apres_creux == pytest.approx(_part_apres_creux(choc, controle, d.t_c, -10), rel=1e-12)


def test_pic_d_dernier_pic_strict_avant_le_creux(outil):
    """Propriété (lecture D, règle « dernier pic avant t_c ») : TI prolongée synthétique à deux bosses
    strictes, aux pas 10 (la plus haute) et 60 ; avant t_c = 100, le pic est 60, le dernier, non 10 ni le
    plus haut ; avant t_c = 60 (pic à t_c exclu), il est 10 ; avant t_c = 10, aucun. Mutations tuées :
    premier pic au lieu du dernier, pic le plus haut, pic à t_c admis."""
    ti = np.zeros(200)  # pas −27, …, 172
    ti[10 - outil.PREMIER_PAS_PROLONGE] = 1.0
    ti[60 - outil.PREMIER_PAS_PROLONGE] = 0.5
    assert outil.pic_d(ti, 100) == 60
    assert outil.pic_d(ti, 60) == 10
    assert outil.pic_d(ti, 10) is None


def test_lecture_d_aucun_pic_non_concluant_sans_repli(outil):
    """Propriété (règle « aucun pic », sans repli) : TI prolongée plate puis décroissante avant le creux
    (aucune bosse) : aucun pic strict, `pas_du_pic` None et SR_Y^Ball sous D non fini, alors que la lecture
    C a une valeur. Mutation tuée : repli sur le pic de la lecture C (−14, x_stat)."""
    choc, controle = _paire_artificielle()
    c, d = outil.sr_y_ball(choc, controle), outil.sr_y_ball_d(choc, controle)
    assert np.isfinite(c.valeur) and d.t_c == c.t_c
    assert d.pas_du_pic is None and np.isnan(d.valeur) and np.isnan(d.denominateur)
    assert "aucun pic" in outil.texte_lecture_d(d, c)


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
    monkeypatch.setattr(outil, "modules", lambda: (None, faux_lin, None))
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
    ball_d = outil.Ball(100, "creux local", -9, 2.0, 1.0, 1.0, valeur, 0.1, valeur)
    return {"lambda": lam, "H": 720, "rayon": 0.99, "ball": ball, "ball_b": ball_b, "ball_d": ball_d,
            "sr_u": 1.0, "sr_y": 1.0,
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
    courbe, table = grille_substituee
    _remplir(outil, courbe, lambda lam: outil.BORNE_BALL + (0.5 if lam < 1.0 else -0.5))
    assert outil.main(["--grille", "--strict"]) == 1  # table à 0,3 ≠ λ retenu 1,0
    sortie = capsys.readouterr().out
    assert "Borne (C2) : SR_Y^Ball = 3.4200 % pour 2.92 % au plus à λ_e = 0.3 : non tenu\n" in sortie
    assert "Règle de choix (C3) : λ_e de la table 0.3, λ retenu 1 : non tenu\n" in sortie
    table["lambda_e"] = 2.5  # borne tenue, règle de choix non tenue
    assert outil.main(["--grille", "--strict"]) == 1
    assert "Borne (C2) : SR_Y^Ball = 2.4200 % pour 2.92 % au plus à λ_e = 2.5 : tenu\n" in capsys.readouterr().out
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


def test_verdict_de_la_courbe_publiee_au_seul_lambda_retenu(outil, monkeypatch):
    """Le verdict de la règle de choix de `executer_defaut` est tenu au λ retenu par la courbe, et à lui seul parmi les points de G′ ;
    à aucun si la courbe remonte. Courbes artificielles : la propriété est celle de la fonction."""
    assert outil.BORNE_BALL == 2.92
    decroissante = tuple((x, 2.92 + 0.1 * (2.45 - x)) for x in outil.GRILLE + outil.GRILLE_MONOTONIE)
    for courbe, attendu in ((decroissante, [2.5]), (((0.1, 1.0), *decroissante), [])):
        monkeypatch.setattr(outil, "COURBE_PUBLIEE", courbe)
        assert [lam for lam in outil.GRILLE if outil.retenu_par_la_courbe_publiee(lam)] == attendu


# Règle de choix → (courbe publiée, fin de sa ligne, entrée de la liste des verdicts)
CAS_DU_CHOIX = {
    "tenue": (lambda o: _courbe_franchissant_en(o, 2.5), "λ retenu 2.5 : tenu", "[tenu] règle de choix : λ_e de la table 2.5 = "),
    "non tenue": (lambda o: _courbe_franchissant_en(o, 2.4), "λ retenu 2.4 : non tenu",
                  "[NON TENU] règle de choix : λ_e de la table 2.5 = "),
    "non tenue, à 4 exactement": (lambda o: _courbe_franchissant_en(o, 4.0), "λ retenu 4 : non tenu",
                                  "[NON TENU] règle de choix : λ_e de la table 2.5 = "),
    "non concluante, une remontée": (
        lambda o: ((0.1, -9.0), *_courbe_franchissant_en(o, 2.5)),
        "λ retenu aucun : non concluante (la courbe publiée remonte à λ_e = 0.2)",
        "[NON CONCLUANT] règle de choix : la courbe publiée remonte à λ_e = 0.2, aucune valeur désignée (tête "),
    "non concluante, deux remontées": (
        lambda o: ((0.05, -9.0), (0.1, -8.0), *_courbe_franchissant_en(o, 2.5)),
        "λ retenu aucun : non concluante (la courbe publiée remonte à λ_e = 0.1 et 0.2)",
        "[NON CONCLUANT] règle de choix : la courbe publiée remonte à λ_e = 0.1 et 0.2, aucune valeur désignée (tête "),
    "non concluante, au-delà de 4": (
        lambda o: _courbe_franchissant_en(o, 5.0), "λ retenu aucun : non concluante (λ retenu 5 > 4, aucun point de G′)",
        "[NON CONCLUANT] règle de choix : λ retenu 5 > 4, aucun point de G′, aucune valeur désignée (tête "),
}


@pytest.mark.parametrize("borne_tenue", [True, False])
@pytest.mark.parametrize("cas", CAS_DU_CHOIX)
def test_borne_et_regle_de_choix_sur_deux_lignes(outil, monkeypatch, capsys, borne_tenue, cas):
    """M54, P688 : la borne et la règle de choix ont chacune leur ligne et leur verdict ; une règle de choix non tenue ou non
    concluante n'est pas lue comme une borne manquée, et rend quand même le code 1. « Non tenu » dit une règle qui conclut sur une
    autre valeur que celle de la table ; une courbe qui remonte ou un λ retenu au-delà de 4 est « non concluant », avec son motif
    lu sur la courbe. Mutations : un seul verdict en bloc ; règle non concluante dite « non tenu »."""
    courbe, fin, entree = CAS_DU_CHOIX[cas]
    if not borne_tenue:
        monkeypatch.setattr(outil, "BORNE_BALL", 2.0)
    code = _defaut_substitue(outil, monkeypatch, courbe=courbe)
    lignes = capsys.readouterr().out.splitlines()
    [borne] = [ligne for ligne in lignes if ligne.startswith("Borne (C2) : ")]
    [choix] = [ligne for ligne in lignes if ligne.startswith("Règle de choix (C3) : ")]
    [verdict] = [ligne.strip() for ligne in lignes if "] règle de choix : " in ligne]
    tenu = borne_tenue and cas == "tenue"
    assert borne.endswith(" à λ_e = 2.5 : " + ("tenu" if borne_tenue else "non tenu"))
    assert choix == "Règle de choix (C3) : λ_e de la table 2.5, " + fin
    assert verdict.startswith(entree)
    assert lignes[-1] == "Verdict : " + ("tenu" if tenu else "non tenu") and code == (0 if tenu else 1)


def test_regle_de_choix_non_concluante_sur_la_courbe_publiee(outil):
    """#338 : la courbe publiée remonte à 0,3 et 0,4, aucune valeur n'est désignée ; à retirer au recalage de λ_e (#322)."""
    assert outil.motif_non_concluant() == "la courbe publiée remonte à λ_e = 0.3 et 0.4"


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


def test_d5_coalescence_decidee_par_la_position_de_la_racine_non_par_son_absence(outil):
    """Propriété (P472, #261, point 5) : la coalescence est décidée par la position de la plus grande racine
    réelle positive restante par rapport à la fenêtre, non par l'absence de racine réelle. Une racine réelle
    positive sous la borne basse (0,6) et une paire dans la fenêtre : la paire est publiée ; une racine
    réelle au-dessus de la borne haute reste D5. Mutations tuées : coalescence seulement en l'absence de
    racine réelle positive ; D5 réel seulement dans la fenêtre."""
    fenetre = outil.fenetre_d5(_lecture_d5(outil, _REFERENCE), "baisse")
    branche = (0.997693 + 0.001972j, 0.995343 + 0.000590j, 0.985864 + 0.027751j, 0.6, 0.5)
    d5 = outil.mode_d5(_lecture_d5(outil, branche), "baisse", fenetre)
    assert 0.6 < fenetre.bas and d5.valeur is None
    assert d5.paire == pytest.approx(0.995343 + 0.000590j, abs=1e-9)
    haute = fenetre.haut + 0.0005
    branche = (haute, 0.995343 + 0.000590j, 0.985864 + 0.027751j, 0.6, 0.5, 0.4)
    d5 = outil.mode_d5(_lecture_d5(outil, branche), "baisse", fenetre)
    assert d5.valeur == pytest.approx(haute, abs=1e-9) and d5.paire is None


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

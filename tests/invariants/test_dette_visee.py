"""Dette visée b̄ et rappel de dette sur le moteur assemblé (#338 ; M53, P756, P757).

**Critère 11**, écrit et fermé avant l'essai (`docs/blocs/fermeture_budgetaire.md`, § 11.2 ; P759), non déplacé :

- (a) *valeur* : aux sept cibles, b̄ calculée en phase 0 égale D_c/(n_a p y^pot) de l'état résolu à cette cible et aux leviers
  de référence, à 1e−12 près en relatif ;
- (b) *insensibilité* : π* = 2 %, 12 tours, b̄ identique au bit quand changent, un à la fois dès le tour 1, la dépense, le barème,
  les transferts, τ_F, l'écart de taux, φ et θ_CB ; chaque changement est contrôlé sur un montant exécuté ;
- (c) *cible* : cible changée à l'ouverture du tour n, b̄ vaut celle de la nouvelle cible dès ce tour et T^rap change le même tour,
  en sens inverse de la cible ; cible rendue, b̄ retrouve sa valeur au bit.

Hors des critères, le refus typé de la phase 0 (ADR 0014, annotation du 01/01/2027, point 5).

**Banc** : huit blocs réels, tables de référence, état initial résolu, graine 0. Tour n = pas n − 1. La dette consolidée de (a) se
lit sur les postes de bilan de l'`EtatPays`, hors du bloc et du module des formes. φ n'agit que sous un écart de taux : son essai et
son témoin portent le même écart. **Témoin** : mêmes tours sans le changement (M48).

**Fautes vues** : leviers en vigueur lus à la place des leviers de référence ; cible de départ gardée. **Faute non vue ici** : une
erreur commune aux formes sans rappel et à l'état résolu, que voient le script d'état stationnaire et le test zéro.
"""

import functools
from dataclasses import replace

import pytest

from nations.assemblage import socle as assemblage
from nations.moteur.diagnostics import DetteViseeHorsDomaine
from nations.moteur.formes_stationnaires import RichesseIndefinie
from nations.moteur.ordonnanceur import executer_pas
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.noyau.grand_livre import ClotureDePhase
from nations.observation.observateur import FinDePas, ObservateurNul
from nations.scenarios import initial

SEUIL_A = 1e-12  # critère 11 (a), relatif
PUBLIEES = {0.0: 0.20426249, 0.01: 0.28858503, 0.02: 0.35369638, 0.03: 0.40552561, 0.04: 0.44779565, 0.06: 0.51270940,
            0.10: 0.59712175}  # années de production potentielle (fiche, § 3.0.2), à la dernière décimale
NB_TOURS, TOUR_DE_LA_CIBLE, TOUR_DU_RETOUR = 12, 5, 9
ECART_DE_TAUX = 0.01  # par an


@functools.lru_cache(maxsize=None)
def resolu(pi):
    tables = replace(PARAMETRES_DE_REFERENCE, banque_centrale=varier(PARAMETRES_DE_REFERENCE.banque_centrale, pi_etoile=pi))
    return initial.etat_initial(tables, initial.NORMALISATION_DE_REFERENCE, identifiant="A", graine=0)


class Releve:
    """Par pas : grandeurs d'ouverture, variables du pas et montants exécutés."""

    def __init__(self):
        self.pas, self._lignes = [], {}

    def relever(self, e):
        if type(e) is ClotureDePhase:
            self._lignes.update({(ligne, terme): x for ligne, termes in e.montants for terme, x in termes})
        elif type(e) is FinDePas:
            self.pas.append((dict(e.grandeurs_ouverture), dict(e.variables_du_pas), self._lignes))
            self._lignes = {}


def derouler(changements=(), ecart_taux=0.0, cibles=()):
    """`NB_TOURS` tours à π* = 2 %. `changements` : (table, champ, valeur) dès le tour 1 ; `cibles` : tour → cible posée à l'ouverture."""
    depart = resolu(0.02)
    etat, tables, releve, cibles = depart.etat, depart.parametres, Releve(), dict(cibles)
    for radical, champ, valeur in changements:
        assert getattr(getattr(tables, radical), champ) != valeur, "changement sans ampleur"
        tables = replace(tables, **{radical: varier(getattr(tables, radical), **{champ: valeur})})
    ordonnanceur = assemblage.assembler(tables)
    for tour in range(1, NB_TOURS + 1):
        if tour in cibles:
            etat = replace(etat, pi_etoile=cibles[tour])
        etat = executer_pas(etat, assemblage.entrees_du_tour(ecart_taux=ecart_taux), ordonnanceur, releve)
    return releve.pas


def b_bar(pas):
    return [grandeurs["b_bar"] for grandeurs, _, _ in pas]


@pytest.mark.parametrize("pi", PUBLIEES)
def test_valeur_de_la_dette_visee(pi):
    """Critère 11 (a), et valeur publiée de la fiche à sa dernière décimale."""
    depart, releve = resolu(pi), Releve()
    etat, tables = depart.etat, depart.parametres
    executer_pas(etat, assemblage.entrees_du_tour(), assemblage.assembler(tables), releve)
    (lue,) = b_bar(releve.pas)
    E_CB = etat.B_CB + etat.L_CB - etat.Res - etat.M_G
    dette = etat.B_H + etat.B_Bk + etat.B_CB - etat.M_G - E_CB
    prix = etat.registre_prix[0] * (1 + pi) ** (1 / 12)
    attendue = dette / (12 * prix * etat.pr * (1 - tables.travail.U_eq) * etat.N_pa)
    assert abs(lue / attendue - 1) <= SEUIL_A
    assert abs(lue - PUBLIEES[pi]) <= 5.0001e-9


FP = "finances_publiques"
# nom : (changements, écart de taux, changements du témoin, montant exécuté qui prouve le changement)
CHANGEMENTS = {
    "dépense": (((FP, "theta_G", 0.21),), 0.0, (), ("2", "G")),
    "barème": (((FP, "tau_H", 0.24),), 0.0, (), ("7", "T_H")),
    "transferts": (((FP, "theta_Tr", 0.01),), 0.0, (), ("6", "Tr")),
    "impôt des entreprises": (((FP, "tau_F", 0.1),), 0.0, (), ("7", "T_F")),
    "écart de taux": ((), ECART_DE_TAUX, (), ("11b", "iB_BBk")),
    "couverture": (((FP, "phi", 0.0),), ECART_DE_TAUX, (), ("7", "T_H")),
    "achats de la banque centrale": ((("banque_centrale", "theta_CB", 0.5),), 0.0, (), ("19a-BC", "Delta_BCB_prim")),
}


@pytest.mark.parametrize("nom", CHANGEMENTS)
def test_dette_visee_insensible_aux_leviers(nom):
    """Critère 11 (b)."""
    changements, ecart, du_temoin, montant = CHANGEMENTS[nom]
    temoin = derouler(du_temoin, ecart if nom == "couverture" else 0.0)
    pas = derouler(changements, ecart)
    assert pas[0][2][montant] != temoin[0][2][montant], "changement non exécuté au tour 1"
    assert b_bar(pas) == b_bar(temoin) == [b_bar(pas)[0]] * NB_TOURS


@pytest.mark.parametrize("cible", [0.01, 0.03])
def test_dette_visee_suit_la_cible_du_tour(cible):
    """Critère 11 (c) ; T^rap saute de −φ_b (b̄′ − b̄) points de production potentielle, à la dérive de la dette près."""
    temoin = derouler()
    pas = derouler(cibles={TOUR_DE_LA_CIBLE: cible, TOUR_DU_RETOUR: 0.02})
    depart, nouvelle = b_bar(temoin)[0], b_bar(derouler(cibles={1: cible}))[0]
    attendues = [nouvelle if TOUR_DE_LA_CIBLE <= tour < TOUR_DU_RETOUR else depart for tour in range(1, NB_TOURS + 1)]
    assert b_bar(pas) == attendues
    releve_de_la_cible = Releve()
    executer_pas(resolu(cible).etat, assemblage.entrees_du_tour(), assemblage.assembler(resolu(cible).parametres), releve_de_la_cible)
    assert nouvelle == b_bar(releve_de_la_cible.pas)[0] != depart  # celle de l'état résolu à cette cible
    avant, apres = (x[TOUR_DE_LA_CIBLE - 1] for x in (temoin, pas))
    saut = apres[1]["T_rap"] - avant[1]["T_rap"]
    assert saut * (0.02 - cible) > 0  # cible baissée, rappel en hausse, et l'inverse
    potentiel = apres[1]["G_vise"] / resolu(0.02).parametres.finances_publiques.theta_G  # P_{t−1}(1 + π*^pas) y^pot
    assert abs(saut / potentiel / (0.05 * (depart - nouvelle)) - 1) <= 0.01
    hors_couverture = [x[2][("7", "T_H")] - x[1]["T_cou"] for x in (avant, apres)]  # impôt exécuté : assiette et rappel
    assert hors_couverture[1] - hors_couverture[0] == pytest.approx(saut, rel=0.1)  # le reste : Γ^e de l'assiette


def test_dette_visee_indefinie_refusee_en_phase_0():
    """D1 ≤ 0 à la cible en vigueur et aux leviers de référence : refus typé, cause chaînée, aucun repli. À r̄ = 199 %, r̂* et
    les taux de l'état restant ceux du départ, seule b̄ lit r̄ en phase 0."""
    depart = resolu(0.02)
    tables = replace(depart.parametres, banque_centrale=varier(depart.parametres.banque_centrale, r_bar=1.99))
    with pytest.raises(DetteViseeHorsDomaine) as refus:
        executer_pas(depart.etat, assemblage.entrees_du_tour(), assemblage.assembler(tables), ObservateurNul())
    exc = refus.value
    assert (exc.t, exc.etape, exc.bloc, exc.nom) == (0, "0", "moteur", "b_bar")
    assert type(exc.__cause__) is RichesseIndefinie and exc.__cause__.D1 <= 0.0


@pytest.mark.parametrize("erreur", [ZeroDivisionError("float division by zero"), OverflowError("math range error")])
def test_erreur_arithmetique_de_la_dette_visee_traduite(monkeypatch, erreur):
    """Division par zéro et dépassement dans les formes : même refus typé ; une valeur non finie aussi, sans cause."""
    from nations.moteur import ouverture
    depart = resolu(0.02)

    def lever(*_):
        raise erreur
    for fonction, cause in ((lever, erreur), (lambda *_: float("inf"), None)):
        monkeypatch.setattr(ouverture, "dette_visee", fonction)
        with pytest.raises(DetteViseeHorsDomaine) as refus:
            executer_pas(depart.etat, assemblage.entrees_du_tour(), assemblage.assembler(depart.parametres), ObservateurNul())
        assert refus.value.__cause__ is cause and refus.value.nom == "b_bar"

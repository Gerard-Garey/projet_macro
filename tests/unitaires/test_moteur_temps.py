"""Moteur : calendrier, conversions, paramètres typés, registre de l'indice des prix (issue #97).

Contrat : ADR 0012, C3, F1 à F3 ; ADR 0005, points 1 à 4 et 18 ; ADR 0008,
parties I et II ; critères de #97 et leurs compléments du rang 1b (C97-1 à
C97-3). Chaque test énonce une propriété. Le registre sur une trajectoire
(C97-1, C97-2) est testé avec l'ordonnanceur (`test_moteur_ordonnanceur.py`).
"""

import ast
import dataclasses
import math
import struct
from pathlib import Path

import pytest

from nations.etat import schema
from nations.etat.unites import UNITES
from nations.moteur import calendrier, registre
from nations.moteur.conversions import facteur_par_pas, par_pas
from nations.moteur.diagnostics import DefautDeDeclaration
from nations.moteur.ouverture import GRANDEURS_OUVERTURE, GrandeurOuverture
from nations.moteur.parametres import (
    ENTIER_STRICTEMENT_POSITIF,
    Domaine,
    Parametre,
    TauxDeCroissance,
    TauxDeFlux,
    taux_du_parametre,
    varier,
)
from nations.moteur.parametres.cadre import (
    CADRE,
    PARAMETRES_DU_CADRE,
    PAS_PAR_AN,
    PAS_PAR_TOUR,
    TOLERANCE_IDENTITE_PAS,
    Cadre,
)
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.parametres.production import PRODUCTION
from nations.moteur.parametres.travail import TRAVAIL

RACINE = Path(__file__).resolve().parents[2]
MOTEUR = RACINE / "src" / "nations" / "moteur"
N_A = PAS_PAR_AN.valeur

# Taux annuels d'essai : nuls, petits, courants, grands, négatifs.
TAUX = (0.0, 1e-9, 0.005, 0.02, 0.04, 0.1, 0.5, 1.0, 3.0, -0.02, -0.3, -0.9)


def bits(x):
    return struct.pack("<d", x)


# --------------------------------------------------------------------------
# Paramètres du cadre (F1, F2 ; ADR 0005, point 18)
# --------------------------------------------------------------------------


def test_trois_parametres_du_cadre():
    """n_a = 12, n_m = 1, ε = 1e−12 (M22 ; ε révisée par M35, ε_V fusionnée dans ε, ADR 0017,
    point 13), chacun avec unité, source et étiquette."""
    assert [(p.nom, p.symbole, p.valeur, p.unite) for p in PARAMETRES_DU_CADRE] == [
        ("pas_par_an", "n_a", 12, "pas par an"),
        ("pas_par_tour", "n_m", 1, "pas par tour"),
        ("tolerance_identite_pas", "ε", 1e-12, "sans dimension"),
    ]
    for p in PARAMETRES_DU_CADRE:
        assert "M22" in p.source
        assert p.etiquettes and all(e.startswith("eq:") for e in p.etiquettes)
        assert p.unite in UNITES
    assert TOLERANCE_IDENTITE_PAS.source == "décision M35 (ADR 0017), révisant M22, point 14, Q4"
    assert TOLERANCE_IDENTITE_PAS.etiquettes == (
        "eq:noyau-tolerance-pas", "eq:noyau-caisse-nette", "eq:noyau-tolerance-cumulee")
    assert PAS_PAR_TOUR.etiquettes == ("eq:moteur-date-decision",)
    assert set(PAS_PAR_AN.etiquettes) == {
        "eq:moteur-calendrier-date", "eq:moteur-conversion-taux",
        "eq:moteur-conversion-croissance", "eq:moteur-registre-prix", "eq:moteur-glissement"}


def test_cadre_engendre_des_declarations_et_lu_par_le_noyau():
    """`CADRE` porte les trois valeurs sous leur nom, aux types que le noyau exige ; ε_V et son
    champ sont sortis du code (ADR 0017, point 13)."""
    for p in PARAMETRES_DU_CADRE:
        assert getattr(CADRE, p.nom) is p.valeur
    assert type(CADRE.tolerance_identite_pas) is float
    assert not hasattr(CADRE, "tolerance_identite_cumulee")
    with pytest.raises(AttributeError):
        CADRE.pas_par_an = 4


def test_registre_du_schema_de_n_a_plus_un_niveaux():
    """Le registre du schéma d'état a n_a + 1 niveaux (ADR 0008, II.3)."""
    assert registre.NIVEAUX == N_A + 1 == schema.NIVEAUX_DU_REGISTRE
    assert schema.VARIABLE["registre_prix"].longueur == registre.NIVEAUX


@pytest.mark.parametrize("champ, valeur, motif", [
    ("unite", "mètres", "vocabulaire"),
    ("valeur", 0, "domaine"),
    ("valeur", 12.0, "domaine"),
    ("valeur", True, "domaine"),
    ("source", "", "source"),
    ("etiquettes", (), "label"),
    ("etiquettes", ("moteur-x",), "label"),
    ("nom", "pas par an", "nom"),
])
def test_parametre_refuse_hors_domaine_ou_vocabulaire(champ, valeur, motif):
    """F1 : un paramètre hors domaine, d'unité inconnue, sans source ni label est refusé."""
    champs = {"nom": "pas_par_an", "symbole": "n_a", "valeur": 12, "unite": "pas par an",
              "source": "M22", "etiquettes": ("eq:moteur-conversion-taux",),
              "domaine": ENTIER_STRICTEMENT_POSITIF}
    Parametre(**champs)
    champs[champ] = valeur
    with pytest.raises(DefautDeDeclaration, match=motif):
        Parametre(**champs)


@pytest.mark.parametrize("parametre, valeur", [
    (PAS_PAR_AN, 0), (PAS_PAR_TOUR, 2), (PAS_PAR_TOUR, 0),
    (TOLERANCE_IDENTITE_PAS, 0.0), (TOLERANCE_IDENTITE_PAS, -1e-12),
    (TOLERANCE_IDENTITE_PAS, math.inf), (TOLERANCE_IDENTITE_PAS, math.nan),
    # ε < 1 strict (ADR 0017, annotation du 22/12/2026, #229).
    (TOLERANCE_IDENTITE_PAS, 1.0), (TOLERANCE_IDENTITE_PAS, 2.0),
    (TOLERANCE_IDENTITE_PAS, 1e300),
])
def test_domaines_du_cadre(parametre, valeur):
    """Les domaines déclarés du cadre refusent, jamais n'écrêtent."""
    with pytest.raises(DefautDeDeclaration, match="domaine"):
        Parametre(parametre.nom, parametre.symbole, valeur, parametre.unite, parametre.source,
                  parametre.etiquettes, parametre.domaine)


def _refus_attendu(champ, valeur, issues):
    """Cas de `test_table_du_cadre_refuse_un_autre_decoupage_du_temps`, marqué séparément : une
    correction partielle (domaines déclarés seulement) fait tomber la marque des seuls cas
    qu'elle règle."""
    return pytest.param(champ, valeur, marks=pytest.mark.xfail(
        strict=True, raises=pytest.fail.Exception,
        reason=f"{issues} : `Cadre` ne contrôle pas ses champs à la construction ; refus reporté au "
               "J4 (P295, maintenue le 24/12/2026, CV-13)"))


@pytest.mark.parametrize("champ, valeur", [
    _refus_attendu("pas_par_an", 4, "#120, #283"),
    _refus_attendu("pas_par_an", 52, "#120, #283"),
    _refus_attendu("pas_par_an", 0, "#283"),
    _refus_attendu("pas_par_tour", 7, "#283"),
])
def test_table_du_cadre_refuse_un_autre_decoupage_du_temps(champ, valeur):
    """Propriété attendue (#120, #283) : une table `Cadre` dont n_a diffère de celui des
    conversions, du calendrier et du registre (12), ou dont n_m ≠ 1, est refusée à sa
    construction (`DefautDeDeclaration`), jamais acceptée en silence ; sinon un même pas mélange
    deux n_a. La table de référence, elle, se construit. Lecture (2) de #283, refus à la
    construction : à réécrire si le J4 retient une autre solution (source unique de n_a, refus à
    l'assemblage)."""
    champs = {p.nom: p.valeur for p in PARAMETRES_DU_CADRE}
    assert Cadre(**champs) == CADRE
    with pytest.raises(DefautDeDeclaration):
        Cadre(**{**champs, champ: valeur})


@pytest.mark.parametrize("valeur", [math.nextafter(1.0, 0.0), 1e-6, 1e-12])
def test_domaine_de_epsilon_admis(valeur):
    """0 < ε < 1 (#229) : le plus grand flottant sous 1 et les tolérances en usage sont admis,
    sans modification."""
    assert dataclasses.replace(TOLERANCE_IDENTITE_PAS, valeur=valeur).valeur == valeur


@pytest.mark.parametrize("unite", ["u.m. par personne et par pas",
                                   "u.v. par personne et par pas"])
def test_unites_par_personne_et_par_pas_acceptees_hors_taux(unite):
    """#104 (P65) : les unités du salaire et de la productivité sont déclarables ; ce ne sont pas
    des taux annuels, et une variante hors du vocabulaire fermé reste refusée."""
    parametre = _taux(unite)
    assert parametre.unite in UNITES
    with pytest.raises(DefautDeDeclaration, match="pas un taux"):
        taux_du_parametre(parametre)
    for variante in (unite.replace(" et par pas", ""), unite.replace("personne", "personnes"),
                     unite.upper(), unite + " "):
        with pytest.raises(DefautDeDeclaration, match="vocabulaire"):
            _taux(variante)


def _taux(unite):
    return Parametre("i", "i", 0.04, unite, "essai", ("eq:moteur-conversion-taux",),
                     Domaine("float", lambda x: type(x) is float))


def test_type_du_taux_construit_depuis_l_unite():
    """F2 : l'unité porte la nature, le type porte la conversion."""
    assert type(taux_du_parametre(_taux("par an, taux de flux"))) is TauxDeFlux
    assert type(taux_du_parametre(_taux("par an, taux de croissance"))) is TauxDeCroissance
    with pytest.raises(DefautDeDeclaration, match="pas un taux"):
        taux_du_parametre(_taux("sans dimension"))


# --------------------------------------------------------------------------
# Conversions (F2 ; critère de #97)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("x", TAUX)
def test_somme_des_x_sur_n_a_sur_n_a_pas_vaut_x(x):
    """Σ des X/n_a sur n_a pas = X, à 1e−12 relatif (critère de #97)."""
    somme = 0.0
    for _ in range(N_A):
        somme += par_pas(TauxDeFlux(x))
    assert abs(somme - x) <= 1e-12 * abs(x)


@pytest.mark.parametrize("x", [x for x in TAUX if x > -1.0])
def test_produit_de_n_a_facteurs_vaut_un_plus_x(x):
    """Π de n_a facteurs (1 + x)^{1/n_a} = 1 + x, à 1e−12 relatif (critère de #97)."""
    produit = 1.0
    for _ in range(N_A):
        produit *= facteur_par_pas(TauxDeCroissance(x))
    assert abs(produit - (1.0 + x)) <= 1e-12 * (1.0 + x)


def test_deux_pour_cent_par_an_donnent_0_16516_pour_cent_par_pas():
    """`sec:cadre-calendrier` : 2 % par an donnent 0,16516 % par pas à n_a = 12."""
    assert round((facteur_par_pas(TauxDeCroissance(0.02)) - 1.0) * 100, 5) == 0.16516
    assert par_pas(TauxDeFlux(0.04)) == 0.04 / 12


def test_chaque_conversion_n_accepte_que_son_type():
    """ADR 0008, I.3 : aucune conversion à argument de nature ; le mauvais type est refusé."""
    with pytest.raises(TypeError, match="TauxDeFlux attendu"):
        par_pas(TauxDeCroissance(0.02))
    with pytest.raises(TypeError, match="TauxDeCroissance attendu"):
        facteur_par_pas(TauxDeFlux(0.02))
    with pytest.raises(TypeError):
        par_pas(0.02)
    with pytest.raises(TypeError):
        facteur_par_pas(0.02)


@pytest.mark.parametrize("valeur", [-1.0, -2.0, math.inf, math.nan, 1])
def test_taux_de_croissance_hors_domaine(valeur):
    with pytest.raises(DefautDeDeclaration):
        TauxDeCroissance(valeur)


def test_conversions_seules_a_diviser_par_n_a_dans_le_moteur():
    """Aucune division ni puissance par `PAS_PAR_AN` ou `pas_par_an` hors des deux conversions.

    Contrôle textuel restreint à `src/nations/moteur/` (celui de tout `src/`
    relève de #98) : toute opération `/`, `//` ou `**` dont l'opérande droit
    nomme n_a (`PAS_PAR_AN`, `pas_par_an` ou `N_A`), hors de `par_pas` et
    `facteur_par_pas`, est un écart. L'opérande gauche et l'alias `_N_A` ne
    sont pas lus ici : `tests/invariants/test_conversion_unique.py` les couvre.
    """
    def nomme_n_a(noeud):
        # Un indice (`registre[PAS_PAR_AN.valeur]`) n'est pas un diviseur.
        if isinstance(noeud, ast.Subscript):
            return False
        if (isinstance(noeud, ast.Name) and noeud.id in ("PAS_PAR_AN", "pas_par_an", "N_A")) or (
                isinstance(noeud, ast.Attribute) and noeud.attr == "pas_par_an"):
            return True
        return any(nomme_n_a(enfant) for enfant in ast.iter_child_nodes(noeud))

    # Dette visée (#338) : b̄ rapporte un encours à n_a mois de production, non une conversion de taux.
    exemptees = {("formes_stationnaires.py", "dette_visee")}
    ecarts = []
    for chemin in sorted(MOTEUR.rglob("*.py")):
        arbre = ast.parse(chemin.read_text(encoding="utf-8"))
        permis = {id(n) for f in ast.walk(arbre) if isinstance(f, ast.FunctionDef)
                  and (f.name in ("par_pas", "facteur_par_pas") or (chemin.name, f.name) in exemptees)
                  for n in ast.walk(f)}
        for noeud in ast.walk(arbre):
            if (isinstance(noeud, ast.BinOp)
                    and isinstance(noeud.op, (ast.Div, ast.FloorDiv, ast.Pow))
                    and id(noeud) not in permis and nomme_n_a(noeud.right)):
                ecarts.append(f"{chemin.name}:{noeud.lineno}")
    assert ecarts == []


# --------------------------------------------------------------------------
# Calendrier (critères de #97 et C97-3)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("tour, annee, mois", [
    (1, 1, 1), (12, 1, 12), (13, 2, 1), (25, 3, 1), (24, 2, 12), (721, 61, 1),
])
def test_date_d_un_tour(tour, annee, mois):
    """Tour 13 = mois 1 de l'année 2 ; tour 25 = mois 1 de l'année 3 (égalités exactes)."""
    assert calendrier.date(calendrier.pas_du_tour(tour)) == (annee, mois)


@pytest.mark.parametrize("t, attendu", [(0, (1, 1)), (11, (1, 12)), (12, (2, 1))])
def test_bornes_du_calendrier(t, attendu):
    """C97-3 : t = 0, 11, 12 donnent (1, 1), (1, 12), (2, 1)."""
    assert calendrier.date(t) == attendu


def test_tour_et_pas_reciproques():
    """t = n − 1, pour tous les tours de 60 ans."""
    for t in range(721):
        assert calendrier.pas_du_tour(calendrier.tour_du_pas(t)) == t
        assert calendrier.tour_du_pas(t) == t + 1


def test_date_de_decision_a_tout_pas():
    """Sous n_m = 1, tout pas est une date de décision, déduite de t seul."""
    assert all(calendrier.est_date_de_decision(t) for t in range(721))


@pytest.mark.parametrize("fonction", [calendrier.date, calendrier.est_date_de_decision,
                                      calendrier.tour_du_pas])
@pytest.mark.parametrize("t", [-1, 1.0, True])
def test_calendrier_refuse_un_pas_hors_domaine(fonction, t):
    with pytest.raises(ValueError):
        fonction(t)


def test_grandeurs_d_ouverture_du_j2():
    """C3 : date affichée et prédicat de date de décision, chacun avec label et unité ; puis
    (J3-b) le facteur par pas de la croissance tendancielle (annotation du 13/11/2026,
    point 4), calculé une fois depuis les tables de la production et du travail, g retirée
    (#144, point 3 ; ADR 0013, annotation du 16/11/2026, point 3) ; puis (J3-c,
    #61 ; ADR 0013, annotation du 14/11/2026, point 7) π^{∗,pas}, Γ^e et γ^e, dans cet ordre,
    sur π*_t lue à l'ouverture, labels de renvoi à `eq:moteur-croissance-nominale-attendue`,
    précédées de f(π*_t) (#159 ; ADR 0014, annotation du 22/12/2026, point 1) ;
    conversions partagées f(g_pr), f(g_N) et δ/n_a (#144, point 2 ; ADR 0013, annotation du
    16/11/2026, point 2), labels de renvoi aux deux conversions, « sans dimension » ; enfin
    i_L/n_a et i_D/n_a, taux lus à l'ouverture (#161 ; ADR 0014, annotation du 22/12/2026,
    point 1) ; en dernier, la dette visée b̄ (#338 ; ADR 0014, annotation du 01/01/2027, point 4) :
    quatorze grandeurs."""
    nominale = "eq:moteur-croissance-nominale-attendue"
    croissance = "eq:moteur-conversion-croissance"
    assert [(g.nom, g.label) for g in GRANDEURS_OUVERTURE] == [
        ("annee", "eq:moteur-calendrier-date"), ("mois", "eq:moteur-calendrier-date"),
        ("date_de_decision", "eq:moteur-date-decision"),
        ("facteur_g_pr", croissance), ("facteur_g_N", croissance), ("facteur_g", croissance),
        ("delta_pas", "eq:moteur-conversion-taux"), ("facteur_pi_etoile", croissance),
        ("pi_etoile_pas", nominale), ("Gamma_e", nominale), ("gamma_e", nominale),
        ("i_L_pas", "eq:moteur-conversion-taux"), ("i_D_pas", "eq:moteur-conversion-taux"),
        ("b_bar", "eq:moteur-dette-visee")]
    # Rangs et prédicat : « sans dimension », le type portant la nature ; le
    # vocabulaire des unités n'est pas étendu (annotation du 07/10/2026, point 6 ; P96).
    assert {g.unite for g in GRANDEURS_OUVERTURE[:3]} == {"sans dimension"}
    assert [g.unite for g in GRANDEURS_OUVERTURE[3:]] == ["sans dimension"] * 10 + ["années"]

    class Ouverture:
        t = 25
        pi_etoile = 0.10
        i_L = 0.13
        i_D = -0.01

    valeurs = {}
    for g in GRANDEURS_OUVERTURE:
        valeurs[g.nom] = g.fonction(Ouverture(), PARAMETRES_DE_REFERENCE, valeurs)
    facteur_g = facteur_par_pas(PRODUCTION.g_pr) * facteur_par_pas(TRAVAIL.g_N)
    f_cible = facteur_par_pas(TauxDeCroissance(0.10))
    assert valeurs == {"annee": 3, "mois": 2, "date_de_decision": True,
                       "facteur_g_pr": facteur_par_pas(PRODUCTION.g_pr),
                       "facteur_g_N": facteur_par_pas(TRAVAIL.g_N), "facteur_g": facteur_g,
                       "delta_pas": par_pas(PARAMETRES_DE_REFERENCE.investissement.delta),
                       "facteur_pi_etoile": f_cible, "pi_etoile_pas": f_cible - 1.0,
                       "Gamma_e": facteur_g * f_cible, "gamma_e": facteur_g * f_cible - 1.0,
                       "i_L_pas": 0.13 / 12, "i_D_pas": -0.01 / 12, "b_bar": valeurs["b_bar"]}
    assert abs(valeurs["b_bar"] - 0.59712175) <= 5e-9  # π* = 10 % (`tests/invariants/test_dette_visee.py`)
    assert all(type(valeurs[nom]) is float
               for nom in ("facteur_g_pr", "facteur_g_N", "facteur_g", "delta_pas",
                           "facteur_pi_etoile", "pi_etoile_pas", "Gamma_e", "gamma_e", "i_L_pas",
                           "i_D_pas", "b_bar"))


def test_croissance_tendancielle_lit_les_deux_tables():
    """`facteur_g` combine g_pr (table de la production) et g_N (table du travail), lues dans
    l'ensemble passé, jamais dans un module de table : une variation des tables le change ; g
    n'est plus publiée (#144, point 3)."""
    ensemble = dataclasses.replace(
        PARAMETRES_DE_REFERENCE, production=varier(PRODUCTION, g_pr=0.03),
        travail=varier(TRAVAIL, g_N=0.005))

    class Ouverture:
        t = 0
        pi_etoile = 0.02
        i_L = 0.05
        i_D = 0.02

    valeurs = {}
    for g in GRANDEURS_OUVERTURE:
        valeurs[g.nom] = g.fonction(Ouverture(), ensemble, valeurs)
    assert "g" not in valeurs
    assert valeurs["facteur_g"] == (facteur_par_pas(TauxDeCroissance(0.03))
                                    * facteur_par_pas(TauxDeCroissance(0.005)))
    with pytest.raises(ValueError, match="unité"):
        GrandeurOuverture("x", lambda e, p, g: 0, None, "mois")


def test_g_retiree_sans_lecteur():
    """#144, point 3 (ADR 0013, annotation du 16/11/2026, point 3 ; P51) : `g` n'est plus une
    grandeur d'ouverture, et aucun module de `src/` ne la lit (ni `Lecture("0", "g")`, ni
    `lire("g")`) ; la phase 0 ne la dépose donc pas dans l'espace du pas."""
    assert "g" not in {g.nom for g in GRANDEURS_OUVERTURE}
    lectures = []
    for chemin in sorted((RACINE / "src").rglob("*.py")):
        for n in ast.walk(ast.parse(chemin.read_text(encoding="utf-8"))):
            if not isinstance(n, ast.Call):
                continue
            nom = n.func.id if isinstance(n.func, ast.Name) else getattr(n.func, "attr", None)
            litteraux = [a.value for a in n.args if isinstance(a, ast.Constant)]
            if (nom == "Lecture" and litteraux[-1:] == ["g"]) or (
                    nom == "lire" and litteraux == ["g"]):
                lectures.append((chemin.relative_to(RACINE).as_posix(), n.lineno))
    assert lectures == []


@pytest.mark.parametrize("g_n", [0.0, 0.001, 0.005])
def test_facteur_g_produit_des_deux_facteurs(g_n):
    """P88 (#125, point 1 ; ADR 0013, annotation du 14/11/2026, point 7) : `facteur_g` égale au
    bit f(g_pr) · f(g_N), f = `facteur_par_pas`, produit des facteurs par lesquels les blocs 2 et
    3 font croître pr et N^pa, à g_N ∈ {0 ; 0,001 ; 0,005} ; il est à 1 ulp au plus de
    (1 + g)^{1/n_a}, la forme de J3-b, calculée sur g arrondie (g n'est plus publiée depuis
    #144, point 3 : elle est recalculée ici). Depuis #144, point 2, il est le produit des
    grandeurs `facteur_g_pr` et `facteur_g_N`, dans cet ordre, identique au bit à l'ancien
    produit des deux conversions."""
    ensemble = dataclasses.replace(PARAMETRES_DE_REFERENCE, travail=varier(TRAVAIL, g_N=g_n))

    class Ouverture:
        t = 0

    noms = [g.nom for g in GRANDEURS_OUVERTURE]
    valeurs = {}
    for g in GRANDEURS_OUVERTURE[:noms.index("facteur_g") + 1]:
        valeurs[g.nom] = g.fonction(Ouverture(), ensemble, valeurs)
    produit = facteur_par_pas(PRODUCTION.g_pr) * facteur_par_pas(TauxDeCroissance(g_n))
    assert valeurs["facteur_g"].hex() == produit.hex()
    assert valeurs["facteur_g_pr"].hex() == facteur_par_pas(PRODUCTION.g_pr).hex()
    assert valeurs["facteur_g_N"].hex() == facteur_par_pas(TauxDeCroissance(g_n)).hex()
    assert valeurs["facteur_g"].hex() == (valeurs["facteur_g_pr"]
                                          * valeurs["facteur_g_N"]).hex()
    # Oracle indépendant (#284) : la forme de J3-b, sur g composée, est l'objet de la comparaison ; écart
    # mesuré ≤ 1 ulp, seuil 1 ulp.
    g = (1.0 + PRODUCTION.g_pr.valeur) * (1.0 + g_n) - 1.0
    ancienne = facteur_par_pas(TauxDeCroissance(g))
    assert abs(valeurs["facteur_g"] - ancienne) <= math.ulp(ancienne)
    if g_n == 0.0:
        assert valeurs["facteur_g"] == ancienne


# --------------------------------------------------------------------------
# Registre : fonctions (F3) ; trajectoire : test_moteur_ordonnanceur.py
# --------------------------------------------------------------------------


def niveaux(pi_barre, dernier=1.0):
    """Registre stationnaire : P_{t−u} = P_{t−1} (1 + π̄)^{−(u−1)/n_a}, u = 1 … 13."""
    return tuple(dernier * (1.0 + pi_barre) ** (-(u - 1) / N_A) for u in range(1, N_A + 2))


def test_lectures_du_registre():
    """dernier prix P_{t−1} ; glissement P_{t−1}/P_{t−13} − 1."""
    r = tuple(float(100 - u) for u in range(1, 14))
    assert registre.dernier_prix(r) == 99.0
    assert registre.glissement(r) == 99.0 / 87.0 - 1.0


@pytest.mark.parametrize("pi_barre", [0.0, 0.02, 0.10])
def test_glissement_stationnaire_egal_a_pi_barre(pi_barre):
    """Sur un registre stationnaire, (1 + π_{t−1})/(1 + π̄) − 1 est nul à 1e−12 près."""
    assert abs((1.0 + registre.glissement(niveaux(pi_barre))) / (1.0 + pi_barre) - 1.0) <= 1e-12


def test_avancer_copie_sans_calcul():
    """C97-2 : (P_t, P_{t−1}, …, P_{t−12}) bit à bit ; P_{t−13} sort."""
    r = tuple(1.0 + 0.1 * u + 1e-17 * u for u in range(13))
    p = 0.1 + 0.2
    suivant = registre.avancer(r, p)
    assert [bits(x) for x in suivant] == [bits(p)] + [bits(x) for x in r[:12]]


@pytest.mark.parametrize("registre_faux", [(1.0,) * 12, (1.0,) * 14, [1.0] * 13])
def test_registre_de_mauvaise_forme_refuse(registre_faux):
    for fonction in (registre.dernier_prix, registre.glissement):
        with pytest.raises(ValueError):
            fonction(registre_faux)
    with pytest.raises(ValueError):
        registre.avancer(registre_faux, 1.0)


@pytest.mark.parametrize("prix", [0.0, -1.0, math.inf, math.nan, 1])
def test_avancer_refuse_un_indice_hors_domaine(prix):
    with pytest.raises(ValueError):
        registre.avancer((1.0,) * 13, prix)


def test_seul_le_registre_indexe_le_registre_dans_le_moteur():
    """F3 : hors de `registre.py`, aucun indice ni tranche appliqué à `registre_prix`."""
    ecarts = []
    for chemin in sorted(MOTEUR.rglob("*.py")):
        if chemin.name == "registre.py":
            continue
        for noeud in ast.walk(ast.parse(chemin.read_text(encoding="utf-8"))):
            if isinstance(noeud, ast.Subscript) and "registre" in ast.unparse(noeud.value):
                ecarts.append(f"{chemin.name}:{noeud.lineno}")
    assert ecarts == []

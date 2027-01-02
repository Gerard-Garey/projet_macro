"""Moteur : déclaration des phases, assemblage, triangularité, déroulement d'un pas (issue #97).

Contrat : ADR 0012, B1 à B5, C1 à C3, E1 ; ADR 0009 (tests (1) à (4)) ;
ADR 0011 (sous-phase 8 (b)) ; critères de #97 et leurs compléments du rang 1b
(C97-1, C97-2, C97-4). Aucun bloc réel n'intervient : des **blocs d'essai**
minimaux, définis ici, siègent sous les huit radicaux, proposent toutes les
lignes à proposant du catalogue avec des montants tirés d'avance à graine
explicite, et écrivent quelques variables du pas pour exercer les lectures.
Le générateur complet est celui de #98.
"""

import dataclasses
import importlib
import inspect
import itertools
import math
import re
import struct
from pathlib import Path
from types import MappingProxyType

import numpy as np
import pytest

from nations.etat import schema
from nations.etat.sauvegarde import sauvegarder
from nations.etat.schema import EtatPays, Invariance, VariableEtat
from nations.moteur import ordonnanceur as ordo
from nations.moteur import ouverture, registre
from nations.moteur.contrat_bloc import (
    GRAND_LIVRE,
    OUVERTURE,
    REGISTRE,
    SUFFIXE_SUIVANT,
    DeclarationDeBloc,
    Lecture,
    Siege,
    methode_de_l_etape,
)
from nations.moteur.conversions import facteur_par_pas, par_pas
from nations.moteur.diagnostics import (
    ArretMoteur,
    DefautDeDeclaration,
    DepassementNumerique,
    DivisionParZero,
    EntreeHorsDomaine,
    PlanHorsDomaine,
    RefusDuMoteur,
)
from nations.moteur.entrees_des_formes import entrees_des_tables, leviers_de_reference
from nations.moteur.formes_stationnaires import dette_visee
from nations.moteur.ouverture import GrandeurOuverture
from nations.noyau.diagnostics import RefusDeProposition
from nations.moteur.ordonnanceur import (
    DOMAINES_DU_PAS,
    INDICE_DES_PRIX,
    DeclarationDesEntrees,
    EntreesDuTour,
    assembler,
    executer_pas,
)
from nations.moteur.parametres import TauxDeCroissance
from nations.moteur.parametres.cadre import PAS_PAR_AN
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import (
    ETAPES,
    LIBELLES,
    MOTEUR,
    NOYAU,
    PHASES,
    RADICAUX_DES_BLOCS,
)
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.noyau.grand_livre import ClotureDePhase
from nations.observation.observateur import FinDePas, ObservateurNul

SPECIFICATION = (Path(__file__).resolve().parents[2] / "docs" / "specification"
                 / "nations_et_marches.tex")
N_A = PAS_PAR_AN.valeur
GRAINE = 20261007

POSITIONS = {"D_H": 600.0, "D_F": 400.0, "L": 500.0, "B_H": 200.0, "B_Bk": 300.0,
             "B_CB": 100.0, "Res": 50.0, "L_CB": 20.0, "M_G": 150.0, "K": 900.0, "IN": 100.0}

# Variables d'état des blocs (schéma v4, YD_m1 au rang 3, ti, y_m1, T_F_m1, varrho_bar_L au
# rang 4 de J3-d1 ; schéma v5, Y_HS_m1, #132), valeurs d'essai dans leurs domaines ; les blocs
# d'essai de ce module les reconduisent d'un pas à l'autre (aucun ne les lit).
VARIABLES_DES_BLOCS = {"v_e": 1.0, "IN_vol": 1.4, "pr": 1.0, "K_vol": 24.0, "W": 0.8,
                       "U": 0.05, "N": 0.95, "N_pa": 1.0, "mu_tilde": 0.22314355131420976,
                       "YD_m1": 0.7, "varrho_bar_D": 0.0002, "ti": 0.14, "y_m1": 1.0, "T_F_m1": 0.0,
                       "varrho_bar_L": 0.0296, "i_L": 0.0502, "i_D": 0.0202, "pi_e": 0.02,
                       "r_hat_etoile": 0.01, "pi_etoile": 0.02, "Y_HS_m1": 0.8}

SANS_ENTREES = DeclarationDesEntrees((), ())
ENTREES_VIDES = EntreesDuTour((), ())


def bits(x):
    return struct.pack("<d", x).hex()


def registre_stationnaire(pi_barre):
    """P_{t−u} = P_{t−1} (1 + π̄)^{−(u−1)/n_a}, u = 1 … 13, P_{t−1} = 1."""
    return tuple((1.0 + pi_barre) ** (-(u - 1) / N_A) for u in range(1, N_A + 2))


def etat_initial(pi_barre=0.02, positions=POSITIONS):
    v = {cat.VALEUR_NETTE_FLUX[s]: idt.valeur_nette_stock(positions, s) for s in cat.SECTEURS}
    return EtatPays(identifiant="A", graine=GRAINE, t=0,
                    registre_prix=registre_stationnaire(pi_barre), **positions, **v,
                    **VARIABLES_DES_BLOCS)


# --------------------------------------------------------------------------
# Blocs d'essai
# --------------------------------------------------------------------------


def siege(etape, ecrit=(), lit=(), propose=(), couvre=(), etat=()):
    return Siege(etape, tuple(ecrit), tuple(lit), tuple(propose), tuple(couvre), tuple(etat))


def _methode(action):
    """Méthode de phase d'un bloc d'essai : appelle `action(vue)`."""
    def methode(self, vue):
        action(vue)
    return methode


def fabriquer(radical, sieges, actions, bases=(), slots=()):
    """Bloc d'essai : une classe sans attribut d'instance (`__slots__` vide, sauf essai), la
    déclaration en attribut de classe, une méthode par étape, aucun état.

    `slots=None` : classe sans `__slots__` (instance à `__dict__`)."""
    espace = {"declaration": DeclarationDeBloc(radical, tuple(sieges))}
    if slots is not None:
        espace["__slots__"] = slots
    for etape, action in actions.items():
        espace[methode_de_l_etape(etape)] = _methode(action)
    return type(f"Bloc_{radical}", tuple(bases), espace)()


def etapes_du(radical):
    return [e.identifiant for e in ETAPES if any(radical in g for g in e.groupes)]


def lignes_de(radical, etape):
    return tuple(ligne.identifiant for ligne in cat.LIGNES_DE_LA_PHASE[etape]
                 if ligne.proposant == radical)


def tirer_plans(nb_pas, amplitude=0.4, graine=GRAINE):
    """Montants des lignes proposées, par pas, tirés d'avance à graine explicite."""
    rng = np.random.default_rng(graine)
    plans = {}
    for t in range(nb_pas):
        plan = {}
        for ligne in cat.LIGNES:
            if ligne.proposant is None or ligne.identifiant == "21":
                continue
            bas = -amplitude if ligne.admet_negatif and ligne.identifiant != "7" else 0.0
            plan[ligne.identifiant] = {te.nom: float(rng.uniform(bas, amplitude))
                                       for te in ligne.termes}
        plans[t] = plan
    return plans


def plans_nuls(nb_pas):
    return {t: {ligne.identifiant: {te.nom: 0.0 for te in ligne.termes} for ligne in cat.LIGNES
                if ligne.proposant is not None and ligne.identifiant != "21"}
            for t in range(nb_pas)}


# Variables du pas des blocs d'essai : (radical, étape) → (écritures, lectures).
ECRITURES_ET_LECTURES = {
    ("banque_centrale", "1"): (("i_CB",), ()),
    ("travail", "1"): (("W",), ()),
    ("travail", "4"): (("N",), (Lecture("1", "W"),)),
    ("production", "4"): (("y",), (Lecture("4", "N"),)),
    ("production", "5"): ((), (Lecture("4", "y"), Lecture("5", INDICE_DES_PRIX))),
    ("prix", "5"): ((INDICE_DES_PRIX,), (Lecture(REGISTRE, "dernier_prix"),)),
    ("finances_publiques", "7"): ((), (Lecture("1", "i_CB"), Lecture(GRAND_LIVRE, "6"))),
    ("finances_publiques", "8b"): ((), (Lecture(GRAND_LIVRE, "M_G"),)),
    ("banque", "8c"): ((), (Lecture(GRAND_LIVRE, "Res"), Lecture(GRAND_LIVRE, "L_CB"),
                            Lecture(GRAND_LIVRE, "16"))),
    ("menages", "2"): ((), (Lecture("0", "mois"), Lecture(OUVERTURE, "t"))),
    ("menages", "9"): ((), (Lecture(GRAND_LIVRE, "17"), Lecture(GRAND_LIVRE, "5"))),
    ("investissement", "9"): ((), (Lecture(GRAND_LIVRE, "22"),)),
}


def variables_d_etat_de(radical, etape):
    """Variables d'état du schéma v2 dont le bloc est propriétaire dans l'étape."""
    return tuple(v.nom for v in schema.VARIABLES_DES_BLOCS
                 if v.proprietaire == radical and v.phase_ecriture == etape)


def action_d_essai(radical, etape, plans, pi_barre):
    """Ce que fait le bloc d'essai dans l'étape : ses lignes, ses écritures, ses lectures, et
    la reconduction de ses variables d'état (valeur d'ouverture)."""
    lignes = lignes_de(radical, etape) if etape in cat.LIGNES_DE_LA_PHASE else ()
    ecritures, lectures = ECRITURES_ET_LECTURES.get((radical, etape), ((), ()))
    facteur = facteur_par_pas(TauxDeCroissance(pi_barre))
    reconduites = variables_d_etat_de(radical, etape)

    def agir(vue):
        for nom in reconduites:
            vue.ecrire_etat(nom, getattr(vue.ouverture, nom))
        plan = plans[vue.ouverture.t]
        for lecture in lectures:
            if lecture.source not in (OUVERTURE, REGISTRE, GRAND_LIVRE):
                vue.lire(lecture.nom)
        for nom in ecritures:
            if nom == INDICE_DES_PRIX:
                vue.ecrire_pas(nom, vue.dernier_prix() * facteur)
            else:
                vue.ecrire_pas(nom, 1.0 + vue.ouverture.t)
        for identifiant in lignes:
            if identifiant == "21":
                # B7 sous la forme exacte −min(Res^{8b} ; L^CB) (ADR 0012, A5).
                livre = vue.grand_livre
                vue.proposer("21", {"Delta_LCB": -min(livre.position("Res"),
                                                      livre.position("L_CB"))})
            else:
                vue.proposer(identifiant, plan[identifiant])
        if (radical, etape) == ("finances_publiques", "8b"):
            perte = plan["16"]["Pi_CB"]
            if perte < 0.0:
                couvert = min(-perte, max(0.0, vue.grand_livre.position("M_G")))
                vue.declarer_montant_couvert("16", couvert)

    return agir


def declarations_d_essai(remplacer=None):
    """Sièges des huit blocs d'essai : (radical → {étape: Siege}), modifiables par `remplacer`."""
    sieges = {}
    for radical in sorted({e for etape in ETAPES for g in etape.groupes for e in g}
                          - {MOTEUR, NOYAU}):
        sieges[radical] = {}
        for etape in etapes_du(radical):
            ecritures, lectures = ECRITURES_ET_LECTURES.get((radical, etape), ((), ()))
            sieges[radical][etape] = siege(
                etape, ecrit=ecritures, lit=lectures,
                propose=lignes_de(radical, etape) if etape in cat.LIGNES_DE_LA_PHASE else (),
                couvre=("16",) if (radical, etape) == ("finances_publiques", "8b") else (),
                etat=variables_d_etat_de(radical, etape))
    if remplacer is not None:
        remplacer(sieges)
    return sieges


def blocs_d_essai(plans, pi_barre=0.02, remplacer=None, actions=None):
    """Les huit blocs d'essai ; `actions` remplace l'action de certains (radical, étape)."""
    blocs = []
    for radical, sieges in declarations_d_essai(remplacer).items():
        faits = {}
        for etape in sieges:
            if actions is not None and (radical, etape) in actions:
                faits[etape] = actions[(radical, etape)]
            else:
                faits[etape] = action_d_essai(radical, etape, plans, pi_barre)
        blocs.append(fabriquer(radical, sieges.values(), faits))
    return blocs


def ordonnanceur_d_essai(plans, pi_barre=0.02, remplacer=None, actions=None,
                         entrees=SANS_ENTREES):
    return assembler(PHASES, blocs_d_essai(plans, pi_barre, remplacer, actions), PARAMETRES_DE_REFERENCE, entrees)


class Enregistreur:
    """Observateur d'essai : garde les événements reçus, dans l'ordre."""

    __slots__ = ("evenements",)

    def __init__(self):
        self.evenements = []

    def relever(self, evenement):
        self.evenements.append(evenement)


def bits_de_base(valeur):
    """Empreinte d'une valeur de type de base : bits d'un float, type et valeur sinon."""
    if type(valeur) is float:
        return bits(valeur)
    if type(valeur) is tuple:
        return tuple(bits(x) for x in valeur)
    return (type(valeur).__name__, valeur)


def empreinte(evenements):
    """Empreinte bit à bit d'une suite d'événements : clôtures, états t + 1, variables du pas
    et grandeurs calculées à l'ouverture."""
    rendu = []
    for e in evenements:
        if type(e) is ClotureDePhase:
            rendu.append((e.t, e.phase, tuple((r, o, bits(x)) for r, o, x in e.rapports),
                          tuple((ligne, tuple((n, bits(x)) for n, x in m))
                                for ligne, m in e.montants)))
        else:
            rendu.append((e.t, sauvegarder([e.etat]),
                          tuple((n, bits_de_base(v)) for n, v in e.variables_du_pas),
                          tuple((n, bits_de_base(v)) for n, v in e.grandeurs_ouverture)))
    return rendu


def trajectoire(ordonnanceur, etat, nb_pas, observateur, entrees=ENTREES_VIDES):
    for _ in range(nb_pas):
        etat = executer_pas(etat, entrees, ordonnanceur, observateur)
    return etat


# --------------------------------------------------------------------------
# B1 : PHASES = tab:phases, lue dans la spécification
# --------------------------------------------------------------------------


def _sans_parentheses(texte):
    return re.sub(r"\s*\([^)]*\)", "", texte)


def lire_ecrivains(texte, numero):
    """Colonne « Écrivent » : {étape: groupes}, « puis » séparant les groupes."""
    radical = {libelle: r for r, libelle in LIBELLES.items()}
    if numero == 8:
        sous_phases = {}
        for libelle, lettres in re.findall(r"\s*([^,(]+?)\s*\(([^)]*)\)", texte):
            for lettre in lettres.split(","):
                sous_phases.setdefault("8" + lettre.strip(), []).append(radical[libelle])
        return {e: (tuple(v),) for e, v in sorted(sous_phases.items())}
    groupes = tuple(tuple(radical[b.strip()] for b in _sans_parentheses(g).split(","))
                    for g in re.split(r",?\s*puis\s+", texte))
    return {str(numero): groupes}


def _identifiants(jeton):
    """Lignes du catalogue désignées par un jeton (« 7 », « 19a » : 19a-ménages, …)."""
    if jeton in cat.LIGNE:
        return [jeton]
    return [i for i in cat.IDENTIFIANTS if i.startswith(jeton + "-")]


def lire_lignes(texte, numero):
    """Colonne « Lignes » : {étape: lignes}, « puis » séparant les sous-phases de la phase 8."""
    if texte.strip() == "aucune":
        return {str(numero): ()}
    morceaux = re.split(r",?\s*puis\s+", texte)
    etapes = [str(numero)] if numero != 8 else ["8a", "8b", "8c"]
    rendu = {}
    for etape, morceau in zip(etapes, morceaux, strict=True):
        lignes = []
        for jeton in re.split(r"[,;]", re.sub(r"au jalon J\d", "", morceau)):
            jeton = jeton.strip()
            if " à " in jeton:
                debut, fin = (j.strip() for j in jeton.split(" à "))
                if debut.isdigit():
                    jetons = [str(k) for k in range(int(debut), int(fin) + 1)]
                else:
                    jetons = [debut[:-1] + chr(c) for c in range(ord(debut[-1]), ord(fin[-1]) + 1)]
            else:
                jetons = [jeton]
            for j in jetons:
                lignes += _identifiants(j)
        rendu[etape] = tuple(sorted(lignes, key=cat.IDENTIFIANTS.index))
    return rendu


def lire_phases_lues(texte, numero):
    """Colonne « Lisent » : numéros de phases (« tout » : toutes les phases antérieures)."""
    texte = _sans_parentheses(re.sub(r"\$[^$]*\$", "", texte))
    if texte.strip().startswith("tout"):
        return tuple(range(1, numero))
    numeros = []
    for m in re.finditer(r"(\d+)\s*à\s*(\d+)|(\d+)", texte.split(";")[0]):
        if m.group(3):
            numeros.append(int(m.group(3)))
        else:
            numeros += range(int(m.group(1)), int(m.group(2)) + 1)
    return tuple(numeros)


@pytest.fixture(scope="module")
def table_des_phases(matrices):
    texte = SPECIFICATION.read_text(encoding="utf-8")
    table, ecarts = matrices.lire_table(texte, "tab:phases", "spec")
    assert ecarts == [] and table is not None
    return table


def phases_lues(table):
    """PHASES reconstruite depuis tab:phases : {numéro: (nom, {étape: groupes}, {étape:
    lignes}, phases lues)}."""
    cles = [c.cle for c in table.colonnes]
    assert cles == ["contenu", "ecrivent", "lisent", "lignes"]
    lues = {}
    for ligne in table.lignes:
        numero = int(ligne.identifiant)
        cellules = {c: cel.texte for c, cel in zip(cles, ligne.cellules, strict=True)}
        nom = ligne.etiquette.split(" ", 1)[1]
        lues[numero] = (nom, lire_ecrivains(cellules["ecrivent"], numero),
                        lire_lignes(cellules["lignes"], numero),
                        lire_phases_lues(cellules["lisent"], numero))
    return lues


def phases_declarees(phases):
    return {p.numero: (p.nom, {e.identifiant: e.groupes for e in p.etapes},
                       {e.identifiant: e.lignes for e in p.etapes}, p.lisent) for p in phases}


def test_declaration_egale_a_tab_phases(table_des_phases):
    """B1 : écrivains, groupes, ordre « puis », sous-phases, couches, lignes et phases lues."""
    assert phases_declarees(PHASES) == phases_lues(table_des_phases)


@pytest.mark.parametrize("mutation", [
    "groupe permute", "bloc deplace", "puis devient virgule", "sous-phase", "lisent", "nom",
])
def test_la_comparaison_a_tab_phases_sait_echouer(table_des_phases, mutation):
    """Chaque altération de la déclaration est vue par la comparaison."""
    phases = list(PHASES)
    if mutation == "groupe permute":
        p = phases[4]
        phases[4] = dataclasses.replace(p, etapes=(dataclasses.replace(
            p.etapes[0], groupes=p.etapes[0].groupes[::-1]),))
    elif mutation == "bloc deplace":
        p = phases[6]
        phases[6] = dataclasses.replace(p, etapes=(dataclasses.replace(
            p.etapes[0], groupes=(("finances_publiques", "banque"),)),))
    elif mutation == "puis devient virgule":
        p = phases[1]
        phases[1] = dataclasses.replace(p, etapes=(dataclasses.replace(
            p.etapes[0], groupes=(("moteur", "travail", "banque_centrale"),)),))
    elif mutation == "sous-phase":
        p = phases[8]
        phases[8] = dataclasses.replace(p, etapes=(p.etapes[0], dataclasses.replace(
            p.etapes[1], groupes=(("banque_centrale",), ("finances_publiques",))), p.etapes[2]))
    elif mutation == "lisent":
        phases[7] = dataclasses.replace(phases[7], lisent=(1, 4, 5))
    else:
        phases[3] = dataclasses.replace(phases[3], nom="Crédits")
    assert phases_declarees(tuple(phases)) != phases_lues(table_des_phases)


def test_etape_des_contreparties_lue_au_grand_livre():
    """L'étape des contreparties 17, 20 et 22 a une seule source, le grand livre : la dernière
    clôture du catalogue qui exécute des lignes."""
    from nations.noyau import grand_livre
    assert ordo._ETAPE_DES_CONTREPARTIES == grand_livre.DERNIERE_EXECUTION
    phases_executees = {ligne.phase for ligne in cat.LIGNE.values()} - {None}
    assert grand_livre.DERNIERE_EXECUTION == max(phases_executees, key=cat.PHASES.index)


def test_lecteur_des_lignes():
    assert lire_lignes("6 à 10, 11a à 11c, 14, 15", 6) == {"6": (
        "6", "7", "8", "9", "10", "11a", "11b", "11c", "14", "15")}
    assert lire_lignes("12, 13, puis 16, puis 21", 8) == {
        "8a": ("12", "13"), "8b": ("16",), "8c": ("21",)}
    assert lire_lignes("19a ; 19b au jalon J6", 7)["7"] == (
        "19a-ménages", "19a-banque", "19a-BC", "19b-ménages", "19b-banque")


def test_ecrivains_et_libelles():
    """Les écrivains de PHASES sont les huit radicaux des blocs, plus moteur et noyau ;
    la correspondance radical ↔ libellé est une bijection."""
    ecrivains = {b for e in ETAPES for g in e.groupes for b in g}
    assert ecrivains == set(RADICAUX_DES_BLOCS) | {MOTEUR, NOYAU} == set(LIBELLES)
    assert len(set(LIBELLES.values())) == len(LIBELLES)


def test_phases_structure():
    """Phase 7 à écrivain unique ; phase 9 par couches ; groupe de la phase 9 sans moteur."""
    assert PHASES[7].etapes[0].groupes == (("finances_publiques",),)
    assert PHASES[9].etapes[0].groupes[0] == (NOYAU,)
    assert PHASES[9].etapes[0].groupes[-1] == (MOTEUR,)
    assert [e.identifiant for e in ETAPES] == ["0"] + list(cat.PHASES)


# --------------------------------------------------------------------------
# B3 : assemblage et refus
# --------------------------------------------------------------------------


def test_assemblage_du_monde_d_essai():
    o = ordonnanceur_d_essai(plans_nuls(1))
    assert [e for e, _ in o.etapes] == list(cat.PHASES[:-1])
    # Ordre d'appel : groupe par groupe, ordre canonique des radicaux.
    assert [d.radical for d, _ in dict(o.etapes)["5"]] == [
        "prix", "production", "finances_publiques", "investissement", "menages"]
    assert [d.radical for d, _ in o.appels_de_la_phase_9] == ["investissement", "menages"]
    with pytest.raises(dataclasses.FrozenInstanceError):
        o.etapes = ()


def _retirer(radical, etape, champ, valeur):
    def remplacer(sieges):
        sieges[radical][etape] = dataclasses.replace(sieges[radical][etape], **{champ: valeur})
    return remplacer


def _ajouter_siege(radical, etape, **champs):
    def remplacer(sieges):
        sieges[radical][etape] = siege(etape, **champs)
    return remplacer


REFUS_D_ASSEMBLAGE = {
    "écrivain sans implémentation": (lambda s: s.pop("prix"), "sans implémentation"),
    "bloc écrivain d'aucune phase": (lambda s: s.update({"inconnu": {}}), "aucune phase"),
    "siège hors des étapes du bloc": (_ajouter_siege("prix", "6"), "ne déclare pas le bloc"),
    "étape sans siège": (lambda s: s["production"].pop("5"), "sans siège"),
    "ligne hors de sa phase": (_retirer("menages", "2", "propose", ("1",)), "hors de sa phase"),
    "ligne d'un autre bloc": (_retirer("banque", "6", "propose", ("6", "9", "10", "15")),
                              "autre bloc"),
    "ligne sans proposant": (_retirer("investissement", "3", "propose", ()), "exactement un"),
    "ligne proposée deux fois": (_retirer("investissement", "3", "propose", ("18", "18")),
                                 "exactement un"),
    "ligne 19b proposée": (_retirer("finances_publiques", "7", "propose", (
        "19a-ménages", "19a-banque", "19a-BC", "19b-ménages")), "autre bloc"),
    "contrepartie proposée": (_retirer("banque", "8c", "propose", ("21", "20")), "autre bloc"),
    "ligne inconnue": (_retirer("banque", "8c", "propose", ("21", "99")), "inconnue"),
    "flux déclaré en phase 9": (_retirer("menages", "9", "propose", ("1",)), "hors de sa phase"),
    "montant couvert par un autre bloc": (_retirer("banque_centrale", "8b", "couvre", ("16",)),
                                          "liste fermée"),
    "montant couvert hors de sa phase": (_retirer("finances_publiques", "7", "couvre", ("16",)),
                                         "liste fermée"),
    "montant couvert déclaré deux fois": (
        _retirer("finances_publiques", "8b", "couvre", ("16", "16")), "déclaré deux fois"),
    "variable du pas écrite en phase 9": (_retirer("menages", "9", "ecrit", ("x",)),
                                          "variables d'état"),
    "variable du pas écrite deux fois": (_retirer("banque_centrale", "1", "ecrit", ("i_CB", "W")),
                                         "déjà écrite"),
    "variable du pas homonyme d'une grandeur": (_retirer("travail", "1", "ecrit", ("annee",)),
                                                "déjà écrite"),
    "variable d'état d'un autre propriétaire": (_retirer("menages", "9", "etat", ("t",)),
                                                "autre bloc"),
    "variable d'état inconnue": (_retirer("menages", "9", "etat", ("zzz",)), "inconnue"),
    "triangularité : phase ultérieure": (_retirer("travail", "4", "lit", (Lecture("5", "P"),)),
                                         "triangularité"),
    "triangularité : même groupe": (_retirer("travail", "1", "lit", (Lecture("1", "i_CB"),)),
                                    "triangularité"),
    "triangularité : groupe ultérieur": (_retirer("travail", "4", "lit", (Lecture("4", "y"),)),
                                         "triangularité"),
    "triangularité : couche moteur de la phase 9": (
        _retirer("travail", "1", "lit", (Lecture("9", "P"),)), "déclarée en phase 9"),
    "source déclarée fausse": (_retirer("production", "5", "lit", (Lecture("5", "N"),)),
                               "écrite en phase 4"),
    "variable que personne n'écrit": (_retirer("production", "5", "lit", (Lecture("2", "q"),)),
                                      "personne"),
    "ligne lue avant sa clôture": (_retirer("banque", "6", "lit", (Lecture(GRAND_LIVRE, "16"),)),
                                   "avant la clôture"),
    "ligne de l'étape lue dans l'étape": (
        _retirer("investissement", "3", "lit", (Lecture(GRAND_LIVRE, "18"),)), "avant la clôture"),
    "contrepartie lue avant la phase 9": (
        _retirer("banque", "8c", "lit", (Lecture(GRAND_LIVRE, "20"),)), "avant la clôture"),
    "lecture inconnue du grand livre": (
        _retirer("banque", "8c", "lit", (Lecture(GRAND_LIVRE, "Z"),)), "inconnue"),
    "champ inconnu de l'ouverture": (_retirer("banque", "8c", "lit", (Lecture(OUVERTURE, "Z"),)),
                                     "champ inconnu"),
    "lecture inconnue du registre": (_retirer("prix", "5", "lit", (Lecture(REGISTRE, "P"),)),
                                     "inconnue du registre"),
    # Lecture retirée faute de lecteur à la fin du rang 3 (#106, P51).
    "variation sur le tour retirée": (
        _retirer("prix", "5", "lit", (Lecture(REGISTRE, "variation_sur_le_tour"),)),
        "inconnue du registre"),
    "source inconnue": (_retirer("prix", "5", "lit", (Lecture("6b", "P"),)), "source"),
    "phase hors de la colonne Lisent": (
        _retirer("investissement", "3", "lit", (Lecture("1", "i_CB"),)),
        "phase 1 hors de la colonne « Lisent » de la phase 3"),
    "ligne d'une phase hors de la colonne Lisent": (
        _retirer("production", "5", "lit", (Lecture(GRAND_LIVRE, "18"),)),
        "phase 3 hors de la colonne « Lisent » de la phase 5"),
    "indice des prix écrit par un autre bloc": (
        lambda s: (s.__setitem__("prix", {"5": siege("5", etat=("mu_tilde",))}),
                   s["production"].__setitem__("5", siege(
                       "5", ecrit=("P",), propose=("4",),
                       etat=variables_d_etat_de("production", "5")))),
        "indice des prix écrit par production"),
}


@pytest.mark.parametrize("cas", sorted(REFUS_D_ASSEMBLAGE))
def test_assemblage_refuse(cas):
    """B3 : chaque déclaration fautive est refusée avant le premier pas, avec un diagnostic."""
    remplacer, motif = REFUS_D_ASSEMBLAGE[cas]
    blocs = []
    for radical, sieges in declarations_d_essai(remplacer).items():
        blocs.append(fabriquer(radical, sieges.values(),
                               {e: (lambda vue: None) for e in sieges}))
    with pytest.raises(DefautDeDeclaration, match=motif):
        assembler(PHASES, blocs, PARAMETRES_DE_REFERENCE, SANS_ENTREES)


@pytest.mark.parametrize("lecture, etape, lecteur", [
    (Lecture("4", "N"), "4", "production"),           # même phase, groupe antérieur
    (Lecture(GRAND_LIVRE, "16"), "8c", "banque"),     # sous-phase antérieure
    (Lecture(GRAND_LIVRE, "12"), "8b", "finances_publiques"),
    (Lecture(GRAND_LIVRE, "20"), "9", "menages"),     # contrepartie lue en phase 9
    (Lecture("0", "date_de_decision"), "1", "travail"),
    (Lecture(OUVERTURE, "registre_prix"), "1", "travail"),
    (Lecture(GRAND_LIVRE, "D_H"), "2", "menages"),    # position courante
    (Lecture("0", "date_de_decision"), "3", "investissement"),  # phase 0 hors de « Lisent »
    (Lecture("1", "i_CB"), "7", "finances_publiques"),  # phase 1 dans « Lisent » de la 7
])
def test_lectures_admises(lecture, etape, lecteur):
    """B3 : lectures triangulaires admises."""
    def remplacer(sieges):
        s = sieges[lecteur][etape]
        sieges[lecteur][etape] = dataclasses.replace(s, lit=s.lit + (lecture,))
    assembler(PHASES, blocs_d_essai(plans_nuls(1), remplacer=remplacer), PARAMETRES_DE_REFERENCE, SANS_ENTREES)


# Lectures de montants exécutés prévues par la spécification : (lecteur, étape, lignes).
LECTURES_DU_GRAND_LIVRE_PREVUES = [
    # Investissement en phase 6 : la ligne 3 (phase 5).
    ("investissement", "6", ("3",)),
    # Ménages en phase 9 : les lignes 5 à 15 (phases 4, 6 et 8 (a)).
    ("menages", "9", ("5", "6", "7", "8", "9", "10", "11a", "11b", "11c", "12", "13", "14",
                      "15")),
    # État en phase 7 : les lignes des phases 4 à 6 (spécification, entrées de la phase 7
    # du bloc État).
    ("finances_publiques", "7", ("2", "5", "6", "7", "10", "11a", "11b", "11c", "14", "15")),
]


@pytest.mark.parametrize("lecteur, etape, lignes", LECTURES_DU_GRAND_LIVRE_PREVUES)
def test_lectures_du_grand_livre_prevues_admises(lecteur, etape, lignes):
    """Décision du 07/10/2026 : la colonne « Lisent » borne aussi les montants exécutés lus
    au grand livre ; les lectures prévues par la spécification restent admises."""
    lectures = tuple(Lecture(GRAND_LIVRE, ligne) for ligne in lignes)

    def remplacer(sieges):
        s = sieges[lecteur][etape]
        sieges[lecteur][etape] = dataclasses.replace(s, lit=s.lit + lectures)
    assembler(PHASES, blocs_d_essai(plans_nuls(1), remplacer=remplacer), PARAMETRES_DE_REFERENCE, SANS_ENTREES)


@pytest.mark.parametrize("lecteur, etape, ligne, retiree", [
    ("finances_publiques", "7", "5", 4),   # ligne de la phase 4
    ("investissement", "6", "3", 5),       # ligne de la phase 5
    ("menages", "9", "17", 8),             # contrepartie, rattachée à 8 (c)
])
def test_colonne_lisent_borne_les_montants_executes(lecteur, etape, ligne, retiree):
    """Une lecture admise du montant exécuté d'une ligne est refusée si l'on retire la phase de
    la ligne (8 pour une contrepartie) de la colonne « Lisent » de la phase lectrice. Dans
    l'étape lectrice, cette lecture est la seule déclarée."""
    def remplacer(sieges):
        for radical in sieges:
            if etape in sieges[radical]:
                sieges[radical][etape] = dataclasses.replace(sieges[radical][etape], lit=())
        sieges[lecteur][etape] = dataclasses.replace(sieges[lecteur][etape],
                                                     lit=(Lecture(GRAND_LIVRE, ligne),))
    blocs = blocs_d_essai(plans_nuls(1), remplacer=remplacer)
    assembler(PHASES, blocs, PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    numero = int(etape)
    phases = list(PHASES)
    phases[numero] = dataclasses.replace(
        phases[numero], lisent=tuple(p for p in phases[numero].lisent if p != retiree))
    with pytest.raises(DefautDeDeclaration, match=f"phase {retiree} hors de la colonne "
                       f"« Lisent » de la phase {numero}") as refus:
        assembler(tuple(phases), blocs, PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    assert (refus.value.etape, refus.value.bloc, refus.value.nom) == (etape, lecteur, ligne)


def _plan_de_la_phase_2(sieges):
    s = sieges["menages"]["2"]
    sieges["menages"]["2"] = dataclasses.replace(s, ecrit=s.ecrit + ("T_H_plan",))
    s = sieges["finances_publiques"]["6"]
    sieges["finances_publiques"]["6"] = dataclasses.replace(
        s, lit=s.lit + (Lecture("2", "T_H_plan"),))


def test_colonne_lisent_normative():
    """Décision du 07/10/2026 : la phase 6 lit la phase 2 (impôt des ménages planifié en
    phase 2, proposé en phase 6) ; sans la phase 2 dans sa colonne « Lisent », la même
    déclaration est refusée."""
    blocs = blocs_d_essai(plans_nuls(1), remplacer=_plan_de_la_phase_2)
    assert 2 in PHASES[6].lisent
    assembler(PHASES, blocs, PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    phases = list(PHASES)
    phases[6] = dataclasses.replace(phases[6], lisent=(1, 3, 4, 5))
    with pytest.raises(DefautDeDeclaration, match="phase 2 hors de la colonne « Lisent » de la "
                       "phase 6") as refus:
        assembler(tuple(phases), blocs, PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    assert (refus.value.etape, refus.value.bloc, refus.value.nom) == (
        "6", "finances_publiques", "T_H_plan")


def _couverture_de_la_phase_2(sieges):
    s = sieges["finances_publiques"]["2"]
    sieges["finances_publiques"]["2"] = dataclasses.replace(s, ecrit=s.ecrit + ("T_cou",))
    s = sieges["finances_publiques"]["7"]
    sieges["finances_publiques"]["7"] = dataclasses.replace(
        s, lit=s.lit + (Lecture("2", "T_cou"),))


def test_phase_7_lit_la_phase_2():
    """Décision du 07/10/2026 : la phase 7 lit la phase 2 (couverture des intérêts T^cou_t,
    calculée en phase 2 (E4), lue par E12 en phase 7) ; sans la phase 2 dans sa colonne
    « Lisent », la même déclaration est refusée."""
    blocs = blocs_d_essai(plans_nuls(1), remplacer=_couverture_de_la_phase_2)
    assert 2 in PHASES[7].lisent
    assembler(PHASES, blocs, PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    phases = list(PHASES)
    phases[7] = dataclasses.replace(phases[7], lisent=(1, 4, 5, 6))
    with pytest.raises(DefautDeDeclaration, match="phase 2 hors de la colonne « Lisent » de la "
                       "phase 7") as refus:
        assembler(tuple(phases), blocs, PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    assert (refus.value.etape, refus.value.bloc, refus.value.nom) == (
        "7", "finances_publiques", "T_cou")


def test_bloc_sans_declaration_ni_methode():
    blocs = blocs_d_essai(plans_nuls(1))
    with pytest.raises(DefautDeDeclaration, match="sans déclaration"):
        assembler(PHASES, blocs + [object()], PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    sans_methode = fabriquer("prix", [siege("5", ecrit=("P",), etat=("mu_tilde",))], {})
    autres = [b for b in blocs if b.declaration.radical != "prix"]
    with pytest.raises(DefautDeDeclaration, match="phase_5 absente"):
        assembler(PHASES, autres + [sans_methode], PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    with pytest.raises(DefautDeDeclaration, match="même radical"):
        assembler(PHASES, blocs + blocs[:1], PARAMETRES_DE_REFERENCE, SANS_ENTREES)


@pytest.mark.parametrize("mutation, motif", [
    ("moteur dans un groupe de blocs", "moteur hors de sa place"),
    ("noyau absent de la phase 9", "noyau hors de sa place"),
    ("étape absente", "clôtures du noyau"),
    ("lignes fausses", "catalogue"),
])
def test_assemblage_refuse_une_declaration_des_phases_fautive(mutation, motif):
    phases = list(PHASES)
    if mutation == "moteur dans un groupe de blocs":
        e = phases[1].etapes[0]
        phases[1] = dataclasses.replace(phases[1], etapes=(dataclasses.replace(
            e, groupes=(("moteur", "travail"), ("banque_centrale",))),))
    elif mutation == "noyau absent de la phase 9":
        e = phases[9].etapes[0]
        phases[9] = dataclasses.replace(phases[9], etapes=(dataclasses.replace(
            e, groupes=e.groupes[1:]),))
    elif mutation == "étape absente":
        phases[8] = dataclasses.replace(phases[8], etapes=phases[8].etapes[:2])
    else:
        phases[3] = dataclasses.replace(phases[3], etapes=(dataclasses.replace(
            phases[3].etapes[0], lignes=("18", "21")),))
    with pytest.raises(DefautDeDeclaration, match=motif):
        assembler(tuple(phases), blocs_d_essai(plans_nuls(1)), PARAMETRES_DE_REFERENCE, SANS_ENTREES)


class _BaseAEmplacement:
    __slots__ = ("memoire",)


class _BaseSansSlots:
    pass


@pytest.mark.parametrize("cas, bases, slots, motif", [
    ("sans __slots__", (), None, "__dict__"),
    ("__slots__ non vide", (), ("memoire",), "__slots__ non vide de Bloc_prix"),
    ("__slots__ en chaîne", (), "memoire", "__slots__ non vide de Bloc_prix"),
    ("emplacement hérité", (_BaseAEmplacement,), (), "__slots__ non vide de _BaseAEmplacement"),
    ("__dict__ hérité", (_BaseSansSlots,), (), "__dict__"),
])
def test_bloc_a_attribut_d_instance_refuse(cas, bases, slots, motif):
    """Annotation du 07/10/2026, point 8 : un bloc n'a aucun attribut d'instance, même vide."""
    blocs = [b for b in blocs_d_essai(plans_nuls(1)) if b.declaration.radical != "prix"]
    sieges = declarations_d_essai()["prix"]
    fautif = fabriquer("prix", sieges.values(), {e: (lambda vue: None) for e in sieges},
                       bases=bases, slots=slots)
    with pytest.raises(DefautDeDeclaration, match=motif) as refus:
        assembler(PHASES, blocs + [fautif], PARAMETRES_DE_REFERENCE, SANS_ENTREES)
    assert refus.value.bloc == "prix"


def test_blocs_d_essai_sans_attribut_d_instance():
    """Les blocs d'essai s'y conforment : déclaration en attribut de classe."""
    for bloc in blocs_d_essai(plans_nuls(1)):
        assert not hasattr(bloc, "__dict__")
        assert "declaration" in type(bloc).__dict__


# --------------------------------------------------------------------------
# B5 : déroulement d'un pas
# --------------------------------------------------------------------------


def test_pas_complet_et_releves_dans_l_ordre():
    """Onze clôtures relevées dans l'ordre, puis la fin du pas ; t avance de 1."""
    plans = tirer_plans(6)
    o = ordonnanceur_d_essai(plans)
    releve = Enregistreur()
    etat = etat_initial()
    for t in range(6):
        etat = executer_pas(etat, ENTREES_VIDES, o, releve)
        assert etat.t == t + 1
    attendu = [(t, p) for t in range(6) for p in list(cat.PHASES) + ["fin"]]
    assert [(e.t, e.phase if type(e) is ClotureDePhase else "fin")
            for e in releve.evenements] == attendu
    assert all(type(e) is FinDePas for e in releve.evenements[11::12])


def test_couches_de_la_phase_9_dans_l_ordre():
    """ADR 0009, point 2 : clôture du noyau (relevée), puis les blocs du groupe, puis la
    couche moteur (fin du pas relevée), consignés dans un même journal."""
    journal = []

    class Journal:
        __slots__ = ()

        def relever(self, evenement):
            journal.append(("clôture", evenement.phase) if type(evenement) is ClotureDePhase
                           else ("fin",))

    plans = plans_nuls(2)

    def consigner(radical):
        base = action_d_essai(radical, "9", plans, 0.02)

        def agir(vue):
            journal.append(("bloc", radical))
            base(vue)
        return agir

    o = ordonnanceur_d_essai(plans, actions={(r, "9"): consigner(r)
                                             for r in ("menages", "investissement")})
    trajectoire(o, etat_initial(), 2, Journal())
    pas = [("clôture", p) for p in cat.PHASES] + [("fin",)]
    pas[-1:-1] = [("bloc", "investissement"), ("bloc", "menages")]
    assert journal == pas + pas
    assert pas[-5:] == [("clôture", "8c"), ("clôture", "9"), ("bloc", "investissement"),
                        ("bloc", "menages"), ("fin",)]


def test_identifiant_et_graine_recopies():
    """L'état t + 1 garde l'identifiant et la graine du pays (valeurs autres que celles de
    l'état d'essai par défaut)."""
    o = ordonnanceur_d_essai(plans_nuls(3))
    etat = dataclasses.replace(etat_initial(), identifiant="B", graine=12345)
    for t in range(3):
        etat = executer_pas(etat, ENTREES_VIDES, o, ObservateurNul())
        assert (etat.identifiant, etat.graine, etat.t) == ("B", 12345, t + 1)


ENTREES_D_ESSAI = DeclarationDesEntrees(("sigma_L",), ("levier",))


def _valeurs_des_entrees(t):
    return EntreesDuTour((("sigma_L", 0.5 + t),), (("levier", 0.03),))


def test_fin_de_pas_porte_variables_et_grandeurs():
    """E1 (annotation du 07/10/2026, point 2) : variables du pas écrites et grandeurs
    calculées à l'ouverture, (nom, valeur) de types de base, dans l'ordre d'inscription."""
    plans = plans_nuls(14)
    o = ordonnanceur_d_essai(plans, entrees=ENTREES_D_ESSAI)
    releve = Enregistreur()
    etat = etat_initial()
    for t in range(14):
        etat = executer_pas(etat, _valeurs_des_entrees(t), o, releve)
    fins = [e for e in releve.evenements if type(e) is FinDePas]
    assert [f.t for f in fins] == list(range(14))
    facteur = facteur_par_pas(TauxDeCroissance(0.02))
    assert fins[13].etat.registre_prix[0] == fins[12].etat.registre_prix[0] * facteur
    for f in (fins[0], fins[13]):
        t = f.t
        # P_t : premier niveau du registre avancé de l'état t + 1.
        p_t = f.etat.registre_prix[0]
        # Ordre d'inscription : entrées, puis radicaux dans l'ordre canonique, sièges dans
        # leur ordre, écritures puis valeurs du pas suivant des variables d'état (reconduites
        # par les blocs d'essai).
        e = VARIABLES_DES_BLOCS
        assert f.variables_du_pas == (
            ("sigma_L", 0.5 + t), ("levier", 0.03),
            ("i_L_suivant", e["i_L"]), ("i_D_suivant", e["i_D"]), ("i_CB", 1.0 + t),
            ("pi_e_suivant", e["pi_e"]), ("r_hat_etoile_suivant", e["r_hat_etoile"]),
            ("pi_etoile_suivant", e["pi_etoile"]), ("Y_HS_m1_suivant", e["Y_HS_m1"]),
            ("varrho_bar_L_suivant", e["varrho_bar_L"]), ("ti_suivant", e["ti"]),
            ("y_m1_suivant", e["y_m1"]), ("T_F_m1_suivant", e["T_F_m1"]),
            ("varrho_bar_D_suivant", e["varrho_bar_D"]), ("YD_m1_suivant", e["YD_m1"]),
            (INDICE_DES_PRIX, p_t),
            ("mu_tilde_suivant", e["mu_tilde"]), ("y", 1.0 + t),
            ("v_e_suivant", e["v_e"]), ("IN_vol_suivant", e["IN_vol"]),
            ("pr_suivant", e["pr"]), ("K_vol_suivant", e["K_vol"]),
            ("W", 1.0 + t), ("W_suivant", e["W"]), ("N", 1.0 + t),
            ("U_suivant", e["U"]), ("N_suivant", e["N"]), ("N_pa_suivant", e["N_pa"]))
    # Facteur de croissance tendancielle (annotation du 13/11/2026, point 4), aux tables de
    # référence : produit des conversions géométriques de g_pr et de g_N (P88) ; g retirée
    # (#144, point 3).
    facteur_g = facteur_par_pas(TauxDeCroissance(0.02)) * facteur_par_pas(TauxDeCroissance(0.0))
    # Puis f(π*_t) (#159), la cible par pas, Γ^e et γ^e sur π*_t lue à l'ouverture (#61 ;
    # ADR 0013, annotation du 14/11/2026, point 7), π* reconduite par le bloc d'essai.
    f_cible = facteur_par_pas(TauxDeCroissance(e["pi_etoile"]))
    gamma_e = facteur_g * f_cible
    # Conversions partagées (#144, point 2) : f(g_pr), f(g_N), puis `facteur_g`, puis δ/n_a.
    conversions = (("facteur_g_pr", facteur_par_pas(TauxDeCroissance(0.02))),
                   ("facteur_g_N", facteur_par_pas(TauxDeCroissance(0.0))),
                   ("facteur_g", facteur_g),
                   ("delta_pas", par_pas(PARAMETRES_DE_REFERENCE.investissement.delta)))
    tendance = conversions + (
        ("facteur_pi_etoile", f_cible), ("pi_etoile_pas", f_cible - 1.0),
        ("Gamma_e", gamma_e), ("gamma_e", gamma_e - 1.0),
        # i_L/n_a et i_D/n_a sur les taux d'ouverture (#161).
        ("i_L_pas", e["i_L"] / N_A), ("i_D_pas", e["i_D"] / N_A),
        # Dette visée à la cible reconduite (#338) : valeur de sa fonction, aux tables de référence.
        ("b_bar", dette_visee(entrees_des_tables(PARAMETRES_DE_REFERENCE, pi_etoile=e["pi_etoile"], p_0=1.0, pr_0=1.0,
                                                 N_pa_0=1.0), leviers_de_reference(PARAMETRES_DE_REFERENCE))))
    assert fins[0].grandeurs_ouverture == (("annee", 1), ("mois", 1),
                                           ("date_de_decision", True)) + tendance
    assert fins[13].grandeurs_ouverture == (("annee", 2), ("mois", 2),
                                            ("date_de_decision", True)) + tendance
    for f in fins:
        for nom, valeur in f.variables_du_pas + f.grandeurs_ouverture:
            assert type(nom) is str and type(valeur) in (float, int, bool, tuple)
    with pytest.raises(dataclasses.FrozenInstanceError):
        fins[0].variables_du_pas = ()


def test_gamma_e_calcule_une_seule_fois_par_pas_en_phase_0(monkeypatch):
    """Critère de #61 (ADR 0013, annotation du 14/11/2026, point 7) : la fonction de Γ^e est
    appelée une fois par pas, par la phase 0 de `executer_pas`, après `facteur_g` (les
    grandeurs déjà calculées qu'elle reçoit), sur l'état d'ouverture du pas ; aucun bloc ne
    l'appelle."""
    appels = []
    remplacees = []
    for g in ordo.GRANDEURS_OUVERTURE:
        if g.nom == "Gamma_e":
            def compter(etat, parametres, deja, fonction=g.fonction):
                appels.append((etat.t, tuple(deja)))
                return fonction(etat, parametres, deja)
            g = GrandeurOuverture(g.nom, compter, g.label, g.unite)
        remplacees.append(g)
    monkeypatch.setattr(ordo, "GRANDEURS_OUVERTURE", tuple(remplacees))
    o = ordonnanceur_d_essai(plans_nuls(3))
    etat = etat_initial()
    for _ in range(3):
        etat = executer_pas(etat, ENTREES_VIDES, o, ObservateurNul())
    precedentes = ("annee", "mois", "date_de_decision", "facteur_g_pr", "facteur_g_N",
                   "facteur_g", "delta_pas", "facteur_pi_etoile", "pi_etoile_pas")
    assert appels == [(t, precedentes) for t in range(3)]


def test_facteur_de_la_cible_converti_une_seule_fois_par_pas(monkeypatch):
    """#159 (ADR 0014, annotation du 22/12/2026, points 1 et 2) : la phase 0 convertit π*_t en
    facteur par pas une seule fois par pas ; décompte des appels de `facteur_par_pas` par le
    module des grandeurs d'ouverture, à π* = 7 %, valeur distincte de g_pr et de g_N."""
    convertis = []

    def compter(taux):
        convertis.append(taux.valeur)
        return facteur_par_pas(taux)
    monkeypatch.setattr(ouverture, "facteur_par_pas", compter)
    monkeypatch.setitem(VARIABLES_DES_BLOCS, "pi_etoile", 0.07)
    o = ordonnanceur_d_essai(plans_nuls(3))
    etat = etat_initial()
    for _ in range(3):
        etat = executer_pas(etat, ENTREES_VIDES, o, ObservateurNul())
    p = PARAMETRES_DE_REFERENCE
    assert convertis == [p.production.g_pr.valeur, p.travail.g_N.valeur, 0.07] * 3


def test_grandeur_d_ouverture_non_finie_refusee_au_nom_du_moteur_en_phase_0(monkeypatch):
    """#137 : le moteur écrit les grandeurs calculées à l'ouverture sous (« 0 », `moteur`) ; une
    grandeur non finie est refusée par l'espace du pas, refus qui nomme le pas, la phase 0 et le
    moteur."""
    remplacees = tuple(
        GrandeurOuverture(g.nom, lambda etat, parametres, deja: float("inf"), g.label, g.unite)
        if g.nom == "mois" else g for g in ordo.GRANDEURS_OUVERTURE)
    monkeypatch.setattr(ordo, "GRANDEURS_OUVERTURE", remplacees)
    o = ordonnanceur_d_essai(plans_nuls(1))
    with pytest.raises(RefusDuMoteur, match="non finie") as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        0, "0", MOTEUR, "mois")


def test_fin_de_pas_independante_de_l_ordre_de_la_liste_de_blocs():
    """L'ordre déclaré ne dépend pas de l'ordre de la liste passée à `assembler` : trois
    ordres de la liste, mêmes `FinDePas` (égales et bit à bit)."""
    plans = tirer_plans(3)
    blocs = blocs_d_essai(plans)
    melange = list(blocs)
    np.random.default_rng(GRAINE).shuffle(melange)
    ordres = (blocs, blocs[::-1], melange)
    assert len({tuple(b.declaration.radical for b in liste) for liste in ordres}) == 3
    fins = []
    for liste in ordres:
        o = assembler(PHASES, liste, PARAMETRES_DE_REFERENCE, ENTREES_D_ESSAI)
        releve = Enregistreur()
        etat = etat_initial()
        for t in range(3):
            etat = executer_pas(etat, _valeurs_des_entrees(t), o, releve)
        fins.append([e for e in releve.evenements if type(e) is FinDePas])
    assert fins[0] == fins[1] == fins[2]
    assert empreinte(fins[0]) == empreinte(fins[1]) == empreinte(fins[2])
    # Dont YD_m1_suivant (schéma v4, #60) ; ti, y_m1, T_F_m1, varrho_bar_L (#67) ; Y_HS_m1_suivant
    # (schéma v5, #132) ; varrho_bar_D_suivant (schéma v6, #340).
    assert len(fins[0][0].variables_du_pas) == 28


def test_ligne_16_negative_et_montant_couvert_exerces():
    """Le monde d'essai couvre la ligne 16 négative avec déclaration du montant couvert."""
    plans = tirer_plans(6)
    assert any(plans[t]["16"]["Pi_CB"] < 0.0 for t in range(6))
    assert any(plans[t]["16"]["Pi_CB"] > 0.0 for t in range(6))


def test_observation_sans_effet_et_ouverture_figee():
    """E1 : ObservateurNul ou enregistreur, mêmes sauvegardes ; ADR 0009, test (4)."""
    plans = tirer_plans(12)
    o = ordonnanceur_d_essai(plans)
    debut = etat_initial()
    avant = sauvegarder([debut])
    nul = trajectoire(o, debut, 12, ObservateurNul())
    observe = trajectoire(o, debut, 12, Enregistreur())
    assert sauvegarder([nul]) == sauvegarder([observe])
    assert sauvegarder([debut]) == avant


def test_executer_pas_sans_etat_propre():
    """B5 : deux exécutions du même pas, ou d'un pas après d'autres, sont identiques bit à bit."""
    plans = tirer_plans(4)
    o = ordonnanceur_d_essai(plans)
    e0 = etat_initial()
    r1, r2, r3 = Enregistreur(), Enregistreur(), Enregistreur()
    executer_pas(e0, ENTREES_VIDES, o, r1)
    trajectoire(o, e0, 3, Enregistreur())
    executer_pas(e0, ENTREES_VIDES, o, r2)
    executer_pas(e0, ENTREES_VIDES, ordonnanceur_d_essai(plans), r3)
    assert empreinte(r1.evenements) == empreinte(r2.evenements) == empreinte(r3.evenements)


def test_flux_propose_en_phase_9_refuse():
    """ADR 0009, point 2 : un bloc du groupe de la phase 9 qui propose un flux est arrêté."""
    def proposer_en_9(vue):
        vue.proposer("1", {"C": 1.0})
    o = ordonnanceur_d_essai(plans_nuls(1), actions={("menages", "9"): proposer_en_9})
    with pytest.raises(RefusDuMoteur, match="aucun flux en phase 9") as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.etape, refus.value.bloc, refus.value.nom) == ("9", "menages", "1")


def test_declaration_de_montant_couvert_en_phase_9_refusee():
    def couvrir_en_9(vue):
        vue.declarer_montant_couvert("16", 0.0)
    o = ordonnanceur_d_essai(plans_nuls(1), actions={("menages", "9"): couvrir_en_9})
    with pytest.raises(RefusDuMoteur, match="aucun flux en phase 9"):
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())


def test_ligne_non_declaree_refusee_par_la_vue():
    """B2 : la vue n'ouvre au bloc que les lignes de son siège ; le noyau reste le dernier
    rempart (une ligne d'une autre phase y serait refusée)."""
    def proposer_hors_siege(vue):
        vue.proposer("2", {"G": 1.0})
    o = ordonnanceur_d_essai(plans_nuls(1), actions={("finances_publiques", "2"):
                                                     proposer_hors_siege})
    with pytest.raises(RefusDuMoteur, match="ligne non déclarée") as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert refus.value.etape == "2" and "phase 9" not in str(refus.value)


def _remplacer_action(radical, etape, faire):
    base = action_d_essai(radical, etape, plans_nuls(1), 0.02)

    def agir(vue):
        faire(vue, base)
    return {(radical, etape): agir}


@pytest.mark.parametrize("cas, faire, motif", [
    ("seconde écriture", lambda vue, base: (base(vue), vue.ecrire_pas("y", 2.0)),
     "seconde écriture"),
    ("écriture non déclarée", lambda vue, base: (base(vue), vue.ecrire_pas("N", 2.0)),
     "non déclarée par le bloc"),
    ("lecture non déclarée", lambda vue, base: (base(vue), vue.lire("i_CB")), "non déclarée"),
    ("variable d'état d'un autre propriétaire", lambda vue, base: (
        base(vue), vue.ecrire_etat("t", 1)), "hors de son propriétaire"),
    ("valeur NumPy", lambda vue, base: vue.ecrire_pas("y", np.float64(1.0)), "float, int"),
    ("valeur non finie", lambda vue, base: vue.ecrire_pas("y", float("nan")), "non finie"),
])
def test_refus_a_l_execution(cas, faire, motif):
    """B4 : l'espace du pas et la vue refusent ce qui n'est pas déclaré, jamais un défaut."""
    o = ordonnanceur_d_essai(plans_nuls(1), actions=_remplacer_action("production", "4", faire))
    with pytest.raises(RefusDuMoteur, match=motif) as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert refus.value.t == 0


@pytest.mark.parametrize("valeur", [float("nan"), float("inf"), -float("inf"),
                                    (1.0, float("nan")), (float("-inf"),)])
def test_espace_du_pas_refuse_une_valeur_non_finie(valeur):
    """Constat 6 de l'audit de #97 : NaN et infinis refusés, éléments d'un n-uplet compris."""
    espace = ordo.VariablesDuPas(frozenset({"x"}), 3)
    with pytest.raises(RefusDuMoteur, match="non finie") as refus:
        espace.ecrire("x", valeur, etape="4", bloc="production")
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        3, "4", "production", "x")
    espace.ecrire("x", (1.0, 2.0), etape="4", bloc="production")
    assert espace.lire("x") == (1.0, 2.0)


# Les quatre refus génériques de `VariablesDuPas.ecrire` (#137) : (cas, écriture préalable,
# nom écrit, valeur, motif du message). Chacun nomme le pas, l'étape et le bloc écrivain.
REFUS_GENERIQUES = (
    ("nom non déclaré", None, "z", 1.0, "non déclarée"),
    ("seconde écriture", ("x", 1.0), "x", 2.0, "seconde écriture"),
    ("type refusé", None, "x", np.float64(1.0), "float, int, bool ou tuple de float"),
    ("valeur non finie hors de DOMAINES_DU_PAS", None, "x", float("inf"), "non finie"),
)


@pytest.mark.parametrize("cas, prealable, nom, valeur, motif", REFUS_GENERIQUES,
                         ids=[c[0] for c in REFUS_GENERIQUES])
def test_refus_generique_nomme_le_pas_l_etape_et_le_bloc(cas, prealable, nom, valeur, motif):
    """#137 : chaque refus générique de l'espace du pas nomme le pas, l'étape et le bloc
    écrivain, comme `PlanHorsDomaine` ; le refus est un `RefusDuMoteur` générique, et le message
    composé les cite."""
    espace = ordo.VariablesDuPas(frozenset({"x"}), 7)
    if prealable is not None:
        espace.ecrire(*prealable, etape="3", bloc="travail")
    with pytest.raises(RefusDuMoteur, match=motif) as refus:
        espace.ecrire(nom, valeur, etape="3", bloc="travail")
    assert type(refus.value) is RefusDuMoteur
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        7, "3", "travail", nom)
    assert str(refus.value).startswith(f"pas 7, phase 3, bloc travail, « {nom} » : ")


def test_ecriture_de_l_espace_du_pas_sans_etape_ni_bloc_impossible():
    """#137 : l'étape et le bloc sont obligatoires, sans valeur par défaut (aucun appel ne peut
    les omettre)."""
    espace = ordo.VariablesDuPas(frozenset({"x"}), 0)
    with pytest.raises(TypeError):
        espace.ecrire("x", 1.0)
    with pytest.raises(TypeError):
        espace.ecrire("x", 1.0, etape="0")
    with pytest.raises(TypeError):
        espace.ecrire("x", 1.0, bloc=MOTEUR)
    with pytest.raises(RefusDuMoteur, match="avant son écriture"):
        espace.lire("x")


def test_valeur_du_pas_suivant_non_finie_refusee_au_nom_du_bloc():
    """#137 : `Vue.ecrire_etat` passe son étape et son bloc à l'espace du pas pour
    `<nom>_suivant` : le refus de finitude nomme le bloc propriétaire et sa phase d'écriture."""
    def ecrire_nan(vue, base):
        vue.ecrire_etat("U", float("nan"))
    o = ordonnanceur_d_essai(plans_nuls(1), actions=_remplacer_action("travail", "4",
                                                                      ecrire_nan))
    with pytest.raises(RefusDuMoteur, match="non finie") as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        0, "4", "travail", "U" + SUFFIXE_SUIVANT)


# --------------------------------------------------------------------------
# Domaine des plans (#124 ; P120, P129 ; ADR 0013, annotation du 14/11/2026 (J3-d1), point 4)
# --------------------------------------------------------------------------

PLANS = ("C_plan", "I_plan", "G_plan")
# Valeurs hors du domaine des plans : −1 ulp sous 0 (plus petit sous-normal négatif), −1,
# NaN, ±∞, l'entier −1 (type de base admis par l'espace du pas) et le n-uplet (1,0,) (type de
# base, mais pas un plan).
HORS_DOMAINE = (math.nextafter(0.0, -1.0), -1.0, float("nan"), float("inf"), -float("inf"), -1,
                (1.0,))
# Valeurs du domaine : −0,0, 0, le plus petit sous-normal positif, 1, l'entier 0.
DANS_LE_DOMAINE = (-0.0, 0.0, math.nextafter(0.0, 1.0), 1.0, 0)


def test_domaines_du_pas_liste_fermee():
    """P129 : `DOMAINES_DU_PAS` est une liste fermée, en lecture seule, des trois plans des
    acheteurs ; aucun de ses noms n'est une variable d'état, une valeur du pas suivant ni une
    grandeur calculée à l'ouverture (leur domaine relève du schéma ou de la grandeur)."""
    assert type(DOMAINES_DU_PAS) is MappingProxyType
    assert tuple(DOMAINES_DU_PAS) == PLANS
    with pytest.raises(TypeError):
        DOMAINES_DU_PAS["y"] = DOMAINES_DU_PAS["C_plan"]
    etat = {f.name for f in dataclasses.fields(EtatPays)}
    ouverture = {g.nom for g in ordo.GRANDEURS_OUVERTURE}
    for nom in DOMAINES_DU_PAS:
        assert nom not in etat and nom not in ouverture
        assert not nom.endswith(SUFFIXE_SUIVANT)
    assert issubclass(PlanHorsDomaine, RefusDuMoteur)


@pytest.mark.parametrize("nom", PLANS)
@pytest.mark.parametrize("valeur", HORS_DOMAINE, ids=repr)
def test_plan_hors_domaine_refuse_par_l_espace_du_pas(nom, valeur):
    """Un plan négatif (−1 ulp compris), NaN ou infini est refusé par `PlanHorsDomaine`, et non
    par le refus générique de finitude, qu'il précède ; rien n'est écrit (aucun écrêtage) ; un
    autre nom de l'espace n'a que le contrôle générique."""
    espace = ordo.VariablesDuPas(frozenset({nom, "x"}), 4)
    with pytest.raises(PlanHorsDomaine, match="hors du domaine") as refus:
        espace.ecrire(nom, valeur, etape="2", bloc="menages")
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        4, "2", "menages", nom)
    assert repr(valeur) in str(refus.value)
    with pytest.raises(RefusDuMoteur, match="avant son écriture"):
        espace.lire(nom)
    if type(valeur) in (int, tuple) or math.isfinite(valeur):
        espace.ecrire("x", valeur, etape="2", bloc="menages")
    else:
        with pytest.raises(RefusDuMoteur, match="non finie") as generique:
            espace.ecrire("x", valeur, etape="2", bloc="menages")
        assert type(generique.value) is RefusDuMoteur
        assert (generique.value.etape, generique.value.bloc) == ("2", "menages")


@pytest.mark.parametrize("nom", PLANS)
@pytest.mark.parametrize("valeur", DANS_LE_DOMAINE, ids=repr)
def test_plan_dans_le_domaine_admis_au_bit(nom, valeur):
    """−0,0, 0 et les plans positifs sont admis et relus au bit (signe de −0,0 compris)."""
    espace = ordo.VariablesDuPas(frozenset({nom}), 0)
    espace.ecrire(nom, valeur, etape="2", bloc="menages")
    lu = espace.lire(nom)
    assert type(lu) is type(valeur) and bits_de_base(lu) == bits_de_base(valeur)


@pytest.mark.parametrize("nom", PLANS)
@pytest.mark.parametrize("famille", ["scenario", "leviers"])
def test_plan_en_entree_du_tour_refuse_a_l_assemblage(nom, famille):
    """#124 (constat M1 de l'audit du rang 2) : un plan n'est écrit que par un bloc ; une entrée
    du tour, de scénario ou levier, sous le nom d'une variable de `DOMAINES_DU_PAS` est refusée
    à l'assemblage, avant tout pas."""
    entrees = (DeclarationDesEntrees((nom,), ()) if famille == "scenario"
               else DeclarationDesEntrees((), (nom,)))
    with pytest.raises(DefautDeDeclaration, match="DOMAINES_DU_PAS") as refus:
        ordonnanceur_d_essai(plans_nuls(1), entrees=entrees)
    assert (refus.value.etape, refus.value.bloc, refus.value.nom) == (
        "0" if famille == "scenario" else "1", MOTEUR, nom)


def _ecrire_un_plan(radical, nom, valeur):
    """Sièges et action d'essai : le bloc `radical` écrit `nom` = `valeur` en phase 2, après son
    action d'essai."""
    def remplacer(sieges):
        s = sieges[radical]["2"]
        sieges[radical]["2"] = dataclasses.replace(s, ecrit=s.ecrit + (nom,))
    base = action_d_essai(radical, "2", plans_nuls(2), 0.02)

    def agir(vue):
        base(vue)
        vue.ecrire_pas(nom, valeur(vue.ouverture.t))
    return remplacer, {(radical, "2"): agir}


@pytest.mark.parametrize("radical, nom", [("menages", "C_plan"), ("investissement", "I_plan"),
                                          ("finances_publiques", "G_plan")])
@pytest.mark.parametrize("valeur", HORS_DOMAINE, ids=repr)
def test_plan_hors_domaine_refuse_pour_un_bloc_d_essai(radical, nom, valeur):
    """Écrivain bloc d'essai, par la vue : le refus nomme le pas, l'étape et le bloc écrivain
    (apposés par la vue) et le plan ; l'état d'ouverture reste intact."""
    remplacer, actions = _ecrire_un_plan(radical, nom, lambda t: valeur)
    o = ordonnanceur_d_essai(plans_nuls(1), remplacer=remplacer, actions=actions)
    e0 = etat_initial()
    avant = sauvegarder([e0])
    with pytest.raises(PlanHorsDomaine) as refus:
        executer_pas(e0, ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        0, "2", radical, nom)
    assert sauvegarder([e0]) == avant


def test_plan_nul_signe_admis_par_un_bloc_d_essai():
    """−0,0 au pas 0, 0 au pas 1 : deux pas déroulés, plans relevés au bit, sans écrêtage."""
    remplacer, actions = _ecrire_un_plan("menages", "C_plan", lambda t: (-0.0, 0.0)[t])
    o = ordonnanceur_d_essai(plans_nuls(2), remplacer=remplacer, actions=actions)
    releve = Enregistreur()
    trajectoire(o, etat_initial(), 2, releve)
    plans = [dict(e.variables_du_pas)["C_plan"] for e in releve.evenements
             if type(e) is FinDePas]
    assert [bits(x) for x in plans] == [bits(-0.0), bits(0.0)]


@pytest.mark.parametrize("famille", ["scenario", "leviers"])
@pytest.mark.parametrize("valeur", [float("nan"), float("inf"), -float("inf")])
def test_entrees_du_tour_non_finies_refusees(famille, valeur):
    """Constat 6 : une entrée du tour non finie est refusée, à l'appel direct comme au pas."""
    entrees = (EntreesDuTour(((("sigma_L", valeur),)), (("levier", 0.03),))
               if famille == "scenario" else EntreesDuTour((("sigma_L", 0.5),),
                                                         (("levier", valeur),)))
    with pytest.raises(RefusDuMoteur, match="non finie"):
        ordo._verifier_entrees(entrees, ENTREES_D_ESSAI, 0)
    ordo._verifier_entrees(_valeurs_des_entrees(0), ENTREES_D_ESSAI, 0)
    o = ordonnanceur_d_essai(plans_nuls(1), entrees=ENTREES_D_ESSAI)
    with pytest.raises(RefusDuMoteur, match="non finie") as refus:
        executer_pas(etat_initial(), entrees, o, ObservateurNul())
    assert refus.value.nom == ("sigma_L" if famille == "scenario" else "levier")


# Entrées de scénario sous un domaine déclaré (P138) : ς_L, part refusée dans [0 ; 1].
ENTREES_AVEC_PART_REFUSEE = DeclarationDesEntrees(("varsigma_L",), ())


@pytest.mark.parametrize("valeur", [0.0, -0.0, 0.5, 1.0])
def test_part_refusee_admise_dans_son_domaine(valeur):
    """P138 : ς_L dans [0 ; 1] (bornes comprises, −0,0 admis) passe la publication en phase 0,
    à l'appel direct comme au pas ; la valeur publiée est celle reçue, sans écrêtage."""
    entrees = EntreesDuTour((("varsigma_L", valeur),), ())
    ordo._verifier_entrees(entrees, ENTREES_AVEC_PART_REFUSEE, 0)
    o = ordonnanceur_d_essai(plans_nuls(1), entrees=ENTREES_AVEC_PART_REFUSEE)
    releve = Enregistreur()
    executer_pas(etat_initial(), entrees, o, releve)
    fin = next(e for e in releve.evenements if type(e) is FinDePas)
    assert dict(fin.variables_du_pas)["varsigma_L"] == valeur


@pytest.mark.parametrize("valeur", [math.nextafter(1.0, 2.0), -5e-324, -1.0, 2.0,
                                    float("nan"), float("inf"), -float("inf")])
def test_part_refusee_hors_domaine_refusee(valeur):
    """P138 (constat M1 d'`audit`) : ς_L hors de [0 ; 1], NaN et ±∞ compris, est refusée par le
    moteur à sa publication en phase 0, par `EntreeHorsDomaine` (dérivée de `RefusDuMoteur`),
    étape « 0 », bloc moteur, nom de l'entrée ; jamais écrêtée ; avant le refus générique de
    finitude."""
    entrees = EntreesDuTour((("varsigma_L", valeur),), ())
    with pytest.raises(EntreeHorsDomaine, match=r"0 ≤ ς_L ≤ 1") as refus:
        ordo._verifier_entrees(entrees, ENTREES_AVEC_PART_REFUSEE, 7)
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        7, "0", "moteur", "varsigma_L")
    o = ordonnanceur_d_essai(plans_nuls(1), entrees=ENTREES_AVEC_PART_REFUSEE)
    with pytest.raises(EntreeHorsDomaine):
        executer_pas(etat_initial(), entrees, o, ObservateurNul())


# ς_B, part non souscrite du reliquat (engagement 5 de #132 ; ADR 0013, annotation du 15/11/2026
# (J3-d2), point 3), sous le même domaine que ς_L.
ENTREES_AVEC_PART_NON_SOUSCRITE = DeclarationDesEntrees(("varsigma_B",), ())


@pytest.mark.parametrize("valeur", [0.0, -0.0, 0.5, 1.0])
def test_part_non_souscrite_admise_dans_son_domaine(valeur):
    """Engagement 5 : ς_B dans [0 ; 1] (bornes comprises, −0,0 admis) passe la publication en
    phase 0 ; la valeur publiée est celle reçue, sans écrêtage."""
    entrees = EntreesDuTour((("varsigma_B", valeur),), ())
    ordo._verifier_entrees(entrees, ENTREES_AVEC_PART_NON_SOUSCRITE, 0)
    o = ordonnanceur_d_essai(plans_nuls(1), entrees=ENTREES_AVEC_PART_NON_SOUSCRITE)
    releve = Enregistreur()
    executer_pas(etat_initial(), entrees, o, releve)
    fin = next(e for e in releve.evenements if type(e) is FinDePas)
    assert dict(fin.variables_du_pas)["varsigma_B"] == valeur


@pytest.mark.parametrize("valeur", [math.nextafter(1.0, 2.0), -5e-324, -1.0, 2.0,
                                    float("nan"), float("inf"), -float("inf")])
def test_part_non_souscrite_hors_domaine_refusee(valeur):
    """Engagement 5 (P138, P159) : ς_B hors de [0 ; 1], NaN et ±∞ compris, est refusée par le
    moteur en phase 0, par `EntreeHorsDomaine`, étape « 0 », bloc moteur, nom de l'entrée, avant
    le refus générique de finitude ; jamais écrêtée."""
    entrees = EntreesDuTour((("varsigma_B", valeur),), ())
    with pytest.raises(EntreeHorsDomaine, match=r"0 ≤ ς_B ≤ 1") as refus:
        ordo._verifier_entrees(entrees, ENTREES_AVEC_PART_NON_SOUSCRITE, 3)
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        3, "0", "moteur", "varsigma_B")
    o = ordonnanceur_d_essai(plans_nuls(1), entrees=ENTREES_AVEC_PART_NON_SOUSCRITE)
    with pytest.raises(EntreeHorsDomaine):
        executer_pas(etat_initial(), entrees, o, ObservateurNul())


def test_domaines_des_entrees_liste_fermee():
    """P138 : la liste des domaines des entrées est fermée et ne contient que ς_L et ς_B (avec le
    bloc 9, engagement 5 de #132) ; une entrée hors de la liste n'a que le contrôle générique."""
    assert set(ordo.DOMAINES_DES_ENTREES) == {"varsigma_L", "varsigma_B"}
    ordo._verifier_entrees(EntreesDuTour((("sigma_L", 7.5),), (("levier", 0.03),)),
                           ENTREES_D_ESSAI, 0)


def test_depassement_numerique_d_un_bloc_refuse_et_type():
    """P139 : une `OverflowError` levée dans une méthode d'étape d'un bloc (ici `math.exp`
    au-delà de 709) devient `DepassementNumerique`, dérivée de `RefusDuMoteur`, qui nomme le pas,
    l'étape et le bloc, l'exception d'origine chaînée."""
    def deborde(vue):
        math.exp(710.0)
    o = ordonnanceur_d_essai(plans_nuls(1), actions={("travail", "4"): deborde})
    with pytest.raises(DepassementNumerique) as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.t, refus.value.etape, refus.value.bloc) == (0, "4", "travail")
    assert type(refus.value.__cause__) is OverflowError


@pytest.mark.parametrize("radical, etape", [("travail", "4"), ("menages", "9")])
def test_division_par_zero_d_un_bloc_refusee_et_typee(radical, etape):
    """ADR 0016, point 10.1 (#158) : une `ZeroDivisionError` levée dans une méthode d'étape d'un
    bloc, phase 9 comprise, devient `DivisionParZero`, dérivée de `RefusDuMoteur` (et non de
    `DepassementNumerique`), qui nomme le pas, l'étape et le bloc, `nom = None`, l'exception
    d'origine chaînée ; l'état d'ouverture reste intact et aucun état t + 1 n'est relevé."""
    def divise(vue):
        return 1.0 / 0.0
    ouverture = etat_initial()
    temoin = dataclasses.replace(ouverture)
    o = ordonnanceur_d_essai(plans_nuls(1), actions=_remplacer_action(
        radical, etape, lambda vue, base: (base(vue), divise(vue))))
    releve = Enregistreur()
    with pytest.raises(DivisionParZero, match="division par zéro") as refus:
        executer_pas(ouverture, ENTREES_VIDES, o, releve)
    assert isinstance(refus.value, RefusDuMoteur)
    assert not isinstance(refus.value, DepassementNumerique)
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        0, etape, radical, None)
    assert type(refus.value.__cause__) is ZeroDivisionError
    assert ouverture == temoin
    assert not any(type(e) is FinDePas for e in releve.evenements)


def _lever(exception):
    def leve(vue):
        raise exception("essai")
    return leve


@pytest.mark.parametrize("action, exception", [
    (lambda vue: math.log(-1.0), ValueError),  # erreur de domaine de `math`
    (lambda vue: math.sqrt(-1.0), ValueError),
    (lambda vue: 1.0 + "x", TypeError),
    (_lever(KeyError), KeyError),
    (_lever(ArithmeticError), ArithmeticError),
    (_lever(FloatingPointError), FloatingPointError),
], ids=["log", "sqrt", "type", "cle", "arithmetique", "virgule_flottante"])
def test_traductions_du_moteur_liste_fermee_de_deux(action, exception):
    """ADR 0016, point 10.1 : `_appeler` ne traduit que `OverflowError` et `ZeroDivisionError` ;
    toute autre exception d'une méthode d'étape (erreur de domaine de `math`, type faux, clé
    absente, autre exception arithmétique) sort telle quelle, jamais en refus du moteur."""
    o = ordonnanceur_d_essai(plans_nuls(1), actions={("travail", "4"): action})
    with pytest.raises(exception) as sortie:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert type(sortie.value) is exception
    assert not isinstance(sortie.value, ArretMoteur)


def test_lecture_d_une_variable_non_ecrite_refusee():
    """B4 : une lecture d'un nom déclaré mais non encore écrit est refusée."""
    o = ordonnanceur_d_essai(plans_nuls(1), actions={("travail", "4"): lambda vue: None})
    with pytest.raises(RefusDuMoteur, match="avant son écriture"):
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())


@pytest.mark.parametrize("radical, etape, lire, ligne", [
    # Ligne close, de la colonne « Lisent » de la phase 7, mais non déclarée par le siège.
    ("finances_publiques", "7", lambda livre: livre.montant_execute_ligne("5"), "5"),
    ("finances_publiques", "7", lambda livre: livre.montant_execute("5", "menages"), "5"),
    # Ligne déclarée par le même bloc dans un autre siège (phase 7) : droits par siège.
    ("finances_publiques", "8b", lambda livre: livre.montant_execute_ligne("6"), "6"),
    # Ligne non close : la vue refuse avant le noyau.
    ("production", "4", lambda livre: livre.montant_execute_ligne("5"), "5"),
    ("menages", "9", lambda livre: livre.montant_execute("6", "menages"), "6"),
], ids=["ligne", "colonne", "autre_siege", "ligne_non_close", "phase_9"])
def test_montant_execute_non_declare_refuse_a_l_execution(radical, etape, lire, ligne):
    """#100 : la vue du grand livre ne rend le montant exécuté d'une ligne qu'au siège (bloc ×
    étape) qui en a déclaré la lecture ; sinon un refus qui nomme le bloc, l'étape et la
    ligne, jamais une valeur."""
    lus = []
    o = ordonnanceur_d_essai(plans_nuls(1), actions=_remplacer_action(
        radical, etape, lambda vue, base: (base(vue), lus.append(lire(vue.grand_livre)))))
    with pytest.raises(RefusDuMoteur, match="ligne non déclarée par le bloc") as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        0, etape, radical, ligne)
    assert lus == []


def test_montant_execute_ligne_hors_catalogue_refusee_par_le_noyau():
    """#100 : une ligne hors du catalogue n'est pas confondue avec une ligne non déclarée ;
    le refus reste celui du noyau, sans valeur rendue."""
    lus = []
    o = ordonnanceur_d_essai(plans_nuls(1), actions=_remplacer_action(
        "finances_publiques", "7",
        lambda vue, base: (base(vue), lus.append(vue.grand_livre.montant_execute_ligne("zz")))))
    with pytest.raises(RefusDeProposition, match="ligne inconnue du catalogue"):
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert lus == []


def test_montant_execute_declare_admis_a_l_execution():
    """#100 : une lecture déclarée reste admise et rend le montant exécuté relevé à la
    clôture de la phase de la ligne (ligne 6, lue en phase 7 par l'État qui la déclare)."""
    plans = tirer_plans(1)
    lus = []

    def lire(vue, base):
        base(vue)
        livre = vue.grand_livre
        lus.append((livre.montant_execute_ligne("6"), livre.montant_execute("6", "menages")))
    o = ordonnanceur_d_essai(plans, actions=_remplacer_action("finances_publiques", "7", lire))
    releve = Enregistreur()
    executer_pas(etat_initial(), ENTREES_VIDES, o, releve)
    cloture_6 = next(e for e in releve.evenements
                     if type(e) is ClotureDePhase and e.phase == "6")
    attendu = dict(cloture_6.montants)["6"]
    assert lus == [(sum(x for _, x in attendu), sum(x for _, x in attendu))]


@pytest.mark.parametrize("radical, etape, poste", [
    # Poste déclaré par le même bloc dans un autre siège (8 (b)) : droits par siège.
    ("finances_publiques", "7", "M_G"),
    # Siège qui déclare d'autres postes (M_G en 8 (b) ; Res et L_CB en 8 (c)).
    ("finances_publiques", "8b", "Res"),
    ("banque", "8c", "D_H"),
    # Siège sans lecture de position ; poste hors de `NOMS_POSTES`.
    ("production", "4", "K"),
    ("banque", "8c", "zz"),
], ids=["autre_siege", "autre_poste_8b", "autre_poste_8c", "sans_position", "poste_inconnu"])
def test_position_non_declaree_refusee_a_l_execution(radical, etape, poste):
    """#150, point 2 (P188 ; ADR 0013, annotation du 16/11/2026, point 5) : la vue du grand livre
    ne rend la position courante d'un poste qu'au siège (bloc × étape) qui en a déclaré la
    lecture ; sinon un `RefusDuMoteur` qui nomme le pas, l'étape, le bloc et le poste, jamais une
    valeur (bloc d'essai fabriqué, hors du contrôle statique H5)."""
    lus = []
    o = ordonnanceur_d_essai(plans_nuls(1), actions=_remplacer_action(
        radical, etape, lambda vue, base: (base(vue), lus.append(vue.grand_livre.position(poste)))))
    with pytest.raises(RefusDuMoteur, match="position d'un poste non déclarée") as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        0, etape, radical, poste)
    assert lus == []


def test_position_declaree_admise_a_l_execution():
    """#150, point 2 : une lecture de position déclarée reste admise (M_G en 8 (b) par l'État ;
    Res et L_CB en 8 (c) par la banque, lus par l'action d'essai elle-même) et rend la position
    courante du noyau ; la lecture de l'ouverture du grand livre n'est pas filtrée."""
    lus = []

    def lire(vue, base):
        base(vue)
        livre = vue.grand_livre
        lus.append((livre.position("M_G"), livre.ouverture("Res")))
    o = ordonnanceur_d_essai(tirer_plans(1), actions=_remplacer_action(
        "finances_publiques", "8b", lire))
    executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert len(lus) == 1 and all(type(x) is float for x in lus[0])
    assert lus[0][1] == etat_initial().Res


def test_lectures_de_position_des_blocs_reels_liste_fermee():
    """#150, point 2 (P188) : liste fermée des lectures de position déclarées par les blocs réels
    de `src/nations/blocs/` : (banque, 8 (c), Res) et (finances_publiques, 8 (b), M_G)."""
    lectures = set()
    for radical in RADICAUX_DES_BLOCS:
        module = importlib.import_module(f"nations.blocs.{radical}")
        classes = [c for _, c in inspect.getmembers(module, inspect.isclass)
                   if c.__module__ == module.__name__ and "declaration" in vars(c)]
        assert [(type(c.declaration), c.declaration.radical) for c in classes] == [
            (DeclarationDeBloc, radical)]
        lectures |= {(radical, siege.etape, lu.nom) for siege in classes[0].declaration.sieges
                     for lu in siege.lit
                     if lu.source == GRAND_LIVRE and lu.nom in cat.NOMS_POSTES}
    assert lectures == {("banque", "8c", "Res"), ("finances_publiques", "8b", "M_G")}


def test_indice_des_prix_non_ecrit_refuse():
    o = ordonnanceur_d_essai(plans_nuls(1), actions={
        ("prix", "5"): lambda vue: None,
        ("production", "5"): lambda vue: vue.proposer("4", {"Delta_IN": 0.0})})
    with pytest.raises(RefusDuMoteur, match="avant son écriture") as refus:
        executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    assert refus.value.nom == INDICE_DES_PRIX


# --------------------------------------------------------------------------
# Entrées du tour (B5, G4)
# --------------------------------------------------------------------------


def _avec_entrees(sieges):
    s = sieges["banque"]["6"]
    sieges["banque"]["6"] = dataclasses.replace(s, lit=s.lit + (Lecture("0", "sigma_L"),))
    s = sieges["banque_centrale"]["1"]
    sieges["banque_centrale"]["1"] = dataclasses.replace(s, lit=s.lit + (Lecture("1", "levier"),))


def test_entrees_du_tour_lues_par_les_blocs():
    """Entrée de scénario en phase 0, levier en phase 1, lus par les blocs qui les déclarent."""
    lus = []

    def lire_sigma(vue):
        lus.append(("sigma_L", vue.lire("sigma_L")))
        action_d_essai("banque", "6", plans_nuls(1), 0.02)(vue)

    def lire_levier(vue):
        lus.append(("levier", vue.lire("levier")))
        action_d_essai("banque_centrale", "1", plans_nuls(1), 0.02)(vue)

    o = ordonnanceur_d_essai(plans_nuls(1), remplacer=_avec_entrees,
                             actions={("banque", "6"): lire_sigma,
                                      ("banque_centrale", "1"): lire_levier},
                             entrees=DeclarationDesEntrees(("sigma_L",), ("levier",)))
    executer_pas(etat_initial(), EntreesDuTour((("sigma_L", 0.5),), (("levier", 0.03),)), o,
                 ObservateurNul())
    assert lus == [("levier", 0.03), ("sigma_L", 0.5)]
    for entrees in (ENTREES_VIDES, EntreesDuTour((("sigma_L", 0.5),), (("autre", 0.03),)),
                    EntreesDuTour((("sigma_L", 1),), (("levier", 0.03),)), {}):
        with pytest.raises(RefusDuMoteur, match="entrée"):
            executer_pas(etat_initial(), entrees, o, ObservateurNul())


def test_levier_lu_par_un_bloc_du_premier_groupe_refuse():
    """Le levier est écrit par le moteur au premier groupe de la phase 1 : lisible après lui."""
    def remplacer(sieges):
        s = sieges["menages"]["2"]
        sieges["menages"]["2"] = dataclasses.replace(s, lit=s.lit + (Lecture("0", "levier"),))
    with pytest.raises(DefautDeDeclaration, match="déclarée en phase 0"):
        ordonnanceur_d_essai(plans_nuls(1), remplacer=remplacer,
                             entrees=DeclarationDesEntrees((), ("levier",)))


# --------------------------------------------------------------------------
# C1, C2 : variables d'état d'un bloc (schéma d'essai)
# --------------------------------------------------------------------------


@pytest.fixture
def schema_avec_variables_de_bloc(monkeypatch):
    """Schéma d'essai : deux variables de bloc, l'une écrite en phase 1, l'autre en phase 9.

    Elles s'ajoutent aux variables des blocs réels (ADR 0012, C1) : le test
    étend le schéma le temps du test, sans toucher `etat/`.
    """
    base = etat_initial()
    ajout = (
        VariableEtat("pi_cible", "banque_centrale", "1", "par an, taux de croissance", float, 1,
                     "cible déclarée", Invariance.SANS_DIMENSION),
        VariableEtat("revenu", "menages", "9", "u.m.", float, 1, "essai", Invariance.NOMINAL),
    )
    variables = schema.VARIABLES + ajout
    etat_pays = dataclasses.make_dataclass(
        "EtatPays", [(f.name, f.type) for f in dataclasses.fields(schema.EtatPays)]
        + [(v.nom, float) for v in ajout], frozen=True, slots=True)
    monkeypatch.setattr(schema, "VARIABLES", variables)
    monkeypatch.setattr(schema, "VARIABLE", {v.nom: v for v in variables})
    monkeypatch.setattr(schema, "EtatPays", etat_pays)
    monkeypatch.setattr(schema, "CHAMPS", tuple(f.name for f in dataclasses.fields(etat_pays)))
    return etat_pays(**{f.name: getattr(base, f.name) for f in dataclasses.fields(EtatPays)},
                     pi_cible=0.02, revenu=0.0)


def _sieges_d_etat(sieges):
    s = sieges["banque_centrale"]["1"]
    sieges["banque_centrale"]["1"] = dataclasses.replace(s, etat=s.etat + ("pi_cible",))
    s = sieges["menages"]["9"]
    sieges["menages"]["9"] = dataclasses.replace(s, etat=s.etat + ("revenu",))
    s = sieges["finances_publiques"]["7"]
    sieges["finances_publiques"]["7"] = dataclasses.replace(
        s, lit=s.lit + (Lecture("1", "pi_cible_suivant"),))


def _actions_d_etat(lus, doubler=False, oublier=False):
    def cible(vue):
        action_d_essai("banque_centrale", "1", plans_nuls(1), 0.02)(vue)
        vue.ecrire_etat("pi_cible", vue.ouverture.pi_cible)
        if doubler:
            vue.ecrire_etat("pi_cible", 0.0)

    def revenu(vue):
        # YD_{t−1} (schéma v4) reconduite, comme par le bloc d'essai de ce module.
        vue.ecrire_etat("YD_m1", vue.ouverture.YD_m1)
        if not oublier:
            vue.ecrire_etat("revenu", vue.grand_livre.montant_execute_ligne("5"))

    def tresor(vue):
        lus.append(vue.lire("pi_cible_suivant"))
        action_d_essai("finances_publiques", "7", plans_nuls(1), 0.02)(vue)

    return {("banque_centrale", "1"): cible, ("menages", "9"): revenu,
            ("finances_publiques", "7"): tresor}


def test_variable_d_etat_ecrite_une_fois_et_assemblee(schema_avec_variables_de_bloc):
    """C2 : écrite par son propriétaire, lue sous son nom daté, assemblée dans l'état t + 1 et
    relevée dans la fin du pas sous `<nom>_suivant`, à sa place d'inscription."""
    lus = []
    plans = tirer_plans(1)
    o = ordonnanceur_d_essai(plans, remplacer=_sieges_d_etat, actions=_actions_d_etat(lus))
    assert o.variables_des_blocs == tuple(VARIABLES_DES_BLOCS) + ("pi_cible", "revenu")
    releve = Enregistreur()
    suivant = executer_pas(schema_avec_variables_de_bloc, ENTREES_VIDES, o, releve)
    assert lus == [0.02]
    assert suivant.pi_cible == 0.02
    assert suivant.revenu == plans[0]["5"]["WB"]
    fin = releve.evenements[-1]
    assert [n for n, _ in fin.variables_du_pas if n[:-len("_suivant")] not in VARIABLES_DES_BLOCS
            ] == ["i_CB", "pi_cible_suivant", "revenu_suivant", "P", "y", "W", "N"]
    assert dict(fin.variables_du_pas)["revenu_suivant"] == plans[0]["5"]["WB"]


@pytest.mark.parametrize("valeur", [1, True, (0.02,)])
def test_variable_d_etat_de_mauvais_type_refusee(schema_avec_variables_de_bloc, valeur):
    """C2 : la vue refuse une valeur du pas suivant qui n'a pas le type déclaré au schéma,
    même de type de base pour l'espace du pas (`int`, `bool`, n-uplet de `float`)."""
    def cible(vue):
        action_d_essai("banque_centrale", "1", plans_nuls(1), 0.02)(vue)
        vue.ecrire_etat("pi_cible", valeur)
    actions = {**_actions_d_etat([]), ("banque_centrale", "1"): cible}
    o = ordonnanceur_d_essai(plans_nuls(1), remplacer=_sieges_d_etat, actions=actions)
    with pytest.raises(RefusDuMoteur, match="float attendu") as refus:
        executer_pas(schema_avec_variables_de_bloc, ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.etape, refus.value.bloc, refus.value.nom) == (
        "1", "banque_centrale", "pi_cible")


def test_variable_d_etat_non_finie_refusee_sans_rien_enregistrer(schema_avec_variables_de_bloc):
    """Un refus de `ecrire_etat` (valeur non finie) laisse tout inchangé : une écriture
    légitime qui suit passe, et l'état t + 1 porte sa valeur (validation avant
    enregistrement)."""
    motifs = []

    def cible(vue):
        action_d_essai("banque_centrale", "1", plans_nuls(1), 0.02)(vue)
        with pytest.raises(RefusDuMoteur, match="non finie") as refus:
            vue.ecrire_etat("pi_cible", float("nan"))
        motifs.append(refus.value.nom)
        vue.ecrire_etat("pi_cible", 0.03)
    actions = {**_actions_d_etat([]), ("banque_centrale", "1"): cible}
    o = ordonnanceur_d_essai(plans_nuls(1), remplacer=_sieges_d_etat, actions=actions)
    suivant = executer_pas(schema_avec_variables_de_bloc, ENTREES_VIDES, o, ObservateurNul())
    assert motifs == ["pi_cible_suivant"]
    assert suivant.pi_cible == 0.03


@pytest.mark.parametrize("radical, etape, nom, valeur, condition", [
    ("banque_centrale", "1", "pi_e", -1.5, "1 + π^e > 0"),
    ("banque_centrale", "1", "pi_etoile", -1.0, "1 + π* > 0"),
    ("travail", "4", "U", 1.2, "0 ≤ U ≤ 1"),
    ("production", "5", "IN_vol", -1.0, "IN^vol ≥ 0"),
])
def test_variable_d_etat_hors_domaine_refusee_a_l_ecriture(radical, etape, nom, valeur,
                                                           condition):
    """`ecrire_etat` refuse une valeur finie hors du domaine de la variable (fonction de domaine
    du schéma, `defaut_de_domaine`) par un `RefusDuMoteur` qui porte t, étape, bloc et nom,
    sans rien enregistrer : la reconduction qui suit passe, et l'état t + 1 est celui d'un pas
    sans écriture fautive."""
    refus = []
    base = action_d_essai(radical, etape, plans_nuls(1), 0.02)

    def fautif(vue):
        with pytest.raises(RefusDuMoteur, match="hors du domaine") as r:
            vue.ecrire_etat(nom, valeur)
        refus.append(r.value)
        base(vue)
    o = ordonnanceur_d_essai(plans_nuls(1), actions={(radical, etape): fautif})
    suivant = executer_pas(etat_initial(), ENTREES_VIDES, o, ObservateurNul())
    temoin = executer_pas(etat_initial(), ENTREES_VIDES, ordonnanceur_d_essai(plans_nuls(1)),
                          ObservateurNul())
    r, = refus
    assert (r.t, r.etape, r.bloc, r.nom) == (0, etape, radical, nom)
    assert condition in str(r) and repr(valeur) in str(r)
    assert suivant == temoin


@pytest.mark.parametrize("doubler, oublier, motif", [
    (True, False, "seconde écriture d'une variable d'état"),
    (False, True, "non écrite par son propriétaire"),
])
def test_variable_d_etat_ecriture_unique(schema_avec_variables_de_bloc, doubler, oublier, motif):
    """ADR 0009, test (1) : seconde écriture refusée ; variable non écrite, arrêt en phase 9."""
    o = ordonnanceur_d_essai(plans_nuls(1), remplacer=_sieges_d_etat,
                             actions=_actions_d_etat([], doubler, oublier))
    with pytest.raises(RefusDuMoteur, match=motif):
        executer_pas(schema_avec_variables_de_bloc, ENTREES_VIDES, o,
                     ObservateurNul())


@pytest.mark.parametrize("cas, remplacer, motif", [
    ("sans propriétaire qui l'écrive", lambda s: None, "sans propriétaire"),
    ("hors de sa phase", lambda s: (_sieges_d_etat(s), s["menages"].__setitem__(
        "9", siege("9")), s["menages"].__setitem__("5", dataclasses.replace(
            s["menages"]["5"], etat=("revenu",)))), "hors de sa phase"),
    ("deux propriétaires", lambda s: (_sieges_d_etat(s), s["menages"].__setitem__(
        "5", dataclasses.replace(s["menages"]["5"], etat=("revenu",)))), "hors de sa phase"),
    # Le siège 9 de l'investissement garde T_F_m1 (schéma v4, #67), qu'il écrit.
    ("lue dans le même groupe en phase 9", lambda s: (_sieges_d_etat(s), s[
        "investissement"].__setitem__("9", siege("9", lit=(Lecture("9", "revenu_suivant"),),
                                                 etat=("T_F_m1",)))),
     "triangularité"),
    ("écrite deux fois par son propriétaire", lambda s: (_sieges_d_etat(s), s[
        "menages"].__setitem__("9", siege("9", etat=("revenu", "revenu")))), "deux fois"),
])
def test_variable_d_etat_declarations_refusees(schema_avec_variables_de_bloc, cas, remplacer,
                                               motif):
    """C1, B3 : propriétaire unique, dans sa phase d'écriture ; phase 9 sans lecture mutuelle."""
    with pytest.raises(DefautDeDeclaration, match=motif):
        ordonnanceur_d_essai(plans_nuls(1), remplacer=remplacer)


# --------------------------------------------------------------------------
# Registre sur une trajectoire (C97-1, C97-2)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("pi_barre", [0.0, 0.02, 0.10])
def test_registre_stationnaire_a_chaque_ouverture(pi_barre):
    """C97-1 : P_{t−u}/P_{t−1} = (1 + π̄)^{−(u−1)/n_a}, u = 1 … 13, et glissement = π̄, à 1e−12.

    Le bloc prix d'essai écrit P_t = P_{t−1} (1 + π̄)^{1/n_a} en phase 5, depuis
    un registre initial stationnaire ; contrôle à chaque ouverture, 720 pas.
    """
    o = ordonnanceur_d_essai(plans_nuls(720), pi_barre=pi_barre)
    attendus = [(1.0 + pi_barre) ** (-(u - 1) / N_A) for u in range(1, N_A + 2)]
    etat = etat_initial(pi_barre)
    pire = 0.0
    for _ in range(720):
        etat = executer_pas(etat, ENTREES_VIDES, o, ObservateurNul())
        r = etat.registre_prix
        for u in range(1, N_A + 2):
            pire = max(pire, abs(r[u - 1] / r[0] / attendus[u - 1] - 1.0))
        glissement = r[0] / r[N_A] - 1.0
        pire = max(pire, abs((1.0 + glissement) / (1.0 + pi_barre) - 1.0))
    assert etat.t == 720
    assert pire <= 1e-12


def test_avance_du_registre_bit_a_bit():
    """C97-2 : registre d'ouverture de t + 1 = (P_t, P_{t−1}, …, P_{t−12}), une copie bit à bit."""
    facteur = facteur_par_pas(TauxDeCroissance(0.02))
    o = ordonnanceur_d_essai(plans_nuls(30))
    etat = etat_initial()
    for _ in range(30):
        suivant = executer_pas(etat, ENTREES_VIDES, o, ObservateurNul())
        p_t = etat.registre_prix[0] * facteur
        assert [bits(x) for x in suivant.registre_prix] == (
            [bits(p_t)] + [bits(x) for x in etat.registre_prix[:12]])
        etat = suivant


# --------------------------------------------------------------------------
# Permutation des blocs d'un groupe (C97-4 ; ADR 0011, l. 74)
# --------------------------------------------------------------------------


GROUPES_A_VIRGULE = [(e.identifiant, g) for e in ETAPES for g in e.groupes
                     if len(g) > 1 and not {MOTEUR, NOYAU} & set(g)]


def test_cellules_a_virgule():
    """Toutes les cellules à virgule de tab:phases : phases 1, 2, 5, 6, 8 (b) et 9."""
    assert [e for e, _ in GROUPES_A_VIRGULE] == ["1", "2", "5", "6", "8b", "9"]


@pytest.mark.parametrize("etape, groupe", GROUPES_A_VIRGULE, ids=[e for e, _ in GROUPES_A_VIRGULE])
def test_permutation_d_un_groupe_bit_a_bit(monkeypatch, etape, groupe):
    """C97-4 : toute permutation de l'appel des blocs d'un groupe laisse les clôtures et l'état
    t + 1 identiques bit à bit, sur 4 pas dont des lignes 16 négatives et positives."""
    plans = tirer_plans(4, amplitude=3.0)
    assert {plans[t]["16"]["Pi_CB"] < 0.0 for t in range(4)} == {True, False}
    reference = Enregistreur()
    trajectoire(ordonnanceur_d_essai(plans), etat_initial(), 4, reference)
    canonique = ordo._ordre_du_groupe
    for permutation in itertools.permutations(groupe):
        def ordre(g, permutation=permutation):
            return permutation if set(g) == set(groupe) else canonique(g)
        monkeypatch.setattr(ordo, "_ordre_du_groupe", ordre)
        o = ordonnanceur_d_essai(plans)
        appels = dict(o.etapes)[etape] if etape != "9" else o.appels_de_la_phase_9
        assert tuple(d.radical for d, _ in appels if d.radical in groupe) == permutation
        releve = Enregistreur()
        trajectoire(o, etat_initial(), 4, releve)
        assert empreinte(releve.evenements) == empreinte(reference.evenements)


# --------------------------------------------------------------------------
# Glissement hors domaine (P92 ; ADR 0013, annotation du 14/11/2026, point 4 ; #91)
# --------------------------------------------------------------------------


def _registre_de_rapport(rapport):
    """Registre de n_a + 1 niveaux, P_{t−1}/P_{t−1−n_a} = `rapport` (niveaux finis > 0)."""
    return (rapport,) + (1.0,) * N_A


def _pas_avec_glissement(rapport, lus):
    """Un pas du monde d'essai où le bloc 8 lit d'abord `vue.glissement()` en phase 1."""
    base = action_d_essai("banque_centrale", "1", plans_nuls(1), 0.02)

    def lecteur(vue):
        lus.append(vue.glissement())
        base(vue)
    o = ordonnanceur_d_essai(plans_nuls(1), actions={("banque_centrale", "1"): lecteur})
    etat = dataclasses.replace(etat_initial(), registre_prix=_registre_de_rapport(rapport))
    return executer_pas(etat, ENTREES_VIDES, o, ObservateurNul())


@pytest.mark.parametrize("rapport", [2.0**-54, 2.0**-60, 1e-300, 5e-324])
def test_glissement_hors_domaine_refuse_par_la_vue(rapport):
    """Point de forme 1 du mainteneur (14/11/2026) ; P92 : un rapport des prix au plus 2^−54
    donne `registre.glissement` = −1 exactement (fonction pure, inchangée) ; `Vue.glissement()`
    le refuse par un `RefusDuMoteur` qui nomme le pas, l'étape, le bloc et la valeur, −1
    exactement compris, sans écrêtage, et le pas s'arrête."""
    assert registre.glissement(_registre_de_rapport(rapport)) == -1.0
    lus = []
    with pytest.raises(RefusDuMoteur, match="hors du domaine 1 \\+ π") as refus:
        _pas_avec_glissement(rapport, lus)
    r = refus.value
    assert (r.t, r.etape, r.bloc, r.nom) == (0, "1", "banque_centrale", "glissement")
    assert "-1.0" in str(r) and lus == []


@pytest.mark.parametrize("rapport", [2.0**-53, 2.0**-52, 1e-15, 0.5, 1.0, 1e300])
def test_glissement_dans_le_domaine_rendu_au_bit(rapport):
    """Dans le domaine (1 + π_{t−1} > 0 tel que calculé), la vue rend le glissement du registre
    au bit, et le pas se déroule."""
    attendu = registre.glissement(_registre_de_rapport(rapport))
    assert 1.0 + attendu > 0.0
    lus = []
    _pas_avec_glissement(rapport, lus)
    assert [x.hex() for x in lus] == [attendu.hex()]


def test_glissement_non_fini_refuse_par_la_vue():
    """Réserve (b) de `monnaie` (reprise du rang 4 de #91) : deux niveaux finis > 0 du registre
    dont le rapport déborde (1e300/1e−300) donnent un glissement +inf, que la vue refuse comme
    hors domaine (finitude), sans le rendre au bloc."""
    registre_prix = (1e300,) + (1.0,) * (N_A - 1) + (1e-300,)
    assert registre.glissement(registre_prix) == float("inf")
    lus = []
    base = action_d_essai("banque_centrale", "1", plans_nuls(1), 0.02)

    def lecteur(vue):
        lus.append(vue.glissement())
        base(vue)
    o = ordonnanceur_d_essai(plans_nuls(1), actions={("banque_centrale", "1"): lecteur})
    etat = dataclasses.replace(etat_initial(), registre_prix=registre_prix)
    with pytest.raises(RefusDuMoteur, match="fini") as refus:
        executer_pas(etat, ENTREES_VIDES, o, ObservateurNul())
    assert (refus.value.etape, refus.value.bloc, refus.value.nom) == (
        "1", "banque_centrale", "glissement")
    assert "inf" in str(refus.value) and lus == []


def test_fabrique_de_fin_de_pas_du_moteur_hors_des_invariants():
    """R1 (#157) : la garde de fin de pas de `tests/invariants/conftest.py` (fabrique
    `_fin_de_pas_controlee`, portée module) ne déborde pas sur les tests unitaires, même lancés
    dans la même session pytest après les tests d'invariants (`uv run pytest`) : le moteur
    construit ici la `FinDePas` réelle."""
    assert ordo.FinDePas is FinDePas

"""Socle complet : blocs 2 à 9 réels, aucun bloc d'essai (#132, rang 3 de J3-d2).

**Banc** (critère « Branche » de la feuille de route, § 1 ; ADR 0013, annotation du 15/11/2026
(J3-d2), point 6) : `assemblage.blocs_du_socle_complet()`, tables alignées sur le sentier du script
(`socle.parametres_du_sentier`, θ_G résolu compris), n_a = 12, **ν_G = 1,15 passé explicitement**
au script (défaut ν_G = 1, hors domaine), π* ∈ {0 ; 2 % ; 10 %}, état initial résolu par
`nations.scenarios.initial.etat_initial` aux tables du sentier (`socle.etat_initial`, #175).
Étiquette : `ETIQUETTE`.
Les chocs sont injectés **par composition dans `tests/`** (F1) : une sous-classe du bloc 9 réel
dont les méthodes d'étape lisent une table modifiée (`bloc_9_compose`), des entrées de scénario
(ς_B), un état initial modifié (r̂*, D_H) ; jamais par un drapeau dans `src/`.

**Critères, écrits avant l'essai (§ 1, précisions du rang 1a, P156 à P164), non déplacés** :
- **Branche** : 720 pas sans choc, max_t |x_t/x̄_t − 1| ≤ 1e−9 pour la liste de P94 étendue aux
  blocs 5 et 6 (J3-d1) et au bloc 9 (F4, P161 : G^plan, G, T_H, T^cou, T_F, Tr, lignes 11b et
  11c, M^G, M^G*, Em, ΔB^prim_Bk, ΔB^prim_CB, B, B_Bk/B, dette consolidée/(n_a PIB), Y^HS) ;
  nullités calculées (`socle.est_nulle`), **au bit** pour celles de F3 (T_F, T_{F,t−1}, T^e_F,
  Tr, ligne 6, B_H, 11a, 19a-ménages, ΔB^prim_CB, B_CB, 11c, E^CB, parts de E13), à 1e−12 S^G
  pour T^cou, à 1e−12 S^CB pour Res (test de signe) ; plafond de E1 inactif (G^plan = plan non
  plafonné) ; hors seuil sans erreur de code : condition d'arrêt de la branche ;
- **état stationnaire** (F2) : au pas 0 du moteur, grandeurs du bloc 9 égales à `un_pas` du
  script à 1e−10 relatif ;
- **un seul calcul du besoin d'émission par pas** (test de décompte) ;
- **caisse** (critère 11, P158), **parts non payées** (critère 12, F9, P157), **placement raté**
  (P90), **bornes** (critère 16), **couverture** sur le moteur (F6, F7), **C59** (P156, P160),
  **reprise** (critère 2) : seuils au docstring de chaque test ;
- **endettement, dépôts** de la fiche 6 sous ϖ_L + 2 points (#139, critère de #169 ; P324,
  P330) : seuil au docstring du test ;
- **bornes (c)** de la fiche 6 sous le refus de la moitié du crédit aux tours 1 à 12 (#140,
  P150) : critère au docstring du test ;
- **#131, point 2** (mesure, constat sans verdict du modèle ; protocole de `monnaie` écrit avant
  l'essai, `17c26c2`) : arrivée du taux neutre et du niveau des prix sous la forme (L) de BC2,
  bloc 8 réel depuis P415 ; seuls les contrôles de validité K1 à K4 sont assertés, la
  classification (F), (C) ou (I) est publiée. La forme arithmétique historique (A), composée par
  sous-classe du bloc 8 (`bloc_8_compose`, fidélité soumise ici à K2), et son terme de Jensen sont
  mesurés hors des batteries par `outils/forme_arithmetique_131.py` (#288), qui appelle les
  fonctions de ce module.

Réaffirmés avec le bloc 9 réel (P162) : « Délais » des fiches 5 et 6, signe et date exacts sur la
chaîne E3, E6, E5 → H6, F3.

Publiés sans verdict (lignes (b)) : marge de caisse (h_max), retour après −5 % à n_a = 52 (appel
direct, critère 11), θ_H aux deux sens (C52), racine dominante et temps de doublement sous φ = 0
(C62 : choc de 1 %, F11, et régime linéaire, décision du mainteneur du 15/11/2026 ; racine
identifiée sur le moteur, maquette en regard, #166 ; écart d'homogénéité E à ε/10 et marque
« hors régime linéaire » si E > 1e−3, #147, P430), marge de
`sec:finances_publiques-caisse`, et, remesurés à la table T1 (#171) : nombre de tours de
rationnement au retour d'une baisse de 5 % sous une encaisse visée à ν_G = 1 (n°1, P274, bloc 9
dérivé dans `tests/`), premier pas d'un écart d'un point du taux directeur sous φ = 0 (n°4),
P_36 d'une hausse de taux d'un point aux tours 1 à 12 sous φ ∈ {0 ; 1} (n°6, P275).
Aucune mesure ici ne vaut résultat final (J3-e).
"""

import dataclasses
import math
import sys
from typing import NamedTuple

import numpy as np
import pytest

from nations.assemblage import socle as assemblage
from nations.blocs import banque_centrale as bloc_8
from nations.blocs import finances_publiques as bloc_9
from nations.blocs import investissement as bloc_6
from nations.blocs import menages as bloc_5
from nations.blocs.banque_centrale import BanqueCentrale, taux_indique_par_la_regle
from nations.blocs.finances_publiques import FinancesPubliques
from nations.etat import prix, schema
from nations.etat.sauvegarde import charger, sauvegarder
from nations.etat.variables import Invariance
from nations.moteur import calendrier, registre
from nations.moteur import ordonnanceur as ordo
from nations.moteur.conversions import TauxDeFlux, par_pas
from nations.moteur.diagnostics import ArretMoteur, RefusDuMoteur
from nations.moteur.parametres import varier
from nations.moteur.parametres.cadre import CADRE, PAS_PAR_AN
from nations.moteur.phases import PHASES
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.noyau.diagnostics import ArretNoyau, DefautComptable
from nations.noyau.grand_livre import ClotureDePhase, FluxPropose, ouvrir_pas
from nations.observation.observateur import FinDePas, ObservateurNul
from nations.scenarios import initial as initial_du_scenario

N_A = PAS_PAR_AN.valeur
NB_PAS = 720
EPS = CADRE.tolerance_identite_pas
ETIQUETTE = "socle complet : blocs 2 à 9 réels, aucun bloc d'essai ; ν_G = 1,15"
# Seuils écrits avant l'essai (§ 1 ; P156 à P164).
SEUIL_RELATIF = 1e-9
SEUIL_NUL = 1e-12
SEUIL_SCRIPT = 1e-10
SEUIL_FLUX = 1e-12
SEUIL_C59_TRAJECTOIRE = 1e-10
TOURS_DU_CHOC = 12
DELAI_DE_DESACTIVATION = 12
# Caisse (P158) : hausses au-delà de la marge, par π̄.
AU_DELA_DE_LA_MARGE = {0.0: 1.25, 0.02: 1.25, 0.10: 1.60}


# --------------------------------------------------------------------------
# Banc
# --------------------------------------------------------------------------


class Releve:
    """Observateur : par pas, montant exécuté de chaque ligne (clé = ligne) et ses termes (clé
    `<ligne>:termes`), les contreparties 17, 20 et 22 cumulées sur les clôtures du pas, variables
    du pas, grandeurs d'ouverture et état t + 1."""

    def __init__(self):
        self.pas = []
        self._montants = {}

    def relever(self, e):
        if type(e) is ClotureDePhase:
            for ligne, termes in e.montants:
                if cat.LIGNE[ligne].contrepartie:
                    # Contreparties de règlement (17, 20, 22) : exécutées à chaque clôture,
                    # cumulées sur le pas.
                    self._montants[ligne] = (self._montants.get(ligne, 0.0)
                                             + sum(x for _, x in termes))
                    continue
                self._montants[ligne] = sum(x for _, x in termes)
                self._montants[f"{ligne}:termes"] = dict(termes)
        elif type(e) is FinDePas:
            self.pas.append({**self._montants, "t": e.t, "variables": dict(e.variables_du_pas),
                             "grandeurs": dict(e.grandeurs_ouverture), "etat": e.etat})
            self._montants = {}


class ReleveParPhase(Releve):
    """`Releve`, plus, par pas, les montants exécutés de chaque clôture dans l'ordre des phases
    (critère 12 : postes après chaque phase)."""

    def __init__(self):
        super().__init__()
        self.clotures = []
        self._clotures_du_pas = []

    def relever(self, e):
        if type(e) is ClotureDePhase:
            self._clotures_du_pas.append((e.phase, e.montants))
        elif type(e) is FinDePas:
            self.clotures.append(self._clotures_du_pas)
            self._clotures_du_pas = []
        super().relever(e)


class _VueAvecParametres:
    """Vue d'un bloc dont les paramètres sont remplacés (composition d'essai, F1) ; tout le reste
    est la vue du moteur."""

    __slots__ = ("_vue", "parametres")

    def __init__(self, vue, parametres):
        self._vue = vue
        self.parametres = parametres

    def __getattr__(self, nom):
        return getattr(self._vue, nom)


def bloc_9_compose(modifier):
    """Bloc 9 réel dont chaque méthode d'étape lit la table `finances_publiques` rendue par
    `modifier(t, table)` (t : pas d'ouverture) ; sous-classe sans attribut d'instance, même
    déclaration (composition dans `tests/`, jamais un drapeau dans `src/`, F1)."""
    espace = {"__slots__": ()}
    for siege in FinancesPubliques.declaration.sieges:
        nom = f"phase_{siege.etape}"

        def methode(self, vue, _methode=getattr(FinancesPubliques, nom)):
            p = vue.parametres
            table = modifier(vue.ouverture.t, p.finances_publiques)
            if table is not p.finances_publiques:
                vue = _VueAvecParametres(vue, dataclasses.replace(p, finances_publiques=table))
            _methode(self, vue)
        espace[nom] = methode
    return type("FinancesPubliquesComposee", (FinancesPubliques,), espace)()


def blocs(socle, bloc_9=None, bloc_6=None, base=None):
    """Blocs du socle complet, dans leur ordre ; `bloc_9` et `bloc_6`, s'ils sont donnés,
    remplacent ceux des finances publiques et de l'investissement. `base` : les huit blocs de
    départ, ceux d'une variante composée hors d'ici (`outils/lecture_inflation.py`) ; les blocs
    réels par défaut. `socle` n'est plus lu : `outils/empreintes_des_bancs.py` appelle cette
    fonction aussi dans des arbres où il l'est."""
    base = assemblage.blocs_du_socle_complet() if base is None else base
    substituts = {"finances_publiques": bloc_9, "investissement": bloc_6}
    substituts = {radical: b for radical, b in substituts.items() if b is not None}
    return tuple(substituts.get(b.declaration.radical, b) for b in base)


def assembler(socle, sentier, bloc_9=None, parametres=None, bloc_6=None, desaccord=(),
              etat_resolu=True, base=None):
    """Ordonnanceur du socle complet. Les tables `parametres` passent par la garde du banc
    (`socle.parametres_du_sentier`, #327), `desaccord` nommant les champs qui s'écartent exprès du
    sentier ; `etat_resolu` faux : l'état d'ouverture n'est pas celui du sentier, la garde est sans
    objet. `base` : comme `blocs`."""
    if parametres is None:
        tables = socle.parametres_du_sentier(sentier)
    elif etat_resolu:
        tables = socle.parametres_du_sentier(sentier, parametres, desaccord)
    else:
        assert not desaccord, "dérogation sans objet : état d'ouverture donné par l'appelant"
        tables = parametres
    return ordo.assembler(PHASES, blocs(socle, bloc_9, bloc_6, base), tables,
                          assemblage.ENTREES_DU_SOCLE)


def derouler(socle, sentier, nb_pas, *, bloc_9=None, bloc_6=None, initial=None, parametres=None,
             varsigma_B=None, varsigma_L=None, observateur=None, desaccord=(), base=None):
    """`nb_pas` pas du socle complet, `bloc_9` et `bloc_6` substitués s'ils sont donnés
    (`blocs`) ; `varsigma_B` : t → ς_{B,t} (placement raté), `varsigma_L` :
    t → ς_{L,t} (refus de crédit, C31), t pas d'ouverture, nuls sinon. Sans `initial`, l'état est
    celui du sentier et une table désaccordée est refusée, sauf champs nommés par `desaccord`
    (`assembler`) ; avec `initial`, l'accord de l'état et des tables revient à l'appelant.
    `base` : comme `blocs`."""
    o = assembler(socle, sentier, bloc_9, parametres, bloc_6, desaccord, initial is None, base)
    etat = socle.etat_initial(sentier) if initial is None else initial
    releve = Releve() if observateur is None else observateur

    def programme(t):
        return assemblage.entrees_du_tour(
            varsigma_L=0.0 if varsigma_L is None else varsigma_L(t),
            varsigma_B=0.0 if varsigma_B is None else varsigma_B(t))
    return assemblage.derouler(etat, nb_pas, o, releve, programme), releve


def choc_de_theta_G(facteur, debut=0, duree=TOURS_DU_CHOC):
    """Table modifiée : θ_G × `facteur` aux pas [debut ; debut + duree[ (tours debut + 1 à
    debut + duree)."""
    def modifier(t, table):
        if debut <= t < debut + duree:
            return varier(table, theta_G=table.theta_G * facteur)
        return table
    return modifier


SEUIL_D_INJECTION = 1e-12  # relatif, |θ_G lu/θ_G déclaré − 1| (contrôle du banc, #213, #326)


def controler_theta_G(socle, sentier, initial, pas, facteur):
    """Contrôle d'injection (#213, #326) : θ_G lu par E1, G_vise/(P_{t−1}(1 + π^{∗,pas}_t) y^pot_t),
    égal à θ_G de la table × `facteur(t)` à chaque pas relevé ; un choc de dépense absent fait
    échouer l'essai."""
    tables = socle.parametres_du_sentier(sentier)
    ouvertures = [initial] + [p["etat"] for p in pas[:-1]]
    for o, p in zip(ouvertures, pas, strict=True):
        y_pot = bloc_9.production_potentielle(o.pr, tables.travail.U_eq, o.N_pa)
        a_la_table = bloc_9.depense_visee(
            registre.dernier_prix(o.registre_prix), p["grandeurs"]["pi_etoile_pas"],
            tables.finances_publiques.theta_G, y_pot)
        lu = p["variables"]["G_vise"] / a_la_table
        assert abs(lu / facteur(p["t"]) - 1.0) <= SEUIL_D_INJECTION, (
            "choc de θ_G non injecté", p["t"], lu, facteur(p["t"]))


def controler_varsigma_B(pas, part):
    """Contrôle d'injection (#213, #326) : ς_B lue au pas t égale à `part(t)` au bit, et la banque
    souscrit (1 − ς_B)(Em − ΔB^prim_CB) (E11, ligne 19a-banque exécutée) ; un placement raté absent
    ou sans effet fait échouer l'essai."""
    for p in pas:
        v, attendue = p["variables"], part(p["t"])
        assert v["varsigma_B"] == attendue, ("ς_B non injectée", p["t"], v["varsigma_B"])
        assert p["19a-banque"] == (1.0 - attendue) * (v["Em"] - p["19a-BC"]), (
            "placement raté sans effet", p["t"])


@pytest.fixture(scope="module")
def banc(socle):
    """π* → (sentier, état initial, relevé) : 720 pas sans choc du socle complet."""
    rendus = {}
    for pi in socle.POINTS_PI:
        sentier = socle.sentier(pi)
        _, releve = derouler(socle, sentier, NB_PAS)
        rendus[pi] = (sentier, socle.etat_initial(sentier), releve)
    return rendus


def test_derouler_refuse_une_table_desaccordee_de_l_etat_de_depart(socle):
    """#327 : sans état d'ouverture de l'appelant, une table désaccordée du sentier est refusée, sauf
    champ nommé ; une dérogation ne couvre que son champ, et une dérogation sans objet est refusée."""
    sentier = socle.sentier(0.02)
    tables = socle.parametres_du_sentier(sentier)
    marge = dataclasses.replace(tables, prix=varier(tables.prix, mu_bar=0.5))
    phi_nul = _sous_phi_nul(socle, sentier)
    for parametres, champ in ((marge, "mu_bar"), (phi_nul, "phi")):
        with pytest.raises(socle.TableHorsDuSentier, match=champ):
            derouler(socle, sentier, 1, parametres=parametres)
    derouler(socle, sentier, 1, parametres=phi_nul, desaccord=("phi",))
    with pytest.raises(socle.TableHorsDuSentier, match="mu_bar"):
        derouler(socle, sentier, 1, desaccord=("phi",),
                 parametres=dataclasses.replace(phi_nul, prix=marge.prix))
    for desaccord in (("phi",), ("mu_bar",), ("inconnu",)):
        with pytest.raises(AssertionError, match="sans objet"):
            derouler(socle, sentier, 1, parametres=tables, desaccord=desaccord)


def _positions(etat):
    return {q: getattr(etat, q) for q in cat.NOMS_POSTES}


def _module_j3d1():
    import importlib.util
    import sys
    from pathlib import Path
    nom = "test_stationnarite_j3d1_du_socle_complet"
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            nom, Path(__file__).with_name("test_stationnarite_j3d1.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules[nom] = module
        spec.loader.exec_module(module)
    return sys.modules[nom]


# --------------------------------------------------------------------------
# Grandeurs du bloc 9 (F4, P161)
# --------------------------------------------------------------------------

DEFINITIONS_DU_BLOC_9 = {
    "G^plan": "plan de dépense (E1), u.m. par pas ; sentier nominal",
    "G (ligne 2)": "dépense exécutée, u.m. par pas ; sentier nominal",
    "T_H (E3)": "impôt des ménages, u.m. par pas ; sentier nominal",
    "ligne 11b": "intérêts sur titres de la banque, u.m. par pas ; sentier nominal",
    "M^G (ouverture)": "compte du Trésor d'ouverture, u.m. ; position du sentier",
    "M^G*": "encaisse visée (E8), u.m. ; sentier nominal",
    "Em": "besoin d'émission (E9), u.m. par pas ; sentier nominal",
    "ΔB^prim_Bk (19a-banque)": "souscription de la banque (E11), u.m. par pas ; sentier nominal",
    "B (ouverture)": "dette brute d'ouverture B_H + B_Bk + B_CB, u.m. ; positions du sentier",
    "B_Bk/B": "part de la banque dans la dette d'ouverture, fraction ; (1 − θ_CB)",
    "dette consolidée/(n_a PIB)": "(B − M^G − E^CB) d'ouverture/(n_a PIB du pas), années ; script",
    "Y^HS (état)": "assiette Y^HS_t retenue (E12), u.m. par pas ; sentier nominal",
}
# Nulles de F3 : clé de `GRANDEURS_NULLES_DU_SOCLE_COMPLET` ou de J3-d1 → (valeur du pas,
# échelle de publication) ; jugées au bit.
NULLES_AU_BIT = ("T_F (E5)", "T^e_F", "Tr (E6)", "ligne 6", "transferts non versés (E13)", "B_H",
                 "ligne 11a", "ligne 19a-ménages", "ΔB^prim_CB (19a-BC)", "B_CB", "ligne 11c",
                 "E^CB (V^flux)", "perte non couverte (E13)", "T_F_m1", "ligne 7 T_F")


def grandeurs_du_bloc_9(socle, pas, initial, sentier):
    """Grandeurs du bloc 9 : nom → [(t, x_t, x̄_t)] (relatives), et nulles : nom → [(t, x_t, 0)]
    (T^cou rapportée à S^G ; les nulles au bit, valeurs brutes)."""
    e = sentier.e
    ouvertures = [initial] + [p["etat"] for p in pas[:-1]]
    g = {cle: [] for cle in (*DEFINITIONS_DU_BLOC_9, "T^cou (E4)",
                             *(c for c in NULLES_AU_BIT if c not in ("T_F_m1", "ligne 7 T_F")))}
    dette = (e["B"] - e["M_G"]) / (N_A * e["PIB"])
    b_bk = 1.0 - sentier.par.theta_CB
    for t, p in enumerate(pas):
        v, o, f = p["variables"], ouvertures[t], p["etat"]

        def nominal(cle, t=t):
            return sentier.valeur(cle, socle.NOMINAL, t)

        B = o.B_H + o.B_Bk + o.B_CB
        pib = p["1"] + p["2"] + p["3"] + p["4"]
        e_cb = o.B_CB + o.L_CB - o.Res - o.M_G
        g["G^plan"].append((t, v["G_plan"], nominal("G_plan")))
        g["G (ligne 2)"].append((t, p["2"], nominal("G")))
        g["T_H (E3)"].append((t, v["T_H"], nominal("T_H")))
        g["ligne 11b"].append((t, p["11b"], nominal("l11b")))
        g["M^G (ouverture)"].append((t, o.M_G, socle.position_d_ouverture(sentier, "M_G", t)))
        g["M^G*"].append((t, v["M_G_etoile"], nominal("M_G_star")))
        g["Em"].append((t, v["Em"], nominal("Em")))
        g["ΔB^prim_Bk (19a-banque)"].append((t, p["19a-banque"], nominal("dB_Bk")))
        g["B (ouverture)"].append((t, B, sum(socle.position_d_ouverture(sentier, q, t)
                                             for q in ("B_H", "B_Bk", "B_CB"))))
        g["B_Bk/B"].append((t, o.B_Bk / B, b_bk))
        g["dette consolidée/(n_a PIB)"].append((t, (B - o.M_G - e_cb) / (N_A * pib), dette))
        g["Y^HS (état)"].append((t, f.Y_HS_m1, socle.valeur_d_ouverture(sentier, "Y_HS_m1",
                                                                         t + 1)))
        s_g = idt.echelle_bilan(_positions(o), "etat")
        g["T^cou (E4)"].append((t, v["T_cou"] / s_g, 0.0))
        g["T_F (E5)"].append((t, v["T_F"], 0.0))
        g["T^e_F"].append((t, v["T_e_F"], 0.0))
        g["Tr (E6)"].append((t, v["Tr"], 0.0))
        g["ligne 6"].append((t, p["6"], 0.0))
        g["transferts non versés (E13)"].append((t, v["Tr_non_verses"], 0.0))
        g["B_H"].append((t, f.B_H, 0.0))
        g["ligne 11a"].append((t, p["11a"], 0.0))
        g["ligne 19a-ménages"].append((t, p["19a-ménages"], 0.0))
        g["ΔB^prim_CB (19a-BC)"].append((t, p["19a-BC"], 0.0))
        g["B_CB"].append((t, f.B_CB, 0.0))
        g["ligne 11c"].append((t, p["11c"], 0.0))
        g["E^CB (V^flux)"].append((t, getattr(f, cat.VALEUR_NETTE_FLUX["banque_centrale"]), 0.0))
        g["perte non couverte (E13)"].append((t, v["perte_non_couverte"], 0.0))
    return g


def juger(socle, sentier, initial, releve):
    """Relevé du critère « Branche » sur le socle complet : (séries, nulles, pires, hors seuil)."""
    j3d1 = _module_j3d1()
    tables = socle.parametres_du_sentier(sentier)
    resolues = {**socle.valeurs_resolues(sentier), **socle.valeurs_resolues_p94(sentier)}
    series = {}
    for cle, serie in {**socle.grandeurs_b(releve.pas, initial, sentier),
                       **socle.grandeurs_p94(releve.pas, initial, sentier)}.items():
        series[cle] = [(t, x, resolues[cle]) for t, x in serie]
    for nom in j3d1.ETATS_P94:
        series[nom] = [(t, getattr(p["etat"], nom), socle.valeur_d_ouverture(sentier, nom, t + 1))
                       for t, p in enumerate(releve.pas)]
    blocs_5_6 = j3d1.grandeurs_des_blocs_5_et_6(socle, releve.pas, initial, sentier)
    del blocs_5_6["T^cou"]  # relevée sous « T^cou (E4) », au même dénominateur S^G
    series.update(blocs_5_6)
    series.update(grandeurs_du_bloc_9(socle, releve.pas, initial, sentier))
    nulles = {cle for cle in series if socle.est_nulle(cle, tables, sentier, initial)}
    assert {c for c, s in series.items() if all(r == 0.0 for _, _, r in s)} <= nulles
    assert set(NULLES_AU_BIT) <= nulles
    pires = {}
    for cle, serie in series.items():
        assert serie and serie[-1][0] == NB_PAS - 1, cle
        if cle in nulles:
            pires[cle] = max(abs(x) for _, x, _ in serie)
        else:
            pires[cle] = max(abs(x / r - 1.0) for _, x, r in serie)
    hors = {c: x for c, x in pires.items()
            if x > (0.0 if c in NULLES_AU_BIT else SEUIL_NUL if c in nulles else SEUIL_RELATIF)}
    return series, nulles, pires, hors


# --------------------------------------------------------------------------
# Critère « Branche » : stationnarité du socle complet, nullités, état du script
# --------------------------------------------------------------------------


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_stationnarite_du_socle_complet(banc, socle, pi, publier):
    """Critère « Branche » (P94 étendue, F4, P161 ; F3, P121) : max_t |x_t/x̄_t − 1| ≤ 1e−9 sur
    720 pas ; nullités de F3 au bit ; T^cou ≤ 1e−12 S^G ; Res (H) et autres nulles ≤ 1e−12 à leur
    échelle ; ϱ̄_L au bit ; plafond de E1 inactif à chaque pas (G^plan = plan non plafonné).
    Hors seuil sans erreur de code : condition d'arrêt de la branche."""
    sentier, initial, releve = banc[pi]
    series, nulles, pires, hors = juger(socle, sentier, initial, releve)
    j3d1 = _module_j3d1()
    assert all(x == r for _, x, r in series["ϱ̄_L (état)"])
    assert all(p["variables"]["G_plan"] == p["variables"]["G_vise"] for p in releve.pas)
    fenetres, _ = j3d1.derive_par_fenetre(socle, sentier, releve)
    definitions = {**j3d1.DEFINITIONS, **DEFINITIONS_DU_BLOC_9}
    publier(f"Stationnarité du socle complet, π* = {100 * pi:g} %, 720 pas ({ETIQUETTE})", [
        "verdict : " + ("NON TENU (condition d'arrêt du § 1)" if hors else "tenu")
        + " ; seuils 1e−9 relatif, 1e−12 pour une nulle à son échelle, 0 au bit (F3)",
        *(f"{c} : {pires[c]:.1e} " + ("(nulle au bit, |x|)" if c in NULLES_AU_BIT else
                                      "(nulle, |x|)" if c in nulles else "(relatif)")
          + (f" — {definitions[c]}" if c in definitions else "") for c in series),
        "dérive des positions par fenêtre de 360 pas : " + " | ".join(
            f"pas {360 * w}–{360 * (w + 1) - 1} : {x:.1e} ({q})"
            for w, (x, q) in sorted(fenetres.items())),
        "plafond de E1 : inactif aux 720 pas (G^plan = plan non plafonné, au bit)",
    ])
    assert not hors, hors


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_etat_stationnaire_egal_au_script_sur_le_moteur(banc, socle, pi):
    """F2, n_a = 12 sur le moteur : au pas 0, G^plan, T_H, M^G*, Em, Y^HS, lignes 2, 11b et
    19a-banque égaux à `un_pas` du script à 1e−10 relatif ; T^cou ≤ 1e−12 S^G ; Tr = 0."""
    sentier, initial, releve = banc[pi]
    p, s = releve.pas[0], sentier.s
    v = p["variables"]
    for x, cle in ((v["G_plan"], "G_plan"), (v["T_H"], "T_H"), (v["M_G_etoile"], "M_G_star"),
                   (v["Em"], "Em"), (p["etat"].Y_HS_m1, "Y_HS"), (p["2"], "G"),
                   (p["11b"], "l11b"), (p["19a-banque"], "dB_Bk")):
        assert abs(x / s[cle] - 1.0) <= SEUIL_SCRIPT, cle
    assert abs(v["T_cou"]) <= SEUIL_NUL * idt.echelle_bilan(_positions(initial), "etat")
    assert v["Tr"] == 0.0


# Point fixe de l'état initial sous un taux directeur négatif (M36, #219 ; décision du mainteneur
# du 30/11/2026, option (b) : résolveur aligné sur la forme RD de E8). Critère écrit avant
# l'essai.
NB_PAS_DU_POINT_FIXE = 24


@pytest.mark.parametrize("r_bar", [-0.005, -0.02])
def test_etat_initial_point_fixe_sous_taux_directeur_negatif(socle, r_bar, publier):
    """π* = 0, r̄ ∈ {−0,5 % ; −2 %} (i_CB < 0 et Π^CB < 0 à l'état stationnaire), 24 pas sans
    choc depuis l'état initial résolu : (i) M^G/(p y) de clôture constant, max_t |x_t/x_0 − 1|
    ≤ `SEUIL_RELATIF` (1e−9, seuil « Branche » du banc, lié à l'arithmétique et non ajusté à la
    mesure) ; (ii) M^G de clôture du pas 0 = facteur nominal × M^G d'ouverture, au même seuil.
    Sous la forme fermée PB = G + Tr + i_CB B/n_a, fausse sous RD quand i_CB < 0, l'état initial
    n'est pas un point fixe des règles (mesure à l'écriture : dérive (i) 2,6e−6 et 4,1e−5,
    écart (ii) 5,5e−3 et 2,2e−2)."""
    sentier = socle.sentier(0.0, rbar=r_bar)
    initial = socle.etat_initial(sentier)
    _, r = derouler(socle, sentier, NB_PAS_DU_POINT_FIXE)
    assert len(r.pas) == NB_PAS_DU_POINT_FIXE
    v0 = r.pas[0]["variables"]
    assert v0["i_CB"] < 0.0 and v0["Pi_CB"] < 0.0
    ratios = [p["etat"].M_G / (p["variables"]["p"] * p["variables"]["y"]) for p in r.pas]
    derive = max(abs(x / ratios[0] - 1.0) for x in ratios)
    ecart_0 = r.pas[0]["etat"].M_G / (sentier.facteurs[socle.NOMINAL] * initial.M_G) - 1.0
    publier(f"Point fixe de l'état initial, π* = 0, r̄ = {100 * r_bar:g} % ({ETIQUETTE})", [
        f"i_CB = {v0['i_CB']:.6g} (taux par an), Π^CB du pas 0 = {v0['Pi_CB']:.6g} u.m.",
        f"max_t |(M^G/(p y))_t/(M^G/(p y))_0 − 1| sur {NB_PAS_DU_POINT_FIXE} pas = {derive:.1e}",
        f"M^G de clôture du pas 0/(Γ̄ M^G d'ouverture) − 1 = {ecart_0:.1e}"])
    assert derive <= SEUIL_RELATIF
    assert abs(ecart_0) <= SEUIL_RELATIF


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_conditions_jointes_tenues_a_chaque_cloture(banc, pi):
    """#122 ; ADR 0015, point 12.3 (S6) : `etat_de_cloture` n'évalue pas les conditions jointes,
    qui doivent tenir par la forme de N8. Sur 720 pas sans choc, `defaut_des_conditions_jointes`
    est sans défaut sur l'état initial et sur chaque état de clôture ; l'état du pas 720 est
    sauvegardé puis rechargé (contrôle complet de la reprise), égal à lui-même."""
    _, initial, releve = banc[pi]
    assert len(releve.pas) == NB_PAS
    for etat in (initial, *(p["etat"] for p in releve.pas)):
        champs = {nom: getattr(etat, nom) for nom in schema.CHAMPS}
        assert schema.defaut_des_conditions_jointes(champs) is None, etat.t
    final = releve.pas[-1]["etat"]
    assert final.t == NB_PAS
    assert charger(sauvegarder([final])) == (final,)


def _contre_exemples(socle, tables, initial):
    """Clé de `GRANDEURS_NULLES_DU_SOCLE_COMPLET` → [(tables, ouverture)] où une seule des
    conditions de son libellé tombe : tables du bloc 9 ou du bloc 8 variées, ou ouverture
    exécutée déplacée d'une position ou d'une variable d'état."""
    def bloc_9(**valeurs):
        return dataclasses.replace(tables, finances_publiques=varier(tables.finances_publiques,
                                                                    **valeurs))

    def bloc_8(**valeurs):
        return dataclasses.replace(tables, banque_centrale=varier(tables.banque_centrale,
                                                                  **valeurs))

    def ouverture(**valeurs):
        return dataclasses.replace(initial, **valeurs)
    impose, transferts, theta_CB = bloc_9(tau_F=0.01), bloc_9(theta_Tr=0.01), bloc_8(theta_CB=0.5)
    e_cb = {cat.VALEUR_NETTE_FLUX["banque_centrale"]: 1.0}
    return {
        "T_F (E5)": [(impose, initial)],
        "T^e_F": [(impose, initial), (tables, ouverture(T_F_m1=1.0))],
        "Tr (E6)": [(transferts, initial)],
        "ligne 6": [(transferts, initial)],
        "transferts non versés (E13)": [(transferts, initial)],
        "B_H": [(tables, ouverture(B_H=1.0))],
        "ligne 11a": [(tables, ouverture(B_H=1.0))],
        "ΔB^prim_CB (19a-BC)": [(theta_CB, initial)],
        "B_CB": [(theta_CB, initial), (tables, ouverture(B_CB=1.0))],
        "ligne 11c": [(theta_CB, initial), (tables, ouverture(B_CB=1.0))],
        "E^CB (V^flux)": [(tables, ouverture(**e_cb)), (tables, ouverture(Res=1.0)),
                          (tables, ouverture(L_CB=-1.0)), (tables, ouverture(B_CB=-1.0))],
        "perte non couverte (E13)": [(tables, ouverture(Res=1.0)), (tables, ouverture(L_CB=-1.0)),
                                     (tables, ouverture(B_CB=-1.0))],
        "T^cou (E4)": [(tables, ouverture(r_hat_etoile=initial.r_hat_etoile + 0.01))],
    }


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_nullites_du_socle_complet_calculees_sur_l_ouverture_executee(socle, pi):
    """Réserve de la revue finale de J3-d2 (prédicats partiels, M4) : chaque nullité de
    `GRANDEURS_NULLES_DU_SOCLE_COMPLET` est vraie sur les tables et l'état initial du banc, et
    fausse dès qu'une seule condition de son libellé tombe (`_contre_exemples`) : le classement
    lit l'état d'ouverture exécuté, ce n'est pas une déclaration. La ligne 19a-ménages, règle E10
    (M27), n'a pas de contre-exemple sur les tables ni sur l'ouverture : son prédicat évalue la
    fonction du bloc. Sans ouverture, le classement est refusé."""
    sentier = socle.sentier(pi)
    tables = socle.parametres_du_sentier(sentier)
    initial = socle.etat_initial(sentier)
    nulles = socle.GRANDEURS_NULLES_DU_SOCLE_COMPLET
    assert all(socle.est_nulle(c, tables, sentier, initial) for c in nulles)
    contre = _contre_exemples(socle, tables, initial)
    assert set(contre) == set(nulles) - {"ligne 19a-ménages"}
    for cle, cas in contre.items():
        for t, o in cas:
            assert not socle.est_nulle(cle, t, sentier, o), cle
    with pytest.raises(TypeError):
        socle.est_nulle("B_H", tables, sentier)


def test_un_seul_calcul_du_besoin_d_emission_par_pas(socle, monkeypatch):
    """Critère de #132 (ADR 0013, annotation du 15/11/2026, point 5) : la fonction balisée E9
    (`besoin_d_emission`) est appelée une fois par pas sur le moteur, et les trois lignes 19a
    du pas reposent sur ce même Em (E10, E11 au bit), θ_CB (phase 1) et ς_B (phase 0) lus dans
    les variables du pas : sentier θ_CB = 0,5, placement raté ς_B = 0,3 au pas 5."""
    appels = []
    original = bloc_9.besoin_d_emission

    def compter(*args):
        appels.append(args)
        return original(*args)
    monkeypatch.setattr(bloc_9, "besoin_d_emission", compter)
    sentier = socle.sentier(0.02, theta_CB=0.5)
    _, releve = derouler(socle, sentier, 24, varsigma_B=lambda t: 0.3 if t == 5 else 0.0)
    assert len(appels) == 24
    for p in releve.pas:
        v = p["variables"]
        Em, theta, part = v["Em"], v["theta_CB"], v["varsigma_B"]
        assert theta == 0.5 and part == (0.3 if p["t"] == 5 else 0.0)
        assert p["19a-BC"] == theta * Em
        assert p["19a-banque"] == (1.0 - part) * (Em - theta * Em)
        assert p["19a-ménages"] == 0.0


def test_une_seule_conversion_de_i_l_et_de_i_d_par_pas(socle, monkeypatch):
    """#161 (ADR 0014, annotation du 22/12/2026, points 1 et 2) : sur le pas entier du socle
    complet, blocs compris, `par_pas` convertit i_L et i_D d'ouverture une seule fois chacun.
    `par_pas` est compté sous tous ses noms dans les modules chargés de `nations` ; i_L relevé et
    i_D abaissé de 0,1 point au pas 0, pour les distinguer de tout autre taux converti."""
    convertis = []

    def compter(taux):
        convertis.append(taux.valeur)
        return par_pas(taux)
    sentier = socle.sentier(0.02)
    o = socle.ordonnanceur(sentier, reels=assemblage.blocs_du_socle_complet())
    etat = socle.etat_initial(sentier)
    etat = dataclasses.replace(etat, i_L=etat.i_L + 0.001, i_D=etat.i_D - 0.001)
    lies = [(module, nom) for cle, module in sorted(sys.modules.items())
            if cle.split(".")[0] == "nations"
            for nom, valeur in vars(module).items() if valeur is par_pas]
    # Le module des grandeurs et les trois blocs qui convertissaient ces taux avant #161.
    assert {"nations.moteur.ouverture", "nations.blocs.banque", "nations.blocs.investissement",
            "nations.blocs.finances_publiques"} <= {m.__name__ for m, _ in lies}
    for module, nom in lies:
        monkeypatch.setattr(module, nom, compter)
    for t in range(3):
        i_L, i_D = etat.i_L, etat.i_D
        convertis.clear()
        etat = ordo.executer_pas(etat, assemblage.ENTREES_SANS_SCENARIO, o, ObservateurNul())
        assert (convertis.count(i_L), convertis.count(i_D)) == (1, 1), (t, convertis)


def test_un_seul_calcul_des_interets_sur_titres_par_pas(socle, monkeypatch):
    """Critère de #150, point 1 (ADR 0013, annotation du 16/11/2026, point 4) : la fonction
    balisée E7 (`interets_sur_titres`) est appelée une fois par pas sur le moteur, en phase 2 ;
    les lignes 11a à 11c proposées en phase 6 sont, au bit, les trois termes écrits en phase 2
    (`iB_BH`, `iB_BBk`, `iB_BCB`), sur les encours d'ouverture, et leur somme forme le plafond
    de E6 ; scénario du banc BF (sentier θ_CB = 0,5, ligne 11c non nulle ; placement raté
    ς_B = 0,5 au pas 5 ; transferts ouverts au seul pas 6, plafond de E6 liant)."""
    appels = []
    original = bloc_9.interets_sur_titres

    def compter(*args):
        appels.append(args)
        return original(*args)
    monkeypatch.setattr(bloc_9, "interets_sur_titres", compter)
    sentier = socle.sentier(0.02, theta_CB=0.5)
    initial = socle.etat_initial(sentier)
    _, releve = derouler(
        socle, sentier, 24, initial=initial, varsigma_B=lambda t: 0.5 if t == 5 else 0.0,
        bloc_9=bloc_9_compose(levier_au_tour(6, theta_Tr=TRANSFERTS_APRES_LE_PLACEMENT)))
    assert len(appels) == 24
    assert any(p["variables"]["Tr"] < p["variables"]["Tr_lev"] for p in releve.pas)
    ouvertures = (initial,) + tuple(p["etat"] for p in releve.pas[:-1])
    for p, o, (i_pas, *encours) in zip(releve.pas, ouvertures, appels, strict=True):
        v = p["variables"]
        assert i_pas == par_pas(TauxDeFlux(v["i_CB"])) and encours == [o.B_H, o.B_Bk, o.B_CB]
        assert (p["11a"], p["11b"], p["11c"]) == (v["iB_BH"], v["iB_BBk"], v["iB_BCB"])
        assert v["iB_BCB"] > 0.0 and v["iB_BBk"] > 0.0
        assert v["Tr"] == bloc_9.transferts(v["Tr_lev"], o.M_G, v["T_H"],
                                            v["iB_BH"] + v["iB_BBk"] + v["iB_BCB"], v["G_plan"])


def test_domaine_d_une_variable_d_etat_de_bloc_controle_une_fois_par_pas(socle, monkeypatch):
    """Critère de #144, point 1 (ADR 0013, annotation du 16/11/2026, point 1) : sur le socle
    complet, `defaut_de_domaine` est appelée une fois par pas pour chaque variable d'état d'un
    bloc (à l'écriture, par `Vue.ecrire_etat`), et une fois par pas pour chaque autre champ
    (à la clôture, par `etat_de_cloture`) ; trajectoire inchangée au bit."""
    nb_pas = 4
    # Le moteur seul : la fabrique de `FinDePas` du `conftest` (contrôle complet propre aux
    # tests) est retirée, sans quoi chaque champ serait compté une fois de plus par pas.
    monkeypatch.setattr(ordo, "FinDePas", FinDePas)
    sentier = socle.sentier(0.02)
    initial = socle.etat_initial(sentier)
    # Tables alignées hors du compte : `parametres_du_sentier` résout θ_G par
    # `scenarios.etat_initial`, qui construit un `EtatPays` (contrôle de construction, hors pas).
    tables = socle.parametres_du_sentier(sentier)
    temoin, _ = derouler(socle, sentier, nb_pas, initial=initial, parametres=tables)
    appels = []
    original = schema.defaut_de_domaine

    def compter(nom, valeur):
        appels.append(nom)
        return original(nom, valeur)
    monkeypatch.setattr(schema, "defaut_de_domaine", compter)
    final, _ = derouler(socle, sentier, nb_pas, initial=initial, parametres=tables)
    assert final == temoin
    blocs = {v.nom for v in schema.VARIABLES_DES_BLOCS}
    assert len(blocs) == 21
    compte = {nom: appels.count(nom) for nom in schema.CHAMPS}
    assert compte == {nom: nb_pas for nom in schema.CHAMPS}
    assert len(appels) == nb_pas * len(schema.CHAMPS)


# --------------------------------------------------------------------------
# Domaine de représentabilité de μ̃ et refus de division (#158 ; ADR 0016, points 10, 11, 18.1)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("mu_tilde", [700.0, -709.0, prix.BORNE_MU_TILDE,
                                      -prix.BORNE_MU_TILDE])
def test_mu_tilde_extreme_dans_le_domaine_resultat_fini_ou_arret_type(socle, mu_tilde):
    """Critère 3 de `macro` (#158), écrit avant l'essai : avec μ̃_{−1} dans le domaine, aux
    valeurs de l'issue (700, −709) et aux bornes ±ln(DBL_MAX), chargé par `dataclasses.replace`
    de l'état résolu, le pas 0 du socle complet (π* = 2 %) rend un état fini (contrôlé par le
    constructeur), ou s'arrête par un arrêt typé, `ArretMoteur` ou `ArretNoyau` ; jamais une
    exception brute (critère « aucune exception brute ne sort du moteur », point 11)."""
    sentier = socle.sentier(0.02)
    initial = dataclasses.replace(socle.etat_initial(sentier), mu_tilde=mu_tilde)
    try:
        suivant, _ = derouler(socle, sentier, 1, initial=initial)
    except (ArretMoteur, ArretNoyau):
        return
    assert all(math.isfinite(getattr(suivant, v.nom)) for v in schema.VARIABLES
               if v.type is float)


def test_sigma_infime_arret_par_le_domaine_de_mu_tilde_en_phase_5(socle):
    """Critère 4 de `macro` (#158), écrit avant l'essai : avec σ = 1e−12 (table de production),
    depuis l'état résolu à ces tables, socle complet, π* = 2 %, la trajectoire s'arrête par le
    refus du domaine de μ̃ à l'écriture en phase 5 (`Vue.ecrire_etat`) : `RefusDuMoteur` qui
    nomme le bloc prix, l'étape « 5 » et « mu_tilde », et non par une division par zéro du bloc
    production (la `ZeroDivisionError` brute d'avant #158, p_t = UC_t e^{μ̃_t} = 0 en
    arithmétique flottante)."""
    sentier = socle.sentier(0.02)
    tables = socle.parametres_du_sentier(sentier)
    tables = dataclasses.replace(tables, production=varier(tables.production, sigma=1e-12))
    resolu = initial_du_scenario.etat_initial(tables, socle.normalisation_du_sentier(sentier),
                                              identifiant="A", graine=socle.GRAINE)
    with pytest.raises(RefusDuMoteur) as refus:
        derouler(socle, sentier, 12, initial=resolu.etat, parametres=resolu.parametres)
    assert type(refus.value) is RefusDuMoteur
    assert (refus.value.etape, refus.value.bloc, refus.value.nom) == ("5", "prix", "mu_tilde")
    assert isinstance(refus.value.t, int) and 0 <= refus.value.t < 12  # pas dans l'horizon déroulé
    assert "|μ̃| ≤ ln(DBL_MAX)" in str(refus.value)


def test_mu_tilde_au_dela_du_domaine_refuse_avec_son_nom_avant_le_prix(socle):
    """Constat m2 de l'audit de #158, décision du mainteneur du 27/11/2026 (μ̃ écrit avant le
    prix) : avec ψ_ξ = 1e6 et IN^vol_{−1} réduit de moitié dans l'état résolu à ces tables
    (ξ_0 = 0,5, μ̃_0 ≈ 5e4 > ln(DBL_MAX)), socle complet, π* = 2 %, le pas 0 s'arrête par le
    refus du domaine de μ̃ à son écriture (`Vue.ecrire_etat`) : `RefusDuMoteur` exact qui nomme
    l'étape « 5 », le bloc prix et « mu_tilde », et non par le `DepassementNumerique` anonyme
    de exp(μ̃_0) (P3), que rendait l'ordre d'écriture précédent."""
    sentier = socle.sentier(0.02)
    tables = socle.parametres_du_sentier(sentier)
    tables = dataclasses.replace(tables, prix=varier(tables.prix, psi_xi=1e6))
    resolu = initial_du_scenario.etat_initial(tables, socle.normalisation_du_sentier(sentier),
                                              identifiant="A", graine=socle.GRAINE)
    initial = dataclasses.replace(resolu.etat, IN_vol=0.5 * resolu.etat.IN_vol)
    with pytest.raises(RefusDuMoteur) as refus:
        derouler(socle, sentier, 1, initial=initial, parametres=resolu.parametres)
    assert type(refus.value) is RefusDuMoteur
    assert (refus.value.t, refus.value.etape, refus.value.bloc, refus.value.nom) == (
        0, "5", "prix", "mu_tilde")
    assert "|μ̃| ≤ ln(DBL_MAX)" in str(refus.value)


# --------------------------------------------------------------------------
# Cas à la main (critère 1) et lecture de Π^CB (P90)
# --------------------------------------------------------------------------


def test_cas_a_la_main_depense_accrue_de_dix_pour_cent(socle, publier):
    """Critère 1 de la fiche 9 (classe (a)), θ_CB = 0,5, dépense accrue de 10 % sur un pas
    (θ_G × 1,1 au pas 0), π* = 2 % : lignes 2, 6, 7, 11b, 11c, 16, 19a recalculées à la main sur
    l'ouverture et les variables de la phase 1, lignes 20 et 22 égales aux variations de Res et
    de M^G ; valeur nette de l'État égale par le stock et par les flux ; E^CB = 0 par le stock
    de clôture (C58) ; à 1e−12 S du secteur."""
    sentier = socle.sentier(0.02, theta_CB=0.5)
    o = socle.etat_initial(sentier)
    f, r = derouler(socle, sentier, 1, bloc_9=bloc_9_compose(choc_de_theta_G(1.10, 0, 1)))
    controler_theta_G(socle, sentier, o, r.pas, lambda t: 1.10)
    p, v = r.pas[0], r.pas[0]["variables"]
    tables = socle.parametres_du_sentier(sentier).finances_publiques
    s_g = idt.echelle_bilan(_positions(o), "etat")
    s_cb = idt.echelle_bilan(_positions(o), "banque_centrale")
    s_bk = idt.echelle_bilan(_positions(o), "banque")
    i_pas = par_pas(TauxDeFlux(v["i_CB"]))
    gamma_e = p["grandeurs"]["Gamma_e"]
    attendus = {
        "2": (v["G_plan"], s_g),
        "6": (0.0, s_g),
        "7": (tables.tau_H * gamma_e * o.Y_HS_m1 + v["T_cou"], s_g),
        "11b": (i_pas * o.B_Bk, s_g),
        "11c": (i_pas * o.B_CB, s_g),
        "16": (i_pas * (o.B_CB + o.L_CB - o.Res), s_cb),
    }
    PB = attendus["2"][0] + attendus["11b"][0] + attendus["11c"][0]
    Em = PB - attendus["7"][0] - attendus["16"][0] + tables.nu_G * PB - o.M_G
    attendus["19a-BC"] = (0.5 * Em, s_g)
    attendus["19a-banque"] = (0.5 * Em, s_g)
    attendus["19a-ménages"] = (0.0, s_g)
    attendus["20"] = (f.Res - o.Res, s_bk)
    attendus["22"] = (f.M_G - o.M_G, s_g)
    ecarts = {ligne: abs(p[ligne] - x) / echelle for ligne, (x, echelle) in attendus.items()}
    assert v["G_plan"] == v["G_vise"] and v["theta_CB"] == 0.5
    assert all(x <= SEUIL_FLUX for x in ecarts.values()), ecarts
    v_etat = (idt.valeur_nette_stock(_positions(f), "etat"),
              getattr(f, cat.VALEUR_NETTE_FLUX["etat"]))
    assert abs(v_etat[0] - v_etat[1]) <= SEUIL_FLUX * s_g
    e_cb = idt.valeur_nette_stock(_positions(f), "banque_centrale")
    assert abs(e_cb) <= SEUIL_FLUX * s_cb
    publier(f"Cas à la main, θ_CB = 0,5, dépense +10 % sur un pas, π* = 2 % ({ETIQUETTE})", [
        " ; ".join(f"ligne {ligne} : {x:.1e}" for ligne, x in ecarts.items()) + " (/S)",
        f"V^G par le stock − par les flux : {(v_etat[0] - v_etat[1]) / s_g:.1e} S^G ; E^CB de "
        f"clôture par le stock : {e_cb / s_cb:.1e} S^CB"])


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_lecture_de_pi_cb_en_phase_1(socle, pi):
    """P90, « Lecture de Π^CB » (X1 réaffirmée par le bloc 9 réel) : la ligne 16 exécutée en 8 (b)
    et E9 en phase 7 lisent le Π^CB écrit en phase 1, au bit ; sous un choc de taux (r̂* + 0,01
    dans l'ouverture), la ligne 16 suit Π^CB du pas, à 1e−12 relatif."""
    sentier = socle.sentier(pi)
    initial = socle.etat_initial(sentier)
    for etat in (initial, dataclasses.replace(initial,
                                              r_hat_etoile=initial.r_hat_etoile + 0.01)):
        _, r = derouler(socle, sentier, 12, initial=etat)
        for p in r.pas:
            v = p["variables"]
            assert p["16"] == v["Pi_CB"]
            interets = p["11a"] + p["11b"] + p["11c"]
            Em = bloc_9.besoin_d_emission(p["2"], p["6"], interets, p["7"], v["Pi_CB"],
                                          v["M_G_etoile"], (initial if p["t"] == 0 else
                                                            r.pas[p["t"] - 1]["etat"]).M_G)
            assert Em == v["Em"]


# --------------------------------------------------------------------------
# Caisse (critère 11, P158)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("n_a", [4, 12, 52])
@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_caisse_hausse_de_dix_pour_cent_par_appel_direct(socle, pi, n_a, publier):
    """Critère 11 (P158) : sur l'état résolu (n_a ∈ {4 ; 12 ; 52}), une hausse de 10 % de la
    dépense d'un tour au suivant n'est pas rationnée par E1 : G^plan_{t+1} = Γ̄ G (1,1), l'encaisse
    d'ouverture du tour suivant étant ν_G PB ; marge publiée h_max = ν_G/(Γ̄ s_G) − 1, s_G =
    G/PB (forme exacte de `macro`)."""
    es = socle.script()
    par = dataclasses.replace(es.Parametres(), pi_cible=pi, n_a=n_a, nu_G=socle.NU_G)
    e = es.etat_stationnaire(par)
    M_G_suivant = par.nu_G * e["PB"]
    vise = e["Gam"] * e["G"] * 1.10
    assert bloc_9.plan_de_depense(M_G_suivant, vise) == vise
    h_max = par.nu_G / (e["Gam"] * e["G"] / e["PB"]) - 1.0
    assert h_max > 0.10
    publier(f"Caisse, marge h_max = ν_G/(Γ̄ s_G) − 1, π̄ = {100 * pi:g} %, n_a = {n_a} "
            "(appel direct de E1 sur l'état résolu, sans verdict)",
            [f"h_max = {100 * h_max:.2f} % ; +10 % servi sans rationnement"])


def _actif(p):
    return p["variables"]["G_plan"] < p["variables"]["G_vise"]


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_caisse_sur_le_moteur(socle, pi, publier):
    """Critère 11 (P158), n_a = 12 : (i) +10 % au tour 2 seul ; (ii) −5 % aux tours 1 à 12 puis
    retour : aucun rationnement de caisse (G^plan = plan non plafonné à chaque pas), dépense
    exécutée rapportée à la dépense demandée égale à 1 à 1e−12 ; (iii) au-delà de la marge (+25 %
    à π̄ ∈ {0 ; 2 %}, +60 % à 10 %, tours 1 à 12) : G^plan = max(0 ; M^G_t) exactement au tour du
    choc, noyau sans arrêt, plafond levé sous 12 tours, sans réactivation."""
    sentier = socle.sentier(pi)
    initial = socle.etat_initial(sentier)
    lignes = []
    for nom, modifier, declare in (
            ("+10 % au tour 2", choc_de_theta_G(1.10, debut=1, duree=1),
             lambda t: 1.10 if t == 1 else 1.0),
            ("−5 % aux tours 1 à 12", choc_de_theta_G(0.95),
             lambda t: 0.95 if t < TOURS_DU_CHOC else 1.0)):
        _, r = derouler(socle, sentier, 120, bloc_9=bloc_9_compose(modifier))
        controler_theta_G(socle, sentier, initial, r.pas, declare)
        assert not any(_actif(p) for p in r.pas), nom
        pire = max(abs(p["2"] / p["variables"]["G_vise"] - 1.0) for p in r.pas)
        assert pire <= SEUIL_FLUX, nom
        lignes.append(f"{nom} : aucun rationnement ; max |G/G^demandée − 1| = {pire:.1e}")
    # Taux directeur sous −5 % (dernière trajectoire), sans verdict : `sec:finances_publiques-conditions`.
    i_CB = [p["variables"]["i_CB"] for p in r.pas]
    bas = min(range(len(i_CB)), key=i_CB.__getitem__)
    lignes.append(f"{nom}, taux directeur : {100 * i_CB[TOURS_DU_CHOC - 1]:.5f} % au tour "
                  f"{TOURS_DU_CHOC}, au plus bas {100 * i_CB[bas]:.5f} % au tour {bas + 1} ; pas où il "
                  f"est négatif : {[t for t, x in enumerate(i_CB) if x < 0.0] or 'aucun'}")
    facteur = AU_DELA_DE_LA_MARGE[pi]
    _, r = derouler(socle, sentier, 120, bloc_9=bloc_9_compose(choc_de_theta_G(facteur)))
    assert len(r.pas) == 120
    premier = r.pas[0]
    assert premier["variables"]["G_plan"] == max(0.0, initial.M_G) and _actif(premier)
    actifs = [p["t"] for p in r.pas if _actif(p)]
    leve = next(t for t in range(len(r.pas)) if not _actif(r.pas[t]))
    assert leve <= TOURS_DU_CHOC
    assert all(t < leve for t in actifs)  # sans réactivation
    lignes.append(f"×{facteur:g} aux tours 1 à 12 : plafond actif aux pas {actifs[0]} à "
                  f"{actifs[-1]} ({len(actifs)} pas), levé au pas {leve}, jamais réactivé ; "
                  "aucun arrêt du noyau")
    publier(f"Caisse sur le moteur, π* = {100 * pi:g} % ({ETIQUETTE})", lignes)


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_caisse_retour_apres_moins_cinq_pour_cent_publie_a_52(socle, pi, publier):
    """Critère 11 (P158), « retour après 12 tours à −5 % », jugé sur le moteur à n_a = 12
    (`test_caisse_sur_le_moteur`), **publié à n_a = 52**, sans verdict, par appel direct de E1
    sur l'état résolu du script : le moteur ne tourne qu'à n_a = 12 (`PAS_PAR_AN`, lu à
    l'import par `conversions.par_pas` et par la taille du registre des prix). Au retour,
    l'encaisse d'ouverture est ν_G PB du dernier tour du choc et le plan revient à Γ̄ G : marge
    au retour h_ret = ν_G (PB − 0,05 G)/(Γ̄ G) − 1, forme statique approchée, aux prix et aux
    intérêts du sentier (la réponse des prix pendant les 12 tours du choc est ignorée) ; à
    n_a = 12, elle est publiée contre la marge mesurée sur le moteur au pas 12,
    M^G_12/G^demandée_12 − 1, qui en donne l'erreur."""
    es = socle.script()
    lignes, statiques = [], {}
    for n_a in (12, 52):
        par = dataclasses.replace(es.Parametres(), pi_cible=pi, n_a=n_a, nu_G=socle.NU_G)
        e = es.etat_stationnaire(par)
        M_G_retour = par.nu_G * (e["PB"] - 0.05 * e["G"])
        vise = e["Gam"] * e["G"]
        servi = bloc_9.plan_de_depense(M_G_retour, vise)
        statiques[n_a] = M_G_retour / vise - 1
        lignes.append(f"n_a = {n_a} (appel direct de E1, forme statique approchée) : h_ret = "
                      f"{100 * (M_G_retour / vise - 1):.2f} % ; G^plan/G^demandée au retour = "
                      f"{servi / vise:.12f}")
    sentier = socle.sentier(pi)
    _, r = derouler(socle, sentier, TOURS_DU_CHOC + 1,
                    bloc_9=bloc_9_compose(choc_de_theta_G(0.95)))
    controler_theta_G(socle, sentier, socle.etat_initial(sentier), r.pas,
                      lambda t: 0.95 if t < TOURS_DU_CHOC else 1.0)
    M_G_12 = r.pas[TOURS_DU_CHOC - 1]["etat"].M_G
    v = r.pas[TOURS_DU_CHOC]["variables"]
    lignes.append(f"n_a = 12, moteur : M^G_12/G^demandée_12 − 1 = "
                  f"{100 * (M_G_12 / v['G_vise'] - 1):.2f} % ; G^plan/G^demandée au pas 12 = "
                  f"{v['G_plan'] / v['G_vise']:.12f}")
    lignes.append(f"forme statique − moteur, n_a = 12 : "
                  f"{100 * (statiques[12] - (M_G_12 / v['G_vise'] - 1)):.2f} point")
    publier(f"Caisse, retour après 12 tours à −5 %, π̄ = {100 * pi:g} % (n_a = 52 publié par "
            f"appel direct ; {ETIQUETTE} pour n_a = 12 ; sans verdict)", lignes)


# Cliquet de l'encaisse égale à un pas de paiements (#171, n°1 ; P274) : `sec:ecartees`,
# « Encaisse égale à un pas de paiements (ν_G = 1) », « une baisse temporaire de 5 % reste
# rationnée 79 tours après son retour », mesuré à la calibration indicative sur la maquette de la
# fiche 9 (« G −5 % pendant 12 tours, puis retour », m = 1, π̄ = 0 : tours 13 à 90).
NU_G_UNITAIRE = 1.0
NB_PAS_DU_CLIQUET = 120


class _TableAEncaisseVisee:
    """Table du bloc 9 dont ν_G est remplacé, tout le reste étant lu sur la table réelle : la
    table refuse ν_G ≤ 1 (domaine déclaré, une décision citant M33), d'où cette vue d'essai."""

    __slots__ = ("_table", "nu_G")

    def __init__(self, table, nu_G):
        self._table = table
        self.nu_G = nu_G

    def __getattr__(self, nom):
        return getattr(self._table, nom)


class _ParametresAEncaisseVisee:
    """Ensemble des paramètres dont la table du bloc 9 est `_TableAEncaisseVisee`."""

    __slots__ = ("_parametres", "finances_publiques")

    def __init__(self, parametres, table, nu_G):
        self._parametres = parametres
        self.finances_publiques = _TableAEncaisseVisee(table, nu_G)

    def __getattr__(self, nom):
        return getattr(self._parametres, nom)


def bloc_9_a_encaisse_visee(nu_G, modifier):
    """Bloc 9 dérivé dans `tests/` (P274) : `bloc_9_compose(modifier)`, dont la phase 7, seule
    lectrice de ν_G au moteur (E8, `encaisse_visee`), lit ν_G = `nu_G` sur la table modifiée ;
    sous-classe sans attribut d'instance, même déclaration, aucun drapeau dans `src/`."""
    compose = type(bloc_9_compose(modifier))

    def phase_7(self, vue):
        p = vue.parametres
        table = modifier(vue.ouverture.t, p.finances_publiques)
        FinancesPubliques.phase_7(
            self, _VueAvecParametres(vue, _ParametresAEncaisseVisee(p, table, nu_G)))
    return type("FinancesPubliquesAEncaisseVisee", (compose,),
                {"__slots__": (), "phase_7": phase_7})()


def _paiements_executes(p):
    """Paiements bruts exécutés du pas relevé `p` (lignes 2, 6, 11a à 11c), u.m. par pas."""
    return sum(p[ligne] for ligne in ("2", "6", "11a", "11b", "11c"))


def _paiements_dus(p):
    """Paiements dus du pas relevé `p` au sens de E8, forme RD (M36) : G + Tr + max(0 ; i_CB
    B/n_a) + max(0 ; −Π^CB) + (G^visé − G^plan) + (Tr^lev − Tr), u.m. par pas, recalculés sur
    les montants exécutés et les variables du pas."""
    v = p["variables"]
    return (p["2"] + p["6"] + max(0.0, p["11a"] + p["11b"] + p["11c"])
            + max(0.0, -v["Pi_CB"]) + (v["G_vise"] - v["G_plan"]) + (v["Tr_lev"] - v["Tr"]))


def _nu_G_effectif(p, paiements=_paiements_dus):
    """ν_G lu par E8 au pas relevé `p` : M^G* rapportée aux paiements dus du pas (forme RD,
    M36), ou aux paiements bruts exécutés si `paiements` = `_paiements_executes` (publié)."""
    return p["variables"]["M_G_etoile"] / paiements(p)


def _part_servie_jugee(p):
    """Vrai si la dépense exécutée du pas relevé `p` (ligne 2) égale G^plan à `SEUIL_FLUX` relatif
    près : la part de G^plan non servie faute de biens n'est pas « due » (E8, forme RD)."""
    G_plan = p["variables"]["G_plan"]
    return abs(p["2"] - G_plan) <= SEUIL_FLUX * G_plan


def _marge_de_cloture(p):
    """M^G de clôture du pas relevé `p` rapportée à G^visé du même pas, moins 1."""
    return p["etat"].M_G / p["variables"]["G_vise"] - 1.0


def test_cliquet_de_l_encaisse_egale_a_un_pas_de_paiements(socle, publier):
    """#171, n°1 (P274), banc écrit avant l'essai : socle complet, π̄ = 0, encaisse visée à
    ν_G = 1 par le bloc 9 dérivé (`bloc_9_a_encaisse_visee`), état initial résolu à ν_G = 1,15
    (la table refuse ν_G ≤ 1), G visée × 0,95 aux tours 1 à 12 (pas 0 à 11) puis retour,
    120 pas, ς_B = 0 ; pas où le plafond de E1 est actif (G^plan < G^visée). Propriétés du banc
    initial, conservées : témoin sans choc au même ν_G jamais plafonné ; sous le choc, plafond
    inactif pendant la baisse, actif au retour (pas 12, tour 13).

    **Ancien verdict, publié et non repris** (avant M36, P274) : plafond actif sur 28 pas contigus
    (pas 12 à 39), jamais réactivé. **Critère nouveau et prospectif** (décision du mainteneur du
    30/11/2026, propriété de `macro`), qui remplace la fenêtre « actifs ⊂ [12 ; 23] » du premier
    passage du rang 4 (choisie après observation) :
    (a) ν_G effectif = 1 sur les paiements dus (`_paiements_dus`) à chaque pas, témoin et choc
        (contrôle d'identité ; sur les paiements exécutés aussi pour le témoin) ;
    (b) **asserté** : à chaque pas t des 120, témoin et choc, où la dépense exécutée égale G^plan
        (`_part_servie_jugee`), M^G de clôture du pas t ≥ G^visé_t à `SEUIL_FLUX` relatif près :
        le compte est refait au pas même, sans cliquet ;
    (c) **publiés sans verdict** : pas où le plafond est actif, contiguïté, part plafonnée
        maximale 1 − G^plan/G^visé ; pour chaque pas actif t ≥ 13, croissance de G^visé entre
        t − 1 et t et marge M^G de clôture du pas t − 1 / G^visé_{t−1} − 1 ; ν_G effectif
        maximal sur les paiements exécutés.
    Mesures à l'écriture du critère : sous l'ancienne E8, (b) est en défaut sur 26 pas du choc,
    minimum −4,54e−2 au pas 12 ; sous RD, minimum +1,32e−3 (pas 14)."""
    sentier = socle.sentier(0.0)
    _, temoin = derouler(socle, sentier, NB_PAS_DU_CLIQUET,
                         bloc_9=bloc_9_a_encaisse_visee(NU_G_UNITAIRE, lambda t, table: table))
    assert len(temoin.pas) == NB_PAS_DU_CLIQUET
    assert not any(_actif(p) for p in temoin.pas)
    assert all(abs(_nu_G_effectif(p) - NU_G_UNITAIRE) <= SEUIL_FLUX for p in temoin.pas)
    assert all(abs(_nu_G_effectif(p, _paiements_executes) - NU_G_UNITAIRE) <= SEUIL_FLUX
               for p in temoin.pas)
    _, r = derouler(socle, sentier, NB_PAS_DU_CLIQUET,
                    bloc_9=bloc_9_a_encaisse_visee(NU_G_UNITAIRE, choc_de_theta_G(0.95)))
    assert len(r.pas) == NB_PAS_DU_CLIQUET
    assert all(abs(_nu_G_effectif(p) - NU_G_UNITAIRE) <= SEUIL_FLUX for p in r.pas)
    # (b) : compte refait au pas même.
    lignes_b = []
    for nom, releve in (("témoin", temoin), ("choc", r)):
        juges = [p for p in releve.pas if _part_servie_jugee(p)]
        defauts = [p["t"] for p in juges if _marge_de_cloture(p) < -SEUIL_FLUX]
        pire = min((_marge_de_cloture(p), p["t"]) for p in juges)
        assert not defauts, (nom, defauts, pire)
        lignes_b.append(f"(b) {nom} : {len(juges)} pas jugés (G = G^plan), M^G de clôture/"
                        f"G^visé − 1 minimal {pire[0]:+.3e} au pas {pire[1]} ; aucun défaut")
    nu_execute_max = max((_nu_G_effectif(p, _paiements_executes), p["t"]) for p in r.pas)
    actifs = [p["t"] for p in r.pas if _actif(p)]
    assert actifs and actifs[0] == TOURS_DU_CHOC
    contigus = actifs == list(range(actifs[0], actifs[-1] + 1))
    part_plafonnee = max((1.0 - r.pas[t]["variables"]["G_plan"] / r.pas[t]["variables"]["G_vise"],
                          t) for t in actifs)
    def marge_du_temoin(t):
        """1 − G^visée/M^G d'ouverture du pas t (état de fin du pas t − 1)."""
        return 1.0 - temoin.pas[t]["variables"]["G_vise"] / temoin.pas[t - 1]["etat"].M_G
    marge = marge_du_temoin(NB_PAS_DU_CLIQUET - 1)
    marge_avant_retour = marge_du_temoin(TOURS_DU_CHOC - 1)
    # Réserve R1 du visa de `macro` : le régime ν_G = 1 du témoin est atteint avant le retour
    # (marge stationnaire du pas 11 au pas 119, celle du script à ν_G = 1).
    assert math.isclose(marge_avant_retour, marge, rel_tol=1e-9)
    def croissance_du_vise(t):
        return r.pas[t]["variables"]["G_vise"] / r.pas[t - 1]["variables"]["G_vise"] - 1.0
    lignes_c = [f"(c) pas actif {t} : croissance de G^visé {croissance_du_vise(t):+.3e} ; marge "
                f"M^G de clôture du pas {t - 1}/G^visé − 1 {_marge_de_cloture(r.pas[t - 1]):+.3e}"
                for t in actifs if t > TOURS_DU_CHOC]
    publier("Cliquet de l'encaisse égale à un pas de paiements (ν_G = 1, bloc 9 dérivé, P274), "
            f"π̄ = 0, G visée × 0,95 aux tours 1 à 12, {NB_PAS_DU_CLIQUET} pas ({ETIQUETTE} pour "
            "l'état initial résolu et les tables ; E8 à ν_G = 1, forme RD, M36 ; critère (b) "
            "nouveau, décision du 30/11/2026)", [
                (f"témoin sans choc : plafond de E1 jamais actif ; marge 1 − G^visée/M^G "
                 f"d'ouverture au pas {TOURS_DU_CHOC - 1} = {marge_avant_retour:.6f}, au pas "
                 f"{NB_PAS_DU_CLIQUET - 1} = {marge:.6f}"),
                *lignes_b,
                (f"(c) plafond de E1 actif aux pas {actifs} ({len(actifs)} pas, premier tour "
                 f"{calendrier.tour_du_pas(actifs[0])}, dernier tour "
                 f"{calendrier.tour_du_pas(actifs[-1])}), "
                 + ("contigus" if contigus else "non contigus")
                 + f" ; part plafonnée maximale {part_plafonnee[0]:.6f} au pas "
                 f"{part_plafonnee[1]}"),
                *lignes_c,
                (f"ν_G effectif : 1 sur les paiements dus à {SEUIL_FLUX:g} près à chaque pas ; "
                 f"sur les paiements exécutés, maximum {nu_execute_max[0]:.6f} au pas "
                 f"{nu_execute_max[1]}")])


# --------------------------------------------------------------------------
# Délais des fiches 5 et 6 sur la chaîne réelle (P162), θ_H (C52)
# --------------------------------------------------------------------------

TOUR_DU_LEVIER = 5
NB_PAS_DES_DELAIS = 9
SEUIL_DELAIS = 1e-12


def levier_au_tour(n, **valeurs):
    """Table modifiée : paramètres du bloc 9 `valeurs` au seul pas `n` (tour n + 1)."""
    def modifier(t, table):
        return varier(table, **valeurs) if t == n else table
    return modifier


def _premier_ecart(base, choc, lire):
    """Premier pas où `lire(p)` diffère au bit de la base, et le signe de l'écart."""
    for t, (a, b) in enumerate(zip(base.pas, choc.pas, strict=True)):
        if lire(a) != lire(b):
            return t, math.copysign(1.0, lire(b) - lire(a))
    return None, 0.0


def _plan(p):
    return p["variables"]["C_plan"]


def test_delais_des_fiches_5_et_6_sur_la_chaine_reelle(socle, publier):
    """P162, réaffirmation avec le bloc 9 réel des « Délais » des fiches 5 (critères 2 (d) et
    12 (b)) et 6 (C35, critère 12 (b)), signe et date exacts, levier au seul tour n = 5, π* = 2 %,
    chaîne réelle E3, E6, E5 → H6, F3 :
    - impôt des ménages (τ_H + 0,01, E3) : ligne 7 plus haute au tour n ; C^plan (H5) et ligne 1
      (H6) inchangés au bit jusqu'au tour n, modifiés au tour n + 1, signe − ;
    - transferts (θ_Tr = 0,001, E6) : ligne 6 au tour n ; C^plan et ligne 1 au tour n + 1,
      signe + ;
    - impôt des entreprises (τ_F = 0,01, E5) : Div_F (F3, ligne 14) du tour n identique au bit ;
      D_F de clôture du tour n abaissé de ΔT = T_{F,n} à 1e−12 S^F ; Div_F du tour n + 1 abaissé
      de ΔT (1 + Γ^e + i_D/n_a) (rattrapage, impôt anticipé, intérêts sur les dépôts
      d'ouverture), à 1e−12 relatif."""
    sentier = socle.sentier(0.02)
    n = TOUR_DU_LEVIER
    _, base = derouler(socle, sentier, NB_PAS_DES_DELAIS)
    mesures = {}
    lignes = []
    for nom, valeurs, ligne, signe in (("impôt des ménages (τ_H + 0,01)",
                                         {"tau_H": sentier.par.tau_H + 0.01}, "7", -1.0),
                                        ("transferts (θ_Tr = 0,001)", {"theta_Tr": 0.001}, "6",
                                         1.0)):
        _, choc = derouler(socle, sentier, NB_PAS_DES_DELAIS,
                           bloc_9=bloc_9_compose(levier_au_tour(n, **valeurs)))
        mesures[f"{nom}, ligne {ligne}"] = (_premier_ecart(base, choc, lambda p, q=ligne: p[q]),
                                            (n, 1.0))
        mesures[f"{nom}, C^plan (H5)"] = (_premier_ecart(base, choc, _plan), (n + 1, signe))
        mesures[f"{nom}, ligne 1 (H6)"] = (_premier_ecart(base, choc, lambda p: p["1"]),
                                           (n + 1, signe))
    _, t_f = derouler(socle, sentier, NB_PAS_DES_DELAIS,
                      bloc_9=bloc_9_compose(levier_au_tour(n, tau_F=0.01)))
    delta_T = t_f.pas[n]["variables"]["T_F"]
    e_b, e_c = base.pas[n]["etat"], t_f.pas[n]["etat"]
    s_f = idt.echelle_bilan(_positions(e_b), "entreprises")
    ecart_d_f = abs((e_b.D_F - e_c.D_F) - delta_T) / s_f
    gamma_e = base.pas[n + 1]["grandeurs"]["Gamma_e"]
    baisse = base.pas[n + 1]["14"] - t_f.pas[n + 1]["14"]
    attendu = delta_T * (1.0 + gamma_e + par_pas(TauxDeFlux(e_b.i_D)))
    ecart_div = abs(baisse / attendu - 1.0)
    mesures["impôt des entreprises (τ_F = 0,01), ligne 14 (F3)"] = (
        _premier_ecart(base, t_f, lambda p: p["14"]), (n + 1, -1.0))
    lignes += [f"{nom} : premier tour modifié {m[0]}, signe {m[1]:+.0f} (attendu : tour {a[0]}, "
               f"signe {a[1]:+.0f})" for nom, (m, a) in mesures.items()]
    lignes.append(f"impôt des entreprises : ΔT = {delta_T:.6e} ; D_F de clôture du tour {n} − ΔT "
                  f"à {ecart_d_f:.1e} S^F ; Div_F du tour {n + 1} − {baisse / delta_T:.12f} ΔT "
                  f"(attendu 1 + Γ^e + i_D/n_a = {attendu / delta_T:.12f}, écart "
                  f"{ecart_div:.1e})")
    publier(f"Délais des fiches 5 et 6 sur la chaîne réelle E3, E6, E5 → H6, F3, levier au tour "
            f"{n}, π* = 2 % ({ETIQUETTE})", lignes)
    for nom, (mesure, attendu_) in mesures.items():
        assert mesure == attendu_, nom
    assert delta_T > 0.0 and t_f.pas[n]["14"] == base.pas[n]["14"]
    assert ecart_d_f <= SEUIL_DELAIS and ecart_div <= SEUIL_DELAIS


def _colonne_des_menages(p, ligne):
    """Montant exécuté de la ligne `ligne` dans la colonne des ménages (signé)."""
    somme = 0.0
    for terme in cat.LIGNE[ligne].termes:
        if terme.colonne_plus == "menages":
            somme += p[f"{ligne}:termes"][terme.nom]
        elif terme.colonne_moins == "menages":
            somme -= p[f"{ligne}:termes"][terme.nom]
    return somme


LIGNES_DU_REVENU = ("5", "6", "7", "10", "11a", "14", "15")


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_theta_H_aux_deux_sens(socle, pi, publier):
    """C52 (critère 14 (c) de la fiche 9), ligne (b), publiée sans verdict, θ_H aux deux sens :
    - **part d'une vente imprévue** qui atteint les ménages : ΔDiv_F/ΔG au tour n = 5 (ligne 14
      sur ligne 2, dépense θ_G × 1,01 au seul tour n contre le contrôle apparié, moteur) ;
      repère de la maquette (fiche 9, § 3.C-4) : 0,4983 ;
    - **sur une production non vendue** (ΔYD/Δ(p·y), production marginale invendue), par appel direct
      de F3 et de H7 sur les montants du tour n du contrôle : Δy = 1e−3 y, ΔWB = UC Δy, Δ(p·y)
      = p Δy, ΔL = 0 (F2 finance la masse salariale d'une production invendue sur le
      dividende) ; F3 recalculé égal au bit à la ligne 14 avant la variation ; repère : 0 sous
      C-HS. Le rayon de la boucle de `sec:menages` refait avec les impôts n'est pas mesuré ici."""
    sentier = socle.sentier(pi)
    n = TOUR_DU_LEVIER
    _, base = derouler(socle, sentier, n + 1)
    _, g = derouler(socle, sentier, n + 1,
                    bloc_9=bloc_9_compose(choc_de_theta_G(1.01, debut=n, duree=1)))
    pb, pg = base.pas[n], g.pas[n]
    theta_vente = (pg["14"] - pb["14"]) / (pg["2"] - pb["2"])
    o = base.pas[n - 1]["etat"]
    v = pb["variables"]
    entrees = dict(D_F=o.D_F, Delta_L=pb["18"], C=pb["1"], G=pb["2"], WB=pb["5"],
                   interets_L=par_pas(TauxDeFlux(o.i_L)) * o.L,
                   i_D_pas=par_pas(TauxDeFlux(o.i_D)), T_e_F=v["T_e_F"],
                   D_etoile_F=v["D_etoile_F"])
    assert bloc_6.dividendes(**entrees) == pb["14"]
    delta_y = 1e-3 * v["y"]
    delta_WB = v["UC"] * delta_y
    div_varie = bloc_6.dividendes(**{**entrees, "WB": pb["5"] + delta_WB})
    montants = {ligne: _colonne_des_menages(pb, ligne) for ligne in LIGNES_DU_REVENU}
    yd = bloc_5.revenu_disponible(tuple(montants[ligne] for ligne in LIGNES_DU_REVENU))
    varies = {**montants, "5": montants["5"] + delta_WB,
              "14": montants["14"] + (div_varie - pb["14"])}
    yd_varie = bloc_5.revenu_disponible(tuple(varies[ligne] for ligne in LIGNES_DU_REVENU))
    theta_invendu = (yd_varie - yd) / (v["p"] * delta_y)
    publier(f"θ_H (C52), π* = {100 * pi:g} % ({ETIQUETTE} ; sans verdict)", [
        f"part de la vente imprévue ΔDiv_F/ΔG au tour {n} (moteur) : {theta_vente:.4f} "
        "(repère de la maquette : 0,4983)",
        f"θ_H sur une production non vendue, ΔYD/Δ(p·y) par appel direct de F3 et H7 : "
        f"{theta_invendu:.2e} (ΔWB/Δ(p·y) = {delta_WB / (v['p'] * delta_y):.4f}, ΔDiv_F/Δ(p·y) = "
        f"{(div_varie - pb['14']) / (v['p'] * delta_y):.4f} ; repère : 0 sous C-HS)"])


# --------------------------------------------------------------------------
# Parts non payées (critère 12, F9, P157), placement raté (P90), bornes (critère 16)
# --------------------------------------------------------------------------


def test_transferts_non_verses_par_appel_direct(socle):
    """F9 : θ_Tr > 0 (0,01) déclaré en appel direct, sur l'état résolu inchangé (θ_Tr = 0) :
    plafond de E6 large, Tr = Tr^lev et rien de non versé ; compte du Trésor ramené à la moitié
    du plan : Tr < Tr^lev, part non versée Tr^lev − Tr > 0 enregistrée (E13), Tr ≥ 0."""
    es = socle.script()
    par = dataclasses.replace(es.Parametres(), pi_cible=0.02, nu_G=socle.NU_G)
    e = es.etat_stationnaire(par)
    o = es.ouverture(e, par)
    y_pot = bloc_9.production_potentielle(o["pr"], par.U_eq, o["N_pa"])
    Tr_lev = bloc_9.transferts_vises(o["registre"][0], e["pis"], 0.01, y_pot)
    interets = e["i_CB"] / N_A * e["B"]
    Tr = bloc_9.transferts(Tr_lev, o["M_G"], e["T_H"], interets, e["G"])
    assert Tr == Tr_lev and bloc_9.part_non_payee(Tr_lev, Tr) == (Tr_lev, 0.0)
    G_plan = 0.5 * o["M_G"]
    Tr = bloc_9.transferts(Tr_lev, 0.5 * G_plan, 0.0, interets, G_plan)
    paye, non_verse = bloc_9.part_non_payee(Tr_lev, Tr)
    assert Tr == 0.0 and paye == 0.0 and non_verse == Tr_lev > 0.0


def test_perte_non_couverte_par_appel_direct(publier):
    """P157, cas (ii), par appel direct sur le grand livre : perte de la banque centrale égale à
    deux fois l'encaisse (C60, Π^CB = −20, M^{G,8a} = 10), combinée à un placement raté total
    (lignes 19a nulles), montant couvert déclaré par E13 sur max(0 ; M^{G,8a}) : le noyau exécute
    −mc ; ΔE^CB_t = −(perte non couverte)_t à 1e−12 S^CB, par les flux (V^flux) et par le stock.
    Sous-points du critère 12 (décision du mainteneur du 15/11/2026), postes publiés après chaque
    phase : intérêts sur titres de la banque (ligne 11b, 1 u.m. sur B_Bk = 100, M^G d'ouverture
    11) payés en entier en phase 6 avant la ligne 16, réduite en 8 (b) (ordre de priorité) ;
    ΔB = Σ lignes 19a (aucun intérêt capitalisé) ; D_H, D_F, M^G ≥ 0 à la clôture de chaque phase
    (aucun découvert implicite), M^G nul exactement après 8 (b)."""
    ouverture = {"D_H": 100.0, "D_F": 50.0, "L": 100.0, "B_H": 0.0, "B_Bk": 100.0, "B_CB": 0.0,
                 "Res": 2000.0, "L_CB": 0.0, "M_G": 11.0, "K": 50.0, "IN": 10.0}
    v = {cat.VALEUR_NETTE_FLUX[s]: idt.valeur_nette_stock(ouverture, s) for s in cat.SECTEURS}
    variables = {nom: 0.0 for nom in (v_.nom for v_ in schema.VARIABLES_DES_BLOCS)}
    variables.update(v_e=1.0, IN_vol=1.0, pr=1.0, K_vol=1.0, W=1.0, N=1.0, N_pa=1.0, ti=0.1)
    etat = schema.EtatPays(identifiant="A", graine=1, t=0, registre_prix=(1.0,) * 13,
                           **ouverture, **v, **variables)

    @dataclasses.dataclass(frozen=True)
    class _Cadre:
        tolerance_identite_pas: float = EPS
    gl = ouvrir_pas(etat, _Cadre())
    i_pas = par_pas(TauxDeFlux(0.12))
    Pi_CB = -i_pas * ouverture["Res"]  # −20 : i_CB > 0, Res ≫ L^CB + B_CB
    perte = 0.0 - Pi_CB
    interets_Bk = i_pas * ouverture["B_Bk"]  # 1 : M^{G,8a} = 11 − 1 = 10 = perte/2
    postes = []
    for phase in cat.PHASES:
        for ligne in cat.LIGNES_DE_LA_PHASE[phase]:
            if ligne.proposant is None:
                continue
            termes = {t.nom: 0.0 for t in ligne.termes}
            if ligne.identifiant == "11b":
                termes["iB_BBk"] = interets_Bk
            if ligne.identifiant == "12":
                termes["ires_Res"] = perte
            if ligne.identifiant == "16":
                termes["Pi_CB"] = Pi_CB
            gl.proposer(FluxPropose(ligne.identifiant, termes, ligne.proposant))
        if phase == "8b":
            mc, non_couverte = bloc_9.part_non_payee(perte, gl.position("M_G"))
            gl.declarer_montant_couvert("16", mc, "finances_publiques")
        gl.clore_phase(phase)
        postes.append((phase, {q: gl.position(q) for q in ("D_H", "D_F", "M_G", "B_H", "B_Bk",
                                                           "B_CB")}))
    assert (mc, non_couverte) == (10.0, 10.0)
    s_cb = gl.echelle("banque_centrale")
    v_flux = gl.valeur_nette_flux("banque_centrale")
    assert abs((v_flux - v["V_flux_banque_centrale"]) + non_couverte) <= SEUIL_FLUX * s_cb
    assert abs(gl.valeur_nette_stock("banque_centrale") - v_flux) <= SEUIL_FLUX * s_cb
    assert gl.montant_execute_ligne("16") == -mc
    # Critère 12 : ordre de priorité, intérêt non capitalisé, aucun découvert.
    assert cat.LIGNE["11b"].phase == "6" and cat.LIGNE["16"].phase == "8b"
    assert gl.montant_execute_ligne("11b") == interets_Bk
    for poste, ligne in EMISSIONS.items():
        assert postes[-1][1][poste] - ouverture[poste] == gl.montant_execute_ligne(ligne) == 0.0
    assert all(x[q] >= 0.0 for _, x in postes for q in PAYEURS_NON_BANCAIRES)
    assert dict(postes)["6"]["M_G"] == ouverture["M_G"] - interets_Bk
    assert dict(postes)["8b"]["M_G"] == 0.0
    publier("Perte de la banque centrale égale à deux fois l'encaisse, placement raté total "
            "(appel direct sur le grand livre ; critère 12, postes après chaque phase)", [
                " ; ".join(f"{phase} : M^G {x['M_G']:g}, D_H {x['D_H']:g}, D_F {x['D_F']:g}, "
                           f"B {x['B_H'] + x['B_Bk'] + x['B_CB']:g}" for phase, x in postes),
                f"ligne 11b payée {gl.montant_execute_ligne('11b'):g} (proposée {interets_Bk:g}) ; "
                f"ligne 16 exécutée {gl.montant_execute_ligne('16'):g} (proposée {Pi_CB:g}) ; "
                f"perte non couverte {non_couverte:g}"])


def test_impot_superieur_aux_depots_defaut_declare(socle):
    """Critère 12, cas (iii) : un impôt des ménages supérieur à leurs dépôts produit le défaut
    déclaré (`sec:finances_publiques-caisse`) : arrêt typé du noyau (`DefautComptable`) à la
    clôture de la phase 6, contrôle de caisse des ménages ; jamais un ajustement."""
    sentier = socle.sentier(0.02)
    initial = socle.etat_initial(sentier)
    # Assiette d'ouverture × 100 : l'impôt du pas (τ_H Γ^e Y^HS_{t−1}) dépasse les dépôts
    # d'ouverture (36 impôts du sentier) augmentés des revenus du pas.
    etat = dataclasses.replace(initial, Y_HS_m1=100.0 * initial.Y_HS_m1)
    with pytest.raises(DefautComptable) as defaut:
        derouler(socle, sentier, 1, initial=etat)
    d = defaut.value
    assert (d.t, d.phase, d.secteur, d.moyen, d.ligne) == (0, "6", "menages", "D_H", "7")
    assert d.regle == "eq:noyau-caisse-nette" and d.lignes_debitrices == ("7",)
    assert d.position_debut > 0.0 > d.position_fin


# Critère 12 (`sec:finances_publiques-conditions`, « Parts non payées » ; fiche 9, § 9.6) :
# payeurs non bancaires et leur secteur, lecture nette du contrôle de caisse (ε S du payeur à
# l'ouverture, `eq:noyau-caisse-nette`) ; la banque paie en réserves, dont le découvert intra-pas
# est couvert en 8 (c) (Res_{t+1} ≥ 0 strict en phase 9, `eq:noyau-reserves-cloture`).
PAYEURS_NON_BANCAIRES = {"D_H": "menages", "D_F": "entreprises", "M_G": "etat"}
# Lignes 19a et poste de titres qu'elles font varier (19b sans proposant au socle).
EMISSIONS = {"B_H": "19a-ménages", "B_Bk": "19a-banque", "B_CB": "19a-BC"}


def postes_apres_chaque_phase(ouverture, clotures):
    """Postes à la clôture de chaque phase d'un pas : [(phase, positions)], reconstruits depuis
    les positions d'ouverture et les montants exécutés de chaque clôture par les variations et
    les règlements des termes du catalogue (les contreparties 17, 20 et 22 ne font que relever
    les règlements, déjà appliqués)."""
    positions = _positions(ouverture)
    rendus = []
    for phase, montants in clotures:
        for ligne, termes in montants:
            if cat.LIGNE[ligne].contrepartie:
                continue
            x = dict(termes)
            for terme in cat.LIGNE[ligne].termes:
                for poste, c in terme.variations + terme.reglement:
                    positions[poste] += c * x[terme.nom]
        rendus.append((phase, dict(positions)))
    return rendus


def controler_le_critere_12(initial, releve):
    """Critère 12 sur une trajectoire du moteur relevée par `ReleveParPhase` ; rend les mesures
    publiées : marge minimale de chaque payeur non bancaire, à son échelle, sur toutes les phases.
    - **postes après chaque phase** : reconstruits (`postes_apres_chaque_phase`), ceux de la
      phase 9 égaux au bit à l'état t + 1 ;
    - **aucun découvert implicite** : D_H, D_F, M^G ≥ −ε S du payeur à la clôture de chaque phase,
      Res ≥ 0 à la clôture de la phase 9 ;
    - **aucun intérêt capitalisé** : ΔB_H, ΔB_Bk, ΔB_CB du pas égaux aux lignes 19a-ménages,
      19a-banque, 19a-BC à 1e−12 S^G, lignes 11a à 11c égales au bit à E7 sur l'ouverture
      (i_CB/n_a fois l'encours, versés, non ajoutés au principal) ;
    - **ordre de priorité exact** (`sec:finances_publiques-caisse`) : dépense plafonnée par le seul
      compte d'ouverture, G^plan = min(max(0 ; M^G) ; G^vise) ; intérêts versés en entier ;
      transferts sur le reste, Tr = min(Tr^lev ; max(0 ; M^G + T_H − i_CB B/n_a − G^plan)),
      ligne 6 = Tr, part non versée Tr^lev − Tr ; ligne 16 en dernier, −min(|Π^CB| ;
      max(0 ; M^{G,8a})) si Π^CB < 0, Π^CB sinon ; ces formes sont recalculées ici, au bit,
      sans appeler les fonctions du bloc."""
    assert [cat.LIGNE[ligne].phase for ligne in ("2", "11a", "11b", "11c", "6", "16")] == [
        "5", "6", "6", "6", "6", "8b"]
    ouvertures = [initial] + [p["etat"] for p in releve.pas[:-1]]
    marges = dict.fromkeys(PAYEURS_NON_BANCAIRES, math.inf)
    for o, p, clotures in zip(ouvertures, releve.pas, releve.clotures, strict=True):
        v, f = p["variables"], p["etat"]
        echelles = {s: idt.echelle_bilan(_positions(o), s) for s in cat.SECTEURS}
        postes = postes_apres_chaque_phase(o, clotures)
        assert [phase for phase, _ in postes] == list(cat.PHASES)
        assert postes[-1][1] == _positions(f), p["t"]
        for _, x in postes:
            for moyen, payeur in PAYEURS_NON_BANCAIRES.items():
                marges[moyen] = min(marges[moyen], x[moyen] / echelles[payeur])
                assert x[moyen] >= -EPS * echelles[payeur], (p["t"], moyen)
        assert f.Res >= 0.0
        for poste, ligne in EMISSIONS.items():
            assert abs((getattr(f, poste) - getattr(o, poste)) - p[ligne]) <= (
                SEUIL_FLUX * echelles["etat"]), (p["t"], poste)
        i_pas = par_pas(TauxDeFlux(v["i_CB"]))
        assert (p["11a"], p["11b"], p["11c"]) == (i_pas * o.B_H, i_pas * o.B_Bk, i_pas * o.B_CB)
        interets = p["11a"] + p["11b"] + p["11c"]
        assert v["G_plan"] == min(max(0.0, o.M_G), v["G_vise"])
        assert v["Tr"] == min(v["Tr_lev"], max(0.0, o.M_G + v["T_H"] - interets - v["G_plan"]))
        assert p["6"] == v["Tr"] and v["Tr_non_verses"] == v["Tr_lev"] - v["Tr"]
        M_G_8a = dict(postes)["8a"]["M_G"]
        if v["Pi_CB"] < 0.0:
            couvert = min(-v["Pi_CB"], max(0.0, M_G_8a))
            assert p["16"] == -couvert
            assert v["perte_non_couverte"] == -v["Pi_CB"] - couvert
        else:
            assert p["16"] == v["Pi_CB"] and v["perte_non_couverte"] == 0.0
    return marges


# θ_Tr au pas 6 : Tr^lev ≈ 2,3 G, au-delà du plafond de E6 (Tr/Tr^lev de 0,45 à 0,50 aux trois
# π*, mesure publiée par le test).
TRANSFERTS_APRES_LE_PLACEMENT = 0.5


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_placement_rate_de_moitie_sur_un_tour(socle, pi, publier):
    """P90, « Placement raté » ; critère 12, cas (i) : ς_B = 0,5 au pas 5 : M^G de clôture = M^G*
    − ς_B (Em − ΔB^prim_CB) à 1e−12 S^G ; Res L^CB = 0 exactement à la clôture (B7) ; aucun arrêt,
    aucune part non payée ; au pas suivant, plafond de E1 publié (actif ou non). Sous-points du
    critère 12 (décision du mainteneur du 15/11/2026), `controler_le_critere_12`, sur cette
    trajectoire et sur une seconde où les transferts sont ouverts au seul pas 6 (θ_Tr = 0,5,
    composition dans `tests/`) : Tr réduit sous Tr^lev au pas 6, intérêts 11a à 11c payés en
    entier, part non versée enregistrée (E13)."""
    sentier = socle.sentier(pi)
    initial = socle.etat_initial(sentier)

    def part(t):
        return 0.5 if t == 5 else 0.0
    _, r = derouler(socle, sentier, 24, varsigma_B=part, observateur=ReleveParPhase())
    p = r.pas[5]
    v, f = p["variables"], p["etat"]
    attendu = v["M_G_etoile"] - 0.5 * (v["Em"] - p["19a-BC"])
    s_g = idt.echelle_bilan(_positions(r.pas[4]["etat"]), "etat")
    assert abs(f.M_G - attendu) <= SEUIL_FLUX * s_g
    assert all(q["etat"].Res * q["etat"].L_CB == 0.0 for q in r.pas)
    assert all(q["variables"]["perte_non_couverte"] == 0.0
               and q["variables"]["Tr_non_verses"] == 0.0 for q in r.pas)
    marges = controler_le_critere_12(initial, r)
    _, rt = derouler(socle, sentier, 24, varsigma_B=part, observateur=ReleveParPhase(),
                     bloc_9=bloc_9_compose(levier_au_tour(
                         6, theta_Tr=TRANSFERTS_APRES_LE_PLACEMENT)))
    vt = rt.pas[6]["variables"]
    assert vt["Tr"] < vt["Tr_lev"] and vt["Tr_non_verses"] > 0.0
    assert all(q["variables"]["Tr"] == q["variables"]["Tr_lev"] for q in rt.pas if q["t"] != 6)
    marges_tr = controler_le_critere_12(initial, rt)
    actifs = [q["t"] for q in r.pas if _actif(q)]
    publier(f"Placement raté de moitié au pas 5, π* = {100 * pi:g} % ({ETIQUETTE})", [
        f"M^G de clôture − (M^G* − ς_B (Em − ΔB^prim_CB)) = {f.M_G - attendu:.1e} u.m. "
        f"(S^G = {s_g:.3e}) ; M^G/M^G* = {f.M_G / v['M_G_etoile']:.6f}",
        "plafond de E1 actif aux pas : " + (str(actifs) if actifs else "aucun"),
        "critère 12, postes après chaque phase, marge minimale du payeur (position/S) : "
        + " ; ".join(f"{q} {x:.3e}" for q, x in marges.items()),
        f"avec θ_Tr = {TRANSFERTS_APRES_LE_PLACEMENT:g} au pas 6 : Tr/Tr^lev = "
        f"{vt['Tr'] / vt['Tr_lev']:.4f}, intérêts payés en entier ; marge minimale : "
        + " ; ".join(f"{q} {x:.3e}" for q, x in marges_tr.items())])


@pytest.mark.parametrize("nom, choc", [
    ("placement raté de moitié aux tours 1 à 12", "placement"),
    ("dépense doublée aux tours 1 à 12", "depense")])
def test_bornes_plafond_desactive_sous_douze_tours(socle, nom, choc, publier):
    """Critère 16 (bornes), π* = 2 % : sous un placement raté de moitié ou une dépense doublée aux
    tours 1 à 12, le plafond de E1 est désactivé au plus tard 12 tours après la fin du choc, sans
    réactivation : les pas où il est actif forment un intervalle d'entiers consécutifs qui
    commence au premier pas où le choc atteint E1, celui du choc pour la dépense (θ_G lu en
    phase 2 du tour même), le suivant pour le placement (ς_B agit en phase 7, M^G est lu en
    phase 2 du tour suivant) ; la dépense doublée active le plafond (au-delà de la marge de
    caisse, P158) ; aucun arrêt du noyau. Contrôle d'injection de chaque choc (#326), sans exiger
    que le placement raté de moitié active le plafond : il ne l'active à aucun pas (CV-45, avis de
    `macro` du 25/12/2026), et le délai est éprouvé sous un placement raté en totalité (#154)."""
    sentier = socle.sentier(0.02)

    def part(t):
        return 0.5 if t < TOURS_DU_CHOC else 0.0
    if choc == "placement":
        _, r = derouler(socle, sentier, 120, varsigma_B=part)
        controler_varsigma_B(r.pas, part)
        premier = 1
    else:
        _, r = derouler(socle, sentier, 120, bloc_9=bloc_9_compose(choc_de_theta_G(2.0)))
        controler_theta_G(socle, sentier, socle.etat_initial(sentier), r.pas,
                          lambda t: 2.0 if t < TOURS_DU_CHOC else 1.0)
        premier = 0
        assert any(_actif(p) for p in r.pas)
    actifs = [p["t"] for p in r.pas if _actif(p)]
    fin = TOURS_DU_CHOC - 1 + DELAI_DE_DESACTIVATION
    assert all(t <= fin for t in actifs), actifs[-5:]
    assert not actifs or actifs == list(range(premier, actifs[-1] + 1)), actifs
    publier(f"Bornes, {nom}, π* = 2 % ({ETIQUETTE})", [
        "plafond de E1 actif aux pas : " + (f"{actifs[0]} à {actifs[-1]} ({len(actifs)} pas)"
                                             if actifs else "aucun")
        + f" ; limite écrite : pas {fin}"])


# Placement raté (ς_B = 1) aux pas 5 à 7, θ_Tr composé à tous les pas : #153, critère 1.
PAS_DU_PLACEMENT_RATE_153 = (5, 6, 7)
NB_PAS_153 = 36
# Compte du Trésor vidé (#326) : S^CB de clôture du dernier pas du placement raté, rapportée à S^CB
# de l'état initial. Mesuré le 25/12/2026 : 2,0e−4 à 2,3e−3 avec le choc, 2,1 à 2,8 sans.
SEUIL_DU_TRESOR_VIDE_153 = 1e-2
# P432 (30/11/2026), correction prospective : publié avec le cas π* = 10 %, θ_Tr = 0,3.
SANS_OBJET_153 = (
    "sous-critère « montant de la ligne 20 nul au pas 7, phase 6 » : sans objet depuis P415 et "
    "P432 (correction prospective) ; ancienne prémisse : montant 0,0 exactement sous BC2 "
    "arithmétique, ligne à l'échelle de repli ; ancien verdict : tenu ; branche de repli "
    "couverte par les trois tests d'appel direct de tests/unitaires/test_noyau_grand_livre.py")


@pytest.mark.parametrize("pi, theta_Tr", [(0.02, 0.3), (0.10, 0.2), (0.10, 0.3)])
def test_tresor_vide_sans_arret_echelle_de_repli(socle, pi, theta_Tr, monkeypatch, publier):
    """#153, critère 1 (avis de `monnaie`, § 1.4, écrit avant l'essai ; ADR 0016, I) : ς_B = 1
    aux pas 5 à 7 et θ_Tr composé à tous les pas (`bloc_9_compose`) vident le compte du Trésor
    (S^CB effondrée) ; 36 pas sans aucun `ArretNoyau` (l'appel lèverait). À π* = 10 %,
    θ_Tr = 0,3 (avant le repli : `DefautComptable` au pas 7, phase 6, ligne 20, S = 0) : la
    porte ΔH de la ligne 20 au pas 7, phase 6, est contrôlée à min(S^Bk, S^CB) de l'ouverture
    du pas 7, > 0, avec |résidu| ≤ ε S. Le sous-critère « montant de la ligne 20 nul » est
    **sans objet depuis P415 et P432** (correction prospective, décision du mainteneur du
    30/11/2026) : sous BC2 arithmétique, le montant valait 0,0 exactement et la ligne prenait
    l'échelle de repli (tenu) ; sous BC2 en log, il vaut un arrondi (−2,8e−17 mesuré), et la
    ligne prend l'échelle ordinaire, de même valeur. La branche de repli de
    `_echelle_de_ligne` est couverte par les trois tests d'appel direct
    `…echelle_de_repli…` de `tests/unitaires/test_noyau_grand_livre.py`. θ_Tr ≥ 0,35 exclu à
    l'écriture du critère de #153, l'identité cumulée s'arrêtant alors sous échelle
    effondrée ; levé par #195 (ADR 0017), ce banc est jugé dans `test_echelle_effondree.py`.
    À l'ancienne règle (échelle nulle sans repli), seul le cas 10 %, θ_Tr = 0,3 s'arrête dans ce banc
    (mesuré par `audit`, mutant « repli absent ») : les deux autres cas sont un contrôle
    « sans arrêt », pas un témoin de régression ; l'arrêt au pas 8 que l'issue cite pour
    2 %, θ_Tr = 0,3 venait d'une configuration de J3-d2 non reproduite à cette tête.
    Contrôle du choc (#326) : ς_B et θ_Tr lus à chaque pas (θ_Tr/θ_G = Tr^lev/G^visé), et S^CB à la
    clôture du pas 7 sous `SEUIL_DU_TRESOR_VIDE_153` fois celle de l'état initial."""
    controles = []
    origine = idt.verifier_identites

    def espion(regle, residus, echelles, objets, epsilon, flux_bruts, *, t, phase):
        if (t, phase, regle.nom) == (7, "6", idt.VARIATION_MONNAIE_CENTRALE.nom):
            controles.extend((o[1], r, s) for r, s, o in zip(residus, echelles, objets,
                                                             strict=True))
        return origine(regle, residus, echelles, objets, epsilon, flux_bruts, t=t, phase=phase)
    monkeypatch.setattr(idt, "verifier_identites", espion)
    sentier = socle.sentier(pi)

    def part(t):
        return 1.0 if t in PAS_DU_PLACEMENT_RATE_153 else 0.0
    etat, r = derouler(
        socle, sentier, NB_PAS_153, observateur=ReleveParPhase(),
        bloc_9=bloc_9_compose(lambda t, table: varier(table, theta_Tr=theta_Tr)),
        varsigma_B=part)
    assert etat.t == NB_PAS_153
    controler_varsigma_B(r.pas, part)
    theta_G = socle.parametres_du_sentier(sentier).finances_publiques.theta_G
    for p in r.pas:
        theta_Tr_lu = theta_G * p["variables"]["Tr_lev"] / p["variables"]["G_vise"]
        assert abs(theta_Tr_lu / theta_Tr - 1.0) <= SEUIL_D_INJECTION, (
            "θ_Tr non injecté", p["t"], theta_Tr_lu)
    s_cb_vide, s_cb_initiale = (
        idt.echelle_bilan(_positions(x), "banque_centrale")
        for x in (r.pas[PAS_DU_PLACEMENT_RATE_153[-1]]["etat"], socle.etat_initial(sentier)))
    assert s_cb_vide <= SEUIL_DU_TRESOR_VIDE_153 * s_cb_initiale, (
        "compte du Trésor non vidé", s_cb_vide, s_cb_initiale)
    ouverture_7 = _positions(r.pas[6]["etat"])
    s_cb = idt.echelle_bilan(ouverture_7, "banque_centrale")
    attendue = min(idt.echelle_bilan(ouverture_7, "banque"), s_cb)
    (porte,) = [(residu, s) for ligne, residu, s in controles if ligne == "20"]
    montants = dict(next(m for ph, m in r.clotures[7] if ph == "6"))
    if (pi, theta_Tr) == (0.10, 0.3):
        assert porte[1] == attendue > 0.0
        assert abs(porte[0]) <= CADRE.tolerance_identite_pas * porte[1]
    publier(f"#153, Trésor vidé, π* = {100 * pi:g} %, θ_Tr = {theta_Tr:g} ({ETIQUETTE})", [
        f"{NB_PAS_153} pas sans arrêt ; pas 7, phase 6, ligne 20 : montant "
        f"{sum(x for _, x in montants['20']):.3e}, échelle {porte[1]:.3e} "
        f"(min(S^Bk, S^CB) = {attendue:.3e}, S^CB = {s_cb:.3e}), "
        f"|résidu|/S = {abs(porte[0]) / porte[1]:.2e}"]
        + ([SANS_OBJET_153] if (pi, theta_Tr) == (0.10, 0.3) else []))


# --------------------------------------------------------------------------
# Positivité des titres de la banque sous un excédent public durable (#148)
# --------------------------------------------------------------------------

NB_PAS_148 = 48  # quatre ans : un an de marge après le passage sous zéro (tour 37, 24/12/2026)
FACTEUR_148 = 0.5  # θ_G × 0,5 à tous les pas


@pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason="#148 : B_Bk ≥ 0 déclarée sans contrôle (sec:finances_publiques-conditions) ; arrêt typé "
           "ou mécanisme à trancher avant l'ouverture des leviers du J4 (CV-15, 24/12/2026)")
def test_titres_de_la_banque_jamais_negatifs_sous_un_excedent_public_durable(socle):
    """Propriété attendue (#148 ; `sec:finances_publiques-conditions`) : quand un excédent durable
    fait racheter la dette, aucun état rendu par le moteur ne porte un encours de titres de la
    banque négatif, qu'un mécanisme borne le rachat ou qu'un arrêt typé, qui nomme les titres,
    refuse le pas. Scénario : π* = 0, dépense visée divisée par deux à tous les pas. Zéro lu
    relativement à l'échelle du bilan de la banque, −ε S^Bk.

    Seule la violation de la propriété vaut échec attendu (`AssertionError`) : un scénario sans
    rachat net, ou un arrêt d'une autre cause, est un échec franc (`pytest.fail`)."""
    sentier, releve, arret = socle.sentier(0.0), Releve(), None
    try:
        derouler(socle, sentier, NB_PAS_148, observateur=releve,
                 bloc_9=bloc_9_compose(choc_de_theta_G(FACTEUR_148, duree=NB_PAS_148)))
    except (ArretNoyau, ArretMoteur) as e:
        arret = e
    if arret is not None and "B_Bk" not in f"{arret} {vars(arret)}":
        pytest.fail(f"arrêt sans rapport avec les titres de la banque : {arret!r}")
    if not any(p["variables"]["Em"] < 0.0 for p in releve.pas):
        pytest.fail("scénario sans rachat net : la propriété n'est pas éprouvée")
    negatifs = [(p["t"], p["etat"].B_Bk) for p in releve.pas
                if p["etat"].B_Bk < -EPS * idt.echelle_bilan(_positions(p["etat"]), "banque")]
    assert not negatifs, f"premier encours négatif (pas, B_Bk) : {negatifs[0]}"


# --------------------------------------------------------------------------
# Couverture sur le moteur (F6, F7)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_couverture_d_un_choc_de_taux_au_tour_n(socle, pi):
    """F6 : r̂* relevé de 0,01 dans l'état d'ouverture (i_CB du tour relevé de Δ), contre le
    contrôle : au tour n seul, Div_Bk (ligne 15) varie de Δ (B_Bk + Res − L^CB)/n_a, T^cou reprend
    Δ A/n_a, A = B − M^G − E^CB, et le revenu disponible des ménages ne varie pas (B_H = 0), à
    1e−12 relatif ; les autres revenus des ménages sont inchangés au bit. Critère de la décision
    du mainteneur du 04/10/2026 (`sec:finances_publiques-conditions`, « Couverture ») : assiette
    Y^HS écrite en phase 7 du tour 1 (E12) égale à celle du contrôle, et part au barème de
    l'impôt du tour 2, τ_H Γ^e_2 Y^HS_1 (E3), inchangée, à 1e−12 relatif, sur deux pas."""
    sentier = socle.sentier(pi)
    initial = socle.etat_initial(sentier)
    _, c = derouler(socle, sentier, 2)
    _, s = derouler(socle, sentier, 2,
                    initial=dataclasses.replace(initial, r_hat_etoile=initial.r_hat_etoile + 0.01))
    pc, ps = c.pas[0], s.pas[0]
    delta = par_pas(TauxDeFlux(ps["variables"]["i_CB"] - pc["variables"]["i_CB"]))
    o = initial
    A = o.B_H + o.B_Bk + o.B_CB - o.M_G - (o.B_CB + o.L_CB - o.Res - o.M_G)
    d_div = ps["15"] - pc["15"]
    d_cou = ps["variables"]["T_cou"] - pc["variables"]["T_cou"]
    assert abs(d_div / (delta * (o.B_Bk + o.Res - o.L_CB)) - 1.0) <= SEUIL_FLUX
    assert abs(d_cou / (delta * A) - 1.0) <= SEUIL_FLUX
    assert abs(ps["etat"].YD_m1 / pc["etat"].YD_m1 - 1.0) <= SEUIL_FLUX
    for ligne in ("5", "6", "10", "11a", "14"):
        assert ps[f"{ligne}:termes"] == pc[f"{ligne}:termes"], ligne
    assert abs(ps["etat"].Y_HS_m1 / pc["etat"].Y_HS_m1 - 1.0) <= SEUIL_FLUX
    tau_H = socle.parametres_du_sentier(sentier).finances_publiques.tau_H
    bareme_c = tau_H * c.pas[1]["grandeurs"]["Gamma_e"] * c.pas[0]["etat"].Y_HS_m1
    bareme_s = tau_H * s.pas[1]["grandeurs"]["Gamma_e"] * s.pas[0]["etat"].Y_HS_m1
    assert abs(bareme_s / bareme_c - 1.0) <= SEUIL_FLUX
    # La part au barème est bien celle de l'impôt exécuté du tour 2 : T_H − T^cou (E3).
    for r, bareme in ((c, bareme_c), (s, bareme_s)):
        v2 = r.pas[1]["variables"]
        assert abs((v2["T_H"] - v2["T_cou"]) / bareme - 1.0) <= SEUIL_FLUX


# Hausse de taux d'un point pendant 12 tours sous φ ∈ {0 ; 1} (#171, n°6 ; fiche 9, Q2, table φ ;
# critère écrit avant l'essai par `monnaie`, décision P275). Configuration (A) du critère 15 de la
# fiche 8 : règle de taux en vigueur, taux décidé = prescription + 1 point aux tours 1 à 12,
# action intégrale jamais réinitialisée. Les colonnes φ ∈ {0,1 ; 0,25 ; 0,5} sont hors du domaine
# du levier (M33) et renvoyées à #111 : non mesurées.
HAUSSE_DE_TAUX = 0.01
PAS_DE_P36 = 35  # tour 36 = pas 35 (tour k = pas k − 1, `sec:cadre-calendrier`)


def _hausse_de_taux_d_un_point(socle, sentier, tables, desaccord=()):
    """Contrôle et trajectoire choquée, mêmes tables, depuis `socle.etat_initial`, sur
    `PAS_DE_P36` + 1 pas ; injection par composition sur l'état d'ouverture : r̂* += Δ à
    l'ouverture du pas 0, retiré à l'ouverture du pas 12, Δ = 0,01/(1 + π*), d'où +0,01 exact
    sur (1 + r̂*)(1 + π*) dans BC1. BC2 étant additive en r̂*, la composante Δ se conserve sous
    l'action intégrale, qui n'est pas réinitialisée. `desaccord` : comme `derouler`. Rend (relevé du
    contrôle, relevé du choc, Δ, arrêt du choc ou None)."""
    initial = socle.etat_initial(sentier)
    delta = HAUSSE_DE_TAUX / (1.0 + initial.pi_etoile)
    _, c = derouler(socle, sentier, PAS_DE_P36 + 1, parametres=tables, desaccord=desaccord)
    o = assembler(socle, sentier, parametres=tables, desaccord=desaccord)
    s = Releve()
    etat, arret = initial, None
    try:
        for t in range(PAS_DE_P36 + 1):
            if t in (0, TOURS_DU_CHOC):
                signe = 1.0 if t == 0 else -1.0
                etat = dataclasses.replace(etat, r_hat_etoile=etat.r_hat_etoile + signe * delta)
            etat = ordo.executer_pas(etat, assemblage.entrees_du_tour(), o, s)
    except (RefusDuMoteur, DefautComptable) as refus:
        arret = f"non mesurable (arrêt au pas {len(s.pas)} : {refus})"
    assert [p["t"] for p in s.pas] == list(range(len(s.pas)))
    return c, s, delta, arret


def _verifier_l_injection(c, s, initial, delta, a_pi):
    """Assertions du banc (critère de `monnaie`), à 1e−12 relatif : pas 0, i_CB choqué − contrôle
    = 0,01 ; pas 1 à 11, i_CB = BC1 sur l'ouverture choquée avec r̂* − Δ, + 0,01 ; pas 12,
    i_CB = BC1 sur l'ouverture (Δ retiré)."""
    d0 = s.pas[0]["variables"]["i_CB"] - c.pas[0]["variables"]["i_CB"]
    assert abs(d0 / HAUSSE_DE_TAUX - 1.0) <= SEUIL_NUL, d0
    ouvertures = [initial] + [p["etat"] for p in s.pas[:-1]]
    for t in range(1, TOURS_DU_CHOC + 1):
        o, i_cb = ouvertures[t], s.pas[t]["variables"]["i_CB"]
        # État de fin du pas t − 1 : il porte encore Δ aux pas 1 à 12 ; au pas 12, Δ est retiré
        # à l'ouverture exécutée, et la prescription est lue sans hausse.
        hausse = HAUSSE_DE_TAUX if t < TOURS_DU_CHOC else 0.0
        attendu = taux_indique_par_la_regle(o.r_hat_etoile - delta, o.pi_etoile,
                                            registre.glissement(o.registre_prix), a_pi) + hausse
        assert abs(i_cb / attendu - 1.0) <= SEUIL_NUL, (t, i_cb, attendu)


@pytest.mark.parametrize("pi", [0.02, 0.10])
def test_p36_d_une_hausse_de_taux_aux_deux_valeurs_de_phi(socle, pi, publier):
    """#171, n°6 (fiche 9, Q2, table φ, colonnes φ ∈ {0 ; 1} ; critère écrit avant l'essai par
    `monnaie`, décision P275) : P_36 = 100 (p^choc_36/p^contrôle_36 − 1), en %, p = indice des
    prix du tour (phase 5), au tour 36 (pas 35), contre le contrôle apparié (même état initial
    résolu, mêmes tables T1, sans choc), choc (A) du critère 15 de la fiche 8 injecté par
    `_hausse_de_taux_d_un_point`. Propriétés : (1) φ = 1 : P_36 < 0 ; (2) P_36(φ = 0) >
    P_36(φ = 1) ; (3) publiés sans verdict : P_36 aux deux φ, écart de r̂* (choqué − contrôle) à
    l'ouverture du pas 35. Un arrêt du moteur sous φ = 0 avant le pas 35 est publié « non
    mesurable », sans verdict sur (2). L'écart 10 % − 2 % se lit sur les deux publications."""
    sentier = socle.sentier(pi)
    initial = socle.etat_initial(sentier)
    a_pi = socle.parametres_du_sentier(sentier).banque_centrale.a_pi
    mesures, lignes = {}, []
    for phi, tables in ((1.0, socle.parametres_du_sentier(sentier)),
                        (0.0, _sous_phi_nul(socle, sentier))):
        assert tables.finances_publiques.phi == phi
        c, s, delta, arret = _hausse_de_taux_d_un_point(socle, sentier, tables,
                                                        () if phi == 1.0 else ("phi",))
        if arret is not None:
            assert phi == 0.0, arret  # sous φ = 1, un arrêt n'est pas une mesure admise
            mesures[phi] = None
            lignes.append(f"φ = {phi:g} : P_36 {arret}")
            continue
        _verifier_l_injection(c, s, initial, delta, a_pi)
        assert s.pas[PAS_DE_P36]["t"] == c.pas[PAS_DE_P36]["t"] == PAS_DE_P36
        p36 = 100.0 * (s.pas[PAS_DE_P36]["variables"]["p"]
                       / c.pas[PAS_DE_P36]["variables"]["p"] - 1.0)
        d_r_hat = s.pas[PAS_DE_P36 - 1]["etat"].r_hat_etoile - c.pas[PAS_DE_P36 - 1][
            "etat"].r_hat_etoile
        mesures[phi] = p36
        lignes.append(f"φ = {phi:g} : P_36 = {p36:+.3f} % ({p36:+.6e}) ; r̂* choqué − contrôle à "
                      f"l'ouverture du pas {PAS_DE_P36} = {d_r_hat:+.4e} par an")
    publier(f"P_36 d'une hausse de taux d'un point aux tours 1 à 12, π* = {100 * pi:g} % "
            f"({ETIQUETTE} ; table T1 ; #171, n°6)", lignes)
    assert mesures[1.0] < 0.0, mesures  # (1) : un échec est une condition d'arrêt, pas un xfail
    if mesures[0.0] is not None:
        assert mesures[0.0] > mesures[1.0], mesures  # (2)


def test_ligne_11c_egale_au_premier_terme_de_pi_cb(socle):
    """F7 : sous θ_CB = 0,5 (B_CB > 0), la ligne 11c (E7) égale au bit le premier terme de Π^CB
    (BC6, i_B B_CB/n_a), à chaque pas."""
    sentier = socle.sentier(0.02, theta_CB=0.5)
    initial = socle.etat_initial(sentier)
    _, r = derouler(socle, sentier, 24)
    ouvertures = [initial] + [p["etat"] for p in r.pas[:-1]]
    assert initial.B_CB > 0.0
    for o, p in zip(ouvertures, r.pas):
        assert p["11c"] == par_pas(TauxDeFlux(p["variables"]["i_CB"])) * o.B_CB


# --------------------------------------------------------------------------
# C59 : neutralité de ν_G et de θ_CB (P156, P160)
# --------------------------------------------------------------------------


def _reelles(p, o):
    """Grandeurs réelles et revenus non financiers comparés par C59 : production, prix, taux,
    salaires, dividende des entreprises, revenu disponible, dette consolidée/(n_a PIB)."""
    v = p["variables"]
    pib = p["1"] + p["2"] + p["3"] + p["4"]
    e_cb = o.B_CB + o.L_CB - o.Res - o.M_G
    return {"y": v["y"], "p": v["p"], "i_CB": v["i_CB"], "WB": p["5"], "Div_F": p["14"],
            "YD": p["etat"].YD_m1,
            "dette consolidée/(n_a PIB)": (o.B_H + o.B_Bk + o.B_CB - o.M_G - e_cb) / (N_A * pib)}


def _ecart_c59(socle, ref, autre, initiaux):
    pires = {}
    for t, (a, b) in enumerate(zip(ref.pas, autre.pas, strict=True)):
        oa = initiaux[0] if t == 0 else ref.pas[t - 1]["etat"]
        ob = initiaux[1] if t == 0 else autre.pas[t - 1]["etat"]
        xa, xb = _reelles(a, oa), _reelles(b, ob)
        for cle in xa:
            pires[cle] = max(pires.get(cle, 0.0), abs(xb[cle] / xa[cle] - 1.0))
    return pires


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_c59_neutralite_de_nu_G(socle, pi, publier):
    """C59 (P156) : ν_G ∈ {1,1 ; 1,2} contre la référence 1,15, chacun depuis son état résolu,
    720 pas : production, prix, taux, revenus non financiers et dette consolidée égaux à 1e−10
    relatif. (L'écart de M^G, B_Bk et L^CB à Δν_G PB se juge sur la marche de ν_G, où PB est
    commun aux deux trajectoires : `test_c59_marche_de_nu_G_en_cours_de_trajectoire`.)"""
    ref_s = socle.sentier(pi)
    _, ref = derouler(socle, ref_s, NB_PAS)
    lignes = []
    for nu_G in (1.1, 1.2):
        s = socle.sentier(pi, nu_G=nu_G)
        _, autre = derouler(socle, s, NB_PAS)
        pires = _ecart_c59(socle, ref, autre, (socle.etat_initial(ref_s), socle.etat_initial(s)))
        assert max(pires.values()) <= SEUIL_C59_TRAJECTOIRE, pires
        lignes.append(f"ν_G = {nu_G:g} : max relatif sur 720 pas " + " ; ".join(
            f"{c} {x:.1e}" for c, x in pires.items()))
    publier(f"C59, neutralité de ν_G, π* = {100 * pi:g} % ({ETIQUETTE})", lignes)


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_c59_neutralite_de_theta_CB(socle, pi, publier):
    """C59 et « Neutralité de s_CB » de la fiche 8 (P160) : θ_CB ∈ {0,05 ; 0,5} contre 0, 720 pas :
    allocations (production, prix, taux, revenus, dette consolidée) égales à 1e−10 relatif ; à la
    clôture de 8c, Res = max(0 ; B_CB − M^G − E^CB) et L^CB = max(0 ; M^G + E^CB − B_CB) à
    ε S^CB."""
    ref_s = socle.sentier(pi)
    _, ref = derouler(socle, ref_s, NB_PAS)
    lignes = []
    for theta_CB in (0.05, 0.5):
        s = socle.sentier(pi, theta_CB=theta_CB)
        initial = socle.etat_initial(s)
        _, autre = derouler(socle, s, NB_PAS)
        pires = _ecart_c59(socle, ref, autre, (socle.etat_initial(ref_s), initial))
        assert max(pires.values()) <= SEUIL_C59_TRAJECTOIRE, pires
        pire_bc = 0.0
        for p in autre.pas:
            f = p["etat"]
            e_cb = getattr(f, cat.VALEUR_NETTE_FLUX["banque_centrale"])
            s_cb = idt.echelle_bilan(_positions(f), "banque_centrale")
            pire_bc = max(pire_bc, abs(f.Res - max(0.0, f.B_CB - f.M_G - e_cb)) / s_cb,
                          abs(f.L_CB - max(0.0, f.M_G + e_cb - f.B_CB)) / s_cb)
        assert pire_bc <= EPS
        lignes.append(f"θ_CB = {theta_CB:g} : max relatif sur 720 pas " + " ; ".join(
            f"{c} {x:.1e}" for c, x in pires.items())
            + f" ; Res et L^CB à leur forme exacte : {pire_bc:.1e} S^CB")
    publier(f"C59, neutralité de θ_CB (et de s_CB, P160), π* = {100 * pi:g} % ({ETIQUETTE})",
            lignes)


def test_c59_marche_de_nu_G_en_cours_de_trajectoire(socle, publier):
    """C59 (P156) : ν_G porté de 1,15 à 1,2 au pas 360, π* = 2 % : grandeurs réelles et revenus
    non financiers égaux au contrôle à 1e−10 relatif sur 720 pas ; à la clôture du pas 360, M^G,
    B_Bk et L^CB écartés du contrôle de Δν_G PB_360 à 1e−12 S (PB commun : ouverture identique)."""
    sentier = socle.sentier(0.02)
    _, ref = derouler(socle, sentier, NB_PAS)

    def marche(t, table):
        return varier(table, nu_G=1.2) if t >= 360 else table
    _, autre = derouler(socle, sentier, NB_PAS, bloc_9=bloc_9_compose(marche))
    initial = socle.etat_initial(sentier)
    pires = _ecart_c59(socle, ref, autre, (initial, initial))
    assert max(pires.values()) <= SEUIL_C59_TRAJECTOIRE, pires
    a, b = ref.pas[360], autre.pas[360]
    PB = a["2"] + a["6"] + a["11a"] + a["11b"] + a["11c"]
    assert PB == b["2"] + b["6"] + b["11a"] + b["11b"] + b["11c"]
    delta = (1.2 - socle.NU_G) * PB
    s_ref = max(idt.echelle_bilan(_positions(ref.pas[359]["etat"]), q) for q in cat.SECTEURS)
    ecarts = {q: (getattr(b["etat"], q) - getattr(a["etat"], q)) - delta
              for q in ("M_G", "B_Bk", "L_CB")}
    assert all(abs(x) <= SEUIL_FLUX * s_ref for x in ecarts.values()), ecarts
    publier(f"C59, marche de ν_G 1,15 → 1,2 au pas 360, π* = 2 % ({ETIQUETTE})", [
        "max relatif sur 720 pas : " + " ; ".join(f"{c} {x:.1e}" for c, x in pires.items()),
        "écarts de M^G, B_Bk, L^CB à Δν_G PB_360 (/S) : " + " ; ".join(
            f"{q} {x / s_ref:.1e}" for q, x in ecarts.items())])


# --------------------------------------------------------------------------
# Reprise (critère 2), publications (b)
# --------------------------------------------------------------------------


class Empreinte:
    def __init__(self):
        self.evenements = []

    def relever(self, e):
        self.evenements.append(e)


def test_reprise_exacte_sous_phi_nul_et_placement_rate(socle):
    """Critère 2 (phases et empreinte) : reprise exacte, y compris sous φ = 0 et ς_B ≠ 0 :
    sauvegarde v6 rechargée aux pas 1 et 30 d'une trajectoire de 60 pas (ς_B = 0,3 aux pas 10 à
    40) ; clôtures et états identiques au bit à ceux de la trajectoire continue."""
    sentier = socle.sentier(0.02)
    tables = socle.parametres_du_sentier(sentier)
    tables = dataclasses.replace(tables, finances_publiques=varier(tables.finances_publiques,
                                                                   phi=0.0))

    def part(t):
        return 0.3 if 10 <= t <= 40 else 0.0
    continu = Empreinte()
    fin, _ = derouler(socle, sentier, 60, parametres=tables, varsigma_B=part,
                      observateur=continu, desaccord=("phi",))
    # Contrôle d'injection (#326) : ς_B du pas, sur la trajectoire continue.
    assert [dict(e.variables_du_pas)["varsigma_B"] for e in continu.evenements
            if type(e) is FinDePas] == [part(t) for t in range(60)]
    for k in (1, 30):
        avant, apres = Empreinte(), Empreinte()
        milieu, _ = derouler(socle, sentier, k, parametres=tables, varsigma_B=part,
                             observateur=avant, desaccord=("phi",))
        document = sauvegarder([milieu])
        assert b'"version": 6' in document and b'"Y_HS_m1"' in document
        repris, = charger(document)
        assert repris == milieu
        fin_reprise, _ = derouler(socle, sentier, 60 - k, initial=repris, parametres=tables,
                                  varsigma_B=part, observateur=apres)
        assert sauvegarder([fin_reprise]) == sauvegarder([fin]), k
        assert avant.evenements + apres.evenements == continu.evenements, k


def _sous_phi_nul(socle, sentier):
    tables = socle.parametres_du_sentier(sentier)
    return dataclasses.replace(tables, finances_publiques=varier(tables.finances_publiques,
                                                                 phi=0.0))


def _ecarts_de_taux_sous_phi_nul(socle, sentier, facteur, nb_pas):
    """Choc θ_G × `facteur` aux tours 1 à 12 contre un contrôle apparié, tous deux sous φ = 0 :
    (Δi_CB signé par pas, choqué moins contrôle, sur les pas relevés de la trajectoire choquée,
    arrêt publié)."""
    (ecarts, arret), = _ecarts_apparies_sous_phi_nul(socle, sentier, (facteur,), nb_pas)
    return ecarts, arret


def _ecarts_apparies_sous_phi_nul(socle, sentier, facteurs, nb_pas):
    """Comme `_ecarts_de_taux_sous_phi_nul`, un passage choqué par facteur de `facteurs`, tous
    appariés au même contrôle sans choc sous φ = 0, déroulé une fois (déterministe : un contrôle
    par passage donnerait la même série au bit) : liste de (Δi_CB, arrêt publié)."""
    tables = _sous_phi_nul(socle, sentier)
    _, c = derouler(socle, sentier, nb_pas, parametres=tables, desaccord=("phi",))
    assert [p["t"] for p in c.pas] == list(range(len(c.pas)))
    rendus = []
    for facteur in facteurs:
        s = Releve()
        arret = f"aucun arrêt sur {nb_pas} pas"
        try:
            derouler(socle, sentier, nb_pas, parametres=tables, observateur=s, desaccord=("phi",),
                     bloc_9=bloc_9_compose(choc_de_theta_G(facteur)))
        except (RefusDuMoteur, DefautComptable) as refus:
            # Divergence de la boucle sous φ = 0 (régime explosif déclaré, `sec:finances_
            # publiques-impots`) : la trajectoire choquée sort d'un domaine ; fait publié, sans
            # verdict.
            arret = f"arrêt au pas {len(s.pas)} : {refus}"
        # Rang k de la série = pas t = k de la trajectoire choquée (tour k + 1, `sec:cadre-
        # calendrier`) : les deux trajectoires partent de l'état initial, pas 0 (#171, n°4).
        assert [p["t"] for p in s.pas] == list(range(len(s.pas)))
        controler_theta_G(socle, sentier, socle.etat_initial(sentier), s.pas,
                          lambda t, f=facteur: f if t < TOURS_DU_CHOC else 1.0)
        rendus.append(([b["variables"]["i_CB"] - a["variables"]["i_CB"]
                        for a, b in zip(c.pas, s.pas)], arret))
    return rendus


# Identification de la racine dominante sur la série Δi_CB du moteur (#166 ; critère des tests C62
# précisé avant l'essai, décision M34, feuille de route § 1) : prédiction linéaire (méthode de
# Prony), x_t = a_1 x_{t−1} + a_2 x_{t−2} ajusté par moindres carrés, racines de
# z² − a_1 z − a_2. Elle remplace le rapport de maxima sur des fenêtres, qui suppose une racine
# dominante réelle et mesure la phase d'une paire complexe lente, non son module
# (`docs/blocs/calibration.md` § 3.13.2). Fenêtre : seconde moitié des pas où |Δi_CB| n'a pas
# crû de plus de `CROISSANCE_LINEAIRE` fois son maximum des `PAS_D_AMPLITUDE` premiers pas (choc
# et suites immédiates), pour rester dans le régime linéaire et laisser s'éteindre les racines
# dominées. Ordre 2 et facteur 30, mesurés à ζ = 8 sur la série du choc de 1e−6, à l'état E1
# (`8df010b` : ϑ = 0,10, ν_H = 1, λ_w = 1) : à π* = 10 %, la racine identifiée vaut 1,0096618 au
# facteur 30 et reste à 3e−6 près jusqu'au facteur 200 (1,0096651, max |Δi_CB| de la fenêtre
# 9,4e−5) ; au facteur 300, l'harmonique de la non-linéarité (≈ λ²) l'emporte (1,0155), et 1,0203
# au facteur 1 000 : marge d'environ ×6,7 ; à π* = 2 %, la fenêtre n'atteint aucun de ces facteurs
# sur 2 700 pas (1,0000351 partout). Remesuré à la table T1 (rang 8 de la calibration, #166) : à
# π* = 10 %, 1,0082166 au facteur 30 (pas 270 à 540), 1,0082170 à 100, 1,0082175 à 200, 1,0082180
# à 300 (max |Δi_CB| de la fenêtre 6,5e−5), puis 1,01858 au facteur 1 000 (pas 484 à 968) : marge
# d'environ ×10 ; à π* = 2 %, aucun facteur atteint sur 2 700 pas (1,0008907 partout).
ORDRE_PRONY = 2
PAS_D_AMPLITUDE = 24
CROISSANCE_LINEAIRE = 30.0
PAS_MINIMAL_DE_LA_FENETRE = 60


class Identification(NamedTuple):
    """Résultat de `racine_dominante` : racine (None si aucune), fenêtre [debut ; fin[, résidu
    relatif de l'ajustement, motif du refus (None si une racine est identifiée)."""

    racine: complex | None
    debut: int | None
    fin: int | None
    residu: float | None
    motif: str | None


def _sans_racine(motif):
    return Identification(None, None, None, None, motif)


def racine_dominante(ecarts):
    """Racine dominante de la série signée `ecarts` (Prony, ordre 2, fenêtre ci-dessus), de plus
    grand module et d'argument ≥ 0. Aucune racine, avec son motif, si la série compte moins de
    `PAS_D_AMPLITUDE` pas, si l'amplitude de référence est nulle ou non finie, si la fenêtre
    compte moins de `PAS_MINIMAL_DE_LA_FENETRE` pas, si son maximum est nul ou non fini, ou si
    la cible de l'ajustement (fenêtre privée de ses `ORDRE_PRONY` premiers pas) est de norme
    nulle : le résidu relatif n'y est pas défini (#172)."""
    x = np.asarray(ecarts, dtype=float)
    if len(x) < PAS_D_AMPLITUDE:
        return _sans_racine(f"série de {len(x)} pas, moins de {PAS_D_AMPLITUDE}")
    reference = float(np.max(np.abs(x[:PAS_D_AMPLITUDE])))
    if not (math.isfinite(reference) and reference > 0.0):
        return _sans_racine(f"amplitude de référence des {PAS_D_AMPLITUDE} premiers pas nulle ou "
                            f"non finie ({reference!r})")
    au_dela = np.flatnonzero(~(np.abs(x) <= CROISSANCE_LINEAIRE * reference))
    fin = int(au_dela[0]) if au_dela.size else len(x)
    debut = fin // 2
    if fin - debut < PAS_MINIMAL_DE_LA_FENETRE:
        return _sans_racine(f"fenêtre de {fin - debut} pas (pas {debut} à {fin - 1}), moins de "
                            f"{PAS_MINIMAL_DE_LA_FENETRE}")
    return _prony_sur_la_fenetre(x, debut, fin)


def racine_sur_la_fenetre(ecarts, debut, fin):
    """Racine de la série signée `ecarts` par le même ajustement que `racine_dominante`, sur la
    fenêtre imposée [debut ; fin[ (#147, P430 : celle de la série à ε, imposée à la série à
    ε/10). Aucune racine, avec son motif, si la série s'arrête avant `fin`, si la fenêtre compte
    moins de `PAS_MINIMAL_DE_LA_FENETRE` pas, ou dans les cas de `racine_dominante` propres à la
    fenêtre (maximum nul ou non fini, cible de norme nulle)."""
    x = np.asarray(ecarts, dtype=float)
    if len(x) < fin:
        return _sans_racine(f"série de {len(x)} pas, arrêtée avant la fin de la fenêtre imposée "
                            f"(pas {debut} à {fin - 1})")
    if fin - debut < PAS_MINIMAL_DE_LA_FENETRE:
        return _sans_racine(f"fenêtre de {fin - debut} pas (pas {debut} à {fin - 1}), moins de "
                            f"{PAS_MINIMAL_DE_LA_FENETRE}")
    return _prony_sur_la_fenetre(x, debut, fin)


def _prony_sur_la_fenetre(x, debut, fin):
    """Ajustement de Prony d'ordre `ORDRE_PRONY` de `x` sur [debut ; fin[ (`racine_dominante`)."""
    echelle = float(np.max(np.abs(x[debut:fin])))
    if not (math.isfinite(echelle) and echelle > 0.0):
        return _sans_racine(f"maximum de la fenêtre nul ou non fini ({echelle!r})")
    serie = x[debut:fin] / echelle
    regresseurs = np.column_stack([serie[ORDRE_PRONY - j - 1:len(serie) - j - 1]
                                   for j in range(ORDRE_PRONY)])
    cible = serie[ORDRE_PRONY:]
    norme_cible = float(np.linalg.norm(cible))
    if not norme_cible > 0.0:
        return _sans_racine(f"cible de l'ajustement de norme nulle (pas {debut + ORDRE_PRONY} à "
                            f"{fin - 1})")
    a, *_ = np.linalg.lstsq(regresseurs, cible, rcond=None)
    residu = float(np.linalg.norm(cible - regresseurs @ a) / norme_cible)
    racine = complex(max(np.roots(np.concatenate([[1.0], -a])), key=abs))
    return Identification(complex(racine.real, abs(racine.imag)), debut, fin, residu, None)


def test_racine_dominante_sur_des_series_synthetiques():
    """`racine_dominante` (#166), sur des séries de racines connues :
    - une paire complexe lente de période plus longue que la fenêtre (1,0001 ∠ ±0,2°, avec une
      racine dominée de 0,99) et une racine réelle explosive (1,01, avec 0,998) sont retrouvées
      à 1e−8 sur le module et la partie imaginaire ;
    - λᵗ + ε λ²ᵗ + 0,998ᵗ (harmonique quadratique, λ = 1,01) : la fenêtre s'arrête quand |x| a
      crû de 30 fois ; à ε = 1e−6, l'harmonique y reste petite et λ est retrouvée à 1e−5 près
      (mesuré : 1,0100011) ; à ε = 1e−2, elle déplace la racine identifiée de plus de 5e−3 vers
      λ² (mesuré : 1,0178), limite de la méthode hors du régime linéaire ;
    - aucune racine, motif à l'appui, pour une série vide ou trop courte, une amplitude de
      référence nulle ou non finie, une fenêtre trop courte (croissance rapide, ou pas non fini
      qui l'arrête), un maximum de fenêtre nul, une cible de l'ajustement de norme nulle (fenêtre
      non nulle sur ses seuls `ORDRE_PRONY` premiers pas : résidu 0/0, NaN avant #172)."""
    t = np.arange(NB_PAS_LINEAIRE)
    paire = 1.0001 * np.exp(1j * math.radians(0.2))
    for serie, attendue in (((paire ** t).real + 0.5 * 0.99 ** t, paire),
                            (1e-6 * (1.01 ** t + 0.998 ** t), complex(1.01, 0.0))):
        r = racine_dominante(serie)
        assert r.motif is None
        assert abs(abs(r.racine) - abs(attendue)) <= 1e-8
        assert abs(r.racine.imag - attendue.imag) <= 1e-8
        assert 0 < r.debut < r.fin <= len(serie) and r.residu <= 1e-6
    lam = 1.01
    r = racine_dominante(lam ** t + 1e-6 * lam ** (2 * t) + 0.998 ** t)
    assert r.motif is None and abs(r.racine - lam) <= 1e-5, r
    r = racine_dominante(lam ** t + 1e-2 * lam ** (2 * t) + 0.998 ** t)
    assert r.motif is None and lam + 5e-3 < r.racine.real < lam ** 2, r
    nan_dans_la_fenetre = 1.01 ** t[:600]
    nan_dans_la_fenetre[100] = math.nan  # un pas non fini arrête la fenêtre
    for serie, motif in (([], "série de 0 pas"), (np.ones(10), "série de 10 pas"),
                         (np.zeros(600), "amplitude de référence"),
                         (np.r_[math.inf, np.ones(599)], "amplitude de référence"),
                         (1.1 ** t[:200], "fenêtre de"),
                         (nan_dans_la_fenetre, "fenêtre de")):
        r = racine_dominante(serie)
        assert r.racine is None and r.motif.startswith(motif), (motif, r)
    r = racine_dominante(np.r_[np.ones(PAS_D_AMPLITUDE), np.zeros(400)])
    assert r.racine is None and r.motif.startswith("maximum de la fenêtre"), r
    # 200 pas : fenêtre [100 ; 200[, non nulle aux seuls pas 100 et 101.
    cible_nulle = np.r_[np.ones(PAS_D_AMPLITUDE), np.zeros(100 - PAS_D_AMPLITUDE),
                        np.ones(ORDRE_PRONY), np.zeros(100 - ORDRE_PRONY)]
    r = racine_dominante(cible_nulle)
    assert r.racine is None and r.motif.startswith("cible de l'ajustement de norme nulle"), r


def test_ecart_d_homogeneite_et_racine_sur_la_fenetre_sur_des_series_synthetiques():
    """`ecart_d_homogeneite` et `racine_sur_la_fenetre` (#147, P430), sur des réponses
    synthétiques x_t(ε) = ε u_t + c ε² v_t, de partie quadratique connue :
    - réponse linéaire (c = 0) : E nul à l'arrondi près (≤ 1e−12) ;
    - partie quadratique v = u² : E = c (ε − ε/10) max_W |u²| / max_W |u + c (ε/10) u²|, à
      1e−9 relatif ;
    - déphasage pur (même enveloppe, phase décalée de c ε) : E en est de l'ordre, alors que le
      rapport des maxima de |Δi|/ε aux deux amplitudes reste à 1e−3 près de 1 (ce que le
      rapport de maxima de #147 ne voyait pas) ;
    - `racine_sur_la_fenetre` sur la fenêtre de `racine_dominante` redonne sa racine au bit ;
    - motifs : série à ε/10 arrêtée avant la fin de la fenêtre, fenêtre vide, réponse à ε/10
      nulle ; série trop courte et fenêtre trop étroite pour `racine_sur_la_fenetre`."""
    t = np.arange(NB_PAS_LINEAIRE)
    eps = EPSILON_LINEAIRE
    u = 1.0001 ** t * np.cos(math.radians(0.2) * t) + 0.5 * 0.99 ** t
    r = racine_dominante(eps * u)
    assert r.motif is None
    e, motif = ecart_d_homogeneite(eps * u, eps / 10 * u, eps, r.debut, r.fin)
    assert motif is None and e <= 1e-12, e
    c = 10.0
    w = slice(r.debut, r.fin)
    e, motif = ecart_d_homogeneite(eps * u + c * eps ** 2 * u ** 2,
                                   eps / 10 * u + c * (eps / 10) ** 2 * u ** 2, eps, r.debut, r.fin)
    attendu = (c * (eps - eps / 10) * np.max(np.abs(u[w] ** 2))
               / np.max(np.abs(u[w] + c * eps / 10 * u[w] ** 2)))
    assert motif is None and abs(e / attendu - 1.0) <= 1e-9, (e, attendu)

    def oscillation(phase):
        return np.cos(math.radians(0.2) * t + phase)
    c = 1e3
    a, b = eps * oscillation(c * eps), eps / 10 * oscillation(c * eps / 10)
    e, motif = ecart_d_homogeneite(a, b, eps, 1350, 2700)
    rapport = np.max(np.abs(a[1350:])) / eps / (np.max(np.abs(b[1350:])) / (eps / 10))
    assert motif is None and 0.5 * c * 0.9 * eps <= e <= 2.0 * c * 0.9 * eps, e
    assert abs(rapport - 1.0) <= 1e-3, rapport
    sur_la_fenetre = racine_sur_la_fenetre(eps * u, r.debut, r.fin)
    assert sur_la_fenetre == r, (sur_la_fenetre, r)
    for arguments, debut_du_motif in (((eps * u, eps / 10 * u[:r.fin - 1], eps, r.debut, r.fin),
                                       "série à ε/10"),
                                      ((eps * u, eps / 10 * u, eps, 100, 100), "fenêtre vide"),
                                      ((eps * u, np.zeros(len(u)), eps, r.debut, r.fin),
                                       "maximum de la réponse à ε/10")):
        e, motif = ecart_d_homogeneite(*arguments)
        assert e is None and motif.startswith(debut_du_motif), (debut_du_motif, motif)
    for serie, debut, fin, debut_du_motif in ((u[:500], 100, 600, "série de 500 pas"),
                                              (u, 100, 100 + PAS_MINIMAL_DE_LA_FENETRE - 1,
                                               "fenêtre de")):
        refus = racine_sur_la_fenetre(serie, debut, fin)
        assert refus.racine is None and refus.motif.startswith(debut_du_motif), refus
    nan = (eps * u).copy()
    nan[r.debut + 5] = math.nan
    e, motif = ecart_d_homogeneite(nan, eps / 10 * u, eps, r.debut, r.fin)
    assert e is None and motif.startswith("écart point à point non fini"), motif


def test_marque_d_homogeneite_publiee_sur_des_series_synthetiques():
    """`_homogeneite_publiee` (#147, P430 ; audit du rang 7, M-1) : aucune marque si E ≤ 1e−3 ;
    « hors régime linéaire » si E > 1e−3 ; « régime linéaire non établi » si E n'est pas
    mesurable (série à ε/10 arrêtée avant la fin de la fenêtre) ; « non mesurée » sans racine
    à ε ; λ(ε/10) lu sur la fenêtre imposée de la série à ε, non sur sa fenêtre propre."""
    t = np.arange(NB_PAS_LINEAIRE)
    eps = EPSILON_LINEAIRE
    u = 1.0001 ** t * np.cos(math.radians(0.2) * t) + 0.5 * 0.99 ** t
    r = racine_dominante(eps * u)
    marques = [ligne for ligne in _homogeneite_publiee(r, eps * u, eps / 10 * u)
               if ligne.startswith("marque")]
    assert marques == []
    c = 1e3
    lignes = _homogeneite_publiee(r, eps * u + c * eps ** 2 * u ** 2,
                                  eps / 10 * u + c * (eps / 10) ** 2 * u ** 2)
    assert lignes[-1].startswith("marque : racine du moteur hors régime linéaire"), lignes
    lignes = _homogeneite_publiee(r, eps * u, eps / 10 * u[:r.fin - 1])
    assert lignes[-1].startswith("marque : régime linéaire non établi"), lignes
    assert _homogeneite_publiee(_sans_racine("aucune"), eps * u, eps / 10 * u) == [
        "homogénéité (#147, P430) : non mesurée, aucune racine identifiée à ε"]
    # Série à ε/10 dont la fenêtre propre diffère (croissance tardive à partir du pas 2 400, qui
    # raccourcit la fenêtre de `racine_dominante`) : λ(ε/10) publié est celui de la fenêtre
    # imposée de la série à ε, non celui de la fenêtre propre.
    controle = eps / 10 * u.copy()
    tardif = t >= 2400
    controle[tardif] += eps / 10 * (1.02 ** (t[tardif] - 2400) - 1.0)
    propre = racine_dominante(controle)
    impose = racine_sur_la_fenetre(controle, r.debut, r.fin)
    assert (propre.debut, propre.fin) != (r.debut, r.fin), (propre, r)
    assert abs(propre.racine - impose.racine) > 1e-6, (propre.racine, impose.racine)
    publie = _homogeneite_publiee(r, eps * u, controle)[0]
    assert f"(λ(ε/10) : {_racine_publiee(impose.racine)})" in publie, publie
    assert _racine_publiee(propre.racine) not in publie, publie


def _racine_publiee(z):
    """Module, argument (degrés, ±), période (tours) si complexe, temps de doublement si |z| > 1."""
    argument = math.degrees(math.atan2(z.imag, z.real))
    texte = f"|λ| = {abs(z):.7f}, arg = ±{argument:.4f}°"
    if z.imag != 0.0:
        texte += f" (période {360.0 / argument:.0f} tours)"
    if abs(z) > 1.0:
        return texte + f" ; temps de doublement = {math.log(2.0) / math.log(abs(z)):.0f} tours"
    return texte + " ; aucun doublement (|λ| ≤ 1)"


def _maquette_en_regard(maquette, pi):
    """Racine de la maquette conjointe (lecture (c), pire des deux régimes de T4, φ = 0)."""
    par = dataclasses.replace(maquette.parametres_socle(pi), phi=0.0)
    lue = max((maquette.lectures(par, regime).suivante for regime in ("hausse", "baisse")), key=abs)
    return ("maquette (lecture (c), pire des deux régimes de T4, φ = 0) : "
            + _racine_publiee(complex(lue.real, abs(lue.imag))))


@pytest.mark.parametrize("pi", [0.02, 0.10])
def test_temps_de_doublement_sous_phi_nul(socle, maquette, pi, publier):
    """C62 (F11), ligne (b), publié sans verdict : sous φ = 0 (« intérêts financés par le
    déficit »), choc G^plan +1 % aux tours 1 à 12 contre un contrôle apparié sous φ = 0, 720 pas.
    Le choc de 1 % sort du régime linéaire : aucune racine n'est identifiée sur le moteur
    (décision de la session, reprise du rang 4 de la calibration) ; sont publiés le maximum de
    |Δi_CB| sur les pas 240 à 359 et sur les 120 derniers pas relevés, la racine de la maquette
    pour mémoire et l'arrêt de la trajectoire choquée avec son pas, sans valeur attendue (critère
    précisé avant l'essai, M34, feuille de route § 1). La racine du moteur est publiée par
    `test_temps_de_doublement_en_regime_lineaire` (décision du mainteneur du 15/11/2026 : les
    deux mesures sont publiées)."""
    ecarts, arret = _ecarts_de_taux_sous_phi_nul(socle, socle.sentier(pi), 1.01, NB_PAS)
    fin = len(ecarts)
    maxima = (f"max |Δi_CB| pas 240 à 359 : {max(map(abs, ecarts[240:360])):.3e} ; "
              f"pas {fin - 120} à {fin - 1} : {max(map(abs, ecarts[fin - 120:fin])):.3e}"
              if fin >= 360 else f"{fin} pas relevés : aucun maximum publié")
    publier(f"C62 sous φ = 0, choc de 1 %, π* = {100 * pi:g} % ({ETIQUETTE} ; sans verdict)", [
        "choc de 1 % hors du régime linéaire : aucune racine identifiée sur le moteur ; la racine "
        "du moteur est publiée par `test_temps_de_doublement_en_regime_lineaire`",
        maxima, _premier_ecart_d_un_point(ecarts, arret),
        f"{_maquette_en_regard(maquette, pi)} (pour mémoire)", arret])


# Écart d'un point du taux directeur à la trajectoire de contrôle (#171, n°4 ; `sec:finances_
# publiques-conditions`, C62, « s'écartant d'un point […] au pas 182 », publié à la calibration
# indicative) : |Δi_CB| ≥ 0,01 en fraction par an.
UN_POINT = 0.01


def _premier_ecart_d_un_point(ecarts, arret):
    """Premier pas t où |Δi_CB| ≥ `UN_POINT`, avec son tour (t + 1) et sa date (année, mois),
    `sec:cadre-calendrier` ; ou son absence sur les pas relevés. Mesure, sans verdict. Une série
    vide (trajectoire choquée arrêtée au pas 0) est publiée « non mesurable / fenêtre censurée »,
    `arret` à l'appui, sans faire échouer le test (#192, point 4)."""
    if not ecarts:
        return f"non mesurable / fenêtre censurée : aucun pas relevé ({arret})"
    assert all(math.isfinite(x) for x in ecarts), "série Δi_CB non finie"
    t = next((k for k, x in enumerate(ecarts) if abs(x) >= UN_POINT), None)
    if t is None:
        return (f"|Δi_CB| < {UN_POINT:g} (un point) aux {len(ecarts)} pas relevés (max "
                f"{max(map(abs, ecarts)):.3e}) : aucun écart d'un point")
    annee, mois = calendrier.date(t)
    precedent = f"{abs(ecarts[t - 1]):.4e} au pas {t - 1}" if t else "aucun pas précédent"
    return (f"premier écart d'un point (|Δi_CB| ≥ {UN_POINT:g}) : pas t = {t}, tour "
            f"{calendrier.tour_du_pas(t)} (année {annee}, mois {mois}) ; |Δi_CB| = "
            f"{abs(ecarts[t]):.4e} (contre {precedent})")


def test_premier_ecart_d_un_point_serie_vide_publiee_censuree():
    """#192, point 4 : une trajectoire choquée arrêtée au pas 0 (série Δi_CB vide) publie « non
    mesurable / fenêtre censurée » et cite l'arrêt, au lieu de faire échouer le test ; une série
    non vide non finie reste refusée."""
    arret = "arrêt au pas 0 : essai"
    assert _premier_ecart_d_un_point([], arret) == (
        "non mesurable / fenêtre censurée : aucun pas relevé (arrêt au pas 0 : essai)")
    with pytest.raises(AssertionError, match="non finie"):
        _premier_ecart_d_un_point([0.0, math.nan], arret)


# Mesure complémentaire de C62 en régime linéaire (décision du mainteneur du 15/11/2026) :
# amplitude de référence ε, la mesure publiée ; contrôle d'homogénéité à ε/10 (#147, P430).
EPSILON_LINEAIRE = 1e-6
FACTEUR_LINEAIRE = 1.0 + EPSILON_LINEAIRE
FACTEUR_DE_CONTROLE = 1.0 + EPSILON_LINEAIRE / 10
NB_PAS_LINEAIRE = 2700
# Écart d'homogénéité E (#147, définition P430, correction prospective écrite après les
# observations de #147, déclarée comme telle) : au-delà, la racine publiée porte la marque
# « hors régime linéaire ».
SEUIL_D_HOMOGENEITE = 1e-3


def ecart_d_homogeneite(ecarts, ecarts_de_controle, epsilon, debut, fin):
    """Écart d'homogénéité E de P430 (#147), sans dimension, sur la fenêtre W = [debut ; fin[ :
    max_W |Δi_t(ε)/ε − Δi_t(ε/10)/(ε/10)| / max_W |Δi_t(ε/10)/(ε/10)|, `ecarts` relevés sous
    l'amplitude `epsilon`, `ecarts_de_controle` sous `epsilon`/10, chacun apparié à son contrôle
    sans choc. Point à point, phase comprise ; normalisé par le maximum de la fenêtre (aucune
    division par un pas nul). Rend (E, None), ou (None, motif) si une série s'arrête avant `fin`,
    si la fenêtre est vide, si le dénominateur est nul ou non fini, ou si le numérateur est non
    fini (NaN dans une série, audit du rang 7, M-2)."""
    if not 0 <= debut < fin:
        return None, f"fenêtre vide (pas {debut} à {fin - 1})"
    for nom, serie in (("ε", ecarts), ("ε/10", ecarts_de_controle)):
        if len(serie) < fin:
            return None, (f"série à {nom} de {len(serie)} pas, arrêtée avant la fin de la "
                          f"fenêtre (pas {debut} à {fin - 1})")
    a = np.asarray(ecarts[debut:fin], dtype=float) / epsilon
    b = np.asarray(ecarts_de_controle[debut:fin], dtype=float) / (epsilon / 10)
    denominateur = float(np.max(np.abs(b)))
    if not (math.isfinite(denominateur) and denominateur > 0.0):
        return None, f"maximum de la réponse à ε/10 nul ou non fini ({denominateur!r})"
    numerateur = float(np.max(np.abs(a - b)))
    if not math.isfinite(numerateur):
        return None, f"écart point à point non fini ({numerateur!r})"
    return numerateur / denominateur, None


def _homogeneite_publiee(r, ecarts, ecarts_de_controle):
    """Lignes publiées du contrôle d'homogénéité de P430 sur la fenêtre de `r` (identification
    de la série à ε) : E, |λ(ε) − λ(ε/10)|, et la marque « hors régime linéaire » si E dépasse
    `SEUIL_D_HOMOGENEITE` (P430) ; si E n'est pas mesurable, la marque distincte « régime
    linéaire non établi » (extension prospective de P430 sur avis de `macro`, 01/12/2026 : ce cas
    constate l'absence de preuve, non une non-linéarité) ; la racine publiée reste visible."""
    if r.racine is None:
        return ["homogénéité (#147, P430) : non mesurée, aucune racine identifiée à ε"]
    e, motif = ecart_d_homogeneite(ecarts, ecarts_de_controle, EPSILON_LINEAIRE, r.debut, r.fin)
    controle = racine_sur_la_fenetre(ecarts_de_controle, r.debut, r.fin)
    ecart_des_racines = ("aucune racine à ε/10 sur la même fenêtre ("
                         f"{controle.motif})" if controle.racine is None else
                         f"|λ(ε) − λ(ε/10)| = {abs(r.racine - controle.racine):.1e} (λ(ε/10) : "
                         f"{_racine_publiee(controle.racine)})")
    mesure = f"E = {e:.1e}" if e is not None else f"E non mesurable ({motif})"
    lignes = [(f"homogénéité (#147, P430 ; contrôle θ_G × (1 + 1e−7), même fenêtre, pas "
               f"{r.debut} à {r.fin - 1}) : {mesure}, seuil {SEUIL_D_HOMOGENEITE:g} ; "
               f"{ecart_des_racines}")]
    if e is None:
        lignes.append(f"marque : régime linéaire non établi ({motif})")
    elif e > SEUIL_D_HOMOGENEITE:
        lignes.append("marque : racine du moteur hors régime linéaire (E au-delà du seuil, P430)")
    return lignes


@pytest.mark.parametrize("pi", [0.02, 0.10])
def test_temps_de_doublement_en_regime_lineaire(socle, maquette, pi, publier):
    """C62 (F11), mesure complémentaire en régime linéaire, publiée sans verdict : sous φ = 0,
    choc θ_G × (1 + 1e−6) aux tours 1 à 12 contre un contrôle apparié sous φ = 0, 2 700 pas ;
    racine dominante identifiée sur la série Δi_CB du moteur (`racine_dominante`, #166 : module,
    argument, temps de doublement si le module dépasse 1), ou motif de son absence ; racine de la
    maquette conjointe en regard ; arrêt publié avec son pas, sans valeur attendue (critère
    précisé avant l'essai, M34, feuille de route § 1).
    Contrôle d'homogénéité (#147, P430, critère écrit avant l'essai, correction prospective
    déclarée) : passage à θ_G × (1 + 1e−7), apparié au même contrôle sans choc ; E
    (`ecart_d_homogeneite`) et |λ(ε) − λ(ε/10)| (`racine_sur_la_fenetre`) sur la fenêtre de la
    série à ε ; marque « hors régime linéaire » si E > 1e−3, publiée sans échec du test."""
    (ecarts, arret), (ecarts_de_controle, arret_de_controle) = _ecarts_apparies_sous_phi_nul(
        socle, socle.sentier(pi), (FACTEUR_LINEAIRE, FACTEUR_DE_CONTROLE), NB_PAS_LINEAIRE)
    r = racine_dominante(ecarts)
    moteur = (f"moteur : aucune racine identifiée ({r.motif})" if r.racine is None else
              f"moteur (Prony, ordre {ORDRE_PRONY}, pas {r.debut} à {r.fin - 1}, résidu relatif "
              f"{r.residu:.1e}) : {_racine_publiee(r.racine)}")
    publier(f"C62 en régime linéaire, choc θ_G × (1 + 1e−6), φ = 0, π* = {100 * pi:g} % "
            f"({ETIQUETTE} ; sans verdict)",
            [moteur, _maquette_en_regard(maquette, pi), arret,
             *_homogeneite_publiee(r, ecarts, ecarts_de_controle),
             f"contrôle θ_G × (1 + 1e−7) : {arret_de_controle}"])


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_marge_de_caisse_des_menages_publiee(banc, socle, pi, publier):
    """`sec:finances_publiques-caisse`, ligne (b) reçue des fiches 5 et 6, publiée sans verdict :
    dépôts d'ouverture des ménages rapportés à l'impôt du pas (36 à n_a = 12, ν_H = 1 an,
    τ_H = 0,25, script) ; revenu disponible égal à la somme des lignes 5, 6, 7, 10, 11a, 14 et 15
    de la colonne des ménages à 1e−12 S^H (fiche 5, « Revenu par le grand livre »)."""
    _, initial, releve = banc[pi]
    ouvertures = [initial] + [p["etat"] for p in releve.pas[:-1]]
    rapports = [o.D_H / p["variables"]["T_H"] for o, p in zip(ouvertures, releve.pas)]
    pire = 0.0
    for o, p in zip(ouvertures, releve.pas):
        somme = 0.0
        for ligne in ("5", "6", "7", "10", "11a", "14", "15"):
            termes = p[f"{ligne}:termes"]
            for terme in cat.LIGNE[ligne].termes:
                if terme.colonne_plus == "menages":
                    somme += termes[terme.nom]
                elif terme.colonne_moins == "menages":
                    somme -= termes[terme.nom]
        s_h = idt.echelle_bilan(_positions(o), "menages")
        pire = max(pire, abs(p["etat"].YD_m1 - somme) / s_h)
    assert pire <= SEUIL_FLUX
    publier(f"Marge de caisse des ménages, π* = {100 * pi:g} % ({ETIQUETTE} ; sans verdict)", [
        f"D_H d'ouverture / T_H du pas : min {min(rapports):.4f}, max {max(rapports):.4f} ; "
        f"YD = Σ lignes de la colonne des ménages à {pire:.1e} S^H"])


# --------------------------------------------------------------------------
# Fiche 6, « Endettement », dépôts, sous ϖ_L + 2 points (#139, critère de #169 ; P324, P330)
# --------------------------------------------------------------------------

VARPI_L_CHOQUE = 0.04  # par an, taux de flux ; ϖ_L = 0,02 au sentier (table du bloc 7)
NB_PAS_DE_L_ENDETTEMENT = 6720
FENETRE_DE_L_ENDETTEMENT = range(6480, 6720)  # t ∈ [6 480 ; 6 720[
PAS_DU_CRITERE_D_ORIGINE = 2159  # écart publié sans verdict (critère d'origine, #139)
SEUIL_DEPOTS = 1e-6  # relatif, max sur la fenêtre (critère de #169, écrit avant l'essai)
# Contrôle du banc (vacuité), sans verdict sur l'absorption : sans choc, Δr̂*/absorption − 1 = −1 ;
# 0,5 sépare ce cas de l'arrivée du choc (+3,36e−08 mesuré au pas 6 719) sans juger l'absorption.
TOLERANCE_D_ARRIVEE_DU_CHOC = 0.5
# Égalité publiée de Δi_D et Δi_CB (« Δi_D = Δi_CB »), jugée sur les valeurs avant l'arrondi en
# points : |Δi_D − Δi_CB| ≤ tolérance × max(|Δi_D|, |Δi_CB|), relatif, sans verdict (choix de
# conception déclaré, à l'échelle du seuil du critère de #169 ; 0 au bit mesuré au pas 6 719).
TOLERANCE_DES_TAUX_EGAUX = 1e-6


def _en_points(x):
    """Fraction par an en points, arrondie à l'unité, signe moins typographique (« −2 »)."""
    return f"{100.0 * x:.0f}".replace("-", "−")


class ReleveDeL_Endettement:
    """Observateur léger (6 720 pas) : par pas t, D_F d'ouverture, PIB du pas (lignes 1 à 4
    exécutées, convention de B15), ligne 14 (Div_F), L/K de clôture, plan nominal servi
    (v < y + IN^vol d'ouverture, définition du test du banc partiel) et valeur nette des
    entreprises de clôture ; variables et état de clôture du dernier pas."""

    def __init__(self, initial):
        self._ouverture = initial
        self._montants = {}
        self.depots, self.pib, self.div, self.levier, self.servi, self.valeur_nette = (
            [], [], [], [], [], [])
        self.variables = {}
        self.cloture = None

    def relever(self, e):
        if type(e) is ClotureDePhase:
            for ligne, termes in e.montants:
                if ligne in ("1", "2", "3", "4", "14"):
                    self._montants[ligne] = sum(x for _, x in termes)
        elif type(e) is FinDePas:
            o, f, v = self._ouverture, e.etat, dict(e.variables_du_pas)
            self.depots.append(o.D_F)
            self.pib.append(sum(self._montants[ligne] for ligne in ("1", "2", "3", "4")))
            self.div.append(self._montants["14"])
            self.levier.append(f.L / f.K)
            self.servi.append(v["v"] < v["y"] + o.IN_vol)
            self.valeur_nette.append(idt.valeur_nette_stock(_positions(f), "entreprises"))
            self.variables, self.cloture = v, f
            self._ouverture, self._montants = f, {}


@pytest.fixture(scope="module")
def endettement_sous_varpi_L(socle):
    """Socle complet, π* = 2 %, ϖ_L porté de 0,02 à 0,04 par an dans la table du bloc 7 dès le
    pas 0 et maintenu (tables du sentier, table `banque` remplacée : composition dans `tests/`,
    F1), depuis l'état initial résolu aux tables du sentier, 6 720 pas."""
    sentier = socle.sentier(0.02)
    tables = socle.parametres_du_sentier(sentier)
    assert tables.banque.varpi_L.valeur == 0.02
    choquees = dataclasses.replace(tables, banque=varier(tables.banque, varpi_L=VARPI_L_CHOQUE))
    initial = socle.etat_initial(sentier)
    releve = ReleveDeL_Endettement(initial)
    derouler(socle, sentier, NB_PAS_DE_L_ENDETTEMENT, parametres=choquees, observateur=releve,
             desaccord=("varpi_L",))
    return sentier, tables, releve


def test_endettement_depots_sous_varpi_L_releve_de_deux_points(endettement_sous_varpi_L,
                                                                publier):
    """Fiche 6, § 9.6, « Endettement » (7 (d)), partie dépôts, sur le socle complet (#139, critère
    de #169, P324, P330, écrit avant l'essai) : ϖ_L + 2 points dès le pas 0, π* = 2 % ;
    x_t = D_F d'ouverture du pas t/(n_a PIB_t), PIB_t = lignes 1 à 4 exécutées au pas t (B15),
    en années de PIB ; référence x* = D_F/(n_a PIB) de la résolution (forme fermée
    ν_F p v^e/(p v + ΔIN) du script, qui ne lit pas le taux), lue sur le sentier ; critère :
    max sur t ∈ [6 480 ; 6 720[ de |x_t/x* − 1| ≤ 1e−6. Publiés sans verdict : écart au pas 2 159
    (critère d'origine), levier (L/K de clôture sur lv*, pas où le plan nominal est servi) et
    distribution (Div_F > 0 ; ΣDiv_F/Σ(Div_F + FU) sur les 12 tours 6 708 à 6 719), Δi_{L,t+1},
    Δi_CB, Δi_{D,t+1} et Δr̂*_{t+1} au pas 6 719 (i_L et i_D du pas suivant, écrits en 8c, i_CB du
    pas, r̂* du pas suivant écrit par le bloc 8, contre leurs valeurs résolues), et l'écart
    relatif de Δr̂*_{t+1} à −Δϖ_L/(1 + π*) (contrôle du banc, vacuité :
    |Δr̂*_{t+1}/(−Δϖ_L/(1 + π*)) − 1| ≤ 0,5, sans verdict sur l'absorption). Probance publiée
    (lecture A de P330, visa du mainteneur du 28/11/2026, formulation de `monnaie`) : tenu ;
    probant pour le retour sur x* en boucle fermée et pour l'indépendance de x* à un taux des
    dépôts durablement abaissé avec le taux directeur (Δi_D = Δi_CB = −2 points, construits sur
    les valeurs mesurées) ; non probant pour un i_L durablement relevé : sous l'action intégrale
    de la règle (BC2) et ϱ̄_L constante (P128), le taux neutre retenu absorbe ϖ_L,
    Δr̂* = −Δϖ_L/(1 + π*) (Δi_{L,t+1} et Δr̂* mesurés au pas 6 719). L'ancien verdict (banc
    partiel, 2 160 pas) reste publié :
    `test_investissement.py::test_endettement_depots_sur_leur_forme_fermee_apres_2160_pas`."""
    sentier, tables, r = endettement_sous_varpi_L
    x_etoile = sentier.e["D_F"] / (N_A * sentier.e["PIB"])
    x = [d / (N_A * pib) for d, pib in zip(r.depots, r.pib)]
    assert len(x) == NB_PAS_DE_L_ENDETTEMENT
    pire = max(abs(x[t] / x_etoile - 1.0) for t in FENETRE_DE_L_ENDETTEMENT)
    t_pire = max(FENETRE_DE_L_ENDETTEMENT, key=lambda t: abs(x[t] / x_etoile - 1.0))
    origine = x[PAS_DU_CRITERE_D_ORIGINE] / x_etoile - 1.0
    lv = tables.investissement.lv_etoile
    servis = [abs(k / lv - 1.0) for k, s in zip(r.levier, r.servi) if s]
    dernier = NB_PAS_DE_L_ENDETTEMENT - 1
    fenetre = range(dernier - N_A + 1, dernier + 1)
    div = sum(r.div[k] for k in fenetre)
    fu = r.valeur_nette[dernier] - r.valeur_nette[fenetre[0] - 1]
    delta_i_L = r.variables["i_L_suivant"] - sentier.s["i_L_1"]
    delta_i_CB = r.variables["i_CB"] - sentier.s["i_CB"]
    delta_i_D = r.cloture.i_D - sentier.s["i_D_1"]
    delta_r_hat = r.cloture.r_hat_etoile - sentier.s["r_hat_1"]
    # Absorption attendue par le taux neutre retenu : −Δϖ_L/(1 + π*) (lecture A de P330).
    absorption = -(VARPI_L_CHOQUE - tables.banque.varpi_L.valeur) / (1.0 + sentier.pi)
    arrivee = delta_r_hat / absorption - 1.0
    # Contrôle du banc : le choc de ϖ_L est arrivé (sinon x_t = x* par construction, verdict vide).
    arrive = abs(arrivee) <= TOLERANCE_D_ARRIVEE_DU_CHOC
    taux_egaux = (abs(delta_i_D - delta_i_CB)
                  <= TOLERANCE_DES_TAUX_EGAUX * max(abs(delta_i_D), abs(delta_i_CB)))
    points_D, points_CB = _en_points(delta_i_D), _en_points(delta_i_CB)
    taux_des_depots = (f"Δi_D = Δi_CB = {points_D} points" if taux_egaux
                       else f"Δi_D = {points_D} points, Δi_CB = {points_CB} points")
    publier(f"Fiche 6, endettement (dépôts), ϖ_L + 2 points dès le pas 0, π* = 2 %, 6 720 pas "
            f"({ETIQUETTE} ; #139, critère de #169)", [
        f"x* = {x_etoile:.12f} (résolution) ; max |x_t/x* − 1| sur [6 480 ; 6 720[ : {pire:.2e} "
        f"(pas {f'{t_pire:_}'.replace('_', ' ')} ; seuil 1e−6, verdict)",
        f"écart au pas 2 159 (critère d'origine, sans verdict) : {origine:.2e}",
        f"levier : max |L/K/lv* − 1| {max(servis) if servis else float('nan'):.1e} sur "
        f"{len(servis)} pas servis sur {NB_PAS_DE_L_ENDETTEMENT} (sans verdict)",
        f"distribution : Div_F min {min(r.div):.6e}, Div_F ≤ 0 à {sum(d <= 0.0 for d in r.div)} "
        f"pas ; ΣDiv_F/Σ(Div_F + FU) sur les pas 6 708 à 6 719 : {div / (div + fu):.6f} "
        f"(sans verdict)",
        f"au pas 6 719 : Δi_{{L,t+1}} = {delta_i_L:+.6e}, Δi_CB = {delta_i_CB:+.6e}, "
        f"Δi_{{D,t+1}} = {delta_i_D:+.6e}, Δr̂*_{{t+1}} = {delta_r_hat:+.6e} par an, contre la "
        f"résolution ; Δr̂*_{{t+1}}/(−Δϖ_L/(1 + π*)) − 1 = {arrivee:+.2e} "
        f"(sans verdict)",
        # Probance du verdict (lecture A de P330), publiée telle quelle si le critère est tenu et
        # le choc arrivé ; choc non arrivé : non mesurable, jamais « tenu » (comme I1-e3, I1-e4).
        "NON MESURABLE (choc non arrivé ; probance de la lecture A de P330 sans objet)"
        if not arrive else
        f"tenu ; probant pour le retour sur x* en boucle fermée et pour l'indépendance de x* à "
        f"un taux des dépôts durablement abaissé avec le taux directeur ({taux_des_depots}) ; "
        f"non probant pour un i_L durablement relevé : sous l'action intégrale de la "
        f"règle (BC2) et ϱ̄_L constante (P128), le taux neutre retenu absorbe ϖ_L, "
        f"Δr̂* = −Δϖ_L/(1 + π*) (Δi_{{L,t+1}} = {delta_i_L:+.6e}, Δr̂* = {delta_r_hat:+.6e} au "
        f"pas 6 719)" if pire <= SEUIL_DEPOTS
        else "non tenu (probance de la lecture A de P330 sans objet)"])
    assert arrive, ("choc non arrivé", delta_r_hat, absorption)
    assert pire <= SEUIL_DEPOTS


# --------------------------------------------------------------------------
# Fiche 6, « Bornes » (c), refus de la moitié du crédit aux tours 1 à 12 (#140, P150)
# --------------------------------------------------------------------------

PART_REFUSEE = 0.5  # ς_L, part refusée de la hausse demandée (C31)
PAS_DU_REFUS = range(12)  # pas 0 à 11, tours 1 à 12 (tour n = pas n − 1)
# Fenêtre A ⊂ [0 ; 23], pas : levée au plus tard 12 tours après la fin d'un choc aux pas 0 à 11.
# Même fenêtre dans des critères écrits chacun avant son essai : #140 (ici) ; #210 (A(k, f*, π*),
# P370) et #154 (A_E1 et A_E6, P364, P368, P372), `test_bornes_sous_chocs.py` ; I1-e2 de #114 (pas
# actifs de N ≤ N^pa), `test_i1_fiches_2_a_5_et_9.py`.
FENETRE_DES_BORNES = range(24)
# |r̂*^choc − r̂*^c| de clôture, fraction par an : ε_R de #131 (`EPSILON_R`, point de % par an) / 100,
# lu à l'exécution (`EPSILON_R` est défini plus bas dans le module).
def _seuil_de_r_hat_revenu():
    return EPSILON_R / 100.0


def _refus_de_moitie(t):
    return PART_REFUSEE if t in PAS_DU_REFUS else 0.0


@pytest.fixture(scope="module")
def refus_de_moitie(socle):
    """π* → (relevé, arrêt) : socle complet, ς_L = 0,5 aux pas 0 à 11 puis 0 (entrée de scénario,
    composition dans `tests/`, F1), depuis l'état initial résolu, 720 pas ; `arrêt` : l'exception
    du noyau ou du moteur qui a interrompu la trajectoire, `None` sinon."""
    rendus = {}
    for pi in socle.POINTS_PI:
        releve, arret = Releve(), None
        try:
            derouler(socle, socle.sentier(pi), NB_PAS, varsigma_L=_refus_de_moitie,
                     observateur=releve)
        except (ArretNoyau, ArretMoteur) as e:
            arret = e
        rendus[pi] = (releve, arret)
    return rendus


def _probance_des_bornes(bornes, choc, controle):
    """Lignes de probance de #140, sans seuil, sur les n = len(choc) pas déroulés (720 hors
    arrêt), appariés pas à pas au contrôle ; `bornes` : module des aides génériques (fixture
    `bornes`)."""
    n = len(choc)
    if n == 0:
        return ["aucun pas déroulé : probance sans objet"]
    pas, fenetre = range(n), range(min(n, len(FENETRE_DES_BORNES)))
    t_div = min(pas, key=lambda t: choc[t]["14"])
    t_rap = min(pas, key=lambda t: choc[t]["14"] / controle[t]["14"])
    d_f = [p["etat"].D_F / idt.echelle_bilan(_positions(p["etat"]), "entreprises") for p in choc]
    t_df = min(pas, key=lambda t: d_f[t])
    baisses = [choc[t]["variables"]["I_vol_plan"] / controle[t]["variables"]["I_vol_plan"] - 1.0
               for t in fenetre]
    t_i = min(fenetre, key=lambda t: baisses[t])
    non_satisfaite = sum(p["variables"]["Delta_L_d"] - p["18"] for p in choc)
    servi_au_controle = sum(controle[t]["18"] for t in PAS_DU_REFUS)
    ecarts = [controle[t]["etat"].L - choc[t]["etat"].L for t in pas]
    t_l = max(fenetre, key=lambda t: ecarts[t])
    relatifs = [ecarts[t] / controle[t]["etat"].L for t in pas]
    t_r, fin = max(pas, key=lambda t: relatifs[t]), n - 1
    ln_p = math.log(choc[fin]["variables"]["p"] / controle[fin]["variables"]["p"])
    ecart_r_hat = choc[fin]["etat"].r_hat_etoile - controle[fin]["etat"].r_hat_etoile
    div_bk = [p["t"] for p in choc if p["15"] == 0.0]
    lecture = ("écart encore surtout transitoire (r̂* pas encore revenu)"
               if abs(ecart_r_hat) > _seuil_de_r_hat_revenu()
               else "r̂* revenu au contrôle à ε_R = 1e−6 point par an près (#131)")
    return [
        *(f"{nom} : {bornes.ensemble_publie(a)}" for nom, a in bornes.pas_actifs(choc).items()),
        f"ligne 14 (Div_F) : min {choc[t_div]['14']:.6e} u.m. par pas (pas {t_div}) ; "
        f"min ligne 14/contrôle {choc[t_rap]['14'] / controle[t_rap]['14']:.6f} (pas {t_rap})",
        f"D_F/S^F de clôture : min {d_f[t_df]:.6f} (pas {t_df})",
        f"I^{{vol,plan}}/contrôle − 1 sur les pas 0 à {fenetre[-1]} : plus forte baisse "
        f"{baisses[t_i]:+.4%} (pas {t_i})",
        f"demande de crédit non satisfaite cumulée (Σ(ΔL^d − ligne 18), {n} pas ; le cumul "
        f"inclut le report (redemandes)) : {non_satisfaite:.6e} u.m., "
        f"{non_satisfaite / servi_au_controle:.4f} fois le crédit nouveau cumulé du contrôle "
        f"(Σ ligne 18) des pas 0 à 11",
        f"écart de stock maximal max_t (L^c_t − L^choc_t), L de clôture, pas 0 à "
        f"{fenetre[-1]} : {ecarts[t_l]:.6e} u.m., {ecarts[t_l] / servi_au_controle:.4f} fois le "
        f"même dénominateur (pas {t_l})",
        f"écart relatif de stock (L^c_t − L^choc_t)/L^c_t : max {relatifs[t_r]:.4e} (pas {t_r}) ; "
        f"au pas {fin} {relatifs[fin]:.4e}, ln(p^choc/p^c) {ln_p:.4e}, r̂*^choc − r̂*^c de "
        f"clôture {ecart_r_hat:.4e} (fraction par an) : {lecture} ; sous la forme (L) de BC2, "
        f"exécutée depuis P415 (#131), aucun résidu de niveau des prix d'ordre deux à l'arrivée ; "
        f"sous la forme (A), historique, il subsistait (continuum du niveau des prix porté par "
        f"la racine nominale, exigences § 2.7 ; mesuré hors test)",
        "Div_Bk = 0 (ligne 15, fiche 7) aux pas : " + (str(div_bk) if div_bk else "aucun")]


def test_critere_des_bornes_de_140_sur_des_ensembles_synthetiques(bornes):
    """Prédicat du critère de #140 sur des ensembles de pas actifs écrits à la main : vide,
    intervalles inclus dans [0 ; 23] admis ; trou (réactivation), débordement après 23 refusés."""
    admis = ([], [0], [23], list(range(24)), list(range(3, 9)))
    refuses = ([0, 2], [5, 6, 8], [23, 24], [24], list(range(10, 30)))
    assert all(bornes.intervalle_dans_la_fenetre(a, FENETRE_DES_BORNES) for a in admis)
    assert not any(bornes.intervalle_dans_la_fenetre(a, FENETRE_DES_BORNES) for a in refuses)


@pytest.mark.parametrize("pi", [0.0, 0.02, 0.10])
def test_bornes_c_sous_le_refus_de_la_moitie_du_credit(banc, refus_de_moitie, bornes, pi,
                                                       publier):
    """Fiche 6, § 9.6, « Bornes » (c), partie refus de crédit (C31), sur le socle complet (#140,
    critère de P150, écrit avant l'essai) : ς_L,t = 0,5 aux pas 0 à 11 (tours 1 à 12), 0 ensuite ;
    contrôle apparié (même banc sans choc, `banc`) ; 720 pas. Bornes surveillées : plancher du
    dividende des entreprises, active au pas t si la ligne 14 exécutée = 0 ; D_F ≥ 0 en lecture
    nette, active si D_F de clôture ≤ 0. Critère : 720 pas sans arrêt du noyau ni du moteur ;
    pour chaque borne, l'ensemble A des pas actifs est vide, ou A ⊂ [0 ; 23] et A est un
    intervalle d'entiers consécutifs. Contrôle du scénario : ligne 18 = clause de F1 sous ς_L,
    au bit, à chaque pas. Probance (intention reportée, P150), publiée sans seuil : nombre de pas
    actifs ; min de la ligne 14 (u.m. par pas) et du rapport ligne 14/contrôle ; min de D_F/S^F
    de clôture ; plus forte baisse relative de I^{vol,plan} contre le contrôle sur les pas 0 à
    23 ; demande de crédit non satisfaite cumulée Σ(ΔL^d − ligne 18) sur 720 pas (u.m., et
    rapportée au crédit nouveau cumulé du contrôle, Σ ligne 18, sur les pas 0 à 11), qui inclut
    le report : F1 vise un niveau et redemande au pas suivant le crédit refusé, chaque redemande
    est comptée (réserve de `macro`, décision du mainteneur) ; à côté, sans seuil, l'écart de
    stock maximal max_t (L^c_t − L^choc_t) sur les pas 0 à 23 (fenêtre du refus et de la
    désactivation), L stock de crédit des entreprises à la clôture, en u.m. et rapporté au même
    dénominateur, avec son pas ; l'écart relatif (L^c_t − L^choc_t)/L^c_t, max sur 720 pas avec
    son pas, et sa valeur au dernier pas à côté de ln(p^choc/p^c) et de r̂*^choc − r̂*^c de
    clôture au même pas : au dernier pas, l'écart est encore surtout transitoire (r̂* n'est pas
    revenu) ; sous la forme (A) de BC2, historique, subsistait à l'arrivée un résidu de niveau
    des prix d'ordre deux (BC2 cumulait les glissements sur 12 pas et n'ancrait le niveau qu'au
    premier ordre : continuum du niveau des prix porté par la racine nominale, exigences
    § 2.7), qui disparaît sous la forme (L), exécutée depuis P415 (#131). Mesuré hors test au
    pas H − 1 = 14 227 (H = `H_131`), même choc, contrôle apparié, avant P415 : ln(p^choc/p^c)
    = −8,9e−7, −2,1e−6 et −5,3e−6 à π* = 0, 2 % et 10 % sous (A), au plus 4e−14 en valeur
    absolue sous (L) ; commande et sortie au message du commit qui écrit ce libellé (avis de
    `macro` et de `monnaie`, décision du mainteneur) ; pas où Div_Bk = 0 (ligne 15, fiche 7). Si aucune borne ne
    s'active : « tenu, non probant pour le délai de désactivation » (verdict
    visé par le mainteneur le 28/11/2026 ; non probant de façon structurelle, le refus ne
    portant que sur la hausse demandée et le crédit refusé étant redemandé : suite à #210). En
    cas d'arrêt, le pas atteint, l'arrêt et la probance sur la partie déroulée sont publiés
    avant l'échec."""
    releve, arret = refus_de_moitie[pi]
    if arret is not None:
        publier(f"Fiche 6, bornes (c), refus de la moitié du crédit, π* = {100 * pi:g} % : "
                f"arrêt capté ({ETIQUETTE} ; #140)", [
            f"pas atteint : {len(releve.pas)} sur {NB_PAS} ; arrêt : {arret!r}",
            *_probance_des_bornes(bornes, releve.pas, banc[pi][2].pas)])
    assert arret is None, f"arrêt au pas {len(releve.pas)} : {arret!r}"
    controle = banc[pi][2].pas
    choc = releve.pas
    assert len(choc) == len(controle) == NB_PAS
    for p in choc:
        assert p["18"] == bloc_6.credit_servi(_refus_de_moitie(p["t"]),
                                              p["variables"]["Delta_L_d"]), p["t"]
    actifs = bornes.pas_actifs(choc)
    tenu = all(bornes.intervalle_dans_la_fenetre(a, FENETRE_DES_BORNES) for a in actifs.values())
    nb_actifs = sum(len(a) for a in actifs.values())
    publier(f"Fiche 6, bornes (c), refus de la moitié du crédit aux pas 0 à 11 (tours 1 à 12), "
            f"π* = {100 * pi:g} %, 720 pas ({ETIQUETTE} ; #140, critère de P150)", [
        *_probance_des_bornes(bornes, choc, controle),
        f"pas actifs (deux bornes) : {nb_actifs} ; verdict : "
        + ("non tenu" if not tenu else "tenu" if nb_actifs
           else "tenu, non probant pour le délai de désactivation")])
    assert tenu, actifs


# --------------------------------------------------------------------------
# #131, point 2 : arrivée sous BC2 sur le socle complet, forme (L) (mesure ; (A) : #288)
# --------------------------------------------------------------------------
# Protocole de `monnaie`, écrit avant l'essai (feuille de route, historique, partie J,
# complément du rang 1 de la ligne 14, `17c26c2`) ; constat sans verdict du modèle : seuls les
# contrôles de validité K1 à K4 sont assertés (concluant / non concluant). La batterie ne déroule
# que (L), forme du moteur ; `outils/forme_arithmetique_131.py` déroule (A), avec les mêmes
# fonctions de contrôle et de publication (#288), auxquelles la forme et les horizons sont passés.

PI_131 = 0.02
LAMBDAS_131 = (0.1, 0.2, 0.4)
CHOCS_131 = (0.01, -0.01)  # Δ sur π^e_0, fraction par an ; contrôle apparié Δ = 0
H_131 = 14_228  # 40 demi-vies de 355,69 tours (branche λ_e = 0,1, M3)
H_PRIME_131 = 10_671  # horizon de K4
FENETRE_131 = 12  # moyennes sur [H − 12 ; H − 1]
SEUIL_K3 = 1e-11  # absolu, fraction par an
SEUIL_K4_R = 1e-7  # point de % par an
SEUIL_K4_L = 4e-9  # sans dimension (log)
EPSILON_R = 1e-6  # point de % par an
EPSILON_L = 4e-8  # sans dimension (log)
NB_PAS_K2 = 720
ARITHMETIQUE, LOG = "(A)", "(L)"


def taux_neutre_suivant_arithmetique(r_hat, pi_prec, pi_etoile, a_I_pas):
    """BC2 arithmétique, forme (A) de #131, historique (exécutée par le moteur jusqu'à P415) :
    r̂*_{t+1} = r̂*_t + (a_I/n_a)(π_{t−1} − π*_t), par an ; même signature que
    `bloc_8.taux_neutre_suivant`. Référence de la mesure d'`outils/forme_arithmetique_131.py` (#288),
    sans balise d'équation
    (la forme exécutée par le moteur est BC2 en log, P415)."""
    return r_hat + a_I_pas * (pi_prec - pi_etoile)


def bloc_8_compose(taux_neutre):
    """Bloc 8 réel dont la phase 1 calcule le taux neutre par `taux_neutre` (signature de
    `bloc_8.taux_neutre_suivant`) ; sous-classe sans attribut d'instance, même déclaration
    (composition dans `tests/`, précédent `bloc_9_compose`, jamais un drapeau dans `src/`, F1).
    Le corps est une copie de `BanqueCentrale.phase_1` où seul l'appel de BC2 change, l'écart de
    taux du joueur (`ecart_taux`) compris : sa fidélité est soumise à K2
    (`test_131_k2_copie_du_bloc_8_au_bit`, `test_131_k2_sous_un_ecart_de_taux`)."""

    def phase_1(self, vue):
        table = vue.parametres.banque_centrale
        pi_prec = vue.glissement()
        pi_etoile = vue.ouverture.pi_etoile
        r_hat = vue.ouverture.r_hat_etoile
        i_regle = bloc_8.taux_indique_par_la_regle(r_hat, pi_etoile, pi_prec, table.a_pi)
        i_CB = bloc_8.taux_directeur(i_regle, vue.lire("ecart_taux"))
        vue.ecrire_pas("i_regle", i_regle)
        vue.ecrire_pas("i_CB", i_CB)
        vue.ecrire_etat("r_hat_etoile",
                        taux_neutre(r_hat, pi_prec, pi_etoile, par_pas(table.a_I)))
        vue.ecrire_etat("pi_e", bloc_8.anticipation_suivante(vue.ouverture.pi_e, pi_prec,
                                                             par_pas(table.lambda_e)))
        vue.ecrire_etat("pi_etoile", bloc_8.cible_suivante(pi_etoile))
        vue.ecrire_pas("theta_CB", bloc_8.part_a_l_emission(table.theta_CB))
        i_pas = par_pas(TauxDeFlux(i_CB))
        vue.ecrire_pas("Pi_CB", bloc_8.resultat(i_pas, vue.ouverture.B_CB, i_pas,
                                                vue.ouverture.L_CB, i_pas, vue.ouverture.Res))

    return type("BanqueCentraleComposee", (BanqueCentrale,),
                {"__slots__": (), "phase_1": phase_1})()


def _ordonnanceur_131(socle, sentier, forme):
    """Socle complet aux tables du sentier ; bloc 8 réel sous (L) (P415), composé sous la forme
    arithmétique historique sous (A)."""
    rendus = assemblage.blocs_du_socle_complet()
    if forme == ARITHMETIQUE:
        bc = bloc_8_compose(taux_neutre_suivant_arithmetique)
        rendus = tuple(bc if b.declaration.radical == "banque_centrale" else b for b in rendus)
    return ordo.assembler(PHASES, rendus, socle.parametres_du_sentier(sentier),
                          assemblage.ENTREES_DU_SOCLE)


class _ReleveDe131:
    """Observateur léger : par pas t, r̂*_{t+1} (état t + 1) et P_t (tête du registre t + 1)."""

    __slots__ = ("prix", "r_hat")

    def __init__(self, etat):
        self.r_hat = [etat.r_hat_etoile]  # r̂*_t d'ouverture, t = 0, …, H
        self.prix = []  # P_t, t = 0, …, H − 1

    def relever(self, e):
        if type(e) is FinDePas:
            self.r_hat.append(e.etat.r_hat_etoile)
            self.prix.append(e.etat.registre_prix[0])


class Trajectoire131(NamedTuple):
    r_hat: list
    prix: list  # P_k, k = −13, …, H − 1 (indice k + 13)
    a_I_pas: float
    pi_etoile: float
    arret: Exception | None
    etat: schema.EtatPays  # état d'ouverture du pas H (dernier état atteint si arrêt)


def _trajectoire_131(socle, forme, lambda_e, delta, nb_pas=H_131, choc_r_hat=0.0):
    sentier = socle.sentier(PI_131, lambda_e=lambda_e)
    o = _ordonnanceur_131(socle, sentier, forme)
    etat = socle.etat_initial(sentier, choc_pi_e0=delta)
    if choc_r_hat != 0.0:
        etat = dataclasses.replace(etat, r_hat_etoile=etat.r_hat_etoile + choc_r_hat)
    releve = _ReleveDe131(etat)
    passe = tuple(reversed(etat.registre_prix))  # P_{−13}, …, P_{−1}
    entrees = assemblage.entrees_du_tour()
    arret = None
    try:
        for _ in range(nb_pas):
            etat = ordo.executer_pas(etat, entrees, o, releve)
    except (ArretNoyau, ArretMoteur) as e:
        arret = e
    table = socle.parametres_du_sentier(sentier).banque_centrale
    return Trajectoire131(releve.r_hat, list(passe) + releve.prix, par_pas(table.a_I),
                          socle.etat_initial(sentier).pi_etoile, arret, etat)


def _trajectoires_131(socle, forme, nb_pas=H_131):
    """(forme, λ_e, Δ) → `Trajectoire131` : neuf trajectoires de `nb_pas` pas (six essais, trois
    contrôles Δ = 0), π* = 2 %, depuis l'état initial résolu aux tables du sentier à λ_e."""
    return {(forme, lam, delta): _trajectoire_131(socle, forme, lam, delta, nb_pas)
            for lam in LAMBDAS_131 for delta in (0.0, *CHOCS_131)}


@pytest.fixture(scope="module")
def mesure_131(socle):
    """`_trajectoires_131` sous (L), bloc 8 réel, à H pas."""
    return _trajectoires_131(socle, LOG)


# C11 (P427) : choc sur r̂*_0, bloc 8 réel (L) ; contrôle apparié : `mesure_131[LOG, λ_e, 0.0]`.
CHOC_R_HAT_C11 = 0.005  # δ sur r̂*_0, fraction par an (+0,5 point, mesure de `monnaie`)


@pytest.fixture(scope="module")
def c11_131(socle):
    """λ_e → `Trajectoire131` : bloc 8 réel (L), r̂*_0 + δ depuis l'état initial résolu, π* = 2 %,
    H pas, aux trois λ_e de `LAMBDAS_131`."""
    return {lam: _trajectoire_131(socle, LOG, lam, 0.0, choc_r_hat=CHOC_R_HAT_C11)
            for lam in LAMBDAS_131}


def _moyenne_de_fenetre(serie, fin):
    """Moyenne de `serie` (indexée par t) sur [fin − 12 ; fin − 1]."""
    return math.fsum(serie[fin - FENETRE_131:fin]) / FENETRE_131


def _r_et_l(essai, controle, fin):
    """R (point de % par an) et L (log) sur [fin − 12 ; fin − 1] ; P_t à l'indice t + 13."""
    r = 100.0 * _moyenne_de_fenetre([a - b for a, b in zip(essai.r_hat, controle.r_hat)], fin)
    ln_p = [math.log(a / b) for a, b in zip(essai.prix[13:], controle.prix[13:])]
    return r, _moyenne_de_fenetre(ln_p, fin)


def _ln_p_sur_p_etoile(traj, p_0, k):
    """ln(P_k/P*_k), P*_k = P_0 (1 + π*)^{k/n_a}."""
    return math.log(traj.prix[k + 13] / p_0) - k / N_A * math.log1p(traj.pi_etoile)


def _glissements(traj, nb_pas):
    """π_{t−1} = P_{t−1}/P_{t−13} − 1, t = 0, …, nb_pas − 1 (même calcul que le registre)."""
    return [traj.prix[t + 12] / traj.prix[t] - 1.0 for t in range(nb_pas)]


def _jensen(traj, nb_pas=H_131):
    """J_H = (a_I/n_a) Σ_{t<H} [π_{t−1} − ln(1 + π_{t−1}) − (π* − ln(1 + π*))], fraction."""
    pe = traj.pi_etoile - math.log1p(traj.pi_etoile)
    return traj.a_I_pas * math.fsum(p - math.log1p(p) - pe for p in _glissements(traj, nb_pas))


def _residu_telescopique(traj, forme, p_0, nb_pas=H_131):
    """K3 : r̂*_H − r̂*_0 − (a_I/n_a)[Σ_{k=H−13}^{H−2} ln(P_k/P*_k) − Σ_{k=−13}^{−2}
    ln(P_k/P*_k)], moins J_H sous (A) ; fraction par an."""
    fin = math.fsum(_ln_p_sur_p_etoile(traj, p_0, k) for k in range(nb_pas - 13, nb_pas - 1))
    debut = math.fsum(_ln_p_sur_p_etoile(traj, p_0, k) for k in range(-13, -1))
    residu = traj.r_hat[nb_pas] - traj.r_hat[0] - traj.a_I_pas * (fin - debut)
    return residu - _jensen(traj, nb_pas) if forme == ARITHMETIQUE else residu


def _delta_131(delta):
    return "0 (contrôle)" if delta == 0.0 else f"{delta:+g}"


def _p_0(mesure_131, forme, lambda_e):
    """P_0 simulé du contrôle apparié (forme, λ_e, Δ = 0), ancre de P* : indice des prix du pas 0
    (indice 13 de `prix`)."""
    return mesure_131[forme, lambda_e, 0.0].prix[13]


def _arrets_131(mesure_131):
    """K1 : (forme, λ_e, Δ) → (pas atteint, exception) des trajectoires arrêtées."""
    return {cle: (len(t.prix) - 13, t.arret) for cle, t in mesure_131.items()
            if t.arret is not None}


def _publication_des_arrets_131(arrets):
    """(titre, lignes) des arrêts captés (K1)."""
    return ("#131, K1 : arrêts captés (non concluant)",
            [f"{cle} : pas atteint {pas} ; {arret!r}" for cle, (pas, arret) in arrets.items()])


def _exiger_k1(mesure_131):
    """K3, K4 et la publication supposent les trajectoires menées à H : sinon, non concluant
    (K1), sans lever d'`IndexError`."""
    if _arrets_131(mesure_131):
        pytest.skip("non concluant : K1")


def _au_bit(valeur):
    """Forme comparable au bit (K2) : chaque flottant par `float.hex` (−0,0 distinct de +0,0, NaN
    égal à lui-même), récursivement dans les n-uplets, listes et dictionnaires (clés triées par
    `repr`)."""
    if isinstance(valeur, float):
        return float.hex(valeur)
    if isinstance(valeur, (tuple, list)):
        return tuple(_au_bit(x) for x in valeur)
    if isinstance(valeur, dict):
        return tuple(sorted(((k, _au_bit(x)) for k, x in valeur.items()),
                            key=lambda kx: repr(kx[0])))
    return valeur


def _premier_ecart_k2(socle, nb_pas=NB_PAS_K2, ecart_taux=lambda t: 0.0):
    """K2 : premier pas où `bloc_8_compose(bloc_8.taux_neutre_suivant)` s'écarte au bit du bloc 8
    réel, `None` s'il n'y en a pas (grandeurs comparées : `test_131_k2_copie_du_bloc_8_au_bit`) ;
    `ecart_taux` : t → écart de taux du joueur, le même des deux côtés."""
    sentier = socle.sentier(PI_131, lambda_e=0.2)
    tables = socle.parametres_du_sentier(sentier)
    rendus = assemblage.blocs_du_socle_complet()
    compose = bloc_8_compose(bloc_8.taux_neutre_suivant)
    assert type(compose) is not BanqueCentrale and isinstance(compose, BanqueCentrale)
    composes = tuple(compose if b.declaration.radical == "banque_centrale" else b
                     for b in rendus)
    suites = []
    for blocs_du_banc in (rendus, composes):
        o = ordo.assembler(PHASES, blocs_du_banc, tables, assemblage.ENTREES_DU_SOCLE)
        etat = socle.etat_initial(sentier, choc_pi_e0=0.01)
        releve = Releve()
        assemblage.derouler(etat, nb_pas, o, releve,
                            lambda t: assemblage.entrees_du_tour(ecart_taux=ecart_taux(t)))
        assert all(p["variables"]["i_CB"] == p["variables"]["i_regle"] + ecart_taux(p["t"])
                   for p in releve.pas), "écart de taux non injecté"
        suites.append([_au_bit({**{k: v for k, v in p.items() if k != "etat"},
                                "etat": [getattr(p["etat"], c) for c in schema.CHAMPS]})
                       for p in releve.pas])
    reel, compose_ = suites
    assert len(reel) == len(compose_) == nb_pas
    return next((t for t, (a, b) in enumerate(zip(reel, compose_)) if a != b), None)


def test_131_k2_copie_du_bloc_8_au_bit(socle):
    """K2 (#131) : `bloc_8_compose(bloc_8.taux_neutre_suivant)` reproduit au bit le bloc 8 réel,
    λ_e = 0,2, Δ = +0,01, 720 pas : à chaque pas, états de fin de pas (tous les champs du
    schéma), variables du pas, grandeurs d'ouverture et montants exécutés de chaque ligne (et
    leurs termes) du relevé, flottants comparés par `float.hex`. Garde de la forme (A) mesurée
    par `outils/forme_arithmetique_131.py` : elle ne diffère du moteur que par BC2."""
    ecart = _premier_ecart_k2(socle)
    assert ecart is None, f"pas {ecart}"


def test_131_k2_sous_un_ecart_de_taux(socle):
    """K2 sous un écart de taux du joueur non nul, variable et des deux signes, 24 pas : la copie du
    bloc 8 le lit comme le bloc réel, au bit, et l'écart a lieu à chaque pas (`_premier_ecart_k2`).
    Mutations : écart ignoré par la copie ; Π^CB au taux de la règle."""
    ecart = _premier_ecart_k2(socle, 24, lambda t: (0.01, -0.005, 0.02)[t % 3])
    assert ecart is None, f"pas {ecart}"


def test_131_k1_aucun_arret_ni_refus(mesure_131, publier):
    """K1 (#131) : aucun arrêt du noyau ni refus du moteur sur les neuf trajectoires de H pas
    sous (L)."""
    arrets = _arrets_131(mesure_131)
    if arrets:
        publier(*_publication_des_arrets_131(arrets))
    assert not arrets


def _k3_131(mesure_131, nb_pas=H_131):
    """K3 : (titre, lignes, (forme, λ_e, Δ) → résidu de l'identité télescopique au pas
    `nb_pas`)."""
    residus = {(forme, lam, delta): _residu_telescopique(t, forme, _p_0(mesure_131, forme, lam),
                                                         nb_pas)
               for (forme, lam, delta), t in mesure_131.items()}
    return (f"#131, K3 : résidus des identités télescopiques, H = {nb_pas} pas, seuil "
            f"{SEUIL_K3:g} (fraction par an ; {ETIQUETTE})",
            [f"{forme}, λ_e = {lam:g}, Δ = {_delta_131(delta)} : {r:+.3e}"
             for (forme, lam, delta), r in residus.items()],
            residus)


def _k3_tenu(residus):
    return all(abs(r) <= SEUIL_K3 for r in residus.values())


def test_131_k3_identites_telescopiques(mesure_131, publier):
    """K3 (#131) : identités télescopiques à 1e−11 (absolu, fraction par an) sur les neuf
    trajectoires sous (L) : r̂*_H − r̂*_0 = (a_I/n_a)[Σ_{k=H−13}^{H−2} ln(P_k/P*_k) −
    Σ_{k=−13}^{−2} ln(P_k/P*_k)]. Sous (A), même écart plus le terme de Jensen J_H
    (`outils/forme_arithmetique_131.py`)."""
    _exiger_k1(mesure_131)
    titre, lignes, residus = _k3_131(mesure_131)
    publier(titre, lignes)
    assert _k3_tenu(residus), residus


def test_131_c11_arrivee_du_niveau_des_prix_apres_un_choc_sur_r_hat(mesure_131, c11_131,
                                                                   publier):
    """C11 (P427 ; fiche 8, critère 6 (e)) sous BC2 en log : après un choc δ = +0,5 point sur
    r̂*_0 depuis l'état initial résolu, π* = 2 %, bloc 8 réel, contrôle apparié sans choc
    (`mesure_131`, (L), Δ = 0), L = ln(P_t/P_t,c) moyen sur [H − 12 ; H − 1], H = 14 228 pas :
    |L + δ/a_I| ≤ ε_L = 4e−8 (seuil « niveau ramené au sentier » du protocole de #131) à chacun
    des trois λ_e : a_I est un coefficient de niveau, l'arrivée ne dépend pas de λ_e. Aucun arrêt
    du noyau ni refus du moteur. R = r̂*_t − r̂*_t,c sur la même fenêtre, publié sans seuil."""
    lignes, ecarts = [], {}
    for lam, essai in c11_131.items():
        assert essai.arret is None, (lam, len(essai.prix) - 13, essai.arret)
        controle = mesure_131[LOG, lam, 0.0]
        assert controle.arret is None, (lam, controle.arret)
        r, ln_p = _r_et_l(essai, controle, H_131)
        cible = -CHOC_R_HAT_C11 / (essai.a_I_pas * N_A)
        ecarts[lam] = ln_p - cible
        lignes.append(f"λ_e = {lam:g} : L = {ln_p:+.9e} ; −δ/a_I = {cible:+.9e} ; écart "
                      f"{ln_p - cible:+.2e} ; R = {r:+.2e} point")
    publier(f"#131, C11 (P427), choc δ = {CHOC_R_HAT_C11:+g} sur r̂*_0, π* = 2 %, H = {H_131} "
            f"pas, BC2 en log (seuil |L + δ/a_I| ≤ {EPSILON_L:g} ; {ETIQUETTE})", lignes)
    assert all(abs(e) <= EPSILON_L for e in ecarts.values()), ecarts


ETA_C1 = 0.01  # fraction de δ/a_I : seuil du changement de signe de P2 (critère de #236)
TOURS_D_UNE_PARTIE = 120


def test_131_c1_rattrapage_partiel_puis_changement_de_signe(mesure_131, c11_131, publier):
    """Rattrapage du niveau des prix après un choc δ = +0,5 point sur r̂*_0 (#236 ; critère de
    `monnaie` écrit avant l'essai, § 2), λ_e = 0,2, bloc 8 réel (L), π* = 2 %, contrôle apparié
    `mesure_131[(L), 0,2, 0]`, H = 14 228 pas ; g_t = L_t + δ/a_I, L_t = ln(P_t/P_t,c), écart au
    point d'arrivée −δ/a_I (C11). Propriétés (signe, ordre, délai ; aucune valeur reproduite) :

    - P1, rattrapage partiel en une partie : g_t > 0 pour t ∈ [0 ; 119] et 0 < g_119 < g_{−1} = δ/a_I
      (« plus qu'une partie », énoncé destiné au joueur) ;
    - P2, changement de signe ultérieur : il existe t ∈ [120 ; H − 1] tel que g_t < −η δ/a_I,
      η = 0,01 ;
    - P3, arrivée (C11, réassertée sur les mêmes données) : |L̄_[H−12 ; H−1] + δ/a_I| ≤ ε_L = 4e−8.

    λ_e est figé à 0,2 par le banc de #131 (`mesure_131`, `c11_131`), non lu dans la table : le
    recalage de λ_e (0,30 puis 2,7 pour #163, puis 2,5 par M38, en vigueur) ne change pas ce test, et
    les propriétés P1 à P3 à la valeur de la table n'y sont pas mesurées. Dépend de a_I (table) : un
    échec après recalibration de a_I est un changement de résultat à rapporter, pas un test à
    ajuster."""
    essai, controle = c11_131[0.2], mesure_131[LOG, 0.2, 0.0]
    assert essai.arret is None and controle.arret is None, (essai.arret, controle.arret)
    cible = CHOC_R_HAT_C11 / (essai.a_I_pas * N_A)  # δ/a_I
    g = [math.log(a / b) + cible for a, b in zip(essai.prix[12:], controle.prix[12:])]  # t = −1, …
    g_moins_un, g_fin_de_partie = g[0], g[TOURS_D_UNE_PARTIE]
    minimum = min(range(TOURS_D_UNE_PARTIE, H_131), key=lambda t: g[t + 1])
    _, ln_p = _r_et_l(essai, controle, H_131)
    publier(f"#236, C1 : rattrapage du niveau des prix, choc δ = {CHOC_R_HAT_C11:+g} sur r̂*_0, "
            f"λ_e = 0,2, π* = 2 %, H = {H_131} pas ({ETIQUETTE})", [
                f"g_−1 = {g_moins_un:+.6e} ; δ/a_I = {cible:+.6e} ; g_119 = {g_fin_de_partie:+.6e}",
                f"min g_t sur [120 ; H − 1] = {g[minimum + 1]:+.6e} au pas {minimum} ; seuil "
                f"−η δ/a_I = {-ETA_C1 * cible:+.6e}",
                f"L̄ + δ/a_I = {ln_p + cible:+.2e} (seuil {EPSILON_L:g})"])
    assert all(x > 0.0 for x in g[1:TOURS_D_UNE_PARTIE + 1])  # P1
    assert 0.0 < g_fin_de_partie < g_moins_un and g_moins_un == cible
    assert g[minimum + 1] < -ETA_C1 * cible, (minimum, g[minimum + 1])  # P2
    assert abs(ln_p + cible) <= EPSILON_L, ln_p + cible  # P3


def _mesures_131(mesure_131, fin=H_131):
    """(forme, λ_e, Δ) → (R, L) à l'horizon `fin`, Δ ≠ 0."""
    return {(forme, lam, delta): _r_et_l(essai, mesure_131[forme, lam, 0.0], fin)
            for (forme, lam, delta), essai in mesure_131.items() if delta != 0.0}


def _k4_131(mesure_131, fin=H_131, fin_prime=H_PRIME_131):
    """K4 : (titre, lignes, (forme, λ_e, Δ) → (R_H − R_H′, L_H − L_H′)), H = `fin`,
    H′ = `fin_prime`."""
    a_h, a_hp = _mesures_131(mesure_131, fin), _mesures_131(mesure_131, fin_prime)
    ecarts = {cle: (a_h[cle][0] - a_hp[cle][0], a_h[cle][1] - a_hp[cle][1]) for cle in a_h}
    return (f"#131, K4 : R_H − R_H′ (point) et L_H − L_H′, H = {fin}, H′ = {fin_prime} "
            f"(seuils {SEUIL_K4_R:g} point, {SEUIL_K4_L:g} ; {ETIQUETTE})",
            [f"{forme}, λ_e = {lam:g}, Δ = {delta:+g} : {dr:+.3e} point ; {dl:+.3e}"
             for (forme, lam, delta), (dr, dl) in ecarts.items()],
            ecarts)


def _k4_tenu(ecarts):
    return all(abs(dr) <= SEUIL_K4_R and abs(dl) <= SEUIL_K4_L for dr, dl in ecarts.values())


def test_131_k4_arrivee_atteinte(mesure_131, publier):
    """K4 (#131) : |R_H − R_{H′}| ≤ 1e−7 point et |L_H − L_{H′}| ≤ 4e−9, H′ = 10 671, sur les
    six essais sous (L). Tenu à H (mesure du rang 4 de la ligne 14) : l'extension unique à 2H que
    prévoit le protocole n'est pas codée ; un échec ici est « non concluant », et l'extension se
    déclare alors par un commit (au-delà, rapport au mainteneur)."""
    _exiger_k1(mesure_131)
    titre, lignes, ecarts = _k4_131(mesure_131)
    publier(titre, lignes)
    assert _k4_tenu(ecarts), ecarts


def classer_131(r_par_cle):
    """Classification d'une forme (#131, constat) : `r_par_cle` : (λ_e, Δ) → R (point).

    Classes testées dans cet ordre de priorité, la première vérifiée l'emporte :
    1. (F) si max |R| ≤ ε_R ; testée en premier, elle rend aussi (F) quand max |R| ≤ ε_R alors
       que D_R > ε_R pour un signe (possible puisque D_R ≤ 2 max |R|), cas que le protocole de
       `monnaie` ne tranche pas ;
    2. (C) si D_R > ε_R pour un signe au moins ;
    3. (I) si |R| > ε_R partout (et donc D_R ≤ ε_R pour les deux signes) ;
    4. « non classée » sinon (aucun D_R > ε_R, |R| ≤ ε_R pour une clé au moins, max |R| > ε_R) :
       issue ajoutée hors protocole, qui n'existe que pour rendre le prédicat total et ne change
       aucun classement des trois classes du protocole."""
    d_r = {delta: max(r_par_cle[lam, delta] for lam in LAMBDAS_131)
           - min(r_par_cle[lam, delta] for lam in LAMBDAS_131) for delta in CHOCS_131}
    if max(abs(r) for r in r_par_cle.values()) <= EPSILON_R:
        return "(F) r̂* fixé par la boucle", d_r
    if any(d > EPSILON_R for d in d_r.values()):
        return "(C) continuum de r̂* au socle complet", d_r
    if all(abs(r) > EPSILON_R for r in r_par_cle.values()):
        return "(I) écart permanent indépendant de λ_e", d_r
    return "non classée", d_r


def test_classer_131_sur_des_valeurs_synthetiques():
    """Prédicat de classification de #131 sur des valeurs écrites à la main."""
    def valeurs(f):
        return {(lam, d): f(lam, d) for lam in LAMBDAS_131 for d in CHOCS_131}
    assert classer_131(valeurs(lambda lam, d: 1e-7))[0].startswith("(F)")
    assert classer_131(valeurs(lambda lam, d: 1e-4 * lam))[0].startswith("(C)")
    assert classer_131(valeurs(lambda lam, d: 1e-4 + 1e-8 * lam))[0].startswith("(I)")
    assert classer_131(valeurs(lambda lam, d: 1e-4 if d > 0 else 1e-8))[0] == "non classée"
    # max |R| ≤ ε_R et D_R > ε_R (± 0,9 ε_R aux λ_e extrêmes) : (F), priorité de (F) sur (C)
    bord = valeurs(lambda lam, d: {0.1: 0.9, 0.2: 0.0, 0.4: -0.9}[lam] * EPSILON_R)
    classe, d_r = classer_131(bord)
    assert all(d > EPSILON_R for d in d_r.values()) and classe.startswith("(F)")


def _arrivee_a_l_echelle_nominale(etat, etat_c):
    """Réserve R4 de `monnaie` (#131, hors protocole, sans seuil) : écarts de l'état `etat` à
    l'état apparié du contrôle `etat_c`, rapportés à ln(P/P_c), P = tête du registre des prix.

    Rend (ln(P/P_c), (max |x/x_c − 1|, nom) des variables d'état réelles et sans dimension
    (invariance `VOLUME` ou `SANS_DIMENSION`), (max |ln(x/x_c) − ln(P/P_c)|, nom) des variables
    nominales (`NOMINAL` : positions, V^flux, variables nominales des blocs) et des niveaux du
    registre des prix (`INDICE`), noms des variables nulles aux deux états, écartées). Le
    compteur de pas `t` (entier) est écarté ; un rapport nul, négatif ou de dénominateur nul
    rend +inf."""
    ln_p = math.log(etat.registre_prix[0] / etat_c.registre_prix[0])
    reels, nominaux, nulles = [], [], []
    for v in schema.VARIABLES:
        if v.type is int:
            continue
        a, b = getattr(etat, v.nom), getattr(etat_c, v.nom)
        paires = (tuple((f"{v.nom}[{k}]", x, y) for k, (x, y) in enumerate(zip(a, b)))
                  if v.type is tuple else ((v.nom, a, b),))
        for nom, x, y in paires:
            if x == 0.0 and y == 0.0:
                nulles.append(nom)
            elif v.invariance in (Invariance.NOMINAL, Invariance.INDICE):
                q = x / y if y != 0.0 else math.inf
                nominaux.append((abs(math.log(q) - ln_p) if 0.0 < q < math.inf else math.inf,
                                 nom))
            else:
                reels.append((abs(x / y - 1.0) if y != 0.0 else math.inf, nom))
    return ln_p, max(reels), max(nominaux), nulles


def _publication_131(mesure_131, socle, forme, fin=H_131):
    """#131, point 2 : (titre, lignes) de la mesure publiée sous `forme`, à π* = 2 %,
    λ_e ∈ {0,1 ; 0,2 ; 0,4} et Δ = ± 1 point sur π^e_0, moyennes sur [H − 12 ; H − 1], H = `fin` :
    R = r̂*_t − r̂*_t,c (point de % par an), r̂*_t,c − r̄ ; L = ln(P_t/P_t,c), ln(P_t/P*_t) avec
    P*_t = P_0 (1 + π*)^{t/n_a}, P_0 simulé du contrôle apparié ; coefficient en Δ², R/Δ² (R et Δ
    en fraction), et L/Δ² (hors protocole) ; D_R = max_λ R − min_λ R par signe ; sous (A),
    J_H − J_H,c ; contrôle de `monnaie` (rang 2) r̂*_{∞,c} − [ϱ̄_L − ϖ_L/(1 + π*)], r̂*_{∞,c}
    moyenne du contrôle sur la même fenêtre. Classification de la forme (ε_R = 1e−6 point) et,
    sous (L), niveau des prix « ramené au sentier » si max |L| ≤ ε_L = 4e−8. Sous (A), réserve R4
    de `monnaie` (hors protocole, sans seuil) : à l'état d'ouverture du pas H, par λ_e et par
    signe, écart maximal des grandeurs réelles et sans dimension au contrôle apparié et des
    grandeurs nominales et positions à ln(P/P_c) (`_arrivee_a_l_echelle_nominale`)."""
    mesures = _mesures_131(mesure_131, fin)
    lignes = []
    for lam in LAMBDAS_131:
        sentier = socle.sentier(PI_131, lambda_e=lam)
        controle = mesure_131[forme, lam, 0.0]
        p_0 = _p_0(mesure_131, forme, lam)
        r_c = _moyenne_de_fenetre(controle.r_hat, fin)
        p_c = _moyenne_de_fenetre(
            [_ln_p_sur_p_etoile(controle, p_0, t) for t in range(fin)], fin)
        norme = sentier.s["rho_bar_L"] - sentier.par.varpi_L / (1.0 + PI_131)
        lignes.append(
            f"λ_e = {lam:g}, contrôle : r̂*_c − r̄ = {100 * (r_c - sentier.par.rbar):+.3e} "
            f"point ; r̂*_∞,c − [ϱ̄_L − ϖ_L/(1 + π*)] = {100 * (r_c - norme):+.3e} point ; "
            f"ln(P_c/P*) = {p_c:+.3e}")
        for delta in CHOCS_131:
            essai = mesure_131[forme, lam, delta]
            r, ln_p = mesures[forme, lam, delta]
            p_e = _moyenne_de_fenetre(
                [_ln_p_sur_p_etoile(essai, p_0, t) for t in range(fin)], fin)
            jensen = (f" ; J_H − J_H,c = {_jensen(essai, fin) - _jensen(controle, fin):+.3e}"
                      if forme == ARITHMETIQUE else "")
            lignes.append(
                f"λ_e = {lam:g}, Δ = {delta:+g} : R = {r:+.4e} point ; "
                f"R/Δ² (R et Δ en fraction) = {r / 100 / delta ** 2:+.3e} ; "
                f"L = {ln_p:+.4e} ; L/Δ² = {ln_p / delta ** 2:+.4e} ; "
                f"ln(P/P*) = {p_e:+.4e}" + jensen)
    classe, d_r = classer_131({(lam, d): mesures[forme, lam, d][0]
                               for lam in LAMBDAS_131 for d in CHOCS_131})
    lignes.append("D_R (point) : " + " ; ".join(f"Δ = {d:+g} : {v:.4e}"
                                                for d, v in d_r.items()))
    max_l = max(abs(mesures[forme, lam, d][1]) for lam in LAMBDAS_131 for d in CHOCS_131)
    d_l = {d: max(mesures[forme, lam, d][1] for lam in LAMBDAS_131)
           - min(mesures[forme, lam, d][1] for lam in LAMBDAS_131) for d in CHOCS_131}
    lignes.append(f"max |L| = {max_l:.4e} ; D_L : "
                  + " ; ".join(f"Δ = {d:+g} : {v:.4e}" for d, v in d_l.items()))
    lignes.append(f"classification : {classe}")
    if forme == ARITHMETIQUE:
        lignes.append("arrivée = état du contrôle remis à une autre échelle nominale (racine "
                      "nominale) ; état d'ouverture du pas H, hors protocole, sans seuil :")
        nulles = set()
        for lam in LAMBDAS_131:
            for delta in CHOCS_131:
                ln_p, (e_r, n_r), (e_n, n_n), zeros = _arrivee_a_l_echelle_nominale(
                    mesure_131[forme, lam, delta].etat, mesure_131[forme, lam, 0.0].etat)
                nulles.update(zeros)
                lignes.append(
                    f"λ_e = {lam:g}, Δ = {delta:+g} : ln(P/P_c) = {ln_p:+.4e} ; réelles et "
                    f"sans dimension, max |x/x_c − 1| = {e_r:.2e} ({n_r}) ; nominales et "
                    f"positions, max |ln(x/x_c) − ln(P/P_c)| = {e_n:.2e} ({n_n})")
        lignes.append("nulles aux deux états, écartées : " + ", ".join(sorted(nulles)))
    if forme == LOG:
        lignes.append("niveau des prix : " + ("ramené au sentier" if max_l <= EPSILON_L
                                              else "non ramené au sentier (max |L| > ε_L)"))
    return (f"#131, point 2, forme {forme}, π* = 2 %, H = {fin} pas, moyennes sur "
            f"[H − 12 ; H − 1] ({ETIQUETTE} ; constat sans verdict du modèle)", lignes)


def test_131_mesure_de_l_arrivee_publiee(mesure_131, socle, publier):
    """#131, point 2 (constat sans verdict du modèle, visa `monnaie`), forme (L), bloc 8 réel, BC2
    en log depuis P415, H = 14 228 pas : grandeurs de `_publication_131`. Aucune assertion : la
    validité est jugée par K1 à K4 (non concluant si K1 ne l'est pas)."""
    _exiger_k1(mesure_131)
    publier(*_publication_131(mesure_131, socle, LOG))

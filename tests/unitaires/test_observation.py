"""Observation hors de l'état : protocole, relevé des résidus, suppression, imports (issue #96).

Contrat : ADR 0012, E1 et E2 ; critères de #96 et leur complément du rang 1b
(aucun contrôle ne lit `observation/`, la reprise couvre le relevé). L'
ordonnanceur (#97) n'intervient pas : le pas d'essai ci-dessous en tient le
rôle, avec des flux tirés par un générateur à graine explicite (graine du
pays, t), si bien qu'un pas repris d'une sauvegarde tire les mêmes flux.
"""

import ast
import dataclasses
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from nations.etat.sauvegarde import charger, sauvegarder
from nations.etat.schema import EtatPays
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.noyau.grand_livre import ClotureDePhase, FluxPropose, ouvrir_pas
from nations.observation.cout import ReleveDuCout
from nations.observation.observateur import FinDePas, Observateur, ObservateurNul
from nations.observation.residus import (
    IDENTITE_CUMULEE,
    NIVEAU_IDENTITE_CUMULEE,
    ReleveDesResidus,
)

RACINE = Path(__file__).resolve().parents[2]
NATIONS = RACINE / "src" / "nations"
EPS = 1e-12

OUVERTURE = {"D_H": 600.0, "D_F": 400.0, "L": 500.0, "B_H": 200.0, "B_Bk": 300.0,
             "B_CB": 100.0, "Res": 50.0, "L_CB": 20.0, "M_G": 150.0, "K": 900.0, "IN": 100.0}


@dataclasses.dataclass(frozen=True)
class CadreDouble:
    """Double des paramètres du cadre (#97) : la tolérance ε, sans dimension (ε_V fusionnée
    dans ε, ADR 0017, point 13)."""

    tolerance_identite_pas: float = EPS


CADRE = CadreDouble()

# Variables d'état des blocs (schéma v4, YD_m1 au rang 3, ti, y_m1, T_F_m1, varrho_bar_L au
# rang 4 de J3-d1 ; schéma v5, Y_HS_m1, #132), valeurs d'essai dans leurs domaines.
VARIABLES_DES_BLOCS = {"v_e": 1.0, "IN_vol": 1.4, "pr": 1.0, "K_vol": 24.0, "W": 0.8,
                       "U": 0.05, "N": 0.95, "N_pa": 1.0, "mu_tilde": 0.22314355131420976,
                       "YD_m1": 0.7, "varrho_bar_D": 0.0002, "ti": 0.14, "y_m1": 1.0, "T_F_m1": 0.0,
                       "varrho_bar_L": 0.0296, "i_L": 0.0502, "i_D": 0.0202, "pi_e": 0.02,
                       "r_hat_etoile": 0.01, "pi_etoile": 0.02, "Y_HS_m1": 0.8}


def etat_initial(identifiant="A", graine=20261007, decalage=0.0):
    """État d'essai ; V^flux = V^stock + décalage × S de chaque secteur."""
    p = dict(OUVERTURE)
    v = {cat.VALEUR_NETTE_FLUX[s]: idt.valeur_nette_stock(p, s) for s in cat.SECTEURS}
    registre = tuple(1.02 ** (-u / 12) for u in range(1, 14))
    e = EtatPays(identifiant=identifiant, graine=graine, t=0, registre_prix=registre, **p, **v,
                 **VARIABLES_DES_BLOCS)
    gl = ouvrir_pas(e, CADRE)
    return dataclasses.replace(e, **{
        cat.VALEUR_NETTE_FLUX[s]: v[cat.VALEUR_NETTE_FLUX[s]] + decalage * gl.echelle(s)
        for s in cat.SECTEURS})


def plan_du_pas(etat):
    """Flux du pas, tirés à la graine (graine du pays, t) : signes admis par chaque ligne."""
    rng = np.random.default_rng([etat.graine, etat.t])
    plan = {}
    for ligne in cat.LIGNES:
        if ligne.proposant is None or ligne.identifiant == "21":
            continue
        bas = -4.0 if ligne.admet_negatif and ligne.identifiant != "7" else 0.0
        plan[ligne.identifiant] = FluxPropose(
            ligne.identifiant, {t.nom: float(rng.uniform(bas, 4.0)) for t in ligne.termes},
            ligne.proposant)
    return plan


def pas_d_essai(etat, observateur):
    """Un pas : onze clôtures relevées, puis l'état t + 1 assemblé et relevé.

    Tient le rôle de l'ordonnanceur (#97, testé dans `test_moteur_ordonnanceur.py`) ; le
    registre n'est pas avancé. Sans bloc ni moteur, la fin du pas ne porte ni variable du
    pas ni grandeur calculée à l'ouverture (n-uplets vides).
    """
    gl = ouvrir_pas(etat, CADRE)
    plan = plan_du_pas(etat)
    for phase in cat.PHASES:
        for ligne in cat.LIGNES_DE_LA_PHASE[phase]:
            if ligne.identifiant in plan:
                gl.proposer(plan[ligne.identifiant])
        if phase == "8b":
            perte = plan["16"].montants["Pi_CB"]
            if perte < 0.0:
                gl.declarer_montant_couvert("16", min(-perte, max(0.0, gl.position("M_G"))),
                                            "finances_publiques")
        if phase == "8c":
            remboursement = -min(gl.position("Res"), gl.position("L_CB"))
            gl.proposer(FluxPropose("21", {"Delta_LCB": remboursement}, "banque"))
        observateur.relever(gl.clore_phase(phase))
    fin = gl.clore_pas()
    suivant = dataclasses.replace(etat, t=fin.t, **fin.variables)
    observateur.relever(FinDePas(etat.t, suivant, (), ()))
    return suivant


def trajectoire(etat, n, observateur):
    for _ in range(n):
        etat = pas_d_essai(etat, observateur)
    return etat


def bits(releves):
    return [tuple(struct.pack("<d", x).hex() if type(x) is float else x for x in r)
            for r in releves]


# --------------------------------------------------------------------------
# Protocole
# --------------------------------------------------------------------------


def test_observateurs_satisfont_le_protocole():
    """E1 : une méthode, `relever`, qui ne rend rien ; aucun attribut créé à la volée."""
    cout = ReleveDuCout()
    cout.demarrer()
    observateurs: list[Observateur] = [ObservateurNul(), ReleveDesResidus(), cout]
    for observateur in observateurs:
        assert observateur.relever(FinDePas(0, etat_initial(), (), ())) is None
        assert not hasattr(observateur, "__dict__")


def test_evenements_immuables():
    """E1 : l'observateur reçoit des valeurs immuables (aucune rétroaction possible)."""
    releve = ReleveDesResidus()
    e = etat_initial()
    pas_d_essai(e, releve)
    fin = FinDePas(0, e, (("x", 1.0),), (("mois", 1),))
    with pytest.raises(dataclasses.FrozenInstanceError):
        fin.t = 1
    with pytest.raises(dataclasses.FrozenInstanceError):
        fin.variables_du_pas = ()
    with pytest.raises(dataclasses.FrozenInstanceError):
        fin.etat.K = 0.0
    cloture = ClotureDePhase(0, "3", (("r", "", 0.0),), ())
    with pytest.raises(dataclasses.FrozenInstanceError):
        cloture.rapports = ()


def test_evenement_inconnu_refuse():
    with pytest.raises(TypeError, match="inconnu"):
        ReleveDesResidus().relever({"t": 0})


# --------------------------------------------------------------------------
# Test de suppression : sauvegardes identiques à l'octet
# --------------------------------------------------------------------------


@pytest.mark.parametrize("graine", [1, 2, 20261007])
def test_suppression_de_l_observation_identique_a_l_octet(graine):
    """E1 : avec ObservateurNul ou avec le relevé, la trajectoire sauvegardée est la même à l'octet."""
    e = etat_initial(graine=graine)
    sans = trajectoire(e, 24, ObservateurNul())
    releve = ReleveDesResidus()
    avec = trajectoire(e, 24, releve)
    assert sauvegarder([avec]) == sauvegarder([sans])
    assert len(releve.pas()) == 24 and releve.releves()


# --------------------------------------------------------------------------
# Relevé des résidus (E2)
# --------------------------------------------------------------------------


def test_releve_par_cloture_et_accumulation_par_pas():
    """Un relevé par règle et par clôture ; un point d'accumulation par pas et par secteur."""
    releve = ReleveDesResidus()
    e = etat_initial(decalage=0.5 * EPS)
    trajectoire(e, 6, releve)
    par_cloture = {}
    for t, phase, regle, objet, rapport in releve.releves():
        par_cloture.setdefault((t, phase), []).append(regle)
        assert type(rapport) is float and 0.0 <= rapport <= EPS
    assert len(par_cloture) == 6 * len(cat.PHASES)
    for s in cat.SECTEURS:
        points = releve.accumulation(s)
        assert [t for t, _ in points] == list(range(6))
        # Le décalage injecté à t = 0 est relevé dans le niveau, à chaque pas.
        assert all(0.25 * EPS < r <= EPS for _, r in points)
    rapport, t, phase, objet = releve.maximum(NIVEAU_IDENTITE_CUMULEE)
    assert 0.25 * EPS < rapport <= EPS and phase == "9" and objet in cat.SECTEURS
    # L'incrément du pas, jugé par le noyau, ne porte pas le décalage d'ouverture (ADR 0017,
    # point 8) : il reste au niveau de l'arrondi.
    increment, t, phase, objet = releve.maximum(IDENTITE_CUMULEE)
    assert increment < 0.25 * EPS and (increment == 0.0 or phase == "9")
    assert releve.maximum("règle absente") == (0.0, None, None, None)


def test_accumulation_maximale_sur_les_secteurs_et_les_pas():
    """A d'une graine (#98) : max de |V^stock − V^flux| / S sur les secteurs et les pas, premier
    relevé qui l'atteint ; rapport nul et deux `None` sans relevé."""
    releve = ReleveDesResidus()
    assert releve.accumulation_maximale() == (0.0, None, None)
    trajectoire(etat_initial(decalage=0.5 * EPS), 6, releve)
    rapport, t, secteur = releve.accumulation_maximale()
    assert rapport == max(r for s in cat.SECTEURS for _, r in releve.accumulation(s))
    maximum, t_max, phase, objet = releve.maximum(NIVEAU_IDENTITE_CUMULEE)
    assert (rapport, t, secteur) == (maximum, t_max, objet) and phase == "9"
    assert 0.25 * EPS < rapport <= EPS and secteur in cat.SECTEURS


def test_maximum_ex_aequo_rend_le_premier_releve():
    """Deux rapports égaux au maximum : `maximum` rend le premier relevé, dans l'ordre des clôtures."""
    releve = ReleveDesResidus()
    releve.relever(ClotureDePhase(0, "3", (("r", "ligne 1", 0.25 * EPS),), ()))
    releve.relever(ClotureDePhase(0, "5", (("r", "ligne 2", 0.5 * EPS),), ()))
    releve.relever(ClotureDePhase(1, "3", (("r", "ligne 3", 0.5 * EPS),), ()))
    releve.relever(ClotureDePhase(1, "5", (("r", "ligne 4", 0.1 * EPS),), ()))
    assert releve.maximum("r") == (0.5 * EPS, 0, "5", "ligne 2")


def test_grandeurs_publiees_avec_definition_unite_denominateur_fenetre():
    """E2 : chaque grandeur porte sa définition, son unité, son dénominateur et sa fenêtre."""
    releve = ReleveDesResidus()
    assert all("aucun pas" in g.fenetre for g in releve.grandeurs())
    trajectoire(etat_initial(), 3, releve)
    for g in releve.grandeurs():
        assert g.nom and g.definition and g.denominateur
        assert g.unite == "sans dimension"
        assert "ouverture du pas" in g.denominateur
        assert g.fenetre == "pas 0 à 2 (3 pas clos relevés)"


def test_reprise_couvre_le_releve():
    """C96-3 : relevé avant la sauvegarde + relevé après la reprise = relevé sans interruption, bit à bit."""
    e = etat_initial(decalage=0.3 * EPS)
    continu = ReleveDesResidus()
    fin_continue = trajectoire(e, 12, continu)

    avant = ReleveDesResidus()
    milieu = trajectoire(e, 6, avant)
    repris, = charger(sauvegarder([milieu]))
    apres = ReleveDesResidus()
    fin_reprise = trajectoire(repris, 6, apres)

    assert bits(avant.releves() + apres.releves()) == bits(continu.releves())
    assert avant.pas() + apres.pas() == continu.pas()
    for s in cat.SECTEURS:
        assert bits(avant.accumulation(s) + apres.accumulation(s)) == bits(continu.accumulation(s))
    assert sauvegarder([fin_reprise]) == sauvegarder([fin_continue])


def test_niveau_de_l_identite_cumulee_recalcule_a_la_reprise_egal_au_bit(monkeypatch):
    """ADR 0017, point 12 (critère écrit avant l'essai, point 17, 8) : le niveau e_{s,t}
    recalculé à l'ouverture après une reprise de sauvegarde est égal au bit au niveau e_{s,t}
    de la clôture de la phase 9 du pas précédent, tel que le noyau l'a calculé (le schéma
    d'état n'a aucun champ nouveau : le niveau se recalcule des positions et des V^flux)."""
    niveaux = []
    origine = idt.verifier_tolerance_cumulee

    def espion(niveau, niveau_ouverture, echelle, epsilon, flux_bruts, *, t, secteur):
        niveaux.append((t, secteur, niveau, niveau_ouverture))
        return origine(niveau, niveau_ouverture, echelle, epsilon, flux_bruts, t=t,
                       secteur=secteur)
    monkeypatch.setattr(idt, "verifier_tolerance_cumulee", espion)
    milieu = trajectoire(etat_initial(decalage=0.3 * EPS), 6, ObservateurNul())
    clotures = {s: n for t, s, n, _ in niveaux if t == 5}
    assert set(clotures) == set(cat.SECTEURS)
    assert not any(n == 0.0 for n in clotures.values())
    repris, = charger(sauvegarder([milieu]))
    niveaux.clear()
    pas_d_essai(repris, ObservateurNul())
    ouvertures = {s: o for t, s, _, o in niveaux if t == 6}
    for s in cat.SECTEURS:
        assert struct.pack("<d", ouvertures[s]) == struct.pack("<d", clotures[s]), s


# --------------------------------------------------------------------------
# Graphe d'imports : observation/ n'est importée que par le moteur et l'interface
# --------------------------------------------------------------------------


def imports_de_nations(chemin):
    """Modules `nations.…` importés par un fichier (instructions `import` et `from … import`)."""
    importes = []
    for noeud in ast.walk(ast.parse(chemin.read_text(encoding="utf-8"))):
        if isinstance(noeud, ast.Import):
            importes += [a.name for a in noeud.names if a.name.split(".")[0] == "nations"]
        elif isinstance(noeud, ast.ImportFrom) and noeud.module and noeud.level == 0:
            if noeud.module.split(".")[0] == "nations":
                importes += [noeud.module] + [f"{noeud.module}.{a.name}" for a in noeud.names]
        elif isinstance(noeud, ast.ImportFrom) and noeud.level:
            importes.append("." * noeud.level + (noeud.module or ""))
    return importes


def couche(module):
    """Couche d'un nom importé ou d'un fichier : second composant de `nations.<couche>`."""
    parties = module.split(".")
    return parties[1] if len(parties) > 1 else ""


# Couches de `nations` que chaque couche peut importer (ADR 0012, Conséquences),
# sans compter l'importation de soi-même.
IMPORTS_ADMIS = {
    "noyau": set(),
    "etat": {"noyau"},
    "observation": {"etat", "noyau"},
    # ADR 0015, point 9.7 : l'adaptateur `scenarios.initial` lit l'état, les tables du moteur et
    # le noyau ; ni `blocs` ni `observation` (l'ordonnanceur est exclu par le test de l'adaptateur).
    "scenarios": {"etat", "moteur", "noyau"},
    # ADR 0022, points 2 et 25 (C4) : l'état initial et l'observateur viennent de l'appelant.
    "assemblage": {"blocs", "moteur", "leviers"},
    # ADR 0012, Conséquences ; ADR 0022, point 2.
    "leviers": {"moteur"},
    # ADR 0012, Conséquences : un bloc lit un levier par la vue, sans importer `leviers`.
    "blocs": {"moteur", "etat", "noyau"},
    "moteur": {"etat", "noyau", "observation"},
    # ADR 0022, point 7 ; `MODULES_ADMIS_DE_L_INTERFACE` restreint `etat` et `moteur` à des modules.
    "interface": {"assemblage", "scenarios", "leviers", "observation", "etat", "moteur"},
}
# Couches que seules celles-ci importent, hors d'elles-mêmes (ADR 0022, point 2 ; C4).
IMPORTATEURS_ADMIS = {"blocs": {"assemblage"}, "assemblage": {"interface"}, "interface": set()}
# Dans une couche admise, seuls modules que l'interface importe (ADR 0022, point 7 et annotation du
# 31/12/2026, points 3 et 4) : ni `moteur.ordonnanceur`, ni le schéma d'état.
MODULES_ADMIS_DE_L_INTERFACE = {
    "etat": ("nations.etat.sauvegarde",),
    "moteur": ("nations.moteur.parametres.ensemble", "nations.moteur.diagnostics"),
}


def modules_de_nations():
    for chemin in sorted(NATIONS.rglob("*.py")):
        relatif = chemin.relative_to(NATIONS.parent).with_suffix("")
        yield ".".join(relatif.parts), chemin


def ecarts_du_graphe(modules):
    """Importations hors du graphe des couches, pour une suite de (module, fichier)."""
    ecarts = []
    for module, chemin in modules:
        source = couche(module)
        for importe in imports_de_nations(chemin):
            if importe.startswith("."):
                ecarts.append(f"{module} : importation relative {importe}")
                continue
            cible = couche(importe)
            hors_de_la_source = (source in IMPORTS_ADMIS
                                 and cible not in IMPORTS_ADMIS[source] | {source, ""})
            ferme_a_la_source = (cible in IMPORTATEURS_ADMIS
                                 and source not in IMPORTATEURS_ADMIS[cible] | {cible})
            admis = MODULES_ADMIS_DE_L_INTERFACE.get(cible) if source == "interface" else None
            module_ferme = admis is not None and not any(
                importe == m or importe.startswith(f"{m}.") for m in admis)
            if hors_de_la_source or ferme_a_la_source or module_ferme:
                ecarts.append(f"{module} importe {importe}")
    return ecarts


def test_graphe_d_imports_des_couches():
    """noyau n'importe rien de nations ; etat, noyau seul ; observation, etat et noyau seuls ;
    scenarios, etat, moteur et noyau seuls (ADR 0015, point 9.7) ; assemblage, blocs, moteur et
    leviers seuls, et elle seule importe blocs ; seule l'interface l'importe (ADR 0022, C4 et
    point 7), et aucune couche n'importe l'interface ; leviers, moteur seul (ADR 0022, point 2) ;
    blocs, moteur, etat et noyau seuls ; moteur, etat, noyau et observation seuls (ADR 0012)."""
    modules = list(modules_de_nations())
    assert {"nations.assemblage.socle", "nations.interface.partie"} <= set(dict(modules))
    assert ecarts_du_graphe(modules) == []


@pytest.mark.parametrize("module, ligne, attendu", [
    ("nations.assemblage.socle", "from nations.scenarios import initial",
     ["nations.scenarios", "nations.scenarios.initial"]),
    ("nations.assemblage.socle", "import nations.observation.observateur",
     ["nations.observation.observateur"]),
    ("nations.assemblage.socle", "from nations.etat.schema import EtatPays",
     ["nations.etat.schema", "nations.etat.schema.EtatPays"]),
    ("nations.moteur.phases", "from nations import blocs", ["nations.blocs"]),
    ("nations.leviers.taux", "import nations.blocs.prix", ["nations.blocs.prix"]),
    ("nations.leviers.journal", "from nations.etat.schema import EtatPays",
     ["nations.etat.schema", "nations.etat.schema.EtatPays"]),
    ("nations.leviers.journal", "import nations.moteur.ordonnanceur", []),
    ("nations.moteur.phases", "import nations.assemblage", ["nations.assemblage"]),
    ("nations.blocs.banque_centrale", "import nations.leviers.catalogue",
     ["nations.leviers.catalogue"]),
    ("nations.moteur.diagnostics", "import nations.leviers", ["nations.leviers"]),
    ("nations.moteur.diagnostics", "import nations.noyau.diagnostics", []),
    ("nations.blocs.prix", "import nations.assemblage.socle", ["nations.assemblage.socle"]),
    ("nations.assemblage.socle", "import nations.interface.partie", ["nations.interface.partie"]),
    ("nations.interface.partie", "import nations.blocs.prix", ["nations.blocs.prix"]),
    ("nations.interface.partie", "from nations.noyau.diagnostics import ArretNoyau",
     ["nations.noyau.diagnostics", "nations.noyau.diagnostics.ArretNoyau"]),
    ("nations.interface.partie", "import nations.moteur.ordonnanceur",
     ["nations.moteur.ordonnanceur"]),
    ("nations.interface.partie", "from nations.moteur import ordonnanceur",
     ["nations.moteur", "nations.moteur.ordonnanceur"]),
    ("nations.interface.partie", "import nations.etat.schema", ["nations.etat.schema"]),
    ("nations.interface.partie", "from nations.moteur.diagnostics import ARRETS", []),
    ("nations.interface.partie", "import nations.moteur.parametres.ensemble, nations.etat.sauvegarde, "
     "nations.assemblage.socle, nations.scenarios.initial, nations.leviers.saisie, "
     "nations.observation.releve_des_tours", []),
    ("nations.assemblage.socle", "import nations.blocs.prix, nations.moteur, nations.leviers", []),
])
def test_le_graphe_d_imports_sait_echouer(tmp_path, module, ligne, attendu):
    """C4 : chaque importation interdite est relevée ; celles de la couche `assemblage` ne le sont
    pas (dernier cas)."""
    fichier = tmp_path / "f.py"
    fichier.write_text(ligne + "\n", encoding="utf-8")
    assert ecarts_du_graphe([(module, fichier)]) == [f"{module} importe {i}" for i in attendu]


def test_observation_importee_par_le_moteur_par_son_protocole_et_par_l_interface():
    """E1 : hors d'elle-même, seuls le moteur, par son protocole, et l'interface (ADR 0022, point 7)
    importent observation/."""
    ecarts = []
    for module, chemin in modules_de_nations():
        if couche(module) in ("observation", "interface"):
            continue
        for importe in imports_de_nations(chemin):
            if couche(importe) != "observation":
                continue
            if couche(module) != "moteur" or not importe.startswith(
                    "nations.observation.observateur"):
                ecarts.append(f"{module} importe {importe}")
    assert ecarts == []


def test_le_controle_d_imports_sait_echouer(tmp_path):
    fichier = tmp_path / "f.py"
    fichier.write_text("from nations.observation.residus import ReleveDesResidus\n"
                       "import nations.observation\nfrom . import x\n", encoding="utf-8")
    assert imports_de_nations(fichier) == [
        "nations.observation.residus", "nations.observation.residus.ReleveDesResidus",
        "nations.observation", "."]


def test_calcul_charge_sans_observation():
    """Importer le noyau, l'état et la sauvegarde ne charge aucun module d'observation."""
    code = ("import sys, nations.noyau.grand_livre, nations.noyau.identites, "
            "nations.etat.schema, nations.etat.sauvegarde\n"
            "print(sorted(m for m in sys.modules if m.startswith('nations.observation')))")
    sortie = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                            check=True)
    assert sortie.stdout.strip() == "[]"


# --------------------------------------------------------------------------
# Relevé du coût (#98)
# --------------------------------------------------------------------------


class HorlogeDEssai:
    """Horloge déterministe : chaque lecture avance de `pas` secondes."""

    def __init__(self, pas):
        self.instant = 0.0
        self.pas = pas

    def __call__(self):
        self.instant += self.pas
        return self.instant


def test_releve_du_cout_moyenne_par_pas():
    """Coût par pas = (dernière fin de pas − démarrage) / nombre de pas, en ms ; les clôtures de
    phase ne lisent pas l'horloge."""
    horloge = HorlogeDEssai(0.002)
    releve = ReleveDuCout(horloge)
    releve.demarrer()
    trajectoire(etat_initial(), 4, releve)
    # Démarrage à 2 ms, fins de pas à 4, 6, 8 et 10 ms : (10 − 2) / 4 = 2 ms par pas.
    assert releve.cout_par_pas() == pytest.approx(2.0, rel=1e-12)
    assert releve.pas() == (0, 1, 2, 3)
    g = releve.grandeur()
    assert g.unite == "ms par pas mensuel, pour un pays"
    assert g.fenetre == "pas 0 à 3 (4 pas clos relevés)" and g.definition and g.denominateur


def test_releve_du_cout_refuse_un_usage_mal_ordonne():
    """Fin de pas avant le démarrage, second démarrage, coût sans pas : refusés."""
    releve = ReleveDuCout(HorlogeDEssai(1.0))
    with pytest.raises(RuntimeError, match="avant le démarrage"):
        releve.relever(FinDePas(0, etat_initial(), (), ()))
    releve.demarrer()
    with pytest.raises(RuntimeError, match="déjà démarré"):
        releve.demarrer()
    with pytest.raises(RuntimeError, match="aucun pas"):
        releve.cout_par_pas()
    assert releve.grandeur().fenetre == "aucun pas clos relevé"
    with pytest.raises(TypeError, match="inconnu"):
        releve.relever({"t": 0})
    releve.relever(ClotureDePhase(0, "3", (), ()))
    assert releve.pas() == ()


def test_releve_du_cout_sans_effet_sur_la_trajectoire():
    """E1 : avec le relevé du coût ou sans observation, la sauvegarde est la même à l'octet."""
    e = etat_initial()
    releve = ReleveDuCout()
    releve.demarrer()
    assert sauvegarder([trajectoire(e, 12, releve)]) == sauvegarder(
        [trajectoire(e, 12, ObservateurNul())])

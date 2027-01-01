"""Tests du résolveur de l'état stationnaire, `nations.scenarios.stationnaire`, et du module feuille de ses
formes, `nations.moteur.formes_stationnaires` (#175, #338).

Contrat : ADR 0015 (accepté le 26/11/2026, P258), points 6 à 8, 11, 13 et 14 ;
plan de J3-e1, rang 3, commit 1 (extraction à ordre d'opérations conservé).
L'identité au bit avec le script d'origine est établie hors de cette batterie
par la sortie standard du script (sha256 de référence, ADR 0015, S8) et par les
empreintes des bancs (P250) ; ici, les propriétés de forme du module : feuille,
pur, sans argument optionnel ni drapeau, entrées sans défaut ni vitesse, liste
fermée des conditions d'existence, refus typé au pôle exact.
"""

import ast
import dataclasses
import math
import re
import subprocess
import sys
from dataclasses import fields, replace
from pathlib import Path

import journal_des_mesures as jm
import pytest

from nations.moteur import formes_stationnaires as formes
from nations.scenarios import stationnaire as resolveur

RACINE = Path(__file__).resolve().parents[2]
MODULE = RACINE / "src" / "nations" / "scenarios" / "stationnaire.py"
MODULE_DES_FORMES = RACINE / "src" / "nations" / "moteur" / "formes_stationnaires.py"
SPECIFICATION = RACINE / "docs" / "specification" / "nations_et_marches.tex"
POINTS_PI = (0.0, 0.02, 0.10)

# Liste fermée des conditions d'existence, dans l'ordre du script (ADR 0015, point 8.1).
CONDITIONS_ATTENDUES = ("D1", "D2", "existence_dividende_banque", "Div_F", "theta_G", "marge_plafond_E1",
                        "B", "B_Bk", "B_CB", "B_H", "marge_plafond_H5", "I_vol", "K", "caisse_phase_4",
                        "marge_plafond_E6", "caisse_phase_6")
# Notation de chaque condition d'existence dans le paragraphe « État initial du moteur » de
# `sec:calibration` : fragment TeX qui l'identifie dans la liste du résolveur (#175).
NOTATION_DES_CONDITIONS = {
    "D1": r"\mathcal{D}_1 > 0", "D2": r"\mathcal{D}_2 > 0",
    "existence_dividende_banque": "existence du dividende de la banque",
    "Div_F": r"\mathit{Div}_F \ge 0", "theta_G": r"\theta_G > 0",
    "marge_plafond_E1": "marge du plafond de E1", "B": r"$B \ge 0$",
    "B_Bk": r"B_{\mathit{Bk}} \ge 0", "B_CB": r"B_{\mathit{CB}} \ge 0", "B_H": "B_H = 0",
    "marge_plafond_H5": r"$C \le D_H$", "I_vol": r"$I^{\mathrm{vol}} > 0$", "K": r"$K > 0$",
    "caisse_phase_4": r"$D_F + \Delta L - \mathit{WB} \ge 0$", "marge_plafond_E6": "marge du plafond de E6",
    "caisse_phase_6": "caisse du Trésor en fin de phase 6",
}
# Forme TeX de chaque condition d'existence dans la section que cite `CONDITIONS_D_EXISTENCE`
# (#181) : expression rationnelle cherchée dans le texte de la section, de son `\label{sec:…}`
# au suivant, sans franchir le mode mathématique. Indice ",0" admis : la section peut écrire
# la condition sur l'état initial ; pour B_H, chaîne d'égalités admise (`B_{H,0} = … = 0`).
FORME_DANS_LA_SECTION = {
    "D2": r"\\mathcal\{D\}_2 (?:= [^$]*?)?> 0",
    "Div_F": r"\\mathit\{Div\}_F \\ge 0",
    "theta_G": r"\\theta_G > 0",
    "B": r"\$B \\ge 0\$",
    "B_Bk": r"(?<!\\Delta )B_\{\\mathit\{Bk\}(?:,0|,t|,t\+1)?\} \\ge 0",
    "B_CB": r"(?<!\\Delta )B_\{\\mathit\{CB\}(?:,0|,t|,t\+1)?\} \\ge 0",
    "B_H": r"(?<!\\Delta )B_(?:H|\{H,0\})(?: = [^$]*?)? = 0(?![\d{])",
    "marge_plafond_H5": r"C \\le D_H",
    "I_vol": r"I\^\{\\mathrm\{vol\}\} > 0",
    "K": r"(?<![\w}])K > 0",
    "caisse_phase_4": r"D_F \+ \\Delta L - \\mathit\{WB\} \\ge 0",
    "caisse_phase_6": (r"M\^G \+ T_H \+ T_F - i_\{\\mathit\{CB\}\} B/n_a - G - \\mathit\{Tr\} "
                       r"\\ge 0"),
}
# Conditions écrites en mots ou en montants dans leur section, sans forme TeX courte et stable :
# D1 (« Son coefficient doit être strictement positif », puis la définition de D1), l'existence
# du dividende de la banque (inégalité en montants sous « Condition d'existence ») et la marge du
# plafond de E1 (« marge du plafond de E1 non strictement positive ») ; de même celle de E6.
CONDITIONS_EN_MOTS = ("D1", "existence_dividende_banque", "marge_plafond_E1", "marge_plafond_E6")
# Identifiants dont le message `HorsDomaine` du script cite une section (#175).
MESSAGES_AVEC_SECTION = ("existence_dividende_banque", "theta_G", "marge_plafond_E1", "B", "B_Bk", "B_CB",
                         "marge_plafond_H5", "I_vol", "K", "caisse_phase_4", "marge_plafond_E6",
                         "caisse_phase_6")


def _corps():
    """Texte du corps de la spécification : le journal des mesures, qui garde des valeurs remplacées, n'est pas lu
    (`outils/journal_des_mesures.py`, #319)."""
    return jm.corps(SPECIFICATION.read_text(encoding="utf-8"))


def groupes_de_conditions_du_paragraphe():
    """Liste du paragraphe « État initial du moteur », coupée en groupes (séparateur « ; ») :
    pour chaque groupe, les identifiants qu'il nomme et les sections qu'il cite par `\\S\\ref`."""
    texte = _corps()
    debut = texte.index(r"\textbf{État initial du moteur}")
    marque = r"\code{nations.scenarios.stationnaire.CONDITIONS_D_EXISTENCE}) :"
    debut = texte.index(marque, debut) + len(marque)
    liste = texte[debut:texte.index(". Un pôle exact", debut)]
    return [(tuple(sorted((i for i, n in NOTATION_DES_CONDITIONS.items() if n in groupe),
                          key=lambda i: groupe.index(NOTATION_DES_CONDITIONS[i]))),
             tuple(re.findall(r"\\S\\ref\{(sec:[^}]+)\}", groupe)))
            for groupe in liste.split(" ; ")]


def texte_de_section(label):
    """Texte de la spécification de `\\label{label}` au `\\label{sec:…}` suivant (ou à la fin),
    commentaires LaTeX retirés (une forme en commentaire n'écrit pas la condition)."""
    texte = re.sub(r"(?<!\\)%.*", "", _corps())
    debut = texte.index(rf"\label{{{label}}}")
    suivant = re.compile(r"\\label\{sec:").search(texte, debut + 1)
    return texte[debut:suivant.start() if suivant else len(texte)]


def entrees(stationnaire, **variations):
    """Entrées du résolveur aux paramètres de référence du script, ν_G = 1,15 (valeur retenue)."""
    par = replace(stationnaire.Parametres(), nu_G=stationnaire.NU_G_RETENU, **variations)
    return stationnaire.entrees_stationnaires(par)


REFERENCE = resolveur.LeviersDeReference(tau_H=0.25, tau_F=0.0, theta_Tr=0.0)  # M53, P757


def etat_initial(e):
    """État résolu sous les conventions de l'état initial : r̂* = r̄, ϱ̄_L = ϱ_L (ADR 0015, point 10),
    ϱ̄_D = ϱ_D (#340), b̄ aux leviers de référence (#338)."""
    return arrivee(e, 0.0)


def arrivee(e, ecart):
    """État à r̂* = r̄ + `ecart`, normes et dette visée de l'état initial tenues."""
    normes = resolveur.taux(e, e.r_bar)
    return resolveur.etat_stationnaire(e, e.r_bar + ecart, normes.rho_L, normes.rho_D, resolveur.dette_visee(e, REFERENCE))


def imports(chemin):
    """Modules importés par un fichier : (noms complets, niveau relatif maximal)."""
    noms, niveau = set(), 0
    for noeud in ast.walk(ast.parse(chemin.read_text(encoding="utf-8"))):
        if isinstance(noeud, ast.Import):
            noms.update(a.name for a in noeud.names)
        elif isinstance(noeud, ast.ImportFrom):
            niveau = max(niveau, noeud.level)
            noms.add(noeud.module or "")
            noms.update(f"{noeud.module}.{a.name}" for a in noeud.names if noeud.module)
    return noms, niveau


# --- Module feuille (point 6.1) ----------------------------------------------------


def test_le_module_feuille_n_importe_que_la_bibliotheque_standard():
    """Le module des formes, feuille, n'importe rien de `nations` ; le résolveur, lui seul
    (ADR 0015, annotation du 01/01/2027, Dette-2, point 1)."""
    noms, niveau = imports(MODULE_DES_FORMES)
    assert niveau == 0
    assert noms and {n.split(".")[0] for n in noms} <= {"__future__", "math", "dataclasses", "typing"}
    noms, niveau = imports(MODULE)
    assert niveau == 0
    feuille = "nations.moteur.formes_stationnaires"
    assert {n for n in noms if n.startswith("nations")} == {feuille} | {
        n for n in noms if n.startswith(f"{feuille}.")}
    assert {n.split(".")[0] for n in noms} <= {"__future__", "math", "dataclasses", "typing", "nations"}


def test_importer_le_resolveur_ne_charge_de_nations_que_cinq_modules():
    code = ("import sys\nimport nations.scenarios.stationnaire\n"
            "print(sorted(m for m in sys.modules if m == 'nations' or m.startswith('nations.')))\n")
    sortie = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout
    assert sortie.strip() == ("['nations', 'nations.moteur', 'nations.moteur.formes_stationnaires', "
                              "'nations.scenarios', 'nations.scenarios.stationnaire']")


def test_aucune_couche_du_moteur_n_importe_scenarios():
    """noyau, etat, moteur, blocs et observation n'importent pas `scenarios/` (ADR 0015, point 9.7)."""
    ecarts = []
    for couche in ("noyau", "etat", "moteur", "blocs", "observation"):
        for chemin in sorted((RACINE / "src" / "nations" / couche).rglob("*.py")):
            noms, _ = imports(chemin)
            ecarts += [f"{chemin.name} importe {n}" for n in noms if n.startswith("nations.scenarios")]
    assert ecarts == []


# --- Fonctions pures, sans argument optionnel ni drapeau (point 6.3) ------------------


@pytest.mark.parametrize("module", [MODULE, MODULE_DES_FORMES], ids=lambda m: m.stem)
def test_aucun_argument_optionnel_ni_booleen_ni_none(module):
    arbre = ast.parse(module.read_text(encoding="utf-8"))
    ecarts = []
    for noeud in ast.walk(arbre):
        if isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            a = noeud.args
            if a.defaults or any(d is not None for d in a.kw_defaults) or a.vararg or a.kwarg:
                ecarts.append(f"{getattr(noeud, 'name', 'lambda')} : argument optionnel")
            for arg in a.posonlyargs + a.args + a.kwonlyargs:
                texte = ast.unparse(arg.annotation) if arg.annotation is not None else ""
                if "bool" in texte or "None" in texte:
                    ecarts.append(f"{noeud.name}({arg.arg}: {texte})")
    assert ecarts == []


def test_deux_resolutions_identiques_et_valeurs_immuables(stationnaire):
    e = entrees(stationnaire)
    etat = etat_initial(e)
    assert etat == etat_initial(e)
    o = resolveur.ouverture(etat, e)
    assert o == resolveur.ouverture(etat, e)
    with pytest.raises(dataclasses.FrozenInstanceError):
        e.pi_etoile = 0.0
    for valeur, champ in ((etat, "theta_G"), (o, "M_G"), (resolveur.taux(e, e.r_bar), "i_CB")):
        with pytest.raises(AttributeError):
            setattr(valeur, champ, 0.0)
    assert isinstance(o.registre, tuple)


# --- Entrées (point 7) ----------------------------------------------------------------


def test_entrees_sans_defaut_sous_les_noms_des_tables():
    for champ in fields(resolveur.EntreesStationnaires):
        assert champ.default is dataclasses.MISSING and champ.default_factory is dataclasses.MISSING, champ.name
    assert len(fields(resolveur.EntreesStationnaires)) == 30


def test_entrees_sans_vitesse_ni_entree_de_scenario(stationnaire):
    """33 des 47 champs de `Parametres` sont lus, dont trois par la seule dette visée, les leviers de référence ; les 14
    autres sont les douze vitesses et gains et ς_L, ς_B."""
    correspondance = stationnaire.CORRESPONDANCE_DES_ENTREES
    assert list(correspondance) == [c.name for c in fields(resolveur.EntreesStationnaires)]
    de_reference = stationnaire.CORRESPONDANCE_DES_LEVIERS_DE_REFERENCE
    assert set(de_reference) == set(resolveur.LeviersDeReference._fields)
    lus = set(correspondance.values()) | set(de_reference.values())
    assert len(lus) == len(correspondance) + len(de_reference)
    non_lus = {c.name for c in fields(stationnaire.Parametres)} - lus
    assert non_lus == set(stationnaire.VITESSES) | {"varsigma_L", "varsigma_B"}
    assert len(non_lus) == 14


@pytest.mark.parametrize("n_a", [0, -12, 12.0, True])
def test_entrees_refusent_un_n_a_qui_n_est_pas_un_entier_positif(stationnaire, n_a):
    with pytest.raises(ValueError, match="pas_par_an"):
        replace(entrees(stationnaire), pas_par_an=n_a)


# --- Norme de l'état initial et résultats (points 6.3 et 6.4) ----------------------------


@pytest.mark.parametrize("pi", POINTS_PI)
def test_la_norme_de_l_etat_initial_donne_un_ecart_de_taux_nul_exactement(stationnaire, pi):
    """ϱ̄_L = ϱ_L par `taux`, rappelée par la résolution sur les mêmes opérandes : Δϱ = 0,0 au bit."""
    e = entrees(stationnaire, pi_cible=pi)
    etat = etat_initial(e)
    assert etat.d_rho == 0.0
    assert etat.tu == e.tu_bar
    assert etat.rho_bar_L == etat.rho_L == resolveur.taux(e, e.r_bar).rho_L
    assert etat.rho_bar_D == etat.rho_D == resolveur.taux(e, e.r_bar).rho_D
    assert etat.k == e.nu_H * e.pas_par_an * (1 - e.tau_H)  # facteur e^0 = 1 : ν_H retrouvé au bit


@pytest.mark.parametrize("pi", POINTS_PI)
@pytest.mark.parametrize("ecart", [-0.02, 0.01, 0.05])
def test_richesse_d_arrivee_hors_de_la_norme(stationnaire, pi, ecart):
    """#340 (M54) : à r̂* = r̄ + `ecart`, normes tenues, la richesse d'arrivée vaut ν_H e^{η_D x} années de
    revenu de Haig-Simons, x = ϱ_D − ϱ̄_D = `ecart` (forme de Fisher) ; à η_D = 0, ν_H. Attendu
    recalculé ici. Mutations : signe de l'exposant ; facteur oublié dans le numérateur de D_H ou dans D1."""
    for eta_D in (2.5, 0.0):
        e = replace(entrees(stationnaire, pi_cible=pi), eta_D=eta_D)
        etat = arrivee(e, ecart)
        assert etat.T_rap != 0.0  # le rappel change D_H, non le rapport au revenu
        assert etat.rho_D - etat.rho_bar_D == pytest.approx(ecart, abs=1e-15)
        richesse = etat.D_H / (e.pas_par_an * (etat.YD - etat.pis * etat.D_H))
        assert richesse == pytest.approx(e.nu_H * math.exp(eta_D * ecart), rel=1e-12)


def test_normes_du_script_ensemble_ou_aucune(stationnaire):
    """`etat_stationnaire` du script refuse une seule des deux normes : une arrivée tient les deux."""
    par = replace(stationnaire.Parametres(), nu_G=stationnaire.NU_G_RETENU)
    e = stationnaire.etat_stationnaire(par)
    assert stationnaire.etat_stationnaire(par, **stationnaire.normes_de(e)) == e
    for norme in stationnaire.normes_de(e).items():
        with pytest.raises(ValueError, match="ensemble"):
            stationnaire.etat_stationnaire(par, **dict([norme]))


@pytest.mark.parametrize("n_a", [4, 12, 52])
def test_registre_de_n_a_plus_un_niveaux(stationnaire, n_a):
    e = entrees(stationnaire, n_a=n_a)
    o = resolveur.ouverture(etat_initial(e), e)
    assert len(o.registre) == n_a + 1
    assert len(resolveur.EtatStationnaire._fields) == 93
    assert len(resolveur.Ouverture._fields) == 36
    for type_ in (resolveur.Facteurs, resolveur.Taux, formes.FormesSansRappel, resolveur.EtatStationnaire,
                  resolveur.Ouverture):
        assert type_._field_defaults == {}, type_.__name__


# --- Conditions d'existence et refus typé (point 8) ---------------------------------------


def test_liste_fermee_des_conditions_et_sections_de_la_specification():
    assert tuple(c[0] for c in resolveur.CONDITIONS_D_EXISTENCE) == CONDITIONS_ATTENDUES
    labels = set(re.findall(r"\\label\{(sec:[^}]+)\}", _corps()))
    assert {c[2] for c in resolveur.CONDITIONS_D_EXISTENCE} <= labels


def test_sections_des_conditions_citees_par_la_specification():
    """Lien code ↔ spécification (#175) : le paragraphe « État initial du moteur » nomme chaque
    condition une fois, dans l'ordre de `CONDITIONS_D_EXISTENCE` ; un groupe qui cite une section
    la cite seule, et c'est celle de chacune de ses conditions dans le code. Chaque groupe a son
    renvoi : les seize conditions sont comparées (#181)."""
    groupes = groupes_de_conditions_du_paragraphe()
    assert tuple(i for ids, _ in groupes for i in ids) == CONDITIONS_ATTENDUES
    sections = {identifiant: section for identifiant, _, section in resolveur.CONDITIONS_D_EXISTENCE}
    comparees = 0
    for identifiants, renvois in groupes:
        assert len(renvois) == 1, (identifiants, renvois)
        for identifiant in identifiants:
            assert sections[identifiant] == renvois[0], identifiant
            comparees += 1
    assert comparees == len(resolveur.CONDITIONS_D_EXISTENCE) == 16


def test_toute_condition_est_classee_en_forme_ou_en_mots():
    """Les conditions sans forme TeX courte (`CONDITIONS_EN_MOTS`) sont nommées, pour qu'une
    condition nouvelle soit classée."""
    assert set(FORME_DANS_LA_SECTION) | set(CONDITIONS_EN_MOTS) == set(CONDITIONS_ATTENDUES)
    assert not set(FORME_DANS_LA_SECTION) & set(CONDITIONS_EN_MOTS)


@pytest.mark.parametrize("identifiant", FORME_DANS_LA_SECTION)
def test_la_section_citee_ecrit_la_condition(identifiant):
    """Lien code ↔ spécification (#181) : la section que cite `CONDITIONS_D_EXISTENCE` pour une
    condition écrit sa forme TeX (`FORME_DANS_LA_SECTION`)."""
    [section] = [s for i, _, s in resolveur.CONDITIONS_D_EXISTENCE if i == identifiant]
    assert re.search(FORME_DANS_LA_SECTION[identifiant], texte_de_section(section)), section


def sections_de_conditions_qui_ecrivent(identifiant):
    """Sections `sec:*-conditions` de la spécification dont le texte écrit la forme TeX de la
    condition (`FORME_DANS_LA_SECTION`), dans l'ordre du document."""
    texte = re.sub(r"(?<!\\)%.*", "", _corps())
    labels = re.findall(r"\\label\{(sec:[^}]+-conditions)\}", texte)
    return [label for label in labels
            if re.search(FORME_DANS_LA_SECTION[identifiant], texte_de_section(label))]


def test_la_condition_n_est_ecrite_que_dans_la_section_citee():
    """Un seul lieu d'écriture (#181, décision du 27/11/2026) : la forme TeX d'une condition de
    `FORME_DANS_LA_SECTION` ne figure, parmi les sections `sec:*-conditions`, que dans celle que
    cite `CONDITIONS_D_EXISTENCE` (aucune quand la section citée n'en est pas une, comme pour B_H).
    Un renvoi cohérent du code et du paragraphe vers une autre section qui écrit aussi la
    condition est ainsi refusé."""
    sections = {identifiant: section for identifiant, _, section in resolveur.CONDITIONS_D_EXISTENCE}
    ailleurs = {identifiant: [s for s in sections_de_conditions_qui_ecrivent(identifiant)
                              if s != sections[identifiant]]
                for identifiant in FORME_DANS_LA_SECTION}
    assert {i: s for i, s in ailleurs.items() if s} == {}


@pytest.mark.parametrize("pi", POINTS_PI)
def test_aucune_condition_violee_a_l_etat_de_reference(stationnaire, pi):
    assert resolveur.relever_conditions(etat_initial(entrees(stationnaire, pi_cible=pi))) == ()


@pytest.mark.parametrize("rbar", [0.01, -0.005, -0.02, -0.0499])
def test_encaisse_sous_la_forme_rd_de_e8_aux_deux_signes_de_i_cb(stationnaire, rbar):
    """E8, forme RD (M36 ; décision du mainteneur du 30/11/2026, option (b)) à π* = 0 : branche sur
    le signe de i_CB, sans itération. i_CB ≥ 0 : PB = G + Tr + i_CB B/n_a ; i_CB < 0 : PB = G + Tr
    − i_CB M^G/n_a = G + Tr + max(0 ; −Π^CB). Dans les deux : a = |i_CB|/(n_a Γ̄), M^G* = ν_G PB,
    Γ̄ M^G = M^G* à 1e−12 relatif (point fixe de E8 et de la phase 8), D2 > 0 sur le domaine
    r̄ > −5 %."""
    e = entrees(stationnaire, pi_cible=0.0, rbar=rbar)
    etat, n = etat_initial(e), e.pas_par_an
    assert etat.B > 0 and etat.M_G > 0
    assert etat.a == abs(etat.i_CB) / (n * etat.Gam)
    if etat.i_CB >= 0:
        assert etat.PB == etat.G + etat.Tr + etat.i_CB * etat.B / n
    else:
        assert etat.Pi_CB < 0
        assert etat.PB == etat.G + etat.Tr - etat.i_CB * etat.M_G / n
    assert etat.M_G_star == stationnaire.NU_G_RETENU * etat.PB
    assert abs(etat.Gam * etat.M_G / etat.M_G_star - 1.0) <= 1e-12
    assert etat.D2 > 0
    assert resolveur.relever_conditions(etat) == ()


# État sans dette (M57, P748, #148) : lv* = 0,6 à π* = 0 donne D_c + M^G° < 0 ; frontière en lv* trouvée par bissection.
SANS_DETTE = {"pi_cible": 0.0, "lv": 0.6}


def encaisse_avec_dette(e, etat):
    """M^G° = ν_G X/(Γ̄ D2), encaisse de la forme avec dette ; u.m. d'ouverture."""
    return e.nu_G * etat.X / (etat.Gam * etat.D2)


@pytest.mark.parametrize("theta_CB", [0.0, 0.5])
@pytest.mark.parametrize("rbar", [0.01, -0.01])
def test_etat_sans_dette(stationnaire, rbar, theta_CB):
    """P748, aux deux signes de i_CB : B = B_Bk = B_CB = 0 et Em = 0 exactement ; M^G = −D_c, au-dessus de l'encaisse de la
    forme avec dette et Γ̄ M^G au-dessus de l'encaisse visée ; PB sans intérêts sur titres, perte de la banque centrale comprise ;
    refinancement égal au compte du Trésor ; marge de E1 Γ̄ (M^G − G) ; aucune condition violée. Mutations : M^G = M^G° ; PB au
    taux de la dette d'avant la borne ; marge de E1 sur ν_G PB."""
    e = entrees(stationnaire, rbar=rbar, theta_CB=theta_CB, **SANS_DETTE)
    etat, n = etat_initial(e), e.pas_par_an
    assert (etat.B, etat.B_Bk, etat.B_CB, etat.B_H, etat.interets, etat.Em, etat.Res) == (0.0,) * 7
    assert etat.M_G == -etat.D_c == etat.L_CB > encaisse_avec_dette(e, etat) > 0.0
    assert etat.PB == etat.G + etat.Tr + max(0.0, -etat.Pi_CB) and etat.Pi_CB == etat.i_CB * etat.M_G / n
    assert etat.M_G_star == e.nu_G * etat.PB < etat.Gam * etat.M_G
    assert etat.marge_E1_montant == etat.Gam * (etat.M_G - etat.G) > e.nu_G * etat.PB - etat.Gam * etat.G > 0.0
    assert resolveur.relever_conditions(etat) == ()
    # Le compte du Trésor croît de Γ̄ : déficit du pas = γ̄ D_c (solde de Domar).
    deficit = etat.G + etat.Tr - etat.T_H - etat.T_F - etat.Pi_CB
    assert abs(deficit - etat.gam * etat.D_c) <= 1e-12 * etat.M_G


@pytest.mark.parametrize("rbar", [0.01, -0.01])
def test_raccord_des_deux_formes(stationnaire, rbar):
    """À la frontière D_c + M^G° = 0, trouvée par bissection sur lv* jusqu'à deux flottants voisins : la dette tombe à zéro, et M^G,
    M^G*, L^CB, PB, Em, Π^CB et la marge de E1 sont continus, à 1e−12 du PIB annuel près. Mutation : toute autre encaisse."""
    def etat(lv):
        return etat_initial(entrees(stationnaire, pi_cible=0.0, rbar=rbar, lv=lv))
    avec, sans = 0.4, 0.6
    while avec < (milieu := (avec + sans) / 2) < sans:
        if etat(milieu).B > 0:
            avec = milieu
        else:
            sans = milieu
    a, b = etat(avec), etat(sans)
    assert a.B > 0.0 == b.B
    for champ in ("B", "M_G", "M_G_star", "L_CB", "PB", "Em", "Pi_CB", "interets", "marge_E1_montant"):
        assert abs(getattr(a, champ) - getattr(b, champ)) <= 1e-12 * 12 * a.PIB, champ


def test_forme_avec_dette_inchangee_au_bit(stationnaire):
    """CT-7, à B > 0 : sur une grille de lv*, π*, r̄ et θ_CB, l'état garde, au bit, les expressions d'avant P748 : encaisse, dette,
    émission et marge de E1. La grille porte les deux cas. Mutation : besoin d'émission écrit γ̄ B, ou marge écrite Γ̄ (M^G − G)."""
    vus = {True: 0, False: 0}
    for lv in (0.2, 0.4, 0.5, 0.55, 0.6, 0.7):
        for pi in POINTS_PI:
            for rbar in (0.01, -0.01, -0.04):
                for theta_CB in (0.0, 0.5):
                    e = entrees(stationnaire, lv=lv, pi_cible=pi, rbar=rbar, theta_CB=theta_CB)
                    s = etat_initial(e)
                    vus[s.B > 0] += 1
                    if s.B > 0:
                        assert s.M_G == encaisse_avec_dette(e, s) and s.B == s.D_c + s.M_G
                        assert s.Em == s.G + s.Tr + s.interets - s.T_H - s.T_F - s.Pi_CB + e.nu_G * s.PB - s.M_G
                        assert s.marge_E1_montant == e.nu_G * s.PB - s.Gam * s.G
    assert min(vus.values()) >= 10, vus


def test_releve_dans_l_ordre_de_la_liste_sans_ecart(stationnaire):
    etat = etat_initial(entrees(stationnaire))
    toutes = etat._replace(D1=-1.0, D2=0.0, existence_Bk_montant=-1.0, Div_F=-5e-324, theta_G=0.0,
                     marge_E1_montant=0.0, B=-1.0, B_Bk=-1.0, B_CB=-1.0, B_H=1.0,
                     C=1e9, I_vol=0.0, K=0.0, WB=1e9, G=1e9, Tr=1.0)
    releve = resolveur.relever_conditions(toutes)
    assert tuple(c.identifiant for c in releve) == CONDITIONS_ATTENDUES
    assert releve[3].valeur == -5e-324
    assert all(c.section == dict((i, s) for i, _, s in resolveur.CONDITIONS_D_EXISTENCE)[c.identifiant]
               for c in releve)
    deux = resolveur.relever_conditions(etat._replace(B=-1.0, Div_F=-1.0))
    assert tuple(c.identifiant for c in deux) == ("Div_F", "B")
    # Bornes larges et strictes : Div_F = 0 et existence = 0 admis ; θ_G = 0 et marge = 0 refusés.
    bornes = resolveur.relever_conditions(etat._replace(Div_F=0.0, existence_Bk_montant=0.0))
    assert bornes == ()


def test_bornes_larges_et_strictes_des_six_conditions_de_226(stationnaire):
    """#226 : C = D_H, D_F + ΔL = WB, Tr égal au plafond de E6 (à T_F = 1) et caisse nulle en fin
    de phase 6 (T_F = 0, sans transferts) sont admis (inégalités larges : à l'égalité, le minimum
    rend encore la valeur visée) ; I^vol = 0 et K = 0 sont refusés (strictes) ; un NaN est refusé
    partout. Sans transferts, une marge de E6 négative n'est pas relevée si T_F la couvre."""
    etat = etat_initial(entrees(stationnaire))
    assert (etat.T_F, etat.Tr) == (0.0, 0.0)
    avec_T_F = etat._replace(T_F=1.0)
    disponible = etat.M_G + etat.T_H - etat.interets
    egalites = {"marge_plafond_H5": (etat, "C", etat.D_H),
                "caisse_phase_4": (etat, "WB", etat.D_F + etat.dL),
                "marge_plafond_E6": (avec_T_F, "Tr", disponible - etat.G),
                "caisse_phase_6": (etat, "G", disponible)}
    for identifiant, (depart, champ, valeur) in egalites.items():
        assert resolveur.relever_conditions(depart._replace(**{champ: valeur})) == ()
        depassee = depart._replace(**{champ: valeur * (1 + 1e-12)})
        [violee] = resolveur.relever_conditions(depassee)
        assert violee.identifiant == identifiant and violee.valeur < 0.0
        violees = resolveur.relever_conditions(depart._replace(**{champ: math.nan}))
        assert identifiant in {c.identifiant for c in violees}
    marge_negative = avec_T_F._replace(G=disponible + 0.5)
    assert resolveur.relever_conditions(marge_negative) == ()
    assert [c.identifiant for c in resolveur.relever_conditions(marge_negative._replace(Tr=0.1))] == [
        "marge_plafond_E6"]
    for champ in ("I_vol", "K"):
        assert resolveur.relever_conditions(etat._replace(**{champ: 5e-324})) == ()
        for valeur in (0.0, -1.0, math.nan):
            [violee] = resolveur.relever_conditions(etat._replace(**{champ: valeur}))
            assert violee.identifiant == champ


def entrees_au_pole(nu_H, nu_G):
    """Entrées où D1 = 1 − ν_H/2 et D2 = 1 − ν_G/2 au bit (n_a = 1, π* = g = 0, i_CB = r̄ = 0,5, τ_H = 0)."""
    return resolveur.EntreesStationnaires(
        pas_par_an=1, g_pr=0.0, sigma=1.0, kappa=1.0, g_N=0.0, U_eq=0.05, mu_bar=0.6, nu_H=nu_H, eta_D=0.0, delta=0.05,
        tu_bar=0.8, lv_etoile=0.4, nu_F=0.1, zeta=0.0, eta_r=0.0, varpi_L=0.0, varpi_D=0.0, vartheta=0.1,
        pi_etoile=0.0, r_bar=0.5, theta_CB=0.0, tau_H=0.0, tau_F=0.0, theta_Tr=0.0, phi=1.0, phi_b=0.0, nu_G=nu_G,
        p_0=1.0, pr_0=1.0, N_pa_0=1.0)


def etat_au_pole(nu_H, nu_G):
    """État à ces entrées, sans rappel de dette (φ_b = 0) : b̄, sans effet, n'y est pas définie à tout ν_H."""
    e = entrees_au_pole(nu_H, nu_G)
    normes = resolveur.taux(e, e.r_bar)
    return resolveur.etat_stationnaire(e, e.r_bar, normes.rho_L, normes.rho_D, 0.0)


@pytest.mark.parametrize("nu_H, nu_G, attendu", [
    (2.0, 1.5, ("D1",)),
    (1.0, 2.0, ("D2",)),
    (3.0, 2.0, ("D1", "D2")),
])
def test_un_pole_exact_est_refuse_sous_le_type_du_resolveur(nu_H, nu_G, attendu):
    """D1 = 0 ou D2 = 0 : `EtatStationnaireInexistant`, jamais `ZeroDivisionError` (point 8.3) ; au pôle de D2,
    une violation antérieure de D1 est relevée avant lui."""
    with pytest.raises(resolveur.EtatStationnaireInexistant) as refus:
        etat_au_pole(nu_H, nu_G)
    assert tuple(c.identifiant for c in refus.value.conditions) == attendu
    assert refus.value.conditions[-1].valeur == 0.0
    assert not isinstance(refus.value, ZeroDivisionError)


def test_richesse_indefinie_au_seul_pole_de_la_richesse():
    """`formes_sans_rappel` lève `RichesseIndefinie`, champ `D1`, à D1 = 0 exactement ; D1 > 0 et D1 < 0 rendent les
    formes, la condition d'existence étant jugée ailleurs (ADR 0014, annotation du 01/01/2027, Dette-2, point 1)."""
    def resoudre(nu_H):
        e = entrees_au_pole(nu_H, 1.5)
        normes = formes.taux(e, e.r_bar)
        return formes.formes_sans_rappel(e, e.r_bar, normes.rho_L, normes.rho_D)
    with pytest.raises(formes.RichesseIndefinie) as refus:
        resoudre(2.0)
    assert refus.value.D1 == 0.0
    assert (resoudre(1.0).D1, resoudre(3.0).D1) == (0.5, -0.5)


def test_hors_du_pole_les_memes_entrees_se_resolvent():
    """Témoin : à ν_H = 1 et ν_G = 1,5, D1 = 0,5 et D2 = 0,25 ; l'état est rendu (aucune condition jugée par le calcul)."""
    etat = etat_au_pole(1.0, 1.5)
    assert etat.D1 == 0.5 and etat.D2 == 0.25


# --- Rappel de dette et dette visée (M53, #338 ; ADR 0014 et 0015, annotations du 01/01/2027) -----------


SEPT_CIBLES = (0.0, 0.01, 0.02, 0.03, 0.04, 0.06, 0.10)


@pytest.mark.parametrize("pi", SEPT_CIBLES)
def test_etat_de_reference_garde_au_bit_sous_le_rappel(stationnaire, pi):
    """Forme corrective : aux leviers de référence, l'état à φ_b de la table est au bit celui à φ_b = 0, rappel excepté, nul à
    l'arrondi. Mutations : forme directe ; D̄ calculée au prix de clôture."""
    e = entrees(stationnaire, pi_cible=pi)
    assert e.phi_b == 0.05
    avec, sans = etat_initial(e)._asdict(), etat_initial(replace(e, phi_b=0.0))._asdict()
    assert abs(avec.pop("T_rap")) <= 1e-16 * avec["PIB"] and sans.pop("T_rap") == 0.0
    assert avec == sans


HORS_REFERENCE = {"τ_H": {"tau_H": 0.22}, "θ_Tr": {"theta_Tr": 0.02}, "τ_F": {"tau_F": 0.10}, "τ_H, φ = 0": {"tau_H": 0.30, "phi": 0.0},
                  "θ_Tr, 10 %": {"theta_Tr": 0.03, "pi_cible": 0.10}, "τ_H, 0 %": {"tau_H": 0.28, "pi_cible": 0.0}}


@pytest.mark.parametrize("ecart", [0.0, 0.02])
@pytest.mark.parametrize("nom", HORS_REFERENCE)
def test_rappel_egal_a_la_forme_directe(stationnaire, nom, ecart):
    """Hors référence, D_H et T^rap égalent la forme directe de la fiche T2 (§ 3.0.1.1), D1′ = D1 + ν φ_b, récrite ici, à 1e−12
    près ; la dette consolidée croît de γ̄ (déficit du pas), et le rappel a son signe. Mutations : signe de la correction ; φ_b par
    pas dans D1′ ; T^rap absent de T_H."""
    e = entrees(stationnaire, **HORS_REFERENCE[nom])
    s, n = arrivee(e, ecart), e.pas_par_an
    b_bar = resolveur.dette_visee(e, REFERENCE)
    nu, X0 = e.nu_H * math.exp(e.eta_D * (s.rho_D - s.rho_bar_D)), s.L * (e.vartheta - 1) + s.D_F
    A, c = s.A0 - s.t_cou * X0 / n, s.c - s.t_cou / n
    D_bar = b_bar * n * s.p * s.y_pot
    D1 = 1 - nu * n * (1 - e.tau_H) * c + nu * e.phi_b
    D_H = nu * n * ((1 - e.tau_H) * A + s.Tr - e.phi_b * (X0 - D_bar) / n) / D1
    assert s.D_H == pytest.approx(D_H, rel=1e-12) and s.D_bar == pytest.approx(D_bar, rel=1e-12)
    T_rap = e.phi_b * (D_H + X0 - D_bar) / n
    assert abs(T_rap) >= 1e-4 * s.PIB and s.T_rap == pytest.approx(T_rap, rel=1e-10)
    assert s.T_H == pytest.approx(e.tau_H * s.Y_HS + s.T_cou + T_rap, rel=1e-12)
    deficit = s.G + s.Tr + s.interets - s.T_H - s.T_F - s.Pi_CB
    assert deficit == pytest.approx(s.gam * s.D_c, rel=1e-10)


def test_dette_visee_ne_lit_que_la_cible_et_les_leviers_de_reference(stationnaire):
    """b̄ identique au bit sous tout levier du pays, toute sensibilité de niveau, φ, ν_G, θ_CB, φ_b et toute normalisation ; elle
    change avec la cible et avec chaque levier de référence. Mutations : levier du pays non remplacé ; normalisation gardée."""
    e = entrees(stationnaire)
    b = resolveur.dette_visee(e, REFERENCE)
    sans_effet = {"tau_H": 0.2, "tau_F": 0.1, "theta_Tr": 0.03, "zeta": 4.0, "eta_r": 1.0, "eta_D": 0.0, "phi": 0.0, "nu_G": 1.5,
                  "theta_CB": 0.5, "phi_b": 0.1, "p_0": 3.7, "pr_0": 0.9, "N_pa_0": 1.1e6}
    for champ, valeur in sans_effet.items():
        assert getattr(e, champ) != valeur
        assert resolveur.dette_visee(replace(e, **{champ: valeur}), REFERENCE) == b, champ
    assert resolveur.dette_visee(replace(e, pi_etoile=0.01), REFERENCE) < b < resolveur.dette_visee(replace(e, pi_etoile=0.03), REFERENCE)
    for champ, sens in (("tau_H", -1), ("tau_F", -1), ("theta_Tr", 1)):
        autre = resolveur.dette_visee(e, REFERENCE._replace(**{champ: getattr(REFERENCE, champ) + 0.01}))
        assert (autre - b) * sens > 0, champ


def test_dette_visee_refusee_hors_du_pole_positif():
    """D1 ≤ 0 aux leviers de référence, NaN compris : `RichesseIndefinie`, alors que les formes se calculent à D1 < 0."""
    sans_impot = REFERENCE._replace(tau_H=0.0)
    assert math.isfinite(formes.dette_visee(entrees_au_pole(1.0, 1.5), sans_impot))
    for nu_H, D1 in ((2.0, 0.0), (3.0, -0.5)):
        with pytest.raises(formes.RichesseIndefinie) as refus:
            formes.dette_visee(entrees_au_pole(nu_H, 1.5), sans_impot)
        assert refus.value.D1 == D1
    with pytest.raises(formes.RichesseIndefinie):
        formes.dette_visee(replace(entrees_au_pole(1.0, 1.5), nu_H=math.nan), sans_impot)


def test_le_script_refuse_le_pole_en_hors_domaine_meme_sans_controle(stationnaire):
    """L'adaptateur du script garde son refus (`HorsDomaine`, message de D2), contrôle activé ou non."""
    par = replace(stationnaire.Parametres(), n_a=1, g_pr=0.0, pi_cible=0.0, rbar=0.5, varpi_L=0.0, varpi_D=0.0,
                  tau_H=0.0, nu_H=1.0, nu_G=2.0)
    for controler in (True, False):
        with pytest.raises(stationnaire.HorsDomaine, match=r"^D2 = 0\.0 : "):
            stationnaire.etat_stationnaire(par, controler=controler)


def test_le_script_a_un_message_par_condition_de_la_liste(stationnaire):
    """Chaque condition de la liste fermée a son message `HorsDomaine` dans le script, et seulement elles."""
    assert tuple(stationnaire.MESSAGES_DES_CONDITIONS) == CONDITIONS_ATTENDUES


def test_le_message_du_script_cite_la_section_de_la_condition(stationnaire):
    """Le message `HorsDomaine` du script cite exactement la section de la condition dans
    `CONDITIONS_D_EXISTENCE` pour les identifiants de `MESSAGES_AVEC_SECTION` ; les autres (D1,
    D2, B_H) ne citent aucune section `sec:` (#175)."""
    sections = {identifiant: section for identifiant, _, section in resolveur.CONDITIONS_D_EXISTENCE}
    for identifiant, message in stationnaire.MESSAGES_DES_CONDITIONS.items():
        attendu = {sections[identifiant]} if identifiant in MESSAGES_AVEC_SECTION else set()
        assert set(re.findall(r"sec:[\w-]+", message(-1.0))) == attendu, identifiant


# --- Facteurs composés comme le moteur (P88, #233) ---------------------------------


@pytest.mark.parametrize("g_N", [0.0, 0.001, 0.005])
@pytest.mark.parametrize("pi", POINTS_PI)
def test_facteurs_egaux_au_bit_aux_grandeurs_d_ouverture_du_moteur(pi, g_N):
    """P88 (#233) : à n_a = 12, `facteurs` rend au bit les grandeurs d'ouverture du moteur,
    obtenues par appel direct de `GRANDEURS_OUVERTURE` jusqu'à `gamma_e` (patron de
    `test_facteur_g_produit_des_deux_facteurs`) : G_r = `facteur_g`, Γ̄ = `Gamma_e`,
    γ̄ = `gamma_e`, π^pas = `pi_etoile_pas`, à π* = π̄."""
    from nations.moteur.ouverture import GRANDEURS_OUVERTURE
    from nations.moteur.parametres import varier
    from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE

    ensemble = dataclasses.replace(PARAMETRES_DE_REFERENCE,
                                   travail=varier(PARAMETRES_DE_REFERENCE.travail, g_N=g_N))

    class Ouverture:
        t = 0
        pi_etoile = pi

    noms = [g.nom for g in GRANDEURS_OUVERTURE]
    valeurs = {}
    for g in GRANDEURS_OUVERTURE[:noms.index("gamma_e") + 1]:
        valeurs[g.nom] = g.fonction(Ouverture(), ensemble, valeurs)
    f = resolveur.facteurs(12, ensemble.production.g_pr.valeur, g_N, pi)
    assert f.Gr.hex() == valeurs["facteur_g"].hex()
    assert f.Gam.hex() == valeurs["Gamma_e"].hex()
    assert f.gam.hex() == valeurs["gamma_e"].hex()
    assert f.pis.hex() == valeurs["pi_etoile_pas"].hex()


@pytest.mark.parametrize("g_N", [0.0, 0.001, 0.005])
@pytest.mark.parametrize("pi", POINTS_PI)
@pytest.mark.parametrize("n_a", [4, 52])
def test_facteurs_forme_produit_a_n_a_quelconque(n_a, pi, g_N):
    """P88 (#233) : hors de n_a = 12, la forme fermée garde la composition du moteur,
    Γ̄ = G_r · Π_p au bit, et reste à 1 ulp au plus de [(1 + g)(1 + π̄)]^{1/n_a}."""
    f = resolveur.facteurs(n_a, 0.02, g_N, pi)
    assert f.Gam.hex() == (f.Gr * f.Pp).hex()
    assert f.gam.hex() == (f.Gam - 1).hex()
    # Oracle indépendant (#284) : la forme directe est l'objet de la comparaison ; écart mesuré ≤ 1 ulp,
    # seuil 1 ulp.
    assert abs(f.Gam - ((1 + f.g) * (1 + pi)) ** (1 / n_a)) <= math.ulp(f.Gam)


@pytest.mark.parametrize("g_N", [0.0, 0.001, 0.005])
@pytest.mark.parametrize("pi", POINTS_PI)
@pytest.mark.parametrize("n_a", [4, 12, 52])
def test_rho_K_et_rho_IN_coherents_au_bit_avec_facteurs(n_a, pi, g_N):
    """P88 (#233, décision du mainteneur du 06/12/2026) : ρ̄_K = (n_a (G_r − 1) + δ) / (n_a γ̄ + δ)
    et ρ̄_IN = 1 / (1 + π^pas (1 + n_a σ / (1 + n_a σ (G_r − 1)))) lisent au bit G_r, γ̄ = Γ̄ − 1
    et π^pas de `facteurs`, donc la composition du moteur, à n_a quelconque."""
    f = resolveur.facteurs(n_a, 0.02, g_N, pi)
    for delta in (0.05, 0.10):
        attendu = (n_a * (f.Gr - 1) + delta) / (n_a * f.gam + delta)
        assert resolveur.rho_K(n_a, delta, 0.02, g_N, pi).hex() == attendu.hex()
    sigma = 1.4 / 12
    attendu = 1 / (1 + f.pis * (1 + n_a * sigma / (1 + n_a * sigma * (f.Gr - 1))))
    assert resolveur.rho_IN(n_a, sigma, 0.02, g_N, pi).hex() == attendu.hex()


@pytest.mark.parametrize("g_N", [0.0, 0.001, 0.005])
@pytest.mark.parametrize("n_a", [4, 12, 52])
def test_rho_K_vaut_1_sans_inflation(n_a, g_N):
    """À π̄ = 0, Π_p = 1 et Γ̄ = G_r au bit : ρ̄_K = 1 exactement, quel que soit g_N (P88, #233)."""
    assert resolveur.rho_K(n_a, 0.05, 0.02, g_N, 0.0) == 1.0


@pytest.mark.parametrize("pi", POINTS_PI)
def test_l_etat_resolu_porte_rho_K_et_rho_IN_de_g_pr_et_g_N(stationnaire, pi):
    """Les champs ρ̄_K et ρ̄_IN de l'état résolu sont les formes fermées évaluées sur g_pr et g_N
    de l'entrée (P88, #233)."""
    e = entrees(stationnaire, pi_cible=pi, g_N=0.001)
    etat = etat_initial(e)
    n = e.pas_par_an
    assert etat.rho_K == resolveur.rho_K(n, e.delta, e.g_pr, e.g_N, pi)
    assert etat.rho_IN == resolveur.rho_IN(n, e.sigma, e.g_pr, e.g_N, pi)

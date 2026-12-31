"""Tests de `outils/regenerer_references.py` (#293, critère H1 ; #179).

Critères écrits avant l'essai et approuvés le 23/12/2026 (PR #294), § 3 : détection valeur par
valeur et sur le document entier, structure, classes et échelles, valeurs non finies, relecture au
bit, aucune écriture dans `tests/references/` sans l'option ; calcul en échec, exécution
interrompue et script en échec : `macro`, précisions du 23/12/2026. Les documents sont en mémoire :
le squelette, rempli de valeurs d'essai. Une seule trajectoire du moteur est jouée par le script,
contre un banc monté ici. `--ecrire-reference` n'est jamais lancée sur le dépôt. Le contrôle de la
sortie du script d'état stationnaire (#179) est essayé sur des sorties d'essai : contre la référence
versionnée, il ne vaut que sur la plateforme de référence, dans une étape de la CI.
"""

import copy
import dataclasses
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from nations.assemblage import socle as assemblage
from nations.etat.schema import CHAMPS, CHAMPS_D_IDENTITE, VARIABLE
from nations.moteur import ordonnanceur as ordo
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES
from nations.observation.serie_test_zero import GRANDEURS, SerieDuTestZero
from nations.scenarios import initial
from nations.scenarios import perturbation as pert

RACINE = Path(__file__).resolve().parents[2]
COMMIT = "a" * 40


def charger(nom):
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


ref = charger("regenerer_references")


def poser(document, chemin, valeur):
    for x in chemin[:-1]:
        document = document[x]
    document[chemin[-1]] = valeur


def lire(document, chemin):
    for x in chemin:
        document = document[x]
    return document


def valeur_d_essai(i, cle):
    """Z : 0 ; E : nulle, reste d'arrondi, sous l'échelle ou au-dessus ; O : de 0,01 à 10⁴."""
    signe = -1.0 if i % 2 else 1.0
    if cle.classe == ref.ZERO:
        return 0.0
    if cle.classe == ref.ECART:
        return signe * (0.0, 2.7e-16, 0.3 * cle.echelle, 7.1 * cle.echelle)[i % 4]
    return signe * (1.0 + i / 7.0) * 10.0 ** (i % 6 - 2)


def metadonnees(execution="1"):
    return {"commit": COMMIT, "plateforme": "essai", "image": "ubuntu24 1", "processeur": "CPU",
            "python": "3.12", "numpy": "2", "execution": execution}


def construire(execution="1"):
    document = ref.squelette()
    document["metadonnees"] = metadonnees(execution)
    document["etat_perturbe"]["metadonnees"] = {"commit": COMMIT}
    for definition in document["definitions"]["moyennes"].values():
        definition["definition"] = "texte d'essai"
    for i, cle in enumerate(ref.cles()):
        poser(document, cle.chemin, valeur_d_essai(i, cle))
    return document


@pytest.fixture(scope="module")
def modele():
    return construire()


@pytest.fixture
def document(modele):
    return copy.deepcopy(modele)


# --------------------------------------------------------------------------
# Liste fermée, classes, échelles
# --------------------------------------------------------------------------


def test_liste_ecrite_egale_au_schema_et_aux_grandeurs():
    identite = {n for n, _ in CHAMPS_D_IDENTITE} | {"t"}
    assert ref.CHAMPS_ENREGISTRES == tuple(c for c in CHAMPS if c not in identite)
    assert sum(VARIABLE[c].longueur for c in ref.CHAMPS_ENREGISTRES) == 50
    assert ref.MOYENNES_ENREGISTREES == tuple(g for g in GRANDEURS if g != "r̂*")
    assert len(ref.MOYENNES_ENREGISTREES) == 32


def test_decompte_par_partie_et_par_classe():
    """Décomptes du § 2.1 et du § 2.3 des critères."""
    cles = ref.cles()
    assert len(cles) == len({c.chemin for c in cles}) == ref.NB_VALEURS == 4674
    assert Counter(c.chemin[0] for c in cles) == {
        "etats": 450, "moyennes_graine_0": 384, "etat_perturbe": 3840}
    assert Counter(c.classe for c in cles) == {"O": 3675, "Z": 576, "E": 423}


def test_classes_declarees_sur_des_grandeurs_de_la_liste():
    noms = {*ref.CHAMPS_ENREGISTRES, *ref.MOYENNES_ENREGISTREES}
    assert ref.ZEROS_PAR_REGLE | set(ref.ECHELLES) | {ref.CHAMP_NUL_A_CIBLE_NULLE} <= noms
    assert not ref.ZEROS_PAR_REGLE & set(ref.ECHELLES)
    assert [ref.classe_et_echelle("pi_etoile", pi)[0] for pi in ref.CIBLES] == ["Z", "O", "O"]


# Table nominale (critères, § 2.3), écrite en dur : zéros par règle, écarts et leur échelle.
ZEROS_ATTENDUS = {"B_H", "B_CB", "Res", "V_flux_banque_centrale", "T_F_m1", "B19 Res (H)",
                  "B19 E^CB", "B19 B_CB", "B26"}
ECARTS_ATTENDUS = {"pi_e": 0.01, "i_D": 0.01, "B8": 0.01, "B25": 0.01, "B19 identité": 1.0,
                   "varrho_bar_D": 0.01}


def test_table_nominale_des_classes():
    for cle in ref.cles():
        nom = [x for x in cle.chemin if x in VARIABLE or x in GRANDEURS][0]
        if nom in ZEROS_ATTENDUS or (nom == "pi_etoile" and "0.0" in cle.chemin):
            attendu = ("Z", None)
        elif nom in ECARTS_ATTENDUS:
            attendu = ("E", ECARTS_ATTENDUS[nom])
        else:
            attendu = ("O", None)
        assert (cle.classe, cle.echelle) == attendu, cle


def test_echelle_des_taux_egale_a_r_bar_de_la_table():
    """L'échelle est une constante déclarée : si r̄ change, la question est reposée au mainteneur."""
    assert ref.ECHELLE_DES_TAUX == PARAMETRES_DE_REFERENCE.banque_centrale.r_bar.valeur


# --------------------------------------------------------------------------
# Détection (§ 3, points 1 et 2)
# --------------------------------------------------------------------------


def altere(cle, x, relatif):
    """`x` altérée de `relatif` à l'échelle du critère, dans l'unité de la valeur."""
    if cle.classe == ref.ZERO:
        return x + relatif
    return x + relatif * (max(abs(x), cle.echelle) if cle.classe == ref.ECART else abs(x))


def test_detection_valeur_par_valeur_dans_les_deux_sens(modele):
    for cle in ref.cles():
        x = lire(modele, cle.chemin)
        assert ref.juger(cle, x, x) == (cle, 0.0, True)
        a_detecter = [altere(cle, x, s * 1e-9) for s in (1, -1)]
        a_accepter = [altere(cle, x, s * 1e-11) for s in (1, -1)]
        if cle.classe == ref.ZERO:
            a_detecter, a_accepter = [*a_detecter, 5e-324], [-0.0]
        assert not any(ref.juger(cle, x, y).tenu for y in a_detecter), cle
        assert all(ref.juger(cle, x, y).tenu for y in a_accepter), cle
        for y in (math.nan, math.inf, -math.inf, None):
            assert not ref.juger(cle, x, y).tenu and not ref.juger(cle, y, x).tenu, cle


@pytest.mark.parametrize("classe,echelle,x,echelle_du_critere", [
    ("O", None, 3.0, 3.0), ("O", None, -0.01, 0.01),
    ("E", 0.01, 0.0, 0.01), ("E", 0.01, 0.004, 0.01), ("E", 0.01, -0.02, 0.02),
    ("E", 1.0, 0.0, 1.0),
])
def test_seuil_borne_a_1e_10_de_l_echelle_lue_sur_la_reference(classe, echelle, x,
                                                               echelle_du_critere):
    cle = ref.Cle(("essai",), classe, echelle)
    for signe in (1, -1):
        assert ref.juger(cle, x, x + signe * 0.9e-10 * echelle_du_critere).tenu
        assert not ref.juger(cle, x, x + signe * 1.1e-10 * echelle_du_critere).tenu
        # Essai loin de la référence : l'échelle reste celle de la référence.
        assert ref.juger(cle, x, x + signe * 8.0 * echelle_du_critere).ecart == pytest.approx(8.0)


@pytest.mark.parametrize("signe", [1, -1])
def test_document_entier_altere_signale_chaque_cle(modele, document, signe):
    for cle in ref.cles():
        poser(document, cle.chemin, altere(cle, lire(modele, cle.chemin), signe * 1e-9))
    comparaison = ref.comparer(modele, document)
    assert not comparaison.defauts and not comparaison.tenue
    assert [j.cle for j in comparaison.hors_critere] == list(ref.cles())
    assert len({ref.texte_du_chemin(j.cle.chemin) for j in comparaison.hors_critere}) == 4674


def test_document_non_altere_ou_altere_sous_le_seuil_tenu(modele, document):
    assert ref.comparer(modele, document).tenue
    for cle in ref.cles():
        x = lire(modele, cle.chemin)
        poser(document, cle.chemin, -0.0 if cle.classe == ref.ZERO else altere(cle, x, 1e-11))
    assert ref.comparer(modele, document).tenue


def test_une_valeur_alteree_est_la_seule_signalee_et_la_pire_de_sa_classe(modele, document):
    for classe in ref.CLASSES:
        cle = [c for c in ref.cles() if c.classe == classe][-1]
        x = lire(modele, cle.chemin)
        poser(document, cle.chemin, altere(cle, x, 1e-9))
        comparaison = ref.comparer(modele, document)
        assert [j.cle for j in comparaison.hors_critere] == [cle]
        assert comparaison.pire(classe).cle == cle
        assert ref.texte_du_chemin(cle.chemin) in ref.texte_du_pire(comparaison, classe)
        poser(document, cle.chemin, x)


# --------------------------------------------------------------------------
# Structure, classes, valeurs non finies (§ 3, points 3 à 5)
# --------------------------------------------------------------------------

SERIE = ("moyennes_graine_0", "serie")
B4 = (*SERIE, "grandeurs", "B4")


@pytest.mark.parametrize("chemin", [
    ("etats", "cibles", "0.0", "120", "valeurs", "D_H"),
    ("etats", "cibles", "0.02", "720"),
    ("etats", "cibles", "0.1"),
    ("etats", "cibles", "0.0", "0", "identite", "t"),
    B4,
    ("etat_perturbe", "graines", "7"),
    ("etat_perturbe", "graines", "3", "grandeurs", "B26"),
    ("etat_perturbe", "etiquette"),
    ("etat_perturbe", "metadonnees", "commit"),
    ("metadonnees", "image"),
    ("definitions",),
])
def test_cle_absente_ou_en_trop_nommee(modele, document, chemin):
    parent = lire(document, chemin[:-1])
    retiree = parent.pop(chemin[-1])
    nom = ref.texte_du_chemin(chemin)
    for couple, tete in (((modele, document), "essai"), ((document, modele), "référence")):
        comparaison = ref.comparer(*couple)
        assert not comparaison.tenue
        assert f"{tete} : {nom} : absent" in comparaison.defauts
    parent[chemin[-1]] = retiree
    parent["intrus"] = retiree
    comparaison = ref.comparer(modele, document)
    assert comparaison.defauts == [
        f"essai : {ref.texte_du_chemin((*chemin[:-1], 'intrus'))} : en trop"]
    assert not comparaison.tenue


@pytest.mark.parametrize("chemin,valeur", [
    ((*B4, "nombres", 0), 60),
    ((*B4, "pas_sans_objet"), [3]),
    ((*B4, "valeurs_a_echelle_nulle"), [[0, 0.0]]),
    ((*SERIE, "bornes", 1, 0), 61),
    ((*SERIE, "bornes"), [[0, 59]]),
    ((*B4, "moyennes"), [0.5] * 11),
    ((*B4, "moyennes"), [0.5] * 13),
    ((*B4, "moyennes", 2), 1),
    (("etats", "cibles", "0.0", "0", "valeurs", "registre_prix"), [1.0] * 12),
    (("etats", "cibles", "0.0", "120", "identite", "t"), 119),
    (("etats", "cibles", "0.0", "120", "identite", "graine"), 1),
    (("version_du_schema",), 7),
    (("etat_perturbe", "amplitudes", "relative"), 0.002),
    # Point 4 : une échelle élargie ou une classe changée dans le fichier est refusée.
    (("definitions", "moyennes", "B8", "echelle"), 1.0),
    (("definitions", "moyennes", "B7", "classe"), "E"),
    (("definitions", "moyennes", "B7", "unite"), "autre"),
    (("definitions", "moyennes", "B7", "denominateur"), "autre"),
    (("definitions", "moyennes", "B7", "fenetre"), "autre"),
    (("definitions", "etats", "D_H", "unite"), "autre"),
    (("definitions", "moyennes", "B7", "definition"), None),
    (("definitions", "etats", "pi_etoile", "classe", "0.0"), "E"),
    (("seuil_relatif",), 1e-6),
])
def test_difference_hors_valeurs_refusee_des_deux_cotes(modele, document, chemin, valeur):
    poser(document, chemin, valeur)
    nom = ref.texte_du_chemin(chemin)
    for couple in ((modele, document), (document, modele)):
        comparaison = ref.comparer(*couple)
        assert not comparaison.tenue
        assert any(nom in d for d in comparaison.defauts), comparaison.defauts


def test_texte_d_une_definition_non_compare(modele, document):
    """Une définition reformulée ne change aucune valeur : comparaison tenue des deux côtés."""
    poser(document, ("definitions", "moyennes", "B7", "definition"), "texte reformulé")
    assert ref.comparer(modele, document).tenue and ref.comparer(document, modele).tenue


def test_cle_en_double_refusee_a_la_lecture(modele):
    texte = ref.en_json(modele).decode("utf-8")
    double = texte.replace('"D_H": ', '"D_H": 1.0,\n"D_H": ', 1)
    with pytest.raises(ref.ReferenceRefusee, match="'D_H' en double"):
        ref.depuis_json(double.encode("utf-8"))


@pytest.mark.parametrize("valeur", [math.nan, math.inf, -math.inf])
def test_valeur_non_finie_refusee_a_l_ecriture_et_hors_critere(modele, document, valeur):
    cle = ref.cles()[100]
    poser(document, cle.chemin, valeur)
    with pytest.raises(ref.ReferenceRefusee, match="non finie"):
        ref.en_json(document)
    assert any(ref.texte_du_chemin(cle.chemin) in r for r in ref.gardes(document))
    assert [j.cle for j in ref.comparer(modele, document).hors_critere] == [cle]
    with pytest.raises(ref.ReferenceRefusee, match="refusé"):
        ref.depuis_json(json.dumps({"x": valeur}).encode("utf-8"))


def test_gardes_nomment_un_zero_non_nul_et_une_ordinaire_presque_nulle(modele, document):
    assert ref.gardes(modele) == []
    par_classe = {c.classe: c for c in ref.cles()}
    poser(document, par_classe["Z"].chemin, 5e-324)
    poser(document, par_classe["O"].chemin, -9.9e-4)
    refus = ref.gardes(document)
    assert len(refus) == 2
    comparaison = ref.comparer(document, document)
    assert not comparaison.tenue
    for classe, garde in (("Z", "garde des zéros par règle"), ("O", "garde des valeurs ordinaires")):
        nom = ref.texte_du_chemin(par_classe[classe].chemin)
        assert any(r.startswith(f"{nom} : {garde}") for r in refus)
        assert any(d.startswith(f"référence : {nom} : {garde}") for d in comparaison.defauts)


# --------------------------------------------------------------------------
# Relecture, empreinte, journal (§ 3, points 6 et 7)
# --------------------------------------------------------------------------


def test_relecture_au_bit_et_empreinte_hors_metadonnees(modele, document):
    cle = [c for c in ref.cles() if c.classe == "E"][0]
    for x in (0.1 + 0.2, 5e-324, -0.0, 1.7976931348623157e308, 2.0 ** -1022):
        poser(document, cle.chemin, x)
        octets = ref.en_json(document)
        relu = ref.depuis_json(octets)
        assert lire(relu, cle.chemin).hex() == x.hex()
        assert ref.en_json(relu) == octets
        assert ref.empreinte(relu) != ref.empreinte(modele)
    autre = copy.deepcopy(modele)
    autre["metadonnees"] = metadonnees("2")
    autre["etat_perturbe"]["metadonnees"] = {"commit": "b" * 40}
    assert ref.en_json(autre) != ref.en_json(modele)
    assert ref.empreinte(autre) == ref.empreinte(modele)


def lignes_du_script(script=b"sortie du script \xe9\n", code=0, empreinte=None):
    return [*ref.lignes_du_journal(ref.SCRIPT, script),
            f"{ref.PREFIXE} empreinte de la sortie du script d'état stationnaire : "
            f"{empreinte or hashlib.sha256(script).hexdigest()} (code {code})"]


def lignes_des_metadonnees(meta):
    return [f"{ref.PREFIXE} {n} : {v}" for n, v in meta.items()]


def lignes_du_document(document, empreinte=None):
    return [*ref.lignes_du_journal(ref.DOCUMENT, ref.en_json(document)),
            f"{ref.PREFIXE} empreinte du document hors métadonnées : "
            f"{empreinte or ref.empreinte(document)}"]


def horodater(lignes):
    """Journal d'essai : lignes horodatées, étrangères aux publications comprises."""
    return "".join(f"2026-12-23T10:00:00.1234567Z {x}\n" for x in ("Image", *lignes, "fin"))


def journal(document):
    return horodater([*lignes_des_metadonnees(document["metadonnees"]),
                      *lignes_du_document(document), *lignes_du_script()])


def relire(tmp_path, lignes, nom="run_7_job_1.txt"):
    chemin = tmp_path / nom
    chemin.write_text(horodater(lignes), encoding="utf-8")
    return ref.lire_execution(chemin)


def test_execution_reconstituee_a_l_octet(tmp_path, modele):
    chemin = tmp_path / "j.txt"
    chemin.write_text(journal(modele), encoding="utf-8")
    execution = ref.lire_execution(chemin)
    assert execution.octets == ref.en_json(modele)
    assert execution.script == b"sortie du script \xe9\n"
    assert execution.numero == 1


def test_journal_altere_refuse(tmp_path, modele):
    meta, doc, script = lignes_des_metadonnees(metadonnees()), lignes_du_document(modele), (
        lignes_du_script())
    permutee = doc[2][:-9] + doc[2][-9:][::-1]
    sha = ref.LIGNE_DEBUT.match(doc[0])[3]
    cas = {
        "ligne absente": [*meta, *doc[:2], *doc[3:], *script],
        "ligne absente, sans empreinte": [*meta, *doc[:2], *doc[3:-1], *script],
        "fin absente, avec empreinte": [*meta, *doc[:4], doc[-1], *script],
        "ligne en double": [*meta, *doc[:2], doc[1], *doc[2:], *script],
        "ligne altérée": [*meta, *doc[:2], permutee, *doc[3:], *script],
        "SHA-256 annoncé faux": [*meta, doc[0].replace(sha, "0" * 64), *doc[1:], *script],
        "deux publications": [*meta, *doc, *script, *doc, *script],
        "empreinte du document fausse": [*meta, *lignes_du_document(modele, "0" * 64), *script],
        "empreinte du script fausse": [*meta, *doc, *lignes_du_script(empreinte="0" * 64)],
        "deux empreintes du script": [*meta, *doc, *script, script[-1]],
        "empreinte du script sans sa sortie": [*meta, *doc, script[-1]],
        "document et échec": [*meta, *doc, f"{ref.PREFIXE} calcul en échec : x", *script],
        "métadonnée différente": [*lignes_des_metadonnees(metadonnees("2")), *doc, *script],
        "métadonnée absente": [*meta[1:], *doc, *script],
    }
    assert relire(tmp_path, [*meta, *doc, *script]).document == modele
    for nom, lignes in cas.items():
        assert lignes != [*meta, *doc, *script]
        with pytest.raises(ref.ReferenceRefusee):
            relire(tmp_path, lignes)
            pytest.fail(nom)


@pytest.mark.parametrize("commit", ["commit non lu", COMMIT[:7], f"{COMMIT} {ref.ARBRE_MODIFIE}"])
def test_commit_d_un_arbre_non_modifie_exige(tmp_path, modele, commit):
    document = {**modele, "metadonnees": {**metadonnees(), "commit": commit}}
    with pytest.raises(ref.ReferenceRefusee, match="arbre non modifié"):
        relire(tmp_path, [*lignes_des_metadonnees(document["metadonnees"]),
                          *lignes_du_document(document), *lignes_du_script()])


def test_calcul_en_echec_distinct_d_une_interruption(tmp_path, modele):
    meta, doc, script = lignes_des_metadonnees(metadonnees()), lignes_du_document(modele), (
        lignes_du_script())
    echec = relire(tmp_path, [*meta, f"{ref.PREFIXE} calcul en échec : ArretMoteur : pas 3",
                              *script])
    assert echec.echec == "ArretMoteur : pas 3" and not echec.interrompue
    assert echec.document is None and echec.code_du_script == 0
    # Sans document complet ni ligne d'échec : interrompue ; l'empreinte publiée est gardée.
    for lignes, numero, avec_script in (([], 7, False), (meta, 1, False), ([*meta, *doc[:4]], 1, False),
                                        ([*meta, *script], 1, True)):
        e = relire(tmp_path, lignes)
        assert e.interrompue and e.numero == numero
        assert (e.script is not None) == avec_script
    # Document complet, sortie du script tronquée : retenue, sans empreinte du script.
    e = relire(tmp_path, [*meta, *doc, *script[:-1]])
    assert not e.interrompue and e.script is None


def test_lignes_publiees_ignorees_du_releve_de_cout(releve_cout, modele):
    """L'étape partage le journal du job « Tests » : `releve_cout_ci.py` refuse un second
    processeur ou une seconde image."""
    controle, tenu = ref.controler_le_script(b"autre\n", 0)
    assert not tenu
    assert not any(x.startswith(ref.PREFIXE) for x in controle)
    lignes = [*lignes_des_metadonnees(metadonnees()), *lignes_du_document(modele),
              *lignes_du_script(), *controle]
    for motif in (releve_cout.LIGNE_IMAGE, releve_cout.LIGNE_PROCESSEUR, releve_cout.LIGNE_C,
                  releve_cout.LIGNE_CT):
        assert not any(motif.match(x) for x in lignes)


def execution(document, numero=1, script=b"s\n", code=0, echec=None):
    return ref.Execution(Path(f"j{numero}"), numero, COMMIT, "ubuntu24 1", "CPU", document,
                         None if document is None else ref.en_json(document), echec, script, code)


@pytest.fixture(scope="module")
def dix(modele):
    """Dix exécutions identiques, numérotées de 101 à 110."""
    return [execution(modele, i) for i in range(101, 111)]


@pytest.fixture
def modele_juge_une_fois(monkeypatch, modele):
    """Durée des tests de verdict : le modèle, jamais modifié, n'est comparé à lui-même et haché
    qu'une fois par test ; tout autre document passe par les fonctions du script."""
    comparer, empreinte = ref.comparer, ref.empreinte
    comparaison, sha = comparer(modele, modele), empreinte(modele)
    monkeypatch.setattr(ref, "comparer", lambda r, x: (
        comparaison if r is modele and x is modele else comparer(r, x)))
    monkeypatch.setattr(ref, "empreinte", lambda d: sha if d is modele else empreinte(d))


def remplacer(executions, i, **champs):
    return [*executions[:i], executions[i]._replace(**champs), *executions[i + 1:]]


def verdicts(executions):
    lignes, code = ref.releve_de_la_campagne(executions)
    h1 = [x for x in lignes if x.startswith("H1 : ")]
    script = [x.split(" : ", 1)[1] for x in lignes if x.startswith("Script d'état")]
    return (h1[0] if h1 else None), (script[0] if script else None), code, lignes


def test_campagne_tenue_ou_sans_verdict(dix, modele_juge_une_fois):
    h1, script, code, lignes = verdicts(dix)
    assert (h1, script, code) == ("H1 : tenu", "favorable : une seule empreinte, code 0", 0)
    assert "Référence : exécution 101" in lignes
    for executions in (dix[:9], [*dix, dix[0]._replace(numero=111)]):
        h1, script, code, _ = verdicts(executions)
        assert (h1, script, code) == (None, None, 2)


def test_script_defavorable_sans_toucher_h1(dix, modele_juge_une_fois):
    """#179 : plusieurs empreintes, code non nul à empreintes identiques, sortie vide dix fois avec
    le code 0, sortie non publiée."""
    en_echec = [e._replace(code_du_script=1) for e in dix]
    for executions, motif in ((remplacer(dix, 6, script=b"autre\n"), "PLUSIEURS EMPREINTES (2)"),
                              (en_echec, "SCRIPT EN ÉCHEC"),
                              (remplacer(dix, 9, code_du_script=1), "SCRIPT EN ÉCHEC (exécutions 110)"),
                              ([e._replace(script=b"") for e in dix], "SORTIE VIDE (exécutions 101, "),
                              (remplacer(dix, 3, script=None, code_du_script=None),
                               "SORTIE NON PUBLIÉE (exécutions 104)")):
        h1, script, code, _ = verdicts(executions)
        assert h1 == "H1 : tenu" and code == 1
        assert script.startswith("DÉFAVORABLE") and motif in script


def test_calcul_en_echec_rend_h1_non_tenu(dix, modele_juge_une_fois):
    echec = {"document": None, "octets": None, "echec": "ArretMoteur : pas 3"}
    h1, script, code, lignes = verdicts(remplacer(dix, 4, **echec))
    assert h1 == "H1 : NON TENU" and script.startswith("favorable") and code == 1
    assert "Référence : exécution 101" in lignes
    assert "Exécution 105 : calcul en échec : ArretMoteur : pas 3" in lignes
    # Première exécution : aucune référence, écarts des autres publiés comme mesures.
    h1, script, code, lignes = verdicts(remplacer(dix, 0, **echec))
    assert h1 == "H1 : NON TENU" and script.startswith("favorable") and code == 1
    assert not any(x.startswith("Référence") for x in lignes)
    assert any(x.startswith("Aucune référence") and "l'exécution 102, sans verdict" in x
               for x in lignes)
    assert sum(x.endswith("| 0 | 0 | 0 | 0 | 0 |") for x in lignes) == 9
    h1, _, code, _ = verdicts([e._replace(**echec) for e in dix])
    assert h1 == "H1 : NON TENU" and code == 1


def test_execution_interrompue_citee_non_retenue(dix, modele_juge_une_fois):
    coupee = dix[0]._replace(numero=100, document=None, octets=None, script=None,
                             code_du_script=None)
    h1, script, code, lignes = verdicts([coupee, *dix])
    assert h1 == "H1 : tenu" and script.startswith("favorable") and code == 0
    assert "Référence : exécution 101" in lignes
    assert any(x.startswith("Exécution 100 : interrompue") for x in lignes)
    # Elle ne tient pas lieu d'une des dix, et son empreinte du script publiée compte.
    assert verdicts([coupee, *dix[1:]])[2] == 2
    h1, script, code, _ = verdicts([coupee._replace(script=b"autre\n", code_du_script=0), *dix])
    assert h1 == "H1 : tenu" and "PLUSIEURS EMPREINTES (2)" in script and code == 1


def test_campagne_reference_au_plus_petit_numero_et_derniere_jugee(tmp_path, modele, document):
    """Numéros 995 à 1004 (ordre numérique différent de l'ordre des noms) : la première exécution
    est la référence, la dernière est jugée ; chaque altération est nommée."""
    cle = [c for c in ref.cles() if c.classe == "O"][5]
    nom = ref.texte_du_chemin(cle.chemin)
    x = lire(modele, cle.chemin)
    poser(document, cle.chemin, x * (1 + 1e-9))
    for numero in range(1004, 994, -1):
        d = {**(document if numero == 995 else modele), "metadonnees": metadonnees(str(numero))}
        (tmp_path / f"run_{numero}.txt").write_text(journal(d), encoding="utf-8")
    executions = ref.lire_executions([tmp_path])
    assert [e.numero for e in executions] == list(range(995, 1005))
    h1, _, code, lignes = verdicts(executions)
    assert h1 == "H1 : NON TENU" and code == 1 and "Référence : exécution 995" in lignes
    signalees = [x.split(" : ")[0] for x in lignes if "hors critère (" in x and nom in x]
    assert signalees == [f"Exécution {i}" for i in range(996, 1005)]
    # Seule la dernière altérée, d'un zéro par règle devenu non nul.
    zero = [c for c in ref.cles() if c.classe == "Z"][3]
    poser(document, cle.chemin, x)
    poser(document, zero.chemin, 5e-324)
    h1, _, code, lignes = verdicts([*(e._replace(document=modele) for e in executions[:9]),
                                    executions[9]._replace(document=document)])
    assert h1 == "H1 : NON TENU" and code == 1
    assert [x.split(" : ")[0] for x in lignes if "hors critère (" in x] == ["Exécution 1004"]
    assert not any("référence : " in x for x in lignes)


def test_campagne_incoherente_refusee(tmp_path, modele):
    autre = {**modele, "metadonnees": {**metadonnees("2"), "commit": "b" * 40}}
    for i, d in enumerate((autre, modele), 1):
        (tmp_path / f"run_{i}.txt").write_text(journal(d), encoding="utf-8")
    with pytest.raises(ref.ReferenceRefusee, match="commits différents"):
        ref.lire_executions([tmp_path])
    (tmp_path / "run_1.txt").write_text(journal(modele), encoding="utf-8")
    with pytest.raises(ref.ReferenceRefusee, match="même exécution"):
        ref.lire_executions([tmp_path])


def test_ecriture_dans_les_references_sur_option_seulement(tmp_path, modele, monkeypatch):
    cible = tmp_path / "references"
    monkeypatch.setattr(ref, "REPERTOIRE_DES_REFERENCES", cible)
    monkeypatch.setattr(ref, "calculer", lambda meta: pytest.fail("calcul avant le refus"))
    assert ref.main(["--sortie", str(cible / "x.json")]) == 2
    with pytest.raises(ref.ReferenceRefusee, match="réservée"):
        ref.extraire([], cible / "sous")
    assert not cible.exists()


def test_reference_ecrite_a_l_octet_ou_refusee(tmp_path, modele, document):
    """Fonction d'écriture, dans un répertoire temporaire : les deux références du même journal,
    exécution, commit, empreintes et écrasements signalés ; un refus n'écrit rien."""
    lignes = ref.ecrire_reference(execution(modele, 12), tmp_path / "r")
    chemin, texte = (tmp_path / "r" / n for n in (ref.NOM_DE_LA_REFERENCE, ref.NOM_DU_TEXTE))
    assert chemin.read_bytes() == ref.en_json(modele) and texte.read_bytes() == b"s\n"
    sha = hashlib.sha256(b"s\n").hexdigest()
    assert lignes == ["exécution : 12", f"commit : {COMMIT}", f"écrit : {chemin}",
                      f"empreinte hors métadonnées : {ref.empreinte(modele)}",
                      f"écrit : {texte}", f"sha256 : {sha}"]
    lignes = ref.ecrire_reference(execution(modele, 13, script=b"t\n"), tmp_path / "r")
    assert [x for x in lignes if "écrasée" in x] == [
        f"ATTENTION : référence existante écrasée (empreinte {e})"
        for e in (ref.empreinte(modele), sha)]
    assert texte.read_bytes() == b"t\n"
    poser(document, [c for c in ref.cles() if c.classe == "Z"][0].chemin, 1e-300)
    bonne = execution(modele)
    for refusee in (execution(document), execution({**modele, "seuil_relatif": 1.0}),
                    bonne._replace(image=ref.HORS_CI), bonne._replace(code_du_script=1),
                    bonne._replace(script=b""), bonne._replace(script=None, code_du_script=None),
                    bonne._replace(document=None, octets=None, echec="x"),
                    bonne._replace(document=None, octets=None)):
        with pytest.raises(ref.ReferenceRefusee):
            ref.ecrire_reference(refusee, tmp_path / "refus")
    assert not (tmp_path / "refus").exists()


@pytest.mark.parametrize("cas", ["répertoire à la place du texte", "écriture", "remplacement"])
def test_echec_sur_le_second_fichier(tmp_path, modele, monkeypatch, capsys, cas):
    """`--ecrire-reference` vers un répertoire temporaire : avant le premier remplacement, rien ne
    change ; entre les deux, l'état est dit. Aucun fichier temporaire ne reste."""
    monkeypatch.setattr(ref, "REPERTOIRE_DES_REFERENCES", tmp_path)
    monkeypatch.setattr(ref, "lire_execution", lambda chemin: execution(modele))
    document, texte = tmp_path / ref.NOM_DE_LA_REFERENCE, tmp_path / ref.NOM_DU_TEXTE
    document.write_bytes(b"ancien")
    if cas == "répertoire à la place du texte":
        texte.mkdir()
    else:
        texte.write_bytes(b"ancien")
    ecrire, remplacer_fichier = Path.write_bytes, ref.os.replace

    def ecriture(self, octets):
        if cas == "écriture" and ref.NOM_DU_TEXTE in self.name:
            ecrire(self, octets[:1])
            raise OSError("disque plein")
        return ecrire(self, octets)

    def remplacement(source, cible):
        if cas == "remplacement" and Path(cible) == texte:
            raise OSError("remplacement refusé")
        remplacer_fichier(source, cible)
    monkeypatch.setattr(Path, "write_bytes", ecriture)
    monkeypatch.setattr(ref.os, "replace", remplacement)
    assert ref.main(["--ecrire-reference", "j.txt"]) == 2
    sortie = capsys.readouterr()
    assert "écrit : " not in sortie.out
    if cas == "remplacement":
        assert document.read_bytes() == ref.en_json(modele)
        assert sortie.err.startswith(f"écriture incomplète : {document.name} remplacé, {texte.name} "
                                     "non remplacé")
    else:
        assert document.read_bytes() == b"ancien" and sortie.err.startswith("refusé : ")
    assert texte.is_dir() or texte.read_bytes() == b"ancien"
    assert {p.name for p in tmp_path.iterdir()} == {document.name, texte.name}


def test_option_abregee_refusee(monkeypatch):
    """`--ecrire` ne vaut pas `--ecrire-reference`."""
    monkeypatch.setattr(ref, "lire_execution", lambda chemin: pytest.fail("option abrégée admise"))
    for option in (["--ecrire", "j.txt"], ["--e", "j.txt"], ["--journ", "j.txt"]):
        with pytest.raises(SystemExit) as arret:
            ref.main(option)
        assert arret.value.code == 2


# --------------------------------------------------------------------------
# Calcul et publication
# --------------------------------------------------------------------------


def etat_initial_d_essai(pi, graine):
    tables = dataclasses.replace(PARAMETRES_DE_REFERENCE, banque_centrale=varier(
        PARAMETRES_DE_REFERENCE.banque_centrale, pi_etoile=pi))
    return initial.etat_initial(tables, initial.NORMALISATION_DE_REFERENCE, identifiant="A",
                                graine=graine)


def valeurs_de(etat):
    return {c: list(getattr(etat, c)) if c == "registre_prix" else getattr(etat, c)
            for c in CHAMPS if c not in ("t", "graine", "identifiant")}


def test_trajectoire_perturbee_egale_au_banc_monte_ici():
    """Graine 3, π* = 2 %, amplitudes de F2 en dur, au bit ; structure conforme au squelette. Les
    13 trajectoires sont jouées par le script, pas ici."""
    etats, serie = ref.trajectoire(0.02, 3, perturbee=True, avec_serie=True)
    ei = etat_initial_d_essai(0.02, 3)
    etat = pert.perturber(ei, pert.Amplitudes(relative=0.001, pi_e=0.0005, r_hat_etoile=0.0005))
    o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(), ei.parametres,
                       assemblage.ENTREES_DU_SOCLE)
    temoin = SerieDuTestZero(etat, pas_par_an=12, r_bar=0.01)
    attendus = {"0": valeurs_de(etat)}
    for t in range(1, 721):
        etat = ordo.executer_pas(etat, assemblage.ENTREES_SANS_SCENARIO, o, temoin)
        if t in (120, 720):
            attendus[str(t)] = valeurs_de(etat)
    assert {t: e["valeurs"] for t, e in etats.items()} == attendus
    assert [e["identite"] for e in etats.values()] == [
        {"t": t, "graine": 3, "identifiant": "A"} for t in (0, 120, 720)]
    assert {n: g["moyennes"] for n, g in serie["grandeurs"].items()} == {
        n: [b.moyenne for b in temoin.moyennes_par_bloc(n)] for n in GRANDEURS if n != "r̂*"}
    attendu = ref.squelette()["etat_perturbe"]["graines"]["1"]
    assert ref.defauts_de_structure(serie, attendu, ("serie",)) == []


def test_trajectoire_non_perturbee_part_de_l_etat_resolu_a_sa_cible(monkeypatch):
    monkeypatch.setattr(ref, "NB_PAS", 0)
    for pi in (0.0, 0.10):
        etats, serie = ref.trajectoire(pi, 0, perturbee=False, avec_serie=False)
        assert serie is None and list(etats) == ["0"]
        assert etats["0"]["valeurs"] == valeurs_de(etat_initial_d_essai(pi, 0).etat)


def trajectoires_d_essai(modele, demandes):
    """Remplace `trajectoire` : parties du modèle, demandes notées."""
    def jouer(pi, graine, *, perturbee, avec_serie):
        demandes.append((pi, graine, perturbee, avec_serie))
        serie = (modele["etat_perturbe"]["graines"][str(graine)] if perturbee
                 else modele["moyennes_graine_0"]["serie"])
        return copy.deepcopy(modele["etats"]["cibles"][repr(pi)]), serie if avec_serie else None
    return jouer


def test_calcul_assemble_les_treize_trajectoires(modele, monkeypatch):
    demandes = []
    monkeypatch.setattr(ref, "trajectoire", trajectoires_d_essai(modele, demandes))
    rendu = ref.calculer(metadonnees())
    assert demandes == [(0.0, 0, False, False), (0.02, 0, False, True), (0.10, 0, False, False),
                        *((0.02, g, True, True) for g in range(1, 11))]
    assert rendu["etat_perturbe"]["metadonnees"] == {"commit": COMMIT}
    assert {n: d["definition"] for n, d in rendu["definitions"]["moyennes"].items()} == {
        n: g.definition for n, g in GRANDEURS.items() if n != "r̂*"}
    assert ref.comparer(modele, rendu).tenue


@pytest.mark.parametrize("cas", ["valeur non finie", "arrêt du moteur"])
def test_calcul_en_echec_publie_son_motif_et_sa_cle(tmp_path, modele, document, monkeypatch, capsys,
                                                    cas):
    """Une ligne, reconnue à la relecture ; la sortie du script est publiée quand même."""
    poser(document, ("etats", "cibles", "0.0", "120", "valeurs", "D_H"), math.nan)
    jouer = trajectoires_d_essai(document if cas == "valeur non finie" else modele, [])

    def arret(pi, graine, **options):
        if cas == "arrêt du moteur" and graine == 4:
            raise ValueError("refus\nsur deux lignes")
        return jouer(pi, graine, **options)
    monkeypatch.setattr(ref, "trajectoire", arret)
    monkeypatch.setattr(ref, "metadonnees_du_calcul", metadonnees)
    monkeypatch.setattr(ref, "sortie_du_script", lambda: (b"texte\n", 0))
    assert ref.main(["--publier"]) == 1
    lue = relire(tmp_path, capsys.readouterr().out.splitlines())
    assert not lue.interrompue and lue.document is None and lue.script == b"texte\n"
    attendu = ("etats/cibles/0.0/120/valeurs/D_H" if cas == "valeur non finie"
               else "graine 4 : ValueError : refus sur deux lignes")
    assert attendu in lue.echec
    assert ref.main([]) == 1


@pytest.mark.parametrize("code", [0, 3])
def test_publication_relue_a_l_octet_et_codes_de_sortie(tmp_path, modele, monkeypatch, capsys, code):
    """Chaîne `--publier` → `--journaux`, script réel et sa référence remplacés par des essais :
    sortie d'erreur exclue, code relu et rendu. La référence modifiée, la publication reste
    complète et le contrôle de #179 rend le code 1 ; les métadonnées illisibles, le motif est
    publié comme un calcul en échec."""
    (tmp_path / "outils").mkdir()
    (tmp_path / "outils" / "etat_stationnaire.py").write_text(
        f"import sys\nprint('sortie')\nprint('erreur', file=sys.stderr)\nsys.exit({code})\n",
        encoding="utf-8")
    monkeypatch.setattr(ref, "calculer", lambda meta: modele)
    monkeypatch.setattr(ref, "metadonnees_du_calcul", metadonnees)
    releve = ref._releve_cout()
    monkeypatch.setattr(ref, "RACINE", tmp_path)
    monkeypatch.setattr(ref, "REPERTOIRE_DES_REFERENCES", tmp_path)
    texte = tmp_path / ref.NOM_DU_TEXTE
    texte.write_bytes(b"sortie\n")
    assert ref.main(["--publier"]) == (1 if code else 0)
    monkeypatch.setattr(ref, "_releve_cout", lambda: releve)
    lue = relire(tmp_path, capsys.readouterr().out.splitlines())
    assert lue.octets == ref.en_json(modele)
    assert (lue.script, lue.code_du_script) == (b"sortie\n", code)
    assert ref.main(["--journaux", str(tmp_path / "run_7_job_1.txt")]) == 2
    capsys.readouterr()
    texte.write_bytes(b"autre\n")
    assert ref.main(["--publier"]) == 1
    publie = capsys.readouterr().out
    assert "CONTRÔLE NON TENU" in publie
    lue = relire(tmp_path, publie.splitlines())
    assert (lue.document, lue.script) == (modele, b"sortie\n")

    def illisibles():
        raise OSError("métadonnées illisibles")
    monkeypatch.setattr(ref, "metadonnees_du_calcul", illisibles)
    assert ref.main(["--publier"]) == 1
    lue = relire(tmp_path, capsys.readouterr().out.splitlines())
    assert lue.echec == "OSError : métadonnées illisibles" and lue.script == b"sortie\n"


# --------------------------------------------------------------------------
# Contrôle de la sortie du script d'état stationnaire (#179)
# --------------------------------------------------------------------------

TEXTE = "".join(f"ligne {i} : é = {i / 7!r}\n" for i in range(1, 101)).encode("utf-8")


@pytest.fixture
def controler(tmp_path, monkeypatch, capsys):
    """`--controler-script` contre `TEXTE`, script remplacé : (code de sortie, lignes publiées)."""
    monkeypatch.setattr(ref, "REPERTOIRE_DES_REFERENCES", tmp_path)
    monkeypatch.setattr(ref, "_processeur", lambda: "CPU d'essai")
    monkeypatch.setenv("ImageOS", "ubuntu26")
    monkeypatch.setenv("ImageVersion", "1.2")
    (tmp_path / ref.NOM_DU_TEXTE).write_bytes(TEXTE)

    def lancer(sortie, code=0):
        monkeypatch.setattr(ref, "sortie_du_script", lambda: (sortie, code))
        rendu = ref.main(["--controler-script"])
        return rendu, capsys.readouterr().out.splitlines()
    return lancer


def test_controle_du_script_tenu_a_l_octet_seulement(controler):
    assert controler(TEXTE)[0] == 0
    for sortie, motif in ((TEXTE[:-1], "sortie différente"), (TEXTE + b"\n", "sortie différente"),
                          (TEXTE.replace(b"\n", b"\r\n", 1), "sortie différente"),
                          (TEXTE.replace(b"\xc3\xa9", b"\xe9", 1), "sortie différente")):
        code, lignes = controler(sortie)
        assert code == 1 and any("NON TENU" in x and motif in x for x in lignes)
        assert "1 ligne(s) de même numéro diffèrent" in lignes
    code, lignes = controler(TEXTE, 3)
    assert code == 1 and "CONTRÔLE NON TENU : script en échec (code 3)" in lignes


def test_controle_du_script_refuse_une_sortie_vide_meme_contre_une_reference_vide(controler,
                                                                                  tmp_path):
    for sortie in (b"", b"\n"):
        (tmp_path / ref.NOM_DU_TEXTE).write_bytes(sortie)
        code, lignes = controler(sortie)
        assert code == 1 and "CONTRÔLE NON TENU : sortie vide" in lignes


def test_controle_du_script_en_echec_publie_de_quoi_juger(controler):
    """Processeur, image, deux empreintes, lignes différentes en nombre borné, consigne."""
    sortie = TEXTE.replace(b"ligne 7 :", b"ligne 7 bis :")
    code, lignes = controler(sortie)
    texte = "\n".join(lignes)
    assert code == 1
    for attendu in ("processeur : CPU d'essai", "image : ubuntu26 1.2",
                    hashlib.sha256(TEXTE).hexdigest(), hashlib.sha256(sortie).hexdigest(),
                    "ligne 7, référence : 'ligne 7 : é = 1.0'",
                    "ligne 7, obtenue   : 'ligne 7 bis : é = 1.0'",
                    "Si ni outils/etat_stationnaire.py, ni src/, ni uv.lock, ni .python-version "
                    "n'ont changé, c'est un fait de plateforme", "pas de régénération"):
        assert attendu in texte
    _, lignes = controler(TEXTE.replace(b"ligne", b"x" * 1000))
    assert "100 ligne(s) de même numéro diffèrent" in lignes
    assert sum(", obtenue " in x for x in lignes) == ref.LIGNES_DIFFERENTES
    assert "  … et 80 autre(s) ligne(s)" in lignes
    assert max(map(len, lignes)) < 300
    # Écart au-delà de la largeur publiée : il est cité.
    a, b = ref.lignes_differentes(b"x" * 900 + b"1", b"x" * 900 + b"2")[1:]
    assert a.endswith("x1'") and b.endswith("x2'") and max(len(a), len(b)) < 300


def test_controle_du_script_sans_reference_refuse(controler, tmp_path):
    (tmp_path / ref.NOM_DU_TEXTE).unlink()
    assert controler(TEXTE)[0] == 2


def test_sorties_en_utf_8_sous_une_console_cp1252(tmp_path, modele, monkeypatch):
    """« − » et « ϖ » n'existent pas en cp1252 : l'exception rendrait le code 1, critère non tenu."""
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")
    chemin = tmp_path / "run_7_job_1.txt"
    chemin.write_text(journal(modele), encoding="utf-8")
    rendu = subprocess.run([sys.executable, ref.__file__, "--journaux", str(chemin)],
                           check=False, capture_output=True)
    assert rendu.returncode == 2, rendu.stderr.decode("utf-8", "replace")  # une exécution sur dix
    assert "|x − x_ref|" in rendu.stdout.decode("utf-8")
    # Script d'état stationnaire remplacé : seul l'encodage de sa sortie est en cause.
    (tmp_path / "outils").mkdir()
    (tmp_path / "outils" / "etat_stationnaire.py").write_text("print('ϖ − é')", encoding="utf-8")
    monkeypatch.setattr(ref, "RACINE", tmp_path)
    sortie, code = ref.sortie_du_script()
    assert (sortie.strip(), code) == ("ϖ − é".encode(), 0)


def test_comparer_code_de_sortie(tmp_path, modele, document, monkeypatch):
    chemin = tmp_path / "reference.json"
    chemin.write_bytes(ref.en_json(modele))
    monkeypatch.setattr(ref, "calculer", lambda meta: document)
    assert ref.main(["--comparer", str(chemin)]) == 0
    cle = [c for c in ref.cles() if c.classe == "O"][0]
    poser(document, cle.chemin, lire(modele, cle.chemin) * (1 + 1e-9))
    assert ref.main(["--comparer", str(chemin)]) == 1


def test_publier_publie_un_document_que_les_gardes_refusent(modele, document, monkeypatch, capsys):
    cle = [c for c in ref.cles() if c.classe == "Z"][0]
    poser(document, cle.chemin, 1e-20)
    monkeypatch.setattr(ref, "calculer", lambda meta: document)
    monkeypatch.setattr(ref, "sortie_du_script", lambda: (b"texte\n", 0))
    assert ref.main(["--publier"]) == 1
    lignes = capsys.readouterr().out.splitlines()
    assert ref.octets_du_journal(ref.DOCUMENT, lignes) == ref.en_json(document)


def test_etapes_de_ci_dans_le_travail_de_la_mesure():
    """Lancement manuel : `--publier`, qui contrôle aussi la sortie du script ; tout autre passage :
    `--controler-script`. Les deux conditions se complètent, après les tests, même en échec."""
    texte = (RACINE / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    travail = texte[texte.index("\n  tests:\n"):texte.index("\n  concordance:\n")]
    assert "continue-on-error" not in travail  # ni au niveau du travail, ni sur une étape
    for option, signe in (("--publier", "=="), ("--controler-script", "!=")):
        commande = f"run: uv run --locked python outils/regenerer_references.py {option}\n"
        assert texte.count(commande) == 1
        etape = travail[travail.rindex("- name:", 0, travail.index(commande)):
                        travail.index(commande)]
        assert f"if: ${{{{ !cancelled() && github.event_name {signe} 'workflow_dispatch' }}}}" in etape
        assert travail.index("pytest -q tests/invariants") < travail.index(commande)
    assert "ecrire-reference" not in texte

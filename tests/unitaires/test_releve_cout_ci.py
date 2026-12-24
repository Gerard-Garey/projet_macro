"""Tests du relevé des coûts C et CT dans les journaux de la CI (#105, #110, #292).

Les journaux sont synthétiques et minimaux : les seules lignes que le script
lit (checkout, image, processeur, C, CT), avec l'horodatage de GitHub Actions en tête.
"""

import importlib.util
import json
from pathlib import Path

import pytest

SHA = "2e643a2d1b43f15929a661b53a6b309129e34129"
AUTRE_SHA = "156564b" + "0" * 33
H = "2026-10-15T05:54:20.7841312Z "


def journal(c=None, reps=None, image="20261012.334.1", sha=SHA, fetch_seul=False, processeur=None,
            ct=0.5):
    """Texte d'un journal fabriqué ; `None` omet la ligne correspondante."""
    lignes = [f"{H}##[group]Run actions/checkout@v4"]
    if sha is not None:
        lignes.append(
            f"{H}[command]/usr/bin/git -c protocol.version=2 fetch --no-tags --depth=1 origin "
            f"+{sha}:refs/remotes/origin/main"
        )
        if not fetch_seul:
            lignes += [f"{H}[command]/usr/bin/git log -1 --format=%H", f"{H}{sha}"]
    lignes.append(f'{H}\x1b[36;1mecho "ImageOS=${{ImageOS:-?}} ImageVersion=${{ImageVersion:-?}}"\x1b[0m')
    if image is not None:
        lignes.append(f"{H}ImageOS=ubuntu24 ImageVersion={image}")
    if processeur is not None:
        # Colonnes de lscpu, dont deux lignes voisines qui ne doivent pas être lues.
        lignes.append(f"{H}BIOS Model name:                         autre")
        lignes.append(f"{H}  Model name:                            autre")
        lignes.append(f"{H}Model name:                              {processeur}")
    if c is not None:
        reps = reps or [c + 0.01, c, c + 0.002, c + 0.003, c + 0.004]
        texte_reps = ", ".join(f"{r:.4f}" for r in reps)
        lignes.append(f"{H}  C = {c:.4f} ms par pas (répétitions : {texte_reps})")
        lignes.append(f"{H}  seuil 0.5 ms : marge 0.1 ms, rapport seuil / C = 1.38")
    if ct is not None:
        lignes.append(f"{H}Coût du socle complet (critère G1, #292), état initial compris")
        lignes.append(ligne_ct(ct, [ct + 0.01, ct, ct + 0.005, ct + 0.006, ct + 0.007]))
        # Part d'un bloc : ligne voisine, « par pas » sans « mensuel », qui ne doit pas être lue.
        lignes.append(f"{H}  prix : 0.0042 ms par pas (répétitions : 0.0044, 0.0042 ; 1 appels par pas)")
    return "\n".join(lignes) + "\n"


def ligne_ct(ct, reps):
    """Ligne publiée par `test_budget_par_pays_semaine`."""
    texte_reps = ", ".join(f"{r:.4f}" for r in reps)
    return (f"{H}  {ct:.4f} ms par pas mensuel (répétitions : {texte_reps}) ; {ct * 12 / 52:.4f} ms par "
            "pays-semaine (budget 1 ms) ; seuil 52/12 = 4.3333 ms par pas, sans marge")


def ecrire(dossier, nom, contenu):
    chemin = dossier / nom
    chemin.write_text(contenu, encoding="utf-8")
    return chemin


def test_extraction_exacte(releve_cout, tmp_path):
    chemin = ecrire(tmp_path, "run_38689324771_job_116271332120.txt",
                    journal(0.3622, [0.3700, 0.3739, 0.3642, 0.3623, 0.3622]))
    r = releve_cout.lire_journal(chemin)
    assert r.run == 38689324771
    assert r.commit == SHA and r.commit_source == "journal"
    assert r.image == "ubuntu24 20261012.334.1"
    assert r.c_ms == 0.3622
    assert r.repetitions_ms == (0.3700, 0.3739, 0.3642, 0.3623, 0.3622)


def test_commit_de_git_log_prefere_a_celui_du_fetch(releve_cout, tmp_path):
    texte = journal(0.3, sha=AUTRE_SHA, fetch_seul=True)
    texte += f"{H}[command]/usr/bin/git log -1 --format=%H\n{H}{SHA}\n"
    assert releve_cout.lire_journal(ecrire(tmp_path, "run_1.txt", texte)).commit == SHA


def test_commit_lu_dans_la_ligne_de_fetch_a_defaut(releve_cout, tmp_path):
    chemin = ecrire(tmp_path, "run_1.txt", journal(0.3, fetch_seul=True))
    assert releve_cout.lire_journal(chemin).commit == SHA


def test_run_absent_du_nom(releve_cout, tmp_path):
    assert releve_cout.lire_journal(ecrire(tmp_path, "journal.txt", journal(0.3))).run is None


def test_statistiques(releve_cout, tmp_path):
    valeurs = {1: (0.27, "A"), 2: (0.42, "B"), 3: (0.43, "B"), 4: (0.36, "B")}
    for run, (c, image) in valeurs.items():
        ecrire(tmp_path, f"run_{run}_job_9.txt", journal(c, image=image))
    resultat = releve_cout.synthese(releve_cout.relever([tmp_path]))
    ens = resultat["ensemble"]
    assert ens["n"] == 4
    assert ens["minimum_ms"] == 0.27 and ens["maximum_ms"] == 0.43
    # Effectif pair : moyenne des deux valeurs centrales, (0.36 + 0.42) / 2.
    assert ens["mediane_ms"] == pytest.approx(0.39)
    assert ens["rapport_max_min"] == pytest.approx(0.43 / 0.27)
    assert list(resultat["par_image"]) == ["ubuntu24 A", "ubuntu24 B"]
    assert resultat["par_image"]["ubuntu24 A"]["n"] == 1
    # Médiane publiée quel que soit l'effectif, contrairement aux classes de processeur (#110).
    assert resultat["par_image"]["ubuntu24 A"]["mediane_ms"] == 0.27
    seul = releve_cout.synthese(releve_cout.relever([tmp_path / "run_1_job_9.txt"]))
    assert seul["ensemble"]["mediane_ms"] == 0.27
    assert resultat["par_image"]["ubuntu24 A"]["rapport_max_min"] == pytest.approx(1.0)
    assert resultat["par_image"]["ubuntu24 B"]["mediane_ms"] == pytest.approx(0.42)


@pytest.mark.parametrize("champs", [{"c": None}, {"image": None}, {"ct": None}])
def test_refus_d_un_journal_incomplet(releve_cout, tmp_path, champs, capsys):
    ecrire(tmp_path, "run_1.txt", journal(0.3))
    ecrire(tmp_path, "run_2.txt", journal(**({"c": 0.3} | champs)))
    with pytest.raises(releve_cout.JournalRefuse):
        releve_cout.relever([tmp_path])
    assert releve_cout.main([str(tmp_path)]) != 0
    assert "run_2.txt" in capsys.readouterr().err


# Coût publié au-dessus, puis au-dessous du minimum de ses répétitions (0.30).
@pytest.mark.parametrize("cout", [0.31, 0.29], ids=["au_dessus", "au_dessous"])
@pytest.mark.parametrize("nom", ["C", "CT"])
def test_refus_d_un_cout_qui_n_est_pas_la_meilleure_repetition(releve_cout, tmp_path, nom, cout):
    reps = [0.31, 0.30, 0.32, 0.33, 0.34]
    texte = journal(cout, reps) if nom == "C" else journal(0.3, ct=None) + ligne_ct(cout, reps) + "\n"
    chemin = ecrire(tmp_path, "run_1.txt", texte)
    with pytest.raises(releve_cout.JournalRefuse, match=f": {nom} = {cout:.4f} n'est pas le minimum"):
        releve_cout.lire_journal(chemin)


@pytest.mark.parametrize("nb", [1, 4, 6])
@pytest.mark.parametrize("nom", ["C", "CT"])
def test_refus_d_un_autre_nombre_de_repetitions(releve_cout, tmp_path, nom, nb):
    reps = [0.30] * nb
    texte = journal(0.3, reps) if nom == "C" else journal(0.3, ct=None) + ligne_ct(0.3, reps) + "\n"
    chemin = ecrire(tmp_path, "run_1.txt", texte)
    with pytest.raises(releve_cout.JournalRefuse, match=f": {nom} donné avec {nb} répétitions au lieu de 5"):
        releve_cout.lire_journal(chemin)


@pytest.mark.parametrize(
    "ajout, motif",
    [
        (f"{H}  C = 0.3000 ms par pas (répétitions : 0.3000)\n", "2 lignes C,"),
        (ligne_ct(0.5, [0.5]) + "\n", "2 lignes CT,"),
        (f"{H}ImageOS=ubuntu24 ImageVersion=20261004.327.1\n", "plusieurs images"),
        # Ligne d'image répétée à l'identique : refusée comme une ligne C répétée (docstring du script).
        (f"{H}ImageOS=ubuntu24 ImageVersion=20261012.334.1\n", "plusieurs images"),
    ],
    ids=["deux_lignes_C", "deux_lignes_CT", "deux_images", "deux_images_identiques"],
)
def test_refus_d_un_journal_ambigu(releve_cout, tmp_path, ajout, motif):
    chemin = ecrire(tmp_path, "run_1.txt", journal(0.3) + ajout)
    with pytest.raises(releve_cout.JournalRefuse, match=motif):
        releve_cout.lire_journal(chemin)


def test_refus_de_deux_journaux_au_meme_run(releve_cout, tmp_path):
    ecrire(tmp_path, "run_1_job_a.txt", journal(0.3))
    ecrire(tmp_path, "run_1_job_b.txt", journal(0.3))
    with pytest.raises(releve_cout.JournalRefuse, match="même run"):
        releve_cout.relever([tmp_path])


def test_refus_d_un_journal_donne_deux_fois(releve_cout, tmp_path):
    # Sans numéro de run, seul le chemin résolu distingue le doublon.
    chemin = ecrire(tmp_path, "journal.txt", journal(0.3))
    for chemins in ([chemin, chemin], [tmp_path, tmp_path / "." / "journal.txt"]):
        with pytest.raises(releve_cout.JournalRefuse, match="deux fois"):
            releve_cout.relever(chemins)


def test_refus_de_commits_differents(releve_cout, tmp_path, capsys):
    ecrire(tmp_path, "run_1.txt", journal(0.3))
    ecrire(tmp_path, "run_2.txt", journal(0.3, sha=AUTRE_SHA))
    assert releve_cout.main([str(tmp_path)]) != 0
    assert "commits différents" in capsys.readouterr().err


def test_commit_declare(releve_cout, tmp_path):
    ecrire(tmp_path, "run_1.txt", journal(0.3))
    ecrire(tmp_path, "run_2.txt", journal(0.3, sha=None))
    # Sans --commit, le journal sans commit est refusé.
    with pytest.raises(releve_cout.JournalRefuse, match="--commit"):
        releve_cout.relever([tmp_path])
    releves = releve_cout.relever([tmp_path], "2E643A2")
    assert [r.commit_source for r in releves] == ["journal", "--commit"]
    # Un commit lu qui ne commence pas par le commit déclaré est refusé.
    with pytest.raises(releve_cout.JournalRefuse, match="déclaré"):
        releve_cout.relever([tmp_path], "156564b")


def test_un_seul_commit_affiche_avec_commit_court(releve_cout, tmp_path, capsys):
    # --commit court et commit complet lu ailleurs : le lu, complet, est le seul affiché.
    ecrire(tmp_path, "run_1.txt", journal(0.3))
    ecrire(tmp_path, "run_2.txt", journal(0.3, sha=None))
    assert releve_cout.synthese(releve_cout.relever([tmp_path], "2e643a2"))["commit"] == SHA
    assert releve_cout.main([str(tmp_path), "--commit", "2e643a2"]) == 0
    assert f"Commit : {SHA}\n" in capsys.readouterr().out
    # Sans commit lu, le commit déclaré est affiché.
    (tmp_path / "run_1.txt").unlink()
    assert releve_cout.synthese(releve_cout.relever([tmp_path], "2e643a2"))["commit"] == "2e643a2"


def test_ordre_deterministe(releve_cout, tmp_path, capsys):
    for run, c in ((300, 0.30), (20, 0.20), (1000, 0.10)):
        ecrire(tmp_path, f"run_{run}_job_1.txt", journal(c))
    ecrire(tmp_path, "sans_run.txt", journal(0.4))
    runs = [r.run for r in releve_cout.relever([tmp_path])]
    assert runs == [20, 300, 1000, None]
    # Même sortie quel que soit l'ordre des chemins donnés.
    fichiers = sorted(tmp_path.glob("*.txt"))
    assert releve_cout.main(["--json", *map(str, fichiers)]) == 0
    direct = capsys.readouterr().out
    assert releve_cout.main(["--json", *map(str, reversed(fichiers))]) == 0
    assert capsys.readouterr().out == direct
    assert [e["run"] for e in json.loads(direct)["executions"]] == runs


def test_refus_sans_journal(releve_cout, tmp_path):
    assert releve_cout.main([str(tmp_path)]) != 0


EPYC = "AMD EPYC 7763 64-Core Processor"
XEON = "Intel(R) Xeon(R) 6973P-C"


def test_processeur_et_date_lus_sous_l_horodatage(releve_cout, tmp_path):
    # Le vrai journal commence par U+FEFF, avant le premier horodatage.
    # seul horodatage de cette seconde : une lecture qui le manquerait rendrait le suivant.
    texte = "\ufeff2026-10-15T05:54:19.0000000Z début\n" + journal(0.3, processeur=EPYC)
    chemin = ecrire(tmp_path, "run_1.txt", texte)
    r = releve_cout.lire_journal(chemin)
    assert r.processeur == EPYC
    assert r.date == "2026-10-15T05:54:19Z"


def test_date_lue_apres_une_premiere_ligne_sans_horodatage(releve_cout, tmp_path):
    chemin = ecrire(tmp_path, "run_1.txt", "sans horodatage\n" + journal(0.3))
    assert releve_cout.lire_journal(chemin).date == "2026-10-15T05:54:20Z"


def test_non_journalise_en_dernier(releve_cout, tmp_path):
    # « virt-x » suit « non journalisé » en ordre lexicographique.
    for run, processeur in enumerate((None, "virt-x", EPYC), start=1):
        ecrire(tmp_path, f"run_{run}.txt", journal(0.3, processeur=processeur))
    par = releve_cout.synthese(releve_cout.relever([tmp_path]))["par_processeur"]
    assert list(par) == [EPYC, "virt-x", "non journalisé"]


@pytest.mark.parametrize("processeur", [None, ""], ids=["sans_ligne", "ligne_vide"])
def test_processeur_non_journalise(releve_cout, tmp_path, processeur):
    chemin = ecrire(tmp_path, "run_1.txt", journal(0.3, processeur=processeur))
    assert releve_cout.lire_journal(chemin).processeur == "non journalisé"


def test_date_absente_sans_horodatage(releve_cout, tmp_path, capsys):
    ecrire(tmp_path, "run_1.txt", journal(0.3).replace(H, ""))
    assert releve_cout.relever([tmp_path])[0].date is None
    assert releve_cout.main([str(tmp_path)]) == 0
    assert "| 1 | — | 2e643a2 |" in capsys.readouterr().out


@pytest.mark.parametrize("second", [EPYC, XEON], ids=["identiques", "differents"])
def test_refus_de_deux_lignes_de_modele(releve_cout, tmp_path, capsys, second):
    texte = journal(0.3, processeur=EPYC) + f"{H}Model name:    {second}\n"
    ecrire(tmp_path, "run_1.txt", texte)
    assert releve_cout.main([str(tmp_path)]) == 2
    erreur = capsys.readouterr().err
    assert "run_1.txt" in erreur and "plusieurs modèles de processeur (2 lignes" in erreur


def test_statistiques_par_processeur(releve_cout, tmp_path, capsys):
    # Effectifs 3 (médiane publiée), 2 (médiane tue), 1 non journalisé (dernier).
    series = [(0.48, EPYC), (0.47, EPYC), (0.50, EPYC), (0.32, XEON), (0.34, XEON), (0.40, None)]
    for run, (c, processeur) in enumerate(series, start=1):
        ecrire(tmp_path, f"run_{run}_job_9.txt", journal(c, processeur=processeur))
    assert releve_cout.main([str(tmp_path), "--json"]) == 0
    resultat = json.loads(capsys.readouterr().out)
    assert [e["processeur"] for e in resultat["executions"]] == [p or "non journalisé" for _, p in series]
    par = resultat["par_processeur"]
    assert list(par) == [EPYC, XEON, "non journalisé"]
    assert [s["n"] for s in par.values()] == [3, 2, 1]
    assert [s["mediane_ms"] for s in par.values()] == [0.48, None, None]
    assert (par[XEON]["minimum_ms"], par[XEON]["maximum_ms"]) == (0.32, 0.34)
    # Les autres populations gardent leur médiane, quel que soit l'effectif.
    assert resultat["ensemble"]["mediane_ms"] == pytest.approx(0.435)
    assert resultat["par_image"]["ubuntu24 20261012.334.1"]["n"] == 6

    assert releve_cout.main([str(tmp_path)]) == 0
    lignes = capsys.readouterr().out.splitlines()
    assert f"| processeur {EPYC} | 3 | 0.4700 | 0.4800 | 0.5000 | 1.06 |" in lignes
    assert f"| processeur {XEON} | 2 | 0.3200 | — | 0.3400 | 1.06 |" in lignes
    assert "| processeur non journalisé | 1 | 0.4000 | — | 0.4000 | 1.00 |" in lignes
    assert any(f"| 2026-10-15T05:54:20Z | 2e643a2 | ubuntu24 20261012.334.1 | {EPYC} |" in l for l in lignes)


def test_cout_du_socle_complet_lu(releve_cout, tmp_path):
    reps = [0.5717, 0.5737, 0.5678, 0.5705, 0.5720]
    texte = journal(0.48, ct=None)
    r = releve_cout.lire_journal(ecrire(tmp_path, "run_1.txt", texte + ligne_ct(0.5678, reps) + "\n"))
    assert (r.ct_ms, r.ct_repetitions_ms) == (0.5678, tuple(reps))
    assert r.c_ms == 0.48
    # Libellé antérieur à #292 : même ligne, autre fin.
    ancienne = ligne_ct(0.5678, reps).split(" ; seuil")[0] + " ; budget du socle complet 2.708 ms par pas\n"
    assert releve_cout.lire_journal(ecrire(tmp_path, "run_2.txt", texte + ancienne)).ct_ms == 0.5678


def test_refus_sans_socle_complet_nomme_la_ligne(releve_cout, tmp_path, capsys):
    ecrire(tmp_path, "run_1.txt", journal(0.3, ct=None))
    assert releve_cout.main([str(tmp_path)]) == 2
    erreur = capsys.readouterr().err
    assert "run_1.txt" in erreur and "ms par pas mensuel (répétitions : …)" in erreur


def test_ligne_complete_du_tableau_par_execution(releve_cout, tmp_path, capsys):
    # Coûts et répétitions de C et de CT tous différents : une colonne prise pour l'autre se verrait.
    texte = journal(0.31, [0.35, 0.34, 0.31, 0.33, 0.32], processeur=EPYC, ct=None)
    texte += ligne_ct(0.51, [0.52, 0.51, 0.55, 0.54, 0.53]) + "\n"
    ecrire(tmp_path, "run_7.txt", texte)
    assert releve_cout.main([str(tmp_path)]) == 0
    assert (
        f"| 7 | 2026-10-15T05:54:20Z | 2e643a2 | ubuntu24 20261012.334.1 | {EPYC} "
        "| 0.3100 | 0.3500, 0.3400, 0.3100, 0.3300, 0.3200 "
        "| 0.5100 | 0.5200, 0.5100, 0.5500, 0.5400, 0.5300 |"
    ) in capsys.readouterr().out.splitlines()


def test_statistiques_du_socle_complet(releve_cout, tmp_path, capsys):
    # C constant : une statistique de CT calculée sur C se verrait.
    series = [(0.56, "A", EPYC), (0.55, "A", EPYC), (0.58, "B", EPYC), (0.38, "B", XEON), (0.40, "B", XEON)]
    for run, (ct, image, processeur) in enumerate(series, start=1):
        ecrire(tmp_path, f"run_{run}.txt", journal(0.3, ct=ct, image=image, processeur=processeur))
    assert releve_cout.main([str(tmp_path), "--json"]) == 0
    resultat = json.loads(capsys.readouterr().out)
    socle = resultat["socle_complet"]
    ens = socle["ensemble"]
    assert (ens["n"], ens["minimum_ms"], ens["mediane_ms"], ens["maximum_ms"]) == (5, 0.38, 0.55, 0.58)
    assert ens["rapport_max_min"] == pytest.approx(0.58 / 0.38)
    assert [s["maximum_ms"] for s in socle["par_image"].values()] == [0.56, 0.58]
    assert [s["mediane_ms"] for s in socle["par_processeur"].values()] == [0.56, None]
    assert socle["maximum_avec_marge_ms"] == pytest.approx(0.58 * 1.60)
    assert socle["budget_ms"] == pytest.approx(4.3333, abs=5e-5)
    assert resultat["ensemble"]["maximum_ms"] == 0.3

    assert releve_cout.main([str(tmp_path)]) == 0
    texte = capsys.readouterr().out
    assert f"| processeur {XEON} | 2 | 0.3800 | — | 0.4000 | 1.05 |" in texte.splitlines()
    assert "max CT × 1.60 = 0.9280 ms par pas, en regard de 52/12 = 4.3333 ms" in texte


@pytest.fixture(scope="module")
def budget():
    """Module `tests/invariants/test_budget.py`, chargé par son chemin."""
    chemin = Path(__file__).resolve().parents[1] / "invariants" / "test_budget.py"
    spec = importlib.util.spec_from_file_location("test_budget_du_releve", chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_nombre_de_repetitions_egal_a_celui_du_test_du_budget(releve_cout, budget):
    """Le nombre est écrit dans le script et dans `tests/invariants/test_budget.py`, qui publie les
    lignes : s'ils divergeaient, le relevé refuserait tout journal."""
    assert releve_cout.NB_REPETITIONS == budget.REPETITIONS_DU_COUT


def test_budget_du_socle_egal_au_seuil_du_test_du_budget(releve_cout, budget):
    """52/12 semaines par pas, écrit des deux côtés : le relevé compare au seuil que la CI contrôle."""
    assert releve_cout.BUDGET_CT_MS_PAR_PAS == budget.SEUIL_DU_SOCLE_MS_PAR_PAS
    assert releve_cout.BUDGET_CT_MS_PAR_PAS == (
        budget.BUDGET_MS_PAR_PAYS_SEMAINE * budget.SEMAINES_PAR_PAS)

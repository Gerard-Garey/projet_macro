"""Listes des batteries de vérification tenues identiques (issue #28, décision P9).

Trois documents énoncent les batteries : `CLAUDE.md` (« Commandes »), la
liste `BATTERIES` de `.claude/workflows/circuit-technique.js` et `README.md`
(« Batteries de vérification »). Contrôle mécanique par script (principe 7
des workflows) : chaque liste est lue dans son fichier, dans son ordre, puis
comparée aux autres ; chaque batterie doit aussi être exécutée en entier par la
CI, en une étape ou en étapes dont les sélections se complètent (#312).
"""

import json
import os
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
CI = RACINE / ".github" / "workflows" / "ci.yml"
OUTILS_LONGS = RACINE / ".github" / "workflows" / "outils-longs.yml"


def bloc_apres(texte, ancre, fichier):
    """Lignes non vides du premier bloc ``` qui suit la première `ancre`."""
    debut = texte.find(ancre)
    assert debut >= 0, f"{fichier} : ancre « {ancre} » absente"
    bloc = re.search(r"^```[^\n]*\n(.*?)^```", texte[debut:], re.M | re.S)
    assert bloc, f"{fichier} : aucun bloc de code après « {ancre} »"
    return [ligne.strip() for ligne in bloc.group(1).splitlines() if ligne.strip()]


def batteries_claude():
    texte = (RACINE / "CLAUDE.md").read_text(encoding="utf-8")
    section = texte[texte.index("## Commandes"):]
    return bloc_apres(section, "Batteries de vérification", "CLAUDE.md")


def batteries_readme():
    texte = (RACINE / "README.md").read_text(encoding="utf-8")
    section = texte[texte.index("## Commandes"):]
    return bloc_apres(section, "Batteries de vérification", "README.md")


def batteries_workflow():
    texte = (RACINE / ".claude" / "workflows" / "circuit-technique.js").read_text(
        encoding="utf-8")
    liste = re.search(r"^const BATTERIES = \[(.*?)^\]", texte, re.M | re.S)
    assert liste, "circuit-technique.js : liste BATTERIES absente"
    return re.findall(r"'([^']*)'", liste.group(1))


def etapes_ci():
    """Commandes `run:` d'une ligne de la CI, `--locked` retiré."""
    texte = CI.read_text(encoding="utf-8")
    commandes = re.findall(r"^\s*run: (?![|>])(.+)$", texte, re.M)
    return [c.strip().replace("uv run --locked ", "uv run ") for c in commandes]


# Options qu'une étape de la CI peut ajouter à une batterie pytest : la répartition sur plusieurs
# processus, sans effet sur les tests collectés, et une sélection par marque (`-m`).
REPARTITION = r"(?: -n auto --dist (?:loadfile|worksteal))?"
SELECTION = r"(?: -m (?P<marque>budget|\"not budget\"))?"


def selections(batterie, etapes):
    """Sélections (`None` : tous les tests ; sinon l'expression de `-m`) des étapes qui exécutent
    `batterie` ; une étape qui y ajoute une autre option (`-k`, `--ignore`…) fait échouer."""
    rendues = []
    for etape in etapes:
        if etape == batterie or etape.startswith(batterie + " "):
            lue = re.fullmatch(re.escape(batterie) + REPARTITION + SELECTION, etape)
            assert lue, f"option non admise dans la CI : {etape}"
            rendues.append(lue["marque"] and lue["marque"].strip('"'))
    return rendues


def est_couverte(batterie, etapes):
    """Vrai si les étapes exécutent toute la batterie : en une étape, ou en deux dont les
    sélections se complètent (`-m budget` et `-m "not budget"`)."""
    if not batterie.startswith("uv run pytest "):
        return batterie in etapes
    rendues = selections(batterie, etapes)
    return None in rendues or {"budget", "not budget"} <= set(rendues)


def test_listes_lues_non_vides_et_sans_doublon():
    for lire in (batteries_claude, batteries_workflow, batteries_readme):
        liste = lire()
        assert liste, lire.__name__
        assert len(set(liste)) == len(liste), (lire.__name__, liste)
        assert all(b.startswith("uv run ") for b in liste), (lire.__name__, liste)


def test_batteries_claude_et_workflow_identiques():
    assert batteries_workflow() == batteries_claude()


def test_batteries_readme_identiques():
    assert batteries_readme() == batteries_claude()


def test_chaque_batterie_est_une_etape_de_la_ci():
    manquantes = [b for b in batteries_claude() if not est_couverte(b, etapes_ci())]
    assert not manquantes, manquantes


def test_couverture_d_une_batterie_en_plusieurs_etapes():
    b = "uv run pytest -q tests/invariants"
    assert est_couverte(b, [b])
    assert est_couverte(b, [b + " -n auto --dist loadfile"])
    assert est_couverte(b, [b + " -m budget", b + ' -n auto --dist loadfile -m "not budget"'])
    # Une moitié manquante, ou aucune étape : des tests ne tourneraient plus.
    assert not est_couverte(b, [b + " -m budget"])
    assert not est_couverte(b, [b + ' -m "not budget"'])
    assert not est_couverte(b, ["uv run pytest -q tests/unitaires"])
    # Une option qui retire des tests n'est pas admise.
    for option in ("-k zero", "--ignore tests/invariants/test_zero.py", "-m lent", "-x",
                   "tests/invariants/test_zero.py"):
        with pytest.raises(AssertionError, match="option non admise"):
            est_couverte(b, [f"{b} {option}"])


def travaux(texte):
    """Travaux d'un workflow : {identifiant: texte du travail}."""
    morceaux = re.split(r"^  (\w+):\n", texte[texte.index("\njobs:\n"):], flags=re.M)
    return dict(zip(morceaux[1::2], morceaux[2::2], strict=True))


def test_etapes_des_batteries_sans_condition():
    """Une batterie sous condition (`if:`) pourrait ne pas tourner ; seule admise, `!cancelled()`
    sur une étape pytest, qui la fait tourner aussi après un échec. Les travaux qui portent les
    batteries n'ont eux-mêmes ni condition, ni `continue-on-error`."""
    texte = CI.read_text(encoding="utf-8")
    etapes = [e for e in re.split(r"^      - ", texte, flags=re.M)
              if re.search(r"^\s*run: uv run --locked (?:pytest |python outils/\S+ --strict)", e, re.M)]
    assert len(etapes) == 6
    for nom in ("tests", "concordance"):
        assert not re.findall(r"^    (?:if|continue-on-error):.*$", travaux(texte)[nom], re.M), nom
    for etape in etapes:
        conditions = re.findall(r"^\s*((?:if|continue-on-error):.*)$", etape, re.M)
        assert set(conditions) <= {"if: ${{ !cancelled() }}"}, etape


def script_de_l_etape(nom):
    """Commande `run: |` de l'étape `nom` de la CI, telle que l'exécuteur la reçoit."""
    texte = CI.read_text(encoding="utf-8")
    (etape,) = [e for e in re.split(r"^      - ", texte, flags=re.M) if e.startswith(f"name: {nom}\n")]
    return textwrap.dedent(re.search(r"^        run: \|\n((?:(?: {10}.*)?\n)+)", etape, re.M).group(1))


def motif_de_saut(systeme, bash, environnement):
    """Motif de saut des essais qui exécutent une étape : hors POSIX (faux `uv` en shell) ou sans
    bash ; `None` sinon, et toujours dans GitHub Actions, où l'absence de bash est un échec."""
    if environnement.get("GITHUB_ACTIONS") == "true" or (systeme == "posix" and bash):
        return None
    return f"étape de la CI non exécutable ici : système {systeme}, bash {bash or 'absent'}"


def test_saut_des_etapes_sans_bash_jamais_en_ci():
    assert motif_de_saut("posix", "/bin/bash", {}) is None
    assert "absent" in motif_de_saut("posix", None, {})
    assert "nt" in motif_de_saut("nt", "bash.exe", {})
    assert motif_de_saut("posix", None, {"GITHUB_ACTIONS": "true"}) is None


def executer_l_etape(nom, dossier, **environnement):
    """Exécution de l'étape dans `dossier`, sous le shell de GitHub Actions (`bash -e`) ; sauté si
    elle ne s'exécute pas ici (`motif_de_saut`)."""
    bash = shutil.which("bash")
    if motif := motif_de_saut(os.name, bash, os.environ):
        pytest.skip(motif)
    return subprocess.run([bash, "-e", "-c", script_de_l_etape(nom)], cwd=dossier, check=False,
                          capture_output=True, encoding="utf-8", env=os.environ | environnement)


@pytest.mark.parametrize("code, attendu, annonce", [
    (0, 0, None), (3, 0, "::warning"), (1, 1, "::error"), (2, 2, "::error"), (101, 101, "::error")])
def test_ecart_d_empreintes_met_le_travail_au_rouge(tmp_path, code, attendu, annonce):
    """#329 : le travail des empreintes échoue sur un écart (1), un arrêt ou un refus (2) et tout code
    inattendu ; le code 3 reste une alerte."""
    faux_uv = tmp_path / "uv"
    faux_uv.write_text(f"#!/bin/sh\nexit {code}\n", encoding="utf-8")
    faux_uv.chmod(0o755)
    rendu = executer_l_etape("Empreintes comparées à la référence publiée", tmp_path,
                             PATH=f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    assert rendu.returncode == attendu, rendu
    assert re.findall(r"^::\w+", rendu.stdout, re.M) == ([annonce] if annonce else [])


def test_travail_des_empreintes_non_requis():
    """#329 : le travail des empreintes n'est pas un contrôle requis du ruleset, et aucun
    `continue-on-error` ne masque son échec."""
    regles = json.loads((RACINE / ".github" / "ruleset-main.json").read_text(encoding="utf-8"))
    requis = {c["context"] for r in regles["rules"] if r["type"] == "required_status_checks"
              for c in r["parameters"]["required_status_checks"]}
    textes = travaux(CI.read_text(encoding="utf-8"))
    noms = {cle: re.search(r"^    name: (.+)$", texte, re.M).group(1) for cle, texte in textes.items()}
    assert requis and requis <= set(noms.values())
    assert noms["empreintes"] not in requis and "continue-on-error" not in textes["empreintes"]


def test_controle_des_fichiers_sensibles_echoue_si_git_echoue(tmp_path):
    """#331 : hors d'un dépôt, l'étape échoue au lieu de conclure « aucun fichier sensible » ; dans un
    dépôt, elle passe sans fichier sensible et échoue avec un, chemin accentué compris."""
    nom = "Aucun fichier sensible versionné"
    isole = {"GIT_CEILING_DIRECTORIES": str(tmp_path.parent)}
    rendu = executer_l_etape(nom, tmp_path, **isole)
    assert rendu.returncode != 0 and nom not in rendu.stdout
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    for fichier, attendu in (("lisible.txt", 0), ("été.txt", 0), (".env", 1), ("clé.pem", 1),
                             ("données/.env", 1)):
        (tmp_path / fichier).parent.mkdir(exist_ok=True)
        (tmp_path / fichier).write_text("x", encoding="utf-8")
        subprocess.run(["git", "add", "-f", fichier], cwd=tmp_path, check=True)
        assert executer_l_etape(nom, tmp_path, **isole).returncode == attendu, fichier
        subprocess.run(["git", "rm", "-q", "--cached", fichier], cwd=tmp_path, check=True)


def test_image_et_environnement_epingles_dans_les_workflows():
    """Une seule image, à version explicite, dans tous les workflows (#311, ADR 0003) ; versions
    d'uv et de Python et fils BLAS des outils longs identiques à ceux de la CI (#309)."""
    textes = {f.name: f.read_text(encoding="utf-8") for f in sorted(CI.parent.glob("*.y*ml"))}
    images = {i for t in textes.values() for i in re.findall(r"^\s*runs-on: (.+)$", t, re.M)}
    assert len(images) == 1 and re.fullmatch(r"ubuntu-\d\d\.\d\d", *images), images
    variables = r'^\s*((?:UV_VERSION|UV_MANAGED_PYTHON|OPENBLAS_NUM_THREADS|OMP_NUM_THREADS): "[^"]+")$'
    lues = {n: set(re.findall(variables, t, re.M)) for n, t in textes.items()}
    assert len(lues[CI.name]) == 4
    assert lues[OUTILS_LONGS.name] == lues[CI.name]
    # Fils BLAS : dans chaque travail de la CI qui calcule des trajectoires.
    for nom in ("tests", "empreintes"):
        for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
            assert f'{variable}: "1"' in travaux(textes[CI.name])[nom], (nom, variable)

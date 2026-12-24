"""Tests du contrôle des mots-clés de fermeture (#216).

Aucun test ne lit l'historique du clone : les messages sont écrits ici, et la
lecture de git se fait dans un petit dépôt créé dans `tmp_path`.
"""

import os
import shutil
import subprocess
import sys
import time

import pytest

SHA = "17c26c2" + "0" * 33
MOTS_CLES = ("close", "closes", "closed", "fix", "fixes", "fixed", "resolve", "resolves", "resolved")


@pytest.mark.parametrize("mot", MOTS_CLES)
def test_neuf_mots_cles_refuses(fermeture, mot):
    for forme in (mot, mot.upper(), mot.capitalize()):
        for suite in (" #12", ": #12", " : #12", ":#12", "\n#12", " Gerard-Garey/projet_macro#12",
                      ": Gerard-Garey/projet_macro#12", " GH-12",
                      " https://github.com/Gerard-Garey/projet_macro/issues/12",
                      " https://github.com/Gerard-Garey/projet_macro/pull/12"):
            assert len(fermeture.passages(SHA, f"code: essai ({forme}{suite})")) == 1, forme + suite


@pytest.mark.parametrize("message", [
    "_Closes #1_", "**Closes** #1", "**Closes:** #1", "__Closes__: #1", "***Closes #1***", "Closes **#1**",
    "Closes _a/b#1_",
])
def test_emphase_markdown_refusee(fermeture, message):
    assert len(fermeture.passages(SHA, message)) == 1


def test_phrase_de_17c26c2_signalee_avec_sa_ligne(fermeture):
    message = ("docs: rang 1 de la ligne 14 (#114, #131)\n\n"
               "Origine de « 1,0015 » retrouvée (b5e98f8). Pas de Closes #114 (P325,\nP332).\n")
    assert fermeture.passages(SHA, message) == [fermeture.Passage(SHA, 3, "Closes #114")]


@pytest.mark.parametrize("message", [
    "docs: sans fermeture de #114",
    "docs: #114 reste ouverte",
    "docs: ligne non close, phase 9 (#114)",
    "code: horizon fixé #114, valeurs préfixées #115",
    "docs: issues avec Closes, #171 réduite",
    "docs: disclose #12, prefix #12, fixe #12, enclosed #12",
    "docs: fixtures#12, closest/b#3, fix_a#12, hot_fix #12",
    "docs: un Closes par issue (#216)",
    "code: fix #12a",
    "docs: closes https://example.org/a/b/issues/12",
])
def test_messages_legitimes_acceptes(fermeture, message):
    assert fermeture.passages(SHA, message) == []


def test_tous_les_passages_sont_rendus(fermeture):
    lus = fermeture.passages(SHA, "Fixes #1\n\nresolves: a/b#2 et closed #3")
    assert [(p.ligne, p.texte) for p in lus] == [(1, "Fixes #1"), (3, "resolves: a/b#2"), (3, "closed #3")]


def test_codes_de_sortie_et_titre(fermeture, monkeypatch, capsys):
    monkeypatch.setattr(fermeture, "messages", lambda intervalle: [(SHA, "docs: #114 reste ouverte\n")])
    assert fermeture.main(["a..b"]) == 0
    assert fermeture.main(["a..b", "--titre=J3 : budget (#292)"]) == 0
    capsys.readouterr()
    # Un titre commençant par un tiret reste un titre.
    assert fermeture.main(["a..b", "--titre=--x Fixes #292"]) == 1
    assert "titre de la PR, ligne 1 : « Fixes #292 »" in capsys.readouterr().out
    monkeypatch.setattr(fermeture, "messages", lambda intervalle: [(SHA, "docs: x\n\nFixes #9\n")])
    assert fermeture.main(["a..b"]) == 1
    assert f"{SHA}, ligne 3 : « Fixes #9 »" in capsys.readouterr().out


@pytest.fixture
def git(tmp_path, monkeypatch):
    """Commande git dans un dépôt neuf, `tmp_path`."""
    # GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE… l'emportent sur `-C` : les commits d'essai iraient
    # dans le dépôt qu'elles désignent. Toute variable GIT_* est retirée.
    for nom in [n for n in os.environ if n.upper().startswith("GIT_")]:
        monkeypatch.delenv(nom)
    # Configuration de l'utilisateur écartée (signature, hooks).
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "absent"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    def lancer(*arguments):
        return subprocess.run(
            ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.org", *arguments],
            check=True, capture_output=True, text=True, encoding="utf-8").stdout.strip()

    lancer("init", "-q")
    assert (tmp_path / ".git").is_dir()  # sinon, aucun commit : git écrit ailleurs
    return lancer


def test_lecture_de_git(fermeture, git, tmp_path):
    shas = []
    for message in ("base, Fixes #1", "docs: é\n\nCloses #2", "docs: sans fermeture de #3"):
        git("commit", "-q", "--allow-empty", "-m", message)
        shas.append(git("rev-parse", "HEAD"))
    lus = fermeture.messages(f"{shas[0]}..HEAD", tmp_path)
    assert [(sha, m.strip()) for sha, m in lus] == [
        (shas[2], "docs: sans fermeture de #3"), (shas[1], "docs: é\n\nCloses #2")]
    # Commit de fusion compris.
    fusion = git("commit-tree", "HEAD^{tree}", "-p", "HEAD", "-p", shas[0], "-m", "Merge, Fixes #4")
    assert (fusion, "Merge, Fixes #4") in [
        (sha, m.strip()) for sha, m in fermeture.messages(f"{shas[0]}..{fusion}", tmp_path)]
    for intervalle in ("HEAD", "inconnu..HEAD", "--output=x..HEAD"):
        with pytest.raises(fermeture.ControleImpossible):
            fermeture.messages(intervalle, tmp_path)
    # Un intervalle sans commit ou à borne vide n'est pas un succès.
    for intervalle, motif in ((f"HEAD..{shas[0]}", "aucun commit"), ("..HEAD", "attendu"),
                              (f"{shas[0]}..", "attendu"), (f"{shas[0]}...", "attendu")):
        with pytest.raises(fermeture.ControleImpossible, match=motif):
            fermeture.messages(intervalle, tmp_path)
    # Clone superficiel : refusé, car l'intervalle y serait tronqué sans avertissement.
    (tmp_path / ".git" / "shallow").write_text(shas[1] + "\n", encoding="ascii")
    with pytest.raises(fermeture.ControleImpossible, match="superficiel"):
        fermeture.messages(f"{shas[1]}..HEAD", tmp_path)


def test_code_de_sortie_du_script(fermeture, git, tmp_path):
    # Le script lit le dépôt qui le contient : copié dans le dépôt d'essai.
    script = tmp_path / "outils" / "mots_cles_de_fermeture.py"
    script.parent.mkdir()
    shutil.copy(fermeture.__file__, script)
    for message in ("base", "docs: #2 reste ouverte", "docs: Closes #2"):
        git("commit", "-q", "--allow-empty", "-m", message)
    for intervalle, code in (("HEAD~2..HEAD~1", 0), ("HEAD~1..HEAD", 1), ("HEAD..HEAD~1", 2)):
        r = subprocess.run([sys.executable, str(script), intervalle], check=False, capture_output=True)
        assert r.returncode == code, r.stderr.decode("utf-8", "replace")


def test_controle_impossible_rend_2(fermeture, capsys):
    assert fermeture.main(["HEAD"]) == 2
    assert "contrôle impossible" in capsys.readouterr().err


def test_entree_adverse_en_temps_lineaire(fermeture):
    # Borne large : elle ne vise qu'un retour sur trace quadratique.
    debut = time.perf_counter()
    for texte in ("fix" + " " * 200_000 + "x", "fix " * 50_000, "fix " + "a-" * 100_000, "fix:" * 50_000,
                  "_" * 200_000 + "fix", "fix" + "*" * 200_000, "fix_" * 50_000):
        assert fermeture.passages(SHA, texte) == []
    assert time.perf_counter() - debut < 5

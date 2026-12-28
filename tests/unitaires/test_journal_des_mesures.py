"""Tests d'`outils/journal_des_mesures.py` et de ses lecteurs (#319) : une valeur, une équation ou un tableau en
vigueur que seul le journal des mesures écrit n'est jamais lu.

La lecture des valeurs publiées et des chiffres de la maquette est éprouvée dans `test_etat_stationnaire.py` et
`test_maquette_conjointe.py`. Limite déclarée : une ancienne valeur se cherche dans toute la sous-section du journal qui
répond à sa section, non dans l'entrée qui cite sa sous-section d'origine. Avant la séparation, 78 des 389 anciennes
valeurs suivies par `test_etat_stationnaire.py` étaient aussi barrées ailleurs dans leur section : la perte de leur
seule entrée ne serait pas vue.
"""

from pathlib import Path

import journal_des_mesures as jm
import pytest

RACINE = Path(__file__).resolve().parents[2]
H1, H2 = "a1" * 16, "b2" * 16
CORPS = """\\section{A}\\label{sec:a}
\\subsection{A1}\\label{sec:a-un}
vaut 1. \\label{tab:a-t}
\\section{B}\\label{sec:b}
"""
JOURNAL = """\\section{Journal}\\label{sec:journal}
\\subsection{Ce qui change}\\label{sec:changements-v3x}
1 & Bloc écrit
\\subsection{A}\\label{sec:journal-a}
\\label{tab:vieux} \\barre{0} 1
"""


def test_partage_du_texte():
    assert jm.corps(CORPS + JOURNAL) == CORPS == jm.corps(CORPS)
    for label in ("sec:a", "sec:a-un", "tab:a-t", "tab:vieux"):  # `tab:vieux` : déplacé avec son label
        assert jm.section_d_origine(CORPS + JOURNAL, label) == "sec:a"
        lu = jm.sous_section(CORPS + JOURNAL, label)
        assert "\\barre{0}" in lu and "Bloc écrit" not in lu
    assert jm.sous_section(CORPS + JOURNAL, "sec:b") == jm.sous_section(CORPS, "sec:a") == ""
    with pytest.raises(LookupError):
        jm.section_d_origine(CORPS + JOURNAL, "sec:absente")
    lignes = (CORPS + JOURNAL).splitlines()
    assert jm.lignes_du_corps(lignes) == CORPS.splitlines() == jm.lignes_du_corps(CORPS.splitlines())


@pytest.mark.parametrize("texte", [
    "\\section{A}\\label{sec:journal-a}", "\\label{sec:journal}",
    "\\section{J}\\label{sec:journal}\\label{sec:journal}", "\\section{J}\\label{sec:journal}\n\\section*{A}",
    "\\section{A}\\label{sec:journal-a}\n\\section{J}\\label{sec:journal}"])
def test_journal_ambigu_refuse(texte):
    with pytest.raises(ValueError):
        jm.corps(texte)


def test_label_en_commentaire_ne_coupe_pas_le_corps():
    texte = "\\section{A} 5\\,\\% \n% \\label{sec:journal}\nfin"
    assert jm.corps(texte) == texte
    coupe = "\\section{A}\n\\section{J} 5\\,\\% \\label{sec:journal}"
    assert jm.corps(coupe) == "\\section{A}\n"


def test_section_en_commentaire_ne_compte_pas():
    texte = ("\\section{A}\\label{sec:a}\n% \\section{X}\nvaut 1 \\label{tab:t}\n\\section{J}\\label{sec:journal}\n"
             "\\subsection{A}\\label{sec:journal-a}\n% \\section{Ancien titre}\nvalait 0")
    assert jm.corps(texte).endswith("\\label{tab:t}\n")
    assert jm.section_d_origine(texte, "tab:t") == "sec:a"
    assert jm.sous_section(texte, "tab:t").endswith("valait 0")


def test_empreinte_en_vigueur_lue_au_corps_seul(charger_outil):
    ep = charger_outil("empreintes_publiees")
    ligne = "\\texttt{{uv run python outils/mesures\\_longues.py}} ; empreinte normalisée {}\n"
    a, b = (ligne.format(f"\\nolinkurl{{{h * 2}}}") for h in (H1, H2))
    barree = ligne.format(f"\\barre{{\\nolinkurl{{{H2 * 2}}}}}")
    journal = "\\section{J}\\label{sec:journal}\n"
    assert ep.empreinte_publiee("mesures_longues", a + journal + barree) == H1 * 2
    assert ep.empreinte_publiee("mesures_longues", a + journal + a) == H1 * 2
    for texte in (journal + a, a + journal + b, barree + journal + b, a + journal * 2):
        with pytest.raises(ep.NonConcluant):
            ep.empreinte_publiee("mesures_longues", texte)


def test_equation_calibration_et_matrice_attendues_au_corps(concordance, matrices, tmp_path):
    """Une équation, la table de calibration ou une matrice que seul le journal porte est un écart."""
    journal = "\\section{J}\\label{sec:journal}\n"
    contenu = "\\begin{equation}\\label{eq:a-b}x\\end{equation}\n\\label{tab:calibration}\n"
    fichier = tmp_path / "spec.tex"
    lus = {}
    for nom, texte in (("corps", "\\section{A}\n" + contenu + journal), ("journal", journal + contenu)):
        fichier.write_text(texte, encoding="utf-8")
        rapport = concordance.verifier(fichier, tmp_path, tmp_path / "src", tmp_path / "outils")
        lus[nom] = [(e.regle, e.message) for e in rapport.ecarts if "journal des mesures" in e.message]
    assert lus["corps"] == [] and [regle for regle, _ in lus["journal"]] == [1, 7]
    fixture = matrices.preparer_tex(
        (RACINE / "tests" / "unitaires" / "donnees" / "matrices_conformes.tex").read_text(encoding="utf-8"))
    table, ecarts = matrices.lire_table(fixture, matrices.LABEL_FLUX, "spec")
    assert table is not None and ecarts == []
    table, ecarts = matrices.lire_table(journal + fixture, matrices.LABEL_FLUX, "spec")
    assert table is None and "journal des mesures" in ecarts[0].message
    # Journal non délimité (autre section après lui, sous-section sans lui) : écart, jamais une lecture au hasard.
    table, ecarts = matrices.lire_table("\\section{A}\\label{sec:journal-a}" + fixture, matrices.LABEL_FLUX, "spec")
    assert table is None and len(ecarts) == 1


def test_aucune_valeur_barree_au_corps():
    """Une valeur remplacée se lit au journal seul (CONVENTIONS.md, § 4.5) ; la définition de la macro ne compte pas."""
    texte = (RACINE / "docs" / "specification" / "nations_et_marches.tex").read_text(encoding="utf-8")
    lignes = [n for n, ligne in enumerate(jm.corps(texte).splitlines(), 1) if "\\barre{" in ligne]
    assert "\\barre{" in texte and not lignes, f"valeurs barrées au corps, lignes {lignes}"

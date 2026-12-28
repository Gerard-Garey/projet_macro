"""Tests d'`outils/separation_journal.py` (#319), à retirer avec lui en fin de branche.

Chaque faute est écrite dans un texte d'essai séparé correctement (`SEPARE`, à comparer à `ANCIEN`), puis cherchée
par le script. Les tests permanents du partage entre corps et journal sont dans `test_journal_des_mesures.py`.
"""

import io

import pytest

H1, H2 = "a1" * 16, "b2" * 16


@pytest.fixture(scope="module")
def sj(charger_outil):
    return charger_outil("separation_journal")


ANCIEN = rf"""\documentclass{{article}}
\begin{{document}}
Résumé.
\section*{{Ce qui change}}
\phantomsection\label{{sec:changements-v3x}}
\begin{{longtable}}{{ll}}
1 & Bloc écrit\\
\end{{longtable}}

\section{{Ménages}}\label{{sec:menages}}
Le bloc suit L.~Ball (p. 12, chap. 3 ; en u.m. par pas). Il vaut 0,5 point, \barre{{0,4}} avant l'issue \#12 ; la borne
n'est jamais atteinte.

Tenu.

\subsection{{Conditions}}\label{{sec:menages-conditions}}
\begin{{itemize}}
\item \textbf{{Vitesse.}} Ancien verdict : tenu à \barre{{3}} pas. Verdict : tenu.
\item La règle
\begin{{equation}}\label{{eq:menages-c}}
C = 0{{,}}5\,Y. % commentaire
\end{{equation}}
s'applique à $x = \barre{{$1{{,}}0$}}\,2{{,}}0$. Tenu.
\end{{itemize}}
\begin{{lecture}}[Consommation]
\variables $C$ : flux. \sens Elle lisse \code{{outil.vieux_nom}}.
\tracabilite{{dérivée}}{{nouvelle ; décision M27}}{{a.b_c}}
\end{{lecture}}
\begin{{longtable}}{{ll}}
\caption{{Valeurs publiées. Unité : point.}}\label{{tab:menages-t}}\\
\toprule
A & B\\
\midrule
\endfirsthead
A & B\\
\midrule
\endhead
x & 1,0 \barre{{2,0}}\\
y & 3,0\\
\end{{longtable}}
Empreinte \nolinkurl{{{H1}}}\allowbreak\nolinkurl{{{H2}}}. Bloc clos.
\section{{Prix}}\label{{sec:prix}}
Le prix suit. Tenu.
\end{{document}}
"""

_CORPS = [
    ("Il vaut 0,5 point, \\barre{0,4} avant l'issue \\#12 ; la borne\nn'est jamais atteinte.",
     "Il vaut 0,5 point ; la borne\nn'est jamais atteinte. Valeurs remplacées et anciens verdicts :\n"
     "\\S\\ref{sec:journal-menages}."),
    (" Ancien verdict : tenu à \\barre{3} pas.", ""),
    ("$x = \\barre{$1{,}0$}\\,2{,}0$", "$x = 2{,}0$"),
    ("Unité : point.}", "Unité : point. Valeurs remplacées et anciens verdicts : \\S\\ref{sec:journal-menages}.}"),
    ("1,0 \\barre{2,0}", "1,0"),
    (f"Empreinte \\nolinkurl{{{H1}}}\\allowbreak\\nolinkurl{{{H2}}}. ", ""),
    ("Elle lisse \\code{outil.vieux_nom}.", ""),
]
CHANGEMENTS = ANCIEN[ANCIEN.index("\\section*{Ce"):ANCIEN.index("\\section{Ménages}")]
JOURNAL = rf"""\section{{Journal des mesures}}\label{{sec:journal}}
Ce journal garde les valeurs remplacées.

{CHANGEMENTS.replace("section*", "subsection").replace("1 & Bloc écrit", "2 & Journal créé" + chr(92) * 2 + chr(10)
                                                       + "1 & Bloc écrit")}
\subsection{{Ménages}}\label{{sec:journal-menages}}
\textbf{{Valeur du bloc}} (\S\ref{{sec:menages}}). Il vaut 0,5 point, \barre{{0,4}} avant l'issue \#12 ; la borne n'est
jamais atteinte.

\textbf{{Vitesse, ancien verdict}} (\S\ref{{sec:menages-conditions}}). Ancien verdict : tenu à \barre{{3}} pas.

\textbf{{Règle}} (\S\ref{{sec:menages-conditions}}). La règle
\begin{{equation*}}
C = 0{{,}}5\,Y.
\end{{equation*}}
s'applique à $x = \barre{{$1{{,}}0$}}\,2{{,}}0$.

\textbf{{Tableau}} (\S\ref{{sec:menages-conditions}}).
\begin{{center}}\small
\begin{{longtable}}{{p{{2cm}}l}}
A & B\\
\midrule
x & 1,0 \barre{{2,0}}\\
\end{{longtable}}
\end{{center}}

\textbf{{Empreinte}} (\S\ref{{sec:menages-conditions}}). Empreinte
\barre{{\nolinkurl{{{H1}}}\allowbreak\nolinkurl{{{H2}}}}}. Elle lisse \texttt{{outil.vieux\_nom}}.
""".replace("equation*", "equation")


def _separer():
    texte = ANCIEN.replace(CHANGEMENTS, "")
    for avant, apres in _CORPS:
        assert texte.count(avant) == 1, avant
        texte = texte.replace(avant, apres)
    return texte.replace("\\end{document}", JOURNAL + "\\end{document}")


SEPARE = _separer()


def _remplacer(avant, apres, texte=SEPARE):
    assert texte.count(avant) == 1, (texte.count(avant), avant)
    return texte.replace(avant, apres)


# --- Découpage -------------------------------------------------------------------------------------


def test_unites_du_texte_d_essai(sj):
    """Abréviations, initiale, formule hors texte, rubriques, traçabilité, légende, tête répétée comptée une fois."""
    unites = [(u.section, u.genre, u.cle) for u in sj.decouper(ANCIEN).unites if u.section == "sec:menages"]
    formule = "\\begin{equation} C = 0{,}5\\,Y. \\end{equation}"
    assert [cle for _, _, cle in unites] == [
        "Ménages", "Le bloc suit L. Ball (p. 12, chap. 3 ; en u.m. par pas).",
        "Il vaut 0,5 point, \\barre{0,4} avant l'issue \\#12 ; la borne n'est jamais atteinte.", "Tenu.", "Conditions",
        "\\textbf Vitesse.", "Ancien verdict : tenu à \\barre{3} pas.", "Verdict : tenu.",
        f"La règle {formule} s'applique à $x = \\barre{{$1{{,}}0$}}\\,2{{,}}0$.", "Tenu.", "Consommation",
        "$C$ : flux.", "Elle lisse \\code{outil.vieux_nom}.", "dérivée", "nouvelle ; décision M27", "a.b_c",
        "Valeurs publiées.",
        "Unité : point.", "A & B", "x & 1,0 \\barre{2,0}", "y & 3,0",
        f"Empreinte \\nolinkurl{{{H1}}}\\nolinkurl{{{H2}}}.", "Bloc clos."]


@pytest.mark.parametrize("texte, phrases", [
    ("Selon C.~J. Nekarda (vol. 3). Suite", 2), ("sur L. Le reste", 2), ("exprimé en u.m. Le reste", 2),
    ("a. b c", 1), ("« Quoi ? » Suite", 2), ("voir \\nolinkurl{a. B%c}. Fin", 2), ("\\emph{Un. Deux.} Trois", 3),
    ("vaut $a. B$ et \\texttt{c. D}", 1), ("10,5. 3 cas", 2), ("l'éq. (3) tient", 1),
])
def test_fin_de_phrase(sj, texte, phrases):
    assert len(sj.decouper(texte).unites) == phrases


@pytest.mark.parametrize("texte", ["\\barre{0,5", "vaut $x", "\\end{longtable}", "\\section*",
                                   "\\section{J}\\label{sec:journal}\\section{A}\\label{sec:a}"])
def test_texte_illisible_refuse(sj, texte):
    with pytest.raises(ValueError):
        sj.decouper(texte)


# --- Texte inchangé et séparation correcte -----------------------------------------------------------


def _bilan(r):
    return (r.pertes, r.infractions, [u.cle for u in r.nouvelles])


def test_specification_comparee_a_elle_meme(sj):
    """Texte inchangé : zéro perte, zéro infraction, zéro unité neuve, chaque `\\barre` compté."""
    texte = sj.SPEC.read_text(encoding="utf-8")
    r = sj.comparer(texte, texte)
    assert _bilan(r) == ([], [], []) and not r.allegees and not r.intitules and not r.changements
    doc = sj.decouper(texte)
    compose = texte[texte.index("\\begin{document}"):]
    assert sum(u.cle.count("\\barre{") for u in doc.unites if u.zone != sj.PREAMBULE) == compose.count("\\barre{")


def test_separation_correcte(sj):
    r = sj.comparer(ANCIEN, SEPARE, ("sec:menages", "sec:prix"))
    assert _bilan(r) == ([], [], [])
    assert [a.neuf.cle for a in r.allegees] == [
        "Il vaut 0,5 point ; la borne n'est jamais atteinte.",
        "La règle \\begin{equation} C = 0{,}5\\,Y. \\end{equation} s'applique à $x = 2{,}0$.", "x & 1,0"]
    assert r.allegees[0].supprimes == ["\\barre{0,4} avant l' issue \\# 12"]
    assert [u.cle for u in r.deplacees] == ["Ancien verdict : tenu à \\barre{3} pas."]
    assert len(r.copiees) == 4 and len(r.intitules) == 5 and len(r.retouches) == 2
    assert [u.cle for u in r.changements] == ["2 & Journal créé"]
    assert r.barres == {"(tête du document)": 0, "sec:menages": 0, "sec:prix": 0}
    sortie = io.StringIO()
    sj.afficher(r, sortie)
    assert "Verdict : 0 perte(s), 0 infraction(s)" in sortie.getvalue()


# --- Pertes ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("avant, apres, perdue", [
    ("Le prix suit. ", "", "Le prix suit."),  # phrase du corps supprimée
    (" Ancien verdict : tenu à \\barre{3} pas.", "", "Ancien verdict"),  # phrase déplacée, mais non copiée
    ("tenu à \\barre{3} pas", "tenu à \\barre{4} pas", "Ancien verdict"),  # chiffre changé dans la copie
    ("tenu à \\barre{3} pas", "tenu à 3 pas", "Ancien verdict"),  # barre perdue dans la copie
    ("Il vaut 0,5 point, \\barre{0,4} avant l'issue \\#12", "Il vaut 0,5 point, \\barre{0,4}", "Il vaut"),  # allégée
    ("y & 3,0\\\\\n", "", "y & 3,0"),  # ligne de tableau supprimée
    ("y & 3,0", "y & 3,1", "y & 3,0"),
    ("x & 1,0 \\barre{2,0}\\\\\n", "", "x & 1,0"),  # copie de ligne absente
    ("Bloc clos.", "", "Bloc clos."),
    ("Le prix suit. Tenu.", "Le prix suit.", "Tenu."),  # même phrase écrite dans une autre section
    ("atteinte. Valeurs", "atteinte Valeurs", None),  # deux phrases collées : le renvoi n'est plus de sa forme
    ("Verdict : tenu.\n", "Verdict : tenu. % Suite.\n", None),  # commentaire : non comparé
    ("Verdict : tenu.\n", "% Verdict : tenu.\n", "Verdict : tenu."),  # phrase mise en commentaire
    ("décision M27", "décision M28", "décision M27"),
    ("C = 0{,}5\\,Y. % commentaire", "C = 0{,}6\\,Y.", None),  # équation du corps changée : phrase réécrite
    ("1 & Bloc écrit\\\\\n", "", "1 & Bloc écrit"),
    ("Résumé.", "", "Résumé."),
    ("\\barre{\\nolinkurl{" + H1, "\\barre{\\nolinkurl{" + H2, "Empreinte"),  # empreinte barrée, mais changée
])
def test_perte_detectee(sj, avant, apres, perdue):
    r = sj.comparer(ANCIEN, _remplacer(avant, apres))
    if perdue is not None:
        assert len(r.pertes) == 1 and perdue in r.pertes[0], r.pertes
    else:
        assert not r.pertes and bool(r.defauts or r.nouvelles) is ("% Suite." not in apres)


def test_doublon_perdu(sj):
    """Le compte se fait par section : un des deux « Tenu. » de la section manque, l'autre section garde le sien."""
    r = sj.comparer(ANCIEN, _remplacer("\nTenu.\n\n\\subsection{Cond", "\n\\subsection{Cond"))
    assert len(r.pertes) == 1 and "1 exemplaires lus dans la section, 2 attendus" in r.pertes[0]
    # Limite déclarée : masqué si le journal copie l'autre exemplaire ; la copie inutile est alors listée.
    masque = _remplacer("\nTenu.\n\n\\subsection{Cond", "\n\\subsection{Cond",
                        _remplacer("tenu à \\barre{3} pas.", "tenu à \\barre{3} pas. Tenu."))
    r = sj.comparer(ANCIEN, masque)
    assert not r.pertes and "Tenu." in [u.cle for u in r.deplacees]


def test_copie_sous_une_autre_section(sj):
    """Une unité versée au journal sous une autre section que la sienne est une perte, qui dit où elle est écrite."""
    phrase = " Ancien verdict : tenu à \\barre{3} pas."
    r = sj.comparer(ANCIEN, _remplacer(phrase, "").replace(
        "\\end{document}", f"\\subsection{{Prix}}\\label{{sec:journal-prix}}\n{phrase}\n\\end{{document}}"))
    assert len(r.pertes) == 1 and "autre section : sec:prix" in r.pertes[0]


@pytest.mark.parametrize("ancien, nouveau, admis", [
    ("Voir \\code{a.b_c}.", "Voir \\texttt{a.b\\_c}.", True), ("Voir \\texttt{a.b\\_c}.", "Voir \\code{a.b_c}.", False),
    (f"Vaut \\nolinkurl{{{H1}}}.", f"Vaut \\barre{{\\nolinkurl{{{H1}}}}}.", True),
    (f"Vaut \\barre{{\\nolinkurl{{{H1}}}}}.", f"Vaut \\nolinkurl{{{H1}}}.", False),
    ("Vaut 0,5.", "Vaut \\barre{0,5}.", False), ("Voir \\code{a.b_c}.", "Voir \\texttt{a.b}.", False),
])
def test_retouches_admises_au_journal_seulement(sj, ancien, nouveau, admis):
    def texte(corps, journal=""):
        return ("\\begin{document}\\section{A}\\label{sec:a}\n" + corps + "\n\\section{J}\\label{sec:journal}\n"
                "\\subsection{A}\\label{sec:journal-a}\n" + journal + "\n\\end{document}")
    reference = texte(ancien)
    assert (not sj.comparer(reference, texte("", nouveau)).defauts) is admis
    assert sj.comparer(reference, texte(nouveau)).pertes  # au corps, aucune retouche


# --- Unités neuves du corps ----------------------------------------------------------------------------


@pytest.mark.parametrize("neuve, allegee", [
    ("La borne n'est jamais atteinte.", True), ("Il vaut 0,5 point.", True),
    ("Il vaut 0,5 point (la borne n'est jamais atteinte).", True),
    ("Il vaut 0,5 point. La borne n'est jamais atteinte.", True),  # une phrase allégée en deux
    ("La borne n'est jamais atteinte. Il vaut 0,5 point.", False),  # dans un autre ordre
    ("Il vaut 0,4 point ; la borne n'est jamais atteinte.", False),  # la barre ôtée, non la valeur
    ("Il vaut 5 point.", False), ("Il vaut -0,5 point.", False), ("Il vaut environ 0,5 point.", False),
    ("Le bloc vaut 0,5 point.", False),
])
def test_allegement_ou_reecriture(sj, neuve, allegee):
    r = sj.comparer(ANCIEN, _remplacer("Il vaut 0,5 point ; la borne\nn'est jamais atteinte.", neuve))
    assert not r.pertes and (not r.nouvelles) is allegee, [u.cle for u in r.nouvelles]


def test_negation_supprimee_signalee(sj):
    r = sj.comparer(ANCIEN, _remplacer("la borne\nn'est jamais atteinte.", "la borne\nest atteinte."))
    sortie = io.StringIO()
    sj.afficher(r, sortie)
    assert not r.nouvelles and "négation ou restriction supprimée : jamais, n'" in sortie.getvalue()


@pytest.mark.parametrize("ligne, allegee", [("x & 1,0", True), ("x & ", True), ("1,0 & x", False), ("x 1,0", False),
                                            ("x & 2,0", False)])
def test_ligne_allegee_cellule_par_cellule(sj, ligne, allegee):
    r = sj.comparer(ANCIEN, _remplacer("x & 1,0\\\\", ligne + "\\\\"))
    assert not r.pertes and (not r.nouvelles) is allegee


# --- Infractions -----------------------------------------------------------------------------------------


@pytest.mark.parametrize("avant, apres, motif", [
    ("\\subsection{Ménages}\\label{sec:journal-menages}\n",
     "\\subsection{Ménages}\\label{sec:journal-menages}\n\\label{sec:journal-menages-conditions}\n", "-conditions"),
    ("\\textbf{Règle} (", "\\label{eq:menages-c}\\textbf{Règle} (", "label écrit 2 fois"),
    ("\\label{eq:menages-c}", "", "label disparu"),
    ("\\textbf{Règle} (", "\\begin{lecture}[Consommation]\\end{lecture}\\textbf{Règle} (", "encadré « lecture »"),
    ("\\label{sec:journal-menages}", "\\label{sec:journal-menage}", "sans section d'origine"),
    ("\\end{document}", "\\subsection{Prix}\\end{document}", "sans section d'origine"),
    ("\\end{document}", "\\subsection{A}\\label{sec:journal-prix}\n\\subsection{A}\\label{sec:journal-prix}\n"
     "\\end{document}", "répétée ou hors de l'ordre"),
    ("\\textbf{Tableau} (\\S\\ref{sec:menages-conditions})", "\\textbf{Tableau} (\\S\\ref{sec:prix})",
     "hors de sec:menages"),
    ("\\textbf{Tableau} (", "Phrase ajoutée. \\textbf{Tableau} (", "texte ajouté hors d'un intitulé"),
    ("p{2cm}l}\nA & B\\\\\n\\midrule\n", "p{2cm}l}\n", "sans l'en-tête d'origine : A & B"),
    ("Le prix suit. Tenu.", "Tenu. Le prix suit.", "changée de place"),
    ("Le prix suit. Tenu.", "Le prix suit. Tenu. Tenu.", "changée de place, ou répétée"),
    # Renvois : un par section et par tableau, à sa place, sous sa forme.
    ("\nTenu.\n\n\\subsection{Cond",
     "\nTenu. Valeurs remplacées et anciens verdicts : \\S\\ref{sec:journal-menages}.\n\n\\subsection{Cond",
     "plus d'un renvoi au journal dans section"),
    ("Bloc clos.", "Bloc clos (\\S\\ref{sec:journal-menages}).", "renvoi au journal dans une phrase"),
    ("$C$ : flux.", "$C$ : flux. Valeurs remplacées et anciens verdicts : \\S\\ref{sec:journal-menages}.",
     "ou un encadré"),
    ("y & 3,0", "y & 3,0 (\\S\\ref{sec:journal-menages})", "une cellule"),
    ("Le prix suit.", "Valeurs remplacées et anciens verdicts : \\S\\ref{sec:journal-menages}. Le prix suit.",
     "depuis sec:prix"),
    ("Le prix suit.", "Valeurs remplacées et anciens verdicts : \\S\\ref{sec:journal-prix}. Le prix suit.",
     "ailleurs qu'à la fin"),
    ("Le prix suit. Tenu.", "Le prix suit. Tenu. Valeurs remplacées et anciens verdicts : \\S\\ref{sec:journal-prix}.",
     "label absent : sec:journal-prix"),
    ("Bloc clos.", "Bloc clos.\\iffalse A \\fi", "non composé"),
    # En-tête supprimé d'un seul des deux blocs de tête.
    ("A & B\\\\\n\\midrule\n\\endfirsthead", "\\midrule\n\\endfirsthead", "tête répétée diffèrent"),
    ("A & B\\\\\n\\midrule\n\\endhead", "\\midrule\n\\endhead", "tête répétée diffèrent"),
    ("A & B\\\\\n\\midrule\n\\endhead", "A & C\\\\\n\\midrule\n\\endhead", "tête répétée diffèrent"),
])
def test_infraction_detectee(sj, avant, apres, motif):
    r = sj.comparer(ANCIEN, _remplacer(avant, apres))
    assert any(motif in x for x in r.infractions), r.infractions


def test_mention_suite_admise_dans_la_tete_repetee(sj):
    avec = _remplacer("A & B\\\\\n\\midrule\n\\endhead",
                      "\\multicolumn{2}{l}{\\emph{(suite)}}\\\\\nA & B\\\\\n\\midrule\n\\endhead", ANCIEN)
    assert not sj.comparer(avec, avec).infractions


@pytest.mark.parametrize("paragraphe, admis", [
    ("Le prix suit. {} Deux cas :\n\\begin{{itemize}}\\item Un.\\end{{itemize}}", True),
    ("Le prix suit. Deux cas : {}\n\\begin{{itemize}}\\item Un.\\end{{itemize}}", False),
    ("Le prix suit. {} Deux cas.\n\\begin{{itemize}}\\item Un.\\end{{itemize}}", False),
    ("{} Le prix suit. Deux cas :\n\\begin{{itemize}}\\item Un.\\end{{itemize}}", False),
])
def test_renvoi_devant_une_phrase_qui_annonce_une_liste(sj, paragraphe, admis):
    """Un premier paragraphe qui finit par « : » porte le renvoi avant sa dernière phrase, et là seulement."""
    journal = "\\subsection{Prix}\\label{sec:journal-prix}\n"
    renvoi = "Valeurs remplacées et anciens verdicts : \\S\\ref{sec:journal-prix}."
    ancien = _remplacer("Le prix suit.", paragraphe.format(""), ANCIEN)
    neuf = _remplacer("Le prix suit.", paragraphe.format(renvoi))
    neuf = neuf.replace("\\end{document}", journal + "\\end{document}")
    assert (not sj.comparer(ancien, neuf).defauts) is admis


@pytest.mark.parametrize("copie, admise", [("un \\barre{1} ;", True), ("un 1 ;", False),
                                           ("un \\barre{1}, deux ;", False)])
def test_copie_a_minuscule_sur_la_ligne_de_l_intitule(sj, copie, admise):
    ancien = "\\section{A}\\label{sec:a}\n\\begin{itemize}\n\\item un \\barre{1} ;\n\\end{itemize}\n"
    neuf = ("\\section{A}\\label{sec:a}\n\\section{J}\\label{sec:journal}\n\\subsection{A}\\label{sec:journal-a}\n"
            "\\textbf{Cas (J3)} (\\S\\ref{sec:a}). " + copie)
    assert (not sj.comparer(ancien, neuf).defauts) is admise


@pytest.mark.parametrize("corps, journal, admis", [
    ("\\textbf{Titre} : Le reste tient.", "\\textbf{Titre} : tenu à \\barre{3}.", True),
    ("\\textbf{Titre} : le reste tient.", "\\textbf{Titre} : tenu à \\barre{3}.", True),
    ("\\textbf{Titre} : Le reste tient.", "", False),  # phrase ôtée non copiée
    ("\\textbf{Titre} : Le reste.", "\\textbf{Titre} : tenu à \\barre{3}.", False),  # phrase gardée tronquée
    ("\\textbf{Autre} : Le reste tient.", "\\textbf{Titre} : tenu à \\barre{3}.", False),  # intertitre changé
    ("\\textbf{Titre} : tenu Le reste tient.", "\\textbf{Titre} : tenu à \\barre{3}.", False),
    ("\\textbf{Titre} : Autre fait.", "\\textbf{Titre} : tenu à \\barre{3}.", False),
])
def test_intertitre_colle_a_la_phrase_gardee(sj, corps, journal, admis):
    def texte(a, b=""):
        return ("\\section{A}\\label{sec:a}\n" + a + "\n\nAutre fait.\n\\section{J}\\label{sec:journal}\n"
                "\\subsection{A}\\label{sec:journal-a}\n\\textbf{Entrée} (\\S\\ref{sec:a}). " + b)
    r = sj.comparer(texte("\\textbf{Titre} : tenu à \\barre{3}. Le reste tient."), texte(corps, journal))
    assert (not r.defauts and not r.nouvelles) is admis, (r.pertes, r.infractions, r.nouvelles)


@pytest.mark.parametrize("ligne, valeurs", [
    ("x & 1,0", []), ("x & ", ["1,0"]), ("x & \\barre{2,0}", ["1,0"]), (" & 1,0", [])])
def test_valeur_non_barree_supprimee_d_une_ligne_signalee(sj, ligne, valeurs):
    r = sj.comparer(ANCIEN, _remplacer("x & 1,0\\\\", ligne + "\\\\"))
    assert not r.defauts and [v for a in r.allegees for v in a.valeurs_en_clair] == valeurs
    sortie = io.StringIO()
    sj.afficher(r, sortie)
    assert ("valeur non barrée supprimée : 1,0" in sortie.getvalue()) is bool(valeurs)


def test_barre_restante_refusee_sur_demande(sj):
    texte = _remplacer("Le prix suit.", "Le prix suit \\barre{1}.", ANCIEN)
    assert not sj.comparer(texte, texte).infractions
    r = sj.comparer(texte, texte, ("sec:prix",))
    assert r.infractions == ["sec:prix : 1 \\barre restants dans le corps, aucun attendu"]
    assert (r.barres["sec:menages"], r.barres["sec:prix"]) == (4, 1)


def test_ligne_de_commande(sj, monkeypatch, tmp_path, capsys):
    """Codes 0, 1 (sous `--strict` seulement) et 2 ; la référence est lue par git."""
    monkeypatch.setattr(sj.subprocess, "run", lambda commande, **_: sj.subprocess.CompletedProcess(
        commande, 0, stdout=ANCIEN if commande[2].startswith("abc:docs/specification/") else ""))
    fichier = tmp_path / "essai.tex"
    commun = [str(fichier), "--reference", "abc"]
    fichier.write_text(SEPARE, encoding="utf-8")
    assert sj.main([*commun, "--strict", "--sans-barre", "sec:menages"]) == 0
    assert sj.main([*commun, "--sans-barre", "sec:inconnue"]) == 2
    fichier.write_text(_remplacer("Bloc clos.", ""), encoding="utf-8")
    assert sj.main(commun) == 0
    assert sj.main([*commun, "--strict"]) == 1
    fichier.write_text("\\begin{document}\\barre{", encoding="utf-8")
    assert sj.main(commun) == 2 and sj.main([str(tmp_path / "absent.tex")]) == 2
    assert "illisible" in capsys.readouterr().err

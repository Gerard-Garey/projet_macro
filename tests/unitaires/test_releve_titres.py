"""Tests de l'outil `outils/releve_titres.py` (#148), sur des trajectoires courtes : témoins nul et fautif, forme du relevé, seuils de CT-2
et de J1, fenêtre arrêtée au premier plafond de caisse, contrôle des chocs. Aucun ne lit le relevé versionné, qui sortira du dépôt.

Fautes non vues : une convention de date changée des deux côtés à la fois (clôture ou ouverture d'un encours), puisque le relevé d'essai est
écrit par le même code ; la durée et la liste des trajectoires publiées, remplacées ici par des courtes."""

import copy
import json
import math

import pytest


@pytest.fixture(scope="module")
def outil(charger_outil):
    return charger_outil("releve_titres")


@pytest.fixture(scope="module")
def courts(outil):
    """TR1 et TR7 sur 36 tours, dépense rendue au tour 13 : (essais, trajectoires relevées)."""
    essais = {"TR1": outil.Essai("barème", 0.02, outil.BAREME_10, 36),
              "TR7": outil.Essai("dépense", 0.02, outil.Choc("theta_G", "facteur", 0.6, 12), 36)}
    with pytest.MonkeyPatch.context() as contexte:
        contexte.setattr(outil, "ESSAIS", essais)
        return essais, outil.relever()


@pytest.fixture
def depot(outil, courts, monkeypatch, tmp_path):
    """Dépôt fictif, `src/` propre, et trajectoires courtes ; rend le dossier `outils/`, vide."""
    (tmp_path / "outils").mkdir()
    monkeypatch.setattr(outil, "RACINE", tmp_path)
    monkeypatch.setattr(outil, "ESSAIS", courts[0])
    monkeypatch.setattr(outil, "_git", lambda *commande: "" if commande[0] == "status" else "abcdef0")
    return tmp_path / "outils"


@pytest.fixture
def releve(outil, depot):
    assert outil.main(["--ecrire"]) == 0
    return depot / "releve_titres_abcdef0.json"


def _alterer(chemin, changer):
    document = json.loads(chemin.read_text(encoding="utf-8"))
    changer(document["trajectoires"])
    chemin.write_text(json.dumps(document), encoding="utf-8")


def test_temoin_nul(outil, courts, releve, capsys):
    """Relevé relu au bit ; comparé au même moteur, écart zéro et code 0."""
    assert outil.lire(releve)["trajectoires"] == courts[1]
    capsys.readouterr()
    assert outil.main(["--comparer", str(releve)]) == 0
    sortie = capsys.readouterr().out
    assert sortie.endswith("**CT-2 et J1 : tenus ; CT-9 : non lue.**\n") and "non tenu, " not in sortie
    assert "| y | 0 | 0 |" in sortie


def test_temoin_fautif(outil, releve, capsys):
    """Une seule valeur de y, déplacée de 2e−9 en relatif : code 1, série et tour nommés."""
    def changer(trajectoires):
        trajectoires["TR1"]["series"]["y"][19] *= 1 + 2e-9
    _alterer(releve, changer)
    capsys.readouterr()
    assert outil.main(["--comparer", str(releve)]) == 1
    sortie = capsys.readouterr().out
    assert "| y | 2,00e−09 (tour 20), non tenu, dès le tour 20 |" in sortie and "**CT-2 : non tenu ; J1 : tenu ; CT-9 : non lue.**" in sortie
    assert sortie.count("non tenu, dès") == 1


def _sans_un_tour(t):
    t["TR7"]["tours"].pop()
    for serie in t["TR7"]["series"].values():
        serie.pop()


@pytest.mark.parametrize("changer", [
    _sans_un_tour,
    lambda t: t["TR7"]["tours"].__setitem__(5, 7),
    lambda t: t["TR1"]["series"]["L"].pop(),
    lambda t: t["TR1"]["series"].pop("L"),
    lambda t: t.pop("TR7"),
    lambda t: t["TR1"]["series"]["y"].__setitem__(3, math.nan),
    lambda t: t["TR1"]["series"]["y"].__setitem__(3, None),
    lambda t: t["TR1"].update(valeur=0.36),
    lambda t: t["TR7"].update(fin=13),
    lambda t: t["TR1"].pop("reperes"),
], ids=["tour manquant", "autre tour", "valeur manquante", "série manquante", "trajectoire manquante", "NaN", "null", "autre choc", "autre durée", "repères absents"])
def test_releve_d_une_autre_forme(outil, releve, changer):
    _alterer(releve, changer)
    assert outil.main(["--comparer", str(releve)]) == 2


def test_releve_illisible(outil, depot):
    fichier = depot / "x.json"
    assert outil.main(["--comparer", str(fichier)]) == 2
    fichier.write_text('{"forme": 1', encoding="utf-8")
    assert outil.main(["--comparer", str(fichier)]) == 2


def test_ecriture_refusee_si_src_est_modifie(outil, depot, monkeypatch):
    monkeypatch.setattr(outil, "_git", lambda *commande: "M src/nations/x.py" if commande[0] == "status" else "abcdef0")
    assert outil.main(["--ecrire"]) == 2
    assert list(depot.iterdir()) == []


def test_trajectoire_arretee_refusee(outil, releve, depot, monkeypatch, capsys):
    """Le moteur s'arrête (part d'investissement éteinte sous une dépense triplée) : rien n'est écrit (code 2) ; en comparaison, c'est un écart (code 1)."""
    releve.unlink()
    monkeypatch.setattr(outil, "ESSAIS", {"TR3": outil.Essai("dépense × 3", 0.0, outil.Choc("theta_G", "facteur", 3.0), 120)})
    assert outil.main(["--ecrire"]) == 2
    assert list(depot.iterdir()) == []
    assert "arrêt au pas" in capsys.readouterr().err
    monkeypatch.setattr(outil, "lire", lambda chemin: {"trajectoires": {}})
    assert outil.main(["--comparer", "x"]) == 1


def _constat(outil, avant, apres, grandeur):
    return next(c for c in outil.ct2("TR1", avant, apres) if c.grandeur == grandeur)


def test_seuil_relatif_et_seuil_absolu(outil, courts):
    """y se juge en relatif, i_CB en absolu, au seuil de 1e−9 : un écart de même taille absolue y a l'effet inverse."""
    avant = copy.deepcopy(courts[1]["TR1"])
    avant["series"]["y"] = [1000 * x for x in avant["series"]["y"]]
    for relatif, tenu in ((5e-10, True), (2e-9, False)):
        apres = copy.deepcopy(avant)
        apres["series"]["y"][5] *= 1 + relatif
        c = _constat(outil, avant, apres, "y")
        assert c.tenu is tenu and c.tour == 6 and c.valeur == pytest.approx(relatif, rel=1e-3)
    for absolu, tenu in ((5e-10, True), (2e-9, False)):
        apres = copy.deepcopy(avant)
        assert abs(apres["series"]["i_CB"][5]) < 0.1
        apres["series"]["i_CB"][5] += absolu
        c = _constat(outil, avant, apres, "i_CB")
        assert c.tenu is tenu and c.tour == 6 and c.valeur == pytest.approx(absolu, rel=1e-3)


@pytest.mark.parametrize("moteur", (0, 1), ids=("avant", "après"))
@pytest.mark.parametrize(("plafond", "tenu"), ((20, True), (21, False), (None, False), (1, False)))
def test_ct2_s_arrete_au_premier_plafond(outil, courts, moteur, plafond, tenu):
    """Écart dès le tour 20 : hors jugement si un plafond agit au tour 20, dans l'un ou l'autre moteur ; fenêtre vide : non tenu."""
    paire = [copy.deepcopy(courts[1]["TR1"]) for _ in range(2)]
    paire[1]["series"]["y"][19:] = [1.01 * x for x in paire[1]["series"]["y"][19:]]
    for k, t in enumerate(paire):
        t["reperes"]["premier_plafond"] = {"tour": plafond, "motif": "E1"} if plafond and k == moteur else None
    assert _constat(outil, *paire, "y").tenu is tenu


def test_plafond_au_plus_tot_des_deux_moteurs(outil):
    t = [{"reperes": {"premier_plafond": x and {"tour": x, "motif": "E1"}}} for x in (30, 20, None)]
    assert outil.plafond_commun(t[0], t[1]) == outil.plafond_commun(t[1], t[0]) == 20
    assert outil.plafond_commun(t[2], t[0]) == 30 and outil.plafond_commun(t[2], t[2]) is None


@pytest.mark.parametrize(("change", "motif"), (({"G_plan": 0.9}, "E1"), ({"Tr": 0.4}, "E6"), ({"perte_non_couverte": 1e-6}, "E13"),
                                              ({"G_plan": 0.9, "Tr": 0.4}, "E1, E6")))
def test_premier_plafond_des_trois_regles(outil, change, motif):
    series = {"y": [1.0] * 5, "G_plan": [1.0] * 5, "G_vise": [1.0] * 5, "Tr": [0.5] * 5, "Tr_lev": [0.5] * 5, "perte_non_couverte": [0.0] * 5}
    assert outil.premier_plafond(series) is None
    for nom, x in change.items():
        series[nom][2:] = [x] * 3
    assert outil.premier_plafond(series) == {"tour": 3, "motif": motif}


def test_j1_dette_moins_epargne(outil, courts):
    """Un excédent gardé au Trésor remplace un encours négatif : J1 est tenu ; perdu ou compté deux fois, il ne l'est pas."""
    avant = copy.deepcopy(courts[1]["TR1"])
    S = 0.3 * avant["series"]["PIB_12"][0]
    avant["series"]["B"] = [-S] * 36
    apres = copy.deepcopy(avant)
    apres["series"]["B"] = [0.0] * 36
    assert not outil.j1("TR1", avant, apres)[0].tenu
    apres["series"]["M_G"] = [x + S for x in apres["series"]["M_G_etoile"]]
    assert all(c.tenu for c in outil.j1("TR1", avant, apres))
    apres["series"]["B"], apres["series"]["M_G"] = [S] * 36, [x + 2 * S for x in apres["series"]["M_G_etoile"]]
    difference, moindre = outil.j1("TR1", avant, apres)
    assert difference.tenu and not moindre.tenu


def test_tours_gardes_et_pib_de_douze_tours(outil, courts):
    tours = outil.tours_gardes(1200)
    assert tours[:241] == [*range(1, 241), 252] and tours[-1] == 1200 and len(tours) == 320
    series = courts[1]["TR1"]["series"]
    assert len(series["PIB_12"]) == 25
    assert series["PIB_12"][3] == pytest.approx(sum(series["PIB"][3:15]), rel=1e-14)


def test_choc_controle_a_chaque_tour(outil):
    """Choc absent, d'une autre ampleur, retiré trop tôt ou jamais retiré : refusé ; le témoin sans choc est admis."""
    temoin = outil.derouler(0.02, None, 14)
    temporaire = outil.Choc("theta_G", "effort", -2.0, 12)
    traj = outil.derouler(0.02, temporaire, 14)
    assert traj.au_tour("G_vise", 1) < temoin.au_tour("G_vise", 1)
    for faux in (outil.Choc("theta_G", "effort", -2.01, 12), outil.Choc("theta_G", "effort", -2.0, 11), outil.Choc("theta_G", "effort", -2.0)):
        with pytest.raises(outil.ControleNonTenu):
            outil.exiger_le_choc(0.02, faux, traj)
    for choc in (temporaire, outil.BAREME_10):
        with pytest.raises(outil.ControleNonTenu, match="au tour 1,"):
            outil.exiger_le_choc(0.02, choc, temoin)
    with pytest.raises(outil.ControleNonTenu):
        outil.exiger_le_choc(0.02, None, traj)


@pytest.mark.parametrize("levier", ("theta_G", "tau_H"))
def test_effort_en_points_de_pib_au_tour_1(outil, levier):
    """Un effort de −2 points retire 2 % du PIB de référence à la dépense visée, ou les ajoute à l'impôt, dès le tour 1."""
    temoin, traj = outil.derouler(0.0, None, 1), outil.derouler(0.0, outil.Choc(levier, "effort", -2.0), 1)
    serie, signe = {"theta_G": ("G_vise", -1), "tau_H": ("T_H", 1)}[levier]
    ampleur = signe * (traj.au_tour(serie, 1) - temoin.au_tour(serie, 1)) / temoin.au_tour("PIB", 1)
    assert ampleur == pytest.approx(0.02, rel=1e-6)


def test_ct9_publie_sans_verdict_au_code(outil):
    """TR7 : écarts en % aux tours 81, 93 et 240, part payée au tour 81 des deux moteurs."""
    def serie(**changes):
        base = {nom: [1.0] * 240 for nom in ("y", "P", "G_plan", "G_vise")}
        for nom, (tour, x) in changes.items():
            base[nom][tour - 1] = x
        return {"tours": list(range(1, 241)), "series": base}
    texte = outil._ct9(serie(G_plan=(81, 0.72)), serie(y=(93, 1.01), P=(240, 0.98)))
    assert "| y | +0,0000 | +1,0000 | +0,0000 |" in texte and "| P | +0,0000 | +0,0000 | −2,0000 |" in texte
    assert "0,7200 avant, 1,0000 après ; exigence de CT-9 (= 1) tenue" in texte
    lus = [outil._exigence_ct9(serie(G_plan=(81, x))) for x in (1.0, 0.999)]
    assert lus == ["tenue", "non tenue"]


def _apres(outil, monkeypatch, trajectoires, changer):
    """Le moteur présent rend `trajectoires`, altérées par `changer`."""
    copie = copy.deepcopy(trajectoires)
    changer(copie)
    monkeypatch.setattr(outil, "relever", lambda: copie)


@pytest.mark.parametrize("changer", [
    lambda t: t["TR1"]["series"]["y"].__setitem__(3, math.nan),
    lambda t: t["TR1"]["series"]["M_G"].__setitem__(20, math.nan),
    lambda t: t["TR7"]["series"]["y"].__setitem__(3, math.inf),
    lambda t: t["TR1"]["series"]["y"].pop(),
    lambda t: t["TR1"]["series"]["PIB_12"].pop(),
    lambda t: t["TR7"]["series"].pop("L"),
    lambda t: t["TR1"]["series"]["PIB_12"].__setitem__(3, 0.0),
    lambda t: t["TR1"]["reperes"].update(plus_bas_i_CB=math.nan),
], ids=["NaN jugé par CT-2", "NaN jugé par J1", "infini sans verdict", "longueur inégale", "PIB de 12 tours plus court", "série absente", "PIB nul",
        "repère NaN"])
def test_serie_du_moteur_d_une_autre_forme(outil, courts, releve, monkeypatch, capsys, changer):
    """La série « après » passe par le contrôle du relevé : code 2, origine nommée, aucun verdict ; l'écriture la refuse aussi."""
    _apres(outil, monkeypatch, courts[1], changer)
    capsys.readouterr()
    assert outil.main(["--comparer", str(releve)]) == 2
    lu = capsys.readouterr()
    assert lu.out == "" and "refus : moteur présent" in lu.err
    releve.unlink()
    assert outil.main(["--ecrire"]) == 2 and not releve.exists()


def test_fenetre_de_ct2_raccourcie_nommee(outil, courts, releve, monkeypatch, capsys):
    """Un plafond nouveau au tour 20 écourte la fenêtre : nommé dans la ligne finale, verdict et code inchangés ; un plafond déjà au relevé, ou plus
    tardif, ne l'est pas."""
    def plafond(t):
        t["TR1"]["reperes"]["premier_plafond"] = {"tour": 20, "motif": "E13"}
    _apres(outil, monkeypatch, courts[1], plafond)
    capsys.readouterr()
    assert outil.main(["--comparer", str(releve)]) == 0
    fin = capsys.readouterr().out.splitlines()[-1]
    assert fin == ("**CT-2 et J1 : tenus ; CT-9 : non lue.** CT-2 jugé sur une fenêtre plus courte qu'au relevé : TR1, tours 1 à 19 au lieu de "
                   "tours 1 à 36, plafond nouveau : tour 20 (E13).")
    _alterer(releve, plafond)
    assert outil.main(["--comparer", str(releve)]) == 0
    assert "plus courte" not in capsys.readouterr().out
    avant, apres = (copy.deepcopy(courts[1]["TR1"]) for _ in range(2))
    avant["reperes"]["premier_plafond"], apres["reperes"]["premier_plafond"] = {"tour": 20, "motif": "E1"}, {"tour": 25, "motif": "E1"}
    assert outil.fenetre_raccourcie("TR1", avant, apres) is None


def test_j1_seul_non_tenu(outil, courts, releve, monkeypatch, capsys):
    """B n'est pas jugé par CT-2 : son écart fait manquer J1 seul, et le code est 1."""
    _apres(outil, monkeypatch, courts[1], lambda t: t["TR1"]["series"]["B"].__setitem__(19, 1.001 * t["TR1"]["series"]["B"][19]))
    capsys.readouterr()
    assert outil.main(["--comparer", str(releve)]) == 1
    assert capsys.readouterr().out.endswith("**CT-2 : tenu ; J1 : non tenu ; CT-9 : non lue.**\n")


@pytest.mark.parametrize(("rang", "seuil"), ((0, 1e-9), (1, 1e-12)))
def test_seuils_de_j1(outil, courts, rang, seuil):
    """En points de % du PIB de 12 tours : tenu à la moitié du seuil, non tenu au double."""
    for facteur, tenu in ((0.5, True), (2.0, False)):
        avant = copy.deepcopy(courts[1]["TR1"])
        avant["series"]["B"] = [0.0] * 36
        apres = copy.deepcopy(avant)
        apres["series"]["M_G"] = list(apres["series"]["M_G_etoile"])
        x = facteur * seuil * avant["series"]["PIB_12"][8] / 100
        if rang == 0:
            apres["series"]["B"][19] = x
        else:  # dette et épargne égales : la différence reste nulle
            apres["series"]["B"][19] = apres["series"]["M_G"][19] = x
            apres["series"]["M_G_etoile"][19] = 0.0
        lus = outil.j1("TR1", avant, apres)
        assert lus[rang].tenu is tenu and lus[1 - rang].tenu and lus[rang].tour == 20


def test_essais_et_series_de_la_fiche(outil):
    """Fiche `titres_et_taux_negatifs.md`, § 2.1 et § 2.2, valeurs écrites ici : (cible, levier, forme, valeur, dernier tour, durée)."""
    lus = {nom: (e.pi, e.choc.levier, e.choc.forme, e.choc.x, e.choc.fin, e.nb) for nom, e in outil.ESSAIS.items()}
    assert lus == {
        "TR1": (0.02, "tau_H", "ajout", 0.10, None, 1200), "TR2": (0.0, "theta_G", "facteur", 0.8, None, 1200),
        "TR3": (0.0, "theta_G", "facteur", 0.5, None, 48), "TR4": (0.02, "theta_G", "facteur", 0.6, 130, 1200),
        "TR7": (0.02, "theta_G", "facteur", 0.6, 80, 240), "TR8 dépense": (0.0, "theta_G", "effort", -3.0, None, 1200),
        "TR8 barème": (0.0, "tau_H", "effort", -3.0, None, 1200)}
    assert outil.ESSAIS_CT2 == ("TR1", "TR2", "TR8 dépense", "TR8 barème") and outil.ESSAIS_J1 == ("TR1", "TR2", "TR3", "TR4")
    assert outil.JUGEES == ("y", "P", "C_vol", "I_vol", "D_H", "L", "i_CB", "r_hat", "D_c")
    assert {nom: outil.SERIES[nom][2] for nom in outil.JUGEES} == {
        **dict.fromkeys(("y", "P", "C_vol", "I_vol", "D_H", "L"), "relatif"), **dict.fromkeys(("i_CB", "r_hat", "D_c"), "absolu")}
    assert (outil.ESSAI_CT9, outil.TOURS_CT9) == ("TR7", (81, 93, 240))


def test_premier_tour_ou_la_dette_est_negative(outil, monkeypatch):
    """Une dette nulle, +0 ou −0, n'est pas négative ; le plus petit négatif l'est."""
    traj = outil.derouler(0.02, None, 12)
    traj.series["B"][:] = [1.0, 0.0, -0.0, -5e-324] + [-1.0] * 8
    monkeypatch.setattr(outil, "derouler", lambda *_: traj)
    monkeypatch.setattr(outil, "ESSAIS", {"TR1": outil.Essai("", 0.02, outil.BAREME_10, 12)})
    assert outil.relever()["TR1"]["reperes"]["premier_B_negatif"] == 4

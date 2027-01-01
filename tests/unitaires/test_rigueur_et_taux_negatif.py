"""Tests de l'outil `outils/rigueur_et_taux_negatif.py` (#223) : deux seuils à 120 tours, recherche au centième arrondie vers zéro, motifs
de refus, choc absent refusé, témoin sans choc, coût d'un taux négatif.

Fautes non vues : les seuils à 720 tours et à π* = 0 et 10 %, que seule la sortie de l'outil publie ; un manque plus étroit que le pas de
0,25 point, suivi de rigueurs admises (limite déclarée de la recherche)."""

from types import SimpleNamespace

import pytest
import republication as rep

from nations.observation.observateur import FinDePas


@pytest.fixture(scope="module")
def outil(charger_outil):
    return charger_outil("rigueur_et_taux_negatif")


@pytest.mark.parametrize(("levier", "attendu"), (("theta_G", 165), ("tau_H", 187)))
def test_seuil_a_120_tours(outil, levier, attendu):
    """À π* = 2 %, plus forte rigueur permanente sans i_CB < 0, en centièmes ; admise, et refusée un centième plus loin."""
    (k, motif), = outil.seuils(0.02, levier, None, (120,), ("zéro",)).values()
    assert (k, motif) == (attendu, "zéro")
    bas = [min(outil.rt.derouler(0.02, outil.rt.Choc(levier, "effort", -x / 100), 120).series["i_CB"]) for x in (k, k + 1)]
    assert bas[0] >= 0 > bas[1]


@rep.marque("#338", "fiche T5, § 9.1, et spécification : plus forte rigueur sans taux négatif, 1,43 et 1,56 point")
@pytest.mark.parametrize(("levier", "publie", "mesure"), (("theta_G", 143, 165), ("tau_H", 156, 187)))
def test_seuil_publie(outil, levier, publie, mesure):
    rep.comparer(outil.seuils(0.02, levier, None, (120,), ("zéro",))[120, "zéro"][0], publie=publie, mesure=mesure)


def test_fenetre_longue_plus_exigeante(outil):
    """La fenêtre courte se lit sur la trajectoire longue sans en prendre les manques tardifs."""
    lus = outil.seuils(0.02, "theta_G", None, (24, 120), ("zéro",))
    assert lus[24, "zéro"] == outil.seuils(0.02, "theta_G", None, (24,), ("zéro",))[24, "zéro"]
    assert lus[24, "zéro"][0] > lus[120, "zéro"][0]


@pytest.mark.parametrize(("seuil", "attendu"), ((0.4, 0), (24.9, 24), (25, 25), (142.7, 142), (1999.5, 1999), (2000, 2000)))
def test_arrondi_vers_zero(outil, seuil, attendu):
    """`manque` au-delà de `seuil` centièmes : la valeur rendue est admise ; à la borne, aucun motif."""
    assert outil.plus_forte(lambda k: "zéro" if k > seuil else None) == (attendu, None if attendu == 2000 else "zéro")


def test_motif_lu_au_premier_refus(outil):
    """Un arrêt un centième plus loin est publié comme tel, même si le critère manque ensuite."""
    k, motif = outil.plus_forte(lambda k: None if k <= 60 else outil.ARRET if k <= 70 else "zéro")
    assert (k, motif) == (60, outil.ARRET)
    assert outil._seuil(k, motif, "zéro") == "−0,60 (arrêt du moteur)"
    assert outil._seuil(60, "zéro", "zéro") == "−0,60" and outil._seuil(2000, None, "zéro") == "au-delà de −20,00"


def test_manque_et_arret(outil):
    """Taux lus aux tours 1 à la fenêtre ; un arrêt avant la fin est un refus, sauf si le critère manque avant lui."""
    traj = SimpleNamespace(executes=4, series={"i_CB": [0.01, 0.0, -0.0075, -0.0076], "d_rho": [0.0, -0.1, 0.05, -0.11]})
    lus = {nom: [outil.premier_manque(traj, nom, fenetre) for fenetre in (2, 3, 4, 5)] for nom in outil.CRITERES}
    assert lus == {"zéro": [None, "zéro", "zéro", "zéro"], "repère": [None, None, "repère", "repère"], "plage": [None, None, "plage", "plage"]}
    assert outil.premier_manque(SimpleNamespace(executes=1, series={"i_CB": [0.01], "d_rho": [0.0]}), "zéro", 2) == outil.ARRET


def test_choc_absent_refuse(outil, monkeypatch):
    """Un ordonnanceur monté sur les tables de référence, choc perdu : rien n'est rendu."""
    vrai, reference = outil.rt.assemblage, outil.rt.tables(0.02)
    monkeypatch.setattr(outil.rt, "assemblage", SimpleNamespace(assembler=lambda parametres: vrai.assembler(reference)))
    with pytest.raises(outil.ControleNonTenu, match="au tour 1,"):
        outil.seuils(0.02, "theta_G", None, (12,), ("zéro",))


def test_temoin_sans_choc(outil, monkeypatch):
    """Aucun tour négatif sans choc, aux trois cibles ; un témoin qui manque un critère arrête l'outil."""
    for pi in outil.CIBLES:
        outil.exiger_le_temoin(pi, 120)
    monkeypatch.setitem(outil.CRITERES, "zéro", ("", lambda i, d_rho: i < 0.05))
    with pytest.raises(outil.ControleNonTenu, match="témoin"):
        outil.exiger_le_temoin(0.02, 12)


def test_cout_d_un_taux_negatif(outil):
    """Dépense ÷ 2 pendant un an à π* = 0 : durée, premier, dernier et creux relus sur la série."""
    choc = outil.COUTS[2][1]
    m, i = outil.cout(0.0, choc, 60), outil.rt.derouler(0.0, choc, 60).series["i_CB"]
    negatifs = [tour for tour, x in enumerate(i, 1) if x < 0]
    assert (m["premier"], m["dernier"], m["negatifs"]) == (negatifs[0], negatifs[-1], len(negatifs)) and len(negatifs) > 1
    assert i[m["creux"] - 1] == m["minimum"] == min(i) and [t for t, _, _ in m["capital"]] == [1, m["creux"], 60]


def test_capital_de_cloture_sur_le_pib_du_tour(outil):
    """Capital et investissement refaits du moteur seul, du premier au dernier de 24 tours ; le PIB nominal croît de 2 % par an."""
    resolu, vus = outil.c15.resoudre(outil.rt.CONFIGURATIONS[0.02], 1.0), []
    outil.rt.assemblage.derouler(resolu.etat, 24, outil.rt.assemblage.assembler(resolu.parametres),
                                 SimpleNamespace(relever=lambda e: vus.append(e) if type(e) is FinDePas else None))
    traj = outil.rt.derouler(0.02, None, 24, outil.Releve)
    for tour in (1, 13, 24):
        e, v, PIB = vus[tour - 1].etat, dict(vus[tour - 1].variables_du_pas), traj.au_tour("PIB", tour)
        assert traj.au_tour("capital", tour) == pytest.approx(e.K / (12 * PIB), rel=1e-14)
        assert traj.au_tour("I", tour) == pytest.approx(v["p"] * v["I_vol"] / PIB, rel=1e-12)
    assert traj.au_tour("PIB", 24) > 1.02 * traj.au_tour("PIB", 1)


def test_choc_temporaire_moins_couteux(outil):
    """À π* = 2 %, sur 24 tours, une rigueur de 12 tours seulement en admet une plus forte que la même tenue sans fin."""
    temporaire, permanente = (outil.seuils(0.02, "theta_G", fin, (24,), ("zéro",))[24, "zéro"] for fin in (12, None))
    assert temporaire == (384, "zéro") and permanente[0] < temporaire[0]

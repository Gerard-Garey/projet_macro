"""Relevé des tours, comparaison appariée et événements du taux (#155, #242, #223).

Contrat : ADR 0022, annotation du 31/12/2026, point 2 ; critères d'acceptation 1 à 5 et 8 du contenu
du rapport, écrits par `jeu` avant le code : des propriétés, non des valeurs à reproduire. Les
trajectoires passent par `nations.interface.partie`, qui porte le levier au journal.
"""

import dataclasses
import functools
import math

import pytest

from nations.assemblage import socle
from nations.etat.sauvegarde import charger, sauvegarder
from nations.interface import messages, partie
from nations.interface.journal import OrdreLu
from nations.leviers.journal import Journal, entrees_du_pas
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.noyau import catalogue as cat
from nations.observation import comparaison_appariee as ca
from nations.observation import evenements_du_taux as ev
from nations.observation.observateur import ObservateurNul
from nations.observation.releve_des_tours import ReleveDesTours

HAUSSE_D_UN_AN = ((1, 1.0), (13, 0.0))
HAUSSE_MAINTENUE = ((1, 1.0),)
PAR_QUARTS = ((1, 1.0), (13, 0.75), (19, 0.5), (25, 0.25), (31, 0.0))


def tables(phi=1.0, a_I=None):
    t = PARAMETRES_DE_REFERENCE
    t = dataclasses.replace(t, finances_publiques=varier(t.finances_publiques, phi=phi))
    if a_I is not None:
        t = dataclasses.replace(t, banque_centrale=varier(t.banque_centrale, a_I=a_I))
    return t


def ordres(programme):
    """Ordres (mois, écart en points)."""
    return tuple(OrdreLu(mois, points / 100.0) for mois, points in programme)


@functools.lru_cache(maxsize=None)
def tours(programme=(), phi=1.0):
    pays = partie.depart(tables(phi))
    return partie.derouler(pays, partie.saisir_les_ordres(ordres(programme), pays)[0])


@functools.lru_cache(maxsize=None)
def comparaison(programme=(), phi=1.0, a_I=None):
    return partie.jouer(ordres(programme), tables(phi, a_I)).comparaison


def faits(genre, programme, **reglages):
    return [f for f in comparaison(programme, **reglages).evenements if type(f) is genre]


# --------------------------------------------------------------------------
# Relevé
# --------------------------------------------------------------------------


def test_le_releve_ne_change_pas_la_trajectoire():
    pays = partie.depart()
    o = socle.assembler(pays.parametres)
    releve = ReleveDesTours(pays.etat)
    observe = socle.derouler(pays.etat, 30, o, releve)
    assert sauvegarder([observe]) == sauvegarder([socle.derouler(pays.etat, 30, o, ObservateurNul())])
    assert len(releve.tours()) == 30 and releve.tours()[-1].cloture == observe
    assert all(b.ouverture is a.cloture for a, b in zip(releve.tours(), releve.tours()[1:]))
    assert set(releve.tours()[0].flux) == {
        t.nom for ligne in cat.LIGNES if ligne.resultat for t in ligne.termes}


def test_reprise_au_mois_60():
    """Critère 8 : une reprise de sauvegarde, avec le même journal, rend les mois 61 à 120 à
    l'identique ; sans le journal, elle diffère."""
    pays = partie.depart()
    journal, _ = partie.saisir_les_ordres(ordres(HAUSSE_MAINTENUE), pays)
    o = socle.assembler(pays.parametres)

    def programme(j):
        return lambda t: entrees_du_pas(j, partie.PAYS, t, socle.ENTREES_DU_SOCLE)

    milieu = socle.derouler(pays.etat, 60, o, ObservateurNul(), programme(journal))
    repris, = charger(sauvegarder([milieu]))
    for j, identique in ((journal, True), (Journal(), False)):
        releve = ReleveDesTours(repris)
        socle.derouler(repris, 60, o, releve, programme(j))
        assert (releve.tours() == tours(HAUSSE_MAINTENUE)[60:]) is identique


# --------------------------------------------------------------------------
# Grandeurs
# --------------------------------------------------------------------------


def test_grandeurs_definies():
    for g in ca.GRANDEURS.values():
        assert g.nom and g.definition and g.unite and g.denominateur and g.fenetre
    assert set(ca.SUIVIES) | {"dette", "repartition", "cumul"} <= set(ca.GRANDEURS)


def test_sans_ordre_tous_les_ecarts_sont_nuls():
    """Critère 1 : exactement zéro, et aucun événement."""
    c = comparaison()
    assert c.evenements == () and c.sens == 0 and not c.reels_opposes
    for e in c.effets:
        assert set(e.valeurs) | set(e.cumuls or (0.0,)) | {e.reste} == {0.0}
        assert (e.visible, e.baisse, e.hausse) == (None, None, None)
    assert set(c.dette) == {0.0} and all(set(x) == {0.0} for x in c.repartition.values())
    assert all(x.ecart == 0.0 and x.taux == x.regle == x.sans for x in c.taux)
    assert all((x.cible, x.inflation, x.neutre, x.total) == (0.0,) * 4 for x in c.regles)


def test_un_ordre_a_un_effet():
    """Témoin du test précédent : le choc a lieu, et chaque grandeur bouge."""
    c = comparaison(HAUSSE_MAINTENUE)
    assert all(e.valeurs[0] != 0.0 for e in c.effets) and 0.0 not in c.dette
    assert all(x[0] != 0.0 for x in c.repartition.values())


@pytest.mark.parametrize("programme", [HAUSSE_D_UN_AN, ((1, 4.0), (13, -2.0))])
def test_regle_plus_ecart_egale_taux_et_ses_trois_parts(programme):
    """Critère 2 : à chaque mois, règle + écart = taux au bit ; les trois parts de l'écart de la règle
    somment à cet écart, à 10⁻¹² près."""
    pays = partie.depart()
    regle = functools.partial(socle.prescription_du_tour, parametres=pays.parametres)
    avec, sans = tours(programme), tours()
    totaux = []
    for mois in range(1, ca.DUREE + 1):
        v = avec[mois - 1].variables
        assert v["i_regle"] + v["ecart_taux"] == v["i_CB"]
        x = ca.ligne_de_regle(avec, sans, mois, regle)
        assert math.fsum((x.cible, x.inflation, x.neutre)) == pytest.approx(x.total, abs=1e-12)
        totaux.append(abs(x.total))
    assert max(totaux) > 0.1


def test_parts_de_la_regle_sous_une_autre_cible():
    """Les trois parts, cible comprise, égalent leurs formes fermées ; la cible ne bougeant pas dans
    cette version, un état composé les éprouve."""
    pays = partie.depart()
    regle = functools.partial(socle.prescription_du_tour, parametres=pays.parametres)
    x0 = tours()[0]
    e0, a = x0.ouverture, pays.parametres.banque_centrale.a_pi
    prix = (e0.registre_prix[0] * 1.03, *e0.registre_prix[1:])
    e = dataclasses.replace(e0, pi_etoile=0.05, r_hat_etoile=0.004, registre_prix=prix)
    x = dataclasses.replace(x0, ouverture=e, variables={"i_regle": regle(e)})
    lu = ca.ligne_de_regle([x], [x0], 1, regle)
    glissement, glissement0 = (z.registre_prix[0] / z.registre_prix[-1] - 1.0 for z in (e, e0))
    assert lu.cible == pytest.approx(100 * (1 + e0.r_hat_etoile - a) * (0.05 - e0.pi_etoile), abs=1e-12)
    assert lu.inflation == pytest.approx(100 * a * (glissement - glissement0), abs=1e-12)
    assert lu.neutre == pytest.approx(100 * 1.05 * (0.004 - e0.r_hat_etoile), abs=1e-12)


def test_taux_reels_et_part_au_prix_du_mois():
    """Définitions relues hors de l'outil, à un mois où l'inflation anticipée a quitté la cible ; prix
    des biens distinct de l'indice, pour que leur échange se voie."""
    x = tours(HAUSSE_D_UN_AN)[12]
    lu, v = ca.ligne_de_taux(tours(HAUSSE_D_UN_AN), tours(), 13), x.variables
    assert x.ouverture.pi_e != x.ouverture.pi_etoile
    assert lu.reel_des_depenses == 100.0 * (v["i_CB"] - x.ouverture.pi_etoile)
    assert lu.reel_constate == 100.0 * (v["i_CB"] - (v["P"] / x.ouverture.registre_prix[11] - 1.0))

    def au_prix(tour, p, flux):
        return dataclasses.replace(tour, variables={"p": p, "P": 1.0}, flux={**tour.flux, **flux})

    avec, sans = au_prix(x, 4.0, {"WB": 10.0}), au_prix(x, 2.0, {"WB": 3.0})
    attendu = 100.0 * (10.0 / 4.0 - 3.0 / 2.0) / (ca.pib(sans) / 2.0)
    assert ca.repartition([avec], [sans], "menages_salaires", 1) == pytest.approx(attendu, rel=1e-12)


@pytest.mark.parametrize("programme", [HAUSSE_D_UN_AN, HAUSSE_MAINTENUE, ((5, -2.0), (40, 3.0))])
def test_la_repartition_boucle(programme):
    """Critère 3 : les quatre secteurs somment au total, à 10⁻¹² du PIB près ; un profit avant
    dividendes est le profit gardé plus les dividendes, et les sources des ménages leur revenu."""
    r = comparaison(programme).repartition
    for k in range(len(ca.TOURS_LUS)):
        assert math.fsum(r[s][k] for s in ca.SECTEURS) == pytest.approx(r["total"][k], abs=1e-10)
        dividendes = r["entreprises_avant_dividendes"][k] - r["entreprises"][k] \
            + r["banque_avant_dividendes"][k] - r["banque"][k]
        assert dividendes == pytest.approx(r["menages_dividendes"][k], abs=1e-10)
        # Transferts nuls dans cette version : les quatre sources font le revenu.
        assert math.fsum(r[f"menages_{s}"][k] for s in ("salaires", "interets", "dividendes", "impot")
                         ) == pytest.approx(r["menages"][k], abs=1e-10)


def test_les_postes_suivent_la_matrice_des_flux():
    """Le solde d'un secteur porte tous les termes de résultat de sa colonne au catalogue, avec leur
    signe ; la dépense des ménages et celle de l'État, emplois et non revenus, en sont exclues."""
    colonnes = {"menages": "menages", "entreprises": "entreprises_courant", "banque": "banque",
                "etat": "etat"}
    assert set(colonnes.values()) <= set(cat.COLONNES)
    emplois = {("menages", "C"), ("etat", "G")}
    for secteur, colonne in colonnes.items():
        attendu = {}
        for terme in (t for ligne in cat.LIGNES if ligne.resultat for t in ligne.termes):
            if (secteur, terme.nom) in emplois:
                continue
            if terme.colonne_plus == colonne:
                attendu[terme.nom] = 1.0
            if terme.colonne_moins == colonne:
                attendu[terme.nom] = -1.0
        assert dict(ca.POSTES[secteur]) == attendu, secteur


def test_concordance_avec_l_essai_du_critere_15(charger_outil):
    """Critère 4 : hausse d'un an, mêmes nombres qu'`outils/critere_15.py` (CIBLE 2, φ = 1, choc
    (A))."""
    outil = charger_outil("critere_15")
    paire = outil.paire(outil.CIBLE_2, 1.0, outil.A)
    effets = {e.nom: e for e in comparaison(HAUSSE_D_UN_AN).effets}
    assert effets["production"].cumuls[0] == pytest.approx(paire.cumul("y", 12), rel=1e-12)
    for nom, serie in (("production", "y"), ("inflation", "glissement")):
        x = paire.ecarts(serie, ca.DUREE)
        lu = effets[nom].baisse
        assert lu.valeur == pytest.approx(min(x), rel=1e-12) and lu.mois == x.index(min(x)) + 1
    dette = comparaison(HAUSSE_D_UN_AN).dette
    assert dette == pytest.approx([paire.part_du_pib("B", n) for n in ca.TOURS_LUS], rel=1e-10)


def test_extremes_et_mois_visible():
    x = (0.0, -0.05, 0.1, -0.2, -0.2, 0.004)
    assert ca.premier_mois_visible(x) == 3
    assert ca.premier_mois_visible(x[:2]) is None
    assert ca.plus_forte_baisse(x) == ca.Extreme(-0.2, 4)
    assert ca.plus_forte_hausse(x) == ca.Extreme(0.1, 3)
    assert ca.plus_forte_hausse((0.0, 0.004)) is None and ca.plus_forte_baisse((0.0, -0.004)) is None


def test_trajectoires_non_appariees_refusees():
    with pytest.raises(ValueError, match="non appariées"):
        ca.verifier_appariement(tours(), tours()[:-1])
    with pytest.raises(ValueError, match="états de départ différents"):
        ca.verifier_appariement(tours()[1:], tours()[:-1])
    with pytest.raises(ValueError, match="non appariées"):
        ca.verifier_appariement((), ())
    with pytest.raises(ValueError, match="moins de 12 tours"):
        ca.ratio_de_dette(tours(), 11)


def test_mois_affiches():
    """Mois 1, mois de lecture, prises d'effet, et mois du plus bas taux s'il est négatif."""
    assert [x.mois for x in comparaison(HAUSSE_D_UN_AN).taux] == [1, 12, 13, 24, 60, 120]
    # Un ordre qui répète l'écart en place ne prend pas effet.
    assert [x.mois for x in comparaison(((1, 1.0), (9, 1.0))).taux] == [1, 12, 24, 60, 120]
    c = comparaison(((1, 4.0), (13, -2.0)))
    negatif, = [f for f in c.evenements if type(f) is ev.TauxNegatif]
    assert negatif.mois_du_plus_bas in [x.mois for x in c.taux]
    assert [x.mois for x in c.regles] == [x.mois for x in c.taux]


def test_taux_reels_en_sens_contraires():
    assert comparaison(HAUSSE_D_UN_AN).reels_opposes
    assert not comparaison(HAUSSE_MAINTENUE).reels_opposes


@pytest.mark.parametrize("taux, prix, opposes", [
    (0.005, 1.01, True),  # +0,50 et environ −0,5
    (0.005, 1.0055, False),  # +0,50 et environ −0,06 : le second ne se verrait pas
    (0.0005, 1.01, False),  # +0,05 et environ −1,0 : le premier non plus
    (0.005, 1.001, False),  # même sens
])
def test_taux_reels_opposes_tous_deux_visibles(taux, prix, opposes):
    x0 = tours()[0]
    registre = x0.cloture.registre_prix
    x = dataclasses.replace(
        x0, variables={**x0.variables, "i_CB": x0.variables["i_CB"] + taux},
        cloture=dataclasses.replace(x0.cloture, registre_prix=(registre[0] * prix, *registre[1:])))
    assert ca.taux_reels_opposes([x], [x0], 1) is opposes


def test_la_dette_compte_les_titres_de_la_banque_centrale():
    """Nuls dans cette version : un état composé les fait voir."""
    serie = tours()[:12]
    achats = 0.5 * ca.pib(serie[-1])
    dernier = dataclasses.replace(serie[-1], cloture=dataclasses.replace(serie[-1].cloture, B_CB=achats))
    hausse = ca.ratio_de_dette((*serie[:-1], dernier), 12) - ca.ratio_de_dette(serie, 12)
    assert serie[-1].cloture.B_CB == 0.0
    assert hausse == pytest.approx(achats / math.fsum(map(ca.pib, serie)), rel=1e-9)


@pytest.mark.parametrize("programme, sens", [
    (HAUSSE_D_UN_AN, 1), (((1, -1.0),), -1), (((1, 1.0), (13, -2.0)), -1), (((1, 2.0), (13, -1.0)), 1),
    (((1, 1.0), (13, -1.0)), -1), (((1, 4.0), (13, -4.0)), -1), (((1, -1.0), (13, 1.0)), 1),
    (((1, 1.0), (13, -1.0), (20, 0.0)), 1), (((1, -1.0), (61, 1.0)), 1), (((5, 0.0),), 0), ((), 0)])
def test_sens_du_programme(programme, sens):
    """La plus grande amplitude ; à égalité, le sens tenu le plus longtemps, puis la hausse."""
    assert comparaison(programme).sens == sens


# --------------------------------------------------------------------------
# Événements (critère 5) : chacun déclenché et non déclenché
# --------------------------------------------------------------------------


def test_prise_d_effet():
    a, b = faits(ev.PriseDEffet, HAUSSE_D_UN_AN)
    sans, avec = tours(), tours(HAUSSE_D_UN_AN)
    assert (a.mois, a.ancien, a.nouveau, b.mois, b.ancien, b.nouveau) == (1, 0.0, 1.0, 13, 1.0, 0.0)
    assert a.taux_avant == a.regle == 100.0 * sans[0].variables["i_CB"]
    assert b.taux_avant == 100.0 * avec[11].variables["i_CB"] and b.taux == b.regle
    assert len(faits(ev.PriseDEffet, ((1, 1.0), (5, 1.0)))) == 1
    assert faits(ev.PriseDEffet, ((5, 0.0),)) == []


def test_debut_d_episode():
    assert faits(ev.DebutDEpisode, HAUSSE_D_UN_AN) == [ev.DebutDEpisode(1, True)]
    assert faits(ev.DebutDEpisode, ((3, -1.0), (9, -2.0))) == [ev.DebutDEpisode(3, False)]
    assert faits(ev.DebutDEpisode, ((3, 1.0), (9, -1.0), (20, 0.0), (30, -1.0))) == [
        ev.DebutDEpisode(3, True), ev.DebutDEpisode(9, False), ev.DebutDEpisode(30, False)]
    assert faits(ev.DebutDEpisode, ((5, 0.0),)) == []


def test_retrait_rapide():
    """Annoncé au retrait d'un coup et par quarts tous les mois, une fois par épisode ; jamais au
    retrait par quarts tous les six mois, retour final compris."""
    assert faits(ev.RetraitRapide, HAUSSE_D_UN_AN) == [ev.RetraitRapide(13, True, True)]
    chaque_mois = ((1, 1.0), (13, 0.75), (14, 0.5), (15, 0.25), (16, 0.0))
    assert [f.mois for f in faits(ev.RetraitRapide, chaque_mois)] == [14]
    assert faits(ev.RetraitRapide, PAR_QUARTS) == []
    assert faits(ev.RetraitRapide, tuple((m, -x) for m, x in PAR_QUARTS)) == []
    # Tous les cinq mois : deux retraits dans la fenêtre de six.
    cinq = ((1, 1.0), (13, 0.75), (18, 0.5), (23, 0.25), (28, 0.0))
    assert [f.mois for f in faits(ev.RetraitRapide, cinq)] == [18]
    assert faits(ev.RetraitRapide, HAUSSE_MAINTENUE) == []
    # Baisse : règle passée au-dessus du départ. Retrait immédiat : règle encore au départ.
    assert faits(ev.RetraitRapide, ((1, -1.0), (13, 0.0))) == [ev.RetraitRapide(13, False, True)]
    assert faits(ev.RetraitRapide, ((1, 1.0), (2, 0.0))) == [ev.RetraitRapide(2, True, False)]
    # Deux épisodes, deux annonces ; un changement de signe retire tout l'écart.
    deux = ((1, 1.0), (13, 0.0), (30, 1.0), (42, -1.0))
    assert [(f.mois, f.hausse) for f in faits(ev.RetraitRapide, deux)] == [(13, True), (42, True)]


@pytest.mark.parametrize("programme", [
    ((1, 4.0), (13, 3.0), (19, 2.0), (25, 1.0), (31, -1.0)),
    ((1, -2.0), (13, -1.5), (19, -1.0), (25, -0.5), (31, 0.5)),
    ((1, 1.5), (13, 1.12), (19, 0.75), (25, 0.37), (31, 0.0)),
    ((1, -1.5), (13, -1.12), (19, -0.75), (25, -0.37), (31, 0.0)),
    ((1, 0.5), (13, 0.38), (19, 0.25), (25, 0.12), (31, 0.0)),
    ((1, -0.5), (13, -0.38), (19, -0.25), (25, -0.12), (31, 0.0))])
def test_quarts_sans_avertissement(programme):
    """Quarts tous les six mois, arrondis au cran de saisie ou finis par un changement de signe."""
    assert len(faits(ev.PriseDEffet, programme)) == 5
    assert faits(ev.RetraitRapide, programme) == []


def test_quarts_arrondis_a_tout_niveau():
    """Les 400 niveaux de 0,01 à 4 points, à la hausse et à la baisse, quarts arrondis au plus proche,
    vers le bas et vers le haut : aucun avertissement. La tolérance s'arrête là : un premier retrait
    d'un quart plus un cran passe, d'un quart plus deux crans avertit."""
    modele = tours()[0]

    def retraits(crans):
        niveaux = [crans[0]] * 12 + [n for n in crans[1:] for _ in range(6)]
        return [f.mois for f in ev._changements([dataclasses.replace(modele, variables={
            "ecart_taux": n / 1e4, "i_regle": 0.03, "i_CB": 0.03 + n / 1e4}) for n in niveaux])
            if type(f) is ev.RetraitRapide]

    for sommet in range(1, 401):
        for signe in (1, -1):
            for arrondi in (round, math.floor, math.ceil):
                quarts = [signe * arrondi(sommet * k / 4) for k in range(4, -1, -1)]
                assert retraits(quarts) == [], quarts
    assert retraits([100, 74, 49, 24, 0]) == [] and retraits([100, 73, 49, 24, 0]) == [13]


def test_rappel():
    """Tous les douze mois d'un même écart ; un ordre qui le répète ne remet pas la durée à zéro, un
    ordre qui le change, si."""
    lus = faits(ev.Rappel, HAUSSE_MAINTENUE)
    assert [(f.mois, f.duree, f.premier) for f in lus] == [
        (n, n, n == 12) for n in range(12, 121, 12)]
    avec, sans = tours(HAUSSE_MAINTENUE), tours()
    assert lus[1].effet == pytest.approx(
        100.0 * (avec[23].variables["i_CB"] - sans[23].variables["i_CB"]), abs=1e-12)
    assert {f.taux_de_depart for f in lus} == {100.0 * sans[0].variables["i_CB"]}
    assert faits(ev.Rappel, ((1, 1.0), (7, 1.0))) == lus
    change = faits(ev.Rappel, ((1, 1.0), (7, 2.0), (30, 0.0)))
    assert [(f.mois, f.duree, f.premier) for f in change] == [(18, 12, True)]
    assert faits(ev.Rappel, ((1, 1.0), (12, 0.0))) == [] and faits(ev.Rappel, ()) == []
    # Second épisode : le taux de départ est celui du dernier mois sans écart.
    second, = faits(ev.Rappel, ((1, 1.0), (7, 0.0), (20, 1.0), (32, 0.0)))
    assert second.taux_de_depart == 100.0 * tours(((1, 1.0), (7, 0.0), (20, 1.0), (32, 0.0)))[18
        ].variables["i_CB"]


def test_changement_de_signe():
    """D'un signe à l'autre sans mois à la règle : le retrait est dit avant le début du nouvel épisode,
    et le taux de départ reste celui d'avant toute décision."""
    c = comparaison(((1, 1.0), (13, -1.0)))
    assert [type(f) for f in c.evenements if f.mois == 13] == [
        ev.PriseDEffet, ev.RetraitRapide, ev.DebutDEpisode]
    depart = 100.0 * tours()[0].variables["i_CB"]
    assert {f.taux_de_depart for f in faits(ev.Rappel, ((1, 4.0), (13, -2.0)))} == {depart}
    # Au retrait de la baisse, la règle se compare à ce même départ, non au taux du mois 12 : ici elle
    # est entre les deux.
    programme = ((1, 1.0), (13, -1.0), (21, 0.0))
    regle, avant = (100.0 * tours(programme)[k].variables[v] for k, v in ((20, "i_regle"), (11, "i_CB")))
    assert depart < regle < avant
    assert faits(ev.RetraitRapide, programme)[-1] == ev.RetraitRapide(21, False, True)


def test_taux_negatif():
    programme = ((1, 4.0), (13, -2.0))
    f, = faits(ev.TauxNegatif, programme)
    taux = [100.0 * x.variables["i_CB"] for x in tours(programme)]
    assert f.mois == next(n for n, i in enumerate(taux, 1) if i < 0.0)
    assert all(i < 0.0 for i in taux[f.mois - 1:f.dernier]) and taux[f.dernier] >= 0.0
    assert f.plus_bas == min(taux) == taux[f.mois_du_plus_bas - 1]
    assert faits(ev.TauxNegatif, HAUSSE_D_UN_AN) == []


def test_periodes_de_taux_negatif_separees():
    def tour(i):
        return dataclasses.replace(tours()[0], variables={"i_CB": i})

    serie = [tour(i) for i in (0.01, -0.01, -0.02, 0.0, -1e-13, -0.005)]
    assert ev.periodes_de_taux_negatif(serie) == (
        ev.TauxNegatif(2, 3, -2.0, 3, True), ev.TauxNegatif(6, 6, -0.5, 6, False))


def test_taux_des_depots_negatif():
    """P747 : le taux appliqué, celui qui fixe le signe des intérêts exécutés au tour, non celui que le
    tour décide pour le suivant."""
    for programme, mois in ((((1, -3.0),), 2), (((1, 1.0), (13, -3.0)), 14)):
        f, = faits(ev.TauxDesDepotsNegatif, programme)
        serie = tours(programme)
        assert f.mois == mois
        assert [n for n, x in enumerate(serie, 1) if x.flux["iD_DH"] < 0.0] == [
            *range(f.mois, f.dernier + 1)]
        taux = [100.0 * x.ouverture.i_D for x in serie]
        assert f.plus_bas == min(taux) == taux[f.mois_du_plus_bas - 1]
    # Même mois : le taux directeur d'abord.
    ensemble = [type(f) for f in comparaison(((1, -2.5), (2, -4.0))).evenements if f.mois == 2]
    assert ensemble == [ev.PriseDEffet, ev.TauxNegatif, ev.TauxDesDepotsNegatif]
    assert faits(ev.TauxDesDepotsNegatif, HAUSSE_D_UN_AN) == faits(ev.TauxDesDepotsNegatif, ()) == []


def test_periodes_de_taux_des_depots_negatif_separees():
    """Taux exactement nul, ou négatif par le seul arrondi, exclu ; plus bas répété, daté de son premier
    mois ; suite qui touche le dernier mois."""
    def tour(i):
        return dataclasses.replace(tours()[0], variables={"i_CB": 0.01}, ouverture=dataclasses.replace(
            tours()[0].ouverture, i_D=i))

    serie = [tour(i) for i in (0.01, -0.01, -0.02, -0.02, 0.0, -1e-13, -0.005, 0.01, -0.03, -0.01)]
    assert ev.periodes_de_taux_des_depots_negatif(serie) == (
        ev.TauxDesDepotsNegatif(2, 4, -2.0, 3, True), ev.TauxDesDepotsNegatif(7, 7, -0.5, 7, False),
        ev.TauxDesDepotsNegatif(9, 10, -3.0, 9, False))
    assert ev.periodes_de_taux_des_depots_negatif([tour(0.0)] * 3) == ()
    assert ev.periodes_de_taux_negatif(serie) == ()


def test_premiere_suite_comptee_par_taux():
    """Chaque taux a sa première suite, même si l'autre a déjà paru : dépôts aux mois 3 et 24, taux
    directeur aux mois 2 et 24."""
    lus = [(type(f), f.mois, f.premiere) for f in comparaison(((2, -10.0),)).evenements
           if type(f) in (ev.TauxNegatif, ev.TauxDesDepotsNegatif)]
    assert lus == [(ev.TauxNegatif, 2, True), (ev.TauxDesDepotsNegatif, 3, True),
                   (ev.TauxNegatif, 24, False), (ev.TauxDesDepotsNegatif, 24, False)]


def test_plein_emploi():
    """Deux programmes où le chômage tombe à zéro ; aucun dans les exemples, ni sans décision."""
    assert faits(ev.PleinEmploi, ((1, 4.0), (13, -4.0))) == [ev.PleinEmploi(17, 24)]
    assert faits(ev.PleinEmploi, ((1, 4.0), (61, 0.0))) == [ev.PleinEmploi(66, 69)]
    for programme in (HAUSSE_D_UN_AN, HAUSSE_MAINTENUE, ()):
        assert faits(ev.PleinEmploi, programme) == []


def test_periodes_de_plein_emploi_separees():
    """Chômage exactement nul : un chômage infime n'en est pas."""
    def tour(U):
        return dataclasses.replace(tours()[0], cloture=dataclasses.replace(tours()[0].cloture, U=U))

    serie = [tour(U) for U in (0.0, 0.05, 0.0, 0.0, 1e-15, 0.0)]
    assert ev.periodes_de_plein_emploi(serie) == (
        ev.PleinEmploi(1, 1), ev.PleinEmploi(3, 4), ev.PleinEmploi(6, 6))


def test_fin_et_effacement():
    """Fin : écart en place au dernier mois. Effacement : de plus, φ = 1 exactement (P719)."""
    assert faits(ev.FinAvecEcart, HAUSSE_MAINTENUE) == [ev.FinAvecEcart(120, 1.0)]
    f, = faits(ev.Effacement, HAUSSE_MAINTENUE)
    assert f.hausse and 0.0 < f.effet < 1.0
    baisse, = faits(ev.Effacement, ((1, -1.0),))
    assert not baisse.hausse and 0.0 < baisse.effet < 1.0
    assert faits(ev.FinAvecEcart, HAUSSE_D_UN_AN) == faits(ev.Effacement, HAUSSE_D_UN_AN) == []
    assert len(faits(ev.FinAvecEcart, HAUSSE_MAINTENUE, phi=0.0)) == 1
    assert faits(ev.Effacement, HAUSSE_MAINTENUE, phi=0.0) == []


def test_effacement_sans_compensation():
    """La phrase « ne relève plus que » n'a pas de sens si la règle n'a rien compensé encore, ou si le
    taux est passé de l'autre côté du témoin."""
    recent, = faits(ev.Effacement, ((120, 1.0),))
    assert recent.effet is None
    programme = ((1, 4.0), (116, 1.0))
    retourne, = faits(ev.Effacement, programme)
    assert tours(programme)[-1].variables["i_CB"] < tours()[-1].variables["i_CB"]
    assert retourne.effet is None


def test_prix_par_point_suit_les_tables():
    """Critère 7 : l'écart final des prix par point est calculé, et vérifié au moteur : l'écart
    maintenu 1 200 mois déplace les prix d'autant, à un dixième près."""
    un, = faits(ev.Effacement, HAUSSE_MAINTENUE)
    deux, = faits(ev.Effacement, HAUSSE_MAINTENUE, a_I=0.5)
    assert deux.prix_par_point == pytest.approx(un.prix_par_point / 2.0, rel=1e-12)
    pays = partie.depart()
    journal, _ = partie.saisir_les_ordres(ordres(HAUSSE_MAINTENUE), pays)
    avec, sans = (partie.derouler(pays, j, 1200)[-1].variables["P"] for j in (journal, Journal()))
    assert -100.0 * math.log(avec / sans) == pytest.approx(un.prix_par_point, rel=0.1)


ECARTS_DU_RETRAIT = (4.0, 1.0, 0.25, -0.25, -1.0, -3.0)
PARTS_DU_TEXTE = {"un tiers ou plus": 1.0 / 3.0, "un quart ou plus": 1.0 / 4.0}


@functools.lru_cache(maxsize=None)
def plus_petite_part_effacee(points):
    """(part, mois du retrait) : part du plus grand écart de prix effacée douze mois après un retrait total, la plus petite aux mois
    2 à 120 essayés. Dénominateur : le plus grand écart atteint jusque-là, souvent après le retrait, non l'écart au mois du retrait."""
    pays = partie.depart()
    sans = partie.derouler(pays, Journal(), 132)
    parts = []
    for retrait in (2, 7, 13, 25, 61, 120):
        journal, _ = partie.saisir_les_ordres(ordres(((1, points), (retrait, 0.0))), pays)
        x = ca.ecarts(partie.derouler(pays, journal, retrait + 12), sans[:retrait + 12], "prix")
        parts.append((1.0 - x[-1] / max(x, key=abs), retrait))
    return min(parts)


def part_dite(texte):
    """(mention, seuil) lus dans le message ; une seule mention attendue."""
    mention, = (x for x in PARTS_DU_TEXTE if f"Un an après, {x} du plus grand effet sur les prix est effacé." in texte)
    return mention, PARTS_DU_TEXTE[mention]


@pytest.mark.parametrize("points", ECARTS_DU_RETRAIT)
def test_un_retrait_d_un_coup_rend_la_part_dite_de_l_effet_sur_les_prix(points):
    """« Un an après, un quart ou plus du plus grand effet sur les prix est effacé », à rejouer après tout réglage qui change l'effet du
    taux (P740) ; le seuil est lu dans le message. Mutation : « un tiers ou plus » remis dans le message, faux à +4, −0,25, −1 et −3
    points depuis le rappel de dette (#338)."""
    _, seuil = part_dite(messages.evenement(ev.RetraitRapide(13, points > 0, False)))
    assert plus_petite_part_effacee(points)[0] >= seuil, plus_petite_part_effacee(points)


def test_le_message_de_retrait_suit_la_regle_de_p762():
    """Règle arrêtée avant l'essai (`docs/blocs/fermeture_budgetaire.md`, § 11.3), dans les deux sens : m ≥ 1/3, « un tiers ou plus » ;
    1/4 ≤ m < 1/3, « un quart ou plus » ; au-dessous, une autre phrase. Même mention pour une hausse et pour une baisse."""
    m = min(plus_petite_part_effacee(x)[0] for x in ECARTS_DU_RETRAIT)
    attendue = next(mention for mention, seuil in PARTS_DU_TEXTE.items() if m >= seuil)
    assert {part_dite(messages.evenement(ev.RetraitRapide(13, hausse, False)))[0] for hausse in (True, False)} == {attendue}, m


def test_les_mots_fixes_des_messages_restent_vrais():
    """« un an environ » : effet extrême sur l'inflation entre les mois 10 et 16. « Si la hausse est
    restée à ce niveau six mois ou plus, en retirer un quart tous les six mois affaiblit ce rebond »
    (baisse : « cette chute ») : par quarts, moins que d'un coup, après six et douze mois, et après une
    hausse portée de 0,25 à 1 point six mois avant le retrait."""
    def inflation(programme):
        return next(e for e in comparaison(programme).effets if e.nom == "inflation")

    hausse, baisse = inflation(HAUSSE_D_UN_AN), inflation(((1, -1.0), (13, 0.0)))
    assert 10 <= hausse.baisse.mois <= 16 and 10 <= baisse.hausse.mois <= 16
    for debut, retrait in ((((1, 1.0),), 7), (((1, 1.0),), 13), (((1, 0.25), (19, 1.0)), 25)):
        d_un_coup = (*debut, (retrait, 0.0))
        par_quarts = (*debut, *((retrait + 6 * k, 0.75 - 0.25 * k) for k in range(4)))
        assert 0.0 < inflation(par_quarts).hausse.valeur < inflation(d_un_coup).hausse.valeur, retrait
        par_quarts, d_un_coup = (tuple((m, -x) for m, x in p) for p in (par_quarts, d_un_coup))
        assert 0.0 > inflation(par_quarts).baisse.valeur > inflation(d_un_coup).baisse.valeur, retrait

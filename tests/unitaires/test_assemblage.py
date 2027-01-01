"""Couche `nations.assemblage` : blocs, entrées du tour, prescription, boucle des pas (#323, #56).

Contrat : ADR 0022, section A, critère C3 (point 25) et levier de taux (points 1, 7 et 14),
écrits avant le code. Le graphe d'imports de la couche (C4) est jugé avec celui des autres
couches, dans `test_observation.py` ; l'identité des trajectoires avec celles du
banc de tests, par les empreintes des bancs (C1).
"""

import dataclasses
import inspect
import math
import shutil
from pathlib import Path

import pytest

from nations.assemblage import socle
from nations.blocs.banque_centrale import BanqueCentrale, resultat, taux_neutre_suivant
from nations.etat.sauvegarde import charger, sauvegarder
from nations.leviers.catalogue import CATALOGUE
from nations.leviers.journal import Journal, Ordre, entrees_du_pas
from nations.moteur import diagnostics as diagnostics_du_moteur
from nations.moteur import ordonnanceur as ordo
from nations.moteur import registre
from nations.moteur.contrat_bloc import Lecture
from nations.moteur.conversions import TauxDeFlux, par_pas
from nations.moteur.ordonnanceur import DeclarationDesEntrees, EntreesDuTour, RefusDuMoteur
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES, RADICAUX_DES_BLOCS
from nations.noyau import diagnostics as diagnostics_du_noyau
from nations.noyau import identites
from nations.observation.observateur import FinDePas, ObservateurNul
from nations.scenarios import initial

BLOCS = Path(__file__).resolve().parents[2] / "src" / "nations" / "blocs"
NB_PAS = 6


class Releve:
    """Variables du pas et état de chaque fin de pas."""

    def __init__(self):
        self.pas, self.etats = [], []

    def relever(self, evenement):
        if type(evenement) is FinDePas:
            self.pas.append((evenement.t, dict(evenement.variables_du_pas)))
            self.etats.append(evenement.etat)


def resolu_a(cible):
    """État initial résolu, tables de référence à la cible d'inflation `cible`."""
    tables = dataclasses.replace(PARAMETRES_DE_REFERENCE, banque_centrale=varier(
        PARAMETRES_DE_REFERENCE.banque_centrale, pi_etoile=cible))
    return initial.etat_initial(tables, initial.NORMALISATION_DE_REFERENCE, identifiant="A",
                                graine=20261230)


@pytest.fixture(scope="module")
def resolu():
    return resolu_a(0.02)


# --------------------------------------------------------------------------
# C3 : liste des blocs
# --------------------------------------------------------------------------


def ecarts_de_la_liste(blocs, dossier):
    """Écarts entre `blocs` et les modules de `dossier` : un bloc par module, de classe définie
    dans ce module, dans l'ordre des radicaux."""
    modules = {p.stem for p in dossier.glob("*.py")} - {"__init__"}
    radicaux = [b.declaration.radical for b in blocs]
    ecarts = [f"module sans bloc : {m}" for m in sorted(modules - set(radicaux))]
    ecarts += [f"bloc sans module : {r}" for r in sorted(set(radicaux) - modules)]
    ecarts += [f"{b.declaration.radical} : classe définie dans {type(b).__module__}" for b in blocs
               if type(b).__module__ != f"nations.blocs.{b.declaration.radical}"]
    if radicaux != list(RADICAUX_DES_BLOCS):
        ecarts.append(f"ordre : {radicaux}")
    return ecarts


def test_un_bloc_par_module_dans_l_ordre_des_radicaux():
    assert ecarts_de_la_liste(socle.blocs_du_socle_complet(), BLOCS) == []


def test_la_liste_des_blocs_sait_echouer(tmp_path):
    """Un module de plus, un module de moins, deux blocs permutés, un bloc omis, un bloc en double,
    une classe dérivée hors de son module : chacun est relevé."""
    blocs = socle.blocs_du_socle_complet()
    dossier = tmp_path / "blocs"
    shutil.copytree(BLOCS, dossier, ignore=shutil.ignore_patterns("__pycache__"))
    assert ecarts_de_la_liste(blocs, dossier) == []
    (dossier / "change.py").touch()
    assert ecarts_de_la_liste(blocs, dossier) == ["module sans bloc : change"]
    (dossier / "change.py").unlink()
    (dossier / "prix.py").unlink()
    assert ecarts_de_la_liste(blocs, dossier) == ["bloc sans module : prix"]
    assert ecarts_de_la_liste((blocs[1], blocs[0], *blocs[2:]), BLOCS)
    assert ecarts_de_la_liste(blocs[:-1], BLOCS)
    assert ecarts_de_la_liste((*blocs, blocs[-1]), BLOCS)
    derive = type("ProductionDerivee", (type(blocs[0]),), {"__slots__": ()})()
    assert ecarts_de_la_liste((derive, *blocs[1:]), BLOCS) == [
        f"production : classe définie dans {__name__}"]


# --------------------------------------------------------------------------
# Entrées du tour, levier déclaré et lu ; aucun argument de variante (point 6)
# --------------------------------------------------------------------------


def ecarts_des_leviers(blocs, declaration):
    """Écarts entre les leviers déclarés, le catalogue et les lectures des blocs : tout levier ouvert
    est déclaré, et déclaré lu en phase 1 par le seul bloc que le catalogue nomme. `assembler` ne le
    contrôle pas : il accepte un levier que personne ne lit. Seules les déclarations sont jugées ; la
    lecture effective l'est par `test_l_ecart_agit_a_son_tour_et_ne_touche_pas_la_regle`."""
    ecarts = [f"ouvert, non déclaré : {n}" for n in sorted(set(CATALOGUE) - set(declaration.leviers))]
    ecarts += [f"déclaré, hors du catalogue : {n}" for n in declaration.leviers if n not in CATALOGUE]
    for nom in declaration.leviers:
        lecteurs = [b.declaration.radical for b in blocs
                    if any(Lecture("1", nom) in s.lit for s in b.declaration.sieges)]
        if nom in CATALOGUE and lecteurs != [CATALOGUE[nom].bloc]:
            ecarts.append(f"{nom} : lu par {lecteurs}, attendu {CATALOGUE[nom].bloc}")
    return ecarts


def banque_centrale_sourde():
    """Bloc 8 réel qui ne déclare plus la lecture de l'écart, et pose i_CB = i^règle."""
    declaration = dataclasses.replace(BanqueCentrale.declaration, sieges=tuple(
        dataclasses.replace(s, lit=tuple(x for x in s.lit if x.nom != "ecart_taux"))
        for s in BanqueCentrale.declaration.sieges))

    class Sourde:
        def __init__(self, vue):
            self._vue = vue

        def __getattr__(self, nom):
            return getattr(self._vue, nom)

        def lire(self, nom):
            return 0.0 if nom == "ecart_taux" else self._vue.lire(nom)

    return type("BanqueCentraleSourde", (BanqueCentrale,), {
        "__slots__": (), "declaration": declaration,
        "phase_1": lambda self, vue: BanqueCentrale.phase_1(self, Sourde(vue))})()


def test_levier_declare_et_lu():
    assert socle.ENTREES_DU_SOCLE == DeclarationDesEntrees(("varsigma_L", "varsigma_B"),
                                                           ("ecart_taux",))
    assert ecarts_des_leviers(socle.blocs_du_socle_complet(), socle.ENTREES_DU_SOCLE) == []


def test_le_controle_des_leviers_sait_echouer(resolu):
    """Un bloc 8 qui ignore l'écart est accepté par l'assemblage et par le pas, et relevé ici ; de même
    un levier non déclaré, ou déclaré hors du catalogue."""
    blocs = tuple(banque_centrale_sourde() if b.declaration.radical == "banque_centrale" else b
                  for b in socle.blocs_du_socle_complet())
    o = ordo.assembler(PHASES, blocs, resolu.parametres, socle.ENTREES_DU_SOCLE)
    releve = Releve()
    ordo.executer_pas(resolu.etat, socle.entrees_du_tour(ecart_taux=0.01), o, releve)
    variables = releve.pas[0][1]
    assert variables["ecart_taux"] == 0.01 and variables["i_CB"] == variables["i_regle"]
    assert ecarts_des_leviers(blocs, socle.ENTREES_DU_SOCLE) == [
        "ecart_taux : lu par [], attendu banque_centrale"]
    assert ecarts_des_leviers(socle.blocs_du_socle_complet(), DeclarationDesEntrees((), ())) == [
        "ouvert, non déclaré : ecart_taux"]
    assert ecarts_des_leviers(socle.blocs_du_socle_complet(), DeclarationDesEntrees(
        (), ("ecart_taux", "theta_G"))) == ["déclaré, hors du catalogue : theta_G"]


def test_entrees_du_tour():
    assert socle.entrees_du_tour() == socle.ENTREES_SANS_SCENARIO == EntreesDuTour(
        (("varsigma_L", 0.0), ("varsigma_B", 0.0)), (("ecart_taux", 0.0),))
    # Neutre 0,0, non −0,0 : la valeur donnée est celle du journal vide.
    assert math.copysign(1.0, socle.ENTREES_SANS_SCENARIO.leviers[0][1]) == 1.0
    assert socle.ENTREES_SANS_SCENARIO == entrees_du_pas(Journal(), "A", 0, socle.ENTREES_DU_SOCLE)
    # Un entier est converti : le moteur n'admet que des `float`.
    entrees = socle.entrees_du_tour(varsigma_L=1, varsigma_B=0.25, ecart_taux=0)
    assert entrees == EntreesDuTour((("varsigma_L", 1.0), ("varsigma_B", 0.25)),
                                    (("ecart_taux", 0.0),))
    assert all(type(valeur) is float for _, valeur in entrees.scenario + entrees.leviers)


def test_aucun_argument_de_variante():
    """Points 3 et 6 : ni substitution de bloc, ni option d'assemblage."""
    assert list(inspect.signature(socle.blocs_du_socle_complet).parameters) == []
    assert list(inspect.signature(socle.assembler).parameters) == ["parametres"]
    assert list(inspect.signature(socle.prescription_du_tour).parameters) == ["etat", "parametres"]
    assert list(inspect.signature(socle.derouler).parameters) == [
        "etat", "nb_pas", "ordonnanceur", "observateur", "programme"]


# --------------------------------------------------------------------------
# Levier de taux : prescription lue avant le pas, écart appliqué au bon tour (points 1, 7, 14)
# --------------------------------------------------------------------------

ECART = 0.01
# Écart de −1 point aux pas 2 à 4, règle ensuite.
BAISSE = Journal((Ordre(2, "A", "ecart_taux", -ECART), Ordre(5, "A", "ecart_taux", 0.0)))


def programme_du(journal):
    return lambda t: entrees_du_pas(journal, "A", t, socle.ENTREES_DU_SOCLE)


@pytest.mark.parametrize("cible", [0.0, 0.02, 0.10])
def test_prescription_lue_avant_le_pas_egale_a_celle_du_pas(cible):
    """Au bit, aux trois cibles et à chaque pas, avant, pendant et après une baisse ; l'état
    d'ouverture est inchangé, et la valeur bouge d'un pas à l'autre (le test n'est pas vide)."""
    r = resolu_a(cible)
    o, etat, lues, executees = socle.assembler(r.parametres), r.etat, [], []
    for t in range(30):
        avant = sauvegarder([etat])
        lues.append(socle.prescription_du_tour(etat, o.parametres))
        assert sauvegarder([etat]) == avant
        releve = Releve()
        etat = ordo.executer_pas(etat, programme_du(BAISSE)(t), o, releve)
        executees.append(releve.pas[0][1]["i_regle"])
    assert [x.hex() for x in lues] == [x.hex() for x in executees]
    assert len(set(lues)) > 10


def test_l_ecart_agit_a_son_tour_et_ne_touche_pas_la_regle(resolu):
    """i_CB = i^règle + écart à chaque pas. Avant l'ordre, rien ne diffère du témoin. Au pas de
    l'ordre, i_CB baisse d'un point, et ni la prescription, ni l'action intégrale (r̂*), ni
    l'anticipation, ni la cible ne bougent. Ordre levé, i_CB est de nouveau la prescription."""
    o, choc, temoin = socle.assembler(resolu.parametres), Releve(), Releve()
    socle.derouler(resolu.etat, 7, o, choc, programme_du(BAISSE))
    socle.derouler(resolu.etat, 7, o, temoin)
    assert [v["ecart_taux"] for _, v in choc.pas] == [0.0, 0.0, -ECART, -ECART, -ECART, 0.0, 0.0]
    assert all(v["i_CB"] == v["i_regle"] + v["ecart_taux"] for _, v in choc.pas)
    assert choc.pas[:2] == temoin.pas[:2] and choc.etats[:2] == temoin.etats[:2]
    (_, a), (_, b) = choc.pas[2], temoin.pas[2]
    assert a["i_CB"] == b["i_CB"] - ECART
    for nom in ("i_regle", "r_hat_etoile_suivant", "pi_e_suivant", "pi_etoile_suivant"):
        assert a[nom] == b[nom], nom
    assert choc.etats[2] != temoin.etats[2]
    # À chaque pas, l'action intégrale est BC2 sur l'ouverture : elle ne porte pas l'écart.
    a_I = par_pas(resolu.parametres.banque_centrale.a_I)
    for ouverture, (t, v) in zip([resolu.etat, *choc.etats], choc.pas):
        assert v["r_hat_etoile_suivant"] == taux_neutre_suivant(
            ouverture.r_hat_etoile, registre.glissement(ouverture.registre_prix),
            ouverture.pi_etoile, a_I), t
        # Le résultat de la banque centrale suit le taux décidé, non la prescription (BC6).
        i = par_pas(TauxDeFlux(v["i_CB"]))
        assert v["Pi_CB"] == resultat(i, ouverture.B_CB, i, ouverture.L_CB, i, ouverture.Res), t


def test_les_arrets_d_un_pas_sont_reunis():
    """Annotation du 31/12/2026, point 4 : `ARRETS` couvre tout arrêt typé du moteur et du noyau."""
    assert diagnostics_du_moteur.ARRETS == (diagnostics_du_moteur.ArretMoteur,
                                            diagnostics_du_noyau.ArretNoyau)
    for module in (diagnostics_du_moteur, diagnostics_du_noyau):
        types = [c for c in vars(module).values() if isinstance(c, type) and issubclass(c, Exception)]
        assert len(types) >= 3
        assert [c for c in types if not issubclass(c, diagnostics_du_moteur.ARRETS)] == []


# --------------------------------------------------------------------------
# Assemblage et boucle des pas
# --------------------------------------------------------------------------


def test_derouler_egale_la_boucle_d_executer_pas(resolu):
    """`assembler` et `derouler` rendent, à l'octet, la boucle écrite à la main sur le moteur."""
    o = socle.assembler(resolu.parametres)
    assert o.parametres is resolu.parametres and o.entrees == socle.ENTREES_DU_SOCLE
    attendu = resolu.etat
    temoin = ordo.assembler(PHASES, socle.blocs_du_socle_complet(), resolu.parametres,
                            socle.ENTREES_DU_SOCLE)
    for _ in range(NB_PAS):
        attendu = ordo.executer_pas(attendu, socle.ENTREES_SANS_SCENARIO, temoin, ObservateurNul())
    releve = Releve()
    fin = socle.derouler(resolu.etat, NB_PAS, o, releve)
    assert fin.t == NB_PAS and [t for t, _ in releve.pas] == list(range(NB_PAS))
    assert sauvegarder([fin]) == sauvegarder([attendu])
    assert socle.derouler(resolu.etat, 0, o, ObservateurNul()) is resolu.etat


def test_programme_lu_au_pas_d_ouverture(resolu):
    """`programme` reçoit le pas d'ouverture t, reprise comprise, et ses entrées valent pour ce seul
    pas ; la trajectoire s'écarte du témoin sans choc."""
    def programme(t):
        return socle.entrees_du_tour(varsigma_L=0.5 if t == 1 else 0.0,
                                     varsigma_B=0.25 if t == 4 else 0.0)

    o, releve = socle.assembler(resolu.parametres), Releve()
    milieu = socle.derouler(resolu.etat, 3, o, releve, programme)
    fin = socle.derouler(milieu, NB_PAS - 3, o, releve, programme)
    lues = [(t, v["varsigma_L"], v["varsigma_B"]) for t, v in releve.pas]
    assert lues == [(0, 0.0, 0.0), (1, 0.5, 0.0), (2, 0.0, 0.0), (3, 0.0, 0.0), (4, 0.0, 0.25),
                    (5, 0.0, 0.0)]
    temoin = socle.derouler(resolu.etat, NB_PAS, o, ObservateurNul())
    assert sauvegarder([fin]) != sauvegarder([temoin])


def test_aucun_arret_rattrape(resolu):
    """Un refus du moteur au pas 2 (entrées mal typées) sort de `derouler`."""
    o = socle.assembler(resolu.parametres)
    with pytest.raises(RefusDuMoteur, match="EntreesDuTour attendu") as refus:
        socle.derouler(resolu.etat, NB_PAS, o, ObservateurNul(),
                       lambda t: 0.5 if t == 2 else socle.ENTREES_SANS_SCENARIO)
    assert refus.value.t == 2


# --------------------------------------------------------------------------
# Crédit, refinancement et titres négatifs refusés à l'ouverture (#148, P749 ; CT-6)
# --------------------------------------------------------------------------


@pytest.mark.parametrize(("poste", "detenteur"), (
    ("L", "banque"), ("L_CB", "banque_centrale"), ("B_H", "menages"), ("B_Bk", "banque"), ("B_CB", "banque_centrale")))
@pytest.mark.parametrize("moment", ("t = 0", "reprise", "en cours"))
def test_creance_negative_refusee_a_l_ouverture(resolu, poste, detenteur, moment):
    """L, L^CB, B_H, B_Bk et B_CB à −1 et au plus petit négatif : refus typé de phase 0, au pas qui s'ouvre, poste et détenteur nommés, à t = 0,
    à la reprise d'une sauvegarde et entre deux pas ; +0 et −0 sont admis, et le pas s'exécute. La construction et la relecture de l'état
    ne changent pas."""
    ordonnanceur, t = socle.assembler(resolu.parametres), 0 if moment == "t = 0" else 3
    etat = socle.derouler(resolu.etat, t, ordonnanceur, ObservateurNul())

    def ouvrir(valeur):
        porte = dataclasses.replace(etat, **{poste: valeur})
        if moment == "reprise":
            porte, = charger(sauvegarder([porte]))
            assert math.copysign(1.0, getattr(porte, poste)) == math.copysign(1.0, valeur)
        socle.derouler(porte, 1, ordonnanceur, ObservateurNul())

    for valeur in (-1.0, -math.ulp(0.0)):
        with pytest.raises(diagnostics_du_noyau.DefautComptable) as refus:
            ouvrir(valeur)
        e = refus.value
        assert (e.phase, e.t, e.regle, e.terme, e.secteur, e.residu) == (
            "0", t, identites.STOCKS_OUVERTURE.nom, poste, detenteur, valeur)
    for valeur in (0.0, -0.0):
        ouvrir(valeur)

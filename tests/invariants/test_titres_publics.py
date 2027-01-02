"""Titres publics sous un excédent durable : rachat borné, reste gardé au compte du Trésor (#148 ; M57).

**Critères**, écrits et fermés avant l'essai (`docs/blocs/titres_et_taux_negatifs.md`, § 2 ; P751), non déplacés : CT-1
(positivité), CT-4 (complémentarité), CT-5 (banque centrale), CT-6 (aucun arrêt nouveau), CT-7 (État sans dette résolu ; P748),
CT-9 (dépense rendue) et CT-10 (coexistence sous adjudication ratée). CT-2 et J1 se jugent contre un relevé du moteur d'avant (`outils/releve_titres.py`),
CT-3 par les empreintes et les références, CT-8 par `test_budget.py` ; les fonctions seules, dans `tests/unitaires`.

**Banc** : socle complet, table T1, φ = 1, état initial résolu à la cible de l'essai. Trajectoires TR1 à TR8 du § 2.1 ; chocs
d'`outils/releve_titres.py`. TR5 et TR6 : θ_CB = 0,5 résolu, ς_B = 1 aux tours 1 à 12, barème +10 points dès le tour 13 ; TR6, en
plus, ς_B = 0,5 aux tours 85 à 96. « θ » : essai rejoué à θ_CB = 0,5. TR1 à TR3 sortent de la plage d'usage (P712) : essais de
comptabilité, non parties.

**Rappel de dette** (#338 ; M53). Critère 12 de la fiche `docs/blocs/fermeture_budgetaire.md`, § 11.2 (P759) : T^rap lit la dette consolidée
et reste continu quand la dette brute s'éteint, sous TR8. Sous TR7, le rappel abaisse l'impôt et la dette ne s'éteint plus avant le tour
80 : **CT-9, à sa lettre, n'est pas tenu** sur le moteur en vigueur (échec attendu strict, #89 ; décision du mainteneur du 01/01/2027).
**CT-9′**, ajouté le même jour, éprouve la même propriété là où l'épargne existe (TR4) ; résultat connu avant l'écriture. CT-1, CT-4 et
le partage du rachat n'ont rien à éprouver sous TR7 sans épargne : ils y sont joués à φ_b = 0, essais « TR7 à φ_b = 0 », avec le
témoin de CT-9.

**Conventions.** Tour n = pas n − 1. Em° : besoin avant la borne, recalculé des montants exécutés, non publié par le moteur ;
S = B_Bk + B_CB d'ouverture. S^G et S^CB : échelles des bilans d'ouverture, celles du noyau. Épargne de l'État : max(0 ; M^G − M^G*).

**CT-7** : états initiaux résolus sans dette, à lv* = 0,6 et π* = 0, r̄ = 1 % (i_CB > 0) et −1 % (i_CB < 0), θ_CB = 0 et 0,5. Seuil
« test zéro » de M^G/(12 PIB) : bande B19, 2 % en relatif, lue ici à chaque pas ; le PIB est celui du pas.

**Contrôle des chocs** (M48) : à chaque tour, θ_G, τ_H, θ_CB et ς_B relus sur le moteur sont ceux de l'essai ; le rachat doit buter
sur l'encours, sinon la propriété n'est pas éprouvée. Témoin sans choc : `test_temoin_sans_choc`.
"""

import functools
import importlib.util
import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import pytest
import republication as rep

from nations.assemblage import socle as assemblage
from nations.moteur import ordonnanceur as ordo
from nations.moteur.parametres import varier
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.noyau.grand_livre import ClotureDePhase
from nations.observation.observateur import FinDePas


def _outil(nom):
    """Outil voisin, chargé par son chemin (`outils/` n'est pas un paquet)."""
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(nom, Path(__file__).resolve().parents[2] / "outils" / f"{nom}.py")
        sys.modules[nom] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[nom])
    return sys.modules[nom]


rt = _outil("releve_titres")
SEUIL = 1e-12  # CT-4, CT-5 et CT-10, rapporté à l'échelle du bilan
DEMI = 0.5


@dataclass(frozen=True)
class Essai:
    """`choc` d'`outils/releve_titres.py`, du tour `debut` au tour `fin` compris (jamais retiré si None) ; `rates` : (premier
    tour, dernier tour, ς_B)."""

    pi: float
    nb: int
    choc: object = None
    debut: int = 1
    fin: int | None = None
    theta_CB: float = 0.0
    rates: tuple = ()
    phi_b: float | None = None  # φ_b des tables si None, par an

    def valeur(self, levier, tour, base):
        sous_choc = (self.choc is not None and self.choc.levier == levier and tour >= self.debut
                     and (self.fin is None or tour <= self.fin))
        return self.choc.valeur(self.pi) if sous_choc else base

    def varsigma_B(self, tour):
        return next((part for premier, dernier, part in self.rates if premier <= tour <= dernier), 0.0)


ESSAIS = {nom: Essai(e.pi, e.nb, e.choc, fin=e.choc.fin) for nom, e in rt.ESSAIS.items()}
RATES = ((1, 12, 1.0), (85, 96, 0.5))
TR7, SANS_RAPPEL = ESSAIS.pop("TR7"), "TR7 à φ_b = 0"
ESSAIS[SANS_RAPPEL] = replace(TR7, phi_b=0.0)
ESSAIS |= {"TR5": Essai(0.02, 240, rt.BAREME_10, 13, theta_CB=DEMI, rates=RATES[:1]),
           "TR6": Essai(0.02, 240, rt.BAREME_10, 13, theta_CB=DEMI, rates=RATES),
           "TR1 θ": replace(ESSAIS["TR1"], theta_CB=DEMI), "TR7 θ à φ_b = 0": replace(ESSAIS[SANS_RAPPEL], theta_CB=DEMI)}
TEMOINS = {"0 %": Essai(0.0, 240), "2 %": Essai(0.02, 240), "2 % θ": Essai(0.02, 240, theta_CB=DEMI)}
CT4 = ("TR1", "TR2", "TR4", SANS_RAPPEL, "TR8 dépense", "TR8 barème")
CT5 = ("TR1", "TR2", "TR8 dépense", "TR8 barème")


class Releve(rt.Releve):
    """Séries de l'outil (leviers relus compris), plus, par pas : ouverture, clôture, variables du pas et montant de chaque ligne."""

    def __init__(self, etat, tau_H):
        super().__init__(etat, tau_H)
        self.pas, self._lignes = [], {}

    def relever(self, e):
        if type(e) is ClotureDePhase:
            for ligne, termes in e.montants:
                self._lignes[ligne] = self._lignes.get(ligne, 0.0) + sum(x for _, x in termes)
        elif type(e) is FinDePas:
            self.pas.append(Pas(self._etat, e.etat, dict(e.variables_du_pas), self._lignes))
            self._lignes = {}
        super().relever(e)


def _echelle(etat, secteur):
    return idt.echelle_bilan({q: getattr(etat, q) for q in cat.NOMS_POSTES}, secteur)


@dataclass(frozen=True)
class Pas:
    ouverture: object
    cloture: object
    v: dict
    lignes: dict

    @property
    def interets(self):
        return self.lignes["11a"] + self.lignes["11b"] + self.lignes["11c"]

    @property
    def besoin(self):
        """Em°, avant la borne."""
        q, v = self.lignes, self.v
        return q["2"] + q["6"] + self.interets - q["7"] - v["Pi_CB"] + v["M_G_etoile"] - self.ouverture.M_G

    @property
    def encours(self):
        return self.ouverture.B_Bk + self.ouverture.B_CB

    @property
    def dette(self):
        return self.cloture.B_H + self.cloture.B_Bk + self.cloture.B_CB

    @property
    def epargne(self):
        return self.cloture.M_G - self.v["M_G_etoile"]


@functools.lru_cache(maxsize=None)
def derouler(essai):
    """Pas de l'essai, chocs contrôlés à chaque tour ; un arrêt du noyau ou du moteur n'est pas rattrapé (CT-6)."""
    conf = rt.CONFIGURATIONS[essai.pi]
    if essai.theta_CB:
        conf = replace(conf, nom=f"{conf.nom}, θ_CB", reglages=(("banque_centrale", "theta_CB", essai.theta_CB),))
    if essai.phi_b is not None:
        conf = replace(conf, nom=f"{conf.nom}, φ_b", reglages=(*conf.reglages, ("finances_publiques", "phi_b", essai.phi_b)))
    resolu = rt.c15.resoudre(conf, 1.0)
    tables = resolu.parametres
    base = {levier: getattr(tables.finances_publiques, levier) for levier in rt.ft.LEVIERS}

    def au_tour(tour):
        return {levier: essai.valeur(levier, tour, x) for levier, x in base.items()}
    if essai.choc is not None:
        assert au_tour(essai.debut) != base, "choc sans ampleur"
    etat, releve, leviers = resolu.etat, Releve(resolu.etat, base["tau_H"]), None
    for tour in range(1, essai.nb + 1):
        if au_tour(tour) != leviers:
            leviers = au_tour(tour)
            ordonnanceur = assemblage.assembler(
                replace(tables, finances_publiques=varier(tables.finances_publiques, **leviers)))
            releve.tau_H = leviers["tau_H"]
        etat = ordo.executer_pas(etat, assemblage.entrees_du_tour(varsigma_B=essai.varsigma_B(tour)), ordonnanceur, releve)
    assert len(releve.pas) == essai.nb
    for tour, p in enumerate(releve.pas, 1):
        s, attendu = releve.series, au_tour(tour)
        lus = {"theta_G": s["theta_G_lu"][tour - 1] / (1 - tables.travail.U_eq), "tau_H": s["tau_H_lu"][tour - 1]}
        for levier, x in attendu.items():
            assert abs(lus[levier] - x) <= rt.TOLERANCE_DU_LEVIER * base[levier], ("choc non injecté", tour, levier)
        assert (p.v["theta_CB"], p.v["varsigma_B"]) == (essai.theta_CB, essai.varsigma_B(tour)), tour
    return tuple(releve.pas)


def _tours(pas, condition):
    return [tour for tour, p in enumerate(pas, 1) if condition(p)]


def _pire(pas, ecart):
    return max((ecart(p), -tour) for tour, p in enumerate(pas, 1))[0]


@pytest.mark.parametrize("nom", ESSAIS)
def test_ct1_aucun_encours_negatif(nom, publier):
    """CT-1 et CT-6 : B_H, B_Bk et B_CB ≥ 0, strict, à chaque clôture, sans arrêt ; le rachat bute sur l'encours, et Em publiée
    est la valeur bornée, max(Em° ; −S), à 1e−12 S^G près."""
    pas = derouler(ESSAIS[nom])
    assert _pire(pas, lambda p: abs(p.v["Em"] - max(p.besoin, -p.encours)) / _echelle(p.ouverture, "etat")) <= SEUIL
    bute = _tours(pas, lambda p: p.besoin < -p.encours)
    assert bute, "le rachat ne bute jamais sur l'encours : la propriété n'est pas éprouvée"
    negatifs = _tours(pas, lambda p: min(p.cloture.B_H, p.cloture.B_Bk, p.cloture.B_CB) < 0.0)
    assert not negatifs, f"encours négatif dès le tour {negatifs[0]}"
    publier(f"CT-1, {nom} ({len(pas)} tours)", [
        f"aucun encours négatif ; rachat borné par l'encours : {len(bute)} tours, du tour {bute[0]} au tour {bute[-1]}"])


@pytest.mark.parametrize("nom", ("TR5", "TR6", "TR1 θ", "TR7 θ à φ_b = 0"))
def test_rachat_selon_les_titres_detenus(nom):
    """§ 3.1, sur le moteur : sous un rachat, la part de la banque centrale est B_CB/S, à 1e−12 près, et la banque en rend le
    reste, à ς_B près ; sous TR5 et TR6, cette part n'est pas θ_CB (adjudications ratées)."""
    pas = derouler(ESSAIS[nom])
    rachats = [p for p in pas if p.besoin < 0.0 < p.encours]
    assert len(rachats) >= 50
    for p in rachats:
        rachat, part = min(-p.besoin, p.encours), p.ouverture.B_CB / p.encours
        assert abs(p.lignes["19a-BC"] + rachat * part) <= SEUIL * p.encours
        assert abs(p.lignes["19a-banque"] + (1 - p.v["varsigma_B"]) * rachat * (1 - part)) <= SEUIL * p.encours
        assert p.lignes["19a-ménages"] == 0.0
    ecart = max(abs(p.ouverture.B_CB / p.encours - DEMI) for p in rachats)
    assert ecart > 0.01 if ESSAIS[nom].rates else ecart <= 1e-9, ecart


@pytest.mark.parametrize("nom", CT4)
def test_ct4_dette_ou_epargne_jamais_les_deux(nom, publier):
    """CT-4 (ς_B = 0) : min(B ; |M^G − M^G*|) ≤ 1e−12 S^G et M^G − M^G* ≥ −1e−12 S^G à chaque clôture ; aucune émission à un pas
    où Em° ≤ 0 ; sous TR4, la dette revient."""
    pas = derouler(ESSAIS[nom])
    moindre = _pire(pas, lambda p: min(p.dette, abs(p.epargne)) / _echelle(p.ouverture, "etat"))
    manque = _pire(pas, lambda p: -p.epargne / _echelle(p.ouverture, "etat"))
    assert moindre <= SEUIL and manque <= SEUIL
    sans_besoin = [p for p in pas if p.besoin <= 0.0]
    assert sans_besoin and all(p.lignes[x] <= 0.0 for p in sans_besoin for x in ("19a-BC", "19a-banque", "19a-ménages"))
    eteinte = _tours(pas, lambda p: p.dette == 0.0)
    lignes = [f"dette nulle : {len(eteinte)} tours, du tour {eteinte[0]} au tour {eteinte[-1]} ; min(B ; |M^G − M^G*|)/S^G ≤ "
              f"{moindre:.1e} ; plus grand manque d'encaisse/S^G : {max(manque, 0.0):.1e}"]
    if nom == "TR4":
        retour = [t for t in _tours(pas, lambda p: p.dette > 0.0) if t > eteinte[-1]]
        assert retour, "la dette ne revient pas après la remontée des dépenses"
        lignes.append(f"dette de nouveau positive au tour {retour[0]}")
    publier(f"CT-4, {nom}", lignes)


@pytest.mark.parametrize("nom", CT5)
def test_ct5_banque_centrale_sans_fonds_propres(nom, publier):
    """CT-5 : |E^CB| ≤ 1e−12 S^CB à chaque clôture, et perte non couverte nulle exactement, taux négatif compris."""
    pas = derouler(ESSAIS[nom])
    fonds_propres = _pire(pas, lambda p: abs(
        p.cloture.B_CB + p.cloture.L_CB - p.cloture.Res - p.cloture.M_G) / _echelle(p.ouverture, "banque_centrale"))
    assert fonds_propres <= SEUIL
    assert all(p.v["perte_non_couverte"] == 0.0 for p in pas)
    pertes = _tours(pas, lambda p: p.v["Pi_CB"] < 0.0)
    assert pertes, "aucune perte de la banque centrale : la couverture n'est pas éprouvée"
    publier(f"CT-5, {nom}", [f"|E^CB|/S^CB ≤ {fonds_propres:.1e} ; perte couverte en entier aux {len(pertes)} tours où Π^CB < 0"])


def _depense_rendue_payee_par_l_epargne(essai):
    """Dépense × 0,6, puis rendue au tour `fin` + 1 : (encaisse visée de la veille, épargne de la veille) sur G^visé. Exigé : dette
    éteinte avant, encaisse visée insuffisante à elle seule, et dépense rendue payée en entier (G^plan = G^visé)."""
    pas = derouler(essai)
    veille, retour = pas[essai.fin - 1], pas[essai.fin]
    assert veille.dette == 0.0, "dette non éteinte avant le retour : essai refusé"
    assert veille.v["M_G_etoile"] < retour.v["G_vise"], "retour payé sans épargne : l'exigence n'est pas éprouvée"
    assert retour.v["G_plan"] == retour.v["G_vise"]
    return veille.v["M_G_etoile"] / retour.v["G_vise"], veille.epargne / retour.v["G_vise"]


def test_ct9_prime_l_epargne_paie_la_depense_rendue(publier):
    """CT-9′, exigence ajoutée le 01/01/2027 (décision du mainteneur, #338), **résultat connu avant l'écriture** : sous TR4, moteur en
    vigueur, la dépense rendue au tour 131 est payée en entier par l'épargne. S'ajoute à CT-9, ne le remplace pas."""
    sans, epargne = _depense_rendue_payee_par_l_epargne(ESSAIS["TR4"])
    eteinte = _tours(derouler(ESSAIS["TR4"]), lambda p: p.dette == 0.0)[0]
    publier("CT-9′, TR4 : dépense × 0,6 aux tours 1 à 130, puis rendue, π* = 2 %", [
        f"G^plan/G^visé au tour 131 : 1 ; dette nulle dès le tour {eteinte} ; encaisse visée du tour 130 seule : {sans:.4f} ; "
        f"épargne/dépense visée : {epargne:.4f}"])


def test_ct9_temoin_a_phi_b_nul(publier):
    """Témoin de CT-9, joué à φ_b = 0, non sur le moteur en vigueur : sans rappel de dette, la dépense rendue au tour 81 de TR7 est
    payée en entier, verdict « tenu » publié avant #338."""
    sans, epargne = _depense_rendue_payee_par_l_epargne(ESSAIS[SANS_RAPPEL])
    publier("CT-9, témoin à φ_b = 0, TR7 : dépense × 0,6 aux tours 1 à 80, puis rendue, π* = 2 %", [
        f"G^plan/G^visé au tour 81 : 1 ; encaisse visée du tour 80 seule : {sans:.4f} ; épargne/dépense visée : {epargne:.4f}"])


@pytest.mark.xfail(strict=True, raises=rep.EnAttente, reason="#89 : CT-9 (fiche T5), non tenu sous TR7 depuis le rappel de dette : la "
                   "dette ne s'éteint pas avant le tour 81, et sans épargne la dépense rendue bute sur la caisse (E1)")
def test_ct9_sous_tr7(publier):
    """CT-9, exigence, à sa lettre, sur le moteur en vigueur : sous TR7, G^plan/G^visé = 1 au tour 81. Mesuré : 0,6973, soit la
    caisse, G^plan = M^G, sans dette éteinte aux tours 1 à 80 ; 1 au tour 82."""
    pas = derouler(TR7)
    retour, part = pas[80], pas[80].v["G_plan"] / pas[80].v["G_vise"]
    servie = next(t for t, p in enumerate(pas[80:], 81) if p.v["G_plan"] == p.v["G_vise"])
    publier("CT-9, TR7 sur le moteur en vigueur : non tenu (#89)", [
        f"G^plan/G^visé au tour 81 : {part:.4f} ; dépense payée en entier dès le tour {servie} ; dette la plus basse, tours 1 à 80 : "
        f"{min(p.dette for p in pas[:80]) / pas[0].dette:.3f} de celle du tour 1"])
    if min(p.dette for p in pas[:80]) > 0.0 and retour.v["G_plan"] == retour.ouverture.M_G and abs(part - 0.6973) <= 5e-5:
        raise rep.EnAttente(f"part payée au tour 81 : {part:.4f}")
    assert part == 1.0


@pytest.mark.parametrize("nom", ("TR8 dépense", "TR8 barème"))
def test_rappel_sur_la_dette_consolidee(nom, publier):
    """Critère 12 de #338, exigence, sous TR8. (a) À chaque tour, T^rap = (φ_b/n_a)(D_c − D̄), D_c lue sur les postes de la clôture
    précédente et b̄ par une autre route (`outils/fermeture_budgetaire.py`), à 1e−12 S^G près. (b) Continuité : d'un tour au suivant,
    T^rap varie de (φ_b/n_a)(déficit exécuté du tour − variation de D̄), à 1e−12 S^G près, aux tours où la dette brute atteint zéro
    compris. Faute : rappel sur la dette brute."""
    pas = derouler(ESSAIS[nom])
    tables = rt.tables(ESSAIS[nom].pi)
    phi_b_pas = tables.finances_publiques.phi_b.valeur / 12
    b_bar, facteur = rt.fb.dette_visee(ESSAIS[nom].pi), (1 + ESSAIS[nom].pi) ** (1 / 12)
    assert phi_b_pas > 0.0
    eteinte = next(t for t, p in enumerate(pas, 1) if p.dette == 0.0)  # StopIteration : essai refusé, la dette ne s'éteint pas
    assert eteinte > 1 and any(p.dette == 0.0 and p.cloture.M_G > p.v["M_G_etoile"] for p in pas[eteinte:])

    def visee(p):
        o = p.ouverture
        return b_bar * 12 * o.registre_prix[0] * facteur * o.pr * (1 - tables.travail.U_eq) * o.N_pa

    def dette_nette(etat):
        E_CB = etat.B_CB + etat.L_CB - etat.Res - etat.M_G
        return etat.B_H + etat.B_Bk + etat.B_CB - etat.M_G - E_CB
    valeur = [abs(p.v["T_rap"] - phi_b_pas * (dette_nette(veille.cloture if veille else p.ouverture) - visee(p)))
              / _echelle(p.ouverture, "etat") for veille, p in zip((None, *pas), pas)]
    continuite = []
    for p, suivant in zip(pas, pas[1:]):
        q = p.lignes
        deficit = q["2"] + q["6"] + p.interets - q["7"] - q["16"]
        saut = phi_b_pas * (deficit - (visee(suivant) - visee(p)))
        continuite.append(abs(suivant.v["T_rap"] - p.v["T_rap"] - saut) / _echelle(p.ouverture, "etat"))
    assert max(valeur) <= SEUIL and max(continuite) <= SEUIL
    publier(f"Critère 12 de #338, {nom}", [
        f"dette brute nulle dès le tour {eteinte} ; |T^rap − (φ_b/n_a)(D_c − D̄)|/S^G ≤ {max(valeur):.1e} ; continuité ≤ {max(continuite):.1e}, "
        f"et {continuite[eteinte - 1]:.1e} au tour de l'extinction"])


@pytest.mark.parametrize("nom", ("TR5", "TR6"))
def test_ct10_dette_nette_et_deficit_execute(nom, publier):
    """CT-10 : (B − M^G) varie du déficit exécuté du pas, à 1e−12 S^G près, adjudications ratées comprises. Coexistence d'une
    dette et d'une épargne : publiée ; elle suit la part non rachetée à la banque (P159), sous TR6."""
    pas = derouler(ESSAIS[nom])

    def ecart(p):
        o, c, q = p.ouverture, p.cloture, p.lignes
        deficit = q["2"] + q["6"] + p.interets - q["7"] - q["16"]
        variation = (p.dette - c.M_G) - (o.B_H + o.B_Bk + o.B_CB - o.M_G)
        return abs(variation - deficit) / _echelle(o, "etat")
    pire = _pire(pas, ecart)
    assert pire <= SEUIL
    ensemble = _tours(pas, lambda p: min(p.dette, p.epargne) > SEUIL * _echelle(p.ouverture, "etat"))
    assert bool(ensemble) == (nom == "TR6"), "coexistence attendue sous la seule adjudication ratée pendant un rachat"
    lignes = [f"|Δ(B − M^G) − déficit|/S^G ≤ {pire:.1e} ; dette et épargne ensemble : "
              + (f"{len(ensemble)} tours, du tour {ensemble[0]} au tour {ensemble[-1]}" if ensemble else "aucun tour")]
    if ensemble:
        tour = max(ensemble, key=lambda t: min(pas[t - 1].dette, pas[t - 1].epargne))
        p = pas[tour - 1]
        annuel = 12 * (p.lignes["1"] + p.lignes["2"] + p.lignes["3"] + p.lignes["4"])
        lignes.append(f"au plus fort, tour {tour} : dette {100 * p.dette / annuel:.2f} %, épargne {100 * p.epargne / annuel:.2f} % "
                      "du PIB annualisé du tour")
    publier(f"CT-10, {nom}", lignes)


@pytest.mark.parametrize("nom", TEMOINS)
def test_temoin_sans_choc(nom):
    """Sans choc : aucun rachat, aucune épargne, dette positive ; c'est le choc qui fait buter le rachat dans les autres essais."""
    for p in derouler(TEMOINS[nom]):
        assert p.besoin > 0.0 and p.v["Em"] == p.besoin and p.dette > 0.0
        assert abs(p.epargne) <= SEUIL * _echelle(p.ouverture, "etat") and math.isclose(p.lignes["19a-BC"], p.v["theta_CB"] * p.v["Em"])


SANS_DETTE = {f"r̄ = {100 * r_bar:+.0f} %, θ_CB = {theta_CB}": (r_bar, theta_CB) for r_bar in (0.01, -0.01) for theta_CB in (0.0, DEMI)}
SEUIL_CT7, BANDE_B19 = 1e-10, 0.02


@functools.lru_cache(maxsize=None)
def etat_sans_dette(r_bar, theta_CB):
    return rt.c15.resoudre(rt.c15.Configuration("sans dette", 0.0, (
        ("investissement", "lv_etoile", 0.6), ("banque_centrale", "r_bar", r_bar), ("banque_centrale", "theta_CB", theta_CB))), 1.0)


@pytest.mark.parametrize("nom", SANS_DETTE)
def test_ct7_l_etat_resolu_sans_dette_est_stationnaire(nom, publier):
    """CT-7 : depuis l'état résolu à B = 0, un pas sans choc fait croître chaque position de Γ̄, à 1e−10 près en relatif, aux deux
    signes du taux ; sur 720 pas, la dette reste nulle au bit et M^G/(12 PIB) dans la bande B19."""
    r_bar, theta_CB = SANS_DETTE[nom]
    resolu = etat_sans_dette(r_bar, theta_CB)
    depart, tables = resolu.etat, resolu.parametres
    assert (depart.B_H, depart.B_Bk, depart.B_CB) == (0.0, 0.0, 0.0) and depart.L_CB == depart.M_G > 0.0 == depart.Res
    releve, etat = Releve(depart, tables.finances_publiques.tau_H), depart
    ordonnanceur = assemblage.assembler(tables)
    for _ in range(720):
        etat = ordo.executer_pas(etat, assemblage.entrees_du_tour(), ordonnanceur, releve)
    premier = releve.pas[0]
    assert (premier.v["i_CB"] > 0.0) == (r_bar > 0.0)
    epargne = premier.epargne / premier.v["M_G_etoile"]
    assert epargne > 0.1, "l'encaisse visée suffit : la branche sans dette n'est pas éprouvée"
    Gamma = (1 + tables.production.g_pr.valeur) ** (1 / 12) * (1 + tables.travail.g_N.valeur) ** (1 / 12)  # π* = 0
    ecarts = {q: abs(getattr(premier.cloture, q) / (Gamma * getattr(depart, q)) - 1) for q in cat.NOMS_POSTES if getattr(depart, q)}
    assert set(cat.NOMS_POSTES) - set(ecarts) == {"B_H", "B_Bk", "B_CB", "Res"}
    pire = max(ecarts, key=ecarts.get)
    assert ecarts[pire] <= SEUIL_CT7, pire
    assert all(p.dette == 0.0 and p.v["Em"] == 0.0 for p in releve.pas)
    ratios = [p.ouverture.M_G / (12 * sum(p.lignes[x] for x in ("1", "2", "3", "4"))) for p in releve.pas]
    derive = max(abs(x / ratios[0] - 1) for x in ratios)
    assert derive <= BANDE_B19
    publier(f"CT-7, {nom}", [
        f"un pas : plus grand écart à Γ̄ {ecarts[pire]:.1e} ({pire}) ; 720 pas : dette nulle, M^G/(12 PIB) = {ratios[0]:.5f}, dérive au "
        f"plus {derive:.1e} ; épargne/encaisse visée : {epargne:.2f}"])

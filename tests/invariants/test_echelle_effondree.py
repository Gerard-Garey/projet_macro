"""Identités du noyau au pas effondré (#195 ; ADR 0017, décision M35 ; ligne 14 ter, rang 5).

Critères écrits avant l'essai (ADR 0017, point 17, acceptés avec M35 ; feuille de route, § 1,
« Critères du rang 5 ») ; les seuils δ des tests de mutation ont été remesurés sous S1 (a) et
S2 (a) avant l'écriture des assertions (δ_min = 4,0000e−12 pour (a), 5,4911e−12 pour (b) ; les
deux sont encadrés par |δ| = 1e−10, qui arrête, et 1e−13, qui passe).

**Banc de #195** : socle complet, blocs 2 à 9 réels, état initial résolu, tables du sentier
(T1 : θ_CB = 0) ; ς_B = 1 aux pas 5 à 7, θ_Tr composé à tous les pas (`bloc_9_compose`),
θ_Tr ∈ {0,35 ; 0,4}, π* ∈ {0 ; 2 % ; 10 %}, 120 pas. Le **volet 2 de #154** (ς_B = 1 aux pas 0
à 11, θ_Tr ∈ {0,2 ; 0,3}) est jugé par `test_bornes_sous_chocs.py`. Outils du socle complet lus
dans `test_socle_complet.py`, chargé par son chemin sous un autre nom (précédent de
`test_bornes_sous_chocs.py`) : ses tests ne sont collectés qu'une fois.

**Mutations au pas effondré** : un coefficient du catalogue est remplacé en mémoire, depuis
`tests/`, au seul pas t* (la ligne mutée remplace la ligne du catalogue dans
`catalogue.LIGNES_DE_LA_PHASE`, partagé par le noyau et l'ordonnanceur, à l'ouverture du pas
t* et seulement là) ; aucun drapeau dans `src/`.
"""

import dataclasses
import importlib.util
import sys
from pathlib import Path

import pytest

from nations.assemblage import socle as assemblage
from nations.blocs.production import Production
from nations.moteur import ordonnanceur as ordo
from nations.moteur.diagnostics import ArretMoteur, RefusDuMoteur
from nations.moteur.parametres import varier
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.noyau.diagnostics import ArretNoyau, DefautComptable


def _socle_complet():
    """Module `test_socle_complet.py`, chargé par son chemin sous le nom
    `socle_complet_pour_echelle_effondree` ; seuls ses outils sont lus."""
    nom = "socle_complet_pour_echelle_effondree"
    if nom not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            nom, Path(__file__).with_name("test_socle_complet.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules[nom] = module
        spec.loader.exec_module(module)
    return sys.modules[nom]


sc = _socle_complet()
POINTS_PI = (0.0, 0.02, 0.10)
NB_PAS = 120
PAS_RATES_195 = (5, 6, 7)
PAS_RATES_VOLET_2 = range(12)
T_ETOILE = 8
EPS = sc.CADRE.tolerance_identite_pas


def derouler(socle, pi, theta_Tr, pas_rates, nb_pas, observateur=None, base=None, **variations):
    """Socle complet, θ_Tr composé à tous les pas, ς_B = 1 aux pas `pas_rates` : (relevé, arrêt
    du noyau ou du moteur, ou None). `base` : blocs de départ (`sc.blocs`), les blocs réels par
    défaut ; `variations` : paramètres du sentier et de ses tables (`socle.sentier`)."""
    releve, arret = (sc.ReleveParPhase() if observateur is None else observateur), None
    try:
        sc.derouler(socle, socle.sentier(pi, **variations), nb_pas, observateur=releve, base=base,
                    bloc_9=sc.bloc_9_compose(lambda t, table: varier(table, theta_Tr=theta_Tr)),
                    varsigma_B=lambda t: 1.0 if t in pas_rates else 0.0)
    except (ArretNoyau, ArretMoteur) as e:
        arret = e
    return releve, arret


def test_blocs_de_depart_joues(socle):
    """`base` va jusqu'au moteur (#323) : un bloc 2 qui refuse son premier pas arrête la trajectoire ;
    sans `base`, aucun arrêt. Une variante ignorée laisserait mesurer le modèle réel à sa place."""
    def phase_2(self, vue):
        raise RefusDuMoteur("bloc de départ joué", t=vue.ouverture.t, etape="2", bloc="production")

    refus = type("ProductionQuiRefuse", (Production,), {"__slots__": (), "phase_2": phase_2})()
    base = (refus, *assemblage.blocs_du_socle_complet()[1:])
    _, temoin = derouler(socle, 0.02, 0.3, (), 1)
    releve, arret = derouler(socle, 0.02, 0.3, (), 1, base=base)
    assert temoin is None and releve.pas == [] and "bloc de départ joué" in str(arret)


def espionner_le_second_temps(monkeypatch):
    """Relève, pour chaque instance contrôlée dont |r| > ε S (second temps), (t, phase, règle,
    objet, r, S, F), F demandée à la fonction de flux reçue par le contrôle."""
    releves = []
    origine = idt.verifier_identites

    def espion(regle, residus, echelles, objets, epsilon, flux_bruts, *, t, phase):
        for r, s, o in zip(residus, echelles, objets, strict=True):
            if abs(r) > epsilon * s:
                releves.append((t, phase, regle.nom, o, r, s, flux_bruts(o)))
        return origine(regle, residus, echelles, objets, epsilon, flux_bruts, t=t, phase=phase)
    monkeypatch.setattr(idt, "verifier_identites", espion)
    return releves


# Pas du refus à θ_Tr = 0,4 sans l'épargne sensible au taux (η_D = 0) ni rappel de dette (φ_b = 0), par π* (#247, M38 : λ_e = 2,5, mesure du
# 11/12/2026) : phase 5, bloc investissement, ti = 0 hors du domaine de S6 (ϱ_L déflaté par π*, S1, M28 : tu* explose).
PAS_D_ARRET_04 = {0.0: 114, 0.02: 113, 0.10: 114}


@pytest.mark.parametrize("pi", POINTS_PI)
def test_arret_de_247_sans_epargne_sensible_au_taux_ni_rappel_de_dette(socle, pi):
    """Témoin de #247 (#340, critère 11), joué à η_D = 0 et φ_b = 0 (#338) : le banc à θ_Tr = 0,4 s'arrête toujours, au pas et
    par le refus d'avant ; il reste donc assez sévère pour arrêter le moteur. L'épargne sensible au taux seule (φ_b = 0) mène aux
    120 pas aux trois cibles ; le rappel de dette seul (η_D = 0), à 0 et 2 %, et il repousse l'arrêt au pas 117 à 10 %. L'arrêt
    n'est que repoussé (#143)."""
    releve, arret = derouler(socle, pi, 0.4, PAS_RATES_195, NB_PAS, eta_D=0.0, phi_b=0.0)
    assert type(arret) is RefusDuMoteur, repr(arret)
    assert (arret.t, arret.etape, arret.bloc, arret.nom) == (PAS_D_ARRET_04[pi], "5", "investissement", "ti")
    assert len(releve.pas) == PAS_D_ARRET_04[pi]


@pytest.mark.parametrize("theta_Tr", [0.35, 0.4])
@pytest.mark.parametrize("pi", POINTS_PI)
def test_banc_195_sans_arret_sous_la_regle_des_flux_bruts(socle, monkeypatch, pi, theta_Tr,
                                                          publier):
    """Critère 4 (ADR 0017, point 17) : sur le banc de #195, plus aucun arrêt, de la famille de
    #195 ni d'aucune autre nature, sur 120 pas (5 configurations sur 6 s'arrêtaient au pas 8,
    phase 9, sur `eq:noyau-tolerance-cumulee`, banque centrale, sous |r| ≤ ε S). Publié : les
    instances jugées au second temps, |r| / (ε (S + F)) maximal."""
    second = espionner_le_second_temps(monkeypatch)
    releve, arret = derouler(socle, pi, theta_Tr, PAS_RATES_195, NB_PAS)
    regles = sorted({(regle, o[0] or o[1]) for _, _, regle, o, *_ in second})
    pire = max((abs(r) / (EPS * (s + f)) for *_, r, s, f in second), default=0.0)
    publier(f"#195, banc de #195, π* = {100 * pi:g} %, θ_Tr = {theta_Tr:g} (ς_B = 1 aux pas 5 à "
            f"7 ; {sc.ETIQUETTE} ; {NB_PAS} pas)", [
                f"pas déroulés : {len(releve.pas)} ; arrêt : {arret!r}",
                f"instances jugées au second temps (|r| > ε S) : {len(second)} ; règles et "
                f"objets : {regles} ; max |r| / (ε (S + F)) = {pire:.3e}"])
    assert pire <= 1.0  # critère propre au noyau, vérifié avant tout arrêt
    assert arret is None, repr(arret)  # « sans arrêt »
    assert len(releve.pas) == NB_PAS


@pytest.mark.parametrize("theta_Tr", [0.2, 0.3])
def test_cloture_du_poste_res_au_pas_effondre(socle, monkeypatch, theta_Tr):
    """Critère 8 (ajout d'`architect`, ADR 0017, point 17, 8) : la clôture du poste Res,
    cinquième membre de la famille de #195, passe au pas effondré. Volet 2 de #154 (ς_B = 1
    aux pas 0 à 11), π* = 0 : au moins une instance de `eq:noyau-cloture-poste` sur Res, à
    l'échelle de la banque centrale, a |r| > ε S et passe par |r| ≤ ε (S + F), sans arrêt sur
    24 pas."""
    second = espionner_le_second_temps(monkeypatch)
    releve, arret = derouler(socle, 0.0, theta_Tr, PAS_RATES_VOLET_2, 24)
    assert arret is None, arret
    res = [(t, phase, r, s, f) for t, phase, regle, o, r, s, f in second
           if regle == idt.CLOTURE_POSTE.nom and o == ("banque_centrale", None, "Res")]
    assert res, "aucune clôture de Res jugée au second temps"
    assert all(EPS * s < abs(r) <= EPS * (s + f) for _, _, r, s, f in res)


def ligne_mutee(identifiant, terme_nom, champ, poste, coefficient):
    """Copie de la ligne du catalogue dont le coefficient de `poste` dans `champ`
    (`variations` ou `reglement`) du terme `terme_nom` vaut `coefficient`."""
    ligne = cat.LIGNE[identifiant]
    termes = []
    for t in ligne.termes:
        if t.nom == terme_nom:
            assert any(p == poste for p, _ in getattr(t, champ)), (t, poste)
            t = dataclasses.replace(t, **{champ: tuple(
                (p, coefficient if p == poste else c) for p, c in getattr(t, champ))})
        termes.append(t)
    return dataclasses.replace(ligne, termes=tuple(termes))


def muter_au_seul_pas(monkeypatch, mutee, t_etoile):
    """La ligne `mutee` remplace la ligne du catalogue de même identifiant dans sa phase, à
    l'ouverture du pas t* et seulement là (enveloppe de `ordonnanceur.ouvrir_pas`) ; le
    catalogue est rétabli à la fin du test."""
    phase = cat.LIGNE[mutee.identifiant].phase
    origine = cat.LIGNES_DE_LA_PHASE[phase]
    mutees = tuple(mutee if l.identifiant == mutee.identifiant else l for l in origine)
    monkeypatch.setitem(cat.LIGNES_DE_LA_PHASE, phase, origine)
    ouvrir = ordo.ouvrir_pas
    pas_mutes = []

    def ouvrir_mute(etat, cadre):
        cat.LIGNES_DE_LA_PHASE[phase] = mutees if etat.t == t_etoile else origine
        if etat.t == t_etoile:
            pas_mutes.append(etat.t)
        return ouvrir(etat, cadre)
    monkeypatch.setattr(ordo, "ouvrir_pas", ouvrir_mute)
    return pas_mutes


@pytest.mark.parametrize("delta, arrete", [(-1e-10, True), (-1e-13, False)])
def test_mutation_ecriture_asymetrique_d_un_reglement(socle, monkeypatch, delta, arrete):
    """Critère 5 (a) (ADR 0017, point 17, 5) : volet 2 de #154, π* = 2 %, θ_Tr = 0,3, t* = 8
    (S^CB d'ouverture de l'ordre de 1e−17 u.m., flux bruts sur M^G de l'ordre de 0,3 u.m.) ;
    coefficient de M^G du terme `Tr` de la ligne 6 porté de −1 à −(1 + δ). δ = −1e−10 arrête
    (`DefautComptable` au pas t*, banque centrale, sur la somme de colonne ou l'identité
    cumulée) ; témoin : δ = −1e−13 passe (borne de masquage, point 15)."""
    pas_mutes = muter_au_seul_pas(
        monkeypatch, ligne_mutee("6", "Tr", "reglement", "M_G", -(1.0 + delta)), T_ETOILE)
    releve, arret = derouler(socle, 0.02, 0.3, PAS_RATES_VOLET_2, T_ETOILE + 1)
    assert pas_mutes == [T_ETOILE]
    if arrete:
        assert type(arret) is DefautComptable, arret
        assert arret.t == T_ETOILE and arret.secteur == "banque_centrale"
        assert arret.regle in (idt.SOMME_COLONNE.nom, idt.TOLERANCE_CUMULEE.nom)
        assert abs(arret.residu) > EPS * (arret.echelle + arret.flux_bruts)
        assert arret.echelle < 1e-10 * arret.flux_bruts  # pas effondré : F ≫ S^CB
    else:
        assert arret is None, arret
        assert len(releve.pas) == T_ETOILE + 1


def rapports_de_la_phase_9_sans_arret(monkeypatch, t_etoile):
    """Espions non bloquants de la phase 9 du pas t* : pour l'incrément de l'identité cumulée
    de chaque secteur et pour ΔM et ΔH du pas, relèvent |r| / (ε (S + F)), F demandée à la
    fonction de flux reçue, sans jamais lever ; {(règle, objet): rapport}."""
    rapports = {}
    origine = idt.verifier_identites

    def identites(regle, residus, echelles, objets, epsilon, flux_bruts, *, t, phase):
        if (t, phase) != (t_etoile, "9"):
            return origine(regle, residus, echelles, objets, epsilon, flux_bruts, t=t,
                           phase=phase)
        for r, s, o in zip(residus, echelles, objets, strict=True):
            rapports[(regle.nom, o[0])] = abs(r) / (epsilon * (s + flux_bruts(o)))
        return "", 0.0
    monkeypatch.setattr(idt, "verifier_identites", identites)
    return rapports


@pytest.mark.parametrize("delta, arrete", [(1e-10, True), (1e-13, False)])
def test_mutation_variation_d_instrument_arretee_par_l_increment_seul(socle, monkeypatch, delta,
                                                                      arrete, publier):
    """Critère 5 (b) (ADR 0017, point 17, 5) : banc de #195, π* = 2 %, θ_Tr = 0,35, t* = 8 ;
    coefficient de L^CB du terme `Delta_LCB` de la ligne 21 porté de 1 à 1 + δ : δ = 1e−10
    arrête **par l'incrément de l'identité cumulée seul** (une variation d'instrument, écrite
    dans la position et dans son cumul, est invisible des sommes de lignes et de colonnes, des
    clôtures de postes et des portes : toutes les clôtures des phases 1 à 8 (c) du pas t*
    passent, l'arrêt est en phase 9, sur `eq:noyau-tolerance-cumulee`) ; δ = 1e−13 passe."""
    pas_mutes = muter_au_seul_pas(
        monkeypatch, ligne_mutee("21", "Delta_LCB", "variations", "L_CB", 1.0 + delta), T_ETOILE)
    releve, arret = derouler(socle, 0.02, 0.35, PAS_RATES_195, T_ETOILE + 1)
    assert pas_mutes == [T_ETOILE]
    if arrete:
        assert type(arret) is DefautComptable, arret
        assert (arret.t, arret.phase, arret.regle) == (T_ETOILE, "9", idt.TOLERANCE_CUMULEE.nom)
        assert arret.secteur in ("banque", "banque_centrale")
        # Clôtures du pas t* relevées avant l'arrêt : toutes celles des phases 1 à 8 (c).
        assert len(releve.pas) == T_ETOILE
        assert [ph for ph, _ in releve._clotures_du_pas] == list(cat.PHASES[:-1])
    else:
        assert arret is None, arret
        assert len(releve.pas) == T_ETOILE + 1
    # Second déroulé, espions non bloquants en phase 9 du pas t* (avis de `macro` et de
    # `monnaie`) : rapports de l'incrément de la banque et de la banque centrale, publiés ;
    # ΔM et ΔH du pas restent dans leur tolérance : seul l'incrément détecte la mutation.
    rapports = rapports_de_la_phase_9_sans_arret(monkeypatch, T_ETOILE)
    _, arret_espionne = derouler(socle, 0.02, 0.35, PAS_RATES_195, T_ETOILE + 1)
    assert arret_espionne is None, arret_espionne
    cumulee = idt.TOLERANCE_CUMULEE.nom
    publier(f"#195, mutation (b), ligne 21, L^CB à 1 + δ, δ = {delta:g}, pas {T_ETOILE}, phase 9 "
            f"(banc de #195, π* = 2 %, θ_Tr = 0,35)", [
                "|r| / (ε (S + F)) de l'incrément : banque "
                f"{rapports[(cumulee, 'banque')]:.3e}, banque centrale "
                f"{rapports[(cumulee, 'banque_centrale')]:.3e} ; ΔM du pas "
                f"{rapports[(idt.VARIATION_MONNAIE.nom, 'banque')]:.3e}, ΔH du pas "
                f"{rapports[(idt.VARIATION_MONNAIE_CENTRALE.nom, 'banque_centrale')]:.3e}"])
    assert rapports[(idt.VARIATION_MONNAIE.nom, "banque")] <= 1.0
    assert rapports[(idt.VARIATION_MONNAIE_CENTRALE.nom, "banque_centrale")] <= 1.0
    increments = (rapports[(cumulee, "banque")], rapports[(cumulee, "banque_centrale")])
    assert (max(increments) > 1.0) == arrete

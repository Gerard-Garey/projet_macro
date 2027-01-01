"""Sondes des chiffres publiés « hors du dépôt » qui fondent une règle ou un verdict (#310 ; CV-28 de
la revue de version 1, décision du mainteneur du 24/12/2026).

Les scripts d'origine (`macro`, `monnaie`, relecture de la spécification, 28 au 30/11/2026) sont
perdus ; ils sont réécrits d'après leur protocole publié : ADR 0017 (Contexte, points 1 et 2),
historique de la feuille de route (compléments des rangs 1a, 1b et 2 de la ligne 14 ter), issues #195,
#210 et #219. Le moteur est inchangé : bancs composés par les fonctions des tests, substitutions en
mémoire, le temps d'une trajectoire. Socle complet, blocs 2 à 9 réels, état initial résolu, tables du
sentier, π* ∈ {0 ; 2 % ; 10 %}. Aucun tirage aléatoire : aucune graine n'intervient.

**Deux bancs** pour chaque sonde :
- « publication » : réglages du moteur aux commits des mesures, recomposés sur le code présent :
  λ_e = `LAMBDA_E_PUBLICATION`, η_D = `ETA_D_PUBLICATION` et φ_b = `PHI_B_PUBLICATION` (table d'alors), BC2 arithmétique (avant P415), facteurs, ρ̄_IN et ρ̄_K
  du résolveur composés comme avant le commit 0e5f1ff (#233 ; derniers bits de l'état initial) et,
  pour les mesures antérieures à M36, l'encaisse visée E8 en paiements exécutés. Les chiffres publiés
  s'y comparent ;
- « en vigueur » : le moteur tel quel. Ses chiffres sont publiés sans comparaison.
Les verdicts sont jugés sur les deux bancs.

**Grandeurs de pur arrondi** (marquées « arrondi, plateforme de référence » ; `arrondi`) : bilan
effondré, résidus, décompte et pas des arrêts de la règle antérieure, écarts de l'ordre de l'unité
d'arrondi. Un ulp de la bibliothèque mathématique d'une autre machine les déplace : un écart à la
valeur publiée est imprimé « non reproduit » et décompté, sans effet sur le code de sortie, que
décident les seuls verdicts et grandeurs macroscopiques.

**Sondes** :
- `masquage` (`sec:cadre-identites`, « Masquage déclaré ») : volet 2 de #154, π* = 2 %, θ_Tr = 0,3, pas
  8 ; S^CB, flux bruts F et seuil ε F de la clôture du poste M^G (phases 6 à 8c) et de la somme de
  colonne de la banque centrale (phase 6) ;
- `desserrement` (même paragraphe) : sans choc, 720 pas ; médiane de (S + F)/S sur les clôtures du poste
  M^G des huit phases qui portent des lignes, phases sans mouvement sur M^G comprises, et plus grand
  |r|/(ε S) de cette identité ; verdict : aucune instance d'aucune identité n'a besoin de F ;
- `rejeu-exact` (« Fondement des tolérances ») : douze configurations (banc de #195 : ς_B = 1 aux pas 5
  à 7, θ_Tr ∈ {0,35 ; 0,4} ; volet 2 de #154 : ς_B = 1 aux pas 0 à 11, θ_Tr ∈ {0,2 ; 0,3}), 120 pas ;
  chaque pas est rejoué depuis l'ouverture réelle avec les montants exécutés, par une écriture unique
  (`rejouer`) en flottant, en `fractions.Fraction` et en décompte d'opérandes. Verdicts : 120 pas clos
  et rejoués sans arrêt dans chaque configuration, sauf, sur le banc en vigueur, celles d'`ARRETS_CONNUS`,
  arrêtées par le refus connu de #247 au pas attendu ; puis, sur les pas clos : rejeu flottant égal au bit
  aux résidus et aux clôtures du noyau, aucun résidu exact non nul, erreur sous la borne.
  « Aucun résidu exact non nul » tient au catalogue et à l'écriture des identités, non aux trajectoires :
  des montants quelconques le tiendraient ; il établit que tout résidu du noyau est de l'arrondi, donc
  que l'erreur mesurée est le résidu entier, et c'est la borne qui dépend des trajectoires. L'écart
  structurel E_s(t) − E_s(0) de la source, somme des incréments exacts, en découle et n'est pas
  mesuré à part. Erreur rapportée à γ_{N−1} F, F somme des valeurs absolues et N nombre des opérandes
  élémentaires des deux membres, chaque opérande compté une fois par chaîne de calcul (forme (c) de
  S1, ADR 0017). Cette définition est une reconstitution : la source (ADR 0017, Contexte, point 2 ;
  historique, rang 1a) donne 0,157 à 0,198 « sur toutes les instances » et 0,073 à 0,119 « sur la
  famille de #195 », et la reconstitution ne rend la seconde plage sous aucune des deux lectures du mot
  (configurations du banc de #195, ou identités de `FAMILLE_195`). La définition d'origine est perdue :
  les plages sont publiées en regard, sans comparaison ; le verdict porte sur la borne ;
- `ancienne-regle` (`tab:chantiers`, #195) : mêmes douze configurations sous la règle antérieure à M35
  (|r| ≤ ε S, identité cumulée jugée sur son niveau), puis sous la règle en vigueur ;
- `refus-de-credit` (conditions du bloc investissement, « Bornes », (c)) : ς_L = 1 aux pas 0 à 11, puis
  0 à 119, 240 pas, contrôle apparié ; chiffres publiés : corps de l'issue #210, la spécification n'en
  donnant que le constat ; verdict : ni le plancher de Div_F, ni D_F ≥ 0 ne s'activent ;
- `encaisse-visee` (`tab:chantiers`, #219, et `sec:ecartees`) : formes de E8 (`FORMES_E8`) sous T1, T1'
  et T2 (critères C219), 120 pas (l'historique déroulait T2 sur 720 pas : une réactivation de E1
  après le pas 119 n'est pas vue ici), et sans choc, 720 pas ; arrêts, pas plafonnés par E1
  et E6 (η = 1e−6), identité au bit, écart relatif maximal des champs flottants de l'état. Cette
  dernière grandeur n'est pas nommée par la source : elle est identifiée par la concordance de ses deux valeurs.

**Commande** : `uv run python outils/sondes_publiees.py <sonde>|toutes [--processus N]`. Les
trajectoires sont réparties par processus et rendues dans un ordre fixe : la sortie ne dépend pas de N.
Code de sortie : 0 si chaque verdict est tenu et chaque grandeur macroscopique comparée reproduite, 1
sinon, 2 si la mesure est interrompue.

**Couplage déclaré** : l'outil charge par leur chemin des modules de `tests/invariants/`
(`socle_partiel.py`, `test_socle_complet.py`, `bornes_sous_chocs.py`) et la comparaison à l'arrondi
publié de `outils/mesures_publiees_241_252.py` (qui charge à son tour l'outil et le module de S1) ;
`rejouer` recopie l'ordre des opérations du noyau. Un renommage dans ces modules ou un changement
d'ordre du noyau fait échouer la sonde, non passer.
"""

from __future__ import annotations

import argparse
import contextlib
import dataclasses
import functools
import importlib.util
import math
import os
import statistics
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

from nations.assemblage import socle as assemblage
from nations.blocs import finances_publiques as bloc_9
from nations.moteur import formes_stationnaires
from nations.moteur import ordonnanceur as ordo
from nations.moteur.diagnostics import ArretMoteur, RefusDuMoteur
from nations.moteur.parametres import varier
from nations.moteur.phases import PHASES
from nations.noyau import catalogue as cat
from nations.noyau import identites as idt
from nations.noyau.diagnostics import ArretNoyau, DefautComptable
from nations.scenarios import stationnaire as resolveur

RACINE = Path(__file__).resolve().parents[1]
INVARIANTS = RACINE / "tests" / "invariants"

POINTS_PI = (0.0, 0.02, 0.10)
PUBLICATION, EN_VIGUEUR = "publication", "en vigueur"
BANCS = (PUBLICATION, EN_VIGUEUR)
LAMBDA_E_PUBLICATION = 0.2  # table aux commits cb5232e, 7308485 et 6abbba8
ETA_D_PUBLICATION = 0.0  # H4 d'avant la décision M54 (#340)
PHI_B_PUBLICATION = 0.0  # E3 d'avant le rappel de dette (M53, #338)
ETA = 1e-6  # seuil relatif d'un pas plafonné (P364)
U = 2.0 ** -53  # unité d'arrondi de la double précision
PAS_LONG, PAS_COURT, PAS_REFUS = 720, 120, 240
PAS_DU_CHOC = range(12)
BANC_195, VOLET_2 = "banc de #195", "volet 2 de #154"
CONFIGURATIONS = tuple(
    (nom, theta_Tr, pi) for nom, thetas in ((BANC_195, (0.35, 0.4)), (VOLET_2, (0.2, 0.3)))
    for theta_Tr in thetas for pi in POINTS_PI)
PAS_RATES = {BANC_195: range(5, 8), VOLET_2: PAS_DU_CHOC}
# Refus attendus du moteur en vigueur dans la fenêtre du rejeu : bloc investissement, phase 5, ti = 0
# (#247), pas par configuration. Vide depuis #340 : sous l'épargne sensible au taux, le banc de #195 à
# θ_Tr = 0,4 va au bout des 120 pas (avant : arrêts aux pas 114, 113 et 114). Arrêt repoussé, non supprimé (#143).
ARRETS_CONNUS: dict[tuple[str, str, float, float], int] = {}

# Formes de E8 (historique, rang 2 de la ligne 14 ter, § 3), signature de `encaisse_visee`. « RD des
# sondes » : sans le terme max(0 ; −Π^CB) de la forme exécutée, notée « moteur ».
ANTERIEURE, MOTEUR = "antérieure", "moteur"
FORMES_E8 = {
    ANTERIEURE: lambda nu, G, Tr, iB, Pi, Gv, Gp, Tl, Te: nu * (G + Tr + iB),
    "D": lambda nu, G, Tr, iB, Pi, Gv, Gp, Tl, Te: nu * (G + Tr + max(iB, 0.0)),
    "A": lambda nu, G, Tr, iB, Pi, Gv, Gp, Tl, Te: nu * (Gv + Tl + iB),
    "AD": lambda nu, G, Tr, iB, Pi, Gv, Gp, Tl, Te: nu * (Gv + Tl + max(iB, 0.0)),
    "R": lambda nu, G, Tr, iB, Pi, Gv, Gp, Tl, Te: nu * (G + Tr + iB + (Gv - Gp) + (Tl - Te)),
    "RD des sondes": lambda nu, G, Tr, iB, Pi, Gv, Gp, Tl, Te: (
        nu * (G + Tr + max(iB, 0.0) + (Gv - Gp) + (Tl - Te))),
    MOTEUR: bloc_9.encaisse_visee,
}
T1, T1_PRIME, T2 = "T1", "T1'", "T2"

# Famille de #195, à l'échelle de la banque centrale (ADR 0017, Contexte, point 2 ; rang 1a) :
# (règle, objet) des instances, l'objet étant celui de `rejouer`.
FAMILLE_195 = frozenset({
    (idt.CLOTURE_POSTE.nom, "M_G"), (idt.VARIATION_MONNAIE_CENTRALE.nom, "20"),
    (idt.VARIATION_MONNAIE_CENTRALE.nom, "pas"), (idt.TOLERANCE_CUMULEE.nom, "banque_centrale")})
POSTES_DE_LA_BANQUE_CENTRALE = ("M_G", "Res", "L_CB")
MARQUE_ARRONDI = " (arrondi, plateforme de référence)"


# --------------------------------------------------------------------------
# Chargement et comparaison
# --------------------------------------------------------------------------


def _charger(nom: str, chemin: Path):
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[nom]
        raise
    return module


def _mp():
    """`outils/mesures_publiees_241_252.py` : comparaison à l'arrondi publié (`Chiffre`)."""
    return _charger("mesures_publiees_241_252", RACINE / "outils" / "mesures_publiees_241_252.py")


@functools.cache
def modules():
    """(socle partiel, outils du socle complet, aides de bornes), chargés par leur chemin."""
    return (_charger("socle_partiel", INVARIANTS / "socle_partiel.py"),
            _charger("sondes_socle_complet", INVARIANTS / "test_socle_complet.py"),
            _charger("bornes_sous_chocs", INVARIANTS / "bornes_sous_chocs.py"))


def decimal(libelle, publie, x):
    return _mp().chiffre_decimal(libelle, publie, x, lapack=False)


def scientifique(libelle, publie, x):
    return _mp().chiffre_scientifique(libelle, publie, x, lapack=False)


def texte(libelle, publie, mesure):
    return _mp().chiffre_texte(libelle, publie, mesure, lapack=False)


def arrondi(chiffre):
    """Grandeur de pur arrondi : comparée et publiée, sans effet sur le code de sortie."""
    return dataclasses.replace(chiffre, libelle=chiffre.libelle + MARQUE_ARRONDI)


def verdict(libelle, exceptions):
    """« tenu » si la liste des exceptions est vide."""
    return texte(f"verdict : {libelle}", "tenu",
                 "tenu" if not exceptions else f"non tenu : {list(exceptions)}")


def information(libelle, mesure, motif="banc en vigueur"):
    return _mp().Chiffre(libelle, motif, mesure, mesure, True, False, compare=False)


def pour_cent(pi: float) -> str:
    return f"π* = {100 * pi:g} %"


# --------------------------------------------------------------------------
# Trajectoires
# --------------------------------------------------------------------------


@contextlib.contextmanager
def substituer(objet, **attributs):
    """Attributs de module remplacés en mémoire le temps du bloc, puis rétablis."""
    anciens = {nom: getattr(objet, nom) for nom in attributs}
    try:
        for nom, valeur in attributs.items():
            setattr(objet, nom, valeur)
        yield
    finally:
        for nom, valeur in anciens.items():
            setattr(objet, nom, valeur)


def _facteurs_anterieurs(n_a, g_pr, g_N, pi):
    """`stationnaire.facteurs` avant 0e5f1ff (#233) : racine n_a-ième des produits."""
    g = (1 + g_pr) * (1 + g_N) - 1
    Pp, Gam = (1 + pi) ** (1 / n_a), ((1 + g) * (1 + pi)) ** (1 / n_a)
    return resolveur.Facteurs(g=g, Gr=(1 + g) ** (1 / n_a), Pp=Pp, Gam=Gam, gam=Gam - 1, pis=Pp - 1)


def _rho_IN_anterieur(n_a, sigma, g_pr, g_N, pi):
    f = _facteurs_anterieurs(n_a, g_pr, g_N, pi)
    return 1 / (1 + (f.Pp - 1) * (1 + n_a * sigma / (1 + n_a * sigma * (f.Gr - 1))))


def _rho_K_anterieur(n_a, delta, g_pr, g_N, pi):
    f = _facteurs_anterieurs(n_a, g_pr, g_N, pi)
    return (n_a * (f.Gr - 1) + delta) / (n_a * (f.Gam - 1) + delta)


@contextlib.contextmanager
def resolveur_du_banc(banc: str):
    """Contexte où le résolveur de l'état initial est celui du banc : formes remplacées dans leur
    module, où `formes_sans_rappel` les lit, et dans le résolveur, qui les réexporte au script."""
    if banc != PUBLICATION:
        yield
        return
    formes = {"facteurs": _facteurs_anterieurs, "rho_IN": _rho_IN_anterieur,
              "rho_K": _rho_K_anterieur}
    with substituer(formes_stationnaires, **formes), substituer(resolveur, **formes):
        yield


def sentier(banc: str, pi: float):
    socle = modules()[0]
    if banc == PUBLICATION:
        return socle.sentier(pi, lambda_e=LAMBDA_E_PUBLICATION, eta_D=ETA_D_PUBLICATION, phi_b=PHI_B_PUBLICATION)
    return socle.sentier(pi)


def derouler(banc, pi, nb_pas, *, modifier=None, varsigma_B=None, varsigma_L=None, forme=MOTEUR):
    """(relevé par phase, état initial, arrêt ou None) : `nb_pas` pas du socle complet sous `banc`,
    E8 sous `forme`, table du bloc 9 rendue par `modifier(t, table)`."""
    socle, sc, _ = modules()
    with resolveur_du_banc(banc):
        s = sentier(banc, pi)
        tables, initial = socle.parametres_du_sentier(s), socle.etat_initial(s)
    blocs = sc.blocs(socle, None if modifier is None else sc.bloc_9_compose(modifier))
    if banc == PUBLICATION:
        bc = sc.bloc_8_compose(sc.taux_neutre_suivant_arithmetique)
        blocs = tuple(bc if b.declaration.radical == "banque_centrale" else b for b in blocs)
    o = ordo.assembler(PHASES, blocs, tables, assemblage.ENTREES_DU_SOCLE)
    releve, arret = sc.ReleveParPhase(), None

    def programme(t):
        return assemblage.entrees_du_tour(
            varsigma_L=0.0 if varsigma_L is None else varsigma_L(t),
            varsigma_B=0.0 if varsigma_B is None else varsigma_B(t))
    with substituer(bloc_9, encaisse_visee=FORMES_E8[forme]):
        try:
            assemblage.derouler(initial, nb_pas, o, releve, programme)
        except (ArretNoyau, ArretMoteur) as e:
            arret = e
    return releve, initial, arret


def derouler_configuration(banc, nom, theta_Tr, pi, nb_pas=PAS_COURT, forme=MOTEUR):
    """Une des douze configurations de `CONFIGURATIONS`."""
    return derouler(banc, pi, nb_pas, modifier=lambda t, table: varier(table, theta_Tr=theta_Tr),
                    varsigma_B=lambda t: 1.0 if t in PAS_RATES[nom] else 0.0, forme=forme)


@contextlib.contextmanager
def relever_les_identites():
    """Liste des instances contrôlées (t, phase, règle, objet, r, S, F), dans l'ordre du noyau ; le
    contrôle du noyau reste appliqué."""
    instances = []
    origine = idt.verifier_identites

    def espion(regle, residus, echelles, objets, epsilon, flux_bruts, *, t, phase):
        for r, s, o in zip(residus, echelles, objets, strict=True):
            instances.append((t, phase, regle.nom, o, r, s, flux_bruts(o)))
        return origine(regle, residus, echelles, objets, epsilon, flux_bruts, t=t, phase=phase)
    with substituer(idt, verifier_identites=espion):
        yield instances


@contextlib.contextmanager
def regle_anterieure():
    """Règle d'avant M35 : |r| ≤ ε S, identité cumulée jugée sur son niveau."""
    def dans_la_tolerance(residu, echelle, epsilon, flux_bruts, objet):
        return abs(residu) <= epsilon * echelle

    def verifier_tolerance_cumulee(niveau, niveau_ouverture, echelle, epsilon, flux_bruts, *, t,
                                   secteur):
        return idt.verifier_identite(niveau, echelle, epsilon, idt.TOLERANCE_CUMULEE, flux_bruts,
                                     t=t, phase="9", secteur=secteur)
    with substituer(idt, dans_la_tolerance=dans_la_tolerance,
                    verifier_tolerance_cumulee=verifier_tolerance_cumulee):
        yield


def resume_de_l_arret(arret):
    """Champs d'un arrêt utiles aux verdicts (valeurs simples, transmises entre processus)."""
    if arret is None:
        return None
    champs = ("t", "phase", "regle", "secteur", "ligne", "terme", "moyen", "residu", "echelle",
              "etape", "bloc", "nom")
    return {"type": type(arret).__name__, "texte": str(arret),
            **{c: getattr(arret, c, None) for c in champs}}


def _est_comptable(arret) -> bool:
    return arret is not None and arret["type"] == DefautComptable.__name__


def repartir(fonction, cas, processus: int) -> list:
    """Résultats de `fonction(*c)` dans l'ordre de `cas`, quel que soit le nombre de processus."""
    if processus == 1:
        return [fonction(*c) for c in cas]
    with ProcessPoolExecutor(processus) as executeur:
        return list(executeur.map(fonction, *zip(*cas, strict=True)))


# --------------------------------------------------------------------------
# masquage, desserrement
# --------------------------------------------------------------------------

PAS_DU_MASQUAGE = 8


def mesurer_masquage(banc):
    with relever_les_identites() as instances:
        releve, _, arret = derouler_configuration(banc, VOLET_2, 0.3, 0.02, PAS_DU_MASQUAGE + 1)
    du_pas = [i for i in instances if i[0] == PAS_DU_MASQUAGE]
    poste = [i for i in du_pas if i[2] == idt.CLOTURE_POSTE.nom and i[3][2] == "M_G"
             and i[1] in ("6", "7", "8a", "8b", "8c")]
    colonne = [i for i in du_pas if i[2] == idt.SOMME_COLONNE.nom and i[3][0] == "banque_centrale"
               and i[1] == "6"]
    return poste, colonne, resume_de_l_arret(arret)


def masquage(processus):
    eps = modules()[1].EPS
    lignes = []
    for banc, (poste, colonne, arret) in zip(
            BANCS, repartir(mesurer_masquage, [(b,) for b in BANCS], processus), strict=True):
        S = poste[0][5] if poste else math.nan
        F = max((i[6] for i in poste), default=math.nan)
        F_col = colonne[0][6] if colonne else math.nan
        nom = f"[{banc}] pas {PAS_DU_MASQUAGE}"
        if banc == PUBLICATION:
            lignes += [
                arrondi(scientifique(f"{nom}, S^CB, u.m.", ("1,39", -17), S)),
                decimal(f"{nom}, F, clôture de M^G, phases 6 à 8c, u.m.", "0,339", F),
                scientifique(f"{nom}, seuil ε F, clôture de M^G, u.m.", ("3,4", -13), eps * F),
                arrondi(scientifique(f"{nom}, seuil ε F rapporté à S^CB", ("2,4", 4), eps * F / S)),
                decimal(f"{nom}, F, somme de colonne de la banque centrale, phase 6, u.m.", "0,678",
                        F_col),
                scientifique(f"{nom}, seuil ε F, somme de colonne, u.m.", ("6,8", -13), eps * F_col)]
        else:
            lignes += [information(f"{nom}, S^CB, u.m.", f"{S:.4e}"),
                       information(f"{nom}, F et seuil ε F, clôture de M^G, u.m.",
                                   f"{F:.6f} ; {eps * F:.4e}"),
                       information(f"{nom}, seuil ε F rapporté à S^CB", f"{eps * F / S:.4e}"),
                       information(f"{nom}, F et seuil ε F, somme de colonne, phase 6, u.m.",
                                   f"{F_col:.6f} ; {eps * F_col:.4e}")]
        fautes = [i for i in poste if not abs(i[4]) <= eps * (i[5] + i[6])]
        if arret is not None or len(poste) != 5 or not S <= ETA * F:
            fautes.append((arret, len(poste), S, F))
        lignes.append(verdict(f"{nom}, S^CB effondrée devant F ; clôtures de M^G dans ε (S + F), sans "
                              "arrêt", fautes))
    lignes.append(decimal("rapport du seuil ε F au plancher d'arrondi u F, ε/u", "9007", eps / U))
    return lignes


def mesurer_desserrement(banc, pi):
    eps = modules()[1].EPS
    with relever_les_identites() as instances:
        _, _, arret = derouler(banc, pi, PAS_LONG)
    poste = [i for i in instances if i[2] == idt.CLOTURE_POSTE.nom and i[3][2] == "M_G"]
    return (statistics.median((i[5] + i[6]) / i[5] for i in poste) if poste else math.nan, len(poste),
            max((abs(i[4]) / (eps * i[5]) for i in poste), default=math.nan), len(instances),
            sum(not abs(i[4]) <= eps * i[5] for i in instances), resume_de_l_arret(arret))


def desserrement(processus):
    cas = [(b, pi) for b in BANCS for pi in POINTS_PI]
    mesures = dict(zip(cas, repartir(mesurer_desserrement, cas, processus), strict=True))
    lignes = []
    for banc in BANCS:
        for pi, publie in zip(POINTS_PI, ("1,867", "1,859", "1,823"), strict=True):
            mediane, n, _, _, _, _ = mesures[(banc, pi)]
            libelle = f"[{banc}] médiane de (S + F)/S, clôture de M^G, {pour_cent(pi)}, {n} instances"
            lignes.append(decimal(libelle, publie, mediane) if banc == PUBLICATION
                          else information(libelle, f"{mediane:.6f}"))
        pire = max(mesures[(banc, pi)][2] for pi in POINTS_PI)
        libelle = f"[{banc}] plus grand |r|/(ε S), clôture de M^G, trois cibles"
        lignes.append(arrondi(scientifique(libelle, ("1,1", -4), pire)) if banc == PUBLICATION
                      else information(libelle, f"{pire:.4e}"))
        total = sum(mesures[(banc, pi)][3] for pi in POINTS_PI)
        lignes.append(verdict(
            f"[{banc}] sans choc, {PAS_LONG} pas, aucune des {total} instances n'a besoin de F",
            [(pi, mesures[(banc, pi)][4:]) for pi in POINTS_PI if mesures[(banc, pi)][4:] != (0, None)]))
    return lignes


# --------------------------------------------------------------------------
# rejeu-exact
# --------------------------------------------------------------------------


class Operandes:
    """Décompte des opérandes élémentaires d'une somme : nombre `n` et somme `f` des valeurs
    absolues ; addition et soustraction cumulent, chaque chaîne de calcul comptant les siens."""

    __slots__ = ("f", "n")

    def __init__(self, n, f):
        self.n, self.f = n, f

    def __add__(self, autre):
        return Operandes(self.n + autre.n, self.f + autre.f)

    __sub__ = __add__

    def __neg__(self):
        return self


# Arithmétiques du rejeu : (conversion d'un flottant, zéro, produit d'un coefficient et d'un montant).
FLOTTANTE = (lambda x: x, 0.0, lambda c, x: c * x)
EXACTE = (Fraction, Fraction(0), lambda c, x: Fraction(c) * x)
DECOMPTE = (lambda x: Operandes(1, abs(x)), Operandes(0, 0.0), lambda c, x: x)


def _somme(valeurs, zero):
    total = zero
    for v in valeurs:
        total = total + v
    return total


def _ajouter(cumuls, cle, x):
    cumuls[cle] = cumuls[cle] + x if cle in cumuls else x


def rejouer(ouverture, v_flux, clotures, arithmetique):
    """Rejeu d'un pas dans l'ordre du noyau (`GrandLivre._executer`, `_couche_noyau`) : résidus des
    identités [(phase, règle, objet, r)], positions et V^flux de clôture. `ouverture` : positions ;
    `clotures` : (phase, montants exécutés) du pas. Seule l'arithmétique change d'un rejeu à l'autre."""
    conv, zero, fois = arithmetique
    positions = {q: conv(x) for q, x in ouverture.items()}
    au_debut = dict(positions)
    v_ouverture = {s: conv(x) for s, x in v_flux.items()}
    cumul = dict.fromkeys(positions, zero)
    executes = {l.identifiant: {t.nom: zero for t in l.termes} for l in cat.LIGNES}
    residus = []

    def valeur_nette(secteur):
        return _somme((fois(c, positions[q]) for q, c in cat.POSTES_DU_BILAN[secteur]), zero)

    def porte(signes_et_montants, variations, rang, postes):
        # Une signature nulle n'apporte aucun opérande.
        recompose = _somme((fois(s[rang], m) for s, m in signes_et_montants if s[rang]), zero)
        return recompose - _somme((variations[q] for q in postes if q in variations), zero)

    niveaux = {s: valeur_nette(s) - v_ouverture[s] for s in cat.SECTEURS}
    for phase, montants in clotures:
        lignes = cat.LIGNES_DE_LA_PHASE[phase]
        if not lignes:
            continue
        montants = {identifiant: dict(termes) for identifiant, termes in montants}
        debut = dict(positions)
        colonnes = dict.fromkeys(cat.COLONNES, zero)
        regles = {t.poste_regle: zero for l in cat.CONTREPARTIES for t in l.termes}
        r_ligne, r_m, r_h = [], [], []

        def relever_la_ligne(identifiant, cellules, signes_et_montants, variations, _r=(r_ligne, r_m, r_h)):
            _r[0].append((identifiant, _somme(cellules.values(), zero)))
            _r[1].append((identifiant, porte(signes_et_montants, variations, 0, cat.POSTES_MONNAIE)))
            _r[2].append((identifiant, porte(signes_et_montants, variations, 1,
                                             cat.POSTES_MONNAIE_CENTRALE)))
        for ligne in lignes:
            if ligne.proposant is None:
                continue
            x_par_terme = {t.nom: conv(montants[ligne.identifiant][t.nom]) for t in ligne.termes}
            executes[ligne.identifiant] = x_par_terme
            cellules, mouvements = {}, {}
            for t in ligne.termes:
                x = x_par_terme[t.nom]
                _ajouter(cellules, t.colonne_plus, x)
                _ajouter(cellules, t.colonne_moins, -x)
                for q, c in t.variations + t.reglement:
                    positions[q] = positions[q] + fois(c, x)
                    cumul[q] = cumul[q] + fois(c, x)
                for q, c in t.reglement:
                    _ajouter(mouvements, q, fois(c, x))
            relever_la_ligne(ligne.identifiant, cellules,
                             [(ligne.signature, _somme(x_par_terme.values(), zero))], mouvements)
            for colonne, x in cellules.items():
                colonnes[colonne] = colonnes[colonne] + x
            for q, m in mouvements.items():
                regles[q] = regles[q] + m
        for ligne in cat.CONTREPARTIES:
            cellules, signes_et_montants, variations = {}, [], {}
            for t in ligne.termes:
                m = regles[t.poste_regle]
                signes_et_montants.append((cat.SIGNATURE_DU_MOYEN[t.poste_regle], m))
                variations[t.poste_regle] = positions[t.poste_regle] - debut[t.poste_regle]
                _ajouter(cellules, t.colonne_plus, m)
                _ajouter(cellules, t.colonne_moins, -m)
                colonnes[t.colonne_plus] = colonnes[t.colonne_plus] + m
                colonnes[t.colonne_moins] = colonnes[t.colonne_moins] - m
            relever_la_ligne(ligne.identifiant, cellules, signes_et_montants, variations)
        par_secteur = {s: _somme((colonnes[c] for c in cat.COLONNES if cat.SECTEUR_DE_COLONNE[c] == s),
                                 zero) for s in cat.SECTEURS}
        residus += [(phase, idt.SOMME_LIGNE.nom, *r) for r in r_ligne]
        residus += [(phase, idt.SOMME_COLONNE.nom, s, r) for s, r in par_secteur.items()]
        residus += [(phase, idt.CLOTURE_POSTE.nom, q, positions[q] - (au_debut[q] + cumul[q]))
                    for q in cat.NOMS_POSTES]
        residus += [(phase, idt.VARIATION_MONNAIE.nom, *r) for r in r_m]
        residus += [(phase, idt.VARIATION_MONNAIE_CENTRALE.nom, *r) for r in r_h]
    resultats = dict.fromkeys(cat.SECTEURS, zero)
    for ligne in (l for l in cat.LIGNES if l.resultat):
        for s in cat.SECTEURS:
            colonne = cat.COLONNE_DE_RESULTAT[s]
            cellule = [fois(1.0 if t.colonne_plus == colonne else -1.0, executes[ligne.identifiant][t.nom])
                       for t in ligne.termes if colonne in (t.colonne_plus, t.colonne_moins)]
            if cellule:
                resultats[s] = resultats[s] + _somme(cellule, zero)
    v_suivant = {s: v_ouverture[s] + resultats[s] for s in cat.SECTEURS}
    residus += [("9", idt.TOLERANCE_CUMULEE.nom, s, (valeur_nette(s) - v_suivant[s]) - niveaux[s])
                for s in cat.SECTEURS]
    du_pas = [(l.signature, _somme(executes[l.identifiant].values(), zero))
              for l in cat.LIGNES if not l.contrepartie]
    variations = {q: positions[q] - au_debut[q] for q in cat.POSTES_MONNAIE + cat.POSTES_MONNAIE_CENTRALE}
    residus += [("9", idt.VARIATION_MONNAIE.nom, "pas", porte(du_pas, variations, 0, cat.POSTES_MONNAIE)),
                ("9", idt.VARIATION_MONNAIE_CENTRALE.nom, "pas",
                 porte(du_pas, variations, 1, cat.POSTES_MONNAIE_CENTRALE))]
    return residus, positions, v_suivant


def gamma(k: int) -> float:
    return k * U / (1.0 - k * U)


def part_de_la_borne(erreur: float, n: int, f: float) -> float:
    """erreur/(γ_{n−1} f) ; une erreur non nulle devant une borne nulle vaut l'infini."""
    if erreur == 0.0:
        return 0.0
    borne = gamma(n - 1) * f
    return erreur / borne if borne > 0.0 else math.inf


def _positions_et_v_flux(etat):
    return ({q: getattr(etat, q) for q in cat.NOMS_POSTES},
            {s: getattr(etat, cat.VALEUR_NETTE_FLUX[s]) for s in cat.SECTEURS})


def mesurer_rejeu(banc, nom, theta_Tr, pi, nb_pas=PAS_COURT):
    """Rejeu des pas clos d'une configuration. `borne` et `borne_195` : plus grande erreur rapportée à
    γ_{N−1} F (opérandes élémentaires), toutes identités et famille de #195 ; `borne_spec` : rapportée
    à 2 γ_{N'−1} (S + F), F du noyau, N' moitié supérieure du décompte, au plus le nombre d'opérandes
    du plus long membre (lecture stricte)."""
    with relever_les_identites() as instances:
        releve, etat, arret = derouler_configuration(
            banc, nom, theta_Tr, pi, nb_pas, forme=ANTERIEURE if banc == PUBLICATION else MOTEUR)
    par_pas = {}
    for i in instances:
        par_pas.setdefault(i[0], []).append(i)
    m = {"pas": len(releve.pas), "instances": 0, "bit": 0, "exact_non_nul": 0,
         "borne": 0.0, "borne_195": 0.0, "borne_spec": 0.0, "arret": resume_de_l_arret(arret)}
    for p, clotures in zip(releve.pas, releve.clotures, strict=True):
        ouverture = _positions_et_v_flux(etat)
        etat = p["etat"]
        flottants, positions, v_flux = rejouer(*ouverture, clotures, FLOTTANTE)
        exacts = rejouer(*ouverture, clotures, EXACTE)[0]
        operandes = rejouer(*ouverture, clotures, DECOMPTE)[0]
        cloture = _positions_et_v_flux(etat)
        m["bit"] += sum(rejoue[c].hex() != reel[c].hex() for rejoue, reel in
                        zip((positions, v_flux), cloture, strict=True) for c in reel)
        for f, e, n, i in zip(flottants, exacts, operandes, par_pas[p["t"]], strict=True):
            r, exact, decompte, S, F = f[3], e[3], n[3], i[5], i[6]
            erreur = float(abs(Fraction(r) - exact))
            m["instances"] += 1
            m["bit"] += (f[0], f[1], r.hex()) != (i[1], i[2], i[4].hex())
            m["exact_non_nul"] += exact != 0
            part = part_de_la_borne(erreur, decompte.n, decompte.f)
            m["borne"] = max(m["borne"], part)
            if (e[1], e[2]) in FAMILLE_195:
                m["borne_195"] = max(m["borne_195"], part)
            m["borne_spec"] = max(m["borne_spec"],
                                  part_de_la_borne(erreur, (decompte.n + 1) // 2, 2.0 * (S + F)))
    return m


def _fenetre_attendue(banc, configuration, pas: int, arret) -> bool:
    """Vrai si la configuration a déroulé `PAS_COURT` pas sans arrêt, ou, pour celles de
    `ARRETS_CONNUS`, si elle s'arrête sur ce refus et à ce pas : un autre arrêt, un autre pas ou un
    refus disparu est un défaut."""
    t = ARRETS_CONNUS.get((banc, *configuration))
    if t is None:
        return arret is None and pas == PAS_COURT
    return (arret is not None and pas == arret["t"] == t and arret["type"] == RefusDuMoteur.__name__
            and (arret["etape"], arret["bloc"], arret["nom"]) == ("5", "investissement", "ti"))


def _libelle_de_la_fenetre(banc) -> str:
    """Libellé du verdict sur les pas clos ; décomptes, configurations et pas tirés d'`ARRETS_CONNUS`."""
    connus = {c[1:]: t for c, t in ARRETS_CONNUS.items() if c[0] == banc}
    clos, total = f"[{banc}] {PAS_COURT} pas clos et rejoués dans", len(CONFIGURATIONS)
    if not connus:
        return f"{clos} chacune des {total} configurations, sans arrêt"
    familles = " ; ".join(dict.fromkeys(f"{c[0]}, θ_Tr = {c[1]:g}".replace(".", ",") for c in connus))
    return (f"{clos} {total - len(connus)} configurations sur {total} ; les {len(connus)} autres ({familles}) "
            f"arrêtées par le refus connu de #247, au pas attendu ({', '.join(map(str, connus.values()))})")


def rejeu_exact(processus):
    cas = [(b, *c) for b in BANCS for c in CONFIGURATIONS]
    mesures = dict(zip(cas, repartir(mesurer_rejeu, cas, processus), strict=True))
    lignes = []
    for banc in BANCS:
        les_douze = {c[1:]: m for c, m in mesures.items() if c[0] == banc}
        pas, instances = (sum(m[q] for m in les_douze.values()) for q in ("pas", "instances"))
        if banc == PUBLICATION:
            lignes += [
                texte(f"[{banc}] pas rejoués", "1440", str(pas)),
                information(f"[{banc}] instances contrôlées par le noyau et rejouées", str(instances),
                            "publié 180 000, composition non décrite")]
        else:
            lignes += [information(f"[{banc}] pas et instances rejoués", f"{pas} ; {instances}")]
        # Un moteur arrêté laisse moins de pas à rejouer : sans ce verdict, les suivants porteraient
        # sur les seuls pas clos (#331).
        lignes.append(information(f"[{banc}] arrêts du moteur pendant le rejeu", " ; ".join(
            f"{c[0]}, θ_Tr = {c[1]:g}, {pour_cent(c[2])} : {_arret_publie(m['arret'])}"
            for c, m in les_douze.items() if m["arret"] is not None) or "aucun", "détail"))
        lignes.append(verdict(
            _libelle_de_la_fenetre(banc),
            [(c, m["pas"], m["arret"]) for c, m in les_douze.items()
             if not _fenetre_attendue(banc, c, m["pas"], m["arret"])]))
        for cle, libelle in (("bit", "rejeu flottant égal au bit au noyau sur les pas clos"),
                             ("exact_non_nul", f"aucun résidu exact non nul sur les pas clos, {instances} instances")):
            lignes.append(verdict(f"[{banc}] {libelle}", [(c, m[cle]) for c, m in les_douze.items()
                                                          if m[cle] != 0]))
        for cle, famille, bancs, publie in (
                ("borne", "douze configurations", (BANC_195, VOLET_2), "0,157 à 0,198"),
                ("borne", BANC_195, (BANC_195,), "0,073 à 0,119 si « famille » désigne ce banc"),
                ("borne", VOLET_2, (VOLET_2,), None),
                ("borne_195", "identités de la famille de #195", (BANC_195, VOLET_2),
                 "0,073 à 0,119 si « famille » désigne ces identités")):
            parts = [m[cle] for c, m in les_douze.items() if c[0] in bancs]
            motif = ("banc en vigueur" if banc == EN_VIGUEUR else "aucun chiffre publié" if publie is None
                     else f"publié {publie}, non reproduit, définition d'origine perdue")
            lignes.append(arrondi(information(
                f"[{banc}] erreur flottante rapportée à γ_{{N−1}} F, maximum par configuration, {famille}",
                f"{min(parts):.4f} à {max(parts):.4f}", motif)))
        pire = max(m["borne_spec"] for m in les_douze.values())
        lignes.append(verdict(f"[{banc}] |r| ≤ 2 γ_{{N−1}} (S + F) sur chaque instance des pas clos (au plus "
                              f"{pire:.3f} fois la borne)", [pire] if not pire <= 1.0 else []))
    return lignes


# --------------------------------------------------------------------------
# ancienne-regle
# --------------------------------------------------------------------------


def mesurer_regles(banc, nom, theta_Tr, pi):
    """Arrêts d'une configuration sous la règle antérieure, puis sous la règle en vigueur."""
    forme = ANTERIEURE if banc == PUBLICATION else MOTEUR
    with regle_anterieure():
        ancien = derouler_configuration(banc, nom, theta_Tr, pi, forme=forme)[2]
    nouveau = derouler_configuration(banc, nom, theta_Tr, pi, forme=forme)[2]
    return resume_de_l_arret(ancien), resume_de_l_arret(nouveau)


def _est_de_la_banque_centrale(a) -> bool:
    """Défaut comptable au bilan de la banque centrale : poste qu'elle porte (M^G, Res, L^CB), secteur,
    ou porte d'une ligne dont elle est partie."""
    if not _est_comptable(a):
        return False
    if a["regle"] == idt.CLOTURE_POSTE.nom:
        return a["terme"] in POSTES_DE_LA_BANQUE_CENTRALE
    if a["secteur"] is not None or a["ligne"] is None:
        return a["secteur"] == "banque_centrale"
    return any("banque_centrale" in (t.secteur_plus, t.secteur_moins)
               for t in cat.LIGNE[a["ligne"]].termes)


def _objet_de_l_arret(a):
    return {idt.CLOTURE_POSTE.nom: f"clôture de {a['terme']}",
            idt.TOLERANCE_CUMULEE.nom: "identité cumulée"}.get(a["regle"], a["regle"])


def _arret_publie(a):
    if a is None:
        return "aucun arrêt"
    if not _est_comptable(a):
        return f"{a['type']}, pas {a['t']}"
    return (f"pas {a['t']}, phase {a['phase']}, {_objet_de_l_arret(a)}, r = {a['residu']:.3e}, "
            f"S = {a['echelle']:.3e}")


def ancienne_regle(processus):
    cas = [(b, *c) for b in BANCS for c in CONFIGURATIONS]
    mesures = dict(zip(cas, repartir(mesurer_regles, cas, processus), strict=True))
    lignes = []
    for c in cas:
        lignes.append(information(f"[{c[0]}] {c[1]}, θ_Tr = {c[2]:g}, {pour_cent(c[3])}, règle antérieure",
                                  _arret_publie(mesures[c][0]), "détail"))
    ancien = {c[1:]: a for c, (a, _) in mesures.items() if c[0] == PUBLICATION}
    banc = {c[1:]: a for c, a in ancien.items() if c[0] == BANC_195 and _est_comptable(a)}
    volet = {c[1:]: a for c, a in ancien.items() if c[0] == VOLET_2 and _est_comptable(a)}
    exemple = ancien[(BANC_195, 0.35, 0.02)]
    r_exemple, s_exemple = ((abs(exemple["residu"]), exemple["echelle"]) if _est_comptable(exemple)
                            else (math.nan, math.nan))
    residus = [abs(a["residu"]) for a in volet.values()]
    echelles = [a["echelle"] for a in volet.values()]
    pas = sorted(a["t"] for a in volet.values())
    objets = [_objet_de_l_arret(a) for a in volet.values()]
    # La règle antérieure jugeait de l'arrondi : tout ce qu'elle arrête en dépend.
    lignes += [arrondi(c) for c in (
        texte("banc de #195, règle antérieure, configurations arrêtées", "5 sur 6", f"{len(banc)} sur 6"),
        texte("banc de #195, règle antérieure, pas et objet des arrêts", "pas 8, identité cumulée",
              " ; ".join(sorted({f"pas {a['t']}, {_objet_de_l_arret(a)}" for a in banc.values()}))),
        texte("banc de #195, règle antérieure, θ_Tr = 0,35, π* = 0", "aucun arrêt",
              _arret_publie(ancien[(BANC_195, 0.35, 0.0)])),
        scientifique("banc de #195, exemple (0,35 ; 2 %), |résidu|, u.m.", ("1,110", -16),
                     r_exemple),
        scientifique("banc de #195, exemple (0,35 ; 2 %), S^CB, u.m.", ("3,122", -5), s_exemple),
        scientifique("banc de #195, exemple (0,35 ; 2 %), |résidu|/S^CB", ("3,56", -12),
                     r_exemple / s_exemple),
        texte("volet 2 de #154, règle antérieure, configurations arrêtées", "6 sur 6",
              f"{len(volet)} sur 6"),
        texte("volet 2 de #154, règle antérieure, pas des arrêts", "2 à 5",
              f"{pas[0]} à {pas[-1]}" if pas else "aucun"),
        texte("volet 2 de #154, règle antérieure, objets des arrêts",
              "4 clôtures de M_G, 2 identités cumulées",
              f"{objets.count('clôture de M_G')} clôtures de M_G, "
              f"{objets.count('identité cumulée')} identités cumulées"),
        scientifique("volet 2 de #154, règle antérieure, plus petite S^CB d'arrêt, u.m.", ("8,05", -9),
                     min(echelles, default=math.nan)),
        scientifique("volet 2 de #154, règle antérieure, plus grande S^CB d'arrêt, u.m.", ("2,90", -5),
                     max(echelles, default=math.nan)),
        scientifique("volet 2 de #154, règle antérieure, plus petit |résidu| d'arrêt, u.m.", ("7", -18),
                     min(residus, default=math.nan)),
        scientifique("volet 2 de #154, règle antérieure, plus grand |résidu| d'arrêt, u.m.",
                     ("4,4", -17), max(residus, default=math.nan)))]
    for b in BANCS:
        du_banc = {c[1:]: m for c, m in mesures.items() if c[0] == b}
        par_famille = {nom: sum(_est_comptable(a) for c, (a, _) in du_banc.items() if c[0] == nom)
                       for nom in (BANC_195, VOLET_2)}
        lignes += [
            verdict(f"[{b}] la règle antérieure arrête chacune des deux familles ({par_famille[BANC_195]} "
                    f"sur 6 et {par_famille[VOLET_2]} sur 6), toujours sur un défaut de la banque centrale",
                    [nom for nom, n in par_famille.items() if n == 0]
                    + [(c, a["texte"]) for c, (a, _) in du_banc.items()
                       if _est_comptable(a) and not _est_de_la_banque_centrale(a)]),
            verdict(f"[{b}] sous la règle en vigueur, aucun arrêt du noyau, douze configurations, "
                    f"{PAS_COURT} pas", [(c, a["texte"]) for c, (_, a) in du_banc.items()
                                         if _est_comptable(a)]),
            information(f"[{b}] arrêts hors du noyau sous la règle en vigueur", " ; ".join(
                f"{c[0]}, θ_Tr = {c[1]:g}, {pour_cent(c[2])} : {_arret_publie(a)}"
                for c, (_, a) in du_banc.items() if a is not None and not _est_comptable(a))
                or "aucun", "détail")]
    return lignes


# --------------------------------------------------------------------------
# refus-de-credit
# --------------------------------------------------------------------------

DUREES_DU_REFUS = (12, 120)


def _rapport(x: float, reference: float) -> float:
    return x / reference if reference != 0.0 else math.nan


def mesurer_refus(banc, duree, pi):
    """Refus total du crédit aux pas 0 à `duree` − 1, contrôle apparié, `PAS_REFUS` pas."""
    bornes = modules()[2]
    forme = ANTERIEURE if banc == PUBLICATION else MOTEUR
    choc, _, arret = derouler(banc, pi, PAS_REFUS, varsigma_L=lambda t: 1.0 if t < duree else 0.0,
                              forme=forme)
    controle, _, arret_c = derouler(banc, pi, PAS_REFUS, forme=forme)
    paires = list(zip(choc.pas, controle.pas))
    return {"arrets": [resume_de_l_arret(a) for a in (arret, arret_c) if a is not None],
            "actifs": bornes.pas_actifs(choc.pas),
            "div_min": min((_rapport(p["14"], q["14"]) for p, q in paires), default=math.nan),
            "div_max": max((_rapport(p["14"], q["14"]) for p, q in paires), default=math.nan),
            "depots_min": min((_rapport(p["etat"].D_F, q["etat"].D_F) for p, q in paires),
                              default=math.nan),
            "div_bk_nul": [p["t"] for p in choc.pas if p["15"] == 0.0]}


def refus_de_credit(processus):
    publies = {(12, "div_min"): ("0,907", "0,855", "0,779"), (120, "div_min"): ("0,895", "0,834", "0,779"),
               (120, "depots_min"): ("0,927", "0,897", "0,889"), (120, "div_max"): ("8,3", "11,3", "12,8")}
    noms = {"div_min": "minimum de Div_F/contrôle", "div_max": "maximum de Div_F/contrôle",
            "depots_min": "minimum de D_F/contrôle"}
    cas = [(b, d, pi) for b in BANCS for d in DUREES_DU_REFUS for pi in POINTS_PI]
    mesures = dict(zip(cas, repartir(mesurer_refus, cas, processus), strict=True))
    lignes = []
    for banc in BANCS:
        for (duree, cle), valeurs in publies.items():
            for pi, publie in zip(POINTS_PI, valeurs, strict=True):
                libelle = f"[{banc}] ς_L = 1 pendant {duree} pas, {pour_cent(pi)}, {noms[cle]}"
                x = mesures[(banc, duree, pi)][cle]
                lignes.append(decimal(libelle, publie, x) if banc == PUBLICATION
                              else information(libelle, f"{x:.4f}"))
        for duree in DUREES_DU_REFUS:
            du_banc = {pi: mesures[(banc, duree, pi)] for pi in POINTS_PI}
            lignes += [
                verdict(f"[{banc}] ς_L = 1 pendant {duree} pas, ni le plancher de Div_F ni D_F ≥ 0 ne "
                        f"s'activent, sans arrêt, {PAS_REFUS} pas",
                        [(pi, m["actifs"], m["arrets"]) for pi, m in du_banc.items()
                         if any(m["actifs"].values()) or m["arrets"]]),
                information(f"[{banc}] ς_L = 1 pendant {duree} pas, borne non surveillée : dividende de "
                            "la banque nul", " ; ".join(f"{pour_cent(pi)} : pas {fenetre(m['div_bk_nul'])}"
                                                        for pi, m in du_banc.items()), "détail")]
    return lignes


# --------------------------------------------------------------------------
# encaisse-visee
# --------------------------------------------------------------------------


def scenario_219(nom):
    """(modificateur de la table du bloc 9, ς_B) des scénarios des critères C219."""
    def pendant(**valeurs):
        return lambda t, table: varier(table, **valeurs) if t in PAS_DU_CHOC else table
    return {T1: (pendant(theta_Tr=0.3), lambda t: 0.95 if t in PAS_DU_CHOC else 0.0),
            T1_PRIME: (pendant(theta_Tr=0.1), lambda t: 1.0 if t in PAS_DU_CHOC else 0.0),
            T2: (modules()[1].choc_de_theta_G(0.5), None)}[nom]


def fenetre(pas) -> str:
    """« aucun », « a », « a à b » (entiers consécutifs) ou la liste."""
    if not pas:
        return "aucun"
    if list(pas) == list(range(pas[0], pas[-1] + 1)):
        return f"{pas[0]}" if len(pas) == 1 else f"{pas[0]} à {pas[-1]}"
    return ", ".join(map(str, pas))


def _plafonnes(pas, vise, servi):
    return [p["t"] for p in pas if p["variables"][vise] - p["variables"][servi] > ETA * p["variables"][vise]]


def mesurer_forme(banc, forme, scenario, pi):
    modifier, varsigma_B = scenario_219(scenario)
    releve, _, arret = derouler(banc, pi, PAS_COURT, modifier=modifier, varsigma_B=varsigma_B, forme=forme)
    return {"arret": resume_de_l_arret(arret), "E1": _plafonnes(releve.pas, "G_vise", "G_plan"),
            "E6": _plafonnes(releve.pas, "Tr_lev", "Tr")}


def ecart_relatif_d_etat(etat, reference) -> float:
    """Plus grand |x/x_ref − 1| des champs flottants de l'état (champs nuls des deux côtés écartés)."""
    pire = 0.0
    for champ in type(reference).__slots__:
        x, ref = getattr(etat, champ), getattr(reference, champ)
        if type(ref) is float and x != ref:
            pire = max(pire, abs(x / ref - 1.0) if ref != 0.0 else math.inf)
    return pire


def mesurer_sans_choc(banc, pi, nb_pas=PAS_LONG):
    """Forme → (trajectoire identique au bit à celle de la forme antérieure, écart relatif d'état)."""
    reference = derouler(banc, pi, nb_pas, forme=ANTERIEURE)[0].pas
    rendus = {}
    for forme in FORMES_E8:
        if forme != ANTERIEURE:
            pas = derouler(banc, pi, nb_pas, forme=forme)[0].pas
            identique = len(pas) == len(reference) == nb_pas and all(
                p["etat"] == q["etat"] and p["variables"] == q["variables"]
                for p, q in zip(pas, reference))
            rendus[forme] = (identique, max((ecart_relatif_d_etat(p["etat"], q["etat"])
                                             for p, q in zip(pas, reference)), default=math.nan))
    return rendus


def _arret_de_caisse(a) -> bool:
    """Défaut de caisse de l'État, au-delà de l'arrondi (|résidu| > 1e−6 S)."""
    return (_est_comptable(a) and a["regle"] == idt.CAISSE.nom and a["moyen"] == "M_G"
            and abs(a["residu"]) > ETA * a["echelle"])


def _sans_cliquet(m) -> bool:
    """Aucun arrêt ; pas plafonnés par E1 et par E6 consécutifs et dans [0 ; 12]."""
    bornes = modules()[2]
    return m["arret"] is None and all(bornes.intervalle_dans_la_fenetre(m[q], range(13))
                                      for q in ("E1", "E6"))


def _forme_publiee(ms):
    return " ; ".join(f"arrêt au pas {m['arret']['t']}" if m["arret"] else fenetre(m["E1"]) for m in ms)


# Historique, rang 2 de la ligne 14 ter, § 1 et 3 : arrêt, ou pas plafonnés par E1, à π* = 0, 2 et 10 %.
FENETRES_PUBLIEES = {
    (ANTERIEURE, T2): "12 à 21 ; arrêt au pas 26 ; 12 à 13",
    (ANTERIEURE, T1): "arrêt au pas 13 ; arrêt au pas 13 ; 1 à 23",
    (ANTERIEURE, T1_PRIME): "1 à 19 ; 1 à 20 ; 1 à 22",
    ("D", T2): "12 à 15 ; 12 à 15 ; 12 à 13",
    ("D", T1): "1 à 31 ; 1 à 32 ; 1 à 23",
    **{(f, T2): "12 ; 12 ; 12" for f in ("A", "AD", "R", "RD des sondes")},
    **{(f, T1): "1 à 12 ; 1 à 12 ; 1 à 12" for f in ("A", "AD", "R", "RD des sondes")},
    **{(f, T1_PRIME): "1 à 12 ; 1 à 12 ; 1 à 12" for f in ("R", "RD des sondes")},
}
# Arrêts de caisse non arrondis publiés sous la forme antérieure, par banc : (scénario, π*).
ARRETS_DE_CAISSE_PUBLIES = {
    PUBLICATION: ((T2, 0.02), (T1, 0.0), (T1, 0.02)),
    EN_VIGUEUR: ((T1, 0.0), (T1, 0.02)),
}


def _libelle_des_arrets(arrets) -> str:
    """« T2 à 2 %, T1 à 0 et 2 % » : scénarios et cibles, dans l'ordre donné."""
    par_scenario = {}
    for s, pi in arrets:
        par_scenario.setdefault(s, []).append(f"{100 * pi:g}")
    return ", ".join(f"{s} à {' et '.join(pis)} %" for s, pis in par_scenario.items())


def encaisse_visee(processus):
    scenarios = (T1, T1_PRIME, T2)
    cas = [(b, f, s, pi) for b in BANCS for f in FORMES_E8 for s in scenarios for pi in POINTS_PI]
    mesures = dict(zip(cas, repartir(mesurer_forme, cas, processus), strict=True))
    cas_c = [(b, pi) for b in BANCS for pi in POINTS_PI]
    sans_choc = dict(zip(cas_c, repartir(mesurer_sans_choc, cas_c, processus), strict=True))
    lignes = []
    for banc in BANCS:
        for forme in FORMES_E8:
            for s in scenarios:
                mesure = _forme_publiee([mesures[(banc, forme, s, pi)] for pi in POINTS_PI])
                libelle = f"[{banc}] forme {forme}, {s}, arrêt ou pas plafonnés par E1 à 0, 2 et 10 %"
                publie = FENETRES_PUBLIEES.get((forme, s)) if banc == PUBLICATION else None
                lignes.append(information(libelle, mesure, "détail") if publie is None
                              else texte(libelle, publie, mesure))
        if banc == PUBLICATION:
            for s, publie in ((T2, ("4,17", -3)), (T1, ("7,922", -3))):
                a = mesures[(banc, ANTERIEURE, s, 0.02)]["arret"]
                lignes.append(scientifique(f"[{banc}] forme antérieure, {s}, π* = 2 %, |résidu| d'arrêt, "
                                           "u.m.", publie, abs(a["residu"]) if a else math.nan))
        for pi, publie in ((0.02, ("3,3", -14)), (0.10, ("6,2", -14))):
            libelle = f"[{banc}] forme A, sans choc, {pour_cent(pi)}, écart relatif maximal de l'état"
            x = sans_choc[(banc, pi)]["A"][1]
            lignes.append(arrondi(scientifique(libelle, publie, x)) if banc == PUBLICATION
                          else information(libelle, f"{x:.2e}"))

        def fautes(formes, condition, scenarios=scenarios, pis=POINTS_PI, banc=banc):
            return [(f, s, pi) for f in formes for s in scenarios for pi in pis
                    if not condition(mesures[(banc, f, s, pi)])]
        lignes += [
            verdict(f"[{banc}] forme antérieure : arrêt de caisse non arrondi "
                    f"({_libelle_des_arrets(ARRETS_DE_CAISSE_PUBLIES[banc])})",
                    [(ANTERIEURE, s, pi) for s, pi in ARRETS_DE_CAISSE_PUBLIES[banc]
                     if not _arret_de_caisse(mesures[(banc, ANTERIEURE, s, pi)]["arret"])]),
            verdict(f"[{banc}] forme D : aucun arrêt, cliquet gardé (T1, E1 au-delà du pas 12)",
                    fautes(["D"], lambda m: m["arret"] is None)
                    + fautes(["D"], lambda m: any(t > 12 for t in m["E1"]), (T1,))),
            verdict(f"[{banc}] formes A et AD : ni arrêt ni cliquet, sans choc non identiques au bit à "
                    "2 et 10 %", fautes(["A", "AD"], _sans_cliquet)
                    + [(f, pi) for f in ("A", "AD") for pi in (0.02, 0.10) if sans_choc[(banc, pi)][f][0]]),
            verdict(f"[{banc}] formes R, RD des sondes et moteur : ni arrêt ni cliquet, identiques au bit "
                    "sans choc", fautes(["R", "RD des sondes", MOTEUR], _sans_cliquet)
                    + [(f, pi) for f in ("R", "RD des sondes", MOTEUR) for pi in POINTS_PI
                       if not sans_choc[(banc, pi)][f][0]])]
    arguments = (1.15, 0.0, 0.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0)  # intérêts négatifs, aucun paiement
    lignes.append(verdict("par appel direct sous i_CB B < 0 sans paiement : forme R négative, forme du "
                          "moteur nulle", [] if FORMES_E8["R"](*arguments) < 0.0
                          and FORMES_E8[MOTEUR](*arguments) == 0.0 else [arguments]))
    return lignes


# --------------------------------------------------------------------------
# Entrée
# --------------------------------------------------------------------------

SONDES = {"masquage": masquage, "desserrement": desserrement, "rejeu-exact": rejeu_exact,
          "ancienne-regle": ancienne_regle, "refus-de-credit": refus_de_credit,
          "encaisse-visee": encaisse_visee}


def publier(chiffres) -> tuple[list[str], int]:
    """Lignes de la sortie et code : 1 si un verdict n'est pas tenu ou si une grandeur macroscopique
    comparée n'est pas reproduite ; une grandeur de pur arrondi est décomptée à part."""
    compares = [c for c in chiffres if c.compare]
    arrondis = [c for c in compares if c.libelle.endswith(MARQUE_ARRONDI)]
    ecarts = sum(not c.reproduit for c in arrondis)
    echecs = sum(not c.reproduit for c in compares) - ecarts
    decisifs = len(compares) - len(arrondis)
    lignes = [c.ligne() for c in chiffres]
    lignes.append(f"verdicts et grandeurs macroscopiques : {decisifs - echecs} retrouvés sur {decisifs} ; "
                  f"grandeurs de pur arrondi, sans effet sur le code : {len(arrondis) - ecarts} "
                  f"retrouvées sur {len(arrondis)}")
    return lignes, 1 if echecs else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("sonde", choices=[*SONDES, "toutes"])
    parser.add_argument("--processus", type=int, default=min(4, os.cpu_count() or 1),
                        help="nombre de processus (sans effet sur la sortie)")
    args = parser.parse_args(argv)
    if args.processus < 1:
        parser.error("--processus : au moins 1")
    code = 0
    for nom in SONDES if args.sonde == "toutes" else (args.sonde,):
        debut = time.perf_counter()
        try:
            lignes, code_sonde = publier(SONDES[nom](args.processus))
        except Exception as exc:  # noqa: BLE001 — toute interruption sort en code 2, avec sa trace
            traceback.print_exc()
            print(f"sonde {nom} interrompue : {type(exc).__name__} : {exc}")
            return 2
        print(f"Sonde {nom}")
        for ligne in lignes:
            print(f"  {ligne}")
        code = max(code, code_sonde)
        print(f"({nom} : {time.perf_counter() - debut:.1f} s)", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())

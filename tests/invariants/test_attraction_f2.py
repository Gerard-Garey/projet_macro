"""Critère F2 (J3), attraction, graines 1 à 10 (#235, rang 5 de la ligne 15 ter ; décision Q5).

**Banc** : celui du test zéro (`test_zero.py`, chargé par la fixture `zero`) : huit blocs réels,
tables de référence (T1, M34) à π* = 2 %, état initial et tables alignées rendus par
`scenarios.initial.etat_initial` à la normalisation de référence, n_a = 12, ν_G = 1,15, sans
choc ni scénario. Pour chaque graine g ∈ {1, …, 10} : état résolu à la graine g, puis état
initial perturbé par `scenarios.perturbation.perturber` aux amplitudes `AMPLITUDES_F2` (ADR 0019,
0,1 % et 0,0005 par an ; lecture W6 : U[−ε ; ε] sur [−ε ; ε[), seule amplitude essayée ;
720 pas déroulés avec les tables alignées. La série du test zéro est construite sur **l'état
perturbé** (point technique 1). Centres : ceux du test zéro, valeurs résolues de l'état **non
perturbé** (point 2), jamais recalculés sur l'état perturbé.

**Critère, écrit avant l'essai** (ligne F2 de `tab:criteres-j3` ; précisions (i) à (iv) de
`macro`, amendements A1 à A5 de `monnaie`, PR #249, commentaire 7465383866 ; décisions du
mainteneur du 06/12/2026, commentaire 7465471117), non déplacé après observation :
- (i) « B1 à B26 tenues » sur P (pas 0 à 119, blocs 1 et 2) et sur L (pas 0 à 719, blocs 1 à
  12) de la **même** trajectoire, aux seuils et selon les règles du test zéro (`BANDES`,
  `juger_cle`) ; aucune clause d'attraction sur P ;
- (iv), option (a) : 𝒩_12 < max_{b≤11} 𝒩_b sur L ; la clause « 𝒩_12 < 𝒩_11 » est **retirée**
  (correction prospective du 06/12/2026, avant tout essai) ; 𝒩_12/𝒩_11, le rapport
  𝒩_12/max_{b≤12} 𝒩_b et son bloc b_max publiés sans seuil ; le rapport comparé, à titre
  indicatif, à ρ_c^660 et à ρ_c^{60(12 − b_max)}, ρ_c rayon de S1 à la branche de référence,
  π̄ = 2 %, pire des deux régimes, **remesuré** ici ;
- 𝒩_b = max_{q∈𝒬} e_{q,b}, 𝒬 : les 24 clés de `BANDES` de demi-largeur positive ; e_{q,b} =
  |m_{q,b}/c_q − 1|/x_q (bande relative) ou |m_{q,b} − c_q|/x_q (absolue) ; NaN est le pire ;
- (ii) F2 tenu si et seulement si **chacune** des graines 1 à 10 tient toutes les clauses ;
  aucune statistique entre graines n'entre dans le verdict ;
- (iii) régime de l'emploi (« plafond », « hausse », « baisse ») et événements de C1 publiés
  par graine, sans seuil ; portée sur la réserve (a) écrite d'avance (A4) ;
- point 5 et A3 : activité de la perturbation contrôlée sur l'état perturbé avant de juger.

Aucun échec attendu n'est déclaré : une clause non tenue fait échouer le test, sans déplacer le
critère. Les verdicts sont des résultats finaux, soumis au mainteneur, publiés tous (échecs
compris) par la fixture `publier`.
"""

import dataclasses
import math
import subprocess
from pathlib import Path
from typing import NamedTuple

import pytest

from nations.assemblage import socle as assemblage
from nations.etat import schema
from nations.moteur import ordonnanceur as ordo
from nations.moteur.phases import PHASES
from nations.noyau import catalogue as cat
from nations.observation.observateur import ObservateurNul
from nations.observation.serie_test_zero import GRANDEURS, LONGUEUR_DU_BLOC, SerieDuTestZero
from nations.scenarios import perturbation as pert

GRAINES_F2 = tuple(range(1, 11))
NB_BLOCS_P = 2
NB_BLOCS_L = 12
NB_P, NB_L = NB_BLOCS_P * LONGUEUR_DU_BLOC, NB_BLOCS_L * LONGUEUR_DU_BLOC
# Exposant du comparateur indicatif : 11 blocs de 60 pas, des premiers pas des blocs 1 et 12.
EXPOSANT_660 = (NB_BLOCS_L - 1) * LONGUEUR_DU_BLOC
# Lois de la perturbation contrôlées à quelques ulp près (ADR 0019, point 33.5) : l'arrondi de
# 1 + a × c et du produit (facteur), ou de x + a × c (écart), peut dépasser a de quelques ulp.
ULP_DES_LOIS = 4 * 2.0 ** -52
REGIMES_DE_L_EMPLOI = ("plafond", "hausse", "baisse")


def commit_publie():
    """Commit cité par toute publication issue d'un état perturbé (ADR 0019, point 28.4) :
    `git rev-parse HEAD`, lecture pure du dépôt, suivi de « (arbre modifié) » si un fichier
    suivi diffère du commit (`git status --porcelain`, fichiers non suivis exclus) ; « commit
    non lu » si git échoue."""
    depot = Path(__file__).resolve().parent
    try:
        rendu = subprocess.run(["git", "rev-parse", "HEAD"], cwd=depot,
                               capture_output=True, text=True, check=True)
        etat = subprocess.run(["git", "--no-optional-locks", "status", "--porcelain",
                               "--untracked-files=no"], cwd=depot,
                              capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return "commit non lu"
    sha = rendu.stdout.strip()
    return f"{sha} (arbre modifié)" if etat.stdout.strip() else sha


# --------------------------------------------------------------------------
# Mesures : 𝒩_b, régime de l'emploi
# --------------------------------------------------------------------------


def grandeurs_a_bande(zero):
    """𝒬 : (clé, nature, demi-largeur) des 24 clés de `BANDES` jugées par une bande de
    demi-largeur positive (égalités exclues), dans l'ordre de `BANDES` ; aucune copie."""
    return tuple((cle, nature, demi) for cles, nature, demi in zero.BANDES.values()
                 if nature != zero.EGALITE for cle in cles)


def ecarts_normalises(zero, serie, cle, c, nature, demi, nb_blocs):
    """e_{q,b}, b = 1 à `nb_blocs` : écart de la moyenne du bloc b au centre (relatif pour
    « rel. »), rapporté à la demi-largeur. Un bloc absent ou décalé de sa place (premier pas
    ≠ 60(b − 1)) donne NaN, le pire."""
    moyennes = serie.moyennes_par_bloc(cle)
    ecarts = []
    for b in range(nb_blocs):
        if b >= len(moyennes) or moyennes[b].premier != b * LONGUEUR_DU_BLOC:
            ecarts.append(math.nan)
            continue
        m = moyennes[b].moyenne
        ecart = abs(m / c - 1.0) if nature == zero.RELATIVE else abs(m - c)
        ecarts.append(ecart / demi)
    return ecarts


def nombres_par_bloc(zero, serie, c, nb_blocs=NB_BLOCS_L):
    """[(𝒩_b, clé qui l'atteint)], b = 1 à `nb_blocs` ; NaN est le pire (`cle_du_pire`)."""
    par_cle = {cle: ecarts_normalises(zero, serie, cle, c[cle], nature, demi, nb_blocs)
               for cle, nature, demi in grandeurs_a_bande(zero)}
    rendus = []
    for b in range(nb_blocs):
        cle = max(par_cle, key=lambda k: zero.cle_du_pire(par_cle[k][b]))
        rendus.append((par_cle[cle][b], cle))
    return rendus


def clause_d_attraction(nombres):
    """𝒩_12 < max_{b≤11} 𝒩_b ; un NaN, où qu'il soit, rend la clause non tenue."""
    valeurs = [n for n, _ in nombres]
    if any(math.isnan(n) for n in valeurs):
        return False
    return valeurs[-1] < max(valeurs[:-1])


def regimes_de_l_emploi(ouverture, releve):
    """Régime de chaque pas relevé (précision (iii)) : « plafond » si N ≤ N^pa est active
    (N = N^pa, catégorie de C1 : `N_suivant ≥ N^pa` d'ouverture) ; sinon « hausse » si
    `N_suivant == N_etoile` (convention de `VARIABLES_DU_COUDE`) ; sinon « baisse »."""
    regimes, o = [], ouverture
    for q in releve.pas:
        v = q["variables"]
        if v["N_suivant"] >= o.N_pa:
            regimes.append("plafond")
        elif v["N_suivant"] == v["N_etoile"]:
            regimes.append("hausse")
        else:
            regimes.append("baisse")
        o = q["etat"]
    return regimes


class Parcours(NamedTuple):
    """Relevé du régime de l'emploi sur une fenêtre : pas par régime, changements (t ≥ 1, régime
    de t ≠ régime de t − 1), dont entre « hausse » et « baisse », premier et dernier changement
    (`None` sans changement), plus longue suite (régime, longueur, premier pas)."""

    pas_par_regime: dict
    changements: tuple
    changements_hausse_baisse: tuple
    plus_longue_suite: tuple


def parcours(regimes, fin):
    """`Parcours` des pas t < `fin`."""
    r = regimes[:fin]
    changements = tuple(t for t in range(1, len(r)) if r[t] != r[t - 1])
    hb = tuple(t for t in changements if {r[t], r[t - 1]} == {"hausse", "baisse"})
    suite, debut = (None, 0, None), 0
    for t in range(1, len(r) + 1):
        if t == len(r) or r[t] != r[debut]:
            if t - debut > suite[1]:
                suite = (r[debut], t - debut, debut)
            debut = t
    return Parcours({n: r.count(n) for n in REGIMES_DE_L_EMPLOI}, changements, hb, suite)


def texte_du_parcours(p):
    """Ligne publiée d'un `Parcours`."""
    ch = p.changements
    return (", ".join(f"{n} {k} pas" for n, k in p.pas_par_regime.items())
            + f" ; {len(ch)} changement(s) de régime"
            + (f" (premier au pas {ch[0]}, dernier au pas {ch[-1]})" if ch else "")
            + f", dont {len(p.changements_hausse_baisse)} entre hausse et baisse ; plus longue "
            f"suite : {p.plus_longue_suite[0]}, {p.plus_longue_suite[1]} pas dès le pas "
            f"{p.plus_longue_suite[2]}")


# --------------------------------------------------------------------------
# Banc : dix trajectoires perturbées, rayon de la branche de référence
# --------------------------------------------------------------------------


class Essai(NamedTuple):
    """Trajectoire d'une graine : état résolu (tables alignées), amplitudes passées à
    `perturber`, état initial perturbé (mêmes tables), série du test zéro sur l'état perturbé,
    relevé, arrêt du moteur (`None` sans)."""

    resolu: object
    amplitudes: pert.Amplitudes
    perturbe: object
    serie: SerieDuTestZero
    releve: object
    arret: object


def derouler_essai(zero, graine, amplitudes):
    """`Essai` de la graine : 720 pas à π* = 2 % depuis l'état perturbé, sans choc ; un arrêt du
    moteur raccourcit la trajectoire sans lever (`derouler` du test zéro)."""
    ei = zero.resolu(zero.PI_DES_BANDES, graine=graine)
    ep = dataclasses.replace(ei, etat=pert.perturber(ei, amplitudes))
    serie = SerieDuTestZero(ep.etat, pas_par_an=ep.parametres.cadre.pas_par_an,
                            r_bar=ep.parametres.banque_centrale.r_bar.valeur)
    releve = zero.Releve()
    _, arret = zero.derouler(ep, NB_L, zero.Ensemble(serie, releve))
    return Essai(ei, amplitudes, ep, serie, releve, arret)


@pytest.fixture(scope="module")
def essai_de(zero):
    """Graine → `Essai`, calculé à la première demande et gardé : l'échec du banc d'une graine
    ne met pas les autres en erreur."""
    rendus = {}

    def essai(graine):
        if graine not in rendus:
            rendus[graine] = derouler_essai(zero, graine, pert.AMPLITUDES_F2)
        return rendus[graine]
    return essai


@pytest.fixture(scope="module")
def centres_f2(zero):
    """Centres du test zéro aux tables de référence à π* = 2 % (état non perturbé)."""
    return zero.centres(zero.tables(zero.PI_DES_BANDES))


@pytest.fixture(scope="module")
def rayon(socle, linearisation):
    """Rayon ρ_c de S1 à la branche de référence (`test_linearisation_du_socle.py`), π̄ = 2 %,
    h = 1e−6, remesuré : (ρ_c, pire des deux régimes ; {régime : lecture})."""
    sentier = socle.sentier(0.02)
    o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(),
                       socle.parametres_du_sentier(sentier), assemblage.ENTREES_DU_SOCLE)
    lecture = linearisation.lecture_du_socle(socle.etat_initial(sentier), o, 0.02,
                                             assemblage.ENTREES_SANS_SCENARIO)
    lectures = {r: lecture.lectures[r] for r in linearisation.REGIMES}
    return max(lu.rayon for lu in lectures.values()), lectures


class Jugement(NamedTuple):
    """Verdicts d'une graine : lignes B non tenues sur P et sur L, fenêtres sans objet, 𝒩_b,
    clause d'attraction, régimes, événements de C1."""

    non_tenues_p: list
    non_tenues_l: list
    sans_objet: list
    nombres: list
    clause: bool
    regimes: list
    c1: dict


def juger_bandes(zero, serie, c):
    """(lignes non tenues, fenêtres sans objet) de B1 à B26 sur P et sur L, par `juger_cle` du
    test zéro, fenêtre par fenêtre. Une bande dont la série compte moins de blocs que la fenêtre
    (trajectoire arrêtée) est non tenue, d'écart NaN (le pire), sans lever : `juger_bande` exige
    tous ses blocs. Une égalité y reste jugée par `juger_cle` (pas manquants : non tenue)."""
    non_tenues, sans_objet = [], []
    for ligne, (cles, nature, demi) in zero.BANDES.items():
        for cle in cles:
            for fenetre, nb_blocs in zero.FENETRES_DES_BANDES:
                if nature != zero.EGALITE and len(serie.moyennes_par_bloc(cle)) < nb_blocs:
                    non_tenues.append((ligne, cle, fenetre, math.nan))
                    continue
                _, nt, so = zero.juger_cle(serie, ligne, cle, c[cle], nature, demi,
                                           ((fenetre, nb_blocs),))
                non_tenues += nt
                sans_objet += so
    return non_tenues, sans_objet


def juger(zero, essai, c):
    """`Jugement` d'une graine, aux règles du test zéro ; régimes et C1 relevés sur les pas
    exécutés, arrêt compris."""
    non_tenues, sans_objet = juger_bandes(zero, essai.serie, c)
    nombres = nombres_par_bloc(zero, essai.serie, c)
    return Jugement([x for x in non_tenues if x[2] == "P"], [x for x in non_tenues if x[2] == "L"],
                    sans_objet, nombres, clause_d_attraction(nombres),
                    regimes_de_l_emploi(essai.perturbe.etat, essai.releve),
                    zero.evenements_c1(essai.perturbe, essai.releve, essai.arret))


@pytest.fixture(scope="module")
def jugement_de(zero, essai_de, centres_f2):
    """Graine → `Jugement`, calculé à la première demande et gardé."""
    rendus = {}

    def jugement(graine):
        if graine not in rendus:
            rendus[graine] = juger(zero, essai_de(graine), centres_f2)
        return rendus[graine]
    return jugement


def tenue(j, arret):
    """Toutes les clauses de F2 tenues par une graine : B1 à B26 sur P et sur L, 𝒩_12 <
    max_{b≤11} 𝒩_b, sans arrêt du moteur."""
    return arret is None and not j.non_tenues_p and not j.non_tenues_l and j.clause


def rapport(numerateur, denominateur):
    """Rapport publié sans seuil : NaN (« sans objet ») si le dénominateur est nul ; un NaN se
    propage."""
    return math.nan if denominateur == 0.0 else numerateur / denominateur


def rapports(nombres):
    """(b_max, R, 𝒩_12/𝒩_11, (max_(b≤12) 𝒩_b, 𝒩_11)) : b_max bloc du maximum des 𝒩_b (NaN le
    pire) ; R = 𝒩_12/max_(b≤12) 𝒩_b et 𝒩_12/𝒩_11 par `rapport`."""
    valeurs = [n for n, _ in nombres]
    i = max(range(len(valeurs)), key=lambda k: (math.isnan(valeurs[k]), valeurs[k]))
    return (i + 1, rapport(valeurs[-1], valeurs[i]), rapport(valeurs[-1], valeurs[-2]),
            (valeurs[i], valeurs[-2]))


def texte_du_rapport(valeur, denominateur):
    """Rapport publié à 4 décimales ; « sans objet (dénominateur nul) » si le dénominateur est
    nul."""
    return "sans objet (dénominateur nul)" if denominateur == 0.0 else f"{valeur:.4f}"


def texte_des_amplitudes(a):
    """Amplitude publiée, lue sur celle passée à `perturber` : « 0,1 % relatif ; 0,0005 par an
    sur π^e et r̂* »."""
    if a.pi_e == a.r_hat_etoile:
        texte = f"{100 * a.relative:g} % relatif ; {a.pi_e:g} par an sur π^e et r̂*"
    else:
        texte = (f"{100 * a.relative:g} % relatif ; {a.pi_e:g} par an sur π^e, "
                 f"{a.r_hat_etoile:g} par an sur r̂*")
    return texte.replace(".", ",")


# --------------------------------------------------------------------------
# Activité de la perturbation (point 5, A3) ; trajectoire liée à l'état perturbé
# --------------------------------------------------------------------------


@pytest.mark.parametrize("graine", GRAINES_F2)
def test_perturbation_active(essai_de, zero, centres_f2, graine):
    """Sur l'état perturbé (A3), non sur la série : chacune des sept grandeurs diffère de sa
    valeur résolue, dans l'amplitude passée ; tout autre champ, positions de bilan comprises,
    est égal au bit ; 𝒩_1 > 0."""
    e = essai_de(graine)
    r, p, a = e.resolu.etat, e.perturbe.etat, e.amplitudes
    assert a == pert.AMPLITUDES_F2
    assert p.graine == graine
    perturbes = {g.champ for g in pert.GRANDEURS_PERTURBEES}
    assert len(perturbes) == 7
    for g in pert.GRANDEURS_PERTURBEES:
        x, y = getattr(r, g.champ), getattr(p, g.champ)
        assert y != x, g.champ
        if g.loi == pert.FACTEUR:
            assert abs(y / x - 1.0) <= a.relative + ULP_DES_LOIS, g.champ
        else:
            assert abs(y - x) <= getattr(a, g.amplitude) + ULP_DES_LOIS * abs(y), g.champ
    assert set(cat.NOMS_POSTES) <= set(schema.CHAMPS) - perturbes
    for nom in schema.CHAMPS:
        if nom not in perturbes:
            assert getattr(p, nom) == getattr(r, nom), nom
    assert nombres_par_bloc(zero, e.serie, centres_f2, 1)[0][0] > 0.0


@pytest.mark.parametrize("graine", GRAINES_F2)
def test_trajectoire_jugee_partie_de_l_etat_perturbe(essai_de, zero, graine):
    """Garde (m1 de l'audit) : l'état t + 1 du premier pas jugé diffère de celui d'un pas exécuté
    depuis l'état résolu non perturbé ; la série est construite sur l'état perturbé : sa valeur
    de B5 au pas n_a − 1 (premier pas sur 12 tours, qui lit W et P_{t−1} du pas −1 sur l'état
    reçu par la série) égale au bit celle recalculée sur l'état perturbé et diffère de celle
    recalculée sur l'état résolu."""
    e = essai_de(graine)
    n = e.perturbe.parametres.cadre.pas_par_an
    assert len(e.releve.pas) >= n, (len(e.releve.pas), e.arret)
    temoin, arret = zero.derouler(e.resolu, 1, ObservateurNul())
    assert arret is None, arret
    assert e.releve.pas[0]["etat"] != temoin[0]
    v = e.releve.pas[n - 1]["variables"]

    def b5(ouverture):
        return (v["W_suivant"] / v["p"]) / (ouverture.W / ouverture.registre_prix[0]) - 1.0

    [x] = [x for t, x in e.serie.serie("B5") if t == n - 1]
    assert x == b5(e.perturbe.etat)
    assert x != b5(e.resolu.etat)


# --------------------------------------------------------------------------
# Verdict de F2, par graine puis global
# --------------------------------------------------------------------------


def lignes_de_la_graine(essai, j, rho):
    """Lignes publiées d'une graine (point technique 6) ; publiables pour une trajectoire
    arrêtée (𝒩_b NaN, régime et C1 sur les pas exécutés)."""
    nombres = [n for n, _ in j.nombres]
    b_etoile, R, r12_11, (max_b, n_11) = rapports(j.nombres)
    ev = j.c1
    ev_p = {k: [x for x in v if x[0] < NB_P] for k, v in ev.items()}
    reg_l, reg_p = parcours(j.regimes, NB_L), parcours(j.regimes, NB_P)
    verdict = "tenu" if tenue(j, essai.arret) else "NON TENU"
    return [
        f"verdict de la graine : {verdict} ; arrêt du moteur : {essai.arret!r} ; "
        f"{len(essai.releve.pas)} pas relevés",
        "B1 à B26 sur P : " + ("tenues" if not j.non_tenues_p else f"NON TENUES {j.non_tenues_p!r}")
        + " | sur L : " + ("tenues" if not j.non_tenues_l else f"NON TENUES {j.non_tenues_l!r}")
        + ("" if not j.sans_objet else f" ; sans objet : {j.sans_objet!r}"),
        f"𝒩_12 < max_(b≤11) 𝒩_b : {'tenue' if j.clause else 'NON TENUE'} "
        f"({nombres[-1]:.4g} contre {max(nombres[:-1], key=lambda n: (math.isnan(n), n)):.4g})",
        "𝒩_b (b = 1 à 12 ; grandeur qui l'atteint) : "
        + " ; ".join(f"{b} : {n:.4g} ({q})" for b, (n, q) in enumerate(j.nombres, start=1)),
        f"sans seuil : 𝒩_12/max_(b≤12) 𝒩_b = {texte_du_rapport(R, max_b)} ; "
        f"b_max = {b_etoile} ; 𝒩_12/𝒩_11 = {texte_du_rapport(r12_11, n_11)} ; à titre indicatif "
        f"ρ_c^660 = {rho ** EXPOSANT_660:.4f}, ρ_c^(60(12 − b_max)) = "
        f"{rho ** (LONGUEUR_DU_BLOC * (NB_BLOCS_L - b_etoile)):.4f}",
        "régime de l'emploi, L : " + texte_du_parcours(reg_l),
        "régime de l'emploi, P : " + texte_du_parcours(reg_p),
        "C1 (sans verdict), L : " + "; ".join(
            f"{nom} : {len(x)}" + (f", premier au pas {x[0][0]}" if x else "")
            for nom, x in ev.items()),
        f"C1 (sans verdict), P : {sum(len(x) for x in ev_p.values())} événement(s)",
    ]


@pytest.mark.parametrize("graine", GRAINES_F2)
def test_attraction_par_graine(essai_de, jugement_de, rayon, graine, publier):
    """F2 sur une graine : B1 à B26 tenues sur P et sur L, et 𝒩_12 < max_{b≤11} 𝒩_b sur L.
    Publication, avant tout jugement, de la graine, des amplitudes passées, du domaine de tirage
    et du commit (ADR 0019, point 28.4)."""
    e, j = essai_de(graine), jugement_de(graine)
    a = e.amplitudes
    publier(f"Critère F2 (J3), attraction, graine {graine}, π* = 2 %, P et L (#235)", [
        f"état initial perturbé : graine {graine}, amplitudes relative {a.relative!r}, π^e "
        f"{a.pi_e!r} par an, r̂* {a.r_hat_etoile!r} par an ; domaine {pert.DOMAINE_DE_TIRAGE} ; "
        f"commit {commit_publie()}",
        *lignes_de_la_graine(e, j, rayon[0])])
    assert e.arret is None, e.arret
    assert len(e.releve.pas) == len(j.regimes) == NB_L
    assert not j.non_tenues_p, j.non_tenues_p
    assert not j.non_tenues_l, j.non_tenues_l
    assert j.clause, j.nombres


def phrase_de_la_reserve(tenu, parcours_par_graine, amplitudes):
    """Portée sur la réserve (a) (précision (iii), forme A4), écrite avant l'essai."""
    commutantes = {g: p.changements_hausse_baisse for g, p in parcours_par_graine.items()
                   if p.changements_hausse_baisse}
    if not tenu:
        return ("F2 non tenu : réserve (a) non instruite ; relevé du régime publié comme "
                f"diagnostic ({len(commutantes)} graines changent de régime entre hausse et "
                "baisse)")
    if not commutantes:
        return "réserve (a) non instruite par F2 (aucune graine ne change de régime)"
    plafond = sum(p.pas_par_regime["plafond"] for p in parcours_par_graine.values())
    return (f"réserve (a) instruite par F2 : attraction observée sur les trajectoires de "
            f"{len(commutantes)} graines qui changent de régime ("
            f"{sum(len(ch) for ch in commutantes.values())} changements au total, dernier au pas "
            f"{max(ch[-1] for ch in commutantes.values())}), à l'amplitude ε_p "
            f"({texte_des_amplitudes(amplitudes)}), sur {NB_L} pas ; régime plafond parcouru "
            + ("à aucun pas" if plafond == 0 else f"à {plafond} pas"))


def test_attraction_globale(essai_de, jugement_de, rayon, publier):
    """F2 tenu si et seulement si chacune des graines 1 à 10 tient toutes ses clauses (ii) ;
    résumé sans seuil : maximum sur les graines de 𝒩_12/max_(b≤12) 𝒩_b ; portée sur la
    réserve (a) (iii, A4)."""
    rho, lectures = rayon
    tenues = {g: tenue(jugement_de(g), essai_de(g).arret) for g in GRAINES_F2}
    R = {g: rapports(jugement_de(g).nombres)[1] for g in GRAINES_F2}
    amplitudes = {essai_de(g).amplitudes for g in GRAINES_F2}
    assert len(amplitudes) == 1, amplitudes
    reserve = phrase_de_la_reserve(
        all(tenues.values()), {g: parcours(jugement_de(g).regimes, NB_L) for g in GRAINES_F2},
        amplitudes.pop())
    publier("Critère F2 (J3), attraction, graines 1 à 10, verdict global (#235)", [
        "verdict : " + ("tenu" if all(tenues.values()) else
                        "NON TENU, graines " + ", ".join(str(g) for g, t in tenues.items()
                                                         if not t)),
        "ρ_c remesuré (S1, branche de référence, π̄ = 2 %, h = 1e−6) : "
        + " ; ".join(f"{r} {lu.rayon:.10f}" for r, lu in lectures.items())
        + f" ; pire {rho:.10f} ; ρ_c^660 = {rho ** EXPOSANT_660:.4f}",
        "par graine, 𝒩_12/max_(b≤12) 𝒩_b = " + " ; ".join(f"{g} : {R[g]:.4f}" for g in GRAINES_F2)
        + f" ; maximum {max(R.values(), key=lambda r: (math.isnan(r), r)):.4f} (sans seuil)",
        reserve])
    assert all(tenues.values()), tenues


# --------------------------------------------------------------------------
# Mesures sur séries et relevés construits
# --------------------------------------------------------------------------


class _SerieConstruite:
    """Série d'essai : moyennes par bloc données par clé (mêmes moyennes pour toute clé absente)."""

    def __init__(self, moyennes, par_cle=None):
        self._moyennes, self._par_cle = moyennes, par_cle or {}

    def moyennes_par_bloc(self, cle):
        return tuple(self._par_cle.get(cle, self._moyennes))


def test_nombres_par_bloc_et_clause(zero):
    """𝒩_b rapporte l'écart à la demi-largeur et désigne la grandeur qui l'atteint ; un NaN est le
    pire et rend la clause non tenue ; un bloc manquant donne NaN ; la clause est stricte."""
    from nations.observation.serie_test_zero import MoyenneDeBloc
    c = {cle: 1.0 for cle, _, _ in grandeurs_a_bande(zero)}
    assert len(c) == 24 and set(c) <= set(GRANDEURS)
    base = [MoyenneDeBloc(60 * b, 60 * b + 59, 60, 1.0) for b in range(3)]
    # B5 (abs., 0,001) écartée de 0,002 au bloc 2 : 𝒩_2 = 2 ; B1 (rel., 0,10) de 5 % au bloc 3.
    b5 = [base[0], MoyenneDeBloc(60, 119, 60, 1.002), base[2]]
    b1 = [base[0], base[1], MoyenneDeBloc(120, 179, 60, 1.05)]
    nombres = nombres_par_bloc(zero, _SerieConstruite(base, {"B5": b5, "B1": b1}), c, 3)
    assert nombres[0] == (0.0, nombres[0][1])
    assert nombres[1][1] == "B5" and math.isclose(nombres[1][0], 2.0, rel_tol=1e-9)
    assert nombres[2][1] == "B1" and math.isclose(nombres[2][0], 0.5, rel_tol=1e-9)
    assert clause_d_attraction(nombres)
    assert not clause_d_attraction([(1.0, "B1"), (1.0, "B2")])
    nan = [base[0], MoyenneDeBloc(60, 119, 60, math.nan), base[2]]
    nombres = nombres_par_bloc(zero, _SerieConstruite(base, {"B9": nan}), c, 3)
    assert math.isnan(nombres[1][0]) and nombres[1][1] == "B9"
    assert not clause_d_attraction(nombres)
    manquant = nombres_par_bloc(zero, _SerieConstruite(base[:2]), c, 3)
    assert math.isnan(manquant[2][0])


class _Ouverture(NamedTuple):
    N_pa: float


def test_regimes_et_parcours():
    """Régime lu sur N_suivant, N_etoile et N^pa d'ouverture ; changements, dont entre hausse et
    baisse, et plus longue suite."""
    o = _Ouverture(1.0)
    pas = [{"variables": {"N_suivant": n, "N_etoile": e}, "etat": o} for n, e in (
        (0.9, 0.9), (0.95, 0.9), (0.95, 0.9), (1.0, 0.9), (0.9, 0.9))]

    class _Releve:
        def __init__(self, p):
            self.pas = p

    regimes = regimes_de_l_emploi(o, _Releve(pas))
    assert regimes == ["hausse", "baisse", "baisse", "plafond", "hausse"]
    p = parcours(regimes, 5)
    assert p.pas_par_regime == {"plafond": 1, "hausse": 2, "baisse": 2}
    assert p.changements == (1, 3, 4) and p.changements_hausse_baisse == (1,)
    assert p.plus_longue_suite == ("baisse", 2, 1)


def test_trajectoire_arretee_jugee_sans_lever(zero):
    """R1 de `macro` : une série tronquée à 5 blocs (moteur arrêté au pas 300) ne lève pas.
    Bandes et égalités tenues sur P ; sur L, les 24 bandes sont non tenues d'écart NaN et les
    8 égalités non tenues (pas manquants, marqueur publié au lieu de l'écart) ; 𝒩_6 à 𝒩_12 NaN,
    clause non tenue, b_max = 6, rapport NaN ; la graine se publie (régime et C1 sur les pas
    exécutés) et n'est pas tenue."""
    from nations.observation.serie_test_zero import MoyenneDeBloc
    c = {cle: 1.0 for cle in GRANDEURS}
    serie = zero._SerieConstruite([(t, 1.0) for t in range(300)],
                                  [MoyenneDeBloc(60 * b, 60 * b + 59, 60, 1.0) for b in range(5)])
    non_tenues, sans_objet = juger_bandes(zero, serie, c)
    assert not sans_objet and not [x for x in non_tenues if x[2] == "P"]
    sur_l = [x for x in non_tenues if x[2] == "L"]
    bandes = {cle for cle, _, _ in grandeurs_a_bande(zero)}
    ecart_nan = {x[1] for x in sur_l if isinstance(x[3], float) and math.isnan(x[3])}
    assert ecart_nan == bandes and len(sur_l) == 24 + 8
    assert all(isinstance(x[3], str) and x[3].startswith("valeur manquante")
               for x in sur_l if x[1] not in bandes)
    nombres = nombres_par_bloc(zero, serie, c)
    assert [n for n, _ in nombres[:5]] == [0.0] * 5 and all(math.isnan(n) for n, _ in nombres[5:])
    assert not clause_d_attraction(nombres)
    b_etoile, R, r12_11, _ = rapports(nombres)
    assert b_etoile == 6 and math.isnan(R) and math.isnan(r12_11)
    j = Jugement([], sur_l, [], nombres, False, ["hausse"] * 300,
                 {"arrêt du noyau ou du moteur": [(300, "arrêt d'essai")]})

    class _Releve:
        pas = [None] * 300

    class _Essai(NamedTuple):
        arret: object
        releve: object

    lignes = lignes_de_la_graine(_Essai(RuntimeError("arrêt d'essai"), _Releve()), j, 0.997)
    assert lignes[0].startswith("verdict de la graine : NON TENU") and "300 pas relevés" in lignes[0]
    assert "𝒩_12/max_(b≤12) 𝒩_b = nan" in lignes[4] and "b_max = 6" in lignes[4]
    assert "hausse 300 pas" in lignes[5]
    assert "arrêt du noyau ou du moteur : 1, premier au pas 300" in lignes[7]


def test_rapports_sans_objet_a_denominateur_nul():
    """m3 de l'audit : R et 𝒩_12/𝒩_11 rendus NaN, publiés « sans objet », quand le dénominateur
    est nul (tous les 𝒩_b nuls, ou 𝒩_11 nul)."""
    b_etoile, R, r12_11, (max_b, n_11) = rapports([(0.0, "B1")] * 12)
    assert b_etoile == 1 and math.isnan(R) and math.isnan(r12_11)
    assert texte_du_rapport(R, max_b) == "sans objet (dénominateur nul)"
    _, R, r12_11, (max_b, n_11) = rapports([(1.0, "B1")] * 10 + [(0.0, "B1"), (0.5, "B1")])
    assert R == 0.5 and math.isnan(r12_11)
    assert texte_du_rapport(r12_11, n_11) == "sans objet (dénominateur nul)"
    assert texte_du_rapport(R, max_b) == "0.5000"


def test_phrase_de_la_reserve():
    """R2 de `macro` : amplitude publiée, lue sur celle passée ; plafond compté ; phrase d'échec."""
    hb = parcours(["hausse", "baisse", "hausse"], 3)
    pl = parcours(["hausse", "plafond", "plafond"], 3)
    calme = parcours(["hausse"] * 3, 3)
    a = pert.AMPLITUDES_F2
    assert phrase_de_la_reserve(True, {1: hb, 2: calme}, a) == (
        "réserve (a) instruite par F2 : attraction observée sur les trajectoires de 1 graines "
        "qui changent de régime (2 changements au total, dernier au pas 2), à l'amplitude ε_p "
        "(0,1 % relatif ; 0,0005 par an sur π^e et r̂*), sur 720 pas ; régime plafond parcouru "
        "à aucun pas")
    assert phrase_de_la_reserve(True, {1: hb, 2: pl}, a).endswith("régime plafond parcouru à 2 pas")
    autre = pert.Amplitudes(relative=0.002, pi_e=0.001, r_hat_etoile=0.0005)
    assert "(0,2 % relatif ; 0,001 par an sur π^e, 0,0005 par an sur r̂*)" in (
        phrase_de_la_reserve(True, {1: hb}, autre))
    assert phrase_de_la_reserve(False, {1: hb, 2: calme}, a) == (
        "F2 non tenu : réserve (a) non instruite ; relevé du régime publié comme diagnostic "
        "(1 graines changent de régime entre hausse et baisse)")
    assert phrase_de_la_reserve(True, {1: calme}, a) == (
        "réserve (a) non instruite par F2 (aucune graine ne change de régime)")

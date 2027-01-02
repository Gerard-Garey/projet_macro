"""Essai de S1 sur la grille G recentrée sur T1 (#231, rang 6 de la ligne 15).

**Verdict** : « S1 tenu sur le moteur », visa du mainteneur du 01/12/2026 (P421) : ρ_c < 1 − 1e−6
à chacune des 31 branches (29 de G et ζ ×0,5 et ×2) et à chacun des trois π̄, pire des deux
régimes de l'emploi ; pire branche « vitesses ×0,5 » à π̄ = 0, ρ_c = 0,99882480 (mesure du
rang 6, à λ_e = 0,2). Republié à λ_e = 0,30 (#163, visa du mainteneur du 02/12/2026) : « < 1 » à
toutes les branches, pire branche « η_r ×0,5 » à π̄ = 0, ρ_c = 0,99853936. À λ_e = 2,5, table en
vigueur (M38) : « < 1 » à toutes les branches ; pire branche des trois π̄, « λ_ti ×0,5 » à
π̄ = 10 %, ρ_c = 0,99829056 (« η_r ×0,5 » à π̄ = 0 : 0,99820015), publiée par
`test_verdict_s1_sur_la_grille`. Sous l'épargne sensible au taux (#340, M54) : « < 1 » à toutes les
branches ; pire branche « λ_ti ×0,5 » aux trois π̄, ρ_c = 0,99807284, 0,99830631 et 0,99864693 à 0, 2 et 10 %. Avec le rappel
de dette (#338, M53) : « < 1 » à toutes les branches ; pire branche « a_I ×0,5 » aux trois π̄, ρ_c = 0,99771612, 0,99764793 et
0,99771197.

**Réserves de lecture** (décision du mainteneur du 01/12/2026) :
- (a) chaque régime linéarisé de l'emploi (hausse, baisse) est stable ; cela ne prouve pas la
  stabilité du système commuté entre les deux, qui relève de F2 et de S2 ;
- (b) la convergence est lente : demi-vies de λ* de 177,8 à 589,5 tours (environ 15 à 49 ans à
  n_a = 12) à λ_e = 0,2, de 182,4 à 405,1 tours à λ_e = 2,5, de 215 à 512 depuis #340, de 172 à 303 depuis #338
  (mesurées par le test) ; aucun cycle n'est visible à l'échelle d'une partie (périodes de 922 à 3437 tours à λ_e = 0,2, de
  980 à 4036 à λ_e = 2,5, au moins 1 163 depuis #340, 1 147 depuis #338) ;
- (c) la nature de la racine dominante n'est pas robuste près d'une égalité des deux régimes ou
  d'un changement de mode dominant : aux cas observés de `NATURE_NON_ROBUSTE` (six depuis
  #338 : η_r ×2 et ζ ×0,5, aux trois π̄ ; sept depuis #340 : a_I ×2 à 0 %, η_r ×2 à 2 %, λ_ti ×2, vitesses ×2 à 2 et 10 %), λ* est publiée « nature non robuste,
  période non publiée » au lieu de sa nature et de sa période, avec l'écart des rayons des deux
  régimes. La liste est exactement celle des cas observés où λ* est réelle positive
  (le seul critère qui la sépare du reste de la grille, audit n2), sans seuil nouveau ; elle est
  contrôlée dans les deux sens : une racine réelle hors de la liste, ou un cas de la liste
  redevenu complexe, fait échouer le test (audit n1).

**Constat à λ_e = 0,2** (publié jusqu'à #163, remplacé) : séparation minimale des racines déclarées
1,14e−4 (seuil 1e−4), λ_w ×2, π̄ = 10 %, régime de hausse, racine de E^CB. À λ_e = 0,30 : séparation
minimale 1,126e−5 (a_I ×0,5, π̄ = 10 %, baisse, E^CB), publiée par
`test_controles_de_p428_a_chaque_branche`.

**À λ_e = 0,30** (calibration de #163, rang 4 ; verdict visé par le mainteneur le 02/12/2026) : sous
l'ancien critère de séparation, la branche « a_I ×0,5 » à π̄ = 10 % était refusée (E^CB à
4,884e−5 de la racine voisine en hausse, 1,126e−5 en baisse) : « S1 non établi », verdict qui reste
publié. Sous le contrôle de robustesse de l'attribution (décision du mainteneur du 01/12/2026,
#243), cette lecture est rendue (écart entre attributions 0, ρ_c = 0,99817032 en hausse, pire
régime) et la séparation publiée avec la mention « racine quasi double, sans effet sur ρ_c ». Les
mesures (pire branche, marge conjointe, réserve (c) à neuf cas) sont publiées par les tests.

**Banc** : celui de la branche de référence (`test_linearisation_du_socle.py`, rang 5) — socle
complet (blocs 2 à 9 réels), tables alignées sur le sentier du script, ν_G = 1,15, état initial
résolu, pas 0, sans scénario — à chaque branche de la grille G et à chaque π̄ ∈ {0 ; 2 % ; 10 %}.

**Grille G** (P428 ; avis de `macro`, rang 1 de la ligne 15, § 1.4), branches de la maquette
(`maquette_conjointe.branches_grille`, `branches_ajoutees`), comparées une à une : la calibration
T1 ; huit vitesses (λ_v, λ_IN, λ_w, λ_N, λ_μ, λ_H, λ_ti, λ_e) et cinq gains (a_I, a_π, ψ_ξ, β,
η_r) ×0,5 et ×2 ; toutes les vitesses ensemble ×0,5 et ×2 (a_U sans objet, M32) : 29 branches ;
puis ζ ×0,5 et ×2 (ζ ∈ {4 ; 8 ; 16}) : 31 branches. Valeurs centrales : celles du script
(`etat_stationnaire.Parametres`), égales aux tables du moteur (contrôlé).

**Construction d'une branche** (§ 1.4) : le sentier est résolu à nouveau par le script à la
valeur variée (`socle.sentier(π̄, **{nom: base × f})`) pour les paramètres que lit le résolveur
(ζ, η_r) ou que portent les tables alignées sur le sentier (a_I, a_π, λ_e) ; les autres, et ζ et
η_r dans la table du bloc 6, sont variés dans les tables du moteur par `varier`. La re-résolution
ne change pas l'état initial (audit, m1 : identique au bit à celui de la calibration pour les
cinq paramètres, ×0,5 et ×2, aux trois π̄, contrôlé par `test_grille_g_recentree_sur_t1`) : ζ et
η_r n'agissent qu'hors du sentier, a_I, a_π et λ_e sur des écarts nuls à l'état stationnaire.
Elle est gardée : P428 la prescrit, et c'est par elle que la table du bloc 8 porte a_I, a_π et
λ_e variés (`socle.parametres_du_sentier`, réserve R1) ; pour ζ et η_r, elle est inoffensive.

**Critères, écrits avant l'essai** (P428, P429 ; décisions du mainteneur du 01/12/2026), seuils
lus dans l'outil, non déplacés ; à chaque branche et chaque π̄ :
- contrôle d'activité : chaque valeur relue dans la table du moteur égale base × f exactement
  (`controler_activite`) ; contrôle d'effet (audit, m2) : le couple (ρ_c hausse, ρ_c baisse) de
  chaque branche diffère de celui de la calibration au même π̄ ;
- résidu du point fixe ≤ 1e−12 ; huit lignes structurelles sorties (hors diagonale ≤ 1e−12,
  |diag − c| ≤ 1e−9) ; un seul coude (σ₂/σ₁ de J⁺ − J⁻ ≤ 1e−7) ; racines nominale et de E^CB
  identifiées (1e−8, 1e−7) : exécutés par `lecture_du_socle`, qui refuse ; une autre valeur
  propre à moins de 1e−4 de c n'est plus un refus mais un contrôle de robustesse de
  l'attribution (décision du mainteneur du 01/12/2026, #243 : écarts de ρ_c et de λ* ≤ 1e−7
  entre attributions, nature inchangée, sinon refus), la séparation publiée avec la mention
  « racine quasi double, sans effet sur ρ_c » ; l'ancien critère (refus sous 1e−4) a rendu
  « S1 non établi » à λ_e = 0,30 (a_I ×0,5, π̄ = 10 %), verdict qui reste publié ;
- **verdict** (`verdict_s1`, pire des deux régimes de l'emploi) : « < 1 » si ρ_c < 1 − 1e−6 ;
  « non tenu » si ρ_c ≥ 1 + 1e−6 ; « indéterminé » dans la bande (échec explicite, rapport au
  mainteneur) ; publié sur 29 et sur 31 branches, à chacun des trois π̄, avec la nature, la
  demi-vie et la période en tours de λ* et la marge 1 − ρ_c, la maquette en regard (lecture (c),
  même branche) ;
- **marge conjointe**, mesure sans seuil : facteur commun de β, a_π et η_r où ρ_c passe 1, π̄ = 2 %.
  Jusqu'à #340, bissection de la maquette sur [1 ; 2,9] (a_π < 1,5 impose f < 3), publiée « ≥ 2,9
  (domaine de a_π) » faute de passage ; depuis, encadrement par régime de la frontière de la
  maquette (`ENCADREMENT_DE_LA_MARGE`), pire régime publié : 1,90. Même forme pour a_π seul
  (`ENCADREMENT_DE_A_PI`). La valeur de la frontière n'est soumise à aucun seuil.

Concordance avec la maquette, stabilité au pas et contrôle du registre sont des critères de la
branche de référence (rang 5, `test_linearisation_du_socle.py`), non repris ici (avis de `macro`,
Q5). L'écart au rayon de la maquette est publié par branche, sans seuil (le seuil de 1e−8 de
§ 1.5 ne porte que sur la branche de référence).
"""

import dataclasses
import time

import pytest

from nations.assemblage import socle as assemblage
from nations.moteur import ordonnanceur as ordo
from nations.moteur.parametres import varier
from nations.moteur.parametres.ensemble import PARAMETRES_DE_REFERENCE
from nations.moteur.phases import PHASES

POINTS_PI = (0.0, 0.02, 0.10)
BRANCHES_DE_G = 29
BRANCHES_AVEC_ZETA = 31
# Paramètres de la grille re-résolus par le script (P428, § 1.4) : lus par le résolveur ou portés
# par les tables alignées sur le sentier (`socle.PARAMETRES_DES_TABLES_DU_SENTIER`).
RESOLUS_PAR_LE_SCRIPT = frozenset({"zeta", "eta_r", "eta_D", "phi_b", "a_I", "a_pi", "lambda_e"})
# Réserve (c) du visa (décision du mainteneur du 01/12/2026) : (branche, π̄) où la nature de λ*
# n'est pas robuste (égalité des régimes ou changement de mode dominant), cas observés au rang 6
# où λ* est réelle positive ; publiés « nature non robuste, période non publiée ». Contrôlée dans
# les deux sens dans `test_nature_de_la_racine_dominante`. Constante de test observée (P423) : à
# λ_e = 0,30 (#163, rang 4), les huit cas du rang 6 restent réels positifs et (« lambda_ti ×2 »,
# 10 %) le devient (régime de baisse), d'où neuf cas. À λ_e = 2,7 (#163 sous Ball, 1994, PR #240),
# (« lambda_ti ×2 », 2 %) le devient aussi (régime de baisse), d'où dix cas. Sous l'épargne sensible au
# taux (#340, M54), cinq des dix redeviennent complexes et deux s'ajoutent, d'où sept cas. Avec le rappel de dette
# (#338, M53), un seul des sept reste et cinq s'ajoutent, d'où six cas.
NATURE_NON_ROBUSTE = frozenset({
    (nom, pi) for nom in ("eta_r ×2", "zeta ×0.5") for pi in (0.0, 0.02, 0.10)})


@dataclasses.dataclass(frozen=True)
class Branche:
    """Lecture de S1 d'une branche à π̄ : variations (nom, f), valeurs attendues (radical, nom)
    → base × f, paramètres de l'ordonnanceur, lecture de l'outil, racine (c) de la maquette par
    régime."""

    nom: str
    pi: float
    facteurs: tuple[tuple[str, float], ...]
    attendues: dict
    parametres: object
    lecture: object
    maquette: dict


def table_du_parametre(nom):
    """Table du moteur qui porte le paramètre `nom` (une seule attendue)."""
    tables = [f.name for f in dataclasses.fields(PARAMETRES_DE_REFERENCE)
              if dataclasses.is_dataclass(getattr(PARAMETRES_DE_REFERENCE, f.name))
              and nom in {g.name for g in dataclasses.fields(getattr(PARAMETRES_DE_REFERENCE,
                                                                      f.name))}]
    assert len(tables) == 1, (nom, tables)
    return tables[0]


def construire(socle, linearisation, pi, facteurs):
    """Ordonnanceur, état initial et valeurs attendues d'une branche (§ 1.4), activité
    contrôlée."""
    base = socle.script().Parametres()
    au_script = {nom: getattr(base, nom) * f for nom, f in facteurs if nom in RESOLUS_PAR_LE_SCRIPT}
    aux_tables = {}
    for nom, f in facteurs:
        radical = table_du_parametre(nom)
        if radical not in socle.PARAMETRES_DES_TABLES_DU_SENTIER:
            aux_tables.setdefault(radical, {})[nom] = getattr(base, nom) * f
    sentier = socle.sentier(pi, **au_script)
    parametres = dataclasses.replace(
        PARAMETRES_DE_REFERENCE,
        **{radical: varier(getattr(PARAMETRES_DE_REFERENCE, radical), **valeurs)
           for radical, valeurs in sorted(aux_tables.items())})
    o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(),
                       socle.parametres_du_sentier(sentier, parametres), assemblage.ENTREES_DU_SOCLE)
    attendues = {(table_du_parametre(nom), nom): getattr(base, nom) * f for nom, f in facteurs}
    linearisation.controler_activite(o.parametres, attendues)
    return o, socle.etat_initial(sentier), attendues


def lire_branche(socle, linearisation, pi, facteurs):
    """Lecture de S1 d'une branche (contrôles de P428 au pas de l'outil), valeurs attendues et
    paramètres de l'ordonnanceur."""
    o, e, attendues = construire(socle, linearisation, pi, facteurs)
    return (linearisation.lecture_du_socle(e, o, pi, assemblage.ENTREES_SANS_SCENARIO), attendues,
            o.parametres)


@pytest.fixture(scope="module")
def grille(socle, linearisation, maquette):
    """(branches, durée en s) : les 31 branches de la grille G augmentée de ζ, aux trois π̄,
    dans l'ordre de la maquette ; tout refus de l'outil remonte (condition d'arrêt)."""
    debut = time.perf_counter()
    rendus = []
    for nom, facteurs in maquette.branches_grille() + maquette.branches_ajoutees():
        for pi in POINTS_PI:
            lecture, attendues, parametres = lire_branche(socle, linearisation, pi, facteurs)
            par = maquette.parametres_socle(pi, facteurs=dict(facteurs))
            # Même branche : le paramètre de la maquette égale la valeur relue dans le moteur.
            for (radical, champ), valeur in attendues.items():
                assert getattr(par, champ) == valeur, (nom, champ)
            rendus.append(Branche(nom, pi, facteurs, attendues, parametres, lecture,
                                  {r: maquette.lectures(par, r).suivante
                                   for r in linearisation.REGIMES}))
    return tuple(rendus), time.perf_counter() - debut


def test_grille_g_recentree_sur_t1(maquette, socle, linearisation):
    """29 branches de G puis 31 avec ζ ×0,5 et ×2 (ζ ∈ {4 ; 8 ; 16}) ; valeurs centrales du
    script égales aux tables du moteur ; paramètres re-résolus par le script : ζ, η_r, a_I, a_π,
    λ_e (P428, § 1.4), dont la re-résolution laisse l'état initial identique au bit à celui de
    la calibration, ×0,5 et ×2, aux trois π̄ (audit, m1)."""
    g, ajoutees = maquette.branches_grille(), maquette.branches_ajoutees()
    assert len(g) == BRANCHES_DE_G and len(g) + len(ajoutees) == BRANCHES_AVEC_ZETA
    assert g[0] == ("calibration", ())
    base = socle.script().Parametres()
    assert {base.zeta * f for _, ((_, f),) in ajoutees} == {4.0, 16.0} and base.zeta == 8.0
    noms = {nom for _, facteurs in g + ajoutees for nom, _ in facteurs}
    assert noms == set(maquette.VITESSES_GRILLE + maquette.GAINS_GRILLE + maquette.AJOUTS_GRILLE)
    lus_par_le_script = set(socle.script().CORRESPONDANCE_DES_ENTREES.values()).union(
        *(t.values() for t in socle.PARAMETRES_DES_TABLES_DU_SENTIER.values()))
    # η_D et φ_b ne sont pas des branches de G : η_D a son propre test (`test_verdict_s1_aux_bouts_de_la_plage_de_eta_D`),
    # φ_b est varié par les outils des fiches (φ_b = 0, #338).
    assert (noms & lus_par_le_script) | {"eta_D", "phi_b"} == RESOLUS_PAR_LE_SCRIPT
    for nom in sorted(noms):
        assert linearisation.valeur_relue(PARAMETRES_DE_REFERENCE, table_du_parametre(nom),
                                          nom) == getattr(base, nom), nom
    for pi in POINTS_PI:
        calibration = socle.etat_initial(socle.sentier(pi))
        for nom in sorted(RESOLUS_PAR_LE_SCRIPT):
            for f in (0.5, 2.0):
                assert socle.etat_initial(socle.sentier(pi, **{nom: getattr(base, nom) * f})) \
                    == calibration, (pi, nom, f)


def test_variation_inactive_refusee(socle, linearisation):
    """Le contrôle d'activité refuse une valeur relue différente de base × f : ζ ×2 au script
    seul, tables de référence passées telles quelles à l'ordonnanceur, ne passe pas. Par
    `parametres_du_sentier`, la table de référence est désormais alignée sur le sentier et la
    variation est active ; une table de l'appelant qui garderait ζ de base est refusée (#327)."""
    base = socle.script().Parametres()
    sentier = socle.sentier(0.02, zeta=2.0 * base.zeta)
    attendues = {("investissement", "zeta"): 16.0}
    o = ordo.assembler(PHASES, assemblage.blocs_du_socle_complet(), PARAMETRES_DE_REFERENCE,
                       assemblage.ENTREES_DU_SOCLE)
    with pytest.raises(linearisation.VariationInactive, match="zeta"):
        linearisation.controler_activite(o.parametres, attendues)
    linearisation.controler_activite(socle.parametres_du_sentier(sentier), attendues)
    sans_zeta = dataclasses.replace(PARAMETRES_DE_REFERENCE, investissement=varier(
        PARAMETRES_DE_REFERENCE.investissement,
        lambda_ti=2.0 * PARAMETRES_DE_REFERENCE.investissement.lambda_ti.valeur))
    with pytest.raises(socle.TableHorsDuSentier, match="zeta"):
        socle.parametres_du_sentier(sentier, sans_zeta)


def test_controles_de_p428_a_chaque_branche(grille, linearisation, publier):
    """À chaque branche et chaque π̄ : activité (valeur relue = base × f, au bit), résidu du point
    fixe, lignes structurelles, un seul coude, racines déclarées, aux seuils de P428."""
    lin_ = linearisation
    branches, duree = grille
    assert len(branches) == BRANCHES_AVEC_ZETA * len(POINTS_PI)
    pires = dict.fromkeys(("residu", "hors", "diag", "rang", "valeur", "vecteur"), 0.0)
    separation, quasi_doubles = (float("inf"), None), []
    for b in branches:
        li = b.lecture.linearisation
        assert len(li.noms) == 36
        lin_.controler_activite(b.parametres, b.attendues)
        assert li.residu <= lin_.SEUIL_POINT_FIXE, (b.nom, b.pi)
        assert len(li.structurelles) == 9
        for s in li.structurelles:
            assert s.hors_diagonale <= lin_.SEUIL_HORS_DIAGONALE, (b.nom, b.pi, s.nom)
            assert s.ecart_diagonale <= lin_.SEUIL_DIAGONALE, (b.nom, b.pi, s.nom)
        assert li.rapport_rang_un <= lin_.SEUIL_RANG_UN, (b.nom, b.pi)
        pires["residu"] = max(pires["residu"], li.residu)
        pires["hors"] = max(pires["hors"], *(s.hors_diagonale for s in li.structurelles))
        pires["diag"] = max(pires["diag"], *(s.ecart_diagonale for s in li.structurelles))
        pires["rang"] = max(pires["rang"], li.rapport_rang_un)
        for regime in lin_.REGIMES:
            idents = b.lecture.lectures[regime].identifications
            assert [i.nom for i in idents] == ["nominale", "E^CB"]
            for i in idents:
                assert i.ecart <= lin_.SEUIL_VALEUR_PROPRE, (b.nom, b.pi, regime, i.nom)
                assert i.residu_vecteur <= lin_.SEUIL_VECTEUR_PROPRE, (b.nom, b.pi, regime, i.nom)
                # Racine quasi double (#243) : lecture rendue, donc attribution sans effet.
                assert i.quasi_double == (i.separation < lin_.SEPARATION), (b.nom, b.pi, regime)
                if i.quasi_double:
                    assert b.lecture.lectures[regime].ecart_d_attribution <= lin_.SEUIL_PAS
                    quasi_doubles.append(
                        f"{b.nom}, π̄ = {100 * b.pi:g} %, {regime} : {lin_.mention_de_separation(i)} "
                        f"(écart de ρ_c et de λ* entre attributions "
                        f"{b.lecture.lectures[regime].ecart_d_attribution:.1e}, seuil 1e−7)")
                pires["valeur"] = max(pires["valeur"], i.ecart)
                pires["vecteur"] = max(pires["vecteur"], i.residu_vecteur)
                separation = min(separation, (i.separation, (b.nom, b.pi, regime, i.nom)),
                                 key=lambda paire: paire[0])
    publier(f"Contrôles de P428 sur la grille G augmentée (#231, rang 6) : {len(branches)} "
            f"lectures (31 branches × 3 π̄), {duree:.1f} s", [
                (f"activité : {sum(len(b.attendues) for b in branches)} valeurs relues = base × f "
                 "au bit"),
                (f"pire résidu du point fixe {pires['residu']:.1e} (seuil 1e−12) ; lignes "
                 f"structurelles : hors diagonale {pires['hors']:.0e} (1e−12), |diag − c| "
                 f"{pires['diag']:.1e} (1e−9) ; σ₂/σ₁ de J⁺ − J⁻ {pires['rang']:.1e} (1e−7)"),
                (f"racines déclarées : |λ − c| ≤ {pires['valeur']:.1e} (1e−8), résidu du vecteur "
                 f"≤ {pires['vecteur']:.1e} (1e−7), séparation minimale {separation[0]:.2e} "
                 f"({separation[1][0]}, π̄ = {100 * separation[1][1]:g} %, {separation[1][2]}, "
                 f"racine {separation[1][3]}) ; racines quasi doubles (séparation < 1e−4, #243) : "
                 f"{len(quasi_doubles)}"), *quasi_doubles])


def _tours(x):
    """Durée en tours à une décimale, « — » si sans objet (racine réelle positive, ρ ≥ 1)."""
    return "—" if x is None else f"{x:.1f}"


def test_effet_de_chaque_variation(grille, linearisation):
    """Contrôle d'effet (audit, m2) : à chaque π̄, le couple (ρ_c hausse, ρ_c baisse) de chaque
    branche diffère de celui de la calibration ; l'activité (valeur relue = base × f) ne suffit
    pas à prouver que la variation atteint la carte."""
    for pi in POINTS_PI:
        branches = [b for b in grille[0] if b.pi == pi]
        assert branches[0].nom == "calibration"

        def couple(b):
            return tuple(b.lecture.lectures[r].rayon for r in linearisation.REGIMES)

        for b in branches[1:]:
            assert couple(b) != couple(branches[0]), (b.nom, pi)


@pytest.mark.parametrize("pi", POINTS_PI)
def test_verdict_s1_sur_la_grille(grille, linearisation, pi, publier):
    """Verdict de S1 (P428) à π̄, pire des deux régimes de l'emploi : « < 1 » attendu à chaque
    branche, publié sur 29 puis sur 31 branches ; par branche : ρ_c de chaque régime, verdict,
    nature, demi-vie et période en tours de λ* (régime pire), marge 1 − ρ_c, rayon de la maquette
    (lecture (c), pire des deux régimes) et écart moteur − maquette. Réserve (c) : aux cas de
    `NATURE_NON_ROBUSTE`, « égalité » et « nature non robuste, période non publiée » ; la liste est
    contrôlée par `test_nature_de_la_racine_dominante`. « indéterminé » : échec explicite (rapport au
    mainteneur) ; « non tenu » : condition d'arrêt, non un défaut du code."""
    lin_ = linearisation
    branches = [b for b in grille[0] if b.pi == pi]
    assert len(branches) == BRANCHES_AVEC_ZETA
    lignes, verdicts = [], []
    for b in branches:
        lus = b.lecture.lectures
        pire = max(lin_.REGIMES, key=lambda r: lus[r].rayon)
        lu = lus[pire]
        verdict = lin_.verdict_s1(b.lecture.rayon)
        verdicts.append((b.nom, b.lecture.rayon, verdict))
        rayon_maquette = max(abs(z) for z in b.maquette.values())
        if (b.nom, pi) in NATURE_NON_ROBUSTE:
            ecart = abs(lus["hausse"].rayon - lus["baisse"].rayon)
            racine = (f"λ* nature non robuste, période non publiée (écart des régimes "
                      f"{ecart:.1e})")
        else:
            racine = f"λ* ({pire}) {lu.nature}, période {_tours(lu.periode)} t"
        lignes.append(
            f"{b.nom} : ρ_c hausse {lus['hausse'].rayon:.8f}, baisse {lus['baisse'].rayon:.8f} ; "
            f"« {verdict} » ; {racine} ; demi-vie {_tours(lu.demi_vie)} t ; marge "
            f"{1.0 - b.lecture.rayon:.3e} ; maquette {rayon_maquette:.8f} (écart "
            f"{b.lecture.rayon - rayon_maquette:+.1e})")
    for etiquette, nombre in (("G", BRANCHES_DE_G), ("G + ζ", BRANCHES_AVEC_ZETA)):
        partie = verdicts[:nombre]
        nom, rayon, _ = max(partie, key=lambda v: v[1])
        decides = {v for _, _, v in partie}
        global_ = ("non tenu" if "non tenu" in decides
                   else "indéterminé" if "indéterminé" in decides else "< 1")
        lignes.append(f"verdict sur {etiquette} ({nombre} branches) : « {global_} » ; pire branche "
                      f"{nom}, ρ_c = {rayon:.8f}, marge {1.0 - rayon:.3e}")
    publier(f"Verdict de S1 sur la grille G, π̄ = {100 * pi:g} % (#231, rang 6 ; « S1 tenu sur le "
            "moteur », visa du mainteneur du 01/12/2026, P421)", lignes)
    indetermines = [v for v in verdicts if v[2] == "indéterminé"]
    if indetermines:
        pytest.fail(f"verdict « indéterminé » (|ρ_c − 1| ≤ 1e−6) : rapport au mainteneur, P428 : "
                    f"{indetermines}")
    assert all(v == "< 1" for _, _, v in verdicts), [v for v in verdicts if v[2] != "< 1"]


def test_nature_de_la_racine_dominante(grille, linearisation):
    """Réserve (c) du visa : λ* (régime pire) est complexe hors de `NATURE_NON_ROBUSTE`, réelle sur la
    liste, aux trois π̄ ; contrôle dans les deux sens."""
    reelles = set()
    for b in grille[0]:
        lus = b.lecture.lectures
        if lus[max(linearisation.REGIMES, key=lambda r: lus[r].rayon)].nature != "complexe":
            reelles.add((b.nom, b.pi))
    assert reelles == NATURE_NON_ROBUSTE, (sorted(reelles - NATURE_NON_ROBUSTE), sorted(NATURE_NON_ROBUSTE - reelles))


@pytest.mark.parametrize("facteur", [0.5, 2.0])
def test_verdict_s1_aux_bouts_de_la_plage_de_eta_D(socle, linearisation, facteur, publier):
    """Critère 3 de #340 : rayon < 1 à η_D = 1,25 et 5 (table × 0,5 et × 2), aux trois π̄, pire des deux
    régimes, état initial inchangé ; activité contrôlée par `construire`. Le rayon y diffère de celui
    de la calibration : η_D entre bien dans la carte. Mutation : H4 sans le facteur e^{−η_D x}."""
    lignes = []
    for pi in POINTS_PI:
        reference = lire_branche(socle, linearisation, pi, ())[0]
        lecture = lire_branche(socle, linearisation, pi, (("eta_D", facteur),))[0]
        assert linearisation.verdict_s1(lecture.rayon) == "< 1", (pi, lecture.rayon)
        assert abs(lecture.rayon - reference.rayon) > 1e-6, (pi, lecture.rayon, reference.rayon)
        lignes.append(f"π̄ = {100 * pi:g} % : ρ_c = {lecture.rayon:.8f} ; à η_D = 2,5, {reference.rayon:.8f}")
    publier(f"S1 (J3) à η_D = {2.5 * facteur:g} (#340, critère 3)", lignes)


# Grille croisée du critère 3 de #338 (fiche T2, § 11.2), écrite avant l'essai : facteurs de φ_b (0,05 par an) et de η_D (2,5).
GRILLE_CROISEE = tuple((phi_b, eta_D) for phi_b in (0.5, 1.0, 2.0) for eta_D in (0.5, 1.0, 2.0))
PAS_DU_GAIN = 1e-4  # par an, différence centrée


def gain_statique(es, par):
    """−dθ_G/dr̂* à la référence, normes et dette visée tenues : demande (part de la production potentielle) par unité de taux réel
    annuel. Négatif : une hausse du taux réel réduit la demande à long terme."""
    normes = es.normes_de(es.etat_stationnaire(par))
    bas, haut = (es.etat_stationnaire(par, r_neutre=par.rbar + h, controler=False, **normes)["theta_G"]
                 for h in (-PAS_DU_GAIN, PAS_DU_GAIN))
    return -(haut - bas) / (2 * PAS_DU_GAIN)


@pytest.mark.parametrize("phi_b, eta_D", GRILLE_CROISEE)
def test_verdict_s1_sur_la_grille_croisee_du_rappel_et_de_l_epargne(socle, linearisation, phi_b, eta_D, publier):
    """Critère 3 de #338 (§ 11.2) : aux neuf points φ_b × η_D, autres réglages au centre et aux trois π̄, rayon < 1, pire des deux
    régimes, et gain statique de la demande au taux réel strictement négatif. Une racine non attribuable (`RacineNonAttribuable`)
    remonte : la lecture est « non mesurable », jamais comptée tenue. Hors du centre, le rayon diffère de celui de la calibration.
    Mutation : signe du rappel au pas ; gain lu avec le signe contraire."""
    facteurs = tuple((nom, f) for nom, f in (("phi_b", phi_b), ("eta_D", eta_D)) if f != 1.0)
    base, lignes = socle.script().Parametres(), []
    for pi in POINTS_PI:
        reference = lire_branche(socle, linearisation, pi, ())[0].rayon
        lecture, _, tables = lire_branche(socle, linearisation, pi, facteurs)
        assert (tables.finances_publiques.phi_b.valeur, tables.menages.eta_D) == (phi_b * base.phi_b, eta_D * base.eta_D)
        assert linearisation.verdict_s1(lecture.rayon) == "< 1", (pi, lecture.rayon)
        assert not facteurs or abs(lecture.rayon - reference) > 1e-6, (pi, lecture.rayon, reference)
        gain = gain_statique(socle.script(), socle.sentier(pi, phi_b=phi_b * base.phi_b, eta_D=eta_D * base.eta_D).par)
        assert gain < 0.0, (pi, gain)
        lignes.append(f"π̄ = {100 * pi:g} % : ρ_c = {lecture.rayon:.8f} ; demi-vie "
                      f"{linearisation.demi_vie(lecture.rayon):.0f} tours ; gain statique {gain:.3f}")
    publier(f"S1 (J3) à φ_b = {phi_b * base.phi_b:g} et η_D = {eta_D * base.eta_D:g} (#338, critère 3)", lignes)


# Encadrements de la frontière de stabilité sur le moteur (#340 ; `monnaie`, accord de `macro`), fixés d'avance d'après
# la maquette : régime de l'emploi → (point bas, rayon < 1 ; point haut, rayon ≥ 1), facteur commun de β, a_π et η_r.
# Points refixés d'avance, par la même méthode, sur la maquette avec rappel de dette (#338, critère 3) : marge 1,9055 et 2,0379,
# a_π de 1,386 à 1,390. Les limites publiées, 1,90 et 1,38, restent publiées (P709).
ENCADREMENT_DE_LA_MARGE = {"hausse": (1.90, 1.91), "baisse": (2.035, 2.04)}
POINTS_SOUS_LA_FRONTIERE = (1.25, 1.5, 1.75)  # rayon < 1 dans les deux régimes : la frontière encadrée est la première
ENCADREMENT_DE_A_PI = (1.385, 1.395)  # a_π seul, régime de hausse, aux trois π̄


def test_marge_conjointe(socle, linearisation, maquette, publier):
    """Marge conjointe, mesure sans seuil (P428, § 1.4 ; décision du mainteneur du 01/12/2026) : facteur commun de β,
    a_π et η_r où ρ_c passe 1, π̄ = 2 %. **Méthode changée** (#340, accord de `macro` et `monnaie`) : sous l'épargne
    sensible au taux, la bissection rencontre une racine quasi double que l'outil refuse d'attribuer
    (`RacineNonAttribuable`, #243) ; le moteur encadre désormais, régime par régime, la frontière de la maquette, à
    quatre conditions : points fixés d'avance (`ENCADREMENT_DE_LA_MARGE`) ; ρ_c < 1 au point bas et ≥ 1 au point haut,
    sans refus d'attribution (tout refus remonte) ; ρ_c < 1 aux points intermédiaires, donc première frontière ;
    ancienne valeur, « ≥ 2,9 (domaine de a_π) », gardée au journal des mesures. La marge publiée est celle du pire
    régime. Mutation : H4 sans le facteur e^{−η_D x} (rayon < 1 aux points hauts)."""
    def rayons(x):
        lecture = lire_branche(socle, linearisation, 0.02, tuple((nom, x) for nom in maquette.GAINS_ENSEMBLE))[0]
        return {r: lecture.lectures[r].rayon for r in linearisation.REGIMES}

    lus = {x: rayons(x) for x in (*POINTS_SOUS_LA_FRONTIERE, *(x for b in ENCADREMENT_DE_LA_MARGE.values() for x in b))}
    for x in POINTS_SOUS_LA_FRONTIERE:
        assert max(lus[x].values()) < 1.0, (x, lus[x])
    lignes = []
    for regime, (bas, haut) in ENCADREMENT_DE_LA_MARGE.items():
        assert lus[bas][regime] < 1.0 <= lus[haut][regime], (regime, lus)
        reference = maquette.frontiere_marge(regime)
        assert bas < reference < haut, (regime, reference)
        lignes.append(f"{regime} : entre ×{bas:g} (ρ_c {lus[bas][regime]:.6f}) et ×{haut:g} (ρ_c {lus[haut][regime]:.6f}) ; "
                      f"maquette ×{reference:.4f}")
    pire = min(ENCADREMENT_DE_LA_MARGE, key=lambda r: ENCADREMENT_DE_LA_MARGE[r][0])
    assert pire == "hausse" and lus[ENCADREMENT_DE_LA_MARGE["hausse"][1]]["baisse"] < 1.0
    publier("Marge conjointe sur le moteur, π̄ = 2 % (#231, #340 ; mesure sans seuil, encadrement par régime)",
            [*lignes, f"marge publiée : pire régime, {pire}, ×{ENCADREMENT_DE_LA_MARGE[pire][0]:.2f}"])


@pytest.mark.parametrize("pi", POINTS_PI)
def test_frontiere_de_a_pi(socle, linearisation, maquette, pi, publier):
    """a_π seul, autres réglages en vigueur (#340, `monnaie`, accord de `macro` ; mesure sans seuil, limite déclarée
    pour #322) : le rayon du régime de hausse passe 1 entre a_π = 1,385 et 1,395 (1,38 et 1,385 avant le rappel de dette, #338), le régime de baisse restant sous 1. Le
    domaine déclaré, a_π < 1,5, contient donc des valeurs instables. Témoin à a_π = 1 : sous 1. Mutation : H4 sans le
    facteur e^{−η_D x}."""
    base = socle.script().Parametres().a_pi

    def rayons(a_pi):
        lecture = lire_branche(socle, linearisation, pi, (("a_pi", a_pi / base),))[0]
        return {r: lecture.lectures[r].rayon for r in linearisation.REGIMES}

    bas, haut = ENCADREMENT_DE_A_PI
    lus = {a: rayons(a) for a in (1.0, bas, haut)}
    assert lus[bas]["hausse"] < 1.0 <= lus[haut]["hausse"], lus
    assert max(lus[1.0].values()) < 1.0 and max(x["baisse"] for x in lus.values()) < 1.0, lus
    publier(f"Frontière de a_π sur le moteur, π̄ = {100 * pi:g} % (#340 ; mesure sans seuil, critère S1 (J3))",
            [f"régime de hausse : ρ_c {lus[bas]['hausse']:.6f} à a_π = {bas:g}, {lus[haut]['hausse']:.6f} à {haut:g}"])

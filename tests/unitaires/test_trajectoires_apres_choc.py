"""Tests de l'outil `outils/trajectoires_apres_choc.py` (#88, #111 ; ligne 16 bis, rang 2).

- Fonctions de jugement et de publication propres à l'outil, sur des valeurs construites : écart
  au plancher 0,01, domaine C51, pas au plafond sur [T′ ; T], gain de long terme, choix de
  l'ordonnanceur de K-T par le numéro du pas, écart d'une lecture de #111 (points ou %), code de
  sortie sous `--strict`, empreintes brute et normalisée (règle de P531), comparaison au bit.
- Constantes déclarées (précisions de #88, § 6) : H et H′ des deux branches ζ contre les t½ lues
  avant l'essai, domaine de l'enveloppe non vide, pas de non-régression = H − 1 de S2.
- Essai court (`--court`, horizons fictifs, aucun verdict) : chaîne complète, contrôles de
  composition (i) à (iii) tenus au bit, nombre de statuts, empreintes recalculées, propriétés de
  signe des arrivées (r̂* − r̄ croît avec a) et du taux tenu de K-T (i_CB,0 − 0,01 aux tours 1 à
  n₂, puis i_CB,0).
- #274 : sous φ = 0, libellé de P563 réservé aux racines de C51 (M1) ; exception non typée en code 2
  (m1) ; nom de la branche ζ = 4 parmi les cas de `NATURE_NON_ROBUSTE` de S1 (m6).
- #278 : sous φ = 0, racine de C51 refusée par le contrôle de domaine « non classée ».
Chaque test énonce une propriété ; la mutation qu'il tue est nommée dans sa docstring.
"""

import hashlib
import importlib.util
import itertools
import math
import re
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]


def _charger(nom, chemin):
    if nom in sys.modules:
        return sys.modules[nom]
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def tac():
    return _charger("trajectoires_apres_choc", RACINE / "outils" / "trajectoires_apres_choc.py")


@pytest.fixture(scope="module")
def court(tac):
    """Sortie et code de l'essai court sous `--strict`."""
    return tac.executer(["--court", "--strict"])


def test_ecart_au_plancher_et_zero_positif(tac):
    """d = |x − x_c|/max(|x_c| ; 0,01) : absolu (× 100) sous le plancher, relatif au-dessus ; −0,0
    publié 0,0. Mutations : dénominateur |x_c| sans plancher ; signe du zéro gardé."""
    assert tac.ecart_relatif(0.002, 0.001) == pytest.approx(0.1)
    assert tac.ecart_relatif(0.6, 0.5) == pytest.approx(0.2)
    assert tac.ecart_relatif(-0.0009, -0.0008) == pytest.approx(0.01)
    assert f"{tac.zero_positif(-0.0):.3e}" == "0.000e+00"
    assert tac.zero_positif(-1e-20) == -1e-20


def test_grille_recopiee_egale_a_celle_de_racines_balayage(tac):
    """`GRILLE_BALAYAGE` égale au bit aux points évalués par `racines_balayage`, et le contrôle refuse
    une grille décalée. Mutation : contrôle qui ne compare rien."""
    tac.controler_grille()
    sauve = tac.GRILLE_BALAYAGE
    try:
        tac.GRILLE_BALAYAGE = sauve[:-1] + (sauve[-1] + 1e-12,)
        with pytest.raises(tac.ml().MesureRefusee):
            tac.controler_grille()
    finally:
        tac.GRILLE_BALAYAGE = sauve


def test_pas_au_plafond_sur_la_fenetre_fermee(tac):
    """Les deux bornes de [T′ ; T] comptent, rien hors de la fenêtre. Mutation : fenêtre ouverte à
    droite (`fin` exclu)."""
    regimes = ["plafond", "hausse", "baisse", "plafond", "hausse", "plafond"]
    assert tac.pas_au_plafond(regimes, 1, 3) == 1
    assert tac.pas_au_plafond(regimes, 3, 5) == 2
    assert tac.pas_au_plafond(regimes, 1, 2) == 0


def test_gain_de_long_terme_signe_et_cas_nul(tac):
    """Δθ_G/Δr̂ garde le signe du rapport ; Δr̂ nul : NaN, jamais une division par zéro. Mutation :
    rapport inversé."""
    assert tac.gain_de_long_terme(0.0022, 0.0070) == pytest.approx(0.0022 / 0.0070)
    assert tac.gain_de_long_terme(-0.011, -0.03) > 0
    assert math.isnan(tac.gain_de_long_terme(0.01, 0.0))


def test_ordonnanceur_de_k_t_choisi_par_le_pas(tac):
    """K-T : `avant` aux pas 0 à n₂ − 1 (tours 1 à n₂), `apres` dès le pas n₂ ; n₂ = ∞ : `avant`
    toujours. Mutation : `t <= n2` (un tour de trop)."""
    assert [tac.ordonnanceur_du_pas(t, 3, "a", "b") for t in range(5)] == ["a", "a", "a", "b", "b"]
    assert tac.ordonnanceur_du_pas(10 ** 6, math.inf, "a", "b") == "a"


def test_ecart_d_une_lecture_de_111(tac):
    """Écart relatif 100 (x/x_c − 1) en % pour un niveau, 100 (x − x_c) en points sinon. Mutation :
    écart relatif rapporté au choc."""
    assert tac.ecart_lu(1.01, 1.0, True) == pytest.approx(1.0)
    assert tac.ecart_lu(0.0232, 0.02, False) == pytest.approx(0.32)
    assert tac.ecart_lu(0.99, 1.0, True) < 0


def test_code_de_sortie(tac):
    """0 tenu, 1 non tenu, 2 non concluant ou arrêt ; un contrôle de composition non tenu : 2,
    même si le verdict est tenu. Mutation : composition ignorée."""
    assert tac.code_de_sortie("tenu", True) == 0
    assert tac.code_de_sortie("non tenu (3 quintuple(s))", True) == 1
    assert tac.code_de_sortie("non concluant (horizon : 1 ; racine : 0)", True) == 2
    assert tac.code_de_sortie("arrêt, aucun verdict (condition d'arrêt : 1 cas, rapport au mainteneur)",
                              True) == 2
    assert tac.code_de_sortie("tenu", False) == 2


def test_empreinte_normalisee_insensible_aux_seules_durees(tac):
    """L'empreinte normalisée ne dépend pas des durées des lignes « Durée » ; elle change si une
    autre ligne change, même si celle-ci contient « <nombre> s » ; l'empreinte brute change avec
    une durée. Mutations : normalisation appliquée à toutes les lignes ; durées non normalisées."""
    a = ["x = 1.25 s", "Durée : totale : 12.3 s"]
    b = ["x = 1.25 s", "Durée : totale : 47.0 s"]
    c = ["x = 1.26 s", "Durée : totale : 12.3 s"]
    (ba, na), (bb, nb), (_, nc) = (tac.empreintes(lignes) for lignes in (a, b, c))
    assert na == nb and ba != bb and nc != na
    attendu = hashlib.sha256("x = 1.25 s\nDurée : totale : <durée> s\n".encode()).hexdigest()
    assert na == attendu


def test_comparaison_au_bit(tac):
    """−0,0 et 0,0 diffèrent au bit ; une série trop courte n'est pas égale. Mutation : `==` sur
    les flottants ; troncature muette."""
    assert tac.au_bit([0.0]) != tac.au_bit([-0.0])
    assert tac.comparer_au_bit([1.0, 2.0], [1.0, 2.0, 3.0], 2)
    assert not tac.comparer_au_bit([1.0], [1.0, 2.0], 2)
    assert tac.virgule(-0.01) == "−0,01" and tac.virgule(1.05) == "1,05"


def test_horizons_declares_contre_les_racines_lues_avant_l_essai(tac):
    """H = ⌈25 t½⌉ pour les t½ déclarées (précisions de #88, § 6 : 232,7708 et 225,8215 pas) ;
    H′ = H − ⌈5 t½⌉ = 4 656 et 4 516 ; T′ − W − ℓ > 0 ; non-régression au pas H − 1 de S2.
    Mutations : k = 24 ; H′ calculé sur T ; table des H permutée."""
    ml = tac.ml()
    lus = {8.0: (232.7708, 1742.45), 4.0: (225.8215, 3415.46)}
    attendu_hp = {8.0: 4656, 4.0: 4516}
    for zeta, (t_demi, periode) in lus.items():
        racine = ml.Racine(t_demi, periode, "déclarée")
        H = tac.H_DECLARES_88[zeta]
        ml.controler_horizon(H, racine, tac.K_DEMI_VIES)
        assert H == ml.horizon(racine, tac.K_DEMI_VIES)
        assert H - racine.D == attendu_hp[zeta]
        assert H - 1 - racine.D - racine.W - racine.ell > 0
    assert tac.PAS_NON_REGRESSION == ml.H_DECLARES[0.02]["calibration"][0] - 1
    assert tac.NON_EXECUTES == {(4.0, 0.95)}


def _valeurs(lignes, motif):
    return [float(m.group(1)) for ligne in lignes for m in [re.search(motif, ligne)] if m]


def test_essai_court(tac, court):
    """Essai court : aucun verdict, code 0 sous `--strict` (2 si un contrôle de composition n'était
    pas tenu) ; contrôles de composition (i) à (iii)
    tenus au bit ; 20 statuts à ζ = 8 et 15 à ζ = 4 (θ_G × 0,95 non exécuté à ζ = 4) ; empreintes
    du pied égales à celles des lignes précédentes ; sous φ = 0, huit racines publiées, avec le
    libellé de P563 dans C51 et « non classée » hors de C51 (#274). Mutations : composition de K-Gp, de K-T ou de K-A différente de celle des bancs ;
    θ_G × 0,95 exécuté à ζ = 4 ; empreinte calculée sur une autre liste."""
    lignes, code = court
    assert code == 0
    assert any(ligne.startswith("agrégation de l'essai court (aucun verdict)") for ligne in lignes)
    assert not any(ligne.startswith("VERDICT") for ligne in lignes)
    controles = [ligne for ligne in lignes if re.match(r"  \((i|ii|iii)\) ", ligne)]
    assert len(controles) == 4 and all(ligne.endswith(": tenu") for ligne in controles)
    assert any(ligne.startswith("ζ = 8 : 20 statut(s)") for ligne in lignes)
    assert any(ligne.startswith("ζ = 4 (sensibilité, hors verdict) : 15 statut(s)") for ligne in lignes)
    racines = [ligne for ligne in lignes if " ; dans C51 : " in ligne]
    assert len(racines) == 8
    assert all((tac.LIBELLE_PHI_NUL in ligne) != (tac.LIBELLE_HORS_C51 in ligne) for ligne in racines), (
        "racine de C51 refusée par le contrôle de domaine (#278) : revoir la phrase de "
        "sec:finances_publiques-conditions")
    assert all((tac.LIBELLE_PHI_NUL in ligne) == (" ; dans C51 : oui ; " in ligne) for ligne in racines)
    brute, normalisee = tac.empreintes(lignes[:-2])
    assert lignes[-2].endswith(brute) and lignes[-1].endswith(normalisee)


def test_signe_des_arrivees_et_taux_tenu_de_k_t(tac, court):
    """Propriétés de mécanisme sur l'essai court : à ζ = 8, r̂*(T) − r̄ croît strictement avec a
    et change de signe entre 0,99 et 1,01 (une dépense accrue se ferme par un taux neutre plus
    haut) ; sous K-T(−0,01 ; 120 ; dans), i_CB vaut i_CB,0 − 1 point aux tours 1 à 120, puis i_CB,0
    (écart nul au contrôle au tour 240). Mutations : facteur appliqué à l'envers ; retour au
    taux après n₂ omis."""
    lignes, _ = court
    debut = lignes.index(next(ligne for ligne in lignes if ligne.startswith("=== #88, ζ = 8")))
    fin = lignes.index(next(ligne for ligne in lignes if ligne.startswith("=== #88, ζ = 4")))
    ecarts = _valeurs(lignes[debut:fin], r"r̂\*\(T\) − r̄ = ([-+0-9.e]+) point")
    assert len(ecarts) == 4
    assert all(a < b for a, b in itertools.pairwise(ecarts))
    assert ecarts[1] < 0 < ecarts[2]
    i = lignes.index(next(ligne for ligne in lignes if ligne.startswith("--- K-T(−0,01 ; 120 ; dans)")))
    bloc = lignes[i:i + 120]
    assert _valeurs(bloc, r"tour 120 \(pas 119\), i_CB : .* écart ([-+0-9.e]+) point") == pytest.approx([-1.0], abs=1e-9)
    assert _valeurs(bloc, r"tour 240 \(pas 239\), i_CB : .* écart ([-+0-9.e]+) point") == pytest.approx([0.0], abs=1e-9)


def test_domaine_vide_sans_arret_du_moteur_publie_la_condition_4(tac, monkeypatch):
    """§ 13, condition 4, des précisions de #88 : un domaine d'enveloppe vide sans arrêt du moteur
    (série r̂* de K-Gp(1,05) tronquée : `enveloppe` lève `HorsDuDomaine`) publie « condition d'arrêt
    4 … : rapport au mainteneur » à ζ = 8 et « signalé : condition d'arrêt 4 … » à ζ = 4 ; le décompte
    reste celui de S2 (un seul cas, le statut compté par `agreger`). Mutations : ligne omise ; ligne
    ajoutée à `arrets` (deux cas)."""
    vraie = tac.series_88
    ml = tac.ml()

    def series_88(traj):
        rendus = vraie(traj)
        if traj.nom == "K-Gp(1,05)":
            s = rendus["r̂*"]
            rendus["r̂*"] = ml.Serie(s.dernier - 5, s.valeurs[-6:])
        return rendus
    monkeypatch.setattr(tac, "series_88", series_88)
    lignes, code = tac.executer(["--court", "--strict"])
    assert code == 0
    r8 = [ligne for ligne in lignes if ligne.startswith("  condition d'arrêt 4 : K-Gp(1,05), ζ = 8, r̂* : "
                                                       "arrêt sans verdict")]
    r4 = [ligne for ligne in lignes if ligne.startswith("  signalé : condition d'arrêt 4 : K-Gp(1,05), ζ = 4, "
                                                       "r̂* : arrêt sans verdict")]
    assert len(r8) == 1 and r8[0].endswith(": rapport au mainteneur") and len(r4) == 1
    assert ("agrégation de l'essai court (aucun verdict) : arrêt, aucun verdict (condition d'arrêt : 1 cas, "
            "rapport au mainteneur)") in lignes


_R_PHI_NUL = re.compile(r"r̂ = (-?[0-9.]+) % ; .* ; dans C51 : (oui|non) ;")


def test_libelle_de_p563_reserve_aux_racines_de_c51(tac):
    """φ = 0, ζ = 4 (D-88-3 ; #274, M1) : une racine hors de C51, (−5 % ; 100 %], est « non classée »
    et ne porte pas « non attractif » ; une racine de C51 porte le libellé de P563. Appel direct de
    `lignes_phi_nul`. Mutation : libellé de P563 ajouté sans condition."""
    M = tac.ml()
    sortie = []
    tac.lignes_phi_nul(M.modules().rs.construire(tac.PI, M.valeurs_absolues(tac.FACTEURS_DE_BRANCHE[4.0])),
                       sortie)
    vues = {"oui": 0, "non": 0}
    for ligne in sortie:
        lu = _R_PHI_NUL.search(ligne)
        if lu is None:
            continue
        r, dans = float(lu.group(1)) / 100.0, lu.group(2)
        assert (dans == "oui") == (-0.05 < r <= 1.00), ligne
        vues[dans] += 1
        if dans == "oui":
            assert ligne.endswith(f" ; {tac.LIBELLE_PHI_NUL}") and "non attractif" in ligne, (
                f"{ligne} : racine de C51 sans le libellé de P563, refusée par le contrôle de domaine ? "
                "(#278) : revoir la phrase de sec:finances_publiques-conditions")
        else:
            assert ligne.endswith(f"dans C51 : non ; {tac.LIBELLE_HORS_C51}"), ligne
            assert "non attractif" not in ligne and "P563" not in ligne, ligne
    assert vues["oui"] >= 1 and vues["non"] >= 1, vues


def test_racine_de_c51_refusee_par_le_controle_de_domaine_non_classee(tac, monkeypatch):
    """#278 (décision du mainteneur du 20/12/2026) : une racine de C51 que le contrôle de domaine
    refuse (`HorsDomaine`) se publie « refusée par le contrôle de domaine (<motif>) ; non classée »,
    sans le libellé de P563. Aucun cas réel : le refus est forcé par un remplacement
    d'`etat_stationnaire` sur les seuls appels contrôlés en une racine (`r_neutre` donné,
    `controler=True`). Appel direct de
    `lignes_phi_nul`, φ = 0, ζ = 4. Mutations : « ; non classée » retiré ; libellé de P563 remis."""
    M = tac.ml()
    es = M.modules().socle.script()
    vrai = es.etat_stationnaire

    def refuse_en_racine(base, r_neutre=None, rho_bar_L=None, controler=True):
        if r_neutre is not None and controler:
            raise es.HorsDomaine("motif construit")
        return vrai(base, r_neutre=r_neutre, rho_bar_L=rho_bar_L, controler=controler)

    monkeypatch.setattr(es, "etat_stationnaire", refuse_en_racine)
    sortie = []
    tac.lignes_phi_nul(M.modules().rs.construire(tac.PI, M.valeurs_absolues(tac.FACTEURS_DE_BRANCHE[4.0])),
                       sortie)
    refusees = [ligne for ligne in sortie if "dans C51 : oui" in ligne]
    assert refusees
    for ligne in refusees:
        assert ligne.endswith(" ; refusée par le contrôle de domaine (motif construit) ; non classée"), ligne
        assert "non attractif" not in ligne and "P563" not in ligne, ligne


def test_exception_non_typee_en_code_2(tac, monkeypatch, capsys):
    """#274, m1 : une exception non typée sort en code 2 (non concluant), avec ou sans `--strict`,
    jamais en code 1 (réservé au verdict « non tenu »). Mutation : clause `except Exception` retirée."""
    def casse(argv):
        raise RuntimeError("panne")
    monkeypatch.setattr(tac, "executer", casse)
    assert tac.main([]) == 2 and tac.main(["--strict"]) == 2
    assert "exception non typée" in capsys.readouterr().out


def test_nom_de_la_branche_zeta_4_parmi_les_cas_de_nature_non_robuste(tac):
    """#274, m6 : `NOMS_DE_BRANCHE[4.0]` est le nom lu par `nature_des_lectures` dans
    `NATURE_NON_ROBUSTE` de l'outil de S1 ; harmonisé avec le nom publié, la mention « nature non
    robuste » disparaîtrait de la sortie. Mutation : clé renommée (« zeta × 0,5 »)."""
    noms = {nom for nom, _ in tac.ml().modules().s1.NATURE_NON_ROBUSTE}
    assert tac.NOMS_DE_BRANCHE[4.0] in noms

"""Tests de l'outil `outils/plage_des_leviers.py` (#299, constat CV-1).

Bornes et motifs de la plage d'usage des leviers budgétaires (domaine garanti, #340) et de la recherche élargie, taux
directeur nul, sensibilités de long terme : valeurs mesurées par l'outil, tenues à la précision affichée. Le texte
(`tab:plage-leviers`, `tab:sensibilite-leviers`) porte celles d'avant le rappel de dette (#338) jusqu'à sa republication : ici
`BORNES`, `RECHERCHE`, `SENSIBILITES`, `ILLUSTRATION`, `DECOMPOSITION` et `LIGNES`, chacune suivie des valeurs mesurées avec lui,
`…_338`, et en échec attendu qui vise cet écart (`tests/republication.py`) ; le lien au texte (valeurs lues
hors de `\\barre{…}`) reste à écrire. Les propriétés (signes, ordre, croissance de la
fermeture en r̂*, linéarité à η_D = 0) et la seconde route (balayage d'`outils/etat_stationnaire.py`) ne dépendent pas de ces valeurs.
"""

import importlib.util
import math
import sys
from pathlib import Path

import pytest
import republication as rep

RACINE = Path(__file__).resolve().parents[2]
ETEINTE = "dette publique éteinte (B = 0)"
FIN_DES_ARRIVEES = "fin des arrivées (condition existence_dividende_banque du résolveur)"
AUCUNE = "aucune racine"
C51 = "condition C51 (r̂* ≤ −5 %)"
DOMAINE = "domaine du levier"
TAUX = "taux directeur négatif"
FIN = "r̂* > 100 % (fin de la recherche)"
GARANTI = "domaine garanti (Δϱ_L hors de ±10 points)"


PERIMEE = rep.marque("#338", "valeur d'avant le rappel de dette")


@pytest.fixture(scope="module")
def outil():
    spec = importlib.util.spec_from_file_location("plage_des_leviers", RACINE / "outils" / "plage_des_leviers.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def references(outil):
    return {pi: outil.reference(pi) for pi in (0.0, 0.02, 0.10)}


@pytest.fixture(scope="module")
def references_sans_substitution(outil):
    """Statu quo des fiches T2 et T3 : η_D = 0 et φ_b = 0, même état initial."""
    rendu = {}
    for pi in (0.0, 0.02, 0.10):
        par = outil.replace(outil.reference(pi).par, eta_D=0.0, phi_b=0.0)
        rendu[pi] = outil.Reference(par, outil.es.etat_stationnaire(par))
    return rendu


@pytest.fixture(scope="module")
def plages(outil):
    """Plages calculées une fois par processus : le balayage est la part longue de l'outil."""
    return {(p.pi, p.levier.nom): p for p in outil.calculer_plages()}


@pytest.fixture(scope="module")
def sortie(outil, plages):
    return outil.rendre(list(plages.values()))


# Plage d'usage, (π*, levier) : (borne basse, motif), (borne haute, motif), (borne basse à taux ≥ 0, motif), (borne haute, motif) ;
# τ_H et θ_Tr en %, θ_G en multiplicateur, aux décimales de la sortie.
BORNES = {
    (0.0, "tau_H"): ((22.26, GARANTI), (28.416, C51), (22.26, GARANTI), (25.431, TAUX)),
    (0.0, "theta_G"): ((0.8791, C51), (1.1161, GARANTI), (0.9834, TAUX), (1.1161, GARANTI)),
    (0.0, "theta_Tr"): ((0.0, DOMAINE), (2.594, GARANTI), (0.0, DOMAINE), (2.594, GARANTI)),
    (0.02, "tau_H"): ((22.34, GARANTI), (28.323, C51), (22.34, GARANTI), (26.374, TAUX)),
    (0.02, "theta_G"): ((0.8832, C51), (1.1121, GARANTI), (0.9488, TAUX), (1.1121, GARANTI)),
    (0.02, "theta_Tr"): ((0.0, DOMAINE), (2.517, GARANTI), (0.0, DOMAINE), (2.517, GARANTI)),
    (0.10, "tau_H"): ((22.633, GARANTI), (28.032, C51), (22.633, GARANTI), (28.032, C51)),
    (0.10, "theta_G"): ((0.8933, C51), (1.101, GARANTI), (0.8933, C51), (1.101, GARANTI)),
    (0.10, "theta_Tr"): ((0.0, DOMAINE), (2.251, GARANTI), (0.0, DOMAINE), (2.251, GARANTI)),
}


# Mesure annexe (a bis) : recherche élargie à toute arrivée admise jusqu'à r̂* = 100 %, mêmes unités.
RECHERCHE = {
    (0.0, "tau_H"): ((7.341, FIN), (28.416, C51)),
    (0.0, "theta_G"): ((0.8791, C51), (1.7487, FIN)),
    (0.0, "theta_Tr"): ((0.0, DOMAINE), (20.013, FIN)),
    (0.02, "tau_H"): ((7.829, FIN), (28.323, C51)),
    (0.02, "theta_G"): ((0.8832, C51), (1.7306, FIN)),
    (0.02, "theta_Tr"): ((0.0, DOMAINE), (19.548, FIN)),
    (0.10, "tau_H"): ((12.857, FIN), (28.032, C51)),
    (0.10, "theta_G"): ((0.8933, C51), (1.5789, FIN)),
    (0.10, "theta_Tr"): ((0.0, DOMAINE), (14.662, FIN)),
}
BORNES_338 = {
    (0.0, "tau_H"): ((18.584, GARANTI), (32.255, C51), (18.584, GARANTI), (25.941, TAUX)),
    (0.0, "theta_G"): ((0.7549, C51), (1.2537, GARANTI), (0.9656, TAUX), (1.2537, GARANTI)),
    (0.0, "theta_Tr"): ((0.0, DOMAINE), (6.074, GARANTI), (0.0, DOMAINE), (6.074, GARANTI)),
    (0.02, "tau_H"): ((19.103, GARANTI), (31.581, C51), (19.103, GARANTI), (27.772, TAUX)),
    (0.02, "theta_G"): ((0.7793, C51), (1.2321, GARANTI), (0.9018, TAUX), (1.2321, GARANTI)),
    (0.02, "theta_Tr"): ((0.0, DOMAINE), (5.581, GARANTI), (0.0, DOMAINE), (5.581, GARANTI)),
    (0.10, "tau_H"): ((20.112, GARANTI), (30.344, C51), (20.112, GARANTI), (30.344, C51)),
    (0.10, "theta_G"): ((0.8204, C51), (1.1945, GARANTI), (0.8204, C51), (1.1945, GARANTI)),
    (0.10, "theta_Tr"): ((0.0, DOMAINE), (4.647, GARANTI), (0.0, DOMAINE), (4.647, GARANTI)),
}
RECHERCHE_338 = {
    (0.0, "tau_H"): ((0.0, DOMAINE), (32.255, C51)),
    (0.0, "theta_G"): ((0.7549, C51), (2.9187, FIN)),
    (0.0, "theta_Tr"): ((0.0, DOMAINE), (88.443, FIN)),
    (0.02, "tau_H"): ((0.0, DOMAINE), (31.581, C51)),
    (0.02, "theta_G"): ((0.7793, C51), (2.8862, FIN)),
    (0.02, "theta_Tr"): ((0.0, DOMAINE), (87.182, FIN)),
    (0.10, "tau_H"): ((0.0, DOMAINE), (30.344, C51)),
    (0.10, "theta_G"): ((0.8204, C51), (2.814, FIN)),
    (0.10, "theta_Tr"): ((0.0, DOMAINE), (81.266, FIN)),
}


# Bornes d'avant le rappel de dette (φ_b = 0), figées : `BORNES` les porte jusqu'à sa republication, et non après.
BORNES_SANS_RAPPEL = {
    (0.0, "tau_H"): (22.26, 28.416, 22.26, 25.431), (0.0, "theta_G"): (0.8791, 1.1161, 0.9834, 1.1161),
    (0.0, "theta_Tr"): (0.0, 2.594, 0.0, 2.594), (0.02, "tau_H"): (22.34, 28.323, 22.34, 26.374),
    (0.02, "theta_G"): (0.8832, 1.1121, 0.9488, 1.1121), (0.02, "theta_Tr"): (0.0, 2.517, 0.0, 2.517),
    (0.10, "tau_H"): (22.633, 28.032, 22.633, 28.032), (0.10, "theta_G"): (0.8933, 1.101, 0.8933, 1.101),
    (0.10, "theta_Tr"): (0.0, 2.251, 0.0, 2.251),
}


def test_plages_d_usage_elargies_par_le_rappel():
    """Critère 9 de #338, prédiction : aucune plage budgétaire ne se resserre ; bornes hautes strictement plus hautes."""
    assert set(BORNES_338) == set(BORNES_SANS_RAPPEL)
    for cle, bornes in BORNES_338.items():
        basse, haute, basse_taux, haute_taux = (valeur for valeur, _ in bornes)
        avant = BORNES_SANS_RAPPEL[cle]
        assert basse <= avant[0] and haute > avant[1] and basse_taux <= avant[2] and haute_taux > avant[3], cle


@PERIMEE
@pytest.mark.parametrize("cle", BORNES)
def test_bornes_et_motifs(plages, cle):
    p = plages[cle]
    echelle, decimales = (1, 4) if cle[1] == "theta_G" else (100, 3)

    def publiees(*bornes):
        return tuple((round(echelle * b.valeur, decimales), b.motif) for b in bornes)

    rep.comparer((publiees(*p.usage, *p.usage_taux), publiees(p.basse, p.haute)), publie=(BORNES[cle], RECHERCHE[cle]),
                 mesure=(BORNES_338[cle], RECHERCHE_338[cle]))


def test_motifs_et_ordre_des_bornes(outil, plages, references_sans_substitution):
    """#340 : du côté d'une relance (barème abaissé, dépense ou transferts relevés), la plage d'usage se ferme sur le
    domaine garanti, Δϱ_L = +10 points, soit r̂* = 11 %, et la recherche sur r̂* = 100 %, ou sur un impôt nul pour le barème,
    que le rappel de dette rend atteignable (#338) ; toutes deux vont plus loin qu'au statu quo, η_D = 0 et φ_b = 0, l'épargne et
    le rappel amortissant le taux. Du côté d'un resserrement, usage et recherche se confondent, et le
    taux directeur positif n'y réduit la plage que là. Le coefficient de richesse ne s'annule qu'à π* = 10 %, avant
    100 %, et jamais par le barème. Mutations : domaine garanti de 20 points ; borne d'usage prise sur la recherche."""
    leviers = {levier.nom: levier for levier in outil.LEVIERS}
    for (pi, nom), p in plages.items():
        relance, resserrement = (p.basse, p.haute) if nom == "tau_H" else (p.haute, p.basse)
        usage, serre = p.usage if nom == "tau_H" else p.usage[::-1]
        assert relance.motif == (DOMAINE if nom == "tau_H" else FIN) and usage.motif == GARANTI and serre == resserrement, (pi, nom)
        assert (p.basse_taux if nom == "tau_H" else p.haute_taux) == relance
        assert (p.usage_taux if nom == "tau_H" else p.usage_taux[::-1])[0] == usage
        bord = outil.arrivee(outil.reference(pi), nom, usage.valeur)
        assert abs(bord.r - 0.11) <= 1e-8 and abs(bord.etat.d_rho - 0.10) <= 1e-8, (pi, nom)
        avant = outil.plage(references_sans_substitution[pi], leviers[nom])
        sens = -1 if nom == "tau_H" else 1
        for ici, alors in ((relance, avant.basse if nom == "tau_H" else avant.haute),
                           (usage, avant.usage[0] if nom == "tau_H" else avant.usage[1])):
            assert sens * (ici.valeur - alors.valeur) > 1e-3, (pi, nom)
        assert resserrement.motif == (DOMAINE if nom == "theta_Tr" else C51), (pi, nom)
        nuls = [a.r for libelle, _, a in p.seuils if libelle == "coefficient de richesse des ménages nul"]
        assert len(nuls) == (pi == 0.10 and nom != "tau_H") and all(0.5 < r < 1.0 for r in nuls), (pi, nom)


def test_bornes_separent_admis_et_refuse(outil, references, plages):
    """De part et d'autre de chaque borne, à deux largeurs de bissection : admis dedans, refusé dehors ; pour une
    borne d'usage au domaine garanti, dedans et dehors de ce domaine, l'arrivée restant admise par le résolveur."""
    pas = 2 * outil.LARGEUR_BORNE
    for (pi, levier), p in plages.items():
        for borne, vers_dedans in ((p.basse, 1), (p.haute, -1)):
            if borne.motif == DOMAINE:
                assert outil.arrivee(references[pi], levier, borne.valeur).motifs == ()
                continue
            assert outil.arrivee(references[pi], levier, borne.valeur + vers_dedans * pas).motifs == ()
            assert outil.arrivee(references[pi], levier, borne.valeur - vers_dedans * pas).motifs == (borne.motif,)
        for borne, vers_dedans in zip(p.usage, (1, -1), strict=True):
            if borne.motif == GARANTI:
                mentions = [outil.mention(outil.arrivee(references[pi], levier, borne.valeur + s * vers_dedans * pas))
                            for s in (1, -1)]
                assert mentions == ["admis", GARANTI], (pi, levier)


# (π*, pas) : écarts (r̂*, i_CB) en points, à 4 décimales, et (dette, I, C, G) en points de PIB, à 2 décimales.
SENSIBILITES = {
    (0.0, "τ_H − 1 point"): (2.7628, 2.7628, 22.1, -2.77, 2.77, 0.0),
    (0.0, "θ_G × 1,01"): (0.6372, 0.6372, 5.1, -0.69, 0.47, 0.22),
    (0.0, "θ_Tr + 1 point"): (3.1148, 3.1148, 24.73, -3.08, 3.08, 0.0),
    (0.02, "τ_H − 1 point"): (2.8571, 2.9142, 19.69, -2.85, 2.85, 0.0),
    (0.02, "τ_H + 1 point"): (-2.2391, -2.2839, -17.27, 2.74, -2.74, 0.0),
    (0.02, "θ_G × 1,01"): (0.6604, 0.6736, 4.51, -0.72, 0.5, 0.22),
    (0.02, "θ_G × 0,99"): (-0.6305, -0.6431, -4.44, 0.72, -0.5, -0.22),
    (0.02, "θ_G + 1 point"): (3.2763, 3.3419, 21.18, -3.22, 2.22, 1.0),
    (0.02, "θ_G − 1 point"): (-2.6526, -2.7056, -19.62, 3.3, -2.3, -1.0),
    (0.02, "θ_Tr + 1 point"): (3.223, 3.2874, 22.06, -3.17, 3.17, 0.0),
    (0.10, "τ_H − 1 point"): (3.2273, 3.5501, 16.48, -3.16, 3.16, 0.0),
    (0.10, "θ_G × 1,01"): (0.728, 0.8008, 3.6, -0.79, 0.57, 0.22),
    (0.10, "θ_Tr + 1 point"): (3.6245, 3.9869, 18.41, -3.49, 3.49, 0.0),
}
SENSIBILITES_338 = {
    (0.0, "τ_H − 1 point"): (1.1646, 1.1646, 9.67, -1.24, 1.24, 0.0),
    (0.0, "θ_G × 1,01"): (0.3026, 0.3026, 2.32, -0.33, 0.11, 0.22),
    (0.0, "θ_Tr + 1 point"): (1.3258, 1.3258, 10.96, -1.41, 1.41, 0.0),
    (0.02, "τ_H − 1 point"): (1.2836, 1.3093, 9.14, -1.36, 1.36, 0.0),
    (0.02, "τ_H + 1 point"): (-1.1601, -1.1833, -8.72, 1.36, -1.36, 0.0),
    (0.02, "θ_G × 1,01"): (0.3344, 0.3411, 2.18, -0.37, 0.15, 0.22),
    (0.02, "θ_G × 0,99"): (-0.3277, -0.3343, -2.17, 0.37, -0.15, -0.22),
    (0.02, "θ_G + 1 point"): (1.5727, 1.6042, 9.96, -1.65, 0.65, 1.0),
    (0.02, "θ_G − 1 point"): (-1.4355, -1.4642, -9.78, 1.7, -0.7, -1.0),
    (0.02, "θ_Tr + 1 point"): (1.4617, 1.4909, 10.37, -1.54, 1.54, 0.0),
    (0.10, "τ_H − 1 point"): (1.5868, 1.7455, 8.29, -1.65, 1.65, 0.0),
    (0.10, "θ_G × 1,01"): (0.4074, 0.4482, 1.92, -0.45, 0.23, 0.22),
    (0.10, "θ_Tr + 1 point"): (1.799, 1.9789, 9.37, -1.86, 1.86, 0.0),
}


@PERIMEE
def test_sensibilites(outil, references):
    obtenu = {}
    for pi, ref in references.items():
        for libelle, levier, valeur in outil.pas_unitaires(ref):
            _, d = outil.sensibilite(ref, levier, valeur)
            obtenu[pi, libelle] = (*(round(d[k], 4) for k in ("r", "i_CB")),
                                   *(round(d[k], 2) + 0.0 for k in ("dette", "I", "C", "G")))
    rep.comparer({cle: obtenu[cle] for cle in SENSIBILITES}, publie=SENSIBILITES, mesure=SENSIBILITES_338)


def test_signes_et_bouclage(outil, references):
    """Une relance permanente (barème abaissé, dépense ou transferts relevés) élève r̂*, i_CB, la dette et C et
    abaisse I ; un resserrement fait l'inverse. À production et PIB inchangés, ΔC + ΔI + ΔG = 0."""
    for ref in references.values():
        for libelle, levier, valeur in outil.pas_unitaires(ref):
            a, d = outil.sensibilite(ref, levier, valeur)
            assert a.etat.B > 0.0, libelle  # avec le rappel, aucun pas n'éteint la dette ; avant lui, θ_G − 1 point à π* = 0
            assert a.motifs == () and outil.garantie(a), libelle
            relance = valeur < ref.par.tau_H if levier == "tau_H" else valeur > (levier == "theta_G")
            sens = 1 if relance else -1
            assert all(sens * d[k] > 0 for k in ("r", "i_CB", "dette", "C", "deficit")), libelle
            assert sens * d["I"] < 0
            assert abs(d["C"] + d["I"] + d["G"]) <= 1e-10  # en % du PIB, soit 1e−12 du PIB


@PERIMEE
def test_point_publie_theta_g(outil, references):
    """Point de `tab:verdict-88` : θ_G × 1,01 à π* = 2 % donne r̂* = 1,6604 % avant le rappel de dette, 1,3344 avec lui (1,7087 à
    η_D = 0, publié avant #340 ; `test_statu_quo_sans_substitution`)."""
    a = outil.arrivee(references[0.02], "theta_G", 1.01)
    assert a.motifs == ()
    rep.comparer((round(100 * a.r, 4), round(100 * (a.r - 0.01), 7)), publie=(1.6604, 0.6603571), mesure=(1.3344, 0.3344139))


# (π*, levier, valeur) : r̂* et I/PIB en %, à 2 décimales, et état publié.
ILLUSTRATION = {
    (0.02, "tau_H", 0.24): (3.86, 11.10, "admis"), (0.02, "tau_H", 0.23): (7.67, 8.18, "admis"),
    (0.02, "tau_H", 0.22): (13.07, 5.31, GARANTI), (0.02, "tau_H", 0.21): (21.13, 2.79, GARANTI),
    (0.10, "tau_H", 0.21): (28.02, 1.60, GARANTI),
}
ILLUSTRATION_338 = {
    (0.02, "tau_H", 0.24): (2.28, 12.59, "admis"), (0.02, "tau_H", 0.23): (3.71, 11.24, "admis"),
    (0.02, "tau_H", 0.22): (5.30, 9.90, "admis"), (0.02, "tau_H", 0.21): (7.07, 8.59, "admis"),
    (0.10, "tau_H", 0.21): (8.72, 7.49, "admis"),
}


@PERIMEE
@pytest.mark.parametrize("cle", ILLUSTRATION)
def test_points_d_illustration(outil, references, cle):
    """Points du tableau (d) cités par le constat CV-1, dont trois hors du domaine garanti avant le rappel de dette, aucun avec lui."""
    pi, levier, x = cle
    assert x in outil.POINTS_D_ILLUSTRATION[levier]
    a = outil.arrivee(references[pi], levier, x)
    rep.comparer((round(100 * a.r, 2), round(100 * a.etat.I / a.etat.PIB, 2), outil.mention(a)), publie=ILLUSTRATION[cle],
                 mesure=ILLUSTRATION_338[cle])


# (π*, pas) : ΔV_H, −Δ(L − D_F), ΔE^Bk, ΔD_c (dette consolidée) en points de PIB annuel ; part du crédit net en %.
DECOMPOSITION = {
    (0.0, "τ_H − 1 point"): (8.61, 15.88, -2.38, 22.10, 72), (0.0, "θ_G + 1 point"): (8.66, 17.92, -2.69, 23.89, 75),
    (0.02, "τ_H − 1 point"): (8.88, 12.72, -1.91, 19.69, 65), (0.02, "θ_G + 1 point"): (8.98, 14.35, -2.15, 21.18, 68),
    (0.10, "τ_H − 1 point"): (10.00, 7.63, -1.14, 16.48, 46), (0.10, "θ_G + 1 point"): (10.15, 8.52, -1.28, 17.40, 49),
}
DECOMPOSITION_338 = {
    (0.0, "τ_H − 1 point"): (3.61, 7.12, -1.07, 9.67, 74), (0.0, "θ_G + 1 point"): (3.26, 8.63, -1.3, 10.6, 81),
    (0.02, "τ_H − 1 point"): (3.97, 6.08, -0.91, 9.14, 66), (0.02, "θ_G + 1 point"): (3.7, 7.36, -1.1, 9.96, 74),
    (0.10, "τ_H − 1 point"): (4.89, 4.0, -0.6, 8.29, 48), (0.10, "θ_G + 1 point"): (4.78, 4.79, -0.72, 8.86, 54),
}


@PERIMEE
def test_decomposition_de_la_dette(outil, references):
    """Identité ΔD_c = ΔV_H − Δ(L − D_F) + ΔE^Bk à 1e−10 point près à chaque pas, valeurs et part du crédit net
    (tableau (e)). #340 : la richesse des ménages porte plus du quart du mouvement, contre moins du quart à η_D = 0."""
    obtenu = {}
    for pi, ref in references.items():
        avant = outil.decomposition_dette(outil._etat(ref.par, ref.par.rbar, outil.es.normes_de(ref.etat)))
        for libelle, levier, valeur in outil.pas_unitaires(ref):
            apres = outil.decomposition_dette(outil.arrivee(ref, levier, valeur).etat)
            d = {k: apres[k] - avant[k] for k in avant}
            assert abs(d["V_H"] + d["credit_net"] + d["E_Bk"] - d["dette"]) <= 1e-10
            assert d["V_H"] / d["dette"] > 0.25, (pi, libelle)
            obtenu[pi, libelle] = (*(round(x, 2) for x in d.values()), round(100 * d["credit_net"] / d["dette"]))
    rep.comparer({cle: obtenu[cle] for cle in DECOMPOSITION}, publie=DECOMPOSITION, mesure=DECOMPOSITION_338)


def test_reference_retrouvee(outil, references):
    for ref in references.values():
        for levier in outil.LEVIERS:
            a = outil.arrivee(ref, levier.nom, levier.reference)
            assert a.motifs == () and abs(a.u - 1) <= 1e-12 and abs(a.r - ref.par.rbar) <= 1e-13


@pytest.mark.parametrize(("levier", "valeur", "motif"), [
    ("theta_G", 2.90, FIN), ("theta_Tr", 0.88, FIN),
    ("tau_H", 0.55, "condition existence_dividende_banque du résolveur"),
    ("theta_G", 0.25, "condition existence_dividende_banque du résolveur"),
])
def test_contre_epreuve_hors_plage(outil, references, levier, valeur, motif):
    """Hors de la plage de recherche, la route d'`outils/etat_stationnaire.py` refuse aussi : balayage sans racine, ou
    `HorsDomaine` sur la même condition à la racine trouvée, où C51 refuse aussi."""
    ref = references[0.02]
    assert outil.arrivee(ref, levier, valeur).motifs == ((motif,) if motif == FIN else (motif, C51))
    par, theta = outil.parametres(ref, levier, valeur)
    racines = outil.es.resoudre_alpha(par, theta, outil.es.normes_de(ref.etat))["racines"]
    if motif == FIN:
        assert racines == []
    else:
        assert len(racines) == 1
        with pytest.raises(outil.es.HorsDomaine, match="^condition d'existence du dividende de la banque"):
            outil.es.etat_stationnaire(par, r_neutre=racines[0]["r"], **outil.es.normes_de(ref.etat))


@pytest.mark.parametrize(("levier", "valeur"), [("tau_H", 0.30), ("theta_G", 0.80)])
def test_arrivee_sans_dette(outil, references, levier, valeur):
    """P748 (#148) : là où la dette d'arrivée s'éteint, l'État garde une épargne et l'arrivée est admise ; l'autre route, balayage
    puis règles rejouées une fois, rend le même état."""
    ref = references[0.02]
    a = outil.arrivee(ref, levier, valeur)
    assert outil.mention(a) == "admis" and a.etat.B == 0.0 and a.etat.M_G == -a.etat.D_c > a.etat.G
    par, theta = outil.parametres(ref, levier, valeur)
    [racine] = outil.es.resoudre_alpha(par, theta, outil.es.normes_de(ref.etat))["racines"]
    e = outil.es.etat_stationnaire(par, r_neutre=racine["r"], **outil.es.normes_de(ref.etat))
    assert e["B"] == 0.0 and abs(e["M_G"] / a.etat.M_G - 1) <= 1e-8
    residus = outil.es.residus_des_regles(e, outil.es.un_pas(outil.es.ouverture(e, par), par), par)
    del residus["H3 V* = V_H"]  # hors de la norme, V* = e^{−η_D(ϱ_D − ϱ̄_D)} V_H (#340), avec ou sans dette
    assert max(residus.values()) <= 1e-12


@pytest.mark.parametrize(("pi", "levier", "valeur"), [
    (0.0, "tau_H", 0.26), (0.02, "tau_H", 0.22), (0.02, "theta_G", 0.90), (0.10, "theta_G", 1.15),
    (0.02, "theta_Tr", 0.04), (0.02, "tau_H", 0.12), (0.10, "theta_G", 1.5),
])
def test_racine_egale_a_celle_du_balayage(outil, references, pi, levier, valeur):
    ref = references[pi]
    par, theta = outil.parametres(ref, levier, valeur)
    res = outil.es.resoudre_alpha(par, theta, outil.es.normes_de(ref.etat))
    assert len(res["racines"]) == 1 and res["poles"] == []
    assert abs(res["racines"][0]["r"] - outil.arrivee(ref, levier, valeur).r) <= 1e-10


def test_fermeture_croissante_en_r(outil, references):
    """Fondement de l'unicité sous η_D > 0 : θ_G croît strictement avec r̂* sur [−60 % ; 100 %], au pas de 1 point,
    aux trois cibles et à trois valeurs de chaque levier ; D1 > 0 sur tout l'intervalle. Mutation : exposant de
    la richesse d'arrivée de signe contraire."""
    for ref in references.values():
        for levier, valeurs in (("tau_H", (0.10, 0.25, 0.30)), ("theta_Tr", (0.05, 0.15))):
            for valeur in valeurs:
                par, _ = outil.parametres(ref, levier, valeur)
                etats = [outil._etat(par, -0.60 + k / 100, outil.es.normes_de(ref.etat)) for k in range(161)]
                thetas = [e.theta_G for e in etats]
                assert all(a < b for a, b in zip(thetas, thetas[1:])), (ref.par.pi_cible, levier, valeur)
                assert min(e.D1 for e in etats) > 0


def test_fermeture_lineaire_en_u(outil, references_sans_substitution):
    """Au statu quo, η_D = 0 et φ_b = 0 (et à φ_b de la table), fondement de « aucune racine, quel que soit r̂* » : θ_G = α + β u sur le résolveur, de r̂* = −60 % à 800 %, avec
    β < 0 aux bornes ; α décroît linéairement en θ_Tr et β n'en dépend pas (absence de plage au-delà de la grille)."""
    avec_rappel = [outil.Reference(outil.replace(ref.par, phi_b=0.05), ref.etat) for ref in references_sans_substitution.values()]
    for ref in (*references_sans_substitution.values(), *avec_rappel):
        for levier, valeur in (("tau_H", 0.25), ("tau_H", 0.21), ("theta_Tr", 0.04)):
            par, _ = outil.parametres(ref, levier, valeur)
            alpha, beta = outil.coefficients(par, outil.es.normes_de(ref.etat))
            assert beta < 0
            for r in (-0.60, -0.30, -0.05, 0.0, 0.05, 0.5, 1.0, 3.0, 8.0):
                u = math.exp(-par.zeta * (r - par.rbar))
                etat = outil._etat(par, r, outil.es.normes_de(ref.etat))
                assert abs(etat.theta_G - (alpha + beta * u)) <= 1e-12 * max(1.0, u)
        (a0, b0), (a1, b1), (a2, b2) = (
            outil.coefficients(outil.parametres(ref, "theta_Tr", x)[0], outil.es.normes_de(ref.etat)) for x in (0.0, 1.0, 2.0))
        assert a1 < a0 and abs((a2 - a1) - (a1 - a0)) <= 1e-12 and max(abs(b1 - b0), abs(b2 - b0)) <= 1e-12


def test_seuils_du_taux_directeur_et_de_la_dette(plages):
    """À chaque seuil, la grandeur nommée est nulle (en fraction par an, et en part du PIB annuel)."""
    for p in plages.values():
        for libelle, _, a in p.seuils:
            if libelle == "taux directeur nul":
                assert abs(a.etat.i_CB) <= 1e-8
            elif libelle == ETEINTE:
                assert abs(a.etat.B / (12 * a.etat.PIB)) <= 1e-8 and a.etat.D_c < 0
            elif libelle == FIN_DES_ARRIVEES:
                assert abs(a.etat.existence_Bk) <= 1e-8 and a.etat.B == 0.0
            elif libelle == C51:
                assert abs(a.r + 0.05) <= 1e-8


def test_dette_eteinte_et_fin_des_arrivees(plages):
    """P748 : la dette s'éteint avant la fin des arrivées, dans chaque plage d'impôt ou de dépense, et aucune autre condition du
    résolveur ne cède avant l'existence du dividende de la banque ; valeurs à π* = 10 %, où C51 ferme la plage avant. Mesures sans
    lien au texte, refaites avec le rappel de dette (#338)."""
    for (pi, nom), p in plages.items():
        seuils = {libelle: valeur for libelle, valeur, _ in p.seuils if libelle.startswith(("dette", "fin des arrivées"))}
        assert set(seuils) == (set() if nom == "theta_Tr" else {ETEINTE, FIN_DES_ARRIVEES}), (pi, nom)
        if nom == "theta_Tr":
            continue
        sens = 1 if nom == "tau_H" else -1
        assert sens * seuils[FIN_DES_ARRIVEES] > sens * seuils[ETEINTE], (pi, nom)
        if pi == 0.10:
            assert sens * seuils[ETEINTE] > sens * (p.haute if nom == "tau_H" else p.basse).valeur
            lus = (seuils[ETEINTE], seuils[FIN_DES_ARRIVEES])
            assert lus == pytest.approx((0.35453, 0.48248) if nom == "tau_H" else (0.64609, 0.39765), abs=5e-5)


def test_statu_quo_sans_substitution(outil, references_sans_substitution):
    """ADR 0022, point 23 : à η_D = 0 et φ_b = 0, l'outil rend les valeurs d'avant #340, « aucune racine » comprise ; la dette s'éteint à
    l'ancienne borne basse, × 0,8946, qui n'en est plus une depuis P748 : C51 ferme la plage, à × 0,8882."""
    ref = references_sans_substitution[0.02]
    a = outil.arrivee(ref, "theta_G", 1.01)
    assert round(100 * (a.r - 0.01), 7) == 0.7086610
    assert outil.arrivee(ref, "tau_H", 0.205).motifs == (AUCUNE,)
    p = outil.plage(ref, outil.LEVIERS[1])
    assert [round(valeur, 4) for libelle, valeur, _ in p.seuils if libelle == ETEINTE] == [0.8946]
    assert (round(p.basse.valeur, 4), p.basse.motif, round(p.haute.valeur, 4), p.haute.motif) == (0.8882, C51, 1.1814, AUCUNE)
    assert (round(p.usage[1].valeur, 4), p.usage[1].motif) == (1.0999, GARANTI)


def test_racine_non_unique_refusee(outil, references):
    """#340, C51 : sous une croissance réelle plus faible que le rendement réel après impôt, θ_G n'est plus croissante
    et la bissection rendrait une racine parmi deux ; l'outil refuse au lieu de publier. Témoin : la même recherche
    aboutit à la croissance de la table."""
    ref = references[0.02]
    lente = outil.replace(ref.par, g_pr=0.005)
    normes = outil.es.normes_de(outil.es.etat_stationnaire(lente))
    with pytest.raises(outil.ControleNonTenu, match="racine non unique"):
        outil.racine(lente, ref.etat["theta_G"], normes)
    assert abs(outil.racine(ref.par, ref.etat["theta_G"], outil.es.normes_de(ref.etat)) - 0.01) <= 1e-13


def test_refus_hors_domaine(outil, references, references_sans_substitution):
    ref = references[0.02]
    for levier, valeur in (("tau_H", 1.0), ("tau_H", -0.01), ("theta_G", -0.01), ("theta_G", math.nan),
                           ("theta_Tr", -0.01)):
        with pytest.raises(outil.es.HorsDomaine):
            outil.arrivee(ref, levier, valeur)
    with pytest.raises(outil.es.HorsDomaine, match="η_D = 0"):
        outil.coefficients(ref.par, outil.es.normes_de(ref.etat))
    ref = references_sans_substitution[0.02]
    with pytest.raises(outil.es.HorsDomaine, match="φ = 1"):
        outil.coefficients(outil.replace(ref.par, phi=0.0), outil.es.normes_de(ref.etat))
    with pytest.raises(outil.es.HorsDomaine, match="tau_F = 0.1"):
        outil.coefficients(outil.replace(ref.par, tau_F=0.1), outil.es.normes_de(ref.etat))


# Lignes entières de la sortie, au moins une par tableau, à l'affichage : (a) et (b), seuils, (c), (d), (e).
LIGNES = (
    ("| 2 % | barème τ_H | 25,000 % | 22,340 % | domaine garanti (Δϱ_L hors de ±10 points) | 28,323 % | condition "
     "C51 (r̂* ≤ −5 %) | 22,340 % | domaine garanti (Δϱ_L hors de ±10 points) | 26,374 % | taux directeur négatif |"),
    ("| 2 % | barème τ_H | 7,829 % | r̂* > 100 % (fin de la recherche) | 28,323 % | condition C51 "
     "(r̂* ≤ −5 %) |"),
    ("| 2 % | barème τ_H | 7,829 % | r̂* = 100 % (fin du balayage) | 100,000 | 104,000 | 1387,26 | 1542,61 | "
     "0,01 |"),
    ("| 2 % | barème τ_H | 22,340 % | bord du domaine garanti (Δϱ_L = ±10 points) | 11,000 | 13,220 | 96,59 | "
     "99,96 | 6,27 |"),
    ("| 2 % | barème τ_H | 27,326 % | dette publique éteinte (B = 0) | −3,575 | −1,647 | −2,11 | 0,00 | "
     "20,12 |"),
    ("| 2 % | dépense θ_G, multiplicateur | × 0,9488 | taux directeur nul | −1,961 | 0,000 | 13,28 | 15,28 | "
     "17,69 |"),
    "| 2 % | référence (niveau) | 1,0000 | 3,0200 | 35,35 | 13,96 | 63,71 | 22,05 | 1,40 | — | — |",
    "| 2 % | τ_H − 1 point | +2,8571 | +2,9142 | +19,69 | −2,85 | +2,85 | +0,00 | +0,78 | 14,5 | admis |",
    "| 2 % | θ_G + 1 point | +3,2763 | +3,3419 | +21,18 | −3,22 | +2,22 | +1,00 | +0,84 | 15,5 | admis |",
    "| 2 % | barème τ_H | 24,000 % | 3,86 | 5,93 | 55,04 | 11,10 | admis |",
    "| 10 % | barème τ_H | 21,000 % | 28,02 | 40,82 | 184,23 | 1,60 | domaine garanti (Δϱ_L hors de ±10 points) |",
    "| 2 % | référence (niveau) | 71,65 | −45,64 | 9,34 | 35,35 | — | — | — |",
    "| 2 % | τ_H − 1 point | +8,88 | +12,72 | −1,91 | +19,69 | 45 % | 65 % | −10 % |",
)


# Rang dans `LIGNES` → ligne de la sortie avec le rappel de dette (#338) ; la troisième n'a plus lieu par le barème : la recherche
# s'y ferme sur un impôt nul.
LIGNES_338 = {
    0: ("| 2 % | barème τ_H | 25,000 % | 19,103 % | domaine garanti (Δϱ_L hors de ±10 points) | 31,581 % | conditi"
     "on C51 (r̂* ≤ −5 %) | 19,103 % | domaine garanti (Δϱ_L hors de ±10 points) | 27,772 % | taux directeur né"
     "gatif |"),
    1: "| 2 % | barème τ_H | 0,000 % | domaine du levier | 31,581 % | condition C51 (r̂* ≤ −5 %) |",
    2: ("| 2 % | dépense θ_G, multiplicateur | × 2,8862 | r̂* = 100 % (fin du balayage) | 100,000 | 104,000 | 653,"
     "36 | 732,17 | 0,01 |"),
    3: ("| 2 % | barème τ_H | 19,103 % | bord du domaine garanti (Δϱ_L = ±10 points) | 11,000 | 13,220 | 96,59 | 9"
     "9,96 | 6,27 |"),
    4: "| 2 % | barème τ_H | 29,645 % | dette publique éteinte (B = 0) | −3,575 | −1,647 | −2,11 | 0,00 | 20,12 |",
    5: ("| 2 % | dépense θ_G, multiplicateur | × 0,9018 | taux directeur nul | −1,961 | 0,000 | 14,36 | 16,26 | 17"
     ",69 |"),
    7: "| 2 % | τ_H − 1 point | +1,2836 | +1,3093 | +9,14 | −1,36 | +1,36 | +0,00 | +0,36 | 14,0 | admis |",
    8: "| 2 % | θ_G + 1 point | +1,5727 | +1,6042 | +9,96 | −1,65 | +0,65 | +1,00 | +0,40 | 15,8 | admis |",
    9: "| 2 % | barème τ_H | 24,000 % | 2,28 | 4,33 | 44,49 | 12,59 | admis |",
    10: "| 10 % | barème τ_H | 21,000 % | 8,72 | 19,59 | 96,85 | 7,49 | admis |",
    12: "| 2 % | τ_H − 1 point | +3,97 | +6,08 | −0,91 | +9,14 | 43 % | 66 % | −10 % |",
}


@pytest.mark.parametrize("rang", [pytest.param(k, marks=PERIMEE) if k in LIGNES_338 else k for k in range(len(LIGNES))])
def test_lignes_de_la_sortie(sortie, rang):
    compter = sortie.splitlines().count
    if rang in LIGNES_338:
        rep.comparer((compter(LIGNES[rang]), compter(LIGNES_338[rang])), publie=(1, 0), mesure=(0, 1))
    assert compter(LIGNES[rang]) == 1


def test_deficit_et_dette_de_la_reference(outil, references):
    """À la référence : déficit n_a γ̄ × dette, égal au solde des flux (solde de Domar,
    `sec:finances_publiques-stationnaire`), et identité de la dette en niveau (tableau (e))."""
    for (pi, ref), attendu in zip(references.items(), (0.4052, 1.4023, 6.8659), strict=True):
        etat = outil._etat(ref.par, ref.par.rbar, outil.es.normes_de(ref.etat))
        deficit = outil.grandeurs(etat)["deficit"]
        assert round(deficit, 4) == attendu, pi
        solde = etat.G + etat.Tr + etat.interets - etat.T_H - etat.T_F - etat.Pi_CB
        assert abs(deficit - 100 * solde / etat.PIB) <= 1e-10
        d = outil.decomposition_dette(etat)
        assert abs(d["V_H"] + d["credit_net"] + d["E_Bk"] - d["dette"]) <= 1e-10


def test_sortie_stable(outil, sortie, plages):
    """Deux rendus identiques des mêmes plages, sans zéro négatif ni valeur non finie, ni barre dans une cellule."""
    assert sortie == outil.rendre(list(plages.values()))
    tableau = [ligne.count("|") for ligne in sortie.splitlines() if ligne.startswith("| ")]
    assert set(tableau) == {12, 7, 10, 9}
    assert "nan" not in sortie and "inf" not in sortie and "−0,00 " not in sortie

"""Écart de taux maintenu, retiré ou tenu en niveau, et plein emploi, au moteur assemblé (#56). Mesures sans verdict.

**Objet.** Quatre mesures citées par la spécification (sections « Banque centrale » et « Leviers ») :

1. *écart maintenu* d'un point, sous φ = 1 et φ = 0, à π* = 0, 2 et 10 % : hausse effective du taux directeur, glissement et niveau
   des prix, jusqu'à l'arrivée (6 000 pas) ou jusqu'à l'arrêt du moteur ; de même, sous φ = 0 et sur 1 200 tours, aux deux
   configurations DETTE ÉLEVÉE d'`outils/critere_15.py` (#338) ;
2. *retrait d'une hausse de 4 points* : plus bas taux directeur ensuite ;
3. *taux tenu en niveau* un point au-dessus de sa valeur stationnaire (levier écarté par M56), contre un écart tenu d'un point ;
4. *plein emploi* : tours où toute la population active est employée (N = N^pa) et production visée non réalisée.

**Principe.** Moteur inchangé : états résolus et règles de comparaison d'`outils/critere_15.py`, trajectoires
d'`outils/fermeture_trajectoires.py`, graine 0. L'écart passe par le levier `ecart_taux`, sans les bornes de saisie du joueur. Le taux
tenu en niveau est le bloc 8 à taux exogène des tests d'invariants, où le taux neutre suit toujours sa loi (BC2).

**Conventions.** Tour n = pas n − 1. Écarts au contrôle apparié (même configuration, écart nul) : prix 100 (P/P_contrôle − 1), en % ;
taux et glissement, différence en points. Taux en % par an. r̂* est lu à l'ouverture du tour. Un arrêt du moteur ou du noyau termine
la trajectoire ; ses tours suivants s'écrivent « — ».

**Contrôle d'arrêt.** À chaque tour exécuté, i_CB est au bit la prescription plus l'écart, ou le niveau tenu ; sinon
`ControleNonTenu` est levée et rien n'est publié (M48).

**Commande** : `uv run python outils/ecart_de_taux_maintenu.py`, sans argument, moins d'une minute sur quatre cœurs. Code 0, ou 1 sur un
contrôle non tenu. Ni date ni durée dans la sortie ; son empreinte SHA-256 va sur la sortie d'erreur.
"""

from __future__ import annotations

import importlib.util
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_all_start_methods, get_context
from pathlib import Path

from nations.assemblage import socle as assemblage
from nations.blocs.banque_centrale import taux_neutre_suivant
from nations.moteur import ordonnanceur as ordo
from nations.moteur.phases import PHASES
from nations.observation.observateur import FinDePas

if "critere_15" not in sys.modules:
    _c15 = importlib.util.spec_from_file_location("critere_15", Path(__file__).resolve().parent / "critere_15.py")
    sys.modules[_c15.name] = importlib.util.module_from_spec(_c15)
    _c15.loader.exec_module(sys.modules[_c15.name])
c15 = sys.modules["critere_15"]
ft = c15.ft
ControleNonTenu, _n, _tableau, _section, _tirets = c15.ControleNonTenu, c15._n, c15._tableau, c15._section, c15._tirets

POINT = c15.POINT
CONFIGURATIONS, CIBLE_2 = c15.CONFIGURATIONS[:3], c15.CIBLE_2  # π* = 0, 2 et 10 %
DETTE_ELEVEE, TOURS_DETTE_ELEVEE = c15.CONFIGURATIONS[3:], 1200  # π* = 2 %, φ = 0 seulement
MAINTENU = ((1, 1.0),)
TOURS_LUS, ARRIVEE = (12, 120, 1200), 6000
SUITE = 240  # tours observés après un retrait ou un changement de signe
RETRAITS = {**{f"4 points, retirés après {n} tours": ((1, 4.0), (n + 1, 0.0)) for n in (12, 60, 120, 240)},
            "4 points au tour 1, −4 au tour 13": ((1, 4.0), (13, -4.0))}
TENU, APRES, LONG = 120, 60, 3000  # tours en niveau, tours observés ensuite, tours de la dérive de r̂*
EMPLOI = {"4 points, retirés au tour 61": ((1, 4.0), (61, 0.0)), "4 points au tour 1, −4 au tour 13": ((1, 4.0), (13, -4.0)),
          "4 points, retirés au tour 13": ((1, 4.0), (13, 0.0)),
          "4 points, un de moins tous les six tours dès le tour 61": ((1, 4.0), (61, 3.0), (67, 2.0), (73, 1.0), (79, 0.0))}


# --- Trajectoires -------------------------------------------------------------------


class Releve(ft.Releve):
    """Relevé d'`outils/fermeture_trajectoires.py`, plus r̂* d'ouverture, le plein emploi et la production visée."""

    def relever(self, e) -> None:
        if type(e) is FinDePas:
            for nom, x in {"r_hat_ouverture": self._etat.r_hat_etoile, "plein_emploi": e.etat.U == 0.0,
                           "y_etoile": dict(e.variables_du_pas)["y_etoile"]}.items():
                self.series.setdefault(nom, []).append(x)
        super().relever(e)


def derouler(conf, phi: float, paliers, nb: int):
    """`nb` tours depuis l'état résolu ; `paliers` : (premier tour, écart en points), contrôlés au bit par `ft.derouler`."""
    r = c15.resoudre(conf, phi)
    o = assemblage.assembler(r.parametres)
    return ft.derouler([(debut - 1, o, POINT * x) for debut, x in paliers], r.etat, nb, Releve)


def en_niveau(tenu: int, nb: int):
    """À π* = 2 % et φ = 1, i_CB tenu un point au-dessus de sa valeur stationnaire pendant `tenu` tours, puis règle en vigueur."""
    r, t78 = c15.resoudre(CIBLE_2, 1.0), ft.modules().t78
    niveau = c15.taux_stationnaire(CIBLE_2, 1.0) + POINT
    bloc_8 = t78.bloc_8_a_taux_tenu(lambda i_regle: niveau, taux_neutre_suivant)
    blocs = tuple(bloc_8 if b.declaration.radical == "banque_centrale" else b for b in assemblage.blocs_du_socle_complet())
    segments = [(0, ordo.assembler(PHASES, blocs, r.parametres, assemblage.ENTREES_DU_SOCLE), 0.0)]
    if tenu < nb:
        segments.append((tenu, assemblage.assembler(r.parametres), 0.0))
    traj = ft.derouler(segments, r.etat, nb, Releve)
    for tour in range(1, traj.executes + 1):
        attendu = niveau if tour <= tenu else traj.au_tour("i_regle", tour)
        if traj.au_tour("i_CB", tour) != attendu:
            raise ControleNonTenu(f"taux tenu en niveau : i_CB = {traj.au_tour('i_CB', tour)!r} au tour {tour}, {attendu!r} attendu")
    return traj


# --- Mesures ------------------------------------------------------------------------


def maintien(conf, phi: float, nb: int = ARRIVEE) -> dict[str, object]:
    """Écart d'un point maintenu `nb` tours, contre l'écart nul : tour → hausse du taux, glissement et prix ; pas exécutés sous
    l'écart ; arrêts."""
    p = c15.Paire(derouler(conf, phi, MAINTENU, nb), derouler(conf, phi, c15.NUL, nb))
    return {"tours": {t: tuple(p.ecart(nom, t) for nom in ("i_CB", "glissement", "p")) for t in (*TOURS_LUS, nb)},
            "pas": p.choc.executes, "arrets": p.arrets}


def extreme(serie, debut: int, choisir) -> tuple[float, int]:
    """(valeur en %, tour) de l'extrême de `serie` à partir du tour `debut` ; premier tour qui l'atteint."""
    k = choisir(range(debut - 1, len(serie)), key=lambda k: serie[k])
    return 100 * float(serie[k]), k + 1


def plus_bas_taux(paliers) -> tuple[float, int]:
    """Plus bas i_CB des `SUITE` tours qui suivent le dernier ordre, à π* = 2 % et φ = 1."""
    debut = paliers[-1][0]
    traj = _complete(derouler(CIBLE_2, 1.0, paliers, debut - 1 + SUITE))
    return extreme(traj.series["i_CB"], debut, min)


def _complete(traj):
    if traj.arret is not None:
        raise ControleNonTenu(f"trajectoire incomplète : {traj.refus}")
    return traj


def comparaison_du_niveau() -> dict[str, tuple[float, float, float, tuple[float, int]]]:
    """Mode → i_CB au dernier tour tenu et au suivant, r̂* d'ouverture du dernier tour tenu, plus fort glissement ensuite, en %."""
    rendu = {}
    for mode, traj in (("niveau", en_niveau(TENU, TENU + APRES)),
                       ("écart", derouler(CIBLE_2, 1.0, ((1, 1.0), (TENU + 1, 0.0)), TENU + APRES))):
        _complete(traj)
        rendu[mode] = (*(100 * traj.au_tour("i_CB", t) for t in (TENU, TENU + 1)), 100 * traj.au_tour("r_hat_ouverture", TENU),
                       extreme(traj.series["glissement"], TENU + 1, max))
    return rendu


def derive_du_taux_neutre() -> float:
    """r̂* d'ouverture du tour `LONG`, en %, sous un taux tenu en niveau sans fin."""
    return 100 * _complete(en_niveau(LONG, LONG)).au_tour("r_hat_ouverture", LONG)


def plein_emploi(paliers, nb: int = ft.FIN_DE_PARTIE) -> tuple[list[int], float]:
    """(tours où N = N^pa, plus grande part de la production visée non réalisée à ces tours, 100 (1 − y/y*), en %)."""
    s = _complete(derouler(CIBLE_2, 1.0, paliers, nb)).series
    tours = [k + 1 for k, plein in enumerate(s["plein_emploi"]) if plein]
    return tours, max((100 * (1 - float(s["y"][t - 1] / s["y_etoile"][t - 1])) for t in tours), default=0.0)


# --- Sortie -------------------------------------------------------------------------


def _executer(tache):
    fonction, *arguments = tache
    return fonction(*arguments)


def tout_mesurer() -> list:
    """Mesures dans l'ordre des tableaux ; en parallèle, à la suite sans « fork » (Windows)."""
    taches = [*((maintien, conf, phi) for phi in c15.PHIS for conf in CONFIGURATIONS), (derive_du_taux_neutre,),
              (comparaison_du_niveau,), *((plus_bas_taux, x) for x in RETRAITS.values()), *((plein_emploi, x) for x in EMPLOI.values()),
              *((maintien, conf, 0.0, TOURS_DETTE_ELEVEE) for conf in DETTE_ELEVEE)]
    ft.modules()
    if "fork" not in get_all_start_methods():
        return [_executer(t) for t in taches]
    with ProcessPoolExecutor(min(c15.coeurs(), len(taches)), get_context("fork")) as calcul:
        return list(calcul.map(_executer, taches))


def _suites(tours: list[int]) -> str:
    """« 17 à 24 », suites de tours consécutifs."""
    suites: list[list[int]] = []
    for t in tours:
        if suites and t == suites[-1][-1] + 1:
            suites[-1].append(t)
        else:
            suites.append([t])
    return " ; ".join(str(s[0]) if len(s) == 1 else f"{s[0]} à {s[-1]}" for s in suites) or "aucun"


GRANDEURS = (("taux directeur", "point"), ("glissement", "point"), ("P", "%"))


def _lignes_du_maintien(m, tete) -> list[tuple]:
    """Trois lignes de tableau, une par grandeur, de la mesure `m` de `maintien`."""
    return [(*tete, grandeur, unite, *(_tirets(x[k], 3) for x in m["tours"].values()), str(m["pas"]))
            for k, (grandeur, unite) in enumerate(GRANDEURS)]


def _liste_des_arrets(arrets) -> str:
    return "Arrêts :\n\n" + ("\n".join(arrets) or "aucun")


def rendre() -> str:
    mesures = iter(tout_mesurer())
    maintiens, arrets = [], []
    for phi in c15.PHIS:
        for conf in CONFIGURATIONS:
            m = next(mesures)
            if m["arrets"]:
                arrets.append(f"- φ = {_n(phi, 0)}, π* = {_n(100 * conf.pi, 0)} % : {m['arrets']}.")
            maintiens += _lignes_du_maintien(m, (_n(phi, 0), _n(100 * conf.pi, 0)))
    derive, niveau = next(mesures), next(mesures)
    retraits = [(nom, f"{_n(x, 2)} (tour {tour})") for nom, (x, tour) in zip(RETRAITS, mesures)]
    emploi = [(nom, _suites(tours), _n(x, 2) if tours else "—") for nom, (tours, x) in zip(EMPLOI, mesures)]
    elevee, arrets_elevee = [], []
    for conf, m in zip(DETTE_ELEVEE, mesures):
        elevee += _lignes_du_maintien(m, (conf.nom,))
        if m["arrets"]:
            arrets_elevee.append(f"- {conf.nom} : {m['arrets']}.")
    return "\n\n".join((
        "# Écart de taux maintenu, retiré ou tenu en niveau, et plein emploi (#56)\n\nMesures au moteur assemblé, sans verdict.",
        _section("Écart d'un point maintenu", "Écarts au contrôle apparié.", _tableau(
            ("φ", "π* (%)", "grandeur", "unité", *(f"tour {t}" for t in (*TOURS_LUS, ARRIVEE)), "pas exécutés"), maintiens),
                 _liste_des_arrets(arrets)),
        _section("Écart d'un point maintenu sans couverture, dette élevée",
                 f"π* = 2 %, φ = 0 ; {TOURS_DETTE_ELEVEE} tours. Écarts au contrôle apparié.", _tableau(
                     ("configuration", "grandeur", "unité", *(f"tour {t}" for t in TOURS_LUS), "pas exécutés"), elevee),
                 _liste_des_arrets(arrets_elevee)),
        _section("Plus bas taux directeur après une hausse de 4 points", f"π* = 2 %, φ = 1 ; {SUITE} tours à partir du dernier ordre.",
                 _tableau(("ordres", "plus bas i_CB (%)"), retraits)),
        _section(f"Taux tenu en niveau ou écart tenu, {TENU} tours, puis règle",
                 f"π* = 2 %, φ = 1 ; un point au-dessus de la valeur stationnaire ou de la règle ; {APRES} tours ensuite.", _tableau(
                     ("tenu", f"i_CB, tour {TENU} (%)", f"i_CB, tour {TENU + 1} (%)", f"r̂*, tour {TENU} (%)", "plus fort glissement ensuite (%)"),
                     [(mode, _n(a, 2), _n(b, 2), _n(r, 2), f"{_n(x, 2)} (tour {tour})")
                      for mode, (a, b, r, (x, tour)) in niveau.items()]),
                 f"Taux tenu en niveau sans fin : r̂* = {_n(derive, 1)} % au tour {LONG}."),
        _section("Plein emploi", f"π* = 2 %, φ = 1 ; tours 1 à {ft.FIN_DE_PARTIE}. Production visée non réalisée : 100 (1 − y/y*).", _tableau(
            ("ordres", "tours où N = N^pa", "production visée non réalisée, au plus (%)"), emploi)))) + "\n"


def main() -> int:
    ft.publier(rendre())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

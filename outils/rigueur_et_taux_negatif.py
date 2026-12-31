"""Plus forte rigueur sans taux directeur négatif, et coût d'un taux négatif, au moteur assemblé (#223 ; M58, P751). Mesures sans verdict.

**Objet.** Critères CS-1 et CS-3 de la fiche `docs/blocs/titres_et_taux_negatifs.md`, § 2.4. À rejouer après Dette-2 (#338), les réglages
a_π et a_I (#322) et λ_e (P751).

1. *CS-1* : par cible (π* = 0, 2 et 10 %), par levier (dépense, barème), pour un choc permanent ou des tours 1 à 12, sur 120 et 720 tours,
   plus forte rigueur sans i_CB < 0 ; sans i_CB < −0,75 % (repère observé, **non une limite**) ; sans |Δϱ_L| > 10 points (plage d'usage, P712) ;
2. *CS-3* : profondeur et durée du taux négatif, capital et investissement, sous les chocs de TR1 (barème +10 points) et de TR2 (dépense −20 %),
   1 200 tours, et sous la dépense ÷ 2 aux tours 1 à 12, 720 tours, à chacune des trois cibles.

**Principe.** Moteur inchangé : socle, états résolus, chocs et contrôle des chocs d'`outils/releve_titres.py`. La rigueur est l'effort E < 0, en
points de PIB de l'état de référence (`valeur_du_levier` d'`outils/fermeture_budgetaire.py`).

**Lecture de CS-1.** Grille au centième de point : la valeur publiée est la plus forte rigueur admise, donc arrondie vers zéro ; un centième de
plus ne l'est pas. Recherche depuis 0 par pas de 0,25 jusqu'au premier manque, puis bissection au centième dans ce pas ; un manque plus étroit que
0,25 point, suivi de rigueurs admises, ne serait pas vu. Sans manque jusqu'à −20 points, « au-delà de −20,00 » ; les deux leviers restent alors dans
leur domaine, sinon la table refuse la valeur et l'outil s'arrête. Un arrêt du moteur dans la fenêtre, sans manque avant lui, est un motif distinct, publié.

**Conventions.** Tour n = pas n − 1. Taux par an. Capital : K de clôture/(12 PIB du pas) ; investissement/PIB : valeurs du pas.

**Contrôle d'arrêt.** À chaque tour, θ_G et τ_H relus sur les montants du moteur sont ceux que le choc impose : injecté au tour 1 avec son ampleur,
retiré au tour 13 s'il est temporaire. Le témoin sans choc n'a, sur 1 200 tours, ni arrêt, ni tour négatif, ni |Δϱ_L| > 10 points. Sinon
`ControleNonTenu` est levée et rien n'est publié (M48).

**Commande** : `uv run python outils/rigueur_et_taux_negatif.py`, sans argument, moins de deux minutes sur quatre cœurs. Code 0, ou 1 sur un
contrôle non tenu. Ni date ni durée dans la sortie ; son empreinte SHA-256 va sur la sortie d'erreur.
"""

from __future__ import annotations

import importlib.util
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_all_start_methods, get_context
from pathlib import Path

from nations.observation.observateur import FinDePas

if "releve_titres" not in sys.modules:
    _rt = importlib.util.spec_from_file_location("releve_titres", Path(__file__).resolve().parent / "releve_titres.py")
    sys.modules[_rt.name] = importlib.util.module_from_spec(_rt)
    _rt.loader.exec_module(sys.modules[_rt.name])
rt = sys.modules["releve_titres"]
c15, ft, fb = rt.c15, rt.ft, rt.fb
ControleNonTenu, _n, _tableau, _section = rt.ControleNonTenu, rt._n, rt._tableau, rt._section

CIBLES, LEVIERS, NOMS = ft.CIBLES, ft.LEVIERS, {"theta_G": "dépense", "tau_H": "barème"}
FENETRES = (ft.FIN_DE_PARTIE, ft.H)  # 120 et 720 tours
DUREES = (None, ft.DUREE)  # permanent ; tours 1 à 12
PAS, BORNE = 25, 2000  # centièmes de point
REPERE = fb.TAUX_RELEVE  # −0,75 %
CRITERES = {  # nom : (libellé, manque au tour)
    "zéro": ("i_CB ≥ 0", lambda i, d_rho: i < 0),
    "repère": ("i_CB ≥ −0,75 % (repère, non limite)", lambda i, d_rho: i < REPERE),
    "plage": ("∣Δϱ_L∣ ≤ 10 points", lambda i, d_rho: abs(d_rho) > fb.DOMAINE_GARANTI)}
ARRET = "arrêt du moteur"
COUTS = (("barème +10 points, permanent", rt.BAREME_10, 1200), ("dépense −20 %, permanente", rt.DEPENSE_08, 1200),
         ("dépense ÷ 2, tours 1 à 12", rt.Choc("theta_G", "facteur", 0.5, ft.DUREE), ft.H))
LONGUEUR_DU_TEMOIN = 1200


class Releve(rt.Releve):
    """Relevé d'`outils/releve_titres.py`, plus le capital de clôture rapporté au PIB annuel du pas."""

    def relever(self, e) -> None:
        super().relever(e)
        if type(e) is FinDePas:
            self.series.setdefault("capital", []).append(e.etat.K / (ft.N * self.series["PIB"][-1]))


def exiger_le_temoin(pi: float, nb: int = LONGUEUR_DU_TEMOIN) -> None:
    """Sans choc, aucun arrêt ni aucun manque des trois critères."""
    traj = rt.derouler(pi, None, nb, Releve)
    manques = [nom for nom in CRITERES if premier_manque(traj, nom, nb) is not None]
    if traj.arret is not None or manques:
        raise ControleNonTenu(f"π* = {pi:g}, témoin sans choc : {traj.refus or manques}")


# --- CS-1 ---------------------------------------------------------------------------


def premier_manque(traj, critere: str, fenetre: int) -> str | None:
    """Motif du premier manque aux tours 1 à `fenetre` : le critère, ou l'arrêt du moteur s'il vient avant ; None si la rigueur est admise."""
    manque = CRITERES[critere][1]
    if any(manque(i, d) for i, d in zip(traj.series["i_CB"][:fenetre], traj.series["d_rho"][:fenetre], strict=True)):
        return critere
    return ARRET if traj.executes < fenetre else None


def plus_forte(manque) -> tuple[int, str | None]:
    """(plus forte rigueur admise, en centièmes ; motif du refus un centième plus loin, None si la borne est atteinte sans manque).
    `manque(k)` : motif du refus à k centièmes, ou None."""
    haut = next((k for k in range(PAS, BORNE + 1, PAS) if manque(k) is not None), None)
    if haut is None:
        return BORNE, None
    bas = haut - PAS
    while haut - bas > 1:
        milieu = (bas + haut) // 2
        bas, haut = (milieu, haut) if manque(milieu) is None else (bas, milieu)
    return bas, manque(haut)


def seuils(pi: float, levier: str, fin: int | None, fenetres=FENETRES, criteres=tuple(CRITERES)) -> dict[tuple[int, str], tuple[int, str | None]]:
    """(fenêtre, critère) → (plus forte rigueur admise, motif) ; une trajectoire longue sert aussi aux fenêtres plus courtes."""
    motifs: dict[tuple[int, int], dict] = {}

    def manque(k: int, fenetre: int, critere: str) -> str | None:
        lue = next((n for n in fenetres if n >= fenetre and (k, n) in motifs), None)
        if lue is None:
            traj = rt.derouler(pi, rt.Choc(levier, "effort", -k / 100, fin), fenetre, Releve)
            lue = fenetre
            motifs[k, lue] = {(n, nom): premier_manque(traj, nom, n) for n in fenetres if n <= lue for nom in criteres}
        return motifs[k, lue][fenetre, critere]
    return {(n, nom): plus_forte(lambda k, n=n, nom=nom: manque(k, n, nom)) for n in sorted(fenetres, reverse=True) for nom in criteres}


# --- CS-3 ---------------------------------------------------------------------------


def cout(pi: float, choc, nb: int) -> dict[str, object]:
    """Profondeur et durée du taux négatif ; (tour, capital/PIB annuel, investissement/PIB) au tour 1, au tour du minimum et au dernier."""
    traj = rt.derouler(pi, choc, nb, Releve)
    i = traj.series["i_CB"]
    negatifs = [k + 1 for k, x in enumerate(i) if x < 0]
    creux = int(i.argmin()) + 1
    return {"minimum": float(i.min()), "creux": creux, "negatifs": len(negatifs), "premier": negatifs[0] if negatifs else None,
            "dernier": negatifs[-1] if negatifs else None, "arret": traj.refus,
            "capital": [(t, traj.au_tour("capital", t), traj.au_tour("I", t)) for t in (1, creux, traj.executes)]}


# --- Sortie -------------------------------------------------------------------------


def _executer(tache):
    fonction, *arguments = tache
    return fonction(*arguments)


def tout_mesurer() -> list:
    """Témoins, puis seuils et coûts, dans l'ordre des tableaux ; en parallèle, à la suite sans « fork » (Windows)."""
    # Les chocs temporaires, plus longs à chercher, partent les premiers.
    recherches = [(seuils, pi, levier, fin) for fin in DUREES for pi in CIBLES for levier in LEVIERS]
    couts = [(cout, pi, choc, nb) for _, choc, nb in COUTS for pi in CIBLES]
    taches = [*((exiger_le_temoin, pi) for pi in CIBLES), *reversed(recherches), *couts]
    ft.modules()
    if "fork" not in get_all_start_methods():
        rendus = [_executer(t) for t in taches]
    else:
        for pi in CIBLES:  # états résolus et effort unitaire, partagés par les processus
            rt.Choc("tau_H", "effort", -1.0).valeur(pi)
        with ProcessPoolExecutor(min(c15.coeurs(), len(taches)), get_context("fork")) as calcul:
            rendus = list(calcul.map(_executer, taches))
    n = len(CIBLES)
    return [*reversed(rendus[n:n + len(recherches)]), *rendus[n + len(recherches):]]


def _seuil(k: int, motif: str | None, critere: str) -> str:
    valeur = _n(-k / 100, 2)
    return f"au-delà de {valeur}" if motif is None else valeur if motif == critere else f"{valeur} ({motif})"


def _pi(pi: float) -> str:
    return _n(100 * pi, 0)


def rendre() -> str:
    mesures = iter(tout_mesurer())
    tableaux = {}
    for fin in DUREES:
        cas = {(pi, levier): next(mesures) for pi in CIBLES for levier in LEVIERS}
        tableaux[fin] = [(_pi(pi), str(fenetre), NOMS[levier], *(_seuil(*cas[pi, levier][fenetre, nom], nom) for nom in CRITERES))
                         for pi in CIBLES for fenetre in FENETRES for levier in LEVIERS]
    taux, capital = [], []
    for libelle, _, nb in COUTS:
        for pi in CIBLES:
            m = next(mesures)
            tete = (libelle, _pi(pi), str(nb))
            taux.append((*tete, _n(100 * m["minimum"], 2), str(m["creux"]), str(m["negatifs"]), str(m["premier"] or "—"), str(m["dernier"] or "—"),
                         m["arret"] or "aucun"))
            capital.append((*tete, *(f"{_n(x, 2)} (tour {t})" for t, x, _ in m["capital"]), *(_n(100 * x, 1) for _, _, x in m["capital"])))
    entetes = ("π* (%)", "tours", "levier", *(libelle for libelle, _ in CRITERES.values()))
    return "\n\n".join((
        "# Rigueur et taux directeur négatif (#223)\n\nCritères CS-1 et CS-3 de `docs/blocs/titres_et_taux_negatifs.md`, § 2.4. Moteur assemblé, "
        "table T1, φ = 1, état résolu ; mesures sans verdict.",
        _section("CS-1, choc permanent", "Plus forte rigueur admise, en points de PIB de l'état de référence, au centième, arrondie vers zéro ; chaque "
                 "condition est tenue à tous les tours de la fenêtre. −0,75 % est un repère, non une limite.", _tableau(entetes, tableaux[None])),
        _section(f"CS-1, choc des tours 1 à {ft.DUREE}", "Mêmes lectures.", _tableau(entetes, tableaux[ft.DUREE])),
        _section("CS-3, profondeur et durée du taux négatif", _tableau(
            ("choc", "π* (%)", "tours", "plus bas i_CB (%)", "son tour", "tours où i_CB < 0", "premier", "dernier", "arrêt"), taux)),
        _section("CS-3, capital et investissement", "Capital de clôture sur le PIB annuel du pas ; investissement en % du PIB du pas.", _tableau(
            ("choc", "π* (%)", "tours", "K/PIB, tour 1", "K/PIB, minimum du taux", "K/PIB, dernier tour", "I/PIB, tour 1", "I/PIB, minimum du taux",
             "I/PIB, dernier tour"), capital)))) + "\n"


def main() -> int:
    ft.publier(rendre())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

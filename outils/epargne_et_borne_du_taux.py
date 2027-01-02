"""Épargne des ménages sensible au taux (#340, M54) : bloc réel contre V3 composée, sensibilité à η_D, plus bas taux directeur.

**Objet.** Mesures qui n'existaient qu'en sondes et qui fondent un critère de #340 ou la borne de saisie de P702 (P566).

1. *Bloc réel contre V3 composée* (critères 2, 3 et 6 à 8 de #340). V3 a été jugée dans la fiche T3 par une sous-classe posée sur
   un moteur sans elle ; `src/` la porte depuis M54 et `outils/poids_du_taux.py` lit ce bloc réel. La composition d'origine
   n'est gardée qu'ici (ADR 0022, point 23), en témoin : H4 y est écrite autrement, sur le bloc réel à η_D = 0.
   Critère 2 : sept trajectoires de 120 tours (contrôle ; dépense, taux et cible à ±1), toutes les variables d'état, du pas et
   du relevé, écart relatif de dénominateur max(|x| ; 0,01) au plus à 1e−12 (P706, P710). Le plancher de 0,01 vaut ici pour
   toutes les séries, ce qui est plus large que la lettre de P710, « pour un taux ». À côté, les séries hors seuil à la
   lettre, sans dénominateur plancher. Critères 3, 6, 7 et 8 : exigences de `poids_du_taux.py` sous les deux, mêmes verdicts.
2. *Sensibilité* : A3, B5 et B7 à η_D = 1,25 et 5, et borne de saisie (fiche, § 3.8). Hors verdict : le verdict est à 2,5.
3. *Plus bas taux directeur* sur 120 tours après une hausse de 3, 4 ou 5 points tenue 12 tours et retirée en une fois : seule,
   répétée un an plus tard, jointe à une dépense réduite dès le tour 1 et tenue, ou en série (fiche, § 3.7).

**Sans rappel de dette** : comme tous les outils des fiches T2 et T3, il mesure le moteur à φ_b = 0 (#338 ; ADR 0015, annotation du
01/01/2027, point 9), c'est-à-dire celui d'avant la décision M53, et ne dit rien du moteur à la table en vigueur.

L'outil publie ; il ne choisit ni η_D ni la borne. Il charge `poids_du_taux.py` et n'en change aucune sortie.

**Commande** : `uv run python outils/epargne_et_borne_du_taux.py`, sans argument, environ deux minutes sur quatre cœurs. Code 1
si le critère 2 n'est pas tenu ou si un verdict diffère. Ni date ni durée dans la sortie ; empreinte sur la sortie d'erreur.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from nations.blocs.menages import budget_de_consommation
from nations.moteur.conversions import par_pas

if "poids_du_taux" not in sys.modules:
    _pt = importlib.util.spec_from_file_location("poids_du_taux", Path(__file__).resolve().parent / "poids_du_taux.py")
    sys.modules[_pt.name] = importlib.util.module_from_spec(_pt)
    _pt.loader.exec_module(sys.modules[_pt.name])
pt = sys.modules["poids_du_taux"]
ft, li, fb, PI, FIN = pt.ft, pt.li, pt.fb, pt.PI, pt.FIN
_n, _tableau, _section, _tirets = pt._n, pt._tableau, pt._section, pt._tirets

SEUIL_2 = 1e-12  # critère 2, relatif
HAUSSES, TENUE, UN_AN_PLUS_TARD = (3, 4, 5), 12, 24  # points, tours, pas de la seconde hausse
CALENDRIERS = tuple(product((3, 6, 12), (6, 9, 12, 18)))  # (tours tenus, tours de retrait), répétés sur 120 tours


# --- V3 composée --------------------------------------------------------------------


@dataclass(frozen=True)
class Temoin(pt.Configuration):
    """V3 sur les ménages d'avant M54 : table du statu quo, η_D = 0, et H4 posée par `composer`."""

    @property
    def table(self) -> dict[str, float]:
        return dict(fb.TABLE_DU_STATU_QUO)

    @property
    def nom(self) -> str:
        return super().nom + " composée"


def composer(assemblage, conf, cad, **options):
    """Blocs de `poids_du_taux.composer` ; pour le témoin, ménages dont le terme e^(−εx) Ṽ remplace Ṽ dans l'écart à V*, ϱ̄_D
    étant celle de l'état initial (`cad`)."""
    blocs = pt.composer(assemblage, conf, cad, **options)
    if not isinstance(conf, Temoin):
        return blocs

    class MenagesComposes(type(next(b for b in blocs if b.declaration.radical == "menages"))):
        __slots__ = ()

        def phase_2(self, vue):  # H4 ; H5 suit
            o, ecrits = vue.ouverture, {}
            super().phase_2(pt.bo._Relais(vue, ecrire_pas=ecrits.__setitem__))
            x = (1 + o.i_D) / (1 + o.pi_etoile) - 1 - cad.rho_bar_D
            ecrits["C_regle"] += (par_pas(vue.parametres.menages.lambda_H) * math.expm1(-conf.eps * x)
                                  * (max(0.0, o.D_H) + o.B_H))
            ecrits["C_plan"] = budget_de_consommation(o.D_H, ecrits["C_regle"])
            for nom, valeur in ecrits.items():
                vue.ecrire_pas(nom, valeur)
    return tuple(MenagesComposes() if b.declaration.radical == "menages" else b for b in blocs)


class ReleveEntier(li.Releve):
    """Relevé des lectures, plus chaque variable du pas (« v: ») et chaque nombre de l'état de clôture (« e: »)."""

    def relever(self, e) -> None:
        super().relever(e)
        if type(e) is ft.FinDePas:
            etat = ((nom, getattr(e.etat, nom)) for nom in e.etat.__dataclass_fields__)
            for nom, x in (*((f"v:{nom}", x) for nom, x in dict(e.variables_du_pas).items()),
                           *((f"e:{nom}", x) for nom, x in etat if type(x) is float)):
                self.series.setdefault(nom, []).append(x)


li._composer, ft.blocs_des_options = composer, SimpleNamespace(blocs_de_l_option=composer)
li.Releve = ft.Releve = ReleveEntier
REEL = pt.S0_V3
COMPOSEE = replace(REEL, conf=Temoin(eps=REEL.conf.eps, detenue=True))


# --- 1. Bloc réel contre V3 composée ------------------------------------------------

CHOCS = {"contrôle": ft.controle,
         **{f"dépense {_n(s, 0, True)}": lambda e, s=s: ft.permanent(e, "theta_G", float(s)) for s in (1, -1)},
         **{f"taux {_n(s, 0, True)}, 12 tours": lambda e, s=s: pt.taux_decide(e, ((0, s), (TENUE, 0))) for s in (1, -1)},
         **{f"cible {_n(s, 0, True)}": lambda e, s=s: li.marche(e, s) for s in (1, -1)}}
CRITERES = {"A2, B2": "3", "A3": "6", "A3 bis": "6", "A5": "7", "A6": "7", "B3": "8", "B4": "8", "B5": "8", "B7": "8"}


def ecarts_du_critere_2(choc: str) -> tuple[int, float, str, int]:
    """(séries, plus grand écart, série en cause, séries au-delà de 1e−12 à la lettre), bloc réel contre V3 composée. Une série
    absente d'un côté, ou un arrêt dans les 120 tours, est un écart infini."""
    ici, la = (CHOCS[choc](e) for e in (REEL, COMPOSEE))
    if min(ici.executes, la.executes) < FIN or ici.series.keys() != la.series.keys():
        return len(la.series), math.inf, "arrêt, ou séries différentes", len(la.series)
    pires, lettre = {}, 0
    for nom, attendue in la.series.items():
        attendue = attendue[:FIN]
        d = np.abs(ici.series[nom][:FIN] - attendue)
        pires[nom] = float((d / np.maximum(np.abs(attendue), ft.tac.ml().PLANCHER)).max())
        lettre += bool((d > SEUIL_2 * np.abs(attendue)).any())
    pire = max(pires, key=pires.get)
    return len(pires), pires[pire], pire, lettre


def comparer_un_critere(critere: str) -> tuple[str, str, float, bool]:
    """(verdict sous le bloc réel, sous V3 composée, plus grand écart des valeurs, mêmes constats)."""
    ici, la = pt.constats(REEL, critere), pt.constats(COMPOSEE, critere)
    memes = [c[1:2] + c[3:] for c in ici] == [c[1:2] + c[3:] for c in la] and [
        c.valeur is None for c in ici] == [c.valeur is None for c in la]
    ecart = max((ft.tac.ecart_relatif(a.valeur, b.valeur) for a, b in zip(ici, la)
                 if None not in (a.valeur, b.valeur)), default=0.0)
    return li._rendu(REEL, critere), li._rendu(COMPOSEE, critere), ecart, memes


def _bloc_reel() -> tuple[list[str], bool]:
    lignes = [(choc, *ecarts_du_critere_2(choc)) for choc in CHOCS]
    criteres = [(critere, n, *comparer_un_critere(critere)) for critere, n in CRITERES.items()]
    tenu, memes = all(x[2] <= SEUIL_2 for x in lignes), all(x[-1] for x in criteres)
    return [
        _section("Critère 2 de #340 : bloc réel contre V3 composée", "120 tours ; écart relatif, dénominateur max(∣x∣ ; 0,01).",
                 _tableau(("trajectoire", "séries", "plus grand écart", "série", "séries > 1e−12 à la lettre"),
                          [(c, str(n), ft._sci(x), nom, str(k)) for c, n, x, nom, k in lignes]),
                 f"Verdict : {li.verdict(tenu)} (P710) ; à la lettre, sans plancher, {sum(x[4] for x in lignes)} séries sur "
                 f"{sum(x[1] for x in lignes)} dépassent 1e−12."),
        _section("Critères 3 et 6 à 8 de #340 : exigences de la fiche, bloc réel et V3 composée", _tableau(
            ("exigence", "critère de #340", "bloc réel", "V3 composée", "plus grand écart des valeurs", "mêmes constats"),
            [(c, n, ici, la, ft._sci(x), li._ouinon(m)) for c, n, ici, la, x, m in criteres]))], tenu and memes


# --- 2. Sensibilité à η_D -----------------------------------------------------------


def a_eta_D(eta_D: float):
    return replace(REEL, conf=replace(REEL.conf, eps=eta_D))


SENSIBILITE = tuple(a_eta_D(x) for x in fb.GRILLES["eps"])
CRITERES_SENSIBLES = ("A3", "A6", "B3", "B5", "B7")  # A6 : sans lui, R n'est pas lu


def _sensibilite() -> str:
    def cellules(essai):
        lues = pt.constats(essai, "A3")
        a, b = (max(c.valeur for c in lues if c.grandeur.startswith(x)) for x in ("(a)", "(b)"))
        une, quarts = (max(c.valeur for c in pt.constats(essai, "B7") if f"retrait {nom}" in c.grandeur) for nom in pt.RETRAITS)
        bas = min(c.valeur for c in pt.constats(essai, "B3") if c.grandeur.startswith("taux +5"))
        return (_n(essai.conf.eps, 2), _tirets(a, 3), _tirets(b, 3), li._rendu(essai, "A3"),
                _tirets(pt.valeur(essai, "B5", "R"), 3), li._rendu(essai, "B5"), _tirets(une, 3), _tirets(quarts, 3),
                li._rendu(essai, "B7"), _tirets(bas, 2), str(pt.valeur(essai, "B3", "borne")))
    return _section("Sensibilité à η_D : A3, B5, B7 et borne de saisie (mesure, hors verdict)", _tableau((
        "η_D", "A3 (a), contresens", "A3 (b), contresens", "A3", "R (0,5 à 2)", "B5", "B7, en une fois (< 1)",
        "B7, par quarts (≤ 0,5)", "B7", "plus bas i_CB à +5 points (%)", "borne de saisie (points)"),
        [cellules(e) for e in SENSIBILITE]))


# --- 3. Plus bas taux directeur -----------------------------------------------------


def en_serie(tenus: int, retrait: int) -> tuple[tuple[int, int], ...]:
    """(pas, part de la hausse en place) d'une hausse de `tenus` tours, retirée `retrait` tours, répétée sur 120 tours."""
    return tuple((debut + t, part) for debut in range(0, FIN, tenus + retrait) for t, part in ((0, 1), (tenus, 0))
                 if debut + t < FIN)


SEULE = ((0, 1), (TENUE, 0))
CAS = {"seule": (0.0, (SEULE,)),
       "répétée un an plus tard": (0.0, ((*SEULE, (UN_AN_PLUS_TARD, 1), (UN_AN_PLUS_TARD + TENUE, 0)),)),
       "dépense −0,5 point de PIB": (-0.5, (SEULE,)), "dépense −1 point de PIB": (-1.0, (SEULE,)),
       f"en série, pire de {len(CALENDRIERS)} calendriers": (0.0, tuple(en_serie(*c) for c in CALENDRIERS))}


def plus_bas_taux(hausse: float, profil, E: float) -> tuple[float, int]:
    """(plus bas i_CB en %, tour) sur 120 tours : hausse × part du `profil` sur la prescription, dépense changée de E dès le
    tour 1. Un arrêt du moteur, ou un choc non injecté, arrête l'outil."""
    b = ft.branche(PI)
    o = ft.assembler(REEL, PI, ft.tables_du_levier("theta_G", E) if E else b.ordonnanceur.parametres)
    choc = ft.derouler(tuple((t, o, 0.01 * hausse * part) for t, part in profil), b.etat, FIN)
    li.exiger_injection(REEL, choc, "i_CB", 0.01 * hausse, f"hausse de {hausse} points")
    if E:
        attendu = (fb.valeur_du_levier(PI, "theta_G", E) - 1) * ft.controle(REEL).au_tour("G_vise", 1)
        li.exiger_injection(REEL, choc, "G_vise", attendu, f"dépense, E = {E!r}")
    if choc.executes < FIN:
        raise ft.ControleNonTenu(f"hausse de {hausse} points, {profil!r}, E = {E!r} : {choc.refus}")
    i = choc.series["i_CB"]
    return 100 * float(i.min()), int(i.argmin()) + 1


def _plus_bas_taux() -> str:
    def cellule(hausse, E, profils):
        bas, tour, rang = min((*plus_bas_taux(hausse, p, E), k) for k, p in enumerate(profils))
        return f"{_n(bas, 2)} (tour {tour}" + ("" if len(profils) == 1 else ", {} tours sur {}".format(
            CALENDRIERS[rang][0], sum(CALENDRIERS[rang]))) + ")"
    return _section("Plus bas taux directeur sur 120 tours, en % (mesure)", "π* = 2 % ; hausse au-dessus de la prescription, 12 "
                    "tours, retirée en une fois.", _tableau(("hausse", *(f"+{h} points" for h in HAUSSES)), [
                        (nom, *(cellule(h, *cas) for h in HAUSSES)) for nom, cas in CAS.items()]))


def rendre() -> tuple[str, bool]:
    li.controler()
    pt.mesurer((REEL, COMPOSEE), lambda e: tuple(CRITERES))
    pt.mesurer((SENSIBILITE[0], SENSIBILITE[2]), lambda e: CRITERES_SENSIBLES)
    comparaison, tenu = _bloc_reel()
    return "\n\n".join(("# Épargne des ménages sensible au taux : bloc réel, sensibilité et plus bas taux directeur (#340)\n\n"
                        "Fiche `docs/blocs/taux_et_anticipations.md`, § 3.7 et § 3.8. Simple mesure : aucune recommandation.",
                        *comparaison, _sensibilite(), _plus_bas_taux())) + "\n", tenu


def main() -> int:
    sortie, tenu = rendre()
    ft.publier(sortie)
    return 0 if tenu else 1


if __name__ == "__main__":
    raise SystemExit(main())

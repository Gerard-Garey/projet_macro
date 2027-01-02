"""Relevé des trajectoires d'avant le mécanisme des titres, et comparaison du moteur à ce relevé (#148 ; M57, P751).

**Objet.** Fiche `docs/blocs/titres_et_taux_negatifs.md`, § 2.5 : figer, avant tout code du moteur, les séries dont dépendent
les critères CT-2, CT-9 et J1 (§ 2, liste fermée), puis comparer le moteur modifié à ces séries. Le moteur d'avant ne pourra
plus tourner : son encours négatif sera refusé à l'ouverture.

**Principe.** Moteur inchangé : socle assemblé, table T1, φ = 1, graine 0, état résolu à chaque π* (`resoudre` d'`outils/critere_15.py`),
trajectoires et relevé d'`outils/fermeture_trajectoires.py`, effort E par `valeur_du_levier` d'`outils/fermeture_budgetaire.py`.
Trajectoires TR1, TR2, TR3, TR4, TR7 et les deux de TR8 (§ 2.1). « Barème +10 points » : τ_H + 0,10 ; « dépense × k » : θ_G de la table × k.

**Conventions.** Tour n = pas n − 1. Tours gardés : 1 à 240, puis tous les 12. D_H, L, B, M^G et r̂* sont lus à la clôture ;
D_c/(12 PIB) à l'ouverture, sur le PIB du pas ; M^G*, Em, G^plan, G^visé et PIB sont ceux du pas ; la somme des PIB des 12 derniers
tours commence au tour 12. Taux par an, montants en u.m. Les repères (premier plafond de caisse, premier tour où B < 0, plus bas
i_CB) sont lus sur **tous** les tours. Plafond de caisse actif : G^plan < G^visé (E1), Tr < Tr^lev (E6), perte non couverte > 0 (E13).

**Jugements de `--comparer`** (« avant » : le relevé ; « après » : le moteur présent)
- *CT-2*, sur TR1, TR2 et TR8, aux tours gardés strictement antérieurs au premier plafond de caisse, au plus tôt des deux moteurs : écart
  relatif ≤ 1e−9 sur y, P, C^vol, I^vol, D_H et L ; absolu ≤ 1e−9 sur i_CB, r̂* et D_c/(12 PIB) ;
- *J1*, sur TR1 à TR4, aux tours gardés dès le tour 12, montants en % du PIB des 12 derniers tours du même moteur : (dette − épargne)
  d'après égale B d'avant à 1e−9 près, et min(dette ; épargne) ≤ 1e−12 ; épargne = max(0 ; M^G − M^G*) ;
- *CT-9*, sur TR7 : écarts de y et de P, et part payée G^plan/G^visé, publiés. Son exigence (part payée = 1 au tour 81) est lue
  dans le texte, sans effet sur le code de sortie : le moteur d'avant la manque, et sa comparaison à lui-même doit être conforme.
La ligne finale dit chaque critère séparément, et nomme les fenêtres de CT-2 qu'un plafond nouveau rend plus courtes qu'au relevé.
Tous les autres écarts sont publiés sans verdict. Écart d'un encours ou d'une émission : en part du PIB annuel d'avant.

**Contrôle d'arrêt.** À chaque tour, θ_G et τ_H relus sur les montants du moteur sont ceux que le choc impose ; sinon `ControleNonTenu` (M48).

**Commandes** : `uv run python outils/releve_titres.py --ecrire` écrit `outils/releve_titres_<sha>.json` (SHA court de HEAD ; refusé si
`src/` porte une modification non commitée ou si une trajectoire s'arrête) ; `--comparer FICHIER` compare. Quelques secondes.
Codes : 0, CT-2 et J1 tenus ; 1, l'un des deux ne l'est pas, ou trajectoire arrêtée ; 2, relevé illisible, série du relevé ou du moteur
d'une autre forme (valeur non finie, longueur inégale), ou écriture refusée.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import platform
import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path

from nations.assemblage import socle as assemblage
from nations.moteur.parametres import varier
from nations.observation.observateur import FinDePas

if "critere_15" not in sys.modules:
    _c15 = importlib.util.spec_from_file_location("critere_15", Path(__file__).resolve().parent / "critere_15.py")
    sys.modules[_c15.name] = importlib.util.module_from_spec(_c15)
    _c15.loader.exec_module(sys.modules[_c15.name])
c15 = sys.modules["critere_15"]
ft, fb = c15.ft, c15.ft.fb
ControleNonTenu, _n, _tableau, _section = c15.ControleNonTenu, c15._n, c15._tableau, c15._section

RACINE = Path(__file__).resolve().parents[1]
N = ft.N
CONFIGURATIONS = {conf.pi: conf for conf in c15.CONFIGURATIONS[:3]}  # π* = 0, 2 et 10 %
FORME = 1  # version de la forme du fichier
TOURS_CONTINUS = 240
TOLERANCE_DU_LEVIER = 1e-9  # relative, sur le levier relu


class ReleveRefuse(ValueError):
    """Relevé illisible ou d'une autre forme, ou écriture refusée (code 2)."""


class TrajectoireArretee(RuntimeError):
    """Une trajectoire du relevé ne va pas à son terme."""


# --- Chocs et trajectoires ----------------------------------------------------------


@dataclass(frozen=True)
class Choc:
    """Changement d'un seul levier dès le tour 1, permanent ou jusqu'au tour `fin` compris. `forme` : `facteur` ou `ajout` sur la
    valeur de la table, ou `effort`, en points de PIB."""

    levier: str
    forme: str
    x: float
    fin: int | None = None

    def valeur(self, pi: float) -> float:
        """Valeur du levier dans la table pendant le choc."""
        base = getattr(tables(pi).finances_publiques, self.levier)
        if self.forme == "effort":
            v = fb.valeur_du_levier(pi, self.levier, self.x)
            return base * v if self.levier == "theta_G" else v
        return {"facteur": base * self.x, "ajout": base + self.x}[self.forme]

    def au_tour(self, pi: float, tour: int) -> float:
        return self.valeur(pi) if self.fin is None or tour <= self.fin else getattr(tables(pi).finances_publiques, self.levier)


BAREME_10, DEPENSE_08 = Choc("tau_H", "ajout", 0.10), Choc("theta_G", "facteur", 0.8)


@dataclass(frozen=True)
class Essai:
    libelle: str
    pi: float
    choc: Choc
    nb: int


ESSAIS = {
    "TR1": Essai("barème +10 points, permanent", 0.02, BAREME_10, 1200),
    "TR2": Essai("dépense −20 %, permanente", 0.0, DEPENSE_08, 1200),
    "TR3": Essai("dépense ÷ 2, permanente", 0.0, Choc("theta_G", "facteur", 0.5), 48),
    "TR4": Essai("dépense × 0,6 aux tours 1 à 130, puis rendue", 0.02, Choc("theta_G", "facteur", 0.6, 130), 1200),
    "TR7": Essai("dépense × 0,6 aux tours 1 à 80, puis rendue", 0.02, Choc("theta_G", "facteur", 0.6, 80), 240),
    "TR8 dépense": Essai("rigueur de 3 points par la dépense, permanente", 0.0, Choc("theta_G", "effort", -3.0), 1200),
    "TR8 barème": Essai("rigueur de 3 points par le barème, permanente", 0.0, Choc("tau_H", "effort", -3.0), 1200),
}


def tables(pi: float):
    return c15.resoudre(CONFIGURATIONS[pi], 1.0).parametres


class Releve(ft.Releve):
    """Relevé d'`outils/fermeture_trajectoires.py`, plus les encours, la caisse de l'État et les deux leviers relus sur les montants."""

    def relever(self, e) -> None:
        if type(e) is FinDePas:
            v, g, o, s = dict(e.variables_du_pas), dict(e.grandeurs_ouverture), self._etat, e.etat
            valeurs = {
                "D_H": s.D_H, "L": s.L, "M_G": s.M_G, "K": s.K, "M_G_etoile": v["M_G_etoile"], "Em": v["Em"], "G_plan": v["G_plan"],
                "Tr": v["Tr"], "Tr_lev": v["Tr_lev"], "perte_non_couverte": v["perte_non_couverte"],
                # θ_G (1 − U^eq) et τ_H effectifs du pas, par E1 et E3.
                "theta_G_lu": v["G_vise"] / (o.registre_prix[0] * (1 + g["pi_etoile_pas"]) * o.pr * o.N_pa),
                "tau_H_lu": (v["T_H"] - v["T_cou"] - v["T_rap"]) / (g["Gamma_e"] * o.Y_HS_m1)}
            for nom, x in valeurs.items():
                self.series.setdefault(nom, []).append(x)
        super().relever(e)


def exiger_le_choc(pi: float, choc: Choc | None, traj) -> None:
    """À chaque tour exécuté, les deux leviers relus sont ceux du choc : injecté au tour 1 avec son ampleur, puis retiré (M48).
    `choc` None : témoin, leviers de la table."""
    if not traj.executes:
        raise ControleNonTenu(f"π* = {pi:g}, {choc} : aucun tour exécuté, {traj.refus}")
    t = tables(pi)
    for levier in ft.LEVIERS:
        base = getattr(t.finances_publiques, levier)
        if choc is not None and choc.levier == levier and choc.x != 0 and choc.valeur(pi) == base:
            raise ControleNonTenu(f"π* = {pi:g}, {choc} : choc sans ampleur")
        for tour in range(1, traj.executes + 1):
            lu = traj.au_tour(f"{levier}_lu", tour) / (1 - t.travail.U_eq if levier == "theta_G" else 1.0)
            attendu = choc.au_tour(pi, tour) if choc is not None and choc.levier == levier else base
            if not abs(lu - attendu) <= TOLERANCE_DU_LEVIER * base:
                raise ControleNonTenu(f"π* = {pi:g}, {choc} : {levier} = {lu!r} au tour {tour}, {attendu!r} attendu")


def derouler(pi: float, choc: Choc | None, nb: int, observer=Releve):
    """`nb` tours depuis l'état résolu, choc contrôlé à chaque tour."""
    resolu = c15.resoudre(CONFIGURATIONS[pi], 1.0)
    p, segments = resolu.parametres, []
    if choc is not None:
        fp = varier(p.finances_publiques, **{choc.levier: choc.valeur(pi)})
        segments.append((0, assemblage.assembler(replace(p, finances_publiques=fp)), 0.0))
    if choc is None or choc.fin is not None and choc.fin < nb:
        segments.append((0 if choc is None else choc.fin, assemblage.assembler(p), 0.0))
    traj = ft.derouler(segments, resolu.etat, nb, observer)
    exiger_le_choc(pi, choc, traj)
    return traj


# --- Relevé -------------------------------------------------------------------------

# Nom dans le fichier : (série du relevé, libellé, lecture de l'écart). « part » : rapporté au PIB annuel d'avant.
SERIES = {
    "y": ("y", "y", "relatif"), "P": ("p", "P", "relatif"), "C_vol": ("C_vol", "C^vol", "relatif"),
    "I_vol": ("I_vol", "I^vol", "relatif"), "D_H": ("D_H", "D_H", "relatif"), "L": ("L", "L", "relatif"),
    "i_CB": ("i_CB", "i_CB", "absolu"), "r_hat": ("r_hat", "r̂*", "absolu"), "D_c": ("dette", "D_c/(12 PIB)", "absolu"),
    "B": ("B", "B", "part"), "M_G": ("M_G", "M^G", "part"), "M_G_etoile": ("M_G_etoile", "M^G*", "part"), "Em": ("Em", "Em", "part"),
    "G_plan": ("G_plan", "G^plan", "relatif"), "G_vise": ("G_vise", "G^visé", "relatif"), "PIB": ("PIB", "PIB", "relatif"),
    "PIB_12": (None, "PIB, 12 tours", "relatif"),
}
POSITIVES = ("y", "P", "G_vise", "PIB", "PIB_12")  # dénominateurs de la comparaison
JUGEES = ("y", "P", "C_vol", "I_vol", "D_H", "L", "i_CB", "r_hat", "D_c")  # CT-2
ESSAIS_CT2, ESSAIS_J1, ESSAI_CT9 = ("TR1", "TR2", "TR8 dépense", "TR8 barème"), ("TR1", "TR2", "TR3", "TR4"), "TR7"
SEUIL_CT2, SEUIL_J1, SEUIL_MIN_J1 = 1e-9, 1e-9, 1e-12
TOURS_CT9 = (81, 93, 240)
MOTIFS = {"E1": ("G_plan", "G_vise"), "E6": ("Tr", "Tr_lev"), "E13": ("perte_non_couverte", None)}


def tours_gardes(nb: int) -> list[int]:
    return [t for t in range(1, nb + 1) if t <= TOURS_CONTINUS or t % N == 0]


def premier_plafond(series) -> dict | None:
    """Premier tour où un plafond de caisse agit, et ses motifs, sur tous les tours."""
    for k in range(len(series["y"])):
        actifs = [motif for motif, (nom, du) in MOTIFS.items()
                  if (series[nom][k] < series[du][k] if du else series[nom][k] > 0)]
        if actifs:
            return {"tour": k + 1, "motif": ", ".join(actifs)}
    return None


def relever() -> dict[str, dict]:
    """Trajectoires de `ESSAIS`, sous la forme du fichier ; une trajectoire arrêtée est refusée."""
    rendu = {}
    for nom, essai in ESSAIS.items():
        traj = derouler(essai.pi, essai.choc, essai.nb)
        if traj.arret is not None:
            raise TrajectoireArretee(f"{nom} : {traj.refus}")
        s, tours = {cle: [float(x) for x in serie] for cle, serie in traj.series.items()}, tours_gardes(essai.nb)
        series = {cle: [s[source][t - 1] for t in tours] for cle, (source, _, _) in SERIES.items() if source}
        series["PIB_12"] = [math.fsum(s["PIB"][t - N:t]) for t in tours if t >= N]
        bas = min(s["i_CB"])
        rendu[nom] = {
            "pi_etoile": essai.pi, "levier": essai.choc.levier, "valeur": essai.choc.valeur(essai.pi), "fin": essai.choc.fin,
            "nb_tours": essai.nb,
            "reperes": {"premier_plafond": premier_plafond(s), "premier_B_negatif": ft.premier_tour(traj, "B", lambda x: x < 0),
                        "plus_bas_i_CB": bas, "tour_du_plus_bas_i_CB": s["i_CB"].index(bas) + 1},
            "tours": tours, "series": series}
    return rendu


# --- Fichier ------------------------------------------------------------------------


def _git(*commande: str) -> str:
    return subprocess.run(["git", "--no-optional-locks", *commande], cwd=RACINE, capture_output=True, text=True, check=True).stdout.strip()


def _systeme() -> str:
    try:
        image = platform.freedesktop_os_release()["PRETTY_NAME"]
    except (OSError, KeyError):
        image = "image non lue"
    return f"{image} ; {platform.platform()}"


def ecrire(dossier: Path) -> Path:
    """Relevé du moteur commité, relu au bit après écriture."""
    if modifie := _git("status", "--porcelain", "--", "src"):
        raise ReleveRefuse(f"src/ porte une modification non commitée : {modifie}")
    sha = _git("rev-parse", "--short=7", "HEAD")
    entete = {"forme": FORME, "commit": sha, "commit_src": _git("log", "-1", "--format=%h", "--abbrev=7", "--", "src"),
              "python": platform.python_version(), "systeme": _systeme()}
    document = {**entete, "trajectoires": relever()}
    controler_les_trajectoires(document["trajectoires"], "relevé")
    chemin = dossier / f"releve_titres_{sha}.json"
    chemin.write_text(en_texte(document), encoding="utf-8", newline="\n")
    if lire(chemin) != document:
        chemin.unlink()
        raise ReleveRefuse("relevé relu différent du relevé écrit")
    return chemin


def en_texte(document: dict) -> str:
    """JSON, une série par ligne ; `repr` des flottants, relu au bit ; un NaN ou un infini est refusé."""
    def rendre(x, marge: str) -> str:
        if not isinstance(x, dict):
            return json.dumps(x, ensure_ascii=False, allow_nan=False)
        dedans = marge + " "
        corps = ",\n".join(f"{dedans}{json.dumps(cle, ensure_ascii=False)}: {rendre(v, dedans)}" for cle, v in x.items())
        return "{\n" + corps + f"\n{marge}}}"
    return rendre(document, "") + "\n"


def _constante(nom: str):
    raise ReleveRefuse(f"valeur non finie : {nom}")


def lire(chemin: Path) -> dict:
    """Relevé contrôlé : mêmes trajectoires, chocs, tours et séries que l'outil, valeurs finies ; sinon `ReleveRefuse`."""
    try:
        document = json.loads(chemin.read_text(encoding="utf-8"), parse_constant=_constante)
    except ReleveRefuse:
        raise
    except (OSError, ValueError) as exc:
        raise ReleveRefuse(f"relevé illisible : {exc}") from exc
    try:
        _exiger(document["forme"] == FORME, f"forme {document['forme']!r}, {FORME} attendue")
        for cle in ("commit", "commit_src", "python", "systeme"):
            _exiger(type(document[cle]) is str, f"en-tête {cle}")
        trajectoires = document["trajectoires"]
    except (KeyError, TypeError) as exc:
        raise ReleveRefuse(f"relevé d'une autre forme : {type(exc).__name__} : {exc}") from exc
    controler_les_trajectoires(trajectoires, "relevé")
    return document


def _exiger(condition: bool, quoi: str) -> None:
    if not condition:
        raise ReleveRefuse(f"autre forme : {quoi}")


def controler_les_trajectoires(trajectoires: dict, origine: str) -> None:
    """Forme commune au relevé et aux séries du moteur présent ; `ReleveRefuse` nomme l'`origine` de la série refusée."""
    try:
        _controler_la_forme(trajectoires)
    except ReleveRefuse as exc:
        raise ReleveRefuse(f"{origine}, {exc}") from exc
    except (KeyError, TypeError, AttributeError) as exc:
        raise ReleveRefuse(f"{origine} d'une autre forme : {type(exc).__name__} : {exc}") from exc


def _controler_la_forme(trajectoires: dict) -> None:
    _exiger(list(trajectoires) == list(ESSAIS), f"trajectoires {list(trajectoires)}")
    for nom, essai in ESSAIS.items():
        t = trajectoires[nom]
        for cle, attendu in (("pi_etoile", essai.pi), ("levier", essai.choc.levier), ("fin", essai.choc.fin), ("nb_tours", essai.nb)):
            _exiger(t[cle] == attendu, f"{nom}, {cle} = {t[cle]!r}, {attendu!r} attendu")
        valeur = essai.choc.valeur(essai.pi)
        _exiger(math.isclose(t["valeur"], valeur, rel_tol=ft.TOL), f"{nom}, levier à {t['valeur']!r}, {valeur!r} attendu")
        tours = tours_gardes(essai.nb)
        _exiger(t["tours"] == tours, f"{nom}, tours gardés")
        _exiger(list(t["series"]) == list(SERIES), f"{nom}, séries {list(t['series'])}")
        for serie, valeurs in t["series"].items():
            attendus = sum(tour >= N for tour in tours) if serie == "PIB_12" else len(tours)
            _exiger(len(valeurs) == attendus, f"{nom}, {serie} : {len(valeurs)} valeurs, {attendus} attendues")
            _exiger(all(type(x) is float and math.isfinite(x) for x in valeurs), f"{nom}, {serie} : valeur non finie ou non flottante")
        for serie in POSITIVES:
            _exiger(min(t["series"][serie]) > 0, f"{nom}, {serie} : valeur négative ou nulle")
        r = t["reperes"]
        _exiger(type(r["plus_bas_i_CB"]) is float and math.isfinite(r["plus_bas_i_CB"]) and type(r["tour_du_plus_bas_i_CB"]) is int, f"{nom}, plus bas i_CB")
        _exiger(r["premier_B_negatif"] is None or type(r["premier_B_negatif"]) is int, f"{nom}, premier B négatif")
        plafond = r["premier_plafond"]
        _exiger(plafond is None or type(plafond["tour"]) is int and type(plafond["motif"]) is str, f"{nom}, premier plafond")


# --- Comparaison --------------------------------------------------------------------


def ecarts(avant: dict, apres: dict, serie: str) -> dict[int, float]:
    """Tour → écart en valeur absolue, selon la lecture de la série."""
    lecture = SERIES[serie][2]
    tours = [t for t in avant["tours"] if serie != "PIB_12" or t >= N]
    rendu = {}
    for tour, x, z, PIB in zip(tours, avant["series"][serie], apres["series"][serie],
                               avant["series"]["PIB"][len(avant["tours"]) - len(tours):], strict=True):
        denominateur = {"relatif": abs(x), "absolu": 1.0, "part": N * abs(PIB)}[lecture]
        rendu[tour] = abs(z - x) / denominateur if denominateur else 0.0 if z == x else math.inf
    return rendu


def pire(x: dict[int, float]) -> tuple[float, int]:
    """(plus grand écart, premier tour qui l'atteint)."""
    tour = max(x, key=lambda t: (x[t], -t))
    return x[tour], tour


@dataclass(frozen=True)
class Constat:
    critere: str
    essai: str
    grandeur: str
    valeur: float | None  # plus grand écart ; None si aucun tour n'est lu
    tour: int | None
    seuil: float
    premier: int | None  # premier tour au-delà du seuil
    fenetre: str

    @property
    def tenu(self) -> bool:
        return self.valeur is not None and self.valeur <= self.seuil


def _constat(critere: str, essai: str, grandeur: str, lus: dict[int, float], seuil: float, fenetre: str) -> Constat:
    if not lus:
        return Constat(critere, essai, grandeur, None, None, seuil, None, fenetre)
    return Constat(critere, essai, grandeur, *pire(lus), seuil, next((t for t, x in lus.items() if x > seuil), None), fenetre)


def plafond_commun(avant: dict, apres: dict) -> int | None:
    """Premier plafond de caisse, au plus tôt des deux moteurs."""
    return min((t["reperes"]["premier_plafond"]["tour"] for t in (avant, apres) if t["reperes"]["premier_plafond"]), default=None)


def _fenetre(tours: list[int]) -> str:
    return f"tours {tours[0]} à {tours[-1]}" if tours else "aucun tour"


def fenetre_raccourcie(nom: str, avant: dict, apres: dict) -> str | None:
    """Fenêtre de CT-2 plus courte que celle du relevé seul, parce qu'un plafond de caisse agit plus tôt dans le moteur présent."""
    lues, seules = ([t for t in avant["tours"] if fin is None or t < fin] for fin in (plafond_commun(avant, apres), plafond_commun(avant, avant)))
    if len(lues) == len(seules):
        return None
    return f"{nom}, {_fenetre(lues)} au lieu de {_fenetre(seules)}, plafond nouveau : {_repere(apres['reperes']['premier_plafond'])}"


def ct2(nom: str, avant: dict, apres: dict) -> list[Constat]:
    fin = plafond_commun(avant, apres)
    lus = [t for t in avant["tours"] if fin is None or t < fin]
    fenetre = _fenetre(lus)
    return [_constat("CT-2", nom, SERIES[serie][1], {t: x for t, x in ecarts(avant, apres, serie).items() if t in set(lus)}, SEUIL_CT2, fenetre)
            for serie in JUGEES]


def j1(nom: str, avant: dict, apres: dict) -> list[Constat]:
    """(dette − épargne) d'après contre B d'avant, puis min(dette ; épargne), en % du PIB des 12 derniers tours."""
    decalage = N - 1  # les tours 1 à 11 n'ont pas de somme sur 12 tours
    a, b, ecart, moindre = avant["series"], apres["series"], {}, {}
    for k, tour in enumerate(avant["tours"][decalage:]):
        q = k + decalage
        epargne, dette = max(0.0, b["M_G"][q] - b["M_G_etoile"][q]), b["B"][q]
        ecart[tour] = abs(100 * (dette - epargne) / b["PIB_12"][k] - 100 * a["B"][q] / a["PIB_12"][k])
        moindre[tour] = 100 * min(dette, epargne) / b["PIB_12"][k]
    fenetre = f"tours {N} à {avant['tours'][-1]}"
    return [_constat("J1", nom, "(dette − épargne) − B d'avant", ecart, SEUIL_J1, fenetre),
            _constat("J1", nom, "min(dette ; épargne)", moindre, SEUIL_MIN_J1, fenetre)]


def _au_tour(t: dict, serie: str, tour: int) -> float:
    return t["series"][serie][t["tours"].index(tour)]


def _sci(x: float | None) -> str:
    return "—" if x is None else f"{x:.2e}".replace(".", ",").replace("-", "−")


def _repere(x) -> str:
    return "aucun" if x is None else f"tour {x['tour']} ({x['motif']})" if isinstance(x, dict) else f"tour {x}"


def _reperes(trajectoires: dict) -> str:
    return _tableau(("trajectoire", "choc", "π* (%)", "tours", "premier plafond de caisse", "premier tour où B < 0", "plus bas i_CB (%)"), [
        (nom, ESSAIS[nom].libelle, _n(100 * t["pi_etoile"], 0), str(t["nb_tours"]), _repere(t["reperes"]["premier_plafond"]),
         _repere(t["reperes"]["premier_B_negatif"]),
         f"{_n(100 * t['reperes']['plus_bas_i_CB'], 2)} (tour {t['reperes']['tour_du_plus_bas_i_CB']})") for nom, t in trajectoires.items()])


def part_payee(t: dict) -> float | None:
    """G^plan/G^visé au tour 81 ; None si la trajectoire est plus courte."""
    tour = TOURS_CT9[0]
    return _au_tour(t, "G_plan", tour) / _au_tour(t, "G_vise", tour) if tour in t["tours"] else None


def _exigence_ct9(apres: dict) -> str:
    part = part_payee(apres)
    return "non lue" if part is None else "tenue" if part == 1 else "non tenue"


def _ct9(avant: dict, apres: dict) -> str:
    tours = [t for t in TOURS_CT9 if t in avant["tours"]]
    lignes = [(SERIES[serie][1], *(_n(100 * (_au_tour(apres, serie, t) / _au_tour(avant, serie, t) - 1), 4, True) for t in tours))
              for serie in ("y", "P")]
    corps = [_tableau(("écart, %", *(f"tour {t}" for t in tours)), lignes)] if tours else []
    if TOURS_CT9[0] in tours:
        a, b = part_payee(avant), part_payee(apres)
        corps.append(f"G^plan/G^visé au tour {TOURS_CT9[0]} : {_n(a, 4)} avant, {_n(b, 4)} après ; exigence de CT-9 (= 1) "
                     f"{_exigence_ct9(apres)}, sans effet sur le code de sortie.")
    return _section(f"CT-9, {ESSAI_CT9}", *corps)


def _croise(constats: list[tuple[str, str, str]]) -> str:
    """Tableau des séries (lignes) par trajectoire (colonnes) ; `constats` : (trajectoire, grandeur, texte)."""
    cases = {(nom, grandeur): texte for nom, grandeur, texte in constats}
    noms, grandeurs = (list(dict.fromkeys(cle[k] for cle in cases)) for k in (0, 1))
    return _tableau(("série", *noms), [(g, *(cases[nom, g] for nom in noms)) for g in grandeurs])


def _ecart(x: float | None, tour: int | None) -> str:
    return "non lu" if x is None else f"{_sci(x)} (tour {tour})" if x else "0"


def _verdict(c: Constat) -> str:
    return "tenu" if c.tenu else "non tenu" + (f", dès le tour {c.premier}" if c.premier else "")


def bilan(c2: list[Constat], cj: list[Constat], ct9: str, raccourcies: list[str]) -> str:
    """Ligne finale : chaque critère séparément, puis les fenêtres de CT-2 plus courtes qu'au relevé."""
    a, b = (all(c.tenu for c in constats) for constats in (c2, cj))
    tetes = ["CT-2 et J1 : tenus"] if a and b else [f"{nom} : {'tenu' if x else 'non tenu'}" for nom, x in (("CT-2", a), ("J1", b))]
    suite = f" CT-2 jugé sur une fenêtre plus courte qu'au relevé : {' ; '.join(raccourcies)}." if raccourcies else ""
    return f"**{' ; '.join((*tetes, f'CT-9 : {ct9}'))}.**{suite}"


def comparer(avant: dict, apres: dict) -> tuple[str, bool]:
    """(texte, CT-2 et J1 tenus) ; `avant`, `apres` : trajectoires sous la forme du fichier, contrôlée des deux côtés."""
    controler_les_trajectoires(avant, "relevé")
    controler_les_trajectoires(apres, "moteur présent")
    paires = {nom: (avant[nom], apres[nom]) for nom in ESSAIS}
    c2 = [c for nom in ESSAIS_CT2 if nom in paires for c in ct2(nom, *paires[nom])]
    cj = [c for nom in ESSAIS_J1 if nom in paires for c in j1(nom, *paires[nom])]
    conforme = all(c.tenu for c in c2 + cj)
    rendu = [
        _section("Repères, avant", _reperes(avant)), _section("Repères, après", _reperes(apres)),
        _section("Plus grand écart par série, tous tours gardés (sans verdict)",
                 "Écart absolu, par an ou sans dimension : " + ", ".join(x for _, x, lu in SERIES.values() if lu == "absolu")
                 + " ; en part du PIB annuel d'avant : " + ", ".join(x for _, x, lu in SERIES.values() if lu == "part") + " ; relatif sinon.",
                 _croise([(nom, SERIES[serie][1], _ecart(*pire(ecarts(*paire, serie)))) for nom, paire in paires.items() for serie in SERIES])),
        _section("CT-2, neutralité comptable", f"Seuil {_sci(SEUIL_CT2)} ; tours gardés antérieurs au premier plafond de caisse : "
                 + " ; ".join(dict.fromkeys(f"{c.essai}, {c.fenetre}" for c in c2)) + ".",
                 _croise([(c.essai, c.grandeur, f"{_ecart(c.valeur, c.tour)}, {_verdict(c)}") for c in c2])),
        _section("J1, dette et épargne de l'État", "En % du PIB des 12 derniers tours.", _tableau(
            ("trajectoire", "grandeur", "fenêtre", "plus grand écart", "seuil", "verdict"),
            [(c.essai, c.grandeur, c.fenetre, _ecart(c.valeur, c.tour), _sci(c.seuil), _verdict(c)) for c in cj]))]
    if ESSAI_CT9 in paires:
        rendu.append(_ct9(*paires[ESSAI_CT9]))
    raccourcies = [x for nom in ESSAIS_CT2 if nom in paires and (x := fenetre_raccourcie(nom, *paires[nom]))]
    fin = bilan(c2, cj, _exigence_ct9(apres[ESSAI_CT9]) if ESSAI_CT9 in paires else "non lue", raccourcies)
    return "\n\n".join((*rendu, fin)) + "\n", conforme


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                     epilog="codes : 0 CT-2 et J1 tenus ; 1 non tenus, ou trajectoire arrêtée ; 2 relevé, séries ou écriture refusés")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--ecrire", action="store_true", help="écrire outils/releve_titres_<sha>.json")
    action.add_argument("--comparer", type=Path, metavar="FICHIER", help="comparer le moteur à un relevé")
    args = parser.parse_args(argv)
    try:
        if args.ecrire:
            chemin = ecrire(RACINE / "outils")
            document = lire(chemin)
            sys.stdout.write("\n\n".join((
                f"# Relevé des titres écrit : {chemin.relative_to(RACINE).as_posix()} (#148)",
                "Dernier commit de `src/` : " + document["commit_src"] + f" ; Python {document['python']} ; {document['systeme']}.",
                _section("Repères", _reperes(document["trajectoires"])))) + "\n")
            return 0
        document = lire(args.comparer)
        texte, conforme = comparer(document["trajectoires"], relever())
    except ReleveRefuse as exc:
        print(f"refus : {exc}", file=sys.stderr)
        return 2
    except TrajectoireArretee as exc:
        print(f"écart, ou écriture refusée : trajectoire arrêtée, {exc}", file=sys.stderr)
        return 2 if args.ecrire else 1
    sys.stdout.write(f"# Moteur présent contre le relevé {document['commit']} (#148)\n\n{texte}")
    return 0 if conforme else 1


if __name__ == "__main__":
    raise SystemExit(main())

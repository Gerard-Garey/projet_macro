"""Rattrapage du niveau des prix après un choc, sur le socle complet (#236, rang 2 de la ligne 15 bis).

**Objet.** Remesure les sept valeurs publiées dans l'« Énoncé destiné au joueur, taux neutre retenu par
la règle » (`sec:banque_centrale-restitution`) : part de l'écart du niveau des prix à son point d'arrivée
rattrapée en 120 et 240 tours, pas d'annulation, dépassement et son pas après un choc sur le taux neutre
d'ouverture ; pas du pic et réduction 120 tours plus tard après un choc d'anticipation. Les scripts de la
mesure d'origine (30/11/2026, hors test) sont perdus : les définitions sont celles du critère de
`monnaie`, écrit avant l'essai et approuvé par le mainteneur le 01/12/2026 (#236), reconstruites depuis
le texte de la spécification.

**Essai du 01/12/2026** (première exécution) : discordance d'une valeur sous chacune des deux
conventions déclarées (part en 240 tours 76,4689 % contre 77 % publié sous la convention 1 ; pas
d'annulation 341 contre 342 sous la convention 2). Décision du mainteneur du 01/12/2026 : convention 1
retenue, « 77 % » republié « 76 % » (valeur mesurée arrondie au plus proche ; cause : script d'origine
perdu, convention non retrouvée), les six autres valeurs inchangées.

**Banc** (celui de la mesure publiée et de C11) : socle complet (blocs 2 à 9 réels, table T1,
ν_G = 1,15, n_a = 12), BC2 sous la forme en logarithme (bloc 8 réel), π* = 2 % (`PI_131`), état initial
résolu, entrées du tour sans levier, N = 720 pas (60 ans) ; trajectoires construites par
`_trajectoire_131` de `tests/invariants/test_socle_complet.py`, chargé par son chemin avec
`tests/invariants/socle_partiel.py` (précédent : `outils/empreintes_des_bancs.py`). Fragilité déclarée :
l'outil dépend d'un nom privé (préfixe `_`) d'un module de test. Trois trajectoires : C, contrôle apparié
(Δ = 0, δ = 0) ; R, δ = +0,005 par an sur r̂*_0 (`CHOC_R_HAT_C11`) ; A, Δ = +0,01 par an sur π^e_0.

**Paramètres lus dans la table** (`PARAMETRES_DE_REFERENCE.banque_centrale`), jamais écrits en dur :
λ_e est passé à `_trajectoire_131` ; a_π, a_I et r̄ sont ceux du sentier, dont l'égalité aux valeurs de
la table est un contrôle de validité (refus sinon : la republication après #163 reste mécanique).

**Grandeurs** (pas = indice t de P_t, à partir de 0) : L_t = ln(P_t^choc/P_t^C), t = −1, …, N − 1
(L_{−1} = 0 exactement, registre passé commun) ; g_t = L_t + δ/a_I, écart au point d'arrivée −δ/a_I
(C11). Deux conventions, déclarées avant l'essai :

- convention 1 (retenue) : g_ref = g_{−1} = δ/a_I ; part rattrapée en n tours 1 − g_{n−1}/g_ref ;
  pas d'annulation t_0 = min{t ≥ 0 : g_t ≤ 0} ;
- convention 2 (publiée sans verdict) : g_ref = g_0 ; part 1 − g_n/g_ref ; pas d'annulation publié
  t_0 − 1, dernier pas positif.

Dépassement : t_m = argmin g_t sur [t_0 ; N − 1], valeur −g_{t_m}/g_ref. Choc A (sans ambiguïté) :
t_p = argmax |L_t| sur [0 ; N − 1], réduction 1 − L_{t_p+120}/L_{t_p}.

**Précision publiée.** Pourcentage : |mesuré − publié| ≤ 0,5 × 10^(−d) point (+1e−12), d étant le nombre
de décimales publiées, règle de `comparer` d'`outils/etat_stationnaire.py` (arrondi au plus proche,
décision du 05/10/2026, point 2) : ±0,5 point pour un pourcentage publié en entier ; ±0,05 point pour
les deux valeurs publiées à une décimale, part rattrapée en 120 tours et réduction 120 tours après le
pic (décision du mainteneur du 01/12/2026 au rang 4 de #163 : à λ_e = 0,30, toutes deux s'arrondissaient
à « 41 % », et la liaison au texte exige une occurrence par grandeur). Indice de pas : égalité exacte.
Aucune autre tolérance.

**Contrôles de validité** (verdict « non concluant » si l'un échoue) : aucun `ArretNoyau` ni
`ArretMoteur` sur C, R et A ; paramètres du sentier égaux à ceux de la table ; L_{−1} = 0 exactement
(R et A) ; un franchissement existe, et il est unique au sens « aucun retour » : g_t ≤ 0 pour tout
t ∈ [t_0 ; t_m] (décision du mainteneur du 01/12/2026, à la place de « g_t > 0 pour t < t_0 »,
tautologique) ; t_m < N − 1 ; L_{t_p} > 0 et t_p + 120 ≤ N − 1.

**Commande** : `uv run python outils/rattrapage_du_niveau_des_prix.py [--strict]`. Sortie : en-tête
(tête Git, banc, paramètres effectifs), contrôles, une ligne par valeur publiée (convention 1, verdict),
puis les mêmes grandeurs sous la convention 2, sans verdict ; si le verdict est « non concluant », les seules
mesures de la convention 1, hors verdict. Codes de sortie sous `--strict` : 0
reproduit, 1 discordance, 2 non concluant ; sans `--strict`, toujours 0.

**Liaison au texte (P242, étendue par décision du mainteneur du 01/12/2026).** `VALEURS_PUBLIEES` porte
les valeurs en vigueur ; `tests/unitaires/test_rattrapage_du_niveau_des_prix.py` vérifie qu'elles
figurent hors de `\\barre{…}` dans le paragraphe de la spécification et qu'elles sont reproduites. Un
commit `docs:` qui les republie peut modifier ces seuls littéraux.
"""

from __future__ import annotations

import argparse
import importlib.util
import math
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
INVARIANTS = RACINE / "tests" / "invariants"

N = 720  # pas, soit 60 ans à n_a = 12
CHOC_PI_E0 = 0.01  # Δ sur π^e_0, fraction par an (+1 point)
TOURS_DE_RATTRAPAGE = (120, 240)
TOURS_APRES_LE_PIC = 120

SECTION = "sec:banque_centrale-restitution"
# (section, grandeur, valeur publiée, fonction de calcul dans l'unité publiée, catégorie) ; catégorie T :
# trajectoire du moteur depuis l'état initial résolu, à reproduire. L'unité de la grandeur (« % » ou
# « pas ») fixe la règle de comparaison (`comparer_valeur`).
VALEURS_PUBLIEES: tuple[tuple[str, str, str, object, str], ...] = (
    (SECTION, "choc R : part rattrapée en 120 tours, %", "50,0", lambda m: m.conv1.parts[120], "T"),
    (SECTION, "choc R : part rattrapée en 240 tours, %", "81", lambda m: m.conv1.parts[240], "T"),
    (SECTION, "choc R : pas d'annulation, pas", "354", lambda m: m.conv1.annulation, "T"),
    (SECTION, "choc R : dépassement, % de l'écart initial", "12", lambda m: m.conv1.depassement, "T"),
    (SECTION, "choc R : pas du dépassement, pas", "590", lambda m: m.pas_du_depassement, "T"),
    (SECTION, "choc A : pas du pic, pas", "43", lambda m: m.pic, "T"),
    (SECTION, "choc A : réduction 120 tours après le pic, %", "83,3", lambda m: m.reduction_apres_le_pic, "T"),
)


# --------------------------------------------------------------------------
# Chargement par chemin
# --------------------------------------------------------------------------


def _charger(nom: str, chemin: Path):
    """Module chargé par son chemin ; un module de même nom venu d'un autre chemin est refusé."""
    if nom in sys.modules:
        deja = Path(sys.modules[nom].__file__).resolve()
        if deja != chemin.resolve():
            raise ImportError(f"module {nom} déjà chargé depuis {deja}, non {chemin}")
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


def modules():
    """(socle partiel, module du socle complet), chargés par leur chemin sous `tests/invariants/`."""
    socle = _charger("socle_partiel", INVARIANTS / "socle_partiel.py")
    complet = _charger("rattrapage_socle_complet", INVARIANTS / "test_socle_complet.py")
    return socle, complet


# --------------------------------------------------------------------------
# Mesure
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Convention:
    """Grandeurs du choc R sous une convention : écart initial g_ref (log), parts rattrapées (%, par
    nombre de tours), pas d'annulation publié (indice t), dépassement (% de g_ref)."""

    g_ref: float
    parts: dict
    annulation: int
    depassement: float


@dataclass(frozen=True)
class Mesure:
    parametres: dict  # nom → valeur effective (fraction par an ou sans dimension)
    arrets: dict  # trajectoire → exception captée ou None
    ecarts_de_parametres: dict  # nom → (sentier, table), vide si égaux
    l_moins_un: dict  # trajectoire (R, A) → L_{−1}
    g: tuple  # g_t, t = −1, …, N − 1 (indice t + 1)
    l_a: tuple  # L_t du choc A, t = −1, …, N − 1 (indice t + 1)
    t_0: int | None  # premier t ≥ 0 tel que g_t ≤ 0
    pas_du_depassement: int | None  # t_m
    pic: int  # t_p
    reduction_apres_le_pic: float  # %
    conv1: Convention | None
    conv2: Convention | None


def _ecarts_log(essai, controle) -> tuple:
    """L_t = ln(P_t^essai/P_t^C), t = −1, …, N − 1 ; P_t à l'indice t + 13 de `prix`."""
    return tuple(math.log(a / b) for a, b in zip(essai.prix[12:], controle.prix[12:], strict=True))


def _convention(g: tuple, g_ref: float, decalage: int, t_0: int, t_m: int) -> Convention:
    """`decalage` : t_n = n − 1 + decalage ; pas d'annulation publié t_0 − decalage."""
    parts = {n: 100.0 * (1.0 - g[n - 1 + decalage + 1] / g_ref) for n in TOURS_DE_RATTRAPAGE}
    return Convention(g_ref, parts, t_0 - decalage, -100.0 * g[t_m + 1] / g_ref)


def mesurer() -> Mesure:
    """Trois trajectoires de N pas (C, R, A) et grandeurs du critère, sous les deux conventions."""
    socle, complet = modules()
    _valeur = socle._valeur_de_champ  # valeur brute d'un champ de table (taux typé ou `float`)
    table = socle.PARAMETRES_DE_REFERENCE.banque_centrale
    lambda_e = _valeur(table.lambda_e)
    sentier = socle.sentier(complet.PI_131, lambda_e=lambda_e)
    effective = socle.parametres_du_sentier(sentier).banque_centrale
    noms = ("a_pi", "a_I", "lambda_e", "r_bar")
    ecarts = {n: (_valeur(getattr(effective, n)), _valeur(getattr(table, n))) for n in noms
              if _valeur(getattr(effective, n)) != _valeur(getattr(table, n))}
    a_I = _valeur(table.a_I)
    delta = complet.CHOC_R_HAT_C11
    LOG = complet.LOG
    traj = {
        "C": complet._trajectoire_131(socle, LOG, lambda_e, 0.0, nb_pas=N),
        "R": complet._trajectoire_131(socle, LOG, lambda_e, 0.0, nb_pas=N, choc_r_hat=delta),
        "A": complet._trajectoire_131(socle, LOG, lambda_e, CHOC_PI_E0, nb_pas=N),
    }
    parametres = {"a_pi": _valeur(table.a_pi), "a_I": a_I, "lambda_e": lambda_e,
                  "r_bar": _valeur(table.r_bar), "pi_etoile": complet.PI_131, "nu_G": socle.NU_G,
                  "delta": delta, "Delta": CHOC_PI_E0, "N": N}
    arrets = {nom: t.arret for nom, t in traj.items()}
    if any(a is not None for a in arrets.values()):
        return Mesure(parametres, arrets, ecarts, {}, (), (), None, None, 0, math.nan, None, None)
    l_r = _ecarts_log(traj["R"], traj["C"])
    l_a = _ecarts_log(traj["A"], traj["C"])
    g = tuple(x + delta / a_I for x in l_r)
    t_0 = next((t for t in range(N) if g[t + 1] <= 0.0), None)
    t_m = None if t_0 is None else min(range(t_0, N), key=lambda t: g[t + 1])
    t_p = max(range(N), key=lambda t: abs(l_a[t + 1]))
    reduction = (100.0 * (1.0 - l_a[t_p + TOURS_APRES_LE_PIC + 1] / l_a[t_p + 1])
                 if t_p + TOURS_APRES_LE_PIC <= N - 1 else math.nan)
    conv1 = conv2 = None
    if t_0 is not None:
        conv1 = _convention(g, g[0], 0, t_0, t_m)
        conv2 = _convention(g, g[1], 1, t_0, t_m)
    return Mesure(parametres, arrets, ecarts, {"R": l_r[0], "A": l_a[0]}, g, l_a, t_0, t_m, t_p,
                  reduction, conv1, conv2)


def controles(m: Mesure) -> list[tuple[str, bool]]:
    """Contrôles de validité du critère (libellé, tenu)."""
    sortie = [("aucun ArretNoyau ni ArretMoteur sur C, R et A : "
               + (", ".join(f"{k} : {a!r}" for k, a in m.arrets.items() if a is not None) or "aucun"),
               all(a is None for a in m.arrets.values()))]
    sortie.append(("paramètres du sentier égaux à ceux de la table (a_π, a_I, λ_e, r̄) : "
                   + ("oui" if not m.ecarts_de_parametres else repr(m.ecarts_de_parametres)),
                   not m.ecarts_de_parametres))
    if sortie[0][1] is False:
        return sortie
    sortie.append((f"L_(−1) = 0 exactement : R {m.l_moins_un['R']!r}, A {m.l_moins_un['A']!r}",
                   m.l_moins_un["R"] == 0.0 and m.l_moins_un["A"] == 0.0))
    sortie.append((f"franchissement (choc R) : t_0 = {m.t_0}", m.t_0 is not None))
    if m.t_0 is None:
        return sortie
    t_0, t_m = m.t_0, m.pas_du_depassement
    sortie.append((f"franchissement unique (aucun retour) : g_t ≤ 0 pour tout t ∈ [t_0 ; t_m] = "
                   f"[{t_0} ; {t_m}]", all(x <= 0.0 for x in m.g[t_0 + 1:t_m + 2])))
    sortie.append((f"t_m intérieur : t_m = {t_m} < N − 1 = {N - 1}", t_m < N - 1))
    sortie.append((f"pic (choc A) : L_(t_p) = {m.l_a[m.pic + 1]:+.6e} > 0, t_p + 120 = "
                   f"{m.pic + TOURS_APRES_LE_PIC} ≤ N − 1",
                   m.l_a[m.pic + 1] > 0.0 and m.pic + TOURS_APRES_LE_PIC <= N - 1))
    return sortie


def comparer_valeur(grandeur: str, publie: str, mesure: float) -> tuple[float, float, bool]:
    """(écart, seuil, concordance) : pourcentage, |écart| ≤ 0,5 × 10^(−d) point + 1e−12, d décimales
    publiées (`comparer` d'`outils/etat_stationnaire.py` : 0,5 en entier, 0,05 à une décimale) ; indice
    de pas, égalité exacte."""
    if grandeur.endswith(", pas"):
        ecart = mesure - int(publie)
        return ecart, 0.0, ecart == 0
    socle, _ = modules()
    return socle.script().comparer(publie, mesure)


def table(m: Mesure) -> list[dict]:
    """Une ligne par valeur publiée : grandeur, publiée, mesurée (convention 1), écart, seuil, verdict."""
    lignes = []
    for section, grandeur, publie, fonction, categorie in VALEURS_PUBLIEES:
        mesure = fonction(m)
        ecart, seuil, ok = comparer_valeur(grandeur, publie, mesure)
        lignes.append({"section": section, "grandeur": grandeur, "publie": publie, "mesure": mesure,
                       "ecart": ecart, "seuil": seuil, "verdict": "égal" if ok else "écart",
                       "categorie": categorie})
    return lignes


def _format(grandeur: str, x) -> str:
    return f"{x:d}" if grandeur.endswith(", pas") else f"{x:.4f}"


def tete_git() -> str:
    try:
        return subprocess.run(["git", "-C", str(RACINE), "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as erreur:
        return f"indisponible ({erreur})"


def executer(m: Mesure, strict: bool) -> int:
    """Publie la mesure ; rend le code de sortie (0, 1 discordance, 2 non concluant sous `strict`)."""
    p = m.parametres
    print(f"Rattrapage du niveau des prix (#236) — tête {tete_git()}")
    print(f"Banc : socle complet, blocs 2 à 9 réels, BC2 en logarithme (bloc 8 réel), état initial résolu, "
          f"n_a = 12 ; a_π = {p['a_pi']:g}, a_I = {p['a_I']:g} par an, λ_e = {p['lambda_e']:g} par an, "
          f"r̄ = {p['r_bar']:g}, π* = {p['pi_etoile']:g}, ν_G = {p['nu_G']:g} ; δ = {p['delta']:+g} sur r̂*_0, "
          f"Δ = {p['Delta']:+g} sur π^e_0, N = {p['N']} pas")
    print("Contrôles de validité :")
    ctrl = controles(m)
    for libelle, tenu in ctrl:
        print(f"  [{'tenu' if tenu else 'NON TENU'}] {libelle}")
    if not all(tenu for _, tenu in ctrl):
        if m.conv1 is not None:
            print("Mesures (convention 1), hors verdict :")
            for li in table(m):
                print(f"  {li['grandeur']} : publiée {li['publie']} ; mesurée {_format(li['grandeur'], li['mesure'])}")
        print("Verdict : non concluant")
        return 2 if strict else 0
    print("Valeurs publiées (convention 1, retenue) :")
    lignes = table(m)
    for li in lignes:
        g = li["grandeur"]
        print(f"  {g} : publiée {li['publie']} ; mesurée {_format(g, li['mesure'])} ; écart "
              f"{li['ecart']:+.4f} ; seuil {li['seuil']:.4g} ; {li['verdict']}")
    c2 = m.conv2
    print(f"Convention 2 (g_ref = g_0 = {c2.g_ref:.6e}, sans verdict) : part en 120 tours "
          f"{c2.parts[120]:.4f} % ; en 240 tours {c2.parts[240]:.4f} % ; dernier pas positif "
          f"{c2.annulation} ; dépassement {c2.depassement:.4f} % (pas {m.pas_du_depassement}) ; "
          f"pic {m.pic} ; réduction {m.reduction_apres_le_pic:.4f} %")
    discordances = [li for li in lignes if li["verdict"] != "égal"]
    print("Verdict : " + ("reproduit" if not discordances
                          else f"discordance ({len(discordances)} valeur(s) sur {len(lignes)})"))
    return 1 if (discordances and strict) else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--strict", action="store_true",
                        help="code 1 en cas de discordance, 2 si le verdict est « non concluant »")
    args = parser.parse_args(argv)
    try:
        mesure = mesurer()
    except Exception as exc:  # refus du moteur, import, etc. : non concluant, jamais « discordance »
        print(f"Verdict : non concluant (mesure interrompue : {type(exc).__name__} : {exc})")
        return 2 if args.strict else 0
    return executer(mesure, args.strict)


if __name__ == "__main__":
    sys.exit(main())

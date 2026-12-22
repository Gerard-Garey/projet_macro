"""Forme arithmétique historique (A) de BC2 sur le socle complet (#131, point 2 ; #288).

**Objet.** Remesure la forme (A) du taux neutre, r̂*_{t+1} = r̂*_t + (a_I/n_a)(π_{t−1} − π*_t) : terme de
Jensen J_H, arrivée du taux neutre et du niveau des prix, réserve R4 de `monnaie`. Le moteur n'exécute plus
(A) depuis P415 (`c80306f`) ; la forme en vigueur (L), en logarithme, reste jugée par la batterie
(`uv run pytest -q -s tests/invariants/test_socle_complet.py -k 131`). Constat sans verdict du modèle ;
protocole de `monnaie` écrit avant l'essai (feuille de route, historique, partie J, `17c26c2`).

**Banc** : socle complet (blocs 2 à 9 réels, ν_G = 1,15, n_a = 12), π* = 2 %, λ_e ∈ {0,1 ; 0,2 ; 0,4}, état
initial résolu, H = 14 228 pas ; par λ_e, un contrôle apparié et deux essais, Δ = ± 0,01 par an sur π^e_0. (A) est
composée depuis la tête par `bloc_8_compose(taux_neutre_suivant_arithmetique)` : ni `git show`, ni commit
ancien, ni résultat enregistré ; seule la ligne « tête », hors de la sortie hachée, interroge Git. Banc,
contrôles et textes publiés sont les fonctions de `tests/invariants/test_socle_complet.py`, chargé par son
chemin avec `tests/invariants/socle_partiel.py` (précédent : `outils/rattrapage_du_niveau_des_prix.py`), sans
recopie. Fragilité déclarée : l'outil dépend de noms privés (préfixe `_`) d'un module de test.

**Contrôles de validité** (protocole de #131, seuils du module de test) : K1, aucun arrêt du noyau ni refus du
moteur ; K2, `bloc_8_compose` reproduit au bit le bloc 8 réel quand il reçoit sa fonction : (A) ne diffère du
moteur que par BC2 ; K3, identité télescopique, terme de Jensen compris ; K4, arrivée atteinte entre H′ et H.
Si K1 échoue, K3, K4 et la mesure ne sont pas calculés.

**Commande** : `uv run python outils/forme_arithmetique_131.py [--court] [--strict]`. `--court` : essai de la
chaîne sur 240 pas (H′ = 180), sans aucun verdict ; K4 y est publié sans être jugé,
classification et arrivée y sont sans portée. Codes de sortie sous
`--strict` : 0 si les contrôles jugés sont tenus, 2 (« non concluant ») sinon ou si la mesure est interrompue ;
sans `--strict`, 0. Aucun code 1 : il n'y a pas de verdict du modèle.

**Sortie** : la dernière ligne porte l'empreinte SHA-256 des lignes précédentes (UTF-8, fin de ligne « \\n ») ;
`--strict` ne figure pas dans la ligne « Commande » et ne change pas l'empreinte. Tête Git et durée vont sur la
sortie d'erreur. Des lignes portent des résidus d'arrondi (1e−12 à 1e−17), qui peuvent dépendre de la
bibliothèque mathématique : empreinte à comparer sur une même machine seulement.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import subprocess
import sys
import time
import traceback
from dataclasses import dataclass
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
INVARIANTS = RACINE / "tests" / "invariants"

H_COURT = 240  # pas, `--court`
H_PRIME_COURT = 180  # horizon de K4, `--court`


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
    complet = _charger("forme_arithmetique_socle_complet", INVARIANTS / "test_socle_complet.py")
    return socle, complet


# --------------------------------------------------------------------------
# Mesure
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Mesure:
    court: bool
    fin: int  # H, pas
    fin_prime: int  # H′, pas
    nb_pas_k2: int
    ecart_k2: int | None  # premier pas où la copie du bloc 8 s'écarte du bloc réel
    trajectoires: dict  # (forme, λ_e, Δ) → `Trajectoire131`


def mesurer(court: bool = False) -> Mesure:
    """Neuf trajectoires sous (A) et contrôle K2."""
    socle, complet = modules()
    if court:
        fin, fin_prime, nb_pas_k2 = H_COURT, H_PRIME_COURT, H_COURT
    else:
        fin, fin_prime, nb_pas_k2 = complet.H_131, complet.H_PRIME_131, complet.NB_PAS_K2
    return Mesure(court, fin, fin_prime, nb_pas_k2, complet._premier_ecart_k2(socle, nb_pas_k2),
                  complet._trajectoires_131(socle, complet.ARITHMETIQUE, fin))


# --------------------------------------------------------------------------
# Publication
# --------------------------------------------------------------------------


def _parametres_effectifs() -> list[str]:
    """Une ligne par λ_e : paramètres de la banque centrale lus dans les tables du banc."""
    socle, complet = modules()
    lignes = []
    for lam in complet.LAMBDAS_131:
        bc = socle.parametres_du_sentier(
            socle.sentier(complet.PI_131, lambda_e=lam)).banque_centrale
        a_pi, a_I, lambda_e, r_bar = (socle._valeur_de_champ(getattr(bc, nom))
                                      for nom in ("a_pi", "a_I", "lambda_e", "r_bar"))
        lignes.append(f"  λ_e = {lambda_e:g} par an, a_π = {a_pi:g}, a_I = {a_I:g} par an, "
                      f"r̄ = {r_bar:g}, ν_G = {socle.NU_G:g}, π* = {complet.PI_131:g}")
    return lignes


def publier(m: Mesure) -> tuple[list[str], bool]:
    """Lignes publiées (la dernière : SHA-256 des précédentes) ; vrai si les contrôles jugés sont
    tenus."""
    socle, complet = modules()
    sortie = ["Commande : uv run python outils/forme_arithmetique_131.py"
              + (" --court" if m.court else ""),
              "Forme arithmétique (A) de BC2 (#131, point 2) : forme historique, non exécutée par le "
              "moteur depuis P415 (`c80306f`)",
              f"Banc : {complet.ETIQUETTE} ; bloc 8 composé sous (A) ; H = {m.fin} pas, "
              f"H′ = {m.fin_prime} pas ; paramètres effectifs :",
              *_parametres_effectifs()]
    if m.court:
        sortie.append("mode court : essai de la chaîne, aucun verdict")

    def ajouter(titre, lignes):
        sortie.append(titre)
        sortie.extend(f"  {ligne}" for ligne in lignes)

    echecs = []
    arrets = complet._arrets_131(m.trajectoires)
    if arrets:
        echecs.append("K1")
        ajouter(*complet._publication_des_arrets_131(arrets))
    else:
        sortie.append(f"#131, K1 : aucun arrêt ni refus sur les {len(m.trajectoires)} trajectoires")
    if m.ecart_k2 is not None:
        echecs.append("K2")
    sortie.append(f"#131, K2 : copie du bloc 8 comparée au bit au bloc réel sur {m.nb_pas_k2} pas : "
                  + ("identique" if m.ecart_k2 is None else f"premier écart au pas {m.ecart_k2}"))
    if arrets:
        sortie.append("K3, K4 et mesure non calculés (K1)")
    else:
        titre, lignes, residus = complet._k3_131(m.trajectoires, m.fin)
        ajouter(titre, lignes)
        if not complet._k3_tenu(residus):
            echecs.append("K3")
        titre, lignes, ecarts = complet._k4_131(m.trajectoires, m.fin, m.fin_prime)
        ajouter(titre, lignes)
        if m.court:
            sortie.append("K4 non jugé (mode court)")
        elif not complet._k4_tenu(ecarts):
            echecs.append("K4")
        if m.court:
            sortie.append(f"classification et arrivée ci-dessous sans portée à H = {m.fin} pas (mode court)")
        ajouter(*complet._publication_131(m.trajectoires, socle, complet.ARITHMETIQUE, m.fin))
    if echecs:
        sortie.append("Validité de la mesure : non concluant : " + ", ".join(echecs))
    else:
        sortie.append("Validité de la mesure : "
                      + ("K1 à K3 tenus, aucun verdict (mode court)" if m.court
                         else "concluant (K1 à K4 tenus)"))
    corps = "".join(ligne + "\n" for ligne in sortie)
    sortie.append(f"SHA-256 de la sortie (lignes précédentes) : "
                  f"{hashlib.sha256(corps.encode('utf-8')).hexdigest()}")
    return sortie, not echecs


def tete_git() -> str:
    try:
        return subprocess.run(["git", "-C", str(RACINE), "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as erreur:
        return f"indisponible ({erreur})"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--court", action="store_true",
                        help="essai de la chaîne sur 240 pas, aucun verdict")
    parser.add_argument("--strict", action="store_true", help="code 2 si non concluant")
    args = parser.parse_args(argv)
    debut = time.perf_counter()
    try:
        lignes, tenu = publier(mesurer(args.court))
    except Exception as exc:  # refus du moteur, import, etc. : non concluant
        traceback.print_exc()
        print("Validité de la mesure : non concluant (mesure interrompue : "
              f"{type(exc).__name__} : {exc})")
        return 2 if args.strict else 0
    for ligne in lignes:
        print(ligne)
    print(f"(tête {tete_git()} ; durée : {time.perf_counter() - debut:.1f} s ; hors de la sortie "
          "hachée)", file=sys.stderr)
    return 2 if args.strict and not tenu else 0


if __name__ == "__main__":
    sys.exit(main())

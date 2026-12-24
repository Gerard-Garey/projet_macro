"""Relevé des coûts C et CT dans des journaux du job « Tests » de la CI (#105, #292).

**Objet.** C est le coût du noyau seul, CT celui du socle complet (critère
G1). L'issue #105 demande de relever C sur N exécutions au même commit
et de publier le minimum, la médiane et le maximum, avec l'image de
l'exécuteur (ADR 0003, point 4 : marge mesurée avant d'être fixée). Ce
script fait le relevé (CLAUDE.md, principe 7 des workflows : un contrôle
mécanique est un script). L'issue #292 y ajoute CT, relevé de la même façon.

**Entrées.** Un ou plusieurs chemins : un fichier est lu tel quel ; un
répertoire fournit ses fichiers `*.txt` (journaux bruts téléchargés de
GitHub Actions, un par job). Les horodatages en tête de ligne
(`2026-10-15T05:54:23.3663214Z `) sont retirés avant l'analyse.

**Extraction, par journal :**

- `run` : identifiant d'exécution lu dans le nom de fichier
  (`run_<run_id>_job_<job_id>.txt`), sinon absent ;
- `commit` : SHA imprimé par l'étape de checkout, ligne qui suit
  `git log -1 --format=%H` ; à défaut, ligne `fetch … +<sha>:refs/…` ; à
  défaut, la valeur de `--commit`. Pour une exécution déclenchée par
  `pull_request`, ce commit est le commit de fusion (`refs/pull/<N>/merge`)
  que l'étape de checkout extrait, non la tête de la branche ; `--commit`
  désigne alors ce commit de fusion ;
- `image` : ligne `ImageOS=<os> ImageVersion=<version>` de l'étape « Image de
  l'exécuteur » (publiée `<os> <version>`) ;
- `processeur` : ligne `Model name: <modèle>` de `lscpu`, même étape (#110) ;
  un journal sans modèle (antérieur à cette commande, par exemple) est publié
  « non journalisé », de même qu'une ligne en retrait, qui n'est pas lue.
  L'étape n'est pas vérifiée : sans sortie de `lscpu`, une ligne de même forme
  écrite ailleurs en tête de ligne serait lue ;
- `date` : premier horodatage du journal (début du job, UTC, à la seconde) ;
  absente si le journal n'est pas horodaté ;
- `C` et ses répétitions : ligne
  `C = <x> ms par pas (répétitions : <r1>, …)` publiée par
  `tests/invariants/test_budget.py::test_cout_du_noyau_seul` (ms par pas
  mensuel, pour un pays ; moyenne sur 720 pas, meilleure de 5 répétitions) ;
- `CT` et ses répétitions : ligne
  `<x> ms par pas mensuel (répétitions : <r1>, …) ; …` publiée par
  `tests/invariants/test_budget.py::test_budget_par_pays_semaine` (même unité,
  même fenêtre, même statistique ; construction de l'état initial comprise),
  et avant #292 par `test_total_du_socle_complet`.

**Refus** (code de sortie 2, message sur la sortie d'erreur) : aucun journal ;
un journal sans C, sans CT, sans image, ou avec plusieurs lignes C, CT, image
ou modèle de processeur (un journal antérieur à la publication de CT est donc
refusé) ; C ou CT donné avec un nombre de répétitions autre que 5, ou différent
de leur minimum ; un journal sans
commit lisible quand `--commit` n'est pas donné ; des journaux à commits différents, ou un
commit lu qui ne commence pas par `--commit` ; deux journaux au même run ; un
même fichier donné deux fois (chemins comparés après `Path.resolve()`).

**Sortie.** Un tableau par exécution (triées par run, les journaux sans run en
dernier, par chemin), puis, pour C et pour CT, le minimum, la médiane, le
maximum et le rapport max / min, sur l'ensemble, par image et par processeur
(images et processeurs en ordre lexicographique ; « non journalisé » est une classe à
part, en dernier). La médiane d'une classe de processeur n'est publiée qu'à
partir de trois exécutions (« — » en texte, `null` en JSON) ; son effectif
l'est toujours. Vient ensuite max CT × 1,60 en regard du budget de 52/12 ms par
pas (critère G1 ; le script ne rend pas le verdict). Le commit affiché est le
commit lu dans les journaux, complet ; `--commit` n'est affiché que si aucun journal ne porte de commit.
`--json` remplace le texte par le même contenu en JSON : statistiques de C à la
racine, celles de CT sous `socle_complet`.

Bibliothèque standard seulement ; n'importe ni `src/` ni `archive/`.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

HORODATAGE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z ?")
# Le journal téléchargé commence par une marque d'ordre des octets (U+FEFF).
DATE_JOURNAL = re.compile(r"^\ufeff?(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.\d+)?Z", re.MULTILINE)
NOM_RUN = re.compile(r"run_(\d+)")
LIGNE_IMAGE = re.compile(r"^ImageOS=(\S+) ImageVersion=(\S+)$")
LIGNE_PROCESSEUR = re.compile(r"^Model name:(.*)$")
NON_JOURNALISE = "non journalisé"
EFFECTIF_MINIMAL_MEDIANE = 3  # exécutions par classe de processeur (#110)
LIGNE_C = re.compile(
    r"^\s*C = (\d+(?:\.\d+)?) ms par pas \(répétitions : (\d+(?:\.\d+)?(?:, \d+(?:\.\d+)?)*)\)\s*$"
)
# Coût du socle complet : même forme, unité « par pas mensuel », suivie d'autres mesures.
LIGNE_CT = re.compile(
    r"^\s*(\d+(?:\.\d+)?) ms par pas mensuel "
    r"\(répétitions : (\d+(?:\.\d+)?(?:, \d+(?:\.\d+)?)*)\)(?: ;.*)?\s*$"
)
NB_REPETITIONS = 5  # répétitions par exécution, pour C (#105) comme pour CT (critère G1)
# Critère G1 : marge m_CT = 0,60 (P639) et budget de 1 ms par pays-semaine, 52/12 semaines par pas.
MARGE_CT = 0.60
BUDGET_CT_MS_PAR_PAS = 52 / 12
COMMANDE_SHA = "git log -1 --format=%H"
LIGNE_SHA = re.compile(r"^([0-9a-f]{40})$")
FETCH_SHA = re.compile(r"\sfetch\s.*\+([0-9a-f]{40}):refs/")
COMMIT_DECLARE = re.compile(r"^[0-9a-f]{7,40}$")


class JournalRefuse(ValueError):
    """Journal ou ensemble de journaux inexploitable ; le message dit pourquoi."""


@dataclass(frozen=True)
class Releve:
    """Relevé d'un journal. `run` vaut None si le nom de fichier ne le porte pas."""

    chemin: str
    run: int | None
    commit: str
    commit_source: str  # "journal" ou "--commit"
    image: str
    processeur: str  # modèle lu, ou NON_JOURNALISE
    date: str | None  # début du job, UTC (ISO 8601) ; None sans horodatage
    c_ms: float
    repetitions_ms: tuple[float, ...]
    ct_ms: float
    ct_repetitions_ms: tuple[float, ...]


def lignes_sans_horodatage(texte: str) -> list[str]:
    return [HORODATAGE.sub("", ligne.rstrip("\r")) for ligne in texte.split("\n")]


def commit_du_journal(lignes: list[str]) -> str | None:
    """SHA du checkout : ligne après `git log -1 --format=%H`, sinon ligne de fetch."""
    for i, ligne in enumerate(lignes):
        if ligne.rstrip().endswith(COMMANDE_SHA) and i + 1 < len(lignes):
            trouve = LIGNE_SHA.match(lignes[i + 1].strip())
            if trouve:
                return trouve.group(1)
    for ligne in lignes:
        trouve = FETCH_SHA.search(ligne)
        if trouve:
            return trouve.group(1)
    return None


def lire_cout(
    chemin: Path, lignes: list[str], motif: re.Pattern, nom: str, forme: str
) -> tuple[float, tuple[float, ...]]:
    """Coût `nom` et ses répétitions, sur l'unique ligne qui suit `motif` ; refuse sinon."""
    trouvees = [m for m in (motif.match(l) for l in lignes) if m]
    if not trouvees:
        raise JournalRefuse(f"{chemin} : aucune ligne « {forme} »")
    if len(trouvees) > 1:
        raise JournalRefuse(f"{chemin} : {len(trouvees)} lignes {nom}, relevé ambigu")
    texte_cout, texte_repetitions = trouvees[0].groups()
    cout = float(texte_cout)
    repetitions = tuple(float(r) for r in texte_repetitions.split(", "))
    if len(repetitions) != NB_REPETITIONS:
        raise JournalRefuse(
            f"{chemin} : {nom} donné avec {len(repetitions)} répétitions au lieu de {NB_REPETITIONS}"
        )
    if cout != min(repetitions):
        raise JournalRefuse(
            f"{chemin} : {nom} = {texte_cout} n'est pas le minimum des répétitions ({texte_repetitions})"
        )
    return cout, repetitions


def lire_journal(chemin: Path, commit_declare: str | None = None) -> Releve:
    """Extrait le relevé d'un journal ; lève JournalRefuse s'il est incomplet."""
    contenu = chemin.read_text(encoding="utf-8", errors="replace")
    lignes = lignes_sans_horodatage(contenu)

    images = [m for m in (LIGNE_IMAGE.match(l) for l in lignes) if m]
    if not images:
        raise JournalRefuse(f"{chemin} : aucune ligne « ImageOS=… ImageVersion=… »")
    if len(images) > 1:
        raise JournalRefuse(f"{chemin} : plusieurs images ({len(images)} lignes d'image), relevé ambigu")

    modeles = [m.group(1).strip() for m in (LIGNE_PROCESSEUR.match(l) for l in lignes) if m]
    if len(modeles) > 1:
        raise JournalRefuse(
            f"{chemin} : plusieurs modèles de processeur ({len(modeles)} lignes « Model name: »), relevé ambigu"
        )

    c_ms, repetitions = lire_cout(
        chemin, lignes, LIGNE_C, "C", "C = … ms par pas (répétitions : …)"
    )
    ct_ms, ct_repetitions = lire_cout(
        chemin, lignes, LIGNE_CT, "CT", "… ms par pas mensuel (répétitions : …)"
    )

    commit = commit_du_journal(lignes)
    source = "journal"
    if commit is None:
        if commit_declare is None:
            raise JournalRefuse(f"{chemin} : aucun commit lisible ; le déclarer par --commit")
        commit, source = commit_declare, "--commit"
    elif commit_declare is not None and not commit.startswith(commit_declare):
        raise JournalRefuse(f"{chemin} : commit {commit} différent du commit déclaré {commit_declare}")

    trouve = NOM_RUN.search(chemin.name)
    horodatage = DATE_JOURNAL.search(contenu)
    return Releve(
        chemin=str(chemin),
        run=int(trouve.group(1)) if trouve else None,
        commit=commit,
        commit_source=source,
        image=" ".join(images[0].groups()),
        processeur=(modeles[0] if modeles else "") or NON_JOURNALISE,
        date=horodatage.group(1) + "Z" if horodatage else None,
        c_ms=c_ms,
        repetitions_ms=repetitions,
        ct_ms=ct_ms,
        ct_repetitions_ms=ct_repetitions,
    )


def fichiers_des_chemins(chemins: list[Path]) -> list[Path]:
    """Journaux désignés par les chemins ; refuse un même fichier atteint deux fois."""
    fichiers: list[Path] = []
    for chemin in chemins:
        if chemin.is_dir():
            fichiers.extend(sorted(p for p in chemin.glob("*.txt") if p.is_file()))
        elif chemin.is_file():
            fichiers.append(chemin)
        else:
            raise JournalRefuse(f"{chemin} : ni fichier ni répertoire")
    if not fichiers:
        raise JournalRefuse("aucun journal")
    vus: dict[Path, Path] = {}
    for fichier in fichiers:
        absolu = fichier.resolve()
        if absolu in vus:
            raise JournalRefuse(f"{fichier} : même journal que {vus[absolu]}, donné deux fois")
        vus[absolu] = fichier
    return fichiers


def cle_canonique(releve: Releve) -> tuple:
    """Tri par run croissant ; journaux sans run en dernier, par chemin."""
    return (releve.run is None, releve.run or 0, releve.chemin)


def relever(chemins: list[Path], commit_declare: str | None = None) -> list[Releve]:
    """Relevés triés en ordre canonique ; refuse un ensemble incohérent."""
    if commit_declare is not None:
        commit_declare = commit_declare.lower()
        if not COMMIT_DECLARE.match(commit_declare):
            raise JournalRefuse(f"--commit {commit_declare} : 7 à 40 chiffres hexadécimaux attendus")
    releves = sorted(
        (lire_journal(f, commit_declare) for f in fichiers_des_chemins(chemins)), key=cle_canonique
    )
    commits = sorted({r.commit for r in releves if r.commit_source == "journal"})
    if len(commits) > 1:
        raise JournalRefuse("journaux à commits différents : " + ", ".join(commits))
    runs = [r.run for r in releves if r.run is not None]
    if len(runs) != len(set(runs)):
        raise JournalRefuse("plusieurs journaux pour un même run")
    return releves


def statistiques(valeurs: list[float]) -> dict:
    """Minimum, médiane, maximum et rapport max / min d'une série de coûts (ms par pas)."""
    mini, maxi = min(valeurs), max(valeurs)
    return {
        "n": len(valeurs),
        "minimum_ms": mini,
        "mediane_ms": statistics.median(valeurs),
        "maximum_ms": maxi,
        "rapport_max_min": maxi / mini if mini > 0 else None,
    }


def statistiques_processeur(valeurs: list[float]) -> dict:
    """Statistiques d'une classe de processeur ; médiane None sous l'effectif minimal."""
    resultat = statistiques(valeurs)
    if len(valeurs) < EFFECTIF_MINIMAL_MEDIANE:
        resultat["mediane_ms"] = None
    return resultat


def statistiques_par_population(releves: list[Releve], champ: str) -> dict:
    """Statistiques du coût `champ` (`c_ms` ou `ct_ms`) : ensemble, par image, par processeur."""
    images = sorted({r.image for r in releves})
    processeurs = sorted({r.processeur for r in releves}, key=lambda p: (p == NON_JOURNALISE, p))
    return {
        "ensemble": statistiques([getattr(r, champ) for r in releves]),
        "par_image": {
            i: statistiques([getattr(r, champ) for r in releves if r.image == i]) for i in images
        },
        "par_processeur": {
            p: statistiques_processeur([getattr(r, champ) for r in releves if r.processeur == p])
            for p in processeurs
        },
    }


def synthese(releves: list[Releve]) -> dict:
    # Un commit lu commence par --commit (vérifié par relever) : le lu, complet,
    # tient lieu du préfixe déclaré.
    lus = {r.commit for r in releves if r.commit_source == "journal"}
    commits = sorted(lus or {r.commit for r in releves})
    socle = statistiques_par_population(releves, "ct_ms")
    return {
        "grandeur": (
            "C, coût du noyau seul (test_cout_du_noyau_seul) ; unité : ms par pas mensuel, "
            "pour un pays ; fenêtre : 720 pas ; statistique par exécution : moyenne, "
            "meilleure de 5 répétitions"
        ),
        "commit": commits[0] if len(commits) == 1 else commits,
        "executions": [asdict(r) for r in releves],
        **statistiques_par_population(releves, "c_ms"),
        "socle_complet": {
            "grandeur": (
                "CT, coût du socle complet sous l'observateur nul, construction de l'état initial "
                "comprise (test_budget_par_pays_semaine) ; unité : ms par pas mensuel, pour un "
                "pays ; fenêtre : 720 pas ; statistique par exécution : moyenne, meilleure de 5 "
                "répétitions"
            ),
            **socle,
            "marge": MARGE_CT,
            "maximum_avec_marge_ms": socle["ensemble"]["maximum_ms"] * (1 + MARGE_CT),
            "budget_ms": BUDGET_CT_MS_PAR_PAS,
        },
    }


def format_rapport(rapport: float | None) -> str:
    return "—" if rapport is None else f"{rapport:.2f}"


def format_ms(valeur: float | None) -> str:
    return "—" if valeur is None else f"{valeur:.4f}"


def tableau_des_populations(resultat: dict) -> list[str]:
    """Une ligne par population : ensemble, images, processeurs."""
    sortie = ["| Population | N | Minimum | Médiane | Maximum | Max / min |", "|---|---|---|---|---|---|"]
    lignes = [("ensemble", resultat["ensemble"])] + [
        (f"image {i}", s) for i, s in resultat["par_image"].items()
    ] + [
        (f"processeur {p}", s) for p, s in resultat["par_processeur"].items()
    ]
    for nom, s in lignes:
        sortie.append(
            f"| {nom} | {s['n']} | {s['minimum_ms']:.4f} | {format_ms(s['mediane_ms'])} "
            f"| {s['maximum_ms']:.4f} | {format_rapport(s['rapport_max_min'])} |"
        )
    return sortie


def texte(resultat: dict) -> str:
    socle = resultat["socle_complet"]
    sortie = [
        f"Grandeur : {resultat['grandeur']}",
        f"Grandeur : {socle['grandeur']}",
        f"Commit : {resultat['commit']}",
        "",
        "| Run | Date (UTC) | Commit | Image | Processeur | C (ms par pas) | Répétitions de C "
        "| CT (ms par pas) | Répétitions de CT |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in resultat["executions"]:
        run = "—" if r["run"] is None else str(r["run"])
        commit = r["commit"][:7] + (" (--commit)" if r["commit_source"] == "--commit" else "")
        reps = ", ".join(f"{x:.4f}" for x in r["repetitions_ms"])
        ct_reps = ", ".join(f"{x:.4f}" for x in r["ct_repetitions_ms"])
        sortie.append(
            f"| {run} | {r['date'] or '—'} | {commit} | {r['image']} | {r['processeur']} "
            f"| {r['c_ms']:.4f} | {reps} | {r['ct_ms']:.4f} | {ct_reps} |"
        )
    sortie += ["", "Noyau seul, C (ms par pas) :", "", *tableau_des_populations(resultat)]
    sortie += ["", "Socle complet, CT (ms par pas) :", "", *tableau_des_populations(socle)]
    sortie += [
        "",
        f"max CT × {1 + socle['marge']:.2f} = {socle['maximum_avec_marge_ms']:.4f} ms par pas, "
        f"en regard de 52/12 = {socle['budget_ms']:.4f} ms (critère G1)",
    ]
    return "\n".join(sortie)


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    analyseur.add_argument("chemins", nargs="+", type=Path, help="journaux ou répertoires de journaux (*.txt)")
    analyseur.add_argument(
        "--commit",
        help="commit attendu (7 à 40 chiffres hexadécimaux) ; attribué aux journaux qui n'en portent pas",
    )
    analyseur.add_argument("--json", action="store_true", help="sortie JSON au lieu du texte")
    args = analyseur.parse_args(arguments)
    try:
        resultat = synthese(relever(args.chemins, args.commit))
    except JournalRefuse as refus:
        print(f"refusé : {refus}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(resultat, ensure_ascii=False, indent=2))
    else:
        print(texte(resultat))
    return 0


if __name__ == "__main__":
    sys.exit(main())

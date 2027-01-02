"""Mise en page du rapport : 100 colonnes au plus, un message par paragraphe replié.

Tout nombre vient de `nations.observation.comparaison_appariee.Comparaison`, qui en porte les
définitions ; ici, seulement des libellés, des arrondis et des colonnes.
"""

from __future__ import annotations

import re
import textwrap
from collections.abc import Iterable

from nations.interface.messages import alerte, evenement
from nations.interface.nombres import ecart, niveau, points
from nations.interface.partie import GRAINE, PAYS, Resultat
from nations.observation.comparaison_appariee import (
    DUREE,
    SEUIL_VISIBLE,
    TOURS_LUS,
    Comparaison,
    Extreme,
)
from nations.observation.evenements_du_taux import position_a_la_regle

LARGEUR = 100
_ABSENT = "—"
_INSECABLE = re.compile(r" (?=[%:;»])| (?=points?\b)|(?<=«) ")
_COTES = {1: "au-dessus", -1: "au-dessous"}

_EFFETS = {
    "inflation": "Inflation sur 12 mois, points", "prix": "Niveau des prix, %",
    "production": "Production, %", "consommation": "Consommation, %",
    "investissement": "Investissement, %", "chomage": "Chômage, points",
}
_POSTES = {
    "menages": "Ménages : revenu après impôt",
    "menages_salaires": "    dont salaires",
    "menages_interets": "    dont intérêts reçus",
    "menages_dividendes": "    dont dividendes reçus",
    "menages_impot": "    dont impôt payé",
    "entreprises": "Entreprises : profit gardé, dividendes versés",
    "entreprises_avant_dividendes": "    profit avant dividendes",
    "banque": "Banque : profit gardé, dividendes versés",
    "banque_avant_dividendes": "    profit avant dividendes",
    "etat": "État : recettes, moins les intérêts de la dette",
    "etat_interets": "    dont intérêts payés",
    "total": "Total des quatre : production, moins l'usure du capital",
}

_MECANISME = {
    1: "Taux plus haut : les ménages épargnent d'abord plus et dépensent moins, les entreprises "
       "investissent moins, et les prix ralentissent. La dépense des ménages est reportée, pas supprimée : "
       "elle revient quand le taux redescend, ou peu à peu s'il reste haut.",
    -1: "Taux plus bas : les ménages épargnent d'abord moins et dépensent plus, les entreprises "
        "investissent plus, et les prix accélèrent. La dépense des ménages est avancée, pas ajoutée : elle "
        "manque quand le taux remonte, ou peu à peu s'il reste bas.",
}
_TAUX_REELS_OPPOSES = (
    "À certains mois, l'un des deux taux réels est au-dessus du scénario sans décision et l'autre "
    "au-dessous. Vos ménages et vos entreprises suivent le premier, qui guide les dépenses. Le second "
    "dépend aussi de l'inflation, qui change plus tard.")
_TOUJOURS = (
    "Les ménages et les entreprises croient votre cible d'inflation, même si les prix s'en écartent. Les "
    "salariés, eux, regardent la hausse des prix des derniers mois.",
    "Ce rapport montre l'effet de votre taux seul. Les impôts et les dépenses publiques suivent ici leur "
    "règle : il ne dit pas si le taux pèse plus ou moins qu'eux.",
)
# Ce que l'impôt reprend de l'écart de la dette, en % par an lu sur la table. Ne pas écrire que la dette revient au
# niveau visé : elle s'en rapproche seulement.
_IMPOT_ET_DETTE = (
    "L'impôt des ménages comprend un supplément quand la dette publique, caisse de l'État déduite, dépasse un "
    "niveau calculé par le modèle, ou une réduction quand elle est au-dessous : {} % de l'écart par an.")
_SEUIL = f"{SEUIL_VISIBLE:.1f}".replace(".", ",")
_DEFINITIONS = (
    "Écart de taux (parties 1, 2 et 5) : points que votre ordre ajoute à la règle, ou lui retire.",
    "Écart au scénario sans décision (parties 2 et 3) : valeur avec votre décision, moins (points) ou "
    "rapportée à (%) la valeur du même mois sans elle.",
    "Cumul (partie 3) : somme depuis le mois 1 avec votre décision, rapportée à la même somme sans elle, "
    "en %.",
    "Règle : taux que la banque centrale fixerait ce mois-ci, d'après le taux neutre et l'inflation "
    "sur 12 mois du mois précédent.",
    "Taux neutre : part de la règle qui garde la mémoire des écarts passés de l'inflation à la cible.",
    "Taux des dépôts (partie 5) : taux que la banque verse sur les dépôts des ménages et des entreprises, "
    "% par an ; c'est le taux directeur du mois précédent, moins la marge de la banque. Il peut donc être "
    "négatif quand le taux directeur est positif.",
    "Taux réel qui guide les dépenses : taux directeur moins cible d'inflation, % par an, valeur du mois.",
    "Taux réel constaté : taux directeur moins inflation sur 12 mois, % par an, valeur du mois.",
    "Inflation sur 12 mois : indice des prix du mois rapporté à celui du même mois un an plus tôt, moins "
    "1.",
    "Niveau des prix : indice des prix du mois.",
    "Production, consommation, investissement : volumes du mois. Chômage : % de la population active, fin "
    "de mois.",
    "Dette publique : titres de l'État en fin de mois, en % du PIB des 12 derniers mois.",
    f"Visible dès le mois : premier mois où l'écart atteint {_SEUIL} en valeur absolue.",
    f"Reste au mois {DUREE} : écart au scénario sans décision, ce mois-là.",
    "Partie 4, en volume : chaque flux payé ou reçu est divisé par le niveau des prix de son mois, le PIB "
    "aussi. Somme depuis le mois 1 avec votre décision, moins la même somme sans elle, en % du PIB cumulé "
    "sans décision. La banque centrale verse tout son résultat à l'État. Une inflation plus "
    "basse relève aussi la valeur réelle des dépôts et des dettes ; ce gain n'est pas compté.",
)


def paragraphe(texte: str, suite: str = "") -> list[str]:
    """Texte replié à `LARGEUR` colonnes, sans couper avant « % », « : », « ; », « » » ni « point », ni
    après « « » ; `suite` : retrait des lignes suivantes."""
    lie = _INSECABLE.sub("\N{NO-BREAK SPACE}", texte)
    return [ligne.replace("\N{NO-BREAK SPACE}", " ")
            for ligne in textwrap.wrap(lie, LARGEUR, subsequent_indent=suite, break_on_hyphens=False)]


def _paragraphes(textes: Iterable[str], suite: str = "") -> list[str]:
    return [ligne for texte in textes for ligne in paragraphe(texte, suite)]


def _titre(texte: str) -> list[str]:
    return ["", texte, "-" * LARGEUR]


def _colonnes(valeurs: Iterable[object], largeur: int) -> str:
    """Colonnes de `largeur` caractères, dont une espace en tête ; un nombre trop long pousse la suite
    de la ligne au lieu de toucher le précédent."""
    return "".join(f" {x}".rjust(largeur) for x in valeurs)


def _en_tete(c: Comparaison, version: str) -> list[str]:
    couverture = " Intérêts de la dette : couverts par l'impôt." if c.couverture else ""
    return [
        "NATIONS & MARCHÉS : EFFET D'UNE DÉCISION DE TAUX", "=" * LARGEUR,
        *_paragraphes((
            f"Pays {PAYS}, {DUREE} mois, graine {GRAINE}. Moteur {version}. Paramètres : tables de "
            "référence de ce commit.",
            f"Cible d'inflation : {niveau(c.cible)} % (fixe dans cette version).{couverture}",
            "Réglages provisoires : ces chiffres changeront ; ils ne servent ni à juger ni à caler le "
            "modèle.",
            "Résultats du modèle, non des prévisions. « Mois 13 » est le premier mois de la deuxième "
            "année."))]


def _decision(r: Resultat) -> list[str]:
    largeur = 3 if any(len(str(o.mois)) == 3 for o in r.ordres) else 2
    lignes = []
    for ordre in r.ordres:
        sens, taille = position_a_la_regle(ordre.ecart)
        texte = (f"{points(taille, signe=False)} {_COTES[sens]} de la règle" if sens
                 else "retour à la règle")
        suite = ", sans retour prévu" if sens and ordre is r.ordres[-1] else ""
        lignes.append(f"Mois {ordre.mois:<{largeur}} : {texte}{suite}.")
    return [
        *_titre("1. VOTRE DÉCISION"),
        *(lignes or ["Aucun ordre : le taux suit la règle."]),
        *_paragraphes(alerte(a) for a in r.alertes),
        "Événements imposés : aucun.",
        *paragraphe(f"Comparée au même pays, au même départ, qui suit la règle pendant {DUREE} mois "
                    "(« sans décision »).")]


def _taux(c: Comparaison) -> list[str]:
    lignes = [
        *_titre("2. LE TAUX DIRECTEUR (% par an ; écarts en points)"),
        f"{'':<49}{'taux réel':>16}{'taux réel':>12}{'inflation':>13}",
        f"{'Mois':<6}{'règle':>9}{'+ écart':>11}{'= taux':>11}{'taux sans':>12}{'qui guide':>16}"
        f"{'constaté':>12}{'sur 12 mois':>13}",
        f"{'':<37}{'décision':>12}{'les dépenses':>16}"]
    lignes.extend(
        f"{x.mois:<6}{niveau(x.regle):>9}{ecart(x.ecart):>11}{niveau(x.taux):>11}{niveau(x.sans):>12}"
        f"{niveau(x.reel_des_depenses):>16}{niveau(x.reel_constate):>12}{niveau(x.inflation):>13}"
        for x in c.taux)
    lignes.extend([
        "", "Pourquoi la règle bouge (écart de la règle au scénario sans décision, en points)",
        f"{'Mois':<6}{'cible':>9}{'+ inflation':>14}{'+ taux neutre':>16}{'= règle':>11}"])
    lignes.extend(f"{x.mois:<6}{ecart(x.cible):>9}{ecart(x.inflation):>14}{ecart(x.neutre):>16}"
                  f"{ecart(x.total):>11}" for x in c.regles)
    lignes.append("Sommes justes à 0,01 près, par arrondi. La règle lit l'inflation du mois précédent.")
    return lignes


def _extreme(x: Extreme | None) -> str:
    return "aucune" if x is None else f"{ecart(x.valeur)} ({x.mois})"


def _effets(c: Comparaison) -> list[str]:
    absents = _colonnes((_ABSENT for _ in TOURS_LUS), 8)
    lignes = [
        *_titre("3. LES EFFETS (écart au scénario sans décision)"),
        f"{'':<30}{'valeur du mois':^34}{'cumul depuis le mois 1':^36}",
        f"{'Mois':<30}{_colonnes(TOURS_LUS, 8)}  {_colonnes(TOURS_LUS, 8)}"]
    for e in c.effets:
        cumuls = absents if e.cumuls is None else _colonnes(map(ecart, e.cumuls), 8)
        lignes.append(f"{_EFFETS[e.nom]:<30}{_colonnes(map(ecart, e.valeurs), 8)}  {cumuls}")
    lignes.extend([
        f"{'Dette publique, points de PIB':<30}{_colonnes(map(ecart, c.dette), 8)}  {absents}", "",
        f"{'':<30}{'visible':>10}{'plus forte':>18}{'plus forte':>18}{'reste au':>14}",
        f"{'':<30}{'dès le mois':>12}{'baisse (mois)':>17}{'hausse (mois)':>18}{f'mois {DUREE}':>13}"])
    lignes.extend(
        f"{_EFFETS[e.nom]:<30}{'jamais' if e.visible is None else e.visible:>12}{_extreme(e.baisse):>17}"
        f"{_extreme(e.hausse):>18}{ecart(e.reste):>13}" for e in c.effets)
    lignes.append(f"Un écart de moins de {_SEUIL} ne se verrait pas dans le jeu, qui affichera une "
                  "décimale.")
    return lignes


def _repartition(c: Comparaison) -> list[str]:
    return [
        *_titre("4. QUI GAGNE (+), QUI PERD (−) (en volume ; écart cumulé, en % du PIB cumulé sans "
                "décision)"),
        f"{'Mois':<62}{_colonnes(TOURS_LUS, 9)}",
        *(f"{libelle:<62}{_colonnes(map(ecart, c.repartition[poste]), 9)}"
          for poste, libelle in _POSTES.items()),
        "Sommes justes à 0,02 près, par arrondi."]


def _pour_lire(c: Comparaison) -> list[str]:
    textes = [_MECANISME[c.sens]] if c.sens else []
    if c.reels_opposes:
        textes.append(_TAUX_REELS_OPPOSES)
    textes.extend(_TOUJOURS)
    if c.part_de_la_dette:
        textes.append(_IMPOT_ET_DETTE.format(f"{c.part_de_la_dette:g}".replace(".", ",")))
    return [*_titre("6. POUR LIRE CE RAPPORT"), *_paragraphes(textes),
            *_titre("DÉFINITIONS"), *_paragraphes(_DEFINITIONS, "  ")]


def mettre_en_page(r: Resultat, version: str) -> str:
    """Rapport entier, terminé par un saut de ligne."""
    c = r.comparaison
    messages = _paragraphes(map(evenement, c.evenements)) or ["Aucun message."]
    lignes = [*_en_tete(c, version), *_decision(r), *_taux(c), *_effets(c), *_repartition(c),
              *_titre("5. MESSAGES AU FIL DES MOIS"), *messages, *_pour_lire(c), ""]
    return "\n".join(ligne.rstrip() for ligne in lignes)

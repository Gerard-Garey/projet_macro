"""Phrases adressées au joueur : événements du taux, alertes de saisie, refus, arrêts.

Une fonction par nature de fait ; un fait donne une phrase entière, la variante étant choisie sur un
champ du fait. Textes de `jeu` : #242, fiche `docs/blocs/taux_et_anticipations.md`, § 7.4 ; #223 (taux
négatifs, baisse programmée), P747, ADR 0022, annotation du 31/12/2026.
"""

from __future__ import annotations

from nations.interface.journal import mois_du_pas
from nations.interface.nombres import ecart, niveau, points, typographie
from nations.leviers.diagnostics import (
    CibleNonAdmise,
    HausseExcessive,
    RefusDeSaisie,
    TauxDecideNegatif,
    en_points,
    en_pour_cent,
)
from nations.leviers.saisie import Alerte, AlerteDeBaisse, AlerteDeHausse
from nations.observation import evenements_du_taux as ev

AUCUNE_SIMULATION = "Aucune simulation n'a été faite."
_PRESQUE_NUL = "moins de 0,01 point sous zéro"  # taux négatif qui s'écrirait « 0,00 »


def _prise_d_effet(f: ev.PriseDEffet) -> str:
    return (f"Mois {f.mois}, votre ordre prend effet. Écart : {ecart(f.ancien)} → "
            f"{points(f.nouveau, signe=True)}. Règle : {niveau(f.regle)} %. Taux : "
            f"{niveau(f.taux_avant)} → {niveau(f.taux)} %.")


def _debut_d_episode(f: ev.DebutDEpisode) -> str:
    if f.hausse:
        return ("Vos ménages vont épargner plus et dépenser moins. L'effet sur l'inflation culmine au "
                "bout d'un an environ. Cette épargne sera dépensée quand vous relâcherez le taux : "
                "prévoyez votre sortie.")
    return ("Vos ménages vont épargner moins et dépenser plus. L'effet sur l'inflation culmine au bout "
            "d'un an environ. Cette dépense manquera quand vous relèverez le taux : prévoyez votre "
            "sortie.")


def _retrait_rapide(f: ev.RetraitRapide) -> str:
    cote = "sous" if f.hausse else "au-dessus de"
    tete = f"Attention : la règle est passée {cote} votre taux de départ." if f.depart_depasse \
        else "Attention."
    if f.hausse:
        return (f"{tete} Tout relâcher d'un coup fait rebondir l'inflation. Un an après, un quart ou plus "
                "du plus grand effet sur les prix est effacé. Si la hausse est restée à ce niveau six "
                "mois ou plus, en retirer un quart tous les six mois affaiblit ce rebond.")
    return (f"{tete} Tout relâcher d'un coup fait retomber l'inflation. Un an après, un quart ou plus du "
            "plus grand effet sur les prix est effacé. Si la baisse est restée à ce niveau six mois ou "
            "plus, en retirer un quart tous les six mois affaiblit cette chute.")


def _rappel(f: ev.Rappel) -> str:
    if f.premier:
        return (f"Mois {f.mois}, rappel. Votre écart de {points(f.ecart, signe=True)} est en place "
                f"depuis {f.duree} mois ; il le reste jusqu'à nouvel ordre. Règle : "
                f"{niveau(f.regle)} %. Taux : {niveau(f.taux)} %. Taux de départ : "
                f"{niveau(f.taux_de_depart)} %. Effet de votre décision sur le taux : "
                f"{points(f.effet, signe=True)}.")
    return (f"Mois {f.mois}, rappel : {f.duree} mois. Règle : {niveau(f.regle)} %. Taux : "
            f"{niveau(f.taux)} %. Effet sur le taux : {points(f.effet, signe=True)}.")


def _periode_negative(f: ev.TauxNegatif | ev.TauxDesDepotsNegatif) -> str:
    bas = niveau(f.plus_bas)
    bas = _PRESQUE_NUL if bas == "0,00" else f"{bas} %"
    quand = (f" au mois {f.mois} : {bas}" if f.mois == f.dernier else
             f", mois {f.mois} à {f.dernier} ; plus bas : {bas} au mois {f.mois_du_plus_bas}")
    return f"{'' if f.premiere else ' de nouveau'} négatif{quand}."


def _taux_negatif(f: ev.TauxNegatif) -> str:
    explication = (" Il s'applique tel quel : le modèle n'a pas de billets, personne n'y échappe."
                   if f.premiere else "")
    return f"Taux directeur{_periode_negative(f)}{explication}"


def _taux_des_depots_negatif(f: ev.TauxDesDepotsNegatif) -> str:
    explication = (
        " La banque le fixe au-dessous du taux directeur du mois précédent : vos ménages et vos entreprises "
        "paient pour garder leur argent. Dans la réalité, les banques répercutent rarement un taux négatif "
        "sur les ménages ; le modèle, lui, le répercute en entier." if f.premiere else "")
    return f"Taux des dépôts{_periode_negative(f)}{explication}"


def _plein_emploi(f: ev.PleinEmploi) -> str:
    quand = f"au mois {f.mois}" if f.mois == f.dernier else f"du mois {f.mois} au mois {f.dernier}"
    return (f"Plein emploi {quand} : toute la main-d'œuvre est employée, la production ne peut plus monter "
            "qu'au rythme de cette main-d'œuvre et de la productivité.")


def _fin(f: ev.FinAvecEcart) -> str:
    return (f"Mois {f.mois}, fin du rapport : votre écart de {points(f.ecart, signe=True)} est encore en "
            "place. Ses effets continuent après ce mois, et son retrait en aura d'autres : ils ne sont "
            "pas comptés ici.")


def _effacement(f: ev.Effacement) -> str:
    verbe, prix = ("ne relève", "bas") if f.hausse else ("n'abaisse", "hauts")
    debut = "" if f.effet is None or niveau(f.effet) == "0,00" else (
        f"La règle compense peu à peu votre écart : au mois {f.mois}, votre décision {verbe} plus le taux "
        f"que de {points(f.effet, signe=False)}. ")
    return (f"{debut}Tenu sans fin, l'écart cesserait d'agir sur l'inflation, mais seulement après "
            f"plusieurs dizaines d'années ; seuls les prix resteraient plus {prix}, d'environ "
            f"{f.prix_par_point:.0f} % par point d'écart.")


_PHRASES = {
    ev.PriseDEffet: _prise_d_effet, ev.DebutDEpisode: _debut_d_episode,
    ev.RetraitRapide: _retrait_rapide, ev.Rappel: _rappel, ev.TauxNegatif: _taux_negatif,
    ev.TauxDesDepotsNegatif: _taux_des_depots_negatif, ev.PleinEmploi: _plein_emploi,
    ev.FinAvecEcart: _fin, ev.Effacement: _effacement,
}


def evenement(fait: ev.EvenementDuTaux) -> str:
    return _PHRASES[type(fait)](fait)


def _alerte_de_hausse(a: AlerteDeHausse) -> str:
    # Depuis une baisse, « au-dessus de la règle » ne vaudrait pas pour l'écart en place.
    ecrire, repere = ((ecart, "par rapport à") if ev.signe(a.valeur_en_place) == -1 else
                      (niveau, "au-dessus de"))
    en_place, valeur = (ecrire(float(x.replace(",", ".")))
                        for x in en_pour_cent(a.valeur_en_place, a.valeur))
    return (f"Alerte, mois {a.tour} : votre écart passe de {en_place} à {valeur} points {repere} la "
            "règle. Une hausse de cette taille, suivie d'un autre choc, peut conduire à un taux négatif.")


def _alerte_de_baisse(a: AlerteDeBaisse) -> str:
    valeur, regle, taux = (float(en_pour_cent(x, a.taux)[0].replace(",", "."))
                           for x in (a.valeur, a.prescription, a.taux))
    donne = ("sous zéro de moins de 0,01 point" if niveau(taux) == "0,00" else f"de {niveau(taux)} %")
    return (f"Alerte, mois {a.tour} : votre écart sera de {points(valeur, signe=True)}. Si la règle "
            f"restait à {niveau(regle)} %, le taux directeur serait {donne}.")


_ALERTES = {AlerteDeHausse: _alerte_de_hausse, AlerteDeBaisse: _alerte_de_baisse}


def alerte(a: Alerte) -> str:
    return _ALERTES[type(a)](a)


def _comparees(a: float, b: float) -> tuple[str, str]:
    """Deux fractions écrites en centièmes, avec assez de chiffres pour les distinguer."""
    x, y = en_pour_cent(a, b)
    return typographie(x), typographie(y)


def _points_compares(a: float, b: float) -> tuple[str, str]:
    x, y = en_pour_cent(a, b)
    return typographie(en_points(x)), typographie(en_points(y))


def refus(r: RefusDeSaisie) -> str:
    """Phrase d'un refus de saisie. Les nombres sont écrits par `nations.leviers`, pour qu'une valeur
    refusée ne se confonde pas avec sa limite."""
    tete = f"Ordre refusé, mois {r.tour} :"
    if isinstance(r, CibleNonAdmise):
        cible, admise = _comparees(r.cible, r.cible_admise)
        return (f"{tete} la cible d'inflation est de {cible} %. Dans cette version, le levier de taux "
                f"n'est ouvert qu'à une cible de {admise} %.")
    if not isinstance(r, (HausseExcessive, TauxDecideNegatif)):
        return f"{tete} {r.message}."
    valeur, limite = _points_compares(r.valeur, r.limite)
    en_place, _ = _points_compares(r.valeur_en_place, r.limite)
    if r.taux_a_la_limite is None:  # mois futur : la règle n'est pas connue
        return (f"{tete} {valeur} au-dessus de la règle. Maximum : {limite}. Écart en place : "
                f"{en_place}.")
    demande, a_la_limite = _comparees(r.taux_demande, r.taux_a_la_limite)
    if isinstance(r, HausseExcessive):
        return (f"{tete} {valeur} au-dessus de la règle. Maximum : {limite}, soit un taux de "
                f"{a_la_limite} % ce mois-ci. Écart en place : {en_place}.")
    return (f"{tete} un écart de {valeur} donnerait un taux de {demande} %. Plus forte baisse possible : "
            f"{limite}, soit un taux de {a_la_limite} %. Écart en place : {en_place}.")


def arret(a: Exception) -> tuple[str, str]:
    """Phrase d'un arrêt du moteur ou du noyau (`nations.moteur.diagnostics.ARRETS`), puis son détail
    technique."""
    fin = (" avant le mois 1" if a.t is None else
           f" au mois {mois_du_pas(a.t)} : l'économie est sortie de ce qu'il sait calculer")
    return (f"Le modèle s'est arrêté{fin}. Aucun effet n'est publié.",
            f"Détail technique : {a.message}.")

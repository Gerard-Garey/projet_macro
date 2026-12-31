"""Refus de la couche `leviers` : des exceptions typées, à champs structurés.

Contrat : ADR 0022, point 19 et annotation du 31/12/2026, point 5 ; même forme que les
diagnostics du moteur (`nations.moteur.diagnostics`). Un refus laisse le journal inchangé et
précède tout pas : ce n'est pas un `ArretMoteur`. L'interface compose son texte à partir des
champs ; le message en français les résume.
"""

from __future__ import annotations

from nations.moteur.calendrier import tour_du_pas


def en_pour_cent(a: float, b: float) -> tuple[str, str]:
    """Deux taux comparés dans un message, en centièmes : six chiffres significatifs, ou autant
    qu'il en faut pour que deux nombres différents ne s'écrivent pas de la même façon."""
    # + 0.0 : un zéro négatif s'écrit « 0 ».
    x, y = 100.0 * a + 0.0, 100.0 * b + 0.0
    for chiffres in range(6, 18):
        textes = f"{x:.{chiffres}g}", f"{y:.{chiffres}g}"
        if textes[0] != textes[1]:
            break
    return textes[0].replace(".", ","), textes[1].replace(".", ",")


def en_points(nombre: str) -> str:
    """Nombre rendu par `en_pour_cent`, suivi de « point », accordé au nombre écrit."""
    pluriel = abs(float(nombre.replace(",", "."))) >= 2.0
    return f"{nombre} point{'s' if pluriel else ''}"


class RefusDeSaisie(Exception):
    """Ordre refusé, avec ses champs. Un champ sans objet, ou inconnu à la saisie, vaut `None`.

    - `nom`, `pas`, `pays`, `valeur` : ceux de l'ordre ; `tour` : tour n = pas + 1 ;
    - `valeur_en_place` : valeur du levier juste avant l'ordre ;
    - `limite` : dernière valeur admise du levier, vers le haut (valeur neutre + hausse maximale)
      ou vers le bas (celle qui donne un taux nul, sans dépasser la valeur neutre) ;
    - `taux_a_la_limite` : taux directeur correspondant à `limite` ;
    - `taux_demande` : taux directeur qu'aurait donné l'ordre ;
    - `cible`, `cible_admise` : cible d'inflation en vigueur, et seule cible admise.
    Taux, écarts et cibles en fraction par an (0,04 = 4 points).
    """

    def __init__(
        self,
        message: str,
        *,
        nom: str | None = None,
        pas: int | None = None,
        pays: str | None = None,
        valeur: float | None = None,
        valeur_en_place: float | None = None,
        limite: float | None = None,
        taux_a_la_limite: float | None = None,
        taux_demande: float | None = None,
        cible: float | None = None,
        cible_admise: float | None = None,
    ) -> None:
        self.message = message
        self.nom = nom
        self.pas = pas
        self.tour = None if pas is None else tour_du_pas(pas)
        self.pays = pays
        self.valeur = valeur
        self.valeur_en_place = valeur_en_place
        self.limite = limite
        self.taux_a_la_limite = taux_a_la_limite
        self.taux_demande = taux_demande
        self.cible = cible
        self.cible_admise = cible_admise
        parties = []
        if nom is not None:
            parties.append(f"« {nom} »")
        if pays is not None:
            parties.append(f"pays {pays!r}")
        if self.tour is not None:
            parties.append(f"tour {self.tour}")
        tete = ", ".join(parties)
        super().__init__(f"{tete} : {message}" if tete else message)


class OrdreInvalide(RefusDeSaisie):
    """Ordre ou journal mal formé : type, nom inconnu ou non déclaré, valeur hors du domaine de
    définition, clé en double, annulation d'un ordre absent ; ou contexte de saisie mal formé,
    prescription absente au tour en cours, ou pour une baisse, comprise."""


class PasDejaJoue(RefusDeSaisie):
    """Ordre, ou annulation, sur un pas déjà exécuté (`sec:leviers`, M22)."""


class CibleNonAdmise(RefusDeSaisie):
    """Cible d'inflation autre que celle de la borne de saisie (P727)."""


class HausseExcessive(RefusDeSaisie):
    """Hausse au-delà de la borne de saisie (P702)."""


class TauxDecideNegatif(RefusDeSaisie):
    """Baisse qui rendrait négatif le taux directeur du tour en cours (P702, P729)."""

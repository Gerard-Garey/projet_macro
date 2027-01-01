"""Non-régression du moteur contre `tests/references/test_zero.json` (critère H1, #293).

Le document des 4 674 valeurs est recalculé une fois par `outils/regenerer_references.py`, puis
comparé à la référence au seuil de H1 : 1e−10 à l'échelle de la classe de la grandeur, zéro exact
pour un zéro par règle. Jamais au bit : le test vaut sur toute plateforme. Un échec nomme les
grandeurs hors critère et leur écart ; il signale un changement de résultat, à expliquer et à viser
avant toute régénération (CLAUDE.md, « Changements de résultats »).

Les essais d'altération passent par le même jugement que le test (`exiger_conformite`), sur des
copies du document déjà calculé, ou de la référence : aucune trajectoire n'est rejouée.
"""

import copy
import re

import pytest
import republication as rep


@pytest.fixture(scope="module")
def reference(references):
    return references.depuis_json(
        (references.REPERTOIRE_DES_REFERENCES / references.NOM_DE_LA_REFERENCE).read_bytes())


@pytest.fixture(scope="module")
def essai(references):
    """Document recalculé : 13 trajectoires de 720 pas, une fois pour le module."""
    return references.calculer(references.metadonnees_du_calcul())


def exiger_conformite(references, reference, essai):
    """Comparaison de H1 ; l'échec nomme les défauts et les valeurs hors critère, avec leur écart."""
    comparaison = references.comparer(reference, essai)
    if not comparaison.tenue:
        pytest.fail(f"H1 non tenu : {len(comparaison.defauts)} défaut(s), "
                    f"{len(comparaison.hors_critere)} valeur(s) hors critère\n  "
                    + "\n  ".join(references.details(comparaison)), pytrace=False)
    return comparaison


def test_reference_conforme_et_produite_sur_la_plateforme_de_reference(references, reference):
    """Structure, gardes et provenance (ADR 0003, point 4)."""
    assert references.defauts_de_structure(reference) == []
    assert references.gardes(reference) == []
    assert reference["metadonnees"]["image"] != references.HORS_CI
    assert re.fullmatch(r"[0-9a-f]{40}", reference["metadonnees"]["commit"])


# Blocs de la référence que le rappel de dette déplace (#338, M53) : hors de l'état stationnaire, l'impôt change ; les états
# et les moyennes de la trajectoire sans choc ne changent pas. Décompte et plus grand écart normalisé mesurés le 01/01/2027
# (B9, graine 5) ; aucun écart entre 3e−11 et 5e−10, le décompte ne dépend donc pas de l'arrondi d'une plateforme.
BLOCS_EN_ATTENTE, NOMBRE_EN_ATTENTE, PIRE_EN_ATTENTE = {"etat_perturbe"}, 2759, 5.0818e-3


@pytest.mark.xfail(strict=True, raises=rep.EnAttente, reason="#338 : trajectoires depuis l'état perturbé déplacées par le rappel de "
                   "dette ; référence à régénérer après visa")
def test_moteur_conforme_a_la_reference(references, reference, essai, publier):
    comparaison = references.comparer(reference, essai)
    hors = comparaison.hors_critere
    if (not comparaison.defauts and {j.cle.chemin[0] for j in hors} == BLOCS_EN_ATTENTE and len(hors) == NOMBRE_EN_ATTENTE
            and max(j.ecart for j in hors) == pytest.approx(PIRE_EN_ATTENTE, rel=1e-3)):
        raise rep.EnAttente(f"{len(hors)} valeurs hors critère, toutes dans {sorted(BLOCS_EN_ATTENTE)}")
    comparaison = exiger_conformite(references, reference, essai)
    assert len(comparaison.jugements) == references.NB_VALEURS
    publier("Écart à la référence de non-régression (critère H1, #293)", [
        f"plus grand écart normalisé, classe {c} : {references.texte_du_pire(comparaison, c)}"
        for c in references.CLASSES] + [f"seuil {references.SEUIL_RELATIF:g}"])


def alterer(references, document, cle, signe=1.0):
    """Ajoute à la valeur 1e−9 fois l'échelle du critère (1e−9 pour un zéro par règle)."""
    x = references.valeur_au_chemin(document, cle.chemin)
    echelle = 1.0 if cle.classe == references.ZERO else max(abs(x), cle.echelle or 0.0)
    references.valeur_au_chemin(document, cle.chemin[:-1])[cle.chemin[-1]] = (
        x + signe * 1e-9 * echelle)


@pytest.mark.parametrize("signe", [1.0, -1.0])
def test_chaque_valeur_alteree_de_1e_9_est_hors_critere(references, reference, essai, signe):
    altere = copy.deepcopy(essai)
    for cle in references.cles():
        alterer(references, altere, cle, signe)
    with pytest.raises(pytest.fail.Exception, match="4674 valeur"):
        exiger_conformite(references, reference, altere)


@pytest.mark.parametrize("classe", ["O", "Z", "E"])
def test_une_seule_valeur_alteree_de_la_reference_fait_echouer(references, reference, classe):
    """Jugée contre la référence elle-même : aucune autre valeur n'est hors critère, la valeur altérée l'est donc seule."""
    cle = [c for c in references.cles() if c.classe == classe][-1]
    alteree = copy.deepcopy(reference)
    alterer(references, alteree, cle)
    with pytest.raises(pytest.fail.Exception,
                       match="(?s) 1 (défaut|valeur).*" + re.escape(references.texte_du_chemin(cle.chemin))):
        exiger_conformite(references, alteree, reference)


@pytest.mark.parametrize("chemin", [
    ("etats", "cibles", "0.0", "120", "valeurs", "D_H"),
    ("moyennes_graine_0", "serie", "grandeurs", "B4"),
    ("etat_perturbe", "graines", "7"),
])
def test_grandeur_absente_ou_en_trop_fait_echouer(references, reference, essai, chemin):
    """Absente de la référence, donc en trop dans le moteur, et l'inverse."""
    ampute = copy.deepcopy(reference)
    parent = references.valeur_au_chemin(ampute, chemin[:-1])
    retiree = parent.pop(chemin[-1])
    absente = re.escape(f"{references.texte_du_chemin(chemin)} : absent")
    for couple in ((ampute, essai), (essai, ampute)):
        with pytest.raises(pytest.fail.Exception, match=absente):
            exiger_conformite(references, *couple)
    parent[chemin[-1]] = parent["intrus"] = retiree
    en_trop = re.escape(f"{references.texte_du_chemin((*chemin[:-1], 'intrus'))} : en trop")
    for couple in ((ampute, essai), (essai, ampute)):
        with pytest.raises(pytest.fail.Exception, match=en_trop):
            exiger_conformite(references, *couple)

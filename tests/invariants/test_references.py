"""Non-régression du moteur contre `tests/references/test_zero.json` (critère H1, #293).

Le document des 4 674 valeurs est recalculé une fois par `outils/regenerer_references.py`, puis
comparé à la référence au seuil de H1 : 1e−10 à l'échelle de la classe de la grandeur, zéro exact
pour un zéro par règle. Jamais au bit : le test vaut sur toute plateforme. Un échec nomme les
grandeurs hors critère et leur écart ; il signale un changement de résultat, à expliquer et à viser
avant toute régénération (CLAUDE.md, « Changements de résultats »).

Les essais d'altération passent par le même jugement que le test (`exiger_conformite`), sur des
copies du document déjà calculé : aucune trajectoire n'est rejouée.
"""

import copy
import re

import pytest

REFERENCE_PERIMEE = ("#340 : référence d'avant l'épargne sensible au taux (schéma v5) ; à régénérer après visa, "
                     "par la session")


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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=REFERENCE_PERIMEE)
def test_reference_conforme_et_produite_sur_la_plateforme_de_reference(references, reference):
    """Structure, gardes et provenance (ADR 0003, point 4)."""
    assert references.defauts_de_structure(reference) == []
    assert references.gardes(reference) == []
    assert reference["metadonnees"]["image"] != references.HORS_CI
    assert re.fullmatch(r"[0-9a-f]{40}", reference["metadonnees"]["commit"])


@pytest.mark.xfail(strict=True, raises=pytest.fail.Exception, reason=REFERENCE_PERIMEE)
def test_moteur_conforme_a_la_reference(references, reference, essai, publier):
    comparaison = exiger_conformite(references, reference, essai)
    assert len(comparaison.jugements) == references.NB_VALEURS
    publier("Écart à la référence de non-régression (critère H1, #293)", [
        f"plus grand écart normalisé, classe {c} : {references.texte_du_pire(comparaison, c)}"
        for c in references.CLASSES] + [f"seuil {references.SEUIL_RELATIF:g}"])


def test_ecart_a_la_reference_perimee_limite_a_340(references, reference, essai):
    """Tant que la référence est celle d'avant #340 : l'écart est limité à l'ajout de ϱ̄_D (absente de la référence) et
    aux trajectoires de l'état perturbé ; l'état résolu, ses trajectoires et ses moyennes sont tenus au seuil de H1. Sans
    ce test, les échecs attendus ci-dessus cacheraient tout autre écart. **À retirer avec les marques**, à la
    régénération. Mutation : dépense publique de l'état initial altérée."""
    comparaison = references.comparer(reference, essai)
    assert "référence : version_du_schema : 5 lu, 6 attendu" in comparaison.defauts
    autres = [d for d in comparaison.defauts if "varrho_bar_D" not in d and "version_du_schema" not in d]
    assert autres == [], autres[:5]
    hors = {j.cle.chemin[0] if j.cle.chemin[-1] != "varrho_bar_D" else "varrho_bar_D" for j in comparaison.hors_critere}
    assert hors == {"etat_perturbe", "varrho_bar_D"}, hors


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


@pytest.mark.parametrize("classe", [
    pytest.param("O", marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason=REFERENCE_PERIMEE)), "Z",
    pytest.param("E", marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason=REFERENCE_PERIMEE))])
def test_une_seule_valeur_alteree_de_la_reference_fait_echouer(references, reference, essai, classe):
    cle = [c for c in references.cles() if c.classe == classe][-1]
    alteree = copy.deepcopy(reference)
    alterer(references, alteree, cle)
    with pytest.raises(pytest.fail.Exception,
                       match=re.escape(references.texte_du_chemin(cle.chemin))):
        exiger_conformite(references, alteree, essai)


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

"""Aides génériques des essais de bornes sous chocs (ligne 14 bis, rang 3 ; P365, correction 4).

Extraites de `tests/invariants/test_socle_complet.py` (#140) pour servir aux essais de bornes
des rangs suivants (#87, #210, #154) : ensemble des pas où une borne est active, critère
« intervalle d'entiers consécutifs dans une fenêtre » et libellé publié de l'ensemble. La
probance propre à #140 (`_probance_des_bornes`) reste dans son module.

Ce module vit dans `tests/` seulement ; il est chargé par la fixture de session `bornes` de
`tests/invariants/conftest.py` (précédent de la fixture `socle`), sans état : des fonctions
pures de leurs arguments.
"""


def pas_actifs(choc):
    """Borne → liste des pas où elle est active (plancher de Div_F ; D_F ≥ 0 en lecture nette)."""
    return {"plancher de Div_F (ligne 14 = 0)": [p["t"] for p in choc if p["14"] == 0.0],
            "D_F ≥ 0 (D_F de clôture ≤ 0)": [p["t"] for p in choc if p["etat"].D_F <= 0.0]}


def intervalle_dans_la_fenetre(actifs, fenetre):
    """Critère de #140 : A vide, ou A ⊂ fenêtre (`range` de pas, [0 ; 23] pour #140) intervalle
    d'entiers consécutifs."""
    return not actifs or (actifs[0] >= fenetre[0]
                          and actifs[-1] <= fenetre[-1]
                          and actifs == list(range(actifs[0], actifs[-1] + 1)))


def ensemble_publie(a):
    """« actif à aucun pas » ; « actif au pas a (1 pas) » si A est un seul pas ; « actif aux pas a
    à b (n pas) » si A est un intervalle d'entiers consécutifs ; la liste exacte sinon."""
    if not a:
        return "actif à aucun pas"
    if len(a) == 1:
        return f"actif au pas {a[0]} (1 pas)"
    if a == list(range(a[0], a[-1] + 1)):
        return f"actif aux pas {a[0]} à {a[-1]} ({len(a)} pas)"
    return f"actif aux pas {a} ({len(a)} pas)"

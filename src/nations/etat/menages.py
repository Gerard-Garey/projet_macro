"""Variables d'état du bloc 5, ménages (radical `menages`) : le revenu disponible du pas
précédent YD_{t−1} (schéma v4) et la norme résolue du taux réel des dépôts ϱ̄_D (schéma v6).

Contrat : ADR 0013, annotation du 14/11/2026 (rang 1b de J3-d1), point 1 (P127 : suffixe
`_m1` pour toute variable d'état qui retient une grandeur du pas) ; spécification,
`sec:menages-revenu` et `tab:menages-phases` ; fiche `docs/blocs/menages.md`, § 9.1 et
§ 9.4 ; issue #60. YD_t est écrit en phase 9, groupe des blocs (H7, sur les montants exécutés
du pas, décision M29) ; à l'ouverture du pas t, `YD_m1` vaut YD_{t−1}, lu par le bloc en
phase 2 (H2). Unité « u.m. par pas », nominale. Valeur stationnaire et initiale :
YD_0/Γ̄ (`sec:menages-stationnaire`, « État initial résolu » ; clé `YD_m1` de `ouverture()`
du script d'état stationnaire).

`varrho_bar_D` (phase 2, recopie ; #340, décision M54 ; ADR 0014, annotation du 30/12/2026, rang 3) :
ϱ̄_D = ϱ_{D,0}, constante résolue, par an, taux de Fisher employé en base annuelle sans conversion,
tenue comme ϱ̄_L (P128) : recopiée de l'ouverture à chaque pas, jamais recalculée. Ni la cible, ni le
taux, ni une table ne la déplacent. Le script d'état stationnaire la nomme `rho_bar_D`.

Domaine (point 1) : **finitude seule, déclarée**, sans condition de signe (YD < 0 est possible
si les impôts excèdent les revenus, le plancher de H5 le traite ; ϱ̄_D < 0 l'est aussi) ; elle est contrôlée par
`schema.defaut_de_domaine` pour toute variable `float`, d'où aucune entrée dans `DOMAINES`.
"""

from __future__ import annotations

from nations.etat.variables import Invariance, scalaire

RADICAL = "menages"

VARIABLES = (
    scalaire("YD_m1", RADICAL, "9", "u.m. par pas",
             "YD_{t−1} = YD_t/Γ̄ (sec:menages-stationnaire)", Invariance.NOMINAL),
    scalaire("varrho_bar_D", RADICAL, "2", "par an, taux de croissance",
             "ϱ̄_D = ϱ_{D,0} = (1 + i_{D,0})/(1 + π*) − 1 (sec:menages-stationnaire)",
             Invariance.SANS_DIMENSION),
)

# Domaines au chargement : aucun au-delà de la finitude (point 1), contrôlée par le schéma.
DOMAINES: dict = {}

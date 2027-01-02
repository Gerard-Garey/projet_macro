"""Scénarios : état initial et archétypes de pays.

L'état initial est **résolu comme équilibre des règles** du moteur, sans
préparation cachée ; il est la référence du test zéro (ratios de stocks
stables sur 60 ans sans choc). Les archétypes de pays sont anonymisés : aucun
nom de pays réel n'est associé à une configuration.

Le résolveur en formes fermées de l'état stationnaire est le module
`stationnaire` (ADR 0015) ; ce paquet n'importe rien, de sorte qu'importer le
résolveur ne charge de `nations` que `nations`, `nations.moteur`,
`nations.moteur.formes_stationnaires`, `nations.scenarios` et lui.
L'adaptateur du moteur `initial.etat_initial` lit les tables de paramètres et
une normalisation, et rend l'`EtatPays` d'ouverture du pas 0 et les tables
alignées (θ_G résolu ; ADR 0015, point 9).

Le module `perturbation` rend, par `perturber`, un **état initial perturbé** :
sept variables d'anticipation et de retard de l'état résolu, tirées à clé sur
la graine du pays (ADR 0019 ; critère F2 de `tab:criteres-j3`). Ni ce paquet,
ni `initial`, ni `stationnaire` ne l'importent : l'état résolu ne change pas.
"""

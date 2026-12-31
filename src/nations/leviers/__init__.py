"""Leviers du joueur : commandes de l'État.

Contrat : ADR 0022, points 11 à 20, et son annotation d'ouverture du 31/12/2026. Quatre
modules :

- `catalogue` : les leviers ouverts, typés (`Levier`), et leur borne de saisie ;
- `journal` : la suite des ordres, hors de l'état et du moteur, et les entrées de chaque tour
  qu'elle donne (`EntreesDuTour`) ;
- `saisie` : le contrôle d'un ordre du joueur à son entrée au journal ;
- `diagnostics` : les refus typés, qui portent les nombres utiles au message.

Pour le moteur, un levier est un couple (nom, valeur `float` finie) des entrées du tour, donné
en entier à chaque pas ; il l'écrit en phase 1, premier groupe, parmi les variables du pas.
La couche n'importe que `moteur` (ADR 0012 ; ADR 0022, point 2).
"""

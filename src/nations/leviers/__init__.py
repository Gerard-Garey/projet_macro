"""Leviers du joueur : commandes de l'État.

Ce sous-paquet ne contient encore aucun code. La forme codée d'un levier est celle
des entrées du tour (`EntreesDuTour.leviers`, `nations.moteur.ordonnanceur`) : un couple
(nom, valeur `float` finie), dont le nom est déclaré à l'assemblage
(`DeclarationDesEntrees.leviers`). Le moteur l'écrit en phase 1, premier groupe, parmi les
variables du pas ; il n'exécute alors aucun flux monétaire.

Unité, délai et contrepartie comptable d'un levier : non codés, à définir au jalon J4.
Durée de vie d'un levier et assemblage du modèle : #323.
"""

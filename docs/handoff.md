# Handoff — claude/premiere-tranche (31 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `5406996` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries : unitaires, 4 000 passés, 1 sauté, 9 échecs attendus, sur le contenu de `5406996` ; invariants, 1 207 passés, 2 échecs attendus, sur `9752f64` (seuls des documents changent ensuite) ; budget, 3 passés, 4 sautés (plateforme hors référence) ; concordance et matrices sans écart. CI de `5406996` : cinq travaux verts, empreintes des bancs comprises ; seule annotation, la dépréciation connue de Node.js 20 (#332). Fable : 0 sur 3.

## 1. Suite prévue

1. **Fusion de la PR #344 par le mainteneur** (commit de fusion). Vérifier ensuite que #155, #135 et #242 sont fermées, et elles seules ; #56 doit rester ouverte.
2. Point d'étape (`architect`) : ligne 24 fusionnée, § 7 de la feuille de route.
3. **Ligne 25, « Titres et taux négatifs »** (#148, #223, #248) : instruction de `monnaie` d'abord (P178), avant tout code.

## 2. En cours, et pourquoi

Rien d'engagé. À savoir pour la suite :

- **À verser à #155 ou #89 pour la branche 9** (mesure de `monnaie`, non publiée ailleurs que dans la spécification, `sec:banque_centrale-rapport`) : une hausse d'un point tenue des tours 1 à 111 et retirée au 112 donne une production cumulée de +0,03 % au tour 120 (écart au même pays sans décision, en % du cumul), qui ne redevient négative qu'entre les tours 180 et 240. Un score lu au tour 120 récompenserait ce calendrier.
- **À l'ouverture du levier de couverture des intérêts** : l'énoncé au joueur sur le taux neutre n'est pas valable sans couverture ; son texte est à écrire avant.
- **Plein emploi** : le rapport en donne les mois, pas la production visée non réalisée que demande `tab:travail-restitution` ; l'observation ne lit pas encore `N_etoile`. À reprendre en branche 9.
- **Phrase « un tiers ou plus » du message de retrait** : vraie, avec peu de marge pour une baisse retirée tard (33,5 % au plus bas, part du plus grand écart de prix effacée douze mois après le retrait). Un test la suit ; à rejouer après tout réglage qui change l'effet du taux (P740).
- **`docwriter` a signalé** : sans couverture et à 10 % d'inflation visée, le moteur s'arrête aussi sans aucun écart de taux, au pas 5 650. C'est écrit dans la spécification ; instabilité déjà connue de cette configuration.

## 3. En attente du mainteneur

- Fusion de la PR #344.
- Accord pour verser la première remarque de la rubrique 2 en commentaire de #155 ou de #89.
- Branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663).
- Autres points ouverts : feuille de route, § 2 et § 4.

Toutes les décisions de la séance sont consignées (P741 à P744).

## 4. Renvois

- **PR #344** : tableaux avant / après, visas, choix techniques, escalades.
- **Commits de la fin de branche** : `f697d23` à `5406996` ; spécification : `d35200c`, `9ffd7ee`, `eb54691`, `ab42ce6`, `9752f64`, `6a8492e`.
- **Décisions** : P723 à P744, feuille de route, § 4 ; `docs/regles.md` ; ADR 0022, annotations du 31/12/2026.
- **Outils à rejouer après un réglage du taux** : `outils/critere_15.py` (P740) et `outils/ecart_de_taux_maintenu.py`.

## 5. Skills, agents et workflows suggérés

- `architect` : point d'étape après la fusion, puis plan de la ligne 25 (`architect-approfondi`).
- `monnaie-approfondi` : instruction de #148 et #223.

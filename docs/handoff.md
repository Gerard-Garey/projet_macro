# Handoff — claude/taux-et-anticipations (30 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `a1c00f0` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries sur `a1c00f0` : unitaires, 3 565 passés, 2 sautés, 7 échecs attendus ; invariants, 1 111 passés, 3 sautés, 6 échecs attendus ; concordance et matrices sans écart. CI de `a1c00f0` : cinq travaux verts, empreintes comprises. Fable : 0 sur 3.

## 1. Suite prévue

**La ligne 22 est achevée ; il reste à fusionner la PR #339** (commit de fusion, par le mainteneur), puis à vérifier que #263 et #337 sont fermées, et elles seules.

Ensuite, **première branche de la version 2** (feuille de route, § 2, branche 1) : #323, #340 et #247. Dans l'ordre :
1. point d'étape d'`architect` après la fusion ;
2. ADR d'`architect` sur l'assemblage du modèle dans `src/` et la durée de vie des leviers (#323) ; un ADR d'architecture se rédige avec Fable (`docs/agents/routage.md`, § 3) ;
3. **avant tout code de #340**, validation par le mainteneur de ses quatorze critères ;
4. code, tableau avant / après et visa.

## 2. En cours, et pourquoi

**Rien d'engagé.** Points à connaître, écrits ailleurs mais faciles à manquer :
- **La borne de 4 points et la sensibilité à ε reposent sur des sondes hors dépôt**, disparues avec le conteneur : à verser dans `outils/` avec #340 (P566). Les plafonds de P700 sont atteints sur la présente branche (1 100 lignes d'outil, 550 de tests) et ne valent que pour elle.
- **S0 × V3 ne tient A3 que grâce à l'impôt de couverture E4**, qui lit la cible (fiche T3, § 3.4) : toute retouche d'une règle de l'État qui la lit oblige à rejouer A3.
- **Windows** : le repli sans `fork` d'`outils/poids_du_taux.py` a été simulé, non exécuté sur un poste Windows ; durée du calcul séquentiel inconnue.
- Constats mineurs reportés à #340 : tests de l'étape d et des tableaux publiés ; test de l'horloge ; coûts de la fiche en temps horaire.

## 3. En attente du mainteneur

- **La fusion de la PR #339.**
- **Avant le code de #340** : ses quatorze critères.
- **Avant la première tranche** : une hausse de 3 points exactement déclenche-t-elle l'alerte ? P702 dit « dès 3 », la fiche « au-delà de 3 » ; la lettre de P702 s'applique d'ici là. Durée d'une partie (#155).
- **Avant le recalage de λ_e** (rang 6 de P689) : correction de la règle du creux de M37, texte à écrire par `monnaie` avant toute mesure (fiche T3, § 6.3). Non décidée.
- **Hérités, sans réponse** : valeur 0,625 de la condition C52 (`c61fdf1`) ; lecture « P668, seule exception à P667 » ; suppression de la branche distante `claude/bold-maxwell-ptoa7q` (P663) ; liste de contournement du ruleset (#14) ; textes de Ball (#264) ; fenêtre du critère « sans réactivation » et ligne 17 de I1 (feuille de route, § 2).

Décisions non consignées : aucune (M54 et P702 à P704 sont dans la feuille de route, § 4). Commentaires d'issues proposés et non publiés : aucun ; sept ont été publiés le 30/12/2026, sur accord (#54, #89, #143, #155, #263, #322, #338). Les critères 2 et 8 de #338 sont à réécrire avant leur validation.

## 4. Renvois

- **PR #339** : tableaux des deux lots, décisions, réserves, escalades.
- **Fiche T3**, `docs/blocs/taux_et_anticipations.md` : tableau § 4, avis § 5 à § 7, décision § 8, suites § 9.
- **Issue de code** : #340.
- **Commits** : fiche `50826b8`, `d085997` ; décisions `ed0ac28` ; spécification `be0a8db`, `97a1bcf`, `dadeb51` ; corrections de la revue finale `79ebef2`, `fd736d6`, `975919a`, `2470546`, `a1c00f0`.
- **Feuille de route** : § 1 (ligne 22), § 2 (cadrage de la version 2), § 4 (M54, P702 à P704).

## 5. Skills, agents et workflows suggérés

- `architect` : point d'étape ; `architect-approfondi` avec Fable : ADR de #323, puis annotation de l'ADR 0014 pour #340.
- `coder`, puis `audit` : #340 ; `macro` valide, `monnaie` consulté.
- `monnaie-approfondi` : texte de la règle du creux, quand le mainteneur ouvrira cette décision.

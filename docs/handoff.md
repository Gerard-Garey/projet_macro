# Handoff — claude/j3-f2b-vitesses-arrivees (19 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `7389d31`, égale à `origin/claude/j3-f2b-vitesses-arrivees`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », sur le contenu de `5f9d8e4` (dernier commit de code ; `7389d31` ne touche que `docs/feuille-de-route.md`), mesurées par `coder` : unitaires 2 609 passed, 2 skipped, 2 xfailed ; invariants 1 059 passed, 3 skipped, 5 xfailed ; concordance et matrices « Aucun écart ».
>
> CI de `7389d31` : quatre jobs verts (Tests, Contrôles du dépôt, Concordance, Compilation).
>
> Sortie complète de `uv run python outils/mesures_longues.py --strict` sur `5f9d8e4` : identique à l'octet (`cmp`) à celles de `4bb5497` et de `e51d470`, SHA-256 interne `3f854ec39aad002db480b4fdd0268ff2da439cb7a7fedbc506fc8edb37f3d4c3`, code 0, 956 s.
>
> Fable : 0 sur 3.

## 1. Suite prévue

La branche est terminée : les rangs 0 à 9 sont faits (`docs/feuille-de-route.md` § 1, « État au 19/12/2026 (rangs 0 à 8 faits) »).

Ce qui reste :
1. Sortie du brouillon de la PR #265 par la session, dès que la CI est verte sur le commit du présent handoff et que `bash .claude/outils/controle_handoff.sh origin/claude/j3-f2b-vitesses-arrivees` rend le statut 0.
2. Fusion par le mainteneur, en commit de fusion.
3. Après la fusion :
   - vérifier que #256, #211, #252 et #114 sont fermées, et elles seules ;
   - point d'étape d'`architect` : placement de #267, report de la fiche de la ligne 16 dans l'historique, ouverture de la ligne 16 bis (#88, #111, #214), qui réemploie l'outil des mesures longues.

## 2. En cours, et pourquoi

Rien. Quelques points sont notés ici parce qu'ils ne sont écrits nulle part ailleurs :
- `allow_abbrev=False` (`81c5dc0`) refuse désormais toute abréviation d'option de `outils/mesures_longues.py`, et pas seulement celle de `--strict`. Aucun usage connu n'en dépend (grep d'`audit` sur `docs`, `.github`, `tests`, `outils`, `.claude`, `README.md`).
- La spécification ne dit pas ce que vaut κ quand une enveloppe est infinie ; l'outil en fait un arrêt sans verdict. `coder` a laissé à `docwriter` le choix de l'écrire, et rien n'est prévu.
- Le README ne cite pas la commande de `mesures_longues.py`, bien que la surface d'impact de `be5676c` l'ait prévu (signalé par `docwriter`).
- Pendant l'audit léger des mineurs, un agent a écrit par erreur `/err.txt` à la racine du conteneur, hors du dépôt. C'est sans effet, puisque le conteneur est éphémère.

## 3. En attente du mainteneur

- **Fusion de la PR #265**, une fois sortie du brouillon.
- **Propositions non créées**, consignées dans `docs/feuille-de-route.md` § 4, « Points ouverts au 19/12/2026 » :
  - deux issues de `docwriter` : (a) verser dans un outil les mesures de la propriété de #241 et de la nature de la paire de #252, publiées d'après des scripts hors dépôt (limite déclarée) ; (b) la mention « à remesurer au jalon J3 » de la marge conjointe, et les valeurs de maquette de la fiche 9 (spécification, l. ~3622) ;
  - proposition de `jeu` (PR #265, commentaire 7865932918) : étendre dans #54 les critères d'ouverture du levier de cible (part de l'effet permanent aux tours 120 et 720, absence de réglage dominant, affichage) ;
  - question d'`audit` : empreinte normalisée de la sortie de l'outil, dont le SHA-256 dépend de valeurs LAPACK (comme pour S1, P531).

Toutes les décisions de séance des 18 et 19/12/2026 sont consignées (P554 à P562, `7154f2c`, `e18be69`).

## 4. Renvois

- **PR #265**. Commentaires du 19/12/2026, dans l'ordre :
  - rang 5 : 7864273776 (`monnaie`), 7864334156 (`macro`) ;
  - rangs 3 et 4 : 7864525171 (`monnaie`), 7864570236 (`macro`), 7864571317 (erratum de session sur 7855744074) ;
  - visa : 7864595926 (P557 à P560) ;
  - rang 6 : 7864647133 et 7864651754 (bilans), 7865071898 (décisions P561 et P562) ;
  - rang 6 bis : 7865088902 ;
  - rang 7 : 7865932918 (`jeu`), 7865987970 (`monnaie`), 7866000416 (`macro`) ;
  - rang 7 bis : 7866066683 (`macro`) ;
  - rang 8 : 7866264775.
- **Corps de la PR** : `Closes #256`, `#211`, `#252` et `#114`, une ligne chacun ; les escalades y sont notées.
- **Issue créée le 19/12/2026** : #267 (clauses de I1 sans verdict : gain statique, période de la boucle combinée, ρ_b).
- **Commits de la branche** : `git log --oneline 805460d..7389d31`.
- **Feuille de route** : § 1 (états au 19/12/2026), § 4 (P554 à P562, points ouverts au 19/12/2026).

## 5. Skills, agents et workflows suggérés

- **Après la fusion** : `architect` pour le point d'étape et la ligne 16 bis.
- **Propositions de la rubrique 3, si le mainteneur les retient** : `docwriter` pour l'issue (b) ; `coder` → `audit` pour l'issue (a) ; `jeu` pour #54.

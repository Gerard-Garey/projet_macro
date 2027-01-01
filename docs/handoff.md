# Handoff — claude/dette-2 (1er janvier 2027, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `9f2db37` (dernier commit avant celui-ci), CI à cinq travaux verts ; seule annotation, la dépréciation connue de Node.js 20 (#332). Aucun agent ni commande en arrière-plan. Fable : 0 sur 3.
>
> **La republication du rang 6 est prête, vérifiée et NON commitée : sept grandeurs changées sont hors du tableau V2, donc hors du visa.** Elle est déposée dans la PR #346 (rubrique 2). Batteries sur `9f2db37` plus ce travail : unitaires 4 264 passés, 2 sautés, 13 échecs attendus ; invariants 1 279 passés, 4 échecs attendus ; coût, joué seul, 4 passés, 3 sautés ; concordance et matrices sans écart.

## 1. Suite prévue

1. **Demander au mainteneur son accord** sur les sept grandeurs hors du tableau V2 : [liste, commentaire de la PR #346](https://github.com/Gerard-Garey/projet_macro/pull/346#issuecomment-8293265154). Les faire relire d'abord par `macro` (mémoire du taux neutre, chômage, marge du domaine, #88, #195) : `docwriter` les a lues dans les sorties des outils, aucun expert ne les a relues.
2. Accord donné : reconstituer le paquet (rubrique 2), faire relire par `audit` le diff d'`outils/` et de `tests/`, puis un seul commit `docs: republication des valeurs sous le rappel de dette (#338)`, texte, littéraux et tests ensemble.
3. **Régénérer `tests/references/etat_stationnaire.txt`**, à pousser à la suite : la sortie du script imprime les valeurs publiées, donc change. Lancer la CI à la main (`workflow_dispatch` de `ci.yml`), écrire depuis le journal du travail « Tests » (`regenerer_references.py --ecrire-reference`), commit `tests:`. D'ici là, l'étape « Sortie du script d'état stationnaire » est rouge, ce qui est attendu. SHA-256 de la nouvelle sortie, déjà cité dans le texte : `360e1e14…` ; s'il diffère, corriger le texte.
4. Rang 7 : étape 2 de `docwriter` (rubrique 2), PDF, validation du diff de la spécification par `macro` et `monnaie`.
5. Rang 8 : revue finale complète, `/code-review`, handoff de fin de branche, sortie du brouillon ; après la fusion, point à mi-budget (P704).

## 2. En cours, et pourquoi

**Reconstituer la republication**, sur `9f2db37` suivi de ce seul handoff (reconstitution vérifiée à l'octet) :

```bash
d="$(mktemp -d)"   # hors du dépôt
for i in 8293265406 8293265696 8293265954 8293266205 8293266437; do
  gh api repos/gerard-garey/projet_macro/issues/comments/$i --jq .body | tr -d '\r' \
    | sed -n '/^```repub-b64$/,/^```$/p' | grep -v '^```'
done | tr -d '\n' | base64 -d > "$d/p.tar.xz"
sha256sum "$d/p.tar.xz"   # 49fe324373b55ad22962e34a8f350b7d170212c124f87a2574dde30a80982df8
tar -C "$d" -xJf "$d/p.tar.xz" && git apply "$d/republication.patch"
```

Le paquet contient aussi `textes_macro.md`, `textes_monnaie.md` (textes des experts pour la spécification et les fiches) et `plan_republication.md`. Si le conteneur est le même, l'arbre porte déjà ce travail.

**Écarts au simple littéral dans le paquet**, à juger avec l'étape 2 de la rubrique 1 :
- un chiffre sans objet (3,1204) retiré du relevé de la maquette, comme à la republication de #340 ; entrées d'`EXCLUS` alignées sur le texte ; deux motifs de `valeurs_liees.py` réécrits ;
- quatre fiches touchées (`finances_publiques`, `calibration`, `banque_centrale`, `investissement`), au lieu de la seule ligne C62 : les tests lisent ces lignes.

**À vérifier par les experts dans le texte republié** :
- `macro` : à 10 % et φ = 0, la méthode des racines ne corrobore plus le classement de la trajectoire ; seuil nouveau en λ_H (0,10 à 0,11 par an, régime de baisse) ;
- `monnaie` : S2 sous P767, coût de désinflation, T2 et T2′, CT-9.

**Étape 2 de `docwriter`, non commencée** :
- encadré de portée du bloc 9, `sec:finances_publiques-stationnaire`, mentions « non codé » ou « à venir », résolveur et dette visée, table de calibration, exemptions de conversion, phrase du rapport et message « un quart ou plus », règle d'horizon P767, pistes écartées, `sec:changements-v3x`, décomptes ;
- README : l. 65 (maison des formes stationnaires) et liste des outils (`rappel_de_dette.py`) ;
- fiches : T2, § 11 (résultats) ; annotations de `monnaie` (fiches `finances_publiques` et `banque_centrale`) ; `finances_publiques`, fin du § 7, annotation du 30/12/2026 aux chiffres périmés ;
- PDF versionné : non recompilé. Le texte du paquet compile (XeLaTeX, code 0, 563 pages, relevé de `docwriter` avant l'ajout de l'empreinte de #88).

**Relevé, écrit nulle part ailleurs** :
- les derniers tests préparés (`2150a86` : gardes du critère 8, double lecture, bornes figées des plages) corrigent un constat majeur d'`audit`, mais n'ont pas été relus par lui ;
- `ratio_de_sacrifice.py --strict` affiche « λ retenu 3.3 : non tenu » sans dire que la règle est non concluante : libellé à corriger, commit `code:` à part ; 3,3 n'est pas un candidat (P688) ;
- l'en-tête de `test_plage_des_leviers.py` parle encore d'un échec attendu ;
- le noyau seul a été mesuré à 0,3461 puis 0,5225 ms en CI sur deux machines, code inchangé (repère 0,5, non bloquant) ;
- la feuille de route est à 24 octets de son plafond de 60 000 : tout ajout demande un allègement ;
- non remesurés avec le rappel : tableau V2, § 6, et quelques sondes hors dépôt (l. 3877, 4409, 4589, 4867, 4927 et 4953 du texte à `9f2db37`), à dater « avant le rappel de dette ».

## 3. En attente du mainteneur

- **Accord sur les sept grandeurs hors du tableau V2.** En clair : en republiant, on a trouvé sept autres chiffres périmés par le même mécanisme, que le tableau visé n'avait pas relevés. Aucun ne change un verdict, d'après `docwriter` (supposé, à confirmer par `macro`).
- Branche de #347 (rejuger ζ) : au point à mi-budget ; la branche 5 est proposée.
- #89 : épargne au-delà d'une dette nulle dans un score ; branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663) ; autres points : feuille de route, § 4.

Les décisions prises en séance sont consignées : P765 à P768.

## 4. Renvois

- **PR #346** : rangs, escalades, tableaux V1 et V2, paquet de la republication, bilan du journal des agents.
- **Fiche T2**, `docs/blocs/fermeture_budgetaire.md`, § 11 : critères, règle d'horizon P767.
- **Commits** : rang 5, `e25dd76` à `f5c7b80` ; rang 6, `f418061` à `7d836b6` ; visas, `18844fb` et `9f2db37`.
- **Issues** : #338 et #348 (périmètre), #322 (λ_e, critère 8), #347, #80, #89, #266.
- Un hook de fin de tour demande de commiter tout travail en cours : sans accord sur les sept grandeurs, `CLAUDE.md` l'interdit.

## 5. Skills, agents et workflows suggérés

- `macro-approfondi` : les sept grandeurs, puis le diff de la spécification avec `monnaie-approfondi`.
- `audit` : diff de la republication et `2150a86` ; puis revue finale, avec `/code-review`, `app-review` et `jeu`.
- `architect` : consigner l'accord, tenir la feuille de route.
- `docwriter` et le skill `compiler-doc` : étape 2.

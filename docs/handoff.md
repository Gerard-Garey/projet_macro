# Handoff — claude/dette-2 (1er janvier 2027, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `fda45bd` (dernier commit avant celui-ci), CI à cinq travaux verts ; seule annotation, la dépréciation connue de Node.js 20 (#332). Aucun agent ni commande en arrière-plan. Fable : 0 sur 3.
>
> **Le rang 5 (rappel de dette) est codé, audité « commitable après visa », et NON commité : il attend le visa V1.** Il est déposé dans la PR #346 (rubrique 2). Batteries sur `fda45bd` plus ce travail : unitaires 4 191 passés, 2 sautés, 49 échecs attendus ; concordance et matrices sans écart ; invariants 1 267 passés, 3 sautés, 10 échecs attendus, avant les derniers ajouts de texte, puis quatre fichiers d'invariants relancés (133 passés, 1 échec attendu).

## 1. Suite prévue

1. **Demander le visa V1** au mainteneur, au vu du tableau : [commentaire de la PR #346](https://github.com/Gerard-Garey/projet_macro/pull/346#issuecomment-8287996903). Rien ne se commite avant.
2. Visa donné : reconstituer le travail (rubrique 2), remplacer « visa V1 attendu » (feuille de route, fiche T5, annotations), puis commiter et **pousser ensemble** :
   - `code: rappel de dette dans l'impôt des ménages, Dette-2 (#338)` : `src/`, `outils/`, sans #348, avec le tableau V1 ;
   - `code: libellés des marges du Trésor exacts sans dette (#348)` : `348.patch` seul ;
   - `docs:` spécification, les deux équations ; puis `docs:` annotations des ADR 0015 et 0022 et des fiches `banque_centrale` et `finances_publiques` ;
   - `tests: critères 2 (b), 7 (c), 10, 11 et 12 de Dette-2, CT-9 non tenu et CT-9′ (#338, #89, #322)`.
3. Rang 5 bis, par la session : références `test_zero.json` et `etat_stationnaire.txt` depuis le journal de la CI ; nouveau fichier d'empreintes, avec `ci.yml` et le README (`--phi-b` ; CT-2 et J1 de `releve_titres.py --comparer` sortent « non tenus »). D'ici là, le travail « Empreintes des bancs » est rouge, ce qui est attendu.
4. Rang 6 : outil `outils/rappel_de_dette.py`, critères restants et critères antérieurs à rejouer (fiche T2, § 11), phrase du rapport, republication, visa V2.

## 2. En cours, et pourquoi

**Reconstituer le rang 5**, sur `fda45bd` suivi de ce seul handoff (reconstitution vérifiée à l'octet ; `rang5.patch` : SHA-256 `ab638e1a…`) :

```bash
d="$(mktemp -d)"   # hors du dépôt
for i in 8287997200 8287997438 8287997688; do
  gh api repos/gerard-garey/projet_macro/issues/comments/$i --jq .body | tr -d '\r' \
    | sed -n '/^```rang5-b64$/,/^```$/p' | grep -v '^```'
done | tr -d '\n' | base64 -d > "$d/rang5.tar.xz"
sha256sum "$d/rang5.tar.xz"   # f75fdba8491eb3b14ab96b627cfcf61f05aa8e4c9a9f249a8cfc8d29c2b59c14
tar -C "$d" -xJf "$d/rang5.tar.xz" && git apply "$d/rang5.patch"
```

Le paquet contient aussi `348.patch` (à retirer par `git apply -R`, puis à remettre, pour séparer les deux commits `code:`), `tableau_V1.md` avec ses annexes, le premier rapport de `coder` et ceux d'`audit`, de `macro` et de `monnaie` (`*_rang5.md`). Les défauts que ces rapports signalent sont corrigés par la reprise, sauf ce qui suit.

**La reprise `coder` → `audit` du rang 5 est consommée** : une seconde demande l'accord du mainteneur.

**Mesuré ou relevé, écrit nulle part ailleurs** :
- `mesures_longues.py --strict` refuse de mesurer tant que `H_DECLARES` n'est pas relu (5 350 déclaré, 20 demi-vies = 4 594,68 pas) : à faire avant le critère 4.
- Critère 15 : tenu sur les cinq configurations (résultat brut de `coder`, verdict au rang 6).
- Hausse de 4 points répétée ou en série, avec le rappel : plus bas taux directeur à 0,10 % (sonde de `monnaie`), contre 0,21 % avant. La borne de 4 points devrait tenir. Si ce taux devenait négatif, la question au mainteneur est prête dans `monnaie_rang5.md`, « Retour ».
- Message de retrait : plus petite part effacée mesurée, 0,314 sur les écarts +4, −1 et −3. La règle P762 donnerait « un quart ou plus » ; à remesurer avec les six écarts.
- `COURBE_PUBLIEE` (λ_e) n'est pas remesurée par `--grille` : les marques du critère 8, côté unitaires, se posent alors.
- Les marques d'échec attendu qui renvoient à #338 doivent toutes avoir disparu avant la fusion.
- Défauts mineurs d'`audit` laissés : le tableau V1 ne remesure pas les écarts de production et de prix de CT-9 (tours 81, 93 et 240) ; la liste `CHARGEMENTS` de `test_outils_sans_pytest.py` est tenue à la main, et le nouvel outil devra y entrer s'il charge un module de test.

**Pour `docwriter`, rang 7** :
- passages à récrire par `monnaie` : `monnaie_rang5.md`, § 1 et 2, avec le texte proposé ; l. 4048 et 4251 (T2) et 4380 (« sept cas », désormais six) de la spécification ;
- énoncés devenus faux : encadré de portée du bloc 9 et `sec:finances_publiques-stationnaire` (« aucune règle visant la dette ») ; mentions « non codé » ou « à venir » (`sec:menages-plan`, `sec:calibration`, `sec:ecartees`, `sec:banque_centrale-conditions`, `sec:changements-v3x`) ;
- résolveur : forme corrective, `D_bar`, `T_rap`, portée de `marge_d_unicite` ; exemptions de « conversion unique » (l. 192) ;
- `README.md` l. 65 et, par `architect`, `CONTEXT.md` l. 129 : la « seule maison » des formes stationnaires n'est plus `scenarios/stationnaire.py` ;
- fiche `finances_publiques`, § 9.6, ligne C62 (0,483 → 0,246 ; 124 → 618 tours) : liée au relevé, à changer dans le commit de republication ;
- `macro` relit les deux encadrés nouveaux, dont « peut rendre l'impôt négatif », lu sur la formule et non simulé.

## 3. En attente du mainteneur

- **Visa V1** (rang 5). En clair : sans choc, rien ne change ; après un choc budgétaire, le taux d'arrivée bouge environ deux fois moins et les plages des leviers s'élargissent ; en contrepartie, une désinflation coûte 3,18 % d'une année de production par point d'inflation, contre 2,86 avant et 2,92 au plus (P761 : continuer), et l'effet sur les prix d'une hausse de taux passagère dure davantage.
- **Trois précisions d'`architect`** sur P756, signalées sans réponse à ce jour : domaine de φ_b de 0 à n_a ; existence de l'état d'équilibre jugée sans le rappel ; mesure (α) de #80 rappel compris. Le code les suit.
- Branche de #347 (rejuger ζ) : au point à mi-budget ; la branche 5 est proposée.
- #89 : épargne au-delà d'une dette nulle dans un score ; branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663) ; autres points : feuille de route, § 4.

Toutes les décisions prises en séance sont consignées : P755 à P764.

## 4. Renvois

- **PR #346** : rangs, escalades et relances, choix techniques, tableau V1, paquet du rang 5.
- **Fiche T2**, `docs/blocs/fermeture_budgetaire.md`, § 11 : treize critères, liste fermée. **Fiche T5**, § 2.2 et 9.1 : CT-9 et CT-9′.
- **ADR** 0014, 0015 et 0022, annotations du 01/01/2027 : contrat du code.
- **Commits** : `6af3758` et `a01fedd` (décisions, ADR), `993c230` et `057faa4` (critères), `9da2ac2` et `205bfea` (rang 4), `fda45bd` (P763, P764).
- **Issues** : #338 et #348 (périmètre), #347 (ζ, créée le 01/01/2027), #322, #89, #80.
- Un hook de fin de tour demande de commiter tout travail en cours : sans visa, `CLAUDE.md` l'interdit.

## 5. Skills, agents et workflows suggérés

- `architect` : consigner le visa V1.
- `coder` (effort `high`), puis `audit` : rang 6 ; `macro-approfondi` et `monnaie-approfondi` pour les verdicts ; `jeu` et `app-review` pour la phrase du rapport.
- `docwriter` et le skill `compiler-doc` : rang 7.

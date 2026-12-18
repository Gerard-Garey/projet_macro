# Handoff — claude/j3-f2b-vitesses-arrivees (18 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `4bb5497`, égale à `origin/claude/j3-f2b-vitesses-arrivees`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes » :
> - mesurées par `coder` sur l'arbre de travail commité tel quel en `be5676c` et `4bb5497` : unitaires 2 603 passed, 2 skipped, 2 xfailed ; invariants 1 059 passed, 3 skipped, 5 xfailed ; concordance et matrices « Aucun écart » ;
> - non relancées par la session sur `4bb5497` ; la CI les couvre.
>
> CI de `4bb5497` : quatre jobs verts (Tests, Contrôles du dépôt, Concordance, Compilation). `be5676c` n'a pas de CI propre : il a été poussé avec `4bb5497`.
>
> Fable : 0 sur 3.

## 1. Suite prévue

La ligne 16 en est aux rangs 3 et 4. L'essai complet à H a été exécuté et ses résultats publiés dans la PR #265 (commentaire 7855744074). Il n'est ni lu par les experts, ni visé, ni commité.

**Première action** : lancer en parallèle deux lectures de la sortie de l'essai :
- `macro-approfondi` pour S2 et les lignes (s) de I1 ;
- `monnaie-approfondi` pour E-8b et le palier de C46.

La sortie n'existe plus hors du conteneur. Pour qu'ils la lisent, la régénérer d'abord sur `4bb5497` (environ 17 min sur un processus) :

```bash
uv run python outils/mesures_longues.py --strict > sortie.txt
```

La dernière ligne doit redonner le SHA-256 `3f854ec3…f3d4c3`, et le code de sortie doit être 0. Un SHA différent est un écart de reproductibilité : le rapporter avant tout.

**Ensuite** :
1. établir le tableau avant / après des rangs 3 et 4, à partir des commentaires 7850363566 (§ 2) et 7850883812 :
   - horizons republiés : ~~5 450~~ 4 656 pas et ~~11 167~~ 6 298 pas ;
   - verdict nouveau de S2 : « tenu » ;
   - E-8b : ligne « classement sur 2 400 pas, ancien critère : dérive continue (λ_e = 0,2) → nouveau palier (λ_e = 2,5), cause λ_e » (P547), et classement à H « nouveau palier », ē(H) = +0,740110 point ;
2. soumettre le tableau au **visa du mainteneur** : le verdict de S2 est un résultat final ;
3. une fois visé, consigner (par `architect`) et publier le verdict en commentaire daté de la PR.

**Rangs suivants**, selon le plan de `docs/feuille-de-route.md` § 1 :
- 5 : #252, réserve (c) remesurée à λ_e = 2,5 ;
- 6 : bilan de I1 et fermeture éventuelle de #114 ; la ligne 8-9 (s) est tenue sur toutes les branches ;
- 6 bis : mesures « après » ;
- 7 : passage unique de `docwriter` ;
- 7 bis : fiches ;
- 8 : revue finale ;
- 9 : consignation et handoff de fin de branche.

## 2. En cours, et pourquoi

**Essai à H, mesuré mais non visé** (détail : commentaire 7855744074).
- Sur S2 :
  - à π̄ = 2 % : `VERDICT S2 (π̄ = 2 %) : tenu` ;
  - aux trois π̄ (273 trajectoires) : 9 437 statuts, tous « tenu » ; aucun arrêt, aucun événement de C1 ; B19 et l'identité de C46 tenues partout.
- Sur E-8b : classe « nouveau palier », arrivée atteinte (|ē(H) − ē(H′)| = 1,661e−7 ≤ 1e−6), κ = 1,0018.
- Rien n'est commité : seuls les outils et les tests le sont. Les résultats entrent au rang 7 par `docwriter`, après visa.

**Trois mineurs d'`audit` reportés** (commentaire 7855021510). La reprise unique de `coder` est épuisée (principe 4 des workflows), donc ils demandent un nouveau passage `coder` → `audit` dans la branche, avant la revue finale. Aucun ne change de résultat en régime nominal :
1. dans E-8b, une valeur NaN est classée « dérive continue » au lieu d'un arrêt (`outils/mesures_longues.py`, `classer_e8b` et `statut_e8b`) ;
2. avec `--strict`, un refus de sélection sort avec le code 1, qui est réservé à « non tenu » ; `--pi abc` lève une `ValueError` ;
3. un choc non exécuté au π̄ demandé (π\* à 0 ou 10 %) est retiré sans message.

**Questions ouvertes, sans décision** :
- Empreinte normalisée de la sortie de l'outil, demandée par `audit` : la sortie contient des valeurs issues de LAPACK, comme pour S1 (P531). À traiter au rang 6 bis.
- Identité de C46 relative à |Δr̂\*/a_I|, point soulevé par `coder` : si Δr̂\* = 0 exactement, un résidu d'arrondi la ferait échouer. Le cas est sans objet sous (Gp), où Δr̂\* ≈ 7e−3. À signaler à `monnaie`.

**Écarts de forme au plan** :
- l'essai a été lancé sans relecture préalable par les experts : seule son exécution a été demandée par le mainteneur (« Continue ») ;
- une première tentative a échoué parce que `/usr/bin/time` est absent du conteneur ; rien n'a été exécuté lors de cette tentative.

## 3. En attente du mainteneur

- **Visa des rangs 3 et 4** : verdict de S2 « tenu », classement de E-8b et palier de C46, avec le tableau avant / après à établir (rubrique 1).
- **Décisions de séance du 18/12/2026 non encore consignées par `architect`**. Leur texte exact est dans le commentaire 7854476242 de la PR #265 :
  1. la période P est lue sur toutes les lectures du max qui fixe t½ ;
  2. la ligne 8-9 (s) est jugée sous (Gp) avec den = 0,01 et d < 1e−3, et publiée hors du verdict de S2 ;
  3. un échec de l'identité exacte de C46 entre dans le verdict de S2 et dans `--strict`, comme B19 (avis de `monnaie` ; `macro` proposait l'inverse).

  Ce sont les prochains numéros après P553. Les consigner au prochain passage d'`architect`, avec la mention « relatif à la reprise du rang 2 (`be5676c`) ».

Les décisions P535 à P553 sont consignées dans `docs/feuille-de-route.md` § 4.

## 4. Renvois

- **PR #265** (brouillon), commentaires dans l'ordre :

  | Rang ou objet | Commentaires |
  |---|---|
  | Rangs 1 et 1 bis | 7850363566 (`macro`), 7850243128 (`monnaie`) |
  | Consultations croisées et décisions | 7850883812 |
  | Règle de validité | 7851300999, 7851558160, 7851801540, 7853055499 (sorties d'essais) |
  | Décisions sur la règle | 7852923628 (deux colonnes de H) |
  | Relectures du rang 2 et décisions | 7854476242 |
  | Rang 2 fait, mineurs reportés | 7855021510 |
  | Essai à H | 7855744074 |

- **Issues créées le 18/12/2026** : #261 à #264 (N-a à N-d ; #261 et #262 en J3-g2a) et #266 (point fixe à taux tenu, après #263).
- **Commits de la branche** : `git log --oneline 805460d..4bb5497`, 6 commits :
  - 4 `docs:` (`a11bd9c`, `291adb7`, `cd17821`, `6a7ecb1`) ;
  - 1 `code:` (`be5676c`) ;
  - 1 `tests:` (`4bb5497`).
- **Feuille de route** : § 1 (plan de la ligne 16, états au 18/12/2026), § 4 (P535 à P553, points ouverts).
- **Escalades** : aucune consultation Fable. Les fiches `-approfondi` sont le départ prévu par la matrice (`docs/agents/routage.md`, § 3). Reprise unique de `coder` au rang 2.

## 5. Skills, agents et workflows suggérés

- **Lecture de l'essai** : `macro-approfondi` (S2, I1) et `monnaie-approfondi` (E-8b, C46), en parallèle, sur la sortie régénérée.
- **Consignation** des trois décisions de la rubrique 3, puis des visas : `architect`.
- **Mineurs reportés** : `coder` → `audit`, ou le workflow `circuit-technique` sur commande explicite du mainteneur.
- **Rang 5 (#252)** : `macro`.
- **Rang 7** : `docwriter`, un seul passage, à partir des surfaces d'impact du message de `be5676c`.
- **Rang 8** : `audit` (revue finale) et `/code-review`.

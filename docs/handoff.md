# Handoff — claude/j3-g2a1-outils-des-mesures (20 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `d8cb186`, égale à `origin/claude/j3-g2a1-outils-des-mesures`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », lancées par la session sur `d8cb186` :
> - unitaires : 2 687 passed, 2 skipped, 5 xfailed ;
> - invariants : 1 063 passed, 3 skipped, 5 xfailed ;
> - concordance et matrices : « Aucun écart ».
>
> Les deux xfailed unitaires de plus qu'à `bef5b22` sont les deux échecs attendus stricts de #270 (R1 et D1), à lever dans cette branche (rubrique 1).
>
> CI de `d8cb186`, relevée au moment de la rédaction : Contrôles du dépôt, Compilation de la spécification et Concordance au vert ; **Tests en cours** (non conclu). À vérifier en premier.
>
> Fable : 0 sur 3.

## 1. Suite prévue

Ligne 16 ter, J3-g2a1 « outils des mesures » ; PR brouillon #276. Les rangs 0 à 4 sont faits (`docs/feuille-de-route.md`, § 1, plan ; corps de la PR #276 pour le détail) :
- rang 0 : `3779f39` ;
- #274 : `ec763ed`, `00e440b` ;
- #271 : `73caa4c`, `a2da669` ;
- #270 : `742e3b5`, `615cd21` ;
- #261 : `fad1f02`, `d8cb186`.

Première action : vérifier la CI de `d8cb186`, puis soumettre à `monnaie` les questions Q1 à Q3 de #261 (rubrique 3), car la réponse à Q1 fixe une phrase que `docwriter` doit écrire.

Ensuite, dans l'ordre du plan :

1. **Rang 5, `docwriter`**, passage unique (règle 9), un commit `docs:` par issue, dans l'ordre #274, #271, #270, #261. Il part des surfaces d'impact listées dans les commits `code:` de la branche :
   - **#274** : republier l'empreinte `bbcb8535…` → `08c732ba…` (spécification, verdict de #88, l. ~4260 et ~4277 ; fiche 9, l. ~1036). L'empreinte `d024a746…` → `73081702…` est à republier dans #272, #274 et l'ADR 0008 (l. ~299).
   - **#271** : critère S2, l. ~4190. La sortie a 16 124 lignes ; l'avant-dernière est le SHA brut `3f854ec3…`, la dernière l'empreinte normalisée `2e0510d4…` avec sa règle R271. Préciser que les lignes « t½/κ (κ < 0,7 … », dont « max 45157.54 pas », ne sont couvertes à leur précision imprimée que par l'empreinte brute (amendement 1 de `macro`).
   - **#270** :
     - remplacer « script(s) … non versé(s) au dépôt, limite déclarée » par la commande `uv run python outils/mesures_publiees_241_252.py --groupe a|b`, aux l. ~3178, ~4119, ~4121-4135 et ~224 ;
     - l. ~4119 : barrer « juste » dans « subsiste juste sous elle » et nommer les quatre exceptions (η_r ×2 à 0 et 2 %, deux régimes : une racine réelle positive s'intercale, en module, 0,99678 et 0,99618 ; la paire est alors la troisième racine) ; lecture A, écarts inchangés ;
     - l. ~4134 : la phrase de λ_e = 2,7 devient « identiques à deux décimales, sauf les élasticités de l'amortissement (0,61) et de l'amortissement relatif ξ_Λ (0,59) à η_r », avec « (élasticités à λ_e : 0,004 et −0,010 à λ_e = 2,7) » ;
     - adosser la phrase « poids du capital croissant avec η_r et décroissant avec ζ » au critère de `macro` (D2, tenu dans les 10 lectures) ;
     - mettre `README.md` à jour (commandes des outils).
   - **#261** :
     - l. ~3841 : la commande sans option produit les trois valeurs de la lecture D, et `--grille` le λ retenu (2,4) ;
     - reformuler « au plus 0,0156 point » : 0,015627 est mesuré à λ_e = 2,5 (Q3) ;
     - phrase de la règle D5 (P472) : c'est la position de la racine par rapport à la fenêtre qui décide, non son absence ;
     - décompte des valeurs liées au texte de l'outil : 4 → 7 ;
     - raison du plateau de P533, selon la réponse de `monnaie` à Q1.
2. **Séquence visée par le mainteneur (20/12/2026) pour lever les deux échecs attendus de #270**, juste après le commit `docs:` de #270 : un commit `code:` met à jour, dans `outils/mesures_publiees_241_252.py`, `PUBLIE_RACINE_SUIVANTE` (→ `"16 lectures sur 20 ; exceptions : eta_r ×2 à 0 % et 2 %, deux régimes"`) et `PUBLIE_SAUF_2_7` (→ `"σ_Λ à eta_r, ξ_Λ à eta_r"`). La batterie est rouge à ce seul commit. Un commit `tests:` le suit immédiatement et retire les deux marques (`test_controle_de_la_racine_suivante`, `test_enonce_des_elasticites_a_lambda_e_2_7`). Les trois commits sont poussés ensemble. P242 ne couvre pas ces deux littéraux, d'où cette séquence.
3. **Validation** du diff de la spécification par `macro` (#274, #271, groupe (a) de #270) et `monnaie` (groupe (b) de #270, #261).
4. **Rang 6** : revue finale complète d'`audit` sur `git diff main...HEAD` (règle 10), puis `/code-review`. À y traiter, les mineurs laissés en cours de branche :
   - #270, m1 : aucun test ne contrôle le décompte en présence de lignes d'information (mutation `compares = list(chiffres)` survivante) ;
   - #270, m2 : une valeur non finie dans une ligne d'information passe sans alerte (`MesureRefusee` à ajouter) ; la docstring de `test_racines_intercalees_et_poids_du_capital` dit encore « partie réelle » au lieu de « module » ;
   - #261, m1 : la règle « dernier pic avant t_c » de `pic_d` n'est pas testée (mutation « premier pic » survivante) ; ajouter un test à deux bosses ;
   - #261, m2 : identifiants `[0]` à `[6]` du test paramétré des valeurs liées ; `ids=` statiques possibles.
5. **Rang 7** :
   - consignation par `architect` dans `docs/feuille-de-route.md` des décisions de séance du 20/12/2026 (rubrique 3) ;
   - handoff de fin de branche, `controle_handoff.sh`, CI, sortie du brouillon ;
   - après la fusion, vérifier que #274, #271, #270 et #261 sont fermées, et elles seules.

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Pistes et faits qui ne sont écrits nulle part ailleurs :
- **Incident de `.venv`** : lancer `uv run` depuis une copie du dépôt (`git archive` dans le scratchpad) réinstalle le paquet `nations` du `.venv` partagé vers la copie. C'est arrivé une fois au rang 1, réparé par `uv sync --frozen --reinstall-package nations`. Depuis, chaque brief d'agent interdit `uv run` hors du dépôt : mutations dans une copie `mktemp -d` par `.venv/bin/python -m pytest`.
- **Écriture accidentelle d'un auditeur** au rang 2 : une chaîne `rsync … && cd $D` a échoué faute de `rsync`, et les `sed` de mutation ont touché `outils/mesures_longues.py` dans le dépôt. Remis en état et vérifié (empreinte `2e0510d4…` recalculée, diff relu par `coder`). Depuis, les briefs d'`audit` exigent `git status` et `sha256sum` avant et après.
- **`mesures_longues.py --strict`** dure environ 15 min. Les mesures des rangs 2 et 3 s'appuient sur des sorties conservées hors dépôt, perdues avec le conteneur : `ml_stdout.txt`, 16 123 lignes, SHA brut `3f854ec3…`. Pour la remesurer, relancer la commande (environ 900 s).
- **Empreintes publiées par la branche** (à citer par `docwriter`) :
  - `trajectoires_apres_choc.py --strict`, normalisée : `08c732ba5906d55b41f3a44e0aee88c187d7912195977ea345eb93fc7b61c01c` ;
  - `mesures_de_linearisation.py --strict`, normalisée : `73081702a1e82d2862af8fa7c5c359f0d3000eb2f3cbe82aa08d92cbd367df29` ;
  - `mesures_longues.py --strict`, normalisée : `2e0510d4c88ef1f4eee89ec91f2356f9047aa8f7c4e3b3069482e9455714fa09` (brut inchangé, `3f854ec3…`) ;
  - `mesures_publiees_241_252.py` : SHA interne `4e2e7705b5f084839ad11f0eaab4762a89623b94600ca6bd01d34b0ccdba5018`, normalisée `9a4f65be8175f22811e9218b7297c9d3c7fbafaa1ffc6ee74380282809f49f1a`. Ces deux valeurs changeront avec le commit `code:` de la séquence de la rubrique 1, point 2 : les remesurer après.
- **Marge étroite** (remarque d'`audit`, #261) : la lecture D à λ_e = 2,4 mesure 2,882359 pour 2,8824 publié, soit une marge de 9·10⁻⁶ sur le seuil d'arrondi. C'est le premier cas qui basculerait.

## 3. En attente du mainteneur

**Décisions de séance du 20/12/2026, non consignées dans `docs/feuille-de-route.md`** (seules P583 et P584 le sont, au rang 0, `3779f39`). Elles figurent dans le corps de la PR #276. La source est la réponse du mainteneur en séance, par questionnaire, le 20/12/2026 :
- **P585** : #275 placée en J3-g2a2, avec #262 et #207 (« Oui et lancer rang 1 »).
- **P586** : visa du tableau avant / après de #274 (« Viser et commiter »).
- **#271** : règle R271 de `monnaie` visée après consultation de `macro` (« Consulter macro puis viser »). Les amendements de `macro` ne touchent ni le calcul ni l'empreinte.
- **P569, portée** : P569 vise aussi les grandeurs issues de LAPACK des outils de la ligne 16 bis. L'issue #277 a été créée sur accord.
- **Racine de C51 refusée par le contrôle de domaine** : elle prend le libellé « … ; refusée par le contrôle de domaine ; non classée ». L'issue #278 a été créée sur accord.
- **#270, pilotage** : groupe (a) piloté par `macro`, avec `monnaie` consulté pour r̂* ; groupe (b) piloté par `monnaie`, avec `macro` consulté pour la « Nature de la paire ».
- **#270, périmètre et lecture** : les chiffres de la « Nature de la paire » sont inclus, et 4,2·10⁻¹⁰ se lit en absolu, |U − U^eq|.
- **#270, D1** : mesurer λ_e = 2,7 et corriger la phrase. La précision « 0,004 et −0,010 à λ_e = 2,7 » est ajoutée.
- **#270, D2** : le critère de `macro` pour le « poids du capital » est fixé avant l'essai.
- **#270, R1** : lecture A, avec correction prospective de « juste sous elle ». Pas d'issue dédiée : l'échec attendu est levé dans la branche. Une seconde reprise ciblée de `coder` est autorisée, au-delà du plafond d'une reprise.
- **#270, séquence** : la séquence `docs:` → `code:` → `tests:` de la rubrique 1, point 2, est visée.
- **#261** : les trois valeurs de la lecture D sont liées au texte ; le λ retenu est produit par `--grille`, sans liaison. Pour D5, le texte et la docstring sont alignés sur le code, qui reste inchangé.

**Questions de fond ouvertes, pour `monnaie` (pilote de #261), puis le mainteneur si un texte publié change :**
- **Q1, plateau de P533.** Sur le banc, TI_{−13} = x_stat exactement, car le glissement du pas 0 vaut x_stat et le choc n'entre dans les prix qu'au pas 1. Le plateau va donc jusqu'au pas −13, et non −14 comme le suppose la raison de P533. La clause « TI_{−13} ≠ x_stat » n'a pas été codée : elle aurait refusé toutes les mesures. La valeur du pic de la lecture C (x_stat) ne change pas ; seul l'ancrage de la droite est en jeu. Trois options :
  - supprimer la clause ;
  - la remplacer par TI_{−12} ≠ x_stat ;
  - rouvrir la datation du pic de la lecture C.
- **Q2.** Le contrôle du plateau retenu ([−27 ; −14]) est vrai par construction. Un contrôle réel comparerait les glissements x_s, s ∈ [−12 ; −1], à x_stat, avec une tolérance déclarée (écart mesuré de 2,9·10⁻¹³ point). Faut-il ce contrôle ?
- **Q3.** « Au plus 0,0156 point » est publié, alors que 0,015627 est mesuré à λ_e = 2,5. L'écart s'arrondit à 0,0156, mais « au plus » est légèrement faux. Reformulation à confier à `docwriter`.

Questions déjà instruites par un expert, sans décision du mainteneur :
- **#270, D1** : `audit` demande si « écart au plus 1e−3 » serait plus juste que « identiques à deux décimales sauf ». C'est un effet de seuil d'arrondi, pas une fragilité.
- **#261, creux ex-æquo** : deux minima voisins égaux ne forment pas de creux local (inégalité stricte), ce qui renvoie au repli. Cette lecture de la lettre de Ball est documentée sans être tranchée.

## 4. Renvois

- **PR #276** : corps (décisions, résultats modifiés, escalades et reprises).
- **Feuille de route** : § 1 (fiche de la ligne 16 ter, plan des rangs 0 à 7) ; § 4 (P583, P584 ; P585, P586 en points ouverts à mettre à jour) ; historique, partie L (ligne 16 bis à sa fusion).
- **Issues créées dans la séance** : #277 (empreinte normalisée des grandeurs LAPACK des outils de la ligne 16 bis), #278 (libellé de la racine refusée par le contrôle de domaine).
- **Commits de la séance** : `git log --oneline bef5b22..d8cb186`.
- **Handoff précédent** : `cd2a6ff` (fin de la ligne 16 bis).

## 5. Skills, agents et workflows suggérés

- `monnaie` : Q1 à Q3 de #261, puis validation du diff de la spécification pour le groupe (b) de #270 et pour #261.
- `macro` : validation du diff de la spécification pour #274, #271 et le groupe (a) de #270.
- `docwriter` : passage unique du rang 5, suivi de la séquence `code:` → `tests:` de #270.
- `audit`, puis `/code-review` : revue finale du rang 6.
- `architect` : consignation du rang 7.
- Toute mutation d'agent : copie `mktemp -d` et `.venv/bin/python -m pytest`, jamais `uv run` hors du dépôt (rubrique 2).

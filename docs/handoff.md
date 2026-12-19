# Handoff — claude/j3-f2c-trajectoires-republiees (19 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `4a14036`, égale à `origin/claude/j3-f2c-trajectoires-republiees`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », lancées par la session sur `4a14036` :
> - unitaires : 2 651 passed, 2 skipped, 3 xfailed (deux de #80, un de #272) ;
> - invariants : 1 060 passed, 3 skipped, 5 xfailed ;
> - concordance et matrices : « Aucun écart ».
>
> CI de `4a14036` : quatre contrôles verts ; « Tests » en 11 min 50 s (23:29:40 → 23:41:30 UTC).
>
> Fable : 1 sur 3 (lecture de ρ_b, demandée par le mainteneur).

## 1. Suite prévue

Les rangs 0 à 7 bis sont faits. Il reste les rangs 8 et 9 (`docs/feuille-de-route.md` § 1).

1. **Rang 8 : revue finale complète** (règle 10) du `git diff main...HEAD` entier, par `audit`, puis `/code-review`. `app-review` n'est pas déclenché. Chaque correction est revue sur son propre diff.
2. **Rang 9 : consignation par `architect`.** Elle comprend :
   - les décisions de séance listées en rubrique 3 (P571 et suivantes) et celles que le mainteneur prendra sur les points ouverts ;
   - la ligne de la feuille de route « Fable 1 sur 3 » ;
   - les issues nées dans la branche (#269 à #274) ;
   - les relances du rang 7, reportées dans le corps de la PR #268.

   Viennent ensuite le handoff de fin de branche, `controle_handoff.sh`, la CI, puis la sortie du brouillon. Après la fusion, vérifier que #88, #111, #214 et #267 sont fermées, et elles seules.

Première action : faire trancher par le mainteneur les points de la rubrique 3 qui peuvent changer un texte de la branche (points 1 à 4), puis lancer le rang 8.

## 2. En cours, et pourquoi

Rien n'est engagé sans commit. Ce qui suit n'est écrit nulle part ailleurs.

**Rang 7, ordre réel des commits.** `docwriter` a fait un seul passage, issue par issue :
- `fe61961` (#88), `b3b1e42` (#111), `8049e41` (#267), `a6dffc5` (#214) ;
- corrections de validation, une par issue : `fa40efa`, `de96484`, `f731602`, `48a548b`. Le PDF n'est recompilé qu'au dernier de ces commits.

Deux commits `tests:` s'y insèrent :
- `7e21e71` : option (a) de #214. Le mainteneur l'avait décidée (commentaire 7870695194), mais elle n'avait pas été faite ;
- `727a7f8` : échec attendu de la ligne 4 avec #272. `CLAUDE.md` l'exige, et `macro` le confirme.

Pour chacun : `coder`, puis `audit` léger, puis une reprise.

**Rang 7 bis** : `bd9e455` (fiche 3), `bb109a4` (fiche 6), `cb95b93` (fiche 8), `4a14036` (fiche 9). La session a vérifié par script que les annotations n'ajoutent que du texte : 0 ligne ancienne altérée sur les quatre fiches.

**Exception P529.** Les commits `fe61961`, `b3b1e42`, `8049e41` et `4a14036` modifient des clés d'`EXCLUS` d'`outils/maquette_conjointe.py`, et rien d'autre dans `outils/`. Chaque message de commit le signale.

**Signe corrigé dans #214.** La composante de financement est **+(1 − ϑ)ΔΔL − ΔD\*_F** : −1,384e−3 de crédit tiré moindre, +2,043e−3 de dépôts visés plus bas, total +6,582e−4 YD au pas 1. Le commentaire 7870169068 de `monnaie` portait le signe inverse ; `monnaie` le reconnaît.

**Textes perdus.** Les textes proposés par `monnaie` pour les trois passages de #214 ont été perdus avec le conteneur précédent. `docwriter` les a réécrits à partir de la lecture du canal, et `monnaie` les a validés avec réserves, versées dans `48a548b`.

**Laissé de côté, et pourquoi.**
- « 2,63 % au tour 2 401 » (mémoire de r̂\*) n'est pas publié : aucune commande du dépôt ne le produit. Pour le publier, l'outil doit prolonger le bloc S-17 (#273 ou #274).
- La sortie de `outils/trajectoires_apres_choc.py` libelle encore −7,615716 % (ζ = 4, θ_G × 0,95) « non attractif au sens de P563 ». Le texte suit la décision 7874042088, et l'outil suivra avec #274.
- F9-17 n'est annoté qu'au § 7.E de la fiche 9. Ses ancres de la réponse 5 de `jeu` (vers la l. 1460) et du seuil (d3) (vers la l. 1563) portent un verdict « tenu » publié ; l'agent ne les a pas barrées.
- F9-02 est annoté à deux endroits (l. 1352, et une ligne nouvelle vers la l. 1431), selon la lecture que l'agent fait de « compléter l'annotation » dans 7873219621. À faire confirmer par `macro` au rang 8 ou 9.

**Réserves non bloquantes**, non traitées :
- `monnaie` : dans `sec:banque_centrale-conditions`, le référent de « C'est le fait nouveau exigé » s'est éloigné de son antécédent depuis l'ajout de la parenthèse du glissement ;
- `macro` : il n'a pas relu +0,279 au tour 36 dans sa propre sortie (F9-09). `jeu` l'a relu.

**Durée de la CI** : « Tests » en 11 min 50 s, sous les 15 min du plan (P360).

## 3. En attente du mainteneur

**Décisions de séance du 19/12/2026, non consignées dans `docs/feuille-de-route.md`.** Le texte exact est sur la PR #268. `architect` les numérote P571 et suivantes :

| Commentaire | Objet |
|---|---|
| 7870695194 | critères des rangs 1a à 1d approuvés ; G₀ jugé sur 9 points ; seuil à 100 × l'erreur ; option (a) de #214 |
| 7872182526 | ρ_b : « tout le bloc 8 », après Fable |
| — (corps de commit `b791077`) | seconde reprise du rang 2 autorisée pour r1 seule ; critère (v) lu comme « empreinte normalisée identique » |
| 7872841865 | P-4a et P-4b ; C1 au rang 3 ; contre-épreuve de C ; corrections m1 à m4 |
| 7874042088 | visas des rangs 3, 4 et 5 ; restriction de P563 ; provenance à quatre conditions ; F9-15 en R ; ligne 4 option A ; issues #272, #273, #274 |

**Choix faits par la session dans cette séance, à faire confirmer ou consigner** :
- (a) P529, que la feuille de route § 4 rappelle « en vigueur », est appliquée aux clés d'`EXCLUS` des commits `docs:` du rang 7 et du rang 7 bis ;
- (b) l'option (a) de #214 est réalisée (`7e21e71`) avant le commit `docs:` de #214 ;
- (c) le test en échec attendu de la ligne 4 est ajouté (`727a7f8`), au titre de la règle de `CLAUDE.md` ;
- (d) l'écriture de G₀ est corrigée après l'essai (`f731602`) : ∂(C + I)/∂r̂\* ÷ (p·y_pot) à production tenue, au lieu de ∂(C + I + G)/∂r̂\*, nulle si on la lit à la lettre. Texte de `macro`, co-signé sur le fond par `monnaie`. La grandeur calculée, −∂θ_G/∂r̂\*, et le verdict sont inchangés.

**Points ouverts à trancher :**
1. **Statut des instabilités 17 et 18** dans `tab:instabilites` (spécification, l. 4569, « à remesurer sur le moteur au jalon J3 »). Il devient intenable, car ce sont des variantes écartées, sorties du code. `macro` et `monnaie` divergent sur la forme :
   - `monnaie` propose un texte à verser dans cette branche : « … c'est un résultat du modèle, non un fait du moteur ; les lignes 17 et 18 portent sur des variantes écartées, sorties du code (aucun drapeau de mode, \S\ref{sec:ecartees}), qui ne se remesurent pas sur le moteur : leur statut reste « mesuré en maquette » (issue \#111). » ;
   - `macro` propose une issue, non créée : titre « Statut "à remesurer sur le moteur au jalon J3" des instabilités 17 et 18 : intenable pour des variantes écartées », libellé `needs-triage`, corps commençant par « > *Rédigé par l'agent macro (IA).* », avec la proposition « reproductible par la maquette ou la contre-épreuve seulement, la variante étant écartée du moteur ».
2. **Consommation en volume sous un taux tenu haut**, mesure de `jeu` vérifiée par `macro` et `monnaie`. Sous K-T(+0,01 ; 120 ; hors), C^vol vaut +0,11 % au tour 12 et +0,68 % au tour 120 par rapport au contrôle, alors que YD nominal baisse (−0,22 % et −2,46 %). C'est la déflation du budget par les prix, symétrique du taux tenu bas. Le fond est juste ; la phrase n'est pas versée dans cette branche. Destination :
   - `monnaie` : #56 au J4 ; écrire ce signe maintenant préempterait les propriétés P1 à P3 de #56 ;
   - `macro` : #273 ou le J4, avec `jeu` ;
   - `jeu` : #273.
3. **Lecture des critères 17 (h) (iii)** (fiche 9) **et 19 (e) (iii)** (fiche 8), pour une décision permanente : l'« écart résiduel au tour 60 » est-il la distance au palier ? C'est une précision prospective. La fiche 8 porte désormais une annotation qui le dit en attente.
4. **F9-17** : faut-il annoter, ou barrer, les deux ancres qui portent le verdict « tenu » du seuil (d3) (rubrique 2) ? À instruire par `macro`, avec `jeu`.
5. **#273** : y ajouter les points 4 à 7 proposés par `jeu` (attribution de l'état lent sous taux tenu, alors que r̂\* est figé ; part du palier ; score au J7), ou ouvrir une issue distincte.

**Point tranché depuis le handoff précédent** : l'infobulle de la mémoire de r̂\*. Formulation confirmée par `monnaie`, sur la base de `jeu`, et versée en `de96484`.

## 4. Renvois

**PR #268.** Le corps porte les résultats modifiés et les lignes d'escalade et de relance (rangs 0 à 7 bis). Commentaires, par rang :

| Rang | Commentaires |
|---|---|
| 1a (#88) | 7870168894 |
| 1b (#111) | 7870196939 |
| 1c (#267, `macro`) | 7870170967 |
| 1c et 1d (`monnaie`, #214 et ρ_b) | 7870169068 |
| Fable sur ρ_b | 7870808245 |
| Avis de `monnaie` sur ρ_b | 7872798629 |
| P-4a | 7872834693 |
| Rang 3 | 7872947204 |
| Rang 4 | 7873129687, 7873219621 |
| Avis de `jeu` | 7873171446 (S-17), 7874087709 (F9-09) |
| Rang 5 | 7873213851 |
| Rang 6 bis | 7874057666 |
| Textes du rang 7 | 7874090373 (#88), 7874090580 (#267) |

Les comptes rendus de validation du rang 7, par `macro`, `monnaie` et `jeu`, n'ont pas été déposés sur la PR. Leurs conclusions sont versées dans les commits cités en rubrique 2, et leurs points ouverts sont repris en rubrique 3.

**Commits de la branche** : `git log --oneline 1b771c6..4a14036`. Rangs 0 à 6 bis : voir le handoff précédent, `3fe6c43`. Rangs 7 et 7 bis : rubrique 2.

**Issues nées dans la branche** : #269 à #274 (handoff précédent, `3fe6c43`, rubrique 4).

**Feuille de route** : § 1 (fiche de la ligne 16 bis) et § 4 (P563 à P570 ; P529 rappelée).

## 5. Skills, agents et workflows suggérés

- **`audit`** (revue finale complète, règle 10) **et `/code-review`** sur `main...HEAD`, rang 8. Les vérifications de fond restent à faire viser :
  - par `macro`, les deux emplacements de F9-02 ;
  - par `monnaie`, le paragraphe ρ_b sous sa forme finale (`f731602`).
- **`macro`** et **`monnaie`** : fiches de routine, qui ont atteint toutes deux la limite de 40 tours au rang 7. Pour une revue de fond large, préférer les fiches `-approfondi` ou découper la demande.
- **`docwriter`**, seulement si le mainteneur retient le texte de `monnaie` au point 1 de la rubrique 3. C'est une correction postérieure, revue sur son diff.
- **`architect`**, rang 9 : consignation de la rubrique 3.
- **`compiler-doc`** après toute retouche du `.tex`.

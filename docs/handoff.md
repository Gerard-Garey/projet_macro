# Handoff — claude/revue-version-1 (24 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `e020565` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries non lancées en entier localement : la branche ne modifie que `docs/`. Concordance et matrices relancées sur `e020565`, aucun écart. CI : quatre contrôles verts sur `38d63f1` ; à la rédaction, « Tests » et « Compilation » en cours sur `67081d0`, rien encore de publié sur `e020565` (à relever). Fable : 0 sur 3 hors relecture de fond ; douze consultations de relecture de fond sur Fable, hors plafond (P658).

## 1. Suite prévue

Revue de version 1, étape 5 de `docs/agents/revue-de-version.md` : **première séance, à reprendre à CV-5**.

**Première action** : poser CV-5, puis CV-6 et CV-7, un par appel de l'outil de questions (importance haute). Ensuite CV-8 à CV-42, par tours de quatre questions au plus, puis une seule question pour les 102 défauts mineurs. Les fiches et les preuves sont dans `docs/revue-de-version.md`, rubriques 3 et 4 ; noter chaque réponse dans le tableau de la rubrique 3, puis commiter et pousser après chaque tour.

Après la séance : décompte du seuil, puis étape 6 (corrections, sauf spécification et ADR), étape 7 (audit), étapes 8 et 9.

## 2. En cours, et pourquoi

- **Rien n'est corrigé ni créé** : les quatre décisions prises n'ont encore ni issue ni ligne de fermeture dans la PR. Elles attendent la fin de la séance, qui dira ce qui se regroupe.
- **Seuil de dix défauts nouveaux** : cinq à ce stade, CV-2, CV-8, CV-9, CV-10 et CV-11. Six autres défauts sont déjà connus et hors du décompte : CV-4 et CV-12 à CV-16. CV-12 n'est couvert qu'en partie par #296, dont le périmètre est à étendre ; c'est `macro` qui le classe « connu ».
- **Constats fondus dont les avis diffèrent**, avec la recommandation que la session comptait présenter :
  - **CV-8** : republier les valeurs périmées, puis balayer toutes les valeurs tirées de sorties de tests (audit, étape 7) et les lier au texte par le test existant ;
  - **CV-13** : refuser à la construction une table du cadre autre que 12 pas par an et 1 pas par tour, sur cette branche ;
  - **CV-15** : verser les mesures à #148 maintenant ; mécanisme (préféré par `monnaie`) ou refus typé à trancher avant l'ouverture des leviers du J4 ;
  - **CV-25** : comparer les empreintes des bancs en CI (26 s mesurées en session), outils longs dans une exécution de CI à la demande, références après choc au J4. `architect` (lot A) préférait maintenir pour la version 1.
- **Questions liées à présenter en le disant** : CV-1 avec CV-17 et CV-20 ; CV-22 avec CV-23 (#80) ; CV-3 avec CV-32 ; CV-6 avec CV-7, CV-39 et CV-40 ; CV-5 avec CV-41.
- **Étape 7, points à confier à `audit`** :
  - les 44 décisions qui relèvent de lui seul, et le volet code de celles notées « `audit` : étape 7 » (rubrique 2) ;
  - les batteries complètes, qu'`architect` n'a pas menées à terme ;
  - l'existence du test de cohérence du chômage avec l'emploi recommandé par l'ADR 0013, H1.7 (non trouvé, sans preuve d'absence).
- **Leçon pour les briefs** : deux relecteurs ont atteint leur plafond de 80 tours sans rendre de rapport. Demander d'écrire les fichiers de sortie tôt.
- **Hors du dépôt, perdus avec le conteneur** : l'export des PR et des issues (à refaire, étape 1), les listes brutes de l'inventaire et les scripts de mesure des relecteurs. Leurs commandes et sorties sont dans les fiches.
- `docs/feuille-de-route.md`, § 1, s'arrête à l'étape 4 : à mettre à jour par `architect`, au plus tard à l'étape 9.

## 3. En attente du mainteneur

- **CV-5 à CV-42 et les défauts mineurs** : non soumis.
- **#264** : NBER refuse les deux PDF de L. Ball (HTTP 403 du serveur, 24/12/2026). La réserve « citations non relues » est maintenue (P654) et le mainteneur en est averti. Pour la lever, il peut télécharger les textes et les joindre à une session, hors du dépôt.
- **Surveillance de la PR #298** : question posée, sans réponse.
- **Branche `claude/bold-maxwell-ptoa7q`** : à supprimer sur GitHub.

**Décisions de séance non consignées dans la feuille de route** (24/12/2026, outil de questions de la session ; numéros M-n à donner par `architect`, étape 9). Réponse, puis texte de l'option choisie :
- **CV-1**, choix budgétaire durable : « **Déclarer et réinstruire (Recommandé)** ». « Maintenant : publier la plage admissible de chaque levier et l'ampleur mesurée, calculées par le script et tenues par un test ; aucun résultat ne change. Avant de cadrer la version 2 : comparer un impôt qui réagit à la dette, une consommation sensible au taux, un capital utile à la production. Coût : une petite correction, puis une instruction qui peut changer l'équilibre de référence. »
- **CV-2**, dix-sept paramètres sans source : « **Écrire le report (Recommandé)** ». « Prononcer le J3 en disant clairement ce qui reste provisoire, corriger le texte et le critère sur l'impôt, et ouvrir une issue « calibration restante » à traiter avant les premiers scénarios du J4. Aucun résultat ne change maintenant ; il en changera au calage. »
- **CV-3**, lecture de la cible d'inflation : « **Instruire avant le J4 (Recommandé)** ». « Rien ne change dans la version 1. L'issue #263 est instruite avant le cadrage du J4 : mesurer ce que donne l'inflation attendue pour les entreprises seules, puis aussi pour les ménages. Si le choix change ensuite, des résultats finaux changeront. »
- **CV-4**, coût du noyau : « **Publier, test non bloquant (Recommandé)** ». « Publier les trois dépassements à côté de l'ancien verdict, sans déplacer le seuil. Le coût du noyau seul devient une mesure publiée qui n'arrête plus la CI ; le budget du modèle complet reste bloquant. Coût faible, #297 fermée. »

Aucune issue proposée hors de ces suites.

## 4. Renvois

- **PR #298** : escalades, relances et réponse sur Fable.
- **Revue** : `docs/revue-de-version.md` (périmètre, 703 décisions et verdicts, 42 constats, mineurs).
- **Feuille de route** : § 1, § 3 (62 issues ouvertes avant la revue), § 4 (P653 à P659), § 9 ; historique, partie S.
- **Règle du seuil** : `docs/agents/revue-de-version.md`, « Seuil » ; ADR 0020, point 18 (`e799224`).
- **Commits de la session** : `git log --oneline eec04fd..e020565`.
- **Handoff précédent** : `54c14cb`.

## 5. Skills, agents et workflows suggérés

- Séance : session principale seule, outil de questions.
- Étape 6 : `coder` puis `audit` par correction ; `macro` pour CV-1.
- Étape 7 : `audit`, effort `xhigh`, sur Opus, jamais Fable, à découper par module.
- Étape 9 : `docwriter` en un passage, puis `macro` et `monnaie` ; `architect` pour les décisions M-n et les ADR ; `/code-review`.

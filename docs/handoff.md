# Handoff — claude/assemblage-et-epargne (31 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `fc4cf7d` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> CI de `fc4cf7d` : cinq travaux verts, empreintes des bancs comprises ; seule annotation, la dépréciation connue de Node.js 20 (#332). Batteries : invariants hors coût sur `fc4cf7d`, 1 136 passés, 2 échecs attendus ; concordance et matrices sans écart ; unitaires hors coût, 3 645 passés, 1 sauté, 9 échecs attendus, lancés juste avant les commits `0403891` à `3256de7`, sur le même contenu ; la feuille de route seule a changé ensuite. Fable : 1 sur 3.

## 1. Suite prévue

**#323, #340 et #247 sont codées, spécifiées et auditées.** Reste à clore la branche (feuille de route, § 1, rangs 8 et 9). Dans l'ordre :

1. **poser au mainteneur les questions de la rubrique 3**, au moins celles du premier groupe : leurs réponses touchent la spécification, donc la revue finale ;
2. appliquer ces réponses ;
3. revue finale complète de `git diff main...HEAD` (107 fichiers) : `audit`, `/code-review`, avis de `jeu` sur les encadrés du joueur ; corrections revues sur leur diff ;
4. **PDF de la spécification**, non recompilé sur cette branche : le recommiter avec le dernier commit du texte (skill `compiler-doc`) ;
5. handoff de fin de branche, contrôle, CI verte, sortie du brouillon de la PR #341 (`docs/agents/handoff.md`).

## 2. En cours, et pourquoi

**Rien d'engagé.** Points faciles à manquer :

- **À relire pendant la revue finale, faute d'avoir été vus par un expert** : les cinq lignes de la fiche 9 ajoutées par `coder` lors de la republication (`fa18c6a` : profil de r̄_α, C/PIB, canal des écarts nominaux) ; les phrases que la session a écrites sur l'encaisse visée (`tab:chantiers`, arrêts qui « ne surviennent plus en 120 pas » ; motif de la décision M36 « sans le renfort de ces trois cas »).
- **Fiche 8**, deux lignes des § 9.3 et § 9.6 gardent les valeurs (α) d'avant #340 ; seul le tableau d'annotation porte les nouvelles.
- **`VALEURS_PUBLIEES` d'`outils/etat_stationnaire.py`**, « canal des écarts nominaux » : la mesure est à ζ = 4 (0,163), non à ζ = 8 (0,172), et le libellé ne le dit pas. À voir par `macro`.
- **`trajectoires_apres_choc.py --strict` rend 2** à cause de la seule question D-88-2 : la trancher change le code publié et l'empreinte (`outils/empreintes_publiees.py`, spécification).
- **Les outils des fiches T2 et T3 mesurent l'ancien modèle** (sensibilité de l'épargne nulle), exprès : ne pas les citer pour le comportement en vigueur.
- **Critère 2 de #340** : plus grand écart 8,4e−13 pour un seuil de 1e−12 ; un échec sur une autre machine serait d'abord à lire comme un arrondi (`audit`).
- Code devenu inutile au relevé de la maquette (`_mise_a_echelle`, `ecart_racine_reelle`), utilisé par les seuls tests à sensibilité nulle : à retirer à part, si voulu.

## 3. En attente du mainteneur

Détail, chiffres et avis des experts : feuille de route, § 4, « Points ouverts ». Aucune décision prise n'attend d'être consignée (M55, M56, P705 à P712 le sont).

**Avant la revue finale** (texte de cette branche)
1. **Deux critères des ménages** (« changement de cible » ; signe de la cible dans « délais »), publiés « non tenus depuis #340 au libellé d'origine » : fixer les nouveaux libellés, comme P711 l'a fait pour E-7a. Le test « délais » attend déjà le nouveau signe.
2. **P710** : confirmer que le plancher de 0,01 vaut pour toutes les séries, montants compris, et non pour les seuls taux. L'écart en cause est de l'arrondi.
3. **C51** (P712) : accepter la correction de `macro`. Quand l'unicité n'est pas acquise, une racine seule doit aussi être dans le domaine garanti. Aucun résultat en vigueur ne change.
4. **D-88-2** : garder le cas ζ = 4, θ_G × 0,95 non exécuté, avec pour nouveau motif la fenêtre trop courte (avis de `macro`), ou allonger l'horizon.
5. **P563 et libellé D-88-3** : la boucle de la dette n'est plus explosive à 2 % d'inflation visée sous φ = 0 ; libellé proposé par `macro`.
6. **Mention au joueur adoptée par M33**, inexacte depuis M54, laissée et annotée. Texte de `monnaie`, à relire par `jeu` : « intérêts financés par le déficit : une hausse du taux directeur freine moins la consommation et l'inflation, parce que le surcroît d'intérêts payé par l'État revient aux ménages ; si elle dure, elle finit par ne plus freiner l'inflation, et peut même l'entretenir ».

**Issue proposée, non créée** (libellés `needs-triage`, `ready-for-human`)

> **Rattrapage du niveau des prix : creux hors des 720 pas depuis l'épargne sensible au taux**
>
> *Rédigé par l'agent monnaie (IA).*
>
> Depuis #340, `uv run python outils/rattrapage_du_niveau_des_prix.py --strict` rend « non concluant » (code 2). Le creux de l'écart après un choc de +0,5 point sur le taux neutre n'est pas atteint au pas 719. Le critère de #236 prévoyait ce cas.
>
> Décision demandée : porter l'horizon au plus grand de 720 pas et de 20 demi-vies (5 346 pas), correction prospective écrite après la mesure, ou garder 720 pas. Résultat déjà connu à 5 346 pas : creux de 5,7 % au pas 746, les cinq autres valeurs inchangées. À rejouer après le recalage de λ_e (#322).

**Commentaires d'issues proposés, non publiés** (rédigés par `architect` ; contenu déjà dans la fiche T3, § 8, et la feuille de route)
- **#322** : a_π limité à 1,38 par le critère S1 (la table admet 1,5) ; marge conjointe de 1,90 ; critère de marge à écrire avant l'essai (P709) ; à rejouer après Dette-2 ; λ_e gardé à 2,5, un seul recalage (P688). Avec a_π × 2, le coût total de désinflation monte (3,15 contre 2,87) alors que la valeur lue sur le creux tombe à 0,07.
- **#321** : plage d'usage fixée au domaine garanti (P712) ; le moteur en sort sans arrêt ni alerte, au tour 353 pour une relance permanente de 3 points de PIB, au tour 121 pour 5 points (π\* = 2 %) ; arrêt ou alerte en jeu à décider.
- **#80** : la clause sur la richesse des ménages n'est plus tenue, effet voulu de M54 ; texte corrigé (P711) ; étendue de 0 à 10 % de cible : 0,92 point pour un seuil de 0,1.

**Avant la première tranche** : +4 points de taux joints à une dépense de −1 point donnent un taux de −0,20 % (P702, avec #223) ; alerte à 3 points exactement (avis de `jeu` : oui) ; durée d'une partie (#155).

**Hérités, sans réponse** : règle du creux de M37, avant le recalage de λ_e ; valeur 0,625 de la condition C52 (`c61fdf1`) ; lecture « P668, seule exception à P667 » ; branche distante `claude/bold-maxwell-ptoa7q` (P663) ; liste de contournement du ruleset (#14) ; textes de Ball (#264) ; fenêtre du critère « sans réactivation » et ligne 17 de I1 (feuille de route, § 2).

## 4. Renvois

- **PR #341** : verdicts, choix techniques, outils qui lisent encore `tests/`, escalades, bilan des agents.
- **Tableau avant / après visé** : message de `24ac60e`.
- **ADR 0022** (assemblage, durée de vie des leviers) ; ADR 0014, deux annotations du 30/12/2026.
- **Commits** : #323, `45d06e4` à `4fa9d17` et `a336dcb` ; #340 et #247, `24ac60e` à `fa18c6a` ; références et empreintes, `0403891` à `3256de7`.
- **Fiche T3**, `docs/blocs/taux_et_anticipations.md`, § 8 : textes adoptés par P709 à P712.
- **Feuille de route** : § 1 (rangs 8 et 9), § 2 (« À reprendre en branche 2 »), § 4 (M55, M56, P705 à P712, points ouverts).

## 5. Skills, agents et workflows suggérés

- `architect` : consigner les réponses de la rubrique 3.
- `audit` et `/code-review` : revue finale complète ; `macro` : fiche 9 et encaisse visée ; `monnaie` : fiche 8 ; `jeu` : encadrés du joueur (ménages, banque, banque centrale, État).
- `coder` : C51 et libellés de critères, une fois tranchés ; `docwriter` seulement pour ces reprises, son passage unique étant fait (règle 9).
- `compiler-doc` : PDF, avec le dernier commit du texte.

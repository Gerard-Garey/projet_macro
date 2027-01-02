---
status: accepted
date: 2026-12-30
---

# Le socle complet s'assemble dans `src/nations/assemblage/` ; un levier est une entrée du tour donnée en entier à chaque pas, et sa valeur maintenue vit dans un journal des entrées, hors de l'état

> **Statut « accepté » le 30/12/2026, par décisions du mainteneur** (outil de questions de la session, au vu des avis de `jeu` et de `monnaie` du même jour) : durée de vie des leviers, **M55** (point 12) ; levier de taux en écart, **M56** (point 14) ; critère 2 de #340 complété, **P707** (point 23) ; tout le reste, corrections de texte des deux avis comprises, **P708**. Rédigé avant le code par `architect-approfondi` (Fable, branche `claude/assemblage-et-epargne`) sur M49 (CV-34, CV-35, 24/12/2026) ; avis intégrés par `architect`.

## Contexte

**Le modèle complet n'est assemblé que dans les tests** (CV-34). Aucun module de `src/` n'importe `nations.blocs` (`grep -rn 'nations.blocs' src/`, hors `src/nations/blocs/` : aucune ligne). La liste des huit blocs, la déclaration des entrées et la boucle des pas sont dans `tests/invariants/socle_partiel.py` (1 288 lignes) : `ENTREES_DU_SOCLE` (l. 136), `entrees_du_tour` (l. 139), `blocs_du_socle_complet` (l. 562), `derouler` (l. 745). Quatorze fichiers de tests et huit outils chargent ce module par son chemin, dont celui qui écrit les références (`outils/regenerer_references.py:508-510`). Le reste du fichier est le **socle partiel d'essai**, qui dépend d'`outils/etat_stationnaire.py` et n'a pas sa place dans `src/`.

**Quatre voies de choc coexistent dans la version 1** (CV-35), relevées dans le code :

| Voie | Forme | Où |
|---|---|---|
| a | entrée de scénario ς_L, ς_B | `socle_partiel.py:745` ; `test_socle_complet.py:206` |
| b | état retouché entre deux pas : r̂\* décalé pour une hausse de taux, π\* posée pour une marche de cible | `outils/fermeture_trajectoires.py:227` ; `trajectoires_apres_choc.py:383, 390` ; `ratio_de_sacrifice.py:409` ; `mesures_longues.py:683` ; `lecture_inflation.py:162` |
| c | table modifiée : enveloppe de bloc (`bloc_9_compose`, `_VueAvecParametres`, `test_socle_complet.py:150-178`) ou ordonnanceur réassemblé par segment (`fermeture_trajectoires.py:214`) | tests et outils |
| d | bloc à équation modifiée (taux tenu, options des fiches T2 et T3) | `test_i1_fiches_7_et_8.py:473` ; `outils/blocs_des_options.py` |

Seule la voie a est celle du moteur. La voie c est l'option écartée le 07/10/2026 (entrées dans les tables), pratiquée hors du moteur. La voie d est une variante de modèle à l'étude, non un choc du joueur.

**La voie des entrées du tour existe et n'a jamais porté un levier.** `DeclarationDesEntrees` et `EntreesDuTour` ont un champ `leviers` (`moteur/ordonnanceur.py:226-244`), publié en phase 1, groupe 0, avant tout bloc (l. 818, 968-969). Le banc du socle n'en déclare aucun, et BC1 pose i_CB = i^règle (`blocs/banque_centrale.py:162`).

**Mesures** (sondes hors dépôt, `uv run python` dans le dépôt, 30/12/2026, sur `70c6b36` ; un bloc 8 dérivé en mémoire lit un levier d'écart de taux par `vue.lire`) :

| N° | Mesure | Sortie |
|---|---|---|
| m1 | huit blocs importés statiquement, contre `blocs_du_socle_complet()` | mêmes classes, même ordre ; 720 pas : sauvegardes identiques à l'octet, ordre de la liste inversé compris |
| m2 | état et tables du banc (`socle.etat_initial(sentier(π))`, `parametres_du_sentier`) contre `scenarios.initial.etat_initial` aux tables de référence, π\* = 0, 2 et 10 % | égaux aux trois cibles |
| m3 | levier déclaré, lu en phase 1 par le bloc 8 | assemblage accepté ; lecture sans déclaration : `DefautDeDeclaration` ; valeur absente au pas : `RefusDuMoteur` en phase 0 |
| m4 | écart nul à chaque pas, contre le moteur sans levier, 720 pas, trois cibles | sauvegardes identiques à l'octet à chaque pas |
| m5 | hausse d'un point aux tours 1 à 12 : levier contre voie b (r̂\* décalé), 120 pas | pire écart relatif (y, p, i_CB, plans, W) : 9,3·10⁻¹⁴, 3,0·10⁻¹⁴ et 8,0·10⁻¹⁵ à 0, 2 et 10 % ; états finals non identiques au bit ; sous la voie b, pendant le choc, r̂\* de l'état est faussé de 0,01/(1 + π\*), soit 0,0100, 0,0098 et 0,0091, et i^règle est relevé d'un point ; l'égalité des deux voies suppose π\* constante |
| m6 | sauvegarde au pas 6, pendant le choc, puis reprise | identique à l'octet avec les mêmes entrées ; différente si l'écart n'est pas redonné ; le levier n'est pas dans la sauvegarde |
| m7 | coût par pas, médiane de 7 × 720 pas | 0,6525 ms sans levier, 0,6553 ms avec |
| m8 | `dataclasses.replace(ordonnanceur, parametres=…)` | accepté sans contrôle ; aucun usage dans `outils/` ni `tests/` (`grep`) |
| m9 | `outils/empreintes_des_bancs.py --comparer outils/empreintes_des_bancs_48181f4.json` | code 0, globale `11481a9f…d823`, 24 s |

**Pourquoi maintenant.** La première tranche du J4 doit composer le modèle ; l'épargne sensible au taux (#340) change le schéma d'état, donc toutes les empreintes : le déplacement doit être prouvé avant elle.

## Décision

Arrêtée par le mainteneur le 30/12/2026 (M55, M56, P707, P708), sur proposition d'`architect`.

### A. Assemblage

1. **Une couche nouvelle, `src/nations/assemblage/`**, neuvième élément de la liste de l'ADR 0002. Elle seule importe `nations.blocs`. Module unique à ce jour, `assemblage/socle.py` :
   - `blocs_du_socle_complet() → tuple` : les huit blocs réels, dans l'ordre de `moteur.phases.RADICAUX_DES_BLOCS`, par **import statique** des huit classes (l'exploration par `importlib` du banc est interdite dans `src/`, ADR 0014, H6.3) ;
   - `ENTREES_DU_SOCLE`, `entrees_du_tour(varsigma_L=0.0, varsigma_B=0.0)`, `ENTREES_SANS_SCENARIO` : repris tels quels ;
   - `assembler(parametres) → Ordonnanceur` : `ordonnanceur.assembler(PHASES, blocs_du_socle_complet(), parametres, ENTREES_DU_SOCLE)`, sans autre argument ;
   - `derouler(etat, nb_pas, ordonnanceur, observateur, programme=None) → EtatPays` : la boucle d'`executer_pas`, `programme` étant une fonction du pas d'ouverture t vers les `EntreesDuTour` (défaut : `ENTREES_SANS_SCENARIO`). Aucun arrêt n'y est rattrapé ;
   - en branche 2 seulement, une **fonction de lecture de la prescription** : pour un état d'ouverture et des tables, elle rend i^règle du tour à venir, par la fonction BC1 du bloc 8, sans exécuter le pas ni récrire l'équation. BC1 ne lisant que l'ouverture, la valeur est exacte ; un test la tient égale au bit à celle du pas.
   Les noms du banc sont gardés : le déplacement ne renomme rien.
2. **Direction des imports.** `assemblage` importe `blocs` et `moteur` ; à la première tranche, `leviers`. Aucune couche n'importe `assemblage`, sinon l'interface. Elle n'importe ni `scenarios` ni `observation` : l'appelant apporte l'état initial (`scenarios.initial.etat_initial`) et l'observateur. Inchangé : `scenarios` n'importe ni `blocs` ni l'ordonnanceur (ADR 0015, pt 9.7) ; `leviers` importe `moteur` (ADR 0012).
3. **Le seam reste `moteur.ordonnanceur.assembler`.** Il a désormais deux adaptateurs : `assemblage.socle` pour le modèle livré, les bancs de `tests/` pour les blocs d'essai. `assemblage` n'offre aucun argument de substitution de bloc : une variante se compose hors de `src/`, sur le n-uplet rendu par `blocs_du_socle_complet()`, et passe par `ordonnanceur.assembler`.
4. **Restent dans `tests/`** (ADR 0014, H6.1 et H6.2, inchangés) : le socle partiel d'essai entier (`socle_partiel.py` garde son nom) ; ses accroches (`regles`, `lignes`, `declarations`, `chocs_des_plans`, `choc_pi_e`) ; la garde des tables (`parametres_du_sentier`) ; les blocs volontairement fautifs des tests de l'ordonnanceur ; les enveloppes de la voie c jusqu'à leur portage (point 16). `blocs_reels()` devient `blocs_du_socle_complet()[:-1]`.
5. **Outils.** Un outil lit l'assemblage du socle complet dans `nations.assemblage.socle`, par import ordinaire. **Aucun outil qui écrit une référence de non-régression ne charge un module de `tests/`** : `regenerer_references.py` d'abord. Un outil qui mesure sur un socle partiel, sous la garde du sentier ou par une enveloppe de la voie c continue de charger le module de tests concerné, et la PR en tient la liste avec le motif.
6. **« Aucun drapeau de mode » s'étend à la couche**, en quatre règles :
   - aucun argument d'`assemblage` ne choisit une variante de bloc ou d'équation ;
   - un levier est un **opérande** d'une équation de la spécification ; il ne choisit jamais une branche de code, et « suivre la règle » est une **valeur** du levier, pas un mode ;
   - un levier fermé n'est pas déclaré : sa valeur à levier fermé reste un paramètre de table (ADR 0014, H3.4), et l'ouvrir est un changement du bloc et de la spécification, fait une fois ;
   - les variantes de la voie d restent hors de `src/` (ADR 0002, « Options écartées »).
7. **L'interface** (première tranche) est un paquet de `src/nations/` qui importe `assemblage`, `scenarios`, `leviers`, `observation` et `etat.sauvegarde` ; jamais `blocs`, `noyau` ni `moteur.ordonnanceur`. Elle montre la prescription avant la décision (point 1) et la passe au contrôle de saisie (point 19), `leviers` n'important pas `assemblage`. Le test « observation importée par le moteur seul » (`tests/unitaires/test_observation.py:346`) admettra alors l'interface, dans le commit qui la crée.

### B. Voie des entrées du tour

8. **Confirmée sans amendement de code** (M49 ; m3, m4, m7). Un levier est un couple (nom, `float` fini) d'`EntreesDuTour.leviers`, déclaré à l'assemblage, publié par le moteur en phase 1, groupe 0, lu par son bloc par `vue.lire(nom)` sous une `Lecture("1", nom)` déclarée. Le contrôle statique des lectures (H5) le relève, à la différence d'un paramètre (H5.4) : la liste de ses lecteurs est tenue par les déclarations.
9. **Deux voies sont fermées aux essais nouveaux** : retoucher l'état entre deux pas pour simuler un levier ouvert (voie b), et faire varier une table en cours de trajectoire (voie c). Changer de tables demande de réassembler ; `replace(ordonnanceur, parametres=…)` est hors contrat (m8).
10. **Une retouche de l'état à t = 0 n'est pas un levier** : c'est un choix d'état initial (état perturbé de l'ADR 0019, π\*_0 d'un scénario). Elle reste admise.

### C. Durée de vie

11. **Pour le moteur, une entrée ne vaut que pour son pas.** `executer_pas` reste sans mémoire ; chaque pas reçoit la valeur **complète** de chaque levier déclaré. Il n'existe ni valeur « inchangé », ni sentinelle, ni variation.
12. **Pour le joueur, un levier est maintenu jusqu'à nouvel ordre ; une entrée de scénario ne vaut qu'un tour** (**M55**, 30/12/2026 : « Maintenue, dans un journal »). La mémoire est un **journal des entrées**, hors de l'état : une suite d'ordres (pas, pays, levier, valeur), au plus un par triplet, triée par pas, identifiant de pays puis nom. Une fonction pure de `leviers/` rend les `EntreesDuTour` du pas t : pour chaque levier déclaré, la valeur du dernier ordre de pas ≤ t, sinon sa **valeur neutre** ; pour chaque entrée de scénario, la valeur du pas t, sinon zéro. Revenir à la règle est un ordre de valeur neutre. Un ordre peut porter sur un tour futur ; il se remplace ou s'annule tant que ce tour n'est pas joué, ce qui permet de programmer un retrait par étapes en une fois. Un ordre sur un pas déjà exécuté est refusé (`sec:leviers`, M22). Motif, mesuré par `jeu` : un point de hausse valable un seul tour ne baisse l'inflation que de 0,115 point ; tenu 12 tours, de 0,98. Risque du maintien : l'oubli, traité par un rappel (restitution, branche 2).
13. **Une variable d'état n'existe que si une équation lit la valeur à l'ouverture d'un pas ultérieur.** C'est le cas de la cible (ADR 0010, délai d'un tour) : π\*_t reste dans l'état ; à l'ouverture de son levier, BC4 devient π\*_{t+1} = valeur du levier, donnée à chaque pas comme les autres. Un levier à délai nul (taux, leviers budgétaires de `tab:leviers-cadre`) n'a pas de variable d'état. **L'ADR 0010 n'est pas amendé.**
14. **Levier de taux : un écart à la prescription** (**M56**, 30/12/2026 : « Écart, effacement déclaré »). Unité « par an, taux de flux » ; valeur neutre 0,0 exactement ; BC1 devient i_CB,t = i^règle_t + écart_t. La valeur saisie est l'écart total, jamais une variation. BC2, BC3 et BC4 sont inchangées et ne lisent ni l'écart ni i_CB (sous réserve de #223).
    - **Motifs** : la valeur neutre est dans le domaine, sans branche ni sentinelle (point 6) ; x + 0,0 rend x au bit (m4 ; seul −0,0 devient +0,0) ; P702, #56 et l'encadré joueur de `sec:banque_centrale` sont écrits en écart ; maintenu, l'écart suit la règle au lieu de figer un niveau.
    - **Conséquence déclarée : un écart maintenu s'efface.** r̂\* l'absorbe, le taux et l'inflation reviennent à leur valeur d'équilibre, et seul le niveau des prix reste déplacé, d'environ −3,9 % par point (−e/[(1 + π\*)a_I]). À +1 point, la hausse effective du taux n'est plus que de 0,33 point au tour 120, et l'effet sur l'inflation passe de −0,89 point (tour 12) à −0,08 (tour 120 ; `monnaie`, π\* = 2 %).
    - Un niveau tenu s'obtient par un ordre à chaque tour, la prescription étant connue avant (point 1).
    - **Amende les textes d'application de M32 qui décrivent un niveau** : `tab:leviers` ; fiche 8, § 9.1. L'exigence de persistance de la fiche 8 (critère 10 (b) (ii) : 0,1 point au tour 120, sous un taux tenu) reste jugée sur son essai, mais aucun ordre unique du joueur ne la produit plus (0,07 pour un écart de −1).
    - Le nom du levier et le texte de BC1 sont fixés par la spécification en branche 2 (#135).
15. **Reprise exacte, déterminisme.** ADR 0014, D3, est confirmé : la sauvegarde ne porte aucun levier, et la reprise est exacte « à paramètres et entrées identiques » (m6). Reprendre une partie demande donc l'état, les tables et le journal entier : c'est le **paquet de partie** (#324), qui porte le journal. D'ici là, le journal d'un scénario apparié est un fichier d'entrée de l'interface. Le résultat ne dépend pas de l'ordre de saisie : la clé d'un ordre est unique, et le tri est canonique.
16. **Portage des essais de la version 1**, à mesure que les leviers s'ouvrent (CV-35, première solution) :
    - voie a : en branche 1, sur `derouler(…, programme)` ;
    - voie b, taux : en branche 2, avec l'ouverture du levier ; voie b, cible : avec le levier de cible, s'il s'ouvre (P694) ;
    - voie c : en branche 7, avec les leviers budgétaires ;
    - voie d : jamais, ce ne sont pas des leviers.
    Jusqu'à son portage, un essai garde sa voie, sans essai nouveau sur elle (point 9).
17. **J5 et J7.** Les entrées sont par pays ; le journal est indexé par identifiant, parcouru dans l'ordre canonique. Les ordres de tous les joueurs sont réunis avant le pas : aucune barrière n'est touchée. L'évaluation de sortie « à leviers figés » (#155) est le même journal, sans ordre nouveau. Sous n_m > 1, le journal rendrait la valeur maintenue à chaque pas : le contrat du moteur ne change pas.

### D. Typage, bornes, régimes : points d'extension

18. **Catalogue dans `leviers/`**, créé en branche 2 pour le seul levier de taux, sur le modèle de `Parametre` : nom, symbole, unité du vocabulaire fermé, bloc lecteur, valeur neutre, domaine de définition, labels. Rien en branche 1.
19. **Deux domaines distincts.** Le **domaine de définition** (finitude, intervalle fixe) est contrôlé par le moteur à la publication (`DOMAINES_DES_ENTREES`), par refus, jamais par écrêtage. La **borne de saisie** (P702 : hausse d'au plus 4 points à π\* = 2 %, alerte dès 3 ; provisoire ; *ramenée à 3 points le 02/01/2027, P784, annotation en fin de document*) est une donnée du catalogue, contrôlée par `leviers/` quand un ordre entre au journal, avec un refus qui nomme le levier et le tour. Un outil de mesure peut la dépasser en construisant ses entrées lui-même. La borne de P702 a été établie sur des hausses de 12 et 60 tours : seule, une hausse de 4 points retirée en une fois laisse le taux positif après 120 tours de maintien, non après 240 (−0,31 %). « Taux décidé ≥ 0 » se contrôle à la saisie, pour le tour courant seulement ; sa règle pendant le maintien et pour un ordre sur un tour futur reste à trancher (branche 2 ; #223 ; avis de `jeu` : signaler, ni refuser ni écrêter).
20. **Régime de souveraineté** : non codé. Un levier lu par un bloc assemblé est toujours déclaré (m3 : sinon l'assemblage refuse). Un régime qui ferme un levier agit sur le journal, en refusant l'ordre ou en fixant la valeur. Un régime qui impose le taux (union, ancrage) ne s'écrit pas comme un écart fixe : l'équation du taux et le sort de BC2 y relèvent du J5, sans être préjugés ici.

### E. Épargne sensible au taux (#340)

21. **Rien ne change dans `assemblage`.** ϱ̄_D est une variable d'état du bloc ménages, recopiée à chaque pas comme ϱ̄_L (P128) : déclarée dans `etat/menages.py`, donnée par le résolveur, contrôlée par la bijection d'`assembler`. Ce n'est ni un levier ni une entrée. Le schéma passe à la version 6 (ADR 0014, annotation du 30/12/2026).
22. **Ordre imposé** : le déplacement (points 24 et 25) précède tout commit de #340, qui change l'état, donc les empreintes.
23. **Outils des fiches T2 et T3.** Leurs variantes restent des sous-classes composées dans `outils/blocs_des_options.py` sur `blocs_du_socle_complet()` (point 3). L'ancien statu quo se retrouve par la **table**, sans variante : `varier(tables.menages, <ε>=0.0)`, ce qui demande le domaine ε ≥ 0. La composition V3 de `blocs_de_la_voie` sort de l'outil une fois le bloc réel jugé (critère 2 de #340). **Ce critère est complété** (**P707**, 30/12/2026, amendant P706) : « avec une sensibilité au taux mise à zéro, le moteur redonne exactement, au bit près, les flux d'avant », en plus des trajectoires à 10⁻¹² près, sans les remplacer. Mesure : à ε = 0, la sous-empreinte `montants` des trois bancs du socle complet égale celle de `48181f4`. Les deux écritures de H4, e^{−εx}·Ṽ comme le terme en `expm1(−εx)`, le rendent (10⁶ tirages, `monnaie`) : aucune forme n'est imposée, celle de la spécification est gardée. ε = 0 est une valeur économique (pas de substitution), non un mode. Reste à vérifier que l'outil d'empreintes et sa garde des tables acceptent ε = 0.

### F. Plan et critères, écrits avant le code

24. **Commits du déplacement** (branche 1), chacun sous ses batteries :

| Rang | Domaine | Contenu |
|---|---|---|
| K1 | `code:` | `src/nations/assemblage/` créé, sans consommateur ; docstring de `src/nations/__init__.py` |
| K2 | `tests:` | tests de la couche ; dans `socle_partiel.py`, les quatre définitions sont supprimées et leurs noms liés à ceux de `src/` |
| K3 | `code:` | les outils lisent ces noms dans `nations.assemblage.socle` ; `regenerer_references.py` ne charge plus `tests/` |
| K4 | `tests:` | les tests font de même ; les liaisons de passage de `socle_partiel.py` sont retirées |
| K5 | `tests:`, puis `code:` | voie a portée sur `derouler(…, programme)` |

   Si un test d'outil fige la forme d'accès (`tests/unitaires/test_ratio_de_sacrifice.py:623`), le commit `tests:` qui l'assouplit précède le commit `code:` de l'outil.
25. **Critères de la branche 1.**
    - C1 : sur chacun des commits K1 à K5, les quatre batteries passent, et `outils/empreintes_des_bancs.py --comparer outils/empreintes_des_bancs_48181f4.json` rend le code 0 (huit bancs, trois cibles, 720 pas : états, montants et variables au bit ; m9). C'est la preuve d'identité.
    - C2 : `git diff 70c6b36 -- tests/references outils/empreintes_des_bancs_48181f4.json outils/mesures_publiees.txt docs/specification` est vide à K5.
    - C3 : un test tient la liste : un bloc par module de `src/nations/blocs/`, classe définie dans ce module, ordre des radicaux ; un module de plus ou de moins le fait échouer.
    - C4 : graphe d'imports (`test_observation.py:314`) : `assemblage` n'importe que `blocs`, `moteur` et `leviers` ; seule `assemblage` importe `blocs` ; aucune couche n'importe `assemblage` ; le contrôle sait échouer.
    - C5 : `regenerer_references.py` ne contient plus « socle_partiel » ; la PR liste les outils qui chargent encore un module de `tests/`, avec le motif.
    - C6 : aucune balise `# eq:` dans `assemblage` ; concordance inchangée ; `test_budget_par_pays_semaine` inchangé.
    - C7 : `ENTREES_DU_SOCLE.leviers == ()` : aucun levier n'est déclaré en branche 1, une variable du pas de plus changerait les empreintes.
26. **Critères de la branche 2** (ouverture du levier de taux).
    - D1 : écart neutre à chaque pas : `empreintes_des_bancs.py --exclure-variables <levier>` rend le code 0 contre le fichier en vigueur (P187), puis le fichier est republié.
    - D2 : chaque essai de la voie b porté rend ses séries publiées à 10⁻¹² près en relatif de l'ancienne voie (m5 : 9,3·10⁻¹⁴ au pire) ; tableau avant / après ; toute valeur publiée qui bouge à sa précision d'affichage suit un commit de republication.
    - D3 : r̂\* n'est plus décalé (0,01/(1 + π\*)) ni i^règle relevé d'un point pendant une hausse (m5) : `monnaie` relit toute série publiée de l'un ou de l'autre.
    - D4 : reprise identique à l'octet avec le journal ; un test montre qu'elle diffère sans lui (m6).
    - D5 : aucun outil ni test ne retouche plus r̂\* entre deux pas (`grep`).
27. **Surface documentaire** (`docwriter`, fin de branche 1) : `sec:cadre-phases`, « Ordonnanceur » et « Entrées du tour » (lieu de l'assemblage ; valeur complète à chaque pas ; journal hors de l'état) ; `README.md` (couches, liste des outils) ; aucun label, aucune équation. `CLAUDE.md`, « Architecture », reçoit une ligne (`claude:`, par la session) : « `src/nations/assemblage/` : seule couche qui importe les blocs ; elle réunit les huit blocs réels, la déclaration des entrées du tour et la boucle des pas (ADR 0022) ; aucun argument n'y choisit une variante. » `CONTEXT.md` : entrées faites avec le présent ADR. En branche 2 : `tab:phases` (#135), BC1, `sec:leviers`, `tab:leviers` (écart, non niveau).

**Rapport aux ADR existants.** *Amende* l'ADR 0002 : une couche s'ajoute à sa liste, comme l'annotation « G1 tranchée » de l'ADR 0012 l'exigeait. *Ne contredit pas* l'option (c) qu'elle écarte, qui visait le **schéma**, toujours statique dans `etat/` (G1 (a)). *Complète* l'ADR 0014 : G4 (durée de vie, catalogue), graphe d'imports, H6.1 étendu à la couche. *Confirme* D3 et l'option écartée le 07/10/2026 (entrées dans les tables). *N'amende ni* l'ADR 0010, *ni* l'ADR 0015, *ni* l'ADR 0019. *Amende* aussi les textes d'application de M32 (point 14). Les ADR 0002 et 0014 portent une annotation de renvoi du 30/12/2026.

## Options écartées

- **Assembler dans `moteur/`.** `moteur` importerait `blocs`, qui importent `moteur.contrat_bloc` : dépendance circulaire entre couches, et l'ordonnanceur cesserait d'ignorer les blocs réels, ce que les bancs d'essai exploitent.
- **Assembler dans `scenarios/`.** Contraire à l'ADR 0015, pt 9.7 : l'état initial se résout sans blocs ni ordonnanceur.
- **Assembler dans l'interface** (troisième solution de CV-34). Tests et outils devraient importer l'interface, ou garder leur copie : le constat resterait.
- **Garder l'exploration dynamique des modules.** Interdite dans `src/` (H6.3) ; C3 rend le même service.
- **Un argument de substitution dans `assemblage`** (`blocs=`, `reels=`). C'est l'interface du banc d'essai portée dans `src/` : un mode. Le seam existe déjà un cran plus bas.
- **Déplacer aussi le socle partiel ou la garde du sentier.** Ils dépendent d'`outils/` et des blocs d'essai (H6.1).
- **Valeur maintenue dans l'état, écrite par le bloc** (piste de la fiche CV-35). Écartée hors du cas du point 13 : la sauvegarde porterait des leviers, contre D3 et `sec:cadre-phases` ; chaque levier ouvert changerait la version du schéma et le résolveur ; un ordre « inchangé » demanderait une sentinelle, que le type des entrées refuse ; et l'ancienne voie b, qui logeait la décision dans r̂\*, faussait r̂\* et i^règle (m5).
- **Valeur maintenue par le moteur** (mémoire dans l'ordonnanceur). `executer_pas` cesserait d'être sans état propre (ADR 0014, B5).
- **Entrées dans les tables de paramètres.** Écartée le 07/10/2026 ; confirmé.
- **Levier de taux en niveau, avec « suivre la règle » comme valeur à part.** Il faut une sentinelle ou une seconde entrée booléenne, donc une branche dans BC1 ; le maintien devient un taux figé pendant que l'inflation bouge ; la borne de P702 ne s'écrit plus sur l'entrée. Mesuré par `monnaie` : l'effet tient (−0,65 point à +1), mais r̂\* dérive sans borne, et le retour à la règle après 120 tours est brutal (taux de 4,02 à 1,34 %, inflation +2,5 points). Écartée par le mainteneur (M56).
- **Un ordre « tenir le taux » en plus de l'écart.** Non retenu (M56) : un retrait par quarts fait aussi bien (rebond de 0,29 point, contre 0,38 ; `jeu`).
- **Ouvrir le levier de taux dès la branche 1.** Les conditions de #56, #135 et le texte de BC1 sont en branche 2 (P704).
- **Porter d'un coup tous les essais de la version 1.** Les voies b et c attendent chacune un levier.

## Conséquences

- **Fichiers, branche 1** : `src/nations/assemblage/` ; `tests/invariants/socle_partiel.py` allégé de quatre définitions ; `tests/unitaires/test_observation.py` (graphe) ; un test de la couche ; huit outils. Branche 2 : `src/nations/leviers/`, bloc 8, interface.
- **Effet sur les résultats.** Branche 1 : **aucun**, prouvé au bit par C1. Branche 2 : aucun à levier neutre (D1) ; les essais de la voie b bougent d'au plus 10⁻¹³ en relatif, et r̂\* et i^règle sous choc de taux cessent d'être faussés (D2, D3) : tableau avant / après, validé par `monnaie`, visa du mainteneur si une valeur publiée change.
- **Ce qui reste à faire** : le déplacement (point 24) ; en branche 2, l'ouverture du levier et la liste de `docs/feuille-de-route.md`, § 2.
- **Ce que l'ADR ne règle pas** : le taux négatif pendant un maintien (point 19 ; branche 2, #223) ; la valeur neutre des leviers budgétaires, qui est celle de la table résolue (branche 7) ; le format du paquet de partie et les migrations (#324, #222) ; la restitution (#242) ; les graines des pays d'un monde (J5).
- **Conditions de réouverture** : un levier dont la valeur maintenue doit être lue par une équation sans passer par son bloc ; un régime (J5) où un pays n'est pas maître de ses ordres, ou dont le taux est imposé en niveau ; un coût de publication des leviers qui menace le budget (m7 : +0,003 ms pour un levier).

## Annotation du 31/12/2026 : l'effacement d'un écart maintenu suppose la couverture intégrale (P719)

Par `architect`, sur mesure de `monnaie` et décision du mainteneur (« **Garder M56, corriger le texte** »). Le texte du point 14 n'est pas réécrit ; M56 n'est pas rouverte : le levier de taux reste un écart à la prescription.

La « conséquence déclarée » du point 14, « un écart maintenu s'efface », et ses chiffres ne valent que sous la **couverture intégrale des intérêts** (φ = 1), réglage par défaut. Sous « intérêts financés par le déficit » (φ = 0), pour un écart de +1 point maintenu, ζ = 8 :
- à π\* = 0, l'écart finit par s'effacer ;
- à π\* = 2 %, il ne s'efface pas : hausse effective du taux de 0,66 point au tour 120, 1,18 au tour 1 200 ;
- à π\* = 10 %, il diverge, et le moteur s'arrête après 588 pas.

Sonde de `monnaie`, 31/12/2026, hors dépôt. Les textes de la branche 2 qui annoncent l'effacement au joueur portent cette réserve.

*Annotation du 01/01/2027 (#338, rappel de dette de M53 ; `monnaie` ; P719 et M56 inchangées).* Mesures au code du rang 5 de la ligne 26, visa V1 donné (P765) (`uv run python outils/ecart_de_taux_maintenu.py`), pour un écart de +1 point :
- **φ = 0** : à la dette de référence, l'écart s'efface aussi à π\* = 2 %, en oscillant : hausse effective du taux de 0,52 point au tour 120, −0,09 au tour 1 200, moins de 0,01 au tour 6 000. Il diverge encore à 10 % (arrêt après 962 pas), et à 2 % sous une dette élevée (arrêt après 1 041 pas, « épargne », ou 663, « crédit faible »). L'effacement n'est donc toujours **assuré** que sous φ = 1 ;
- **point 14**, φ = 1, π\* = 2 % : hausse effective de 0,27 point au tour 120 (au lieu de 0,33) ; effet sur l'inflation de −0,90 point au tour 12 et −0,10 au tour 120 (au lieu de −0,89 et −0,08). Le niveau des prix, lui, reste déplacé : −3,85 % au tour 6 000 ;
- **point 19** : plus bas taux après une hausse de 4 points retirée au bout de 240 tours, −0,57 % (au lieu de −0,31 %) ; après 120 tours, il reste positif (0,12 %). La borne de P702 se juge sur d'autres essais (12 et 60 tours).

## Annotation du 31/12/2026 : trois lieux de #340 gardent la voie b jusqu'à la branche 2 (P721)

Par `architect`, sur constat de la revue finale de la PR #341 et décision du mainteneur (« **Accepter jusqu'à la branche 2** »). Les points 9 et 16 ne sont pas réécrits. Trois lieux, écrits pour #340 après l'acceptation de cet ADR, modifient l'état entre deux pas, ce que le point 9 ferme aux essais nouveaux :

| Lieu | Fichier | État modifié en cours de trajectoire |
|---|---|---|
| `_a_la_main` | `tests/unitaires/test_poids_du_taux.py` | r̂\* (hausses de taux) et π\* (cibles) |
| `_moteur` | `tests/unitaires/test_epargne_et_borne_du_taux.py` | r̂\* ; π\* n'y est posée qu'à t = 0, ce que le point 10 admet |
| `plus_bas_taux` | `outils/epargne_et_borne_du_taux.py` | r̂\*, par `derouler` d'`outils/fermeture_trajectoires.py` |

- **Portée** : ces trois lieux, et eux seuls, sont acceptés en l'état. Pour tout autre essai, la règle des points 9 et 16 est inchangée ; la dérogation n'est pas un précédent.
- **Limite dans le temps** : leur portage sur le levier de taux, en branche 2, sous les critères D2, D3 et D5 (point 26).
- **Motif** : aucun levier n'est déclaré en branche 1 (critère C7), et l'écart entre les deux voies est négligeable : 9,3·10⁻¹⁴ au pire en relatif (m5, à π\* = 0 ; 3,0·10⁻¹⁴ à 2 %). m5 porte sur une hausse d'un point pendant 12 tours, à π\* constante ; elle n'a pas été refaite sur les trois lieux, ce que fera D2.
- **Reste ouvert** : la part « cible » de `_a_la_main` (aller-retour de π\*) n'est ni couverte par m5, ni portable en branche 2, le levier de cible ne s'ouvrant qu'en dernier, et sous conditions (point 16 ; P694). La réécrire en branche 2, ou prolonger la dérogation : au mainteneur, au cadrage de cette branche.

## Annotation du 31/12/2026 : ouverture du levier de taux, précisions avant le code (P723 à P729)

Par `architect`, avant tout code de la branche 2 (`claude/premiere-tranche`, PR #344), sur décisions du mainteneur du même jour (`docs/feuille-de-route.md`, § 4). Le texte ci-dessus n'est pas réécrit. Ce qui est dit « constaté » a été lu dans le code à `dc330be` ; le reste est à faire.

**1. Nom du levier (points 14 et 18).** `ecart_taux`, lu par le bloc 8 ; unité « par an, taux de flux », déjà au vocabulaire fermé ; valeur neutre 0,0. Constaté : BC1 pose encore i_CB = i^règle (`blocs/banque_centrale.py`, `phase_1`), aucun levier n'est déclaré et `leviers/` ne contient aucun code.

**2. Comparaison appariée (point 7).** Écarts au contrôle apparié, valeur du tour et cumul, aux tours 12, 24, 60 et 120 (P723) : **fonctions pures dans `observation/`**, qui reçoivent deux séries relevées et n'importent rien de plus que `etat` et `noyau`. L'interface met en forme, elle ne calcule pas. Chaque grandeur y porte définition, unité, dénominateur et fenêtre.

**3. Imports de l'interface (complète le point 7).** À la liste du point 7 s'ajoutent deux modules du moteur :
- `moteur.parametres.ensemble`, pour les tables que `scenarios.initial.etat_initial` demande en argument (constaté) ;
- `moteur.diagnostics`, pour les arrêts (ci-dessous).

`blocs`, `noyau` et `moteur.ordonnanceur` restent interdits : les `EntreesDuTour` viennent de `leviers/`, l'ordonnanceur d'`assemblage`. Constaté : `IMPORTS_ADMIS` (`tests/unitaires/test_observation.py`) n'a de ligne ni pour `leviers` ni pour l'interface, à ajouter dans les commits qui les créent ; cette table raisonne par couche, il faut donc un contrôle de plus pour l'interdiction de `moteur.ordonnanceur`.

**4. Arrêts.** Constaté : un pas peut s'arrêter par `ArretMoteur` (`moteur/diagnostics.py`) ou par `ArretNoyau` (`noyau/diagnostics.py`), deux familles sans ancêtre commun autre qu'`Exception` ; les outils importent les deux. L'interface ne pouvant importer `noyau`, `moteur/diagnostics.py` **exposera le couple des deux types**, seul endroit où elle les lit. `moteur` importe déjà `noyau`, et `noyau` n'importe aucune autre couche : aucun cycle. Aucun arrêt n'est rattrapé pour continuer : l'interface le montre et s'arrête.

**5. Saisie (complète le point 19).**

| Décision | Règle |
|---|---|
| **P727**, « Cible de 2 % seulement » | la première tranche refuse toute autre cible, avec un message clair. C'est une limite d'usage, non un domaine du moteur : les tests du levier couvrent aussi 0 et 10 % |
| **P728**, « Oui, dès 3 points » | alerte si l'écart saisi est d'au moins 3 points **et** dépasse l'écart en place ; aucune quand le joueur réduit un écart, de 4 à 3 par exemple |
| **P729**, « Signaler et continuer » | « taux décidé ≥ 0 » se contrôle au moment de l'ordre. Si le taux devient négatif pendant le maintien, il est affiché tel quel, avec une mention, et la partie continue : ni refus, ni écrêtage. Rien n'est préjugé de #223 |

La question posée pour P729 portait sur le maintien. Pour un ordre sur un tour futur, dont la prescription est inconnue à la saisie, le même traitement est proposé, **à confirmer** par le mainteneur.

**Complément au point 5, 31/12/2026 (P734 à P736).** Trois réponses du mainteneur, postérieures au texte ci-dessus ; la deuxième lève son « à confirmer ».

| Décision | Règle |
|---|---|
| **P734**, « Accepter et signaler », précise P702 et P729 | seule une baisse saisie (écart sous la valeur neutre) est refusée si elle mène à un taux négatif. Quand la prescription est elle-même négative, « suivre la règle » ou une hausse trop petite pour repasser au-dessus de zéro est accepté, avec une mention |
| **P735**, « Signaler et continuer », complète P729 | ordre sur un tour futur : la cible et la hausse maximale sont contrôlées à la saisie, le signe du taux ne l'est pas. S'il s'avère négatif le moment venu, il est signalé et la partie continue |
| **P736**, « Oui, au moment du geste », précise P728 | l'alerte se déclenche aussi quand saisir, modifier ou annuler un ordre transforme l'ordre suivant déjà programmé (même levier, même pays) en hausse d'au moins 3 points. Une hausse déjà signalée ne l'est pas deux fois ; au tour où elle prend effet, une simple ligne d'information |

Pour P728 et P736, l'« écart en place » d'un ordre futur est celui qui vaut juste avant cet ordre dans le programme, non celui du tour en cours. Exemple de P736 : +4 points au tour 1, +3 au tour 7 ; un retour à la règle au tour 4 fait de l'ordre du tour 7 une hausse de 0 à +3, signalée au tour 4.

Lecture retenue pour P728 et P736 (avis de `jeu`) : l'alerte vise le **niveau** de l'écart, non la taille de la marche ; passer de 2 à 3 points alerte, passer de 0 à 2,5 n'alerte pas. La ligne d'information du tour où l'ordre prend effet donne les deux valeurs, l'ancienne et la nouvelle, et s'affiche avant de jouer ce tour.

*Annotation du 31/12/2026 (P744).* Lecture **confirmée par le mainteneur** à la démonstration du rang 6, « Oui, le niveau total » : l'alerte se déclenche quand l'écart atteint 3 points et dépasse l'écart en place (de 2,5 à 3, alerte ; de 0 à 2,9, aucune). Dans la ligne de P736, « hausse d'au moins 3 points » se lit de même : une hausse qui porte l'écart à 3 points ou plus.

Choix de session (P666) : ressaisir la même valeur ne remet à zéro ni la durée affichée ni le rappel du 12e tour.

**6. Lieux à porter (points 16 et 26 ; P725, P726).** L'annotation P721 en nommait trois. Le lot en compte **six** ; ce sont, constaté par `grep`, tous ceux qui changent r̂\* en cours de trajectoire :

| Lieu | Fichier | Origine |
|---|---|---|
| `_a_la_main` (part « taux ») | `tests/unitaires/test_poids_du_taux.py` | P721 |
| `_moteur` | `tests/unitaires/test_epargne_et_borne_du_taux.py` | P721 |
| `plus_bas_taux`, par `derouler` | `outils/epargne_et_borne_du_taux.py` | P721 |
| `derouler`, et ses appelants à hausse non nulle | `outils/fermeture_trajectoires.py` | fiche T2, déjà visé par le point 16 |
| `derouler` (injections) | `outils/trajectoires_apres_choc.py` | version 1, déjà visé par le point 16 |
| `_hausse_de_taux_d_un_point` | `tests/invariants/test_socle_complet.py` | version 1, déjà visé par le point 16 |

- **Exception prolongée (P726, amendant P721)** : la seule part « cible » de `_a_la_main` continue de changer π\* en cours de trajectoire, jusqu'à l'ouverture du levier de cible, au plus tard à la clôture de la version 2. Sa part « taux » est portée.
- **D5 et cette exception ne se contredisent pas** : D5 vise r̂\* seul, l'exception π\* seule. Après le portage, `_a_la_main` ne doit plus écrire `r_hat_etoile`. Le `grep` de D5 trouvera encore des retouches de r̂\* à t = 0, que le point 10 admet ; elles se trient à la lecture.
- `sous_cibles` (`outils/lecture_inflation.py`), qui change aussi π\* en cours de trajectoire, relève du point 16 (« voie b, cible ») et non de P726 : son portage n'a pas d'échéance si le levier de cible ne s'ouvre pas.

**Complément au point 6, 31/12/2026 : le critère D2 précisé (P737).** Décision du mainteneur, « **Échelle naturelle (Recommended)** ». Le point 26 n'est pas réécrit ; son seuil de 10⁻¹² ne bouge pas, seul le dénominateur est précisé pour les séries proches de zéro.

- **Précision écrite en connaissant la mesure**, et déclarée comme telle. `monnaie` a comparé les deux voies sur 18 cas de 120 tours (sonde hors dépôt) : même économie hors r̂\*, i^règle et `ecart_taux` ; mais une série proche de zéro dépasse le seuil par arrondi. Exemple : i_D à π\* = 0, 2,3·10⁻⁸ en relatif pour 4,4·10⁻¹⁶ en absolu.
- **Règle** : à chaque tour, |nouvelle − ancienne| ≤ 10⁻¹² × max(|ancienne|, échelle naturelle). Le maximum évite de fixer un seuil de « proche de zéro » : une série passe si elle tient en relatif strict ou à son échelle.

| Série | Échelle naturelle | Origine |
|---|---|---|
| Taux, ratio (inflation et croissance comprises) | 1 | P737 |
| Flux monétaire | PIB nominal du tour, même pays, ancienne voie | P737 |
| Stock monétaire | la même | complété par `architect`, confirmé |
| Volume | PIB réel du tour, même pays, ancienne voie | complété par `architect`, confirmé |
| Indice de prix ou de salaire, toute autre série | aucune : relatif strict | complété par `architect`, confirmé |

- **Compléments confirmés** par le mainteneur le même jour, « **Confirmer (Recommended)** » : la règle du maximum, et les échelles des stocks, des volumes et des indices.
- **Publication** : l'écart relatif strict figure à côté de l'écart à l'échelle, pour chaque série ; tout dépassement du seuil strict reste donc visible.
- r̂\*, i^règle et `ecart_taux` diffèrent par construction : ils relèvent de D3, non de D2.

**Blocs 8 d'essai au portage** (choix technique de session, P666, sur avis de `monnaie`). Les variantes EM-R et à `a_pi` donné (`outils/blocs_des_options.py`) et `bloc_8_compose` (`tests/invariants/test_socle_complet.py`) reçoivent l'écart. `bloc_8_a_taux_tenu` (`tests/invariants/test_i1_fiches_7_et_8.py`), dont le taux est exogène, refuse un écart non nul par une exception ordinaire, ni `ArretMoteur` ni `ArretNoyau` : c'est une erreur d'essai, non un arrêt du modèle.

**Complément au point 6, 31/12/2026 : suivi des critères D1 à D5 (P738, P739).** Les six lieux sont portés (`07fb25b`, `242c4ed`, `2b91f7d`, `9cc8488`).

| Critère | Verdict | Constat |
|---|---|---|
| D1 | tenu | à écart nul, seule la variable `ecart_taux` s'ajoute (`4573c23`) ; fichier d'empreintes republié (`e63fc74`) |
| D2 | **manqué sur EM-R**, tenu partout ailleurs | seuil de 10⁻¹² à l'échelle naturelle (P737) |
| D3 | relu, visé | K-A, relecture de `monnaie` (31/12/2026), visa du mainteneur (P738) |
| D4 | tenu | reprise pendant un maintien, avec et sans journal (`7b95a57`) |
| D5 | tenu pour r̂\* | la part « cible » de `_a_la_main` change encore π\* (exception P726) |

- **D2 sur EM-R.** Cause établie : le levier injecte exactement h, là où l'ancienne voie injectait h(1 + π^e)/(1 + π\*). L'outil déclarait cette convention, la fiche T3 non. EM-R est une variante écartée (M54). Décision P739, « **Garder et annoter (Recommended)** » : la fiche garde ses anciennes valeurs, annotées (P269) ; cinq grandeurs y bougent au dernier chiffre, sans changer aucun verdict ni motif de M54. Le critère n'est pas déplacé : son échec reste publié.
- **D3 sur K-A.** Décision P738, « **Viser (Recommended)** », au vu du tableau porté par le message de `2b91f7d` :

| Grandeur | Avant | Après | Explication |
|---|---|---|---|
| Prescription moins taux décidé, tours 1, 3 et 12 | 0 | −1 point | la hausse n'est plus logée dans la règle |
| Taux neutre d'ouverture, tours 1 et 3 | 1,980 % | 1 % | décalage 0,01/1,02 retiré |
| Taux neutre d'ouverture, tour 12 (φ = 1 ; φ = 0) | 1,914 % ; 1,928 % | 0,934 % ; 0,947 % | même cause |
| Empreinte de `trajectoires_apres_choc.py` | `435eef66…` | `0db44c3d…` | séries ci-dessus |
| Arrondi de #340, séries concernées | 37 sur 924 | 36 sur 931 | 924 → 931 : la variable `ecart_taux`, une série de plus par trajectoire, depuis `4573c23` ; 37 → 36 : arrondi du portage |

L'économie simulée et le verdict de #88 sont inchangés.

**7. Reste ouvert : le taux après la fin de la partie (point 17).** Le principe de regarder après la fin est retenu (P724) ; la première tranche avertit seulement qu'un écart est encore en place au dernier tour. Le point 17 prévoit « le même journal, sans ordre nouveau », donc un écart maintenu ; `jeu` conseille le retour à la règle. À trancher avec la branche qui construira le prolongement ; le point 17 vaut jusque-là.

## Annotation du 31/12/2026 : taux négatif sans plancher, deux messages au joueur (M58, P747)

Par `architect`, avant le code (`docs/feuille-de-route.md`, § 1, rang 8). Le texte ci-dessus n'est pas réécrit.

**1. #223 est tranchée (M58).** « Le taux directeur peut-il descendre sous zéro sans limite ? » : « **Aucun plancher** ». « Rien n'est préjugé de #223 » (P729), le point 19 et « Ce que l'ADR ne règle pas » se lisent avec cette réponse. L'égalité « prescription + écart = taux » (M56) reste donc toujours vraie. À rouvrir quand les billets existeront.

**2. Taux des dépôts négatif (P747).** Le rapport dit les suites de mois où le taux des dépôts **appliqué**, celui de l'ouverture du tour, est négatif : premier mois, dernier mois, plus bas. C'est un fait typé d'`observation/`, sur le modèle du taux directeur négatif ; l'interface le met en phrase, sans calcul. Le mécanisme du taux des dépôts ne change pas (#167).

**3. Alerte sur une baisse programmée (P747, complète P728 et P735).**
- *Quand* : ordre sur un tour futur, écart sous la valeur neutre, et prescription **du tour en cours** + écart négative.
- *Effet* : l'ordre est accepté, avec une alerte qui donne le tour, l'écart, la prescription lue et le taux qui en résulterait. **Aucun refus nouveau** ; au tour en cours, le refus de P702 et P729 est inchangé.
- *Ce n'est pas une prévision* : la phrase dit « si la règle restait à… ». Le signal au passage sous zéro (P729) reste nécessaire.
- *Une fois* : ressaisir le même ordre ne la répète pas, comme pour P736.
- *Contrat de `saisir`* : la prescription du tour en cours devient obligatoire pour toute **baisse**, tour futur compris. Sans elle, l'alerte serait sautée en silence ; son absence est une erreur d'appel (`OrdreInvalide`), non un refus au joueur, l'interface la donnant toujours. Pour une hausse ou un retour à la règle sur un tour futur, `None` reste admis.
- *Type* : distinct de l'alerte de hausse ; `Saisie.alertes` porte les deux, dans l'ordre des tours.

**4. Renvoyé à la branche 7** : alerte de rigueur, déclenchée à un taux de zéro et sans interdiction (avis commun des experts), critère J3 (P751).

## Annotation du 01/01/2027 (relecture au code ; M58, P747)

Par `architect`. L'annotation du 31/12/2026 « taux négatif sans plancher » est exacte et **en vigueur depuis `bbc3752`**. **Limite constatée**, sans effet tant que tous les ordres sont saisis avant le mois 1 : le journal ne garde pas la prescription lue à la saisie. Un ordre futur saisi sans alerte, puis ressaisi à l'identique après une baisse de la règle, reste muet. À reprendre avec la saisie tour par tour.

## Annotation du 01/01/2027 : Dette-2, les leviers de référence ne sont pas des leviers (M53, P756 à P758 ; #338)

Par `architect`, avant le code ; en vigueur au commit `code:` du rang 5 de la ligne 26. Contrat : ADR 0014 et 0015, annotations du même jour (Dette-2).

1. **Rien ne change dans `assemblage`** : ni entrée, ni levier, ni argument. La dette visée est une grandeur d'ouverture, calculée en phase 0.
2. **Une décision du joueur ne déplace pas la dette visée** (P757). Elle se calcule aux leviers de référence, champs de la table `finances_publiques` déclarés à part. Quand τ_H, θ_Tr ou θ_G deviendront des entrées du tour (branche 7), publiées en phase 1, la phase 0 ne les lira pas : la propriété est tenue par l'ordre des phases, non par une précaution du code. Les champs de référence n'entrent jamais au catalogue des leviers ; ils reçoivent une valeur par archétype au J5.
3. **Levier de cible**, s'il s'ouvre (#54) : la dette visée suit la cible en vigueur, donc l'impôt change au tour où la cible change (réserve D12 de la fiche T2), à annoncer au joueur avant d'ouvrir le levier.
4. **Pas de levier de suspension du rappel** (fiche T2, § 7.6).
5. **Rapport** (P758). Cette branche ajoute **une phrase** ; `observation/` en tire les faits de `T_rap` et des tables, l'interface la met en mots, sans calcul ni chiffre écrit en dur (P439). En branche 7 : ligne d'impôt détaillée, montant du tour suivant, bornes des leviers.
   *[Annotation du 01/01/2027, après le code (`2c0f519`) : la partie 6 du rapport porte une phrase sur l'impôt et la dette, dont le taux est lu dans le champ `part_de_la_dette` de `Comparaison` (100 φ_b, en % par an) ; elle est absente si φ_b = 0.]*

Issues : #323 (objet) ; #135, #338, #340, #324, #56, #155, #223, #242, #247 (liées).

## Annotation du 02/01/2027 : borne de saisie ramenée à 3 points (P784, amende P702 ; point 19)

Par `architect`, avant le code ; en vigueur au commit `code:` de la borne (rang 4 de la ligne 27, PR #350). D'ici là, le catalogue porte 4 points.

- **Contrat** : à π\* = 2 %, un écart de plus de 3 points au-dessus de la prescription est refusé à la saisie, au tour en cours comme pour un tour futur (P735). Rien d'autre ne change : donnée du catalogue, contrôle par `leviers/`, domaine du moteur, refus et signalements d'un taux négatif (P729, P734, P747). La borne reste provisoire.
- **Motif** : avec la table calibrée, des hausses de 4 points en série mènent le taux sous zéro (fiche T1, § 9.5). Réponse du mainteneur : « 3 points », avis de `jeu` ; `monnaie` recommandait de garder 4 points et d'admettre un taux légèrement négatif (M58). Les deux avis : fiche T1, § 9.10 et 9.11.
- **Ce que la borne ne garantit pas** : un taux positif. Pire cas essayé à +3 : −0,02 % ; −0,11 % si un point de dépense est aussi coupé. Le moteur exécute ce taux et la restitution le signale.
- **Alerte** *(à confirmer à la rédaction ; confirmée ensuite le même jour, P789, ci-dessous)* : le seuil n'a pas été redécidé. Il reste « dès 3 points » (P702, P728, P744) : seul un écart de 3 points exactement le déclenche désormais, s'il dépasse l'écart en place. Le texte d'alerte que `jeu` proposait « si 4 points sont gardés » (§ 9.11, point 4) est sans objet.
- **Exemples antérieurs** : ceux qui portent un écart de 4 points (P728, P736) illustrent la règle de l'alerte, mais ne se saisissent plus.
- **Complément du 02/01/2027, alerte confirmée (P789)** : le mainteneur garde le seuil « dès 3 points » et ses conditions de déclenchement (P728, P736, P744). L'alerte porte désormais ce texte : « Si vous relâchez une hausse de cette taille puis la répétez, ou si un autre choc survient, le taux peut ensuite passer sous zéro. » Motif : la hausse étant limitée à 3 points, l'alerte ne se déclenche plus qu'au maximum, et elle doit dire le risque qui subsiste. À poser avec la borne et les messages de retrait (rang 4 de la ligne 27).

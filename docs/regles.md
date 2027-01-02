# Règles permanentes du projet

> Tenu par `architect` (#320 ; M51, P664, P665 ; ADR 0021). État au 02/01/2027, jusqu'à P789 et M58. La **partie 1** est à lire ; les parties 2 à 4 disent seulement où est rangé chaque numéro.

Le registre porte les règles de **conduite, de méthode et de critère** nées d'une décision du mainteneur. Les règles posées directement dans `CLAUDE.md`, les fiches d'agents ou `docs/agents/` n'y sont pas recopiées ; s'il en contredit une, c'est un défaut à signaler, pas un choix à faire.

**Quatre catégories** (`CONTEXT.md`, « Règle permanente ») :
- **règle** : oblige encore après la branche où elle est née → une ligne de la partie 1 ;
- **remplacée** : règle ou contrat qu'une décision postérieure a supprimé → partie 2 ;
- **contrat** : choix technique en vigueur, qui se lit dans son ADR, la spécification, une fiche ou le code → partie 3 ;
- **cas** : point réglé une fois → partie 4.

**Tenue.** Toute décision du mainteneur reçoit un numéro P (ou M) et dit si elle crée une règle ou règle un cas. `architect` la consigne dans la feuille de route, § 4, et range son numéro ici **dans le même commit**, dans une seule partie (une décision qui mêle règle et cas est rangée en règle). Une règle amendée garde sa ligne, avec le nouveau numéro ; une règle supprimée passe en partie 2. Une décision étiquetée *règle* dont l'objet est technique se range en contrat : c'est le cas de M45, M46, M49, M53 à M58, P697, P699, P702, P708, P711 à P713, P715, P718, P719, P727 à P732, P734 à P737, P744, P747 à P750, P756, P757, P764, P766, P767, P784 et P789. **La dernière décision P et la dernière décision M restent toujours dans la feuille de route, § 4** : le test y lit le plus grand numéro à ranger.

**Lire le texte d'une décision.** P1 à P659 et le texte de M1 à M38 : index en tête de `docs/feuille-de-route-historique.md`, figé. M39 et suivantes, P660 et suivantes : `docs/feuille-de-route.md`, § 4 ; un numéro qui n'y est plus se lit dans git (`git log -S'**P660**' -- docs/feuille-de-route.md`). `D-n` : inventaire de la revue de version 1 (`git show 5bf7538:docs/revue-de-version.md`, rubrique 2). `A:…`, D1 à D13, G1, F2, S1, S2 : décisions sans numéro, historique, partie A, § 4.

**Format**, lu par un test : quatre parties `## 1.` à `## 4.` ; en partie 1, chaque règle est une ligne de tableau qui commence par « Quand », ses numéros en deuxième colonne ; une plage s'écrit « P3 à P8 ».

## 1. Règles en vigueur

« Registre seul » : la règle n'est écrite nulle part ailleurs.

### 1.1 Décider et organiser

| Règle | Sources | Aussi écrite dans |
|---|---|---|
| Quand un bloc demande une approche, l'instruire sur fiche comparative, références vérifiées à l'appui ; le mainteneur décide, jamais un agent. | M2, M3 | `CLAUDE.md`, « Choix d'approche » ; `docs/exigences.md` § 2.2, § 2.3 |
| Quand une décision est prise, dire si elle crée une règle ou règle un cas, et ranger son numéro au registre ; un cas sorti de la tête de la feuille de route se lit dans git, et l'historique ne grossit plus. | M51, P664, P665 | `CLAUDE.md`, « Décisions et vocabulaire » ; fiche `architect` ; ADR 0021 ; `CONTEXT.md` |
| Quand un choix technique est sans effet sur un résultat, un critère, un ADR ou un contrat partagé, la session le tranche seule et le note dans la PR ; mainteneur absent, une option recommandée sans désaccord entre agents s'applique avec la mention « à confirmer », sauf si elle touche un résultat, un critère, un ADR, un contrat partagé ou une décision M-n : arrêt et passation. | P666 | `CLAUDE.md`, « Choix technique » |
| Quand un résultat, un verdict ou un état publié demande un visa, le demander au vu du tableau mesuré : aucun visa d'avance, hors la seule exception de P668. | P667 | `CLAUDE.md`, « Changements de résultats » |
| Quand une calibration se fait en plusieurs commits, un seul visa, donné sur le tableau prédit avant le code, couvre chaque commit dont le résultat mesuré retrouve la prédiction à 10⁻⁹ près en relatif ; le moindre écart au-delà arrête le travail et revient au mainteneur. | P668 | `CLAUDE.md`, « Changements de résultats » |
| Quand des défauts restent après la reprise `coder` → `audit`, demander l'accord du mainteneur pour une seconde ; un défaut mineur peut être corrigé par la session, puis relu par `audit` ; sinon, issue proposée. | P669, D-596 | `CLAUDE.md`, « Circuits types » et « Workflows » |
| Quand un jalon s'ouvre, ses critères de passage sont ceux arrêtés d'avance par le mainteneur ; lui seul les change. | M19 | Feuille de route § 6 ; `routage.md` § 4.3 |
| Quand une branche achève un jalon, faire valider le passage avant la fusion et le consigner sur la branche ; s'il termine une version, il est prononcé à la clôture de sa revue. | P28, M39 | Feuille de route § 6 (version seulement) |
| Quand une version s'achève, faire sa revue avant de cadrer la suivante. | M39 | `CLAUDE.md`, « Revue de version » ; ADR 0020 |
| Quand une version s'achève, faire le bilan du routage (modèle, effort, relances, escalades) pendant sa revue. | P675 | `routage.md` § 8 ; `revue-de-version.md`, étape 9 |
| Quand une revue compte ses défauts pour le seuil de dix, ne compter que ceux qu'aucune issue ouverte avant la revue ne suivait. | P655, P659 | `revue-de-version.md`, « Seuil » ; ADR 0020 |
| Quand la version 2 (simulateur, J4) demande une branche de plus que son cadrage (dix, une onzième si le levier de cible s'ouvre, puis la revue de version), demander d'abord sa décision au mainteneur ; λ_e se recale une seule fois, après la branche emploi et la règle de taux, et le coût de désinflation reste publié « non tenu » jusque-là, sans arrêter les travaux ; une valeur sous la borne due à un changement de creux se publie « non probant ». | P704, P770, P785 | Feuille de route § 2, « Cadrage de la version 2 », et § 4 |
| Quand `app-review` travaille en revue de version, fixer son effort à l'appel. | P656 | `revue-de-version.md`, « Réglages » ; ADR 0020 |
| Quand `architect` ou un expert est consulté, choisir fiche, effort et modèle selon la matrice ; Fable dans les seuls cas prévus ou sur accord. | M23 | `CLAUDE.md`, « Routage » ; `routage.md` |
| Quand une session se termine, passer la main par `docs/handoff.md`, seul dans le dernier commit ; entre la demande et ce commit, ni question ni visa, puis arrêt. | P477, P504 | `CLAUDE.md`, « Handoff » ; `handoff.md` ; ADR 0018 |
| Quand un correctif rapide s'ouvre, sa PR est prête, jamais en brouillon. | D-566 | `CLAUDE.md`, « Git et GitHub » |
| Quand la feuille de route est mise à jour, garder sa tête à 60 000 octets au plus. | P76 | Feuille de route, en-tête |
| Quand un ADR annoté devient lourd, le consolider sans décision nouvelle (40 ko au plus) ; l'original annoté fait foi, sauf décision contraire du mainteneur (P674). | P76, P97 | `CONTEXT.md`, « ADR de consolidation » |
| Quand un contrat du noyau, de l'ordonnanceur, de l'état ou des paramètres se lit ou s'annote, seul l'ADR 0014 fait foi ; les ADR 0012 et 0013 en gardent les motifs, les mesures et les options écartées. | P674 | ADR 0014 ; `routage.md` § 4.2 ; `CONTEXT.md` |
| Quand une dépendance Python change, le faire à la main, une fois par version, dans un commit `repo:` à part, avec un tableau avant / après. | M51 | `CLAUDE.md`, « Changements de résultats » |
| Quand une pièce d'`archive/` sert de source, ne jamais la modifier ni employer la v1.7 ; le dossier est supprimé au plus tard à la fin de J6, ce qui doit survivre étant recopié avant. | M6, M10, M17 | `CLAUDE.md`, « Architecture » ; `docs/exigences.md` § 2.2 ; `CONTEXT.md`, « Archive », et feuille de route § 6 (échéance) |
| Quand une configuration est nommée, n'y associer aucun pays réel ; nommer la zone d'où vient une donnée est permis. | M17, P244 | `CLAUDE.md`, « Contraintes fortes » (interdiction seule) |

### 1.2 Critères et verdicts

| Règle | Sources | Aussi écrite dans |
|---|---|---|
| Quand un critère de bloc écrit avant l'essai n'est pas tenu sans erreur de code, publier « non tenu », le coder en échec attendu strict qui renvoie à une issue et poursuivre ; une condition d'arrêt atteinte entraîne arrêt et passation. | P134 | `CLAUDE.md`, « Règles des tests » (échec attendu seul) |
| Quand un critère est précisé après l'essai, le déclarer, et ne l'admettre que si le verdict est le même sous toutes les lectures du texte, mesure publiée. | P262 | `CONTEXT.md` |
| Quand un verdict est « non mesurable », « non probant » ou « sans objet », le publier ainsi, distinct de « tenu ». | D-613 | Fiche `audit` |
| Quand une variante de sensibilité sort du domaine d'un paramètre, la publier « hors domaine, sans objet », sans valeur de remplacement, avec la limite pour ce seul paramètre. | D-250 | Registre seul |
| Quand la valeur résolue d'une grandeur est nulle, la juger en absolu (10⁻¹²) et publier l'écart relatif ; la nullité se calcule sur les paramètres, ou se déclare avant l'essai, avec sa raison, si elle ne tient qu'aux règles. | P66, P100, P121 | Spécification, `sec:calibration` |
| Quand une mesure porte sur une grandeur « du tour n », la lire au pas où elle se forme (n − 1), pas dans la valeur retardée de l'état suivant. | D-348 | Registre seul |
| Quand un critère du J3 est cité, l'écrire « critère S1 (J3) », « S2 (J3) », « F2 (J3) ». | P456 | `CONTEXT.md` |
| Quand a_π et a_I sont instruits (#322), écrire avant l'essai un critère de marge de stabilité, en déclarant déjà connues la marge conjointe de 1,90 et la limite de 1,38 sur a_π (critère S1 (J3)). | P709 | Feuille de route § 2, rang 5 ; fiche `taux_et_anticipations.md`, § 8 |
| Quand on veut réintroduire une variante écartée pour instabilité, il faut une mesure qui contredit le motif publié, une décision du mainteneur, et un test au critère écrit d'avance. | P606 | `docs/exigences.md` § 2.8 ; spécification |
| Quand un rapport compare un scénario apparié à son contrôle, le lire sur 120 tours, aux tours 12, 24, 60 et 120, valeur du mois et cumul ; 120 tours est aussi la durée de partie par défaut, à confirmer au J7. | P723 | Registre seul |
| Quand une partie ou un scénario finit avec un écart de taux encore en place, en avertir le joueur ; l'effet après la fin se calcule à partir de la branche des restitutions du J4 (branche 10 du cadrage) et compte dans le score au J7. | P724 | Feuille de route § 2, « Après la fin de la partie » |
| Quand la branche des leviers budgétaires s'ouvre, juger d'abord l'équilibre entre taux et budget (1/2 ≤ R ≤ 2) ; « manqué » ou « non lu », n'ouvrir aucun de ces leviers sans accord du mainteneur, et ne choisir aucun coefficient d'après R. | P733 | Fiche `taux_et_anticipations.md`, § 9.5 ; feuille de route § 2, rang 7 |
| Quand un réglage qui touche l'effet du taux change, rejouer l'essai du critère 15 (`uv run python outils/critere_15.py`), au plus tard après le recalage de λ_e ; un échec revient au mainteneur, et les valeurs publiées sont mises à jour sous visa. | P740 | Fiche `banque_centrale.md`, § 9.6 ; feuille de route § 2, « À rejouer » |
| Quand l'essai du critère 15 est rejoué après un réglage du taux (P740), remesurer la plus petite part du plus grand écart de prix effacée douze mois après un retrait total, sans l'arrondir, et y accorder le message de retrait, dans les deux sens : 1/3 ou plus, « un tiers ou plus » ; de 1/4 à moins de 1/3, « un quart ou plus » ; entre 0 et 1/4, « une partie » ; 0 ou moins, phrase retirée. Le seuil du test suit le texte ; aucun arrêt. | P762 | Fiche `fermeture_budgetaire.md`, § 11.3 (texte qui fait foi) ; feuille de route § 2, « À rejouer » |
| Quand Dette-2 (#338), les réglages a_π et a_I (#322) ou λ_e changent, rejouer l'outil du critère CS-1 (plus forte rigueur sans taux directeur négatif) ; quand la branche des leviers budgétaires (branche 8 du cadrage) ouvre l'alerte de rigueur, la juger par le critère J3. La liste des critères de la fiche est fermée ; seul le mainteneur y ajoute (CT-9′, à côté de CT-9 et sans le remplacer). | P751, P763 | Fiche `titres_et_taux_negatifs.md`, § 2.4 et § 8 ; feuille de route § 2, rangs 3 et 7 |

### 1.3 Valeurs, sources et textes

| Règle | Sources | Aussi écrite dans |
|---|---|---|
| Quand la source d'une valeur n'est pas trouvée, garder la valeur et la déclarer « choix de conception, source non trouvée », avec son motif ; l'issue se ferme sur ce constat visé. | P208 | Registre seul |
| Quand un fait est remesuré en v3, le statut V exige un script d'`outils/` revu par `audit`, V+O une réexécution ; mesuré sur le v2.0, il reste un fait de la première tentative. | P1 | `CONTEXT.md` |
| Quand un chiffre qui fonde une règle ou un verdict est publié, une commande du dépôt le produit. | P566, M50 | `CONVENTIONS.md` § 4 (chiffres du moteur dans la spécification seulement) |
| Quand une valeur porte un verdict ou une phrase, la lier au texte par un test ; les autres vont au relevé, comparé après toute calibration. Le PDF est recommité une fois par branche, avec le dernier commit du texte. | M50 | `README.md` (relevé) ; `CONVENTIONS.md` § 7 (PDF) |
| Quand l'état de référence change, faire suivre la colonne « valeur résolue » de `tab:criteres-j3` et verser l'ancienne, barrée, au journal des mesures ; définitions et demi-largeurs ne bougent pas. | P209, M50 | `CONVENTIONS.md` § 4.3 et § 4.5 |
| Quand une fiche décidée, un verdict publié ou un message de commit poussé se révèle inexact ou périmé, le corriger par une annotation datée ou un renvoi, sans réécrire l'ancien texte ni l'historique poussé. | P269, D-570 | `docs/blocs/README.md` § 4 (fiches) ; `CLAUDE.md`, « Rigueur » (ancien verdict publié) |
| Quand le rapport affiche une grandeur calculée sur les séries (écart, cumul, répartition), la définir dans un tableau de la spécification, sans label `eq:observation-…` ni balise. | P743 | `docs/specification/CONVENTIONS.md`, § 2.1 |
| Quand un texte destiné au joueur contient un chiffre dérivé des paramètres, le calculer, jamais l'écrire en dur. | P439 | Registre seul |

### 1.4 Code et tests

| Règle | Sources | Aussi écrite dans |
|---|---|---|
| Quand du code est écrit : français, identifiants ASCII, symboles courts admis si la spécification les nomme. | M14 | Fiche `coder` ; `docs/exigences.md` § 4.2 |
| Quand un bloc entre dans le moteur, son code reste sans balise pendant la branche ; balises (`code:`) et labels (`docs:`) sont poussés ensemble, par issue. | P32, P62 | ADR 0008 (J2 seulement) |
| Quand un test nouveau est écrit, vérifier qu'un code volontairement fautif le fait échouer et déclarer les fautes non détectées ; `audit` le refait. | D-611 | Fiches `coder` et `audit` |
| Quand un test est en échec attendu, son motif porte l'issue, et la marque vise le cas précis et vérifie la cause ; tout autre échec fait échouer la batterie. | A:R-4 (M-1), D-681 | `CLAUDE.md`, « Règles des tests » (issue seule) |
| Quand un essai est sous choc, le comparer à un témoin sans choc ; choc non injecté : « non mesurable » et échec. Quand un banc part d'un état désaccordé de ses tables, le refuser. | M48, D-655 | Fiches `coder` et `audit` |
| Quand un test donne une valeur au code éprouvé, l'écrire comme le moteur ; seule une valeur de comparaison garde une écriture indépendante, avec sa tolérance. | D-619 | Registre seul |
| Quand un test unitaire a besoin du réseau, il saute hors ligne. | D-676 | Registre seul |
| Quand une mesure est longue, la confier à un outil d'`outils/`, commande et empreinte publiées ; les batteries n'en gardent qu'une version courte sans verdict, sauf exception décidée (essai F2 (J3), P493). | P455, P517, D-515 | Fiche `coder` |
| Quand la sortie d'un outil dépend de LAPACK ou d'une durée, publier son empreinte normalisée avec sa règle. | P569 | ADR 0008 ; `README.md` (description) |

### 1.5 CI, coût et références

| Règle | Sources | Aussi écrite dans |
|---|---|---|
| Quand un commit ajoute des tests, publier leur durée locale ; quand le job « Tests » dépasse 15 min sur la PR, le relancer une fois ; second dépassement : arrêt et compte rendu. | P360, P391, P494 | Fiche `coder` (durée locale) ; feuille de route (arrêt) |
| Quand un rang ajoute plus de 30 s de tests, en rendre compte avant le commit. | P455, P494 | Fiche `coder` |
| Quand le noyau seul dépasse 0,5 ms par pas en CI, le publier et l'expliquer, sans relance qui l'efface ni seuil relevé ; il ne bloque pas. | P631, M47 | `handoff.md`, « Lire la CI » |
| Quand un verdict de coût ou de premières références se juge en CI, le juger sur dix exécutions du même commit, fixées d'avance, sans prolongation. | P640, D-543 | Registre seul (rapportée par l'ADR 0003) |
| Quand l'image de la CI doit changer, une PR dédiée avec tableau avant / après ; un travail non requis rouge ou en alerte est lu et expliqué avant tout handoff. | M47 | ADR 0003 ; `README.md` ; `handoff.md` |
| Quand une calibration change les empreintes, la session écrit une référence par commit après visa ; en fin de branche, seules restent l'origine et la dernière. | P210 | `CLAUDE.md`, « Changements de résultats » (visa et écriture par la session) |
| Quand une valeur de référence tombe sous 0,001 en valeur absolue, la référence est refusée ; changer sa classe ou son échelle demande l'accord du mainteneur. | D-513 | `outils/regenerer_references.py` |

## 2. Règles et contrats remplacés

| Ancien | Remplacé par |
|---|---|
| P105 | M48 (CV-46, refus étendu à tous les blocs) |
| P133, P175, P301 | P666 |
| P135, A:14/10-8 | `CLAUDE.md`, « Git et GitHub » (création d'issue sur accord du mainteneur) |
| P136, P410, P412, P462 | P669 |
| P140, P149 | P324 ; P330 |
| P163 | P427, P435 (forme (L) de BC2 : dépendance déclarée, plus de continuum de Jensen) |
| P206 | P668 (même contenu, étendu à toute calibration) |
| P222 | M34 (table T1 ; fiche de calibration, § 7.7) |
| P229 | `CLAUDE.md`, « Création d'issue sur accord du mainteneur » (même contenu) |
| P234, P238 | P447 (borne haute 2,9) |
| P242, P256, P423, P433, P523, P529, P595 | `CLAUDE.md`, « Commit de republication » (#313) |
| P377, P441, P442 | P667 |
| P437 | `CLAUDE.md`, « Commit de republication » (#313) et règle 9 |
| P440 | ADR 0018 ; `CLAUDE.md`, « Handoff » |
| P543 | P551 ; P553 |
| D-548 | M51 (CV-42) ; `CLAUDE.md`, « Dépendances Python » |
| D-616 | #189 ; D-657 de l'inventaire |
| D-628 | M48 (CV-46) |

## 3. Contrats techniques

Ils s'appliquent, mais se lisent dans le texte indiqué, qui fait foi. Un numéro s'y retrouve en général par `git grep -n -w P33` ; à défaut, la section ou le fichier porte la règle sans le numéro.

| Texte qui fait foi | Décisions P et M | Sans numéro P ni M |
|---|---|---|
| ADR 0003 | P9, P639, P643 | D-469 |
| ADR 0005 | P247, P248 | — |
| ADR 0008 | P34, P562, P572, P574, P619 | — |
| ADR 0014 | P33, P40, P44, P51 à P54, P58, P59, P63, P65, P68 à P72, P80, P81, P88, P92, P93, P96, P106, P107, P110, P114, P120, P124 à P129, P138, P139, P145, P159, P165, P187, P188, P192 à P194, P196, P251, P258, P260, P265, P299, P407, P625, P626, P749, P756, P757 | A:07/10 1a-1 à 1a-4, N, C, R-1 à R-3, 14/10-3, 14/10-4, D-458 |
| ADR 0015 | P252, P500, P748, P766 | — |
| ADR 0016 | P297, P304 à P307, P309, P310 | — |
| ADR 0017 | P413, P414, P615, P632 | — |
| ADR 0019 | P502, P641 | — |
| ADR 0022 | P708, P719, P727 à P729, P734 à P737, P744, P747, P784, P789 | — |
| Spécification, `sec:objet` | P83 | — |
| Spécification, `sec:cadre` | P371, P422, P426, P431, P432 | — |
| Spécification, `sec:production` | P57, P67 | — |
| Spécification, `sec:travail` | P56, P236 | — |
| Spécification, `sec:prix` | P239, P259 | — |
| Spécification, `sec:menages` | P119, P123, P130, P131, P141, P283, P328, P331, P349, P458, P482, P546, P713 | — |
| Spécification, `sec:investissement` | P142, P150, P324, P330, P333, P336, P340, P370, P373 | — |
| Spécification, `sec:banque` | P77, P275, P350 | — |
| Spécification, `sec:banque_centrale` | P87, P95, P101, P102, P156, P157, P160, P273, P329, P338, P415, P427, P435, P447, P481, P483, P487, P602 | D-264, D-407 |
| Spécification, `sec:finances_publiques` | P158, P162, P164, P166, P168, P169, P241, P277, P311, P313, P314, P364, P368, P372, P376, P395, P396, P403 à P406, P408, P430, P526, P589, P718 | — |
| Spécification, `sec:calibration` | P91, P94, P161, P214, P220, P225, P226, P232, P233, P249, P428, P429, P445, P446, P449, P469 à P473, P492, P498, P501, P515, P524, P531, P534, P542, P544, P545, P547 à P549, P551 à P556, P558 à P560, P563, P571, P573, P575, P582, P593, P594, P596, P603, P644, P646, P649 | D1-D13, G1, F2, S1, S2, D-6, D-16, D-46, D-158, D-368 |
| Spécification, `sec:validation` | P261 | — |
| Spécification, `sec:ecartees` | P268, P276, P464, P617, P636 | — |
| Spécification, `sec:chantiers` | P576 | — |
| `docs/blocs/banque_centrale.md` | P78, P108 | — |
| `docs/blocs/banque_centrale.md`, § 9.6 | P730 à P732 | — |
| `docs/blocs/calibration.md` | P148, P205, P213, P215, P216, P218 | — |
| `docs/blocs/fermeture_budgetaire.md`, § 11, critère 4 : horizon du critère S2 (J3), amende P544 et P552 (`sec:calibration`) | P767 | — |
| `docs/blocs/finances_publiques.md` | P2, P578, P579 | — |
| `docs/blocs/production.md` | P73 | — |
| `docs/blocs/taux_et_anticipations.md`, § 2.6 | P697, P699 | — |
| `docs/blocs/taux_et_anticipations.md`, § 8 | P702, P711, P712, P715 | — |
| `docs/blocs/travail.md` | P50 | — |
| `.claude/settings.json` | P478 | — |
| `.github/workflows/ci.yml` | P346 | — |
| `outils/concordance_spec_moteur.py` | — | D-623 |
| `outils/contre_epreuve_financement.py` | P618 | D-692 |
| `outils/empreintes_des_bancs.py` | P173, P183 à P186, P189, P197 | D-675 |
| `outils/etat_stationnaire.py` | P24, P281, P319 à P321 | D-638, D-668 |
| `outils/linearisation.py` | P480 | — |
| `outils/maquette_conjointe.py` | P23, P444, P466, P495, P512 | D-12, D-665, D-666, D-677 |
| `outils/mesures_longues.py` | P587 | — |
| `outils/mesures_publiees_241_252.py` | P591, P592 | — |
| `outils/ratio_de_sacrifice.py` | P533 | D-330, D-331, D-332, D-333, D-618 |
| `src/nations/observation/serie_test_zero.py` | — | D-659 |
| `tests/invariants/bornes_sous_chocs.py` | P365 | — |
| `tests/invariants/conftest.py` | — | D-635 |
| `tests/invariants/generateur_j2.py` | — | D-696 |
| `tests/invariants/test_archive_intacte.py` | — | D-625 |
| `tests/invariants/test_attraction_f2.py` | P493 | D-669 |
| `tests/invariants/test_bornes_sous_chocs.py` | P358, P525, P612, P750 | — |
| `tests/invariants/test_socle_complet.py` | P285 | — |
| `tests/invariants/test_stabilite_lineaire.py` | P448 | — |
| `tests/references/etat_stationnaire.txt` | — | D-663 |
| `tests/unitaires/test_compositions_cadre.py` | P638 | — |
| `tests/unitaires/test_concordance_maquettes.py` | P764 | — |
| `tests/unitaires/test_contre_epreuve_financement.py` | — | D-654 |
| `tests/unitaires/test_etat.py` | P202 | — |
| `tests/unitaires/test_etat_stationnaire.py` | P282 | D-569 |
| `tests/unitaires/test_finances_publiques.py` | P170 | D-56 |
| `tests/unitaires/test_maquette_conjointe.py` | P235 | — |
| `tests/unitaires/test_mesures_publiees_241_252.py` | — | D-674 |
| `tests/unitaires/test_moteur_temps.py` | P82 | — |
| `tests/unitaires/test_rattrapage_du_niveau_des_prix.py` | — | D-379 |
| `tests/unitaires/test_remesurer_v2_production.py` | — | D-626 |
| `tests/unitaires/test_scenarios_stationnaire.py` | P263 | — |
| Colonne « Où elle est consignée » du tableau des M, `docs/feuille-de-route.md`, § 4 | M1, M4, M5, M7 à M9, M11 à M13, M15, M16, M18, M20, M22, M24 à M38, M45, M46, M49, M53 à M58 | — |

## 4. Cas

Ils réglaient un point (visa, périmètre, création d'issue, branche close) et n'obligent plus. Un cas encore ouvert est suivi par son issue ou par la feuille de route.

| Série | Numéros |
|---|---|
| P | P3 à P8, P10 à P22, P25 à P27, P29 à P31, P35 à P39, P41 à P43, P45 à P49, P55, P60, P61, P64, P74, P75, P79, P84 à P86, P89, P90, P98, P99, P103, P104, P109, P111 à P113, P115 à P118, P122, P132, P137, P143, P144, P146, P147, P151 à P155, P167, P171, P172, P174, P176 à P182, P190, P191, P195, P198 à P201, P203, P204, P207, P211, P212, P217, P219, P221, P223, P224, P227, P228, P230, P231, P237, P240, P243, P245, P246, P250, P253 à P255, P257, P264, P266, P267, P270 à P272, P274, P278 à P280, P284, P286 à P296, P298, P300, P302, P303, P308, P312, P315 à P318, P322, P323, P325 à P327, P332, P334, P335, P337, P339, P341 à P345, P347, P348, P351 à P357, P359, P361 à P363, P366, P367, P369, P374, P375, P378 à P390, P392 à P394, P397 à P402, P409, P411, P416 à P421, P424, P425, P434, P436, P438, P443, P450 à P454, P457, P459 à P461, P463, P465, P467, P468, P474 à P476, P479, P484 à P486, P488 à P491, P496, P497, P499, P503, P505 à P511, P513, P514, P516, P518 à P522, P527, P528, P530, P532, P535 à P541, P550, P557, P561, P564, P565, P567, P568, P570, P577, P580, P581, P583 à P586, P588, P590, P597 à P601, P604, P605, P607 à P611, P613, P614, P616, P620 à P624, P627 à P630, P633 à P635, P637, P642, P645, P647, P648, P650 à P654, P657, P658, P660 à P663, P670 à P673, P676 à P696, P698, P700, P701, P703, P705 à P707, P710, P714, P716, P717, P720 à P722, P725, P726, P738, P739, P741, P742, P745, P746, P752 à P755, P758 à P761, P765, P768, P769, P771 à P783, P786 à P788 |
| M | M21, M40 à M44, M52 |
| Sans numéro P ni M | A:R-5, 14/10-1, -2, -5, -6, -7, -9, Fable, Socle, Grille, Issues, D-32, D-211, D-300, D-351, D-353, D-374, D-408, D-549, D-615, D-621, D-690 |

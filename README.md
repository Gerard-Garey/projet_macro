# Nations & Marchés

Simulateur macroéconomique multi-pays à **cohérence stock-flux**, destiné à devenir un jeu multijoueur tour par tour mensuel : chaque joueur incarne un État (politique monétaire, finances publiques, cadre institutionnel) face à un secteur privé autonome qui réagit aux prix et aux décisions publiques. Le modèle n'est pas un outil de prévision : il vise des trajectoires qualitativement justes et explicables.

Le projet reprend sur un **moteur neuf, dit « v3 »**, une première tentative (spécification v1.5, moteur v2.0), dont l'échec est analysé dans l'ADR 0001. Ce qui prime : la concordance exacte entre spécification et moteur, la reproductibilité, la lisibilité des mécanismes pour le joueur.

Travail en cours : jalons et périmètre de la branche courante dans `docs/feuille-de-route.md`.

## Arborescence

| Chemin | Rôle |
|---|---|
| `src/nations/` | Moteur v3, en couches (ADR 0002) : `noyau` (comptes, seul lieu d'exécution des flux monétaires), `blocs` (un module par bloc de la spécification), `moteur` (ordonnanceur et paramètres typés), `etat` (schéma d'état, sauvegarde et reprise), `observation` (séries, sans effet sur la trajectoire), `scenarios` (état initial résolu, archétypes), `leviers` (commandes du joueur), `assemblage` (seule couche qui importe les blocs : les huit blocs réels, les entrées du tour, la boucle des pas ; ADR 0022), `interface` (saisie, appel du moteur, restitution, sans calcul économique) |
| `tests/unitaires/`, `tests/invariants/` | Batteries de vérification (propriétés, invariants d'architecture, budget de calcul) ; `tests/references/` : références de non-régression (critère H1) et sortie de référence du script d'état stationnaire, écrites sur visa du mainteneur, par la session principale seulement |
| `outils/` | Scripts de contrôle : concordance spécification ↔ moteur, matrices, état stationnaire sous forme fermée, compilation de la spécification ; contrôle des mots-clés de fermeture dans les messages de commit et le titre de PR ; relevé du coût du noyau et du socle complet dans les journaux de la CI ; calcul, comparaison et écriture des références de non-régression ; empreintes SHA-256 des trajectoires des bancs ; maquette linéarisée de la boucle conjointe des blocs 2 à 9 ; contre-épreuve des boucles du financement des entreprises ; rattrapage du niveau des prix ; écart de taux maintenu, retiré ou tenu en niveau, et plein emploi ; forme arithmétique historique (A) du taux neutre ; ratio de sacrifice et calibration de λ_e ; mesures longues du critère S2 (J3) ; trajectoires après choc ; mesures de linéarisation des clauses de I1 ; remesure des chiffres publiés de #241 et de #252 |
| `docs/specification/` | Spécification LaTeX (`nations_et_marches.tex`, PDF versionné) et ses conventions (`CONVENTIONS.md`) |
| `docs/blocs/` | Inventaire des blocs et fiches comparatives (origine de chaque approche) |
| `docs/adr/` | Décisions d'architecture et d'organisation |
| `docs/exigences.md`, `docs/feuille-de-route.md` | Cahier des charges ; jalons, décisions du mainteneur et versions du projet |
| `CONTEXT.md` | Glossaire du domaine et de l'organisation |
| `archive/` | Pièces de la première tentative, en lecture seule, jamais importées (dossier temporaire) |
| `CLAUDE.md`, `.claude/` | Règles de travail, sous-agents, workflows, hooks et skills de Claude Code ; `.claude/outils/controle_handoff.sh` contrôle le handoff à jour avant la sortie du brouillon |
| `docs/handoff.md`, `docs/agents/handoff.md` | Handoff de la branche de travail (passation entre sessions, ADR 0018) ; ses étapes et sa trame |
| `docs/agents/revue-de-version.md` | Revue de version : étapes, rapports des relecteurs, trames (ADR 0020) |
| `.github/` | CI, modèles d'issue et de PR, ruleset de `main`, Dependabot |

## Commandes

Python 3.12, géré par [uv](https://docs.astral.sh/uv/) (ADR 0003) : toute exécution passe par `uv run`, jamais par `python` seul (sur le poste Windows, `python` désigne l'alias du Microsoft Store).

Installer l'environnement verrouillé (Python 3.12, NumPy, pytest, selon `uv.lock`) :

```bash
uv sync --locked
```

Rapport de l'effet d'une décision de taux directeur, comparée au même pays sans décision, sur 120 mois (première tranche du simulateur, réglages provisoires ; `--aide` décrit le fichier d'ordres) ; sans argument, un point de plus pendant un an ; avec le second journal d'exemple, le même écart jamais retiré :

```bash
uv run python -m nations.interface
uv run python -m nations.interface src/nations/interface/journaux/hausse_maintenue.txt
```

Un journal est un fichier texte UTF-8, un ordre par ligne, « mois ; écart en points » ; 0 rend le taux à la règle. Limites de saisie : au plus 4 points au-dessus de la règle ; au mois 1, une baisse ne peut pas mener à un taux négatif ; plus tard, elle est acceptée, avec une alerte si la règle du mois 1, plus votre écart, donne un taux négatif. Le rapport signale les mois où le taux directeur ou le taux des dépôts est négatif. Code de sortie 0 (rapport), 1 (refus, arrêt du modèle ou rapport impossible à écrire, dit sur la sortie d'erreur) ou 2 (commande mal écrite).

Batteries de vérification (identiques, et dans le même ordre, dans `CLAUDE.md`, « Commandes », et dans la liste `BATTERIES` du workflow `circuit-technique` ; chacune est aussi une étape de la CI ; le test `tests/unitaires/test_batteries.py` le vérifie) :

```bash
uv run pytest -q tests/unitaires
uv run pytest -q tests/invariants
uv run python outils/concordance_spec_moteur.py --strict
uv run python outils/verifier_matrices.py --strict
```

Un succès inattendu d'un test marqué en échec attendu fait échouer la batterie (`xfail_strict`). La concordance applique le contrat de `docs/specification/CONVENTIONS.md` § 9 ; sans `--strict`, elle rend compte sans échouer.

Vérification des matrices des bilans et des flux de la spécification (tables `tab:matrice-bilans`, `tab:matrice-flux` et `tab:portes-monnaie` de la section du cadre, lues terme à terme ; contrat de `docs/specification/CONVENTIONS.md` § 9, « Script des matrices » ; défaut : la spécification) :

```bash
uv run python outils/verifier_matrices.py [--strict] [fichier.tex]
```

Sans `--strict`, elle rend compte sans échouer, sauf si le fichier est absent, illisible ou non UTF-8 (code 1 dans les deux modes). En `--strict` sur la spécification, c'est une batterie à part entière (ci-dessus) et une étape de la CI (« Matrices strictes », travail « Concordance spécification-moteur ») ; la batterie `tests/unitaires` la lance aussi.

État stationnaire du socle sous forme fermée (blocs 1 à 9, sans simulation ; grille π̄ × n_a × ν_G, ratios publiés avec définition, unité, dénominateur et fenêtre, comparaison aux valeurs publiées de la spécification ; formes fermées importées du seul résolveur `nations.scenarios.stationnaire`, que charge aussi l'état initial du moteur ; les formes jusqu'à la dette consolidée, et la dette visée, ont leur maison dans le module feuille `nations.moteur.formes_stationnaires`, dont il reprend les noms (ADR 0014 et 0015) ; pas de contrôle `un_pas`, résidus des règles et table des valeurs publiées indépendants du résolveur ; n'importe lui-même ni `archive/` ni aucun autre module de `nations` ; issues #84, #175 et #338) :

```bash
uv run python outils/etat_stationnaire.py [--nu-g-retenu X] [--json fichier]
```

Codes de sortie : 0 si tout se résout et que le plus grand résidu des contrôles est au plus 1e−12 ; 1 sur un refus de domaine (paramètre hors domaine ou borne supposée inactive par les formes fermées, par exemple plafond de E1 ou dividende de la banque) ; 2 si un résidu dépasse 1e−12 (la sortie est alors publiée en entier). Les tests de propriétés sont dans `tests/unitaires/test_etat_stationnaire.py`.

Maquette linéarisée de la boucle conjointe des blocs 2 à 9, écrite depuis les équations de la spécification, sans import de `src/` ni d'`archive/` (seul `outils/etat_stationnaire.py` est chargé) : rayons spectraux hors de la racine nominale, dans les deux régimes de l'emploi, lecture (c) du socle, grilles de vitesses et de gains, marge conjointe, couverture des intérêts, variantes écartées du financement des entreprises ; relevé des chiffres de stabilité cités par la spécification et les fiches, comparés à leur valeur publiée ; issue #65) :

```bash
uv run python outils/maquette_conjointe.py [--lignes] [--json FICHIER]
uv run python outils/maquette_conjointe.py --motifs-m27 [--json FICHIER]
```

Codes de sortie : 0 si chaque carte tient son point fixe, trouve sa racine nominale, garde la variété des identités invariante, ne franchit aucun coude et n'a, en 1/Γ̄, que les racines déclarées des stocks tenus en niveau, quels que soient les écarts aux valeurs publiées (ils sont publiés) ; 2 sinon ; sortie identique à l'octet d'une exécution à l'autre ; les tests sont dans `tests/unitaires/test_maquette_conjointe.py`. Une marge conjointe sans passage de 1 sur l'intervalle de bissection est publiée « ≥ 2,9 (domaine de a_π) », sans échec. La colonne « lignes » du relevé donne des repères stables (label de section, début de ligne de fiche), insensibles au décalage des lignes ; `--lignes` y met les numéros de ligne de la spécification et des fiches (issue #189 ; sans effet avec `--motifs-m27`). `--motifs-m27` ne mesure que le critère de l'issue #190 (motifs de la décision M27 à la table T1, décision P458) : code 0 si les contrôles de ce critère sont tenus, 2 sinon ; les conditions d'arrêt constatées sont publiées sans changer le code de sortie.

Ratio de sacrifice d'une désinflation sur le socle complet et calibration de λ_e (issue #163 ; source : L. Ball, 1994, chapitre 5 de *Monetary Policy*, tableau 5.3, p. 170, borne de 2,92 % d'une année de production par point) : SR_U, SR_Y, SR_Y^Ball et k_O à π̄₀ = 2 % (avec verdicts) et 10 % (sans verdict), forme linéaire, sensibilité à a_π et a_I, mode identifié D5, SR_Y^Ball sous la lecture D (lettre de Ball, sans verdict ; valeurs à λ_e = 2,3, 2,4 et 2,5 comparées à la spécification ; #261) ; contrôle du plateau sur les glissements du registre des prix (pas −12 à −1) de chaque trajectoire choquée (refus typé de la mesure s'il échoue) ; `--grille` applique la règle de choix sur la grille G′ = {0,20 ; 0,30 ; … ; 4,00}, contrôlée en monotonie sur {5 ; 6 ; … ; 12}, et publie aussi le point retenu sous la lecture D (plusieurs minutes) :

```bash
uv run python outils/ratio_de_sacrifice.py [--grille] [--strict]
```

Codes de sortie sous `--strict` : 0 tenu, 1 non tenu, 2 non concluant (contrôle en échec ; avec `--grille` seulement, courbe qui remonte ou point retenu au-delà de 4 ; refus typé du moteur ou de l'outil du critère S1, sauf le refus de la mesure d'une valeur de la lecture D, publié sur sa ligne (« non concluant », valeur non reproduite) sans effet sur le code ni sur les verdicts) ; sans `--strict`, toujours 0. À la table en vigueur, le code est 1 : depuis le rappel de dette (#338), la borne de 2,92 % n'est pas tenue à λ_e = 2,5 (3,18 %) et la règle de choix est non concluante, la courbe publiée remontant à λ_e = 0,3 et 0,4 ; `--grille --strict` rend 2 (recalage unique, #322). Les tests sont dans `tests/unitaires/test_ratio_de_sacrifice.py` et `tests/invariants/test_ratio_de_sacrifice.py`.

Contre-épreuve indépendante des boucles de la fiche « investissement et financement des entreprises » et des variantes écartées de sa règle de financement, écrite depuis la seule spécification et `outils/etat_stationnaire.py`, sans lire la maquette conjointe (pas complet du socle linéarisé, racine nominale retirée, état stationnaire de chaque variante par Newton, deux régimes de l'emploi ; publié, remesuré et écart pour chaque chiffre cité par la fiche ou par la spécification ; lignes « socle » des variantes mesurées sans valeur de la fiche, « — » en publié, écart et concordance ; issues #66 et #280) :

```bash
uv run python outils/contre_epreuve_financement.py [--json FICHIER] [--chrono]
```

Code de sortie 0 si les contrôles internes (sentier stationnaire, homogénéité, convergence de Newton, dérivabilité, seuil de λ_ti encadré par sa grille) passent, 2 sinon ; les écarts aux valeurs publiées sont publiés, jamais bloquants ; sortie identique à l'octet hors `--chrono`. La concordance des deux écritures des variantes est vérifiée par `tests/unitaires/test_concordance_maquettes.py`.

Rattrapage du niveau des prix après un choc sur le taux neutre d'ouverture et un choc d'anticipation, sur le socle complet : les sept valeurs de l'énoncé destiné au joueur (`sec:banque_centrale-restitution`), avec les paramètres lus dans la table (issue #236) :

```bash
uv run python outils/rattrapage_du_niveau_des_prix.py [--strict]
```

Codes de sortie sous `--strict` : 0 reproduit, 1 discordance, 2 non concluant ; sans `--strict`, toujours 0. À la table en vigueur, le code est 0 depuis le rappel de dette (#338). Les tests sont dans `tests/unitaires/test_rattrapage_du_niveau_des_prix.py`.

Forme arithmétique historique (A) du taux neutre (BC2) sur le socle complet, que le moteur n'exécute plus depuis P415 : terme de Jensen, arrivée du taux neutre et du niveau des prix, contrôles de validité K1 à K4 (issues #131 et #288) ; neuf trajectoires de 14 228 pas, environ 1 min, hors des batteries (la forme en vigueur, en logarithme, y reste jugée) :

```bash
uv run python outils/forme_arithmetique_131.py [--court] [--strict]
```

La dernière ligne de la sortie porte l'empreinte SHA-256 des lignes précédentes, à comparer sur une même machine seulement. `--court` : essai de la chaîne sur 240 pas, sans verdict. Codes de sortie sous `--strict` : 0 contrôles tenus, 2 non concluant ou mesure interrompue ; sans `--strict`, 0. Les tests sont dans `tests/unitaires/test_forme_arithmetique_131.py`.

Mesures longues du socle complet à leur horizon en demi-vies : critère S2 (J3) (27 branches de vitesses et de gains, chocs (G), (π\*), (π^e) et (Gp), aux trois π̄) et classement de E-8b (issues #256 et #211 ; P517) ; environ 1 305 s sur un processus (mesure publiée par la spécification, « Critère S2 (J3), verdict »), hors des batteries :

```bash
uv run python outils/mesures_longues.py [--pi 0,0.02,0.1] [--branches NOMS] [--chocs G,pi*,pi^e,Gp] [--sans-e8b | --e8b-seul] [--court] [--strict]
```

Noms de branches de la maquette séparés par `;`. Sortie déterministe ; son avant-dernière ligne porte l'empreinte SHA-256 brute des lignes précédentes, sa dernière l'empreinte SHA-256 des mêmes lignes normalisées (règle R271 étendue, #277 : enveloppes et Δ_min à deux chiffres significatifs ; t½/κ des lignes de jugement et des lignes « t½/κ (κ < 0,7 », κ_b et κ_c des lignes de jugement, t½ et P des racines lues (« t½ = … pas, lue à π̄ = ») à trois ; entiers et lignes de E-8b bruts), qui ne garde de ces grandeurs, lues sur des valeurs propres calculées par LAPACK, que les chiffres de la règle. `--court` : essai de la chaîne sur des horizons fictifs, sans verdict. Codes de sortie sous `--strict` : 0 tenu, 1 non tenu, 2 non concluant ou arrêt ; sans `--strict`, 0 ; un argument ou une sélection refusés donnent le code 2 dans les deux modes. Les tests sont dans `tests/unitaires/test_mesures_longues.py`.

Trajectoires après choc sur le socle complet : arrivée après un choc budgétaire permanent (θ_G × 0,95, 0,99, 1,01 et 1,05 sous φ = 1, ζ = 8 jugé et ζ = 4 en sensibilité, comparée à la forme fermée d'`outils/etat_stationnaire.py` ; racines de la forme fermée sous φ = 0 ; issue #88) et lectures des trajectoires de l'issue #111 ; fonctions de jugement importées d'`outils/mesures_longues.py` ; environ 67 s, hors des batteries :

```bash
uv run python outils/trajectoires_apres_choc.py [--court] [--strict]
```

Le pied de la sortie donne la commande, le nombre de pas, les durées, puis deux empreintes SHA-256 des lignes précédentes : brute, et normalisée (durées remplacées par `<durée>`, puis chiffres lus sur LAPACK ramenés par la règle R271 étendue d'`outils/mesures_longues.py` ; règle R277-2, #277), seule comparable d'une exécution à l'autre. `--court` : essai de la chaîne sur des horizons fictifs, sans verdict. Codes de sortie sous `--strict` : 0 tenu, 1 non tenu, 2 non concluant, arrêt ou contrôle de composition non tenu ; sans `--strict`, 0 ; une exception non typée donne 2 dans les deux modes. À la table en vigueur, le code est 0 ; à ζ = 4, les quatre cas sont exécutés et publiés hors du verdict (P716). Sous φ = 0, le libellé « point stationnaire de la forme fermée ; attraction non établie (spectre local non mesuré) » (P717) est réservé aux racines du domaine de la condition C51 ; une racine hors de ce domaine est « racine de la forme fermée hors du domaine C51 ; non classée » (#274). Les tests sont dans `tests/unitaires/test_trajectoires_apres_choc.py`.

Mesures de linéarisation des clauses du critère I1 jugées par l'issue #267 : gain statique de la demande au taux réel G₀ = −∂θ_G/∂r̂\* à norme et taux de référence tenus, aux neuf points jugés sous φ = 1 et sans verdict sous φ = 0 (lignes 19 (i), 21 et 8-4) ; période de la boucle combinée à prix figé (ligne 4) ; rayon ρ_b de la lecture (b) de la clause II.7 de l'ADR 0008 et ses décompositions (ligne 8-5) ; carte d'un pas de l'outil du critère S1 (J3) (`outils/linearisation.py`), importée sans modification ; environ 2 s, hors des batteries :

```bash
uv run python outils/mesures_de_linearisation.py [--strict]
```

Le pied de la sortie donne la commande, les durées, puis deux empreintes SHA-256 des lignes précédentes : brute, et normalisée (règle R271 étendue d'`outils/mesures_longues.py`, sans effet sur cette sortie, puis durées remplacées par `<durée>` et résidus lus sur LAPACK remplacés par `<résidu>` ; lectures, seuils, verdicts et distance de hausse restent bruts ; règle R277-3, #277), seule comparable d'une exécution à l'autre. Codes de sortie sous `--strict` : 0 si les clauses jugées sont tenues et ρ_b publié, 1 si une clause est non tenue (sans arrêt ni non déterminant), 2 sinon (non déterminant, arrêt, ρ_b non publié, refus typé) ; sans `--strict`, 0 ; une exception non typée donne 2 dans les deux modes. À la table T1, le code est 1 : la ligne 4 est non tenue, en échec attendu déclaré avec l'issue #272. Les tests sont dans `tests/unitaires/test_mesures_de_linearisation.py`.

Remesure des chiffres publiés de la propriété de l'issue #241 (groupe a : arrivée après une marche de cible, 6 000 pas, comparée aux formes fermées en lecture (α) ; environ 22 s) et de la nature de la paire de l'issue #252 (groupe b : écarts de module des cas de nature non robuste, contrôle de la racine suivante, participations, vecteur propre, élasticités, poids du capital ; environ 3 s) ; compose les fonctions d'`outils/mesures_longues.py`, d'`outils/etat_stationnaire.py` et des outils du critère S1 (J3), sans les recopier ; issue #270, hors des batteries :

```bash
uv run python outils/mesures_publiees_241_252.py [--groupe a|b]
```

Une ligne par chiffre : publié, mesuré, reproduit ou non, à l'arrondi publié ; lignes d'information « à publier », non comparées. Le pied donne deux empreintes SHA-256 des lignes précédentes : brute, et normalisée (valeurs du groupe b, issues de LAPACK, à l'arrondi publié). Code de sortie 0 si tous les chiffres sont reproduits, 1 sinon, 2 si la mesure est interrompue (refus typé, ou exception non typée, trace sur la sortie d'erreur) ou un argument refusé. Les tests sont dans `tests/unitaires/test_mesures_publiees_241_252.py`.

Sondes des chiffres publiés qui fondent une règle ou un verdict, réécrites d'après leur protocole (masquage et desserrement de la tolérance du noyau, rejeu exact, règle antérieure à M35, refus de crédit, formes de l'encaisse visée) ; issue #310, hors des batteries :

```bash
uv run python outils/sondes_publiees.py <sonde>|toutes [--processus N]
```

Codes de sortie : 0 si chaque verdict est tenu et chaque grandeur macroscopique comparée reproduite, 1 sinon, 2 si la mesure est interrompue ; les grandeurs de pur arrondi, propres à une machine, sont imprimées sans effet sur ce code. Chaque sonde se mesure sur le banc de sa publication (η_D = 0), puis sur le banc en vigueur ; depuis #340, une forme écartée de l'encaisse visée ne s'arrête plus sur le banc en vigueur ; ce cas est retiré des arrêts publiés. Les tests sont dans `tests/unitaires/test_sondes_publiees.py`.

Plage admissible et sensibilité de long terme des leviers budgétaires (τ_H, θ_G, θ_Tr) : bornes et leur motif, variation de l'état d'arrivée par pas unitaire du levier, points d'illustration, décomposition du mouvement de la dette ; plage d'usage limitée au domaine garanti de l'investissement (10 points d'écart de taux réel au plus) ; formes fermées seules, aucune trajectoire ; issues #299 et #340, hors des batteries :

```bash
uv run python outils/plage_des_leviers.py
```

Code de sortie 0, ou 1 si un contrôle n'est pas tenu. Les tests sont dans `tests/unitaires/test_plage_des_leviers.py`.

Épargne des ménages sensible au taux : bloc réel comparé, sur 120 tours, à la forme composée hors du moteur (critère 2 de l'issue #340, conventions du projet et lecture à la lettre), exigences de la fiche `docs/blocs/taux_et_anticipations.md` sous les deux, sensibilité à η_D et plus bas taux directeur après une hausse ; environ 2 min 30 s, hors des batteries :

```bash
uv run python outils/epargne_et_borne_du_taux.py
```

Aucun argument ; la sortie ne porte ni date ni durée ; empreinte SHA-256 brute sur la sortie d'erreur. Code de sortie 0, ou 1 si le critère n'est pas tenu ou si un verdict diffère. Les tests sont dans `tests/unitaires/test_epargne_et_borne_du_taux.py`.

Rappel de dette dans l'impôt des ménages (#338, M53) : critères du § 11 de la fiche `docs/blocs/fermeture_budgetaire.md` mesurés sur le moteur réel, état de départ hors référence, trajectoires et arrivées contre celles de la fiche, choix budgétaires d'usage, transferts, part du rappel vue du joueur, et critères de l'épargne sensible au taux rejoués (cible, borne de saisie, poids du taux, rebond, message de retrait) ; environ deux minutes ; hors des batteries :

```bash
uv run python outils/rappel_de_dette.py [--phi-b X]
```

`--phi-b` refait le même essai à une autre force du rappel, en diagnostic ; les verdicts rendus ne sont alors pas ceux de la fiche. La sortie ne porte ni date ni durée ; empreinte SHA-256 brute sur la sortie d'erreur. Codes de sortie : 0 toutes les exigences tenues, 1 une exigence non tenue, 2 une exigence non mesurable et aucune non tenue, 3 contrôle d'arrêt manqué. Les tests sont dans `tests/unitaires/test_rappel_de_dette.py`.

Essai du critère 15 de la fiche 8 (#56, P730 à P732, P740) : effet d'une hausse du taux directeur d'un point, tenue 12 tours par le levier (A) ou 120 tours à taux exogène (B), dans cinq configurations dont deux à dette élevée, avec les verdicts de P1 et P2 sous φ = 1 et les mesures sans verdict ; quelques secondes ; hors des batteries :

```bash
uv run python outils/critere_15.py
```

Aucun argument ; la sortie ne porte ni date ni durée ; empreinte SHA-256 brute sur la sortie d'erreur. Code de sortie 0, quel que soit le verdict, ou 1 si un choc n'a pas lieu ou si une configuration à dette élevée n'est pas admise. Les exigences sont contrôlées par `tests/invariants/test_critere_15.py`. À rejouer après tout réglage qui change l'effet du taux.

Écart de taux maintenu (#56), mesures sans verdict : écart d'un point sous φ = 1 et φ = 0 jusqu'à l'arrivée ou l'arrêt du moteur, plus bas taux directeur après une hausse de 4 points, taux tenu en niveau contre écart tenu, tours de plein emploi ; moins d'une minute ; hors des batteries :

```bash
uv run python outils/ecart_de_taux_maintenu.py
```

Aucun argument ; la sortie ne porte ni date ni durée ; empreinte SHA-256 brute sur la sortie d'erreur. Code de sortie 0, ou 1 si un choc n'a pas lieu. Les tests sont dans `tests/unitaires/test_ecart_de_taux_maintenu.py`.

Rigueur budgétaire et taux directeur négatif (#223, M58), critères CS-1 et CS-3 de la fiche `docs/blocs/titres_et_taux_negatifs.md`, mesures sans verdict : plus forte rigueur sans taux négatif, par cible et par levier, sur 120 et 720 tours ; profondeur et durée du taux négatif, capital et investissement ; environ 2 min ; hors des batteries :

```bash
uv run python outils/rigueur_et_taux_negatif.py
```

Aucun argument ; la sortie ne porte ni date ni durée. À rejouer après #338, #322 et tout nouveau λ_e. Les tests sont dans `tests/unitaires/test_rigueur_et_taux_negatif.py`.

Relevé des trajectoires d'avant l'excédent gardé au Trésor (#148, M57) et comparaison du moteur à ce relevé : critères CT-2, CT-9 et J1 de la fiche `docs/blocs/titres_et_taux_negatifs.md` ; quelques secondes ; hors des batteries. Le relevé est sorti du dépôt une fois le visa donné ; git le rend :

```bash
git show 29bf83d:outils/releve_titres_1464010.json > /tmp/releve_titres_1464010.json
uv run python outils/releve_titres.py --comparer /tmp/releve_titres_1464010.json
```

`--ecrire` en écrirait un nouveau, du moteur commité. Codes de sortie : 0 si CT-2 et J1 sont tenus, 1 sinon ou si une trajectoire s'arrête, 2 si le relevé est illisible ou d'une autre forme ; CT-9 se lit dans la dernière ligne, sans effet sur le code. Les tests sont dans `tests/unitaires/test_releve_titres.py`.

Fermeture après un choc budgétaire permanent : mesures des options de la fiche `docs/blocs/fermeture_budgetaire.md`, composées en mémoire, sans effet sur `src/` ; issue #317, hors des batteries : arrivées en forme fermée (étape 1, environ 1 min 40 s) ; stabilité et trajectoires (étapes 2 à 4, environ 7 min 30 s) ; mesures complémentaires hors critères, sans verdict (environ 11 min) :

```bash
uv run python outils/fermeture_budgetaire.py
uv run python outils/fermeture_trajectoires.py
uv run python outils/fermeture_complements.py
```

Aucun argument. Pour les deux derniers, la sortie ne porte ni date ni durée ; l'empreinte SHA-256 brute, sur la sortie d'erreur, n'est comparable que sur une même machine. Code de sortie 0, ou 1 sur un contrôle non tenu, sans rien publier. Les tests sont dans `tests/unitaires/test_fermeture_budgetaire.py`, `test_fermeture_trajectoires.py` et `test_fermeture_complements.py`.

Relance d'un outil long et comparaison à ce que la spécification publie (issue #309) : code de sortie, et empreinte normalisée, lue dans la spécification, pour `mesures_longues`, `trajectoires_apres_choc` et `mesures_de_linearisation` ; l'empreinte brute de `forme_arithmetique_131`, comparable sur une même machine seulement, ne donne qu'une alerte ; `mesures_publiees_241_252` n'a pas d'empreinte publiée, son code de sortie seul est jugé, comme pour `sondes_publiees` :

```bash
uv run python outils/empreintes_publiees.py NOM     # nom de l'outil, sans .py
```

Codes de sortie : 0 conforme, 1 écart, 2 non concluant (valeur introuvable ou ambiguë). Le workflow « Outils longs » (`.github/workflows/outils-longs.yml`), lancé à la demande, l'exécute pour les six outils, en parallèle ; ses travaux ne sont pas exigés pour fusionner. Les tests sont dans `tests/unitaires/test_empreintes_publiees.py`.

Relevé versionné des « Mesures publiées » des tests d'invariants (`outils/mesures_publiees.txt`), à comparer après un changement de calibration ou de règle : il liste les mesures qui ont bougé ; celles qui portent un verdict ou une phrase de la spécification sont, elles, liées au texte par les tests (`tests/invariants/valeurs_liees.py`) ; issue #301, hors des batteries :

```bash
uv run pytest -q tests/invariants -n auto --dist loadfile -m "not budget" > journal.txt
uv run python outils/releve_des_mesures.py journal.txt [--ecrire]
```

Codes de sortie : 0 aucun écart, 1 écarts listés, 2 journal ou relevé illisible. Les tests sont dans `tests/unitaires/test_releve_des_mesures.py`.

Relevé du coût du noyau seul (C) et du socle complet, état initial compris (CT, critère G1), dans des journaux bruts du job « Tests » de la CI (un fichier `run_<run>_job_<job>.txt` par job, ou un répertoire de tels fichiers) : run, date, commit, image, processeur (« non journalisé » si le journal ne le porte pas), C et CT avec leurs cinq répétitions par exécution, puis, pour chacun, minimum, médiane, maximum et rapport max / min, sur l'ensemble, par image et par processeur (médiane d'une classe de processeur à partir de trois exécutions) ; enfin max CT × 1,60 en regard de 52/12 ms, sans verdict ; refus (code 2) d'un journal incomplet ou ambigu, d'un coût qui n'est pas le minimum de ses cinq répétitions, de commits différents, de deux journaux au même run ; bibliothèque standard seulement ; issues #105, #110 et #292. Pour une exécution déclenchée par `pull_request`, le commit relevé est le commit de fusion (`refs/pull/N/merge`), non la tête de la branche :

```bash
uv run python outils/releve_cout_ci.py <journaux…> [--commit SHA] [--json]
```

Références de non-régression du critère H1 (issue #293) : 4 674 valeurs du banc du test zéro (4 665 avant l'issue #340) (états aux pas 0, 120 et 720 pour π\* = 0, 2 et 10 % ; moyennes de B1 à B26 par bloc de 60 pas, graine 0, puis graines 1 à 10 depuis l'état perturbé de F2), comparées à `tests/references/test_zero.json` au seuil de 10⁻¹⁰, ou par nullité exacte pour les zéros par règle, jamais au bit : la comparaison vaut sur toute machine. La batterie `tests/invariants` la fait à chaque exécution (`test_references.py`) ; un échec nomme les grandeurs et signale un changement de résultat, à expliquer et à viser. Classes, échelles et limites : spécification, « Critère H1 (J3), verdict » :

```bash
uv run python outils/regenerer_references.py [--sortie FICHIER]                          # calcule, publie l'empreinte et les gardes
uv run python outils/regenerer_references.py --comparer tests/references/test_zero.json  # calcule et compare
uv run python outils/regenerer_references.py --publier                                   # étape de la CI au lancement manuel
uv run python outils/regenerer_references.py --journaux <journaux…> [--extraire REPERTOIRE]
uv run python outils/regenerer_references.py --ecrire-reference JOURNAL                  # ÉCRIT tests/references/
```

`--journaux` relève une campagne de dix exécutions dans les journaux bruts du job « Tests ». `--ecrire-reference`, réservée à la session principale après visa du mainteneur, écrit ensemble les deux fichiers de `tests/references/` depuis le journal d'une exécution de la plateforme de référence. Codes de sortie : 0 ; 1 critère non tenu, garde qui refuse, calcul en échec ou sortie du script différente ; 2 entrée refusée, écriture en échec ou campagne qui ne compte pas dix exécutions retenues. Les tests sont dans `tests/unitaires/test_regenerer_references.py`.

Contrôle à l'octet de la sortie du script d'état stationnaire (issue #179) : sa sortie standard, sans argument, doit être identique à `tests/references/etat_stationnaire.txt`, avec le code 0 ; une sortie vide est refusée. Il voit un calcul réordonné sans effet mesurable, que la comparaison au seuil des références ne voit pas. C'est une étape bloquante de la CI (travail « Tests »), pas une batterie : il ne vaut que sur la plateforme de référence :

```bash
uv run python outils/regenerer_references.py --controler-script
```

Codes de sortie : 0 identique, 1 différente (processeur, image, empreintes et premières lignes différentes publiés), 2 référence absente ou illisible. Un échec sans changement d'`outils/etat_stationnaire.py`, de `src/`, d'`uv.lock` ni de `.python-version` est un fait de plateforme (ADR 0003, point 4) : compte rendu au mainteneur, pas de régénération.

Empreintes SHA-256 des trajectoires de huit bancs (socle complet, avec et sans choc ; P87 ; J3-d1 ; essai pur), aux trois π\*, sur 720 pas : un événement par clôture de phase et par fin de pas, encodage documenté dans le script ; `--racine` exécute un autre arbre (version « avant » extraite avec `src/`, `tests/` et `outils/` : `git archive <sha> src tests outils | tar -x -C DOSSIER`) ; `--exclure-variables` retire des variables du pas ajoutées et déclarées de la sous-empreinte `variables`, pour juger le critère de P187 contre une référence mesurée sans exclusion, où ces variables doivent être absentes ; `--eta-D` construit les bancs avec une autre sensibilité de l'épargne au taux, et `--comparer` ne juge alors que les montants des flux : à 0, le moteur redonne au bit les flux d'avant l'issue #340 ; un fichier écrit avec cette option porte son η_D (clé `eta_D`) et ne se compare qu'avec elle ; `--phi-b` fait de même pour le gain du rappel de dette (clé `phi_b`) : à 0, le moteur redonne au bit les flux d'avant l'issue #338 ; code de sortie 0 identique, 1 écart de trajectoire, arrêt du moteur ou absence non établie d'une variable exclue, 2 refus (module ou bloc manquant, bloc non conforme ; variable exclue inconnue ou présente dans la référence, référence mesurée avec exclusion, référence écrite avec `--eta-D` ou `--phi-b` et comparée sans), 3 trajectoires identiques mais grandeurs d'ouverture différentes (écart à déclarer, P186, P189) ; avec `--exclure-variables`, les codes 0 et 3 valent critère de P187 tenu ; référence à jour : `outils/empreintes_des_bancs_e25dd76.json` (#338, rappel de dette) ; `outils/empreintes_des_bancs_91c70ed.json` (#148, rachat borné par les titres détenus) est celle d'avant le rappel, à comparer avec `--phi-b 0` ; `outils/empreintes_des_bancs_4573c23.json` (#56, levier de taux branché) est celle d'avant ce mécanisme, dont seul le banc « socle complet BF » s'écarte (code 1) ; `outils/empreintes_des_bancs_24ac60e.json` (#340) est celle d'avant le levier, à comparer avec `--exclure-variables ecart_taux` : le banc « socle complet BF » s'en écarte aussi depuis #148, seul des huit (code 1) ; `outils/empreintes_des_bancs_48181f4.json` (#293) est celle d'avant l'épargne sensible au taux, à comparer avec `--eta-D 0` : même écart du seul banc « socle complet BF » (code 1, #148) ; depuis #338, ces trois dernières se comparent en ajoutant `--phi-b 0` ; toutes sont à comparer sur une même machine seulement, les empreintes dépendant du jeu d'instructions du processeur ; les autres fichiers `outils/empreintes_des_bancs_*.json` sont historiques, dont `outils/empreintes_des_bancs_59e1c1b.json`, référence de la branche « forme du code » (#144, P173, P184), comparée depuis #150 (point 1) avec `--exclure-variables iB_BH iB_BBk iB_BCB` (P187) et dont les trajectoires actuelles s'écartent (code 1) :

```bash
uv run python outils/empreintes_des_bancs.py [--racine DOSSIER] [--bancs NOMS] [--pas N] [--ecrire FICHIER] [--comparer FICHIER] [--exclure-variables NOMS] [--eta-D X] [--phi-b X]
uv run python outils/empreintes_des_bancs.py --comparer outils/empreintes_des_bancs_e25dd76.json
uv run python outils/empreintes_des_bancs.py --phi-b 0 --comparer outils/empreintes_des_bancs_91c70ed.json
uv run python outils/empreintes_des_bancs.py --phi-b 0 --exclure-variables ecart_taux --comparer outils/empreintes_des_bancs_24ac60e.json
uv run python outils/empreintes_des_bancs.py --eta-D 0 --phi-b 0 --comparer outils/empreintes_des_bancs_48181f4.json
```

Mots-clés de fermeture d'issue hors du corps de la PR (`CLAUDE.md`, « Git et GitHub ») : lit tous les messages de commit d'un intervalle git, fusions comprises, et en option le titre de la PR ; signale chaque mot-clé de fermeture suivi d'un renvoi d'issue, emphase Markdown comprise ; le corps de la PR n'est pas contrôlé, les fermetures y sont voulues ; bibliothèque standard seulement ; issue #216, hors des batteries :

```bash
uv run python outils/mots_cles_de_fermeture.py origin/main..HEAD [--titre="titre de la PR"]
```

Codes de sortie : 0 rien trouvé, 1 au moins un passage (commit ou titre, ligne, passage), 2 contrôle impossible (intervalle mal formé, inconnu ou sans commit, historique superficiel, git absent). Les tests sont dans `tests/unitaires/test_mots_cles_de_fermeture.py`.

Compilation de la spécification (XeLaTeX ; MiKTeX sur le poste local, TeX Live en session cloud et en CI) :

```bash
bash .claude/hooks/preparer_latex.sh              # xelatex au PATH (ajouter --installer en session cloud)
bash outils/compiler_specification.sh             # passes XeLaTeX et contrôle du journal
```

Le PDF est versionné et recommité une fois par branche, avec le dernier commit du `.tex` ; la procédure complète est la skill `compiler-doc` (`.claude/skills/compiler-doc/SKILL.md`).

La CI (`.github/workflows/ci.yml`) exécute à chaque PR, à chaque push sur `main` et au lancement manuel (`workflow_dispatch`) : contrôles du dépôt, tests, concordance et matrices strictes, compilation de la spécification, sur `ubuntu-26.04`, plateforme de référence des résultats (ADR 0003) ; cette image est épinglée et ne change que par une PR dédiée, avec tableau avant / après (#311). Le travail « Tests » répartit les tests sur un processus par cœur logique (pytest-xdist, #312), sauf les mesures de coût et de durée marquées `budget`, exécutées seules dans des étapes à part (les gardes de durée larges, de 5 à 30 s, restent réparties) ; un dépassement du seuil du coût du noyau seul y est une alerte, ceux du budget du socle complet (critère G1) et de la part d'un bloc (P57) un échec (#297). Un travail non requis compare les empreintes des bancs à leur référence et devient rouge sur un écart, sans empêcher la fusion (#309, #329) ; sa conclusion et les annotations de la CI se lisent avant tout handoff (`docs/agents/handoff.md`, « Lire la CI »). Sur une PR, les contrôles du dépôt portent aussi sur les mots-clés de fermeture, dans les messages de ses commits et dans son titre ; un titre modifié après le dernier passage n'est relu qu'au push suivant, à la réouverture ou à la sortie du brouillon. Le travail « Tests » contrôle aussi, même après un test en échec, que la sortie du script d'état stationnaire est identique à l'octet à sa référence ; au lancement manuel, il publie en plus au journal les valeurs du critère H1 et cette sortie (`--publier`).

## Façon de travailler

Le projet est mené avec Claude Code : sous-agents spécialisés (pilotage, experts de fond `macro`, `monnaie` et `jeu`, réalisation, vérification), circuits de travail, règles Git et GitHub, traçabilité des changements de résultats. Tout est dans `CLAUDE.md`. En bref :

- **une branche de travail à la fois**, au périmètre fermé d'issues, PR brouillon dès sa création ; fusion par le mainteneur, par commit de fusion, CI verte ;
- **ceux qui écrivent ne vérifient pas, ceux qui vérifient n'écrivent pas** ;
- **toute affirmation sur le code s'adosse à une mesure** exécutée ; tout changement de résultat a son tableau avant / après et son visa ;
- **revue de version** : dans un projet mené par versions, chaque version achevée est relue en entier sur une branche réservée, avant le cadrage de la suivante : inventaire des décisions structurantes, quel qu'en soit l'auteur, relecture du fond, puis audit du code ; chaque constat de version est soumis au mainteneur par sa propre question ;
- **handoff en fichier** : la passation entre sessions est `docs/handoff.md`, rédigé sur demande du mainteneur et d'office en fin de branche de travail ; la PR ne sort du brouillon qu'avec le handoff en dernier commit ;
- l'origine de chaque bloc (v1.5, v2.0 ou nouvelle) est **décidée par le mainteneur** sur fiche comparative.

## Routage du modèle et de l'effort

`architect`, `macro`, `monnaie` et `jeu` tournent sur Opus par défaut : effort `medium` pour la routine et `high` pour le jugement, Fable réservé à une liste fermée de cas ou à l'accord du mainteneur, avec des plafonds d'escalade (`docs/agents/routage.md`, ADR 0006). Politique issue du modèle `Modele_vibe_code`, adaptée à ce projet ; ses critères se réévaluent à mesure que le projet évolue (après les dix premières consultations, puis à chaque point d'étape d'`architect`).

La revue de version a ses réglages propres (`docs/agents/revue-de-version.md`, ADR 0020) : relecture de fond par `macro-approfondi`, `monnaie-approfondi`, `jeu-approfondi` et `architect-approfondi` en effort `xhigh`, sur Opus, Fable étant proposé au mainteneur à chaque revue ; audit de tout le code par `audit` en effort `xhigh`, sur Opus, jamais Fable.

- **Où** : critères (matrice, contrats partagés, seuil « macro », plafonds) dans `docs/agents/routage.md` ; effort et plafond de tours de routine dans le frontmatter des fiches de base ; rôles dédoublés, effort et plafond de jugement dans `.claude/outils/fiches_jumelles.sh` (`ROLES`, `EFFORT_APPROFONDI`, `TOURS_APPROFONDI`), puis `bash .claude/outils/fiches_jumelles.sh` pour régénérer les fiches `-approfondi`.
- **Articulation** : les règles de `CLAUDE.md` priment (visa, décisions réservées au mainteneur, deux lectures d'une source).
- **Vérification** : `bash .claude/outils/fiches_jumelles.sh --verifier` (la CI) ; dans une session neuve, une consultation de chaque fiche puis `bash .claude/outils/bilan_journal.sh` (modèle réellement servi, journal local des sous-agents terminés, hook `SubagentStop`) ; les escalades, relances ciblées et arrêts sont notés dans la PR (section « Escalades, relances et arrêts »).
- **Limites** : un plafond de tours n'est pas un plafond de tokens ; l'effort effectif n'est pas observable dans le journal ; la politique ne supprime pas les angles morts des modèles.

## Sécurité du dépôt

Le dépôt est public. Réglages appliqués (`OWNER/REPO` : `Gerard-Garey/projet_macro`) :

- fusion par **commit de fusion seulement** (squash et rebase désactivés), wiki désactivé ;
- **secret scanning** et **push protection** activés ; **alertes et correctifs de sécurité Dependabot** activés ;
- Actions limitées à celles de GitHub (`github_owned_allowed`), jeton des workflows en lecture seule, actions épinglées par SHA ; uv et TeX Live s'installent par des commandes visibles dans le workflow, jamais par une action tierce (ADR 0003) ;
- ruleset **« Protection main »** : suppression et force-push interdits, PR obligatoire (fusion par commit de fusion, fils de discussion résolus), contrôles requis à jour avec `main`, sans contournement : « Contrôles du dépôt », « Tests », « Concordance spécification-moteur », « Compilation de la spécification ».

```bash
R=Gerard-Garey/projet_macro
gh api -X PATCH repos/$R -F allow_squash_merge=false -F allow_rebase_merge=false -F allow_merge_commit=true -F has_wiki=false \
  -f 'security_and_analysis[secret_scanning][status]=enabled' -f 'security_and_analysis[secret_scanning_push_protection][status]=enabled'
gh api -X PUT repos/$R/vulnerability-alerts
gh api -X PUT repos/$R/automated-security-fixes
gh api -X PUT repos/$R/actions/permissions -F enabled=true -f allowed_actions=selected
gh api -X PUT repos/$R/actions/permissions/selected-actions -F github_owned_allowed=true -F verified_allowed=false
gh api -X PUT repos/$R/actions/permissions/workflow -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
gh api -X POST repos/$R/rulesets --input .github/ruleset-main.json
```

Le ruleset est dans `.github/ruleset-main.json`. S'il existe déjà, le mettre à jour plutôt que d'en créer un second :

```bash
ID=$(gh api repos/$R/rulesets --jq '.[] | select(.name == "Protection main") | .id')
gh api -X PUT repos/$R/rulesets/$ID --input .github/ruleset-main.json
```

Un contrôle requis n'est satisfait que par un job de ce nom exact dans `.github/workflows/ci.yml` : renommer un job impose de mettre à jour le ruleset dans la même PR.

Libellés d'issues (tri de `docs/agents/triage-labels.md`, plus `bug`, `enhancement`, `documentation`) : `bash .github/creer_labels.sh Gerard-Garey/projet_macro`.

# Handoff — claude/j3-f1d-recalibration-lambda-e (11 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `1932d0e`, égale à `origin/claude/j3-f1d-recalibration-lambda-e`, arbre propre, aucune tâche en arrière-plan.
>
> Batteries :
> - **unitaires** : 2 569 passed, 2 skipped, 7 xfailed, mesurées sur l'arbre de `fb7fb2e`. `1932d0e` n'y ajoute qu'un JSON d'`outils/` ;
> - **invariants** : 1 047 passed, 3 skipped, 9 xfailed, aucun XPASS. Mesure de `coder` sur l'arbre du rang 2 **avant** les trois corrections mineures de l'audit, qui ne touchent que `tests/unitaires/`. Elles ne sont pas relancées sur la tête ;
> - **concordance** et **matrices** : « Aucun écart », sur l'arbre de `fb7fb2e` ;
> - SHA-256 de la sortie d'`outils/etat_stationnaire.py` : `90b4f184…`, remesuré.
>
> CI : `50f302e` verte (quatre jobs) ; `1932d0e` en cours à la rédaction. Fable : 0 sur 3.

## 1. Suite prévue

Ligne 15 quater, PR brouillon #260. La fiche de branche et le plan des rangs sont dans `docs/feuille-de-route.md` § 1 ; le § 1 dit encore « rang 0 », et sa mise à jour revient à `architect`.

**Faits** :
- **rang 0** : `69aa143`, `d5a6bf3` ;
- **rang 1, #244 (lecture C du pic)** : `a677ec9` (`code:`), `50f302e` (`tests:`) ;
- **rang 2, #257 (λ_e = 2,5)** :
  - `0ce870e` (`code:`) et `fb7fb2e` (`tests:`) ;
  - `1932d0e` : référence d'empreintes des bancs `outils/empreintes_des_bancs_0ce870e.json`, globale `21a618a2…`.

**Première action** : vérifier la CI de `1932d0e`, puis lancer le **rang 3 (#258)** : jugement et publication de S1, C5 et D5 à λ_e = 2,5. La trajectoire ne change plus. Les valeurs sont déjà mesurées dans le tableau du rang 2 (commentaire de la PR, ci-dessous).

**Ensuite** :
- rang 4 (#259) ;
- rang 5 : mesures « après », dont le job « Tests » de la CI sous 15 min ;
- rang 6 : passage unique de `docwriter`, un commit `docs:` par issue, chacun suivi du commit `tests:` qui retire ses marques ;
- rang 6 bis : fiches ;
- rang 7 : revue finale et `/code-review` ;
- rang 8 : consignation, puis handoff de fin de branche.

**Marques à retirer au rang 6**, après le `docs:` correspondant :
- **#244** : valeur liée au texte SR_Y^Ball, invariants ;
- **#257** : `test_lambda_e_publie_egal_a_la_table`, et λ_e retenu, SR_U(H), SR_Y(H) dans `test_valeurs_liees_au_texte_reproduites` ;
- **#258** : famille `258_socle` de `ECARTS_EN_ATTENTE` ;
- **#259** :
  - familles `259_finances_c62` et `259_fiches` ;
  - `test_valeurs_reproduites_a_la_precision_publiee` du rattrapage des prix.

**À republier par `docwriter`**, en plus des valeurs de la surface d'impact de `0ce870e` :
- libellé « la lecture B est la plus proche », remplacé par « B publiée en robustesse (M38) ; l'outil ne la fait entrer dans aucun verdict » ;
- règle de repli du creux, lue sur le pic sous C (interprétation de `monnaie`) ;
- pic au pas −14, présenté comme fin « structurelle » du plateau (le plateau effectif dure jusqu'à −13) ;
- marge du point 2,4 (2,9232 contre 2,92) ;
- documentation de la propriété de #241 : limites de S2 dans `sec:investissement-taux` (Δϱ ≠ 0 après un changement de π*) et portée de « l'arrivée ne dépend pas de η_r » (texte proposé par `macro`, commentaire de #241).

**Citations de Ball** (1993 ; 1994) : non relues le 11/12 (nber.org indisponible). `monnaie` doit les revérifier avant le rang 6.

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

- **Rang 1** :
  - audit léger conforme avec réserves ; mineur 1 corrigé (test du seuil du creux, mutation détectée) ;
  - `monnaie` : conforme, avec la réserve (a) sur le libellé « sans verdict », corrigée ;
  - commits poussés **avant** ceux du rang 2, contrairement au plan (hook du dépôt, conteneur éphémère). `code:` et `tests:` sont partis ensemble (P423) ; seul effet : la branche a montré le verdict C7 transitoire de l'outil entre `50f302e` et `0ce870e`.
- **Rang 2** :
  - arrêt sur la condition P475 : C219 (v) en XPASS, banc de #195 arrêté au pas 114 à π* = 0 et 10 % ;
  - décisions du mainteneur prises (rubrique 3) ;
  - audit léger conforme avec trois mineurs, corrigés dans `fb7fb2e` et revus sur leur diff par la session ;
  - commentaire de `monnaie` posté sur #248 (7636742619).
- **Question de `coder` laissée ouverte** : le témoin #248 contient un cas à λ_e = 2,7 (sentier résolu à 2,7) qui reproduit l'ancien défaut. Il est gardé ; `monnaie` peut le juger à la revue.
- **Scripts de mesure des agents** : hors dépôt, dans le scratchpad de la session, et perdus avec le conteneur. Les chiffres sont dans les commentaires de la PR et dans les messages de commit.

## 3. En attente du mainteneur

**Décisions de séance du 11/12/2026 non numérotées** : elles sont dans le commentaire 7631169570 de la PR #260 et doivent être consignées au § 4 par `architect` au rang 8. P514 à P521 et M38 sont déjà consignées à `69aa143`.
1. **Rang 1** :
   - visa du tableau avant / après ;
   - marques en échec attendu jusqu'au rang 6, sans commit `docs:` en cours de branche ;
   - pic gardé au pas −14.
2. **Rang 2** :
   - C219 (v) (#248), option (c) : marque retirée et témoin ordinaire hors critère ;
   - banc de #195 (#247) : pas d'arrêt attendu par π* (114 / 113 / 114) ;
   - commentaire de `LAMBDA_E` corrigé dans `src/` ;
   - marque de la maquette découpée par famille ;
   - rattrapage des prix (#236) rattaché à #259 ;
   - **visa du tableau avant / après du rang 2** (sans commentaire de PR propre ; le tableau est dans la réponse de la session).
3. **Commentaire de `jeu`** sur #54 : posté avec l'accord du mainteneur (P515). Rien d'autre n'attend.

**Issue proposée non créée** : celle de `macro` sur la documentation de S2 après un changement de cible (commentaire de #241). Recommandation : la traiter au passage de `docwriter` de la ligne 16, sans issue distincte, sauf avis contraire du mainteneur.

**P519** (partie J4 de #88) : reportée au point d'étape de la ligne 16 bis.

## 4. Renvois

- **PR #260** : corps (périmètre, escalades) et commentaire 7631169570 (décisions en cours de branche).
- **Tableau avant / après du rang 2** : message de `0ce870e`. Les valeurs détaillées sont dans le compte rendu de `coder` résumé à la session ; il n'est pas versé. Les lignes principales sont aussi dans la surface d'impact de `0ce870e`.
- **Instructions hors branche du 11/12/2026** :
  - #241 : commentaire 7626982297, fermée, rattachée à #80 (7626982691) ;
  - #54 : 7626983419 ;
  - #256 : 7626983065 ;
  - #194 : 7626596550 ;
  - #248 : 7636742619.
- **Issues créées le 11/12/2026** : #256 (S2), #257, #258, #259.
- **Commits de cette session** : `git log --oneline 27be186..1932d0e`.

## 5. Skills, agents et workflows suggérés

- Rangs 3 et 4 : `monnaie` (pilote), `macro` consulté pour S1, C5 et F2 ; `coder` puis `audit` seulement si les rangs touchent `outils/` ou `tests/`.
- Rang 6 : `docwriter`, puis validation par `monnaie` et `macro`, puis `compiler-doc`.
- Rang 7 : `audit` en revue finale complète, puis `/code-review`.
- Rang 8 : `architect`, pour consigner les décisions de la rubrique 3.

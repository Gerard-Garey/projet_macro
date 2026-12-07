# Handoff — claude/j3-f1c-attraction (7 décembre 2026, cours de branche, rangs 0 à 8 faits)

> *Rédigé par la session principale (IA).* État mesuré : tête `82c3d3f`, égale à `origin/claude/j3-f1c-attraction`, arbre propre, aucun worktree d'agent, aucune tâche en arrière-plan.
>
> Batteries, mesurées ainsi :
> - **unitaires** : 2 565 passed, 2 skipped, 2 xfailed sur l'état final du `.tex` (mesure de `docwriter`, état identique à l'octet à `82c3d3f`) ;
> - **invariants** : 1 041 passed, 3 skipped, 6 xfailed, à l'arbre `2a14a63` + essai F2, avant `fc8eee7`. Les commits suivants ne touchent ni `src/` ni `tests/invariants` : `079630d` est dans `outils/maquette_conjointe.py`, et les trois derniers dans la spécification seule ;
> - **concordance** : « Aucun écart » à `82c3d3f` ;
> - **matrices** : « Aucun écart » sur l'état final (mesure de `docwriter`).
>
> CI : `079630d` verte, job « Tests » en 13 min 12 s ; `82c3d3f` en cours à la rédaction. Fable : 1 sur 3.

## 1. Suite prévue

Ligne 15 ter, rangs 9 et 10 (feuille de route § 1), puis sortie du brouillon :

1. **Rang 9, revue finale complète** (règle 10) sur `git diff main...HEAD` : `audit` (revue finale), puis `/code-review`. `app-review` n'est pas déclenché, la restitution est inchangée. Mineurs déjà connus, à traiter dans la revue :
   - **A-1** : docstring du champ `graine`, `src/nations/etat/schema.py`. Elle dit « lue par `scenarios.perturbation` seule », alors que l'ordonnanceur la reporte aussi (`ordonnanceur.py:981`) ;
   - **B-1** : `complement`, `tests/invariants/test_zero.py`. Une non-tenue due à une valeur manquante publie `0.0` sans en donner la cause ;
   - **F2, mineur 1** : `commit_publie` de `tests/invariants/test_attraction_f2.py` cite `git rev-parse HEAD` même quand l'arbre est modifié. L'audit suggère `describe --dirty --abbrev=40` ou la mention « (arbre modifié) » ;
   - **F2, mineur 2** : la garde m1 passe en erreur au lieu d'échouer si le moteur s'arrête avant le pas 11. Correction suggérée : `assert len(e.releve.pas) >= n, e.arret` ;
   - **F2, affichage** : la sortie du test écrit encore « R » et « b* », alors que la spécification écrit 𝒩_12/max 𝒩_b et b_max. À aligner, sans effet sur les résultats (`macro`) ;
   - **libellé de Γ̄**, `outils/etat_stationnaire.py` l. 1152 : il garde la forme d'un bloc ((1 + g)(1 + π̄))^{1/n_a}, juste en arithmétique exacte (`docwriter`).

   Toute correction postérieure est revue sur son diff.
2. **Rang 10, consignation par `architect`** :
   - décisions P489 et suivantes (rubrique 3) ;
   - annotation de l'ADR 0015 pour les signatures de `rho_IN` et `rho_K`. Selon `docwriter`, ces signatures sont fixées au point **14**, sous-point 2, et non au point 13 qu'écrit le message de `0e5f1ff` : à vérifier ;
   - annotation de l'ADR 0018 (règles du handoff de `06e84ce` à `8f35bcc`) ;
   - `CONTEXT.md` si un terme manque ;
   - rangs de la feuille de route marqués faits.
3. **Handoff de fin de branche** en dernier commit, puis :
   - `bash .claude/outils/controle_handoff.sh origin/claude/j3-f1c-attraction` au statut 0 ;
   - case « Handoff à jour » cochée dans la PR #249 ;
   - CI verte ;
   - contrôle P366 vide ;
   - sortie du brouillon.

   Après la fusion, vérifier que #233, #180, #235 et #237 sont fermées.

## 2. En cours, et pourquoi

- **Rien n'est engagé sans commit.** Les patchs des commentaires 7466279886 (#233) et 7466164791 (rang 4) sont appliqués et commités. Les worktrees de la session précédente sont supprimés.
- **Les verdicts du rang 5 sont mesurés au commit `fc8eee7`**, sur un arbre propre (sortie identique à celle du contrôle de `macro`, hors la ligne du commit cité).
- **Suggestion de `monnaie` non retenue par `docwriter`** : nommer `valeurs_a_echelle_nulle` et `pas_sans_objet` dans la convention de #180 (l. 3988-3989 du `.tex`). Le nom qualifié exigé par la concordance déborde de la liste imbriquée (57,9 pt). `docwriter` propose de sortir ces citations de la liste si `monnaie` y tient. Ce n'est pas bloquant.
- **Questions de `coder` sur #237, partie C, laissées ouvertes** (tranchées par `audit`, non revues par `macro`) :
  - `c62.doublement.phi0.pi0.1` est retenu au lieu de `finances.doublement.phi0.pi0.1` pour la l. 2001 de la fiche 9 ;
  - 0,997026 est couvert deux fois (`socle.rayon.pi0.02.hausse` et `finances.rayon.phi1.pi0.02`).

  À faire confirmer par `macro` à la revue finale.
- **Le décompte des points de ρ̄_K changés diffère entre deux mesures** :
  - `coder` : 13 points sur 36, de 18 à 904 ulp ;
  - `docwriter` : 14 points sur 36, de 8 à 904 ulp.

  Les grilles ne sont pas les mêmes (supposé, non instruit). Le texte de la spécification ne publie que le maximum (904 ulp).

## 3. En attente du mainteneur

Décisions de séance **non encore consignées dans `docs/feuille-de-route.md`** (P489 et suivantes, par `architect`), toutes publiées dans la PR #249 :

- **06/12/2026** : la liste du handoff précédent (`e98bec8`, rubrique 3), toujours non consignée. Elle comprend :
  - Q1 à Q9 ;
  - la règle de #180 ;
  - le critère F2 et l'ADR 0019 ;
  - #237 : Q1 à Q5 ;
  - #233 : Q2 révisée ;
  - les règles du handoff.
- **07/12/2026**, commentaire 7474117065 :
  - visa du tableau avant / après de #233 ;
  - annotation de l'ADR 0015 au rang 10 ;
  - issue #253 créée ;
  - visa de `monnaie` sur #237, avec ses réserves R1 à R3 ;
  - l. 2457 de `calibration.md` : option (b), qui révise Q3 ;
  - R2 et R3 intégrées.
- **07/12/2026**, commentaire 7476251122 : **visa du verdict de F2 (J3), tenu sur les graines 1 à 10**.
- **07/12/2026**, commentaire 7477614550 :
  - visa de la republication d'A2, 7,2e−13, et de B12, 5,6e−15. C'est une ligne ajoutée au tableau de #233 : A2 passe de 7,7e−13 à 7,2e−13 par `0e5f1ff` ;
  - issue #254 créée.

Aucun visa n'est en attente. Issues proposées par `docwriter`, non créées : une sur A2/B12, sans objet depuis leur republication ; une sur « U », que `macro` recommande de laisser telle quelle (critère écrit avant l'essai).

## 4. Renvois

- **PR #249** :
  - corps : périmètre et lignes d'escalade ;
  - commentaires de cette session : 7474117065 (décisions), 7476251122 (verdict F2 et tableau par graine), 7477614550 (rang 7, escalades, relance de `macro`, reprises).
- **Commits de la session**, de `bda36d5` à `82c3d3f` : `git log --oneline e98bec8..82c3d3f`.
- **Mesures du rang 7** (commentaire 7477614550) :
  - empreintes des bancs : `outils/empreintes_des_bancs_0e5f1ff.json` ;
  - SHA-256 de la sortie d'`outils/etat_stationnaire.py` : 78065122… ;
  - P366 vide ;
  - coût : 0,560 ms par pas.
- **Issues créées** : #253 (compositions de G_r et Γ̄ restées dans `outils/`), #254 (encadré « proposée »).
- **Autres sources** : ADR 0015, 0018 et 0019 ; feuille de route § 1 (plan, critères d'acceptation, conditions d'arrêt).

## 5. Skills, agents et workflows suggérés

- `audit` en revue finale complète, puis `/code-review` (rang 9) ; `macro` pour les deux questions de #237, partie C.
- `coder` pour les mineurs de la revue, puis `audit` sur leur diff.
- `architect` pour la consignation et les annotations d'ADR (rang 10).
- Puis handoff de fin de branche (`docs/agents/handoff.md`, « Sortir du brouillon »).

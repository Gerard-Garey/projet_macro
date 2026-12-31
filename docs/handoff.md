# Handoff — claude/assemblage-et-epargne (31 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `c672d23` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> CI de `c672d23` : cinq travaux verts, empreintes des bancs comprises ; seule annotation, la dépréciation connue de Node.js 20 (#332). Batteries : unitaires sur `c672d23`, 3 647 passés, 2 sautés, 9 échecs attendus ; concordance et matrices sans écart ; invariants lancés par `coder` avant les commits, 1 139 passés, 3 sautés (coût, jugé en CI), 2 échecs attendus. Fable : 1 sur 3.

## 1. Suite prévue

**La revue finale est faite et ses corrections de code sont commitées.** Il reste la spécification, puis la clôture. Dans l'ordre :

1. **`docwriter` reprend la spécification** (rubrique 2, liste complète). C'est la première action : l'empreinte publiée de `trajectoires_apres_choc.py` est périmée depuis `67ea624`.
2. Relecture des corrections sur leur seul diff, `git diff e93ef3a..HEAD` : `audit` pour le code, `macro` et `monnaie` pour les textes.
3. PDF recompilé avec le dernier commit du texte (skill `compiler-doc`).
4. Handoff de fin de branche, contrôle, CI verte, sortie du brouillon de la PR #341 (`docs/agents/handoff.md`).

## 2. En cours, et pourquoi

**Reprise de la spécification, non commencée.** Les textes exacts, ancien et nouveau, sont dans trois commentaires de la PR #341 (rubrique 4). Là où ils diffèrent des décisions P713 à P720, les décisions l'emportent. Lignes de `docs/specification/nations_et_marches.tex` sur `c672d23` :

| Lignes | Objet | Source du texte |
|---|---|---|
| 2097, 2098 | critères des ménages (P713) | `macro`, point 4 |
| 3628 | C51 (P715) | `macro`, point 5 |
| 3651, 4286 | libellé sous φ = 0 (P717) | `macro`, point 7 |
| 4287, 4292, 4297, 4298, 4300, 4302, 4313, 4472, ligne de `tab:verdict-88`, journal | cas θ_G × 0,95 à ζ = 4 exécuté, #88 « tenu » (P716) | `macro`, point 6, **option B** |
| 4662, 4705 | encaisse visée : le cliquet de M36 demeure dans les trois cas | `macro`, point 2 |
| 3722 | mention au joueur : **texte de P718**, non celui des rapports ; ancienne mention au journal ; infobulle | `monnaie`, point 3 (a) ; `jeu`, § 2 |
| 2169, 2867, 3197, 3206, 3209, 3714 | encadrés du joueur | `jeu`, § 3 ; `monnaie`, point 3 (d) pour 3206 |
| 4243, 6350 | fins d'empreintes abrégées fausses : écrire `…7c66359` et `…81c4` | `audit` |
| 1932 | coefficient de richesse : 67 points au lieu de 68 (mesuré 67,73) | `audit` |

- **Valeurs neuves de `trajectoires_apres_choc.py --strict`** : code 0 ; 77 417 pas ; 20 statuts sans verdict à ζ = 4 ; empreinte normalisée `435eef66eab24ab85692c1bbd66ee4e5fe70a097f22dcdb965be29c73ba6c1c4` ; gain de long terme sous × 0,95 à ζ = 4, 0,198795. Ligne de tableau, avant « 4 & 0,99 » : `4 & 0,95 & 6\,895 & $-5{,}5480294$ & $-5{,}5480292$ & --- & $-0{,}5904450$ & --- & 5 sans verdict\\`.
- **Ligne 3714, à faire valider avant de l'écrire** : `jeu` propose « son pouvoir d'achat ne change presque pas », sur sa seule sonde. Avis de `macro` ou de `monnaie` requis.
- **Sauvegarde du sens** : à 2 % et sous φ = 0, la boucle n'est plus explosive à ζ = 8 (0,999954) mais l'est encore à ζ = 4 (1,001950).

**Points mineurs laissés ouverts**
- Fiche 9, l. 633 et 824 : valeurs de r̄ en gras à ζ = 4, d'avant #340 (`macro`, point 1). Non annotées.
- `README.md` : le refus nouveau d'`empreintes_des_bancs.py` (référence écrite avec `--eta-D`, code 2) n'y est pas décrit.
- `mesures_longues.py` n'a pas été relancé depuis la correction de C51 ; ses quatre appels à `racine_unique` ont une seule racine et une marge positive (`coder`).
- Feuille de route : 194 octets de marge sous son plafond ; tout ajout demande un allègement.

## 3. En attente du mainteneur

Les huit réponses du 31/12/2026 sont consignées (P713 à P720). Rien n'attend de l'être.

**Avant la sortie du brouillon**
1. **Dérogation à l'ADR 0022** (points 9 et 16). Trois lieux écrits pour #340 modifient l'état entre deux pas (« voie b »), ce que l'ADR ferme aux essais nouveaux : `_a_la_main` (`test_poids_du_taux.py`), `_moteur` (`test_epargne_et_borne_du_taux.py`), `plus_bas_taux` (`epargne_et_borne_du_taux.py`). Les accepter jusqu'à leur portage en branche 2, ou les réécrire avant ? Avis d'`architect` : accepter, l'ADR mesurant l'équivalence des deux voies à 9,3e−14 près. Si oui, `architect` annote l'ADR.

**Issue proposée, non créée** (libellé `needs-triage`)

> **Écart de module de la paire complexe : une ligne toujours nulle dans `mesures_publiees_241_252.py`**
>
> *Rédigé par l'agent audit (IA).*
>
> Depuis #340, la racine dominante λ\* est complexe dans cinq des dix cas de la réserve (c) figée dans l'outil. La paire mesurée y est λ\* elle-même : l'écart minimal vaut zéro par construction, et la ligne « reproduit : oui » ne peut plus échouer. Le minimum publié par la spécification (2,4e−6, vitesses ×2 à 10 %) n'est rendu par aucune commande.
>
> Correction proposée : ne garder que les lectures où λ\* est réelle, ou prendre les sept cas en vigueur du critère S1 (J3). Avis de `macro` ou de `monnaie` si la liste des cas change.

**Plus tard** : points ouverts de la feuille de route, § 4. Notamment, avant la première tranche, la borne de saisie de 4 points (P702), qui ne garantit pas un taux positif à 0 % d'inflation visée, et l'alerte à 3 points exactement ; avant le recalage de λ_e, la règle du creux de M37 ; et la branche distante `claude/bold-maxwell-ptoa7q` à supprimer (P663).

## 4. Renvois

- **PR #341**, commentaires du 31/12/2026, rapports complets : `macro` (issuecomment-8251195940), `monnaie` (issuecomment-8251196254), `jeu` (issuecomment-8251196497). Corps de la PR à jour, hors bilan des agents de cette session.
- **Commits** : `67ea624` (code, tableau avant / après), `7f0d791` (tests), `7ed0463` (décisions, fiches, ADR 0022), `c672d23` (README).
- **Décisions** : P713 à P720, feuille de route, § 4 ; `docs/regles.md`.
- **Issues** : #342 créée ; commentaires publiés sur #322, #321 et #80.

## 5. Skills, agents et workflows suggérés

- `docwriter` : reprise de la spécification, en une passe, un commit `docs:` par issue (#340, #88) ; la reprise corrige son passage unique (règle 9).
- `monnaie` ou `macro` : validation de la ligne 3714, puis du diff de la spécification ; `audit` : relecture de `git diff e93ef3a..HEAD`.
- `architect` : annotation de l'ADR 0022, une fois la dérogation tranchée.
- `compiler-doc` : PDF, avec le dernier commit du texte.

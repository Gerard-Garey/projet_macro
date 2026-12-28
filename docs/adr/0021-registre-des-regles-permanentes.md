---
status: accepted
date: 2026-12-28
---

# Un registre court porte les règles permanentes ; chaque décision du mainteneur y est rangée comme règle, contrat, remplacée ou cas, et l'historique de la feuille de route est figé

> **Statut « accepté » le 28/12/2026**, par les décisions du mainteneur M51 (24/12/2026), P664 et P665 (28/12/2026). Rédigé par `architect` (Opus) au rang 1 de la ligne 20 (`claude/documentation-registre-des-regles`). Les points marqués « mise en œuvre » sont des choix d'`architect`.

## Contexte

**Constat** (revue de version 1, CV-7, #320). Trois mois de travail ont produit 52 décisions M et plus de 660 décisions P. Rien ne disait lesquelles obligent encore. Une règle née d'un cas (« arrêt si les tests dépassent 15 min ») voisinait avec le visa d'un tableau ou la création d'une issue.

**Mesures**, au 28/12/2026 :
- `docs/feuille-de-route-historique.md` : 1 657 294 octets (`wc -c`, `60cd01d`). Chaque condensation de la tête y recopiait des pages entières ; cent des 659 décisions P s'y lisent à plusieurs endroits ;
- `docs/feuille-de-route.md` : 58 223 octets (`c64f03a`) pour un plafond de 60 000, dont l'index des décisions P172 à P659 ;
- tri de P1 à P677 et de M1 à M52, soit 729 numéros : 54 règles, 304 contrats, 29 remplacées, 342 cas. **Une décision sur treize environ est une règle.** Contre-lecture par `audit` de 60 « cas » tirés au hasard : aucune erreur certaine, pour un critère fixé d'avance à 3 au plus ;
- le tri a mis au jour des règles contradictoires (seconde reprise de `coder` : P136, P410, P412 et P462), des délégations périmées et des visas donnés d'avance. Le mainteneur les a tranchés le jour même (P666 à P669).

## Décision

1. **Registre** (M51, P664). `docs/regles.md` porte les règles permanentes de conduite, de méthode et de critère nées d'une décision du mainteneur. Une règle y tient en une ligne, commence par « Quand », et cite ses décisions sources et les autres endroits où elle est écrite.
2. **Quatre catégories, une seule par numéro.**
   - **Règle** : oblige encore les agents, la session ou le mainteneur après la branche où elle est née.
   - **Contrat** : choix technique en vigueur (forme, signature, critère publié, paramètre). Il fait foi dans son ADR, dans la spécification, dans une fiche ou dans le code. Le registre n'en donne que le numéro et le lieu.
   - **Remplacée** : règle ou contrat qu'une décision postérieure a supprimé. Le registre dit laquelle.
   - **Cas** : point réglé une fois (visa, périmètre, création d'issue, critère d'une branche close). Le registre n'en donne que le numéro.
   - *Mise en œuvre* : une décision qui mêle règle et cas est rangée en règle ; un doute se soumet au mainteneur.
3. **À la prise** (M51). Toute décision dit si elle crée une règle ou règle un cas. `architect` la consigne dans la feuille de route, § 4, et range son numéro au registre dans le même commit. Une règle que les agents ou la session appliquent eux-mêmes est aussi écrite, en court, là où ils la lisent (`CLAUDE.md`, fiches, `docs/agents/`) ; ce texte est soumis au mainteneur.
4. **Historique figé** (P665). `docs/feuille-de-route-historique.md` ne reçoit plus rien. Il garde le texte de P1 à P659 et de M1 à M38, avec en tête un index par numéro (partie, titre, ligne). Les décisions postérieures sorties de la tête se lisent dans git ; la dernière de chaque série y reste toujours, le contrôle du point 6 y lisant le plus grand numéro.
5. **Feuille de route**. Elle dit où en est le projet : branche en cours, branches suivantes, issues, jalons, versions, points ouverts et décisions récentes. Elle ne dit plus quelles règles valent. Le tableau des M y reste, car le script de concordance le lit. Son plafond reste 60 000 octets (P76).
6. **Contrôle** (*mise en œuvre*). Un test lit `docs/regles.md` : tous les numéros de P1 et de M1 au plus grand consigné, chacun dans une seule partie, et chaque règle bien formée. Oublier de ranger une décision nouvelle fait échouer la batterie.

## Options écartées

- **Registre complet, contrats compris** : il recopierait environ 300 règles déjà écrites dans les ADR et la spécification ; chaque contrat aurait deux textes à tenir. Écartée par P664.
- **Tout verser dans `CLAUDE.md`** : ce fichier est chargé par tous les agents à chaque appel ; une cinquantaine de lignes de plus, dont beaucoup n'intéressent qu'un rôle, alourdirait chaque appel. Seules y vont les règles que la session applique elle-même.
- **Ne plus numéroter les cas** : la suite des numéros aurait des trous sans explication, et un visa ne se citerait plus. Écartée par P665.
- **Continuer à verser les décisions à l'historique**, ou le découper en fichiers par version : git garde déjà chaque état de la tête. Le fichier figé est gardé parce que les fiches, les ADR et la spécification y renvoient.
- **Verser le tableau complet du tri** (énoncé et ligne de chaque contrat, 134 ko) : ses numéros de ligne seraient faux dès la réécriture de la spécification (#319). Le registre garde la section ou le fichier.

## Conséquences

- **Fichiers** : `docs/regles.md` et le présent ADR, nouveaux ; feuille de route ramenée à environ 47 000 octets ; historique complété d'un index et d'une mention, aucune ligne retirée ; `CONTEXT.md`. Textes de `CLAUDE.md`, des fiches et de `docs/agents/handoff.md` : commit `claude:` à part, après accord.
- **Effet sur les résultats** : aucun.
- **Limites déclarées.** Le test contrôle le rangement des numéros, pas la fidélité de l'énoncé d'une règle à sa décision : cette fidélité relève de la relecture. Le registre peut contredire un texte modifié sans lui : la colonne « Aussi écrite dans » dit où regarder. Les sections de la spécification qu'il cite sont à revérifier après #319.
- **Revue de version** : le registre est la source des règles permanentes à inventorier (ADR 0020, annotation du 25/12/2026).

Issues : #320, #325 (m-16, m-23, m-90), #319.

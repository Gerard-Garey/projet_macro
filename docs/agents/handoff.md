# Handoff

Le handoff est la passation d'une session à la suivante : le fichier unique `docs/handoff.md` de la branche de travail. Il est réécrit en entier à chaque passation, les précédents se lisant dans l'historique git (`git log -p -- docs/handoff.md`) ; il n'est jamais supprimé et arrive dans `main` à la fusion. La règle est dans `CLAUDE.md`, « Git et GitHub » ; la décision, dans l'ADR 0018, qui reprend en l'adaptant celle du dépôt modèle `Modele_vibe_code`. Ce document donne les étapes et la trame.

Jusqu'au 06/12/2026, la passation était rédigée en commentaire de la PR de la branche de travail (dernière : PR #240, 02/12/2026). Ces commentaires restent cités tels quels par la feuille de route et son historique (« passation du …, commentaire N ») ; ils ne sont pas recopiés dans `docs/handoff.md`.

## Quand

| Situation | Conduite |
|---|---|
| Le mainteneur dit « rédige le handoff », sur la branche de travail | « Écrire », une fois terminées les tâches qu'il a autorisées |
| La branche de travail est terminée | « Sortir du brouillon », dont le handoff d'office est l'étape 2 |
| La PR de la branche de travail est sortie du brouillon, pas encore fusionnée | La branche reste la branche de travail pour le handoff : il se lit à sa tête et s'y réécrit après tout nouveau commit |
| Le mainteneur dit « lis le handoff » | « Lire ». Le handoff se lit sur demande, pas à chaque démarrage de session |
| Correctif rapide | Pas de handoff : le corps de la PR du correctif en tient lieu. Si le mainteneur en demande un, lui demander où le déposer |
| Aucune branche de travail ouverte | Lecture : le handoff de `main` fait foi. Écriture : demander au mainteneur où le déposer, sans rien écrire |

La commande `/handoff` du plugin `mattpocock-skills` (et tout skill de passation d'un plugin) écrit dans le répertoire temporaire. Dans ce dépôt, la règle du dépôt prime sur le plugin : `/handoff` vaut « rédige le handoff », la destination est `docs/handoff.md`, et le contenu suit la trame ci-dessous, qui ne garde du skill que ses principes. Le plugin n'est pas requis : sans lui, la conduite est la même.

## Écrire

1. **Terminer les tâches autorisées.** Si l'une bute sur un point de décision (visa, question de fond, batterie en échec que la session ne sait pas corriger), s'arrêter là : le handoff dira ce qui reste et pourquoi.
   - **Rien ne tourne encore** : un sous-agent, un workflow ou une commande lancés en arrière-plan sont des tâches non terminées. Attendre leur retour et en traiter le résultat (commit, ou description en rubrique 2), ou les arrêter et le dire ; ne jamais rédiger le handoff pendant qu'ils tournent. Contrôle : la liste des tâches en arrière-plan de la session est vide.
   - **Aucun travail n'est relancé** une fois la rédaction commencée : une tâche nouvelle, même petite, va en rubrique 1 pour la session suivante.
   - **Le mainteneur n'est plus sollicité** : de « rédige le handoff » jusqu'au commit du handoff, la session ne lui pose aucune question et n'attend aucun visa ni aucune décision. Un point qui en demande un arrête la tâche concernée (ni commit, ni contournement) ; il va en rubrique 3, avec ce qu'il faut pour le reprendre (travail non commité déposé en commentaire de la PR, ou décrit en rubrique 2).
2. **Commiter et pousser ce qui peut l'être.** Le handoff décrit des commits faits ; un travail qui ne peut pas être commité (en attente de visa) est décrit en rubrique 2, avec ce qu'il faut pour le refaire : en session cloud, il disparaît avec le conteneur. Une décision du mainteneur prise en séance est consignée par `architect` avant le handoff si c'est possible : feuille de route, § 4, étiquetée *règle* ou *cas*, et numéro rangé dans `docs/regles.md`.
3. **Mesurer l'état** : la tête (`git rev-parse --short HEAD`, le dernier commit avant celui du handoff), les batteries de `CLAUDE.md`, « Commandes », sur cette tête (ou la raison de ne pas les lancer), la CI de cette tête (`gh api repos/Gerard-Garey/projet_macro/commits/<SHA>/check-runs`), **alertes comprises** (« Lire la CI »), et le compteur Fable de la branche (`docs/agents/routage.md`, § 5.2).
4. **Réécrire `docs/handoff.md` en entier**, selon la trame et les règles de rédaction.
5. **Commiter ce fichier seul**, domaine `docs:` (par exemple « docs: handoff de fin de branche <branche> »), et pousser. C'est le dernier commit de la session. `docs/handoff.md` n'est pas de la documentation de fond : le commit n'est pas un passage de `docwriter` (règle 9) et n'est pas soumis à l'expert pilote.
6. **Donner dans la réponse** le chemin du fichier et le SHA de son commit.
7. **S'arrêter.** Le handoff clôt la session : après son commit, la session ne lance plus aucun agent, aucune commande ni aucun commit, et ne reprend pas les travaux, même si un résultat arrive ou si un hook le demande. Elle répond au mainteneur et attend. Si le mainteneur relance le travail dans la même session, le handoff est périmé dès le premier commit suivant et sera réécrit en entier (« Écrire »).

## Sortir du brouillon

En fin de branche de travail, dans cet ordre :

1. revue finale complète et ses corrections (règle 10) ;
2. handoff de fin de branche (« Écrire ») ;
3. `git fetch origin <branche>`, puis `bash .claude/outils/controle_handoff.sh origin/<branche>` au statut 0 : le dernier commit poussé, tête de la PR, ne modifie que `docs/handoff.md`. Cocher la case « Handoff à jour » de la PR et y citer la sortie du script ;
4. CI verte sur ce commit, alertes lues (« Lire la CI ») ;
5. sortie du brouillon par la session, ce qui relance la CI : une fois ce second passage vert, elle rend la main au mainteneur pour la fusion.

Tout commit postérieur au handoff le périme, avant la sortie du brouillon comme après : une correction est d'abord revue sur son diff (règle 10), puis les étapes 2 à 4 sont reprises ; une fusion de `main` après un correctif rapide reprend directement aux étapes 2 à 4. La session ne rend la main au mainteneur qu'une fois le handoff redevenu le dernier commit.

## Lire la CI

Trois signaux ne bloquent pas la fusion et passeraient inaperçus (#329) : le travail « Empreintes des bancs », non requis, qui devient rouge quand une trajectoire change ; son annotation « warning », travail vert, quand seules les grandeurs d'ouverture changent (code 3, écart à déclarer) ; l'annotation « warning » du coût du noyau seul, dans le travail « Tests », qui reste vert. Avant tout handoff et avant la sortie du brouillon, lire la conclusion de **tous** les travaux, puis les annotations de ceux qui en portent :

```bash
gh api 'repos/Gerard-Garey/projet_macro/commits/<SHA>/check-runs?per_page=100' --jq '.check_runs[]|[.id,.name,.conclusion,.output.annotations_count]|@tsv'
gh api repos/Gerard-Garey/projet_macro/check-runs/<ID>/annotations --jq '.[]|[.annotation_level,.title,.message]|@tsv'
```

L'avertissement de dépréciation de Node.js 20 (`actions/checkout`), présent sur chaque travail, est connu et s'ignore (#332).

Un écart d'empreintes, un écart d'ouverture ou un dépassement du noyau est expliqué (changement voulu, visé, ou autre processeur) dans la PR et dans la rubrique 2 du handoff ; inexpliqué, c'est une régression : la branche ne sort pas du brouillon.

## Lire

1. Se placer sur la branche de travail (`CLAUDE.md`, « Session cloud »), ou sur la branche de la PR sortie du brouillon et pas encore fusionnée ; sans l'une ni l'autre, sur `main`.
2. Lire `docs/handoff.md`. S'il n'existe pas, aucun handoff n'a encore été écrit : le dire au mainteneur.
3. Lister les commits qui l'ont suivi et les signaler au mainteneur, le handoff ne les décrivant pas :

   ```bash
   h="$(git log -1 --format=%H -- :/docs/handoff.md)"
   [ -n "$h" ] && git log --oneline "$h..HEAD"
   ```

   Si `h` est vide, aucun commit de la branche ne porte de handoff : le dire au mainteneur. Dans un clone superficiel (`git rev-parse --is-shallow-repository` répond `true`), la liste serait tronquée : compléter d'abord l'historique (`git fetch --unshallow`).

4. Vérifier avant de s'y fier toute affirmation marquée « supposé », et remesurer tout chiffre ou état repris dans un compte rendu (`CLAUDE.md`, « Rigueur »).

## Trame

```markdown
# Handoff — <branche> (<date>, cours de branche | fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `<SHA>` ; batteries <résultat, ou « non lancées » avec la raison> ; CI <état> ; Fable <n> sur 3.

## 1. Suite prévue

Objet de la prochaine session et première action.

## 2. En cours, et pourquoi

Ce qui est engagé et non terminé ; les raisons et les pistes écartées qui ne sont écrites nulle part ailleurs.

## 3. En attente du mainteneur

Décisions, visas, issues proposées non créées. Y figurent aussi les décisions que le mainteneur a prises en séance et qu'`architect` n'a pas encore consignées dans `docs/feuille-de-route.md` (M-n, P-n) : texte exact, date, source, et *règle* ou *cas* ; elles n'existent nulle part ailleurs tant qu'elles ne sont pas consignées.

## 4. Renvois

PR (dont ses lignes d'escalade, `CLAUDE.md`, « Sous-agents »), issues, ADR, commits, feuille de route : chemin, numéro ou SHA.

## 5. Skills, agents et workflows suggérés

Ce que la prochaine session devrait appeler, et pour quoi.
```

Une rubrique sans objet garde son titre et porte « Rien ».

## Règles de rédaction

- **Renvoyer plutôt que recopier** : ce qui est déjà écrit dans la PR, un ADR, une issue, un message de commit ou la feuille de route se cite par chemin, numéro ou SHA. Le handoff porte ce qui n'existe nulle part ailleurs. Les tableaux avant / après, les escalades et les mesures déjà publiés dans la PR ou un commit ne s'y recopient pas.
- **Grandeurs** : un chiffre cité porte sa définition, son unité, son dénominateur et sa fenêtre (`CLAUDE.md`, « Rigueur »).
- **Mesuré ou supposé** : une affirmation sur l'état du dépôt s'adosse à une mesure (commande et sortie, SHA) ; ce qui n'a pas été vérifié est marqué « supposé ». La session suivante part de ce texte : une supposition écrite comme un fait devient sa prémisse.
- **Orienté vers la suite** : si le mainteneur a dit à quoi servira la prochaine session, le handoff garde ce qui sert cet objet.
- **Lisible à froid** : quelqu'un qui n'a pas suivi la session sait quoi faire ensuite. Court : une fraction de la conversation.
- **Aucun secret ni donnée personnelle** : le dépôt est public ; aucun nom de pays réel associé à une configuration.

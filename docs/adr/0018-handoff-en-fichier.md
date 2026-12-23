---
status: accepted
date: 2026-12-06
---

# Handoff dans le fichier unique `docs/handoff.md`, dernier commit de la branche de travail, exigé à jour avant la sortie du brouillon

## Contexte

**Source.** La décision reprend, en l'adaptant, celle du dépôt modèle public `Gerard-Garey/Modele_vibe_code` : ADR `docs/adr/0004-handoff-en-fichier.md` de ce dépôt, accepté le 5 décembre 2026 et fusionné dans son `main` par le commit de fusion `f77ba92` (PR #10, branche `claude/handoff-fichier`). Le fond de cet ADR (Contexte, Décision, Options écartées) n'est pas recopié en entier ici : les points repris tels quels sont nommés, et ses options écartées valent aussi pour ce dépôt.

**Ce qui précédait dans ce dépôt.** Aucune règle écrite : `CLAUDE.md` ne mentionnait pas le handoff sur `main` à la création de la branche (`git grep -n -i handoff main -- CLAUDE.md` ne rend rien, `main` = `21b0fe5`). La pratique était une **passation en commentaire de la PR de la branche de travail**, sans gabarit fixé. Ces commentaires servent de source à `docs/feuille-de-route.md` et à son historique, qui les citent par numéro (« passation du …, commentaire N ») ; par exemple, les décisions du 02/12/2026 y renvoient à la passation du commentaire 7341418788 de la PR #240. La dernière passation publiée est le commentaire 7350489405 de la PR #240 (02/12/2026, « branche terminée, PR sortie du brouillon, fusion par le mainteneur »).

**Défauts de la pratique**, relevés dans le modèle et valables ici : la passation ne se lit pas depuis la branche elle-même ; elle n'a pas de forme fixée ; et le skill `handoff` du plugin `mattpocock-skills` écrit son document dans le répertoire temporaire du système, ce qui donne deux destinations à « rédige le handoff » et à `/handoff`. Le mainteneur retient le motif du modèle : une session qui reprend n'a qu'à se placer sur la branche de travail et lire un fichier de `docs/`. Aucune mesure n'appuie la décision.

## Décision

Arrêtée par le mainteneur le 6 décembre 2026, en séance : reprendre la règle du handoff du dépôt modèle, en l'adaptant. La passation en commentaire de PR est abandonnée ; l'obligation de suivre le skill `/handoff` du plugin disparaît ; les règles propres au dépôt qui méritent d'être gardées le sont (point 11).

**Points repris du modèle tels quels** (ADR 0004 du modèle, points 1 à 11 et 13, mêmes numéros) :

1. **Fichier** : le handoff est le fichier unique `docs/handoff.md`, réécrit en entier à chaque passation. Les précédents se lisent dans l'historique git. Il n'est jamais supprimé et arrive donc dans `main` à la fusion.
2. **« Rédige le handoff »** : la session termine les tâches que le mainteneur a autorisées, puis rédige. Si une tâche bute sur un point de décision (visa, question de fond, batterie en échec qu'elle ne sait pas corriger), elle s'arrête là sans forcer et rédige quand même le handoff, qui dit ce qui reste et pourquoi.
3. **Commit** : un commit de domaine `docs:` qui ne contient que `docs/handoff.md`, le dernier de la session, poussé. La réponse de la session donne le chemin et le SHA.
4. **Fin de branche de travail** : la session rédige un handoff d'office, même sans demande du mainteneur. En cours de branche, seulement sur demande.
5. **Verrou** : la PR de la branche de travail ne sort pas du brouillon tant que le handoff n'est pas à jour, c'est-à-dire tant que le dernier commit de la branche n'est pas celui du handoff. Tout commit postérieur (correction après revue, fusion de `main` après un correctif rapide) oblige à le réécrire avant la sortie du brouillon, ou avant de rendre la main pour la fusion si la PR est déjà sortie.
6. **Contrôle du verrou** : le script `.claude/outils/controle_handoff.sh` (copié tel quel du modèle) vérifie que le dernier commit ne modifie que `docs/handoff.md` ; la session le lance avant la sortie du brouillon et cite sa sortie. Le modèle de PR gagne une case « Handoff à jour ». Pas de job de CI.
7. **Sortie du brouillon** : par la session, une fois la CI verte constatée sur le commit du handoff ; elle rend ensuite la main au mainteneur pour la fusion.
8. **Correctifs rapides** : aucun `docs/handoff.md` sur une branche de correctif rapide, ni d'office ni sur demande ; le corps de la PR du correctif en tient lieu. Si le mainteneur demande un handoff à ce moment-là, la session demande où le déposer.
9. **Sans branche de travail ouverte** : en lecture, le handoff de `main` fait foi ; en écriture, la session demande où le déposer et n'écrit rien (aucun push direct sur `main`).
10. **Lecture** : seulement quand le mainteneur le demande (« lis le handoff »), pas à chaque démarrage. La session lit `docs/handoff.md` à la tête de la branche de travail et signale les commits faits après lui.
11. **Contenu** : la trame du skill `handoff`, adaptée au dépôt (texte entier : `docs/agents/handoff.md`, « Trame » et « Règles de rédaction »).
    - En-tête : branche, date, nature (cours ou fin de branche), mention « Rédigé par la session principale (IA) », état mesuré (tête, batteries, CI).
    - Cinq rubriques : (1) Suite prévue ; (2) En cours, et pourquoi ; (3) En attente du mainteneur (décisions, visas, issues proposées non créées) ; (4) Renvois (PR, issues, ADR, commits, feuille de route : chemin, numéro, SHA, jamais recopiés) ; (5) Skills, agents et workflows suggérés.
    - Règles : ne rien recopier de ce qui est écrit ailleurs ; marquer chaque affirmation « mesuré » ou « supposé » ; aucun secret ni donnée personnelle ; court, lisible à froid.
12. **Sans objet ici.** Le point 12 du modèle (étape « supprimer le `docs/handoff.md` hérité » du README, propre à un dépôt modèle) ne s'applique pas : ce dépôt n'est pas un modèle. La règle tient en quelques lignes dans `CLAUDE.md`, « Git et GitHub », qui renvoie à `docs/agents/handoff.md` (étapes, trame, lecture).
13. **Skill `/handoff` du plugin** : dans ce dépôt, la règle prime. Tout handoff, y compris demandé par `/handoff`, s'écrit dans `docs/handoff.md` ; les principes de contenu du skill restent. **Le plugin n'est pas requis** : sans lui, la conduite est la même.

**Lecture des points 5, 9 et 10** (reprise de l'annotation du 2026-12-05 de l'ADR 0004 du modèle, intégrée ici à la décision) : une branche de travail dont la PR est sortie du brouillon sans être fusionnée reste, pour le handoff, la branche de travail ; le handoff se lit à sa tête (point 10) et s'y réécrit après tout nouveau commit (point 5, « si la PR est déjà sortie »). Le point 9 ne vise que le cas où aucune PR de branche de travail n'est ouverte, en brouillon ou non. La puce « Session cloud » de `CLAUDE.md` et l'entrée « Branche de travail » de `CONTEXT.md`, qui identifient la branche de travail par sa PR brouillon, ne sont pas modifiées : la précision est portée par `docs/agents/handoff.md` (« Quand », « Lire »).

**Adaptations propres au dépôt** (complètent le point 11) :

14. **En-tête** : l'état mesuré comprend aussi le **compteur Fable de la branche** (`docs/agents/routage.md`, § 5.2 : « Fable <n> sur 3 »).
15. **Rubrique 3** : y figurent les **décisions du mainteneur prises en séance et non encore consignées par `architect`** dans `docs/feuille-de-route.md` (M-n, P-n), avec leur texte exact, leur date et leur source. Jusqu'ici, ces décisions avaient pour seule source la passation en commentaire de PR ; tant qu'elles ne sont pas consignées, le handoff est leur seule trace.
16. **Grandeurs** : un chiffre cité porte sa définition, son unité, son dénominateur et sa fenêtre (`CLAUDE.md`, « Rigueur »).
17. **Dépôt public** : aucun nom de pays réel associé à une configuration, en plus de l'interdiction des secrets et données personnelles.
18. **CI** : l'état de la CI de la tête se mesure par `gh api repos/Gerard-Garey/projet_macro/commits/<SHA>/check-runs`.
19. **Statut du fichier** : `docs/handoff.md` n'est pas de la documentation de fond. Son commit n'est pas un passage de `docwriter` (la règle 9 reste inchangée) et n'est pas soumis à l'expert pilote.
20. **Anciennes passations** : les commentaires de PR antérieurs restent des sources, citées telles quelles par la feuille de route et son historique ; ils ne sont pas migrés dans `docs/handoff.md`.

## Options écartées

Les options écartées de l'ADR 0004 du modèle valent ici, pour les mêmes raisons (commentaire de PR ; un fichier par branche ou daté ; handoff joint au dernier commit de tâche ; « à jour » sans exiger le dernier commit ; handoff sur une branche de correctif rapide ; branche dédiée sans branche de travail ; lecture à chaque démarrage ; contenu en cinq rubriques de compte rendu ; trame du skill telle quelle ou contenu libre ; job de CI pour le verrou ; case de PR sans script ; trame entière dans `CLAUDE.md` ; gabarit vide ; skill de projet ; deux usages distincts ; sortie du brouillon par le mainteneur). Elles ne sont pas recopiées ; s'y reporter.

Propres à ce dépôt :

- **Garder la passation en commentaire de PR** (pratique antérieure) : remplacée pour le motif donné en contexte.
- **Migrer les anciennes passations dans `docs/handoff.md`** : elles sont citées par numéro de commentaire dans la feuille de route ; les recopier créerait une seconde source sans rien ajouter (point 20).
- **Suivre le skill `/handoff` du plugin à la lettre** : il écrit hors du dépôt, et sa trame n'a ni rubrique « En attente du mainteneur » ni place pour les décisions de séance non consignées (point 15).
- **Garder l'étape README du point 12 du modèle** : sans objet, ce dépôt n'étant pas un modèle.

## Conséquences

- Fichiers touchés par la branche `claude/j3-f1c-attraction` :
  - `CLAUDE.md` : puce « Handoff dans `docs/handoff.md` » dans « Git et GitHub » ; verrou rappelé en fin de règle 10 ;
  - `docs/agents/handoff.md` (nouveau) : quand, écrire, sortir du brouillon, lire, trame, règles de rédaction ;
  - `.claude/outils/controle_handoff.sh` (nouveau, identique à celui du modèle) ;
  - `.github/pull_request_template.md` : case « Handoff à jour » ;
  - `README.md` : arborescence et « Façon de travailler » ;
  - `CONTEXT.md` : entrée « Handoff ».
- Aucune fiche d'agent ni aucun job de CI modifié.
- Effet sur les résultats du moteur : aucun (organisation du travail seulement).
- Premier `docs/handoff.md` : à la fin de la branche J3-f1c (ligne 15 ter), ou plus tôt sur demande du mainteneur.
- La tête citée dans l'en-tête est le parent du commit du handoff, un fichier ne pouvant pas contenir le SHA du commit qui le porte ; le SHA du commit du handoff est celui que donne la réponse de la session (point 3).
- Ce que l'ADR ne règle pas :
  - **verrou non imposé par la machine** : ni la CI ni le ruleset de `main` ne l'imposent (point 6) ; il repose sur la session, par le script et la case du modèle de PR ;
  - **contrôle de forme seulement** : le script établit que le dernier commit ne touche que `docs/handoff.md` ; il ne dit ni si ce handoff est de fin de branche, ni si son contenu est exact.

Issues : aucune. Décision prise sur instruction du mainteneur dans la branche `claude/j3-f1c-attraction` ; les commits `claude:` de gestion du dépôt qui la mettent en œuvre précèdent la ligne 15 ter (#233, #180, #235, #237).

## Annotations

### Annotation du 07/12/2026 (points 2 et 3 ; décision du mainteneur du 06/12/2026, P504)

Rédigée par `architect` à la consignation de la ligne 15 ter. Le texte d'origine n'est pas réécrit. Constat du 06/12/2026 : un handoff (`9d1283b`) a été rédigé pendant qu'un sous-agent `coder` tournait encore en arrière-plan. Le mainteneur a précisé, le même jour, les points 2 et 3 :

1. **« Terminer les tâches autorisées » (point 2)** comprend tout sous-agent, workflow ou commande en arrière-plan : la session attend leur retour et en traite le résultat, ou les arrête et le dit ; rien ne tourne pendant la rédaction, et aucun travail n'est relancé une fois la rédaction commencée (`06e84ce`, `CLAUDE.md` ; `3e20896`, `docs/agents/handoff.md`, « Écrire », étape 1).
2. **Le mainteneur n'est plus sollicité** de « rédige le handoff » jusqu'au commit du handoff : aucune question, aucun visa attendu ; un point de décision arrête la tâche concernée (ni commit, ni contournement) et va en rubrique 3 ; tout visa est reporté à la session suivante (`3fe5a13`, `CLAUDE.md` ; `8f35bcc`, `docs/agents/handoff.md`, étape 1). C'est la lecture de « s'arrêter là sans forcer » du point 2.
3. **Le handoff clôt la session (point 3, « le dernier de la session »)** : après son commit, plus aucun agent, commande ni commit, même si un résultat arrive ou si un hook le demande ; la session répond et s'arrête ; une reprise par le mainteneur dans la même session périme le handoff, à réécrire en entier (`06e84ce` ; `3e20896`, étape 7).

Aucun effet sur les résultats ; le script `controle_handoff.sh` est inchangé.

**Annotation du 2026-12-22** (ADR 0020, revue de version, reprise du modèle) : le point 7 est complété. L'événement `ready_for_review` ajouté à la CI la relance à la sortie du brouillon ; la session attend ce second passage vert avant de rendre la main, pour toute branche de travail (`docs/agents/handoff.md`, « Sortir du brouillon », étape 5).

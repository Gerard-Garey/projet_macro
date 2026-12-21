# Handoff — claude/j3-g2a3-suites-du-script-et-empreintes (21 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `a0dccb5` (dernier commit avant celui-ci), égale à `origin/claude/j3-g2a3-suites-du-script-et-empreintes`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes » :
> - unitaires : 2 750 passed, 2 skipped, 3 xfailed (session, à `a0dccb5`) ;
> - invariants : 1 064 passed, 3 skipped, 5 xfailed (`coder`, sur l'arbre de la reprise du rang 4, identique à `a0dccb5` hors docstring d'`outils/contre_epreuve_financement.py`) ;
> - concordance et matrices : « Aucun écart. » (session, à `a0dccb5`).
>
> CI : quatre contrôles verts à `ceebd1a` et à `d0e91aa` ; à `a0dccb5`, « Tests » en cours au moment de la rédaction. Celle du commit du présent handoff fait foi.
>
> Fable : 0 sur 3.

## 1. Suite prévue

Rangs 0 à 4 de la ligne 16 quinquies faits (plan : `docs/feuille-de-route.md` § 1 ; corps de la PR #282). Prochaine action : **rang 5, #277**. `coder` met en œuvre la règle R277 consolidée, visée par le mainteneur le 21/12/2026 (texte dans le corps de la PR #282, section « Rang 1 — règle des deux outils de #277 »). Ensuite :
- `audit` ;
- `monnaie` (pilote), avec `macro` consulté ;
- les trois empreintes (`08c732ba…`, `73081702…`, `2e0510d4…`) republiées une seule fois, avec un tableau avant / après et le visa du mainteneur (P586).

Puis rang 6 (`docwriter`, un commit `docs:` par issue), rang 7 (revue finale complète et `/code-review`), rang 8 (consignation, handoff de fin, sortie du brouillon).

Avant le rang 5, `architect` consigne P619 dans la feuille de route : le visa de R277 n'y est pas encore (voir la rubrique 3).

## 2. En cours, et pourquoi

Rien n'est engagé sans commit.

Faits qui ne sont écrits nulle part ailleurs :
- **Empreinte brute de `outils/mesures_longues.py`** : `09dbf346…` dans ce conteneur, à la tête comme avant le rang 2, au lieu de `3f854ec3…` (mesure de `coder`, confirmée sans rapport avec le diff par `audit`). `3f854ec3…` n'a jamais été reproduite que dans un même conteneur. Le critère commun 1 (« `mesures_longues.py` (`3f854ec3…`) ») ne se lit donc dans un conteneur que comme « identique à la tête ». La CI verte à `ceebd1a` ne dit pas, à elle seule, si la CI contrôle cette empreinte (supposé, non vérifié). L'empreinte normalisée de #277 (rang 5) est faite pour lever ce point.
- **Réserves mineures restantes** : les rangs 3 et 4 ont épuisé leur unique reprise. Les réserves restantes sont notées dans le corps de la PR #282 (sections « Rangs 2 et 3 » et « Rang 4 ») et sont à traiter aux corrections de la revue finale (rang 7) :
  - motif « référence nulle » à n'appliquer que si l'étendue est finie (`monnaie`) ;
  - lignes « nan » de la section superneutralité et « inf » de l'invariance (`audit`) ;
  - espion de `_cadre` en lecture « a » seule, et site F gardé par le seul scanner (`audit`).
- **Avis complets** (`macro` et `monnaie` sur #280 et #229, `monnaie` sur R277) : leur essentiel est dans P615 à P618 (feuille de route) et dans le corps de la PR. Les fichiers du scratchpad disparaissent avec le conteneur.
- **Méthode des commits multiples** : faire préparer par `coder` les fichiers de chaque état intermédiaire dans le scratchpad, les sauvegarder avant tout commit, puis les copier dans l'arbre et commiter un à un (rangs 3 et 4).

## 3. En attente du mainteneur

- **P619, à consigner** : la décision existe seulement dans le corps de la PR #282 et dans ce fichier. Question : « Visa de la règle des deux outils de #277 (R277 consolidée, monnaie pilote, macro d'accord), avant le code du rang 5. […] Quel choix ? » ; réponse « **Viser R277 consolidée (Recommandé)** » (séance du 21/12/2026). Effet : R277-0 à R277-8 deviennent le critère du rang 5 ; le point 6 de P603 est étendu aux t½ (S2, 27 lignes, et #88, à 4 décimales) ; trois assertions de `tests/unitaires/test_mesures_longues.py` (l. 281, 321, 322-323) changent avec le point 2 de P603.
- **Issue proposée par `macro`, non créée** : « Tests : oracles de G_r, Γ̄ et du facteur du salaire restés sur l'ancienne forme (suite de #253) », `needs-triage`. Texte dans le corps de la PR #282 (section « Rang 4 »).
- **Lignes « nan » de la section superneutralité** (suite de #188) : `audit` propose une issue, `monnaie` un constat sans action ; à trancher.
- **Trois libellés publiés en notation `(1 + g)^{1/n_a}`**, égaux en arithmétique exacte, hors de la liste du rang 1 : `outils/contre_epreuve_financement.py:765`, `outils/maquette_conjointe.py:1752`, `outils/etat_stationnaire.py:2005`. `macro` dit s'ils sont repris au rang 6.
- **Annotation de l'ADR 0014** en plus de l'ADR 0017 pour #229 (recommandée par `architect`) : décision au rang 0 de J3-g1.
- Toujours ouverts : #270 D1 et creux ex æquo de #261 (P601) ; #280 (republication en J3-g2b, P617, P618) ; #283 (à rattacher).

## 4. Renvois

- **PR #282** (brouillon) : corps (plan, critère de #253, R277 visée, commits, reprises, réserves, tableau avant / après du rang 4, issue proposée, escalades).
- **Feuille de route** : § 1 (fiche de la ligne 16 quinquies) ; § 4 (P609 à P618, points ouverts) ; historique, partie N.
- **Commits de la session sur la branche** : `git log --oneline e5cbb22..a0dccb5` :
  - rang 0 : `806a8b5` ;
  - P615 à P618 : `cc58466` ;
  - fusion de `main` : `5a34296` ;
  - #204 : `6f2a3f3`, `d0e91aa` ;
  - #205 : `7222db0`, `481fc30` ;
  - #206 : `e84763b`, `ceebd1a` ;
  - #253 : `1e18d58`, `a0dccb5`.
- **Correctif rapide de #216, point 1** : `c9e1dfa`, PR #281, fusionnée (`681a9af`) ; #216 reste ouverte (point 2 en J3-g2b).
- **Issue créée** : #283 (P616).
- **Handoff précédent** : `0204eba` (fin de la ligne 16 quater).

## 5. Skills, agents et workflows suggérés

- `architect` : consigner P619 (et, s'il y a lieu, l'issue proposée).
- Rang 5 : `coder` (R277-1 à R277-7, mutations), `audit`, `monnaie` puis `macro` ; `mesures_longues.py` dure environ 877 s par exécution.
- Rang 6 : `docwriter` (règle 9), puis validation de `monnaie` et `macro` ; skill `compiler-doc` (installer TeX Live d'abord en session cloud).
- Rang 7 : `audit` (revue finale), puis `/code-review`.
- Toute mutation d'agent se fait sur une copie `git archive` sous le scratchpad ; jamais `git stash`.

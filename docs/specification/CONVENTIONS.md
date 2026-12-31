# Conventions de la spécification v3

Règles obligatoires pour écrire et modifier `docs/specification/nations_et_marches.tex`, la spécification de *Nations & Marchés* (moteur v3). Elles s'imposent à `docwriter`, seul agent qui écrit dans `docs/specification/`, et à toute session qui y touche. Elles mettent en œuvre `docs/exigences.md` § 3 (exigences documentaires) et s'inspirent des conventions LaTeX du dépôt public `Gerard-Garey/outil_usp` (`docs/latex/CONVENTIONS.md`), adaptées à un document de conception économique compilé en XeLaTeX.

Ce fichier est tenu par `docwriter` (décision du mainteneur du 30/09/2026). Une convention ne change que par une mise à jour datée de ce fichier, renvoyant à l'ADR ou à la décision du mainteneur qui la motive. Le vocabulaire est celui de `CONTEXT.md`.

Trois choses priment, dans cet ordre (`docs/exigences.md` § 1.2) :
1. la **concordance exacte** entre la spécification et le moteur : toute équation active est documentée, toute équation documentée est exécutée ;
2. la **reproductibilité** : un chiffre du document se remesure ;
3. la **lisibilité** pour un lecteur qui n'a pas accès au code, joueur compris.

## 1. Structure : le plan fixe

### 1.1 Plan du document

Le document est un **fichier unique**, `nations_et_marches.tex`, dans la forme de la spécification v1.5 (`archive/v1.5/Nations_et_Marches_v1_5.tex`) : classe `article`, encadrés `tcolorbox`, tables `longtable`. Le plan ci-dessous est fixe : l'ordre des sections et leurs titres ne changent pas d'une version à l'autre ; une section s'ajoute à l'emplacement réservé, ne se déplace pas (seule exception : la table « Ce qui change », passée de la tête du document à l'annexe C par la décision M50, #319). Chaque section porte un label `sec:<nom>`.

| Ordre | Section | Label | Contenu | Jalon |
|---|---|---|---|---|
| — | Page de titre, résumé, table des matières | — | Version, date, périmètre exécuté | J1 |
| 1 | Objet, principes et lecture du document | `sec:objet` | Les cinq principes de conception (`docs/exigences.md` § 2.1) ; comment lire une équation et son encadré ; les trois statuts épistémiques | J1 |
| 2 | Cadre : temps, entités, comptabilité | `sec:cadre` | Entités et indices ; convention calendaire ; matrice des bilans et **matrice des flux de transactions sous forme de tableau** ; identités et tolérances ; règles de caisse ; ordre des phases d'un pas | J1 |
| 3 à 10 | **Un bloc par section**, dans l'ordre de l'inventaire `docs/blocs/README.md` : production et stocks ; travail et salaires ; prix ; ménages ; investissement et financement des entreprises ; banque commerciale ; banque centrale et anticipations ; État et dette | `sec:<bloc>` (même radical que les labels d'équation, § 2.1) | Équations avec encadré « Lecture », statut, provenance, paramètres | J1 |
| 11 | Leviers du joueur (socle) | `sec:leviers` | Catalogue des leviers de l'économie fermée : levier, type, unité, délai, contrepartie comptable | J1, J4 |
| 12 | État stationnaire résolu et calibration | `sec:calibration` | Table de calibration (§ 4.3) ; état stationnaire recalculable à la main ; test zéro et ses bandes, écrites avant l'essai | J1, J3 |
| 13 | Validation : tests, propriétés, faits mesurés | `sec:validation` | Ce que le moteur produit, avec la commande qui le produit ; distinction produit / établi / contesté | J3 |
| 14 | *Réservé* : économie ouverte et régimes de souveraineté | `sec:ouverture` | Commerce, change, balance des paiements, régimes A à E | J5 |
| 15 | *Réservé* : actifs et crises financières | `sec:crises` | Actifs, ruées, défaut, hyperinflation, économie effondrée | J6 |
| 16 | *Réservé* : systèmes économiques, soutien politique, jeu | `sec:jeu` | Planification, nationalisation, score, conditions de fin | J7 |
| 17 | Pistes écartées | `sec:ecartees` | Reprises de `docs/exigences.md` § 2.8, puis complétées par les fiches comparatives | J1 |
| 18 | État des chantiers ouverts | `sec:chantiers` | Ce qui a été essayé et pourquoi cela a échoué (§ 4.4) | J1 |
| A | Correspondance équations ↔ code | `sec:correspondance` | Table label ↔ module et fonction, générée ou vérifiée par le script de concordance | J1 |
| B | Glossaire de la notation | `sec:glossaire` | Table des symboles (§ 5.3) | J1 |
| C | **Journal des mesures** | `sec:journal` | En tête, « Ce qui change en v3.x » (`sec:changements-v3x`, § 4.4) ; puis, par section d'origine, valeurs remplacées et anciens verdicts (§ 4.5) | J3 |

Les sections *réservées* figurent dans le squelette avec une phrase qui dit leur jalon ; elles ne contiennent aucune équation avant la décision du mainteneur qui les ouvre. L'ordre « pistes écartées » puis « chantiers » suit celui de la v1.5 (§ 17–18 de la v1.5), qui plaçait la feuille de route dans le document : la feuille de route de la v3 est hors document (`docs/feuille-de-route.md`) et n'y est pas reproduite.

### 1.2 Structure d'une section de bloc

Chaque section de bloc (3 à 10) suit le même déroulé :
1. **Rôle du bloc** : ce qu'il lit (état d'ouverture), ce qu'il rend (flux proposés, variables nouvelles), les blocs avec lesquels il partage une frontière ;
2. **Équations**, chacune avec son gabarit (§ 2) ;
3. **Paramètres du bloc** : renvoi à la table de calibration, jamais une seconde table ;
4. **Leviers** qui touchent le bloc : encadré `joueur` (hérité de la v1.5), renvoi au catalogue ;
5. **Ce que le moteur ne fait pas** : encadré de portée, où les simplifications assumées sont nommées.

### 1.3 Renvois

- Tout renvoi passe par `\ref`, `\eqref` ou `\autoref` sur un label nommé : **aucun numéro d'équation, de section, de table ou de page écrit en dur**. La v1.5 en contenait (« (41) et (43) ») et ils ont survécu à une renumérotation ; c'est l'un des défauts relevés dans son inventaire.
- Seule exception : la **citation d'un document archivé et figé** (v1.5, v2.0), dont les numéros ne bougent plus : on écrit « v1.5, éq. (35), § 8.1 ». Forme exacte reconnue par le script (§ 9, règle 6) : `v1.5` ou `v2.0`, virgule, `éq.` ou `éqs.`, puis le numéro entre parenthèses ; espace ordinaire ou `~` admis entre ces éléments ; des numéros supplémentaires s'ajoutent par « , » ou « et » (« v1.5, éqs. (41) et (43) »). Une mention d'un document archivé hors de cette forme est relevée, comme tout numéro entre parenthèses en dehors des exemptions du § 9, règle 6. Ces citations ne renvoient jamais à une équation du présent document.
- Une énumération dans la prose s'écrit avec `enumerate`, jamais par des numéros entre parenthèses « (1) », « (2) » : le script les relèverait comme des numéros en dur.
- Familles de labels : `eq:` (équations, § 2.1), `sec:` (sections), `tab:` (tables), `fig:` (figures). Minuscules ASCII, mots séparés par un tiret.
- Un label ne se renomme pas. Si une équation est retirée, son label disparaît du document et sa balise du code dans le **même commit**, et la table « Ce qui change » le consigne.

## 2. Gabarit d'équation

### 2.1 Label

Chaque équation numérotée porte un label `eq:<bloc>-<nom>` :
- `<bloc>` est le radical du module de `src/nations/blocs/` visé par l'inventaire `docs/blocs/README.md` (`production`, `travail`, `prix`, `menages`, `investissement`, `banque`, `banque_centrale`, `finances_publiques`) ; pour les identités comptables du cadre, `noyau` ; pour l'ordonnanceur et le calendrier, `moteur` ; pour les grandeurs de la couche d'observation (`src/nations/observation/`), `observation` (décision P44 (b) du mainteneur du 15/10/2026 ; ADR 0008, annotation du 15/10/2026 ; premier label : `eq:observation-ratio-pib-annuel`, fiche « temps et comptabilité » § 9.8) ; le script de concordance admet ce radical depuis l'issue #115 (§ 9, règle 2), et ce premier label est entré dans la spécification avec sa balise dans `src/nations/observation/` (issue #176). Une grandeur que la restitution **affiche** (tableau du tour, rapport) ne porte pas de label : un tableau de la spécification la définit, et une formule y reste en `equation*` ou dans le texte (décision P743 du mainteneur du 31/12/2026 ; exemple : `tab:rapport-taux`) ;
- `<nom>` décrit ce que l'équation détermine (`eq:prix-cout-unitaire`, `eq:menages-consommation`, `eq:banque_centrale-regle-taux`) ;
- minuscules ASCII, chiffres admis, mots séparés par un tiret ; le tiret bas n'apparaît que dans le radical du module. Expression régulière du script de concordance : `eq:[a-z][a-z0-9_]*-[a-z0-9]+(-[a-z0-9]+)*`.

Une équation qui ne porte pas de label n'est pas numérotée (`equation*`) : c'est un rappel, une définition intermédiaire ou une dérivation, jamais une règle exécutée par le moteur. Dans la v1.5, 18 équations numérotées sur 65 n'avaient pas de label : cette situation est interdite ici.

### 2.2 Balise de code

Le moteur porte, pour chaque label, **exactement une** balise de commentaire `# eq:<bloc>-<nom>` dans `src/`, **seule sur sa ligne**, la ligne qui précède l'instruction où l'équation est calculée. Réciproquement, chaque balise du code a son label dans la spécification. Le script `outils/concordance_spec_moteur.py --strict` le vérifie en CI (`docs/exigences.md` § 3.3) ; un écart relevé en cours de branche se corrige aussitôt par un commit `docs:` minimal (règle 9 de `CLAUDE.md`).

Ce que le script tient pour une balise : tout commentaire Python qui commence par un ou plusieurs `#`, des espaces facultatifs, puis `eq:` (motif `^#+\s*eq:`). Chaque commentaire de cette forme compte pour l'unicité : une équation mentionnée dans un second commentaire `# eq:…` (rappel, explication) crée un doublon et un écart ; un commentaire qui ne commence pas par `eq:` après les `#` n'est pas une balise (`# voir eq:prix-marge` évoque l'équation sans la baliser). Une balise placée en fin d'une ligne de code (`x = … # eq:…`) est un écart : elle va seule sur la ligne précédente.

Une équation qui se calcule en plusieurs endroits du code est un défaut de code (localité), pas un motif de dédoubler la balise. Une équation de la spécification que le moteur n'exécute pas encore ne porte pas de label `eq:` : elle est présentée dans une section **proposée** (§ 4.1).

### 2.3 Forme LaTeX

```latex
\begin{equation}\label{eq:prix-cout-unitaire}
  c^u_{j,t} = \frac{W_{j,t}\,(1+\tau_S)\,L_{j,t} + \sum_k p_{k,t}\,X_{kj,t}}{Y_{j,t}}
\end{equation}
\begin{lecture}[coût unitaire de production]
\variables $c^u_{j,t}$ : coût unitaire du secteur $j$ au pas $t$, en unités monétaires par unité de bien ; $W_{j,t}$ : salaire nominal par pas ; …
\sens Le coût unitaire additionne le coût du travail chargé et le coût des intrants, rapportés à la production du pas.
\hyp Rendements constants sur le pas ; intrants payés au prix du pas courant.
\limites Ne comprend ni le coût du capital ni les impôts sur la production, portés par la marge (\eqref{eq:prix-marge}).
\tracabilite{dérivée}{v1.5, éq. (21), § 6.2 ; retenue par la décision Mn}{nations.blocs.prix.cout_unitaire}
\end{lecture}
```

(`Mn` tient ici la place du numéro de la décision, par exemple `M16` ; notation au § 2.3, « provenance ».)

Chaque équation numérotée qui porte un label est **immédiatement suivie** de son encadré `lecture`, avant l'équation numérotée suivante (§ 9, règle 8) ; un environnement multiligne (`align`…) qui porte plusieurs labels est suivi d'un encadré par label, ou d'un encadré unique qui les commente tous, mais jamais d'une autre équation numérotée avant le premier encadré.

L'encadré **« Lecture »** est l'environnement `lecture` de la v1.5, en **quatre rubriques, dans cet ordre, toutes présentes** :
1. `\variables` : chaque symbole de l'équation, avec sa définition, son **unité**, son **dénominateur** s'il s'agit d'un ratio, et sa **fenêtre** (ouverture ou clôture du pas, moyenne mobile et sa longueur) ;
2. `\sens` (« Ce que dit l'équation ») : en langage courant, lisible par un joueur ;
3. `\hyp` : ce que l'équation suppose ;
4. `\limites` : ce qu'elle ne fait pas, les cas où elle est fausse, les bornes qui s'y appliquent, avec leur activité à l'état stationnaire (§ 2.4).

L'encadré se termine par une **ligne de traçabilité** obligatoire, `\tracabilite{<statut>}{<provenance>}{<objet du code>}`. Ce n'est pas une cinquième rubrique de lecture ; c'est le lien avec `docs/exigences.md` § 2.4 et § 3.2 :
- **statut** : `dérivée`, `approchée` ou `choix de conception`, sans autre valeur ;
- **provenance** : `v1.5, éq. (n), § x.y` ; pour la v2.0, le chemin du fichier sous `archive/v2.0/` et la fonction, écrits en `\texttt{}` (jamais en `\code{}`, réservé aux objets de `src/` et `outils/`, § 5.4), ou la forme « v2.0, éq. (n) » du § 1.3 quand la pièce archivée numérote l'équation citée ; ou `nouvelle : <référence retrouvée>` ; suivie de la **décision du mainteneur** qui l'a retenue et du renvoi à la fiche comparative du bloc. La décision s'écrit sous sa **forme canonique `Mn`** (`M16`, comme dans `docs/feuille-de-route.md` et les ADR) ; « M-n » n'est que la désignation générique d'une décision quelconque dans la prose de ce fichier et des fiches. Le script reconnaît les deux graphies (§ 9, règle 4) ;
- **objet du code** : nom qualifié du module ou de la fonction qui porte la balise, vérifié par le script de concordance (§ 5.4).

Une équation dont le statut est « choix de conception » ne cite aucune référence théorique à son appui ; une équation « dérivée » dit de quel problème ou de quelle identité elle dérive, et où la dérivation est donnée (dans le document, ou dans le cours au jalon J8). La v1.5 encadrait déjà deux équations « choix de conception, pas résultat théorique » (v1.5, éq. (41) et (43)) : c'est cet usage qui est généralisé.

### 2.4 Paramètres

Chaque paramètre d'une équation figure **une fois** dans la table de calibration (`sec:calibration`, `tab:calibration`), avec : symbole, nom du paramètre dans le code (`\code{…}`), valeur, unité, source (référence retrouvée, fait mesuré avec sa commande, ou « choix de conception »), et label de l'équation qui l'emploie. Un paramètre retiré sort de la table et du glossaire dans le même commit que l'équation qui l'employait ; la v1.5 en gardait quatre en usage après retrait (s₇, s₅, λ₂, θ₆).

Toute **borne** est déclarée, et l'on préfère un mécanisme à une borne (`docs/exigences.md` § 2.7). Deux types de bornes se distinguent (décision du mainteneur du 03/10/2026, issue #38, lecture (ii)) :
- la **borne à seuil libre** (plancher, plafond, saturation, `clip` dont la valeur est un choix) est un paramètre déclaré, présent dans la table et dans les `\limites` de l'équation bornée ; le document dit pourquoi un mécanisme n'a pas été préféré à la borne ; quand son seuil est une grandeur du modèle (une **base**, par exemple des dépôts d'ouverture) et non un nombre, elle figure dans la table **sans valeur numérique**, avec sa base et son motif, et aucun paramètre fictif (fraction égale à 1) n'est introduit (décision du mainteneur du 03/10/2026, fiche « ménages » § 9.10 : plafond du budget de consommation) ;
- la **contrainte de conservation ou de technique**, sans valeur libre (non-négativité d'une quantité physique ou d'un encours, disponibilité d'un stock, limite d'une technique à coefficients fixes, définition comptable telle que l'emploi au plus égal à la population active), n'exige pas de paramètre : elle exprime une identité ou la technique, pas un réglage. Elle est déclarée dans les `\limites` de l'équation bornée, qui disent si elle est active à l'état stationnaire, et elle figure dans au moins un test : tant que le bloc n'est pas codé (jalon J1), le test est déclaré dans la fiche comparative du bloc (§ 9.6, « Tests attendus ») ; la spécification cite le test dès qu'il existe dans `tests/` (jalon J3). Exemples : le plancher $y^\ast \ge 0$, la disponibilité $v \le \mathit{IN}^{\mathrm{vol}} + y$ et la technique $y \le \mathit{pr}\,N$ du bloc production et stocks (`sec:production-conditions`), l'emploi au plus égal à la population active (bloc travail).

**Critère de tri.** Une borne est une contrainte de conservation ou de technique si l'assouplir, si peu que ce soit, contredirait une identité comptable, la définition d'un encours de la matrice des bilans ou la technique déclarée ; sinon, elle est à seuil libre. Une contrainte de conservation resserrée devient une borne à seuil libre : $N \le L$ (population active) est de conservation, mais $N \le 0{,}97\,L$ est à seuil libre ; le plafond du taux d'utilisation est de technique si la capacité est le maximum technique, à seuil libre si c'est une capacité normale ; le plancher à zéro d'un taux nominal est à seuil libre, puisqu'un taux négatif ne contredit aucune identité.

**Limite de saisie d'un levier** (ADR 0022, point 19) : elle refuse un ordre du joueur et ne borne aucune équation. Ce n'est pas une borne au sens de ce paragraphe : elle figure au catalogue des leviers (`nations.leviers.catalogue`), et la section `sec:leviers` en donne la valeur, la décision et le caractère provisoire.

## 3. Préambule

- Le préambule est celui de la v1.5 (lignes 1 à 57 de `archive/v1.5/Nations_et_Marches_v1_5.tex`, tout ce qui précède `\title`, ligne 58), **recopié tel quel et intouché** ; le titre, le sous-titre et la date (lignes 58 à 62 de la v1.5) sont propres à chaque version et portent « version 3.x » et le périmètre exécuté : `\documentclass[11pt,a4paper]{article}`, `fontspec` avec Latin Modern, `polyglossia` en français, `amsmath`, `tcolorbox`, `longtable`, `hyperref`, `tikz`, les environnements `lecture`, `design`, `lit`, `joueur`, `vic`, les macros `\variables`, `\sens`, `\hyp`, `\limites`, `\pos`, `\clip`, `\ind`, `\og`, `\fg`.
- Les ajouts propres à la v3 sont regroupés **après** ce préambule, dans un bloc délimité par les commentaires `% ---- Compléments v3 : début ----` et `% ---- Compléments v3 : fin ----`. Au squelette, ce bloc contient au moins :
  - `\newcommand{\code}[1]{\texttt{\detokenize{#1}}}` : cite un objet du code (§ 5.4) ; `\detokenize` permet d'écrire l'identifiant exactement comme dans le code, tiret bas compris, ce que le script relit ;
  - `\newcommand{\tracabilite}[3]{…}` : ligne de traçabilité (§ 2.3) ;
  - un environnement `proposee` (tcolorbox) pour les sections proposées (§ 4.1) ;
  - un environnement `portee` (tcolorbox) pour les encadrés « ce que le moteur ne fait pas ».
  - `\newsavebox{\boitebarre}` et `\newcommand{\barre}[1]{…}` : une valeur remplacée reste visible, barrée d'un filet (`\rule`), sans paquet nouveau (`ulem` et `soul` ne sont pas dans la liste de paquets ci-dessous) ; la boîte ne se coupe pas en fin de ligne : `\barre` est réservée à des valeurs courtes, et au journal des mesures (§ 4.5).
- Le bloc de compléments ne change que sur mise à jour de ce fichier ; `docwriter` n'y ajoute rien de sa propre initiative. Aucun paquet n'est retiré du préambule v1.5 même s'il semble inutilisé (`tikz` sert aux figures de bilans).
- La compilation est **XeLaTeX** ; le document ne doit dépendre d'aucun paquet absent de MiKTeX (poste local) ou de TeX Live tel qu'installé en CI et en session cloud, c'est-à-dire des paquets `texlive-xetex`, `texlive-lang-french`, `texlive-latex-recommended`, `texlive-latex-extra`, `texlive-pictures`, `texlive-fonts-recommended` et `fonts-lmodern`. Cette liste est celle du job « Compilation de la spécification » de `.github/workflows/ci.yml` et de la variable `PAQUETS_TEXLIVE` du hook `.claude/hooks/preparer_latex.sh` ; les trois se tiennent identiques. Le préambule v1.5 gère déjà l'absence de `dsfont` (`texlive-fonts-extra`, non installé).

## 4. Contenu : invariants

### 4.1 Le document décrit le moteur exécuté

- Une équation numérotée est une équation **exécutée** par `src/nations/`, dans la configuration de référence, avec les coefficients de la table de calibration. Avant d'écrire qu'un mécanisme agit, vérifier qu'il est actif (`CLAUDE.md`, « Rigueur »).
- Un mécanisme décidé par le mainteneur mais pas encore codé s'écrit dans un encadré `proposee`, sans label `eq:`, avec le numéro de la décision (`Mn`, § 2.3) et l'issue qui le réalisera. L'encadré disparaît quand le code arrive et que l'équation reçoit son label.
- Un mécanisme non décidé n'entre pas dans le document : il reste dans la fiche comparative (`docs/blocs/`).

### 4.2 Statuts épistémiques et chiffres

- Trois choses ne se confondent jamais (`docs/exigences.md` § 2.4) : ce que le **modèle produit** (se recalcule, ne porte pas de source, cite la commande qui le produit) ; ce qui est **établi** (source et date) ; ce qui est **contesté** (les positions sont nommées). Un résultat du modèle n'est jamais présenté comme un fait empirique.
- Un **chiffre ne se recopie pas, il se remesure** : tout chiffre issu du moteur est accompagné, dans le document ou dans la section de validation, de la commande `uv run …` qui le produit et du commit ; le compte rendu de `docwriter` dit comment il l'a remesuré. Un chiffre qui vient d'une source se vérifie contre elle.
- Une **grandeur** porte sa définition, son unité, son dénominateur et sa fenêtre, dans les tableaux comme dans les critères. Un ratio de stock dit sur quel PIB (annuel, nominal, courant) il est rapporté ; un taux dit s'il est annualisé ; une moyenne dit sa longueur.
- Un **critère** (bande du test zéro, seuil d'un test de mécanisme) s'écrit avant l'essai et ne se déplace pas après observation ; une correction de critère mal posé est prospective et l'ancien verdict reste publié, dans le journal des mesures (§ 4.5).
- Toute **référence** est une publication retrouvée, citée avec auteur, année, titre ; aucune page ni formule n'est inventée. Quand la littérature ne permet pas de conclure, le document l'écrit.

### 4.3 Conservation

- Aucun développement, justification, mesure ou référence n'est supprimé sans raison. Quand un passage est retiré parce qu'il est faux, le compte rendu de `docwriter` le cite intégralement, avec ce qui le remplace et pourquoi ; la table « Ce qui change » en garde la trace.
- Un passage correct reste tel quel : la mission de `docwriter` est d'élever la précision dans le plan existant, pas de réorganiser.
- Une **valeur publiée remplacée** et un **ancien verdict** restent publiés, dans le journal des mesures (§ 4.5) ; le corps ne porte que la valeur et le verdict en vigueur (décision M50, #319, qui remplace la règle du 05/10/2026 : valeur barrée dans le texte, à côté de la nouvelle).
- La **liste des instabilités connues** de la première tentative (synthèse des faits mesurés d'`archive/`) est reprise dans `sec:chantiers` dès le squelette et tenue à jour : une instabilité ne se réintroduit pas sans fait nouveau et test (`docs/exigences.md` § 2.8).

### 4.4 Tables de version et chantiers

- Chaque version a sa table **« Ce qui change en v3.x »** (colonnes fixes : numéro, modification, section touchée, ce que le moteur ou l'audit a révélé), en tête du journal des mesures, la plus récente d'abord, celles des versions antérieures conservées à la suite. Une ligne dit ce qui change et renvoie à la section ; les valeurs remplacées vont dans l'entrée du journal, sans y être répétées. Le titre d'une version y est un `\subsubsection*`, pour que la table reste d'un bloc.
- Chaque version se termine par l'**état des chantiers ouverts**, table à colonnes fixes (version d'ouverture, chantier, état : ouvert / partiel / clos, ce qui a été essayé et pourquoi cela a échoué). Un chantier clos reste dans la table.
- Les **décomptes** (nombre d'équations, de paramètres, de tests, de labels) ne s'écrivent pas en toutes lettres dans la prose : ils se lisent dans les tables et sont vérifiés par le script de concordance. La v1.5 affichait quatre totaux de tests discordants (26, 36, 37, 43).

### 4.5 Corps et journal des mesures

Le **corps** (sections 1 à 18, annexes A et B) décrit l'état en vigueur ; le **journal des mesures** (annexe C, `sec:journal`) garde ce qui a été publié puis remplacé. Rien n'est supprimé (décision M50, #319 ; ADR 0004, fichier unique).

**Ce qui va où.**

| Au corps | Au journal |
|---|---|
| Équations et encadrés | Table « Ce qui change » |
| Calibration en vigueur et ses sources | Valeur d'une calibration, d'une forme ou d'un outil remplacés, barrée ou non |
| Verdict en vigueur, avec sa commande et son commit | Ancien verdict, ancien énoncé d'un critère, commits des mesures antérieures |
| Mesure de maquette sans équivalent sur le moteur | Mesure de maquette remplacée par une mesure du moteur de la **même grandeur**, sur le même périmètre |
| Sensibilité ou variante calculée à la calibration en vigueur | Explication de l'écart entre une ancienne valeur et la nouvelle |
| Limites, pistes écartées, chantiers (clos compris), instabilités | Phrase qui ne dit que la procédure (qui a décidé, visé ou relu, et quand) |

Dans le doute (périmètres différents, valeur ancienne qui fonde encore une limite), le passage reste au corps et la question va à l'expert pilote.

**L'unité est la phrase ou la ligne de tableau.** Une phrase va jusqu'à son point final, formule hors texte et points-virgules compris ; un élément de liste ou une légende se découpe en phrases.
- Unité **entièrement** ancienne ou de procédure : elle est **déplacée**.
- Unité **mixte** : elle est **copiée telle quelle** au journal, valeurs en vigueur comprises, puis allégée au corps **par suppression seulement**. Ponctuation, majuscule et parenthèses vides se raccordent librement. Toute autre retouche est une phrase réécrite.
- Unité **en vigueur**, sans rien d'ancien : inchangée, même si elle porte des références de procédure.
- Un intertitre en gras (`\textbf{…}`) reste au corps quand sa phrase est déplacée ; il est copié avec elle.
- Le compte rendu liste, pour l'expert pilote, **toute phrase nouvelle ou réécrite du corps**, avant et après ; le renvoi au journal, de forme fixe, en est dispensé.
- Quand la phrase déplacée définit un terme que la suivante réemploie, la définition est reportée dans la phrase gardée, déclarée réécrite. Un allégement se juge sur la phrase finale, relue en entier : elle doit rester claire et correcte.
- Une ligne de tableau plus haute qu'une page est coupée sans message de TeX : largeurs de colonnes et corps de police peuvent changer, au corps comme au journal ; le bas des pages se contrôle sur le PDF.
- « Telle quelle » admet la perte de l'habillage : `\item`, `\label{…}`, `\caption{…}`, macros de rubrique (`\variables`, `\sens`, `\hyp`, `\limites`), réglages de composition (`\setlength`, `\par`).

**Forme du journal.**
- Une sous-section par section d'origine, dans l'ordre du plan, label `sec:journal-<section>` (`sec:journal-menages`), après « Ce qui change ». Aucun label du journal ne finit par `-conditions`, suffixe des sections que lisent les outils et les tests.
- Une **entrée** commence par un intitulé, seul texte ajouté à une unité déplacée ou copiée pendant la séparation : grandeur ou critère, et renvoi à la sous-section d'origine, sous la forme `\textbf{…} (\S\ref{…}).`, un seul renvoi. Une ligne vide sépare deux entrées. Un « ci-dessus » y garde le sens qu'il avait dans cette sous-section. Les lignes d'un même tableau forment une entrée, avec ses en-têtes de colonnes.
- Aucun `\label` ni encadré n'est recopié : l'encadré reste au corps, seule la phrase est copiée. Un tableau entièrement ancien est déplacé, avec son label.
- Une valeur non barrée du journal était en vigueur **à la date de l'entrée** ; seul le corps dit l'état en vigueur. Une entrée ne se met pas à jour, à deux exceptions près : une empreinte que le corps ne publie plus y est barrée, car `outils/empreintes_publiees.py` refuse deux empreintes différentes pour une même commande ; un `\code{…}` dont l'objet a disparu devient `\texttt{…}` (§ 5.4).

**Renvoi du corps au journal.** Au plus un par section (`\section`), à la fin de son premier paragraphe (juste avant sa dernière phrase quand celle-ci finit par « : »), et un par tableau, à la fin de sa légende, sous la forme « Valeurs remplacées et anciens verdicts : `\S\ref{sec:journal-<section>}`. ». Aucun renvoi dans une phrase, une cellule ou un encadré.

**À chaque republication**, commit de republication compris (`CLAUDE.md`, « Git et GitHub »), le même commit :
1. verse au journal l'unité remplacée, telle qu'elle était, ses valeurs remplacées barrées (`\barre{…}`) et suivies des nouvelles ; pour une série de valeurs, le tableau avant / après du visa en tient lieu ;
2. complète l'entrée : date, provenance de l'ancienne valeur, commande et commit de la nouvelle, décision, explication de l'écart ;
3. écrit au corps la seule valeur en vigueur, sans `\barre` ni « auparavant ».

Une entrée nouvelle s'ajoute à la fin de sa sous-section. Le corps ne porte aucune valeur barrée : un test le contrôle (`tests/unitaires/test_journal_des_mesures.py`).

**Renvois de procédure dans le corps** (numéros P, issues, dates de décision ou de visa).
- Restent toujours : la décision `Mn` et la source d'une valeur (date de consultation comprise) ; l'ADR ; la commande et le commit d'un verdict ; les mentions « écrit avant l'essai » et « corrigé de façon prospective » ; l'issue **ouverte** qui porte une limite, un défaut connu ou un chantier.
- Un numéro P, une issue close ou une date ne reste que s'il est la **seule** source d'une valeur, d'une clause ou d'une lecture en vigueur.
- Les autres ne s'écrivent plus dans un texte nouveau, et sortent d'une unité quand elle est de toute façon copiée au journal. On n'allège pas une unité pour ce seul motif : il faudrait la copier en entier.

## 5. Typographie et notations

### 5.1 Langue et typographie

- Français avec accents, y compris dans les titres, les commentaires LaTeX et les labels de figures. Guillemets français par `\og` et `\fg` (macros du préambule v1.5) ; `polyglossia` place les espaces insécables des signes doubles.
- Virgule décimale en mode mathématique : `0{,}05`, jamais `0.05`. Pourcentage : `5\,\%`. Points : « pt » pour un point de pourcentage, « pb » pour un point de base, toujours en toutes lettres à la première occurrence d'une section.
- Unités et fenêtres écrites après la valeur : « 0,02 par an », « 2 semaines de ventes », « ratio au PIB annuel nominal ».
- Les noms de blocs, de phases et de leviers sont ceux de `CONTEXT.md`, tels quels.
- Aucun nom de pays réel : les configurations sont des archétypes anonymisés (`docs/exigences.md` § 2.9).

### 5.2 Notations

- **Un symbole a un seul sens dans tout le document**, et un sens a un seul symbole. La v1.5 employait λ₀, λ₁, ϖ, ς et ω dans plusieurs sens : chaque réemploi est proscrit et se résout par un indice distinctif.
- Indices fixes : pays $c$, secteur productif $j$ (et $k$ pour un intrant), strate de ménages $h$, pas $t$. Un indice n'est jamais réutilisé pour autre chose.
- Convention temporelle : $x_t$ est la valeur **d'ouverture** du pas $t$ et $x_{t+1}$ celle de clôture, sauf mention explicite dans `\variables`. Une variable de flux est datée du pas où le flux s'exécute.
- **Taux** : toujours exprimés en base annuelle dans le document ; la conversion au pas est donnée par deux équations de `sec:cadre`, `eq:moteur-conversion-taux` (conversion linéaire x/n_a des taux d'intérêt, des flux et des vitesses) et `eq:moteur-conversion-croissance` (conversion géométrique (1 + x)^{1/n_a} des taux de croissance et d'inflation, M25, ADR 0008), chacune écrite une fois et jamais recalculée localement. Un bloc qui applique une conversion à un taux de son équation l'écrit sous la forme du cadre (x/n_a ; (1 + x)^{1/n_a} ou ln(1 + x)/n_a) et déclare la nature du taux dans `\variables` (« par an, taux de croissance » ou par an pour un taux de flux) ; aucune autre écriture n'est admise.
- Opérateurs du préambule : `\pos{x}` pour la partie positive, `\clip{x}{a}{b}` pour une borne, `\ind` pour l'indicatrice, `\E` pour l'espérance, `\sgn` pour le signe.
- Une variable **anticipée** porte l'exposant $e$ ($\pi^e_t$), une **cible** l'exposant $\ast$ ($\pi^\ast$), une valeur de **long terme ou stationnaire** une barre ($\bar q$). Ces trois marques ne se cumulent qu'avec explication.
- Le **volume** d'une grandeur nominale du cadre tenue en u.m. (IN, K, C, G, I) porte l'exposant `\mathrm{vol}`, dans le style des exposants `\mathrm{prim}` et `\mathrm{sec}` : $\mathit{IN}^{\mathrm{vol}}$, $K^{\mathrm{vol}}$, $C^{\mathrm{vol}}$, $G^{\mathrm{vol}}$, $I^{\mathrm{vol}}$, en unités de volume du bien (u.v.). C'est une variable du bloc qui la lit, jamais un poste des matrices (`sec:cadre`, encadré de portée). L'exposant se cumule avec la marque de cible ($\mathit{IN}^{\mathrm{vol}\ast}$). La convention « minuscule = volume » n'est pas employée : $c$, $k$ et $s$ sont des indices réservés, $g$ et $i$ des taux.

### 5.3 Table des symboles

Le glossaire de la notation (`sec:glossaire`, `tab:symboles`) est le **registre** des symboles : tout symbole employé dans une équation y figure, avec définition, unité, bloc, et label de l'équation qui le définit ; tout symbole qui y figure est employé. `docwriter` le parcourt à chaque passage (surface d'impact, entrée 9). Un symbole y entre dans le même commit que l'équation qui l'introduit.

### 5.4 Citer le code : `\code{…}`

- Un objet du code se cite par `\code{nom.qualifie}` : un module (`\code{nations.blocs.prix}`), une fonction ou une classe (`\code{nations.blocs.prix.cout_unitaire}`), un paramètre (`\code{nations.moteur.parametres.taux_marge}`), un script (`\code{outils/concordance_spec_moteur.py}`). Le nom est écrit exactement comme dans le code ; `\detokenize` évite d'échapper les tirets bas.
- Le script de concordance vérifie que chaque nom cité **existe** dans `src/` ou `outils/` (analyse statique, sans import), et que chaque troisième argument de `\tracabilite` désigne l'objet qui porte la balise du label correspondant.
- Un nom qui n'existe plus est un écart bloquant en CI : la citation se corrige dans le commit `docs:` minimal ; dans le journal des mesures, elle devient `\texttt{…}`, nom inchangé (§ 4.5).
- La prose n'emploie jamais un nom de code sans `\code{}` ; réciproquement, `\code{}` ne sert pas à la mise en valeur d'autre chose (mot anglais, terme du jeu).

## 6. Convention calendaire : tranchée (M22, complétée par M25)

La convention calendaire est **tranchée** par la décision M22 du mainteneur (30/09/2026), consignée dans l'ADR 0005 (`docs/adr/0005-calendrier-et-cadre-comptable.md`) sur la fiche comparative « temps et comptabilité » (`docs/blocs/temps_comptabilite.md`, § 8). Elle est écrite dans `sec:cadre` de la spécification, sous-section « Calendrier et règle de conversion », en section proposée (§ 4.1) jusqu'au jalon J2. Pour la rédaction du document :

- le **pas** est un mois simulé : n_a = 12 pas par an, n_m = 1 pas par tour ; tout pas est une **date de décision** ; le **tour** n est le pas n − 1 et s'affiche en (année, mois) ; les termes sont ceux de `CONTEXT.md` ;
- taux d'intérêt, flux annuels et vitesses d'ajustement s'écrivent **par an** et se convertissent au pas par la **règle linéaire** x/n_a, `eq:moteur-conversion-taux` (label posé au J2, avec sa balise) ; aucun coefficient « par semaine » ni « par mois » n'est écrit ailleurs, et une fenêtre « d'un an » vaut exactement n_a pas ;
- les **taux de croissance et d'inflation** (taux annuels d'évolution d'un niveau : productivité, population active, volumes, prix ; tendanciels, stationnaires, anticipés ou visés) s'écrivent par an et se convertissent **géométriquement**, (1 + x)^{1/n_a} par pas ou ln(1 + x)/n_a en logarithme (décision M25, lecture (b), citant M22 et M24 ; ADR 0008, partie I), `eq:moteur-conversion-croissance` (label posé au J2, avec sa balise) ; le glissement mesuré n'est jamais converti, et une variation par pas s'annualise géométriquement ;
- dans la matrice des flux, un intérêt ou un amortissement s'écrit taux annuel × encours d'ouverture / n_a (`$i_L L/n_a$`, `$\delta K/n_a$`) : c'est la règle de conversion appliquée, non une seconde conversion ; un tel produit reste un terme simple au sens du § 9 ;
- toute vitesse d'ajustement annuelle λ respecte λ ≤ n_a ; les trois grandeurs qui dépendent de n_a (fraction annuelle résorbée par une vitesse, rendement d'un encours dont l'intérêt est crédité dans l'instrument, ratio stationnaire mixte d'un taux de flux et d'une croissance) sont chiffrées dans `sec:cadre` ; un bloc dont un ratio stationnaire dépend de n_a le déclare et le chiffre dans sa section.

L'incohérence que ce paragraphe relevait avant la décision est levée : v1.5 § 3.4 « Temps », tick hebdomadaire, mois de 4 ticks et conversion par $(1+i)^{1/52}-1$, soit 48 ticks par an selon le calendrier contre 52 selon la conversion ; moteur v2.0, 13 dates de décision par an (`DECISION_WEEKS = 4`). Elle est consignée dans l'ADR 0005 (§ Contexte) et, avec les autres options écartées (pas hebdomadaire à 13 dates de 4 semaines, pas hebdomadaire à mois de 4 ou 5 semaines), dans `sec:ecartees`. Le budget de calcul, fixé par pays-semaine (M13), se lit 52/12 ms par pays-pas. Changer n_a, n_m ou une règle de conversion demande une décision M-m citant M22.

## 7. PDF versionné et compilation

- Le PDF `docs/specification/nations_et_marches.pdf` est **versionné**, et recommité **une seule fois par branche**, avec le dernier commit `docs:` qui touche le `.tex` (#314). Entre-temps, le PDF versionné retarde sur le texte ; la compilation reste vérifiée avant chaque commit et par la CI à chaque push. Si le `.tex` change encore après ce commit, le PDF est recommité avec cette dernière modification : à la sortie du brouillon, il est celui du `.tex`.
- La procédure de compilation est **portée par le script `outils/compiler_specification.sh`** (`bash outils/compiler_specification.sh [fichier.tex]`, défaut `docs/specification/nations_et_marches.tex`), exécuté par la skill `compiler-doc` (`.claude/skills/compiler-doc/SKILL.md`) sur le poste local et en session cloud, et par le job CI « Compilation de la spécification » (`.github/workflows/ci.yml`). Ni la skill ni la CI ne refont la procédure à la main (principe 7 des workflows). Le script :
  - enchaîne les passes XeLaTeX (`-interaction=nonstopmode -halt-on-error`), **trois au moins, cinq au plus**, jusqu'à disparition de toute demande de relance dans le journal, reconnue par le motif `Rerun to get|Rerun LaTeX` (« Rerun to get cross-references right » de LaTeX, « Table widths have changed. Rerun LaTeX. » de `longtable`) ; si la cinquième passe en demande encore une, un renvoi oscille et le script échoue ;
  - échoue sur toute ligne du journal commençant par `!` et sur toute occurrence de `undefined` (renvoi ou citation indéfini) ;
  - compte et liste les `Overfull` et `Underfull`, sans échouer ;
  - rend 0 si toutes les passes aboutissent (PDF produit) et que le journal final est propre, 1 sinon (et aussi si `xelatex` ou le `.tex` est introuvable) ; il affiche en tête la chaîne de composition (`xelatex --version`).
- Ce que la skill ajoute au script : la comparaison à l'état d'avant la modification (`Overfull` et `Underfull` **nouveaux**, listés dans le compte rendu et corrigés s'ils dépassent 10 pt sur les lignes modifiées ; nombre de pages et table des matières), la chaîne de composition nommée dans le compte rendu (MiKTeX sur le poste local, TeX Live en session cloud), puis la concordance `--strict` et le contrôle que le `.pdf` accompagne le dernier commit du `.tex` de la branche, et lui seul.
- `xelatex` est rendu disponible par le hook `SessionStart` `.claude/hooks/preparer_latex.sh` : MiKTeX ajouté au `PATH` sur le poste local ; en session cloud, rien n'est installé au démarrage, la skill lance `bash .claude/hooks/preparer_latex.sh --installer` (TeX Live par `apt`, paquets du § 3) au moment de compiler.
- Les fichiers auxiliaires (`.aux`, `.log`, `.out`, `.toc`) ne sont pas versionnés.

## 8. Manière de modifier

- Les modifications sont **ciblées** : on corrige le passage, pas le chapitre. Un diff lisible vaut mieux qu'une réécriture.
- Avant de modifier un passage, relever **ce qu'il affirme** et **ce qui y renvoie** (labels, tables de synthèse, glossaire, table de calibration, table de correspondance), puis parcourir la surface d'impact de la fiche `docwriter` entrée par entrée.
- `docwriter` intervient **une fois par branche, en fin de branche**, à partir des surfaces d'impact listées par `coder` dans ses commits (règle 9 de `CLAUDE.md`), avec un commit `docs:` par issue. Exceptions : commit préparatoire, document qui porte la décision et précède le code (jalon J1), écart de concordance en CI.
- Une question de fond (deux lectures possibles, équation douteuse) va à l'expert pilote du bloc, désigné par `docs/blocs/README.md` ; elle ne se tranche pas par la rédaction.
- Une modification qui change ce que le moteur calcule passe d'abord par le code et son visa (`CLAUDE.md`, « Changements de résultats ») ; la spécification suit, elle ne précède pas, sauf section proposée (§ 4.1).

## 9. Ce que vérifie le script de concordance

Contrat d'`outils/concordance_spec_moteur.py --strict` (issue #4) ; le script des matrices, qui le complète, est décrit à la fin de ce paragraphe. Le script relit le `.tex` et le code **sans rien importer** (analyse textuelle du `.tex` ; `tokenize` et `ast` pour le Python de `src/` et `outils/`). Sans `--strict`, il rend compte et sort avec le code 0 ; avec `--strict`, tout écart donne le code 1. Chaque écart est rapporté avec le numéro de la règle ci-dessous, l'emplacement `fichier:ligne` et un message.

**Corps et journal** (§ 4.5, #319). Les équations, la table de calibration, les matrices et les empreintes publiées sont attendues dans le **corps** : un label `eq:` ou `tab:calibration` placé dans le journal des mesures est un écart, une matrice que seul le journal porte aussi (`outils/verifier_matrices.py`). Un journal mal délimité est un écart de règle 0. La séparation de décembre 2026 a été prouvée sans perte par un outil temporaire, `separation_journal.py`, retiré depuis (dernier passage au commit `a979bb9`).

**Texte analysé (règle 0).** Avant l'analyse, le `.tex` est débarrassé de ce qui n'est pas composé ; les numéros de ligne sont conservés, mais pas les positions : un commentaire est supprimé jusqu'à la fin de sa ligne, un verbatim est remplacé par des blancs.
- Commentaires et verbatim sont retirés **en un seul parcours, de gauche à droite**, comme TeX lit le texte : le premier passage ouvert l'emporte. Sont retirés les environnements `verbatim`, `verbatim*`, `lstlisting` et `comment`, les `\verb|…|` et les commentaires (`%` non échappé, jusqu'à la fin de la ligne). Un `\begin{verbatim}` cité après un `%` n'ouvre donc rien ; `\%` et `\verb|%|` n'ouvrent pas de commentaire (`\\%` en ouvre un : la barre double est un saut de ligne). Un verbatim sans fin n'est pas retiré.
- Les blocs `\iffalse … \fi` sont ensuite effacés, conditions imbriquées comprises. Dans un bloc, seules comptent pour apparier le `\fi` les conditions primitives de TeX et d'ε-TeX (`\if`, `\ifnum`, `\ifx`, `\ifcase`, `\ifdefined`, `\ifcsname`…) et les noms déclarés plus haut par `\newif` hors d'un bloc, y compris sous la forme `\newif{\ifnom}`, ou copiés d'une condition par `\let` (ci-dessous) ; un `\newif` écrit dans un bloc ne déclare rien, et `\ifbool`, `\iftoggle`, `\ifdef`, `\ifstrequal` ou `\ifthenelse` ne sont pas des conditions.
- `\let\nom<cible>` (`=` admis), lu hors d'un bloc, donne à `\nom` la nature de sa cible, comme TeX : condition si la cible en est une (primitive, déclarée par `\newif` ou copiée), copie de `\iffalse` si la cible est `\iffalse` ou l'une de ses copies, ni l'une ni l'autre sinon, la nature antérieure de `\nom` étant alors perdue. Une copie de `\iffalse` ouvre un bloc comme `\iffalse` et, dans un bloc, compte comme toute condition. Le `\iffalse` cité par `\let` n'ouvre rien : `\let\ifbrouillon\iffalse X \fi Y` n'efface rien, et `\newif\ifb` puis `\let\ifb\iffalse` ne donne aucun écart.
- Le corps d'une définition lue hors d'un bloc n'est pas exécuté : un `\iffalse` qui s'y trouve n'ouvre pas de bloc, et un `\newif` n'y déclare rien. Sont reconnus `\newcommand`, `\renewcommand` et `\providecommand`, étoilées ou non, `\def` et `\gdef`, ainsi que les deux corps de `\newenvironment` et `\renewenvironment`, étoilées ou non. Dans un bloc, TeX compte les conditions sans lire les définitions : elles y sont comptées.
- Un `\else` au niveau du bloc, et non à celui d'une condition imbriquée, ferme le bloc : seul le texte de `\iffalse` à `\else` compris est effacé, et la branche `\else`, que TeX compose, est analysée (`\iffalse A \else B \fi C` garde B et C). Si la branche `\else` n'a pas de `\fi`, son `\iffalse` se lit exactement comme un `\iffalse` sans `\fi` (ci-dessous) : même écart, même texte rendu, la lecture reprenant juste après lui.
- Une commande (`\iffalse`, `\fi`, `\else`, `\let`, `\newif`, `\if…`) n'est reconnue que précédée d'un **nombre impair** de barres obliques inverses : `a\\iffalse` est un saut de ligne suivi du mot « iffalse », et n'ouvre pas de bloc.
- Un `\iffalse` sans `\fi` apparié n'efface rien lui-même : c'est un écart de **règle 0**, « texte analysé », et la lecture reprend juste après lui ; les blocs complets qui le suivent sont effacés (dans `\iffalse A \iffalse \label{eq:x} \fi B`, le label est effacé, A et B sont analysés). Le script des matrices, qui emploie la même préparation, le compte comme un écart de structure.

Un label ou un `\code{}` placé dans l'un de ces passages n'est donc pas vu ; un numéro en dur qui s'y trouve n'est pas relevé. Limites connues :
- `\or` au niveau d'un bloc `\iffalse` n'est pas traité : `\iffalse A \or B \fi C` est effacé jusqu'au `\fi`. La règle d'arrêt fixée avant l'essai (issue #32) n'a trouvé aucun cas valide pour TeX où `\or` produise un faux négatif ; le comportement de TeX sur ce texte n'a pas été mesuré par une compilation.
- Le corps de `\edef` et `\xdef` n'est pas reconnu : `\edef\x{\noexpand\iffalse} X \label{eq:x} \fi Y` efface X et le label, que TeX compose.
- `\newif\ifnom` déclare une condition mais ne la lit pas comme `\iffalse`, alors que TeX la crée fausse : dans `\newif\ifb \ifb \label{eq:x}\fi`, le label est analysé, alors que TeX le saute.
- Les copies par `\let` de `\fi` et de `\else` ne sont pas reconnues : `\let\sinon\else \iffalse A \sinon B \fi C` efface B, que TeX compose ; `\let\finbloc\fi \iffalse A \finbloc B` donne un écart « `\iffalse` non refermé » à tort et n'efface pas A.
- Une définition (`\def`…) sur un nom de condition ne lui retire pas sa nature : `\newif\ifb \def\ifb{x} \iffalse \ifb \fi A` donne un écart « `\iffalse` non refermé » à tort, et A, sauté par TeX, est analysé.
- La portée de groupe d'un `\let` n'est pas modélisée : la copie vaut jusqu'à la fin du texte, si bien que `{\let\ifc\ifnum} \iffalse \ifc \fi A` donne le même écart à tort.
- Une cible de `\let` qui n'est pas une commande (`\let\ifb=x`) est mal lue : la copie n'est pas faite, le nom garde sa nature antérieure et est lu lui-même comme une commande ; après `\let\ifc\iffalse`, `\let\ifc=x \ifc \label{eq:x}` donne deux écarts « `\iffalse` non refermé » à tort.
- Seules les commandes de définition listées plus haut sont reconnues : un `\iffalse` placé dans le corps de `\DeclareRobustCommand`, de `\NewDocumentCommand` ou d'une autre commande de `xparse`, ou cité par `\expandafter\let\csname …\endcsname\iffalse`, ouvre encore un bloc. `\DeclareRobustCommand{\brouillon}{\iffalse} X \label{eq:x} \fi Y` efface X et le label sans écart, de même avec `\NewDocumentCommand{\brouillon}{}{\iffalse}` et avec `\expandafter\let\csname ifbrouillon\endcsname\iffalse`.
- `\string\iffalse`, qui écrit le nom sans exécuter la commande, est lu comme un `\iffalse` : `\texttt{\string\iffalse} \label{eq:x} Y` donne un écart « `\iffalse` non refermé » à tort, et rien n'est effacé.
- Un `\fi` placé dans un verbatim à l'intérieur d'un bloc `\iffalse` n'est pas vu (le verbatim est retiré avant les blocs), si bien que le bloc se referme plus loin que dans TeX.

1. **Égalité et unicité.** L'ensemble des `\label{eq:…}` du `.tex` et l'ensemble des balises `# eq:…` de `src/` sont égaux, chaque élément apparaissant exactement une fois de chaque côté. Une balise est un commentaire Python qui vérifie `^#+\s*eq:` (§ 2.2) ; chaque commentaire de cette forme compte pour l'unicité ; une balise en fin de ligne de code est un écart (elle va seule sur la ligne qui précède l'instruction).
2. **Format.** Chaque label, du `.tex` comme du code, respecte l'expression régulière du § 2.1 et son radical de bloc est `noyau`, `moteur`, `observation` (§ 2.1, décision P44 (b) du 15/10/2026 ; admis depuis l'issue #115) ou un module de `src/nations/blocs/` (fichier `.py` ou paquet).
3. **Équations numérotées et encadrés.** Chaque équation numérotée porte un label ; les environnements contrôlés sont `equation`, `align`, `gather`, `multline`, `flalign`, `alignat` et `eqnarray`, sans étoile. `equation` et `multline` n'ont qu'un numéro, quel que soit le nombre de lignes : ils portent un label, aucun s'ils sont marqués `\nonumber` ou `\notag`. Dans `align`, `gather`, `flalign`, `alignat` et `eqnarray`, **un label par ligne numérotée**. Seuls les `\\` de niveau supérieur séparent les lignes : ceux d'un environnement imbriqué (`cases`, `aligned`, `matrix`, `pmatrix`, `array`…) ou d'un groupe `{…}` ne comptent pas ; une ligne vide (après un `\\` final) ne compte pas ; une ligne portant `\notag` ou `\nonumber` n'est pas numérotée. Le contrôle se fait **ligne par ligne**, sur les lignes de niveau supérieur ; pour `equation` et `multline`, l'environnement entier forme une seule ligne. Un label placé dans un environnement imbriqué (`aligned`, `cases`…) compte pour la ligne de niveau supérieur qui le contient. Trois écarts en découlent :
   - un `\label{eq:…}` sur une ligne marquée `\notag` ou `\nonumber` est un écart, un par label ;
   - un second label sur une même ligne numérotée est un **excès**, un écart par label en trop ;
   - une ligne numérotée sans label est un **manque** : un écart par environnement, rapporté à la ligne de son `\begin`, qui donne le nombre de lignes numérotées portant un label et le nombre de lignes numérotées.

   Un label déplacé d'une ligne numérotée vers une ligne `\notag` du même environnement est donc relevé deux fois (label mal placé, ligne sans label). Un `\label{eq:…}` placé hors de tout environnement contrôlé (dans le texte, ou dans une forme étoilée comme `equation*`) est aussi un écart. Chaque environnement `lecture` contient `\variables`, `\sens`, `\hyp`, `\limites` puis `\tracabilite`, une fois chacune et dans cet ordre.
4. **Traçabilité.** Le premier argument de `\tracabilite` est l'un des trois statuts (`dérivée`, `approchée`, `choix de conception`) ; le deuxième cite au moins une décision du mainteneur, sous l'une de deux formes : « décision Mn » (`décision` ou `Décision`, puis espaces ou `~`) ou « (Mn) » entre parenthèses ; la forme canonique `Mn` (`M16`, § 2.3) comme la graphie `M-16` sont acceptées. Chaque numéro ainsi cité doit figurer dans le tableau des décisions de `docs/feuille-de-route.md` (son § 4 ; le script lit les lignes de tableau qui commencent par `| Mn |`) ; une feuille de route absente est un écart. Une mention nue (« agrégat M2 ») n'est pas une décision. Une décision par mention : plusieurs décisions s'écrivent « décision M3, décision M16 » ou « (M3) … (M16) » ; le pluriel « décisions M3 et M16 » et la forme groupée « (M3, M16) » ne sont pas reconnus (aucune décision lue, donc écart), et dans « décision M3 et M16 » seul M3 est lu et vérifié (décision du mainteneur du 30/09/2026).
5. **Objets du code.** Chaque `\code{…}` désigne un objet existant de `src/` ou `outils/` (chemin de fichier ou de dossier sous ces racines, module, ou nom pointé résolu objet par objet : fonction, classe, affectation ou importation de niveau module, corps de classe) ; un `\code{…}` dont l'argument contient `#` n'est pas vérifié. Le troisième argument de `\tracabilite` s'écrit en **nom nu** (la macro l'enveloppe déjà dans `\code` : `\tracabilite{…}{…}{\code{x}}` est un écart) et désigne le module ou la fonction qui porte la balise du label de l'équation que l'encadré commente (la dernière équation numérotée qui le précède, sans autre encadré entre les deux).
6. **Numéros en dur.** Aucun numéro entre parenthèses `\(\d+\)` hors du mode mathématique : `$…$`, `$$…$$`, `\(…\)`, `\[…\]` et les environnements `equation`, `align`, `gather`, `multline`, `flalign`, `alignat`, `eqnarray` et leurs formes étoilées (`$f(2)$` n'est pas un numéro d'équation). Hors du mode mathématique, sont exemptés : une année de 1000 à 2099 (« Godley et Lavoie (2007) ») ; un exposant ou un indice, c'est-à-dire un numéro immédiatement précédé de `^`, `_`, `^{` ou `_{` (`^{(2)}`, `_(3)`), tout autre contexte étant relevé (`\textbf{(3)}` l'est) ; la citation exacte d'une équation archivée, « v1.5, éq. (n) » ou « v2.0, éq. (n) » dans la forme du § 1.3 (`éq.` ou `éqs.`, espace ou `~`, numéros supplémentaires par « , » ou « et »). Une énumération « (1), (2) » est relevée (employer `enumerate`) ; une mention d'archive hors de ce motif est relevée.
7. **Table de calibration et glossaire.** Tout paramètre de la table `tab:calibration` cité par `\code{}` est dans `src/nations/moteur/` (nom qui commence par `nations.moteur.`). Le contrôle du glossaire (tout symbole de `tab:symboles` employé dans au moins une équation, et réciproquement) **n'est pas mis en œuvre** tant que la table des symboles n'est pas balisée pour le permettre ; la sortie du script le signale à chaque exécution (« règle 7, glossaire : non vérifié »). Le baliser et étendre le script relève d'une issue.
8. **Encadré après l'équation.** Chaque équation numérotée qui porte un label `eq:` est suivie de son encadré `lecture`, avant l'équation numérotée suivante (§ 2.3).

La sortie donne aussi les décomptes (labels, balises, équations numérotées, encadrés, `\code`) : ce sont eux, et non la prose, qui portent les totaux (§ 4.4). Un contrôle mécanique récurrent qui n'est pas dans cette liste appelle une issue, pas un agent (principe 7 des workflows).

### Script des matrices

À côté de la concordance, `outils/verifier_matrices.py` (issue #19) vérifie les trois tables du cadre (`sec:cadre`) : `tab:matrice-bilans`, `tab:matrice-flux` et `tab:portes-monnaie`, toutes trois des `longtable`. Son contrat est la convention d'écriture des matrices fixée sur accord du mainteneur le 30/09/2026 (`docs/blocs/temps_comptabilite.md` § 9.7, commit `8fa2614`). Usage : `uv run python outils/verifier_matrices.py [--strict] [fichier.tex]` (défaut : la spécification). Sans `--strict`, il rend compte des écarts et sort avec le code 0 ; avec `--strict`, tout écart donne le code 1. Un fichier absent, illisible ou non UTF-8 n'est pas analysé : le script écrit une ligne `fichier : <chemin> : lecture impossible (…)` sur la sortie d'erreur, rien sur la sortie standard, et sort avec le code 1, avec ou sans `--strict`. Si aucune des trois tables n'est présente, il le dit (« aucune matrice trouvée ») et sort avec le code 0 ; si une partie seulement l'est, les tables absentes sont des écarts. Il relit le `.tex` sans rien importer du moteur, après le même retrait du texte non composé que la concordance, et donne pour chaque table ses décomptes (lignes, colonnes hors étiquette, termes). Lancé en `--strict` sur la spécification, il est une batterie à part entière (`CLAUDE.md`, « Commandes ») et une étape de la CI (« Matrices strictes », dans le travail « Concordance spécification-moteur ») ; la batterie `tests/unitaires` (`test_matrices.py`) le lance aussi en `--strict` sur la spécification.

**Écriture d'une cellule.**
- Une cellule de matrice est vide, `0`, ou une somme de **termes simples** signés, en une seule formule `$…$` : `$-D_H - B_H$`. Un terme simple est un encours, un flux, le produit d'un taux par l'encours d'un seul détenteur, ou la variation d'un encours ; le script ne décompose pas un produit (`i_L L/n_a`, `\delta K/n_a` sont des termes).
- Chaque terme porte son signe (`+`, `-` ou `−`), le premier compris ; un terme sans signe est un écart. Parenthèses, crochets, `=`, `\left`, `\right`, `\frac`, `\sum`, `\pm` et `\mp` sont refusés : une cellule ne factorise rien. Une commande interdite se reconnaît à son nom entier : `\leftarrow`, `\rightarrow` et `\pmb` sont admis. Un exposant ou un indice signé s'écrit entre accolades (`x^{-1}`).
- Un produit se lit comme un seul terme, dont le signe se porte en tête (`$-a\cdot b$`) : un signe placé après `\cdot` ou `\times` est refusé (« signe après l'opérateur de produit »), de même qu'un opérateur de produit en fin de cellule (« facteur manquant après l'opérateur de produit »).
- Aucun agrégat dans une cellule : $D$, $B$, $T$, $\Delta D$, $\Delta B$ et leurs intérêts s'écrivent développés par détenteur (`$-D_H - D_F$`) ; les agrégats se définissent dans le texte.
- Deux écritures d'un même terme sont confondues si elles ne diffèrent que par les espaces, les espaces fins (`\,`, `\;`, `\!`, `\:`, `~`), les accolades vides ou d'un seul symbole (`B_{H}` = `B_H`) ou les commandes `\mathit`, `\mathrm`, `\text`, `\textrm`, `\textit` ; toute autre différence les distingue, y compris l'ordre des indices et exposants (`B_H^{\mathrm{prim}}` ≠ `B^{\mathrm{prim}}_H`). Un nom de commande reste séparé de la lettre qui le suit, comme TeX le lit : `\le q` ≠ `\leq`, `a\cdot b` ≠ `a\cdotb` (commande inconnue pour TeX), et `\Delta{}D` = `\Delta\,D` = `\Delta D` ≠ `\DeltaD`.

**Structure des tables.**
- Les zones d'une `longtable` sont délimitées par `\endfirsthead`, `\endhead`, `\endfoot` et `\endlastfoot` : les zones fermées par `\endfirsthead` ou `\endhead` sont des têtes, la première d'entre elles est la **première tête**, les suivantes sont des **têtes répétées** ; la zone qui suit le dernier marqueur est le corps ; les pieds sont ignorés. Partout, les filets et les **lignes de légende** sont ignorés ; une ligne de légende porte un `\caption` (avec `*` et `[…]` optionnels) et des `\label`, rien d'autre : une ligne de données qui contient aussi `\caption` est lue comme les autres ; un filet est effacé avec ses seuls arguments : `[…]` optionnel pour `\toprule`, `\midrule`, `\bottomrule`, `\addlinespace`, `\pagebreak` et `\nopagebreak`, `[…](…){…}` pour `\cmidrule`, aucun pour `\hline` et `\newpage` ; un groupe `{…}` ou `(…)` qui suit un autre filet est gardé, comme début de la ligne suivante. Une **note** est une ligne d'une seule cellule qui commence par `\multicolumn` (« Suite de la page précédente ») : c'est la seule ligne ignorée dans les têtes et le corps.
  - Première tête : sa première ligne à plusieurs cellules est l'en-tête. Avant l'en-tête, toute ligne autre qu'une note est un écart de structure (« ligne d'une cellule hors note `\multicolumn` avant l'en-tête »), que la table porte ou non un marqueur de tête. Après l'en-tête, toute ligne autre qu'une note est un écart de structure, qu'elle ait plusieurs cellules (« ligne à cellules ») ou une seule (« ligne d'une cellule hors note `\multicolumn` »).
  - Têtes répétées : chacune porte au moins une ligne à plusieurs cellules (sinon écart « tête répétée sans ligne d'en-tête ») ; toute ligne autre qu'une note, d'une cellule comme de plusieurs, est comparée au premier en-tête cellule à cellule, au texte simple près (casse et accents ignorés), et toute différence est un écart (« en-tête répété différent du premier en-tête »).
  - Limite connue : l'argument optionnel `[…]` de `\caption` se ferme sur le premier `]`, sans équilibrer les accolades ; une légende `\caption[a{]}b]{…}`, valide pour LaTeX, n'est pas reconnue comme légende et donne un écart à tort (faux positif, jamais faux négatif). La spécification n'en contient pas.
- La première colonne porte l'étiquette de la ligne ; son premier mot est l'identifiant (`11a`, `19a-ménages`), identique dans `tab:matrice-flux` et `tab:portes-monnaie`.
- `tab:matrice-bilans` : une colonne par secteur, puis une colonne « Réel » (actifs réels : −K et −IN sur leurs lignes, +K + IN sur la ligne de valeur nette) ; valeur nette développée secteur par secteur.
- `tab:matrice-flux` : colonnes reconnues à leur en-tête (« Ménages », « Entr. … » pour les deux sous-colonnes des entreprises, « Banque », « Banque centrale » ou « BC », « État ») ; une seule signature (ΔM, ΔH) par ligne, les lignes à parts de signatures différentes étant scindées (11a/b/c, 19a-ménages/banque/BC, 19b-ménages/banque).
- Aucune colonne Σ dans les deux matrices.
- `tab:portes-monnaie`, table non sommée : colonnes « Montant », « ΔM », « ΔH » ; le montant est la somme des termes positifs de la ligne de même identifiant de `tab:matrice-flux`, toujours écrit ; un signe vaut `+`, `-`, `−` ou `0`, et `poste` sur les lignes 17 et 20 (postes de règlement), exigé là et refusé ailleurs.
- En tête de chaque table (légende) : unité, fenêtre et convention de signe. Ce point **n'est pas vérifié** par le script : il relève de la relecture.

**Ce que le script vérifie**, terme à terme et sans valeur numérique :
- (a) chaque ligne des deux matrices est nulle : chaque terme y apparaît exactement une fois en `+` et une fois en `−` ;
- (b) chaque colonne de `tab:matrice-bilans` est nulle au même sens, ligne de valeur nette et colonne « Réel » comprises ;
- (c) chaque colonne de secteur de `tab:matrice-flux` contient une fois son poste de règlement : ΔD_H (ménages), ΔD_F (entreprises, sous-colonnes réunies), ΔRes (banque et banque centrale), ΔM^G (État) ; ΔRes tiré de la colonne de la banque (ΔD_H et ΔD_F substitués) et ΔRes tiré de la colonne de la banque centrale (ΔM^G substitué) coïncident, égalité qui découle des lignes nulles ;
- (d) ΔM recomposé depuis `tab:portes-monnaie` (somme des montants par leur signe, lignes « poste » exclues) égale ΔD_H + ΔD_F, et ΔH recomposé égale ΔRes ; les deux tables ont les mêmes identifiants de ligne.

(c) et (d) ne sont pas vérifiés quand des cellules de `tab:matrice-flux` sont mal formées ou que ses lignes ne sont pas nulles : la sortie le signale (« non vérifié »), pour ne pas démultiplier un même défaut.

## Historique des conventions

| Date | Modification | Motif |
|---|---|---|
| 2026-09-29 | Création (issue #6, branche `claude/fondations`) | Jalon J0 ; préparation de la spécification du socle (J1) |
| 2026-09-29 | § 3 : liste des paquets TeX Live alignée sur `ci.yml` et le hook ; § 7 : procédure portée par `outils/compiler_specification.sh` ; § 2.2, § 1.3 et § 9 : contrat du script de concordance tel qu'implémenté (balise `^#+\s*eq:`, environnements multilignes, exemptions de la règle 6, règle 8, texte analysé, glossaire non vérifié) ; § 2.3 : forme canonique `Mn` des décisions (issue #4, branche `claude/fondations`) | Surface d'impact documentaire de l'issue #4 ; ADR 0003 et 0004, § Conséquences |
| 2026-09-30 | § 7 : motif de relance `Rerun to get\|Rerun LaTeX` (message de `longtable` compris) ; § 9 : règle 3 (`multline` à un numéro, `\nonumber` et `\notag`, seul le manque de label relevé), règle 4 (« décision Mn » ou « (Mn) », une décision par mention, numéro vérifié dans la feuille de route), règle 5 (nom nu dans `\tracabilite`), règle 6 (mode mathématique exempté, exposant et indice limités à `^`, `_`, `^{`, `_{`) (issue #4, branche `claude/fondations`) | Contrat aligné sur les corrections du script (eda7278, 4651b5f, 878fc6f) ; décision du mainteneur du 30/09/2026 sur les décisions multiples |
| 2026-09-30 | § 6 : convention calendaire tranchée (pas mensuel, n_a = 12, n_m = 1, règle de conversion linéaire unique, écriture des intérêts et de l'amortissement dans la matrice des flux, λ ≤ n_a) (issue #17, branche `claude/j1-temps-comptabilite`) | Décision M22 du mainteneur ; ADR 0005 |
| 2026-09-30 | § 9 : script des matrices `outils/verifier_matrices.py` cité à côté de la concordance, avec son usage, l'écriture d'une cellule, la structure des tables et ce qu'il vérifie (issue #19, branche `claude/j1-temps-comptabilite`) | Convention d'écriture des matrices fixée sur accord du mainteneur le 30/09/2026 (fiche « temps et comptabilité » § 9.7, commit `8fa2614`) ; décision M22 |
| 2026-10-02 | § 9, « Texte analysé » : numéros de ligne conservés, non les positions ; commentaires et verbatim retirés en un seul parcours de gauche à droite ; conditions comptées dans un bloc `\iffalse` (primitives de TeX et d'ε-TeX, noms déclarés par `\newif` hors bloc, forme `\newif{\ifnom}` comprise) ; commande reconnue après un nombre impair de barres obliques inverses ; `\iffalse` non refermé : écart de règle 0, écart de structure du script des matrices ; limites déclarées (`\else` et `\or`, `\fi` dans un verbatim) (issue #8, branche `claude/technique-archive-concordance`) | Contrat aligné sur les corrections du script (9722960, 22e6739) |
| 2026-10-02 | § 9, règle 3 : contrôle ligne par ligne des lignes de niveau supérieur (`equation` et `multline` : l'environnement entier forme une ligne) ; label sur une ligne `\notag` ou `\nonumber` : écart ; second label sur une même ligne numérotée : excès ; ligne numérotée sans label : manque ; label d'un environnement imbriqué rattaché à la ligne de niveau supérieur ; retrait de « pas leur excès » et de la mention « n'est pas relevé aujourd'hui » (issue #12, branche `claude/technique-archive-concordance`) | Contrat aligné sur les corrections du script (ba666e1, 22e6739) |
| 2026-10-02 | § 5.2 : indice des pays $c$ (au lieu de $i$, réservé aux taux nominaux $i_X$), secteur productif $j$ ; § 9 : exemple d'ordre des exposants écrit avec l'exposant du marché primaire $^{\mathrm{prim}}$ (au lieu de l'exposant d'une lettre, p) (issue #23, branche `claude/j1-cadre-production`) | Décision du mainteneur du 02/10/2026 sur la notation (issue #23) : taux nominaux en $i$, pays $c$, exposants $^{\mathrm{prim}}$ et $^{\mathrm{sec}}$ des marchés primaire et secondaire |
| 2026-10-02 | § 5.2 : exposant `\mathrm{vol}` pour le volume d'une grandeur nominale du cadre (IN, K, C, G, I), variable du bloc qui la lit, cumulable avec la marque de cible ; convention « minuscule = volume » écartée (issue #34, jalon 4, branche `claude/j1-cadre-production`) | Décision M24 du mainteneur ; fiche « production et stocks » § 3.N-7 et § 9.8, point 2 (convention partagée par les fiches suivantes) |
| 2026-10-03 | § 2.3 (rubrique `\limites`) et § 2.4 : deux types de bornes, la borne à seuil libre (paramètre déclaré) et la contrainte de conservation ou de technique (sans paramètre, déclarée dans les `\limites` avec son activité à l'état stationnaire, et couverte par un test, déclaré dans la fiche comparative au jalon J1, cité par la spécification dès qu'il existe dans `tests/`) ; « préférer un mécanisme à une borne » et « toute borne est déclarée » maintenus (issue #38, branche `claude/j1-economie-reelle`) | Décision du mainteneur du 03/10/2026, lecture (ii) de l'issue #38 ; `docs/exigences.md` § 2.7 amendé en conséquence |
| 2026-10-03 | § 5.2 (« Taux ») : deux conversions, `eq:moteur-conversion-taux` (linéaire : intérêts, flux, vitesses) et `eq:moteur-conversion-croissance` (géométrique : croissance et inflation), écriture admise dans un bloc ; § 6 : règle linéaire limitée aux taux d'intérêt, flux et vitesses, conversion géométrique ajoutée, trois grandeurs dépendant de n_a, « une règle de conversion » dans la phrase finale (issue #39, branche `claude/j1-economie-reelle`) | Décision M25, lecture (b), citant M22 et M24 ; ADR 0008, partie I, § Conséquences |
| 2026-10-03 | § 2.4 : borne à seuil libre dont le seuil est une base, portée dans la table de calibration sans valeur numérique, sans paramètre fictif (issue #41, branche `claude/j1-economie-reelle`) | Décision du mainteneur du 03/10/2026 sur les conséquences de M27 (fiche « ménages » § 9.10 ; lecture (i) du § 9.2 de la fiche) |
| 2026-10-04 | § 9, script des matrices, « Structure des tables » : têtes de `longtable` contrôlées comme le corps, seule une note (ligne d'une cellule commençant par `\multicolumn`) étant ignorée ; dans la première tête, toute autre ligne après l'en-tête est un écart ; dans une tête répétée, toute autre ligne est comparée au premier en-tête, et chaque tête répétée porte une ligne d'en-tête ; limite déclarée (ligne d'une cellule avant l'en-tête de la première tête, non relevée) (issue #21, branche `claude/technique-matrices-ci`) | Contrat aligné sur la correction du script (46c2532, tests 351c89e) |
| 2026-10-04 | § 9, script des matrices : fichier absent, illisible ou non UTF-8 (message `fichier : <chemin> : lecture impossible (…)` sur la sortie d'erreur, code 1 avec ou sans `--strict`) ; commandes interdites comparées par leur nom entier (`\leftarrow`, `\rightarrow`, `\pmb` admis) ; signe après `\cdot` ou `\times` et opérateur de produit en fin de cellule refusés ; limite déclarée de la normalisation (commande fondue avec la lettre qui suit) ; filets effacés avec leurs seuls arguments (issue #27, branche `claude/technique-matrices-ci`) | Contrat aligné sur la correction du script (dadcc26, tests b118601) |
| 2026-10-04 | § 9, « Texte analysé (règle 0) » : `\else` au niveau du bloc le ferme (branche `\else` analysée ; sans `\fi`, lue comme un `\iffalse` sans `\fi`, écart « `\iffalse` non refermé ») ; `\let\nom<cible>` donne à `\nom` la nature de la cible, le `\iffalse` cité n'ouvrant rien ; corps des définitions (`\newcommand`, `\renewcommand`, `\providecommand`, `\def`, `\gdef`, `\newenvironment`, `\renewenvironment`) non exécutés ; limites levées retirées (`\iffalse` cité par `\let` ou dans une définition, `\else` non traité) ; limites déclarées (`\or`, `\edef` et `\xdef`, `\newif` non lu comme `\iffalse`, copies par `\let` de `\fi` et `\else`, définition sur une condition, portée de groupe des `\let`, cible de `\let` qui n'est pas une commande, commandes de définition non listées (`\DeclareRobustCommand`, `xparse`, `\expandafter\let\csname …\endcsname`), `\string\iffalse` lu comme `\iffalse`) (issue #32, branche `claude/technique-matrices-ci`) | Contrat aligné sur la correction du script (99256f6, tests 656e244) ; deux dernières limites déclarées après la revue finale, comme dans les docstrings (9493870) ; branche `\else` sans `\fi` lue exactement comme un `\iffalse` sans `\fi`, dont les blocs complets suivants restent effacés (4a1cd6f, tests da76aad) |
| 2026-10-04 | § 9, script des matrices : lancé en `--strict` sur la spécification comme batterie à part entière (`CLAUDE.md`, « Commandes ») et comme étape « Matrices strictes » de la CI, en plus de `tests/unitaires` (issue #28, branche `claude/technique-matrices-ci`) | Quatrième batterie et étape bloquante de la CI (d1dfcb5, 8975e14, 1636466) |
| 2026-10-05 | § 9, script des matrices : « Écriture d'une cellule », limite connue de fusion d'une commande avec la lettre qui la suit retirée (un nom de commande reste séparé de la lettre suivante : `\le q` ≠ `\leq`), accolades vides confondues avec leur absence (`\Delta{}D` = `\Delta D`) ; « Structure des tables », seule une ligne de légende (un `\caption`, `*` et `[…]` optionnels, et des `\label`) est ignorée, une ligne de données qui contient `\caption` étant lue ; ligne autre qu'une note avant l'en-tête de la première tête devenue un écart de structure (limite connue retirée) ; limite déclarée (`]` entre accolades dans l'argument optionnel de `\caption`) (issue #74, branche `claude/j1-cloture`) | Contrat aligné sur la correction du script (cede975, tests 2950f51) ; limite déclarée comme dans la docstring de `_est_legende`, sous la délégation technique P25 |
| 2026-10-05 | § 3 : macro `\barre` (et sa boîte `\boitebarre`) ajoutée au bloc des compléments v3, sans paquet nouveau ; § 4.3 : une valeur publiée remplacée par une remesure reste visible, barrée, avec sa provenance et l'explication de l'écart (issues #83 et #84, branche `claude/j1-cloture`) | Republication des chiffres de l'état stationnaire par `outils/etat_stationnaire.py` ; règle fixée le 05/10/2026 pour #80 et #84 (anciennes valeurs barrées, avec provenance) |
| 2026-10-15 | § 2.1 : radical `observation` pour les grandeurs de la couche d'observation (premier label `eq:observation-ratio-pib-annuel`) ; § 9, règle 2 : radical non encore admis par le script, à admettre avant le premier label (branche `claude/j3-maquette-criteres`, rang 6) | Décision P44 (b) du mainteneur du 15/10/2026 ; ADR 0008, annotation du 15/10/2026 |
| 2026-11-26 | § 2.1 et § 9, règle 2 : radical `observation` admis par le script de concordance (liste `RADICAUX_TRANSVERSES`) ; mentions « pas encore admis » retirées ; premier label `eq:observation-ratio-pib-annuel` entré avec sa balise (issues #115 et #176, branche `claude/j3-e1-etat-initial`) | Contrat aligné sur la correction du script (02e8657, tests 28c2c64) ; label posé par 9cf44f6 |
| 2026-12-24 | § 7 : PDF recommité une seule fois par branche, avec le dernier commit du `.tex` (issue #314, branche `claude/revue-version-1`) | Décision du mainteneur du 24/12/2026, première séance de la revue de version 1 (CV-40) ; ADR 0004, point 2 |
| 2026-12-28 | § 4.5 (nouveau) : corps réduit à l'état en vigueur, journal des mesures en annexe C ; § 1.1, § 3, § 4.2, § 4.3, § 4.4 et § 5.4 alignés : une valeur remplacée ne reste plus barrée dans le corps, « Ce qui change » passe en tête du journal (issue #319, branche `claude/documentation-registre-des-regles`) | Décision M50 du mainteneur (24/12/2026), constat CV-6 de la revue de version 1 ; ADR 0004, note du 25/12/2026 |
| 2026-12-31 | § 2.4 : limite de saisie d'un levier, distincte d'une borne, au catalogue et non à la table de calibration (issue #135, branche `claude/premiere-tranche`) | ADR 0022, point 19 ; avis de `monnaie`, expert pilote du bloc 8 |
| 2026-12-31 | § 2.1 : les grandeurs affichées par la restitution sont définies par un tableau, sans label `eq:observation-…` ni balise (issue #242, branche `claude/premiere-tranche`) | Décision P743 du mainteneur du 31/12/2026 |

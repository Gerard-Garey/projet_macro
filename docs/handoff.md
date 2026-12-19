# Handoff — claude/j3-f2c-trajectoires-republiees (19 décembre 2026, cours de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `0a36aef`, égale à `origin/claude/j3-f2c-trajectoires-republiees`, arbre propre ; aucun agent ni aucune commande en arrière-plan.
>
> Batteries de `CLAUDE.md`, « Commandes », sur le contenu de `0a36aef` :
> - unitaires : 2 650 passed, 2 skipped, 2 xfailed (`coder` puis `audit`, revue de la reprise du rang 2 bis) ;
> - invariants : 1 059 passed, 3 skipped, 5 xfailed (`coder`, rang 2 bis ; aucun fichier de `tests/invariants` ni de `src/` touché depuis) ;
> - concordance et matrices : « Aucun écart ».
>
> CI de `0a36aef` : quatre contrôles verts ; « Tests » en 10 min 17 s (19:09:02 → 19:19:19 UTC).
>
> Fable : 1 sur 3 (lecture de ρ_b, demandée par le mainteneur).

## 1. Suite prévue

Les rangs 0 à 6 bis sont faits ; reste le rang 7, puis les rangs 7 bis, 8 et 9 (`docs/feuille-de-route.md` § 1).

1. **Rang 7 : `docwriter`**, un seul passage (règle 9), un commit `docs:` par issue, dans l'ordre #88, #111, #267, #214, chacun suivi du commit `tests:` qui retire les marques qu'il fait passer (exception P242 pour les valeurs publiées). Les textes à verser sont tous sur la PR #268 (rubrique 4). Y ajouter :
   - la commande des deux outils nouveaux et celle de `outils/mesures_longues.py` au `README.md` ;
   - κ d'une enveloppe infinie (P569) ;
   - le libellé du critère (v), « deux exécutions à empreinte normalisée identique » ;
   - la restriction de P563 aux racines de C51 ;
   - le libellé D-a, qui distingue S-12 (r̂\* figé) de S-17 (BC2 dans la boucle) ;
   - la ligne 4 de I1 en échec attendu, avec #272.

   Puis validation du diff de la spécification par `macro` et `monnaie` ; `monnaie` valide les textes de ρ_b (§ 1.3 des textes du rang 5) et de la fiche 8.
2. **Rang 7 bis** : annotations datées des fiches 3, 6, 8 et 9. La fiche 6 n'était pas au plan : la ligne 19 (i) y est annotée « versée à #267 ». L'annotation F9-09 de `jeu` est à faire viser par `macro`.
3. **Rang 8** : revue finale complète (règle 10, `audit` et `/code-review`).
4. **Rang 9** : consignation par `architect`, qui comprend :
   - les décisions de la rubrique 3, P571 et suivantes ;
   - la ligne de la feuille de route sur Fable 1 sur 3 ;
   - les issues nées dans la branche : #269 à #274.

   Puis handoff de fin, `controle_handoff.sh`, sortie du brouillon.

Première action : relire la rubrique 3, puis lancer `docwriter` sur les textes de la rubrique 4.

## 2. En cours, et pourquoi

Rien n'est engagé sans commit. Points qui ne sont écrits nulle part ailleurs :
- **Bloc-notes perdu avec le conteneur.** Tous les textes utiles ont été déposés sur la PR #268 (rubrique 4). Les scripts de diagnostic des agents (`macro_r2bis/`, `aud267/`, `monnaie_r4/attrib*.py`, `arch_rho_b/faisabilite.py`) n'existent plus : ce sont des mesures déjà publiées, à ne pas recopier.
- **Résultats nouveaux à porter par `docwriter`, sans décision en suspens :**
  - « +96 pb » → +70,87 pb, cause non établie ;
  - G₀ = −0,320175 ;
  - ligne 4 non tenue, à 111,53 tours ;
  - ρ_b(C) = 0,99702446 à π̄ = 2 % ;
  - E-7b → −2,17e−3 ;
  - mémoire de r̂\* → 2,03 % ;
  - F9-15 → +0,3535.
- **Premier essai de la ligne 4.** Il est consigné « arrêt (continuum) » dans la docstring de l'outil. Sa cause : défaut de composition du cahier, μ̃ figé, corrigé par P-4a.
- **Hypothèse H2 de l'extrapolation d'horizon de #88**, réfutée à ζ = 4 × 1,05. Aucun verdict n'en dépend ; le « non concluant (horizon) » de T^cou/PIB y est publié hors verdict.

## 3. En attente du mainteneur

**Décisions de séance du 19/12/2026, non consignées dans `docs/feuille-de-route.md`.** Texte exact sur la PR #268 ; `architect` les numérote P571 et suivantes :

| Commentaire | Objet |
|---|---|
| 7870695194 | critères des rangs 1a à 1d approuvés ; G₀ jugé sur 9 points ; seuil à 100 × l'erreur |
| 7872182526 | ρ_b : « tout le bloc 8 », après Fable |
| — (corps de commit `b791077`) | seconde reprise du rang 2 autorisée pour r1 seule ; critère (v) lu comme « empreinte normalisée identique » |
| 7872841865 | P-4a et P-4b ; C1 au rang 3 ; contre-épreuve de C ; corrections m1 à m4 |
| 7874042088 | visas des rangs 3, 4 et 5 ; restriction de P563 ; provenance à quatre conditions ; F9-15 en R ; ligne 4 option A ; issues #272, #273, #274 |

**Restent à trancher** (avis de `jeu`, commentaire 7874087709) :
- lecture des critères 17 (h) (iii) (fiche 9) et 19 (e) (iii) (fiche 8) pour une décision permanente : l'« écart résiduel au tour 60 » est-il la distance au palier ? C'est une précision prospective ;
- l'ajout proposé à #273 (points 4 à 7 : attribution de l'état lent sous taux tenu, r̂\* étant figé ; part du palier ; score au J7), ou une issue distincte ;
- la formulation de l'infobulle de la mémoire de r̂\* (`jeu`, commentaire 7873171446), à confirmer par `monnaie`.

## 4. Renvois

**PR #268**, corps et lignes d'escalade. Commentaires, par rang :

| Rang | Commentaires |
|---|---|
| 1a (#88) | 7870168894 |
| 1b (#111) | 7870196939 |
| 1c (#267, `macro`) | 7870170967 |
| 1c et 1d (`monnaie`, #214 et ρ_b) | 7870169068 |
| Fable sur ρ_b | 7870808245 |
| Avis de `monnaie` sur ρ_b | 7872798629 |
| P-4a | 7872834693 |
| Rang 3 | 7872947204 |
| Rang 4 | 7873129687 (tableau et textes de `monnaie`), 7873219621 (confirmation de `macro`, fiche 9) |
| Avis de `jeu` | 7873171446 (S-17), 7874087709 (F9-09) |
| Rang 5 | 7873213851 |
| Rang 6 bis | 7874057666 |
| **Textes du rang 7** | 7874090373 (#88), 7874090580 (#267) ; ceux de #111 dans 7873129687 et 7873219621 ; ceux de #214 dans 7870169068 |

**Commits de la branche** : `git log --oneline 1b771c6..0a36aef`.
- Rang 0 : `5fad270`, `499d19e`.
- Rang 2, outil des trajectoires : `7080474`, `00af888`, `b791077`, `289d33a` ; empreinte normalisée `bbcb8535…`.
- Rang 2 bis, outil des mesures de linéarisation : `1b2b7c4`, `0a36aef` ; empreinte normalisée `d024a746…`.

**Issues créées dans la branche** : #269 (J4 de #88), #270 et #271 (J3-g2a), #272 (ligne 4, échec attendu), #273 (J4, mémoire de r̂\*), #274 (réserves r1 à r3 et m6 des outils). Commentaires postés : #54, #111, #223 (7874038051).

**Feuille de route** : § 1 (fiche de la ligne 16 bis), § 4 (P563 à P570).

## 5. Skills, agents et workflows suggérés

- **`docwriter`**, rang 7, sur les textes de la rubrique 4. Puis `macro` et `monnaie` pour valider le diff, `jeu` pour les récits rouverts (S-17, F9-09).
- **`compiler-doc`** après chaque modification du `.tex`.
- **`audit` et `/code-review`**, rang 8.
- **`architect`**, rang 9 : consignation de la rubrique 3.

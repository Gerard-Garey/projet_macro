---
bloc: Titres publics et taux directeur négatifs (fiche transverse : blocs 7, 8 et 9, noyau)
module: src/nations/blocs/finances_publiques.py ; src/nations/noyau/ ; src/nations/scenarios/stationnaire.py ; messages : src/nations/leviers/, observation/, interface/
expert pilote: monnaie
experts consultés: macro (dette publique, bouclage, état stationnaire) ; jeu
statut: implémentée (01/01/2027) ; critères du § 2 fermés (P751), verdicts au § 9.1 ; mécanisme codé (91c70ed, visa V1, P752) ; résolveur sans dette codé (71f71dd, visa V2, P754) ; spécifiée, validée par monnaie et macro ; J3 se juge en branche 7 ; CT-9 non tenu avec le rappel de dette (#338), CT-9′ ajouté (P763)
décision: M57 et M58 (31/12/2026) ; P747 à P751 ; P752 (visa V1, 01/01/2027) ; P754 (visa V2, 01/01/2027, 71f71dd) ; P763 (CT-9 et CT-9′, 01/01/2027)
issue: #148, #223, #248
---

# Fiche comparative — Titres et taux négatifs

*Rédigée par `monnaie` (expert pilote) le 31/12/2026, après les avis de `macro` et de `jeu`. Sauf source citée, les chiffres sont des résultats du modèle, non des faits.*

**Repères de lecture**
- **[D]** : reproductible par une commande du dépôt, citée.
- **[S]** : **sonde hors dépôt, sans verdict**, sur le moteur actuel (`src/` inchangé depuis `dbda59b`). À remesurer par un outil versionné avant de fonder une règle (P566).
- **[M]** : calcul à la main. **[H]** : hypothèse.
- E : effort budgétaire permanent, en points de PIB ; E < 0 est une rigueur. Tour n = pas n − 1. Sauf mention, π\* = 2 %.
- B : dette brute, titres de l'État. M^G : compte du Trésor. M^{G\*} : encaisse visée (E8). D_c = B − M^G − E^CB : dette consolidée.

## 1. Question posée

### 1.1 En clair

Quand l'État dégage longtemps un excédent, il rembourse sa dette. Rien ne l'arrête à zéro : le moteur continue avec des titres **négatifs**. La même rigueur fait baisser le taux directeur, qui passe lui aussi **sous zéro**, loin et longtemps. Trois questions en découlent :
1. **#148** : que devient l'excédent une fois la dette remboursée ? Faut-il refuser au chargement les positions négatives ?
2. **#223** : faut-il un plancher au taux directeur ?
3. **#248** : un test exige une égalité exacte de l'encaisse visée, fausse quand le taux est négatif. Qu'en faire ?

Elles doivent être tranchées avant Dette-2 (#338) et avant tout second levier (P689 ; M54, condition 3).

### 1.2 Ce que fait le moteur aujourd'hui

**Titres [S].** Les mesures des issues datent d'avant l'épargne sensible au taux (#340). Le passage sous zéro vient désormais plus tôt.

| Choc permanent | B < 0 : publié | B < 0 : aujourd'hui | Taux le plus bas | Sortie de la plage \|Δϱ_L\| ≤ 10 points (P712) |
|---|---|---|---|---|
| Barème +10 points | après 87 mois | tour 75 | −33,4 % | tour 65 |
| Barème +5 points | après 186 mois | tour 153 | −14,9 % | tour 149 |
| Dépense −20 %, π\* = 0 | tour 91 | **tour 81** | −18,2 % | tour **134** |
| Dépense ÷ 2, π\* = 0 ; 2 % | tours 37 ; 72 | tours 32 ; 59 | −76 % | — |

- Aucun arrêt ne vient des titres. Les deux derniers cas s'arrêtent vers le pas 330, faute de dépôts des ménages.
- **Pour l'impôt, le joueur sort d'abord de la plage d'usage ; pour la dépense à cible nulle, la dette s'éteint 53 tours plus tôt.** C'est ce second cas qui décide.
- À π\* = 2 % et sur 120 tours, une rigueur seule n'éteint pas la dette dans la plage : il faudrait E = −5,4, et la plage s'arrête vers −4,7 (dépense) et −5,1 (barème). À π\* = 0, E = −2,95 suffit.

**Trois voies mènent à des titres négatifs [S]** : un rachat supérieur à l'encours ; un rachat après une adjudication ratée ; une part θ_CB qui varie sous rachat. **La deuxième est atteinte sur le moteur complet** à θ_CB = 0,5 : la banque passe sous zéro au tour 84, alors que la dette totale vaut encore +1,3 % du PIB.

**Chargement [S].** À −1, K, IN, Res et M^G sont refusés ; L, L^CB, B_H, B_Bk et B_CB sont acceptés.

**Taux.** Dépense ÷ 2 pendant 12 tours, 720 pas [D : `uv run pytest -q -s tests/invariants/test_bornes_sous_chocs.py -k 219_taux_directeur`] :

| π\* | Pas à taux négatif : 25/12 → aujourd'hui | Taux minimal : 25/12 → aujourd'hui |
|---|---|---|
| 0 | 226 → 162 | −9,43 → −7,59 % |
| 2 % | 19 → 14 | −7,67 → −5,78 % |
| 10 % | 2 → 0 | −0,285 → +1,71 % |

Rigueur permanente la plus forte (dépense ; barème) :

| Condition tenue | π\* = 0 | π\* = 2 % |
|---|---|---|
| i_CB ≥ 0 sur 120 tours [S] | −0,49 ; −0,54 | −1,43 ; −1,57 |
| i_CB ≥ 0 sur 720 tours [S] | −0,26 ; −0,26 | −0,74 ; −0,76 |
| i_CB ≥ 0 à l'arrivée [D] | −0,37 ; −0,38 | −1,13 ; −1,19 |
| B ≥ 0 à l'arrivée [D] | −1,00 ; −1,00 | −1,95 ; −2,02 |
| *Avec Dette-2* : i_CB ≥ 0 ; B ≥ 0, à l'arrivée [D] | −0,76 ; −0,82 et −2,15 ; −2,17 | −2,17 ; −2,41 et −3,87 ; −4,03 |

Commande des lignes [D] : `uv run python outils/fermeture_budgetaire.py`, configurations « Taux » (moteur actuel) et « Dette-2 + Taux ». La configuration « Statu quo » de cet outil, citée par les issues, ne décrit plus le moteur.

*Annotation du 01/01/2027 (#148 ; M57, P748).* La ligne « B ≥ 0 à l'arrivée » n'est plus une limite de rigueur : c'est le seuil où la dette s'éteint, l'État gardant ensuite l'excédent. L'outil cité ne le rend plus ; pour le moteur actuel, `uv run python outils/plage_des_leviers.py` le publie (× 0,9546 et 26,153 % à 0 ; × 0,9117 et 27,326 % à 2 %). La rigueur admise va désormais jusqu'à C51 : −2,66 (dépense) et −2,98 (barème) à 0, −2,57 et −2,89 à 2 % ; avec Dette-2, −5,39 et −6,32, puis −4,87 et −5,72. Critères du § 2 inchangés.

**Coût réel d'un taux très négatif [S].** L'inflation revient vers la cible, mais au prix d'un capital irréaliste :

| Trajectoire, tour 1 → 1 200 | Capital / PIB annuel | Investissement / PIB |
|---|---|---|
| Barème +10 points | 1,56 → 3,7 | 14 → 35 % |
| Dépense −20 %, π\* = 0 | 2,04 → 3,8 | 14 → 28 % |

**Taux des dépôts [S].** Un point sous le taux directeur, il devient négatif bien avant lui. Le levier déjà ouvert y mène : une baisse de 3 points au mois 1 le rend négatif aux mois 2 à 9 (−0,98 % au plus bas), et le rapport n'en dit rien. À π\* = 0, il vaut zéro dès l'état de référence.

### 1.3 Ce que la fiche ne tranche pas

- La part du taux directeur transmise aux dépôts (#167).
- L'arrêt ou l'alerte en jeu à la sortie de la plage P712 (#321).
- Les réglages a_π, a_I et λ_e (#322), qui changeront la profondeur du taux négatif.
- La règle de Dette-2 et ses critères (#338), et tout score (#89).

## 2. Critères, écrits avant tout essai

**Statut : proposés, à valider par le mainteneur avant toute mesure des options.** Une fois validée, la liste est fermée (P262). Une exigence manquée est publiée « non tenue » (P134) ; aucune ne compense une autre. Chaque choc est contrôlé contre un témoin sans choc (M48).

### 2.1 Trajectoires

| Nom | Choc | π\* | Durée |
|---|---|---|---|
| TR1 | barème +10 points, permanent | 2 % | 1 200 pas |
| TR2 | dépense −20 %, permanente | 0 | 1 200 |
| TR3 | dépense ÷ 2, permanente | 0 | 48 |
| TR4 | dépense × 0,6 aux tours 1 à 130, puis rendue | 2 % | 1 200 |
| TR5 | θ_CB = 0,5 ; ς_B = 1 aux tours 1 à 12 ; puis barème +10 points | 2 % | 240 |
| TR6 | TR5, avec ς_B = 0,5 aux tours 85 à 96 | 2 % | 240 |
| TR7 | dépense × 0,6 aux tours 1 à 80, puis rendue | 2 % | 240 |
| TR8 | rigueur de 3 points, par la dépense puis par le barème (deux trajectoires) | 0 | 1 200 |

TR1 à TR3 sortent de la plage d'usage : ce sont des essais de comptabilité, non des parties.

### 2.2 Titres (option Mécanisme)

| N° | Grandeur et seuil | Nature | Déjà connu |
|---|---|---|---|
| **CT-1** | B_H, B_Bk, B_CB ≥ 0, strict, à chaque clôture, TR1 à TR8 ; TR1 et TR7 rejoués à θ_CB = 0,5 | exigence | aujourd'hui négatifs dès les tours 75, 81, 32, 74 et 84 (TR1 à TR5) |
| **CT-2** | **Neutralité comptable.** TR1, TR2 et TR8 contre les séries relevées avant le code (§ 2.5), aux tours 1 à 240 puis tous les 12 : écart relatif ≤ 1e−9 sur y, P, C^vol, I^vol, D_H et L ; écart absolu ≤ 1e−9 sur i_CB, r̂\* (par an) et D_c/(12 PIB). Jugé jusqu'au premier plafond de caisse actif (E1, E6 ou E13) dans l'un des deux moteurs | exigence de protection : **ne départage pas** un bon mécanisme d'un mauvais | prédit à la main ; échange analogue entre titres et compte du Trésor neutre à 1e−14 [S] |
| **CT-3** | Références, empreintes sans choc, et trajectoires où Em° ≥ −(B_Bk + B_CB) à chaque pas, à θ_CB = 0 : identiques **au bit** | exigence | — |
| **CT-4** | **Complémentarité**, ς_B = 0, TR1, TR2, TR4, TR7, TR8 : min(B_{t+1} ; \|M^G_{t+1} − M^{G\*}_t\|)/S^G ≤ 1e−12 ; M^G_{t+1} − M^{G\*}_t ≥ −1e−12 S^G ; aucune émission à un pas où Em° ≤ 0 ; sous TR4, B > 0 revient | exigence **discriminante** | sous TR4, B redevient positif au tour 295 aujourd'hui |
| **CT-5** | \|E^CB\|/S^CB ≤ 1e−12 ; perte non couverte nulle exactement ; TR1, TR2, TR8 | exigence | 4e−15 aujourd'hui (TR1, TR2) |
| **CT-6** | À l'ouverture, L, L^CB, B_H, B_Bk et B_CB refusés à −1 et au plus petit négatif, poste nommé ; +0 et −0 admis. Aucun arrêt nouveau dans les batteries ni sur TR1 à TR8, θ_CB = 0,5 compris | exigence | les cinq sont acceptés à −1 |
| **CT-7** | Si le résolveur change : un pas depuis l'état résolu à B = 0, sous i ≥ 0 puis i < 0, écart relatif ≤ 1e−10 à la croissance Γ̄ ; M^G/(12 PIB) stable sur 720 pas sans choc (seuils du test zéro) ; à B > 0, résolveur identique au bit | exigence | unicité et raccord démontrés à la main |
| **CT-8** | Part du bloc 9 ≤ 0,48 ms par pas ; noyau seul publié en regard de 0,5 ms, sans blocage (P631) | exigence ; mesure | — |
| **CT-9** | **Effet réel au retour des dépenses.** TR7, tour 81 : G^plan/G^visé = 1. Écarts de y et de P au moteur d'avant, tours 81, 93 et 240, en % : publiés, sous visa | exigence ; mesure | 0,72 aujourd'hui [S] |
| **CT-10** | TR5 et TR6 : (B − M^G)_{t+1} − (B − M^G)_t égale le déficit exécuté du pas, à 1e−12 S^G près ; sous TR6, coexistence d'une dette et d'un excédent publiée | exigence ; mesure | — |

*Annotation du 01/01/2027 (P763 ; #338).* Un critère s'ajoute à la liste fermée, **sur décision du mainteneur** ; CT-9 garde son texte.

| N° | Grandeur et seuil | Nature | Déjà connu |
|---|---|---|---|
| **CT-9′** | **L'épargne paie la dépense rendue, là où elle existe.** TR4, tour 131 : G^plan/G^visé = 1, la dette étant éteinte avant le retour (sinon, essai refusé) | exigence | **résultat connu avant l'écriture** : 1 ; dette éteinte dès le tour 82, avec le rappel de dette |

### 2.3 Plancher : seulement si le mainteneur veut l'essayer

π\* ∈ {0 ; 2 ; 10 %}, avec et sans gel de r̂\* ; dépense × 0,95, × 0,85, × 0,75 et × 0,5 aux tours 1 à 12, 720 pas.

| N° | Grandeur et seuil | Nature | Déjà connu |
|---|---|---|---|
| **CP-1** | Plancher inactif à l'état résolu et sur 720 pas sans choc | contrôle | acquis : i_CB = 1 % au moins |
| **CP-2** | Dernier tour actif ≤ 24 ; aucune réactivation. « Sans objet » si le plancher ne mord jamais | exigence (critère 18 (c) de la fiche 8) | sans gel, plancher à 0, π\* = 0 : mordait 557 pas avant #340 [S, versé à #223]. Ne peut pas mordre à 0 : × 0,95 (minimum +0,15 % à π\* = 0), ni à π\* = 10 % |
| **CP-3** | ln(P avec plancher / P sans), tours 240 et 720, et maximum de sa valeur absolue, en points | mesure | avant #340, à π\* = 0, contre le contrôle : −13,5 contre −7,0 % (pas 240), −0,9 contre +1,4 % (pas 719) [S] |
| **CP-4** | Rigueur permanente E = −1, −2, −3 : moyenne de π − π\* aux tours 1 081 à 1 200, à 0,1 point au plus de l'écart sans plancher | exigence | **trois faits connus** : voir sous le tableau |
| **CP-5** | Production cumulée, tours 1 à 120, % du contrôle | mesure | voir CP-4 |
| **CP-6** | Critère 15 (P740) : P1 et P2 tenus dans les cinq configurations | contrôle | taux minimal de l'essai jugé : +0,39 % [D : `uv run python outils/critere_15.py`] |
| **J4** | Mois où le plancher prive d'effet l'ordre du joueur, en % des 120 tours ; affichage « règle + écart + plancher = taux » | mesure | — |

**Déjà connu pour CP-4 et CP-5, déclaré avant la validation**
1. *Par la forme fermée* : là où le taux d'arrivée est sous le plancher, l'inflation ne peut pas revenir à la cible. L'issue y est donc connue d'avance.
2. ***Sonde de `jeu` équivalente à un plancher à zéro sans gel*** [S], faite par inadvertance en imitant un joueur qui ramène le taux à zéro chaque mois à partir du tour 42. Dépense −3 points, π\* = 2 % : au tour 120, inflation −2,08 % contre +0,11 % sans ce geste ; production cumulée −1,21 % contre −0,59 %. Aucun avis de cette fiche ne s'appuie dessus. Elle n'a pas été rejouée.
3. *Taux tenu trop haut depuis la référence* [S], paliers d'inflation à 3 000 tours : voir § 3.3.

### 2.4 Sans plancher, et lisibilité

| N° | Grandeur et seuil | Nature | Quand |
|---|---|---|---|
| **CS-1** | Un outil du dépôt publie, par cible et par levier, sur 120 et 720 tours, la plus forte rigueur (au centième de point) sans i_CB < 0, sans i_CB < −0,75 % (**repère, non limite**), puis sans \|Δϱ_L\| > 10 points ; choc permanent et choc de 12 tours. Rejoué après #338, #322 et λ_e | exigence | cette ligne |
| **CS-2** | M^{G\*} = ν_G(G + Tr + i_CB B/n_a) **au bit** à chaque pas où i_CB·B ≥ 0, Π^CB ≥ 0, G^plan = G^visé et Tr = Tr^lev ; rupture exigée ailleurs, sauf terme ajouté inférieur à l'arrondi de M^{G\*} | exigence | cette ligne |
| **CS-3** | Profondeur et durée du taux négatif, capital/PIB annuel et investissement/PIB au même tour, aux trois cibles | mesure | cette ligne |
| **J1** | TR1 à TR4, ς_B = 0, clôtures 12 à la fin, % du PIB des 12 derniers mois : (dette − épargne de l'État) égale B du moteur d'avant à 1e−9 près ; min(dette ; épargne) ≤ 1e−12 | exigence | cette ligne, sans affichage |
| **J2** | Mois où i_CB < 0, puis où le taux des dépôts appliqué < 0, sur 120 tours : premier mois, dernier mois et plus bas annoncés égaux aux séries, au centième. Journaux « 1 ; −3 », « 1 ; 4 / 13 ; 0 », « 2 ; −10 », et témoin sans message | exigence, si les messages sont retenus | cette ligne ou issue à part, selon la décision (§ 8) |
| **J3** | Alerte de rigueur, π\* = 2 %, 120 tours. Grille : dépense et barème ; −0,5 à −4,5 par 0,5 ; ordre aux tours 1, 13, 25, 61 et 97 ; passé : aucun, hausse de 4 points sur 12 mois, baisse de 2 points tenue, relance de 2, rigueur de 1. (a) Taux négatif sans alerte : 0 % des cas ; (b) alertes sans taux négatif : 1/3 au plus | exigence ; seuil (b) : choix de conception, sans source | branche 7 |

**Déjà connu.** CS-1 : § 1.2 ; seuils à −0,75 % sur 120 tours, −1,79 et −1,95 ; plage P712, environ −4,7 et −5,1. CS-2 : le témoin du dépôt le vérifie sous i_CB < 0 ; à π\* = 10 % et dépense × 0,5, la rupture vient du plafond de E1 au tour 13, à taux positif [S]. J2 : dépôts négatifs dès les mois 2, 14 et 3, sans message.

### 2.5 Comment obtenir les séries « avant » (CT-2, CT-9, J1)

Le moteur d'avant ne pourra plus tourner : son encours négatif sera refusé à l'ouverture (CT-6). Une copie du dépôt est interdite. D'où un **relevé versionné**, sur le précédent d'`outils/empreintes_des_bancs_<sha>.json` :
1. **Avant tout code du moteur**, un commit `code:` ajoute `outils/releve_titres.py` (TR1, TR2, TR3, TR4, TR7, TR8) et le relevé qu'il écrit, `outils/releve_titres_<sha>.json`. Le relevé porte le SHA, la version de Python, l'image du système et, par série, les valeurs aux tours 1 à 240 puis tous les 12.
2. **Témoin nul** : `--comparer` au même commit rend un écart de zéro.
3. **Témoin fautif** : un relevé altéré d'un terme fait échouer la comparaison.
4. Le commit du mécanisme est comparé à ce relevé.

**Plateforme.** Relevé et comparaison se font sur la même machine Linux, dans la même session. Une relecture sur une autre machine reste valable : le seuil de 1e−9 est très au-dessus de l'arrondi observé (1e−14). L'identité au bit (CT-3) garde ses propres voies : `outils/empreintes_des_bancs.py --comparer`, et les références jugées sur la plateforme de l'ADR 0003, la CI. Le relevé sort du dépôt une fois le visa donné, avec la valeur publiée au journal des mesures.

*Annotation du 01/01/2027 (#148).* Relevé : `outils/releve_titres_1464010.json`, écrit au commit `1464010` (`ca06ee8`), retiré par `25229c2` après les deux visas. Il se relit par `git show 29bf83d:outils/releve_titres_1464010.json`. `outils/releve_titres.py` reste : `outils/rigueur_et_taux_negatif.py` et les tests le chargent. Dernière comparaison, rejouée le 01/01/2027 : code 0.

## 3. Options

### 3.1 #148, titres : Mécanisme, Arrêt, Laisser

**Mécanisme.** L'État rachète au plus la dette qui existe. Le reste demeure au compte du Trésor et sera dépensé avant tout nouvel emprunt.

**Forme exacte de E9 à E11.** Em°_t est le besoin d'émission actuel ; S_t = B_{Bk,t} + B_{CB,t}, encours d'ouverture.

- **E9** : Em_t = max(Em°_t ; −S_t).
- **E10 et E11**, dans cet ordre de test :

| Cas | ΔB_CB | ΔB_Bk |
|---|---|---|
| (a) Em° ≥ 0 | θ_CB Em, inchangé | (1 − ς_B)(Em − ΔB_CB), inchangé |
| (b) Em° ≤ −S | −B_CB | −(1 − ς_B) B_Bk |
| (c) −S < Em° < 0 | −min(B_CB ; \|Em\| · **(B_CB/S)**) | −(1 − ς_B) min(B_Bk ; \|Em\| + ΔB_CB) |

- **Encaisse, conséquence comptable** : M^G_{t+1} = M^{G\*}_t + (Em − Em°) − ς_B(Em − ΔB_CB) + perte non couverte.
- *Pourquoi le rachat se répartit selon les titres détenus, non selon θ_CB* : c'est ce qui ferme les voies deux et trois.
- *Pourquoi S exclut B_H* : rien n'est racheté aux ménages, dont l'encours est nul (M27). Avec B_H = 0, S = B au bit.
- *Pourquoi le rapport d'abord* : (B_CB/S) ≤ 1 après arrondi, donc \|Em\| + ΔB_CB ≥ 0 exactement. En multipliant d'abord, ce terme pouvait valoir −ε et faire « émettre » un infime montant pendant un rachat.
- *Positivité exacte* [M] : chaque ligne retire au plus la position, et l'arrondi est monotone. Contrôle sur 3 millions de tirages arithmétiques, cas adverses compris : aucun encours négatif, contre 118 745 dépassements avec la première écriture [S]. À θ_CB = 0 et sous (c), identique au bit à la forme en vigueur [S].
- *Division* : évaluée sous (c) seulement, où S > 0.
- *Déclaré* : sous ς_B > 0 pendant un rachat, une partie de la dette n'est pas rachetée ; dette et excédent coexistent (P159 maintenue).

**Pourquoi il est presque sans effet réel** [M]. B − M^G ne change que du déficit du pas, quelle que soit l'émission. Le partage entre titres et compte du Trésor est donc neutre, sous deux conditions :
- **aucun plafond de caisse (E1, E6, E13) actif** dans l'un des deux moteurs ;
- **i_B = i_res = i_CB** (une prime souveraine ou un corridor, au J6, rompraient l'égalité).

**Son effet réel : les dépenses rendues.** Aujourd'hui, l'État qui a « trop » remboursé n'a pas de caisse et ne peut pas payer une remontée de dépense. Part de la dépense visée effectivement payée au premier tour [S] :

| Dépense réduite, puis rendue | B à ce moment | Part payée aujourd'hui |
|---|---|---|
| × 0,6, tours 1 à 80 | −4,1 % du PIB | 72 % |
| × 0,5, tours 1 à 62 | −2,4 % | 59 % |
| × 0,8, tours 1 à 90, π\* = 0 | −3,1 % | 94 % |

Avec le Mécanisme, l'épargne paie tout [M] : production et prix changent dans ces cas. C'est voulu, à mesurer (CT-9) et à viser. *À déclarer pour le J6* : une épargne protège aussi d'une adjudication ratée.

**Résolveur.** Si D_c + M^G° < 0, alors B = 0 et M^G = −D_c ; Em = 0, et la marge du plafond de E1 s'écrit Γ̄(M^G − G). Sous D2 > 0, un seul régime est possible, pour les deux signes du taux, et le raccord est continu [M]. L'état de référence n'est pas touché. **Les comptes publiés du critère 1 (a) de la fermeture budgétaire bougeraient** : 6 → 8 cas sur 9 (« Dette-2 »), 7 → 9 (« Dette-2 + Taux »), d'où un commit et un visa séparés. Les verdicts de M53 restent publiés (P683).

**Arrêt.** Le moteur s'arrête dès qu'un encours devient négatif, avec un diagnostic qui nomme le poste.

**Laisser.** Aucun changement, comportement déclaré. Il faudrait alors corriger la forme fermée à taux négatif, qui omet des intérêts que E8 compte.

### 3.2 #148, chargement

Refus strict des positions négatives, sur le modèle de K et IN. L et L^CB restent positifs par la forme même de leurs règles [M]. Avec le Mécanisme, le refus peut couvrir les cinq postes et signaler toute régression. Avec Laisser, il se limite à L et L^CB : l'étendre aux titres serait un arrêt déguisé.

### 3.3 #223, taux : Sans plancher, Plancher 0, Plancher négatif

**Sans plancher.** C'est la règle en vigueur (M31, lecture (d) ; M32, lecture (b)).

**Plancher 0 ou négatif.** i_CB = max(i_min ; règle + écart). Existence : r̄ + π\* ≥ i_min, à peu près. Deux variantes :
- *sans gel* : r̂\* continue d'intégrer l'inflation réalisée. C'est déjà une compensation du niveau des prix, pas un remède à l'emballement ;
- *avec gel* de r̂\* quand le plancher mord : sortie plus rapide [H], mais l'écart de niveau des prix n'est plus rattrapé.

**Effets**
- *Cible manquée sans fin* si la rigueur demande un taux sous le plancher. Ordre de grandeur, par un taux tenu trop haut **depuis la référence** [S], écart d'inflation au palier (3 000 tours) :

| π\* | +1 point | +2 points | +3 points |
|---|---|---|---|
| 0 | −0,84 | −1,54 | −2,13 |
| 2 % | **−0,65** | −1,16 | −1,56 |
| 10 % | −0,45 | −0,82 | −1,12 |

  À 2 %, l'écart n'est que de −0,39 au tour 120. Pas de spirale jusqu'à 3 points. Le report à une économie en rigueur est une hypothèse.
- *Dette-2* : les cas tenus du critère 1 (a) passeraient de 7 à 5 (Plancher 0) ou 6 (−0,75 %) sur 9 [D : `uv run python outils/fermeture_complements.py`, section 4]. Valeurs lues sur la forme fermée, sans plancher dans la règle. *[Annotation du 01/01/2027 (#148 ; P748) : le point de départ est de 9, non plus de 7, un État sans dette étant admis ; 5 et 6 sont inchangés.]*

**Plancher du seul taux des dépôts : écarté ici.** À π\* = 0, il serait actif dès la référence. La perte irait à la banque, sans règle de recapitalisation. L'argument de la fiche 7 (« sans gain macroéconomique ») ne tient plus depuis M54, car l'épargne lit ce taux. Le sujet reste à #167.

### 3.4 #248, identité : Restreindre, Garder partout, Attendre

*Restreindre* : l'exiger seulement là où elle doit tenir (CS-2). *Garder partout* : un échec attendu de plus à chaque taux négatif. *Attendre* : inutile sans plancher ; avec un plancher à 0, elle redevient vraie partout, hors plafonds de caisse.

### 3.5 Sources

| Affirmation | Source | Lecture |
|---|---|---|
| Un taux directeur a déjà été négatif : relevé d'un demi-point, à −0,25 %, en Suisse le 16/06/2022, soit −0,75 % avant | discours publié par la BRI, 20/06/2022 | extrait lu ; −0,75 par soustraction |
| Les taux des dépôts des ménages restent bloqués à zéro quand le taux directeur est négatif | F. Heider, F. Saidi et G. Schepens, BCE, WP 2549, 2021, § 3.1 *[01/01/2027 : p. 9, 11 et 12 ; zone euro, données jusqu'en avril 2020 ; les entreprises sont nettement moins protégées : environ un tiers de l'encours de leurs dépôts à vue portait un taux négatif en avril 2020, lecture graphique de la figure 2 (b) ; relu par `monnaie`]* | **lu** |
| Après un passage au plancher, garder le taux bas plus longtemps en réduit le coût (crédibilité parfaite supposée) | D. Reifschneider et J. Williams, FEDS 1999-44, p. 32-36 | **lu** |
| Sous apprentissage adaptatif, un plancher peut mener à une spirale déflationniste | G. Evans, E. Guse et S. Honkapohja, version du 09/11/2006 | **lu** (résumé, analyse) |
| Le plancher effectif est de l'ordre de −0,50 % au Canada | J. Witmer et J. Yang, Banque du Canada, 2015 | notice seule |

**Contesté** : le niveau du plancher effectif. −0,75 % est un repère observé, **non une limite établie**. **Coût en fidélité du Mécanisme** : un État réel placerait aussi son épargne en actifs privés, absents du modèle.

## 4. Tableau comparatif

| | **Mécanisme** | Arrêt | Laisser |
|---|---|---|---|
| Bouclage | exact, sans solde résiduel | sans objet | exact, mais la banque « doit » des titres |
| Moteur et résolveur | d'accord, si le résolveur suit | d'accord | en désaccord |
| Dette-2 | deux cas regagnables à π\* = 0 | deux cas perdus pour de bon | restent manqués |
| Décisions touchées | amende M33 (E9 à E11) et M32 (lecture de θ_CB sous rachat) | aucune | contredit la contrainte de la spécification |
| ADR à annoter | 0011, 0014, 0015 | 0014, 0016 | aucun |
| Joueur | dette remboursée, puis épargne : lisible | une politique réussie met fin à la partie | nombre négatif inexpliqué |

| | **Sans plancher** | Plancher 0 | Plancher négatif |
|---|---|---|---|
| Inflation sous rigueur durable | revient vers la cible | manquée sans fin | *idem* |
| Prix payé | taux et capital irréalistes | déflation, production perdue | *idem* |
| Mécanisme nommable | sans objet | non : il n'y a pas de billets | non, et valeur sans source |
| Règle « règle + écart = taux » | toujours vraie | fausse au plancher | fausse |
| Décisions touchées | confirme M31 et M32 | révise M31 et M32 ; ADR 0022, pt 14 | *idem* |

**Combinaisons incohérentes** : Laisser avec refus des titres au chargement ; Arrêt avec un plancher (inflation manquée, puis fin de partie) ; plancher des dépôts sans plancher du taux directeur. Avec **Mécanisme + Sans plancher**, l'État paie des intérêts sur son épargne quand le taux est négatif : cohérent, mais à dire au joueur.

## 5. Avis de l'expert pilote (`monnaie`)

1. **#148 : Mécanisme**, forme du § 3.1, refus des cinq postes, branche du résolveur dans un commit à part. *Certitude élevée.* CT-1, CT-4 ou CT-9 manqué la remettrait en cause. *[Annotation du 01/01/2027 (P763) : CT-9 est manqué avec le rappel de dette, mais M57 n'est pas remise en cause. L'État n'a alors pas encore d'épargne ; là où elle existe, elle paie tout (§ 9.1).]*
2. **#223 : Sans plancher**, en déclarant la limite (pas de billets), le coût réel (capital, investissement) et la plage P712. *Certitude moyenne à élevée* : l'effet d'un plancher sous rigueur repose sur une hypothèse. À rouvrir avec les billets, ou si CS-1 rejoué montre encore un taux fortement négatif sous une rigueur ordinaire après #338, #322 et λ_e.
3. **#248 : Restreindre** (CS-2). *Certitude élevée.*
4. **Alerte de rigueur** : déclencheur à **zéro**, à la saisie et au passage, sans interdiction, en branche 7. Je me range à l'avis de `jeu`.

**Ce qui plaide contre.** Sans plancher, une rigueur de 2 points par la dépense porte le taux à −1,2 % en 120 tours et à −5,5 % au plus bas en 720. Aucune banque centrale de la littérature lue n'est allée si bas. La fiche le déclare, elle ne le corrige pas.

## 6. Avis de `macro`

**Soutient les trois orientations.** Il a relevé un défaut bloquant (positivité perdue par arrondi à θ_CB > 0) et quatre majeurs : effet réel au retour des dépenses, critère de neutralité non discriminant et sans référence, visa oublié pour le résolveur, coût réel et plage P712 omis. **Tous sont repris** ci-dessus.

- **Pour #338** : le rappel doit lire la dette consolidée D_c, non la dette brute. Le compte « 7 sur 9 » n'est pas nouveau (fiche de fermeture, § 3.I et 5.1) et ne juge que l'exigence 1 (a) ; l'exigence 3 (a) reste à relire.
- **Pour l'affichage** : une dette brute arrêtée à zéro cache l'effort ; il faut une seconde ligne.

## 7. Avis de `jeu`

**Soutient Mécanisme et Sans plancher, sous conditions de lisibilité.**
- **Sur la seule lisibilité, un plancher à zéro serait préférable** : l'idée est familière. Il ne le demande pas, faute de billets, et propose de le réexaminer au J6.
- **Mots** : « Dette publique » et « **Épargne de l'État** » (compte du Trésor au-delà de l'encaisse courante, max(0 ; M^G − M^{G\*})), ni « excédent » ni « dette nette ».
- **Affichage de l'épargne en branche 7**, avec les leviers qui la créent : pas de changement du rapport maintenant.
- **Taux des dépôts négatif : le montrer dès maintenant**, le levier ouvert y menant.
- **Baisse programmée** : « 1 ; −10 » est refusé, « 2 ; −10 » accepté sans alerte (−6,98 % ; P735). Il demande une alerte, non un refus.
- **Accumuler ne domine pas** par l'impôt ; par la dépense, la consommation est flattée (+2,9 %), défaut déjà suivi par #37 et #89. Un score ne devrait pas récompenser une épargne au-delà d'une dette nulle (#89).

**Désaccords restants entre experts** : aucun sur le fond. Deux points relèvent du mainteneur : montrer le taux des dépôts négatif dans cette ligne ou dans une issue à part ; la préférence de lisibilité pour un plancher à zéro, déclarée ci-dessus.

## 8. Décision du mainteneur

- **Numéros** : **M57** (titres, #148) et **M58** (taux, #223) ; P747 à P751 pour les points attachés. Reportés dans `docs/feuille-de-route.md`, § 4.
- **Date** : 31/12/2026, avant toute mesure d'une option.
- **Source** : outil de questions de la session, rapporté par elle. Chaque fois, l'option recommandée.

| N° | Question | Réponse | Portée |
|---|---|---|---|
| **M57** | Que devient l'excédent de l'État quand il n'a plus de dette ? | « **Garder au Trésor (Recommended)** » | option *Mécanisme*, forme du § 3.1 |
| **M58** | Le taux directeur peut-il descendre sous zéro sans limite ? | « **Aucun plancher (Recommended)** » | option *Sans plancher* ; limite déclarée du modèle, à rouvrir quand les billets existeront |
| **P747** | Montrer dès maintenant le taux des dépôts négatif, et alerter sur une baisse programmée trop forte ? | « **Oui, dans cette branche (Recommended)** » | deux messages, sans refus nouveau (P735 maintenue) ; revue d'`app-review` |
| **P748** | Le calcul de l'état d'équilibre doit-il accepter un État sans dette, avec une épargne ? | « **Oui, dans cette branche (Recommended)** » | commit à part, visa au vu du tableau mesuré |
| **P749** | Refuser, au chargement d'un état, cinq positions négatives ? | « **Refuser les cinq (Recommended)** » | L, L^CB, B_H, B_Bk, B_CB |
| **P750** | Que faire du test d'égalité exacte de l'encaisse visée (#248) ? | « **La restreindre (Recommended)** » | option *Restreindre*, critère CS-2 |
| **P751** | Valider la liste des critères du § 2 (CT-1 à CT-10, CS-1 à CS-3, J1 à J3) ? | « **Valider la liste (Recommended)** » | liste **fermée** ; J3 se juge en branche 7 |

**Lecture du § 2 après la décision.** Son texte n'est pas retouché : « proposés, à valider » s'y lit comme validé par P751. CP-1 à CP-6 et J4 sont **sans objet**, aucun plancher n'étant essayé. J2 est retenu (P747) et se juge dans cette ligne.

**Ce dont le mainteneur était prévenu**
- M57 : la production change quand une dépense coupée est rétablie. L'État devrait alors tout payer, contre 72 % dans un cas mesuré.
- M58 : l'inflation revient vers la cible, mais avec des taux et un capital irréalistes sous forte rigueur.

**Ce que la décision change aux décisions citées**
- **M33** : amendée sur E9 à E11. L'État rachète au plus la dette que détiennent la banque et la banque centrale.
- **M32** : amendée sur un point, sous rachat seulement. Le rachat se répartit selon les titres détenus, non selon θ_CB ; à l'émission, θ_CB est inchangée. Confirmée sur l'absence de plancher (lecture (b)).
- **M31** : inchangée. Sa lecture (d), aucun plancher du taux des dépôts, n'a pas été rouverte.
- **M53** : inchangée. Son verdict « non tenue » reste publié tel quel.

**Ce qui est écarté, et pourquoi**
- *Arrêt* : une politique réussie mettrait fin à la partie.
- *Laisser* : la banque « devrait » des titres, et l'encours négatif resterait inexpliqué.
- *Plancher 0 ou négatif* : une borne sans mécanisme, faute de billets ; la cible d'inflation serait manquée sans fin sous une rigueur durable.
- *Garder partout* et *Attendre* (#248) : § 3.4.

**Avis des experts, non soumis comme décisions**
- *Alerte de rigueur* : déclencheur à un taux de zéro, sans interdiction, en branche 7. Présenté au mainteneur avec la liste des critères (P751), sans question propre.
- *Plancher du seul taux des dépôts* : laissé à #167. Non demandé.

## 9. Conséquences

Plan détaillé, agents, visas et conditions d'arrêt : `docs/feuille-de-route.md`, § 1, qui fait foi pour l'ordre.

| Rang | Contenu | Critères | Visa du mainteneur |
|---|---|---|---|
| 3 | Relevé « avant » (§ 2.5) et outil de CS-1 | § 2.5 ; CS-1, première lecture | non |
| 4 | Refus à l'ouverture de L et L^CB | CT-6, en partie | non |
| 5 | Mécanisme (E9 à E11, phase 7, lecture des titres d'ouverture) et refus des trois titres ; marque d'échec attendu de #148 retirée ; `test_bornes_sous_rachat` amendé, ancien verdict publié | CT-1 à CT-6, CT-8 à CT-10, J1 | **V1**, tableau de CT-9 : **donné le 01/01/2027** (P752 ; `91c70ed`, `d55ca87`) ; autres écarts validés par `monnaie` et `macro` |
| 6, **fait** (`71f71dd`, `3923e0b`, republication `29bf83d`) | Résolveur ; comptes publiés de `fermeture_budgetaire.py`, `fermeture_complements.py` et `plage_des_leviers.py`, et tests qui les lient au texte | CT-7 | **V2**, commit séparé puis republication : **donné le 01/01/2027** (P754) |
| 7 | #248 : test de C219 (v) et témoin | CS-2 | non |
| 8 | Messages au joueur | J2 | non ; `jeu` relit les phrases |
| 9 et 10 | Remesures ; spécification : E8 à E11, conditions et état stationnaire du bloc 9, bornes des blocs 7 et 8, contrôles d'ouverture du cadre, levier de taux ; annotations des fiches 7, 8, 9 et T2 | CS-1 rejoué, CS-3 | — |

*Mise à jour du 01/01/2027.* Rangs 3 à 9 faits ; rang 10 : spécification et annotations rédigées, validées par `monnaie` et `macro`.

**Précisions d'`architect`, sans changer un critère**
- **Surface de l'étape du résolveur, plus large que les comptes « 6 → 8 » et « 7 → 9 ».** Le motif « B » borne aussi quatre plages de `tab:plage-leviers` (à 0 et 2 %, barème et dépense) et la fin des arrivées à 10 %. Ces valeurs publiées bougeront : elles entrent dans le tableau du visa V2.
- **E9 à E11 ont d'autres écritures.** `outils/etat_stationnaire.py` (règles rejouées une fois) suit au rang 6. `outils/maquette_conjointe.py`, linéarisée autour d'une dette positive, n'est pas touchée. Les blocs d'essai de `tests/invariants/socle_partiel.py` gardent leur forme : aucun de leurs essais n'atteint un encours négatif aujourd'hui (sonde du 31/12/2026, hors dépôt ; ADR 0014, annotation du même jour).
- **Lecture de CS-1 « au centième de point »** : la plus forte rigueur admise sur la grille au centième, donc arrondie vers zéro. Les seuils du § 1.2, arrondis au plus proche, peuvent en différer de 0,01.
- **`Em` reste la seule variable publiée** : le besoin d'avant la borne, Em°, se recalcule dans les tests. Une variable de plus romprait l'identité au bit de CT-3.
- **CS-3 ne nomme pas ses trajectoires** : ce sera les chocs de TR1 et TR2, et la dépense ÷ 2 pendant 12 tours, à chacune des trois cibles. C'est une mesure sans seuil.

**Attendu** : état de référence, test zéro et références inchangés au bit. Changent B, M^G, L^CB et Em sous excédent, et **production et prix quand la dépense remonte après un excédent**.

**Transmis** : #338 (assiette D_c, exigence 3 (a)), #89 (dette moins épargne dans la règle de dominance), #167 (dépôts), #321 (sortie de la plage), branche 7 (affichage de l'épargne, alerte de rigueur, J3), J6 (billets et plancher ; prime et corridor, qui rompent la neutralité ; épargne et adjudication ratée).

*Annotation du 01/01/2027, suites relevées après le code.*
- **J6** (`monnaie`, `macro`) : sous une épargne de l'État, la banque se refinance **sans garantie ni limite**. La neutralité du § 3.1 a donc une troisième condition, en plus des deux écrites (ADR 0011, annotation du 01/01/2027).
- **Branche 7 et #89** (`macro`, `coder`) : **l'épargne avance la reprise, puis le repli.** Un État qui a une épargne paie en entier une dépense rétablie ; un État encore endetté en paie 92,5 % le premier mois (dépense × 0,8 pendant 120 tours, π\* = 2 % ; dette de 8,0 % du PIB annuel). Sonde hors dépôt, remesurée le 01/01/2027 par `derouler` d'`outils/releve_titres.py`. Tableau : fiche 9, § 9.5.

### 9.1 Verdicts des critères du § 2 (01/01/2027)

Critères inchangés. Mesures rejouées le 01/01/2027, au code de `25229c2` ; tests : `tests/invariants/test_titres_publics.py`, sauf mention.

| N° | Verdict | Mesure |
|---|---|---|
| CT-1 | **tenu** | aucun encours négatif sur les onze trajectoires ; la dette s'éteint aux tours 75, 81, 32 et 74 (TR1 à TR4) |
| CT-2 | **tenu** | 9,0e−15 au plus en relatif, 4,6e−15 en absolu, sur les 1 200 tours : aucun plafond de caisse (`outils/releve_titres.py`) |
| CT-3 | **tenu** | à Em° ≥ −S, fonctions identiques au bit (`tests/unitaires/test_finances_publiques.py`) ; sept bancs d'empreintes sur huit identiques ; sortie d'`etat_stationnaire.py` identique à l'octet. Le huitième, « socle complet BF », à θ_CB = 0,5, est hors du critère ; son écart a été validé (`a15982b`) |
| CT-4 | **tenu** | 1,2e−16 au plus ; la dette revient au tour 295 sous TR4 |
| CT-5 | **tenu** | 1,4e−15 au plus ; perte toujours couverte |
| CT-6 | **tenu** | cinq postes refusés à −1 et au plus petit négatif (`tests/unitaires/test_assemblage.py`, `test_noyau_grand_livre.py`) ; aucun arrêt nouveau |
| CT-7 | **tenu** | un pas : 3,3e−16 au plus ; dérive sur 720 pas : 2,2e−14 au plus (π\* = 0, lv\* = 0,6, r̄ = ±1 %) |
| CT-8 | **tenu** ; mesure | bloc 9 : 0,0485 ms par pas ; noyau seul : 0,4717, en regard de 0,5 (`tests/invariants/test_budget.py`). Mesuré hors de la plateforme de référence ; la CI contrôle le seuil du bloc |
| CT-9 | **tenu** ; mesure sous visa V1 | part payée au tour 81 : 1, contre 0,7195. Tours 81, 93 et 240 : y 0, 0 et −0,0029 % ; P 0, +0,987 et +0,289 %. Extrêmes : `91c70ed` |
| CT-10 | **tenu** ; mesure | 1,6e−16 au plus ; sous TR6, dette et épargne coexistent douze tours, 85 à 96 : 0,37 et 0,20 % du PIB annuel au plus fort |
| J1 | **tenu** | 3,3e−13 et 5,5e−16 au plus (`outils/releve_titres.py`) |
| CS-1 | **tenu** ; mesures publiées | π\* = 2 %, rigueur permanente, 120 tours : −1,43 (dépense) et −1,56 (barème) sans taux négatif ; −0,48 et −0,53 à 0 ; −4,73 et −5,11 à 10 %. Sortie d'`outils/rigueur_et_taux_negatif.py`, SHA-256 `d43416ca…`, identique avant et après le mécanisme. Tableaux : spécification, `sec:banque_centrale-conditions` |
| CS-2 | **tenu** | dans les neuf cas de C219 (v) et dans sept témoins, dont trois où une seule condition manque (`tests/invariants/test_bornes_sous_chocs.py`, `947e085`). L'ancien verdict de C219 (v), identité à chaque pas, reste publié : tenu dans les neuf cas. Non vu : des intérêts signés dans E8, qu'un test unitaire juge |
| CS-3 | mesure | plus bas à π\* = 2 % : −33,42 % (TR1), −17,08 % (choc de TR2), −5,78 % (dépense ÷ 2 pendant 12 tours) ; capital / PIB annuel sous TR1 : 1,56, puis 3,70 au tour 1 200 (même outil) |
| J2 | **tenu** | mois et plus bas annoncés égaux aux séries dans les quatre journaux (`tests/unitaires/test_interface.py`, `7f02896`) |
| CP-1 à CP-6, J4 | sans objet | aucun plancher essayé |
| J3 | à juger | branche 7 |

*Annotation du 01/01/2027 (P763 ; #338) : CT-9 rejugé avec le rappel de dette.* Mesures au code du rang 5 de la ligne 26, **visa V1 donné** (P765) (`tests/invariants/test_titres_publics.py`). Le verdict « tenu » ci-dessus reste publié pour le code de `91c70ed`.

| N° | Verdict avec le rappel | Mesure |
|---|---|---|
| CT-9 | **non tenu** | TR7 : 69,73 % de la dépense visée payés au tour 81, 100 % au tour 82. Le rappel abaisse l'impôt quand la dette recule : elle n'est pas éteinte au tour 80 (2,1 % de celle du tour 1), l'État n'a donc pas d'épargne |
| CT-9′ | **tenu** | TR4 : 100 % au tour 131 ; dette éteinte dès le tour 82 ; l'encaisse visée seule n'en aurait payé que 85,5 % |

Les écarts de production et de prix de CT-9, et leurs extrêmes (production +2,57 % au tour 82, puis −1,72 % au tour 96), sont désormais **historiques** : ils valent pour `91c70ed`, sans rappel de dette.

## 10. Historique de la fiche

| Date | Événement | Auteur |
|---|---|---|
| 31/12/2026 | Instruction (P178, P745), avis de `macro` et de `jeu`, relance ciblée, consolidation ; critères proposés avant tout essai | `monnaie` ; `macro` ; `jeu` |
| 31/12/2026 | **Décisions M57 et M58**, P747 à P751 : § 8 rempli, § 9 mis au plan de la feuille de route, critères fermés ; § 1 à § 7 inchangés | mainteneur ; `architect` |
| 01/01/2027 | **Visa V1** (P752) au vu du tableau mesuré de CT-9, publié dans le message de `91c70ed` ; § 9 et en-tête mis à jour, critères inchangés | mainteneur ; `architect` |
| 01/01/2027 | **Visa V2** (P754) au vu du tableau mesuré, publié dans le message de `71f71dd` ; verdicts CT-1 à CT-10 et J1 au § 9.1 ; § 2.5 et § 9 annotés, critères inchangés | mainteneur ; `docwriter` |
| 01/01/2027 | Verdicts CS-1, CS-3 et J2 au § 9.1 ; source du § 3.5 complétée | `docwriter` |
| 01/01/2027 | Verdict CS-2 au § 9.1 | `docwriter` |
| 01/01/2027 | **Décision P763** : CT-9 « non tenu » avec le rappel de dette (#338), CT-9′ ajouté au § 2.2 ; § 5, § 9.1 et en-tête annotés ; ancien verdict gardé | mainteneur ; `architect` |

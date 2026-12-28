# Handoff — claude/documentation-registre-des-regles (28 décembre 2026, fin de branche)

> *Rédigé par la session principale (IA).* État mesuré : tête `d9715a7` (dernier commit avant celui-ci), arbre propre, aucun agent ni commande en arrière-plan.
>
> Batteries : unitaires sur `d9715a7`, 3 385 passés, 2 sautés, 7 échecs attendus ; invariants sur `c61fdf1`, 1 111 passés, 3 sautés, 6 échecs attendus (ensuite, ni `src/` ni `tests/invariants/` ne changent) ; concordance et matrices sans écart. CI de `d9715a7` : les cinq travaux verts, empreintes comprises ; annotations lues, aucune autre que la dépréciation de Node.js 20 (#332). Fable : 0 sur 3.

## 1. Suite prévue

La ligne 20 est terminée ; la fusion de la PR #334 ferme #320 et #319.

**Avant la fusion** : la session sort la PR du brouillon après ce commit, contrôle du handoff et CI faits ; le mainteneur fusionne, par commit de fusion.

**Session suivante**, une fois la PR fusionnée :
1. vérifier que #319 et #320 sont fermées, et aucune autre (67 issues ouvertes attendues) ;
2. point d'étape d'`architect` ;
3. instruire **#317**, fermeture après un choc budgétaire permanent, hors branche : fiche comparative (`macro` pilote, avec `monnaie` et `jeu`), puis décision du mainteneur. Elle précède le cadrage de la version 2 (M40).

## 2. En cours, et pourquoi

Rien d'engagé et non terminé. À savoir :

- **Le registre `docs/regles.md` s'applique dès maintenant** : toute décision du mainteneur est étiquetée *règle* ou *cas*, consignée dans la feuille de route, § 4, et rangée au registre dans le même commit. Sinon `tests/unitaires/test_regles.py` échoue. La dernière décision P reste toujours en tête.
- **Republier une valeur** : l'ancienne va au journal des mesures (annexe C), jamais barrée au corps ; un test le contrôle. Règles : `docs/specification/CONVENTIONS.md`, § 4.5.
- **Piège rencontré pendant #319** : en allégeant une phrase, un chiffre peut perdre l'essai dont il vient (choc, durée, cible, calibration). Aucun outil ne le voit ; seuls les experts l'ont trouvé, une dizaine de fois. Le sondage d'`audit` sur 85 passages n'a plus trouvé qu'un renvoi faux, corrigé ; les passages non relus peuvent en cacher d'autres.
- **Valeurs périmées non signalées** : `macro` les a cherchées dans les sections ménages et investissement seulement. Une autre a été trouvée par hasard dans État et dette. Les autres sections n'ont pas été balayées dans ce but ; #335 ne couvre que les tableaux de restitution.
- **Phrase à vérifier un jour** (relevée par `macro`, non corrigée) : dans « Défauts déclarés » de la section État et dette, des chiffres de maquette (tour 193, −0,153 point) ne disent pas leur calibration.
- **Contrats rangés sans leur numéro** : 111 contrats du registre se retrouvent par leur texte seulement, pas par une recherche de leur numéro P.
- **Session cloud** : les réglages et fiches d'agents modifiés ici ne sont lus que par une session neuve.

## 3. En attente du mainteneur

- **Fusion de la PR #334.**
- **À confirmer** : dans `c61fdf1`, le rapport de la masse salariale à la production marginale (condition C52) passe de 0,8 à 0,625, valeur que donne le test. Il a été trouvé après l'accord sur la liste (P680) et joint par la session. Aucun verdict ne change.
- **Lecture à confirmer** : « Plus de visa d'avance » (P667) et le visa du tableau prédit d'une calibration (P668) ont été donnés ensemble ; le registre fait du second la seule exception au premier. Signalé en séance, sans réponse.
- **Branche distante `claude/bold-maxwell-ptoa7q`** : à supprimer sur GitHub (P663) ; aucun commit absent de `main`.
- **#14** : liste de contournement du ruleset à vérifier sur GitHub.
- **#264** : textes de L. Ball à joindre à une session, hors du dépôt (HTTP 403 du serveur de NBER, encore le 28/12/2026).
- **Au cadrage du J4** : deux points déjà écrits dans la feuille de route, § 2.

Décisions non consignées : aucune (P660 à P681 sont dans la feuille de route, § 4). Issues proposées non créées : aucune.

## 4. Renvois

- **PR #334** : valeurs corrigées, escalades et reprises, choix techniques de la session ; bilan du journal des agents en commentaire.
- **Registre et décisions** : `docs/regles.md`, ADR 0021 ; feuille de route, § 4 ; index des décisions en tête de `docs/feuille-de-route-historique.md`, désormais figé.
- **Séparation** : preuve à `a979bb9` (0 perte, 0 infraction) ; l'outil se relit par `git show a979bb9:outils/separation_journal.py`.
- **« Outils longs »** : premier lancement sur GitHub réussi, six sur six (exécution 52330000381, sur `60cd01d`).
- **Issues** : #335 créée ; #70 et #79 complétées ; #325 garde ses autres points.

## 5. Skills, agents et workflows suggérés

- Après la fusion : `architect` pour le point d'étape.
- #317 : `macro-approfondi` pour la fiche comparative, puis `monnaie-approfondi` et `jeu-approfondi`.

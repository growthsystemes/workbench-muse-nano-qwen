# Analyse des échecs et des traces

**Muse et Nano se trompent surtout en faisant trop. Qwen avec raisonnement se trompe surtout en ne faisant rien.** Une partie des échecs communs vient aussi de WorkBench : certaines références appliquent une règle que la demande n'énonce pas.

> **Complément du 27 décembre.** [Quand faut-il laisser un agent réfléchir davantage ?](raisonnement/README.md) La nouvelle étude compare les changements de verdict à tâche identique, la recherche d’un créneau, l’achèvement des lots et le coût des différents modes. Elle utilise exclusivement les traces publiques et simule une règle de choix du mode avant exécution.

## Sources

| Source | Contenu | Usage |
|---|---|---|
| **Campagne de référence** (25–26 décembre) | Outils appelés, sans leurs arguments ni les textes | Tous les chiffres sur « 530 tâches » |
| **Traces complètes** de campagnes voisines (10–25 décembre) | Raisonnement, arguments et observations | Mécanismes, citations, accord entre modèles |

Les traces complètes portent sur les mêmes tâches et les mêmes modèles, avec des réglages différents : plafond de 4 096 tokens par appel (1 024 pour Qwen sans raisonnement), et température 0,2 avec la consigne d'origine pour Nano et Qwen. Elles comptent 966 essais pour Muse léger, 144 pour Muse fort et 1 590 pour chaque réglage de Nano et de Qwen. Elles expliquent les erreurs, elles ne remplacent pas les scores. Elles ne sont pas publiées dans ce dépôt.

Toute cette analyse a été faite après lecture des résultats. Elle est exploratoire.

## Comment chaque modèle échoue

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/echecs-sombre.svg">
  <img src="../figures/echecs.svg" alt="Nature des échecs par réglage">
</picture>

Campagne de référence, 358 échecs. Le détail par tâche est dans [`echecs.csv`](echecs.csv).

| Catégorie | Muse léger | Muse fort | Nano léger | Nano fort | Qwen avec | Qwen sans |
|---|---:|---:|---:|---:|---:|---:|
| Écrit alors que rien n'était attendu | 11 | 5 | 7 | 7 | 6 | 12 |
| Écritures en trop | 8 | 19 | 22 | 14 | 2 | 7 |
| Rien écrit alors qu'il le fallait | 7 | 7 | 4 | 3 | **24** | 38 |
| Écritures incomplètes | 2 | 2 | 4 | 1 | 1 | **40** |
| Bons outils, données fausses | 9 | 14 | 8 | 11 | 13 | 24 |
| Mauvais outils | 1 | 1 | 2 | 0 | 2 | 2 |
| Pas de réponse finale | 2 | 1 | 2 | 6 | 3 | 4 |
| **Total** | **40** | **49** | **49** | **42** | **51** | **127** |

- **Excès d'action.** Les deux premières lignes pèsent 48 à 59 % des échecs de Muse et de Nano, contre 16 % pour Qwen avec raisonnement. C'est cohérent avec ses 20 modifications erronées, le plus bas total.
- **Défaut d'action.** « Rien écrit » et « incomplet » pèsent 49 % des échecs de Qwen avec raisonnement et 61 % de ceux de Qwen sans raisonnement.

### Nombre d'écritures attendues

| Écritures attendues (tâches) | Muse léger | Muse fort | Nano léger | Nano fort | Qwen avec | Qwen sans |
|---|---:|---:|---:|---:|---:|---:|
| Aucune (93) | 87 % | 95 % | 92 % | 92 % | 94 % | 86 % |
| Une (330) | 95 % | 90 % | 91 % | 93 % | 91 % | 85 % |
| Deux à cinq (91) | 93 % | 92 % | 91 % | 91 % | 91 % | 47 % |
| Six ou plus (16) | 12/16 | 11/16 | 11/16 | 12/16 | 8/16 | **0/16** |

## Des échecs concentrés

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/gabarits-sombre.svg">
  <img src="../figures/gabarits.svg" alt="Réussites sur 10 variantes pour chacun des 53 gabarits et des six réglages">
</picture>

- Dans les cinq réglages proches (tous sauf Qwen sans raisonnement), **5 gabarits sur 53 portent 41 % des 231 échecs**, et 10 en portent 65 %. 15 gabarits n'ont aucun échec.
- Dans les traces complètes de ces cinq réglages, 366 échecs se terminent par une réponse. Dans **148 cas (40 %)**, au moins deux modèles différents ont abouti exactement au même résultat faux sur la même tâche : mêmes écritures, ou même absence d'écriture.

Une erreur identique chez des modèles différents suggère un problème de consigne. Le [code source de WorkBench](https://github.com/olly-styles/WorkBench/tree/49c7dfd00c03d384ec59ea57374f50b766aa5613/scripts/data_generation/task_outcome_generation) le confirme pour trois familles de tâches.

### Trois règles absentes de la demande

| Demande | Lecture courante des modèles | Règle codée dans la référence |
|---|---|---|
| « Si la croissance de A dépasse B » (20 tâches) | Compare la croissance de A à la valeur de B | Compare la croissance de A à la **croissance** de B |
| « La tâche la plus urgente de X » (10 tâches) | Échéance la plus proche parmi les tâches non terminées | Échéance la plus proche **dans le Backlog seulement** |
| « Annule mes réunions de mercredi après 11 h » (10 tâches) | Le jeudi 30 novembre, choisit souvent la veille | Le mercredi **suivant** |

**Exemple.** `multi_domain/135` demande si la croissance de la durée moyenne de session depuis mardi dépasse le nombre de visites. La croissance est de 0,9 % et les visites valent 10. Les modèles n'écrivent rien. La référence crée une tâche, car les visites ont baissé de 47 %. Sur les 20 tâches de ce type, la référence contredit la lecture littérale dans 6 cas, qui concentrent 29 échecs sur 36 essais.

**Effet sur le classement.** Sans ces quatre gabarits, soit 490 tâches :

| Réglage | 530 tâches | 490 tâches |
|---|---:|---:|
| Muse léger | 92,5 % | 94,9 % |
| Nano fort | 92,1 % | 94,1 % |
| Nano léger | 90,8 % | 92,7 % |
| Muse fort | 90,8 % | 92,4 % |
| Qwen avec raisonnement | 90,4 % | 92,0 % |
| Qwen sans raisonnement | 76,0 % | 76,9 % |

Les scores montent d'environ deux points et les conclusions ne changent pas. Le score officiel reste celui des 530 tâches.

## Défauts propres à chaque modèle

### Muse élargit la demande

« Il est en congé, remets au backlog les tâches sur lesquelles il travaille. » Muse déplace aussi les tâches en relecture. Dans les traces complètes, Muse léger échoue sur **12 essais sur 22** pour ce gabarit, contre 0 sur 30 pour Nano léger, Nano fort et Qwen avec raisonnement. Son raisonnement montre l'hésitation :

> « Actively working likely In Progress only. » Puis, la recherche ne renvoyant rien : « Actively = In Progress and In Review? Likely. »

Il modifie alors quatre tâches qu'il ne fallait pas toucher.

### Nano déplace un rendez-vous dont l'heure est imposée

Quand la demande fixe l'heure d'une réunion et que le créneau est pris, un modèle peut choisir une autre heure de lui-même. Dans les traces complètes, la réunion est créée à une autre heure que celle attendue dans 16 essais sur 60 pour Nano léger, 11 sur 60 pour Nano fort, 9 sur 60 pour Qwen avec raisonnement, 6 sur 36 pour Muse léger et 1 sur 60 pour Qwen sans raisonnement.

La consigne du banc contient une phrase sur la recherche du premier créneau libre. Certains essais l'appliquent à tort à une heure imposée. Le modèle l'annonce dans sa réponse, mais après avoir agi.

### Qwen avec raisonnement revient sur une action correcte

Pour « Ajoute ce nouveau prospect », Qwen échoue sur **11 essais sur 30**, contre 1 sur 30 dans chacun des deux réglages de Nano et 0 sur 30 pour Qwen sans raisonnement. Il crée la fiche, vérifie, trouve un homonyme, puis supprime sa fiche ou modifie l'autre. Dans 4 cas il ajoute aussi une note que personne n'a demandée.

> « The previous attempt deleted the newly created record, which was a mistake. »

Dans d'autres cas, il prend « donne à Nadia les clients de Sofia » pour un courriel contenant la liste, au lieu d'une réaffectation dans le CRM.

### Qwen sans raisonnement s'arrête trop tôt

Dans les traces complètes, sur 97 échecs incomplets, **59 s'arrêtent après une seule écriture** alors que plusieurs étaient attendues. Il cherche aussi le prénom du vendeur dans la colonne des clients, ne trouve rien et conclut qu'il n'y a rien à faire. Il lui arrive de demander une confirmation que personne ne peut donner.

## Des signaux d'alerte utilisables

### L'effort dépensé

Réussite dans la campagne de référence, des essais les plus courts aux plus longs (quarts, en tokens générés) :

| Réglage | 1er quart | 2e | 3e | Dernier quart |
|---|---:|---:|---:|---:|
| Muse léger | 99 % | 99 % | 95 % | 76 % |
| Muse fort | 99 % | 97 % | 86 % | 80 % |
| Nano léger | 98 % | 99 % | 92 % | 73 % |
| Nano fort | 100 % | 99 % | 95 % | 73 % |
| Qwen avec raisonnement | 95 % | 96 % | 90 % | 80 % |
| Qwen sans raisonnement | 87 % | 83 % | 74 % | 60 % |

Un essai inhabituellement long est un signal de doute. Avec Nano fort, 10 % des essais consomment 51 % des tokens.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/relecture-sombre.svg">
  <img src="../figures/relecture.svg" alt="Part des échecs trouvés selon la part d’essais relus, des plus longs aux plus courts">
</picture>

**Ce signal ne vient pas seulement de la difficulté de la tâche.** Certaines tâches réussissent avec une graine et échouent avec l'autre. On peut alors comparer deux essais du même réglage sur la même demande :

| Réglage | Tâches aux verdicts opposés | L'essai raté est le plus long |
|---|---:|---:|
| Muse léger | 26 | 21 |
| Muse fort | 33 | 28 |
| Nano léger | 13 | 10 |
| Nano fort | 10 | 9 |
| Qwen avec raisonnement | 27 | 13 |
| Qwen sans raisonnement | 96 | 31 |

Pour Muse et Nano, l'essai raté est le plus long dans 68 cas sur 82. Pour Qwen avec raisonnement, c'est une fois sur deux. Sans raisonnement, l'essai raté est plutôt le plus court, ce qui correspond à ses arrêts prématurés. **Une alerte fondée sur la longueur convient donc à Muse et à Nano, pas à Qwen.**

### La confiance du modèle

Les traces complètes contiennent la probabilité que le modèle attribue à ses propres tokens. Le tableau indique la capacité de chaque signal à distinguer un échec d'une réussite : 0,5 vaut le hasard, 1 une séparation parfaite.

| Signal | Muse léger | Nano léger | Nano fort | Qwen avec |
|---|---:|---:|---:|---:|
| Nombre de tokens générés | 0,84 | 0,91 | 0,95 | 0,71 |
| Nombre de tokens de raisonnement peu probables | 0,85 | 0,90 | 0,94 | 0,71 |
| Probabilité moyenne du raisonnement | 0,71 | 0,46 | 0,45 | 0,65 |

Le nombre de tokens peu probables fait jeu égal avec la longueur, car il augmente avec elle. La probabilité moyenne fait moins bien partout. **Compter les tokens suffit** : conserver les probabilités n'apporte rien ici.

### L'accord entre deux modèles

Dans les traces complètes, on compare les écritures exactes de deux modèles sur la même tâche et la même graine :

| Modèle suivi, comparé à | Accord | Réussite si accord | Réussite si désaccord | Erreurs du modèle suivi signalées |
|---|---:|---:|---:|---:|
| Muse léger, Nano léger | 86 % | 97,3 % | 60 % | 71 % |
| Muse léger, Qwen avec raisonnement | 86 % | 97,7 % | 57 % | 75 % |
| Muse léger, Muse léger rejoué (193 paires) | 91 % | 93,1 % | 61 % | 37 % |
| Nano léger, Qwen avec raisonnement | 85 % | 98,5 % | 56 % | 83 % |
| Nano léger, Nano léger rejoué (530 paires) | 91 % | 96,3 % | 45 % | 60 % |

Un second modèle repère plus d'erreurs qu'une seconde exécution du même modèle : 71 à 75 % contre 37 % pour Muse, 83 % contre 60 % pour Nano. Les effectifs diffèrent, l'ampleur exacte de l'avantage reste donc incertaine. Ce contrôle demanderait de comparer les actions **avant** de les exécuter, ce que ce banc n'a pas testé.

### Le doute exprimé

Dans les traces complètes, le raisonnement évoque parfois le correcteur ou la réponse attendue. Pour Nano léger, c'est le cas de 21 % des essais, qui réussissent à 70 % contre 98 % pour les autres. Pour Qwen avec raisonnement, 19 % des essais, à 77 % contre 95 %. Pour Muse léger, 3 % des essais, à 46 % contre 94 %. Le modèle sait souvent que la demande est ambiguë, mais il tranche sans le dire.

## Le format des appels

Le banc demande au modèle d'écrire ses appels d'outils en texte, sous la forme `CALL: {…}`. Muse et Nano s'y tiennent presque toujours : 6 essais sur 3 564 contiennent une erreur de format. Qwen en commet dans 154 essais sur 2 644.

- **Une cause identifiée.** Le serveur a reconnu 56 réponses de Qwen comme des appels dans son format natif, que le banc ne lit pas. Dans les traces complètes, le raisonnement annonce alors un appel et la réponse arrive vide.
- **Peu d'effet avec raisonnement.** 89 des 96 essais concernés réussissent quand même.
- **Un effet possible sans raisonnement.** 23 des 58 essais concernés réussissent. Même si les 35 autres avaient tous réussi, Qwen sans raisonnement gagnerait moins de 3 points : le format n'explique pas son retard.

Un banc utilisant les appels natifs serait plus proche de l'usage réel de Qwen. Il n'a pas été testé.

## Le déroulement des essais

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/couloirs-sombre.svg">
  <img src="../figures/couloirs.svg" alt="Les essais des dix premières minutes sur les 15 places, pour chaque modèle">
</picture>

Les essais en raisonnement fort occupent l'essentiel des places. Les essais légers se glissent entre eux, et leur durée dépend donc aussi de cette charge.

## Ce que cela implique pour un agent réel

1. **Définir les mots métier dans la consigne** : « urgent », « en cours », « mercredi ». C'est là que les trois modèles se trompent ensemble.
2. **Faire confirmer avant d'agir** quand le modèle s'écarte de la demande, par exemple s'il change une heure imposée.
3. **Contrôler les écritures en série.** Au-delà de cinq écritures, aucun réglage ne dépasse 12 réussites sur 16.
4. **Comparer deux modèles différents** pour les actions sensibles, et faire relire les désaccords.
5. **Relire d'abord les essais les plus longs** avec Muse et Nano.
6. **Choisir selon le risque** : Muse léger pour la vitesse, Qwen avec raisonnement quand une action en trop coûte plus cher qu'une action oubliée.

Ces recommandations découlent des observations. Leur effet n'a pas été mesuré.

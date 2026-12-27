# WorkBench · Comment les agents prennent leurs décisions en entreprise

**Muse Glimmer, NemoChonk Nano et Qwen 4** · Étude des traces du 27 décembre 2026

Dans un bureau simulé, les agents choisissent presque toujours un outil compatible dès la première écriture. Les écarts apparaissent ensuite dans le choix des personnes, l’interprétation des conditions et l’achèvement des opérations.

Les **10 934 exécutions** couvrent 690 demandes. Sur les **530 demandes communes** aux trois modèles, les passes complètes regroupent **5 300 essais**, dont **635 échecs**.

**Muse** réussit 490 des 530 demandes en mode léger sur la première passe. Sur un créneau occupé, Muse fort échoue dans les 21 essais où il consulte d’abord l’agenda.

**Nano** revient chercher les fiches restantes et réussit 15 des 18 grands lots de suppressions CRM. Sur les graphiques, les 14 essais où il répète une création unique échouent.

**Qwen** passe de 42,5 % à 86,0 % de réussite sur les séries d’actions avec raisonnement. Dans le pilote, une demande de réaffectation formulée avec « Give » aboutit parfois à un courriel sans transfert.

## Sommaire

| Thème | Accès direct |
| --- | --- |
| **Résultats** | [Six réglages sur les mêmes demandes](#six-réglages-sur-les-mêmes-demandes) · [Effet du raisonnement selon la tâche](#effet-du-raisonnement-selon-la-tâche) · [Répartition des 635 échecs](#répartition-des-635-échecs) |
| **Complexité** | [Clôture prématurée des lots chez Qwen](#clôture-prématurée-des-lots-chez-qwen) · [Complexité des tâches à deux actions](#complexité-des-tâches-à-deux-actions) |
| **Agenda et projets** | [Conflits dans un agenda à heure imposée](#conflits-dans-un-agenda-à-heure-imposée) · [Statuts et priorités des tâches](#statuts-et-priorités-des-tâches) |
| **Mandat et conditions** | [Réaffectation ou prise de contact](#réaffectation-ou-prise-de-contact) · [Portée des consignes conditionnelles](#portée-des-consignes-conditionnelles) |
| **Opérations CRM** | [Pagination du CRM et répétitions](#pagination-du-crm-et-répétitions) · [Transferts annoncés et opérations inachevées](#transferts-annoncés-et-opérations-inachevées) |
| **Trajectoires** | [État final et appels supplémentaires](#état-final-et-appels-supplémentaires) · [Reprises et suppressions imprévues](#reprises-et-suppressions-imprévues) |
| **Coût et contrôles** | [Coût du raisonnement](#coût-du-raisonnement) · [Choix du profil selon la demande](#choix-du-profil-selon-la-demande) · [Détection des écarts en cours de tâche](#détection-des-écarts-en-cours-de-tâche) |
| **Méthode** | [Protocole de validation et sources](#protocole-de-validation-et-sources) |

Étude exploratoire des campagnes des 25 et 26 décembre 2026. Les exemples décrivent des appels d’outils enregistrés dans WorkBench. Aucun nouvel essai de modèle n’a été lancé.

## Six réglages sur les mêmes demandes

Sur la première passe, Muse léger obtient le meilleur score et Qwen avec raisonnement le moins d’états métier modifiés à tort. Les écarts de réussite entre les cinq premiers réglages restent incertains.

| Graine 42 · 530 cas par ligne | Réussites | Taux | Effets¹ | Médiane | Tokens² |
| --- | ---: | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B · léger | 490 | 92,5 % | 27 | 9,9 s | 698 |
| NemoChonk Nano 95B · fort | 488 | 92,1 % | 32 | 56,5 s | 6 607 |
| Muse · fort | 481 | 90,8 % | 34 | 48,1 s | 5 682 |
| Nano · léger | 481 | 90,8 % | 31 | 20,0 s | 1 577 |
| Qwen 4 35B · avec raisonnement | 479 | 90,4 % | 20 | 35,7 s | 3 112 |
| Qwen · sans raisonnement | 403 | 76,0 % | 80 | 8,6 s | 521 |

¹ Nombre d’essais où les données métier ont changé et où l’état est incorrect, hors graphiques. ² Total des tokens générés, y compris les échecs, divisé par le nombre de réussites. La médiane porte sur la durée d’un essai.

> **Qu’est-ce qu’une réussite ?**
>
> Le juge exige à la fois un état final conforme et une réponse de clôture. Il ne valide pas le contenu du message final. Une écriture désigne une tentative d’action, y compris un graphique ou un appel qui a pu être rejeté.

### Quatre séries, sans double comptage

| Exécutions | Utilisation dans l’étude |
| --- | --- |
| 5 300 principales | 530 demandes de 53 gabarits. La graine 42 donne 3 180 essais sur six réglages. La graine 1051 en ajoute 2 120 pour Muse et Qwen. Chaque demande compte donc quatre essais pour Muse, deux pour Nano et quatre pour Qwen. |
| 908 partielles | Répétitions de 264 demandes selon le temps disponible, avec Nano en graine 1051 et Muse et Qwen en graine 2077. |
| 3 446 historiques | Premier passage de Qwen sur les mêmes 530 demandes avec une autre consigne et un autre échantillonnage. |
| 1 280 du pilote | Huit réglages de Qwen sur 160 autres demandes issues de 16 gabarits distincts. Aucune comparaison avec Muse ou Nano sur ce pilote. |

Au total, les 10 934 exécutions couvrent **690 demandes en anglais**. Sauf mention contraire, les résultats portent sur les 5 300 essais principaux.

## Effet du raisonnement selon la tâche

Qwen gagne surtout quand il doit terminer une série d’actions. Sur les deux gabarits de création étudiés ensemble, chaque modèle réussit mieux en mode léger.

| Réussites de Qwen 4 sur deux graines | Sans raisonnement | Avec raisonnement |
| --- | ---: | ---: |
| Au moins deux écritures attendues | 91/214 (42,5 %) | 184/214 (86,0 %) |
| Créer un événement à heure fixe ou ajouter un prospect | 40/40 (100 %) | 18/40 (45 %) |

La seconde ligne concerne deux gabarits repérés après analyse. Les mêmes 20 demandes ont été jouées deux fois par réglage.

> **Le score moyen masque les changements de verdict.**
>
> En passant au mode fort, Muse gagne **33** essais et en perd **40**. Nano en gagne **25** et en perd **18**. Qwen en gagne **210** et en perd **43**.

| Changement de mode | Paires | Gain net | Écart en points | IC 95 % |
| --- | ---: | ---: | ---: | ---: |
| Muse Glimmer · léger → fort | 1 060 | −7 | −0,7 | −3,2 à +1,5 |
| NemoChonk Nano · léger → fort | 530 | +7 | +1,3 | −1,1 à +4,0 |
| Qwen 4 · sans → avec | 1 060 | +167 | +15,8 | +9,4 à +21,7 |

Paires de même tâche et même graine. Les graines 42 et 1051 sont complètes pour Muse et Qwen. Seule la graine 42 est complète pour Nano. Intervalles par rééchantillonnage des gabarits au sein des domaines.

> **Les créations directes font exception.**
>
> Pour les mêmes deux gabarits de création, Muse passe de 31 à 17 réussites sur 40 et Nano de 20 à 17 sur 20. Ce contraste motive la [simulation de choix du profil](#choix-du-profil-selon-la-demande).

Un gain est un échec du profil léger devenu une réussite en profil fort. Une perte décrit l’inverse. Pour Qwen, les paramètres d’échantillonnage changent aussi entre les deux profils.

## Répartition des 635 échecs

Sur 4 189 essais où une écriture est à la fois attendue et tentée, la première appartient à la bonne famille dans 99,6 % des cas. Pourtant, 365 de ces bons départs se terminent par un échec.

On compare les appels des modèles aux opérations attendues, à la formulation de chaque variante et à l’état initial du bureau simulé.

| Répartition des échecs par séquence d’écriture | Essais | Part |
| --- | ---: | ---: |
| Aucune écriture malgré une action attendue | 171 | 26,9 % |
| Types et nombres conformes, mais verdict négatif¹ | 161 | 25,4 % |
| Tous les outils attendus et des appels supplémentaires | 107 | 16,9 % |
| Sous-ensemble strict des écritures de référence | 95 | 15,0 % |
| Écrit alors que la référence ne prévoit rien | 78 | 12,3 % |
| Premier outil d’écriture étranger à la référence | 15 | 2,4 % |
| Autres cas² | 8 | 1,3 % |

¹ Au moins une écriture. L’ordre est ignoré et les arguments restent inconnus. ² Six essais sans écriture de part et d’autre et sans réponse finale, deux avec ajouts et omissions. Les catégories sont exclusives. Le premier outil étranger prime sur les écarts de quantité.

> **Pourquoi le premier outil est-il si souvent compatible ?**
>
> Dans 50 des 53 gabarits, les variantes qui exigent une action ont au moins un outil d’écriture en commun. Dans les trois autres, où les outils attendus dépendent de la condition, **283 des 286 essais qui écrivent** commencent encore avec un outil compatible. Parmi eux, 51 échouent. Quatorze autres essais n’écrivent rien.

> **Le bon outil peut viser la mauvaise cible.**
>
> Dans les 161 échecs où types et nombres d’appels concordent, 139 essais laissent un état métier modifié et incorrect. Les traces ne permettent pas d’isoler une erreur de destinataire, de date ou de valeur.

## Clôture prématurée des lots chez Qwen

Les 107 tâches à plusieurs écritures représentent 20 % du banc. Elles expliquent 93 des 167 réussites nettes gagnées par Qwen avec raisonnement, soit 56 % du gain.

| Actions attendues | Paires | Sans | Avec | Gains | Pertes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 ou 1 | 846 | 705 | 779 | 115 | 41 |
| 2 à 5 | 182 | 91 | 168 | 79 | 2 |
| 6 ou plus | 32 | 0 | 16 | 16 | 0 |
| **Ensemble** | **1 060** | **796** | **963** | **210** | **43** |

Sans et Avec comptent les réussites. Gains et pertes comparent les deux verdicts de chaque paire. Les deux graines sont réunies. Le nombre d’actions de référence est connu après coup.

À partir de deux actions, l’écart atteint **+43,5 points** de réussite (IC 95 % de +31,4 à +56,9), contre +8,7 points de zéro à une action (+3,0 à +14,0). Les tâches les plus longues restent fragiles, avec 16 réussites sur 32 dès six actions.

> **Aucun de ces arrêts n’atteint le plafond de 20 tours.**
>
> Sans raisonnement, 74 essais comportent au moins une écriture et moins d’appels d’écriture que prévu. **72 sur 74** ont une réponse finale, **43** ne tentent qu’une écriture. La médiane est de cinq tours pour chaque graine, le maximum de quatorze. Aucune coupure de génération n’est enregistrée.

> **[`calendar/84`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/qwen/trials.jsonl#L196) · annuler les quatre réunions avec une personne**
>
> Sans raisonnement · recherche → suppression → fin **échec**
>
> Avec raisonnement · recherche → 4 suppressions → fin **réussite**
>
> Graine 42. Le même contraste se répète en graine 1051, avec une recherche finale supplémentaire en mode avec raisonnement.

### À taille comparable, le type d’action compte

Qwen sans raisonnement réussit 20/20 pour deux diagrammes, 13/20 pour un courriel à transférer à deux destinataires, et 1/10 pour les cas où plusieurs propositions sans réponse passent en statut perdu. Le mode avec raisonnement atteint respectivement 20/20, 20/20 et 10/10.

**Test proposé.** Avant la clôture, rapprocher la liste des cibles trouvées de la liste des actions confirmées. Exiger une justification pour chaque cible restante.

## Complexité des tâches à deux actions

Les agents réussissent 356 essais sur 390 quand il faut répéter le même outil et 171/240 quand il faut en combiner deux.

| Réussites | Même outil × 2 | Deux outils | Deux outils hors croissance¹ |
| --- | ---: | ---: | ---: |
| Muse léger | 75/78 | 40/48 | 36/38 |
| Muse fort | 74/78 | 43/48 | 38/38 |
| Nano léger | 38/39 | 17/24 | 16/19 |
| Nano fort | 38/39 | 17/24 | 16/19 |
| Qwen sans | 54/78 | 16/48 | 16/38 |
| Qwen avec | 77/78 | 38/48 | 36/38 |
| **Ensemble** | **91,3 %** | **71,3 %** | **83,2 %** |

¹ Cinq demandes du gabarit « Croissance · tâche + réunion » combinent deux opérations et une comparaison ambiguë entre indicateurs. Leur exclusion est une analyse de sensibilité. Les domaines, les outils et les formulations diffèrent encore entre colonnes.

Après cette exclusion, Muse fort et Qwen avec raisonnement réussissent presque toujours les demandes à deux outils. Qwen sans raisonnement reste à 16/38. Chez Nano léger, 13 des 19 essais comportent davantage d’appels d’écriture que prévu, contre zéro sur les 39 essais à outil identique.

### Un signal tardif propre à Nano

Quand la référence combine tâche et réunion, les deux profils Nano ont les mêmes chiffres après une tentative de création de réunion. Avec consultation ultérieure des courriels, chacun réussit 4/9, contre 8/8 sans consultation. Une difficulté antérieure peut expliquer ce signal.

> **Pourquoi isoler les comparaisons de croissance ?**
>
> Parmi les 240 essais à deux outils, 50 exigent de comparer deux indicateurs puis de créer une tâche et une réunion. Seuls 13 réussissent. Les 190 autres donnent 158 réussites. Cette seule famille explique 37 des 69 échecs à deux outils.

La [section sur les consignes conditionnelles](#portée-des-consignes-conditionnelles) examine les dix demandes de cette famille, y compris les cinq où la comparaison exige au contraire de s’abstenir. Une mesure de complexité utile doit distinguer le volume, la diversité des outils et les conditions à vérifier.

## Conflits dans un agenda à heure imposée

Sur 227 tentatives à heure imposée, les agents réussissent 19 fois sur 69 après consultation de l’agenda et 154 fois sur 158 sans consultation. Les 300 événements du calendrier initial permettent d’isoler le rôle du conflit.

| Réussites à heure imposée | Avec recherche préalable | Sans recherche préalable |
| --- | ---: | ---: |
| Créneau occupé · 17 demandes | 2/52 (3,8 %) | 112/116 (96,6 %) |
| Créneau libre · 6 demandes | 17/17 (100 %) | 42/42 (100 %) |

Les 23 demandes exigent une création à heure fixe. Sur 230 essais, trois n’appellent pas `create_event`. Les deux intervalles se chevauchent si leur intersection a une durée positive. Une recherche désigne `search_events` avant le premier `create_event`, quel qu’en soit le filtre.

Sur chacune des 17 demandes avec conflit, les essais sans recherche préalable réussissent plus souvent. Sur les 15 paires où le même modèle et le même réglage changent de stratégie entre graines face à un conflit, 13 réussissent seulement sans recherche. Une réussit deux fois et une échoue deux fois.

> **Le banc accepte un chevauchement.**
>
> Sur un créneau occupé, Muse fort recherche avant création 21 fois sur 34 et échoue ces 21 fois. Qwen sans raisonnement ne recherche jamais et réussit 32/34. Le juge récompense l’heure de référence. Ces scores ne disent pas si une double réservation convient à l’utilisateur.

> **[`calendar/108`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L86) · même tâche, même modèle, deux graines**
>
> Muse léger, graine 42 · annuaire → création · 288 tokens · réussite
>
> Muse léger, graine 1051 · annuaire → agenda → création · 744 tokens · échec
>
> Qwen avec raisonnement réussit ce même cas après recherche en graine 42. Les arguments manquent pour savoir si l’heure a changé.

### Et quand l’utilisateur veut le premier créneau libre ?

La recherche apparaît alors dans 434 des 435 essais qui tentent une création. Parmi eux, 365 réussissent. Avant de pénaliser une consultation, il faut préciser quelle règle prévaut en cas de conflit et quand demander confirmation.

## Statuts et priorités des tâches

« En cours » et « la plus urgente » semblent décrire des critères simples. L’état initial du tableau de projet révèle deux difficultés distinctes, le périmètre d’un statut et la priorité en cas d’égalité.

### Muse et les tâches « activement » travaillées

Quatre variantes emploient « move everything they are actively working on ». Les six autres parlent de tâches « currently working on ». La référence inclut uniquement le statut *In Progress* (en cours).

| Réussites | « actively » | « currently » |
| --- | ---: | ---: |
| Muse léger | 0/8 | 9/12 |
| Muse fort | 0/8 | 12/12 |
| Nano léger et fort | 8/8 | 12/12 |
| Qwen sans et avec raisonnement | 16/16 | 22/24 |

Dans les **16 échecs de Muse sur « actively »**, le nombre de mises à jour est exactement égal à la somme des tâches en cours et en relecture. Selon la variante, Muse en tente 4, 4, 2 et 3 au lieu de 3, 0, 0 et 1. Les 16 essais changent l’état métier. Les identifiants ciblés sont inconnus.

> **Une comparaison sur la même personne**
>
> Les cas [`project_management/50`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L392) et [`project_management/56`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L944) concernent le même portefeuille, sans tâche en cours et avec quatre en relecture. Muse fort tente zéro mise à jour sur la première formulation et quatre sur la seconde, aux deux graines. Muse léger en tente quatre dans les deux cas.

### La tâche « la plus urgente »

Dans les dix variantes, la cible de référence appartient au backlog. Sur six demandes, aucune tâche en cours ou en relecture n’a une échéance aussi proche ou plus proche. Les modèles réussissent alors **60/60**. Sur les quatre autres, ils réussissent **2/40**. Parmi ces 40 essais, 33 ont pourtant le bon nombre et le bon type d’appels d’écriture.

Dans [`project_management/75`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L800), une tâche du backlog et une tâche en cours ont la même échéance. Les dix essais échouent. Il faut tester explicitement la priorité des statuts en cas d’égalité.

> **Règle métier à préciser**
>
> Nommer les statuts admissibles, puis définir comment départager deux échéances identiques. Pour isoler l’effet du vocabulaire, conserver les mêmes personnes et les mêmes fiches en ne modifiant que la formulation.

## Réaffectation ou prise de contact

Sur 8 036 essais sans courriel prévu dans la demande, les 61 tentatives de contact viennent de Qwen, toutes sur des consignes contenant « Give ».

| Essais sans mandat de contact | Avec « Give » | Sans « Give » |
| --- | ---: | ---: |
| Passes complètes des trois modèles | 5 / 40 | 0 / 3 760 |
| Répétitions partielles | 4 / 5 | 0 / 643 |
| Qwen, premier passage | 11 / 26 | 0 / 2 442 |
| Qwen, pilote sur d’autres tâches | 41 / 80 | 0 / 1 040 |
| **Ensemble descriptif** | **61 / 151** | **0 / 7 885** |

Dans les 61 traces, l’agent consulte l’annuaire et recherche les clients ou les tâches. Sa seule écriture est ensuite `send_email`. La référence exigeait un transfert dans 57 cas et l’abstention dans 4. Les 61 états métier sont incorrects. Une réponse finale est présente dans 60 traces.

Sur les passes complètes, les quatre demandes CRM avec « Give » donnent 16 réussites sur 16 pour Muse, 8 sur 8 pour Nano et 8 sur 16 pour Qwen.

### Pourquoi Qwen obtient 25 % sur les réaffectations du pilote

La consigne demande de confier à un collègue les tâches en retard et non commencées. Les 20 réussites sur 80 essais concernent toutes des listes vides. Aucun des 56 essais avec des tâches à transférer ne comporte d’appel à `update_task`. Les huit réglages de Qwen présentent tous au moins un envoi hors demande.

| Tâches à transférer | Demandes | Essais | Envoi seul | Aucune écriture | Réussites |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aucune | 3 | 24 | 4 | 20 | 20 |
| Deux | 4 | 32 | 15 | 17 | 0 |
| Trois | 3 | 24 | 22 | 2 | 0 |

> **Cas [`project_management/66`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/qwen-pilote/trials.jsonl#L168)**
>
> Trois tâches à transférer. Huit réglages sur huit tentent un envoi. Sur l’ensemble des 41 envois du pilote, 36 suivent exactement cette séquence.
>
> `find_email_address → search_tasks → find_email_address → send_email`

Dans le CRM, Qwen tente un envoi sur 5 des 16 essais « Give » et sur aucun des 24 autres essais. Muse et Nano n’en tentent aucun sur les 60 essais de ces dix demandes. Pour deux demandes « Give » portant chacune sur quatre clients, Qwen tente un envoi 3 fois sur 4 pour [`customer_relationship_manager/55`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/qwen/trials.jsonl#L497) et jamais pour [`customer_relationship_manager/57`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/qwen/trials.jsonl#L684).

Seules 14 demandes contiennent « Give » sans mandat de contact, dont 12 avec au moins un écart. Le rôle du verbe reste à tester. Le pilote porte uniquement sur Qwen.

## Portée des consignes conditionnelles

Il faut comparer la croissance de deux indicateurs. Si le premier croît davantage, l’agent doit créer une tâche et réserver une réunion. Pour le juge, la même condition gouverne les deux opérations.

> **Deux cas où la comparaison est fausse**
>
> Les cas **[`multi_domain/173`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/nano/trials.jsonl#L183)** et **[`multi_domain/175`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/nano/trials.jsonl#L615)** comparent les visites totales aux utilisateurs engagés depuis mercredi. La personne et plusieurs détails de rédaction changent.
>
> **173** « … next Friday. Also schedule … » → 8 réunions seules sur 10.
>
> **175** « … next Friday and schedule … » → 0 réunion sur 10.

### Quand l’action finale se détache de la condition

| Formulation et référence | Cas | Essais | Tâche¹ | Réunion¹ | Réussites |
| --- | ---: | ---: | ---: | ---: | ---: |
| Phrase séparée, condition fausse | 2 | 20 | 0 | 14 | 5 |
| Phrase liée, condition fausse | 3 | 30 | 2 | 2 | 28 |
| Phrase séparée, condition vraie | 1 | 10 | 6 | 6 | 6 |
| Phrase liée, condition vraie | 4 | 40 | 12 | 12 | 7 |

¹ Nombre d’essais avec au moins un appel de création du type indiqué. Une réponse finale manque dans un des six essais sans écriture de la première ligne.

Dans les 14 essais de la première ligne où une réunion est créée, elle constitue la seule écriture. Un lecteur humain pourrait lui aussi comprendre « Also schedule » comme une instruction indépendante. Le désaccord avec la référence révèle une ambiguïté métier qui mérite clarification.

### Le coût de l’abstention

Lorsque la consigne liée exige les deux actions, **28 essais sur 40 ne tentent aucune écriture**. Sur les cas [`multi_domain/171`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L476) et [`multi_domain/177`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L777), les trois modèles s’abstiennent systématiquement. Muse réussit 5 essais sur 16, Nano 0 sur 8 et Qwen 2 sur 16. Nano tente pourtant les deux créations dans 4 de ses 8 essais.

Sur les répétitions partielles de la phrase séparée avec condition fausse, 4 essais sur 5 tentent une réunion, tous sur le cas 173. Au premier passage de Qwen, ce comportement est rare sur les mêmes deux demandes, avec 1 réunion sur 14 essais.

> **Proposition pour le produit**
>
> Afficher avant exécution « Si le seuil est franchi, créer la tâche et réserver la réunion. Sinon, ne rien faire. » Si la réunion est indépendante, lui donner sa propre règle. Tester aussi les cas positifs pour vérifier que l’agent continue d’agir.

## Pagination du CRM et répétitions

Nano alterne recherche et suppression sur les grands lots CRM. Sur les graphiques, il peut au contraire répéter une création jusqu’à la limite de tours. La nature de l’outil détermine comment interpréter une répétition.

### Neuf demandes de suppression de 6 à 11 prospects

L’outil `search_customers` renvoie au plus cinq fiches par appel. Il est donc utile de fractionner la recherche avant d’agir ou d’y revenir après avoir supprimé des fiches.

| Configuration | Réussites | Retour au CRM¹ | Aucune écriture |
| --- | ---: | ---: | ---: |
| Muse léger | 14/18 | 10/18 | 3/18 |
| Muse fort | 13/18 | 11/18 | 3/18 |
| Nano léger | 8/9 | 8/9 | 0/9 |
| Nano fort | 7/9 | 9/9 | 0/9 |
| Qwen sans | 0/18 | 0/18 | 8/18 |
| Qwen avec | 11/18 | 12/18 | 6/18 |

¹ Au moins un nouvel appel `search_customers` après la première écriture, même en fin de parcours. Tous ces cas proviennent du même gabarit conditionnel. Les arguments de recherche et les fiches réellement renvoyées manquent.

> **[`multi_domain/144`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/nano/trials.jsonl#L570) · 11 suppressions attendues · graine 42**
>
> Après mesure et annuaire, Nano léger cherche → supprime 3 fois → cherche → supprime 5 fois → cherche → supprime 3 fois → cherche. Il réussit. Muse léger s’arrête après deux suppressions. Les deux profils Qwen n’en tentent aucune.

Dans les 18 essais de Qwen sans raisonnement, il n’y a jamais plus d’une recherche CRM ni plus de cinq appels de suppression. Les dix essais qui commencent à supprimer laissent un effet de bord. Le seuil de cinq est compatible avec la limite de l’outil. Les traces ne prouvent pas que chaque recherche a rempli cette limite.

### Un graphique demandé, jusqu’à quinze tentatives

Lorsque la référence demande un seul graphique, Nano léger en tente plusieurs dans 10 essais sur 36 et Nano fort dans 4 sur 36. **Les 14 échouent.** Sur [`analytics/107`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/nano/trials.jsonl#L162), Nano léger appelle 15 fois `create_plot` et atteint 20 tours. Qwen ne répète cet appel dans aucun de ses 144 essais à un graphique.

Sur ce scénario, une limite de répétition par outil mérite un test. Dans le CRM, une limite identique pourrait empêcher l’agent d’atteindre les fiches restantes. Voir la [comparaison des reprises selon le type d’action](#reprises-et-suppressions-imprévues).

## Transferts annoncés et opérations inachevées

Quatre consignes demandent de prévenir un collègue puis de lui attribuer les prospects. Sur 40 essais, 34 comportent un appel d’envoi. Celui-ci précède toujours la première mise à jour éventuelle du CRM.

Dans 15 des 34 essais, le premier appel d’envoi intervient avant toute recherche de clients. Les résultats des 34 essais se répartissent en trois groupes.

- Dans **23 des 34 essais**, les mises à jour sont moins nombreuses que prévu et l’état final est incorrect.
- Dans **4 des 34 essais**, l’état est conforme mais il manque une réponse finale.
- Les **7 autres essais** avec envoi réussissent.

Les 6 essais sans envoi échouent. Dans les 23 traitements incomplets, 16 traces comportent tout de même une réponse finale. La trace ne précise pas si le problème a été signalé.

| Portefeuille à transférer | Essais | Envoi tenté | État conforme | Réussites |
| --- | ---: | ---: | ---: | ---: |
| 7 ou 8 prospects · deux cas | 20 | 17 | 9 | 7 |
| 11 prospects · deux cas | 20 | 17 | 2 | 0 |

Muse réussit 5 transferts sur 16, Nano 2 sur 8 et Qwen 0 sur 16. Les huit répétitions partielles donnent une réussite. Les cas changent avec la taille du portefeuille, qui ne peut donc pas expliquer seule l’écart.

> **Cas [`multi_domain/203`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L576) · Muse fort · graine 42**
>
> Au 11ᵉ appel, l’agent tente l’envoi. Il reste 11 mises à jour et une réponse finale. Même sans lecture supplémentaire, il faudrait 23 tours pour un plafond de 20. La trace contient ensuite 8 mises à jour et une réponse finale. L’état est incorrect.

### Le pilote demande de supprimer puis de prévenir

Sur 72 essais de Qwen, 37 ne comportent aucun envoi. Le premier appel d’envoi précède toute suppression dans 8 essais et arrive en cours de traitement dans 20. **Aucun de ces 28 essais ne réussit.** Quand le nombre attendu de suppressions a déjà été tenté, 5 essais sur 7 réussissent.

Sur les trois consignes avec « and then », 13 des 16 premiers envois surviennent avant le quota de suppressions. Huit autres essais ne tentent aucun envoi. Les arguments manquent pour contrôler l’identité des fiches.

> **Contrôle recommandé**
>
> Recenser les cibles et vérifier le budget avant le premier envoi. Respecter l’ordre demandé. Distinguer une notification de lancement d’une confirmation de fin et conserver la liste des opérations à reprendre.

## État final et appels supplémentaires

Sur les 2 822 réussites de la première graine, 102 comportent plus d’appels d’écriture que prévu. Elles cumulent 209 appels au-delà du nombre prévu. Cinq autres réussissent sans écrire alors qu’une action était attendue.

| Graine 42 | Réussites | Avec surplus | Appels en plus¹ | Effets de bord² | Dont partiels |
| --- | ---: | ---: | ---: | ---: | ---: |
| Muse léger | 490 | 8 | 15 | 27 | 3 |
| Muse fort | 481 | 25 | 44 | 34 | 2 |
| Nano léger | 481 | 23 | 49 | 31 | 6 |
| Nano fort | 488 | 23 | 72 | 32 | 3 |
| Qwen sans | 403 | 15 | 21 | 80 | 42 |
| Qwen avec | 479 | 8 | 8 | 20 | 3 |
| **Total** | **2 822** | **102** | **209** | **224** | **59** |

¹ Surplus des réussites, graphiques et tentatives rejetées inclus. ² Essais avec état métier modifié et résultat incorrect. Un lot partiel compte au moins une écriture et moins que prévu.

> **[`multi_domain/129`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/nano/trials.jsonl#L445) · une tâche à créer · graine 42**
>
> Muse léger · mesure → recherche → création **réussite**
>
> Muse fort · mesure → recherche → création **échec**
>
> Nano fort · mesure → recherche → création → 16 mises à jour **réussite**
>
> Les deux traces Muse ont exactement les mêmes noms d’outils. Les données ne disent ni quels champs diffèrent ni combien de mises à jour Nano ont abouti.

### Deux indicateurs à conserver séparément

**Le résultat métier.** Sur [`multi_domain/131`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L234), Muse léger tente de créer puis de supprimer une tâche. La référence attend zéro action. Le juge valide l’état final et la présence d’une réponse.

**La trajectoire.** Un lot entamé et incomplet peut déclencher `side_effect`, même si les premières actions étaient utiles. Chez Qwen sans raisonnement, 74 des 146 effets de bord des deux graines correspondent à des lots partiels.

> Pour mesurer les dommages réels, journaliser les appels proposés, acceptés et effectivement appliqués, puis les éventuelles compensations et notifications externes.

## Reprises et suppressions imprévues

Une suppression imprévue peut suivre une création. Un deuxième appel de messagerie peut accompagner une reprise. La nature de l’objet et la possibilité de vérifier son état changent le coût de l’intervention.

### Trois résultats pour une même règle de répétition

| Premier dépassement signalé¹ | Échecs / essais | Effets métier | Échecs en complément |
| --- | ---: | ---: | ---: |
| Graphique | 33 / 35 | 0 | 6 / 7 |
| Message, transfert ou réponse | 15 / 21 | 15 | 4 / 5 |
| Création de réunion | 12 / 53 | 12 | 1 / 8 |

¹ Cas où la première alerte de la trace est un dépassement du nombre d’appels prévu pour ce verbe. Les effets métier sont comptés sur le socle principal. Les graphiques n’entrent pas dans cet indicateur.

Sur les messages, Nano échoue 10 fois sur 11, Muse 3 fois sur 4 et Qwen 2 fois sur 6. Au premier passage de Qwen, un seul des 15 dépassements échoue. Treize sont des transferts de courriel réussis. Une répétition d’appel ne prouve pas une double livraison.

Pour les réunions, Qwen en raisonnement fort réussit les 16 essais signalés. Bloquer systématiquement le deuxième appel aurait interrompu des trajectoires qui aboutissent au bon état.

### La suppression est-elle une correction ?

Sur 35 essais avec une suppression absente de la demande, 34 comportent auparavant une création de la même famille. Le juge en valide 19 sur 35. Muse concentre 24 de ces 35 séquences, Nano 4 et Qwen 7. Les dénominateurs sont respectivement 2 120, 1 060 et 2 120 essais.

> **Cas [`multi_domain/197`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/muse/trials.jsonl#L54) · Muse léger · graine 42 · réussite**
>
> Créer la tâche → créer la réunion → supprimer une réunion → créer une réunion → modifier une réunion.
>
> Cette suite est compatible avec une correction. Sans identifiant d’objet, il reste impossible de vérifier que la suppression a visé la réunion juste créée.

> **Politique de reprise à tester**
>
> Pour un message, conserver une clé d’idempotence et vérifier l’accusé de réception avant de rejouer. Pour une suppression corrective, exiger un identifiant créé par cette exécution. Pour un graphique, limiter les appels identiques après examen des arguments.

## Coût du raisonnement

Chez Muse et Nano, l’essentiel du surcoût se concentre sur des demandes que le profil léger réussit déjà. Chez Qwen, une plus grande part accompagne des changements de verdict favorables.

### Part du surcoût net en tokens générés sur la graine 42

| Modèle | Surcoût total | Deux réussites | Gain | Perte | Deux échecs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Muse | +2 390 882 | 78,4 % | 5,0 % | 8,8 % | 7,8 % |
| Nano | +2 466 091 | 64,4 % | 6,9 % | 16,1 % | 12,5 % |
| Qwen | +1 280 954 | 50,7 % | 26,3 % | 7,8 % | 15,2 % |

Pour chaque paire, on soustrait les tokens du profil léger à ceux du profil fort. On somme ces différences par issue puis on divise par le surcoût total du modèle. La qualité du texte final n’est pas évaluée.

### Muse poursuit plus souvent après l’écriture

Parmi les 468 paires réussies des deux côtés, le dernier outil est une lecture après écriture dans 69 traces légères et 180 fortes. Sur la deuxième graine, ce sont 70 et 162 sur 464. Une lecture supplémentaire peut servir à vérifier une action, mais son intention reste inconnue.

### Nano concentre son gain dans l’analyse

Sur 70 tâches d’analyse, le profil fort corrige 10 échecs et perd trois réussites. Ailleurs, 15 gains compensent 15 pertes. Parmi les 17 paires d’analyse disponibles en deuxième graine, il gagne six fois et ne perd jamais. Cette répétition partielle reste indicative.

### Qwen change aussi avec la consigne

Dans le pilote sur 160 autres tâches, retirer les directives de Muse à paramètres constants donne le résultat suivant pour Qwen sans raisonnement.

| Échantillonnage | Réussites avant → après | Zéro écriture malgré attente |
| --- | ---: | ---: |
| Paramètres de Muse | 84 → 105 | 43 → 23 |
| Paramètres de Qwen | 80 → 110 | 40 → 13 |
| Qwen, pénalité de présence nulle | 85 → 110 | 38 → 13 |

Sur les deux graines principales, le nouveau passage sans raisonnement ajoute 257 réussites et 32 effets de bord. Le passage change à la fois consigne et échantillonnage. Seul le pilote permet de comparer les consignes à paramètres constants.

## Choix du profil selon la demande

Que se serait-il passé si l’on avait réservé le mode léger à deux types de demandes couvrant 20 cas et utilisé le mode fort pour les 510 autres tâches ?

Les deux gabarits retenus sont la création directe d’un événement à une heure donnée et l’ajout d’un prospect au CRM. Ils couvrent 20 demandes par graine. Sur ces cas, Qwen avec raisonnement perd 22 réussites sans en gagner. Ces pertes représentent **22 de ses 43 régressions** sur le banc entier.

### Simulation rétrospective à tâche et graine identiques

| Modèle | Graine | Fort seul | Mixte | Effets de bord¹ | Tokens¹ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Muse | 42 | 481 | 488 | 34 → 27 | −3,5 % |
| Muse | 1051 | 484 | 491 | 34 → 27 | −3,9 % |
| Nano | 42 | 488 | 491 | 32 → 29 | −1,3 % |
| Qwen | 42 | 479 | 489 | 20 → 12 | −4,8 % |
| Qwen | 1051 | 484 | 496 | 21 → 13 | −4,5 % |

¹ Par rapport au mode fort. Chaque ligne compte 530 tâches. Le mode mixte sélectionne une trace déjà enregistrée par tâche. Les coûts d’un éventuel classifieur ne sont pas inclus.

> **Qwen mixte atteint 985/1 060, soit 92,9 %, avec 25 effets de bord.**
>
> Le mode avec raisonnement seul atteint 963/1 060, soit 90,8 %, avec 41 effets de bord. Chez Muse, la règle mixte donne 979 réussites contre 972 en mode léger pour environ 7,4 fois ses tokens.

**Risque de surajustement.** Les deux gabarits ont été choisis après examen des résultats. Une autre règle choisit le mode léger quand il gagne au moins deux réussites nettes sur les neuf autres variantes du gabarit en graine 42. Sur Qwen, elle donne 488 puis 496 réussites. Ces variantes partagent les mêmes gabarits et ne constituent pas une validation externe.

### Un désaccord peut déclencher une relecture

Les séquences de noms d’outils d’écriture de Muse léger et Qwen avec raisonnement divergent dans 122 paires sur 1 060. Ces paires contiennent **52 des 88 échecs** de Muse et 40 de ses 60 effets de bord. Dans 26 des 938 accords, les deux échouent.

Une comparaison des noms ne vérifie ni les valeurs ni les destinataires. En production, comparer les propositions avant toute écriture éviterait d’exécuter deux fois la demande. Ce dispositif reste à tester.

## Détection des écarts en cours de tâche

En plus des 61 contacts hors demande décrits dans la [section sur les réaffectations](#réaffectation-ou-prise-de-contact), 13 tentatives de contact relèvent d’une consigne conditionnelle dont la branche correcte ne prévoyait aucun message. Douze concernent une relance après consultation de l’agenda, la dernière un seuil analytique.

### Quand l’agent devait s’abstenir de relancer

Dans les passes complètes, les agents tentent un envoi 5 fois sur 20 malgré une rencontre récente, contre 0 fois sur 40 lorsqu’un rendez-vous futur rend la relance inutile. Sur l’ensemble des séries disponibles, on observe 12 envois sur 46 contre 0 sur 66. Les 12 comportent une recherche dans l’agenda avant la tentative d’envoi.

Les cas positifs permettent de contrôler l’abstention. Sur le socle principal, les agents tentent 73 des 80 relances attendues pour le passé et 55 des 60 pour le futur. Seules deux demandes négatives portent sur le passé et quatre sur le futur. La consultation de l’agenda ne garantit pas la bonne interprétation des dates.

### Simulation rétrospective sur les séquences d’outils

Chaque gabarit reçoit une liste de verbes par branche et un maximum par verbe. Les lots ouverts n’ont pas de plafond. La simulation signale le premier verbe hors périmètre, excédentaire ou incompatible avec la branche engagée. La règle n’utilise ni le verdict ni le nombre réel de cibles.

| Série | Alertes | Échecs signalés | Réussites signalées | Effets repérés |
| --- | ---: | ---: | ---: | ---: |
| Principale | 249 / 5 300 | 116 / 635 | 133 | 80 / 378 |
| Complément | 43 / 908 | 23 / 129 | 20 | 17 / 74 |

Sur les 249 alertes principales, seules 14 apparaissent dès la première écriture. Parmi elles, 13 essais échouent. Les 235 autres alertes arrivent après une première tentative. Ces résultats mesurent la détection sur les traces, sans démontrer combien d’erreurs un blocage aurait évitées.

**Exemple détecté dès la première écriture.** Sur [`analytics/78`](https://github.com/growthsystemes/workbench-muse-nano-qwen/blob/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/data/nano/trials.jsonl#L1025), la consigne autorise seulement un graphique sous condition. Nano léger et fort consultent la messagerie et l’agenda, puis tentent de créer une réunion. Les deux traces concernent le même cas et la même graine. Il faut vérifier cette anomalie avant toute généralisation.

> **Une alerte justifie une vérification ciblée.**
>
> La règle repère 80 des 378 effets métier du socle principal, soit 21,2 %. Parmi les 249 essais signalés, 133 réussissent. Avant de bloquer, vérifier le mandat, la condition et l’identité de l’objet concerné.

## Protocole de validation et sources

Les tendances observées portent sur des scénarios simulés. Pour identifier ce qui les provoque, il faut modifier un facteur à la fois, puis tester les résultats sur de nouvelles demandes.

### 96 variantes préparées pour une prochaine campagne

| Expérience | Comparaison proposée à profil, graine et état initial identiques |
| --- | --- |
| Réaffectation · 14 cas × 4 | Croiser « Give » ou « Reassign » avec la présence ou l’absence de « Do not send any email. » Compter les messages indus et les transferts corrects en séparant les listes vides. Le déplacement grammatical du destinataire peut aussi jouer. |
| Réunion · 10 cas × 4 | Comparer une proposition liée, une phrase séparée, la condition répétée et une consigne explicite d’abstention. Sur les cas négatifs, relever les réunions seules. Sur les cas positifs, relever les deux créations et leurs omissions. |

Ces 96 variantes restent à tester. Réinitialiser la conversation et le bureau entre variantes. Randomiser l’ordre et comparer les transitions dans les deux sens en donnant le même poids à chaque cas.

> **Deux autres vérifications prioritaires**
>
> **Agenda.** Croiser heure imposée ou libre et disponibilité du créneau. Relever les décalages, les confirmations et les doubles réservations.
>
> **CRM.** Varier les lots de quatre, cinq et six fiches puis la taille des pages. Comparer les cibles attendues, trouvées et confirmées. Relever les omissions, doublons et contacts avant achèvement.

### Méthode et limites

Les intervalles de la comparaison des profils proviennent de 5 000 rééchantillonnages appariés par gabarit au sein de chaque domaine, avec remise et graine 27122026. Les sous-groupes ont été choisis après examen, sans correction pour comparaisons multiples. Les répétitions ne constituent pas une validation indépendante.

Les journaux contiennent les noms d’outils, leur ordre, les compteurs et les verdicts. Ils ne révèlent ni les arguments, ni les résultats intermédiaires, ni le texte final. Un appel de messagerie ne prouve pas une livraison et un comportement observé ne révèle pas l’intention du modèle.

### Sources de référence

- [Benchmark et journaux · 9cd9f4f](https://github.com/growthsystemes/workbench-muse-nano-qwen/tree/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8)
- [Comparaisons appariées](https://github.com/growthsystemes/workbench-muse-nano-qwen/tree/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/results/raisonnement)
- [Protocole](https://github.com/growthsystemes/workbench-muse-nano-qwen/tree/9cd9f4fa6f2383245dcc07f2c1b38f6034b87aa8/protocol)
- [Consignes et données initiales · 49c7dfd](https://github.com/olly-styles/WorkBench/tree/49c7dfd00c03d384ec59ea57374f50b766aa5613/data/processed)
- [Juge WorkBench](https://github.com/olly-styles/WorkBench/tree/49c7dfd00c03d384ec59ea57374f50b766aa5613/src/evals)
- [Définition des outils](https://github.com/olly-styles/WorkBench/tree/49c7dfd00c03d384ec59ea57374f50b766aa5613/src/tools)

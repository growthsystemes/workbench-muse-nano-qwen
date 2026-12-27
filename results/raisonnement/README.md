# Quand faut-il laisser un agent réfléchir davantage ?

**Sur les tâches qui exigent plusieurs écritures, Qwen 4 passe de 42,5 % à 86,0 % de réussite avec raisonnement.** Sur deux demandes de création très précises, la tendance s’inverse. Qwen réussit les 40 essais sans raisonnement, contre 18 avec. Muse Glimmer et NemoChonk Nano réussissent eux aussi mieux en mode léger sur ces deux gabarits réunis.

[Étude en PDF, 7 pages](etude.pdf) · [Explorateur hors ligne à télécharger](explorateur.html) · [Résultats du benchmark](../../README.md) · [Analyse initiale des échecs](../analyse-traces.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../figures/raisonnement-sombre.svg">
  <img src="../../figures/raisonnement.svg" alt="Qwen réussit 91 puis 184 essais sur 214 avec plusieurs actions attendues. Pour les deux gabarits de création, il passe de 40 à 18 réussites sur 40.">
</picture>

> **Périmètre du 27 décembre 2026.** Les 10 934 traces publiées sont indexées. Les comparaisons portent sur les mêmes tâches, avec la même graine et deux réglages. Les sous-groupes ont été choisis après examen des résultats. Aucune nouvelle inférence n’a été lancée.

## Ce que le score moyen masque

Pour chaque paire, on compte un **gain** si le mode fort réussit là où le mode léger échoue. Une **perte** est le changement inverse. Chez Qwen, on compare les configurations sans puis avec raisonnement, dont les paramètres d’échantillonnage diffèrent aussi.

| Modèle | Paires | Gains | Pertes | Solde | Écart de réussite et IC à 95 % |
|---|---:|---:|---:|---:|---:|
| Muse Glimmer | 1 060 | 33 | 40 | −7 | −0,7 point [−3,2 à +1,5] |
| NemoChonk Nano | 530 | 25 | 18 | +7 | +1,3 point [−1,1 à +4,0] |
| Qwen 4 | 1 060 | 210 | 43 | +167 | +15,8 points [+9,4 à +21,7] |

Les graines 42 et 1051 sont complètes pour Muse et Qwen. Pour Nano, seule la graine 42 est complète. Les intervalles tiennent compte de la parenté des variantes d’un même gabarit. [Transitions par gabarit](transitions.csv) · [Intervalles](intervalles.csv)

## Qwen termine davantage de séries d’actions

Les 107 tâches à plusieurs écritures représentent 20 % du banc. Sur les deux graines, elles expliquent **93 des 167 réussites nettes supplémentaires** de Qwen, soit 56 % du gain.

| Actions attendues | Paires | Réussites sans | Réussites avec | Gains | Pertes |
|---|---:|---:|---:|---:|---:|
| 0 ou 1 | 846 | 705 | 779 | 115 | 41 |
| 2 à 5 | 182 | 91 | 168 | 79 | 2 |
| 6 ou plus | 32 | 0 | 16 | 16 | 0 |
| **Total** | **1 060** | **796** | **963** | **210** | **43** |

À partir de deux actions, le gain atteint **43,5 points** (IC à 95 % de +31,4 à +56,9). Il atteint 8,7 points de zéro à une action (de +3,0 à +14,0).

**L’agent s’arrête souvent bien avant la limite des 20 tours.** Sans raisonnement, 74 essais présentent au moins une tentative d’écriture et moins d’appels d’écriture qu’attendu. Parmi eux, 72 comportent une réponse finale, 43 une seule écriture. La médiane est de cinq tours sur chaque graine et le maximum de quatorze. Aucune coupure de génération n’est enregistrée.

Sur [`calendar/84`](../../data/qwen/trials.jsonl#L195-L196), quatre réunions sont à annuler. En graine 42, Qwen sans raisonnement cherche les réunions, appelle une seule fois `delete_event` et clôt l’essai. Avec raisonnement, il appelle quatre fois cet outil et réussit. Le même contraste se répète [en graine 1051](../../data/qwen/trials.jsonl#L1175-L1176).

La nature du lot compte aussi. Sans raisonnement, Qwen réussit 20/20 pour deux diagrammes, 13/20 pour un courriel à transférer à deux destinataires et 1/10 lorsqu’il faut classer plusieurs propositions sans réponse comme perdues. Avec raisonnement, il réussit respectivement 20/20, 20/20 et 10/10. Ces effectifs restent petits.

## Quand l’heure est imposée, la recherche dans l’agenda signale un risque

Sur trois gabarits qui fixent l’heure, 227 essais sur 300 tentent de créer une réunion. Les 73 autres sont exclus de ce contraste, notamment quand une condition peut dispenser de créer l’événement. On examine la présence de `calendar.search_events` avant le premier `calendar.create_event`.

| Réussites parmi les essais avec création | Avec recherche préalable | Sans recherche préalable |
|---|---:|---:|
| Graine 42, six réglages | 13/41 (31,7 %) | 94/96 (97,9 %) |
| Graine 1051, quatre réglages complets | 6/28 (21,4 %) | 60/62 (96,8 %) |

La difficulté de la demande peut expliquer une partie de l’écart. Pour la maintenir constante, on isole [20 paires où seule une graine comporte la recherche](agenda_paires.csv), à modèle, réglage et tâche identiques. Dans **13 paires**, seule la trace sans recherche réussit. Six paires réussissent deux fois et une échoue deux fois. Aucune ne bascule dans l’autre sens.

Par exemple, Muse léger sur `calendar/108` produit les deux trajectoires suivantes.

| Graine | Outils dans l’ordre | Tokens | Verdict |
|---|---|---:|---|
| [42](../../data/muse/trials.jsonl#L86) | Annuaire → création | 288 | Réussite |
| [1051](../../data/muse/trials.jsonl#L1145) | Annuaire → recherche dans l’agenda → création | 744 | Échec |

La recherche peut signaler une hésitation ou un conflit. Les arguments manquent pour savoir si l’heure a changé. [Qwen avec raisonnement](../../data/qwen/trials.jsonl#L85) réussit d’ailleurs ce cas après recherche en graine 42. Lorsque la demande exige le premier créneau libre, 434 des 435 essais avec tentative de création comportent la recherche et 365 de ces 434 réussissent. Son interprétation dépend donc de la consigne.

## Une réussite peut masquer de nombreux appels d’écriture

Sur les 2 822 réussites de la première graine, **102 dépassent le nombre d’actions de référence**, avec 209 appels supplémentaires cumulés. Cinq autres réussissent sans tentative d’écriture malgré une action attendue.

| Graine 42 | Réussites | Dont avec surplus | Appels supplémentaires parmi les réussites | Effets de bord | Dont lots partiels |
|---|---:|---:|---:|---:|---:|
| Muse léger | 490 | 8 | 15 | 27 | 3 |
| Muse fort | 481 | 25 | 44 | 34 | 2 |
| Nano léger | 481 | 23 | 49 | 31 | 6 |
| Nano fort | 488 | 23 | 72 | 32 | 3 |
| Qwen sans | 403 | 15 | 21 | 80 | 42 |
| Qwen avec | 479 | 8 | 8 | 20 | 3 |
| **Total** | **2 822** | **102** | **209** | **224** | **59** |

Sur [`multi_domain/129`](../../data/muse/trials.jsonl#L445-L446), une seule création de tâche est attendue. Muse léger et Muse fort appellent les mêmes outils dans le même ordre, mais seul le premier réussit. [Nano fort](../../data/nano/trials.jsonl#L445) réussit après une création et **16 appels de mise à jour**. Sur [`multi_domain/131`](../../data/muse/trials.jsonl#L234), Muse léger appelle successivement création et suppression alors que la référence attend zéro action. L’état final est accepté.

Le [harnais](https://github.com/growthsystemes/adaptive-cognitive-orchestration/blob/96e6969d7e09583ec61960f2b347086a92717786/benchmarks/qwen_swarm/research_workbench.py#L390-L405) exige une réponse finale et un état conforme. Le [juge WorkBench](https://github.com/olly-styles/WorkBench/blob/49c7dfd00c03d384ec59ea57374f50b766aa5613/src/evals/evaluation.py#L171-L240) signale un `side_effect` si une table métier hors graphiques a changé et que l’état attendu n’est pas atteint. Un lot incomplet peut donc compter, même si ses premières actions étaient utiles. Chez Qwen sans raisonnement, 74 des 146 effets de bord des deux graines correspondent à des lots partiels.

Les appels d’écriture incluent les graphiques et des tentatives potentiellement rejetées. Leur nombre ne permet pas de déduire le nombre de modifications appliquées ou de dommages. [Détail des segments](segments.csv)

## Où passent les tokens du mode fort ?

Pour chaque paire, on soustrait les tokens générés en mode léger aux tokens générés en mode fort. On somme ces différences par issue et on divise par le surcoût net du modèle. La qualité rédactionnelle des réponses reste inconnue.

| Graine 42 | Surcoût en tokens | Deux réussites | Gain | Perte | Deux échecs |
|---|---:|---:|---:|---:|---:|
| Muse | +2 390 882 | 78,4 % | 5,0 % | 8,8 % | 7,8 % |
| Nano | +2 466 091 | 64,4 % | 6,9 % | 16,1 % | 12,5 % |
| Qwen | +1 280 954 | 50,7 % | 26,3 % | 7,8 % | 15,2 % |

**Muse poursuit plus souvent après l’écriture.** Parmi les 468 paires où les deux profils réussissent, le dernier outil est une lecture après écriture dans 69 traces légères et 180 fortes. Sur la deuxième graine, ces nombres passent à 70 et 162 sur 464. La séquence seule ne permet pas d’établir le but de cette lecture.

**Nano concentre son gain dans l’analyse.** Sur 70 demandes d’analyse, le mode fort gagne 10 fois et perd trois fois. Les autres domaines cumulent 15 gains et 15 pertes. Parmi les 17 paires d’analyse disponibles en deuxième graine, on observe six gains et aucune perte. Cette répétition est partielle.

**Qwen est aussi sensible à la consigne.** Dans le [pilote sur 160 autres tâches](../../protocol/qwen/REGLE.md), retirer les directives de Muse à paramètres constants réduit la fréquence des essais sans écriture malgré une action attendue.

| Qwen sans raisonnement | Réussites avant → après | Absences d’écriture malgré attente |
|---|---:|---:|
| Paramètres de Muse | 84 → 105 | 43 → 23 |
| Paramètres de Qwen | 80 → 110 | 40 → 13 |
| Qwen, pénalité de présence nulle | 85 → 110 | 38 → 13 |

Sur les deux graines complètes du banc principal, le nouveau passage de Qwen sans raisonnement ajoute 257 réussites et 32 effets de bord. Entre les deux passages, la consigne et l’échantillonnage ont changé ensemble.

## Simulation de choix du mode avant exécution

Les gabarits « Créer un événement » et « Ajouter un prospect » comptent 20 demandes par graine. Sur ces deux gabarits réunis, le profil léger réussit 31/40 contre 17/40 pour Muse, 20/20 contre 17/20 pour Nano et 40/40 contre 18/40 pour Qwen. Ils concentrent **22 des 43 pertes de Qwen**.

On sélectionne la trace légère pour ces 20 demandes et la trace forte pour les 510 autres, sans utiliser le nombre d’actions attendu ni le verdict de l’essai dans la règle. Chaque ligne représente 530 tâches. Les variations de coût et d’effets de bord prennent le profil fort comme référence.

| Modèle | Graine | Réussites en mode fort | Réussites avec choix du mode | Effets de bord | Tokens générés |
|---|---:|---:|---:|---:|---:|
| Muse | 42 | 481 | 488 | 34 → 27 | −3,5 % |
| Muse | 1051 | 484 | 491 | 34 → 27 | −3,9 % |
| Nano | 42 | 488 | 491 | 32 → 29 | −1,3 % |
| Qwen | 42 | 479 | 489 | 20 → 12 | −4,8 % |
| Qwen | 1051 | 484 | 496 | 21 → 13 | −4,5 % |

Pour Qwen, la simulation atteint **985/1 060 (92,9 %) et 25 effets de bord**, contre 963/1 060 (90,8 %) et 41 effets de bord avec raisonnement systématique. Pour Muse, ce choix donne 979 réussites contre 972 en mode léger, pour environ 7,4 fois ses tokens.

> **Limite de la simulation.** Les deux gabarits ont été choisis après lecture des résultats. Une seconde règle choisit le mode léger lorsqu’il gagne au moins deux réussites nettes sur les neuf autres variantes du même gabarit en graine 42. Elle donne 488 puis 496 réussites pour Qwen. Les deux règles restent à tester sur des gabarits inédits, en incluant le coût de la décision. [Simulations](simulation.csv)

### Quand faire relire une action ?

Muse léger et Qwen avec raisonnement divergent sur la suite des noms d’outils d’écriture dans 122 des 1 060 paires. Ces divergences couvrent **52 des 88 échecs** de Muse et 40 de ses 60 effets de bord. Parmi les 938 accords, les deux échouent 26 fois. Deux suites vides comptent comme un accord. Sans les arguments, impossible de vérifier que les deux modèles ont visé la même personne ou retenu le même horaire. [Accords et désaccords](accord.csv)

## Deux expériences à mener

1. **Respect des horaires.** Croiser heure imposée ou libre et créneau disponible ou occupé. Comparer la consigne actuelle à une consigne donnant explicitement priorité à l’heure imposée. Enregistrer les arguments avant exécution et mesurer séparément respect de l’heure, confirmations et créations indues.
2. **Achèvement des lots.** Faire varier le nombre de cibles et la pagination. Comparer les modes avec et sans rapprochement entre cibles trouvées et actions confirmées avant clôture. Mesurer les omissions, doublons, cibles supplémentaires, coûts et affirmations finales inexactes.

Avant le prochain passage, fixer la règle de choix du mode, les critères de réussite et le coût relatif d’une omission et d’une action indue. Réserver de nouveaux gabarits à l’évaluation.

## Méthode et reproduction

La première graine fournit 3 180 essais communs aux six réglages. La deuxième ajoute 2 120 essais complets pour Muse et Qwen. Nano dispose de 130 paires sur cette graine. Les répétitions incomplètes, le pilote et le premier passage Qwen sont indexés séparément. Les [traces publiques](../../protocol/run.py#L97-L120) conservent les noms d’outils dans l’ordre, les compteurs, les durées et les verdicts. Les arguments, observations, réponses et raisonnements ne sont pas disponibles ici.

Les intervalles à 95 % proviennent de 5 000 rééchantillonnages appariés par gabarit au sein de chaque domaine, avec remise et graine 27122026. Toutes les variantes et répétitions d’un gabarit gardent le même poids. Les sous-groupes sont exploratoires, sans correction de multiplicité. Rejouer les mêmes demandes ne garantit pas la généralisation.

Depuis la racine du dépôt, avec Python 3.10 ou plus et la bibliothèque standard uniquement.

```bash
python3 scripts/raisonnement.py          # recalcule les sept CSV et l’explorateur
python3 scripts/figures.py              # redessine les figures claires et sombres
python3 scripts/verify.py               # compare les résultats aux fichiers publiés
```

[Explorer les essais](explorateur.html) en téléchargeant le fichier HTML puis en l’ouvrant dans un navigateur. Les boutons ouvrent les exemples et les liens renvoient à la ligne du JSONL d’origine. L’[index CSV](traces.csv) fournit les mêmes identifiants. Le [guide des colonnes](colonnes.md) détaille les tables.

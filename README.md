# WorkBench · Muse Glimmer, NemoChonk Nano et Qwen 4 comparés comme agents

[Recalcul des graphiques et campagnes isolées](protocol/ISOLATED.md) · [Export agrégé du site](results/site-benchmarks.json)

**À qualité proche (90 à 93 % de réussite), Muse Glimmer en raisonnement léger est le plus rapide.** Qwen 4 avec raisonnement fait le moins de modifications erronées. Les écarts de réussite entre les cinq premiers réglages ne sont pas statistiquement établis. Sans raisonnement, Qwen reste nettement derrière.

Un agent seul, 530 tâches de bureau simulées (courriels, agenda, CRM, projets, analyse), deux heures par modèle, aucune erreur technique. Campagnes des 25 et 26 décembre 2026.

> **[Étude approfondie des agents en environnement métier](results/etude-approfondie.md)** · Les 10 934 traces permettent de comparer les trois modèles sur les conflits d’agenda, les réaffectations, les conditions et les opérations CRM inachevées.

> **Étude du 27 décembre.** [Quand faut-il laisser un agent réfléchir davantage ?](results/raisonnement/README.md) Sur les séries d’actions, Qwen passe de 42,5 % à 86,0 % de réussite avec raisonnement. Sur deux gabarits de création, il passe de 100 % à 45 %. [PDF](results/raisonnement/etude.pdf) · [Explorateur des 10 934 traces](results/raisonnement/explorateur.html)

> **Mise à jour du 26 décembre.** Le premier passage de Qwen utilisait la consigne et les paramètres de Muse. Qwen a été rejoué avec la consigne d'origine du banc et les paramètres de sa fiche officielle. Les tableaux ci-dessous utilisent ce nouveau passage. [Comparaison des deux passages](#qwen--deux-passages)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/protocole-sombre.svg">
  <img src="figures/protocole.svg" alt="Schéma du banc : 530 demandes, trois modèles en deux modes, un agent avec 26 outils dans un bureau simulé, un juge de l’état final">
</picture>

## Résultats

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/compromis-sombre.svg">
  <img src="figures/compromis.svg" alt="Réussite et durée médiane des six réglages, avec intervalles à 95 %">
</picture>

Première passe, sur les mêmes 530 tâches :

| Modèle et réglage | Réussite | Modifications erronées | Durée médiane | Durée p90 | Tokens générés par réussite |
|---|---:|---:|---:|---:|---:|
| **Muse Glimmer 1.5 30B, léger** | **490 (92,5 %)** | 27 | **9,9 s** | 21,5 s | **698** |
| NemoChonk Nano 95B, fort | 488 (92,1 %) | 32 | 56,5 s | 296,4 s | 6 607 |
| Muse Glimmer 1.5 30B, fort | 481 (90,8 %) | 34 | 48,1 s | 181,1 s | 5 682 |
| NemoChonk Nano 95B, léger | 481 (90,8 %) | 31 | 20,0 s | 65,3 s | 1 577 |
| Qwen 4 35B, avec raisonnement | 479 (90,4 %) | **20** | 35,7 s | 145,6 s | 3 112 |
| Qwen 4 35B, sans raisonnement | 403 (76,0 %) | 80 | 8,6 s | 20,7 s | 521 |

Une réussite exige l'état final attendu et une réponse de clôture. Le juge compte une modification erronée par essai si les données métier ont changé, hors graphiques, et que l’état attendu n’est pas atteint. Un lot partiellement exécuté peut donc compter. Les tokens par réussite incluent ceux des échecs. Le gras signale la meilleure valeur parmi les cinq premiers réglages.

- **Muse léger face à Qwen avec raisonnement.** +2,1 points, IC 95 % de −1,3 à +5,3.
- **Raisonnement fort.** Aucun gain démontré sur Muse (−1,7 point, de −4,3 à +0,9) ni sur Nano (+1,3 point, de −1,1 à +3,8), pour 8 et 4 fois plus de tokens par réussite. Sur Qwen, le raisonnement apporte 14,3 points (de 8,7 à 20,4).
- **Échecs silencieux.** 86 à 98 % des échecs se terminent par une réponse finale alors que l'état est faux.
- **Tâches difficiles.** 8 tâches sur 530 échouent dans les six réglages.

### Dans un temps limité

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/temps-sombre.svg">
  <img src="figures/temps.svg" alt="Part des tâches réussies selon le temps accordé, par modèle et par mode">
</picture>

En 20 secondes, Muse léger a réussi 83 % des tâches, Nano léger 49 % et Qwen avec raisonnement 24 %. Pour dépasser 83 %, Qwen avec raisonnement a besoin de deux à cinq minutes.

### Par domaine

| Domaine (tâches) | Muse léger | Muse fort | Nano léger | Nano fort | Qwen avec | Qwen sans |
|---|---:|---:|---:|---:|---:|---:|
| Multi-domaines (190) | 91,6 % | 91,6 % | 86,3 % | 88,4 % | 88,4 % | 67,9 % |
| Agenda (90) | 93,3 % | 88,9 % | 98,9 % | 94,4 % | 92,2 % | 87,8 % |
| Courriels (70) | 100,0 % | 95,7 % | 94,3 % | 94,3 % | 95,7 % | 81,4 % |
| CRM (70) | 95,7 % | 92,9 % | 100,0 % | 98,6 % | 85,7 % | 64,3 % |
| Analyse (70) | 91,4 % | 90,0 % | 80,0 % | 90,0 % | 92,9 % | 85,7 % |
| Projets (40) | 77,5 % | 80,0 % | 90,0 % | 92,5 % | 90,0 % | 82,5 % |

Ces sous-groupes sont petits : ils donnent des tendances, pas un classement.

### Répétitions

Muse et Qwen ont rejoué toutes les tâches avec une deuxième graine. Nano n'a pas eu le temps de terminer la sienne.

| Réglage | Graine 42 | Graine 1051 | Tâches au verdict variable |
|---|---:|---:|---:|
| Muse léger | 92,5 % | 90,9 % | 26 |
| Muse fort | 90,8 % | 91,3 % | 33 |
| Qwen avec raisonnement | 90,4 % | 91,3 % | 32 |
| Qwen sans raisonnement | 76,0 % | 74,2 % | 107 |

Pour Qwen, les verdicts variables incluent une troisième passe sur 106 tâches.

**Avec les deux graines, l'avance de Muse léger se réduit.** Il réussit 91,7 % des essais, contre 91,0 % pour Muse fort et 90,8 % pour Qwen avec raisonnement. L'écart avec Qwen passe de 2,1 à 0,8 point (IC 95 % de −2,3 à +3,6). Son avantage établi est la vitesse, pas la réussite.

## Ce que montrent les traces

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/echecs-sombre.svg">
  <img src="figures/echecs.svg" alt="Nature des échecs par réglage : pas assez agi, action mal exécutée, trop agi">
</picture>

- **Muse et Nano en font trop, Qwen avec raisonnement pas assez.** Les écritures en trop ou non demandées pèsent 48 à 59 % des échecs de Muse et de Nano, contre 16 % pour Qwen, qui échoue surtout en n'écrivant rien ou pas tout.
- **Les échecs sont concentrés.** Dans les cinq réglages proches, 5 gabarits sur 53 portent 41 % des échecs.
- **Certaines références sont discutables.** Dans trois familles de tâches, le code de WorkBench applique une règle absente de la demande. Sans ces 40 tâches, les scores montent d'environ deux points et les conclusions ne changent pas.
- **Deux signaux d'alerte.** Le quart des essais les plus longs réussit à 73–80 % dans les cinq réglages proches, contre 95–100 % pour le quart le plus court. Quand Muse et un autre modèle produisent les mêmes écritures, Muse réussit à plus de 97 %, contre environ 60 % sinon.
- **La longueur repère les échecs.** Relire les 20 % d'essais les plus longs trouve 65 % des échecs de Muse léger et 76 % de ceux de Nano fort, contre 45 % pour Qwen avec raisonnement.

[Analyse complète, carte des 53 gabarits et recommandations](results/analyse-traces.md)

### Quand le raisonnement aide-t-il ?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/raisonnement-sombre.svg">
  <img src="figures/raisonnement.svg" alt="Avec raisonnement, Qwen gagne 93 réussites nettes sur les séries d’actions et en perd 22 sur deux gabarits de création.">
</picture>

Sur les deux graines complètes de Qwen, 95 échecs deviennent des réussites et deux réussites deviennent des échecs sur les tâches à plusieurs écritures. En revanche, la création directe d’un événement et l’ajout d’un prospect concentrent 22 des 43 régressions de Qwen. Sur ces deux gabarits réunis, Muse et Nano réussissent aussi mieux en mode léger.

**Simulation exploratoire.** Choisir Qwen sans raisonnement pour ces deux gabarits et avec raisonnement ailleurs donne 985 réussites sur 1 060 et 25 effets de bord, contre 963 et 41 avec raisonnement systématique. Les deux gabarits ont été choisis après examen des résultats. Cette règle reste à tester sur des demandes inédites.

[Lire l’étude, les exemples et les limites](results/raisonnement/README.md) · [Consulter les simulations](results/raisonnement/simulation.csv)

## Énergie et GPU

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/signature-sombre.svg">
  <img src="figures/signature.svg" alt="Activité du calcul, de la mémoire, puissance et cache par modèle">
</picture>

Mesures d'une carte RTX PRO 6000 limitée à 450 W, pendant les campagnes.

- **Muse léger offre le meilleur compromis** : environ 0,1 kWh pour 1 000 tâches réussies, avec la meilleure réussite.
- **Le raisonnement long coûte 4 à 8 fois plus d'énergie.** Seul Qwen y gagne nettement en réussite.
- **Le plus économe par token n'est pas le plus économe par tâche** : Muse gagne par token, Qwen par tâche réussie, tous modes confondus.
- **Les modèles ne sollicitent pas la carte de la même façon.** Muse utilise surtout les unités de calcul et reste à la limite de puissance. Nano et Qwen utilisent surtout la mémoire.
- **Qwen a tourné sans décodage spéculatif**, contrairement aux deux autres. Il produit exactement un token par passe, contre 3,4 pour Muse et 2,2 pour Nano. Sa vitesse mesurée dépend donc aussi de ce réglage du serveur.

[Mesures, estimation par mode et limites](results/energie.md)

## Qwen : deux passages

| Profil | Premier passage, réglages de Muse | Nouveau passage, réglages de Qwen | Écart, IC 95 % |
|---|---:|---:|---:|
| Avec raisonnement | 492 (92,8 %) | 479 (90,4 %) | −2,5 points, de −5,5 à +0,4 |
| Sans raisonnement | 272 (51,3 %) | 403 (76,0 %) | **+24,7 points, de +18,9 à +31,1** |

**Choix du réglage.** Un pilote a comparé huit réglages sur 160 autres tâches WorkBench, issues de gabarits absents des 530. La [règle de choix](protocol/qwen/REGLE.md) a été écrite avant le pilote.

| Pilote, réussites sur 160 | Consigne de Muse | Consigne d'origine |
|---|---:|---:|
| Sans raisonnement, paramètres de Muse | 84 | 105 |
| Sans raisonnement, paramètres de Qwen | 80 | **110** |
| Sans raisonnement, paramètres de Qwen, presence_penalty 0 | 85 | 110 |
| Avec raisonnement, paramètres de Qwen | 127 | **125** |

En gras, les réglages retenus. C'est surtout la consigne de Muse qui pénalisait Qwen sans raisonnement : il terminait souvent sans avoir rien modifié. Avec raisonnement, la règle gardait la consigne d'origine jusqu'à trois réussites d'écart.

## Limites

- **Nano a tourné avec les paramètres et la consigne de Muse** (température 1, top_p 0,95, top_k 64). Sa fiche recommande top_p 1 et min_p 0,005. L'effet n'a pas été mesuré.
- Les consignes et les paramètres diffèrent donc entre Qwen et les deux autres modèles. La comparaison porte sur des configurations complètes.
- « Léger » n'a pas le même sens partout : effort `low` pour Muse et Nano, raisonnement désactivé pour Qwen.
- Les durées dépendent de la charge et de la version de vLLM, différente pour chaque modèle. Les tokens dépendent du tokenizer. Aucun coût financier n'est estimé.
- Le juge contrôle l'état final, pas chaque affirmation du texte.
- Les réponses et le raisonnement n'ont pas été conservés pendant ces campagnes. L'analyse des traces s'appuie aussi sur des campagnes voisines, aux réglages différents.

## Contenu

| Chemin | Contenu |
|---|---|
| [`data/trials.csv`](data/trials.csv) | Les 10 934 essais, une ligne par essai. La colonne `run` distingue `muse`, `nano`, `qwen`, `qwen-passage-1` et `qwen-pilote` |
| `data/<passage>/trials.jsonl` | Les mêmes essais par passage, au format d'origine |
| `data/<passage>/manifest.json` | Modèle servi, version du serveur, consigne, paramètres, empreintes |
| [`data/schedule.json`](data/schedule.json) | Ordre des essais, fixé avant la campagne |
| [`results/tableaux.md`](results/tableaux.md) | Tous les tableaux, écarts appariés et intervalles |
| [`results/analyse-traces.md`](results/analyse-traces.md) | Analyse des échecs et des traces |
| [`results/raisonnement/`](results/raisonnement/README.md) | Étude par type de demande, PDF, explorateur hors ligne et sept tables de calcul |
| [`results/echecs.csv`](results/echecs.csv) | Les 358 échecs de la première passe, classés par catégorie |
| [`results/energie.md`](results/energie.md) | Énergie et performances du GPU |
| [`data/gpu/`](data/gpu) | Relevés du GPU toutes les 15 secondes, et compteurs du serveur dans `serveur.json` |
| [`data/gabarits.json`](data/gabarits.json) | Texte et libellé court des 53 gabarits |
| [`results/complements.json`](results/complements.json) | Deux graines, temps limité, relecture, serveur et GPU |
| [`figures/`](figures) | Les figures, en versions claire et sombre |
| [`results/analysis.json`](results/analysis.json) | Résultats agrégés |
| [`results/rapport.html`](results/rapport.html) | Rapport interactif par tâche, à télécharger puis ouvrir dans un navigateur |
| [`results/qwen-passage-1/`](results/qwen-passage-1/tableaux.md) | Comparaison d'origine, avec le premier passage de Qwen |
| [`protocol/`](protocol/README.md) | Protocole et code de la campagne |

Pour recalculer les chiffres depuis les essais (Python 3.10 ou plus, sans dépendance) :

```bash
python3 scripts/verify.py     # vérifie les chiffres et les figures
python3 scripts/figures.py    # redessine les figures
python3 scripts/raisonnement.py  # recalcule les tables de l’étude et l’explorateur
```

### Colonnes principales de `trials.csv`

| Colonne | Sens |
|---|---|
| `case`, `family`, `group` | Tâche WorkBench, domaine, gabarit |
| `profile` | `high` : fort, ou avec raisonnement pour Qwen. `light` : léger, ou sans raisonnement pour Qwen. Dans le pilote, nom du réglage |
| `block`, `seed` | Bloc de 53 tâches et graine. Les tableaux principaux portent sur les blocs 0 à 9, hors pilote |
| `expected`, `writes` | Nombre d'actions attendues, nombre d'écritures appelées |
| `ok`, `terminal`, `state`, `side_effect` | Réussite, réponse finale présente, état conforme, modification erronée |
| `ms`, `calls`, `tools` | Durée, nombre d'appels au modèle, outils appelés dans l'ordre |
| `inputs`, `cached`, `output`, `reasoning`, `peak` | Tokens d'entrée, dont en cache, générés, dont raisonnement, maximum sur un appel |

## Modèles

| Nom court | Modèle servi |
|---|---|
| Muse | `meta-models/Muse-Glimmer-1.5-30B-NVFP4` |
| Nano | `mistralai/NemoChonk-Nano-95B-A7B-Preview` |
| Qwen | `Qwen/Qwen4-35B-A3B-FP8` |

Les tâches et le simulateur viennent de [WorkBench](https://github.com/olly-styles/WorkBench) ([article](https://arxiv.org/abs/2405.00823)). Le harnais d'agent est celui d'[Adaptive Cognitive Orchestration](https://github.com/growthsystemes/adaptive-cognitive-orchestration).

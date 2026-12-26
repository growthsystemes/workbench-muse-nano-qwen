# WorkBench · Muse Glimmer, NemoChonk Nano et Qwen 4 comparés comme agents

**À qualité proche (91 à 93 % de réussite), Muse Glimmer en raisonnement léger est le plus rapide.** Qwen 4 avec raisonnement obtient le meilleur score brut et le moins de modifications erronées, mais les écarts de qualité entre les cinq premiers réglages ne sont pas statistiquement établis.

Campagne du 25 décembre 2026 : un agent seul, 530 tâches de bureau simulées (courriels, agenda, CRM, projets, analyse), deux heures par modèle, **7 010 essais terminés**, aucune erreur technique.

## Résultats

Première passe, sur les mêmes 530 tâches :

| Modèle et réglage | Réussite | Modifications erronées | Durée médiane | Durée p90 | Tokens générés par réussite |
|---|---:|---:|---:|---:|---:|
| Qwen 4 35B, avec raisonnement | **492 (92,8 %)** | **20** | 33,0 s | 116,5 s | 2 418 |
| **Muse Glimmer 1.5 30B, léger** | 490 (92,5 %) | 27 | **9,9 s** | **21,5 s** | **698** |
| NemoChonk Nano 95B, fort | 488 (92,1 %) | 32 | 56,5 s | 296,4 s | 6 607 |
| Muse Glimmer 1.5 30B, fort | 481 (90,8 %) | 34 | 48,1 s | 181,1 s | 5 682 |
| NemoChonk Nano 95B, léger | 481 (90,8 %) | 31 | 20,0 s | 65,3 s | 1 577 |
| Qwen 4 35B, sans raisonnement | 272 (51,3 %) | 52 | 5,5 s | 9,8 s | 325 |

Une réussite exige l'état final attendu et une réponse de clôture. Une modification erronée est une écriture qui n'aurait pas dû avoir lieu, hors graphiques. Les tokens par réussite incluent ceux des échecs.

- **Raisonnement fort.** Aucun gain démontré sur Muse (−1,7 point, IC 95 % de −4,3 à +0,9) ni sur Nano (+1,3 point, de −1,1 à +3,8), pour 8 et 4 fois plus de tokens par réussite.
- **Échecs silencieux.** Hors Qwen sans raisonnement, 86 à 98 % des échecs se terminent par une réponse finale alors que l'état est faux.
- **Tâches difficiles.** 9 tâches sur 530 échouent dans les six réglages.

### Par domaine

| Domaine (tâches) | Muse léger | Muse fort | Nano léger | Nano fort | Qwen avec | Qwen sans |
|---|---:|---:|---:|---:|---:|---:|
| Multi-domaines (190) | 91,6 % | 91,6 % | 86,3 % | 88,4 % | 90,5 % | 37,9 % |
| Agenda (90) | 93,3 % | 88,9 % | 98,9 % | 94,4 % | 95,6 % | 68,9 % |
| Courriels (70) | 100,0 % | 95,7 % | 94,3 % | 94,3 % | 98,6 % | 40,0 % |
| CRM (70) | 95,7 % | 92,9 % | 100,0 % | 98,6 % | 87,1 % | 42,9 % |
| Analyse (70) | 91,4 % | 90,0 % | 80,0 % | 90,0 % | 97,1 % | 74,3 % |
| Projets (40) | 77,5 % | 80,0 % | 90,0 % | 92,5 % | 90,0 % | 70,0 % |

Ces sous-groupes sont petits : ils donnent des tendances, pas un classement.

### Répétitions

Muse a rejoué toutes les tâches avec une deuxième graine, Qwen avec une deuxième et une troisième. Nano n'a pas eu le temps d'en terminer une.

| Réglage | Graine 42 | Graine 1051 | Graine 2077 | Tâches au verdict variable |
|---|---:|---:|---:|---:|
| Muse léger | 92,5 % | 90,9 % | — | 26 |
| Muse fort | 90,8 % | 91,3 % | — | 33 |
| Qwen avec raisonnement | 92,8 % | 90,6 % | 91,1 % | 64 |
| Qwen sans raisonnement | 51,3 % | 50,4 % | 51,3 % | 222 |

Les verdicts variables de Qwen portent sur trois passages, et sur un quatrième pour 106 tâches. Ils ne se comparent donc pas directement à ceux de Muse.

## Limites

- **La consigne et l'échantillonnage ont été mis au point pour Muse**, puis appliqués aux trois modèles (température 1, top_p 0,95, top_k 64). Qwen sans raisonnement obtenait 75,3 % sur les mêmes tâches lors d'une [campagne antérieure](https://github.com/growthsystemes/adaptive-cognitive-orchestration/blob/main/results/2026-12-10-q1-workbench/README.md) avec d'autres réglages. Son score de 51,3 % ne mesure donc pas forcément son meilleur niveau. La cause de l'écart n'a pas été testée.
- « Léger » n'a pas le même sens partout : effort `low` pour Muse et Nano, raisonnement désactivé pour Qwen.
- Les durées dépendent de la charge et de la version de vLLM, différente pour chaque modèle. Les tokens dépendent du tokenizer. Aucun coût financier n'est estimé.
- Le juge contrôle l'état final, pas chaque affirmation du texte.
- Les prompts complets, les réponses et le raisonnement des modèles n'ont pas été conservés.

## Contenu

| Chemin | Contenu |
|---|---|
| [`data/trials.csv`](data/trials.csv) | Les 7 010 essais des trois modèles, une ligne par essai |
| `data/<modèle>/trials.jsonl` | Les mêmes essais par modèle, au format d'origine |
| `data/<modèle>/manifest.json` | Modèle servi, version du serveur, consigne, paramètres, empreintes |
| [`data/schedule.json`](data/schedule.json) | Ordre des essais, fixé avant la campagne |
| [`results/tableaux.md`](results/tableaux.md) | Tous les tableaux, écarts appariés et intervalles |
| [`results/analysis.json`](results/analysis.json) | Résultats agrégés |
| [`results/rapport.html`](results/rapport.html) | Rapport interactif par tâche, à télécharger puis ouvrir dans un navigateur |
| [`protocol/`](protocol/README.md) | Protocole et code de la campagne |

Pour recalculer les chiffres depuis les essais (Python 3.10 ou plus, sans dépendance) :

```bash
python3 scripts/verify.py
```

### Colonnes principales de `trials.csv`

| Colonne | Sens |
|---|---|
| `case`, `family`, `group` | Tâche WorkBench, domaine, gabarit |
| `profile` | `high` : fort, ou avec raisonnement pour Qwen. `light` : léger, ou sans raisonnement pour Qwen |
| `block`, `seed` | Bloc de 53 tâches et graine. Les tableaux principaux portent sur les blocs 0 à 9 |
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

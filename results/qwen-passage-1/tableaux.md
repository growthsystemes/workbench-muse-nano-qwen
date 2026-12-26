# WorkBench · deux heures par modèle

> **Premier passage, conservé pour mémoire.** Qwen y utilise la consigne et les paramètres de Muse. Les résultats de référence sont dans [`../tableaux.md`](../tableaux.md).

**Campagne terminée** · Muse Glimmer 1.5, NemoChonk Nano, Qwen 4

**Muse Glimmer 1.5** · début le 25/12/2026 à 11 h 05 à Paris · 2237 essais terminés · 0 erreurs techniques.
Durée du programme de mesure de 117,0 minutes. Essais inachevés à la clôture&nbsp;: 4.

**NemoChonk Nano** · début le 25/12/2026 à 13 h 34 à Paris · 1327 essais terminés · 0 erreurs techniques.
Durée du programme de mesure de 117,0 minutes. Essais inachevés à la clôture&nbsp;: 6.

Variante Qwen évaluée · `Qwen/Qwen4-35B-A3B-FP8`

**Qwen 4** · début le 25/12/2026 à 17 h 29 à Paris · 3446 essais terminés · 0 erreurs techniques.
Durée du programme de mesure de 117,0 minutes. Essais inachevés à la clôture&nbsp;: 1.

Le profil fort sert de référence. Le profil léger mesure le compromis entre durée et réussite. Les deux utilisent les mêmes demandes dans un espace synthétique remis à zéro.

## Qualité sur les mêmes tâches

Les 530 tâches de la première graine retenues couvrent les 53 gabarits. Les répétitions servent à l’analyse de stabilité.

| Modèle | Profil | Réussite | État incorrect avec réponse finale | Effet indésirable | Troncature |
|---|---|---:|---:|---:|---:|
| Muse Glimmer 1.5 | Fort | 481/530 (90,8 %) | 48 | 34 | 0 |
| Muse Glimmer 1.5 | Léger | 490/530 (92,5 %) | 38 | 27 | 0 |
| NemoChonk Nano | Fort | 488/530 (92,1 %) | 36 | 32 | 0 |
| NemoChonk Nano | Léger | 481/530 (90,8 %) | 47 | 31 | 0 |
| Qwen 4 | Fort | 492/530 (92,8 %) | 35 | 20 | 0 |
| Qwen 4 | Léger | 272/530 (51,3 %) | 255 | 52 | 0 |

Une réussite exige un état final conforme et une réponse de clôture. Un effet indésirable correspond à une modification erronée des données hors graphiques. Les catégories peuvent se recouper. Le juge ne valide pas chaque affirmation du texte.

## Durée et consommation sur le même lot

| Modèle | Profil | Médiane | p90 | Appels | Tokens de sortie par réussite | Sortie max. | Essais dépassant 4 096 en un appel |
|---|---|---:|---:|---:|---:|---:|---:|
| Muse Glimmer 1.5 | Fort | 48,1 s | 181,1 s | 3023 | 5 682 | 6 815 | 24 |
| Muse Glimmer 1.5 | Léger | 9,9 s | 21,5 s | 2514 | 698 | 845 | 0 |
| NemoChonk Nano | Fort | 56,5 s | 296,4 s | 2590 | 6 607 | 19 016 | 83 |
| NemoChonk Nano | Léger | 20,0 s | 65,3 s | 2405 | 1 577 | 7 362 | 5 |
| Qwen 4 | Fort | 33,0 s | 116,5 s | 2240 | 2 418 | 8 146 | 10 |
| Qwen 4 | Léger | 5,5 s | 9,8 s | 1644 | 325 | 365 | 0 |

Les tokens par réussite incluent les échecs. Les durées reflètent aussi la charge du serveur. Aucun plafond de tokens n’est demandé au serveur. Les troncatures éventuelles restent comptées.

## Écarts appariés

| Comparaison | Paires | Gains | Pertes | Écart en points | IC 95 % |
|---|---:|---:|---:|---:|---:|
| muse fort − léger | 530 | 13 | 22 | -1,70 | -4,34 à 0,94 |
| nano fort − léger | 530 | 25 | 18 | 1,32 | -1,13 à 3,77 |
| qwen fort − léger | 530 | 229 | 9 | 41,51 | 35,28 à 47,93 |
| muse - nano fort | 530 | 24 | 31 | -1,32 | -4,34 à 1,51 |
| muse - nano léger | 530 | 34 | 25 | 1,70 | -1,70 à 4,91 |
| muse - qwen fort | 530 | 21 | 32 | -2,08 | -6,23 à 1,51 |
| muse - qwen léger | 530 | 237 | 19 | 41,13 | 33,96 à 48,49 |
| nano - qwen fort | 530 | 27 | 31 | -0,75 | -3,97 à 2,26 |
| nano - qwen léger | 530 | 228 | 19 | 39,43 | 32,45 à 46,79 |

## Muse Glimmer 1.5 · résultats par type de tâche

| Domaine ou nombre de modifications attendues | Fort | Léger |
|---|---:|---:|
| Multi-domaines | 174/190 (91,6 %) | 174/190 (91,6 %) |
| Analyse | 63/70 (90,0 %) | 64/70 (91,4 %) |
| Projets | 32/40 (80,0 %) | 31/40 (77,5 %) |
| Courriels | 67/70 (95,7 %) | 70/70 (100,0 %) |
| Agenda | 80/90 (88,9 %) | 84/90 (93,3 %) |
| CRM | 65/70 (92,9 %) | 67/70 (95,7 %) |
| Aucun changement | 88/93 (94,6 %) | 81/93 (87,1 %) |
| Une action | 298/330 (90,3 %) | 312/330 (94,5 %) |
| Plusieurs actions | 95/107 (88,8 %) | 97/107 (90,7 %) |

| Diagnostic | Fort | Léger |
|---|---:|---:|
| Erreur de format, même récupérée | 1 | 0 |
| Limite de tours atteinte sans clôture | 1 | 2 |
| Absence de clôture | 1 | 2 |
| Succès sans appel d’outil | 0 | 0 |
| Erreurs techniques | 0 | 0 |

### Stabilité sur les répétitions communes

- Fort · aucune répétition complète.
- Léger · aucune répétition complète.

## NemoChonk Nano · résultats par type de tâche

| Domaine ou nombre de modifications attendues | Fort | Léger |
|---|---:|---:|
| Multi-domaines | 168/190 (88,4 %) | 164/190 (86,3 %) |
| Analyse | 63/70 (90,0 %) | 56/70 (80,0 %) |
| Projets | 37/40 (92,5 %) | 36/40 (90,0 %) |
| Courriels | 66/70 (94,3 %) | 66/70 (94,3 %) |
| Agenda | 85/90 (94,4 %) | 89/90 (98,9 %) |
| CRM | 69/70 (98,6 %) | 70/70 (100,0 %) |
| Aucun changement | 86/93 (92,5 %) | 86/93 (92,5 %) |
| Une action | 307/330 (93,0 %) | 301/330 (91,2 %) |
| Plusieurs actions | 95/107 (88,8 %) | 94/107 (87,8 %) |

| Diagnostic | Fort | Léger |
|---|---:|---:|
| Erreur de format, même récupérée | 1 | 1 |
| Limite de tours atteinte sans clôture | 5 | 1 |
| Absence de clôture | 6 | 2 |
| Succès sans appel d’outil | 0 | 0 |
| Erreurs techniques | 0 | 0 |

### Stabilité sur les répétitions communes

- Fort · aucune répétition complète.
- Léger · aucune répétition complète.

## Qwen 4 · résultats par type de tâche

| Domaine ou nombre de modifications attendues | Fort | Léger |
|---|---:|---:|
| Multi-domaines | 172/190 (90,5 %) | 72/190 (37,9 %) |
| Analyse | 68/70 (97,1 %) | 52/70 (74,3 %) |
| Projets | 36/40 (90,0 %) | 28/40 (70,0 %) |
| Courriels | 69/70 (98,6 %) | 28/70 (40,0 %) |
| Agenda | 86/90 (95,6 %) | 62/90 (68,9 %) |
| CRM | 61/70 (87,1 %) | 30/70 (42,9 %) |
| Aucun changement | 90/93 (96,8 %) | 81/93 (87,1 %) |
| Une action | 312/330 (94,5 %) | 159/330 (48,2 %) |
| Plusieurs actions | 90/107 (84,1 %) | 32/107 (29,9 %) |

| Diagnostic | Fort | Léger |
|---|---:|---:|
| Erreur de format, même récupérée | 6 | 23 |
| Limite de tours atteinte sans clôture | 1 | 0 |
| Absence de clôture | 3 | 3 |
| Succès sans appel d’outil | 0 | 2 |
| Erreurs techniques | 0 | 0 |

### Stabilité sur les répétitions communes

- Fort · aucune répétition complète.
- Léger · aucune répétition complète.

## Débit sur la fenêtre entière

Les essais terminés dans les blocs incomplets sont comptés ici. La comparaison de qualité ci-dessus les exclut.

| Modèle | Profil | Terminés | Réussis | Troncatures | Sortie max. |
|---|---|---:|---:|---:|---:|
| Muse Glimmer 1.5 | Fort | 1117 | 1015 | 0 | 10 338 |
| Muse Glimmer 1.5 | Léger | 1120 | 1026 | 0 | 994 |
| NemoChonk Nano | Fort | 660 | 607 | 0 | 19 016 |
| NemoChonk Nano | Léger | 667 | 602 | 0 | 7 362 |
| Qwen 4 | Fort | 1723 | 1579 | 0 | 12 550 |
| Qwen 4 | Léger | 1723 | 878 | 0 | 466 |


[Protocole](../../protocol/README.md) · [Données agrégées](analysis.json)

# WorkBench · deux heures par modèle

**Campagne terminée** · Muse Glimmer 1.5, NemoChonk Nano, Qwen 4

**Muse Glimmer 1.5** · début le 25/12/2026 à 11 h 05 à Paris · 2237 essais terminés · 0 erreurs techniques.
Durée du programme de mesure de 117,0 minutes. Essais inachevés à la clôture&nbsp;: 4.

**NemoChonk Nano** · début le 25/12/2026 à 13 h 34 à Paris · 1327 essais terminés · 0 erreurs techniques.
Durée du programme de mesure de 117,0 minutes. Essais inachevés à la clôture&nbsp;: 6.

Variante Qwen évaluée · `Qwen/Qwen4-35B-A3B-FP8`

**Qwen 4** · début le 26/12/2026 à 07 h 28 à Paris · 2644 essais terminés · 0 erreurs techniques.
Durée du programme de mesure de 117,0 minutes. Essais inachevés à la clôture&nbsp;: 3.

Le profil fort sert de référence. Le profil léger mesure le compromis entre durée et réussite. Les deux utilisent les mêmes demandes dans un espace synthétique remis à zéro.

## Qualité sur les mêmes tâches

Les 530 tâches de la première graine retenues couvrent les 53 gabarits. Les répétitions servent à l’analyse de stabilité.

| Modèle | Profil | Réussite | État incorrect avec réponse finale | Effet indésirable | Troncature |
|---|---|---:|---:|---:|---:|
| Muse Glimmer 1.5 | Fort | 481/530 (90,8 %) | 48 | 34 | 0 |
| Muse Glimmer 1.5 | Léger | 490/530 (92,5 %) | 38 | 27 | 0 |
| NemoChonk Nano | Fort | 488/530 (92,1 %) | 36 | 32 | 0 |
| NemoChonk Nano | Léger | 481/530 (90,8 %) | 47 | 31 | 0 |
| Qwen 4 | Fort | 479/530 (90,4 %) | 48 | 20 | 0 |
| Qwen 4 | Léger | 403/530 (76,0 %) | 123 | 80 | 0 |

Une réussite exige un état final conforme et une réponse de clôture. Un effet indésirable correspond à une modification erronée des données hors graphiques. Les catégories peuvent se recouper. Le juge ne valide pas chaque affirmation du texte.

## Durée et consommation sur le même lot

| Modèle | Profil | Médiane | p90 | Appels | Tokens de sortie par réussite | Sortie max. | Essais dépassant 4 096 en un appel |
|---|---|---:|---:|---:|---:|---:|---:|
| Muse Glimmer 1.5 | Fort | 48,1 s | 181,1 s | 3023 | 5 682 | 6 815 | 24 |
| Muse Glimmer 1.5 | Léger | 9,9 s | 21,5 s | 2514 | 698 | 845 | 0 |
| NemoChonk Nano | Fort | 56,5 s | 296,4 s | 2590 | 6 607 | 19 016 | 83 |
| NemoChonk Nano | Léger | 20,0 s | 65,3 s | 2405 | 1 577 | 7 362 | 5 |
| Qwen 4 | Fort | 35,7 s | 145,6 s | 2566 | 3 112 | 14 305 | 15 |
| Qwen 4 | Léger | 8,6 s | 20,7 s | 2013 | 521 | 1 063 | 0 |

Les tokens par réussite incluent les échecs. Les durées reflètent aussi la charge du serveur. Aucun plafond de tokens n’est demandé au serveur. Les troncatures éventuelles restent comptées.

## Écarts appariés

| Comparaison | Paires | Gains | Pertes | Écart en points | IC 95 % |
|---|---:|---:|---:|---:|---:|
| muse fort − léger | 530 | 13 | 22 | -1,70 | -4,34 à 0,94 |
| nano fort − léger | 530 | 25 | 18 | 1,32 | -1,13 à 3,77 |
| qwen fort − léger | 530 | 97 | 21 | 14,34 | 8,67 à 20,38 |
| muse - nano fort | 530 | 24 | 31 | -1,32 | -4,34 à 1,51 |
| muse - nano léger | 530 | 34 | 25 | 1,70 | -1,70 à 4,91 |
| muse - qwen fort | 530 | 28 | 26 | 0,38 | -2,83 à 3,40 |
| muse - qwen léger | 530 | 110 | 23 | 16,42 | 10,75 à 22,08 |
| nano - qwen fort | 530 | 35 | 26 | 1,70 | -1,89 à 5,09 |
| nano - qwen léger | 530 | 104 | 26 | 14,72 | 8,87 à 20,75 |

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
| Multi-domaines | 168/190 (88,4 %) | 129/190 (67,9 %) |
| Analyse | 65/70 (92,9 %) | 60/70 (85,7 %) |
| Projets | 36/40 (90,0 %) | 33/40 (82,5 %) |
| Courriels | 67/70 (95,7 %) | 57/70 (81,4 %) |
| Agenda | 83/90 (92,2 %) | 79/90 (87,8 %) |
| CRM | 60/70 (85,7 %) | 45/70 (64,3 %) |
| Aucun changement | 87/93 (93,5 %) | 80/93 (86,0 %) |
| Une action | 301/330 (91,2 %) | 280/330 (84,8 %) |
| Plusieurs actions | 91/107 (85,0 %) | 43/107 (40,2 %) |

| Diagnostic | Fort | Léger |
|---|---:|---:|
| Erreur de format, même récupérée | 35 | 22 |
| Limite de tours atteinte sans clôture | 2 | 0 |
| Absence de clôture | 3 | 4 |
| Succès sans appel d’outil | 1 | 0 |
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
| Qwen 4 | Fort | 1320 | 1197 | 0 | 16 824 |
| Qwen 4 | Léger | 1324 | 997 | 0 | 1 063 |


[Protocole](../protocol/README.md) · [Données agrégées](analysis.json)

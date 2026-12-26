# Énergie et performances du GPU

**Le raisonnement long multiplie l'énergie par 4 à 8 selon le modèle. Il n'apporte un gain net de réussite qu'à Qwen.** Muse léger offre le meilleur compromis : 92,5 % de réussite pour environ 0,1 kWh les 1 000 tâches réussies.

## Mesure

- **Carte** : une NVIDIA RTX PRO 6000 Blackwell Server Edition, limitée à 450 W. Les trois modèles y sont passés l'un après l'autre.
- **Relevés** : un point toutes les 15 secondes pendant les 7 020 secondes de chaque campagne, soit 469 points et aucun trou.
- **Contrôle** : l'énergie calculée depuis la puissance et celle du compteur de la carte diffèrent de moins de 0,3 %.
- **Périmètre** : la carte GPU seule, sans le processeur, la ventilation ni l'alimentation du serveur.

## Par modèle

Les deux modes tournent ensemble, 15 essais en parallèle.

| | Muse | Nano | Qwen, second passage |
|---|---:|---:|---:|
| Puissance moyenne | 448 W | 382 W | 367 W |
| Énergie de la campagne | 874 Wh | 744 Wh | 715 Wh |
| Tâches réussies | 2 041 | 1 209 | 2 194 |
| **Énergie pour 1 000 réussites** | **428 Wh** | **615 Wh** | **326 Wh** |
| Énergie par token généré | 0,49 J | 0,55 J | 0,59 J |
| Tokens générés par seconde | 909 | 695 | 619 |
| Mémoire GPU réservée | 84 Gio | 94 Gio | 86 Gio |
| Part du cache des conversations utilisée, maximum | 8,5 % | 13,1 % | 6,9 % |
| Entrée relue depuis le cache | 79 % | 71 % | 65 % |
| Température maximale | 78 °C | 82 °C | 82 °C |

**Le modèle le plus économe par token n'est pas le plus économe par tâche.** Muse dépense le moins par token, Qwen le moins par réussite, car il génère moins de tokens.

## Par mode

La carte ne mesure pas chaque mode séparément. L'énergie est donc **estimée** en la répartissant de deux façons : selon les tokens générés, puis selon la durée des essais. Le tableau donne l'intervalle entre les deux. Réussite sur les 530 tâches de référence.

| Réglage | Réussite | Wh pour 1 000 réussites |
|---|---:|---:|
| Qwen sans raisonnement | 76,0 % | 87–105 |
| **Muse léger** | **92,5 %** | **99–120** |
| Nano léger | 90,8 % | 244–265 |
| Qwen avec raisonnement | 90,4 % | 510–525 |
| Muse fort | 90,8 % | 740–761 |
| Nano fort | 92,1 % | 963–984 |

| Passer du mode léger au mode fort | Énergie | Réussite |
|---|---:|---:|
| Muse | × 6,2 à 7,7 | − 1,7 point |
| Nano | × 3,6 à 4,0 | + 1,3 point |
| Qwen | × 4,9 à 6,1 | **+ 14,4 points** |

Pour Muse et Nano, ces écarts de réussite sont trop faibles pour conclure. Seul Qwen a clairement besoin de raisonner sur ces tâches.

**En euros**, à 0,20 €/kWh (hypothèse), 1 000 tâches réussies coûtent de 2 à 20 centimes d'électricité pour la carte, selon le réglage.

## Ce qui limite chaque modèle

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/signature-sombre.svg">
  <img src="../figures/signature.svg" alt="Activité du calcul, de la mémoire, puissance et cache par modèle">
</picture>

- **Muse sollicite le calcul.** Ses unités de calcul matriciel sont actives 53 % du temps, contre 12 % pour Nano et 18 % pour Qwen.
- **Nano et Qwen sollicitent la mémoire.** Elle transfère des données 62 % et 61 % du temps, contre 34 % pour Muse. Leurs noms annoncent 7 et 3 milliards de paramètres actifs par token : ils calculent peu, mais lisent beaucoup. C'est l'explication la plus probable, pas une mesure.
- **Muse atteint la limite de puissance.** Il reste autour de 450 W pendant presque toute la campagne, à 2 157 MHz en moyenne, contre 2 380 à 2 405 MHz pour les deux autres. La limite le ralentit probablement, mais le compteur de bridage de la carte est resté à zéro : ce n'est donc pas confirmé.
- **Nano et Qwen restent sous cette limite** la plupart du temps. Augmenter la puissance autorisée leur apporterait sans doute peu.
- **La place en mémoire ne limite aucun modèle.** Le serveur réserve son cache d'avance, mais les 15 essais n'en utilisent jamais plus de 13 %. Aucune requête n'a été interrompue faute de place. La carte pourrait donc accueillir plus d'essais en parallèle, avec un effet sur la vitesse qui reste à mesurer.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/chronologie-sombre.svg">
  <img src="../figures/chronologie.svg" alt="Puissance, activité de la mémoire et du calcul pendant deux heures, par modèle">
</picture>

## Pourquoi Muse écrit plus vite

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/decodage-sombre.svg">
  <img src="../figures/decodage.svg" alt="Durée d’une passe, tokens par passe, temps par token et acceptation des tokens proposés">
</picture>

- **Muse et Nano utilisent le décodage spéculatif**, qui propose plusieurs tokens d'avance et garde ceux que le modèle confirme. Ils en produisent en moyenne 3,4 et 2,2 par passe.
- **Qwen a tourné sans.** Le serveur a compté autant de passes que de tokens. Chacune de ses passes est pourtant la plus rapide : 22 ms, contre 49 pour Muse et 44 pour Nano. Sa vitesse mesurée n'est donc pas forcément son maximum. L'activation du décodage spéculatif reste à tester.
- **Les réglages diffèrent.** Muse propose presque toujours 7 tokens et le septième est accepté dans 14,5 % des cas. Nano en propose 3 et le troisième est accepté dans 20,6 % des cas. En proposer davantage à Nano pourrait l'accélérer, ce qui n'a pas été testé.

La vitesse par token n'explique pas tout. Muse léger est 3,6 fois plus rapide que Qwen avec raisonnement surtout parce qu'il écrit 4,5 fois moins de tokens par réussite.

## Où passe le temps

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/temps-modele-sombre.svg">
  <img src="../figures/temps-modele.svg" alt="Répartition du temps entre génération, lecture de la demande et reste">
</picture>

| | Muse | Nano | Qwen, second passage |
|---|---:|---:|---:|
| Premier token, médiane | 0,25 s | 0,48 s | 0,29 s |
| Premier token, p90 | 0,90 s | 1,87 s | 0,49 s |
| Tokens lus hors cache | 20,6 M | 15,3 M | 36,8 M |

- **Écrire prend neuf dixièmes du temps.** Pour accélérer un agent de ce type, il faut d'abord lui faire écrire moins de tokens. Accélérer les outils ou la lecture de la demande apporterait peu.
- **L'attente est négligeable**, moins de 0,2 % du temps. Les durées publiées ne sont pas gonflées par une file d'attente.
- Les délais du premier token sont estimés à partir des histogrammes du serveur.

## Limites

- Le serveur a renvoyé 3 erreurs de requête (codes 4xx) pendant le second passage de Qwen. Aucun essai publié ne signale d'erreur technique, et leur origine n'est pas connue.
- Une seule carte, une campagne par réglage, 15 essais en parallèle. L'énergie par tâche serait différente avec une autre charge.
- Les modèles n'ont pas la même quantification ni la même version du serveur. On compare des déploiements, pas seulement des modèles.
- 1 à 3 % des tokens générés ne viennent pas des essais publiés : essais inachevés ou autres usages. Leur énergie est comptée dans les totaux.
- L'énergie par mode est une estimation. Une mesure exacte demanderait une campagne séparée par mode.

## Refaire les calculs

Relevés dans [`data/gpu/`](../data/gpu), résultats dans [`energie.json`](energie.json) :

```bash
python3 scripts/energie.py
```

Le premier passage de Qwen figure aussi dans ces fichiers. Les compteurs du serveur sont dans [`serveur.json`](../data/gpu/serveur.json), les chiffres qui en découlent dans [`complements.json`](complements.json).

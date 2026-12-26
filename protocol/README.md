# Protocole `wb2h-v1`

Protocole fixé avant la comparaison. Tâches, ordre, limites et score sont identiques pour les trois modèles. Seuls la consigne et l'échantillonnage de Qwen ont changé au second passage, voir [`qwen/`](qwen/REGLE.md).

- **Tâches.** 530 tâches WorkBench issues de 53 gabarits, dix variantes chacun. Un bloc contient une variante par gabarit, jouée dans les deux profils, soit 106 essais.
- **Ordre.** Mélange déterministe (graine 20261225), profils alternés. Première passe avec la graine 42, puis 1051, 2077 et 3191 selon le temps disponible.
- **Score principal.** Dix premiers blocs complets communs aux trois modèles, soit les 530 tâches. Les essais des blocs incomplets ne servent qu'au débit.
- **Échantillonnage.** Température 1, top_p 0,95, top_k 64, même message système pour Muse, Nano et le premier passage de Qwen. Second passage de Qwen : paramètres de sa fiche officielle et consigne d'origine du banc.
- **Profils.** Fort : `reasoning_effort=high` pour Muse et Nano, `enable_thinking=true` pour Qwen. Léger : `low` pour Muse et Nano, `enable_thinking=false` pour Qwen.
- **Limites.** Aucun plafond de tokens demandé au serveur, 20 tours d'agent au maximum, 15 essais en parallèle, 7 020 secondes de mesure.
- **Intervalles à 95 %.** Bootstrap apparié par gabarit, stratifié par domaine, 2 000 tirages.

## Code

- `run.py` : programme exécuté pendant la campagne.
- `report.py` : calcul des indicateurs.
- `schedule.sha256` : empreinte de l'ordre des essais, contrôlée au démarrage.

`run.py` dépend du harnais `benchmarks/qwen_swarm` du dépôt [Adaptive Cognitive Orchestration](https://github.com/growthsystemes/adaptive-cognitive-orchestration/tree/96e6969d7e09583ec61960f2b347086a92717786), complété par [`harnais.patch`](harnais.patch) pour prendre en charge Muse et Nano. Il se lance depuis ce dépôt, pas depuis celui-ci. La version de Qwen ajoute seulement l'acceptation du nom `Qwen/Qwen4-35B-A3B-FP8` annoncé par le serveur. Les tâches, les requêtes et le calcul des scores sont inchangés.

Second passage de Qwen, dans [`qwen/`](qwen/REGLE.md) :

- `REGLE.md` : règle de choix écrite avant le pilote.
- `reglages.py`, `pilot.py`, `campagne.py` : réglages testés, pilote et campagne. Ils réutilisent `run.py` sans le modifier.
- `choix.json` : réglage retenu.

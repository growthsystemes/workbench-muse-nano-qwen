# Qwen 4 avec ses propres réglages · règle écrite avant le pilote (26/12/2026)

Motif : la campagne wb2h-v1 a appliqué à Qwen la consigne et l'échantillonnage de Muse.

**Pilote.** 160 tâches `dev` de WorkBench, 16 gabarits disjoints des 53 gabarits évalués, graine 42, huit réglages entrelacés.

**Candidats.** Uniquement les réglages aux paramètres recommandés par la fiche Qwen4-35B-A3B-FP8 : avec raisonnement température 1, top_p 0,95, top_k 20 ; sans raisonnement température 0,7, top_p 0,8, top_k 20, presence_penalty 1,5 (la fiche autorise 0 à 2 : 0 est aussi candidat). Consigne historique du banc, ou consigne historique plus directives de Muse. Les réglages à paramètres Muse servent au diagnostic et ne sont pas candidats.

**Choix.** Pour chaque profil, le candidat au plus grand nombre de réussites. Si la consigne historique avec presence_penalty recommandée est à 3 réussites ou moins du meilleur, elle est retenue. Sinon, à égalité, consigne historique d'abord, puis presence_penalty 1,5.

**Campagne.** Réglage retenu, mêmes 530 tâches, même calendrier, mêmes contrôles et même durée que wb2h-v1. Résultat publié quel qu'il soit, à côté du premier passage, sans autre essai de réglage sur les 530 tâches.

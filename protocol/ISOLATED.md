# Mesurer un seul profil par fenêtre

## Recalculer l’historique sans GPU

Depuis la racine du banc, exécuter les contrôles avec Python 3.12. La bibliothèque standard suffit pour les archives. Le fichier public reste distinct des preuves privées.

```bash
python3 -B scripts/verify.py
python3 -B scripts/energie.py
python3 -B scripts/complements.py
python3 -B scripts/export_site.py --check --audit /tmp/workbench-audit.json
python3 -B scripts/audit_report.py /tmp/workbench-rapport
python3 -B scripts/test_benchmarks.py
```

Le contrôle optionnel avec `HARNESS_ROOT` défini utilise le harnais installé et son cache local pour exécuter les 530 tâches avec des réponses simulées. Il ne contacte aucun serveur. Pour régénérer l’export versionné, retirer `--check`, puis relancer la vérification. Pour livrer le fichier validé, passer `--output /chemin/ontologie-website/src/content/site-benchmarks.json`. Le site valide le contrat strict au build. Aucun dossier d’essais ne doit entrer dans ses fichiers statiques.

### Sources et limites par graphique

| Indicateur | Source et périmètre | Unité et réserves |
|---|---|---|
| Réussite, rapidité, erreurs, domaines | `data/{muse,nano,qwen}/trials.jsonl`, blocs 0 à 9, graine 42, 530 cas par réglage | Effectifs et taux par domaine. L’état doit être correct, la réponse finale présente et le transport sans erreur. Les types d’erreur peuvent se recouvrir. |
| Délai et latence | Même lot, durée du harnais en ms | Médiane, P90 et P95 inclusifs, échecs compris. Huit seuils mesurés. Un point compte les réussites au plus tard au seuil, sur 530 essais. |
| Tokens par réussite | Sorties de tous les essais du lot divisées par ses réussites | Tokenizer et format de discussion du modèle servi par vLLM. Les traces historiques ne fixent pas toutes les révisions. Les entrées incluent le cache, les sorties le raisonnement déclaré. Le cache historique par essai reste indéterminé. |
| Comparateur | 15 paires par cas et graine, 53 gabarits de dix variantes chacun | Écart A moins B en points. Intervalle à 95 % sur 2 000 tirages de gabarits par domaine, graine 20261225. Aucun vote humain. |
| Énergie et coût par mode | `allocation-v1`, puissance moyenne des 469 mesures sur 7 020 s, répartition par tokens ou durées sur tous les essais terminés du mode | Wh GPU pour 1 000 réussites. Les deux estimations ne représentent pas une incertitude statistique. Le classement financier peut changer si elles se recouvrent. |
| Électricité par million | `data/gpu/*.csv`, différences des compteurs de joules et de tokens serveur sur les mêmes 7 020 s, modes réunis | kWh GPU par million généré, traitement des entrées inclus. Le contrôle par intégration trapézoïdale et les écarts avec les sorties terminées figurent dans l’audit. |
| Capacité | Uniquement les nouvelles fenêtres `load` | Débit sur temps mural, latence utilisateur et concurrence atteinte. Aucune conversion automatique en nombre d’utilisateurs. |

Le deuxième passage Qwen est le seul retenu. `light` signifie Non-thinking et `high` Thinking. L’audit conserve séparément la graine 1051. Nano y compte seulement 137 essais légers et 130 forts. Ne pas agréger plusieurs graines dans le classement actuel.

## Préparer la VM

Utiliser le [harnais et le correctif](README.md) indiqués pour le banc. Les 53 gabarits, le catalogue des outils WorkBench, le format CALL/FINAL, les 20 tours et le juge restent identiques. Les fichiers d’essais, traces d’appels, manifestes, paramètres et journaux restent sur un volume privé local. La procédure de réservation et le collecteur sont dans le dépôt gpu-server, dossier `workbench/`.

Définir `HARNESS_ROOT` vers la racine du harnais corrigé, `CACHE_DIR` vers son cache, `ASSETS_SHA` vers l’empreinte du paquet, `URL` vers la base privée de l’API compatible OpenAI, `RESULTS_DIR` vers un répertoire privé absolu. Définir les chemins absolus `BENCH_LEASE`, `BENCH_SAMPLE` et `BENCH_METADATA`. Le dernier désigne un objet JSON privé renseigné par l’opérateur.

| Clés | Contenu |
|---|---|
| revision, quantization, tokenizer, chatTemplate | Révisions exactes du modèle, du tokenizer et du format de dialogue, quantification effective |
| engine, speculative, cache | Moteur et version, décodage spéculatif, politique et état initial du cache |
| gpu, memoryMiB, reservedMiB, powerLimitW, driver | Nom complet, VRAM totale et réservation configurée en Mio, limite en W, pilote |

Vérifier que le GPU est dédié et le cache dans l’état convenu avant le lancement. Le préchauffage correspond à une requête identique hors fenêtre, graine 42, sur le profil ciblé. Attendre la vidange puis capturer les compteurs. Après la dernière tâche, le lanceur attend les appels restants et la vidange avant de fermer la fenêtre. Un écart de requêtes ou de tokens, une interruption ou une remise à zéro invalide l’export. Vérifier également l’intégrale de puissance et les alertes matérielles.

## Pilote et campagnes

Exemple pour le premier créneau réservé, après préparation de l’environnement privé et de la réservation associée à ce RUN_ID.

```bash
export TARGET=muse PROFILE=light WORKERS=15 SEEDS=42 PASSES=1
export RUN_ID=muse-light-r1 SERIES=quality SAFETY_SECONDS=86400 TASK_SECONDS=3600
python3 -B protocol/run.py
python3 -B scripts/verify.py "$RESULTS_DIR/$RUN_ID"
```

Les délais de sécurité de 24 h par fenêtre et de 1 h par tâche sont configurables. Chaque essai garde son ID non consécutif. Le lanceur sauvegarde le nouveau planning et son empreinte dans le répertoire du passage. En l’absence de PROFILE, le lanceur conserve le planning mixte historique.

Valider le pilote avant les cinq autres configurations. Utiliser les couples `muse/high`, `nano/light`, `nano/high`, `qwen/high` et `qwen/light`. Pour Qwen, lancer exclusivement `python3 -B protocol/qwen/campagne.py`. Chaque fenêtre utilise un RUN_ID neuf. Pour produire une seconde série sans écraser l’historique, passer six chemins privés et une date de publication explicite.

```bash
python3 -B scripts/export_site.py --isolated "$ML" "$MH" "$NL" "$NH" "$QH" "$QL" \
  --published "$PUBLICATION_DATE" --output "$RESULTS_DIR/isolated.json" --audit "$RESULTS_DIR/audit.json"
```

Pour la variabilité, exécuter trois fenêtres indépendantes à graine 42 en alternant les modèles. `python3 -B scripts/repeats.py "$R1" "$R2" "$R3"` donne les minima, médianes et maxima. Pour la robustesse, `SEEDS=42,1051 PASSES=2` produit un lot exploratoire exclu du classement.

## Charge et hypothèses économiques

Fixer les critères avant tout essai. Renseigner un fichier privé JSON avec `minSuccess`, `minWithin20`, `maxError` et `maxRelativeDrift` en fractions, `stableSeconds` et `maxP95Ms`. Le débit instantané de chaque intervalle intérieur doit rester dans la tolérance relative à la médiane. Le calcul du débit global couvre toute la fenêtre. Exclure les premières et dernières lectures uniquement pour contrôler la stabilité.

Utiliser `SERIES=load STREAM=1` et les mêmes 530 tâches à chaque palier de 1, 5, 10, 15, 25, 50 puis 100 travailleurs. Contrôler après chaque palier avec `python3 -B scripts/capacity.py --policy "$POLICY" --output "$REPORT" "$LOAD1" "$LOAD5"`, en passant tous les dossiers déjà terminés dans l’ordre. Le rapport JSON et les deux courbes SVG restent internes. Arrêter au premier refus ou incident. Le premier fragment généré reçu et le premier texte visible côté client restent distincts. Le temps interne au serveur ne peut pas être déduit du flux client. En mode non diffusé, ces délais restent inconnus.

Le [jeu d’hypothèses économiques](economics.example.json) reste séparé des mesures. Utiliser la puissance du serveur complet à la prise, GPU inclus une seule fois, puis appliquer le facteur de refroidissement. Comparer les coûts au même niveau de réussite et de délai. Aucun seuil de rentabilité ne peut être publié avec les seules mesures GPU.

# Guide des colonnes de l’étude

[Retour à l’étude](README.md) · [Script de calcul](../../scripts/raisonnement.py)

## Tables de calcul

Les fichiers CSV sont encodés en UTF-8 et utilisent la virgule comme séparateur.

- [traces.csv](traces.csv) contient les 10 934 essais, l’emplacement source et l’ordre des appels. Le pilote utilise d’autres tâches et ne doit pas être joint par identifiant de cas aux campagnes principales.
- [segments.csv](segments.csv) décrit les profils par graine et sous-groupe. Les segments se chevauchent. Le profil profils_complets agrège uniquement les réglages de référence comptant 530 tâches pour la graine. Les groupes fixe_avec et fixe_sans exigent une tentative de création et distinguent la recherche avant la première création. Le segment direct inclut uniquement « Créer un événement » et « Ajouter un prospect ».
- [transitions.csv](transitions.csv) mesure les changements entre A et B sur les mêmes cas. Gain signifie échec de A et réussite de B. Les jetons sont les variations cumulées B moins A. Les lignes au nom des gabarits détaillent les résultats sur dix variantes par graine complète. La ligne analyse concerne tout le domaine analytics. Les lignes du pilote comparent les deux consignes au sein de chaque paramétrage.
- [agenda_paires.csv](agenda_paires.csv) isole les 20 paires à heure imposée où seule une graine contient une recherche avant la création.
- [accord.csv](accord.csv) compare Muse léger à Qwen avec raisonnement. tools compare les suites de noms de tous les appels, w celles des écritures, writes le nombre d’écritures. Deux listes vides constituent un accord.
- [simulation.csv](simulation.csv) compte les verdicts et coûts en sélectionnant un seul essai préexistant par cas. La règle direct réserve le profil léger aux deux gabarits de création. La règle historique se fonde sur les neuf autres variantes du même gabarit en graine 42 et demande au moins deux réussites nettes de plus pour préférer le mode léger. Les règles ont été explorées après observation des données.
- [intervalles.csv](intervalles.csv) donne des écarts en points de pourcentage et les quantiles empiriques à 2,5 % et 97,5 % de 5 000 rééchantillonnages appariés par gabarit et domaine (graine 27122026). Toutes les variantes et répétitions d’un gabarit gardent le même poids. Les gabarits entièrement absents d’un sous-groupe ne contribuent pas au dénominateur de celui-ci.

## Notation

M désigne Muse, N Nano, Q le nouveau passage de Qwen et P son premier passage. Le suffixe l correspond à léger ou sans raisonnement, h à fort ou avec raisonnement. Le préfixe D reprend le nom du profil pilote. Les répétitions incomplètes sont fournies à titre descriptif.

- ok désigne une réussite. se reprend side_effect. terminal indique la présence d’une réponse finale. output mesure les tokens générés.
- miss désigne zéro tentative d’écriture malgré une action attendue. partial désigne au moins une tentative et moins d’appels d’écriture qu’attendu. more désigne un surplus. Ces compteurs ne dépendent pas du verdict.
- ok_plus et surplus_ok comptent les réussites avec surplus et les appels supplémentaires cumulés parmi ces réussites. ok_sans désigne une réussite sans écriture malgré une action de référence.
- post indique qu’au moins une écriture apparaît et que le dernier outil enregistré ne figure pas parmi les écritures. Il ne prouve aucune intention de contrôle. post_A et post_B sont limités aux paires réussies des deux côtés.
- Les tâches à deux écritures ou plus sont définies par la référence. Ce nombre sert à l’analyse, aucune règle simulée ne s’en sert pour choisir le modèle.

Aucune nouvelle inférence n’a été lancée. Les traces complètes des campagnes voisines mentionnées dans le rapport d’origine ne font pas partie du corpus public étudié.

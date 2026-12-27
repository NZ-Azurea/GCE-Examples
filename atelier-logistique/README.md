# Atelier logistique

Une journée d'expédition dans un entrepôt de vente en ligne. Les commandes partent d'un manifeste local. Le parcours comporte huit étapes, jusqu'à la clôture du stock et à la mesure des résultats de la journée.

## Ouvrir dans GCE

1. Ouvre le dossier `atelier-logistique`.
2. Pour le test de compréhension, utilise [le questionnaire](questions.md) avant de lancer le graphe ou de consulter le code.
3. Double-clique sur un sous-graphe pour explorer son détail et reviens au graphe principal avec la navigation GCE.
4. Si nécessaire, prépare l'environnement Python dans **Setup**, puis lance **Run**. Aucun service externe ni paquet Python tiers n'est nécessaire.
5. Le port public `summary` fournit le bilan JSON et le bloc « Issues des commandes » affiche la matrice des statuts. Le cadre Pilotage rappelle l'ordre des sept lignes.

Chaque lancement part du même jeu local de commandes, dont les articles, délais, stocks et incidents sont déterministes. Les montants sont calculés en centimes et les horaires en minutes depuis minuit. Le code se trouve dans `src/atelier.py`.

## Après le test

Le [corrigé](corrige.md) explique le processus. Le [résultat de référence](oracle.json) contient le bilan attendu. Pour rejouer et vérifier les calculs directement avec Python, exécute `python -B verifier_oracle.py` depuis ce dossier.

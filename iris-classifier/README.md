# Iris · Classification dans GCE

Le graphe prédit l’espèce d’une fleur à partir de quatre mesures. Il entraîne un classifieur linéaire par descente de gradient stochastique sur 120 fleurs et en réserve 30 pour l’évaluation. Les trois classes sont équilibrées dans les deux lots.

## Premier lancement sous Windows x64

1. Ouvrir ce dossier avec **File → Open project folder…**. Utiliser **Fit graph** pour cadrer les 12 blocs.
2. Dans **Project setup → Python**, activer Python si nécessaire puis cliquer sur **Prepare environment**. Prévoir uv, Python 3.13, CMake et une chaîne C++ compatible. La préparation installe les dépendances verrouillées et compile l’extension locale avec scikit-build-core et pybind11.
3. Cliquer sur **Run project** sans entrée. Le téléchargement nécessite Internet uniquement si le cache manque ou ne correspond plus au fichier attendu.

## Lire les résultats

Dans la console, ouvrir **Visualizers** et choisir la sortie à afficher. Les deux courbes reçoivent chacune 5 000 points quand `train_model` termine. La matrice apparaît quand `evaluate` renvoie les résultats du test. Pour consulter les logs, ouvrir les observations du bloc concerné.

| Bloc | Observation |
| --- | --- |
| cache_iris | Logs indique le téléchargement ou le cache vérifié par SHA-256. |
| load_iris | Lecture des 150 lignes et encodage des classes. |
| split_by_class | Séparation stratifiée avec graine 42. |
| normalize_cpp | Moyennes et écarts-types calculés uniquement sur le lot d’entraînement. |
| train_model | Deux blocs **Curve · values** reçoivent `train_model.loss` et `train_model.accuracy` sur 5 000 époques d’entraînement. |
| predict | Le modèle et les données normalisées arrivent par deux liens distincts. |
| evaluate | Calcul de l’exactitude, du F1 macro et de la matrice sur les 30 fleurs réservées. |
| evaluate.confusion | Le bloc **Matrix · values** propose **Values** et **Heatmap**. Les lignes représentent les vraies classes et les colonnes les prédictions, dans l’ordre setosa, versicolor, virginica. |
| show_metrics | Formate le résumé du test et le transmet à la sortie publique. |
| Public output | Résumé des scores. |

La référence locale donne 28 bonnes prédictions sur 30 (93,3 %). Ce petit échantillon sert à vérifier le pipeline. Il ne suffit pas pour estimer précisément la performance en production.

## Modifier le projet

Les fonctions se trouvent dans [src/iris_pipeline.py](src/iris_pipeline.py). Les ports annotés `object` transfèrent une seule fois la référence Python dans le même worker Warm. Garder les huit fonctions dans le même groupe séquentiel. Les données d’entraînement et de test sortent de `normalize_cpp` par deux champs indépendants de `Datasets`. Le bloc `predict` reçoit le classifieur scikit-learn entraîné et le lot de test. Seuls le chemin du fichier et le résumé sont des chaînes de caractères.

Pour recréer `normalize_cpp`, `train_model` ou `evaluate`, choisir les sorties nommées (**Fields**). Les sorties `training` et `holdout` de `normalize_cpp` vont respectivement à `train_model` et à `predict`.

Le modèle est réentraîné à chaque Run. Seules les données sont mises en cache, dans `gce-demo-cache/iris/bezdekIris.data` à la racine du projet. Supprime ce fichier pour forcer le téléchargement au prochain Run. Une empreinte incorrecte déclenche un nouveau téléchargement avant remplacement du fichier.

Le binding [iris_scaler](bindings/cpp/src/main.cpp) reçoit les mesures via pybind11 et renvoie deux matrices NumPy. Après une modification C++, choisir **Project setup → Python → Dependencies & files → Rebuild local packages**.

## Données

R. A. Fisher (1936), [Iris](https://doi.org/10.24432/C56C76), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Le bloc télécharge le fichier corrigé bezdekIris.data. Les mesures sont standardisées en mémoire.

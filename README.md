# GCE Examples

Neuf **projets de test** pour GCE Monolith `v0.0.1-alpha` sous Windows x64. Ils servent à vérifier l'installation, l'éditeur et l'exécution. Ils peuvent changer avec les prochaines versions de l'alpha.

## Premier essai

1. Installe GCE séparément et [télécharge les exemples en ZIP](https://github.com/NZ-Azurea/GCE-Examples/archive/refs/heads/main.zip).
2. Décompresse l'archive dans un dossier accessible en écriture. Dans GCE, choisis **File → Open project folder…** et ouvre **tiny-regression**, le dossier qui contient son `project.gce.json`.
3. Dans **Setup**, prépare l'environnement Python avec uv, puis lance **Run** avec les valeurs par défaut. La régression doit approcher `y = 2x + 1` en 80 étapes.

Pour la détection automatique, copie les dossiers individuels directement dans le répertoire `Projects` de GCE. Conserve leurs sous-dossiers. La racine du dépôt regroupe les exemples et ne constitue pas un projet à ouvrir.

## Choisir un test

| Projet | À vérifier | Prérequis principaux |
| --- | --- | --- |
| [Tiny regression](tiny-regression/) | Courbe de perte et prédictions sur CPU | Python 3.12+, uv |
| [Greeter](python-greeter/) | Entrées publiques et appel d'un projet enfant | Python 3.12+, uv |
| [Atelier logistique](atelier-logistique/) | Navigation entre sous-graphes et contrôle du bilan | Python, uv |
| [Blocs natifs](native-blocks/) | Graphe vide à assembler, 21 → 42 → 43 | Cargo, CMake, Ninja, MinGW |
| [Bindings Python](python-native-bindings/) | Appels Rust et C++ depuis Python | Python 3.13, uv, Cargo, CMake, compilateur C++ |
| [Iris](iris-classifier/) | Classification, courbes et matrice de confusion | Python 3.13, uv, CMake, C++ |
| [Iris avec boucle](iris-training-loop/) | Une époque par tour de sous-graphe | Même environnement qu'Iris |
| [Réseau hydrique](reseau-hydrique/) | Bilan de 36 secteurs | Compiler la DLL **avant le premier Run** selon le guide du projet |
| [MLP](mlp-demo/) | Entraînement sur GPU avec une bibliothèque liée | Python 3.12, uv, PyTorch, GPU NVIDIA compatible |

La préparation peut télécharger des dépendances et compiler du code local. Consulte les sources avant d'autoriser l'exécution. Aucun jeton ni compte cloud n'est requis par les exemples.

## Droits et données

Les créations originales sont [tous droits réservés](LICENSE). Ce dépôt public ne distribue ni GCE ni ses exécutables.

- Les deux projets Iris téléchargent au premier lancement le jeu [Iris de R. A. Fisher](https://doi.org/10.24432/C56C76), UCI Machine Learning Repository, sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Les mesures sont normalisées localement.
- MLP contient 150 images issues de [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist). Voir la [licence MIT de Zalando](mlp-demo/LICENSE.fashion-mnist) et la [provenance](mlp-demo/README.md).
- Les dépendances téléchargées séparément conservent leurs licences respectives.

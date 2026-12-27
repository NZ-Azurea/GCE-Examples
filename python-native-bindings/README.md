# Python Native Bindings

Ouvre ce dossier dans GCE avec **File → Open project folder…**. Le graphe possède deux fonctions Python dans `src/local_lib.py`. Elles appellent le module Rust compilé par maturin et Cargo puis le module C++ compilé par scikit-build-core et CMake.

1. Rends uv, Cargo et la chaîne C++ accessibles sur la machine. Le projet utilise Python 3.13 sous Windows. La préparation peut télécharger des dépendances et lancer les outils de compilation.
2. Choisis **Project setup → Python → Prepare environment**. uv lit les deux chemins dans `pyproject.toml` et installe les extensions dans l’environnement du projet.
3. Dans le bloc d’entrée `value`, saisis `21`. Lance **Run project**. Rust double la valeur, puis C++ ajoute 1. La sortie `answer` vaut `43`.
4. Pour essayer une recompilation, remplace `+ 1LL` par `+ 2LL` dans `bindings/cpp/src/main.cpp`, enregistre puis choisis **Project setup → Python → Dependencies & files → Rebuild local packages**. Relance le graphe pour obtenir `44`. Le multiplicateur se trouve dans `bindings/rust/src/lib.rs`.

Les deux ports publics utilisent du texte. Les fonctions Python convertissent les valeurs en entiers pour les appels natifs. Les sources et les verrous sont fournis. Les bibliothèques sont compilées localement. Une erreur de compilation se lit dans **Preparation output**.

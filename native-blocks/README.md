# Blocs natifs Rust et C++

Le graphe principal est volontairement vide. Ouvre ce dossier pour tester l'ajout de blocs depuis les sources. La chaîne attendue double 21 en Rust puis ajoute 1 en C++ pour obtenir 43.

## Vérification hors éditeur sous Windows x64

Depuis ce dossier, avec Cargo, CMake 3.21+, Ninja et g++ MinGW UCRT64 dans le PATH, lance dans PowerShell

~~~powershell
cargo build --manifest-path rust/Cargo.toml --release --locked --target-dir build/cargo
cmake -S . -B build/cmake -G Ninja -DCMAKE_CXX_COMPILER=g++ -DCMAKE_BUILD_TYPE=Release "-DRUST_LIBRARY=$PWD/build/cargo/release/native_double.dll"
cmake --build build/cmake
ctest --test-dir build/cmake --output-on-failure
~~~

# Réseau hydrique

Ce projet GCE simule une relève synthétique sur 36 secteurs répartis dans six régions. Les bilans suivent le captage, la potabilisation, la réserve incendie, la distribution et les stocks. Toutes les valeurs métier sont des entiers.

1. Ouvre `reseau-hydrique` dans GCE. Compile la DLL avec les commandes ci-dessous avant le premier Run.
2. Dans **Project setup → Python**, préparer l'environnement. Le projet a été vérifié avec Python 3.13 et la DLL compilée pour Windows x64.
3. Dans **Main**, ajuster le graphe à la vue. Lancer **Run project**. La sortie `summary` détaille les 36 bilans. Les deux matrices donnent le volume disponible et le déficit. Chaque ligne représente une région et chaque colonne un secteur de la région.
4. Chercher **Secteur 36** pour suivre ses blocs jusqu'au bilan matière, ou ouvrir **Aiguillage tarifaire** pour inspecter les voies normale et de secours.

La relève part du jour 17 et **Repeat** effectue trois corrections. Les tarifs des jours 20 et 21 sont 40 et 63. Le captage synthétique est de 40 950 m³. Les 36 secteurs distribuent 30 848 m³, conservent 467 m³ en stock et constatent 3 970 m³ de demande non satisfaite. Le programme `oracle.py` donne le résultat détaillé indépendamment de GCE et du code exécuté par ses blocs.

Les 38 sous-graphes sont appelés directement depuis Main. Les dossiers de graphes permettent de les parcourir sur cinq niveaux. Les 36 secteurs utilisent chacun **Repeat = 1** pour exécuter leur chaîne dans un seul groupe Warm. Avec des appels Python opaques séparés, un lancement d'ensemble atteint la borne actuelle de 64 candidats d'effets.

## Recompiler la mesure native sous Windows

Depuis ce dossier, avec CMake et Visual Studio Build Tools installés, reconstruire le produit et remplacer la ressource déclarée. Le code est dans `native/bilan_eau.c`. Le bloc **Lire le compteur natif** utilise le symbole C `volume_mesure` par l'intermédiaire du binding Python `ctypes`.

~~~powershell
cmake -S native -B build/native -G "Visual Studio 17 2022" -A x64
cmake --build build/native --config Release
New-Item -ItemType Directory -Force lib | Out-Null
Copy-Item build/native/Release/bilan_eau.dll lib/bilan_eau.dll
~~~

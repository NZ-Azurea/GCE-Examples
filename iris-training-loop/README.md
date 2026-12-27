# Iris — Boucle d’entraînement

Le graphe principal prépare les données, entraîne un modèle puis évalue ses prédictions sur 30 fleurs réservées au test. Le sous-graphe **Train epoch** décrit un tour. Le nombre de tours se règle dans GCE.

## Essayer la boucle

1. Ouvre le dossier de ce projet dans GCE. Si nécessaire, prépare l’environnement Python dans **Setup**. La normalisation C++ utilise CMake et un compilateur C++. Le premier lancement télécharge Iris depuis UCI et le met en cache.
2. Double-clique sur **Train epoch** pour voir les trois fonctions. Reviens au graphe principal pour lancer l’entraînement complet.
3. Sélectionne le bloc **Train epoch** d’un simple clic. Dans **Inspector**, règle **Repeat count**, clique sur **Apply repeat count** et enregistre.
4. Lance **Run**. Regarde les courbes de perte et de précision dans **Visualizers**, puis la matrice de confusion. Les lignes représentent les classes réelles et les colonnes les prédictions.

## Ce qui se répète

`begin_training → [fit_epoch → score_epoch → publish_curves] × N → finish_training`

- `begin_training` initialise une seule fois le modèle et son historique.
- `fit_epoch` entraîne le modèle sur les données d’apprentissage pendant un tour.
- `score_epoch` ajoute une mesure de perte et de précision sur ces données.
- `publish_curves` envoie les nouveaux points par lots de 125 et renvoie l’état du modèle au tour suivant.
- `finish_training` fournit le modèle entraîné et les deux courbes complètes, dernier lot inclus.

Laisse ces blocs dans le même groupe Warm. L’état a un seul successeur à chaque étape. Le modèle reste en mémoire entre deux tours. Chaque nouveau Run repart du modèle initial.

| Repeat count | Résultat à observer |
| --- | --- |
| 1 | Un seul passage, utile pour le Debug bloc par bloc |
| 3 | Trois points finaux, aucun lot en direct |
| 251 | Deux lots de 125 points en direct et 251 points par courbe finale |
| 5 000 | Réglage initial. 40 lots par courbe et évaluation finale sur 30 fleurs |

Le compteur appartient à GCE. Le code Python effectue une époque à la fois. Aucun appel récursif n’est nécessaire.

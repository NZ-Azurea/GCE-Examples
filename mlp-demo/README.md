# MLP sur Fashion-MNIST

Ouvre le dossier `mlp-demo` dans GCE. Prépare l'environnement de la bibliothèque liée dans **Setup**. Ce test nécessite Python 3.12, PyTorch 2.10.0 (cu130) et un GPU NVIDIA avec pilote compatible CUDA. Le téléchargement de PyTorch est volumineux.

Le graphe enchaîne **Dataset → Prepare → Train → Evaluate**. Les quatre blocs utilisent la [version figée de la bibliothèque](vendor/library/mlp-158d76a0/). GCE vérifie son empreinte avant de charger ses sources. Pour expérimenter, modifie la [copie de travail](child/). Le graphe principal conserve sa version tant que tu ne mets pas la référence à jour.

## Dataset provenance

Dataset returns a bundled, real Fashion-MNIST subset: the first 10 training and
5 test images of each of the 10 classes in the [official Zalando dataset](https://github.com/zalandoresearch/fashion-mnist),
150 images total. The uncompressed subset is SHA-256
`02342a60c25a2d9b1eb9717e8433ef3bfe9bc8c493a691c4f743b8110f6327b4`.
The upstream copyright and MIT permission notice is included in
[`LICENSE.fashion-mnist`](LICENSE.fashion-mnist).
It was selected from the four official `data/fashion/*.gz` files; their SHA-256
digests, in train-images, train-labels, test-images, test-labels order, are:

```text
3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84
a04f17134ac03560a47e3764e11b92fc97de4d1bfaf8ba1a3aa29af54cc90845
346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073
67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5
```

No dataset download occurs during execution. This tiny balanced sample proves
the data and artifact path; its accuracy is not a benchmark result. There is no
simulated download or staging delay.

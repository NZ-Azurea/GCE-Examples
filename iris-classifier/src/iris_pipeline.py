"""Classify Iris flowers in GCE. Only cache_iris can access the network."""

import hashlib
from typing import NamedTuple
from pathlib import Path
import tempfile
from urllib.request import urlopen

import iris_scaler
import numpy as np
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, log_loss
from sklearn.model_selection import train_test_split


URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/iris/bezdekIris.data"
SHA256 = "0fed2a99db77ec533a62dc66894d3ec6df3b58b6a8f3cf4a6b47e4086b7f97dc"
SPECIES = ("Iris-setosa", "Iris-versicolor", "Iris-virginica")
SEED = 42
EPOCHS = 5000


def cache_iris(args = []) -> str:
    """Reuse the verified UCI file across runs in this project folder."""
    folder = Path.cwd() / "gce-demo-cache" / "iris"
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / "bezdekIris.data"
    if file.is_file() and hashlib.sha256(file.read_bytes()).hexdigest() == SHA256:
        print("Iris cache hit · SHA-256 verified · offline", flush=True)
        return str(file)
    print("Iris cache miss · downloading from UCI", flush=True)
    with urlopen(URL, timeout=20) as response:
        data = response.read(65536)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Unexpected Iris content. The cache has not been replaced.")
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
        tmp.write(data)
    partial = Path(tmp.name)
    try:
        partial.replace(file)
    finally:
        partial.unlink(missing_ok=True)
    return str(file)


class Datasets(NamedTuple):
    training: object
    holdout: object


def load_iris(path: str) -> object:
    rows = np.loadtxt(path, delimiter=",", dtype=str)
    features = rows[:, :4].astype(float)
    labels = np.array([SPECIES.index(name) for name in rows[:, 4]])
    print(f"Loaded {len(labels)} flowers · {features.shape[1]} features", flush=True)
    return features, labels


def split_by_class(samples: object) -> object:
    features, labels = samples
    return train_test_split(features, labels, test_size=0.2, stratify=labels, random_state=SEED)


def normalize_cpp(split: object) -> Datasets:
    train, test, y_train, y_test = split
    x_train, x_test = iris_scaler.standardize(train, test)
    print(f"C++ standardization · fit {len(x_train)} · holdout {len(x_test)}", flush=True)
    return Datasets((x_train, y_train), (x_test, y_test))


class Training(NamedTuple):
    model: object
    loss: list
    accuracy: list


def train_model(dataset: object) -> Training:
    losses = []
    accuracies = []
    features, labels = dataset
    model = SGDClassifier(loss="log_loss", learning_rate="constant", eta0=0.04, random_state=SEED)
    counter=0
    for _ in range(EPOCHS):
        if (_+1)%int(EPOCHS/10) == 0:
            counter += 1
            print(f"{counter*10}% Training Please wait")
        model.partial_fit(features, labels, classes=np.arange(len(SPECIES)))
        loss = log_loss(labels, model.predict_proba(features))
        losses.append(float(loss))
        accuracies.append(float(model.score(features, labels)))
    return Training(model, losses, accuracies)


def predict(model: object, dataset: object) -> object:
    x_test, y_test = dataset
    return y_test, model.predict(x_test)


class Evaluation(NamedTuple):
    scores: object
    confusion: list


def evaluate(predictions: object) -> Evaluation:
    actual, predicted = predictions
    matrix = confusion_matrix(actual, predicted, labels=np.arange(len(SPECIES)))
    accuracy = float(accuracy_score(actual, predicted))
    macro_f1 = float(f1_score(actual, predicted, average="macro"))
    print("Actual rows, predicted columns · Setosa / Versicolor / Virginica", flush=True)
    print(matrix, flush=True)
    scores = accuracy, macro_f1, matrix.trace(), matrix.sum()
    return Evaluation(scores, matrix.tolist())


def show_metrics(scores: object) -> str:
    accuracy, macro_f1, correct, total = scores
    summary = f"Accuracy {accuracy:.1%} · F1 macro {macro_f1:.3f} · {correct}/{total}"
    print(summary, flush=True)
    return summary


def print_summary(summary: str) -> str:
    print("GCE test", summary, flush=True)
    return summary


class ClassMetrics(NamedTuple):
    precision: list
    recall: list


def class_metrics(confusion: list) -> ClassMetrics:
    matrix = np.asarray(confusion)
    correct = matrix.diagonal()
    predicted = matrix.sum(axis=0)
    actual = matrix.sum(axis=1)
    precision = np.divide(correct, predicted, out=np.zeros(len(correct)), where=predicted != 0).tolist()
    recall = np.divide(correct, actual, out=np.zeros(len(correct)), where=actual != 0).tolist()
    return ClassMetrics(precision, recall)


def class_metrics_table(precision: list, recall: list) -> list:
    table = [[p, r] for p, r in zip(precision, recall)]
    return table


def format_class_report(precision: list, recall: list) -> str:
    lines = [f"{species}: precision {p:.1%}, recall {r:.1%}" for species, p, r in zip(SPECIES, precision, recall)]
    report = "\n".join(lines)
    return report


def print_class_report(summary: str, report: str) -> str:
    print("Class metrics (precision / recall):", flush=True)
    print(report, flush=True)
    return summary

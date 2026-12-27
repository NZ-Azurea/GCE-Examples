"""Classify Iris flowers in a GCE Repeat graph. Only cache_iris can access the network."""

import hashlib
from gce_runtime import report_view
from typing import NamedTuple, cast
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



def cache_iris() -> str:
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


# Worker-local objects keep their identity on graph edges. Declare their shapes
# here for static analysis without converting arrays or the estimator.
Samples = tuple[np.ndarray, np.ndarray]
TrainingState = tuple[Samples, SGDClassifier, list[float], list[float], int]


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
    features, labels = cast(Samples, samples)
    return train_test_split(features, labels, test_size=0.2, stratify=labels, random_state=SEED)


def normalize_cpp(split: object) -> Datasets:
    train, test, y_train, y_test = cast(list[np.ndarray], split)
    x_train, x_test = iris_scaler.standardize(train, test)
    print(f"C++ standardization · fit {len(x_train)} · holdout {len(x_test)}", flush=True)
    return Datasets((x_train, y_train), (x_test, y_test))


class Training(NamedTuple):
    model: object
    loss: list
    accuracy: list


def begin_training(samples: object) -> object:
    model = SGDClassifier(loss="log_loss", learning_rate="constant", eta0=0.04, random_state=SEED)
    return samples, model, [], [], 0


def fit_epoch(state: object) -> object:
    """One update. Repeat owns the loop and the state has one successor."""
    (features, labels), model, *_ = cast(TrainingState, state)
    model.partial_fit(features, labels, classes=np.arange(len(SPECIES)))
    return state


def score_epoch(state: object) -> object:
    """Measure the model after this update, before the next epoch."""
    (features, labels), model, losses, accuracies, _ = cast(TrainingState, state)
    losses.append(float(log_loss(labels, model.predict_proba(features))))
    accuracies.append(float(model.score(features, labels)))
    return state


def publish_curves(state: object) -> object:
    """Send only new points and pass training state back to Repeat."""
    samples, model, losses, accuracies, sent = cast(TrainingState, state)
    epoch = len(losses)
    if epoch % 500 == 0:
        print(f"{epoch} epochs", flush=True)
    # Each graph iteration records a point. Only new samples cross the worker boundary.
    if epoch % 125 == 0:
        for channel, values in (("loss", losses), ("accuracy", accuracies)):
            result = report_view(
                "live-" + channel,
                {"id": "gce.ui.visualizer.curve", "version": "0.1.0"},
                values[sent:],
                data_contract={"id": "gce.ui.curve_data", "version": "0.1.0"},
                append_from=sent,
            )
            if not result["submitted"]:
                print(result["diagnostic"])
        sent = epoch
    return samples, model, losses, accuracies, sent


def finish_training(dataset: object) -> Training:
    _, model, losses, accuracies, _ = cast(TrainingState, dataset)
    print(f"Completed {len(losses)} epochs", flush=True)
    return Training(model, losses, accuracies)


def predict(model: object, dataset: object) -> object:
    x_test, y_test = cast(Samples, dataset)
    return y_test, cast(SGDClassifier, model).predict(x_test)


class Evaluation(NamedTuple):
    scores: object
    confusion: list


def evaluate(predictions: object) -> Evaluation:
    actual, predicted = cast(Samples, predictions)
    matrix = confusion_matrix(actual, predicted, labels=np.arange(len(SPECIES)))
    accuracy = float(accuracy_score(actual, predicted))
    macro_f1 = float(f1_score(actual, predicted, average="macro"))
    print("Actual rows, predicted columns · Setosa / Versicolor / Virginica", flush=True)
    print(matrix, flush=True)
    scores = accuracy, macro_f1, int(matrix.trace()), int(matrix.sum())
    return Evaluation(scores, matrix.tolist())


def show_metrics(scores: object) -> str:
    accuracy, macro_f1, correct, total = cast(tuple[float, float, int, int], scores)
    summary = f"Accuracy {accuracy:.1%} · F1 macro {macro_f1:.3f} · {correct}/{total}"
    print(summary, flush=True)
    return summary

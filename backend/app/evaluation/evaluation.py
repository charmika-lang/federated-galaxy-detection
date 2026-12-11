"""Classification and anomaly metrics. Missing inputs stay null, never invented."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
TASK_LABELS = {
    "smooth_featured": ["not_smooth_featured", "smooth_featured"],
    "edge_on": ["not_edge_on", "edge_on"],
    "spiral": ["not_spiral", "spiral"],
    "bar": ["no_bar", "bar"],
    "merger": ["no_merger", "merger"],
}

def _finite(value: float | None) -> float | None:
    if value is None or not math.isfinite(value):
        return None
    return float(value)


def classification_metrics(
    labels: np.ndarray,
    probabilities: np.ndarray,
    task_name: str,
) -> dict[str, Any]:

    from sklearn.metrics import (
        accuracy_score,
        balanced_accuracy_score,
        confusion_matrix,
        f1_score,
        precision_score,
        recall_score,
    )

    labels = np.asarray(labels).astype(int)
    probabilities = np.asarray(probabilities, dtype=np.float64)

    if len(labels) != len(probabilities):
        raise ValueError("Labels and probabilities must have equal lengths.")

    if len(labels) == 0:
        return {
            "n": 0,
            "positive": 0,
            "negative": 0,
            "status": "Not yet evaluated",
        }

    if not np.isfinite(probabilities).all():
        raise ValueError("Probabilities contain non-finite values.")

    predictions = (probabilities >= 0.5).astype(int)

    positive = int(labels.sum())
    negative = int(len(labels) - positive)

    matrix = confusion_matrix(
        labels,
        predictions,
        labels=[0, 1],
    ).tolist()

    metrics = {
        "n": int(len(labels)),
        "positive": positive,
        "negative": negative,
        "accuracy": _finite(float(accuracy_score(labels, predictions))),
        "balanced_accuracy": _finite(
            float(balanced_accuracy_score(labels, predictions))
        ),
        "macro_f1": _finite(
            float(f1_score(labels, predictions, average="macro", zero_division=0))
        ),
        "precision": _finite(
            float(precision_score(labels, predictions, average="macro", zero_division=0))
        ),
        "recall": _finite(
            float(recall_score(labels, predictions, average="macro", zero_division=0))
        ),
        "confusion_matrix": matrix,
        "confusion_labels": TASK_LABELS.get(
            task_name,
            ["negative", "positive"],
        ),
        "expected_calibration_error": expected_calibration_error(
            labels,
            probabilities,
        ),
        "status": "ok",
    }

    return metrics


def expected_calibration_error(labels: np.ndarray, probabilities: np.ndarray, n_bins: int = 10) -> float | None:
    if len(labels) == 0:
        return None
    probabilities = np.asarray(probabilities, dtype=np.float64)
    labels = np.asarray(labels).astype(int)
    confidence = np.where(probabilities >= 0.5, probabilities, 1.0 - probabilities)
    predictions = (probabilities >= 0.5).astype(int)
    correct = (predictions == labels).astype(np.float64)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    error = 0.0
    for index in range(n_bins):
        if index == 0:
            mask = (confidence >= edges[index]) & (confidence <= edges[index + 1])
        else:
            mask = (confidence > edges[index]) & (confidence <= edges[index + 1])
        if int(mask.sum()) == 0:
            continue
        error += float(mask.mean()) * abs(float(correct[mask].mean()) - float(confidence[mask].mean()))
    return _finite(error)


def anomaly_metrics(
    labels: np.ndarray,
    scores: np.ndarray,
    threshold: float | None,
    k: int,
    fpr_target: float,
) -> dict[str, Any]:
    from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve

    labels = np.asarray(labels).astype(int)
    scores = np.asarray(scores, dtype=np.float64)
    result: dict[str, Any] = {
        "n": int(len(labels)),
        "n_positive": int(labels.sum()) if len(labels) else 0,
        "status": "ok",
    }
    if len(labels) == 0 or len(np.unique(labels)) < 2:
        result["status"] = "Not yet evaluated"
        result["reason"] = "Anomaly ranking needs both a positive and a negative class in this split."
        result["auroc"] = None
        result["auprc"] = None
        return result
    result["auroc"] = _finite(float(roc_auc_score(labels, scores)))
    result["auprc"] = _finite(float(average_precision_score(labels, scores)))
    order = np.argsort(-scores)
    k_eff = min(int(k), len(labels))
    top = labels[order[:k_eff]]
    result["precision_at_k"] = _finite(float(top.mean())) if k_eff else None
    result["k"] = k_eff
    fpr, tpr, roc_thresholds = roc_curve(labels, scores)
    eligible = np.where(fpr <= fpr_target)[0]
    if len(eligible):
        chosen = eligible[np.argmax(tpr[eligible])]
        result["recall_at_fpr"] = _finite(float(tpr[chosen]))
        result["fpr_at_operating_point"] = _finite(float(fpr[chosen]))
        result["fpr_target"] = fpr_target
    else:
        result["recall_at_fpr"] = None
        result["fpr_target"] = fpr_target
    if threshold is not None:
        flagged = scores >= threshold
        result["threshold"] = float(threshold)
        result["flagged"] = int(flagged.sum())
        result["false_positive_rate_at_calibrated_threshold"] = _finite(
            float(((flagged) & (labels == 0)).sum() / max(int((labels == 0).sum()), 1))
        )
        result["recall_at_calibrated_threshold"] = _finite(
            float(((flagged) & (labels == 1)).sum() / max(int((labels == 1).sum()), 1))
        )
    return result


def save_confusion_figure(
    matrix: list[list[int]],
    path,
    title: str,
    task_name: str = "",
) -> None:

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = TASK_LABELS.get(
        task_name,
        ["negative", "positive"],
    )

    array = np.asarray(matrix, dtype=float)

    figure, axis = plt.subplots(figsize=(5, 4))

    image = axis.imshow(array, cmap="Blues")

    axis.set_xticks([0, 1], labels)
    axis.set_yticks([0, 1], labels)

    axis.set_xlabel("Predicted")
    axis.set_ylabel("Actual")
    axis.set_title(title)

    for row in range(array.shape[0]):
        for col in range(array.shape[1]):
            axis.text(
                col,
                row,
                str(int(array[row, col])),
                ha="center",
                va="center",
            )

    figure.colorbar(image, ax=axis, fraction=0.046)
    figure.tight_layout()

    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=140)
    plt.close(figure)
"""Diagonal Mahalanobis distance to the nearest known morphology class."""

from __future__ import annotations

from typing import Mapping

import numpy as np


def class_distance(embedding: np.ndarray, mean: np.ndarray, variance: np.ndarray) -> float:
    vector = np.asarray(embedding, dtype=np.float64).reshape(-1)
    delta = vector - np.asarray(mean, dtype=np.float64).reshape(-1)
    var = np.asarray(variance, dtype=np.float64).reshape(-1)
    return float(np.sum((delta * delta) / var))


def nearest_distance(
    embedding: np.ndarray,
    distributions: Mapping[str, Mapping[str, np.ndarray]],
) -> tuple[float, str]:
    if not distributions:
        raise ValueError("Anomaly scoring has no class distributions")
    best_name = ""
    best = float("inf")
    for name, dist in distributions.items():
        distance = class_distance(embedding, dist["mean"], dist["variance"])
        if distance < best:
            best = distance
            best_name = name
    return best, best_name


def score_embeddings(
    embeddings: np.ndarray,
    distributions: Mapping[str, Mapping[str, np.ndarray]],
) -> np.ndarray:
    scores = [
        nearest_distance(embeddings[index], distributions)[0]
        for index in range(len(embeddings))
    ]
    return np.asarray(scores, dtype=np.float64)


def threshold_from_validation(scores: np.ndarray, percentile: float = 95.0) -> float:
    if len(scores) == 0:
        raise ValueError("Cannot calibrate an anomaly threshold on an empty validation set")
    return float(np.percentile(scores, percentile))


def calibrated_ratio(distance: float, threshold: float) -> float:
    """Distance divided by the validation percentile. 1.0 sits on the threshold.

    This is a ranking scale, not a probability.
    """

    if threshold <= 0:
        return float("inf") if distance > 0 else 0.0
    return float(distance / threshold)

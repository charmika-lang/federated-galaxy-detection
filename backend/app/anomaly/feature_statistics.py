"""Class-conditional feature sums that can be averaged without raw embeddings."""

from __future__ import annotations

from typing import Mapping

import numpy as np

CLASS_NAMES = {0: "smooth", 1: "featured"}


def empty_statistics(dim: int = 512) -> dict[str, dict[str, list[float] | int]]:
    stats: dict[str, dict[str, list[float] | int]] = {}
    for name in CLASS_NAMES.values():
        stats[name] = {
            "count": 0,
            "sum": [0.0] * dim,
            "sumsq": [0.0] * dim,
        }
    return stats


def accumulate(
    stats: dict[str, dict[str, list[float] | int]],
    embedding: np.ndarray,
    hard_label: int,
) -> None:
    name = CLASS_NAMES.get(int(hard_label))
    if name is None or name not in stats:
        return
    vector = np.asarray(embedding, dtype=np.float64).reshape(-1)
    current_sum = np.asarray(stats[name]["sum"], dtype=np.float64)
    current_sq = np.asarray(stats[name]["sumsq"], dtype=np.float64)
    if current_sum.shape != vector.shape:
        raise ValueError("Embedding dimension does not match the accumulated statistics")
    stats[name]["count"] = int(stats[name]["count"]) + 1
    stats[name]["sum"] = (current_sum + vector).tolist()
    stats[name]["sumsq"] = (current_sq + vector * vector).tolist()


def merge_statistics(
    parts: list[Mapping[str, Mapping[str, object]]],
) -> dict[str, dict[str, list[float] | int]]:
    if not parts:
        raise ValueError("No feature statistics were provided")
    merged = empty_statistics(len(parts[0]["smooth"]["sum"]))  # type: ignore[arg-type]
    for part in parts:
        for name in CLASS_NAMES.values():
            block = part[name]
            count = int(block["count"])
            if count <= 0:
                continue
            merged[name]["count"] = int(merged[name]["count"]) + count
            merged[name]["sum"] = (
                np.asarray(merged[name]["sum"], dtype=np.float64) + np.asarray(block["sum"], dtype=np.float64)
            ).tolist()
            merged[name]["sumsq"] = (
                np.asarray(merged[name]["sumsq"], dtype=np.float64)
                + np.asarray(block["sumsq"], dtype=np.float64)
            ).tolist()
    return merged


def finalize_diagonal(
    stats: Mapping[str, Mapping[str, object]],
    variance_floor: float = 1e-4,
) -> dict[str, dict[str, object]]:
    """Convert sums to a mean and a regularised diagonal variance.

    var = max(sumsq / n - mean^2, 0) + variance_floor.
    This is a diagonal covariance, not a full 512x512 covariance.
    """

    distributions: dict[str, dict[str, object]] = {}
    for name, block in stats.items():
        count = int(block["count"])
        if count < 2:
            continue
        total = np.asarray(block["sum"], dtype=np.float64)
        total_sq = np.asarray(block["sumsq"], dtype=np.float64)
        mean = total / count
        var = total_sq / count - mean * mean
        var = np.maximum(var, 0.0) + float(variance_floor)
        distributions[name] = {
            "count": count,
            "mean": mean.astype(np.float64),
            "variance": var.astype(np.float64),
        }
    if not distributions:
        raise ValueError(
            "Need at least two embeddings in a morphology class to estimate a variance"
        )
    return distributions

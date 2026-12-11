"""Predictive entropy for the binary morphology head."""

from __future__ import annotations

import math

import numpy as np


def binary_entropy_bits(probability: float) -> float:
    p = min(max(float(probability), 1e-6), 1.0 - 1e-6)
    entropy = -(p * math.log(p) + (1.0 - p) * math.log(1.0 - p))
    return float(entropy / math.log(2.0))


def entropy_bits_array(probabilities: np.ndarray) -> np.ndarray:
    p = np.clip(probabilities.astype(np.float64), 1e-6, 1.0 - 1e-6)
    entropy = -(p * np.log(p) + (1.0 - p) * np.log(1.0 - p))
    return entropy / math.log(2.0)


def uncertainty_level(entropy_bits: float, high_threshold: float = 0.8) -> str:
    if entropy_bits >= high_threshold:
        return "high"
    if entropy_bits >= 0.5:
        return "moderate"
    return "low"

"""Brightness, contrast, clipping, and blur checks.

Thresholds live in configs/federated.yaml. A warning does not make the image
an astronomical anomaly.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from PIL import Image


def _laplacian_variance(gray: np.ndarray) -> float:
    padded = np.pad(gray, 1, mode="edge")
    center = padded[1:-1, 1:-1]
    lap = (
        padded[:-2, 1:-1]
        + padded[2:, 1:-1]
        + padded[1:-1, :-2]
        + padded[1:-1, 2:]
        - 4.0 * center
    )
    return float(lap.var())


def assess_image(image: Image.Image, thresholds: dict[str, Any] | None = None) -> dict[str, Any]:
    limits = {
        "dark_mean": 15.0,
        "severe_dark_mean": 5.0,
        "bright_mean": 240.0,
        "low_contrast_std": 12.0,
        "clipping_fraction": 0.25,
        "severe_clipping_fraction": 0.7,
        "blur_laplacian_variance": 15.0,
    }
    if thresholds:
        limits.update(thresholds)
    rgb = np.asarray(image.convert("RGB"), dtype=np.float32)
    gray = rgb.mean(axis=2)
    mean = float(gray.mean())
    std = float(gray.std())
    clipped = float(((gray <= 2.0) | (gray >= 253.0)).mean())
    blur = _laplacian_variance(gray)
    warnings: list[str] = []
    severe = False
    if mean <= limits["severe_dark_mean"]:
        warnings.append("Extremely dark image")
        severe = True
    elif mean <= limits["dark_mean"]:
        warnings.append("Dark image")
    if mean >= limits["bright_mean"]:
        warnings.append("Excessive brightness")
    if clipped >= limits["severe_clipping_fraction"]:
        warnings.append("Severe saturation or clipping")
        severe = True
    elif clipped >= limits["clipping_fraction"]:
        warnings.append("High clipping fraction")
    if std <= limits["low_contrast_std"]:
        warnings.append("Low contrast")
        if std <= limits["low_contrast_std"] / 3:
            severe = True
    if blur <= limits["blur_laplacian_variance"]:
        warnings.append("Blur or low sharpness warning")
    if severe:
        status = "poor"
    elif warnings:
        status = "warning"
    else:
        status = "ok"
    return {
        "status": status,
        "warnings": warnings,
        "severe": severe,
        "brightness_mean": round(mean, 3),
        "contrast_std": round(std, 3),
        "clipping_fraction": round(clipped, 4),
        "laplacian_variance": round(blur, 3),
    }

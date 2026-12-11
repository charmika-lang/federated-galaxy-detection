"""Image transforms, perceptual hashing, and exact duplicate keys."""

from __future__ import annotations

import hashlib
import io
import re
from typing import Any

from PIL import Image

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def to_pil(image: Any) -> Image.Image:
    if isinstance(image, Image.Image):
        return image.convert("RGB")
    if isinstance(image, (bytes, bytearray)):
        with Image.open(io.BytesIO(image)) as handle:
            return handle.convert("RGB")
    if isinstance(image, dict) and image.get("bytes") is not None:
        with Image.open(io.BytesIO(image["bytes"])) as handle:
            return handle.convert("RGB")
    if isinstance(image, str):
        with Image.open(image) as handle:
            return handle.convert("RGB")
    raise TypeError(f"Unsupported image type: {type(image).__name__}")


def safe_stem(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", value).strip("._")
    return (cleaned or "image")[:140]


def sha256_image(image: Image.Image) -> str:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return hashlib.sha256(buffer.getvalue()).hexdigest()


def dhash(image: Image.Image, hash_size: int = 8) -> str:
    """Difference hash. Sixteen hex characters for an 8x8 bit hash."""

    gray = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = list(gray.getdata())
    bits = []
    width = hash_size + 1
    for row in range(hash_size):
        for col in range(hash_size):
            left = pixels[row * width + col]
            right = pixels[row * width + col + 1]
            bits.append("1" if left > right else "0")
    return f"{int(''.join(bits), 2):016x}"


def hamming_hex(left: str, right: str) -> int:
    return (int(left, 16) ^ int(right, 16)).bit_count()


def resize_rgb(image: Image.Image, image_size: int) -> Image.Image:
    return image.convert("RGB").resize((image_size, image_size), Image.Resampling.BILINEAR)


def imagenet_tensor(image: Image.Image):
    """Return a CHW float32 torch tensor. Imported lazily so audits can run without torch."""

    import numpy as np
    import torch

    array = np.asarray(image, dtype=np.float32) / 255.0
    if array.ndim != 3 or array.shape[2] != 3:
        raise ValueError("Expected an RGB image")
    mean = np.array(IMAGENET_MEAN, dtype=np.float32)
    std = np.array(IMAGENET_STD, dtype=np.float32)
    array = (array - mean) / std
    return torch.from_numpy(array.transpose(2, 0, 1).copy())

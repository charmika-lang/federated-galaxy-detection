"""Sample-weighted Federated Averaging.

w_global = sum(n_k * w_k) / sum(n_k)

Head tensors can use a different n_k so a client with no labels for a task
does not dilute a client that trained that head.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np

NDArray = np.ndarray


def weighted_average(updates: Sequence[tuple[int, list[NDArray]]]) -> list[NDArray]:
    """Average lists of arrays. Each update is (sample_count, tensors)."""

    usable = [(int(count), tensors) for count, tensors in updates if int(count) > 0]
    if not usable:
        raise ValueError("FedAvg received no client updates with a positive sample count")
    width = len(usable[0][1])
    for _, tensors in usable:
        if len(tensors) != width:
            raise ValueError("Clients returned different numbers of tensors")
    total = float(sum(count for count, _ in usable))
    averaged: list[NDArray] = []
    for index in range(width):
        acc = np.zeros_like(usable[0][1][index], dtype=np.float64)
        for count, tensors in usable:
            acc += (count / total) * tensors[index].astype(np.float64, copy=False)
        averaged.append(acc.astype(usable[0][1][index].dtype, copy=False))
    return averaged


def weighted_average_mapping(
    updates: Sequence[tuple[int, dict[str, int], dict[str, NDArray]]],
    head_prefixes: Sequence[str],
) -> dict[str, NDArray]:
    """Average a state dict.

    ``updates`` items are (n_samples, n_per_task, tensors).
    Keys that start with ``heads.{task}.`` use n_per_task[task].
    Every other key uses n_samples.
    """

    if not updates:
        raise ValueError("FedAvg received no client updates")
    keys = list(updates[0][2].keys())
    for _, _, tensors in updates[1:]:
        if list(tensors.keys()) != keys:
            raise ValueError("Clients returned different parameter names")
    result: dict[str, NDArray] = {}
    for key in keys:
        task = _task_for_key(key, head_prefixes)
        weighted: list[tuple[int, list[NDArray]]] = []
        for n_samples, n_per_task, tensors in updates:
            weight = n_per_task.get(task, 0) if task else n_samples
            if weight > 0:
                weighted.append((weight, [tensors[key]]))
        if not weighted:
            result[key] = updates[0][2][key]
            continue
        result[key] = weighted_average(weighted)[0]
    return result


def _task_for_key(key: str, tasks: Sequence[str]) -> str | None:
    for task in tasks:
        if key.startswith(f"heads.{task}."):
            return task
    return None


def communication_bytes(nbytes: int, n_clients: int, n_rounds: int) -> dict[str, int]:
    """Full-parameter upload and download, float payloads, no compression."""

    per_direction = int(nbytes) * int(n_clients)
    per_round = per_direction * 2
    return {
        "parameter_bytes": int(nbytes),
        "bytes_downloaded_per_round": per_direction,
        "bytes_uploaded_per_round": per_direction,
        "bytes_per_round": per_round,
        "bytes_total": per_round * int(n_rounds),
        "n_clients": int(n_clients),
        "n_rounds": int(n_rounds),
    }

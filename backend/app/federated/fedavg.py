
"""Sample-weighted Federated Averaging.

Shared backbone parameters use client sample counts.
Task-specific heads use task-specific valid sample counts.
Heads without eligible client updates retain their previous global weights.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np

NDArray = np.ndarray


def weighted_average(
    updates: Sequence[tuple[int, list[NDArray]]]
) -> list[NDArray]:
    """Average tensor lists using positive sample counts."""

    usable = [
        (int(count), tensors)
        for count, tensors in updates
        if int(count) > 0
    ]

    if not usable:
        raise ValueError("No client updates with positive sample counts")

    width = len(usable[0][1])

    for _, tensors in usable:
        if len(tensors) != width:
            raise ValueError("Clients returned different tensor counts")

    total = float(sum(count for count, _ in usable))
    averaged = []

    for index in range(width):
        reference = usable[0][1][index]
        accumulator = np.zeros_like(reference, dtype=np.float64)

        for count, tensors in usable:
            if tensors[index].shape != reference.shape:
                raise ValueError("Client tensor shapes do not match")

            accumulator += (
                count / total
            ) * tensors[index].astype(np.float64, copy=False)

        averaged.append(
            accumulator.astype(reference.dtype, copy=False)
        )

    return averaged


def weighted_average_mapping(
    updates: Sequence[
        tuple[int, dict[str, int], dict[str, NDArray]]
    ],
    head_prefixes: Sequence[str],
    global_state: dict[str, NDArray] | None = None,
) -> dict[str, NDArray]:
    """Aggregate shared parameters and task heads independently.

    Each update contains:
        (client_sample_count, task_sample_counts, state_dict)

    If no client can update a particular head, retain its previous
    global parameters rather than copying an arbitrary client's weights.
    """

    if not updates:
        raise ValueError("FedAvg received no client updates")

    keys = list(updates[0][2].keys())

    for _, _, tensors in updates:
        if list(tensors.keys()) != keys:
            raise ValueError("Clients returned different parameter names")

    if global_state is not None and list(global_state.keys()) != keys:
        raise ValueError("Global state parameter names do not match")

    result = {}

    for key in keys:
        task = _task_for_key(key, head_prefixes)

        weighted = []

        for n_samples, n_per_task, tensors in updates:
            weight = (
                n_per_task.get(task, 0)
                if task is not None
                else n_samples
            )

            if weight > 0:
                weighted.append((weight, [tensors[key]]))

        if weighted:
            result[key] = weighted_average(weighted)[0]
        elif global_state is not None:
            result[key] = global_state[key].copy()
        else:
            # Backward-compatible fallback for callers that do not
            # provide the previous global state.
            result[key] = updates[0][2][key].copy()

    return result


def _task_for_key(
    key: str,
    tasks: Sequence[str]
) -> str | None:

    for task in tasks:
        if key.startswith(f"heads.{task}."):
            return task

    return None


def communication_bytes(
    nbytes: int,
    n_clients: int,
    n_rounds: int
) -> dict[str, int]:
    """Calculate full-parameter upload/download communication."""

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

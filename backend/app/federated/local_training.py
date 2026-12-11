
"""Local multi-task training for federated galaxy classification."""

from __future__ import annotations

from copy import deepcopy
from collections import defaultdict

import numpy as np
import torch
import torch.nn.functional as F


def inspect_client_labels(dataset, tasks, min_class_count=2):
    """Identify tasks with sufficient positive and negative examples."""

    counts = defaultdict(lambda: {"positive": 0, "negative": 0, "valid": 0})

    for record in dataset.records:
        for task in tasks:
            target = record.get("targets", {}).get(task)
            mask = record.get("masks", {}).get(task, 0)

            if target is None or mask is None:
                continue

            target = float(target)
            mask = float(mask)

            if not np.isfinite(target) or not np.isfinite(mask):
                continue

            if mask <= 0:
                continue

            counts[task]["valid"] += 1

            if target >= 0.5:
                counts[task]["positive"] += 1
            else:
                counts[task]["negative"] += 1

    eligible = []

    for task in tasks:
        item = counts[task]

        if (
            item["positive"] >= min_class_count
            and item["negative"] >= min_class_count
        ):
            eligible.append(task)

    return dict(counts), eligible


def train_local_client(
    global_model,
    train_loader,
    dataset,
    tasks,
    device="cpu",
    epochs=1,
    learning_rate=1e-4,
    weight_decay=1e-4,
    min_class_count=2,
):
    """Train one client locally and return its model update."""

    device = torch.device(device)

    model = deepcopy(global_model).to(device)
    model.train()

    label_counts, eligible_tasks = inspect_client_labels(
        dataset,
        tasks,
        min_class_count=min_class_count,
    )

    if not eligible_tasks:
        raise ValueError(
            "This client has no task with sufficient positive "
            "and negative labels. Skipping local training."
        )

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=learning_rate,
        weight_decay=weight_decay,
    )

    total_loss = 0.0
    batches_processed = 0

    for epoch in range(epochs):
        for batch in train_loader:
            images = batch["image"].to(device)
            targets = batch["targets"].to(device)
            masks = batch["masks"].to(device)

            optimizer.zero_grad(set_to_none=True)

            logits, _ = model(images)

            losses = []

            for task_index, task in enumerate(tasks):
                if task not in eligible_tasks:
                    continue

                predictions = logits[task].reshape(-1)
                task_targets = targets[:, task_index]
                task_masks = masks[:, task_index]

                valid = (
                    torch.isfinite(task_targets)
                    & torch.isfinite(task_masks)
                    & (task_masks > 0)
                )

                if not valid.any():
                    continue

                individual_loss = F.binary_cross_entropy_with_logits(
                    predictions[valid],
                    task_targets[valid],
                    reduction="none",
                )

                valid_weights = task_masks[valid]

                task_loss = (
                    (individual_loss * valid_weights).sum()
                    / valid_weights.sum().clamp_min(1e-8)
                )

                losses.append(task_loss)

            if not losses:
                continue

            total_batch_loss = torch.stack(losses).mean()

            if not torch.isfinite(total_batch_loss):
                raise FloatingPointError(
                    "Non-finite loss detected during local training."
                )

            total_batch_loss.backward()

            torch.nn.utils.clip_grad_norm_(
                model.parameters(),
                max_norm=1.0,
            )

            optimizer.step()

            total_loss += total_batch_loss.item()
            batches_processed += 1

    if batches_processed == 0:
        raise RuntimeError("No training batches were processed.")

    # Count unique samples contributing to at least one eligible task.
    backbone_count = sum(
        1
        for record in dataset.records
        if any(
            (
                record.get("targets", {}).get(task) is not None
                and record.get("masks", {}).get(task) is not None
                and float(record["masks"][task]) > 0
                and np.isfinite(float(record["targets"][task]))
            )
            for task in eligible_tasks
        )
    )

    # Convert the updated model weights to NumPy for FedAvg.
    state = {
        key: value.detach().cpu().numpy().copy()
        for key, value in model.state_dict().items()
    }

    return {
        "state": state,
        "n_samples": backbone_count,
        "n_per_task": {
            task: label_counts[task]["valid"]
            if task in eligible_tasks
            else 0
            for task in tasks
        },
        "eligible_tasks": eligible_tasks,
        "label_counts": label_counts,
        "average_loss": total_loss / batches_processed,
        "batches_processed": batches_processed,
    }

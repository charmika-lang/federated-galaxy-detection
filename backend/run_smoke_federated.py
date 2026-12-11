
"""Run one reproducible federated smoke round and evaluate its global model."""

import json
import random
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader

from app.datasets.torch_dataset import GalaxyDataset, TASKS
from app.models.model import build_model
from app.federated.local_training import train_local_client
from app.federated.fedavg import weighted_average_mapping
from app.evaluation.evaluation import classification_metrics


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_DIR = ROOT / "backend" / "data" / "manifests" / "smoke"
OUTPUT_DIR = ROOT / "backend" / "artifacts" / "smoke"

CLIENTS = ["gz2", "gz_desi", "gz_hubble", "gz_candels"]
SEED = 42
BATCH_SIZE = 8


def main():
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)

    device = torch.device("cpu")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Initialize the global model.
    global_model = build_model(TASKS, pretrained=False).to(device)
    global_state = {
        key: value.detach().cpu().numpy().copy()
        for key, value in global_model.state_dict().items()
    }

    updates = []

    # Train each federated client from the same global model.
    for client in CLIENTS:
        print("\n" + "=" * 50)
        print("TRAINING CLIENT:", client)

        train_dataset = GalaxyDataset(
            MANIFEST_DIR / f"{client}_train.jsonl",
            root_dir=ROOT,
        )

        generator = torch.Generator().manual_seed(SEED)

        train_loader = DataLoader(
            train_dataset,
            batch_size=BATCH_SIZE,
            shuffle=True,
            num_workers=0,
            generator=generator,
        )

        result = train_local_client(
            global_model=global_model,
            train_loader=train_loader,
            dataset=train_dataset,
            tasks=TASKS,
            device=device,
            epochs=1,
            learning_rate=1e-4,
            weight_decay=1e-4,
            min_class_count=2,
        )

        print("Training samples:", result["n_samples"])
        print("Eligible tasks:", result["eligible_tasks"])
        print("Task counts:", result["n_per_task"])
        print("Average loss:", round(result["average_loss"], 6))

        updates.append((
            result["n_samples"],
            result["n_per_task"],
            result["state"],
        ))

    # Aggregate client updates using task-aware FedAvg.
    aggregated_state = weighted_average_mapping(
        updates,
        TASKS,
        global_state=global_state,
    )

    tensor_state = {
        key: torch.as_tensor(
            value,
            dtype=global_model.state_dict()[key].dtype,
        )
        for key, value in aggregated_state.items()
    }

    global_model.load_state_dict(tensor_state)
    global_model.eval()

    # Save the global model checkpoint.
    checkpoint_path = OUTPUT_DIR / "federated_round_1.pt"

    torch.save(
        {
            "round": 1,
            "seed": SEED,
            "tasks": TASKS,
            "clients": CLIENTS,
            "model_state_dict": global_model.state_dict(),
            "architecture": "GalaxyResNet",
            "profile": "smoke",
        },
        checkpoint_path,
    )

    print("\nCHECKPOINT SAVED:", checkpoint_path)

    # Evaluate independently on each client's validation split.
    report = {
        "round": 1,
        "profile": "smoke",
        "seed": SEED,
        "model": "GalaxyResNet",
        "validation": {},
    }

    for client in CLIENTS:
        print("\n" + "=" * 50)
        print("VALIDATING CLIENT:", client)

        val_path = MANIFEST_DIR / f"{client}_val.jsonl"

        val_dataset = GalaxyDataset(
            val_path,
            root_dir=ROOT,
        )

        val_loader = DataLoader(
            val_dataset,
            batch_size=BATCH_SIZE,
            shuffle=False,
            num_workers=0,
        )

        collected = {
            task: {"labels": [], "probabilities": []}
            for task in TASKS
        }

        with torch.no_grad():
            for batch in val_loader:
                images = batch["image"].to(device)
                targets = batch["targets"]
                masks = batch["masks"]

                logits, _ = global_model(images)

                for index, task in enumerate(TASKS):
                    probabilities = torch.sigmoid(
                        logits[task].reshape(-1)
                    ).cpu().numpy()

                    task_targets = targets[:, index].numpy()
                    task_masks = masks[:, index].numpy()

                    valid = (
                        np.isfinite(task_targets)
                        & np.isfinite(task_masks)
                        & (task_masks > 0)
                    )

                    collected[task]["labels"].extend(
                        (task_targets[valid] >= 0.5).astype(int).tolist()
                    )
                    collected[task]["probabilities"].extend(
                        probabilities[valid].tolist()
                    )

        client_report = {
            "validation_samples": len(val_dataset),
            "tasks": {},
        }

        for task in TASKS:
            labels = np.asarray(
                collected[task]["labels"], dtype=int
            )
            probabilities = np.asarray(
                collected[task]["probabilities"], dtype=float
            )

            positive = int(labels.sum()) if len(labels) else 0
            negative = int(len(labels) - positive)

            if len(labels) == 0:
                metrics = {
                    "status": "Not yet evaluated",
                    "reason": "No valid labels in validation split.",
                    "n": 0,
                }
            elif len(np.unique(labels)) < 2:
                metrics = {
                    "status": "Not evaluable: only one class present",
                    "n": int(len(labels)),
                    "positive": positive,
                    "negative": negative,
                }
            else:
                metrics = classification_metrics(
    labels,
    probabilities,
    task_name=task,
)

            client_report["tasks"][task] = metrics

            if metrics["status"] == "ok":
                print(
                    task,
                    "| n:", metrics["n"],
                    "| accuracy:", round(metrics["accuracy"], 4),
                    "| macro F1:", round(metrics["macro_f1"], 4),
                )
            else:
                print(task, "|", metrics["status"])

        report["validation"][client] = client_report

    # Save the evaluation report.
    report_path = OUTPUT_DIR / "round_1_evaluation.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, allow_nan=False)

    print("\n" + "=" * 50)
    print("FEDERATED ROUND 1: COMPLETE")
    print("CHECKPOINT:", checkpoint_path)
    print("EVALUATION REPORT:", report_path)


if __name__ == "__main__":
    main()

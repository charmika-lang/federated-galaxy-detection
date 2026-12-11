
"""Download campaign subsets and write image manifests.

Official test splits are stored separately and are never mixed into training.
Euclid and the external anomaly sets are not training clients.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator

from PIL import Image

from app.core.paths import (
    CACHE_DIR,
    MANIFEST_DIR,
    ROOT,
    ensure_dirs,
    load_env_file,
)
from app.datasets.label_mapper import TASKS, hard_label, map_vote_row
from app.datasets.preprocessing import (
    dhash,
    resize_rgb,
    safe_stem,
    sha256_image,
    to_pil,
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []

    records = []

    with path.open(encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if text:
                records.append(json.loads(text))

    return records


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record) + "\n")


def manifest_path(dataset_key: str, split: str, profile: str) -> Path:
    return MANIFEST_DIR / profile / f"{dataset_key}_{split}.jsonl"


def _label_names(dataset: Any) -> list[str] | None:
    features = getattr(dataset, "features", None)

    if not features or "label" not in features:
        return None

    names = getattr(features["label"], "names", None)

    if not names:
        return None

    return list(names)


def open_hf_split(
    dataset_id: str,
    config: str | None,
    split: str,
    subset_size: int | None,
    seed: int,
):
    """Open a split. Full configs are streamed when a subset size is set."""

    load_env_file()

    from datasets import load_dataset

    name = None if config in (None, "", "default") else config

    # The publisher's tiny configs are small enough to load as maps.
    if name == "tiny" or subset_size is None:
        dataset = load_dataset(dataset_id, name, split=split)

        if subset_size is not None and len(dataset) > subset_size:
            dataset = dataset.shuffle(seed=seed).select(range(subset_size))

        return dataset, False

    dataset = load_dataset(
        dataset_id,
        name,
        split=split,
        streaming=True,
    )

    dataset = dataset.shuffle(
        seed=seed,
        buffer_size=max(int(subset_size), 256),
    )

    return dataset, True


def _optional_float(row: dict[str, Any], key: str) -> float | None:
    value = row.get(key)

    if value is None:
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _anomaly_fields(
    row: dict[str, Any],
    positive_label: str | None,
    label_names: list[str] | None,
) -> tuple[int | None, str | None]:

    if not positive_label or "label" not in row:
        return None, None

    raw = row["label"]

    if isinstance(raw, int) and label_names and 0 <= raw < len(label_names):
        name = label_names[raw]
    else:
        name = str(raw)

    return (1 if name == positive_label else 0), name


def iter_records(
    spec: dict[str, Any],
    split: str,
    profile: str,
    settings: dict[str, Any],
    limit: int | None,
) -> Iterator[dict[str, Any]]:

    dataset, streaming = open_hf_split(
        spec["dataset_id"],
        settings.get("hf_config")
        if spec.get("hf_config") is None
        else spec.get("hf_config"),
        split,
        limit,
        int(settings["seed"]),
    )

    names = _label_names(dataset)

    produced = 0
    scanned = 0

    scan_cap = (
        None
        if limit is None
        else max(limit * 8, limit + 10)
    )

    for row in dataset:
        scanned += 1

        if scan_cap is not None and scanned > scan_cap:
            break

        try:
            image = to_pil(row["image"])
        except Exception:
            continue

        identifier = str(
            row.get("id_str")
            or row.get("id")
            or f"row-{scanned}"
        )

        mapped = map_vote_row(
            row,
            columns=list(row.keys()),
            min_votes=int(settings["min_votes"]),
            artifact_max_fraction=float(
                settings["artifact_max_fraction"]
            ),
        )

        anomaly_label, anomaly_name = _anomaly_fields(
            row,
            spec.get("positive_label"),
            names,
        )

        # Federated clients: retain records with at least one
        # valid task label.
        if spec.get("role") == "federated_client":

            has_valid_task = any(
                mapped[task]["mask"] == 1.0
                for task in TASKS
            )

            if not has_valid_task:
                continue

        # Non-federated datasets retain their existing filtering rule.
        if (
            spec.get("role") != "federated_client"
            and anomaly_label is None
        ):
            if mapped["smooth_featured"]["mask"] != 1.0:
                continue

        stem = safe_stem(
            f"{spec['key']}_{split}_{identifier}"
        )

        relative = (
            Path("backend")
            / "data"
            / "cache"
            / profile
            / spec["key"]
            / split
            / f"{stem}.jpg"
        )

        destination = ROOT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)

        resized = resize_rgb(
            image,
            int(settings["image_size"]),
        )

        resized.save(
            destination,
            format="JPEG",
            quality=95,
        )

        record = {
            "id": identifier,
            "dataset_key": spec["key"],
            "dataset_id": spec["dataset_id"],
            "dataset_name": spec.get("name"),
            "source_survey": spec.get("source_survey"),
            "split": split,
            "source_split": split,
            "path": relative.as_posix(),
            "ra": _optional_float(row, "ra"),
            "dec": _optional_float(row, "dec"),
            "sha256": sha256_image(image),
            "phash": dhash(image),
            "width": image.size[0],
            "height": image.size[1],
            "targets": {
                task: mapped[task]["target"]
                for task in TASKS
            },
            "masks": {
                task: mapped[task]["mask"]
                for task in TASKS
            },
            "votes": {
                task: mapped[task]["votes"]
                for task in TASKS
            },
            "questions": {
                task: mapped[task]["question"]
                for task in TASKS
            },
            "anomaly_label": anomaly_label,
            "anomaly_label_name": anomaly_name,
            "streaming": streaming,
        }

        produced += 1

        yield record

        if limit is not None and produced >= limit:
            break


def dedupe_records(
    records: list[dict[str, Any]],
    phash_distance: int = 2,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Drop exact byte duplicates and near-duplicates within a dHash prefix bucket."""

    kept: list[dict[str, Any]] = []

    seen_ids: set[str] = set()
    seen_sha: set[str] = set()
    buckets: dict[str, list[str]] = {}

    counts = {
        "exact_id": 0,
        "exact_bytes": 0,
        "near_phash": 0,
    }

    for record in records:

        if record["id"] in seen_ids:
            counts["exact_id"] += 1
            continue

        if record["sha256"] in seen_sha:
            counts["exact_bytes"] += 1
            continue

        prefix = record["phash"][:4]
        near = False

        for other in buckets.get(prefix, []):

            distance = (
                int(record["phash"], 16)
                ^ int(other, 16)
            ).bit_count()

            if distance <= phash_distance:
                near = True
                break

        if near:
            counts["near_phash"] += 1
            continue

        seen_ids.add(record["id"])
        seen_sha.add(record["sha256"])

        buckets.setdefault(prefix, []).append(
            record["phash"]
        )

        kept.append(record)

    return kept, counts


def split_train_val(
    records: list[dict[str, Any]],
    val_fraction: float,
    seed: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split records while retaining all records with at least one valid task."""

    import numpy as np

    if not 0.0 < val_fraction < 1.0:
        raise ValueError(
            "val_fraction must be between 0 and 1."
        )

    rng = np.random.default_rng(seed)

    # Smooth-featured labels are used for stratification when available.
    # Records without that label are placed in a separate group.
    groups: dict[int | None, list[dict[str, Any]]] = {
        0: [],
        1: [],
        None: [],
    }

    for record in records:

        has_valid_task = any(
            record["masks"].get(task, 0) == 1.0
            for task in TASKS
        )

        if not has_valid_task:
            continue

        label = hard_label(
            record["targets"].get("smooth_featured"),
            record["masks"].get("smooth_featured", 0),
        )

        groups[label].append(record)

    train: list[dict[str, Any]] = []
    val: list[dict[str, Any]] = []

    for label, group in groups.items():

        order = rng.permutation(len(group))

        n_val = int(
            round(len(group) * val_fraction)
        )

        if len(group) > 1:
            n_val = min(
                max(n_val, 1),
                len(group) - 1,
            )
        else:
            n_val = 0

        for position, index in enumerate(order):

            record = dict(group[int(index)])

            record["hard_label"] = label

            if position < n_val:
                record["split"] = "val"
                val.append(record)
            else:
                record["split"] = "train"
                train.append(record)

    return train, val


def prepare_labelled_split(
    spec: dict[str, Any],
    profile: str,
    settings: dict[str, Any],
    source_split: str,
    limit: int | None,
    make_validation: bool,
) -> dict[str, Any]:

    ensure_dirs()

    records = list(
        iter_records(
            spec,
            source_split,
            profile,
            settings,
            limit,
        )
    )

    records, dropped = dedupe_records(records)

    summary: dict[str, Any] = {
        "dataset_key": spec["key"],
        "source_split": source_split,
        "downloaded": len(records) + sum(dropped.values()),
        "usable": len(records),
        "duplicates": dropped,
    }

    if make_validation:

        train, val = split_train_val(
            records,
            float(settings["val_fraction"]),
            int(settings["seed"]),
        )

        train_path = manifest_path(
            spec["key"],
            "train",
            profile,
        )

        val_path = manifest_path(
            spec["key"],
            "val",
            profile,
        )

        write_jsonl(train_path, train)
        write_jsonl(val_path, val)

        summary["train"] = len(train)
        summary["val"] = len(val)
        summary["train_manifest"] = str(train_path)
        summary["val_manifest"] = str(val_path)

    else:

        for record in records:
            record["split"] = source_split

            record["hard_label"] = hard_label(
                record["targets"]["smooth_featured"],
                record["masks"]["smooth_featured"],
            )

        path = manifest_path(
            spec["key"],
            source_split,
            profile,
        )

        write_jsonl(path, records)

        summary["manifest"] = str(path)
        summary["count"] = len(records)

    return summary


def class_counts(
    records: list[dict[str, Any]],
    task: str = "smooth_featured",
) -> dict[str, int]:

    counts = {
        "negative": 0,
        "positive": 0,
        "masked": 0,
    }

    for record in records:

        label = hard_label(
            record["targets"].get(task),
            record["masks"].get(task, 0),
        )

        if label is None:
            counts["masked"] += 1

        elif label == 1:
            counts["positive"] += 1

        else:
            counts["negative"] += 1

    return counts


def dedupe_across(
    groups: list[list[dict[str, Any]]],
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Concatenate client training rows and drop cross-survey byte or hash duplicates."""

    combined: list[dict[str, Any]] = []

    for group in groups:
        combined.extend(group)

    return dedupe_records(combined)


def load_image(record: dict[str, Any]) -> Image.Image:

    path = ROOT / record["path"]

    with Image.open(path) as handle:
        return handle.convert("RGB")

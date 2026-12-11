"""Load YAML experiment configuration."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml

from app.core.paths import CONFIGS, load_env_file


def _read(name: str) -> dict[str, Any]:
    with (CONFIGS / name).open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{name} did not contain a mapping")
    return data


@lru_cache(maxsize=1)
def datasets_config() -> dict[str, Any]:
    return _read("datasets.yaml")


@lru_cache(maxsize=1)
def training_config() -> dict[str, Any]:
    return _read("training.yaml")


@lru_cache(maxsize=1)
def federated_config() -> dict[str, Any]:
    return _read("federated.yaml")


def resolve_profile(name: str | None = None) -> tuple[str, dict[str, Any]]:
    load_env_file()
    train = training_config()
    profile_name = name or train["default_profile"]
    profiles = train["profiles"]
    if profile_name not in profiles:
        known = ", ".join(sorted(profiles))
        raise ValueError(f"Unknown profile '{profile_name}'. Known profiles: {known}")
    merged = {
        "seed": train["seed"],
        "image_size": train["image_size"],
        "min_votes": train["min_votes"],
        "artifact_max_fraction": train["artifact_max_fraction"],
        "val_fraction": train["val_fraction"],
        "batch_size": train["batch_size"],
        "local_epochs": train["local_epochs"],
        "learning_rate": train["learning_rate"],
        "weight_decay": train["weight_decay"],
        "early_stopping_patience": train["early_stopping_patience"],
        "num_workers": train["num_workers"],
        "pretrained": train["pretrained"],
        "tasks": list(train["tasks"]),
        "primary_task": train["primary_task"],
    }
    merged.update(profiles[profile_name])
    merged["profile"] = profile_name
    fed = federated_config()
    merged["federated_rounds"] = merged.get("federated_rounds", 10)
    merged["anomaly_percentile"] = fed["anomaly_percentile"]
    merged["variance_floor"] = fed["variance_floor"]
    merged["uncertainty_entropy_bits"] = fed["uncertainty_entropy_bits"]
    merged["quality"] = fed["quality"]
    merged["task_specific_heads"] = fed["task_specific_heads"]
    merged["precision_at_k"] = fed["precision_at_k"]
    merged["anomaly_fpr_target"] = fed["anomaly_fpr_target"]
    return profile_name, merged


def all_dataset_specs() -> list[dict[str, Any]]:
    config = datasets_config()
    specs = []
    for client in config["clients"]:
        specs.append(dict(client))
    held = dict(config["held_out_survey"])
    specs.append(held)
    for extra in config["external_anomaly"]:
        specs.append(dict(extra))
    return specs


def client_specs() -> list[dict[str, Any]]:
    return [dict(item) for item in datasets_config()["clients"]]

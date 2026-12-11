"""Schema, licence, access, and sample audit for every configured dataset."""

from __future__ import annotations

import json
import traceback
from datetime import datetime, timezone
from typing import Any

from app.core.claims import LICENCE_NOTE
from app.core.config import all_dataset_specs, resolve_profile
from app.core.paths import AUDIT_DIR, ensure_dirs
from pathlib import Path

from app.datasets.dataset_loader import class_counts, prepare_labelled_split, read_jsonl
from app.datasets.label_mapper import available_tasks


def _card_summary(dataset_id: str) -> dict[str, Any]:
    from huggingface_hub import HfApi

    info = HfApi().dataset_info(dataset_id)
    card = info.card_data
    licence = None
    if card is not None:
        licence = getattr(card, "license", None) or getattr(card, "licence", None)
        if isinstance(licence, list):
            licence = licence[0] if licence else None
    configs = []
    for sibling in info.siblings or []:
        name = sibling.rfilename
        if name.endswith(".parquet") and "/" in name:
            configs.append(name.split("/", 1)[0])
    return {
        "dataset_id": dataset_id,
        "gated": info.gated,
        "private": info.private,
        "license": licence,
        "downloads": info.downloads,
        "last_modified": info.last_modified.isoformat() if info.last_modified else None,
        "citation_arxiv": "2404.02973" if "gz_" in dataset_id or dataset_id.endswith("/gz2") else None,
        "parquet_prefixes": sorted(set(configs)),
    }


def _schema_from_hub(dataset_id: str, config: str) -> dict[str, Any]:
    from datasets import load_dataset_builder

    name = None if config in (None, "", "default") else config
    builder = load_dataset_builder(dataset_id, name)
    features = builder.info.features
    columns = list(features.keys()) if features is not None else []
    splits = {}
    if builder.info.splits:
        for split_name, split in builder.info.splits.items():
            splits[split_name] = int(split.num_examples)
    label_names = None
    if features and "label" in features:
        label_names = list(getattr(features["label"], "names", []) or [])
    return {
        "columns": columns,
        "n_columns": len(columns),
        "splits": splits,
        "canonical_tasks_with_columns": available_tasks(columns),
        "class_label_names": label_names,
        "image_feature": "image" in columns,
    }


def audit_datasets(profile: str = "dev", prepare: bool = False) -> dict[str, Any]:
    """Inspect access and schema. Optionally download the profile subset."""

    ensure_dirs()
    _, settings = resolve_profile(profile)
    hf_config = settings["hf_config"]
    reports = []
    for spec in all_dataset_specs():
        entry: dict[str, Any] = {
            "key": spec["key"],
            "name": spec["name"],
            "dataset_id": spec["dataset_id"],
            "source_survey": spec.get("source_survey"),
            "role": spec.get("role"),
            "hf_url": spec.get("hf_url"),
            "configured_hf_config": spec.get("hf_config") or hf_config,
            "label_notes": spec.get("label_notes", "").strip(),
            "card_counts": spec.get("card_counts"),
            "status": "not_audited",
        }
        config_name = spec.get("hf_config") or hf_config
        try:
            entry["hub"] = _card_summary(spec["dataset_id"])
            entry["schema"] = _schema_from_hub(spec["dataset_id"], config_name)
            entry["status"] = "schema_ok"
            if entry["hub"].get("gated"):
                entry["status"] = "access_required"
                entry["setup"] = (
                    f"Hugging Face reports gated access for {spec['dataset_id']}. "
                    "Open the dataset page, request access, create a token, and set HF_TOKEN. "
                    "This dataset is not replaced with another source."
                )
        except Exception as exc:  # noqa: BLE001 - audit must record the failure, not hide it
            entry["status"] = "error"
            entry["error"] = f"{type(exc).__name__}: {exc}"
            entry["traceback"] = traceback.format_exc(limit=8)
            message = str(exc).lower()
            if "gated" in message or "401" in message or "403" in message or "access" in message:
                entry["status"] = "access_required"
                entry["setup"] = (
                    f"Could not read {spec['dataset_id']}. If it is gated, request access on "
                    "Hugging Face and set HF_TOKEN in .env. Do not substitute a different dataset."
                )
        if prepare and entry["status"] == "schema_ok":
            try:
                entry["materialized"] = _materialize(spec, profile, settings)
                entry["status"] = "prepared"
            except Exception as exc:  # noqa: BLE001
                entry["status"] = "prepare_failed"
                entry["error"] = f"{type(exc).__name__}: {exc}"
                entry["traceback"] = traceback.format_exc(limit=12)
        reports.append(entry)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "profile": profile,
        "hf_config": hf_config,
        "licence_note": LICENCE_NOTE,
        "datasets": reports,
        "paper_metrics": "Not yet evaluated",
    }
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    (AUDIT_DIR / "audit_report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (AUDIT_DIR / "audit_report.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def _materialize(spec: dict[str, Any], profile: str, settings: dict[str, Any]) -> dict[str, Any]:
    role = spec.get("role")
    if role == "federated_client":
        train = prepare_labelled_split(
            spec,
            profile,
            settings,
            "train",
            settings.get("subset_size"),
            make_validation=True,
        )
        test = prepare_labelled_split(
            spec,
            profile,
            settings,
            "test",
            settings.get("eval_subset_size"),
            make_validation=False,
        )
        train_records = read_jsonl(Path(train["train_manifest"]))
        return {
            "train_val": train,
            "test": test,
            "train_class_counts": class_counts(train_records),
        }
    # Held-out surveys and external anomaly sets: official test split only.
    test = prepare_labelled_split(
        spec,
        profile,
        settings,
        "test",
        settings.get("eval_subset_size"),
        make_validation=False,
    )
    return {"test": test}


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# Dataset audit",
        "",
        f"Generated: {payload['generated_at']}",
        f"Profile: {payload['profile']} (Hugging Face config `{payload['hf_config']}`)",
        "",
        payload["licence_note"],
        "",
        "Viewer counts on the dataset cards are not usable-sample counts.",
        "Galaxy Zoo Evo is not combined with these campaign datasets.",
        "",
    ]
    for item in payload["datasets"]:
        lines.append(f"## {item['name']}")
        lines.append("")
        lines.append(f"- Dataset ID: `{item['dataset_id']}`")
        lines.append(f"- Role: {item.get('role')}")
        lines.append(f"- Source survey: {item.get('source_survey')}")
        lines.append(f"- Status: {item.get('status')}")
        hub = item.get("hub") or {}
        if hub:
            lines.append(f"- Gated: {hub.get('gated')}")
            lines.append(f"- Licence field on the Hub card: {hub.get('license')}")
        schema = item.get("schema") or {}
        if schema:
            lines.append(f"- Card split sizes for this config: {schema.get('splits')}")
            lines.append(f"- Columns: {schema.get('n_columns')}")
            tasks = schema.get("canonical_tasks_with_columns") or []
            lines.append(f"- Canonical tasks with matching columns: {', '.join(tasks) if tasks else 'none'}")
            if schema.get("class_label_names"):
                lines.append(f"- Class labels: {schema.get('class_label_names')}")
        if item.get("setup"):
            lines.append(f"- Access: {item['setup']}")
        if item.get("error"):
            lines.append(f"- Error: {item['error']}")
        if item.get("materialized"):
            lines.append(f"- Materialized: `{json.dumps(item['materialized'])}`")
        if item.get("label_notes"):
            lines.append(f"- Notes: {item['label_notes']}")
        lines.append("")
    lines.append("Training metrics are not part of this audit. If no experiment JSON exists, report them as Not yet evaluated.")
    lines.append("")
    return "\n".join(lines)

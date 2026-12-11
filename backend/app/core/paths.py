"""Project paths and environment loading."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BACKEND = ROOT / "backend"
CONFIGS = ROOT / "configs"
DATA = BACKEND / "data"
ARTIFACTS = BACKEND / "artifacts"
LOGS = BACKEND / "logs"
RESEARCH = ROOT / "research"
AUDIT_DIR = RESEARCH / "dataset_audit"
RESULTS_DIR = RESEARCH / "experiment_results"
FIGURES_DIR = RESEARCH / "figures"
CACHE_DIR = DATA / "cache"
MANIFEST_DIR = DATA / "manifests"

NOT_EVALUATED = "Not yet evaluated"


def ensure_dirs() -> None:
    for path in (
        DATA,
        ARTIFACTS,
        LOGS,
        AUDIT_DIR,
        RESULTS_DIR,
        FIGURES_DIR,
        CACHE_DIR,
        MANIFEST_DIR,
        ARTIFACTS / "models",
        ARTIFACTS / "anomaly",
        ARTIFACTS / "history",
        ARTIFACTS / "uploads",
    ):
        path.mkdir(parents=True, exist_ok=True)


def load_env_file() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text or text.startswith("#") or "=" not in text:
            continue
        key, value = text.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
    hf_home = os.environ.get("HF_HOME")
    if hf_home and not Path(hf_home).is_absolute():
        os.environ["HF_HOME"] = str((ROOT / hf_home).resolve())

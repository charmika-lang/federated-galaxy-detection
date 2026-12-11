
import json

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

from app.core.paths import ROOT, AUDIT_DIR, ARTIFACTS, ensure_dirs
from app.core.claims import (
    SIMULATED_FEDERATION,
    ANOMALY_INTERPRETATION,
    LOW_QUALITY_NOTE,
)
from app.datasets.dataset_audit import audit_datasets
from app.anomaly.image_quality import assess_image


app = FastAPI(
    title="Galaxy Research Lab API",
    description="Galaxy Zoo federated morphology research backend",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ensure_dirs()


def latest_audit():
    report_path = AUDIT_DIR / "audit_report.json"

    if not report_path.exists():
        return None

    try:
        return json.loads(
            report_path.read_text(encoding="utf-8")
        )
    except (json.JSONDecodeError, OSError):
        return None


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "Galaxy Research Lab",
        "api_version": "1.0.0",
    }


@app.get("/api/models/status")
def model_status():
    extensions = {".pt", ".pth", ".ckpt", ".safetensors"}

    checkpoints = []

    if ARTIFACTS.exists():
        checkpoints = [
            str(path.relative_to(ROOT))
            for path in ARTIFACTS.rglob("*")
            if path.is_file()
            and path.suffix.lower() in extensions
        ]

    checkpoint_available = len(checkpoints) > 0

    return {
        "available": checkpoint_available,
        "trained": checkpoint_available,
        "checkpoint_files_found": checkpoints,
        "message": (
            "A smoke federated checkpoint is available. "
            "It is a demonstration model, not a production-validated model."
            if checkpoint_available
            else "No trained checkpoint was found."
        ),
    }


@app.get("/api/datasets/status")
def dataset_status():
    report = latest_audit()

    if report is None:
        return {
            "status": "not_audited",
            "total": 0,
            "datasets": [],
            "message": "Run the dataset audit first.",
        }

    datasets = []

    for item in report.get("datasets", []):
        materialized = item.get("materialized") or {}
        train_val = materialized.get("train_val") or {}
        test_data = materialized.get("test") or {}

        usable = (
            train_val.get("usable")
            if train_val
            else test_data.get("count", 0)
        )

        datasets.append({
            "id": item.get("key"),
            "name": item.get("name"),
            "dataset_id": item.get("dataset_id"),
            "role": item.get("role"),
            "status": item.get("status"),
            "usable_samples": usable or 0,
        })

    return {
        "status": "audited",
        "profile": report.get("profile"),
        "total": len(datasets),
        "datasets": datasets,
        "audit_job": {"status": "completed"},
    }


@app.get("/api/datasets/audit")
def get_audit():
    report = latest_audit()

    if report is None:
        return {
            "status": "not_audited",
            "message": "No audit report exists yet.",
        }

    return report


@app.post("/api/datasets/audit")
def run_audit(
    profile: str = "smoke",
    prepare: bool = False,
):
    if profile not in {"smoke", "dev", "paper"}:
        raise HTTPException(
            status_code=400,
            detail="Profile must be smoke, dev, or paper.",
        )

    try:
        return audit_datasets(
            profile=profile,
            prepare=prepare,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Dataset audit failed: {type(exc).__name__}: {exc}",
        )


@app.post("/api/analyze")
async def analyze_image(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload an image file.",
        )

    try:
        image = Image.open(file.file).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image.",
        )

    quality = assess_image(image)

    return {
        "message": (
            "Image received and quality assessment completed. "
            "Morphology prediction is unavailable until a trained "
            "checkpoint exists."
        ),
        "result": {
            "filename": file.filename,
            "image_size": list(image.size),
            "quality": quality,
            "prediction_available": False,
            "prediction": None,
            "explanation": None,
            "note": LOW_QUALITY_NOTE,
            "anomaly_interpretation": ANOMALY_INTERPRETATION,
        },
    }


@app.get("/api/training/status")
def training_status():
    return {
        "status": "not_started",
        "message": "Training pipeline has not been connected yet.",
    }


@app.post("/api/training/start")
def training_start():
    raise HTTPException(
        status_code=501,
        detail="Training orchestration is not implemented yet.",
    )


@app.get("/api/federated/clients")
def federated_clients():
    return {
        "status": "not_started",
        "clients": [],
        "message": SIMULATED_FEDERATION,
    }


@app.get("/api/federated/history")
def federated_history():
    return {
        "status": "not_started",
        "rounds": [],
        "message": "No federated training rounds completed.",
    }


@app.get("/api/anomalies")
def anomalies():
    return {
        "status": "not_evaluated",
        "items": [],
        "message": ANOMALY_INTERPRETATION,
    }


@app.get("/api/evaluation")
def evaluation():
    return {
        "status": "not_evaluated",
        "metrics": None,
        "message": "No evaluation results are available yet.",
    }


@app.get("/api/evaluation/export")
def evaluation_export():
    raise HTTPException(
        status_code=404,
        detail="No evaluation report is available to export.",
    )

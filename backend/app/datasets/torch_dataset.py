
import json
from pathlib import Path

import torch
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms


TASKS = [
    "smooth_featured",
    "edge_on",
    "spiral",
    "bar",
    "merger",
]


class GalaxyDataset(Dataset):
    """
    Loads galaxy images and their multi-task labels from a JSONL manifest.

    Missing or invalid labels are represented by a zero target and a zero mask.
    The mask ensures that missing labels are excluded from the training loss.
    """

    def __init__(self, manifest_path, root_dir=None, image_size=224):
        self.manifest_path = Path(manifest_path)

        if root_dir is None:
            # Project root: federated-galaxy-detection
            root_dir = Path(__file__).resolve().parents[3]

        self.root_dir = Path(root_dir)

        if not self.manifest_path.is_absolute():
            self.manifest_path = self.root_dir / self.manifest_path

        if not self.manifest_path.exists():
            raise FileNotFoundError(
                f"Manifest not found: {self.manifest_path}"
            )

        self.records = []

        with self.manifest_path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid JSON on line {line_number}"
                    ) from exc

                self.records.append(record)

        self.transform = transforms.Compose([
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ])

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        record = self.records[index]

        image_path = Path(record["path"])

        if not image_path.is_absolute():
            image_path = self.root_dir / image_path

        if not image_path.exists():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        with Image.open(image_path) as image:
            image = image.convert("RGB")
            image_tensor = self.transform(image)

        targets = []
        masks = []

        for task in TASKS:
            target = record.get("targets", {}).get(task)
            mask = record.get("masks", {}).get(task, 0)

            # A missing target must never become a valid negative label.
            if target is None or mask is None or float(mask) <= 0:
                targets.append(0.0)
                masks.append(0.0)
            else:
                targets.append(float(target))
                masks.append(float(mask))

        return {
            "image": image_tensor,
            "targets": torch.tensor(targets, dtype=torch.float32),
            "masks": torch.tensor(masks, dtype=torch.float32),
            "id": record.get("id", str(index)),
        }

"""Grad-CAM on ResNet-18 layer4 for the primary morphology logit."""

from __future__ import annotations

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

from app.models.model import GalaxyResNet


def grad_cam_array(model: GalaxyResNet, images: torch.Tensor, task: str, featured: bool) -> np.ndarray:
    """Return a heatmap in [0, 1] for one image tensor of shape 1x3xHxW."""

    model.zero_grad(set_to_none=True)
    activations: dict[str, torch.Tensor] = {}
    gradients: dict[str, torch.Tensor] = {}

    def forward_hook(_module, _inputs, output):
        activations["value"] = output

    def backward_hook(_module, _grad_in, grad_out):
        gradients["value"] = grad_out[0]

    handle_f = model.layer4.register_forward_hook(forward_hook)
    handle_b = model.layer4.register_full_backward_hook(backward_hook)
    try:
        logits, _ = model(images)
        score = logits[task]
        if not featured:
            score = -score
        score.sum().backward()
        acts = activations["value"]
        grads = gradients["value"]
        weights = grads.mean(dim=(2, 3), keepdim=True)
        cam = torch.relu((weights * acts).sum(dim=1, keepdim=True))
        cam = F.interpolate(cam, size=images.shape[-2:], mode="bilinear", align_corners=False)
        cam = cam[0, 0]
        cam = cam - cam.min()
        denom = cam.max().clamp_min(1e-8)
        cam = cam / denom
        return cam.detach().cpu().numpy()
    finally:
        handle_f.remove()
        handle_b.remove()
        model.zero_grad(set_to_none=True)


def overlay_heatmap(image: Image.Image, heatmap: np.ndarray) -> Image.Image:
    base = np.asarray(image.convert("RGB"), dtype=np.float32)
    heat = np.zeros_like(base)
    # Cyan-to-amber ramp so the overlay stays readable on a dark image.
    heat[..., 0] = np.clip((heatmap - 0.4) / 0.6, 0, 1) * 255
    heat[..., 1] = np.clip(1.0 - np.abs(heatmap - 0.45) / 0.45, 0, 1) * 180
    heat[..., 2] = np.clip(1.0 - heatmap, 0, 1) * 255
    blended = np.clip(base * 0.62 + heat * 0.38, 0, 255).astype(np.uint8)
    return Image.fromarray(blended, mode="RGB")

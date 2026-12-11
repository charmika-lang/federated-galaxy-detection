"""ResNet-18 morphology model.

The penultimate representation is the 512-d pooled vector. Each canonical task
has its own logit. Missing campaign labels are handled with a masked loss,
not by deleting the head, so every client has the same parameter layout.
"""

from __future__ import annotations

from typing import Sequence

import torch
import torch.nn as nn
from torchvision.models import ResNet18_Weights, resnet18


class GalaxyResNet(nn.Module):
    def __init__(self, tasks: Sequence[str], pretrained: bool = True):
        super().__init__()
        weights = ResNet18_Weights.IMAGENET1K_V1 if pretrained else None
        network = resnet18(weights=weights)
        self.stem = nn.Sequential(network.conv1, network.bn1, network.relu, network.maxpool)
        self.layer1 = network.layer1
        self.layer2 = network.layer2
        self.layer3 = network.layer3
        self.layer4 = network.layer4
        self.pool = network.avgpool
        self.tasks = list(tasks)
        self.heads = nn.ModuleDict({task: nn.Linear(512, 1) for task in self.tasks})
        self.embedding_dim = 512

    def forward_features(self, images: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        hidden = self.stem(images)
        hidden = self.layer1(hidden)
        hidden = self.layer2(hidden)
        hidden = self.layer3(hidden)
        activations = self.layer4(hidden)
        pooled = torch.flatten(self.pool(activations), 1)
        return pooled, activations

    def forward(self, images: torch.Tensor) -> tuple[dict[str, torch.Tensor], torch.Tensor]:
        embedding, _ = self.forward_features(images)
        logits = {task: self.heads[task](embedding).squeeze(-1) for task in self.tasks}
        return logits, embedding


def build_model(tasks: Sequence[str], pretrained: bool = True) -> GalaxyResNet:
    return GalaxyResNet(tasks, pretrained=pretrained)

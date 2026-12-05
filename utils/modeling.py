"""Model building and loading helpers for the ResNet-50 DR classifier."""
from __future__ import annotations

from pathlib import Path
from typing import List

import torch
import torch.nn as nn
from torchvision import models


def build_model(num_classes: int = 5, pretrained: bool = True) -> nn.Module:
    """Build a ResNet-50 with its classification head adapted to ``num_classes``.

    When ``pretrained`` is True, ImageNet weights are loaded and the final
    fully-connected layer is randomly initialised for fine-tuning.
    """
    weights = models.ResNet50_Weights.IMAGENET1K_V2 if pretrained else None
    model = models.resnet50(weights=weights)
    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, num_classes)
    return model


def load_model(path: Path, device: torch.device, num_classes: int) -> nn.Module:
    """Load a trained state dict into a fresh ResNet-50 and move it to device."""
    model = build_model(num_classes=num_classes, pretrained=False).to(device)
    state = torch.load(path, map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.eval()
    return model


def load_class_names(path: Path) -> List[str]:
    import json

    if path.exists():
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return ["No DR", "Mild NPDR", "Moderate NPDR", "Severe NPDR", "Proliferative DR"]

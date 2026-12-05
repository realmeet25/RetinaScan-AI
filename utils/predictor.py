"""Prediction pipeline: model loading, inference and Grad-CAM explainability."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

import config
from utils.modeling import build_model, load_class_names
from utils.preprocessing import IMAGENET_MEAN, IMAGENET_STD, image_to_tensor, prepare_image


class ModelNotFoundError(FileNotFoundError):
    """Raised when no trained model weights are available for inference."""


@dataclass
class PredictionResult:
    label: int
    class_name: str
    confidence: float
    probabilities: Dict[str, float]
    prepared: Image.Image       # preprocessed 224x224 RGB image
    overlay: np.ndarray         # Grad-CAM overlay as uint8 RGB array
    cam: np.ndarray             # raw Grad-CAM heatmap (224, 224) in [0, 1]


class Predictor:
    """Loads the trained ResNet-50 and exposes analyse() + Grad-CAM."""

    def __init__(self, model_path: Path = None, class_names_path: Path = None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_path = model_path or config.MODEL_PATH
        self.class_names_path = class_names_path or config.CLASS_NAMES_PATH
        self.model: Optional[torch.nn.Module] = None
        self.class_names: List[str] = []
        self.ready = False
        self._target_layer = None
        self._gradients = None
        self._activations = None
        self._load()

    # ------------------------------------------------------------------ #
    # Loading
    # ------------------------------------------------------------------ #
    def _load(self) -> None:
        if not self.model_path.exists():
            self.ready = False
            return
        self.class_names = load_class_names(self.class_names_path) or config.DEFAULT_CLASS_NAMES
        num_classes = len(self.class_names)
        self.model = build_model(num_classes=num_classes, pretrained=False).to(self.device)
        state = torch.load(self.model_path, map_location=self.device, weights_only=True)
        self.model.load_state_dict(state)
        self.model.eval()
        self.ready = True

    @property
    def available(self) -> bool:
        return self.ready and self.model is not None

    # ------------------------------------------------------------------ #
    # Grad-CAM hooks
    # ------------------------------------------------------------------ #
    def _register_hooks(self) -> None:
        if self._target_layer is None:
            self._target_layer = self.model.layer4[-1]  # last residual block of ResNet-50

        def forward_hook(module, inp, out):
            self._activations = out.detach()

        def backward_hook(module, grad_in, grad_out):
            self._gradients = grad_out[0].detach()

        self._target_layer.register_forward_hook(forward_hook)
        self._target_layer.register_full_backward_hook(backward_hook)

    def _clear_hooks(self) -> None:
        self._activations = None
        self._gradients = None

    # ------------------------------------------------------------------ #
    # Inference
    # ------------------------------------------------------------------ #
    def _predict(self, tensor: torch.Tensor) -> Tuple[int, float, Dict[str, float], torch.Tensor]:
        # Grad-CAM needs the computation graph, so the forward pass keeps grad enabled.
        # Probabilities are detached before they leave this method.
        self.model.eval()
        logits = self.model(tensor.to(self.device))
        probs = F.softmax(logits, dim=1)[0]
        label = int(probs.argmax().item())
        confidence = float(probs[label].item())
        probabilities = {name: float(p) for name, p in zip(self.class_names, probs.detach().tolist())}
        return label, confidence, probabilities, logits

    def analyse(self, image: Image.Image) -> PredictionResult:
        """Run the full pipeline on a validated PIL image.

        Returns probabilities, the preprocessed input and a Grad-CAM overlay.
        """
        if not self.available:
            raise ModelNotFoundError(
                f"Trained model not found at {self.model_path}. Train the model first "
                "(see README) or place resnet50_model.pth in the model/ folder."
            )

        prepared = prepare_image(image)
        tensor = image_to_tensor(prepared).unsqueeze(0).to(self.device)

        self._register_hooks()
        self._clear_hooks()
        try:
            label, confidence, probabilities, logits = self._predict(tensor)

            # Grad-CAM for the predicted class.
            self.model.zero_grad(set_to_none=True)
            target = logits[0, label]
            target.backward(retain_graph=True)

            activations = self._activations[0]          # (C, H, W)
            gradients = self._gradients[0]              # (C, H, W)
            weights = gradients.mean(dim=(1, 2))        # (C,)
            cam = (weights[:, None, None] * activations).sum(dim=0)
            cam = F.relu(cam)
            if cam.max() > 0:
                cam = cam / cam.max()
            cam = cam.detach().cpu().numpy()

            overlay = self._make_overlay(prepared, cam)
        finally:
            self._clear_hooks()

        return PredictionResult(
            label=label,
            class_name=self.class_names[label],
            confidence=confidence,
            probabilities=probabilities,
            prepared=prepared,
            overlay=overlay,
            cam=cam,
        )

    @staticmethod
    def _make_overlay(prepared: Image.Image, cam: np.ndarray) -> np.ndarray:
        """Blend a colourised Grad-CAM heatmap over the prepared image."""
        base = np.asarray(prepared.convert("RGB")).astype(np.float32)
        heat = cv2.resize(cam, (prepared.size[0], prepared.size[1]), interpolation=cv2.INTER_LINEAR)
        heat = np.uint8(255 * heat)
        heatmap = cv2.applyColorMap(heat, cv2.COLORMAP_JET)
        heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB).astype(np.float32)
        overlay = 0.6 * base + 0.4 * heatmap
        overlay = np.clip(overlay, 0, 255).astype(np.uint8)
        return overlay

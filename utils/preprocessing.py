"""Image validation and preprocessing for RetinaScan AI.

The preprocessing here is intentionally identical to the one used during
training (see ``train.py``) so that live predictions see the same image
statistics the model was trained on.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageOps

# ImageNet statistics used by the pretrained ResNet-50 backbone.
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

IMG_SIZE = 224
MIN_IMAGE_SIDE = 128


class ImageValidationError(ValueError):
    """Raised when an uploaded image cannot be used for screening."""


@dataclass
class LoadedImage:
    """A validated, loaded image together with any warnings."""

    image: Image.Image
    warnings: List[str]
    original_size: Tuple[int, int]

    def __iter__(self):
        # Backward-compatible tuple unpacking: image, warnings = load_and_validate(path)
        yield self.image
        yield self.warnings


def _check_image_quality(img: Image.Image, filename: str) -> Tuple[Image.Image, List[str]]:
    warnings: List[str] = []
    arr = np.asarray(img.convert("RGB"))

    # Basic sanity: image must not be blank / near-blank.
    if arr.std() < 5:
        warnings.append("Image looks blank or near-blank - please upload a clear fundus photograph.")

    # Warn about very small images that will lose detail when resized.
    w, h = img.size
    if min(w, h) < MIN_IMAGE_SIDE:
        warnings.append(
            f"Image is small ({w}x{h}); results may be unreliable. "
            "A higher-resolution fundus photograph is recommended."
        )

    # Heuristic darkness check: a fundus photo should not be almost entirely dark.
    mean_brightness = arr.mean()
    if mean_brightness < 20:
        warnings.append("Image appears very dark or underexposed - result may be unreliable.")

    return img, warnings


def load_and_validate(path) -> LoadedImage:
    """Load an image from disk, validate it, and return it with warnings.

    The image is converted to RGB and opened lazily (no resizing here) so the
    caller can keep the original for the report while a prepared copy is used
    for inference.
    """
    path = Path(path)
    if not path.exists():
        raise ImageValidationError("Uploaded image could not be found.")

    try:
        with Image.open(path) as img:
            img = img.convert("RGB")
            img.load()
            original_size = img.size
            img, warnings = _check_image_quality(img, path.name)
            # Return a detached copy so the file handle is closed.
            return LoadedImage(image=img.copy(), warnings=warnings, original_size=original_size)
    except ImageValidationError:
        raise
    except Exception as exc:  # corrupt / unsupported image
        raise ImageValidationError(f"Could not read the image file ({exc}).") from exc


def prepare_image(img: Image.Image, size: int = IMG_SIZE) -> Image.Image:
    """Crop to the largest centred square, resize and convert to RGB.

    Matches the training-time preprocessing exactly (see ``train.py``):
    centre-crop to a square, then resize to ``size`` x ``size``.
    """
    img = img.convert("RGB")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))
    return img.resize((size, size), Image.LANCZOS)


def image_to_tensor(img: Image.Image):
    """Convert a PIL image to a normalized torch tensor (C, H, W) in [0,1] -> normalized."""
    import torch
    from torchvision import transforms

    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])
    return transform(img)

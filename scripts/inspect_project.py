"""Read-only health check of the model, dataset and preprocessing. Changes nothing."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config  # noqa: E402
from utils.modeling import load_class_names, load_model  # noqa: E402
from utils.preprocessing import prepare_image  # noqa: E402


def section(t):
    print(f"\n=== {t} ===")


section("Environment")
print("Python", sys.version.split()[0], "| torch", torch.__version__, "| CUDA:", torch.cuda.is_available())

section("Model")
if config.MODEL_PATH.exists():
    print(f"{config.MODEL_PATH.name}: {config.MODEL_PATH.stat().st_size / 1e6:.1f} MB")
    names = load_class_names(config.CLASS_NAMES_PATH)
    print("classes:", names)
    model = load_model(config.MODEL_PATH, torch.device("cpu"), len(names))
    print("weights load OK, parameters:", sum(p.numel() for p in model.parameters()))
else:
    print("No model file yet.")

section("Dataset")
csv = config.DATA_DIR / "train.csv"
df = pd.read_csv(csv) if csv.exists() else None
if df is None:
    print("train.csv missing")
else:
    print("rows:", len(df))
    print("class counts:", df["diagnosis"].value_counts().sort_index().to_dict())
    print("png files:", len(list((config.DATA_DIR / "train_images").glob("*.png"))))

section("Last training run")
mpath = config.OUTPUTS_DIR / "metrics.json"
if mpath.exists():
    m = json.loads(mpath.read_text())
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items()
           if k in ("test_samples", "accuracy", "quadratic_weighted_kappa", "macro_f1")})
    print("per-class recall:", {k: round(v["recall"], 2) for k, v in m["per_class"].items()})
    if m["test_samples"] < 100:
        print("NOTE: tiny test set -> this was a quick test run, not a real training.")
else:
    print("metrics.json missing")
print("splits.csv saved:", (config.OUTPUTS_DIR / "splits.csv").exists())

section("Preprocessing parity (training cache vs. live app path)")
if df is not None:
    checked = 0
    for sid in df["id_code"].head(50):
        orig, cached = config.DATA_DIR / "train_images" / f"{sid}.png", config.CACHE_DIR / f"{sid}.png"
        if orig.exists() and cached.exists():
            a = np.asarray(prepare_image(Image.open(orig).convert("RGB"))).astype(int)
            b = np.asarray(Image.open(cached).convert("RGB")).astype(int)
            print(f"{sid}: original size {Image.open(orig).size} -> {a.shape[:2]}, max pixel diff vs cache = {np.abs(a - b).max()}")
            checked += 1
            if checked == 3:
                break
    if not checked:
        print("No cached images found (run training once to create them).")

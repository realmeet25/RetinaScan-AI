"""Train the ResNet-50 DR classifier on APTOS 2019 and evaluate on a held-out test set.

Local:   python train.py --epochs 15
Kaggle:  see training/retinascan_kaggle_training.ipynb
"""
import argparse
import json
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image
from sklearn.metrics import accuracy_score, classification_report, cohen_kappa_score, confusion_matrix
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from tqdm import tqdm

import config
from utils.modeling import build_model
from utils.preprocessing import IMAGENET_MEAN, IMAGENET_STD, prepare_image


def parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", type=Path, default=config.DATA_DIR)
    p.add_argument("--cache-dir", type=Path, default=config.CACHE_DIR)
    p.add_argument("--model-dir", type=Path, default=config.MODEL_DIR)
    p.add_argument("--outputs-dir", type=Path, default=config.OUTPUTS_DIR)
    p.add_argument("--epochs", type=int, default=15)
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--patience", type=int, default=5)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--max-samples", type=int, default=0, help="debug: use only N images")
    return p.parse_args(argv)


def seed_everything(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def find_image_dir(data_dir, sample_id):
    for cand in (data_dir / "train_images", data_dir / "train_images" / "train_images", data_dir):
        if (cand / f"{sample_id}.png").exists():
            return cand
    raise FileNotFoundError(f"Could not find {sample_id}.png under {data_dir}")


def cache_images(df, image_dir, cache_dir):
    """Crop + resize every image once so epochs are fast."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    for sample_id in tqdm(df["id_code"], desc="Preprocessing images (one-time)"):
        out = cache_dir / f"{sample_id}.png"
        if not out.exists():
            with Image.open(image_dir / f"{sample_id}.png") as img:
                prepare_image(img).save(out)


class CachedDataset(Dataset):
    def __init__(self, df, cache_dir, transform):
        self.ids = df["id_code"].tolist()
        self.labels = df["diagnosis"].astype(int).tolist()
        self.cache_dir = cache_dir
        self.transform = transform

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, i):
        img = Image.open(self.cache_dir / f"{self.ids[i]}.png").convert("RGB")
        return self.transform(img), self.labels[i]


@torch.no_grad()
def predict_loader(model, loader, device):
    model.eval()
    y_true, y_pred = [], []
    for x, y in loader:
        logits = model(x.to(device))
        y_pred += logits.argmax(1).cpu().tolist()
        y_true += y.tolist()
    return np.array(y_true), np.array(y_pred)


def save_confusion_matrix(cm, names, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 5))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(names)), names, rotation=35, ha="right")
    ax.set_yticks(range(len(names)), names)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, int(cm[i, j]), ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main(args):
    seed_everything(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    if device.type == "cpu":
        print("WARNING: no GPU found. Training ResNet-50 on CPU is very slow "
              "(hours). Consider --epochs 3 --max-samples 300 for a quick smoke test.")

    df = pd.read_csv(args.data_dir / "train.csv")
    if args.max_samples:
        df = df.sample(args.max_samples, random_state=args.seed).reset_index(drop=True)
    image_dir = find_image_dir(args.data_dir, df["id_code"].iloc[0])
    cache_images(df, image_dir, args.cache_dir)

    # APTOS has no patient identifiers, so a stratified image-level split is the best available.
    train_df, tmp_df = train_test_split(df, test_size=0.2, stratify=df["diagnosis"], random_state=args.seed)
    val_df, test_df = train_test_split(tmp_df, test_size=0.5, stratify=tmp_df["diagnosis"], random_state=args.seed)
    print(f"Split: train={len(train_df)} val={len(val_df)} test={len(test_df)}")
    args.outputs_dir.mkdir(parents=True, exist_ok=True)
    pd.concat([train_df.assign(split="train"), val_df.assign(split="val"), test_df.assign(split="test")]
              )[["id_code", "diagnosis", "split"]].to_csv(args.outputs_dir / "splits.csv", index=False)

    norm = [transforms.ToTensor(), transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD)]
    train_tf = transforms.Compose([
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(20),
        transforms.ColorJitter(brightness=0.15, contrast=0.15),
        *norm,
    ])
    eval_tf = transforms.Compose(norm)

    def loader(frame, tf, shuffle):
        return DataLoader(CachedDataset(frame, args.cache_dir, tf), batch_size=args.batch_size,
                          shuffle=shuffle, num_workers=args.workers, pin_memory=device.type == "cuda")

    train_loader = loader(train_df, train_tf, True)
    val_loader = loader(val_df, eval_tf, False)
    test_loader = loader(test_df, eval_tf, False)

    num_classes = len(config.DEFAULT_CLASS_NAMES)
    counts = np.bincount(train_df["diagnosis"], minlength=num_classes).astype(float)
    weights = torch.tensor(counts.sum() / (num_classes * np.maximum(counts, 1)), dtype=torch.float32)
    criterion = nn.CrossEntropyLoss(weight=weights.to(device))

    model = build_model(num_classes, pretrained=True).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)
    use_amp = device.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)

    args.model_dir.mkdir(parents=True, exist_ok=True)
    args.outputs_dir.mkdir(parents=True, exist_ok=True)
    model_path = args.model_dir / "resnet50_model.pth"
    best_qwk, bad_epochs = -1.0, 0

    for epoch in range(1, args.epochs + 1):
        model.train()
        running, start = 0.0, time.time()
        for x, y in tqdm(train_loader, desc=f"Epoch {epoch}/{args.epochs}", leave=False):
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, enabled=use_amp):
                loss = criterion(model(x), y)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            running += loss.item() * x.size(0)
        scheduler.step()

        y_true, y_pred = predict_loader(model, val_loader, device)
        qwk = cohen_kappa_score(y_true, y_pred, weights="quadratic")
        acc = accuracy_score(y_true, y_pred)
        print(f"Epoch {epoch:02d} | loss {running / len(train_df):.4f} | val acc {acc:.3f} "
              f"| val QWK {qwk:.3f} | {time.time() - start:.0f}s")
        if qwk > best_qwk:
            best_qwk, bad_epochs = qwk, 0
            torch.save(model.state_dict(), model_path)
            print(f"  saved best model (val QWK {qwk:.3f})")
        else:
            bad_epochs += 1
            if bad_epochs >= args.patience:
                print("Early stopping.")
                break

    with open(args.model_dir / "class_names.json", "w", encoding="utf-8") as fh:
        json.dump(config.DEFAULT_CLASS_NAMES, fh, indent=2)

    # Final evaluation of the best checkpoint on the untouched test split
    model.load_state_dict(torch.load(model_path, map_location=device, weights_only=True))
    y_true, y_pred = predict_loader(model, test_loader, device)
    labels = list(range(num_classes))
    report = classification_report(y_true, y_pred, labels=labels, target_names=config.DEFAULT_CLASS_NAMES,
                                   output_dict=True, zero_division=0)
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    metrics = {
        "test_samples": int(len(y_true)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "quadratic_weighted_kappa": float(cohen_kappa_score(y_true, y_pred, weights="quadratic")),
        "macro_precision": report["macro avg"]["precision"],
        "macro_recall": report["macro avg"]["recall"],
        "macro_f1": report["macro avg"]["f1-score"],
        "per_class": {n: report[n] for n in config.DEFAULT_CLASS_NAMES},
        "confusion_matrix": cm.tolist(),
        "best_val_qwk": best_qwk,
    }
    with open(args.outputs_dir / "metrics.json", "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)
    save_confusion_matrix(cm, config.DEFAULT_CLASS_NAMES, args.outputs_dir / "confusion_matrix.png")

    print("\n=== Held-out TEST results ===")
    print(classification_report(y_true, y_pred, labels=labels, target_names=config.DEFAULT_CLASS_NAMES, zero_division=0))
    print(f"Accuracy {metrics['accuracy']:.3f} | QWK {metrics['quadratic_weighted_kappa']:.3f}")
    print(f"Saved: {model_path}, metrics.json, confusion_matrix.png")


if __name__ == "__main__":
    main(parse_args())

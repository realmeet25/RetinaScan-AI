"""Automatic APTOS 2019 dataset download via the Kaggle API.

Reads the Kaggle API token from the ``KAGGLE_API_TOKEN`` environment variable
(loaded from ``.env`` by ``config.py``). The token is a JSON object:
    {"username": "<your-kaggle-username>", "key": "<your-kaggle-api-key>"}

Usage:
    python scripts/download_dataset.py

Behaviour:
  1. If the dataset already exists under data/aptos/, download is skipped.
  2. Otherwise authenticates with Kaggle using KAGGLE_API_TOKEN, downloads the
     APTOS 2019 competition files, unzips them and validates the result.
  3. Never prints or stores the token itself.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

# Allow running both as `python scripts/download_dataset.py` and as a module.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402

EXPECTED_FILES = ("train.csv", "train_images")


def _write_kaggle_credentials(token: dict) -> Path:
    """Write the Kaggle token to ~/.kaggle/kaggle.json with safe permissions."""
    kaggle_dir = Path.home() / ".kaggle"
    kaggle_dir.mkdir(parents=True, exist_ok=True)
    cred_path = kaggle_dir / "kaggle.json"
    cred_path.write_text(json.dumps(token), encoding="utf-8")
    try:
        os.chmod(cred_path, 0o600)
    except OSError:  # pragma: no cover - Windows may not support chmod fully
        pass
    return cred_path


def _dataset_complete(data_dir: Path) -> bool:
    csv_ok = (data_dir / "train.csv").exists()
    images_ok = (data_dir / "train_images").is_dir() and \
        any((data_dir / "train_images").glob("*.png"))
    return csv_ok and images_ok


def _validate_dataset(data_dir: Path) -> tuple[bool, str]:
    if not _dataset_complete(data_dir):
        return False, "Dataset incomplete: train.csv and/or train_images missing."
    try:
        import pandas as pd
        df = pd.read_csv(data_dir / "train.csv")
        if df.empty or "diagnosis" not in df.columns or "id_code" not in df.columns:
            return False, "train.csv is malformed (expected id_code, diagnosis columns)."
        image_ids = {p.stem for p in (data_dir / "train_images").glob("*.png")}
        missing = set(df["id_code"].astype(str)) - image_ids
        if missing:
            return False, f"{len(missing)} images listed in train.csv are missing on disk."
        return True, f"Dataset valid: {len(df)} images, {len(image_ids)} files on disk."
    except Exception as exc:  # pragma: no cover
        return False, f"Validation failed: {exc}"


def download() -> int:
    data_dir = Path(config.DATA_DIR)
    data_dir.mkdir(parents=True, exist_ok=True)

    if _dataset_complete(data_dir):
        ok, msg = _validate_dataset(data_dir)
        print(f"[download] Dataset already present: {msg}")
        return 0 if ok else 2

    token = config.KAGGLE_API_TOKEN
    if not token:
        print("[download] ERROR: KAGGLE_API_TOKEN not configured.")
        print("       Create a .env file from .env.example and paste your Kaggle API token:")
        print("       KAGGLE_API_TOKEN='{\"username\": \"...\", \"key\": \"...\"}'")
        print("       Get your token at https://www.kaggle.com/settings -> API -> Create New Token")
        print("       Then accept the APTOS 2019 competition rules at:")
        print("       https://www.kaggle.com/competitions/aptos2019-blindness-detection/rules")
        return 1

    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError as exc:
        print(f"[download] ERROR: kaggle package not installed: {exc}")
        return 1

    cred_path = None
    try:
        cred_path = _write_kaggle_credentials(token)
        api = KaggleApi()
        api.authenticate()

        print(f"[download] Downloading {config.KAGGLE_COMPETITION} competition data (this may take a while)...")
        api.competition_download_files(config.KAGGLE_COMPETITION, path=str(data_dir))

        # competition_download_files usually writes aptos2019-blindness-detection.zip
        zip_candidates = list(data_dir.glob("*.zip"))
        if not zip_candidates:
            print("[download] ERROR: no zip file found after Kaggle download.")
            return 1
        zip_path = zip_candidates[0]

        print(f"[download] Extracting {zip_path.name}...")
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(data_dir)
        zip_path.unlink(missing_ok=True)

        # Kaggle may nest files inside an extra folder; flatten one level if needed.
        for candidate in (data_dir / "aptos2019-blindness-detection", data_dir / "input"):
            if candidate.is_dir() and (candidate / "train.csv").exists():
                for item in candidate.iterdir():
                    shutil.move(str(item), str(data_dir / item.name))
                shutil.rmtree(candidate, ignore_errors=True)
                break

        ok, msg = _validate_dataset(data_dir)
        print(f"[download] {msg}")
        return 0 if ok else 2

    except Exception as exc:  # pragma: no cover - network/auth errors
        print(f"[download] ERROR: Kaggle download failed: {exc}")
        print("       Check your KAGGLE_API_TOKEN, internet connection, and that you accepted")
        print("       the competition rules (see link above).")
        return 1
    finally:
        # Remove the credentials file after use so the token is not left on disk.
        if cred_path is not None:
            cred_path.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(download())

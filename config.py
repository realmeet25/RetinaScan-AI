"""Central configuration for RetinaScan AI.

Values can be overridden through a ``.env`` file next to this project
(loaded via python-dotenv). Never commit real credentials - use
``.env.example`` as a template and paste your own values into ``.env``.
"""
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the project root (silently ignored if missing).
load_dotenv(Path(__file__).resolve().parent / ".env", override=False)

BASE_DIR = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Model files
# ---------------------------------------------------------------------------
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "resnet50_model.pth"
CLASS_NAMES_PATH = MODEL_DIR / "class_names.json"

# ---------------------------------------------------------------------------
# Data (downloaded automatically by scripts/download_dataset.py)
# ---------------------------------------------------------------------------
DATA_DIR = BASE_DIR / "data" / "aptos"
CACHE_DIR = BASE_DIR / "data" / "cache"

# ---------------------------------------------------------------------------
# Outputs
# ---------------------------------------------------------------------------
OUTPUTS_DIR = BASE_DIR / "outputs"
UPLOAD_DIR = OUTPUTS_DIR / "uploads"
RESULTS_DIR = OUTPUTS_DIR / "results"
REPORTS_DIR = OUTPUTS_DIR / "reports"

# ---------------------------------------------------------------------------
# Image / web settings
# ---------------------------------------------------------------------------
IMG_SIZE = 224
MIN_IMAGE_SIDE = 128
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
MAX_CONTENT_LENGTH = 15 * 1024 * 1024  # 15 MB

DEFAULT_CLASS_NAMES = [
    "No DR",
    "Mild NPDR",
    "Moderate NPDR",
    "Severe NPDR",
    "Proliferative DR",
]

DISCLAIMER = (
    "This academic prototype is not a medical device and must not be used to "
    "diagnose, rule out, or treat diabetic retinopathy. Predictions can be wrong "
    "and model confidence is not clinical certainty. A qualified ophthalmologist "
    "must perform and interpret clinical screening."
)

# ---------------------------------------------------------------------------
# Kaggle / dataset configuration
# ---------------------------------------------------------------------------
# Kaggle API token as a JSON string: {"username": "...", "key": "..."}
# Paste your own token into .env (never hardcode credentials here).
KAGGLE_API_TOKEN = None
try:
    import os as _os  # deferred import so dotenv is already loaded
    _raw = _os.environ.get("KAGGLE_API_TOKEN")
    if _raw:
        import json as _json
        KAGGLE_API_TOKEN = _json.loads(_raw)
except Exception:  # pragma: no cover - defensive
    KAGGLE_API_TOKEN = None

KAGGLE_DATASET = "aptos2019-blindness-detection"
KAGGLE_COMPETITION = "aptos2019-blindness-detection"

# Report branding
APP_NAME = "RetinaScan AI"
APP_TAGLINE = "AI-Assisted Diabetic Retinopathy Screening"
DISCLAIMER_SHORT = "Academic prototype - not a medical device"

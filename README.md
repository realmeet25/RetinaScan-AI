# RetinaScan AI

**AI-Assisted Diabetic Retinopathy Screening | B.Tech Minor Project**

RetinaScan AI is an educational prototype that analyses retinal fundus photographs using a fine-tuned ResNet-50 image-classification model. It predicts one of five diabetic retinopathy (DR) severity classes, produces a Grad-CAM explainability heatmap, and generates a downloadable PDF screening summary — all through a modern Flask web interface.

> **Medical disclaimer:** This academic prototype is **not a medical device** and must not be used to diagnose, rule out, or treat diabetic retinopathy. Predictions can be wrong and model confidence is not clinical certainty. A qualified ophthalmologist must perform and interpret clinical screening.

## Features

- Upload PNG/JPG/JPEG retinal fundus photographs (drag & drop or browse)
- Image validation and preprocessing (centre-crop, resize to 224×224, ImageNet normalisation)
- Five-class ResNet-50 prediction with per-class softmax scores
- Grad-CAM overlay for model explainability
- Premium, responsive frontend (no Streamlit — vanilla HTML/CSS/JS + Flask)
- Downloadable PDF screening summary (ReportLab)
- Original upload deleted after analysis (privacy by design)
- Held-out test evaluation: accuracy, macro precision/recall/F1, quadratic weighted kappa, confusion matrix
- Automatic APTOS 2019 dataset download via the Kaggle API (`KAGGLE_API_TOKEN`)

## Classes

| Label | Class |
|---:|---|
| 0 | No DR |
| 1 | Mild NPDR |
| 2 | Moderate NPDR |
| 3 | Severe NPDR |
| 4 | Proliferative DR |

## Project structure

```
RetinaScan-AI/                      (project root = D:\JECRC WORK\Sem. 5\DIP\project\DR)
├── run.ps1                         # one-command setup + dataset + train + launch
├── app.py                          # Flask web application
├── train.py                        # training + held-out test evaluation
├── config.py                       # configuration + .env (KAGGLE_API_TOKEN)
├── requirements.txt                # Python dependencies
├── .env.example                    # copy to .env and paste your Kaggle token
├── .gitignore
├── model/                          # resnet50_model.pth, class_names.json (created by training)
├── data/                           # downloaded dataset (git-ignored)
│   └── aptos/                      # train.csv + train_images/
├── outputs/                        # metrics.json, confusion_matrix.png, splits.csv
│   ├── uploads/                    # transient uploads (deleted after analysis)
│   ├── results/                    # preprocessed input + Grad-CAM PNGs
│   └── reports/                    # generated PDF screening summaries
├── scripts/
│   ├── download_dataset.py         # Kaggle API download, unzip, validate
│   ├── evaluate_samples.py         # smoke test on held-out test images
│   └── inspect_project.py          # read-only health check (model, data, preprocessing)
├── utils/
│   ├── preprocessing.py            # image validation + preprocessing
│   ├── modeling.py                 # ResNet-50 build / load helpers
│   ├── predictor.py                # inference + Grad-CAM
│   └── report.py                   # PDF screening report (ReportLab)
├── templates/
│   └── index.html                  # premium responsive frontend
└── static/
    ├── css/style.css               # premium UI stylesheet
    └── js/app.js                   # fetch-based interactivity
```

## Quick start (Windows PowerShell) — one command

```powershell
git clone https://github.com/YOUR-USERNAME/RetinaScan-AI.git
cd RetinaScan-AI
.\run.ps1
```

`run.ps1` creates the virtual environment, installs the requirements, downloads/prepares the APTOS 2019 dataset through the Kaggle API (skipped if already present), trains the ResNet-50 model (skipped if `model/resnet50_model.pth` already exists), and starts the web app at http://127.0.0.1:5000. On later runs it skips everything already done.

Options: `.\run.ps1 -Epochs 5` (shorter training) and `.\run.ps1 -ForceTrain` (retrain).

If PowerShell blocks the script: `powershell -ExecutionPolicy Bypass -File .\run.ps1`

### One-time Kaggle setup (required for automatic dataset download)

Kaggle only serves the APTOS 2019 dataset to signed-in users who accepted its rules:

1. Create a free Kaggle account → Settings → API → **Create New Token** → download `kaggle.json`.
2. Copy `.env.example` to `.env` and paste the token as `KAGGLE_API_TOKEN`:
   ```text
   KAGGLE_API_TOKEN='{"username": "your_kaggle_username", "key": "your_kaggle_api_key"}'
   ```
3. Open the [APTOS 2019 competition rules page](https://www.kaggle.com/competitions/aptos2019-blindness-detection/rules) and click **I Understand and Accept**.

The token is read from `.env`, written temporarily to `~/.kaggle/kaggle.json` during the download, then deleted — it is never hardcoded or committed.

The training images are several GB, so the first download takes a while. If the dataset is already present under `data/aptos/`, download is skipped.

### Training speed

ResNet-50 on a CPU takes hours. With an NVIDIA GPU, install the CUDA build of PyTorch (see pytorch.org) before running `run.ps1`. Alternatively train for free on a Kaggle GPU: open `training/retinascan_kaggle_training.ipynb` in Kaggle, add the APTOS 2019 competition as input, set the accelerator to GPU, turn Internet on, and *Run All*. Download `resnet50_model.pth` and `class_names.json` into the local `model/` folder, then run `.\run.ps1` (training will be skipped because the model exists).

## Manual commands

```powershell
# create venv + install deps
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# dataset (requires KAGGLE_API_TOKEN in .env)
.\venv\Scripts\python.exe scripts\download_dataset.py

# train (quick smoke test on CPU)
.\venv\Scripts\python.exe train.py --epochs 3 --max-samples 300

# full training
.\venv\Scripts\python.exe train.py --epochs 15

# launch app
.\venv\Scripts\python.exe app.py
# then open http://127.0.0.1:5000

# health check
.\venv\Scripts\python.exe scripts\inspect_project.py
```

## Evaluation

Report only measured results from a held-out test set:
- Accuracy
- Macro precision, recall and F1-score
- Per-class precision and recall
- Confusion matrix
- Quadratic weighted kappa (commonly used for ordinal DR grading)

Because the dataset is imbalanced, accuracy alone is not sufficient. Keep a patient-level split if patient identifiers are available, and avoid data leakage between training and validation/test sets.

## Limitations and future work

- Validate on external clinical datasets.
- Improve image quality assessment and out-of-distribution detection.
- Evaluate sensitivity for referable DR (grade 2+).
- Add OCT analysis only with a suitable labelled OCT dataset and separately validated model.
- Conduct clinical evaluation with qualified ophthalmologists before any real-world use.
  

## Author

**Meet Balani**  
B.Tech, Computer Science & Engineering (Artificial Intelligence & Data Science)  
Academic minor project.

## Dataset licence

The training notebook is designed for the [APTOS 2019 Blindness Detection dataset](https://www.kaggle.com/competitions/aptos2019-blindness-detection/data). Follow Kaggle's terms and dataset conditions. Do not redistribute the dataset with this repository.

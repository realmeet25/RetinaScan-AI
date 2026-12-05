<#
  RetinaScan AI - one-command launcher for Windows PowerShell.
  Usage:   .\run.ps1                 (setup -> dataset -> train -> start app)
           .\run.ps1 -Epochs 5      (shorter training)
           .\run.ps1 -ForceTrain    (retrain even if a model already exists)
  If PowerShell blocks the script:
      powershell -ExecutionPolicy Bypass -File .\run.ps1
#>
param(
    [int]$Epochs = 15,
    [switch]$ForceTrain
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    py -m venv venv
}
$py = ".\venv\Scripts\python.exe"

$marker = ".\venv\.deps-installed"
if (-not (Test-Path $marker) -or ((Get-Item "requirements.txt").LastWriteTime -gt (Get-Item $marker).LastWriteTime)) {
    Write-Host "Installing dependencies (first run takes a few minutes)..." -ForegroundColor Cyan
    & $py -m pip install --upgrade pip
    & $py -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }
    Set-Content -Path $marker -Value (Get-Date)
}

# --- Kaggle token check ----------------------------------------------------
if (-not (Test-Path ".\.env")) {
    Write-Host "NOTE: .env not found. Copy .env.example to .env and add your KAGGLE_API_TOKEN" -ForegroundColor Yellow
    Write-Host "      to enable automatic APTOS 2019 dataset download." -ForegroundColor Yellow
}

if ($ForceTrain -or -not (Test-Path ".\model\resnet50_model.pth")) {
    Write-Host "Downloading/preparing dataset (skipped if already present)..." -ForegroundColor Cyan
    & $py scripts\download_dataset.py
    if ($LASTEXITCODE -ne 0) { throw "Dataset download did not finish - read the message above." }

    Write-Host "Training ResNet-50 model ($Epochs epochs)..." -ForegroundColor Cyan
    & $py train.py --epochs $Epochs
    if ($LASTEXITCODE -ne 0) { throw "Training failed." }
} else {
    Write-Host "Trained model already present - skipping training (use -ForceTrain to retrain)." -ForegroundColor Green
}

Write-Host "Starting RetinaScan AI at http://127.0.0.1:5000" -ForegroundColor Green
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoProfile","-Command","Start-Sleep 5; Start-Process http://127.0.0.1:5000"
& $py app.py

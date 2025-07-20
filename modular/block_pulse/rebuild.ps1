# Rebuild.ps1 - Rebuild Python virtual environment and install dependencies

Write-Host ">>> Removing existing virtual environment (venv)..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Remove-Item -Recurse -Force "venv"
}

Write-Host ">>> Creating a new virtual environment..." -ForegroundColor Yellow
python -m venv venv

Write-Host ">>> Activating the virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate

Write-Host ">>> Upgrading pip..." -ForegroundColor Yellow
pip install --upgrade pip

Write-Host ">>> Installing required dependencies..." -ForegroundColor Yellow
pip install requests feedparser nltk fastapi uvicorn

Write-Host ">>> Downloading NLTK VADER sentiment lexicon..." -ForegroundColor Yellow
python -c "import nltk; nltk.download('vader_lexicon')"

Write-Host ">>> Virtual environment successfully rebuilt!" -ForegroundColor Green
Write-Host ">>> To activate your environment next time, run:" -ForegroundColor Cyan
Write-Host ".\venv\Scripts\Activate" -ForegroundColor White

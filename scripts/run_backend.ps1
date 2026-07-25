# PowerShell script to run Blind Evaluator AI Backend
$Host.UI.RawUI.WindowTitle = "Blind Evaluator AI - Backend Server"

Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "      Blind Evaluator AI - Backend Server" -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host ""

# Change location to the project root (one level up from where the script is located)
$rootPath = Split-Path $PSScriptRoot -Parent
Set-Location $rootPath

$venvPath = Join-Path $rootPath "venv\Scripts\Activate.ps1"

if (Test-Path $venvPath) {
    Write-Host "[INFO] Activating virtual environment..." -ForegroundColor Yellow
    & $venvPath
    Write-Host "[SUCCESS] Starting Uvicorn server on http://0.0.0.0:8000..." -ForegroundColor Green
    python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
} else {
    Write-Host "[ERROR] Virtual environment not found at: $venvPath" -ForegroundColor Red
    Write-Host "Please create it using 'python -m venv venv' and install dependencies." -ForegroundColor Yellow
}

Read-Host -Prompt "Press Enter to exit"

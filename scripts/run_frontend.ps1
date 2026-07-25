# PowerShell script to run Blind Evaluator AI Frontend
$Host.UI.RawUI.WindowTitle = "Blind Evaluator AI - Frontend Console"

Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "      Blind Evaluator AI - Frontend Console" -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host ""

# Change location to the project root (one level up from where the script is located)
$rootPath = Split-Path $PSScriptRoot -Parent
Set-Location $rootPath

$frontendDir = Join-Path $rootPath "frontend"

if (Test-Path $frontendDir) {
    Write-Host "[INFO] Entering frontend directory..." -ForegroundColor Yellow
    Set-Location $frontendDir
    Write-Host "[SUCCESS] Starting Vite frontend server..." -ForegroundColor Green
    npm run dev
} else {
    Write-Host "[ERROR] Frontend directory not found at $frontendDir" -ForegroundColor Red
}

Read-Host -Prompt "Press Enter to exit"

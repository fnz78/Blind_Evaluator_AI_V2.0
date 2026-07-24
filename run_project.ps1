# PowerShell script to run both Backend and Frontend in separate windows
$Host.UI.RawUI.WindowTitle = "Blind Evaluator AI - Runner"

Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "            Blind Evaluator AI Runner" -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "[INFO] Launching backend and frontend servers in separate windows..." -ForegroundColor Yellow

$backendScript = Join-Path $PSScriptRoot "run_backend.ps1"
$frontendScript = Join-Path $PSScriptRoot "run_frontend.ps1"

# Launch Backend
Write-Host "[INFO] Starting Backend Server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy Bypass", "-File `"$backendScript`""

# Wait 2 seconds
Start-Sleep -Seconds 2

# Launch Frontend
Write-Host "[INFO] Starting Frontend Console..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy Bypass", "-File `"$frontendScript`""

Write-Host ""
Write-Host "[SUCCESS] Both servers have been launched!" -ForegroundColor Green
Write-Host "- Backend is running on http://localhost:8000" -ForegroundColor Green
Write-Host "- Frontend is running on http://localhost:5173" -ForegroundColor Green
Write-Host ""
Read-Host -Prompt "Press Enter to exit this runner"

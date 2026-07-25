@echo off
title Blind Evaluator AI - Backend Server
echo ===================================================
echo       Blind Evaluator AI - Backend Server
echo ===================================================
echo.
echo Activating virtual environment and starting Uvicorn...
echo.

:: Change directory to the project root (one level up from where the script is located)
cd /d "%~dp0.."

:: Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment (venv) not found at: .\venv
    echo Please create it by running: python -m venv venv
    echo and install dependencies: pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

:: Activate the virtual environment and run uvicorn
call venv\Scripts\activate.bat
python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Backend failed to start or was stopped with an error.
    pause
)

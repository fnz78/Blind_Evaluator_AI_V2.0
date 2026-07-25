@echo off
title Blind Evaluator AI - Frontend Console
echo ===================================================
echo       Blind Evaluator AI - Frontend Console
echo ===================================================
echo.
echo Starting frontend development server...
echo.

:: Change directory to the project root (one level up from where the script is located)
cd /d "%~dp0.."

if not exist "frontend\package.json" (
    echo [ERROR] Frontend directory or package.json not found!
    echo Please make sure you are in the project root directory.
    echo.
    pause
    exit /b 1
)

cd frontend
call npm run dev

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Frontend failed to start or was stopped.
    pause
)
cd ..

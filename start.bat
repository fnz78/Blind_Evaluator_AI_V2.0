@echo off
title Blind Evaluator  - Launcher
cls
echo =========================================================================
echo                       BLIND EVALUATOR v2.0
echo            Voice-Controlled Answer Sheet Evaluation Assistant
echo =========================================================================
echo.
echo [1/2] Checking environment...
if not exist "%~dp0venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment (venv) not found in project root.
    echo Please ensure venv is set up or run: python -m venv venv
    pause
    exit /b 1
)

echo [2/2] Launching Backend Server and Frontend Console...
echo.

call "%~dp0scripts\run_project.bat"

@echo off
title Blind Evaluator AI - Runner
echo ===================================================
echo             Blind Evaluator AI Runner
echo ===================================================
echo.
echo Launching backend and frontend servers in separate windows...
echo.

:: Launch backend in a new cmd window
echo [INFO] Starting Backend Server...
start "Blind Evaluator AI - Backend" cmd /k "%~dp0run_backend.bat"

:: Small delay to let backend start initializing
timeout /t 2 /nobreak >nul

:: Launch frontend in a new cmd window
echo [INFO] Starting Frontend Console...
start "Blind Evaluator AI - Frontend" cmd /k "%~dp0run_frontend.bat"

echo.
echo [SUCCESS] Both servers have been launched!
echo.
echo - Backend is running at http://localhost:8000
echo - Frontend is running at http://localhost:5173
echo.
echo Keep this window open if you want to see this message, or close it.
echo.
pause

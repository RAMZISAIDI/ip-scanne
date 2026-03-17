@echo off
title Sonatrach IT Monitor
cd /d %~dp0
echo ================================================
echo   Sonatrach IT Infrastructure Monitor
echo ================================================
if not exist .venv (
    echo Creating virtual environment...
    py -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -q -r requirements.txt
echo.
echo Starting server on http://localhost:8080
echo Login: admin / Sonatrach@2024
echo Press CTRL+C to stop
echo.
py app.py
pause

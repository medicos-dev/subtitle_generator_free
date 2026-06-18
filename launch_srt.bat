@echo off
title Local SRT Generator

cd /d "%~dp0"

if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing requirements if missing...
pip install -r requirements.txt

echo.
echo Starting Local SRT Generator...
python run.py

pause

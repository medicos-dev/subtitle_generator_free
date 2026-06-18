@echo off
title OpenSubtitleAI Auto-Launcher

cd /d "%~dp0"

echo [OpenSubtitleAI] Checking for Virtual Environment...
if not exist venv (
    echo [OpenSubtitleAI] First run detected. Creating virtual environment...
    python -m venv venv
)

echo [OpenSubtitleAI] Activating environment...
call venv\Scripts\activate

echo [OpenSubtitleAI] Ensuring requirements are installed...
pip install -r requirements.txt --quiet

echo [OpenSubtitleAI] Starting Application...
python gui.py

pause

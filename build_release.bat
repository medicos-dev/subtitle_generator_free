@echo off
setlocal

echo.
echo ==================================================
echo Building OpenSubtitleAI Release (Portable Directory)
echo ==================================================
echo.

:: Ensure we are in the script's directory
cd /d "%~dp0"

:: Activate the virtual environment
if not exist "venv\Scripts\activate.bat" (
    echo Error: venv not found! Please run the setup first.
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

echo Installing/Updating build requirements...
pip install -r requirements.txt
pip install pyinstaller

echo.
echo Cleaning previous builds...
rmdir /s /q build
rmdir /s /q dist
del /q *.spec

echo.
echo Running PyInstaller...
python -c "import importlib.util; exit(0 if importlib.util.find_spec('llama_cpp') else 1)"
if %ERRORLEVEL% equ 0 (
    echo [OK] llama-cpp-python found. Bundling AI Enhancement support...
    pyinstaller src\gui\app.py ^
      --name=OpenSubtitleAI ^
      --onedir ^
      --noconsole ^
      --hidden-import=gradio ^
      --hidden-import=faster_whisper ^
      --hidden-import=torch ^
      --hidden-import=huggingface_hub ^
      --hidden-import=requests ^
      --hidden-import=psutil ^
      --hidden-import=llama_cpp ^
      --collect-data=gradio ^
      --collect-all=faster_whisper ^
      --collect-all=ctranslate2 ^
      --clean
) else (
    echo [WARNING] llama-cpp-python NOT found. Building basic version...
    pyinstaller src\gui\app.py ^
      --name=OpenSubtitleAI ^
      --onedir ^
      --noconsole ^
      --hidden-import=gradio ^
      --hidden-import=faster_whisper ^
      --hidden-import=torch ^
      --hidden-import=huggingface_hub ^
      --hidden-import=requests ^
      --hidden-import=psutil ^
      --collect-data=gradio ^
      --collect-all=faster_whisper ^
      --collect-all=ctranslate2 ^
      --clean
)

echo.
if exist "dist\OpenSubtitleAI\OpenSubtitleAI.exe" (
    echo ==================================================
    echo BUILD SUCCESSFUL!
    echo.
    echo Your portable release is located at:
    echo %~dp0dist\OpenSubtitleAI\
    echo.
    echo IMPORTANT: Do not forget to copy Launch.bat, README.md, and your assets folder
    echo into the OpenSubtitleAI directory before zipping it for the final release.
    echo ==================================================
) else (
    echo ==================================================
    echo BUILD FAILED. See logs above.
    echo ==================================================
)

pause

@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo Failed to create virtual environment.
        echo Install Python 3.11 or newer and tick "Add Python to PATH".
        pause
        exit /b 1
    )
)

echo Installing libraries, about 70 MB. This happens only on the first run...
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check uv==0.13.13
".venv\Scripts\python.exe" -m uv pip install --compile-bytecode --python ".venv\Scripts\python.exe" -r requirements.txt
if errorlevel 1 (
    echo Fast installer failed. Retrying with pip...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)

if errorlevel 1 (
    echo Dependency installation failed. Check your internet and Python version.
    pause
    exit /b 1
)

copy /y requirements.txt ".venv\installed.txt" >nul
echo Setup complete!
if /i not "%~1"=="nopause" pause

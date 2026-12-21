@echo off
cd /d "%~dp0"
title Quant Backtester

echo ========================================
echo       Quant Backtester
echo ========================================
echo.

rem Delete a broken environment, for example one copied from another PC
".venv\Scripts\python.exe" -c "import sys" >nul 2>&1
if errorlevel 1 if exist ".venv" rmdir /s /q ".venv"

rem Install only on first run or when requirements.txt has changed
fc /b requirements.txt ".venv\installed.txt" >nul 2>&1
if errorlevel 1 (
    call setup.bat nopause
    if errorlevel 1 exit /b 1
)

echo Starting Quant Backtester, please wait...
echo Your browser will open when the app is ready.
echo Keep this window open while using the app.
echo.

".venv\Scripts\python.exe" app.py

echo.
echo Backtester stopped.
pause

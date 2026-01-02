@echo off
REM Air Quality Project Scheduler Launcher
REM Windows Batch Script

echo.
echo ========================================
echo  AIR QUALITY PROJECT - SCHEDULER
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist ".venv\" (
    echo Setting up virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Install requirements if needed
echo Checking dependencies...
pip install -q -r requirements.txt

REM Clear screen and start scheduler
cls
echo.
echo ✓ Environment ready
echo.
echo Starting scheduler...
echo Press Ctrl+C to stop
echo.

python scheduler.py

pause

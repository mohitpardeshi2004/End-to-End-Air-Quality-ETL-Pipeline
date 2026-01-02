#!/bin/bash
# Air Quality Project Scheduler Launcher
# Linux/MacOS Script

echo ""
echo "========================================"
echo " AIR QUALITY PROJECT - SCHEDULER"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Setting up virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install requirements
echo "Checking dependencies..."
pip install -q -r requirements.txt

# Start scheduler
clear
echo ""
echo "✓ Environment ready"
echo ""
echo "Starting scheduler..."
echo "Press Ctrl+C to stop"
echo ""

python scheduler.py

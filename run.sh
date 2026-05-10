#!/bin/bash
# Launcher for macOS / Linux. Run: chmod +x run.sh && ./run.sh
cd "$(dirname "$0")"

# Pick the right Python command
if command -v python3 >/dev/null 2>&1; then
    PY=python3
elif command -v python >/dev/null 2>&1; then
    PY=python
else
    echo "Python not found. Install Python 3.9+ from https://www.python.org/downloads/"
    exit 1
fi

# Check streamlit installed
if ! $PY -c "import streamlit" >/dev/null 2>&1; then
    echo "=== Installing dependencies (first run) ==="
    $PY -m pip install --upgrade pip
    $PY -m pip install -r requirements.txt || {
        echo "Installation failed."
        exit 1
    }
fi

echo "Launching app at http://localhost:8501"
$PY -m streamlit run app.py

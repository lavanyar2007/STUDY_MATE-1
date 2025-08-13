#!/bin/bash

echo "========================================"
echo "  StudyMate - IBM Granite AI Assistant"
echo "========================================"
echo

echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://python.org"
    exit 1
fi

echo "Python found! Launching StudyMate..."
echo
echo "Opening browser at http://localhost:8501"
echo "Press Ctrl+C to stop StudyMate"
echo

python3 -m streamlit run studymate_complete.py --server.headless false --server.port 8501 --browser.gatherUsageStats false

echo
echo "StudyMate stopped. Goodbye!"

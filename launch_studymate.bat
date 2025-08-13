@echo off
echo ========================================
echo   StudyMate - IBM Granite AI Assistant
echo ========================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Python found! Launching StudyMate...
echo.
echo Opening browser at http://localhost:8501
echo Press Ctrl+C to stop StudyMate
echo.

python -m streamlit run studymate_complete.py --server.headless false --server.port 8501 --browser.gatherUsageStats false

echo.
echo StudyMate stopped. Goodbye!
pause

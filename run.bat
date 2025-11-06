@echo off
REM AI Push-up Tracker - Startup Script for Windows
REM This script activates the virtual environment (if it exists) and runs the Streamlit app

echo 🚀 Starting AI Push-up Tracker...
echo.

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo 📦 Activating virtual environment...
    call venv\Scripts\activate.bat
) else if exist "env\Scripts\activate.bat" (
    echo 📦 Activating virtual environment...
    call env\Scripts\activate.bat
) else (
    echo ⚠️  No virtual environment found. Using system Python.
    echo 💡 Tip: Create a virtual environment with 'python -m venv venv'
    echo.
)

REM Check if streamlit is installed
where streamlit >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Streamlit is not installed!
    echo 📥 Installing dependencies...
    pip install -r requirements.txt
    echo.
)

REM Run the Streamlit app
echo 🎬 Launching application...
echo 📱 The app will open in your default browser
echo ⏹️  Press Ctrl+C to stop the server
echo.

streamlit run app.py


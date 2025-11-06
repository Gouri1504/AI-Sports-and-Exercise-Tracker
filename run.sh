#!/bin/bash

# AI Push-up Tracker - Startup Script
# This script activates the virtual environment (if it exists) and runs the Streamlit app

echo "🚀 Starting AI Push-up Tracker..."
echo ""

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
elif [ -d "env" ]; then
    echo "📦 Activating virtual environment..."
    source env/bin/activate
else
    echo "⚠️  No virtual environment found. Using system Python."
    echo "💡 Tip: Create a virtual environment with 'python -m venv venv'"
    echo ""
fi

# Check if streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit is not installed!"
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
    echo ""
fi

# Run the Streamlit app
echo "🎬 Launching application..."
echo "📱 The app will open in your default browser"
echo "⏹️  Press Ctrl+C to stop the server"
echo ""

streamlit run app.py


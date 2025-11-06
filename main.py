#!/usr/bin/env python3
"""
AI Sports & Exercise Tracker
Main entry point for the application
"""

import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config.settings import LOGGING_CONFIG
from src.utils.logger import setup_logger

# Setup logging
setup_logger(config=LOGGING_CONFIG)
logger = logging.getLogger(__name__)


def main():
    """Main application entry point."""
    logger.info("="*60)
    logger.info("AI Sports & Exercise Tracker v3.0")
    logger.info("="*60)
    
    print("\n" + "="*60)
    print("🏃 AI Sports & Exercise Tracker v3.0")
    print("="*60)
    print("\n📋 Available Applications:")
    print("\n  🏋️  WORKOUT TRACKING:")
    print("     1. Push-ups Tracker (Webcam/Video Upload)")
    print("        Command: streamlit run src/ui/streamlit_app.py")
    print("\n     2. Badminton Tracker (Real-time Play & Learn Serve)")
    print("        Command: streamlit run src/ui/badminton_app.py")
    print("\n  📹 LIVE STREAMING:")
    print("     3. WebRTC Live Workout Tracker (Real-time Analysis)")
    print("        Command: streamlit run src/ui/webrtc_app.py")
    print("\n  🤖 AI ANALYSIS:")
    print("     4. Gemini AI Coach (Advanced Video/JSON Analysis)")
    print("        Command: streamlit run src/ui/gemini_app.py")
    print("\n" + "="*60)
    print("\n🚀 Quick Start Commands:")
    print("\n  # Push-ups Tracker")
    print("  streamlit run src/ui/streamlit_app.py")
    print("\n  # Live WebRTC Streaming")
    print("  streamlit run src/ui/webrtc_app.py")
    print("\n  # AI Gemini Coach")
    print("  streamlit run src/ui/gemini_app.py")
    print("\n  # Badminton Tracker")
    print("  streamlit run src/ui/badminton_app.py")
    print("\n" + "="*60)
    print("\n📦 Installation:")
    print("     pip install -r requirements.txt")
    print("\n📚 Documentation:")
    print("     See README.md for detailed information")
    print("\n" + "="*60 + "\n")
    
    logger.info("Application menu displayed")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Application terminated by user")
        print("\n👋 Goodbye!")
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
        sys.exit(1)


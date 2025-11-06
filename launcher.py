#!/usr/bin/env python3
"""
Interactive Launcher for AI Sports & Exercise Tracker
Provides an easy menu to launch different applications.
"""

import sys
import os
import subprocess
from pathlib import Path


def clear_screen():
    """Clear terminal screen."""
    os.system('clear' if os.name != 'nt' else 'cls')


def print_header():
    """Print application header."""
    print("\n" + "="*70)
    print("🏃 AI Sports & Exercise Tracker v3.0")
    print("="*70)


def print_menu():
    """Print main menu."""
    print("\n📋 Select Application to Launch:\n")
    print("  🏋️  WORKOUT TRACKING:")
    print("     [1] Push-ups Tracker (Webcam/Video Upload)")
    print("     [2] Badminton Tracker (Real-time Play & Learn Serve)")
    print("\n  📹 LIVE STREAMING:")
    print("     [3] WebRTC Live Workout Tracker (Real-time Analysis)")
    print("\n  🤖 AI ANALYSIS:")
    print("     [4] Gemini AI Coach (Advanced Video/JSON Analysis)")
    print("\n  📚 OTHER:")
    print("     [5] View Documentation")
    print("     [6] Install Dependencies")
    print("     [0] Exit")
    print("\n" + "="*70)


def launch_app(app_path: str, app_name: str):
    """
    Launch a Streamlit application.
    
    Args:
        app_path: Path to the Streamlit app
        app_name: Name of the application
    """
    print(f"\n🚀 Launching {app_name}...")
    print("="*70)
    print(f"\n💡 Press Ctrl+C to stop the application\n")
    
    try:
        subprocess.run([
            sys.executable,
            "-m",
            "streamlit",
            "run",
            app_path
        ], check=True)
    except KeyboardInterrupt:
        print(f"\n\n👋 {app_name} stopped")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error launching {app_name}: {e}")
    except FileNotFoundError:
        print("\n❌ Streamlit not found. Please install dependencies first.")
        print("   Run: pip install -r requirements.txt")


def install_dependencies():
    """Install project dependencies."""
    print("\n📦 Installing dependencies...")
    print("="*70 + "\n")
    
    try:
        subprocess.run([
            sys.executable,
            "-m",
            "pip",
            "install",
            "-r",
            "requirements.txt"
        ], check=True)
        print("\n✅ Dependencies installed successfully!")
        input("\nPress Enter to continue...")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error installing dependencies: {e}")
        input("\nPress Enter to continue...")


def view_documentation():
    """Display documentation information."""
    clear_screen()
    print_header()
    print("\n📚 Documentation")
    print("="*70 + "\n")
    
    readme_path = Path("README.md")
    if readme_path.exists():
        print("📄 README.md found!")
        print("\nKey Features:")
        print("  ✅ Push-up tracking with real-time form feedback")
        print("  ✅ Badminton shot detection and serve learning")
        print("  ✅ WebRTC live streaming for real-time analysis")
        print("  ✅ Gemini AI-powered workout coaching")
        print("  ✅ JSON export with detailed rep analysis")
        print("  ✅ Comprehensive logging system")
        print("\nProject Structure:")
        print("  src/")
        print("  ├── config/       - Configuration files")
        print("  ├── core/         - Base classes and core logic")
        print("  ├── detectors/    - Workout detection modules")
        print("  ├── integrations/ - External service integrations")
        print("  ├── ui/           - Streamlit user interfaces")
        print("  └── utils/        - Utility functions")
        print("\nFor full documentation, open README.md in your editor.")
    else:
        print("⚠️  README.md not found in current directory")
    
    print("\n" + "="*70)
    input("\nPress Enter to continue...")


def main():
    """Main launcher function."""
    apps = {
        '1': ('src/ui/streamlit_app.py', 'Push-ups Tracker'),
        '2': ('src/ui/badminton_app.py', 'Badminton Tracker'),
        '3': ('src/ui/webrtc_app.py', 'WebRTC Live Tracker'),
        '4': ('src/ui/gemini_app.py', 'Gemini AI Coach'),
    }
    
    while True:
        clear_screen()
        print_header()
        print_menu()
        
        choice = input("\n👉 Enter your choice (0-6): ").strip()
        
        if choice == '0':
            print("\n👋 Goodbye!")
            break
        
        elif choice in apps:
            app_path, app_name = apps[choice]
            launch_app(app_path, app_name)
        
        elif choice == '5':
            view_documentation()
        
        elif choice == '6':
            install_dependencies()
        
        else:
            print("\n❌ Invalid choice. Please try again.")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Launcher closed. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


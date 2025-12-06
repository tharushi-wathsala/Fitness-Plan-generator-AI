#!/usr/bin/env python3
"""
Run script for Fitness Plan Generator
This script starts the Flask backend server.
"""

import os
import sys
import subprocess
from pathlib import Path

def check_environment():
    """Check if the environment is properly set up."""
    # Check if .env file exists
    if not os.path.exists(".env"):
        print("❌ .env file not found")
        print("Please run setup.py first or create .env file manually")
        return False
    
    # Check if virtual environment exists
    if not os.path.exists("venv"):
        print("❌ Virtual environment not found")
        print("Please run setup.py first")
        return False
    
    # Check if requirements are installed
    try:
        import flask
        import groq
        import flask_cors
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please run setup.py first")
        return False

def start_backend():
    """Start the Flask backend server."""
    print("🚀 Starting Fitness Plan Generator backend...")
    
    # Change to backend directory
    backend_dir = Path(__file__).parent / "backend"
    os.chdir(backend_dir)
    
    # Determine the correct Python executable
    if os.name == 'nt':  # Windows
        python_cmd = "..\\venv\\Scripts\\python"
    else:  # Unix/Linux/Mac
        python_cmd = "../venv/bin/python"
    
    try:
        # Start the Flask app
        subprocess.run([python_cmd, "app.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Backend server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start backend: {e}")
        sys.exit(1)

def main():
    """Main run function."""
    print("💪 Fitness Plan Generator")
    print("=" * 30)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Start backend
    start_backend()

if __name__ == "__main__":
    main()

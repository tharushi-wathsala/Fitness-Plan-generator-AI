#!/usr/bin/env python3
"""
Setup script for Fitness Plan Generator
This script helps set up the development environment and install dependencies.
"""

import os
import sys
import subprocess
import shutil

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

def create_virtual_environment():
    """Create virtual environment if it doesn't exist."""
    if os.path.exists("venv"):
        print("✅ Virtual environment already exists")
        return True
    
    return run_command("python -m venv venv", "Creating virtual environment")

def install_dependencies():
    """Install required dependencies."""
    if os.name == 'nt':  # Windows
        pip_command = "venv\\Scripts\\pip"
    else:  # Unix/Linux/Mac
        pip_command = "venv/bin/pip"
    
    return run_command(f"{pip_command} install -r requirements.txt", "Installing dependencies")

def setup_environment_file():
    """Set up environment file if it doesn't exist."""
    if os.path.exists(".env"):
        print("✅ .env file already exists")
        return True
    
    if os.path.exists("env.example"):
        shutil.copy("env.example", ".env")
        print("✅ Created .env file from env.example")
        print("⚠️  Please edit .env file and add your API keys")
        return True
    else:
        print("❌ env.example file not found")
        return False

def main():
    """Main setup function."""
    print("🚀 Setting up Fitness Plan Generator...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create virtual environment
    if not create_virtual_environment():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Setup environment file
    if not setup_environment_file():
        sys.exit(1)
    
    print("=" * 50)
    print("🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit .env file and add your API keys")
    print("2. Start the backend: cd backend && python app.py")
    print("3. Open frontend/index.html in your browser")
    print("\nFor detailed instructions, see README.md")

if __name__ == "__main__":
    main()

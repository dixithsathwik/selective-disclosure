#!/usr/bin/env python3
"""
Startup script for the Selective Disclosure System
This script checks prerequisites and starts the application
"""

import os
import sys
import subprocess
import requests
import time

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import flask
        import cryptography
        import jwt
        import requests
        print("✅ Required Python packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("   Run: pip install -r requirements.txt")
        return False

def check_ipfs():
    """Check if IPFS is running"""
    try:
        response = requests.post("http://127.0.0.1:5001/api/v0/id", timeout=5)
        if response.status_code == 200:
            print("✅ IPFS node is running")
            return True
    except:
        pass
    
    print("❌ IPFS node is not running")
    print("   Please start IPFS Desktop or IPFS daemon:")
    print("   1. Install IPFS Desktop: https://ipfs.io/docs/install/")
    print("   2. Or use CLI: ipfs init && ipfs daemon")
    return False

def create_directories():
    """Create necessary directories"""
    directories = ['keys', 'static', 'static/js', 'templates']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✅ Project directories created")

def start_application():
    """Start the Flask application"""
    print("\n🚀 Starting Selective Disclosure System...")
    print("   Web interface: http://localhost:5000")
    print("   API health: http://localhost:5000/health")
    print("\n   Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Failed to start application: {e}")

def main():
    """Main startup function"""
    print("🔍 Selective Disclosure System - Startup Check")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    if not check_dependencies():
        sys.exit(1)
    
    if not check_ipfs():
        print("\n⚠️  IPFS is not running, but continuing anyway...")
        print("   Some features may not work without IPFS")
    
    # Setup
    create_directories()
    
    # Start application
    start_application()

if __name__ == "__main__":
    main()

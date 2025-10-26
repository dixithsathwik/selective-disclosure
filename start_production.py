#!/usr/bin/env python3
"""
Production startup script for Selective Disclosure System
"""

import os
import sys
import subprocess

def check_python_version():
    """Check if Python version is 3.8+"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import pymongo
        import jwt
        import cryptography
        print("✅ All dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def check_mongodb():
    """Check if MongoDB is available"""
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=3000)
        client.server_info()
        print("✅ MongoDB connection successful")
        return True
    except Exception as e:
        print(f"⚠️  MongoDB not available: {e}")
        print("⚠️  System will use in-memory storage (not recommended for production)")
        return False

def check_ipfs():
    """Check if IPFS is available"""
    try:
        import requests
        response = requests.post('http://127.0.0.1:5001/api/v0/id', timeout=3)
        if response.status_code == 200:
            print("✅ IPFS connection successful")
            return True
    except:
        pass
    print("⚠️  IPFS not available - mock CIDs will be used")
    return False

def start_production_server():
    """Start production server with gunicorn"""
    print("\n🚀 Starting production server...")
    print("📍 Server will be available at: http://0.0.0.0:5000")
    print("📝 Press Ctrl+C to stop the server\n")
    
    try:
        # Start gunicorn server
        os.execvp('gunicorn', [
            'gunicorn',
            '--bind', '0.0.0.0:5000',
            '--workers', '4',
            '--worker-class', 'sync',
            '--timeout', '120',
            '--access-logfile', '-',
            '--error-logfile', '-',
            'app:app'
        ])
    except FileNotFoundError:
        print("❌ Gunicorn not found. Installing...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'gunicorn'])
        print("✅ Gunicorn installed. Starting server...")
        os.execvp('gunicorn', [
            'gunicorn',
            '--bind', '0.0.0.0:5000',
            '--workers', '4',
            '--worker-class', 'sync',
            '--timeout', '120',
            '--access-logfile', '-',
            '--error-logfile', '-',
            'app:app'
        ])

def main():
    """Main entry point"""
    print("=" * 50)
    print("Selective Disclosure System - Production Mode")
    print("=" * 50)
    
    # Pre-flight checks
    check_python_version()
    if not check_dependencies():
        sys.exit(1)
    
    check_mongodb()
    check_ipfs()
    
    print("\n" + "=" * 50)
    
    # Start production server
    start_production_server()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
        sys.exit(0)

#!/usr/bin/env python3
"""
IPFS Connection Test Script
This script tests the connection to IPFS Desktop or IPFS daemon
"""

import requests
import json
import os
import sys

def test_ipfs_connection(host='127.0.0.1', port=5002):
    """
    Test connection to IPFS node
    
    Args:
        host: IPFS host (default: 127.0.0.1)
        port: IPFS API port (default: 5001)
    
    Returns:
        tuple: (success: bool, message: str, client_url: str or None)
    """
    base_url = f"http://{host}:{port}/api/v0"
    
    print(f"🔍 Attempting to connect to IPFS at {host}:{port}...")
    print(f"   API URL: {base_url}")
    
    try:
        # Test connection by getting node ID
        response = requests.post(f"{base_url}/id", timeout=5)
        
        if response.status_code == 200:
            node_info = json.loads(response.text)
            
            print("✅ Successfully connected to IPFS!")
            print(f"\n📋 Node Information:")
            print(f"   Node ID: {node_info.get('ID', 'N/A')}")
            print(f"   Agent Version: {node_info.get('AgentVersion', 'N/A')}")
            print(f"   Protocol Version: {node_info.get('ProtocolVersion', 'N/A')}")
            
            public_key = node_info.get('PublicKey', '')
            if public_key:
                print(f"   Public Key: {public_key[:50]}...")
            
            return True, "Connected successfully", base_url
        else:
            error_msg = f"❌ HTTP {response.status_code}: IPFS API returned an error"
            return False, error_msg, None
        
    except requests.exceptions.ConnectionError:
        error_msg = f"❌ IPFS connection error: Cannot reach {host}:{port}\n"
        error_msg += "   Make sure IPFS Desktop or IPFS daemon is running."
        return False, error_msg, None
        
    except Exception as e:
        error_msg = f"❌ Unexpected error: {str(e)}\n"
        error_msg += "   Make sure IPFS Desktop or IPFS daemon is running."
        return False, error_msg, None


def test_ipfs_upload_download(base_url):
    """
    Test IPFS upload and download functionality using HTTP API
    
    Args:
        base_url: Base URL of the IPFS API
        
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        print("\n🧪 Testing IPFS upload and download...")
        
        # Create a test file
        test_content = b"Hello from Selective Disclosure System! This is a test file."
        test_filename = "test_file.txt"
        
        # Write test file
        with open(test_filename, 'wb') as f:
            f.write(test_content)
        
        # Upload to IPFS using multipart form data
        print("   Uploading test file to IPFS...")
        with open(test_filename, 'rb') as f:
            files = {'file': (test_filename, f, 'application/octet-stream')}
            response = requests.post(f"{base_url}/add", files=files, timeout=30)
        
        # Clean up test file
        if os.path.exists(test_filename):
            os.remove(test_filename)
        
        if response.status_code == 200:
            # Parse response - IPFS returns newline-delimited JSON
            result = json.loads(response.text.strip().split('\n')[-1])
            cid = result.get('Hash')
            
            if not cid:
                return False, "No Hash in IPFS response"
            
            print(f"   ✅ File uploaded successfully!")
            print(f"   CID: {cid}")
            
            # Download from IPFS
            print("   Downloading file from IPFS...")
            download_response = requests.post(
                f"{base_url}/cat",
                params={'arg': cid},
                timeout=30
            )
            
            if download_response.status_code == 200:
                downloaded_content = download_response.content
                
                if downloaded_content == test_content:
                    print(f"   ✅ File downloaded successfully!")
                    print(f"   Content matches: {downloaded_content.decode()}")
                    return True, "Upload and download test passed"
                else:
                    return False, "Downloaded content does not match original"
            else:
                return False, f"Download failed: HTTP {download_response.status_code}"
        else:
            return False, f"Upload failed: HTTP {response.status_code}"
            
    except Exception as e:
        return False, f"Upload/download test failed: {str(e)}"


def main():
    """Main function"""
    print("=" * 60)
    print("🚀 IPFS Connection Test Tool")
    print("   Using direct HTTP API calls")
    print("=" * 60)
    print()
    
    # Test connection
    success, message, base_url = test_ipfs_connection()
    print(f"\n{message}")
    
    if not success:
        print("\n💡 Troubleshooting Tips:")
        print("   1. Make sure IPFS Desktop is running")
        print("      - Look for the IPFS icon in your system tray")
        print("   2. Or start IPFS daemon manually:")
        print("      - Open terminal/command prompt")
        print("      - Run: ipfs daemon")
        print("   3. Check if IPFS is listening on port 5001")
        print("      - In IPFS Desktop: Settings > API Address")
        print("   4. Try restarting IPFS Desktop")
        print("   5. Check if firewall is blocking port 5001")
        print("\n⚠️  The application will continue but IPFS features will be disabled.")
        return
    
    # Test upload/download functionality
    success, message = test_ipfs_upload_download(base_url)
    print(f"\n{message}")
    
    print("\n" + "=" * 60)
    print("✅ IPFS is ready to use!")
    print("   You can now run the Selective Disclosure System")
    print("=" * 60)


if __name__ == "__main__":
    main()

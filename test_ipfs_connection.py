#!/usr/bin/env python3
"""
Test IPFS connection on port 5002
"""
import requests

def test_ipfs_connection():
    ipfs_host = '127.0.0.1'
    ipfs_port = 5002
    base_url = f"http://{ipfs_host}:{ipfs_port}/api/v0"
    
    print(f"Testing IPFS connection at {base_url}")
    
    try:
        # Test connection
        response = requests.post(f"{base_url}/id", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ Successfully connected to IPFS!")
            print(f"   Node ID: {data.get('ID', 'Unknown')}")
            print(f"   Agent Version: {data.get('AgentVersion', 'Unknown')}")
            return True
        else:
            print(f"❌ Failed to connect: HTTP {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Failed to connect to IPFS node at {ipfs_host}:{ipfs_port}")
        print("   Make sure IPFS is running on port 5002")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == '__main__':
    test_ipfs_connection()

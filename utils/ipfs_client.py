import requests
import os
import json
from typing import Optional

class IPFSClient:
    def __init__(self, ipfs_host='127.0.0.1', ipfs_port=5002):
        self.ipfs_host = ipfs_host
        self.ipfs_port = ipfs_port
        self.base_url = f"http://{ipfs_host}:{ipfs_port}/api/v0"
        self.connected = False
        self._connect()
    
    def _connect(self):
        """Establish connection to IPFS node via HTTP API"""
        try:
            # Test connection by getting node ID
            response = requests.post(f"{self.base_url}/id", timeout=5)
            if response.status_code == 200:
                self.connected = True
                print(f"Connected to IPFS node at {self.ipfs_host}:{self.ipfs_port}")
            else:
                print(f"Failed to connect to IPFS: HTTP {response.status_code}")
                self.connected = False
        except requests.exceptions.ConnectionError:
            print(f"Failed to connect to IPFS node at {self.ipfs_host}:{self.ipfs_port}")
            print("Make sure IPFS Desktop or IPFS daemon is running")
            self.connected = False
        except Exception as e:
            print(f"Failed to connect to IPFS node: {e}")
            self.connected = False
    
    def upload_file(self, file_data, filename=None):
        """
        Upload encrypted file to IPFS using HTTP API
        
        Args:
            file_data: The encrypted file data (bytes)
            filename: Optional filename for the file
            
        Returns:
            str: Content Identifier (CID) of the uploaded file
        """
        if not self.connected:
            raise ConnectionError("IPFS client not connected")
        
        try:
            # Create a temporary file for upload
            temp_file = f"temp_{filename}" if filename else "temp_upload"
            with open(temp_file, 'wb') as f:
                f.write(file_data)
            
            # Upload to IPFS using multipart form data
            with open(temp_file, 'rb') as f:
                files = {'file': (filename or 'file', f, 'application/octet-stream')}
                response = requests.post(f"{self.base_url}/add", files=files, timeout=30)
            
            # Clean up temporary file
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            if response.status_code == 200:
                # Parse response - IPFS returns newline-delimited JSON
                result = json.loads(response.text.strip().split('\n')[-1])
                cid = result.get('Hash')
                if cid:
                    return cid
                else:
                    raise Exception("No Hash in IPFS response")
            else:
                raise Exception(f"IPFS upload failed with status {response.status_code}: {response.text}")
            
        except Exception as e:
            raise Exception(f"Failed to upload to IPFS: {e}")
    
    def download_file(self, cid):
        """
        Download file from IPFS using CID via HTTP API
        
        Args:
            cid: Content Identifier of the file
            
        Returns:
            bytes: File data
        """
        if not self.connected:
            raise ConnectionError("IPFS client not connected")
        
        try:
            # Download file content using cat API
            response = requests.post(f"{self.base_url}/cat", params={'arg': cid}, timeout=30)
            
            if response.status_code == 200:
                return response.content
            else:
                raise Exception(f"IPFS download failed with status {response.status_code}: {response.text}")
            
        except Exception as e:
            raise Exception(f"Failed to download from IPFS: {e}")
    
    def get_file_info(self, cid):
        """
        Get information about a file in IPFS
        
        Args:
            cid: Content Identifier of the file
            
        Returns:
            dict: File information
        """
        if not self.connected:
            raise ConnectionError("IPFS client not connected")
        
        try:
            # Get file stats using files/stat API
            response = requests.post(
                f"{self.base_url}/files/stat",
                params={'arg': f'/ipfs/{cid}'},
                timeout=10
            )
            
            if response.status_code == 200:
                stats = json.loads(response.text)
                return {
                    "cid": cid,
                    "size": stats.get('Size', 0),
                    "type": stats.get('Type', 'unknown')
                }
            else:
                raise Exception(f"Failed to get file info: HTTP {response.status_code}")
            
        except Exception as e:
            raise Exception(f"Failed to get file info: {e}")
    
    def is_connected(self):
        """Check if IPFS client is connected"""
        return self.connected
    
    def test_connection(self):
        """Test IPFS connection"""
        try:
            response = requests.post(f"{self.base_url}/id", timeout=5)
            if response.status_code == 200:
                self.connected = True
                return True
            else:
                self.connected = False
                return False
        except:
            self.connected = False
            return False

import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import secrets

class EncryptionManager:
    def __init__(self):
        self.algorithm = "AES-256"
    
    def generate_key(self):
        """Generate a random AES-256 key"""
        return Fernet.generate_key()
    
    def encrypt_document(self, document_data, key=None):
        """
        Encrypt document data using AES-256
        
        Args:
            document_data: The document content to encrypt
            key: Optional encryption key, generates new one if not provided
            
        Returns:
            tuple: (encrypted_data, key_used)
        """
        if key is None:
            key = self.generate_key()
        
        fernet = Fernet(key)
        
        # Convert to bytes if string
        if isinstance(document_data, str):
            document_data = document_data.encode('utf-8')
        
        encrypted_data = fernet.encrypt(document_data)
        return encrypted_data, key
    
    def decrypt_document(self, encrypted_data, key):
        """
        Decrypt document data using AES-256
        
        Args:
            encrypted_data: The encrypted document content
            key: The encryption key
            
        Returns:
            bytes: Decrypted document data
        """
        fernet = Fernet(key)
        decrypted_data = fernet.decrypt(encrypted_data)
        return decrypted_data
    
    def store_key_securely(self, key, document_id):
        """
        Store encryption key securely (in production, use proper key management)
        
        Args:
            key: The encryption key to store
            document_id: Unique identifier for the document
            
        Returns:
            str: Key reference for later retrieval
        """
        # In production, integrate with proper key management service
        # For demo purposes, we'll use a simple file-based approach
        key_dir = "keys"
        os.makedirs(key_dir, exist_ok=True)
        
        key_file = os.path.join(key_dir, f"{document_id}.key")
        with open(key_file, 'wb') as f:
            f.write(key)
        
        return f"key_{document_id}"
    
    def retrieve_key(self, key_reference):
        """
        Retrieve encryption key using reference
        
        Args:
            key_reference: The key reference from storage
            
        Returns:
            bytes: The encryption key
        """
        # Extract document ID from key reference
        document_id = key_reference.replace("key_", "")
        key_file = os.path.join("keys", f"{document_id}.key")
        
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            raise ValueError(f"Key not found for reference: {key_reference}")
    
    def generate_document_id(self):
        """Generate a unique document ID"""
        return secrets.token_urlsafe(32)

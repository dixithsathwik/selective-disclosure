import jwt
import time
from datetime import datetime, timedelta, timezone
import os
import secrets
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend

class JWTHandler:
    def __init__(self, key_dir="keys"):
        self.key_dir = key_dir
        os.makedirs(key_dir, exist_ok=True)
        self.algorithm = 'RS256'
        self.private_key = self._load_or_generate_private_key()
        self.public_key = self._load_or_generate_public_key()
    
    def _load_or_generate_private_key(self):
        """Load or generate RSA private key"""
        private_key_path = os.path.join(self.key_dir, 'jwt_private_key.pem')
        
        if os.path.exists(private_key_path):
            with open(private_key_path, 'rb') as f:
                return serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())
        
        # Generate new RSA private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        
        # Save to file
        pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        with open(private_key_path, 'wb') as f:
            f.write(pem)
        
        return private_key
    
    def _load_or_generate_public_key(self):
        """Load or generate RSA public key"""
        public_key_path = os.path.join(self.key_dir, 'jwt_public_key.pem')
        
        if os.path.exists(public_key_path):
            with open(public_key_path, 'rb') as f:
                return serialization.load_pem_public_key(f.read(), backend=default_backend())
        
        # Extract public key from private key
        public_key = self.private_key.public_key()
        
        # Save to file
        pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        with open(public_key_path, 'wb') as f:
            f.write(pem)
        
        return public_key
    
    def _get_private_key_pem(self):
        """Get private key in PEM format for JWT encoding"""
        return self.private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
    
    def _get_public_key_pem(self):
        """Get public key in PEM format for JWT verification"""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
    
    def create_claim_token(self, claim_data, issuer_name, expiration_hours=24):
        """
        Create a JWT token for a verified claim
        
        Args:
            claim_data: Dictionary containing claim information
            issuer_name: Name of the issuing authority
            expiration_hours: Token expiration time in hours
            
        Returns:
            str: Signed JWT token
        """
        now = datetime.now(timezone.utc)
        expiration = now + timedelta(hours=expiration_hours)
        
        # Build the payload with individual fields from claim_data
        # claim_data now contains individual fields as top-level items
        payload = {
            'claim_type': claim_data.get('claim_type'),
            'iss': issuer_name,  # issuer
            'iat': int(now.timestamp()),  # issued at
            'exp': int(expiration.timestamp())  # expiration
        }
        
        # Add all other fields from claim_data (excluding claim_type which is already added)
        for key, value in claim_data.items():
            if key != 'claim_type':  # Skip claim_type as it's already added
                payload[key] = value
        
        # Sign with RSA private key
        token = jwt.encode(payload, self._get_private_key_pem(), algorithm=self.algorithm)
        
        return token
    
    def verify_claim_token(self, token):
        """
        Verify a JWT claim token
        
        Args:
            token: JWT token to verify
            
        Returns:
            dict: Decoded and verified token payload, or None if invalid
        """
        try:
            # Decode and verify the token using RSA public key
            payload = jwt.decode(
                token, 
                self._get_public_key_pem(),  # Use public key for verification
                algorithms=[self.algorithm]
            )
            
            # Additional validation
            if not payload.get('claim_type'):
                return None
            
            if not payload.get('iss'):
                return None
            
            return payload
            
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
        except Exception:
            return None
    
    def get_token_info(self, token):
        """
        Get token information without verification (for debugging)
        
        Args:
            token: JWT token
            
        Returns:
            dict: Token payload (unverified)
        """
        try:
            # Decode without verification
            payload = jwt.decode(token, options={"verify_signature": False})
            return payload
        except Exception:
            return None
    
    def create_document_access_token(self, cid, requester_id, issuer_name):
        """
        Create a token for document access request
        
        Args:
            cid: IPFS Content Identifier
            requester_id: ID of the entity requesting access
            issuer_name: Name of the issuing authority
            
        Returns:
            str: Signed JWT token for document access
        """
        now = datetime.now(timezone.utc)
        expiration = now + timedelta(hours=1)  # Short-lived access token
        
        payload = {
            'access_type': 'document',
            'cid': cid,
            'requester': requester_id,
            'issuer': issuer_name,
            'iat': int(now.timestamp()),
            'exp': int(expiration.timestamp())
        }
        
        token = jwt.encode(payload, self._get_private_key_pem(), algorithm=self.algorithm)
        return token
    
    def verify_access_token(self, token):
        """
        Verify a document access token
        
        Args:
            token: Access token to verify
            
        Returns:
            dict: Decoded and verified token payload, or None if invalid
        """
        try:
            payload = jwt.decode(
                token,
                self._get_public_key_pem(),
                algorithms=[self.algorithm]
            )
            
            if payload.get('access_type') != 'document':
                return None
                
            return payload
            
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
        except Exception:
            return None

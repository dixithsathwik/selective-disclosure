import jwt
import time
from datetime import datetime, timedelta
import os
import secrets

class JWTHandler:
    def __init__(self):
        # In production, use proper key management
        self.issuer_private_key = os.getenv('ISSUER_PRIVATE_KEY', self._generate_private_key())
        self.issuer_public_key = os.getenv('ISSUER_PUBLIC_KEY', self._generate_public_key())
        self.algorithm = 'RS256'
    
    def _generate_private_key(self):
        """Generate a private key for demo purposes"""
        # In production, use proper RSA key generation
        return secrets.token_urlsafe(32)
    
    def _generate_public_key(self):
        """Generate a public key for demo purposes"""
        # In production, use proper RSA key generation
        return secrets.token_urlsafe(32)
    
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
        now = datetime.utcnow()
        expiration = now + timedelta(hours=expiration_hours)
        
        payload = {
            'claim': claim_data.get('claim_type'),
            'issuer': issuer_name,
            'iss': issuer_name,  # issuer
            'sub': claim_data.get('subject_id'),  # subject (user ID)
            'iat': int(now.timestamp()),  # issued at
            'exp': int(expiration.timestamp()),  # expiration
            'claim_data': claim_data,
            'jti': secrets.token_urlsafe(16)  # JWT ID for uniqueness
        }
        
        # For demo purposes, we'll use HMAC instead of RSA
        # In production, use proper RSA signing
        token = jwt.encode(payload, self.issuer_private_key, algorithm='HS256')
        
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
            # Decode and verify the token
            payload = jwt.decode(
                token, 
                self.issuer_private_key,  # In production, use public key
                algorithms=['HS256']
            )
            
            # Additional validation
            if not payload.get('claim'):
                return None
            
            if not payload.get('issuer'):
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
        now = datetime.utcnow()
        expiration = now + timedelta(hours=1)  # Short-lived access token
        
        payload = {
            'access_type': 'document',
            'cid': cid,
            'requester': requester_id,
            'issuer': issuer_name,
            'iat': int(now.timestamp()),
            'exp': int(expiration.timestamp()),
            'jti': secrets.token_urlsafe(16)
        }
        
        token = jwt.encode(payload, self.issuer_private_key, algorithm='HS256')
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
                self.issuer_private_key,
                algorithms=['HS256']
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

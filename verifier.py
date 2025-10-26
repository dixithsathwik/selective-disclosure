from flask import request, jsonify
import json
import os

class VerifierAPI:
    def __init__(self, jwt_handler, encryption_manager, ipfs_client):
        self.jwt_handler = jwt_handler
        self.encryption_manager = encryption_manager
        self.ipfs_client = ipfs_client
    
    def verify_claim(self, request):
        """
        Verify a claim token presented by a user
        
        Expected request format:
        {
            "token": "jwt_token",
            "required_claim": "degree_verified"  # optional
        }
        """
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            token = data.get('token')
            required_claim = data.get('required_claim')
            
            if not token:
                return jsonify({"error": "Token required"}), 400
            
            # Verify the token
            token_payload = self.jwt_handler.verify_claim_token(token)
            
            if not token_payload:
                return jsonify({
                    "verified": False,
                    "error": "Invalid or expired token"
                }), 401
            
            # Check if the required claim matches
            if required_claim and token_payload.get('claim') != required_claim:
                return jsonify({
                    "verified": False,
                    "error": f"Token does not contain required claim: {required_claim}"
                }), 400
            
            # Extract claim information
            claim_info = {
                "verified": True,
                "claim": token_payload.get('claim'),
                "issuer": token_payload.get('issuer'),
                "subject": token_payload.get('sub'),
                "issued_at": token_payload.get('iat'),
                "expires_at": token_payload.get('exp'),
                "claim_data": token_payload.get('claim_data', {}),
                "verification_timestamp": self._get_current_timestamp()
            }
            
            return jsonify(claim_info)
            
        except Exception as e:
            return jsonify({"error": f"Claim verification failed: {str(e)}"}), 500
    
    def request_full_document(self, request):
        """
        Request access to the full document (requires coordination with issuer)
        
        Expected request format:
        {
            "cid": "Qm12345abcd...",
            "requester_id": "verifier123",
            "reason": "Employment verification"
        }
        """
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            cid = data.get('cid')
            requester_id = data.get('requester_id')
            reason = data.get('reason', 'Document verification')
            
            if not cid or not requester_id:
                return jsonify({
                    "error": "Missing required fields: cid, requester_id"
                }), 400
            
            # Create access request token
            access_token = self.jwt_handler.create_document_access_token(
                cid, requester_id, "UniversityXYZ"
            )
            
            # In a real implementation, this would be sent to the issuer
            # For demo purposes, we'll return the access request
            return jsonify({
                "success": True,
                "message": "Document access request created",
                "access_token": access_token,
                "next_step": "Send this access_token to the issuer's /issuer/request_document_access endpoint",
                "issuer_endpoint": "/issuer/request_document_access"
            })
            
        except Exception as e:
            return jsonify({"error": f"Document access request failed: {str(e)}"}), 500
    
    def download_and_decrypt_document(self, cid, encryption_key):
        """
        Download document from IPFS and decrypt it
        
        Args:
            cid: IPFS Content Identifier
            encryption_key: AES encryption key
            
        Returns:
            bytes: Decrypted document data
        """
        try:
            # Download encrypted document from IPFS
            if not self.ipfs_client.is_connected():
                raise ConnectionError("IPFS not available")
            
            encrypted_data = self.ipfs_client.download_file(cid)
            
            # Decrypt the document
            decrypted_data = self.encryption_manager.decrypt_document(
                encrypted_data, 
                encryption_key.encode('utf-8') if isinstance(encryption_key, str) else encryption_key
            )
            
            return decrypted_data
            
        except Exception as e:
            raise Exception(f"Document download/decryption failed: {str(e)}")
    
    def verify_document_integrity(self, cid):
        """
        Verify document integrity using IPFS
        
        Args:
            cid: IPFS Content Identifier
            
        Returns:
            dict: Integrity verification result
        """
        try:
            if not self.ipfs_client.is_connected():
                return {"verified": False, "error": "IPFS not available"}
            
            # Get file information from IPFS
            file_info = self.ipfs_client.get_file_info(cid)
            
            if not file_info:
                return {"verified": False, "error": "Document not found in IPFS"}
            
            return {
                "verified": True,
                "cid": cid,
                "size": file_info.get('size', 0),
                "type": file_info.get('type', 'unknown'),
                "message": "Document integrity verified"
            }
            
        except Exception as e:
            return {"verified": False, "error": f"Integrity check failed: {str(e)}"}
    
    def _get_current_timestamp(self):
        """Get current timestamp"""
        import time
        return int(time.time())
    
    def create_verification_report(self, claim_verification, document_verification=None):
        """
        Create a comprehensive verification report
        
        Args:
            claim_verification: Result from claim verification
            document_verification: Optional document verification
            
        Returns:
            dict: Comprehensive verification report
        """
        report = {
            "verification_timestamp": self._get_current_timestamp(),
            "claim_verification": claim_verification,
            "overall_status": "verified" if claim_verification.get('verified') else "failed"
        }
        
        if document_verification:
            report["document_verification"] = document_verification
            if not document_verification.get('verified'):
                report["overall_status"] = "failed"
        
        return report

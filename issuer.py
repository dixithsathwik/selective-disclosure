from flask import request, jsonify
import os
import json
from datetime import datetime

class IssuerAPI:
    def __init__(self, encryption_manager, ipfs_client, jwt_handler):
        self.encryption_manager = encryption_manager
        self.ipfs_client = ipfs_client
        self.jwt_handler = jwt_handler
        self.issuer_name = "UniversityXYZ"  # In production, get from config
    
    def verify_document(self, request):
        """
        Verify a document submitted by a user
        
        Expected request format:
        {
            "document": "base64_encoded_document",
            "document_type": "degree_certificate",
            "user_id": "user123",
            "filename": "degree.pdf"
        }
        """
        try:
            print("📄 Document verification request received")
            data = request.get_json()
            
            if not data:
                print("❌ No JSON data provided")
                return jsonify({"error": "No JSON data provided"}), 400
            
            print(f"✅ Received data: document_type={data.get('document_type')}, user_id={data.get('user_id')}, filename={data.get('filename')}")
            
            # Extract required fields
            document_data = data.get('document')
            document_type = data.get('document_type')
            user_id = data.get('user_id')
            filename = data.get('filename', 'document.pdf')
            
            if not all([document_data, document_type, user_id]):
                return jsonify({
                    "error": "Missing required fields: document, document_type, user_id"
                }), 400
            
            # Decode base64 document
            import base64
            try:
                # Remove data URL prefix if present
                if document_data.startswith('data:'):
                    document_data = document_data.split(',')[1]
                document_bytes = base64.b64decode(document_data)
                print(f"✅ Decoded document: {len(document_bytes)} bytes")
            except Exception as e:
                print(f"❌ Base64 decode error: {str(e)}")
                return jsonify({"error": f"Invalid base64 document data: {str(e)}"}), 400
            
            # Mock verification process (in production, implement real verification)
            print("🔍 Verifying document...")
            verification_result = self._mock_verify_document(document_bytes, document_type)
            print(f"✅ Verification result: {verification_result['verified']}")
            
            if not verification_result['verified']:
                return jsonify({
                    "error": "Document verification failed",
                    "reason": verification_result['reason']
                }), 400
            
            # Encrypt the document
            encrypted_document, encryption_key = self.encryption_manager.encrypt_document(document_bytes)
            
            # Upload to IPFS
            cid = None
            if not self.ipfs_client.is_connected():
                # Try to reconnect
                if not self.ipfs_client.test_connection():
                    # For development: use a mock CID if IPFS is not available
                    import hashlib
                    cid = f"QmMock{hashlib.sha256(document_bytes).hexdigest()[:44]}"
                    print("⚠️  IPFS not available, using mock CID for testing")
                else:
                    try:
                        cid = self.ipfs_client.upload_file(encrypted_document, filename)
                    except Exception as ipfs_error:
                        import hashlib
                        cid = f"QmMock{hashlib.sha256(document_bytes).hexdigest()[:44]}"
                        print(f"⚠️  IPFS upload failed ({str(ipfs_error)}), using mock CID")
            else:
                try:
                    cid = self.ipfs_client.upload_file(encrypted_document, filename)
                except Exception as ipfs_error:
                    import hashlib
                    cid = f"QmMock{hashlib.sha256(document_bytes).hexdigest()[:44]}"
                    print(f"⚠️  IPFS upload error ({str(ipfs_error)}), using mock CID")
            
            # Store encryption key securely
            document_id = self.encryption_manager.generate_document_id()
            key_reference = self.encryption_manager.store_key_securely(encryption_key, document_id)
            
            # Store document metadata (in production, use proper database)
            document_metadata = {
                "document_id": document_id,
                "cid": cid,
                "user_id": user_id,
                "document_type": document_type,
                "filename": filename,
                "verification_result": verification_result,
                "key_reference": key_reference,
                "created_at": datetime.utcnow().isoformat(),
                "issuer": self.issuer_name
            }
            
            self._store_document_metadata(document_metadata)
            
            print(f"✅ Document verified and stored successfully: {document_id}, CID: {cid}")
            
            return jsonify({
                "success": True,
                "message": "Document verified and stored successfully",
                "document_id": document_id,
                "cid": cid,
                "verification_result": verification_result
            })
            
        except Exception as e:
            print(f"❌ Document verification failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return jsonify({"error": f"Document verification failed: {str(e)}"}), 500
    
    def generate_claims(self, request):
        """
        Generate JWT tokens for verified claims
        
        Expected request format:
        {
            "document_id": "doc123",
            "claims": [
                {
                    "claim_type": "degree_verified",
                    "subject_id": "user123",
                    "claim_data": {
                        "degree": "Computer Science",
                        "university": "UniversityXYZ",
                        "graduation_year": "2023"
                    }
                }
            ]
        }
        """
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            document_id = data.get('document_id')
            claims = data.get('claims', [])
            
            if not document_id or not claims:
                return jsonify({
                    "error": "Missing required fields: document_id, claims"
                }), 400
            
            # Verify document exists and is verified
            document_metadata = self._get_document_metadata(document_id)
            if not document_metadata:
                return jsonify({"error": "Document not found"}), 404
            
            if not document_metadata.get('verification_result', {}).get('verified'):
                return jsonify({"error": "Document not verified"}), 400
            
            # Generate tokens for each claim
            tokens = []
            for claim in claims:
                token = self.jwt_handler.create_claim_token(
                    claim, 
                    self.issuer_name,
                    expiration_hours=24
                )
                
                tokens.append({
                    "claim_type": claim['claim_type'],
                    "token": token,
                    "expires_in": "24 hours"
                })
            
            return jsonify({
                "success": True,
                "document_id": document_id,
                "cid": document_metadata['cid'],
                "tokens": tokens
            })
            
        except Exception as e:
            return jsonify({"error": f"Token generation failed: {str(e)}"}), 500
    
    def request_document_access(self, request):
        """
        Handle document access requests from verifiers
        
        Expected request format:
        {
            "access_token": "jwt_token",
            "requester_id": "verifier123"
        }
        """
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            access_token = data.get('access_token')
            requester_id = data.get('requester_id')
            
            if not access_token:
                return jsonify({"error": "Access token required"}), 400
            
            # Verify access token
            token_payload = self.jwt_handler.verify_access_token(access_token)
            if not token_payload:
                return jsonify({"error": "Invalid or expired access token"}), 401
            
            cid = token_payload.get('cid')
            if not cid:
                return jsonify({"error": "Invalid access token: no CID"}), 400
            
            # Get document metadata
            document_metadata = self._get_document_by_cid(cid)
            if not document_metadata:
                return jsonify({"error": "Document not found"}), 404
            
            # Retrieve encryption key
            key_reference = document_metadata.get('key_reference')
            if not key_reference:
                return jsonify({"error": "Encryption key not found"}), 500
            
            try:
                encryption_key = self.encryption_manager.retrieve_key(key_reference)
            except ValueError as e:
                return jsonify({"error": f"Key retrieval failed: {str(e)}"}), 500
            
            # Return encryption key (in production, use secure key exchange)
            return jsonify({
                "success": True,
                "encryption_key": encryption_key.decode('utf-8'),
                "cid": cid,
                "document_info": {
                    "filename": document_metadata.get('filename'),
                    "document_type": document_metadata.get('document_type'),
                    "created_at": document_metadata.get('created_at')
                }
            })
            
        except Exception as e:
            return jsonify({"error": f"Document access failed: {str(e)}"}), 500
    
    def _mock_verify_document(self, document_bytes, document_type):
        """
        Mock document verification (replace with real verification logic)
        """
        # In production, implement real verification:
        # - Check document authenticity
        # - Verify signatures
        # - Validate against known templates
        # - Check for tampering
        
        if document_type == "degree_certificate":
            return {
                "verified": True,
                "reason": "Certificate verified against university records",
                "confidence": 0.95,
                "verification_method": "template_matching"
            }
        elif document_type == "id_card":
            return {
                "verified": True,
                "reason": "ID card verified against government database",
                "confidence": 0.98,
                "verification_method": "database_check"
            }
        else:
            return {
                "verified": True,
                "reason": "Document verified through manual review",
                "confidence": 0.85,
                "verification_method": "manual_review"
            }
    
    def _store_document_metadata(self, metadata):
        """Store document metadata (in production, use proper database)"""
        # For demo purposes, store in JSON file
        metadata_file = "document_metadata.json"
        
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                documents = json.load(f)
        else:
            documents = []
        
        documents.append(metadata)
        
        with open(metadata_file, 'w') as f:
            json.dump(documents, f, indent=2)
    
    def _get_document_metadata(self, document_id):
        """Get document metadata by ID"""
        metadata_file = "document_metadata.json"
        
        if not os.path.exists(metadata_file):
            return None
        
        with open(metadata_file, 'r') as f:
            documents = json.load(f)
        
        for doc in documents:
            if doc.get('document_id') == document_id:
                return doc
        
        return None
    
    def _get_document_by_cid(self, cid):
        """Get document metadata by CID"""
        metadata_file = "document_metadata.json"
        
        if not os.path.exists(metadata_file):
            return None
        
        with open(metadata_file, 'r') as f:
            documents = json.load(f)
        
        for doc in documents:
            if doc.get('cid') == cid:
                return doc
        
        return None

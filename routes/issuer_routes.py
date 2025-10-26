from flask import Blueprint, request, jsonify, render_template
import base64
import hashlib
from datetime import datetime, timezone
from utils.extract_utils import DocumentExtractor
from utils.encryption import EncryptionManager
from utils.ipfs_client import IPFSClient
from utils.jwt_handler import JWTHandler
from utils.database import DatabaseManager

issuer_bp = Blueprint('issuer', __name__, url_prefix='/issuer')

def init_issuer_routes(encryption_manager, ipfs_client, jwt_handler, database_manager):
    """Initialize issuer routes with dependencies"""
    
    document_extractor = DocumentExtractor()
    
    @issuer_bp.route('/')
    def issuer_page():
        """Render issuer page"""
        return render_template('issuer.html')
    
    @issuer_bp.route('/upload', methods=['POST'])
    def upload_document():
        """Upload and process document"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            document_data = data.get('document')
            filename = data.get('filename', 'document.pdf')
            
            if not document_data:
                return jsonify({"error": "No document provided"}), 400
            
            # Decode base64 document
            if document_data.startswith('data:'):
                document_data = document_data.split(',')[1]
            
            document_bytes = base64.b64decode(document_data)
            
            # Extract information from document
            extraction_result = document_extractor.extract_from_document(document_bytes, filename)
            extracted_fields = extraction_result.get('extracted_fields', {})
            
            # Store document bytes in session (temporary)
            # In production, store in database or session
            document_hash = hashlib.sha256(document_bytes).hexdigest()
            
            return jsonify({
                "success": True,
                "extracted_fields": extracted_fields,
                "document_hash": document_hash,
                "message": "Document uploaded successfully"
            })
            
        except Exception as e:
            return jsonify({"error": f"Upload failed: {str(e)}"}), 500
    
    @issuer_bp.route('/generate_tokens', methods=['POST'])
    def generate_tokens():
        """Generate disclosure tokens for selected fields"""
        try:
            data = request.get_json()
            
            document_bytes = data.get('document_bytes')
            selected_fields = data.get('selected_fields', [])
            document_type = data.get('document_type', 'general')
            issuer_name = data.get('issuer_name', 'UniversityXYZ')
            
            if not document_bytes or not selected_fields:
                return jsonify({"error": "Missing required fields"}), 400
            
            # Decode base64 if needed
            if isinstance(document_bytes, str):
                if document_bytes.startswith('data:'):
                    document_bytes = document_bytes.split(',')[1]
                document_bytes = base64.b64decode(document_bytes)
            
            # Encrypt the document
            encrypted_document, encryption_key = encryption_manager.encrypt_document(document_bytes)
            
            # Upload to IPFS
            cid = None
            try:
                if ipfs_client.is_connected():
                    cid = ipfs_client.upload_file(encrypted_document, 'document')
            except Exception as e:
                print(f"IPFS upload error: {e}")
                # Use mock CID if IPFS fails
                cid = f"QmMock{hashlib.sha256(document_bytes).hexdigest()[:44]}"
            
            # Extract field values
            extraction_result = document_extractor.extract_from_document(document_bytes, 'document')
            extracted_fields = extraction_result.get('extracted_fields', {})
            
            # Collect all selected fields into a single token
            selected_data = {}
            for field_name in selected_fields:
                if field_name in extracted_fields:
                    selected_data[field_name] = extracted_fields[field_name]
            
            if not selected_data:
                return jsonify({"error": "No valid fields selected"}), 400
            
            # Generate a single token with all selected fields as individual claims
            # Build token payload with individual fields (no nested claim_data)
            token_payload = {
                'claim_type': 'document_verified',
            }
            # Add each selected field as a top-level claim
            for field_name, field_value in selected_data.items():
                token_payload[field_name] = field_value
            
            token = jwt_handler.create_claim_token(
                token_payload,
                issuer_name,
                expiration_hours=5/60  # 5 minutes in hours
            )
            
            # Store in database
            document_id = encryption_manager.generate_document_id()
            key_reference = encryption_manager.store_key_securely(encryption_key, document_id)
            
            metadata = {
                "document_id": document_id,
                "cid": cid,
                "document_type": document_type,
                "extracted_fields": extracted_fields,
                "key_reference": key_reference,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "issuer": issuer_name
            }
            
            database_manager.store_document_metadata(metadata)
            
            # Convert encryption key to base64 for easy sharing
            encryption_key_b64 = base64.b64encode(encryption_key).decode('utf-8')
            
            return jsonify({
                "success": True,
                "document_id": document_id,
                "cid": cid,
                "token": token,
                "encryption_key": encryption_key_b64,
                "selected_fields": list(selected_data.keys()),
                "fields": selected_data
            })
            
        except Exception as e:
            return jsonify({"error": f"Token generation failed: {str(e)}"}), 500
    
    return issuer_bp

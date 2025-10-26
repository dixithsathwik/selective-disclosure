from flask import Blueprint, request, jsonify, render_template
from utils.jwt_handler import JWTHandler
from utils.encryption import EncryptionManager
from utils.ipfs_client import IPFSClient
from utils.database import DatabaseManager

verifier_bp = Blueprint('verifier', __name__, url_prefix='/verifier')

def init_verifier_routes(jwt_handler, encryption_manager, ipfs_client, database_manager):
    """Initialize verifier routes with dependencies"""
    
    @verifier_bp.route('/')
    def verifier_page():
        """Render verifier page"""
        return render_template('verifier.html')
    
    @verifier_bp.route('/verify_claim', methods=['POST'])
    def verify_claim():
        """Verify a claim token"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            token = data.get('token')
            
            if not token:
                return jsonify({"error": "Token required"}), 400
            
            # Verify the token
            token_payload = jwt_handler.verify_claim_token(token)
            
            if not token_payload:
                return jsonify({
                    "verified": False,
                    "error": "Invalid or expired token"
                }), 401
            
            # Extract individual fields from token (excluding JWT standard claims)
            individual_fields = {}
            for key, value in token_payload.items():
                # Skip JWT standard claims
                if key not in ['iss', 'sub', 'iat', 'exp', 'claim', 'claim_type']:
                    individual_fields[key] = value
            
            # Extract claim information
            claim_info = {
                "verified": True,
                "claim": token_payload.get('claim_type', token_payload.get('claim')),
                "issuer": token_payload.get('iss'),
                "issued_at": token_payload.get('iat'),
                "expires_at": token_payload.get('exp'),
                "fields": individual_fields,  # Individual fields instead of claim_data
                "verification_timestamp": int(__import__('time').time())
            }
            
            return jsonify(claim_info)
            
        except Exception as e:
            return jsonify({"error": f"Claim verification failed: {str(e)}"}), 500
    
    @verifier_bp.route('/request_document', methods=['POST'])
    def request_document():
        """Request full document access"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            cid = data.get('cid')
            encryption_key = data.get('encryption_key')
            
            if not cid or not encryption_key:
                return jsonify({"error": "CID and encryption key required"}), 400
            
            # Download encrypted document from IPFS
            try:
                if not ipfs_client.is_connected():
                    return jsonify({"error": "IPFS not available"}), 503
                
                encrypted_data = ipfs_client.download_file(cid)
                
                # Decode the base64 key before decryption
                import base64
                if isinstance(encryption_key, str):
                    # If it's a base64 string, decode it
                    try:
                        encryption_key = base64.b64decode(encryption_key)
                    except:
                        # If it's not valid base64, treat as raw string
                        encryption_key = encryption_key.encode('utf-8')
                
                # Decrypt the document
                decrypted_data = encryption_manager.decrypt_document(
                    encrypted_data,
                    encryption_key
                )
                
                # Detect file type from magic bytes
                import base64
                file_extension = ".bin"  # Default extension
                mime_type = "application/octet-stream"
                
                if len(decrypted_data) >= 4:
                    # Check for PDF
                    if decrypted_data[:4] == b'%PDF':
                        file_extension = ".pdf"
                        mime_type = "application/pdf"
                    # Check for PNG
                    elif decrypted_data[:8] == b'\x89PNG\r\n\x1a\n':
                        file_extension = ".png"
                        mime_type = "image/png"
                    # Check for JPEG
                    elif decrypted_data[:3] == b'\xff\xd8\xff':
                        file_extension = ".jpg"
                        mime_type = "image/jpeg"
                    # Check for GIF
                    elif decrypted_data[:6] in [b'GIF87a', b'GIF89a']:
                        file_extension = ".gif"
                        mime_type = "image/gif"
                
                # Return base64 encoded document
                document_base64 = base64.b64encode(decrypted_data).decode('utf-8')
                
                return jsonify({
                    "success": True,
                    "document": document_base64,
                    "cid": cid,
                    "file_extension": file_extension,
                    "mime_type": mime_type
                })
                
            except Exception as e:
                return jsonify({"error": f"Document retrieval failed: {str(e)}"}), 500
            
        except Exception as e:
            return jsonify({"error": f"Request failed: {str(e)}"}), 500
    
    return verifier_bp

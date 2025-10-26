from flask import Blueprint, render_template, request, jsonify
from utils.database import DatabaseManager
from utils.jwt_handler import JWTHandler

user_bp = Blueprint('user', __name__, url_prefix='/user')

def init_user_routes(database_manager, jwt_handler):
    """Initialize user routes with dependencies"""
    
    @user_bp.route('/')
    def user_dashboard():
        """Render user dashboard"""
        return render_template('user.html')
    
    @user_bp.route('/tokens', methods=['GET'])
    def get_user_tokens():
        """Get all tokens for a user"""
        try:
            # In production, this would filter by user_id
            # For now, return all documents
            # This is a simplified implementation
            
            return jsonify({
                "success": True,
                "tokens": [],
                "message": "No tokens found"
            })
            
        except Exception as e:
            return jsonify({"error": f"Failed to get tokens: {str(e)}"}), 500
    
    @user_bp.route('/share_token', methods=['POST'])
    def share_token():
        """Share a token with a verifier"""
        try:
            data = request.get_json()
            
            token = data.get('token')
            verifier_id = data.get('verifier_id')
            
            if not token:
                return jsonify({"error": "Token required"}), 400
            
            # In production, this would:
            # 1. Store the sharing relationship
            # 2. Send notification to verifier
            # 3. Log the sharing event
            
            return jsonify({
                "success": True,
                "message": "Token shared successfully"
            })
            
        except Exception as e:
            return jsonify({"error": f"Failed to share token: {str(e)}"}), 500
    
    return user_bp

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from utils.encryption import EncryptionManager
from utils.ipfs_client import IPFSClient
from utils.jwt_handler import JWTHandler
from utils.database import DatabaseManager
from routes.issuer_routes import init_issuer_routes
from routes.verifier_routes import init_verifier_routes

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize components
encryption_manager = EncryptionManager()

# Initialize IPFS client with configurable port from environment
ipfs_host = os.getenv('IPFS_HOST', '127.0.0.1')
ipfs_port = int(os.getenv('IPFS_PORT', 5002))
ipfs_client = IPFSClient(ipfs_host=ipfs_host, ipfs_port=ipfs_port)

jwt_handler = JWTHandler()
database_manager = DatabaseManager()

# Register blueprints
issuer_bp = init_issuer_routes(encryption_manager, ipfs_client, jwt_handler, database_manager)
verifier_bp = init_verifier_routes(jwt_handler, encryption_manager, ipfs_client, database_manager)

app.register_blueprint(issuer_bp)
app.register_blueprint(verifier_bp)

@app.route('/')
def index():
    """Main landing page"""
    return render_template('index.html')

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Selective Disclosure API is running"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

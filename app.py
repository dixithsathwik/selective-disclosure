from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
from dotenv import load_dotenv
from issuer import IssuerAPI
from verifier import VerifierAPI
from utils.encryption import EncryptionManager
from utils.ipfs_client import IPFSClient
from utils.jwt_handler import JWTHandler

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize components
encryption_manager = EncryptionManager()
ipfs_client = IPFSClient()
jwt_handler = JWTHandler()

# Initialize API modules
issuer_api = IssuerAPI(encryption_manager, ipfs_client, jwt_handler)
verifier_api = VerifierAPI(jwt_handler, encryption_manager, ipfs_client)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Selective Disclosure API is running"})

# Issuer endpoints
@app.route('/issuer/verify_doc', methods=['POST'])
def verify_document():
    return issuer_api.verify_document(request)

@app.route('/issuer/generate_claims', methods=['POST'])
def generate_claims():
    return issuer_api.generate_claims(request)

@app.route('/issuer/request_document_access', methods=['POST'])
def request_document_access():
    return issuer_api.request_document_access(request)

# Verifier endpoints
@app.route('/verifier/verify_claim', methods=['POST'])
def verify_claim():
    return verifier_api.verify_claim(request)

@app.route('/verifier/request_full_document', methods=['POST'])
def request_full_document():
    return verifier_api.request_full_document(request)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

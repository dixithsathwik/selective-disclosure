# Selective Disclosure System

A secure, privacy-preserving document verification system that allows users to share verified claims without exposing the full document content.

## 📑 Table of Contents

- [Features](#-features)
- [Quick Start](#-quick-start)
- [Detailed Setup](#-detailed-setup-instructions)
- [IPFS Configuration](#-ipfs-configuration)
- [Starting the System](#-starting-the-system)
- [Using the System](#-using-the-system)
- [API Documentation](#-api-documentation)
- [Architecture](#-architecture)
- [Testing](#-testing)
- [Troubleshooting](#-troubleshooting)

## 🚀 Features

- **AES-256 Encryption**: Military-grade encryption for document security
- **IPFS Storage**: Decentralized, immutable document storage
- **JWT Tokens**: Cryptographically signed claim verification
- **Selective Disclosure**: Share only necessary information
- **Web Interface**: User-friendly document upload and verification
- **Zero-Knowledge Verification**: Verifiers don't see full documents

## ⚡ Quick Start

### Prerequisites

- **Python 3.8+** installed
- **IPFS Desktop** or **IPFS CLI** installed
- **Git** (optional)

### 5-Minute Setup

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Start IPFS Desktop (or run: ipfs daemon)

# 3. Test IPFS connection
python test_ipfs_connection.py

# 4. Start the application
python start.py

# 5. Open browser to http://localhost:5000
```

## 📖 Detailed Setup Instructions

### Step 1: Install Python Dependencies

Make sure you have Python 3.8 or higher installed:

```bash
python --version
```

Install required packages:

```bash
pip install -r requirements.txt
```

**Required Packages:**
- Flask (Web framework)
- Flask-CORS (Cross-origin resource sharing)
- cryptography (AES encryption)
- PyJWT (JWT tokens)
- requests (HTTP requests for IPFS API integration)

### Step 2: Setup IPFS

You have two options:

#### Option A: IPFS Desktop (Recommended)

1. **Download IPFS Desktop** from [https://ipfs.io/docs/install/](https://ipfs.io/docs/install/)
2. **Install and run** IPFS Desktop
3. **Check status** - Look for IPFS icon in system tray
4. **Verify connection** by running:
   ```bash
   python test_ipfs_connection.py
   ```

> **Note**: IPFS Desktop is easier to use and doesn't require command line access. See [IPFS_SETUP.md](IPFS_SETUP.md) for detailed instructions.

#### Option B: IPFS CLI

```bash
# Initialize IPFS (first time only)
ipfs init

# Start IPFS daemon
ipfs daemon
```

Keep this terminal open. Open a new terminal for the application.

### Step 3: Configure Environment (Optional)

Copy the example environment file:

```bash
# Windows
copy env.example .env

# Linux/Mac
cp env.example .env
```

Edit `.env` to customize settings (optional for testing).

### Step 4: Start the Application

**Option 1: Using the startup script (Recommended)**

```bash
python start.py
```

This script will:
- Check Python version
- Verify dependencies
- Check IPFS connection
- Start the Flask application

**Option 2: Direct start**

```bash
python app.py
```

### Step 5: Access the Application

Open your web browser and navigate to:

```
http://localhost:5000
```

You should see the Selective Disclosure System homepage.

## 🖥️ IPFS Configuration

### Using IPFS Desktop

1. **Start IPFS Desktop** application
2. **Verify it's running** - Check system tray for IPFS icon
3. **Test connection**:
   ```bash
   python test_ipfs_connection.py
   ```

### Connection Settings

The application connects to IPFS via:
- **Host**: `127.0.0.1` (localhost)
- **Port**: `5001` (IPFS API port)

To change these settings, edit `utils/ipfs_client.py`:

```python
self.ipfs_host = '127.0.0.1'
self.ipfs_port = 5001
```

### Troubleshooting IPFS Connection

If you see "IPFS not available":

1. Make sure IPFS Desktop is running
2. Check port 5001 is not blocked by firewall
3. Run diagnostic: `python test_ipfs_connection.py`
4. Restart IPFS Desktop
5. Check IPFS Desktop logs in Settings

For detailed IPFS setup, see [IPFS_SETUP.md](IPFS_SETUP.md).

## 🎯 Starting the System

### Method 1: Startup Script (Recommended)

```bash
python start.py
```

**Advantages:**
- Checks all prerequisites
- Verifies dependencies
- Tests IPFS connection
- Provides helpful error messages

### Method 2: Direct Application Start

```bash
python app.py
```

**Run on custom port:**

Edit `app.py` last line:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

### Method 3: Testing Mode

```bash
# Run automated tests
python test_system.py
```

This will test:
- API health check
- Document upload
- JWT token generation
- Claim verification
- Security validation

## 📚 Using the System

### Web Interface

1. **Navigate** to `http://localhost:5000`
2. **Upload Document**:
   - Click "Upload Document"
   - Select document type
   - Enter User ID
   - Choose file
   - Click "Upload and Verify"

3. **Generate Claim Tokens**:
   - After successful upload
   - Select claim type
   - Enter subject ID
   - Click "Generate Token"
   - Copy the JWT token

4. **Verify Claims**:
   - Go to "Verify Claim" section
   - Paste JWT token
   - (Optional) Specify required claim
   - Click "Verify Claim"

### Complete Workflow Example

#### 1. Upload Document

**Via Web Interface:**
- Go to Upload Document section
- Select document type: "Degree Certificate"
- Enter User ID: "student123"
- Upload PDF file
- Click "Upload and Verify"

**Via API:**
```bash
curl -X POST http://localhost:5000/issuer/verify_doc \
  -H "Content-Type: application/json" \
  -d '{
    "document": "base64_encoded_document",
    "document_type": "degree_certificate",
    "user_id": "student123",
    "filename": "degree.pdf"
  }'
```

**Response:**
```json
{
  "success": true,
  "document_id": "doc_abc123...",
  "cid": "QmHash...",
  "verification_result": {...}
}
```

#### 2. Generate Claim Tokens

**Via Web Interface:**
- Click "Generate Claim Tokens" button
- Select claim type: "degree_verified"
- Enter subject ID
- Click "Generate Token"

**Via API:**
```bash
curl -X POST http://localhost:5000/issuer/generate_claims \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "doc_abc123...",
    "claims": [{
      "claim_type": "degree_verified",
      "subject_id": "student123",
      "claim_data": {
        "degree": "Computer Science",
        "university": "UniversityXYZ",
        "graduation_year": "2023"
      }
    }]
  }'
```

**Response:**
```json
{
  "success": true,
  "tokens": [{
    "claim_type": "degree_verified",
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "expires_in": "24 hours"
  }]
}
```

#### 3. Verify Claims

**Via Web Interface:**
- Go to "Verify Claim" section
- Paste JWT token
- Click "Verify Claim"

**Via API:**
```bash
curl -X POST http://localhost:5000/verifier/verify_claim \
  -H "Content-Type: application/json" \
  -d '{
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "required_claim": "degree_verified"
  }'
```

**Response:**
```json
{
  "verified": true,
  "claim": "degree_verified",
  "issuer": "UniversityXYZ",
  "subject": "student123",
  "issued_at": 1234567890,
  "expires_at": 1234654290
}
```

#### 4. Request Full Document (Optional)

```bash
curl -X POST http://localhost:5000/verifier/request_full_document \
  -H "Content-Type: application/json" \
  -d '{
    "cid": "QmHash...",
    "requester_id": "employer123",
    "reason": "Employment verification"
  }'
```

## 🔧 API Documentation

### Health Check

```bash
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "message": "Selective Disclosure API is running"
}
```

### Issuer Endpoints

#### Verify Document
```
POST /issuer/verify_doc
```

**Request Body:**
```json
{
  "document": "base64_encoded_document",
  "document_type": "degree_certificate|id_card|passport|driver_license",
  "user_id": "string",
  "filename": "string"
}
```

#### Generate Claims
```
POST /issuer/generate_claims
```

**Request Body:**
```json
{
  "document_id": "string",
  "claims": [
    {
      "claim_type": "string",
      "subject_id": "string",
      "claim_data": {}
    }
  ]
}
```

#### Request Document Access
```
POST /issuer/request_document_access
```

**Request Body:**
```json
{
  "access_token": "jwt_token",
  "requester_id": "string"
}
```

### Verifier Endpoints

#### Verify Claim
```
POST /verifier/verify_claim
```

**Request Body:**
```json
{
  "token": "jwt_token",
  "required_claim": "string (optional)"
}
```

#### Request Full Document
```
POST /verifier/request_full_document
```

**Request Body:**
```json
{
  "cid": "ipfs_content_id",
  "requester_id": "string",
  "reason": "string"
}
```

## 🏗️ Architecture

### System Workflow

```
1. User → Issuer: Upload document
2. Issuer: Verify document authenticity
3. Issuer: Encrypt with AES-256
4. Issuer: Upload to IPFS → Get CID
5. Issuer: Generate JWT tokens for claims
6. User → Verifier: Share JWT tokens
7. Verifier: Verify token validity
8. (Optional) Verifier → Issuer: Request full document access
```

### Technology Stack

- **Backend**: Python 3.8+ with Flask
- **Frontend**: HTML5, CSS3, JavaScript (ES6+), Bootstrap 5
- **Encryption**: AES-256 (Fernet)
- **Storage**: IPFS (InterPlanetary File System)
- **Tokens**: JWT (JSON Web Tokens with HMAC-SHA256)
- **Database**: JSON file storage (demo), ready for MongoDB

### Directory Structure

```
selective-disclosure/
├── app.py                    # Main Flask application
├── start.py                  # Startup script with checks
├── test_system.py            # Comprehensive test suite
├── test_ipfs_connection.py   # IPFS connection tester
├── issuer.py                 # Issuer API implementation
├── verifier.py               # Verifier API implementation
├── requirements.txt          # Python dependencies
├── env.example               # Environment configuration
├── README.md                 # This file
├── IPFS_SETUP.md            # IPFS setup guide
├── PROJECT_SUMMARY.md       # Project overview
├── utils/
│   ├── encryption.py        # AES encryption utilities
│   ├── ipfs_client.py      # IPFS integration
│   └── jwt_handler.py      # JWT token management
├── templates/
│   └── index.html          # Web interface
├── static/
│   └── js/
│       └── app.js          # Frontend JavaScript
└── keys/                   # Encryption keys (auto-created)
```

## 🧪 Testing

### Automated System Tests

Run the comprehensive test suite:

```bash
python test_system.py
```

**Test Coverage:**
- ✅ Health check validation
- ✅ Document upload and verification
- ✅ JWT token generation
- ✅ Claim verification
- ✅ Security validation (invalid token rejection)
- ✅ Document access workflow

### IPFS Connection Test

Test IPFS connectivity:

```bash
python test_ipfs_connection.py
```

**What it tests:**
- IPFS connection
- Node information
- Upload functionality
- Download functionality
- Data integrity

### Manual Testing

1. **Start the application**
2. **Test web interface** at http://localhost:5000
3. **Upload a test document**
4. **Generate claim tokens**
5. **Verify claims**
6. **Test error handling**

## 🔍 Troubleshooting

### Common Issues

#### 1. "IPFS not available"

**Solution:**
```bash
# Check if IPFS is running
python test_ipfs_connection.py

# Start IPFS Desktop or
ipfs daemon
```

#### 2. "Module not found" errors

**Solution:**
```bash
pip install -r requirements.txt
```

#### 3. Port already in use

**Solution:**
```python
# Edit app.py, change port
app.run(debug=True, host='0.0.0.0', port=8080)
```

#### 4. "Failed to connect to IPFS"

**Solution:**
- Check IPFS Desktop is running
- Verify port 5001 is accessible
- Check firewall settings
- Restart IPFS Desktop

### Getting Help

1. Check error messages in terminal
2. Run diagnostic scripts
3. Check IPFS Desktop logs
4. Review [IPFS_SETUP.md](IPFS_SETUP.md)
5. Check [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

## 🔐 Security Features

- **End-to-End Encryption**: AES-256 encryption before storage
- **Decentralized Storage**: IPFS ensures immutability
- **Cryptographic Signatures**: JWT tokens with HMAC-SHA256
- **Secure Key Management**: Encryption keys stored securely
- **Selective Disclosure**: Only share necessary information
- **Privacy Protection**: Verifiers don't see full documents

## 🚀 Deployment

### Production Considerations

1. **Use proper RSA keys** instead of HMAC
2. **Implement database** instead of file storage
3. **Add authentication** and authorization
4. **Enable HTTPS/TLS** for all communications
5. **Implement rate limiting** and monitoring
6. **Use IPFS cluster** for production
7. **Add comprehensive logging** and auditing

See [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for detailed deployment guide.

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Submit pull request

## 📧 Support

For issues and questions:
- Check [Troubleshooting](#-troubleshooting) section
- Review [IPFS_SETUP.md](IPFS_SETUP.md)
- Run diagnostic scripts
- Check project documentation

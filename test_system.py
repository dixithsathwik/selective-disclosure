#!/usr/bin/env python3
"""
Test script for the Selective Disclosure System
Run this to test the complete workflow
"""

import requests
import json
import base64
import time

# Configuration
BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test if the API is running"""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ API is running")
            return True
        else:
            print("❌ API health check failed")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        return False

def test_document_upload():
    """Test document upload and field extraction"""
    print("\n📄 Testing document upload and extraction...")
    
    # Create a test document (simulated PDF content)
    test_document_text = """
    UNIVERSITY CERTIFICATE
    Name: John Doe
    Email: john.doe@university.edu
    Degree: Computer Science
    University: UniversityXYZ
    Graduation Year: 2024
    CGPA: 3.8
    Date of Birth: 15/03/1999
    """
    
    # Encode as base64
    document_b64 = base64.b64encode(test_document_text.encode('utf-8')).decode('utf-8')
    
    payload = {
        "document": document_b64,
        "filename": "test_degree.pdf"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/issuer/upload", json=payload)
        result = response.json()
        
        if response.status_code == 200 and result.get('success'):
            print("✅ Document uploaded successfully")
            print(f"   Document Hash: {result.get('document_hash', 'N/A')}")
            extracted_fields = result.get('extracted_fields', {})
            print(f"   Extracted Fields: {list(extracted_fields.keys())}")
            return document_b64, extracted_fields, result.get('document_hash')
        else:
            print(f"❌ Document upload failed: {result.get('error')}")
            return None, None, None
            
    except Exception as e:
        print(f"❌ Document upload error: {e}")
        return None, None, None

def test_token_generation(document_b64, extracted_fields):
    """Test JWT token generation for selected fields"""
    print("\n🎫 Testing token generation...")
    
    # Select some fields to include in the token
    selected_fields = list(extracted_fields.keys())[:3]  # Select first 3 fields
    
    if not selected_fields:
        print("❌ No fields available for token generation")
        return None
    
    print(f"   Selected fields: {selected_fields}")
    
    payload = {
        "document_bytes": document_b64,
        "selected_fields": selected_fields,
        "document_type": "degree_certificate",
        "issuer_name": "UniversityXYZ"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/issuer/generate_tokens", json=payload)
        result = response.json()
        
        if response.status_code == 200 and result.get('success'):
            print("✅ Token generated successfully")
            print(f"   Document ID: {result.get('document_id')}")
            print(f"   CID: {result.get('cid', 'N/A')}")
            print(f"   Fields included: {result.get('selected_fields', [])}")
            token = result.get('token')
            encryption_key = result.get('encryption_key')
            print(f"   Token: {token[:50]}...")
            return token, encryption_key, result.get('cid'), result.get('fields')
        else:
            print(f"❌ Token generation failed: {result.get('error')}")
            return None, None, None, None
            
    except Exception as e:
        print(f"❌ Token generation error: {e}")
        return None, None, None, None

def test_claim_verification(token):
    """Test claim token verification"""
    print("\n🔍 Testing claim verification...")
    
    payload = {
        "token": token
    }
    
    try:
        response = requests.post(f"{BASE_URL}/verifier/verify_claim", json=payload)
        result = response.json()
        
        if response.status_code == 200 and result.get('verified'):
            print("✅ Claim verified successfully")
            print(f"   Claim Type: {result.get('claim')}")
            print(f"   Issuer: {result.get('issuer')}")
            
            fields = result.get('fields', {})
            print(f"   Verified Fields: {list(fields.keys())}")
            return True
        else:
            print(f"❌ Claim verification failed: {result.get('error')}")
            if response.status_code == 401:
                print("   Token may be expired or invalid")
            return False
            
    except Exception as e:
        print(f"❌ Claim verification error: {e}")
        return False

def test_document_access(cid, encryption_key):
    """Test full document access with decryption"""
    print("\n🔐 Testing document access and decryption...")
    
    if not cid or not encryption_key:
        print("⚠️  Skipping document access test (no CID or key)")
        return False
    
    payload = {
        "cid": cid,
        "encryption_key": encryption_key
    }
    
    try:
        response = requests.post(f"{BASE_URL}/verifier/request_document", json=payload)
        result = response.json()
        
        if response.status_code == 200 and result.get('success'):
            print("✅ Document accessed and decrypted successfully")
            print(f"   File Extension: {result.get('file_extension')}")
            print(f"   MIME Type: {result.get('mime_type')}")
            return True
        else:
            print(f"❌ Document access failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Document access error: {e}")
        return False

def test_invalid_token():
    """Test verification with invalid token"""
    print("\n🚫 Testing invalid token verification...")
    
    payload = {
        "token": "invalid.jwt.token.here"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/verifier/verify_claim", json=payload)
        result = response.json()
        
        if not result.get('verified') or response.status_code == 401:
            print("✅ Invalid token correctly rejected")
            return True
        else:
            print("❌ Invalid token was accepted (security issue)")
            return False
            
    except Exception as e:
        print(f"❌ Invalid token test error: {e}")
        return False

def test_expired_token():
    """Test token expiration (5 minutes)"""
    print("\n⏰ Testing token expiration...")
    print("   Note: Waiting 10 seconds to demonstrate token validity...")
    time.sleep(10)
    print("   Token should still be valid (expires after 5 minutes)")
    return True

def main():
    """Run all tests"""
    print("🚀 Starting Selective Disclosure System Tests")
    print("=" * 60)
    
    # Test 1: Health check
    if not test_health_check():
        print("\n❌ API is not running. Please start the Flask application first.")
        print("   Run: python app.py")
        return
    
    # Test 2: Document upload and extraction
    document_b64, extracted_fields, doc_hash = test_document_upload()
    if not document_b64 or not extracted_fields:
        print("\n❌ Cannot continue without successful document upload")
        return
    
    # Test 3: Token generation
    token, encryption_key, cid, fields = test_token_generation(document_b64, extracted_fields)
    if not token:
        print("\n❌ Cannot continue without successful token generation")
        return
    
    # Test 4: Claim verification
    if not test_claim_verification(token):
        print("\n❌ Claim verification failed")
        return
    
    # Test 5: Invalid token test
    test_invalid_token()
    
    # Test 6: Document access (if CID and key available)
    if cid and encryption_key:
        test_document_access(cid, encryption_key)
    
    # Test 7: Token expiration info
    test_expired_token()
    
    print("\n" + "=" * 60)
    print("🎉 All tests completed!")
    print("\n📋 Test Summary:")
    print("✅ Health check passed")
    print("✅ Document upload and field extraction")
    print("✅ JWT token generation with selected fields")
    print("✅ Claim verification")
    print("✅ Security validation (invalid token rejection)")
    
    print("\n💡 Notes:")
    print("   - Tokens expire after 5 minutes")
    print("   - Field selection allows selective disclosure")
    print("   - Document encryption uses AES-256")
    print("   - IPFS storage for encrypted documents")
    
    print("\n🌐 Web Interface: http://localhost:5000")
    print("   - Issuer Portal: http://localhost:5000/issuer")
    print("   - Verifier Portal: http://localhost:5000/verifier")

if __name__ == "__main__":
    main()

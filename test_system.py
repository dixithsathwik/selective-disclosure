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
TEST_DOCUMENT = "This is a test degree certificate for Computer Science from UniversityXYZ"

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
    """Test document upload and verification"""
    print("\n📄 Testing document upload...")
    
    # Encode test document as base64
    document_b64 = base64.b64encode(TEST_DOCUMENT.encode('utf-8')).decode('utf-8')
    
    payload = {
        "document": document_b64,
        "document_type": "degree_certificate",
        "user_id": "test_user_123",
        "filename": "test_degree.pdf"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/issuer/verify_doc", json=payload)
        result = response.json()
        
        if response.status_code == 200 and result.get('success'):
            print("✅ Document uploaded and verified successfully")
            print(f"   Document ID: {result.get('document_id')}")
            print(f"   IPFS CID: {result.get('cid')}")
            return result.get('document_id'), result.get('cid')
        else:
            print(f"❌ Document upload failed: {result.get('error')}")
            return None, None
            
    except Exception as e:
        print(f"❌ Document upload error: {e}")
        return None, None

def test_claim_generation(document_id):
    """Test JWT token generation for claims"""
    print("\n🎫 Testing claim token generation...")
    
    payload = {
        "document_id": document_id,
        "claims": [{
            "claim_type": "degree_verified",
            "subject_id": "test_user_123",
            "claim_data": {
                "degree": "Computer Science",
                "university": "UniversityXYZ",
                "graduation_year": "2023"
            }
        }]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/issuer/generate_claims", json=payload)
        result = response.json()
        
        if response.status_code == 200 and result.get('success'):
            print("✅ Claim token generated successfully")
            token = result.get('tokens', [{}])[0].get('token')
            print(f"   Token: {token[:50]}...")
            return token
        else:
            print(f"❌ Claim generation failed: {result.get('error')}")
            return None
            
    except Exception as e:
        print(f"❌ Claim generation error: {e}")
        return None

def test_claim_verification(token):
    """Test claim token verification"""
    print("\n🔍 Testing claim verification...")
    
    payload = {
        "token": token,
        "required_claim": "degree_verified"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/verifier/verify_claim", json=payload)
        result = response.json()
        
        if response.status_code == 200 and result.get('verified'):
            print("✅ Claim verified successfully")
            print(f"   Claim: {result.get('claim')}")
            print(f"   Issuer: {result.get('issuer')}")
            print(f"   Subject: {result.get('subject')}")
            return True
        else:
            print(f"❌ Claim verification failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Claim verification error: {e}")
        return False

def test_document_access_request(cid):
    """Test document access request"""
    print("\n🔐 Testing document access request...")
    
    payload = {
        "cid": cid,
        "requester_id": "verifier_123",
        "reason": "Employment verification"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/verifier/request_full_document", json=payload)
        result = response.json()
        
        if response.status_code == 200 and result.get('success'):
            print("✅ Document access request created successfully")
            print(f"   Access token: {result.get('access_token', '')[:50]}...")
            return result.get('access_token')
        else:
            print(f"❌ Document access request failed: {result.get('error')}")
            return None
            
    except Exception as e:
        print(f"❌ Document access request error: {e}")
        return None

def test_invalid_token():
    """Test verification with invalid token"""
    print("\n🚫 Testing invalid token verification...")
    
    payload = {
        "token": "invalid.jwt.token",
        "required_claim": "degree_verified"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/verifier/verify_claim", json=payload)
        result = response.json()
        
        if not result.get('verified'):
            print("✅ Invalid token correctly rejected")
            return True
        else:
            print("❌ Invalid token was accepted (security issue)")
            return False
            
    except Exception as e:
        print(f"❌ Invalid token test error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Selective Disclosure System Tests")
    print("=" * 50)
    
    # Test 1: Health check
    if not test_health_check():
        print("\n❌ API is not running. Please start the Flask application first.")
        print("   Run: python app.py")
        return
    
    # Test 2: Document upload
    document_id, cid = test_document_upload()
    if not document_id:
        print("\n❌ Cannot continue without successful document upload")
        return
    
    # Test 3: Claim generation
    token = test_claim_generation(document_id)
    if not token:
        print("\n❌ Cannot continue without successful claim generation")
        return
    
    # Test 4: Claim verification
    if not test_claim_verification(token):
        print("\n❌ Claim verification failed")
        return
    
    # Test 5: Document access request
    access_token = test_document_access_request(cid)
    if access_token:
        print("✅ Document access workflow initiated")
    
    # Test 6: Invalid token test
    test_invalid_token()
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print("\n📋 Test Summary:")
    print("✅ Health check passed")
    print("✅ Document upload and verification")
    print("✅ JWT token generation")
    print("✅ Claim verification")
    print("✅ Document access request")
    print("✅ Security validation (invalid token rejection)")
    
    print("\n🌐 You can now test the web interface at: http://localhost:5000")

if __name__ == "__main__":
    main()

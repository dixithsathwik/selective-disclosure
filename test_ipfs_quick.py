import requests

try:
    print("Testing IPFS on port 5002...")
    response = requests.post('http://127.0.0.1:5002/api/v0/id', timeout=5)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        print("✅ IPFS is running on port 5002!")
        import json
        data = json.loads(response.text)
        print(f"Node ID: {data.get('ID', 'N/A')[:20]}...")
    else:
        print(f"❌ IPFS returned status code: {response.status_code}")
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to IPFS on port 5002")
    print("   Make sure IPFS is running and listening on port 5002")
except Exception as e:
    print(f"❌ Error: {e}")

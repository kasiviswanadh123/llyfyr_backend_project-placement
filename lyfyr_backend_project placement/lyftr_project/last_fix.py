import requests
import hmac
import hashlib
import json

SECRET = "mysecret123"
API_URL = "http://localhost:8000"

print("🔧 TESTING DIFFERENT JSON FORMATS")

# Test message
message = {
    "message_id": "test_fix_1",
    "from": "+919876543210",
    "to": "+14155550100", 
    "ts": "2025-01-15T10:00:00Z",
    "text": "Test for fixing"
}

# Try 3 different JSON formats
formats = [
    ("Default", json.dumps(message)),
    ("Compact", json.dumps(message, separators=(',', ':'))),
    ("Sorted keys", json.dumps(message, sort_keys=True)),
    ("Indented", json.dumps(message, indent=2))
]

for name, body in formats:
    print(f"\n📝 Testing {name} format:")
    print(f"   Body: {body[:50]}...")
    
    # Compute signature
    signature = hmac.new(
        SECRET.encode('utf-8'),
        body.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    print(f"   Signature: {signature[:20]}...")
    
    # Send request
    headers = {
        "Content-Type": "application/json",
        "X-Signature": signature
    }
    
    response = requests.post(f"{API_URL}/webhook", data=body, headers=headers)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.text}")
    
    if response.status_code == 200:
        print(f"   ✅ SUCCESS! Use '{name}' format")
        break
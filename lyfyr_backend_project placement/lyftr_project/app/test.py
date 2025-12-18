import requests
import hmac
import hashlib
import json

# Your secret (must match docker-compose.yml)
SECRET = "mysecret123"

# Test message
data = {
    "message_id": "m1",
    "from": "+919876543210",
    "to": "+14155550100",
    "ts": "2025-01-15T10:00:00Z",
    "text": "Hello"
}

# Compute signature
body = json.dumps(data, separators=(',', ':'))
signature = hmac.new(SECRET.encode(), body.encode(), hashlib.sha256).hexdigest()

# Send request
headers = {
    "Content-Type": "application/json",
    "X-Signature": signature
}

response = requests.post("http://localhost:8000/webhook", json=data, headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
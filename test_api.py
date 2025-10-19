#!/usr/bin/env python
import requests
import json
import time

def test_api():
    base_url = "http://localhost:8000"
    
    print("=== Testing API ===")
    
    # Test 1: Normal transaction
    print("\n1. Testing normal transaction...")
    response = requests.post(f"{base_url}/api/transactions", json={
        "amount": 50000,
        "from_account": "ACC1234567890",
        "to_account": "ACC0987654321",
        "transaction_type": "transfer",
        "timestamp": "2024-10-01T12:00:00Z"
    })
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 2: High amount transaction (should trigger fraud)
    print("\n2. Testing high amount transaction...")
    response = requests.post(f"{base_url}/api/transactions", json={
        "amount": 150000,
        "from_account": "ACC1234567890",
        "to_account": "ACC0987654321",
        "transaction_type": "transfer",
        "timestamp": "2024-10-01T12:00:00Z"
    })
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 3: Night transaction (should trigger composite rule)
    print("\n3. Testing night transaction...")
    response = requests.post(f"{base_url}/api/transactions", json={
        "amount": 75000,
        "from_account": "ACC1234567890",
        "to_account": "ACC0987654321",
        "transaction_type": "transfer",
        "timestamp": "2024-10-01T02:00:00Z"  # 2 AM
    })
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 4: Check metrics
    print("\n4. Checking metrics...")
    response = requests.get(f"{base_url}/metrics")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("Metrics available")
    else:
        print("Metrics not available")
    
    print("\n=== Test completed ===")
    print("Check admin panel at http://localhost:8000/admin")
    print("Check Prometheus at http://localhost:9090")
    print("Check Grafana at http://localhost:3000")

if __name__ == "__main__":
    test_api()

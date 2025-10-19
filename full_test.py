#!/usr/bin/env python
import os
import sys
import django
import requests
import time

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction, Rule, RuleExecutionLog

def test_system():
    print("=== Full System Test ===")
    
    # 1. Check database
    print("\n1. Checking database...")
    print(f"Transactions: {Transaction.objects.count()}")
    print(f"Rules: {Rule.objects.count()}")
    print(f"Rule Execution Logs: {RuleExecutionLog.objects.count()}")
    
    # 2. Test API
    print("\n2. Testing API...")
    base_url = "http://localhost:8000"
    
    # Test normal transaction
    print("Sending normal transaction...")
    response = requests.post(f"{base_url}/api/transactions", json={
        "amount": 50000,
        "from_account": "ACC1234567890",
        "to_account": "ACC0987654321",
        "transaction_type": "transfer",
        "timestamp": "2024-10-01T12:00:00Z"
    })
    print(f"Status: {response.status_code}")
    
    # Test high amount transaction
    print("Sending high amount transaction...")
    response = requests.post(f"{base_url}/api/transactions", json={
        "amount": 150000,
        "from_account": "ACC1234567890",
        "to_account": "ACC0987654321",
        "transaction_type": "transfer",
        "timestamp": "2024-10-01T12:00:00Z"
    })
    print(f"Status: {response.status_code}")
    
    # Wait for processing
    print("\n3. Waiting for processing...")
    time.sleep(5)
    
    # 4. Check results
    print("\n4. Checking results...")
    print(f"Total transactions: {Transaction.objects.count()}")
    print(f"Fraud transactions: {Transaction.objects.filter(is_fraud=True).count()}")
    print(f"Processed transactions: {Transaction.objects.filter(status='processed').count()}")
    
    # Show recent transactions
    print("\n5. Recent transactions:")
    for tx in Transaction.objects.all().order_by('-created_at')[:5]:
        print(f"  ID: {tx.id}, Amount: {tx.amount}, Status: {tx.status}, Fraud: {tx.is_fraud}")
    
    # Show rule execution logs
    print("\n6. Rule execution logs:")
    for log in RuleExecutionLog.objects.all().order_by('-executed_at')[:5]:
        print(f"  Rule: {log.rule.name}, Triggered: {log.triggered}, Transaction: {log.transaction.id}")
    
    # 5. Test metrics
    print("\n7. Testing metrics...")
    try:
        response = requests.get(f"{base_url}/metrics")
        if response.status_code == 200:
            print("Metrics endpoint working!")
        else:
            print("Metrics endpoint not working")
    except:
        print("Cannot access metrics endpoint")
    
    print("\n=== Test Complete ===")
    print("Check admin panel: http://localhost:8000/admin")
    print("Check Prometheus: http://localhost:9090")
    print("Check Grafana: http://localhost:3000")

if __name__ == "__main__":
    test_system()

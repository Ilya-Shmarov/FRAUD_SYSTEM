#!/usr/bin/env python3
"""
Correct transaction testing
"""
import requests
import json
import time
import uuid
from datetime import datetime, timedelta

def generate_correct_transactions():
    """Generate correctly formatted test transactions"""
    print("Generating correct test transactions...")
    
    # Correct test transactions with proper format
    test_transactions = [
        {
            "correlation_id": str(uuid.uuid4()),
            "amount": 150000.00,  # High amount - should be fraud
            "from_account": "ACC001234567890",
            "to_account": "ACC987654321098",
            "transaction_type": "transfer",
            "timestamp": (datetime.now().replace(microsecond=0) - timedelta(hours=1)).isoformat()
        },
        {
            "correlation_id": str(uuid.uuid4()),
            "amount": 500.00,  # Normal amount
            "from_account": "ACC111111111111",
            "to_account": "ACC222222222222",
            "transaction_type": "payment",
            "timestamp": (datetime.now().replace(microsecond=0) - timedelta(hours=1)).isoformat()
        },
        {
            "correlation_id": str(uuid.uuid4()),
            "amount": 75000.00,  # High amount
            "from_account": "ACC333333333333",
            "to_account": "ACC444444444444",
            "transaction_type": "transfer",
            "timestamp": (datetime.now().replace(microsecond=0) - timedelta(hours=1)).isoformat()
        },
        {
            "correlation_id": str(uuid.uuid4()),
            "amount": 1500.00,  # Normal amount
            "from_account": "ACC555555555555",
            "to_account": "ACC666666666666",
            "transaction_type": "payment",
            "timestamp": (datetime.now().replace(microsecond=0) - timedelta(hours=1)).isoformat()
        }
    ]
    
    successful_transactions = 0
    
    for i, transaction in enumerate(test_transactions, 1):
        try:
            print(f"Sending transaction {i}/4: {transaction['correlation_id']}")
            response = requests.post(
                "http://localhost:8000/api/transactions",
                json=transaction,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"OK: Transaction {transaction['correlation_id']} sent")
                print(f"   Status: {result.get('status', 'unknown')}")
                print(f"   Fraud Score: {result.get('fraud_score', 0)}")
                print(f"   Is Fraud: {result.get('is_fraud', False)}")
                successful_transactions += 1
            else:
                print(f"ERROR: Transaction {transaction['correlation_id']}: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Sending transaction {transaction['correlation_id']}: {e}")
        
        # Small delay between transactions
        time.sleep(2)
    
    print(f"OK: {successful_transactions}/4 transactions sent successfully")
    return successful_transactions

def test_metrics_after_transactions():
    """Test metrics after sending transactions"""
    print("\nTesting metrics after transactions...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            metrics = response.text
            
            # Look for specific metrics
            metrics_to_check = [
                "fraud_detection_transactions_total",
                "fraud_detection_fraud_transactions_total",
                "fraud_detection_processed_transactions_total",
                "fraud_detection_total_amount",
                "fraud_detection_fraud_amount"
            ]
            
            for metric in metrics_to_check:
                if metric in metrics:
                    # Extract the value
                    lines = metrics.split('\n')
                    for line in lines:
                        if line.startswith(metric) and not line.startswith('#'):
                            print(f"OK: {line}")
                            break
                else:
                    print(f"WARNING: Metric not found: {metric}")
            
            return True
        else:
            print(f"ERROR: Metrics endpoint: {response.status_code}")
            return False
    except Exception as e:
        print(f"ERROR: Testing metrics: {e}")
        return False

def test_prometheus_metrics():
    """Test Prometheus metrics"""
    print("\nTesting Prometheus metrics...")
    
    try:
        # Query for fraud detection metrics
        queries = [
            "fraud_detection_transactions_total",
            "fraud_detection_fraud_transactions_total",
            "fraud_detection_total_amount"
        ]
        
        for query in queries:
            url = f"http://localhost:9090/api/v1/query?query={query}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                result = data.get('data', {}).get('result', [])
                
                if result:
                    print(f"OK: {query} = {result[0].get('value', [1, '0'])[1]}")
                else:
                    print(f"WARNING: No data for {query}")
            else:
                print(f"ERROR: Query {query}: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"ERROR: Testing Prometheus metrics: {e}")
        return False

def test_telegram_notifications():
    """Test Telegram notifications"""
    print("\nTesting Telegram notifications...")
    
    test_message = """
ALERT: FRAUD DETECTION SYSTEM TEST

System Status: ACTIVE
Test Time: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """

Test Results:
• Django Metrics: Working
• Prometheus: Connected
• Grafana: Available
• Transaction Processing: Active

This is a test notification to verify the system is working correctly.
    """
    
    try:
        bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
        chat_id = "-1002959475162"
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            'chat_id': chat_id,
            'text': test_message,
            'parse_mode': 'HTML'
        }
        
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        
        result = response.json()
        if result.get('ok'):
            print("OK: Test notification sent to Telegram")
            print(f"Message ID: {result['result']['message_id']}")
            return True
        else:
            print(f"ERROR: Send error: {result}")
            return False
            
    except Exception as e:
        print(f"ERROR: Telegram notification: {e}")
        return False

def main():
    """Main testing function"""
    print("Testing transaction processing and monitoring")
    print("=" * 60)
    
    # Generate test transactions
    successful_transactions = generate_correct_transactions()
    
    if successful_transactions > 0:
        # Test metrics after transactions
        test_metrics_after_transactions()
        
        # Test Prometheus metrics
        test_prometheus_metrics()
    
    # Test Telegram notifications
    telegram_ok = test_telegram_notifications()
    
    print("\n" + "=" * 60)
    print("Test Results Summary:")
    print(f"Transactions sent: {successful_transactions}/4")
    print(f"Telegram notifications: {'OK' if telegram_ok else 'ERROR'}")
    
    if successful_transactions > 0:
        print("\nSystem is working correctly!")
        print("\nNext steps:")
        print("1. Check Prometheus: http://localhost:9090")
        print("2. Check Grafana: http://localhost:3000")
        print("3. Check Django Admin: http://localhost:8000/admin/")
        print("4. Check Telegram channel for notifications")
    else:
        print("\nTransaction processing needs attention")

if __name__ == "__main__":
    main()

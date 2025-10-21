#!/usr/bin/env python3
"""
Simple system testing
"""
import requests
import json
import time
import random
from datetime import datetime

def test_django_metrics():
    """Test Django metrics"""
    print("Testing Django metrics...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            print("OK: Django metrics working")
            
            metrics = response.text
            key_metrics = [
                "fraud_detection_transactions_total",
                "fraud_detection_fraud_transactions_total",
                "http_requests_total"
            ]
            
            for metric in key_metrics:
                if metric in metrics:
                    print(f"OK: Found metric: {metric}")
                else:
                    print(f"WARNING: Metric not found: {metric}")
            
            return True
        else:
            print(f"ERROR: Django metrics: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"ERROR: Django metrics: {e}")
        return False

def test_prometheus():
    """Test Prometheus"""
    print("\nTesting Prometheus...")
    
    try:
        # Check targets
        response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
        if response.status_code == 200:
            data = response.json()
            targets = data.get('data', {}).get('activeTargets', [])
            
            django_target = None
            for target in targets:
                job = target.get('labels', {}).get('job', '')
                if job == 'django':
                    django_target = target
                    break
            
            if django_target:
                health = django_target.get('health', 'unknown')
                if health == 'up':
                    print("OK: Django target in Prometheus: UP")
                else:
                    print(f"ERROR: Django target in Prometheus: {health}")
                    return False
            else:
                print("ERROR: Django target not found in Prometheus")
                return False
                
            # Check metrics
            metrics_response = requests.get("http://localhost:9090/api/v1/query?query=fraud_detection_transactions_total", timeout=10)
            if metrics_response.status_code == 200:
                metrics_data = metrics_response.json()
                if metrics_data.get('data', {}).get('result'):
                    print("OK: fraud_detection metrics found in Prometheus")
                else:
                    print("WARNING: fraud_detection metrics not found in Prometheus")
            
            return True
        else:
            print(f"ERROR: Prometheus API: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"ERROR: Prometheus: {e}")
        return False

def test_grafana():
    """Test Grafana"""
    print("\nTesting Grafana...")
    
    try:
        # Check availability
        response = requests.get("http://localhost:3000/api/health", timeout=10)
        if response.status_code == 200:
            print("OK: Grafana available")
            
            # Check dashboards
            dashboards_url = "http://localhost:3000/api/search?type=dash-db"
            headers = {
                'Authorization': 'Basic YWRtaW46YWRtaW4='
            }
            
            response = requests.get(dashboards_url, headers=headers, timeout=10)
            if response.status_code == 200:
                dashboards = response.json()
                print(f"Found dashboards: {len(dashboards)}")
                
                fraud_dashboard = None
                for dashboard in dashboards:
                    title = dashboard.get('title', '')
                    print(f"  Dashboard: {title}")
                    if 'fraud' in title.lower() or 'detection' in title.lower():
                        fraud_dashboard = dashboard
                
                if fraud_dashboard:
                    print("OK: Fraud Detection dashboard found")
                else:
                    print("WARNING: Fraud Detection dashboard not found")
            
            return True
        else:
            print(f"ERROR: Grafana not available: {response.status_code}")
            return False
    except Exception as e:
        print(f"ERROR: Grafana: {e}")
        return False

def generate_test_transactions():
    """Generate test transactions"""
    print("\nGenerating test transactions...")
    
    # Test transactions
    test_transactions = [
        {
            "correlation_id": "test-fraud-001",
            "amount": 150000.00,  # High amount - should be fraud
            "from_account": "suspicious_user",
            "to_account": "merchant_001",
            "transaction_type": "transfer"
        },
        {
            "correlation_id": "test-normal-001", 
            "amount": 500.00,  # Normal amount
            "from_account": "user_001",
            "to_account": "merchant_002",
            "transaction_type": "payment"
        },
        {
            "correlation_id": "test-fraud-002",
            "amount": 75000.00,  # High amount at night
            "from_account": "fraud_user",
            "to_account": "merchant_003",
            "transaction_type": "transfer"
        },
        {
            "correlation_id": "test-normal-002",
            "amount": 1500.00,  # Normal amount
            "from_account": "user_002", 
            "to_account": "merchant_001",
            "transaction_type": "payment"
        }
    ]
    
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
                print(f"OK: Transaction {transaction['correlation_id']} sent")
            else:
                print(f"ERROR: Transaction {transaction['correlation_id']}: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: Sending transaction {transaction['correlation_id']}: {e}")
        
        # Small delay between transactions
        time.sleep(1)
    
    print("OK: Test transaction generation completed")

def test_telegram_notifications():
    """Test Telegram notifications"""
    print("\nTesting Telegram notifications...")
    
    # Simple test message
    test_message = """
ALERT: FRAUD DETECTION SYSTEM TEST

Transaction: test-fraud-001
Amount: 150000.00 
From: suspicious_user
To: merchant_001
Time: 2024-01-01 12:00:00

Triggered rules:
• High amount transaction
• Suspicious accounts

System notifications working correctly!
    """
    
    try:
        # Send test message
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
        else:
            print(f"ERROR: Send error: {result}")
            
    except Exception as e:
        print(f"ERROR: Telegram notification: {e}")

def main():
    """Main testing function"""
    print("Testing monitoring system")
    print("=" * 60)
    
    # Test components
    django_ok = test_django_metrics()
    prometheus_ok = test_prometheus()
    grafana_ok = test_grafana()
    
    if django_ok:
        # Generate test transactions
        generate_test_transactions()
        
        # Test Telegram
        test_telegram_notifications()
    
    print("\n" + "=" * 60)
    print("Test results:")
    print(f"Django Metrics: {'OK' if django_ok else 'ERROR'}")
    print(f"Prometheus: {'OK' if prometheus_ok else 'ERROR'}")
    print(f"Grafana: {'OK' if grafana_ok else 'ERROR'}")
    
    all_ok = django_ok and prometheus_ok and grafana_ok
    
    if all_ok:
        print("\nAll components working correctly!")
        print("\nAvailable interfaces:")
        print("• Django Admin: http://localhost:8000/admin/ (admin/admin123)")
        print("• Django Metrics: http://localhost:8000/metrics")
        print("• Prometheus: http://localhost:9090")
        print("• Grafana: http://localhost:3000 (admin/admin)")
        print("\nCheck:")
        print("• Prometheus should have fraud_detection_* metrics")
        print("• Grafana should have 'Fraud Detection System' dashboard")
        print("• Telegram channel should receive test message")
    else:
        print("\nSome components need attention")

if __name__ == "__main__":
    main()


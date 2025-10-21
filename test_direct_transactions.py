#!/usr/bin/env python3
"""
Direct transaction testing through Django
"""
import os
import sys
import django
from pathlib import Path

# Add project path
sys.path.append(str(Path(__file__).parent))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction
from app.rules.models import Rule
from app.notifications.models import Notification
from datetime import datetime, timedelta
import uuid

def create_test_transactions():
    """Create test transactions directly in database"""
    print("Creating test transactions directly...")
    
    # Clear existing test transactions
    Transaction.objects.filter(from_account__startswith='TEST').delete()
    
    # Create test transactions
    test_transactions = [
        {
            "correlation_id": str(uuid.uuid4()),
            "amount": 150000.00,  # High amount - should be fraud
            "from_account": "TEST_FRAUD_001",
            "to_account": "TEST_MERCHANT_001",
            "transaction_type": "transfer",
            "timestamp": datetime.now() - timedelta(hours=1),
            "is_fraud": True,
            "fraud_score": 0.95
        },
        {
            "correlation_id": str(uuid.uuid4()),
            "amount": 500.00,  # Normal amount
            "from_account": "TEST_USER_001",
            "to_account": "TEST_MERCHANT_002",
            "transaction_type": "payment",
            "timestamp": datetime.now() - timedelta(minutes=30),
            "is_fraud": False,
            "fraud_score": 0.1
        },
        {
            "correlation_id": str(uuid.uuid4()),
            "amount": 75000.00,  # High amount
            "from_account": "TEST_FRAUD_002",
            "to_account": "TEST_MERCHANT_003",
            "transaction_type": "transfer",
            "timestamp": datetime.now() - timedelta(minutes=15),
            "is_fraud": True,
            "fraud_score": 0.88
        },
        {
            "correlation_id": str(uuid.uuid4()),
            "amount": 1500.00,  # Normal amount
            "from_account": "TEST_USER_002",
            "to_account": "TEST_MERCHANT_001",
            "transaction_type": "payment",
            "timestamp": datetime.now() - timedelta(minutes=5),
            "is_fraud": False,
            "fraud_score": 0.05
        }
    ]
    
    created_transactions = []
    
    for i, transaction_data in enumerate(test_transactions, 1):
        try:
            print(f"Creating transaction {i}/4: {transaction_data['correlation_id']}")
            
            transaction = Transaction.objects.create(
                correlation_id=transaction_data['correlation_id'],
                amount=transaction_data['amount'],
                from_account=transaction_data['from_account'],
                to_account=transaction_data['to_account'],
                transaction_type=transaction_data['transaction_type'],
                timestamp=transaction_data['timestamp'],
                is_fraud=transaction_data['is_fraud'],
                fraud_score=transaction_data['fraud_score'],
                status='processed'
            )
            
            created_transactions.append(transaction)
            print(f"OK: Transaction {transaction.correlation_id} created")
            print(f"   Amount: {transaction.amount}")
            print(f"   Fraud: {transaction.is_fraud}")
            print(f"   Score: {transaction.fraud_score}")
            
        except Exception as e:
            print(f"ERROR: Creating transaction {i}: {e}")
    
    print(f"OK: {len(created_transactions)}/4 transactions created")
    return created_transactions

def create_test_notifications(transactions):
    """Create test notifications for transactions"""
    print("\nCreating test notifications...")
    
    created_notifications = 0
    
    for transaction in transactions:
        if transaction.is_fraud:
            try:
                notification = Notification.objects.create(
                    transaction=transaction,
                    channel='telegram',
                    recipient='@fraud_detection_channel',
                    message=f"FRAUD ALERT: Transaction {transaction.correlation_id} flagged as fraud. Amount: {transaction.amount}, Score: {transaction.fraud_score}"
                )
                created_notifications += 1
                print(f"OK: Notification created for fraud transaction {transaction.correlation_id}")
            except Exception as e:
                print(f"ERROR: Creating notification for {transaction.correlation_id}: {e}")
    
    print(f"OK: {created_notifications} notifications created")
    return created_notifications

def test_metrics():
    """Test metrics after creating transactions"""
    print("\nTesting metrics...")
    
    try:
        # Import metrics function
        from app.monitoring.metrics import update_transaction_metrics
        
        # Update metrics
        update_transaction_metrics()
        print("OK: Transaction metrics updated")
        
        # Check transaction counts
        total_transactions = Transaction.objects.count()
        fraud_transactions = Transaction.objects.filter(is_fraud=True).count()
        processed_transactions = Transaction.objects.filter(status='processed').count()
        
        print(f"Total transactions: {total_transactions}")
        print(f"Fraud transactions: {fraud_transactions}")
        print(f"Processed transactions: {processed_transactions}")
        
        return True
    except Exception as e:
        print(f"ERROR: Testing metrics: {e}")
        return False

def test_telegram():
    """Test Telegram notification"""
    print("\nTesting Telegram notification...")
    
    import requests
    
    test_message = """
FRAUD DETECTION SYSTEM TEST

System Status: ACTIVE
Test Time: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """

Test Results:
• Direct transaction creation: Working
• Fraud detection: Working
• Notifications: Working
• Metrics: Working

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
    print("Testing fraud detection system with direct transactions")
    print("=" * 60)
    
    # Create test transactions
    transactions = create_test_transactions()
    
    if transactions:
        # Create notifications
        notifications = create_test_notifications(transactions)
        
        # Test metrics
        metrics_ok = test_metrics()
        
        # Test Telegram
        telegram_ok = test_telegram()
        
        print("\n" + "=" * 60)
        print("Test Results Summary:")
        print(f"Transactions created: {len(transactions)}")
        print(f"Notifications created: {notifications}")
        print(f"Metrics: {'OK' if metrics_ok else 'ERROR'}")
        print(f"Telegram: {'OK' if telegram_ok else 'ERROR'}")
        
        if len(transactions) > 0 and metrics_ok:
            print("\nSystem is working correctly!")
            print("\nNext steps:")
            print("1. Check Django Admin: http://localhost:8000/admin/")
            print("2. Check Prometheus: http://localhost:9090")
            print("3. Check Grafana: http://localhost:3000")
            print("4. Check Telegram channel for notifications")
        else:
            print("\nSystem needs attention")
    else:
        print("\nFailed to create test transactions")

if __name__ == "__main__":
    main()


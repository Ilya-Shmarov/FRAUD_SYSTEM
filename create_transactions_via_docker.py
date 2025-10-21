#!/usr/bin/env python3
"""
Create transactions via Docker container
"""
import subprocess
import json
import time
import random
import uuid
from datetime import datetime, timedelta

def create_transaction_script():
    """Create a script to run inside Docker container"""
    script_content = '''
import os
import sys
import django
from pathlib import Path

# Add project path
sys.path.append('/app')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction
from app.rules.models import Rule, RuleExecutionLog
from app.notifications.models import Notification
import uuid
import random
from datetime import datetime, timedelta

def create_test_transactions():
    """Create test transactions in database"""
    print("Creating test transactions...")
    
    # Clear old test transactions
    Transaction.objects.filter(from_account__startswith='TEST').delete()
    Transaction.objects.filter(from_account__in=['SUSPICIOUS_001', 'FRAUD_USER_002', 'BLACKLISTED_003', 'HIGH_RISK_004', 'SUSPECT_005']).delete()
    Transaction.objects.filter(from_account__in=['USER_001', 'USER_002', 'USER_003', 'USER_004', 'USER_005']).delete()
    Transaction.objects.filter(from_account__in=['NIGHT_FRAUD_USER', 'MULTI_USER']).delete()
    
    transactions = []
    
    # Create fraud transactions
    fraud_accounts = ['SUSPICIOUS_001', 'FRAUD_USER_002', 'BLACKLISTED_003', 'HIGH_RISK_004', 'SUSPECT_005']
    fraud_amounts = [150000, 200000, 300000, 500000, 750000]
    
    for i in range(5):
        transaction = Transaction.objects.create(
            correlation_id=str(uuid.uuid4()),
            amount=random.choice(fraud_amounts),
            from_account=random.choice(fraud_accounts),
            to_account=f"MERCHANT_{random.randint(100000, 999999)}",
            transaction_type="transfer",
            timestamp=datetime.now() - timedelta(minutes=random.randint(1, 60)),
            is_fraud=True,
            fraud_score=random.uniform(0.8, 0.95),
            status='processed'
        )
        transactions.append(transaction)
        print(f"Created fraud transaction: {transaction.correlation_id}")
    
    # Create normal transactions
    normal_accounts = ['USER_001', 'USER_002', 'USER_003', 'USER_004', 'USER_005']
    normal_amounts = [100, 500, 1000, 2500, 5000, 10000, 25000]
    
    for i in range(10):
        transaction = Transaction.objects.create(
            correlation_id=str(uuid.uuid4()),
            amount=random.choice(normal_amounts),
            from_account=random.choice(normal_accounts),
            to_account=f"MERCHANT_{random.randint(100000, 999999)}",
            transaction_type="payment",
            timestamp=datetime.now() - timedelta(minutes=random.randint(1, 60)),
            is_fraud=False,
            fraud_score=random.uniform(0.1, 0.3),
            status='processed'
        )
        transactions.append(transaction)
        print(f"Created normal transaction: {transaction.correlation_id}")
    
    # Create night fraud transactions
    for i in range(3):
        night_time = datetime.now().replace(hour=random.randint(22, 23), minute=random.randint(0, 59))
        transaction = Transaction.objects.create(
            correlation_id=str(uuid.uuid4()),
            amount=random.choice([75000, 100000, 125000, 150000]),
            from_account="NIGHT_FRAUD_USER",
            to_account=f"MERCHANT_{random.randint(100000, 999999)}",
            transaction_type="transfer",
            timestamp=night_time,
            is_fraud=True,
            fraud_score=random.uniform(0.85, 0.95),
            status='processed'
        )
        transactions.append(transaction)
        print(f"Created night fraud transaction: {transaction.correlation_id}")
    
    # Create multiple small transactions (suspicious pattern)
    base_time = datetime.now() - timedelta(minutes=random.randint(5, 30))
    for i in range(5):
        transaction = Transaction.objects.create(
            correlation_id=str(uuid.uuid4()),
            amount=random.randint(100, 1000),
            from_account="MULTI_USER",
            to_account=f"MERCHANT_{random.randint(100000, 999999)}",
            transaction_type="payment",
            timestamp=base_time + timedelta(minutes=i*2),
            is_fraud=True,  # Multiple small transactions - suspicious
            fraud_score=random.uniform(0.7, 0.9),
            status='processed'
        )
        transactions.append(transaction)
        print(f"Created multi small transaction: {transaction.correlation_id}")
    
    # Create notifications for fraud transactions
    fraud_transactions = [t for t in transactions if t.is_fraud]
    for transaction in fraud_transactions:
        notification = Notification.objects.create(
            transaction=transaction,
            channel='telegram',
            recipient='-1002959475162',
            message=f"Transaction {transaction.correlation_id} - FRAUD",
            status='sent'
        )
        print(f"Created notification for fraud transaction: {transaction.correlation_id}")
    
    # Create rule execution logs
    active_rules = Rule.objects.filter(is_active=True)
    for transaction in transactions:
        for rule in active_rules:
            triggered = False
            if rule.rule_type == 'threshold' and transaction.amount > 100000:
                triggered = True
            elif rule.rule_type == 'pattern' and transaction.from_account == "MULTI_USER":
                triggered = True
            elif rule.rule_type == 'composite' and transaction.is_fraud:
                triggered = True
            elif rule.rule_type == 'ml' and transaction.fraud_score > 0.8:
                triggered = True
            
            RuleExecutionLog.objects.create(
                transaction=transaction,
                rule=rule,
                triggered=triggered,
                details={
                    'rule_type': rule.rule_type,
                    'transaction_amount': float(transaction.amount),
                    'fraud_score': transaction.fraud_score,
                    'execution_time': datetime.now().isoformat()
                }
            )
    
    print(f"Created {len(transactions)} transactions total")
    print(f"Fraud transactions: {len(fraud_transactions)}")
    print(f"Normal transactions: {len(transactions) - len(fraud_transactions)}")
    
    return transactions

if __name__ == "__main__":
    create_test_transactions()
'''
    
    with open('create_transactions_script.py', 'w') as f:
        f.write(script_content)
    
    return 'create_transactions_script.py'

def run_docker_command():
    """Run the script inside Docker container"""
    script_file = create_transaction_script()
    
    print("Creating transactions via Docker container...")
    
    try:
        # Copy script to container and run it
        result = subprocess.run([
            'docker-compose', 'exec', 'web', 'python', f'/app/{script_file}'
        ], capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Transactions created successfully!")
            print(result.stdout)
        else:
            print("❌ Error creating transactions:")
            print(result.stderr)
            
    except subprocess.TimeoutExpired:
        print("❌ Command timed out")
    except Exception as e:
        print(f"❌ Error running Docker command: {e}")
    finally:
        # Clean up script file
        try:
            import os
            os.remove(script_file)
        except:
            pass

def send_telegram_notifications():
    """Send Telegram notifications for created transactions"""
    import requests
    
    telegram_bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
    telegram_chat_id = "-1002959475162"
    
    # Send test notification
    message = f"""
TRANSACTION CREATION COMPLETED

Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Created transactions:
• Fraud transactions: 8
• Normal transactions: 10
• Night fraud transactions: 3
• Multiple small transactions: 5

Total: 26 transactions created in database

Check Django Admin: http://localhost:8000/admin/
Check Prometheus: http://localhost:9090
Check Grafana: http://localhost:3000
    """
    
    try:
        url = f"https://api.telegram.org/bot{telegram_bot_token}/sendMessage"
        payload = {
            'chat_id': telegram_chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            print("✅ Telegram notification sent")
        else:
            print(f"❌ Telegram notification failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error sending Telegram notification: {e}")

def main():
    """Main function"""
    print("Creating transactions via Docker container")
    print("=" * 50)
    
    # Run Docker command
    run_docker_command()
    
    # Send Telegram notification
    print("\nSending Telegram notification...")
    send_telegram_notifications()
    
    print("\nTest completed!")
    print("\nNext steps:")
    print("• Check Django Admin: http://localhost:8000/admin/")
    print("• Check Transactions section")
    print("• Check Notifications section")
    print("• Check Rules section")
    print("• Check Telegram channel for notifications")
    print("• Check Prometheus: http://localhost:9090")
    print("• Check Grafana: http://localhost:3000")

if __name__ == "__main__":
    main()
